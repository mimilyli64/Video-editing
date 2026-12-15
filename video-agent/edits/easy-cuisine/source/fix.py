# Replace a burned-in caption line in a finished video: erase the old line (inpaint), draw the new one in the same font/style,
# keep anything drawn on top of it (orange keyword), words fade in when the old words did.
#   python3 fix.py in.mp4 out.mp4 block.json
import sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/s/785251300814/scratchpad/easy/src')
from PIL import Image, ImageDraw, ImageFont
FONT = '/tmp/claude-0/s/785251300814/scratchpad/easy/bc800i.ttf'
W, H = 1728, 3072
src, dst = sys.argv[1], sys.argv[2]; blocks = json.load(open(sys.argv[3]))

def layout(words, size, track):
    """alpha image of the line + x range of each word (relative to the ink box)"""
    ft = ImageFont.truetype(FONT, size); text = ' '.join(words)
    w = int(ft.getlength(text) + len(text) * abs(track) + 60); h = int(size * 1.5)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); x = 20; spans = []; wi = 0; start = x
    for i, ch in enumerate(text):
        if ch == ' ':
            spans.append((start, x)); wi += 1
        d.text((x, 0), ch, font=ft, fill=255); x += ft.getlength(ch) + track
        if ch == ' ': start = x
    spans.append((start, x))
    a = np.array(im); ys, xs = np.nonzero(a > 128)
    y0, x0 = ys.min(), xs.min(); a = a[y0:ys.max() + 1, x0:xs.max() + 1]
    per = []
    for (s0, s1) in spans:
        m = np.zeros_like(a); c0, c1 = max(0, int(s0 - x0) - 4), int(s1 - x0) + 4; m[:, c0:c1] = a[:, c0:c1]; per.append(m)
    return a, per

def dog(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32); return g - cv2.GaussianBlur(g, (0, 0), 18)

def style(alpha):
    """BGR fill (white -> peach vertical gradient) + soft dark shadow, returns (color, alpha, shadow alpha)"""
    h = alpha.shape[0]; t = (np.arange(h) / max(1, h - 1))[:, None] ** 1.6
    top, bot = np.array([250, 251, 252], np.float32), np.array([145, 186, 248], np.float32)     # BGR
    col = (top * (1 - t[..., None]) + bot * t[..., None]) * np.ones((1, alpha.shape[1], 1), np.float32)
    a = alpha.astype(np.float32) / 255
    return col, a

for B in blocks:
    B['old'] = layout(B['old_words'], B['size'], B['track'])
    B['new'] = layout(B['new_words'], B['size'], B['track'])
    oa = B['old'][0]; B['ox'], B['oy'] = B['x'], B['y']
    cx = B['x'] + oa.shape[1] / 2; na = B['new'][0]
    B['nx'], B['ny'] = int(round(cx - na.shape[1] / 2)), B['y'] + (oa.shape[0] - na.shape[0])    # same baseline, same centre
    if B.get('align') == 'right': B['nx'] = B['x'] + oa.shape[1] - na.shape[1]                     # same right edge: new text covers where the old one sat on the face
    B['ref'] = None

def word_scores(f, B):
    r = dog(f); out = []
    oa = B['old'][0]; y, x = B['oy'], B['ox']; R = r[y:y + oa.shape[0], x:x + oa.shape[1]]
    for m in B['old'][1]:
        mm = (m > 128).astype(np.float32); cols = np.nonzero(mm.any(0))[0]; c0, c1 = cols.min(), cols.max() + 1
        mw = mm[:, c0:c1]; Rw = R[:, c0:c1]
        out.append(float((Rw * (mw - mw.mean())).sum() / (mw.sum() + 1)))
    return np.array(out)

PAD = 110
def fix_frame(f, B, vis):
    oa = B['old'][0]; y0, x0 = B['oy'] - PAD, B['ox'] - PAD; y1, x1 = B['oy'] + oa.shape[0] + PAD, B['ox'] + oa.shape[1] + PAD
    nx0, nx1 = B['nx'] - PAD, B['nx'] + B['new'][0].shape[1] + PAD
    X0, X1 = min(x0, nx0), max(x1, nx1)
    crop = f[y0:y1, X0:X1].copy()
    orange = (np.abs(crop.astype(np.int16) - np.array([48, 123, 242])).max(2) < 12).astype(np.uint8)       # the keyword's exact fill colour
    orange = cv2.morphologyEx(orange, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    # old letters (only the visible words) -> mask, dilated over the shadow
    m = np.zeros(crop.shape[:2], np.uint8)
    for wm, v in zip(B['old'][1], vis):
        if v > 0.05:
            yy, xx = B['oy'] - y0, B['ox'] - X0; m[yy:yy + wm.shape[0], xx:xx + wm.shape[1]] |= (wm > 40).astype(np.uint8)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (63, 63)))          # letters + their orange/dark halo
    prot = cv2.dilate(orange, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    hole = (m > 0) & (prot == 0)
    # fill the hole by normalized convolution from the real background only (never from the keyword's fill colour)
    valid = ((~hole) & (cv2.dilate(orange, np.ones((7, 7), np.uint8)) == 0)).astype(np.float32)
    bg = crop.astype(np.float32).copy()
    if hole.any():
        # coarse-to-fine: prefer the finest scale wherever it had support
        est2 = None
        for sg in (50, 20, 8):
            num = cv2.GaussianBlur(crop.astype(np.float32) * valid[..., None], (0, 0), sg); den = cv2.GaussianBlur(valid, (0, 0), sg)[..., None]
            e = num / np.maximum(den, 1e-4); w = np.clip(den / .12, 0, 1)
            est2 = e if est2 is None else est2 * (1 - w) + e * w
        hm = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)[..., None]
        bg = bg * (1 - hm) + est2 * hm
    # new words, faded like the old ones
    na = np.zeros(crop.shape[:2], np.float32)
    for wm, v in zip(B['new'][1], vis):
        yy, xx = B['ny'] - y0, B['nx'] - X0
        na[yy:yy + wm.shape[0], xx:xx + wm.shape[1]] = np.maximum(na[yy:yy + wm.shape[0], xx:xx + wm.shape[1]], wm.astype(np.float32) / 255 * min(1, v))
    halo = np.minimum(.55, 1.35 * cv2.GaussianBlur(na, (0, 0), 12))[..., None]      # dark orange glow of the original style
    hh = B['new'][0].shape[0]; col = np.zeros_like(bg)
    t = np.clip((np.arange(crop.shape[0]) - (B['ny'] - y0)) / max(1, hh - 1), 0, 1)[:, None, None] ** 1.6
    top, bot = np.array([250, 251, 252], np.float32), np.array([145, 186, 248], np.float32)
    col[:] = top * (1 - t) + bot * t
    out = bg * (1 - halo) + np.array([15, 70, 150], np.float32) * halo
    out = out * (1 - na[..., None]) + col * na[..., None]
    old = np.zeros(crop.shape[:2], np.uint8); yy, xx = B['oy'] - y0, B['ox'] - X0
    old[yy:yy + B['old'][0].shape[0], xx:xx + B['old'][0].shape[1]] = B['old'][0] > 30
    old = cv2.dilate(old, np.ones((7, 7), np.uint8))
    keep = (orange > 0) | ((prot > 0) & (old == 0))           # keyword fill + its outline, never old-letter pixels
    out[keep] = crop[keep]                                   # orange keyword stays on top
    f[y0:y1, X0:X1] = np.clip(out + .5, 0, 255).astype(np.uint8)
    return f

if __name__ == '__main__':
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '25', '-i', '-', '-i', src,
                            '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'copy', '-movflags', '+faststart', dst],
                           stdin=subprocess.PIPE)
    k = 0; log = []
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        for B in blocks:
            if B['k0'] <= k <= B['k1']:
                vis = np.array([1.0 if k >= w[0] + len(w[1]) else (w[1][k - w[0]] if k >= w[0] else 0.0) for w in B['on']])   # [first frame, [fade alphas]]
                log.append((k, list(vis)))
                if vis.max() > 0: f = fix_frame(f, B, vis)
        enc.stdin.write(f.tobytes()); k += 1
    enc.stdin.close(); enc.wait()
    for l in log: print(*l)
