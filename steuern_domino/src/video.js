// Das ganze Video: Stadt aus Bauklötzen, Dominokette, eine Kamerafahrt, Textebene. window.renderFrame(f) zeichnet Bild f (bei ?fps=50 also Sekunde f/50) unabhängig von der Reihenfolge.
// Adresse: ?fps=50 · ?n=96 Teilbilder je Bild · ?t=<s> Standbild · ?ohne (ohne Text) · ?cam=x,y,z,az,ho,breite,abstand,blende (feste Kamera zum Prüfen)
import * as THREE from 'three'; import {Buehne, Belichter, Kamera, ladeLagen, W, H} from './szene.js'; import * as Z from './zeit.js'; import {PLATZ} from './plan.js'; import {setOv} from './ov.js'; import {dominos} from './dominobild.js'; import {werte} from './kamera.js';
const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30); if (Q.has('ohne')) document.body.classList.add('ohne');
await Promise.all(['800 60px "Inter Tight"', '600 60px "Inter Tight"', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));
const r = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); r.setPixelRatio(1); r.setSize(W, H, false);
const B = new Buehne(), X = new Belichter(r, B.scene, {n: +(Q.get('n') || 48), zeiten: +(Q.get('z') || 4)}), K = new Kamera(), stellen = [], O = {}; window.O = O; window.B = B;
B.scene.background = new THREE.Color('#86a8bc'); B.scene.fog = new THREE.Fog('#86a8bc', 170, 420);
{const m = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600), new THREE.MeshStandardMaterial({color: '#6e95ab', roughness: 0.95})); m.position.z = -3.02; m.receiveShadow = true; B.scene.add(m);}
const lade = async (name, f) => {try {await f(await import(`./${name}.js`));} catch (e) {console.warn(`[Video] ${name} fehlt: ${e.message}`);}};
for (const g of ['theater', 'feuerwehr', 'krankenhaus', 'schule', 'polizei', 'rathaus']) await lade('g_' + g, async m => {const o = O[g] = B.haus(m.bauen(), [...PLATZ[g], 0], {lagen: g === 'krankenhaus' ? null : await ladeLagen(g)}); if (Z.KARTE[g]) stellen.push(t => o.stelle(Z.KARTE[g](t)));});
await lade('g_strasse', async m => {const o = O.strasse = B.haus(m.bauen(), [18, 54.75, 0], {lagen: await ladeLagen('strasse')}); stellen.push(t => o.stelle(Z.KARTE.strasse(t)));});
await lade('umfeld', async m => {O.umfeld = B.haus(m.bauen()); if (m.tuerkis) {const o = O.tuerkis = B.haus(m.tuerkis(), [0, 0, 0], {beweglich: true}); stellen.push(t => m.tuerkisPose(o, t));} if (m.leute) await m.leute(B);});
for (const n of ['rtw', 'muellwagen', 'kasse']) await lade(n, async m => {const o = O[n] = B.haus(m.bauen(), [0, 0, 0], {beweglich: true}); stellen.push(t => m.pose(o, t));});
{const o = O.domino = dominos(B); stellen.push(t => o.stelleT(t));}
const fest = Q.has('cam') ? Q.get('cam').split(',').map(Number) : null; window.CAM = fest;
const szene = t => {t = ((t % Z.L) + Z.L) % Z.L; for (const f of stellen) f(t); const c = window.CAM; K.stelle(c ? [[c[0], c[1], c[2]], c[3], c[4], c[5], c[6], c[7] ?? 0.4] : werte(t));};
window.setT = t => {X.bild(t, szene, K); setOv(((t % Z.L) + Z.L) % Z.L);}; window.TOTAL = Math.round(Z.L * FPSQ); window.renderFrame = f => {window.setT(f / FPSQ); const g = r.getContext(), px = new Uint8Array(4); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px);}; window.INFO = r.info; window.X = X;
window.setT(+(Q.get('t') || 0)); window.ready = true;
