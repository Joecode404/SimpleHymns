import unittest,json
from app import ROOT,slides
from quality import hidden,preferred,verse_count
from hymn_parts import with_chorus
from pipeline import summarize
class QualityTests(unittest.TestCase):
 def test_short_hidden_not_deleted(self):
  h={'id':'short','title':'Short','text':'First\n\nSecond','completeness':'Historical selection — completeness not checked'}
  self.assertTrue(hidden(h));self.assertFalse(hidden(dict(h,completeness='Reviewed wording and singing order')));self.assertFalse(hidden(dict(h,completeness='Local wording — user supplied')))
 def test_short_doxology(self):
  self.assertFalse(hidden({'id':'pd-doxology','text':'Praise God','completeness':'Historical selection — completeness not checked'}))
 def test_group_prefers_longer(self):
  a={'id':'a','title':'A','text':'One\n\nTwo'};b=dict(a,id='b',version_of='a',text='One\n\nTwo\n\nThree');self.assertEqual(preferred([a,b]),[b])
 def test_chorus_preserved(self):
  h=with_chorus({'id':'a','title':'A'},['Verse one','Verse two'],'Chorus');self.assertEqual(verse_count(h),2);self.assertEqual(slides(h['text']),['Verse one','Chorus','Verse two','Chorus'])
 def test_christmas_repairs(self):
  rows=json.loads((ROOT/'data/starter.json').read_text(encoding='utf-8'));a=next(h for h in rows if h['id']=='hist-8847bb78c2b5d85a');b=next(h for h in rows if h['id']=='pd-948d0ae52a3c53e6');self.assertEqual(verse_count(a),4);self.assertEqual(a['sequence'].count('c'),4);self.assertEqual(verse_count(b),5);self.assertFalse(hidden(a));self.assertFalse(hidden(b))
 def test_review_report_quality(self):
  h={'id':'a','title':'A','text':'One','completeness':'Imported — verify all verses and refrain order'};r=summarize({'candidates':[{'hymn':h,'source':'fixture','row':1}]})['records'][0];self.assertTrue(r['short_selection_flag']);self.assertEqual(r['verse_count'],1);self.assertNotIn('text',r)
