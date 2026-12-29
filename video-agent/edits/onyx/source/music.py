# ONYX - "soirée latine" lounge bed, composed in numpy (no samples, no licence issue).
# 112 BPM, son clave 3-2, shaker, congas, latin bass with anticipations, Rhodes-like chords, soft pad.
#   python3 -I music.py <out.wav> <seconds>
import sys, numpy as np, wave
SR = 48000; OUT = sys.argv[1]; DUR = float(sys.argv[2])
BPM = 112; B = 60 / BPM; N = int(SR * (DUR + 2))
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(7)

def put(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i] * g
    L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)

def env(n, a, d):  # attack (s) + exponential decay (s)
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def note(f): return 440 * 2 ** ((f - 69) / 12)

def kick():
    n = int(.35 * SR); t = np.arange(n) / SR; f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .16)
def clave():
    n = int(.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2500 * t) + .4 * np.sin(2 * np.pi * 3700 * t)) * env(n, .0005, .025)
def shaker(acc):
    n = int(.07 * SR); x = rng.standard_normal(n); x = np.diff(np.concatenate([[0], x]))   # bright noise
    return x * env(n, .006 if acc else .012, .02) * (1 if acc else .6)
def conga(f, slap=False):
    n = int(.3 * SR); t = np.arange(n) / SR; ff = f * (1 + .35 * np.exp(-t * 40))
    s = np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, .001, .09 if not slap else .05)
    if slap: s += rng.standard_normal(n) * env(n, .0005, .012) * .5
    return s
def rhodes(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        s += (np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * f * t) * np.exp(-t * 3)) ) * (1 + .15 * np.sin(2 * np.pi * 5 * t))
    return s / len(fs) * env(n, .004, .9) * np.minimum(1, (dur - t) / .08)
def bass(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t) + .08 * np.sin(6 * np.pi * f * t)
    return s * env(n, .006, .5) * np.minimum(1, (dur - t) / .03)
def pad(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        for d in (-.004, .004): s += np.sin(2 * np.pi * f * (1 + d) * t + rng.uniform(0, 6))
    a = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.0)
    return s / (2 * len(fs)) * a

# Am9 - D9 - Gmaj9 - Cmaj9 / F#m7b5 - B7b9 - Em9 - E9 (each 1 bar)
PROG = [(57, [60, 64, 67, 71]), (50, [60, 64, 66, 69]), (55, [59, 62, 66, 69]), (48, [59, 64, 67, 71]),
        (54, [57, 60, 64, 69]), (47, [57, 60, 63, 66]), (52, [55, 59, 62, 66]), (52, [56, 59, 62, 66])]
bars = int(DUR / (4 * B)) + 2
CLAVE = [0, 1.5, 3, 5, 6]          # son clave 3-2 over 2 bars (in beats)
for bar in range(bars):
    t0 = bar * 4 * B; root, ch = PROG[bar % 8]
    intro = bar < 2 and "--intro" in sys.argv
    # pad + rhodes
    put(pad([note(m) for m in ch], 4 * B + .6), t0, 0, .10)
    for k, (bt, d) in enumerate([(0, 1.4), (1.5, .9), (2.5, .5), (3.5, .5)]):   # syncopated comping
        put(rhodes([note(m) for m in ch], d * B), t0 + bt * B, -.25 if k % 2 else .25, .16 if k == 0 else .11)
    if intro and bar == 0: continue
    # bass: tumbao-ish (anticipated 4-and)
    for bt, m, d in [(0, root, 1.2), (1.5, root + 7, .8), (2.5, root + 12, .5), (3.5, PROG[(bar + 1) % 8][0], .5)]:
        put(bass(note(m - 12), d * B), t0 + bt * B, 0, .42)
    # drums
    for bt in (0, 2): put(kick(), t0 + bt * B, 0, .55)
    for c in CLAVE:
        cb = c - (0 if bar % 2 == 0 else 4)
        if 0 <= cb < 4: put(clave(), t0 + cb * B, .35, .16)
    for s in range(16): put(shaker(s % 4 == 2), t0 + s * B / 4 + rng.normal(0, .003), -.45, .05)
    for bt, f, sl in [(1, 330, True), (2.5, 220, False), (3, 220, False), (3.5, 165, False)]:
        put(conga(f, sl), t0 + bt * B + rng.normal(0, .004), .5 if f > 200 else -.3, .22)

mix = np.stack([L, R], 1)[:int(DUR * SR)]
# gentle room: two short delays
for d, g in ((.031, .18), (.047, .14)):
    k = int(d * SR); mix[k:, 0] += mix[:-k, 1] * g; mix[k:, 1] += mix[:-k, 0] * g
fi, fo = int((.8 if "--intro" in sys.argv else .02) * SR), int(2.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
mix = np.tanh(mix / np.abs(mix).max() * 1.3) * .5
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', OUT, DUR)
