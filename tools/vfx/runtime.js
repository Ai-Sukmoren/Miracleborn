// ---- the game's overlay for the effects above. Two fixed canvases over the whole page at 1 art px = SC css px:
// a "light" canvas (cleared to black, shown with an additive blend) and a "color" canvas over it.
// Effects are placed on DOM elements (fighters, the money counter, board spaces) by their screen rectangles.
// World units are 2 per art px, as in the library.
const SC = 3, PX = 2;
let cvL = null, cvC = null, ctxL, ctxC, fr = null, imgL, imgC, raf = 0, last = 0, broken = false, frameNo = 0;
const live = [];
let clipFn = null, lastClip = '';
const setup = () => {
  if (cvL || broken) return !broken;
  try {
    cvL = document.createElement('canvas'); cvC = document.createElement('canvas');
    cvL.className = 'sfvfx sfvfx-light'; cvC.className = 'sfvfx';
    for (const c of [cvL, cvC]) c.setAttribute('aria-hidden', 'true');
    document.body.append(cvL, cvC);
    ctxL = cvL.getContext('2d'); ctxC = cvC.getContext('2d');
    if (!ctxL || !ctxC) throw new Error('no 2d');
    return true;
  } catch (e) { broken = true; return false; }
};
const resize = () => {
  const w = Math.ceil(innerWidth / SC), h = Math.ceil(innerHeight / SC);
  if (fr && fr.w === w && fr.h === h) return;
  for (const c of [cvL, cvC]) { c.width = w; c.height = h; c.style.width = `${w * SC}px`; c.style.height = `${h * SC}px`; }
  imgL = ctxL.createImageData(w, h); imgC = ctxC.createImageData(w, h);
  fr = { w, h, ox: 0, oy: 0, light: new Uint32Array(imgL.data.buffer), color: new Uint32Array(imgC.data.buffer) };
};
const tick = (now) => {
  const dt = Math.min(0.05, (now - last) / 1000); last = now; frameNo++;
  resize();
  fr.light.fill(0xff000000); fr.color.fill(0);
  for (let i = live.length - 1; i >= 0; i--) {
    const e = live[i];
    try {
      if (e.owner && !e.owner.isConnected && !e.stopped) { e.stopped = true; if (e.fx.stop) e.fx.stop(); else { live.splice(i, 1); continue; } }
      if (e.wait > 0) { e.wait -= dt; continue; }
      e.fx.update(dt);
      if (e.fx.done() || (e.stopped && (e.left = (e.left ?? 3) - dt) <= 0)) live.splice(i, 1);
    } catch (err) { live.splice(i, 1); console.warn('vfx', err); }
  }
  for (const layer of ['back', 'front']) for (const e of live) if (e.wait <= 0) { try { e.fx.draw(fr, layer); } catch (err) { e.wait = Infinity; } }
  ctxL.putImageData(imgL, 0, 0); ctxC.putImageData(imgC, 0, 0);
  // keep everything inside the clip box (the battle stage), so the HUD, captions and buttons stay clear
  const cl = clipFn && clipFn(), cr = cl && box(cl);
  const clip = cr ? `inset(${Math.max(0, cr.top)}px ${Math.max(0, innerWidth - cr.right)}px ${Math.max(0, innerHeight - cr.bottom)}px ${Math.max(0, cr.left)}px)` : 'none';
  if (clip !== lastClip) { cvL.style.clipPath = cvC.style.clipPath = lastClip = clip; }
  if (live.length) raf = requestAnimationFrame(tick);
  else { raf = 0; cvL.style.display = cvC.style.display = 'none'; }
};
// the player's graphics settings (GFX, the ⚙ panel): effects 'full' | 'light' (no glow, no weather) | 'off'
const gfx = () => { try { return GFX.get(); } catch { return { effects: 'full', weather: true }; } };
const add = (fx, { wait = 0, owner = null } = {}) => {
  if (!fx || gfx().effects === 'off' || !setup()) return null;
  cvL.style.visibility = gfx().effects === 'light' ? 'hidden' : '';
  const e = { fx, wait, owner };
  live.push(e);
  if (!raf) { cvL.style.display = cvC.style.display = 'block'; last = performance.now(); raf = requestAnimationFrame(tick); }
  return { stop() { if (fx.stop) fx.stop(); else { const i = live.indexOf(e); if (i >= 0) live.splice(i, 1); } }, fx };
};
const make = (name, o) => { try { return FXLIB[name](o); } catch (err) { console.warn('vfx', name, err); return null; } };
const W = (px) => (px / SC) * PX; // screen px → world units
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const box = (elm) => { if (!elm || !elm.getBoundingClientRect) return null; const r = elm.getBoundingClientRect(); return r.width && r.height ? r : null; };
const sizeOf = (r, k = 1) => clamp((r.height / 320) * k, 0.45, 1.3);
let seed = 1;
// the drawn character inside a fighter, read from its <img> each frame (art px; alpha 0 where it isn't)
const scratch = document.createElement('canvas'), sctx = scratch.getContext('2d', { willReadFrequently: true });
const silhouetteOf = (elm) => {
  let at = -1, cache = null;
  return () => {
    if (at === frameNo) return cache;
    at = frameNo; cache = null;
    try {
      const im = elm.tagName === 'IMG' ? elm : elm.querySelector('img.charimg, img');
      if (!im || !im.complete || !im.naturalWidth || !im.isConnected) return null;
      const r = im.getBoundingClientRect(); if (!r.width || !r.height) return null;
      const x = Math.floor(r.left / SC), y = Math.floor(r.top / SC), w = Math.max(1, Math.round(r.width / SC)), h = Math.max(1, Math.round(r.height / SC));
      if (w > 400 || h > 400) return null;
      scratch.width = w; scratch.height = h;
      const flip = (() => { const t = getComputedStyle(im).transform; const m = t && t !== 'none' && t.match(/matrix\(([^,]+)/); return m ? parseFloat(m[1]) < 0 : false; })();
      sctx.clearRect(0, 0, w, h); sctx.imageSmoothingEnabled = false;
      // keep the image's aspect inside its box (the sprites use object-fit: contain)
      const k = Math.min(w / im.naturalWidth, h / im.naturalHeight), dw = im.naturalWidth * k, dh = im.naturalHeight * k;
      sctx.save(); if (flip) { sctx.translate(w, 0); sctx.scale(-1, 1); }
      sctx.drawImage(im, (w - dw) / 2, h - dh, dw, dh); sctx.restore();
      cache = { x, y, w, h, data: new Uint32Array(sctx.getImageData(0, 0, w, h).data.buffer) };
    } catch (err) { cache = null; }
    return cache;
  };
};
const actorOf = (elm) => {
  let lastFeet = null;
  const feet = () => { const r = elm.isConnected && box(elm); if (r) lastFeet = [W(r.left + r.width / 2), W(r.bottom - r.height * 0.04)]; return lastFeet || [0, 0]; };
  return { feet, silhouette: silhouetteOf(elm), head: () => { const r = box(elm); return r ? [W(r.left + r.width / 2), W(r.top + r.height * 0.2)] : feet(); } };
};
const mid = (r, ky = 0.45) => [W(r.left + r.width / 2), W(r.top + r.height * ky)];
const feetY = (r) => W(r.bottom - r.height * 0.04);
const atPoint = (x, y) => ({ getBoundingClientRect: () => ({ left: x - 40, top: y - 80, width: 80, height: 90, right: x + 40, bottom: y + 10 }) });

return {
  ok: () => gfx().effects !== 'off' && setup(),
  // drop every effect at once (a battle closing); the canvases hide on the next frame
  clear() { live.length = 0; clipFn = null; },
  // fn returns the element to keep effects inside (or null for the whole screen)
  clipTo(fn) { clipFn = fn; },
  // ---- combat
  slash(elm, { facing = 1, combo = false } = {}) {
    const r = box(elm); if (!r) return null;
    const [x, y] = mid(r), base = { x, y, size: sizeOf(r), facing, seed: seed++ };
    const h = add(make('slash', base));
    if (combo) add(make('slash', { ...base, tilt: 0.6, from: 0.55, to: -2.75, seed: seed++ }), { wait: 0.16 });
    return h;
  },
  impact(elm, { angle = 0, size = 1, cool = false, ricochet = false } = {}) {
    const r = box(elm); if (!r) return null;
    const [x, y] = mid(r, 0.42);
    const o = { x, y, angle, size: sizeOf(r, size), seed: seed++, kind: ricochet ? 'ricochet' : 'hit' };
    if (cool) o.ramp = ['#ffffff', '#dffcff', '#7ff3ff', '#1ab8e6', '#1a6fb8', '#183a7a'].map((h) => { const v = parseInt(h.slice(1), 16); return (255 << 24) | ((v & 255) << 16) | (v & 0xff00) | ((v >> 16) & 255); });
    return add(make('impact', o));
  },
  explode(elm, size = 1) {
    const r = box(elm); if (!r) return null;
    const [x] = mid(r);
    return add(make('explosion', { x, y: feetY(r), ground: feetY(r), size: sizeOf(r, size), seed: seed++ }));
  },
  // a bolt from the sky onto a fighter
  lightning(elm) {
    const r = box(elm); if (!r) return null;
    const [x] = mid(r);
    return add(make('lightning', { kind: 'strike', clouds: false, x, ground: feetY(r), top: W(Math.max(0, r.top - r.height * 0.9)), size: sizeOf(r), seed: seed++ }));
  },
  zap(elm) {
    const r = box(elm); if (!r) return null;
    const [x, y] = mid(r);
    return add(make('lightning', { kind: 'impact', x, y, ground: feetY(r), size: sizeOf(r, 0.8), seed: seed++ }));
  },
  fire(elm, duration = 0.7) {
    const r = box(elm); if (!r) return null;
    const a = actorOf(elm);
    return add(make('fire', { actor: a, box: [W(r.left), W(r.top), W(r.width), W(r.height)], size: sizeOf(r), duration, seed: seed++ }));
  },
  frost(elm) {
    const r = box(elm); if (!r) return null;
    const [x] = mid(r);
    return add(make('ice', { kind: 'crystals', x, ground: feetY(r), size: sizeOf(r), hold: 0.7, seed: seed++ }));
  },
  // a shot of energy from one element to another; colors 'cyan' | 'gold' | 'pink'
  bolt(fromElm, toElm, colors = 'cyan') {
    const a = box(fromElm), b = box(toElm); if (!a || !b) return null;
    const [fx, fy] = mid(a, 0.42), [tx, ty] = mid(b, 0.42);
    const ang = Math.atan2(ty - fy, tx - fx);
    return add(make('energy', { kind: 'bolt', actor: { hand: () => ({ x: fx + Math.cos(ang) * 40, y: fy, a: ang }) }, to: [tx, ty], colors, charge: 0.18, seed: seed++ }));
  },
  holy(elm) {
    const r = box(elm); if (!r) return null;
    const [x] = mid(r);
    return add(make('holy-light', { x, ground: feetY(r), hold: 0.7, width: 13 * sizeOf(r), seed: seed++ }));
  },
  shield(elm, fromElm) {
    const r = box(elm); if (!r) return null;
    const h = add(make('shield', { actor: actorOf(elm), radius: Math.max(30, W(r.height) * 0.42), hold: 0.9, hits: [], seed: seed++ }));
    const s = box(fromElm);
    if (h && s && h.fx.hit) setTimeout(() => { try { const [x, y] = mid(s, 0.42), [cx] = mid(r); h.fx.hit(cx + Math.sign(x - cx) * W(r.width) * 0.4, y); } catch {} }, 380);
    return h;
  },
  blackHole(elm) {
    const r = box(elm); if (!r) return null;
    const [x, y] = mid(r, 0.4);
    return add(make('black-hole', { x, y, ground: feetY(r), radius: 22 * sizeOf(r), life: 1.6, seed: seed++ }));
  },
  blink(elm) {
    const r = box(elm); if (!r) return null;
    return add(make('movement', { kind: 'blink', actor: actorOf(elm), ground: feetY(r), distance: 0, seed: seed++ }));
  },
  heal(elm, kind = 'heal') {
    if (!box(elm)) return null;
    return add(make('heal', { kind, actor: actorOf(elm), seed: seed++ }));
  },
  powerUp(elm) {
    const r = box(elm); if (!r) return null;
    return add(make('power-up', { actor: actorOf(elm), size: sizeOf(r), seed: seed++ }));
  },
  // ---- screen points (px): board spaces, the coin counter
  healAt(x, y, kind = 'heal') { return add(make('heal', { kind, x: W(x), y: W(y), count: 10, seed: seed++ })); },
  powerUpAt(x, y) { return add(make('power-up', { x: W(x), y: W(y), size: 0.8, seed: seed++ })); },
  sparkleAt(x, y, size = 19) { return add(make('sparkle', { x: W(x), y: W(y), size, seed: seed++ })); },
  explodeAt(x, y, size = 0.5) { return add(make('explosion', { x: W(x), y: W(y), ground: W(y), size, seed: seed++ })); },
  // coins popping out at a point and flying into an element (the money counter)
  coins(x, y, toElm, n = 5) {
    let target = toElm;
    const actor = { feet: () => { const r = box(target); return r ? [W(r.left + r.width / 2), W(r.top + r.height / 2)] : [W(x), W(y)]; } };
    for (let i = 0; i < n; i++) add(make('pickup', { x: W(x + (i - (n - 1) / 2) * 28), y: W(y), item: i % 3 === 2 ? 'gem' : 'coin', actor, magnet: true, wait: 0.45 + i * 0.06, seed: seed++ }), { wait: i * 0.05 });
    return true;
  },
  // ---- ambience over a stage element; it stops by itself once `owner` leaves the page
  weather(stageEl, owner, kinds) {
    const g = gfx(); if (g.effects !== 'full' || g.weather === false) return [];
    const r = box(stageEl); if (!r) return [];
    const area = { x: W(r.left), y: W(r.top), w: W(r.width), h: W(r.height) };
    const fl = stageEl.querySelector('.floor'), fb = box(fl), ground = fb ? W(fb.top + 6) : W(r.bottom - r.height * 0.12);
    const out = [];
    // light ambience: thin, and nothing piling up on the floor (no snow drift, leaf litter or grass strip)
    for (const k of kinds) {
      const o = { area, ground, seed: seed++, density: 0.5 };
      if (k === 'fog') o.density = 0.4;
      if (k === 'snow') o.drift = false;
      if (k === 'falling-leaves') { o.leaves = 18; o.litter = false; }
      if (k === 'fireflies') { o.grass = false; o.density = 0.45; }
      const h = add(make(k, o), { owner });
      if (h) out.push(h);
    }
    return out;
  },
};
