"""Explicit, pinned historical source policy; not a general copyright auto-approval.
Only original Watts 1818 transcription is admitted under this source policy.
All other sources and future revisions remain in the human approval queue.
"""
import hashlib,re
from catalogue import Index,key
from hymn_parts import attach
WATTS_SHA='6deff5db2de6f9bb81dc093d8b1e8b1a356c9d614906a964f8fe7510b173ca91'
WATTS_SOURCE='https://www.gutenberg.org/ebooks/13341'
COMPLETENESS='Source-verified historical transcription — check local wording'

def watts_strict(text):
    text=text.replace('\r\n','\n').replace('\r','\n')
    if hashlib.sha256(text.encode('utf-8')).hexdigest()!=WATTS_SHA:
        raise ValueError('Watts source changed: review the edition and update the explicit pinned policy')
    text=text.split('AN INDEX')[0]
    heads=list(re.finditer(r'^Hymn[ \t]+(\d+:\d+)\b[^\n]*$',text,re.M))
    if len(heads)!=364:raise ValueError('Watts hymn heading count changed')
    records=[]; rejected=[]
    for i,h in enumerate(heads):
        number=h[1];body=text[h.end():heads[i+1].start() if i+1<len(heads) else len(text)]
        body=re.split(r'(?m)^(?:End of the [A-Za-z]+ Book\.|Book [123]\.)',body)[0]
        # Every numbered stanza must be represented. Reject unusual numbering,
        # inserted verses, multi-part hymns, short selections or ambiguous blocks.
        matches=list(re.finditer(r'^(\d{1,2})[ \t]+(.+)$',body,re.M))
        nums=[int(m[1]) for m in matches]
        if nums!=list(range(1,len(matches)+1)) or len(matches)<3:
            rejected.append((number,'irregular numbering or fewer than three verses'));continue
        parts=[];reason=''
        for j,m in enumerate(matches):
            stanza=(m[2]+body[m.end():matches[j+1].start() if j+1<len(matches) else len(body)]).strip()
            if re.search(r'\n[ \t]*\n',stanza):
                reason='extra blocks or editorial matter';break
            lines=[x.strip() for x in stanza.splitlines()]
            if not 3<=len(lines)<=12 or any(not x or len(x)>100 or re.match(r'(?i)^(part |book |note |or thus|end of|\[?\d+\b)',x) for x in lines):
                reason='unexpected stanza layout';break
            parts.append({'id':f'v{j+1}','label':f'Verse {j+1}','text':'\n'.join(lines)})
        if reason:rejected.append((number,reason));continue
        title=parts[0]['text'].splitlines()[0].strip(' [,.!;')
        h=attach({'id':'watts1818-'+number.replace(':','-'),'number':'Watts '+number,'title':title,
                  'author':'Isaac Watts (1674–1748)','rights':'Historical original text: Isaac Watts died 1748; 1818 London printing by C. Corrall. UK term assessment based on author death and historical edition, not legal certification. Project Gutenberg #13341 transcription by Lewis Jones.',
                  'source':WATTS_SOURCE+' | Book/Hymn '+number,'completeness':COMPLETENESS},parts,[p['id'] for p in parts])
        records.append(h)
    return records,rejected

def add_pinned(root,base):
    """Only the explicitly authorised pinned file can add non-manual records."""
    directory=root/'database/historical'
    path=directory/'watts-1818.txt'
    if not path.exists():return list(base),{'added':0,'rejected':[],'conflicts':[]}
    candidates,rejected=watts_strict(path.read_text(encoding='utf-8'))
    idx=Index(base);result=list(base);conflicts=[]
    for h in candidates:
        if h['id'] in idx.ids or idx.blocking(h):
            conflicts.append((h['number'],h['title']));continue
        idx.add(h);result.append(h)
    return result,{'added':len(result)-len(base),'rejected':rejected,'conflicts':conflicts}
