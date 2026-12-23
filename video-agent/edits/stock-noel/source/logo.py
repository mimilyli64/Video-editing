# Adds the MEGASTOCK LUXEMBOURG logo on the finished HDR master: small badge top-right during the video, large on the end card.
# Footage untouched (HLG passthrough); the logo is mapped sRGB -> HLG 75 % like the other graphics.
#   python3 -I logo.py <proj>
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
PROJ = sys.argv[1]; W, H, FPS = 1080, 1920, 30
IN = os.path.join(PROJ, 'output/noel-master-hdr.mov'); OUT = os.path.join(PROJ, 'output/noel-master-logo-hdr.mov')
END, DUR = 71.4, 74.0
src = Image.open(os.path.join(PROJ, 'assets/logo.jpg')).convert('RGB'); src = src.crop((0, 0, 1206, 1196))

def badge(size, r, bw):
    pad = 30; S = size + 2 * pad
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    sh = Image.new('L', (S, S), 0); ImageDraw.Draw(sh).rounded_rectangle((pad + 6, pad + 10, pad + size + 6, pad + size + 10), r, fill=150)
    img.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(9)))
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).rounded_rectangle((pad, pad, pad + size, pad + size), r, fill=255)
    img.paste((255, 255, 255, 255), (0, 0), m)
    inner = src.resize((size - 2 * bw, size - 2 * bw), Image.LANCZOS)
    mi = Image.new('L', inner.size, 0); ImageDraw.Draw(mi).rounded_rectangle((0, 0, inner.size[0] - 1, inner.size[1] - 1), max(1, r - bw), fill=255)
    img.paste(inner, (pad + bw, pad + bw), mi)
    return np.asarray(img).astype(np.float32) / 255, pad

M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
def to_hlg(rgb):
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4) @ M709_2020.T
    E = 0.2647 * np.clip(lin, 0, None); a, b, c = 0.17883277, 0.28466892, 0.55991073
    return np.where(E <= 1 / 12, np.sqrt(3 * np.maximum(E, 0)), a * np.log(np.maximum(12 * E - b, 1e-6)) + c).astype(np.float32)
SMALL, ps = badge(180, 26, 6); BIG, pb = badge(300, 40, 8)
def pill(f):
    a = np.asarray(Image.open(os.path.join(PROJ, 'assets', f)).convert('RGBA')).astype(np.float32) / 255
    return to_hlg(a[..., :3]), a[..., 3:]
PA, PB = pill('phone-a.png'), pill('phone-b.png')
def put_at(img, B, x0, y0, op):
    rgb, al = B; h, w = al.shape[:2]; x0, y0 = int(x0), int(y0)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya or op <= 0: return
    a = al[ya - y0:yb - y0, xa - x0:xb - x0] * op
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + rgb[ya - y0:yb - y0, xa - x0:xb - x0] * a
PHONE = [(2.5, 9.9, 512), (68.35, 71.4, 408)]   # label-stack rows next to the address
SMALL = (to_hlg(SMALL[..., :3]), SMALL[..., 3:]); BIG = (to_hlg(BIG[..., :3]), BIG[..., 3:])

def eb(u):
    u = min(max(u, 0), 1); c1 = 1.9; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def put(img, B, cx, cy, sc, op):
    rgb, al = B
    if sc <= .01 or op <= 0: return
    if abs(sc - 1) > 1e-3:
        s = max(2, int(rgb.shape[0] * sc)); rgb = cv2.resize(rgb, (s, s), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (s, s), interpolation=cv2.INTER_AREA)[..., None]
    s = rgb.shape[0]; x0, y0 = int(cx - s / 2), int(cy - s / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + s), min(H, y0 + s)
    a = al[ya - y0:yb - y0, xa - x0:xb - x0] * op
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + rgb[ya - y0:yb - y0, xa - x0:xb - x0] * a

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-vf', 'scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le', '-f', 'rawvideo', '-'],
                       stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN,
                        '-map', '0:v', '-map', '1:a', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt2020:in_color_matrix=bt2020,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '15', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p10le',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv', '-c:a', 'copy', OUT],
                       stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 6)
    if len(b) < W * H * 6: break
    t = n / FPS; img = np.frombuffer(b, np.uint16).reshape(H, W, 3).astype(np.float32) / 65535
    if t < END + .25:   # small badge top-right, pops in at 0.15 s, out with the end card
        put(img, SMALL, W - 62 - 90, 70 + 90, eb((t - .15) / .35), min(1, max(0, (END + .25 - t) / .25)))
    for a0, a1, y in PHONE:
        if a0 + .3 <= t < a1:
            u = eb((t - a0 - .3) / .25); put_at(img, PA, 62 - 4 - (1 - u) * 120, y - 4, min(1, (t - a0 - .3) / .08, (a1 - t) / .12))
    if t >= END + .3:
        u = eb((t - END - .3) / .35); put_at(img, PB, W / 2 - PB[1].shape[1] / 2, 1380 + (1 - u) * 60, min(1, (t - END - .3) / .12))
    if t >= END:
        put(img, BIG, W / 2, 400, eb((t - END - .05) / .4), min(1, (t - END) / .15))
    enc.stdin.write((np.clip(img, 0, 1) * 65535).astype(np.uint16).tobytes()); n += 1
    if n % 300 == 0: print(f'{t:5.1f}s', flush=True)
enc.stdin.close(); enc.wait(); print('done', n, OUT)
