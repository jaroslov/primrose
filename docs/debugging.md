# Contributor runbook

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

The final page needs exactly one selectable line such as
`PRIMER1 0123456789abcdef CICCIC review`. The ID matches one worksheet
revision. Each of six positions can be correct (C), incorrect (I) or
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
