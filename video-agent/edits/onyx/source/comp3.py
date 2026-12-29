# ONYX v3 - "after effects" cut: teaser hook, zoom-punch / push transitions with gold flashes, freeze frame with ONYX
# behind her, VENDREDI behind her (BiRefNet masks), speed ramp, kinetic captions, gold dust, SFX.
# Footage stays in its original HLG / BT.2020 10-bit signal (no grade); graphics + P3 photos mapped to HLG ref white.
#   python3 -I comp3.py <proj> --gfx | --preview t1,t2 | --audio | (render)
import sys, os, json, subprocess, wave, numpy as np, cv2
PROJ = sys.argv[1]; RAW = os.path.join(PROJ, '../../takes/onyx/raw'); MASKS = os.path.join(PROJ, '.cache/masks')
W, H, FPS = 1080, 1920, 30
MODE = 'gfx' if '--gfx' in sys.argv else 'preview' if '--preview' in sys.argv else 'audio' if '--audio' in sys.argv else 'render'
PREVIEW = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')] if MODE == 'preview' else None
O = 3.5   # shift of everything after the freeze vs v2

def sm(u): u = np.clip(u, 0, 1); return u * u * u * (u * (u * 6 - 15) + 10)

# ------------------------------------------------------------------ timeline
# key: clip, src-in, out-start, out-end, speed (or 'ramp'), zoom-from, zoom-to, zoom-centre-y
SH = {
    'h1': ('IMG_6529', 8.6, 0.00, 0.54, 1, 1.12, 1.00, .5),     # HOOK: the clink
    'h2': ('IMG_6516', 0.3, 0.54, 1.07, .5, 1.00, 1.08, .3),    # garnish, slow motion
    'h3': ('IMG_6522', 2.0, 1.07, 1.61, 1, 1.15, 1.02, .3),     # the lit ONYX wall
    'h4': ('IMG_6534', 6.0, 1.61, 2.14, 1, 1.00, 1.08, .35),    # her sip
    'h5': ('IMG_6527', 8.9, 2.14, 3.20, 1, 1.06, 1.00, .4),     # "Waouh"
    'A': ('IMG_6514', 0.30, 3.20, 9.90, 1, 1.00, 1.05, .45),    # the call outside
    'B': ('IMG_6514', 7.00, 10.90, 14.10, 'ramp', 1.04, 1.00, .5),  # she walks in: fast -> slow
    'C': ('IMG_6514', 12.70, 14.10, 22.30, 1, 1.00, 1.05, .5),  # under the sign
    'D': ('IMG_6522', 1.0, 22.8 + O, 25.3 + O, 1, 1.00, 1.08, .3),
    'E': ('IMG_6523', 2.2, 25.3 + O, 29.1 + O, 1, 1.00, 1.05, .45),
    'F': ('IMG_6527', 8.95, 29.1 + O, 36.3 + O, 1, 1.00, 1.06, .4),
    'G': ('IMG_6529', 0.2, 36.3 + O, 39.6 + O, 1, 1.00, 1.05, .4),
    'H': ('IMG_6527', 20.2, 44.4 + O, 48.7 + O, 1, 1.03, 1.00, .4),
    'I': ('IMG_6535', 0.4, 48.7 + O, 55.2 + O, 1, 1.00, 1.05, .4),
    'J': ('IMG_6534', 5.3, 55.2 + O, 60.2 + O, 1, 1.00, 1.05, .4),
}
FREEZE = ('IMG_6514', 7.00, 9.90, 10.90)
RAMP_SPAN = 5.7
SPLIT = (18.2 + O, 22.8 + O); SERP1 = (18.2 + O, 18.8 + O)
PANELS = [('IMG_6516', 0.2, .5), ('IMG_6517', 0.0, .5), ('IMG_6518', 6.2, 1)]
COLL = (39.6 + O, 45.0 + O); SERP2 = (44.4 + O, 45.0 + O); STEP = .42
TILES = [('IMG_6519', 0, 300, 560, 400, 600, -4), ('IMG_6529', 8.0, 790, 520, 400, 712, 3), ('IMG_6528', 16.2, 290, 1320, 400, 712, 3),
         ('IMG_6521', 0, 800, 1350, 400, 600, -3), ('IMG_6534', 5.5, 540, 940, 470, 836, 0)]
RING_CLOSE, END, DUR = (58.2 + O, 59.2 + O), 59.2 + O, 64.0 + O
# transitions at cuts: punch = zoom punch + gold flash, push = next shot pushes the previous one up, flash = flash only
TRANS = [(0.54, 'punch'), (1.07, 'punch'), (1.61, 'punch'), (2.14, 'punch'), (3.20, 'flash'), (9.90, 'flash'),
         (10.90, 'punch'), (14.10, 'push'), (SH['D'][2], 'punch'), (SH['E'][2], 'push'), (SH['F'][2], 'punch'),
         (SH['G'][2], 'push'), (COLL[0], 'punch'), (SH['I'][2], 'push'), (SH['J'][2], 'punch')]
BACK = [(9.90, 10.90, 'Z'), (12.85 + O, 18.35 + O, 'C')]   # windows where text sits BEHIND her
CAPS = [(2.36, 3.15, "Waouh…"),
        (3.25, 4.9, "Coucou ma belle,"), (4.98, 6.4, "je suis en plein centre de Luxembourg"), (6.4, 7.25, "et tu ne devineras jamais…"),
        (7.25, 9.08, "je viens de découvrir un endroit de folie,"), (9.08, 9.9, "qui s'appelle…"),
        (11.4 + O, 12.8 + O, "Et le meilleur dans tout ça,"), (12.8 + O, 13.8 + O, "c'est que vendredi,"), (13.8 + O, 16.55 + O, "on fait une soirée brésilienne ici…"),
        (16.7 + O, 18.3 + O, "Brésilienne ? Non… latine !"),
        (29.27 + O, 31.2 + O, "Waouh…"), (31.29 + O, 31.85 + O, "Merci !"), (31.89 + O, 34.9 + O, "Bonne santé !"), (35.03 + O, 36.25 + O, "Cheers !"),
        (44.76 + O, 45.5 + O, "Ça va ?"), (45.52 + O, 47.8 + O, "C'est très bon…"), (47.84 + O, 48.65 + O, "Très, très bon !"),
        (51.3 + O, 52.2 + O, "Voilà ma belle !"), (52.2 + O, 53.5 + O, "Merci ma belle !"), (54.3 + O, 55.15 + O, "Parfait.")]
AUDIO = [  # clip, src-in, out-start, out-end, gain, is-voice
    ('IMG_6527', 8.95, 2.14, 3.20, 1.0, 1), ('IMG_6514', 0.30, 3.20, 10.55, 1.0, 1), ('IMG_6514', 12.70, 14.10, 22.30, 1.0, 1),
    ('IMG_6527', 8.95, 29.1 + O, 36.3 + O, 1.0, 1), ('IMG_6529', 0.2, 36.3 + O, 39.6 + O, .45, 0), ('IMG_6527', 20.2, 44.4 + O, 48.7 + O, 1.0, 1),
    ('IMG_6535', 2.85, 51.15 + O, 55.2 + O, 1.0, 1), ('IMG_6534', 5.3, 55.2 + O, 59.2 + O, .4, 0)]
OLD = json.load(open(os.path.join(PROJ, 'source/timeline.json')))
TL = dict(SH={k: v[2:4] for k, v in SH.items()}, FREEZE=FREEZE[2:], SPLIT=SPLIT, SERP1=SERP1, SERP2=SERP2, COLL=COLL, STEP=STEP, O=O,
          RING_CLOSE=RING_CLOSE, END=END, CAPS=CAPS, TRANS=TRANS, path=OLD['path'], DUR=DUR)

if MODE == 'gfx':
    tpl = open(os.path.join(PROJ, 'source/gfx3.tpl.html')).read()
    for layer in ('front', 'back'):
        open(os.path.join(PROJ, f'source/gfx3-{layer}.html'), 'w').write(tpl.replace('/*TL*/', json.dumps(TL)).replace('/*LAYER*/', f"'{layer}'"))
    print('gfx3 written'); sys.exit(0)

# ------------------------------------------------------------------ audio
def wav_write(p, x, sr=48000):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
def lufs(x, sr=48000):
    p = os.path.join(PROJ, 'assets/_tmp.wav'); wav_write(p, x, sr)
    st = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(p); return float(json.loads(st[st.rindex('{'):])['input_i'])

if MODE == 'audio':
    SR = 48000; n = int(DUR * SR); voice = np.zeros((n, 2)); duck = np.zeros(n); rng = np.random.default_rng(3)
    for c, si, a, b, g, isv in AUDIO:
        dn = os.path.join(PROJ, 'assets', c + '-dn.wav')     # IMG_6514: her voice isolated (DeepFilterNet3), no kids screaming
        src, off = (dn, si - 0.30) if os.path.exists(dn) else (os.path.join(RAW, c + '.mov'), si)
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(b - a), '-i', src, '-vn', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'],
                                         capture_output=True).stdout, np.int16).reshape(-1, 2) / 32768
        if isv: g *= 10 ** (min(9, -20 - lufs(x)) / 20)
        i = int(a * SR); x = x[:n - i].copy(); m = len(x); f = int(.08 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        voice[i:i + m] += x * g
        if isv: duck[i:i + m] = 1
    voice *= 10 ** ((-16 - lufs(voice)) / 20)
    # ---- sound design
    def env(nn, a, d): t = np.arange(nn) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    def bp(x, lo, hi):
        X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); X[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(X, len(x))
    def whoosh(d=.42, up=True):
        nn = int(d * SR); x = rng.standard_normal(nn); t = np.arange(nn) / nn
        y = np.zeros(nn)
        for k in range(8):   # moving band = sweep
            seg = slice(k * nn // 8, (k + 1) * nn // 8); c = 500 * 2 ** ((k if up else 7 - k) * .45)
            y[seg] = bp(x, c * .6, c * 1.6)[seg]
        return y * np.sin(np.pi * t) ** 1.5 * 1.6
    def impact():
        nn = int(1.1 * SR); t = np.arange(nn) / SR
        boom = np.sin(2 * np.pi * np.cumsum(45 + 60 * np.exp(-t * 18)) / SR) * env(nn, .002, .35)
        return boom + bp(rng.standard_normal(nn), 200, 4000) * env(nn, .001, .05) * .5
    def shimmer(d=.9):
        nn = int(d * SR); t = np.arange(nn) / SR; y = np.zeros(nn)
        for f in (2093, 2637, 3136, 4186, 5274):
            y += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(9, 15) * t))
        return y / 5 * env(nn, .03, .35)
    def shutter():
        nn = int(.18 * SR); c = bp(rng.standard_normal(nn), 1500, 9000) * env(nn, .0005, .008)
        y = c.copy(); k = int(.07 * SR); y[k:] += c[:-k] * .8; return y
    def riser(d=1.0):
        nn = int(d * SR); t = np.arange(nn) / nn; x = rng.standard_normal(nn)
        return (bp(x, 2000, 9000) * t ** 2 * .6 + np.sin(2 * np.pi * np.cumsum(300 + 900 * t ** 2) / SR) * t ** 2 * .15)
    sfx = np.zeros((n, 2))
    def put(sig, t, g, pan=0):
        i = int(t * SR); j = min(n, i + len(sig))
        if 0 <= i < n: sfx[i:j, 0] += sig[:j - i] * g * (1 - pan) ; sfx[i:j, 1] += sig[:j - i] * g * (1 + pan)
    put(impact(), 0.0, .9)
    for t, k in TRANS:
        if k == 'punch': put(whoosh(.3), t - .22, .22, rng.uniform(-.3, .3)); put(impact(), t, .35)
        elif k == 'push': put(whoosh(.45, False), t - .25, .28)
        elif k == 'flash': put(shimmer(.7), t - .05, .25)
    put(riser(1.0), 2.15, .22); put(impact(), 3.2, .45)
    put(shutter(), 9.9, .5); put(impact(), 9.9, .5); put(shimmer(1.0), 9.95, .3)
    for t in (12.85 + O, 17.15 + O, SPLIT[0] + 1.2, COLL[0] + .3, END + .25): put(shimmer(.9), t, .22)
    for t in (SERP1[0], SERP2[0]): put(whoosh(.6), t, .25)
    put(impact(), END, .5)
    mus = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(PROJ, 'assets/onyx-latin-v2.wav'), '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'],
                                       capture_output=True).stdout, np.int16).reshape(-1, 2)[:n] / 32768
    k = int(.3 * SR); dk = np.convolve(duck, np.ones(k) / k, 'same')
    g = (0.95 - 0.70 * dk)[:, None]; g[int(END * SR):] = 1.0
    NOMUS = '--nomusic' in sys.argv     # version for CapCut: her voice + sound effects, no music
    mix = voice + (0 if NOMUS else mus * g * 1.45) + sfx * .55
    tmp = os.path.join(PROJ, 'assets/_mix.wav'); wav_write(tmp, mix)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={DUR - 1.6}:d=1.6', '-ar', str(SR),
                    os.path.join(PROJ, 'assets/mix3-nomusic.wav' if NOMUS else 'assets/mix3.wav')], check=True)
    os.remove(tmp); print('done audio'); sys.exit(0)

# ------------------------------------------------------------------ video readers
_fps = {}
def native_fps(c):
    if c not in _fps:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', os.path.join(RAW, c + '.mov')],
                           capture_output=True, text=True).stdout.strip().split(',')[0].split('\n')[0]; a, b = r.split('/'); _fps[c] = float(a) / float(b)
    return _fps[c]
def vf(w, h):
    return (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos:in_color_matrix=bt2020:in_range=tv:out_range=pc,crop={w}:{h},format=rgb48le")
def grab(c, t, w=W, h=H):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', os.path.join(RAW, c + '.mov'), '-frames:v', '1', '-vf', vf(w, h), '-f', 'rawvideo', '-'],
                       capture_output=True).stdout
    return np.frombuffer(b, np.uint16)[:w * h * 3].reshape(h, w, 3).astype(np.float32) / 65535

class Src:
    """Sequential reader at the clip's native frame rate; frame(src_time) returns the frame shown at that source time."""
    def __init__(s, name, start, w=W, h=H):
        s.name, s.start, s.w, s.h, s.p, s.n, s.last, s.fps = name, start, w, h, None, -1, None, native_fps(name)
    def frame(s, ts):
        if PREVIEW is not None: return grab(s.name, max(s.start, ts), s.w, s.h)
        if s.p is None:
            s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(s.start), '-i', os.path.join(RAW, s.name + '.mov'), '-vf', vf(s.w, s.h), '-f', 'rawvideo', '-'],
                                   stdout=subprocess.PIPE, bufsize=10 ** 8)
        k = int(max(0, ts - s.start) * s.fps + 1e-6)
        while s.n < k or s.last is None:
            b = s.p.stdout.read(s.w * s.h * 6)
            if len(b) < s.w * s.h * 6:
                if s.last is None: s.last = np.zeros((s.h, s.w, 3), np.float32)
                break
            s.last = np.frombuffer(b, np.uint16).reshape(s.h, s.w, 3).astype(np.float32) / 65535; s.n += 1
        return s.last
    def close(s):
        if s.p is not None: s.p.kill(); s.p = None

M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
MP3_2020 = np.array([[0.7539, 0.1986, 0.0476], [0.0457, 0.9418, 0.0125], [-0.0012, 0.0176, 0.9836]], np.float32)
def hlg_oetf(E):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    return np.where(E <= 1 / 12, np.sqrt(3 * np.maximum(E, 0)), a * np.log(np.maximum(12 * E - b, 1e-6)) + c)
def to_hlg(rgb, M=M709_2020):
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4) @ M.T
    return hlg_oetf(0.2647 * np.clip(lin, 0, None)).astype(np.float32)
GOLD = to_hlg(np.array([[0xE3, 0xB8, 0x6A]], np.float32) / 255)[0]
BG = to_hlg(np.array([[0x0B, 0x08, 0x06]], np.float32) / 255)[0]
FLASH = to_hlg(np.array([[0xFF, 0xF1, 0xD6]], np.float32) / 255)[0]

class Photo:
    def __init__(s, name, w, h):
        im = cv2.imread(os.path.join(RAW, name + '.png'), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32) / 255
        ih, iw = im.shape[:2]; sc = max(w * 1.08 / iw, h * 1.08 / ih)
        s.im = to_hlg(cv2.resize(im, (int(iw * sc + .5), int(ih * sc + .5)), interpolation=cv2.INTER_AREA), MP3_2020); s.w, s.h = w, h
    def frame(s, u):
        ih, iw = s.im.shape[:2]; y = int((ih - s.h) * (0.2 + 0.6 * min(1, max(0, u) / 6))); x = (iw - s.w) // 2
        return s.im[y:y + s.h, x:x + s.w]
    def close(s): pass

srcs = {}
def reader(key):
    if key not in srcs:
        if key in SH: srcs[key] = Src(SH[key][0], SH[key][1])
        elif key[0] == 'P': c, si, sp = PANELS[int(key[1])]; srcs[key] = Src(c, si, 360, H + 120)
        else:
            c, si, cx, cy, w, h, r = TILES[int(key[1])]
            srcs[key] = Photo(c, w, h) if c in ('IMG_6519', 'IMG_6520', 'IMG_6521') else Src(c, si, w, h)
    return srcs[key]

def src_time(key, t):
    c, si, a, b, sp = SH[key][:5]
    if sp == 'ramp':   # fast start, settles into slow motion as she reaches the door
        u = np.clip((t - a) / (b - a), 0, 1); return si + RAMP_SPAN * (0.72 * (1 - (1 - u) ** 2.2) + 0.28 * u)
    return si + (t - a) * sp

def zoomed(img, z, cy=.5, dy=0.0):
    if abs(z - 1) < 5e-4 and dy == 0: return img
    M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * cy + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def punch_mult(t):
    """Extra zoom around 'punch' cuts: outgoing shot rushes in, incoming lands from a zoom."""
    m = 1.0
    for tc, k in TRANS:
        if k != 'punch': continue
        if tc - .16 <= t < tc: m *= 1 + .30 * sm((t - (tc - .16)) / .16) ** 2
        elif tc <= t < tc + .32: m *= 1 + .30 * (1 - sm((t - tc) / .32))
    return m

def shot(key, t):
    c, si, a, b, sp, z0, z1, cy = SH[key]
    z = (z0 + (z1 - z0) * sm((t - a) / (b - a))) * punch_mult(t)
    return zoomed(reader(key).frame(src_time(key, t)), z, cy), z, cy

# ---- masks (text behind her)
_mcache = {}
def mask_file(c, ts):
    f = os.path.join(MASKS, f'{c}_{ts:06.2f}.png')
    if f not in _mcache: _mcache[f] = cv2.imread(f, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255 if os.path.exists(f) else None
    return _mcache[f]
def mask_at(c, ts):
    a = np.floor(ts * 10 + 1e-6) / 10; b = a + .1; u = (ts - a) / .1
    ma, mb = mask_file(c, round(a, 2)), mask_file(c, round(b, 2))
    if ma is None: return mb
    if mb is None: return ma
    return ma * (1 - u) + mb * u

# serpentine reveal map
P = np.array(TL['path'], np.float32); sw, sh_ = 270, 480
yy, xx = np.mgrid[0:sh_, 0:sw].astype(np.float32); pts = np.stack([xx.ravel() * W / sw, yy.ravel() * H / sh_], 1)
best = np.full(len(pts), 1e18, np.float32); par = np.zeros(len(pts), np.float32)
for j in range(0, len(P), 50):
    d = ((pts[:, None, :] - P[None, j:j + 50, :]) ** 2).sum(-1); k = d.argmin(1); dm = d[np.arange(len(pts)), k]
    upd = dm < best; best[upd] = dm[upd]; par[upd] = (j + k[upd]) / (len(P) - 1)
SERP = cv2.resize(par.reshape(sh_, sw), (W, H), interpolation=cv2.INTER_LINEAR)
def serp_mask(t, a, b): return np.clip((sm((t - a) / (b - a)) * 1.08 - SERP) / 0.06, 0, 1)[..., None]

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); DIST = np.sqrt((XX - 540) ** 2 + (YY - 900) ** 2)
def ring_r(t):
    if t >= RING_CLOSE[0]: return 2300 - 1970 * sm((t - RING_CLOSE[0]) / (RING_CLOSE[1] - RING_CLOSE[0]))
    return 2300
def circle(r): return np.clip(r - DIST + 1, 0, 1)[..., None]

def split_frame(t):
    out = np.empty((H, W, 3), np.float32); out[:] = BG; xs = [0, 362, 724]
    u = (t - SPLIT[0]) / (SPLIT[1] - SPLIT[0])
    for i in range(3):
        c, si, sp = PANELS[i]; f = reader(f'P{i}').frame(si + (t - SPLIT[0]) * sp)
        oy = int(60 + (60 if i % 2 else -60) * (u - .5) * 2)
        p = sm((t - (SERP1[1] - .25 + i * .12)) / .45)                        # panels slide in, alternating directions
        sl = int((1 - p) * H * (1 if i % 2 else -1))
        col = f[oy:oy + H, 2:358]
        if sl > 0: out[sl:, xs[i]:xs[i] + 356] = col[:H - sl]
        elif sl < 0: out[:H + sl, xs[i]:xs[i] + 356] = col[-sl:]
        else: out[:, xs[i]:xs[i] + 356] = col
    return out

def collage(t):
    out = np.empty((H, W, 3), np.float32); out[:] = BG
    for i, (c, st, cx, cy, w, h, rot) in enumerate(TILES):
        a = COLL[0] + i * STEP
        if t < a: continue
        p = sm((t - a) / .45); src = reader(f'T{i}')
        f = src.frame(t - a) if isinstance(src, Photo) else src.frame(st + (t - a))
        bw = 8; tile = np.empty((h + 2 * bw, w + 2 * bw, 3), np.float32); tile[:] = GOLD; tile[bw:-bw, bw:-bw] = f
        s = (.5 + .5 * p) * (1 + .03 * (t - a)); drift = (t - a) * 7
        M = cv2.getRotationMatrix2D(((w + 2 * bw) / 2, (h + 2 * bw) / 2), -rot + (1 - p) * (25 if i % 2 else -25), s)
        M[0, 2] += cx - (w + 2 * bw) / 2 + (1 - p) * (300 if cx > 540 else -300); M[1, 2] += cy - (h + 2 * bw) / 2 - drift
        img = cv2.warpAffine(tile, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        one = np.ones((h + 2 * bw, w + 2 * bw), np.float32)
        msk = cv2.warpAffine(one, M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * min(1, p * 1.5)
        shd = cv2.GaussianBlur(cv2.warpAffine(one, M, (W, H)), (0, 0), 18)[..., None] * .5 * p
        out = out * (1 - shd * .8); out = out * (1 - msk) + img * msk
    return out

ORDER = ['h1', 'h2', 'h3', 'h4', 'h5', 'A', 'Z', 'B', 'C', 'SPLIT', 'D', 'E', 'F', 'G', 'COLL', 'H', 'I', 'J', 'END']
_freeze = {}
def freeze_frame():
    if 'f' not in _freeze: _freeze['f'] = grab(FREEZE[0], FREEZE[1])
    return _freeze['f']
def seg_at(t):
    if t < 9.90: return next(k for k in ORDER[:6] if t < SH[k][3])
    if t < 10.90: return 'Z'
    if t < 14.10: return 'B'
    if t < SERP1[0]: return 'C'
    if t < SPLIT[1]: return 'SPLIT'
    for k in 'DEFG':
        if t < SH[k][3]: return k
    if t < SERP2[0]: return 'COLL'
    for k in 'HIJ':
        if t < SH[k][3]: return k
    return 'END'

def render_seg(k, t):
    """-> image, person mask (or None)"""
    if k in SH:
        img, z, cy = shot(k, t)
        m = None
        if k == 'C':
            mm = mask_at('IMG_6514', src_time('C', t))
            if mm is not None: m = zoomed(mm[..., None].repeat(3, 2), z, cy)[..., :1]
        return img, m
    if k == 'Z':
        u = (t - 9.90) / 1.0; z = 1.0 + .10 * sm(u) * (1 - .3 * u)
        img = zoomed(freeze_frame(), z, .55)
        mm = mask_file('IMG_6514', FREEZE[1]); m = zoomed(mm[..., None].repeat(3, 2), z, .55)[..., :1] if mm is not None else None
        return img, m
    if k == 'SPLIT':
        if t < SERP1[1]: mk = serp_mask(t, *SERP1); a, _ = render_seg('C', t); return a * (1 - mk) + split_frame(t) * mk, None
        return split_frame(t), None
    if k == 'COLL':
        if t >= SERP2[0]: mk = serp_mask(t, *SERP2); return collage(t) * (1 - mk) + shot('H', t)[0] * mk, None
        return collage(t), None
    out = np.empty((H, W, 3), np.float32); out[:] = BG; return out, None

def scene(t):
    k = seg_at(t)
    if k == 'J' and t >= RING_CLOSE[0]:
        v, _ = render_seg('J', t); m = circle(ring_r(t)) * (1 - sm((t - (RING_CLOSE[1] + .1)) / .7)); return v * m + BG * (1 - m), None
    if SERP2[0] <= t < SERP2[1]: return render_seg('COLL', t)
    # push transitions: the next shot slides up and pushes the previous one out
    for tc, kind in TRANS:
        if kind == 'push' and tc - .25 <= t < tc + .25:
            p = sm((t - (tc - .25)) / .5); prev = seg_at(tc - .02); nxt = seg_at(tc + .02)
            a, _ = render_seg(prev, t); b, mb = render_seg(nxt, t); off = int(p * H)
            out = np.empty_like(a); out[:H - off] = a[off:]; out[H - off:] = b[:off]
            return out, None
    return render_seg(k, t)

def flash_amt(t):
    f = 0.0
    for tc, k in TRANS:
        if k in ('punch', 'flash'):
            d = t - tc; pk = .55 if k == 'flash' else .32
            if -.05 <= d < .22: f = max(f, pk * (1 - d / .22) if d >= 0 else pk * (1 + d / .05))
    return f

# ------------------------------------------------------------------ graphics layers
def gfx_reader(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={FPS},format=rgba', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    while True:
        b = p.stdout.read(W * H * 4)
        if len(b) < W * H * 4:
            while True: yield np.zeros((H, W, 4), np.uint8)
        yield np.frombuffer(b, np.uint8).reshape(H, W, 4)
def gfx_at(path, t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', path, '-frames:v', '1', '-vf', 'format=rgba', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8)[:W * H * 4].reshape(H, W, 4) if len(b) >= W * H * 4 else np.zeros((H, W, 4), np.uint8)
def put_gfx(img, g):
    a = g[..., 3:4].astype(np.float32) / 255
    if a.max() == 0: return img
    return img * (1 - a) + to_hlg(g[..., :3].astype(np.float32) / 255) * a

def frame_at(t, gf, gb):
    img, m = scene(t)
    if any(a <= t < b for a, b, _ in BACK) and m is not None:
        img = put_gfx(img, gb) * (1 - m) + img * m        # text goes behind her
    else:
        img = put_gfx(img, gb)
    img = put_gfx(img, gf)
    f = flash_amt(t)
    if f > 0: img = img * (1 - f) + FLASH * f
    return img

GF, GB = os.path.join(PROJ, 'assets/gfx3-front.mov'), os.path.join(PROJ, 'assets/gfx3-back.mov')
if MODE == 'preview':
    os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
    for t in PREVIEW:
        img = frame_at(t, gfx_at(GF, t), gfx_at(GB, t))
        small = cv2.resize(np.clip(img, 0, 1), (360, 640), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(PROJ, 'stills', f'w{t:05.2f}.png'), (small[..., ::-1] * 255).astype(np.uint8))
    sys.exit(0)

out = os.path.join(PROJ, 'output', 'onyx3-master-hdr.mov')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', os.path.join(PROJ, 'assets/mix3.wav'),
                        '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt2020:in_color_matrix=bt2020,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '14', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p10le',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), out], stdin=subprocess.PIPE)
RF, RB = gfx_reader(GF), gfx_reader(GB)
LAST = {k: (SH[k][3] if k in SH else SPLIT[1] if k[0] == 'P' else COLL[1]) for k in list(SH) + ['P0', 'P1', 'P2', 'T0', 'T1', 'T2', 'T3', 'T4']}
LAST['C'] = SERP1[1]
for n in range(int(DUR * FPS)):
    t = n / FPS
    img = frame_at(t, next(RF), next(RB))
    enc.stdin.write((np.clip(img, 0, 1) * 65535).astype(np.uint16).tobytes())
    for k in list(srcs):
        if t > LAST[k] + .4: srcs.pop(k).close()
    if n % 150 == 0: print(f'{t:5.1f}s', flush=True)
enc.stdin.close(); enc.wait(); print('done', out)
