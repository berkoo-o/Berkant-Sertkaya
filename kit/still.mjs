// Standbild einer Seite: node kit/still.mjs "<ordner>/<seite>.html?…" <ausgabe.jpg>  (Server: bash kit/server.sh, wartet auf window.ready)
import {chromium} from 'playwright';
const [,, page, out] = process.argv;
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
const p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.type() === 'error' || m.type() === 'warning') console.log('CON', m.text().slice(0, 200));});
await p.goto('http://localhost:8780/' + page);
await p.waitForFunction('window.ready===true', null, {timeout: 300000});
await p.screenshot({path: out, type: 'jpeg', quality: 90});
await b.close();
