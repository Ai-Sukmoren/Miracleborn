# Show every hex a roll can end on: any path of exactly the roll (Water costs 2) that never steps on the same hex twice,
# not only the hexes whose shortest way is the roll. The token walks the path that leads to the hex you tap.
import shutil, os
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
P = 'index.html'
s = open(P, encoding='utf8').read()
assert 'ALL_WALKS' not in s and 'EXACT_MOVE' in s
shutil.copy(P, 'backups/index-before-all-walks.html')

def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)

rep("""// EXACT_MOVE: where a roll can end. You use every step; you stop short only on a villain or where the way on is blocked.
function hexStops(p, steps, cost) {
  const villain = new Set((S.roamers || []).filter((r) => !r.down).map((r) => r.node));
  const stops = [...cost.keys()].filter((id) => cost.get(id) === steps || villain.has(id)
    || !S.nodes[id].adj.some((m) => cost.get(m) === cost.get(id) + (TERRAIN[S.nodes[m].terrain].cost || 1)));
  return stops.length ? stops : [...cost.keys()];
}
async function hexMove(p, steps) {
  const { cost, from } = hexReach(p, steps);
  const opts = hexStops(p, steps, cost);""",
"""// EXACT_MOVE + ALL_WALKS: every hex a roll can end on. A walk uses every step and never steps on a hex twice; it may
// stop early only on a roaming villain. With no full walk at all (boxed in), the longest walks count.
// Returns Map(hex -> the path that gets there). Big rolls are capped by a search budget so a turn never stalls.
function hexWalks(p, steps) {
  const villain = new Set((S.roamers || []).filter((r) => !r.down).map((r) => r.node));
  const walks = new Map(), longest = new Map(), seen = new Set([p.node]), path = [];
  let best = 0, budget = 400000;
  const go = (id, used) => {
    if (--budget < 0) return;
    if (id !== p.node) {
      if (used === steps || villain.has(id)) { if (!walks.has(id)) walks.set(id, path.slice()); return; }
      if (used > best) { best = used; longest.clear(); }
      if (used === best && !longest.has(id)) longest.set(id, path.slice());
    }
    for (const m of S.nodes[id].adj) {
      const c = used + (TERRAIN[S.nodes[m].terrain].cost || 1);
      if (c > steps || seen.has(m) || S.nodes[m].terrain === 'deep') continue;
      seen.add(m); path.push(m); go(m, c); path.pop(); seen.delete(m);
    }
  };
  go(p.node, 0);
  if (budget < 0) for (const [id, c] of hexReach(p, steps).cost) if (c === steps && !walks.has(id)) { // huge roll: add the far ring
    const { from } = hexReach(p, steps), w = []; for (let k = id; k != null && k !== p.node; k = from.get(k)) w.unshift(k); walks.set(id, w);
  }
  return walks.size ? walks : longest;
}
const hexStops = (p, steps) => [...hexWalks(p, steps).keys()];
async function hexMove(p, steps) {
  const walks = hexWalks(p, steps), opts = [...walks.keys()];
  const cost = new Map(opts.map((id) => [id, walks.get(id).reduce((a, m) => a + (TERRAIN[S.nodes[m].terrain].cost || 1), 0)]));""")
rep("""  const path = [];
  for (let id = dest; id != null && id !== p.node; id = from.get(id)) path.unshift(id);
  for (const id of path)""", """  const path = walks.get(dest) || [];
  for (const id of path)""")

# rule check: every shown hex is reached by a full walk with no repeats, and closer hexes reached by turning are shown too
a0 = s.index("{ const st = hexStops(w, 3, hexReach(w, 3).cost);")
a1 = s.index("\n", a0)
s = s[:a0] + """{ const wk = hexWalks(w, 3), dd = bfs(t.nodes, w.node), cst = (pa) => pa.reduce((a, m) => a + (TERRAIN[t.nodes[m].terrain].cost || 1), 0);
      ok('Hex movement: every hex a full roll can end on is shown (no hex walked twice)', wk.size > 0 && [...wk].every(([id, pa]) => pa[pa.length - 1] === id && cst(pa) === 3 && new Set(pa).size === pa.length && !pa.includes(w.node) && pa.every((m, k) => t.nodes[k ? pa[k - 1] : w.node].adj.includes(m))) && [...wk.keys()].some((id) => dd[id] < 3)); }""" + s[a1:]

rep("(you stop short only when a villain or Deep Water is in the way)", "and may turn as you go, but never step on the same hex twice (only a roaming villain stops you early)")
rep("（只有被恶徒或深水挡住时才能提前停下）", "，途中可以转弯，但不能重复走同一格（只有游荡的恶徒会让你提前停下）")
rep("(หยุดก่อนได้เฉพาะเมื่อมีวายร้ายหรือน้ำลึกขวางทาง)", "เลี้ยวได้ระหว่างทาง แต่ห้ามเดินซ้ำช่องเดิม (มีแค่วายร้ายที่เดินเพ่นพ่านเท่านั้นที่ทำให้หยุดก่อน)")
open(P, 'w', encoding='utf8').write(s)

p = 'tools/tests/hexplay.cjs'; t = open(p, encoding='utf8').read()
a = "const {cost}=hexReach(p,steps);const stops=hexStops(p,steps,cost);const ok=PICKING.length===stops.length&&PICKING.every(id=>stops.includes(id))&&PICKING.filter(id=>cost.get(id)===steps).length>0;"
b = "const cost=new Map([...hexWalks(p,steps)].map(([id,pa])=>[id,pa.length]));const stops=hexStops(p,steps);const ok=PICKING.length===stops.length&&PICKING.every(id=>stops.includes(id));"
assert t.count(a) == 1; open(p, 'w', encoding='utf8').write(t.replace(a, b))
f = 'tools/patches/zh/zh_runtime.js'; z = open(f, encoding='utf8').read()
z = z.replace("（只有被恶徒或深水挡住时才能提前停下）", "，途中可以转弯，但不能重复走同一格（只有游荡的恶徒会让你提前停下）"); open(f, 'w', encoding='utf8').write(z)
print('ok')
