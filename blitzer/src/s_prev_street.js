// Vorschau der Straßendetails (c_street.js) ohne Häuser und Innenraum: stiltest.html?s=_prev_street&v=…
// Kontrollansichten v: near (rechter Gehweg hinter der Säule), left (linker Gehweg), cross (erste Kreuzung), ppl (Fußgänger nah), bus (Haltestelle),
// tree (Weihnachtsbaum und Glühweinstand), cars (Gegenverkehr), top (Draufsicht). &stats=1 schreibt Draw Calls, Dreiecke und Zeiten in die Konsole.
import {base} from './c_base.js';
import {overlay} from './ov.js';
import {buildStreet} from './c_street.js';
const q = new URLSearchParams(location.search);
await overlay('');
const B = await base();
const t0 = performance.now();
const S = q.get('nostreet') ? {people: []} : buildStreet(B.ctx);   // &nostreet=1: nur Grundlage (zum Zählen)
const t1 = performance.now();
const V = {near: [[3, 2.2, -27], [5.5, 1, -50]], left: [[-1.5, 2.0, -12], [-5.5, 1.2, -34]], cross: [[0.5, 3.2, -42], [0, 1.5, -66]], ppl: [[-2.2, 1.6, -34], [-5.2, 1.0, -40]],
  bus: [[-1.0, 1.7, -30], [-5.6, 1.3, -39]], tree: [[0.2, 2.6, -55], [0, 2.4, -72]], cars: [[1.6, 1.6, -60], [-1.8, 1.0, -90]], top: [[0, 70, -45], [0, 0, -46]],
  zebra: [[0.8, 1.7, -47], [-1.5, 1.0, -56]], hund: [[-3.5, 1.5, -17], [-5.6, 0.8, -23]]}[q.get('v')];
if (V) {B.cam.position.set(...V[0]); B.cam.lookAt(...V[1]); if (q.get('fov')) {B.cam.fov = +q.get('fov'); B.cam.updateProjectionMatrix();}}
Object.assign(window, {B, S});
if (q.get('stats')) {const r = B.renderer; r.info.autoReset = false; r.info.reset(); r.render(B.scene, B.cam);
  console.warn('STATS calls', r.info.render.calls, 'tris', r.info.render.triangles, 'build ms', Math.round(t1 - t0), 'points max', r.getContext().getParameter(r.getContext().ALIASED_POINT_SIZE_RANGE)[1],
    'lights', B.scene.children.filter(o => o.isLight).length, 'walk', S.people.filter(p => p.path).map(p => p.name + ':' + p.path.len.toFixed(1)).join(' '));
  r.info.autoReset = true;}
const t2 = performance.now();
B.render();
if (q.get('stats')) console.warn('STATS render ms', Math.round(performance.now() - t2));
