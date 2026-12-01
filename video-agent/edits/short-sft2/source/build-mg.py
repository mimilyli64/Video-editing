# builds source/mg.html: KEEPS + French captions timed on the English phrases (*word* = emphasised)
import json
tl = json.load(open('assets/timeline.json'))
keeps = json.load(open('source/keeps.json'))   # original take -> cut video (cuts done in source.mp4)
# (source start of the English phrase, French text)
FR = [
 (3.70, "Cette vidéo est pour ceux qui veulent avancer en allemand"),
 (6.40, "*avant la fin de l'année.*"),
 (8.20, ""),
 (9.30, "Notre programme n'est *pas pour tout le monde.*"),
 (12.00, "Il est *très intensif* : il faut pouvoir suivre."),
 (14.20, "Si tu préfères étudier peu,"),
 (17.00, "ce programme *n'est pas pour toi.*"),
 (19.70, ""),
 (21.00, "Le *Super Fast Track*, c'est le nouveau système"),
 (23.00, "de *Lougha Online,* pour ceux qui sont *pressés :*"),
 (26.30, "ceux qui veulent *étudier* ou *travailler en Allemagne.*"),
 (30.20, "Tu fais *l'A1 et l'A2* en *2 mois,*"),
 (32.80, "*5 séances* par semaine, au lieu de 2 ou 3."),
 (35.90, "Et tu étudies *ce livre* avec le prof,"),
 (39.70, "avec *des exercices.*"),
 (41.40, ""),
 (42.20, "On t'envoie le livre *chez toi,*"),
 (43.90, "et le *QR code* t'ajoute *automatiquement* à ton groupe."),
 (46.00, ""),
 (47.60, "Nos étudiants auront *une offre spéciale*"),
 (49.60, "pour continuer *en Allemagne :*"),
 (51.60, ""),
 (53.20, "le *B1* et le *B2*, si tu suis toutes les étapes,"),
 (55.20, "tu les feras *en Allemagne.*"),
 (56.70, ""),
 (58.40, "Tu veux voir *les avis* et *les résultats* de nos étudiants ?"),
 (60.80, "Tout est *sur notre site.*"),
]
END = 62.8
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
