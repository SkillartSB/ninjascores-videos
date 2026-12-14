# telegram.py — envoie un fichier au bot @ninjascores_videos_bot (conversation de Jules).
#   python3 telegram.py video <fichier.mp4> "<légende>"   |   python3 telegram.py texte "<message>"
import os, sys, json, uuid, urllib.request
TG, CHAT = os.environ['TELEGRAM_BOT_TOKEN'], os.environ['TELEGRAM_CHAT_ID']
def appel(methode, champs, fichier=None):
    b = uuid.uuid4().hex; corps = b''
    for k, v in champs.items(): corps += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    if fichier:
        nom, chemin = fichier
        corps += f'--{b}\r\nContent-Disposition: form-data; name="{nom}"; filename="{os.path.basename(chemin)}"\r\nContent-Type: video/mp4\r\n\r\n'.encode() + open(chemin, 'rb').read() + b'\r\n'
    corps += f'--{b}--\r\n'.encode()
    req = urllib.request.Request(f'https://api.telegram.org/bot{TG}/{methode}', data=corps, headers={'Content-Type': f'multipart/form-data; boundary={b}'})
    r = json.load(urllib.request.urlopen(req, timeout=300)); assert r.get('ok'), r.get('description'); return r
if sys.argv[1] == 'video': appel('sendVideo', {'chat_id': CHAT, 'caption': sys.argv[3], 'supports_streaming': 'true'}, ('video', sys.argv[2]))
else: appel('sendMessage', {'chat_id': CHAT, 'text': sys.argv[2]})
print('telegram ok')
