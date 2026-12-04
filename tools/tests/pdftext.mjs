import { getDocument } from 'file:///C:/Users/User/AppData/Local/Temp/claude/63558067c554d943/da505a37-8459-4c76-8201-ee6a9630f4ce/scratchpad/pdfenv/node_modules/pdfjs-dist/legacy/build/pdf.mjs';
import fs from 'node:fs';
const data = new Uint8Array(fs.readFileSync(process.argv[2]));
const doc = await getDocument({ data }).promise;
let out = `PAGES ${doc.numPages}\n`;
for (let i = 1; i <= doc.numPages; i++) {
  const p = await doc.getPage(i); const tc = await p.getTextContent();
  let line = '', lastY = null;
  for (const it of tc.items) { const y = it.transform[5]; if (lastY !== null && Math.abs(y - lastY) > 2) { out += line + '\n'; line = ''; } line += it.str; lastY = y; }
  out += line + `\n--- page ${i} ---\n`;
}
fs.writeFileSync(process.argv[3], out); console.log(out.length);
