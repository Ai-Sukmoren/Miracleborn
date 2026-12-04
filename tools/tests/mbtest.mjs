import { createRequire } from 'module'; const require = createRequire(process.env.HOME + '/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs';
const out = process.argv[2]; const html = fs.readFileSync(out + '/miracleborn/miracleborn.html', 'utf8');
const page = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>${html}</body></html>`;
const srv = http.createServer((q, r) => { r.writeHead(200, { 'content-type': 'text/html' }); r.end(page); }).listen(0);
const url = 'http://127.0.0.1:' + srv.address().port;
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const errs = [];
for (const [w, h, tag] of [[1400, 900, 'd'], [390, 844, 'm']]) {
  const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: tag === 'm' ? 2 : 1 });
  const p = await c.newPage(); p.on('pageerror', (e) => errs.push(tag + ': ' + e.message));
  await p.goto(url); await p.waitForTimeout(800);
  await p.screenshot({ path: `${out}/mb-${tag}0.png` });
  if (tag === 'd') {
    console.log('checks', JSON.stringify(await p.evaluate(() => window.__mb.runChecks().filter((c) => !c.ok))));
    await p.check('#sk'); await p.click('#go');
    // drive: click roll, fork nodes, the first enabled modal button (prefers "Storm"/"Fight"/primary), scenes
    let shots = 0;
    for (let i = 0; i < 400; i++) {
      await p.waitForTimeout(60);
      const did = await p.evaluate(() => {
        const sc = document.querySelector('.scene'); if (sc) { sc.click(); return 'scene'; }
        const btn = [...document.querySelectorAll('.veil button:not(:disabled)')];
        if (btn.length) {
          const pref = btn.find((b) => /Storm|Fight|Labyrinth|Done|Continue|Reap|Accept|Challenge|^\+1/.test(b.textContent)) || btn.find((b) => b.classList.contains('primary')) || btn[0];
          // in Crownhold menu prefer raid, else leave
          const leave = btn.find((b) => /Leave Crownhold/.test(b.textContent));
          const storm = btn.find((b) => /Storm|Enter the Chapter/.test(b.textContent));
          (storm || (leave && !storm ? (btn.find((b)=>/Tavern/.test(b.textContent)) && Math.random()<0.3 ? leave : leave) : pref)).click(); return 'btn';
        }
        const pickn = document.querySelector('.node.pick'); if (pickn) { pickn.dispatchEvent(new MouseEvent('click', { bubbles: true })); return 'pick'; }
        const roll = document.getElementById('rollBtn'); if (roll) { roll.click(); return 'roll'; }
        return null;
      });
      if (i === 60 || i === 200) await p.screenshot({ path: `${out}/mb-d${++shots}.png` });
    }
    const st = await p.evaluate(() => { const S = window.__mb.S; return { round: S.round, ch: S.chapter, me: { lv: S.players[0].lv, job: S.players[0].job, jobLv: S.players[0].jobLv, hp: S.players[0].hp, toll: S.players[0].toll, b: S.players[0].bronze } }; });
    console.log(JSON.stringify(st));
    await p.screenshot({ path: `${out}/mb-d9.png` });
  } else {
    await p.check('#sk'); await p.click('#go'); await p.waitForTimeout(600); await p.screenshot({ path: `${out}/mb-m1.png`, fullPage: true });
  }
  await c.close();
}
console.log('errors', errs);
await b.close(); srv.close();
