// Das ganze Video als Pop-up-Buch: 8 Doppelseiten, dazwischen wird umgeblättert, am Schluss blättert das Buch zurück. window.renderFrame(f) zeichnet Bild f (bei ?fps=50 Sekunde f/50) unabhängig von der Reihenfolge.
// Adresse: ?fps=50 · ?n=96 Teilbilder je Bild · ?t=<s> Standbild · ?ohne (ohne Text) · ?nur=4 (nur Doppelseite 4 laden, schneller Aufbau) · ?cam=x,y,z,az,ho,breite,abstand,blende (feste Kamera zum Prüfen)
import * as THREE from 'three'; import {Belichter, Kamera, W, H} from './szene.js'; import {L} from './zeit.js'; import {setOv} from './ov.js'; import {Buch, NS, kamerafahrt, WENDEN, FENSTER} from './buch.js';
const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), $ = i => document.getElementById(i); if (Q.has('ohne')) document.body.classList.add('ohne');
await Promise.all(['800 60px "Inter Tight"', '600 60px "Inter Tight"', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));
const r = new THREE.WebGLRenderer({canvas: $('gl'), antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); r.setPixelRatio(1); r.setSize(W, H, false);
const S = new THREE.Scene(), X = new Belichter(r, S, {n: +(Q.get('n') || 48), zeiten: +(Q.get('z') || 8)}), K = new Kamera(); S.background = new THREE.Color('#86a1ba');
X.sonnenrichtung.set(-.62, -.86, .78).normalize(); X.sonne.color.set('#ffe7c6'); X.sonne.intensity = 2.85; X.himmel.intensity = 1.55; X.himmel.color.set('#e3ecf6'); X.sonne.shadow.bias = -.00006; X.sonne.shadow.normalBias = .012; X.himmel.shadow.bias = -.0001; X.himmel.shadow.normalBias = .02; X.sonne.shadow.mapSize.set(3072, 3072); X.endM.uniforms.hell.value = 1.09; X.hemi.intensity = .85; X.hemi.groundColor.set('#efdcbb');
export const MODULE = ["s1_vorplatz", "s2_kette", "s3_aerzte", "s4_flur", "s5_strasse", "s6_haeuser", "s7_tuerme", "s8_waage"];
const nur = Q.has('nur') ? Q.get('nur').split(',').map(Number) : null, buch = new Buch(S), fehlt = [];
for (let i = 0; i < NS; i++) {let m = null; if (!nur || nur.includes(i + 1)) try {m = await import(`./${MODULE[i]}.js`);} catch (e) {if (!/fetch dynamically/.test(e.message)) console.error(`[Buch] ${MODULE[i]}: ${e.stack}`); fehlt.push(MODULE[i]);} try {buch.seite(i, m);} catch (e) {console.error(`[Buch] ${MODULE[i]} baut nicht: ${e.stack}`); buch.seite(i, null);}}
if (fehlt.length) console.warn('[Buch] noch ohne Modul: ' + fehlt.join(', ')); buch.fertig();
const kam = kamerafahrt(buch.M); window.CAM = Q.has('cam') ? Q.get('cam').split(',').map(Number) : null;
const stelle = t => {t = ((t % L) + L) % L; const c = window.CAM; K.stelle(c ? [[c[0], c[1], c[2]], c[3], c[4], c[5], c[6], c[7] ?? .4] : kam(t)); buch.stelle(t, Math.atan2(K.cam.position.z, -K.cam.position.y));};
window.setT = t => {X.bild(t, stelle, K); setOv(((t % L) + L) % L);}; window.TOTAL = Math.round(L * FPSQ); window.renderFrame = f => {window.setT(f / FPSQ); const g = r.getContext(), p = new Uint8Array(4); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, p);};
window.INFO = r.info; window.S = S; window.BUCH = buch; window.X = X; window.K = K; window.KAM = kam; window.EREIGNISSE = buch.M.flatMap((m, i) => (m.ereignisse || []).map(e => ({seite: i + 1, ...e}))).concat(WENDEN.map(([t, d], i) => ({seite: i + 1, t, bis: t + d, was: 'umblättern', art: 'blaettern', x: 0}))).sort((a, b) => a.t - b.t);
window.setT(+(Q.get('t') || 0)); window.ready = true;
