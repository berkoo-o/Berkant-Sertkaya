// Bilder des Stiltests über kit/bilddienst.mjs (Port 8781):
//   node stiltests/feuerwerk_1_nachtflug.mjs <aus.jpg> "0.3,1.2" [n 24] [breite 360] [spalten 6] [zusatz]     Bildbogen
//   node stiltests/feuerwerk_1_nachtflug.mjs clip <aus.mp4> <von> <bis> [n 24] [fps 25] [breite 720] [zusatz]  Clip
//   node stiltests/feuerwerk_1_nachtflug.mjs png <aus.png> <t> [n 96]                                          Standbild 1080 × 1920
import path from 'node:path'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs'; import {frage} from '../zeichen3/film.mjs';
const S = 'http://localhost:8780/stiltests/feuerwerk_1_nachtflug.html', A = process.argv.slice(2); let q;
if (A[0] === 'clip') {const [, out, a, b, n = 24, fps = 25, br = 720, zu = ''] = A, z = []; for (let i = 0; i < Math.round((b - a) * fps); i++) z.push(+(+a + i / fps).toFixed(4)); q = {url: `${S}?n=${n}${zu}`, zeiten: z, fps: +fps, breite: +br, clip: true, out: path.resolve(out)};}
else if (A[0] === 'png') q = {url: `${S}?n=${A[3] || 96}${A[4] || ''}`, zeiten: [+A[2]], breite: 1080, spalten: 1, out: path.resolve(A[1])};
else {const [out, t = '0.3', n = 24, br = 360, sp = 6, zu = ''] = A; q = {url: `${S}?n=${n}${zu}`, zeiten: t.split(',').map(Number), breite: +br, spalten: +sp, out: path.resolve(out)};}
const r = await frage(q); console.log(r.log.join('\n')); process.exit(r.ok ? 0 : 1);
