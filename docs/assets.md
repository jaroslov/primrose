# Editing Primrose worksheets

Bluebonnet remains the instructional source for the Bluebonnet pilots.
The reviewed Primrose edition lives in `assets/`. An editor can correct
a worksheet there without downloading textbooks or running a compiler.
Run `python3 publish.py` to generate the Mathematics hierarchy in
`web/map.html` and the workbook data. The publisher uses `templates/map.html`
and follows the compiled competency order, taking each room title from its worksheet.
`ROOM_ALLOWLIST` in `publish.py` selects individual rooms, including the original 15.
`TRANCHES` selects complete topics in map order. Algebra 1 covers all 46 catalog
lessons across 11 topics. All use native sets. The three sequence lessons use
the original sequence generator. The other 43 have native variants alongside
the original source sheet for replaying older work.
Grade 8 covers 50 lessons in 13 topics across five modules. Two lessons in
`8-m4t1` use the existing Equations workbook. The other 48 lessons each have
12 native practice sets. Earlier saved PDF worksheets still open with their
ink. Start a new attempt to use a native set. Select Grade 8 to see those two shared
rooms alongside inequalities in Module 4. Their saved work stays in Equations.

Grade 6 covers 59 catalog lessons across 14 topics. Grade 7 covers 52 across
13 topics. Each grade has five modules. The existing Equations workbook supplies
two Grade 6 lessons and one Grade 7 lesson. The other 108 lessons each have
12 native sets of three tasks. The seven original Ratios rooms remain available
separately in Grade 6 and retain their progress.

The map groups workbooks by level and the module and topic in their tranche
IDs. These headings control navigation only. Worksheet gates determine
progress within a workbook.

Run `python3 tranches.py` to refresh the inventory and `./scripts/update.py`
to regenerate the Bonjour site from the checkout.

For a separate, complete copy of the website, run
`python3 publish.py --output .runtime/site`. The update script uses the
same publisher for the Bonjour site.

## Generate Geometry and Algebra 2

Geometry has 58 native worksheets in 13 topics. Algebra 2 has 50 in 12 topics.
Each worksheet has 12 sets of three questions and links to the complete
Bluebonnet assignment. Saved Geometry attempts from the source edition
reopen on their original page with the original grading groups. A new
attempt uses a native set.

Geometry uses `geo_coordinate.py`, `geo_proofs.py` and `geo_applied.py` in
`compiler/proposals_algebra/`. The `triangle` plot in a square Cartesian
plane hides the axes and uses three named vertices in coordinate order.
For example, the following figure marks a hypotenuse, a leg and a right angle.

```xml
<g:plane id="0" bounds="-10 10 -10 10" xmlns:g="urn:primrose:graph:1">
  <g:triangle id="0" vertices="ABC" points="-7,-6 7,-6 -7,7"
              ticks="BC AB" arcs="" right="A"/>
</g:plane>
```

Within a question, sides listed first receive one tick, sides listed second
receive two, and so on. Vertex letters in `arcs` work the same way for angles.
The compiler compares lengths and angle cosines for matching marks and
checks right angles, point names, scale and nondegeneracy. Students use
only the marked facts when reasoning about congruence.

Run `./scripts/highschool.py` for proposals under `.runtime/proposals`.
Add `--course Geometry` or `--course AlgII` to select one course. The write
command replaces generated curriculum and worksheet XML. Edit the topic
definitions and Geometry question groups in `scripts/highschool.py`.
Algebra 2 uses `compiler/proposals_algebra/algii_first.py` for modules 1–3
and `algii_last.py` for modules 4–5.

```sh
./scripts/highschool.py --write
./scripts/highschool.py --check
./scripts/update.py
```

The checked-in assignment index identifies pages by student book checksum.
Geometry volume 1 has incorrect running heads on PDF pages 80 and 561.
The scanner records these continuations under the enclosing lessons for
this edition only. Recheck them when changing editions.

## Generate Grade 6 and 7 workbooks

Run `./scripts/middle.py` to preview the curriculum and worksheet XML under
`.runtime/proposals`. Use `--grade 6` or `--grade 7` to limit the output.
The write command replaces the generated XML for the selected grades. Make
lasting edits in the topic map in `scripts/middle.py` and the lesson generators
in `compiler/proposals_algebra/{six,six_data,seven}.py`. Keep workbook and
room IDs stable so that earlier attempts still refer to the same room.

```sh
./scripts/middle.py --write
./scripts/middle.py --check
./scripts/update.py
```

The assignment index is checked in. After changing lesson anchors or source
editions, rebuild it with `uv run scripts/assignments.py` before publishing.
The native worksheets use the catalog lesson opening for attribution.
The separate assignment link uses the exercise pages.

## Generate native Algebra 1 sets

Run from the repository root. Without a write flag the generator places
proposed XML in `.runtime/proposals/worksheets`. Inspect the proposal before
updating the reviewed assets. Omit `--module 5` for all 43 conversions.

```sh
./scripts/algebra.py --module 5
./scripts/algebra.py --module 5 --write
./scripts/algebra.py --check
python3 publish.py
./scripts/update.py
```

The generator replaces only the `w:variants` subtree. Preserve manual
changes there in the generating code before regenerating. Room IDs,
prerequisites, support links and textbook references stay with the worksheet.
The web publisher consumes these XML assets without calling a generator.
Each set has three prompts and keys. The map selector picks a set, and retry
chooses a different eligible set. The `seed` is the saved index and `draw`
is the generator input after skipping duplicates. Preserve existing indices
when expanding sets. Legacy work retains its original PDF page and keys.

### Cartesian planes

Declare `xmlns:g="urn:primrose:graph:1"` on the worksheet. After the prompt,
a plane with no plots provides a blank drawing surface. To supply a graph,
add mathematical objects. Bounds are left, right, bottom, top and include
the origin. Each child ID identifies the object for XML merges.

```xml
<w:item id="1" answer="Vertex (2, 3). The parabola opens down.">
  <w:prompt>Find the vertex and state the opening direction.</w:prompt>
  <g:plane id="0" bounds="-6 6 -6 6">
    <g:quadratic id="0" a="-1" h="2" k="3" />
  </g:plane>
</w:item>
```

`compiler/cartesian.py` validates the numeric fields. The SVG renderer
in `web/cartesian.js` shares the worksheet coordinate layer with pen input,
printing and history. A quadratic represents a(x−h)²+k, a radical represents
a√(x−h)+k, and a sideways V represents x=h+|y−k|. A line takes m and b.
The points, polygon and polyline elements take a space-separated list
of coordinate pairs such as `points="0,1 1,4 2,5"`. The vocabulary also
supports an individual point, segment, ray, ellipse, cubic and exponential.

These are competency-based adaptations. A native source-page anchor does
not establish that every subproblem or continuation has been converted.

## Change one worksheet

1. Edit the XML in `assets/worksheets/<course>/<room>.xml`. For example,
   change the worked example in `addition/ten.xml`. Preserve room IDs,
   variant seeds, item IDs and their meanings for saved work and PDFs.
2. Run `python3 verify.py` and investigate any route failures using
   the [review protocol](protocols.md#review-and-release). Once verified,
   run `python3 publish.py` from the repository root. It uses only the
   standard library for validation and publication.
3. Run `python3 publish.py --check` to detect stale browser data. Preview
   the room and its PDF, then review and commit the XML and generated
   browser data together. Resolve any generated file conflicts by
   republishing after resolving the XML.

## Connectivity and work

Run `python3 graph.py` to print the derived graph as JSON. Pass an edition
directory to inspect a candidate. The graph compiler reads only worksheets.
Publication and verification use it directly. The course XML supplies shared
guidance and mastery policy. Older editions with explicit room lists and
worksheet links remain readable by the publisher.

Each worksheet in `assets/worksheets/<competency>/` declares one gate.
For example, the addition entry worksheet has this gate.

```xml
<w:gate xmlns:w="urn:primrose:worksheet:1"
        competency="addition" level="ten" after="small" entry="yes" />
```

- `level` names the output within the competency. `after` names its direct
  predecessors, separated by spaces. Levels form a partial order. Exactly one
  worksheet starts the course. Earlier levels can serve as remediation.
- The compiler emits successive topological layers. Within a layer, smaller
  integer `priority` values come first (default zero). Ties produce a warning
  and use worksheet ID order. Worksheets sharing a level share its predecessors.
- By default a pass opens the immediate successor levels, or `finish` at a
  leaf. Repair returns to predecessor levels. Explicit `pass` and `repair`
  lists override these defaults in the given order. A level expands to its
  worksheets, excluding the current worksheet. The compiler derives incoming
  connections. Missing levels, precedence cycles and unreachable rooms fail
  compilation. Routing cycles are allowed.
- Ratios uses a shared `model` level for four parallel methods. The browser
  applies the existing evidence rules to the available routes. Run
  `python3 verify.py` to check state-dependent mastery and recovery.

The current work kinds use the existing browser renderers.

- Addition defines an inclusive sum range for single-digit operands.
- Ratios defines three prompts and rubrics, the objective, optional
  drawing guidance and model settings. Prompts interpolate the course
  pair with tokens such as `{a}` and `{bDouble}`.
- Equations defines twelve seeded variants per room, each with three
  numbered prompts and answer keys.

The namespace `urn:primrose:source:1` identifies references and credits.
Ratios shares student, teacher and family references in
`assets/sources/ratios.xml`. Equation rooms retain their individual
student volume, lesson, pages, digest and license. Check references and
credits against the relevant edition when accepting changes.

## Review an import

The [secondary compiler](secondary-runbook.md) proposes equation rooms
and a curriculum. The [ratios importer](curriculum.md) proposes source
references. Both write replaceable XML under `.runtime/proposals/`.
For example, after a secondary build, compare the two versions with

```sh
diff -ru assets/worksheets/equations .runtime/proposals/worksheets/equations
diff -u assets/curricula/equations.xml .runtime/proposals/curricula/equations.xml
```

A difference may be a deliberate correction already in Primrose.
Review individual changes against Bluebonnet and apply selected edits
to the reviewed XML. Keep manual changes out of the proposal directory
because the next build can overwrite them. Compiler `--check` tests
local proposal reproducibility. Publisher `--check` tests the reviewed
edition against the browser files.

## Merge three editions

Use `python3 merge.py BASE OURS THEIRS OUTPUT`. Use directories with
paths relative to the asset root. The merger compares XML by element.
It preserves JSON catalogs and source notes as whole files. If both sides
edit the same JSON file differently, resolve that conflict before retrying. OURS is the complete
reviewed edition. BASE and THEIRS must cover the same scope. For a
compiler update, save its previous proposal before regenerating it.
This example assumes the previous proposal is still available and both
snapshot paths are new.

```sh
test ! -e .runtime/import-01 && cp -R .runtime/proposals .runtime/import-01
python3 compiler/secondary.py build --offline
python3 merge.py .runtime/import-01 assets .runtime/proposals .runtime/review-02
python3 verify.py .runtime/review-02
diff -ru assets .runtime/review-02
```

For a human or agent correction, use the edition the editor started
from as BASE and their edited copy as THEIRS. A patch may contain just
one worksheet if both BASE and THEIRS contain that relative path.
A missing file in THEIRS that existed in BASE means deletion. A file
absent from both stays as reviewed. Without a trustworthy base, use the
two-way comparison above. Local proposal snapshots are disposable unless
you explicitly retain them.

The merger compares namespace and element name, then ID, variant seed
or ratio pair. Singleton elements use their name. Attributes and leaf
text merge independently. An unchanged field accepts the other side's
edit. Identical changes agree. Competing values, incompatible ordering
and edits against deletions stop the merge. Resolve the reported fields
in a working copy and rerun. XML formatting and comments are outside
the model and may disappear on rewritten files.

A successful merge checks the combined XML structure and creates a fresh
review directory. It leaves all three inputs and the live site alone.
Review the diff, check that changed prompts still agree with their keys,
and copy accepted files into `assets/`. Review deletions separately.
Publish and test as above. Save the new proposal as the next base after
review, including any changes you deliberately declined. The compiler
only proposes the fields it extracts or generates. New rooms need
editorial fields before the combined edition can pass validation.

## Worksheet controls

- Each worksheet has a parent activity. Ratio worksheets also specify
  teacher guidance and preview evidence. Course guidance supplies shared
  completion, grading or family messages.
- Equation worksheets use a direction and a rubric with one
  `{answer}` placeholder. Their `prerequisites` gate entry independently
  of `repair` destinations. The curriculum lists required rooms for
  completion. The ratios curriculum identifies the transfer checkpoint
  and each worksheet declares whether it counts as a model.
- A work element uses `surface="blank"` by default in the reviewed
  edition. For ratios and equations, an editor can instead set
  `surface="grid" columns="24" rows="16"` or
  `surface="table" columns="3" rows="2"`. Dimensions range from 1 to
  24. Each item receives the same surface. Check the largest possible
  answer, tick legibility and print layout. The optional `ratioPlot`
  illustration is a worked example separate from the answer surface.

The browser implements the supported work kinds, mastery algorithms,
six-mark PDF protocol and rendering primitives. XML chooses content and
parameters within those capabilities. A new interaction or scoring
algorithm still needs runtime support.

### Algebra 1 sequences

Run `python3 compiler/sequences.py` to regenerate proposed worksheets in
`.runtime/proposals/worksheets/sequences/`. The generator uses the Algebra I
student volume 1 catalog entries for module 1, topic 2. Review these proposals
against `assets/worksheets/sequences/` before accepting edits. The reviewed
XML remains the input to `python3 publish.py`. The shared seeded workbook
uses the course title and level from `assets/curricula/sequences.xml`.

### Embedded Bluebonnet assignments

Use a placeholder course when a native generator is missing. For a complete
topic, put its tranche ID on the course, for example `tranche="AlgI-m4t1"`.
The publisher requires one worksheet per catalog lesson in that topic.
Order and gates come from the worksheets. Use `python3 tranches.py` to
refresh the lesson inventory and `python3 tranches.py --tranche AlgI-m4t1`
to inspect this topic. In the
worksheet's student reference, `page` is the catalog lesson opening and
`exercise` selects one reviewed PDF page inside that lesson. In
`powers/integer.xml`, these are pages 40 and 64 of book 21754939.
Three `w:item` elements identify the question groups and the two
grading criteria per group. Verify the source page visually before choosing
these groups. The course XML supplies its attribution.

Run `python3 publish.py` or `./scripts/update.py`. Publication uses the
catalog, worksheet references and assignment index to recover student
edition URLs and PDF page numbers. It does not package page images.
For optional local editorial review, `uv run compiler/embedded.py --offline`
can render pages from cached PDFs outside the site.
A placeholder without an exercise reference still prints the ungraded
authoring request. To promote a room to native practice, keep the IDs,
replace its placeholder work and course kind, and preserve its supporting
edges. Review saved work compatibility before changing the layout.

### Supporting practice

Declare an optional edge directly in a worksheet, alongside its gate.

```xml
<w:remediation id="signs">A minus sign disappeared when copying a step.</w:remediation>
```

The ID resolves to `assets/remediation/signs.xml`. Its title, short
example, three tasks and answers build a separate writable self-check page.
These edges have no effect on prerequisite order, recovery paths or required
mastery. The map exposes them for practice and the grader page lists each
ID and the observation that warrants it. See the [grade protocol](protocols.md).

## Check PDF page coverage

Run `./scripts/coverage.py` for the catalog inventory. Run
`./scripts/coverage.py --tranche AlgI-m1t1 --strict` to check the reviewed
Algebra 1 pilot and fail on gaps. JSON reports in `.runtime/coverage/` retain
all uses of each physical PDF page. Each page counts once, with native
worksheet provenance taking priority over assignment pages, then contextual
links. An index entry or a lesson opening alone does not cover the lesson.
The separate legacy ratios edition has no matching catalog identity.

For another topic, follow `assets/sources/functions.xml`. Use the workbook
ID for the filename. Check inclusive PDF page bounds against each edition,
including material before and after the numbered lessons. A scope defines
what to audit. Inside it, a range creates a link to its first page and
displays the span in the Teacher or Parent room map. Omit the room for
topic-wide resources. Use an `s:exclude` element with first and last
attributes and a written reason for intentional omissions. Exclusions
cannot overlap actual uses. The checker measures references, not how
completely the worksheet reproduces or teaches the source content.

### Generate practice sets and original assignment links

Run `./scripts/grade8.py --write` or `./scripts/algebra.py --write` to regenerate
the worksheet variants. Use `--module 5` to limit the change or `--check` to
detect stale variants. Run `./scripts/update.py` to publish the assets locally.

Run `uv run scripts/assignments.py` to rebuild `assets/sources/assignments.xml`
from cached Grade 6–8, Algebra 1, Geometry and Algebra 2 student editions. Use `--check` to compare.
The compiler checks each page range and records reviewed heading-only pages at either end
as exclusions. The Bluebonnet assignment view lists links to each original
PDF page. A browser may download the whole book and ignore the page fragment,
so the page numbers are visible. For handwriting, printing and recovering
older ink, choose the original student PDF from the device. PDF.js reads it
locally. The browser checks the page count and verifies the catalog digest
when Web Crypto is available. Ink retains its original browser storage keys.
The PDF must be selected again after a reload. Native worksheets and grade
imports do not require a student PDF.

### Check both directions and assignment completeness

Run these commands from the checkout.

```sh
./scripts/coverage.py --room functions/quantities
./scripts/coverage.py --page 21754941/61
./scripts/coverage.py --tranche AlgI-m1t1 --scan --strict
./scripts/coverage.py --tranche AlgI-m1t1 --require-learner
./scripts/coverage.py --course Geometry --check-assignments
./scripts/coverage.py --course AlgII --check-assignments
./scripts/coverage.py --course AlgI --check-assignments
./scripts/coverage.py --course 6 --check-assignments
./scripts/coverage.py --course 7 --check-assignments
./scripts/coverage.py --course 8 --check-assignments
```

Room lookup includes shared workbook resources. Page lookup reports all
uses of that physical PDF page. The audience “both” means teacher and
parent. The JSON fields `lessons`, `targets` and `pages` index lesson openings,
Primrose assets and physical pages respectively. A lesson counts once when
at least one published native or source-based room points to its opening.
A course report includes all catalog books for the course. A tranche
report uses reviewed PDF boundaries.

The optional scan uses uv and pypdfium2 to read cached student PDFs under
`.runtime/bluebonnet/math`, verifying their catalog checksums first.
It matches module, topic and lesson assignment headings anywhere on a
page within each published lesson, including native rooms. It includes pages before the chosen
sheet. It can flag header-only pages and cannot recognize continuations
with no assignment heading. Check the PDF before drawing conclusions
about individual exercises. Native generators need separate review.

With `--strict`, unaccounted pages or lessons without practice fail the
check. With `--scan`, strict mode also fails on unmatched assignment headers
or assignment pages without a matching room use or documented exclusion.
`--require-learner` implies both flags and also fails for assignment pages
available only as resource links. Status 1 indicates gaps. Status 2
indicates an input or configuration error. Scan results use the suffix
`.scan.json` so ordinary lookups preserve the last scan.

## Language Arts pathways

Run `python3 graph.py --languages` to inspect paths in the curriculum XML,
including reserved paths. The room map uses only published courses and hides
empty groups. The course generator supplies these curriculum attributes.

| Material | instructionLanguage | targetLanguage | stage | entryPathway |
|---|---|---|---|---|
| Current English grammar, punctuation and sentence diagrams | en | en | foundations | native |
| Future English course taught in Vietnamese | vi | en | foundations | esl |
| Current English literature, composition and argumentation | en | en | advanced | omit |

The target language determines the branch. Instruction language identifies
the language of the explanations. Both fields accept `en`, `es` and `vi`.
The pathway describes the material. A learner can work from either path.

The English foundations paths both provide `en.proficiency`. Advanced
courses build on that same competency and appear once. This connection
describes preparation across courses. It does not award proficiency,
lock rooms or change a learner's progress. Worksheet gates still control
progress within each course.

For a future ESL import, give each workbook a distinct course ID and use
the existing source, verification and publication tools. Set its target to
`en` and its pathway to `esl` regardless of the language of instruction.
Keep the shared advanced courses and their saved-work IDs unchanged.

## Calculus and Language Arts

Run `./scripts/classics.py` to build a proposed edition in `.runtime/classics/`.
Use `./scripts/classics.py --write` to replace the generated textbook XML in
`assets/` and `./scripts/classics.py --check` to compare it to the source models.
Run `python3 publish.py` to regenerate the map, worksheets and reading index.
Use `./scripts/update.py` to refresh the local site. Publication reads the
reviewed XML, so a manual edit there survives publication but can be overwritten
by an explicit compiler write.

The compiler reads the checked-in Gutenberg sources in `assets/sources/thompson/`
and `assets/sources/reed/`. The source files include their distribution terms.
The reading inventory in `assets/catalogs/classics.xml` records their hashes,
Thompson's numbered exercise counts and the line spans of the numbered English
lessons. Appendices are outside those spans. The English reading links open Gutenberg
online and use browser text fragments, so browsers without fragment
support may open at the beginning of the book.

`compiler/thompson.py` and `compiler/differentiation.py` supply chapter practice.
Chapters I–XVI and XVII–XXI are separate workbooks with independent progress.
The chapter sequence includes focused practice in `compiler/thompson_skills.py`
and `compiler/integration.py`. `compiler/reed.py` indexes both
English books and supplies the first twelve Graded lessons. It extracts some
sentence lists and uses authored patterns for the other tasks. A worksheet
diagram records a subject and predicate for the example. The learner draws
answers on the normal ink surface and the PDF grader checks them.

For each new worksheet, include a reading reference and a competency gate.
The publisher checks both directions between the reading inventory and the
worksheets. A reading with no published practice appears as Reading only.
The Bluebonnet PDF page checker remains separate.

### Thompson outline and integration practice

The three additional workbooks are independently startable. Open the same
numbered **Mixed integrals** set in each to use identical examples. The map
offers links to the matching previews. Saved attempts draw sets independently.

* **Choose a strategy** asks for a viable method and the feature that suggests it.
* **Set up the integral** supplies the method and stops at an equivalent integral.
* **Finish a supplied setup** supplies the transformation and asks for an antiderivative.

The setup and execution workbooks also have focused drills. The chapter
workbook uses full solutions. Trig substitution is an editorial supplement.

`compiler/thompson_outline.txt` gives the first TeX line, stable ID and label
of each narrative section or exercise set. The edition hash protects those
boundaries. The indexer detects individual numbered items, preserving subparts
together. Its ITEMS table associates each with a related topic or a dash for
an item without a match. BINDINGS and the worksheet models connect rooms to
topics. Related practice may cover only a supporting skill. It does not prove
an original exercise was reproduced or all of its demands were met.

`./scripts/classics.py --write` emits both worksheet references and the reverse
catalog. The publisher and `./scripts/thompson.py` reject mismatches. The latter
also accepts `--edition PATH` for a proposed XML directory. Coverage spans the
numbered chapters, excluding front matter, epilogue, tables and answer keys.
Use the printed page numbers of the Gutenberg edition.

```sh
./scripts/thompson.py --room setup/fractions
./scripts/thompson.py --source XIX-9
./scripts/thompson.py --page 230
./scripts/thompson.py --gaps
./scripts/thompson.py --strict
```

Strict mode fails while any narrative section or numbered item has no related room.
The generated `thompson.html` is accessible from the reading index and room map.

### Local Thompson passages

`python3 publish.py` builds `web/thompson/` from the pinned Gutenberg HTML
archive in `assets/sources/thompson/pg33283-h.zip`. The source is
[Project Gutenberg eBook 33283](https://www.gutenberg.org/cache/epub/33283/pg33283-h.zip).
The archive contains the complete edition, its license, diagrams and SVG
equations. No download or TeX installation is needed at publication time.
The output directory is ignored by Git. Rebuild it after checkout.

Use `./scripts/thompson.py --source substitute` or the source outline to find
a local reading. The outline ID gives the path, for example
`thompson/substitute.html` or `thompson/XIX-9.html`. Each ¶ links to a
paragraph within that edition. Section IDs remain the reference keys when
refreshing a source. Paragraph numbers depend on the edition.

The worksheet reading's `focus` selects a linked narrative section in its
primary chapter. Other references remain available through the source outline.
Change the defaults in `compiler/thompson_reader.py` and regenerate with
`./scripts/classics.py --write` when changing the generator. Refreshing the
archive requires reviewing BREAKS against its HTML line numbers, checking
exercise alignment and updating the digest. The TeX and HTML editions use
different page numbering. Their readings are matched by topic and exercise ID.

## Working paper

Set the optional `paper` attribute on a worksheet’s `w:work` element to
`ruled`, `dotted` or `graph` to override its default. Geometry, science
and coordinate-grid tasks default to graph paper. Language arts and
social studies use ruled paper. Other math uses dots. This choice is
independent of the answer surface and drill links. A learner can change
the ruling on each page without changing the handwriting coordinates.
Older pages without style metadata remain ruled.

Keep returned PDFs privately. Browser data is a working copy that can be
cleared. Clearing it removes drafts and progress, including the current
submission ID needed to import a grade. A portfolio backup preserves
browser state for transfer. Returned PDFs alone do not restore that state.

## Worksheet translations

English worksheet assets define the rooms, variants, figures, scoring and routes.
The publisher requires Spanish and Vietnamese coverage for math, science
and social studies. Language Arts is independent of this setting.
Science and social studies use `assets/translations/<course>.json`.

Run `python3 scripts/translations.py matter > /tmp/matter.json` to prepare
a review copy. Use a separate output path because the tool reads the current
catalog. It keeps translations for exact English matches, drops unused entries
and leaves new text blank. Review both languages, including units, wording,
question order and agreement with the original grading criteria. Preserve the
single `{expression}` slot for generated evaluation questions. Put the reviewed
file in `assets/translations/` and run `python3 publish.py`. Missing translations
for covered fields stop publication. Run `node tests/translations-browser.cjs`
against the local site with PRIMROSE_URL set to the site root.

### Science and social studies

The same command works for each course, including `motion`, `texasrevolution`
and `ushistoryprimary`. In Motion, preserve the numbered slots in order.
They carry the original numbers through every variant. Check units, direction,
the distinction between distance and displacement, and speed versus velocity.

For history multiple-choice sheets, translate the question and each answer
separately. The publisher supplies the original A–D labels and reuses the
catalog entries in practice cards, hints and explanations. Preserve paragraph
breaks and A/B passage markers. Use month names in dates to preserve the
numeric day and year. The publisher checks the numbers and rejects duplicate
choices. Review translations against the source and key, including differences
between intentionally incorrect choices. The catalogs include machine-assisted
drafts. English source links, credits and grading criteria remain available.

### Math

Run `python3 scripts/translations.py math > /tmp/math.json` to refresh the
shared catalog for practice workbooks, Addition, Ratios, Equations and the
built-in Algebra 1 cards. Review the changes and save them to
`assets/translations/math.json`. Integer Operations retains its existing
`integers.json` catalog and the single-expression convention above.

The compiler replaces mathematical spans with numbered slots before lookup.
For instance, `Solve −2(x+3)≤4.` becomes `Solve {0}.`. Use each slot exactly once
in order. The publisher restores the original notation for each variant.
It rejects missing text, changed slot order, extra digits, unbalanced changes
to parentheses, changes to selected math symbols and duplicate drill choices.
Check the actual meaning, units, diagram captions, mathematical vocabulary and
answer choices during review. Automated validation cannot verify translation
quality. The initial Spanish and Vietnamese catalogs are machine-assisted drafts.

The map remembers the browser language. A direct worksheet URL can override it
with `?lang=es` or `?lang=vi`. Both versions use the same room, variant, ink,
grading identity and history. Translated sheets ask for feedback in the selected
language. Original references, external AutoTutor activities, teacher keys and
the machine grading protocol retain their source language.
