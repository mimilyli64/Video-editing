# Word times that follow the sound: each stretch of speech between silences (silencedetect -35 dB, 0.2 s) is transcribed on its own,
# then its words are spread over the stretch by length. Writes takes/bighouse3/<id>/al.json = [[t, word], ...]
#   python3 align.py <id> a0:b0 [a1:b1 ...]   (source ranges to cover)
import sys, os, re, json, subprocess, tempfile
V = sys.argv[1]; R = [tuple(map(float, x.split(':'))) for x in sys.argv[2:]]
TD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'takes', 'bighouse3', V); A = os.path.join(TD, 'a16.wav')
M = '/root/.cache/whisper-cpp/ggml-large-v3-turbo-q5_0.bin'
e = subprocess.run(['ffmpeg', '-hide_banner', '-i', A, '-af', 'silencedetect=n=-35dB:d=0.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
out = []
for a, b in R:
    cur, regs = a, []
    for s0, s1 in zip(ss, se):
        if s1 <= a or s0 >= b: continue
        if s0 > cur + .05: regs.append((cur, min(s0, b)))
        cur = max(cur, s1)
    if b > cur + .05: regs.append((cur, b))
    for r0, r1 in regs:
        if r1 - r0 < .12: continue
        f = tempfile.mktemp(suffix='.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, r0 - .05):.3f}', '-to', f'{r1 + .05:.3f}', '-i', A, '-ar', '16000', '-ac', '1', f], check=True)
        txt = subprocess.run(['whisper-cli', '-m', M, '-l', 'fr', '-t', '4', '-nt', '-f', f], capture_output=True, text=True).stdout
        os.remove(f); txt = ' '.join(txt.split()).replace('« ', '').replace(' »', '')
        ws = txt.split()
        if not ws: continue
        L = [len(re.sub(r'\W', '', w)) + 1 for w in ws]; tot = sum(L); t = r0
        for w, l in zip(ws, L): out.append([round(t, 3), w]); t += (r1 - r0) * l / tot
        print(f'{r0:6.2f}-{r1:6.2f} {txt}')
json.dump(out, open(os.path.join(TD, 'al.json'), 'w'), ensure_ascii=False)
