"""Deterministic native proposal for Bluebonnet Algebra I, Lesson 1."""

from random import Random


SOURCE = {
    "book": "21754941",
    "lesson": "Module 1, Topic 1, Lesson 1",
    "pages": [48, 49, 50, 51, 52, 53, 54, 55, 56, 60, 61],
    "assignment_pages": [60, 61],
    "assignment_exercises": ["Write", "Practice 1", "Practice 2"],
    "coverage_id": "quantities-student / quantities-full",
}

def _scenario_variants(rng):
    """Instantiate source-equivalent contexts with values that preserve shape."""
    species_start = rng.choice([240, 360, 450, 600, 810])
    species_factor = rng.choice([2, 3, 4])
    arcade_start = rng.choice([24, 32, 40, 48, 60])
    arcade_cost = rng.choice([0.25, 0.5, 1.0])
    salary = rng.choice([1800, 2400, 3000, 3600, 4200])
    commission = rng.choice([5, 8, 10, 12, 15])
    tea_start = rng.choice([160, 170, 180, 190, 200])
    room_temp = rng.choice([68, 70, 72, 74, 76])
    return [
        {"id": "species", "name": "Endangered turtles",
         "story": f"A conservation group starts with {species_start} turtles. The population multiplies by {species_factor} each year.",
         "independent": "time, in years", "dependent": "turtle population, in turtles", "graph": "increasing_curve",
         "parameters": {"initial_turtles": species_start, "yearly_factor": species_factor}},
        {"id": "arcade", "name": "Arcade games",
         "story": f"A player starts with ${arcade_start} and each game costs ${arcade_cost:.2f}.",
         "independent": "games played, in games", "dependent": "money remaining, in dollars", "graph": "decreasing_line",
         "parameters": {"starting_dollars": arcade_start, "cost_per_game": arcade_cost}},
        {"id": "commission", "name": "Sales commission",
         "story": f"A salesperson earns a ${salary} monthly salary plus {commission}% of sales.",
         "independent": "sales, in dollars", "dependent": "monthly pay, in dollars", "graph": "increasing_line",
         "parameters": {"monthly_salary": salary, "commission_percent": commission}},
        {"id": "tea", "name": "Cooling tea",
         "story": f"Tea starts near {tea_start}°F, cools quickly, then more slowly toward a room temperature of {room_temp}°F.",
         "independent": "time, in minutes", "dependent": "tea temperature, in degrees Fahrenheit", "graph": "decreasing_curve",
         "parameters": {"starting_temperature_f": tea_start, "room_temperature_f": room_temp}},
    ]

GRAPHS = {
    "increasing_line": {"shape": "line", "direction": "increasing", "curvature": "none"},
    "decreasing_line": {"shape": "line", "direction": "decreasing", "curvature": "none"},
    "increasing_curve": {"shape": "smooth curve", "direction": "increasing", "curvature": "concave up"},
    "decreasing_curve": {"shape": "smooth curve", "direction": "decreasing", "curvature": "concave up", "levels_off": True},
}


def _item(prompt, answer, criteria, **extra):
    return {"prompt": prompt, "answer": answer, "criteria": criteria, **extra}


def generate(room="quantities", seed=0):
    """Return a JSON-serializable practice proposal for the quantities room."""
    if room != "quantities":
        raise ValueError("quantities proposal requires room='quantities'")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    rng = Random(seed)
    scenarios = _scenario_variants(rng)
    example = rng.choice(scenarios)
    context_example = rng.choice([s for s in scenarios if s["id"] != example["id"]])
    order = list(scenarios)
    rng.shuffle(order)
    pair = rng.sample(list(GRAPHS), 2)
    graph_kinds = list(GRAPHS)
    rng.shuffle(graph_kinds)
    graph_labels = dict(zip("ABCD", graph_kinds))
    graph_to_scenario = {s["graph"]: s["id"] for s in scenarios}
    graph_descriptions = {
        "increasing_line": "increasing straight line",
        "decreasing_line": "decreasing straight line",
        "increasing_curve": "increasing smooth curve that gets steeper",
        "decreasing_curve": "decreasing smooth curve that levels off",
    }
    items = [
        _item(
            f"Explain the difference between an independent quantity and a dependent quantity. Use this example: {example['story']}",
            f"Independent: {example['independent']}. Dependent: {example['dependent']}. The dependent quantity is determined by the independent quantity.",
            ["Defines independent as the input or quantity chosen/measured first", "Defines dependent as determined by the independent quantity", "Names the example quantities with appropriate units"],
        ),
        _item(
            f"For this situation, identify the independent and dependent quantities and give units: {context_example['story']}",
            {"scenario": context_example["id"], "independent": context_example["independent"], "dependent": context_example["dependent"], "parameters": context_example["parameters"]},
            ["Correctly identifies input and resulting quantity", "Includes suitable units for both quantities"],
        ),
        _item(
            "Match each graph to the scenario it models. Then label the x-axis and y-axis with quantity and units.\n" +
            "; ".join(f"{letter}: {graph_descriptions[kind]}" for letter, kind in graph_labels.items()) + ".\n" +
            "Scenarios: " + " ".join(f"{s['id']}—{s['story']}" for s in order),
            {**{letter: graph_to_scenario[kind] for letter, kind in graph_labels.items()},
             "axes": {s["id"]: {"x": s["independent"], "y": s["dependent"]} for s in scenarios}},
            ["Matches each scenario to the graph behavior it describes", "Places the independent quantity on x and dependent quantity on y", "Includes units on both axes"],
            graphs={letter: GRAPHS[kind] for letter, kind in graph_labels.items()},
        ),
        _item(
            "Compare the two graphs. State one similarity and one difference in how they change as x increases.",
            {"graphs": pair, "similarity": "Both increase as x increases." if all(GRAPHS[g]["direction"] == "increasing" for g in pair) else "Both decrease as x increases." if all(GRAPHS[g]["direction"] == "decreasing" for g in pair) else "Both show a relationship between x and y.",
             "difference": "One is a straight line with a constant rate of change; the other is a curved graph whose rate of change varies." if GRAPHS[pair[0]]["shape"] != GRAPHS[pair[1]]["shape"] else "Their rates of change or curvature differ."},
            ["Describes a true similarity", "Identifies a meaningful difference in shape, direction, or rate of change"],
            graphs={g: GRAPHS[g] for g in pair},
        ),
    ]
    return {
        "room": room,
        "seed": seed,
        "source": SOURCE,
        "competency": "Identify independent and dependent quantities, attach units, and connect scenario behavior to a graph.",
        "parameter_constraints": {
            "seed": "integer (including negative); deterministic for each value",
            "scenario_domain": "Use nonnegative time, counts, sales, and money. Values sampled per seed: turtle start 240/360/450/600/810 and growth factor 2/3/4; arcade balance $24/$32/$40/$48/$60 and cost $0.25/$0.50/$1; salary $1800/$2400/$3000/$3600/$4200 and commission 5/8/10/12/15%; tea start 160/170/180/190/200°F and room temperature 68/70/72/74/76°F. The story determines whether values are discrete or continuous.",
            "graph_families": "Four page-61 behaviors: increasing line, decreasing line, increasing curve, decreasing leveling curve.",
        },
        "items": items,
    }
