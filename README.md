# ninjascores-videos
Fabrication automatique des vidéos quotidiennes « On analyse les 5 matchs » de NinjaScores (France et Italie).

Chaque matin (`.github/workflows/videos.yml`) :
1. `choisir.py` : matchs du jour (hommes seniors, grandes compétitions) ;
2. `preparer.py` : fiches de l'appli NinjaScores (tendances, forme) ;
3. `ecrire.py` : scripts FR puis IT par Claude, chaque chiffre contrôlé contre la fiche, l'italien différent du français ;
4. `fabriquer.sh` : captures (France), voix ElevenLabs, montage motion design (`zprog` France, `zface` Italie), envoi Telegram.

Les vidéos ne sont pas conservées : les fichiers de travail expirent au bout de 2 jours.
