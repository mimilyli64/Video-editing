# Lougha Online - Fast Track, take 3 (Hadil). python3 build.py [--frames t1,t2,...]  (t = short seconds, writes stills only)
# Take: video-agent/takes/lougha-3/take.mov (HEVC, bt709, 30 fps). The picture is stored sideways (landscape lying on its side, no rotation tag):
# transpose=2 gives the 1920x1080 landscape, kept whole (user: keep the video horizontal). Graphics sit on the wall left or right of her.
# Colours untouched. Only the real blanks between sentences (0.5 s or more) are cut, with wide margins so no word is clipped. Fixed framing, no zoom.
import os, sys, json, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TAKE = os.path.join(PROJ, '..', '..', 'takes', 'lougha-3', 'take.mov')
WD = os.path.join(PROJ, 'assets'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-FastTrack-Hadil-horizontal.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, FPS, SR = 1920, 1080, 30, 48000

# ---------- cut: source segments kept ----------
CUTS = [(10.14, 10.79), (12.97, 14.90), (22.47, 23.39), (29.20, 29.73), (31.39, 31.94), (40.50, 41.82), (54.73, 55.27), (55.52, 56.06)]
SEG, cur = [], 1.65
for s0, s1 in CUTS:
    a, b = s0 + .22, s1 - .14
    if b - a > .1: SEG.append((cur, a)); cur = b
SEG.append((cur, 68.05))
MUSIC = '--music' in sys.argv
KEEPS, t = [], 0.0
for a, b in SEG: KEEPS.append([a, b, round(t, 3)]); t += b - a
DUR = t; N = int(round(DUR * FPS))
def to_src(ts):
    k = KEEPS[0]
    for q in KEEPS:
        if ts >= q[2]: k = q
    return min(k[1], k[0] + ts - k[2])
def to_short(s):   # a time inside a cut snaps to the next kept frame
    for a, b, o in KEEPS:
        if s <= b + 1e-6: return o + max(0, s - a)
    return None

# ---------- French captions (source start, text; *word* = gold) ----------
FR = [
 (1.70, "Hello everyone !"), (2.49, "Ici *Hadil*, votre prof d'*anglais*,"), (4.47, "avec un *Master en didactique* de l'anglais"),
 (7.32, "et plus de *5 ans* d'expérience dans l'enseignement,"), (10.78, "que ce soit le *General English*"), (12.40, "ou le *Medical English.*"),
 (14.90, "Aujourd'hui, avec *Lougha Online*,"), (16.09, "on vous apporte le programme le plus *puissant*"), (17.30, "pour apprendre l'anglais"),
 (18.67, "de façon *efficace et moderne* :"), (20.80, "il s'appelle"), (21.45, "*Fast Track !*"),
 (23.39, "Conçu avec des *profs britanniques*"), (26.66, "pour apprendre *à partir de zéro*"), (28.44, "et améliorer votre *accent*"),
 (30.30, "et votre *prononciation.*"), (31.93, "Vous passez *deux niveaux*"), (33.62, "*d'un seul coup*,"), (34.90, "sans *pause* ni *attente* :"),
 (37.44, "*A1 + A2*"), (39.18, "ou *A2 + B1.*"), (40.45, ""),
 (41.81, "Cette fois, pas seulement"), (43.00, "la *communication* :"), (44.50, "on va travailler"), (45.60, "*Speaking, Listening,*"),
 (46.84, "*Reading* et *Writing.*"), (48.20, ""),
 (48.49, "Notre programme est *100 % interactif*,"), (51.79, "avec des *leçons captivantes*"), (53.16, "et des *exercices pratiques*,"),
 (55.20, "plus des *podcasts*"), (56.90, "pour progresser en *anglais.*"),
 (58.00, "Et en plus, on vous ajoute"), (59.90, "un *livre d'exercices*"), (61.00, "livré *jusqu'à chez vous !*"),
 (62.30, "Pour *plus d'infos*,"), (63.70, ""),
]
def parse(s):
    out, emph = [], False
    for tok in s.split(' '):
        st = tok.startswith('*'); en = tok.rstrip('.,:!?').endswith('*')
        if st: emph = True
        out.append([tok.replace('*', ''), emph or st])
        if en: emph = False
    return out
def kept_span(a, b): return sum(max(0, min(b, k[1]) - max(a, k[0])) for k in KEEPS)
def src_after(a, d):
    for k in KEEPS:
        if k[1] <= a: continue
        s = max(a, k[0]); room = k[1] - s
        if d <= room: return s + d
        d -= room
    return KEEPS[-1][1]
CAPS = []
for i, (s, txt) in enumerate(FR):
    e = FR[i + 1][0] if i + 1 < len(FR) else 68.1
    if not txt: CAPS.append([[s, '', False]]); continue
    ws = parse(txt); span = kept_span(s, e); step = min(.3, span * .7 / max(1, len(ws)))
    CAPS.append([[round(src_after(s, j * step), 3), w, em] for j, (w, em) in enumerate(ws)])
json.dump(dict(keeps=KEEPS, caps=CAPS), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)

# ---------- camera: slow zooms in / out (smootherstep), anchored at the face ----------
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
ZK = []   # (t0, t1, z0, z1) in short time
for i, (a, b, o) in enumerate(KEEPS):
    z = 1.0 if i % 2 == 0 else 1.07; t0 = o; end = o + b - a
    tt = t0 + 1.6
    while tt + 2.4 < end - .3:
        z1 = 1.07 if z == 1.0 else 1.0; ZK.append((tt, tt + 2.4, z, z1)); z = z1; tt += 2.4 + 2.6
    ZK.append((t0, t0, z, z))   # marker of the segment start level
ZL, last, z = [], -9.0, 1.0   # framing per kept piece: switch 1.0 <-> 1.09 on a cut only when the last switch is >= 1.5 s old
for i, (a, b, o) in enumerate(KEEPS):
    if i and o - last >= 1.5: z = 1.09 if z == 1.0 else 1.0; last = o
    ZL.append((o, z, last))
def zoom_at(ts): return 1.0   # fixed framing (v3)
FACE = (.5, .30)
def place(img, z):
    if z <= 1.0001: return img
    tx = W * FACE[0] * (1 - z); ty = H * FACE[1] * (1 - z)
    return cv2.warpAffine(img, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=cv2.INTER_LANCZOS4)

# ---------- frosted glass panels (the video blurred behind the panel) ----------
BK, BX, BY = .66, 1185, 150  # the graphics band (mg.html), right side: glass panels sit at band (60,40) 960x450
PANELS = [dict(x=BX + 40, y=BY + 26, w=634, h=297, a=a, b=b_) for a, b_ in [(31.85, 40.70), (44.45, 48.40), (58.0, 62.25)]]
def rrmask(w, h, r):
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]: cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
    return m
for p in PANELS: p['m'] = rrmask(p['w'], p['h'], 29)[..., None]
def glass(img, ts):
    s = to_src(ts)
    for p in PANELS:
        if not (p['a'] <= s < p['b']): continue
        al = min(1, (s - p['a']) / .25, (p['b'] - s) / .25)
        x, y, w, h = p['x'], p['y'], p['w'], p['h']
        reg = img[y:y + h, x:x + w].astype(np.float32); bl = cv2.GaussianBlur(reg, (0, 0), 22) * 1.04 + 6
        img = img.copy(); img[y:y + h, x:x + w] = np.clip(reg + (bl - reg) * p['m'] * al, 0, 255).astype(np.uint8)
    return img

# ---------- audio ----------
def rd(path, extra=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', extra] if extra else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e[e.rindex('I:'):].split()[1])
def env(n, a, d): t_ = np.arange(n) / SR; return np.minimum(1, t_ / a) * np.exp(-t_ / d)
def sfx(kind):
    if kind == 'pop':
        n = int(.16 * SR); t_ = np.arange(n) / SR; f = 520 + 520 * np.minimum(1, t_ / .05); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .045)
    elif kind == 'tap':
        n = int(.06 * SR); x = np.random.RandomState(3).randn(n) * env(n, .001, .008); x = np.convolve(x, np.ones(6) / 6, 'same') * 2
    elif kind == 'thud':
        n = int(.5 * SR); t_ = np.arange(n) / SR; f = 55 + 90 * np.exp(-t_ / .04); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .003, .16) * 1.4
    elif kind == 'bell':
        n = int(1.2 * SR); t_ = np.arange(n) / SR; x = (np.sin(2 * np.pi * 1318 * t_) + .5 * np.sin(2 * np.pi * 2637 * t_) + .25 * np.sin(2 * np.pi * 3951 * t_)) * env(n, .002, .35) * .6
    elif kind == 'whoosh': return rd(os.path.join(HERE, 'music', 'zhhh.mp3'))
    elif kind == 'popback': return rd(os.path.join(HERE, 'music', 'pop-back.mp3'))
    return np.stack([x, x], 1).astype(np.float32)
SFX = [(1.66, 'thud', .45), (3.3, 'pop', .1), (5.3, 'pop', .1), (7.6, 'thud', .35)] + [(8.65 + i * .155, 'tap', .14) for i in range(5)] + [
       (9.45, 'bell', .12), (11.85, 'pop', .08), (12.48, 'pop', .08), (15.35, 'bell', .12), (16.45, 'pop', .08), (19.3, 'pop', .08), (20.0, 'pop', .08),
       (20.85, 'pop', .06), (21.42, 'whoosh', .35), (21.5, 'thud', .45), (22.2, 'thud', .4), (24.1, 'pop', .1), (26.7, 'thud', .35), (27.7, 'pop', .08),
       (29.66, 'pop', .08), (30.5, 'pop', .08), (31.85, 'whoosh', .3), (33.0, 'popback', .35), (34.35, 'thud', .3), (35.0, 'pop', .06), (37.45, 'pop', .1),
       (39.4, 'pop', .1), (41.75, 'pop', .08), (43.2, 'pop', .1), (44.45, 'whoosh', .3), (45.85, 'tap', .14), (46.44, 'tap', .14), (47.09, 'tap', .14),
       (47.92, 'tap', .14), (48.5, 'thud', .35), (49.65, 'bell', .1), (50.82, 'pop', .07), (52.0, 'pop', .08), (53.46, 'pop', .08), (56.0, 'pop', .1),
       (58.0, 'whoosh', .3), (60.1, 'thud', .35), (61.0, 'whoosh', .2), (61.45, 'bell', .1), (62.3, 'pop', .08), (63.0, 'popback', .35), (64.3, 'pop', .1),
       (64.9, 'whoosh', .2), (66.0, 'tap', .2)]   # source times
VOICE = 'highpass=f=80,afftdn=nr=8:nf=-50:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.4:g=2,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2'
def audio():
    src = rd(TAKE); L = int(DUR * SR) + SR; v = np.zeros((L, 2), np.float32); f = int(.012 * SR)
    for a, b, o in KEEPS:
        x = src[int(a * SR):int(b * SR)].copy(); r = np.linspace(0, 1, f)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
        i = int(o * SR); v[i:i + len(x)] += x
    wr(os.path.join(WD, 'v0.wav'), v[:int(DUR * SR)])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'v0.wav'), '-af', VOICE, os.path.join(WD, 'v1.wav')], check=True)
    v = rd(os.path.join(WD, 'v1.wav')); L = len(v); v *= 10 ** ((-16 - lufs(os.path.join(WD, 'v1.wav'))) / 20)
    m = rd(os.path.join(HERE, 'music', 'remy-beat.mp3'))[:L]
    if len(m) < L: m = np.vstack([m, np.zeros((L - len(m), 2), np.float32)])
    m *= 10 ** ((-16 - lufs(os.path.join(HERE, 'music', 'remy-beat.mp3'))) / 20)
    act = np.sqrt(np.convolve(v.mean(1) ** 2, np.ones(int(.05 * SR)) / int(.05 * SR), 'same')) > 10 ** (-38 / 20)
    g = np.where(act, 10 ** (-21 / 20), 10 ** (-15 / 20)); k = int(.35 * SR); g = np.convolve(g, np.ones(k) / k, 'same')
    fo = np.ones(L); n2 = int(1.5 * SR); fo[-n2:] = np.linspace(1, 0, n2); fi = np.minimum(1, np.arange(L) / (.3 * SR))
    mix = v + (m * (g * fo * fi)[:, None] if MUSIC else 0)
    for s, kind, gain in SFX:
        ts = to_short(s)
        if ts is None: continue
        x = sfx(kind) * gain; i = int(ts * SR); j = min(L, i + len(x)); mix[i:j] += x[:j - i]
    wr(os.path.join(WD, 'mix0.wav'), mix)
    g = -14.3 - lufs(os.path.join(WD, 'mix0.wav'))   # static gain to about -14 LUFS, then a limiter (true peak under -1 dB after AAC)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'mix0.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.79:level=false', '-ar', str(SR), os.path.join(WD, 'mix.wav')], check=True)

# ---------- overlay frames (Playwright, 4 workers) ----------
def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::4] for i in range(4)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

# ---------- picture ----------
DEC = 'transpose=2,scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt709:out_range=pc,format=rgb24'
def frames_src():
    for a, b, o in KEEPS:
        n0, n1 = int(round(o * FPS)), int(round((o + b - a) * FPS)); n = min(n1, N) - n0
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', TAKE, '-frames:v', str(n), '-vf', DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        last = None
        for j in range(n):
            buf = p.stdout.read(W * H * 3)
            if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            yield n0 + j, last
        p.kill()
def compose(k, img):
    ts = k / FPS; img = glass(place(img, zoom_at(ts)), ts)
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g[..., 3].max() > 0:
        al = g[..., 3:4].astype(np.float32) / 255; img = (img * (1 - al) + g[..., 2::-1] * al + .5).astype(np.uint8)
    return img
if __name__ == '__main__':
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
        for k, img in frames_src():
            if k in want: cv2.imwrite(os.path.join(PROJ, 'stills', f'f{k / FPS:06.2f}.jpg'), compose(k, img)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    print(f'{DUR:.2f}s, {N} frames'); audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', 'scale=in_color_matrix=bt709:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if k >= N: break
        enc.stdin.write(compose(k, img).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
