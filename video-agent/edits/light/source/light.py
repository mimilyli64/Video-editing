# Lift the backlit face only (soft "fill light" on a tracked ellipse), the rest of the picture untouched.
#   python3 -I light.py <in> <faces.npy> <out> [--target 112] [--until 12.73] [--preview]
import sys, subprocess, numpy as np, cv2
IN, FN, OUT = sys.argv[1:4]
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
TGT = arg('--target', 112.0); UNTIL = arg('--until', 12.73); W, H, FPS = 1080, 1920, 30
R = np.load(FN); N = len(R); NU = int(round(UNTIL * FPS))
cuts = list(np.nonzero(R[:, 6])[0])
g = lambda x, s: (lambda r: np.convolve(np.pad(x, r, mode='edge'), (lambda k: k / k.sum())(np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)), 'valid'))(int(3 * s))
CXs, CYs, SZ, P = np.zeros(N), np.zeros(N), np.zeros(N), np.ones(N)
for sh in np.split(np.arange(N), cuts):
    if len(sh) == 0 or sh[0] >= NU: continue
    d = [i for i in sh if R[i, 0] and R[i, 5] < 150]          # bright boxes are false hits on the background
    if len(d) < 5: continue
    cx = np.array([R[i, 1] + R[i, 3] / 2 for i in d]); cy = np.array([R[i, 2] + R[i, 4] / 2 for i in d])
    good = [k for k in range(len(d)) if abs(cx[k] - np.median(cx[max(0, k - 15):k + 16])) < 40 and abs(cy[k] - np.median(cy[max(0, k - 15):k + 16])) < 40]
    d = np.array(d)[good]
    f = lambda col: np.interp(sh, d, col[good])
    CXs[sh] = g(f(cx), 4); CYs[sh] = g(f(cy), 4); SZ[sh] = g(np.interp(sh, d, R[d, 3]), 6)
    lum = g(np.interp(sh, d, R[d, 5]), 12)
    p = np.clip(np.log(TGT / 255) / np.log(np.minimum(lum, 254) / 255), .4, 1)   # gamma that brings the face to the target
    P[sh] = np.where(sh < NU, p, 1)
for s in range(0, NU, 15): print(f'{s/FPS:5.2f}s face ({CXs[s]*2:4.0f},{CYs[s]*2:4.0f}) size {SZ[s]*2:3.0f} gamma {P[s]:.2f}')
if '--preview' in sys.argv: sys.exit(0)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '13', '-tune', 'film', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
n = 0; FB = W * H * 6
while True:
    b = dec.stdout.read(FB)
    if len(b) < FB: break
    if n < N and P[n] < .995:
        f = np.frombuffer(b, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535
        s = SZ[n] / 2; cx, cy = CXs[n] / 2, CYs[n] / 2 + .15 * s * 2        # quarter-res mask: head + top of neck
        e = ((xx - cx) / (1.0 * s)) ** 2 + ((yy - cy) / (1.35 * s)) ** 2
        m = np.clip(1.6 - e, 0, 1); m = cv2.GaussianBlur(m, (0, 0), s * .45)
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        L = (f @ np.float32([.2126, .7152, .0722]))[..., None]
        Ln = np.power(np.maximum(L, 1e-4), P[n])
        lifted = np.clip(f * (Ln / np.maximum(L, 1e-4)), 0, 1)
        protect = 1 - np.clip((L - .55) / .3, 0, 1) ** 2 * (3 - 2 * np.clip((L - .55) / .3, 0, 1))   # bright background around the head stays as is
        f = f + (lifted - f) * m * protect
        b = (f * 65535 + .5).astype(np.uint16).tobytes()
    enc.stdin.write(b); n += 1
enc.stdin.close(); enc.wait(); print('done', n, OUT)
