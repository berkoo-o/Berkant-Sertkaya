// Testbilder der Straße: node auto/shot_strasse.mjs <ordner> <looks, z. B. 1,3> <t1.5,t8.6,… | check>   (Server Port 8780 im Hauptordner)
// t<s> = Zeitpunkt in Stimm-Zeit, check = Kollisionsprüfung des Autos (Ausgabe in der Konsole)
import {chromium} from 'playwright';
const [,, dir = '.', ss = '1,3', vs = 't1.5'] = process.argv;
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
for (const s of ss.split(',')) {const chk = vs === 'check'; const p = await b.newPage({viewport: {width: 1080, height: 1920}}); p.on('pageerror', e => console.log('ERR', s, e.message));
  p.on('console', m => {if (m.type() === 'error' || m.text().startsWith('CHECK')) console.log(m.text());});
  await p.goto(`http://localhost:8780/auto/strasse.html?s=${s}${chk ? '&check=1' : ''}`); await p.waitForFunction('window.ready===true', null, {timeout: 600000});
  if (!chk) for (const v of vs.split(',')) {const t = +v.slice(1); await p.evaluate(t => window.renderFrame(Math.round((t + 0.15) * 30)), t); await p.screenshot({path: `${dir}/b_s${s}_t${t}.png`}); console.log('shot', s, t);}
  await p.close();}
await b.close();
