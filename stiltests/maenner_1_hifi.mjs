// Stiltest Männer 1 „Die HiFi-Anlage“
//   node stiltests/maenner_1_hifi.mjs bild [t] [n] [ausgabe] [zusatz]   Standbild in voller Größe (Voreinstellung: bilder/maenner_1_hifi.png)
//   node stiltests/maenner_1_hifi.mjs clip [n]                         Clip, 6 s, 25 Bilder/s, 720 × 1280, dazu Kontaktbogen im Arbeitsordner
//   node stiltests/maenner_1_hifi.mjs bogen t1,t2,… [n] [zusatz]        einzelne Zeitpunkte nebeneinander zum Prüfen
import {launch} from '../kit/gpu.mjs';
import {mkdirSync, rmSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
const HIER = dirname(fileURLToPath(import.meta.url)), AUS = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/maenner45/maenner_1_hifi', FPS = 25, DAUER = 6, [, , art = 'bild', ...a] = process.argv;
mkdirSync(AUS, {recursive: true}); const ff = q => {const r = spawnSync('ffmpeg', ['-y', '-v', 'error', ...q], {stdio: 'inherit'}); if (r.status) throw new Error('ffmpeg ' + r.status);};
const br = await launch(), t0 = Date.now();
try {
  const klein = art !== 'bild', p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: klein ? 2 / 3 : 1}); let k = 0;
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if ((m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('INFO')) && !/404/.test(m.text()) && k++ < 12) console.log('CON', m.text().slice(0, 1200));});
  const auf = async q => {await p.goto(`http://localhost:8780/stiltests/maenner_1_hifi.html?${q}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000});};
  if (art === 'bild') {const [t = 5, n = 112, ziel = resolve(HIER, 'bilder/maenner_1_hifi.png'), zu = ''] = a; await auf(`t=${t}&n=${n}${zu}`); await p.screenshot({path: ziel}); console.log(ziel);}
  else if (art === 'bogen') {const T = a[0].split(','), n = +(a[1] || 16); await auf(`b=720&n=2${a[2] || ''}`); rmSync(`${AUS}/bg`, {recursive: true, force: true}); mkdirSync(`${AUS}/bg`, {recursive: true}); let i = 0; for (const t of T) {await p.evaluate(([t, n]) => setT(t, n, .02), [+t, n]); await p.screenshot({path: `${AUS}/bg/${String(i++).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 92});}
    const s = Math.min(6, T.length); ff(['-framerate', '1', '-i', `${AUS}/bg/%03d.jpg`, '-vf', `scale=330:-1:flags=lanczos,tile=${s}x${Math.ceil(T.length / s)}:padding=6:color=0x555555`, '-frames:v', '1', '-q:v', '2', `${AUS}/bogen.jpg`]); console.log(`${AUS}/bogen.jpg`);}
  else {const n = +(a[0] || 28); await auf('b=720&n=2'); rmSync(`${AUS}/f`, {recursive: true, force: true}); mkdirSync(`${AUS}/f`, {recursive: true}); let ms = 0; const Z = FPS * DAUER;
    for (let i = 0; i < Z; i++) {ms += await p.evaluate(([t, n]) => setT(t, n, .02), [i / FPS, n]); await p.screenshot({path: `${AUS}/f/${String(i).padStart(4, '0')}.png`});} console.log('Rechenzeit je Bild', (ms / Z).toFixed(0), 'ms');
    ff(['-framerate', `${FPS}`, '-i', `${AUS}/f/%04d.png`, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', resolve(HIER, 'bilder/maenner_1_hifi.mp4')]);
    ff(['-i', resolve(HIER, 'bilder/maenner_1_hifi.mp4'), '-vf', 'fps=4,scale=300:-1:flags=lanczos,tile=8x3:padding=6:color=0x555555', '-frames:v', '1', '-q:v', '2', `${AUS}/kontakt.jpg`]); console.log(`${AUS}/kontakt.jpg`);}
} finally {await br.close();}
console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's');
