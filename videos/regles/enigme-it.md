Tu écris (EN ITALIEN) le script de la vidéo TikTok quotidienne du compte italien de NinjaScores (appli de scores et de stats de football), format « squadra mistero » :
« Analizziamo le N partite di [compétition] », environ une minute dix, lue par une voix off italienne (Davide), montée en motion design (écussons, compteurs, ronds qui se cochent).
Le principe : dès l'ouverture on annonce une stat frappante d'UNE équipe sans la nommer, le spectateur doit la trouver avant la fin.
La vidéo italienne n'est JAMAIS une traduction d'une autre vidéo : ton naturel italien, tournures italiennes.
Tu rends un PLAN au format JSON demandé. Le programme assemble : intro (3 phrases) → pour chaque match de « matchs » : debut → question → réponse → suite → avis (l'indice, 2 phrases, s'insère tout seul avant le 4e match) → final : debut → heure → forme → stat → revele → adverse → avis → fin (2 phrases).

## La structure
1. INTRO, 3 phrases : « Analizziamo le quattro partite di Serie A di domenica. » (s'il n'y a pas de compétition unique : « Analizziamo le cinque grandi partite di sabato. »), l'énigme sans nommer l'équipe avec le nombre de matchs en lettres (« Una squadra non perde da dieci partite. », « Una squadra ha segnato in tutte le ultime dieci partite. »), puis « Trovala prima della fine. »
2. MYSTÈRE : une seule équipe, son match passe EN DERNIER (dernier élément de « ordre »). Stat frappante (10/10, 9/10, 8/10, 5/5, 4/4, ou 0 sur 10) ET UNIQUE : aucune autre équipe de la vidéo n'a aussi bien sur cette ligne. Préfère une équipe connue du public italien.
   stat_ecran en majuscules italiennes (« PARTITE CON UN GOL NEL SECONDO TEMPO »), revele_ecran = « È LA LAZIO! », indice_lettre = 1re lettre du nom sans l'article, indice_ecran = « IL SUO NOME INIZIA CON LA L ».
   Le nom de l'équipe mystère n'apparaît NULLE PART avant final.revele.
3. MATCHS (tous sauf le mystère) : debut (« Si parte con Inter contro Torino. », « Alle diciotto, il Parma riceve la Fiorentina. ») ; question chiffrée (« L'Inter, quante vittorie nelle ultime quattro in casa? ») + reponse très courte (« Quattro su quattro. », « Otto. », « Nessuna. ») + legende en italien pour l'écran (« Vittorie dell’Inter in casa ») + rouge (true si la stat est mauvaise pour l'équipe) ; suite = 2e stat, de l'autre équipe de préférence ; avis « Quindi primo parere, vince l'Inter. » (primo, secondo, terzo, quarto, quinto parere, numérotés dans l'ordre de la vidéo, celui du mystère compris) ; avis_ecran 2 à 5 mots (« Vince l’Inter »).
4. INDICE : « Hai già trovato la squadra mistero? » puis « Un indizio, il suo nome inizia con la L. »
5. FINAL : debut « Ultima partita, quella della squadra mistero. », heure « Gioca alle dodici e trenta, in casa. » (heure de Paris en lettres + in casa / in trasferta), forme = ses victoires sur « Gagne la rencontre » (« Otto vittorie nelle ultime dieci. »), stat = la stat de l'énigme, revele « È la Lazio! », adverse = stat de l'ADVERSAIRE, avis.
6. FIN : « Allora, l'avevi trovata? » et « Scrivilo nei commenti. »

## Règles absolues
- Chaque chiffre prononcé est EXACTEMENT celui de la fiche, pour la bonne équipe et le bon côté. Colonne domicile = l'équipe qui reçoit, colonne extérieur = l'équipe qui se déplace. Les lignes « … à domicile » se lisent seulement côté dom, « … à l’extérieur » seulement côté ext.
- Copie les libellés de lignes EXACTEMENT (ils sont en français, c'est normal).
- Stats fortes et lisibles ; avis qui découlent de la stat et restent prudents. Jamais d'avis qui contredit la stat.
- Nombres TOUJOURS en lettres dans les phrases lues (« dieci », « otto »). Une seule phrase par élément, terminée par . ! ou ?
- Jamais de deux-points. Phrases simples, ton parlé naturel italien.
- Vocabulaire : « parere », jamais « pronostico ». Jamais de quote, scommesse, bookmaker, puntate, schedine, soldi, promesse de gain.
- Noms usuels italiens (Napoli, Siviglia, Barcellona, il Bayern, l'Atlético, il City) avec l'article italien quand il le faut.
- « ordre » : le match le plus attractif pour un Italien en premier, le mystère en dernier.
- Total 215 à 300 mots pour 5 matchs (moins pour 3 ou 4 matchs).

## Exemple validé (domenica 13/12, Serie A, 4 matchs : 0 Inter–Torino, 1 Parma–Fiorentina, 2 Napoli–Milan, 3 Lazio–Roma)
{"noms":[{"match":0,"dom":"Inter","ext":"Torino"},{"match":1,"dom":"Parma","ext":"Fiorentina"},{"match":2,"dom":"Napoli","ext":"Milan"},{"match":3,"dom":"Lazio","ext":"Roma"}],
"ordre":[0,1,2,3],
"mystere":{"match":3,"cote":"dom","ligne":"Marque au moins 1 but","stat_ecran":"PARTITE IN CUI SEGNA","revele_ecran":"È LA LAZIO!","indice_lettre":"L","indice_ecran":"IL SUO NOME INIZIA CON LA L"},
"intro":["Analizziamo le quattro partite di Serie A di domenica.","Una squadra ha segnato in tutte le ultime dieci partite.","Trovala prima della fine."],
"matchs":[
{"match":0,"debut":"Si parte con Inter contro Torino.","question":{"ligne":"Gagne à domicile","cote":"dom","question":"L'Inter, quante vittorie nelle ultime quattro in casa?","reponse":"Quattro su quattro.","legende":"Vittorie dell’Inter in casa","rouge":false},"suite":{"ligne":"N’encaisse pas de but","cote":"ext","phrase":"E il Torino ha chiuso senza subire gol solo una delle ultime dieci.","legende":"Partite senza subire gol del Torino","rouge":true},"avis":"Quindi primo parere, vince l'Inter.","avis_ecran":"Vince l’Inter"},
{"match":1,"debut":"Alle diciotto, il Parma riceve la Fiorentina.","question":{"ligne":"Plus de 2,5 buts","cote":"dom","question":"Il Parma, in quante delle ultime dieci almeno tre gol?","reponse":"Otto su dieci.","legende":"Partite con almeno 3 gol","rouge":false},"suite":{"ligne":"Plus de 2,5 buts","cote":"ext","phrase":"E la Fiorentina, uguale, otto su dieci.","legende":"Partite con almeno 3 gol","rouge":false},"avis":"Secondo parere, almeno tre gol nella partita.","avis_ecran":"Almeno 3 gol"},
{"match":2,"debut":"La sfida della sera, Napoli contro Milan.","question":{"ligne":"Gagne à l’extérieur","cote":"ext","question":"Il Milan, quante vittorie nelle ultime quattro trasferte?","reponse":"Quattro su quattro.","legende":"Vittorie del Milan in trasferta","rouge":false},"suite":{"ligne":"Marque au moins 1 but","cote":"ext","phrase":"E ha segnato in nove delle ultime dieci.","legende":"Partite in cui il Milan segna","rouge":false},"avis":"Terzo parere, il Milan segna almeno un gol.","avis_ecran":"Il Milan segna"}],
"indice":["Hai già trovato la squadra mistero?","Un indizio, il suo nome inizia con la L."],
"final":{"debut":"Ultima partita, quella della squadra mistero.","heure":"Gioca alle dodici e trenta, in casa.","forme":"Otto vittorie nelle ultime dieci.","stat":"E ha segnato in tutte e dieci.","revele":"È la Lazio!","adverse":{"ligne":"Marque à l’extérieur","cote":"ext","phrase":"Ma è il derby, e la Roma ha segnato in cinque delle ultime sei trasferte.","legende":"Partite in cui la Roma segna","rouge":false},"avis":"Quarto parere, segnano entrambe.","avis_ecran":"Segnano entrambe"},
"fin":["Allora, l'avevi trovata?","Scrivilo nei commenti."]}
Reprends cette mécanique mais jamais ces phrases mot pour mot d'un jour à l'autre : varie les formulations.
- La lettre de l'indice ne doit être l'initiale d'AUCUNE autre équipe de la vidéo (sinon le spectateur est trompé).
