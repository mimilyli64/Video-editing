# Lougha Online - teacher presentation, VERTICAL reel v3: Lougha's own identity - chat-bubble kinetic text, word-by-word captions,
# full-screen motion-design inserts (phone profile with her live picture, fast-track lane, level road, interactive lesson, live class grid),
# Lougha wipes between scenes. python3 build_x.py [--frames t1,t2,...]  (t = output seconds: stills only)
# Takes: video-agent/takes/lougha-pres/{7397,7402,7405,7410,7413,7426}.mov (iPhone HEVC HLG 10-bit bt2020, filmed vertical, 59.94 fps).
# HDR kept exactly as filmed (HLG bt2020 10-bit, 59.94 fps, no tone mapping, no grade). HD 1080x1920 out, decoded from 4K at 1.5x so tighter framings stay sharp.
# Wide shot -> each cut gets its own framing on her (gentle, never a tight face crop). French captions (she speaks darija + French).
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'lougha-pres')
WD = os.path.join(PROJ, 'assets_x'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Presentation-Vertical-v3.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, BW, BH, SR = 1080, 1920, 2160, 3840, 48000
FPS_S = '60000/1001'; FPS = 60000 / 1001
CLIPS = [('7397', 1.15, 10.30), ('7402', 0.76, 11.68), ('7405', 2.50, 11.30), ('7450', 0.33, 11.82), ('7410', 0.70, 9.66), ('7413', 0.82, 7.16),
         ('7457', 1.07, 10.84), ('7458', 0.57, 7.51), ('7426', 0.81, 3.95)]
HORIZ = {'7450', '7457', '7458'}   # filmed horizontally only: vertical 9:16 crop on her (colours untouched, same HLG)
END_CARD = 2.2

KEEPS, t = [], 0.0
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
def sh(c, s):
    for k, a, b, o in KEEPS:
        if k == c and s <= b + 1e-6: return round(o + max(0, s - a), 3)
def seg(ts):
    i = 0
    for j, q in enumerate(KEEPS):
        if ts >= q[3]: i = j
    return i
CUTS = [sh(c, i0) for c, i0, _ in CLIPS[1:]]

CAP = [('7397', 1.30, 3.00, "Bonjour, je suis *Asma*,"), ('7397', 3.13, 5.00, "*médecin généraliste* et *enseignante d'allemand*,"),
       ('7397', 5.00, 8.38, "avec de *l'expérience* en cours d'allemand, *en ligne* ou en *présentiel*,"), ('7397', 8.53, 10.18, "et j'ai obtenu le *Goethe-Zertifikat*."),
       ('7402', 0.86, 2.66, "Aujourd'hui, je suis avec vous chez *Lougha Online*"), ('7402', 2.86, 4.93, "avec le meilleur programme pour apprendre l'allemand :"),
       ('7402', 5.12, 5.66, "*Fast Track*,"), ('7402', 5.93, 9.31, "qu'on a développé avec des *profs allemands*,"),
       ('7402', 9.52, 11.56, "pour apprendre de façon *simple*, *intensive* et *organisée*."),
       ('7405', 2.65, 4.43, "Vous allez faire *deux niveaux* sans stop :"), ('7405', 4.67, 7.15, "*A1 + A2* ou *B1 + B2*,"),
       ('7405', 7.49, 9.28, "sans *interruption*, sans *attente*,"), ('7405', 9.46, 11.18, "et sans perdre votre *motivation*."),
       ('7410', 0.83, 4.13, "Notre programme est sur une plateforme *100 % interactive*,"), ('7410', 4.28, 7.04, "pas comme le style classique :"),
       ('7410', 7.17, 8.58, "*Word*, *PDF*, noir et blanc."), ('7410', 8.83, 9.54, "Ici, vous *vivez* le cours !"),
       ('7413', 0.95, 2.24, "Les cours se font sur *Zoom Pro*,"), ('7413', 2.56, 4.33, "*en direct*,"), ('7413', 4.56, 5.97, "avec *l'enregistrement* des séances :"),
       ('7413', 6.19, 7.04, "vous pouvez les *revoir*."), ('7426', 1.13, 3.80, "*Ravie* de vous connaître, et *à bientôt* !"),
       ('7450', 0.47, 2.29, "*Lesen*, *Hören*,"), ('7450', 2.70, 5.15, "*Schreiben* und *Sprechen*."),
       ('7450', 5.67, 7.31, "Apprendre l'allemand *comme il faut* :"), ('7450', 7.57, 9.63, "pour bien le construire, il vous faut"),
       ('7450', 9.91, 11.66, "une *base solide* et travailler *tous les aspects*."),
       ('7457', 1.17, 2.55, "Et enfin, le *plus fort* :"), ('7457', 2.60, 4.45, "vous aurez une *carte spéciale* avec le livre."),
       ('7457', 4.46, 6.95, "Si vous sentez que le groupe vous a *laissé derrière*,"), ('7457', 6.95, 10.66, "cette carte vous permet de demander une *séance individuelle*."),
       ('7458', 0.67, 3.30, "Le prof vous fait cours *seul à seul* et vous *réexplique* tout"), ('7458', 3.30, 4.43, "ce que vous n'avez pas compris,"),
       ('7458', 4.45, 7.33, "pour *rattraper votre groupe* et finir le programme avec eux.")]
CAP.sort(key=lambda x: [c for c, _, _ in CLIPS].index(x[0]) * 100 + x[1])
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for c, a, b, txt in CAP:
    ws = [(p, k) for x, k in toks(txt) for p in x.split()]
    ta, tb = sh(c, a), sh(c, b); L = sum(len(p) + 2 for p, _ in ws); acc = 0; out = []
    for p, k in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k)); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
E = [('name', '7397', 1.40), ('doc', '7397', 3.15), ('prof', '7397', 4.20), ('ligne', '7397', 6.40), ('goethe', '7397', 8.60), ('introEnd', '7397', 10.25),
     ('lougha', '7402', 1.70), ('ft', '7402', 5.12), ('profs', '7402', 7.20), ('simple', '7402', 9.80), ('intens', '7402', 10.35), ('org', '7402', 10.95), ('ftEnd', '7402', 11.62),
     ('lv', '7405', 2.66), ('a1', '7405', 4.75), ('b1', '7405', 6.05), ('int', '7405', 7.50), ('att', '7405', 8.30), ('mot', '7405', 9.50), ('lvEnd', '7405', 11.25),
     ('inter', '7410', 1.90), ('classic', '7410', 4.30), ('word', '7410', 7.17), ('live', '7410', 8.83), ('plEnd', '7410', 9.60),
     ('zoom', '7413', 0.95), ('direct', '7413', 2.56), ('rec', '7413', 4.56), ('revoir', '7413', 6.19), ('zEnd', '7413', 7.10), ('bye', '7426', 1.13)]
EV = {k: sh(c, s) for k, c, s in E}; EV['speechEnd'] = SPEECH
E2 = [('hello', '7397', 1.30), ('card1', '7397', 3.02), ('arTxt', '7397', 3.40), ('l1', '7397', 3.15), ('l2', '7397', 6.30), ('l3', '7397', 8.60),
      ('bye2', '7426', 2.30), ('lesen', '7450', 0.50), ('hoeren', '7450', 1.40), ('schreiben', '7450', 2.72), ('sprechen', '7450', 3.90),
      ('base', '7450', 9.95), ('asp', '7450', 10.70), ('enfin', '7457', 1.25), ('carte', '7457', 3.10), ('groupe', '7457', 5.55), ('admin', '7457', 8.70),
      ('solo', '7458', 0.75), ('reexp', '7458', 2.60), ('ratt', '7458', 5.20)]
EV.update({k: sh(c, s) for k, c, s in E2})
FULL = [(EV['ft'] - .1, EV['ft'] + 1.6, 'ft'), (EV['a1'] - .25, EV['b1'] + .75, 'road'),
        (EV['word'] - .6, EV['live'] - .05, 'lesson'), (CUTS[4], EV['direct'] + .7, 'call'), (EV['carte'] - .15, EV['carte'] + 2.1, 'card'), (SPEECH, DUR + 1, 'end')]   # inserts kept short (~2 s)
def ebk(u): u = min(1, max(0, u)); c1 = 1.7; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def hole(kind, ts, a):     # live picture windows inside the inserts (same motion as in mg_x.html)
    if kind == 'phone': return (300, int(440 + (1 - ebk((ts - a) / .7)) * 1500), 480, 800), 'tall'
    if kind == 'call': return (60, int(330 + (1 - ebk((ts - a) / .5)) * 900), 960, 620), 'wide'
WIPES = [x for f in FULL for x in f[:2] if x < DUR]
EV['full'] = FULL; EV['wipes'] = WIPES
json.dump(dict(caps=CAPS, ev=EV, cuts=CUTS, end=SPEECH, dur=DUR), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)

# ---------- camera: a framing per piece (wide shot -> waist-up / chest-up), slow push; snap on each cut ----------
FXS, FYS = 1200, 1780                        # her face in the 2160x3840 decode
LEVELS = [1.06, 1.18, 1.10, 1.20, 1.08, 1.16]   # wide enough to see the room, a new framing at every cut
TX, TY = 540, 720                            # where the face sits on screen (upper third, titles above, captions below)
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
ZH = {'7450': 1.0, '7457': 1.04, '7458': 1.0}
def zoom_at(ts):
    i = seg(ts); k = KEEPS[i]; d = ts - k[3]
    return (ZH[k[0]] if k[0] in HORIZ else LEVELS[i % len(LEVELS)]) * (1 + .03 * min(1, d / 6)) * (1 + .05 * (1 - ss(d / .25)))
HX0 = 1960 - round(FXS * 1215 / BW)          # horizontal takes: 1215x2160 crop with her face where the vertical takes have it
def place(img, z, horiz=False):
    fy = 1160 * BH / 2160 if horiz else FYS
    s = W / BW * z; tx = TX - s * FXS; ty = TY - s * fy
    tx = min(0, max(W - s * BW, tx)); ty = min(0, max(H - s * BH, ty))
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)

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
    return np.stack([x, x], 1).astype(np.float32)
SFX = [(t_, 'whoosh', .2, 0) for t_ in sorted(set(CUTS + [x for f in FULL for x in f[:2] if x < SPEECH]))] + [(EV[k], 'pop', .24, f) for k, f in (('lesen', 520), ('hoeren', 580), ('schreiben', 640), ('sprechen', 700), ('admin', 620), ('solo', 560), ('reexp', 640), ('ratt', 720), ('name', 600), ('doc', 560), ('prof', 620), ('ligne', 680), ('ft', 520),
       ('simple', 600), ('intens', 660), ('org', 720), ('a1', 560), ('b1', 680), ('int', 600), ('att', 660), ('mot', 720), ('word', 500), ('direct', 620), ('rec', 680), ('revoir', 740))]
SFX += [(EV['carte'] + .2, 'bell', .16, 0), (EV['goethe'], 'bell', .16, 0), (EV['inter'], 'bell', .16, 0), (SPEECH + .05, 'whoosh', .2, 0)]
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

def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::6] for i in range(6)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx_x.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

SW = 'lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
DEC = f'scale={BW}:{BH}:flags={SW}:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le'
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
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', os.path.join(TD, c + '.mov'), '-frames:v', str(n), '-vf', (f'crop=1215:2160:{HX0}:0,' + DEC) if c in HORIZ else DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        for j in range(n):
            buf = p.stdout.read(BW * BH * 6)
            if len(buf) == BW * BH * 6: last = np.frombuffer(buf, np.uint16).reshape(BH, BW, 3)
            yield n0 + j, last
        p.kill()
    for k in range(int(round(SPEECH * FPS)), N):
        if only is None or k in only: yield k, last
def full_at(ts):
    for a, b, kind in FULL:
        if a <= ts < b: return kind, a
    return None, 0
def compose(k, img):
    ts = k / FPS
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g.shape[2] == 3: return (hlg(g[..., ::-1]) + .5).astype(np.uint16)   # fully opaque frame
    kind, a = full_at(ts)
    if kind is not None:                      # insert: her live picture only inside the insert's window
        base = np.zeros((H, W, 3), np.uint16); hl = hole(kind, ts, a)
        if hl and img is not None:
            (x, y, w, h), shape = hl
            if shape == 'tall': cw = 950; ch = int(cw * h / w); y0 = max(0, FYS - int(ch * .28))
            else: cw = 1900; ch = int(cw * h / w); y0 = max(0, FYS - int(ch * .36))
            x0 = max(0, min(BW - cw, FXS - cw // 2)); crop = img[y0:y0 + ch, x0:x0 + cw]
            pic = cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA)
            ya, yb = max(0, y), min(H, y + h)
            if yb > ya: base[ya:yb, x:x + w] = pic[ya - y:yb - y]
        img = base
    else:
        img = place(img, zoom_at(min(ts, SPEECH - .01)), KEEPS[seg(min(ts, SPEECH - .01))][0] in HORIZ)
    if g is not None and g[..., 3].max() > 0:
        ys, xs = np.nonzero(g[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = g[y0:y1, x0:x1, 3:4].astype(np.float32) / 255; img = img.copy()
        img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + hlg(g[y0:y1, x0:x1, 2::-1]) * al + .5).astype(np.uint16)
    return img
if __name__ == '__main__':
    print(f'{DUR:.2f}s, {N} frames, {len(KEEPS)} pieces', CUTS)
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills_x'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want and img is not None: cv2.imwrite(os.path.join(PROJ, 'stills_x', f'f{k / FPS:06.2f}.png'), (compose(k, img) >> 8).astype(np.uint8)[..., ::-1])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', FPS_S, '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', f'scale=flags={SW}:in_range=pc:out_color_matrix=bt2020:out_range=tv,format=yuv420p10le', '-c:v', 'libx265', '-preset', 'fast', '-crf', '14',
                            '-x265-params', 'log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited', '-tag:v', 'hvc1',
                            '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if k >= N: break
        enc.stdin.write(compose(k, img).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
