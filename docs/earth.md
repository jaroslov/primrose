# Grade 6 Earth science

[Weather, Climate, and Water Cycling](https://www.coreknowledge.org/free-resource/cksci-unit-3-weather-climate-and-water-cycling/)
and [Plate Tectonics and Rock Cycling](https://www.coreknowledge.org/free-resource/cksci-unit-4-plate-tectonics-and-rock-cycling/)
supply the two halves of this selection. Each has seven rooms. The course
samples all eleven Science Literacy reading collections. It does not cover
every lesson or stand in for the experimental parts of the units.

Each printable sheet contains the evidence needed for three written answers.
The first twelve rooms adapt readings and teacher discussion prompts.
Their scoring notes are Primrose interpretations of the evidence and sample
responses. The layers problem applies the reader's rules to a new example.
The final two rooms use the published uplift and erosion exercise and keys.
Review cards draw on four earlier topics. See [credits](../NOTICE.md#grade-6-earth-science).

## Source audit

The [review file](../assets/sources/cksci/earth.json) contains source
editions, selected page anchors, worksheet text and grading criteria.
The [index](../assets/sources/cksci/earth-index.json) records verified
references and numerical fields. The first digit of a source code is the unit.
SR denotes the reader, TG the teacher guide, SPG the procedure guide and SWP
the student work pages. All page numbers count from the PDF cover.

The audit accounts for 1,464 pages across eight volumes. Only the readers
and teacher guides supply the current selections. Unused pages are outside
the selection and may contain further usable exercises. Page links apply to
the whole sheet. They identify shared evidence and grading guidance.

The Unit 4 teacher guide on PDF page 378 correctly gives 10,700 mm of
net uplift over a thousand years, then incorrectly converts that to 1.07 m.
Primrose accepts 10.7 m. The numerical rates are assumptions from the
exercise. They are unsuitable as forecasts of actual mountain heights.

## Regenerate

With pypdf available, fetch missing originals and verify checksums, page
anchors, storm probabilities, uplift and erosion rates.

```sh
python3 scripts/earth.py --fetch --write
python3 scripts/earth.py --extract
```

Without the PDFs the checked-in index supports offline generation and
the page-by-page audit.

```sh
python3 scripts/earth.py --write
python3 scripts/earth.py
python3 publish.py
python3 publish.py --check
```

Run `./scripts/update.py` to publish locally. Run
`node tests/civics-browser.cjs --earth` with Playwright for the three
languages, phone and tablet layouts, PDF printing and grade progression.
