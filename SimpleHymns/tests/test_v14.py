import unittest,json
from app import ROOT
from catalogue import Index
from seasonal import categories,select
class SeasonalTests(unittest.TestCase):
 def setUp(self):self.rows=json.loads((ROOT/'data/starter.json').read_text(encoding='utf-8'))
 def test_unique(self):
  idx=Index()
  for h in self.rows:
   self.assertNotIn(h['id'],idx.ids);self.assertFalse(idx.blocking(h));idx.add(h)
 def test_christmas(self):self.assertTrue(select(self.rows,'silent night','Christmas'))
 def test_easter(self):self.assertTrue(select(self.rows,'day of resurrection','Easter'))
 def test_harvest(self):self.assertTrue(select(self.rows,'plough','Harvest & thanksgiving'))
 def test_methodist(self):self.assertTrue(select(self.rows,'and can it be','Methodist heritage'))
 def test_overlap(self):self.assertIn('Methodist heritage',categories(next(h for h in self.rows if h['title']=='Hail the day that sees him rise')))
