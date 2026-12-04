// A rigged, hand-built pixel-art hero (the Gladiator), drawn in code. Runs in a browser (Canvas 2D).
// Each body part is a vector shape rasterised to a hard-edged pixel mask at the frame's own resolution, then
// cel-shaded from the top left (a lit rim, a body tone, a shadow band), given a 1 px outline in a dark tint of its
// own colour, and stacked back to front. Poses come from a skeleton, so every animation moves smoothly.
// Output: window.RIG.render(setName, frameIndex) → ImageData (136×129), and window.RIG.SETS (frame counts).
(() => {
  const FW = 136, FH = 129, SS = 4, GROUND = 121;
  const hex = (h) => { const v = parseInt(h.slice(1), 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]; };
  const mixc = (a, b, t) => a.map((x, i) => Math.round(x + (b[i] - x) * t));
  const INK = hex('#1d1220');
  // a material: light, base, shade, deep (outline is the deep tone pushed toward the ink)
  const M = (base, light, shade, deep) => ({ base: hex(base), light: hex(light), shade: hex(shade), deep: hex(deep) });
  const MAT = {
    skin: M('#f4c39c', '#ffe2c8', '#d98f6c', '#9a5440'),
    hair: M('#9a5228', '#c97a3e', '#6a3218', '#3e1a0e'),
    steel: M('#c4ccdb', '#f4f8ff', '#8590a8', '#4a5068'),
    steelDark: M('#8f99b0', '#c4ccdb', '#5f6880', '#343a50'),
    gold: M('#e8b24a', '#ffe08a', '#b07a28', '#6e4414'),
    red: M('#cf2f3c', '#f2646a', '#8e1a2e', '#56101e'),
    cape: M('#b8243a', '#e0485a', '#7c1430', '#480a1e'),
    capeIn: M('#7c1430', '#9a2038', '#5a0c24', '#36061a'),
    leather: M('#8a5430', '#b27446', '#5e3418', '#38200e'),
    cloth: M('#efe2c4', '#ffffff', '#c8b48e', '#8a7654'),
    bronze: M('#c98a3c', '#f0b860', '#8e5622', '#5a3212'),
    blade: M('#dfe8f4', '#ffffff', '#9fb0c8', '#5a6a86'),
    eye: M('#2a2a5a', '#5a6ab0', '#1a1a3a', '#0e0e22'),
    glow: M('#8fd8ff', '#ffffff', '#4aa8ff', '#2a5ac8'),
  };

  // ---- vector helpers (frame px; the canvas is scaled by SS)
  const cv = document.createElement('canvas'); cv.width = FW * SS; cv.height = FH * SS;
  const g = cv.getContext('2d', { willReadFrequently: true });
  const P = (x, y) => [x, y];
  const dir = (a) => [Math.sin(a), Math.cos(a)]; // 0 points down, + turns toward the front (right)
  const add = (p, a, l) => { const d = dir(a); return [p[0] + d[0] * l, p[1] + d[1] * l]; };
  const lerp = (a, b, t) => a + (b - a) * t;
  // a tapered capsule from a to b
  function capsule(a, b, w1, w2) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
    g.beginPath();
    g.moveTo(a[0] + nx * w1, a[1] + ny * w1); g.lineTo(b[0] + nx * w2, b[1] + ny * w2);
    g.arc(b[0], b[1], w2, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI, true);
    g.lineTo(a[0] - nx * w1, a[1] - ny * w1);
    g.arc(a[0], a[1], w1, Math.atan2(-ny, -nx), Math.atan2(-ny, -nx) + Math.PI, true);
    g.closePath(); g.fill();
  }
  const poly = (pts) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill(); };
  const ell = (c, rx, ry, rot = 0) => { g.beginPath(); g.ellipse(c[0], c[1], rx, ry, rot, 0, Math.PI * 2); g.fill(); };

  // rasterise whatever `draw` paints into a hard 1x mask (coverage ≥ 45%)
  function mask(draw) {
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height);
    g.setTransform(SS, 0, 0, SS, 0, 0); g.fillStyle = '#fff'; g.strokeStyle = '#fff';
    draw();
    const d = g.getImageData(0, 0, cv.width, cv.height).data, m = new Uint8Array(FW * FH);
    for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) {
      let s = 0;
      for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) s += d[(((y * SS + j) * cv.width) + x * SS + i) * 4 + 3];
      m[y * FW + x] = s / (SS * SS * 255) >= 0.45 ? 1 : 0;
    }
    return m;
  }
  const at = (m, x, y) => (x < 0 || y < 0 || x >= FW || y >= FH ? 0 : m[y * FW + x]);

  // ---- the frame buffer: colour + which part owns each pixel
  let buf, own, partNo;
  const clear = () => { buf = new Uint8ClampedArray(FW * FH * 4); own = new Int16Array(FW * FH).fill(-1); partNo = 0; };
  const put = (x, y, c, a = 255) => { if (x < 0 || y < 0 || x >= FW || y >= FH) return; const i = (y * FW + x) * 4; buf[i] = c[0]; buf[i + 1] = c[1]; buf[i + 2] = c[2]; buf[i + 3] = a; };
  // a shaded part: lit rim toward the top left, shadow toward the bottom right, outline all round.
  // opts.shade: shadow depth (px), opts.flat: no shading, opts.noOutline, opts.decal(m): extra pixels after shading
  function part(mat, draw, opts = {}) {
    const m = mask(draw), id = partNo++;
    const sd = opts.shade ?? 3, ld = opts.light ?? 1;
    const ox = opts.lx ?? 1, oy = opts.ly ?? 1; // light comes from (-ox, -oy)
    if (!opts.noOutline) for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) {
      if (m[y * FW + x]) continue;
      if (at(m, x + 1, y) || at(m, x - 1, y) || at(m, x, y + 1) || at(m, x, y - 1)) { put(x, y, mixc(mat.deep, INK, 0.45)); own[y * FW + x] = id; }
    }
    for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) {
      if (!m[y * FW + x]) continue;
      let c = mat.base;
      if (!opts.flat) {
        const nearDark = !at(m, x + ox * sd, y + oy * sd), nearLight = !at(m, x - ox * ld, y - oy * ld);
        if (nearDark) c = (!at(m, x + ox, y + oy) ? mixc(mat.shade, mat.deep, 0.35) : mat.shade);
        else if (nearLight) c = mat.light;
      }
      put(x, y, c); own[y * FW + x] = id;
    }
    if (opts.decal) opts.decal(m, id);
    return m;
  }
  // a dithered soft shadow on the ground
  function groundShadow(cx, w, k = 1) {
    for (let x = Math.round(cx - w); x <= cx + w; x++) for (let dy = -2; dy <= 2; dy++) {
      const u = (x - cx) / w, v = dy / 2.6; if (u * u + v * v > 1) continue;
      if ((x + dy) % 2 === 0 || u * u + v * v < 0.45) { const i = ((GROUND + dy) * FW + x) * 4; if (!buf[i + 3]) put(x, GROUND + dy, [40, 30, 50], Math.round(90 * k)); }
    }
  }

  // ---- the Gladiator, from a pose
  // pose: x,y root offset; rot (whole body around the feet); lean; head; sw/se sword shoulder/elbow; hw/he shield arm;
  // fh/fk front hip/knee; bh/bk back hip/knee; blade (sword angle offset); cape (sway); squash; glow; smear; hit (flash)
  function draw(pose) {
    const p = { x: 0, y: 0, rot: 0, lean: 0, head: 0, sw: -0.35, se: -0.25, hw: 0.5, he: -1.1, fh: 0.2, fk: -0.12, bh: -0.2, bk: 0.1, blade: 0, cape: 0, squash: 0, glow: 0, smear: 0, hit: 0, crouch: 0, ...pose };
    clear();
    const sq = 1 - p.squash * 0.12;
    // root: the hips. Everything is placed relative to the feet so the body rotates around them.
    const feet = [68 + p.x, GROUND];
    const R = (pt) => { // squash toward the ground, then rotate around the feet
      let x = pt[0], y = feet[1] - (feet[1] - pt[1]) * sq;
      const c = Math.cos(p.rot), s = Math.sin(p.rot), dx = x - feet[0], dy = y - feet[1];
      return [feet[0] + dx * c - dy * s, feet[1] + dx * s + dy * c];
    };
    const hip = [66 + p.x, 84 + p.y + p.crouch];
    const neck = add(hip, Math.PI + p.lean, 24);
    const headC = add(neck, Math.PI + p.lean + p.head, 18);
    const shF = add(neck, Math.PI / 2 + p.lean, -13); // sword shoulder (toward the back of the figure, image left)
    shF[1] += 3;
    const shB = add(neck, Math.PI / 2 + p.lean, 13); shB[1] += 3;
    const legs = (h, k, side) => {
      const hp = [hip[0] + side * 7, hip[1]];
      const kn = add(hp, h + side * 0.1, 15), an = add(kn, h + k, 15);
      return { hp, kn, an };
    };
    // ground every foot that would sink below the floor
    const LF = legs(p.fh, p.fk, 1), LB = legs(p.bh, p.bk, -1);
    const lift = Math.max(0, Math.max(LF.an[1], LB.an[1]) + 3 - GROUND);
    if (lift && p.rot === 0) for (const L of [LF, LB]) for (const k of ['hp', 'kn', 'an']) L[k][1] -= lift;
    const ofs = lift && p.rot === 0 ? lift : 0;
    const T = (pt) => R([pt[0], pt[1] - (pt === hip || pt === neck || pt === headC || pt === shF || pt === shB ? ofs : 0)]);
    const H = T(hip), N = T(neck), HC = T(headC), SF = T(shF), SB = T(shB);
    const rot = p.rot;
    const arm = (sh, a1, a2) => { const el = add(sh, a1 + rot, 13), hd = add(el, a1 + a2 + rot, 12); return { el, hd }; };
    const AS = arm(SF, p.sw, p.se), AH = arm(SB, p.hw, p.he);
    const leg = (L) => ({ hp: R(L.hp), kn: R(L.kn), an: R(L.an) });
    const lf = leg(LF), lb = leg(LB);
    const body = Math.PI + p.lean + rot;

    if (!p.rot) groundShadow(68 + p.x, 22, 1 - Math.min(0.7, Math.max(0, (GROUND - 3 - Math.max(lf.an[1], lb.an[1])) / 30)));
    // 1. the cape, behind everything: a curtain from the shoulders, swaying back (image left)
    const capeTop = add(N, body, -2), sway = p.cape;
    part(MAT.cape, () => {
      const bl = [capeTop[0] - 12, capeTop[1] + 2], br = [capeTop[0] + 12, capeTop[1] + 2];
      const tipL = [H[0] - 20 - sway * 10, H[1] + 28 - Math.abs(sway) * 4], tipM = [H[0] + 2 - sway * 7, H[1] + 18], tipR = [H[0] + 26 - sway * 3, H[1] + 26];
      g.beginPath(); g.moveTo(bl[0], bl[1]);
      g.quadraticCurveTo(bl[0] - 14 - sway * 6, bl[1] + 18, tipL[0], tipL[1]);
      g.lineTo(tipM[0] - 3, tipM[1] - 4); g.lineTo(tipM[0], tipM[1]); g.lineTo(tipM[0] + 4, tipM[1] - 5); g.lineTo(tipR[0], tipR[1]);
      g.quadraticCurveTo(br[0] + 16, br[1] + 12, br[0], br[1]); g.closePath(); g.fill();
    }, { shade: 4 });
    // 2. the back leg (darker: it's in shadow) and boot
    const legPart = (L, mat, back) => {
      part(back ? MAT.leather : MAT.leather, () => capsule(L.hp, L.kn, 5.2, 4.2), { shade: back ? 6 : 3 }); // thigh
      const shinEnd = [L.an[0], L.an[1] - 3];
      part(back ? MAT.steelDark : MAT.steel, () => capsule(L.kn, shinEnd, 4.4, 3.8), { shade: 2 }); // greave
      part(back ? MAT.steelDark : MAT.steel, () => ell([L.kn[0] + 0.5, L.kn[1]], 5, 4.4), { shade: 2 }); // knee guard
      part(MAT.leather, () => { capsule([L.an[0], L.an[1] - 4], [L.an[0], L.an[1]], 4.6, 4.8); const toe = [L.an[0] + 6.5, L.an[1] + 1.5]; capsule([L.an[0] - 2.5, L.an[1] + 0.5], toe, 4, 3); }, { shade: 2,
        decal: () => { for (let dx = -4; dx <= 4; dx++) put(Math.round(L.an[0] + dx), Math.round(L.an[1] - 4), MAT.gold.shade); } }); // boot with a cuff
    };
    legPart(lb, MAT.leather, true);
    // 3. the shield arm's upper part sits behind the torso? No: the shield is in front. The sword arm (image left) is behind.
    // sword arm (behind the torso), then the sword
    const swordArm = () => {
      part(MAT.steelDark, () => capsule(SF, AS.el, 5, 4.4), { shade: 2 });
      part(MAT.leather, () => capsule(AS.el, AS.hd, 4.6, 4.2), { shade: 2 });
    };
    const sword = () => {
      const a = p.sw + p.se + rot + p.blade - 0.2; // the blade points down-forward from the fist
      const hilt = AS.hd, tip = add(hilt, a, 46), guard1 = add(hilt, a + Math.PI / 2, 6), guard2 = add(hilt, a - Math.PI / 2, 6), pom = add(hilt, a, -7);
      part(MAT.leather, () => capsule(pom, hilt, 1.8, 1.8), { flat: true });
      part(MAT.blade, () => { const b0 = add(hilt, a, 3); const n = Math.PI / 2; poly([add(b0, a + n, 3), add(add(b0, a, 36), a + n, 3), tip, add(add(b0, a, 36), a - n, 3), add(b0, a - n, 3)]); }, {
        shade: 2, lx: 1, ly: 0,
        decal: () => { for (let k = 6; k < 30; k++) { const q = add(add(hilt, a, k), a + Math.PI / 2, 0.6); put(Math.round(q[0]), Math.round(q[1]), MAT.blade.light); } },
      });
      part(MAT.gold, () => { capsule(guard1, guard2, 2.2, 2.2); ell(pom, 2.6, 2.6); }, { shade: 2 });
      part(MAT.leather, () => ell(hilt, 3.4, 3.2), { shade: 1 }); // the fist's glove over the grip
    };
    // the slash smear on the attack's fastest frames
    if (p.smear) {
      const c = AS.hd, r = 40;
      part(MAT.blade, () => { g.beginPath(); g.arc(c[0] - 4, c[1] + 4, r, -2.2 + p.smear * 0.3, 0.6 + p.smear * 0.2); g.arc(c[0] - 4, c[1] + 4, r - 9, 0.5 + p.smear * 0.2, -2.0 + p.smear * 0.3, true); g.closePath(); g.fill(); }, { shade: 4, noOutline: true, lx: -1, ly: 1 });
    }
    swordArm(); sword();
    // 4. torso: breastplate over a cream tunic, red scarf, belt
    const tTop = add(N, body, -1), tBot = add(H, body, 3);
    part(MAT.cloth, () => { const n = body + Math.PI / 2; poly([add(tBot, n, 11), add(tBot, n, -11), add(add(tBot, body, 12), n, -12), add(add(tBot, body, 12), n, 12)]); }, { shade: 3 }); // tunic skirt
    part(MAT.steel, () => { const n = body + Math.PI / 2; g.beginPath(); const a = add(tTop, n, -13), b = add(tTop, n, 13), c = add(tBot, n, 10), d = add(tBot, n, -10); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.quadraticCurveTo(b[0] + 3, (b[1] + c[1]) / 2, c[0], c[1]); g.lineTo(d[0], d[1]); g.quadraticCurveTo(a[0] - 3, (a[1] + d[1]) / 2, a[0], a[1]); g.closePath(); g.fill(); }, {
      shade: 4,
      decal: (m) => { // gold trim down the middle and along the bottom, a highlight streak
        const n = body + Math.PI / 2;
        for (let k = 2; k < 22; k++) { const q = add(add(tTop, body, -k), n, 1); if (at(m, Math.round(q[0]), Math.round(q[1]))) put(Math.round(q[0]), Math.round(q[1]), k % 6 === 0 ? MAT.gold.light : MAT.gold.base); }
        for (let k = -7; k <= 7; k++) { const q = add(add(tBot, body, -1), n, k); if (at(m, Math.round(q[0]), Math.round(q[1]))) put(Math.round(q[0]), Math.round(q[1]), MAT.gold.shade); }
        for (let k = 4; k < 12; k++) { const q = add(add(tTop, body, -k), n, -6); if (at(m, Math.round(q[0]), Math.round(q[1]))) put(Math.round(q[0]), Math.round(q[1]), MAT.steel.light); }
      },
    });
    part(MAT.leather, () => { const n = body + Math.PI / 2; capsule(add(add(tBot, body, -2), n, -11), add(add(tBot, body, -2), n, 11), 2.6, 2.6); }, { shade: 1, decal: () => { const b = add(tBot, body, -2); for (let dy = -2; dy <= 1; dy++) for (let dx = -2; dx <= 2; dx++) if (Math.abs(dx) === 2 || dy === -2 || dy === 1) put(Math.round(b[0] + dx), Math.round(b[1] + dy), MAT.gold.base); } });
    // pauldrons
    part(MAT.steel, () => ell([SF[0] - 1, SF[1] - 1], 8, 6.5, -0.3), { shade: 3 });
    // 5. front leg
    legPart(lf, MAT.leather, false);
    // 6. scarf and head
    part(MAT.red, () => { const n = body + Math.PI / 2; capsule(add(N, n, -7), add(N, n, 7), 3.6, 3.6); const tail = add(add(N, n, -6), body - 0.4 - p.cape * 0.4, -14); capsule(add(N, n, -5), tail, 3.2, 1.6); }, { shade: 2 });
    const hb = p.lean + p.head + rot; // the head's own "down"
    const hn = hb + Math.PI / 2;
    const HX = (dx, dy) => add(add(HC, hb, dy * 1.18), hn, dx * 1.18); // a point on the face: dx toward the image right, dy down
    // ears and face
    part(MAT.skin, () => { ell(HX(0, 1), 15.5, 16, -p.lean - p.head); ell(HX(-12.5, 3), 3.5, 4.5); ell(HX(12.5, 3), 3.5, 4.5); poly([HX(-9, 8), HX(9, 8), HX(3, 15), HX(-3, 15)]); }, { shade: 4, lx: -1, ly: 1 });
    // hair: a big swept crown of spikes, side locks over the ears, and fringe locks over the brow
    part(MAT.hair, () => {
      ell(HX(-1, -8), 17.5, 11.5, -p.lean - p.head);
      const sp = [[-2.2, 24], [-1.65, 27], [-1.1, 28], [-0.5, 29], [0.1, 27], [0.65, 26], [1.2, 24], [1.75, 21]];
      g.beginPath();
      sp.forEach(([a, r]) => {
        const aa = a - p.lean - p.head, c = HX(-1, -5);
        const base = (q) => [c[0] + Math.sin(q) * 14, c[1] - Math.cos(q) * 12];
        const t = [c[0] + Math.sin(aa - 0.28) * r, c[1] - Math.cos(aa - 0.28) * r * 0.82];
        const p0 = base(aa - 0.34), p1 = base(aa + 0.3);
        g.moveTo(p0[0], p0[1]); g.lineTo(t[0], t[1]); g.lineTo(p1[0], p1[1]); g.lineTo(c[0], c[1]); g.closePath();
      });
      g.fill();
      poly([HX(-15, -6), HX(-10, -4), HX(-11, 6), HX(-14, 11), HX(-15, 2)]);
      poly([HX(15, -6), HX(10, -4), HX(11, 5), HX(13, 10), HX(15, 2)]);
      poly([HX(-14, -11), HX(14, -11), HX(13, -5), HX(10, -6), HX(8, -2), HX(5, -6), HX(2, 0), HX(0, -6), HX(-3, -2), HX(-6, -6), HX(-9, -3), HX(-12, -6)]);
    }, { shade: 4, decal: (m) => { for (let k = 0; k < 9; k++) { const q = HX(-9 + k * 1.4, -14 + Math.abs(k - 4) * 0.6); const x = Math.round(q[0]), y = Math.round(q[1]); if (at(m, x, y)) put(x, y, MAT.hair.light); } } });
    // the face's features go on top of the hair, so the fringe never hides them
    {
      for (const [ex, ey, w] of [[6, 1, 4], [-5, 1, 3]]) {
        const e = HX(ex, ey), x0 = Math.round(e[0] - 1), y0 = Math.round(e[1] - 3);
        for (let dy = 0; dy < 6; dy++) for (let dx = 0; dx < w; dx++) put(x0 + dx, y0 + dy, dy === 0 ? INK : dy <= 2 ? MAT.eye.base : dy === 5 ? MAT.eye.light : [70, 90, 170]);
        put(x0 + w - 2, y0 + 1, [255, 255, 255]); put(x0 + w - 2, y0 + 2, [255, 255, 255]); put(x0, y0 + 4, [200, 220, 255]);
        put(x0 - 1, y0, INK); put(x0 + w, y0, INK); put(x0 + w, y0 + 1, INK);
        for (let dx = -1; dx <= w; dx++) put(x0 + dx, y0 - 3 + (dx === -1 ? 1 : 0), MAT.hair.deep);
        if (p.hit) { for (let dy = 0; dy < 6; dy++) for (let dx = 0; dx < w; dx++) put(x0 + dx, y0 + dy, MAT.skin.base); for (let dx = 0; dx < w; dx++) put(x0 + dx, y0 + 3 + (dx % 2), INK); }
      }
      const mo = HX(2, 9); for (let dx = 0; dx < 3; dx++) put(Math.round(mo[0] + dx), Math.round(mo[1]), p.hit ? INK : MAT.skin.deep);
      const ck = HX(9, 5); put(Math.round(ck[0]), Math.round(ck[1]), [238, 140, 128]); put(Math.round(ck[0] + 1), Math.round(ck[1]), [238, 140, 128]);
      const ns = HX(2, 5); put(Math.round(ns[0]), Math.round(ns[1]), MAT.skin.shade);
    }
    // 7. the shield arm and the round bronze shield in front
    part(MAT.steel, () => ell([SB[0] + 1, SB[1] - 1], 8, 6.5, 0.3), { shade: 3 });
    part(MAT.steelDark, () => capsule(SB, AH.el, 4.4, 4), { shade: 2 });
    const sc = add(add(AH.el, p.hw + p.he + rot, 5), Math.PI / 2 + rot, 4);
    const shR = 19;
    part(MAT.bronze, () => ell(sc, shR * 0.82, shR, 0), {
      shade: 4,
      decal: (m) => {
        // a gold rim ring, rivets, and a sun emblem in the middle
        for (let a = 0; a < Math.PI * 2; a += 0.05) { const x = Math.round(sc[0] + Math.sin(a) * (shR * 0.82 - 2.2)), y = Math.round(sc[1] + Math.cos(a) * (shR - 2.2)); if (at(m, x, y)) put(x, y, a > 2.2 && a < 4.4 ? MAT.gold.light : MAT.gold.base); }
        for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; put(Math.round(sc[0] + Math.sin(a) * (shR * 0.82 - 4.5)), Math.round(sc[1] + Math.cos(a) * (shR - 4.5)), MAT.gold.light); }
        for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2 + 0.2; for (let r = 2; r < 7; r++) { const x = Math.round(sc[0] + Math.sin(a) * r * 0.82), y = Math.round(sc[1] + Math.cos(a) * r); put(x, y, r < 4 ? MAT.gold.light : MAT.gold.base); } }
        for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) if (dx * dx + dy * dy <= 4) put(Math.round(sc[0] + dx), Math.round(sc[1] + dy), dx + dy < 0 ? MAT.gold.light : MAT.gold.base);
      },
    });
    // 8. a skill glow ring and the hurt flash
    if (p.glow > 0) {
      const k = p.glow;
      for (let a = 0; a < Math.PI * 2; a += 0.03) for (const rr of [shR + 3 + k * 4, shR + 5 + k * 6]) {
        const x = Math.round(sc[0] + Math.sin(a) * rr * 0.85), y = Math.round(sc[1] + Math.cos(a) * rr);
        if ((x + y) % (rr > shR + 6 ? 2 : 1) === 0) put(x, y, rr > shR + 6 ? MAT.glow.base : MAT.glow.light, 230);
      }
    }
    if (p.hit) for (let i = 0; i < buf.length; i += 4) if (buf[i + 3] > 200 && own[i / 4] >= 0) { buf[i] = Math.min(255, buf[i] + 90); buf[i + 1] = Math.min(255, buf[i + 1] + 60); buf[i + 2] = Math.min(255, buf[i + 2] + 60); }
    return new ImageData(buf, FW, FH);
  }

  // ---- the animations: keyframes (time 0..1) eased between, sampled to the old sheet's frame counts
  const IDLE = {};
  const K = (t, pose) => ({ t, pose });
  const ANIMS = {
    idle: { n: 8, loop: true, keys: [K(0, { y: 0, cape: 0 }), K(0.5, { y: 1.5, cape: 0.35, sw: -0.3, se: -0.2, hw: 0.47 }), K(1, { y: 0, cape: 0 })] },
    walk: { n: 9, loop: true, keys: [
      K(0, { fh: 0.55, fk: -0.25, bh: -0.5, bk: 0.35, sw: -0.45, hw: 0.55, cape: 0.4, y: 0 }),
      K(0.25, { fh: 0.05, fk: -0.05, bh: -0.05, bk: 0.6, sw: -0.15, hw: 0.35, cape: 0.6, y: -1.5 }),
      K(0.5, { fh: -0.5, fk: 0.35, bh: 0.55, bk: -0.25, sw: 0.25, hw: 0.15, cape: 0.4, y: 0 }),
      K(0.75, { fh: -0.05, fk: 0.6, bh: 0.05, bk: -0.05, sw: -0.15, hw: 0.35, cape: 0.6, y: -1.5 }),
      K(1, { fh: 0.55, fk: -0.25, bh: -0.5, bk: 0.35, sw: -0.45, hw: 0.55, cape: 0.4, y: 0 })] },
    run: { n: 8, loop: true, keys: [
      K(0, { lean: 0.32, fh: 0.9, fk: -0.9, bh: -0.7, bk: 0.9, sw: -0.9, se: -1.2, hw: 0.9, cape: 1, y: 1 }),
      K(0.25, { lean: 0.32, fh: 0.2, fk: -0.2, bh: -0.1, bk: 1.6, sw: -0.4, hw: 0.5, cape: 1.2, y: -4 }),
      K(0.5, { lean: 0.32, fh: -0.7, fk: 0.9, bh: 0.9, bk: -0.9, sw: 0.4, se: -0.9, hw: 0.1, cape: 1, y: 1 }),
      K(0.75, { lean: 0.32, fh: -0.1, fk: 1.6, bh: 0.2, bk: -0.2, sw: -0.4, hw: 0.5, cape: 1.2, y: -4 }),
      K(1, { lean: 0.32, fh: 0.9, fk: -0.9, bh: -0.7, bk: 0.9, sw: -0.9, se: -1.2, hw: 0.9, cape: 1, y: 1 })] },
    attack: { n: 12, keys: [
      K(0, {}), K(0.25, { lean: -0.18, crouch: 3, sw: -2.7, se: -0.6, blade: 0.3, hw: 0.6, fh: 0.4, bh: -0.35, cape: -0.2 }),
      K(0.4, { lean: 0.3, crouch: 4, sw: 0.9, se: -0.2, blade: 0.6, smear: 1, hw: 0.2, fh: 0.6, fk: -0.5, bh: -0.5, bk: 0.4, x: 6, cape: 0.9 }),
      K(0.55, { lean: 0.38, crouch: 5, sw: 1.5, se: 0.1, blade: 0.9, smear: 2, hw: 0.1, fh: 0.7, fk: -0.6, bh: -0.6, bk: 0.5, x: 8, cape: 1.1 }),
      K(0.75, { lean: 0.2, crouch: 3, sw: 1.0, se: -0.1, blade: 0.6, x: 6, fh: 0.5, bh: -0.4, cape: 0.6 }),
      K(1, {})] },
    skill: { n: 11, keys: [
      K(0, {}), K(0.25, { crouch: 4, lean: 0.1, hw: 1.2, he: -1.6, glow: 0.2, cape: 0.3 }),
      K(0.5, { crouch: 5, lean: 0.25, hw: 1.5, he: -1.5, glow: 1, x: 5, fh: 0.5, bh: -0.4, cape: 0.8 }),
      K(0.75, { crouch: 4, lean: 0.2, hw: 1.45, he: -1.5, glow: 0.7, x: 5, fh: 0.45, bh: -0.35, cape: 0.6 }),
      K(1, {})] },
    hurt: { n: 6, keys: [K(0, {}), K(0.25, { hit: 1, lean: -0.35, head: -0.25, x: -5, sw: -0.6, hw: 0.7, cape: -0.5, crouch: 2 }), K(0.6, { lean: -0.2, head: -0.1, x: -4, sw: -0.4, crouch: 2 }), K(1, {})] },
    death: { n: 7, hold: true, keys: [K(0, {}), K(0.3, { hit: 1, lean: -0.3, head: -0.3, crouch: 6, fk: 0.5, bk: 0.4, cape: -0.4 }), K(0.6, { lean: -0.6, crouch: 14, fh: 0.9, fk: -1.4, bh: 0.6, bk: -1.2, sw: -1.2, hw: 1.2, rot: -0.6 }), K(1, { lean: -0.2, crouch: 4, rot: -1.45, sw: -2.2, hw: 2.2, fh: 0.2, bh: -0.1, cape: 0.2, y: -2, x: 4 })] },
    jump: { n: 6, keys: [K(0, { crouch: 5, squash: 1, fh: 0.6, fk: -1.1, bh: 0.4, bk: -0.9 }), K(0.35, { y: -18, fh: 0.4, fk: -0.4, bh: -0.3, bk: 0.5, sw: -0.8, hw: 0.9, cape: -0.8 }), K(0.7, { y: -24, fh: 0.9, fk: -1.4, bh: 0.6, bk: -1.2, sw: -1, hw: 1, cape: -1 }), K(1, { y: -12, fh: 0.3, fk: -0.5, bh: -0.2, bk: 0.3, cape: -0.6 })] },
    land: { n: 4, keys: [K(0, { crouch: 7, squash: 1.2, fh: 0.7, fk: -1.2, bh: 0.5, bk: -1, cape: 0.6 }), K(0.5, { crouch: 3, squash: 0.4, cape: 0.3 }), K(1, {})] },
    guard: { n: 4, hold: true, keys: [K(0, {}), K(1, { crouch: 4, lean: 0.15, hw: 1.35, he: -1.75, sw: -0.4, se: -0.9, fh: 0.4, fk: -0.4, bh: -0.4, bk: 0.3, cape: 0.2 })] },
    recover: { n: 6, keys: [K(0, { crouch: 6, lean: 0.3, fh: 0.6, fk: -1, bh: 0.4, bk: -0.8 }), K(0.6, { crouch: 2, lean: 0.1, cape: 0.4 }), K(1, {})] },
  };
  const ease = (t) => t * t * (3 - 2 * t);
  function poseAt(name, f) {
    const A = ANIMS[name], n = A.n, t = A.loop ? f / n : f / Math.max(1, n - 1);
    const ks = A.keys; let i = 0; while (i < ks.length - 2 && ks[i + 1].t <= t) i++;
    const a = ks[i], b = ks[i + 1], u = ease(Math.max(0, Math.min(1, (t - a.t) / (b.t - a.t || 1))));
    const keys = new Set([...Object.keys(a.pose), ...Object.keys(b.pose)]), out = {};
    const DEF = { x: 0, y: 0, rot: 0, lean: 0, head: 0, sw: -0.35, se: -0.25, hw: 0.5, he: -1.1, fh: 0.2, fk: -0.12, bh: -0.2, bk: 0.1, blade: 0, cape: 0, squash: 0, glow: 0, smear: 0, hit: 0, crouch: 0 };
    for (const k of keys) { const va = a.pose[k] ?? DEF[k], vb = b.pose[k] ?? DEF[k]; out[k] = k === 'hit' || k === 'smear' ? (u < 0.5 ? va : vb) : lerp(va, vb, u); }
    if (name === 'idle' || name === 'walk' || name === 'run') out.cape = (out.cape || 0) + Math.sin((f / n) * Math.PI * 2) * 0.15;
    return out;
  }
  window.RIG = { FW, FH, SETS: Object.fromEntries(Object.entries(ANIMS).map(([k, v]) => [k, v.n])), render: (name, f) => draw(poseAt(name, f)), pose: draw };
})();
