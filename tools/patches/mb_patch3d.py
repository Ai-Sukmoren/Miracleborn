import sys
p = sys.argv[1]
d3 = open(sys.argv[2], encoding='utf-8').read()
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


# three.js before the game script
rep("""<div id="layer"></div>

<script>""", """<div id="layer"></div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>""")
# 3D container
rep("""<section class="boardwrap"><svg id="board" """, """<section class="boardwrap"><div id="board3d" hidden><p class="boardhint">Drag to turn the board · scroll to zoom</p></div><svg id="board" """)
rep("""#board { display: block;""", """#board3d { position: relative; width: 100%; }
#board3d canvas { display: block; touch-action: pan-y; cursor: grab; }
#board3d canvas:active { cursor: grabbing; }
.boardhint { position: absolute; left: 14px; bottom: 10px; margin: 0; font-size: 11.5px; letter-spacing: .08em; color: #8a83ad; pointer-events: none; z-index: 1; }
#board { display: block;""")
# insert the 3D module after choosePath
rep("""function choosePath(options) {""", d3 + """
function choosePath(options) {""")
# route board calls to 3D when available
rep("""function drawBoard(pickable = []) {
  svg.textContent = '';""", """function drawBoard(pickable = []) {
  if (B3) return B3.sync(pickable);
  svg.textContent = '';""")
rep("""function hopToken(p) {
  const i = S.players.indexOf(p);""", """function hopToken(p) {
  const i = S.players.indexOf(p);
  if (B3) { B3.hop(i); if (p.human) Bell.step(); return; }""")
rep("""function ripple(id, color = '#d1a94e', big = false) {
  if (REDUCED) return;""", """function ripple(id, color = '#d1a94e', big = false) {
  if (REDUCED) return;
  if (B3) return B3.ripple(id, color, big);""")
rep("""function nodeScreen(id) { const n""", """function nodeScreen(id) { if (B3) return B3.screen(id); const n""")
# camera fly-in when a new game starts
rep("""  if (!choice.skip) await opening();""", """  if (!choice.skip) await opening();
  if (B3 && !REDUCED) { B3.flyIn(); await sleep(1800); }""")

# ---------------- town investment (town management; numbers provisional)
rep("""  inventoryCap: 8,""", """  inventoryCap: 8,
  invest: { price: 120, maxLevel: 3 }, // town management: raise a town you own (income x level)""")
rep("""towns: TOWN_INFO.map((t, i) => ({ occupant: null, owner: null })),""", """towns: TOWN_INFO.map((t, i) => ({ occupant: null, owner: null, level: 1 })),""")
rep("""S.towns.forEach((t, i) => { if (t.owner != null) S.players[t.owner].bronze += PROVISIONAL.townIncome; });""",
    """S.towns.forEach((t, i) => { if (t.owner != null) S.players[t.owner].bronze += PROVISIONAL.townIncome * (t.level || 1); });""")
rep("""  wiped.forEach((t) => (t.owner = null));""", """  wiped.forEach((t) => { t.owner = null; t.level = 1; });""")
rep("""  if (t.owner === pi) { const h = heal(p, p.maxHp * 0.2); log(`<b>${esc(p.name)}</b> rests in their own town (+${h} HP).`); return; }""",
    """  if (t.owner === pi) {
    const h = heal(p, p.maxHp * 0.2);
    log(`<b>${esc(p.name)}</b> rests in their own town (+${h} HP).`);
    const lv = t.level || 1, inv = PROVISIONAL.invest;
    if (lv >= inv.maxLevel) return;
    let go = false;
    if (p.human) go = await ask({ kicker: TOWN_INFO[i].label, title: 'Your town', body: `<p>You rest here (+${h} HP). Level ${lv}: it pays ${coins.text(PROVISIONAL.townIncome * lv)} each round. <span class="tag prov">provisional</span></p>`,
      choices: [{ label: `Rebuild to level ${lv + 1} · ${coins.text(inv.price)}`, sub: `Income becomes ${coins.text(PROVISIONAL.townIncome * (lv + 1))} a round.`, value: true, primary: true, disabled: p.bronze < inv.price }, { label: 'Move on', value: false }] });
    else go = p.bronze > 420;
    if (go && spend(p, inv.price)) { t.level = lv + 1; log(`<b>${esc(p.name)}</b> rebuilds ${TOWN_INFO[i].label} to level ${t.level}.`); drawBoard(); ripple(townNode(i).id, p.color, true); if (p.human) Bell.win(); }
    return;
  }""")
rep("""    <div><b>${esc(p.name)}</b> <small>${JOBS[p.job].name}""", """    <div><b>${esc(p.name)}</b> <small>${JOBS[p.job].name}""")
rep("""      <li>Raid counts as a Cadenza win:""", """      <li>Town management: rebuild a town you own (up to level ${PROVISIONAL.invest.maxLevel}, ${coins.text(PROVISIONAL.invest.price)} a level) to raise its income.</li>
      <li>Raid counts as a Cadenza win:""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
