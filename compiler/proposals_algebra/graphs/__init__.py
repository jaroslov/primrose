"""Deterministic proposals for the Bluebonnet Algebra I graph rooms.

This package emits reviewable JSON data only; it does not touch the live
worksheets or the site builder.
"""

from __future__ import annotations

import random
from fractions import Fraction


SOURCE = {
    "book": "21754941",
    "pages": {"sorting": [78, 79], "families": [100, 101]},
    "worksheet_sources": {
        "sorting": "assets/worksheets/functions/sorting.xml",
        "families": "assets/worksheets/functions/families.xml",
    },
    "coverage": "assets/sources/functions.xml",
}


def _item(prompt: str, answer: str, criteria: list[str], **extra) -> dict:
    return {"prompt": prompt, "answer": answer, "criteria": criteria, **extra}


def _ratio(n: int, d: int) -> str:
    return str(Fraction(n, d))


def _graph_set(rng: random.Random) -> list[dict]:
    """Return five exact graph models and their mathematically checked features."""
    # Keep the ray in quadrant I so every variant has a clean exactly-one-
    # quadrant example; the ellipse/parabola/cubic supply mixed-sign cases.
    shift = rng.choice([1, 2])
    up = rng.choice([1, 2, 3])
    down = rng.choice([1, 2, 3])
    # Each model defines a full real curve or relation. Quadrants exclude axes.
    graphs = [
        {"id": "A", "kind": "rightward_sqrt_ray", "equation": f"y={up}*sqrt(x-{shift})+{down}",
         "parameters": {"x_start": shift, "scale": up, "y_start": down},
         "domain": f"x >= {shift}", "symmetry_axes": [],
         "quadrants": ["I"]},
        {"id": "B", "kind": "vertical_parabola", "equation": f"y=-(x-{shift})^2+{up}",
         "parameters": {"vertex_x": shift, "vertex_y": up, "opens": "down"},
         "domain": "all real x", "symmetry_axes": [f"x={shift}"],
         "quadrants": (["I", "II", "III", "IV"] if up > shift * shift
                       else ["I", "III", "IV"])},
        {"id": "C", "kind": "ellipse", "equation": f"((x-{shift})/2)^2+((y-{up})/3)^2=1",
         "parameters": {"center_x": shift, "center_y": up, "radius_x": 2, "radius_y": 3},
         "domain": f"{shift-2} <= x <= {shift+2}", "symmetry_axes": [f"x={shift}", f"y={up}"],
         "quadrants": (["I", "II", "III", "IV"] if shift == 1 and up < 3
                       else ["I", "II"] if shift == 1
                       else ["I", "IV"] if up < 3 else ["I"])},
        {"id": "D", "kind": "right_open_v", "equation": f"x-{shift}=abs(y-{down})",
         "parameters": {"vertex_x": shift, "vertex_y": down, "opens": "right"},
         "domain": f"x >= {shift}", "symmetry_axes": [f"y={down}"],
         "quadrants": ["IV", "I"]},
        {"id": "E", "kind": "cubic", "equation": "y=x^3-x",
         "parameters": {"equation_coefficients": [1, 0, -1, 0]},
         "domain": "all real x", "symmetry_axes": [],
         "quadrants": ["I", "II", "III", "IV"]},
    ]
    # Shuffle labels as well as parameter values so students cannot memorize
    # the source's answer positions from one seed to the next.
    labels = ["A", "B", "C", "D", "E"]
    rng.shuffle(labels)
    for graph, label in zip(graphs, labels):
        graph["id"] = label
    # The generated prompts ask for the vertical/horizontal symmetry by type,
    # so axes are associated with the graph's exact reflection lines.
    return graphs


def _sorting(seed: int) -> dict:
    rng = random.Random(seed)
    graphs = _graph_set(rng)
    by_id = {g["id"]: g for g in graphs}
    vertical = [g["id"] for g in graphs if any(a.startswith("x=") for a in g["symmetry_axes"])]
    horizontal = [g["id"] for g in graphs if any(a.startswith("y=") for a in g["symmetry_axes"])]
    one = [g["id"] for g in graphs if len(g["quadrants"]) == 1]
    all_four = [g["id"] for g in graphs if len(g["quadrants"]) == 4]
    items = [
        _item("For which graphs is there a vertical line of symmetry? List every graph and its line.",
              ", ".join(f"{i}: {next(a for a in by_id[i]['symmetry_axes'] if a.startswith('x='))}" for i in vertical),
              ["A reflection across x=c leaves the full relation unchanged.", "List all qualifying graph IDs and their x=c lines."],
              graph_ids=vertical),
        _item("For which graphs is there a horizontal line of symmetry? List every graph and its line.",
              ", ".join(f"{i}: {next(a for a in by_id[i]['symmetry_axes'] if a.startswith('y='))}" for i in horizontal),
              ["A reflection across y=c leaves the full relation unchanged.", "List all qualifying graph IDs and their y=c lines."],
              graph_ids=horizontal),
        _item("Which graphs pass through exactly one quadrant? Ignore points on either axis.",
              ", ".join(one) if one else "none",
              ["Count only points with x and y both nonzero.", "Count distinct quadrants, not intercepts."], graph_ids=one),
        _item("Which graphs pass through all four quadrants? Ignore points on either axis.",
              ", ".join(all_four),
              ["For each listed graph, verify points with both signs of x and both signs of y.", "Exclude axis points."], graph_ids=all_four),
    ]
    return {"room": "sorting", "seed": seed, "source": SOURCE, "items": items, "graphs": graphs}


def _families(seed: int) -> dict:
    rng = random.Random(seed ^ 0xA17E)
    # Equivalent fresh contexts preserve the source task's family/rate/turning
    # point distinction while keeping arithmetic and domain claims explicit.
    a = rng.choice([0.08, 0.1, 0.12])
    b = rng.choice([10.5, 11.5, 12.5])
    cost = rng.choice([120, 150, 180])
    principal = rng.choice([400, 500, 600])
    rate = rng.choice([0.02, 0.03, 0.04])
    linear_start = rng.choice([18000, 20000, 22000])
    depreciation = rng.choice([1500, 2000, 2500])
    # x>=0 for all contexts. Thus quadratic has a maximum only when its vertex
    # is in the domain; these choices ensure it is, and its minimum is absent.
    vertex = Fraction(str(b)) / (2 * Fraction(str(a)))
    quad_y = Fraction(str(b)) * vertex / 2 - cost
    models = [
        {"id": "profit", "equation": f"P(x)={b}x-{a}x^2-{cost}", "family": "quadratic",
         "domain": "x >= 0", "direction": "increasing then decreasing", "shape": "smooth curve",
         "extremum": f"absolute maximum {quad_y} at x={vertex}; no absolute minimum"},
        {"id": "account", "equation": f"A(x)={principal}(1+{rate})^x", "family": "exponential",
         "domain": "x >= 0", "direction": "increasing", "shape": "smooth curve",
         "extremum": f"absolute minimum {principal} at x=0; no absolute maximum"},
        {"id": "printer", "equation": f"S(x)={linear_start}-{depreciation}x", "family": "linear",
         "domain": f"0 <= x <= {_ratio(linear_start, depreciation)} (nonnegative salvage value)", "direction": "decreasing",
         "shape": "straight line", "extremum": f"absolute maximum {linear_start} at x=0 and absolute minimum 0 at x={_ratio(linear_start, depreciation)}"},
    ]
    items = []
    rng.shuffle(models)
    for model in models:
        items.append(_item(
            f"For {model['equation']} with {model['domain']}, identify its function family, whether it increases, decreases, or changes direction, whether its graph is a straight line or smooth curve, and any absolute extrema.",
            f"{model['family']}; {model['direction']}; {model['shape']}; {model['extremum']}.",
            ["Name the family from the equation's structure.", "Describe direction over the stated domain.",
             "Distinguish a straight line from a smooth curve.", "State absolute extrema only on the stated domain."],
            model=model))
    items.append(_item(
        "Write one equation for a decreasing linear function and one for an increasing exponential function. Give a short reason each has the requested direction.",
        "Example: L(x)=7-2x is decreasing because its slope is negative; E(x)=3(1.2)^x is increasing because its base exceeds 1 and its initial factor is positive.",
        ["Linear example has nonzero negative slope.", "Exponential example has positive coefficient and base greater than 1.", "Explanation correctly links form to direction."],
        models=[{"kind": "linear", "slope_sign": "negative"}, {"kind": "exponential", "base_constraint": ">1"}]))
    return {"room": "families", "seed": seed, "source": SOURCE, "items": items}


def generate(room: str, seed: int) -> dict:
    """Generate one JSON-serializable worksheet proposal for a stable seed."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    if room == "sorting":
        return _sorting(seed)
    if room == "families":
        return _families(seed)
    raise ValueError("room must be 'sorting' or 'families'")


__all__ = ["generate"]
