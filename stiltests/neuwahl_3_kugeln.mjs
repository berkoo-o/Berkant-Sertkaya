// node stiltests/neuwahl_3_kugeln.mjs [ausgabe.png] [n Teilbilder] [zusatz, z. B. "&ohne&cam=…"]
import {launch} from '../kit/gpu.mjs';
const [, , out = 'stiltests/bilder/neuwahl_3_kugeln.png', n = '96', zu = ''] = process.argv, br = await launch(), p = await br.newPage({viewport: {width: 1080, height: 1920}}); let k = 0;
p.on('pageerror', e => console.log('ERR', e.stack.slice(0, 900))); p.on('console', m => {if (k++ < 30) console.log(m.type(), m.text().slice(0, 700));}); const t0 = Date.now();
try {await p.goto(`http://localhost:8780/stiltests/neuwahl_3_kugeln.html?n=${n}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000}); console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's'); await p.screenshot({path: out});} finally {await br.close();}
