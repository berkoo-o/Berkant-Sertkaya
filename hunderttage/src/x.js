// Hilfen für die neuen Anordnungen (Stile 8–10): Holz, Beschriftung, roter Stift, Programmzettel, Figur.
import {THREE, canvasTex, T, R, PI, rbox} from './common.js';
import {listDraw} from './hc.js';
export const AFD = 0x1a8fdc, AFDS = '#1a8fdc';
export const wood = (base, line, rep = [1, 1]) => canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 220; i++) {g.strokeStyle = `rgba(${line},${0.05 + R() * 0.12})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.008 + i) * 7 + (R() - 0.5) * 3); g.stroke();}}, {rep});
export const parquet = (a, b, rep) => canvasTex(1024, 1024, (g, w, h) => {const n = 8, s = w / n; g.fillStyle = a; g.fillRect(0, 0, w, h);
  for (let i = 0; i <= n; i++) for (let k = 0; k < n * 4; k++) {const t = R(); g.fillStyle = t < 0.5 ? a : b; g.globalAlpha = 0.75 + R() * 0.25; g.fillRect(i * s + (k % 2) * s / 2 - s / 2, k * s / 4, s, s / 4);
    g.globalAlpha = 1; g.strokeStyle = 'rgba(80,55,30,.18)'; g.lineWidth = 2; g.strokeRect(i * s + (k % 2) * s / 2 - s / 2, k * s / 4, s, s / 4);}}, {rep});
// liegendes oder stehendes Textschild aus der Canvas
export function label(s, col, wd = 1.2, o = {}) {const ar = o.ar ?? 8, t = canvasTex(1024, Math.round(1024 / ar), (g, w, h) => {if (o.bg) {g.fillStyle = o.bg; g.beginPath(); g.roundRect(0, 0, w, h, h * 0.18); g.fill();}
    T(g, s, w / 2, h / 2 + 2, o.font ?? `700 ${Math.round(h * 0.52)}px Poppins`, col, 'center');});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(wd, wd / ar), new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: !!o.bg, toneMapped: false})); return m;}
export function pen(mat, tip) {const p = new THREE.Group();
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.42, 24), mat); b.rotation.z = PI / 2; b.castShadow = true; p.add(b);
  const t = new THREE.Mesh(new THREE.ConeGeometry(0.024, 0.06, 24), tip); t.rotation.z = -PI / 2; t.position.x = 0.24; p.add(t);
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.1, 24), mat); c.rotation.z = PI / 2; c.position.x = -0.17; c.castShadow = true; p.add(c); return p;}
export function sheet(C, wd = 0.8) {const m = new THREE.Mesh(new THREE.BoxGeometry(wd, 0.006, wd * 1300 / 1024), [0, 0, 0, 0, 0, 0].map((_, i) => i === 2 ? new THREE.MeshStandardMaterial({map: canvasTex(1024, 1300, listDraw(C)), roughness: 0.9}) : new THREE.MeshStandardMaterial({color: C.bg, roughness: 0.9})));
  m.castShadow = m.receiveShadow = true; return m;}
// schlichte Gliederpuppe (kein Gesicht), Arme und Beine als Kapseln
export function figure(body, skin, pose = 0) {const f = new THREE.Group(), cap = (r, l, m) => {const x = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 14), m); x.castShadow = true; return x;};
  const torso = cap(0.045, 0.1, body); torso.position.y = 0.27; torso.rotation.z = -0.25 * pose; f.add(torso);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.038, 24, 16), skin); head.position.set(0.035 * pose, 0.375, 0); head.castShadow = true; f.add(head);
  for (const s of [-1, 1]) {const leg = cap(0.022, 0.13, body); leg.position.set(0.04 * s * pose, 0.1, s * 0.025); leg.rotation.z = 0.45 * s * pose; f.add(leg);
    const arm = cap(0.017, 0.1, body); arm.position.set(-0.035 * s * pose, 0.27, s * 0.06); arm.rotation.z = -0.8 * s * pose; f.add(arm);}
  return f;}
export {rbox};
