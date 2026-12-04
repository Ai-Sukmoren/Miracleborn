# 22 Nov 2026, after the Season 0 handoff patch (apply_handoff_1122.py):
#   - PvP is a real 1v1: the challenged player's Attack also uses the timing bar, so both players can land a Critical.
#   - Your skin shows in the game you're playing: picked up from your account each turn and when you resume, and the
#     Wardrobe opens in-game from your portrait. Online, the host is told so everyone sees it.
#   - The hex map's look: textured ground with a bevelled rim, glossy moving water, glowing lava, richer colours, and no
#     round stone drums under Crownhold and the towns.
# Run from the project folder: python tools/patches/apply_pvp_skin_hexlook.py
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'PVP_SKIN_HEXLOOK' in s:
    raise SystemExit('already applied')


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)


def cut(start, end, new):
    global s
    assert s.count(start) == 1, start[:80]
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


# ---------------------------------------------------------------- 1. PvP: both players time their Attack for a Critical
rep("    { label: '⚔️ Attack', sub: 'A normal hit.', value: 'attack', primary: true },",
    "    { label: '⚔️ Attack', sub: 'A normal hit. Stop the timing bar in the box for a Critical.', value: 'attack', primary: true, timed: true }, // PVP_SKIN_HEXLOOK")
rep("const f = M.pick; M.pick = null; M.opts = []; mirrorDraw(); f(o.value);",
    "const f = M.pick; M.pick = null; M.opts = []; mirrorDraw();\n    if (o.timed) timingBar(M.v.querySelector('.acts'), { kind: 'pvp' }, { job: M.d.me && M.d.me.job }).then((hit) => f(hit === 'crit' ? `${o.value}:crit` : o.value)); // your Attack can land a Critical too\n    else f(o.value);")
rep("  { const i = await rpc(d, 'duelMove', { opts: opts.map((c) => ({ label: c.label, sub: c.sub, disabled: c.disabled })), view: v }, () => -1); return opts[i] && !opts[i].disabled ? opts[i].value : null; }",
    "  { const r = await rpc(d, 'duelMove', { opts: opts.map((c) => ({ label: c.label, sub: c.sub, disabled: c.disabled, timed: c.timed })), view: v }, () => -1); const [i, c] = String(r).split(':'); const o = opts[+i]; return o && !o.disabled ? o.value + (c === 'crit' ? ':crit' : '') : null; }")
rep("""  if (!a || !ok.includes(a)) return null;
  return { act: a };""", """  const [act, c] = String(a || '').split(':'); // an Attack can come back as 'attack:crit' (the defender's timing bar)
  if (!ok.includes(act)) return null;
  return { act, crit: act === 'attack' && c === 'crit' };""")
rep("          xa = (d && d.act) || aiOffense(foe, p);", "          xa = (d && d.act) || aiOffense(foe, p);\n          foe.crit = !!(d && d.crit); // the other player stopped their timing bar in the box")
rep("      p.crit = false;\n", "      p.crit = false; foe.crit = false;\n")

# ---------------------------------------------------------------- 2. your skin in the game
rep("function wardrobe() {", r'''// your account's skin for your character, worn in the game you are playing: picked up every turn, when a saved game
// resumes, and after the Wardrobe. Online, the host is told, so every player sees it.
function syncMySkin() {
  if (!S || !ACC.user || !ACC.user.skinOf) return;
  const p = S.players[ME]; if (!p || !p.human) return;
  const av = avatarOf(p), want = ACC.user.skinOf[av] || null;
  if ((p.skin || null) === want || (want && !skinOk(want, av))) return;
  if (MP.role === 'client') { mpSend('host', { t: 'skin', skin: want }); return; }
  p.skin = want; save(); renderAll();
}
async function inGameWardrobe() {
  if (!ACC.user) { toastMsg('🎨 Sign in from the main menu to collect and wear skins.'); return; }
  await wardrobe(); syncMySkin();
}
function wardrobe() {''')
rep("  if (d.t === 'res') { const q = MP.pending.get(d.rid); if (q && q.pid === from) { MP.pending.delete(d.rid); q.res(d.value); } return; }\n",
    "  if (d.t === 'res') { const q = MP.pending.get(d.rid); if (q && q.pid === from) { MP.pending.delete(d.rid); q.res(d.value); } return; }\n  if (d.t === 'skin' && MP.started && S) { const q = S.players.find((x) => x.remote === from); if (q && (d.skin === null || skinOk(d.skin, avatarOf(q)))) { q.skin = d.skin; renderAll(); } return; } // a player changed skin mid-game\n")
rep("  const p = cur();\n  ACTOR = p;\n  busy = true;", "  syncMySkin();\n  const p = cur();\n  ACTOR = p;\n  busy = true;")
rep('    <div class="who"><span class="tok" style="background:${p.color}">',
    '    <div class="who"><span class="tok" role="button" tabindex="0" title="Wardrobe: change your skin" style="background:${p.color};cursor:pointer">')
rep("  document.querySelectorAll('#sheet [data-item]').forEach((b) => b.addEventListener('click', () => useItemMenu(b.dataset.item)));\n",
    "  document.querySelectorAll('#sheet [data-item]').forEach((b) => b.addEventListener('click', () => useItemMenu(b.dataset.item)));\n  { const t = document.querySelector('#sheet .who .tok'); if (t) { t.addEventListener('click', inGameWardrobe); t.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); inGameWardrobe(); } }); } }\n")
rep("toastMsg('🌵 <b>Plantstism Cactus skin unlocked!</b> Wear it from the Wardrobe.', 'gold');",
    "toastMsg('🌵 <b>Plantstism Cactus skin unlocked!</b> Tap your portrait to wear it from the Wardrobe.', 'gold');")

# ---------------------------------------------------------------- 3. the hex map's look
rep('''  plain: { name: 'Plain', color: '#93b25e', roster: 'heart' },
  forest: { name: 'Forest', color: '#3f7d3d', roster: 'jungle' },
  highland: { name: 'Highland', color: '#9d8c69', roster: 'mountains' },
  desert: { name: 'Desert', color: '#dcb86c', roster: 'moor' },
  water: { name: 'Water', color: '#3f8fc2',''', '''  plain: { name: 'Plain', color: '#7ea446', roster: 'heart' },
  forest: { name: 'Forest', color: '#2f6a32', roster: 'jungle' },
  highland: { name: 'Highland', color: '#8b7652', roster: 'mountains' },
  desert: { name: 'Desert', color: '#d4a453', roster: 'moor' },
  water: { name: 'Water', color: '#2f7fbe',''')
rep("  deep: { name: 'Deep Water', color: '#1b4a76',", "  deep: { name: 'Deep Water', color: '#173f6c',")
rep("  marsh: { name: 'Poison Marsh', color: '#6d5f80',", "  marsh: { name: 'Poison Marsh', color: '#51496a',")
rep("  lava: { name: 'Lava', color: '#d4512b',", "  lava: { name: 'Lava', color: '#e0491d',")
rep("  ruin: { name: 'Ruin', color: '#8b8579',", "  ruin: { name: 'Ruin', color: '#7b746a',")
rep("  town: { name: 'Town', color: '#cdb98e',", "  town: { name: 'Town', color: '#a89878',")
rep("  function buildScene() {", r'''  // the hex board's shared bits: the clock for water and lava, and a fine soil texture (tiles seamlessly)
  const HEXU = { uTime: { value: 0 } };
  const HEX_SOIL = tex(256, 256, (g, w, h) => {
    const im = g.createImageData(w, h), F = (k) => (Math.PI * 2 * k) / 256;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
      const v = 122 + (n - Math.floor(n)) * 42 + 38 * Math.sin(x * F(2)) * Math.cos(y * F(2)) + 20 * Math.sin(x * F(6) + Math.cos(y * F(4))) * Math.cos(y * F(5));
      const k = (y * w + x) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = Math.max(0, Math.min(255, v)); im.data[k + 3] = 255;
    }
    g.putImageData(im, 0, 0);
  });
  HEX_SOIL.wrapS = HEX_SOIL.wrapT = T.RepeatWrapping;
  // ground hexes: soil grain, a darker bevelled rim and darker sides; water ripples and catches the light; lava glows
  const hexShader = (kind) => (sh) => {
    sh.uniforms.uTime = HEXU.uTime; sh.uniforms.uSoil = { value: HEX_SOIL };
    sh.vertexShader = 'uniform float uTime;\nvarying vec3 vHexW; varying vec3 vHexC;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 hexW = modelMatrix * instanceMatrix * vec4(position, 1.0);
      vHexW = hexW.xyz; vHexC = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
      ${kind === 'water' ? 'if (position.y > -0.5) transformed.y += sin(hexW.x * 0.09 + uTime * 1.5) * 0.7 + cos(hexW.z * 0.11 - uTime * 1.2) * 0.5;' : ''}`);
    sh.fragmentShader = `uniform float uTime; uniform sampler2D uSoil; varying vec3 vHexW; varying vec3 vHexC;
      float hexD(vec2 p) { vec2 q = abs(p) / ${HEX.size.toFixed(1)}; return max(q.x * 1.1547, q.x * 0.57735 + q.y); }\n` + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      float side = smoothstep(0.4, 2.5, vHexC.y - vHexW.y);
      float rim = smoothstep(0.84, 0.97, hexD(vHexW.xz - vHexC.xz)) * (1.0 - side);
      float fine = texture2D(uSoil, vHexW.xz * 0.021).r, broad = texture2D(uSoil, vHexW.xz * 0.0047).r;
      ${kind === 'land' ? 'diffuseColor.rgb *= (0.56 + fine * 0.42 + broad * 0.16) * mix(1.0, 0.62, rim) * mix(1.0, 0.5, side);'
        : kind === 'water' ? `float rp = sin(vHexW.x * 0.16 + uTime * 1.7) * sin(vHexW.z * 0.19 - uTime * 1.3);
      float glint = smoothstep(0.62, 0.95, texture2D(uSoil, vHexW.xz * 0.03 + vec2(uTime * 0.025, uTime * 0.018)).r);
      diffuseColor.rgb *= (0.86 + 0.14 * rp) * mix(1.0, 0.55, side);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.78, 0.9, 0.95), (rim * 0.45 + glint * 0.18) * (1.0 - side));`
        : `float flow = texture2D(uSoil, vHexW.xz * 0.006 + vec2(uTime * 0.008, -uTime * 0.006)).r;
      float hot = smoothstep(0.3, 0.75, flow) * (1.0 - side) * (1.0 - rim * 0.7);
      diffuseColor.rgb *= mix(0.22, 1.0, hot) * mix(1.0, 0.45, side);`}`)
      .replace('#include <emissivemap_fragment>', kind === 'lava' ? '#include <emissivemap_fragment>\n      totalEmissiveRadiance *= hot * (0.8 + 0.25 * sin(uTime * 2.2 + vHexW.x * 0.05));' : '#include <emissivemap_fragment>');
  };
  function buildScene() {''')
cut('    // HANDOFF_1122 · the hex board: one prism per hex (a single instanced mesh)', '    const flatTiles = new Set(', r'''    // HANDOFF_1122 · the hex board: one prism per hex in three instanced meshes (ground, water, lava), coloured by terrain;
    // trees and rocks stand on the wild hexes
    let hexB = null;
    if (S.nodes[0] && S.nodes[0].hex) {
      hexB = { groups: [] };
      const kindOf = (n) => (n.terrain === 'water' || n.terrain === 'deep' ? 'water' : n.terrain === 'lava' ? 'lava' : 'land');
      const geo = new T.CylinderGeometry(HEX.size * 0.97, HEX.size * 0.99, 70, 6, 1); geo.translate(0, -35, 0);
      const d = new T.Object3D();
      for (const kind of ['land', 'water', 'lava']) {
        const list = S.nodes.filter((n) => kindOf(n) === kind); if (!list.length) continue;
        const m = kind === 'water' ? mat(0xffffff, { roughness: 0.16, metalness: 0.3 }) : kind === 'lava' ? mat(0xffffff, { roughness: 0.7, metalness: 0, emissive: new T.Color(0xff5a14), emissiveIntensity: 1.6 }) : mat(0xffffff, { roughness: 0.95, metalness: 0 });
        m.onBeforeCompile = hexShader(kind); m.customProgramCacheKey = () => `mb-hex-${kind}-v2`;
        const im = new T.InstancedMesh(geo, m, list.length), base = [];
        list.forEach((n, i) => {
          d.position.set(n.x - 500, hexTop(n), n.y - 500); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
          const c = new T.Color(TERRAIN[n.terrain].color), h = Math.sin(n.q * 12.9898 + n.r * 78.233) * 43758.5453;
          c.offsetHSL(0, 0, (h - Math.floor(h) - 0.5) * 0.06); base.push(c); im.setColorAt(i, c);
        });
        im.instanceColor.needsUpdate = true; im.receiveShadow = true; im.name = kind === 'land' ? 'hex-board' : `hex-${kind}`;
        root.add(im); hexB.groups.push({ im, ids: list.map((n) => n.id), base });
      }
      const DECOR = { forest: [NAT.oak, 2, 30], snow: [NAT.pine, 1, 30], highland: [NAT.rock, 1, 14], ruin: [NAT.rock, 2, 15], marsh: [NAT.bush, 1, 13], dungeon: [NAT.rock, 1, 12] };
      for (const n of S.nodes) {
        const dd = DECOR[n.terrain]; if (!dd || n.type !== 'battle') continue;
        for (let k = 0; k < dd[1]; k++) { const a = -Math.PI / 2 + (dd[1] > 1 ? (k ? 0.85 : -0.85) : 0.4), rr = HEX.size * 0.55; put('nature', any(dd[0]), n.x - 500 + Math.cos(a) * rr, hexTop(n), n.y - 500 + Math.sin(a) * rr, dd[2] * (0.85 + Math.random() * 0.3)); }
      }
    }
''')
rep('''  function paintHexes(pick) {
    const { im, base } = built.hexes, on = new Set(pick), c = new T.Color(), gold = new T.Color(0xffc93a);
    S.nodes.forEach((n, i) => { c.copy(base[i]); if (on.has(n.id)) c.lerp(gold, 0.55).multiplyScalar(1.2); else if (on.size) c.multiplyScalar(0.42); im.setColorAt(i, c); }); // the rest dims while you choose
    im.instanceColor.needsUpdate = true;
  }''', '''  function paintHexes(pick) {
    const on = new Set(pick), c = new T.Color(), gold = new T.Color(0xffc93a);
    for (const { im, ids, base } of built.hexes.groups) {
      ids.forEach((id, i) => { c.copy(base[i]); if (on.has(id)) c.lerp(gold, 0.55).multiplyScalar(1.25); else if (on.size) c.multiplyScalar(0.42); im.setColorAt(i, c); }); // the rest dims while you choose
      im.instanceColor.needsUpdate = true;
    }
  }''')
rep('    sea.update(time);', '    sea.update(time); HEXU.uTime.value = STILL ? 0 : time;')
# Crownhold and the towns stand on their hexes, not on the round stone drums of the road board
rep("        castle.group.children.forEach((c, k) => { if (k > 0 && c !== castle.portal && c !== castle.beam && !c.isSprite) c.visible = false; });",
    "        castle.group.children.forEach((c, k) => { if ((k > 0 || n.hex) && c !== castle.portal && c !== castle.beam && !c.isSprite) c.visible = false; }); // on hexes the plaza is the base")
rep("        cards('buildings', 23, [[p.x, p.y + 12, p.z - 10, 150 * aspect('buildings', 23), 150]], castle.group.parent);",
    "        cards('buildings', 23, [[p.x, p.y + (n.hex ? 0 : 12), p.z - 10, 150 * aspect('buildings', 23), 150]], castle.group.parent);")
rep("        tiles[n.id] = { mesh: castle.group, top: p.y + 18 };", "        tiles[n.id] = { mesh: castle.group, top: p.y + (n.hex ? 0 : 18) };")
rep("if (n.hex) t.group.scale.setScalar(0.72); // fits its square", "if (n.hex) { t.group.scale.setScalar(0.72); t.group.children[0].visible = false; } // fits its square; the hex is its base")
rep("        cards('buildings', bi, [[p.x, p.y + 12, p.z - 6, 78 * aspect('buildings', bi), 78]], root);",
    "        cards('buildings', bi, [[p.x, p.y + (n.hex ? 1 : 12), p.z - 6, 78 * aspect('buildings', bi), 78]], root);")
rep("        towns[n.town] = t; tiles[n.id] = { mesh: t.group, top: p.y + 12 };", "        towns[n.town] = t; tiles[n.id] = { mesh: t.group, top: p.y + (n.hex ? 1 : 12) };")

open(f, 'w', encoding='utf8', newline='').write(s)
print('ok', len(s))
