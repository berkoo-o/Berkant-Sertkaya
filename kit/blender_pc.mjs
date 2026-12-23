// Blender-Videos auf dem PC rendern (wird von render-pc.mjs gestartet, wenn in <ordner>/render.json ein Block "blender" steht).
//   "blender": { "cwd": "konto/blender", "pattern": "f%04d.png", "procs": 2, "env": { "FPS": "50" },
//                "cmds": [["voll50.py", "8", "{OUT}", "0", "400"], …], "overlay": { "script": "konto/ov.mjs", "scene": "V" } }
//   optional "nachlauf": [["loop_einsetzen.py", "{OUT}"], …] = Python-Schritte, wenn alle Bilder da sind (z. B. Anfang des Videos in ein Filmbild einsetzen)
//   optional "filter": 3 = Zeitfilter gegen Restrauschen über 3 Nachbarbilder je Seite (kit/zeitfilter.py, Video als Schleife)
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

export default async function blenderVideo({ROOT, folder, cfg, OUT, base, fail, uploadNow}) {
  const B = cfg.blender, job = cfg.jobs[0], N = job.frames, FPS = cfg.fps, cwd = path.join(ROOT, B.cwd);
  const outs = job.audio.map(a => path.join(OUT, job.name + (a.suffix || '') + '.mp4'));
  const quellen = [...fs.readdirSync(cwd).filter(f => /\.(py|json|np[yz])$/.test(f)).map(f => path.join(cwd, f)), path.join(ROOT, folder, 'ov.html'), ...job.audio.map(a => path.join(ROOT, folder, a.file))];
  // Fingerabdruck der Quellen: ändert sich die Szene, werden alle Bilder neu gerendert
  const {createHash} = await import('node:crypto'); const h = createHash('sha1'); for (const q of quellen.filter(q => q.startsWith(cwd))) h.update(fs.readFileSync(q)); h.update(JSON.stringify(B.cmds)); if (B.nachlauf) h.update(JSON.stringify(B.nachlauf)); const szene = h.digest('hex').slice(0, 10);
  const h2 = createHash('sha1'); for (const q of quellen) h2.update(fs.readFileSync(q)); h2.update(String(B.filter || 0)); const alles = h2.digest('hex') + szene;
  const stampF = path.join(OUT, job.name + '.stamp.json'), stamp = fs.existsSync(stampF) ? JSON.parse(fs.readFileSync(stampF, 'utf8')) : {};
  if (stamp.alles === alles && outs.every(f => fs.existsSync(f))) { console.log(`✔ ${job.name} ist schon fertig gerendert (wird nicht noch einmal gerendert)`); uploadNow(outs, job.name); return outs; }
  const BI = path.join(OUT, `bilder_${szene}`), OV = path.join(OUT, 'text'); fs.mkdirSync(BI, {recursive: true});
  for (const d of fs.readdirSync(OUT)) if (d.startsWith('bilder_') && d !== path.basename(BI)) fs.rmSync(path.join(OUT, d), {recursive: true, force: true});   // Bilder einer älteren Fassung
  const name = n => path.join(BI, B.pattern.replace('%04d', String(n).padStart(4, '0')));
  const da = n => { try { return fs.statSync(name(n)).size > 5000; } catch { return false; } };
  const zahl = () => { let k = 0; for (let n = 0; n < N; n++) if (da(n)) k++; return k; };
  const frei = fs.statfsSync(OUT); const gb = frei.bavail * frei.bsize / 1e9, brauch = (N - zahl() + (B.filter ? N : 0)) * 3e-3 + 2;
  if (gb < brauch) fail(`Auf der Festplatte sind nur ${gb.toFixed(0)} GB frei, gebraucht werden etwa ${brauch.toFixed(0)} GB.`);
  const py = umgebung(fail); let gpu = grafik(ROOT, py);

  // ---- Bilder: mehrere Blender nebeneinander; fehlt danach etwas, ein zweiter Versuch einzeln und zuletzt mit dem Prozessor ----
  const logF = path.join(OUT, 'blender.log'); fs.rmSync(logF, {force: true});
  for (const [procs, g, hinweis] of [[B.procs || 2, gpu, ''], [1, gpu, 'Einige Bilder fehlen noch, zweiter Versuch …'], [1, '', 'Es fehlen noch Bilder, letzter Versuch mit dem Prozessor …']]) {
    let k0 = zahl(); if (k0 === N) break;
    if (hinweis) console.log('\n▶ ' + hinweis);
    console.log(`▶ ${job.name}: ${N - k0} von ${N} Bildern sind zu rendern. Du kannst das Fenster jederzeit schließen und später weitermachen.`);
    const offen = B.cmds.slice(), t0 = Date.now(); let tErst = 0, kErst = k0;
    const uhr = setInterval(() => { const k = zahl(); if (k > k0 && !tErst) { tErst = Date.now(); kErst = k; }
      const r = tErst && k > kErst ? (Date.now() - tErst) / (k - kErst) : 0;
      process.stdout.write(`\r  ${k}/${N} Bilder` + (r ? ` · ${(r / 1000).toFixed(1).replace('.', ',')} s je Bild · noch etwa ${minuten(r * (N - k))}` : ` · Szene wird aufgebaut (${minuten(Date.now() - t0)})`) + '        '); }, 4000);
    const log = fs.openSync(path.join(OUT, 'blender.log'), 'a');
    await Promise.all(Array.from({length: procs}, async () => { while (offen.length) { const c = offen.shift().map(x => x.replace('{OUT}', BI));
      await warte(spawn(py, c, {cwd, stdio: ['ignore', log, log], env: {...process.env, ...B.env, FUNCTION_GPU: g, PYTHONUTF8: '1', PYTHONDONTWRITEBYTECODE: '1'}})); } }));
    clearInterval(uhr); fs.closeSync(log); if (!zahl() && /KeyError|OSError|ImportError|ModuleNotFound|FileNotFound|NameError/.test(fs.readFileSync(logF, 'utf8'))) { process.stdout.write('\n'); break; }   // Fehler im Aufbau: ein zweiter Versuch hilft nicht
    process.stdout.write(`\r  ${zahl()}/${N} Bilder in ${minuten(Date.now() - t0)}                                        \n`);
  }
  if (zahl() < N) { const z = fs.readFileSync(path.join(OUT, 'blender.log'), 'utf8').split('\n').filter(l => /error|Trace/i.test(l)).slice(-5); fail(`Es fehlen ${N - zahl()} Bilder. Bitte ein Foto von diesem Fenster schicken.\n  ${z.join('\n  ')}`); }

  // ---- Nachlauf: Schritte, die alle Bilder brauchen; sie dürfen beliebig oft laufen ----
  for (const c of B.nachlauf || []) {
    console.log(`▶ Nachlauf: ${c[0]} …`); const log = fs.openSync(logF, 'a');
    const r = await warte(spawn(py, c.map(x => x.replace('{OUT}', BI)), {cwd, stdio: ['ignore', log, log], env: {...process.env, ...B.env, FUNCTION_GPU: gpu, PYTHONUTF8: '1', PYTHONDONTWRITEBYTECODE: '1'}})); fs.closeSync(log);
    if (r !== 0) { const z = fs.readFileSync(logF, 'utf8').split('\n').filter(l => /error|Trace/i.test(l)).slice(-5); fail(`Der Schritt ${c[0]} hat nicht geklappt. Bitte ein Foto von diesem Fenster schicken.\n  ${z.join('\n  ')}`); }
  }

  // ---- Zeitfilter gegen „kochendes“ Restrauschen ----
  let bilder = path.join(BI, B.pattern);
  if (B.filter) {
    if (!filterBereit(py)) console.log('  Hinweis: Der Rauschfilter ließ sich nicht laden, das Video entsteht ohne ihn.');
    else {
      const FI = path.join(OUT, 'gefiltert'), K = Math.max(1, Math.min(8, os.cpus().length - 1)), t0 = Date.now(); fs.rmSync(FI, {recursive: true, force: true}); fs.mkdirSync(FI, {recursive: true});
      console.log('▶ Entferne das Restrauschen …'); const uhr = setInterval(() => process.stdout.write(`\r  ${fs.readdirSync(FI).length}/${N} Bilder        `), 3000), flog = fs.openSync(path.join(OUT, 'filter.log'), 'w');
      const r = await Promise.all(Array.from({length: K}, (_, i) => warte(spawn(py, [path.join(ROOT, 'kit', 'zeitfilter.py'), bilder, path.join(FI, B.pattern), String(N), String(B.filter), String(Math.round(i * N / K)), String(Math.round((i + 1) * N / K)), '--schleife'], {stdio: ['ignore', flog, flog], env: {...process.env, PYTHONUTF8: '1'}}))));
      clearInterval(uhr); fs.closeSync(flog); const da2 = fs.readdirSync(FI).length; process.stdout.write(`\r  ${da2}/${N} Bilder in ${minuten(Date.now() - t0)}        \n`);
      if (r.some(c => c !== 0) || da2 < N) console.log('  Hinweis: Der Rauschfilter ist nicht durchgelaufen, das Video entsteht ohne ihn.'); else bilder = path.join(FI, B.pattern);
    }
  }

  // ---- Textebene (Untertitel, Titel, Quellen) und Zusammensetzen ----
  console.log('▶ Schreibe die Textebene …'); fs.rmSync(OV, {recursive: true, force: true});
  if (await warte(spawn(process.execPath, [path.join(ROOT, B.overlay.script), ...(B.overlay.scene ? [B.overlay.scene] : []), OV, String(N), String(FPS)], {cwd: ROOT, stdio: 'inherit', env: {...process.env, OVBASE: base}})) !== 0) fail('Die Textebene hat nicht geklappt.');
  console.log('▶ Setze das Video zusammen …');
  for (const [i, a] of job.audio.entries()) {
    const r = await warte(spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-framerate', String(FPS), '-i', bilder, '-framerate', String(FPS), '-i', path.join(OV, 'o%04d.png'), '-i', path.join(ROOT, folder, a.file),
      '-filter_complex', '[0]scale=1080:1920:flags=lanczos,setsar=1[a];[a][1]overlay=0:0:format=auto,format=yuv420p[v]', '-map', '[v]', '-map', '2:a', '-frames:v', String(N), '-t', (N / FPS).toFixed(4), '-c:v', 'libx264', '-preset', 'slow', '-crf', String(cfg.crf || 16),
      '-profile:v', 'high', '-level', '4.2', '-r', String(FPS), '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', outs[i]], {stdio: 'inherit'}));
    if (r !== 0) fail('Das Zusammensetzen hat nicht geklappt.');
  }
  fs.writeFileSync(stampF, JSON.stringify({alles, frames: N, at: new Date().toISOString()})); fs.rmSync(OV, {recursive: true, force: true}); fs.rmSync(path.join(OUT, 'gefiltert'), {recursive: true, force: true});
  console.log(`✔ ${job.name} fertig`); uploadNow(outs, job.name); return outs;
}
