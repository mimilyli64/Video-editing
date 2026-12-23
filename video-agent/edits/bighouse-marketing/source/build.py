# Big House Marketing reels, in the Big House house style (blue-violet identity, word-by-word uppercase captions with gradient chips,
# letter-by-letter Anton titles, glass cards, logo badge, end screen). No sound effects, no emojis, nothing written on the face.
#   python3 build.py <a|b> [--frames t1,t2,...]   (t = short seconds: writes stills only)
# Takes: video-agent/takes/bighouse2/<a|b>/take.mov (iPhone HEVC 2160x3840 60 fps, SDR bt709). Colours untouched (bt709 both ways).
# Cuts: silences (silencedetect -35 dB) of 0.3 s or more, keeping 0.12 s after the last word and 0.08 s before the next. Jump cuts alternate
# the framing 1.00 / 1.08 around the face, plus short punch-ins on key words.
import os, sys, json, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
V = sys.argv[1]
TAKE = os.path.join(PROJ, '..', '..', 'takes', 'bighouse2', V, 'take.mov')
WD = os.path.join(PROJ, 'assets', V); os.makedirs(WD, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000
BW, BH = 1296, 2304                       # decode size (1.2x), so zoomed frames stay sharp

SPEC = {
 'a': dict(out='BigHouse-Marketing-Systeme-complet.mp4', start=0.0, end=53.70, face=(540, 690),
   sil=[(3.36, 3.93), (4.40, 4.91), (10.60, 11.21), (13.45, 13.94), (22.53, 23.07), (25.60, 25.97), (26.38, 26.84), (31.50, 36.18),
        (38.18, 38.48), (41.14, 41.87), (44.65, 45.09), (47.29, 48.04)],   # (31.50, 36.18) also drops her first take of the website sentence
   punch=[3.92, 12.16, 19.96, 27.64, 37.22, 41.98, 45.79, 48.04],
   caps=[(0.09, "On pense souvent que"), (0.82, "*Big House Marketing*"), (1.62, "s'occupe uniquement"), (2.50, "des *réseaux sociaux*"),
         (3.92, "Eh bien *non* !"), (4.96, "Nous sommes votre partenaire"), (6.47, "*marketing* et *croissance*"), (7.79, "pour les entreprises"),
         (8.88, "qui veulent vraiment"), (9.86, "se *développer*."), (11.24, "Bien sûr, nous gérons"), (11.95, "vos *réseaux sociaux* :"),
         (13.37, "*stratégie*,"), (14.08, "*tournage*,"), (14.79, "création de *contenu*,"), (16.26, "mais c'est uniquement"), (17.17, "*une partie*"),
         (17.61, "de ce qu'on fait."), (18.46, "Nous lançons également"), (19.76, "vos *campagnes publicitaires*"), (21.40, "sur *Meta* et *Google*"),
         (22.46, "pour vous rapporter"), (23.71, "régulièrement"), (24.67, "des *prospects qualifiés*."), (26.60, "Nous optimisons"),
         (27.33, "votre *référencement*"), (28.59, "pour que vous soyez *visible*"), (29.85, "quand on recherche"), (30.84, "vos services."),
         (36.16, "Et nous créons"), (36.58, "des *sites performants*"), (38.06, "qui transforment"), (39.21, "les *visiteurs*"), (40.14, "en *clients*."),
         (41.98, "La vraie *croissance*"), (42.20, "ne vient pas uniquement"), (43.42, "des publications."), (45.08, "Elle repose sur"),
         (45.62, "un *système complet*."), (48.04, "Envoyez-nous un message"), (48.78, "pour qu'on puisse gérer"), (50.21, "votre *marketing*"),
         (51.14, "de *A à Z*."), (51.95, "")]),
 'b': dict(out='BigHouse-Marketing-Rien-ne-se-passe.mp4', start=0.0, end=20.40, face=(540, 800),
   sil=[(3.72, 4.22), (8.77, 9.30)],
   punch=[2.95, 4.18, 7.31, 10.36, 14.96, 16.28],
   caps=[(0.0, "Tu postes du *contenu*"), (1.04, "*tous les jours*"), (1.53, "sur les réseaux sociaux,"), (2.48, "mais il n'y a"), (2.95, "*rien* qui se passe :"),
         (4.18, "pas de *commentaires*,"), (4.87, "pas de *likes*,"), (5.53, "pas de *clients*."), (6.38, "Alors il te faut"), (7.31, "*Big House*"),
         (7.89, "dans ta vie !"), (9.32, "Nous, on s'occupe"), (10.00, "de la *stratégie*,"), (11.18, "du *contenu*,"), (12.12, "on vient faire"),
         (12.96, "des *shootings* chez toi"), (14.30, "parce qu'on sait"), (14.96, "*exactement* ce qui marche."), (16.28, "Envoie-nous un message"),
         (17.23, "en *DM*"), (17.33, "et on s'occupe"), (17.95, "de tes *réseaux*."), (18.85, "")]),
}[V]
OUT = os.path.join(PROJ, 'output', SPEC['out']); os.makedirs(os.path.dirname(OUT), exist_ok=True)

# ---------- cut ----------
SEG, cur = [], SPEC['start']
for s0, s1 in SPEC['sil']:
    a, b = s0 + .12, s1 - .08
    if b - a > .12: SEG.append((cur, a)); cur = b
SEG.append((cur, SPEC['end']))
KEEPS, t = [], 0.0
for a, b in SEG: KEEPS.append([round(a, 3), round(b, 3), round(t, 3)]); t += b - a
DUR = t; N = int(round(DUR * FPS))
def to_src(ts):
    k = KEEPS[0]
    for q in KEEPS:
        if ts >= q[2]: k = q
    return min(k[1], k[0] + ts - k[2])
def seg_of(ts):
    i = 0
    for j, q in enumerate(KEEPS):
        if ts >= q[2]: i = j
    return i

# ---------- captions: word start times from whisper (words.json), spread when missing ----------
WS = [(x['offsets']['from'] / 1000, x['text'].strip()) for x in json.load(open(os.path.join(os.path.dirname(TAKE), 'w.json')))['transcription'] if x['text'].strip()]
def toks(s):
    out = []
    for m in __import__('re').finditer(r'\*([^*]+)\*|(\S+)', s):
        out.append((m.group(1), 1) if m.group(1) else (m.group(2), 0))
    return out
CAPS = []
for i, (s, txt) in enumerate(SPEC['caps']):
    e = SPEC['caps'][i + 1][0] if i + 1 < len(SPEC['caps']) else SPEC['end']
    if not txt: CAPS.append(dict(a=s, b=e, w=[])); continue
    tk = toks(txt); words = [w for w in WS if s - .05 <= w[0] < e - .05]
    nw = [len(t[0].split()) for t in tk]; out, wi = [], 0
    for (t_, k), n in zip(tk, nw):
        st = words[wi][0] if wi < len(words) else (out[-1]['t'] + .15 if out else s)
        out.append(dict(t=round(max(st, s), 3), x=t_, k=k)); wi += n
    for j in range(1, len(out)): out[j]['t'] = max(out[j]['t'], out[j - 1]['t'] + .06)
    out[0]['t'] = s
    CAPS.append(dict(a=s, b=e, w=out))
json.dump(dict(v=V, keeps=KEEPS, caps=CAPS, end=SPEC['caps'][-1][0]), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)

# ---------- framing ----------
def zoom_at(ts):
    z = 1.0 if seg_of(ts) % 2 == 0 else 1.08
    s = to_src(ts)
    for p in SPEC['punch']:
        d = s - p
        if 0 <= d < .1: z *= 1 + .06 * (d / .1)
        elif .1 <= d < .55: z *= 1 + .06 * (1 - (d - .1) / .45) ** 2
    return z
FX, FY = SPEC['face']
def place(img, z):
    s = W / BW * z; tx = FX - s * FX / (W / BW); ty = FY - s * FY / (W / BW)
    tx = min(0, max(W - s * BW, tx)); ty = min(0, max(H - s * BH, ty))
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_LANCZOS4)

# ---------- audio: her voice only ----------
def rd(path, extra=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', extra] if extra else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
def lufs(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e[e.rindex('I:'):].split()[1])
def audio():
    src = rd(TAKE, 'highpass=f=70'); L = int(DUR * SR); v = np.zeros((L + SR, 2), np.float32); f = int(.012 * SR)
    for a, b, o in KEEPS:
        x = src[int(a * SR):int(b * SR)].copy(); r = np.linspace(0, 1, f)[:, None]; x[:f] *= r; x[-f:] *= r[::-1]
        i = int(o * SR); v[i:i + len(x)] += x
    wr(os.path.join(WD, 'v0.wav'), v[:L])
    g = -14.2 - lufs(os.path.join(WD, 'v0.wav'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(WD, 'v0.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.79:level=false', '-ar', str(SR), os.path.join(WD, 'mix.wav')], check=True)

# ---------- overlay ----------
def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::4] for i in range(4)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
    for p in ps: assert p.wait() == 0

# ---------- picture ----------
DEC = f'fps={FPS},scale={BW}:{BH}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_color_matrix=bt709:out_range=pc,format=rgb24'
def frames_src():
    for a, b, o in KEEPS:
        n0, n1 = int(round(o * FPS)), int(round((o + b - a) * FPS)); n = min(n1, N) - n0
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', TAKE, '-frames:v', str(n), '-vf', DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        last = None
        for j in range(n):
            buf = p.stdout.read(BW * BH * 3)
            if len(buf) == BW * BH * 3: last = np.frombuffer(buf, np.uint8).reshape(BH, BW, 3)
            yield n0 + j, last
        p.kill()
def compose(k, img):
    img = place(img, zoom_at(k / FPS))
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g[..., 3].max() > 0:
        al = g[..., 3:4].astype(np.float32) / 255; img = (img * (1 - al) + g[..., 2::-1] * al + .5).astype(np.uint8)
    return img
if __name__ == '__main__':
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
        for k, img in frames_src():
            if k in want: cv2.imwrite(os.path.join(PROJ, 'stills', f'{V}{k / FPS:06.2f}.jpg'), compose(k, img)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    print(f'{V}: {DUR:.2f}s, {N} frames, {len(KEEPS)} pieces'); audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', 'scale=in_color_matrix=bt709:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if k >= N: break
        enc.stdin.write(compose(k, img).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
