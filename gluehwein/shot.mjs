// Standbild eines Stiltests: node shot.mjs "<query>" out.png   (Server Port 8780 im Hauptordner)
import {chromium} from 'playwright';
const [,, query, out] = process.argv;
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
const p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.type() === 'error' || m.text().startsWith('LOG')) console.log('CON', m.text());});
await p.goto('http://localhost:8780/gluehwein/stiltest.html?' + query);
await p.waitForFunction('window.ready===true', null, {timeout: 300000});
await p.screenshot({path: out, type: out.endsWith('.jpg') ? 'jpeg' : 'png', quality: out.endsWith('.jpg') ? 90 : undefined});
await b.close();
