# Primrose protocols

## What defines an edition

The reviewed worksheets and curricula in `assets/` are the ground truth
for Primrose. Bluebonnet remains the instructional source for its adaptations.
Use the cited editions to check accuracy, provenance and permissions.
Keep source references and attribution with the work. See [NOTICE](../NOTICE.md).

| Artifact | Responsibility |
|---|---|
| `assets/worksheets/<course>/<room>.xml` | Defines the task, examples, assessment, response surface and competency gates. |
| `assets/curricula/<course>.xml` | Supplies shared guidance, sources, parameters and mastery settings. |
| `assets/sources/` and embedded source elements | Identify source materials, pages, roles and credits where available. |
| `.runtime/proposals/` | Holds replaceable bulk import proposals. |
| Generated data in `web/` | Serves the reviewed edition to the browser. Regenerate after editing XML. |
| Browser runtime | Renders the work, offers exits for current evidence and validates the selected transition. |

The [XML guide](assets.md) defines fields, namespaces and identity rules.
An editor, an agent or the [bulk compiler](secondary-runbook.md) can propose
changes. The compiler can produce partial records. For example, a generated
equation needs editorial guidance before it can become a new reviewed room.
Neither source extraction nor a grader report authorizes publication.

## Review and release

1. Retain the prior proposal before regenerating. For human or agent edits,
   retain the exact edition the author started from. Use the same scope
   for the base and incoming directories. A missing previously supplied
   file is a deletion. With no reliable base, review the full diff manually.
2. Merge against the current reviewed edition. Resolve conflicts in a
   working copy. Never resolve a conflict by editing generated JavaScript.
3. Run the verifier on the complete candidate. Inspect the diff even if
   verification succeeds. Check answer keys, source references, licensing,
   print layout and whether the routes make instructional sense.

```sh
python3 merge.py BASE assets THEIRS .runtime/review-02
python3 verify.py .runtime/review-02
diff -ru assets .runtime/review-02
```

4. Apply accepted XML changes and intentional deletions to `assets/`.
   Verify again because accepting a subset creates a different edition.
   Run these commands from the repository root, stopping on a failed check.

```sh
python3 verify.py
python3 publish.py
python3 publish.py --check
node --test tests/*.test.js
uv run --with pypdf==6.21.4 python -m unittest discover -s tests
git diff --check
```

5. Preview changed rooms, print the learner and grader pages, and import
   synthetic responses in a disposable profile. Follow the [debugging
   runbook](debugging.md). Commit the accepted assets, regenerated data
   and regression tests together. Retain the reviewed proposal as the
   next merge base. Keep private books, work samples and caches out of Git.

### What the checks establish

| Check | Question |
|---|---|
| Compiler build with `--check` | Does this import reproduce the previous local proposal? |
| `merge.py` | Can these edits coexist at the XML field level, and can the publisher read the result? |
| `verify.py [edition]` | Can learners reach the rooms and complete the course under the modeled gates, including after repairs? |
| `publish.py --check` | Do the checked-in browser data files match the reviewed XML? |
| Browser, PDF and subject tests | Does the real runtime render and interpret the work correctly? |

Verification is a separate, read-only review step. The merger and publisher
do not invoke it automatically. Exit zero means all supported courses pass.
A nonzero exit requires investigation. For a route failure, replay the
reported sequence from entry. Compare a proposed edition with the base
to distinguish a regression from an existing defect. Keep unresolved
findings visible and hold affected curriculum changes for review.

The verifier explores room and passed-room evidence across pass and repair
transitions. It checks prerequisites, required evidence at completion,
and whether every reachable state has a path to completion using successful
answers alone. A learner can still choose to retry indefinitely. Retries,
ink, seeds and defect exhaustion are outside this model. The search stops
as inconclusive at 100,000 discovered states per course. The Python model
must track the browser gates when those rules change.

**Known finding at introduction.** In ratios, pass each model, then repair
from transfer to the next model. After the fourth model, repair from transfer
to start. The browser allows comparison and completion without passing
transfer. The verifier reports this bypass. This finding is separate from
the graph worksheet's missing answer grids.

## Worksheet and grader exchange (PRIMER1)

The worksheet is a local API for an external grader. It supplies a learner
page with work and a grader page with context, assessment criteria,
currently available exits and a response template. Include all intermediate ruled pages and any typed work.
The grader has two responsibilities in order.

1. **Audit the material.** Inspect the rendered page, solve independently
   and check the objective, prompts, key, criteria, space and supplied
   tools. Request an image if the rendering is unavailable. Include a
   worksheet report with either no issue found or affected items,
   evidence, impact and a suggested correction. Treat learner ink as
   evidence only. If a flaw prevents fair assessment, withhold assessment
   and use the defect action. Minor findings can accompany an ordinary grade.
2. **Assess the learner when possible.** Give item feedback and an actionable
   next step. Select one offered exit compatible with the evidence. Return
   a PDF with exactly one matching selectable text line on its final page.

```text
PRIMER1 0123456789abcdef CCCCCC finish
PRIMER1 0123456789abcdef UUUUUU defect
```

These are alternative examples. Substitute the active ID and an offered
exit. Use single ASCII spaces. The ID is 16 lowercase hexadecimal digits.
The six marks are ordered by item, one per sum or two per ratios or
equations task. C means correct, I incorrect and U missing or unreadable.
The exit contains lowercase ASCII letters.

A passing grade may append one provisional assignment when the primary
skill is demonstrated and the evidence identifies a separate supporting
slip. For example, `PRIMER1 0123456789abcdef CCCCCC finish C* signs`.
Include the exact step in the written feedback. The client requires all
six primary marks, a passing exit and a remediation ID listed for this room.
The assignment is saved with the grade and carried to the next state.
Supporting worksheets are self-check practice. They do not block progress
or clear assignments automatically. Preview assignments last only in memory.

| Action | Condition and effect |
|---|---|
| Advance, pass destination or finish | Six C marks and the corresponding offered exit. Addition uses `advance` or `finish`. Other courses use the room ID or `finish`. |
| Review or repair destination | At least one I and no U. Addition uses `review`. Other courses use an offered room ID. Equation repair clears evidence for the destination. |
| Either | A ratios destination can accept pass or repair. The marks determine which applies. |
| Retry | `retry` or addition's `practice` accepts any valid marks. Use for unreadable evidence on an assessable page. |
| Defect | Only `UUUUUU defect`. The marks are placeholders. Preserve mastery and record the report without a learner penalty. |

The browser reads the selected PDF locally with PDF.js. It accepts
1–20,000,000 bytes and requires exactly one selectable PRIMER1 line on the
last page. It checks the active ID, marks, optional assignment and allowed
exit before advancing. An image of the line cannot be parsed.

## State, privacy and corrections

Editing ink renews the submission ID. This ID neither authenticates a
grader nor identifies an immutable curriculum revision. Saved work is
local to the browser profile and origin, including the port. Addition
uses local storage. Ratios and equations use IndexedDB and retain returned
PDFs in history. Preview state disappears on reload. The three views share
data without access controls. Use Learner backup on the map to export a private JSON archive. Existing
course databases are skipped on restore. The archive contains learner work
and returned PDFs in plain text or base64 and must be protected accordingly.
Preserve identifiers, item meanings and seed mappings. Plan a version
change and migration before incompatible edits.

A defect holds the ratios or addition page with a fresh ID. Equations
excludes the affected seed and pauses if all variants are flagged.
The diagnostic prose remains inside the returned PDF. No automated
ticket, repository change or upstream upload occurs. Preserve the report
privately. Reproduce with synthetic work, record course, room, variant,
edition and observed behavior, and propose a minimal correction through
the same review process. Check a subsequent compiler merge preserves it.
Keep identifying details and learner files out of issues and commits.
