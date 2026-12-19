"""Maintainer-only bulk import. Never network-accesses or publishes automatically.
Input JSON/JSONL/CSV; explicit review required for every new lyric version.
"""
import argparse,csv,json,pathlib,hashlib
from catalogue import Index,key
from app import validate,atomic
import hymn_parts

def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        if path.suffix.lower()=='.csv':yield from csv.DictReader(f)
        elif path.suffix.lower()=='.jsonl':
            for line in f:
                if line.strip():yield json.loads(line)
        else:
            obj=json.load(f)
            if isinstance(obj,dict):obj=obj.get('data',obj.get('records',obj.get('hymns')))
            if not isinstance(obj,list):raise ValueError('Expected JSON array or data/records/hymns array')
            yield from obj

def convert(raw,source):
    if not isinstance(raw,dict):raise ValueError('Not a record')
    d={str(k).lower().strip():v for k,v in raw.items()}
    def field(*keys):
        for k in keys:
            v=d.get(k)
            if isinstance(v,str) and v.strip():return v.strip()
        return ''
    language=field('language').casefold()
    if language and language not in ('en','eng','english','en-gb','en-us','en-uk','english (en)','mul'):
        raise ValueError('Non-English or unrecognised language: '+language)
    # Current Open Christian Data schema has structured stanza/segment lines.
    def line_block(block):
        lines=block.get('lines') if isinstance(block,dict) else None
        return '\n'.join(x.strip() for x in lines if isinstance(x,str) and x.strip()) if isinstance(lines,list) else ''
    structured=[]
    raw_blocks=[]
    if isinstance(d.get('sections'),list):
        for section in d['sections']:
            if isinstance(section,dict) and isinstance(section.get('stanzas'),list):raw_blocks.extend(section['stanzas'])
    if not raw_blocks and isinstance(d.get('stanzas'),list):raw_blocks=d['stanzas']
    if not raw_blocks and isinstance(d.get('segments'),list):raw_blocks=d['segments']
    structured=[line_block(x) for x in raw_blocks]
    text=field('text','lyrics','fulltext','full_text','hymn_text','hymn text','content','body')
    if any(structured):text='\n\n'.join(x for x in structured if x)
    if not text and isinstance(d.get('verses'),list):
        verses=d['verses']; text='\n\n'.join('\n'.join(v) if isinstance(v,list) and all(isinstance(x,str) for x in v) else v for v in verses)
    title=field('title','first_line','first line','firstline','name','hymn_title') or (text.splitlines()[0] if text else '')
    # Preserve explicit stanza order; only expand a chorus when clearly marked.
    parts=[]; order=[]; chorus_ids=[]
    for i,b in enumerate(raw_blocks):
        words=line_block(b)
        if not words:continue
        kind=str(b.get('type',b.get('kind',b.get('label','')))).casefold()
        chorus=any(x in kind for x in ('chorus','refrain'))
        ident0='s'+str(i+1);parts.append({'id':ident0,'label':('Chorus' if chorus else 'Verse '+str(i+1)),'text':words});order.append(ident0)
        if chorus:chorus_ids.append(ident0)
    # A separate refrain field denotes a repeated chorus; don't guess from lyrics.
    refrain=d.get('chorus') or d.get('refrain')
    if isinstance(refrain,dict):refrain=line_block(refrain)
    if isinstance(refrain,list) and all(isinstance(x,str) for x in refrain):refrain='\n'.join(refrain)
    if isinstance(refrain,str) and refrain.strip() and not chorus_ids and not parts and text:
        verse_blocks=hymn_parts.blocks(text)
        parts=[{'id':f'v{i+1}','label':f'Verse {i+1}','text':v} for i,v in enumerate(verse_blocks)]
        order=[p['id'] for p in parts]
    if isinstance(refrain,str) and refrain.strip() and not chorus_ids and parts:
        parts.append({'id':'c','label':'Chorus','text':refrain.strip()});order=[k for v in order for k in (v,'c')]
    if 'parts' in d:
        if not isinstance(d.get('parts'),list) or not isinstance(d.get('sequence'),list):raise ValueError('Incomplete supplied lyric structure')
        parts,order=d['parts'],d['sequence']
        if hymn_parts.expand(parts,order)!=text.strip():raise ValueError('Supplied parts and lyrics disagree')
    if parts:text=hymn_parts.expand(parts,order)
    ident='src-'+hashlib.sha256(key(text).encode()).hexdigest()[:24]
    author=field('author','authors','author_name','author name')
    for item in d.get('source_fields') or []:
        if isinstance(item,dict) and str(item.get('label','')).casefold() in ('author','authors','text author','lyricist') and not author:author=str(item.get('value',''))
    provenance=d.get('provenance') or {}; edition=provenance.get('edition_title','') if isinstance(provenance,dict) else ''
    h=dict(id=ident,title=title,text=text,author=author,number='',rights='UNREVIEWED | '+source+' | '+field('license','rights','copyright')+' | '+edition,source=source,completeness='Imported — verify all verses and refrain order')
    if parts:h=hymn_parts.attach(h,parts,order)
    return validate(h)

def stage(paths,base):
    idx=Index(base); candidates=[]; conflicts=[]; invalid=[]; exact=0; stats={}; fingerprints={key(h['text']) for h in base}
    for path,source in paths:
        counts=stats.setdefault(source,dict(rows=0,candidates=0,possible_duplicates=0,invalid=0,exact_duplicates=0))
        for n,r in enumerate(rows(path),1):
            counts['rows']+=1
            try:h=convert(r,source)
            except (ValueError,TypeError,IndexError,KeyError) as e:invalid.append({'source':source,'row':n,'error':str(e)});counts['invalid']+=1;continue
            fingerprint=key(h['text'])
            if h['id'] in idx.ids or fingerprint in fingerprints:exact+=1;counts['exact_duplicates']+=1;continue
            fingerprints.add(fingerprint);matches=idx.matches(h)
            entry={'hymn':h,'source':source,'row':n,'approved':False,'uk_rights_evidence':'','wording_checked':False,'reviewed_by':'','uk_rights_basis':'','redistribution_checked':False,'expected_verse_count':None}
            if r.get('source_number'):entry['source_ref']=str(r['source_number'])
            if r.get('source_review'):entry['source_review']=str(r['source_review'])
            if r.get('source_metadata'):entry['source_metadata']=r['source_metadata']
            if r.get('language'):entry['language']=str(r['language'])
            if matches:entry['match_count']=len(matches);entry['possible_matches']=[{'id':m['id'],'title':m['title']} for m in matches[:25]];conflicts.append(entry);counts['possible_duplicates']+=1;idx.add(h);continue
            candidates.append(entry);counts['candidates']+=1;idx.add(h)
    return {'candidates':candidates,'possible_duplicates':conflicts,'invalid':invalid,'exact_duplicates':exact,'source_statistics':stats}

def approve(report,base):
    idx=Index(base);result=list(base)
    for entry in report['candidates']+report.get('possible_duplicates',[]):
        if entry.get('approved') is not True or entry.get('wording_checked') is not True or not str(entry.get('uk_rights_evidence','')).strip():continue
        h=validate(entry['hymn']);h['rights']='Reviewed UK rights: '+entry['uk_rights_evidence']+' | Source: '+entry['source']
        if entry.get('version_of'):
            group=entry['version_of']; label=str(entry.get('version_label','')).strip()
            if group not in idx.ids or not label:raise ValueError('Approved version needs an existing parent and a label: '+h['title'])
            h.update(version_of=group,version_label=label)
        if entry.get('distinct_identity') is True and not entry.get('version_of'):h['distinct_identity']='yes'
        if h['id'] in idx.ids or idx.blocking(h):raise ValueError('Duplicate or ungrouped approved record: '+h['title'])
        result.append(h);idx.add(h)
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--base',type=pathlib.Path,default=pathlib.Path('data/starter.json'));sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('stage');a.add_argument('--source',action='append',nargs=2,metavar=('FILE','SOURCE_URL'),required=True);a.add_argument('--out',type=pathlib.Path,default=pathlib.Path('review.json'))
    b=sub.add_parser('approve');b.add_argument('report',type=pathlib.Path);b.add_argument('--out',type=pathlib.Path,required=True)
    args=p.parse_args();base=json.loads(args.base.read_text(encoding='utf-8'))
    if args.cmd=='stage':
        report=stage([(pathlib.Path(f),s) for f,s in args.source],base);atomic(args.out,report);print({k:len(v) if isinstance(v,list) else v for k,v in report.items()})
    else:
        result=approve(json.loads(args.report.read_text(encoding='utf-8')),base);atomic(args.out,result);print(f'{len(result)} library records')
if __name__=='__main__':main()
