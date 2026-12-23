# Stabilise a finished edit (v3: anchored on the burned-in text pixels) whose whole picture (footage AND burned-in text) shakes at moments.
# The text should sit still on screen, so the shake is measured on the caption band (phase correlation, word changes rejected),
# accumulated per shot, smoothed, and the correction applied to the whole frame -> text steady, footage follows smoothly.
# Repeated frames are kept as in the edit (flow in-betweens ghosted on fast hands). Black tail and audio untouched.
#   python3 -I stab2.py <in> <out> [--end 22.4] [--sigma 5] [--zoom 1.03] [--preview]
import sys, subprocess, numpy as np, cv2
IN, OUT = sys.argv[1], sys.argv[2]
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
END = arg('--end', 22.4); SIG = arg('--sigma', 6.0); ZOOM = arg('--zoom', 1.03); W, H, FPS = 1080, 1920, 30
w2, h2 = W // 2, H // 2; NEND = int(round(END * FPS))
def frames(path, w, h, n=None):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    k = 0
    while n is None or k < n:
        b = p.stdout.read(w * h)
        if len(b) < w * h: break
        yield np.frombuffer(b, np.uint8).reshape(h, w).astype(np.float32); k += 1
    p.kill()
G = list(frames(IN, w2, h2, NEND)); N = len(G)
dup = np.zeros(N, bool); cut = np.zeros(N, bool)
for i in range(1, N):
    d = np.abs(G[i] - G[i - 1]).mean(); dup[i] = d < 0.6; cut[i] = d > 28
# per-frame similarity of the whole picture (ECC affine, half res), accumulated per shot; scale, rotation and position smoothed
def ecc(a, b):
    w = np.eye(2, 3, dtype=np.float32)
    try: _, w = cv2.findTransformECC(a / 255, b / 255, w, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), None, 5)
    except cv2.error: return None
    return np.vstack([w, [0, 0, 1]]).astype(np.float64)
# text pixels (yellow words, white words, the yellow button) in the lower band, from colour frames
Y0, Y1 = arg('--y0', 600), arg('--y1', 840)   # half-res rows of the text band (default ~1200-1680 full-res)
def colband(path, n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w2}:{h2},crop={w2}:{Y1-Y0}:0:{Y0}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    out = []
    for _ in range(n):
        bb = p.stdout.read(w2 * (Y1 - Y0) * 3)
        if len(bb) < w2 * (Y1 - Y0) * 3: break
        f = np.frombuffer(bb, np.uint8).reshape(Y1 - Y0, w2, 3).astype(np.int16)
        yel = (f[..., 0] > 200) & (f[..., 1] > 130) & (f[..., 1] < 210) & (f[..., 2] < 100)
        wht = f.min(2) > 225
        m = (yel | wht).astype(np.uint8)
        if '--thin' in sys.argv:   # drop big white/yellow blobs and their edges (helmet, sky), then keep only the caption line
            m &= ~cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, BIG), BIG)
            rs = np.convolve(m.sum(1).astype(float), np.ones(36), 'same'); r0 = int(np.argmax(rs))
            keep = np.zeros_like(m); keep[max(0, r0 - 22):r0 + 22] = 1; m &= keep
        out.append(m.astype(bool))
    p.kill(); return out
BIG = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)) if '--thin' in sys.argv else np.zeros((1, 1), np.uint8)
TM = colband(IN, N)
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
M = [np.eye(3)] * N; ok = np.zeros(N, bool)
for i in range(1, N):
    if dup[i] or cut[i]: continue
    a0, a1 = TM[i - 1].sum(), TM[i].sum()
    if a0 < 300 or abs(a1 - a0) > .12 * a0: continue          # no text, or a word appears/disappears
    mask = cv2.dilate(TM[i - 1].astype(np.uint8), K)
    w = np.eye(2, 3, dtype=np.float32)
    try: _, w = cv2.findTransformECC(G[i - 1][Y0:Y1] / 255, G[i][Y0:Y1] / 255, w, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-6), mask, 3)
    except cv2.error: continue
    T = np.vstack([w, [0, 0, 1]]).astype(np.float64)
    T = np.array([[1, 0, 0], [0, 1, Y0], [0, 0, 1]]) @ T @ np.array([[1, 0, 0], [0, 1, -Y0], [0, 0, 1]])   # band -> frame coords
    sx = np.sqrt(abs(np.linalg.det(T[:2, :2])))
    if abs(T[0, 2] + (T[0, 0] - 1) * 270) > 25 or abs(np.log(sx)) > .03: continue
    if np.hypot(T[0, 0] * 270 + T[0, 1] * 720 + T[0, 2] - 270, T[1, 0] * 270 + T[1, 1] * 720 + T[1, 2] - 720) < .4: continue   # text still: leave the frame as filmed
    M[i] = T; ok[i] = True
dens = np.convolve(ok.astype(float), np.ones(31) / 31, 'same')
for i in range(N):
    if ok[i] and dens[i] < .3: M[i] = np.eye(3); ok[i] = False   # isolated detections: not a shake passage
C = [np.eye(3)] * N
# model: uniform scale + translation about the text centre (no rotation: a thin band can't pin it down)
CX, CY = 270.0, 720.0
def step(T):
    sc = np.sqrt(abs(np.linalg.det(T[:2, :2])))
    return np.array([T[0, 0] * CX + T[0, 1] * CY + T[0, 2] - CX, T[1, 0] * CX + T[1, 1] * CY + T[1, 2] - CY, np.log(sc)])
for i in range(N):
    if not isinstance(M[i], np.ndarray) or M[i].shape != (3,): M[i] = step(M[i])
for s in np.split(np.arange(N), np.nonzero(cut)[0]):
    if len(s) == 0: continue
    P = []; acc = np.zeros(3)
    for i in s:
        if i != s[0]: m = M[i]; acc = np.array([np.exp(m[2]) * acc[0] + m[0], np.exp(m[2]) * acc[1] + m[1], acc[2] + m[2]])
        P.append(acc.copy())
    P = np.array(P)
    if len(s) > 3:
        r = int(3 * SIG); k = np.exp(-0.5 * (np.arange(-r, r + 1) / SIG) ** 2); k /= k.sum()
        Sm = np.stack([np.convolve(np.pad(P[:, j], r, mode='reflect'), k, 'valid') for j in range(3)], 1)
    else: Sm = P
    for j, i in enumerate(s):
        # raw point q = c + e^p (x-c) + t_p  ->  smooth  c + e^s (x-c) + t_s
        f = np.exp(Sm[j, 2] - P[j, 2]); tx = Sm[j, 0] - f * P[j, 0]; ty = Sm[j, 1] - f * P[j, 1]
        c = np.array([[f, 0, (1 - f) * CX * 2 + tx * 2], [0, f, (1 - f) * CY * 2 + ty * 2], [0, 0, 1]]); C[i] = c
shots = np.split(np.arange(N), np.nonzero(cut)[0])
for i in range(1, N):
    if dup[i] and not cut[i]: C[i] = C[i - 1]          # a repeated frame stays exactly the previous output frame (no ghosting)
def covers(z, c):
    Zm = np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)], [0, 0, 1]]); A = np.linalg.inv(Zm @ c)
    pts = A @ np.array([[0, W, 0, W], [0, 0, H, H], [1, 1, 1, 1]])
    return pts[0].min() >= 0 and pts[0].max() <= W - 1 and pts[1].min() >= 0 and pts[1].max() <= H - 1
ZS = np.ones(N)
for sh in shots:
    if len(sh) == 0 or all(np.allclose(C[i], np.eye(3)) for i in sh): continue
    for i in sh:   # limit each correction so that 6 % zoom is the most a shot ever needs
        f = np.clip(C[i][0, 0], .975, 1.025); C[i][0, 0] = C[i][1, 1] = f
    z = 1.0
    while z < 1.06 and not all(covers(z, C[i]) for i in sh): z += .0025
    ZS[sh] = z; print(f'shot {sh[0]/FPS:5.2f}-{sh[-1]/FPS:5.2f}s zoom {z:.4f}')
corr = np.array([[c[0, 2], c[1, 2]] for c in C])
MX, MY = W * (ZOOM - 1) / 2 - 1, H * (ZOOM - 1) / 2 - 1

mag = np.hypot(*corr.T); scl = np.array([abs(np.log(np.sqrt(abs(np.linalg.det(c[:2, :2]))))) for c in C])
print('text-shake frames', ok.sum()); print(f'scale corr max {scl.max()*100:.2f}%')
print(f'frames {N} duplicates {dup.sum()} cuts {cut.sum()} corr mean {mag.mean():.1f} max {mag.max():.1f} (margin {MX:.0f}x{MY:.0f})')
for s0 in range(0, N, 30): print(f"  {s0/FPS:4.1f}s corr max {mag[s0:s0+30].max():4.1f} mean {mag[s0:s0+30].mean():4.1f} text-shake {ok[s0:s0+30].sum()}")
if '--preview' in sys.argv: sys.exit(0)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-tune', 'film', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
def rd():
    b = dec.stdout.read(W * H * 3)
    return None if len(b) < W * H * 3 else np.frombuffer(b, np.uint8).reshape(H, W, 3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def midpoint(a, b):
    ga = cv2.cvtColor(cv2.resize(a, (w2, h2)), cv2.COLOR_RGB2GRAY); gb = cv2.cvtColor(cv2.resize(b, (w2, h2)), cv2.COLOR_RGB2GRAY)
    fa = cv2.resize(cv2.calcOpticalFlowFarneback(ga, gb, None, 0.5, 4, 25, 3, 7, 1.5, 0), (W, H)) * 2
    fb = cv2.resize(cv2.calcOpticalFlowFarneback(gb, ga, None, 0.5, 4, 25, 3, 7, 1.5, 0), (W, H)) * 2
    wa = cv2.remap(a, xx - fb[..., 0] * .5, yy - fb[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wb = cv2.remap(b, xx - fa[..., 0] * .5, yy - fa[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return ((wa.astype(np.uint16) + wb) // 2).astype(np.uint8)
cur, nxt = rd(), rd(); prev = None; n = 0
while cur is not None:
    f = cur
    if n < N:
        if not dup[n]: prev = cur
        z = ZS[n]; Z = np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)], [0, 0, 1]])
        A = Z @ C[n]
        if not np.allclose(A, np.eye(3)):
            f = cv2.warpAffine(f, A[:2].astype(np.float32), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    enc.stdin.write(np.ascontiguousarray(f).tobytes()); n += 1
    cur, nxt = nxt, rd()
enc.stdin.close(); enc.wait(); print('done', n, OUT)
