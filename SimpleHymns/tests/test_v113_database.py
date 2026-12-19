import copy, hashlib, json, pathlib, sqlite3, tempfile, unittest, zipfile
from unittest.mock import patch
from app import ROOT, Store, validate, duplicate, slides
from pipeline import publish
from database_tools import compile_db, release, seed, snapshot, strict_record
from build_catalogue import convert, stage
import library, updates, shutil

class RepositoryDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
        # Use the frozen baseline, not the current published catalogue; future
        # approved batches must not alter fixture counts or approval tests.
        for name in ('data','database','database/approved','catalogue-approvals'):
            (self.root/name).mkdir(exist_ok=True)
        shutil.copyfile(ROOT/'database/hymns.json', self.root/'database/hymns.json')
        rows=json.loads((self.root/'database/hymns.json').read_text(encoding='utf-8'))
        (self.root/'database/custom_hymns.json').write_text('{"candidates":[]}')
        (self.root/'database/corrections.json').write_text('[]')
        (self.root/'data/starter.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
        payload=json.dumps({'format':'SimpleHymns library','version':'2026.12.010','records':rows},ensure_ascii=False,separators=(',',':')).encode()
        (self.root/'data/library.hymnupdate').write_bytes(payload)
        (self.root/'data/manifest.json').write_text(json.dumps({'library_version':'2026.12.010','software_version':updates.VERSION,'sha256':hashlib.sha256(payload).hexdigest()}))
    def entry(self,**kw):
        return dict(hymn={'id':'test-v113-fixture','title':'Synthetic fixture hymn v113','author':'Synthetic test','text':'First made-up line\nSecond made-up line\n\nThird made-up line\nFourth made-up line'},
                    source='Synthetic fixture only (not a real hymn)',reviewed_by='Test runner',uk_rights_basis='permission-to-redistribute',uk_rights_evidence='Test fixture only',redistribution_checked=True,approved=True,wording_checked=True,expected_verse_count=2)|kw
    def write(self,*entries):
        (self.root/'database/custom_hymns.json').write_text(json.dumps({'candidates':list(entries)}))
    def correct(self,entry):
        (self.root/'database/corrections.json').write_text(json.dumps([entry]))
    def unchanged_failure(self):
        p=self.root/'data/library.hymnupdate';before=p.read_bytes()
        with self.assertRaises(ValueError):publish(self.root)
        self.assertEqual(p.read_bytes(),before)
    def test_unapproved_never_published(self):
        self.write(self.entry(approved=False));self.assertEqual(publish(self.root),0)
    def test_approval_then_idempotent(self):
        self.write(self.entry());self.assertEqual(publish(self.root),1)
        p,m=snapshot(self.root);self.assertEqual(len(p['records']),101)
        self.assertIn('Test runner',p['records'][-1]['rights'])
        self.assertEqual(publish(self.root),0);self.assertEqual(snapshot(self.root)[1],m)
    def test_missing_rights_basis(self):
        self.write(self.entry(uk_rights_basis=''));self.unchanged_failure()
    def test_missing_redistribution(self):
        self.write(self.entry(redistribution_checked=False));self.unchanged_failure()
    def test_missing_reviewer(self):
        self.write(self.entry(reviewed_by=''));self.unchanged_failure()
    def test_wrong_verse_count(self):
        self.write(self.entry(expected_verse_count=5));self.unchanged_failure()
    def test_bad_baseline_rejected(self):
        p=self.root/'database/hymns.json';rows=json.loads(p.read_text(encoding='utf-8'));rows[0]['text']='Unauthorised change';p.write_text(json.dumps(rows));self.unchanged_failure()
    def test_exact_duplicate_rejected_even_variant(self):
        h=snapshot(self.root)[0]['records'][0];e=self.entry(hymn=dict(h,id='new-duplicate'),expected_verse_count=__import__('quality').verse_count(h),version_of=h['id'],version_label='Duplicate')
        self.write(e);self.unchanged_failure()
    def test_approved_batch_directory(self):
        (self.root/'database/approved/batch.json').write_text(json.dumps({'candidates':[self.entry()]}))
        self.assertEqual(publish(self.root),1)
    def test_removed_approval_rejected(self):
        self.write(self.entry());publish(self.root);self.write();self.unchanged_failure()
    def test_correction_and_local_edit_preserved(self):
        self.write(self.entry());publish(self.root);before=snapshot(self.root)[0]
        store=Store(self.root/'local.sqlite');self.addCleanup(store.db.close)
        library.merge(store,before,validate,duplicate)
        h=next(x for x in store.all() if x['id']=='test-v113-fixture')
        store.put(dict(h,text='My local wording'))
        e=self.entry(id=h['id'],changes={'text':'New first verse\n\nNew second verse'});e.pop('hymn')
        self.correct(e);self.assertEqual(publish(self.root),0);after=snapshot(self.root)[0]
        self.assertGreater(after['version'],before['version'])
        self.assertEqual(after['records'][-1]['text'],e['changes']['text'])
        library.merge(store,after,validate,duplicate)
        self.assertEqual(next(x for x in store.all() if x['id']==h['id'])['text'],'My local wording')
        self.assertEqual(publish(self.root),0)
        self.assertEqual(snapshot(self.root)[0]['version'],after['version'])
    def test_compiled_and_seed_offline(self):
        pack,_=snapshot(self.root)
        with patch('urllib.request.urlopen',side_effect=AssertionError('Unexpected networking')):
            compiled=compile_db(self.root)
            store=Store(self.root/'fresh.sqlite');self.addCleanup(store.db.close)
            self.assertTrue(seed(store,compiled,pack))
            self.assertEqual(library.version(store),pack['version'])
            self.assertEqual(len(store.all()),len(pack['records']))
            self.assertFalse(seed(store,compiled,pack))
        with sqlite3.connect(compiled) as conn:
            self.assertEqual(conn.execute('PRAGMA integrity_check').fetchone()[0],'ok')
            self.assertEqual(conn.execute('SELECT count(*) FROM catalogue_search').fetchone()[0],len(pack['records']))
    def test_compiled_mismatch_falls_back(self):
        pack,_=snapshot(self.root);compiled=compile_db(self.root)
        conn=sqlite3.connect(compiled)
        with conn:conn.execute("UPDATE hymns SET data='{}' WHERE id=(SELECT id FROM hymns LIMIT 1)")
        conn.close()
        store=Store(self.root/'fresh.sqlite');self.addCleanup(store.db.close)
        self.assertFalse(seed(store,compiled,pack))
        library.merge(store,pack,validate,duplicate);self.assertEqual(len(store.all()),len(pack['records']))
    def test_release_zip_manifest(self):
        out=self.root/'release-assets';m=release(self.root,out)
        with zipfile.ZipFile(out/'SimpleHymns-Database.zip') as z:
            self.assertIsNone(z.testzip())
            for name,sha in m['sha256'].items():self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),sha)
            self.assertEqual(z.read('library.hymnupdate'),(out/'SimpleHymns-Library.hymnupdate').read_bytes())
    def test_manual_update_only(self):
        with patch('urllib.request.urlopen',side_effect=AssertionError('Unexpected network')):
            pack,_=snapshot(self.root)
            store=Store(self.root/'usb.sqlite');self.addCleanup(store.db.close)
            library.merge(store,updates.decode((self.root/'data/library.hymnupdate').read_bytes()),validate,duplicate)
            self.assertEqual(library.version(store),pack['version'])

class ImportIntegrityTests(unittest.TestCase):
    def test_plain_verse_refrain_not_lost(self):
        h=convert({'title':'Test fixture','verses':['First stanza','Second stanza'],'chorus':['Repeat line']},'fixture')
        self.assertEqual(slides(h['text']),['First stanza','Repeat line','Second stanza','Repeat line'])
    def test_mismatched_structured_text_fails(self):
        with self.assertRaises(ValueError):strict_record({'id':'test','title':'Fixture','text':'Wrong lyrics','parts':[{'id':'v','label':'Verse 1','text':'Original lyrics'}],'sequence':['v']})
    def test_unused_lyric_sections_fail(self):
        with self.assertRaises(ValueError):strict_record({'id':'test','title':'Fixture','text':'One','parts':[{'id':'v1','label':'Verse 1','text':'One'},{'id':'v2','label':'Verse 2','text':'Two'}],'sequence':['v1']})
    def test_cross_source_exact_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            a=pathlib.Path(d)/'a.json';b=pathlib.Path(d)/'b.json'
            h={'title':'Synthetic common hymn','text':'Identical test stanza\nNext line'}
            a.write_text(json.dumps([h]));b.write_text(json.dumps([dict(h,title='Different title')]))
            report=stage([(a,'Source A'),(b,'Source B')],[])
            self.assertEqual(len(report['candidates']),1)
            self.assertEqual(report['exact_duplicates'],1)
