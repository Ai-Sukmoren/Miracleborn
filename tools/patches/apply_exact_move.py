# Movement uses the whole roll: you stop on a hex exactly that many steps away (Water costs 2).
# You only stop short when blocked: a roaming villain stops you, and so do Deep Water, the board's edge
# or Water you can't afford with the steps left.
import shutil, os
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
P = 'index.html'
s = open(P, encoding='utf8').read()
assert 'EXACT_MOVE' not in s, 'already applied'
shutil.copy(P, 'backups/index-before-exact-move.html')

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

# ---- the rule
rep("""// Roll 1-6, then walk up to that many hexes in any of the six directions; the path may turn. Water costs 2, Deep Water
// is blocked, and a roaming villain can be stopped on but not walked through. Only the hex you stop on does anything.""",
"""// Roll 1-6, then walk exactly that many hexes; the path may turn. Water costs 2, Deep Water is blocked, and a roaming
// villain can be stopped on but not walked through. Only the hex you stop on does anything.""")
rep("""async function hexMove(p, steps) {
  const { cost, from } = hexReach(p, steps);
  const opts = [...cost.keys()];""",
"""// EXACT_MOVE: where a roll can end. You use every step; you stop short only on a villain or where the way on is blocked.
function hexStops(p, steps, cost) {
  const villain = new Set((S.roamers || []).filter((r) => !r.down).map((r) => r.node));
  const stops = [...cost.keys()].filter((id) => cost.get(id) === steps || villain.has(id)
    || !S.nodes[id].adj.some((m) => cost.get(m) === cost.get(id) + (TERRAIN[S.nodes[m].terrain].cost || 1)));
  return stops.length ? stops : [...cost.keys()];
}
async function hexMove(p, steps) {
  const { cost, from } = hexReach(p, steps);
  const opts = hexStops(p, steps, cost);""")
rep("""${reach ? `You can walk up to ${reach} hex${reach > 1 ? 'es' : ''} (Water costs 2). Tap a glowing hex to go there.` :""",
"""${reach ? `Walk all ${reach} step${reach > 1 ? 's' : ''} (Water costs 2). Tap a glowing hex to go there.` :""")

# ---- English text
rep("The die gives you up to that many hexes to walk, in any direction. <b>Only the hex you stop on does something</b>, so pick where you want to end up.",
    "You walk exactly that many hexes, in any direction (you stop short only when a villain or Deep Water is in the way). <b>Only the hex you stop on does something</b>, so pick where you want to end up.")
rep("Each turn you roll, walk up to that many hexes in any direction, and the hex you stop on does something.",
    "Each turn you roll, walk exactly that many hexes in any direction, and the hex you stop on does something.")
rep("Roll 1-6 and walk up to that many hexes;", "Roll 1-6 and walk exactly that many hexes;")

# ---- Thai
rep('["You can walk up to {0} hexes (Water costs 2). Tap a glowing hex to go there.", "เดินได้สูงสุด {0} ช่อง (น้ำใช้ 2 แต้ม) แตะช่องที่เรืองแสงเพื่อไปที่นั่น"], ["You can walk up to {0} hex (Water costs 2). Tap a glowing hex to go there.",',
    '["Walk all {0} steps (Water costs 2). Tap a glowing hex to go there.", "ต้องเดินให้ครบ {0} ก้าว (น้ำใช้ 2 แต้ม) แตะช่องที่เรืองแสงเพื่อไปที่นั่น"], ["Walk all {0} step (Water costs 2). Tap a glowing hex to go there.",')
rep("แต้มลูกเต๋าคือจำนวนช่องสูงสุดที่คุณเดินได้ ไปทางไหนก็ได้", "คุณต้องเดินให้ครบตามแต้มลูกเต๋า ไปทางไหนก็ได้ (หยุดก่อนได้เฉพาะเมื่อมีวายร้ายหรือน้ำลึกขวางทาง)")
rep("เดินได้สูงสุดตามแต้มไปทางไหนก็ได้", "เดินให้ครบตามแต้มไปทางไหนก็ได้")

# ---- Chinese
rep('["You can walk up to {0} hexes (Water costs 2). Tap a glowing hex to go there.","最多可走 {0} 格（走进水域消耗 2 点）。点击发光的格子前往。"],["You can walk up to {0} hex (Water costs 2). Tap a glowing hex to go there.",',
    '["Walk all {0} steps (Water costs 2). Tap a glowing hex to go there.","必须走满 {0} 步（走进水域消耗 2 点）。点击发光的格子前往。"],["Walk all {0} step (Water costs 2). Tap a glowing hex to go there.",')
rep("骰子点数就是你最多能走的格数，方向随意。", "你必须走满骰子点数的格数，方向随意（只有被恶徒或深水挡住时才能提前停下）。")
rep("向任意方向最多走相应的格数", "向任意方向走满相应的格数")

# ---- rule check
rep("""ok('Hex movement: up to the roll in any direction; Water costs 2; Deep Water is blocked',""",
    """{ const st = hexStops(w, 3, hexReach(w, 3).cost); ok('Hex movement: the whole roll is used (stop short only when blocked)', st.length > 0 && st.every((id) => hexReach(w, 3).cost.get(id) === 3 || !t.nodes[id].adj.some((m) => hexReach(w, 3).cost.get(m) === hexReach(w, 3).cost.get(id) + (TERRAIN[t.nodes[m].terrain].cost || 1)) || (S.roamers || []).some((r) => !r.down && r.node === id))); }
    ok('Hex movement: any direction; Water costs 2; Deep Water is blocked',""")
open(P, 'w', encoding='utf8').write(s)

# keep the Chinese sources in step so a re-run of apply_zh.py matches
for f, pairs in [('tools/patches/zh/zh5.tsv', [('You can walk up to {0} hexes (Water costs 2). Tap a glowing hex to go there.\t最多可走 {0} 格', 'Walk all {0} steps (Water costs 2). Tap a glowing hex to go there.\t必须走满 {0} 步'),
                                               ('You can walk up to {0} hex (Water costs 2). Tap a glowing hex to go there.\t最多可走 {0} 格', 'Walk all {0} step (Water costs 2). Tap a glowing hex to go there.\t必须走满 {0} 步')]),
                 ('tools/patches/zh/zh_runtime.js', [('骰子点数就是你最多能走的格数，方向随意。', '你必须走满骰子点数的格数，方向随意（只有被恶徒或深水挡住时才能提前停下）。')]),
                 ('tools/patches/zh/apply_zh.py', [('向任意方向最多走相应的格数', '向任意方向走满相应的格数')])]:
    t = open(f, encoding='utf8').read()
    for a, b in pairs:
        if a in t: t = t.replace(a, b)
        else: print('note: not in', f, a[:30])
    open(f, 'w', encoding='utf8').write(t)
print('ok')
