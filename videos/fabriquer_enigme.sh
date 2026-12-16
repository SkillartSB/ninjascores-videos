#!/bin/sh
# fabriquer_enigme.sh <AAAA-MM-JJ> <pays> — une vidéo « équipe mystère » (format validé par Jules le 17/12) :
# voix → écussons / buteurs / détourage → calage des phrases (Whisper) → rendu → son → Telegram.
# Avant : choisir_enigme.py, preparer.py puis ecrire_enigme.py ont rempli travail/<date>/<pays>/.
set -e
cd "$(dirname "$0")"; J=$1; LG=$2; D=travail/$J; P=$D/$LG
python3 voix.py $P
python3 joueurs.py $P
NOM=$LG python3 enigme.py $P | head -1
(cd motion-saas && FPS=${FPS:-60} node rendu.mjs enigme-$LG.html | tail -1)
# on annonce QUAND POSTER (la veille des matchs, 20 h Paris = 2 h Vietnam), pas le jour des matchs (15/12)
POSTE=$(python3 -c "
import sys;from datetime import date,timedelta;d=date.fromisoformat(sys.argv[1])-timedelta(days=1)
print(['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche'][d.weekday()], d.strftime('%d/%m'))" $J)
PAYS=$(python3 -c "import sys;from langues import L;print(L[sys.argv[1]]['pays'])" $LG)
SORTIE=$D/NINJASCORES$(echo $LG | tr a-z A-Z)-$J.mp4
ffmpeg -y -v error -i motion-saas/out/enigme-$LG.mp4 -i $P/voix.mp3 -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11,apad=pad_dur=2" -shortest -c:a aac -b:a 192k -ar 48000 -movflags +faststart $SORTIE
ls -l $SORTIE
# garde-fou 16/12 : une vidéo qui n'est pas en 1080×1920 ne part pas
ffmpeg -i $SORTIE 2>&1 | grep -q 'Video:.* 1080x1920' || { echo "FORMAT FAUX"; ffmpeg -i $SORTIE 2>&1 | grep Video; exit 1; }
if [ "${ENVOI:-oui}" = non ]; then echo "test : pas d'envoi Telegram"; else python3 telegram.py video $SORTIE "À poster $POSTE à 20 h Paris (2 h Vietnam) - $PAYS"; fi
