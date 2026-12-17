# Curriculum tools

For the full middle-school index and playable equation sequence, follow
the [Grades 6–8 compiler runbook](secondary-runbook.md). The two tools below
are separate pilots. Run the
commands from the repository root with Python 3.9+, SQLite FTS5, curl and
Poppler's `pdftotext`. Both tools keep source PDFs in `.runtime/bluebonnet/`.
Consult [the source notices](../NOTICE.md) before sharing derived material.

## Grade 1 teacher edition

```sh
python3 compiler/curriculum.py sample
python3 compiler/curriculum.py search "make ten" --kind "exit ticket"
python3 compiler/curriculum.py lesson g1m2e1 3
python3 compiler/curriculum.py read g1m2e1 55
python3 compiler/curriculum.py map g1m2e1
```

Open `.runtime/bluebonnet/g1m2e1.html` locally. Expand a topic and lesson,
then select a page to inspect the original. Keep the PDF beside the map.
Numbers include the cover. Pages 178–179 have ambiguous activity headers
and are linked to Lesson 14 by footer.

The index connects published neighbors, exact objective matches and
topic-wide standards. These links do not establish prerequisite mastery.
Try `python3 compiler/curriculum.py index path/to/file.pdf` for another
English K–5 teacher edition with the same layout. Only the sample has
been tested. Reindexing replaces that grade, module and edition in one
transaction. Regenerate maps after reindexing.

## Grade 6 equivalent ratios

```sh
python3 compiler/ratios_source.py
```

This downloads the teacher edition, student edition and family guide
as needed and regenerates the source references and credits in
`.runtime/proposals/sources/ratios.xml`. Review changes against
`assets/sources/ratios.xml` and [publish accepted edits](assets.md). The checked-in
references are sufficient to run the pilot. Confirm the page numbers,
license and attribution against the source edition before changing inputs.

The six linked lesson openings are the published sequence. Primrose's
hand-authored practice path targets one task in Lesson 6. It checks a
foundation, one representation, transfer to new contexts, the remaining
representations and a final comparison. Completion records performance
on these exercises. There is no delayed retention test.

The learner writes three answers with two criteria each. The teacher
can inspect submitted work, the graded file and the route taken. The
parent view offers a home activity and reports the evidence so far.
