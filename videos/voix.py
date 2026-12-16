# voix.py — voix off ElevenLabs (Eleven v4) puis silences raccourcis et tempo (réglages par pays dans langues.py).
#   python3 voix.py <dossier pays>   (lit script.txt, écrit voix-brute.mp3 et voix.mp3)
import json, os, shutil, subprocess, sys, urllib.request
D = sys.argv[1]; LG = os.path.basename(os.path.normpath(D))
from langues import L as LANGUES   # 17/12 : voix et réglages par pays (format « équipe mystère » : silences 0,15 s)
X = LANGUES[LG]
texte = open(os.path.join(D, 'script.txt')).read().strip()
req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{X['voix']}?output_format=mp3_44100_192',
                             data=json.dumps({'text': texte, 'model_id': os.environ.get('MODELE_VOIX', 'eleven_v4')}).encode(),
                             headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
try: audio = urllib.request.urlopen(req, timeout=300).read()
except urllib.error.HTTPError as e: sys.exit(f'ElevenLabs {e.code} : {e.read()[:300]!r}')
open(os.path.join(D, 'voix-brute.mp3'), 'wb').write(audio)
FF = os.environ.get('FF') or shutil.which('ffmpeg')
subprocess.run([FF, '-y', '-v', 'error', '-i', os.path.join(D, 'voix-brute.mp3'), '-af',
                f"silenceremove=start_periods=1:start_threshold={X['silence']}dB:stop_periods=-1:stop_duration={X['pause']}:stop_threshold={X['silence']}dB,atempo={X['tempo']}",
                '-ar', '44100', '-b:a', '192k', os.path.join(D, 'voix.mp3')], check=True)
print('voix', LG, len(audio) // 1024, 'Ko')
