import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { if (q.url.endsWith('.webp')) { r.writeHead(200, { 'content-type': 'image/webp' }); return r.end(fs.readFileSync(out + '/miracleborn' + q.url)); } r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const errs = []; const c = await b.newContext({ viewport: { width: 1000, height: 700 } }); const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message));
await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForTimeout(400); await p.click('.splash'); await p.check('#sk'); await p.click('#go'); await p.waitForSelector('#rollBtn'); await p.waitForTimeout(2500);
let k = 0;
for (const at of [1]) {
  await p.evaluate(() => { showDice([2, 5], 'Dreamer rolls'); });
  await p.waitForSelector('.dcube');
  await p.evaluate((at) => document.getAnimations().forEach((a) => { const t = a.effect?.target; if (t && t.closest && t.closest('.dtray') && (t.classList.contains('dcube') || t.classList.contains('dwrap') || t.classList.contains('dshadow'))) { a.pause(); a.currentTime = a.effect.getTiming().duration * at; } }), at);
  await p.waitForTimeout(150); await p.evaluate(() => document.querySelectorAll('.dring').forEach((r) => { r.getAnimations().forEach((a) => { a.pause(); a.currentTime = 250; }); }));
  await p.screenshot({ path: `${out}/tumble${++k}.png`, clip: { x: 250, y: 150, width: 500, height: 400 } });
  await p.evaluate(() => document.querySelectorAll('.dbox').forEach((d) => d.remove()));
  await p.waitForTimeout(2500);
}
console.log('errors', errs); await b.close(); srv.close();
