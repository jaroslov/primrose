# Grade 8 World History

Primrose follows the 13 chapters of [The Ancient World to the Medieval Era](https://www.coreknowledge.org/wp-content/uploads/2022/10/CKHG_World-History_SR_V1_Web.pdf)
and the 11 chapters of [Renaissance to Modern Day](https://www.coreknowledge.org/wp-content/uploads/2022/10/CKHG_World-History_SR_V2_Web.pdf).
Each worksheet focuses on one part of a chapter. For example, the chapter
on Maya, Aztec and Inca civilizations has a worksheet on the Inca. The three
written prompts per room adapt guided reading questions from the
[teacher guide](https://www.coreknowledge.org/wp-content/uploads/2022/10/CKHG_World-History_TG_V1V2_Web.pdf).
Unit assessments, projects and online activities remain outside this selection.

Students can answer from the printed passage. After four chapters, optional
drills ask which earlier passage contains a particular phrase. The teacher
map links each question to the relevant reader pages and the guide page with
the original question and suggested answer. See the [notice](../NOTICE.md#grade-8-world-history).

## Rebuild

Run these commands from the repository root. Only extraction needs pypdf.
The first command downloads any missing originals into `.runtime/world`
and verifies their SHA-256 hashes before reading them.

```sh
python3 scripts/worldhistory.py --fetch --write
python3 scripts/worldhistory.py --extract
python3 publish.py
python3 publish.py --check
```

For offline builds without PDFs, use `python3 scripts/worldhistory.py --write`
with the saved index, then publish. Use `./scripts/update.py` to refresh
the local site. Run `node tests/civics-browser.cjs --world-history` with
Playwright to exercise the published course.

## Audit

Run `python3 scripts/worldhistory.py` to list all 826 PDF pages followed
by the 72 question traces. Page numbers in the review, index and links
count PDF pages from one. The compiler matches the reader contents to
guide chapter headings. It checks selected passages for an anchor and
pairs each original question with the opening of its answer in the guide.

The [review](../assets/sources/worldhistory/review.json) contains the
editorial selections, condensed readings, prompts and scoring criteria.
The [index](../assets/sources/worldhistory/index.json) records chapter
ranges and source matches. Extraction reads only the reader front matter
needed for identification and indexing and the selected evidence pages.
Unselected pages are classified by range. For example, volume one PDF
page 106 covers the Indus Valley and exceeds the parser's stream limit.
The India worksheet draws on PDF pages 117–121. The audit checks citations
and coverage. Accuracy of summaries and translations requires human review.
