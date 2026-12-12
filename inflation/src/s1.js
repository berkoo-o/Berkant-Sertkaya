// Stil 1 „Kassenband“: fotorealistisch, Supermarktkasse aus Kundensicht, Tiefenunschärfe. Roter Faden: der rote Warentrenner.
import {THREE, W, H, RED, PI, R, rbox, canvasTex, T, overlay, done, product} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const q = new URLSearchParams(location.search);
await overlay('dark');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = +(q.get('ex') || 1.0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xdfe3ea);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.3;
const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 30), W / H, 0.02, 30);
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, map: o.map || null, roughness: o.rough ?? 0.55, metalness: o.metal ?? 0, transparent: !!o.transparent, opacity: o.opacity ?? 1, emissive: o.emi ?? 0, emissiveMap: o.emiMap || null, emissiveIntensity: o.emiI ?? 1});
const add = (geo, mat, x = 0, y = 0, z = 0, par = scene) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};
const steel = M(0xc9ced6, {metal: 1, rough: 0.32}), lam = M(0xd9d6cf, {rough: 0.6}), dark = M(0x2b2d31, {rough: 0.5});

// Licht wie im Supermarkt: kühles, helles Deckenlicht
scene.add(new THREE.HemisphereLight(0xf4f8ff, 0x8a8478, 0.45));
const key = new THREE.DirectionalLight(0xfff8ef, 3.2); key.position.set(-0.9, 2.0, 0.7); key.target.position.set(0, 0, -0.6); key.castShadow = true;
key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 3; key.shadow.bias = -0.0003; key.shadow.normalBias = 0.01; Object.assign(key.shadow.camera, {left: -1.2, right: 1.2, top: 1.4, bottom: -1.4, near: 0.5, far: 5}); scene.add(key, key.target);
const back = new THREE.DirectionalLight(0xe8f0ff, 1.3); back.position.set(0.8, 1.6, -2.5); scene.add(back);

// Kassentisch und Band
add(new THREE.BoxGeometry(2.2, 0.9, 3.4), lam, 0, -0.45 + 0.03, -0.6);
const beltT = canvasTex(64, 256, (g, w, h) => {g.fillStyle = '#26272b'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 8) {g.fillStyle = 'rgba(255,255,255,0.07)'; g.fillRect(0, y, w, 2); g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(0, y + 2, w, 2);}}, {rep: [1, 18]});
const belt = add(new THREE.BoxGeometry(0.44, 0.02, 2.3), M(0xffffff, {map: beltT, rough: 0.82}), 0, 0.038, -0.3);
for (const s of [-1, 1]) {add(rbox(0.035, 0.03, 2.6, 0.008), steel, s * 0.2375, 0.058, -0.42);}
add(new THREE.CylinderGeometry(0.02, 0.02, 0.44, 24), steel, 0, 0.032, -1.45).rotation.z = PI / 2;
add(new THREE.BoxGeometry(0.5, 0.012, 0.16), steel, 0, 0.044, -1.56);
add(new THREE.BoxGeometry(0.34, 0.006, 0.26), M(0x0b0d10, {rough: 0.05, metal: 0.2}), 0, 0.048, -1.8);   // Scannerglas
add(new THREE.BoxGeometry(0.5, 0.012, 0.6), steel, 0, 0.042, -2.2);
// Kundenanzeige am Mast
const disp = canvasTex(512, 160, (g, w, h) => {g.fillStyle = '#05100d'; g.fillRect(0, 0, w, h); g.shadowColor = '#6ef0c8'; g.shadowBlur = 14;
  T(g, 'SUMME', 28, h / 2, '600 46px "Inter Tight"', '#6ef0c8', 'left'); T(g, '100,00 €', w - 26, h / 2, '800 76px "Inter Tight"', '#8ffadb', 'right');});
add(new THREE.CylinderGeometry(0.012, 0.012, 0.5, 16), dark, 0.36, 0.28, -1.6);
const D = new THREE.Group(); D.position.set(0.31, 0.56, -1.6); D.rotation.y = 0.35; scene.add(D);
add(rbox(0.26, 0.095, 0.04, 0.01), dark, 0, 0, 0, D);
add(new THREE.PlaneGeometry(0.235, 0.073), new THREE.MeshBasicMaterial({map: disp, toneMapped: false}), 0, 0, 0.0205, D);
// Kartenterminal rechts
const term = new THREE.Group(); term.position.set(0.42, 0.04, -0.95); term.rotation.y = -0.5; scene.add(term);
add(new THREE.CylinderGeometry(0.04, 0.05, 0.05, 24), dark, 0, 0.025, 0, term);
const tb = new THREE.Group(); tb.position.set(0, 0.07, 0); tb.rotation.x = -0.75; term.add(tb);
add(rbox(0.085, 0.17, 0.03, 0.012), M(0x3a3d44, {rough: 0.45}), 0, 0.04, 0, tb);
const tscr = canvasTex(256, 384, (g, w, h) => {g.fillStyle = '#0e1d2b'; g.fillRect(0, 0, w, h); T(g, 'Bitte Karte', w / 2, 70, '600 34px Poppins', '#cfe4ff'); T(g, 'auflegen', w / 2, 112, '600 34px Poppins', '#cfe4ff');
  g.strokeStyle = '#7fb6ff'; g.lineWidth = 8; for (let i = 0; i < 3; i++) {g.beginPath(); g.arc(w / 2, 250, 30 + i * 28, -PI * 0.3, PI * 0.3); g.stroke();}});
add(new THREE.PlaneGeometry(0.066, 0.075), new THREE.MeshBasicMaterial({map: tscr, toneMapped: false}), 0, 0.08, 0.0155, tb);
for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) add(rbox(0.018, 0.011, 0.006, 0.002), M(r === 3 ? [0x2d6, 0xdc3, 0x888][c] : 0xd8dbe0, {rough: 0.4}), -0.022 + c * 0.022, 0.017 - r * 0.016, 0.017, tb);
// Quengelware links
const shelf = new THREE.Group(); shelf.position.set(-0.62, 0.03, -1.15); shelf.rotation.y = 0.25; scene.add(shelf);
add(new THREE.BoxGeometry(0.3, 0.75, 0.22), M(0x3d4250, {rough: 0.6}), 0, 0.375, 0, shelf);
for (let r = 0; r < 4; r++) for (let i = 0; i < 6; i++) add(rbox(0.04, 0.1, 0.05, 0.006), M([0x2f7fe0, 0xf2c230, 0x41b36a, 0xf08a2b, 0x8c5bd6, 0x22a6b3][(i + r * 2) % 6], {rough: 0.4}), -0.11 + i * 0.044, 0.1 + r * 0.17, 0.09, shelf);

// unscharfer Supermarkt im Hintergrund
const bg = canvasTex(2048, 1024, (g, w, h) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = '#f3f4f6'; x.fillRect(0, 0, w, h * 0.3); for (let i = 0; i < 7; i++) {x.fillStyle = '#ffffff'; x.fillRect(80 + i * 300, 40 + (i % 2) * 30, 220, 26);}
  x.fillStyle = '#cfd3da'; x.fillRect(0, h * 0.3, w, h * 0.7);
  for (let s = 0; s < 5; s++) {const sx = s * 430 - 40; x.fillStyle = '#e9ecf0'; x.fillRect(sx, h * 0.3, 380, h * 0.62);
    for (let r = 0; r < 5; r++) {x.fillStyle = '#a9afb8'; x.fillRect(sx, h * 0.33 + r * 120 + 96, 380, 12);
      for (let i = 0; i < 9; i++) {x.fillStyle = ['#2f7fe0', '#f2c230', '#41b36a', '#f08a2b', '#8c5bd6', '#22a6b3', '#f5f0e6', '#2d3a8c', '#9bd14a'][Math.floor(R() * 9)]; x.fillRect(sx + 8 + i * 41, h * 0.33 + r * 120 + 20 + R() * 20, 34, 80);}}
    x.fillStyle = ['#1f5fc4', '#f2c230', '#2e9a5a', '#1f5fc4', '#f08a2b'][s]; x.fillRect(sx + 90, h * 0.17, 200, 70);}
  x.fillStyle = '#b9bec6'; x.fillRect(0, h * 0.92, w, h * 0.08);
  g.filter = 'blur(16px)'; g.drawImage(c, 0, 0); g.filter = 'none';
  for (let i = 0; i < 24; i++) {g.fillStyle = `rgba(255,255,255,${0.15 + R() * 0.25})`; g.beginPath(); g.arc(R() * w, R() * h * 0.35, 20 + R() * 40, 0, 7); g.fill();}
});
add(new THREE.PlaneGeometry(9, 4.5), new THREE.MeshBasicMaterial({map: bg, toneMapped: false, color: 0xe8e8e8}), 0, 1.0, -5.5).castShadow = false;

// Einkauf: vorne (bei der Kasse) das, was die 100 € noch zahlen, hinter dem roten Trenner der Rest
const items = [['milch', -0.135, -1.2, 0.25], ['saft', -0.045, -1.24, -0.15], ['brot', 0.11, -1.17, 0.45], ['eier', -0.06, -0.98, 0.06], ['nudeln', 0.15, -0.95, -0.3],
  ['butter', -0.14, -0.79, 0.35], ['oel', 0.02, -0.8, 0], ['apfel', 0.12, -0.72, 0], ['kaffee', -0.09, -0.3, 0.18], ['kaese', 0.1, -0.27, -0.5]];
for (const [k, x, z, ry] of items) {const p = product(k, M); p.position.set(x, 0.048, z); p.rotation.y = ry; scene.add(p);}
// roter Warentrenner
const sh = new THREE.Shape(); sh.moveTo(-0.022, 0); sh.lineTo(0.022, 0); sh.lineTo(0, 0.034); sh.closePath();
const divT = canvasTex(1024, 96, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); T(g, 'NÄCHSTER KUNDE', w / 2, h / 2 + 2, '800 58px "Inter Tight"', '#fff');});
const dv = new THREE.Group(); dv.position.set(0, 0.048, -0.52); dv.rotation.y = 0.04; scene.add(dv);
const prism = add(new THREE.ExtrudeGeometry(sh, {depth: 0.4, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 2}), M(RED, {rough: 0.5}), 0.2, 0, 0, dv); prism.rotation.y = -PI / 2;
const lab = add(new THREE.PlaneGeometry(0.36, 0.0185), M(0xffffff, {map: divT, rough: 0.35}), 0, 0.0172, 0.0122, dv); lab.rotation.x = -Math.atan2(0.022, 0.034); lab.position.set(0, 0.0187, 0.0136);

cam.position.set(+(q.get('cx') ?? 0.3), +(q.get('cy') ?? 0.45), +(q.get('cz') ?? 0.95)); cam.lookAt(+(q.get('lx') ?? -0.02), +(q.get('ly') ?? 0.02), +(q.get('lz') ?? -0.6));
const comp = new EffectComposer(renderer); comp.setSize(W, H); comp.addPass(new RenderPass(scene, cam));
const focusD = cam.position.distanceTo(new THREE.Vector3(0, 0.08, -0.85));
if (q.get('dof') !== '0') comp.addPass(new BokehPass(scene, cam, {focus: +(q.get('f') || focusD), aperture: +(q.get('ap') || 0.006), maxblur: 0.006}));
comp.addPass(new OutputPass());
comp.render(); done();
