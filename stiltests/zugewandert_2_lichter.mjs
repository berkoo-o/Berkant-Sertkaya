// Testbild: node stiltests/zugewandert_2_lichter.mjs [ausgabe.png] [teilbilder] [zusatz, z. B. "&ohne"]
import {launch} from '../kit/gpu.mjs';
const [, , out = 'stiltests/bilder/zugewandert_2_lichter.png', n = '112', zu = ''] = process.argv, br = await launch(), p = await br.newPage({viewport: {width: 1080, height: 1920}}); let nk = 0;
p.on('pageerror', e => console.log('ERR', e.stack)); p.on('console', m => {if (m.type() !== 'debug' && nk++ < 14) console.log('CON', m.text().slice(0, 900));}); const t0 = Date.now();
try {await p.goto(`http://localhost:8780/stiltests/zugewandert_2_lichter.html?n=${n}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 150000}); await p.screenshot({path: out}); console.log('fertig in', ((Date.now() - t0) / 1000).toFixed(1), 's');} finally {await br.close();}
