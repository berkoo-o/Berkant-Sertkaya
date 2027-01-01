// node banner/render.mjs <seite mit Parametern> <breite> <höhe> <ausgabe.png>   (Server auf Port 8780 muss laufen)
import {launch} from '../kit/gpu.mjs';
const [, , seite, b, h, out] = process.argv, br = await launch(), p = await br.newPage({viewport: {width: +b, height: +h}});
p.on('pageerror', e => console.log('Fehler:', e.message)); await p.goto(`http://localhost:8780/banner/${seite}`); await p.waitForFunction('window.ready===true', null, {timeout: 40000}); await p.screenshot({path: out}); await br.close(); console.log('fertig', out);
