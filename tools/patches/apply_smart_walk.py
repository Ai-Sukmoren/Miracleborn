# Smart walk: an option next to "Roll and move". Tap 🧭, tap a place on the map, and every fork on the way is
# chosen automatically along the shortest road (the die still decides how far you go). Works for local and online players.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'SMART_WALK' in s:
    raise SystemExit('already applied')

code = r'''
// ---------------------------------------------------------------- smart walk (an option): pick a destination, forks choose themselves
const SMART_WALK = { dest: null, picking: false };
const SMART_TYPES = new Set(['town', 'capital', 'oasis', 'item', 'equip', 'magic', 'hotel', 'stage', 'roulette', 'chaos']);
const placeName = (id) => { const n = S.nodes[id]; if (!n) return ''; return n.type === 'town' ? TOWN_INFO[n.town].label : n.type === 'capital' ? 'Crownhold' : SPACE_NAME[n.type] || n.type; };
function smartRow() {
  const th = LANG === 'th';
  if (SMART_WALK.dest != null && S.nodes[SMART_WALK.dest]) return `<div class="smartrow" id="smartRow"><span>🧭 ${th ? 'กำลังไป' : 'Heading to'} <b>${esc(placeName(SMART_WALK.dest))}</b></span><button type="button" class="smartbtn" id="smartPick">${th ? 'เปลี่ยน' : 'Change'}</button><button type="button" class="smartbtn" id="smartClear" aria-label="${th ? 'เลิกเดินอัตโนมัติ' : 'Stop smart walk'}">✕</button></div>`;
  return `<div class="smartrow" id="smartRow"><button type="button" class="smartbtn wide" id="smartPick">🧭 ${th ? 'เดินอัตโนมัติ: เลือกที่หมายบนแผนที่' : 'Smart walk: pick where to go'}</button></div>`;
}
function refreshSmartRow() { const r = document.getElementById('smartRow'); if (r) r.outerHTML = smartRow(); }
async function pickDestination() {
  if (SMART_WALK.picking || pickResolve) return;
  const me0 = S.players.find((q) => isMe(q)) || S.players[0];
  const list = S.nodes.filter((n) => SMART_TYPES.has(n.type) && n.id !== me0.node).map((n) => n.id);
  SMART_WALK.picking = true;
  toastMsg(LANG === 'th' ? '🧭 แตะสถานที่บนแผนที่ที่อยากไป' : '🧭 Tap the place on the map you want to go to', 'turnmsg');
  const id = await new Promise((res) => { PICKING = list; pickResolve = (x) => { pickResolve = null; PICKING = null; drawBoard(); res(x); }; drawBoard(list); SMART_WALK.cancel = () => { if (pickResolve) pickResolve(null); }; });
  SMART_WALK.picking = false; SMART_WALK.cancel = null;
  if (id != null) { SMART_WALK.dest = id; Bell.coin(); ripple(id, '#f8c840', true); }
  refreshSmartRow();
}
document.getElementById('actions').addEventListener('click', (e) => {
  if (e.target.closest('#smartPick')) { if (SMART_WALK.picking) SMART_WALK.cancel && SMART_WALK.cancel(); else pickDestination(); }
  if (e.target.closest('#smartClear')) { SMART_WALK.dest = null; refreshSmartRow(); }
});
document.head.insertAdjacentHTML('beforeend', `<style>
.smartrow { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px; margin-top: 8px; font-size: 14px; }
.smartrow b { color: var(--px-gold, #f8c840); }
.smartbtn { padding: 7px 10px; background: var(--px-navy, #142050); color: #fff4dc; border: 3px solid #4a5ab0; box-shadow: 3px 3px 0 #05060c; font: inherit; font-size: 13px; cursor: pointer; }
.smartbtn:hover { border-color: var(--px-gold, #f8c840); }
.smartbtn.wide { width: 100%; }
</style>`);
'''

# 1. the feature itself, after choosePath
a = "// ---------------------------------------------------------------- rendering: side panel\n"
assert s.count(a) == 1
s = s.replace(a, code + "\n" + a, 1)

# 2. forks choose themselves while a destination is set
a = "  tip('fork');\n  return new Promise((res) => { PICKING = options;"
assert s.count(a) == 1
s = s.replace(a, """  if (SMART_WALK.dest != null && S.nodes[SMART_WALK.dest]) {
    const d = bfs(S.nodes, SMART_WALK.dest);
    const best = options.reduce((x, y) => (d[y] < d[x] ? y : x), options[0]);
    if (best === SMART_WALK.dest) SMART_WALK.dest = null; // arrived
    setActions(`<p class="hint">🧭 ${LANG === 'th' ? 'ทางแยก: เลือกทางให้อัตโนมัติ' : 'A fork: smart walk picks the road'}</p>`);
    return sleep(260).then(() => best);
  }
""" + a, 1)

# 3. the option sits under every "Roll and move" button (local turn and online player's turn)
old = """setActions(`<button class="cta" id="rollBtn" type="button">Roll and move</button><p class="hint">${hintText()}</p>`);"""
n = s.count(old)
assert n == 2, n
s = s.replace(old, """{ const me1 = S.players.find((q) => isMe(q)); if (me1 && SMART_WALK.dest === me1.node) SMART_WALK.dest = null; }
      setActions(`<button class="cta" id="rollBtn" type="button">Roll and move</button>${smartRow()}<p class="hint">${hintText()}</p>`);""")

open(f, 'w', encoding='utf8', newline='').write(s)
print('smart walk applied')
