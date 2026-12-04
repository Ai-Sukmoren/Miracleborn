import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { if (q.url.endsWith('.webp')) { r.writeHead(200, { 'content-type': 'image/webp' }); return r.end(fs.readFileSync(out + '/miracleborn' + q.url)); } r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const c = await b.newContext({ viewport: { width: 1200, height: 800 } }); const p = await c.newPage();
await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForTimeout(500); await p.screenshot({ path: out + '/splash.png' }); await p.click('.splash');
await p.check('#sk'); await p.click('#go'); await p.waitForSelector('#rollBtn'); await p.waitForTimeout(400);
await p.click('#rollBtn'); await p.waitForTimeout(650); await p.screenshot({ path: out + '/an1.png' });
await p.waitForTimeout(900); await p.screenshot({ path: out + '/an2.png' });
// a battle
await p.evaluate(() => { const m = window.__mb.S.players[0]; window.__mb.fn.town; });
for (let i = 0; i < 200; i++) { await p.waitForTimeout(80); const has = await p.$('.acts [data-a="attack"]:not(:disabled)'); if (has) { await has.click(); await p.waitForTimeout(330); await p.screenshot({ path: out + '/an3.png' }); break; }
  await p.evaluate(() => { const b = [...document.querySelectorAll('.veil .choices button:not(:disabled)')]; if (b.length) b[0].click(); const n = document.querySelector('.node.pick'); if (n) n.dispatchEvent(new MouseEvent('click', { bubbles: true })); const r = document.getElementById('rollBtn'); if (r) r.click(); }); }
await b.close(); srv.close();
