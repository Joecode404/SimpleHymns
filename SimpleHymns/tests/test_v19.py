import unittest,json,tempfile,pathlib,uuid
from app import validate,slides,Store,ROOT,duplicate
from hymn_parts import get,attach,with_chorus
from build_catalogue import convert
import sessions,library,updates
class SequenceTests(unittest.TestCase):
 def test_chorus_roundtrip(self):
  h=validate(with_chorus(dict(id='a',title='Test'),['First verse','Second verse'],'Refrain'))
  self.assertEqual(slides(h['text']),['First verse','Refrain','Second verse','Refrain'])
  self.assertEqual(len(h['parts']),3)
  obj=sessions.make([h],'2027-09-11','Morning',str(uuid.uuid4()),validate)
  self.assertEqual(sessions.read(obj,validate)['items'][0],h)
 def test_edited_order(self):
  h=with_chorus(dict(id='a',title='Test'),['First verse','Second verse'],'Refrain');parts,seq=get(h)
  self.assertEqual(slides(validate(attach(h,parts,['c','v2','c']))['text']),['Refrain','Second verse','Refrain'])
 def test_import_refrain(self):
  h=convert({'title':'Test','stanzas':[{'lines':['First verse']},{'lines':['Second verse']}],'refrain':['Refrain']},'test')
  self.assertEqual(slides(h['text']),['First verse','Refrain','Second verse','Refrain'])
 def test_repaired(self):
  rows=json.loads((ROOT/'data/starter.json').read_text(encoding='utf-8'));h=next(h for h in rows if h['title']=='Blessed assurance');self.assertEqual(len(h['sequence']),6);self.assertEqual(h['sequence'].count('c'),3)
  self.assertEqual(len(next(h for h in rows if h['id']=='uk-7-eight')['sequence']),8)
 def test_upgrade_preserves_local(self):
  old={'version':'2026.12.008','records':[dict(id='a',title='Test',text='Old verse')]}
  with tempfile.TemporaryDirectory() as d:
   store=Store(pathlib.Path(d)/'lib');library.merge(store,old,validate,duplicate)
   h=store.all()[0];store.put(dict(h,text='Local wording'))
   new={'version':'2026.12.009','records':[dict(h,text='Official replacement')]};library.merge(store,new,validate,duplicate)
   self.assertEqual(next(x for x in store.all() if x['id']==h['id'])['text'],'Local wording');store.db.close()

 def test_openlyrics(self):
  from openlyrics_import import parse
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'song.xml';p.write_text('<song><properties><titles><title>Test</title></titles><verseOrder>v1 c1 v2 c1</verseOrder></properties><lyrics><verse name="v1"><lines>First<br/>verse</lines></verse><verse name="v2"><lines>Second verse</lines></verse><verse name="c1"><lines>Refrain</lines></verse></lyrics></song>')
   h=validate(parse(p,'a'));self.assertEqual(h['sequence'],['v1','c1','v2','c1']);self.assertEqual(slides(h['text']),['First\nverse','Refrain','Second verse','Refrain'])
 def test_wording_keeps_chorus_labels(self):
  from session_editor import edited_item
  h=with_chorus(dict(id='a',title='Test'),['First verse','Second verse'],'Refrain');r=edited_item(h,h['text'].replace('Refrain','New refrain'),validate);self.assertEqual(r['sequence'][1],r['sequence'][3]);self.assertEqual(r['parts'][1]['label'],'Chorus')
