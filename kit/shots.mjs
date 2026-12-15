// Mehrere Standbilder in einem Browser, mit Ausgabe von Seitenfehlern: node kit/shots.mjs <seite> <ausgabe.jpg> [weitere seite ausgabe …]
import {chromium} from 'playwright';
const a = process.argv.slice(2);
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
const p = await b.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: 1});
p.on('console', m => {if (m.type() === 'error') console.log('ERR', m.text().slice(0, 300));}); p.on('pageerror', e => console.log('PAGEERR', String(e).slice(0, 400)));
for (let i = 0; i < a.length; i += 2) {await p.goto('http://localhost:8780/' + a[i]); try {await p.waitForFunction('window.ready === true', null, {timeout: 120000});} catch (e) {console.log('timeout', a[i]);}
  await p.waitForTimeout(300); await p.screenshot({path: a[i + 1], type: 'jpeg', quality: 90}); console.log('ok', a[i + 1]);}
await b.close();
