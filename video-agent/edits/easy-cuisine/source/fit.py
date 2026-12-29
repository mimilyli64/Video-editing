# fit the burned-in caption line: python3 fit.py video t text x0 y0 x1 y1
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FONT = '/tmp/claude-0/s/785251300814/scratchpad/easy/bc800i.ttf'
def frame(v, t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(3072, 1728, 3)
def render(text, size, track=0):
    ft = ImageFont.truetype(FONT, size); w = int(ft.getlength(text) + len(text) * abs(track) + 40); h = int(size * 1.4)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); x = 10
    for ch in text:
        d.text((x, 0), ch, font=ft, fill=255); x += ft.getlength(ch) + track
    a = np.array(im); ys, xs = np.nonzero(a > 128)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
if __name__ == '__main__':
    v, t, text = sys.argv[1], float(sys.argv[2]), sys.argv[3]; x0, y0, x1, y1 = map(int, sys.argv[4:8])
    f = frame(v, t); g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    r = g - cv2.GaussianBlur(g, (0, 0), 18); r = r[y0:y1, x0:x1]
    best = None
    for size in range(110, 141, 2):
        for track in (-4, -2, 0, 2):
            m = render(text, size, track).astype(np.float32) / 255; m = m - m.mean()
            if m.shape[0] >= r.shape[0] or m.shape[1] >= r.shape[1]: continue
            c = cv2.matchTemplate(r, m, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(c)
            if best is None or mx > best[0]: best = (mx, size, track, loc[0] + x0, loc[1] + y0, m.shape)
    print(best)
