// Vorschau Blitzersäule und Schild: stiltest.html?s=_prev_blitzer&f=1&v=near
import {base} from './c_base.js';
import {overlay} from './ov.js';
import {buildBlitzer} from './c_blitzer.js';
const q = new URLSearchParams(location.search);
await overlay('');
const B = await base();
buildBlitzer(B.ctx, {flash: +(q.get('f') || 0)});
if (q.get('v') === 'near') {B.cam.fov = 30; B.cam.position.set(2.2, 2.0, -17); B.cam.lookAt(4.15, 1.9, -24); B.cam.updateProjectionMatrix();}
B.render();
