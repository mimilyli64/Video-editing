# ONYX - "soirée latine" track v2: rhythmic latin (reggaeton / moombahton dembow at 112 BPM), composed in numpy.
# Dembow drums, 808 bass, nylon guitar (Karplus-Strong), piano montuno, congas, cowbell, timbale fills, brass stabs.
#   python3 -I music_latin.py <out.wav> <seconds>
import sys, numpy as np, wave
SR = 48000; OUT = sys.argv[1]; DUR = float(sys.argv[2])
BPM = 112; B = 60 / BPM; S16 = B / 4; BAR = 4 * B; N = int(SR * (DUR + 2))
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(11)

def put(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or i < 0: return
    s = sig[:j - i] * g; L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def note(m): return 440 * 2 ** ((m - 69) / 12)
def hp(x, k=.97):
    y = np.empty_like(x); p = 0; px = 0
    for i in range(len(x)): p = k * (p + x[i] - px); px = x[i]; y[i] = p
    return y
NOISE = rng.standard_normal(SR)

def kick():
    n = int(.4 * SR); t = np.arange(n) / SR; f = 48 + 110 * np.exp(-t * 35)
    return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .22)) + NOISE[:n] * env(n, .0005, .004) * .3
def snare():   # reggaeton snare/rim: tone + bright noise
    n = int(.22 * SR); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 220 * t) * env(n, .001, .05) * .6
    nz = np.diff(np.concatenate([[0], NOISE[1000:1000 + n]])) * env(n, .001, .07)
    return tone + nz * .9
def clap():
    n = int(.25 * SR); x = np.diff(np.concatenate([[0], NOISE[3000:3000 + n]])); e = np.zeros(n)
    for d in (0, .008, .016): k = int(d * SR); e[k:] += env(n - k, .0005, .012 if d < .016 else .09)
    return x * e * .8
def hat(open_=False):
    n = int((.25 if open_ else .05) * SR); x = np.diff(np.diff(np.concatenate([[0, 0], NOISE[6000:6000 + n]])))
    return x * env(n, .0005, .09 if open_ else .012) * .5
def shaker(): n = int(.06 * SR); return np.diff(np.concatenate([[0], NOISE[9000:9000 + n]])) * env(n, .008, .015)
def conga(f, slap=False):
    n = int(.3 * SR); t = np.arange(n) / SR; ff = f * (1 + .3 * np.exp(-t * 45))
    s = np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, .001, .05 if slap else .1)
    return s + (NOISE[12000:12000 + n] * env(n, .0005, .01) * .6 if slap else 0)
def cowbell():
    n = int(.18 * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 562 * t)) + np.sign(np.sin(2 * np.pi * 845 * t))
    return s * env(n, .0005, .045) * .3
def timbale(f):
    n = int(.35 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * .7 + np.sin(2 * np.pi * f * 2.3 * t) * .3) * env(n, .0005, .12) + NOISE[15000:15000 + n] * env(n, .0005, .02) * .4
def bass808(f, d):
    n = int(d * SR); t = np.arange(n) / SR; ff = f * (1 + .08 * np.exp(-t * 30))
    s = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(ff) / SR)) * .7
    return s * env(n, .003, .6) * np.minimum(1, (d - t) / .02)
def nylon(f, d):   # Karplus-Strong plucked string
    n = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .996
    return out * np.minimum(1, (d - np.arange(n) / SR) / .05)
def piano(fs, d):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        for h, a in ((1, 1), (2, .45), (3, .2), (4, .1)): s += a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.5 + h * 1.5))
    return s / len(fs) * env(n, .002, 1.2) * np.minimum(1, (d - t) / .03)
def brass(fs, d):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        for dt in (-.006, .006):
            ph = 2 * np.pi * f * (1 + dt) * t; s += (2 * ((ph / (2 * np.pi)) % 1) - 1)
    # simple brightness envelope: blend saw with its smoothed version
    k = 24; sm_ = np.convolve(s, np.ones(k) / k, 'same'); br = np.exp(-t * 9)
    s = sm_ * (1 - br) + s * br
    return s / (2 * len(fs)) * env(n, .012, .25) * np.minimum(1, (d - t) / .03)

# Am - F - C - G (latin pop), 1 bar each
PROG = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
bars = int(DUR / BAR) + 2
DEMBOW_SN = [3, 6, 11, 14]
BASS_RHY = [(0, 3), (3, 3), (6, 2), (8, 3), (11, 3), (14, 2)]          # 808 on the dembow (in 16ths, length)
MONTUNO = [0, 2, 3, 5, 7, 8, 10, 11, 13, 15]                          # syncopated piano montuno hits
GUIT = [0, 3, 6, 8, 10, 12, 14]
for bar in range(bars):
    t0 = bar * BAR; root, ch = PROG[bar % 4]; sec = (bar // 4) % 4
    fill = bar % 8 == 7
    # drums
    for s in (0, 4, 8, 12): put(kick(), t0 + s * S16, 0, .6)
    for s in DEMBOW_SN: put(snare(), t0 + s * S16, .1, .42)
    if bar % 2 == 1: put(clap(), t0 + 12 * S16, -.1, .3)
    for s in range(16):
        if s % 2 == 0: put(hat(), t0 + s * S16, .35, .22)
        if s % 4 == 2: put(hat(True), t0 + s * S16, .35, .14)
        put(shaker(), t0 + s * S16 + rng.normal(0, .003), -.5, .07 if s % 2 else .12)
    for s in (0, 3, 6, 10, 12): put(cowbell(), t0 + s * S16, .45, .2 if s == 0 else .14)
    for s, f, sl in [(2, 330, True), (6, 220, False), (7, 220, False), (10, 330, True), (14, 165, False), (15, 220, False)]:
        put(conga(f, sl), t0 + s * S16 + rng.normal(0, .003), -.35 if f > 200 else .3, .3)
    if fill:
        for s, f in [(8, 520), (9, 520), (10, 400), (11, 400), (12, 330), (13, 330), (14, 260), (15, 260)]: put(timbale(f), t0 + s * S16, .2, .28)
    # 808 bass on the dembow
    for s, ln in BASS_RHY: put(bass808(note(root - 24 + (12 if s in (6, 14) else 0)), ln * S16 * 1.05), t0 + s * S16, 0, .38)
    # piano montuno (octave-doubled chord tones)
    tones = [note(m + 12) for m in ch]
    for k, s in enumerate(MONTUNO):
        f = [tones[k % 3], tones[(k + 1) % 3] * (2 if k % 2 else 1)]
        put(piano(f, S16 * 1.6), t0 + s * S16, -.25, .22)
    # nylon guitar plucks (from section 2 on)
    if sec >= 1:
        arp = [note(m) for m in ch] + [note(ch[1] + 12)]
        for k, s in enumerate(GUIT): put(nylon(arp[k % 4], S16 * 3), t0 + s * S16, .3, .3)
    # brass stabs every 4 bars + on the hook start
    if bar % 4 == 0 or bar == 0:
        bf = [note(m + 12) for m in ch]
        for s in (0, 3, 6): put(brass(bf, S16 * 1.4), t0 + s * S16, 0, .2)

mix = np.stack([L, R], 1)[:int(DUR * SR)]
for d, g in ((.023, .12), (.041, .09)):
    k = int(d * SR); mix[k:, 0] += mix[:-k, 1] * g; mix[k:, 1] += mix[:-k, 0] * g
fi, fo = int(.01 * SR), int(2.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
mix = np.tanh(mix / np.abs(mix).max() * 1.25) * .5
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok', OUT, DUR)
