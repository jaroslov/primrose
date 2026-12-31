# Primrose

Primrose is a pencil-first adaptive workbook. Write on a page, send a PDF
to a visual grader of your choice, and bring the graded file back. The
workbook checks the proposed next step against the current lesson's rules.

The project aims to support English language arts, math, history and
science. The working pilots cover addition, Grade 6 equivalent ratios and a five-room
equation sequence spanning Grades 6–8.
The curriculum tools and source books are optional for running the pilots.

## Try a worksheet

Primrose is a static site. For a local preview, clone the repository and run with Python 3

```sh
./start.sh
```

Browse the [full imported mathematics curriculum](http://127.0.0.1:8123/curriculum.html)
or start with the [room map](http://127.0.0.1:8123/map.html). Expand a course
and select any room. Switch perspectives for learner instructions, teacher
references or an activity for families. Previews accept ink and graded PDFs
in memory. Leaving or reloading discards the preview. Use **Start** or
**Resume** on a course to save work. Equation previews also let you select
a specific worksheet. Addition is a shorter pilot with no separate reports.

**Show me** in the header replays hints for the controls on the current
page. The map explains how to find a course and try a worksheet. On a
worksheet you can see where to write, open paper, try an available drill,
save all pages and bring back a graded PDF. Sending the PDF to a grader
is a separate step you control.

Automatic hints get shorter after use and retire after three uses of the
feature. The browser remembers small counters and the automatic hint setting
in `primrose.hints.v1`, including when you try a preview. These preferences
are separate from the learner portfolio. **Show me → Reset hints only**
restores the demonstrations without touching work or grades. The browser
can report that the print dialog closed, even if you canceled it. Primrose
only counts a returned PDF once the worksheet accepts it.

For a direct link, open [Grades 6–8 equations](http://127.0.0.1:8123/equations.html).
You can also open [equivalent ratios](http://127.0.0.1:8123/ratios.html) for the learner,
teacher and parent views, or [addition](http://127.0.0.1:8123/) for a shorter
example. Stop the server with Ctrl+C.

On the Mac hosting [ha-mbp.local](http://ha-mbp.local/primrose/map.html),
run `./scripts/update.py` to serve the working checkout, including changes
to the XML assets. `./scripts/update.py --install-hooks` also enables
automatic refreshes after Git merges, checkouts, rebases and commits.

1. Write with your finger inside the dotted answer area. A stroke stays
   ink even if it crosses an edge. Scroll from a question or a margin.
   Pencil and mouse can also write directly on the worksheet.
   Tap the green bar on the right or swipe left from it to open paper.
   Use **+ Page** for more space. Switch between ruled, dotted and graph
   paper without moving the ink. **Close paper** folds the pages away.
   **Shared paper** is available for the whole assignment. On embedded
   source sheets, the green bar opens shared paper because the page has
   no individual question boundaries. Turn on **Finger ink** to draw by
   touch inside a notebook. Save all PDF pages, including the question
   pages in order, shared notes and final grading instructions.
2. Give the file to a visual model that can return PDFs. Ask it to grade
   the work using the final instructions and return a PDF with the requested text line.
3. Open the graded PDF on the original worksheet. Editing the ink after
   export invalidates the old submission.

The server binds to loopback by default. To use a tablet on a trusted
network, supply the computer's LAN address as the first argument to
`./start.sh`. There is no authentication.

## Swipe right for a drill

Tap the blue bar on the left or swipe right from it. A gray bar means
that question has no drill. On a trackpad, point at the answer area and scroll
horizontally so the content moves right for a drill or left for paper.
A question without a drill ignores right swipes. Click or tap outside
the drill to return to the worksheet.
A miss narrows four choices to two, then one.
**Another problem** stays on the same skill. **Back to worksheet**
leaves the worksheet, grading ID and progress untouched.

Algebra 1 has its own static deck. Edit the generators in
`compiler/algebra_drills.py` and the question links in
`assets/catalogs/algebra-drills.json`. Each array follows question order.
The `review/` prefix marks prerequisite practice. Sequence links use the
same arithmetic/geometric selection as the worksheet generator.
Run `python3 scripts/drills.py --links` to check coverage in both directions,
then `./scripts/update.py` to publish. The counts reflect editorial mappings.
They do not measure how well a learner has mastered each skill.

Other linked worksheets and the optional **AutoTutor review** action
use Jacob Smith's separately hosted AutoTutor (CC BY-SA 4.0) at
`/autotutor/<deck>/` on the same origin. Use a trusted deployment since
both apps share browser storage access. Primrose does not bundle those decks.

Edit `assets/catalogs/drills.json` and run `./scripts/update.py`. A course
can specify a single deck/family or map room keys to families. A three-entry
array assigns one family per question. Mixed integration sets follow the
compiler’s method order across strategy, setup and execution. Run
`node tests/drill-browser.cjs` with Playwright against the local site to
check the linked families and exercise the controls.

## Where learner data goes

The three views share one browser profile and origin. They have no access
controls. Addition uses local storage. Ratios uses IndexedDB for work,
history and returned PDFs. Clearing site data erases progress. PDFs do
not yet carry a portable learner profile.

**Learner backup** at the bottom of the room map downloads a private JSON
file with saved work, returned PDFs and progress. Restore a trusted backup
on another device or origin before starting its courses. Existing course
records are skipped. Store backups privately and close other tabs first.

The browser uses bundled PDF.js to read the final page locally. No grade
upload endpoint or external script service is required. Only open files from a trusted source. Sharing a worksheet with an
external grader sends that grader the work visible in the PDF. Keep
identifying details out of submissions and bug reports.

## Publish a static edition

Run `python3 scripts/pages.py --output .runtime/site` with an empty destination
to generate a complete site, including Thompson readings. The publisher
rebuilds Bluebonnet assignment links from the catalog and assignment index.
It needs no student PDFs or page renders. Serve that directory over HTTP or
HTTPS with JavaScript MIME types.
Opening HTML directly from disk may prevent PDF.js modules from loading.

For GitHub Pages, `python3 scripts/pages.py --deploy` builds and pushes only
the static edition to the origin remote's gh-pages branch. This publishes material
to that remote. To serve it publicly, select that branch and its root in GitHub
Pages settings. Repeat the command for each release. Local updates and normal
main-branch pushes do not trigger this separate deployment.

## Explore and contribute

See the [worksheet roadmap](docs/worksheet-roadmap.md) for the subject pilots, print requirements and advanced ELAR reading list.
See the [history import guide](docs/history.md) for source inventories and offline rebuilds.

Start with the [Primrose protocols](docs/protocols.md) for asset ownership,
bulk proposals, merge review, learner state and the PRIMER1 grading and
worksheet audit exchange. Run `python3 verify.py` for a read-only check
of the current edition or pass a candidate asset directory.

Edit [worksheet and curriculum XML](docs/assets.md) in `assets/`.
Run `python3 publish.py` to refresh browser data and `python3 publish.py --check`
to verify it. Bluebonnet importers write separate proposals for review.
Use the [three-way XML merger](docs/assets.md#merge-three-editions) to
combine compiler, human and agent edits in a separate review directory.

- [Bulk math import](docs/math-import.md) covers English K–8, Algebra I, Geometry and Algebra II source downloads, search and compiler coverage.
- [Grades 6–8 compiler runbook](docs/secondary-runbook.md) covers the six-volume build, linker, coverage and reproducible worksheet defects.
- [Curriculum tools](docs/curriculum.md) covers indexing, maps and the Grade 6 pilot.
- [Contributor runbook](docs/debugging.md) describes the PDF protocol, tests and bug reports.
- [Materials and credits](NOTICE.md) documents the boundaries between software and content.

Original software uses [BSD-2-Clause](LICENSE). Original instructional
material and documentation use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Bluebonnet materials and adaptations have separate terms, including
noncommercial restrictions. The books and generated indexes stay local.
