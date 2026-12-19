import unittest
from hymn_search import Search,normal
class SearchTests(unittest.TestCase):
 def setUp(self):self.s=Search([dict(id='1',title='Amazing Grace',number='StF 440',author='John Newton',text='My Saviour'),dict(id='2',title='Silent Night',number='',author='Mohr',text='Christmas night')])
 def test_title(self):self.assertEqual(self.s.find('Amazing grace!')[0]['id'],'1')
 def test_lyrics(self):self.assertEqual(self.s.find('savior')[0]['id'],'1')
 def test_number(self):self.assertEqual(self.s.find('440')[0]['id'],'1')
 def test_author(self):self.assertEqual(self.s.find('Newton')[0]['id'],'1')
 def test_category(self):self.assertEqual([h['id'] for h in self.s.find('','Christmas')],['2'])
