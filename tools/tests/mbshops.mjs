import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { if (q.url.endsWith('.webp')) { r.writeHead(200, { 'content-type': 'image/webp' }); return r.end(fs.readFileSync(out + '/miracleborn' + q.url)); } r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const errs = []; const c = await b.newContext({ viewport: { width: 1200, height: 800 } }); const p = await c.newPage(); p.on('pageerror', (e) => errs.push(e.message));
await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForTimeout(500); await p.screenshot({ path: out + '/splash.png' }); await p.click('.splash'); await p.check('#sk'); await p.click('#go'); await p.waitForSelector('#rollBtn');
await p.evaluate(() => { const m = window.__mb.S.players[0]; m.bronze = 5000; window.__done = 0;
  (async () => { const f = window.__mb.fn; await f.equipShop(m); await f.magicShop(m); for (let i = 0; i < 6; i++) await f.chaosChest(m); for (let i = 0; i < 3; i++) await f.roulette(m);
    const foe = f.monsterFor(0, 'jungle'); await f.battle(m, foe); window.__done = 1; })().catch((e) => (window.__err = e.message + e.stack)); });
let buys = 0, shot = 0;
for (let i = 0; i < 600; i++) {
  await p.waitForTimeout(60);
  const r = await p.evaluate((buys) => {
    const btns = [...document.querySelectorAll('.veil button:not(:disabled)')];
    if (!btns.length) return 'none';
    const h = document.querySelector('.veil .kicker')?.textContent || '';
    if (/Equipment|Magic Shop/.test(h) && buys < 3) { const b = btns.find((x) => !/Done/.test(x.textContent)); b.click(); return 'buy:' + h; }
    const spell = btns.find((x) => (x.dataset.a || '').startsWith('spell:'));
    if (spell) { spell.click(); return 'spell'; }
    const b = btns.find((x) => /Done|Continue|Spin|Open it|Reap/.test(x.textContent)) || btns.find((x) => x.dataset.a === 'attack') || btns[0]; b.click(); return 'click:' + h;
  }, buys);
  if (r.startsWith('buy')) buys++;
  if (buys >= 3 && r.startsWith('click:Equip')) buys = 0;
  if (r === 'click:Magic Roulette' && shot < 1) { shot++; }
  if (i === 25 || i === 60) await p.screenshot({ path: `${out}/sh${i}.png` });
  if (await p.evaluate(() => window.__done || window.__err)) break;
}
console.log(await p.evaluate(() => JSON.stringify({ err: window.__err, gear: window.__mb.S.players[0].gear, spells: window.__mb.S.players[0].spells, b: window.__mb.S.players[0].bronze })));
console.log(await p.evaluate(() => window.__mb.S.log.slice(0, 12).map((l) => l.html.replace(/<[^>]+>/g, '')).join('\n')));
console.log('errors', errs);
await b.close(); srv.close();
