# ecrire.py — rédaction du script d'une vidéo « On analyse les N matchs » par Claude, puis vérification stricte.
#   python3 ecrire.py <dossier du jour> <fr|it>   → <dossier>/<pays>/script.txt, multi.json, plan.json, captures.json
# Claude écrit un PLAN (phrases + lignes de stats citées) ; les chiffres des écrans sont repris ici des fiches,
# jamais de Claude. Chaque chiffre prononcé est contrôlé contre la fiche ; en cas d'erreur, Claude corrige (3 essais).
# L'italien est écrit APRÈS le français et doit s'en distinguer (autre accroche, autres stats, autre ordre) : TikTok
# repère les montages copiés d'un pays à l'autre.
import json, os, re, sys, unicodedata
from datetime import date
import anthropic
D, LG = sys.argv[1], sys.argv[2]
OUT = os.path.join(D, LG); os.makedirs(OUT, exist_ok=True)
ICI = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(D, 'matchs.json')))
J = date.fromisoformat(os.path.basename(os.path.normpath(D)))
JOURS = {'fr': ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'],
         'it': ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica']}
JOUR = JOURS[LG][J.weekday()]

def lignes(i):
    L = [x.strip() for x in open(os.path.join(D, 'fiches', f'{i}-pronostics.txt')) if x.strip()]
    R = {}
    for k in range(2, len(L) - 2):
        if re.match(r'^\d+/\d+$', L[k - 1]) and re.match(r'^\d+%$', L[k - 2]) and re.match(r'^\d+%$', L[k + 1]) and re.match(r'^\d+/\d+$', L[k + 2]):
            R.setdefault(L[k], (tuple(map(int, L[k - 1].split('/'))), tuple(map(int, L[k + 2].split('/')))))
    F = [dict(equipe=L[k - 1], resume=L[k].split(' · ')[0], derniers=''.join(L[k + 1:k + 11]))
         for k in range(1, len(L) - 11) if re.match(r'^\d+V \d+N \d+D', L[k]) and all(c in ('V', 'N', 'D') for c in L[k + 1:k + 11])]
    return R, F[:2]
ROWS, FORMES = zip(*[lignes(m['id']) for m in M])

# ── données envoyées à Claude
donnees = []
for k, m in enumerate(M):
    donnees.append(f"MATCH {k} — {m['dom']} (domicile) contre {m['ext']} (extérieur) · {m['comp']} ({m['pays_comp']}) · coup d'envoi {m['heure']} heure de Paris")
    for f in FORMES[k]: donnees.append(f"  forme {f['equipe']} : {f['resume']} (10 derniers, du plus récent : {' '.join(f['derniers'])})")
    donnees.append('  tendances (ligne | domicile | extérieur) :')
    for row, (d, e) in ROWS[k].items(): donnees.append(f'    {row} | {d[0]}/{d[1]} | {e[0]}/{e[1]}')
DONNEES = '\n'.join(donnees)

REGLES = open(os.path.join(ICI, 'regles', f'{LG}.md')).read()
SCHEMA = {"type": "object", "additionalProperties": False,
  "required": ["noms", "ordre", "accroche", "intro", "titre_l2", "matchs", "question", "commentaire", "question_ecran"],
  "properties": {
    "noms": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["match", "dom", "ext"],
             "properties": {"match": {"type": "integer"}, "dom": {"type": "string"}, "ext": {"type": "string"}}}},
    "ordre": {"type": "array", "items": {"type": "integer"}},
    "accroche": {"type": "object", "additionalProperties": False, "required": ["match", "ligne", "cote", "phrases", "carte_l1", "carte_l2"],
                 "properties": {"match": {"type": "integer"}, "ligne": {"type": "string"}, "cote": {"type": "string", "enum": ["dom", "ext"]},
                                "phrases": {"type": "array", "items": {"type": "string"}}, "carte_l1": {"type": "string"}, "carte_l2": {"type": "string"}}},
    "intro": {"type": "string"}, "titre_l2": {"type": "string"},
    "matchs": {"type": "array", "items": {"type": "object", "additionalProperties": False,
               "required": ["match", "annonce", "competition", "stats", "avis", "avis_court"],
               "properties": {"match": {"type": "integer"}, "annonce": {"type": "string"}, "competition": {"type": "string"},
                              "stats": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["ligne", "cote", "phrase", "titre"],
                                        "properties": {"ligne": {"type": "string"}, "cote": {"type": "string", "enum": ["dom", "ext", "les2"]},
                                                       "phrase": {"type": "string"}, "titre": {"type": "string"}}}},
                              "avis": {"type": "string"}, "avis_court": {"type": "string"}}}},
    "question": {"type": "string"}, "commentaire": {"type": "string"},
    "question_ecran": {"type": "array", "items": {"type": "string"}}}}

# ── vérifications
NB = {'fr': dict(zero=0, zéro=0, aucun=0, aucune=0, un=1, une=1, deux=2, trois=3, quatre=4, cinq=5, six=6, sept=7, huit=8, neuf=9, dix=10, onze=11, douze=12),
      'it': dict(zero=0, nessuna=0, nessun=0, uno=1, una=1, un=1, due=2, tre=3, quattro=4, cinque=5, sei=6, sette=7, otto=8, nove=9, dieci=10, undici=11, dodici=12)}[LG]
TOUS = {'fr': {'tous', 'toutes', 'chacun', 'chacune', 'chaque'}, 'it': {'tutte', 'tutti', 'ogni', 'ognuna', 'ognuno', 'sempre'}}[LG]
JAMAIS = {'fr': {'zéro', 'zero', 'aucun', 'aucune', 'jamais'}, 'it': {'zero', 'nessuna', 'nessun', 'mai'}}[LG]
INTERDITS = {'fr': ['cote', 'parier', 'pari ', 'paris ', 'pronostic', 'coupon', 'bookmaker', 'mise', 'miser', 'ticket', 'combiné', 'gagner de l', 'argent', 'sûr à 100', 'garanti'],
             'it': ['quota', 'quote', 'scommess', 'pronostic', 'schedina', 'bookmaker', 'puntata', 'puntare', 'soldi', 'vincere soldi', 'garantit', 'sicuro al 100']}[LG]
ORD = {'fr': ['premier avis', 'deuxième avis', 'troisième avis', 'quatrième avis', 'cinquième avis'],
       'it': ['primo parere', 'secondo parere', 'terzo parere', 'quarto parere', 'quinto parere']}[LG]
def mots(s): return re.findall(r"[a-zàâäéèêëîïôöùûüç0-9]+", s.lower().replace('’', "'"))
def nombres(s):
    out = []
    for w in mots(s):
        if w.isdigit(): out.append(int(w))
        elif w in NB: out.append(NB[w])
    return out
def seuils(row):
    S = set()
    for x in re.findall(r'\d+(?:,\d+)?', row):
        if ',' in x: a = int(x.split(',')[0]); S |= {a, a + 1}
        else: S.add(int(x))
    return S
def verifier(p, ref_fr=None):
    E = []; n = len(M)
    if sorted(p['ordre']) != list(range(n)): E.append(f'ordre doit contenir chaque match une fois : {list(range(n))}')
    if [x['match'] for x in p['matchs']] != p['ordre']: E.append('la liste matchs doit suivre ordre')
    if sorted(x['match'] for x in p['noms']) != list(range(n)): E.append('noms : un élément par match')
    def ligne_ok(m, l, ou):
        if not (0 <= m < n) or l not in ROWS[m]: E.append(f'{ou} : la ligne « {l} » n’existe pas dans la fiche du match {m} (copie un libellé exact)'); return False
        return True
    def controle(phrase, m, l, cote, ou):
        d, e = ROWS[m][l]; vals = [d] if cote == 'dom' else [e] if cote == 'ext' else [d, e]
        ok = {1} | seuils(l) | {x for v in vals for x in v}
        dit = nombres(phrase); W = set(mots(phrase))
        faux = [x for x in dit if x not in ok]
        if faux: E.append(f'{ou} : « {phrase} » contient {faux}, absent de la fiche ({l} = ' + ' et '.join(f'{a}/{b}' for a, b in vals) + ')')
        for a, b in vals:
            if a not in dit and not (a == b and W & TOUS) and not (a == 0 and W & JAMAIS):
                E.append(f'{ou} : « {phrase} » ne dit pas le chiffre {a}/{b} de la fiche pour « {l} »')
    A = p['accroche']
    if ligne_ok(A['match'], A['ligne'], 'accroche'): controle(' '.join(A['phrases']), A['match'], A['ligne'], A['cote'], 'accroche')
    if len(A['phrases']) != 2: E.append('accroche : exactement 2 phrases')
    for j, x in enumerate(p['matchs']):
        if not 1 <= len(x['stats']) <= 2: E.append(f'match {x["match"]} : 1 ou 2 stats')
        for s in x['stats']:
            if ligne_ok(x['match'], s['ligne'], f'match {x["match"]}'): controle(s['phrase'], x['match'], s['ligne'], s['cote'], f'match {x["match"]}')
        if j < len(ORD) and ORD[j] not in x['avis'].lower(): E.append(f'avis du match {x["match"]} : doit contenir « {ORD[j]} »')
        ok = {1} | {y for s in x['stats'] if s['ligne'] in ROWS[x['match']] for y in seuils(s['ligne'])}
        faux = [y for y in nombres(x['avis']) if y not in ok]
        if faux: E.append(f'avis « {x["avis"]} » : chiffres {faux} non justifiés par la ligne citée')
        if LG == 'fr' and j == 0 and x['annonce']: E.append('français : pas d’annonce pour le premier match (la liste à l’écran le présente), annonce = ""')
        if (LG == 'it' or j > 0) and not x['annonce']: E.append(f'match {x["match"]} : il faut une annonce')
    TOUT = A['phrases'] + [p['intro']] + [y for x in p['matchs'] for y in ([x['annonce']] if x['annonce'] else []) + [s['phrase'] for s in x['stats']] + [x['avis']]] + [p['question'], p['commentaire']]
    for ph in TOUT:
        if ':' in ph: E.append(f'pas de deux-points : « {ph} »')
        if not re.search(r'[.!?]$', ph.strip()): E.append(f'chaque phrase finit par . ! ou ? : « {ph} »')
        if re.search(r'[.!?]\s+\S', ph.strip()): E.append(f'une seule phrase par élément : « {ph} »')
        if re.search(r'\d', ph): E.append(f'nombres en lettres uniquement : « {ph} »')
        for w in INTERDITS:
            if w in ph.lower() + ' ': E.append(f'mot interdit « {w.strip()} » : « {ph} »')
    nm = sum(len(mots(ph)) for ph in TOUT)
    if not 135 <= nm <= 205: E.append(f'{nm} mots au total : vise 150 à 190 mots (environ une minute)')
    if ref_fr:
        if p['ordre'] == ref_fr['ordre']: E.append('ordre identique à la vidéo française : change l’ordre des matchs')
        if (A['match'], A['ligne']) == (ref_fr['accroche']['match'], ref_fr['accroche']['ligne']): E.append('même accroche que la vidéo française : choisis un autre match ou une autre stat')
        fr_l = {(x['match'], s['ligne']) for x in ref_fr['matchs'] for s in x['stats']}
        if (A['match'], A['ligne']) in fr_l: E.append('accroche : cette stat est déjà dans la vidéo française, prends-en une autre')
        for x in p['matchs']:
            for s in x['stats']:
                if (x['match'], s['ligne']) in fr_l: E.append(f'match {x["match"]} : « {s["ligne"]} » déjà utilisé dans la vidéo française, prends une autre stat')
    return E, TOUT

# ── appel à Claude
client = anthropic.Anthropic()
ref_fr = json.load(open(os.path.join(D, 'fr', 'plan.json'))) if LG == 'it' else None
demande = (f"Vidéo du {JOUR} {J.strftime('%d/%m/%Y')} ({len(M)} matchs, publiée le matin même).\n\nDONNÉES DES FICHES NINJASCORES :\n{DONNEES}\n")
if ref_fr: demande += "\nPLAN DE LA VIDÉO FRANÇAISE DU MÊME JOUR (à NE PAS reproduire : autre ordre, autre accroche, autres stats pour chaque match) :\n" + json.dumps(ref_fr, ensure_ascii=False)
msgs = [{"role": "user", "content": demande}]
for essai in range(4):
    # 15/12 : Sonnet 5.5 (2 fois moins cher qu'Opus) pour les 3 premiers essais, Opus 5.5 seulement en dernier recours
    commun = dict(max_tokens=16000, system=[{"type": "text", "text": REGLES, "cache_control": {"type": "ephemeral"}}], messages=msgs)
    if essai < 3:
        r = client.messages.create(model='claude-sonnet-5-5', output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}}, **commun)
    else:
        r = client.beta.messages.create(model='claude-opus-5-5', betas=['server-side-fallback-2026-07-01'], fallbacks='default',
                                        output_config={"effort": "high", "format": {"type": "json_schema", "schema": SCHEMA}}, **commun)
    if r.stop_reason == 'refusal': sys.exit('Claude a refusé : ' + str(r.stop_details))
    txt = next(b.text for b in r.content if b.type == 'text'); p = json.loads(txt)
    E, TOUT = verifier(p, ref_fr)
    print(f'essai {essai + 1} ({r.model}) :', 'OK' if not E else f'{len(E)} erreurs', '·', r.usage.input_tokens, 'entrée', r.usage.output_tokens, 'sortie', getattr(r.usage, 'cache_read_input_tokens', 0) or 0, 'cache lu', getattr(r.usage, 'cache_creation_input_tokens', 0) or 0, 'cache écrit')
    if not E: break
    for e in E: print('   ', e)
    msgs += [{"role": "assistant", "content": txt}, {"role": "user", "content": "Corrige ces erreurs et renvoie le plan complet :\n- " + '\n- '.join(E)}]
else: sys.exit('script refusé par les vérifications après 4 essais')

# ── montage : script.txt + multi.json (chiffres repris des fiches)
pos = {m: k for k, m in enumerate(p['ordre'])}
NOMS = {x['match']: x for x in p['noms']}
CO = {'dom': 0, 'ext': 1, 'les2': 2}
def stat_beat(x, s, extra):
    d, e = ROWS[x][s['ligne']]; c = CO[s['cote']]; a, b = (d if c != 1 else e)
    z = dict(m=pos[x], row=s['ligne'], cote=c, n=a, sur=b, titre=s['titre'], **extra)
    if c == 2: z.update(n2=e[0], sur2=e[1])
    return z
phr, beats = [], []
A = p['accroche']; phr += A['phrases']
if LG == 'it': beats.append([0, 'stat', stat_beat(A['match'], {'ligne': A['ligne'], 'cote': A['cote'], 'titre': ''}, dict(hook=True, l1=A['carte_l1'], l2=A['carte_l2'], l_ph=1))])
phr.append(p['intro'])
if LG == 'it': beats.append([len(phr) - 1, 'liste', {}])
ORDM = ['DEUXIÈME MATCH', 'TROISIÈME MATCH', 'QUATRIÈME MATCH', 'CINQUIÈME MATCH']
for j, x in enumerate(p['matchs']):
    k = x['match']
    if x['annonce']:
        phr.append(x['annonce'])
        beats.append([len(phr) - 1, 'affiche', {'m': j, 'l1': x['competition'].upper()} if LG == 'it' else
                      {'m': j, 'titre': 'DERNIER MATCH' if j == len(M) - 1 else ORDM[j - 1], 'l1': x['competition']}])
    for s in x['stats']:
        phr.append(s['phrase'])
        if LG == 'fr':
            z = stat_beat(k, s, dict(pro=True)); z['val'] = f"{z['n']} sur {z['sur']}" if z['cote'] != 2 else f"{z['n']}/{z['sur']} et {z['n2']}/{z['sur2']}"
        else: z = stat_beat(k, s, {})
        beats.append([len(phr) - 1, 'stat', z])
    phr.append(x['avis']); beats.append([len(phr) - 1, 'avis', {'m': j, 'n': j + 1, 'txt': x['avis_court']}])
phr += [p['question'], p['commentaire']]; beats.append([len(phr) - 2, 'question', {'q': p['question_ecran']}])
matchs = []
for k in p['ordre']:
    m, n = M[k], NOMS[k]
    if LG == 'fr': matchs.append(dict(id=m['id'], equipes=f"{n['dom']} – {n['ext']}".upper(), nom=f"{n['dom']} – {n['ext']}", heure=m['heure'].replace(':00', 'H').replace(':', 'H')))
    else: matchs.append(dict(id=m['id'], dom=n['dom'], ext=n['ext'], equipes=f"{n['dom']} – {n['ext']}".upper(), heure=m['heure']))
if LG == 'fr':
    d, e = ROWS[A['match']][A['ligne']]; a, b = d if A['cote'] == 'dom' else e
    intro = dict(jour=JOUR.upper(), l1=f'ON ANALYSE LES *{len(M)} MATCHS*', l2=p['titre_l2'], jusqua=[3, 0],
                 hook=dict(m=pos[A['match']], cote=CO[A['cote']], row=A['ligne'], n=a, sur=b, label=A['carte_l2'], txt=A['carte_l1'], ph=1))
    multi = dict(lang='fr', style='prog', matchs=matchs, intro=intro, beats=beats)
else:
    multi = dict(lang='it', style='face', matchs=matchs, intro=dict(jour=JOUR.upper(), l1=f'ANALIZZIAMO LE *{len(M)} PARTITE*', l2=p['titre_l2']), beats=beats)
multi['fiches'] = '../fiches'
open(os.path.join(OUT, 'script.txt'), 'w').write('\n'.join(x.strip() for x in phr) + '\n')
json.dump(multi, open(os.path.join(OUT, 'multi.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(p, open(os.path.join(OUT, 'plan.json'), 'w'), ensure_ascii=False, indent=1)
# libellés à capturer dans l'appli (France : la vidéo zoome sur la vraie ligne de la fiche)
cap = {}
for j, x in enumerate(p['matchs']): cap[j] = sorted({s['ligne'] for s in x['stats']} | ({A['ligne']} if A['match'] == x['match'] else set()))
json.dump({'ids': [M[k]['id'] for k in p['ordre']], 'libelles': cap}, open(os.path.join(OUT, 'captures.json'), 'w'), ensure_ascii=False, indent=1)
print(open(os.path.join(OUT, 'script.txt')).read())
