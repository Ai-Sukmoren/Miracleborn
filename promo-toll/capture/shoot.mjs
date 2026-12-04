// The shoot: plays the real game and records each showcase moment as its own clip (clips/<name>/f_*.jpg, 24 fps).
// Run: node capture/shoot.mjs   (needs an NVIDIA/AMD/Intel GPU; ~2 minutes)
import { openGame, record, sleep } from './rec.mjs';

const g = await openGame();
const P = g.page;
// an autopilot for whatever the game asks while we film: dialogs, forks in the road, battles (attack, and a
// perfect timing-bar stop), level-up points. 'mode' lets a shot hold off on choices.
await P.evaluate(() => {
  window.__auto = { on: false, battle: true };
  setInterval(() => {
    const A = window.__auto; if (!A.on) return;
    // timing bar: stop the marker inside the green zone
    const m = document.querySelector('.tb-mark'), gz = document.querySelector('.tb-green');
    if (m && gz) { const p = parseFloat(m.style.left), a = parseFloat(gz.style.left), w = parseFloat(gz.style.width); if (p > a + 1.5 && p < a + w - 1.5) document.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', code: 'Space', bubbles: true })); return; }
    if (A.battle) { const at = document.querySelector('.battleveil .acts [data-a="attack"]:not(:disabled)'); if (at && !A.lock) { A.lock = true; setTimeout(() => { at.click(); A.lock = false; }, 650); return; } const c = document.querySelector('.battleveil [data-a="close"]'); if (c && !A.lock) { A.lock = true; setTimeout(() => { c.click(); A.lock = false; }, 1400); return; } }
    if (document.querySelector('.battleveil')) return;
    const vk = document.querySelector('.vaultfx .vok:not(:disabled)'); if (vk && !A.lock) { A.lock = true; setTimeout(() => { vk.click(); A.lock = false; }, 1500); return; }
    const b = [...document.querySelectorAll('.veil .choices button:not(:disabled)')].filter((x) => !/leave|flee|skip|sell/i.test(x.textContent));
    if (b.length && !A.lock) { A.lock = true; setTimeout(() => { b[0].click(); A.lock = false; }, 900); return; }
    const n = document.querySelector('.node.pick'); if (n && !A.lock) { A.lock = true; setTimeout(() => { n.dispatchEvent(new MouseEvent('click', { bubbles: true })); A.lock = false; }, 700); }
  }, 60);
});
const auto = (on, extra = {}) => P.evaluate(([on, extra]) => Object.assign(window.__auto, { on }, extra), [on, extra]);
const waitFor = async (sel, ms = 20000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await P.$(sel)) return true; await sleep(100); } return false; };

await sleep(2500);
// 1. the title screen (rays, embers, the badge)
let stop = await record(g, 'splash'); await sleep(5000); await stop();
await P.click('.splash'); await sleep(1500);

// 2. the menu: browsing the heroes
stop = await record(g, 'menu');
await sleep(700);
const av = await P.$$('.avpick button');
for (const i of [1, 2, 3, 4, 5, 0]) { if (av[i]) await av[i].click(); await sleep(650); }
await sleep(500); await stop();

// start a solo game (skip the opening scene), rivals at normal speed so their moves read on camera
await P.check('#sk'); await P.click('#go');
await auto(true);
await waitFor('#rollBtn:not(:disabled)', 30000);
await P.evaluate(() => { const b = document.getElementById('fastBtn'); if (b && b.getAttribute('aria-pressed') === 'true') b.click(); });
await auto(false); await sleep(1500);
const bx = await (await P.$('#board3d')).boundingBox();
await P.mouse.move(bx.x + bx.width / 2, bx.y + bx.height / 2);
for (let i = 0; i < 13; i++) { await P.mouse.wheel(0, -60); await sleep(60); }
await sleep(2000);

// 3. my turn on the board: roll, the die, the walk
stop = await record(g, 'board');
await sleep(800);
await P.click('#rollBtn');
await auto(true, { battle: true });
await sleep(14000);
await stop();

// 4. a battle, from the cut-in to the win
await auto(false); await sleep(400);
for (let i = 0; i < 40 && await P.$('.veil'); i++) { await auto(true); await sleep(500); } await auto(false);
stop = await record(g, 'battle');
await P.evaluate(() => { const m = window.__mb; const f = m.fn.monsterFor(1, 'jungle', m.S.players[0]); f.maxHp = f.hp = Math.round(f.maxHp * 0.45); m.fn.battle(m.S.players[0], f); });
await auto(true, { battle: true });
await sleep(16000);
await stop();
await auto(true); await sleep(3000); await auto(false);

// 5. level up on the board
for (let i = 0; i < 40 && await P.$('.veil'); i++) { await auto(true); await sleep(500); } await auto(false);
stop = await record(g, 'levelup');
await sleep(300); await P.evaluate(() => levelUp('LEVEL UP!')); await sleep(2600); await stop();

// 6. the Golden Chest reel
stop = await record(g, 'vault');
await P.evaluate(() => { openVault(window.__mb.S.players[0]); });
await auto(true); await sleep(9000); await stop();
await sleep(2000);

// 7. the rivals take their turns (watching from the board)
for (let i = 0; i < 40 && await P.$('.veil'); i++) { await auto(true); await sleep(500); }
stop = await record(g, 'rivals');
await auto(true); await sleep(16000); await stop();
await auto(false);

// 8. a push in on Crownhold with the board's zoom
for (let i = 0; i < 40 && await P.$('.veil'); i++) { await auto(true); await sleep(500); } await auto(false);
const box = await P.$('#board3d'); const r = await box.boundingBox();
await P.mouse.move(r.x + r.width / 2, r.y + r.height * 0.45);
for (let i = 0; i < 30; i++) { await P.mouse.wheel(0, -80); await sleep(30); }
await sleep(2500);
stop = await record(g, 'zoom');
await sleep(600);
for (let i = 0; i < 40; i++) { await P.mouse.wheel(0, 50); await sleep(90); }
await sleep(2000); await stop();

console.log('page errors:', g.errs.slice(0, 5));
await g.close();
