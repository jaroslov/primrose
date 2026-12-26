import io
import unittest

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from server import read_call


def pdf(*pages):
    writer = PdfWriter()
    for lines in pages:
        page = writer.add_blank_page(width=600, height=800)
        font = DictionaryObject({NameObject('/Type'): NameObject('/Font'),
                                 NameObject('/Subtype'): NameObject('/Type1'),
                                 NameObject('/BaseFont'): NameObject('/Helvetica')})
        page['/Resources'][NameObject('/Font')] = DictionaryObject({NameObject('/F1'): font})
        stream = DecodedStreamObject()
        text = ''.join(f'0 -20 Td ({line}) Tj ' for line in lines)
        stream.set_data(f'BT /F1 12 Tf 30 750 Td {text}ET'.encode())
        page[NameObject('/Contents')] = stream
    data = io.BytesIO()
    writer.write(data)
    return data.getvalue()


class GradeTest(unittest.TestCase):
    line = 'PRIMER1 0123456789abcdef CCCCCC table'

    def test_last_page_only(self):
        self.assertEqual(read_call(pdf([self.line], ['Feedback', self.line])),
                         b'0123456789abcdef CCCCCC table')

    def test_indented_grade_after_feedback(self):
        grade = 'PRIMER1 0123456789abcdef CCCCII retry'
        self.assertEqual(read_call(pdf(['Feedback', ' ' + grade + '  '])),
                         b'0123456789abcdef CCCCII retry')
        for lines in [[grade, ' ' + grade], ['Feedback: ' + grade]]:
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                read_call(pdf(lines))

    def test_invalid(self):
        for lines in [['Missing'], [self.line, self.line], [self.line.replace('CCCCCC', 'XCCCCC')]]:
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                read_call(pdf([self.line], lines))

    def test_supporting_assignment(self):
        self.assertEqual(read_call(pdf([self.line + ' C* signs'])),
                         b'0123456789abcdef CCCCCC table C* signs')
        with self.assertRaises(ValueError):
            read_call(pdf([self.line + ' C* ../../signs']))
