# enigme.py (04/12/2026, copié dans la chaîne automatique le 17/12 : ffmpeg du système, fiches partagées, forme lue comme preparer.py) — format « équipe mystère » inspiré de la mécanique Zonestat (vidéo qui perce, 81 k vues) :
# une énigme en ouverture, une stat par match révélée en compteur, « notre avis » coché, un match piège, la révélation à la fin.
# Aucune cote, aucun appel vers l'appli (le format qui passe chez TikTok n'en a pas). Palette de l'appli, fond clair.
#   python3 enigme.py <dossier>   → motion-saas/enigme-<nom>.html  (puis node rendu.mjs, puis muxer : enigme_rendu.sh)
# Lit script.txt, voix.mp3, enigme.json, fiches/<fixture>-pronostics.txt
import json, os, re, sys, subprocess, unicodedata, difflib
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.abspath(sys.argv[1]); NOM = os.environ.get('NOM') or os.path.basename(D)
import shutil
FF = os.environ.get('FF') or shutil.which('ffmpeg') or __import__('imageio_ffmpeg').get_ffmpeg_exe()
def norm(m):
    m = unicodedata.normalize('NFD', m.lower()); return re.sub('[^a-z0-9]', '', ''.join(c for c in m if unicodedata.category(c) != 'Mn'))
from faster_whisper import WhisperModel
if os.path.exists(os.path.join(D, 'voix-sans-pauses.mp3')): shutil.copyfile(os.path.join(D, 'voix-sans-pauses.mp3'), os.path.join(D, 'voix.mp3'))   # relance : repartir de la voix d'origine
segs, _ = WhisperModel('medium', device='cpu', compute_type='int8').transcribe(os.path.join(D, 'voix.mp3'), language=os.environ.get('LANGUE', json.load(open(os.path.join(D, 'enigme.json'))).get('langue', 'fr')), word_timestamps=True, condition_on_previous_text=False)
ENT = [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words if w.word.strip()]
S = open(os.path.join(D, 'script.txt')).read().replace(' !', '!').replace(' ?', '?').split()
a_, b_ = [norm(x) for x in S], [norm(x[0]) for x in ENT]; tps = [None] * len(S)
for a, b, n in difflib.SequenceMatcher(None, a_, b_, autojunk=False).get_matching_blocks():
    for j in range(n): tps[a + j] = ENT[b + j][1:]
i = 0
while i < len(S):
    if tps[i] is None:
        k = i
        while k < len(S) and tps[k] is None: k += 1
        av = tps[i - 1][1] if i else 0.0; ap = tps[k][0] if k < len(S) else ENT[-1][2]; pas = max(.04, (ap - av) / (k - i))
        for j in range(i, k): tps[j] = (av + (j - i) * pas, av + (j - i + 1) * pas)
        i = k
    else: i += 1
PH, cur = [], []
for k, m in enumerate(S):
    cur.append([m, round(tps[k][0], 2), round(tps[k][1], 2)])
    if re.search(r'[.!?]$', m): PH.append(cur); cur = []
# 17/12 (test auto du 18/12) : une réponse courte (« Neuf. ») laissait 0,5 s au compteur, qui en demande 0,75 : la carte
# suivante arrivait sur « 1/10 ». On allonge le silence après chaque réponse pour tenir 1,2 s entre le début de la réponse et
# la phrase suivante (voix.mp3 refait avec ces silences, l'original gardé en voix-sans-pauses.mp3).
REVS = sorted({b['rev'] for c in json.load(open(os.path.join(D, 'enigme.json')))['matchs'] for b in c.get('blocs', []) if b.get('rev') is not None})
pauses = []
for r in REVS:
    if r + 1 < len(PH):
        manque = 1.2 - (PH[r + 1][0][1] - PH[r][0][1])
        if manque > .05: pauses.append((PH[r][-1][2] + .05, round(manque, 2)))
if pauses:
    src = os.path.join(D, 'voix-sans-pauses.mp3')
    if not os.path.exists(src): os.replace(os.path.join(D, 'voix.mp3'), src)
    coupes = [0.0] + [c for c, _ in pauses]; morceaux, fc = [], []
    for k, (c0, c1) in enumerate(zip(coupes, coupes[1:] + [None])):
        fc.append(f"[0:a]atrim=start={c0}" + (f":end={c1}" if c1 else '') + f",asetpts=PTS-STARTPTS[m{k}]"); morceaux.append(f'[m{k}]')
        if k < len(pauses): fc.append(f"aevalsrc=0:d={pauses[k][1]}:s=44100:c=mono,aformat=channel_layouts=mono[p{k}]"); morceaux.append(f'[p{k}]')
    fc.append(''.join(morceaux) + f'concat=n={len(morceaux)}:v=0:a=1,aformat=channel_layouts=mono[s]')
    subprocess.run([FF, '-y', '-v', 'error', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[s]', '-b:a', '192k', os.path.join(D, 'voix.mp3')], check=True)
    for ph in PH:
        for w in ph:
            dec = sum(p for c, p in pauses if w[1] >= c); w[1] = round(w[1] + dec, 2); w[2] = round(w[2] + dec, 2)
    print('pauses ajoutées après les réponses :', pauses)
info = subprocess.run([FF, '-hide_banner', '-i', os.path.join(D, 'voix.mp3')], capture_output=True, text=True).stderr
h, m, s = info.split('Duration: ')[1].split(',')[0].split(':'); DUREE = round(int(h) * 3600 + int(m) * 60 + float(s) + .9, 2)
P = json.load(open(os.path.join(D, 'enigme.json'))); FI = os.path.normpath(os.path.join(D, P.get('fiches', 'fiches')))
for c in P['matchs']:
    L = [x.strip() for x in open(os.path.join(FI, f"{c['id']}-pronostics.txt")) if x.strip()]
    rows = []
    for k in range(2, len(L) - 2):
        if re.match(r'^\d+/\d+$', L[k - 1]) and re.match(r'^\d+%$', L[k - 2]) and re.match(r'^\d+%$', L[k + 1]) and re.match(r'^\d+/\d+$', L[k + 2]): rows.append([L[k], L[k - 1], L[k + 2]])
    # 17/12 : forme lue comme preparer.py (« 6V 2N 2D · … » suivi des 10 lettres), domicile puis extérieur
    c['forme'] = [''.join(L[k + 1:k + 11]) for k in range(1, len(L) - 11) if re.match(r'^\d+V \d+N \d+D', L[k]) and all(x in ('V', 'N', 'D') for x in L[k + 1:k + 11])][:2]
    for b in c['blocs']:      # garde-fou : le chiffre à l'écran doit être celui de la fiche
        r = next((r for r in rows if r[0] == b['row']), None); assert r, (c['id'], b['row'])
        assert [int(x) for x in r[1 + b['cote']].split('/')] == [b['n'], b['sur']], (c['id'], b, r)
        if b['t'] == 'forme':
            b['cases'] = c['forme'][b['cote']]; assert b['cases'].count('V') == b['n'], (c['id'], b)
mq = P['matchs'][P['mystere']['idx']]
MQ = P['mystere']   # l'énigme elle-même (07/12 : généralisée, LDC du 08-09/12)
if MQ.get('sans_defaite'): assert 'D' not in mq['forme'][MQ.get('cote', 0)], mq['forme']
elif MQ.get('encaisse'): assert any(b['row'] == 'N’encaisse pas de but' and b['n'] == 0 and b['sur'] == 10 for b in mq['blocs'])
elif MQ.get('row'): assert any(b['row'] == MQ['row'] and b['n'] == MQ['n'] and b['sur'] == MQ['sur'] and b['cote'] == MQ.get('cote', 0) for b in mq['blocs']), 'stat de l’énigme absente des blocs du match mystère'   # 08/12 : énigme sur n’importe quelle ligne de la fiche
else: assert any(b['row'] == 'Plus de 2,5 buts' and b['n'] == b['sur'] == 10 for b in mq['blocs'])
for c in P['matchs']:          # 04/12 (règle du 01/12) : le match caché = le CTA, entre 10 et 15 s environ
    if c.get('cache'): t0 = PH[c['avis_ph']][0][1]; print('MATCH CACHÉ à', t0, 's'); assert 8 <= t0 <= 30, 'match caché en 2e position (Jules, 07/12) : entre 8 et 30 s'
P.update(ph=PH, duree=DUREE, sous=os.environ.get('SOUS', 'e'))
html = open(os.path.join(ICI, 'enigme.gabarit.html')).read().replace('/*DATA*/', 'window.D=' + json.dumps(P, ensure_ascii=False) + ';')
open(os.path.join(ICI, 'motion-saas', f'enigme-{NOM}' + (('-' + os.environ['SOUS']) if os.environ.get('SOUS') else '') + '.html'), 'w').write(html)
print(len(PH), 'phrases', DUREE, 's')
for k, p in enumerate(PH): print(k, p[0][1], p[-1][2], ' '.join(w[0] for w in p))
