"""Dated, portable service snapshots. No network operations."""
import datetime as dt
import json
import pathlib
import uuid


def make(items, date, name, ident, validate):
    date = dt.date.fromisoformat(date).isoformat()
    if not isinstance(name,str) or not name.strip() or len(name)>150: raise ValueError('Enter a service name (up to 150 characters).')
    ident = str(uuid.UUID(ident))
    if not isinstance(items,list) or len(items)>1000: raise ValueError('Invalid service items')
    return {'version':3,'format':'SimpleHymns service','date':date,'name':name.strip(),'id':ident,'items':[validate(h) for h in items]}


def read(obj, validate):
    if not isinstance(obj,dict) or obj.get('version') not in (1,2,3): raise ValueError('Unsupported service file')
    if obj.get('version')==3 and obj.get('format')!='SimpleHymns service': raise ValueError('Invalid service format')
    return make(obj['items'],obj.get('date',dt.date.today().isoformat()),obj.get('name','Church service'),obj.get('id',str(uuid.uuid4())),validate)


def list_day(folder,date,validate):
    result=[]
    for p in pathlib.Path(folder).glob(date+'-*.simplehymns'):
        try:
            obj=read(json.loads(p.read_text(encoding='utf-8')),validate)
            if obj['date']==date: result.append((p,obj))
        except (OSError,ValueError,KeyError,TypeError): continue
    return sorted(result,key=lambda pair:pair[1]['name'].casefold())
