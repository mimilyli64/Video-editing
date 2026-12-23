# Adds only the phone number (+352 621 360 035) to the finished MEGASTOCK reel; every other pixel and the sound untouched.
#   python3 -I addphone.py <in.mov> <out.mp4> [--preview t1,t2]
import sys, os, subprocess, numpy as np
from PIL import Image
IN, OUT = sys.argv[1], sys.argv[2]; D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 720, 1280, 30
def load(f):
    a = np.asarray(Image.open(os.path.join(D, 'assets', f)).convert('RGBA')).astype(np.float32) / 255
    return a[..., :3] * 255, a[..., 3:]
PA, PB = load('phone-a.png'), load('phone-b.png')
LAB = [(5.47, 10.25), (61.37, 68.68)]      # while the address label is on screen: one row under the red label
END_IN = 74.25                             # end card, under "EN FACE DE FERRARI"
def eb(u):
    u = min(max(u, 0), 1); c1 = 1.9; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def put(img, B, x0, y0, op):
    rgb, al = B; h, w = al.shape[:2]; x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya or op <= 0: return img
    a = al[ya - y0:yb - y0, xa - x0:xb - x0] * op
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + rgb[ya - y0:yb - y0, xa - x0:xb - x0] * a
    return img
def frame(img, t):
    img = img.astype(np.float32)
    for a0, a1 in LAB:
        s = a0 + .3
        if s <= t < a1:
            u = eb((t - s) / .25); put(img, PA, 30 - (1 - u) * 90, 352, min(1, (t - s) / .08, (a1 - t) / .1))
    if t >= END_IN:
        u = eb((t - END_IN) / .35); put(img, PB, W / 2 - PB[1].shape[1] / 2, 1100 + (1 - u) * 40, min(1, (t - END_IN) / .12))
    return np.clip(img + .5, 0, 255).astype(np.uint8)
if '--preview' in sys.argv:
    for t in map(float, sys.argv[sys.argv.index('--preview') + 1].split(',')):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', IN, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        Image.fromarray(frame(np.frombuffer(b, np.uint8).reshape(H, W, 3), t)).save(os.path.join(D, f'output/pv{t}.png'))
    sys.exit(0)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                        '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = n / FPS; img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    touched = any(a0 + .3 <= t < a1 for a0, a1 in LAB) or t >= END_IN
    enc.stdin.write((frame(img, t) if touched else img).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('done', n, OUT)
