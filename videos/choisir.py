# choisir.py — candidats du jour pour « On analyse les 5 matchs ».
#   python3 choisir.py <AAAA-MM-JJ> <dossier>   → <dossier>/candidats.json (10 au plus, du plus intéressant au moins intéressant)
# Hommes seniors uniquement, coup d'envoi entre 13h et 23h30 (heure de Paris), au plus 2 matchs d'une même compétition
# tant qu'on peut faire autrement. Les fiches décident ensuite (une fiche sans tendances est écartée par preparer.py).
import json, os, re, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
J, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
PARIS = ZoneInfo('Europe/Paris')
# rang des compétitions (plus petit = plus intéressant)
RANG = {2: 1, 3: 3, 848: 5, 61: 2, 39: 2, 140: 2, 135: 2, 78: 3,                      # LdC, LdE, LdConf, L1, PL, Liga, Serie A, Bundesliga
        1: 1, 4: 1, 5: 3, 9: 2, 6: 3, 32: 3, 34: 3, 10: 6,                              # sélections A
        66: 3, 143: 3, 137: 3, 45: 3, 48: 4, 81: 4, 528: 4, 556: 4, 547: 4,          # coupes nationales et supercoupes
        307: 4, 94: 4, 88: 4, 96: 5, 90: 5, 203: 5, 144: 5, 179: 6, 40: 6, 62: 6, 141: 7, 136: 7}
BANNIS = re.compile(r'women|femin|fémin|\bw\b|u1[5-9]|u2[0-3]|primavera|youth|junior|reserve|réserve|\bii\b|\bb\b|academy|futsal|beach', re.I)
GRANDS = set(x.lower() for x in '''Real Madrid|Barcelona|Atletico Madrid|Sevilla|Villarreal|Real Betis|Athletic Club|Real Sociedad|Valencia|Manchester City|Manchester United|Liverpool|Arsenal|Chelsea|Tottenham|Newcastle|Aston Villa|Crystal Palace|West Ham|Everton|Brighton|Paris Saint Germain|Marseille|Lyon|Monaco|Lille|Nice|Lens|Rennes|Strasbourg|Nantes|Bayern Munich|Borussia Dortmund|Bayer Leverkusen|RB Leipzig|Eintracht Frankfurt|Stuttgart|Inter|AC Milan|Juventus|Napoli|AS Roma|Lazio|Atalanta|Fiorentina|Bologna|Torino|Benfica|FC Porto|Sporting CP|Braga|Ajax|PSV Eindhoven|Feyenoord|Galatasaray|Fenerbahce|Besiktas|Celtic|Rangers|Al-Nassr|Al-Hilal|Al-Ittihad|Al-Ahli|Club Brugge|Anderlecht|Olympiakos Piraeus|PAOK|Shakhtar Donetsk|Dinamo Zagreb|Red Star Belgrade|Copenhagen|Salzburg'''.split('|'))
def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (NinjaScores videos)'})
    return json.load(urllib.request.urlopen(req, timeout=60))
fx = get(f'https://ninjascores.com/api/foot/?path=fixtures&date={J}&timezone=Europe/Paris').get('response', [])
C = []
for f in fx:
    lg, h, a = f['league'], f['teams']['home'], f['teams']['away']
    if lg['id'] not in RANG or f['fixture']['status']['short'] != 'NS': continue
    if BANNIS.search(lg['name']) or BANNIS.search(h['name']) or BANNIS.search(a['name']): continue
    t = datetime.fromisoformat(f['fixture']['date']).astimezone(PARIS)
    if t.strftime('%Y-%m-%d') != J or not (13 <= t.hour + t.minute / 60 <= 23.5): continue
    g = (h['name'].lower() in GRANDS) + (a['name'].lower() in GRANDS)
    C.append(dict(id=f['fixture']['id'], dom=h['name'], ext=a['name'], comp=lg['name'], pays_comp=lg['country'], lid=lg['id'],
                  heure=t.strftime('%H:%M'), score=RANG[lg['id']] * 10 - g * 12 - (t.hour >= 20) * 2))
C.sort(key=lambda c: c['score'])
pris, par_comp = [], {}
for passe in (2, 99):                                  # d'abord 2 matchs max par compétition, puis on complète
    for c in C:
        if len(pris) >= 10: break
        if c in pris or par_comp.get(c['lid'], 0) >= passe: continue
        pris.append(c); par_comp[c['lid']] = par_comp.get(c['lid'], 0) + 1
json.dump(pris, open(os.path.join(OUT, 'candidats.json'), 'w'), ensure_ascii=False, indent=1)
print(len(fx), 'matchs le', J, '→', len(C), 'possibles,', len(pris), 'candidats :')
for c in pris: print(' ', c['heure'], c['comp'], '·', c['dom'], '–', c['ext'], c['id'])
if len(pris) < 3: sys.exit('moins de 3 matchs exploitables ce jour-là')
