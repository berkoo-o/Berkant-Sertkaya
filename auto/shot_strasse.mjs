// Testbilder der Straße: node auto/shot_strasse.mjs <ordner> <looks, z. B. 1,2,3> <views, z. B. 0,1,2,3,4,5>   (Server Port 8780 im Hauptordner)
import {chromium} from 'playwright';
const [,, dir = '.', ss = '1,2,3', vs = '0,1,2,3,4,5'] = process.argv;
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
for (const s of ss.split(',')) {const p = await b.newPage({viewport: {width: 1080, height: 1920}}); p.on('pageerror', e => console.log('ERR', s, e.message));
  p.on('console', m => {if (m.type() === 'error') console.log('CON', m.text());});
  await p.goto(`http://localhost:8780/auto/strasse.html?s=${s}`); await p.waitForFunction('window.ready===true', null, {timeout: 300000});
  for (const v of vs.split(',')) {await p.evaluate(k => window.renderView(k), +v); await p.screenshot({path: `${dir}/a_s${s}_v${v}.png`}); console.log('shot', s, v);}
  await p.close();}
await b.close();
