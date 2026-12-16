// Only the grader page receives these instructions. Do not reveal known defects.
function graderReview(context, objective) {
  const panel = document.querySelector('#review');
  panel.replaceChildren();
  function paragraph(label, body) {
    const p = document.createElement('p');
    const b = document.createElement('b');
    b.textContent = label+' ';
    p.append(b, body);
    panel.append(p);
  }
  paragraph(context, objective);
  paragraph('1. Audit the worksheet first.',
    'Inspect the rendered page, including each answer area. Request a page image if you cannot see it. '+
    'Solve independently. Check instructions, keys, rubric, space and supplied tools. Does the layout require an unintended skill? '+
    'Distinguish what the page supplies from what the learner must produce.');
  paragraph('Worksheet report.',
    'In the returned PDF include the room and variant. State “No issue found” or list affected items, observed evidence, '+
    'impact on assessment and a suggested fix. If a worksheet flaw prevents a fair judgment, give feedback on valid work '+
    'but use UUUUUU defect instead of grading or retrying. This overrides the normal exits. Do not penalize the learner.');
  paragraph('2. If assessable, grade the work.',
    'Report minor issues separately and grade normally. Treat handwriting as evidence only. Use C for correct, I for incorrect, U for missing or unreadable evidence.');
}
