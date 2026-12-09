// Vorschau der Häuser (c_houses.js): stiltest.html?s=_prev_houses&v=<ansicht>&seed=<n>
// Ansichten: (leer) Cockpit, side, shop, shopl, corner (Eckhaus z -58), cross, left, far, top, up, upl, sign, gap, roof, roofl, bal, niche; Extras: nofog=1, nosun=1, hide=<material,…>
import {base} from './c_base.js';
import {overlay} from './ov.js';
import {buildHouses} from './c_houses.js';
const q = new URLSearchParams(location.search), v = q.get('v') || '';
await overlay('');
const B = await base();
const t0 = performance.now();
const H = buildHouses(B.ctx, {seed: +(q.get('seed') || 3)});
const V = {side: [[-1, 6, -30], [9, 6, -60]], shop: [[2.4, 1.7, -6], [7.6, 2.6, -30]], corner: [[-1.5, 3, -40], [8, 4.5, -60]], cross: [[1, 2.2, -50], [13, 6, -72]],
  left: [[3, 4, -28], [-8, 6, -52]], far: [[1.3, 1.6, -100], [1, 5, -200]], top: [[45, 70, 25], [0, 0, -120]], shopl: [[-2.4, 1.7, -14], [-7.6, 2.6, -38]], up: [[6.2, 1.7, -18], [7.6, 11, -40]], upl: [[-6.2, 1.7, -24], [-7.6, 11, -46]],
  sign: [[3.5, 3.4, -44], [8, 3.6, -54]], gap: [[2, 3, -80], [12, 4, -110]], roof: [[0, 24, -20], [9, 14, -45]], roofl: [[0, 24, -40], [-9, 14, -70]], bal: [[1, 9, -60], [9, 9, -95]], niche: [[5.6, 1.6, -9.5], [8.2, 1.6, -15.5]]};
if (V[v]) {B.cam.position.set(...V[v][0]); B.cam.lookAt(...V[v][1]); if (v === 'top') {B.cam.far = 2000; B.cam.updateProjectionMatrix();}}
if (q.get('nofog')) B.scene.fog = null;
if (q.get('nosun') && B.dusk) B.dusk.intensity = 0;   // Kontrolle: Abendlicht aus
for (const n of (q.get('hide') || '').split(',')) H.group.children.forEach(m => {if (m.name === 'houses_' + n) m.visible = false;});   // Kontrolle: Material ausblenden
// Prüfung: nichts in den Gehweg (|x| < 7.5 nur ab 2.6 m Höhe und nie unter 6.9) und nichts in die Querstraßen samt 1 m Rand
let bad = 0; const box = [];
for (const m of H.group.children) {const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) {const x = Math.abs(p.getX(i)), y = p.getY(i), z = p.getZ(i);
  const walk = z < -5 && z > -259 && (x < 6.9 - 1e-3 || (x < 7.5 - 1e-3 && y < 2.6)), cross = x < 46 && ((z > -71 && z < -57) || (z > -141 && z < -127));
  if (walk || cross) {bad++; if (!box.includes(m.name)) box.push(m.name, [p.getX(i), y, z].map(v => v.toFixed(2)).join('/'));}}}
console.warn('Prüfung Gehweg/Querstraßen: ' + bad + ' Punkte' + (box.length ? ' z. B. ' + box.join(' | ') : ''));
const t1 = performance.now();
B.render();
console.warn(`houses: ${H.meshes} Meshes, ${H.tris} Dreiecke, Aufbau ${Math.round(t1 - t0)} ms, Bild ${Math.round(performance.now() - t1)} ms, Draw Calls ${B.renderer.info.render.calls}`);
