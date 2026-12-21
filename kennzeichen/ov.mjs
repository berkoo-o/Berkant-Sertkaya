// Textebene als durchsichtige PNG-Bilder: node kennzeichen/ov.mjs <A|B|C> <ordner> <bilder> [fps]
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const [c, dir, n, fps = 30] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto(`http://localhost:8780/kennzeichen/ov.html?c=${c}`); await p.evaluate(() => window.ready);
let last = '', lf = '';
for (let f = 0; f < +n; f++) { await p.evaluate(t => setT(t), f / fps); const k = await p.evaluate(() => document.getElementById('tx').innerHTML + document.getElementById('sub').outerHTML), o = `${dir}/o${String(f).padStart(4, '0')}.png`;
  if (k === last) fs.copyFileSync(lf, o); else { await p.screenshot({ path: o, omitBackground: true }); last = k; lf = o } }
await b.close(); console.log(c, n, 'Textbilder');
