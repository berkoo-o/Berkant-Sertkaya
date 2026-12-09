// Mehrere Standbilder einer Video-Seite in einem Durchgang: node kit/multi.mjs "<ordner>/<seite>.html" <ausgabeordner> <t1,t2,…> [prüfschritt]
// Nutzt window.renderFrame (30 fps) und optional window.CHECK(schritt), dessen Ergebnis als JSON ausgegeben wird.
import {chromium} from 'playwright';
const [,, page, out, ts, chk] = process.argv;
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
const p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.type() === 'error' || m.type() === 'warning') console.log('CON', m.text().slice(0, 300));});
await p.goto('http://localhost:8780/' + page);
await p.waitForFunction('window.ready===true', null, {timeout: 300000});
for (const t of (ts || '').split(',').filter(Boolean)) {
  await p.evaluate(t => window.renderFrame(Math.round((+t + 0.15) * 30)), t);
  await p.screenshot({path: `${out}/t${String(t).replace('.', '_')}.jpg`, type: 'jpeg', quality: 88});}
if (chk) console.log(await p.evaluate(s => JSON.stringify(window.CHECK(+s)), chk));
await b.close();
