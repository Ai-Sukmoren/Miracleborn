# 22 Nov 2026: the hex map looks more natural. Lone hexes (one-hex lakes, specks of marsh or ruin) take their neighbours'
# terrain, so the land forms regions; town and Crownhold hexes are paved with cobblestones; plain hexes get grass tufts
# and desert hexes stones. Run after apply_pvp_skin_hexlook.py: python tools/patches/apply_hexlook2.py
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'HEXLOOK2' in s:
    raise SystemExit('already applied')


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)


rep("  // neighbours; Deep Water is blocked, so nothing links to it. Monsters follow the terrain.\n", r'''  // HEXLOOK2 · smooth the wilds into regions: a lone hex (a one-hex lake, a speck of marsh or ruin) takes the terrain most of
  // its neighbours have. Lava pools and Deep Water stay as they are.
  const wild = (n) => n.type === 'battle' && n.terrain !== 'deep' && n.terrain !== 'lava';
  for (let pass = 0; pass < 2; pass++) {
    const next = nodes.map((n) => n.terrain);
    for (const n of nodes) {
      if (!wild(n)) continue;
      const around = HEX_DIRS.map(([dq, dr]) => get(n.q + dq, n.r + dr)).filter((m) => m && m.terrain !== 'town' && m.terrain !== 'deep');
      const same = around.filter((m) => m.terrain === n.terrain).length, need = ['marsh', 'water', 'ruin'].includes(n.terrain) ? 2 : 1;
      if (around.length < 3 || same >= need) continue;
      const tally = {}; around.forEach((m) => { if (m.terrain !== 'lava') tally[m.terrain] = (tally[m.terrain] || 0) + 1; });
      const best = Object.keys(tally).sort((a, b) => tally[b] - tally[a])[0]; if (best) next[n.id] = best;
    }
    nodes.forEach((n, i) => { if (wild(n)) n.terrain = next[i]; });
  }
  // neighbours; Deep Water is blocked, so nothing links to it. Monsters follow the terrain.
''')
# cobblestones on town and Crownhold hexes
rep("      ${kind === 'land' ? 'diffuseColor.rgb *=", r'''      ${kind === 'town' ? `vec2 st = vHexW.xz * vec2(0.16, 0.24); st.x += mod(floor(st.y), 2.0) * 0.5;
      vec2 cell = floor(st), fs = fract(st);
      float mortar = 1.0 - smoothstep(0.03, 0.1, min(min(fs.x, 1.0 - fs.x) * 1.6, min(fs.y, 1.0 - fs.y)));
      float tone = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
      diffuseColor.rgb *= (0.8 + tone * 0.28) * (0.86 + fine * 0.22) * mix(1.0, 0.6, mortar * (1.0 - side)) * mix(1.0, 0.62, rim) * mix(1.0, 0.5, side);`
        : kind === 'land' ? 'diffuseColor.rgb *=''')
rep("      const kindOf = (n) => (n.terrain === 'water' || n.terrain === 'deep' ? 'water' : n.terrain === 'lava' ? 'lava' : 'land');",
    "      const kindOf = (n) => (n.terrain === 'water' || n.terrain === 'deep' ? 'water' : n.terrain === 'lava' ? 'lava' : n.terrain === 'town' ? 'town' : 'land');")
rep("      for (const kind of ['land', 'water', 'lava']) {", "      for (const kind of ['land', 'town', 'water', 'lava']) {")
rep("m.customProgramCacheKey = () => `mb-hex-${kind}-v2`;", "m.customProgramCacheKey = () => `mb-hex-${kind}-v3`;")
# grass on the plains, stones in the desert
rep("      const DECOR = { forest: [NAT.oak, 2, 30],", "      const DECOR = { plain: [NAT.grass, 1, 11], desert: [NAT.rock, 1, 9], forest: [NAT.oak, 2, 30],")
# Deep Water sinks to sea level and blends into the ocean (it can't be walked on anyway)
rep("water: -5, deep: -7,", "water: -5, deep: -10,")
open(f, 'w', encoding='utf8', newline='').write(s)
print('ok', len(s))
