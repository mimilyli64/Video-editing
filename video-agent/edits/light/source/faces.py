# pass 1: face box per frame (Haar, half res), face brightness, cuts
import sys, subprocess, numpy as np, cv2
IN = sys.argv[1]; W, H = 540, 960
cc = cv2.CascadeClassifier(sys.argv[0].rsplit('/', 1)[0] + '/haar.xml')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
rows = []; prev = None; CL = cv2.createCLAHE(3.0, (8, 8))
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    g = np.frombuffer(b, np.uint8).reshape(H, W)
    eq = CL.apply(g)
    f = [r for r in cc.detectMultiScale(eq, 1.08, 4, minSize=(45, 45), maxSize=(170, 170)) if 120 < r[1] + r[3] / 2 < 560]
    cut = prev is not None and np.abs(g.astype(int) - prev).mean() > 25; prev = g.astype(int)
    if len(f):
        x, y, w, h = max(f, key=lambda r: r[2] * r[3])
        lum = g[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4].mean()
        rows.append([1, x, y, w, h, lum, cut, g.mean()])
    else: rows.append([0, 0, 0, 0, 0, 0, cut, g.mean()])
R = np.array(rows, float); np.save(sys.argv[2], R)
for s in range(0, len(R), 30):
    k = R[s:s + 30]; d = k[k[:, 0] > 0]
    print(f'{s/30:4.0f}s det {int(k[:,0].sum()):2d} face lum {d[:,5].mean() if len(d) else 0:5.1f} frame {k[:,7].mean():5.1f} cuts {int(k[:,6].sum())} box {d[:, 1:5].mean(0).round().astype(int) if len(d) else "-"}')
