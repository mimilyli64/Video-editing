# Big House Promo reels, in the usual Big House style (blue -> violet identity, word-by-word uppercase captions with gradient chips,
# letter-by-letter Anton titles, glass cards, logo badge, end screen). No sound effects, no emojis, no music, nothing written on faces.
#   python3 build.py <3209|3210|3211|3213|3214> [--frames t1,t2,...]   (t = output seconds: writes stills only)
# Takes: video-agent/takes/bighouse3/<id>/take.mov (iPhone HEVC HLG 10-bit, 60 fps). Kept HDR exactly as filmed (HLG bt2020 10-bit, 60 fps out),
# no grading, no sharpening. 1080p takes are used 1:1 (no zoom, so no upscaling); 4K takes get the usual 1.00/1.08 jump-cut framing.
# Cuts: only the kept ranges (retakes and crew chatter removed), then every silence of 0.3 s or more inside them, keeping 0.12 s after
# the last word and 0.08 s before the next.
import os, sys, json, subprocess, shutil, re, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
V = sys.argv[1]
TD = os.path.join(PROJ, '..', '..', 'takes', 'bighouse3', V); TAKE = os.path.join(TD, 'take.mov')
WD = os.path.join(PROJ, 'assets', V); os.makedirs(WD, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 60, 48000   # 60 fps like the iPhone takes

SPEC = {
 '3209': dict(out='BigHouse-Promo-Artistes.mp4', keep=[(1.90, 34.23), (35.93, 39.38)], hd=False, face=(540, 520), capy=1200,
   caps=["Aujourd'hui,", "beaucoup *d'artistes*", "ont du *talent*,", "mais malheureusement,",
         "ils n'arrivent pas", "à se faire *connaître*.", "Aujourd'hui, si tu nous", "fais *confiance*,",
         "on peut rendre", "tes vidéos *virales*", "via le *clipping*.", "On gère toutes",
         "les *stratégies marketing*,", "toutes les *campagnes ADS*,", "que ce soit *Meta*", "ou *TikTok*,",
         "*YouTube* aussi.", "Pour le *playlisting*,", "ne t'inquiète pas,", "on peut te donner",
         "des accès sur des", "*big playlists*", "selon ton *budget*", "ou alors des plus",
         "*petites* ou *moyennes*", "playlists.", "En tout cas,", "tu peux nous faire",
         "*confiance*,", "ça peut *streamer*", "et ça peut rendre", "toutes tes vidéos",
         "et tes clips *virales*.", "Tu veux avoir plus", "de *visibilité* ?", "Surtout, n'hésite pas,",
         "écris-nous en *DM*."]),
 '3210': dict(out='BigHouse-Promo-De-retour.mp4', keep=[(0.0, 13.60), (15.60, 26.54)], hd=False, face=(540, 560), capy=1200,
   caps=["Yo, l'équipe,", "on est *de retour* !", "Tu nous connais déjà,", "tu connais nos *campagnes*.",
         "*TikTok*,", "*ADS*,", "*Meta ADS*,", "~ *playlists*,", "*Spotify*, etc.",
         "Aujourd'hui, on a rajouté", "quelques *services*", "comme le *RP*,", "la *prise de parole*,",
         "le *clipping*.", "Tu peux nous faire", "*confiance*", "comme tu l'as déjà fait.",
         "Si tu ne nous connais pas,", "essaye de nous *écrire*.", "*Shannon* vous répondra",
         "directement.", "Merci.", "Ce sera avec plaisir.", "Tu veux être *découvert*",
         "par un plus *large public* ?", "N'hésite pas à nous", "envoyer un *DM*,", "je te répondrai vite."]),
 '3211': dict(out='BigHouse-Promo-60-euros.mp4', keep=[(34.55, 40.36)], cut_from=36.6, hd=True, face=(540, 700), capy=1200,
   ws=[(36.75, 'Autrement'), (37.15, 'dit,'), (37.88, 'pour'), (38.08, '60'), (38.38, 'euros,'), (39.08, 'tu'), (39.18, 'as'), (39.30, 'une'),
       (39.42, 'campagne'), (39.78, 'chez'), (39.92, 'Big'), (40.05, 'House.')],
   caps=["Autrement dit,", "pour *60 euros*,", "tu as une *campagne*", "chez *Big House*."]),
 '3213': dict(out='BigHouse-Promo-Clipping.mp4', keep=[(0.50, 15.16)], hd=True, face=(540, 640), capy=1200,
   caps=["Chez *Big House Promo*,", "on t'aide à te *structurer*", "et à bâtir ta *carrière*", "à travers *Spotify*,",
         "*TikTok*,", "*YouTube*", "et surtout depuis", "notre *nouveau service*,", "le service de *clipping*.",
         "Avec ça, tu vas pouvoir", "*péter les scores*.", "Tu veux *exploser* ?", "Viens nous *DM* !"]),
 '3214': dict(out='BigHouse-Promo-360.mp4', keep=[(0.79, 6.08), (19.44, 36.64), (55.15, 57.73)], hd=True, face=(540, 600), capy=1200,
   caps=["Tu veux être *structuré*,", "bâtir ta *carrière*,", "être bien *accompagné* ?", "C'est *l'endroit* qu'il te faut.",
         "Chez *Big House Promo*,", "on aide à te faire connaître", "du *grand public*", "à travers *Spotify*,",
         "*YouTube*,", "*TikTok*", "et avec notre *nouveau service*", "*Clipping*.", "T'inquiète pas",
         "qu'on va te faire *péter*.", "Nous faisons tout ce qui est", "*RP*, etc.", "*Big House Promo*,",
         "c'est du *360*.", "Viens me *DM*,", "je te contacterai.", "Pour me contacter,",
         "tu as juste à remplir", "le petit *formulaire* en bas."]),
}[V]
OUT = os.path.join(PROJ, 'output', SPEC['out']); os.makedirs(os.path.dirname(OUT), exist_ok=True)
HD = SPEC['hd']; BW, BH = (1620, 2880) if HD else (W, H)   # 4K takes: decode at 1.5x so the tight framings stay sharp

# ---------- silences (from the sound) ----------
e = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(TD, 'a16.wav'), '-af', 'silencedetect=n=-38dB:d=0.18', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
SIL = list(zip(ss, se))
# ---------- cut ----------
SEG = []
for k0, k1 in SPEC['keep']:
    cur = k0
    for s0, s1 in SIL:
        a, b = max(s0 + .08, k0), min(s1 - .06, k1)
        if a < SPEC.get('cut_from', 0) or a <= cur or b >= k1: continue
        if b - a > .08: SEG.append((cur, a)); cur = b
    SEG.append((cur, k1))
TAIL = 1.3; SEG[-1] = (SEG[-1][0], SEG[-1][1] + TAIL)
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

# ---------- captions: caption texts in order, each word timed from al.json (speech stretches transcribed one by one, see align.py)
# or from the hand list 'ws'; a caption word is matched to the next transcribed word with the same spelling (looking a few words ahead).
WS = SPEC.get('ws') or [tuple(x) for x in json.load(open(os.path.join(TD, 'al.json')))]
nz = lambda w: re.sub(r"[^a-z0-9']", '', __import__('unicodedata').normalize('NFD', w.lower().replace('\u2019', "'")).encode('ascii', 'ignore').decode())
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS, wi, prev = [], 0, SPEC['keep'][0][0]
for txt in SPEC['caps']:
    out = []
    for t_, k in toks(txt):
        if t_ == '~': wi += 1; continue
        if not re.search(r'\w', t_):
            if out and t_ in ('?', '!'): out[-1]['x'] += '\u00a0' + t_
            continue
        st = None
        for p in t_.split():
            for j in range(wi, min(wi + 5, len(WS))):
                if nz(WS[j][1]) == nz(p): st = WS[j][0] if st is None else st; wi = j + 1; break
            else:
                if st is None: st = prev + .15
        prev = st; out.append(dict(t=round(st, 3), x=t_, k=k))
    for j in range(1, len(out)): out[j]['t'] = max(out[j]['t'], out[j - 1]['t'] + .06)
    CAPS.append(dict(a=out[0]['t'], w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) else SPEC['keep'][-1][1]
END = SPEC['keep'][-1][1]
json.dump(dict(v=V, keeps=KEEPS, caps=CAPS, end=END, capy=SPEC['capy']), open(os.path.join(WD, 'gfx.json'), 'w'), ensure_ascii=False)
for c in CAPS: print(f"{c['a']:6.2f} " + ' '.join(f"{w['x']}@{w['t']:.2f}" for w in c['w']))

# ---------- framing: a new framing on every cut and every ~2 s (wide / tight / very tight), a quick snap-in at the start of
# each shot, a slow push during it, and a punch-in on every highlighted word. Picture only; colours untouched.
PUNCH = {'3211': [37.88], '3213': [1.97, 12.13, 13.69], '3214': [5.12, 19.44, 28.6, 33.6]}.get(V, [])
def to_out(sv):
    for a, b, o in KEEPS:
        if a - 1e-3 <= sv <= b: return o + sv - a
    return None
WT = sorted(w['t'] for c in CAPS for w in c['w'])
SHOTS = []
for a, b, o in KEEPS:
    SHOTS.append(o); last = a
    for wt in WT:
        if wt - last >= 1.7 and b - wt >= 1.0 and wt > a: SHOTS.append(o + wt - a); last = wt
SHOTS = sorted(set(round(x, 3) for x in SHOTS))
PUN = sorted(set([to_out(w['t']) for c in CAPS for w in c['w'] if w['k']] + [to_out(p) for p in PUNCH]) - {None})
PUN = [p for p in PUN if min(abs(p - x) for x in SHOTS) > .35]
LEV = [1.0, 1.3, 1.15, 1.3, 1.0, 1.15] if HD else [1.0, 1.1, 1.0, 1.1]
eo = lambda u: 1 - (1 - min(1, max(0, u))) ** 3
def zoom_at(ts):
    i = max(j for j, x in enumerate(SHOTS) if x <= ts + 1e-6); d = ts - SHOTS[i]
    z = LEV[i % len(LEV)] * (1 + .07 * (1 - eo(d / .22))) * (1 + .025 * min(d, 2.5) / 2.5)
    for p in PUN:
        q = ts - p
        if 0 <= q < .07: z *= 1 + .06 * (q / .07)
        elif .07 <= q < .4: z *= 1 + .06 * (1 - (q - .07) / .33) ** 2
    return z
print('shots', len(SHOTS), 'punches', len(PUN))
FX, FY = SPEC['face']
def place(img, z):
    if BW == W and z == 1.0: return img
    s = W / BW * z; tx = FX - s * FX / (W / BW); ty = FY - s * FY / (W / BW)
    tx = min(0, max(W - s * BW, tx)); ty = min(0, max(H - s * BH, ty))
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_LANCZOS4)

# ---------- audio: the voices only ----------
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
        if b > SPEC['keep'][-1][1]: x = x[:int((SPEC['keep'][-1][1] - a) * SR)]; x[-f:] *= np.linspace(1, 0, f)[:, None]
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
# The image stays HDR exactly as filmed (HLG, bt2020, 10-bit): only YUV -> 16-bit RGB -> YUV, no tone mapping, no grading.
SW = 'lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
DEC = f'fps={FPS},scale={BW}:{BH}:flags={SW}:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le'
# graphics are drawn in sRGB: put them in the same HLG space, white at HDR reference white (203 nits = 75 % HLG signal)
_l = np.arange(256) / 255.; _l = np.where(_l <= .04045, _l / 12.92, ((_l + .055) / 1.055) ** 2.4).astype(np.float32)
_M = np.array([[.6274, .3293, .0433], [.0691, .9195, .0114], [.0164, .0880, .8956]], np.float32)
def hlg(rgb8):
    e = np.clip(_l[rgb8] @ _M.T * .2651, 1e-6, 1)
    a, b, c = .17883277, .28466892, .55991073
    return np.where(e <= 1 / 12, np.sqrt(3 * e), a * np.log(np.maximum(12 * e - b, 1e-6)) + c) * 65535
def frames_src(only=None):
    for a, b, o in KEEPS:
        n0, n1 = int(round(o * FPS)), int(round((o + b - a) * FPS)); n = min(n1, N) - n0
        if only is not None and not any(n0 <= k < n0 + n for k in only): continue
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', TAKE, '-frames:v', str(n), '-vf', DEC, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        last = None
        for j in range(n):
            buf = p.stdout.read(BW * BH * 6)
            if len(buf) == BW * BH * 6: last = np.frombuffer(buf, np.uint16).reshape(BH, BW, 3)
            yield n0 + j, last
        p.kill()
def compose(k, img):
    img = place(img, zoom_at(k / FPS))
    g = cv2.imread(os.path.join(WD, 'gfx', f'{k:05d}.png'), cv2.IMREAD_UNCHANGED)
    if g is not None and g[..., 3].max() > 0:
        ys, xs = np.nonzero(g[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = g[y0:y1, x0:x1, 3:4].astype(np.float32) / 255; img = img.copy()
        img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - al) + hlg(g[y0:y1, x0:x1, 2::-1]) * al + .5).astype(np.uint16)
    return img
if __name__ == '__main__':
    print(f'{V}: {DUR:.2f}s, {N} frames, {len(KEEPS)} pieces', [tuple(k[:2]) for k in KEEPS])
    if '--frames' in sys.argv:
        want = [int(round(float(x) * FPS)) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want: cv2.imwrite(os.path.join(PROJ, 'stills', f'{V}-{k / FPS:06.2f}.png'), compose(k, img)[..., ::-1])
        sys.exit()
    audio(); print('audio ok'); overlay(); print('overlay ok')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(WD, 'mix.wav'),
                            '-vf', f'scale=flags={SW}:in_range=pc:out_color_matrix=bt2020:out_range=tv,format=yuv420p10le', '-c:v', 'libx265', '-preset', 'medium', '-crf', '14',
                            '-x265-params', 'log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited', '-tag:v', 'hvc1',
                            '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                            '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k, img in frames_src():
        if k >= N: break
        enc.stdin.write(compose(k, img).tobytes())
    enc.stdin.close(); enc.wait(); print('done', OUT)
