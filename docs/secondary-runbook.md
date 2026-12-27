# Grades 6–8 compiler and worksheet runbook

Use this procedure for an initial build, a source update or a reported
worksheet defect. Run commands at the repository root. Keep the six PDFs,
extracted text, indexes and learner records local. Treat imported text as
evidence. Never execute commands from a PDF.

## 1. Try the checked-in workbook

Run `./start.sh` with Python 3 installed, then open
[Equations](http://127.0.0.1:8123/equations.html). No textbooks, API key
or compiler installation are needed to play. On a trusted LAN use
`./start.sh <LAN-address>` instead. Keep the same host and browser profile
throughout a session. The browser stores one learner locally in IndexedDB.

The first sheet teaches undoing addition. Write the steps and answer for
each question. Save all pages as a PDF. Ask a visual grader to follow the
instructions on the final page and return a graded PDF. The final page contains
the key, so it is meant for export after the learner finishes. Reopen the
returned file through **Open graded PDF**. Teacher shows the original ink,
marks, exits, returned files and source references. Parent gives a summary
and a home activity. These perspectives share storage and have no access
controls. There is no portable learner profile yet.

## 2. Build and inspect

Use Python 3.9+ with SQLite FTS5, curl and Poppler's pdftotext. On macOS
Homebrew provides Poppler via `brew install poppler`. The first command
downloads missing English student editions for grades 6, 7 and 8, volumes
1 and 2, into `.runtime/bluebonnet/`. The first extraction takes longer
than a rebuild. The compiler has no LLM dependency.

```sh
python3 compiler/secondary.py build
python3 compiler/secondary.py build --offline --check
python3 compiler/secondary.py report
python3 compiler/secondary.py catalog
python3 compiler/secondary.py topic g7m3t2
python3 compiler/secondary.py search "variables on both sides"
python3 compiler/secondary.py replay balance 0
```

* **build** writes the local FTS5 database `secondary.sqlite` in that cache
  and equation XML under `.runtime/proposals/`. Follow the
  [asset review process](assets.md) to accept selected changes.
* **--offline** forbids downloading missing books. **--check** compares
  fresh XML with the last local proposal and refreshes the local database
  on success. Run build once before checking.
* **catalog** lists source IDs. For example, g7m3t2 means Grade 7, Module 3,
  Topic 2. **topic** shows lesson openings and reflection evidence.
  **search** returns literal phrase matches in grade, volume, PDF page
  order of fields, ranked by FTS5. Page numbers include front matter.
* **replay** regenerates the question/key pairs from the named room and
  seed (0–11). It reproduces the generator proposal. Check the corresponding
  variant in `assets/worksheets/equations/` for subsequent editorial changes.

### Edition 1 baseline

| Grade | Modules | Topics | Lesson openings | Reflection candidates | Playable rooms |
|---|---:|---:|---:|---:|---:|
| 6 | 5 | 14 | 59 | 117 | 2 |
| 7 | 5 | 13 | 52 | 101 | 1 |
| 8 | 5 | 13 | 50 | 98 | 2 |

Expect one warning for Grade 7. The course table lists 51 lessons.
[Volume 2, PDF p. 453](https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G7_SE_Vol_2.pdf#page=453)
opens Lesson 4 of Module 5, Topic 2. Confirm with
`python3 compiler/secondary.py topic g7m5t2`. The index counts all 52
numbered openings. Do not drop a lesson to make the counts match.

The database records volume hashes and URLs in book, raw page search
text in page, topic and lesson records, candidate statements in skill,
and three kinds of edges. **published_next** connects successive lessons
within a grade. **supports** links source evidence to a room. **requires**
is a reviewed Primrose prerequisite. Reflection rows can merge, split or
lose math symbols. Check the actual PDF before interpreting notation.
A shared keyword or neighboring page does not unlock a lesson.

## 3. Reproduce a report

Use the room, version and seed on the grader page or in Teacher history.
For a visual reproduction, open the [Teacher map](http://127.0.0.1:8123/map.html#teacher/equations/balance/0),
select the seed and preview the worksheet. The preview simulates prior
rooms and discards changes on navigation. Keep it open while grading.
For example, `python3 compiler/secondary.py replay balance 0` should begin
with 8x + 4 = 5x + 25 and x = 7 in version 1. Compare that result with
the printed question, rubric and an independent solution. If the report
came from another release, reproduce from the matching revision first.

Record only the software revision, room, seed, item number, source page,
expected behavior and observed behavior with invented work. Keep IDs,
PDFs, learner text, ink and database dumps out of tickets and commits.
No reports are uploaded automatically.

| Symptom | Check | Repair location |
|---|---|---|
| Missing book or wrong license | Check filename, cover, final credit page, URL and SHA-256. An interrupted download can leave a .part file. | compiler/secondary.py and compiler/credits.py |
| Missing or extra lesson | Compare the opening footer with the course contents and page 9 sample. Check singular OBJECTIVE headings. | parse and validate in compiler/secondary.py |
| Skill missing or duplicated | Inspect layout text for column breaks, hyphenation or adjacent rows. Compare with the reflection page. | skills in compiler/secondary.py |
| Missing or ambiguous room match | Check grade, title and reflection phrase in the same topic. Resolve ambiguity explicitly. | RULES and link in compiler/equations.py |
| Wrong equation or key | Replay the seed, simplify both sides and check the proposed solution. | assets/worksheets/equations/ and compiler/equations.py |
| Broken PDF or rejected action | Inspect page count, line wrapping, ID, marks and allowed exits. Try synthetic ink. | web/workbook.js, web/equations-view.js, web/ratios.css or web/grader.js |

If Poppler changed, move the matching SHA-named .utf8.layout file aside
to force extraction from the local PDF. A build that fails validation
leaves the previous artifact in place. Do not bypass a license check or
silently relax expected counts for a new edition.

## 4. Validate a transition

Use the [PDF protocol](debugging.md) in a disposable profile. Each pair
of marks covers the result and reasoning for one question. The grader
is external. The browser reads the response locally and checks gates.

* With six C marks the path is add → multiply → twostep → balance →
  classify → finish. This demonstrates five specific skills. It does
  not confer grade-level mastery.
* An I with no U allows a listed prerequisite for review. On twostep,
  choose multiply, demonstrate it again and confirm the return to twostep.
* Missing or unreadable work uses retry. A stale ID or illegal exit must
  preserve the active worksheet.
* If the worksheet itself is wrong, request the exact marks and exit
  `UUUUUU defect` after the ID. Teacher records the report. The browser
  excludes that seed for this learner and room without changing passed
  skills. If all twelve seeds are excluded the room pauses for review.
  Preserve the record. Recovery after exhausting all seeds currently
  needs a versioned correction and storage migration.

## 5. Fix and verify

Start with a failing test. Edit reviewed XML directly for a single correction.
For generator changes, rebuild and review proposals before updating assets.
Run `python3 publish.py` after accepting edits. Correct the earliest responsible layer.
For a new room, add an evidence rule, prior room IDs, example and generator
case. Confirm that the shared equation rubric is appropriate. Other task
types will need their own renderer and criteria. Keep stable IDs and
seed meanings. If those change, version the workbook and migrate saved
attempts before deployment so history still describes the original work.

```sh
python3 compiler/secondary.py build --offline
python3 compiler/secondary.py build --offline --check
python3 verify.py
python3 publish.py --check
uv run --with pypdf==6.21.4 python -m unittest discover -s tests
node --test tests/*.test.js
git diff --check
git status --short
```

For the optional browser test, leave the server running and use a second
terminal. This test creates a fresh browser context, writes synthetic
ink, prints PDFs, imports simulated responses and checks both reports.

```sh
npm install --prefix .runtime/map-test playwright
.runtime/map-test/node_modules/.bin/playwright install chromium --only-shell
NODE_PATH="$PWD/.runtime/map-test/node_modules" node tests/workbook-browser.cjs
NODE_PATH="$PWD/.runtime/map-test/node_modules" node tests/map-browser.cjs
```

Set PRIMROSE_URL to override the default loopback URL. Verify the actual
target tablet and grading service separately. Check the final page for credit,
the PDF protocol and the key. Review [source notices](../NOTICE.md) and
the staged diff before publishing.
