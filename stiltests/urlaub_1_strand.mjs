// Standbild: node stiltests/urlaub_1_strand.mjs [ausgabe.png] [n] [zusatz, z. B. &t=1.2&ohne]
// Clip 4 s:  node stiltests/urlaub_1_strand.mjs clip <bilderordner> [n] [zusatz]   (danach ffmpeg, siehe unten)
import {launch} from '../kit/gpu.mjs'; import {mkdirSync} from 'node:fs'; import {execFileSync} from 'node:child_process';
const clip = process.argv[2] === 'clip', A = process.argv.slice(clip ? 3 : 2), out = A[0] || 'stiltests/bilder/urlaub_1_strand.png', n = A[1] || (clip ? '28' : '112'), zu = A[2] || '';
const br = await launch(), p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: clip ? 2 / 3 : 1}); let k = 0; const t0 = Date.now();
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if ((m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('INFO')) && k++ < 14) console.log('CON', m.text().slice(0, 1500));});
try {await p.goto(`http://localhost:8780/stiltests/urlaub_1_strand.html?n=${n}${clip ? '&breit=720' : ''}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000});
  if (!clip) await p.screenshot({path: out});
  else {mkdirSync(out, {recursive: true}); for (let i = 0; i < 100; i++) {await p.evaluate(t => window.setT(t), i / 25); await p.screenshot({path: `${out}/${String(i).padStart(4, '0')}.png`});}
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '25', '-i', `${out}/%04d.png`, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'stiltests/bilder/urlaub_1_strand.mp4']);}
  console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's', out);} finally {await br.close();}
