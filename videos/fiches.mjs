// Rangé dans le projet le 24/11 (le scratchpad avait été vidé). ONGLETS=pronostics node fiches.mjs <dossier> <ids>
// Texte des onglets de fiche match NinjaScores (comme l'appli), pour écrire les scripts.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
const OUT = process.argv[2], MATCHS = process.argv[3].split(',');
const PORT = Number(process.env.PORT_CDP || 9352), PROFIL = (process.env.TMPD || '/tmp') + '/chrome-fiches-' + process.pid;
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--remote-debugging-port=' + PORT, '--user-data-dir=' + PROFIL, '--hide-scrollbars', '--no-first-run', '--no-sandbox', '--disable-dev-shm-usage', 'about:blank'], { stdio: 'ignore' });
const dodo = (ms) => new Promise((r) => setTimeout(r, ms));
const ONGLETS = (process.env.ONGLETS || 'resume,pronostics,tete-a-tete').split(',').map((o) => (o === 'resume' ? '' : o + '/'));
try {
  let cible; for (let i = 0; i < 60 && !cible; i++) { await dodo(250); try { cible = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((t) => t.type === 'page'); } catch (e) {} }
  const ws = new WebSocket(cible.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
  let n = 0; const att = new Map(); ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && att.has(d.id)) { att.get(d.id)(d); att.delete(d.id); } };
  const cdp = (method, params = {}) => new Promise((r) => { const id = ++n; att.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
  const js = async (code) => (await cdp('Runtime.evaluate', { expression: code, awaitPromise: true, returnByValue: true })).result?.result?.value;
  await cdp('Page.enable');
  // PRO_FORCE=1 : vue complète de la fiche (script fourni par le secret PRO_INJECT),
  // pour écrire les scripts. Ne change rien pour les visiteurs ; les CAPTURES vidéo restent faites sans.
  if (process.env.PRO_FORCE === '1' && process.env.PRO_INJECT) await cdp('Page.addScriptToEvaluateOnNewDocument', { source: process.env.PRO_INJECT });
  await cdp('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
  await cdp('Emulation.setUserAgentOverride', { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', acceptLanguage: 'fr-FR,fr' });
  await cdp('Page.navigate', { url: 'https://ninjascores.com/?geo=FR&lang=fr' }); await dodo(6000);
  for (const m of MATCHS) {
    for (const o of ONGLETS) {
      await cdp('Page.navigate', { url: `https://ninjascores.com/football/match/m-${m}/${o}` }); await dodo(9000);
      // dérouler les « voir plus »
      await js(`(()=>{[...document.querySelectorAll('button,div,span')].filter(b=>/^(voir plus|afficher plus|tout voir)/i.test((b.innerText||'').trim())&&b.innerText.length<30).forEach(b=>{try{b.click()}catch(e){}});return 1})()`); await dodo(1500);
      const t = await js(`document.body.innerText`);
      fs.writeFileSync(`${OUT}/${m}-${o.replace('/', '') || 'resume'}.txt`, t || '');
      const r = await cdp('Page.captureScreenshot', { format: 'jpeg', quality: 70, captureBeyondViewport: false });
      fs.writeFileSync(`${OUT}/${m}-${o.replace('/', '') || 'resume'}.jpg`, Buffer.from(r.result.data, 'base64'));
      console.log('ok', m, o || 'resume', (t || '').length);
    }
  }
} finally { chrome.kill(); await dodo(500); try { fs.rmSync(PROFIL, { recursive: true, force: true }); } catch (e) {} }
