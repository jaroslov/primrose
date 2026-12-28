import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from compiler import earnest
from compiler.proposals import S, W


class EarnestTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        self.data = earnest.inventory(self.base)
        self.index = json.loads((self.base/earnest.SOURCE/'passages.json').read_text())

    def test_question_to_key(self):
        rooms,_ = earnest.check(self.base)
        for room in self.data['rooms']:
            key = room['id']
            node = ET.parse(self.base/'worksheets/earnest'/f'{key}.xml')
            links = {s['url'] for s in rooms[key]['sources']}
            for i,item in enumerate(room['items'],1):
                ref = node.find(f".//{S}assessment[@id='{i}']")
                task = node.find(f".//{W}item[@id='{i}']")
                self.assertEqual((task.text,task.get('answer')),(item['prompt'],item['marks']))
                for role,attr in [('activity','page'),('teacher','key')]:
                    self.assertEqual(int(ref.get(attr)),item[role])
                    self.assertIn(self.data['documents'][role]['url']+'#page='+ref.get(attr),links)

    def test_moved_key_requires_reextraction(self):
        self.data['rooms'][0]['items'][0]['teacher'] += 1
        with self.assertRaisesRegex(ValueError,'inventory changed'):
            earnest.generate(self.data,self.index)

    def test_missing_dialogue(self):
        self.index['readings']['tea'].pop()
        with self.assertRaisesRegex(ValueError,'tea'):
            earnest.generate(self.data,self.index)
