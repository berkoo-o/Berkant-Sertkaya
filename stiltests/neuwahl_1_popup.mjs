// Standbild: node stiltests/neuwahl_1_popup.mjs [ausgabe.png] [n Teilbilder] [zusatz, z. B. "&ohne&w=.6"]
import {launch} from '../kit/gpu.mjs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const hier = path.dirname(fileURLToPath(import.meta.url)), [, , out = path.join(hier, 'bilder/neuwahl_1_popup.png'), n = '112', zu = ''] = process.argv, br = await launch(), t0 = Date.now(); let k = 0;
try {const p = await br.newPage({viewport: {width: 1080, height: 1920}}); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.type() !== 'debug' && k++ < 20) console.log(m.type(), m.text().slice(0, 500));});
  await p.goto(`http://localhost:8780/stiltests/neuwahl_1_popup.html?n=${n}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 120000}); console.log('Sekunden', ((Date.now() - t0) / 1000).toFixed(1), await p.evaluate(() => JSON.stringify(window.PRUEF))); await p.screenshot({path: out});} finally {await br.close();}
