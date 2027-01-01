// Stiltest 2 „Hundert Wähler“ (Server auf Port 8780 muss laufen)
//   node stiltests/maenner_2_menschen.mjs bild [t] [n] [ausgabe.png]     Standbild 1080 × 1920
//   node stiltests/maenner_2_menschen.mjs clip [n]                        6 Sekunden, 25 Bilder/s, 720 × 1280 → stiltests/bilder/maenner_2_menschen.mp4
//   node stiltests/maenner_2_menschen.mjs bogen <von> <bis> <schritt> [spalten] [n] [ausgabe.jpg]     Kontaktbogen zum Prüfen
import {launch} from '../kit/gpu.mjs';
import {mkdirSync, rmSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
const HIER = dirname(fileURLToPath(import.meta.url)), AUS = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/maenner45/maenner_2_menschen', FPS = 25, STAND = 5.2;
const [, , art = 'bild', ...a] = process.argv, gross = art === 'bild'; mkdirSync(AUS, {recursive: true});
const ff = q => {const s = spawnSync('ffmpeg', ['-y', '-v', 'error', ...q], {stdio: 'inherit'}); if (s.status) throw new Error('ffmpeg ' + s.status);};
const br = await launch(), t0 = Date.now(); let k = 0;
try {
  const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: gross ? 1 : 2 / 3});
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {const s = m.text(); if ((m.type() === 'error' || m.type() === 'warning' || s.startsWith('INFO')) && !/404|GPU stall/.test(s) && k++ < 12) console.log('CON', s.slice(0, 1200));});
  await p.goto(`http://localhost:8780/stiltests/maenner_2_menschen.html?b=${gross ? 1080 : 720}&n=4`); await p.waitForFunction('window.ready===true', null, {timeout: 120000}); console.log('bereit', ((Date.now() - t0) / 1000).toFixed(1), 's');
  const foto = async (t, n, datei) => {const s = Date.now(); await p.evaluate(([t, n]) => {setT(t, n); return fertig();}, [t, n]); const d = Date.now() - s; await p.screenshot(datei.endsWith('.png') ? {path: datei} : {path: datei, type: 'jpeg', quality: 96}); return d;};
  if (gross) {const z = a[2] || resolve(HIER, 'bilder/maenner_2_menschen.png'); console.log(await foto(+(a[0] || STAND), +(a[1] || 96), z), 'ms', z); console.log('Lage', JSON.stringify(await p.evaluate(() => {const {X, E, BR, P} = bahn; return {vorn: X.map((x, i) => [punkt(x - BR / 2, 0), punkt(x + BR / 2, 0)]), hinten: X.map((x, i) => punkt(x, P[i][2] * E)), kopf: punkt(X[0], 32.5 * E, 1.8), schriftUnten: punkt(0, -2.0)};})));}
  else {
    const D = `${AUS}/${art}`; rmSync(D, {recursive: true, force: true}); mkdirSync(D, {recursive: true});
    if (art === 'bogen') {const [von, bis, dt, sp = 6, n = 12] = a.slice(0, 5).map(Number), z = a[5] || `${AUS}/bogen.jpg`; let i = 0; for (let t = von; t < bis - 1e-6; t += dt) await foto(t, n, `${D}/${String(i++).padStart(4, '0')}.jpg`); ff(['-framerate', '1', '-i', `${D}/%04d.jpg`, '-vf', `scale=${Math.min(360, Math.floor(2000 / sp))}:-1:flags=lanczos,tile=${sp}x${Math.ceil(i / sp)}:padding=5:color=0x555555`, '-frames:v', '1', '-q:v', '2', z]); console.log(z, i, 'Bilder');}
    else {const n = +(a[0] || 28), m = 6 * FPS; let s = 0; for (let i = 0; i < m; i++) s += await foto(i / FPS, n, `${D}/${String(i).padStart(4, '0')}.png`); console.log(m, 'Bilder, reine Rechenzeit je Bild', (s / m).toFixed(0), 'ms, gesamt', ((Date.now() - t0) / 1000).toFixed(0), 's');
      ff(['-framerate', `${FPS}`, '-i', `${D}/%04d.png`, '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', resolve(HIER, 'bilder/maenner_2_menschen.mp4')]);}}
} finally {await br.close();}
console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's');
