import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { if (q.url.endsWith('.webp')) { r.writeHead(200, { 'content-type': 'image/webp' }); return r.end(fs.readFileSync(out + '/miracleborn' + q.url)); } r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const errs = [];
for (const [w, h, tag] of [[1200, 800, 'd'], [390, 844, 'm']]) {
  const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: tag === 'm' ? 2 : 1, isMobile: tag === 'm', hasTouch: tag === 'm' }); const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message));
  await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForTimeout(400); await p.click('.splash'); await p.check('#sk'); await p.click('#go'); await p.waitForSelector('#rollBtn'); await p.waitForTimeout(4500);
  if (tag === 'm') await p.screenshot({ path: out + '/land-m0.png' });
  let got = false;
  for (let i = 0; i < 200 && !got; i++) {
    await p.waitForTimeout(50);
    if (await p.$('.landcap')) { await p.waitForTimeout(250); await p.screenshot({ path: `${out}/land-${tag}.png` }); got = true; break; }
    await p.evaluate(() => { const r = document.getElementById('rollBtn'); if (r) r.click(); const n = window.__mb.S; });
    const fork = await p.evaluate(() => document.getElementById('actions').textContent.includes('fork'));
    if (fork) { await p.waitForTimeout(1300); const pts = await p.evaluate(() => { const S = window.__mb.S; const me = S.players[0]; return S.nodes[me.node].adj.filter((n) => n !== me.prev).map((id) => nodeScreen(id)); }); await p.mouse.click(pts[0].x, pts[0].y); }
  }
  console.log(tag, 'caption seen', got);
  await c.close();
}
console.log('errors', errs); await b.close(); srv.close();
