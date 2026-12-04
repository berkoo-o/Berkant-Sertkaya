// Prüf-Render in der Cloud: Bilder einer Knete-Seite in ein Video (nur zur Kontrolle, das fertige Video rendert der PC)
// usage: node kit/preview.mjs <seite> out.mp4 [tabs] [von] [bis]   (STEP=2: nur jedes zweite Bild, für schnelle Testversionen; FINAL=1: verlustfreie PNG-Bilder und x264 slow CRF 14 wie render-pc.mjs, für einen Cloud-Render des fertigen Videos;
//   FPS=45: andere Bildrate, Bild k zeigt die Zeit k/FPS, von/bis zählen dann in diesen Bildern; REUSE=<ordner>: mit FINAL schon vorhandene Bilder <ordner>/<k>.png übernehmen statt sie neu zu rendern)
import {chromium} from 'playwright';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {existsSync, readFileSync} from 'node:fs';
const [, , page, out, tabsA, fromA, toA] = process.argv;
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
const tabs = +(tabsA || 3);
const pages = await Promise.all(Array.from({length: tabs}, async () => {const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.log('ERR', e.message)); await p.goto('http://localhost:8780/' + page + ''); await p.waitForFunction('window.ready===true', null, {timeout: 600000}); return p;}));
const FPS = +(process.env.FPS || 30), REUSE = process.env.REUSE; const N = Math.round(await pages[0].evaluate(() => window.TOTAL) * FPS / 30); const F0 = +(fromA || 0), F1 = Math.min(N, +(toA || N)); const STEP = +(process.env.STEP || 1); const n = Math.ceil((F1 - F0) / STEP);   // STEP=2: every second frame (test version at 15 fps, shown at 30 fps)
const FINAL = !!process.env.FINAL;
const enc = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS / STEP), '-c:v', FINAL ? 'png' : 'mjpeg', '-i', '-', '-r', String(FPS), '-c:v', 'libx264', '-preset', process.env.LOSSLESS ? 'ultrafast' : FINAL ? 'slow' : 'veryfast', ...(process.env.LOSSLESS ? ['-qp', '0'] : ['-crf', FINAL ? '14' : '16', '-profile:v', 'high', '-level', '4.2']), '-pix_fmt', 'yuv420p', out], {stdio: ['pipe', 'inherit', 'inherit']});
const done = new Promise(r => enc.on('close', r)); const ready = new Map(); let next = 0, flushing = false, reused = 0; const t0 = Date.now(); let last = 0;
async function flush() {if (flushing) return; flushing = true; while (ready.has(next)) {const buf = ready.get(next); ready.delete(next); next++; if (!enc.stdin.write(buf)) await once(enc.stdin, 'drain');
  if (Date.now() - last > 60000) {last = Date.now(); console.log(`${next}/${n} · ${(next / ((Date.now() - t0) / 1000)).toFixed(2)} fps`);}} flushing = false;}
await Promise.all(pages.map(async (p, w) => {for (let i = w; i < n; i += tabs) {while (i - next > 24) await new Promise(r => setTimeout(r, 10));
  const fi = F0 + i * STEP, old = FINAL && REUSE && `${REUSE}/${fi}.png`; if (old && existsSync(old)) {ready.set(i, readFileSync(old)); reused++; flush(); continue;}
  await p.evaluate(f => window.renderFrame(f), fi * 30 / FPS); ready.set(i, await p.screenshot(FINAL ? {type: 'png', timeout: 300000} : {type: 'jpeg', quality: 92, timeout: 300000})); flush();}}));
while (next < n) {await flush(); await new Promise(r => setTimeout(r, 10));}
enc.stdin.end(); await done; await b.close(); console.log(`fertig: ${n} Bilder (${reused} übernommen) in ${((Date.now() - t0) / 60000).toFixed(1)} min`);
