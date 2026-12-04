import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


CSS = """/* the dice tray: crimson felt in a gold frame; ivory dice with crimson gem pips */
.dbox { position: fixed; inset: 0; z-index: 57; display: grid; place-items: center; pointer-events: none; background: radial-gradient(circle at 50% 50%, rgba(10,3,8,.55), rgba(10,3,8,.15) 60%, transparent 75%); animation: dfade .2s ease both; }
@keyframes dfade { from { opacity: 0; } }
.dtray { position: relative; width: min(380px, 88vw); height: 230px; border-radius: 26px; overflow: hidden;
  background: radial-gradient(120% 90% at 50% 40%, #5a1026 0%, #33081a 55%, #1a040d 100%), repeating-linear-gradient(45deg, rgba(255,255,255,.025) 0 2px, transparent 2px 5px);
  background-blend-mode: normal, overlay;
  box-shadow: 0 0 0 3px #b8954c, 0 0 0 6px #3a0c18, 0 0 0 7px #e8c36a, 0 30px 70px -20px #000, inset 0 0 40px rgba(0,0,0,.65), 0 0 60px -10px rgba(200,20,60,.55);
  animation: trayin .28s cubic-bezier(.2,1.3,.4,1) both; perspective: 700px; }
@keyframes trayin { from { transform: scale(.8) translateY(20px); opacity: 0; } }
.dtray.shake { animation: trayshake .32s ease; }
@keyframes trayshake { 20% { transform: translate(-5px, 3px); } 40% { transform: translate(5px, -3px); } 60% { transform: translate(-3px, 2px); } 80% { transform: translate(2px, -1px); } }
.dtray .label { position: absolute; top: 12px; left: 0; right: 0; text-align: center; font: 700 11px var(--display); letter-spacing: .3em; text-transform: uppercase; color: #ffd6df; text-shadow: 0 1px 3px #000; z-index: 3; }
.dslot { position: absolute; left: 50%; top: 56%; width: 0; height: 0; }
.dwrap { position: absolute; left: calc(var(--sz) / -2); top: calc(var(--sz) / -2); width: var(--sz); height: var(--sz); transform-style: preserve-3d; }
.dshadow { position: absolute; left: calc(var(--sz) / -2); top: calc(var(--sz) * .38); width: var(--sz); height: calc(var(--sz) * .28); border-radius: 50%; background: radial-gradient(closest-side, rgba(0,0,0,.65), transparent); }
.dcube { position: absolute; inset: 0; transform-style: preserve-3d; }
.dcube .f { position: absolute; inset: 0; border-radius: 19%; display: grid; grid-template: repeat(3, 1fr) / repeat(3, 1fr); padding: 13%; backface-visibility: hidden;
  background: radial-gradient(circle at 30% 24%, #fffdf6 0%, #f3e9d2 45%, #dccaa0 100%);
  box-shadow: inset 0 0 0 2px #c9a65a, inset 0 0 12px rgba(120,80,20,.35), inset 0 -5px 9px rgba(60,30,10,.28), inset 0 4px 6px rgba(255,255,255,.7); }
.dcube .f i { width: 64%; aspect-ratio: 1; border-radius: 50%; place-self: center;
  background: radial-gradient(circle at 35% 30%, #ff9ab2 0%, #e0204c 45%, #7a0a26 100%); box-shadow: 0 1px 0 rgba(255,255,255,.7), inset 0 -1px 2px rgba(0,0,0,.5), 0 0 6px rgba(224,32,76,.35); }
.dcube .f.one i { width: 82%; background: radial-gradient(circle at 35% 30%, #fff3c4 0%, #e8c36a 45%, #8a5a12 100%); box-shadow: 0 1px 0 rgba(255,255,255,.8), inset 0 -2px 3px rgba(0,0,0,.45), 0 0 10px rgba(232,195,106,.6); }
.dwrap.glow .dcube .f { box-shadow: inset 0 0 0 2px #e8c36a, inset 0 0 14px rgba(232,195,106,.6), 0 0 26px rgba(232,195,106,.75); }
.dring { position: absolute; left: 50%; top: 56%; width: 40px; height: 40px; margin: -20px; border-radius: 50%; border: 3px solid #e8c36a; box-shadow: 0 0 18px #e8c36a; animation: dring .6s ease-out both; }
@keyframes dring { from { transform: scale(.4); opacity: 1; } to { transform: scale(5); opacity: 0; } }
.dspark { position: absolute; left: 50%; top: 56%; width: 7px; height: 7px; margin: -3.5px; background: #fff3c4; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); animation: dspark .7s ease-out both; }
@keyframes dspark { from { transform: translate(0, 0) scale(1.4); opacity: 1; } to { transform: translate(var(--dx), var(--dy)) scale(.2); opacity: 0; } }
.dresult { position: absolute; left: 0; right: 0; bottom: 14px; display: grid; justify-items: center; z-index: 3; }
.dresult b { font: 900 46px/1 var(--deco); background: var(--gold-shine); background-size: 250% 100%; -webkit-background-clip: text; background-clip: text; color: transparent; filter: drop-shadow(0 3px 0 #3a0010) drop-shadow(0 0 16px rgba(232,195,106,.7)); animation: dnum .5s cubic-bezier(.2,1.8,.4,1) both, textshine 1.4s linear infinite; }
.dresult small { font: 700 11px var(--display); letter-spacing: .25em; text-transform: uppercase; color: #ffd6df; margin-top: 2px; animation: dfade .4s ease both .15s; }
@keyframes dnum { from { transform: scale(2.6); opacity: 0; } }
.dresult .max { position: absolute; top: -44px; font: 900 22px var(--deco); font-style: italic; color: #fff3c4; text-shadow: 0 0 12px #e8c36a, 0 2px 0 #5a0018; animation: dnum .5s cubic-bezier(.2,1.8,.4,1) both .1s; }
@media (prefers-reduced-motion: reduce) { .dtray, .dresult b, .dring, .dspark { animation: none !important; } }
"""
rep("""/* banners, floats and board effects */""", CSS + """/* banners, floats and board effects */""")

start = s.index("async function showDice(values, who, quick = false) {")
end = s.index("  box.remove();\n}", start) + len("  box.remove();\n}")
NEW = r"""async function showDice(values, who, quick = false) {
  const sz = quick ? 58 : 82;
  const box = document.createElement('div');
  box.className = 'dbox';
  const offs = values.length > 1 ? [-62, 62] : [0];
  box.innerHTML = `<div class="dtray"><div class="label">${esc(who)}</div>${values.map((_, i) => `<div class="dslot" style="--sz:${sz}px;margin-left:${offs[i]}px"><div class="dshadow"></div><div class="dwrap"><div class="dcube">${dieFaces()}</div></div></div>`).join('')}<div class="dresult"></div></div>`;
  layer.appendChild(box);
  const tray = box.querySelector('.dtray');
  const slots = [...box.querySelectorAll('.dslot')];
  const DUR = REDUCED ? 10 : quick ? 820 : 1250;
  Bell.rattle(quick ? 4 : 6);
  slots.forEach((slot, i) => {
    const wrap = slot.querySelector('.dwrap'), cube = slot.querySelector('.dcube'), shadow = slot.querySelector('.dshadow');
    cube.querySelectorAll('.f').forEach((f) => f.style.setProperty('--h', `${sz / 2}px`));
    const [fx, fy] = FACE[values[i]];
    const spins = 2 + ri(0, 1);
    const sx = (Math.random() < 0.5 ? -1 : 1) * 360 * spins, sy = (Math.random() < 0.5 ? -1 : 1) * 360 * (spins + 1);
    const fromX = -230 - i * 40, kick = ri(-20, 20);
    // the throw: in from the side, three bounces, a last settle
    wrap.animate([
      { transform: `translate(${fromX}px, -70px) scale(1.15)` },
      { transform: `translate(${fromX * 0.45}px, 0px) scale(1)`, offset: 0.28 },
      { transform: `translate(${fromX * 0.25}px, -46px) scale(1.06)`, offset: 0.42 },
      { transform: `translate(${fromX * 0.08}px, 0px) scale(1)`, offset: 0.58 },
      { transform: `translate(${kick * 0.3}px, -16px) scale(1.02)`, offset: 0.7 },
      { transform: `translate(${kick * 0.1}px, 0px) scale(1)`, offset: 0.82 },
      { transform: 'translate(0px, -3px) scale(1)', offset: 0.91 },
      { transform: 'translate(0px, 0px) scale(1)' },
    ], { duration: DUR, easing: 'linear', fill: 'forwards' });
    shadow.animate([
      { transform: `translateX(${fromX}px) scale(.5)`, opacity: 0.25 },
      { transform: `translateX(${fromX * 0.45}px) scale(1)`, opacity: 0.8, offset: 0.28 },
      { transform: `translateX(${fromX * 0.25}px) scale(.7)`, opacity: 0.5, offset: 0.42 },
      { transform: `translateX(${fromX * 0.08}px) scale(1)`, opacity: 0.85, offset: 0.58 },
      { transform: 'translateX(0px) scale(1)', opacity: 0.9 },
    ], { duration: DUR, fill: 'forwards' });
    cube.animate([
      { transform: `rotateX(${sx + fx + 40}deg) rotateY(${sy + fy - 30}deg) rotateZ(${ri(-40, 40)}deg)` },
      { transform: `rotateX(${(sx + fx) * 0.35 + fx}deg) rotateY(${(sy + fy) * 0.35 + fy}deg) rotateZ(${ri(-15, 15)}deg)`, offset: 0.58 },
      { transform: `rotateX(${fx + 8}deg) rotateY(${fy - 6}deg) rotateZ(2deg)`, offset: 0.82 },
      { transform: `rotateX(${fx}deg) rotateY(${fy}deg) rotateZ(0deg)` },
    ], { duration: DUR, easing: 'cubic-bezier(.2,.6,.3,1)', fill: 'forwards' });
  });
  // a thunk on every bounce
  if (!REDUCED) [0.28, 0.58, 0.82].forEach((t, k) => setTimeout(() => { Bell.thunk(k); if (k === 0) { tray.classList.remove('shake'); void tray.offsetWidth; tray.classList.add('shake'); } }, DUR * t));
  await sleep(DUR);
  // the landing: a gold ring, sparks, the number
  const best = Math.max(...values);
  if (!REDUCED) {
    slots.forEach((slot) => slot.querySelector('.dwrap').classList.add('glow'));
    const ring = document.createElement('i'); ring.className = 'dring'; tray.appendChild(ring);
    const n = best === 6 ? 22 : 12;
    for (let k = 0; k < n; k++) { const sp = document.createElement('i'); sp.className = 'dspark'; const a = (k / n) * Math.PI * 2; const d = 60 + Math.random() * (best === 6 ? 90 : 50); sp.style.setProperty('--dx', `${Math.cos(a) * d}px`); sp.style.setProperty('--dy', `${Math.sin(a) * d * 0.7}px`); tray.appendChild(sp); }
  }
  const res = box.querySelector('.dresult');
  res.innerHTML = `${best === 6 && values.length === 1 ? '<span class="max">MAX!</span>' : ''}<b>${values.length > 1 ? values.join(' · ') : values[0]}</b><small>${values.length > 1 ? 'pick one' : `move ${values[0]} space${values[0] > 1 ? 's' : ''}`}</small>`;
  Bell.land();
  if (best === 6) Bell.win();
  await sleep(quick ? 380 : 620);
  box.style.transition = 'opacity .18s'; box.style.opacity = '0';
  await sleep(180);
  box.remove();
}
function dieFaces() {
  const face = (n, tf) => `<div class="f${n === 1 ? ' one' : ''}" style="transform:${tf}">${Array.from({ length: 9 }, (_, k) => (PIPS[n].includes(k + 1) ? '<i></i>' : '<span></span>')).join('')}</div>`;
  return `${face(1, 'translateZ(var(--h))')}${face(2, 'rotateY(90deg) translateZ(var(--h))')}${face(3, 'rotateX(90deg) translateZ(var(--h))')}${face(4, 'rotateX(-90deg) translateZ(var(--h))')}${face(5, 'rotateY(-90deg) translateZ(var(--h))')}${face(6, 'rotateY(180deg) translateZ(var(--h))')}`;
}"""
s = s[:start] + NEW + s[end:]
rep("""    land: () => strike(note(19), { dur: 0.9, vol: 0.1 }),""", """    land: () => strike(note(19), { dur: 0.9, vol: 0.1 }),
    thunk: (k) => { strike(note(-17 + k * 3), { dur: 0.18, vol: 0.16 - k * 0.04, crack: true }); strike(note(-5 + k * 3), { dur: 0.1, vol: 0.05 }); },""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
