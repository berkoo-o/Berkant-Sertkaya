// Standbild: node stiltests/urlaub_2_tresor.mjs bild [ausgabe.png] [n] [zusatz, z. B. &t=2&ohne]
// Clip:      node stiltests/urlaub_2_tresor.mjs clip [n] [ordner]   → 100 Bilder (4 s, 25/s, 720 × 1280) und stiltests/bilder/urlaub_2_tresor.mp4
import {launch} from '../kit/gpu.mjs';
import {mkdirSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const [, , art = 'bild', ...R] = process.argv, clip = art === 'clip', br = await launch(), ORT = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/urlaub/urlaub_2_tresor', t0 = Date.now(); let k = 0;
try {
  const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: clip ? 2 / 3 : 1}); p.setDefaultTimeout(240000);
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if ((m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('INFO')) && k++ < 14) console.log('CON', m.text().slice(0, 1200));});
  const [out = 'stiltests/bilder/urlaub_2_tresor.png', n = '112', zu = ''] = clip ? [] : R, nc = R[0] || '28', ziel = R[1] || ORT;
  await p.goto(`http://localhost:8780/stiltests/urlaub_2_tresor.html?n=${clip ? `${nc}&b=720&t=0` : n + zu}`); await p.waitForFunction('window.ready===true');
  if (!clip) {const ms = await p.evaluate(async t => {const a = performance.now(); await setT(t); return performance.now() - a;}, +(new URLSearchParams(zu).get('t') || 1.1)); await p.screenshot({path: out}); console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's, je Bild', (ms / 1000).toFixed(2), 's', out);}
  else {mkdirSync(ziel, {recursive: true}); const t1 = Date.now(); for (let i = 0; i < 100; i++) {await p.evaluate(t => setT(t), i / 25); await p.screenshot({path: `${ziel}/${String(i).padStart(3, '0')}.png`});} console.log('Bilder', ((Date.now() - t1) / 100000).toFixed(2), 's je Bild');}
  await br.close();
  if (clip) {execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '25', '-i', `${ziel}/%03d.png`, '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'stiltests/bilder/urlaub_2_tresor.mp4']); console.log('Clip fertig', ((Date.now() - t0) / 1000).toFixed(1), 's');}
} finally {await br.close().catch(() => {});}
