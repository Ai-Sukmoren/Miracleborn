import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { if (q.url.endsWith('.webp')) { r.writeHead(200, { 'content-type': 'image/webp' }); return r.end(fs.readFileSync(out + '/miracleborn' + q.url)); } r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const errs = []; const c = await b.newContext({ viewport: { width: 1200, height: 800 } }); const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message));
await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForTimeout(400); await p.click('.splash'); await p.check('#sk'); await p.click('#go'); await p.waitForSelector('#rollBtn'); await p.waitForTimeout(5000);
const before = await p.evaluate(() => nodeScreen(0));
await p.mouse.move(500, 400); await p.mouse.down(); for (let i = 1; i <= 10; i++) await p.mouse.move(500 + i * 15, 400 + i * 8); await p.mouse.up(); await p.waitForTimeout(2500);
const after = await p.evaluate(() => nodeScreen(0));
console.log('castle moved on screen by', Math.round(after.x - before.x), Math.round(after.y - before.y));
// play until a fork, then tap a neighbour on the board
let forked = false;
for (let i = 0; i < 300 && !forked; i++) {
  await p.waitForTimeout(100);
  const st = await p.evaluate(() => document.getElementById('actions').textContent.includes('fork'));
  if (st) { await p.waitForTimeout(1600);
    const pts = await p.evaluate(() => { const S = window.__mb.S; const me = S.players[0]; return S.nodes[me.node].adj.filter((n) => n !== me.prev).map((id) => ({ id, ...nodeScreen(id) })); });
    const before2 = await p.evaluate(() => window.__mb.S.players[0].node);
    await p.mouse.click(pts[0].x, pts[0].y + 6); await p.waitForTimeout(600);
    const after2 = await p.evaluate(() => window.__mb.S.players[0].node);
    console.log('fork tap moved the piece:', before2 !== after2 || !(await p.evaluate(() => document.getElementById('actions').textContent.includes('fork'))));
    forked = true; break;
  }
  await p.evaluate(() => { const b = [...document.querySelectorAll('.veil .choices button:not(:disabled), .veil .acts button:not(:disabled)')]; if (b.length) b[0].click(); const r = document.getElementById('rollBtn'); if (r) r.click(); });
}
await p.screenshot({ path: out + '/sea.png' }); console.log('forked', forked, 'errors', errs); await b.close(); srv.close();
