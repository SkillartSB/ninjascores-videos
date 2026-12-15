#!/bin/sh
# fabriquer.sh <AAAA-MM-JJ> <fr|it> — une vidéo : captures (France) → voix → montage → Telegram.
# Avant : choisir.py, preparer.py puis ecrire.py (fr puis it) ont rempli travail/<date>/.
set -e
cd "$(dirname "$0")"; J=$1; LG=$2; D=travail/$J; P=$D/$LG
if [ "$LG" = fr ]; then
  python3 - "$P" <<'PY'
import json, os, subprocess, sys
P = sys.argv[1]; c = json.load(open(os.path.join(P, 'captures.json'))); os.makedirs(os.path.join(P, 'app'), exist_ok=True)
base = ['Gagne la rencontre', 'Marque à domicile', 'Marque à l’extérieur', 'Plus de 1,5 buts']
for k, i in enumerate(c['ids']):
    libs = list(dict.fromkeys(c['libelles'][str(k)] + base))
    subprocess.run(['node', 'capture_fiche.mjs', str(i), 'pronostics', os.path.join(P, 'app', f'p{k}.png'), '|'.join(libs)],
                   env={**os.environ, 'LANGUE': 'fr', 'PRO': '1', 'SANS_PCT': '1'}, check=True, timeout=300)
PY
fi
python3 voix.py $P
python3 zmulti.py $P
ST=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]+'/multi.json'))['style'])" $P); N=z$ST-$LG
(cd motion-saas && FPS=${FPS:-60} node rendu.mjs $N.html | tail -1)
# 15/12 (Jules) : on annonce QUAND POSTER (la veille des matchs, 20 h Paris = 2 h Vietnam), pas le jour des matchs.
POSTE=$(python3 -c "
import sys;from datetime import date,timedelta;d=date.fromisoformat(sys.argv[1])-timedelta(days=1)
print(['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche'][d.weekday()], d.strftime('%d/%m'))" $J)
PAYS=$( [ "$LG" = fr ] && echo France || echo Italie )
SORTIE=$D/NINJASCORES$(echo $LG | tr a-z A-Z)-$J.mp4
ffmpeg -y -v error -i motion-saas/out/$N.mp4 -i $P/voix.mp3 -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11,apad=pad_dur=2" -shortest -c:a aac -b:a 192k -ar 48000 -movflags +faststart $SORTIE
ls -l $SORTIE
# garde-fou 16/12 : une vidéo qui n'est pas en 1080×1920 ne part pas
ffmpeg -i $SORTIE 2>&1 | grep -q 'Video:.* 1080x1920' || { echo "FORMAT FAUX"; ffmpeg -i $SORTIE 2>&1 | grep Video; exit 1; }
if [ "${ENVOI:-oui}" = non ]; then echo "test : pas d'envoi Telegram"; else python3 telegram.py video $SORTIE "À poster $POSTE à 20 h Paris (2 h Vietnam) - $PAYS"; fi
