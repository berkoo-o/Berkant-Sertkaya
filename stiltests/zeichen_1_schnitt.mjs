// Testbild rendern: node stiltests/zeichen_1_schnitt.mjs [ausgabe.png] [n] [zusatz, z. B. &ohne&cam=...]
import {launch} from '../kit/gpu.mjs';
const [, , out = 'stiltests/bilder/zeichen_1_schnitt.png', n = '128', zu = ''] = process.argv, br = await launch(), p = await br.newPage({viewport: {width: 1080, height: 1920}}); let k = 0;
p.on('pageerror', e => console.log('ERR', e.message, (e.stack || '').split('\n')[1] || '')); p.on('console', m => {if ((m.type() === 'error' || m.type() === 'warning') && k++ < 8) console.log('CON', m.text().slice(0, 700)); else if (m.type() === 'log') console.log(m.text());});
await p.goto(`http://localhost:8780/stiltests/zeichen_1_schnitt.html?n=${n}${zu}`); await p.waitForFunction('window.ready===true', null, {timeout: 60000}).catch(() => {console.log('nicht bereit');});
await p.screenshot({path: out}); await br.close();
