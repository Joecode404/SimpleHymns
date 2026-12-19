"""Indexed exact/title/first-line matching; ambiguous records go to review."""
import unicodedata

def key(text):
    return ''.join(c for c in unicodedata.normalize('NFKD',text.casefold()) if c.isalnum())

def keys(h):
    title=key(h['title']); text=key(h['text']); first=key(h['text'].strip().splitlines()[0]); author=key(h.get('author',''))
    return [('text',text),('title',title),*([('first',first)] if len(first)>15 else [])]

class Index:
    def __init__(self,rows=()):
        self.buckets={}; self.ids={}
        for h in rows:self.add(h)
    def add(self,h):
        self.ids[h['id']]=h
        for k in keys(h):self.buckets.setdefault(k,set()).add(h['id'])
    def remove(self,h):
        self.ids.pop(h['id'],None)
        for k in keys(h):self.buckets[k].discard(h['id'])
    def matches(self,h):
        ids=set().union(*(self.buckets.get(k,set()) for k in keys(h)));ids.discard(h['id']);return [self.ids[i] for i in sorted(ids)]
    def blocking(self,h):
        """Only explicitly grouped, different wording versions can coexist."""
        group=h.get('version_of') or h['id']
        return [m for m in self.matches(h) if key(m['text'])==key(h['text']) or ((m.get('version_of') or m['id'])!=group and not (h.get('distinct_identity')=='yes' or m.get('distinct_identity')=='yes'))]
