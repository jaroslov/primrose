const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
function printedPages(file){
  // Embedded scans can exceed the capacity of a synchronous stdin pipe.
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'primrose-print-'));
  try{
    const pdf=path.join(dir,'sheet.pdf');
    fs.writeFileSync(pdf,file);
    const fd=fs.openSync(pdf,'r');
    try{
      return execFileSync('pdftotext',['-','-'],{stdio:[fd,'pipe','pipe'],timeout:15000}).toString().split('\f');
    }finally{fs.closeSync(fd)}
  }finally{fs.rmSync(dir,{recursive:true})}
}

module.exports = printedPages;
