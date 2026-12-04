// ---------------------------------------------------------------- the 3D board (three.js); the SVG board is the fallback
const B3 = (() => {
  if (!window.THREE) return null;
  const T = THREE;
  const wrap = document.getElementById('board3d');
  let renderer;
  try { renderer = new T.WebGLRenderer({ antialias: true }); } catch { return null; }
  document.getElementById('board').style.display = 'none';
  wrap.hidden = false;
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.outputEncoding = T.sRGBEncoding;
  wrap.appendChild(renderer.domElement);
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(38, 1, 5, 6000);

  const tex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = 4; return t; };
  // night sky behind everything
  scene.background = tex(16, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#05040d'); gr.addColorStop(0.55, '#1a1440'); gr.addColorStop(1, '#3a1f4a'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });

  // light: cool moon from above, warm bell-light from below the horizon
  scene.add(new T.HemisphereLight(0x8f86d8, 0x2a1530, 0.75));
  const moon = new T.DirectionalLight(0xdcd6ff, 0.95);
  moon.position.set(-420, 900, 520);
  moon.castShadow = true;
  moon.shadow.mapSize.set(2048, 2048);
  Object.assign(moon.shadow.camera, { left: -620, right: 620, top: 620, bottom: -620, near: 100, far: 2400 });
  moon.shadow.bias = -0.0008;
  scene.add(moon);
  const warm = new T.PointLight(0xffc477, 0.9, 900, 1.6);
  warm.position.set(0, 140, 0);
  scene.add(warm);

  const glowTex = tex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
  const glow = (color, size, opacity = 0.8) => { const s = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color, transparent: true, opacity, depthWrite: false, blending: T.AdditiveBlending })); s.scale.set(size, size, 1); return s; };

  // the ground: a dark disc with the five staff lines as glowing rings
  const ground = new T.Mesh(new T.CylinderGeometry(560, 580, 30, 96), new T.MeshStandardMaterial({ color: 0x17132f, roughness: 0.95, metalness: 0.05 }));
  ground.position.y = -15;
  ground.receiveShadow = true;
  scene.add(ground);
  const rim = new T.Mesh(new T.TorusGeometry(570, 4, 8, 128), new T.MeshStandardMaterial({ color: 0xd1a94e, emissive: 0x6a4a12, roughness: 0.4, metalness: 0.7 }));
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0;
  scene.add(rim);
  for (let i = 0; i < 5; i++) {
    const ring = new T.Mesh(new T.RingGeometry(300 + i * 34, 302 + i * 34, 128), new T.MeshBasicMaterial({ color: 0x6b5fb0, transparent: true, opacity: 0.35, side: T.DoubleSide }));
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.6;
    scene.add(ring);
  }
  // stars: small geometric points, no haze
  {
    const pos = [];
    for (let i = 0; i < 900; i++) { const a = Math.random() * Math.PI * 2, e = 0.08 + Math.random() * 1.2, r = 2600; pos.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r); }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
    scene.add(new T.Points(g, new T.PointsMaterial({ color: 0xf2ebdd, size: 5, sizeAttenuation: true, transparent: true, opacity: 0.85 })));
  }
  // sparks drifting up around the board (lotus-light, geometric)
  const sparks = (() => {
    const n = 140, pos = new Float32Array(n * 3), spd = [];
    for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, r = 80 + Math.random() * 480; pos[i * 3] = Math.cos(a) * r; pos[i * 3 + 1] = Math.random() * 260; pos[i * 3 + 2] = Math.sin(a) * r; spd.push(8 + Math.random() * 18); }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(pos, 3));
    const pts = new T.Points(g, new T.PointsMaterial({ color: 0xe892b6, size: 4, transparent: true, opacity: 0.7, blending: T.AdditiveBlending, depthWrite: false }));
    scene.add(pts);
    return { update(dt) { for (let i = 0; i < n; i++) { pos[i * 3 + 1] += spd[i] * dt; if (pos[i * 3 + 1] > 280) pos[i * 3 + 1] = 0; } g.attributes.position.needsUpdate = true; } };
  })();

  const W = (n) => new T.Vector3(n.x - 500, 0, n.y - 500);
  const mat = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.15, ...o });
  const shadowy = (m) => { m.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return m; };
  const iconTex = {};
  function typeIcon(type) {
    if (iconTex[type]) return iconTex[type];
    const st = TYPE_STYLE[type];
    const PATH = { sword: 'M5 19 19 5M15 5h4v4M7 14l3 3M4 20l2-2', star: 'M12 4l2.2 5 5.3.4-4 3.5 1.3 5.1L12 15.3 7.2 18l1.3-5.1-4-3.5 5.3-.4z', chest: 'M4 10h16v9H4zM4 10a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4M11 13h2', spike: 'M4 19l4-9 4 9 4-9 4 9', stage: 'M4 18h16M6 18V9l6-4 6 4v9M10 18v-4h4v4' }[st.icon];
    iconTex[type] = tex(128, 128, (g) => { g.fillStyle = st.fill; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill(); g.strokeStyle = st.stroke; g.lineWidth = 6; g.beginPath(); g.arc(64, 64, 56, 0, 7); g.stroke(); g.translate(64 - 36, 64 - 36); g.scale(3, 3); g.lineWidth = 2.2; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(new Path2D(PATH)); });
    return iconTex[type];
  }
  function labelSprite(text, size = 26, color = '#f2ebdd') {
    const t = tex(512, 96, (g) => { g.font = `600 ${size * 2}px "Marcellus SC", Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 10; g.strokeStyle = 'rgba(10,8,22,.9)'; g.strokeText(text, 256, 50); g.fillStyle = color; g.fillText(text, 256, 50); });
    const s = new T.Sprite(new T.SpriteMaterial({ map: t, transparent: true, depthWrite: false }));
    s.scale.set(170, 32, 1);
    return s;
  }
  function maskTex(both) {
    return tex(256, 160, (g) => {
      const m = (cx, sad, fill, edge) => {
        g.save(); g.translate(cx, 80);
        g.fillStyle = fill; g.strokeStyle = edge; g.lineWidth = 5;
        g.beginPath(); g.moveTo(-42, -30); g.quadraticCurveTo(0, -55, 42, -30); g.quadraticCurveTo(46, 30, 0, 52); g.quadraticCurveTo(-46, 30, -42, -30); g.closePath(); g.fill(); g.stroke();
        g.strokeStyle = '#3a2c55'; g.lineWidth = 5; g.lineCap = 'round';
        g.beginPath(); g.moveTo(-26, -6); g.quadraticCurveTo(-18, sad ? 2 : -14, -10, -6); g.moveTo(10, -6); g.quadraticCurveTo(18, sad ? 2 : -14, 26, -6); g.stroke();
        g.beginPath(); if (sad) { g.moveTo(-16, 30); g.quadraticCurveTo(0, 16, 16, 30); } else { g.moveTo(-18, 18); g.quadraticCurveTo(0, 36, 18, 18); } g.stroke();
        g.restore();
      };
      if (both) { m(80, false, '#f2ebdd', '#d1a94e'); m(176, true, '#e8eef6', '#8fd6ea'); }
      else { g.fillStyle = '#3a2c55'; g.strokeStyle = '#e892b6'; g.lineWidth = 6; g.beginPath(); g.arc(128, 80, 50, 0, 7); g.fill(); g.stroke(); g.strokeStyle = '#f2ebdd'; g.lineWidth = 7; g.beginPath(); g.moveTo(103, 74); g.lineTo(153, 74); g.moveTo(108, 100); g.lineTo(148, 100); g.stroke(); }
    });
  }
  const MASKS = { cadenza: null, mini: null };

  // models
  const bellGeo = new T.LatheGeometry([[0, 0], [8, 0], [8.4, 1.2], [6.6, 4], [5, 9], [4.2, 12.5], [2.6, 14], [0, 14.6]].map(([x, y]) => new T.Vector2(x, y)), 24);
  function makeTown() {
    const g = new T.Group();
    const base = new T.Mesh(new T.CylinderGeometry(36, 40, 12, 8), mat(0x2c2650));
    base.position.y = 6; g.add(base);
    const tower = new T.Group(); g.add(tower);
    const body = new T.Mesh(new T.BoxGeometry(26, 40, 26), mat(0x3c3566, { roughness: 0.8 })); body.position.y = 32; tower.add(body);
    for (const [x, z] of [[-11, -11], [11, -11], [-11, 11], [11, 11]]) { const post = new T.Mesh(new T.BoxGeometry(4, 20, 4), mat(0x3c3566)); post.position.set(x, 62, z); tower.add(post); }
    const bell = new T.Mesh(bellGeo, mat(0xd1a94e, { metalness: 0.8, roughness: 0.3, emissive: 0x3a2808 })); bell.position.y = 54; tower.add(bell);
    const roof = new T.Mesh(new T.ConeGeometry(22, 28, 4), mat(0x8fd6ea)); roof.position.y = 86; roof.rotation.y = Math.PI / 4; tower.add(roof);
    const flagRing = new T.Mesh(new T.TorusGeometry(38, 3.2, 8, 40), mat(0xffffff, { emissive: 0x000000 })); flagRing.rotation.x = Math.PI / 2; flagRing.position.y = 12.5; flagRing.visible = false; g.add(flagRing);
    const levels = new T.Group(); g.add(levels);
    const gl = glow(0xe892b6, 150, 0); gl.position.y = 70; g.add(gl);
    return { group: shadowy(g), tower, roof, bell, flagRing, levels, glow: gl, mask: null };
  }
  function makeCastle() {
    const g = new T.Group();
    const base = new T.Mesh(new T.CylinderGeometry(62, 70, 16, 12), mat(0x2b2550)); base.position.y = 8; g.add(base);
    const keep = new T.Mesh(new T.BoxGeometry(46, 70, 46), mat(0xe9e1cf, { roughness: 0.7 })); keep.position.y = 51; g.add(keep);
    const crown = new T.Mesh(new T.CylinderGeometry(18, 24, 18, 8), mat(0xd1a94e, { metalness: 0.8, roughness: 0.3, emissive: 0x3a2808 })); crown.position.y = 95; g.add(crown);
    const spire = new T.Mesh(new T.ConeGeometry(14, 44, 8), mat(0x8f86c4)); spire.position.y = 126; g.add(spire);
    for (const [x, z] of [[-34, -34], [34, -34], [-34, 34], [34, 34]]) {
      const t = new T.Mesh(new T.CylinderGeometry(10, 11, 62, 10), mat(0xe9e1cf, { roughness: 0.7 })); t.position.set(x, 47, z); g.add(t);
      const c = new T.Mesh(new T.ConeGeometry(13, 26, 10), mat(0x5b4f9a)); c.position.set(x, 91, z); g.add(c);
    }
    const win = glow(0xffc477, 90, 0.55); win.position.y = 60; g.add(win);
    const portal = new T.Mesh(new T.TorusGeometry(84, 3, 8, 60), new T.MeshBasicMaterial({ color: 0xe892b6, transparent: true, opacity: 0.9 })); portal.rotation.x = Math.PI / 2; portal.position.y = 3; portal.visible = false; g.add(portal);
    const beam = new T.Mesh(new T.CylinderGeometry(70, 80, 420, 32, 1, true), new T.MeshBasicMaterial({ color: 0xe892b6, transparent: true, opacity: 0.12, side: T.DoubleSide, blending: T.AdditiveBlending, depthWrite: false })); beam.position.y = 210; beam.visible = false; g.add(beam);
    return { group: shadowy(g), portal, beam };
  }
  const pawnGeo = new T.LatheGeometry([[0, 0], [12, 0], [12, 3], [8, 6], [5.5, 16], [8, 18.5], [4.5, 21], [0, 21]].map(([x, y]) => new T.Vector2(x, y)), 28);
  const headGeo = new T.SphereGeometry(7, 20, 16);
  function makePawn(color) {
    const g = new T.Group();
    const m = mat(color, { roughness: 0.35, metalness: 0.25 });
    const body = new T.Mesh(pawnGeo, m); g.add(body);
    const head = new T.Mesh(headGeo, m); head.position.y = 27; g.add(head);
    const ring = new T.Mesh(new T.TorusGeometry(16, 1.6, 8, 40), new T.MeshBasicMaterial({ color: 0xffffff })); ring.rotation.x = Math.PI / 2; ring.position.y = 1; ring.visible = false; g.add(ring);
    const lbl = new T.Sprite(new T.SpriteMaterial({ map: tex(64, 64, (c) => { c.fillStyle = 'rgba(10,8,22,.75)'; c.beginPath(); c.arc(32, 32, 30, 0, 7); c.fill(); c.font = '700 34px "IBM Plex Mono", monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.fillText('?', 32, 34); }), transparent: true, depthWrite: false }));
    lbl.scale.set(18, 18, 1); lbl.position.y = 46; g.add(lbl);
    return { group: shadowy(g), mat: m, ring, lbl, pos: new T.Vector3(), from: null, to: null, t: 1, hop: 0, letter: '' };
  }
  function setLetter(pawn, letter, color) {
    if (pawn.letter === letter + color) return;
    pawn.letter = letter + color;
    pawn.lbl.material.map = tex(64, 64, (c) => { c.fillStyle = color; c.beginPath(); c.arc(32, 32, 30, 0, 7); c.fill(); c.strokeStyle = '#0e0c1d'; c.lineWidth = 4; c.stroke(); c.font = '700 32px "IBM Plex Mono", monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#0e0c1d'; c.fillText(letter, 32, 34); });
    pawn.lbl.material.needsUpdate = true;
  }

  // state built per map
  let built = null;
  const pickables = [];
  const fx = [];
  function build() {
    if (built) { scene.remove(built.root); }
    const root = new T.Group();
    scene.add(root);
    const tiles = {}, towns = {}, pawns = [];
    let castle = null;
    // roads
    const seen = new Set();
    const roadMat = mat(0x3a3366, { roughness: 0.9 });
    const roadTop = new T.MeshStandardMaterial({ color: 0x5a4f8a, emissive: 0x1a1533, roughness: 0.8 });
    for (const n of S.nodes) for (const m of n.adj) {
      const key = n.id < m ? `${n.id}-${m}` : `${m}-${n.id}`;
      if (seen.has(key)) continue; seen.add(key);
      const a = W(n), b = W(S.nodes[m]);
      const d = a.distanceTo(b);
      const road = new T.Mesh(new T.BoxGeometry(d, 3, 10), roadMat);
      road.position.copy(a).add(b).multiplyScalar(0.5); road.position.y = 1.5;
      road.rotation.y = -Math.atan2(b.z - a.z, b.x - a.x);
      road.receiveShadow = true; root.add(road);
      const strip = new T.Mesh(new T.BoxGeometry(d, 0.6, 3), roadTop);
      strip.position.copy(road.position); strip.position.y = 3.2; strip.rotation.y = road.rotation.y; root.add(strip);
    }
    for (const n of S.nodes) {
      const p = W(n);
      if (n.type === 'capital') {
        castle = makeCastle(); castle.group.position.copy(p); root.add(castle.group);
        castle.group.traverse((o) => (o.userData.nodeId = n.id));
        const l = labelSprite('Crownhold', 28, '#f2ebdd'); l.position.set(p.x, 175, p.z); root.add(l);
        tiles[n.id] = { mesh: castle.group, top: 18 };
      } else if (n.type === 'town') {
        const t = makeTown(); t.group.position.copy(p); root.add(t.group);
        t.group.traverse((o) => (o.userData.nodeId = n.id));
        const l = labelSprite(TOWN_INFO[n.town].label, 24, '#e6e0f5'); l.position.set(p.x, 122, p.z); root.add(l);
        towns[n.town] = t; tiles[n.id] = { mesh: t.group, top: 12 };
      } else {
        const st = TYPE_STYLE[n.type];
        const g = new T.Group(); g.position.copy(p);
        const tile = new T.Mesh(new T.CylinderGeometry(19, 22, 9, 6), mat(new T.Color(st.fill).offsetHSL(0, 0, 0.06), { emissive: new T.Color(st.stroke).multiplyScalar(0.05) }));
        tile.position.y = 4.5; tile.castShadow = tile.receiveShadow = true; g.add(tile);
        const top = new T.Mesh(new T.CircleGeometry(15, 32), new T.MeshBasicMaterial({ map: typeIcon(n.type), transparent: true }));
        top.rotation.x = -Math.PI / 2; top.position.y = 9.2; g.add(top);
        g.traverse((o) => (o.userData.nodeId = n.id));
        root.add(g);
        tiles[n.id] = { mesh: g, tile, top: 9 };
      }
    }
    S.players.forEach((pl) => { const pw = makePawn(pl.color); root.add(pw.group); pawns.push(pw); });
    built = { root, tiles, towns, pawns, castle, nodes: S.nodes.length, players: S.players.length };
    sync([], true);
  }
  const arrow = new T.Mesh(new T.ConeGeometry(7, 16, 4), new T.MeshBasicMaterial({ color: 0xe8c46d }));
  arrow.rotation.x = Math.PI;
  const arrows = [];
  function standPos(i, out) {
    const p = S.players[i];
    const n = S.nodes[p.node];
    const stack = S.players.map((q, k) => k).filter((k) => S.players[k].node === p.node);
    const k = stack.indexOf(i);
    const off = stack.length > 1 ? (k - (stack.length - 1) / 2) * 22 : 0;
    const t = built.tiles[n.id];
    out.set(n.x - 500 + off, t ? t.top : 9, n.y - 500 + (n.type === 'capital' ? 64 : n.type === 'town' ? 30 : 0));
    return out;
  }
  // bring the scene in line with the game state
  function sync(pickable = [], snap = false) {
    if (!built || built.nodes !== S.nodes.length || built.players !== S.players.length) return build();
    S.towns.forEach((t, i) => {
      const m = built.towns[i];
      const owner = t.owner != null ? S.players[t.owner] : null;
      m.flagRing.visible = !!owner;
      if (owner) { m.flagRing.material.color.set(owner.color); m.flagRing.material.emissive = new T.Color(owner.color).multiplyScalar(0.5); }
      m.roof.material.color.set(t.occupant ? 0xe892b6 : owner ? owner.color : 0x8fd6ea);
      m.roof.material.emissive = new T.Color(t.occupant ? 0x4a1030 : 0x000000);
      m.glow.material.opacity = t.occupant ? (t.occupant === 'cadenza' ? 0.9 : 0.55) : 0;
      m.glow.material.color.set(t.occupant === 'cadenza' ? 0xf2ebdd : 0xe892b6);
      const lv = t.level || 1;
      m.tower.scale.y = 1 + (lv - 1) * 0.18;
      if (m.levels.children.length !== lv - 1) { m.levels.clear(); for (let k = 1; k < lv; k++) { const r = new T.Mesh(new T.TorusGeometry(30 - k * 4, 1.6, 6, 32), mat(0xd1a94e, { metalness: 0.8, emissive: 0x3a2808 })); r.rotation.x = Math.PI / 2; r.position.y = 14 + k * 4; m.levels.add(r); } }
      const want = t.occupant || null;
      if ((m.mask && m.mask.userData.kind) !== want) {
        if (m.mask) { m.group.remove(m.mask); m.mask = null; }
        if (want) {
          MASKS[want] = MASKS[want] || maskTex(want === 'cadenza');
          const s = new T.Sprite(new T.SpriteMaterial({ map: MASKS[want], transparent: true, depthWrite: false }));
          const k = want === 'cadenza' ? 1.15 : 0.7;
          s.scale.set(96 * k, 60 * k, 1); s.position.y = 128; s.userData.kind = want;
          m.group.add(s); m.mask = s;
        }
      }
    });
    if (built.castle) { const open = S.chapter.labyrinthOpen && !S.chapter.labyrinthDone; built.castle.portal.visible = open; built.castle.beam.visible = open; }
    // fork choices: glowing tiles with an arrow over each
    pickables.length = 0;
    arrows.forEach((a) => built.root.remove(a)); arrows.length = 0;
    for (const id of pickable) {
      pickables.push(id);
      const n = S.nodes[id];
      const a = arrow.clone(); a.position.set(n.x - 500, 48, n.y - 500); a.userData.base = 48; built.root.add(a); arrows.push(a);
    }
    for (const [id, t] of Object.entries(built.tiles)) if (t.tile) t.tile.material.emissive = new T.Color(pickable.includes(+id) ? 0x6a5014 : 0x000000).add(new T.Color(TYPE_STYLE[S.nodes[id].type].stroke).multiplyScalar(0.05));
    S.players.forEach((pl, i) => {
      const pw = built.pawns[i];
      setLetter(pw, pl.name[0], pl.color);
      pw.mat.color.set(pl.fallen ? 0x2a2236 : pl.color);
      pw.mat.emissive = new T.Color(pl.fallen ? pl.color : 0x000000).multiplyScalar(pl.fallen ? 0.4 : 0);
      pw.ring.visible = i === S.turn;
      const target = standPos(i, new T.Vector3());
      if (snap || !pw.to) { pw.group.position.copy(target); pw.to = target; pw.t = 1; }
      else if (!pw.to.equals(target)) { pw.from = pw.group.position.clone(); pw.to = target; pw.t = 0; pw.dur = 0.25; pw.hop = 0; }
    });
  }
  function hop(i) {
    const pw = built.pawns[i];
    pw.from = pw.group.position.clone();
    pw.to = standPos(i, new T.Vector3());
    pw.t = 0; pw.dur = 0.26; pw.hop = 26;
    focus = pw;
  }
  function ripple(id, color, big) {
    const n = S.nodes[id];
    const m = new T.Mesh(new T.RingGeometry(0.8, 1, 48), new T.MeshBasicMaterial({ color, transparent: true, opacity: 0.9, side: T.DoubleSide, blending: T.AdditiveBlending, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; m.position.set(n.x - 500, 12, n.y - 500);
    built.root.add(m);
    let t = 0;
    const max = big ? 120 : 60;
    fx.push((dt) => { t += dt; const k = t / 1; m.scale.setScalar(10 + k * max); m.material.opacity = 0.9 * (1 - k); if (k >= 1) { built.root.remove(m); return false; } return true; });
    if (big) { const g = glow(new T.Color(color), 220, 0.9); g.position.set(n.x - 500, 70, n.y - 500); built.root.add(g); let u = 0; fx.push((dt) => { u += dt; g.material.opacity = 0.9 * (1 - u / 1.2); if (u > 1.2) { built.root.remove(g); return false; } return true; }); }
  }
  function screen(id) {
    const n = S.nodes[id];
    const v = new T.Vector3(n.x - 500, 40, n.y - 500).project(camera);
    const r = renderer.domElement.getBoundingClientRect();
    return { x: r.left + ((v.x + 1) / 2) * r.width, y: r.top + ((1 - v.y) / 2) * r.height };
  }

  // camera: orbit around a target that drifts toward the piece that is moving
  const cam = { yaw: 0, pitch: 0.92, dist: 1250, target: new T.Vector3(0, 0, 40), tYaw: 0, tPitch: 0.92, tDist: 1250, tTarget: new T.Vector3(0, 0, 40) };
  let focus = null, focusUntil = 0, userYaw = 0;
  let fly = null;
  function flyIn() {
    cam.yaw = 2.6; cam.pitch = 1.35; cam.dist = 2600;
    fly = { t: 0 };
  }
  // drag to turn the board; wheel to zoom
  let drag = null;
  const el2 = renderer.domElement;
  el2.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, yaw: userYaw, moved: false }; });
  window.addEventListener('pointermove', (e) => { if (!drag) return; const dx = e.clientX - drag.x; if (Math.abs(dx) + Math.abs(e.clientY - drag.y) > 6) drag.moved = true; userYaw = drag.yaw - dx * 0.006; });
  window.addEventListener('pointerup', (e) => {
    const d = drag; drag = null;
    if (!d || d.moved || !pickables.length) return;
    const r = el2.getBoundingClientRect();
    const ray = new T.Raycaster();
    ray.setFromCamera({ x: ((e.clientX - r.left) / r.width) * 2 - 1, y: -((e.clientY - r.top) / r.height) * 2 + 1 }, camera);
    const hits = ray.intersectObjects(built.root.children, true);
    for (const h of hits) { let id = h.object.userData.nodeId; if (id == null && pickables.length) { // the arrow above a choice
        const a = arrows.indexOf(h.object); if (a >= 0) id = pickables[a]; }
      if (id != null && pickables.includes(id)) { pickResolve && pickResolve(id); return; } }
  });
  el2.addEventListener('wheel', (e) => { e.preventDefault(); cam.tDist = clamp(cam.tDist + e.deltaY * 0.8, 650, 1700); }, { passive: false });

  function resize() {
    const w = wrap.clientWidth;
    const h = Math.round(Math.min(w * 0.82, Math.max(360, window.innerHeight - 110)));
    wrap.style.height = `${h}px`;
    renderer.setSize(w, h, false);
    renderer.domElement.style.width = `${w}px`; renderer.domElement.style.height = `${h}px`;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(wrap);
  resize();

  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    const time = now / 1000;
    if (built) {
      // pieces glide and hop
      for (const pw of built.pawns) {
        if (pw.t < 1) {
          pw.t = Math.min(1, pw.t + dt / pw.dur);
          const k = pw.t < 0.5 ? 2 * pw.t * pw.t : 1 - Math.pow(-2 * pw.t + 2, 2) / 2;
          pw.group.position.lerpVectors(pw.from, pw.to, k);
          pw.group.position.y += Math.sin(Math.PI * pw.t) * pw.hop;
          const sq = Math.sin(Math.PI * pw.t);
          pw.group.scale.set(1 - sq * 0.08, 1 + sq * 0.14, 1 - sq * 0.08);
        } else pw.group.scale.set(1, 1, 1);
        if (pw.ring.visible) { pw.ring.rotation.z = time * 2; pw.ring.scale.setScalar(1 + Math.sin(time * 4) * 0.08); }
      }
      // masks bob, bells sway, the portal turns, the choice arrows bounce
      Object.values(built.towns).forEach((m, i) => { if (m.mask) m.mask.position.y = 128 + Math.sin(time * 2 + i) * 6; m.bell.rotation.z = Math.sin(time * 1.6 + i) * 0.08; });
      if (built.castle?.portal.visible) { built.castle.portal.rotation.z = time; built.castle.portal.scale.setScalar(1 + Math.sin(time * 3) * 0.05); built.castle.beam.material.opacity = 0.1 + Math.sin(time * 2) * 0.04; }
      arrows.forEach((a, i) => { a.position.y = a.userData.base + Math.abs(Math.sin(time * 4 + i)) * 12; a.rotation.y = time * 2; });
      for (const [id, t] of Object.entries(built.tiles)) if (t.tile && pickables.includes(+id)) t.tile.position.y = 4.5 + Math.abs(Math.sin(time * 4)) * 4; else if (t.tile) t.tile.position.y = 4.5;
    }
    for (let i = fx.length - 1; i >= 0; i--) if (!fx[i](dt)) fx.splice(i, 1);
    sparks.update(dt);
    // camera
    if (fly) {
      fly.t += dt / 3.6;
      const k = 1 - Math.pow(1 - Math.min(1, fly.t), 3);
      cam.yaw = 2.6 * (1 - k) + userYaw * k; cam.pitch = 1.35 + (cam.tPitch - 1.35) * k; cam.dist = 2600 + (cam.tDist - 2600) * k;
      if (fly.t >= 1) fly = null;
    } else {
      if (focus && built) { cam.tTarget.copy(focus.group.position).multiplyScalar(0.55); cam.tTarget.y = 0; cam.tDist = Math.min(cam.tDist, 1100); focusUntil = now + 1400; focus = null; }
      if (now > focusUntil) { cam.tTarget.set(0, 0, 40); if (cam.tDist < 1000) cam.tDist += (1250 - cam.tDist) * dt; }
      cam.target.lerp(cam.tTarget, Math.min(1, dt * 2.2));
      cam.yaw += (userYaw + Math.sin(time * 0.15) * 0.06 - cam.yaw) * Math.min(1, dt * 4);
      cam.pitch += (cam.tPitch - cam.pitch) * Math.min(1, dt * 3);
      cam.dist += (cam.tDist - cam.dist) * Math.min(1, dt * 2.5);
    }
    camera.position.set(cam.target.x + Math.sin(cam.yaw) * Math.cos(cam.pitch) * cam.dist, cam.target.y + Math.sin(cam.pitch) * cam.dist, cam.target.z + Math.cos(cam.yaw) * Math.cos(cam.pitch) * cam.dist);
    camera.lookAt(cam.target);
    warm.intensity = 0.8 + Math.sin(time * 1.3) * 0.1;
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  return { sync: (p) => sync(p), hop, ripple, screen, flyIn, rebuild: build };
})();
