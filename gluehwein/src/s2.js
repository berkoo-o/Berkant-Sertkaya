// Stil 2 „Schneekugel“: die Glühweinbude in einer Glaskugel auf Holzsockel, warmes Zimmer mit unscharfen Lichtern. Roter Faden: das rote Preisschild.
import {THREE, W, H, RED, PI, R, q, canvasTex, overlay, done, stall, person, tree, snowfall, bokehBg, woodTex, badgeTex, STD as M} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await overlay('dark');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(q.get('ex') || 1.0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = bokehBg('#1a0f0c', '#2b1810', 46);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.35;

scene.add(new THREE.HemisphereLight(0xffe2c0, 0x2a1a10, 0.5));
const key = new THREE.DirectionalLight(0xffd6a8, 2.4); key.position.set(-3, 5, 4); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.01;
Object.assign(key.shadow.camera, {left: -3, right: 3, top: 3, bottom: -3, near: 1, far: 14}); scene.add(key);
const rim = new THREE.DirectionalLight(0xbcd0ff, 1.4); rim.position.set(3, 3, -4); scene.add(rim);

// Tisch
const tw = woodTex('#5a3622', 'rgba(20,8,0,', 220, [3, 3]);
const table = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), M(0xffffff, {map: tw, rough: 0.55})); table.rotation.x = -PI / 2; table.receiveShadow = true; scene.add(table);
// Sockel
const pts = [[0, 0], [1.02, 0], [1.05, 0.04], [1.0, 0.1], [0.94, 0.42], [0.98, 0.46], [0.9, 0.5], [0, 0.5]].map(p => new THREE.Vector2(p[0], p[1]));
const baseM = M(0xffffff, {map: woodTex('#3b2216', 'rgba(10,4,0,', 200, [4, 1]), rough: 0.35});
const base = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), baseM); base.castShadow = base.receiveShadow = true; scene.add(base);
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.93, 0.025, 12, 80), M(0xd8b060, {metal: 1, rough: 0.25})); ring.rotation.x = PI / 2; ring.position.y = 0.47; scene.add(ring);
// rotes Schild vorn am Sockel
const pl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.2, 0.03), [M(RED), M(RED), M(RED), M(RED), M(0xffffff, {map: canvasTex(512, 200, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); g.font = '800 120px "Inter Tight"'; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('5,00 €', w / 2, h * 0.54);}), rough: 0.4}), M(RED)]);
pl.position.set(0, 0.25, 0.985); pl.rotation.x = -0.12; pl.castShadow = true; scene.add(pl);

// Inhalt der Kugel
const C = new THREE.Group(); C.position.y = 0.5; scene.add(C);
const mound = new THREE.Mesh(new THREE.SphereGeometry(0.9, 48, 24, 0, PI * 2, 0, PI / 2), M(0xd8dde8, {rough: 0.95})); mound.scale.y = 0.16; mound.receiveShadow = true; C.add(mound);
const st = stall(M, {snow: true, bulbs: true, glow: true, wood: 0x8a5432, roof: 0x2c4a38, badge: false, bulbI: 2.2}); st.scale.setScalar(0.62); st.position.set(0, 0.1, -0.12); C.add(st);
const lamp = new THREE.PointLight(0xffb060, 0.7, 1.0, 1.5); lamp.position.set(0, 0.55, -0.05); C.add(lamp);
for (const [x, z, h] of [[-0.58, -0.25, 0.75], [0.6, -0.18, 0.62], [-0.45, 0.35, 0.4]]) {const t = tree(M, h, 0x2a5a3e, true); t.position.set(x, 0.1, z); C.add(t);}
for (const [x, z, c, ry] of [[0.42, 0.38, 0x3c5a7a, -0.5], [0.22, 0.52, 0x8a3a46, -0.2]]) {const p = person(M, 0.55, c, 0xe9e1d0, 0xf0c8a8, {mug: true}); p.position.set(x, 0.12, z); p.rotation.y = ry; C.add(p);}
const fl = snowfall(500, null, {sphere: 0.92, size: 0.028, opacity: 0.95}); fl.position.y = 1.0; scene.add(fl);
// Glas
const glass = new THREE.MeshPhysicalMaterial({color: 0xffffff, transmission: 1, roughness: 0.03, thickness: 0.15, ior: 1.2, metalness: 0, specularIntensity: 1, envMapIntensity: 1.3, transparent: true});
const globe = new THREE.Mesh(new THREE.SphereGeometry(1.0, 96, 64, 0, PI * 2, 0, PI * 0.86), glass); globe.position.y = 1.0 + 0.04; scene.add(globe);

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 22), W / H, 0.1, 80);
cam.position.set(0, +(q.get('cy') || 2.6), +(q.get('cz') || 12)); cam.lookAt(0, +(q.get('ly') || 0.75), 0);
const comp = new EffectComposer(renderer); comp.setSize(W, H);
comp.addPass(new RenderPass(scene, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.45, 0.5, 0.85)); comp.addPass(new OutputPass());
comp.render(); done();
