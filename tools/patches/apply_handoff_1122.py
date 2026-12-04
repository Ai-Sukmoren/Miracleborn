# Project Handoff, Detailed Edition (Season 0), the parts left out on 17 Nov: Miracleborn_Project_Handoff_Detailed.pdf
#   §5 Hex grid map: the road board becomes a hex grid (radius 9, 271 hexes) with twelve terrains. Towns are 7 hexes (the
#      square and six facilities: Item, Equipment and Magic shops, Workshop, Guild Hall, Hotel); Crownhold is 19.
#      Roll 1-6 and walk up to that many hexes in any direction (the path may turn). Water costs 2, Deep Water is
#      blocked. Only the hex you stop on does anything: terrain effects, encounters, shops. Season 0 special hexes.
#   §4 Life jobs: 3 gathering + 8 crafting jobs, Guild License quests, Mastery and ranks, mixed skill checks
#      (percentage / player choice / Timing Box), High Grade, 50% material loss on a failed craft, market tax,
#      equipment repairs, the ~25% life-income soft cap.
#   §6 Monster stat ranges by tier (Low 1-5, Mid 6-12, High 13+), converted to the game's number scale once.
#   §7 The town's monster is named the Town Guardian (it already had to be beaten to take the town).
# Run from the project folder: python tools/patches/apply_handoff_1122.py
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'HANDOFF_1122' in s:
    raise SystemExit('already applied')


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)


def cut(start, end, new):
    global s
    i = s.index(start)
    j = s.index(end, i)
    assert s.count(start) == 1, start[:80]
    s = s[:i] + new + s[j:]


# ---------------------------------------------------------------- 1. the hex map
cut('const SPOKES = [0, 3, 5]; // roads from Crownhold', 'function bfs(nodes, from) {', r'''// Sunscorch Oasis: the desert town of the Cactus King special event (in collaboration with Plantstism)
const OASIS_AT = { a: Math.PI / 8, r: 420 };
// ---------------------------------------------------------------- HANDOFF_1122 · the hex map (handoff §5)
// The board is a hex grid. Every hex has a terrain; a town is 7 hexes (the square and six facilities around it) and
// Crownhold is 19. The layout and terrain are fixed for Season 0; the special hexes are placed anew every game.
const HEX = { size: 32, radius: 9 }; // pointy-top hexes: centre to corner, and rings around Crownhold
const HEX_DIRS = [[1, 0], [1, -1], [0, -1], [-1, 0], [-1, 1], [0, 1]];
const hexXY = (q, r) => ({ x: 500 + HEX.size * Math.sqrt(3) * (q + r / 2), y: 500 + HEX.size * 1.5 * r });
const hexDist = (a, b) => (Math.abs(a.q - b.q) + Math.abs(a.r - b.r) + Math.abs(a.q + a.r - b.q - b.r)) / 2;
function hexAt(x, y) { // the hex under a point of the board
  const fq = (((x - 500) * Math.sqrt(3)) / 3 - (y - 500) / 3) / HEX.size, fr = (((y - 500) * 2) / 3) / HEX.size, fs = -fq - fr;
  let q = Math.round(fq), r = Math.round(fr); const s = Math.round(fs);
  const dq = Math.abs(q - fq), dr = Math.abs(r - fr), ds = Math.abs(s - fs);
  if (dq > dr && dq > ds) q = -r - s; else if (dr > ds) r = -q - s;
  return { q, r };
}
// terrain (handoff §5): roster = whose monsters live there; trap = the trap it is known for
const TERRAIN = {
  plain: { name: 'Plain', color: '#93b25e', roster: 'heart' },
  forest: { name: 'Forest', color: '#3f7d3d', roster: 'jungle' },
  highland: { name: 'Highland', color: '#9d8c69', roster: 'mountains' },
  desert: { name: 'Desert', color: '#dcb86c', roster: 'moor' },
  water: { name: 'Water', color: '#3f8fc2', roster: 'coast', cost: 2, text: 'Walking into Water costs 2 movement.' },
  deep: { name: 'Deep Water', color: '#1b4a76', blocked: true, text: 'Blocked.' },
  marsh: { name: 'Poison Marsh', color: '#6d5f80', roster: 'jungle', status: 'poisoned', trap: 'dart', text: 'Stop here and you are Poisoned.' },
  snow: { name: 'Snow', color: '#e4edf5', roster: 'mountains', slow: 2, trap: 'freeze', text: 'Stop here and your next roll is 2 shorter.' },
  lava: { name: 'Lava', color: '#d4512b', roster: 'mountains', status: 'burned', trap: 'oil', text: 'Stop here and you are Burned.' },
  ruin: { name: 'Ruin', color: '#8b8579', roster: 'moor', trap: 'rune' },
  dungeon: { name: 'Dungeon Floor', color: '#4b4459', roster: 'moor', trap: 'rune', tough: true, text: 'Stronger monsters.' },
  town: { name: 'Town', color: '#cdb98e', safe: true, text: 'Safe: no combat.' },
};
const HEX_LIFT = { plain: 0, forest: 1, highland: 5, desert: 0.5, water: -5, deep: -7, marsh: -2, snow: 6, lava: 1, ruin: 2.5, dungeon: 1.5, town: 2 };
const hexTop = (n) => 9 + (HEX_LIFT[n.terrain] || 0); // the height of a hex's top in the 3D board
const hexBoard = () => !!(S && S.nodes && S.nodes[0] && S.nodes[0].hex);
const safeHex = (n) => !!(n && n.hex && TERRAIN[n.terrain] && TERRAIN[n.terrain].safe);
const TOWN_FACILITIES = ['item', 'equip', 'magic', 'workshop', 'guild', 'hotel']; // the six hexes around a town square
// Season 0 special hexes (handoff §5); High Stake Chest = the Chaos Chest; Event hexes are 3 events and 2 Stages
const SPECIAL_HEXES = { portal: 2, boss: 2, chest: 9, chaos: 3, lootbox: 3, locked: 2, event: 3, stage: 2, resource: 4, camp: 3 };
// smooth value noise with a fixed seed, so every game shares one map
function hexNoise(x, y, k) {
  const v = (a, b) => { const h = Math.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453; return h - Math.floor(h); };
  const X = x / 140, Y = y / 140, xi = Math.floor(X), yi = Math.floor(Y), fx = X - xi, fy = Y - yi;
  const u = fx * fx * (3 - 2 * fx), w = fy * fy * (3 - 2 * fy);
  const a = v(xi, yi), b = v(xi + 1, yi), c = v(xi, yi + 1), d = v(xi + 1, yi + 1);
  return (a + (b - a) * u + (c - a) * w + (a - b - c + d) * u * w) * 2 - 1;
}
function terrainAt(x, y) {
  const X = x - 500, Y = y - 500, r = Math.hypot(X, Y), reg = regionAt(x, y);
  const n = hexNoise(x, y, 1), m = hexNoise(x, y, 2), o = hexNoise(x * 1.7, y * 1.7, 3);
  if (Math.hypot(X - Math.cos(OASIS_AT.a) * OASIS_AT.r, Y - Math.sin(OASIS_AT.a) * OASIS_AT.r) < 115) return 'desert';
  if (reg !== 'mountains' && r > 470) return 'deep';
  if (reg === 'coast') return r > 430 ? 'deep' : r > 380 ? 'water' : n > 0.3 ? 'forest' : 'plain';
  if (reg !== 'mountains' && r > 435) return 'water';
  if (r > 170 && o > 0.55) return reg === 'mountains' && o > 0.68 ? 'lava' : reg === 'mountains' ? 'ruin' : 'water'; // lakes, and lava pools in the mountains
  if (reg === 'jungle') return m > 0.3 ? 'marsh' : n > -0.4 ? 'forest' : 'plain';
  if (reg === 'mountains') return r > 300 && n > -0.3 ? 'snow' : m > 0.3 ? 'ruin' : 'highland';
  if (reg === 'moor') return m > 0.2 ? 'ruin' : m < -0.45 ? 'marsh' : n > 0.4 ? 'forest' : 'plain';
  return n > 0.3 ? 'forest' : 'plain';
}
function buildMap() {
  const nodes = [], at = new Map(), key = (q, r) => `${q},${r}`;
  const add = (q, r) => { const { x, y } = hexXY(q, r); const n = { id: nodes.length, q, r, x, y, adj: [], hex: true, type: 'battle', region: regionAt(x, y), terrain: terrainAt(x, y) }; nodes.push(n); at.set(key(q, r), n); };
  // ring by ring from the centre, so Crownhold's square is space 0
  add(0, 0);
  for (let k = 1; k <= HEX.radius; k++) { let q = -k, r = k; for (let side = 0; side < 6; side++) for (let j = 0; j < k; j++) { add(q, r); q += HEX_DIRS[side][0]; r += HEX_DIRS[side][1]; } }
  const get = (q, r) => at.get(key(q, r));
  const cap = nodes[0];
  Object.assign(cap, { type: 'capital', label: 'Crownhold' });
  nodes.filter((n) => hexDist(n, cap) <= 2).forEach((n) => { n.terrain = 'town'; if (n !== cap) Object.assign(n, { type: 'plaza', part: 0 }); });
  // eight towns on a ring around Crownhold, 7 hexes out (Far Town 8, so it stays the farthest): the square and its six facilities
  const angle = (n) => Math.atan2(n.y - 500, n.x - 500), turn = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));
  TOWN_INFO.forEach((t, i) => {
    const a = Math.PI / 2 + (i * Math.PI * 2) / 8, ring = nodes.filter((n) => hexDist(n, cap) === (i === 7 ? 8 : 7));
    const c = ring.reduce((x, y) => (turn(angle(y), a) < turn(angle(x), a) ? y : x));
    Object.assign(c, { type: 'town', town: i, label: t.label, terrain: 'town' });
    HEX_DIRS.forEach(([dq, dr], k) => Object.assign(get(c.q + dq, c.r + dr), { type: TOWN_FACILITIES[k], town: i, part: c.id, terrain: 'town' }));
  });
  { const h = hexAt(500 + Math.cos(OASIS_AT.a) * OASIS_AT.r, 500 + Math.sin(OASIS_AT.a) * OASIS_AT.r); Object.assign(get(h.q, h.r), { type: 'oasis', label: 'Sunscorch Oasis', terrain: 'desert' }); }
  // neighbours; Deep Water is blocked, so nothing links to it. Monsters follow the terrain.
  for (const n of nodes) {
    if (TERRAIN[n.terrain].roster) n.region = TERRAIN[n.terrain].roster;
    if (TERRAIN[n.terrain].blocked) continue;
    for (const [dq, dr] of HEX_DIRS) { const m = get(n.q + dq, n.r + dr); if (m && !TERRAIN[m.terrain].blocked) n.adj.push(m.id); }
  }
  return nodes;
}
// a new game's special hexes: spread out on open land, clear of the towns; the first portal opens onto Dungeon Floor
function placeSpecials(nodes) {
  const zone = nodes.filter((n) => n.part != null || n.type === 'town' || n.type === 'capital' || n.type === 'oasis');
  const village = nodes.find((n) => n.type === 'town' && n.town === 0);
  const taken = [];
  const okFor = (type, n, gap) => n.type === 'battle' && n.terrain !== 'lava' && n.adj.length > 0
    && zone.every((z) => hexDist(z, n) >= 2) && taken.every((t) => hexDist(t, n) >= gap)
    && (type !== 'resource' || !!TERRAIN_GATHER[n.terrain]) && (type !== 'boss' || hexDist(village, n) >= 6);
  for (const [type, count] of Object.entries(SPECIAL_HEXES)) for (let k = 0; k < count; k++) {
    let pool = [];
    for (const gap of [4, 3, 2, 1]) { pool = nodes.filter((n) => okFor(type, n, gap)); if (pool.length) break; }
    if (type === 'portal' && k === 0) { const ruins = pool.filter((n) => n.terrain === 'ruin'); if (ruins.length) pool = ruins; }
    if (type === 'portal' && k === 1) { const a = taken.find((t) => t.type === 'portal'), far = pool.filter((n) => hexDist(n, a) >= 9); if (far.length) pool = far; }
    if (!pool.length) continue;
    const n = pick(pool); n.type = type; taken.push(n);
    if (type === 'portal' && k === 0) for (const j of n.adj) { const m = nodes[j]; if (m.type === 'battle' && m.terrain !== 'water') { m.terrain = 'dungeon'; m.region = TERRAIN.dungeon.roster; } }
  }
  return nodes;
}
''')

cut('function shuffleSpaces(nodes) {', 'function newGame(', '')
rep('  const nodes = shuffleSpaces(buildMap());', '  const nodes = placeSpecials(buildMap());')
rep("const roamable = (n) => n.type !== 'town' && n.type !== 'capital' && n.type !== 'oasis';",
    "const roamable = (n) => n.type !== 'town' && n.type !== 'capital' && n.type !== 'oasis' && !safeHex(n) && n.adj.length > 0;")

# ---------------------------------------------------------------- 2. the 3D board
rep('  const HN = (n) => H(n.x - 500, n.y - 500);', '  const HN = (n) => (n.hex ? hexTop(n) : H(n.x - 500, n.y - 500));')
rep('  function H(X, Z) {\n', '''  // the hex board sits on flat ground: hills and mountains rise only beyond its edge
  const BOARD_FLAT = HEX.size * Math.sqrt(3) * (HEX.radius + 0.6);
  function H(X, Z) {
''')
rep('// low dunes\n    return h;', '''// low dunes
    { const k = 1 - ss(BOARD_FLAT - 40, BOARD_FLAT + 70, r); if (k > 0) h = h * (1 - k) + Math.min(h, 3) * k; }
    return h;''')
rep('''    for (const n of S.nodes) for (const m of n.adj) {
      const key = n.id < m ? `${n.id}-${m}` : `${m}-${n.id}`;
      if (seen.has(key)) continue; seen.add(key);
      const a = W(n), b = W(S.nodes[m]);''', '''    for (const n of (S.nodes[0] && S.nodes[0].hex ? [] : S.nodes)) for (const m of n.adj) { // a hex board has no roads
      const key = n.id < m ? `${n.id}-${m}` : `${m}-${n.id}`;
      if (seen.has(key)) continue; seen.add(key);
      const a = W(n), b = W(S.nodes[m]);''')
rep("    for (const [geos, material, name] of [[roadBeds, roadBedMat, 'road-verges'], [roadGeos, roadMat, 'stone-roads']]) {",
    "    if (roadGeos.length) for (const [geos, material, name] of [[roadBeds, roadBedMat, 'road-verges'], [roadGeos, roadMat, 'stone-roads']]) {")
rep("    const nearNode = (x, z) => S.nodes.some((n) => Math.hypot(n.x - 500 - x, n.y - 500 - z) < (n.type === 'town' ? 60 : n.type === 'capital' ? 110 : 30));",
    "    const nearNode = (x, z) => S.nodes.some((n) => Math.hypot(n.x - 500 - x, n.y - 500 - z) < (n.hex ? 40 : n.type === 'town' ? 60 : n.type === 'capital' ? 110 : 30));")
rep("    const flatTiles = new Set(NAT.tile.map((i) => `nature:${i}`));", r'''    // HANDOFF_1122 · the hex board: one prism per hex (a single instanced mesh), coloured by terrain, trees and rocks on top
    let hexB = null;
    if (S.nodes[0] && S.nodes[0].hex) {
      const geo = new T.CylinderGeometry(HEX.size * 0.95, HEX.size * 0.98, 70, 6); geo.translate(0, -35, 0);
      const im = new T.InstancedMesh(geo, mat(0xffffff, { roughness: 0.92, metalness: 0 }), S.nodes.length);
      const d = new T.Object3D(), base = [];
      S.nodes.forEach((n, i) => {
        d.position.set(n.x - 500, hexTop(n), n.y - 500); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
        const c = new T.Color(TERRAIN[n.terrain].color).multiplyScalar(0.8), h = Math.sin(n.q * 12.9898 + n.r * 78.233) * 43758.5453;
        c.offsetHSL(0, 0, (h - Math.floor(h) - 0.5) * 0.07); base.push(c); im.setColorAt(i, c);
      });
      im.instanceColor.needsUpdate = true; im.receiveShadow = true; im.name = 'hex-board';
      im.userData.nodeIds = S.nodes.map((n) => n.id); root.add(im);
      hexB = { im, base };
      const DECOR = { forest: [NAT.oak, 2, 30], snow: [NAT.pine, 1, 30], highland: [NAT.rock, 1, 14], ruin: [NAT.rock, 2, 15], marsh: [NAT.bush, 1, 13], dungeon: [NAT.rock, 1, 12] };
      for (const n of S.nodes) {
        const dd = DECOR[n.terrain]; if (!dd || n.type !== 'battle') continue;
        for (let k = 0; k < dd[1]; k++) { const a = -Math.PI / 2 + (dd[1] > 1 ? (k ? 0.85 : -0.85) : 0.4), rr = HEX.size * 0.55; put('nature', any(dd[0]), n.x - 500 + Math.cos(a) * rr, hexTop(n), n.y - 500 + Math.sin(a) * rr, dd[2] * (0.85 + Math.random() * 0.3)); }
      }
    }
    const flatTiles = new Set(NAT.tile.map((i) => `nature:${i}`));''')
rep('''    for (const n of S.nodes) {
      const p = W(n);
      if (n.type === 'capital') {''', '''    for (const n of S.nodes) {
      const p = W(n);
      if (n.hex && (n.type === 'battle' || n.type === 'plaza')) { tiles[n.id] = { top: p.y }; continue; } // drawn by the hex board
      if (n.type === 'capital') {''')
rep('        const t = makeTown(); t.group.position.copy(p); root.add(t.group);',
    '        const t = makeTown(); t.group.position.copy(p); root.add(t.group); if (n.hex) t.group.scale.setScalar(0.72); // fits its square')
rep('''        const g = new T.Group(); g.position.copy(p);
        const tile = new T.Mesh(new T.CylinderGeometry(19, 23, 30, 6), mat(new T.Color(st.fill).offsetHSL(0, 0, 0.06), { emissive: new T.Color(st.stroke).multiplyScalar(0.05) }));
        tile.position.y = -6; tile.castShadow = tile.receiveShadow = true; g.add(tile);''', '''        const g = new T.Group(); g.position.copy(p);
        const lift = n.hex ? 0.5 : 9; // a hex is its own tile
        const tile = n.hex ? null : new T.Mesh(new T.CylinderGeometry(19, 23, 30, 6), mat(new T.Color(st.fill).offsetHSL(0, 0, 0.06), { emissive: new T.Color(st.stroke).multiplyScalar(0.05) }));
        if (tile) { tile.position.y = -6; tile.castShadow = tile.receiveShadow = true; g.add(tile); }''')
rep('        top.rotation.x = -Math.PI / 2; top.position.y = 9.2; g.add(top);', '        top.rotation.x = -Math.PI / 2; top.position.y = lift + 0.2; g.add(top);')
rep('        if (prop) { prop.position.set(0, 9, -11); g.add(prop); props.push({ prop, type: n.type }); }', '        if (prop) { prop.position.set(0, lift, -11); g.add(prop); props.push({ prop, type: n.type }); }')
rep("        if (stall) { const hgt = stall[0] === 'buildings' ? 34 : 28; cards(stall[0], stall[1], [[p.x, p.y + 9, p.z - 13, hgt * aspect(stall[0], stall[1]), hgt]], root); }",
    "        if (stall) { const hgt = stall[0] === 'buildings' ? 34 : 28; cards(stall[0], stall[1], [[p.x, p.y + lift, p.z - 13, hgt * aspect(stall[0], stall[1]), hgt]], root); }")
rep('        tiles[n.id] = { mesh: g, tile, top: p.y + 9 };', '        tiles[n.id] = { mesh: g, tile, top: p.y + lift };')
rep('    built = { oasis: oasisBoss, townKey: townKey(),', '    built = { hexes: hexB, oasis: oasisBoss, townKey: townKey(),')
rep("    out.set(n.x - 500 + off, t ? t.top : 9 + HN(n), n.y - 500 + (n.type === 'capital' ? 64 : n.type === 'town' ? 30 : 0));",
    "    out.set(n.x - 500 + off, t ? t.top : 9 + HN(n), n.y - 500 + (n.hex ? (n.type === 'capital' || n.type === 'town' ? 16 : 0) : n.type === 'capital' ? 64 : n.type === 'town' ? 30 : 0));")
rep('      const a = arrow.clone(); a.position.set(n.x - 500, y0, n.y - 500); a.userData.base = y0; built.root.add(a); arrows.push(a);',
    '      if (!n.hex) { const a = arrow.clone(); a.position.set(n.x - 500, y0, n.y - 500); a.userData.base = y0; built.root.add(a); arrows.push(a); } // hexes glow instead')
rep('  function drawForkGlows(pickable) {\n    forkGlows.forEach((g) => built.root.remove(g)); forkGlows.length = 0;\n', '''  // the hexes you can move to glow gold
  function paintHexes(pick) {
    const { im, base } = built.hexes, on = new Set(pick), c = new T.Color(), gold = new T.Color(0xffc93a);
    S.nodes.forEach((n, i) => { c.copy(base[i]); if (on.has(n.id)) c.lerp(gold, 0.55).multiplyScalar(1.2); else if (on.size) c.multiplyScalar(0.42); im.setColorAt(i, c); }); // the rest dims while you choose
    im.instanceColor.needsUpdate = true;
  }
  function drawForkGlows(pickable) {
    forkGlows.forEach((g) => built.root.remove(g)); forkGlows.length = 0;
    if (built.hexes) { paintHexes(pickable); return; }
''')

# ---------------------------------------------------------------- 3. the flat (SVG) board, space styles and names
rep("  oasis: { fill: '#4a3a12', stroke: '#9dff7a', icon: 'star' },\n};", '''  oasis: { fill: '#4a3a12', stroke: '#9dff7a', icon: 'star' },
  // HANDOFF_1122 hexes
  workshop: { fill: '#3a2a1a', stroke: '#e0a95a', icon: 'hammer' },
  guild: { fill: '#2a2440', stroke: '#e8c46d', icon: 'scroll' },
  camp: { fill: '#3a2614', stroke: '#ff9a4a', icon: 'tent' },
  lootbox: { fill: '#2a1f4a', stroke: '#c79bff', icon: 'gem' },
  locked: { fill: '#33291a', stroke: '#c9b07a', icon: 'lock' },
  boss: { fill: '#3a0f16', stroke: '#ff4d5e', icon: 'skull' },
  resource: { fill: '#163a22', stroke: '#7fe08f', icon: 'leaf' },
  portal: { fill: '#20184a', stroke: '#9f8cff', icon: 'portal' },
  plaza: { fill: '#3a3426', stroke: '#cdb98e', icon: 'castle' },
};''')
rep('function iconPath(kind, x, y, s, color, g) {', '''Object.assign(ICONS, {
  hammer: 'M14 6l4 4-2 2-4-4zM12 8 4 16l2 2 8-8M15 3l6 6', scroll: 'M7 4h10a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2M9 9h6M9 13h6',
  tent: 'M3 20 12 4l9 16zM12 4v16M9 20l3-6 3 6', gem: 'M6 4h12l3 5-9 11L3 9zM3 9h18', lock: 'M6 11h12v9H6zM8 11V8a4 4 0 0 1 8 0v3M12 15v2',
  skull: 'M12 3a7 7 0 0 0-7 7c0 3 2 4 2 6v2h10v-2c0-2 2-3 2-6a7 7 0 0 0-7-7zM9 11h.01M15 11h.01M10 18v2M14 18v2',
  leaf: 'M5 19C5 10 11 5 20 4c-1 9-6 15-15 15zM5 19l8-8', portal: 'M12 3a6 9 0 1 0 0 18 6 9 0 0 0 0-18zM12 7a3 5 0 1 0 0 10 3 5 0 0 0 0-10z',
});
function iconPath(kind, x, y, s, color, g) {''')
rep('let PICKING = null;', '''// the flat board's hexes, coloured by terrain; the ones you can move to have a gold edge and take a tap
function drawHexes(pickable) {
  const g = el('g', {}, svg);
  for (const n of S.nodes) {
    const pts = [0, 1, 2, 3, 4, 5].map((k) => { const a = Math.PI / 6 + (k * Math.PI) / 3; return `${(n.x + Math.cos(a) * HEX.size * 0.96).toFixed(1)},${(n.y + Math.sin(a) * HEX.size * 0.96).toFixed(1)}`; }).join(' ');
    const pk = pickable.includes(n.id);
    const poly = el('polygon', { points: pts, fill: TERRAIN[n.terrain].color, stroke: pk ? '#ffd25a' : '#1a1630', 'stroke-width': pk ? 3 : 1, class: pk ? 'pick' : '' }, g);
    if (pk) poly.addEventListener('click', () => pickResolve && pickResolve(n.id));
  }
}
let PICKING = null;''')
rep('''  // roads
  const roads = el('g', {}, svg);
  const seen = new Set();
  for (const n of S.nodes) for (const m of n.adj) {''', '''  if (S.nodes[0] && S.nodes[0].hex) drawHexes(pickable);
  // roads
  const roads = el('g', {}, svg);
  const seen = new Set();
  for (const n of (S.nodes[0] && S.nodes[0].hex ? [] : S.nodes)) for (const m of n.adj) {''')
rep('''  for (const n of S.nodes) {
    const ng = el('g', { class: 'node\'''', '''  for (const n of S.nodes) {
    if (n.hex && (n.type === 'battle' || n.type === 'plaza')) continue; // plain hexes are drawn by drawHexes
    const ng = el('g', { class: 'node\'''')
rep("const SPACE_NAME = { oasis: 'Sunscorch Oasis',",
    "const SPACE_NAME = { workshop: 'Workshop', guild: 'Guild Hall', camp: 'Camp', lootbox: 'Magic Loot Box', locked: 'Locked Chest', boss: 'Boss Lair', resource: 'Resource Node', portal: 'Portal', plaza: 'Crownhold', oasis: 'Sunscorch Oasis',")
rep("  const name = n.type === 'town' ? TOWN_INFO[n.town].label : SPACE_NAME[n.type] || '';",
    "  const name = n.type === 'town' ? TOWN_INFO[n.town].label : n.hex && n.type === 'battle' ? TERRAIN[n.terrain].name : SPACE_NAME[n.type] || '';")
rep("const SMART_TYPES = new Set(['town', 'capital', 'oasis', 'item', 'equip', 'magic', 'hotel', 'stage', 'roulette', 'chaos']);",
    "const SMART_TYPES = new Set(['town', 'capital', 'oasis', 'item', 'equip', 'magic', 'hotel', 'stage', 'roulette', 'chaos', 'workshop', 'guild', 'camp', 'resource', 'portal', 'boss', 'lootbox', 'chest', 'locked']);")
rep("  const free = (n) => n.type !== 'town' && n.type !== 'capital' && !S.players.some",
    "  const free = (n) => n.type !== 'town' && n.type !== 'capital' && n.adj.length > 0 && n.part == null && !S.players.some")
rep("const opts = S.nodes.filter((n) => n.type !== 'town' && n.type !== 'capital'); p.node = pick(opts).id;",
    "const opts = S.nodes.filter((n) => n.type !== 'town' && n.type !== 'capital' && n.adj.length > 0 && n.part == null); p.node = pick(opts).id;")

# ---------------------------------------------------------------- 4. moving on hexes
rep('function choosePath(options) {', 'function choosePath(options, reach = 0) {')
rep('drawBoard(options); setActions(`<p class="hint">A fork in the road. Tap a glowing space to choose your way.</p>`); });',
    "drawBoard(options); setActions(`<p class=\"hint\">${reach ? `You can walk up to ${reach} hex${reach > 1 ? 'es' : ''} (Water costs 2). Tap a glowing hex to go there.` : 'A fork in the road. Tap a glowing space to choose your way.'}</p>`); });")
rep('async function move(p, steps) {\n  const target = p.human ? null : aiTarget(p);',
    'async function move(p, steps) {\n  if (nodeOf(p).hex) return hexMove(p, steps);\n  const target = p.human ? null : aiTarget(p);')
rep('async function playTurn() {', r'''// ---------------------------------------------------------------- HANDOFF_1122 · moving on the hex map
// Roll 1-6, then walk up to that many hexes in any of the six directions; the path may turn. Water costs 2, Deep Water
// is blocked, and a roaming villain can be stopped on but not walked through. Only the hex you stop on does anything.
function hexReach(p, steps) {
  const cost = new Map([[p.node, 0]]), from = new Map(), open = [p.node];
  const villain = new Set((S.roamers || []).filter((r) => !r.down).map((r) => r.node));
  while (open.length) {
    let bi = 0; for (let i = 1; i < open.length; i++) if (cost.get(open[i]) < cost.get(open[bi])) bi = i;
    const id = open.splice(bi, 1)[0], c = cost.get(id);
    if (id !== p.node && villain.has(id)) continue;
    for (const m of S.nodes[id].adj) {
      const nc = c + (TERRAIN[S.nodes[m].terrain].cost || 1);
      if (nc > steps || (cost.has(m) && cost.get(m) <= nc)) continue;
      cost.set(m, nc); from.set(m, id); open.push(m);
    }
  }
  cost.delete(p.node);
  return { cost, from };
}
// rivals: head for their goal if they have one, otherwise for the most useful hex in reach
function aiHexDest(p, opts, cost) {
  const target = aiTarget(p);
  if (target != null) { const d = bfs(S.nodes, target); return opts.reduce((a, b) => (d[b] < d[a] || (d[b] === d[a] && cost.get(b) > cost.get(a)) ? b : a)); }
  const hurt = p.hp < p.maxHp * 0.5, score = new Map();
  for (const id of opts) {
    const n = S.nodes[id], t = TERRAIN[n.terrain];
    let v = Math.random() * 2 + cost.get(id) * 0.3;
    if (['chest', 'chaos', 'lootbox'].includes(n.type)) v += 6;
    if (n.type === 'locked') v += p.items.includes('lockpick') ? 7 : -3;
    if (n.type === 'camp' || n.type === 'hotel') v += hurt ? 8 : -2;
    if (n.type === 'resource' || n.type === 'stage' || n.type === 'event') v += 3;
    if (n.type === 'boss') v += p.lv >= 6 && !hurt ? 5 : -8;
    if (n.type === 'item' && p.items.filter((x) => x === 'potion').length < 2) v += 3;
    if (S.vault && S.vault.node === id) v += 12;
    if (t.status) v -= 4; if (t.slow) v -= 2;
    if ((S.roamers || []).some((r) => !r.down && r.node === id)) v -= hurt ? 12 : 4;
    score.set(id, v);
  }
  return opts.reduce((a, b) => (score.get(b) > score.get(a) ? b : a));
}
async function hexMove(p, steps) {
  const { cost, from } = hexReach(p, steps);
  const opts = [...cost.keys()];
  if (!opts.length) { log(`<b>${esc(p.name)}</b> has nowhere to go.`); return; }
  const dest = p.human ? await choosePath(opts, steps) : aiHexDest(p, opts, cost);
  const path = [];
  for (let id = dest; id != null && id !== p.node; id = from.get(id)) path.unshift(id);
  for (const id of path) { p.prev = p.node; p.node = id; hopToken(p); await sleep(p.human ? 150 : FAST ? 85 : 170); }
  // what you stop on: nothing happens on the hexes you walk through
  const here = nodeOf(p);
  if (S.vault && S.vault.node === p.node) await openVault(p);
  if (p.errand && here.town === p.errand.town) await deliverLetter(p);
  if (here.town != null) await questProgress(p, 'visit', here.town);
}
async function playTurn() {''')
rep('  if (jinx) steps = Math.max(1, steps - jinx);',
    "  if (jinx) steps = Math.max(1, steps - jinx);\n  if (p.snowSlow) { steps = Math.max(1, steps - p.snowSlow); log(`<b>${esc(p.name)}</b> is still wading out of the Snow (−${p.snowSlow}).`); p.snowSlow = 0; }")
rep("    if (others.length && nodeOf(p).type !== 'capital') {", "    if (others.length && nodeOf(p).type !== 'capital' && !safeHex(nodeOf(p))) { // towns are safe: no combat")
rep('  if (k < 0 || p.ko) return false;\n  const c = S.contracts', '  if (k < 0 || p.ko || safeHex(nodeOf(p))) return false;\n  const c = S.contracts')
rep('    S.towns.forEach((t, i) => { if (t.owner != null) S.players[t.owner].bronze += PROVISIONAL.townIncome * (t.level || 1); });',
    '    S.towns.forEach((t, i) => { if (t.owner != null) { const n = PROVISIONAL.townIncome * (t.level || 1); S.players[t.owner].bronze += n; lifeIncome(S.players[t.owner], n); } }); // town income counts toward the life-income share')

# online players see the same hex hint
rep('setActions(`<p class="hint">${esc(ACTOR.name)} is choosing a road…</p>`); return rpc(ACTOR, \'path\', { options }, () => pick(options))',
    'setActions(`<p class="hint">${esc(ACTOR.name)} is choosing ${reach ? \'where to go\' : \'a road\'}…</p>`); return rpc(ACTOR, \'path\', { options, reach }, () => pick(options))')
rep("    if (d.kind === 'path') return reply(await choosePath(a.options));",
    "    if (d.kind === 'path') return reply(await choosePath(a.options, a.reach || 0));")
# ---------------------------------------------------------------- 5. stopping on a hex
cut('async function resolveSpace(p) {', '// ---------------------------------------------------------------- townsfolk on the road', r'''async function resolveSpace(p) {
  const n = nodeOf(p);
  if (isMe(p)) await tip(`space-${n.type}`, true);
  if (n.type === 'capital' || n.type === 'plaza') return capital(p);
  if (n.type === 'oasis') return oasis(p);
  if (n.type === 'town') { await town(p, n.town); const host = NPC_LIST.find((d) => d.town === n.town); if (host && !p.ko && Math.random() < 0.35) await meetTownsfolk(p, host); return; }
  if (n.hex) terrainEffect(p, n);
  if (n.type === 'battle') return wilds(p, n);
  if (n.type === 'chest') {
    const locked = !n.hex && Math.random() < 0.3; // the hex map has its own Locked Chests
    if (locked && !p.items.includes('lockpick')) { if (p.human) await tell('A locked chest', 'It will not open without a Lock pick.'); log(`<b>${esc(p.name)}</b> finds a locked chest.`); return; }
    if (locked) takeItem(p, 'lockpick');
    const r = Math.random();
    let amt = r < 0.7 ? ri(30, 90) : r < 0.95 ? ri(1, 3) * 100 : 10000;
    if (perk(p, 'pickpocket')) amt = Math.round(amt * 1.5); // Brawler's Pickpocket
    if (p.human) await tell(locked ? 'The lock gives' : 'A chest', `Inside: ${coins.text(amt)}.`, 'Chest');
    gainBronze(p, amt, 'chest');
    await questProgress(p, 'chest');
    return;
  }
  if (n.type === 'trap') return trap(p);
  if (n.type === 'stage') return stage(p);
  if (STATION_SHOP[n.type]) return station(p, n.type, false);
  if (n.type === 'hotel') return p.human ? tavern(p, 'Hotel') : (p.hp < p.maxHp * 0.7 && spend(p, PROVISIONAL.tavern[1].price) ? void (p.hp = p.maxHp) : undefined);
  if (n.type === 'chaos') return chaosChest(p);
  if (n.type === 'roulette') return roulette(p);
  if (n.type === 'event') return event(p);
  if (n.type === 'workshop') return workshop(p);
  if (n.type === 'guild') return guildHall(p);
  if (n.type === 'camp') return camp(p);
  if (n.type === 'lootbox') return lootBox(p);
  if (n.type === 'locked') return lockedChest(p);
  if (n.type === 'boss') return bossHex(p);
  if (n.type === 'resource') { if (!(await gatherAt(p, true))) await wilds(p, n); return; }
  if (n.type === 'portal') return portal(p);
}
// the Wilds (a plain hex, or a Battle space on the old road board): stopping rolls the encounter table
async function wilds(p, n) {
  const roll = wpick(ENCOUNTER_TABLE);
  if (roll === 'event') await event(p);
  else if (roll === 'trap') await trap(p);
  else if (roll === 'nothing') { log(`<b>${esc(p.name)}</b> finds a quiet ${n.hex ? 'spot' : 'stretch of road'}.`); if (p.human) { const r = nodeScreen(p.node); floatAt(r.x, r.y - 30, 'All quiet', '#c0cbdc'); } }
  else {
    const region = n.region || 'heart';
    const tough = (S.round > 12 && Math.random() < 0.4) || (region === 'mountains' && Math.random() < 0.3) || (n.hex && TERRAIN[n.terrain].tough);
    const foe = monsterFor(tough ? 1 : 0, region);
    log(`<b>${esc(p.name)}</b> meets a ${foe.name} in the ${n.hex ? TERRAIN[n.terrain].name : REGIONS[region].name}.`);
    const r = await battle(p, foe);
    if (r === 'win') await afterVictory(p, foe); else if (r !== 'fled') knockout(p);
  }
  if (n.hex && !p.ko) forage(p, n);
}
// HANDOFF_1122 · terrain effects happen only on the hex you stop on
function terrainEffect(p, n) {
  const t = TERRAIN[n.terrain];
  if (t.status) {
    p.status[t.status] = Math.max(p.status[t.status] || 0, 2);
    const word = t.status === 'poisoned' ? 'Poisoned' : 'Burned';
    log(`<b>${esc(p.name)}</b> stops in the ${t.name} and is ${word}.`);
    if (isMe(p)) { const r = nodeScreen(p.node); floatAt(r.x, r.y - 44, word, '#e0645a'); }
  }
  if (t.slow) { p.snowSlow = t.slow; log(`<b>${esc(p.name)}</b> sinks into the Snow: the next roll is ${t.slow} shorter.`); }
}
// ---------------------------------------------------------------- HANDOFF_1122 · special hexes (handoff §5)
async function camp(p) {
  const h = heal(p, p.maxHp * 0.3); changeToll(p, 5, 'a camp');
  log(`<b>${esc(p.name)}</b> rests at a camp (+${h} HP, Toll +5).`);
  if (p.human) await tell('Camp', `A fire, a bedroll and a quiet night. +${h} HP, Toll +5.`, 'Camp');
}
async function lootBox(p) {
  let text;
  if (Math.random() < 0.5 && p.spells.length < SPELL_CAP) { const id = pick(Object.keys(SPELLS)); p.spells.push(id); text = `A spell scroll: <b>${SPELLS[id].name}</b>. ${SPELLS[id].text}`; }
  else { const k = pick(['atk', 'def', 'int', 'spd']); p.buffs[k] = PROVISIONAL.buffTurns; text = `A warm glow: ${k.toUpperCase()} up for ${PROVISIONAL.buffTurns} turns.`; }
  log(`<b>${esc(p.name)}</b> opens a Magic Loot Box.`);
  if (isMe(p)) Bell.sparkle();
  if (p.human) await ask({ kicker: 'Magic Loot Box', title: 'The box clicks open', body: `<p>${text}</p>`, choices: [{ label: 'Continue', value: true, primary: true }] });
  renderSheet();
}
async function lockedChest(p) {
  if (!p.items.includes('lockpick')) {
    log(`<b>${esc(p.name)}</b> finds a Locked Chest but has no Lock pick.`);
    if (p.human) await tell('A locked chest', 'Iron bands and a heavy lock. You need a Lock pick (the Item Shop sells them, and a Blacksmith can make one).', 'Locked Chest');
    return;
  }
  let go = true;
  if (p.human) go = await ask({ kicker: 'Locked Chest', title: 'Use your Lock pick?', body: '<p>The lock pick breaks either way. Locked chests hold more than ordinary ones.</p>', choices: [{ label: 'Pick the lock', value: true, primary: true }, { label: 'Leave it', value: false }] });
  if (!go) return;
  takeItem(p, 'lockpick');
  const amt = ri(220, 420), it = pick(['crystal', 'holy', 'spinner', 'potion']), got = addItem(p, it);
  gainBronze(p, amt, 'a locked chest');
  if (p.human) await tell('The lock gives', `Inside: ${coins.text(amt)}${got ? ` and a ${itemName(it)}` : ''}.`, 'Locked Chest');
  await questProgress(p, 'chest');
}
async function bossHex(p) {
  S.bossRest ||= {};
  const n = nodeOf(p), rest = (S.bossRest[n.id] || 0) - S.round;
  if (rest > 0) { log(`The Boss Lair is empty. Its master returns in ${rest} round${rest > 1 ? 's' : ''}.`); if (p.human) await tell('Boss Lair', `Bones and cold ashes. The lair's master returns in ${rest} round${rest > 1 ? 's' : ''}.`, 'Boss Lair'); return; }
  const base = monsterFor(2, n.region || 'heart', p), hp = Math.round(base.hp * 1.3);
  const foe = { ...base, name: `${base.name}, Lair Boss`, hp, maxHp: hp, coin: [base.coin[0] * 2, base.coin[1] * 2], exp: base.exp * 2, sanity: 3 };
  let go;
  if (p.human) go = await ask({ kicker: 'Boss Lair', title: `${foe.name}`, body: `<p>A ${MONSTER_ROLES[foe.role].name} of the ${foe.tierName} tier (Lv ${foe.lv}). HP ${foe.hp}, ATK ${foe.atk}, DEF ${foe.def}. Win for a double reward and +2 Renown.</p>`, choices: [{ label: '⚔️ Fight', value: true, primary: true }, { label: 'Back away', value: false }] });
  else go = p.hp > p.maxHp * 0.7 && p.lv >= 5;
  if (!go) return;
  const allies = await callForHelp(p, foe);
  const r = await battle(p, foe, { intro: 'The lair boss rises from its bones.', allies });
  settleAllies(foe, allies);
  if (r === 'win') { S.bossRest[n.id] = S.round + 5; addRenown(p, 2, 'beat a lair boss'); await afterVictory(p, foe); }
  else if (r !== 'fled') knockout(p);
  renderAll();
}
async function portal(p) {
  const here = nodeOf(p), other = S.nodes.find((n) => n.type === 'portal' && n !== here);
  if (!other) return;
  let go = true;
  if (p.human) go = await ask({ kicker: 'Portal', title: 'A gate of humming light', body: `<p>It leads to the other portal, ${bfs(S.nodes, here.id)[other.id]} hexes away${other.adj.some((j) => S.nodes[j].terrain === 'dungeon') ? ', on the edge of the dungeon' : ''}.</p>`, choices: [{ label: 'Step through', value: true, primary: true }, { label: 'Stay here', value: false }] });
  else go = Math.random() < 0.5;
  if (!go) return;
  p.prev = p.node; p.node = other.id;
  log(`<b>${esc(p.name)}</b> steps through a portal.`);
  drawBoard(); ripple(other.id, '#9f8cff', true);
}
''')
rep("const trapFor = (region) => (REGION_TRAP[region] && Math.random() < 0.4 ? REGION_TRAP[region] : pick(Object.keys(TRAPS)));",
    "const trapFor = (n) => { const fav = (n.hex && TERRAIN[n.terrain].trap) || REGION_TRAP[n.region]; return fav && Math.random() < 0.4 ? fav : pick(Object.keys(TRAPS)); }; // terrain first (Poison Marsh, Lava, Snow, Ruin)")
rep('  const t = TRAPS[trapFor(nodeOf(p).region)];', '  const t = TRAPS[trapFor(nodeOf(p))];')

# ---------------------------------------------------------------- 6. life jobs
cut('const MATS = {', 'async function stage(p) {', r'''// ---------------------------------------------------------------- HANDOFF_1122 · Life jobs (handoff §4)
// 3 gathering jobs (Botanist on Plain and Forest, Miner on Highland, Fisher on Water) and 8 crafting jobs. Every job
// levels on its own. A Guild License (a short free quest at any Guild Hall, one at a time) opens recipes above Lv 5,
// job levels above 5, Fine materials, ranks and Mastery gear. Mastery = Job Lv × 2 + gear + rank.
const MATS = {
  log: { name: 'Log', th: 'ท่อนไม้', fam: 'wood' }, lumber: { name: 'Lumber', th: 'ไม้แปรรูป', fam: 'wood' }, heartwood: { name: 'Heartwood', th: 'แก่นไม้', fam: 'wood', rare: true },
  cotton: { name: 'Cotton', th: 'ฝ้าย', fam: 'fiber' }, cloth: { name: 'Cloth', th: 'ผ้า', fam: 'fiber' }, silk: { name: 'Silk', th: 'ไหม', fam: 'fiber', rare: true },
  herb: { name: 'Herb', th: 'สมุนไพร', fam: 'reagent' }, sap: { name: 'Sap', th: 'ยางไม้', fam: 'reagent' }, moonleaf: { name: 'Moonleaf', th: 'ใบจันทรา', fam: 'reagent', rare: true },
  hide: { name: 'Raw Hide', th: 'หนังดิบ', fam: 'leather' }, leather: { name: 'Leather', th: 'หนังฟอก', fam: 'leather' },
  bone: { name: 'Bone', th: 'กระดูก', fam: 'bone' }, fang: { name: 'Fang', th: 'เขี้ยว', fam: 'bone' }, venom: { name: 'Venom', th: 'พิษ', fam: 'reagent' },
  ore: { name: 'Ore', th: 'แร่', fam: 'metal' }, stone: { name: 'Stone', th: 'หิน', fam: 'metal' }, gem: { name: 'Gem', th: 'อัญมณี', fam: 'metal', rare: true }, ingot: { name: 'Ingot', th: 'แท่งโลหะ', fam: 'metal' },
  fish: { name: 'Fish', th: 'ปลา', fam: 'food' }, shell: { name: 'Shell', th: 'เปลือกหอย', fam: 'food' }, pearl: { name: 'Pearl', th: 'ไข่มุก', fam: 'food', rare: true },
};
const LIFE_JOBS = {
  botanist: { name: 'Botanist', icon: '🌿', kind: 'gather', where: 'Plain or Forest' },
  miner: { name: 'Miner', icon: '⛏️', kind: 'gather', where: 'Highland' },
  fisher: { name: 'Fisher', icon: '🎣', kind: 'gather', where: 'Water' },
  carpenter: { name: 'Carpenter', icon: '🪚', kind: 'craft' },
  blacksmith: { name: 'Blacksmith', icon: '⚒️', kind: 'craft' },
  armorer: { name: 'Armorer', icon: '🛡️', kind: 'craft' },
  goldsmith: { name: 'Goldsmith', icon: '💍', kind: 'craft' },
  leatherworker: { name: 'Leatherworker', icon: '👜', kind: 'craft' },
  weaver: { name: 'Weaver', icon: '🧶', kind: 'craft' },
  alchemist: { name: 'Alchemist', icon: '⚗️', kind: 'craft' },
  culinarian: { name: 'Culinarian', icon: '🍲', kind: 'craft' },
};
const LIFE_RANKS = [['Novice', 1, 0], ['Adept', 10, 5], ['Expert', 20, 10], ['Master', 30, 15], ['Grandmaster', 40, 20]]; // [rank, job level, Mastery bonus]
// starting values (the handoff gives the rules, not these numbers), except where marked
const LIFE = {
  unlicensedCap: 5, maxLv: 40, expNext: (lv) => 12 + lv * 6, licenseGoal: { gather: 3, craft: 2 },
  failLoss: 0.5, // handoff: a failed craft loses 50% of the materials
  marketTax: 0.12, // handoff: 10-15%
  hgPrice: 1.5, // handoff: High Grade sells for up to 1.5×
  perfectHG: 0.25, // handoff: a Perfect stop in the Timing Box adds +25% to the High Grade chance
  incomeShare: 0.25, incomeGrace: 200, // handoff: life-job income should stay under ~25% of combat income; above it buyers pay half
  toolBonus: 6,
};
// gathering kinds: what a Resource Node or a hex gives, and which job gathers it
const GATHER_KINDS = {
  wood: { job: 'botanist', icon: 'log', common: ['log', 'log', 'sap'], fine: 'heartwood', name: 'Timber' },
  fiber: { job: 'botanist', icon: 'cotton', common: ['cotton', 'cotton', 'herb'], fine: 'silk', name: 'Cotton field' },
  herb: { job: 'botanist', icon: 'herb', common: ['herb', 'herb', 'sap'], fine: 'moonleaf', name: 'Herb patch' },
  ore: { job: 'miner', emoji: '⛏️', common: ['ore', 'ore', 'stone'], fine: 'gem', name: 'Ore vein' },
  fish: { job: 'fisher', emoji: '🐟', common: ['fish', 'fish', 'shell'], fine: 'pearl', name: 'Fishing spot' },
};
const TERRAIN_GATHER = { plain: ['herb', 'fiber'], forest: ['wood'], highland: ['ore'], water: ['fish'] };
const GATHER = { nodes: 12, uses: 3, regrow: 4 };
// what crafting makes: consumables (FOOD), trade goods to sell (GOODS) and Mastery gear (TOOLS)
const FOOD = {
  grilledfish: { name: 'Grilled Fish', hp: 0.3, toll: 0, text: 'Restore 30% of max HP.' },
  herbstew: { name: 'Herb Stew', hp: 0.4, toll: 5, text: 'Restore 40% of max HP and Toll +5.' },
  bellfeast: { name: 'Bell Feast', hp: 1, toll: 15, text: 'Restore all HP and Toll +15.' },
};
const GOODS = { stool: { name: 'Oak Stool', value: 90 }, carvedchest: { name: 'Carved Chest', value: 240 }, bracers: { name: 'Riveted Bracers', value: 80 }, copperring: { name: 'Copper Ring', value: 70 },
  pearlbrooch: { name: 'Pearl Brooch', value: 420 }, satchel: { name: 'Leather Satchel', value: 160 }, silkscarf: { name: 'Silk Scarf', value: 260 }, elixir: { name: 'Bottled Elixir', value: 200 } };
const TOOLS = { crafttools: { name: "Artisan's Tools", kind: 'craft' }, harvestkit: { name: "Harvester's Kit", kind: 'harvest' } };
// recipes: Lv 1-8 use a percentage check, 9-16 let you choose, 17+ always use the Timing Box (handoff §4)
const LIFE_RECIPES = [
  { job: 'carpenter', lv: 1, out: 'lumber', kind: 'mat', need: { log: 2 } },
  { job: 'carpenter', lv: 3, out: 'oakstaff', kind: 'gear', need: { lumber: 2, sap: 1 } },
  { job: 'carpenter', lv: 6, out: 'stool', kind: 'goods', need: { lumber: 3 } },
  { job: 'carpenter', lv: 12, out: 'carvedchest', kind: 'goods', need: { lumber: 3, heartwood: 1 } },
  { job: 'blacksmith', lv: 1, out: 'ingot', kind: 'mat', need: { ore: 2 } },
  { job: 'blacksmith', lv: 2, out: 'lockpick', kind: 'item', need: { ingot: 1, bone: 1 } },
  { job: 'blacksmith', lv: 4, out: 'bronzeblade', kind: 'gear', need: { ingot: 2, log: 1 } },
  { job: 'blacksmith', lv: 9, out: 'ironsword', kind: 'gear', need: { ingot: 3, lumber: 1 } },
  { job: 'blacksmith', lv: 10, out: 'crafttools', kind: 'tool', need: { ingot: 3, heartwood: 1 } },
  { job: 'armorer', lv: 2, out: 'bracers', kind: 'goods', need: { ingot: 1, leather: 1 } },
  { job: 'armorer', lv: 7, out: 'chainvest', kind: 'gear', need: { ingot: 3, leather: 1 } },
  { job: 'armorer', lv: 17, out: 'towershield', kind: 'gear', need: { ingot: 4, lumber: 2, gem: 1 } },
  { job: 'goldsmith', lv: 2, out: 'copperring', kind: 'goods', need: { ingot: 1, stone: 1 } },
  { job: 'goldsmith', lv: 6, out: 'bellpendant', kind: 'gear', need: { ingot: 1, bone: 2 } },
  { job: 'goldsmith', lv: 13, out: 'lotusring', kind: 'gear', need: { ingot: 2, gem: 1 } },
  { job: 'goldsmith', lv: 18, out: 'pearlbrooch', kind: 'goods', need: { pearl: 1, gem: 1, ingot: 1 } },
  { job: 'leatherworker', lv: 1, out: 'leather', kind: 'mat', need: { hide: 2 } },
  { job: 'leatherworker', lv: 5, out: 'knuckles', kind: 'gear', need: { leather: 1, ingot: 1 } },
  { job: 'leatherworker', lv: 8, out: 'satchel', kind: 'goods', need: { leather: 3 } },
  { job: 'leatherworker', lv: 10, out: 'harvestkit', kind: 'tool', need: { leather: 2, ingot: 1, silk: 1 } },
  { job: 'weaver', lv: 1, out: 'cloth', kind: 'mat', need: { cotton: 2 } },
  { job: 'weaver', lv: 3, out: 'paddedcoat', kind: 'gear', need: { cloth: 2, leather: 1 } },
  { job: 'weaver', lv: 6, out: 'swiftcharm', kind: 'gear', need: { fang: 2, silk: 1 } },
  { job: 'weaver', lv: 11, out: 'silkscarf', kind: 'goods', need: { silk: 2, cloth: 1 } },
  { job: 'alchemist', lv: 1, out: 'potion', kind: 'item', need: { herb: 2, sap: 1 } },
  { job: 'alchemist', lv: 3, out: 'thyme', kind: 'item', need: { herb: 1, venom: 1 } },
  { job: 'alchemist', lv: 4, out: 'rosemary', kind: 'item', need: { herb: 1, sap: 1, shell: 1 } },
  { job: 'alchemist', lv: 7, out: 'holy', kind: 'item', need: { moonleaf: 1, herb: 1 } },
  { job: 'alchemist', lv: 15, out: 'elixir', kind: 'goods', need: { moonleaf: 2, pearl: 1 } },
  { job: 'culinarian', lv: 1, out: 'grilledfish', kind: 'item', need: { fish: 2 } },
  { job: 'culinarian', lv: 4, out: 'herbstew', kind: 'item', need: { fish: 1, herb: 2 } },
  { job: 'culinarian', lv: 16, out: 'bellfeast', kind: 'item', need: { fish: 3, herb: 2, moonleaf: 1 } },
];
const COMMISSION = { pay: [80, 140], perGame: 3 }; // paid work is limited so materials can't be farmed into coins
const matName = (id) => (LANG === 'th' && MATS[id]?.th) || MATS[id]?.name || id;
const outName = (r) => (r.kind === 'gear' ? gearById(r.out).name : r.kind === 'mat' ? matName(r.out) : r.kind === 'goods' ? GOODS[r.out].name : r.kind === 'tool' ? TOOLS[r.out].name : itemName(r.out));
const needText = (need) => Object.entries(need).map(([k, n]) => `${icoHtml(k)}${n} ${matName(k)}`).join(' + ');
const hasMats = (p, need) => Object.entries(need).every(([k, n]) => ((p.mats || {})[k] || 0) >= n);
function addMat(p, id, n = 1) { p.mats ||= {}; p.mats[id] = (p.mats[id] || 0) + n; }
function takeMats(p, need) { for (const [k, n] of Object.entries(need)) p.mats[k] = Math.max(0, (p.mats[k] || 0) - n); }
function natureBond(p) {
  if (p.job !== 'druid') return;
  p.bond = { stat: Math.random() < 0.5 ? 'int' : 'spd', turns: 2 };
  log(`<b>${esc(p.name)}</b>'s Nature's Bond: ${p.bond.stat.toUpperCase()} +10% for 2 turns.`);
}
function lifeOf(p, job) {
  if (!p.life) { p.life = {}; if (p.botany) p.life.botanist = { lv: p.botany.lv, exp: p.botany.exp, lic: false }; } // older saves had Botanist only
  return (p.life[job] ||= { lv: 1, exp: 0, lic: false });
}
const lifeRank = (L) => (L.lic ? [...LIFE_RANKS].reverse().find((r) => L.lv >= r[1]) : null);
function mastery(p, job) { const L = lifeOf(p, job), r = lifeRank(L); return L.lv * 2 + ((p.tools || {})[LIFE_JOBS[job].kind === 'gather' ? 'harvest' : 'craft'] || 0) + (r ? r[2] : 0); }
function lifeExp(p, job, n) {
  const L = lifeOf(p, job), cap = L.lic ? LIFE.maxLv : LIFE.unlicensedCap;
  L.exp += n;
  while (L.lv < cap && L.exp >= LIFE.expNext(L.lv)) { L.exp -= LIFE.expNext(L.lv); L.lv++; const nm = `${LIFE_JOBS[job].name} Lv ${L.lv}`; if (isMe(p)) levelUp(nm); log(`<b>${esc(p.name)}</b> reaches ${nm}.`); }
  if (L.lv >= cap) L.exp = Math.min(L.exp, LIFE.expNext(L.lv) - 1);
}
const botanyExp = (p, n) => lifeExp(p, 'botanist', n);
const licText = (job) => (LIFE_JOBS[job].kind === 'gather' ? `gather ${LIFE.licenseGoal.gather} times as a ${LIFE_JOBS[job].name} (${LIFE_JOBS[job].where}, or a Resource Node)` : `craft ${LIFE.licenseGoal.craft} recipes as a ${LIFE_JOBS[job].name} (any Workshop)`);
function licProgress(p, job) {
  const q = p.licQuest; if (!q || q.job !== job) return;
  if (++q.have < q.need) { if (isMe(p)) toastMsg(`📜 ${LIFE_JOBS[job].name} license quest: ${q.have}/${q.need}`); return; }
  lifeOf(p, job).lic = true; p.licQuest = null;
  log(`📜 <b>${esc(p.name)}</b> earns the <b>${LIFE_JOBS[job].name}</b> Guild License.`, true);
  if (isMe(p)) { levelUp(`${LIFE_JOBS[job].name} License`); Bell.win(); }
}
const lifeIncome = (p, n) => { stat(p).lifeCoin = (stat(p).lifeCoin || 0) + n; };
const lifeCapped = (p) => (stat(p).lifeCoin || 0) > (stat(p).fightCoin || 0) * LIFE.incomeShare + LIFE.incomeGrace;
// Resource Nodes on the hex map (spots on the old road board): placed per game, a few uses each, then they regrow
function placeGather() {
  S.gather = {};
  if (hexBoard()) {
    for (const n of S.nodes) if (n.type === 'resource') S.gather[n.id] = { kind: pick(TERRAIN_GATHER[n.terrain] || ['herb']), left: GATHER.uses, wait: 0 };
    return;
  }
  const regionKind = { jungle: 'wood', mountains: 'wood', coast: 'fiber', heart: 'herb', moor: 'herb' };
  const opts = S.nodes.filter((n) => ['battle', 'event', 'chest', 'item'].includes(n.type)).sort(() => Math.random() - 0.5);
  const used = [];
  for (const n of opts) {
    if (used.length >= GATHER.nodes) break;
    if (used.some((u) => bfs(S.nodes, u)[n.id] < 3)) continue;
    used.push(n.id);
    let kind = regionKind[n.region] || 'herb'; if (Math.random() < 0.25) kind = pick(['wood', 'fiber', 'herb']);
    S.gather[n.id] = { kind, left: GATHER.uses, wait: 0 };
  }
}
function regrowGather() { for (const g of Object.values(S.gather || {})) if (g.left <= 0 && --g.wait <= 0) { g.left = GATHER.uses; g.wait = 0; } }
function harvest(p, K, got, exp) {
  got.forEach((m) => addMat(p, m));
  lifeExp(p, K.job, exp); licProgress(p, K.job);
  if (K.job === 'botanist') natureBond(p);
  log(`<b>${esc(p.name)}</b> (${LIFE_JOBS[K.job].name}) gathers ${got.map(matName).join(', ')}.`);
  if (isMe(p)) { Bell.coin(); const r = nodeScreen(p.node); floatAt(r.x, r.y - 30, `+${got.length} ${matName(got[0])}`, '#8fe0a0'); }
  renderSheet();
}
// a Resource Node: high-quality gathering, chosen instead of the hex's encounter. Returns true if you gathered.
async function gatherAt(p, instead = false) {
  const g = S.gather && S.gather[p.node]; if (!g || g.left <= 0) return false;
  const K = GATHER_KINDS[g.kind], J = LIFE_JOBS[K.job], L = lifeOf(p, K.job), ms = mastery(p, K.job), qty = Math.min(5, 2 + Math.floor(ms / 14));
  let how;
  if (!p.human) how = Math.random() < 0.7 ? (L.lic && Math.random() < 0.4 ? 'fine' : 'qty') : 'skip';
  else how = await ask({ kicker: `${J.icon} ${J.name} · Lv ${L.lv} · Mastery ${ms}`, title: `${K.icon ? icoHtml(K.icon, 'big') : `${K.emoji} `}${K.name}`,
    body: `<p>${instead ? 'A rich Resource Node. Gather here instead of exploring the hex?' : 'Gather here?'} ${g.left} use${g.left > 1 ? 's' : ''} left.</p>`,
    choices: [{ label: `Quantity · ${qty} common`, sub: [...new Set(K.common.map(matName))].join(' or '), value: 'qty', primary: true },
      { label: `Fine · 1 ${matName(K.fine)}`, sub: L.lic ? 'One rare material, for the better recipes.' : `Needs the ${J.name} Guild License (any Guild Hall).`, value: 'fine', disabled: !L.lic },
      { label: instead ? 'Explore the hex instead' : 'Keep walking', value: 'skip' }] });
  if (how === 'skip') return false;
  const got = how === 'fine' ? [K.fine] : Array.from({ length: qty }, () => pick(K.common));
  g.left--; if (g.left <= 0) g.wait = GATHER.regrow;
  harvest(p, K, got, how === 'fine' ? 8 : 6);
  drawBoard();
  return true;
}
// foraging: stopping on Plain, Forest, Highland or Water may give a little of what is there (after the encounter)
function forage(p, n) {
  const kinds = TERRAIN_GATHER[n.terrain]; if (!kinds || p.ko) return;
  const K = GATHER_KINDS[pick(kinds)];
  if (Math.random() > 0.35 + mastery(p, K.job) / 100) return;
  harvest(p, K, [pick(K.common)], 3);
}
// monster drops: hide and bone from most monsters, fangs and venom from the wilds
function monsterDrops(p, foe) {
  if (foe.kind !== 'monster' && foe.kind !== 'roamer') return;
  const got = [];
  if (Math.random() < 0.6) got.push('hide');
  if (Math.random() < 0.4) got.push('bone');
  if (['jungle', 'moor', 'mountains'].includes(foe.region) && Math.random() < 0.35) got.push('fang');
  if (['jungle', 'moor'].includes(foe.region) && Math.random() < 0.25) got.push('venom');
  got.forEach((m) => addMat(p, m));
  if (got.length) log(`<b>${esc(p.name)}</b> collects ${got.map(matName).join(', ')}.`);
}
// ---- crafting: the skill check (handoff §4)
const difficulty = (r) => 5 + r.lv * 2;
const craftChance = (p, r) => Math.min(0.97, Math.max(0.05, 0.55 + (mastery(p, r.job) - difficulty(r)) * 0.03));
// 'pct' (Quick Craft), 'choice' (percentage or Timing Box), 'box' (Timing Box); 'force': Mastery ≥ difficulty + 20 may always Quick Craft
function checkKind(p, r) { if (mastery(p, r.job) >= difficulty(r) + 20) return 'force'; return r.lv <= 8 ? 'pct' : r.lv <= 16 ? 'choice' : 'box'; }
const CHECK_NAME = { pct: 'Quick Craft', choice: 'Quick Craft or Timing Box', box: 'Timing Box', force: 'Quick Craft (Mastery)' };
const recipeOpen = (p, r) => { const L = lifeOf(p, r.job); return L.lv >= r.lv && (L.lic || r.lv <= LIFE.unlicensedCap) && !(r.kind === 'tool' && (p.tools || {})[TOOLS[r.out].kind]); };
const canCraft = (p, r) => recipeOpen(p, r) && hasMats(p, r.need) && !(r.kind === 'item' && p.items.length >= invCap(p));
// the Timing Box: stop the marker in the box; the bright middle is Perfect
function craftTiming(title, zone) {
  return new Promise((res) => {
    const start = rand(6, 94 - zone), perfect = Math.max(3, zone * 0.25), pStart = start + (zone - perfect) / 2;
    const v = document.createElement('div');
    v.className = 'veil';
    v.innerHTML = `<div class="modal" role="dialog" aria-modal="true"><p class="kicker">Timing Box</p><h3>${title}</h3><div class="tbar" tabindex="0" role="button" aria-label="Stop the marker inside the box"><p>Tap to stop the marker in the <b>box</b>. The bright middle is <b>Perfect</b>.</p><div class="tb-track"><i class="tb-green" style="left:${start}%;width:${zone}%"></i><i class="tb-perfect" style="left:${pStart}%;width:${perfect}%"></i><i class="tb-mark"></i></div></div><p class="hint tbres">&nbsp;</p></div>`;
    layer.appendChild(v);
    const bar = v.querySelector('.tbar'), mark = v.querySelector('.tb-mark');
    let pos = 0, dir = 1, last = performance.now(), done = false;
    const frame = (now) => { if (done) return; const dt = Math.min(0.05, (now - last) / 1000); last = now; pos += dir * 95 * dt; if (pos >= 100) { pos = 200 - pos; dir = -1; } else if (pos <= 0) { pos = -pos; dir = 1; } mark.style.left = `${pos}%`; requestAnimationFrame(frame); };
    requestAnimationFrame(frame);
    const stop = () => {
      if (done) return; done = true; Bell.unlock();
      const r = pos >= pStart && pos <= pStart + perfect ? 'perfect' : pos >= start && pos <= start + zone ? 'hit' : 'miss';
      v.querySelector('.tbres').innerHTML = r === 'perfect' ? '<b>Perfect!</b>' : r === 'hit' ? 'In the box.' : 'Missed.';
      setTimeout(() => { v.remove(); res(r); }, 650);
    };
    bar.addEventListener('pointerdown', stop);
    bar.addEventListener('keydown', (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); stop(); } });
    bar.focus();
  });
}
async function craftOne(p, r) {
  const kind = checkKind(p, r), hgOk = r.kind === 'goods' || r.kind === 'item', ch = craftChance(p, r), J = LIFE_JOBS[r.job];
  let mode = kind === 'box' ? 'box' : 'pct';
  if (p.human) {
    mode = await ask({ kicker: `${J.icon} ${J.name} · Mastery ${mastery(p, r.job)}`, title: `Craft ${outName(r)}`,
      body: `<p class="hint">Recipe Lv ${r.lv} · difficulty ${difficulty(r)} · ${needText(r.need)}. A failed craft loses half the materials.</p>`,
      choices: [
        ...(kind !== 'box' ? [{ label: `Quick Craft · ${Math.round(ch * 100)}%`, sub: kind === 'force' ? 'Your Mastery is high enough to skip the Timing Box.' : 'A percentage roll.', value: 'pct', primary: true }] : []),
        ...(kind === 'choice' || kind === 'box' ? [{ label: 'Timing Box', sub: 'Stop the marker in the box.', value: 'box', primary: kind === 'box' }] : []),
        ...(hgOk ? [{ label: '✨ Try for High Grade', sub: `Always a Timing Box. A Perfect stop adds +25% to the High Grade chance. ${r.kind === 'goods' ? `High Grade sells for ${LIFE.hgPrice}×.` : 'High Grade makes two.'}`, value: 'hg' }] : []),
        { label: 'Not now', value: null }] });
    if (!mode) return;
  }
  let ok, perfect = false;
  const timed = mode === 'box' || mode === 'hg';
  if (timed && p.human && !remoteOf(p)) { const res = await craftTiming(`Craft ${outName(r)}`, 8 + ch * 40); ok = res !== 'miss'; perfect = res === 'perfect'; }
  else { ok = Math.random() < ch; perfect = timed && ok && Math.random() < 0.25; } // remote players and rivals roll for it
  if (!ok) {
    const lost = {}; for (const [k, n] of Object.entries(r.need)) lost[k] = Math.ceil(n * LIFE.failLoss);
    takeMats(p, lost); lifeExp(p, r.job, 2);
    log(`<b>${esc(p.name)}</b>'s ${outName(r)} fails. Half the materials are lost.`);
    if (p.human) await tell('The craft fails', `You lose ${needText(lost)}.`, J.name);
    return;
  }
  takeMats(p, r.need);
  const hg = mode === 'hg' && Math.random() < Math.min(0.95, Math.max(0.05, 0.1 + (mastery(p, r.job) - difficulty(r)) * 0.015) + (perfect ? LIFE.perfectHG : 0));
  let made = outName(r);
  if (r.kind === 'mat') addMat(p, r.out, 1);
  else if (r.kind === 'item') { addItem(p, r.out); if (hg && addItem(p, r.out)) made = `2 × ${made}`; }
  else if (r.kind === 'gear') { equip(p, gearById(r.out)); made += ' (equipped)'; }
  else if (r.kind === 'goods') { p.goods ||= {}; const k = r.out + (hg ? '+' : ''); p.goods[k] = (p.goods[k] || 0) + 1; }
  else if (r.kind === 'tool') { p.tools ||= {}; p.tools[TOOLS[r.out].kind] = LIFE.toolBonus; made += ` (${TOOLS[r.out].kind === 'craft' ? 'Craft' : 'Harvest'} Mastery +${LIFE.toolBonus})`; }
  lifeExp(p, r.job, 5 + r.lv * 2); licProgress(p, r.job);
  log(`<b>${esc(p.name)}</b> (${J.name}) crafts ${made}${hg ? ' · <b>High Grade</b>' : ''}.`);
  if (isMe(p)) { Bell.coin(); if (hg || r.kind === 'gear' || r.kind === 'tool') levelUp(hg ? `High Grade ${outName(r)}` : outName(r)); }
}
async function craftMenu(p, job) {
  for (;;) {
    renderSheet();
    const L = lifeOf(p, job), rank = lifeRank(L);
    const v = await ask({ kicker: `${LIFE_JOBS[job].icon} ${LIFE_JOBS[job].name} · Lv ${L.lv} · Mastery ${mastery(p, job)}`, title: 'Recipes', wide: true,
      body: `<p class="hint">${L.lic ? `${rank[0]} · licensed.` : `No Guild License: recipes up to Lv ${LIFE.unlicensedCap}, and the job stops at Lv ${LIFE.unlicensedCap}. Take the license quest at any Guild Hall.`}</p>`,
      choices: [...LIFE_RECIPES.filter((r) => r.job === job).map((r) => ({ label: `${['mat', 'item', 'gear'].includes(r.kind) ? icoHtml(r.out, 'big') : ''}${outName(r)} · Lv ${r.lv}`,
        sub: `${needText(r.need)} · ${CHECK_NAME[checkKind(p, r)]}${!recipeOpen(p, r) ? (r.kind === 'tool' && (p.tools || {})[TOOLS[r.out].kind] ? ' · you have one' : r.lv > LIFE.unlicensedCap && !L.lic ? ' · needs the license' : ` · needs Lv ${r.lv}`) : ''}`,
        value: r, disabled: !canCraft(p, r) })), { label: 'Back', value: null }] });
    if (!v) return;
    await craftOne(p, v);
  }
}
const goodsPrice = (p, key) => Math.round(GOODS[key.replace('+', '')].value * (key.endsWith('+') ? LIFE.hgPrice : 1) * (1 - LIFE.marketTax) * (lifeCapped(p) ? 0.5 : 1));
async function sellGoods(p) {
  for (;;) {
    const list = Object.entries(p.goods || {}).filter(([, n]) => n > 0);
    if (!list.length) return;
    const k = await ask({ kicker: 'Market', title: '💰 Sell goods', body: `<p class="hint">Market tax ${Math.round(LIFE.marketTax * 100)}%. High Grade (✨) sells for ${LIFE.hgPrice}×.${lifeCapped(p) ? ' The market is flooded with your goods: buyers pay half until you earn more from fighting.' : ''}</p>`,
      choices: [...list.map(([key, n]) => ({ label: `${GOODS[key.replace('+', '')].name}${key.endsWith('+') ? ' ✨' : ''} ×${n}`, sub: `Sell one for ${coins.text(goodsPrice(p, key))}`, value: key })), { label: 'Done', value: null }] });
    if (!k) return;
    const c = goodsPrice(p, k); p.goods[k]--; gainBronze(p, c, `sold a ${GOODS[k.replace('+', '')].name}`); lifeIncome(p, c);
  }
}
// ---- equipment wear and repairs (a coin drain, handoff §4)
const WEAR = { max: 12, repair: 0.01 }; // each fight wears weapon and armor by 1; worn out, they give nothing until repaired (1% of the price a point)
const wornOut = (p, slot) => ((p.wear && p.wear[slot]) || 0) >= WEAR.max;
function wearGear(x) {
  if (!x || !x.gear || x.bronze == null) return;
  x.wear ||= {};
  for (const sl of ['weapon', 'armor']) {
    if (!x.gear[sl]) continue;
    const before = x.wear[sl] || 0; x.wear[sl] = Math.min(WEAR.max, before + 1);
    if (x.wear[sl] === WEAR.max && before < WEAR.max) { const nm = gearById(x.gear[sl]).name; log(`<b>${esc(x.name)}</b>'s ${nm} is worn out.`); if (isMe(x)) toastMsg(`🔧 Your <b>${nm}</b> is worn out and gives nothing. Repair it at a Workshop.`); }
  }
}
const repairCost = (p) => ['weapon', 'armor'].reduce((t, sl) => { const g = p.gear && p.gear[sl] && gearById(p.gear[sl]); return t + (g ? Math.ceil(g.price * WEAR.repair * ((p.wear || {})[sl] || 0)) : 0); }, 0);
function repairGear(p) { const c = repairCost(p); if (!c || !spend(p, c)) return false; p.wear = {}; log(`<b>${esc(p.name)}</b> pays ${coins.text(c)} to repair their gear.`); if (isMe(p)) Bell.coin(); renderSheet(); return true; }
// the Workshop (a hex in every town, and in Crownhold): craft by job, sell goods, repair gear, take a paid commission
async function workshop(p) {
  if (!p.human) { // rivals brew potions from herbs and keep their gear repaired
    const brew = LIFE_RECIPES.find((r) => r.out === 'potion');
    while (hasMats(p, brew.need) && p.items.length < invCap(p)) { takeMats(p, brew.need); addItem(p, 'potion'); lifeExp(p, 'alchemist', 7); }
    if (repairCost(p) && p.bronze > repairCost(p) * 3) repairGear(p);
    return;
  }
  S.commissions ||= {};
  for (;;) {
    renderSheet();
    const pi = S.players.indexOf(p), done = (S.commissions[pi] || 0);
    const job = p.commission || (p.commission = (() => { const k = pick(['leather', 'cloth', 'lumber', 'herb', 'bone', 'ingot', 'fish']); return { mat: k, n: k === 'herb' || k === 'bone' || k === 'fish' ? 3 : 2, pay: ri(COMMISSION.pay[0], COMMISSION.pay[1]) }; })());
    const goods = Object.values(p.goods || {}).reduce((a, n) => a + n, 0), rep = repairCost(p);
    const v = await ask({ kicker: 'Workshop', title: '🛠️ Craft, sell and repair', wide: true,
      body: `<p class="hint">Your materials: ${Object.entries(p.mats || {}).filter(([, n]) => n > 0).map(([k, n]) => `${icoHtml(k) || `${matName(k)} `}${n}`).join(' · ') || 'none yet. Gather on the map and hunt monsters.'}</p>`,
      choices: [
        ...Object.entries(LIFE_JOBS).filter(([, j]) => j.kind === 'craft').map(([id, j]) => { const L = lifeOf(p, id), can = LIFE_RECIPES.filter((r) => r.job === id && canCraft(p, r)).length; return { label: `${j.icon} ${j.name} · Lv ${L.lv}${L.lic ? ' 📜' : ''}`, sub: `Mastery ${mastery(p, id)} · ${can} recipe${can === 1 ? '' : 's'} you can make now`, value: { job: id } }; }),
        { label: '💰 Sell goods', sub: goods ? `${goods} to sell · market tax ${Math.round(LIFE.marketTax * 100)}%` : 'Nothing to sell yet. Craft trade goods first.', value: { sell: true }, disabled: !goods },
        { label: `🔧 Repair gear${rep ? ` · ${coins.text(rep)}` : ''}`, sub: rep ? 'Fights wear your weapon and armor; worn out, they give nothing.' : 'Your gear is in good shape.', value: { repair: true }, disabled: !rep || p.bronze < rep },
        { label: `📜 Commission: ${job.n} ${matName(job.mat)} for ${coins.text(job.pay)}`, sub: done >= COMMISSION.perGame ? 'The town has no more paid work for you this game.' : `Paid work left this game: ${COMMISSION.perGame - done}.`, value: { com: true }, disabled: done >= COMMISSION.perGame || !hasMats(p, { [job.mat]: job.n }) },
        { label: 'Done', value: null }] });
    if (!v) return;
    if (v.job) await craftMenu(p, v.job);
    else if (v.sell) await sellGoods(p);
    else if (v.repair) repairGear(p);
    else if (v.com) { takeMats(p, { [job.mat]: job.n }); gainBronze(p, job.pay, 'a commission'); lifeIncome(p, job.pay); S.commissions[pi] = done + 1; p.commission = null; }
  }
}
// the Guild Hall (a hex in every town, and in Crownhold): life-job levels, ranks and Guild License quests
async function guildHall(p) {
  if (!p.human) return;
  for (;;) {
    const q = p.licQuest;
    const rows = Object.entries(LIFE_JOBS).map(([id, j]) => { const L = lifeOf(p, id), r = lifeRank(L); return `<tr><td>${j.icon} ${j.name}</td><td>Lv ${L.lv}</td><td>${r ? r[0] : '—'}</td><td>${mastery(p, id)}</td><td>${L.lic ? '📜' : ''}</td></tr>`; }).join('');
    const v = await ask({ kicker: 'Guild Hall', title: '📜 Guild Licenses', wide: true,
      body: `<table class="lifetab"><tr><th>Job</th><th>Level</th><th>Rank</th><th>Mastery</th><th>License</th></tr>${rows}</table><p class="hint">A license quest is short and free; you can have one at a time. Without a license a job stops at Lv ${LIFE.unlicensedCap} and makes only basic recipes. Ranks: ${LIFE_RANKS.map((r) => `${r[0]} (Lv ${r[1]})`).join(' → ')}.${q ? ` <b>Current quest:</b> ${licText(q.job)} (${q.have}/${q.need}).` : ''}</p>`,
      choices: [...Object.entries(LIFE_JOBS).filter(([id]) => !lifeOf(p, id).lic).map(([id, j]) => ({ label: `${j.icon} ${j.name} license quest`, sub: licText(id), value: id, disabled: !!q })),
        ...(q ? [{ label: 'Drop the current quest', value: '__drop' }] : []), { label: 'Leave', value: null }] });
    if (!v) return;
    if (v === '__drop') { p.licQuest = null; continue; }
    p.licQuest = { job: v, need: LIFE.licenseGoal[LIFE_JOBS[v].kind], have: 0 };
    log(`<b>${esc(p.name)}</b> takes the ${LIFE_JOBS[v].name} license quest.`);
    return;
  }
}
// your sheet: life jobs past Lv 1, materials and trade goods
function lifeSheet(p) {
  const jobs = Object.entries(p.life || {}).filter(([, L]) => L.lv > 1 || L.lic), mats = Object.entries(p.mats || {}).filter(([, n]) => n > 0), goods = Object.entries(p.goods || {}).filter(([, n]) => n > 0);
  if (!jobs.length && !mats.length && !goods.length && !p.botany) return '';
  return `<div class="inv mats" title="Life jobs, materials and goods">${jobs.map(([id, L]) => `<span class="none" title="${LIFE_JOBS[id].name}">${LIFE_JOBS[id].icon} ${L.lv}${L.lic ? '📜' : ''}</span>`).join('')}${mats.map(([k, n]) => `<span class="mat" title="${matName(k)}">${icoHtml(k) || `${matName(k)} `}${n}</span>`).join('')}${goods.map(([k, n]) => `<span class="mat">${GOODS[k.replace('+', '')].name}${k.endsWith('+') ? ' ✨' : ''} ×${n}</span>`).join('')}</div>`;
}
''')
rep("    opts.push({ label: '🛠️ Workshop', sub: 'Process materials, craft items and gear, take a paid commission.', value: 'workshop' });",
    "    opts.push({ label: '🛠️ Workshop', sub: 'Craft with your life jobs, sell goods, repair gear, take a paid commission.', value: 'workshop' });\n    opts.push({ label: '📜 Guild Hall', sub: 'Life-job levels, ranks and Guild License quests.', value: 'guild' });")
rep('    if (v === \'workshop\') await workshop(p);\n', "    if (v === 'workshop') await workshop(p);\n    if (v === 'guild') await guildHall(p);\n")
rep('    <div class="inv">${Object.keys(counts).length ? Object.entries(counts).map(([id, n]) => `<button type="button" data-item="${id}">${icoHtml(id)}${itemName(id)}${n > 1 ? ` ×${n}` : \'\'}</button>`).join(\'\') : \'<span class="none">No items</span>\'}</div>${Object.values(p.mats || {}).some((n) => n > 0) || p.botany ? `<div class="inv mats" title="Materials (Botanist Lv ${(p.botany && p.botany.lv) || 1})"><span class="none">🌿 Lv ${(p.botany && p.botany.lv) || 1}</span>${Object.entries(p.mats || {}).filter(([, n]) => n > 0).map(([k, n]) => `<span class="mat">${icoHtml(k)}${n}</span>`).join(\'\')}</div>` : \'\'}`;',
    '    <div class="inv">${Object.keys(counts).length ? Object.entries(counts).map(([id, n]) => `<button type="button" data-item="${id}">${icoHtml(id)}${itemName(id)}${n > 1 ? ` ×${n}` : \'\'}</button>`).join(\'\') : \'<span class="none">No items</span>\'}</div>${lifeSheet(p)}`;')
rep("${g ? `${g.name}` : '—'}</span>`; }).join('')}</div>", "${g ? `${g.name}${wornOut(p, sl) ? ' 🔧' : ''}` : '—'}</span>`; }).join('')}</div>")
rep("const itemName = (id) => CONFIRMED.shop.find((s) => s.id === id)?.name || id;", "const itemName = (id) => CONFIRMED.shop.find((s) => s.id === id)?.name || FOOD[id]?.name || id;")
rep("  else if (id === 'rosemary') { takeItem(p, id); p.buffs.def = PROVISIONAL.buffTurns; log('You chew a Rosemary sprig. DEF up.'); natureBond(p); }",
    "  else if (id === 'rosemary') { takeItem(p, id); p.buffs.def = PROVISIONAL.buffTurns; log('You chew a Rosemary sprig. DEF up.'); natureBond(p); }\n  else if (FOOD[id]) { const f = FOOD[id]; takeItem(p, id); const h = heal(p, p.maxHp * f.hp); if (f.toll) changeToll(p, f.toll, f.name); log(`You eat the ${f.name} (+${h} HP${f.toll ? `, Toll +${f.toll}` : ''}).`); }")
# wear: worn-out gear gives no stats; every fight wears it; equipping a piece resets its wear
rep('  if (p.gear) for (const id of Object.values(p.gear)) { const g = id && gearById(id); if (g && g[stat]) v += g[stat]; }',
    '  if (p.gear) for (const [slot, id] of Object.entries(p.gear)) { const g = id && gearById(id); if (g && g[stat] && (stat === \'hp\' || !wornOut(p, slot))) v += g[stat]; }')
rep('  try { return await fight(p, foe, opts); } finally { for (const x of [p, foe, ...(opts.allies || [])]) battleReset(x); }',
    '  try { return await fight(p, foe, opts); } finally { for (const x of [p, foe, ...(opts.allies || [])]) { battleReset(x); wearGear(x); } }')
rep('  p.gear[g.slot] = g.id;\n', '  p.gear[g.slot] = g.id;\n  if (p.wear) p.wear[g.slot] = 0;\n')
rep('  monsterDrops(p, foe);\n', "  stat(p).fightCoin = (stat(p).fightCoin || 0) + (choice === 'reap' ? c : Math.floor(c / 2)); // life-job income is weighed against this\n  monsterDrops(p, foe);\n")
rep("c.imageSmoothingEnabled = false; c.drawImage(im, ITEM_ICONS[GATHER_KINDS[g.kind].icon] * 16, 0, 16, 16, 12, 12, 40, 40); tex.needsUpdate = true;",
    "const K = GATHER_KINDS[g.kind]; if (K.icon) { c.imageSmoothingEnabled = false; c.drawImage(im, ITEM_ICONS[K.icon] * 16, 0, 16, 16, 12, 12, 40, 40); } else { c.font = '34px serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(K.emoji, 32, 35); } tex.needsUpdate = true;")

# ---------------------------------------------------------------- 7. monster stat ranges
cut("function monsterFor(tier, region = 'heart', who = ACTOR) {", 'function miniBoss(townIdx) {', r'''// HANDOFF_1122 · monster stat ranges (handoff §6). The handoff's numbers use their own scale (a Lv 1 monster has ATK 8-12)
// while the game's fighters start at HP 100 and ATK 2, so every range is converted once with HANDOFF_SCALE. The bands
// (Low 1-5, Mid 6-12, High 13+) and where a monster sits inside its band come straight from the handoff.
const MONSTER_TIERS = [
  { name: 'Low', lv: [1, 5], hp: [20, 40], atk: [8, 12], def: [6, 10], exp: [10, 20], money: [5, 15] },
  { name: 'Mid', lv: [6, 12], hp: [45, 90], atk: [14, 22], def: [10, 20], exp: [25, 50], money: [15, 40] },
  { name: 'High', lv: [13, 20], hp: [90, 160], atk: [22, 35], def: [18, 30], exp: [55, 110], money: [40, 80] },
];
const HANDOFF_SCALE = { hp: 2.5, atk: 0.25, def: 0.25, exp: 1, money: 4 };
function monsterStats(lv) {
  const t = MONSTER_TIERS.find((x) => lv <= x.lv[1]) || MONSTER_TIERS[MONSTER_TIERS.length - 1];
  const k = Math.min(1, Math.max(0, (lv - t.lv[0]) / (t.lv[1] - t.lv[0])));
  const at = ([a, b]) => a + (b - a) * Math.min(1, Math.max(0, k + rand(-0.15, 0.15)));
  return { tier: t.name, hp: Math.round(at(t.hp) * HANDOFF_SCALE.hp), atk: Math.max(1, Math.round(at(t.atk) * HANDOFF_SCALE.atk)), def: Math.max(1, Math.round(at(t.def) * HANDOFF_SCALE.def)),
    exp: Math.round(at(t.exp) * HANDOFF_SCALE.exp), coin: t.money.map((v) => Math.round(v * HANDOFF_SCALE.money)) };
}
// tier 0: an ordinary monster; 1: a strong one (+3 levels); 2: a lair boss (+6)
function monsterFor(tier, region = 'heart', who = ACTOR) {
  const R = REGIONS[region] || REGIONS.heart, m = R.mod;
  const plv = (who && who.lv) || 1;
  const lv = 1 + R.lv + Math.floor((plv - 1) * 0.75) + Math.floor(S.round / 15) + 3 * tier;
  const st = monsterStats(lv), hp = st.hp + (m.hp || 0);
  return withRole({ lv, tierName: st.tier, art: tier ? 7 : region === 'mountains' || region === 'moor' ? 8 : GOBLIN, name: pick(BESTIARY[region][tier ? 1 : 0]), region, hp, maxHp: hp,
    atk: st.atk + (m.atk || 0), def: st.def + (m.def || 0), int: 1 + Math.floor(lv / 4) + (m.int || 0), spd: 2 + Math.floor(lv / 5) + (m.spd || 0), coin: st.coin, exp: st.exp, kind: 'monster', ess: CONFIRMED.essence.monster, sanity: 0 });
}
''')

# ---------------------------------------------------------------- 8. town guardian (handoff §7)
rep("title: isCad ? 'Cadenza holds this town' : `${TOWN_INFO[i].boss} holds this town`,",
    "title: isCad ? 'Cadenza holds this town' : `${TOWN_INFO[i].boss}, the Town Guardian, holds this town`,")

# ---------------------------------------------------------------- 9. styles, rule checks, notes
rep('.tb-mark {', '.tb-perfect { position: absolute; top: 0; bottom: 0; background: rgba(255,255,255,.6); box-shadow: 0 0 10px #fff; }\n.lifetab { width: 100%; border-collapse: collapse; font-size: .88em; margin: 4px 0 10px; }\n.lifetab th, .lifetab td { padding: 3px 6px; border-bottom: 1px solid rgba(255,255,255,.08); text-align: left; }\n.tb-mark {')
rep("  p.toll = -9; changeToll(p, -5);", r'''  { // HANDOFF_1122
    const m = buildMap(), d = bfs(m, 0);
    ok('Hex map: Crownhold is 19 hexes, every town 7 (square + 6 facilities)', m.filter((n) => n.type === 'capital' || n.part === 0).length === 19 && TOWN_INFO.every((_, i) => m.filter((n) => n.town === i).length === 7 && m.filter((n) => n.town === i && n.part != null).map((n) => n.type).sort().join() === [...TOWN_FACILITIES].sort().join()));
    ok('Hex map: neighbours are mutual, at most six, and every hex but Deep Water can be reached', m.every((n) => n.adj.length <= 6 && n.adj.every((j) => m[j].adj.includes(n.id))) && m.every((n) => n.terrain === 'deep' || d[n.id] < Infinity));
    ok('Hex map: every terrain appears (Dungeon Floor with the portals)', Object.keys(TERRAIN).every((k) => k === 'dungeon' || m.some((n) => n.terrain === k)));
    const g = placeSpecials(buildMap());
    ok('Special hexes: the Season 0 counts, and Dungeon Floor by a portal', Object.entries(SPECIAL_HEXES).every(([k, c]) => g.filter((n) => n.type === k).length === c) && g.some((n) => n.terrain === 'dungeon'));
    const w = Object.assign(newPlayer('W', COLORS[0], false), { node: 0 }), keepRoam = t.roamers; t.roamers = [];
    const water = t.nodes.find((n) => n.terrain === 'water' && n.adj.some((j) => t.nodes[j].terrain !== 'water'));
    w.node = water.adj.find((j) => t.nodes[j].terrain !== 'water');
    const r1 = hexReach(w, 1).cost, r6 = hexReach(w, 6).cost;
    ok('Hex movement: up to the roll in any direction; Water costs 2; Deep Water is blocked', !r1.has(water.id) && hexReach(w, 2).cost.get(water.id) === 2 && [...r6.keys()].every((id) => t.nodes[id].terrain !== 'deep') && [...r1.keys()].every((id) => t.nodes[w.node].adj.includes(id)));
    t.roamers = keepRoam;
    ok('Towns are safe: no roaming villains on town hexes', t.nodes.filter(roamable).every((n) => !safeHex(n)));
    ok('Life jobs: 3 gathering and 8 crafting', Object.values(LIFE_JOBS).filter((j) => j.kind === 'gather').length === 3 && Object.values(LIFE_JOBS).filter((j) => j.kind === 'craft').length === 8);
    const lj = newPlayer('L', COLORS[0], false); lifeOf(lj, 'blacksmith').lv = 10;
    ok('Mastery = Job Lv × 2 + gear + rank; no rank before the license', mastery(lj, 'blacksmith') === 20 && (lifeOf(lj, 'blacksmith').lic = true) && mastery(lj, 'blacksmith') === 25 && ((lj.tools = { craft: 6 }), mastery(lj, 'blacksmith') === 31));
    ok('Skill checks: Lv 1-8 percentage, 9-16 choice, 17+ Timing Box, Mastery ≥ difficulty + 20 forces Quick Craft', checkKind(newPlayer('K', COLORS[0], false), { job: 'armorer', lv: 3 }) === 'pct' && checkKind(newPlayer('K', COLORS[0], false), { job: 'armorer', lv: 12 }) === 'choice' && checkKind(newPlayer('K', COLORS[0], false), { job: 'armorer', lv: 17 }) === 'box' && checkKind(lj, { job: 'blacksmith', lv: 2 }) === 'force');
    const u = newPlayer('U', COLORS[0], false); lifeExp(u, 'weaver', 9999);
    ok('Without a Guild License a life job stops at Lv 5', lifeOf(u, 'weaver').lv === LIFE.unlicensedCap && !recipeOpen(u, LIFE_RECIPES.find((r) => r.out === 'silkscarf')));
    const lo = monsterStats(1), mid = monsterStats(9), hi = monsterStats(16);
    ok('Monster stats follow the handoff tiers (Low/Mid/High), converted once', lo.tier === 'Low' && mid.tier === 'Mid' && hi.tier === 'High' && lo.hp >= 20 * HANDOFF_SCALE.hp && lo.hp <= 40 * HANDOFF_SCALE.hp && hi.atk >= Math.round(22 * HANDOFF_SCALE.atk) && mid.hp < hi.hp);
    const wg = Object.assign(newPlayer('G', COLORS[0], false), { gear: { weapon: 'ironsword' } }); const a0 = eff(wg, 'atk'); for (let i = 0; i < WEAR.max; i++) wearGear(wg);
    ok('Worn-out gear gives nothing until repaired', eff(wg, 'atk') === a0 - 2 && repairCost(wg) > 0 && (wg.bronze = 999) && repairGear(wg) && eff(wg, 'atk') === a0);
  }
  p.toll = -9; changeToll(p, -5);''')
rep("<h4>Left out on purpose</h4><ul><li>The hex-grid map and terrain, the 11 life jobs with Guild Licenses and Mastery, and the handoff's monster stat ranges (they use a different number scale). Advanced jobs,",
    "<h4>Season 0 handoff, 22 Nov</h4><ul><li>Hex map: ${HEX.radius}-ring hex grid with twelve terrains. Towns are 7 hexes (square, Item/Equipment/Magic shops, Workshop, Guild Hall, Hotel), Crownhold 19. Roll 1-6 and walk up to that many hexes; Water costs 2, Deep Water is blocked; only the hex you stop on does anything (Poison Marsh poisons, Lava burns, Snow shortens the next roll, towns are safe). Special hexes per game: ${Object.entries(SPECIAL_HEXES).map(([k, n]) => `${SPACE_NAME[k] || k} ${n}`).join(', ')}.</li><li>Life jobs: 3 gathering + 8 crafting jobs, Guild License quests, Mastery (Job Lv × 2 + gear + rank), ranks Novice to Grandmaster, percentage or Timing Box checks, High Grade, 50% material loss on a failed craft, ${Math.round(LIFE.marketTax * 100)}% market tax, gear repairs, and a soft cap that halves sale prices when life income passes ${LIFE.incomeShare * 100}% of fight income.</li><li>Monsters follow the handoff's Low/Mid/High stat ranges, converted to this game's scale (HP ×${HANDOFF_SCALE.hp}, ATK and DEF ×${HANDOFF_SCALE.atk}, money ×${HANDOFF_SCALE.money}).</li></ul>\n    <h4>Left out on purpose</h4><ul><li>Advanced jobs,")

open(f, 'w', encoding='utf8', newline='').write(s)
print('ok', len(s))
