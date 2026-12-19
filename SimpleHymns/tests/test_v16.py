import unittest, uuid
from app import validate, slides
from session_editor import edited_item
import sessions
class SessionEditTests(unittest.TestCase):
 def setUp(self): self.h=validate(dict(id='h1',title='Example',text='Original verse'))
 def test_private_edit(self):
  revised=edited_item(self.h,'New wording\n\nSecond verse',validate)
  self.assertEqual(self.h['text'],'Original verse');self.assertEqual(slides(revised['text']),['New wording','Second verse']);self.assertEqual(revised['id'],self.h['id'])
 def test_export(self):
  revised=edited_item(self.h,'New wording',validate)
  p=sessions.make([revised],'2027-09-11','Morning',str(uuid.uuid4()),validate)
  self.assertEqual(sessions.read(p,validate)['items'][0]['text'],'New wording')
 def test_empty(self):
  with self.assertRaises(ValueError):edited_item(self.h,'  ',validate)
