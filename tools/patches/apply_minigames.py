# Stage mini-games (game-design pass): the Stage space offers a quick act (timing, memory or reaction) for coins,
# alongside the old wager bout. Online players play it on their own screen (rpc 'minigame').
#
# NUMBERS (posture B: starting values, not sourced):
#   Reward: coins = score x 120 (rounded to 10), +5 Toll at a perfect score, EXP 10 + score x 10.
#   Rhythm windows: perfect 90 ms, good 180 ms; 6 beats 0.9 s apart. Memory: tunes of 3, 4, 5, 6 notes.
#   Quick Draw: wait 1.2-3.2 s; <280 ms = 1, <400 = 0.7, <600 = 0.4, slower = 0.15, early = 0; 3 tries.
#   Test: 5 players x 3 acts each.
#   Pass: average score 0.4-0.75 for every act, nobody finds an act unreadable without help, a play takes <= 25 s.
#   Fail and move: an act averages > 0.85 -> tighten (rhythm windows -20%, memory starts at 4, draw thresholds -40 ms);
#   < 0.3 -> loosen the same knobs the other way; Stage chosen over the bout < 30% of the time -> raise the 120 to 160.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'playMinigame' in s:
    raise SystemExit('already applied')

block = r'''// ---------------------------------------------------------------- Stage mini-games (see tools/patches/apply_minigames.py)
const MG = {
  rhythm: { icon: '🔔', en: 'Bell Rhythm', th: 'จังหวะระฆัง', how: { en: 'Tap (or press Space) when each shrinking ring meets the bell. 6 beats.', th: 'แตะ (หรือกด Space) ตอนวงแหวนหดมาชนระฆัง 6 จังหวะ' } },
  memory: { icon: '🎶', en: 'Chime Memory', th: 'จำเสียงระฆัง', how: { en: 'Watch and listen, then repeat the tune on the bells. It grows each round.', th: 'ดูและฟัง แล้วกดระฆังตามทำนอง ทำนองยาวขึ้นทุกรอบ' } },
  draw: { icon: '⚡', en: 'Quick Draw', th: 'ชักไว', how: { en: 'Wait for the bell to ring, then tap as fast as you can. Too early is a foul! 3 tries.', th: 'รอให้ระฆังดัง แล้วแตะให้เร็วที่สุด กดก่อนถือว่าฟาวล์! 3 ครั้ง' } },
};
const mgT = (o) => (LANG === 'th' && o.th ? o.th : o.en);
let mgAc = null;
function mgTone(freq, dur = 0.35, vol = 0.16) {
  if (!Bell.on) return; const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
  mgAc ||= new C(); if (mgAc.state === 'suspended') mgAc.resume();
  const t = mgAc.currentTime, g = mgAc.createGain(); g.connect(mgAc.destination);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  for (const [r, v] of [[1, 1], [2.76, 0.25]]) { const o = mgAc.createOscillator(), og = mgAc.createGain(); o.frequency.value = freq * r; og.gain.value = v; o.connect(og).connect(g); o.start(t); o.stop(t + dur + 0.05); }
}
function mgBox(kind) {
  const m = MG[kind], v = document.createElement('div');
  v.className = 'veil mgveil';
  v.innerHTML = `<div class="modal mgbox" role="dialog" aria-modal="true"><p class="kicker">${LANG === 'th' ? 'เวที' : 'The Stage'}</p><h3>${m.icon} ${esc(mgT(m))}</h3><p class="mghow">${esc(mgT(m.how))}</p><div class="mgarea"></div><div class="mgfoot"></div></div>`;
  layer.appendChild(v);
  return { v, area: v.querySelector('.mgarea'), foot: v.querySelector('.mgfoot'), close: () => v.remove() };
}
const mgWaitStart = (box) => new Promise((res) => { box.foot.innerHTML = `<button type="button" class="cta mgstart">${LANG === 'th' ? 'เริ่ม!' : 'Start!'}</button>`; box.foot.querySelector('button').addEventListener('click', () => { box.foot.innerHTML = ''; res(); }, { once: true }); });
const mgSleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function mgRhythm(box) {
  const BEATS = 6, GAP = 900, PERFECT = 90, GOOD = 180, LEAD = 1200;
  box.area.innerHTML = '<div class="mgrh"><i class="mgring"></i><b class="mgbell">🔔</b><p class="mgjudge"></p></div><p class="mgscore"></p>';
  const ring = box.area.querySelector('.mgring'), judge = box.area.querySelector('.mgjudge'), score = box.area.querySelector('.mgscore');
  await mgWaitStart(box);
  const t0 = performance.now() + 800; const beats = Array.from({ length: BEATS }, (_, k) => t0 + LEAD + k * GAP);
  const got = new Array(BEATS).fill(null); let total = 0;
  const mark = (k, val, text) => { if (got[k] != null) return; got[k] = val; total += val; judge.textContent = text; judge.className = 'mgjudge ' + (val === 1 ? 'pf' : val ? 'gd' : 'ms'); score.textContent = `${got.filter((x) => x != null).length}/${BEATS}`; };
  const tap = () => {
    const now = performance.now(); let k = -1, best = Infinity;
    beats.forEach((b, i) => { if (got[i] == null && Math.abs(now - b) < best) { best = Math.abs(now - b); k = i; } });
    if (k < 0 || best > 400) return;
    if (best <= PERFECT) { mark(k, 1, LANG === 'th' ? 'เพอร์เฟกต์!' : 'Perfect!'); mgTone(784, 0.4); } else if (best <= GOOD) { mark(k, 0.5, LANG === 'th' ? 'ดี' : 'Good'); mgTone(659, 0.3); } else { mark(k, 0, LANG === 'th' ? 'พลาด' : 'Miss'); mgTone(220, 0.2, 0.1); }
  };
  const key = (e) => { if (e.code === 'Space' || e.key === 'Enter') { e.preventDefault(); tap(); } };
  box.area.addEventListener('pointerdown', tap); document.addEventListener('keydown', key);
  await new Promise((res) => {
    const frame = () => {
      const now = performance.now(); const next = beats.findIndex((b, i) => got[i] == null && now - b < GOOD);
      beats.forEach((b, i) => { if (got[i] == null && now - b > GOOD) mark(i, 0, LANG === 'th' ? 'พลาด' : 'Miss'); });
      if (next < 0 && got.every((x) => x != null)) return res();
      if (next >= 0) { const u = Math.max(0, Math.min(1, (beats[next] - now) / LEAD)); ring.style.transform = `translate(-50%, -50%) scale(${1 + u * 2.4})`; ring.style.opacity = String(0.35 + (1 - u) * 0.65); }
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  });
  box.area.removeEventListener('pointerdown', tap); document.removeEventListener('keydown', key);
  return total / BEATS;
}

async function mgMemory(box) {
  const NOTES = [523, 659, 784, 1047], COLORS = ['#e43b44', '#0099db', '#63c74d', '#f8c840'], LENGTHS = [3, 4, 5, 6];
  box.area.innerHTML = `<div class="mgmem">${NOTES.map((_, i) => `<button type="button" class="mgchime" data-i="${i}" style="--c:${COLORS[i]}" aria-label="Bell ${i + 1}">🔔</button>`).join('')}</div><p class="mgjudge"></p>`;
  const btns = [...box.area.querySelectorAll('.mgchime')], judge = box.area.querySelector('.mgjudge');
  const flash = async (i, ms = 420) => { btns[i].classList.add('lit'); mgTone(NOTES[i], 0.5); await mgSleep(ms); btns[i].classList.remove('lit'); };
  btns.forEach((b) => (b.disabled = true));
  await mgWaitStart(box);
  const tune = Array.from({ length: LENGTHS.at(-1) }, () => Math.floor(Math.random() * 4));
  let done = 0;
  for (const len of LENGTHS) {
    judge.textContent = LANG === 'th' ? `ฟังให้ดี… (${len} โน้ต)` : `Listen… (${len} notes)`; judge.className = 'mgjudge';
    await mgSleep(500);
    for (let k = 0; k < len; k++) { await flash(tune[k]); await mgSleep(130); }
    judge.textContent = LANG === 'th' ? 'ตาคุณ!' : 'Your turn!';
    btns.forEach((b) => (b.disabled = false));
    const ok = await new Promise((res) => {
      let k = 0;
      const on = async (e) => {
        const i = +e.currentTarget.dataset.i; flash(i, 220);
        if (i !== tune[k]) { btns.forEach((b) => b.removeEventListener('click', on)); return res(false); }
        if (++k >= len) { btns.forEach((b) => b.removeEventListener('click', on)); return res(true); }
      };
      btns.forEach((b) => b.addEventListener('click', on));
    });
    btns.forEach((b) => (b.disabled = true));
    if (!ok) { judge.textContent = LANG === 'th' ? 'โน้ตผิด!' : 'Wrong note!'; judge.className = 'mgjudge ms'; mgTone(196, 0.4, 0.12); await mgSleep(700); break; }
    done++; judge.textContent = LANG === 'th' ? 'ถูกต้อง!' : 'Correct!'; judge.className = 'mgjudge pf'; await mgSleep(500);
  }
  return done / LENGTHS.length;
}

async function mgDraw(box) {
  const TRIES = 3; let total = 0;
  box.area.innerHTML = '<div class="mgdraw" tabindex="0"><b class="mgsig">…</b></div><p class="mgjudge"></p>';
  const pad = box.area.querySelector('.mgdraw'), sig = box.area.querySelector('.mgsig'), judge = box.area.querySelector('.mgjudge');
  await mgWaitStart(box);
  for (let n = 0; n < TRIES; n++) {
    sig.textContent = LANG === 'th' ? 'รอ…' : 'Wait…'; pad.className = 'mgdraw';
    let rang = 0;
    const result = await new Promise((res) => {
      const wait = 1200 + Math.random() * 2000;
      const timer = setTimeout(() => { rang = performance.now(); sig.textContent = LANG === 'th' ? 'ดัง!' : 'RING!'; pad.className = 'mgdraw go'; mgTone(1047, 0.5, 0.2); }, wait);
      const hit = (e) => { if (e.type === 'keydown' && !(e.code === 'Space' || e.key === 'Enter')) return; e.preventDefault(); off(); if (!rang) { clearTimeout(timer); return res(-1); } res(performance.now() - rang); };
      const off = () => { pad.removeEventListener('pointerdown', hit); document.removeEventListener('keydown', hit); };
      pad.addEventListener('pointerdown', hit); document.addEventListener('keydown', hit);
    });
    const val = result < 0 ? 0 : result < 280 ? 1 : result < 400 ? 0.7 : result < 600 ? 0.4 : 0.15;
    total += val;
    judge.textContent = result < 0 ? (LANG === 'th' ? 'เร็วไป! ฟาวล์' : 'Too soon! Foul') : `${Math.round(result)} ms · ${val === 1 ? (LANG === 'th' ? 'สุดยอด!' : 'Lightning!') : val >= 0.7 ? (LANG === 'th' ? 'เร็ว!' : 'Quick!') : val >= 0.4 ? (LANG === 'th' ? 'พอใช้' : 'Not bad') : (LANG === 'th' ? 'ช้าไป' : 'Too slow')}`;
    judge.className = 'mgjudge ' + (val >= 0.7 ? 'pf' : val > 0 ? 'gd' : 'ms');
    await mgSleep(900);
  }
  return total / TRIES;
}

// plays one act on this screen; returns a score from 0 to 1
async function playMinigame(kind) {
  if (!MG[kind]) kind = 'rhythm';
  const box = mgBox(kind);
  let score = 0;
  try { score = await ({ rhythm: mgRhythm, memory: mgMemory, draw: mgDraw })[kind](box); } catch { score = 0; }
  box.close();
  return Math.max(0, Math.min(1, +score || 0));
}
const mgReward = (score) => ({ coins: Math.round((score * 120) / 10) * 10, toll: score >= 0.99 ? 5 : 0, exp: Math.round(10 + score * 10) });
document.head.insertAdjacentHTML('beforeend', `<style>
.mgveil .mgbox { width: min(520px, 100%); text-align: center; }
.mgbox .mghow { color: #c9d6ff; font-size: 14px; }
.mgbox .mgarea { margin: 12px 0; min-height: 230px; display: grid; place-items: center; gap: 10px; user-select: none; touch-action: manipulation; }
.mgbox .mgfoot .mgstart { min-width: 200px; }
.mgrh { position: relative; width: 220px; height: 220px; cursor: pointer; }
.mgrh .mgbell { position: absolute; left: 50%; top: 50%; translate: -50% -50%; font-size: 56px; filter: drop-shadow(0 0 12px rgba(248,200,64,.6)); }
.mgrh .mgring { position: absolute; left: 50%; top: 50%; width: 92px; height: 92px; border: 5px solid #f8c840; border-radius: 50%; transform: translate(-50%, -50%) scale(3.4); opacity: .3; box-shadow: 0 0 0 3px #05060c; pointer-events: none; }
.mgrh .mgjudge { position: absolute; left: 0; right: 0; bottom: -6px; margin: 0; }
.mgjudge { font-family: "Press Start 2P", monospace; font-size: 13px; min-height: 1.4em; color: #fff4dc; margin: 0; }
.mgjudge.pf { color: #8cf07a; } .mgjudge.gd { color: #f8c840; } .mgjudge.ms { color: #ff9c86; }
.mgscore { font-family: "Press Start 2P", monospace; font-size: 11px; color: #b8c4ea; margin: 0; }
.mgmem { display: grid; grid-template-columns: repeat(2, 96px); gap: 14px; }
.mgchime { width: 96px; height: 96px; font-size: 40px; background: color-mix(in srgb, var(--c) 35%, #0c143a); border: 4px solid var(--c); box-shadow: 4px 4px 0 #05060c; cursor: pointer; filter: saturate(.7) brightness(.8); }
.mgchime.lit { filter: none; background: var(--c); transform: translate(2px, 2px); box-shadow: 2px 2px 0 #05060c, 0 0 24px var(--c); }
.mgchime:disabled { cursor: default; }
.mgdraw { width: 260px; height: 170px; display: grid; place-items: center; background: #0a1030; border: 4px solid #4a5ab0; box-shadow: 4px 4px 0 #05060c; cursor: pointer; outline: none; }
.mgdraw.go { background: #f8c840; border-color: #fff4dc; }
.mgdraw .mgsig { font-family: "Press Start 2P", monospace; font-size: 26px; color: #fff4dc; }
.mgdraw.go .mgsig { color: #05060c; }
@media (prefers-reduced-motion: reduce) { .mgrh .mgring { transition: none; } }
</style>`);
'''

# 1. the mini-games, just before the Stage space
a = "async function stage(p) {"
assert s.count(a) == 1
s = s.replace(a, block + a, 1)

# 2. the Stage: perform tonight's act (new), or the old wager bout, or walk past
old_start = s.index("async function stage(p) {")
old_end = s.index("async function town(p, i) {", old_start)
new_stage = r'''async function stage(p) {
  const kinds = Object.keys(MG); const kind = kinds[(S.round + p.node) % kinds.length], act = MG[kind];
  if (!p.human) {
    // AI rivals: a middling performance (posture B: 0.35-0.85)
    const r = mgReward(0.35 + Math.random() * 0.5);
    gainBronze(p, r.coins, `Stage act: ${act.en}`); return;
  }
  const bet = 50;
  const choice = await ask({ kicker: LANG === 'th' ? 'เวที' : 'The Stage', title: LANG === 'th' ? `การแสดงคืนนี้: ${act.icon} ${act.th}` : `Tonight's act: ${act.icon} ${act.en}`,
    body: `<p>${esc(mgT(act.how))}</p><p class="hint">${LANG === 'th' ? `ได้สูงสุด ${coins.text(120)} ตามคะแนน การแสดงที่สมบูรณ์แบบได้สติ +5` : `Earn up to ${coins.text(120)} by your score. A perfect show also gives +5 Toll.`}</p>`,
    choices: [
      { label: LANG === 'th' ? `${act.icon} ขึ้นแสดง` : `${act.icon} Perform`, sub: LANG === 'th' ? 'เล่นมินิเกมสั้นๆ ไม่มีค่าเข้า' : 'A quick mini-game. Free to enter.', value: 'act', primary: true },
      { label: LANG === 'th' ? `ท้าแชมป์เวที (${coins.text(bet)})` : `Challenge the champion (${coins.text(bet)})`, sub: LANG === 'th' ? 'วางเดิมพันแล้วต่อสู้ ชนะได้สองเท่า' : 'Wager and fight. Win and take double.', value: 'bout', disabled: p.bronze < bet },
      { label: LANG === 'th' ? 'เดินผ่านไป' : 'Walk past', value: null },
    ] });
  if (!choice) return;
  if (choice === 'act') {
    let score;
    if (remoteOf(ACTOR)) { setActions(`<p class="hint">${esc(p.name)} ${LANG === 'th' ? 'กำลังแสดงบนเวที…' : 'is performing on the Stage…'}</p>`); score = Math.max(0, Math.min(1, +(await rpc(ACTOR, 'minigame', { kind }, () => 0)) || 0)); }
    else score = await playMinigame(kind);
    const r = mgReward(score);
    if (r.coins) gainBronze(p, r.coins, `Stage act: ${act.en}`);
    if (r.toll) changeToll(p, r.toll, 'a standing ovation');
    gainExp(p, r.exp, Math.round(r.exp * 0.6));
    log(`<b>${esc(p.name)}</b> performs ${act.en} on the Stage: ${Math.round(score * 100)}%.`);
    const stars = score >= 0.99 ? '⭐⭐⭐' : score >= 0.6 ? '⭐⭐' : score > 0.2 ? '⭐' : '';
    if (score >= 0.6) Bell.win();
    await tell(LANG === 'th' ? `คะแนน ${Math.round(score * 100)}% ${stars}` : `Score ${Math.round(score * 100)}% ${stars}`,
      `${r.coins ? (LANG === 'th' ? `ผู้ชมโยนเหรียญให้ ${coins.text(r.coins)}` : `The crowd throws you ${coins.text(r.coins)}.`) : (LANG === 'th' ? 'ผู้ชมเงียบกริบ…' : 'The crowd is silent…')}${r.toll ? (LANG === 'th' ? ' ปรบมือยืนให้! สติ +5' : ' A standing ovation! Toll +5.') : ''}`, LANG === 'th' ? 'เวที' : 'The Stage');
    await allocate(p); await maybeJobChange(p);
    return;
  }
  spend(p, bet);
  const foe = { ...monsterFor(0), name: 'Stage Champion', coin: [bet * 2, bet * 2] };
  const r = await battle(p, foe);
  if (r === 'win') { gainBronze(p, bet * 2, 'Stage purse'); gainExp(p, 20, 12); await allocate(p); await maybeJobChange(p); } else if (r !== 'fled') knockout(p);
}
'''
s = s[:old_start] + new_stage + s[old_end:]

# 3. online players: the host asks their screen to play the act
a = "    if (d.kind === 'scene') { await scene(a.cards); return reply(true); }"
assert s.count(a) == 1
s = s.replace(a, a + "\n    if (d.kind === 'minigame') return reply(await playMinigame(a.kind));", 1)

open(f, 'w', encoding='utf8', newline='').write(s)
print('stage mini-games applied')
