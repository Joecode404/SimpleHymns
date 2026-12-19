"""Structured lyrics with a backward-compatible expanded text representation."""
import re

def blocks(text):
    return [s.strip() for s in re.split(r'\n\s*\n',text.strip()) if s.strip()]

def structure(text):
    parts=[]; order=[]; seen={}
    for block in blocks(text):
        if block not in seen:
            ident='v'+str(len(parts)+1); seen[block]=ident
            parts.append({'id':ident,'label':'Verse '+str(len(parts)+1),'text':block})
        order.append(seen[block])
    return parts,order

def expand(parts,order):
    lookup={}
    for p in parts:
        if not isinstance(p,dict) or not all(isinstance(p.get(k),str) and p[k].strip() for k in ('id','label','text')) or p['id'] in lookup:raise ValueError('Invalid lyric section')
        lookup[p['id']]=p['text'].strip()
    if not isinstance(order,list) or not order or any(not isinstance(k,str) or k not in lookup for k in order):raise ValueError('Invalid singing order')
    return '\n\n'.join(lookup[k] for k in order)

def attach(h,parts,order):
    return dict(h,parts=parts,sequence=order,text=expand(parts,order))

def get(h):
    if h.get('parts') and h.get('sequence') and expand(h['parts'],h['sequence'])==h['text'].strip():return h['parts'],h['sequence']
    return structure(h['text'])

def with_chorus(h,verses,chorus):
    parts=[{'id':f'v{i+1}','label':f'Verse {i+1}','text':v} for i,v in enumerate(verses)]+[{'id':'c','label':'Chorus','text':chorus}]
    return attach(h,parts,[k for i in range(len(verses)) for k in (f'v{i+1}','c')])
