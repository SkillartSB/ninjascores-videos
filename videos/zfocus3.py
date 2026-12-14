# zfocus3.py (08/12/2026) — « focus 1 match » v3 : la vidéo se passe DANS la fiche de l'appli NinjaScores (vraies captures),
# caméra qui défile, page floutée, ligne de stat qui se soulève, pastille entourée, curseur ; avis cochés ; 60 i/s, sans sous-titres.
# Jules (08/12) : « dans la qualité de montage on est en dessous de Zonestat ».
#   1) captures : PRO=1 node capture_fiche.mjs <id> pronostics <dossier>/app/pronostics-pro.png "<libellés>"
#                 node capture_fiche.mjs <id> tete-a-tete <dossier>/app/tat.png "Victoires"
#   2) sh zfocus3_rendu.sh <dossier> "<sortie.mp4>"
# match.json (même dossier que zfocus) : beats [[phrase, type, {…}]]
#   stat {page: pro|tat, row, cote 0|1|2, n, sur (si cote 2 : n2, sur2), titre, val, pro?, hook?, l1?, l2?, l_ph?}
#   h2h {page: tat, titre, val, critere, compte, n, ligne? (date jj/mm/aa : une seule ligne soulevée), hook?, l1?, l2?, l_ph?}
#   affiche {titre, l1} | appli | avis {n, txt} | question {q: [..]}
# 09/12 : "intro": {jour, equipes, l1, duree?} dans match3.json = écran « ON ANALYSE … » les 1,7 premières s (Jules : comme Zonestat), voix inchangée.
# Garde-fous : chaque chiffre est vérifié dans la fiche texte (verif_row) ET dans le texte de la ligne capturée.
import json, os, re, sys, subprocess, unicodedata, difflib
from PIL import Image, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.abspath(sys.argv[1]); NOM = os.path.basename(D)
FF = os.path.expanduser('~/Library/Python/3.9/bin/ffmpeg')
P = json.load(open(os.path.join(D, 'match3.json')))
FI = os.path.join(os.path.normpath(os.path.join(D, P.get('fiches', '../fiches'))), str(P['id']))
def norm(m):
    m = unicodedata.normalize('NFD', m.lower()); return re.sub('[^a-z0-9]', '', ''.join(c for c in m if unicodedata.category(c) != 'Mn'))
# ── fiche texte
L = [x.strip() for x in open(FI + '-pronostics.txt') if x.strip()]
ROWS = []
for k in range(2, len(L) - 2):
    if re.match(r'^\d+/\d+$', L[k - 1]) and re.match(r'^\d+%$', L[k - 2]) and re.match(r'^\d+%$', L[k + 1]) and re.match(r'^\d+/\d+$', L[k + 2]): ROWS.append([L[k], L[k - 1], L[k + 2]])
TAT = [x.strip() for x in open(FI + '-tete-a-tete.txt') if x.strip()] if os.path.exists(FI + '-tete-a-tete.txt') else []
H2H = []
for x in TAT:
    m = re.match(r'^(\d\d)/(\d\d)/\d\d(\d\d) (.+?) (\d+) - (\d+) (.+)$', x)
    if m: H2H.append(dict(d=f'{m[1]}/{m[2]}/{m[3]}', a=m[4], sa=int(m[5]), sb=int(m[6]), b=m[7]))
def ok(r, c):
    t, _, e = c.partition(':')
    if t == 'btts': return r['sa'] > 0 and r['sb'] > 0
    if t == 'nul': return r['sa'] == r['sb']
    sa, sb = (r['sa'], r['sb']) if r['a'] == e else (r['sb'], r['sa'])
    assert e in (r['a'], r['b']), (e, r)
    return {'gagne': sa > sb, 'pasgagne': sa <= sb, 'marque': sa > 0, 'cleansheet': sb == 0}[t]
# ── captures : découpe utile (jamais « Nos pronostics » ni cotes), version floutée, rectangles
APP = os.path.join(D, 'app'); PAGES = {}
# 08/12/2026 (Jules) : quand la page est nette (affiche, « appli »), la barre de menus (Résumé, Cotes, Pronostics…) et TOUTES
# les pastilles « 90 % · 9/10 » sont floutées : un écran plein de pourcentages passe mal sur TikTok. La ligne soulevée reste nette.
def zones(im, lignes):
    W, H = im.size; px = im.load(); Z = []
    y = 150 * 3                                    # barre de menus : bande blanche sous l'en-tête violet, jusqu'au filet gris
    while y < 450 * 3 and px[18, y] != (255, 255, 255): y += 1
    y1 = y
    while y < 450 * 3 and px[18, y] == (255, 255, 255): y += 1
    if y1 < y < 450 * 3: Z.append((0, y1, W, y + 3))
    sat = lambda p: max(p) - min(p) > 70
    y0 = max(int(min([l['y'] for l in lignes.values() if l and l['y'] > 330] or [99999]) * 3) - 15, Z[0][3] if Z else 0)   # 1re ligne de stats, sous les menus (pas la forme V/N/D)
    for xb, xc in ((35 * 3, 56 * 3), (355 * 3, 334 * 3)):   # bord intérieur (sans texte) et centre des pastilles gauche / droite
        y = y0
        while y < H:
            if sat(px[xb, y]):
                d = y
                while y < H and sat(px[xb, y]): y += 1
                if 14 * 3 <= y - d <= 40 * 3: Z.append((xc - 30 * 3, d - 4 * 3, xc + 30 * 3, y + 4 * 3))
            y += 1
    return Z
def masque(im, lignes, pastilles=True):
    m = im.copy()
    Z = zones(im, lignes)
    if not pastilles: Z = Z[:1]                    # page Classement : seulement la barre de menus (08/12)
    for z in Z:
        a = (max(0, z[0] - 40), max(0, z[1] - 40), min(im.width, z[2] + 40), min(im.height, z[3] + 40))
        f = im.crop(a).filter(ImageFilter.GaussianBlur(14)); m.paste(f.crop((z[0] - a[0], z[1] - a[1], z[2] - a[0], z[3] - a[1])), z[:2])
    print('  masque :', len(Z), 'zones floutées (menus + pastilles)')
    return m
def page(nom, fichier, bas, pastilles=True):
    im = Image.open(os.path.join(APP, fichier)).convert('RGB'); j = json.load(open(os.path.join(APP, fichier.replace('.png', '.json'))))
    bas = min(int(bas * 3), im.height); im = im.crop((0, 0, im.width, bas))
    im.save(os.path.join(APP, f'z3-{nom}.jpg'), quality=93); im.filter(ImageFilter.GaussianBlur(16)).save(os.path.join(APP, f'z3-{nom}-flou.jpg'), quality=85)
    masque(im, j['lignes'], pastilles).save(os.path.join(APP, f'z3-{nom}-m.jpg'), quality=93)
    PAGES[nom] = dict(src=f'../2026-12-analyse-1match/{NOM}/app/z3-{nom}.jpg', flou=f'../2026-12-analyse-1match/{NOM}/app/z3-{nom}-flou.jpg',
                      masque=f'../2026-12-analyse-1match/{NOM}/app/z3-{nom}-m.jpg', H=bas / 3, lignes=j['lignes'], h2h=j['h2h'])

jp = json.load(open(os.path.join(APP, 'pronostics-pro.json'))); fin = jp['lignes']['Moins de 4 tirs cadrés']
page('pro', 'pronostics-pro.png', fin['y'] + fin['h'] + 60)
if os.path.exists(os.path.join(APP, 'tat.json')):
    jt = json.load(open(os.path.join(APP, 'tat.json'))); dern = jt['h2h'][-1]
    page('tat', 'tat.png', dern['y'] + dern['h'] + 700)  # suite floutée sous la carte (bloc texte, jamais net)
# 08/12/2026 (Jules : « l'axe buteur si ça a de l'intérêt ») : onglet Tableau de la fiche, bloc « Top buteurs » de la compétition
#   capture : node capture_fiche.mjs <id> tableau <dossier>/app/classement.png "<Nom tel qu'affiché>|…"
if os.path.exists(os.path.join(APP, 'classement.json')):
    jc = json.load(open(os.path.join(APP, 'classement.json')))
    page('cls', 'classement.png', max(l['y'] + l['h'] for l in jc['lignes'].values() if l) + 520, pastilles=False)  # suite floutée sous la carte (bloc texte, jamais net)
def nums(t): return [tuple(map(int, x.split('/'))) for x in re.findall(r'\d+/\d+', t)]
def verif_row(row, cote, n, sur, quoi):
    r = next((r for r in ROWS if r[0] == row), None); assert r, (quoi, row)
    assert [int(x) for x in r[1 + cote].split('/')] == [n, sur], (quoi, 'fiche', r)
    c = PAGES['pro']['lignes'][row]; assert c, (quoi, 'ligne absente de la capture', row)
    assert nums(c['t'])[cote] == (n, sur), (quoi, 'capture', c['t']); print('  OK', quoi, row, ['dom', 'ext'][cote], f'{n}/{sur}')
for ph, ty, *pr in P['beats']:
    b = pr[0] if pr else {}
    if ty == 'stat':
        if b['cote'] == 2: verif_row(b['row'], 0, b['n'], b['sur'], ph); verif_row(b['row'], 1, b['n2'], b['sur2'], ph)
        else: verif_row(b['row'], b['cote'], b['n'], b['sur'], ph)
        b['rect'] = PAGES['pro']['lignes'][b['row']]
    if ty == 'buteur':                             # buteur {row, n, row2?, n2?, titre, val, hook?} : ligne(s) du Top buteurs
        import urllib.request
        TOP = json.load(urllib.request.urlopen(urllib.request.Request(f"https://ninjascores.com/api/foot/?path=players/topscorers&league={P.get('ligue', 2)}&season={P.get('saison', 2026)}", headers={'User-Agent': 'Mozilla/5.0'})))['response']
        rs, pills = [], []
        for row, n in ((b['row'], b['n']), (b.get('row2'), b.get('n2'))):
            if not row: continue
            c = PAGES['cls']['lignes'][row]; assert c, (ph, 'buteur absent de la capture', row)
            assert re.findall(r'(\d+)\s*BUTS', c['t'])[-1] == str(n), (ph, 'capture', row, c['t'])
            api = [x for x in TOP if norm(x['player']['name']) == norm(row)]; assert api and api[0]['statistics'][0]['goals']['total'] == n, (ph, 'API', row, api[:1])
            rs.append(c); pills.append(c['fin']); print('  OK buteur', row, n, 'buts (capture + API)')
        y0 = min(r['y'] for r in rs); y1 = max(r['y'] + r['h'] for r in rs)
        b['rect'] = dict(x=rs[0]['x'], y=y0, w=rs[0]['w'], h=y1 - y0); b['pills'] = [dict(x=q['x'] - 6, y=q['y'] - 2, w=q['w'] + 12, h=q['h'] + 4) for q in pills]
    if ty == 'h2h':
        lst = H2H[:b['n']]; b['ok'] = [ok(r, b['critere']) for r in lst] if b.get('critere') else [False] * len(lst)
        if b.get('critere'): assert sum(b['ok']) == b['compte'], (ph, b['critere'], b['ok'])
        cap = PAGES['tat']['h2h']; assert [c['d'] for c in cap[:b['n']]] == [r['d'] for r in lst], (ph, 'ordre des face-à-face', cap, lst)
        for r, c in zip(lst, cap): assert f"{r['sa']}-{r['sb']}" in c['t'], (ph, r, c['t'])
        if b.get('ligne'):
            r = next(r for r in lst if r['d'] == b['ligne']); assert f"{r['sa']}-{r['sb']}" == b['score'], (ph, r); b['idx'] = [c['d'] for c in cap].index(b['ligne'])
        print('  OK h2h', b.get('critere') or b.get('ligne'), b['ok'])
# ── alignement voix / script (whisper)
from faster_whisper import WhisperModel
segs, _ = WhisperModel('medium', device='cpu', compute_type='int8').transcribe(os.path.join(D, 'voix.mp3'), language='fr', word_timestamps=True, condition_on_previous_text=False)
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
    cur.append([m.replace('Pésgé', 'PSG'), round(tps[k][0], 2), round(tps[k][1], 2)])
    if re.search(r'[.!?]$', m): PH.append(cur); cur = []
info = subprocess.run([FF, '-hide_banner', '-i', os.path.join(D, 'voix.mp3')], capture_output=True, text=True).stderr
hh, mm, ss = info.split('Duration: ')[1].split(',')[0].split(':'); DUREE = round(int(hh) * 3600 + int(mm) * 60 + float(ss) + 1.0, 2)
ta = next((b[0] for b in P['beats'] if b[1] == 'appli'), None)  # 08/12 : facultatif (@fc.ninjascores, pas de CTA appli)
if ta is not None: print('APPLI CITÉE à', PH[ta][0][1], 's'); assert 3 <= PH[ta][0][1] <= 15.5  # 09/12 : 3 s (ouverture « On analyse » + focus raccourcis)
assert [b[2]['n'] for b in P['beats'] if b[1] == 'avis'] == [1, 2, 3]
P.update(ph=PH, duree=DUREE, pages=PAGES)
html = open(os.path.join(ICI, 'zfocus3.gabarit.html')).read().replace('/*DATA*/', 'window.D=' + json.dumps(P, ensure_ascii=False) + ';')
open(os.path.join(ICI, 'motion-saas', f'zfocus3-{NOM}.html'), 'w').write(html)
print(len(PH), 'phrases', DUREE, 's')
