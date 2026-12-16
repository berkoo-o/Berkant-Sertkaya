// node kit/view.mjs "<seite>" <out.jpg> <t> <px,py,pz> <lx,ly,lz> [fov]: setzt die Szene auf Zeit t und rendert sie aus einer freien Kamera (Prüfansichten)
import {chromium} from 'playwright';
const [page, out, t, pos, look, fov] = process.argv.slice(2);
const b = await chromium.launch({args: ['--use-gl=swiftshader', '--ignore-gpu-blocklist']}); const p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8780/' + page); await p.waitForFunction(() => window.ready, null, {timeout: 240000});
if (process.env.PRE) console.log('PRE', await p.evaluate(process.env.PRE));
for (const [i, o] of out.split(';').entries()) {const P = pos.split(';')[i].split(',').map(Number), L = look.split(';')[i].split(',').map(Number);
  await p.evaluate(([t, P, L, f]) => window.VIEW(t, P, L, f), [+t, P, L, fov ? +fov : 0]); await p.screenshot({path: o, type: 'jpeg', quality: 88});}
await b.close();
