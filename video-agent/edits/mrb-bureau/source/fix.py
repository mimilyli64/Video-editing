# MRB - move the "bureau D'ÉTUDES" title from the top (over his head) to the middle, on the finished video.
# 1. erase the burned-in title: background rebuilt from a clean frame + a mosaic of every frame of the shot (camera pans),
#    aligned with ORB homographies; the screen-fixed HUD ("PRÉPARATION ___ 30%", corners) is put back from a clean frame.
# 2. overlay the new title (assets/title.mov, captured from title.html) in the middle of the frame.
#   python3 -I fix.py <in.mp4> <out.mp4> [--preview t1,t2]
import sys, subprocess, numpy as np, cv2, os
IN, OUT = sys.argv[1], sys.argv[2]; PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 720, 1280, 30
T0, T1 = 12.0, 14.8          # frames loaded for the fix
REF_T, SHOT_A, SHOT_B, TRANS_B = 12.27, 12.30, 14.40, 14.58   # clean frame, main shot span, blurred transition end
TITLE_IN, BAND = 12.45, (30, 268)
PREVIEW = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')] if '--preview' in sys.argv else None

def read_all(path, w, h, ch=3):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24' if ch == 3 else 'rgba', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, h, w, ch)
def load(t0, t1):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', IN, '-vf', f'trim=start={t0}:end={t1},setpts=PTS-STARTPTS', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3).copy()

F = load(T0, T1); n0 = int(round(T0 * FPS))
idx = lambda t: int(round(t * FPS)) - n0
ref = F[idx(REF_T)].copy(); later = F[idx(14.63)]
# ---- HUD mask: bright in both the clean frame and a frame of the next shot (different background, same HUD)
hud = np.zeros((H, W), np.uint8)
def detail(img):   # pixels standing out from their local background (thin white text / lines on a light wall)
    g = cv2.cvtColor(img[:170], cv2.COLOR_RGB2GRAY).astype(np.int16)
    return g - cv2.medianBlur(g.astype(np.uint8), 21).astype(np.int16)
hud[:170] = ((detail(ref) > 10) & (detail(later) > 10)).astype(np.uint8)
hud[:170] |= ((ref[:170].min(2) > 228) & (later[:170].min(2) > 228)).astype(np.uint8)
hud = cv2.dilate(hud, np.ones((3, 3), np.uint8))
plate = cv2.inpaint(ref, hud, 4, cv2.INPAINT_TELEA)

# ---- precise mask of the burned-in letters: they are fixed on screen while the background pans, so a pixel that stays
# bright cream over the whole shot is title (or plain bright wall, harmless to rebuild). His hair is never that bright.
TB = (6, 34, 716, 262)
x0, y0, x1, y1 = TB
stack = np.stack([F[i, :300].min(2) for i in range(idx(12.85), idx(14.35) + 1)])
minc = stack.min(0)
glyph = np.zeros((H, W), np.uint8); glyph[:300] = (minc > 212).astype(np.uint8)
glyph[:y0] = 0; glyph[y1:] = 0; glyph[:, :x0] = 0; glyph[:, x1:] = 0; glyph[hud > 0] = 0
glyph = cv2.morphologyEx(glyph, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
glyph = cv2.dilate(glyph, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
# soft drop shadow of the letters (offset down, wide blur): rebuilt as well
gb = cv2.GaussianBlur(glyph.astype(np.float32), (0, 0), 10); shadow = np.zeros_like(glyph)
shadow[6:] = (gb[:-6] > .04).astype(np.uint8); shadow |= cv2.dilate(glyph, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
shadow[285:] = 0
def title_mask(f):
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
    # letters still animating in: this frame's own bright pixels in the title box (+ their shadow)
    dyn = np.zeros((H, W), np.uint8); dyn[y0:y1, x0:x1] = (f[y0:y1, x0:x1].min(2) > 205)
    dyn[hud > 0] = 0; dyn = cv2.morphologyEx(dyn, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    db = cv2.GaussianBlur(dyn.astype(np.float32), (0, 0), 10); ds = np.zeros_like(dyn); ds[6:] = (db[:-6] > .04)
    ds |= cv2.dilate(dyn, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); ds[285:] = 0
    m = glyph | ((shadow | ds) & (g > 118)).astype(np.uint8); m[hud > 0] = 0
    return np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5) * 1.6, 0, 1)
def hair_zone(f):   # dark hair right under / around the letters: fill from the hair itself, not from the wall
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY); d = ((g < 135) & (np.arange(H)[:, None] > 150)).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))

orb = cv2.ORB_create(3000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
fmask = np.zeros((H, W), np.uint8); fmask[280:820, :300] = 255     # wall / desk / monitors left of him (static scene)
kr, dr = orb.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY), fmask)
def homog(f):   # frame -> ref coordinates (similarity: the original edit pans / zooms digitally)
    fm = np.zeros((H, W), np.uint8); fm[280:820, :420] = 255
    k, d = orb.detectAndCompute(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), fm)
    m = sorted(bf.match(d, dr), key=lambda x: x.distance)[:500]
    a = np.float32([k[x.queryIdx].pt for x in m]); b = np.float32([kr[x.trainIdx].pt for x in m])
    A, _ = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    return np.vstack([A, [0, 0, 1]])
HS = {i: homog(F[i]) for i in range(idx(SHOT_A), idx(SHOT_B) + 1)}
def fix_frame(t_i):
    f = F[t_i].astype(np.float32); t = (t_i + n0) / FPS
    if t_i in HS:
        fr = F[t_i]; M = title_mask(fr); Ai = np.linalg.inv(HS[t_i])
        back = cv2.warpPerspective(plate, Ai, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        # his head moves a little relative to the room: under the letters, use the clean frame shifted to follow the head
        r = (slice(262, 430), slice(260, 700))
        g1 = cv2.cvtColor(back, cv2.COLOR_RGB2GRAY)[r].astype(np.float32); g2 = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY)[r].astype(np.float32)
        (dx, dy), _ = cv2.phaseCorrelate(g1, g2)
        head = cv2.warpAffine(back, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        hz = cv2.GaussianBlur(hair_zone(fr).astype(np.float32), (0, 0), 6)[..., None]
        src = (back * (1 - hz) + head * hz).astype(np.uint8)
        # gradient-domain blend (seamlessClone) so the rebuilt wall matches the frame's exposure exactly at the edges
        mb = ((M > .02) * 255).astype(np.uint8); P = 24
        pad = lambda x: cv2.copyMakeBorder(x, P, P, P, P, cv2.BORDER_REFLECT)
        ys, xs = np.nonzero(mb); cx, cy = (xs.min() + xs.max()) // 2 + P, (ys.min() + ys.max()) // 2 + P
        out = cv2.seamlessClone(pad(src), pad(fr), pad(mb), (int(cx), int(cy)), cv2.NORMAL_CLONE)[P:-P, P:-P].astype(np.float32)
        f = f * (1 - M[..., None]) + out * M[..., None]
    elif SHOT_B < t <= TRANS_B:    # blurred transition into the next shot: plain wall
        M = title_mask(F[t_i]); M = np.maximum(M, cv2.GaussianBlur((M > .05).astype(np.float32), (0, 0), 4))[..., None]
        clean = cv2.GaussianBlur(F[idx(14.60)], (0, 0), 7).astype(np.float32); f = f * (1 - M) + clean * M
    else:
        return F[t_i]
    f[hud > 0] = ref[hud > 0]
    return np.clip(f, 0, 255).astype(np.uint8)

TITLE = read_all(os.path.join(PROJ, 'assets/title.mov'), W, H, 4)
def with_title(img, t):
    k = int(round((t - TITLE_IN) * FPS))
    if 0 <= k < len(TITLE):
        g = TITLE[k].astype(np.float32); a = g[..., 3:4] / 255
        img = (img.astype(np.float32) * (1 - a) + g[..., :3] * a).astype(np.uint8)
    return img

if PREVIEW:
    for t in PREVIEW:
        i = idx(t); im = with_title(fix_frame(i), t)
        cv2.imwrite(os.path.join(PROJ, 'stills', f'fix_{t:05.2f}.png'), np.concatenate([F[i], im], 1)[..., ::-1])
    sys.exit(0)

# ---- full pass: untouched frames go through as decoded, fixed ones replaced
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', OUT],
                       stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = n / FPS; i = n - n0
    if 0 <= i < len(F) and SHOT_A <= t <= TRANS_B + 1e-6: img = fix_frame(i)
    else: img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    enc.stdin.write(with_title(img, t).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('done', n, 'frames ->', OUT)
