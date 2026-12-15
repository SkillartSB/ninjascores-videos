# telegram.py — envoie un fichier au bot @ninjascores_videos_bot (conversation de Jules).
#   python3 telegram.py video <fichier.mp4> "<légende>"   |   python3 telegram.py texte "<message>"
# 16/12 : largeur, hauteur, durée et vignette envoyées avec la vidéo — sans elles Telegram l'affichait en CARRÉ, étirée.
import os, re, sys, json, time, uuid, shutil, subprocess, tempfile, urllib.request
TG, CHAT = os.environ['TELEGRAM_BOT_TOKEN'], os.environ['TELEGRAM_CHAT_ID']
def ffmpeg():
    f = shutil.which('ffmpeg')
    if f: return f
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def infos(chemin):
    e = subprocess.run([ffmpeg(), '-i', chemin], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r'Video:.*?(\d{3,5})x(\d{3,5})', e).groups())
    hh, mm, ss = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e).groups()
    return w, h, round(int(hh) * 3600 + int(mm) * 60 + float(ss))
def appel(methode, champs, fichiers=()):
    b = uuid.uuid4().hex; corps = b''
    for k, v in champs.items(): corps += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for nom, chemin, typ in fichiers:
        corps += f'--{b}\r\nContent-Disposition: form-data; name="{nom}"; filename="{os.path.basename(chemin)}"\r\nContent-Type: {typ}\r\n\r\n'.encode() + open(chemin, 'rb').read() + b'\r\n'
    corps += f'--{b}--\r\n'.encode()
    req = urllib.request.Request(f'https://api.telegram.org/bot{TG}/{methode}', data=corps, headers={'Content-Type': f'multipart/form-data; boundary={b}'})
    for essai in range(4):   # 16/12 : « Connection reset by peer » a fait perdre la FR du 17/12 → 4 tentatives
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300)); assert r.get('ok'), r.get('description'); return r
        except Exception as e:
            if essai == 3: raise
            print('telegram : nouvel essai après', e); time.sleep(15 * (essai + 1))
if sys.argv[1] == 'video':
    v = sys.argv[2]; w, h, d = infos(v)
    vig = os.path.join(tempfile.mkdtemp(), 'vignette.jpg')
    subprocess.run([ffmpeg(), '-y', '-v', 'error', '-ss', '1', '-i', v, '-frames:v', '1', '-vf', 'scale=180:320', '-q:v', '4', vig], check=True)
    r = appel('sendVideo', {'chat_id': CHAT, 'caption': sys.argv[3], 'supports_streaming': 'true', 'width': w, 'height': h, 'duration': d,
                            'thumbnail': 'attach://vignette'}, [('video', v, 'video/mp4'), ('vignette', vig, 'image/jpeg')])
    rv = r['result'].get('video', {}); print('telegram ok', rv.get('width'), 'x', rv.get('height'), rv.get('duration'), 's')
else:
    appel('sendMessage', {'chat_id': CHAT, 'text': sys.argv[2]}); print('telegram ok')
