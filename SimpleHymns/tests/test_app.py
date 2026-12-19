import unittest, tempfile, pathlib, json, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import slides, normalise, validate, Store, atomic
class Tests(unittest.TestCase):
 def test_slides(self):
  self.assertEqual(slides('a\nb\n\nc'),['a\nb','c'])
  self.assertEqual(len(slides('\n'.join(map(str,range(7))))),2)
 def test_import(self):
  h=normalise({'id':1,'title':'Example','verses':[['a'],['b']],'chorus':['c']})
  self.assertEqual(slides(h['text']),['a','c','b','c'])
 def test_invalid(self):
  with self.assertRaises(ValueError):validate({'id':'a','title':'','text':'x'})
 def test_store(self):
  with tempfile.TemporaryDirectory() as d:
   s=Store(pathlib.Path(d)/'db'); h=dict(id='1',title='Example',text='a');s.put(h);self.assertEqual(len(s.all()),1);s.delete('1');self.assertEqual(s.all(),[]);s.db.close()
 def test_save(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'file.json';atomic(p,{'items':[]});self.assertEqual(json.loads(p.read_text(encoding='utf-8')),{'items':[]})
if __name__=='__main__':unittest.main()
