import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { if (q.url.endsWith('.webp')) { r.writeHead(200, { 'content-type': 'image/webp' }); return r.end(fs.readFileSync(out + '/miracleborn' + q.url)); } r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const errs = [];
const c = await b.newContext({ viewport: { width: 1400, height: 900 } });
const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message));
await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForTimeout(600); await p.screenshot({ path: out + '/splash.png' }); await p.click('.splash');
await p.check('#sk'); await p.click('#go'); await p.waitForTimeout(400);
// make the human strong, then run the story directly
await p.evaluate(() => { const m = window.__mb.S.players[0]; Object.assign(m, { atk: 10, def: 10, int: 10, spd: 10, maxHp: 900, hp: 900, jobLv: 9, jobExp: 999 }); window.__done = false;
  (async () => { const f = window.__mb.fn; const S = window.__mb.S; await f.raid(m);
    for (let k = 0; k < 4; k++) { await f.town(m, S.chapter.cadenzaTown ?? 0); m.hp = m.maxHp; }
    window.__mid = JSON.stringify(S.chapter); await f.labyrinth(m); window.__done = true; })().catch((e) => (window.__err = e.message)); });
const shot = new Set(); let n = 0;
for (let i = 0; i < 900; i++) {
  await p.waitForTimeout(40);
  const what = await p.evaluate(() => {
    const sc = document.querySelector('.scene'); if (sc) { const t = sc.textContent.slice(0, 30); if (/ขอบใจ|quakes/.test(sc.textContent) && !window['s_' + t.length + t[2]]) { window['s_' + t.length + t[2]] = 1; return 'SHOT:' + t; } sc.click(); return 'scene:' + t; }
    const btns = [...document.querySelectorAll('.veil button:not(:disabled)')];
    if (btns.some((x) => /Start a new game/.test(x.textContent))) return 'CROWN';
    if (btns.length) { const t = document.querySelector('.veil h3')?.textContent || ''; const b = btns.find((x) => /Fight|Done|Continue|Reap|^\+1|Gladiator/.test(x.textContent)) || btns.find((x) => x.dataset.a === 'attack') || btns.find((x) => x.classList.contains('primary')) || btns[0]; b.click(); return 'modal:' + t; }
    return null;
  });
  if (what && what.startsWith('SHOT:')) { await p.waitForTimeout(900); await p.screenshot({ path: out + '/mbf-' + (++n) + '.png' }); continue; }
  if (what === 'CROWN') { await p.screenshot({ path: out + '/mbf-crown.png' }); break; }
  if (what && /scene:(Cadenza sep|The kingdom q|ขอบใจ|Victory)/.test(what) && !shot.has(what.slice(0, 12))) { shot.add(what.slice(0, 12)); }
  if (false && what && /scene:(Cadenza sep|The kingdom|Thank|Victory)|modal:(Cadenza holds|Choose your path|The Possessed|The Fallen)/.test(what) && !shot.has(what.slice(0, 18))) { shot.add(what.slice(0, 18)); }
  if (await p.evaluate(() => window.__done || window.__err)) break;
}
console.log('mid', await p.evaluate(() => window.__mid), 'err', await p.evaluate(() => window.__err));
console.log('end', await p.evaluate(() => JSON.stringify({ ch: window.__mb.S.chapter, job: window.__mb.S.players[0].job })));
console.log('pageerrors', errs);
await b.close(); srv.close();
