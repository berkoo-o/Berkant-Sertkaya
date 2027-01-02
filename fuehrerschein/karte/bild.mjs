// Canvas einer Seite verlustfrei speichern: node fuehrerschein/karte/bild.mjs "<seite>" <aus.png|jpg> [breite höhe]
import {launch} from '../../kit/gpu.mjs'; import fs from 'node:fs';
const [,, seite, aus, w = 1120, h = 1440] = process.argv; const b = await launch(), p = await b.newPage({viewport: {width: +w, height: +h}});
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() === 'error' && console.log('CON', m.text().slice(0, 200)));
await p.goto('http://localhost:8780/' + seite); await p.waitForFunction('window.ready===true', null, {timeout: 90000});
const u = await p.evaluate(j => document.querySelector('canvas').toDataURL(j ? 'image/jpeg' : 'image/png', .93), /jpe?g$/.test(aus)); fs.writeFileSync(aus, Buffer.from(u.split(',')[1], 'base64')); await b.close(); console.log(aus, fs.statSync(aus).size);
