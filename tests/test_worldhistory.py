import json
from pathlib import Path
import unittest

from compiler import worldhistory as world


class WorldHistoryTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        root = self.base/world.SOURCE
        self.data = json.loads((root/'review.json').read_text())
        self.index = json.loads((root/'index.json').read_text())

    def test_every_chapter_and_page(self):
        audit = list(world.audit(self.data,self.index))
        self.assertEqual(len(audit),826)
        reasons = {(role,p):reason for role,p,reason in audit}
        self.assertEqual(len(reasons),826)
        self.assertEqual(reasons['ancient',106],'unselected in ashoka')
        rooms,_ = world.check(self.base)
        self.assertEqual(len(rooms),24)
        for i,room in enumerate(self.data['rooms']):
            key = room['id']
            self.assertEqual('practice' in rooms[key],i>=4)
            reader = world.VOLUMES[room['volume']-1]
            for j,item in enumerate(room['items'],1):
                for role,p in [(reader,p) for p in item['pages']]+[('guide',item['guide'])]:
                    self.assertIn(f'{key} Q{j}',reasons[role,p])
                    target = self.data['documents'][role]['url']+f'#page={p}'
                    self.assertTrue(any(ref['url']==target and f'Q{j}' in ref['label']
                                        for ref in rooms[key]['sources']))

    def test_missing_chapter(self):
        self.index.pop()
        with self.assertRaisesRegex(ValueError,'chapter coverage'):
            world.generate(self.data,self.index)

    def test_key_drift(self):
        self.data['rooms'][0]['items'][0]['key']='another answer'
        with self.assertRaisesRegex(ValueError,'source drift'):
            world.generate(self.data,self.index)

    def test_wrong_chapter_even_if_index_matches(self):
        self.data['rooms'][0]['items'][0]['pages']=[32]
        self.index[0]['questions'][0]['pages']=[32]
        with self.assertRaisesRegex(ValueError,'outside chapter'):
            world.generate(self.data,self.index)
