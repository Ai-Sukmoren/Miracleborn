"""Score and sound for the promo: an original chiptune (pulse, 4-bit triangle, LFSR noise) on the 144 BPM grid,
synthesised foley from events.json, SNES-style echo, true silence where the cue map asks for it.
Writes out/mix.wav (48 kHz stereo). Run with the library's Python: $LIB/.venv/.../python mix.py"""
import json, os
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
DUR = 30.0
N = int(SR * DUR)
BEAT = 60 / 144
BAR = BEAT * 4
E8 = BEAT / 2
rng = np.random.default_rng(7)

mus = np.zeros((N, 2))   # music bus (gets echo)
fx = np.zeros((N, 2))    # foley bus (dry)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def put(bus, sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or len(sig) == 0: return
    j = min(N, i + len(sig)); s = sig[: j - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    bus[i:j, 0] += s * l * 1.41; bus[i:j, 1] += s * r * 1.41
def env(n, a=0.004, d=0.06, s=0.6, r=0.05):
    e = np.ones(n) * s; A = min(n, int(a * SR)); D = min(n - A, int(d * SR)); R = min(n, int(r * SR))
    e[:A] = np.linspace(0, 1, A, endpoint=False); e[A:A + D] = np.linspace(1, s, D, endpoint=False)
    if R: e[-R:] *= np.linspace(1, 0, R)
    return e
def steps(e, k=16): return np.round(e * k) / k  # 4-bit volume
def pulse(freq, dur, duty=0.25, vib=0.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = freq * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.25 - 0.6, 0, 1))
    ph = np.cumsum(f) / SR % 1.0
    return np.where(ph < duty, 1.0, -1.0)
def tri(freq, dur):
    n = int(dur * SR); ph = (np.arange(n) * freq / SR) % 1.0
    v = 4 * np.abs(ph - 0.5) - 1
    return np.round(v * 7.5) / 7.5  # 4-bit triangle
lfsr_cache = {}
def noise(dur, short=False):
    key = (round(dur, 4), short)
    if key not in lfsr_cache:
        n = int(dur * SR); reg = 1; out = np.empty(n); period = 3 if short else 1; step = 0; v = 1.0
        # LFSR clocked at ~ 22 kHz, held between clocks
        clk = max(1, SR // 22000)
        for i in range(n):
            if i % clk == 0:
                bit = (reg ^ (reg >> (6 if short else 1))) & 1; reg = (reg >> 1) | (bit << 14); v = 1.0 if reg & 1 else -1.0
            out[i] = v
        lfsr_cache[key] = out
    return lfsr_cache[key].copy()
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def lp_fast(x, fc):  # one-pole via scipy if available
    try:
        from scipy.signal import lfilter
        a = np.exp(-2 * np.pi * fc / SR); return lfilter([1 - a], [1, -a], x)
    except Exception: return lp(x, fc)
def hp_fast(x, fc): return x - lp_fast(x, fc)

# ------------------------------------------------------------------ instruments
def note_lead(t, m, dur, vol=0.20, duty=0.25, pan=0.15):
    s = pulse(mtof(m), dur, duty, vib=0.006) * steps(env(int(dur * SR), d=0.08, s=0.7, r=0.03)); put(mus, s, t, vol, pan)
def note_harm(t, m, dur, vol=0.07, pan=-0.35):
    s = pulse(mtof(m), dur, 0.5) * steps(env(int(dur * SR), d=0.03, s=0.35, r=0.02)); put(mus, s, t, vol, pan)
def note_bass(t, m, dur, vol=0.25):
    n = int(dur * SR); s = tri(mtof(m), dur) * env(n, d=0.02, s=0.85, r=0.02)
    s = s + 0.25 * pulse(mtof(m) * 2, dur, 0.5) * env(n, d=0.05, s=0.2, r=0.02)  # a 2nd harmonic so it speaks on phones
    put(mus, s, t, vol, 0)
def kick(t, vol=0.55):
    d = 0.14; n = int(d * SR); tt = np.arange(n) / SR; f = 150 * np.exp(-tt * 28) + 45
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 22); put(mus, np.round(s * 8) / 8, t, vol, 0)
def snare(t, vol=0.22):
    d = 0.16; s = noise(d) * np.exp(-np.arange(int(d * SR)) / SR * 24); put(mus, hp_fast(s, 900), t, vol, 0.05)
def hat(t, vol=0.06, open_=False):
    d = 0.12 if open_ else 0.035; s = noise(d, short=False) * np.exp(-np.arange(int(d * SR)) / SR * (25 if open_ else 90)); put(mus, hp_fast(s, 5000), t, vol, -0.2)

# ------------------------------------------------------------------ the score (bars counted from 1; bar k starts at (k-1)*BAR)
def bt(bar, eighth=0.0): return (bar - 1) * BAR + eighth * E8
D3, A2 = 50, 45
CHORD = {'D': [62, 66, 69], 'Bm': [59, 62, 66], 'G': [55, 59, 62], 'A': [57, 61, 64], 'Dm': [62, 65, 69], 'Bb': [58, 62, 65], 'C': [60, 64, 67], 'A7': [57, 61, 67]}
ROOT = {'D': 50, 'Bm': 47, 'G': 43 + 12, 'A': 45 + 12, 'Dm': 50, 'Bb': 46 + 12, 'C': 48, 'A7': 45 + 12}
# the quest motif (original), in eighths: (offset, midi, length)
MOTIF = {
    'D':  [(0, 74, 2), (2, 69, 1), (3, 74, 1), (4, 78, 2), (6, 76, 1), (7, 74, 1)],
    'Bm': [(0, 73, 2), (2, 71, 1), (3, 73, 1), (4, 74, 2), (6, 66, 2)],
    'G':  [(0, 67, 1), (1, 71, 1), (2, 74, 2), (4, 79, 2), (6, 78, 1), (7, 76, 1)],
    'A':  [(0, 76, 2), (2, 73, 2), (4, 69, 4)],          # ends on the dominant
}
def band(bar, chord, lead=None, drums=True, harm=True, bass16=False, lead_duty=0.25, lead_vol=0.2):
    if lead:
        for o, m, l in lead: note_lead(bt(bar, o), m, l * E8 * 0.95, lead_vol, lead_duty)
    if harm:
        tones = CHORD[chord]
        for k in range(16): note_harm(bt(bar, k / 2), tones[k % 3] + (12 if k % 6 >= 3 else 0), E8 / 2 * 0.9)
    r = ROOT[chord]
    if bass16:
        for k in range(16): note_bass(bt(bar, k / 2), r - 12 + (12 if k % 4 == 2 else 0), E8 / 2 * 0.85, 0.26)
    else:
        for k in range(8): note_bass(bt(bar, k), r - 12 + (7 if k % 4 == 3 else 0), E8 * 0.85)
    if drums:
        for b in range(4):
            if b in (0, 2): kick(bt(bar, b * 2))
            if b in (1, 3): snare(bt(bar, b * 2))
        for k in range(8): hat(bt(bar, k))

# bars 1–2: nothing but a low triangle drone fading in under bar 2 (4-colour era: mono)
d = tri(mtof(38 + 12), 1.6) * np.linspace(0, 1, int(1.6 * SR)) ** 2; put(mus, d * np.linspace(1, 0.6, len(d)), 1.72, 0.10, 0)
# bars 3–6: the band enters on the flood
for k, ch in enumerate(['D', 'Bm', 'G', 'A']):
    bar = 3 + k
    if ch == 'A':
        band(bar, ch, MOTIF['A'], drums=True)
    else:
        band(bar, ch, MOTIF[ch])
# bar 7 beats 1–2: the swirl riser (rising square + noise), then the battle pickup on beats 3–4
r = pulse(1, 0.833, 0.5)  # placeholder shape
n = int(0.833 * SR); tt = np.arange(n) / SR; f = 220 * 2 ** (tt / 0.833 * 3)
riser = np.where((np.cumsum(f) / SR % 1) < 0.5, 1.0, -1.0) * (tt / 0.833) ** 1.5
put(mus, riser, bt(7), 0.12, 0); put(mus, hp_fast(noise(0.833), 2000) * (tt / 0.833) ** 2, bt(7), 0.10, 0)
for k, m in enumerate([62, 64, 65, 67, 69, 69]): note_lead(bt(7, 4 + k * 2 / 3), m, E8 * 0.6, 0.18, 0.125)
# bars 8–9: battle (D minor, 16th bass)
band(8, 'Dm', [(0, 74, 1), (1, 74, 1), (2, 77, 1), (3, 74, 1), (4, 72, 1), (5, 69, 1), (6, 70, 2)], bass16=True, lead_duty=0.125)
band(9, 'A7', [(0, 72, 1), (1, 76, 1), (2, 79, 2), (4, 81, 4)], bass16=True, lead_duty=0.125)
# bars 10–11: LEVEL UP fanfare (original)
for k, m in enumerate([74, 78, 81, 86]): note_lead(bt(10, k / 2), m, E8 / 2 * 0.9, 0.2, 0.5)
note_lead(bt(10, 2), 86, E8 * 2, 0.2, 0.25); note_lead(bt(10, 4), 83, E8, 0.2); note_lead(bt(10, 5), 81, E8, 0.2); note_lead(bt(10, 6), 83, E8 * 2, 0.2)
band(10, 'G', None, drums=True)
note_lead(bt(11, 0), 79, E8 * 2, 0.2); note_lead(bt(11, 2), 81, E8 * 2, 0.2)
for k in range(4): note_harm(bt(11, k), [62, 66, 69, 74][k], E8 * 0.9, 0.08)
note_lead(bt(11, 4), 86, BAR / 2 - 0.02, 0.22, 0.5)
for m in (62, 66, 69): note_harm(bt(11, 4), m, BAR / 2 - 0.02, 0.07)
note_bass(bt(11, 0), 43, E8 * 3.8); note_bass(bt(11, 4), 50, BAR / 2 - 0.02)
kick(bt(11, 0)); snare(bt(11, 2)); kick(bt(11, 4)); hat(bt(11, 4), 0.08, True)
# bar 12: true silence until the bell (18.333–19.167); then bars 12.5–14: pad and the motif slowed down
for t0, m, l in [(bt(13), 74, 4), (bt(13, 4), 69, 4), (bt(14), 71, 4), (bt(14, 4), 66, 4)]:
    note_lead(t0, m, l * E8 * 0.95, 0.13, 0.125)
pad = sum(tri(mtof(m), BAR * 2) for m in (62, 69)) * 0.5 * env(int(BAR * 2 * SR), a=0.4, d=0.1, s=1.0, r=0.3)
put(mus, pad, bt(13), 0.12, 0)
for k in range(16):  # snare roll building into the title
    tr = bt(14, 4) + k * (BAR / 2) / 16; snare(tr, 0.04 + 0.16 * k / 16)
# bars 15–18: the title, the motif resolved on D at the downbeat
for k, ch in enumerate(['D', 'G', 'A']):
    band(15 + k, ch, MOTIF[['D', 'G', 'A'][k]] if k < 2 else [(0, 76, 2), (2, 78, 2), (4, 79, 2), (6, 81, 2)])
note_lead(bt(18), 86, BAR * 1.0 - 0.05, 0.2, 0.25)
for m in (62, 66, 69, 74): note_harm(bt(18), m, BAR - 0.05, 0.06)
note_bass(bt(18), 50, BAR - 0.05, 0.32); kick(bt(18), 0.6); hat(bt(18), 0.08, True)

# ------------------------------------------------------------------ foley from the picture's events
import sys
SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else HERE   # which cut's events to score: the pixel film (default) or edit/
ev = json.load(open(os.path.join(SRC, 'events.json')))['ev']
def blip(t, pitch):
    f = [0, 880, 660, 1046][pitch]; s = pulse(f, 0.03, 0.5) * np.linspace(1, 0, int(0.03 * SR)); put(fx, s, t, 0.05, 0)
def clack(t, v):
    d = 0.09; n = int(d * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1700 * tt) * 0.5 + np.sin(2 * np.pi * 2900 * tt) * 0.3 + noise(d) * 0.4) * np.exp(-tt * 55)
    put(fx, np.round(s * 16) / 16, t, 0.5 * v, 0)
for e in ev:
    t, k = e['t'], e['type']
    if k == 'blip': blip(t, e.get('pitch', 2))
    elif k == 'clack': clack(t, e['v'])
    elif k == 'rattle':
        for i in range(5): clack(t + 0.035 * (i + 1), 0.12 / (i + 1))
    elif k == 'bitdrop':
        n = e['n']; d = 0.22; tt = np.arange(int(d * SR)) / SR; f = (300 + n * 250) * 2 ** (tt / d * 1.5)
        s = np.where((np.cumsum(f) / SR % 1) < 0.25, 1.0, -1.0) * np.linspace(1, 0, len(tt)); put(fx, s, t, 0.09, 0)
    elif k == 'hop':
        d = 0.12; tt = np.arange(int(d * SR)) / SR; f = 300 + 900 * tt / d
        s = np.where((np.cumsum(f) / SR % 1) < 0.5, 1.0, -1.0) * np.linspace(1, 0, len(tt)); put(fx, s, t, 0.07, 0)
    elif k == 'land':
        s = lp_fast(noise(0.05), 1200) * np.linspace(1, 0, int(0.05 * SR)); put(fx, s, t, 0.25, 0)
    elif k == 'alert':
        for i, f in enumerate([988, 1318]): put(fx, pulse(f, 0.08, 0.25) * np.linspace(1, 0.3, int(0.08 * SR)), t + i * 0.07, 0.12, 0)
    elif k == 'thud':
        d = 0.2; tt = np.arange(int(d * SR)) / SR; put(fx, np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 18), t, 0.4, 0)
    elif k == 'cursor': put(fx, pulse(1318, 0.04, 0.5) * np.linspace(1, 0, int(0.04 * SR)), t, 0.08, 0.2)
    elif k == 'select':
        for i, f in enumerate([1046, 1568]): put(fx, pulse(f, 0.05, 0.5) * np.linspace(1, 0.2, int(0.05 * SR)), t + i * 0.05, 0.09, 0.2)
    elif k == 'stop': put(fx, pulse(2093, 0.09, 0.125) * np.linspace(1, 0, int(0.09 * SR)), t, 0.1, 0)
    elif k == 'swish':
        d = 0.18; tt = np.arange(int(d * SR)) / SR; s = hp_fast(noise(d), 2500) * np.sin(np.pi * tt / d); put(fx, s, t, 0.25, -0.3)
    elif k == 'hit':
        d = 0.35; tt = np.arange(int(d * SR)) / SR
        s = lp_fast(noise(d), 3000) * np.exp(-tt * 14) + np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * 6) + 40) / SR) * np.exp(-tt * 10)
        put(fx, np.round(s * 8) / 8, t, 0.55, -0.2)
    elif k == 'ko': put(fx, pulse(220, 0.03, 0.5) * np.linspace(1, 0, int(0.03 * SR)), t, 0.05, -0.3)
    elif k == 'vanish':
        d = 0.4; tt = np.arange(int(d * SR)) / SR; f = 1200 * 2 ** (-tt / d * 2)
        put(fx, np.where((np.cumsum(f) / SR % 1) < 0.5, 1.0, -1.0) * np.linspace(0.8, 0, len(tt)), t, 0.06, -0.3)
    elif k == 'stat': put(fx, pulse(1568, 0.05, 0.25) * np.linspace(1, 0, int(0.05 * SR)), t, 0.08, 0)
    elif k == 'bell':  # the toll: inharmonic partials, long ring (the film's one organic-feeling sound)
        d = 3.2; tt = np.arange(int(d * SR)) / SR; f0 = mtof(50)
        s = sum(a * np.sin(2 * np.pi * f0 * p * tt) * np.exp(-tt * dk) for p, a, dk in [(0.5, 0.5, 0.9), (1, 1, 1.2), (1.19, 0.6, 1.6), (1.5, 0.5, 2.0), (2.0, 0.45, 2.4), (2.74, 0.3, 3.2), (3.76, 0.2, 4.5)])
        s *= np.minimum(1, tt / 0.004); put(fx, s, t, 0.32, 0.1)
    elif k == 'step': put(fx, lp_fast(noise(0.04), 900) * np.linspace(1, 0, int(0.04 * SR)), t, 0.08 * e.get('v', 1), -0.1)
    elif k == 'swirl': pass  # in the score
    elif k == 'resolve':
        d = 0.6; tt = np.arange(int(d * SR)) / SR; put(fx, hp_fast(noise(d), 1500) * np.sin(np.pi * tt / d) ** 2, t - 0.3, 0.12, 0)
    elif k == 'start':
        for i, f in enumerate([1046, 1318, 1568, 2093]): put(fx, pulse(f, 0.06, 0.5) * np.linspace(1, 0.3, int(0.06 * SR)), t + i * 0.05, 0.08, 0)
# ambience: faint wind under the overworld and the road
for t0, t1, g in ([(3.333, 10.0, 0.035), (19.167, 23.333, 0.05)] if SRC == HERE else [(19.167, 23.333, 0.04)]):
    n = int((t1 - t0) * SR); w = lp_fast(rng.standard_normal(n), 500) * np.sin(np.pi * np.arange(n) / n) ** 0.5
    put(fx, w / (np.abs(w).max() + 1e-9), t0, g, 0)

# ------------------------------------------------------------------ SNES-style echo on the music, from the flood on
dry = mus.copy()
fb_ = np.zeros_like(mus)
for tap, g in [(0.18, 0.28), (0.27, 0.2), (0.37, 0.14)]:
    k = int(tap * SR); fb_[k:] += dry[:-k] * g
wet = np.stack([lp_fast(fb_[:, 0], 3000), lp_fast(fb_[:, 1], 3000)], 1)
wet[: int(3.333 * SR)] = 0      # the 4-colour opening is dry and mono
mus = dry + wet
# true silence 18.333–19.167, echo tails included
a, b = int(18.333 * SR), int(19.167 * SR)
mus[a:b] = 0; fx[a:b] = 0
fade = int(0.01 * SR); mus[a - fade:a] *= np.linspace(1, 0, fade)[:, None]

out = mus * 0.9 + fx
out[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
out /= max(1e-9, np.abs(out).max()) / 0.9
os.makedirs(os.path.join(SRC, 'out'), exist_ok=True)
sf.write(os.path.join(SRC, 'out', 'mix.wav'), out.astype(np.float32), SR, subtype='PCM_16')
# low-end check: 20–120 Hz relative to the rest
spec = np.abs(np.fft.rfft(out[:, 0])) ** 2; fr = np.fft.rfftfreq(len(out), 1 / SR)
lo = spec[(fr > 20) & (fr < 120)].sum(); hi = spec[(fr >= 120) & (fr < 12000)].sum()
print('mix.wav written; low band vs rest: %.1f dB' % (10 * np.log10(lo / hi)))
