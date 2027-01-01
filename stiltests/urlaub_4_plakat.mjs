// Stiltest „Schweizer Plakat“ rendern. Ganzes Video: node stiltests/urlaub_4_plakat.mjs
// Kontaktbogen: node stiltests/urlaub_4_plakat.mjs bogen <von> <bis> <schritt> <ausgabe.jpg> [spalten] [teilzeiten]   Einzelbild: … bild <t> <ausgabe.png>
import {launch} from '../kit/gpu.mjs'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs';
const DIR = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/urlaub/urlaub_4_plakat', AUS = 'C:/Users/sertk/function/stiltests/bilder/urlaub_4_plakat', FPS = 50, STARK = 3.6;
const [, , art = 'video', ...a] = process.argv, br = await launch(), p = await br.newPage({viewport: {width: 1080, height: 1920}}), t0 = Date.now(); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() === 'error' && console.log('CON', m.text()));
const ff = (...x) => {const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', ...x], {stdio: 'inherit'}); if (r.status) throw new Error('ffmpeg');};
try {
  const n = art === 'video' ? 32 : art === 'bogen' ? a[5] || 8 : 16;
  await p.goto(`http://localhost:8780/stiltests/urlaub_4_plakat.html?n=${n}`); await p.waitForFunction('window.ready===true', null, {timeout: 60000});
  const bild = async (t, pfad) => {await p.evaluate(x => window.setT(x), t); await p.screenshot(pfad.endsWith('png') ? {path: pfad} : {path: pfad, type: 'jpeg', quality: 95});};
  if (art === 'bild') for (let i = 0; i < a.length; i += 2) await bild(+a[i], a[i + 1]);
  else if (art === 'bogen') {const [von, bis, st, out, sp = 6] = a, d = DIR + '/bogen'; fs.rmSync(d, {recursive: true, force: true}); fs.mkdirSync(d, {recursive: true}); let i = 0; for (let t = +von; t <= +bis + 1e-6; t += +st) await bild(t, `${d}/${String(i++).padStart(4, '0')}.jpg`);
    ff('-framerate', '1', '-i', d + '/%04d.jpg', '-vf', `scale=${sp > 6 ? 240 : 320}:-2,tile=${sp}x${Math.ceil(i / sp)}:padding=6:color=0x777777`, '-frames:v', '1', '-q:v', '3', out);}
  else {const d = DIR + '/bilder'; fs.rmSync(d, {recursive: true, force: true}); fs.mkdirSync(d, {recursive: true}); const ende = await p.evaluate('window.Z.ende'), m = Math.round(ende * FPS); for (let i = 0; i < m; i++) await bild(i / FPS, `${d}/${String(i).padStart(5, '0')}.jpg`);
    ff('-framerate', String(FPS), '-i', d + '/%05d.jpg', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', '-an', AUS + '.mp4'); await bild(STARK, AUS + '.png'); console.log(m, 'Bilder');}
  console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's', JSON.stringify(await p.evaluate('window.GL')));
} finally {await br.close();}
