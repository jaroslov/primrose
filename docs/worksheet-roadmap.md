# Extending Primrose beyond mathematics

Primrose produces printable assignments and makes a teacher’s grading easier.
Use the source authors’ sequence, prompts, evidence and scoring guidance. When
we find ourselves designing a curriculum, look for a better source.

Focus new curriculum work on **grades 6–12**. Include grade 5 where it helps
learners enter middle school. Retain existing foundations and earlier-grade
materials. College courses are outside the scope of Primrose.

A learner must be able to complete every published assignment with the supplied
pages, pencil and paper. Put readings, tables, maps and static diagrams in the
packet. No video, audio, simulations, performances, group work, required
experiments, web research or interactive lessons. Existing pen tools and
optional four-choice practice must never be prerequisites for a grade.

## Repeatable import sequence

1. **Inventory and parse.** Record publisher, edition, lesson, component,
   URL, page ranges, rights, attribution, changes and exceptions. Keep originals
   in the local cache. Preserve logical item IDs across page breaks.
2. **Verify both directions.** Follow source → room → question → evidence →
   key or rubric → optional practice and back. Every source page needs a
   disposition. Distinguish support material, missing keys, unclear rights,
   unsupported activities and intentionally deferred work. Report discrepancies
   between editions or keys for review. Do not invent answers to close gaps.
3. **Build the curriculum in place.** Use worksheet gates, the existing graph
   compiler and the room map. Preserve publisher order and parallel levels.
   Document where sequencing is editorial. Never infer chronological precedence
   or a mastery dependency solely from order on the printed page.
4. **Generate paper.** Reuse static typesetting, pen input, ruled pages, PDF
   export and local grade import. Add notation, document sets, labeled figures,
   maps or timelines as actual assignments require them. Check ink positions,
   citations, legibility, page breaks and the final grading page.
5. **Compile optional drills.** Prefer keyed source questions. Verify each
   correct answer and three distinct distractors. Mark prerequisite review
   separately. Avoid treating disputed interpretations as facts.
6. **Validate grading.** Preserve points, rubric dimensions, alternative answers
   and acceptable evidence. Document any translation to Primrose marks.
   Compare trial grading against scored examples when permitted. Record failures
   and ask a teacher to resolve ambiguous cases. A browser test alone does
   not demonstrate grading accuracy.

CC BY-NC-SA 4.0 is welcome for compatible worksheet adaptations. Preserve
upstream notices and independently licensed assets. Keep unresolved material
out of publication. Inventory STAAR and Regents calibration references separately
from redistributable content. This plan changes no software licenses.

## Pilot queue

| Source | First test | What to verify |
|---|---|---|
| [UNT Texas History for Teachers](https://education.texashistory.unt.edu/units/7/texas-revolution/whats-the-story/) | Grade 7, Unit 5, Texas Revolution | Join readings, event chart and key. Follow with Foundations and Advanced once independently checked. |
| [Core Knowledge Language Arts](https://www.coreknowledge.org/free-resource/ckla-unit-7-the-importance-of-being-earnest/) | Grade 8, Wilde | Keyed reading and writing rubrics. Omit performance analysis. |
| [Core Knowledge Science](https://www.coreknowledge.org/wp-content/uploads/2019/09/CKSci_G5U1_Matter_TG.pdf) | Grade 5, Investigating Matter | Printed assessment pp. 144–150, evaluation pp. 155–156. Preserve weighting. Omit observation-dependent tasks. |
| [Bayou Bridges](https://doe.louisiana.gov/docs/default-source/academic-curriculum/unit-2-the-changing-nation-teacher-guide.pdf) | Grade 8, The Changing Nation | Chapter assessments, keys and evidence paragraphs. Exclude the presentation and its ungraded planning sheet. |
| [OpenStax Physics](https://openstax.org/books/physics/pages/preface) | Motion | Units, graphs, quantitative reasoning and coverage of public solutions. Review edition-specific reuse and AI terms. |

## Science and history expansion order

[Grade 6 Earth science](earth.md) adds 14 rooms across weather and geology.
The first [history recovery](history.md) added 59 questions. The first
[Grade 7 chemistry selection](chemistry.md) adds nine rooms with printed
evidence tables. The [high school civics selection](civics.md) covers all 49
document sets in Foundations of Freedom with three questions per set.
All three courses select exercises from their sources.

1. Extend the compiler to support multiple selections and sets of questions
   sharing passages, maps, diagrams or data tables. Link each question to
   its evidence and the source author's key, acceptable evidence or rubric.
2. Revisit the 371 remaining deferred Bayou Bridges items in grades 6–8. The latest
   audit flagged 279 for source or context review, 44 for multiple selections,
   43 for written responses and 5 for other issues. Record why any remaining
   items cannot be published. Several items may share a worksheet.
3. Expand Core Knowledge Science across grades 6–8, starting with grade 7
   [Chemical Reactions and Matter](https://www.coreknowledge.org/free-resource/cksci-unit-1-chemical-reactions-and-matter/).
4. [World History](world-history.md) covers all 24 chapters of both Grade 8
   readers. [Civics](civics.md) covers all 49 document sets. Both select
   three prompts per room. Further expansion can draw on unused questions
   in the source chapters.
5. Inventory New Visions high school [science](https://www.newvisions.org/curriculum/science)
   and [social studies](https://www.newvisions.org/curriculum/social-studies).
6. Use OpenStax selectively for high school physics, chemistry and advanced
   biology where public solutions and reuse terms support the assignment.
7. Review [New York C3 inquiries](https://c3teachers.org/hub/new-york/) for
   historical reasoning and economics.

Check rights, printable evidence and grading guidance for each candidate.
Verify coverage in both directions between source pages and worksheets.
Plan English, Spanish and Vietnamese editions for math, science and social
studies. Keep English language arts in English for now.

## Advanced ELAR reading list

Keep these selections distinct from the Grade 8 source pilot.

| Work | Author | Possible analytical focus |
|---|---|---|
| *Pride and Prejudice* | Jane Austen | Narrator, irony and changes in judgment |
| *Small Gods* | Terry Pratchett | Satire, institutions and belief |
| *The Good Fairies of New York* | Martin Millar | Interwoven narratives and shifts of perspective |
| *Bridge of Birds* | Barry Hughart | Story structure, voice and the use of folklore |

Find existing print assignments and rubrics before selecting exercises. For
Austen choose a verified public-domain edition. For the other three, keep
titles as candidates pending permission for necessary text. A citation to a
separately obtained novel does not make a self-contained packet. Avoid
republishing protected passages, illustrations or teacher guides without rights.

## Running the UNT pilot

The first import uses [reviewed source notes](../assets/sources/unt/revolution.json)
from the three linked PDFs. The compiler reads those notes offline. It cannot
detect changes on UNT’s server. Review the page boundaries against the originals
when changing editions.

### Checking a local UNT packet

Save the three original PDFs in `.runtime/unt/` using UNT’s filenames.
The source links are [reading](https://education.texashistory.unt.edu/downloads/documents/7/units/texas-revolution/lessons/whats-the-story/en/readings-grade-level.pdf),
[worksheet](https://education.texashistory.unt.edu/downloads/documents/7/units/texas-revolution/lessons/whats-the-story/en/worksheet-grade-level.pdf)
and [key](https://education.texashistory.unt.edu/downloads/documents/7/units/texas-revolution/lessons/whats-the-story/en/answer-key.pdf).
Use Poppler’s `pdftotext` or Python’s `pypdf`.

```sh
python3 scripts/unt.py --pdf-dir .runtime/unt --review
```

For page-separated UTF-8 transcriptions, use `--text-dir .runtime/unt`
instead. Replace each .pdf extension with .txt and separate pages with
form feeds. The importer checks all three documents before any XML write.
It compares page breaks, event numbers, titles, chart structure and dates.
The local `.runtime/unt/review.json` contains extracted passages, choices
and key fields grouped by source page with event and room IDs. Keep this
file out of publication. Review wording and historical claims separately.

The Consultation has no explicit significance letter in the key. Keep its
written explanation. The convention heading has no separate date and the
Runaway Scrape has different start months in the reading and key. Preserve
those distinctions when updating the notes.

### Regenerating the four rooms

Run `python3 scripts/unt.py` to check the generated files and print the page
and event crosswalk. After editing the notes, run `python3 scripts/unt.py --write`
and then `./scripts/update.py` to rebuild the local site.

Each of four rooms uses one reading page and the corresponding Part I chart
entries. Primrose sequences the rooms in reading order for this pilot. Events
can overlap. Each of three responses earns one mark per account, six in all.
This scoring convention is Primrose’s. Teacher calibration remains open.
Part II awaits a reviewed key. The warm-up and exit ticket are outside this pilot.

## Local source archives

Keep the original bytes in the ignored local cache and back up that cache
separately. Git tracks URLs, SHA-256 checksums, source notes and generated
assets. A normal rebuild works from the checkout alone. The download
commands fetch missing files and stop on a checksum mismatch. They preserve
existing files for review. Extraction needs pdftotext or pypdf.

* `python3 scripts/unt.py --fetch` retrieves the [archived lesson](https://web.archive.org/web/20260114125157/https://education.texashistory.unt.edu/units/7/texas-revolution/whats-the-story/)
  materials listed in the [capture inventory](../assets/sources/unt/archive.json).
  Use `--archive` instead to audit .runtime/unt/wayback offline. These seven
  November 2025 captures use the older /all/ paths. Validate Grade Level
  against the reviewed event map. Foundations and Advanced have only had
  page counts and readability checked. The separate /en/ answer key is
  missing from these captures. Keep the current key references distinct.
* `python3 scripts/bayou.py --fetch` downloads both Louisiana PDFs into
  .runtime/bayou and checks the extracted index. Use `--extract` instead
  to repeat from cache. Add `--write` to regenerate the index and XML.
  Run `python3 scripts/bayou.py` for the offline report or
  `python3 scripts/bayou.py --write` to rebuild from the checked-in index.
  Finish with `./scripts/update.py`.

## Bayou Bridges pilot

[The Changing Nation](../assets/sources/bayou/nation.json) follows the
three chapters in order. The importer indexes 40 Part A items and three
Part B claims against the key on PDF page 98. Primrose uses two text-only
items per chapter as short answers with the original choices available as
optional drills. It pairs them with the chapter’s evidence paragraph.
The other 34 items are deferred. The page inventory distinguishes lesson
support, deferred activities and excluded presentation work from assessments.

Editors condense the reader passages and translate the key into six marks
per page. Give credit for a correct idea and a supporting detail on each
short answer. For the paragraph, credit a clear position and an explanation
of the evidence. Either position can earn both marks. Teacher calibration
is still open. Keep the [attribution and license](../NOTICE.md#bayou-bridges)
with adaptations.

## Grade 8 literature pilot

[The Importance of Being Earnest](../assets/sources/ckla/earnest.json)
pairs one exchange per act with a short comic writing task. The order is
an editorial reading path through the play. The compiler checks selected
activity and key phrases against both CKLA books, checks corresponding
reader pages and extracts Wilde’s dialogue from a separate public-domain
text. The manifest holds editorial adaptations and two marks per question.
The final task condenses the playwriting rubric to fit a single scene.
Teacher calibration remains open. Performance analysis is excluded.
The remainder of the unit is deferred. There are no multiple-choice drills.

- Run `python3 scripts/earnest.py --fetch` to cache and check the pinned
  editions with pdftotext or pypdf. Use `--extract` for an offline recheck.
- After reviewing source changes, use `--extract --write` to refresh the
  passages and XML. Use `--write` alone to rebuild XML from checked-in data.
- Run `python3 scripts/earnest.py` for the PDF page ledger and reverse links.
  Page numbers count from the PDF cover. Play ranges count text lines from 1.
- Run `./scripts/update.py` to publish locally. Check with
  `node tests/earnest-browser.cjs` using Playwright and pdftotext.

Preserve the [content attribution](../NOTICE.md#grade-8-literature).

## Grade 5 science starter

[Investigating Matter](../assets/sources/cksci/matter.json) follows the unit
assessment in the [teacher guide](https://www.coreknowledge.org/wp-content/uploads/2019/09/CKSci_G5U1_Matter_TG.pdf#page=150).
The five rooms follow assessment order as an editorial practice path.
Printed pages 144–150 and 155–156 correspond to PDF pages 150–156 and
161–162. Lessons, investigations and activity sheets remain deferred.

The parser extracts all twelve questions, choices, keys and point values.
The manifest supplies adaptations and scoring notes. Questions 1 and 4
use written scenarios in place of figures. Item 1 specifies the remaining
solid and asks about its volume. The item 2 key omits thermal conductivity,
a potentially useful material property. The adaptation leaves that option out
and keeps all five keyed answers. Item 10 supplies the optional element drill.

The source assigns ten points to item 5 as a whole. Primrose allocates
2, 3, 2 and 3 to parts a, b–c, d–e and f respectively. Room totals are
12, 9, 10, 11 and 8. The grader reports those points separately from the
six mastery marks used for routing each sheet. No weighted score is stored
in the browser. Partial credit and drawing judgments need teacher calibration.

Run `python3 scripts/matter.py --fetch` to download the pinned guide and
compare extraction with the saved index. Use `--extract` for the offline
check with pdftotext or pypdf. Combine with `--write` to refresh the
index and XML after review. Use `--write` alone to regenerate from the
index. Run without flags for the page ledger and item crosswalk.
Publish with `./scripts/update.py`. Test with `node tests/matter-browser.cjs`
using Playwright and pdftotext. Keep the [notice](../NOTICE.md#grade-5-science).

## High school physics starter

[Motion in one dimension](../assets/sources/motion/examples.json) inventories
nine public worked examples in [Physics chapter 2](https://openstax.org/books/physics/pages/2-1-relative-motion-distance-and-displacement)
sections 2.1–2.4. The sequence follows the sections. It covers seven examples
and defers both curved graphs. The chapter review, test prep, labs and
instructor-only solutions are outside this inventory. See the
[license and attribution](../NOTICE.md#high-school-physics). The preface
invites requests about AI uses. No publisher text corpus, training or AI
service is part of this import.

Run `python3 scripts/motion.py --fetch` to cache missing web sections.
Use `--extract` to compare cached example text digests, identifiers and
solution links offline. Choose a new `--cache` directory to check a newer
edition. Review changes before combining either option with `--write`.
Use `--write` alone to rebuild the XML from the checked-in index.
Run without flags for the source crosswalk. Publish with `./scripts/update.py`.
The browser check is `node tests/motion-browser.cjs` with Playwright and
pdftotext.

The parser indexes worked examples and their solutions. Reviewed problem
templates supply the adaptations. Each room has twelve variants, three
two-mark tasks and one ungraded concept drill. In section 2.2, question 3
alternates between solving for displacement on even seeds and elapsed time
on odd seeds. Worksheet references record those choices. The numbering in
the crosswalk counts worked examples within each section.

In the first example of [section 2.4](https://openstax.org/books/physics/pages/2-4-velocity-vs-time-graphs),
the area calculation implies a velocity rise of 140 m/s in 30 s, while
the reported acceleration is 5 m/s². Preserve the method only. Primrose
calculates slope, area and mean velocity from the plotted endpoints.
The teacher map displays the selected graph. Verify rounding and equivalent
units with a teacher before using these scoring notes for calibration.

## Ideas for later

[microKanban](microkanban.md) is a separate calendar and work-tracking proposal.
Its only planned connection to Primrose is assignment handoff and PDF submission.
