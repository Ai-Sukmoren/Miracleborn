import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


# ---------------- CSS
rep("@media (prefers-reduced-motion: reduce) { .quake,", """/* dice */
.dicebox { position: fixed; inset: 0; z-index: 55; display: grid; place-items: center; pointer-events: none; }
.dicebox .tray { display: flex; flex-direction: column; align-items: center; gap: 18px; padding: 30px 40px 20px; border-radius: 26px; background: radial-gradient(circle at 50% 40%, rgba(43,37,80,.94), rgba(14,12,29,.94)); border: 1px solid var(--line); box-shadow: 0 30px 80px -20px #000; animation: rise .25s ease both; }
.dicebox .dice { display: flex; gap: 34px; perspective: 600px; padding-top: 10px; }
.die { width: 74px; height: 74px; position: relative; transform-style: preserve-3d; transition: transform 1.05s cubic-bezier(.15,.75,.25,1.05); }
.die.small { width: 52px; height: 52px; }
.die .f { position: absolute; inset: 0; border-radius: 14px; background: radial-gradient(circle at 35% 30%, #fffaf0, #e9dfc9 70%, #cdbf9f); border: 1px solid #b9a77f; display: grid; grid-template: repeat(3, 1fr) / repeat(3, 1fr); padding: 12%; backface-visibility: hidden; }
.die .f i { width: 62%; aspect-ratio: 1; border-radius: 50%; background: #2a2150; place-self: center; box-shadow: inset 0 2px 2px rgba(0,0,0,.4); }
.die .f.one i { background: var(--lotus); width: 78%; }
.die.big-hop { animation: diehop 1.05s cubic-bezier(.3,.6,.4,1); }
@keyframes diehop { 0% { translate: 0 -120px; } 35% { translate: 0 0; } 52% { translate: 0 -38px; } 70% { translate: 0 0; } 82% { translate: 0 -10px; } 100% { translate: 0 0; } }
.dicebox .result { font: 30px var(--display); color: var(--brass); min-height: 38px; opacity: 0; transform: scale(.6); transition: .3s cubic-bezier(.2,1.6,.4,1); }
.dicebox .result.on { opacity: 1; transform: none; }
.dicebox .label { font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: var(--mute); }
/* banners, floats and board effects */
.banner { position: fixed; left: 50%; top: 16%; z-index: 54; translate: -50% 0; padding: 10px 26px; border-radius: 99px; font: 22px var(--display); letter-spacing: .04em; color: var(--night); pointer-events: none; animation: banner 1.1s cubic-bezier(.2,.9,.3,1) both; box-shadow: 0 16px 40px -14px #000; white-space: nowrap; }
@keyframes banner { 0% { opacity: 0; transform: translateX(-60px) skewX(-8deg); } 18% { opacity: 1; transform: none; } 78% { opacity: 1; transform: none; } 100% { opacity: 0; transform: translateX(60px); } }
.float { position: fixed; z-index: 70; pointer-events: none; font: 700 20px var(--mono); text-shadow: 0 2px 8px rgba(0,0,0,.7); animation: floatup 1.1s ease-out both; white-space: nowrap; }
@keyframes floatup { 0% { opacity: 0; transform: translate(-50%, 6px) scale(.7); } 15% { opacity: 1; transform: translate(-50%, -8px) scale(1.15); } 100% { opacity: 0; transform: translate(-50%, -54px) scale(1); } }
.tokhop { animation: tokhop .26s ease-out; }
@keyframes tokhop { 50% { transform: translateY(-16px) scale(1.12); } }
.ripple { transform-box: fill-box; transform-origin: center; animation: ripple 1s ease-out both; }
@keyframes ripple { from { transform: scale(.4); opacity: .95; } to { transform: scale(3.2); opacity: 0; } }
.lunge-r { animation: lunger .32s ease; } .lunge-l { animation: lungel .32s ease; }
@keyframes lunger { 45% { transform: translateX(26px) scale(1.06); } }
@keyframes lungel { 45% { transform: translateX(-26px) scale(1.06); } }
.flashhit svg { animation: flashhit .35s; }
@keyframes flashhit { 30% { filter: brightness(2.2) saturate(.3); } }
.glowheal svg { animation: glowheal .6s; }
@keyframes glowheal { 40% { filter: drop-shadow(0 0 12px #8fd48a) brightness(1.3); } }
.ko svg { transition: transform .6s, opacity .6s; transform: rotate(-14deg) translateY(10px); opacity: .45; }
.levelup { position: fixed; inset: 0; z-index: 53; pointer-events: none; display: grid; place-items: center; }
.levelup b { font: 46px var(--display); color: var(--brass); text-shadow: 0 0 30px rgba(209,169,78,.6); animation: lvl 1.4s cubic-bezier(.2,1.4,.4,1) both; }
@keyframes lvl { 0% { opacity: 0; transform: scale(.4); } 25% { opacity: 1; transform: scale(1.1); } 75% { opacity: 1; transform: scale(1); } 100% { opacity: 0; transform: translateY(-30px); } }
@media (prefers-reduced-motion: reduce) { .die, .die.big-hop, .banner, .float, .tokhop, .ripple, .lunge-r, .lunge-l, .levelup b { animation: none !important; transition: none !important; } }
@media (prefers-reduced-motion: reduce) { .quake,""")

# ---------------- motion helpers
rep("const sleep = (ms) => new Promise((r) => setTimeout(r, ms));", """const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const FACE = { 1: [0, 0], 2: [0, -90], 3: [-90, 0], 4: [90, 0], 5: [0, 90], 6: [0, 180] };
const PIPS = { 1: [5], 2: [1, 9], 3: [1, 5, 9], 4: [1, 3, 7, 9], 5: [1, 3, 5, 7, 9], 6: [1, 3, 4, 6, 7, 9] };
function dieHtml(cls) {
  const face = (n, tf) => `<div class="f${n === 1 ? ' one' : ''}" style="transform:${tf}">${Array.from({ length: 9 }, (_, k) => (PIPS[n].includes(k + 1) ? '<i></i>' : '<span></span>')).join('')}</div>`;
  return `<div class="die ${cls}">${face(1, 'translateZ(var(--h))')}${face(2, 'rotateY(90deg) translateZ(var(--h))')}${face(3, 'rotateX(90deg) translateZ(var(--h))')}${face(4, 'rotateX(-90deg) translateZ(var(--h))')}${face(5, 'rotateY(-90deg) translateZ(var(--h))')}${face(6, 'rotateY(180deg) translateZ(var(--h))')}</div>`;
}
// Tumbles one or two dice onto a tray and lands them on the given values.
async function showDice(values, who, quick = false) {
  const box = document.createElement('div');
  box.className = 'dicebox';
  box.innerHTML = `<div class="tray"><div class="label">${esc(who)}</div><div class="dice">${values.map(() => dieHtml(quick ? 'small' : '')).join('')}</div><div class="result"></div></div>`;
  layer.appendChild(box);
  const dice = [...box.querySelectorAll('.die')];
  dice.forEach((d) => { d.style.setProperty('--h', `${(quick ? 52 : 74) / 2}px`); d.style.transition = 'none'; d.style.transform = `rotateX(${ri(0, 3) * 90 + 45}deg) rotateY(${ri(0, 3) * 90 + 30}deg)`; });
  Bell.rattle(quick ? 4 : 7);
  await sleep(40);
  dice.forEach((d, i) => {
    const [x, y] = FACE[values[i]];
    const spin = REDUCED ? 0 : 720 + ri(0, 1) * 360;
    d.style.transition = '';
    if (!REDUCED) d.classList.add('big-hop');
    d.style.transform = `rotateX(${x + spin}deg) rotateY(${y + spin}deg)`;
  });
  await sleep(REDUCED ? 150 : quick ? 750 : 1100);
  const r = box.querySelector('.result');
  r.textContent = values.length > 1 ? values.join(' · ') : values[0];
  r.classList.add('on');
  Bell.land();
  await sleep(quick ? 450 : 700);
  box.remove();
}
function banner(text, color) {
  if (REDUCED) return;
  const b = document.createElement('div');
  b.className = 'banner';
  b.style.background = color;
  b.textContent = text;
  layer.appendChild(b);
  setTimeout(() => b.remove(), 1150);
}
// a number or word that rises and fades over a spot on the screen
function floatAt(x, y, text, color = '#f2ebdd') {
  if (REDUCED) return;
  const f = document.createElement('div');
  f.className = 'float';
  f.style.left = `${x}px`; f.style.top = `${y}px`; f.style.color = color;
  f.textContent = text;
  document.body.appendChild(f);
  setTimeout(() => f.remove(), 1150);
}
function floatOver(elm, text, color) { if (!elm) return; const r = elm.getBoundingClientRect(); floatAt(r.left + r.width / 2, r.top + r.height * 0.3, text, color); }
function levelUp(text) {
  if (REDUCED) return;
  const l = document.createElement('div');
  l.className = 'levelup';
  l.innerHTML = `<b>${esc(text)}</b>`;
  layer.appendChild(l);
  setTimeout(() => l.remove(), 1450);
}
// screen position of a board node
function nodeScreen(id) { const n = S.nodes[id]; const r = svg.getBoundingClientRect(); return { x: r.left + (n.x / 1000) * r.width, y: r.top + (n.y / 1000) * r.height }; }
function ripple(id, color = '#d1a94e', big = false) {
  if (REDUCED) return;
  const n = S.nodes[id];
  const c = el('circle', { cx: n.x, cy: n.y, r: big ? 40 : 22, fill: 'none', stroke: color, 'stroke-width': big ? 5 : 3, class: 'ripple' }, svg);
  setTimeout(() => c.remove(), 1000);
}""")

# ---------------- sound
rep("    ti: () => strike(note(11), { dur: 3.5, vol: 0.16 }),", """    ti: () => strike(note(11), { dur: 3.5, vol: 0.16 }),
    rattle: (n) => { for (let i = 0; i < n; i++) setTimeout(() => strike(note(30 + ri(0, 6)), { dur: 0.08, vol: 0.05, crack: true }), i * 85); },
    land: () => strike(note(19), { dur: 0.9, vol: 0.1 }),
    step: () => strike(note(24 + ri(0, 2)), { dur: 0.15, vol: 0.03 }),""")

# ---------------- tokens
rep("""    const gg = el('g', { class: 'tokg', transform: `translate(${n.x + off} ${n.y - (n.type === 'town' || n.type === 'capital' ? 0 : 0)})` }, tg);""",
    """    const gg = el('g', { class: 'tokg', 'data-p': i }, tg);
    gg.style.transform = `translate(${n.x + off}px, ${n.y}px)`;
    const body = el('g', { class: 'tokbody' }, gg);""")
rep("""'stroke-dasharray': p.fallen ? '3 3' : '' }, gg);""", """'stroke-dasharray': p.fallen ? '3 3' : '' }, body);""")
rep("""fill: p.fallen ? p.color : '#0e0c1d', 'font-family': 'IBM Plex Mono, monospace' }, gg).textContent = p.name[0];""",
    """fill: p.fallen ? p.color : '#0e0c1d', 'font-family': 'IBM Plex Mono, monospace' }, body).textContent = p.name[0];""")
rep(""".tokg { transition: transform 0.28s cubic-bezier(.3,.8,.4,1); }""", """.tokg { transition: transform 0.26s cubic-bezier(.3,.8,.4,1); }
.tokbody { transform-box: fill-box; transform-origin: center; }""")
rep("""    p.prev = p.node;
    p.node = nxt;
    drawBoard();
    await sleep(p.human ? 230 : 140);""", """    p.prev = p.node;
    p.node = nxt;
    hopToken(p);
    await sleep(p.human ? 280 : 180);""")
rep("""async function move(p, steps) {""", """// slide the token one space with a little hop and a soft tick
function hopToken(p) {
  const i = S.players.indexOf(p);
  const g = svg.querySelector(`.tokg[data-p="${i}"]`);
  if (!g) return drawBoard();
  const n = nodeOf(p);
  g.parentNode.appendChild(g);
  g.style.transform = `translate(${n.x}px, ${n.y}px)`;
  const b = g.querySelector('.tokbody');
  b.classList.remove('tokhop'); void b.getBoundingClientRect(); b.classList.add('tokhop');
  if (p.human) Bell.step();
}
async function move(p, steps) {""")
rep("""    const steps = await rollMove(p);
    await move(p, steps);
    await resolveSpace(p);""", """    const steps = await rollMove(p);
    await move(p, steps);
    drawBoard();
    ripple(p.node, p.color);
    await sleep(p.human ? 260 : 120);
    await resolveSpace(p);""")

# ---------------- dice in rollMove
rep("""    if (mode === 'crystal') { takeItem(p, 'crystal'); steps = 6; }
    else if (mode === 'spinner') { takeItem(p, 'spinner'); const a = ri(1, PROVISIONAL.die), b = ri(1, PROVISIONAL.die); steps = await ask({ kicker: '2 Spinner', title: 'Pick a result', choices: [{ label: `${a}`, value: a, primary: true }, { label: `${b}`, value: b }] }); }
    else steps = ri(1, PROVISIONAL.die);
  } else steps = ri(1, PROVISIONAL.die);""", """    if (mode === 'crystal') { takeItem(p, 'crystal'); steps = 6; banner('6 Crystal · move six', '#8fd6ea'); await sleep(600); }
    else if (mode === 'spinner') { takeItem(p, 'spinner'); const a = ri(1, PROVISIONAL.die), b = ri(1, PROVISIONAL.die); await showDice([a, b], '2 Spinner'); steps = await ask({ kicker: '2 Spinner', title: 'Pick a result', choices: [{ label: `${a}`, value: a, primary: true }, { label: `${b}`, value: b }] }); }
    else { steps = ri(1, PROVISIONAL.die); await showDice([steps], `${p.name} rolls`); }
  } else { steps = ri(1, PROVISIONAL.die); await showDice([steps], `${p.name} rolls`, true); }""")

# ---------------- turn banner
rep("""  const p = cur();
  busy = true;
  renderAll();
  beginTurnEffects(p);""", """  const p = cur();
  busy = true;
  renderAll();
  banner(p.human ? 'Your turn' : `${p.name}'s turn`, p.color);
  await sleep(p.human ? 350 : 700);
  beginTurnEffects(p);""")

# ---------------- coins, levels, Toll floats
rep("""function gainBronze(p, n, why) { p.bronze += n; if (p.human && n > 0) Bell.coin();""",
    """function gainBronze(p, n, why) { p.bronze += n; if (p.human && n) { if (n > 0) Bell.coin(); floatOver(document.querySelector('#sheet .money'), `${n > 0 ? '+' : '−'}${coins.text(Math.abs(n))}`, n > 0 ? '#e8c46d' : '#e0645a'); } if (!p.human && n > 0) { const r = nodeScreen(p.node); floatAt(r.x, r.y - 20, `+${coins.text(n)}`, '#e8c46d'); }""")
rep("""p.lv++; p.points += CONFIRMED.pointsPerLevel; log(""", """p.lv++; p.points += CONFIRMED.pointsPerLevel; if (p.human) { levelUp(`Base Lv ${p.lv}`); Bell.win(); } log(""")
rep("""p.jobLv++; log(`<b>${esc(p.name)}</b> reaches Job Lv ${p.jobLv}.`); }""", """p.jobLv++; if (p.human) levelUp(`Job Lv ${p.jobLv}`); log(`<b>${esc(p.name)}</b> reaches Job Lv ${p.jobLv}.`); }""")
rep("""  if (why && d) log(`<b>${esc(p.name)}</b> Toll ${d > 0 ? '+' : ''}${d} (${why}).`);""", """  if (why && d) log(`<b>${esc(p.name)}</b> Toll ${d > 0 ? '+' : ''}${d} (${why}).`);
  if (p.human && d) floatOver(document.querySelector('#sheet .track.toll'), `Toll ${d > 0 ? '+' : ''}${d}`, d > 0 ? '#8fd6ea' : '#f0b155');""")
rep("""  log(`<b>${esc(p.name)}</b> frees <b>${TOWN_INFO[i].label}</b>""", """  setTimeout(() => ripple(townNode(i).id, '#8fd6ea', true), 50);
  log(`<b>${esc(p.name)}</b> frees <b>${TOWN_INFO[i].label}</b>""")

# ---------------- battle effects
rep("""function resolveRound(a, aAct, b, bAct, out) {""", """let FX = []; // what happened this round, for the battle animation
function resolveRound(a, aAct, b, bAct, out) {
  FX = [];""")
rep("""if (sk.kind === 'mend') x.buffs.def = PROVISIONAL.buffTurns; out(""", """if (sk.kind === 'mend') x.buffs.def = PROVISIONAL.buffTurns; FX.push({ to: x, heal: h }); out(""")
rep("""      y.hp = Math.max(0, y.hp); x.hp = Math.max(0, x.hp - back);""", """      y.hp = Math.max(0, y.hp); x.hp = Math.max(0, x.hp - back);
      FX.push({ from: y, to: x, dmg: back, counter: true });""")
rep("""    y.hp = Math.max(0, y.hp - dmg);
    out(`${text}: ${dmg} damage""", """    y.hp = Math.max(0, y.hp - dmg);
    FX.push({ from: x, to: y, dmg, defended: ya === 'defend' });
    out(`${text}: ${dmg} damage""")
rep("""    let round = 0;
    let ended = false;
    const draw = () => {""", """    let round = 0;
    let ended = false;
    let prevA = p.hp, prevB = foe.hp;
    const draw = () => {""")
rep("""<i style="width:${(p.hp / p.maxHp) * 100}%"></i></div><small>HP ${p.hp}/${p.maxHp} · Toll ${p.toll}</small>""",
    """<i data-to="${(p.hp / p.maxHp) * 100}" style="width:${(prevA / p.maxHp) * 100}%"></i></div><small>HP ${p.hp}/${p.maxHp} · Toll ${p.toll}</small>""")
rep("""<i style="width:${(foe.hp / foe.maxHp) * 100}%"></i></div><small>HP ${foe.hp}/${foe.maxHp}</small>""",
    """<i data-to="${(foe.hp / foe.maxHp) * 100}" style="width:${(prevB / foe.maxHp) * 100}%"></i></div><small>HP ${foe.hp}/${foe.maxHp}</small>""")
rep("""      v.querySelectorAll('[data-a]').forEach((b) => b.addEventListener('click', () => act(b.dataset.a)));
    };""", """      v.querySelectorAll('[data-a]').forEach((b) => b.addEventListener('click', () => act(b.dataset.a)));
      requestAnimationFrame(() => requestAnimationFrame(() => v.querySelectorAll('[data-to]').forEach((i) => (i.style.width = `${i.dataset.to}%`))));
      prevA = p.hp; prevB = foe.hp;
      if (p.hp <= 0) v.querySelector('#fa')?.classList.add('ko');
      if (foe.hp <= 0) v.querySelector('#fb')?.classList.add('ko');
    };
    // play what happened: the attacker lunges, the target flashes, numbers rise
    const play = async (fx) => {
      if (REDUCED) return;
      const side = (who) => v.querySelector(who === p ? '#fa' : '#fb');
      for (const f of fx) {
        if (f.heal != null) { side(f.to)?.classList.add('glowheal'); floatOver(side(f.to), `+${f.heal}`, '#8fd48a'); await sleep(280); continue; }
        const from = side(f.from), to = side(f.to);
        if (from) { from.classList.remove('lunge-r', 'lunge-l'); void from.offsetWidth; from.classList.add(f.from === p ? 'lunge-r' : 'lunge-l'); }
        await sleep(150);
        if (to) { to.classList.remove('flashhit', 'hitshake'); void to.offsetWidth; to.classList.add('flashhit', 'hitshake'); }
        floatOver(to, `${f.counter ? 'Counter ' : ''}−${f.dmg}`, f.counter ? '#e892b6' : f.defended ? '#a69fc4' : '#ff7d70');
        await sleep(260);
      }
    };""")
rep("""      resolveRound(p, a, foe, ea, (t) => lines.push(t));
      Object.keys(p.buffs).forEach((k) => {});
      const fb = v.querySelector('#fb'); fb && fb.classList.add('hitshake');
      if (onRound && onRound(round)) { draw(); return finish('win'); }
      if (foe.hp <= 0) { draw(); return finish('win'); }
      if (p.hp <= 0) { draw(); return finish('lose'); }
      draw();
    };""", """      resolveRound(p, a, foe, ea, (t) => lines.push(t));
      const fx = FX.slice();
      v.querySelectorAll('[data-a]').forEach((b) => (b.disabled = true));
      play(fx).then(() => {
        if (onRound && onRound(round)) { draw(); return finish('win'); }
        if (foe.hp <= 0) { draw(); return finish('win'); }
        if (p.hp <= 0) { draw(); return finish('lose'); }
        draw();
      });
    };""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
