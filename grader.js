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

function remediationDirectory(room) {
  if (!Object.keys(room.remediation || {}).length) return;
  const panel = document.querySelector('#review');
  const instructions = document.createElement('p');
  instructions.textContent = 'C* · If the main skill is demonstrated and only a supporting slip remains, cite the exact step. Use the six primary marks and append C* plus one ID to a successful exit. Assign only a listed ID.';
  panel.append(instructions);
  for (const [id,edge] of Object.entries(room.remediation)) {
    const line = document.createElement('div');
    line.textContent = id+' — '+edge.trigger+' ('+edge.title+')';
    panel.append(line);
  }
}

function assignedPractice(room, marks, suffix) {
  if (!suffix.length) return;
  const [grade,id] = suffix;
  if (suffix.length!==2 || grade!=='C*' || marks!=='CCCCCC' ||
      !Object.hasOwn(room.remediation || {},id)) {
    throw Error('Invalid supporting practice assignment for this room.');
  }
  return id;
}

function practiceLinks(parent, assignments, nodes) {
  for (const [id,key] of Object.entries(assignments || {})) {
    const edge = nodes[key]?.remediation?.[id];
    if (!edge) continue;
    const link = document.createElement('a');
    link.href = edge.url;
    link.textContent = 'C* · '+edge.title;
    parent.append(link);
  }
}

// Only the last page is authoritative. PDF.js emits text runs, not lines.
async function readGrade(file) {
  if (!file.size || file.size>20000000) throw Error('Choose a nonempty graded PDF up to 20 MB.');
  const pdfjs = await import('./vendor/pdfjs/pdf.min.js');
  pdfjs.GlobalWorkerOptions.workerSrc = new URL('vendor/pdfjs/pdf.worker.min.js',document.baseURI).href;
  const loading = pdfjs.getDocument({data:new Uint8Array(await file.arrayBuffer()),
    isEvalSupported:false, useWorkerFetch:false, useWasm:false});
  try {
    const documentPDF = await loading.promise;
    const page = await documentPDF.getPage(documentPDF.numPages);
    const {items} = await page.getTextContent();
    let text = '';
    for (const item of items) {
      text += item.str;
      if (item.hasEOL) text += '\n';
    }
    const lines = text.split(/\r?\n/).map(s=>s.trim().replace(/[ \t]+/g,' '))
      .filter(line=>/^PRIMER1 [a-f0-9]{16} [CIU]{6} [a-z]+(?: C\* [a-z]+)?$/.test(line));
    if (lines.length!==1) throw Error('Missing or ambiguous grade.');
    return lines[0].split(' ').slice(1);
  } catch {
    throw Error('Cannot read the grade. Check for one selectable PRIMER1 line on the final page.');
  } finally {
    await loading.destroy();
  }
}
