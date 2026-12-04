import sys, re
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ================================================================ renderer: tone mapping, lighter on phones, shadows on demand
rep("""  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;""", """  const COARSE = matchMedia('(pointer: coarse)').matches;
  renderer.setPixelRatio(Math.min(COARSE ? 1.5 : 2, window.devicePixelRatio || 1));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate = false; // shadows are redrawn only when something moves
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;""")
rep("""  moon.shadow.mapSize.set(2048, 2048);""", """  moon.shadow.mapSize.set(COARSE ? 1024 : 2048, COARSE ? 1024 : 2048);""")

# ================================================================ night lighting
rep("""scene.add(new T.HemisphereLight(0xc0b4d8, 0x3a1420, 0.8));""", """scene.add(new T.HemisphereLight(0x5a6290, 0x140a10, 0.62));""")
rep("""  const moon = new T.DirectionalLight(0xfff1dc, 1.25);""", """  const moon = new T.DirectionalLight(0xb9c6ff, 1.0);""")
rep("""  const warm = new T.PointLight(0xff6a8a, 0.9, 900, 1.6);""", """  const warm = new T.PointLight(0xffa060, 1.1, 700, 1.8);""")
rep("""  const sunset = new T.DirectionalLight(0xff8a4a, 0.55);""", """  const sunset = new T.DirectionalLight(0xff6a3a, 0.32);""")
rep("""gr.addColorStop(0, '#12051a'); gr.addColorStop(0.42, '#3a0d2e'); gr.addColorStop(0.72, '#a3283a'); gr.addColorStop(0.9, '#ff7a3c'); gr.addColorStop(1, '#ffb25e');""",
    """gr.addColorStop(0, '#030208'); gr.addColorStop(0.5, '#0d0614'); gr.addColorStop(0.8, '#2a0a1a'); gr.addColorStop(0.94, '#5a1426'); gr.addColorStop(1, '#8a2a24');""")

# ================================================================ realistic ground: smooth, darker, mottled
rep("""  const PAL = { sand: C3(0xcdb27c), heart: C3(0x5d8a49), coast: C3(0x79a457), jungle: C3(0x285c33), jungle2: C3(0x3f7d3a), moor: C3(0x6a6040), heather: C3(0x5a4a52), rock: C3(0x5f5a66), snow: C3(0xdfe5ee), cliff: C3(0x46424f) };""",
    """  const PAL = { sand: C3(0x7d6a4c), heart: C3(0x2f4a28), coast: C3(0x384f2c), jungle: C3(0x12301a), jungle2: C3(0x1d4322), moor: C3(0x3d3626), heather: C3(0x352a34), rock: C3(0x3a3740), snow: C3(0x9aa4b6), cliff: C3(0x26242c) };""")
rep("""    if (h < 5) c.lerp(PAL.sand, ss(5, 0, h));
    return c;""", """    if (h < 5) c.lerp(PAL.sand, ss(5, 0, h));
    // fine mottling, so it reads as soil and grass rather than paint
    const grain = 0.82 + 0.36 * (0.5 + 0.5 * Math.sin(X * 0.37 + Math.cos(Z * 0.29) * 3.1) * Math.cos(Z * 0.41 - X * 0.13));
    return c.multiplyScalar(grain);""")
rep("""    const m = new T.Mesh(geo, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.02, flatShading: true }));
    m.receiveShadow = true;""", """    const m = new T.Mesh(geo, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.97, metalness: 0.0 }));
    m.receiveShadow = true;""")

# ================================================================ sea: waves on the graphics chip (no per-frame CPU work)
start = s.index("  // the evening sea: sunset orange, rolling waves whose crests catch the light")
end = s.index("  // low evening sun light across the water")
s = s[:start] + """  // the night sea: dark wine water, three swells moving on the graphics chip, crests catching the light
  const sea = (() => {
    const far = new T.Mesh(new T.PlaneGeometry(12000, 12000), new T.MeshStandardMaterial({ color: 0x12060c, roughness: 0.3, metalness: 0.5 }));
    far.rotation.x = -Math.PI / 2; far.position.y = -2.5; scene.add(far);
    const geo = new T.PlaneGeometry(2600, 2600, COARSE ? 110 : 170, COARSE ? 110 : 170);
    geo.rotateX(-Math.PI / 2);
    const uTime = { value: 0 };
    const mat2 = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.16, metalness: 0.55, flatShading: true });
    mat2.onBeforeCompile = (sh) => {
      sh.uniforms.uTime = uTime;
      sh.vertexShader = 'uniform float uTime;\\nvarying float vH;\\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
        float h = sin(position.x * 0.018 + position.z * 0.006 + uTime * 1.4) * 3.2 + sin(position.z * 0.022 - uTime * 1.1) * 2.6 + sin((position.x - position.z) * 0.035 + uTime * 2.1) * 1.3;
        transformed.y += h; vH = h;`);
      sh.fragmentShader = 'varying float vH;\\n' + sh.fragmentShader.replace('vec4 diffuseColor = vec4( diffuse, opacity );', `float k = clamp((vH + 6.0) / 12.0, 0.0, 1.0);
        vec3 col = mix(vec3(0.035, 0.015, 0.04), vec3(0.20, 0.06, 0.07), clamp(k * 1.2, 0.0, 1.0));
        col = mix(col, vec3(0.85, 0.42, 0.22), smoothstep(0.84, 1.0, k) * 0.7);
        vec4 diffuseColor = vec4(col, opacity);`);
    };
    const m = new T.Mesh(geo, mat2);
    scene.add(m);
    return { update(time) { uTime.value = time; } };
  })();
""" + s[end:]

# ================================================================ darker, more natural vegetation and buildings
for a, b in [
    ("mat(0x5b4030, { roughness: 1 })", "mat(0x2e2018, { roughness: 1 })"),
    ("new T.IcosahedronGeometry(1, 0), mat(0x2f6e35, { roughness: 0.9, flatShading: true })", "new T.IcosahedronGeometry(1, 1), mat(0x173d1f, { roughness: 0.95 })"),
    ("new T.IcosahedronGeometry(1, 0), mat(0x3f8a3c, { roughness: 0.9, flatShading: true })", "new T.IcosahedronGeometry(1, 1), mat(0x22502a, { roughness: 0.95 })"),
    ("new T.ConeGeometry(1, 1, 7), mat(0x2c4f3a, { roughness: 0.9, flatShading: true })", "new T.ConeGeometry(1, 1, 9), mat(0x14301f, { roughness: 0.95 })"),
    ("mat(0x8a6a48, { roughness: 1 })", "mat(0x4a3826, { roughness: 1 })"),
    ("mat(0x4f9a3e, { roughness: 0.9, flatShading: true, side: T.DoubleSide })", "mat(0x24502a, { roughness: 0.9, side: T.DoubleSide })"),
    ("mat(0x7b7482, { roughness: 1, flatShading: true })", "mat(0x45414c, { roughness: 1, flatShading: true })"),
    ("new T.IcosahedronGeometry(1, 1), mat(0x4e7f3c, { roughness: 0.9, flatShading: true })", "new T.IcosahedronGeometry(1, 1), mat(0x24461f, { roughness: 0.95 })"),
    ("const roadMat = mat(0xb3a07a, { roughness: 0.85, emissive: 0x241c0e });", "const roadMat = mat(0x6e5c44, { roughness: 0.9, emissive: 0x1c1208 });"),
    ("const keep = new T.Mesh(new T.BoxGeometry(46, 70, 46), mat(0xe9e1cf, { roughness: 0.7 }));", "const keep = new T.Mesh(new T.BoxGeometry(46, 70, 46), mat(0x9a917f, { roughness: 0.85 }));"),
    ("const t = new T.Mesh(new T.CylinderGeometry(10, 11, 62, 10), mat(0xe9e1cf, { roughness: 0.7 }));", "const t = new T.Mesh(new T.CylinderGeometry(10, 11, 62, 10), mat(0x9a917f, { roughness: 0.85 }));"),
    ("const c = new T.Mesh(new T.ConeGeometry(13, 26, 10), mat(0x5b4f9a));", "const c = new T.Mesh(new T.ConeGeometry(13, 26, 10), mat(0x3a1a2a));"),
    ("const spire = new T.Mesh(new T.ConeGeometry(14, 44, 8), mat(0x8f86c4));", "const spire = new T.Mesh(new T.ConeGeometry(14, 44, 8), mat(0x4a1a2e));"),
    ("const base = new T.Mesh(new T.CylinderGeometry(66, 78, 60, 12), mat(0x5a5280, { roughness: 0.9 }));", "const base = new T.Mesh(new T.CylinderGeometry(66, 78, 60, 12), mat(0x3a3540, { roughness: 0.95 }));"),
    ("const base = new T.Mesh(new T.CylinderGeometry(36, 42, 52, 8), mat(0x4a4268, { roughness: 0.9 }));", "const base = new T.Mesh(new T.CylinderGeometry(36, 42, 52, 8), mat(0x34303a, { roughness: 0.95 }));"),
    ("const body = new T.Mesh(new T.BoxGeometry(26, 40, 26), mat(0x3c3566, { roughness: 0.8 }));", "const body = new T.Mesh(new T.BoxGeometry(26, 40, 26), mat(0x5a5248, { roughness: 0.9 }));"),
]:
    rep(a, b)
s = s.replace("const post = new T.Mesh(new T.BoxGeometry(4, 20, 4), mat(0x3c3566));", "const post = new T.Mesh(new T.BoxGeometry(4, 20, 4), mat(0x4a4238));")
# warm lit windows on every town tower and the castle
rep("""    const gl = glow(0xe892b6, 150, 0); gl.position.y = 70; g.add(gl);""", """    const gl = glow(0xe892b6, 150, 0); gl.position.y = 70; g.add(gl);
    for (const [x, z] of [[0, 13.2], [13.2, 0], [0, -13.2], [-13.2, 0]]) { const w = new T.Mesh(new T.PlaneGeometry(6, 9), new T.MeshBasicMaterial({ color: 0xffb35c })); w.position.set(x, 30, z); w.lookAt(x * 2, 30, z * 2); tower.add(w); }
    const lamp = glow(0xffa04a, 70, 0.55); lamp.position.y = 30; g.add(lamp);""")
rep("""    const win = glow(0xffc477, 90, 0.55); win.position.y = 60; g.add(win);""", """    const win = glow(0xffa04a, 140, 0.6); win.position.y = 60; g.add(win);
    for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; const w = new T.Mesh(new T.PlaneGeometry(5, 8), new T.MeshBasicMaterial({ color: 0xffb35c })); w.position.set(Math.cos(a) * 23.2, 40 + (k % 2) * 18, Math.sin(a) * 23.2); w.lookAt(Math.cos(a) * 60, w.position.y, Math.sin(a) * 60); g.add(w); }""")
# moon a touch dimmer for a darker night
rep("""    const halo = glow(0xff8fb0, 1500, 0.35);""", """    const halo = glow(0xff8fb0, 1500, 0.22);""")

# ================================================================ shadows only when something moves
rep("""    for (let i = fx.length - 1; i >= 0; i--) if (!fx[i](dt)) fx.splice(i, 1);""", """    for (let i = fx.length - 1; i >= 0; i--) if (!fx[i](dt)) fx.splice(i, 1);
    if ((built && built.pawns.some((pw) => pw.t < 1)) || ++shadowTick % 120 === 0 || shadowDirty) { renderer.shadowMap.needsUpdate = true; shadowDirty = false; }""")
rep("""  let last = performance.now();
  function frame(now) {""", """  let shadowTick = 0, shadowDirty = true;
  let last = performance.now();
  function frame(now) {""")
rep("""    built = { root, tiles, towns, pawns, castle, nodes: S.nodes.length, players: S.players.length };""", """    built = { root, tiles, towns, pawns, castle, nodes: S.nodes.length, players: S.players.length };
    shadowDirty = true;""")

# ================================================================ faster, snappier turns
rep("""const PROVISIONAL = {""", """let FAST = true; // fast rivals: their turns skip the long animations
try { FAST = localStorage.getItem('mb-fast') !== 'off'; } catch {}
const PROVISIONAL = {""")
rep("""  banner(p.human ? 'Your turn' : `${p.name}'s turn`, p.color);
  await sleep(p.human ? 350 : 700);""", """  if (p.human || !FAST) banner(p.human ? 'Your turn' : `${p.name}'s turn`, p.color);
  await sleep(p.human ? 120 : FAST ? 80 : 550);""")
rep("""    hopToken(p);
    await sleep(p.human ? 280 : 180);""", """    hopToken(p);
    await sleep(p.human ? 200 : FAST ? 85 : 170);""")
rep("""    await sleep(p.human ? 260 : 120);
    await resolveSpace(p);""", """    await sleep(p.human ? 120 : 30);
    await resolveSpace(p);""")
rep("""  } else { steps = ri(1, PROVISIONAL.die); await showDice([steps], `${p.name} rolls`, true); }""", """  } else {
    steps = ri(1, PROVISIONAL.die);
    if (FAST) { const r = nodeScreen(p.node); floatAt(r.x, r.y - 30, `🎲 ${steps}`, '#e8c36a'); await sleep(250); } else await showDice([steps], `${p.name} rolls`, true);
  }""")
rep("""    } else {
      await sleep(350);
      if (p.hp < p.maxHp * 0.35 && takeItem(p, 'potion')) heal(p, p.maxHp / 2);""", """    } else {
      await sleep(FAST ? 40 : 300);
      if (p.hp < p.maxHp * 0.35 && takeItem(p, 'potion')) heal(p, p.maxHp / 2);""")
rep("""  setTimeout(playTurn, 120);""", """  setTimeout(playTurn, 30);""")
rep("""  await sleep(1150);
  c.remove();""", """  await sleep(820);
  c.remove();""")
rep(""".cutin .band { position: absolute; left: -10%; right: -10%; top: 38%; height: 150px; transform: skewY(-8deg);""", """.cutin .band { animation-duration: .82s !important; position: absolute; left: -10%; right: -10%; top: 38%; height: 150px; transform: skewY(-8deg);""")
rep("""        await sleep(150);
        if (to) { to.classList.remove('flashhit', 'hitshake');""", """        await sleep(110);
        if (to) { to.classList.remove('flashhit', 'hitshake');""")
rep("""        await sleep(260);
      }
    };""", """        await sleep(180);
      }
    };""")
rep(""".die { width: 74px; height: 74px; position: relative; transform-style: preserve-3d; transition: transform 1.05s cubic-bezier(.15,.75,.25,1.05); }""", """.die { width: 74px; height: 74px; position: relative; transform-style: preserve-3d; transition: transform .85s cubic-bezier(.15,.75,.25,1.05); }""")
rep(""".die.big-hop { animation: diehop 1.05s cubic-bezier(.3,.6,.4,1); }""", """.die.big-hop { animation: diehop .85s cubic-bezier(.3,.6,.4,1); }""")
rep("""  await sleep(REDUCED ? 150 : quick ? 750 : 1100);""", """  await sleep(REDUCED ? 150 : quick ? 650 : 880);""")
rep("""  await sleep(quick ? 450 : 700);
  box.remove();""", """  await sleep(quick ? 300 : 420);
  box.remove();""")
# the switch in the header
rep("""  <button class="iconbtn" id="notesBtn" type="button">Build notes</button>""", """  <button class="iconbtn" id="fastBtn" type="button" aria-pressed="true">Fast rivals: on</button>
  <button class="iconbtn" id="notesBtn" type="button">Build notes</button>""")
rep("""document.getElementById('notesBtn').addEventListener('click', () => notes());""", """document.getElementById('notesBtn').addEventListener('click', () => notes());
const fastBtn = document.getElementById('fastBtn');
const showFast = () => { fastBtn.textContent = `Fast rivals: ${FAST ? 'on' : 'off'}`; fastBtn.setAttribute('aria-pressed', String(FAST)); };
fastBtn.addEventListener('click', () => { FAST = !FAST; try { localStorage.setItem('mb-fast', FAST ? 'on' : 'off'); } catch {} showFast(); });
showFast();""")
# the petals: fewer on phones
rep("""  const P = Array.from({ length: 22 }, () =>""", """  const P = Array.from({ length: matchMedia('(pointer: coarse)').matches ? 12 : 22 }, () =>""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
