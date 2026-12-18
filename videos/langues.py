# langues.py (17/12/2026) — tout ce qui change d'une langue à l'autre dans les vidéos « équipe mystère ».
# Ajouter un pays (de, pl, cs, tr ; pt fait le 19/12) = une entrée ici + regles/enigme-<pays>.md + une voix validée par Jules.
L = {
 'fr': dict(
    pays='France', whisper='fr',
    voix='NBjtCdChq5Ph56VnCM8Z', silence=-38, pause=0.15, tempo=1.06,          # Théo (jamais Dave), Eleven v4
    jours=['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'],
    mois=['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
    t1='ON ANALYSE', t2='{n} MATCHS', t3_ligue='DE {nom}', t3_jour='DE CE {jour}',
    sous=dict(dom='{sur} DERNIERS À DOMICILE', ext='{sur} DERNIERS À L’EXTÉRIEUR', tous='{sur} DERNIERS MATCHS'),
    carte=dict(dom='SES {sur} DERNIERS À DOMICILE', ext='SES {sur} DERNIERS À L’EXTÉRIEUR', tous='SES {sur} DERNIERS MATCHS'),
    textes=dict(devine='TROUVE', devine_fin='TROUVE-LA AVANT LA FIN', fin1='ALORS, TU', fin2='L’AVAIS ?'),
    ordinaux=['premier avis', 'deuxième avis', 'troisième avis', 'quatrième avis', 'cinquième avis'],
    nb=dict(zero=0, zéro=0, aucun=0, aucune=0, un=1, une=1, deux=2, trois=3, quatre=4, cinq=5, six=6, sept=7, huit=8, neuf=9, dix=10, onze=11, douze=12),
    tous={'tous', 'toutes', 'chacun', 'chacune', 'chaque', 'toujours'}, jamais={'zéro', 'zero', 'aucun', 'aucune', 'jamais'},
    interdits=['cote', 'parier', 'pari ', 'paris ', 'pronostic', 'coupon', 'bookmaker', 'mise', 'miser', 'ticket', 'combiné', 'gagner de l', 'argent', 'sûr à 100', 'garanti'],
    domicile=['domicile', 'reçoit', 'chez eux', 'chez elle'], exterieur=['extérieur', 'déplacement', 'se déplace'],
    minutes={0: [''], 15: ['quinze', 'et quart'], 30: ['trente', 'et demie'], 45: ['quarante-cinq']},
    articles=['le ', 'la ', 'les ', 'l’', "l'"]),
 'it': dict(
    pays='Italie', whisper='it',
    voix='ImsA1Fn5TNc843fFdz99', silence=-40, pause=0.15, tempo=1.12,          # Davide (11/12)
    jours=['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'],
    mois=['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
    t1='ANALIZZIAMO', t2='{n} PARTITE', t3_ligue='DI {nom}', t3_jour='DI {jour}',
    sous=dict(dom='ULTIME {sur} IN CASA', ext='ULTIME {sur} IN TRASFERTA', tous='ULTIME {sur} PARTITE'),
    carte=dict(dom='LE SUE ULTIME {sur} IN CASA', ext='LE SUE ULTIME {sur} IN TRASFERTA', tous='LE SUE ULTIME {sur} PARTITE'),
    textes=dict(devine='TROVA', mq_titre='LA SQUADRA MISTERO', devine_fin='TROVALA PRIMA DELLA FINE', mq_lbl='SQUADRA MISTERO', fin1='L’AVEVI', fin2='TROVATA?',
                comment='SCRIVILO NEI COMMENTI', avis='IL NOSTRO PARERE', serre='TROPPO EQUILIBRATA', pas_avis='NESSUN PARERE', plus_tard='GIOCA PIÙ TARDI',
                pronos_q='PARERI OGNI GIORNO', stats1='TUTTE LE STATISTICHE', stats2='NELL’APP NINJASCORES', gratuit1='GRATIS NELL’', gratuit2='APP NINJASCORES',
                lien='LINK NEL MIO PROFILO', stats_tous='LE STATISTICHE DI TUTTE LE TUE PARTITE', bandeau='RISULTATI · STATISTICHE · IN DIRETTA',
                sticker='Risultati, statistiche e pareri in diretta', ap='Scarica su', gp='Disponibile su', heure_inc='??:??', hsep=':', lettres={'V': 'V', 'N': 'P', 'D': 'S'}),
    ordinaux=['primo parere', 'secondo parere', 'terzo parere', 'quarto parere', 'quinto parere'],
    nb=dict(zero=0, nessuna=0, nessun=0, nessuno=0, uno=1, una=1, un=1, due=2, tre=3, quattro=4, cinque=5, sei=6, sette=7, otto=8, nove=9, dieci=10, undici=11, dodici=12),
    tous={'tutte', 'tutti', 'ogni', 'ognuna', 'ognuno', 'sempre'}, jamais={'zero', 'nessuna', 'nessun', 'nessuno', 'mai'},
    interdits=['quota', 'quote', 'scommess', 'pronostic', 'schedina', 'bookmaker', 'puntata', 'puntare', 'soldi', 'vincere soldi', 'garantit', 'sicuro al 100'],
    domicile=['casa', 'riceve', 'ospita'], exterieur=['trasferta', 'fuori casa'],
    minutes={0: [''], 15: ['quindici', 'un quarto'], 30: ['trenta', 'mezza'], 45: ['quarantacinque']},
    articles=['il ', 'lo ', 'la ', 'i ', 'gli ', 'le ', 'l’', "l'"]),
 'pt': dict(   # 19/12/2026 : Portugal (português europeu), voix Paulo PT (Lisbonne) — à valider par Jules sur la 1re vidéo
    pays='Portugal', whisper='pt', tz='Europe/Lisbon',
    voix='aLFUti4k8YKvtQGXv0UO', silence=-40, pause=0.15, tempo=1.08,
    jours=['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira', 'sábado', 'domingo'],
    mois=['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'],
    t1='ANALISAMOS', t2='OS {n} JOGOS', t3_ligue='DA {nom}', t3_jour='DE {jour}',
    sous=dict(dom='ÚLTIMOS {sur} EM CASA', ext='ÚLTIMOS {sur} FORA', tous='ÚLTIMOS {sur} JOGOS'),
    carte=dict(dom='OS SEUS ÚLTIMOS {sur} EM CASA', ext='OS SEUS ÚLTIMOS {sur} FORA', tous='OS SEUS ÚLTIMOS {sur} JOGOS'),
    textes=dict(devine='DESCOBRE', mq_titre='A EQUIPA MISTÉRIO', devine_fin='DESCOBRE-A ANTES DO FIM', mq_lbl='EQUIPA MISTÉRIO', fin1='JÁ TINHAS', fin2='DESCOBERTO?',
                comment='DIZ NOS COMENTÁRIOS', avis='A NOSSA OPINIÃO', serre='MUITO EQUILIBRADO', pas_avis='SEM OPINIÃO', plus_tard='JOGA MAIS TARDE',
                pronos_q='OPINIÕES TODOS OS DIAS', stats1='TODAS AS ESTATÍSTICAS', stats2='NA APP NINJASCORES', gratuit1='GRÁTIS NA', gratuit2='APP NINJASCORES',
                lien='LINK NO MEU PERFIL', stats_tous='AS ESTATÍSTICAS DE TODOS OS TEUS JOGOS', bandeau='RESULTADOS · ESTATÍSTICAS · EM DIRETO',
                sticker='Resultados, estatísticas e opiniões em direto', ap='Descarregar na', gp='Disponível no', heure_inc='??H??', hsep='H', lettres={'V': 'V', 'N': 'E', 'D': 'D'}),
    ordinaux=['primeira opinião', 'segunda opinião', 'terceira opinião', 'quarta opinião', 'quinta opinião'],
    nb=dict(zero=0, nenhum=0, nenhuma=0, um=1, uma=1, dois=2, duas=2, três=3, tres=3, quatro=4, cinco=5, seis=6, sete=7, oito=8, nove=9, dez=10, onze=11, doze=12),
    tous={'todos', 'todas', 'cada', 'sempre'}, jamais={'zero', 'nenhum', 'nenhuma', 'nunca'},
    interdits=['odds', 'aposta', 'apostar', 'prognóstic', 'bookmaker', 'casa de apostas', 'dinheiro', 'garantid', 'certo a 100', 'boletim'],
    domicile=['casa', 'recebe'], exterieur=['fora', 'desloca', 'visita'],
    minutes={0: [''], 15: ['quinze', 'um quarto'], 30: ['trinta', 'meia'], 45: ['quarenta e cinco']},
    articles=['o ', 'a ', 'os ', 'as ']),
}
# heures en toutes lettres (vérification des horaires prononcés)
HEURES = {'fr': {12: 'midi', 13: 'treize', 14: 'quatorze', 15: 'quinze', 16: 'seize', 17: 'dix-sept', 18: 'dix-huit', 19: 'dix-neuf', 20: 'vingt', 21: 'vingt et une', 22: 'vingt-deux', 23: 'vingt-trois'},
          'it': {12: 'dodici', 13: 'tredici', 14: 'quattordici', 15: 'quindici', 16: 'sedici', 17: 'diciassette', 18: 'diciotto', 19: 'diciannove', 20: 'venti', 21: 'ventuno', 22: 'ventidue', 23: 'ventitré'},
          'pt': {11: 'onze', 12: 'meio-dia', 13: 'treze', 14: 'catorze', 15: 'quinze', 16: 'dezasseis', 17: 'dezassete', 18: 'dezoito', 19: 'dezanove', 20: 'vinte', 21: 'vinte e uma', 22: 'vinte e duas', 23: 'vinte e três'}}
MINUTES_AUTRES = {'fr': {5: 'cinq', 10: 'dix', 20: 'vingt', 25: 'vingt-cinq', 35: 'trente-cinq', 40: 'quarante', 50: 'cinquante', 55: 'cinquante-cinq'},
                  'it': {5: 'cinque', 10: 'dieci', 20: 'venti', 25: 'venticinque', 35: 'trentacinque', 40: 'quaranta', 50: 'cinquanta', 55: 'cinquantacinque'},
                  'pt': {5: 'cinco', 10: 'dez', 20: 'vinte', 25: 'vinte e cinco', 35: 'trinta e cinco', 40: 'quarenta', 50: 'cinquenta', 55: 'cinquenta e cinco'}}
# 19/12/2026 : « yt » = vidéo FRANÇAISE pour YouTube Shorts, DIFFÉRENTE de celle de TikTok (TikTok n'aime pas le contenu croisé) :
# même voix, même langue, mais autre compétition (PREF de choisir_enigme.py) et autre équipe mystère (ecrire_enigme.py voit le plan fr du jour).
L['yt'] = dict(L['fr'], pays='YouTube Shorts (FR)', textes=dict(L['fr']['textes'], lien='LIEN DANS LA DESCRIPTION'))
HEURES['yt'] = HEURES['fr']; MINUTES_AUTRES['yt'] = MINUTES_AUTRES['fr']
