import unittest,tempfile,pathlib,json,hashlib
from unittest.mock import patch
from app import Store,validate,duplicate,ROOT
import updates,library
class UpdateTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.s=Store(pathlib.Path(self.tmp.name)/'db')
 def tearDown(self): self.s.db.close();self.tmp.cleanup()
 def pack(self,version,rows):return {'format':'SimpleHymns library','version':version,'records':rows}
 def test_merge_preserves_local(self):
  h=validate(dict(id='a',title='Example',text='Original text'));library.merge(self.s,self.pack('2026.12.001',[h]),validate,duplicate)
  corrected=dict(h,text='Corrected text');self.assertEqual(library.merge(self.s,self.pack('2026.12.002',[corrected]),validate,duplicate),(0,1,0))
  self.s.put(dict(corrected,text='Local edit'));library.merge(self.s,self.pack('2026.12.003',[dict(h,text='Another correction')]),validate,duplicate);self.assertEqual(self.s.all()[0]['text'],'Local edit')
 def test_duplicate_rejected(self):
  h=dict(id='a',title='Example',text='Original text');
  with self.assertRaises(ValueError):library.merge(self.s,self.pack('2026.12.001',[h,dict(h,id='b')]),validate,duplicate)
  self.assertEqual(self.s.all(),[])
 def test_offline_pack(self):
  with patch('urllib.request.urlopen',side_effect=AssertionError('network')):
   p=updates.decode(updates.read_bytes(ROOT/'data/library.hymnupdate'));library.merge(self.s,p,validate,duplicate);self.assertEqual(len(self.s.all()),len(p['records']))
 def test_manifest_checksum(self):
  m=json.loads((ROOT/'data/manifest.json').read_text(encoding='utf-8'));data=(ROOT/'data/library.hymnupdate').read_bytes();self.assertEqual(hashlib.sha256(data).hexdigest(),m['sha256'])
  with patch('updates.fetch',return_value=b'bad'):
   with self.assertRaises(ValueError):updates.download(m,'https://raw.githubusercontent.com/example/repo/main/data/')
 def test_older(self):
  library.merge(self.s,self.pack('2026.12.002',[]),validate,duplicate)
  with self.assertRaises(ValueError):library.merge(self.s,self.pack('2026.12.001',[]),validate,duplicate)
