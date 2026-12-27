// Bilder und Clip über den laufenden Bilddienst (Port 8781), kein eigener Browser.
//   node stiltests/feuerwerk_3_zeitlupe.mjs bogen <aus.jpg> "0,1,2" [n 24] [breite 360] [spalten 5] [zusatz]
//   node stiltests/feuerwerk_3_zeitlupe.mjs clip <aus.mp4> [n 24] [breite 720] [von 0] [bis 4] [zusatz]
//   node stiltests/feuerwerk_3_zeitlupe.mjs bild <aus.png> [t] [n 96]
import http from 'node:http'; import path from 'node:path'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs';
const [, , art, out, ...a] = process.argv, SEITE = 'http://localhost:8780/stiltests/feuerwerk_3_zeitlupe.html';
const frage = q => new Promise((ja, nein) => {const r = http.request({host: '127.0.0.1', port: 8781, method: 'POST', timeout: 1800000}, m => {let s = ''; m.on('data', d => s += d); m.on('end', () => ja(JSON.parse(s)));}); r.on('error', nein); r.end(JSON.stringify(q));});
let r; if (art === 'bogen') {const [t = '0', n = '24', b = '360', sp = '5', zu = ''] = a, z = t.includes(':') ? (() => {const [v, e, s] = t.split(':').map(Number), l = []; for (let x = v; x < e - 1e-6; x += s) l.push(+x.toFixed(3)); return l;})() : t.split(',').map(Number); r = await frage({url: `${SEITE}?n=${n}${zu}`, zeiten: z, breite: +b, spalten: +sp, out: path.resolve(out)});}
if (art === 'clip') {const [n = '24', b = '720', von = '0', bis = '4', zu = ''] = a, z = []; for (let i = 0; i < Math.round((+bis - +von) * 25); i++) z.push(+(+von + i / 25).toFixed(4)); r = await frage({url: `${SEITE}?n=${n}${zu}`, zeiten: z, fps: 25, breite: +b, clip: true, out: path.resolve(out)});}
if (art === 'bild') {const [t = '1.6', n = '96'] = a, j = path.resolve(out).replace(/\.png$/, '_roh.jpg'); r = await frage({url: `${SEITE}?n=${n}`, zeiten: [+t], breite: 1080, spalten: 1, out: j}); if (r.ok) {spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', j, '-frames:v', '1', '-update', '1', path.resolve(out)]); fs.unlinkSync(j);}}
console.log(r.log.join('\n')); process.exit(r.ok ? 0 : 1);
