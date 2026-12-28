# History source inventory and compilation

Start from the [catalog](../assets/sources/history/catalog.json). It identifies
the 26 Bayou Bridges units in the Grade 3 survey and Grades 6–8 sequence, and
the 15 units in UNT’s Grade 7 course. These are the scope of this import.
Louisiana-specific questions retain their original context. No equivalence
to a Texas high school course or to a complete set of standards is assumed.

## Rebuild offline

Run these commands from the repository root.

```sh
python3 scripts/history.py build
python3 scripts/history.py audit
python3 publish.py
python3 publish.py --check
```

The first step generates XML for five courses. The audit checks those files
and prints grade, unit, chapter, question, source page, key page and destination
or reason for deferral. The web publisher checks the XML against the compiler
before generating the site. Use `./scripts/update.py` for local publication.
Keep the existing Texas Revolution and Changing Nation pilots in place.
Their tools and assignments are described in the [roadmap](worksheet-roadmap.md).

## U.S. history

| Grade | Units | Chapters | Indexed Part A | Newly used items | New rooms |
|---|---:|---:|---:|---:|---:|
| 3 | 7 | 15 | 157 | 53 | 19 |
| 6 | 6 | 13 | 136 | 33 | 12 |
| 7 | 6 | 15 | 168 | 46 | 18 |
| 8 | 7 | 18 | 232 | 64 | 23 |

The 52 reader and teacher PDFs contain 3,400 pages. Page references count
from the PDF cover. The importer joins chapter order, question numbering
and key locations, allowing a chapter key to cross a page break. A reader
link points to the chapter opening. It does not claim sentence-level evidence.

The compiler selects independent four-choice questions, using a conservative
text filter. It retains reasons for deferring stimulus-dependent items,
multi-answer tasks, multipart questions, uncertain layouts and long choices. It also locates all
61 written-response prompts and key pages. The earlier Grade 8 pilot uses
six Part A items and three paragraph prompts. The other 491 Part A items
and 58 written prompts remain deferred.

Each room has three questions in source order. A short final group revisits
earlier questions from that unit, giving 216 question positions for 196 distinct
new items. The other two questions on the sheet supply optional practice with
shuffled choices. Count one mark for the answer and one for sound reasoning.
That second mark and the ordering gates are Primrose editorial decisions.
The compiler cannot establish grading accuracy or historical accuracy.

## Texas history

[Texas resources](../assets/sources/history/texas-resources.json) distinguishes
the official lesson list from related links and unit plans. A PDF URL records
discovery only. [Packet files](../assets/sources/history/texas-packets.json)
list actual downloads from the separate packet pass. Archived What’s the Story? links on the teacher map are supplementary. They do not grade the overview questions. The Texas Revolution
pilot also has its own [earlier captures](../assets/sources/unt/archive.json).
Never substitute a key from a different edition without checking it.

The first eleven unit overviews have [reviewed adaptations](../assets/sources/history/texas.json).
Each has a short reading, three evidence questions, an answer guide and links
to UNT and the archived overview. These questions are original adaptations.
They are independent of the detailed lessons. The captured pages for the
Great Depression, World War II, civil rights and contemporary Texas describe
unfinished units. Two civil rights lessons appear in the inventory. No
overview was synthesized for those four units.

## Source maintenance

Use `python3 scripts/history.py ACTION`. Keep a separate backup of
`.runtime/history`. Source documents stay local. Git holds metadata,
reviewed extracts, compiler code and generated artifacts. See [NOTICE](../NOTICE.md)
for licenses. Recheck rights and separately credited assets for each new edition.

| Action | Purpose |
|---|---|
| `catalogs` | Fetch the Louisiana catalog, the archived UNT homepage and the linked unit indexes. |
| `collect` | Download missing Bayou Bridges teacher guides and readers, then run the Texas source pass. |
| `sources` | Retry missing UNT unit plans and lesson pages. Report unavailable captures. |
| `decode` | Extract page-separated local PDF text with pdftotext or pypdf. |
| `index` | Rebuild the catalog from the cache. Review the diff before regenerating rooms. |
| `resources` | Rebuild the Texas lesson and PDF link inventory. |
| `packets` | Fetch grade-level readings, worksheets and keys from matching archived lessons. Defaults to `whats-the-story`. Use `--lesson vocabulary` to select another slug. Add `--earlier` to check legacy /all/ paths for missing student files. |
| `papers` | Record downloaded packet checksums and page counts. |
| `verify` | Compare the cache with the committed source checksums. Run before re-indexing an existing edition. |

Downloads skip existing files. An archive miss stays unresolved. Check that
the target document is available, readable and matches the intended key
before using it. The cache does not need to be present to rebuild the website.
