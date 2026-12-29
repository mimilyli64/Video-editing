# Lougha Online - Meriem presentation, HORIZONTAL 1920x1080. Lougha Kinetic look, Arabic captions, voice only.
# Her horizontal takes (hNNNN, 4K HLG) + close-ups cut from her vertical takes (NNNN) for the lines she only filmed vertically.
# HLG kept exactly as filmed: no grade, no tonemap, no gradient.
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'meriem')
WD = os.path.join(PROJ, 'assets_m1h'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Meriem-Presentation-Horizontal.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, BW, BH, SR = 1920, 1080, 3840, 2160, 48000
FPS_S = '30'; FPS = 30.0
SP = [('4207', .63, 5.81), ('h4168', .59, 3.455), ('h4170', 1.255, 3.60), ('h4171', .75, 3.17), ('4215', .78, 4.88), ('h4175', 1.06, 4.81),
      ('4225', .75, 3.49), ('4228', .49, 3.59), ('4231', .48, 2.41), ('4233', .83, 3.18), ('h4185', 1.01, 4.31), ('h4187', 1.13, 4.13),
      ('4236', .64, 4.76), ('4238', .89, 3.15), ('h4194', .87, 4.16), ('h4197', 1.20, 3.78), ('h4198', .49, 3.26), ('h4200', .58, 2.81)]
CLIPS = [(c, max(0, a - .10), b + .16) for c, a, b in SP]
HORIZ = set()   # every passage now exists as a vertical take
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
def sh(c, s):
    for k, a, b, o in KEEPS:
        if k == c and s <= b + 1e-6: return round(o + max(0, s - a), 3)
def seg(ts):
    i = 0
    for j, q in enumerate(KEEPS):
        if ts >= q[3]: i = j
    return i
CUTS = [sh(c, i0) for c, i0, _ in CLIPS[1:]]

# Arabic captions (Algerian darija as she speaks it, Arabic script; brand, levels and German words kept in Latin)
CAP = [('4207', .63, 2.90, "مرحبا يا أحباب، أنا *مريم*،"), ('4207', 2.90, 5.81, "عندي *ماستر 2* في *اللغة الألمانية*."),
       ('h4168', .59, 1.95, "واليوم راني مع *Lougha Online*"), ('h4168', 1.95, 3.455, "في أقوى برنامج: *Fast Track*،"),
       ('h4170', 1.255, 3.60, "مطوّر بالتعاون مع *أساتذة ألمان*"), ('h4171', .75, 3.17, "لتعلم *الألمانية* بطريقة *سهلة* *ومكثفة*."),
       ('4215', .78, 2.60, "رح تقراو *زوج مستويات* بلا توقف:"), ('4215', 2.60, 4.88, "*A1 + A2* ولا *B1 + B2*،"),
       ('h4175', 1.06, 3.04, "بلا *انقطاع* وبلا *انتظار*،"), ('h4175', 3.38, 4.81, "باش نحافظو على *الموتيفاسيون* بين كل مستوى."),
       ('4225', .75, 3.49, "والبرنامج تاعنا مخدوم على بلاتفورم *100% تفاعلية*،"), ('4228', .49, 3.59, "ماشي كيما الستيل *الكلاسيكي*: *PDF*، أبيض وأسود."),
       ('4231', .48, 2.41, "رح *تعيشو* الدرس، ماشي غير تقراوه!"), ('4233', .83, 3.18, "والدراسة رح تكون *مباشرة* على *Zoom*،"),
       ('h4185', 1.01, 4.31, "وإذا غبتو، تقدرو *تعاودو تشوفو* الدروس."),
       ('h4187', 1.13, 2.62, "وزيد عندكم *كتاب تطبيقي*"), ('h4187', 2.91, 4.13, "يمشي مع *البلاتفورم* تاعنا."),
       ('4236', .64, 4.76, "تلقاو فيه *تمارين*، *أنشطة* *وملخصات* المستويات."),
       ('4238', .89, 3.15, "تسمحلكم ديرو *حصة فردية* معايا:"), ('h4194', .87, 4.16, "تستعملها إلا حسيت بلي *الغروب* تاعك *فاتك*."),
       ('h4197', 1.20, 3.78, "نقريك *وحدك* ونشرحلك واش *ما فهمتش*."), ('h4198', .49, 3.26, "نمشي معاك *خطوة بخطوة* حتى توصل *لأهدافك*."),
       ('h4200', .58, 2.81, "*تشرفت* بمعرفتكم!")]
CAP.sort(key=lambda x: [c for c, _, _ in CLIPS].index(x[0]) * 100 + x[1])
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for c, a, b, txt in CAP:
    ws0 = [(p, k) for x, k in toks(txt) for p in x.split()]; ws = []
    for p, k in ws0:
        if ws and re.fullmatch('[،,.:!?؟]+', p): ws[-1] = (ws[-1][0] + p,) + ws[-1][1:]; continue
        lat = not re.search('[\u0621-\u064A]', p)
        if lat and ws and ws[-1][2] and ws[-1][1] == k and not re.search('[،,.:!]$', ws[-1][0]): ws[-1] = (ws[-1][0] + ' ' + p, k, True)
        else: ws.append((p, k, lat))
    ta, tb = sh(c, a), sh(c, b); L = sum(len(w[0]) + 2 for w in ws); acc = 0; out = []
    for p, k, lat in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k, l=int(lat))); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
E = [('hello', '4207', .65), ('name', '4207', 1.75), ('exp', '4207', 3.10), ('cut1', 'h4168', .49), ('lo1', 'h4168', 1.30), ('best', 'h4168', 2.05),
     ('ft', 'h4168', 2.85), ('profs', 'h4170', 2.30), ('facile', 'h4171', 2.25), ('intens', 'h4171', 2.70), ('lv', '4215', 1.30), ('a1', '4215', 3.05),
     ('b1', '4215', 4.25), ('nonstop', 'h4175', 1.15), ('passion', 'h4175', 3.45), ('step', '4225', 2.55), ('classic', '4228', 1.20), ('live', '4231', .70),
     ('direct', '4233', 1.75), ('rec', 'h4185', 1.05), ('bookUp', 'h4187', 1.20), ('buch', 'h4187', 1.25), ('plat', 'h4187', 3.00), ('wort', '4236', 1.20),
     ('ueb', '4236', 2.30), ('res', '4236', 3.10), ('cardUp', '4238', .95), ('indiv', '4238', 2.10), ('groupe', 'h4194', 1.00), ('alone', 'h4197', 1.25),
     ('pas', 'h4198', .60), ('cta', 'h4200', .58)]
EV = {k: sh(c, s) for k, c, s in E}; EV['speechEnd'] = SPEECH
FULL = [(EV['ft'] - .1, EV['ft'] + 1.6, 'ft'), (EV['direct'] - .15, EV['direct'] + 1.7, 'zoom'), (EV['indiv'] - .15, EV['indiv'] + 1.7, 'solo'), (SPEECH, DUR + 1, 'end')]
EV['zoomS'] = FULL[1][0]
def ebk(u): u = min(1, max(0, u)); c1 = 1.7; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def hole(kind, ts, a):     # her live picture inside the Zoom insert (same motion as mg_m1h.html)
    if kind == 'zoom': return (330, int(230 + (1 - ebk((ts - a) / .5)) * 900), 1100, 620), 'wide'
WIPES = [x for f in FULL for x in f[:2] if x < DUR]
EV['full'] = FULL; EV['wipes'] = WIPES
EV['cuts'] = CUTS; EV['zoom_levels'] = []; EV['fx'], EV['fy'] = 1010, 290
json.dump(dict(caps=CAPS, ev=EV, cuts=CUTS, end=SPEECH, dur=DUR), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)

# ---------- camera: horizontal takes wide, close-ups from the vertical takes; a new framing at every cut, slow push ----------
FACE_H, FACE_V = (2020, 580), (1991, 764)    # her face in the 3840x2160 frame: horizontal take / close-up from a vertical take
VY = 1330                                    # close-up: 2160x1215 window of the vertical take, from y=1330
TX, TY = 1010, 300
def face(c): return FACE_H if c.startswith('h') else FACE_V
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def zoom_at(ts):
    i = seg(ts); k = KEEPS[i]; d = ts - k[3]
    base = 1.0 if k[0] in ('h4187', '4236', '4238') else ([1.0, 1.10, 1.04, 1.14] if k[0].startswith('h') else [1.0, 1.06])[i % (4 if k[0].startswith('h') else 2)]
    return base * (1 + .03 * min(1, d / 6)) * (1 + .04 * (1 - ss(d / .25)))
def place(img, z, c):
    fx, fy = face(c); s = W / BW * z; tx = TX - s * fx; ty = TY - s * fy
    tx = min(0, max(W - s * BW, tx)); ty = min(0, max(H - s * BH, ty))
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)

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

def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::6] for i in range(6)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx_m1h.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

SW = 'lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
DEC = f'scale={BW}:{BH}:flags={SW}:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le'
_l = np.arange(256) / 255.; _l = np.where(_l <= .04045, _l / 12.92, ((_l + .055) / 1.055) ** 2.4).astype(np.float32)
_M = np.array([[.6274, .3293, .0433], [.0691, .9195, .0114], [.0164, .0880, .8956]], np.float32)
def hlg(rgb8):
    e = np.clip(_l[rgb8] @ _M.T * .2651, 1e-6, 1)
    a, b, c = .17883277, .28466892, .55991073
    return np.where(e <= 1 / 12, np.sqrt(3 * e), a * np.log(np.maximum(12 * e - b, 1e-6)) + c) * 65535
def frames_src(only=None):
    last = None
    for c, a, b, o in KEEPS:
        n0, n1 = int(round(o * FPS)), int(round((o + b - a) * FPS)); n = n1 - n0
        if only is not None and not any(n0 <= k < n0 + n for k in only): continue
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', os.path.join(TD, c + '.mov'), '-frames:v', str(n), '-vf', DEC if c.startswith('h') else f'crop=2160:1215:0:{VY},' + DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        for j in range(n):
            buf = p.stdout.read(BW * BH * 6)
            if len(buf) == BW * BH * 6: last = np.frombuffer(buf, np.uint16).reshape(BH, BW, 3)
            yield n0 + j, last
        p.kill()
    for k in range(int(round(SPEECH * FPS)), N):
        if only is None or k in only: yield k, last
def full_at(ts):
    for a, b, kind in FULL:
        if a <= ts < b: return kind, a
    return None, 0
def compose(k, img):
    ts = k / FPS
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.shape[2] == 3: return (hlg(g[..., ::-1]) + .5).astype(np.uint16)   # fully opaque frame
    kind, a = full_at(ts)
    if kind is not None:                      # insert: her live picture only inside the insert's window
        base = np.zeros((H, W, 3), np.uint16); hl = hole(kind, ts, a)
        if hl and img is not None:
            (x, y, w, h), shape = hl
            fx, fy = face(KEEPS[seg(min(ts, SPEECH - .01))][0]); cw = 2900; ch = int(cw * h / w)
            y0 = max(0, min(BH - ch, fy - int(ch * .40))); x0 = max(0, min(BW - cw, fx - cw // 2)); crop = img[y0:y0 + ch, x0:x0 + cw]
            pic = cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA)
            ya, yb = max(0, y), min(H, y + h)
            if yb > ya: base[ya:yb, x:x + w] = pic[ya - y:yb - y]
        img = base
    else:
        img = place(img, zoom_at(min(ts, SPEECH - .01)), KEEPS[seg(min(ts, SPEECH - .01))][0])
    if g is not None and g[..., 3].max() > 0:
        ys, xs = np.nonzero(g[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = g[y0:y1, x0:x1, 3:4].astype(np.float32) / 255; img = img.copy()
        img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + hlg(g[y0:y1, x0:x1, 2::-1]) * al + .5).astype(np.uint16)
    return img
if __name__ == '__main__':
    print(f'{DUR:.2f}s, {N} frames, {len(KEEPS)} pieces', CUTS)
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills_m1h'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want and img is not None: cv2.imwrite(os.path.join(PROJ, 'stills_m1h', f'f{k / FPS:06.2f}.png'), (compose(k, img) >> 8).astype(np.uint8)[..., ::-1])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', FPS_S, '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', f'scale=flags={SW}:in_range=pc:out_color_matrix=bt2020:out_range=tv,format=yuv420p10le', '-c:v', 'libx265', '-preset', 'fast', '-crf', '14',
                            '-x265-params', 'log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited', '-tag:v', 'hvc1',
                            '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if k >= N: break
        enc.stdin.write(compose(k, img).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
