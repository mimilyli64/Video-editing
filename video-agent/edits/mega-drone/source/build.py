# MEGASTOCK - video 1 (shoes 5 EUR / kitchen / garden -75 %), drone hook, inserts, MEGASTOCK DA.
# HDR kept as filmed: HLG / BT.2020 10-bit sources decoded to RGB48 with their own matrix, no grade;
# SDR inserts, photos and graphics mapped sRGB -> HLG 75 %. Output HEVC HLG 1080x1920 30 fps.
#   python3 -I build.py audio | gfx | render | still <t> ...
import sys, os, json, subprocess, wave, numpy as np, cv2
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TK = os.path.join(PROJ, '../../takes/mega2'); WD = os.path.join(PROJ, 'assets'); OUT = os.path.join(PROJ, 'output')
os.makedirs(WD, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000

CLIPS = {'main': ('hlg', 'i3661/take.mov'), 'd196': ('hlg4k', 'd196/take.mov'), 'd197': ('hlg4k', 'd197/take.mov'),
         'd199': ('hlg4k', 'd199/take.mov'), 'd198': ('hlgv', 'd198/take.mov'),
         'i59': ('sdr', 'ins/IMG_3659.mp4'), 'i60': ('sdr', 'ins/IMG_3660.mp4'), 'i71': ('sdr', 'ins/IMG_3671.mp4'), 'i75': ('sdr', 'ins/IMG_3675.mp4'),
         'p5': ('photo', 'ins/p5.jpg'), 'p8': ('photo', 'ins/p8.jpg'), 'p9': ('photo', 'ins/p9.jpg'), 'p10': ('photo', 'ins/p10.jpg')}
# focus box of the sheet total on each photo (display coords of the 1500x1999 portrait view) - zoom target
PHOTO_BOX = {'p5': (1195, 885, 1325, 958), 'p10': (1025, 975, 1130, 1028), 'p8': (1050, 1055, 1150, 1112), 'p9': (1110, 1135, 1210, 1188)}

# ---- voice (spoken order). (clip, a, b) in source seconds; cuts sit in measured silences
VOICE = [('main', .65, 3.67), ('main', 3.93, 5.99), ('main', 6.27, 7.14),
         ('main', 7.14, 9.82), ('main', 10.52, 15.96), ('main', 16.26, 17.94), ('main', 18.70, 21.08), ('main', 23.62, 25.30),
         ('main', 30.30, 33.12), ('main', 44.62, 50.98), ('main', 55.80, 62.14),
         ('main', 66.95, 70.76), ('main', 73.98, 77.14), ('main', 77.38, 87.52),
         ('main', 87.82, 94.70), ('main', 95.20, 99.42), ('main', 99.68, 103.55), ('main', 103.86, 106.66),
         ('main', 106.94, 113.20), ('main', 113.52, 120.00), ('main', 120.25, 124.14),
         ('i75', .10, 7.10)]
SEG = []; t = 0.0
for c, a, b in VOICE: SEG.append((c, a, b, t, t + b - a)); t += b - a
VEND = t; ENDCARD = 3.6; DUR = VEND + ENDCARD
EV0 = SEG[-1][3]                       # start of the gift clip

def O(s, clip='main'):
    """source time of the main take -> output time (a time inside a cut snaps to the next kept piece)."""
    for c, a, b, o0, o1 in SEG:
        if c != clip: continue
        if s < a: return o0
        if s <= b: return o0 + s - a
    return VEND
HOOK = O(7.14)

# ---- picture: cutaways over the synced take. (o0, o1, clip, ss, speed, opts)
# speed ramps (opts v1): speed eases from sp to v1 across the shot; drone footage is 59.94 fps so slow parts stay smooth
CUT = [(0.0, 1.6, 'd199', 18.0, 1.2, {'v1': 4.5}), (1.6, 3.1, 'd198', .6, 1.8, {'v1': .6}),
       (3.1, 4.5, 'd196', 22.9, .7, {'v1': 3.0}), (4.5, HOOK, 'd198', 4.0, 3.0, {'v1': 4.5}),
       (O(10.52), O(12.86), 'i59', .2, 1, {}),
       (O(20.5), O(25.30), 'd199', 21.6, .75, {}),
       (O(30.30), O(33.12), 'i60', .3, 1, {}),
       (O(68.10), O(70.76), 'i71', 0.0, 1, {}),
       (O(89.05), O(91.52), 'p5', 0, 1, {}), (O(100.85), O(102.86), 'p10', 0, 1, {}),
       (O(107.70), O(110.62), 'p8', 0, 1, {}), (O(114.20), O(116.00), 'p9', 0, 1, {}),
       (O(121.45), O(124.14), 'd196', .8, 1.0, {}),
       (VEND, DUR, 'd199', 10.0, .6, {})]

def pieces():
    base = [(o0, o1, c, a, 1.0, {'sync': k}) for k, (c, a, b, o0, o1) in enumerate(SEG)]
    allp = base + [(o0, o1, c, ss, sp, dict(op, cut=k)) for k, (o0, o1, c, ss, sp, op) in enumerate(CUT)]
    bnd = sorted({round(x, 4) for p in allp for x in p[:2]})
    out = []
    for x0, x1 in zip(bnd, bnd[1:]):
        if x1 - x0 < 1e-3: continue
        m = (x0 + x1) / 2
        cs = [p for p in allp if 'cut' in p[5] and p[0] <= m < p[1]] or [p for p in allp if p[0] <= m < p[1]]
        if not cs: continue
        p = cs[-1]; key = ('cut', p[5]['cut']) if 'cut' in p[5] else ('sync', p[5]['sync'])
        if out and out[-1]['key'] == key and abs(out[-1]['o1'] - x0) < 1e-3: out[-1]['o1'] = x1; continue
        out.append(dict(key=key, o0=x0, o1=x1, clip=p[2], ss=p[3] + (x0 - p[0]) * p[4], sp=p[4], cut0=p[0], cut1=p[1], v1=p[5].get('v1')))
    return out
PIECES = pieces()

# ---- captions from whisper word times
FIX = {"vintov.": "Windhof.", "vintov,": "Windhof,", "vinto.": "Windhof.", "linux.": "inox.", "rues": "rue"}
KW = set('jamais vu megastock 10 palettes palette chaussures 5 euros attention complète samedi 19 9h industrie windhof tendance tailles blanc noir rater '
         'noël cadeaux cuisine inox imbattables jardinerie trentaine moins 75 % 500 € 125 400 100 600 150 boum vases pots fleurs cadeau sapin offrons'.split())
DROP = {18.84, 19.83, 19.89, 33.04, 62.22, 62.3, 20.49, 20.94, 21.13, 21.54, 21.99, 22.29, 23.94, 72.97, 73.8, 74.77, 74.84, 75.25, 75.61}
MANUAL = [(19.3, 19.95, '19'), (20.5, 20.66, 'à'), (20.68, 21.05, '9h'), (23.66, 23.8, 'à'), (23.8, 23.98, '6'), (23.98, 24.12, 'rue'), (24.12, 24.22, 'de'), (24.22, 24.7, "l'Industrie"), (24.72, 25.28, 'Windhof.'),
          (74.0, 74.3, 'Vous'), (74.3, 74.7, 'pourrez'), (74.7, 75.2, 'vérifier'), (75.2, 75.8, 'vous-même'), (75.95, 76.05, 'à'), (76.05, 76.2, 'des'), (76.2, 76.45, 'prix'), (76.45, 77.1, 'imbattables.')]
def words():
    ws = []
    for src, clip in (('i3661/w.json', 'main'), ('ins/IMG_3675.json', 'i75')):
        segs = [x for x in SEG if x[0] == clip]
        for s in json.load(open(os.path.join(TK, src)))['transcription']:
            w = s['text'].strip(); t0 = s['offsets']['from'] / 1000; t1 = max(s['offsets']['to'] / 1000, t0 + .05)
            if not w or w.startswith(('Sous-titrage', 'Société', 'Radio')) or round(t0, 2) in DROP: continue
            ov = [(min(t1, b) - max(t0, a), (c, a, b, o0, o1)) for c, a, b, o0, o1 in segs]
            best = max(ov, key=lambda q: q[0]) if ov else (0, None)
            if w in ('!', '?', '%', '€', '%.', '€.', '%,', '€,'):
                if ws and ws[-1][3] and best[0] > -0.3: ws[-1][2] += (' ' if w[0] in '!?%€' else '') + w
                continue
            if best[0] <= -.25: ws.append([0, 0, w, False]); continue
            c, a, b, o0, o1 = best[1]
            ws.append([o0 + min(max(t0, a), b - .05) - a, o0 + max(min(t1, b), min(max(t0, a), b - .05) + .05) - a, FIX.get(w.lower(), w), True])
    ws += [[O(a), O(b), w, True] for a, b, w in MANUAL]
    ws = [w[:3] for w in ws if w[3]]
    ws.sort(key=lambda w: w[0])
    for i in range(1, len(ws)):
        if ws[i][0] < ws[i - 1][0] + .04: ws[i][0] = ws[i - 1][0] + .04
    return ws
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')
def caps():
    ws = words(); out = []; cur = []
    def flush():
        if not cur: return
        txt = ' '.join(('<span class="k">%s</span>' % esc(w[2]) if w[2].lower().strip('.,!?') in KW or w[2].strip('.,!?€% ').isdigit() else esc(w[2])) for w in cur)
        out.append([cur[0][0], cur[-1][1], txt, cur[0][0] < HOOK - .05]); cur.clear()
    for i, w in enumerate(ws):
        hook = w[0] < HOOK - .05
        if cur and (w[0] - cur[-1][1] > .35 or (cur[0][0] < HOOK - .05) != hook): flush()
        cur.append(w); n = sum(len(x[2]) + 1 for x in cur)
        if w[2][-1] in '.,!?' or len(cur) >= (4 if hook else 3) or n > (20 if hook else 17): flush()
    flush()
    out[0][2] = "C'est du<br><span class=\"k\">jamais vu</span>"
    for i in range(len(out)):
        nxt = out[i + 1][0] if i + 1 < len(out) else VEND
        out[i][1] = min(max(out[i][1] + .25, out[i][0] + .5), nxt) if nxt - out[i][1] < .9 else out[i][1] + .3
    return out

# ---- labels (main-take source times) [in, out, row, colour, icon, text, y]
L = [(7.95, 12.86, 0, 'o', '📦', '10 palettes'), (8.94, 12.86, 1, 'b', '👟', 'Chaussures'),
     (14.0, 15.96, 0, 'o', '', 'Palette complète'),
     (18.70, 20.5, 0, 'b', '📅', 'Samedi 19'),
     (20.5, 25.30, 0, 'b', '📅', 'Samedi 19 · 9h'), (23.62, 25.30, 1, 'b', '📍', "6 rue de l'Industrie"), (24.55, 25.30, 2, 'o', '', 'Windhof'),
     (31.5, 33.12, 0, 'o', '🔥', 'Tendance'),
     (45.9, 50.98, 0, 'b', '📏', 'Toutes les tailles'), (47.29, 50.98, 1, 'b', '', 'Blanc · noir'), (49.7, 50.98, 2, 'r', '', 'À ne pas rater !'),
     (59.85, 62.14, 0, 'g', '🎁', 'Cadeaux de Noël'),
     (66.98, 70.75, 0, 'b', '🍳', 'Cuisine'), (69.8, 70.75, 1, 'o', '', 'Inox'), (76.2, 77.14, 0, 'r', '💥', 'Prix imbattables'),
     (79.3, 87.52, 0, 'g', '🌿', 'Jardinerie'), (82.6, 87.52, 1, 'b', '', '± 30 palettes'),
     (89.95, 94.70, 0, 'b', '', 'Valeur 500 €'), (97.6, 99.42, 0, 'o', '', 'Palette complète'),
     (101.83, 102.86, 0, 'b', '', 'Valeur 400 €'), (105.8, 106.66, 0, 'o', '📅', 'Ce samedi'),
     (108.68, 110.62, 0, 'b', '', 'Valeur 500 €'),
     (111.58, 113.20, 0, 'o', '', 'Vases'), (111.89, 113.20, 1, 'o', '', 'Pots'), (112.42, 113.20, 2, 'o', '', 'Fleurs'),
     (114.73, 116.0, 0, 'b', '', 'Valeur 600 €'),
     (121.5, 124.14, 0, 'b', '📍', "6 rue de l'Industrie"), (123.40, 124.14, 1, 'o', '', 'Windhof')]
ST = [(10.52, 12.86, '5 €'), (55.95, 58.6, '5 €'), (86.14, 87.52, '-75%'), (95.2, 99.42, '125 €'), (104.0, 106.66, '100 €'),
      (109.56, 110.70, '125 €'), (116.59, 118.06, '-75%'), (118.84, 120.0, '150 €')]
SG = [(12.98, 15.96, 'ATTEN-<br>TION !')]
def gfx_data():
    labs = [[O(a), O(b), r, c, i, x, None] for a, b, r, c, i, x in L]
    labs += [[EV0 + .3, VEND, 0, 'g', '🎁', 'Cadeau pour tout achat', 1560], [EV0 + 4.9, VEND, 1, 'g', '🎄', 'Sapin de Noël offert', 1664]]
    stars = [[O(a), O(b), x, 690, 820] for a, b, x in ST]
    signs = [[O(a), O(b), x, 60, 760] for a, b, x in SG]
    return dict(caps=caps(), labs=labs, stars=stars, signs=signs, end=VEND + .05)

# ---- audio
def rd(clip, a, b):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', os.path.join(TK, CLIPS[clip][1]), '-vn',
                                      '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; return x
def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(path):
    st = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(json.loads(st[st.rindex('{'):])['input_i'])
def audio():
    n = int(DUR * SR) + SR; v = np.zeros((n, 2), np.float32); fx = np.zeros((n, 2), np.float32); rng = np.random.default_rng(7)
    for c, a, b, o0, o1 in SEG:
        x = rd(c, a, b)
        if c == 'i75':   # phone-compressed clip: match the main take's level before the global gain
            x *= 10 ** ((lufs_arr(rd('main', 7.14, 25.3)) - lufs_arr(x)) / 20)
        i = int(o0 * SR); v[i:i + len(x)] += x[:n - i]
    tmp = os.path.join(WD, '_v.wav'); wr(tmp, v); v *= 10 ** ((-14.5 - lufs(tmp)) / 20)
    def put(sig, tt, g):
        i = int(tt * SR)
        if i < 0: sig = sig[-i:]; i = 0
        m = min(len(sig), n - i); fx[i:i + m] += (sig[:m, None] if sig.ndim == 1 else sig[:m]) * g
    def pop():
        k = int(.12 * SR); tt = np.arange(k) / SR; f = 900 * np.exp(-tt * 30) + 350
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 28)
    def whoosh(d=.35):
        k = int(d * SR); z = rng.standard_normal(k); e = np.sin(np.linspace(0, np.pi, k)) ** 2
        return np.convolve(z, np.ones(12) / 12, 'same') * e * 1.4
    def boom(dec=6):
        k = int(.7 * SR); tt = np.arange(k) / SR; return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(42 + 95 * np.exp(-tt * 25)) / SR) * np.exp(-tt * dec))
    def ding():
        k = int(.7 * SR); tt = np.arange(k) / SR
        return sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((1568, 1), (2093, .6), (3136, .3))) * np.exp(-tt * 6) * .5
    def riser(d):
        k = int(d * SR); z = rng.standard_normal(k); y = np.convolve(z, np.ones(6) / 6, 'same'); return y * np.linspace(0, 1, k) ** 2
    D = gfx_data()
    put(boom(3.5), 0.0, .55); put(whoosh(.5), 0.0, .18)
    for p in PIECES[1:]:
        if p['o0'] < VEND + .01 and ('cut' in p['key'][0] or p['o0'] <= HOOK + .01):
            put(whoosh(.32), p['o0'] - .16, .26 if p['o0'] <= HOOK + .01 else .2)
    put(riser(.9), HOOK - .9, .07); put(boom(5), HOOK, .4)
    for l in D['labs']: put(pop(), l[0], .17)
    for s in D['stars']: put(ding(), s[0], .18); put(boom(), s[0], .3)
    for s in D['signs']: put(boom(), s[0], .45)
    put(whoosh(.5), VEND - .2, .25); put(boom(3.5), VEND + .1, .35); put(ding(), VEND + .35, .2)
    mix = v + fx; e = int(DUR * SR); mix = mix[:e]
    fo = int(1.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
    wr(tmp, mix)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'alimiter=limit=0.79:level=false', '-ar', str(SR), os.path.join(WD, 'mix.wav')], check=True)
    os.remove(tmp); print('mix.wav', round(DUR, 2), 'LUFS', lufs(os.path.join(WD, 'mix.wav')))
def lufs_arr(x):
    p = os.path.join(WD, '_l.wav'); wr(p, x); r = lufs(p); os.remove(p); return r

# ---- colour helpers
M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
LIN8 = np.array([(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in np.arange(256) / 255], np.float32)
def hlg_oetf(E):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    return np.where(E <= 1 / 12, np.sqrt(3 * np.maximum(E, 0)), a * np.log(np.maximum(12 * E - b, 1e-6)) + c).astype(np.float32)
def to_hlg8(rgb8):          # uint8 sRGB -> float HLG (graphics white at 75 %)
    return hlg_oetf(0.2647 * np.clip(LIN8[rgb8] @ M709_2020.T, 0, None))
def to_hlgf(rgbf):
    lin = np.where(rgbf <= 0.04045, rgbf / 12.92, ((rgbf + 0.055) / 1.055) ** 2.4)
    return hlg_oetf(0.2647 * np.clip(lin @ M709_2020.T, 0, None))

# ---- picture readers (each yields float32 HLG frames, W x H)
def reader(p):
    kind, rel = CLIPS[p['clip']]; path = os.path.join(TK, rel); n = int(round(p['o1'] * FPS)) - int(round(p['o0'] * FPS))
    if kind == 'photo': yield from photo_frames(p, n); return
    if p.get('v1') is not None: yield from ramp_frames(p, n, path, kind); return
    dur = n / FPS * p['sp'] + .3
    sc = f'scale={W}:{H}:flags=lanczos'
    if kind == 'hlg4k': pre = f"crop=1216:2160:{(3840 - 1216) // 2 + p.get('cx', 0)}:0,"
    else: pre = ''
    if kind == 'sdr': vf = f"setpts=(PTS-STARTPTS)/{p['sp']},fps={FPS},{pre}{sc}:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"; bpp = 3; dt = np.uint8
    else: vf = f"setpts=(PTS-STARTPTS)/{p['sp']},fps={FPS},{pre}{sc}:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le"; bpp = 6; dt = np.uint16
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{p['ss']:.3f}", '-i', path, '-t', f'{dur:.3f}', '-vf', vf, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    last = None
    for k in range(n):
        b = pr.stdout.read(W * H * bpp)
        if len(b) == W * H * bpp:
            a = np.frombuffer(b, dt).reshape(H, W, 3)
            last = to_hlg8(a) if kind == 'sdr' else a.astype(np.float32) / 65535
        yield last
    pr.stdout.close(); pr.wait()

def ramp_frames(p, n, path, kind):
    d = n / FPS; v0, v1 = p['sp'], p['v1']; SF = 60000 / 1001
    def v(t): u = min(1, max(0, t / d)); return v0 + (v1 - v0) * u * u * (3 - 2 * u)
    st = [0.0]
    for k in range(1, n): st.append(st[-1] + (v((k - .5) / FPS)) / FPS)
    need = [int(round(x * SF)) for x in st]
    pre = f"crop=1216:2160:{(3840 - 1216) // 2}:0," if kind == 'hlg4k' else ''
    vf = f"{pre}scale={W}:{H}:flags=lanczos:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le"
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{p['ss']:.3f}", '-i', path, '-t', f'{st[-1] + .5:.3f}', '-vf', vf, '-f', 'rawvideo', '-'],
                          stdout=subprocess.PIPE, bufsize=10 ** 8)
    j = -1; cur = None
    for k in range(n):
        while j < need[k]:
            b = pr.stdout.read(W * H * 6)
            if len(b) < W * H * 6: break
            cur = b; j += 1
        yield np.frombuffer(cur, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535
    pr.stdout.close(); pr.wait()

ORANGE = to_hlg8(np.array([[[255, 122, 0]]], np.uint8))[0, 0]
def photo_frames(p, n):
    im = ImageOps.exif_transpose(Image.open(os.path.join(TK, CLIPS[p['clip']][1]))).convert('RGB')
    a = np.asarray(im); h0, w0 = a.shape[:2]; s = w0 / 1500
    img = to_hlg8(a)
    x0, y0, x1, y1 = [v * s for v in PHOTO_BOX[p['clip']]]; fx, fy = (x0 + x1) / 2, (y0 + y1) / 2
    def win(z):     # window height in photo px, centred toward the focus, clamped inside the photo
        hh = h0 / z; ww = hh * W / H; ww = min(ww, w0); hh = ww * H / W
        cx = min(max(fx, ww / 2), w0 - ww / 2); cy = min(max(fy, hh / 2), h0 - hh / 2); return cx, cy, ww, hh
    zt = 1.25
    for k in range(n):
        u = k / max(1, n - 1); e = u * u * (3 - 2 * u)
        z0 = h0 / (w0 * H / W) if w0 * H / W < h0 else 1
        z = z0 * (1 + (zt / z0 - 1) * e) if zt > z0 else z0
        cx, cy, ww, hh = win(z); sc = W / ww
        M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
        f = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        r = min(1, max(0, (u - .45) / .2))
        if r > 0:   # orange frame around the sheet total
            bx0, by0 = M @ np.float32([x0 - 18, y0 - 14, 1]); bx1, by1 = M @ np.float32([x1 + 18, y1 + 14, 1])
            ov = f.copy(); cv2.rectangle(ov, (int(bx0), int(by0)), (int(bx1), int(by1)), ORANGE.tolist(), 12, cv2.LINE_AA)
            f = f * (1 - r) + ov * r
        yield f

# ---- motion
def zoom(img, z, cx=W / 2, cy=H * .45):
    if abs(z - 1) < 1e-3: return img
    M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def zblur(img, z, s):
    acc = np.zeros_like(img)
    for i in range(5): acc += zoom(img, z * (1 + s * i / 4), W / 2, H / 2)
    return acc / 5

def frame_fx(pi, p, k, n, img):
    return img      # footage untouched: no zoom, no blur (quality as filmed)

def gfx(frames=None):
    d = gfx_data(); json.dump(d, open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)
    gd = os.path.join(WD, 'gfx'); os.makedirs(gd, exist_ok=True)
    idx = frames if frames is not None else list(range(int(round(DUR * FPS))))
    ch = [idx[i::4] for i in range(4)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in ch if c]
    for q in ps: q.wait()

FACE = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
def compose(k, img, qa=None):
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.shape[2] == 4:
        a = g[..., 3]
        if qa is not None and k % 6 == 0:
            gray = cv2.cvtColor((np.clip(img, 0, 1)[::2, ::2] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
            for (x, y, w, h) in FACE.detectMultiScale(gray, 1.15, 6, minSize=(40, 40)):
                cov = (a[2 * y:2 * (y + h), 2 * x:2 * (x + w)] > 128).mean()
                if cov > .08: qa.append((round(k / FPS, 2), int(2 * x), int(2 * y), int(2 * w), round(float(cov), 2)))
        ys, xs = np.nonzero(a)
        if len(ys):
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            al = a[y0:y1, x0:x1, None].astype(np.float32) / 255
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + to_hlg8(cv2.cvtColor(g[y0:y1, x0:x1, :3], cv2.COLOR_BGR2RGB)) * al
    return img

ENC = ['-c:v', 'libx265', '-preset', 'medium', '-crf', '16', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p10le',
       '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
       '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv']
TOYUV = 'scale=in_range=pc:out_range=tv:out_color_matrix=bt2020:in_color_matrix=bt2020,format=yuv420p10le'

def xfade_len(pi):
    """short dissolves: jump cuts inside the take, drone -> interior, gift clip -> end card. Cutaways stay hard cuts."""
    if pi == 0: return 0
    p, q = PIECES[pi], PIECES[pi - 1]
    if p['key'][0] == 'sync' and p['clip'] == 'main' and q['key'][0] == 'sync' and q['clip'] == 'main': return 5
    if abs(p['o0'] - HOOK) < .02: return 9
    if abs(p['o0'] - VEND) < .02: return 12
    return 0

def render(name, only=None):
    N = int(round(DUR * FPS)); out = os.path.join(OUT, name)
    enc = None
    if only is None:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', os.path.join(WD, 'mix.wav'), '-vf', TOYUV, *ENC, '-c:a', 'aac', '-b:a', '256k', '-t', f'{DUR:.3f}',
                                '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    qa = []; last = None; prev = None; prev_next = None
    for pi, p in enumerate(PIECES):
        prev = prev_next
        n0 = int(round(p['o0'] * FPS)); n1 = int(round(p['o1'] * FPS)); n = n1 - n0
        if only is not None and not any(n0 <= f < n1 for f in only): continue
        for k, img in enumerate(reader(p)):
            f = n0 + k
            if only is not None and f not in only: continue
            img = frame_fx(pi, p, k, n, img.copy())
            xf = xfade_len(pi)
            if xf and k < xf and prev is not None:
                u = (k + 1) / (xf + 1); u = u * u * (3 - 2 * u); img = prev * (1 - u) + img * u
            if k == n - 1: prev_next = img.copy()
            img = compose(f, img, qa)
            if only is not None:
                sd = cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
                cv2.imwrite(os.path.join(WD, f'still_{f:05d}.jpg'), sd); continue
            enc.stdin.write((np.clip(img, 0, 1) * 65535).astype(np.uint16).tobytes()); last = img
            if f % 300 == 0: print(f'{f / FPS:6.1f}s', flush=True)
    if enc: enc.stdin.close(); enc.wait(); print('done', out)
    json.dump(qa, open(os.path.join(WD, 'face_qa.json'), 'w')); print('face overlaps', len(qa), qa[:40])

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        print('DUR', round(DUR, 2), 'HOOK', round(HOOK, 2), 'VEND', round(VEND, 2))
        for p in PIECES: print(f"{p['o0']:7.2f} {p['o1']:7.2f} {p['clip']:5s} ss={p['ss']:7.2f} sp={p['sp']}")
        for c in caps(): print(f'{c[0]:6.2f} {c[1]:6.2f} {"H" if c[3] else " "} {c[2]}')
    elif cmd == 'audio': audio()
    elif cmd == 'gfx': gfx()
    elif cmd == 'still':
        fr = [int(round(float(x) * FPS)) for x in sys.argv[2:]]; gfx(fr); render('x', set(fr))
    elif cmd == 'render': render(sys.argv[2] if len(sys.argv) > 2 else 'MEGASTOCK-Video1-drone.mp4')
