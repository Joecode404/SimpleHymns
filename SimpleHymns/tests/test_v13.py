import json, pathlib, tempfile, unittest, uuid
from unittest.mock import patch
from app import validate, atomic, Store, duplicate, ROOT
import sessions, library, updates, build_catalogue
from catalogue import Index

class CalendarAndCatalogueTests(unittest.TestCase):
 def hymn(self,id='h',title='A hymn',text='A first verse\nSecond line'):
  return validate(dict(id=id,title=title,text=text))
 def test_dated_roundtrip(self):
  with tempfile.TemporaryDirectory() as d:
   date='2027-09-11'; h=self.hymn(); a=sessions.make([h,h],date,'Morning service',str(uuid.uuid4()),validate);b=sessions.make([h],date,'Evening service',str(uuid.uuid4()),validate)
   for obj in (a,b):atomic(pathlib.Path(d)/(date+'-'+obj['id']+'.simplehymns'),obj)
   found=sessions.list_day(d,date,validate);self.assertEqual(len(found),2);self.assertEqual(found[1][1]['items'],[h,h]);self.assertEqual(sessions.list_day(d,'2027-09-12',validate),[])
 def test_legacy(self):
  self.assertEqual(sessions.read({'version':2,'date':'2026-01-01','items':[self.hymn()]},validate)['date'],'2026-01-01')
 def test_invalid_date(self):
  with self.assertRaises(ValueError):sessions.make([],'2027-02-30','Service',str(uuid.uuid4()),validate)
 def test_stage_approve(self):
  base=[self.hymn()]
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'test.json';p.write_text(json.dumps([{'title':'Different name','text':base[0]['text']},{'title':'A hymn','text':'Different lyrics'},{'title':'A new song','text':'Completely new words','author':'Historical author'}]));r=build_catalogue.stage([(p,'https://example.org')],base)
   self.assertEqual(r['exact_duplicates'],1);self.assertEqual(len(r['possible_duplicates']),1);self.assertEqual(len(r['candidates']),1);self.assertEqual(build_catalogue.approve(r,base),base)
   r['candidates'][0].update(approved=True,wording_checked=True,uk_rights_evidence='Test evidence');self.assertEqual(len(build_catalogue.approve(r,base)),2)
 def test_large_index(self):
  data=[self.hymn(str(i),'Title '+str(i),'First line '+str(i)+' and different words') for i in range(5000)];idx=Index(data);self.assertEqual(len(idx.ids),5000);self.assertEqual(len(idx.matches(dict(data[-1],id='other'))),1)
 def test_portable_does_not_write_library(self):
  with tempfile.TemporaryDirectory() as d,patch('urllib.request.urlopen',side_effect=AssertionError('network')):
   store=Store(pathlib.Path(d)/'library.sqlite');obj=sessions.make([self.hymn()],'2027-09-11','Service',str(uuid.uuid4()),validate);sessions.read(obj,validate);self.assertEqual(store.all(),[]);store.db.close()
