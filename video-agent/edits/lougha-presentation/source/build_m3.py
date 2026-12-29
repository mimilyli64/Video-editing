# Lougha Online - Meriem presentation, HORIZONTAL, from her new single take (takes/meriem3/src.mov, iPhone HEVC SDR bt709 1920x1080 30 fps).
# Same design as the approved vertical v2 (mg_m3.html = mg_m2 laid out for 16:9).
# Picture kept as filmed: no grade, no gradient, same size. Silences cut, her two slips removed (35.6-36.8 s, 66.0-67.7 s).
# New look: Almarai Arabic captions on a violet bar with a sliding gold word, kicker labels, lower-third name card, exam logos.
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'meriem3')
WD = os.path.join(PROJ, 'assets_m3'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Meriem-Presentation-Horizontal-v2.mp4')
W, H, SR = 1920, 1080, 48000
FPS_S = '30'; FPS = 30.0
CLIPS = [('src', 0.55, 35.56), ('src', 36.76, 65.99), ('src', 67.73, 101.40)]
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

CAP = [(0.72, 2.75, "مرحبا يا أحباب! أنا *مريم*،"), (2.75, 6.95, "عندي *Master 2* في اللغة والثقافة والحضارة الألمانية"),
       (6.95, 11.30, "وأكثر من *3 سنوات خبرة* في التدريس *أونلاين* *وحضوري*،"), (12.80, 15.05, "وفي التحضير *للامتحانات الرسمية* للألمانية:"),
       (15.05, 17.00, "*Goethe*، *ÖSD* و *telc*."), (18.80, 20.30, "واليوم راني مع *Lougha Online*"), (20.30, 22.00, "بأقوى برنامج: *Fast Track*،"),
       (23.08, 25.25, "مطوّر بالتعاون مع *أساتذة ألمان*"), (26.56, 29.00, "لتعلم اللغة بطريقة *سهلة* *ومكثفة*."),
       (30.35, 32.30, "رح تقراو *زوج مستويات* بلا توقف:"), (32.30, 35.40, "*A1 + A2* ولا *B1 + B2*،"),
       (36.96, 38.60, "بلا *انقطاع* ولا *انتظار*،"), (38.60, 40.50, "باش تحافظو على *الموتيفاسيون* بين كل مستوى."),
       (42.22, 44.50, "رح نخدمو على *4 مهارات*:"), (44.50, 47.20, "*القراءة*، *الاستماع*، *الكتابة* *والتعبير*."),
       (48.74, 51.50, "والبرنامج تاعنا على *بلاتفورم تفاعلية 100%*،"), (53.15, 56.30, "ماشي كيما الطريقة *الكلاسيكية*: *PDF* أبيض وأسود."),
       (57.42, 59.70, "رح *تعيشو* الدرس، ماشي غير تقراوه!"), (61.13, 63.55, "والدراسة رح تكون *مباشرة* على *Zoom*،"),
       (64.61, 65.83, "مع *تسجيل الحصص*،"), (67.83, 69.86, "باش إذا غبتو ولا حبيتو تعاودو،"), (70.05, 71.45, "تقدرو *تعاودو تشوفوهم*."),
       (72.75, 74.60, "ورح يكون عندكم *كتاب تطبيقي*"), (74.60, 76.55, "يمشي مع *البلاتفورم* تاعنا،"),
       (77.97, 82.15, "فيه *تمارين*، *أنشطة* *وملخصات* المستويين."), (82.99, 85.70, "وأخيراً، رح تكون عندكم *هاد الكارت* اللي تجيكم مع الكتاب،"),
       (86.44, 88.75, "تسمحلكم ديرو *حصة فردية* معايا:"), (89.54, 92.55, "نقريك *وحدك* ونشرحلك كامل *النقاط* اللي ما فهمتهاش،"),
       (92.95, 95.90, "نمشي معاكم *خطوة بخطوة* حتى تحققو *الهدف* تاعكم."), (97.77, 99.90, "*تشرفت* بمعرفتكم،"), (100.21, 101.27, "*وإلى اللقاء*!")]
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for a, b_, txt in CAP:
    ltr = not re.search('[\u0621-\u064A]', txt)
    ws0 = [(p, k) for x, k in toks(txt) for p in x.split()]; ws = []
    for p, k in ws0:
        if ws and re.fullmatch('[،,.:!?؟]+', p): ws[-1] = (ws[-1][0] + p,) + ws[-1][1:]; continue
        lat = not re.search('[\u0621-\u064A]', p)
        if not ltr and lat and ws and ws[-1][2]: ws[-1] = (ws[-1][0] + ' ' + p, max(k, ws[-1][1]), True)   # a French run inside darija stays one block, in order
        else: ws.append((p, k, lat))
    ta, tb = sh(a), sh(b_); L = sum(len(w[0]) + 2 for w in ws); acc = 0; out = []
    for p, k, lat in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k, l=int(lat))); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out, ltr=int(ltr)))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
E = dict(hello=0.75, name=2.05, ms=3.35, exp=7.55, ligne=10.15, pres=10.65, exam=13.0, goethe=15.1, osd=16.05, telc=16.5,
         best=20.25, ft=21.15, profs=23.75, intens=27.75, facile=28.35, lv=31.25, a1=32.45, b1=34.05, temps=37.05, moti=38.85,
         comp=42.6, lesen=44.55, hoeren=45.35, sprechen=45.7, schreiben=46.55, step=49.8, classic=53.8, live=57.5, direct=62.4,
         rec=64.75, revoir=70.05, buch=72.75, bookUp=72.85, plat=75.4, book2=77.95, wort=78.75, ueb=79.65, res=80.6, carte=84.0,
         cardUp=84.0, indiv=87.4, solo=89.6, tout=90.6, facile2=93.25, lo=97.75, cta=97.75, bis=100.25)
EV = {k: sh(v) for k, v in E.items()}; EV['speechEnd'] = SPEECH
FULL = [(EV['ft'] - .1, EV['ft'] + 1.6, 'ft'), (EV['direct'] - .15, EV['direct'] + 1.8, 'zoom'), (EV['indiv'] - .2, EV['indiv'] + 1.8, 'solo'), (SPEECH, DUR + 1, 'end')]
EV['full'] = FULL; EV['wipes'] = [x for f in FULL for x in f[:2] if x < DUR]
CUTS = [k[3] for k in KEEPS[1:]]

# ---------- camera: jump cuts get alternating framings (never tight), wide while she shows the book and the card ----------
FX, FY = 1000, 420
LEVELS = [1.0, 1.07, 1.03, 1.09]
BOOK = lambda src: 72.0 <= src <= 86.0
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
# quick punch-ins on the key words (not while she holds the book or the card)
PUNCH = [EV[k] for k in ('ms', 'exp', 'goethe', 'best', 'profs', 'intens', 'a1', 'b1', 'temps', 'moti', 'comp', 'step', 'classic', 'live', 'rec', 'revoir', 'tout', 'facile2', 'bis')]
def punch(ts):
    p = 1.0
    for e in PUNCH:
        x = ts - e
        if -.05 < x < 1.1: p *= 1 + .055 * (ss((x + .05) / .14) if x < .09 else 1 - ss((x - .09) / 1.0))
    return p
def zoom_at(ts):
    i = seg(ts); k = KEEPS[i]; d = ts - k[3]
    if BOOK(k[1]): return 1.0 * (1 + .015 * min(1, d / 5))
    base = LEVELS[i % len(LEVELS)]
    return min(1.16, base * (1 + .03 * min(1, d / 4)) * (1 + .045 * (1 - ss(d / .22))) * punch(ts))
EV['zoom_levels'] = [[k[3], 1.0 if BOOK(k[1]) else LEVELS[i % len(LEVELS)]] for i, k in enumerate(KEEPS)]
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
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx_m3.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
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
        x, y, w, h = 90, int(470 + (1 - e) * 1400), 900, 1180      # vertical design coords -> 16:9 layer (x+1166, scale .5625)
        return (int(round((1166 + x) * .5625)), int(round(y * .5625)), int(round(w * .5625)), int(round(h * .5625)))
def compose(k, img):
    ts = k / FPS
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.shape[2] == 3: return g[..., ::-1].astype(np.uint16) * 257
    kind, a = full_at(ts)
    if kind is not None:
        base = np.zeros((H, W, 3), np.uint16); hl = hole(kind, ts, a)
        if hl and img is not None:
            x, y, w, h = hl; ch = 1000; cw = int(ch * w / h); x0 = max(0, min(W - cw, FX - cw // 2)); y0 = max(0, min(H - ch, 40))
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
        overlay(want); od = os.path.join(PROJ, 'stills_m3'); os.makedirs(od, exist_ok=True)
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
