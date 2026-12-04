import sys, re
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ===================================================== regions and a richer road network (game logic)
rep("""const RING_SEG = [3, 2, 3, 4, 3, 2, 3, 4]; // spaces between town i and i+1""", """const RING_SEG = [3, 2, 3, 4, 3, 2, 3, 4]; // spaces between town i and i+1
// Caldoria's lands around Crownhold: the coast and open sea to the south, jungle to the west, mountains to the
// north and moor to the east. Each has its own monsters. (Region names are descriptive placeholders.)
const REGIONS = {
  heart: { name: 'Heartland', color: '#c7a4ff', lv: 0, mod: {} },
  coast: { name: 'Coast', color: '#8fd6ea', lv: 0, mod: { int: 1 } },
  jungle: { name: 'Jungle', color: '#7fd38a', lv: 0, mod: { spd: 2 } },
  mountains: { name: 'Mountains', color: '#dfe6f2', lv: 1, mod: { def: 1, hp: 30 } },
  moor: { name: 'Moor', color: '#e0a066', lv: 0, mod: { atk: 1 } },
};
const BESTIARY = {
  heart: [['Hollow Shade', 'Hollow Hound', 'Hollow Moth'], ['Failed Experiment', 'Siren Shade']],
  coast: [['Brine Hollow', 'Reef Crawler', 'Gull Wraith'], ['Drowned Bellbuoy', 'Tidewrack Experiment']],
  jungle: [['Vine Hollow', 'Thornback Hound', 'Orchid Mimic'], ['Overgrown Experiment', 'Canopy Stalker']],
  mountains: [['Rime Hollow', 'Crag Ram', 'Cliff Harpy'], ['Avalanche Golem', 'Frostbitten Experiment']],
  moor: [['Ash Hollow', 'Heath Hound', 'Lantern Moth'], ['Scarecrow Experiment', 'Barrow Knight']],
};
const REGION_CENTER = { coast: 105, jungle: 195, mountains: 285, moor: 15 };
function regionAt(x, y) {
  const dx = x - 500, dy = y - 500;
  if (Math.hypot(dx, dy) < 150) return 'heart';
  const deg = ((Math.atan2(dy, dx) * 180) / Math.PI + 360) % 360;
  if (deg >= 60 && deg < 150) return 'coast';
  if (deg >= 150 && deg < 240) return 'jungle';
  if (deg >= 240 && deg < 330) return 'mountains';
  return 'moor';
}""")

old_build = s[s.index("function buildMap() {"):s.index("function bfs(nodes, from) {")]
new_build = """function buildMap() {
  const nodes = [];
  const add = (n) => { n.id = nodes.length; n.adj = []; n.region = regionAt(n.x, n.y); nodes.push(n); return n; };
  const link = (a, b) => { a.adj.push(b.id); b.adj.push(a.id); };
  const C = 500, R = 390, RI = 215;
  const capital = add({ type: 'capital', x: C, y: C, label: 'Crownhold' });
  const towns = TOWN_INFO.map((t, i) => {
    const a = Math.PI / 2 + (i * Math.PI * 2) / 8; // village at the bottom, then clockwise
    return add({ type: 'town', town: i, x: C + Math.cos(a) * R, y: C + Math.sin(a) * R, label: t.label });
  });
  // the outer road joining the eight towns
  let k = 0;
  for (let i = 0; i < 8; i++) {
    const A = towns[i], B = towns[(i + 1) % 8];
    const a0 = Math.PI / 2 + (i * Math.PI * 2) / 8, a1 = a0 + (Math.PI * 2) / 8;
    let prev = A;
    for (let s = 1; s <= RING_SEG[i]; s++) {
      const a = a0 + ((a1 - a0) * s) / (RING_SEG[i] + 1);
      const wob = (s % 2 ? 1 : -1) * 18;
      const n = add({ type: SPACE_CYCLE[k++ % SPACE_CYCLE.length], x: C + Math.cos(a) * (R + wob), y: C + Math.sin(a) * (R + wob) });
      link(prev, n); prev = n;
    }
    link(prev, B);
  }
  // an inner loop of twelve waypoints around the capital
  const INNER = ['battle', 'event', 'battle', 'chest', 'battle', 'trap'];
  const inner = [];
  for (let j = 0; j < 12; j++) {
    const a = Math.PI / 2 + (j * Math.PI * 2) / 12;
    const r = RI + (j % 2 ? 12 : -12);
    inner.push(add({ type: INNER[j % INNER.length], x: C + Math.cos(a) * r, y: C + Math.sin(a) * r }));
  }
  inner.forEach((n, j) => link(n, inner[(j + 1) % 12]));
  // four gates out of Crownhold onto the inner loop
  [2, 5, 8, 11].forEach((j, q) => {
    const mid = add({ type: q % 2 ? 'event' : 'battle', x: C + (inner[j].x - C) * 0.5, y: C + (inner[j].y - C) * 0.5 });
    link(capital, mid); link(mid, inner[j]);
  });
  // roads from the inner loop out to seven towns; the eighth, Far Town, can only be reached along the outer road
  const CONNECT = [[0, 0], [1, 1], [2, 3], [3, 4], [4, 6], [5, 7], [6, 9]];
  CONNECT.forEach(([t, j], q) => {
    let prev = inner[j];
    for (let s = 1; s <= 2; s++) {
      const f = s / 3;
      const bend = (s === 1 ? 1 : -1) * 14 * (q % 2 ? 1 : -1);
      const n = add({ type: (q + s) % 3 === 0 ? 'chest' : (q + s) % 3 === 1 ? 'battle' : 'event', x: inner[j].x + (towns[t].x - inner[j].x) * f + bend, y: inner[j].y + (towns[t].y - inner[j].y) * f - bend * 0.5 });
      link(prev, n); prev = n;
    }
    link(prev, towns[t]);
  });
  return nodes;
}
"""
s = s.replace(old_build, new_build)

rep("""function monsterFor(tier) {
  const r = S.round;
  const lv = Math.floor(r / 6);
  const T = [
    { name: pick(['Hollow Shade', 'Hollow Hound', 'Hollow Moth']), hp: 60, atk: 2, def: 1, int: 1, spd: 2, coin: [40, 80], exp: 22 },
    { name: pick(['Failed Experiment', 'Hollow Brute', 'Siren Shade']), hp: 110, atk: 3, def: 2, int: 2, spd: 2, coin: [120, 240], exp: 40 },
  ][tier];
  return { ...T, hp: T.hp + lv * 15, maxHp: T.hp + lv * 15, atk: T.atk + Math.floor(lv / 1.5), def: T.def + Math.floor(lv / 2), kind: 'monster', ess: CONFIRMED.essence.monster, sanity: 0 };
}""", """function monsterFor(tier, region = 'heart') {
  const R = REGIONS[region] || REGIONS.heart;
  const lv = Math.floor(S.round / 6) + R.lv;
  const T = [
    { hp: 60, atk: 2, def: 1, int: 1, spd: 2, coin: [40, 80], exp: 22 },
    { hp: 110, atk: 3, def: 2, int: 2, spd: 2, coin: [120, 240], exp: 40 },
  ][tier];
  const m = R.mod;
  const hp = T.hp + lv * 15 + (m.hp || 0);
  return { ...T, name: pick(BESTIARY[region][tier]), region, hp, maxHp: hp, atk: T.atk + Math.floor(lv / 1.5) + (m.atk || 0), def: T.def + Math.floor(lv / 2) + (m.def || 0), int: T.int + (m.int || 0), spd: T.spd + (m.spd || 0), exp: T.exp + R.lv * 8, kind: 'monster', ess: CONFIRMED.essence.monster, sanity: 0 };
}""")
rep("""    const foe = monsterFor(S.round > 12 && Math.random() < 0.4 ? 1 : 0);
    log(`<b>${esc(p.name)}</b> meets a ${foe.name}.`);""", """    const region = n.region || 'heart';
    const foe = monsterFor((S.round > 12 && Math.random() < 0.4) || (region === 'mountains' && Math.random() < 0.3) ? 1 : 0, region);
    log(`<b>${esc(p.name)}</b> meets a ${foe.name} in the ${REGIONS[region].name}.`);""")
rep("""<p class="kicker">${foe.kind === 'monster' ? 'Battle' :""", """<p class="kicker">${foe.kind === 'monster' ? `Battle · ${REGIONS[foe.region || 'heart'].name}` :""")
rep("""  const c = f.kind === 'mini' ? '#e892b6' : f.kind === 'labboss' ? '#d1a94e' : '#8f86c4';""", """  const c = f.kind === 'mini' ? '#e892b6' : f.kind === 'labboss' ? '#d1a94e' : f.region ? REGIONS[f.region].color : '#8f86c4';""")

# ===================================================== 3D: terrain, sea, vegetation, roads that follow the land
start = s.index("  // the ground: a dark disc")
end = s.index("  // stars: small geometric points")
s = s[:start] + """  // the land: one height field shared by the terrain, the roads, the spaces and the pieces
  const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const noise = (x, z) => Math.sin(x * 0.013 + 1.3) * Math.cos(z * 0.011 - 0.7) * 0.5 + Math.sin((x + z) * 0.027) * 0.25 + Math.sin(x * 0.051 - z * 0.043) * 0.125 + Math.cos(x * 0.09 + z * 0.07) * 0.06;
  const ridge = (x, z) => 1 - Math.abs(Math.sin(x * 0.021 + Math.cos(z * 0.017) * 1.7));
  const angw = (deg, c) => { let d = Math.abs(deg - c) % 360; if (d > 180) d = 360 - d; return d < 90 ? 0.5 + 0.5 * Math.cos((Math.PI * d) / 90) : 0; };
  function weights(X, Z) {
    const deg = ((Math.atan2(Z, X) * 180) / Math.PI + 360) % 360;
    const r = Math.hypot(X, Z);
    const k = ss(90, 220, r); // the heartland keeps the centre
    return { coast: angw(deg, 105) * k, jungle: angw(deg, 195) * k, mountains: angw(deg, 285) * k, moor: angw(deg, 15) * k, r };
  }
  function H(X, Z) {
    const w = weights(X, Z), r = w.r;
    const n = noise(X, Z);
    let h = 10 + 6 * n;
    h += w.mountains * (30 + 190 * ss(200, 600, r)) * (0.7 + 0.45 * ridge(X, Z));
    h += w.jungle * (14 + 18 * (n * 0.5 + 0.5));
    h += w.moor * (5 + 9 * n);
    h -= w.coast * 75 * ss(430, 580, r);
    h += 20 * (1 - ss(60, 170, r)); // Crownhold's plateau
    h -= (1 - w.mountains) * 90 * ss(600, 760, r); // the land ends in sea, except the mountains
    h += w.mountains * 60 * ss(600, 760, r);
    return h;
  }
  const C3 = (hex) => new T.Color(hex);
  const PAL = { sand: C3(0xcdb27c), heart: C3(0x5d8a49), coast: C3(0x79a457), jungle: C3(0x285c33), jungle2: C3(0x3f7d3a), moor: C3(0x7d6c54), heather: C3(0x6c5476), rock: C3(0x6f6a78), snow: C3(0xeef2f8), cliff: C3(0x545062) };
  function groundColor(X, Z, h, slope) {
    const w = weights(X, Z), n = noise(X * 2.1, Z * 1.7);
    const c = PAL.heart.clone().multiplyScalar(Math.max(0, 1 - w.coast - w.jungle - w.mountains - w.moor));
    c.add(PAL.coast.clone().multiplyScalar(w.coast));
    c.add((n > 0 ? PAL.jungle : PAL.jungle2).clone().multiplyScalar(w.jungle));
    c.add((n > 0.1 ? PAL.heather : PAL.moor).clone().multiplyScalar(w.moor));
    c.add(PAL.rock.clone().lerp(PAL.cliff, Math.max(0, n)).multiplyScalar(w.mountains));
    if (slope > 0.9) c.lerp(PAL.cliff, Math.min(1, (slope - 0.9) * 1.5));
    if (h > 118) c.lerp(PAL.snow, ss(118, 150, h));
    if (h < 5) c.lerp(PAL.sand, ss(5, 0, h));
    return c;
  }
  const terrain = (() => {
    const geo = new T.PlaneGeometry(1600, 1600, 200, 200);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position, cols = [];
    for (let i = 0; i < pos.count; i++) pos.setY(i, H(pos.getX(i), pos.getZ(i)));
    geo.computeVertexNormals();
    const nor = geo.attributes.normal;
    for (let i = 0; i < pos.count; i++) { const slope = Math.sqrt(1 - nor.getY(i) ** 2) * 1.6; const c = groundColor(pos.getX(i), pos.getZ(i), pos.getY(i), slope); cols.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new T.Float32BufferAttribute(cols, 3));
    const m = new T.Mesh(geo, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.02, flatShading: true }));
    m.receiveShadow = true;
    scene.add(m);
    return m;
  })();
  // the sea, gently moving
  const sea = (() => {
    const geo = new T.PlaneGeometry(4000, 4000, 70, 70);
    geo.rotateX(-Math.PI / 2);
    const m = new T.Mesh(geo, new T.MeshStandardMaterial({ color: 0x1c5a8c, roughness: 0.2, metalness: 0.25, transparent: true, opacity: 0.86, flatShading: true }));
    m.position.y = 0;
    scene.add(m);
    const base = geo.attributes.position.array.slice();
    let tick = 0;
    return { update(time) { if (++tick % 2) return; const a = geo.attributes.position.array; for (let i = 0; i < a.length; i += 3) a[i + 1] = Math.sin(base[i] * 0.012 + time * 1.1) * 2.2 + Math.cos(base[i + 2] * 0.015 + time * 0.8) * 2.2; geo.attributes.position.needsUpdate = true; geo.computeVertexNormals(); } };
  })();
  const HN = (n) => H(n.x - 500, n.y - 500);
""" + s[end:]

# vegetation + roads that follow the land, inside build()
old_roads = s[s.index("    // roads\n    const seen = new Set();"):s.index("    for (const n of S.nodes) {\n      const p = W(n);")]
new_roads = """    // roads follow the ground between spaces
    const seen = new Set();
    const roadMat = mat(0xb3a07a, { roughness: 0.85, emissive: 0x241c0e });
    const segs = [];
    for (const n of S.nodes) for (const m of n.adj) {
      const key = n.id < m ? `${n.id}-${m}` : `${m}-${n.id}`;
      if (seen.has(key)) continue; seen.add(key);
      const a = W(n), b = W(S.nodes[m]);
      segs.push([a.x, a.z, b.x, b.z]);
      const steps = Math.max(2, Math.ceil(a.distanceTo(b) / 14));
      const pts = [];
      for (let q = 0; q <= steps; q++) { const x = a.x + ((b.x - a.x) * q) / steps, z = a.z + ((b.z - a.z) * q) / steps; pts.push(new T.Vector3(x, Math.max(H(x, z), 1) + 3, z)); }
      const road = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), steps * 3, 4.2, 6, false), roadMat);
      road.castShadow = true; road.receiveShadow = true; root.add(road);
    }
    // trees, palms, pines and stones, kept off the roads and spaces
    const nearRoad = (x, z) => segs.some(([ax, az, bx, bz]) => { const dx = bx - ax, dz = bz - az; const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); return Math.hypot(ax + dx * t - x, az + dz * t - z) < 22; });
    const nearNode = (x, z) => S.nodes.some((n) => Math.hypot(n.x - 500 - x, n.y - 500 - z) < (n.type === 'town' ? 60 : n.type === 'capital' ? 110 : 30));
    const place = { jungle: [], pine: [], palm: [], stone: [], oak: [] };
    for (let i = 0; i < 5200; i++) {
      const x = (Math.random() - 0.5) * 1500, z = (Math.random() - 0.5) * 1500;
      const w = weights(x, z), h = H(x, z);
      if (h < 3 || w.r > 740) continue;
      let kind = null;
      if (w.jungle > 0.55 && Math.random() < 0.9) kind = 'jungle';
      else if (w.mountains > 0.5 && h < 112 && Math.random() < 0.45) kind = 'pine';
      else if (w.coast > 0.5 && h < 16 && Math.random() < 0.35) kind = 'palm';
      else if (w.moor > 0.5 && Math.random() < 0.3) kind = 'stone';
      else if (w.r < 300 && w.r > 130 && Math.random() < 0.08) kind = 'oak';
      if (!kind || place[kind].length > { jungle: 520, pine: 300, palm: 70, stone: 140, oak: 70 }[kind]) continue;
      if (nearNode(x, z) || nearRoad(x, z)) continue;
      place[kind].push([x, h, z, 0.75 + Math.random() * 0.6, Math.random() * Math.PI * 2]);
    }
    const inst = (geo, material, list, setup) => {
      if (!list.length) return;
      const im = new T.InstancedMesh(geo, material, list.length);
      const o = new T.Object3D();
      list.forEach((it, i) => { setup(o, it); o.updateMatrix(); im.setMatrixAt(i, o.matrix); });
      im.castShadow = true; im.receiveShadow = true;
      root.add(im);
    };
    const trunk = new T.CylinderGeometry(1.6, 2.4, 1, 6);
    const trunkMat = mat(0x5b4030, { roughness: 1 });
    inst(trunk, trunkMat, place.jungle, (o, [x, h, z, s]) => { o.position.set(x, h + 9 * s, z); o.scale.set(s, 18 * s, s); o.rotation.set(0, 0, 0); });
    inst(new T.IcosahedronGeometry(1, 0), mat(0x2f6e35, { roughness: 0.9, flatShading: true }), place.jungle, (o, [x, h, z, s, r]) => { o.position.set(x, h + 22 * s, z); o.scale.set(17 * s, 12 * s, 17 * s); o.rotation.set(0, r, 0); });
    inst(new T.IcosahedronGeometry(1, 0), mat(0x3f8a3c, { roughness: 0.9, flatShading: true }), place.jungle.filter((_, i) => i % 2), (o, [x, h, z, s, r]) => { o.position.set(x + 4, h + 30 * s, z - 3); o.scale.set(10 * s, 8 * s, 10 * s); o.rotation.set(r, r, 0); });
    inst(trunk, trunkMat, place.pine, (o, [x, h, z, s]) => { o.position.set(x, h + 4 * s, z); o.scale.set(s, 8 * s, s); o.rotation.set(0, 0, 0); });
    inst(new T.ConeGeometry(1, 1, 7), mat(0x2c4f3a, { roughness: 0.9, flatShading: true }), place.pine, (o, [x, h, z, s, r]) => { o.position.set(x, h + 22 * s, z); o.scale.set(10 * s, 32 * s, 10 * s); o.rotation.set(0, r, 0); });
    inst(trunk, mat(0x8a6a48, { roughness: 1 }), place.palm, (o, [x, h, z, s, r]) => { o.position.set(x, h + 13 * s, z); o.scale.set(0.8 * s, 26 * s, 0.8 * s); o.rotation.set(Math.sin(r) * 0.25, 0, Math.cos(r) * 0.25); });
    inst(new T.ConeGeometry(1, 1, 6, 1, true), mat(0x4f9a3e, { roughness: 0.9, flatShading: true, side: T.DoubleSide }), place.palm, (o, [x, h, z, s, r]) => { o.position.set(x + Math.cos(r) * 6 * s, h + 26 * s, z - Math.sin(r) * 6 * s); o.scale.set(14 * s, -6 * s, 14 * s); o.rotation.set(0, r, 0); });
    inst(new T.DodecahedronGeometry(1, 0), mat(0x7b7482, { roughness: 1, flatShading: true }), place.stone, (o, [x, h, z, s, r]) => { o.position.set(x, h + 2, z); o.scale.set(9 * s, 6 * s, 7 * s); o.rotation.set(r, r * 2, 0); });
    inst(trunk, trunkMat, place.oak, (o, [x, h, z, s]) => { o.position.set(x, h + 6 * s, z); o.scale.set(s, 12 * s, s); o.rotation.set(0, 0, 0); });
    inst(new T.IcosahedronGeometry(1, 1), mat(0x4e7f3c, { roughness: 0.9, flatShading: true }), place.oak, (o, [x, h, z, s]) => { o.position.set(x, h + 18 * s, z); o.scale.set(13 * s, 11 * s, 13 * s); o.rotation.set(0, 0, 0); });
"""
s = s.replace(old_roads, new_roads)

# everything placed on the ground
rep("""  const W = (n) => new T.Vector3(n.x - 500, 0, n.y - 500);""", """  const W = (n) => new T.Vector3(n.x - 500, Math.max(1, HN(n)), n.y - 500);""")
rep("""    const base = new T.Mesh(new T.CylinderGeometry(36, 40, 12, 8), mat(0x2c2650));
    base.position.y = 6; g.add(base);""", """    const base = new T.Mesh(new T.CylinderGeometry(36, 42, 52, 8), mat(0x4a4268, { roughness: 0.9 }));
    base.position.y = -14; g.add(base);""")
rep("""    const base = new T.Mesh(new T.CylinderGeometry(62, 70, 16, 12), mat(0x2b2550)); base.position.y = 8; g.add(base);""",
    """    const base = new T.Mesh(new T.CylinderGeometry(66, 78, 60, 12), mat(0x5a5280, { roughness: 0.9 })); base.position.y = -14; g.add(base);""")
rep("""        tiles[n.id] = { mesh: castle.group, top: 18 };""", """        tiles[n.id] = { mesh: castle.group, top: p.y + 18 };""")
rep("""const l = labelSprite('Crownhold', 28, '#f2ebdd'); l.position.set(p.x, 175, p.z);""", """const l = labelSprite('Crownhold', 28, '#f2ebdd'); l.position.set(p.x, p.y + 175, p.z);""")
rep("""l.position.set(p.x, 122, p.z); root.add(l);
        towns[n.town] = t; tiles[n.id] = { mesh: t.group, top: 12 };""", """l.position.set(p.x, p.y + 122, p.z); root.add(l);
        towns[n.town] = t; tiles[n.id] = { mesh: t.group, top: p.y + 12 };""")
rep("""        const tile = new T.Mesh(new T.CylinderGeometry(19, 22, 9, 6),""", """        const tile = new T.Mesh(new T.CylinderGeometry(19, 23, 30, 6),""")
rep("""        tile.position.y = 4.5; tile.castShadow = tile.receiveShadow = true; g.add(tile);""", """        tile.position.y = -6; tile.castShadow = tile.receiveShadow = true; g.add(tile);""")
rep("""        tiles[n.id] = { mesh: g, tile, top: 9 };""", """        tiles[n.id] = { mesh: g, tile, top: p.y + 9 };""")
rep("""      const a = arrow.clone(); a.position.set(n.x - 500, 48, n.y - 500); a.userData.base = 48; built.root.add(a); arrows.push(a);""",
    """      const y0 = Math.max(1, HN(n)) + 48;
      const a = arrow.clone(); a.position.set(n.x - 500, y0, n.y - 500); a.userData.base = y0; built.root.add(a); arrows.push(a);""")
rep("""    out.set(n.x - 500 + off, t ? t.top : 9, n.y - 500""", """    out.set(n.x - 500 + off, t ? t.top : 9 + HN(n), n.y - 500""")
rep("""    m.rotation.x = -Math.PI / 2; m.position.set(n.x - 500, 12, n.y - 500);""", """    m.rotation.x = -Math.PI / 2; m.position.set(n.x - 500, Math.max(1, HN(n)) + 12, n.y - 500);""")
rep("""const g = glow(new T.Color(color), 220, 0.9); g.position.set(n.x - 500, 70, n.y - 500);""", """const g = glow(new T.Color(color), 220, 0.9); g.position.set(n.x - 500, Math.max(1, HN(n)) + 70, n.y - 500);""")
rep("""    const v = new T.Vector3(n.x - 500, 40, n.y - 500).project(camera);""", """    const v = new T.Vector3(n.x - 500, Math.max(1, HN(n)) + 40, n.y - 500).project(camera);""")
rep("""t.tile.position.y = 4.5 + Math.abs(Math.sin(time * 4)) * 4; else if (t.tile) t.tile.position.y = 4.5;""", """t.tile.position.y = -6 + Math.abs(Math.sin(time * 4)) * 4; else if (t.tile) t.tile.position.y = -6;""")
# light and camera for a bigger, taller world
rep("""scene.add(new T.HemisphereLight(0x9d94e6, 0x24142e, 0.85));""", """scene.add(new T.HemisphereLight(0xb7c4ff, 0x2a1c30, 0.95));""")
rep("""  moon.position.set(-420, 900, 520);""", """  moon.position.set(-520, 1000, 620);""")
rep("""  Object.assign(moon.shadow.camera, { left: -620, right: 620, top: 620, bottom: -620, near: 100, far: 2400 });""", """  Object.assign(moon.shadow.camera, { left: -780, right: 780, top: 780, bottom: -780, near: 100, far: 3200 });""")
rep("""  const cam = { yaw: 0, pitch: 0.92, dist: 1250, target: new T.Vector3(0, 0, 40), tYaw: 0, tPitch: 0.92, tDist: 1250, tTarget: new T.Vector3(0, 0, 40) };""",
    """  const cam = { yaw: 0, pitch: 0.9, dist: 1420, target: new T.Vector3(0, 30, 50), tYaw: 0, tPitch: 0.9, tDist: 1420, tTarget: new T.Vector3(0, 30, 50) };""")
rep("""      if (focus && built) { cam.tTarget.copy(focus.group.position).multiplyScalar(0.55); cam.tTarget.y = 0; cam.tDist = Math.min(cam.tDist, 1100); focusUntil = now + 1400; focus = null; }
      if (now > focusUntil) { cam.tTarget.set(0, 0, 40); if (cam.tDist < 1000) cam.tDist += (1250 - cam.tDist) * dt; }""",
    """      if (focus && built) { const y = focus.group.position.y; cam.tTarget.copy(focus.group.position).multiplyScalar(0.6); cam.tTarget.y = y * 0.8; cam.tDist = Math.min(cam.tDist, 1150); focusUntil = now + 1400; focus = null; }
      if (now > focusUntil) { cam.tTarget.set(0, 30, 50); if (cam.tDist < 1300) cam.tDist += (1420 - cam.tDist) * dt; }""")
rep("""cam.tDist = clamp(cam.tDist + e.deltaY * 0.8, 650, 1700);""", """cam.tDist = clamp(cam.tDist + e.deltaY * 0.8, 600, 2000);""")
rep("""    sparks.update(dt);""", """    sparks.update(dt);
    sea.update(time);""")
rep("""for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, r = 80 + Math.random() * 480; pos[i * 3] = Math.cos(a) * r; pos[i * 3 + 1] = Math.random() * 260;""",
    """for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, r = 80 + Math.random() * 480; pos[i * 3] = Math.cos(a) * r; pos[i * 3 + 1] = 30 + Math.random() * 260;""")
rep("""if (pos[i * 3 + 1] > 280) pos[i * 3 + 1] = 0;""", """if (pos[i * 3 + 1] > 320) pos[i * 3 + 1] = 30;""")
# map notes
rep("""      <li>Town management: rebuild""", """      <li>The map has four regions around Crownhold (coast and sea, jungle, mountains, moor), each with its own monsters; mountain monsters are a level higher. Region names are descriptive placeholders.</li>
      <li>Town management: rebuild""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
