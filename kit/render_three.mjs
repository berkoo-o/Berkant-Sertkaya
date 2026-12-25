// Rendert ein Three.js-Video auf einem gemieteten Linux-Rechner (Aufruf über kit/mietrechner_three.sh); läuft zum Testen auch auf dem PC.
//   node kit/render_three.mjs probe <ordner>            5 Bilder verteilt über das Video in Endqualität, Zeit je Bild, Kontaktbogen, Hochrechnung
//   node kit/render_three.mjs rendern <ordner>          alle Bilder als PNG (vorhandene gelten weiter), danach Schnitt wie in render-pc.mjs
//   node kit/render_three.mjs pruefen <ordner> [...]    vor dem Mieten auf dem PC: Ist alles auf GitHub, was der Rechner braucht? (ohne Browser)
// Umgebung: TABS (Bilder gleichzeitig), JE_BROWSER (Tabs je Browser, sonst 1), KERNE, LADEZEIT (Minuten, 10), BILDZEIT (Sekunden je Bild höchstens, 300), CRF (14), AUS (Ausgabeordner),
//   ABFRAGE ('?fps=50&n=8' statt der Angabe aus render.json), VON/BIS (nur diese Bilder, BIS zählt nicht mit), MB (95, größte Datei), BEHALTEN=1 (Einzelbilder nicht löschen)
// Die Bilder liegen in <AUS>/bilder_<abdruck>/. Der Abdruck entsteht aus allen Dateien, die die Seite wirklich lädt, der Adresse und der Grafikkarte: Ändert sich davon etwas, zählen die alten Bilder nicht mehr.
import {spawn, spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), E = process.env, BASE = 'http://127.0.0.1:8780';
const [, , SCHRITT, ORDNER, ...MEHR] = process.argv;
const sagt = t => console.log(`[${new Date().toISOString().slice(11, 19)}] ${t}`), stirb = t => {sagt('FEHLER: ' + t); process.exit(1);}, warte = ms => new Promise(ok => setTimeout(ok, ms));
const z1 = x => x.toFixed(1).replace('.', ','), gb = b => z1(b / 1e9) + ' GB';
if (!['probe', 'rendern', 'pruefen'].includes(SCHRITT) || !ORDNER) stirb('Aufruf: node kit/render_three.mjs probe|rendern|pruefen <ordner>');
const lies = o => {const d = path.join(ROOT, o, 'render.json'); if (!fs.existsSync(d)) stirb(`${o}/render.json fehlt`); return JSON.parse(fs.readFileSync(d, 'utf8'));};

// ---------- vor dem Mieten: liegt alles auf GitHub? ----------
if (SCHRITT === 'pruefen') {
  const git = (...a) => (spawnSync('git', a, {cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 28}).stdout || '').trim(), F = 'origin/' + git('rev-parse', '--abbrev-ref', 'HEAD'); git('fetch', '-q', 'origin');
  const da = new Set(git('-c', 'core.quotepath=off', 'ls-tree', '-r', '--name-only', F).split('\n')), G = ['kit', 'schrift', 'zeichen/src', 'neuwahl/src'], mangel = [];
  for (const o of [ORDNER, ...MEHR]) for (const j of lies(o).jobs) for (const a of j.audio || []) if (a.file && !da.has(`${o}/${a.file}`)) mangel.push(`Ton fehlt auf GitHub: ${o}/${a.file}${fs.existsSync(path.join(ROOT, o, a.file)) ? ' (auf dem PC vorhanden, nicht hochgeladen)' : ' (auch auf dem PC nicht vorhanden)'}`);
  const lokal = {}; for (const z of git('-c', 'core.quotepath=off', 'status', '--porcelain', '--', ORDNER, ...MEHR, ...G).split('\n').map(z => z.trim().replace(/^\S+\s+/, '')).filter(z => /\.(html|js|mjs|css|json|bin|flac|sh|glb|png|jpg|woff2?)$/.test(z) && !/\/(vorschau|social|voice|renders)\//.test(z))) (lokal[z.split('/')[0]] ??= []).push(z.split('/').slice(1).join('/'));
  for (const [o, d] of Object.entries(lokal)) mangel.push(`nur auf dem PC, nicht hochgeladen (${o}, ${d.length}): ${d.slice(0, 6).join(', ')}${d.length > 6 ? ' …' : ''}`);
  // Diese Streufunktion ergibt unter Vulkan (Mietrechner) an gemeinsamen Ecken verschiedene Werte: eckige Flecken im Bild. Mit gerundeten Eingaben ist sie überall gleich.
  const js = o => fs.existsSync(path.join(ROOT, o, 'src')) ? fs.readdirSync(path.join(ROOT, o, 'src')).filter(d => d.endsWith('.js')).map(d => `${o}/src/${d}`) : [], heikel = [...new Set([ORDNER, ...MEHR])].flatMap(js).filter(d => /\(vec2 (\w+)\)\s*\{\s*\1 = fract\(\1 \* vec2\(123\.34/.test(fs.readFileSync(path.join(ROOT, d), 'utf8')));
  if (heikel.length) console.log(`Hinweis: Streufunktion ohne Rundung in ${heikel.join(', ')}. Auf dem Mietrechner können eckige Flecken entstehen; Abhilfe: „p = floor(p + .5);“ als erste Anweisung. Prüfen mit GPU_WIE_MIETE=1.`);
  const n = git('rev-list', '--count', `${F}..HEAD`); if (+n) mangel.push(`${n} Commits sind noch nicht gepusht`);
  for (const f of ['kit/mietrechner.sh', 'kit/mietrechner_three.sh', 'kit/render_three.mjs', 'kit/gpu.mjs']) if (!da.has(f)) mangel.push('fehlt auf GitHub: ' + f);
  if (mangel.length) {console.log(mangel.map(m => '✖ ' + m).join('\n')); process.exit(1);} console.log('✔ Alles auf GitHub, der Mietrechner bekommt genau diesen Stand.'); process.exit(0);
}

const {launch} = await import('./gpu.mjs');
const cfg = lies(ORDNER), B = cfg.width || 1080, H = cfg.height || 1920, FPS = cfg.fps || 30, AUS = path.resolve(E.AUS || path.join(ROOT, 'pc-out', ORDNER));
if (cfg.blender) stirb('Das ist ein Blender-Video, dafür gibt es kit/mietrechner.sh');
const KERNE = +(E.KERNE || os.availableParallelism()), LADE = +(E.LADEZEIT || 10) * 60000, FRIST = +(E.BILDZEIT || 300) * 1000, CRF = +(E.CRF || 14), MB = +(E.MB || 95), JE = Math.max(1, +(E.JE_BROWSER || 1)); fs.mkdirSync(AUS, {recursive: true});
const stand = t => {sagt(t); fs.writeFileSync(path.join(AUS, 'stand.txt'), `${new Date().toISOString().slice(11, 19)} ${t}\n`);};

// ---------- Hilfen ----------
const mitFrist = (p, ms, was) => {let t; return Promise.race([p, new Promise((_, no) => {t = setTimeout(() => no(new Error(`${was}: keine Antwort nach ${Math.round(ms / 1000)} s`)), ms);})]).finally(() => clearTimeout(t));};
const karte = () => {const r = spawnSync('nvidia-smi', ['--query-gpu=memory.used,memory.total,utilization.gpu', '--format=csv,noheader,nounits'], {encoding: 'utf8', windowsHide: true}), z = (r.stdout || '').split('\n')[0].split(',').map(Number); return z.length === 3 && z.every(Number.isFinite) ? {belegt: z[0], gesamt: z[1], last: z[2]} : null;};
const speicher = () => {let g = os.totalmem(); try {const m = +fs.readFileSync('/sys/fs/cgroup/memory.max', 'utf8'); if (m > 0) g = Math.min(g, m);} catch {} return g;};
const ganz = d => {let h; try {const n = fs.statSync(d).size, a = Buffer.alloc(24), z = Buffer.alloc(12); if (n < 1000) return false; h = fs.openSync(d, 'r'); fs.readSync(h, a, 0, 24, 0); fs.readSync(h, z, 0, 12, n - 12); return a.readUInt32BE(16) === B && a.readUInt32BE(20) === H && z.toString('latin1', 4, 8) === 'IEND';} catch {return false;} finally {if (h !== undefined) fs.closeSync(h);}};
const bildName = f => `f${String(f).padStart(5, '0')}.png`;
const ff = (a, was) => {const r = spawnSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...a], {encoding: 'utf8', maxBuffer: 1 << 26, windowsHide: true}); if (r.status !== 0) throw new Error(`ffmpeg (${was}): ${(r.stderr || r.error?.message || '').slice(-600)}`); return r.stderr;};
const bogen = (dateien, ziel, spalten, breite) => {const l = path.join(AUS, 'bogen.txt'); fs.writeFileSync(l, dateien.map(d => `file '${d.replace(/\\/g, '/')}'\nduration 1\n`).join('')); ff(['-f', 'concat', '-safe', '0', '-i', l, '-vf', `scale=${breite}:-2:flags=lanczos,tile=${spalten}x${Math.ceil(dateien.length / spalten)}:padding=4`, '-frames:v', '1', '-q:v', '3', ziel], 'Kontaktbogen'); fs.unlinkSync(l);};

let server;   // eigener Webserver des Projekts (kit/server.mjs, Port 8780, nur auf diesem Rechner erreichbar); läuft er nicht mehr, startet er neu
async function serverDa() {
  const ich = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8');
  for (let i = 0; i < 40; i++) {
    const r = await fetch(`${BASE}/kit/render_three.mjs`, {signal: AbortSignal.timeout(20000)}).then(async r => r.ok ? r.text() : '').catch(() => null);
    if (r === ich) return; if (r !== null) stirb('Auf Port 8780 läuft schon ein Webserver, der ein anderes Projekt zeigt');
    if (!server || server.exitCode !== null) server = spawn(process.execPath, [path.join(ROOT, 'kit/server.mjs')], {cwd: ROOT, stdio: 'ignore', windowsHide: true}); await warte(500);
  }
  stirb('Der Webserver (kit/server.mjs) startet nicht');
}
process.on('exit', () => {try {server?.kill();} catch {}});

// ---------- Browser und Seite ----------
const ERNST = /\[(Station|Abschnitt)\]|THREE\.WebGLProgram|Shader Error|CONTEXT_LOST/;   // eine Station fehlt oder ein Material lässt sich nicht übersetzen: so ein Bild darf nicht ins Video
async function seite(b, adresse) {
  await serverDa(); const p = await b.newPage({viewport: {width: B, height: H}}), M = {fehler: [], fehlt: new Set(), geladen: new Set(), gl: new Set()}; let tot = null; const offen = new Set(), kaputt = e => {tot ||= e; for (const no of [...offen]) no(tot);};
  const oder = q => new Promise((ja, no) => {if (tot) return no(tot); offen.add(no); Promise.resolve(q).then(ja, no).finally(() => offen.delete(no));});   // bricht ab, sobald die Seite kaputt ist. Kein Promise.race mit einem Dauerversprechen: das hielt jedes fertige Bild im Speicher (25.12.2026: Absturz nach 1.134 Bildern)
  p.on('pageerror', e => {M.fehler.push('Seitenfehler: ' + e.message.slice(0, 300)); setTimeout(() => kaputt(new Error('Seitenfehler: ' + e.message.slice(0, 300))), 20000).unref();}); p.on('crash', () => kaputt(new Error('Der Tab ist abgestürzt'))); b.on('disconnected', () => kaputt(new Error('Der Browser ist abgestürzt')));
  p.on('console', m => {if (ERNST.test(m.text())) M.fehler.push(m.text().slice(0, 600)); else if (/INVALID_(OPERATION|VALUE|ENUM|FRAMEBUFFER)/.test(m.text())) M.gl.add(m.text().replace(/^\[[^\]]*\]/, '').slice(0, 200));});
  p.on('response', r => {const u = new URL(r.url()); if (u.origin !== BASE || /favicon/.test(u.pathname)) return; if (r.status() >= 400) M.fehlt.add(u.pathname); else M.geladen.add(decodeURIComponent(u.pathname));});
  await p.addInitScript(() => addEventListener('webglcontextlost', () => {window.__grafikWeg = true;}, true));
  await p.goto(adresse, {timeout: LADE}); await oder(p.waitForFunction('window.ready===true', null, {timeout: LADE, polling: 250}));
  if (M.fehler.length) throw Object.assign(new Error(M.fehler.slice(0, 5).join(' | ')), {seite: true}); p.merk = M; p.oder = oder; p.cdp = await p.context().newCDPSession(p); return p;
}
let mittel = 0, gemessen = 0; const frist = () => gemessen < 10 ? FRIST : Math.min(FRIST, Math.max(60000, mittel * 20));   // hängt ein Bild, geht es nach dem 20-Fachen der üblichen Zeit weiter
async function bild(p, f, ziel) {   // ein Bild zeichnen und verlustfrei speichern; [ms Zeichnen, ms Foto, PNG]. optimizeForSpeed packt das PNG nur schwächer (Punkt für Punkt gleich wie page.screenshot(), aber rund fünfmal so schnell)
  const t0 = Date.now(), oder = (q, was) => mitFrist(p.oder(q), frist(), `${was} ${f}`); await oder(p.evaluate(n => window.renderFrame(n), f), 'Bild'); const t1 = Date.now(), d = Buffer.from((await oder(p.cdp.send('Page.captureScreenshot', {format: 'png', optimizeForSpeed: true, captureBeyondViewport: false}), 'Foto')).data, 'base64');
  if (await oder(p.evaluate(() => !!window.__grafikWeg), 'Prüfung')) throw new Error(`Bild ${f}: Die Grafikkarte hat die Seite verloren`); if (p.merk.fehler.length) throw Object.assign(new Error(p.merk.fehler[0]), {seite: true});
  if (d.readUInt32BE(16) !== B || d.readUInt32BE(20) !== H) throw new Error(`Bild ${f} hat ${d.readUInt32BE(16)} × ${d.readUInt32BE(20)} statt ${B} × ${H} Punkte`);
  if (ziel) {fs.writeFileSync(ziel + '.neu', d); fs.renameSync(ziel + '.neu', ziel);} gemessen++; mittel += (Date.now() - t0 - mittel) / Math.min(gemessen, 50); return [t1 - t0, Date.now() - t1, d];
}
const zu = b => mitFrist(Promise.resolve(b?.close()), 20000, 'Browser schließen').catch(() => {});
function abdruck(p, adresse) {   // aus allen geladenen Dateien
  const h = createHash('sha256').update(`${new URL(adresse).pathname}${new URL(adresse).search} ${B}x${H} ${launch.karte || ''}`);
  for (const u of [...p.merk.geladen].sort()) {const i = u.indexOf('/node_modules/'), d = i >= 0 ? path.join(ROOT, 'node_modules', u.slice(i + 14)) : path.join(ROOT, u); if (fs.existsSync(d) && fs.statSync(d).isFile()) h.update(u).update(fs.readFileSync(d));} return h.digest('hex').slice(0, 10);
}
function wieviele(vorher, nachher) {   // Tabs insgesamt: nach Kernen, Arbeitsspeicher und Grafikspeicher
  if (E.TABS) return Math.max(1, +E.TABS); let n = Math.min(8, Math.max(2, Math.floor(KERNE / 2)), Math.max(1, Math.floor(speicher() / 3e9)));
  if (vorher && nachher) {const je = Math.max(400, nachher.belegt - vorher.belegt), frei = nachher.gesamt * .92 - nachher.belegt; n = Math.min(n, 1 + Math.max(0, Math.floor(frei / je))); sagt(`Grafikspeicher: rund ${z1(je / 1024)} GB je Tab, ${z1(frei / 1024)} GB frei`);} return n;
}

// ---------- Schnitt: Einstellungen wie in render-pc.mjs ----------
function schneiden(job, dir, von, bis, zusatz) {
  const N = bis - von, dauer = N / FPS, ein = ['-framerate', String(FPS), '-start_number', String(von), '-i', path.join(dir, 'f%05d.png'), '-frames:v', String(N)], x264 = ['-c:v', 'libx264', '-preset', 'slow'], art = ['-profile:v', 'high', '-level', '4.2', '-pix_fmt', 'yuv420p', '-r', String(FPS)];
  const roh = path.join(dir, 'video.mp4'), fertig = [], grenze = MB * 1e6; ff([...ein, ...x264, '-crf', String(CRF), ...art, roh], 'Schnitt');
  for (const a of job.audio?.length ? job.audio : [{suffix: ''}]) {
    const ton = a.file && path.join(ROOT, ORDNER, a.file), da = ton && fs.existsSync(ton); if (ton && !da) sagt(`ACHTUNG: ${ORDNER}/${a.file} fehlt, das Video bleibt ohne Ton`);
    const ziel = path.join(AUS, job.name + (ton && !da ? '_ohne_Ton' : a.suffix || '') + zusatz + '.mp4');
    const mische = v => ff(['-i', v, ...(da ? [...(von ? ['-ss', (von / FPS).toFixed(4)] : []), '-i', ton, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k', '-t', dauer.toFixed(4)] : []), '-c:v', 'copy', '-movflags', '+faststart', ziel], 'Ton'); mische(roh);
    for (let k = 1, faktor = .97; fs.statSync(ziel).size > grenze && k <= 3; k++, faktor *= .96) {   // zu groß: in zwei Durchgängen auf die passende Bitrate
      const rate = Math.floor((grenze * faktor * 8 / dauer - (da ? 330000 : 0)) / 1000), log = path.join(dir, 'zwei'), klein = path.join(dir, 'video2.mp4'); if (rate < 300) throw new Error(`Das Video ist für ${MB} MB zu lang`);
      sagt(`${path.basename(ziel)} hat ${z1(fs.statSync(ziel).size / 1e6)} MB, erlaubt sind ${MB}: zweiter Durchgang mit ${z1(rate / 1000)} Mbit/s`);
      ff([...ein, ...x264, '-b:v', rate + 'k', '-pass', '1', '-passlogfile', log, ...art, '-an', '-f', 'null', os.devNull === '\\\\.\\nul' ? 'NUL' : os.devNull], 'Durchgang 1'); ff([...ein, ...x264, '-b:v', rate + 'k', '-pass', '2', '-passlogfile', log, ...art, klein], 'Durchgang 2'); mische(klein);
    }
    if (fs.statSync(ziel).size > grenze) throw new Error(`${path.basename(ziel)} bleibt über ${MB} MB`);
    const n = +(spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', ziel], {encoding: 'utf8', windowsHide: true}).stdout || '').split(',')[0]; if (n !== N) throw new Error(`${path.basename(ziel)} hat ${n} statt ${N} Bilder`);
    fertig.push(ziel); sagt(`✔ ${path.basename(ziel)}: ${N} Bilder, ${z1(dauer)} s, ${z1(fs.statSync(ziel).size / 1e6)} MB${ton ? da ? '' : ', OHNE TON' : ''}`);
  }
  return fertig;
}

// ---------- ein Auftrag aus render.json ----------
async function auftrag(job, nr) {
  const adresse = `${BASE}/${ORDNER}/${cfg.page}${E.ABFRAGE || job.query || ''}`, N = job.frames, von = Math.max(0, +(E.VON || 0)), bis = Math.min(N, +(E.BIS || N)), zusatz = von || bis < N ? `_${von}-${bis}` : ''; if (job.still || !(bis > von)) return sagt(`${job.name}: kein Video, übersprungen`);
  let erster = await launch(), p1; const vorher = karte(), t0 = Date.now(); if (launch.karte) sagt(`Grafik: ${launch.karte} (${launch.art})`); stand(`${ORDNER}: Seite lädt`);
  try {p1 = await seite(erster, adresse);} catch (e) {await zu(erster); if (SCHRITT === 'probe' || e.seite) throw e; sagt(`Laden misslungen (${e.message.slice(0, 200)}), zweiter Versuch`); erster = await launch(); p1 = await seite(erster, adresse);}
  const laden = (Date.now() - t0) / 1000, A = abdruck(p1, adresse), dir = path.join(AUS, `bilder_${nr}_${A}`), total = await p1.evaluate(() => window.TOTAL); sagt(`${ORDNER}: geladen in ${z1(laden)} s, Abdruck ${A}`);
  if (p1.merk.fehlt.size) sagt(`ACHTUNG: nicht gefunden: ${[...p1.merk.fehlt].join(', ')}`); if (p1.merk.gl.size) sagt(`ACHTUNG: WebGL meldet ${[...p1.merk.gl].slice(0, 3).join(' | ')}`); if (total && total !== N) sagt(`ACHTUNG: render.json nennt ${N} Bilder, die Seite hat ${total}. Dann stimmt die Nahtstelle am Ende nicht.`);
  for (const d of fs.readdirSync(AUS)) if (d.startsWith(`bilder_${nr}_`) && d !== path.basename(dir)) {sagt(`Alte Bilder ${d} gelten nicht mehr und werden gelöscht`); fs.rmSync(path.join(AUS, d), {recursive: true, force: true});}
  const merkF = path.join(AUS, `fertig_${nr}${zusatz}.json`); if (SCHRITT === 'rendern' && fs.existsSync(merkF)) {const m = JSON.parse(fs.readFileSync(merkF, 'utf8')); if (m.abdruck === A && m.crf === CRF && m.dateien.every(d => fs.existsSync(path.join(AUS, d)))) {await zu(erster); return stand(`${ORDNER}: ${m.dateien.join(', ')} ist schon fertig`);}}
  fs.mkdirSync(dir, {recursive: true}); for (const d of fs.readdirSync(dir)) if (d.endsWith('.neu')) fs.unlinkSync(path.join(dir, d)); const pfad = f => path.join(dir, bildName(f));

  if (SCHRITT === 'probe') {
    const P = [...new Set([0, 1, 2, 3, 4].map(i => Math.min(bis - 1, von + Math.round((i + .5) * (bis - von) / 5))))], zeiten = [], ur = [];
    for (const f of P) {const [a, b, d] = await bild(p1, f, pfad(f)); zeiten.push(a + b); ur.push(d); sagt(`Bild ${f} (${z1(f / FPS)} s): ${a} ms zeichnen, ${b} ms speichern, ${z1(d.length / 1e6)} MB`);}
    fs.mkdirSync(E.PROBE || AUS, {recursive: true}); const blatt = path.join(E.PROBE || AUS, `probe_${ORDNER}${nr ? '_' + nr : ''}.jpg`); bogen(P.map(pfad), blatt, 5, 432);
    const T = wieviele(vorher, karte()), browser = [erster], alle = [p1]; stand(`${ORDNER}: Probe mit ${T} Tabs`);   // dieselben Bilder noch einmal, alle Tabs zugleich und rückwärts: echte Geschwindigkeit, und jedes Bild muss gleich bleiben
    while (alle.length < T) {const fehlen = Math.min(T - alle.length, alle.length % JE ? JE - alle.length % JE : JE); let b = browser.at(-1); if (alle.length % JE === 0) browser.push(b = await launch()); alle.push(...await Promise.all(Array.from({length: fehlen}, () => seite(b, adresse))));}
    const t1 = Date.now(); let last = 0, anders = 0; const uhr = setInterval(() => {last = Math.max(last, karte()?.last || 0);}, 1000), schlecht = path.join(AUS, 'anders.png');
    await Promise.all(alle.map(async p => {for (let i = P.length - 1; i >= 0; i--) {const [, , d] = await bild(p, P[i]); if (!d.equals(ur[i])) {anders++; fs.writeFileSync(schlecht, d); const m = /average:([\d.]+|inf)/.exec(spawnSync('ffmpeg', ['-hide_banner', '-i', pfad(P[i]), '-i', schlecht, '-lavfi', 'psnr', '-f', 'null', '-'], {encoding: 'utf8', windowsHide: true}).stderr || ''); sagt(`Bild ${P[i]} ist beim zweiten Zeichnen nicht bitgleich (Abstand ${m?.[1] || '?'} dB, ab 45 dB unsichtbar)`);}}})); clearInterval(uhr);
    const s = (Date.now() - t1) / 1000 / (P.length * T), g = ur.reduce((a, d) => a + d.length, 0) / ur.length; fs.rmSync(schlecht, {force: true}); await Promise.all(browser.map(zu));
    stand(`${ORDNER}: PROBE gut. Ein Tab ${z1(zeiten.reduce((a, b) => a + b) / zeiten.length / 1000)} s je Bild, ${T} Tabs zusammen ${s.toFixed(2).replace('.', ',')} s je Bild (Karte bis ${last} %). Das ganze Video (${bis - von} Bilder) dauert etwa ${Math.ceil((bis - von) * s / 60 + laden / 60)} Minuten plus Schnitt und braucht ${gb(g * (bis - von))} Platz. ${anders ? anders + ' Bilder waren nicht bitgleich.' : 'Alle Wiederholungen bitgleich.'}`); return;
  }

  const offen = [], fehlt = f => !ganz(pfad(f)); for (let f = von; f < bis; f++) if (fehlt(f)) offen.push(f); const soll = offen.length, vorhanden = bis - von - soll; sagt(`${job.name}: ${bis - von} Bilder, ${vorhanden} schon vorhanden`);
  const da = fs.readdirSync(dir).filter(d => d.endsWith('.png')).map(d => fs.statSync(path.join(dir, d)).size), brauch = soll * (da.length ? da.reduce((a, b) => a + b) / da.length : 3.5e6) * 1.1 + 5e8, frei = (s => s.bavail * s.bsize)(fs.statfsSync(dir)); if (soll && brauch > frei) {await zu(erster); throw new Error(`Die Platte reicht nicht: Es braucht etwa ${gb(brauch)}, frei sind ${gb(frei)}`);}
  if (soll) {
    const t1 = Date.now(), pannen = new Map(); let fertig = 0, abbruch = null, zuletzt = t1; const uhren = [t1]; const T = Math.min(wieviele(vorher, karte()), soll), platz = Math.ceil(T / JE); sagt(`${T} Bilder gleichzeitig in ${platz} Browsern, ${KERNE} Kerne`);
    const zeigt = () => {const v = (uhren.length - 1) / ((Date.now() - uhren[0]) / 1000), k = karte(); stand(`${ORDNER}: ${vorhanden + fertig}/${bis - von} Bilder · ${v.toFixed(2).replace('.', ',')} Bilder/s · noch etwa ${v ? Math.ceil((soll - fertig) / v / 60) : '?'} min${k ? ` · Karte ${k.last} %, ${z1(k.belegt / 1024)} GB` : ''}`);};
    async function tab(p, gut) {
      while (!abbruch) {
        const f = offen.shift(); if (f === undefined) return;
        try {await bild(p, f, pfad(f)); fertig++; gut(); uhren.push(Date.now()); if (uhren.length > 200) uhren.shift(); if (Date.now() - zuletzt > 20000 || fertig === soll) {zuletzt = Date.now(); zeigt();}}
        catch (e) {offen.unshift(f); const n = (pannen.get(f) || 0) + 1; pannen.set(f, n); if (n >= 4) abbruch = new Error(`Bild ${f} ist viermal gescheitert, zuletzt: ${e.message}`); throw e;}
      }
    }
    async function browserPlatz(platzNr) {   // ein Browser mit JE Tabs; stürzt er ab, startet er neu und übernimmt, was noch fehlt
      let schlecht = 0, b = platzNr ? null : erster, s = platzNr ? null : p1; const tabs = Math.min(JE, T - platzNr * JE);
      while (offen.length && !abbruch) {
        let fehler = null, gemacht = 0;
        try {
          b ??= await launch(); const S = [...(s ? [s] : []), ...await Promise.all(Array.from({length: tabs - (s ? 1 : 0)}, () => seite(b, adresse)))]; const b2 = b;
          await Promise.all(S.map(p => tab(p, () => gemacht++).catch(e => {fehler ??= e; return zu(b2);}))); if (fehler) throw fehler;
        } catch (e) {
          schlecht = gemacht ? 1 : schlecht + 1; sagt(`Browser ${platzNr + 1}: ${String(e.message).split('\n')[0].slice(0, 300)}${abbruch ? '' : ` – Neustart ${schlecht}`}`); if (schlecht >= 5) {sagt(`Browser ${platzNr + 1} gibt auf`); await zu(b); return;} await zu(b); b = s = null; await warte(2000 * schlecht); continue;
        }
        break;
      }
      await zu(b);
    }
    await Promise.all(Array.from({length: platz}, (_, i) => browserPlatz(i))); if (abbruch) throw abbruch;
  } else await zu(erster);
  const luecken = []; for (let f = von; f < bis; f++) if (fehlt(f)) luecken.push(f); if (luecken.length) throw new Error(`${luecken.length} Bilder fehlen (${luecken.slice(0, 8).join(', ')} …), der nächste Aufruf macht dort weiter`);
  stand(`${ORDNER}: alle Bilder da, Schnitt läuft`); const dateien = schneiden(job, dir, von, bis, zusatz), viele = Math.min(40, bis - von);
  bogen(Array.from({length: viele}, (_, i) => pfad(von + Math.floor(i * (bis - von) / viele))), path.join(AUS, `bogen_${nr}${zusatz}.jpg`), 8, 240); bogen([pfad(bis - 1), pfad(von)], path.join(AUS, `naht_${nr}${zusatz}.jpg`), 2, 540);   // Nahtstelle: letztes Bild links, erstes rechts
  fs.writeFileSync(merkF, JSON.stringify({abdruck: A, crf: CRF, dateien: dateien.map(d => path.basename(d))})); if (!E.BEHALTEN) fs.rmSync(dir, {recursive: true, force: true}); stand(`${ORDNER}: FERTIG ${dateien.map(d => path.basename(d)).join(', ')}`);
}
try {for (const [i, job] of cfg.jobs.entries()) await auftrag(job, i); process.exit(0);} catch (e) {stand(`${ORDNER}: FEHLER ${e.message}`); process.exit(1);}
