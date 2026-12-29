# Sapins de Noël (Windhof) - two takes joined, mistakes / repeats cut (source/edl.json), styled after the reference reel
# (CAPS captions with orange key words, stacked top labels, 10€ starburst, ATTENTION sign, end card).
# HDR kept as filmed: HLG / BT.2020 10-bit decoded to RGB48 with the file's own matrix, no grade; graphics mapped to HLG 75 %.
#   python3 -I comp.py <proj> --audio     builds assets/mix.wav
#   python3 -I comp.py <proj>             renders output/noel-master-hdr.mov
import sys, os, json, subprocess, wave, numpy as np, cv2
PROJ = sys.argv[1]; RAW = os.path.join(PROJ, '../../takes/base2')
W, H, FPS = 1080, 1920, 30
EDL = json.load(open(os.path.join(PROJ, 'source/edl.json')))
SEGS = []; t = 0.0
for p, a, b, s in EDL:
    d = (b - a) / s; SEGS.append((p, a, b, s, t, t + d)); t += d
END = t; DUR = END + 2.6
PUNCH = [SEGS[i][4] for i in range(1, len(SEGS)) if SEGS[i][0] != SEGS[i - 1][0] or SEGS[i][3] != 1 or SEGS[i - 1][3] != 1]
GFX_T = None
LAB_IN = [2.5, 4.5, 7.7, 9.9, 17.05, 19.0, 26.45, 29.4, 32.4, 33.5, 34.6, 37.05, 39.6, 42.3, 50.05, 53.0, 59.1, 61.4, 65.25, 65.8, 68.35, 70.4]
STAR_IN = [8.8, 29.4, 47.55, 54.6, 63.3]; SIGN_IN = [41.3]

if '--audio' in sys.argv:
    SR = 48000; n = int(DUR * SR); mix = np.zeros((n, 2)); sfx = np.zeros((n, 2)); rng = np.random.default_rng(3)
    for p, a, b, s, o0, o1 in SEGS:
        af = 'atempo=2.0,volume=0.25' if s != 1 else 'anull'
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', os.path.join(RAW, f'p{p}.mov'), '-vn', '-af', af,
                                          '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).reshape(-1, 2) / 32768
        f = int(.012 * SR); x = x.copy(); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        i = int(o0 * SR); m = min(len(x), n - i); mix[i:i + m] += x[:m]
    def put(sig, tt, g):
        i = int(tt * SR); m = min(len(sig), n - i); sfx[i:i + m] += sig[:m, None] * g
    def pop():
        k = int(.12 * SR); tt = np.arange(k) / SR; f = 900 * np.exp(-tt * 30) + 350
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 28)
    def whoosh(d=.35):
        k = int(d * SR); z = rng.standard_normal(k); e = np.sin(np.linspace(0, np.pi, k)) ** 2
        y = np.convolve(z, np.ones(12) / 12, 'same'); return y * e * 1.4
    def boom():
        k = int(.5 * SR); tt = np.arange(k) / SR; return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-tt * 25)) / SR) * np.exp(-tt * 6))
    def ding():
        k = int(.7 * SR); tt = np.arange(k) / SR
        return sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((1568, 1), (2093, .6), (3136, .3))) * np.exp(-tt * 6) * .5
    for tt in LAB_IN: put(pop(), tt, .18)
    for tt in STAR_IN: put(ding(), tt, .2); put(boom(), tt, .25)
    for tt in SIGN_IN: put(boom(), tt, .4)
    for tt in PUNCH: put(whoosh(), tt - .17, .22)
    put(whoosh(.5), END - .2, .25); put(ding(), END + .1, .22)
    tmp = os.path.join(PROJ, 'assets/_v.wav')
    with wave.open(tmp, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    st = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    li = float(json.loads(st[st.rindex('{'):])['input_i']); mix *= 10 ** ((-15 - li) / 20)
    out = mix + sfx
    with wave.open(tmp, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={DUR - 1.2}:d=1.2', '-ar', str(SR),
                    os.path.join(PROJ, 'assets/mix.wav')], check=True)
    os.remove(tmp); print('mix.wav', DUR); sys.exit(0)

M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
def hlg_oetf(E):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    return np.where(E <= 1 / 12, np.sqrt(3 * np.maximum(E, 0)), a * np.log(np.maximum(12 * E - b, 1e-6)) + c)
LUT = None
def to_hlg(rgb8):   # per-channel LUT is exact only without matrix; do the full transform on the (few) graphic pixels
    lin = np.where(rgb8 <= 0.04045, rgb8 / 12.92, ((rgb8 + 0.055) / 1.055) ** 2.4) @ M709_2020.T
    return hlg_oetf(0.2647 * np.clip(lin, 0, None)).astype(np.float32)

def seg_reader(p, a, b, s):
    vf = (f"setpts=(PTS-STARTPTS)/{s},fps={FPS},scale={W}:{H}:flags=lanczos:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le")
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', os.path.join(RAW, f'p{p}.mov'), '-vf', vf, '-f', 'rawvideo', '-'],
                          stdout=subprocess.PIPE, bufsize=10 ** 8)
    last = None
    while True:
        bb = pr.stdout.read(W * H * 6)
        if len(bb) < W * H * 6: break
        last = np.frombuffer(bb, np.uint16).reshape(H, W, 3); yield last
    while True: yield last

def punch(img, tt):
    z = 1.0
    for p0 in PUNCH:
        u = (tt - p0) / .3
        if 0 <= u < 1: z = 1 + .09 * (1 - u) ** 2
    if z == 1.0: return img
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

gp = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(PROJ, 'assets/gfx.mov'), '-vf', f'fps={FPS},format=rgba', '-f', 'rawvideo', '-'],
                      stdout=subprocess.PIPE, bufsize=10 ** 8)
def next_gfx():
    b = gp.stdout.read(W * H * 4)
    return np.frombuffer(b, np.uint8).reshape(H, W, 4) if len(b) == W * H * 4 else None

out = os.path.join(PROJ, 'output', 'noel-master-hdr.mov')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', os.path.join(PROJ, 'assets/mix.wav'),
                        '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt2020:in_color_matrix=bt2020,format=yuv420p10le',
                        '-c:v', 'libx265', '-preset', 'medium', '-crf', '15', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p10le',
                        '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1:log-level=error',
                        '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                        '-c:a', 'aac', '-b:a', '256k', '-t', f'{DUR:.3f}', out], stdin=subprocess.PIPE)
si = 0; rd = seg_reader(*SEGS[0][:4]); last = None
for n in range(int(round(DUR * FPS))):
    tt = n / FPS
    while si < len(SEGS) - 1 and tt >= SEGS[si][5] - 1e-6:
        si += 1; rd.close() if hasattr(rd, 'close') else None; rd = seg_reader(*SEGS[si][:4])
    if tt < END: last = next(rd)
    img = last.astype(np.float32) / 65535
    img = punch(img, tt)
    g = next_gfx()
    if g is not None:
        a = g[..., 3]
        ys, xs = np.nonzero(a)
        if len(ys):
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            al = a[y0:y1, x0:x1, None].astype(np.float32) / 255
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + to_hlg(g[y0:y1, x0:x1, :3].astype(np.float32) / 255) * al
    enc.stdin.write((np.clip(img, 0, 1) * 65535).astype(np.uint16).tobytes())
    if n % 300 == 0: print(f'{tt:5.1f}s', flush=True)
enc.stdin.close(); enc.wait(); print('done', out)
