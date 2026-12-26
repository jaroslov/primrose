# Primrose

Primrose is a pencil-first adaptive workbook. Write on a page, send a PDF
to a visual grader of your choice, and bring the graded file back. The
workbook checks the proposed next step against the current lesson's rules.

The project aims to support English language arts, math, history and
science. The working pilots cover addition, Grade 6 equivalent ratios and a five-room
equation sequence spanning Grades 6–8.
The curriculum tools and source books are optional for running the pilots.

## Try a worksheet

Install [uv](https://docs.astral.sh/uv/), clone this repository and run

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

For a direct link, open [Grades 6–8 equations](http://127.0.0.1:8123/equations.html).
You can also open [equivalent ratios](http://127.0.0.1:8123/ratios.html) for the learner,
teacher and parent views, or [addition](http://127.0.0.1:8123/) for a shorter
example. Stop the server with Ctrl+C.

On the Mac hosting [ha-mbp.local](http://ha-mbp.local/primrose/map.html),
run `./scripts/update.py` to serve the working checkout, including changes
to the XML assets. `./scripts/update.py --install-hooks` also enables
automatic refreshes after Git merges, checkouts, rebases and commits.

1. Write with a stylus or mouse. Print both pages to PDF and check the ink.
2. Give the file to a visual model that can return PDFs. Ask it to grade
   page one using page two and return a PDF with the requested text line.
3. Open the graded PDF on the original worksheet. Editing the ink after
   export invalidates the old submission.

The server binds to loopback by default. To use a tablet on a trusted
network, supply the computer's LAN address as the first argument to
`./start.sh`. There is no authentication.

## Where learner data goes

The three views share one browser profile and origin. They have no access
controls. Addition uses local storage. Ratios uses IndexedDB for work,
history and returned PDFs. Clearing site data erases progress. PDFs do
not yet carry a portable learner profile.

The local server reads the final page of an uploaded PDF in memory.
Only open files from a trusted source. Sharing a worksheet with an
external grader sends that grader the work visible in the PDF. Keep
identifying details out of submissions and bug reports.

## Explore and contribute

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
