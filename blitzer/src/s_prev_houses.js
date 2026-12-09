// Vorschau der Häuser (c_houses.js): stiltest.html?s=_prev_houses&v=<ansicht>&seed=<n>
// Ansichten: (leer) Cockpit, side, shop (Ladenzeile rechts), corner (Eckhaus z -58), cross (Querstraßen-Fassade), left, far, top
import {base} from './c_base.js';
import {overlay} from './ov.js';
import {buildHouses} from './c_houses.js';
const q = new URLSearchParams(location.search), v = q.get('v') || '';
await overlay('');
const B = await base();
const t0 = performance.now();
const H = buildHouses(B.ctx, {seed: +(q.get('seed') || 3)});
const V = {side: [[-1, 6, -30], [9, 6, -60]], shop: [[2.4, 1.7, -6], [7.6, 2.6, -30]], corner: [[-1.5, 3, -40], [8, 4.5, -60]], cross: [[1, 2.2, -50], [13, 6, -72]],
  left: [[3, 4, -28], [-8, 6, -52]], far: [[1.3, 1.6, -100], [1, 5, -200]], top: [[45, 70, 25], [0, 0, -120]], shopl: [[-2.4, 1.7, -14], [-7.6, 2.6, -38]]};
if (V[v]) {B.cam.position.set(...V[v][0]); B.cam.lookAt(...V[v][1]); if (v === 'top') {B.cam.far = 2000; B.cam.updateProjectionMatrix();}}
if (q.get('nofog')) B.scene.fog = null;
const t1 = performance.now();
B.render();
console.warn(`houses: ${H.meshes} Meshes, ${H.tris} Dreiecke, Aufbau ${Math.round(t1 - t0)} ms, Bild ${Math.round(performance.now() - t1)} ms, Draw Calls ${B.renderer.info.render.calls}`);
