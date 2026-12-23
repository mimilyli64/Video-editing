# Lougha Online - teacher presentation, HORIZONTAL (website). python3 build.py [--frames t1,t2,...]  (t = output seconds: stills only)
# Takes: video-agent/takes/lougha-pres/{7447,7450,7452}.mov (iPhone HEVC HLG 10-bit bt2020, 3840x2160, 59.94 fps, filmed horizontal).
# Picture kept exactly as filmed: same 4K resolution, same frame rate, HDR HLG bt2020 10-bit, no tone mapping, no grade, no crop to another ratio.
# Only YUV -> 16-bit RGB -> YUV; graphics are converted into the same HLG space (white = HDR reference white).
# Cuts: pauses >= 0.25 s, 0.16 s kept after / 0.10 s before speech (no word clipped). French captions (she speaks darija + French).
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'lougha-pres')
WD = os.path.join(PROJ, 'assets'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Presentation-Horizontal.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, SR = 3840, 2160, 48000
FPS_S = '60000/1001'; FPS = 60000 / 1001
CLIPS = [('7447', 1.18, 9.62), ('7450', 0.33, 11.82), ('7452', 0.50, 8.74)]   # (take, in, out) - the "C'est bon" after 7452 is left out
END_CARD = 2.2

# ---------- cut: inside each clip, remove pauses >= 0.25 s ----------
KEEPS, t = [], 0.0       # [clip, a, b, out]
for c, i0, i1 in CLIPS:
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(TD, c + '.wav'), '-af', 'silencedetect=n=-38dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
    sil = list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)], [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]))
    cur = i0
    for s0, s1 in sil:
        a, b = s0 + .16, s1 - .10
        if a <= cur or b >= i1: continue
        if b - a > .08: KEEPS.append([c, cur, a, t]); t += a - cur; cur = b
    KEEPS.append([c, cur, i1, t]); t += i1 - cur
SPEECH = t; DUR = t + END_CARD; N = int(DUR * FPS)
def sh(c, s):   # source time in clip c -> output time
    for k, a, b, o in KEEPS:
        if k == c and s <= b + 1e-6: return round(o + max(0, s - a), 3)
def seg(ts):
    k = KEEPS[0]
    for q in KEEPS:
        if ts >= q[3]: k = q
    return k
CUTS = [sh(c, i0) for c, i0, _ in CLIPS[1:]]

# ---------- captions (French, phrase by phrase: what she says in darija, translated; French/German words as said) ----------
CAP = [('7447', 1.30, 3.23, "On va faire *deux niveaux* sans stop :"), ('7447', 3.47, 5.93, "*A1 + A2* et *B1 + B2*."),
       ('7447', 6.13, 7.70, "Sans *interruption*, sans *attente*,"), ('7447', 7.70, 9.42, "sans perdre ta *motivation* entre les niveaux."),
       ('7450', 0.47, 2.29, "*Lesen*, *Hören*,"), ('7450', 2.70, 5.15, "*Schreiben* und *Sprechen*."),
       ('7450', 5.67, 7.31, "Apprendre l'allemand *comme il faut* :"), ('7450', 7.57, 9.63, "pour bien le construire, il te faut"),
       ('7450', 9.91, 11.66, "une *base solide* et travailler *tous les aspects*."),
       ('7452', 0.64, 3.60, "Notre programme est sur une plateforme *100 % interactive*,"), ('7452', 3.79, 6.30, "pas comme le style classique :"),
       ('7452', 6.30, 7.68, "*Word*, *PDF*, noir et blanc."), ('7452', 7.82, 8.57, "Ici, tu *vis* le cours, pas juste le lire.")]
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for c, a, b, txt in CAP:
    ws = [(p, k) for x, k in toks(txt) for p in x.split()]
    ta, tb = sh(c, a), sh(c, b); L = sum(len(p) + 2 for p, _ in ws); acc = 0; out = []
    for p, k in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k)); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
EV = dict(lv=sh('7447', 1.30), a1=sh('7447', 3.50), b1=sh('7447', 4.70), int=sh('7447', 6.15), att=sh('7447', 6.95), mot=sh('7447', 7.75), lvEnd=sh('7447', 9.42),
          lesen=sh('7450', 0.50), hoeren=sh('7450', 1.40), schreiben=sh('7450', 2.72), sprechen=sh('7450', 3.90), base=sh('7450', 9.95), asp=sh('7450', 10.70), skEnd=sh('7450', 11.66),
          inter=sh('7452', 1.90), classic=sh('7452', 3.79), word=sh('7452', 6.30), live=sh('7452', 7.82), speechEnd=SPEECH)
json.dump(dict(caps=CAPS, ev=EV, cuts=CUTS, end=SPEECH, dur=DUR), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)

# ---------- camera: each take has its own framing (cut = change of shot), slow push inside; face never cropped ----------
FX, FY = 1960, 1160                                   # her face in the 4K frame
FRAME = {'7447': 1.0, '7450': 1.10, '7452': 1.0}
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def zoom_at(ts):
    c = seg(ts)[0]; c0 = sh(c, dict((x[0], x[1]) for x in CLIPS)[c]); d = ts - c0
    z = FRAME[c] * (1 + .03 * min(1, d / 9))
    return z * (1 + .025 * (1 - ss(d / .35)))         # small settle after each cut
def place(img, z):
    if abs(z - 1) < 1e-4: return img
    return cv2.warpAffine(img, np.float32([[z, 0, FX * (1 - z)], [0, z, FY * (1 - z)]]), (W, H), flags=cv2.INTER_LANCZOS4)

# ---------- audio: her voice (same gentle chain as the other Lougha videos) + light sound design ----------
def rd(path, extra=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', extra] if extra else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e[e.rindex('I:'):].split()[1])
def env(n, a, d): t_ = np.arange(n) / SR; return np.minimum(1, t_ / a) * np.exp(-t_ / d)
def sfx(kind, f0=520):
    n = int(.16 * SR); t_ = np.arange(n) / SR
    if kind == 'pop': f = f0 + f0 * np.minimum(1, t_ / .05); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .04)
    elif kind == 'bell':
        n = int(1.2 * SR); t_ = np.arange(n) / SR; x = (np.sin(2 * np.pi * 1318 * t_) + .5 * np.sin(2 * np.pi * 2637 * t_) + .25 * np.sin(2 * np.pi * 3951 * t_)) * env(n, .002, .35) * .6
    elif kind == 'whoosh': return rd(os.path.join(HERE, 'music', 'zhhh.mp3'))
    elif kind == 'popback': return rd(os.path.join(HERE, 'music', 'pop-back.mp3'))
    return np.stack([x, x], 1).astype(np.float32)
SFX = [(t_, 'whoosh', .18, 0) for t_ in CUTS] + [(EV[k], 'pop', .26, f) for k, f in (('a1', 560), ('b1', 680), ('int', 600), ('att', 660), ('mot', 720),
       ('lesen', 520), ('hoeren', 580), ('schreiben', 640), ('sprechen', 700), ('base', 600), ('asp', 700), ('word', 500))]
SFX += [(EV['inter'], 'bell', .18, 0), (SPEECH + .05, 'whoosh', .2, 0)]
VOICE = 'highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.4:g=1.5,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=120:makeup=1.5'
def audio():
    L_ = int(DUR * SR); v = np.zeros((L_ + SR, 2), np.float32); f = int(.012 * SR); src = {c: rd(os.path.join(TD, c + '.mov')) for c, _, _ in CLIPS}
    for c, a, b, o in KEEPS:
        x = src[c][int(a * SR):int(b * SR)].copy(); r = np.linspace(0, 1, f)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
        i = int(o * SR); v[i:i + len(x)] += x
    wr(os.path.join(WD, 'v0.wav'), v[:L_])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'v0.wav'), '-af', VOICE, os.path.join(WD, 'v1.wav')], check=True)
    mix = rd(os.path.join(WD, 'v1.wav'))[:L_]; mix = np.vstack([mix, np.zeros((max(0, L_ - len(mix)), 2), np.float32)])
    for ts, kind, gain, f0 in SFX:
        x = sfx(kind, f0) * gain; i = int(ts * SR); j = min(L_, i + len(x)); mix[i:j] += x[:j - i]
    wr(os.path.join(WD, 'mix0.wav'), mix)
    g = -14.3 - lufs(os.path.join(WD, 'mix0.wav'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'mix0.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.79:level=false', '-ar', str(SR), os.path.join(WD, 'mix.wav')], check=True)

# ---------- overlay frames (Playwright 1920x1080 at 2x = 3840x2160, 4 workers) ----------
def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::4] for i in range(4)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

# ---------- picture: HDR exactly as filmed ----------
SW = 'lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
DEC = f'scale=flags={SW}:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le'
_l = np.arange(256) / 255.; _l = np.where(_l <= .04045, _l / 12.92, ((_l + .055) / 1.055) ** 2.4).astype(np.float32)
_M = np.array([[.6274, .3293, .0433], [.0691, .9195, .0114], [.0164, .0880, .8956]], np.float32)
def hlg(rgb8):
    e = np.clip(_l[rgb8] @ _M.T * .2651, 1e-6, 1)
    a, b, c = .17883277, .28466892, .55991073
    return np.where(e <= 1 / 12, np.sqrt(3 * e), a * np.log(np.maximum(12 * e - b, 1e-6)) + c) * 65535
def frames_src(only=None):
    last = None
    for c, a, b, o in KEEPS:
        n0, n1 = int(round(o * FPS)), int(round((o + b - a) * FPS)); n = n1 - n0
        if only is not None and not any(n0 <= k < n0 + n for k in only): continue
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', os.path.join(TD, c + '.mov'), '-frames:v', str(n), '-vf', DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        for j in range(n):
            buf = p.stdout.read(W * H * 6)
            if len(buf) == W * H * 6: last = np.frombuffer(buf, np.uint16).reshape(H, W, 3)
            yield n0 + j, last
        p.kill()
    for k in range(int(round(SPEECH * FPS)), N):
        if only is None or k in only: yield k, last    # end card sits on the last picture
def compose(k, img):
    img = place(img, zoom_at(min(k / FPS, SPEECH - .01)))
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.shape[2] == 3: return (hlg(g[..., ::-1]) + .5).astype(np.uint16)   # opaque end card
    if g is not None and g[..., 3].max() > 0:
        ys, xs = np.nonzero(g[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = g[y0:y1, x0:x1, 3:4].astype(np.float32) / 255; img = img.copy()
        img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + hlg(g[y0:y1, x0:x1, 2::-1]) * al + .5).astype(np.uint16)
    return img
if __name__ == '__main__':
    print(f'{DUR:.2f}s, {N} frames, {len(KEEPS)} pieces', CUTS)
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want: cv2.imwrite(os.path.join(PROJ, 'stills', f'f{k / FPS:06.2f}.png'), cv2.resize((compose(k, img) >> 8).astype(np.uint8), (1920, 1080), interpolation=cv2.INTER_AREA)[..., ::-1])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', FPS_S, '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', f'scale=flags={SW}:in_range=pc:out_color_matrix=bt2020:out_range=tv,format=yuv420p10le', '-c:v', 'libx265', '-preset', 'medium', '-crf', '14',
                            '-x265-params', 'log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited', '-tag:v', 'hvc1',
                            '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if k >= N: break
        enc.stdin.write(compose(k, img).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
