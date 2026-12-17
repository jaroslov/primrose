// Published from assets/ by publish.py
const compiled = {
  "entry": "add",
  "guidance": {
    "completion": "You solved equations across three grades and classified their solutions. Open Teacher to review the evidence.",
    "teacher": "Primrose requires six correct marks before moving ahead. A repair returns to a prerequisite. A reported defect replaces the sheet without changing progress.",
    "parent": "Keeping equations in balance",
    "goal": "The goal is to find which values make both sides equal and explain why each step works.",
    "activity": "Two identical bags of apples and three loose apples weigh 13 pounds in total. The loose apples weigh 1 pound each. What does each bag weigh?",
    "hint": "Subtract 3 pounds to leave 10. Split that equally between the bags, then check that 5 + 5 + 3 = 13."
  },
  "required": [
    "add",
    "multiply",
    "twostep",
    "balance",
    "classify"
  ],
  "version": 1,
  "credit": "This work is based on original works of the Texas Education Agency and Carnegie Learning, Inc. This work is made available under a Creative Commons Attribution-Non-Commercial-4.0 International License. This does not in any way imply endorsement by those authors of this work.",
  "rooms": {
    "add": {
      "title": "Undo addition",
      "example": "Subtract the same number from both sides. If x + 5 = 12, subtract 5 to get x = 7. Check with 7 + 5 = 12.",
      "pass": [
        "multiply",
        "twostep"
      ],
      "parent": "A box and five loose pencils make twelve pencils. How many are hidden? Ask how to check.",
      "surface": "blank",
      "direction": "Solve each equation for x. Show the steps that keep both sides equal.",
      "rubric": "Correct result ({answer}); valid transformations or substitution check.",
      "prerequisites": [],
      "grade": 6,
      "page": 165,
      "reflection": 241,
      "lesson": "g6m4t2l2",
      "url": "https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G6_SE_Vol_2.pdf",
      "sha256": "ed66b992eedf4bd6380a54594969a9c4ee885810b9d079afcebc7266ff0dce7e",
      "license": "https://creativecommons.org/licenses/by-nc/4.0/",
      "requires": [],
      "sheets": [
        [
          [
            "x + 9 = 19",
            "x = 10"
          ],
          [
            "x − 8 = -3",
            "x = 5"
          ],
          [
            "x + 7 = 11",
            "x = 4"
          ]
        ],
        [
          [
            "x + 12 = 21",
            "x = 9"
          ],
          [
            "x − 10 = -5",
            "x = 5"
          ],
          [
            "x + 10 = 16",
            "x = 6"
          ]
        ],
        [
          [
            "x + 12 = 15",
            "x = 3"
          ],
          [
            "x − 11 = 1",
            "x = 12"
          ],
          [
            "x + 2 = 8",
            "x = 6"
          ]
        ],
        [
          [
            "x + 7 = 15",
            "x = 8"
          ],
          [
            "x − 8 = 5",
            "x = 13"
          ],
          [
            "x + 12 = 19",
            "x = 7"
          ]
        ],
        [
          [
            "x + 5 = 17",
            "x = 12"
          ],
          [
            "x − 3 = 1",
            "x = 4"
          ],
          [
            "x + 4 = 13",
            "x = 9"
          ]
        ],
        [
          [
            "x + 9 = 17",
            "x = 8"
          ],
          [
            "x − 8 = 2",
            "x = 10"
          ],
          [
            "x + 6 = 11",
            "x = 5"
          ]
        ],
        [
          [
            "x + 10 = 16",
            "x = 6"
          ],
          [
            "x − 11 = 2",
            "x = 13"
          ],
          [
            "x + 10 = 20",
            "x = 10"
          ]
        ],
        [
          [
            "x + 9 = 16",
            "x = 7"
          ],
          [
            "x − 7 = -1",
            "x = 6"
          ],
          [
            "x + 4 = 14",
            "x = 10"
          ]
        ],
        [
          [
            "x + 6 = 14",
            "x = 8"
          ],
          [
            "x − 3 = 2",
            "x = 5"
          ],
          [
            "x + 4 = 15",
            "x = 11"
          ]
        ],
        [
          [
            "x + 2 = 7",
            "x = 5"
          ],
          [
            "x − 10 = 1",
            "x = 11"
          ],
          [
            "x + 6 = 19",
            "x = 13"
          ]
        ],
        [
          [
            "x + 7 = 20",
            "x = 13"
          ],
          [
            "x − 7 = 3",
            "x = 10"
          ],
          [
            "x + 9 = 17",
            "x = 8"
          ]
        ],
        [
          [
            "x + 6 = 11",
            "x = 5"
          ],
          [
            "x − 11 = -4",
            "x = 7"
          ],
          [
            "x + 2 = 8",
            "x = 6"
          ]
        ]
      ]
    },
    "multiply": {
      "title": "Undo multiplication",
      "example": "Divide both sides by the coefficient of x. For 4x = 20, divide by 4 to get x = 5. Check with 4 × 5 = 20.",
      "pass": [
        "twostep"
      ],
      "parent": "Four equal bags hold twenty apples. How many are in one bag? Ask for a multiplication check.",
      "surface": "blank",
      "direction": "Solve each equation for x. Show the steps that keep both sides equal.",
      "rubric": "Correct result ({answer}); valid transformations or substitution check.",
      "prerequisites": [
        "add"
      ],
      "grade": 6,
      "page": 181,
      "reflection": 241,
      "lesson": "g6m4t2l3",
      "url": "https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G6_SE_Vol_2.pdf",
      "sha256": "ed66b992eedf4bd6380a54594969a9c4ee885810b9d079afcebc7266ff0dce7e",
      "license": "https://creativecommons.org/licenses/by-nc/4.0/",
      "requires": [
        "add"
      ],
      "sheets": [
        [
          [
            "4x = 52",
            "x = 13"
          ],
          [
            "6x = 72",
            "x = 12"
          ],
          [
            "5x = 55",
            "x = 11"
          ]
        ],
        [
          [
            "4x = 44",
            "x = 11"
          ],
          [
            "7x = 84",
            "x = 12"
          ],
          [
            "3x = 27",
            "x = 9"
          ]
        ],
        [
          [
            "7x = 35",
            "x = 5"
          ],
          [
            "6x = 36",
            "x = 6"
          ],
          [
            "3x = 36",
            "x = 12"
          ]
        ],
        [
          [
            "4x = 8",
            "x = 2"
          ],
          [
            "6x = 66",
            "x = 11"
          ],
          [
            "6x = 48",
            "x = 8"
          ]
        ],
        [
          [
            "6x = 18",
            "x = 3"
          ],
          [
            "4x = 28",
            "x = 7"
          ],
          [
            "6x = 60",
            "x = 10"
          ]
        ],
        [
          [
            "8x = 64",
            "x = 8"
          ],
          [
            "2x = 8",
            "x = 4"
          ],
          [
            "7x = 84",
            "x = 12"
          ]
        ],
        [
          [
            "7x = 84",
            "x = 12"
          ],
          [
            "6x = 36",
            "x = 6"
          ],
          [
            "7x = 70",
            "x = 10"
          ]
        ],
        [
          [
            "7x = 35",
            "x = 5"
          ],
          [
            "6x = 42",
            "x = 7"
          ],
          [
            "8x = 80",
            "x = 10"
          ]
        ],
        [
          [
            "4x = 16",
            "x = 4"
          ],
          [
            "7x = 14",
            "x = 2"
          ],
          [
            "5x = 35",
            "x = 7"
          ]
        ],
        [
          [
            "5x = 15",
            "x = 3"
          ],
          [
            "8x = 48",
            "x = 6"
          ],
          [
            "3x = 30",
            "x = 10"
          ]
        ],
        [
          [
            "8x = 72",
            "x = 9"
          ],
          [
            "3x = 15",
            "x = 5"
          ],
          [
            "2x = 24",
            "x = 12"
          ]
        ],
        [
          [
            "2x = 4",
            "x = 2"
          ],
          [
            "3x = 18",
            "x = 6"
          ],
          [
            "4x = 32",
            "x = 8"
          ]
        ]
      ]
    },
    "twostep": {
      "title": "Solve in two steps",
      "example": "Undo addition or subtraction first. For 3x + 2 = 17, subtract 2 to get 3x = 15. Divide by 3 to get x = 5.",
      "pass": [
        "balance"
      ],
      "parent": "Three identical tickets plus a $2 fee cost $17. Which cost should you remove first?",
      "surface": "blank",
      "direction": "Solve each equation for x. Show the steps that keep both sides equal.",
      "rubric": "Correct result ({answer}); valid transformations or substitution check.",
      "prerequisites": [
        "add",
        "multiply"
      ],
      "grade": 7,
      "page": 509,
      "reflection": 547,
      "lesson": "g7m3t2l4",
      "url": "https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G7_SE_Vol_1.pdf",
      "sha256": "64321cfcf7ffc2e1d393208dcdf59d22b468c88a2202208bbe3c2d839041e8a1",
      "license": "https://creativecommons.org/licenses/by-nc/4.0/",
      "requires": [
        "add",
        "multiply"
      ],
      "sheets": [
        [
          [
            "8x + 6 = 54",
            "x = 6"
          ],
          [
            "7x − 8 = 76",
            "x = 12"
          ],
          [
            "3x + 12 = 6",
            "x = -2"
          ]
        ],
        [
          [
            "4x + 4 = 44",
            "x = 10"
          ],
          [
            "4x − 3 = 45",
            "x = 12"
          ],
          [
            "7x + 11 = -17",
            "x = -4"
          ]
        ],
        [
          [
            "3x + 4 = 43",
            "x = 13"
          ],
          [
            "6x − 5 = 67",
            "x = 12"
          ],
          [
            "3x + 10 = -5",
            "x = -5"
          ]
        ],
        [
          [
            "3x + 2 = 23",
            "x = 7"
          ],
          [
            "6x − 8 = 70",
            "x = 13"
          ],
          [
            "6x + 6 = -54",
            "x = -10"
          ]
        ],
        [
          [
            "6x + 6 = 36",
            "x = 5"
          ],
          [
            "2x − 12 = 2",
            "x = 7"
          ],
          [
            "7x + 12 = -79",
            "x = -13"
          ]
        ],
        [
          [
            "6x + 2 = 56",
            "x = 9"
          ],
          [
            "8x − 4 = 60",
            "x = 8"
          ],
          [
            "7x + 2 = -19",
            "x = -3"
          ]
        ],
        [
          [
            "6x + 2 = 62",
            "x = 10"
          ],
          [
            "6x − 2 = 64",
            "x = 11"
          ],
          [
            "4x + 7 = -9",
            "x = -4"
          ]
        ],
        [
          [
            "5x + 2 = 62",
            "x = 12"
          ],
          [
            "7x − 12 = 30",
            "x = 6"
          ],
          [
            "2x + 4 = -10",
            "x = -7"
          ]
        ],
        [
          [
            "4x + 8 = 24",
            "x = 4"
          ],
          [
            "8x − 8 = 48",
            "x = 7"
          ],
          [
            "8x + 10 = -6",
            "x = -2"
          ]
        ],
        [
          [
            "2x + 5 = 19",
            "x = 7"
          ],
          [
            "6x − 2 = 64",
            "x = 11"
          ],
          [
            "5x + 9 = -11",
            "x = -4"
          ]
        ],
        [
          [
            "8x + 12 = 92",
            "x = 10"
          ],
          [
            "5x − 8 = 22",
            "x = 6"
          ],
          [
            "4x + 8 = -12",
            "x = -5"
          ]
        ],
        [
          [
            "5x + 8 = 68",
            "x = 12"
          ],
          [
            "7x − 2 = 12",
            "x = 2"
          ],
          [
            "8x + 5 = -27",
            "x = -4"
          ]
        ]
      ]
    },
    "balance": {
      "title": "Collect the variables",
      "example": "Subtract the smaller x term from both sides. For 5x + 3 = 2x + 15, this gives 3x + 3 = 15, so x = 4.",
      "pass": [
        "classify"
      ],
      "parent": "Imagine equal weights on both sides of a scale. Why can we take the same amount off each side?",
      "surface": "blank",
      "direction": "Solve each equation for x. Show the steps that keep both sides equal.",
      "rubric": "Correct result ({answer}); valid transformations or substitution check.",
      "prerequisites": [
        "twostep"
      ],
      "grade": 8,
      "page": 205,
      "reflection": 247,
      "lesson": "g8m4t1l1",
      "url": "https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G8_SE_Vol_2.pdf",
      "sha256": "6cf513f5e479e4c85cd708bd05cb24f81ece4ff5f5f2bd8b41a470059e42f67f",
      "license": "https://creativecommons.org/licenses/by-nc/4.0/",
      "requires": [
        "twostep"
      ],
      "sheets": [
        [
          [
            "8x + 4 = 5x + 25",
            "x = 7"
          ],
          [
            "4x − 7 = x + 26",
            "x = 11"
          ],
          [
            "9x + 4 = 4x − 21",
            "x = -5"
          ]
        ],
        [
          [
            "6x + 12 = 4x + 18",
            "x = 3"
          ],
          [
            "9x − 3 = 3x + 33",
            "x = 6"
          ],
          [
            "7x + 6 = x − 48",
            "x = -9"
          ]
        ],
        [
          [
            "4x + 6 = 2x + 12",
            "x = 3"
          ],
          [
            "5x − 11 = 2x + 10",
            "x = 7"
          ],
          [
            "12x + 2 = 4x − 14",
            "x = -2"
          ]
        ],
        [
          [
            "13x + 9 = 5x + 73",
            "x = 8"
          ],
          [
            "7x − 12 = 3x + 40",
            "x = 13"
          ],
          [
            "7x + 6 = x − 48",
            "x = -9"
          ]
        ],
        [
          [
            "11x + 5 = 3x + 77",
            "x = 9"
          ],
          [
            "12x − 6 = 4x + 18",
            "x = 3"
          ],
          [
            "12x + 9 = 5x − 40",
            "x = -7"
          ]
        ],
        [
          [
            "8x + 4 = 5x + 19",
            "x = 5"
          ],
          [
            "6x − 7 = 3x + 14",
            "x = 7"
          ],
          [
            "10x + 6 = 2x − 98",
            "x = -13"
          ]
        ],
        [
          [
            "10x + 10 = 4x + 28",
            "x = 3"
          ],
          [
            "7x − 2 = 2x + 23",
            "x = 5"
          ],
          [
            "7x + 5 = 5x − 15",
            "x = -10"
          ]
        ],
        [
          [
            "10x + 10 = 5x + 40",
            "x = 6"
          ],
          [
            "5x − 6 = 3x + 4",
            "x = 5"
          ],
          [
            "3x + 3 = x − 15",
            "x = -9"
          ]
        ],
        [
          [
            "12x + 7 = 4x + 31",
            "x = 3"
          ],
          [
            "12x − 10 = 4x + 94",
            "x = 13"
          ],
          [
            "12x + 12 = 4x − 60",
            "x = -9"
          ]
        ],
        [
          [
            "6x + 9 = x + 34",
            "x = 5"
          ],
          [
            "8x − 2 = 3x + 48",
            "x = 10"
          ],
          [
            "8x + 2 = 5x − 4",
            "x = -2"
          ]
        ],
        [
          [
            "9x + 8 = 4x + 28",
            "x = 4"
          ],
          [
            "10x − 6 = 4x + 48",
            "x = 9"
          ],
          [
            "7x + 10 = 5x + 6",
            "x = -2"
          ]
        ],
        [
          [
            "8x + 8 = 3x + 23",
            "x = 3"
          ],
          [
            "6x − 11 = 4x + 9",
            "x = 10"
          ],
          [
            "9x + 2 = 5x − 30",
            "x = -8"
          ]
        ]
      ]
    },
    "classify": {
      "title": "How many solutions?",
      "example": "Simplify both sides. If x cancels, a true statement like 4 = 4 means all real numbers work. A false statement means none work. Otherwise solve for x.",
      "pass": [
        "finish"
      ],
      "parent": "Ask whether adding 3 to a number could ever equal adding 4 to that same number. What if both sides add 3?",
      "surface": "blank",
      "direction": "State whether each has one, no or infinitely many real solutions. Solve when unique. Show why.",
      "rubric": "Correct result ({answer}); valid transformations or substitution check.",
      "prerequisites": [
        "balance"
      ],
      "grade": 8,
      "page": 221,
      "reflection": 247,
      "lesson": "g8m4t1l2",
      "url": "https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G8_SE_Vol_2.pdf",
      "sha256": "6cf513f5e479e4c85cd708bd05cb24f81ece4ff5f5f2bd8b41a470059e42f67f",
      "license": "https://creativecommons.org/licenses/by-nc/4.0/",
      "requires": [
        "balance"
      ],
      "sheets": [
        [
          [
            "2(4x − 12) = 8x − 23",
            "no solution"
          ],
          [
            "7x + 7 = 5x − 13",
            "x = -10"
          ],
          [
            "3(6x + 3) = 18x + 9",
            "all real numbers"
          ]
        ],
        [
          [
            "5(6x + 12) = 30x + 60",
            "all real numbers"
          ],
          [
            "13x + 8 = 5x − 16",
            "x = -3"
          ],
          [
            "2(7x − 8) = 14x − 15",
            "no solution"
          ]
        ],
        [
          [
            "12x + 9 = 4x − 71",
            "x = -10"
          ],
          [
            "5(9x + 5) = 45x + 25",
            "all real numbers"
          ],
          [
            "5(8x − 6) = 40x − 29",
            "no solution"
          ]
        ],
        [
          [
            "8x + 2 = 2x − 52",
            "x = -9"
          ],
          [
            "5(6x + 12) = 30x + 60",
            "all real numbers"
          ],
          [
            "4(7x − 6) = 28x − 23",
            "no solution"
          ]
        ],
        [
          [
            "5x + 12 = 2x − 15",
            "x = -9"
          ],
          [
            "5(11x + 11) = 55x + 55",
            "all real numbers"
          ],
          [
            "4(8x − 7) = 32x − 27",
            "no solution"
          ]
        ],
        [
          [
            "4(8x + 12) = 32x + 48",
            "all real numbers"
          ],
          [
            "2(7x − 3) = 14x − 5",
            "no solution"
          ],
          [
            "9x + 12 = 5x − 32",
            "x = -11"
          ]
        ],
        [
          [
            "9x + 7 = 5x − 9",
            "x = -4"
          ],
          [
            "5(7x + 12) = 35x + 60",
            "all real numbers"
          ],
          [
            "2(9x − 6) = 18x − 11",
            "no solution"
          ]
        ],
        [
          [
            "8x + 3 = 4x − 41",
            "x = -11"
          ],
          [
            "5(7x − 3) = 35x − 14",
            "no solution"
          ],
          [
            "3(6x + 9) = 18x + 27",
            "all real numbers"
          ]
        ],
        [
          [
            "12x + 11 = 4x − 21",
            "x = -4"
          ],
          [
            "3(12x − 11) = 36x − 32",
            "no solution"
          ],
          [
            "2(9x + 5) = 18x + 10",
            "all real numbers"
          ]
        ],
        [
          [
            "3(6x − 4) = 18x − 11",
            "no solution"
          ],
          [
            "5x + 6 = 3x − 2",
            "x = -4"
          ],
          [
            "2(9x + 6) = 18x + 12",
            "all real numbers"
          ]
        ],
        [
          [
            "4(3x + 5) = 12x + 20",
            "all real numbers"
          ],
          [
            "4x + 7 = x − 26",
            "x = -11"
          ],
          [
            "3(3x − 4) = 9x − 11",
            "no solution"
          ]
        ],
        [
          [
            "7x + 6 = x − 42",
            "x = -8"
          ],
          [
            "2(9x + 11) = 18x + 22",
            "all real numbers"
          ],
          [
            "5(11x − 4) = 55x − 19",
            "no solution"
          ]
        ]
      ]
    }
  }
};
