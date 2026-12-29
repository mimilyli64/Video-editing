# green-screen key: take (910x1920) -> keyed 1080x1920 on the office photo. python3 key.py SRC BG OUT [limit_frames] [S X]
import sys, subprocess, numpy as np, cv2
SRC, BG, OUT = sys.argv[1:4]; LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
S = OWF = 1080 / 910; PY = int(sys.argv[5]) if len(sys.argv) > 5 else -110
IW, IH, OW, OH = 910, 1920, 1080, 1920
bg = cv2.cvtColor(cv2.imread(BG), cv2.COLOR_BGR2RGB); s = max(OW / bg.shape[1], OH / bg.shape[0])
bg = cv2.resize(bg, (round(bg.shape[1] * s), round(bg.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)[:OH, :OW]
bg = cv2.GaussianBlur(bg, (0, 0), 2.2).astype(np.float32)          # soft depth of field, the photo is low-res
PW, PH = 1080, round(IH * S)                                            # person fills the width (frame edges never show)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', '30', '-i', '-', '-i', SRC, '-map', '0:v', '-map', '1:a',
                        '-vf', 'scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-shortest', OUT], stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:IH, 0:IW]; garbage = (yy < 260) & (xx < 420) & (yy < 260 - xx * .45)    # black ring-light arc, top-left
n = 0
while n < LIMIT:
    buf = dec.stdout.read(IW * IH * 3)
    if len(buf) < IW * IH * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(IH, IW, 3).astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    d = g - np.maximum(r, b); a = 1 - np.clip((d - 18) / 40, 0, 1); a[garbage] = 0; a[:120, :] = np.minimum(a[:120, :], (yy[:120] > 400))   # top strip is always screen
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
    g2 = np.minimum(g, np.maximum(r, b) + 4)                                    # despill: green never above max(r,b)
    fg = np.stack([r, g2, b], -1)
    fg = cv2.resize(fg, (PW, PH), interpolation=cv2.INTER_AREA); A = cv2.resize(a, (PW, PH), interpolation=cv2.INTER_AREA)[..., None]
    fg, A = fg[-PY:-PY + OH], A[-PY:-PY + OH]
    out = fg * A + bg * (1 - A)
    enc.stdin.write(out.clip(0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)
