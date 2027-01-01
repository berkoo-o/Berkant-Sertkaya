// Stiltest 6 „Das Jahres-Panorama“ rendern.
//   node stiltests/urlaub_6_panorama.mjs                             → alle Bilder, dann bilder/urlaub_6_panorama.mp4 (stumm) und .png
//   node stiltests/urlaub_6_panorama.mjs bilder <ordner> 0 .1 .2 …   → einzelne Bilder als JPEG
import {launch} from '../kit/gpu.mjs';
import {mkdirSync, rmSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const HIER = 'C:/Users/sertk/function/stiltests', TMP = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/urlaub/urlaub_6_panorama', BR = 50, STARK = 5.95;
const [, , art, ord, ...zeit] = process.argv, einzeln = art === 'bilder', ziel = einzeln ? ord : TMP;
if (!einzeln) rmSync(TMP, {recursive: true, force: true});
mkdirSync(ziel, {recursive: true});
const b = await launch(), t0 = Date.now(); let k = 0;
try {
  const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.log('FEHLER', e.message)); p.on('console', m => {if (k++ < 12 && m.type() !== 'info') console.log('KONSOLE', m.text().slice(0, 600));});
  await p.goto('http://localhost:8780/stiltests/urlaub_6_panorama.html'); await p.waitForFunction('window.ready===true', null, {timeout: 60000}); console.log('bereit', ((Date.now() - t0) / 1000).toFixed(1), 's');
  const liste = einzeln ? zeit.map(Number) : Array.from({length: Math.round(await p.evaluate('window.ENDE') * BR)}, (_, i) => i / BR);
  for (let i = 0; i < liste.length; i++) {
    const n = await p.evaluate(t => window.setT(t), liste[i]);
    await p.screenshot({path: `${ziel}/${einzeln ? 't' + liste[i].toFixed(2) : String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 95});
    if (!einzeln && i % 50 === 0) console.log(i, 'Teilbilder', n, ((Date.now() - t0) / 1000).toFixed(0), 's');
  }
  if (!einzeln) {await p.evaluate(t => window.setT(t), STARK); await p.screenshot({path: `${HIER}/bilder/urlaub_6_panorama.png`});}
} finally {await b.close();}
if (!einzeln) execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', BR, '-i', `${TMP}/%04d.jpg`, '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'slow', '-crf', 16, '-pix_fmt', 'yuv420p',
  '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', '-an', `${HIER}/bilder/urlaub_6_panorama.mp4`].map(String));
console.log('fertig', ((Date.now() - t0) / 1000).toFixed(0), 's');
