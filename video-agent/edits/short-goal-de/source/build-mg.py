# builds source/mg.html: KEEPS + French captions timed on the English phrases (*word* = emphasised)
import json
tl = json.load(open('assets/timeline.json'))
keeps = json.load(open('source/keeps.json'))   # original take -> cut video (cuts done in source.mp4)
# (source start of the English phrase, French text)
FR = [
 (0.00, "L'allemand, ce n'est pas comme *le français* ou *l'anglais.*"),
 (2.06, "Pour l'apprendre, il te faut *un objectif clair :*"),
 (4.70, "atteindre *le niveau requis,*"),
 (6.00, "réussir *l'examen officiel*"),
 (7.40, "et obtenir *le certificat* pour ton projet *en Allemagne.*"),
 (9.60, ""),
 (14.80, "Si tu apprends *de la mauvaise façon*"),
 (16.60, "et que tu n'es pas bien préparé à l'examen,"),
 (18.00, "tu peux perdre *ton temps* et *ton argent*"),
 (19.82, "et devoir *repasser l'examen.*"),
 (21.70, "Imagine : un seul examen te coûte *42 000 DA.*"),
 (24.85, "Et si tu dois le repasser, ça monte à *plus de 80 000 DA*"),
 (26.78, "rien que pour l'examen,"),
 (29.35, "sans compter *les cours* et *les déplacements.*"),
 (32.55, "Alors apprends *bien dès le début.*"),
 (34.37, "Avec *Lougha Online*, le *Fast Track*"),
 (36.20, "t'assure la continuité entre les niveaux, *sans pause :*"),
 (38.60, "*l'A1 et l'A2* enchaînés."),
 (40.84, "Tu gagnes *du temps*, tu restes *motivé*"),
 (42.80, "et tu apprends avec une pédagogie qui t'amène *à tes objectifs.*"),
 (45.30, "Le but, ce n'est pas juste d'apprendre l'allemand,"),
 (47.50, "c'est d'atteindre *le résultat* dont tu as besoin."),
 (49.79, "Si ton objectif, c'est *l'Allemagne,*"),
 (51.20, "commence bien dès le départ avec *Lougha Online.*"),
]
END = 53.2
def parse(s):
    out, emph = [], False
    for tok in s.split(' '):
        st = tok.startswith('*'); en = tok.endswith('*') or tok.endswith('*,') or tok.endswith('*.')
        if st: emph = True
        w = tok.replace('*', '')
        out.append([w, emph or st])
        if en: emph = False
    return out
def kept_span(a, b):   # seconds of [a, b] that survive the cuts
    return sum(max(0, min(b, k[1]) - max(a, k[0])) for k in keeps)
def src_after(a, d):   # source time reached after d kept seconds from a
    for k in keeps:
        if k[1] <= a: continue
        s = max(a, k[0]); room = k[1] - s
        if d <= room: return s + d
        d -= room
    return keeps[-1][1]
caps = []
for i, (s, txt) in enumerate(FR):
    e = FR[i + 1][0] if i + 1 < len(FR) else END
    if not txt: caps.append([[s, '', False]]); continue
    ws = parse(txt); span = kept_span(s, e)
    step = min(.32, span * .75 / max(1, len(ws)))
    caps.append([[round(src_after(s, j * step), 3), w, em] for j, (w, em) in enumerate(ws)])
s = open('source/mg.tpl.html').read().replace('/*KEEPS*/', json.dumps(keeps)).replace('/*CAPS*/', json.dumps(caps, ensure_ascii=False))
open('source/mg.html', 'w').write(s)
print(len(caps), 'chunks')
