// Zeiten für den Ton, im Hauptordner starten:  node feuerwerk/werkzeug/kamera.mjs <kam.json> [--ereignisse | --bilddienst]
//   ohne Schalter: nur die Kamerafahrt (Ort, Blick, Bildwinkel je Bild), gerechnet aus src/strecke.js, ohne Browser. Danach python feuerwerk/werkzeug/kamera.py <kam.json> für fahrt.json.
//   --ereignisse:  schreibt zusätzlich feuerwerk/ereignisse.json (window.EREIGNISSE des Films). Baut die Module dafür in Node auf (ohne_browser.mjs): rund 10 Sekunden, kein Browser, keine Grafikkarte, stört also niemanden.
//   --bilddienst:  dasselbe zur Gegenprobe aus dem echten Film über den laufenden Bilddienst (kit/bilddienst.mjs, Port 8781). Nur, wenn er frei ist: Ist er besetzt, bricht das Skript ab. Startet nie einen eigenen Browser.
import http from 'node:http'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const [ziel, ...rest] = process.argv.slice(2); if (!ziel) {console.error('Aufruf: node feuerwerk/werkzeug/kamera.mjs <kam.json> [--ereignisse | --bilddienst]'); process.exit(1);}
const {kamerafahrt} = await import('../src/strecke.js'), {L, N} = await import('../src/zeit.js'), kam = kamerafahrt(), o = [];
for (let i = 0; i < N; i++) {const k = kam(i / 50); o.push([k.p.x, k.p.y, k.p.z, k.az, k.el, k.hfov].map(x => +x.toFixed(4)));} fs.writeFileSync(ziel, JSON.stringify(o)); console.log(`${o.length} Kamerabilder (${L.toFixed(3)} s) nach ${ziel}`);
let erg = null;
if (rest.includes('--ereignisse')) erg = await (await import('./ohne_browser.mjs')).ereignisse();
if (rest.includes('--bilddienst')) {
  const ruf = q => new Promise((ja, nein) => {const r = http.request({host: '127.0.0.1', port: 8781, method: q ? 'POST' : 'GET', timeout: 300000}, a => {let s = ''; a.on('data', d => s += d); a.on('end', () => ja(JSON.parse(s)));}); r.on('error', e => nein(new Error(e.code === 'ECONNREFUSED' ? 'Der Bilddienst läuft nicht (node kit/bilddienst.mjs).' : e.message))); r.end(q ? JSON.stringify(q) : undefined);});
  const frei = await ruf(); if (frei.offen >= 3 || frei.warten) {console.error(`Bilddienst besetzt (${frei.offen} offen, ${frei.warten} warten): später noch einmal starten.`); process.exit(2);}
  const out = path.join(os.tmpdir(), `ereignisse_${process.pid}.jpg`), a = await ruf({url: 'http://localhost:8780/feuerwerk/werkzeug/ereignisse.html', zeiten: [0], breite: 60, spalten: 1, out}); fs.rmSync(out, {force: true});
  const z = a.log.map(s => s.match(/EREIGNISSE<<(.*?)>>/s)).find(Boolean); console.log(a.log.map(s => s.replace(/EREIGNISSE<<.*?>>/s, 'EREIGNISSE …').slice(0, 400)).join('\n')); if (!z) {console.error('Keine Ereignisse erhalten, ereignisse.json bleibt, wie sie ist.'); process.exit(1);} const q = JSON.parse(z[1]); erg = {e: q.e, fehlt: [], leer: q.fehlt};}
if (erg) {
  if (erg.fehlt.length) {console.error('Module nicht aufgebaut, ereignisse.json bleibt, wie sie ist:\n  ' + erg.fehlt.join('\n  ')); process.exit(1);}
  fs.writeFileSync('feuerwerk/ereignisse.json', '[\n' + erg.e.map(x => ' ' + JSON.stringify(x, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v)).join(',\n') + '\n]\n'); console.log(`${erg.e.length} Ereignisse nach feuerwerk/ereignisse.json${erg.leer.length ? '; melden nichts: ' + erg.leer.join(', ') : ''}`);} process.exit(0);
