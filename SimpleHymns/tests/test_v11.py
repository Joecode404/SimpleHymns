import unittest, tempfile, pathlib, json, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import Store, duplicate, service_payload, atomic, validate, ROOT
class UpgradeTests(unittest.TestCase):
 def test_library(self):
  rows=json.loads((ROOT/'data/starter.json').read_text(encoding='utf-8')); self.assertGreaterEqual(len(rows),33)
  idx=__import__("catalogue").Index()
  for h in rows:
   validate(h); self.assertFalse(idx.blocking(h));idx.add(h)
 def test_duplicate(self):
  with tempfile.TemporaryDirectory() as d:
   s=Store(pathlib.Path(d)/'db'); h=dict(id='1',title='Amazing Grace',text='Amazing grace how sweet the sound')
   self.assertTrue(s.put(h)); self.assertFalse(s.put(dict(h,id='2',title='AMAZING, GRACE!'))); self.assertFalse(s.put(dict(h,id='3',title='Different title'))); self.assertEqual(len(s.all()),1); s.db.close()
 def test_portable(self):
  with tempfile.TemporaryDirectory() as d:
   h=dict(id='custom',title='Test hymn',text='Verse one\n\nVerse two'); p=pathlib.Path(d)/'service.simplehymns'; atomic(p,service_payload([h,h])); items=json.loads(p.read_text(encoding='utf-8'))['items']; self.assertEqual(items,[validate(h),validate(h)])
