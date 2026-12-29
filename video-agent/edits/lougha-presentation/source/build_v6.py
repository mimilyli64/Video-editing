# Lougha Online - teacher presentation, VERTICAL reel v4: the complete vertical shoot (11 takes, second iPhone), same look as v3
# full-screen motion-design inserts (phone profile with her live picture, fast-track lane, level road, interactive lesson, live class grid),
# Lougha wipes between scenes. python3 build_x.py [--frames t1,t2,...]  (t = output seconds: stills only)
# Takes: video-agent/takes/lougha-pres/{4182,4183,4200,4185,4184,4197,4196,4195,4194,4193,4192}.mov (iPhone HEVC HLG 10-bit bt2020, filmed vertical, 59.94 fps).
# HDR kept exactly as filmed (HLG bt2020 10-bit, 59.94 fps, no tone mapping, no grade). HD 1080x1920 out, decoded from 4K at 1.5x so tighter framings stay sharp.
# Wide shot -> each cut gets its own framing on her (gentle, never a tight face crop). French captions (she speaks darija + French).
import os, sys, json, re, subprocess, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
TD = os.path.join(PROJ, '..', '..', 'takes', 'lougha-pres')
WD = os.path.join(PROJ, 'assets_v6'); os.makedirs(WD, exist_ok=True)
OUT = os.path.join(PROJ, 'output', 'Lougha-Presentation-Vertical-v5-AR.mp4'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H, BW, BH, SR = 1080, 1920, 2160, 3840, 48000
FPS_S = '60000/1001'; FPS = 60000 / 1001
CLIPS = [('4182', 1.05, 10.30), ('4183', 0.72, 11.67), ('4200', 2.55, 11.40), ('4185', 0.90, 11.90), ('4184', 0.75, 9.65), ('4197', 0.72, 7.15),
         ('4196', 0.72, 13.50), ('4195', 0.97, 11.68), ('4194', 1.25, 8.62), ('4193', 0.75, 12.76), ('4192', 0.70, 3.90)]
HORIZ = set()   # every passage now exists as a vertical take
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

# Arabic captions (Algerian darija as she speaks it, Arabic script; brand, levels and German words kept in Latin)
CAP = [('4182', 1.15, 2.90, "مرحبا أحبابي، أنا *أسماء*،"), ('4182', 3.00, 5.00, "*طبيبة عامة* *وأستاذة لغة ألمانية*."),
       ('4182', 5.00, 8.90, "عندي *خبرة* في تدريس اللغة الألمانية، سواء *أونلاين* ولا *حضوري*،"), ('4182', 9.00, 10.18, "وتحصلت على شهادة *Goethe-Zertifikat*."),
       ('4183', 0.83, 2.57, "واليوم راني معاكم في *Lougha Online*"), ('4183', 2.57, 5.66, "بأقوى برنامج لتعلم اللغة الألمانية: *Fast Track*،"),
       ('4183', 5.93, 9.40, "مطوّر بالتعاون مع *أساتذة ألمان* لتعلم اللغة الألمانية"), ('4183', 9.45, 11.56, "بطريقة *سهلة*، *مكثفة* *ومنظمة*."),
       ('4200', 2.65, 4.42, "رح نقراو *زوج مستويات* بلا توقف:"), ('4200', 4.67, 7.00, "*A1 + A2* ولا *B1 + B2*،"),
       ('4200', 7.00, 8.90, "بلا *انقطاع*، بلا *انتظار*،"), ('4200', 9.00, 11.29, "وبلا ما تفقدو *الموتيفاسيون* تاعكم."),
       ('4185', 1.00, 2.70, "رح نخدمو معاكم على *كامل المهارات*:"), ('4185', 2.77, 5.29, "*Lesen*، *Hören*، *Schreiben* و *Sprechen*."),
       ('4185', 5.57, 7.50, "تعلم اللغة الألمانية *كيما يلزم*:"), ('4185', 7.56, 9.21, "باش تبنيها بطريقة صحيحة، لازم"),
       ('4185', 9.57, 11.77, "يكون عندك *أساس قوي* ونخدمو على *كامل الجوانب*."),
       ('4184', 0.83, 3.70, "البرنامج تاعنا مخدوم على بلاتفورم *100% تفاعلية*،"), ('4184', 4.26, 5.60, "ماشي كيما الستيل *الكلاسيكي*:"),
       ('4184', 5.60, 7.00, "*Word*، *PDF*، أبيض وأسود."), ('4184', 7.14, 9.53, "هنا رايحين *تعيشو* الدرس، ماشي غير تقراوه!"),
       ('4197', 0.83, 2.24, "والدراسة عبر *Zoom Pro*،"), ('4197', 2.56, 3.33, "*مباشرة*،"), ('4197', 3.34, 4.38, "ومع *تسجيل* الحصص:"),
       ('4197', 4.38, 7.04, "إذا غبتو ولا حبيتو تراجعو، تقدرو *تعاودو تشوفوهم*."),
       ('4196', 0.83, 2.38, "وزيد على هذا، رح يكون عندكم"), ('4196', 2.38, 5.23, "*كتاب تطبيقي* مخدوم بالتعاون مع *أساتذة ألمان*"),
       ('4196', 5.23, 6.92, "ويمشي بالتوازي مع *البلاتفورم*."), ('4196', 6.92, 11.10, "تلقاو فيه *تمارين*، *أنشطة*، *مفردات* *وملخصات*"),
       ('4196', 11.18, 13.38, "باش نراجعو ونثبتو كامل واش قرينا."),
       ('4195', 1.08, 2.44, "وأخيرا، *الأقوى*:"), ('4195', 2.44, 5.06, "رح تكون عندكم *بطاقة خاصة* تجيكم مع الكتاب."),
       ('4195', 5.06, 7.85, "إذا حسيت بلي الغروب تاعك *خلاك لور*،"), ('4195', 8.10, 11.56, "هاد البطاقة تسمحلك تطلب *حصة فردية*."),
       ('4194', 1.37, 4.10, "الأستاذ رح يقريك *وحدك* *ويعاود يشرحلك* كامل"), ('4194', 4.12, 5.38, "النقاط اللي ما فهمتهمش،"),
       ('4194', 5.38, 8.51, "باش تقدر *تلحق بالمجموعة* تاعك وتكمل معاهم البرنامج."),
       ('4193', 0.85, 4.11, "معانا رح تمشيو *خطوة بخطوة* حتى تحققو *الهدف* تاعكم"), ('4193', 4.11, 5.53, "وتكونو *مستعدين للامتحان*."),
       ('4193', 5.88, 9.60, "بلا ما نطولو عليكم: إذا حابين تتعلمو اللغة الألمانية"), ('4193', 9.60, 10.60, "*بطريقة صحيحة* *ولمرة وحدة*،"),
       ('4193', 10.60, 11.56, "الوجهة واضحة:"), ('4193', 12.00, 12.64, "*Lougha Online*!"),
       ('4192', 0.81, 3.78, "*تشرفت* بمعرفتكم، *ونتلاقاو قريب*!")]
CAP.sort(key=lambda x: [c for c, _, _ in CLIPS].index(x[0]) * 100 + x[1])
def toks(s): return [((m.group(1), 1) if m.group(1) else (m.group(2), 0)) for m in re.finditer(r'\*([^*]+)\*|(\S+)', s)]
CAPS = []
for c, a, b, txt in CAP:
    ws0 = [(p, k) for x, k in toks(txt) for p in x.split()]; ws = []
    for p, k in ws0:
        if ws and re.fullmatch('[،,.:!?؟]+', p): ws[-1] = (ws[-1][0] + p,) + ws[-1][1:]; continue
        lat = not re.search('[\u0621-\u064A]', p)
        if lat and ws and ws[-1][2] and ws[-1][1] == k and not re.search('[،,.:!]$', ws[-1][0]): ws[-1] = (ws[-1][0] + ' ' + p, k, True)
        else: ws.append((p, k, lat))
    ta, tb = sh(c, a), sh(c, b); L = sum(len(w[0]) + 2 for w in ws); acc = 0; out = []
    for p, k, lat in ws: out.append(dict(t=round(ta + (tb - ta) * .85 * acc / L, 3), x=p, k=k, l=int(lat))); acc += len(p) + 2
    CAPS.append(dict(a=ta, b=tb, w=out))
for i, c in enumerate(CAPS): c['b'] = CAPS[i + 1]['a'] if i + 1 < len(CAPS) and CAPS[i + 1]['a'] - c['b'] < .6 else c['b'] + .25
E = [('name', '4182', 2.66), ('doc', '4182', 3.20), ('prof', '4182', 4.06), ('ligne', '4182', 7.20), ('goethe', '4182', 9.60), ('introEnd', '4182', 10.18),
     ('lougha', '4183', 1.96), ('ft', '4183', 4.78), ('profs', '4183', 7.11), ('simple', '4183', 10.00), ('intens', '4183', 10.35), ('org', '4183', 10.80), ('ftEnd', '4183', 11.56),
     ('lv', '4200', 2.80), ('a1', '4200', 4.25), ('b1', '4200', 6.28), ('int', '4200', 7.32), ('att', '4200', 8.33), ('mot', '4200', 10.00), ('lvEnd', '4200', 11.29),
     ('inter', '4184', 2.99), ('classic', '4184', 5.09), ('word', '4184', 5.60), ('live', '4184', 7.14), ('plEnd', '4184', 9.53),
     ('zoom', '4197', 1.37), ('direct', '4197', 2.66), ('rec', '4197', 3.50), ('revoir', '4197', 6.30), ('zEnd', '4197', 7.04), ('bye', '4192', 0.81)]
EV = {k: sh(c, s) for k, c, s in E}; EV['speechEnd'] = SPEECH
E2 = [('hello', '4182', 1.15), ('card1', '4182', 2.66), ('arTxt', '4182', 3.00), ('l1', '4182', 3.20), ('l2', '4182', 7.20), ('l3', '4182', 9.60),
      ('bye2', '4192', 2.25), ('lesen', '4185', 2.77), ('hoeren', '4185', 3.20), ('schreiben', '4185', 3.75), ('sprechen', '4185', 4.33),
      ('base', '4185', 9.60), ('asp', '4185', 10.80), ('enfin', '4195', 1.08), ('carte', '4195', 3.28), ('groupe', '4195', 6.16), ('admin', '4195', 9.54),
      ('solo', '4194', 2.36), ('reexp', '4194', 3.40), ('ratt', '4194', 6.20),
      ('livre', '4196', 2.40), ('plat', '4196', 6.24), ('ex', '4196', 7.96), ('act', '4196', 8.68), ('voc', '4196', 9.32), ('res', '4196', 10.61),
      ('pas', '4193', 1.80), ('obj', '4193', 3.42), ('exam', '4193', 4.98), ('dest', '4193', 10.60), ('lo', '4193', 12.00)]
EV.update({k: sh(c, s) for k, c, s in E2})
FULL = [(EV['ft'] - .1, EV['ft'] + 1.6, 'ft'), (EV['a1'] - .25, min(EV['b1'] + .75, EV['a1'] + 2.1), 'road'),
        (EV['word'] - .6, EV['live'] - .05, 'lesson'), (CUTS[4], EV['direct'] + .7, 'call'), (EV['livre'] - .15, EV['livre'] + 2.1, 'book'), (EV['carte'] - .15, EV['carte'] + 2.1, 'card'), (SPEECH, DUR + 1, 'end')]   # inserts kept short (~2 s)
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
SFX = [(t_, 'whoosh', .2, 0) for t_ in sorted(set(CUTS + [x for f in FULL for x in f[:2] if x < SPEECH]))] + [(EV[k], 'pop', .24, f) for k, f in (('ex', 560), ('act', 620), ('voc', 680), ('res', 740), ('exam', 700), ('lesen', 520), ('hoeren', 580), ('schreiben', 640), ('sprechen', 700), ('admin', 620), ('solo', 560), ('reexp', 640), ('ratt', 720), ('name', 600), ('doc', 560), ('prof', 620), ('ligne', 680), ('ft', 520),
       ('simple', 600), ('intens', 660), ('org', 720), ('a1', 560), ('b1', 680), ('int', 600), ('att', 660), ('mot', 720), ('word', 500), ('direct', 620), ('rec', 680), ('revoir', 740))]
SFX += [(EV['lo'], 'bell', .16, 0), (EV['carte'] + .2, 'bell', .16, 0), (EV['goethe'], 'bell', .16, 0), (EV['inter'], 'bell', .16, 0), (SPEECH + .05, 'whoosh', .2, 0)]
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

def overlay(frames=None):
    gd = os.path.join(WD, 'gfx'); idx = frames if frames is not None else list(range(N))
    if frames is None: shutil.rmtree(gd, ignore_errors=True)
    os.makedirs(gd, exist_ok=True); chunks = [idx[i::6] for i in range(6)]
    ps = [subprocess.Popen(['node', os.path.join(HERE, 'gfx_v6.cjs'), os.path.join(WD, 'gfx.json'), gd, str(FPS), ','.join(map(str, c))]) for c in chunks if c]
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
        overlay(want); os.makedirs(os.path.join(PROJ, 'stills_v6'), exist_ok=True)
        for k, img in frames_src(want):
            if k in want and img is not None: cv2.imwrite(os.path.join(PROJ, 'stills_v6', f'f{k / FPS:06.2f}.png'), (compose(k, img) >> 8).astype(np.uint8)[..., ::-1])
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
