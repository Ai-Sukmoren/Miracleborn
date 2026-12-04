import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---------------- fonts and palette: crimson, black, gold and silver, like the logo
rep("""<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus+SC&family=IBM+Plex+Sans+Thai:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap">""",
    """<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700;900&family=Cinzel:wght@600;800&family=IBM+Plex+Sans+Thai:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&display=swap">""")
rep("""  --night: #0e0c1d;
  --panel: #18152f;
  --panel-2: #221d42;
  --line: #3a335f;
  --pearl: #f2ebdd;
  --mute: #a69fc4;
  --brass: #d1a94e;
  --lotus: #e892b6;
  --bell: #8fd6ea;
  --hp: #e0645a;
  --good: #8fd48a;
  --warn: #f0b155;
  --display: "Marcellus SC", "Trajan Pro", Georgia, serif;""", """  --night: #0b0610;
  --panel: #170b17;
  --panel-2: #241020;
  --line: #4a2034;
  --pearl: #f6eef3;
  --mute: #b89db0;
  --brass: #e8c36a;
  --lotus: #ff3d6e;
  --bell: #9fd6ff;
  --hp: #ff3d5a;
  --good: #8fe0a0;
  --warn: #ffb35c;
  --crimson: #c8143c;
  --gold-shine: linear-gradient(110deg, #b8862e 0%, #f7e3a3 22%, #fff8de 30%, #e8c36a 42%, #a8761f 60%, #f2d68a 78%, #b8862e 100%);
  --silver-shine: linear-gradient(110deg, #9aa0b8 0%, #ffffff 25%, #cfd3e2 45%, #8a8fa6 65%, #f4f6ff 85%, #9aa0b8 100%);
  --display: "Cinzel", "Trajan Pro", Georgia, serif;
  --deco: "Cinzel Decorative", "Cinzel", Georgia, serif;""")
rep("""  background-image: radial-gradient(1200px 700px at 70% -10%, #2a2255 0%, transparent 60%), radial-gradient(900px 600px at -10% 110%, #2b1736 0%, transparent 60%);""",
    """  background-image: radial-gradient(1100px 650px at 75% -10%, rgba(200,20,60,.32) 0%, transparent 60%), radial-gradient(900px 600px at -10% 110%, rgba(120,20,90,.35) 0%, transparent 60%), radial-gradient(700px 500px at 50% 50%, rgba(60,10,40,.4), transparent 70%);""")

# ---------------- header: the logo with a light sweep
rep("""  <div class="brand"><b>Miracleborn</b><small>Kingdom of the Neverending Toll · Chapter 1 slice · Caldoria</small></div>""",
    """  <div class="brand"><span class="logo"><img src="logo-title.webp" alt="Miracleborn: Kingdom of the Neverending Toll" width="900" height="333"></span><small>Miracleborn · Chapter 1 · Caldoria</small></div>""")
rep(""".brand { display: grid; line-height: 1.05; margin-right: auto; }
.brand b { font: 26px/1 var(--display); letter-spacing: 0.04em; color: var(--pearl); }
.brand small { font-size: 12px; color: var(--mute); letter-spacing: 0.08em; }""", """.brand { display: grid; line-height: 1.05; margin-right: auto; gap: 2px; }
.brand small { font-size: 11px; color: var(--mute); letter-spacing: 0.22em; text-transform: uppercase; padding-left: 6px; }
.logo { position: relative; display: block; width: clamp(180px, 26vw, 300px); overflow: hidden; border-radius: 10px; }
.logo img { display: block; width: 100%; height: auto; mix-blend-mode: screen; filter: drop-shadow(0 0 18px rgba(200,20,60,.45)); }
.logo::after { content: ""; position: absolute; inset: -20% -60%; background: linear-gradient(105deg, transparent 40%, rgba(255,248,222,.55) 50%, transparent 60%); mix-blend-mode: overlay; animation: sweep 4.5s ease-in-out infinite; pointer-events: none; }
@keyframes sweep { 0%, 55% { transform: translateX(-60%); } 100% { transform: translateX(60%); } }
/* shiny text */
.shine, .sheet h2, .modal h3, .scene .card .big, .cc-title {
  background: var(--gold-shine); background-size: 250% 100%; -webkit-background-clip: text; background-clip: text; color: transparent;
  animation: textshine 5s linear infinite; filter: drop-shadow(0 1px 0 rgba(0,0,0,.6)) drop-shadow(0 0 10px rgba(232,195,106,.25));
}
@keyframes textshine { from { background-position: 100% 0; } to { background-position: -150% 0; } }
.modal .kicker, .sectionlabel { background: var(--silver-shine); background-size: 250% 100%; -webkit-background-clip: text; background-clip: text; color: transparent; animation: textshine 6s linear infinite; }
.modal h3, .scene .card .big { font-family: var(--deco); letter-spacing: .01em; }""")

# panels: dark crimson glass with a gold hairline
rep(""".sheet { background: var(--panel); border: 1px solid var(--line); border-radius: 18px; padding: 14px; min-width: 0; }""",
    """.sheet { background: linear-gradient(180deg, rgba(36,14,30,.92), rgba(18,8,18,.92)); border: 1px solid var(--line); border-radius: 18px; padding: 14px; min-width: 0; box-shadow: inset 0 1px 0 rgba(232,195,106,.18), 0 18px 40px -24px #000; position: relative; }
.sheet::before { content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 1px; background: linear-gradient(135deg, rgba(232,195,106,.55), transparent 35%, transparent 65%, rgba(200,20,60,.55)); -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask-composite: exclude; pointer-events: none; }""")
rep(""".cta { padding: 13px 16px; border-radius: 14px; border: 0; font: 600 16px var(--body); background: linear-gradient(180deg, #e8c46d, var(--brass)); color: #1b1408; box-shadow: 0 10px 24px -12px rgba(209,169,78,.8); }""",
    """.cta { position: relative; overflow: hidden; padding: 14px 16px; border-radius: 14px; border: 1px solid #ffd98a; font: 800 17px var(--display); letter-spacing: .06em; background: linear-gradient(180deg, #ff4f74, var(--crimson) 60%, #8a0c2a); color: #fff6f0; text-shadow: 0 1px 0 #5a0018; box-shadow: 0 0 0 1px #5a0018, 0 12px 30px -10px rgba(255,61,110,.75), inset 0 1px 0 rgba(255,255,255,.35); }
.cta::after, .modal .choices button.primary::after { content: ""; position: absolute; inset: 0; background: linear-gradient(105deg, transparent 35%, rgba(255,255,255,.55) 50%, transparent 65%); transform: translateX(-120%); animation: btnshine 2.8s ease-in-out infinite; pointer-events: none; }
@keyframes btnshine { 60%, 100% { transform: translateX(120%); } }
.cta:not(:disabled) { animation: ctapulse 1.6s ease-in-out infinite; }
@keyframes ctapulse { 50% { box-shadow: 0 0 0 1px #5a0018, 0 0 28px 2px rgba(255,61,110,.6), inset 0 1px 0 rgba(255,255,255,.35); } }""")
rep(""".modal { width: min(560px, 100%); background: linear-gradient(180deg, #221d42, #18152f); border: 1px solid var(--line);""",
    """.modal { width: min(560px, 100%); background: radial-gradient(120% 80% at 50% -10%, rgba(200,20,60,.25), transparent 60%), linear-gradient(180deg, #23101f, #120812); border: 1px solid #6a2a40; box-shadow: 0 0 0 1px rgba(232,195,106,.18), 0 40px 80px -30px #000, 0 0 60px -20px rgba(200,20,60,.6);""")
rep(""".modal .choices button { text-align: left; padding: 11px 14px; border-radius: 12px; border: 1px solid var(--line); background: #1a1634; }""",
    """.modal .choices button { position: relative; overflow: hidden; text-align: left; padding: 11px 14px; border-radius: 12px; border: 1px solid var(--line); background: linear-gradient(180deg, #1f0e1c, #160a15); transition: transform .12s, border-color .2s; }
.modal .choices button:hover:not(:disabled) { transform: translateX(3px); }""")
rep(""".modal .choices button.primary { background: linear-gradient(180deg, #e8c46d, var(--brass)); color: #1b1408; border: 0; font-weight: 600; }""",
    """.modal .choices button.primary { background: linear-gradient(180deg, #ff4f74, var(--crimson) 65%, #8a0c2a); color: #fff6f0; border: 1px solid #ffd98a; font-weight: 700; text-shadow: 0 1px 0 #5a0018; }""")
rep(""".modal .choices button.primary small { color: #4a3a17; }""", """.modal .choices button.primary small { color: #ffd6df; }""")
rep(""".veil { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center;""", """.veil { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center; background-image: radial-gradient(circle at 50% 40%, rgba(120,10,40,.25), transparent 60%) !important;""")
rep(""".boardwrap { position: relative; border-radius: 22px; background: radial-gradient(circle at 50% 50%, #1e1a3c 0%, #120f26 70%); border: 1px solid var(--line); overflow: hidden; }""",
    """.boardwrap { position: relative; border-radius: 22px; background: radial-gradient(circle at 50% 50%, #2a0f20 0%, #0d0610 70%); border: 1px solid #5a2236; overflow: hidden; box-shadow: 0 0 0 1px rgba(232,195,106,.15), 0 30px 60px -30px #000, 0 0 50px -25px rgba(200,20,60,.7); }""")
rep(""".banner { position: fixed; left: 50%; top: 16%; z-index: 54; translate: -50% 0; padding: 10px 26px; border-radius: 99px; font: 22px var(--display);""",
    """.banner { position: fixed; left: 50%; top: 16%; z-index: 54; translate: -50% 0; padding: 12px 40px; border-radius: 4px; font: 900 26px var(--deco); font-style: italic; transform-origin: center; clip-path: polygon(4% 0, 100% 0, 96% 100%, 0 100%); text-shadow: 0 2px 0 rgba(255,255,255,.35); border-top: 2px solid #ffd98a; border-bottom: 2px solid #ffd98a;""")

# ---------------- anime effects: petals, cut-ins, slashes, victory
rep("""@media (prefers-reduced-motion: reduce) { .die, .die.big-hop,""", """#petals { position: fixed; inset: 0; z-index: 40; pointer-events: none; }
.cutin { position: fixed; inset: 0; z-index: 58; pointer-events: none; overflow: hidden; }
.cutin .lines { position: absolute; inset: -50%; background: repeating-conic-gradient(from 0deg at 50% 50%, rgba(255,255,255,.0) 0deg 4deg, rgba(255,230,240,.16) 4deg 5deg); animation: spin 0.9s linear; }
@keyframes spin { to { transform: rotate(12deg) scale(1.1); } }
.cutin .band { position: absolute; left: -10%; right: -10%; top: 38%; height: 150px; transform: skewY(-8deg); background: linear-gradient(90deg, #5a0018, var(--crimson) 30%, #ff3d6e 50%, var(--crimson) 70%, #5a0018); border-top: 4px solid #ffd98a; border-bottom: 4px solid #ffd98a; box-shadow: 0 0 60px rgba(255,61,110,.7); animation: bandin 1.15s cubic-bezier(.2,.9,.2,1) both; display: grid; place-items: center; }
@keyframes bandin { 0% { transform: skewY(-8deg) translateX(-110%); } 22% { transform: skewY(-8deg) translateX(0); } 80% { transform: skewY(-8deg) translateX(0); opacity: 1; } 100% { transform: skewY(-8deg) translateX(110%); opacity: 0; } }
.cutin .band b { font: 900 clamp(26px, 6vw, 54px)/1 var(--deco); font-style: italic; transform: skewY(8deg); background: var(--gold-shine); background-size: 250% 100%; -webkit-background-clip: text; background-clip: text; color: transparent; animation: textshine 1.2s linear infinite; filter: drop-shadow(0 3px 0 #3a0010); white-space: nowrap; }
.cutin .band small { position: absolute; top: 10px; left: 50%; transform: translateX(-50%) skewY(8deg); font: 800 14px var(--display); letter-spacing: .5em; color: #fff; text-shadow: 0 1px 0 #5a0018; }
.cutin .flash { position: absolute; inset: 0; background: #fff; animation: flash .35s ease-out both; }
@keyframes flash { from { opacity: .8; } to { opacity: 0; } }
.slash { position: absolute; left: 50%; top: 45%; width: 160%; height: 6px; background: linear-gradient(90deg, transparent, #fff 40%, #ffd1dc 60%, transparent); box-shadow: 0 0 16px #ff3d6e; transform: translate(-50%, -50%) rotate(-28deg) scaleX(0); animation: slash .32s ease-out both; pointer-events: none; z-index: 3; }
@keyframes slash { 50% { transform: translate(-50%, -50%) rotate(-28deg) scaleX(1); opacity: 1; } 100% { transform: translate(-50%, -50%) rotate(-28deg) scaleX(1.1); opacity: 0; } }
.fighter { position: relative; }
.impact { position: absolute; left: 50%; top: 42%; width: 120px; height: 120px; translate: -50% -50%; pointer-events: none; z-index: 2; background: conic-gradient(from 0deg, transparent 0 10deg, #fff 10deg 14deg, transparent 14deg 40deg, #ffd98a 40deg 44deg, transparent 44deg 80deg, #fff 80deg 83deg, transparent 83deg 130deg, #ff9db5 130deg 134deg, transparent 134deg 190deg, #fff 190deg 193deg, transparent 193deg 250deg, #ffd98a 250deg 254deg, transparent 254deg 310deg, #fff 310deg 313deg, transparent 313deg); -webkit-mask: radial-gradient(circle, transparent 18%, #000 20%, #000 60%, transparent 62%); mask: radial-gradient(circle, transparent 18%, #000 20%, #000 60%, transparent 62%); animation: impact .4s ease-out both; }
@keyframes impact { from { transform: scale(.3) rotate(0); opacity: 1; } to { transform: scale(1.4) rotate(25deg); opacity: 0; } }
.victory { position: fixed; inset: 0; z-index: 72; display: grid; place-items: center; pointer-events: none; }
.victory b { font: 900 clamp(46px, 11vw, 110px)/1 var(--deco); font-style: italic; background: var(--gold-shine); background-size: 250% 100%; -webkit-background-clip: text; background-clip: text; color: transparent; filter: drop-shadow(0 4px 0 #5a0018) drop-shadow(0 0 30px rgba(255,61,110,.7)); animation: vic 1.6s cubic-bezier(.2,1.5,.4,1) both, textshine 1.2s linear infinite; }
@keyframes vic { 0% { transform: scale(2.4) rotate(-6deg); opacity: 0; } 20% { transform: scale(1) rotate(-6deg); opacity: 1; } 80% { opacity: 1; } 100% { transform: scale(1.05) rotate(-6deg); opacity: 0; } }
.splash { position: fixed; inset: 0; z-index: 80; display: grid; place-items: center; background: radial-gradient(circle at 50% 45%, #2a0a1c, #07030a 70%); cursor: pointer; padding: max(16px, env(safe-area-inset-top, 0px)) max(16px, env(safe-area-inset-right, 0px)) max(16px, env(safe-area-inset-bottom, 0px)) max(16px, env(safe-area-inset-left, 0px)); }
.splash .art { position: relative; width: min(860px, 96vw); overflow: hidden; border-radius: 18px; animation: splashin 1.4s cubic-bezier(.2,.9,.3,1) both; }
.splash .art img { display: block; width: 100%; height: auto; mix-blend-mode: screen; }
.splash .art::after { content: ""; position: absolute; inset: -20% -60%; background: linear-gradient(105deg, transparent 42%, rgba(255,250,230,.6) 50%, transparent 58%); mix-blend-mode: overlay; animation: sweep 3.2s ease-in-out infinite .8s; }
@keyframes splashin { from { opacity: 0; transform: scale(1.08); filter: blur(6px) brightness(2); } }
.splash p { margin: 18px 0 0; text-align: center; font: 800 15px var(--display); letter-spacing: .4em; text-transform: uppercase; color: #ffd6df; animation: blink 1.6s ease-in-out infinite; }
@keyframes blink { 50% { opacity: .35; } }
@media (prefers-reduced-motion: reduce) { .cutin, .slash, .impact, .victory b, .splash .art, .splash .art::after, .logo::after, .cta, .cta::after, .shine, .sheet h2, .modal h3, .scene .card .big { animation: none !important; } }
@media (prefers-reduced-motion: reduce) { .die, .die.big-hop,""")

# ---------------- JS: petals, cut-in, victory, splash
rep("""function banner(text, color) {""", """// rose petals drifting down over everything (anime-style ambience; petals, never smoke)
(() => {
  if (REDUCED) return;
  const c = document.createElement('canvas');
  c.id = 'petals';
  document.body.appendChild(c);
  const g = c.getContext('2d');
  let W = 0, H = 0;
  const fit = () => { const d = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; c.width = W * d; c.height = H * d; c.style.width = W + 'px'; c.style.height = H + 'px'; g.setTransform(d, 0, 0, d, 0, 0); };
  fit(); addEventListener('resize', fit);
  const P = Array.from({ length: 22 }, () => ({ x: Math.random() * innerWidth, y: Math.random() * innerHeight, s: 5 + Math.random() * 7, v: 18 + Math.random() * 30, w: Math.random() * 6, r: Math.random() * 6, hue: Math.random() < 0.8 }));
  let last = performance.now();
  (function loop(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    g.clearRect(0, 0, W, H);
    for (const p of P) {
      p.y += p.v * dt; p.x += Math.sin(now / 900 + p.w) * 18 * dt + 8 * dt; p.r += dt * 1.4;
      if (p.y > H + 20) { p.y = -20; p.x = Math.random() * W; }
      g.save(); g.translate(p.x, p.y); g.rotate(p.r); g.scale(1, 0.55 + Math.sin(p.r * 2) * 0.35);
      g.fillStyle = p.hue ? 'rgba(220,30,70,.55)' : 'rgba(255,200,215,.5)';
      g.beginPath(); g.moveTo(0, -p.s); g.quadraticCurveTo(p.s, 0, 0, p.s); g.quadraticCurveTo(-p.s, 0, 0, -p.s); g.fill();
      g.restore();
    }
    requestAnimationFrame(loop);
  })(last);
})();
// an anime cut-in: speed lines, a crimson band with the foe's name, a flash
async function cutIn(title, sub = 'ENCOUNTER') {
  if (REDUCED) return;
  const c = document.createElement('div');
  c.className = 'cutin';
  c.innerHTML = `<div class="flash"></div><div class="lines"></div><div class="band"><small>${esc(sub)}</small><b>${esc(title)}</b></div>`;
  layer.appendChild(c);
  Bell.rattle(5);
  await sleep(1150);
  c.remove();
}
function victorySplash(text = 'VICTORY!') {
  if (REDUCED) return;
  const v = document.createElement('div');
  v.className = 'victory';
  v.innerHTML = `<b>${esc(text)}</b>`;
  layer.appendChild(v);
  setTimeout(() => v.remove(), 1650);
}
function slashOn(elm) {
  if (REDUCED || !elm) return;
  const s = document.createElement('i'); s.className = 'slash'; elm.appendChild(s);
  const k = document.createElement('i'); k.className = 'impact'; elm.appendChild(k);
  setTimeout(() => { s.remove(); k.remove(); }, 450);
}
function banner(text, color) {""")
# cut-in before a human battle; slashes on hits; victory splash
rep("""  return new Promise((res) => {
    const v = document.createElement('div');
    v.className = 'veil';
    const lines = intro ? [intro] : [];""", """  await cutIn(foe.name, foe.kind === 'monster' ? `ENCOUNTER · ${REGIONS[foe.region || 'heart'].name.toUpperCase()}` : foe.kind === 'pvp' ? 'CHALLENGE' : 'BOSS BATTLE');
  return new Promise((res) => {
    const v = document.createElement('div');
    v.className = 'veil';
    const lines = intro ? [intro] : [];""")
rep("""        if (to) { to.classList.remove('flashhit', 'hitshake'); void to.offsetWidth; to.classList.add('flashhit', 'hitshake'); }""",
    """        if (to) { to.classList.remove('flashhit', 'hitshake'); void to.offsetWidth; to.classList.add('flashhit', 'hitshake'); slashOn(to); }""")
rep("""    const finish = (result) => { ended = true;""", """    const finish = (result) => { ended = true; if (result === 'win') { victorySplash(); Bell.win(); }""")
# splash screen with the full logo before setup
rep("""async function setup() {
  layer.textContent = '';""", """let splashed = false;
async function setup() {
  layer.textContent = '';
  if (!splashed) {
    splashed = true;
    await new Promise((res) => {
      const sp = document.createElement('div');
      sp.className = 'splash';
      sp.innerHTML = `<div><div class="art"><img src="logo.webp" alt="Miracleborn: Kingdom of the Neverending Toll" width="1280" height="853"></div><p>Tap to begin</p></div>`;
      sp.addEventListener('click', () => { Bell.unlock(); Bell.win(); sp.remove(); res(); }, { once: true });
      layer.appendChild(sp);
    });
  }""")

# ---------------- 3D: crimson night sky and a big moon behind the castle, like the logo
rep("""gr.addColorStop(0, '#05040d'); gr.addColorStop(0.55, '#1a1440'); gr.addColorStop(1, '#3a1f4a');""", """gr.addColorStop(0, '#050208'); gr.addColorStop(0.5, '#1e0a1e'); gr.addColorStop(0.8, '#4a0e26'); gr.addColorStop(1, '#6a1430');""")
rep("""  // stars: small geometric points, no haze""", """  // a great pale moon, low over the mountains, as on the title art
  {
    const moonTex = tex(256, 256, (g) => {
      const r = g.createRadialGradient(118, 112, 10, 128, 128, 120); r.addColorStop(0, '#fbf6f8'); r.addColorStop(0.7, '#d9d2e2'); r.addColorStop(1, '#a89cb8');
      g.fillStyle = r; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill();
      g.fillStyle = 'rgba(120,105,140,.28)';
      [[90, 100, 22], [160, 80, 14], [150, 160, 26], [80, 170, 12], [190, 130, 10], [120, 60, 9]].forEach(([x, y, rr]) => { g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); });
    });
    const moonS = new T.Sprite(new T.SpriteMaterial({ map: moonTex, transparent: true, depthWrite: false, fog: false }));
    moonS.scale.set(760, 760, 1); moonS.position.set(-700, 900, -2600); scene.add(moonS);
    const halo = glow(0xff8fb0, 1500, 0.35); halo.position.copy(moonS.position); scene.add(halo);
    // a crimson ribbon circling the sky, like the ring on the title art
    const ring = new T.Mesh(new T.TorusGeometry(1300, 6, 8, 160), new T.MeshBasicMaterial({ color: 0xff3d6e, transparent: true, opacity: 0.55, blending: T.AdditiveBlending, depthWrite: false }));
    ring.position.set(0, 820, -900); ring.rotation.set(1.25, 0.2, 0); scene.add(ring);
  }
  // stars: small geometric points, no haze""")
rep("""const pts = new T.Points(g, new T.PointsMaterial({ color: 0xe892b6, size: 4,""", """const pts = new T.Points(g, new T.PointsMaterial({ color: 0xff3d6e, size: 4.5,""")
rep("""scene.add(new T.HemisphereLight(0xa9b8d6, 0x2a2018, 0.8));""", """scene.add(new T.HemisphereLight(0xc0b4d8, 0x3a1420, 0.8));""")
rep("""  const warm = new T.PointLight(0xffc477, 0.9, 900, 1.6);""", """  const warm = new T.PointLight(0xff6a8a, 0.9, 900, 1.6);""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
