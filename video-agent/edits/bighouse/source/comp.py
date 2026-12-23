# Big House Promo - clipping reel. Footage colours untouched (rgb24 round trip, same bt709 matrix both ways); punch-in zoom per section,
# graphics from assets/gfx.mov, original voice + pops/whooshes.   python3 -I comp.py <proj>
import sys, os, subprocess, wave, json, numpy as np, cv2
P = sys.argv[1]; SRC = os.path.join(P, '../../takes/gd-raw/v.mov'); W, H, FPS = 720, 1280, 30
SEC = [(0, 1.0)]
PUNCH = [1.38, 2.93, 5.11, 7.48, 9.55, 11.64, 13.49, 14.84, 17.27, 18.28, 19.8, 22.4, 25.21, 27.62, 29.17]   # short punch-ins, back to 1.0 (full sharpness)
POPS = [1.38, 2.93, 5.11, 7.48, 9.55, 10.45, 13.49, 14.84, 17.27, 19.8, 21.26, 25.21, 29.42, 29.67]
WH = [s for s, _ in SEC[1:]]; TIT = [1.38, 11.64, 18.28, 27.62]
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout)
SR = 48000; n = int(DUR * SR)
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).reshape(-1, 2)[:n] / 32768
fx = np.zeros_like(v); rng = np.random.default_rng(5)
def put(s, t, g):
    i = int(t * SR); m = min(len(s), len(fx) - i)
    if m > 0: fx[i:i + m] += s[:m, None] * g
def pop():
    k = int(.11 * SR); t = np.arange(k) / SR; return np.sin(2 * np.pi * np.cumsum(1100 * np.exp(-t * 30) + 400) / SR) * np.exp(-t * 30)
def whoosh(d=.32):
    k = int(d * SR); z = np.convolve(rng.standard_normal(k), np.ones(10) / 10, 'same'); return z * np.sin(np.linspace(0, np.pi, k)) ** 2 * 1.5
def hit():
    k = int(.45 * SR); t = np.arange(k) / SR; return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 25)) / SR) * np.exp(-t * 7))
for t in POPS: put(pop(), t, .16)
for t in WH: put(whoosh(), t - .16, .2)
for t in TIT: put(hit(), t, .22)
tmp = os.path.join(P, 'assets/_a.wav')
def wr(x):
    with wave.open(tmp, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
wr(v); st = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
li = float(json.loads(st[st.rindex('{'):])['input_i']); wr(v * 10 ** ((-15 - li) / 20))   # voice only, no sound effects
mix = os.path.join(P, 'assets/mix.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), mix], check=True); os.remove(tmp)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tame
tame_top = tame.make(H, W)   # requested: darker bright ceiling / wall at the top, skin protected
def zoom_at(t):
    z = 1.0
    for p0 in PUNCH:
        d = t - p0
        if 0 <= d < .1: z = max(z, 1 + .06 * (d / .1))
        elif .1 <= d < .55: z = max(z, 1 + .06 * (1 - (d - .1) / .45) ** 2)
    return z
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
gp = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(P, 'assets/gfx.mov'), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
out = os.path.join(P, 'output/BigHouse-clipping-HD.mp4')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', mix,
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '11', '-tune', 'film', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                        '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
k = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = k / FPS; img = tame_top(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    z = zoom_at(t)
    if z > 1.001:
        cx, cy = W / 2, H * .36
        img = cv2.warpAffine(img, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    g = gp.stdout.read(W * H * 4)
    if len(g) == W * H * 4:
        g = np.frombuffer(g, np.uint8).reshape(H, W, 4); a = g[..., 3:4].astype(np.float32) / 255
        if a.max() > 0: img = (img * (1 - a) + g[..., :3] * a + .5).astype(np.uint8)
    enc.stdin.write(np.ascontiguousarray(img).tobytes()); k += 1
enc.stdin.close(); enc.wait(); print('done', k, out)
