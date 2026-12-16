# preparer.py — fiches texte (onglet Pronostics, vue complète) des candidats, jusqu'à 5 matchs exploitables.
#   python3 preparer.py <dossier> [<dossier des fiches>]   (lit candidats.json, écrit <fiches>/<id>-pronostics.txt et matchs.json)
# 17/12 : candidats.json peut être {titre, candidats} (choisir_enigme.py) ; les fiches peuvent être partagées entre pays.
# Un match est gardé si sa fiche a au moins 12 lignes de tendances et la forme des deux équipes.
import json, os, re, subprocess, sys
D = sys.argv[1]; FI = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, 'fiches'); os.makedirs(FI, exist_ok=True)
ICI = os.path.dirname(os.path.abspath(__file__))
def rows(L):
    return [[L[k], L[k - 1], L[k + 2]] for k in range(2, len(L) - 2)
            if re.match(r'^\d+/\d+$', L[k - 1]) and re.match(r'^\d+%$', L[k - 2]) and re.match(r'^\d+%$', L[k + 1]) and re.match(r'^\d+/\d+$', L[k + 2])]
def forme(L):
    return [L[k] for k in range(1, len(L) - 11) if re.match(r'^\d+V \d+N \d+D', L[k]) and all(c in ('V', 'N', 'D') for c in L[k + 1:k + 11])]
gardes = []
CA = json.load(open(os.path.join(D, 'candidats.json')))
for c in (CA['candidats'] if isinstance(CA, dict) else CA):
    f = os.path.join(FI, f"{c['id']}-pronostics.txt")
    for essai in range(2):
        if os.path.exists(f) and os.path.getsize(f) > 2000: break
        subprocess.run(['node', os.path.join(ICI, 'fiches.mjs'), FI, str(c['id'])], env={**os.environ, 'PRO_FORCE': '1', 'ONGLETS': 'pronostics'}, timeout=240)
    L = [x.strip() for x in open(f)] if os.path.exists(f) else []; L = [x for x in L if x]
    R, F = rows(L), forme(L)
    print(c['dom'], '–', c['ext'], len(R), 'lignes', len(F), 'formes')
    if len(R) >= 12 and len(F) >= 2: gardes.append(c)
    if len(gardes) == 5: break
json.dump(gardes, open(os.path.join(D, 'matchs.json'), 'w'), ensure_ascii=False, indent=1)
print(len(gardes), 'matchs retenus')
if len(gardes) < 3: sys.exit('moins de 3 fiches exploitables')
