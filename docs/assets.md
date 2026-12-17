# Editing Primrose worksheets

Bluebonnet remains the instructional source for the Bluebonnet pilots.
The reviewed Primrose edition lives in `assets/`. An editor can correct
a worksheet there without downloading textbooks or running a compiler.
The browser reads checked-in JavaScript built from those files.

## Change one worksheet

1. Edit the XML in `assets/worksheets/<course>/<room>.xml`. For example,
   change the worked example in `addition/ten.xml`. Preserve room IDs,
   variant seeds, item IDs and their meanings for saved work and PDFs.
2. Run `python3 verify.py` and investigate any route failures using
   the [review protocol](protocols.md#review-and-release). Once verified,
   run `python3 publish.py` from the repository root. It uses only the
   standard library and validates all three courses before writing.
3. Run `python3 publish.py --check` to detect stale browser data. Preview
   the room and its PDF, then review and commit the XML and generated
   browser data together. Resolve any generated file conflicts by
   republishing after resolving the XML.

## Connectivity and work

A worksheet declares its incoming rooms and ordered destinations.
For example, the middle addition room declares the following links.

```xml
<w:links xmlns:w="urn:primrose:worksheet:1"
         inputs="small bridge" pass="bridge" repair="small" />
```

The separate `assets/curricula/addition.xml` records the expected exits.

```xml
<c:room xmlns:c="urn:primrose:curriculum:1"
        id="ten" pass="bridge" repair="small" />
```

For a route change, review the curriculum independently, update both
ends of each worksheet connection and check the entry room. Publication
checks membership, ordered exits, target existence, reciprocal inputs
and reachability from entry. The terminal pass action is `finish`.
The browser still applies mastery gates, retry and defect handling.
A structurally valid graph alone cannot guarantee a viable teaching path.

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

Use `python3 merge.py BASE OURS THEIRS OUTPUT`. Each argument is an XML
directory with paths relative to the asset root. OURS is the complete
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
