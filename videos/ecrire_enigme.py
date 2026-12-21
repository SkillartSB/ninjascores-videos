# ecrire_enigme.py (17/12/2026) — script d'une vidéo « équipe mystère » par Claude, puis vérification stricte.
#   python3 ecrire_enigme.py <dossier du jour> <pays>   → <dossier>/<pays>/script.txt, enigme.json, plan.json
# Format validé par Jules le 17/12 (« reprends ce format exact ») = la vidéo Bundesliga du 12/12 (2026-12-12-enigme-bl-fr) :
# ouverture « ON ANALYSE 5 MATCHS DE … » + énigme (une équipe et une stat frappante), puis pour chaque match une question
# chiffrée, sa réponse, une 2e stat, l'avis coché ; un indice (1re lettre) avant la fin ; le match de l'équipe mystère en
# dernier avec la révélation ; « Alors, tu l'avais ? / Dis-le en commentaire ».
# Claude écrit un PLAN ; les chiffres à l'écran sont repris des fiches par ce programme, jamais de Claude, et chaque chiffre
# prononcé est contrôlé contre la fiche (4 essais). Le 2e pays et les suivants doivent se distinguer des précédents.
import glob, json, os, re, sys, unicodedata
from datetime import date
import anthropic
from langues import L as LANGUES, HEURES, MINUTES_AUTRES
D, LG = sys.argv[1], sys.argv[2]; X = LANGUES[LG]
OUT = os.path.join(D, LG); ICI = os.path.dirname(os.path.abspath(__file__))
CA = json.load(open(os.path.join(OUT, 'candidats.json'))); TITRE = CA['titre']
M = json.load(open(os.path.join(OUT, 'matchs.json'))); N = len(M)
J = date.fromisoformat(os.path.basename(os.path.normpath(D))); JOUR = X['jours'][J.weekday()]
FICHES = os.path.join(D, 'fiches')

def lignes(i):
    L = [x.strip() for x in open(os.path.join(FICHES, f'{i}-pronostics.txt')) if x.strip()]
    R = {}
    for k in range(2, len(L) - 2):
        if re.match(r'^\d+/\d+$', L[k - 1]) and re.match(r'^\d+%$', L[k - 2]) and re.match(r'^\d+%$', L[k + 1]) and re.match(r'^\d+/\d+$', L[k + 2]):
            R.setdefault(L[k], (tuple(map(int, L[k - 1].split('/'))), tuple(map(int, L[k + 2].split('/')))))
    F = [dict(equipe=L[k - 1], resume=L[k].split(' · ')[0], derniers=''.join(L[k + 1:k + 11]))
         for k in range(1, len(L) - 11) if re.match(r'^\d+V \d+N \d+D', L[k]) and all(c in ('V', 'N', 'D') for c in L[k + 1:k + 11])]
    return R, F[:2]
ROWS, FORMES = zip(*[lignes(m['id']) for m in M])
donnees = []
for k, m in enumerate(M):
    donnees.append(f"MATCH {k} — {m['dom']} (domicile) contre {m['ext']} (extérieur) · {m['comp']} ({m['pays_comp']}) · coup d'envoi {m['heure']} heure de Paris")
    for f in FORMES[k]: donnees.append(f"  forme {f['equipe']} : {f['resume']} (10 derniers, du plus récent : {' '.join(f['derniers'])})")
    donnees.append('  tendances (ligne | domicile | extérieur) :')
    for row, (d, e) in ROWS[k].items(): donnees.append(f'    {row} | {d[0]}/{d[1]} | {e[0]}/{e[1]}')
DONNEES = '\n'.join(donnees)
REGLES = open(os.path.join(ICI, 'regles', f'enigme-{LG}.md')).read()

S = lambda: {"type": "string"}
STAT = {"type": "object", "additionalProperties": False, "required": ["ligne", "cote", "phrase", "legende", "rouge"],
        "properties": {"ligne": S(), "cote": {"type": "string", "enum": ["dom", "ext"]}, "phrase": S(), "legende": S(), "rouge": {"type": "boolean"}}}
QUESTION = {"type": "object", "additionalProperties": False, "required": ["ligne", "cote", "question", "reponse", "legende", "rouge"],
            "properties": {"ligne": S(), "cote": {"type": "string", "enum": ["dom", "ext"]}, "question": S(), "reponse": S(), "legende": S(), "rouge": {"type": "boolean"}}}
SCHEMA = {"type": "object", "additionalProperties": False,
  "required": ["noms", "ordre", "mystere", "intro", "matchs", "indice", "final", "fin"],
  "properties": {
    "noms": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["match", "dom", "ext"],
             "properties": {"match": {"type": "integer"}, "dom": S(), "ext": S()}}},
    "ordre": {"type": "array", "items": {"type": "integer"}},
    "mystere": {"type": "object", "additionalProperties": False,
                "required": ["match", "cote", "ligne", "stat_ecran", "revele_ecran", "indice_lettre", "indice_ecran"],
                "properties": {"match": {"type": "integer"}, "cote": {"type": "string", "enum": ["dom", "ext"]}, "ligne": S(), "stat_ecran": S(),
                               "revele_ecran": S(), "indice_lettre": S(), "indice_ecran": S()}},
    "intro": {"type": "array", "items": S()},
    "matchs": {"type": "array", "items": {"type": "object", "additionalProperties": False,
               "required": ["match", "debut", "question", "suite", "avis", "avis_ecran"],
               "properties": {"match": {"type": "integer"}, "debut": S(), "question": QUESTION, "suite": STAT, "avis": S(), "avis_ecran": S()}}},
    "indice": {"type": "array", "items": S()},
    "final": {"type": "object", "additionalProperties": False, "required": ["debut", "heure", "forme", "stat", "revele", "adverse", "avis", "avis_ecran"],
              "properties": {"debut": S(), "heure": S(), "forme": S(), "stat": S(), "revele": S(), "adverse": STAT, "avis": S(), "avis_ecran": S()}},
    "fin": {"type": "array", "items": S()}}}

def plat(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn').replace('’', "'").replace('-', ' ')
def mots(s): return re.findall(r"[a-zàâäéèêëîïôöùûüçìáíóúãõòąćęłńśźż0-9]+", s.lower().replace('’', "'"))
def nombres(s):
    out = []
    for w in mots(s):
        if w.isdigit(): out.append(int(w))
        elif w in X['nb']: out.append(X['nb'][w])
    return out
def seuils(row):
    S_ = set()
    for x in re.findall(r'\d+(?:,\d+)?', row):
        if ',' in x: a = int(x.split(',')[0]); S_ |= {a, a + 1}
        else: S_.add(int(x))
    return S_
def sans_article(nom):
    n = nom.strip()
    for a in X['articles']:
        if n.lower().startswith(a): return n[len(a):]
    return n
def cote_ok(row, cote):
    r = row.lower()
    return not (('domicile' in r and cote != 'dom') or ('extérieur' in r and cote != 'ext'))

def verifier(p, refs):
    E = []
    if sorted(p['ordre']) != list(range(N)): E.append(f'ordre doit contenir chaque match une fois : {list(range(N))}')
    if sorted(x['match'] for x in p['noms']) != list(range(N)): E.append('noms : un élément par match')
    NOMS = {x['match']: x for x in p['noms']}
    mq = p['mystere']; mm = mq['match']
    if p['ordre'] and p['ordre'][-1] != mm: E.append('le match de l’équipe mystère est TOUJOURS le dernier de « ordre »')
    # 22/12 (PL, Jules : « buggé de 1:10 à 1:20 ») : une énigme sur « Gagne la rencontre » affichait deux fois le même bloc de forme
    # (la forme est déjà montrée juste avant la stat), et une stat adverse sur cette ligne ajoutait un 3e grand bloc caché par l'avis.
    if mq['ligne'] == 'Gagne la rencontre': E.append('mystere.ligne ne peut pas être « Gagne la rencontre » : ses victoires sont déjà affichées (final.forme) juste avant la stat ; choisis une autre ligne (buts marqués, les deux équipes marquent, clean sheets…)')
    if p['final']['adverse']['ligne'] == 'Gagne la rencontre': E.append('final.adverse.ligne ne peut pas être « Gagne la rencontre » (bloc trop haut, caché par l’avis) : prends une autre ligne pour l’adversaire')
    if [x['match'] for x in p['matchs']] != p['ordre'][:-1]: E.append('« matchs » = les matchs de « ordre » sauf le dernier (celui de l’équipe mystère, qui est dans « final »), dans le même ordre')
    def ligne_ok(m, l, cote, ou):
        if not (0 <= m < N) or l not in ROWS[m]: E.append(f'{ou} : la ligne « {l} » n’existe pas dans la fiche du match {m} (copie un libellé exact)'); return False
        if not cote_ok(l, cote): E.append(f'{ou} : la ligne « {l} » se lit seulement côté {"dom" if "domicile" in l else "ext"}'); return False
        return True
    def controle(phrase, m, l, cote, ou):
        d, e = ROWS[m][l]; a, b = d if cote == 'dom' else e
        ok = {1} | seuils(l) | {a, b}
        dit = nombres(phrase); W = set(mots(phrase))
        faux = [x for x in dit if x not in ok]
        if faux: E.append(f'{ou} : « {phrase} » contient {faux}, absent de la fiche ({l} = {a}/{b})')
        if a not in dit and not (a == b and W & X['tous']) and not (a == 0 and W & X['jamais']):
            E.append(f'{ou} : « {phrase} » ne dit pas le chiffre {a}/{b} de la fiche pour « {l} »')
    def nom_dans(nom, txt): n = plat(sans_article(nom)); return len(n) > 2 and n in plat(txt)
    # l'énigme
    if 0 <= mm < N and ligne_ok(mm, mq['ligne'], mq['cote'], 'mystère'):
        d, e = ROWS[mm][mq['ligne']]; a, b = d if mq['cote'] == 'dom' else e
        haut = b >= 4 and a / b >= .8; bas = a == 0 and b >= 8
        if not (haut or bas): E.append(f'mystère : la stat {a}/{b} n’est pas assez frappante (il faut au moins 8/10, 4/4, 5/5… ou 0 sur au moins 8)')
        for k in range(N):
            if mq['ligne'] not in ROWS[k]: continue
            for c, (x, y) in zip(('dom', 'ext'), ROWS[k][mq['ligne']]):
                if (k, c) == (mm, mq['cote']) or not cote_ok(mq['ligne'], c) or not y: continue
                if (haut and x / y >= a / b) or (bas and x == 0):
                    E.append(f'mystère : l’énigme a deux réponses, l’équipe {c} du match {k} a aussi {x}/{y} sur « {mq["ligne"]} » (choisis une stat que SEULE l’équipe mystère a)')
        nm = NOMS.get(mm, {}).get(mq['cote'], '')
        lettre = plat(sans_article(nm))[:1].upper()
        if mq['indice_lettre'].strip().upper() != lettre: E.append(f'indice_lettre doit être « {lettre} » (1re lettre de « {sans_article(nm)} »)')
        if len(p['indice']) == 2 and not re.search(rf'(^|[\s«"]){re.escape(lettre)}([\s».!?"]|$)', p['indice'][1]): E.append(f'indice : la 2e phrase doit donner la lettre « {lettre} » (« Un indice, son nom commence par un {lettre}. »)')
        avant = p['intro'] + p['indice'] + [y for x in p['matchs'] for y in (x['debut'], x['question']['question'], x['question']['reponse'], x['suite']['phrase'], x['avis'])] \
                + [p['final'][k] for k in ('debut', 'heure', 'forme', 'stat')] + [mq['stat_ecran'], mq['indice_ecran']] + [x['avis_ecran'] for x in p['matchs']]
        for ph in avant:
            if nom_dans(nm, ph): E.append(f'le nom de l’équipe mystère apparaît avant la révélation : « {ph} »')
        if not nom_dans(nm, p['final']['revele']): E.append(f'final.revele doit nommer l’équipe mystère (« {nm} »)')
        if len(p['intro']) == 3:
            controle(p['intro'][1], mm, mq['ligne'], mq['cote'], 'intro (énigme)')
            if not any(X['nb'].get(w) == b for w in mots(p['intro'][1])): E.append(f'intro : la 2e phrase doit dire le nombre de matchs de la stat en lettres ({b})')
        controle(p['final']['stat'], mm, mq['ligne'], mq['cote'], 'final.stat')
        if 'Gagne la rencontre' in ROWS[mm]: controle(p['final']['forme'], mm, 'Gagne la rencontre', mq['cote'], 'final.forme')
        else: E.append('le match mystère n’a pas la ligne « Gagne la rencontre »')
        ad = p['final']['adverse']
        if ad['cote'] == mq['cote']: E.append('final.adverse = une stat de L’ADVERSAIRE de l’équipe mystère')
        if ligne_ok(mm, ad['ligne'], ad['cote'], 'final.adverse'): controle(ad['phrase'], mm, ad['ligne'], ad['cote'], 'final.adverse')
        # horaire et lieu du match mystère
        h, mi = map(int, M[mm]['heure'].split(':')); hp = plat(p['final']['heure'])
        if plat(HEURES[LG][h]) not in hp: E.append(f'final.heure doit dire l’heure « {HEURES[LG][h]} » ({M[mm]["heure"]} heure de Paris)')
        if mi and not any(plat(w) in hp for w in X['minutes'].get(mi, [MINUTES_AUTRES[LG].get(mi, '§')])): E.append(f'final.heure doit dire les minutes ({mi})')
        lieu = X['domicile'] if mq['cote'] == 'dom' else X['exterieur']
        if not any(plat(w) in hp for w in lieu): E.append(f'final.heure doit dire où elle joue ({" / ".join(lieu)})')
    if len(p['intro']) != 3: E.append('intro : exactement 3 phrases (le programme, l’énigme, « Trouve-la avant la fin. »)')
    if len(p['indice']) != 2: E.append('indice : exactement 2 phrases')
    if len(p['fin']) != 2: E.append('fin : exactement 2 phrases')
    for x in p['matchs']:
        k = x['match']; q, s = x['question'], x['suite']; ou = f'match {k}'
        if ligne_ok(k, q['ligne'], q['cote'], ou):
            controle(q['question'] + ' ' + q['reponse'], k, q['ligne'], q['cote'], ou + ' (question + réponse)')
            controle(q['reponse'], k, q['ligne'], q['cote'], ou + ' (réponse)')
            if not q['question'].strip().endswith('?'): E.append(f'{ou} : la question finit par « ? »')
        if ligne_ok(k, s['ligne'], s['cote'], ou): controle(s['phrase'], k, s['ligne'], s['cote'], ou)
        if (q['ligne'], q['cote']) == (s['ligne'], s['cote']): E.append(f'{ou} : la suite doit citer une autre stat que la question')
        if 0 <= k < N and any(X['nb'].get(w, 0) > 1 or plat(w) in [plat(v) for v in HEURES[LG].values()] for w in mots(x['debut'])):
            h, mi = map(int, M[k]['heure'].split(':'))
            if plat(HEURES[LG][h]) not in plat(x['debut']): E.append(f'{ou} : « {x["debut"]} » donne une heure fausse (coup d’envoi {M[k]["heure"]})')
    for j, avis in enumerate([x['avis'] for x in p['matchs']] + [p['final']['avis']]):
        if j < len(X['ordinaux']) and X['ordinaux'][j] not in avis.lower(): E.append(f'avis n°{j + 1} : doit contenir « {X["ordinaux"][j]} » (« {avis} »)')
    TOUT = p['intro'] + [y for x in p['matchs'] for y in (x['debut'], x['question']['question'], x['question']['reponse'], x['suite']['phrase'], x['avis'])] \
           + p['indice'] + [p['final'][k] for k in ('debut', 'heure', 'forme', 'stat', 'revele')] + [p['final']['adverse']['phrase'], p['final']['avis']] + p['fin']
    for ph in TOUT:
        if ':' in ph: E.append(f'pas de deux-points : « {ph} »')
        if not re.search(r'[.!?]$', ph.strip()): E.append(f'chaque phrase finit par . ! ou ? : « {ph} »')
        if re.search(r'[.!?]\s+\S', ph.strip()): E.append(f'une seule phrase par élément : « {ph} »')
        if re.search(r'\d', ph): E.append(f'nombres en lettres uniquement : « {ph} »')
        for w in X['interdits']:
            if w in ph.lower() + ' ': E.append(f'mot interdit « {w.strip()} » : « {ph} »')
    nm_ = sum(len(mots(ph)) for ph in TOUT)
    lo, hi = X.get('mots', {5: (215, 300), 4: (180, 260), 3: (150, 220)}).get(N, (150, 300))   # 22/12 : PL plus court (mots longs, 205 mots = 1 min 23)
    if not lo <= nm_ <= hi: E.append(f'{nm_} mots au total : vise {lo} à {hi} mots pour {N} matchs')
    for pays, ref in refs.items():          # chaque pays a sa vidéo (TikTok repère les montages copiés)
        if {m['id'] for m in json.load(open(os.path.join(D, pays, 'matchs.json')))} & {m['id'] for m in M}:
            idr = {k: m['id'] for k, m in enumerate(json.load(open(os.path.join(D, pays, 'matchs.json'))))}
            idm = {k: m['id'] for k, m in enumerate(M)}
            if (idr.get(ref['mystere']['match']), ref['mystere']['cote']) == (idm.get(mm), mq['cote']): E.append(f'même équipe mystère que la vidéo {pays} : choisis-en une autre')
            vus = {(idr.get(x['match']), y['ligne']) for x in ref['matchs'] for y in (x['question'], x['suite'])}
            for x in p['matchs']:
                if (idm.get(x['match']), x['question']['ligne']) in vus: E.append(f'match {x["match"]} : la question « {x["question"]["ligne"]} » est déjà dans la vidéo {pays}, prends une autre stat')
    return E, TOUT

refs = {}
for f in sorted(glob.glob(os.path.join(D, '*', 'plan.json'))):
    pays = os.path.basename(os.path.dirname(f))
    if pays != LG: refs[pays] = json.load(open(f))
titre_txt = TITRE['nom'] or f'les plus gros matchs du {JOUR}'
demande = (f"Vidéo des matchs du {JOUR} {J.day} {X['mois'][J.month - 1]} ({N} matchs, {titre_txt}), postée la veille au soir.\n\n"
           f"DONNÉES DES FICHES NINJASCORES :\n{DONNEES}\n")
for pays, ref in refs.items():
    demande += (f"\nVIDÉO DÉJÀ ÉCRITE POUR LE COMPTE « {pays} » (ses matchs : " + ', '.join(f"{m['dom']}–{m['ext']}" for m in json.load(open(os.path.join(D, pays, 'matchs.json'))))
                + ") — ne la reproduis pas : autre équipe mystère, autres stats :\n" + json.dumps(ref, ensure_ascii=False))
msgs = [{"role": "user", "content": demande}]
if os.environ.get('PLAN'):          # test : plan fourni à la main, pas d'appel à Claude
    p = json.load(open(os.environ['PLAN'])); E, TOUT = verifier(p, refs)
    for e in E: print('   ', e)
    if E: sys.exit(f'{len(E)} erreurs')
    print('plan OK,', sum(len(mots(x)) for x in TOUT), 'mots')
for essai in range(0 if os.environ.get('PLAN') else 4):
    if essai == 0: client = anthropic.Anthropic()
    commun = dict(max_tokens=16000, system=[{"type": "text", "text": REGLES, "cache_control": {"type": "ephemeral"}}], messages=msgs)
    if essai < 3:
        r = client.messages.create(model='claude-sonnet-5-5', output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}}, **commun)
    else:
        r = client.beta.messages.create(model='claude-opus-5-5', betas=['server-side-fallback-2026-07-01'], fallbacks='default',
                                        output_config={"effort": "high", "format": {"type": "json_schema", "schema": SCHEMA}}, **commun)
    if r.stop_reason == 'refusal': sys.exit('Claude a refusé : ' + str(r.stop_details))
    txt = next(b.text for b in r.content if b.type == 'text'); p = json.loads(txt)
    try: E, TOUT = verifier(p, refs)
    except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as e: E = [f'plan illisible ({type(e).__name__} {e}) : respecte exactement la structure demandée']
    print(f'essai {essai + 1} ({r.model}) :', 'OK' if not E else f'{len(E)} erreurs', '·', r.usage.input_tokens, 'entrée', r.usage.output_tokens, 'sortie')
    if not E: break
    for e in E: print('   ', e)
    msgs += [{"role": "assistant", "content": txt}, {"role": "user", "content": "Corrige ces erreurs et renvoie le plan complet :\n- " + '\n- '.join(E)}]
else:
    if not os.environ.get('PLAN'): sys.exit('script refusé par les vérifications après 4 essais')

# ── montage : script.txt + enigme.json (chiffres repris des fiches)
NOMS = {x['match']: x for x in p['noms']}; CO = {'dom': 0, 'ext': 1}
def sous(row, sur, gabarit): r = row.lower(); return X[gabarit]['dom' if 'domicile' in r else 'ext' if 'extérieur' in r else 'tous'].format(sur=sur)
def bloc(k, ligne, cote, leg, rouge=False, **extra):
    d, e = ROWS[k][ligne]; a, b = d if cote == 'dom' else e
    if ligne == 'Gagne la rencontre' and b == 10 and len(FORMES[k]) == 2 and FORMES[k][CO[cote]]['derniers'].count('V') == a:
        return dict(t='forme', row=ligne, cote=CO[cote], n=a, sur=b, **extra)
    z = dict(t='compte', row=ligne, cote=CO[cote], n=a, sur=b, sous=sous(ligne, b, 'sous'), leg=leg, **extra)
    if rouge: z['rouge'] = True
    return z
def base(k, avis_ecran):
    m, n = M[k], NOMS[k]
    return dict(id=m['id'], dom=f"t{m['id_dom']}", ext=f"t{m['id_ext']}", id_dom=m['id_dom'], id_ext=m['id_ext'], saison=m['saison'],
                nd=n['dom'], ne=n['ext'], h=m['heure'], comp=m['comp'], avis=avis_ecran)
Lph, MS = list(p['intro']), []; ia = min(3, N - 1); ind_ph = None
for i, k in enumerate(p['ordre']):
    if i == ia: Lph.append(p['indice'][0]); ind_ph = len(Lph); Lph.append(p['indice'][1])
    if i < N - 1:
        x = p['matchs'][i]; q, s = x['question'], x['suite']; m = base(k, x['avis_ecran'])
        m['debut'] = len(Lph); Lph.append(x['debut'])
        b0 = bloc(k, q['ligne'], q['cote'], q['legende'], q['rouge'], ph=len(Lph)); Lph.append(q['question']); b0['rev'] = len(Lph); Lph.append(q['reponse'])
        b1 = bloc(k, s['ligne'], s['cote'], s['legende'], s['rouge'], ph=len(Lph)); Lph.append(s['phrase'])
        if b1['t'] == 'compte': b1['rev'] = b1['ph']
        m['blocs'] = [b0, b1]; m['avis_ph'] = len(Lph); Lph.append(x['avis'])
    else:
        f, mq = p['final'], p['mystere']; m = base(k, f['avis_ecran'])
        m['debut'] = len(Lph); Lph.append(f['debut']); m['heure_ph'] = len(Lph); Lph.append(f['heure'])
        b0 = bloc(k, 'Gagne la rencontre', mq['cote'], '', cache=True, ph=len(Lph)); Lph.append(f['forme'])
        b1 = bloc(k, mq['ligne'], mq['cote'], mq['stat_ecran'].capitalize(), cache=True, ph=len(Lph)); Lph.append(f['stat'])
        m['revele_ph'] = len(Lph); Lph.append(f['revele'])
        ad = f['adverse']; b2 = bloc(k, ad['ligne'], ad['cote'], ad['legende'], ad['rouge'], ph=len(Lph)); Lph.append(ad['phrase'])
        for b in (b0, b1, b2):
            if b['t'] == 'compte': b['rev'] = b['ph']
        m['blocs'] = [b0, b1, b2]; m['avis_ph'] = len(Lph); Lph.append(f['avis'])
    MS.append(m)
fin_ph = len(Lph); Lph += p['fin']
mq = p['mystere']; d, e = ROWS[mq['match']][mq['ligne']]; a, b = d if mq['cote'] == 'dom' else e
mot = next(w for w in mots(p['intro'][1]) if X['nb'].get(w) == b)
JOURM = JOUR.upper()
if TITRE['type'] == 'ligue':
    nom = TITRE['nom']; t3 = X['t3_ligue'].format(nom=nom)
    if LG in ('fr', 'yt') and nom[0] in 'AEIOUÉÈ': t3 = 'D’' + nom
else: t3 = X['t3_jour'].format(jour=X['jours_t3'][J.weekday()] if X.get('jours_t3') else JOURM)   # 22/12 : PL « WE WTOREK »
E_ = dict(langue=X['whisper'], date=f"{JOUR.capitalize()} {J.day} {X['mois'][J.month - 1]}", fond=TITRE['fond'],
          intro=dict(jour=JOURM, t1=X['t1'], t2=X.get('t2n', {}).get(N, X['t2']).format(n=N), t3=t3, joueurs=[]), textes=X['textes'], couleurs={},
          mystere=dict(idx=N - 1, cote=CO[mq['cote']], stat=mq['stat_ecran'].upper(), n=a, sur=b, row=mq['ligne'], indice_txt=mq['indice_ecran'].upper(),
                       revele_txt=mq['revele_ecran'].upper(), mot=mot, carte_txt=sous(mq['ligne'], b, 'carte'), indice_ph=ind_ph, fin_ph=fin_ph, devine_ph=2),
          ouverture=dict(stat_mot=mot, devine_ph=2), matchs=MS, stores=True, stores_pop=[0, 2, 3], cta_style='goal', indice_avant=ia, fiches='../fiches')
open(os.path.join(OUT, 'script.txt'), 'w').write('\n'.join(x.strip() for x in Lph) + '\n')
json.dump(E_, open(os.path.join(OUT, 'enigme.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(p, open(os.path.join(OUT, 'plan.json'), 'w'), ensure_ascii=False, indent=1)
print(open(os.path.join(OUT, 'script.txt')).read())
