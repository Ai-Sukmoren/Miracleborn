import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---------------- roll button under the map
rep("""  <section class="boardwrap">""", """  <div class="leftcol">
  <section class="boardwrap">""")
rep("""  <aside class="side">
    <div class="sheet" id="sheet"></div>
    <div class="actions" id="actions"></div>""", """  <div class="actions" id="actions"></div>
  </div>
  <aside class="side">
    <div class="sheet" id="sheet"></div>""")
rep(""".side { display: grid; gap: 12px; min-width: 0; }""", """.side { display: grid; gap: 12px; min-width: 0; }
.leftcol { display: grid; gap: 12px; min-width: 0; align-content: start; }
.leftcol .actions .cta { width: 100%; font-size: 19px; padding: 16px; }
.leftcol .actions .hint { text-align: center; }""")

# ---------------- landing caption
rep("""@media (prefers-reduced-motion: reduce) { .cutin,""", """.landcap { position: fixed; z-index: 56; pointer-events: none; transform: translate(-50%, -100%); display: grid; justify-items: center; gap: 2px; animation: landcap 1.7s cubic-bezier(.2,1.4,.4,1) both; }
.landcap b { padding: 8px 18px 7px; border-radius: 999px; font: 800 19px/1 var(--display); letter-spacing: .04em; white-space: nowrap; color: #fff8ee; background: linear-gradient(180deg, rgba(40,10,24,.95), rgba(14,6,12,.95)); border: 2px solid var(--c); box-shadow: 0 0 22px -2px var(--c), 0 10px 24px -10px #000; text-shadow: 0 0 10px var(--c); }
.landcap small { font: 700 11px var(--body); letter-spacing: .14em; text-transform: uppercase; color: #ffe1ea; text-shadow: 0 1px 3px #000; }
.landcap::after { content: ""; width: 0; height: 0; border-left: 9px solid transparent; border-right: 9px solid transparent; border-top: 11px solid var(--c); filter: drop-shadow(0 0 6px var(--c)); }
.landcap.quick { animation-duration: 1.05s; }
@keyframes landcap { 0% { opacity: 0; transform: translate(-50%, -70%) scale(.4); } 14% { opacity: 1; transform: translate(-50%, -100%) scale(1.12); } 24% { transform: translate(-50%, -100%) scale(1); } 80% { opacity: 1; transform: translate(-50%, -100%); } 100% { opacity: 0; transform: translate(-50%, -135%); } }
@media (prefers-reduced-motion: reduce) { .landcap { animation: none; } }
@media (prefers-reduced-motion: reduce) { .cutin,""")
rep("""function banner(text, color) {""", """// a caption that pops up over the space a piece lands on, with a column of light on the 3D map
const SPACE_NAME = { battle: 'Battle!', event: 'Event', chest: 'Treasure Chest', trap: 'Trap!', stage: 'The Stage', item: 'Item Shop', equip: 'Equipment Shop', magic: 'Magic Shop', hotel: 'Hotel', chaos: 'Chaos Chest', roulette: 'Magic Roulette', capital: 'Crownhold' };
function landCaption(p) {
  const n = nodeOf(p);
  const name = n.type === 'town' ? TOWN_INFO[n.town].label : SPACE_NAME[n.type] || '';
  const color = n.type === 'town' ? (S.towns[n.town].occupant ? '#ff3d6e' : '#9fd6ff') : n.type === 'capital' ? '#e8c36a' : TYPE_STYLE[n.type]?.stroke || '#e8c36a';
  if (B3) B3.beam(n.id, color);
  if (REDUCED) return;
  const r = nodeScreen(n.id);
  const c = document.createElement('div');
  c.className = 'landcap' + (!p.human && FAST ? ' quick' : '');
  c.style.left = `${r.x}px`; c.style.top = `${r.y - 18}px`; c.style.setProperty('--c', color);
  c.innerHTML = `<b>${esc(name)}</b><small>${esc(p.human ? 'You landed' : `${p.name} landed`)}</small>`;
  document.body.appendChild(c);
  setTimeout(() => c.remove(), 1750);
}
function banner(text, color) {""")
rep("""    drawBoard();
    ripple(p.node, p.color);
    await sleep(p.human ? 120 : 30);
    await resolveSpace(p);""", """    drawBoard();
    ripple(p.node, p.color);
    landCaption(p);
    await sleep(p.human ? 650 : FAST ? 180 : 450);
    await resolveSpace(p);""")
# 3D light column
rep("""  function screen(id) {""", """  function beam(id, color) {
    const n = S.nodes[id];
    const y0 = Math.max(1, HN(n));
    const m = new T.Mesh(new T.CylinderGeometry(16, 22, 220, 24, 1, true), new T.MeshBasicMaterial({ color, transparent: true, opacity: 0.0, side: T.DoubleSide, blending: T.AdditiveBlending, depthWrite: false }));
    m.position.set(n.x - 500, y0 + 110, n.y - 500);
    built.root.add(m);
    let t = 0;
    fx.push((dt) => { t += dt; const k = t / 1.4; m.material.opacity = 0.5 * Math.sin(Math.min(1, k) * Math.PI); m.scale.set(1 + k * 0.4, 0.4 + Math.min(1, k * 3) * 0.6, 1 + k * 0.4); if (k >= 1) { built.root.remove(m); return false; } return true; });
  }
  function screen(id) {""")
rep("""  return { sync: (p) => sync(p), hop, ripple, screen, flyIn, rebuild: build };""", """  return { sync: (p) => sync(p), hop, ripple, screen, flyIn, rebuild: build, beam };""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
