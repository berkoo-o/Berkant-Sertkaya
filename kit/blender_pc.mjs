// Blender-Videos auf dem PC rendern (wird von render-pc.mjs gestartet, wenn in <ordner>/render.json ein Block "blender" steht).
//   "blender": { "cwd": "konto/blender", "pattern": "f%04d.png", "procs": 2, "env": { "FPS": "50" },
//                "cmds": [["voll50.py", "8", "{OUT}", "0", "400"], …], "overlay": { "script": "konto/ov.mjs", "scene": "V" } }
//   optional "nachlauf": [["loop_einsetzen.py", "{OUT}"], …] = Python-Schritte, wenn alle Bilder da sind (z. B. Anfang des Videos in ein Filmbild einsetzen)
//   optional "stark": {"breite": 1080, "spp": 32, "procs": 3} = Einstellungen für einen gemieteten Rechner (kit/mietrechner.sh setzt FUNCTION_STARK=1;
//   FUNCTION_BREITE, FUNCTION_SPP und FUNCTION_PROCS überschreiben alles; gilt für Aufrufe mit „anim <breite> <abtastungen>“;
//   "je": {"U": 64} = andere Zahl von Abtastungen für einzelne Szenen). FUNCTION_NUR=S1,U rendert nur die Bilder dieser Szenen und hört dann auf.
//   optional "gleich": {neuer Abdruck: alter Abdruck} = von Hand geprüft: Bilder der alten Fassung gelten weiter; "neu": {neuer Abdruck: [[793, 853]]} = bis auf diese
//   optional "filter": 3 = Zeitfilter gegen Restrauschen über 3 Nachbarbilder je Seite (kit/zeitfilter.py, Video als Schleife)
// Ändert sich später etwas, werden nur die Abschnitte neu gerendert, deren Szene sich wirklich geändert hat (Fingerabdruck je Eintrag in
// "cmds": das Skript, alles, was es importiert, und die Datendateien, die darin vorkommen; die beiden Zahlen nach "{OUT}" sind erstes Bild und Endbild).
// Ein Nachlauf, der Bilder überschreibt, legt die ungeänderten Bilder in {OUT}/roh ab.
// Ablauf: Python 3.13 suchen → eigene Umgebung mit bpy (Blender als Python-Modul) anlegen → Grafikkarte testen → Bilder rendern
// (vorhandene werden übersprungen, ein Abbruch kostet also nichts) → Textebene → Zusammensetzen mit Ton.
import {spawn, spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const WIN = process.platform === 'win32';
const BPY = '5.3.1';
const minuten = ms => ms < 60000 ? `${Math.round(ms / 1000)} s` : ms < 5400000 ? `${Math.round(ms / 60000)} min` : `${(ms / 3600000).toFixed(1).replace('.', ',')} h`;
const warte = p => new Promise(ok => { p.on('error', () => ok(1)); p.on('close', c => ok(c ?? 1)); });

function findePython(fail) {
  if (process.env.FUNCTION_PYTHON) return [process.env.FUNCTION_PYTHON];
  const L = process.env.LOCALAPPDATA || '';
  const kand = WIN ? [[path.join(L, 'Programs', 'Python', 'Python313', 'python.exe')], ['py', '-3.13'], ['python']] : [['python3.13'], ['python3']];
  for (const [c, ...a] of kand) {
    const r = spawnSync(c, [...a, '-c', 'import sys; print("%d.%d" % sys.version_info[:2])'], {encoding: 'utf8'});
    if (r.status === 0 && r.stdout.trim() === '3.13') return [c, ...a];
  }
  fail('Python 3.13 fehlt. Bitte in PowerShell eingeben: winget install --id Python.Python.3.13 -e');
}

function umgebung(fail) {   // eigene Python-Umgebung außerhalb des Projekts
  if (process.env.FUNCTION_VENV_PY) return process.env.FUNCTION_VENV_PY;
  const dir = path.join(WIN ? process.env.LOCALAPPDATA : path.join(os.homedir(), '.cache'), 'function-blender');
  const py = path.join(dir, WIN ? 'Scripts/python.exe' : 'bin/python');
  const ok = () => fs.existsSync(py) && spawnSync(py, ['-c', `import bpy, numpy, scipy, PIL; assert bpy.app.version_string.startswith("${BPY}")`], {stdio: 'ignore'}).status === 0;
  if (ok()) return py;
  console.log('▶ Richte Blender fürs Rendern ein (nur beim ersten Mal, einige hundert MB) …');
  const [c, ...a] = findePython(fail);
  if (!fs.existsSync(py) && spawnSync(c, [...a, '-m', 'venv', dir], {stdio: 'inherit'}).status !== 0) fail('Die Python-Umgebung konnte nicht angelegt werden.');
  if (spawnSync(py, ['-m', 'pip', 'install', '--disable-pip-version-check', `bpy==${BPY}`, 'numpy', 'scipy', 'pillow'], {stdio: 'inherit'}).status !== 0 || !ok())
    fail('Blender konnte nicht eingerichtet werden. Bitte ein Foto von diesem Fenster schicken.');
  return py;
}

function filterBereit(py) {   // OpenCV für den Zeitfilter
  const ok = () => spawnSync(py, ['-c', 'import cv2, numpy'], {stdio: 'ignore'}).status === 0;
  if (ok()) return true;
  console.log('▶ Lade den Rauschfilter (nur beim ersten Mal) …');
  spawnSync(py, ['-m', 'pip', 'install', '--disable-pip-version-check', '-q', 'opencv-python-headless'], {stdio: 'inherit'}); return ok();
}

function grafik(ROOT, py) {   // schnellste Karte, die wirklich ein richtiges Bild liefert
  if (process.env.FUNCTION_GPU !== undefined) return process.env.FUNCTION_GPU;
  console.log('▶ Teste die Grafikkarte (beim ersten Mal bis zu ein paar Minuten) …');
  for (const typ of ['OPTIX', 'CUDA']) {
    const r = spawnSync(py, [path.join(ROOT, 'kit', 'gpu_test.py'), typ], {encoding: 'utf8', timeout: 900000, env: {...process.env, PYTHONUTF8: '1'}});
    const z = (r.stdout || '').split('\n').find(l => l.startsWith('GPU-OK'));
    if (z) { console.log(`  ${z.slice(7).trim()} (${typ})`); return typ; }
  }
  console.log('  Hinweis: Die Grafikkarte läuft nicht mit Blender, es rechnet der Prozessor. Das klappt, dauert aber deutlich länger.');
  return '';
}

// Fingerabdruck je Abschnitt: [{ziel: Unterordner, von, bis, abdruck, frueher}]; „frueher“ ist der Abdruck nach der alten, zu weiten Regel
// (sie hielt auch Zeilen wie „from_pydata(V, [], F“ für einen Import von F.py), damit Bilder aus älteren Läufen gültig bleiben
function abschnitte(cwd, cmds, env, createHash) {
  const sha = x => createHash('sha1').update(x).digest('hex'), g = spawnSync('git', ['ls-files', '-z', '--', '.'], {cwd, encoding: 'utf8', maxBuffer: 1e8});
  const dateien = [...new Set([...fs.readdirSync(cwd).filter(f => /\.(py|json|np[yz])$/.test(f)), ...(g.status === 0 ? g.stdout.split('\0') : [])])].filter(f => f && !/\.md$/i.test(f) && fs.existsSync(path.join(cwd, f))).sort();
  const text = {}, hash = {}; for (const f of dateien) { const b = fs.readFileSync(path.join(cwd, f)); hash[f] = sha(b); if (f.endsWith('.py')) text[f] = b.toString('utf8'); }
  const module = Object.keys(text), daten = dateien.filter(f => !(f in text)).map(f => ({f, kopf: f.split('/')[0].replace(/\.\w+$/, '')}));
  for (const d of daten) d.fremd = !module.some(m => text[m].includes(d.kopf));   // nirgends genannt: zählt zur Sicherheit für alle Abschnitte
  const streng = n => new RegExp(String.raw`(?:^|[;:])\s*(?:from\s+${n}\s+import\b|import\s+(?:[\w.]+(?:\s+as\s+\w+)?\s*,\s*)*${n}\b)`, 'm'), weit = n => new RegExp(`(?:import|from)[^\\n]*\\b${n}\\b`);
  return cmds.map(c => {
    const i = c.findIndex(x => x.startsWith('{OUT}')), von = +c[i + 1], bis = +c[i + 2], ok = i > 0 && Number.isInteger(von) && Number.isInteger(bis);
    const druck = muster => {
      const da = new Set(c.flatMap(a => [a, a + '.py']).filter(f => f in text)), offen = [...da];
      while (offen.length) { const t = text[offen.pop()]; for (const m of module) if (!da.has(m) && muster(m.slice(0, -3).split('/').pop()).test(t)) { da.add(m); offen.push(m); } }
      const nutzt = [...da, ...daten.filter(d => d.fremd || [...da].some(m => text[m].includes(d.kopf))).map(d => d.f)].sort();
      return sha(JSON.stringify([c.filter((_, k) => !ok || (k !== i + 1 && k !== i + 2)), env || {}, nutzt.map(f => [f, hash[f]])]));
    };
    return {ziel: i > 0 ? c[i].slice(5).replace(/^[\\/]/, '') : '', von: ok ? von : -1, bis: ok ? bis : -1, abdruck: druck(streng), frueher: druck(weit)};
  });
}

function staerke(B) {   // Bildgröße, Abtastungen und Zahl der Blender für diesen Rechner
  const S = process.env.FUNCTION_STARK ? B.stark || {} : {}, b = +process.env.FUNCTION_BREITE || S.breite, s = +process.env.FUNCTION_SPP || S.spp, p = +process.env.FUNCTION_PROCS || S.procs;
  const um = c => { const i = c.indexOf('anim'); if (i < 0) return c; const n = c.slice(), k = !process.env.FUNCTION_SPP && Object.keys(S.je || {}).find(k => c.slice(0, i).includes(k)), sp = k ? S.je[k] : s; if (b) n[i + 1] = String(b); if (sp) n[i + 2] = String(sp); return n; };
  return {...B, procs: p || B.procs, cmds: B.cmds.map(um), nachlauf: B.nachlauf && B.nachlauf.map(um)};
}

export default async function blenderVideo({ROOT, folder, cfg, OUT, base, fail, uploadNow}) {
  const B = staerke(cfg.blender), job = cfg.jobs[0], N = job.frames, FPS = cfg.fps, cwd = path.join(ROOT, B.cwd);
  const outs = job.audio.map(a => path.join(OUT, job.name + (a.suffix || '') + '.mp4'));
  const quellen = [...fs.readdirSync(cwd).filter(f => /\.(py|json|np[yz])$/.test(f)).map(f => path.join(cwd, f)), path.join(ROOT, folder, 'ov.html'), ...job.audio.map(a => path.join(ROOT, folder, a.file))].filter(f => !process.env.FUNCTION_NUR || fs.existsSync(f));   // für einzelne Szenen darf der Ton noch fehlen
  // Fingerabdruck der Quellen: ändert sich die Szene, werden alle Bilder neu gerendert
  const {createHash} = await import('node:crypto'); const h = createHash('sha1'); for (const q of quellen.filter(q => q.startsWith(cwd))) h.update(fs.readFileSync(q)); h.update(JSON.stringify(B.cmds)); if (B.nachlauf) h.update(JSON.stringify(B.nachlauf)); const szene = h.digest('hex').slice(0, 10);
  const h2 = createHash('sha1'); for (const q of quellen) h2.update(fs.readFileSync(q)); h2.update(String(B.filter || 0)); const alles = h2.digest('hex') + szene;
  const stampF = path.join(OUT, job.name + '.stamp.json'), stamp = fs.existsSync(stampF) ? JSON.parse(fs.readFileSync(stampF, 'utf8')) : {};
  const teile = abschnitte(cwd, B.cmds, B.env, createHash), kurz = k => createHash('sha1').update(JSON.stringify(teile.map(t => ({ziel: t.ziel, von: t.von, bis: t.bis, abdruck: t[k]})))).digest('hex'), teileH = kurz('abdruck');
  if (stamp.alles === alles && (!stamp.teile || stamp.teile === teileH || stamp.teile === kurz('frueher')) && outs.every(f => fs.existsSync(f))) { console.log(`✔ ${job.name} ist schon fertig gerendert (wird nicht noch einmal gerendert)`); uploadNow(outs, job.name); return outs; }
  const BI = path.join(OUT, `bilder_${szene}`), OV = path.join(OUT, 'text');
  try {   // geänderte Fassung: Bilder der unveränderten Szenen übernehmen, nur die anderen neu rendern
    const mit = d => fs.existsSync(path.join(d, 'szenen.json')), alt = fs.existsSync(BI) ? (mit(BI) ? BI : null)
      : fs.readdirSync(OUT).filter(d => d.startsWith('bilder_')).map(d => path.join(OUT, d)).filter(mit).sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs)[0];
    if (alt) {
      const war = new Map(); for (const a of JSON.parse(fs.readFileSync(path.join(alt, 'szenen.json'), 'utf8'))) for (let n = a.von; n < a.bis; n++) war.set(`${a.ziel}/${n}`, a.abdruck);
      let weg = 0, bleibt = 0;
      for (const t of teile) for (let n = t.von; n < t.bis; n++) {
        const d = B.pattern.replace('%04d', String(n).padStart(4, '0')), f = path.join(alt, t.ziel, d), w = war.get(`${t.ziel}/${n}`), neu = ((B.neu || {})[t.abdruck] || []).some(([a, b]) => n >= a && n < b);   // „gleich“ in render.json: geprüfte Zuordnung neuer Abdruck → alter Abdruck; „neu“: nur diese Bilder [von, bis) haben sich dabei geändert
        const gleich = w && ([t.abdruck, t.frueher].includes(w) || ((B.gleich || {})[t.abdruck] === w && !neu)); if (!fs.existsSync(f)) continue;
        if (gleich) bleibt++; else { fs.rmSync(f, {force: true}); if (!t.ziel) fs.rmSync(path.join(alt, 'roh', d), {force: true}); weg++; }
      }
      if (alt !== BI) fs.renameSync(alt, BI); if (weg) console.log(`▶ Neue Fassung: ${weg} Bilder gehören zu geänderten Szenen und werden neu gerendert, ${bleibt} bleiben, wie sie sind.`);
    }
  } catch (e) { console.log(`  Hinweis: Die Bilder der vorigen Fassung ließen sich nicht übernehmen (${e.message}).`); }
  fs.mkdirSync(BI, {recursive: true}); fs.writeFileSync(path.join(BI, 'szenen.json'), JSON.stringify(teile));
  for (const d of fs.readdirSync(OUT)) if (d.startsWith('bilder_') && d !== path.basename(BI)) fs.rmSync(path.join(OUT, d), {recursive: true, force: true});   // Bilder einer älteren Fassung
  const name = n => path.join(BI, B.pattern.replace('%04d', String(n).padStart(4, '0')));
  const da = n => { try { return fs.statSync(name(n)).size > 5000; } catch { return false; } };
  const ganz = f => { try { const d = fs.openSync(f, 'r'), g = fs.fstatSync(d).size, b = Buffer.alloc(8); if (g > 5000) fs.readSync(d, b, 0, 8, g - 8); fs.closeSync(d); return g > 5000 && b.toString('latin1', 0, 4) === 'IEND'; } catch { return false; } };
  const halbe = () => { for (const o of new Set(teile.map(t => t.ziel))) { const v = path.join(BI, o); for (const f of fs.existsSync(v) ? fs.readdirSync(v) : []) if (/\.png$/.test(f) && !ganz(path.join(v, f))) { fs.rmSync(path.join(v, f), {force: true}); console.log(`  ${f} war nur halb geschrieben und wird neu gerendert.`); } } };   // nach einem harten Abbruch
  const nur = (process.env.FUNCTION_NUR || '').split(',').filter(Boolean), dran = nur.length ? B.cmds.filter(c => c.some(a => nur.includes(a))) : B.cmds;
  const fremd = nur.filter(x => !B.cmds.some(c => c.includes(x))); if (fremd.length) fail(`Diese Szenen gibt es in render.json nicht: ${fremd.join(', ')}`);
  const soll = nur.length ? teile.filter((t, i) => !t.ziel && dran.includes(B.cmds[i])).flatMap(t => Array.from({length: t.bis - t.von}, (_, i) => t.von + i)) : Array.from({length: N}, (_, i) => i), M = soll.length;
  const zahl = () => soll.reduce((k, n) => k + da(n), 0);
  const frei = fs.statfsSync(OUT); const gb = frei.bavail * frei.bsize / 1e9, brauch = (M - zahl() + (B.filter ? N : 0)) * 3e-3 + 2;
  if (gb < brauch) fail(`Auf der Festplatte sind nur ${gb.toFixed(0)} GB frei, gebraucht werden etwa ${brauch.toFixed(0)} GB.`);
  const py = umgebung(fail); let gpu = grafik(ROOT, py);

  // ---- Bilder: mehrere Blender nebeneinander; fehlt danach etwas, ein zweiter Versuch einzeln und zuletzt mit dem Prozessor ----
  const logF = path.join(OUT, 'blender.log'); fs.rmSync(logF, {force: true});
  // stürzt Blender mitten in einem Abschnitt ab, geht es dort sofort weiter: erst an derselben Stelle, dann vom anderen Ende her (ZURUECK=1 in run.py), damit ein einzelnes Bild nicht den Rest aufhält
  const lueckeIn = c => { const t = teile[B.cmds.indexOf(c)]; if (!t) return 0; let k = 0; for (let n = t.von; n < t.bis; n++) { try { k += fs.statSync(path.join(BI, t.ziel, B.pattern.replace('%04d', String(n).padStart(4, '0')))).size <= 5000; } catch { k++; } } return k; };
  for (const [procs, g, hinweis] of [[B.procs || 2, gpu, ''], [1, gpu, 'Einige Bilder fehlen noch, zweiter Versuch …'], ...(gpu === 'OPTIX' ? [[1, 'CUDA', 'Es fehlen noch Bilder, nächster Versuch mit CUDA statt OptiX …']] : []), [1, '', 'Es fehlen noch Bilder, letzter Versuch mit dem Prozessor …']]) {
    halbe(); let k0 = zahl(); if (k0 === M) break;
    if (!g && gpu && process.env.FUNCTION_NUR_GPU && M - k0 > 60) break;   // auf dem gemieteten Rechner nur für einzelne Bilder auf den Prozessor ausweichen
    if (hinweis) console.log('\n▶ ' + hinweis);
    console.log(`▶ ${job.name}: ${M - k0} von ${M} Bildern${nur.length ? ` (nur ${nur.join(', ')})` : ''} sind zu rendern. Du kannst das Fenster jederzeit schließen und später weitermachen.`);
    const offen = dran.slice(), t0 = Date.now(); let tErst = 0, kErst = k0;
    const uhr = setInterval(() => { const k = zahl(); if (k > k0 && !tErst) { tErst = Date.now(); kErst = k; }
      const r = tErst && k > kErst ? (Date.now() - tErst) / (k - kErst) : 0;
      process.stdout.write(`\r  ${k}/${M} Bilder` + (r ? ` · ${(r / 1000).toFixed(1).replace('.', ',')} s je Bild · noch etwa ${minuten(r * (M - k))}` : ` · Szene wird aufgebaut (${minuten(Date.now() - t0)})`) + '        '); }, 4000);
    const log = fs.openSync(path.join(OUT, 'blender.log'), 'a');
    await Promise.all(Array.from({length: procs}, async () => { while (offen.length) { const c0 = offen.shift(), c = c0.map(x => x.replace('{OUT}', BI)); let still = 0, vor = lueckeIn(c0); if (!vor && teile[B.cmds.indexOf(c0)]?.von >= 0) continue;   // dieser Abschnitt ist schon vollständig
      for (let v = 0; v < 12; v++) {
        const code = await warte(spawn(py, c, {cwd, stdio: ['ignore', log, log], env: {...process.env, ...B.env, FUNCTION_GPU: g, ...(v % 2 ? {ZURUECK: '1'} : {}), PYTHONUTF8: '1', PYTHONDONTWRITEBYTECODE: '1'}})), jetzt = lueckeIn(c0);
        if (!code && !jetzt) break; still = jetzt < vor ? 0 : still + 1; vor = jetzt; if (jetzt) fs.writeSync(log, `ABBRUCH ${c[1]} ${c.slice(-2).join('-')}: Ende mit ${code}, es fehlen ${jetzt}\n`); if (!jetzt || still > 1) break;
      } } }));
    clearInterval(uhr); fs.closeSync(log); if (!zahl() && /KeyError|OSError|ImportError|ModuleNotFound|FileNotFound|NameError/.test(fs.readFileSync(logF, 'utf8'))) { process.stdout.write('\n'); break; }   // Fehler im Aufbau: ein zweiter Versuch hilft nicht
    process.stdout.write(`\r  ${zahl()}/${M} Bilder in ${minuten(Date.now() - t0)}                                        \n`);
  }
  if (zahl() < M) { const z = fs.readFileSync(path.join(OUT, 'blender.log'), 'utf8').split('\n').filter(l => /error|Trace/i.test(l)).slice(-5); fail(`Es fehlen ${M - zahl()} Bilder. Bitte ein Foto von diesem Fenster schicken.\n  ${z.join('\n  ')}`); }

  if (nur.length) { console.log(`✔ ${nur.join(', ')}: alle ${M} Bilder sind da`); return []; }

  // ---- Nachlauf: Schritte, die alle Bilder brauchen; sie dürfen beliebig oft laufen ----
  for (const c of B.nachlauf || []) {
    console.log(`▶ Nachlauf: ${c[0]} …`); const log = fs.openSync(logF, 'a');
    const r = await warte(spawn(py, c.map(x => x.replace('{OUT}', BI)), {cwd, stdio: ['ignore', log, log], env: {...process.env, ...B.env, FUNCTION_GPU: gpu, PYTHONUTF8: '1', PYTHONDONTWRITEBYTECODE: '1'}})); fs.closeSync(log);
    if (r !== 0) { const z = fs.readFileSync(logF, 'utf8').split('\n').filter(l => /error|Trace/i.test(l)).slice(-5); fail(`Der Schritt ${c[0]} hat nicht geklappt. Bitte ein Foto von diesem Fenster schicken.\n  ${z.join('\n  ')}`); }
  }

  // ---- Textebene (Untertitel, Titel, Quellen), vor dem langen Filter: klappt sie nicht, fällt es sofort auf ----
  console.log('▶ Schreibe die Textebene …'); fs.rmSync(OV, {recursive: true, force: true});
  if (await warte(spawn(process.execPath, [path.join(ROOT, B.overlay.script), ...(B.overlay.scene ? [B.overlay.scene] : []), OV, String(N), String(FPS)], {cwd: ROOT, stdio: 'inherit', env: {...process.env, OVBASE: base}})) !== 0) fail('Die Textebene hat nicht geklappt.');

  // ---- Zeitfilter gegen „kochendes“ Restrauschen ----
  let bilder = path.join(BI, B.pattern); const ohne = was => process.env.FUNCTION_STARK ? fail(`Der Rauschfilter ${was}, siehe filter.log.`) : console.log(`  Hinweis: Der Rauschfilter ${was}, das Video entsteht ohne ihn.`);   // auf dem gemieteten Rechner lieber abbrechen und wiederholen
  if (B.filter) {
    if (!filterBereit(py)) ohne('ließ sich nicht laden');
    else {
      const FI = path.join(OUT, 'gefiltert'), FS = path.join(OUT, 'filter.json'), K = Math.max(1, Math.min(16, Number(process.env.FAEDEN) || Math.min(8, os.cpus().length - 1))), t0 = Date.now(), h3 = createHash('sha1').update(String(B.filter)); for (let n = 0; n < N; n++) h3.update(`,${fs.statSync(name(n)).size}`);
      const zeichen = h3.digest('hex'), schon = fs.existsSync(FI) && fs.existsSync(FS) && fs.readFileSync(FS, 'utf8') === zeichen && fs.readdirSync(FI).length === N;   // Abbruch nach dem Filter: seine Bilder gelten weiter, solange sich kein gerendertes Bild geändert hat
      if (schon) { console.log('▶ Das Restrauschen ist schon entfernt'); bilder = path.join(FI, B.pattern); }
      else {
      fs.rmSync(FS, {force: true}); fs.rmSync(FI, {recursive: true, force: true}); fs.mkdirSync(FI, {recursive: true});
      console.log('▶ Entferne das Restrauschen …'); const uhr = setInterval(() => process.stdout.write(`\r  ${fs.readdirSync(FI).length}/${N} Bilder        `), 3000), flog = fs.openSync(path.join(OUT, 'filter.log'), 'w');
      const r = await Promise.all(Array.from({length: K}, (_, i) => warte(spawn(py, [path.join(ROOT, 'kit', 'zeitfilter.py'), bilder, path.join(FI, B.pattern), String(N), String(B.filter), String(Math.round(i * N / K)), String(Math.round((i + 1) * N / K)), '--schleife'], {stdio: ['ignore', flog, flog], env: {...process.env, PYTHONUTF8: '1'}}))));
      clearInterval(uhr); fs.closeSync(flog); const da2 = fs.readdirSync(FI).length; process.stdout.write(`\r  ${da2}/${N} Bilder in ${minuten(Date.now() - t0)}        \n`);
      if (r.some(c => c !== 0) || da2 < N) ohne('ist nicht durchgelaufen'); else { bilder = path.join(FI, B.pattern); fs.writeFileSync(FS, zeichen); }
      }
    }
  }

  // ---- Zusammensetzen ----
  console.log('▶ Setze das Video zusammen …');
  for (const [i, a] of job.audio.entries()) {
    // Das Bild wird nur einmal kodiert, jede weitere Fassung bekommt nur einen anderen Ton
    const r = i ? await warte(spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-i', outs[0], '-i', path.join(ROOT, folder, a.file), '-map', '0:v', '-map', '1:a', '-t', (N / FPS).toFixed(4), '-c:v', 'copy', '-c:a', 'aac', '-aac_tns', '0', '-b:a', '320k', '-movflags', '+faststart', outs[i]], {stdio: 'inherit'}))
      : await warte(spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-framerate', String(FPS), '-i', bilder, '-framerate', String(FPS), '-i', path.join(OV, 'o%04d.png'), '-i', path.join(ROOT, folder, a.file),
      '-filter_complex', '[0]scale=1080:1920:flags=lanczos,setsar=1[a];[a][1]overlay=0:0:format=auto,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]', '-map', '[v]', '-map', '2:a', '-frames:v', String(N), '-t', (N / FPS).toFixed(4), '-c:v', 'libx264', '-preset', 'slow', '-crf', String(cfg.crf || 16),
      '-profile:v', 'high', '-level', '4.2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-r', String(FPS), '-c:a', 'aac', '-aac_tns', '0', '-b:a', '320k', '-movflags', '+faststart', outs[i]], {stdio: 'inherit'}));
    if (r !== 0) fail('Das Zusammensetzen hat nicht geklappt.');
  }
  fs.writeFileSync(stampF, JSON.stringify({alles, teile: teileH, frames: N, at: new Date().toISOString()})); fs.rmSync(OV, {recursive: true, force: true}); fs.rmSync(path.join(OUT, 'gefiltert'), {recursive: true, force: true}); fs.rmSync(path.join(OUT, 'filter.json'), {force: true});
  console.log(`✔ ${job.name} fertig`); uploadNow(outs, job.name); return outs;
}
