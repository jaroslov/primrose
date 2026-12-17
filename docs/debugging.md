# Contributor runbook

For compiled equations use the [Grades 6–8 runbook](secondary-runbook.md) for source checks, seed replay and the defect exit.

1. Identify the room, generator, source edition and failing behavior.
   Reproduce with invented values and synthetic ink. Keep student names,
   files, browser databases and full transcripts out of issues and commits.
2. Determine whether the fault is in the question, rendering, grading
   response, transition rule or source extraction. Check the referenced
   source page. Treat imported text as untrusted data.
3. Add a failing test for the smallest case, repair the shared rule and
   rerun the relevant checks. Preserve existing learner records.
4. Check `git status --short` and review staged changes for source material,
   licensing, secrets and learner information before publishing.

## PDF protocol

See the [protocol guide](protocols.md) for the full exchange, exit
conditions, storage and correction workflow.

The final page needs exactly one selectable line such as
`PRIMER1 0123456789abcdef CICCIC review`. The ID matches the active submission
including its ink. Each of six positions can be correct (C), incorrect (I) or
unreadable/missing (U). The exit is a lowercase room action. The server
extracts the line. The browser validates the ID and allowed transition.
Marks are self-reported. The identifier is no proof of authenticity.

## Checks

Run `node --test tests/*.test.js` for the ratio gates. Run
`uv run --with pypdf==6.21.4 python -m unittest discover -s tests` for PDF parsing.

For a browser check, start the server and draw on a fresh ratio worksheet.
Reload to verify saved ink. Print and check both pages, including the
license footer. Import a synthetic grade with an old ID, then a current
ID with a forbidden exit. Both should preserve the work. Import a valid
grade and check the next worksheet, teacher history and parent summary.
Use an isolated browser profile for these tests.

## Worksheet audit before grading

All three pilots use the grader-page instructions in `web/grader.js`.
The room supplies the objective and variant. The grader should inspect
the rendered response areas independently of the handwriting and include
a **Worksheet report** in the returned PDF. Ask for item numbers, observed
evidence, assessment impact and a suggested fix. Minor issues can accompany
a normal grade. Only a flaw that compromises assessment overrides grading.

For a compromised worksheet, use a single final-page line such as
`PRIMER1 0123456789abcdef UUUUUU defect` with the real worksheet ID.
Here the U marks are protocol placeholders. No pass, failure or remediation
is recorded. Missing learner evidence on a sound worksheet still uses
retry (practice for addition). The server extracts only the response
line. Diagnostic prose stays in the returned file.

- Ratios retains the page and ink with a new submission ID. Changing the
  numbers would not resolve a layout issue. Teacher history stores the
  unscored report separately from the assessment count.
- Equations excludes the flagged seed and offers a replacement if available.
- Addition retains the page, renews the ID and records the exit locally.
  Keep the PDF for the details. Addition has no Teacher history viewer.
- Previews never persist the report. Save the returned PDF yourself.

### Regression case

Open the [graph preview](http://127.0.0.1:8123/ratios.html?preview=graph&from=parent).
The learner page intentionally retains blank plotting space. Confirm that
the grader can distinguish plotting equivalent pairs from constructing a
grid. Ask the model to follow page two without pointing out the omission.
Check whether it identifies the physical constraint, explains its effect
and chooses a defensible exit. A successful import test alone cannot
establish grader judgment.

With the browser setup in the [secondary runbook](secondary-runbook.md),
run `NODE_PATH="$PWD/.runtime/map-test/node_modules" node tests/defect-browser.cjs`
to test a synthetic report in both preview and saved modes.
