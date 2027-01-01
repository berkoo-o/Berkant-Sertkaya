// Textebene der Stiltests als durchsichtige PNG-Bilder: node nichtwaehlen/ov_stiltest.mjs <stil> <ordner> <bilder> [fps]
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const [stil, dir, n, fps = 25] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto(`${process.env.OVBASE || 'http://localhost:8780'}/nichtwaehlen/ov_stiltest.html?s=${stil}`); await p.evaluate(() => window.ready);
let last = '', lf = '';
for (let f = 0; f < +n; f++) { await p.evaluate(t => setT(t), f / fps); const k = await p.evaluate(() => ['tx', 'sub', 'src', 'shade'].map(i => document.getElementById(i).outerHTML).join()), o = `${dir}/o${String(f).padStart(4, '0')}.png`;
  if (k === last) fs.copyFileSync(lf, o); else { await p.screenshot({ path: o, omitBackground: true }); last = k; lf = o } }
await b.close(); console.log(n, 'Textbilder');
