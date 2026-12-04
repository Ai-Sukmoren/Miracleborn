import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


MUSIC = r"""
// ---------------------------------------------------------------- the soundtrack: original music made in the browser
// Map: a slow gothic waltz in D minor (music box, strings, soft bass). Battle: a driving theme (synth lead, bass, drums).
const Music = (() => {
  let ac = null, out = null, on = true, mode = null, timer = null, nextTime = 0, step = 0;
  try { on = localStorage.getItem('mb-music') !== 'off'; } catch {}
  const F = (m) => 440 * Math.pow(2, (m - 69) / 12);
  const CH = { Dm: [62, 65, 69], Bb: [58, 62, 65], Gm: [55, 58, 62], A: [57, 61, 64], C: [60, 64, 67], F: [53, 57, 60] };
  const SONGS = {
    map: {
      bpm: 76, eighths: 6, vol: 0.3,
      chords: ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'C', 'A', 'Dm', 'F', 'Gm', 'A', 'Bb', 'Gm', 'A', 'Dm'],
      mel: [
        [[0, 74, 2], [2, 77, 2], [4, 76, 2]], [[0, 74, 3], [3, 72, 1], [4, 70, 2]], [[0, 70, 2], [2, 72, 2], [4, 74, 2]], [[0, 73, 4], [4, 69, 2]],
        [[0, 74, 2], [2, 77, 2], [4, 81, 2]], [[0, 79, 2], [2, 77, 2], [4, 74, 2]], [[0, 76, 2], [2, 74, 2], [4, 72, 2]], [[0, 73, 6]],
        [[0, 77, 2], [2, 76, 1], [3, 74, 1], [4, 77, 2]], [[0, 81, 3], [3, 79, 1], [4, 77, 2]], [[0, 79, 2], [2, 77, 2], [4, 74, 2]], [[0, 76, 4], [4, 73, 2]],
        [[0, 74, 2], [2, 77, 2], [4, 82, 2]], [[0, 81, 2], [2, 79, 2], [4, 77, 2]], [[0, 76, 3], [3, 77, 1], [4, 73, 2]], [[0, 74, 6]],
      ],
    },
    battle: {
      bpm: 150, eighths: 8, vol: 0.32,
      chords: ['Dm', 'C', 'Bb', 'A', 'Dm', 'C', 'Bb', 'A'],
      mel: [
        [[0, 74, 1], [1, 77, 1], [2, 81, 2], [4, 79, 1], [5, 77, 1], [6, 76, 2]], [[0, 76, 1], [1, 79, 1], [2, 84, 2], [4, 81, 2], [6, 79, 2]],
        [[0, 77, 2], [2, 74, 2], [4, 77, 1], [5, 79, 1], [6, 81, 2]], [[0, 82, 2], [2, 81, 2], [4, 79, 2], [6, 73, 2]],
        [[0, 74, 1], [1, 77, 1], [2, 81, 2], [4, 86, 2], [6, 84, 2]], [[0, 84, 1], [1, 82, 1], [2, 81, 2], [4, 79, 2], [6, 76, 2]],
        [[0, 77, 2], [2, 79, 2], [4, 81, 2], [6, 82, 2]], [[0, 81, 4], [4, 73, 4]],
      ],
    },
  };
  function ctx() {
    if (!ac) {
      const A = window.AudioContext || window.webkitAudioContext;
      if (!A) return null;
      ac = new A();
      out = ac.createGain(); out.gain.value = 0;
      // a hall: a soft feedback echo under everything
      const dl = ac.createDelay(1); dl.delayTime.value = 0.31;
      const fb = ac.createGain(); fb.gain.value = 0.34;
      const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2400;
      const wet = ac.createGain(); wet.gain.value = 0.32;
      out.connect(ac.destination); out.connect(dl); dl.connect(lp).connect(fb).connect(dl); lp.connect(wet).connect(ac.destination);
    }
    if (ac.state === 'suspended') ac.resume();
    return ac;
  }
  const env = (g, t, a, peak, d) => { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(0.0001, t + a + d); };
  function osc(type, f, t, dur, peak, a = 0.01, dest = out, detune = 0) {
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = type; o.frequency.value = f; o.detune.value = detune;
    env(g, t, a, peak, dur); o.connect(g).connect(dest); o.start(t); o.stop(t + a + dur + 0.05);
  }
  function musicBox(t, m, dur, v) { osc('sine', F(m), t, dur * 1.6, v); osc('sine', F(m) * 2.76, t, dur * 0.5, v * 0.18); osc('triangle', F(m) * 4, t, 0.2, v * 0.06); }
  function pad(t, notes, dur, v, bright = 900) {
    const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = bright; lp.connect(out);
    for (const m of notes) for (const d of [-7, 7]) {
      const o = ac.createOscillator(), g = ac.createGain();
      o.type = 'sawtooth'; o.frequency.value = F(m); o.detune.value = d;
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + Math.min(0.5, dur * 0.3)); g.gain.setValueAtTime(v, t + dur * 0.8); g.gain.linearRampToValueAtTime(0.0001, t + dur * 1.05);
      o.connect(g).connect(lp); o.start(t); o.stop(t + dur * 1.1);
    }
  }
  function lead(t, m, dur, v) {
    const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2600; lp.Q.value = 3; lp.connect(out);
    for (const d of [-5, 5]) {
      const o = ac.createOscillator(), g = ac.createGain();
      o.type = 'sawtooth'; o.frequency.value = F(m); o.detune.value = d;
      const vib = ac.createOscillator(), vg = ac.createGain(); vib.frequency.value = 5.5; vg.gain.value = 6; vib.connect(vg).connect(o.detune); vib.start(t); vib.stop(t + dur + 0.1);
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + 0.015); g.gain.setValueAtTime(v * 0.8, t + dur * 0.85); g.gain.linearRampToValueAtTime(0.0001, t + dur);
      o.connect(g).connect(lp); o.start(t); o.stop(t + dur + 0.05);
    }
  }
  function noise(t, dur, v, freq, type = 'highpass') {
    const len = Math.ceil(ac.sampleRate * dur), buf = ac.createBuffer(1, len, ac.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    const src = ac.createBufferSource(); src.buffer = buf;
    const f = ac.createBiquadFilter(); f.type = type; f.frequency.value = freq;
    const g = ac.createGain(); env(g, t, 0.003, v, dur);
    src.connect(f).connect(g).connect(out); src.start(t);
  }
  const kick = (t, v) => { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.18); env(g, t, 0.004, v, 0.22); o.connect(g).connect(out); o.start(t); o.stop(t + 0.3); };
  function schedule(st, t) {
    const song = SONGS[mode];
    const e = (60 / song.bpm) / 2;
    const bar = Math.floor(st / song.eighths) % song.chords.length;
    const k = st % song.eighths;
    const ch = CH[song.chords[bar]];
    if (mode === 'map') {
      if (k === 0) { pad(t, ch.map((m) => m - 12), e * 6, 0.022); osc('triangle', F(ch[0] - 24), t, e * 5, 0.12, 0.02); }
      if (k === 2 || k === 4) osc('triangle', F(ch[1] - 24), t, e * 1.5, 0.05, 0.02);
      musicBox(t, ch[[0, 1, 2, 1, 2, 1][k]] + 12, e * 0.9, 0.035);
      for (const [at, m, len] of song.mel[bar]) if (at === k) musicBox(t, m, e * len, 0.09);
      if (k === 0 && bar % 4 === 0) noise(t, 1.2, 0.012, 7000);
    } else {
      if (k === 0) pad(t, ch, e * 8, 0.016, 1500);
      osc('triangle', F(ch[0] - (k % 2 ? 12 : 24)), t, e * 0.8, 0.13, 0.005);
      if (k === 0 || k === 4 || k === 5) kick(t, 0.5);
      if (k === 2 || k === 6) noise(t, 0.16, 0.12, 1800, 'bandpass');
      noise(t, 0.04, k % 2 ? 0.02 : 0.035, 8000);
      for (const [at, m, len] of song.mel[bar]) if (at === k) lead(t, m, e * len * 0.95, 0.045);
      if (k % 2 === 0) osc('square', F(ch[(k / 2) % 3] + 12), t, e * 0.5, 0.012, 0.003);
    }
  }
  function tick() {
    if (!ac || !mode) return;
    const e = (60 / SONGS[mode].bpm) / 2;
    while (nextTime < ac.currentTime + 0.25) { schedule(step, nextTime); nextTime += e; step++; }
  }
  return {
    get on() { return on; },
    toggle() { on = !on; try { localStorage.setItem('mb-music', on ? 'on' : 'off'); } catch {} if (on) this.play(mode || 'map', true); else if (ac) out.gain.setTargetAtTime(0, ac.currentTime, 0.2); return on; },
    play(next, force = false) {
      if (!on) { mode = next; return; }
      if (!ctx()) return;
      if (mode === next && timer && !force) return;
      mode = next;
      const t = ac.currentTime;
      out.gain.cancelScheduledValues(t);
      out.gain.setTargetAtTime(0.0001, t, 0.08);
      step = 0; nextTime = t + 0.3;
      out.gain.setTargetAtTime(SONGS[next].vol, t + 0.3, 0.25);
      if (!timer) timer = setInterval(tick, 60);
    },
  };
})();
"""
rep("""// ---------------------------------------------------------------- rendering: board""", MUSIC + """
// ---------------------------------------------------------------- rendering: board""")
# start the map theme from the title screen tap
rep("""      sp.addEventListener('click', () => { Bell.unlock(); Bell.win(); sp.remove(); res(); }, { once: true });""",
    """      sp.addEventListener('click', () => { Bell.unlock(); Bell.win(); Music.play('map'); sp.remove(); res(); }, { once: true });""")
# battle theme in fights, back to the map theme afterwards
rep("""  await cutIn(foe.name, foe.kind === 'monster'""", """  Music.play('battle');
  await cutIn(foe.name, foe.kind === 'monster'""")
rep("""v.querySelector('[data-a="close"]').addEventListener('click', () => { v.remove(); res(result); }); };""", """v.querySelector('[data-a="close"]').addEventListener('click', () => { v.remove(); Music.play('map'); res(result); }); };""")
# header switch
rep("""  <button class="iconbtn" id="soundBtn" type="button">Sound on</button>""", """  <button class="iconbtn" id="musicBtn" type="button">Music on</button>
  <button class="iconbtn" id="soundBtn" type="button">Sound on</button>""")
rep("""document.getElementById('soundBtn').textContent = Bell.on ? 'Sound on' : 'Sound off';""", """document.getElementById('soundBtn').textContent = Bell.on ? 'Sound on' : 'Sound off';
document.getElementById('musicBtn').textContent = Music.on ? 'Music on' : 'Music off';
document.getElementById('musicBtn').addEventListener('click', (e) => { e.target.textContent = Music.toggle() ? 'Music on' : 'Music off'; });""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
