// Stil 1 „Nacht-Miniatur“: Weihnachtsmarkt als Tilt-Shift-Modell bei Nacht, Schnee, warme Lichterketten. Roter Faden: das rote Preisschild.
import {THREE, W, H, RED, PI, R, q, canvasTex, overlay, done, stall, person, tree, snowfall, STD as M, signTex} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await overlay('dark');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(q.get('ex') || 1.0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0b1224); scene.fog = new THREE.Fog(0x0b1224, 6, 13);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.12;

// Licht: kühles Mondlicht, warme Buden
scene.add(new THREE.HemisphereLight(0x5a74b0, 0x1a1a24, 0.55));
const moon = new THREE.DirectionalLight(0x9db4ff, 1.1); moon.position.set(-3, 5, 2); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); moon.shadow.bias = -0.0004; moon.shadow.normalBias = 0.02;
Object.assign(moon.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 14}); scene.add(moon);
const warm = (x, y, z, i = 3, d = 2.2) => {const l = new THREE.PointLight(0xffb060, i, d, 1.6); l.position.set(x, y, z); scene.add(l); return l;};

// Boden: Kopfsteinpflaster mit Schnee
const ground = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#2a2f3b'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 32) for (let x = (y / 32 % 2) * 18; x < w; x += 36) {const c = 60 + R() * 30; g.fillStyle = `rgb(${c},${c + 4},${c + 14})`; g.beginPath(); g.roundRect(x + 2, y + 2, 32, 28, 8); g.fill();}
  for (let i = 0; i < 900; i++) {g.fillStyle = `rgba(235,240,250,${0.25 + R() * 0.5})`; g.beginPath(); g.arc(R() * w, R() * h, 2 + R() * 7, 0, 7); g.fill();}}, {rep: [6, 6]});
const fl = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), M(0xffffff, {map: ground, rough: 0.85})); fl.rotation.x = -PI / 2; fl.receiveShadow = true; scene.add(fl);
// Schneewehen am Rand
for (let i = 0; i < 26; i++) {const a = R() * PI * 2, d = 2.6 + R() * 2; const s = new THREE.Mesh(new THREE.SphereGeometry(0.3 + R() * 0.3, 20, 12), M(0xe8eef8, {rough: 0.95})); s.scale.y = 0.35; s.position.set(Math.cos(a) * d * 1.2, 0, Math.sin(a) * d - 1.2); s.receiveShadow = true; scene.add(s);}

// Buden: Glühwein vorn in der Mitte, zwei weitere schräg dahinter
const main = stall(M, {snow: true, bulbs: true, glow: true, wood: 0x7a4c2c, roof: 0x2c4636}); scene.add(main); warm(0, 1.05, -0.2, 2.2, 1.6); warm(0, 0.8, 0.9, 1.6, 1.8);
const side = (x, z, ry, sign, roof, wood) => {const s = stall(M, {snow: true, bulbs: true, glow: true, sign, roof, wood, signBg: '#3a2a20', badge: false}); s.position.set(x, 0, z); s.rotation.y = ry; s.scale.setScalar(0.92); scene.add(s); warm(x, 0.85, z + 0.1, 2.6, 1.8);};
side(-1.55, -1.5, 0.55, 'Gebrannte Mandeln', 0x5a3040, 0x8a6040); side(1.55, -1.5, -0.55, 'Crêpes', 0x2e3f5e, 0x86603e);
// großer Baum hinten mit Lichtern
const big = tree(M, 2.6, 0x234a35, true); big.position.set(0, 0, -3.1); scene.add(big);
const lb = M(0xffd890, {emi: 0xffc060, emiI: 3});
for (let i = 0; i < 70; i++) {const t = R(), y = 0.4 + t * 1.9, r = (1 - t) * 0.85 + 0.06, a = R() * PI * 2; const b = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), lb); b.position.set(Math.cos(a) * r, y, -3.1 + Math.sin(a) * r); scene.add(b);}
warm(0, 1.3, -2.4, 2, 2.5);
// Lichterketten von den Buden zum Baum
const chain = (a, b, sag) => {for (let i = 0; i <= 18; i++) {const t = i / 18, p = a.clone().lerp(b, t); p.y -= Math.sin(t * PI) * sag; const m = new THREE.Mesh(new THREE.SphereGeometry(0.016, 8, 6), lb); m.position.copy(p); scene.add(m);}};
chain(new THREE.Vector3(-1.35, 1.5, -1.3), new THREE.Vector3(0, 2.3, -2.9), 0.25); chain(new THREE.Vector3(1.35, 1.5, -1.3), new THREE.Vector3(0, 2.3, -2.9), 0.25);
// Leute mit Bechern (seitlich, nie vor der Theke)
for (const [x, z, c, h, ry] of [[-0.85, 0.6, 0x8a3a46, 0xe9e1d0, 0.4], [-0.78, 0.95, 0x3c5a7a, 0x2f4a3a, 0.2], [0.84, 0.62, 0x5a6b3a, 0xd9cfb8, -0.5], [1.12, 1.0, 0xc79a3a, 0x3a3a48, -0.3], [-1.6, -0.3, 0x4a4a6a, 0xe9e1d0, 0.8], [1.7, -0.2, 0x7a4a6a, 0xe9e1d0, -0.9]]) {
  const p = person(M, 1.05, c, h, 0xf0c8a8, {mug: true}); p.position.set(x, 0, z); p.rotation.y = ry; scene.add(p);}
// Stehtisch rechts vorn
const tbl = new THREE.Group(); tbl.position.set(1.0, 0, 0.15); scene.add(tbl);
const tm = M(0x4a3020, {rough: 0.8}); const tt = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 28), tm); tt.position.y = 0.6; const tl = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.6, 12), tm); tl.position.y = 0.3; tbl.add(tt, tl); tt.castShadow = tl.castShadow = true;
// Schneefall
scene.add(snowfall(700, [-3, 3, 0, 3.2, -3.5, 2.5], {size: 0.035, opacity: 0.85}));

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 38), W / H, 0.1, 40);
cam.position.set(0, +(q.get('cy') || 3.3), +(q.get('cz') || 5.0)); cam.lookAt(0, +(q.get('ly') || 0.8), -0.3);
const comp = new EffectComposer(renderer); comp.setSize(W, H);
comp.addPass(new RenderPass(scene, cam));
comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.55, 0.5, 0.82));
const fd = cam.position.distanceTo(new THREE.Vector3(0, 0.6, 0.3));
comp.addPass(new BokehPass(scene, cam, {focus: fd, aperture: +(q.get('ap') || 0.006), maxblur: 0.012}));
comp.addPass(new OutputPass());
comp.render(); done();
