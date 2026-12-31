# Foundations of Freedom

High school civics follows all 49 document sets across the five units of Louisiana’s [DBQ workbooks](https://doe.louisiana.gov/educators/instructional-support/foundations-of-freedom).
It uses three selected questions per document set. The text on each printed
sheet is a condensed adaptation. The teacher view links to the reading,
student questions and teacher responses. See the [notice](../NOTICE.md#high-school-civics).

## Reproduce the course

```sh
python3 scripts/civics.py --fetch --write
python3 scripts/civics.py --extract
python3 publish.py
python3 publish.py --check
```

The first command downloads missing PDFs into `.runtime/civics`, checks
their hashes and builds the index and XML. The second repeats extraction
offline and compares the result with the saved index. The shared extractor
uses pdftotext when available and otherwise pypdf. This edition was checked
with pypdf.

Without the PDFs, run `python3 scripts/civics.py --write` to regenerate XML
from the checked-in index and review file. Run `python3 scripts/civics.py`
to check the XML, list page dispositions and trace each published question
back to both PDF editions. Use `./scripts/update.py` for local publication.

## Sources and scope

The [index](../assets/sources/civics/index.json) records 49 sets across
five units. It uses printed numbers 1–160. Add 10 for the student PDF
and 14 for the teacher PDF. The audit also accounts for front matter,
credits and covers across all 352 PDF pages. A used page can contain
additional questions outside the selection. Thirty task pages in each
edition have no selected question. The audit marks them as deferred.

The 147 prompts use short readings, descriptions of visual sources and
tables of selected graph values. Students can answer on paper without
opening the originals. Descriptions support interpretation but do not
test independent observation of the original image. For that, follow the
teacher links to the source pages. The plotted values on printed page 46
show a dip in the 97th Congress despite the general rise described in the
key. The turnout table on printed page 148 is an approximation from the
chart. Its younger age band differs from the population chart’s band.

The [review file](../assets/sources/civics/review.json) records passage
anchors, question openings, teacher response phrases, learner wording
and grading criteria. Extraction checks that each question occurs in both
editions and that its response phrase occurs on the corresponding teacher
page. This verifies page alignment. Interpretation of the source, wording
of adaptations and translations still require editorial judgment.

After four readings the compiler offers optional practice identifying
phrases from the preceding four documents. The three writing tasks remain
independent of practice. Browser checks exercise the paper, translations,
practice and grading transitions with `node tests/civics-browser.cjs`.
