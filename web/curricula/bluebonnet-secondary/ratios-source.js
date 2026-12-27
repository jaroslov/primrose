// Published from assets/ by publish.py
const source = {
  "base": "https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G6_",
  "license": "https://creativecommons.org/licenses/by-nc/4.0/",
  "credit": "This work is based on original works of the Texas Education Agency and Carnegie Learning, Inc. This work is made available under a Creative Commons Attribution-Non-Commercial-4.0 International License. This does not in any way imply endorsement by those authors of this work.",
  "lessons": [
    {
      "title": "Introduction to Ratio and Ratio Reasoning",
      "student": 253,
      "teacher": 457
    },
    {
      "title": "Comparing Ratios and Rates to Solve Problems",
      "student": 271,
      "teacher": 483
    },
    {
      "title": "Determining Equivalent Ratios and Rates",
      "student": 283,
      "teacher": 507
    },
    {
      "title": "Using Tables to Represent Equivalent Ratios and Rates",
      "student": 305,
      "teacher": 537
    },
    {
      "title": "Graphs of Ratios and Rates",
      "student": 321,
      "teacher": 561
    },
    {
      "title": "Using and Comparing Ratio and Rate Representations",
      "student": 341,
      "teacher": 591
    }
  ],
  "student": 352,
  "teacher": 602,
  "family": 39
};
// Published from assets/ by publish.py
const ratioBook = {
  "guidance": {
    "completion": "You showed four ways to represent a ratio and explained your choice. See your graded work in Teacher.",
    "teacher": "Primer checks transfer after one method. The other models stay open until demonstrated. These gates are a pilot design.",
    "parent": "Keeping a ratio the same",
    "goal": "The goal is to change the size of a batch while keeping the same mix. We’re still looking for evidence of independent use.",
    "activity": "A drink uses 2 cups of juice for every 5 cups of water. If we use 6 cups of juice, how much water keeps the taste the same? Ask how they know.",
    "hint": "Both amounts triple. Look for 15 cups of water and an explanation of why adding four to each amount changes the taste.",
    "scope": "The full topic also covers rates. This pilot targets the four-model task in Lesson 6.",
    "transfer": "Your learner has solved unfamiliar problems involving equivalent ratios on a graded worksheet.",
    "foundation": "The learner can identify ratios and scale a batch."
  },
  "checkpoint": "transfer",
  "entry": "start",
  "pairs": [
    [
      2,
      3
    ],
    [
      3,
      5
    ],
    [
      4,
      3
    ],
    [
      3,
      2
    ],
    [
      2,
      5
    ],
    [
      5,
      4
    ],
    [
      4,
      5
    ],
    [
      5,
      3
    ]
  ],
  "rooms": {
    "start": {
      "title": "Keep the same mix",
      "example": "A ratio compares amounts in order. For every 2 red beads there are 3 blue. Two batches give 4 red and 6 blue. Adding 2 to each would give 4 and 5, a different mix.",
      "pass": [
        "scale",
        "table",
        "lines",
        "graph",
        "compare"
      ],
      "repair": [],
      "parent": "Mix two spoons of juice with three of water. How would you double the recipe without changing the taste?",
      "surface": "blank",
      "objective": "Compare ordered quantities and distinguish scaling from adding a constant.",
      "drawing": "",
      "teacher": "Choose a first model.",
      "preview": [],
      "illustration": "",
      "model": false,
      "factor": 1,
      "items": [
        [
          "One batch has {a} red to {b} blue. Write red : blue, then blue : red.",
          "Correct red-first ratio; correct reverse ratio."
        ],
        [
          "How many of each color in three batches? Show your multiplication.",
          "Both totals; evidence of multiplying both by three."
        ],
        [
          "Sam adds 2 beads of each color to one batch. Is it still the same mix? Explain.",
          "Correct decision; valid comparison of proportions."
        ]
      ],
      "drill": "numeracy/simplify_fraction"
    },
    "scale": {
      "title": "Scale both amounts",
      "example": "Multiply or divide both numbers by the same factor. For 4 red to 6 blue, halving gives 2 to 3. Doubling gives 8 to 12.",
      "pass": [
        "transfer",
        "table",
        "lines",
        "graph",
        "compare"
      ],
      "repair": [
        "start",
        "table",
        "lines",
        "graph"
      ],
      "parent": "Ask what happens to both amounts if you halve a recipe. What stays the same?",
      "surface": "blank",
      "objective": "Apply the same multiplicative factor to both quantities.",
      "drawing": "2 : 3   ← ÷2 —   4 : 6   — ×2 →   8 : 12",
      "teacher": "Check transfer after the first model, then cover the remaining models.",
      "preview": [
        "start"
      ],
      "illustration": "",
      "model": true,
      "factor": 1,
      "items": [
        [
          "One batch has {a} red to {b} blue. Write both multiplications for one and two batches.",
          "Correct pairs; requested model accurately constructed."
        ],
        [
          "Use the same model for 1, 2 and 3 batches of {aPlusOne} red to {bPlusOne} blue.",
          "All pairs correct; accurate labeled model or explicit scaling."
        ],
        [
          "A mix has {aDouble} red to {bDouble} blue. Use this method to show half and double the mix.",
          "Correct smaller and larger pairs; requested model shows both."
        ]
      ],
      "drill": "numeracy/simplify_fraction"
    },
    "table": {
      "title": "Build a ratio table",
      "example": "Each column is one mix. Multiply both entries by the same number to make a new column.",
      "pass": [
        "transfer",
        "scale",
        "lines",
        "graph",
        "compare"
      ],
      "repair": [
        "start",
        "scale",
        "lines",
        "graph"
      ],
      "parent": "Make a table for one, two and three batches of a favorite recipe. Which numbers change together?",
      "surface": "blank",
      "objective": "Organize equivalent ratios in a labeled table.",
      "drawing": "Red   │  2  │  4  │  6\nBlue  │  3  │  6  │  9",
      "teacher": "Check transfer after the first model, then cover the remaining models.",
      "preview": [
        "start"
      ],
      "illustration": "",
      "model": true,
      "factor": 1,
      "items": [
        [
          "One batch has {a} red to {b} blue. Draw a labeled table for one and two batches.",
          "Correct pairs; requested model accurately constructed."
        ],
        [
          "Use the same model for 1, 2 and 3 batches of {aPlusOne} red to {bPlusOne} blue.",
          "All pairs correct; accurate labeled model or explicit scaling."
        ],
        [
          "A mix has {aDouble} red to {bDouble} blue. Use this method to show half and double the mix.",
          "Correct smaller and larger pairs; requested model shows both."
        ]
      ],
      "drill": "numeracy/simplify_fraction"
    },
    "lines": {
      "title": "Align two number lines",
      "example": "Start both lines at zero. Each equal step adds one batch. Read matching amounts straight down.",
      "pass": [
        "transfer",
        "scale",
        "table",
        "graph",
        "compare"
      ],
      "repair": [
        "start",
        "scale",
        "table",
        "graph"
      ],
      "parent": "Draw two rows of equally spaced marks. Count by twos above and threes below. Which numbers line up?",
      "surface": "blank",
      "objective": "Represent equivalent ratios on aligned double number lines.",
      "drawing": "Red    0────2────4────6\nBlue   0────3────6────9",
      "teacher": "Check transfer after the first model, then cover the remaining models.",
      "preview": [
        "start"
      ],
      "illustration": "",
      "model": true,
      "factor": 1,
      "items": [
        [
          "One batch has {a} red to {b} blue. Draw aligned, labeled number lines from zero for one and two batches.",
          "Correct pairs; requested model accurately constructed."
        ],
        [
          "Use the same model for 1, 2 and 3 batches of {aPlusOne} red to {bPlusOne} blue.",
          "All pairs correct; accurate labeled model or explicit scaling."
        ],
        [
          "A mix has {aDouble} red to {bDouble} blue. Use this method to show half and double the mix.",
          "Correct smaller and larger pairs; requested model shows both."
        ]
      ],
      "drill": "numeracy/simplify_fraction"
    },
    "graph": {
      "title": "Plot equivalent ratios",
      "example": "Use red for x and blue for y. Each batch adds 2 across and 3 up. The points line up with the origin.",
      "pass": [
        "transfer",
        "scale",
        "table",
        "lines",
        "compare"
      ],
      "repair": [
        "start",
        "scale",
        "table",
        "lines"
      ],
      "parent": "Plot two red beads for every three blue ones. Ask why all the points line up with zero.",
      "surface": "blank",
      "objective": "Plot equivalent ratios as ordered pairs and label the quantities. Constructing a coordinate grid from scratch is outside the target. Check whether each response area supports verifiable plotting.",
      "drawing": "",
      "teacher": "Check transfer after the first model, then cover the remaining models.",
      "preview": [
        "start"
      ],
      "illustration": "ratioPlot",
      "model": true,
      "factor": 1,
      "items": [
        [
          "One batch has {a} red to {b} blue. Plot the pairs on labeled axes from zero for one and two batches.",
          "Correct pairs; requested model accurately constructed."
        ],
        [
          "Use the same model for 1, 2 and 3 batches of {aPlusOne} red to {bPlusOne} blue.",
          "All pairs correct; accurate labeled model or explicit scaling."
        ],
        [
          "A mix has {aDouble} red to {bDouble} blue. Use this method to show half and double the mix.",
          "Correct smaller and larger pairs; requested model shows both."
        ]
      ],
      "drill": "numeracy/simplify_fraction"
    },
    "transfer": {
      "title": "Try a new situation",
      "example": "Choose your own strategy. Show enough work for someone else to follow your reasoning.",
      "pass": [
        "scale",
        "table",
        "lines",
        "graph",
        "compare"
      ],
      "repair": [
        "start",
        "scale",
        "table",
        "lines",
        "graph"
      ],
      "parent": "Ask how much water goes with six cups of juice if two cups of juice need five of water. Listen for the same multiplier.",
      "surface": "blank",
      "objective": "Use proportional reasoning in unfamiliar contexts and justify the strategy.",
      "drawing": "",
      "teacher": "Return to the remaining models.",
      "preview": [
        "start",
        "scale"
      ],
      "illustration": "",
      "model": false,
      "factor": 1,
      "items": [
        [
          "{a} cups of flour need {b} cups of oats. How many cups of oats for {aTriple} cups of flour?",
          "Correct oats with units; valid ratio reasoning."
        ],
        [
          "A printer makes {b} labels in {a} seconds at a steady rate. How long for {bQuad} labels?",
          "Correct time with units; valid ratio reasoning."
        ],
        [
          "One ink mix uses {b} gold drops to {a} green. Another uses {bPlusThree} gold to {aPlusThree} green. Are they equivalent? Explain.",
          "Correct decision; justified multiplicative comparison."
        ]
      ],
      "drill": "numeracy/simplify_fraction"
    },
    "compare": {
      "title": "One ratio, four models",
      "example": "Work independently. Use the same smaller and larger pairs in all four models. Label the quantities.",
      "pass": [
        "finish"
      ],
      "repair": [
        "start",
        "scale",
        "table",
        "lines",
        "graph"
      ],
      "parent": "Ask for two ways to show the same mix. Which makes it easiest to double a batch? Why?",
      "surface": "blank",
      "objective": "Connect four representations and justify a choice. Constructing graph paper is outside the target.",
      "drawing": "",
      "teacher": "Demonstrate all four models to finish.",
      "preview": [
        "start",
        "scale",
        "table",
        "lines",
        "graph",
        "transfer"
      ],
      "illustration": "",
      "model": false,
      "factor": 2,
      "items": [
        [
          "Start with {a} red to {b} blue. Show a smaller and larger equivalent pair by scaling, then in a table.",
          "Correct factors and pairs; table with all three pairs."
        ],
        [
          "Show the three pairs on a double number line and a coordinate graph.",
          "Aligned proportional ticks; correctly labeled and scaled graph with all three points."
        ],
        [
          "Which model would you use to find the blue count for {aFive} red? Explain why and solve.",
          "Defensible method choice; correct result with work."
        ]
      ],
      "drill": "numeracy/simplify_fraction"
    }
  }
};
