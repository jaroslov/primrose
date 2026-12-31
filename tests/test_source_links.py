from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import publish
from compiler.source_index import assignment_runs


class SourceLinks(unittest.TestCase):
    def test_all_assignment_pages_and_legacy_links(self):
        base = publish.ROOT/'assets'
        _,books,_,_ = publish.edition(base,publish.ROOM_ALLOWLIST)
        pages = set()
        for target,book,_,numbers,_ in assignment_runs(base):
            course,key = target.split('/')
            room = books[course]['rooms'][key]
            expected = [dict(page=n,url=book['url']+'#page='+str(n)) for n in numbers]
            self.assertEqual(room['assignment'],expected)
            self.assertEqual(room['sha256'],book['sha256'])
            self.assertEqual(room['pageCount'],int(book['pages']))
            if 'legacy' in room:
                self.assertIn(room['legacy']['sourcePDF'],[item['url'] for item in expected])
            pages.update(item['url'] for item in expected)
        self.assertEqual(len(pages),1162)

    def test_static_edition_prunes_only_old_renders(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/'source-pages'
            folder.mkdir()
            stale = folder/('a'*64+'-12.png')
            stale.touch()
            keep = folder/'custom.png'
            keep.touch()
            publish.publish(publish.ROOT/'assets',root,False)
            self.assertFalse(stale.exists())
            self.assertTrue(keep.is_file())
            data = (root/'curricula/bluebonnet-secondary/equations-data.js').read_text()
            self.assertNotIn('source-pages/',data)
            self.assertTrue((root/'source-pdf.js').is_file())
