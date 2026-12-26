# Narrative proposal review

## Order

1. `quantities` — Lesson 1; entry room for the functions competency.
2. `features` — Lesson 4; follows the existing functions family work.

## Coverage decisions

- Quantities retains the distinction between independent and dependent quantities, asks for units, and connects each of the four Lesson 1 assignment stories to the four graph behaviors pictured on student book pages 60–61. Seeded amount/rate variants preserve those behaviors. Graph labels are shuffled by seed, and the answer key follows each graph specification. The assignment’s graph comparison on page 61 is represented as an open-response comparison with explicit graph specifications.
- Features retains both parts of the Lesson 4 assignment: family identification from characteristics over an explicitly stated all-real domain, and the scenario classification that combines family, contextual domain, and behavior. The four scenario prompts use the original tennis production, cycling, ad revenue, and glow-stick contexts on pages 112–113, with seeded target amounts, rates, durations, and starting values.
- The source’s prepare/review work, coordinate-plane point naming, learner-generated sketches, and partner activities are omitted from this practical proposal. They do not directly exercise the two room competencies selected here.

## Capabilities and limitations

- Graphs are JSON shape/behavior specifications, not rendered graph assets. A consumer needs graph rendering and an accessible alternative description to make visual matching equivalent to the printed assignment.
- Open-ended comparison and explanation answers include criteria but are not suitable for exact string grading. A native consumer needs rubric/manual or semantic assessment support.
- The original source includes continuous drawn curves for some contexts with discrete allowable inputs. The features items deliberately classify the contextual domain separately from the drawn shape.
- The old worksheet’s unscaled page-61 graphs do not supply meaningful numeric axis scales. This proposal asks for appropriate quantity labels and units but does not invent numeric scales.
- Source provenance and room metadata are attached to each proposal result; this does not itself create a curriculum XML record or publish content.

## Checks

Run `python -m compiler.proposals_algebra.narratives.check` from the repository root. It checks JSON serialization, stable repeatability, required item structure, invalid inputs, independent unit/family/domain/behavior and numeric recomputations, prompt sufficiency for sampled values, numeric variation, graph-label permutations, and both generators across 1,000 integer seeds each.
