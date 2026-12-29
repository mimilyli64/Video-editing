# Lougha Online - German alphabet (green screen, office background). python3 build.py [--frames t1,t2,...]  (t = short seconds: stills only)
# Take: video-agent/takes/lougha-gs2/take.mov (910x1920 SDR bt709 30 fps) keyed by key.py onto the client's office photo -> keyed.mp4.
# Colours of the person untouched (only green spill removed). Cuts: pauses >= 0.3 s, 0.16 s kept after / 0.10 s before speech.
# Graphics: letter-by-letter cards (big letter, French-style pronunciation, example word), A-Z progress strip, umlaut section, subscribe + site.
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'lougha-gs2'); TAKE = os.path.join(TD, 'keyed.mp4')
WD = os.path.join(PROJ, 'assets'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Alphabet-Deutsch.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000
START, END, TAIL = 3.78, 60.40, 1.9

# ---------- cut ----------
e = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(TD, 'a16.wav'), '-af', 'silencedetect=n=-40dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True).stderr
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

# ---------- what she says (source seconds, measured on the sound) ----------
# letters: onset of each spoken letter; examples and pronunciations are added on screen (not said)
L = [('A', 13.20, '[a]', 'der ', 'A', 'pfel', '🍎'), ('B', 14.40, '[bé]', 'das ', 'B', 'uch', '📖'), ('C', 15.82, '[tsé]', 'der ', 'C', 'omputer', '💻'),
     ('D', 17.05, '[dé]', 'der ', 'D', 'elfin', '🐬'), ('E', 18.15, '[é]', 'der ', 'E', 'lefant', '🐘'), ('F', 19.22, '[èf]', 'der ', 'F', 'isch', '🐟'),
     ('G', 20.33, '[gué]', 'die ', 'G', 'iraffe', '🦒'), ('H', 21.40, '[ha]', 'das ', 'H', 'aus', '🏠'), ('I', 22.65, '[i]', 'der ', 'I', 'gel', '🦔'),
     ('J', 23.60, '[yot]', 'die ', 'J', 'acke', '🧥'), ('K', 24.73, '[ka]', 'die ', 'K', 'atze', '🐱'), ('L', 25.84, '[èl]', 'der ', 'L', 'öwe', '🦁'),
     ('M', 26.84, '[èm]', 'die ', 'M', 'aus', '🐭'), ('N', 27.93, '[èn]', 'die ', 'N', 'ase', '👃'), ('O', 28.89, '[o]', 'die ', 'O', 'range', '🍊'),
     ('P', 29.89, '[pé]', 'die ', 'P', 'izza', '🍕'), ('Q', 30.88, '[kou]', 'das ', 'Q', 'uiz', '❓'), ('R', 32.03, '[èr]', 'die ', 'R', 'ose', '🌹'),
     ('S', 33.02, '[ès]', 'die ', 'S', 'onne', '☀️'), ('T', 34.18, '[té]', 'die ', 'T', 'omate', '🍅'), ('U', 35.24, '[ou]', 'die ', 'U', 'hr', '⏰'),
     ('V', 36.31, '[faou]', 'der ', 'V', 'ogel', '🐦'), ('W', 37.35, '[vé]', 'das ', 'W', 'asser', '💧'), ('X', 38.31, '[iks]', 'das ', 'X', 'ylofon', '🎶'),
     ('Y', 39.30, '[upsilonn]', 'das ', 'Y', 'oga', '🧘'), ('Z', 40.34, '[tsèt]', 'der ', 'Z', 'ug', '🚆')]
SP = [('ß', 44.94, '[ès-tsèt]', 'die Stra', 'ß', 'e', '🛣️'), ('Ä', 46.94, '[è]', 'der B', 'ä', 'r', '🐻'),
      ('Ö', 48.30, '[eu]', 'das ', 'Ö', 'l', '🫒'), ('Ü', 49.46, '[u]', 'die T', 'ü', 'r', '🚪')]
EV = dict(hallo=3.93, teacher=4.93, title=7.46, letters=13.05, plus4=41.69, sub=50.21, like=52.2, site=53.70, tschuss=59.96)
sh = lambda s: round(to_short(s), 3)
def card(x, nxt): return dict(c=x[0], t=sh(x[1] - .04), b=sh(nxt - .04), ph=x[2], w=[x[3], x[4], x[5]], em=x[6])
LET = [card(x, (L[i + 1][1] if i + 1 < len(L) else 41.3)) for i, x in enumerate(L)]
SPC = [card(x, (SP[i + 1][1] if i + 1 < len(SP) else 50.1)) for i, x in enumerate(SP)]
json.dump(dict(keeps=KEEPS, end=sh(END), dur=DUR, let=LET, sp=SPC, ev={k: sh(v) for k, v in EV.items()}), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)

# ---------- camera: slow breathing zoom 1.00 <-> 1.04 on her face, small punches on the section titles ----------
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
PUNCH = [EV['title'], EV['plus4'], EV['sub'], EV['tschuss']]
FACE = (440, 600)
def zoom_at(ts):
    s = to_src(ts); ph = (ts % 8.0) / 8.0
    z = 1.0 + .04 * ss(ph * 2) if ph < .5 else 1.04 - .04 * ss((ph - .5) * 2)
    for p in PUNCH:
        d = s - p
        if 0 <= d < .12: z *= 1 + .04 * (d / .12)
        elif .12 <= d < .8: z *= 1 + .04 * (1 - (d - .12) / .68) ** 2
    return z
def place(img, z):
    if z <= 1.0001: return img
    return cv2.warpAffine(img, np.float32([[z, 0, FACE[0] * (1 - z)], [0, z, FACE[1] * (1 - z)]]), (W, H), flags=cv2.INTER_LANCZOS4)

# ---------- audio: her voice (same gentle chain as the other Lougha videos) + light sound design ----------
def rd(path, extra=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', extra] if extra else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e[e.rindex('I:'):].split()[1])
def env(n, a, d): t_ = np.arange(n) / SR; return np.minimum(1, t_ / a) * np.exp(-t_ / d)
def sfx(kind, f0=520):
    n = int(.16 * SR); t_ = np.arange(n) / SR
    if kind == 'pop': f = f0 + f0 * np.minimum(1, t_ / .05); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .04)
    elif kind == 'bell':
        n = int(1.2 * SR); t_ = np.arange(n) / SR; x = (np.sin(2 * np.pi * 1318 * t_) + .5 * np.sin(2 * np.pi * 2637 * t_) + .25 * np.sin(2 * np.pi * 3951 * t_)) * env(n, .002, .35) * .6
    elif kind == 'whoosh': return rd(os.path.join(HERE, 'music', 'zhhh.mp3'))
    elif kind == 'popback': return rd(os.path.join(HERE, 'music', 'pop-back.mp3'))
    return np.stack([x, x], 1).astype(np.float32)
SFX = [(EV['hallo'], 'pop', .3, 600), (EV['title'] - .1, 'whoosh', .22, 0), (EV['plus4'] - .1, 'whoosh', .22, 0), (SP[0][1], 'bell', .2, 0),
       (EV['sub'] + .9, 'pop', .35, 700), (EV['like'], 'pop', .3, 800), (EV['site'], 'whoosh', .18, 0), (EV['tschuss'], 'popback', .3, 0)]
SFX += [(x[1] - .03, 'pop', .14, 480 + 14 * i) for i, x in enumerate(L)] + [(x[1] - .03, 'pop', .18, 760) for x in SP[1:]]
VOICE = 'highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.4:g=1.5,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=120:makeup=1.5'
def audio():
    src = rd(os.path.join(TD, 'take.mov')); L_ = int(DUR * SR); v = np.zeros((L_ + SR, 2), np.float32); f = int(.012 * SR)
    for a, b, o in KEEPS:
        bb = min(b, END + .2); x = src[int(a * SR):int(bb * SR)].copy(); r = np.linspace(0, 1, f)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
        i = int(o * SR); v[i:i + len(x)] += x
    wr(os.path.join(WD, 'v0.wav'), v[:L_])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'v0.wav'), '-af', VOICE, os.path.join(WD, 'v1.wav')], check=True)
    mix = rd(os.path.join(WD, 'v1.wav'))[:L_]; mix = np.vstack([mix, np.zeros((max(0, L_ - len(mix)), 2), np.float32)])
    for s, kind, gain, f0 in SFX:
        ts = to_short(s)
        if ts is None: continue
        x = sfx(kind, f0) * gain; i = int(ts * SR); j = min(L_, i + len(x)); mix[i:j] += x[:j - i]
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
    img = place(img, zoom_at(k / FPS))
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is None: return img
    if g.shape[2] == 3: return g[..., ::-1].copy()
    if g[..., 3].max() > 0:
        al = g[..., 3:4].astype(np.float32) / 255; img = (img * (1 - al) + g[..., 2::-1] * al + .5).astype(np.uint8)
    return img
if __name__ == '__main__':
    print(f'{DUR:.2f}s, {N} frames, {len(KEEPS)} pieces')
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want: cv2.imwrite(os.path.join(PROJ, 'stills', f'f{k / FPS:06.2f}.jpg'), compose(k, img)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', 'scale=in_color_matrix=bt709:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if img is not None: enc.stdin.write(np.ascontiguousarray(compose(k, img)).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
