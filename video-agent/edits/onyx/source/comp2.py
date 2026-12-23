# ONYX v2 - voice-led edit. HDR compositor: the footage stays in its original HLG / BT.2020 10-bit signal (no grade, no
# conversion besides the file's own YUV->RGB matrix); graphics and the iPhone photos (Display P3) are mapped to HLG
# reference white (75 %, BT.2408).
#   python3 -I comp2.py <proj> --gfx              writes source/gfx2.html (timeline injected)
#   python3 -I comp2.py <proj> --preview t1,t2    layout stills in stills/
#   python3 -I comp2.py <proj> --audio            builds assets/mix2.wav (clip voices + ducked music)
#   python3 -I comp2.py <proj>                    renders output/onyx2-master-hdr.mov
import sys, os, json, subprocess, numpy as np, cv2
PROJ = sys.argv[1]; RAW = os.path.join(PROJ, '../../takes/onyx/raw')
W, H, FPS, DUR = 1080, 1920, 30, 64.0
MODE = 'gfx' if '--gfx' in sys.argv else 'preview' if '--preview' in sys.argv else 'audio' if '--audio' in sys.argv else 'render'
PREVIEW = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')] if MODE == 'preview' else None

# ------------------------------------------------------------------ timeline (output seconds)
# key: clip, src-in, out-start, out-end, speed, zoom-from, zoom-to, zoom-centre-y
SH = {
    'A': ('IMG_6514', 0.30, 0.0, 7.0, 1, 1.00, 1.05, .45),    # phone call outside: "Oi amiga..."
    'B': ('IMG_6514', 7.30, 7.0, 10.6, 1.5, 1.04, 1.00, .5),  # she walks in (speed ramp)
    'C': ('IMG_6514', 12.70, 10.6, 18.8, 1, 1.00, 1.06, .5),  # under the ONYX sign: "...soirée latina"
    'D': ('IMG_6522', 1.0, 22.8, 25.3, 1, 1.00, 1.08, .3),    # the lit ONYX wall
    'E': ('IMG_6523', 2.2, 25.3, 29.1, 1, 1.00, 1.05, .45),   # waiting at the table
    'F': ('IMG_6527', 8.95, 29.1, 36.3, 1, 1.00, 1.06, .4),   # "Waouh ... Bonne santé ... Cheers"
    'G': ('IMG_6529', 0.2, 36.3, 39.6, 1, 1.00, 1.05, .4),    # cocktails arrive
    'H': ('IMG_6527', 20.2, 44.4, 48.7, 1, 1.03, 1.00, .4),   # "Ça va ? C'est très bon"
    'I': ('IMG_6535', 0.4, 48.7, 55.2, 1, 1.00, 1.05, .4),    # bar: "Voilà ma belle ! Merci ma belle !"
    'J': ('IMG_6534', 5.3, 55.2, 60.2, 1, 1.00, 1.05, .4),    # mojito -> ring closes
}
SPLIT = (18.2, 22.8); SERP1 = (18.2, 18.8)
PANELS = [('IMG_6516', 0.2, .5), ('IMG_6517', 0.0, .5), ('IMG_6518', 6.2, 1)]
COLL = (39.6, 45.0); SERP2 = (44.4, 45.0); STEP = .42
TILES = [  # source, start, cx, cy, w, h, rot
    ('IMG_6519', 0, 300, 560, 400, 600, -4),
    ('IMG_6529', 8.0, 790, 520, 400, 712, 3),
    ('IMG_6528', 16.2, 290, 1320, 400, 712, 3),
    ('IMG_6521', 0, 800, 1350, 400, 600, -3),
    ('IMG_6534', 5.5, 540, 940, 470, 836, 0)]
RING_OPEN, RING_CLOSE, END = (0.0, 1.35), (58.2, 59.2), 59.2
CAPS = [  # FR captions (Portuguese call translated, French lines as spoken)
    (0.05, 1.7, "Coucou ma belle,"), (1.78, 3.2, "je suis en plein centre de Luxembourg"), (3.2, 4.05, "et tu ne devineras jamais…"),
    (4.05, 5.88, "je viens de découvrir un endroit de folie,"), (5.88, 7.0, "qui s'appelle… ONYX."),
    (11.4, 12.8, "Et le meilleur dans tout ça,"), (12.8, 13.8, "c'est que vendredi,"), (13.8, 16.55, "on fait une soirée brésilienne ici…"),
    (16.7, 18.3, "Brésilienne ? Non… latine !"),
    (29.27, 31.2, "Waouh…"), (31.29, 31.85, "Merci !"), (31.89, 34.9, "Bonne santé !"), (35.03, 36.25, "Cheers !"),
    (44.76, 45.5, "Ça va ?"), (45.52, 47.8, "C'est très bon…"), (47.84, 48.65, "Très, très bon !"),
    (51.3, 52.2, "Voilà ma belle !"), (52.2, 53.5, "Merci ma belle !"), (54.3, 55.15, "Parfait.")]
AUDIO = [  # clip, src-in, out-start, out-end, gain, is-voice
    ('IMG_6514', 0.30, 0.0, 7.0, 1.0, 1), ('IMG_6514', 12.70, 10.6, 18.8, 1.0, 1), ('IMG_6527', 8.95, 29.1, 36.3, 1.0, 1),
    ('IMG_6529', 0.2, 36.3, 39.6, .45, 0), ('IMG_6527', 20.2, 44.4, 48.7, 1.0, 1), ('IMG_6535', 2.85, 51.15, 55.2, 1.0, 1),
    ('IMG_6534', 5.3, 55.2, 59.2, .4, 0)]
OLD = json.load(open(os.path.join(PROJ, 'source/timeline.json')))
TL = dict(SH={k: v[2:4] for k, v in SH.items()}, SPLIT=SPLIT, SERP1=SERP1, SERP2=SERP2, COLL=COLL, STEP=STEP,
          RING_OPEN=RING_OPEN, RING_CLOSE=RING_CLOSE, END=END, CAPS=CAPS, path=OLD['path'], DUR=DUR)

def sm(u): u = np.clip(u, 0, 1); return u * u * u * (u * (u * 6 - 15) + 10)

if MODE == 'gfx':
    tpl = open(os.path.join(PROJ, 'source/gfx2.tpl.html')).read()
    open(os.path.join(PROJ, 'source/gfx2.html'), 'w').write(tpl.replace('/*TL*/', json.dumps(TL)))
    print('gfx2.html written'); sys.exit(0)

# ------------------------------------------------------------------ audio: clip sound + latin lounge bed, ducked under voices
if MODE == 'audio':
    SR = 48000; n = int(DUR * SR); voice = np.zeros((n, 2)); duck = np.zeros(n)
    for c, si, a, b, g, isv in AUDIO:
        # IMG_6514 (the call): her voice isolated with DeepFilterNet3 (assets/IMG_6514-dn.wav = src 0.30 .. 20.90) - kids screaming removed
        dn = os.path.join(PROJ, 'assets', c + '-dn.wav'); src, off = (dn, si - 0.30) if os.path.exists(dn) else (os.path.join(RAW, c + '.mov'), si)
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(b - a), '-i', src, '-vn',
                                          '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).reshape(-1, 2) / 32768
        if isv:   # even out the voice segments (table talk is quieter than the phone call): each to about -20 LUFS, max +9 dB
            import wave as _w; tp = os.path.join(PROJ, 'assets/_seg.wav')
            with _w.open(tp, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
            st = subprocess.run(['ffmpeg', '-hide_banner', '-i', tp, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
            os.remove(tp); li = float(json.loads(st[st.rindex('{'):])['input_i']); g *= 10 ** (min(9, -20 - li) / 20)
        i = int(a * SR); x = x[:n - i].copy(); m = len(x); f = int(.12 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        voice[i:i + m] += x * g
        if isv: duck[i:i + m] = 1
    # normalise the voice/ambience track to about -16 LUFS on its own
    tmp = os.path.join(PROJ, 'assets/voice2.wav')
    import wave
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes())
    st = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    li = float(json.loads(st[st.rindex('{'):])['input_i']); voice *= 10 ** ((-16 - li) / 20)
    mus = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(PROJ, 'assets/onyx-latin.wav'), '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'],
                                       capture_output=True).stdout, np.int16).reshape(-1, 2)[:n] / 32768
    k = int(.35 * SR); dk = np.convolve(duck, np.ones(k) / k, 'same')               # smooth duck ramps
    g = (0.95 - 0.70 * dk)[:, None]                                                   # music ~ -11 dB under voices
    g[int(END * SR):] = 1.0
    mix = voice + mus[:n] * g
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={DUR - 1.6}:d=1.6', '-ar', str(SR),
                    os.path.join(PROJ, 'assets/mix2.wav')], check=True)
    os.remove(tmp); print('mix2.wav'); sys.exit(0)

# ------------------------------------------------------------------ video readers
class Src:
    """Sequential reader: clip from `start`, speed `sp`, decoded to RGB48 at (w, h) cover-cropped, 30 fps, no colour change."""
    def __init__(s, name, start, w=W, h=H, sp=1):
        s.name, s.start, s.w, s.h, s.sp, s.p, s.n, s.last = name, start, w, h, sp, None, -1, None
    def vf(s):
        return (f"setpts=(PTS-STARTPTS)/{s.sp},fps={FPS},scale={s.w}:{s.h}:force_original_aspect_ratio=increase:flags=lanczos:"
                f"in_color_matrix=bt2020:in_range=tv:out_range=pc,crop={s.w}:{s.h},format=rgb48le")
    def frame(s, k):
        if PREVIEW is not None:
            b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(s.start + max(0, k) / FPS * s.sp), '-i', os.path.join(RAW, s.name + '.mov'), '-frames:v', '1',
                                '-vf', s.vf(), '-f', 'rawvideo', '-'], capture_output=True).stdout
            return np.frombuffer(b, np.uint16)[:s.w * s.h * 3].reshape(s.h, s.w, 3).astype(np.float32) / 65535
        if s.p is None:
            s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(s.start), '-i', os.path.join(RAW, s.name + '.mov'), '-vf', s.vf(), '-f', 'rawvideo', '-'],
                                   stdout=subprocess.PIPE, bufsize=10 ** 8)
        while s.n < k:
            b = s.p.stdout.read(s.w * s.h * 6)
            if len(b) < s.w * s.h * 6: break
            s.last = np.frombuffer(b, np.uint16).reshape(s.h, s.w, 3).astype(np.float32) / 65535; s.n += 1
        if s.n >= k + 2 or s.last is None: pass
        return s.last
    def close(s):
        if s.p is not None: s.p.kill(); s.p = None

# HLG mapping for graphics, drawn colours and P3 photos
M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
MP3_2020 = np.array([[0.7539, 0.1986, 0.0476], [0.0457, 0.9418, 0.0125], [-0.0012, 0.0176, 0.9836]], np.float32)
def hlg_oetf(E):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    return np.where(E <= 1 / 12, np.sqrt(3 * np.maximum(E, 0)), a * np.log(np.maximum(12 * E - b, 1e-6)) + c)
def to_hlg(rgb, M=M709_2020):  # sRGB-curve RGB 0..1 -> HLG BT.2020, SDR white -> 75 %
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4) @ M.T
    return hlg_oetf(0.2647 * np.clip(lin, 0, None)).astype(np.float32)
GOLD = to_hlg(np.array([[0xE3, 0xB8, 0x6A]], np.float32) / 255)[0]
BG = to_hlg(np.array([[0x0B, 0x08, 0x06]], np.float32) / 255)[0]

class Photo:
    def __init__(s, name, w, h):
        im = cv2.imread(os.path.join(RAW, name + '.png'), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32) / 255
        ih, iw = im.shape[:2]; sc = max(w * 1.08 / iw, h * 1.08 / ih)
        im = cv2.resize(im, (int(iw * sc + .5), int(ih * sc + .5)), interpolation=cv2.INTER_AREA)
        s.im = to_hlg(im, MP3_2020); s.w, s.h = w, h
    def frame(s, k):   # slow drift inside the oversized photo
        u = min(1, k / (FPS * 6)); ih, iw = s.im.shape[:2]
        y = int((ih - s.h) * (0.2 + 0.6 * u)); x = (iw - s.w) // 2
        return s.im[y:y + s.h, x:x + s.w]
    def close(s): pass

srcs = {}
def get(key, t):
    """Frame of shot `key` at output time t (shots, panels and tiles share one reader each)."""
    if key not in srcs:
        if key in SH:
            c, si, a, b, sp = SH[key][:5]; srcs[key] = (Src(c, si, W, H, sp), a)
        elif key.startswith('P'):
            c, si, sp = PANELS[int(key[1])]; srcs[key] = (Src(c, si, 360, H + 120, sp), SPLIT[0])
        else:
            c, si, cx, cy, w, h, r = TILES[int(key[1])]; a = COLL[0] + int(key[1]) * STEP
            srcs[key] = (Photo(c, w, h) if c in ('IMG_6519', 'IMG_6520', 'IMG_6521') else Src(c, si, w, h), a)
    s, a = srcs[key]
    return s.frame(int(round((t - a) * FPS)))

def zoomed(img, z, cy=.5):
    if z <= 1.0005: return img
    M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shot(key, t):
    c, si, a, b, sp, z0, z1, cy = SH[key]
    return zoomed(get(key, t), z0 + (z1 - z0) * sm((t - a) / (b - a)), cy)

# serpentine reveal map
P = np.array(TL['path'], np.float32); sw, sh_ = 270, 480
yy, xx = np.mgrid[0:sh_, 0:sw].astype(np.float32); pts = np.stack([xx.ravel() * W / sw, yy.ravel() * H / sh_], 1)
best = np.full(len(pts), 1e18, np.float32); par = np.zeros(len(pts), np.float32)
for j in range(0, len(P), 50):
    d = ((pts[:, None, :] - P[None, j:j + 50, :]) ** 2).sum(-1); k = d.argmin(1); dm = d[np.arange(len(pts)), k]
    upd = dm < best; best[upd] = dm[upd]; par[upd] = (j + k[upd]) / (len(P) - 1)
SERP = cv2.resize(par.reshape(sh_, sw), (W, H), interpolation=cv2.INTER_LINEAR)
def serp_mask(t, a, b):
    return np.clip((sm((t - a) / (b - a)) * 1.08 - SERP) / 0.06, 0, 1)[..., None]

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
DIST = np.sqrt((XX - 540) ** 2 + (YY - 900) ** 2)
def ring_r(t):   # same formula in gfx2.tpl.html
    if t < RING_OPEN[1]: return 330 * sm((t - .05) / .55) if t < .7 else 330 + 1970 * sm((t - .7) / (RING_OPEN[1] - .7))
    if t >= RING_CLOSE[0]: return 2300 - 1970 * sm((t - RING_CLOSE[0]) / (RING_CLOSE[1] - RING_CLOSE[0]))
    return 2300
def circle(r): return np.clip(r - DIST + 1, 0, 1)[..., None]

def split_frame(t):
    out = np.empty((H, W, 3), np.float32); out[:] = BG; xs = [0, 362, 724]
    u = (t - SPLIT[0]) / (SPLIT[1] - SPLIT[0])
    for i in range(3):
        f = get(f'P{i}', t); oy = int(60 + (60 if i % 2 else -60) * (u - .5) * 2)
        w = 356
        out[:, xs[i]:xs[i] + w] = f[oy:oy + H, 2:2 + w]
    return out

def collage(t):
    out = np.empty((H, W, 3), np.float32); out[:] = BG
    for i, (c, st, cx, cy, w, h, rot) in enumerate(TILES):
        a = COLL[0] + i * STEP
        if t < a: continue
        p = sm((t - a) / .5); f = get(f'T{i}', t)
        bw = 8; tile = np.empty((h + 2 * bw, w + 2 * bw, 3), np.float32); tile[:] = GOLD; tile[bw:-bw, bw:-bw] = f
        s = .84 + .16 * p; drift = (t - a) * 7
        M = cv2.getRotationMatrix2D(((w + 2 * bw) / 2, (h + 2 * bw) / 2), -rot + (1 - p) * 7, s)
        M[0, 2] += cx - (w + 2 * bw) / 2; M[1, 2] += cy - (h + 2 * bw) / 2 - drift + (1 - p) * 60
        img = cv2.warpAffine(tile, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        one = np.ones((h + 2 * bw, w + 2 * bw), np.float32)
        msk = cv2.warpAffine(one, M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * p
        shd = cv2.GaussianBlur(cv2.warpAffine(one, M, (W, H)), (0, 0), 18)[..., None] * .55 * p
        out = out * (1 - shd * .8)
        out = out * (1 - msk) + img * msk
    return out

def scene(t):
    if t < SH['A'][3]:
        v = shot('A', t)
        if t < RING_OPEN[1]: m = circle(ring_r(t)); return v * m + BG * (1 - m)
        return v
    if t < SH['B'][3]: return shot('B', t)
    if t < SERP1[0]: return shot('C', t)
    if t < SERP1[1]: m = serp_mask(t, *SERP1); return shot('C', t) * (1 - m) + split_frame(t) * m
    if t < SPLIT[1]: return split_frame(t)
    for k in 'DEFG':
        if t < SH[k][3]: return shot(k, t)
    if t < SERP2[0]: return collage(t)
    if t < SERP2[1]: m = serp_mask(t, *SERP2); return collage(t) * (1 - m) + shot('H', t) * m
    for k in 'HI':
        if t < SH[k][3]: return shot(k, t)
    if t < SH['J'][3]:
        v = shot('J', t)
        if t < RING_CLOSE[0]: return v
        m = circle(ring_r(t)) * (1 - sm((t - (RING_CLOSE[1] + .1)) / .7)); return v * m + BG * (1 - m)
    out = np.empty((H, W, 3), np.float32); out[:] = BG; return out

# ------------------------------------------------------------------ graphics layer
gfx_path = os.path.join(PROJ, 'assets/gfx2.mov')
def gfx_reader():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', gfx_path, '-vf', f'fps={FPS},format=rgba', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    while True:
        b = p.stdout.read(W * H * 4)
        if len(b) < W * H * 4:
            while True: yield np.zeros((H, W, 4), np.uint8)
        yield np.frombuffer(b, np.uint8).reshape(H, W, 4)
def gfx_at(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', gfx_path, '-frames:v', '1', '-vf', 'format=rgba', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8)[:W * H * 4].reshape(H, W, 4) if len(b) >= W * H * 4 else np.zeros((H, W, 4), np.uint8)
def put_gfx(img, g):
    a = g[..., 3:4].astype(np.float32) / 255
    if a.max() == 0: return img
    return img * (1 - a) + to_hlg(g[..., :3].astype(np.float32) / 255) * a

if MODE == 'preview':
    os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
    for t in PREVIEW:
        srcs.clear()
        img = put_gfx(scene(t), gfx_at(t))
        small = cv2.resize(np.clip(img, 0, 1), (360, 640), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(PROJ, 'stills', f'v{t:05.2f}.png'), (small[..., ::-1] * 255).astype(np.uint8))
    sys.exit(0)

out = os.path.join(PROJ, 'output', 'onyx2-master-hdr.mov')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', os.path.join(PROJ, 'assets/mix2.wav'),
                        '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt2020:in_color_matrix=bt2020,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '14', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p10le',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), out], stdin=subprocess.PIPE)
G = gfx_reader(); done = set()
for n in range(int(DUR * FPS)):
    t = n / FPS
    img = put_gfx(scene(t), next(G))
    enc.stdin.write((np.clip(img, 0, 1) * 65535).astype(np.uint16).tobytes())
    for k, (s, a) in list(srcs.items()):      # free readers of finished shots
        end = SH[k][3] if k in SH else SPLIT[1] if k[0] == 'P' else COLL[1]
        if t > end + .1: s.close(); srcs.pop(k);
    if n % 150 == 0: print(f'{t:5.1f}s', flush=True)
enc.stdin.close(); enc.wait(); print('done', out)
