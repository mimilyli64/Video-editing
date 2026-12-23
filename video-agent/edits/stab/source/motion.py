import sys, subprocess, numpy as np, cv2
IN = sys.argv[1]; W, H = 270, 480
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
prev = None; out = []
win = cv2.createHanningWindow((W, H), cv2.CV_32F)
i = 0
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    g = np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)
    if prev is not None:
        (dx, dy), r = cv2.phaseCorrelate(prev, g, win)
        out.append((i / 30, dx * 4, dy * 4, r))
    prev = g; i += 1
a = np.array(out); np.save(sys.argv[2], a)
m = np.hypot(a[:, 1], a[:, 2])
for s in range(0, int(a[-1, 0]) + 1):
    k = (a[:, 0] >= s) & (a[:, 0] < s + 1)
    print(f'{s:3d}s mean {m[k].mean():5.1f}px max {m[k].max():5.1f}px', ' '.join(f'{v:.0f}' for v in m[k][::3]))
