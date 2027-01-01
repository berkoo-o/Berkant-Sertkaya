// Standbild: node stiltests/zugewandert_6_garderobe.mjs [ausgabe.png] [n] [zusatz, z. B. &ohne]
import {launch} from '../kit/gpu.mjs';
const [, , out = 'stiltests/bilder/zugewandert_6_garderobe.png', n = '112', zu = ''] = process.argv, br = await launch(), p = await br.newPage({viewport: {width: 1080, height: 1920}}); let k = 0; const t0 = Date.now();
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if ((m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('INFO')) && k++ < 14) console.log('CON', m.text().slice(0, 900));});
try {await p.goto(`http://localhost:8780/stiltests/zugewandert_6_garderobe.html?n=${n}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 240000}); await p.screenshot({path: out}); console.log('fertig', ((Date.now() - t0) / 1000).toFixed(1), 's', out);} finally {await br.close();}
