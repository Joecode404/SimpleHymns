"""Maintainer tools only: screen candidates, export approved selections, publish snapshots."""
import argparse, datetime, hashlib, json, pathlib, re
from app import atomic, validate
from catalogue import Index, key
from seasonal import categories
from quality import verse_count, hidden
from updates import VERSION, MAX_BYTES, decode
from historical_sources import add_pinned
from database_tools import digest, strict_record, require_approval, check_completeness
ROOT=pathlib.Path(__file__).resolve().parent
BASELINE_DIGEST='5a02efc0ff2bbe1abc9e3f1cde41328b9ef3c418ae8ce3c0de9fb0e6c4fcbf6c'

def screen(entry):
    h=entry['hymn']; rights=h.get('rights','').casefold(); author=h.get('author','')
    years=re.findall(r'\b(\d{4})\s*[–—-]\s*(\d{4})\b',author)
    cutoff=datetime.date.today().year-71
    if re.search(r'copyright|all rights reserved|permission required|cc.by.nc|cc.by.nd',rights) and 'public domain' not in rights:
        return 'rights warning — review'
    if years and all(int(y)<=cutoff for _,y in years):return 'historical author — edition and translation still require review'
    return 'rights unknown — review'

def summarize(report):
    result={'counts':{k:len(v) if isinstance(v,list) else v for k,v in report.items()},'records':[]}
    for kind in ('candidates','possible_duplicates'):
        for e in report.get(kind,[]):
            h=e['hymn']; result['records'].append({'id':h['id'],'source':e['source'],'row':e['row'],'source_ref':e.get('source_ref',''),'language':e.get('language',''),'source_review':e.get('source_review',''),'match_count':e.get('match_count',0),'title':h['title'],'author':h.get('author',''),'categories':sorted(categories(h)),'screening':screen(e),'verse_count':verse_count(h),'short_selection_flag':hidden(h),'possible_matches':e.get('possible_matches',[])})
    return result

def selected(report):
    out=[]
    for kind in ('candidates','possible_duplicates'):
        for e in report.get(kind,[]):
            if e.get('approved') is True:
                if e.get('wording_checked') is not True or not str(e.get('uk_rights_evidence','')).strip():raise ValueError('Incomplete approval: '+e['hymn']['title'])
                out.append(e)
    return {'candidates':out,'possible_duplicates':[]}

def publish(root):
    data=root/'data'; dbdir=root/'database'
    previous_starter=json.loads((data/'starter.json').read_text(encoding='utf-8'))
    base=json.loads((dbdir/'hymns.json').read_text(encoding='utf-8')) if dbdir.exists() else previous_starter
    if dbdir.exists() and digest(base)!=BASELINE_DIGEST:
        raise ValueError('Historical baseline changed: use database/corrections.json or custom_hymns.json instead')
    result,historical_stats=add_pinned(root,base)
    # Preserve existing order, retry dependencies on parent entries in later files.
    pending=[]
    for path in sorted((root/'catalogue-approvals').glob('*.json')):
        entries=selected(json.loads(path.read_text(encoding='utf-8')))['candidates']
        if dbdir.exists():
            for e in entries:require_approval(e)
        pending.extend(entries)
    if dbdir.exists():
        # GitHub-editable batch; unapproved entries never enter the snapshot.
        for path in [dbdir/'custom_hymns.json',*sorted((dbdir/'approved').glob('*.json'))]:
            custom=json.loads(path.read_text(encoding='utf-8'))
            for kind in ('candidates','possible_duplicates'):
                for e in custom.get(kind,[]):
                    if require_approval(e):pending.append(e)
    index=Index(result); remaining=[]
    for e in pending:
        h=strict_record(e['hymn']);check_completeness(e,h); old=index.ids.get(h['id'])
        if old:
            if key(old['text'])!=key(h['text']):raise ValueError('Existing ID changed: '+h['id'])
            continue
        remaining.append(e)
    while remaining:
        deferred=[]; progress=False
        for e in remaining:
            h=strict_record(e['hymn']);check_completeness(e,h)
            if h['id'] in index.ids:
                if key(index.ids[h['id']]['text'])!=key(h['text']):raise ValueError('Conflicting ID')
                continue
            if e.get('version_of') and e['version_of'] not in index.ids:deferred.append(e);continue
            # Use shared indexed rules without rebuilding the whole index for every record.
            h['rights']='Reviewed UK rights: '+str(e['uk_rights_evidence'])+' | Source: '+str(e['source'])+(' | Reviewer: '+e['reviewed_by'] if e.get('reviewed_by') else '')
            if e.get('uk_rights_basis'):h['rights']+=' | Basis: '+e['uk_rights_basis']
            h['source']=str(e['source'])+(' | Source record: '+str(e['source_ref']) if e.get('source_ref') else '')
            if e.get('version_of'):
                label=str(e.get('version_label','')).strip()
                if not label:raise ValueError('Missing version label')
                h.update(version_of=e['version_of'],version_label=label)
            elif e.get('distinct_identity') is True:h['distinct_identity']='yes'
            if index.blocking(h):raise ValueError('Duplicate or unresolved variant: '+h['title'])
            h['completeness']='Reviewed wording and singing order'
            result.append(h);index.add(h);progress=True
        if deferred and not progress:raise ValueError('Missing or cyclic version parents')
        remaining=deferred
    if dbdir.exists():
        correction_ids=set()
        for e in json.loads((dbdir/'corrections.json').read_text(encoding='utf-8')):
            if not require_approval(e):continue
            ident=e['id']
            if ident in correction_ids or ident not in index.ids:raise ValueError('Duplicate or unknown correction ID: '+ident)
            correction_ids.add(ident)
            changes=e['changes']
            allowed={'number','title','author','text','parts','sequence','version_of','version_label','distinct_identity'}
            if not isinstance(changes,dict) or set(changes)-allowed:raise ValueError('Unsupported correction field')
            old=index.ids[ident]; new=dict(old,**changes)
            if 'text' in changes and not ('parts' in changes or 'sequence' in changes):
                new.pop('parts',None);new.pop('sequence',None)
            new.update(rights='Reviewed UK rights: '+e['uk_rights_evidence']+' | Source: '+e['source']+' | Reviewer: '+e['reviewed_by']+' | Basis: '+e['uk_rights_basis'],source=e['source'],completeness='Reviewed wording and singing order')
            new=strict_record(new);check_completeness(e,new)
            index.remove(old);index.add(new)
            result=[new if h['id']==ident else h for h in result]
        # Official desktop merge is additive; disallow silent removals.
        if {h['id'] for h in previous_starter}-{h['id'] for h in result}:
            raise ValueError('Previously published IDs disappeared; restore their approval entries')
    manifest=json.loads((data/'manifest.json').read_text()); version=manifest['library_version']
    previous=decode((data/'library.hymnupdate').read_bytes())['records']
    if [validate(h) for h in result]!=previous:
        today=datetime.date.today().strftime('%Y.%m'); prefix,seq=version.rsplit('.',1)
        version=f'{max(today,prefix)}.{(int(seq)+1 if today<=prefix else 1):03d}'
        if not re.fullmatch(r'\d{4}\.\d{2}\.\d{3}',version):raise ValueError('Version counter exhausted')
    records=[validate(h) for h in result]; idx=Index()
    for h in records:
        if h['id'] in idx.ids or idx.blocking(h):raise ValueError('Duplicate in snapshot: '+h['title'])
        idx.add(h)
    for h in records:
        if h.get('version_of') and (h['version_of'] not in idx.ids or idx.ids[h['version_of']].get('version_of') or not h.get('version_label')):
            raise ValueError('Invalid version parent/label: '+h['title'])
    payload=json.dumps({'format':'SimpleHymns library','version':version,'records':records},ensure_ascii=False,separators=(',',':')).encode();decode(payload)
    # Stay below both the desktop limit and GitHub's 100 MiB hard limit.
    starter=json.dumps(records,ensure_ascii=False,indent=2).encode()
    if max(len(payload),len(starter))>=min(MAX_BYTES,95*1024*1024):raise ValueError('Catalogue too large: split/compress before publication')
    atomic(data/'starter.json',records);(data/'library.hymnupdate').write_bytes(payload)
    atomic(data/'manifest.json',{'library_version':version,'software_version':VERSION,'sha256':hashlib.sha256(payload).hexdigest()})
    new_count=len(result)-len(previous_starter)
    print(f'{len(records)} records; {new_count} additions; version {version}')
    return new_count

def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('summary','select'):
        a=s.add_parser(cmd);a.add_argument('report',type=pathlib.Path);a.add_argument('output',type=pathlib.Path)
    s.add_parser('publish');a=p.parse_args()
    if a.cmd=='publish':publish(ROOT)
    else:
        report=json.loads(a.report.read_text(encoding='utf-8'));out=(summarize if a.cmd=='summary' else selected)(report)
        if a.cmd=='select' and (ROOT/'database').exists():
            for e in out['candidates']:
                require_approval(e);check_completeness(e,strict_record(e['hymn']))
        atomic(a.output,out)
if __name__=='__main__':main()
