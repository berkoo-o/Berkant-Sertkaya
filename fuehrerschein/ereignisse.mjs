// Bewegungen, die ein Geräusch verdienen: node fuehrerschein/ereignisse.mjs → ereignisse.json [{t, was, dauer, x, szene}]
//   Liest window.EREIGNISSE aus video.html, es wird also nichts abgeschrieben: Jede Szene meldet die Zeiten, mit denen sie auch zeichnet.
//   t = Beginn in Sekunden (Szene 1 zählt vor der Naht negativ, −0,40 … 0) · x = Seite von −1 (links) bis 1 (rechts) · dauer = Länge der Bewegung
//   Wartet auf dieselbe Sperre wie film.mjs, zeichnet nichts und ist in wenigen Sekunden fertig. Hat eine Szene gerade einen Fehler, bleibt die alte Liste stehen.
import {launch} from '../kit/gpu.mjs'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const AUS = path.join(path.dirname(fileURLToPath(import.meta.url)), 'ereignisse.json'), S = path.join(os.tmpdir(), 'function_gpu_sperre'), warte = ms => new Promise(r => setTimeout(r, ms));
for (let i = 0; ; i++) {try {fs.mkdirSync(S); break;} catch {try {if (Date.now() - fs.statSync(S).mtimeMs > 420000) fs.rmdirSync(S);} catch {} if (!(i % 15)) console.log('warte auf die Grafikkarte …'); await warte(2000);}}
const frei = () => {try {fs.rmdirSync(S);} catch {}}; process.on('exit', frei); process.on('SIGINT', () => process.exit(1)); process.on('SIGTERM', () => process.exit(1));
const b = await launch(); let fehler = '', d; try {
  const p = await b.newPage({viewport: {width: 1080, height: 1920}}); p.on('pageerror', e => {fehler ||= e.message;});
  await p.goto('http://localhost:8780/fuehrerschein/video.html?n=1&ohne'); await Promise.race([p.waitForFunction('window.EREIGNISSE && window.LAENGE', null, {timeout: 60000}), (async () => {while (!fehler) await warte(200); throw new Error(fehler);})()]);
  d = await p.evaluate(() => ({l: window.LAENGE, sz: window.SZENE, e: window.EREIGNISSE}));
} catch (e) {console.log('Keine neue Liste, die Seite meldet:', fehler || e.message); process.exitCode = 1;} finally {await b.close(); frei();}
if (d) {
  const nr = t => +(Object.entries(d.sz).find(([, [a, e]]) => t >= a - 1e-6 && t < e - 1e-6)?.[0] ?? 1), r = (v, n = 3) => +(+v || 0).toFixed(n);
  const E = d.e.map(e => ({t: r(e.t), was: String(e.was), dauer: r(e.dauer), x: r(Math.max(-1, Math.min(1, e.x || 0)), 2), szene: nr(e.t), ...(e.zahl !== undefined ? {zahl: e.zahl} : {})})).sort((a, b) => a.t - b.t);
  fs.writeFileSync(AUS, '[\n' + E.map(e => '  ' + JSON.stringify(e)).join(',\n') + '\n]\n'); const z = {}; for (const e of E) (z[e.szene] ||= new Set()).add(e.was);
  console.log(E.length, 'Ereignisse, Länge', d.l, 's'); for (const [s, w] of Object.entries(z)) console.log(`  Szene ${s}:`, [...w].join(', '));
}
process.exit();
