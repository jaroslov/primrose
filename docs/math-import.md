# Bulk math import

Run from the repository root with Python 3 and Poppler's pdftotext installed.

```sh
python3 compiler/math_import.py inventory
python3 compiler/math_import.py fetch
python3 compiler/math_import.py build
python3 compiler/math_import.py report
python3 compiler/math_import.py search "equivalent ratios"
```

The importer discovers English PDFs from twelve public TEA courses covering
K–8, Algebra I, Geometry and Algebra II. Downloads, page text, SQLite FTS5
and reports stay under `.runtime/bluebonnet/math/`. Spanish files are excluded.
Interrupted downloads and indexing can be resumed by rerunning the commands.

Every PDF is searchable. Lesson extraction uses K–5 teacher modules and
full secondary student volumes as its primary sequence, avoiding counts
from companion books and module excerpts. Extracted titles and objectives
are candidates requiring review. Layouts without a reliable lesson opening
produce findings instead of invented tasks or prerequisite relationships.

The build exports `lesson.csv` and `issue.csv`. Findings include missing
openings, changed source files and lessons with no worksheet generator.
The existing five equation generators produce namespaced XML in
`proposals/` within the cache. Previous proposals are retained there under
a timestamped name. New worksheets for the remaining lessons require
additional generator rules or editorial proposals.

Use the [merge and publication protocol](protocols.md) to combine proposed
XML with the reviewed edition. Verify the candidate, record findings,
publish accepted assets and retain the proposal as the next merge base.
The importer does not overwrite reviewed assets or published browser data.

## Initial English import

The first complete portal import indexed 443 PDFs and 71,614 pages from
twelve courses. The lesson scan used 52 primary books and found 1,176
lesson openings. It generated five equation room proposals and flagged
1,171 openings with no generator. The lesson counts are extraction
candidates and have not been checked against every source table of contents.

| Course | Detected lessons |
|---|---|
| K | 142 |
| 1 | 145 |
| 2 | 146 |
| 3 | 146 |
| 4 | 141 |
| 5 | 141 |
| 6 | 59 |
| 7 | 52 |
| 8 | 50 |
| Algebra I | 46 |
| Geometry | 58 |
| Algebra II | 50 |

Other findings were eleven blank or image-only pages, two missing
lesson openings, five changed source bindings and one source count
warning. Reports stay in the local cache. The five proposals merged
using the previous compiler output as base. Editorial guidance survived.
Updated equation references now point to the portal PDFs and their
actual page numbers.

Candidate verification passed addition and equations and reported the
existing ratios path that bypasses transfer mastery. Publication proceeded
with that finding recorded. Curriculum defects were not debugged during
this import. The live workbook still has fifteen rooms. Bulk extraction
has not supplied generators for the remaining lessons.
