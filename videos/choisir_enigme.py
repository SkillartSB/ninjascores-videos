# choisir_enigme.py (17/12/2026) — matchs des vidéos « équipe mystère », un jeu de matchs PAR PAYS.
#   python3 choisir_enigme.py <AAAA-MM-JJ> <dossier du jour> fr,it[,de,…]   → <dossier>/<pays>/candidats.json
# Format validé par Jules le 17/12 (vidéo Bundesliga du 12/12) : « ON ANALYSE 5 MATCHS DE BUNDESLIGA », une seule
# compétition par vidéo quand c'est possible. Chaque pays prend la compétition de sa liste de préférence qui a au moins
# 3 matchs ce jour-là ; deux pays ne prennent pas la même compétition tant qu'il en reste une autre (TikTok repère les
# vidéos copiées d'un compte à l'autre). Sinon : les plus gros matchs du jour, toutes compétitions (« 5 MATCHS DE CE SAMEDI »).
# Hommes seniors uniquement, coup d'envoi entre 12 h et 23 h 30 heure de Paris.
import json, os, re, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from langues import L
J, OUT, PAYS = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
PARIS = ZoneInfo('Europe/Paris')
# compétition → (habillage du gabarit, nom affiché par langue)
COMP = {61: ('l1', {'fr': 'LIGUE 1', 'it': 'LIGUE 1'}), 62: ('l2', {'fr': 'LIGUE 2', 'it': 'LIGUE 2'}),
        39: ('pl', {'fr': 'PREMIER LEAGUE', 'it': 'PREMIER LEAGUE'}), 140: ('liga', {'fr': 'LIGA', 'it': 'LIGA'}),
        78: ('bl', {'fr': 'BUNDESLIGA', 'it': 'BUNDESLIGA'}), 135: ('seriea', {'fr': 'SERIE A', 'it': 'SERIE A'}),
        2: ('ldc', {'fr': 'LIGUE DES CHAMPIONS', 'it': 'CHAMPIONS LEAGUE'}), 3: ('el', {'fr': 'LIGUE EUROPA', 'it': 'EUROPA LEAGUE'}),
        848: ('ecl', {'fr': 'CONFERENCE LEAGUE', 'it': 'CONFERENCE LEAGUE'}),
        66: (None, {'fr': 'COUPE DE FRANCE', 'it': 'COPPA DI FRANCIA'}), 137: (None, {'fr': 'COUPE D’ITALIE', 'it': 'COPPA ITALIA'}),
        143: (None, {'fr': 'COUPE DU ROI', 'it': 'COPPA DEL RE'}), 45: (None, {'fr': 'FA CUP', 'it': 'FA CUP'}),
        136: (None, {'fr': 'SERIE B', 'it': 'SERIE B'}), 79: (None, {'fr': '2. BUNDESLIGA', 'it': '2. BUNDESLIGA'}),
        94: (None, {'fr': 'LIGA PORTUGAL', 'it': 'LIGA PORTOGHESE'}), 203: (None, {'fr': 'SÜPER LIG', 'it': 'SÜPER LIG'}),
        88: (None, {'fr': 'EREDIVISIE', 'it': 'EREDIVISIE'}), 144: (None, {'fr': 'PRO LEAGUE', 'it': 'PRO LEAGUE'}),
        # 21/12 (Jules, trêve de Noël) : Supercoupe d'Italie et Liga Portugal 2 acceptées (jour du 22/12 = Inter–Lazio + 3 matchs portugais)
        547: (None, {'fr': 'SUPERCOUPE D’ITALIE', 'it': 'SUPERCOPPA ITALIANA'}), 95: (None, {'fr': 'LIGA PORTUGAL 2', 'it': 'LIGA PORTUGAL 2'})}
# préférences par pays (le public d'abord). Allemagne, Portugal, Pologne, Tchéquie, Turquie : à compléter à l'ouverture des comptes.
# 19/12 : noms portugais (pt-PT)
for _id, _n in {61: 'LIGUE 1', 62: 'LIGUE 2', 39: 'PREMIER LEAGUE', 140: 'LIGA ESPANHOLA', 78: 'BUNDESLIGA', 135: 'SERIE A', 2: 'LIGA DOS CAMPEÕES', 3: 'LIGA EUROPA',
                848: 'LIGA CONFERÊNCIA', 66: 'TAÇA DE FRANÇA', 137: 'TAÇA DE ITÁLIA', 143: 'TAÇA DO REI', 45: 'TAÇA DE INGLATERRA', 136: 'SERIE B', 79: '2. BUNDESLIGA',
                94: 'LIGA PORTUGAL', 203: 'SÜPER LIG', 88: 'EREDIVISIE', 144: 'LIGA BELGA', 547: 'SUPERTAÇA DE ITÁLIA', 95: 'LIGA PORTUGAL 2'}.items(): COMP[_id][1]['pt'] = _n
# 22/12 : noms polonais (génitif : « ANALIZUJEMY 4 MECZE LIGI MISTRZÓW ») + Ekstraklasa (106)
COMP[106] = (None, {'fr': 'EKSTRAKLASA', 'it': 'EKSTRAKLASA', 'pt': 'EKSTRAKLASA'})
for _id, _n in {61: 'LIGUE 1', 62: 'LIGUE 2', 39: 'PREMIER LEAGUE', 140: 'LA LIGA', 78: 'BUNDESLIGI', 135: 'SERIE A', 2: 'LIGI MISTRZÓW', 3: 'LIGI EUROPY',
                848: 'LIGI KONFERENCJI', 66: 'PUCHARU FRANCJI', 137: 'PUCHARU WŁOCH', 143: 'PUCHARU KRÓLA', 45: 'PUCHARU ANGLII', 136: 'SERIE B', 79: '2. BUNDESLIGI',
                94: 'LIGI PORTUGALSKIEJ', 203: 'SÜPER LIG', 88: 'EREDIVISIE', 144: 'LIGI BELGIJSKIEJ', 547: 'SUPERPUCHARU WŁOCH', 95: 'LIGA PORTUGAL 2', 106: 'EKSTRAKLASY'}.items(): COMP[_id][1]['pl'] = _n
# 22/12 (trêve de Noël, 23-24/12 sans grand championnat) : Grèce et Coupe de Turquie acceptées. Hors listes de préférence :
# elles ne servent que les jours « gros matchs du jour ». Nom affiché à l'écran traduit (l'API dit juste « Cup »).
NOMS_AFF = {197: {'fr': 'Championnat de Grèce', 'it': 'Campionato greco', 'pt': 'Liga grega', 'pl': 'Liga grecka'},
            199: {'fr': 'Coupe de Grèce', 'it': 'Coppa di Grecia', 'pt': 'Taça da Grécia', 'pl': 'Puchar Grecji'},
            206: {'fr': 'Coupe de Turquie', 'it': 'Coppa di Turchia', 'pt': 'Taça da Turquia', 'pl': 'Puchar Turcji'}}
for _id, _n in NOMS_AFF.items(): COMP[_id] = (None, {k: v.upper() for k, v in _n.items()})
PREF = {'fr': [61, 2, 39, 140, 3, 66, 78, 135, 848, 62, 45, 143],
        'it': [135, 2, 3, 39, 140, 137, 78, 61, 848, 136, 143, 45],
        'yt': [140, 78, 39, 135, 2, 3, 848, 61, 62, 143, 45],   # 19/12 : YouTube Shorts FR, une autre compétition que la vidéo TikTok FR
        'de': [78, 2, 3, 39, 140, 79, 848, 135, 61],
        'pt': [94, 95, 2, 3, 39, 140, 848, 135, 78, 61],   # 22/12 : Liga Portugal 2 juste après la Liga (trêve de Noël)
        'pl': [106, 2, 39, 3, 140, 78, 848, 135, 61],
        'cs': [2, 39, 3, 848, 78, 140, 135, 61],
        'tr': [203, 2, 3, 848, 39, 140, 135, 78, 61]}
BANNIS = re.compile(r'women|femin|fémin|\bw\b|u1[5-9]|u2[0-3]|primavera|youth|junior|reserve|réserve|\bii\b|\bb\b|academy|futsal|beach', re.I)
GRANDS = set(x.lower() for x in '''Real Madrid|Barcelona|Atletico Madrid|Sevilla|Villarreal|Real Betis|Athletic Club|Real Sociedad|Valencia|Manchester City|Manchester United|Liverpool|Arsenal|Chelsea|Tottenham|Newcastle|Aston Villa|Crystal Palace|West Ham|Everton|Brighton|Paris Saint Germain|Marseille|Lyon|Monaco|Lille|Nice|Lens|Rennes|Strasbourg|Nantes|Bayern Munich|Borussia Dortmund|Bayer Leverkusen|RB Leipzig|Eintracht Frankfurt|Stuttgart|Inter|AC Milan|Juventus|Napoli|AS Roma|Lazio|Atalanta|Fiorentina|Bologna|Torino|Benfica|FC Porto|Sporting CP|SC Braga|Braga|Ajax|PSV Eindhoven|Feyenoord|Galatasaray|Fenerbahce|Besiktas|Celtic|Rangers|Club Brugge|Anderlecht|Olympiakos Piraeus|PAOK|Shakhtar Donetsk|Dinamo Zagreb|Red Star Belgrade|Copenhagen|Salzburg'''.split('|'))
def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (NinjaScores videos)'})
    return json.load(urllib.request.urlopen(req, timeout=60))
fx = get(f'https://ninjascores.com/api/foot/?path=fixtures&date={J}&timezone=Europe/Paris').get('response', [])
C = []
for f in fx:
    lg, h, a = f['league'], f['teams']['home'], f['teams']['away']
    if lg['id'] not in COMP or f['fixture']['status']['short'] != 'NS': continue
    if BANNIS.search(lg['name']) or BANNIS.search(h['name']) or BANNIS.search(a['name']): continue
    t = datetime.fromisoformat(f['fixture']['date']).astimezone(PARIS)
    if t.strftime('%Y-%m-%d') != J or not (12 <= t.hour + t.minute / 60 <= 23.5): continue
    g = (h['name'].lower() in GRANDS) + (a['name'].lower() in GRANDS)
    C.append(dict(id=f['fixture']['id'], dom=h['name'], ext=a['name'], id_dom=h['id'], id_ext=a['id'], comp=lg['name'], pays_comp=lg['country'],
                  lid=lg['id'], saison=lg['season'], heure=t.strftime('%H:%M'), score=-g * 10 - (t.hour >= 20) * 2))
par_lig = {}
for c in C: par_lig.setdefault(c['lid'], []).append(c)
pris_lig = set()
for p in PAYS:
    # 19/12 (Jules, « optimise mieux ») : une compétition n'est prise d'office que si elle a au moins un GROS match
    # (Liga Portugal du 20/12 = Santa Clara, Nacional, Estrela : personne ne regarde) ; sinon la préférence suivante.
    attr = lambda l: any(c['score'] <= -10 for c in par_lig.get(l, []))
    lig = next((l for l in PREF.get(p, PREF['fr']) if len(par_lig.get(l, [])) >= 3 and l not in pris_lig and attr(l)), None) \
          or next((l for l in PREF.get(p, PREF['fr']) if len(par_lig.get(l, [])) >= 3 and l not in pris_lig), None) \
          or next((l for l in PREF.get(p, PREF['fr']) if len(par_lig.get(l, [])) >= 3), None)
    if lig:
        pris_lig.add(lig)
        cand = sorted(par_lig[lig], key=lambda c: c['score'])[:8]       # preparer.py en garde 5 dont la fiche est exploitable
        fond, noms = COMP[lig]; titre = dict(type='ligue', fond=fond, nom=noms.get(p, noms['fr']))
    else:                                                               # aucun championnat assez fourni : les plus gros matchs du jour
        R = {l: k for k, l in enumerate(PREF.get(p, PREF['fr']))}
        cand = sorted(C, key=lambda c: (R.get(c['lid'], 20) * 10 + c['score']))[:10]
        titre = dict(type='jour', fond=None, nom=None)
    lgA = 'fr' if p == 'yt' else p
    cand = [dict(c, comp=NOMS_AFF[c['lid']].get(lgA, NOMS_AFF[c['lid']]['fr'])) if c['lid'] in NOMS_AFF else c for c in cand]
    tz = L.get(p, {}).get('tz')            # 19/12 : heure locale du pays (Portugal = 1 h de moins que Paris)
    if tz: cand = [dict(c, heure=datetime.strptime(J + ' ' + c['heure'], '%Y-%m-%d %H:%M').replace(tzinfo=PARIS).astimezone(ZoneInfo(tz)).strftime('%H:%M')) for c in cand]
    os.makedirs(os.path.join(OUT, p), exist_ok=True)
    json.dump(dict(titre=titre, candidats=cand), open(os.path.join(OUT, p, 'candidats.json'), 'w'), ensure_ascii=False, indent=1)
    print(p, '→', titre['nom'] or 'gros matchs du jour', ':', len(cand), 'candidats')
    for c in cand: print('  ', c['heure'], c['comp'], '·', c['dom'], '–', c['ext'], c['id'])
    # 22/12 : jour sans assez de matchs (trêve de Noël) = code 3, le workflow prévient Jules sans parler d'échec
    if len(cand) < 3: print(f'{p} : moins de 3 matchs exploitables ce jour-là'); sys.exit(3)
