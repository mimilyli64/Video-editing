# Lougha Online - teacher presentation, HORIZONTAL v3 (website): the complete horizontal shoot (10 takes), same look as the vertical v3
# (Fraunces + DM Sans, motion-design reveals, short full-screen inserts, logo palette). python3 build_hx.py [--frames t1,t2,...]  (t = output seconds: stills only)
# Takes (second iPhone, all horizontal): video-agent/takes/lougha-pres/{4191,4190,4189,4202,4201,4188,4198,4187,4186,4199}.mov (iPhone HEVC HLG 10-bit bt2020, 3840x2160, 59.94 fps, filmed horizontal).
# Picture kept exactly as filmed: same 4K resolution, same frame rate, HDR HLG bt2020 10-bit, no tone mapping, no grade, no crop to another ratio.
# Only YUV -> 16-bit RGB -> YUV; graphics are converted into the same HLG space (white = HDR reference white).
# Cuts: pauses >= 0.25 s, 0.16 s kept after / 0.10 s before speech (no word clipped). French captions (she speaks darija + French).
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'lougha-pres')
WD = os.path.join(PROJ, 'assets_hx'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Presentation-Horizontal-v3.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, SR = 1920, 1080, 48000      # Full HD delivery (picture downscaled only: same HDR HLG colours, no grade)
FPS_S = '60000/1001'; FPS = 60000 / 1001
CLIPS = [('4191', 1.10, 20.73), ('4190', 1.20, 9.55), ('4189', 0.33, 11.75), ('4202', 0.50, 8.70), ('4201', 0.43, 6.75), ('4188', 0.40, 13.00),
         ('4198', 1.05, 10.80), ('4187', 0.55, 7.48), ('4186', 1.15, 13.30), ('4199', 0.58, 3.60)]
# (take, in, out) - the "C'est bon" after the intro and after 4202 are left out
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
CAP = [('4191', 1.25, 2.95, "Bonjour, je suis *Asma*,"), ('4191', 2.99, 4.80, "*médecin généraliste* et *enseignante d'allemand*."),
       ('4191', 4.84, 8.60, "J'ai de *l'expérience* en cours d'allemand, *en ligne* ou en *présentiel*,"), ('4191', 8.70, 10.70, "et j'ai obtenu le *Goethe-Zertifikat*."),
       ('4191', 10.84, 13.00, "Aujourd'hui, je suis avec vous chez *Lougha Online*"), ('4191', 13.00, 14.26, "avec le programme le plus fort : *Fast Track*,"),
       ('4191', 14.52, 18.45, "développé avec des *profs allemands* pour apprendre l'allemand"), ('4191', 18.79, 20.57, "de façon *simple*, *intensive* et *organisée*."),
       ('4190', 1.33, 2.95, "On va faire *deux niveaux* sans stop :"), ('4190', 3.40, 5.30, "*A1 + A2* ou *B1 + B2*,"),
       ('4190', 5.55, 7.35, "sans *interruption*, sans *attente*,"), ('4190', 7.39, 9.40, "et sans perdre votre *motivation*."),
       ('4189', 0.47, 2.29, "On va travailler *toutes les compétences* :"), ('4189', 2.70, 5.15, "*Lesen*, *Hören*, *Schreiben* und *Sprechen*."),
       ('4189', 5.67, 7.30, "Apprendre l'allemand *comme il faut* :"), ('4189', 7.58, 9.62, "pour bien le construire, il vous faut"),
       ('4189', 9.92, 11.64, "une *base solide* et travailler *tous les aspects*."),
       ('4202', 0.64, 3.55, "Le programme est sur une plateforme *100 % interactive*,"), ('4202', 3.64, 5.00, "pas comme le style *classique* :"),
       ('4202', 5.00, 6.10, "*Word*, *PDF*, noir et blanc."), ('4202', 6.16, 8.57, "Ici, vous *vivez* le cours, vous ne faites pas que le lire !"),
       ('4201', 0.56, 2.95, "Les cours se font sur *Zoom Pro*, *en direct*,"), ('4201', 3.04, 4.10, "avec *l'enregistrement* des séances :"),
       ('4201', 4.16, 6.60, "si vous êtes absents, vous pouvez les *revoir*."),
       ('4188', 0.54, 2.00, "En plus de ça, vous aurez"), ('4188', 2.00, 4.50, "un *livre pratique* conçu avec des *profs allemands*"),
       ('4188', 4.50, 6.40, "qui suit la *plateforme* en parallèle."), ('4188', 6.50, 10.93, "Vous y trouverez des *exercices*, des *activités*, du *vocabulaire* et des *résumés*"),
       ('4188', 11.23, 12.89, "pour réviser et retenir tout ce qu'on a vu."),
       ('4198', 1.17, 2.30, "Et enfin, le *plus fort* :"), ('4198', 2.36, 4.38, "vous aurez une *carte spéciale* avec le livre."),
       ('4198', 4.38, 6.95, "Si vous sentez que le groupe vous a *laissé derrière*,"), ('4198', 7.04, 10.67, "cette carte vous permet de demander une *séance individuelle*."),
       ('4187', 0.67, 3.40, "Le prof vous fait cours *seul à seul* et vous *réexplique* tout"), ('4187', 3.40, 4.36, "ce que vous n'avez pas compris,"),
       ('4187', 4.36, 7.35, "pour *rattraper votre groupe* et finir le programme avec eux."),
       ('4186', 1.28, 4.68, "Avec nous, on avance *pas à pas* pour atteindre vos *objectifs*"), ('4186', 4.97, 6.05, "et être *prêts pour l'examen*."),
       ('4186', 6.51, 9.56, "Sans tourner autour du pot : si vous voulez apprendre l'allemand"), ('4186', 9.95, 11.40, "*correctement* et *une fois pour toutes*,"),
       ('4186', 11.40, 12.29, "la destination est claire :"), ('4186', 12.55, 13.18, "*Lougha Online* !"),
       ('4199', 0.69, 3.47, "*Ravie* de vous connaître, et *à bientôt* !")]
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for c, a, b, txt in CAP:
    ws = [(p, k) for x, k in toks(txt) for p in x.split()]
    ta, tb = sh(c, a), sh(c, b); L = sum(len(p) + 2 for p, _ in ws); acc = 0; out = []
    for p, k in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k)); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
EV = dict(hello=sh('4191', 1.25), card1=sh('4191', 2.30), doc=sh('4191', 3.00), prof=sh('4191', 3.65), ligne=sh('4191', 7.00), goethe=sh('4191', 9.60),
          lougha=sh('4191', 11.90), ft=sh('4191', 13.95), profs=sh('4191', 16.20), simple=sh('4191', 19.40), intens=sh('4191', 19.80), org=sh('4191', 20.20),
          lv=sh('4190', 1.40), a1=sh('4190', 3.44), b1=sh('4190', 4.50), int=sh('4190', 5.65), att=sh('4190', 6.60), mot=sh('4190', 8.20),
          lesen=sh('4189', 2.72), hoeren=sh('4189', 3.25), schreiben=sh('4189', 3.77), sprechen=sh('4189', 4.52), base=sh('4189', 9.95), asp=sh('4189', 10.70),
          inter=sh('4202', 2.65), classic=sh('4202', 3.86), word=sh('4202', 5.00), live=sh('4202', 6.16),
          zoom=sh('4201', 1.32), direct=sh('4201', 2.20), rec=sh('4201', 3.28), revoir=sh('4201', 5.90),
          livre=sh('4188', 2.30), plat=sh('4188', 5.90), ex=sh('4188', 7.60), act=sh('4188', 8.40), voc=sh('4188', 9.33), res=sh('4188', 10.45),
          enfin=sh('4198', 1.20), carte=sh('4198', 3.00), groupe=sh('4198', 5.42), admin=sh('4198', 8.79),
          solo=sh('4187', 1.73), reexp=sh('4187', 2.81), ratt=sh('4187', 5.20),
          pas=sh('4186', 2.09), obj=sh('4186', 4.00), exam=sh('4186', 5.10), dest=sh('4186', 11.40), lo=sh('4186', 12.55),
          bye=sh('4199', 0.69), bye2=sh('4199', 2.00), speechEnd=SPEECH)
def ebk(u): u = min(1, max(0, u)); c1 = 1.7; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
FULL = [(EV['ft'] - .1, EV['ft'] + 1.6, 'ft'), (EV['a1'] - .25, EV['b1'] + .75, 'road'), (EV['word'] - .6, EV['live'] - .05, 'lesson'), (CUTS[3], CUTS[3] + 2.3, 'call'), (EV['livre'] - .15, EV['livre'] + 2.1, 'book'),
        (EV['carte'] - .15, EV['carte'] + 2.1, 'card'), (SPEECH, DUR + 1, 'end')]                  # inserts kept short (~2 s)
def hole(kind, ts, a):     # live picture window inside an insert, in 4K pixels (same motion as mg_hx.html)
    if kind == 'call': return (120, int(200 + (1 - ebk((ts - a) / .5)) * 900), 1100, 620)
EV['full'] = FULL; EV['wipes'] = [x for f in FULL for x in f[:2] if x < DUR]
json.dump(dict(caps=CAPS, ev=EV, cuts=CUTS, end=SPEECH, dur=DUR), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)

# ---------- camera: each take has its own framing (cut = change of shot), slow push inside; face never cropped ----------
FX, FY = 995, 505                                     # her face in the 1080p frame
FRAME = {'4191': 1.0, '4190': 1.12, '4189': 1.0, '4202': 1.10, '4201': 1.0, '4188': 1.10, '4198': 1.0, '4187': 1.12, '4186': 1.0, '4199': 1.08}   # wide shots: room stays visible
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def zoom_at(ts):
    c = seg(ts)[0]; c0 = sh(c, dict((x[0], x[1]) for x in CLIPS)[c]); d = ts - c0
    z = FRAME[c] * (1 + .03 * min(1, d / 9))
    return z * (1 + .025 * (1 - ss(d / .35)))         # small settle after each cut
def place(img, z):
    if abs(z - 1) < 1e-4: return img
    return cv2.warpAffine(img, np.float32([[z, 0, FX * (1 - z)], [0, z, FY * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC)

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
SFX = [(t_, 'whoosh', .18, 0) for t_ in sorted(set(CUTS + [x for f in FULL for x in f[:2] if x < SPEECH]))] + [(EV[k], 'pop', .26, f) for k, f in (('doc', 560), ('prof', 620), ('ligne', 680), ('profs', 600), ('simple', 560), ('intens', 640), ('org', 720), ('ex', 560), ('act', 620), ('voc', 680), ('res', 740), ('exam', 700), ('a1', 560), ('b1', 680), ('int', 600), ('att', 660), ('mot', 720),
       ('lesen', 520), ('hoeren', 580), ('schreiben', 640), ('sprechen', 700), ('base', 600), ('asp', 700), ('word', 500), ('rec', 600), ('revoir', 680), ('admin', 620), ('solo', 560), ('reexp', 640), ('ratt', 720))]
SFX += [(EV['goethe'] + .35, 'bell', .16, 0), (EV['lo'], 'bell', .16, 0), (EV['inter'], 'bell', .18, 0), (EV['carte'] + .2, 'bell', .16, 0), (SPEECH + .05, 'whoosh', .2, 0)]
SFX = []   # no sound effects (client request): her voice only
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
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx_h3hd.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

# ---------- picture: HDR exactly as filmed ----------
SW = 'lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
DEC = f'scale={W}:{H}:flags={SW}:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le'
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
            x, y, w, h = hl; cw = 1450; ch = int(cw * h / w); x0 = max(0, min(W - cw, FX - cw // 2)); y0 = max(0, min(H - ch, FY - int(ch * .40)))
            pic = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA); ya, yb = max(0, y), min(H, y + h)
            if yb > ya: base[ya:yb, x:x + w] = pic[ya - y:yb - y]
        img = base
    else:
        img = place(img, zoom_at(min(ts, SPEECH - .01)))
    if g is not None and g[..., 3].max() > 0:
        ys, xs = np.nonzero(g[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = g[y0:y1, x0:x1, 3:4].astype(np.float32) / 255; img = img.copy()
        img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + hlg(g[y0:y1, x0:x1, 2::-1]) * al + .5).astype(np.uint16)
    return img
if __name__ == '__main__':
    print(f'{DUR:.2f}s, {N} frames, {len(KEEPS)} pieces', CUTS)
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills_h3'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want: cv2.imwrite(os.path.join(PROJ, 'stills_h3', f'f{k / FPS:06.2f}.png'), cv2.resize((compose(k, img) >> 8).astype(np.uint8), (1920, 1080), interpolation=cv2.INTER_AREA)[..., ::-1])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', FPS_S, '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', f'scale=flags={SW}:in_range=pc:out_color_matrix=bt2020:out_range=tv,format=yuv420p10le', '-c:v', 'libx265', '-preset', 'fast', '-crf', '14',
                            '-x265-params', 'log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited', '-tag:v', 'hvc1',
                            '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(4); batch = []
    def flush():
        for out in pool.map(lambda q: compose(*q), batch): enc.stdin.write(out.tobytes())
        batch.clear()
    for k, img in frames_src():
        if k >= N: break
        batch.append((k, img.copy() if img is not None else None))
        if len(batch) == 8: flush()
    flush()
    enc.stdin.close(); enc.wait(); print('done', OUT)
