// capture_fiche.mjs (08/12/2026) — fiche match NinjaScores en PLEINE PAGE, pour le format « focus 1 match » v3 (zfocus3).
//   node capture_fiche.mjs <id> <onglet: pronostics|tete-a-tete|resume> <sortie.png> [libellés séparés par |]
// Téléphone 390 px, densité 3, France. Cotes coupées, bandeaux d'inscription / partenaires / jeux d'argent retirés.
// Écrit aussi <sortie>.json : hauteur de page + rectangles (en px CSS) de chaque ligne de stat demandée, de l'en-tête du match
// et de chaque ligne de face-à-face (date jj/mm/aaaa), pour que la caméra du gabarit sache où zoomer.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
const [id, onglet, sortie, libs = ''] = process.argv.slice(2);
const LIBS = libs.split('|').filter(Boolean);
// 14/12/2026 : LANGUE=it (pubs Meta Italie) → appli en italien, géo IT, heure de Rome. Défaut inchangé : France.
const LG = process.env.LANGUE || 'fr', GEO = { it: 'IT', pt: 'PT', de: 'DE', pl: 'PL' }[LG] || 'FR', TZ = { it: 'Europe/Rome', pt: 'Europe/Lisbon', de: 'Europe/Berlin', pl: 'Europe/Warsaw' }[LG] || 'Europe/Paris';
const PORT = Number(process.env.PORT_CDP || 9361), PROFIL = (process.env.TMPD || '/tmp') + '/chrome-fiche-' + process.pid;
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--remote-debugging-port=' + PORT, '--user-data-dir=' + PROFIL, '--hide-scrollbars', '--no-first-run', '--no-sandbox', '--disable-dev-shm-usage', '--window-size=390,844', 'about:blank'], { stdio: 'ignore' });
const dodo = (ms) => new Promise((r) => setTimeout(r, ms));
try {
  let cible; for (let i = 0; i < 60 && !cible; i++) { await dodo(250); try { cible = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find((t) => t.type === 'page'); } catch (e) {} }
  const ws = new WebSocket(cible.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
  let n = 0; const att = new Map(); ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && att.has(d.id)) { att.get(d.id)(d); att.delete(d.id); } };
  const cdp = (method, params = {}) => new Promise((r) => { const i = ++n; att.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const js = async (code) => (await cdp('Runtime.evaluate', { expression: code, awaitPromise: true, returnByValue: true })).result?.result?.value;
  await cdp('Page.enable');
  // PRO=1 : vue complète de la fiche (script fourni par le secret PRO_INJECT) ; dans la vidéo, ces stats portent un badge PRO
  if (process.env.PRO === '1' && process.env.PRO_INJECT) await cdp('Page.addScriptToEvaluateOnNewDocument', { source: process.env.PRO_INJECT });
  await cdp('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 3, mobile: true });
  await cdp('Emulation.setTimezoneOverride', { timezoneId: TZ });
  await cdp('Emulation.setUserAgentOverride', { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', acceptLanguage: `${LG}-${GEO},${LG}` });
  await cdp('Page.navigate', { url: `https://ninjascores.com/?geo=${GEO}&lang=${LG}` }); await dodo(6000);
  // interrupteur « Cotes » coupé (mémorisé par l'appli), comme captures_app.mjs
  await js(`(() => { const b = [...document.querySelectorAll('button')].find(e => e.parentElement && /cotes|quote|odds|kursy/i.test(e.parentElement.textContent) && e.parentElement.textContent.length < 30); if (b) b.click(); })()`); await dodo(800);
  const o = onglet === 'resume' ? '' : onglet + '/';
  await cdp('Page.navigate', { url: `https://ninjascores.com/football/match/m-${id}/${o}?geo=${GEO}&lang=${LG}` }); await dodo(10000);
  await js(`(()=>{[...document.querySelectorAll('button,div,span')].filter(b=>/^(voir plus|afficher plus|tout voir|mostra di più|vedi tutt|mostra tutt)/i.test((b.innerText||'').trim())&&b.innerText.length<30).forEach(b=>{try{b.click()}catch(e){}});return 1})()`); await dodo(1500);
  await js(`[...document.querySelectorAll('body *')].filter(e => { const s = getComputedStyle(e); return (s.position === 'fixed' || s.position === 'sticky') && /cr[ée]+e? (ton|un) compte|inscri|t[ée]l[ée]charge|installe|crea (il tuo|un) account|registr|scarica|installa|criar conta|instalar|baixar|konto erstellen|herunterladen|installieren|załóż konto|pobierz|zainstaluj/i.test(e.textContent) && e.textContent.length < 300; }).forEach(e => e.remove())`);
  await js(`[...document.querySelectorAll('a,div,section')].filter(e => /offre de bienvenue|bonus|jouer sur|parier sur|cotes avant-match|jeux d.argent|18\\+|sponsoris|benvenuto|gioca su|scommetti|quote pre|gioco responsabile|azzardo|aposta|apostar|boas-vindas|jogo respons|jogos de azar|wetten|glücksspiel|willkommens|verantwortungs|zakład|hazard|powitaln|odpowiedzialn|bukmacher/i.test(e.textContent) && e.textContent.length < 400 && e.getBoundingClientRect().height < 280 && e.getBoundingClientRect().height > 0).forEach(e => e.remove())`);
  // l'appli défile dans un conteneur interne : on le déplie pour une capture pleine page
  await js(`(() => { const sc = [...document.querySelectorAll('body *')].filter(e => { const s = getComputedStyle(e); return /(auto|scroll)/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 50; }).sort((a, b) => b.scrollHeight - a.scrollHeight)[0];
    if (!sc) return 0; let e = sc; while (e) { e.style.overflow = 'visible'; e.style.height = 'auto'; e.style.maxHeight = 'none'; e = e.parentElement; } return sc.scrollHeight; })()`);
  await dodo(600); await js('scrollTo(0,0)'); await dodo(400);
  // SANS_PCT=1 (08/12/2026, Jules : « sans les %, comme Zonestat 7/7 10/10 ») : chaque pastille « 75 % / 3/4 » devient « 3/4 » en gros,
  // même taille de pastille (les rectangles du montage restent valables).
  if (process.env.SANS_PCT === '1') console.log('pastilles sans % :', await js(`(() => { let n = 0;
    [...document.querySelectorAll('body *')].filter(e => e.children.length === 0 && /^\\d+%$/.test(e.textContent.trim())).forEach(e => {
      const f = e.nextElementSibling, p = e.parentElement; if (!f || !/^\\d+\\/\\d+$/.test(f.textContent.trim())) return;
      const h = p.getBoundingClientRect().height; Object.assign(p.style, { height: h + 'px', boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' });
      e.textContent = f.textContent.trim(); e.style.fontSize = '15px'; e.style.letterSpacing = '.01em'; f.style.display = 'none'; n++; });
    return n; })()`));
  const info = await js(`(() => {
    const H = Math.max(document.documentElement.scrollHeight, document.body.scrollHeight);
    const rect = (e) => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top + scrollY, w: r.width, h: r.height }; };
    const feuilles = [...document.querySelectorAll('body *')].filter(e => e.children.length === 0 && e.textContent.trim());
    const ligne = (lib) => { const f = feuilles.find(e => e.textContent.trim() === lib); if (!f) return null;
      let e = f; while (e.parentElement && e.parentElement.getBoundingClientRect().height < 230 && e.parentElement.getBoundingClientRect().width < 395) e = e.parentElement; const d = e.lastElementChild; return { ...rect(e), t: e.innerText.replace(/\s+/g, ' '), fin: d ? rect(d) : null }; };   /* fin : bloc de droite (buts du Top buteurs, 08/12) */
    const lignes = {}; for (const l of ${JSON.stringify(LIBS)}) lignes[l] = ligne(l);
    const h2h = feuilles.filter(e => /^\\d\\d\\/\\d\\d\\/\\d{2,4}$/.test(e.textContent.trim())).map(f => { let e = f; while (e.parentElement && e.parentElement.getBoundingClientRect().height < 120) e = e.parentElement; return { d: f.textContent.trim(), ...rect(e), t: e.innerText.replace(/\s+/g, ' ') }; });
    return { H, W: innerWidth, lignes, h2h };
  })()`);
  const r = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width: 390, height: info.H, scale: 1 } });
  fs.writeFileSync(sortie, Buffer.from(r.result.data, 'base64'));
  fs.writeFileSync(sortie.replace(/\.png$/, '.json'), JSON.stringify(info, null, 1));
  console.log('capture', sortie, info.H, 'px', Object.entries(info.lignes).map(([k, v]) => k + (v ? ' ✓' : ' ✗')).join(' · '), '· face-à-face', info.h2h.length);
} finally { chrome.kill('SIGKILL'); await dodo(500); try { fs.rmSync(PROFIL, { recursive: true, force: true }); } catch (e) {} }
