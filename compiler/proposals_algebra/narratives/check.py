"""Independent smoke/property checks: python -m compiler.proposals_algebra.narratives.check"""

import json

from .features import generate as generate_features
from .quantities import generate as generate_quantities


def check():
    q_values = set()
    f_values = set()
    graph_mappings = set()
    for generate, room, count in ((generate_quantities, "quantities", 4),
                                  (generate_features, "features", 9)):
        for seed in range(-500, 500):
            proposal = generate(room, seed)
            encoded = json.dumps(proposal, sort_keys=True)
            assert json.loads(encoded) == proposal
            assert generate(room, seed) == proposal
            assert proposal["room"] == room and proposal["seed"] == seed
            assert len(proposal["items"]) == count
            assert all(item["prompt"] and item["answer"] is not None and item["criteria"]
                       for item in proposal["items"])
            if room == "quantities":
                # Independently verify the scenario/unit key and the assignment graph mapping.
                q = proposal["items"][1]["answer"]
                expected = {
                    "species": ("time, in years", "turtle population, in turtles"),
                    "arcade": ("games played, in games", "money remaining, in dollars"),
                    "commission": ("sales, in dollars", "monthly pay, in dollars"),
                    "tea": ("time, in minutes", "tea temperature, in degrees Fahrenheit"),
                }
                assert (q["independent"], q["dependent"]) == expected[q["scenario"]]
                p = q["parameters"]
                assert p
                prompt = proposal["items"][1]["prompt"]
                if q["scenario"] == "species":
                    assert f"{p['initial_turtles']} turtles" in prompt and f"{p['yearly_factor']} each year" in prompt
                    assert p["initial_turtles"] in (240, 360, 450, 600, 810) and p["yearly_factor"] in (2, 3, 4)
                elif q["scenario"] == "arcade":
                    assert f"${p['starting_dollars']}" in prompt and f"${p['cost_per_game']:.2f}" in prompt
                    assert p["starting_dollars"] in (24, 32, 40, 48, 60) and p["cost_per_game"] in (0.25, 0.5, 1.0)
                elif q["scenario"] == "commission":
                    assert f"${p['monthly_salary']}" in prompt and f"{p['commission_percent']}%" in prompt
                    assert p["monthly_salary"] in (1800, 2400, 3000, 3600, 4200) and p["commission_percent"] in (5, 8, 10, 12, 15)
                else:
                    assert f"{p['starting_temperature_f']}°F" in prompt and f"{p['room_temperature_f']}°F" in prompt
                    assert p["starting_temperature_f"] > p["room_temperature_f"]
                q_values.add((q["scenario"], tuple(sorted(p.items()))))
                graph_answer = proposal["items"][2]["answer"]
                graph_specs = proposal["items"][2]["graphs"]
                expected_by_shape = {
                    "increasing_line": "commission", "decreasing_line": "arcade",
                    "increasing_curve": "species", "decreasing_curve": "tea",
                }
                mapping = tuple((letter, expected_by_shape[
                    "increasing_line" if spec["shape"] == "line" and spec["direction"] == "increasing" else
                    "decreasing_line" if spec["shape"] == "line" and spec["direction"] == "decreasing" else
                    "increasing_curve" if spec["direction"] == "increasing" else "decreasing_curve"])
                    for letter, spec in sorted(graph_specs.items()))
                assert all(graph_answer[letter] == scenario for letter, scenario in mapping)
                graph_mappings.add(mapping)
                assert set(graph_answer["axes"]) == set(expected)
            else:
                # Independently derive family/domain/behavior from each instantiated context.
                expected = {
                    "tennis_cost": ("quadratic", "discrete", "decreases, reaches an absolute minimum, then increases"),
                    "bike_distance": ("linear", "continuous", "increasing at a constant rate"),
                    "ad_revenue": ("exponential", "discrete", "increases by repeated multiplication; the rate of increase grows"),
                    "glow_sticks": ("linear", "discrete", "decreases at a constant rate"),
                }
                for item in proposal["items"][5:]:
                    assert (item["answer"]["family"], item["answer"]["domain"], item["answer"]["behavior"]) == expected[item["scenario"]]
                    p = item["parameters"]
                    f_values.add((item["scenario"], tuple(sorted(p.items()))))
                    if item["scenario"] == "bike_distance":
                        assert p["rate_miles_per_minute"] == p["miles"] / p["minutes"] > 0
                        assert "parked car" in item["prompt"] and "straight away" in item["prompt"]
                        assert f"{p['miles']} miles" in item["prompt"] and f"{p['minutes']} minutes" in item["prompt"]
                    elif item["scenario"] == "ad_revenue":
                        assert p["revenue_after_period_dollars"] == p["starting_revenue_dollars"] * p["doubling_factor"] ** p["years"]
                        assert f"${p['starting_revenue_dollars']}" in item["prompt"] and f"{p['years']} years" in item["prompt"]
                        assert p["starting_revenue_dollars"] in (200, 400, 600, 800, 1000) and p["years"] in range(4, 9)
                    elif item["scenario"] == "tennis_cost":
                        assert f"{p['balls_near_minimum_cost']} balls" in item["prompt"]
                        assert p["balls_near_minimum_cost"] in (80, 100, 120, 160, 200)
                    else:
                        assert f"{p['starting_glow_sticks']} glow sticks" in item["prompt"]
                        assert f"{p['sticks_per_child']} to each child" in item["prompt"]
                        assert p["starting_glow_sticks"] in (120, 150, 180, 200, 240, 300) and p["sticks_per_child"] in (2, 3, 4, 5)
        try:
            generate("wrong-room", 0)
        except ValueError:
            pass
        else:
            raise AssertionError("room mismatch must fail")
        try:
            generate(room, 1.5)
        except TypeError:
            pass
        else:
            raise AssertionError("noninteger seed must fail")
    # Ensure randomization changes presentation while preserving the required key.
    assert generate_quantities("quantities", 0) != generate_quantities("quantities", 1)
    assert generate_features("features", 0) != generate_features("features", 1)
    assert len(q_values) > 50 and len(f_values) > 50
    assert len(graph_mappings) > 10
    print("narrative proposals: 2,000 seed cases passed")


if __name__ == "__main__":
    check()
