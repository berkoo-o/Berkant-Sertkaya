// Standbild: node stiltests/urlaub_3_ermittler.mjs [ausgabe.png] [n] [zusatz, z. B. &ohne&t=2.4]
// Clip:      node stiltests/urlaub_3_ermittler.mjs clip [ordner] [n]   → 4 s, 25 Bilder/s, 720 × 1280, danach ffmpeg
import {launch} from '../kit/gpu.mjs';
import {mkdirSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
const [, , ziel = 'stiltests/bilder/urlaub_3_ermittler.png', b = '', c = ''] = process.argv, clip = ziel === 'clip', ordner = b || 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/urlaub/urlaub_3_ermittler', n = clip ? c || '32' : b || '128', BILDER = 100, FPS = 25;
const br = await launch(); let k = 0; const t0 = Date.now(), sek = () => ((Date.now() - t0) / 1000).toFixed(1);
try {const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: clip ? 2 / 3 : 1}); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if ((m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('INFO')) && k++ < 14) console.log('CON', m.text().slice(0, 1200));});
  await p.goto(`http://localhost:8780/stiltests/urlaub_3_ermittler.html?n=${n}${clip ? '&t=0' : '&z=8&dt=0.004' + c}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000});
  if (!clip) await p.screenshot({path: ziel}); else {mkdirSync(ordner, {recursive: true}); let s = 0; for (let i = 0; i < BILDER; i++) {s += await p.evaluate(t => window.setT(t), i / FPS); await p.screenshot({path: `${ordner}/b_${String(i).padStart(4, '0')}.png`});} console.log('Rechenzeit je Bild', (s / BILDER).toFixed(2), 's bei', n, 'Teilbildern');}
  console.log('fertig', sek(), 's');} finally {await br.close();}
if (clip) {const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', `${FPS}`, '-i', `${ordner}/b_%04d.png`, '-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'stiltests/bilder/urlaub_3_ermittler.mp4'], {stdio: 'inherit'}); console.log('ffmpeg', r.status, sek(), 's');}
