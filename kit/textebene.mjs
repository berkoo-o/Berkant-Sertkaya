// Textebene (Titel, Zahlen, Untertitel, Quellen) als durchsichtige PNG-Bilder, gemeinsam für alle Videos.
//   import { textebene } from '../kit/textebene.mjs'; await textebene('krieg/ov.html', ['tx', 'sub', 'src', 'cta', 'shade'], ordner, bilder, 50);
// Die Seite braucht window.ready und setT(sekunden); „ids“ sind die Elemente, an denen man erkennt, ob sich etwas geändert hat.
// Klappt eine Aufnahme nicht (auf dem Mietrechner kam „Unable to capture screenshot“), startet der Browser neu und nimmt dasselbe Bild noch einmal auf.
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
export async function textebene(seite, ids, dir, n, fps = 50, f0 = 0) {
  fs.mkdirSync(dir, { recursive: true }); let b, p, last = '', lf = '';
  const auf = async () => {
    if (b) await b.close().catch(() => {});
    b = await chromium.launch({ args: ['--disable-dev-shm-usage'] }); p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto(`${process.env.OVBASE || 'http://localhost:8780'}/${seite}`); await p.evaluate(() => window.ready);
  };
  await auf();
  for (let f = +f0; f < +n; f++) for (let versuch = 1; ; versuch++) try {
    await p.evaluate(t => setT(t), f / fps); const k = await p.evaluate(ids => ids.map(i => document.getElementById(i).outerHTML).join(), ids), o = `${dir}/o${String(f).padStart(4, '0')}.png`;
    if (k === last) fs.copyFileSync(lf, o); else { await p.screenshot({ path: o, omitBackground: true }); last = k; lf = o }
    break;
  } catch (e) {
    if (versuch >= 6) throw e;
    console.log(`  Textbild ${f} hat nicht geklappt (${String(e.message).split('\n')[0].slice(0, 90)}), Versuch ${versuch + 1} mit neuem Browser`); await new Promise(r => setTimeout(r, 1500 * versuch)); await auf().catch(() => {});
  }
  await b.close(); console.log(n - f0, 'Textbilder');
}
