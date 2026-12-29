# Stabilise a finished edit (text burned in) without changing the edit:
#  1. per-frame similarity motion (LK flow on features, RANSAC), cut-aware; trajectory smoothed per shot (Gaussian) -> the whole picture,
#     text included, follows a smooth path; a small fixed crop hides the borders.
#  2. frames that are exact repeats (15 fps passages) are replaced by optical-flow midpoints so motion is fluid at 30 fps.
#  3. everything after the content (black tail) passes through untouched; audio copied.
#   python3 -I stab.py <in> <out> [--end 22.4] [--sigma 9] [--preview]
import sys, subprocess, numpy as np, cv2
IN, OUT = sys.argv[1], sys.argv[2]
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
END = arg('--end', 22.4); SIG = arg('--sigma', 9.0); W, H, FPS = 1080, 1920, 30
w2, h2 = W // 2, H // 2
NEND = int(round(END * FPS))

def frames(path, w, h, n=None):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    k = 0
    while n is None or k < n:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3); k += 1
    p.kill()

# ---------- pass 1: motion at half resolution
G = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames(IN, w2, h2, NEND)]
N = len(G)
dup = np.zeros(N, bool)
for i in range(1, N):
    dup[i] = np.abs(G[i].astype(np.int16) - G[i - 1]).mean() < 0.6
# a duplicate is a frame identical to the previous one; motion is measured between distinct frames
M = [np.eye(3)]; cut = np.zeros(N, bool)
for i in range(1, N):
    a, b = G[i - 1], G[i]
    if dup[i]: M.append(np.eye(3)); continue
    pts = cv2.goodFeaturesToTrack(a, 600, 0.01, 12)
    ok = False
    if pts is not None and len(pts) > 30:
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(a, b, pts, None, winSize=(21, 21), maxLevel=3)
        g = st.ravel() == 1
        if g.sum() > 30:
            A, inl = cv2.estimateAffinePartial2D(pts[g], nxt[g], method=cv2.RANSAC, ransacReprojThreshold=2.0)
            if A is not None and inl.sum() > 0.35 * g.sum():
                ok = True; T = np.vstack([A, [0, 0, 1]])
    d = np.abs(a.astype(np.int16) - b).mean()
    if not ok or d > 28: cut[i] = True; M.append(np.eye(3))
    else: M.append(T)
# trajectory per shot: params (tx, ty, angle, log scale) accumulated
shots = np.split(np.arange(N), np.nonzero(cut)[0])
corr = [np.eye(3) for _ in range(N)]
maxc = 0
for s in shots:
    if len(s) == 0: continue
    acc = np.eye(3); P = []
    for i in s:
        if i != s[0]: acc = M[i] @ acc
        sc = np.sqrt(acc[0, 0] ** 2 + acc[1, 0] ** 2); an = np.arctan2(acc[1, 0], acc[0, 0])
        P.append([acc[0, 2], acc[1, 2], an, np.log(sc)])
    P = np.array(P)
    if len(s) > 3:
        r = int(3 * SIG); k = np.exp(-0.5 * (np.arange(-r, r + 1) / SIG) ** 2); k /= k.sum()
        pad = np.pad(P, ((r, r), (0, 0)), mode='reflect')
        S = np.stack([np.convolve(pad[:, j], k, 'valid') for j in range(4)], 1)
        S[:, 3] = P[:, 3]   # keep the edit's own zooms: smooth position and rotation only
    else:
        S = P.copy()
    for j, i in enumerate(s):
        def mat(p):
            c, si = np.exp(p[3]) * np.cos(p[2]), np.exp(p[3]) * np.sin(p[2]); return np.array([[c, -si, p[0]], [si, c, p[1]], [0, 0, 1]])
        C = mat(S[j]) @ np.linalg.inv(mat(P[j]))           # raw -> smooth (half-res coords)
        C[:2, 2] *= 2                                       # to full res
        corr[i] = C; maxc = max(maxc, abs(C[0, 2]), abs(C[1, 2]) * W / H)
ZOOM = arg('--zoom', 1.05)
MX, MY = W * (ZOOM - 1) / 2 - 2, H * (ZOOM - 1) / 2 - 2
for i in range(N):   # never show a border: clamp the correction to the crop margin
    corr[i][0, 2] = np.clip(corr[i][0, 2], -MX, MX); corr[i][1, 2] = np.clip(corr[i][1, 2], -MY, MY)
print(f'frames {N}  shots {len(shots)}  duplicates {dup.sum()}  max correction {maxc:.1f}px  crop zoom {ZOOM:.3f}', flush=True)
Z = np.array([[ZOOM, 0, W / 2 * (1 - ZOOM)], [0, ZOOM, H / 2 * (1 - ZOOM)], [0, 0, 1]])
if '--preview' in sys.argv:
    print('cuts', ' '.join(f'{i/FPS:.2f}' for i in np.nonzero(cut)[0]))
    mags = np.array([np.hypot(c[0, 2], c[1, 2]) for c in corr])
    for s0 in range(0, N, 30): print(f'{s0/FPS:4.1f}s corr max {mags[s0:s0+30].max():5.1f} mean {mags[s0:s0+30].mean():5.1f}')
    sys.exit(0)

# ---------- pass 2: full resolution
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-tune', 'film', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
def rd():
    b = dec.stdout.read(W * H * 3)
    return None if len(b) < W * H * 3 else np.frombuffer(b, np.uint8).reshape(H, W, 3)
def midpoint(a, b):   # optical-flow midpoint frame between two distinct frames
    ga = cv2.cvtColor(cv2.resize(a, (w2, h2)), cv2.COLOR_RGB2GRAY); gb = cv2.cvtColor(cv2.resize(b, (w2, h2)), cv2.COLOR_RGB2GRAY)
    f = cv2.calcOpticalFlowFarneback(ga, gb, None, 0.5, 4, 25, 3, 7, 1.5, 0)
    f = cv2.resize(f, (W, H)) * 2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wa = cv2.remap(a, xx - f[..., 0] * .5, yy - f[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fb = cv2.calcOpticalFlowFarneback(gb, ga, None, 0.5, 4, 25, 3, 7, 1.5, 0); fb = cv2.resize(fb, (W, H)) * 2
    wb = cv2.remap(b, xx - fb[..., 0] * .5, yy - fb[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return ((wa.astype(np.uint16) + wb) // 2).astype(np.uint8)
buf = [rd(), rd()]; n = 0
while buf[0] is not None:
    f = buf[0]
    if n < N:
        if dup[n] and n + 1 < N and not dup[n + 1] and not cut[n + 1] and buf[1] is not None and prev is not None:
            f = midpoint(prev, buf[1])
        prev = buf[0] if not dup[n] else prev
        A = (Z @ corr[n])[:2]
        out = cv2.warpAffine(f, A, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    else:
        out = f
    if n == 0: prev = buf[0]
    enc.stdin.write(np.ascontiguousarray(out).tobytes()); n += 1
    buf = [buf[1], rd()]
enc.stdin.close(); enc.wait(); print('done', n, OUT)
