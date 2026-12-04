// Appends tools/patches/polish10x.html (plus the retro 8-bit layer, retro8bit.css) to the end of index.html,
// replacing an earlier copy. Run: node tools/patches/apply_polish10x.js
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..', '..'), file = path.join(root, 'index.html');
const read = (f) => fs.readFileSync(f, 'utf8').split('\r\n').join('\n');
let html = fs.readFileSync(file, 'utf8').replace(/\r?\n?<!--POLISH10X-->[\s\S]*<!--\/POLISH10X-->\r?\n?/, '');
let layer = read(path.join(__dirname, 'polish10x.html'));
const retro = path.join(__dirname, 'retro8bit.css');
if (fs.existsSync(retro)) {
  const at = layer.indexOf('</style>\n<script>');
  if (at < 0) throw new Error('could not find where to insert the retro layer');
  layer = layer.slice(0, at + 9) + read(retro).trim() + '\n' + layer.slice(at + 9);
}
fs.writeFileSync(file, html.replace(/\s*$/, '\n') + layer);
console.log('polish applied');
