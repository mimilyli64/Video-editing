# Lougha Online - Lina (German teacher) presentation, vertical. New look "Lougha Kinetic": kinetic type on the wall above her,
# shape-layer callouts on the real book and card she holds, step/tile/counter graphics on the desk, active-word captions, short inserts.
# Take: video-agent/takes/new1/src.mov (iPhone HEVC SDR bt709, 1080x1920, 30 fps). Picture kept as filmed: no grade, same size, same frame rate.
# Cuts on pauses >= 0.25 s (0.16 s kept after / 0.10 s before speech: no word clipped). French captions, German words kept as she says them.
# python3 build_l1.py [--frames t1,t2,...]   (t = output seconds: stills only)
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'new1')
WD = os.path.join(PROJ, 'assets_l1'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Lina-Presentation.mp4')
W, H, SR = 1080, 1920, 48000
FPS_S = '30'; FPS = 30.0
CLIPS = [('src', 0.90, 80.30)]
END_CARD = 2.4

KEEPS, t = [], 0.0
for c, i0, i1 in CLIPS:
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(TD, c + '.wav'), '-af', 'silencedetect=n=-38dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
    sil = list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)], [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]))
    cur = i0
    for s0, s1 in sil:
        a, b = s0 + .16, s1 - .10
        if a <= cur or b >= i1: continue
        if b - a > .08: KEEPS.append([c, cur, a, t]); t += a - cur; cur = b
    KEEPS.append([c, cur, i1, t]); t += i1 - cur
SPEECH = t; DUR = t + END_CARD; N = int(DUR * FPS)
def sh(s, c='src'):
    for k, a, b, o in KEEPS:
        if k == c and s <= b + 1e-6: return round(o + max(0, s - a), 3)
def seg(ts):
    i = 0
    for j, q in enumerate(KEEPS):
        if ts >= q[3]: i = j
    return i

CAP = [(0.97, 3.40, "*Hallo zusammen* ! Je suis *Lina*,"), (3.40, 5.26, "*Deutschlehrerin* chez *Lougha Online*."),
       (5.81, 8.20, "J'ai plus de *3 ans d'expérience*"), (8.62, 9.81, "en cours *en ligne* et en *présentiel*."),
       (10.08, 13.95, "Lougha Online vous apporte *le meilleur programme* pour apprendre l'allemand :"),
       (13.95, 16.95, "*Fast Track*, conçu avec des *profs allemands*"), (16.95, 19.45, "pour apprendre de façon *intensive* et *facile*."),
       (20.04, 22.90, "Vous allez faire *deux niveaux* à la suite, sans pause :"), (22.90, 24.96, "*A1 – A2* ou *B1 – B2*,"),
       (25.20, 27.60, "pour ne pas *perdre de temps* entre les niveaux"), (27.95, 28.90, "ni votre *motivation*."),
       (29.19, 30.65, "On travaille les *4 compétences* :"), (30.97, 33.77, "*Lesen*, *Hören*, *Sprechen* und *Schreiben*."),
       (34.10, 37.89, "On avance *étape par étape*, de *zéro* jusqu'à *l'examen*."),
       (38.30, 41.69, "Les cours sont *en direct* sur *Zoom*,"), (42.09, 45.83, "et ils restent *enregistrés* : absent ou envie de réviser ?"),
       (46.25, 47.00, "Vous pouvez les *revoir*."),
       (47.57, 49.63, "En plus, vous aurez le *Kursbuch*,"), (49.88, 52.62, "qui suit la *plateforme* sur laquelle on étudie,"),
       (53.14, 54.06, "avec le *Wortschatz*,"), (54.41, 57.57, "des *Übungen* et le *résumé A1 – A2*."),
       (58.00, 60.90, "Et enfin, vous aurez *cette carte*, qui vient avec le livre."),
       (61.22, 63.40, "Si vous sentez que le groupe *vous a laissé derrière*,"), (63.40, 66.05, "je vous active une *séance individuelle* avec moi :"),
       (67.14, 68.40, "cours *seul à seul* :"), (68.40, 70.06, "je vous réexplique *tout* ce que vous n'avez pas compris."),
       (70.40, 72.40, "Alors, si vous voulez apprendre l'allemand"), (72.75, 73.72, "de façon *facile* et *claire*,"),
       (74.00, 75.90, "rejoignez-nous chez *Lougha Online* !"), (76.48, 80.26, "Envie de commencer ? *Wir sehen uns bald im Unterricht* !")]
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for a, b, txt in CAP:
    ws = [(p, k) for x, k in toks(txt) for p in x.split()]
    ta, tb = sh(a), sh(b); L = sum(len(p) + 2 for p, _ in ws); acc = 0; out = []
    for p, k in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k)); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
E = dict(hello=1.0, name=3.05, exp=5.88, ligne=8.65, pres=9.05, best=11.5, ft=14.0, profs=15.6, intens=18.3, facile=18.7,
         lv=20.3, a1=23.0, b1=24.18, temps=25.5, moti=28.0, comp=29.6, lesen=31.0, hoeren=31.65, sprechen=32.35, schreiben=33.05,
         step=34.97, zero=36.2, exam=37.3, direct=39.43, zoom=40.6, rec=42.34, revoir=46.3, buch=49.0, plat=51.13, wort=53.6, ueb=55.0, res=56.0,
         carte=59.3, bookUp=49.45, book2=53.7, cardUp=58.85, groupe=62.25, indiv=64.8, solo=67.3, tout=68.9, facile2=72.9, lo=75.15, cta=76.6)
EV = {k: sh(v) for k, v in E.items()}; EV['speechEnd'] = SPEECH
FULL = [(EV['ft'] - .1, EV['ft'] + 1.7, 'ft'), (EV['direct'] - .15, EV['direct'] + 2.1, 'zoom'), (EV['indiv'] - .2, EV['indiv'] + 1.9, 'solo'), (SPEECH, DUR + 1, 'end')]
EV['full'] = FULL; EV['wipes'] = [x for f in FULL for x in f[:2] if x < DUR]
CUTS = [k[3] for k in KEEPS[1:]]

# ---------- camera: jump cuts get alternating framings (never tight), wide while she shows the book and the card ----------
FX, FY = 570, 690
LEVELS = [1.0, 1.09, 1.03, 1.13]
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def zoom_at(ts):
    i = seg(ts); k = KEEPS[i]; d = ts - k[3]
    base = 1.0 if 46.5 <= k[1] <= 70.5 else LEVELS[i % len(LEVELS)]
    return base * (1 + .025 * min(1, d / 5)) * (1 + .03 * (1 - ss(d / .25)))
EV['zoom_levels'] = [[k[3], 1.0 if 46.5 <= k[1] <= 70.5 else LEVELS[i % len(LEVELS)]] for i, k in enumerate(KEEPS)]
EV['fx'], EV['fy'] = FX, FY
json.dump(dict(caps=CAPS, ev=EV, cuts=CUTS, end=SPEECH, dur=DUR), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)
def place(img, z):
    if abs(z - 1) < 1e-4: return img
    tx, ty = FX * (1 - z), FY * (1 - z)
    tx = min(0, max(W - z * W, tx)); ty = min(0, max(H - z * H, ty))
    return cv2.warpAffine(img, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=cv2.INTER_LANCZOS4)

# ---------- audio: her voice + light sound design ----------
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
    elif kind == 'tick': x = np.sin(2 * np.pi * 1800 * t_) * env(n, .001, .012)
    elif kind == 'bell':
        n = int(1.2 * SR); t_ = np.arange(n) / SR; x = (np.sin(2 * np.pi * 1318 * t_) + .5 * np.sin(2 * np.pi * 2637 * t_) + .25 * np.sin(2 * np.pi * 3951 * t_)) * env(n, .002, .35) * .6
    elif kind == 'whoosh': return rd(os.path.join(HERE, 'music', 'zhhh.mp3'))
    return np.stack([x, x], 1).astype(np.float32)
SFX = [(t_, 'whoosh', .16, 0) for t_ in sorted(set([x for f in FULL for x in f[:2] if x < SPEECH] + [SPEECH + .05]))]
SFX += [(EV[k], 'pop', .24, f) for k, f in (('name', 560), ('exp', 620), ('ligne', 680), ('pres', 720), ('best', 600), ('profs', 640), ('intens', 600), ('facile', 700),
        ('a1', 560), ('b1', 680), ('temps', 600), ('moti', 700), ('lesen', 520), ('hoeren', 580), ('sprechen', 640), ('schreiben', 700),
        ('zero', 560), ('exam', 720), ('rec', 600), ('revoir', 660), ('buch', 560), ('plat', 620), ('wort', 600), ('ueb', 660), ('res', 720),
        ('carte', 600), ('groupe', 560), ('solo', 620), ('tout', 700), ('facile2', 640))]
SFX += [(EV['exp'] + i * .12, 'tick', .2, 0) for i in range(4)] + [(EV['best'], 'bell', .14, 0), (EV['exam'] + .1, 'bell', .14, 0), (EV['lo'], 'bell', .16, 0)]
SFX = []   # no sound effects (client request): her voice only
VOICE = 'highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.4:g=1.5,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=120:makeup=1.5'
def audio():
    L_ = int(DUR * SR); v = np.zeros((L_ + SR, 2), np.float32); f = int(.012 * SR); src = {c: rd(os.path.join(TD, c + '.mov')) for c, _, _ in CLIPS}
    for c, a, b, o in KEEPS:
        x = src[c][int(a * SR):int(b * SR)].copy(); r = np.linspace(0, 1, f)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
        i = int(o * SR); v[i:i + len(x)] += x
    wr(os.path.join(WD, 'v0.wav'), v[:L_])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'v0.wav'), '-af', VOICE, os.path.join(WD, 'v1.wav')], check=True)
    mix = rd(os.path.join(WD, 'v1.wav'))[:L_]; mix = np.vstack([mix, np.zeros((max(0, L_ - len(mix)), 2), np.float32)])
    for ts, kind, gain, f0 in SFX:
        x = sfx(kind, f0) * gain; i = int(ts * SR); j = min(L_, i + len(x)); mix[i:j] += x[:j - i]
    wr(os.path.join(WD, 'mix0.wav'), mix)
    g = -14.3 - lufs(os.path.join(WD, 'mix0.wav'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'mix0.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.79:level=false', '-ar', str(SR), os.path.join(WD, 'mix.wav')], check=True)

# ---------- overlay frames (Playwright 1080x1920, 4 workers) ----------
def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::4] for i in range(4)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx_l1.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

# ---------- picture: as filmed (SDR bt709), 16-bit working space ----------
SW = 'lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
DEC = f'scale=flags={SW}:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb48le'
def frames_src(only=None):
    last = None
    for c, a, b, o in KEEPS:
        n0, n1 = int(round(o * FPS)), int(round((o + b - a) * FPS)); n = n1 - n0
        if only is not None and not any(n0 <= k < n0 + n for k in only): continue
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', os.path.join(TD, c + '.mov'), '-frames:v', str(n), '-vf', DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        for j in range(n):
            buf = p.stdout.read(W * H * 6)
            if len(buf) == W * H * 6: last = np.frombuffer(buf, np.uint16).reshape(H, W, 3)
            yield n0 + j, last
        p.kill()
    for k in range(int(round(SPEECH * FPS)), N):
        if only is None or k in only: yield k, last
def full_at(ts):
    for a, b, kind in FULL:
        if a <= ts < b: return kind, a
    return None, 0
def hole(kind, ts, a):     # her live picture inside the Zoom insert (same motion as mg_l1.html)
    if kind == 'zoom':
        u = min(1, max(0, (ts - a) / .5)); c1 = 1.7; c3 = c1 + 1; e = 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
        return (90, int(470 + (1 - e) * 1400), 900, 1180)
def compose(k, img):
    ts = k / FPS
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.shape[2] == 3: return g[..., ::-1].astype(np.uint16) * 257
    kind, a = full_at(ts)
    if kind is not None:
        base = np.zeros((H, W, 3), np.uint16); hl = hole(kind, ts, a)
        if hl and img is not None:
            x, y, w, h = hl; cw = 1000; ch = int(cw * h / w); x0 = max(0, min(W - cw, FX - cw // 2)); y0 = max(0, min(H - ch, FY - int(ch * .35)))
            pic = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA); ya, yb = max(0, y), min(H, y + h)
            if yb > ya: base[ya:yb, x:x + w] = pic[ya - y:yb - y]
        img = base
    else:
        img = place(img, zoom_at(min(ts, SPEECH - .01)))
    if g is not None and g[..., 3].max() > 0:
        ys, xs = np.nonzero(g[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = g[y0:y1, x0:x1, 3:4].astype(np.float32) / 255; img = img.copy()
        img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + g[y0:y1, x0:x1, 2::-1].astype(np.float32) * 257 * al + .5).astype(np.uint16)
    return img
if __name__ == '__main__':
    print(f'{DUR:.2f}s, {N} frames, {len(KEEPS)} pieces')
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); od = os.path.join(PROJ, 'stills_l1'); os.makedirs(od, exist_ok=True)
        for k, img in frames_src(want):
            if k in want: cv2.imwrite(os.path.join(od, f'f{k / FPS:06.2f}.png'), (compose(k, img) >> 8).astype(np.uint8)[..., ::-1])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', FPS_S, '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', f'scale=flags={SW}:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p10le', '-c:v', 'libx265', '-preset', 'fast', '-crf', '16',
                            '-x265-params', 'log-level=error:colorprim=bt709:transfer=bt709:colormatrix=bt709:range=limited', '-tag:v', 'hvc1',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(4); batch = []
    def flush():
        for out in pool.map(lambda q: compose(*q), batch): enc.stdin.write(out.tobytes())
        batch.clear()
    for k, img in frames_src():
        if k >= N: break
        batch.append((k, img.copy() if img is not None else None))
        if len(batch) == 16: flush()
    flush(); enc.stdin.close(); enc.wait(); print('done', OUT)
