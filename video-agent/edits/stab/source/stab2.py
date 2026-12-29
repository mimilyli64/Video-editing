# Stabilise a finished edit whose whole picture (footage AND burned-in text) shakes at moments.
# The text should sit still on screen, so the shake is measured on the caption band (phase correlation, word changes rejected),
# accumulated per shot, smoothed, and the correction applied to the whole frame -> text steady, footage follows smoothly.
# Repeated frames (15 fps passages) are replaced by optical-flow midpoints. Black tail and audio untouched.
#   python3 -I stab2.py <in> <out> [--end 22.4] [--sigma 5] [--zoom 1.03] [--preview]
import sys, subprocess, numpy as np, cv2
IN, OUT = sys.argv[1], sys.argv[2]
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
END = arg('--end', 22.4); SIG = arg('--sigma', 5.0); ZOOM = arg('--zoom', 1.03); W, H, FPS = 1080, 1920, 30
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
M = [np.eye(3)] * N; ok = np.zeros(N, bool); WIN = cv2.createHanningWindow((420, 100), cv2.CV_32F)
for i in range(1, N):
    if dup[i] or cut[i]: continue
    T = ecc(G[i - 1], G[i])
    if T is None or abs(T[0, 2]) > 40 or abs(T[1, 2]) > 40 or abs(np.log(T[0, 0])) > .08: cut[i] = True; continue
    # keep only motion the burned-in text shares (composite shake); camera moves under still text are left as filmed
    win = WIN; (cx, cy), r = cv2.phaseCorrelate(G[i - 1][700:800, 60:480], G[i][700:800, 60:480], win)
    px, py = T[0, 0] * 270 + T[0, 1] * 750 + T[0, 2] - 270, T[1, 0] * 270 + T[1, 1] * 750 + T[1, 2] - 750
    if np.hypot(cx, cy) >= 1 and np.hypot(px - cx, py - cy) < max(1.5, .4 * np.hypot(cx, cy)): M[i] = T; ok[i] = True
C = [np.eye(3)] * N
def par(A):
    s = np.sqrt(abs(np.linalg.det(A[:2, :2]))); a = np.arctan2(A[1, 0] - A[0, 1], A[0, 0] + A[1, 1]); return [A[0, 2], A[1, 2], a, np.log(s)]
def mat(p):
    c, si = np.exp(p[3]) * np.cos(p[2]), np.exp(p[3]) * np.sin(p[2]); return np.array([[c, -si, p[0]], [si, c, p[1]], [0, 0, 1]])
for s in np.split(np.arange(N), np.nonzero(cut)[0]):
    if len(s) == 0: continue
    acc = np.eye(3); P = []
    for i in s:
        if i != s[0]: acc = M[i] @ acc
        P.append(par(acc))
    P = np.array(P)
    if len(s) > 3:
        r = int(3 * SIG); k = np.exp(-0.5 * (np.arange(-r, r + 1) / SIG) ** 2); k /= k.sum()
        S = np.stack([np.convolve(np.pad(P[:, j], r, mode='reflect'), k, 'valid') for j in range(4)], 1)
    else: S = P
    for j, i in enumerate(s):
        c = mat(S[j]) @ np.linalg.inv(mat(P[j]))   # half-res: raw -> smooth (about the half-res origin)
        c[:2, 2] *= 2; C[i] = c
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
        if dup[n] and prev is not None and nxt is not None and n + 1 < N and not dup[n + 1] and not cut[n + 1]:
            f = midpoint(prev, nxt)
        if not dup[n]: prev = cur
        Z = np.array([[ZOOM, 0, W / 2 * (1 - ZOOM)], [0, ZOOM, H / 2 * (1 - ZOOM)], [0, 0, 1]])
        c = C[n].copy(); sc = np.sqrt(abs(np.linalg.det(c[:2, :2]))); c[:2, :2] *= np.clip(sc, .985, 1.015) / sc; c[0, 2] = np.clip(c[0, 2], -MX, MX); c[1, 2] = np.clip(c[1, 2], -MY, MY)
        A = (Z @ c)[:2].astype(np.float32)
        f = cv2.warpAffine(f, A, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    enc.stdin.write(np.ascontiguousarray(f).tobytes()); n += 1
    cur, nxt = nxt, rd()
enc.stdin.close(); enc.wait(); print('done', n, OUT)
