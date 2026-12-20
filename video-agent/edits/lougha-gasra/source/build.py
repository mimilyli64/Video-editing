# Lougha Online - « Gosra in English » (free weekly English speaking club). python3 build.py [--frames t1,t2,...]  (t = short seconds: stills only)
# Take: video-agent/takes/lougha-dec20/take.mov (iPhone HEVC, SDR bt709, 1080x1920, 30 fps). Colours untouched (no grade, no denoise, no WB).
# Cuts: only pauses of 0.3 s or more, keeping 0.16 s after the last word and 0.10 s before the next, so no word is clipped.
# Camera: natural framing with slow breathing zooms (max 1.06) and small punches on key moments, never a tight face crop.
# Graphics: Lougha identity (violet / deep violet / gold), word-by-word English captions, top-zone titles and glass cards (above her head),
# bottom-zone glass checklists (below her chin), full-screen inserts (stock clips in assets/inserts, when present). Light pops, no music.
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'lougha-dec20'); TAKE = os.path.join(TD, 'take.mov')
WD = os.path.join(PROJ, 'assets'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Gosra-in-English.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000
START, END, TAIL = 0.12, 73.93, 1.6

# ---------- cut ----------
e = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(TD, 'a16.wav'), '-af', 'silencedetect=n=-38dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True).stderr
SIL = list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)], [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]))
SEG, cur = [], START
for s0, s1 in SIL:
    a, b = s0 + .16, s1 - .10
    if a <= cur or b >= END: continue
    if b - a > .08: SEG.append((cur, a)); cur = b
SEG.append((cur, END + TAIL))
KEEPS, t = [], 0.0
for a, b in SEG: KEEPS.append([round(a, 3), round(b, 3), round(t, 3)]); t += b - a
DUR = t; N = int(round(DUR * FPS))
def to_src(ts):
    k = KEEPS[0]
    for q in KEEPS:
        if ts >= q[2]: k = q
    return min(k[1], k[0] + ts - k[2])
def to_short(s):
    for a, b, o in KEEPS:
        if s <= b + 1e-6: return o + max(0, s - a)
    return None

# ---------- captions: English, as she says it; *word* = gold. Timed from al.json (speech stretches transcribed one by one) ----------
CAP = ["For the first time ever,", "we're bringing you", "*Gosra* in *English*.", "What does it mean?", "It's an *online space*",
       "for people who want", "to *speak English*", "but struggle to find", "*places* or *people*", "to practice with.", "And even when they do,",
       "it's usually *paid*.", "So *Lougha Online*", "made it *free* for you.", "Each week,", "you grab your *favorite drink*,", "you turn on your *camera*,",
       "and you discuss", "*exciting topics*", "with a *teacher*", "who will *guide*", "and *correct* your mistakes,", "alongside", "other *participants*",
       "from other *cities*,", "and sometimes", "from other *countries*.", "What's the *goal*,", "you may wonder?", "The goal is to improve",
       "your *speaking skills*,", "work on your", "*pronunciation*", "and improve", "your *fluency*", "and *confidence*", "when it comes to", "*speaking English*.",
       "There are", "*three requirements*", "that you must follow", "to join us.", "*First*,", "you need to have", "a *good level* in English,",
       "at least a *B1*.", "*Second*,", "you must feel *comfortable*", "with turning", "your *camera on*.", "*Third*,", "and most importantly,",
       "you must be *motivated*", "and *committed*", "to joining us", "each *Friday*", "*consistently*.", "*Interested*?", "Click on the button *below*",
       "and *sign up*.", "Grab your *favorite drink*", "and let's speak", "*English together*."]
WS = [tuple(x) for x in json.load(open(os.path.join(TD, 'al.json')))]
FIX = {'gosra': 'gosra', 'laura': 'lougha', 'cds': 'cities'}
def nz(w):
    w = re.sub(r"[^a-z0-9']", '', w.lower().replace('\u2019', "'")); return FIX.get(w, w)
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS, wi, prev = [], 0, START
for txt in CAP:
    out = []
    for t_, k in toks(txt):
        st = None
        for p in t_.split():
            for j in range(wi, min(wi + 6, len(WS))):
                if nz(WS[j][1]) == nz(p): st = WS[j][0] if st is None else st; wi = j + 1; break
            else:
                if st is None: st = prev + .16
        prev = st; out.append(dict(t=round(st, 3), x=t_, k=k))
    for j in range(1, len(out)): out[j]['t'] = max(out[j]['t'], out[j - 1]['t'] + .06)
    CAPS.append(dict(a=out[0]['t'], w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) else END + .15
WT = {}   # first time of each caption word (normalised), for the graphics
for c in CAPS:
    for w in c['w']:
        for p in w['x'].split(): WT.setdefault(nz(p), []).append(w['t'])

# ---------- inserts: full-screen stock clips (voice continues). (source t0, t1, file, clip start s) ----------
INS = [(5.95, 7.30, 'online.mp4', 0), (19.05, 20.40, 'drink.mp4', 0), (20.45, 21.70, 'camera.mp4', 0), (21.75, 23.85, 'talk.mp4', 0),
       (31.0, 33.15, 'globe.mp4', 0), (40.75, 42.60, 'confident.mp4', 0), (70.70, 71.95, 'drink2.mp4', 0)]
INS = [x for x in INS if os.path.exists(os.path.join(WD, 'inserts', x[2]))]
w0 = lambda k, n=0: WT[k][n]
TOP, BOT = dict(x=60, y=40, w=960, h=430), dict(x=60, y=1120, w=960, h=410)
GL = [dict(id='gProb', a=w0('struggle') - .1, b=w0('so') - .05, **BOT), dict(id='gWeek', a=w0('discuss') - .1, b=w0('alongside') - .05, **BOT),
      dict(id='gGoal', a=w0('improve') - .1, b=w0('there') - .05, **BOT), dict(id='gR1', a=w0('first', 1) - .1, b=w0('second') - .05, **TOP),
      dict(id='gR2', a=w0('second') - .05, b=w0('third') - .05, **TOP), dict(id='gR3', a=w0('third') - .05, b=w0('interested') - .05, **TOP)]
json.dump(dict(keeps=KEEPS, caps=CAPS, wt=WT, end=END, ins=[x[:2] for x in INS], gl=GL), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)
for c in CAPS: print(f"{c['a']:6.2f} " + ' '.join(f"{w['x']}@{w['t']:.2f}" for w in c['w']))

# ---------- camera: slow breathing zoom 1.00 <-> 1.05, small punches; anchored on her face ----------
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
PUNCH = [WT[k][0] for k in ('gosra', 'free', 'b1', 'friday', 'sign') if k in WT]
FACE = (540, 700)
def zoom_at(ts):
    s = to_src(ts); ph = (ts % 9.0) / 9.0
    z = 1.0 + .05 * ss(ph * 2) if ph < .5 else 1.05 - .05 * ss((ph - .5) * 2)
    for p in PUNCH:
        d = s - p
        if 0 <= d < .12: z *= 1 + .035 * (d / .12)
        elif .12 <= d < .7: z *= 1 + .035 * (1 - (d - .12) / .58) ** 2
    return z
def place(img, z):
    if z <= 1.0001: return img
    tx = FACE[0] * (1 - z); ty = FACE[1] * (1 - z)
    return cv2.warpAffine(img, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=cv2.INTER_LANCZOS4)

# ---------- frosted glass (the picture blurred behind each glass card; boxes in sync with mg.html) ----------
def rrmask(w, h, r):
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]: cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
    return m
for p in GL: p['m'] = rrmask(p['w'], p['h'], 44)[..., None]
def glass(img, ts):
    s = to_src(ts)
    for p in GL:
        if not (p['a'] <= s < p['b']): continue
        al = min(1, (s - p['a']) / .25, (p['b'] - s) / .25)
        x, y, w, h = p['x'], p['y'], p['w'], p['h']
        reg = img[y:y + h, x:x + w].astype(np.float32); bl = cv2.GaussianBlur(reg, (0, 0), 22) * 1.04 + 6
        img = img.copy(); img[y:y + h, x:x + w] = np.clip(reg + (bl - reg) * p['m'] * al, 0, 255).astype(np.uint8)
    return img

# ---------- audio: her voice (gentle clean-up, as on the other Lougha videos) + light pops ----------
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
    elif kind == 'thud':
        n = int(.5 * SR); t_ = np.arange(n) / SR; f = 55 + 90 * np.exp(-t_ / .04); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .003, .16) * 1.4
    elif kind == 'bell':
        n = int(1.2 * SR); t_ = np.arange(n) / SR; x = (np.sin(2 * np.pi * 1318 * t_) + .5 * np.sin(2 * np.pi * 2637 * t_) + .25 * np.sin(2 * np.pi * 3951 * t_)) * env(n, .002, .35) * .6
    elif kind == 'whoosh': return rd(os.path.join(HERE, 'music', 'zhhh.mp3'))
    elif kind == 'popback': return rd(os.path.join(HERE, 'music', 'pop-back.mp3'))
    return np.stack([x, x], 1).astype(np.float32)
SFX = json.load(open(os.path.join(HERE, 'sfx.json'))) if os.path.exists(os.path.join(HERE, 'sfx.json')) else []
VOICE = 'highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.4:g=1.5,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=120:makeup=1.5'
def audio():
    src = rd(TAKE); L = int(DUR * SR); v = np.zeros((L + SR, 2), np.float32); f = int(.012 * SR)
    for a, b, o in KEEPS:
        bb = min(b, END + .2); x = src[int(a * SR):int(bb * SR)].copy(); r = np.linspace(0, 1, f)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
        i = int(o * SR); v[i:i + len(x)] += x
    wr(os.path.join(WD, 'v0.wav'), v[:L])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'v0.wav'), '-af', VOICE, os.path.join(WD, 'v1.wav')], check=True)
    mix = rd(os.path.join(WD, 'v1.wav'))[:L]; mix = np.vstack([mix, np.zeros((max(0, L - len(mix)), 2), np.float32)])
    for s, kind, gain in SFX + [[x[0], 'whoosh', .22] for x in INS]:
        ts = to_short(s)
        if ts is None: continue
        x = sfx(kind) * gain; i = int(ts * SR); j = min(L, i + len(x)); mix[i:j] += x[:j - i]
    wr(os.path.join(WD, 'mix0.wav'), mix)
    g = -14.3 - lufs(os.path.join(WD, 'mix0.wav'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'mix0.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.79:level=false', '-ar', str(SR), os.path.join(WD, 'mix.wav')], check=True)

# ---------- overlay frames (Playwright, 4 workers) ----------
def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::4] for i in range(4)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

# ---------- picture ----------
DEC = 'scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt709:out_range=pc,format=rgb24'
INSDEC = f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},' + DEC
def read_clip(path, start, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-frames:v', str(n), '-an', '-vf', INSDEC, '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); m = len(a) // (W * H * 3)
    return a[:m * W * H * 3].reshape(m, H, W, 3)
CLIPS = {}
def insert_frame(ts):
    s = to_src(ts)
    for i, (t0, t1, f, c0) in enumerate(INS):
        if t0 <= s < t1:
            if i not in CLIPS: CLIPS[i] = read_clip(os.path.join(WD, 'inserts', f), c0, int((t1 - t0) * FPS) + 8)
            fr = CLIPS[i]; j = min(len(fr) - 1, int((s - t0) * FPS)); u = min(1, (s - t0) / .18, (t1 - s) / .14)
            return fr[j], u, s - t0
    return None, 0, 0
def frames_src(only=None):
    for a, b, o in KEEPS:
        n0, n1 = int(round(o * FPS)), int(round((o + b - a) * FPS)); n = min(n1, N) - n0
        if only is not None and not any(n0 <= k < n0 + n for k in only): continue
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', TAKE, '-frames:v', str(n), '-vf', DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        last = None
        for j in range(n):
            buf = p.stdout.read(W * H * 3)
            if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            yield n0 + j, last
        p.kill()
def compose(k, img):
    ts = k / FPS; img = place(img, zoom_at(ts))
    fr, u, d = insert_frame(ts)
    if fr is not None:   # insert slides in as a card that grows to full screen, slow push inside
        z = 1.0 + .06 * min(1, d / 2.5); sc = .86 + .14 * (1 - (1 - u) ** 3)
        fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
        if sc < .999:
            small = cv2.resize(fr, (int(W * sc), int(H * sc)), interpolation=cv2.INTER_AREA); m = rrmask(small.shape[1], small.shape[0], int(60 * (1 - u) + 1))[..., None]
            x0, y0 = (W - small.shape[1]) // 2, (H - small.shape[0]) // 2; img = img.copy()
            img[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = (img[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] * (1 - m * u) + small * m * u).astype(np.uint8)
        else: img = fr
    img = glass(img, ts)
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.ndim == 3 and g.shape[2] == 3: return g[..., ::-1].copy()   # fully opaque full-screen scene
    if g is not None and g[..., 3].max() > 0:
        al = g[..., 3:4].astype(np.float32) / 255; img = (img * (1 - al) + g[..., 2::-1] * al + .5).astype(np.uint8)
    return img
if __name__ == '__main__':
    print(f'{DUR:.2f}s, {N} frames, {len(KEEPS)} pieces, {len(INS)} inserts')
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want: cv2.imwrite(os.path.join(PROJ, 'stills', f'f{k / FPS:06.2f}.jpg'), compose(k, img)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', 'scale=in_color_matrix=bt709:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                            '-profile:v', 'high', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if k >= N: break
        enc.stdin.write(compose(k, img).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
