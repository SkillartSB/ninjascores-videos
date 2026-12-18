// Rendu d'une vidéo motion design : node rendu.mjs v1-scores.html [APERCU=1.2,4.5]
// Chrome headless + CDP, une capture par image, puis ffmpeg (bruitages mixés).
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const ici = path.dirname(fileURLToPath(import.meta.url));
const page = process.argv[2]; const nom = path.basename(page, '.html');
const apercu = (process.env.APERCU || '').split(',').filter(Boolean).map(Number);
const FPS = Number(process.env.FPS || 30), PORT = 9341, PROFIL = (process.env.TMPD || '/tmp') + '/chrome-motion-' + process.pid;
const FF = execFileSync('python3', ['-c', 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())']).toString().trim();
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--remote-debugging-port=' + PORT, '--user-data-dir=' + PROFIL, '--hide-scrollbars', '--no-first-run', '--no-sandbox', '--disable-dev-shm-usage', '--allow-file-access-from-files', '--window-size=1080,1920', 'about:blank'], { stdio: 'ignore' });
const dodo = (ms) => new Promise((r) => setTimeout(r, ms));
let ws;
try {
  let cible;
  for (let i = 0; i < 240 && !cible; i++)   /* 19/12 : 60 s au lieu de 15 (Chrome lent à démarrer sur le runner, vidéo FR du 18/12 perdue) */ { await dodo(250); try { cible = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((t) => t.type === 'page'); } catch (e) {} }
  if (!cible) throw new Error('Chrome ne répond pas sur le port ' + PORT + ' après 60 s');
  ws = new WebSocket(cible.webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let n = 0; const attente = new Map();
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && attente.has(d.id)) { attente.get(d.id)(d); attente.delete(d.id); } };
  const cdp = (method, params = {}) => new Promise((r) => { const id = ++n; attente.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
  const js = async (code) => (await cdp('Runtime.evaluate', { expression: code, awaitPromise: true, returnByValue: true })).result?.result?.value;
  await cdp('Page.enable');
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
  await cdp('Page.navigate', { url: pathToFileURL(path.resolve(ici, page)).href });
  await dodo(1500);
  await js(`(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r})));return 1})()`);
  const duree = await js('window.DUREE'); const sons = JSON.parse(await js('JSON.stringify(window.SONS||[])'));
  const manquantes = await js(`[...document.images].filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src')).join(', ')`);
  if (manquantes) console.log('IMAGES MANQUANTES :', manquantes);
  const image = async (t, fichier, q = 93) => {
    await js(`window.setT(${t})`);
    const r = await cdp('Page.captureScreenshot', { format: 'jpeg', quality: q, clip: { x: 0, y: 0, width: 1080, height: 1920, scale: 1 } });
    fs.writeFileSync(fichier, Buffer.from(r.result.data, 'base64'));
  };
  const plage = (process.env.PLAGE || '').split(',').filter(Boolean).map(Number);   // 11/12 : extrait vidéo « debut,fin » pour les aperçus
  if (plage.length === 2) {
    const dir = path.join(process.env.TMPD || '/tmp', 'motion-plage-' + nom); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const n0 = Math.round(plage[0] * FPS), n1 = Math.round(plage[1] * FPS);
    for (let i = n0; i < n1; i++) await image(i / FPS, path.join(dir, String(i - n0).padStart(5, '0') + '.jpg'));
    const sortie = path.join(ici, 'out', nom + '-extrait.mp4');
    execFileSync(FF, ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, '%05d.jpg'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', sortie]);
    fs.rmSync(dir, { recursive: true, force: true }); console.log('extrait', sortie);
  } else
  if (apercu.length) {
    for (const t of apercu) { const f = path.join(ici, 'out', `${nom}-${t.toFixed(1)}.jpg`); fs.mkdirSync(path.dirname(f), { recursive: true }); await image(t, f, 80); console.log('aperçu', f); }
  } else {
    const dir = path.join(process.env.TMPD || '/tmp', 'motion-' + nom); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(duree * FPS);
    for (let i = 0; i < total; i++) await image(i / FPS, path.join(dir, String(i).padStart(5, '0') + '.jpg'));
    const sortie = path.join(ici, 'out', nom + (process.env.SUFFIXE || '') + '.mp4'); fs.mkdirSync(path.dirname(sortie), { recursive: true });
    const args = ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, '%05d.jpg'), '-f', 'lavfi', '-t', String(duree), '-i', 'anullsrc=r=44100:cl=stereo'];
    const filtres = []; const pistes = ['[1:a]'];
    const musique = process.env.MUSIQUE, debut = Number(process.env.DEBUT || 0);
    if (musique) {
      args.push('-ss', String(debut), '-t', String(duree), '-i', musique);
      filtres.push(`[2:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=${process.env.VOLUME || 0.9},afade=t=in:d=0.08,afade=t=out:st=${duree - 0.9}:d=0.9[mu]`); pistes.push('[mu]');
      sons.length = 0;
    }
    sons.forEach(([t, s, vol], k) => {
      args.push('-i', path.join(ici, '../assets/sons', s + '.wav'));
      filtres.push(`[${k + 2}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay=${Math.round(t * 1000)}|${Math.round(t * 1000)},volume=${vol ?? 0.5}[s${k}]`); pistes.push(`[s${k}]`);
    });
    filtres.push(`${pistes.join('')}amix=inputs=${pistes.length}:normalize=0:duration=first[a]`);
    args.push('-filter_complex', filtres.join(';'), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-t', String(duree), sortie);
    execFileSync(FF, args, { stdio: 'inherit' });
    fs.rmSync(dir, { recursive: true, force: true });
    console.log('vidéo', sortie, total, 'images');
  }
} finally { try { ws && ws.close(); } catch (e) {} chrome.kill('SIGKILL'); await dodo(400); try { fs.rmSync(PROFIL, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch (e) {} }
