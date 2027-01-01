// Testbild: node stiltests/neuwahl_2_holz.mjs [n] [ausgabe] [zusatz]
import {launch} from '../kit/gpu.mjs';
const [, , n = '96', out = 'C:/Users/sertk/function/stiltests/bilder/neuwahl_2_holz.png', zu = ''] = process.argv, br = await launch(), p = await br.newPage({viewport: {width: 1080, height: 1920}}); let nk = 0;
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.type() === 'log' || nk++ < 8) console.log(m.type(), m.text().slice(0, 700));}); const t0 = Date.now();
await p.goto(`http://localhost:8780/stiltests/neuwahl_2_holz.html?n=${n}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000}); await p.waitForTimeout(300);
await p.screenshot({path: out}); console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's'); await br.close();
