"""Explicit maintainer-only downloads. Never called by the desktop application."""
import argparse, pathlib, urllib.request, json, re
from build_catalogue import stage
from app import atomic
ROOT=pathlib.Path(__file__).resolve().parent
def source_config():
    configured=json.loads((ROOT/'database/sources.json').read_text(encoding='utf-8'))
    out={}
    for name,entry in configured.items():
        url,filename=entry['url'],entry['filename']
        if not url.startswith('https://') or pathlib.Path(filename).name!=filename or filename in ('.','..'):
            raise ValueError('Invalid source URL or filename')
        out[name]=(url,filename)
    return out
SOURCES=source_config()
LIMIT=400*1024*1024

def watts_rows(text):
    # Numbered stanzas in the historical 1818 London edition. Ignore the index.
    text=text.replace('\r\n','\n'); text=re.split(r'(?im)^\s*\*\*\* END OF THE PROJECT GUTENBERG',text)[0]
    text=re.split(r'(?im)^\s*(?:Index|Table of the Scriptures)\.?\s*$',text)[0]
    parts=re.split(r'(?m)^\s*Hymn\s+(\d+:\d+)\.?[^\n]*\n',text)
    for i in range(1,len(parts),2):
        number,body=parts[i:i+2]; stanzas=re.split(r'(?m)^\s*\d{1,2}\s+',body)[1:]; clean=[]
        for stanza in stanzas:
            lines=[]
            for line in stanza.strip().splitlines():
                if not line.strip():break
                if re.match(r'(?i)^\s*(book\s+\d|index|table of)',line):break
                lines.append(line.strip())
            if len(lines)>=2:clean.append('\n'.join(lines))
        if clean:yield {'title':clean[0].splitlines()[0].strip(' [,.!;'), 'text':'\n\n'.join(clean),'author':'Isaac Watts (1674–1748)','rights':'Historical 1818 London edition; review transcription and verse boundaries','source_number':number}

def acquire(name,folder):
    url,filename=SOURCES[name]; path=folder/filename; tmp=path.with_suffix('.part')
    try:
        with urllib.request.urlopen(url,timeout=90) as response,tmp.open('wb') as output:
            size=0
            while chunk:=response.read(1024*1024):
                size+=len(chunk)
                if size>LIMIT:raise ValueError('Download exceeds size limit')
                output.write(chunk)
        tmp.replace(path)
    finally:tmp.unlink(missing_ok=True)
    return path,url

def normalize(name,path,folder):
    import source_adapters as adapters
    import hashlib
    with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    stats={'filename':path.name,'sha256':digest,'bytes':path.stat().st_size,'raw_rows':0,'normalized':0,'skipped':0,'errors':0,'error_examples':[]}
    if name in ('methodist-1877','wesley-1739','olney'):
        stats['status']='Reference only; manual transcription and rights review required'
        return None,stats
    if name=='hymnary':
        def records():
            with path.open(encoding='utf-8-sig') as f:
                for line in f:
                    if not line.strip():continue
                    stats['raw_rows']+=1
                    try:r=adapters.ocd_row(json.loads(line))
                    except (ValueError,TypeError,KeyError,AttributeError) as e:
                        stats['errors']+=1
                        if len(stats['error_examples'])<10:stats['error_examples'].append(str(e))
                        continue
                    if r is None:stats['skipped']+=1
                    else:yield r
        rows=records()
    elif name=='open-hymnal':rows=adapters.openhymnal_rows(path)
    elif name=='freehymns':rows=adapters.freehymns_rows(path)
    else:rows=adapters.numbered_historical(path.read_text(encoding='utf-8-sig'),name)
    normalized=folder/(name+'-normalized.jsonl')
    with normalized.open('w',encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r,ensure_ascii=False)+'\n');stats['normalized']+=1
    if name!='hymnary':stats['raw_rows']=stats['normalized']
    stats['status']='Candidate material only'
    return normalized,stats

def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--download',action='store_true')
    mode.add_argument('--cached',action='store_true',help='Use existing source-downloads only, no network')
    p.add_argument('--source',choices=['all',*SOURCES],default='all')
    args=p.parse_args()
    folder=ROOT/'source-downloads';folder.mkdir(exist_ok=True);paths=[];errors={};receipts={}
    for name in SOURCES if args.source=='all' else [args.source]:
        try:
            url,filename=SOURCES[name]
            path=acquire(name,folder)[0] if args.download else folder/filename
            normal,receipt=normalize(name,path,folder);receipts[name]=receipt
            if normal:paths.append((normal,url))
            print(name,receipt['status'],receipt['normalized'],flush=True)
        except Exception as e:errors[name]=str(e);print(f'{name}: {e}',flush=True)
    if not paths:raise SystemExit('No parsable sources. Use local files with build_catalogue.py stage.')
    report=stage(paths,json.loads((ROOT/'data/starter.json').read_text(encoding='utf-8')))
    report['download_errors']=errors;report['source_receipts']=receipts
    atomic(ROOT/'review.json',report)
    totals={k:len(v) if isinstance(v,list) else v for k,v in report.items() if k not in ('source_receipts',)}
    atomic(ROOT/'source-downloads/acquisition-summary.json',dict(totals=totals,source_receipts=receipts))
    print(totals,flush=True);print('Candidates are NOT installed or published. Review rights and wording first.')
    if errors:raise SystemExit('One or more sources failed; partial review available.')
if __name__=='__main__':main()
