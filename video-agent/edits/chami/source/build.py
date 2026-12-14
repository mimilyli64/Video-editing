# Tonton Chami reels: voice pieces cut from the rushes (silences trimmed), b-roll cutaways, punch-in jump cuts,
# HTML overlay (captions, hook, tags, product names, end card with the logo), music bed under the voice.
#   python3 -I build.py <reel> [--draft] [--frames a,b,c]
import sys, os, json, subprocess, glob, shutil, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from specs import REELS
RAW = os.path.join(HERE, '../../../takes/chami/raw'); OUTD = os.path.join(HERE, '../output')
WORK = os.environ.get('CHAMI_WORK', '/tmp/claude-0/s/785251300814/scratchpad/chami/work')
MUSIC = os.environ.get('CHAMI_MUSIC', '/tmp/claude-0/s/785251300814/scratchpad/chami/music')
FPS, W, H, SR = 25, 1080, 1920, 48000
DW, DH = 1242, 2208            # decode size: 15 % headroom for zooms, still sharp (source is 1728x3072)
name = sys.argv[1]; R = REELS[name]; draft = '--draft' in sys.argv
wd = os.path.join(WORK, name); os.makedirs(wd, exist_ok=True)
clipf = lambda c: glob.glob(os.path.join(RAW, f'*_0{c}_D.MP4'))[0]

# ---------- audio of the clips ----------
_A = {}
def audio(c):
    if c not in _A:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', clipf(c), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        _A[c] = np.frombuffer(b, np.float32).reshape(-1, 2)
    return _A[c]
def env(c):
    a = audio(c).mean(1); k = SR // 100; n = len(a) // k
    return 20 * np.log10(np.sqrt((a[:n * k].reshape(n, k) ** 2).mean(1)) + 1e-6)   # dB per 10 ms

# ---------- voice pieces -> sub-pieces with long silences removed ----------
def subpieces(p):
    c, a, b = p['clip'], p['a'], p['b']
    if p.get('keep'): return [(a, b)]
    e = env(c); i0, i1 = int(a * 100), int(b * 100); seg = e[i0:i1]
    thr = max(np.percentile(seg, 95) - p.get('gate', 22), -55)
    v = seg > thr
    v = np.convolve(v.astype(float), np.ones(5), 'same') > 0          # bridge 50 ms holes (plosives)
    idx = np.nonzero(v)[0]
    if len(idx) == 0: return [(a, b)]
    s, eidx = idx[0], idx[-1]
    out, cur = [], s; j = s
    while j <= eidx:
        if not v[j]:
            k = j
            while k <= eidx and not v[k]: k += 1
            if (k - j) >= p.get('gap', 30):                         # silence longer than 0.30 s: cut it down
                out.append((cur, j + p.get('tail', 8))); cur = k - p.get('head', 6)
            j = k
        else: j += 1
    out.append((cur, eidx + max(12, p.get('tail', 8))))
    return [(max(a, a + x0 / 100 - .04), min(b, a + x1 / 100)) for x0, x1 in out]

segs = []   # (piece index, clip, src a, src b, out t0, vo, zoom)
t = 0.0
for pi, p in enumerate(R['pieces']):
    sp = subpieces(p)
    for k, (sa, sb) in enumerate(sp):
        z = 1.0 if (k % 2 == 0) else p.get('punch', 1.11)
        if p.get('zoom'): z = p['zoom'] if k % 2 == 0 else z
        segs.append(dict(pi=pi, clip=p['clip'], a=sa, b=sb, t0=t, vo=p.get('vo', False), z=z, gain=p.get('gain', 1.0), dn=p.get('dn', False)))
        t += sb - sa
TV = t; TAIL = R.get('tail_dur', 2.4); TT = TV + TAIL; N = int(round(TT * FPS))
def omap(pi, st):
    best = None
    for s in segs:
        if s['pi'] != pi: continue
        if st < s['a']: return s['t0'] if best is None else best
        if st <= s['b']: return s['t0'] + st - s['a']
        best = s['t0'] + s['b'] - s['a']
    return best
print(f'{name}: voice {TV:.2f}s + tail {TAIL}s = {TT:.2f}s, {len(segs)} sub-pieces')

def rng(pi, s0, s1):
    p = R['pieces'][pi]; o1 = CAPST[pi][s1[1]] - .04 if isinstance(s1, tuple) else omap(pi, min(s1, p['b']))
    return omap(pi, max(s0, p['a'])), o1
# ---------- audio mix ----------
if True:
    L = int(TT * SR) + SR
    voice = np.zeros((L, 2), np.float32); nat = np.zeros((L, 2), np.float32)
    fade = lambda n, m: np.minimum(1, np.minimum(np.arange(n) / m, (n - 1 - np.arange(n)) / m))[:, None]
    def cleaned(c):
        k = ('dn', c)
        if k not in _A:
            x = audio(c); b = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'afftdn=nf=-28:nr=10', '-f', 'f32le', '-'],
                                             input=x.tobytes(), capture_output=True).stdout
            _A[k] = np.frombuffer(b, np.float32).reshape(-1, 2)
        return _A[k]
    pg = {}
    for pi, p in enumerate(R['pieces']):
        src = cleaned(p['clip']) if R.get('dn') and p.get('vo') else audio(p['clip'])
        x = np.concatenate([src[int(s['a'] * SR):int(s['b'] * SR)] for s in segs if s['pi'] == pi]).mean(1)
        k = SR // 20; n = len(x) // k; r = np.sqrt((x[:n * k].reshape(n, k) ** 2).mean(1)); r = r[r > np.percentile(r, 40)]
        pg[pi] = (src, 0.08 / (np.sqrt((r ** 2).mean()) + 1e-6))
    for s in segs:
        src, gg = pg[s['pi']]
        x = src[int(s['a'] * SR):int(s['b'] * SR)] * s['gain'] * min(gg, 12)
        i = int(s['t0'] * SR); x = x * fade(len(x), int(.008 * SR)); voice[i:i + len(x)] += x
    natl = list(R.get('nat', []))
    for pi, p in enumerate(R['pieces']):
        for pc in p.get('pics', []):
            pass                                   # nat sound of cutaways is added with the sound effects
    for (o0, o1, c, inp, db) in natl:
        x = audio(c)[int(inp * SR):int((inp + o1 - o0) * SR)] * 10 ** (db / 20); i = int(o0 * SR)
        x = x * fade(len(x), int(.12 * SR)); nat[i:i + len(x)] += x
    def wr(path, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', path], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
    def rd(path): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    def lufs(path):
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
        return float(e[e.rindex('I:'):].split()[1])
    m_ = np.abs(voice).max(1); k_ = int(.03 * SR)                  # remove isolated clicks (mic knocks) the encoder would turn into spikes
    loc = np.sqrt(np.convolve(m_ ** 2, np.ones(k_) / k_, 'same')) + 1e-4
    med = np.convolve(m_, np.ones(int(.2 * SR)) / int(.2 * SR), 'same') + 1e-4
    bad = np.nonzero(m_ > np.maximum(6 * med, .05) * 1.0 * (m_ > 4 * loc) + 9 * med * (m_ <= 4 * loc))[0]
    for i in bad:
        w_ = int(.002 * SR); i0, i1 = max(0, i - w_), min(len(voice) - 1, i + w_)
        voice[i0:i1] = np.linspace(voice[i0], voice[i1], i1 - i0)
    print('declicked samples:', len(bad))
    wr(os.path.join(wd, 'v0.wav'), voice)
    vf = ('arnndn=m=' + os.path.join(HERE, 'rnn', 'sh.rnnn') + ':mix=0.95,' if R.get('rnn') else '') + 'adeclick=w=40:o=75,highpass=f=80,acompressor=threshold=-24dB:ratio=2.5:attack=6:release=120:makeup=2'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wd, 'v0.wav'), '-af', vf, os.path.join(wd, 'v1.wav')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wd, 'v1.wav'), '-ac', '1', '-ar', '16000', os.path.join(wd, 'v16.wav')], check=True)
    if not os.path.exists(os.path.join(wd, 'v16.json')) or os.path.getmtime(os.path.join(wd, 'v16.json')) < os.path.getmtime(os.path.join(wd, 'v16.wav')) - 5 or '--rewhisper' in sys.argv:
        subprocess.run(['whisper-cli', '-m', '/root/.cache/whisper-cpp/ggml-large-v3-turbo-q5_0.bin', '-l', 'fr', '-ml', '1', '-sow', '-ojf', '-t', '4', '-of', os.path.join(wd, 'v16'),
                        os.path.join(wd, 'v16.wav')], capture_output=True, check=True)
    v = rd(os.path.join(wd, 'v1.wav'))[:L]; v = v * 10 ** ((-15 - lufs(os.path.join(wd, 'v1.wav'))) / 20)
    m = rd(os.path.join(MUSIC, R['music'] + '.mp3')) if R.get('music') else np.zeros((L, 2), np.float32); off = int(R.get('music_off', 0) * SR); m = m[off:off + L]
    if len(m) < L: m = np.vstack([m, np.zeros((L - len(m), 2), np.float32)])
    va = np.abs(v).mean(1); k = SR // 50; nn = len(va) // k
    act = np.repeat((va[:nn * k].reshape(nn, k).mean(1) > 10 ** (-38 / 20)).astype(float), k)
    act = np.concatenate([act, np.zeros(L - len(act))])
    sm = np.convolve(act, np.ones(int(.35 * SR)) / int(.35 * SR), 'same')
    under, free = 10 ** (R.get('mus_under', -17) / 20), 10 ** (R.get('mus_free', -9) / 20)
    g = free + (under - free) * np.clip(sm * 1.6, 0, 1)
    tt_ = np.arange(L) / SR; g *= np.clip(tt_ / .3, 0, 1) * np.clip((TT - tt_) / 1.2, 0, 1)
    mix = v + nat + m * g[:, None]
    wr(os.path.join(wd, 'mix0.wav'), mix[:int(TT * SR)])
    gain = -14 - lufs(os.path.join(wd, 'mix0.wav'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wd, 'mix0.wav'), '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:level=false', '-ar', str(SR), os.path.join(wd, 'mix.wav')], check=True)

# ---------- overlay data ----------
def words(txt):
    out, on = [], False
    for w in txt.split():
        hl = on or '*' in w
        if w.count('*') == 1: on = not on
        if w.strip('*') in ('!', '?', ':', ';') and out: out[-1]['w'] += '\u00a0' + w.strip('*'); continue
        out.append(dict(w=w.replace('*', ''), hl=hl, t=1e9))
    return out
import unicodedata, re
TR = os.environ.get('CHAMI_TR', '/tmp/claude-0/s/785251300814/scratchpad/chami/tr')
def norm(w): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', w.lower()).encode('ascii', 'ignore').decode())
def wwords(c):
    d = json.load(open(os.path.join(TR, f'{c}_w.json')))
    return [(x['offsets']['from'] / 1000, norm(x['text'])) for x in d['transcription'] if norm(x['text'])]
OW = [(x['offsets']['from'] / 1000, norm(x['text'])) for x in json.load(open(os.path.join(wd, 'v16.json')))['transcription'] if norm(x['text'])]
with open(os.path.join(wd, 'heard.txt'), 'w') as f: f.write(' '.join(x['text'].strip() for x in json.load(open(os.path.join(wd, 'v16.json')))['transcription']))
def align(pi, p):
    o0, o1 = omap(pi, p['a']), omap(pi, p['b'])
    ch = p.get('caps', []); ws = [w for w in OW if o0 - .08 <= w[0] < o1 - .05] if ch else []
    import difflib
    cw, cidx = [], []                          # caption tokens and the chunk each belongs to
    for i, c in enumerate(ch):
        txt = c[1] if isinstance(c, tuple) else c
        for w in txt.replace('*', '').split():
            if norm(w): cw.append(norm(w)); cidx.append(i)
    wt = {}
    for blk in difflib.SequenceMatcher(None, cw, [w[1] for w in ws], autojunk=False).get_matching_blocks():
        for d in range(blk.size): wt[blk.a + d] = ws[blk.b + d][0]
    out = []
    for i, c in enumerate(ch):
        toks = [q for q in range(len(cw)) if cidx[q] == i]
        if isinstance(c, tuple): out.append([omap(pi, c[0]), c[1], [None] * len(toks)]); continue
        hit = next(((q, wt[q]) for q in toks if q in wt), None)
        if hit is None and i > 0: raise SystemExit(f"caption '{c}' of clip {p['clip']}: no word heard")
        st = o0 if i == 0 else hit[1] - .04 - .25 * (hit[0] - toks[0])
        out.append([st, c, [wt.get(q) for q in toks]])
    for i, o in enumerate(out):                       # fill missing word times, keep them increasing inside the chunk
        end = out[i + 1][0] if i + 1 < len(out) else o1
        ts = o[2]; n = len(ts)
        if n == 0: continue
        for j in range(n):
            if ts[j] is None or not (o[0] - .01 <= ts[j] <= end):
                prv = o[0] if j == 0 else ts[j - 1]
                nxt = next((ts[q] for q in range(j + 1, n) if ts[q] is not None and o[0] <= ts[q] <= end), end)
                ts[j] = prv if j == 0 else prv + (nxt - prv) / (1 + sum(1 for q in range(j, n) if ts[q] is None or not (o[0] - .01 <= ts[q] <= end) and q < n))
            ts[j] = max(ts[j], o[0] if j == 0 else ts[j - 1] + .06)
        ts[0] = o[0]
    return [tuple(o) for o in out]
caps = []; CAPST = {}
for pi, p in enumerate(R['pieces']):
    ch = align(pi, p); CAPST[pi] = [c[0] for c in ch]
    for j, (st, txt, wts) in enumerate(ch):
        t0 = st
        t1 = ch[j + 1][0] if j + 1 < len(ch) else omap(pi, p['b'])
        if j + 1 == len(ch) and pi + 1 == len(R['pieces']): t1 = TV
        if txt:
            ws = words(txt); q = 0
            for w in ws:
                if norm(w['w']) and q < len(wts): w['t'] = wts[q] - .05; q += 1
                else: w['t'] = ws[0]['t'] if w is ws[0] else w['t']
            ws[0]['t'] = t0
            for a_, b_ in zip(ws, ws[1:]): b_['t'] = min(max(b_['t'], a_['t'] + .05), t1)
            caps.append(dict(t0=t0, t1=t1, words=ws))
hooks = [dict(t0=0, t1=R['hook'][1], html=R['hook'][0])]
tags = [dict(zip(('t0', 't1'), rng(pi, s0, s1)), html=h) for (pi, s0, s1, h) in R.get('tags', [])]
names = [dict(zip(('t0', 't1'), rng(pi, s0, s1)), text=x) for (pi, s0, s1, x) in R.get('names', [])]
flags = [dict(zip(('t0', 't1'), rng(pi, s0, s1))) for (pi, s0, s1) in R.get('flags', [])]
data = dict(caps=caps, hooks=hooks, tags=tags, names=names, flags=flags, end=dict(t0=TV + R.get('end_shift', 0), title=R['end'][0], sub=R['end'][1]))
json.dump(data, open(os.path.join(wd, 'gfx.json'), 'w'), ensure_ascii=False)
with open(os.path.join(wd, 'captions.txt'), 'w') as f:
    for c in caps: f.write(f"{c['t0']:6.2f}-{c['t1']:6.2f}  {' '.join(w['w'] for w in c['words'])}\n")

starts = [c['t0'] for c in caps]
def snap(t):
    best = min(starts, key=lambda x: abs(x - t)) if starts else t
    return best if abs(best - t) < .35 else t
# ---------- picture plan per output frame ----------
cuts = []
for pi, p in enumerate(R['pieces']):
    pics = p.get('pics', [])
    for j, (s0, s1, bc, bin_, *ex) in enumerate(pics):
        o0 = CAPST[pi][s0[1]] if isinstance(s0, tuple) else omap(pi, max(s0, p['a']))
        o1 = (CAPST[pi][s1[1]] if s1[1] < len(CAPST[pi]) else omap(pi, p['b'])) if isinstance(s1, tuple) else omap(pi, min(s1, p['b']))
        if j == 0 and p.get('vo'): o0 = omap(pi, p['a'])
        if j == len(pics) - 1 and p.get('vo'): o1 = omap(pi, p['b']) + (0 if pi + 1 < len(R['pieces']) else 0)
        cuts.append(dict(o0=o0, o1=o1, clip=bc, inp=bin_, nat=ex[0] if ex else None, **(ex[1] if len(ex) > 1 else {})))
for (o0, o1, bc, bin_) in R.get('extra', []): cuts.append(dict(o0=o0, o1=o1, clip=bc, inp=bin_))
tc, ti = R['tail']; cuts.append(dict(o0=TV, o1=TT + 1, clip=tc, inp=ti))
for c in cuts:
    if c['o0'] > .1 and c['o0'] < TV - .1: c['o0'] = snap(c['o0'])
    if c['o1'] < TV - .1: c['o1'] = snap(c['o1'])
cuts.sort(key=lambda c: c['o0'])
def frame_src(k):
    tt = k / FPS
    for c in reversed(cuts):
        if c['o0'] - 1e-6 <= tt < c['o1'] - 1e-6: return ('b', c['clip'], c['inp'] + (0 if c.get('freeze') else tt - c['o0']), c)
    for s in segs:
        if s['t0'] <= tt < s['t0'] + s['b'] - s['a'] or s is segs[-1]:
            return ('s', s['clip'], s['a'] + (tt - s['t0']), s)
plan = [frame_src(k) for k in range(N)]
for k, (kind, c, st, ref) in enumerate(plan):
    if kind == 's' and ref['vo']: raise SystemExit(f'frame {k} ({k/FPS:.2f}s) shows a voice-over clip {c}: add a cutaway')
shots = []
for k, (kind, c, st, ref) in enumerate(plan):
    if shots and shots[-1]['ref'] is ref and shots[-1]['clip'] == c: shots[-1]['n'] += 1
    else: shots.append(dict(kind=kind, clip=c, st=st, ref=ref, k0=k, n=1))
print(f'{len(shots)} shots')
TRX = {}                                   # frame -> (extra zoom, dx fraction, blur px)
SFX = []                                   # (t, kind)
wdir = 1
for a_, b_ in zip(shots, shots[1:]):
    K = b_['k0']
    if a_['kind'] == 's' and b_['kind'] == 's' and a_['ref']['pi'] == b_['ref']['pi']: continue      # jump cut inside a sentence
    if a_['kind'] == 'b' and b_['kind'] == 'b' or K / FPS >= TV - .05:
        for j in range(6): TRX[K + j] = (1 + .2 * (1 - (1 - (1 - (j + 1) / 6) ** 3) ** 1), 0, 0)
        SFX.append((K / FPS, 'swoosh'))
    else:
        for j, (dx, bl) in enumerate([(-.07, 30), (-.22, 90), (-.48, 150)]): TRX[K - 3 + j] = (1, dx * wdir, bl)
        for j, (dx, bl) in enumerate([(.48, 150), (.22, 90), (.07, 30)]): TRX[K + j] = (1, dx * wdir, bl)
        SFX.append((K / FPS, 'whoosh')); wdir = -wdir
for j in range(7): TRX[j] = (1 + .25 * (1 - j / 7) ** 2, 0, 0)

# ---------- overlay frames ----------
gdir = os.path.join(wd, 'gfx')
only = None
if '--frames' in sys.argv: only = [int(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
if only is None:
    shutil.rmtree(gdir, ignore_errors=True)
    subprocess.run(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(wd, 'gfx.json'), gdir, str(N), str(FPS)], check=True)
else:
    subprocess.run(['node', os.path.join(HERE, 'gfx.cjs'), os.path.join(wd, 'gfx.json'), gdir, str(N), str(FPS), ','.join(map(str, only))], check=True)

# ---------- picture ----------
def zoom_of(sh, j):
    if sh['kind'] == 'b':
        c = sh['ref']; u = ((sh['k0'] + j) / FPS - c['o0']) / max(.5, min(c['o1'], TT) - c['o0'])
        return c.get('z', 1.0) * (1.0 + c.get('kb', .06) * min(1, max(0, u))), (c.get('fx', .5), c.get('fy', .5))
    return sh['ref']['z'], (.5, R.get('focus_y', .36))
def frame_iter(sh):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{max(0, sh['st']):.3f}", '-i', clipf(sh['clip']), '-frames:v', str(sh['n']),
                          '-vf', f'scale={DW}:{DH}:flags=lanczos', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    last = None
    for j in range(sh['n']):
        b = p.stdout.read(DW * DH * 3)
        if len(b) == DW * DH * 3 and not (last is not None and sh['kind'] == 'b' and sh['ref'].get('freeze')): last = np.frombuffer(b, np.uint8).reshape(DH, DW, 3)
        yield last
    p.kill()
def fxapply(img, k):
    e = TRX.get(k)
    if not e or (e[1] == 0 and e[2] == 0): return img
    _, dx, bl = e
    img = np.roll(img, int(dx * W), axis=1)
    return cv2.blur(img, (int(bl), 1)) if bl > 1 else img
def place(img, z, f):
    s = z * W / DW; cx, cy = DW * f[0], DH * f[1]
    tx = W / 2 - s * cx; ty = H * f[1] - s * cy
    tx = min(0, max(W - s * DW, tx)); ty = min(0, max(H - s * DH, ty))
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
def over(img, k):
    fp = os.path.join(gdir, f'{k:05d}.png')
    if not os.path.exists(fp): return img
    g = cv2.imread(fp, cv2.IMREAD_UNCHANGED)
    if g is None or g[..., 3].max() == 0: return img
    a = g[..., 3:4].astype(np.float32) / 255
    return (img * (1 - a) + g[..., 2::-1][..., :3] * a + .5).astype(np.uint8)

if only is not None:
    for k in only:
        sh = next(s for s in shots if s['k0'] <= k < s['k0'] + s['n'])
        sub = dict(sh, st=sh['st'] + (0 if sh['kind'] == 'b' and sh['ref'].get('freeze') else (k - sh['k0']) / FPS), n=1)
        img = next(frame_iter(sub)); z, f = zoom_of(sh, k - sh['k0'])
        cv2.imwrite(os.path.join(wd, f'chk_{k:05d}.jpg'), cv2.cvtColor(over(fxapply(place(img, z * TRX.get(k, (1,))[0], f), k), k), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit(0)
# ---------- sound effects on top of the mix ----------
def synth_pop():
    n = int(.16 * SR); t_ = np.arange(n) / SR; f = 520 + 520 * np.minimum(1, t_ / .05)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / .045); x[:int(.002 * SR)] *= np.linspace(0, 1, int(.002 * SR))
    return np.stack([x, x], 1).astype(np.float32)
def synth_swoosh():
    n = int(.32 * SR); rs = np.random.RandomState(7); x = rs.randn(n).astype(np.float32); y = np.zeros(n, np.float32); z_ = 0.0
    for i in range(n):
        a = .02 + .35 * np.sin(np.pi * i / n) ** 2; z_ += a * (x[i] - z_); y[i] = z_
    y *= np.sin(np.pi * np.arange(n) / n) ** 1.5; y /= np.abs(y).max()
    return np.stack([y, y * .9], 1)
def loadsfx(fn): return rd(os.path.join(HERE, 'sfx', fn))
KIT = {'whoosh': (loadsfx('zhhh.mp3'), .79, -15), 'swoosh': (synth_swoosh(), .2, -19), 'pop': (synth_pop(), .0, -16), 'boom': (loadsfx('impact-boom.mp3'), .07, -13)}
SFX.append((0.0, 'boom'))
for o in tags + names: SFX.append((o['t0'] + .02, 'pop'))
for o in flags: SFX += [(o['t0'] + .02 + i * .14, 'pop') for i in range(3)]
SFX.append((TV + .02, 'boom')); SFX.append((TV + .32, 'pop')); SFX.append((TV + .62, 'pop'))
if only is None:
    mix = rd(os.path.join(wd, 'mix0.wav')); mix = np.vstack([mix, np.zeros((SR, 2), np.float32)])
    for c in cuts:
        if c.get('nat') is None: continue
        x = audio(c['clip'])[int(c['inp'] * SR):int((c['inp'] + c['o1'] - c['o0']) * SR)] * 10 ** (c['nat'] / 20); i = int(c['o0'] * SR)
        x = x * fade(len(x), int(.12 * SR)); mix[i:i + len(x)] += x[:len(mix) - i]
    for (t_, kind) in SFX:
        x, pk, db = KIT[kind]; i = int((t_ - pk) * SR); x = x * 10 ** (db / 20)
        if i < 0: x = x[-i:]; i = 0
        mix[i:i + len(x)] += x[:len(mix) - i]
    wr(os.path.join(wd, 'mix1.wav'), mix[:int(TT * SR)])
    gain = -14 - lufs(os.path.join(wd, 'mix1.wav'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wd, 'mix1.wav'), '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:level=false', '-ar', str(SR), os.path.join(wd, 'mix.wav')], check=True)
out = os.path.join(OUTD, R['out'])
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', os.path.join(wd, 'mix.wav'),
                        '-c:v', 'libx264', '-preset', 'medium' if draft else 'slow', '-crf', '24' if draft else '16', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
k = 0
for sh in shots:
    for j, img in enumerate(frame_iter(sh)):
        z, f = zoom_of(sh, j)
        enc.stdin.write(np.ascontiguousarray(over(fxapply(place(img, z * TRX.get(k, (1,))[0], f), k), k)).tobytes()); k += 1
enc.stdin.close(); enc.wait(); print('done', k, out)
