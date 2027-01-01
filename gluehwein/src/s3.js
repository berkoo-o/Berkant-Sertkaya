// Stil 3 „Holzspielzeug“: gedrechselte, lackierte Holzfiguren wie aus der Spielzeugkiste, Holztisch, Kerzenlicht, geringe Schärfentiefe. Roter Faden: das rote Preisschild.
import {THREE, W, H, RED, PI, R, q, canvasTex, overlay, done, stall, tree, bokehBg, woodTex, STD as M} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await overlay('dark');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(q.get('ex') || 1.05);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = bokehBg('#24160e', '#3a2616', 34);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.45;
scene.add(new THREE.HemisphereLight(0xfff0dc, 0x3a2414, 0.6));
const key = new THREE.DirectionalLight(0xffe2bc, 2.6); key.position.set(-2.5, 4, 3); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 4; key.shadow.bias = -0.0003; key.shadow.normalBias = 0.01;
Object.assign(key.shadow.camera, {left: -3, right: 3, top: 3, bottom: -3, near: 1, far: 14}); scene.add(key);
const candle = new THREE.PointLight(0xffa850, 2.5, 4, 1.5); candle.position.set(1.6, 1.0, -0.6); scene.add(candle);

// Holz roh (Buche) und lackiert (seidenmatt)
const beech = M(0xffffff, {map: woodTex('#d9b48a', 'rgba(120,70,30,', 140, [1, 1]), rough: 0.6});
const lack = c => M(c, {rough: 0.32});
const table = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), M(0xffffff, {map: woodTex('#a8784c', 'rgba(60,30,10,', 240, [5, 5]), rough: 0.5})); table.rotation.x = -PI / 2; table.receiveShadow = true; scene.add(table);

// Bude aus Holz
const st = stall(M, {woodMat: beech, roofMat: lack(0x2e5a44), innerMat: lack(0x6a3a26), topMat: lack(0xe8dcc0), gableMat: lack(0xe8dcc0), wood: 0xd9b48a, signBg: '#2e5a44', signFg: '#f6ecd6', starMat: M(0xe0b050, {metal: 0.7, rough: 0.3}), vendor: false}); scene.add(st);
// gedrechselte Figur (Verkäufer und Gäste)
function figure(coat, hat, o = {}) {
  const G = new THREE.Group();
  const prof = [[0, 0], [0.13, 0], [0.135, 0.02], [0.11, 0.06], [0.085, 0.3], [0.07, 0.36], [0.08, 0.4], [0, 0.4]].map(p => new THREE.Vector2(p[0], p[1]));
  const add = (geo, mat, y) => {const m = new THREE.Mesh(geo, mat); m.position.y = y; m.castShadow = m.receiveShadow = true; G.add(m); return m;};
  add(new THREE.LatheGeometry(prof, 40), lack(coat), 0);
  add(new THREE.CylinderGeometry(0.075, 0.08, 0.03, 32), lack(0xf3ead6), 0.4);
  add(new THREE.SphereGeometry(0.075, 32, 20), beech, 0.49);
  add(new THREE.ConeGeometry(0.075, 0.14, 32), lack(hat), 0.6);
  add(new THREE.SphereGeometry(0.022, 16, 12), lack(0xf3ead6), 0.675);
  for (const s of [-1, 1]) add(new THREE.SphereGeometry(0.008, 10, 8), lack(0x2a1a12), 0.5).position.set(s * 0.025, 0.5, 0.068);
  add(new THREE.SphereGeometry(0.014, 12, 8), lack(0xd98a7a), 0.475).position.set(0, 0.475, 0.07);
  if (o.mug) {const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.028, 0.06, 20), lack(0xf3ead6)); m.position.set(0.07, 0.27, 0.09); m.castShadow = true; G.add(m);}
  return G;
}
const v = figure(0xd9a03a, 0x2e5a44); v.position.set(-0.05, 0.04, -0.02); v.scale.setScalar(1.3); scene.add(v);
for (const [x, z, c, h, ry] of [[-0.9, 0.6, 0x3b5f8a, 0xe8dcc0, 0.5], [0.88, 0.62, 0x2e5a44, 0xe8dcc0, -0.5], [1.12, 0.05, 0x8a5a9a, 0x3b5f8a, -0.7]]) {const f = figure(c, h, {mug: true}); f.position.set(x, 0, z); f.rotation.y = ry; f.scale.setScalar(1.2); scene.add(f);}
// Holzbäume (gestufte Scheiben)
function woodTree(h, col) {const G = new THREE.Group(); const tm = new THREE.Mesh(new THREE.CylinderGeometry(0.03 * h, 0.04 * h, 0.2 * h, 16), beech); tm.position.y = 0.1 * h; G.add(tm);
  for (let i = 0; i < 6; i++) {const r = (0.34 - i * 0.05) * h; const d = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.55, r, 0.13 * h, 40), lack(col)); d.position.y = (0.2 + i * 0.12) * h; G.add(d);}
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.035 * h, 16, 12), M(0xe0b050, {metal: 0.7, rough: 0.3})); tip.position.y = 0.95 * h; G.add(tip);
  G.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true;}); return G;}
for (const [x, z, h, c] of [[-1.05, -0.35, 1.1, 0x2e5a44], [1.0, -0.6, 0.9, 0x3d6b4e], [-1.35, 0.3, 0.6, 0x3d6b4e]]) {const t = woodTree(h, c); t.position.set(x, 0, z); scene.add(t);}
// Kerze rechts hinten
const cd = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.6, 32), M(0xf3ead6, {rough: 0.7})); cd.position.set(1.6, 0.3, -0.6); scene.add(cd);
const flame = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 12), new THREE.MeshBasicMaterial({color: 0xffd080})); flame.scale.y = 2; flame.position.set(1.6, 0.66, -0.6); scene.add(flame);

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 30), W / H, 0.1, 60);
cam.position.set(+(q.get('cx') || -0.9), +(q.get('cy') || 2.3), +(q.get('cz') || 7.6)); cam.lookAt(0, +(q.get('ly') || 0.75), 0);
const comp = new EffectComposer(renderer); comp.setSize(W, H);
comp.addPass(new RenderPass(scene, cam));
comp.addPass(new BokehPass(scene, cam, {focus: cam.position.distanceTo(new THREE.Vector3(0, 0.6, 0.3)), aperture: +(q.get('ap') || 0.012), maxblur: 0.014}));
comp.addPass(new OutputPass()); comp.render(); done();
