# Real recorded sound effects (Kenney, CC0, fetched with ASSETMCP from OpenGameArt) layered onto the game's synthesized sound.
# Builds a <script id="mb-sfx"> with the .ogg files embedded and inserts it before the POLISH10X block of index.html.
# Re-run after changing the choices below:  python tools/patches/apply_kenney_sfx.py
import base64, os, re
A = 'C:/Users/User/mcp-servers/ASSETMCP/assets'
R, I, J = A + '/rpgsounds_kenney/OGG/', A + '/kenney_interfacesounds/Audio/', A + '/jinglesounds_kenney/OGG/jingles_NES/'
SOUNDS = {
    'coin': [R + 'handleCoins.ogg', R + 'handleCoins2.ogg'],
    'step': [R + f'footstep0{k}.ogg' for k in range(5)],
    'hit': [R + 'chop.ogg', R + 'knifeSlice.ogg', R + 'knifeSlice2.ogg'],
    'draw': [R + 'drawKnife1.ogg'],
    'chest': [R + 'creak1.ogg'],
    'latch': [R + 'metalLatch.ogg'],
    'click': [I + 'select_001.ogg', I + 'select_002.ogg', I + 'select_003.ogg'],
    'confirm': [I + 'confirmation_001.ogg'],
    'levelup': [J + 'jingles_NES13.ogg'],   # 1.0 s
    'victory': [J + 'jingles_NES00.ogg'],   # 1.8 s, rises at the end
}
data = {k: ['data:audio/ogg;base64,' + base64.b64encode(open(f, 'rb').read()).decode() for f in v] for k, v in SOUNDS.items()}
size = sum(len(x) for v in data.values() for x in v)
js = '<script id="mb-sfx">\n// Recorded sound effects: Kenney (kenney.nl), CC0 1.0. RPG Audio, Interface Sounds, Music Jingles (via OpenGameArt).\n'
js += 'const SFX_DATA = ' + repr(data).replace("'", '"') + ';\n'
js += r'''
const SFX = (() => {
  let ac = null; const buf = {}, loading = {};
  const VOL = { coin: 0.5, step: 0.22, hit: 0.55, draw: 0.5, chest: 0.6, latch: 0.5, click: 0.35, confirm: 0.4, levelup: 0.5, victory: 0.55 };
  const ctx = () => { if (!Bell.on) return null; if (!ac) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; ac = new C(); } if (ac.state === 'suspended') ac.resume(); return ac; };
  async function load(name, i) {
    const key = name + i; if (buf[key]) return buf[key]; if (loading[key]) return loading[key];
    return (loading[key] = (async () => { const a = ctx(); if (!a) return null; const b64 = SFX_DATA[name][i].split(',')[1]; const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)); try { buf[key] = await a.decodeAudioData(bin.buffer); } catch { buf[key] = null; } return buf[key]; })());
  }
  function play(name, gain = 1, delay = 0) {
    const a = ctx(); const list = SFX_DATA[name]; if (!a || !list) return false;
    const i = Math.floor(Math.random() * list.length);
    load(name, i).then((b) => { if (!b) return; const s = a.createBufferSource(), g = a.createGain(); s.buffer = b; s.playbackRate.value = 0.94 + Math.random() * 0.12; g.gain.value = (VOL[name] || 0.5) * gain; s.connect(g).connect(a.destination); s.start(a.currentTime + delay); });
    return true;
  }
  // warm the short ones after the first tap, so the first coin or step isn't late
  const warm = () => { ['coin', 'step', 'click', 'hit'].forEach((n) => SFX_DATA[n].forEach((_, i) => load(n, i))); };
  addEventListener('pointerdown', warm, { once: true });
  return { play };
})();
// hook the recorded sounds into the game (the synthesized bell stays for everything else)
(() => {
  const coin0 = Bell.coin, step0 = Bell.step, hit0 = Bell.hitFor;
  Bell.coin = (...a) => (SFX.play('coin') ? undefined : coin0(...a));
  Bell.step = (...a) => (SFX.play('step') ? undefined : step0(...a));
  Bell.hitFor = (...a) => { hit0(...a); SFX.play('hit', 0.9); };
  const lv0 = levelUp; levelUp = function (...a) { SFX.play('levelup'); return lv0.apply(this, a); };
  const vic0 = victorySplash; victorySplash = function (...a) { SFX.play('victory'); return vic0.apply(this, a); };
  const cut0 = cutIn; cutIn = function (...a) { SFX.play('draw'); return cut0.apply(this, a); };
  const ch0 = chaosChest; chaosChest = function (...a) { SFX.play('chest'); return ch0.apply(this, a); };
  const va0 = openVault; openVault = function (...a) { SFX.play('chest'); SFX.play('latch', 1, 0.5); return va0.apply(this, a); };
  // a soft click on menu and dialog buttons; the main button of a dialog gets a confirmation sound
  document.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b || b.disabled) return;
    if (b.id === 'rollBtn' || b.closest('.battleveil .acts')) return; // the die and battle moves have their own sounds
    SFX.play(b.classList.contains('primary') || b.classList.contains('cta') ? 'confirm' : 'click');
  }, true);
})();
</script>
'''
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
s = re.sub(r'<script id="mb-sfx">.*?</script>\n', '', s, flags=re.S)
at = s.index('<!--POLISH10X-->')
s = s[:at] + js + s[at:]
open(f, 'w', encoding='utf8', newline='').write(s)
print(f'sound effects embedded: {sum(len(v) for v in SOUNDS.values())} files, {size / 1024:.0f} KB')
