# ONYX - HDR compositor. The footage stays in its original HDR signal (HLG, BT.2020, 10-bit): frames are decoded to RGB
# *without any colour conversion* (only the YUV->RGB matrix of the file itself), composited, and re-encoded with the same
# HLG / BT.2020 tags. Graphics (sRGB) are mapped to HLG reference white (75 % signal, BT.2408) so text looks like normal
# graphics on an HDR screen instead of glaring at peak brightness.
#   python3 -I comp.py <project dir> [--preview t1,t2,...]   (preview: writes SDR-approx PNGs for checking only)
import sys, os, json, subprocess, numpy as np, cv2
PROJ = sys.argv[1]; RAW = os.path.join(PROJ, '../../takes/onyx/raw')
TL = json.load(open(os.path.join(PROJ, 'source/timeline.json')))
W, H, FPS, DUR = 1080, 1920, 30, 33.0
PREVIEW = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')] if '--preview' in sys.argv else None

def sm(u): u = np.clip(u, 0, 1); return u * u * u * (u * (u * 6 - 15) + 10)

class Src:
    """Sequential reader of one clip segment, decoded straight to RGB48 at (w, h) cover-cropped, 30 fps."""
    def __init__(s, name, start, w=W, h=H, oy=0):
        s.name, s.start, s.w, s.h, s.p, s.n, s.last = name, start, w, h, None, -1, None
    def frame(s, k):  # k = frame index since the segment start
        if s.p is None:
            vf = (f"fps={FPS},scale={s.w}:{s.h}:force_original_aspect_ratio=increase:flags=lanczos:in_color_matrix=bt2020:in_range=tv:out_range=pc,"
                  f"crop={s.w}:{s.h},format=rgb48le")
            s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(s.start), '-i', os.path.join(RAW, s.name + '.mov'), '-vf', vf, '-f', 'rawvideo', '-'],
                                   stdout=subprocess.PIPE, bufsize=10 ** 8)
        while s.n < k:
            b = s.p.stdout.read(s.w * s.h * 6)
            if len(b) < s.w * s.h * 6: break          # end of clip: hold the last frame
            s.last = np.frombuffer(b, np.uint16).reshape(s.h, s.w, 3).astype(np.float32) / 65535; s.n += 1
        return s.last

def rand_access(name, start, t, w=W, h=H):   # preview mode: single frame
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos:in_color_matrix=bt2020:in_range=tv:out_range=pc,crop={w}:{h},format=rgb48le")
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start + t), '-i', os.path.join(RAW, name + '.mov'), '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint16)[:w * h * 3].reshape(h, w, 3).astype(np.float32) / 65535

# ---- segments: (key, clip, start-in-clip, w, h) ----
A0, A1 = TL['A']; B0, B1 = TL['B']; C0, C1 = TL['C']; D0, D1 = TL['D']; E0, E1 = TL['E']; F0, F1 = TL['F']; G0, G1 = TL['G']
H0, H1 = TL['H']; I0 = TL['I'][0]; S1 = TL['serp1']; S2 = TL['serp2']; beat = TL['beat']
PAN = 360
SEG = {
    'A': ('IMG_6514', 0.0, W, H, A0), 'B': ('IMG_6514', 6.2, W, H, B0),
    'C0': ('IMG_6516', 0.3, PAN, H + 120, C0), 'C1': ('IMG_6517', 0.0, PAN, H + 120, C0), 'C2': ('IMG_6518', 6.5, PAN, H + 120, C0),
    'D': ('IMG_6522', 1.5, W, H, D0), 'E': ('IMG_6523', 4.8, W, H, E0), 'F': ('IMG_6527', 2.0, W, H, F0),
    'H': ('IMG_6535', 4.0, W, H, H0), 'I': ('IMG_6529', 17.0, W, H, I0),
}
TILES = [  # clip, start, cx, cy, w, h, rot(deg), appear
    ('IMG_6528', 9.5, 290, 545, 416, 740, -4), ('IMG_6529', 0.8, 790, 505, 416, 740, 3),
    ('IMG_6534', 7.5, 300, 1330, 410, 728, 3), ('IMG_6535', 0.3, 790, 1360, 410, 728, -3),
    ('IMG_6527', 16.5, 540, 935, 500, 889, 0)]
for i, (c, st, cx, cy, w, h, r) in enumerate(TILES): SEG[f'T{i}'] = (c, st, w, h, G0 + i * beat)
srcs = {k: Src(c, st, w, h) for k, (c, st, w, h, t0) in SEG.items()}
def get(k, t):
    c, st, w, h, t0 = SEG[k]
    if PREVIEW is not None: return rand_access(c, st, max(0, t - t0), w, h)
    return srcs[k].frame(int(round((t - t0) * FPS)))

# ---- HLG mapping for graphics and drawn colours ----
M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
def hlg_oetf(E):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    return np.where(E <= 1 / 12, np.sqrt(3 * np.maximum(E, 0)), a * np.log(np.maximum(12 * E - b, 1e-6)) + c)
def srgb_to_hlg(rgb):  # rgb float 0..1 sRGB -> HLG BT.2020 signal, sRGB white -> 75 %
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    lin = lin @ M709_2020.T
    return hlg_oetf(0.2647 * np.clip(lin, 0, None)).astype(np.float32)
GOLD = srgb_to_hlg(np.array([[0xE3, 0xB8, 0x6A]], np.float32) / 255)[0]
BG = srgb_to_hlg(np.array([[0x0B, 0x08, 0x06]], np.float32) / 255)[0]

# ---- serpentine reveal map: for every pixel, the path parameter of its nearest point ----
P = np.array(TL['path'], np.float32); sw, sh = 270, 480
yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32); pts = np.stack([xx.ravel() * W / sw, yy.ravel() * H / sh], 1)
best = np.full(len(pts), 1e18, np.float32); par = np.zeros(len(pts), np.float32)
for j in range(0, len(P), 50):
    d = ((pts[:, None, :] - P[None, j:j + 50, :]) ** 2).sum(-1); k = d.argmin(1); dm = d[np.arange(len(pts)), k]
    upd = dm < best; best[upd] = dm[upd]; par[upd] = (j + k[upd]) / (len(P) - 1)
SERP = cv2.resize(par.reshape(sh, sw), (W, H), interpolation=cv2.INTER_LINEAR)
def serp_mask(t, a, b):
    p = sm((t - a) / (b - a)) * 1.08
    return np.clip((p - SERP) / 0.06, 0, 1)[..., None]

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
DIST = np.sqrt((XX - 540) ** 2 + (YY - 900) ** 2)
def ring_r(t):
    if t < A1: return 0 if t < .35 else (330 * sm((t - .35) / 1.0) if t < 3.05 else 330 + 1970 * sm((t - 3.05) / (A1 - 3.05)))
    if t >= I0: return 2300 - 1970 * sm((t - I0) / 1.0)
    return 2300
def circle(r): return np.clip(r - DIST + 1, 0, 1)[..., None]

def split_frame(t):
    out = np.empty((H, W, 3), np.float32); out[:] = BG
    xs = [0, 362, 724]
    for i in range(3):
        f = get(f'C{i}', t); u = (t - C0) / (C1 - C0)
        oy = int(60 + (60 if i % 2 else -60) * (u - .5) * 2)          # slow vertical parallax, alternating
        w = 356 if i < 2 else W - 724
        out[:, xs[i]:xs[i] + w] = f[oy:oy + H, (PAN - w) // 2:(PAN - w) // 2 + w]
    return out

def collage(t):
    out = np.empty((H, W, 3), np.float32); out[:] = BG
    for i, (c, st, cx, cy, w, h, rot) in enumerate(TILES):
        a = G0 + i * beat
        if t < a: continue
        p = sm((t - a) / .45); f = get(f'T{i}', t)
        bw = 10; tile = np.empty((h + 2 * bw, w + 2 * bw, 3), np.float32); tile[:] = GOLD; tile[bw:-bw, bw:-bw] = f
        s = .82 + .18 * p; drift = (t - a) * 6
        M = cv2.getRotationMatrix2D(((w + 2 * bw) / 2, (h + 2 * bw) / 2), -rot + (1 - p) * 6, s)
        M[0, 2] += cx - (w + 2 * bw) / 2; M[1, 2] += cy - (h + 2 * bw) / 2 - drift
        img = cv2.warpAffine(tile, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        msk = cv2.warpAffine(np.ones((h + 2 * bw, w + 2 * bw), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)[..., None] * p
        # soft shadow
        sh_ = cv2.GaussianBlur(cv2.warpAffine(np.ones((h + 2 * bw, w + 2 * bw), np.float32), M, (W, H)), (0, 0), 18)[..., None] * .55 * p
        out = out * (1 - sh_) + out * sh_ * 0.2
        out = out * (1 - msk) + img * msk
    return out

def scene(t):
    if t < A1:
        return get('A', t) * circle(ring_r(t)) + BG * (1 - circle(ring_r(t)))
    if t < S1[0]: return get('B', t)
    if t < S1[1]:
        m = serp_mask(t, *S1); return get('B', t) * (1 - m) + split_frame(t) * m
    if t < C1: return split_frame(t)
    if t < D1: return get('D', t)
    if t < E1: return get('E', t)
    if t < F1: return get('F', t)
    if t < S2[0]: return collage(t)
    if t < S2[1]:
        m = serp_mask(t, *S2); return collage(t) * (1 - m) + get('H', t) * m
    if t < I0: return get('H', t)
    v = get('I', t); fade = 1 - sm((t - 30.6) / .7)
    m = circle(ring_r(t)) * fade
    return v * m + BG * (1 - m)

# ---- graphics layer ----
gfx_path = os.path.join(PROJ, 'assets/gfx.mov')
def gfx_reader():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', gfx_path, '-vf', f'fps={FPS},format=rgba', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    while True:
        b = p.stdout.read(W * H * 4)
        if len(b) < W * H * 4: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 4)
def gfx_at(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', gfx_path, '-frames:v', '1', '-vf', 'format=rgba', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8)[:W * H * 4].reshape(H, W, 4)
def put_gfx(img, g):
    a = g[..., 3:4].astype(np.float32) / 255
    if a.max() == 0: return img
    rgb = srgb_to_hlg(g[..., :3].astype(np.float32) / 255)
    return img * (1 - a) + rgb * a

if PREVIEW is not None:   # SDR-approximate PNGs, for checking the layout only
    os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
    for t in PREVIEW:
        img = put_gfx(scene(t), gfx_at(t))
        small = cv2.resize(np.clip(img, 0, 1), (360, 640), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(PROJ, 'stills', f'p{t:05.2f}.png'), (small[..., ::-1] * 255).astype(np.uint8))   # HLG signal shown as-is (layout check only)
    sys.exit(0)

out = os.path.join(PROJ, 'output', 'onyx-master-hdr.mov')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', os.path.join(PROJ, 'assets/onyx-lounge.wav'),
                        '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt2020:in_color_matrix=bt2020,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'slow', '-crf', '14', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p10le',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-c:a', 'aac', '-b:a', '256k', '-af', f'afade=t=out:st={DUR - 1.4}:d=1.4', '-t', str(DUR), out], stdin=subprocess.PIPE)
G = gfx_reader()
for n in range(int(DUR * FPS)):
    t = n / FPS
    img = put_gfx(scene(t), next(G))
    enc.stdin.write((np.clip(img, 0, 1) * 65535).astype(np.uint16).tobytes())
    if n % 90 == 0: print(f'{t:5.1f}s', flush=True)
enc.stdin.close(); enc.wait(); print('done', out)
