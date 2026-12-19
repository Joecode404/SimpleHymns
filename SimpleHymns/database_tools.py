"""Maintainer database tooling. No networking; compile only approved snapshots."""
import argparse, hashlib, json, pathlib, sqlite3, zipfile
from contextlib import closing
from catalogue import Index
from hymn_parts import expand, blocks
from seasonal import categories
from quality import hidden, group, verse_count
from updates import decode, VERSION

ROOT = pathlib.Path(__file__).resolve().parent

def digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def strict_record(raw):
    from app import validate
    if not isinstance(raw,dict) or not str(raw.get('id','')).strip():
        raise ValueError('Hymn needs a stable ID')
    if ('parts' in raw) != ('sequence' in raw):
        raise ValueError('Both parts and sequence are required')
    if 'parts' in raw:
        if not isinstance(raw['parts'],list) or expand(raw['parts'],raw['sequence']) != raw['text'].strip():
            raise ValueError('Expanded lyrics do not match the supplied singing order')
        if set(raw['sequence']) != {p['id'] for p in raw['parts']}:
            raise ValueError('Unused lyric sections; review completeness')
    if '\ufffd' in raw.get('text','') or '\x00' in raw.get('text',''):
        raise ValueError('Invalid text character')
    return validate(raw)

def require_approval(e):
    if e.get('approved') is not True: return False
    for field in ('source','uk_rights_evidence','reviewed_by'):
        if not isinstance(e.get(field),str) or not e[field].strip():
            raise ValueError('Approved entry needs '+field)
    if e.get('wording_checked') is not True:
        raise ValueError('Check all verses, refrain and singing order before approval')
    if e.get('uk_rights_basis') not in ('public-domain-uk','open-license','permission-to-redistribute'):
        raise ValueError('Choose a UK redistribution rights basis')
    if e.get('redistribution_checked') is not True:
        raise ValueError('Confirm source/edition redistribution rights, including any database terms')
    if type(e.get('expected_verse_count')) is not int or e['expected_verse_count']<1:
        raise ValueError('Enter the number of distinct verse sections verified in the source')
    return True

def check_completeness(e,h):
    if 'expected_verse_count' in e and verse_count(h)!=e['expected_verse_count']:
        raise ValueError('Verse count differs from checked source: '+h['title'])

def snapshot(root):
    data=root/'data'
    raw=(data/'library.hymnupdate').read_bytes()
    pack=decode(raw)
    mf=json.loads((data/'manifest.json').read_text(encoding='utf-8'))
    if hashlib.sha256(raw).hexdigest()!=mf['sha256'] or mf['library_version']!=pack['version']:
        raise ValueError('Snapshot and manifest do not match')
    if json.loads((data/'starter.json').read_text(encoding='utf-8'))!=pack['records']:
        raise ValueError('Generated starter and update differ')
    idx=Index()
    for h in pack['records']:
        strict_record(h)
        if h['id'] in idx.ids or idx.blocking(h): raise ValueError('Duplicate: '+h['title'])
        idx.add(h)
    for h in pack['records']:
        if h.get('version_of') and (h['version_of'] not in idx.ids or idx.ids[h['version_of']].get('version_of') or not h.get('version_label')):
            raise ValueError('Invalid version parent/label: '+h['title'])
    return pack,mf

def compile_db(root=ROOT):
    pack,mf=snapshot(root)
    path=root/'data'/'catalogue.sqlite'
    tmp=path.with_suffix('.tmp')
    tmp.unlink(missing_ok=True)
    try:
        with closing(sqlite3.connect(tmp)) as db:
            db.executescript("""
                CREATE TABLE hymns (id TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE TABLE official (id TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE catalogue_search (id TEXT PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL, lyrics TEXT NOT NULL, categories TEXT NOT NULL, version_group TEXT NOT NULL);
                CREATE INDEX title_idx ON catalogue_search(title COLLATE NOCASE);
                CREATE INDEX author_idx ON catalogue_search(author COLLATE NOCASE);
            """)
            rows=[(h['id'],json.dumps(h,ensure_ascii=False,separators=(',',':'))) for h in pack['records']]
            db.executemany('INSERT INTO hymns VALUES (?,?)',rows)
            db.executemany('INSERT INTO official VALUES (?,?)',rows)
            db.executemany('INSERT INTO metadata VALUES (?,?)',[('version',pack['version']),('payload_sha256',mf['sha256'])])
            db.executemany('INSERT INTO catalogue_search VALUES (?,?,?,?,?,?)',[(h['id'],h['title'],h.get('author',''),h['text'],', '.join(sorted(categories(h))),group(h)) for h in pack['records']])
            db.commit()
            if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('SQLite integrity failure')
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return path

def seed(store, path, pack):
    """Use compiled snapshot only on a fresh profile. Never overwrite local changes."""
    if store.db.execute('SELECT count(*) FROM hymns').fetchone()[0]:return False
    if store.db.execute("SELECT name FROM sqlite_master WHERE name='metadata'").fetchone():return False
    if not path.exists():return False
    try:
        conn=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
        try:
            version=conn.execute("SELECT value FROM metadata WHERE key='version'").fetchone()
            records=dict((i,json.loads(r)) for i,r in conn.execute('SELECT id,data FROM hymns'))
            expected={h['id']:h for h in pack['records']}
            official=dict((i,json.loads(r)) for i,r in conn.execute('SELECT id,data FROM official'))
            if version!=(pack['version'],) or records!=expected or official!=expected:return False
            # Import only validated rows, not the source database schema or executable SQL.
            with store.db:
                store.db.execute('CREATE TABLE official (id TEXT PRIMARY KEY, data TEXT NOT NULL)')
                store.db.execute('CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
                rows=[(i,json.dumps(h)) for i,h in expected.items()]
                store.db.executemany('INSERT INTO hymns VALUES (?,?)',rows)
                store.db.executemany('INSERT INTO official VALUES (?,?)',rows)
                store.db.execute("INSERT INTO metadata VALUES ('version',?)",(pack['version'],))
            return True
        finally:conn.close()
    except (sqlite3.Error,ValueError,OSError):return False

def release(root=ROOT, out=None):
    path=compile_db(root)
    pack,mf=snapshot(root)
    out=out or root/'release-assets';out.mkdir(parents=True,exist_ok=True)
    assets={'catalogue.sqlite':path,'library.hymnupdate':root/'data/library.hymnupdate','manifest.json':root/'data/manifest.json'}
    import shutil
    shutil.copyfile(assets['library.hymnupdate'],out/'SimpleHymns-Library.hymnupdate')
    manifest={'library_version':pack['version'],'software_version':VERSION,'records':len(pack['records']),'hymns':len({group(h) for h in pack['records'] if h['id']!='notice'}),'visible_groups':len({group(h) for h in pack['records'] if h['id']!='notice' and not hidden(h)}),'sha256':{name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in assets.items()}}
    (out/'database-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    with zipfile.ZipFile(out/'SimpleHymns-Database.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name,p in assets.items():z.write(p,name)
        z.write(out/'database-manifest.json','database-manifest.json')
    print(json.dumps(manifest,indent=2))
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['compile','release','stats'])
    a=parser.parse_args()
    if a.command=='compile':print(compile_db())
    elif a.command=='release':release()
    else:
        p,_=snapshot(ROOT);print(json.dumps({'records':len(p['records']),'groups':len({group(h) for h in p['records'] if h['id']!='notice'}),'version':p['version']}))
