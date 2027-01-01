// Stiltest „32 Fahnen im Morgenlicht“
//   node stiltests/nato_1_fahnen.mjs bild [aus.png] [t=1.9] [n=96] [zusatz]     Standbild 1080 × 1920
//   node stiltests/nato_1_fahnen.mjs probe [ordner] [t,t,t] [n=16] [zusatz]     mehrere Zeitpunkte, ein Browser
//   node stiltests/nato_1_fahnen.mjs clip [aus.mp4] [n=28]                      7,5 s, 25 Bilder/s, 720 × 1280
// Vorher einmal: node stiltests/nato_1_fahnen_stoff.mjs (rechnet den Fahnenstoff nach nato_1_fahnen_stoff.bin)
import {mkdirSync} from 'node:fs'; import {spawnSync} from 'node:child_process'; import {launch} from '../kit/gpu.mjs';
const TMP = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/nato/nato_1_fahnen', [, , art = 'bild', a1, a2, a3, zu = ''] = process.argv, t0 = Date.now(), s = () => ((Date.now() - t0) / 1000).toFixed(1) + ' s'; mkdirSync(TMP, {recursive: true});
const br = await launch(); let k = 0;
try {
  const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: art === 'clip' ? 2 / 3 : 1}); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if ((m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('INFO')) && k++ < 12) console.log('CON', m.text().slice(0, 1500));});
  const n = art === 'bild' ? a3 || '96' : art === 'probe' ? a3 || '16' : a2 || '28', t = art === 'bild' ? a2 || '1.9' : '0';
  await p.goto(`http://localhost:8780/stiltests/nato_1_fahnen.html?n=${n}&t=${t}&k=${art === 'clip' ? '0.6666667' : art === 'probe' ? '0.5' : '1'}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000}); console.log('bereit', s());
  if (art === 'bild') await p.screenshot({path: a1 || 'stiltests/bilder/nato_1_fahnen.png'});
  else if (art === 'probe') for (const x of a2.split(',')) {await p.evaluate(t => {window.setT(t);}, +x); await p.screenshot({path: `${a1 || TMP}/probe_${(+x).toFixed(2)}.jpg`, type: 'jpeg', quality: 92});}
  else {const D = 7.5, FPS = 25, z = Math.round(D * FPS), t1 = Date.now(); for (let i = 0; i < z; i++) {await p.evaluate(t => {window.setT(t);}, i / FPS); await p.screenshot({path: `${TMP}/${String(i).padStart(4, '0')}.png`}); if (i % 40 === 0) console.log(i, s());} console.log('je Bild', ((Date.now() - t1) / z / 1000).toFixed(2), 's');
    const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-framerate', '25', '-i', `${TMP}/%04d.png`, '-vf', 'scale=720:1280:out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', a1 || 'stiltests/bilder/nato_1_fahnen.mp4'], {stdio: 'inherit'}); if (r.status) throw new Error('ffmpeg');}
  console.log('fertig', s());
} finally {await br.close();}
