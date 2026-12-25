// Stiltest „Die Kalender-App“
//   node stiltests/urlaub_5_app.mjs                       ganzes Video (Bilder in den Arbeitsordner, dann mp4 und Standbild)
//   node stiltests/urlaub_5_app.mjs bogen <a> <b> <schritt> [spalten] [breite]   Kontaktbogen zum Prüfen
//   node stiltests/urlaub_5_app.mjs bild <t> [t2 …]        einzelne Bilder in voller Größe
import {launch} from '../kit/gpu.mjs';
import {mkdirSync, rmSync, readdirSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
const HIER = dirname(fileURLToPath(import.meta.url)), AUS = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/urlaub/urlaub_5_app', FPS = 50, STAND = 9.14;
const [, , art = 'alles', ...a] = process.argv; mkdirSync(AUS + '/pruef', {recursive: true});
const ff = q => {const r = spawnSync('ffmpeg', ['-y', '-v', 'error', ...q], {stdio: 'inherit'}); if (r.status) throw new Error('ffmpeg ' + r.status);};
const br = await launch(), t0 = Date.now();
try {
  const p = await br.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.type() === 'error' && !/404/.test(m.text())) console.log('CON', m.text().slice(0, 500));});
  await p.goto('http://localhost:8780/stiltests/urlaub_5_app.html'); await p.waitForFunction('window.ready===true', null, {timeout: 60000});
  const ENDE = await p.evaluate('T.ende');
  const bild = async (t, datei, q = 95) => {await p.evaluate(t => setT(t), t); await p.screenshot({path: datei, type: 'jpeg', quality: q});};
  if (art === 'bild') for (const t of a) {const z = `${AUS}/pruef/b_${(+t).toFixed(2)}.jpg`; await bild(+t, z); console.log(z);}
  else if (art === 'bogen') {
    const [von, bis, dt, sp = 6, breit = 330] = a.map(Number), D = `${AUS}/pruef/tmp`; rmSync(D, {recursive: true, force: true}); mkdirSync(D, {recursive: true});
    let n = 0; for (let t = von; t < bis - 1e-6; t += dt) await bild(t, `${D}/${String(n++).padStart(3, '0')}.jpg`, 92);
    const z = `${AUS}/pruef/bogen_${von}_${bis}.jpg`;
    ff(['-framerate', '1', '-i', `${D}/%03d.jpg`, '-vf', `scale=${breit}:-1:flags=lanczos,tile=${sp}x${Math.ceil(n / sp)}:padding=6:color=0x555555`, '-frames:v', '1', '-q:v', '2', z]); console.log(z, n, 'Bilder');
  } else {
    for (const f of readdirSync(AUS)) if (/^\d+\.jpg$/.test(f)) rmSync(`${AUS}/${f}`);
    const n = Math.round(ENDE * FPS); for (let i = 0; i < n; i++) await bild(i / FPS, `${AUS}/${String(i).padStart(4, '0')}.jpg`);
    console.log(n, 'Bilder', ((Date.now() - t0) / 1000).toFixed(0), 's');
    await p.evaluate(t => setT(t, 32), STAND); await p.screenshot({path: resolve(HIER, 'bilder/urlaub_5_app.png')});
    ff(['-framerate', `${FPS}`, '-i', `${AUS}/%04d.jpg`, '-vf', 'scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', resolve(HIER, 'bilder/urlaub_5_app.mp4')]);
  }
} finally {await br.close();}
console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's');
