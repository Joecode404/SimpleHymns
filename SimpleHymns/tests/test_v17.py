import unittest,json,pathlib
from catalogue import Index
from fetch_catalogue import watts_rows
from app import validate
from updates import decode
import hashlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
class ExpansionTests(unittest.TestCase):
    def test_bundled(self):
        rows=json.loads((ROOT/'data/starter.json').read_text(encoding='utf-8')); self.assertGreaterEqual(len(rows),100);idx=Index()
        for h in rows:
            validate(h);self.assertNotIn(h['id'],idx.ids);self.assertFalse(idx.blocking(h));idx.add(h)
    def test_manifest(self):
        data=(ROOT/'data/library.hymnupdate').read_bytes();m=json.loads((ROOT/'data/manifest.json').read_text(encoding='utf-8'));self.assertEqual(hashlib.sha256(data).hexdigest(),m['sha256']);self.assertEqual(decode(data)['records'],json.loads((ROOT/'data/starter.json').read_text(encoding='utf-8')))
    def test_watts(self):
        text='Hymn 1:1.\nHeading\n\n1 First line\nSecond line\n\n2 Third line\nFourth line\n\nHymn 1:2.\nHeading\n1 Another line\nLast line\n'
        rows=list(watts_rows(text));self.assertEqual(len(rows),2);self.assertEqual(rows[0]['text'],'First line\nSecond line\n\nThird line\nFourth line')
