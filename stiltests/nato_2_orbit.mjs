// Standbild:   node stiltests/nato_2_orbit.mjs bild [ausgabe.png] [t] [teilbilder] [zusatz, z. B. "&ohne"]   (mehrere Zeiten: 0,1.2,3 → ausgabe_<t>.png)
// Clip 7,5 s:  node stiltests/nato_2_orbit.mjs clip [ausgabe.mp4] [teilbilder]   → 720 × 1280, 25 Bilder/s, ein Browser
import {launch} from '../kit/gpu.mjs';
import {mkdirSync, rmSync, statSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const [, , was = 'bild', aus = `stiltests/bilder/nato_2_orbit.${was === 'clip' ? 'mp4' : 'png'}`, a = '', b = '', zu = ''] = process.argv, clip = was === 'clip', FPS = 25, DAUER = 7.5, ORD = 'C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/nato/nato_2_orbit';
const br = await launch(), t0 = Date.now();
try {
  const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: clip ? 2 / 3 : 1}); let k = 0; p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if ((['error', 'warning'].includes(m.type()) || m.text().startsWith('INFO')) && k++ < 24) console.log('CON', m.text().slice(0, 1500));});
  const zeiten = clip ? [0] : (a || '1.25').split(',').map(Number), n = clip ? a || '28' : b || '64';
  await p.goto(`http://localhost:8780/stiltests/nato_2_orbit.html?n=${n}&t=${zeiten[0]}${clip ? '&w=720' : ''}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000});
  const foto = path => p.screenshot({path, type: 'png'});
  if (!clip) for (const t of zeiten) {await p.evaluate(t => new Promise(f => {window.setT(t); requestAnimationFrame(() => requestAnimationFrame(f));}), t); await foto(zeiten.length > 1 ? aus.replace(/\.png$/, `_${t}.png`) : aus);}
  else {rmSync(ORD, {recursive: true, force: true}); mkdirSync(ORD, {recursive: true}); const N = Math.ceil(FPS * DAUER), t1 = Date.now(); for (let i = 0; i < N; i++) {await p.evaluate(t => new Promise(f => {window.setT(t); requestAnimationFrame(() => requestAnimationFrame(f));}), i / FPS); await foto(`${ORD}/f_${String(i).padStart(4, '0')}.png`); if (i % 25 === 0) console.log('Bild', i, ((Date.now() - t1) / (i + 1)).toFixed(0), 'ms je Bild');}
    console.log('je Bild', ((Date.now() - t1) / N).toFixed(0), 'ms'); execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', `${ORD}/f_%04d.png`, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', aus]); console.log('MB', (statSync(aus).size / 1e6).toFixed(1));}
  console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's', aus);
} finally { await br.close(); }
