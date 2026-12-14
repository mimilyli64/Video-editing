# Tonton Chami "food porn" reels: no voice, shots cut on the music's beat, natural sizzle under the beat,
# a short hook at the top (only on shots whose top is not food), end card with the logo.
#   python3 -I foodporn.py <reel> [--draft] [--frames a,b,c]
import sys, os, json, subprocess, glob, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, '../../../takes/chami/raw'); OUTD = os.path.join(HERE, '../output')
WORK = os.environ.get('CHAMI_WORK', '/tmp/claude-0/s/785251300814/scratchpad/chami/work')
MUSIC = os.environ.get('CHAMI_MUSIC', '/tmp/claude-0/s/785251300814/scratchpad/chami/music')
FPS, W, H, SR = 25, 1080, 1920, 48000
DW, DH = 1242, 2208

# shot: (clip, in seconds, beats[, dict(z, fx, fy, kb, nat dB)])
FP = {
 'fp-smash': dict(out='Tonton-Chami-7-Food-porn-Smash.mp4', music='boom-bap', bpm=90, intro_beats=0,
  hook=('LE <span class=y>SMASH</span><br>BURGER', 0, 2),          # (html, first shot, last shot) — shots with no food at the top
  shots=[(843, 0.3, 2), (766, 5.6, 4, dict(nat=-12)), (768, 18.2, 2, dict(nat=-12)), (768, 25.8, 2, dict(nat=-12)), (768, 29.4, 3, dict(nat=-14)),
         (765, 0.4, 2), (834, 4.9, 2), (841, 1.0, 2), (834, 17.0, 2), (835, 4.0, 2), (769, 16.4, 2), (785, 3.2, 4, dict(kb=.08)), (806, 0.4, 2)],
  tail=(806, 2.6), end=('VIENS<br><span class=y>CROQUER !</span>', 'SMASH BURGERS · BRUXELLES')),
 'fp-tacos': dict(out='Tonton-Chami-8-Food-porn-Tacos.mp4', music='neon', bpm=104,
  hook=('TACOS &amp;<br><span class=y>LOADED FRIES</span>', 0, 0),
  shots=[(838, 0.3, 2, dict(nat=-16)), (845, 1.0, 2, dict(nat=-12)), (845, 18.0, 2, dict(nat=-12)), (849, 1.0, 2, dict(nat=-14)), (770, 2.3, 2), (846, 2.5, 2), (846, 5.5, 2),
         (839, 0.5, 2, dict(nat=-16)), (848, 4.3, 2), (762, 8.0, 2), (763, 1.5, 2, dict(nat=-18)), (764, 1.3, 3), (761, 3.3, 2), (851, 1.0, 2, dict(kb=.08)), (760, 3.5, 2), (762, 13.5, 3)],
  tail=(762, 14.5), end=('ON VOUS<br><span class=y>ATTEND !</span>', 'TACOS · TENDERS · LOADED FRIES')),
}
name = sys.argv[1]; R = FP[name]; draft = '--draft' in sys.argv
wd = os.path.join(WORK, name); os.makedirs(wd, exist_ok=True)
clipf = lambda c: glob.glob(os.path.join(RAW, f'*_0{c}_D.MP4'))[0]
def rd(path, ss=0, t=None):
    a = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path] + (['-t', str(t)] if t else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).reshape(-1, 2)
def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e[e.rindex('I:'):].split()[1])

# ---------- beat grid of the music: phase of the strongest onsets at the given tempo ----------
mus = rd(os.path.join(MUSIC, R['music'] + '.mp3'))
x = mus.mean(1); hop = 240; e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')[::hop]); on = np.maximum(0, np.diff(np.log(e + 1e-4)))
per = 60 / R['bpm']; fr = SR / hop
ph = np.arange(0, per, 1 / fr); sc = [on[(np.arange(int(i * fr), len(on) - 1, per * fr)).astype(int)].sum() for i in ph]
b0 = ph[int(np.argmax(sc))] + R.get('intro_beats', 0) * per
print(f'{name}: beat {per:.3f}s, first beat {b0:.3f}s')
# shot boundaries on beats, snapped to frames
cuts, t = [], 0.0
for s in R['shots']:
    o = dict(clip=s[0], inp=s[1], **(s[3] if len(s) > 3 else {})); n = s[2]
    o['o0'] = t; t = round((t + n * per) * FPS) / FPS; o['o1'] = t; cuts.append(o)
TV = t; TAIL = 2.4; TT = TV + TAIL; N = int(round(TT * FPS))
tc, ti = R['tail']; cuts.append(dict(clip=tc, inp=ti, o0=TV, o1=TT + 1, tail=True))

# ---------- audio: music from the first beat, nat sound of each shot under it, effects ----------
L = int(TT * SR) + SR
m = mus[int(b0 * SR):int(b0 * SR) + L]
if len(m) < L: m = np.vstack([m, np.zeros((L - len(m), 2), np.float32)])
tt_ = np.arange(L) / SR; m = m * (np.clip(tt_ / .05, 0, 1) * np.clip((TT - tt_) / 1.5, 0, 1))[:, None]
nat = np.zeros((L, 2), np.float32)
fade = lambda n, k: np.minimum(1, np.minimum(np.arange(n) / k, (n - 1 - np.arange(n)) / k))[:, None]
for c in cuts:
    if c.get('nat') is None: continue
    y = rd(clipf(c['clip']), c['inp'], c['o1'] - c['o0']) * 10 ** (c['nat'] / 20); i = int(c['o0'] * SR)
    y = y * fade(len(y), int(.06 * SR)); nat[i:i + len(y)] += y[:L - i]
def loadsfx(fn): return rd(os.path.join(HERE, 'sfx', fn))
def synth_pop():
    n = int(.16 * SR); t_ = np.arange(n) / SR; f = 520 + 520 * np.minimum(1, t_ / .05)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / .045); return np.stack([y, y], 1).astype(np.float32)
KIT = {'whoosh': (loadsfx('zhhh.mp3'), .79, -17), 'pop': (synth_pop(), .0, -16), 'boom': (loadsfx('impact-boom.mp3'), .07, -12)}
SFX = [(0.0, 'boom'), (TV + .02, 'boom'), (TV + .32, 'pop'), (TV + .62, 'pop')]
WHIP = set(R.get('whips', [i for i in range(1, len(R['shots'])) if i % 4 == 0]))
for i in WHIP: SFX.append((cuts[i]['o0'], 'whoosh'))
mix = m * 10 ** (-3 / 20) + nat
for (t_, kind) in SFX:
    y, pk, db = KIT[kind]; i = int((t_ - pk) * SR); y = y * 10 ** (db / 20)
    if i < 0: y = y[-i:]; i = 0
    mix[i:i + len(y)] += y[:L - i]
wr(os.path.join(wd, 'mix0.wav'), mix[:int(TT * SR)])
g = -14 - lufs(os.path.join(wd, 'mix0.wav'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wd, 'mix0.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=false', '-ar', str(SR), os.path.join(wd, 'mix.wav')], check=True)

# ---------- overlay ----------
hk = R['hook']; data = dict(caps=[], tags=[], names=[], hooks=[dict(t0=cuts[hk[1]]['o0'], t1=cuts[hk[2]]['o1'] - .04, html=hk[0])],
                            end=dict(t0=TV, title=R['end'][0], sub=R['end'][1]))
json.dump(data, open(os.path.join(wd, 'gfx.json'), 'w'), ensure_ascii=False)
gdir = os.path.join(wd, 'gfx'); only = None
if '--frames' in sys.argv: only = [int(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
if only is None: shutil.rmtree(gdir, ignore_errors=True)
subprocess.run(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(wd, 'gfx.json'), gdir, str(N), str(FPS)] + ([','.join(map(str, only))] if only else []), check=True)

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
    if gg is None or gg[..., 3].max() == 0: return img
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
