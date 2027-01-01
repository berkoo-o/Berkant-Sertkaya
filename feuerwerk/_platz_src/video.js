// Das ganze Video „Kennst du alle 6 Zeichen auf deinem Feuerwerk?“: eine Fahrt durch die Silvesternacht. window.renderFrame(f) zeichnet Bild f (bei ?fps=50 Sekunde f/50) unabhängig von der Reihenfolge.
// Adresse: ?n=96 Teilbilder · ?z=16 Zeitstufen · ?s=.5 Maßstab · ?t=<s> Standbild · ?ohne (ohne Text) · ?nur=1,3,4 (nur diese Module laden, Nummern in strecke.js) · ?cam=x,y,z,az,el,hfov,scharf,blende (feste Kamera)
import * as THREE from 'three'; import {Buehne, U, W} from './buehne.js'; import {L, ss} from './zeit.js'; import {setOv} from './ov.js'; import {setLeiste} from './leiste.js'; import {MODULE, VORRANG, kamerafahrt} from './strecke.js'; import {V, sm, mix, richtung, ORTE} from './orte.js';
const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 50), N = +(Q.get('n') || 24), Z = Math.min(N, +(Q.get('z') || 16)), MS = +(Q.get('s') || 1); if (Q.has('ohne')) document.body.classList.add('ohne');
await Promise.all(['800 60px "Inter Tight"', '700 60px "Inter Tight"', '600 60px "Inter Tight"'].map(f => document.fonts.load(f, 'Kennst X423öA5890ÄÖ')));
console.warn("ZEIT Start " + Math.round(performance.now())); const w = new Buehne(document.getElementById('gl'), MS), S = w.S, nur = Q.has('nur') ? Q.get('nur').split(',').map(Number) : null, M = [], fehlt = [], kam = kamerafahrt();
// Lampenvorrat: key (Strahler mit Schatten), feuer (Punktlicht mit Schatten), drei Punktlichter und ein Strahler ohne Schatten. Immer sichtbar, sonst übersetzt die Grafikkarte neu
const PK = [0, 1, 2].map(() => {const l = new THREE.PointLight('#ffb070', 0, 0, 2); S.add(l); return l;}), ST2 = new THREE.SpotLight('#ffffff', 0, 0, .5, .7, 2); S.add(ST2, ST2.target);
const D = {w, S, M, V, himmelslicht: () => {}};
for (const [i, name] of MODULE.entries()) {let m = null; if (!nur || nur.includes(i + 1)) try {const q = await import(`./${name}.js`); m = await q.bauen(D); if (m.g) S.add(m.g);} catch (e) {if (!/fetch dynamically/.test(e.message)) console.error(`[Modul] ${name}: ${e.stack}`); fehlt.push(name);} M.push(m ? {name, ...m} : null);}
if (!M[2] && (!nur || nur.includes(3))) {const {stadt} = await import('./altstadt.js'); S.add(await stadt());}      // bis platz.js fertig ist
if (fehlt.length) console.warn('[Modul] noch ohne: ' + fehlt.join(', '));
window.CAM = Q.has('cam') ? Q.get('cam').split(',').map(Number) : null;
const fest = c => {const r = richtung(c[3], c[4]), p = V(...c.slice(0, 3)), s = c[6] || 5; return {p, z: p.clone().addScaledVector(r, s), az: c[3], el: c[4], hfov: c[5] || 50, scharf: s, roll: 0, blende: c[7] || .0005, weit: Math.max(1.5, s * 2), key: {I: s < 3 ? 4.5 : 0, d: V(-.9, -.9, .7)}, mitte: p.clone().addScaledVector(r, s)};};
const tempo = t => kam(t + .02).p.distanceTo(kam(t - .02).p) / .04;
let menge = 1;
const stelle = t => {t = ((t % L) + L) % L; const k = window.CAM ? fest(window.CAM) : kam(t); if (!window.CAM) for (const m of M) if (m && m.zittern) {const [a, b, c] = m.zittern(t); k.z.add(V(a, b, c).multiplyScalar(k.scharf));}
  w.kamera(k); w.UF.zeit.value = t; w.UF.menge.value = menge; U.uLa.value = mix(17, 30, sm(8, 40, k.p.z));
  const LI = [], vor = VORRANG.filter(v => t >= v[0]).pop()[1]; for (const m of M) if (m) {if (m.sicht) m.g.visible = m.sicht.some(([a, b]) => t >= a && t <= b); if (m.g ? m.g.visible : true) {if (m.stelle) m.stelle(t, k); if (m.licht) for (const l of m.licht(t, k)) if (l.I > 0) LI.push({...l, v: m.name === vor ? 0 : 1});}} LI.sort((a, b) => a.v - b.v);
  // Vorderlicht: Schein von hinten links über der Kamera auf das Kameraziel, wenn die Station kein eigenes meldet
  const l1 = LI.find(l => l.art === 'key'), y = w.key; if (l1) {y.position.copy(l1.p); y.target.position.copy(l1.z); y.intensity = l1.I; y.angle = l1.winkel || .34; y.penumbra = l1.weich ?? .8; y.color.set(l1.farbe || '#fff1de');} else {y.target.position.copy(k.z); y.position.copy(k.z).add(k.key.d); y.intensity = k.key.I * sm(6, 1.5, k.scharf); y.angle = .34; y.penumbra = .8; y.color.set('#fff1de');}
  y.shadow.camera.far = Math.max(9, y.position.distanceTo(y.target.position) * 2); y.updateMatrixWorld(); y.target.updateMatrixWorld();
  const l2 = LI.find(l => l.art === 'feuer'), f = w.feuer; f.intensity = l2 ? l2.I : 0; if (l2) {f.position.copy(l2.p); f.decay = l2.decay || 2; f.color.set(l2.farbe || '#ffad62');}
  const p3 = LI.filter(l => l.art === 'punkt'); PK.forEach((l, i) => {const q = p3[i]; l.intensity = q ? q.I : 0; if (q) {l.position.copy(q.p); l.decay = q.decay || 2; l.color.set(q.farbe || '#ffb070');}});
  const s4 = LI.find(l => l.art === 'strahler'); ST2.intensity = s4 ? s4.I : 0; if (s4) {ST2.position.copy(s4.p); ST2.target.position.copy(s4.z); ST2.angle = s4.winkel || .5; ST2.color.set(s4.farbe || '#ffffff'); ST2.target.updateMatrixWorld();}};
console.warn("ZEIT Module " + Math.round(performance.now())); stelle(0); w.umgebung(V(0, 22, 6)); console.warn("ZEIT Umgebung " + Math.round(performance.now()));
w.r.info.autoReset = false; window.setT = t => {w.r.info.reset(); const u = ((t % L) + L) % L, v = window.CAM ? 0 : tempo(u); menge = 1 - .93 * sm(4, 14, v); w.bild(t, stelle, N, Z, .008 + .010 * sm(5, 25, v)); const R = w.r.info.render; window.INFO = {render: {triangles: Math.round(R.triangles / N), calls: Math.round(R.calls / N)}}; setOv(u); setLeiste(u);};
window.TOTAL = Math.round(L * FPSQ); window.renderFrame = f => {window.setT(f / FPSQ); const g = w.r.getContext(), p = new Uint8Array(4); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, p);};
window.WERK = w; window.S = S; window.M = M; window.KAM = kam; window.EREIGNISSE = M.flatMap(m => m ? (m.ereignisse || []).map(e => ({modul: m.name, ...e})) : []).sort((a, b) => a.t - b.t);
window.setT(+(Q.get('t') || 0)); console.warn("ZEIT fertig " + Math.round(performance.now())); window.ready = true;
