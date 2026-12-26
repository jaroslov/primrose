"""Standalone determinism and mathematical invariants check for this proposal."""

import json
import re
from fractions import Fraction
import math

from compiler.proposals_algebra.graphs import generate


def main():
    for seed in range(1000):
        sorting = generate("sorting", seed)
        families = generate("families", seed)
        assert sorting == generate("sorting", seed)
        assert families == generate("families", seed)
        json.dumps(sorting, allow_nan=False)
        json.dumps(families, allow_nan=False)
        graphs = {g["id"]: g for g in sorting["graphs"]}
        assert sorted(g["id"] for g in sorting["graphs"]) == list("ABCDE")
        # Check claimed quadrant sets against dense independent samples of each
        # exact graph model, including points near zero and axis crossings.
        for graph in sorting["graphs"]:
            kind = graph["kind"]
            parameters = graph["parameters"]
            samples = []
            if kind == "rightward_sqrt_ray":
                shift = parameters["x_start"]
                coefficient = parameters["scale"]
                offset = parameters["y_start"]
                samples = [(x, coefficient * math.sqrt(x-shift) + offset)
                           for x in [shift + i * 0.01 for i in range(10001)]]
            elif kind == "vertical_parabola":
                shift = parameters["vertex_x"]
                peak = parameters["vertex_y"]
                samples = [(x, -(x-shift)**2 + peak) for x in [-50+i*0.01 for i in range(10001)]]
            elif kind == "ellipse":
                shift = parameters["center_x"]
                up = parameters["center_y"]
                samples = [(shift+parameters["radius_x"]*math.cos(t), up+parameters["radius_y"]*math.sin(t))
                           for t in [i*2*math.pi/20000 for i in range(20000)]]
            elif kind == "right_open_v":
                shift = parameters["vertex_x"]
                down = parameters["vertex_y"]
                samples = [(shift+abs(y-down), y) for y in [-50+i*0.01 for i in range(10001)]]
            else:
                samples = [(x, x**3-x) for x in [-50+i*0.01 for i in range(10001)]]
            observed = set()
            for x, y in samples:
                if x > 1e-9 and y > 1e-9: observed.add("I")
                if x < -1e-9 and y > 1e-9: observed.add("II")
                if x < -1e-9 and y < -1e-9: observed.add("III")
                if x > 1e-9 and y < -1e-9: observed.add("IV")
            assert observed == set(graph["quadrants"]), (seed, graph, observed)
        by_kind = {g["kind"]: g for g in sorting["graphs"]}
        assert any(a.startswith("x=") for a in by_kind["vertical_parabola"]["symmetry_axes"])
        assert any(a.startswith("x=") for a in by_kind["ellipse"]["symmetry_axes"])
        assert any(a.startswith("y=") for a in by_kind["ellipse"]["symmetry_axes"])
        assert any(a.startswith("y=") for a in by_kind["right_open_v"]["symmetry_axes"])
        assert len(sorting["items"]) == 4
        assert len(families["items"]) == 4
        models = {i["model"]["id"]: i["model"] for i in families["items"][:3]}
        assert {k:m["family"] for k,m in models.items()} == {
            "profit": "quadratic", "account": "exponential", "printer": "linear"}
        profit = models["profit"]
        match = re.fullmatch(r"P\(x\)=([0-9.]+)x-([0-9.]+)x\^2-(\d+)", profit["equation"])
        b, a, cost = map(Fraction, match.groups())
        answer = re.fullmatch(r"absolute maximum (\S+) at x=(\S+); no absolute minimum", profit["extremum"])
        peak, x = map(Fraction, answer.groups())
        assert 2*a*x == b and peak == b*x - a*x*x - cost
        printer = models["printer"]
        start, decline = map(int, re.findall(r"\d+", printer["equation"]))
        assert Fraction(printer["domain"].split()[4])*decline == start
    try:
        generate("other", 0)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown room must fail")
    print("1000 seeds: deterministic JSON and graph/family invariants pass")


if __name__ == "__main__":
    main()
