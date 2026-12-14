# voix.py — voix off ElevenLabs (Eleven v4) puis silences raccourcis et tempo 1,06 (réglage validé par Jules le 07/12).
#   python3 voix.py <dossier pays>   (lit script.txt, écrit voix-brute.mp3 et voix.mp3)
import json, os, shutil, subprocess, sys, urllib.request
D = sys.argv[1]; LG = os.path.basename(os.path.normpath(D))
VOIX = {'fr': 'NBjtCdChq5Ph56VnCM8Z',   # Théo — voix France (jamais Dave)
        'it': 'ImsA1Fn5TNc843fFdz99'}   # Davide — voix Italie
texte = open(os.path.join(D, 'script.txt')).read().strip()
req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOIX[LG]}?output_format=mp3_44100_192',
                             data=json.dumps({'text': texte, 'model_id': os.environ.get('MODELE_VOIX', 'eleven_v4')}).encode(),
                             headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
try: audio = urllib.request.urlopen(req, timeout=300).read()
except urllib.error.HTTPError as e: sys.exit(f'ElevenLabs {e.code} : {e.read()[:300]!r}')
open(os.path.join(D, 'voix-brute.mp3'), 'wb').write(audio)
FF = os.environ.get('FF') or shutil.which('ffmpeg')
subprocess.run([FF, '-y', '-v', 'error', '-i', os.path.join(D, 'voix-brute.mp3'), '-af',
                'silenceremove=start_periods=1:start_threshold=-38dB:stop_periods=-1:stop_duration=0.28:stop_threshold=-38dB,atempo=1.06',
                '-ar', '44100', '-b:a', '192k', os.path.join(D, 'voix.mp3')], check=True)
print('voix', LG, len(audio) // 1024, 'Ko')
