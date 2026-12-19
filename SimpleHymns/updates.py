"""Manual-only update transport. No network calls at import or startup."""
import json, hashlib, urllib.request, pathlib, re
MAX_BYTES=100*1024*1024
VERSION='1.14.0'
def read_bytes(path):
    with open(path,'rb') as f: data=f.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES: raise ValueError('File too large')
    return data

def fetch(url):
    if not url.startswith('https://raw.githubusercontent.com/'): raise ValueError('Only configured GitHub raw HTTPS URLs are supported')
    with urllib.request.urlopen(url,timeout=12) as r:
        if not r.geturl().startswith('https://raw.githubusercontent.com/'): raise ValueError('Unexpected redirect')
        data=r.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES: raise ValueError('Download too large')
    return data

def decode(data):
    obj=json.loads(data)
    if obj.get('format')!='SimpleHymns library' or not isinstance(obj.get('records'),list) or not re.fullmatch(r'\d{4}\.\d{2}\.\d{3}',obj.get('version','')): raise ValueError('Invalid library update')
    return obj

def manifest(config):
    repo=config.get('repository','')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo): raise ValueError('Set repository in config.json before checking online.')
    base=f'https://raw.githubusercontent.com/{repo}/main/data/'
    obj=json.loads(fetch(base+'manifest.json'))
    if not re.fullmatch(r'\d{4}\.\d{2}\.\d{3}',obj['library_version']) or not re.fullmatch(r'[a-f0-9]{64}',obj['sha256']): raise ValueError('Invalid manifest')
    return obj,base

def download(man,base):
    data=fetch(base+'library.hymnupdate')
    if hashlib.sha256(data).hexdigest()!=man['sha256']: raise ValueError('Checksum mismatch; check again later')
    obj=decode(data)
    if obj['version']!=man['library_version']: raise ValueError('Version mismatch')
    return obj
