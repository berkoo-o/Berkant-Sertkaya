// Textebene (Titel, Zahlen, Untertitel, Quellen) als durchsichtige PNG-Bilder, gemeinsam für alle Videos.
//   import { textebene } from '../kit/textebene.mjs'; await textebene('krieg/ov.html', ['tx', 'sub', 'src', 'cta', 'shade'], ordner, bilder, 50);
// Die Seite braucht window.ready und setT(sekunden); „ids“ sind die Elemente, an denen man erkennt, ob sich etwas geändert hat.
// Klappt eine Aufnahme nicht (auf dem Mietrechner kam „Unable to capture screenshot“), startet der Browser neu und nimmt dasselbe Bild noch einmal auf.
// Lange Videos teilen sich mehrere Browser (TEXT_TEILE=<n> legt die Zahl fest). Wird die Seite nicht fertig, bricht es nach 60 s ab und nennt die fehlenden Dateien
// (am 31.12.2026 fehlte auf dem Mietrechner schrift/, und die Textebene wartete fast zwei Stunden).
import { createRequire } from 'module'; import fs from 'fs'; import os from 'os'; const { chromium } = createRequire(import.meta.url)('playwright');
export async function textebene(seite, ids, dir, n, fps = 50, f0 = 0) {
  fs.mkdirSync(dir, { recursive: true }); n = +n; f0 = +f0;
  const K = Math.max(1, Math.min(Number(process.env.TEXT_TEILE) || Math.min(8, Math.floor(os.cpus().length / 2)), Math.ceil((n - f0) / 100)));
  const g = i => f0 + Math.round(i * (n - f0) / K);
  await Promise.all(Array.from({ length: K }, (_, i) => teil(seite, ids, dir, g(i), g(i + 1), fps))); console.log(n - f0, 'Textbilder');
}
async function teil(seite, ids, dir, von, bis, fps) {
  let b, p, last = '', lf = '';
  const auf = async () => {
    if (b) await b.close().catch(() => {});
    b = await chromium.launch({ args: ['--disable-dev-shm-usage'] }); p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); const fehlt = [];
    p.on('response', r => r.status() >= 400 && fehlt.push(`${r.status()} ${new URL(r.url()).pathname}`)); p.on('requestfailed', r => fehlt.push(new URL(r.url()).pathname)); p.on('pageerror', e => fehlt.push(e.message));
    await p.goto(`${process.env.OVBASE || 'http://localhost:8780'}/${seite}`); let uhr;
    await Promise.race([p.evaluate(() => window.ready), new Promise((_, nein) => uhr = setTimeout(() => nein(new Error(`Die Textseite wird nicht fertig. Es fehlt: ${fehlt.join(', ') || 'unbekannt'}`)), 60000))]).finally(() => clearTimeout(uhr));
  };
  try {
    await auf();
    for (let f = von; f < bis; f++) for (let versuch = 1; ; versuch++) try {
      await p.evaluate(t => setT(t), f / fps); const k = await p.evaluate(ids => ids.map(i => document.getElementById(i).outerHTML).join(), ids), o = `${dir}/o${String(f).padStart(4, '0')}.png`;
      if (k === last) fs.copyFileSync(lf, o); else { await p.screenshot({ path: o, omitBackground: true }); last = k; lf = o }
      break;
    } catch (e) {
      if (versuch >= 6) throw e;
      console.log(`  Textbild ${f} hat nicht geklappt (${String(e.message).split('\n')[0].slice(0, 90)}), Versuch ${versuch + 1} mit neuem Browser`); await new Promise(r => setTimeout(r, 1500 * versuch)); await auf().catch(() => {});
    }
  } finally { if (b) await b.close().catch(() => {}); }
}
