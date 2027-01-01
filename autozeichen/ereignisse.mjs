// Alles für den Ton aus dem Film holen, in einem Browserstart: node autozeichen/ereignisse.mjs → ereignisse.json (Bewegungen aller Module, station = Modulname) und fahrt.json {dt, v: Tempo der Kamera in m/s}
// Danach: python autozeichen/audio_autozeichen.py --liste (Zuordnung prüfen) und … -v (mischen). Nach jeder Änderung an Bewegungen oder Kamerastützen neu starten (Server auf Port 8780).
import {launch} from '../kit/gpu.mjs'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url'; const D = path.dirname(fileURLToPath(import.meta.url)), b = await launch();
try {
  const p = await b.newPage({viewport: {width: 270, height: 480}}); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (/^\[Modul\]/.test(m.text())) console.log(m.text().slice(0, 300));});
  await p.goto('http://localhost:8780/autozeichen/video.html?n=1&z=1'); await p.waitForFunction('window.ready===true', null, {timeout: 420000});
  const {E, F} = await p.evaluate(async () => {
    const {EIS, LICHT, innen} = await import('/autozeichen/src/fahrt.js'), {L} = await import('/autozeichen/src/zeit.js'), G = Math.PI / 180, n = Math.floor(L * 50), o = i => {const k = window.KAM(Math.min(i / 50, L - 1e-6)), c = Math.cos(k[4] * G) * k[6]; return [k[0] + Math.sin(k[3] * G) * c, k[1] - Math.cos(k[3] * G) * c, k[2] + Math.sin(k[4] * G) * k[6]];}, v = [];
    for (let i = 0; i < n; i++) {const a = o(i), z = o(i + 1); v.push(innen(i / 50) !== innen((i + 1) / 50) ? v[i - 1] || 0 : Math.hypot(...a.map((q, c) => z[c] - q)) * 50);}          // beim verdeckten Umschalten außen/innen gilt das Tempo davor
    return {E: window.EREIGNISSE, F: {dt: 1 / 50, L, EIS, LICHT, v: v.map(q => +q.toFixed(3)), module: Object.keys(window.M)}};});
  const rund = (k, v) => typeof v === 'number' ? +v.toFixed(3) : v; fs.writeFileSync(`${D}/ereignisse.json`, JSON.stringify(E, rund, 1)); const vmax = Math.max(...F.v), gut = Number.isFinite(vmax) && vmax < 25; if (gut) fs.writeFileSync(`${D}/fahrt.json`, JSON.stringify(F)); else {fs.rmSync(`${D}/fahrt.json`, {force: true}); console.log('Kamerafahrt noch unvollständig (Module fehlen), keine fahrt.json geschrieben: Der Ton nimmt die Satzlücken');}
  console.log(E.length, 'Ereignisse aus', F.module.join(', ') || 'keinem Modul', gut ? `· höchstes Kameratempo ${vmax.toFixed(2)} m/s` : ''); const fehlt = ['heck', 'rad', 'cockpit', 'eis'].filter(m => !E.some(e => e.station === m)); if (fehlt.length) console.log('Ohne Ereignisse (dort gilt der Plan):', fehlt.join(', '));
} finally {await b.close();}
