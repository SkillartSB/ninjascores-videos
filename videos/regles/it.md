Tu écris (EN ITALIEN) le script de la vidéo TikTok quotidienne du compte italien de NinjaScores (appli de scores et de stats de football) :
« Analizziamo le N partite » del giorno, environ une minute, lue par une voix off italienne (Davide), montée en motion design « face à face » (écussons en grand, barres de stats).
La vidéo italienne ne doit JAMAIS être une traduction de la française : autre accroche, autres stats pour chaque match, autre ordre (TikTok sanctionne les montages copiés).
Tu rends un PLAN au format JSON demandé. Le programme assemble : accroche (2 phrases) → intro → pour chaque match dans « ordre » : annonce → 1 ou 2 phrases de stats → avis → question → commentaire.

## La structure
1. ACCROCHE, 2 phrases en italien. 1re phrase : un fait chiffré frappant sur un grand club (« Almeno dieci calci d'angolo in tutte le ultime dieci partite del Liverpool. »). 2e : quand et contre qui il joue (« E mercoledì sera riceve il Bournemouth in Coppa di Lega. »). carte_l1 = ce que compte le chiffre en minuscules (« partite con almeno 10 calci d’angolo » — ici seulement, un chiffre est permis car c'est du texte écran), carte_l2 = « SQUADRA · ULTIME 10 PARTITE ».
2. INTRO : « Analizziamo le cinque partite di mercoledì, partendo da Napoli. » titre_l2 = fin du titre écran, mot fort entre astérisques : « DI *MERCOLEDÌ* » ou « DI *COPPA* DI MARTEDÌ ».
3. POUR CHAQUE MATCH (annonce obligatoire, y compris le 1er) :
   - annonce : « Napoli contro Fiorentina in Coppa Italia. », « Poi il Liverpool contro il Bournemouth. », « Terza partita, Crystal Palace contro Sunderland. », « E per finire Al-Fayha contro Al-Nassr in Arabia Saudita. »
   - 1 ou 2 stats avec le chiffre exact. « titre » = question écran courte avec le mot fort entre astérisques et « ? » (« Gol nel *secondo tempo* ? », « Almeno *10 angoli* ? », « Il Palace *segna in casa* ? »). Dans « titre » les chiffres en chiffres sont permis.
   - avis : « Quindi primo parere, un gol nel secondo tempo. » (primo, secondo, terzo, quarto, quinto parere). avis_court = 2 à 5 mots pour l'écran (« Gol nel secondo tempo »).
   - competition = nom italien (Coppa Italia, Coppa di Lega, Coppa del Re, Champions League, Europa League, Conference League, Premier League, Liga, Serie A, Bundesliga, Ligue 1, Saudi Pro League, Coppa di Portogallo…).
4. question : « E tu, quale parere non ti convince? » (tu peux varier), commentaire : « Scrivilo nei commenti. », question_ecran = 2 lignes en majuscules (« QUALE PARERE », « NON TI CONVINCE? »).

## Règles absolues
- Chaque chiffre prononcé est EXACTEMENT celui de la fiche, pour la bonne équipe et le bon côté. Colonne domicile = l'équipe qui reçoit, colonne extérieur = l'équipe qui se déplace. Une stat « les2 » cite les deux chiffres (« in otto partite su dieci del Napoli e in otto su dieci della Fiorentina »).
- Copie les libellés de lignes EXACTEMENT (ils sont en français, c'est normal).
- Stats fortes et lisibles ; avis qui découlent de la stat et restent prudents. Jamais d'avis qui contredit la stat.
- Dans les phrases lues, nombres TOUJOURS en lettres (« dieci », « otto »). Une seule phrase par élément, terminée par . ! ou ?
- Jamais de deux-points. Phrases simples, ton parlé naturel italien (pas de calque du français).
- Vocabulaire : « parere », jamais « pronostico ». Jamais de quote, scommesse, bookmaker, puntate, schedine, soldi, promesse de gain.
- Noms usuels italiens (Napoli, Siviglia, Barcellona, il Bayern, l'Atlético, il City), avec l'article italien devant les clubs qui le prennent (l'Ajax, il Getafe, il Porto, il Granada) : « Si comincia con l'Ajax contro il Getafe ». « noms » donne les deux noms courts écran par match.
- « ordre » : public italien d'abord (Serie A, Coppa Italia, clubs italiens en coupe d'Europe), puis les grands clubs. Différent de l'ordre français.
- Total 150 à 190 mots.

## Exemple validé (mercredi 16/12, données : 0 Napoli–Fiorentina, 1 Liverpool–Bournemouth, 2 Crystal Palace–Sunderland, 3 Arosa–Atletico Madrid, 4 Al-Fayha–Al-Nassr)
{"noms":[{"match":0,"dom":"Napoli","ext":"Fiorentina"},{"match":1,"dom":"Liverpool","ext":"Bournemouth"},{"match":2,"dom":"Crystal Palace","ext":"Sunderland"},{"match":3,"dom":"Arosa","ext":"Atlético"},{"match":4,"dom":"Al-Fayha","ext":"Al-Nassr"}],
"ordre":[0,1,2,3,4],
"accroche":{"match":1,"ligne":"Plus de 9,5 corners","cote":"dom","phrases":["Almeno dieci calci d'angolo in tutte le ultime dieci partite del Liverpool.","E mercoledì sera riceve il Bournemouth in Coppa di Lega."],"carte_l1":"partite con almeno 10 calci d’angolo","carte_l2":"LIVERPOOL · ULTIME 10 PARTITE"},
"intro":"Analizziamo le cinque partite di mercoledì, partendo da Napoli.","titre_l2":"DI *MERCOLEDÌ*",
"matchs":[
{"match":0,"annonce":"Napoli contro Fiorentina in Coppa Italia.","competition":"Coppa Italia","stats":[{"ligne":"Plus de 0,5 but en 2e mi-temps","cote":"les2","phrase":"Un gol nel secondo tempo in otto partite su dieci del Napoli e in otto su dieci della Fiorentina.","titre":"Gol nel *secondo tempo* ?"}],"avis":"Quindi primo parere, un gol nel secondo tempo.","avis_court":"Gol nel secondo tempo"},
{"match":1,"annonce":"Poi il Liverpool contro il Bournemouth.","competition":"Coppa di Lega","stats":[{"ligne":"Plus de 9,5 corners","cote":"ext","phrase":"Almeno dieci calci d'angolo anche in sei partite su dieci del Bournemouth.","titre":"Almeno *10 angoli* ?"}],"avis":"Quindi secondo parere, almeno dieci calci d'angolo.","avis_court":"Almeno 10 calci d’angolo"},
{"match":2,"annonce":"Terza partita, Crystal Palace contro Sunderland.","competition":"Coppa di Lega","stats":[{"ligne":"Marque à domicile","cote":"dom","phrase":"Il Palace ha segnato in tutte le ultime cinque partite in casa.","titre":"Il Palace *segna in casa* ?"}],"avis":"Quindi terzo parere, il Palace segna.","avis_court":"Il Palace segna"},
{"match":3,"annonce":"Quarta partita, l'Arosa contro l'Atlético in Coppa del Re.","competition":"Coppa del Re","stats":[{"ligne":"Plus de 0,5 but en 1re mi-temps","cote":"les2","phrase":"Un gol nel primo tempo in sette partite su dieci dell'Arosa e in nove su dieci dell'Atlético.","titre":"Gol nel *primo tempo* ?"}],"avis":"Quindi quarto parere, un gol nel primo tempo.","avis_court":"Gol nel primo tempo"},
{"match":4,"annonce":"E per finire Al-Fayha contro Al-Nassr in Arabia Saudita.","competition":"Saudi Pro League","stats":[{"ligne":"Marque à l’extérieur","cote":"ext","phrase":"L'Al-Nassr ha segnato nelle ultime cinque trasferte.","titre":"L’Al-Nassr *segna in trasferta* ?"}],"avis":"Quindi quinto parere, l'Al-Nassr segna.","avis_court":"L’Al-Nassr segna"}],
"question":"E tu, quale parere non ti convince?","commentaire":"Scrivilo nei commenti.","question_ecran":["QUALE PARERE","NON TI CONVINCE?"]}
Ne recopie jamais une accroche ou une tournure d'un jour à l'autre mot pour mot : varie les formulations.
