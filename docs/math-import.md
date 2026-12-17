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
