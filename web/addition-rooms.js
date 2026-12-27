// Published from assets/ by publish.py
const additionBook = {
  "guidance": {
    "completion": "Addition complete. Well done!",
    "grading": "Mark the six sums in order. Use practice for missing or unreadable work."
  },
  "entry": "ten",
  "rooms": {
    "small": {
      "title": "Add within five",
      "example": "Start at 2. Count two steps to 3, then 4. Now try these.",
      "parent": "Put three coins on the table. Add two more. Ask your learner to count on from three.",
      "surface": "blank",
      "minimum": 2,
      "maximum": 5,
      "next": "ten",
      "drill": "numeracy/add"
    },
    "ten": {
      "title": "Add within ten",
      "example": "Start at 5. Count on 3 more → 6, 7, 8. Write each sum.",
      "parent": "Hold up six fingers, then add three. What number comes after six? Count the three steps together.",
      "surface": "blank",
      "minimum": 6,
      "maximum": 10,
      "next": "bridge",
      "back": "small",
      "drill": "numeracy/add"
    },
    "bridge": {
      "title": "Make ten to add",
      "example": "8 + 5 = 8 + 2 + 3 = 13. Show how you make ten.",
      "parent": "There are eight eggs in a carton. If five more arrive, how many bring the total to ten? How many are left?",
      "surface": "blank",
      "minimum": 11,
      "maximum": 18,
      "back": "ten",
      "drill": "numeracy/add"
    }
  }
};
const rooms = additionBook.rooms;
