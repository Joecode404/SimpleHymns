import json,pathlib,tempfile,unittest,hashlib,sqlite3,importlib.util
from source_adapters import labelled,ocd_row
from historical_sources import watts_strict,add_pinned
from build_catalogue import convert,stage
from hymn_parts import expand
from catalogue import key
ROOT=pathlib.Path(__file__).resolve().parents[1]
class ExpansionTests(unittest.TestCase):
    def test_explicit_refrain(self):
        parts,seq,text=labelled('1. First verse\nSecond line\n\nRefrain: Sing together\nWith joy\n\n2. Another verse\nAnother line\n[Refrain]')
        self.assertEqual(text.count('Sing together'),2)
        self.assertEqual(expand(parts,seq),text)
    def test_missing_refrain(self):
        with self.assertRaises(ValueError):labelled('1. First verse\nSecond line\n[Refrain]')
    def test_hymnary_source_fields(self):
        r=ocd_row({'language':'mul','license':'public-domain','record_id':'x','source_fields':[{'label':'Title','value':'Example'},{'label':'Full text','value':'1. First verse\nSecond line\n\n2. Last verse\nLast line'},{'label':'Author death','value':'1748'}]})
        self.assertEqual(r['language'],'mul')
        self.assertEqual(r['source_metadata']['author_death'],'1748')
        self.assertTrue(convert(r,'test')['rights'].startswith('UNREVIEWED'))
    def test_non_hymn_skipped(self):
        self.assertIsNone(ocd_row({'source_unit_kind':'historical-apparatus','language':'en'}))
        self.assertIsNone(ocd_row({'language':'nl','text':'sample'}))
    def test_watts_pin_and_verses(self):
        raw=(ROOT/'database/historical/watts-1818.txt').read_text(encoding='utf8')
        rows,rejected=watts_strict(raw)
        self.assertGreater(len(rows),300)
        self.assertTrue(rejected)
        with self.assertRaises(ValueError):watts_strict(raw+'changed')
        base=json.loads((ROOT/'database/hymns.json').read_text(encoding='utf8'))
        all_rows,stats=add_pinned(ROOT,base)
        self.assertEqual(stats['added'],310)
        self.assertEqual(len(all_rows),410)
        self.assertEqual(len(set(key(h['text']) for h in all_rows)),410)
    def test_registry(self):
        sources=json.loads((ROOT/'database/sources.json').read_text())
        self.assertEqual(len(sources),10)
        self.assertTrue(all(x['url'].startswith('https://') for x in sources.values()))
    def test_stage_duplicate(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/'example.jsonl';r={'title':'Example hymn','text':'First verse here\nSecond line\n\nThird line\nFourth line'}
            p.write_text(json.dumps(r)+'\n'+json.dumps(r))
            report=stage([(p,'test')],[])
            self.assertEqual(report['exact_duplicates'],1)
            self.assertEqual(len(report['candidates']),1)
            self.assertFalse(report['candidates'][0]['approved'])
    def test_pages_no_broken_installer(self):
        spec=importlib.util.spec_from_file_location('build_site',ROOT/'website/build_site.py')
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        template=(ROOT/'website/index.html').read_text()
        pending=mod.render(template,'example/SimpleHymns',{})
        self.assertNotIn('SimpleHymns-Setup.exe',pending)
        ready=mod.render(template,'example/SimpleHymns',{'tagName':'v1.14.0','assets':[{'name':'SimpleHymns-Setup.exe'},{'name':'SimpleHymns-Library.hymnupdate'}]})
        self.assertIn('https://github.com/example/SimpleHymns/releases/latest/download/SimpleHymns-Setup.exe',ready)
        self.assertIn('SimpleHymns-Library.hymnupdate',ready)
        self.assertNotIn('DOWNLOAD_STATUS',ready)
        self.assertNotIn('REPOSITORY_URL',ready)
