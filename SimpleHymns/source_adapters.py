"""Source-specific parsers; candidate material is never auto-published."""
import html,json,re,pathlib,zipfile
from html.parser import HTMLParser

def body(text):
    text=text.replace('\r\n','\n').replace('\r','\n')
    start=re.search(r'(?m)^\*\*\* START OF THE PROJECT GUTENBERG EBOOK[^\n]*$',text)
    end=re.search(r'(?m)^\*\*\* END OF THE PROJECT GUTENBERG EBOOK[^\n]*$',text)
    return text[start.end() if start else 0:end.start() if end else len(text)]

def numbered_historical(text,kind):
    text=body(text)
    if kind=='watts':
        text=re.split(r'(?m)^AN INDEX\s*$',text)[0]
        headings=list(re.finditer(r'^Hymn[ \t]+(\d+:\d+)\b[^\n]*$',text,re.M))
    elif kind=='christmas':
        text=re.split(r'(?m)^\s+W\. WALKER AND SONS,\s*$',text)[0]
        headings=list(re.finditer(r'(?m)^[ \t]{15,}(\d{1,2})\.[ \t]*$',text))
    elif kind=='campbell':
        # Meter headings, not index entries.
        text=re.split(r'(?im)^[ \t]*(?:INDEX OF FIRST LINES|INDEX TO FIRST LINES|INDEX OF HYMNS)[. \t]*$',text)[0]
        headings=list(re.finditer(r'(?m)^(\d{1,4})[ \t]{12,}\S[^\n]*$',text))
    elif kind=='otterbein':
        text=re.split(r'(?im)^[ \t]*INDEX OF FIRST LINES[. \t]*$',text)[0]
        headings=list(re.finditer(r'(?m)^(\d{1,4})[ \t]{3,}\S[^\n]*$',text))
    else:raise ValueError('Unknown historical format')
    for i,m in enumerate(headings):
        content=text[m.end():headings[i+1].start() if i+1<len(headings) else len(text)]
        number=m[1]; author=''
        if kind=='watts':
            content=re.split(r'(?m)^(?:End of the [A-Za-z]+ Book\.|Book [123]\.)',content)[0]
            # Begin at an actual stanza 1; unnumbered doxologies remain for manual review.
            match=re.search(r'(?m)^\s*1[ \t]+(?=[^\n])',content)
            if match:content=content[match.start():]
            else:continue
            author='Isaac Watts (1674–1748)'
        elif kind=='campbell':
            # Initial lines of the lyric are two-space indented; headings are centred.
            match=re.search(r'(?m)^ {2,8}\S[^\n]*$',content)
            if not match:continue
            content=content[match.start():]
            # Drop centred new section heading, not a lyric line.
            content=re.split(r'(?m)^ {15,}[A-Z][A-Z ,&;\-]{4,}\.?\s*$',content)[0]
        elif kind=='otterbein':
            content=re.sub(r'(?m)^_.*?_[ \t]*(?:\(\d+\))?[ \t]*$','',content,count=1)
            # Author credits use five-space indent and form a separate paragraph.
            parts=re.split(r'\n\s*\n',content.strip('\n'))
            if parts and re.match(r'^ {5,}\S',parts[-1]) and len(parts[-1].splitlines())==1:
                author=parts.pop().strip();content='\n\n'.join(parts)
            content=re.split(r'(?m)^[A-Z][A-Z ,&;\-]{4,}\.?\s*$',content)[0]
        blocks=[]
        for b in re.split(r'\n[ \t]*\n',content.strip()):
            b=re.sub(r'^\s*\d{1,2}[. \t]+','',b.strip())
            lines=[l.strip() for l in b.splitlines() if l.strip()]
            if len(lines)>=2:blocks.append('\n'.join(lines))
        if not blocks:continue
        yield dict(title=blocks[0].splitlines()[0].strip(' [,.!;'),text='\n\n'.join(blocks),author=author,source_number=number,rights='Historical text — source edition and wording need review',language='en',source_review='Verify all blocks, refrain and any trailing non-lyric matter')

def labelled(text, repeat_unmarked=False):
    """Build explicit parts/order. Do not drop unresolved references."""
    text=text.replace('\r\n','\n').replace('\r','\n').strip()
    parts=[];seq=[];refs=[];refrains=[]
    for block in re.split(r'\n[ \t]*\n',text):
        block=block.strip()
        if not block:continue
        is_chorus=bool(re.match(r'(?i)^(?:chorus|refrain)\s*:',block))
        block=re.sub(r'(?i)^(?:chorus|refrain)\s*:\s*','',block) if is_chorus else re.sub(r'^\d{1,3}[. \t]+','',block)
        ref=bool(re.search(r'(?i)\[(?:chorus|refrain)\]\s*$',block))
        if ref:block=re.sub(r'(?i)\s*\[(?:chorus|refrain)\]\s*$','',block)
        ident='p'+str(len(parts)+1)
        if not block.strip():
            if ref:seq.append('@REF')
            continue
        parts.append({'id':ident,'label':'Refrain' if is_chorus else 'Verse '+str(sum(p['label'].startswith('Verse') for p in parts)+1),'text':block.strip()})
        seq.append(ident)
        if is_chorus:refrains.append(ident)
        if ref:seq.append('@REF');refs.append(ident)
    if '@REF' in seq:
        if len(refrains)!=1:raise ValueError('Ambiguous or missing refrain reference')
        seq=[refrains[0] if p=='@REF' else p for p in seq]
    elif repeat_unmarked and len(refrains)==1 and len(parts)>1:
        c=refrains[0];verses=[p for p in seq if p!=c];seq=([c] if seq[0]==c else [])+[x for v in verses for x in (v,c)]
    if not parts or not seq:raise ValueError('No lyric sections')
    lookup={p['id']:p['text'] for p in parts}
    return parts,seq,'\n\n'.join(lookup[p] for p in seq)

def ocd_row(r):
    if r.get('source_unit_kind')=='historical-apparatus':return None
    fields={str(f.get('label','')).casefold():str(f.get('value','')) for f in r.get('source_fields',[]) if isinstance(f,dict)}
    prov=r.get('provenance') or {}; locator=r.get('locator') or {}
    lang=r.get('language','')
    if lang not in ('en','eng','english','mul','en-gb','en-us'):return None
    if fields.get('full text'):
        text=fields['full text']; author=fields.get('author name','')
        dates=(fields.get('author birth',''),fields.get('author death',''))
        if all(re.fullmatch(r'\d{3,4}',x) for x in dates):author+=' ('+'–'.join(dates)+')'
        parts,seq,expanded=labelled(text)
        return dict(title=fields.get('title') or parts[0]['text'].splitlines()[0],text=expanded,parts=parts,sequence=seq,author=author,rights=r.get('license',''),source_number=r.get('record_id',''),language='en' if lang!='mul' else 'mul',source_review='Language is unconfirmed for multilingual source; review original edition, author/translator and singing order',source_metadata={'author_birth':dates[0],'author_death':dates[1],'hymnal_title':fields.get('hymnal title',''),'hymnal_year':fields.get('hymnal publication year',''),'edition_id':r.get('edition_id'),'license':r.get('license')})
    if r.get('source_unit_kind')=='source-labeled-hymn':
        # Source defines hymn boundaries; drop metadata-only opening number/meter blocks.
        blocks=re.split(r'\n[ \t]*\n',r.get('text','').strip())
        while blocks and ('\n' not in blocks[0] or len(blocks[0])<15):blocks.pop(0)
        if not blocks:return None
        parts,seq,expanded=labelled('\n\n'.join(blocks))
        return dict(title=parts[0]['text'].splitlines()[0],text=expanded,parts=parts,sequence=seq,rights=r.get('license',''),language=lang,source_number=r.get('record_id',''),source_review='Check original source-defined structure and trailing notes',source_metadata={'edition_id':r.get('edition_id'),'license':r.get('license')})
    if not r.get('text','').strip():return None
    out=dict(r);out['source_number']=r.get('record_id','');out['source_review']='Verify source-defined hymn occurrence';return out

def freehymns_rows(path):
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if '/en/' not in name or not name.endswith('.txt') or name.endswith('/.txt'):continue
            if z.getinfo(name).file_size>250000:continue
            raw=z.read(name).decode('utf-8-sig');lyrics,sep,meta=raw.partition('\n---')
            if not sep:continue
            title,_,lyrics=lyrics.partition('\n')
            md=dict((k.strip(),v.strip()) for l in meta.splitlines() if ':' in l for k,v in [l.split(':',1)])
            lyrics=re.sub(r'(?m)^Verse \d+:[ \t]*\n','',lyrics)
            # Syllable separators only; spelling remains a candidate for review.
            lyrics=re.sub(r'(?<=[A-Za-zÀ-ž])[-=_](?=[A-Za-zÀ-ž])','',lyrics)
            try:parts,seq,expanded=labelled(lyrics,repeat_unmarked=True)
            except ValueError:continue
            yield dict(title=title,text=expanded,parts=parts,sequence=seq,author=md.get('Author','')+(' | Translator: '+md['Translator'] if md.get('Translator') else ''),rights=md.get('Terms','Default public-domain claim; individual rights require confirmation'),source_number=name,language='en',source_review='Syllable separators removed; check spelling and actual refrain placement',source_metadata=md)

class OpenHymnalParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.record=None;self.field=None;self.buffer=[];self.rows=[]
    def handle_starttag(self,tag,attrs):
        if tag=='div3':
            self.record={'source_number':dict(attrs).get('title',''),'paragraphs':[]}
        if self.record is not None and tag in ('h3','p'):
            self.field=tag;self.buffer=[]
        if self.field and tag=='br':self.buffer.append('\n')
    def handle_data(self,data):
        if self.field:self.buffer.append(data)
    def handle_endtag(self,tag):
        if self.record is not None and tag==self.field:
            raw=''.join(self.buffer).strip()
            if tag=='h3':self.record['title']=raw
            elif raw:self.record['paragraphs'].append(raw)
            self.field=None
        if tag=='div3' and self.record is not None:
            r=self.record;self.record=None
            meta=next((p for p in r['paragraphs'] if p.startswith('Words:')),'')
            verses=[re.sub(r'^\d+[. \t]+','',p) for p in r['paragraphs'] if re.match(r'^\d+[. \t]+',p)]
            if verses and r.get('title'):
                self.rows.append(dict(title=r['title'],text='\n\n'.join(verses),author=meta.split('Music')[0].removeprefix('Words:').strip(),rights=meta,source_number=r['source_number'],language='en',source_review='ThML paragraphs; re-establish original lyric line breaks, verify author/translation and all refrain repeats'))
def openhymnal_rows(path):
    parser=OpenHymnalParser();parser.feed(path.read_text(encoding='utf-8'));yield from parser.rows
