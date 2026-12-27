# Lougha Online - Lina (German teacher) presentation, HORIZONTAL 1920x1080 (own take, own script), same look as the vertical.
# Lina vertical: New look "Lougha Kinetic": kinetic type on the wall above her,
# shape-layer callouts on the real book and card she holds, step/tile/counter graphics on the desk, active-word captions, short inserts.
# Take: video-agent/takes/new1/src.mov (iPhone HEVC SDR bt709, 1080x1920, 30 fps). Picture kept as filmed: no grade, same size, same frame rate.
# Cuts on pauses >= 0.25 s (0.16 s kept after / 0.10 s before speech: no word clipped). French captions, German words kept as she says them.
# python3 build_l1.py [--frames t1,t2,...]   (t = output seconds: stills only)
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'new1h')
WD = os.path.join(PROJ, 'assets_l1h'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Lina-Presentation-Horizontal.mp4')
W, H, SR = 1920, 1080, 48000
FPS_S = '30'; FPS = 30.0
CLIPS = [('src', 0.42, 70.05)]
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

# she speaks darija + German: French captions, her German words kept
# Arabic captions (her darija, Arabic script; brand, levels and German words kept in Latin)
CAP = [(0.48, 2.00, "*Hallo zusammen*! أنا *لينا*،"), (2.00, 4.74, "*أستاذة لغة ألمانية* في *Lougha Online*."),
       (5.15, 7.97, "عندي أكثر من *3 سنوات خبرة* في التدريس"), (7.97, 9.30, "*حضوري* *وأونلاين*."),
       (9.36, 11.00, "اليوم راني مع *Lougha Online*"), (11.06, 14.71, "باش نقريكم *بأفضل برنامج*، مخدوم مع *أساتذة ألمان*،"),
       (14.92, 18.30, "لتعلم اللغة بطريقة *جد سهلة* *ومكثفة*."), (18.36, 20.12, "رح تقراو *بدون توقف*،"),
       (20.23, 22.93, "باش ما يروحلكمش *الشغف* وما *تكرهوش*."),
       (23.00, 26.34, "رح يكون فيها *زوج مستويات* مع بعض:"), (26.40, 29.07, "*A1 + A2* ولا *B1 + B2*."),
       (29.10, 31.35, "ورح نخدمو على *المهارات الأربعة*:"), (31.47, 34.20, "*Lesen*، *Hören*، *Sprechen* و *Schreiben*."),
       (34.22, 37.72, "الدراسة رح تكون *مباشرة* على تطبيق *Zoom*،"), (37.72, 39.60, "والدروس رح تبقى *مسجلة*."),
       (39.68, 42.87, "وفي هاد الفورماسيون، رح يكون عندكم *Kursbuch*"), (42.87, 47.73, "فيه *Wortschatz*، *Übungen* *وملخص* *A1 – A2*."),
       (47.74, 51.49, "وأكيد، رح نحضرو *للامتحانات الرسمية*:"), (51.58, 53.35, "*Goethe*، *telc* و *ÖSD*."),
       (53.62, 55.50, "وأخيرا، رح تكون عندكم *هاد الكارت*"), (55.50, 57.94, "اللي تجيكم مع الكتاب."),
       (58.02, 61.02, "إلا حسيت بلي الغروب *فاتك*،"), (61.16, 66.40, "هاد البطاقة تسمحلك دير *حصة فردية* معايا."),
       (66.48, 70.00, "*يلا نبداو*! *Wir sehen uns bald im Unterricht*!")]
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for a, b, txt in CAP:
    ws0 = [(p, k) for x, k in toks(txt) for p in x.split()]; ws = []
    for p, k in ws0:
        if ws and re.fullmatch('[،,.:!?؟]+', p): ws[-1] = (ws[-1][0] + p,) + ws[-1][1:]; continue
        lat = not re.search('[\u0621-\u064A]', p)
        if lat and ws and ws[-1][2] and ws[-1][1] == k and not re.search('[،,.:!]$', ws[-1][0]): ws[-1] = (ws[-1][0] + ' ' + p, k, True)
        else: ws.append((p, k, lat))
    ta, tb = sh(a), sh(b); L = sum(len(w[0]) + 2 for w in ws); acc = 0; out = []
    for p, k, lat in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k, l=int(lat))); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
E = dict(hello=0.48, name=1.55, exp=6.0, pres=8.0, ligne=8.87, lo1=10.25, best=11.79, profs=13.54, facile=16.84, intens=17.56,
         nonstop=19.35, passion=21.48, lv=25.0, a1=26.5, b1=27.65, comp=30.12, lesen=31.47, hoeren=32.07, sprechen=32.6, schreiben=33.39,
         direct=35.92, rec=38.57, bookUp=41.45, buch=42.05, wort=43.48, ueb=44.57, res=45.46, exam=49.24, goethe=51.58, telc=52.51, osd=53.08,
         carte=55.52, cardUp=57.7, groupe=59.02, indiv=63.0, cta=66.48)
EV = {k: sh(v) for k, v in E.items()}; EV['speechEnd'] = SPEECH
FULL = [(EV['direct'] - .15, EV['direct'] + 2.0, 'zoom'), (EV['indiv'] - .1, EV['indiv'] + 1.8, 'solo'), (SPEECH, DUR + 1, 'end')]
EV['full'] = FULL; EV['wipes'] = [x for f in FULL for x in f[:2] if x < DUR]
CUTS = [k[3] for k in KEEPS[1:]]

# ---------- camera: jump cuts get alternating framings (never tight), wide while she shows the book and the card ----------
FX, FY = 960, 330
LEVELS = [1.0, 1.09, 1.03, 1.13]
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def zoom_at(ts):
    i = seg(ts); k = KEEPS[i]; d = ts - k[3]
    base = 1.0 if 40.5 <= k[1] <= 61.2 else LEVELS[i % len(LEVELS)]
    return base * (1 + .025 * min(1, d / 5)) * (1 + .03 * (1 - ss(d / .25)))
EV['zoom_levels'] = [[k[3], 1.0 if 40.5 <= k[1] <= 61.2 else LEVELS[i % len(LEVELS)]] for i, k in enumerate(KEEPS)]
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
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx_l1h.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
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
        return (330, int(230 + (1 - e) * 900), 1100, 620)
def compose(k, img):
    ts = k / FPS
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.shape[2] == 3: return g[..., ::-1].astype(np.uint16) * 257
    kind, a = full_at(ts)
    if kind is not None:
        base = np.zeros((H, W, 3), np.uint16); hl = hole(kind, ts, a)
        if hl and img is not None:
            x, y, w, h = hl; cw = 1500; ch = int(cw * h / w); x0 = max(0, min(W - cw, FX - cw // 2)); y0 = max(0, min(H - ch, FY - int(ch * .4)))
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
        overlay(want); od = os.path.join(PROJ, 'stills_l1h'); os.makedirs(od, exist_ok=True)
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
