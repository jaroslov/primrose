"""Deterministic native proposal for Bluebonnet Algebra I, Lesson 4."""

from random import Random


SOURCE = {
    "book": "21754941",
    "lesson": "Module 1, Topic 1, Lesson 4",
    "pages": [102, 103, 104, 105, 106, 112, 113],
    "assignment_pages": [112, 113],
    "assignment_exercises": ["Write 1–5", "Practice 1–4"],
    "coverage_id": "features-student / features-full",
}

def _scenario_variants(rng):
    """Vary context values while preserving the lesson's function behavior."""
    target = rng.choice([80, 100, 120, 160, 200])
    miles = rng.choice([8, 10, 12, 14, 18])
    minutes = rng.choice([20, 30, 40, 50, 60])
    revenue = rng.choice([200, 400, 600, 800, 1000])
    years = rng.choice([4, 5, 6, 7, 8])
    glow = rng.choice([120, 150, 180, 200, 240, 300])
    per_child = rng.choice([2, 3, 4, 5])
    return [
        {"id": "tennis_cost", "story": f"Daily tennis-ball production costs are high well below {target} balls and high again well above {target} balls, with lower costs near {target} balls.",
         "family": "quadratic", "domain": "discrete", "behavior": "decreases, reaches an absolute minimum, then increases",
         "graph": {"shape": "U-shaped curve", "turning_point": "absolute minimum", "direction": ["decreasing", "increasing"]},
         "parameters": {"balls_near_minimum_cost": target}},
        {"id": "bike_distance", "story": f"A cyclist starts at the parked car and rides straight away from it, traveling {miles} miles in {minutes} minutes at a constant rate; the graph gives distance from the car after x minutes.",
         "family": "linear", "domain": "continuous", "behavior": "increasing at a constant rate",
         "graph": {"shape": "straight line", "direction": "increasing", "rate": "constant"},
         "parameters": {"miles": miles, "minutes": minutes, "rate_miles_per_minute": miles / minutes}},
        {"id": "ad_revenue", "story": f"A television company starts with ${revenue} in yearly ad revenue, and its revenue doubles each year for {years} years.",
         "family": "exponential", "domain": "discrete", "behavior": "increases by repeated multiplication; the rate of increase grows",
         "graph": {"shape": "smooth curve", "direction": "increasing", "rate": "increasing"},
         "parameters": {"starting_revenue_dollars": revenue, "doubling_factor": 2, "years": years,
                        "revenue_after_period_dollars": revenue * 2 ** years}},
        {"id": "glow_sticks", "story": f"A park starts with {glow} glow sticks and gives {per_child} to each child who arrives.",
         "family": "linear", "domain": "discrete", "behavior": "decreases at a constant rate",
         "graph": {"shape": "straight line", "direction": "decreasing", "rate": "constant"},
         "parameters": {"starting_glow_sticks": glow, "sticks_per_child": per_child}},
    ]


def _item(prompt, answer, criteria, **extra):
    return {"prompt": prompt, "answer": answer, "criteria": criteria, **extra}


def generate(room="features", seed=0):
    """Return a JSON-serializable practice proposal for the features room."""
    if room != "features":
        raise ValueError("features proposal requires room='features'")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    rng = Random(seed)
    scenarios = _scenario_variants(rng)
    rng.shuffle(scenarios)
    # The first five items preserve the source's family-characteristic reasoning.
    properties = [
        ("has an absolute minimum", ["quadratic"], "An upward-opening quadratic has an absolute minimum on the real numbers."),
        ("is decreasing over its entire domain", ["linear", "exponential"], "A linear function with negative slope or an exponential function with positive coefficient and a base strictly between zero and one can decrease over all real inputs."),
        ("has an increasing interval and a decreasing interval and forms a U shape", ["quadratic"], "This is an upward-opening quadratic with an absolute minimum."),
        ("is a smooth nonlinear curve with no absolute maximum or minimum", ["exponential"], "An exponential graph is nonlinear and smooth, and has no absolute extremum on the real numbers."),
        ("contains a straight line and has no absolute maximum or minimum", ["linear"], "A nonconstant linear graph is straight and has no absolute extremum on the real numbers."),
    ]
    items = [
        _item(
            f"Assume a nonconstant function defined on all real numbers. Which function family or families can have a graph that {description}? Choose from linear, exponential, and quadratic, and justify each choice.",
            answer,
            ["Selects every family consistent with the characteristic", "Uses graph behavior to justify the selection"],
            explanation=why,
        )
        for description, answer, why in properties
    ]
    for scenario in scenarios:
        items.append(_item(
            f"For this scenario, choose the best model from linear, quadratic, and exponential. Describe whether the contextual domain is discrete or continuous, and the graph’s behavior.\n{scenario['story']}",
            {"family": scenario["family"], "domain": scenario["domain"], "behavior": scenario["behavior"]},
            ["Names a family supported by the described graph", "Distinguishes possible input values in the context from a drawn continuous curve", "Describes the graph’s direction and any turning point or rate behavior"],
            graph=scenario["graph"],
            scenario=scenario["id"],
            parameters=scenario["parameters"],
        ))
    return {
        "room": room,
        "seed": seed,
        "source": SOURCE,
        "competency": "Recognize linear, exponential, and quadratic graph characteristics and distinguish model shape from contextual domain.",
        "parameter_constraints": {
            "seed": "integer (including negative); deterministic for each value",
            "families": "linear, exponential, quadratic only",
            "domain": "Classify allowable contextual inputs (counts/years may be discrete) separately from the continuous curve used to draw a model.",
            "variation": "Scenario values and presentation order change by seed while preserving source behavior. Tennis target near-minimum production: 80/100/120/160/200 balls; bike distance: 8/10/12/14/18 miles in 20/30/40/50/60 minutes; ad revenue: $200/$400/$600/$800/$1000 doubling for 4–8 years; glow-stick stock: 120/150/180/200/240/300, 2–5 per child.",
        },
        "items": items,
    }
