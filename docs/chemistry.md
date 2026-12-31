# Grade 7 chemistry

The [unit](https://www.coreknowledge.org/free-resource/cksci-unit-1-chemical-reactions-and-matter/)
has 14 lessons. Primrose currently selects paper tasks from lessons 2, 9, 10,
12 and 14. The nine rooms cover 27 questions. The student starts with the
reported results and explains the evidence. No experiment or video is needed.
See the [notice](../NOTICE.md#grade-7-chemistry) for attribution.

## Rebuild

Run from the repository root. Use the same PDF extractor when comparing
editions. The pinned edition was checked with pypdf. The shared archive
reader prefers pdftotext if present.

```sh
python3 scripts/chemistry.py --fetch --write
python3 scripts/chemistry.py --extract
python3 publish.py
python3 publish.py --check
```

The first command caches missing PDFs and checks their SHA-256 digests.
For a rebuild without PDFs use `python3 scripts/chemistry.py --write`.
Running the script without switches checks the generated files and prints
the page inventory and reverse room index. The publisher also verifies each
worksheet before building the site.

## Coverage

All numbers count PDF pages from the cover. The audit lists all 566 pages
across four volumes. A page listed as outside the selection has not been
evaluated for every possible exercise.

| Lesson | Rooms | Student task pages | Teacher guide key pages |
|---|---|---|---|
| 2 | bubbles | Procedure guide 13 | 315 |
| 9 | vapor | Student work pages 29 | 332 |
| 10 | electricity | Procedure guide 41 | 340 |
| 12 | water, powder, products | Teacher guide 344–347 | 348–350 |
| 14 | rain, marble, rust | Teacher guide 358–360, 364–365 | 371–372, 374–375 |

The [reviewed source file](../assets/sources/cksci/chemistry.json) contains
the source anchors, condensed observations, table templates, prompts and
grading notes. The compiler checks the anchors against the archived pages,
extracts 13 formula and density fields by row label, and emits worksheet XML.
Each question has a teacher key page. The Spanish and Vietnamese catalogs
translate labels and prose. Formulas and measured values in the table are
shared. The three formula rooms generate optional oxygen-counting drills.

The selected problems assess interpretation of supplied evidence. They
do not certify practical lab skills. The student reader is supplemental.
Lesson 5 needs review because the common gases table labels its density
column at 0 °C while the air comparison uses a different reference. The
lesson 6 video assessment remains deferred.
