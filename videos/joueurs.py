# joueurs.py (17/12/2026) — habillage d'une vidéo « équipe mystère » : écussons, couleurs des clubs, meilleur buteur de
# chaque club (photo + photo détourée pour le bandeau), têtes de l'écran d'ouverture. Complète <dossier pays>/enigme.json.
#   python3 joueurs.py <dossier pays>
# Écussons et photos : API du site (ids exacts, jamais de recherche par nom : un écusson faux est pire qu'aucun).
# Détourage : rembg (isnet-general-use), même rendu que le détourage Apple Vision des vidéos faites à la main.
# Si un joueur manque, la vidéo part sans son bandeau (le gabarit s'en passe) : jamais d'échec pour une photo.
import colorsys, hashlib, io, json, os, sys, urllib.request
from PIL import Image
D = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(ICI, 'assets')
for d in ('clubs-hd', 'joueurs', 'joueurs/detoure'): os.makedirs(os.path.join(A, d), exist_ok=True)
P = json.load(open(os.path.join(D, 'enigme.json')))
def lire(url, js=False):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (NinjaScores videos)'}), timeout=60).read()
    return json.loads(r) if js else r
def couleur(im):
    """couleur la plus vive de l'écusson (17/12 : pondérée par la saturation, pixels pâles et bords écartés)"""
    im = im.convert('RGBA').resize((96, 96)); seaux = {}
    for r, g, b, a in im.getdata():
        if a < 230: continue
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s < .45 or l < .15 or l > .78: continue
        seaux.setdefault(round(h * 18) % 18, []).append((s, (r, g, b)))
    if not seaux or max(len(v) for v in seaux.values()) < 40: return '#2B2540'
    px = max(seaux.values(), key=lambda v: sum(x[0] for x in v))
    px = [c for _, c in sorted(px, reverse=True)[:max(10, len(px) // 3)]]
    r, g, b = (sum(c[i] for c in px) // len(px) for i in range(3))
    return f'#{r:02X}{g:02X}{b:02X}'
session = None
def detoure(pid):
    global session
    f = os.path.join(A, 'joueurs/detoure', f'{pid}.png')
    if os.path.exists(f): return True
    try:
        from rembg import remove, new_session
        session = session or new_session('isnet-general-use')
        remove(Image.open(os.path.join(A, 'joueurs', f'{pid}.png')).convert('RGB'), session=session).save(f); return True
    except Exception as e: print('détourage impossible', pid, e); return False
def buteurs(tid, saison):
    """joueurs du club triés par buts (toutes compétitions de la saison)"""
    tot = {}
    for page in (1, 2, 3):
        try: d = lire(f'https://ninjascores.com/api/foot/?path=players&team={tid}&season={saison}&page={page}', js=True)
        except Exception as e: print('players', tid, e); break
        for x in d.get('response', []):
            b = sum((s.get('goals') or {}).get('total') or 0 for s in x.get('statistics', []) if (s.get('team') or {}).get('id') == tid)
            tot[x['player']['id']] = max(tot.get(x['player']['id'], 0), b)
        if page >= (d.get('paging') or {}).get('total', 1): break
    return [pid for pid, b in sorted(tot.items(), key=lambda z: -z[1]) if b > 0]
def photo(pid):
    f = os.path.join(A, 'joueurs', f'{pid}.png')
    if not os.path.exists(f):
        try: data = lire(f'https://media.api-sports.io/football/players/{pid}.png')
        except Exception: return False
        if hashlib.md5(data).hexdigest().startswith('430d67fd'): return False     # photo « fantôme » de l'API
        open(f, 'wb').write(data)
    return detoure(pid)
TOP = {}
for m in P['matchs']:
    for cote in ('dom', 'ext'):
        tid = m['id_' + cote]; slug = m[cote]; f = os.path.join(A, 'clubs-hd', f'{slug}.png')
        if not os.path.exists(f):
            try: open(f, 'wb').write(lire(f'https://media.api-sports.io/football/teams/{tid}.png'))
            except Exception as e: print('écusson', tid, e)
        try: P['couleurs'][slug] = couleur(Image.open(f))
        except Exception: P['couleurs'][slug] = '#2B2540'
        TOP[slug] = next((pid for pid in buteurs(tid, m.get('saison', 2026))[:4] if photo(pid)), None)
    if TOP[m['dom']] and TOP[m['ext']]: m['joueurs'] = [TOP[m['dom']], TOP[m['ext']]]
# têtes de l'ouverture : 5 buteurs, jamais un joueur de l'équipe mystère, un par match d'abord
mq = P['matchs'][P['mystere']['idx']]; interdit = mq['dom' if P['mystere']['cote'] == 0 else 'ext']
ordre = [m[c] for c in ('dom', 'ext') for m in P['matchs']]
tetes = [[TOP[s], s] for s in ordre if s != interdit and TOP.get(s)]
vus, J = set(), []
for pid, s in tetes:
    if pid not in vus: vus.add(pid); J.append([pid, s])
P['intro']['joueurs'] = J[:5]
json.dump(P, open(os.path.join(D, 'enigme.json'), 'w'), ensure_ascii=False, indent=1)
print('couleurs', P['couleurs']); print('bandeaux', sum('joueurs' in m for m in P['matchs']), '/', len(P['matchs']), '· têtes', len(P['intro']['joueurs']))
