# zmulti.py (15/12/2026) — « On analyse les N matchs » en ~1 min (Jules : « plutôt 1 min, 4 voire 5 matchs »), FR ou IT.
# Même rendu que zfocus3 (vraies fiches de l'appli, caméra, ligne soulevée, pastille entourée, avis cochés, 60 i/s), mais une fiche PAR MATCH.
#   1) captures : LANGUE=fr|it PRO=1 SANS_PCT=1 node capture_fiche.mjs <id> pronostics <dossier>/app/p<k>.png "<libellés dans la langue>"
#   2) sh zmulti_rendu.sh <dossier> "<sortie.mp4>"
# multi.json : {"lang":"fr|it","matchs":[{id, equipes, heure, comp}], "intro":{jour, titre, l1?}, "beats":[[phrase, type, {m, …}]]}
#   stat {m, row (libellé FR de la fiche), cote 0|1|2, n, sur (n2, sur2), titre, val, pro?, hook?, l1?, l2?, l_ph?}
#   affiche {m, titre, l1} | appli | avis {m, n, txt} | question {q:[..]}
# Garde-fous : chaque chiffre vérifié dans la fiche texte (FR) ET dans le texte de la ligne capturée (langue de la vidéo).
import json, os, re, sys, subprocess, unicodedata, difflib
from PIL import Image, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.abspath(sys.argv[1]); NOM = os.path.basename(D)
import shutil
FF = os.environ.get('FF') or shutil.which('ffmpeg') or os.path.expanduser('~/Library/Python/3.9/bin/ffmpeg')
P = json.load(open(os.path.join(D, 'multi.json'))); LG = P.get('lang', 'fr')
REL = os.path.relpath(D, os.path.join(ICI, 'motion-saas'))
FIDIR = os.path.normpath(os.path.join(D, P.get('fiches', '../fiches')))
def norm(m):
    m = unicodedata.normalize('NFD', m.lower()); return re.sub('[^a-z0-9]', '', ''.join(c for c in m if unicodedata.category(c) != 'Mn'))
# libellés de l'appli dans la langue de la vidéo (dictionnaire du site)
DICO = {}
if LG != 'fr':
    t = open(os.path.join(os.environ.get('I18N_DIR', os.path.join(ICI, 'assets', 'i18n')), LG + '.js')).read()
    for a, b in re.findall(r'"([^"\n]{2,80})"\s*:\s*"([^"\n]*)"', t): DICO.setdefault(a, b)
lab = lambda fr: DICO.get(fr, fr)
TX = {'fr': dict(ord=['PREMIER AVIS', 'DEUXIÈME AVIS', 'TROISIÈME AVIS', 'QUATRIÈME AVIS', 'CINQUIÈME AVIS'], carte='AVIS', analyse='ON ANALYSE',
                 appli='Toutes ces stats viennent de l’appli', com='Dis-le en commentaire'),
      'it': dict(ord=['PRIMO PARERE', 'SECONDO PARERE', 'TERZO PARERE', 'QUARTO PARERE', 'QUINTO PARERE'], carte='PARERE', partita='PARTITA', di='DI', forme='ULTIME 10 PARTITE',
                 analyse='ANALIZZIAMO', appli='Tutte queste statistiche vengono dall’app', com='Scrivilo nei commenti')}[LG]
# ── fiches texte (FR) par match
def rows_de(i):
    L = [x.strip() for x in open(os.path.join(FIDIR, f'{i}-pronostics.txt')) if x.strip()]
    R = []
    for k in range(2, len(L) - 2):
        if re.match(r'^\d+/\d+$', L[k - 1]) and re.match(r'^\d+%$', L[k - 2]) and re.match(r'^\d+%$', L[k + 1]) and re.match(r'^\d+/\d+$', L[k + 2]): R.append([L[k], L[k - 1], L[k + 2]])
    return R
ROWS = [rows_de(m['id']) for m in P['matchs']]
# forme des 10 derniers matchs (pastilles V/N/D de l'appli), lue dans la fiche texte
def forme_de(i):
    L = [x.strip() for x in open(os.path.join(FIDIR, f'{i}-pronostics.txt')) if x.strip()]
    F = []
    for k in range(1, len(L) - 11):
        if re.match(r'^\d+V \d+N \d+D', L[k]) and all(c in ('V', 'N', 'D') for c in L[k + 1:k + 11]):
            F.append(dict(nom=L[k - 1], resume=L[k].split(' · ')[0], chips=''.join(L[k + 1:k + 11])))
    return F[:2]
# écussons + logo de compétition (API du site), téléchargés dans <dossier>/ecus
import urllib.request
os.makedirs(os.path.join(D, 'ecus'), exist_ok=True)
def tele(url, nom):
    f = os.path.join(D, 'ecus', nom)
    if not os.path.exists(f):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}); open(f, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
    return f'{REL}/ecus/{nom}'
for k, m in enumerate(P['matchs']):
    m['forme'] = forme_de(m['id'])
    if 'ecu_d' not in m:
        req = urllib.request.Request(f"https://ninjascores.com/api/foot/?path=fixtures&id={m['id']}", headers={'User-Agent': 'Mozilla/5.0'})
        fx = json.load(urllib.request.urlopen(req, timeout=30))['response'][0]
        m['ecu_d'] = tele(fx['teams']['home']['logo'], f"t{fx['teams']['home']['id']}.png"); m['ecu_e'] = tele(fx['teams']['away']['logo'], f"t{fx['teams']['away']['id']}.png")
        m['ecu_l'] = tele(fx['league']['logo'], f"l{fx['league']['id']}.png")
# ── captures (mêmes traitements que zfocus3 : découpe, flou, menus + pastilles floutés quand la page est nette)
sys.argv = [sys.argv[0], D]
APP = os.path.join(D, 'app'); PAGES = {}
import importlib.util
src = open(os.path.join(ICI, 'zfocus3.py')).read()
deb, fin_ = src.index('def zones('), src.index('def page(')
exec(src[deb:fin_])                                   # zones() et masque() de zfocus3, inchangés
def page(nom, fichier):
    im = Image.open(os.path.join(APP, fichier)).convert('RGB'); j = json.load(open(os.path.join(APP, fichier.replace('.png', '.json'))))
    der = [l for l in j['lignes'].values() if l]; bas = min(int((max(l['y'] + l['h'] for l in der) + 60) * 3), im.height); im = im.crop((0, 0, im.width, bas))
    im.save(os.path.join(APP, f'z3-{nom}.jpg'), quality=93); im.filter(ImageFilter.GaussianBlur(16)).save(os.path.join(APP, f'z3-{nom}-flou.jpg'), quality=85)
    masque(im, j['lignes']).save(os.path.join(APP, f'z3-{nom}-m.jpg'), quality=93)
    PAGES[nom] = dict(src=f'{REL}/app/z3-{nom}.jpg', flou=f'{REL}/app/z3-{nom}-flou.jpg',
                      masque=f'{REL}/app/z3-{nom}-m.jpg', H=bas / 3, lignes=j['lignes'], h2h=j.get('h2h', []))
for k, m in enumerate(P['matchs']):
    if os.path.exists(os.path.join(APP, f'p{k}.png')): page(f'p{k}', f'p{k}.png')
def nums(t): return [tuple(map(int, x.split('/'))) for x in re.findall(r'\d+/\d+', t)]
def verif_row(m, row, cote, n, sur, quoi):
    r = next((r for r in ROWS[m] if r[0] == row), None); assert r, (quoi, m, row)
    assert [int(x) for x in r[1 + cote].split('/')] == [n, sur], (quoi, 'fiche', r)
    if f'p{m}' not in PAGES: print('  OK (fiche)', quoi, P['matchs'][m]['equipes'], row, ['dom', 'ext'][cote], f'{n}/{sur}'); return
    c = PAGES[f'p{m}']['lignes'].get(lab(row)); assert c, (quoi, 'ligne absente de la capture', lab(row))
    assert nums(c['t'])[cote] == (n, sur), (quoi, 'capture', c['t']); print('  OK', quoi, P['matchs'][m]['equipes'], row, ['dom', 'ext'][cote], f'{n}/{sur}')
for ph, ty, *pr in P['beats']:
    b = pr[0] if pr else {}
    if ty == 'stat':
        if b['cote'] == 2: verif_row(b['m'], b['row'], 0, b['n'], b['sur'], ph); verif_row(b['m'], b['row'], 1, b['n2'], b['sur2'], ph)
        else: verif_row(b['m'], b['row'], b['cote'], b['n'], b['sur'], ph)
        r = next(r for r in ROWS[b['m']] if r[0] == b['row']); b['vals'] = [r[1], r[2]]
        if f"p{b['m']}" in PAGES: b['rect'] = PAGES[f"p{b['m']}"]['lignes'][lab(b['row'])]
H = P.get('intro', {}).get('hook')
if H: verif_row(H['m'], H['row'], H['cote'], H['n'], H['sur'], 'accroche')
# ── alignement voix / script (whisper)
from faster_whisper import WhisperModel
segs, _ = WhisperModel(os.environ.get('WHISPER', 'medium'), device='cpu', compute_type='int8').transcribe(os.path.join(D, 'voix.mp3'), language=LG, word_timestamps=True, condition_on_previous_text=False)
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
assert max(b[0] for b in P['beats']) < len(PH), ('beat après la dernière phrase', len(PH))
info = subprocess.run([FF, '-hide_banner', '-i', os.path.join(D, 'voix.mp3')], capture_output=True, text=True).stderr
hh, mm, ss = info.split('Duration: ')[1].split(',')[0].split(':'); DUREE = round(int(hh) * 3600 + int(mm) * 60 + float(ss) + 1.0, 2)
ta = next((b[0] for b in P['beats'] if b[1] == 'appli'), None)
if ta is not None: print('APPLI CITÉE à', PH[ta][0][1], 's'); assert 3 <= PH[ta][0][1] <= 15.5
assert [b[2]['n'] for b in P['beats'] if b[1] == 'avis'] == list(range(1, len(P['matchs']) + 1))
P.update(ph=PH, duree=DUREE, pages=PAGES, tx=TX)
ST = P.get('style', 'multi')
html = open(os.path.join(ICI, f'z{ST}.gabarit.html')).read().replace('/*DATA*/', 'window.D=' + json.dumps(P, ensure_ascii=False) + ';')
open(os.path.join(ICI, 'motion-saas', f'z{ST}-{NOM}.html'), 'w').write(html)
print(len(PH), 'phrases', DUREE, 's')
