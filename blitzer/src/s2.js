// Stil 2 „Klemmbausteine“: alles aus glänzenden Spielzeug-Bausteinen mit Noppen auf einer grünen Grundplatte (ohne Markenlogo).
import {THREE, PI, setup, fitCam, boxPts, rbox, glowSprite, FRAME, R, RED} from './common.js';
import {overlay} from './ov.js';
import {buildStreet} from './street.js';
import {makeK} from './kgen.js';
const BG = '226,232,238';
document.body.style.background = 'radial-gradient(ellipse 110% 70% at 50% 50%,#f4f6f9 0%,#dfe5ec 60%,#c9d1db 100%)';
await overlay('light', BG);
const {renderer, scene, cam, key, hemi} = setup({env: 0.55, key: 2.2, hemi: 0.6, shadowR: 3, exposure: 0.92});
const P = 0.08, SH = 0.018, studGeo = new THREE.CylinderGeometry(0.026, 0.026, SH, 20);
const _m = {}; const plastic = (c, o = {}) => _m[c + (o.metal ? 'm' : '')] || (_m[c + (o.metal ? 'm' : '')] = new THREE.MeshPhysicalMaterial({color: c, roughness: o.metal ? 0.25 : 0.3, metalness: o.metal ? 0.7 : 0, clearcoat: 0.6, clearcoatRoughness: 0.18}));
const studs = {}; const stud = (col, x, y, z) => (studs[col] ||= []).push([x, y, z]);
function studTop(m, w, d, col) {const nx = Math.max(1, Math.round(w / P)), nz = Math.max(1, Math.round(d / P)); const p = new THREE.Vector3();
  for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) {p.set(-w / 2 + (i + 0.5) * w / nx, m.geometry.parameters?.height / 2 || 0, -d / 2 + (k + 0.5) * d / nz); m.updateWorldMatrix(true, false); const wp = p.clone().applyMatrix4(m.matrixWorld); stud(col, wp.x, wp.y + SH / 2, wp.z);}}
const C = {grass: 0x4ea84a, walk: 0xb9bec7, road: 0x5c6068, line: 0xf4f4f0, pillar: 0xe9ebee, dark: 0x2b2d33, glass: 0x9fd3f0, tire: 0x1f2024, light: 0xfff3a0, tail: 0xf28c28,
  skin: 0xf5c84a, carA: 0x3a7bd5, carB: 0x58b48c, carC: 0xf2c230, pole: 0x8a8f98, ring: '#d9534f', house: [0xf2a35e, 0xe9e2d0, 0x7fb3e0], roof: [0x8a5a3a, 0x3f6f9f],
  win: '#2f5d8a', winFrame: '#ffffff', rathaus: 0xf1ede4, rathausTrim: 0xffffff, rathausRoof: 0x3f8a6a, ink: '#2b2d33', door: 0x7a4a2a, bush: 0x2f8f45, lamp: 0xfff3a0,
  pants: 0x2b4f8a, shirt: 0xe9623a, hair: 0x5a3a20, bike: 0xf2c230};
const K = makeK(scene, {C, round: 0.35, coinH: 0.02,
  mat: (c, o) => plastic(c), glass: c => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.05, transmission: 0.6, thickness: 0.05, transparent: true, opacity: 0.75, clearcoat: 1}),
  boxGeo: (w, h, d, o) => rbox(w, h, d, 0.006, 2),
  afterBox: (K, p, m, w, h, d, col, x, y0, z, o) => {
    // Fugen: hohe Teile aus übereinander gesetzten Steinen
    if (!o.flat && !o.glass && h > 0.14) {m.visible = false; const n = Math.round(h / 0.096); for (let i = 0; i < n; i++) {const b = K.add(p, rbox(w, h / n - 0.003, d, 0.006, 2), plastic(col), x, y0 + (i + 0.5) * h / n, z);}}
    if (!o.flat && !o.glass) {p.updateWorldMatrix(true, true); const top = new THREE.Vector3(x, y0 + h, z); const nx = Math.max(1, Math.round(w / P)), nz = Math.max(1, Math.round(d / P));
      for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) {const v = new THREE.Vector3(x - w / 2 + (i + 0.5) * w / nx, y0 + h + SH / 2, z - d / 2 + (k + 0.5) * d / nz).applyMatrix4(p.matrixWorld); stud(col, v.x, v.y, v.z);}}},
  afterCyl: (K, p, m, r, h, col, o) => {if (o.axis === 'z') {const hub = K.add(p, new THREE.CylinderGeometry(r * 0.55, r * 0.55, h + 0.006, 20), plastic(0xc9ced6), m.position.x, m.position.y, m.position.z); hub.rotation.x = PI / 2;}},
  ballGeo: r => new THREE.CylinderGeometry(r, r * 1.05, r * 1.3, 20),
  base: (K, w, d) => {K.add(K.root, rbox(w + 0.1, 0.05, d + 0.1, 0.01, 2), plastic(0x3d8f3c), 0, -0.025, 0);
    for (let x = -w / 2 + P / 2; x < w / 2; x += P) for (let z = -d / 2 + P / 2; z < d / 2; z += P) stud(0x3d8f3c, x, SH / 2, z);},
  tree: (K, p, x, z, s) => {K.add(p, new THREE.CylinderGeometry(0.03 * s, 0.03 * s, 0.14 * s, 16), plastic(0x7a4a2a), x, 0.03 + 0.07 * s, z);
    for (const [y, r] of [[0.14, 0.15], [0.26, 0.115], [0.37, 0.08]]) K.add(p, new THREE.ConeGeometry(r * s, 0.17 * s, 24), plastic(0x2f8f45), x, 0.03 + (y + 0.08) * s, z);},
  coin: (K, p, x, y, z, o) => {const m = K.add(p, new THREE.CylinderGeometry(0.045, 0.045, 0.018, 24), plastic(0xe8b931, {metal: 1}), x, y + 0.009, z); return m;},
  flash: (K, p, x, y, z) => {const m = K.add(p, new THREE.CylinderGeometry(0.04, 0.04, 0.03, 24), new THREE.MeshPhysicalMaterial({color: RED, emissive: RED, emissiveIntensity: 1.2, roughness: 0.1, transmission: 0.3, clearcoat: 1}), x, y, z); m.rotation.z = PI / 2;
    const s = glowSprite('255,30,45', 1.0, 1); s.position.set(x + 0.07, y, z + 0.05); p.add(s); const L = new THREE.PointLight(0xff2035, 5, 1.6, 1.4); L.position.set(x + 0.2, y - 0.1, z + 0.18); p.add(L);}});
buildStreet(K);
for (const [col, arr] of Object.entries(studs)) {const im = new THREE.InstancedMesh(studGeo, plastic(+col), arr.length); const M = new THREE.Matrix4(); arr.forEach(([x, y, z], i) => {M.makeTranslation(x, y, z); im.setMatrixAt(i, M);}); im.castShadow = im.receiveShadow = true; scene.add(im);}
fitCam(cam, boxPts(...FRAME), 18, 30, {y0: 545, y1: 1365});
renderer.render(scene, cam); window.ready = true;
