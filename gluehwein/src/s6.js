// Stil 6 „Nachtmarkt in der Kugel“ (Wunsch vom 03.12.2026: Stil 1, aber in einer Kugel): der nächtliche Weihnachtsmarkt als Miniatur in einer Schneekugel. Roter Faden: das rote Preisschild.
import {THREE, W, H, RED, PI, R, q, canvasTex, overlay, done, stall, person, tree, snowfall, bokehBg, woodTex, STD as M} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await overlay('dark');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(q.get('ex') || 1.0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = bokehBg('#070b18', '#16203a', 70, ['255,190,110', '140,170,255', '255,215,150']);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.18;

// Licht: kühles Mondlicht von links oben, warme Buden innen
scene.add(new THREE.HemisphereLight(0x5a74b0, 0x14141c, 0.5));
const moon = new THREE.DirectionalLight(0x9db4ff, 1.3); moon.position.set(-3, 5, 3); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); moon.shadow.bias = -0.0004; moon.shadow.normalBias = 0.01;
Object.assign(moon.shadow.camera, {left: -2, right: 2, top: 2.5, bottom: -1, near: 1, far: 12}); scene.add(moon);
const rim = new THREE.DirectionalLight(0xffc890, 0.8); rim.position.set(3, 2, -4); scene.add(rim);

// Tisch und Sockel
const table = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), M(0xffffff, {map: woodTex('#2a1a12', 'rgba(0,0,0,', 200, [3, 3]), rough: 0.5})); table.rotation.x = -PI / 2; table.receiveShadow = true; scene.add(table);
const pts = [[0, 0], [1.02, 0], [1.05, 0.04], [1.0, 0.1], [0.94, 0.42], [0.98, 0.46], [0.9, 0.5], [0, 0.5]].map(p => new THREE.Vector2(p[0], p[1]));
const base = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), M(0xffffff, {map: woodTex('#3b2216', 'rgba(10,4,0,', 200, [4, 1]), rough: 0.35})); base.castShadow = base.receiveShadow = true; scene.add(base);
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.93, 0.025, 12, 80), M(0xd8b060, {metal: 1, rough: 0.25})); ring.rotation.x = PI / 2; ring.position.y = 0.47; scene.add(ring);
const plT = canvasTex(512, 200, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); g.font = '800 120px "Inter Tight"'; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('5,00 €', w / 2, h * 0.54);});
const pl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.2, 0.03), [M(RED), M(RED), M(RED), M(RED), M(0xffffff, {map: plT, rough: 0.4}), M(RED)]); pl.position.set(0, 0.25, 0.985); pl.rotation.x = -0.12; scene.add(pl);

// Markt in der Kugel (Boden auf y = 0.5)
const C = new THREE.Group(); C.position.y = 0.5; scene.add(C);
const stones = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#2a2f3b'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 26) for (let x = (y / 26 % 2) * 14; x < w; x += 28) {const c = 64 + R() * 30; g.fillStyle = `rgb(${c},${c + 4},${c + 14})`; g.beginPath(); g.roundRect(x + 2, y + 2, 24, 22, 6); g.fill();}
  for (let i = 0; i < 700; i++) {g.fillStyle = `rgba(235,240,250,${0.3 + R() * 0.5})`; g.beginPath(); g.arc(R() * w, R() * h, 2 + R() * 6, 0, 7); g.fill();}});
const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.86, 0.86, 0.04, 96), [M(0xdfe4ee), M(0xffffff, {map: stones, rough: 0.85}), M(0xdfe4ee)]); disc.position.y = 0.0; disc.receiveShadow = true; C.add(disc);
for (let i = 0; i < 30; i++) {const a = i / 30 * PI * 2 + R() * 0.1; const s = new THREE.Mesh(new THREE.SphereGeometry(0.1 + R() * 0.07, 16, 10), M(0xe6ebf4, {rough: 0.95})); s.scale.y = 0.45; s.position.set(Math.cos(a) * 0.8, 0.02, Math.sin(a) * 0.8); s.receiveShadow = true; C.add(s);}
const warm = (x, y, z, i = 0.8, d = 0.6) => {const l = new THREE.PointLight(0xffb060, i, d, 1.6); l.position.set(x, y, z); C.add(l);};
// Glühweinbude vorn, zwei Buden schräg dahinter, Baum in der Mitte hinten
const main = stall(M, {snow: true, bulbs: true, glow: true, wood: 0x7a4c2c, roof: 0x2c4636, bulbI: 2.6, badge: false}); main.scale.setScalar(0.42); main.position.set(0, 0.02, 0.12); C.add(main);
warm(0, 0.42, 0.06, 0.9, 0.55); warm(0, 0.35, 0.45, 0.5, 0.55);
const side = (x, z, ry, sign, roof, wood) => {const s = stall(M, {snow: true, bulbs: true, glow: true, sign, roof, wood, signBg: '#3a2a20', badge: false, bulbI: 2.6}); s.position.set(x, 0.02, z); s.rotation.y = ry; s.scale.setScalar(0.34); C.add(s); warm(x, 0.35, z + 0.05, 0.6, 0.5);};
side(-0.5, -0.28, 0.6, 'Gebrannte Mandeln', 0x5a3040, 0x8a6040); side(0.5, -0.28, -0.6, 'Crêpes', 0x2e3f5e, 0x86603e);
const big = tree(M, 1.12, 0x234a35, true); big.position.set(0, 0.02, -0.46); C.add(big);
const lb = M(0xffd890, {emi: 0xffc060, emiI: 3});
for (let i = 0; i < 46; i++) {const t = R(), y = 0.2 + t * 0.85, r = (1 - t) * 0.37 + 0.03, a = R() * PI * 2; const b = new THREE.Mesh(new THREE.SphereGeometry(0.009, 8, 6), lb); b.position.set(Math.cos(a) * r, y, -0.46 + Math.sin(a) * r); C.add(b);}
warm(0, 0.55, -0.3, 0.6, 0.6);
const chain = (a, b, sag) => {for (let i = 0; i <= 14; i++) {const t = i / 14, p = a.clone().lerp(b, t); p.y -= Math.sin(t * PI) * sag; const m = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), lb); m.position.copy(p); C.add(m);}};
chain(new THREE.Vector3(-0.42, 0.52, -0.2), new THREE.Vector3(0, 1.0, -0.42), 0.08); chain(new THREE.Vector3(0.42, 0.52, -0.2), new THREE.Vector3(0, 1.0, -0.42), 0.08);
// Leute mit Bechern seitlich vor den Buden
for (const [x, z, c, h, ry] of [[-0.4, 0.42, 0x8a3a46, 0xe9e1d0, 0.4], [-0.33, 0.58, 0x3c5a7a, 0x2f4a3a, 0.2], [0.38, 0.45, 0x5a6b3a, 0xd9cfb8, -0.5], [0.5, 0.3, 0xc79a3a, 0x3a3a48, -0.4], [-0.62, 0.12, 0x4a4a6a, 0xe9e1d0, 0.8]]) {
  const p = person(M, 0.42, c, h, 0xf0c8a8, {mug: true}); p.position.set(x, 0.02, z); p.rotation.y = ry; C.add(p);}
const tbl = new THREE.Group(); tbl.position.set(0.3, 0.02, 0.6); tbl.scale.setScalar(0.42); C.add(tbl);
const tm = M(0x4a3020, {rough: 0.8}); const tt = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 28), tm); tt.position.y = 0.6; const tl = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.6, 12), tm); tl.position.y = 0.3; tbl.add(tt, tl);
// Schneeflocken in der Kugel
// Schnee und Goldflitter in der Kugel, Schneefall draußen (vorn große, unscharfe Flocken)
const snowIn = snowfall(1300, null, {sphere: 0.9, size: 0.04, opacity: 1}); snowIn.position.y = 1.04; scene.add(snowIn);
const glitter = snowfall(260, null, {sphere: 0.88, size: 0.022, opacity: 1, color: 0xffd27a}); glitter.position.y = 1.04; scene.add(glitter);
const snowOut = snowfall(1700, [-4, 4, -0.5, 4.5, -5, 1.6], {size: 0.065, opacity: 0.9}); scene.add(snowOut);
const snowNear = snowfall(70, [-1.6, 1.6, 0.6, 3.6, 3.5, 7.5], {size: 0.16, opacity: 0.55}); scene.add(snowNear);
for (const p of [snowOut, snowNear]) {const a = p.geometry.attributes.position; for (let i = 0; i < a.count; i++) {const x = a.getX(i), y = a.getY(i) - 1.04, z = a.getZ(i); if (x * x + y * y + z * z < 1.15 * 1.15) a.setY(i, -10);}}
// warmer Lichtschein hinter der Kugel und Glanz von oben
const halo = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.2), new THREE.MeshBasicMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, map: canvasTex(512, 512, (g, w, h) => {const gr = g.createRadialGradient(256, 256, 60, 256, 256, 256); gr.addColorStop(0, 'rgba(255,170,80,0.26)'); gr.addColorStop(0.45, 'rgba(255,140,60,0.22)'); gr.addColorStop(1, 'rgba(255,120,40,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);})}));
halo.position.set(0, 1.25, -1.4); scene.add(halo);
const top = new THREE.SpotLight(0xfff2e0, 3.5, 12, 0.32, 0.5, 1.2); top.position.set(0.6, 6, 2); top.target.position.set(0, 1.0, 0); scene.add(top, top.target);
const glowIn = new THREE.PointLight(0xffb060, 0.25, 1.6, 1.6); glowIn.position.set(0, 1.4, 0.3); scene.add(glowIn);
const under = new THREE.PointLight(0xffb060, 0.5, 2.5, 1.5); under.position.set(0, 0.35, 1.6); scene.add(under);
// Glas
const glass = new THREE.MeshPhysicalMaterial({color: 0xffffff, transmission: 1, roughness: 0.03, thickness: 0.15, ior: 1.2, specularIntensity: 1, envMapIntensity: 5, transparent: true, depthWrite: false});
const globe = new THREE.Mesh(new THREE.SphereGeometry(1.0, 96, 64, 0, PI * 2, 0, PI * 0.86), glass); globe.position.y = 1.04; scene.add(globe);

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 22), W / H, 0.1, 80);
cam.position.set(0, +(q.get('cy') || 3.6), +(q.get('cz') || 10.2)); cam.lookAt(0, +(q.get('ly') || 0.72), 0);
const comp = new EffectComposer(renderer); comp.setSize(W, H);
comp.addPass(new RenderPass(scene, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), +(q.get('bl') || 0.55), 0.5, 0.85)); comp.addPass(new OutputPass());
comp.render(); done();
