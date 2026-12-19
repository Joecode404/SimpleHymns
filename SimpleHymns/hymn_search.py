"""Local ranked search, tolerant of punctuation and British/US spelling."""
import re,unicodedata
from seasonal import categories

def normal(s):
    s=''.join(c for c in unicodedata.normalize('NFKD',str(s).casefold()) if not unicodedata.combining(c))
    s=s.replace('’','').replace("'",'')
    s=re.sub(r'\b(savior|favor|honor|labor|splendor|neighbor|color)\b',lambda m:m[0][:-2]+'our',s)
    return ' '.join(re.findall(r'\w+',s))

class Search:
    def __init__(self,rows):
        self.rows=[(h,normal(h['title']),normal(h.get('number','')),normal(h.get('author','')),normal(h['text']),categories(h)) for h in rows]
    def find(self,q='',category='All hymns'):
        q=normal(q); tokens=q.split(); results=[]
        for h,t,n,a,l,c in self.rows:
            if category!='All hymns' and category not in c:continue
            if not all(x in ' '.join((t,n,a,l)) for x in tokens):continue
            score=0 if not q else 100 if q==t or q==n else 80 if t.startswith(q) else 60 if q in t else 40 if q in a or q in n else 20 if q in l else 10
            results.append((-score,t,h['id'],h))
        return [r[-1] for r in sorted(results,key=lambda r:r[:3])]
