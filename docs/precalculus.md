# Precalculus between Algebra 2 and Thompson

Open the [room map](http://ha-mbp.local/primrose/map.html) and select **Precalculus**.
Each path has its own entry point and progress. There is no need to retake the
Geometry right-triangle course. The second trig room gives a short review.

| Start | Suggested sequence | Application |
| --- | --- | --- |
| [Trigonometry](http://ha-mbp.local/primrose/map.html#learner/planetrig/radians) | Radians, right triangles, the unit circle, sinusoids, addition and double angles, identities, equations, oblique triangles, heights, small angles and inverse functions | Read a periodic graph, recover an angle and reason about sin(x)/x near zero. |
| [Coordinate geometry](http://ha-mbp.local/primrose/map.html#learner/coordinates/distance) | Distances, loci, secants, polar coordinates, ellipses and hyperbolas | Connect slope to rate of change. Move between an equation and a parametrization. |
| [Algebra for calculus](http://ha-mbp.local/primrose/map.html#learner/algebratools/functions) | Inverse functions, binomial coefficients, logarithms, geometric series, removable discontinuities and difference quotients | Explain why cancelling h requires h ≠ 0 and why a limiting slope can still exist. |

Start the unit circle before polar coordinates and ellipse parametrization.
Try secant lines before the final difference quotient. These are recommendations
across paths. Within a path each worksheet names its predecessor in its gate.
The final quotient leads naturally into [Thompson](http://ha-mbp.local/primrose/thompson.html).

## Source scope

The [reading index](http://ha-mbp.local/primrose/readings.html#planetrig)
pairs each local explanation and example with its practice room. The page link
points to a related topic or the start of a section in the historical edition.
The lesson numbers, notation, figures, modern extensions and parameterized
questions are Primrose adaptations. Page numbers can repeat when a topic
supports several activities. The links require access to Google Books. Local
lessons and worksheets run without it.

- [Loney, Plane Trigonometry (1893)](https://books.google.com/books/about/Plane_Trigonometry.html?id=tZsBAAAAYAAJ) supplies the progression from angular measure to inverse functions. The sinusoid lesson develops the periodicity of repeated angles.
- [Loney, The Elements of Coordinate Geometry (1896)](https://books.google.com/books?id=yMW9vRHYcIcC) supplies the geometric sequence from distances to conics. The secant exercise applies the straight-line material to a parabola.
- [Hall & Knight, Higher Algebra (1894)](https://books.google.com/books?id=oB4PAAAAIAAJ) supplies selected quadratic, binomial, logarithm, convergence and limit topics. The inverse-function and difference-quotient exercises relate these to modern calculus.

The coverage denominator is 24 selected topics. The source files in
[assets/sources/precalculus](../assets/sources/precalculus) are curated outlines,
not full transcriptions. Each line gives the page, skill key, room title, worked
example and teaching note, separated by vertical bars. Keep the printed pages
in order. Add the corresponding generator in [compiler/precalculus.py](../compiler/precalculus.py).
Use a fresh course ID for any new book. The identifier `trigonometry` already belongs
to Geometry.

## Regenerate and check

```sh
python3 scripts/classics.py --write
python3 scripts/classics.py --check
python3 -m unittest discover -s tests -p test_precalculus.py
./scripts/update.py
python3 publish.py --check
```

The compiler emits 12 three-question variants per room. Each question has two
grading criteria. Publication checks the source and return link for every lesson.
The numerical tests independently check circle coordinates, equation solutions,
principal angles and double angles.
