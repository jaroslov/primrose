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

| Grade | Units | Chapters | Indexed Part A | Distinct items outside pilot | Rooms outside pilot |
|---|---:|---:|---:|---:|---:|
| 3 | 7 | 15 | 157 | 53 | 19 |
| 6 | 6 | 13 | 136 | 61 | 24 |
| 7 | 6 | 15 | 168 | 59 | 26 |
| 8 | 7 | 18 | 232 | 82 | 32 |

The 52 reader and teacher PDFs contain 3,400 pages. Page references count
from the PDF cover. The importer joins chapter order, question numbering
and key locations, allowing a chapter key to cross a page break. A reader
link points to the chapter opening. It does not claim sentence-level evidence.

The first pass takes independent four-choice questions. A second pass uses
[review.json](../assets/sources/history/review.json) to recover selected
items from the same PDFs. Keys name the grade and unit, then the chapter and
Part A question. Mark a reviewed item `independent` or `passage`. Review the
actual page, including instructions preceding the item, the key and rights.
With the archived PDFs and decoded pages present, run the following before
the normal build.

```sh
python3 scripts/history.py verify
python3 scripts/history.py index
```

The first recovery pass adds 59 items in 29 rooms across grades 6–8.
Of those, 36 require multiple selections, 11 include a passage and 12 are
independent single-answer items. The passage appears above question 1.
Source and key pages remain in the audit. The 371 remaining deferrals
include 279 context reviews, 44 multi-answer items, 43 written prompts and
5 other cases. Across all four grades, 432 Part A items and 58 written
prompts remain deferred. The separate Changing Nation pilot uses six
Part A questions and three written prompts.

Extra reviews follow the existing rooms in each unit. They use earlier
questions from the unit to fill short sheets and provide four-choice
practice. Each of the 101 rooms has three questions, covering 255 distinct
items. Award one mark for the exact set of letters in any order and one
for sound reasoning. The reasoning mark and gates are Primrose editorial
decisions. The compiler checks the number and range of keyed choices.
Historical accuracy and translated wording still require human review.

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
