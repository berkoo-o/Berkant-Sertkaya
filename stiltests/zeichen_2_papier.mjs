// Testbild: node stiltests/zeichen_2_papier.mjs <aus.png> [n] [zusatz, z. B. "&cam=x,y,z,az,ho,breite,abstand,blende&ohne"]
import {launch} from '../kit/gpu.mjs';
const [, , out, n = '96', zu = ''] = process.argv, b = await launch(), p = await b.newPage({viewport: {width: 1080, height: 1920}}); let k = 0;
p.on('pageerror', e => console.log('ERR', e.message, (e.stack || '').split('\n')[1])); p.on('console', m => {if (['error', 'warning'].includes(m.type()) && k++ < 12) console.log('CON', m.text().slice(0, 400));}); const t0 = Date.now();
await p.goto(`http://localhost:8780/stiltests/zeichen_2_papier.html?n=${n}${zu}`); try {await p.waitForFunction('window.ready===true', null, {timeout: 120000}); await p.screenshot({path: out}); console.log(await p.evaluate(() => JSON.stringify(window.INFO)), ((Date.now() - t0) / 1000).toFixed(1) + ' s');} catch (e) {console.log('FEHLT', e.message.slice(0, 200));} await b.close();
