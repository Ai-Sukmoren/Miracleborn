import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { if (q.url.endsWith('.webp')) { r.writeHead(200, { 'content-type': 'image/webp' }); return r.end(fs.readFileSync(out + '/miracleborn' + q.url)); } r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const errs = []; const c = await b.newContext({ viewport: { width: 1000, height: 700 } }); const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message));
await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForTimeout(400); await p.click('.splash'); await p.check('#sk'); await p.click('#go'); await p.waitForSelector('#rollBtn'); await p.waitForTimeout(3000);
for (const v of [[6], [3], [2, 5]]) {
  await p.evaluate((v) => { const orig = Element.prototype.remove; window.__orig = orig; Element.prototype.remove = function () { if (this.classList && this.classList.contains('dbox')) { this.style.opacity = '1'; window.__box = this; return; } return orig.call(this); }; window.__d = showDice(v, 'Dreamer rolls').then(() => (window.__dd = 1)); window.__dd = 0; }, v);
  // freeze the animations at the moment the number shows, so the picture is exact
  await p.waitForFunction(() => window.__dd === 1, null, { timeout: 20000 });
  await p.evaluate(() => { const b = window.__box; b.style.transition = 'none'; b.style.opacity = '1'; document.getAnimations().forEach((a) => { try { a.finish(); } catch {} }); });
  await p.waitForTimeout(200);
  await p.screenshot({ path: `${out}/dice-${v.join('')}.png`, clip: { x: 250, y: 150, width: 500, height: 400 } });
  await p.waitForFunction(() => window.__dd === 1, null, { timeout: 20000 });
  await p.evaluate(() => { Element.prototype.remove = window.__orig; window.__box && window.__box.remove(); });
}
console.log('errors', errs); await b.close(); srv.close();
