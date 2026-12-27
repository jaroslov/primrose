"""HTTP hosting is optional. Real grade parsing is covered by pdf-reader.cjs."""
from pathlib import Path
import unittest

from server import Handler


class StaticSiteTests(unittest.TestCase):
    def test_no_upload_endpoint(self):
        self.assertFalse(hasattr(Handler,'do_POST'))

    def test_browser_reader_on_both_engines(self):
        web=Path(__file__).resolve().parents[1]/'web'
        for engine in ('app.js','workbook.js'):
            script=(web/engine).read_text()
            self.assertIn('await readGrade(file)',script)
            self.assertNotIn("fetch('grade'",script)
        for file in ('pdf.min.js','pdf.worker.min.js','LICENSE.txt'):
            self.assertTrue((web/'vendor/pdfjs'/file).is_file())
