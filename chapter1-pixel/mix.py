"""Chapter 1: original chiptune score + synthesised sound effects. 108 BPM, so each 6.667 s shot is exactly 3 bars.
Writes out/mix.wav. Run with the film library's Python."""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000; DUR = 60.0; N = int(SR * DUR)
BEAT = 60 / 108; BAR = BEAT * 4; E8 = BEAT / 2; SHOT = BAR * 3
rng = np.random.default_rng(3)
mus = np.zeros((N, 2)); fx = np.zeros((N, 2))
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(bus, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0: return
    j = min(N, i + len(sig)); s = sig[: j - i] * g
    bus[i:j, 0] += s * np.cos((pan + 1) * np.pi / 4) * 1.41; bus[i:j, 1] += s * np.sin((pan + 1) * np.pi / 4) * 1.41
def env(n, a=0.005, d=0.08, s=0.6, r=0.05):
    e = np.full(n, float(s)); A = min(n, int(a * SR)); D = min(n - A, int(d * SR)); R = min(n, int(r * SR))
    e[:A] = np.linspace(0, 1, A); e[A:A + D] = np.linspace(1, s, D)
    if R: e[-R:] *= np.linspace(1, 0, R)
    return e
def pulse(f, dur, duty=0.25):
    n = int(dur * SR); ph = np.cumsum(np.full(n, f)) / SR % 1
    return np.where(ph < duty, 1.0, -1.0)
def tri(f, dur):
    n = int(dur * SR); ph = np.arange(n) * f / SR % 1; return np.round((4 * np.abs(ph - .5) - 1) * 7.5) / 7.5
def noise(dur): return rng.uniform(-1, 1, int(dur * SR))
lp = lambda x, fc: lfilter([1 - np.exp(-2 * np.pi * fc / SR)], [1, -np.exp(-2 * np.pi * fc / SR)], x)
hp = lambda x, fc: x - lp(x, fc)
def lead(t, m, d, v=.16, duty=.25, pan=.15): put(mus, pulse(mtof(m), d, duty) * np.round(env(int(d * SR), d=.1, s=.7, r=.04) * 16) / 16, t, v, pan)
def harm(t, m, d, v=.06, pan=-.3): put(mus, pulse(mtof(m), d, .5) * env(int(d * SR), d=.03, s=.35, r=.02), t, v, pan)
def bass(t, m, d, v=.17):
    n = int(d * SR); s = tri(mtof(m), d) * env(n, d=.02, s=.85, r=.02) + .4 * pulse(mtof(m) * 2, d, .5) * env(n, d=.05, s=.2, r=.02); put(mus, s, t, v)
def kick(t, v=.36):
    n = int(.14 * SR); tt = np.arange(n) / SR; put(mus, np.sin(2 * np.pi * np.cumsum(150 * np.exp(-tt * 28) + 45) / SR) * np.exp(-tt * 22), t, v)
def snare(t, v=.2): d = .16; put(mus, hp(noise(d), 900) * np.exp(-np.arange(int(d * SR)) / SR * 24), t, v, .05)
def hat(t, v=.05): d = .035; put(mus, hp(noise(d), 5000) * np.exp(-np.arange(int(d * SR)) / SR * 90), t, v, -.2)
def pad(t, notes, d, v=.05):
    n = int(d * SR); s = sum(tri(mtof(m), d) for m in notes) / len(notes) * env(n, a=.4, d=.1, s=1, r=.5); put(mus, s, t, v)
CH = {'C': [60, 64, 67], 'Am': [57, 60, 64], 'F': [53, 57, 60], 'G': [55, 59, 62], 'Em': [52, 55, 59], 'Dm': [50, 53, 57], 'D': [50, 54, 57], 'Bm': [47, 50, 54], 'A': [57, 61, 64], 'E': [52, 56, 59]}
def bt(shot, bar, e8=0.0): return shot * SHOT + bar * BAR + e8 * E8
def arp(t0, chord, v=.06, up=12, rate=1):
    for k in range(int(8 * rate)): harm(t0 + k * E8 / rate, CH[chord][k % 3] + up, E8 / rate * .9, v)
def groove(t0, root, drums=True, b16=False):
    for k in range(16 if b16 else 8): bass(t0 + k * E8 / (2 if b16 else 1), root - 12 + (7 if k % 4 == 3 else 0), E8 / (2 if b16 else 1) * .85)
    if drums:
        for b in range(4): (kick if b % 2 == 0 else snare)(t0 + b * BEAT)
        for k in range(8): hat(t0 + k * E8)

# the theme (original): a hopeful 3-bar phrase
THEME = [[(0, 72, 2), (2, 74, 1), (3, 76, 1), (4, 79, 3), (7, 76, 1)], [(0, 74, 2), (2, 72, 2), (4, 69, 2), (6, 72, 2)], [(0, 74, 3), (3, 76, 1), (4, 74, 4)]]
def theme(shot, transpose=0, v=.16, duty=.25):
    for b, bar in enumerate(THEME):
        for o, m, l in bar: lead(bt(shot, b, o), m + transpose, l * E8 * .95, v, duty)

# 1 school morning: gentle arpeggios, no drums
for b, ch in enumerate(['C', 'F', 'G']): arp(bt(0, b), ch, .05); bass(bt(0, b), CH[ch][0] - 12, BAR * .95, .16)
for b, bar in enumerate(THEME):
    for o, m, l in bar: lead(bt(0, b, o), m, l * E8 * .95, .1, .125)
# 2 night ride: the band comes in, A minor
for b, ch in enumerate(['Am', 'F', 'G']): groove(bt(1, b), CH[ch][0]); arp(bt(1, b), ch, .045, 12, 2)
for b, notes in enumerate([[(0, 76), (2, 79), (3, 81), (6, 79)], [(0, 77), (2, 76), (4, 72)], [(0, 74), (2, 76), (4, 79), (6, 74)]]):
    for o, m in notes: lead(bt(1, b, o), m, E8 * 1.6, .13, .25)
# 3 the betting room: tense, low drone, a ticking clock, no melody
pad(bt(2, 0), [45, 52], SHOT, .08)
for k in range(int(SHOT / BEAT)): put(mus, pulse(1760, .02, .5) * np.linspace(1, 0, int(.02 * SR)), bt(2, 0) + k * BEAT, .05, .3)
for b in range(3): bass(bt(2, b), 33, BAR * .9, .22); harm(bt(2, b, 4), 60 + b, E8 * 3, .04)
# 4 the money: arpeggios speed up and climb
for b, ch in enumerate(['C', 'D', 'E']):
    arp(bt(3, b), ch, .055, 12, 2 + b); groove(bt(3, b), CH[ch][0], drums=b > 0, b16=b == 2)
lead(bt(3, 2, 4), 84, BAR / 2, .14, .5)
# 5 the trawler: silence, then big slow chords (the scale reveal)
for b, ch in enumerate(['F', 'G', 'C']): pad(bt(4, b) + .8, [m - 12 for m in CH[ch]] + CH[ch], BAR, .09); bass(bt(4, b) + .8, CH[ch][0] - 24, BAR * .95, .26)
for b, m in enumerate([77, 79, 84]): lead(bt(4, b) + .8, m, BAR * .9, .1, .5)
# 6 partners: warm, the theme on a soft voice
for b, ch in enumerate(['F', 'G', 'C']): arp(bt(5, b), ch, .045); bass(bt(5, b), CH[ch][0] - 12, BAR * .95, .2); kick(bt(5, b)); hat(bt(5, b, 4), .04)
theme(5, -12, .12, .5)
# 7 one boat becomes two: the theme proper, band in
for b, ch in enumerate(['C', 'Am', 'G']): groove(bt(6, b), CH[ch][0]); arp(bt(6, b), ch, .04)
theme(6)
# 8 the fleet multiplies: key up a tone, sixteenths, a roll at the end
for b, ch in enumerate(['D', 'Bm', 'A']): groove(bt(7, b), CH[ch][0] + 12 * (ch == 'Bm') - 0, b16=True); arp(bt(7, b), ch, .05, 12, 2)
theme(7, 2, .17)
for k in range(16): snare(bt(7, 2, 4) + k * (BAR / 2) / 16, .04 + .14 * k / 16)
# 9 sunset: resolved, slow, the last chord rings
for b, ch in enumerate(['G', 'A', 'D']): pad(bt(8, b), CH[ch], BAR, .07); bass(bt(8, b), CH[ch][0] - 12 + (12 if ch == 'G' else 0), BAR * .95, .18)
for b, bar in enumerate(THEME[:2]):
    for o, m, l in bar: lead(bt(8, b, o), m + 2, l * E8 * 1.1, .1, .125)
lead(bt(8, 2), 86, BAR * 1.0, .12, .5); harm(bt(8, 2), 74, BAR, .05); harm(bt(8, 2), 78, BAR, .05)

# ---- sound effects from the picture's events
ev = json.load(open(os.path.join(HERE, 'events.json')))['ev']
for e in ev:
    t, k = e['t'], e['type']
    if k == 'schoolbell':
        for i in range(6): put(fx, pulse(1318 if i % 2 else 1046, .12, .5) * np.linspace(1, .2, int(.12 * SR)), t + i * .14, .05)
    elif k == 'step': put(fx, lp(noise(.05), 900) * np.linspace(1, 0, int(.05 * SR)), t, .1 * e.get('v', 1))
    elif k == 'engine':
        d = e['d']; tt = np.arange(int(d * SR)) / SR; f = 55 + 6 * np.sin(tt * 3)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .6 + lp(noise(d), 300) * .6; put(fx, lp(s, 700) * np.minimum(1, tt / .3) * np.minimum(1, (d - tt) / .3), t, .07)
    elif k == 'crowd':
        d = e['d']; tt = np.arange(int(d * SR)) / SR; s = lp(hp(noise(d), 300), 1800) * (0.6 + 0.4 * np.sin(tt * 1.7) ** 2) * np.minimum(1, tt / .5) * np.minimum(1, (d - tt) / .4); put(fx, s, t, .05)
    elif k == 'phone':
        for i in range(2): put(fx, pulse(1568, .05, .5) * np.linspace(1, .3, int(.05 * SR)), t + i * .08, .07, .2)
    elif k == 'coin':
        for i, f in enumerate([1975, 2637]): put(fx, pulse(f, .05, .5) * np.linspace(1, 0, int(.05 * SR)), t + i * .04, .05 * e.get('v', 1), .1)
    elif k == 'chime':
        for i, m in enumerate([72, 76, 79, 84]): put(fx, tri(mtof(m), .5) * np.exp(-np.arange(int(.5 * SR)) / SR * 5), t + i * .07, .14)
    elif k == 'horn':
        d = 1.8; tt = np.arange(int(d * SR)) / SR; s = sum(np.sign(np.sin(2 * np.pi * f * tt)) * a for f, a in [(73, .6), (110, .4)]); put(fx, lp(s, 500) * np.minimum(1, tt / .15) * np.minimum(1, (d - tt) / .4), t, .16 * e.get('v', 1))
    elif k == 'waves':
        d = e['d']; tt = np.arange(int(d * SR)) / SR; s = lp(noise(d), 600) * (0.5 + 0.5 * np.sin(tt * 1.3) ** 2) * np.minimum(1, tt / .5) * np.minimum(1, (d - tt) / .5); put(fx, s, t, .1)
    elif k == 'shake': put(fx, lp(noise(.12), 1500) * np.exp(-np.arange(int(.12 * SR)) / SR * 30), t, .2)
    elif k == 'pop':
        d = .15; tt = np.arange(int(d * SR)) / SR; f = 400 + 1400 * tt / d; put(fx, np.where((np.cumsum(f) / SR % 1) < .5, 1., -1.) * np.linspace(1, 0, len(tt)), t, .06)
    elif k == 'swish':
        d = .3; tt = np.arange(int(d * SR)) / SR; put(fx, hp(noise(d), 2500) * np.sin(np.pi * tt / d), t - .15, .1)

# SNES-style echo on the music, then the master
dry = mus.copy(); wet = np.zeros_like(dry)
for tap, g in [(.19, .25), (.29, .18), (.39, .12)]: k = int(tap * SR); wet[k:] += dry[:-k] * g
mus = dry + np.stack([lp(wet[:, 0], 3000), lp(wet[:, 1], 3000)], 1)
out = mus + fx
fo = int(1.5 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out /= np.abs(out).max() / .9
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), out.astype(np.float32), SR, subtype='PCM_16')
spec = np.abs(np.fft.rfft(out[:, 0])) ** 2; fr = np.fft.rfftfreq(len(out), 1 / SR)
print('mix.wav written; low band vs rest: %.1f dB' % (10 * np.log10(spec[(fr > 20) & (fr < 120)].sum() / spec[(fr >= 120) & (fr < 12000)].sum())))
