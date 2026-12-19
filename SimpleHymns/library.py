"""Merge official snapshots without overwriting local edits or importing service songs."""
import json
from catalogue import Index

def merge(store,pack,validate,duplicate):
    rows=[validate(x) for x in pack['records']]
    ids=set(); index=Index()
    for i,h in enumerate(rows):
        if h['id'] in ids or index.blocking(h): raise ValueError('Duplicate in update: '+h['title'])
        ids.add(h['id']); index.add(h)
    db=store.db
    db.execute('CREATE TABLE IF NOT EXISTS official (id TEXT PRIMARY KEY, data TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)');db.commit()
    old=db.execute("SELECT value FROM metadata WHERE key='version'").fetchone()
    if old and pack['version']<old[0]: raise ValueError('Older library update refused')
    current={h['id']:h for h in store.all()}; index=Index(current.values()); added=changed=skipped=0
    with db:
        for h in rows:
            ident=h['id']; existing=current.get(ident)
            prior=db.execute('SELECT data FROM official WHERE id=?',(ident,)).fetchone()
            if existing and existing!=h and (not prior or validate(json.loads(prior[0]))!=validate(existing)): skipped+=1;continue
            if not existing and prior: skipped+=1;continue # preserve local deletion
            if index.blocking(h): skipped+=1;continue
            if existing!=h:
                db.execute('INSERT OR REPLACE INTO hymns VALUES (?,?)',(ident,json.dumps(h)))
                if existing:index.remove(existing)
                index.add(h);current[ident]=h
                if existing: changed+=1
                else: added+=1
            db.execute('INSERT OR REPLACE INTO official VALUES (?,?)',(ident,json.dumps(h)))
        db.execute("INSERT OR REPLACE INTO metadata VALUES ('version',?)",(pack['version'],))
    return added,changed,skipped

def version(store):
    try:
        row=store.db.execute("SELECT value FROM metadata WHERE key='version'").fetchone();return row[0] if row else 'Starter'
    except Exception:return 'Starter'
