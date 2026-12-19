import unittest,tempfile,pathlib,json,shutil,hashlib
from pipeline import publish,selected,summarize
from app import ROOT,validate
from updates import decode
class PipelineTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=pathlib.Path(self.tmp.name);shutil.copytree(ROOT/'data',self.root/'data');(self.root/'catalogue-approvals').mkdir()
 def tearDown(self):self.tmp.cleanup()
 def entry(self,**kw):
  return dict(hymn=validate(dict(id='test-pipeline-1',title='Synthetic test title',text='Synthetic first line\nSynthetic second line',author='Test (1700–1750)')),source='test fixture',row=1,approved=True,wording_checked=True,uk_rights_evidence='Synthetic fixture only')|kw
 def write(self,entries):
  (self.root/'catalogue-approvals'/'batch.json').write_text(json.dumps({'candidates':entries}))
 def test_publish_and_repeat(self):
  self.write([self.entry()]);self.assertEqual(publish(self.root),1);m=json.loads((self.root/'data/manifest.json').read_text(encoding='utf-8'));b=(self.root/'data/library.hymnupdate').read_bytes();self.assertEqual(hashlib.sha256(b).hexdigest(),m['sha256']);self.assertEqual(decode(b)['version'],m['library_version']);self.assertEqual(publish(self.root),0);self.assertEqual(b,(self.root/'data/library.hymnupdate').read_bytes())
 def test_unapproved(self):
  self.write([self.entry(approved=False)]);self.assertEqual(publish(self.root),0)
 def test_incomplete_approval(self):
  self.write([self.entry(uk_rights_evidence='')]);before=(self.root/'data/library.hymnupdate').read_bytes()
  with self.assertRaises(ValueError):publish(self.root)
  self.assertEqual(before,(self.root/'data/library.hymnupdate').read_bytes())
 def test_summary_no_lyrics(self):
  report={'candidates':[self.entry()]};out=summarize(report);self.assertNotIn('Synthetic second line',json.dumps(out));self.assertIn('historical author',out['records'][0]['screening'])
 def test_selection(self):
  self.assertEqual(len(selected({'candidates':[self.entry(),self.entry(approved=False)]})['candidates']),1)
 def test_variant(self):
  e=self.entry(); v=self.entry(hymn=validate(dict(id='test-pipeline-2',title=e['hymn']['title'],text='Synthetic first line\nExtra verse')),version_of=e['hymn']['id'],version_label='Alternate');self.write([v,e]);self.assertEqual(publish(self.root),2)
 def test_reject_unresolved_duplicate(self):
  e=self.entry();v=self.entry(hymn=validate(dict(e['hymn'],id='test-pipeline-2',text='Different wording')));self.write([e,v]);with_error=False
  try:publish(self.root)
  except ValueError:with_error=True
  self.assertTrue(with_error)
