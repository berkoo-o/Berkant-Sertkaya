// Vorschau Innenraum (c_cockpit.js): stiltest.html?s=_prev_cockpit&p=warn|fine|off|lock  (&ov=0 ohne Texte, &z=x,y,w Ausschnitt vergrößern)
import {base} from './c_base.js';
import {overlay} from './ov.js';
import {buildCockpit} from './c_cockpit.js';
const q = new URLSearchParams(location.search);
await overlay('');
const B = await base();
const C = buildCockpit(B.ctx);
if (q.get('p')) C.phone.set(q.get('p'));
// Platzhalter für Säule und Schild, damit man die Verdeckung prüfen kann (die echten baut die Szene)
const {THREE, add, std} = B.ctx;
add(B.scene, new THREE.BoxGeometry(0.55, 3, 0.4), std(0x8a8f99), 4.15, 1.5, -24);
add(B.scene, new THREE.CylinderGeometry(0.4, 0.4, 0.05, 32).rotateX(Math.PI / 2), std(0xffffff), 4.1, 2.55, -12);
if (q.get('ov') === '0') for (const id of ['ov', 'shade']) document.getElementById(id).style.display = 'none';
if (q.get('z')) {const [x, y, w] = q.get('z').split(',').map(Number); B.cam.setViewOffset(1080, 1920, x, y, w, w * 1920 / 1080); B.cam.updateProjectionMatrix();}
// Draw Calls messen (ganze Szene und ohne Innenraum), danach das eigentliche Bild
const r = B.renderer, calls = () => {r.info.reset(); r.render(B.scene, B.cam); return r.info.render.calls;};
r.info.autoReset = false; const all = calls(); C.group.visible = false; const world = calls(); C.group.visible = true; r.info.autoReset = true;
const t0 = performance.now(); B.render();
Object.assign(window, {B, C, info: {calls: all, cockpit: all - world, ms: Math.round(performance.now() - t0), phone: C.phone.screenPos()}});
console.warn('INFO ' + JSON.stringify(window.info));
