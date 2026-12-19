import unittest,tempfile,pathlib,json
from app import slides, validate, Store
from catalogue import Index
from projection import fit
from build_catalogue import convert,approve
import sessions,uuid
class WizardLogicTests(unittest.TestCase):
 def test_balanced(self):
  self.assertEqual([len(x.splitlines()) for x in slides('\n'.join(str(i) for i in range(8)))],[4,4])
 def test_fit(self):
  for w,h in [(1024,768),(1920,1080),(800,600)]:
   n,t=fit('A very long lyric line that should fit within the available screen\n'*5,w,h,lambda s,n:len(s)*n*.6,lambda n:n*1.2)
   self.assertLessEqual(max(len(x)*n*.6 for x in t.split('\n')),w*.90);self.assertLessEqual(len(t.split('\n'))*n*1.2,h*.84)
 def test_versions(self):
  a=validate(dict(id='a',title='A hymn',text='First verse\nSecond line'))
  b=validate(dict(a,id='b',text='First verse\nDifferent second line',version_of='a',version_label='Alternative'))
  idx=Index([a]);self.assertFalse(idx.blocking(b));self.assertTrue(idx.blocking(dict(b,text=a['text'])));self.assertTrue(idx.blocking(dict(b,version_of='other')))
  with tempfile.TemporaryDirectory() as d:
   s=Store(pathlib.Path(d)/'db');self.assertTrue(s.put(a));self.assertTrue(s.put(b));self.assertEqual(len(s.all()),2);s.db.close()
  p=sessions.make([b],'2027-09-11','Morning',str(uuid.uuid4()),validate);self.assertEqual(sessions.read(p,validate)['items'][0],b)
 def test_structured_source(self):
  row={'language':'eng','first_line':'A first line','text':'unstructured','stanzas':[{'lines':['A first line','Second line']},{'lines':['Third line','Fourth line']}], 'source_fields':[{'label':'Author','value':'Historical author'}], 'provenance':{'edition_title':'Example edition'}}
  h=convert(row,'https://example.org');self.assertEqual(h['text'],'A first line\nSecond line\n\nThird line\nFourth line');self.assertEqual(h['author'],'Historical author');self.assertIn('Example edition',h['rights'])
  with self.assertRaises(ValueError):convert(dict(row,language='de'),'https://example.org')
 def test_review_variant(self):
  a=validate(dict(id='a',title='A hymn',text='First verse\nSecond line'));b=validate(dict(a,id='b',text='First verse\nAlternative line'))
  report={'candidates':[],'possible_duplicates':[{'hymn':b,'source':'test','approved':True,'wording_checked':True,'uk_rights_evidence':'example','version_of':'a','version_label':'Alternative'}]}
  self.assertEqual(approve(report,[a])[1]['version_of'],'a')
