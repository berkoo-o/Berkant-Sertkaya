// Stil 9: Balkenwaage. Stillleben auf einem dunklen Holztisch: Auf der linken Schale liegen 39 blaue Spielsteine (AfD), rechts 44 weiße (alle anderen),
// die Waage neigt sich nach rechts. Daneben die Sanduhr „100 Tage“ und der Programmzettel mit dem roten Stift.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, rbox} from './common.js';
import {AFD, AFDS, wood, label, pen, sheet} from './x.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, env: 0.35, key: 3.2, hemi: 0.18, sky: 0xffe9cf, ground: 0x2a1d14, shadowR: 6, keyCol: 0xffe2bd});
key.position.set(-3.5, 6, 4); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4});
const rim = new THREE.DirectionalLight(0xbcd2ff, 0.9); rim.position.set(4, 3, -4); scene.add(rim);
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w * 0.5, h * 0.45, 50, w * 0.5, h * 0.5, h * 0.7);
  gr.addColorStop(0, '#3b2f27'); gr.addColorStop(0.6, '#1c1612'); gr.addColorStop(1, '#0d0a08'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const M = (c, r = 0.6, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const brass = M(0xc9a25a, 0.32, {metalness: 0.9}), brassD = M(0xa9853f, 0.4, {metalness: 0.85});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
add(new THREE.BoxGeometry(10, 0.2, 9), new THREE.MeshStandardMaterial({map: wood('#4a3022', '20,10,5', [1.5, 1.6]), roughness: 0.55}), 0, -0.1, 1.2);
// Waage: Fuß, Säule, Balken (rechts tiefer), Ketten und Schalen
const tilt = 0.085, PY = 1.62, HL = 1.15;
add(rbox(1.0, 0.09, 0.55, 0.03), brassD, 0, 0.045, 0); add(rbox(0.7, 0.06, 0.4, 0.02), brass, 0, 0.12, 0);
add(new THREE.CylinderGeometry(0.035, 0.05, PY - 0.12, 24), brass, 0, 0.12 + (PY - 0.12) / 2, 0);
add(new THREE.SphereGeometry(0.06, 24, 16), brass, 0, PY + 0.02, 0);
const beam = new THREE.Group(); beam.position.set(0, PY, 0); beam.rotation.z = -tilt; scene.add(beam);
add(new THREE.BoxGeometry(2 * HL, 0.045, 0.05), brass, 0, 0, 0, beam);
for (const s of [-1, 1]) {add(new THREE.SphereGeometry(0.04, 20, 12), brass, s * HL, 0, 0, beam);}
const ndl = add(new THREE.ConeGeometry(0.018, 0.42, 12), brassD, 0, -0.22, 0.04, beam); ndl.rotation.z = PI;
// Skala hinter der Nadel
const dial = canvasTex(512, 256, (g, w, h) => {g.fillStyle = '#efe6d2'; g.beginPath(); g.arc(w / 2, h * 1.6, h * 1.5, PI * 1.25, PI * 1.75); g.lineTo(w / 2, h * 1.6); g.fill();
  g.strokeStyle = '#3a2f25'; g.lineWidth = 4; for (let i = -6; i <= 6; i++) {const a = -PI / 2 + i * 0.065; g.beginPath(); g.moveTo(w / 2 + Math.cos(a) * h * 1.2, h * 1.6 + Math.sin(a) * h * 1.2); g.lineTo(w / 2 + Math.cos(a) * h * (i ? 1.32 : 1.42), h * 1.6 + Math.sin(a) * h * (i ? 1.32 : 1.42)); g.stroke();}});

const ends = [-1, 1].map(s => V3(s * HL * Math.cos(tilt), PY - s * HL * Math.sin(tilt), 0));
const PR = 0.46, DROP = 0.95, stack = [], chip = new THREE.CylinderGeometry(0.095, 0.095, 0.022, 40);
ends.forEach((e, j) => {const py = e.y - DROP;
  for (let i = 0; i < 3; i++) {const a = i * PI * 2 / 3 + PI / 6, p = V3(e.x + Math.cos(a) * PR * 0.92, py + 0.03, Math.sin(a) * PR * 0.92), d = p.clone().sub(e), l = d.length();
    const c = add(new THREE.CylinderGeometry(0.006, 0.006, l, 6), brassD, (e.x + p.x) / 2, (e.y + p.y) / 2, (e.z + p.z) / 2); c.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize());}
  add(new THREE.CylinderGeometry(PR, PR * 0.86, 0.05, 48), brass, e.x, py, 0);
  // Spielsteine: links 39 in drei Stapeln, rechts 44 in vier Stapeln
  const n = j ? [11, 11, 11, 11] : [13, 13, 13], mat = j ? M(0xf4f1ea, 0.35) : M(AFD, 0.3, {metalness: 0.05}), mat2 = j ? M(0xe4e0d8, 0.35) : M(0x167fc4, 0.3, {metalness: 0.05});
  const pos = j ? [[-0.13, -0.13], [0.13, -0.13], [-0.13, 0.13], [0.13, 0.13]] : [[-0.15, 0.09], [0.15, 0.09], [0, -0.16]];
  n.forEach((c, k) => {for (let i = 0; i < c; i++) {const d = add(chip, i % 2 ? mat : mat2, e.x + pos[k][0] + (R() - 0.5) * 0.008, py + 0.025 + 0.011 + i * 0.0245, pos[k][1] + (R() - 0.5) * 0.006); d.rotation.y = R();}});
  stack.push(V3(e.x, py + 0.05 + 13 * 0.029, 0));});
// Schilder vor den Schalen auf dem Tisch
const lA = label('AfD · 39', AFDS, 1.1, {ar: 6, bg: '#f4ede0'}), lB = label('Andere Fraktionen · 44', '#2a2420', 1.1, {ar: 6, bg: '#f4ede0'});
[[lA, -1.15], [lB, 1.15]].forEach(([l, x]) => {l.rotation.x = -1.2; l.position.set(x, 0.07, 0.95); scene.add(l);
  add(new THREE.BoxGeometry(1.12, 0.012, 0.21), M(0xd9cdb6, 0.8), x, 0.02, 0.88).rotation.x = -0.36;});
// Sanduhr „100 Tage“
const HG = new THREE.Group(); HG.position.set(-2.1, 0, -1.15); scene.add(HG);
for (const y of [0.03, 0.92]) add(new THREE.CylinderGeometry(0.3, 0.3, 0.06, 32), M(0x2d2019, 0.5), 0, y, 0, HG);
for (const a of [0, 1, 2, 3]) add(new THREE.CylinderGeometry(0.018, 0.018, 0.86, 10), brassD, Math.cos(a * PI / 2 + PI / 4) * 0.25, 0.475, Math.sin(a * PI / 2 + PI / 4) * 0.25, HG);
const glass = new THREE.MeshPhysicalMaterial({color: 0xffffff, roughness: 0.05, transmission: 0.92, thickness: 0.05, transparent: true, opacity: 0.35});
const pr = [[0.02, 0.06], [0.2, 0.12], [0.22, 0.28], [0.05, 0.44], [0.03, 0.475], [0.05, 0.51], [0.22, 0.67], [0.2, 0.83], [0.02, 0.89]].map(([x, y]) => new THREE.Vector2(x, y));
const gl = new THREE.Mesh(new THREE.LatheGeometry(pr, 48), glass); HG.add(gl);
const sand = M(0xe3c48e, 0.9); add(new THREE.ConeGeometry(0.19, 0.14, 40), sand, 0, 0.13, 0, HG); const st = add(new THREE.ConeGeometry(0.17, 0.16, 40), sand, 0, 0.6, 0, HG); st.rotation.x = PI;
add(new THREE.CylinderGeometry(0.004, 0.004, 0.36, 6), sand, 0, 0.3, 0, HG);
const hl = label('100 TAGE', '#2a2420', 0.62, {ar: 4, bg: '#f4ede0'}); hl.position.set(-2.1, 0.06, -0.72); hl.rotation.x = -1.2; scene.add(hl);
// Programmzettel mit rotem Stift
const sh = sheet({bg: '#f4ede0', ink: '#2a2420', box: '#5a4d40', line: 'rgba(0,0,0,.08)'}, 1.0); sh.position.set(2.15, 0.005, -0.75); sh.rotation.y = -0.18; scene.add(sh);
const p = pen(M(0xE01E2B, 0.35), M(0x222222, 0.5)); p.position.set(2.25, 0.03, -0.02); p.rotation.y = 0.45; scene.add(p);
const pts = [V3(-2.45, 0, 0.3), V3(2.7, 0, 0.0), V3(-2.4, 0.95, -1.15), V3(0, PY + 0.1, 0), V3(-1.6, 0.5, 0.4), V3(1.6, 0.3, 0.4), V3(2.6, 0, -1.4), V3(-1.2, 0.05, 1.05), V3(1.2, 0.05, 1.05)];
fitCam(cam, pts, 0, 21, {x0: 50, x1: 1030, y0: 600, y1: 1330});
await overlay('', '18,14,11', {layout: 'lay-paper', kick: 'SACHSEN-ANHALT · 100-TAGE-PLAN', hl: '#3aa6ee'});
renderer.render(scene, cam); window.ready = true;
