const rooms = {
  small: {
    title: 'Add within five',
    example: 'Start at 2. Count two steps to 3, then 4. Now try these.',
    accepts: (a, b) => a + b <= 5,
    next: 'ten',
  },
  ten: {
    title: 'Add within ten',
    example: 'Start at 5. Count on 3 more → 6, 7, 8. Write each sum.',
    accepts: (a, b) => a + b >= 6 && a + b <= 10,
    back: 'small', next: 'bridge',
  },
  bridge: {
    title: 'Make ten to add',
    example: '8 + 5 = 8 + 2 + 3 = 13. Show how you make ten.',
    accepts: (a, b) => a + b > 10,
    back: 'ten',
  },
};
