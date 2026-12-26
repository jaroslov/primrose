# Graph proposal review

The proposal is grounded in the existing worksheet and coverage records:

- `assets/worksheets/functions/sorting.xml` and `assets/sources/functions.xml`;
  Bluebonnet Algebra I student book `21754941`, pages 78–79 (PDF page 78
  confirms the five graph feature-sorting task and its vertical/horizontal
  symmetry and quadrant prompts).
- `assets/worksheets/functions/families.xml` and the same coverage record;
  student book pages 100–101 (PDF pages 100–101 confirm the vocabulary and
  profit, compound-interest, salvage-value, and sketch-a-family tasks).

The sorting room is the first priority. It provides exact equations, domain,
reflection axes, and quadrant labels so a future renderer can draw the curves
without relying on a raster sketch. Quadrants count only points with both
coordinates nonzero. The right-facing V is a relation rather than a function,
as in the source's feature classification task.

Known pilot limits: graph specs are not yet wired to a Primrose renderer, and
the returned `criteria` are review guidance rather than an executable rubric.
The family room uses newly parameterized contexts and reports extrema on
explicit real-world domains; it does not include graph sampling or a symbolic
algebra engine. The original source's open-ended request to describe why
graphical representations are useful remains outside this two-room proposal.

Run the independent deterministic and invariant check from the repository
root with `python -m compiler.proposals_algebra.graphs.check`.
