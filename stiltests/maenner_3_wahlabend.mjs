// Stiltest „Wahlabend als 2D-Motion“ (Was wäre, wenn nur Männer ab 45 gewählt hätten?)
//   node stiltests/maenner_3_wahlabend.mjs bild [t]             Standbild in voller Größe → bilder/maenner_3_wahlabend.png
//   node stiltests/maenner_3_wahlabend.mjs clip                 6 Sekunden, 50 Bilder/s → bilder/maenner_3_wahlabend.mp4
//   node stiltests/maenner_3_wahlabend.mjs probe <t> [t2 …]     einzelne Bilder in den Arbeitsordner
//   node stiltests/maenner_3_wahlabend.mjs bogen <a> <b> <schritt> [spalten] [breite]   Kontaktbogen
//   node stiltests/maenner_3_wahlabend.mjs figuren              die acht Personen-Symbole groß
import {launch} from '../kit/gpu.mjs';
import {mkdirSync, rmSync, readdirSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
const HIER = dirname(fileURLToPath(import.meta.url)), AUS = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/maenner45/maenner_3_wahlabend', NAME = 'maenner_3_wahlabend', FPS = 50, DAUER = 6, STAND = 5;
const [, , art = 'bild', ...a] = process.argv; mkdirSync(AUS + '/pruef', {recursive: true});
const ff = q => {const r = spawnSync('ffmpeg', ['-y', '-v', 'error', ...q], {stdio: 'inherit'}); if (r.status) throw new Error('ffmpeg ' + r.status);};
const br = await launch(), t0 = Date.now();
try {
  const p = await br.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (['error', 'warning'].includes(m.type()) && !/404|GPU stall/.test(m.text())) console.log('CON', m.text().slice(0, 500));});
  await p.goto(`http://localhost:8780/stiltests/${NAME}.html${art === 'figuren' ? '?figuren' : ''}`); await p.waitForFunction('window.ready===true', null, {timeout: 60000});
  const bild = async (t, datei, n) => {await p.evaluate(([t, n]) => setT(t, n), [t, n]); await p.screenshot(datei.endsWith('png') ? {path: datei} : {path: datei, type: 'jpeg', quality: 96});};
  if (art === 'bild') await bild(+(a[0] || STAND), resolve(HIER, `bilder/${NAME}.png`), 16);
  else if (art === 'figuren') {await p.screenshot({path: `${AUS}/pruef/figuren.png`}); console.log(`${AUS}/pruef/figuren.png`);}
  else if (art === 'probe') for (const t of a) {const z = `${AUS}/pruef/p_${(+t).toFixed(2)}.png`; await bild(+t, z); console.log(z);}
  else if (art === 'bogen') {
    const [von, bis, dt, sp = 6, breit = 330] = a.map(Number), D = `${AUS}/pruef/tmp`; rmSync(D, {recursive: true, force: true}); mkdirSync(D, {recursive: true});
    let n = 0; for (let t = von; t < bis - 1e-6; t += dt) await bild(t, `${D}/${String(n++).padStart(3, '0')}.jpg`);
    const z = `${AUS}/pruef/bogen_${von}_${bis}.jpg`; ff(['-framerate', '1', '-i', `${D}/%03d.jpg`, '-vf', `scale=${breit}:-1:flags=lanczos,tile=${sp}x${Math.ceil(n / sp)}:padding=6:color=0x555555`, '-frames:v', '1', '-q:v', '2', z]); console.log(z, n, 'Bilder');
  } else if (art === 'clip') {
    for (const f of readdirSync(AUS)) if (/^\d+\.jpg$/.test(f)) rmSync(`${AUS}/${f}`);
    const n = DAUER * FPS; for (let i = 0; i < n; i++) await bild(i / FPS, `${AUS}/${String(i).padStart(4, '0')}.jpg`);
    console.log(n, 'Bilder', ((Date.now() - t0) / 1000).toFixed(0), 's,', ((Date.now() - t0) / n / 1000).toFixed(2), 's je Bild');
    ff(['-framerate', `${FPS}`, '-i', `${AUS}/%04d.jpg`, '-vf', 'scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', resolve(HIER, `bilder/${NAME}.mp4`)]);
  }
} finally {await br.close();}
console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's');
