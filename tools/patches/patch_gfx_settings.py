# Graphics settings (⚙ in the header): presets Auto/Low/Medium/High/Ultra or your own mix of resolution, shadows,
# frame limit, effects, weather, map particles, FPS counter and smooth edges. Also clears battle effects on close.
import io, os, re
p = os.path.join(os.path.dirname(__file__), '..', '..', 'index.html')
s = io.open(p, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:90], n)
    s = s.replace(old, new)

# ---- the settings store
rep("""let pickResolve = null;
// ---------------------------------------------------------------- the 3D board (three.js); the SVG board is the fallback""",
r"""let pickResolve = null;
// ---------------------------------------------------------------- graphics settings (the ⚙ button): saved in this browser
const GFX = (() => {
  const COARSE = matchMedia('(pointer: coarse)').matches;
  const PRESETS = {
    low: { res: 0.75, shadows: 'off', fps: 30, effects: 'light', weather: false, mapfx: false, aa: false },
    medium: { res: 1, shadows: 'hard', fps: 60, effects: 'full', weather: true, mapfx: true, aa: false },
    high: { res: 1.5, shadows: 'soft', fps: 0, effects: 'full', weather: true, mapfx: true, aa: true },
    ultra: { res: 2, shadows: 'soft', fps: 0, effects: 'full', weather: true, mapfx: true, aa: true, big: true },
  };
  // Auto: phones start at Medium with a 60 FPS limit; computers at High. Both adapt to keep the frame rate up.
  const AUTO = COARSE ? { ...PRESETS.medium, res: 1.25, auto: true } : { ...PRESETS.high, auto: true };
  let st = { preset: 'auto', showFps: true, custom: null };
  try { Object.assign(st, JSON.parse(localStorage.getItem('mb-gfx') || '{}')); } catch {}
  const subs = [];
  const get = () => {
    const base = st.preset === 'custom' && st.custom ? st.custom : st.preset === 'auto' ? AUTO : PRESETS[st.preset] || AUTO;
    return { ...base, preset: st.preset, showFps: st.showFps !== false };
  };
  const save = () => { try { localStorage.setItem('mb-gfx', JSON.stringify(st)); } catch {} subs.forEach((f) => { try { f(get()); } catch {} }); };
  return {
    get, PRESETS, COARSE,
    on: (f) => subs.push(f),
    preset(name) { st.preset = name; save(); },
    // changing one option turns the preset into your own mix
    option(k, v) { if (k === 'showFps') { st.showFps = v; return save(); } const cur = get(); st.custom = { ...cur, [k]: v, auto: false }; delete st.custom.preset; delete st.custom.showFps; st.preset = 'custom'; save(); },
  };
})();
// ---------------------------------------------------------------- the 3D board (three.js); the SVG board is the fallback""")

# ---- renderer: antialias, resolution and shadows from the settings
rep("try { renderer = new T.WebGLRenderer({ antialias: true }); } catch { return null; }",
    "try { renderer = new T.WebGLRenderer({ antialias: !!GFX.get().aa, powerPreference: 'high-performance' }); } catch { return null; }")
rep("""  renderer.setPixelRatio(Math.min(COARSE ? 1.5 : 2, window.devicePixelRatio || 1));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = COARSE ? T.BasicShadowMap : T.PCFSoftShadowMap; // soft-edged shadows where the GPU can afford them""",
"""  // the 3D resolution: below 1 renders fewer pixels (faster); above 1 is sharper on high-density screens
  const prFor = (g) => (g.res <= 1 ? g.res : Math.min(g.res, Math.max(window.devicePixelRatio || 1, g.big ? 1.5 : 1)));
  renderer.setPixelRatio(prFor(GFX.get()));
  renderer.shadowMap.enabled = GFX.get().shadows !== 'off';
  renderer.shadowMap.type = GFX.get().shadows === 'soft' ? T.PCFSoftShadowMap : T.BasicShadowMap;""")
rep("""  moon.shadow.mapSize.set(COARSE ? 1024 : 2048, COARSE ? 1024 : 2048);""",
"""  { const g = GFX.get(), n = g.shadows === 'soft' ? (g.big ? 4096 : 2048) : 1024; moon.shadow.mapSize.set(n, n); moon.castShadow = g.shadows !== 'off'; }""")
# apply changes live, right after the resize observer is set up
rep("""  new ResizeObserver(resize).observe(wrap);
  resize();
""", """  new ResizeObserver(resize).observe(wrap);
  resize();
  GFX.on((g) => {
    renderer.setPixelRatio(prFor(g)); resize();
    const on = g.shadows !== 'off', type = g.shadows === 'soft' ? T.PCFSoftShadowMap : T.BasicShadowMap, n = g.shadows === 'soft' ? (g.big ? 4096 : 2048) : 1024;
    if (renderer.shadowMap.enabled !== on || renderer.shadowMap.type !== type || moon.shadow.mapSize.x !== n) {
      renderer.shadowMap.enabled = on; renderer.shadowMap.type = type; moon.castShadow = on; moon.shadow.mapSize.set(n, n);
      if (moon.shadow.map) { moon.shadow.map.dispose(); moon.shadow.map = null; }
      scene.traverse((o) => { if (o.material) [].concat(o.material).forEach((m) => (m.needsUpdate = true)); });
      renderer.shadowMap.needsUpdate = true;
    }
  });
""")
# seasonal particles over the map can be switched off
rep("const fallP = new T.Points(fg, fallM); fallP.frustumCulled = false; scene.add(fallP);",
    "const fallP = new T.Points(fg, fallM); fallP.frustumCulled = false; scene.add(fallP); fallP.visible = GFX.get().mapfx !== false; GFX.on((g) => (fallP.visible = g.mapfx !== false));")
# FPS counter on/off, and the frame limit
rep("const fpsChip = document.createElement('div'); fpsChip.className = 'fpschip'; fpsChip.setAttribute('aria-label', 'Frames per second'); wrap.appendChild(fpsChip);",
    "const fpsChip = document.createElement('div'); fpsChip.className = 'fpschip'; fpsChip.setAttribute('aria-label', 'Frames per second'); wrap.appendChild(fpsChip);\n  fpsChip.hidden = !GFX.get().showFps; GFX.on((g) => (fpsChip.hidden = !g.showFps));\n  let lastDraw = 0;")
rep("""  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000);""", """  function frame(now) {
    // a frame limit (30 or 60) skips screen refreshes in between: steadier and cooler on phones
    const cap = GFX.get().fps;
    if (cap && now - lastDraw < 1000 / cap - 1.5) { requestAnimationFrame(frame); return; }
    lastDraw = now;
    const dt = Math.min(0.05, (now - last) / 1000);""")
# the automatic adjusting only runs on Auto
rep("    if (!covered && !document.hidden) {\n      perfAcc += dt; perfN++;", "    if (!covered && !document.hidden && GFX.get().auto) {\n      perfAcc += dt; perfN++;")
rep("const pr = renderer.getPixelRatio(), maxPr = Math.min(COARSE ? 1.5 : 2, window.devicePixelRatio || 1);",
    "const pr = renderer.getPixelRatio(), maxPr = Math.max(1, prFor(GFX.get()));")
rep("if (pr > 1) { renderer.setPixelRatio(Math.max(1, pr - 0.25)); resize(); }", "if (pr > 0.75) { renderer.setPixelRatio(Math.max(0.75, pr - 0.25)); resize(); }")
# the flatShading warning
s, k = re.subn(r"(MeshLambertMaterial\(\{[^}]*?), flatShading: true", lambda m: m.group(1), s); assert k == 4, k

# ---- battle effects end with the battle
n = s.count("v.remove(); document.body.classList.remove('inbattle');")
rep("v.remove(); document.body.classList.remove('inbattle');", "v.remove(); document.body.classList.remove('inbattle'); SFVFX.clear();", n)

# ---- the ⚙ button and panel
rep("""    <button class="iconbtn" id="helpBtn" type="button" data-tip="How to play">""",
    """    <button class="iconbtn" id="gfxBtn" type="button" data-tip="Graphics" aria-label="Graphics settings"><span class="ic">⚙</span><span class="lbl">Graphics</span></button>
    <button class="iconbtn" id="helpBtn" type="button" data-tip="How to play">""")
rep(".fpschip.slow { color: #f2c46d; }", """.gfxrow { margin: 12px 0 0; } .gfxrow > b { display: block; font-size: 13px; margin-bottom: 6px; } .gfxrow > small { display: block; color: var(--mute); font-size: 11.5px; margin-top: 4px; }
.gfxpills { display: flex; flex-wrap: wrap; gap: 6px; }
.gfxpills button { flex: 1 1 auto; min-width: 64px; padding: 8px 10px; border-radius: 10px; border: 1px solid rgba(79, 157, 255, .35); background: rgba(22, 38, 59, .55); color: inherit; font: 600 13px inherit; cursor: pointer; }
.gfxpills button[aria-pressed="true"] { background: #2f6fd8; border-color: #8fb6ff; color: #fff; }
.fpschip[hidden] { display: none; }
.fpschip.slow { color: #f2c46d; }""")
rep("document.getElementById('helpBtn').addEventListener('click', () => howTo());", r"""document.getElementById('helpBtn').addEventListener('click', () => howTo());
// the graphics panel: a preset, or your own mix; every change applies at once
function gfxPanel() {
  const v = document.createElement('div');
  v.className = 'veil';
  const rows = [
    ['preset', 'Quality', [['auto', 'Auto'], ['low', 'Low'], ['medium', 'Medium'], ['high', 'High'], ['ultra', 'Ultra']], 'Auto adjusts the 3D sharpness to keep the game smooth. Change any option below to make your own mix.'],
    ['res', 'Resolution', [[0.5, '50%'], [0.75, '75%'], [1, '100%'], [1.5, '150%'], [2, '200%']], 'Lower is faster. Above 100% only helps on sharp (high-density) screens.'],
    ['shadows', 'Shadows', [['off', 'Off'], ['hard', 'Hard'], ['soft', 'Soft']], ''],
    ['fps', 'Frame limit', [[30, '30'], [60, '60'], [0, 'No limit']], '30 saves battery and heat on phones.'],
    ['effects', 'Battle effects', [['off', 'Off'], ['light', 'Light'], ['full', 'Full']], 'Light keeps the hit effects but drops the glow and the weather.'],
    ['weather', 'Battle weather', [[false, 'Off'], [true, 'On']], ''],
    ['mapfx', 'Map particles', [[false, 'Off'], [true, 'On']], 'Falling leaves, petals and snow over the board.'],
    ['showFps', 'FPS counter', [[false, 'Hide'], [true, 'Show']], ''],
    ['aa', 'Smooth edges', [[false, 'Off'], [true, 'On']], 'Takes effect the next time the game loads.'],
  ];
  const draw = () => {
    const g = GFX.get();
    v.innerHTML = `<div class="modal" role="dialog" aria-modal="true" aria-label="Graphics settings" style="width:min(560px,100%)"><p class="kicker">Settings</p><h3>Graphics</h3>
      ${g.preset === 'custom' ? '<p class="hint">Your own mix. Pick a preset to go back.</p>' : ''}
      ${rows.map(([k, label, opts, note]) => `<div class="gfxrow"><b>${label}</b><div class="gfxpills">${opts.map(([val, t]) => `<button type="button" data-k="${k}" data-v='${JSON.stringify(val)}' aria-pressed="${(k === 'preset' ? g.preset : g[k]) === val || (k !== 'preset' && !!g[k] === val && typeof val === 'boolean') ? 'true' : 'false'}">${t}</button>`).join('')}</div>${note ? `<small>${note}</small>` : ''}</div>`).join('')}
      <div class="choices" style="margin-top:16px"><button type="button" class="primary" data-close>Done</button></div></div>`;
    v.querySelectorAll('[data-k]').forEach((b) => b.addEventListener('click', () => { const k = b.dataset.k, val = JSON.parse(b.dataset.v); if (k === 'preset') GFX.preset(val); else GFX.option(k, val); draw(); }));
    v.querySelector('[data-close]').addEventListener('click', () => v.remove());
  };
  draw();
  v.addEventListener('click', (e) => { if (e.target === v) v.remove(); });
  layer.appendChild(v);
}
document.getElementById('gfxBtn').addEventListener('click', () => gfxPanel());""")
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('patched; battle close handlers:', n)
