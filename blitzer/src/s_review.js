// Prüfansichten für Stil 6 (baut alles wie s6.js): stiltest.html?s=_review&cam=x,y,z&look=x,y,z&fov=30&nocock=1&ov=0&f=0|1&p=off|warn|fine
// cam/look setzen die Kamera (das Cockpit hängt an der Kamera und fährt mit), nocock=1 blendet den Innenraum aus, ov=0 blendet Texte und Verläufe aus,
// z=x,y,w vergrößert einen Bildausschnitt (setViewOffset).
import {base} from './c_base.js';
import {overlay} from './ov.js';
import {buildBlitzer} from './c_blitzer.js';
const q = new URLSearchParams(location.search), num = k => q.get(k) && q.get(k).split(',').map(Number);
await overlay('');
const B = await base();
const [mH, mS, mC] = await Promise.all(['c_houses', 'c_street', 'c_cockpit'].map(m => import('./' + m + '.js').catch(e => (console.warn(m, e.message), null))));
mH?.buildHouses(B.ctx);
const S = mS?.buildStreet(B.ctx);
const C = mC?.buildCockpit(B.ctx);
const BL = buildBlitzer(B.ctx, {flash: +(q.get('f') ?? 1)});
C?.hud.set(63, 50); C?.phone.set(q.get('p') || 'warn');
if (num('fov')) {B.cam.fov = num('fov')[0]; B.cam.updateProjectionMatrix();}
if (num('cam')) B.cam.position.set(...num('cam'));
if (num('cam') || num('look')) B.cam.lookAt(...(num('look') || [1.1, 0.95, B.cam.position.z - 30]));
if (q.get('nocock') && C) C.group.visible = false;
if (q.get('ov') === '0') for (const id of ['ov', 'shade']) document.getElementById(id).style.display = 'none';
if (num('z')) {const [x, y, w] = num('z'); B.cam.setViewOffset(1080, 1920, x, y, w, w * 1920 / 1080); B.cam.updateProjectionMatrix();}
Object.assign(window, {B, S, C, BL});
// &views=cx,cy,cz,lx,ly,lz,fov;… : bis zu vier Ansichten ohne Innenraum als 2 × 2-Raster in einem Bild (spart Renderings)
const VS = (q.get('views') || '').split(';').filter(Boolean).map(v => v.split(',').map(Number));
if (VS.length) {if (C) C.group.visible = false; for (const id of ['ov', 'shade']) document.getElementById(id).style.display = 'none';
  const out = document.getElementById('end'), g = out.getContext('2d'), gl = document.getElementById('gl');
  VS.forEach(([cx, cy, cz, lx, ly, lz, fov], i) => {B.cam.position.set(cx, cy, cz); B.cam.fov = fov || 50; B.cam.updateProjectionMatrix(); B.cam.lookAt(lx, ly, lz); B.composer.render();
    g.drawImage(gl, (i % 2) * 540, Math.floor(i / 2) * 960, 540, 960); g.fillStyle = '#fff'; g.font = '600 22px Poppins'; g.fillText(String(i + 1), (i % 2) * 540 + 12, Math.floor(i / 2) * 960 + 30);});
  window.ready = true;}
else B.render();
