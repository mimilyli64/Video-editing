import sys, subprocess, numpy as np, cv2
IN = sys.argv[1]; W, H = 540, 960
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-t', '22.4', '-i', IN, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
frames = []
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    frames.append(np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32))
def series(y0, y1, x0, x1):
    win = cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F); out = [(0, 0)]
    for i in range(1, len(frames)):
        (dx, dy), r = cv2.phaseCorrelate(frames[i - 1][y0:y1, x0:x1], frames[i][y0:y1, x0:x1], win); out.append((dx * 2, dy * 2))
    return np.array(out)
bg = series(20, 300, 0, 540)           # top: trees / wall (above the head mostly)
cap = series(700, 800, 60, 480)        # caption band
np.save(sys.argv[2], np.stack([bg, cap]))
for s in range(0, 22):
    k = slice(s * 30, s * 30 + 30)
    print(f'{s:2d}s bg {np.abs(bg[k]).mean():4.1f} cap {np.abs(cap[k]).mean():4.1f} | bg dx', ' '.join(f'{v:+.0f}' for v in bg[k][::3, 0]), '| cap dx', ' '.join(f'{v:+.0f}' for v in cap[k][::3, 0]))
