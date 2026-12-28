# Tonton Chami "food porn" reels: no voice, no music, the kitchen's own sound, tight crops on the food,
# a short hook at the top (only on shots whose top is not food), end card with the logo.
#   python3 -I foodporn.py <reel> [--draft] [--frames a,b,c]
import sys, os, json, subprocess, glob, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, '../../../takes/chami/raw'); OUTD = os.path.join(HERE, '../output')
WORK = os.environ.get('CHAMI_WORK', '/tmp/claude-0/s/785251300814/scratchpad/chami/work')
MUSIC = os.environ.get('CHAMI_MUSIC', '/tmp/claude-0/s/785251300814/scratchpad/chami/music')
FPS, W, H, SR = 25, 1080, 1920, 48000
DW, DH = 1242, 2208

# shot: (clip, in seconds, seconds[, dict(z, fx, fy, kb, nat dB or None for shots where people talk)])
# Tight crops on the food, the money shots held longer, the kitchen's own sound (no music): sizzle, pours, steam.
FP = {
 'nouvel-an': dict(out='Tonton-Chami-10-Nouvel-An-4h.mp4', bed=(845, 14.0),
  shots=[(790, 0.0, 2.0, dict(kb=.04)), (768, 32.0, 1.0, dict(z=1.1, fy=.6)), (764, 2.4, 1.3, dict(z=1.05, fy=.5)), (769, 17.8, 1.1, dict(z=1.1, fy=.55)),
         (850, 1.4, 0.7, dict(z=1.05)), (852, 0.5, 0.8, dict(z=1.1)), (806, 0.3, 1.0, dict(z=1.05, fy=.35, nat=None)), (782, 4.5, 1.2, dict(z=1.1, fy=.6, nat=None)),
         (791, 0.3, 1.0, dict(kb=.05)), (789, 1.0, 2.4, dict(kb=.04))],
  words=[(0, 'NOUVEL AN', 330, 150, 1), (1, 'ON RESTE', 330, 0, 0), (2, 'OUVERT', 1380, 0, 1), (3, 'TOUTE', 1420, 0, 0), (4, 'LA', 860, 260, 0),
         (5, 'NUIT', 1420, 0, 1), (6, "JUSQU'À", 860, 0, 0), (7, '4H', 1300, 300, 1), (8, 'DU MATIN', 1250, 170, 0)],
  tail=(789, 3.6)),
}
name = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else 'nouvel-an'; R = FP[name]; draft = '--draft' in sys.argv
wd = os.path.join(WORK, name); os.makedirs(wd, exist_ok=True)
clipf = lambda c: glob.glob(os.path.join(RAW, f'*_0{c}_D.MP4'))[0]
def rd(path, ss=0, t=None):
    a = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path] + (['-t', str(t)] if t else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).reshape(-1, 2)
def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e[e.rindex('I:'):].split()[1])

cuts, t = [], 0.0
for sh in R['shots']:
    o = dict(dict(clip=sh[0], inp=sh[1], nat=-4), **(sh[3] if len(sh) > 3 else {}))
    o['o0'] = t; t = round((t + sh[2]) * FPS) / FPS; o['o1'] = t; cuts.append(o)
TV = t; TAIL = 2.5; TT = TV + TAIL; N = int(round(TT * FPS))
tc, ti = R['tail']; cuts.append(dict(clip=tc, inp=ti, o0=TV, o1=TT + 1, tail=True))

# ---------- audio: music from the first beat, nat sound of each shot under it, effects ----------
L = int(TT * SR) + SR
bc, bi = R['bed']; m = rd(clipf(bc), bi, TT + 1)[:L]                 # low kitchen sizzle under everything (room tone, no music)
if len(m) < L: m = np.vstack([m, np.zeros((L - len(m), 2), np.float32)])
tt_ = np.arange(L) / SR; m = m * (10 ** (-14 / 20) * np.clip(tt_ / .3, 0, 1) * np.clip((TT - tt_) / 1.5, 0, 1))[:, None]
nat = np.zeros((L, 2), np.float32)
fade = lambda n, k: np.minimum(1, np.minimum(np.arange(n) / k, (n - 1 - np.arange(n)) / k))[:, None]
for c in cuts:
    if c.get('nat') is None: continue
    y = rd(clipf(c['clip']), c['inp'], c['o1'] - c['o0']) * 10 ** (c['nat'] / 20); i = int(c['o0'] * SR)
    y = y * fade(len(y), int(.06 * SR)); nat[i:i + len(y)] += y[:L - i]
WHIP = set()
mix = m + nat
wr(os.path.join(wd, 'mix0.wav'), mix[:int(TT * SR)])
g = -14 - lufs(os.path.join(wd, 'mix0.wav'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wd, 'mix0.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.7:level=false', '-ar', str(SR), os.path.join(wd, 'mix.wav')], check=True)

# ---------- overlay ----------
data = dict(t=dict(food=cuts[1]['o0'], out=cuts[9]['o0'], end=TV), words=[dict(t0=cuts[i]['o0'], t1=cuts[i]['o1'] - .02, txt=x, top=y, size=z or 190, y=c) for (i, x, y, z, c) in R['words']])
json.dump(data, open(os.path.join(wd, 'gfx.json'), 'w'), ensure_ascii=False)
gdir = os.path.join(wd, 'gfx'); only = None
if '--frames' in sys.argv: only = [int(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
if only is None: shutil.rmtree(gdir, ignore_errors=True)
subprocess.run(['node', os.path.join(HERE, 'nye2.cjs'), os.path.join(wd, 'gfx.json'), gdir, str(N), str(FPS)] + ([','.join(map(str, only))] if only else []), check=True)

# ---------- picture: each shot slowly pushes in; a short zoom punch on each beat cut, a whip on some ----------
TRX = {}
for i, c in enumerate(cuts[1:], 1):
    K = int(round(c['o0'] * FPS))
    if i in WHIP:
        for j, (dx, bl) in enumerate([(-.07, 30), (-.22, 90), (-.48, 150)]): TRX[K - 3 + j] = (1, dx * (-1) ** i, bl)
        for j, (dx, bl) in enumerate([(.48, 150), (.22, 90), (.07, 30)]): TRX[K + j] = (1, dx * (-1) ** i, bl)
    else:
        for j in range(5): TRX[K + j] = (1 + .12 * (1 - (j + 1) / 6) ** 2, 0, 0)
for j in range(7): TRX[j] = (1 + .25 * (1 - j / 7) ** 2, 0, 0)
def frames(c, k0, n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{c['inp'] + k0 / FPS - c['o0']:.3f}", '-i', clipf(c['clip']), '-frames:v', str(n),
                          '-vf', f'scale={DW}:{DH}:flags=lanczos', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    last = None
    for j in range(n):
        b = p.stdout.read(DW * DH * 3)
        if len(b) == DW * DH * 3: last = np.frombuffer(b, np.uint8).reshape(DH, DW, 3)
        yield last
    p.kill()
def place(img, z, f):
    s = z * W / DW; cx, cy = DW * f[0], DH * f[1]
    tx = W / 2 - s * cx; ty = H * f[1] - s * cy
    tx = min(0, max(W - s * DW, tx)); ty = min(0, max(H - s * DH, ty))
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
def fxapply(img, k):
    e = TRX.get(k)
    if not e or (e[1] == 0 and e[2] == 0): return img
    img = np.roll(img, int(e[1] * W), axis=1)
    return cv2.blur(img, (int(e[2]), 1)) if e[2] > 1 else img
def over(img, k):
    fp = os.path.join(gdir, f'{k:05d}.png')
    if not os.path.exists(fp): return img
    gg = cv2.imread(fp, cv2.IMREAD_UNCHANGED)
    if gg is None: return img
    if gg.ndim == 2 or gg.shape[2] == 3: return cv2.cvtColor(gg, cv2.COLOR_BGR2RGB) if gg.ndim == 3 else img
    if gg[..., 3].max() == 0: return img
    a = gg[..., 3:4].astype(np.float32) / 255
    return (img * (1 - a) + gg[..., 2::-1][..., :3] * a + .5).astype(np.uint8)
def render(c, k, img):
    u = (k / FPS - c['o0']) / max(.5, min(c['o1'], TT) - c['o0'])
    z = c.get('z', 1.0) * (1 + c.get('kb', .05) * min(1, max(0, u))) * TRX.get(k, (1,))[0]
    return over(fxapply(place(img, z, (c.get('fx', .5), c.get('fy', .5))), k), k)
spans = []
for c in cuts:
    k0, k1 = int(round(c['o0'] * FPS)), min(N, int(round(c['o1'] * FPS)))
    if k1 > k0: spans.append((c, k0, k1))
if only is not None:
    for k in only:
        c, k0, k1 = next(s for s in spans if s[1] <= k < s[2])
        cv2.imwrite(os.path.join(wd, f'chk_{k:05d}.jpg'), cv2.cvtColor(render(c, k, next(frames(c, k, 1))), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit(0)
out = os.path.join(OUTD, R['out'])
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(wd, 'mix.wav'),
                        '-c:v', 'libx264', '-preset', 'medium' if draft else 'slow', '-crf', '24' if draft else '16', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for c, k0, k1 in spans:
    for j, img in enumerate(frames(c, k0, k1 - k0)): enc.stdin.write(np.ascontiguousarray(render(c, k0 + j, img)).tobytes())
enc.stdin.close(); enc.wait(); print('done', N, out)
