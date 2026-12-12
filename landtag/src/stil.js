// Stiltest „Ministerpräsidentenwahl Sachsen-Anhalt“ (08.12.2026): ein vereinfachter Plenarsaal mit 83 Plätzen im Halbkreis,
// Rednerpult, Präsidium, Anzeigetafel, Notausgang mit Feuermelder und Blitzleuchte (Rot = roter Faden, nur der Feueralarm).
// Drei Looks mit derselben Geometrie: 1 Architekturmodell (weiß, Birkensperrholz, Tageslicht), 2 Wahlabend-Grafik (dunkles Studio, Glas, Neon),
// 3 Nachtmodell (Modell auf dunkler Platte mit LED-Kante, kühles Licht von rechts, warme Lampen, unscharfes Regal).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

const Q = new URLSearchParams(location.search), ST = +(Q.get('s') || 1), MO = +(Q.get('m') || 1);
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '800 96px "Inter Tight"'].map(f => document.fonts.load(f)));
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------ renderer and scene
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const rbox = (w, h, d, r = 0.02) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)));
const add = (par, geo, m, x = 0, y = 0, z = 0, sh = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};

// ------------------------------------------------------------------ the three looks
const wood = (base, line) => tex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) {g.strokeStyle = line; g.globalAlpha = 0.05 + R() * 0.08; g.lineWidth = 1 + R() * 3; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (R() - 0.5) * 20, w * 0.7, y + (R() - 0.5) * 20, w, y + (R() - 0.5) * 14); g.stroke();} g.globalAlpha = 1;});
const grid = () => tex(512, 512, (g, w, h) => {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3fb8ff'; g.lineWidth = 2; for (let i = 0; i <= 8; i++) {g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke();}});
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.85, ...o});
const glow = (c, k = 1.5) => new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: k, roughness: 0.5});
const S = {
  1: {light: true, bloom: 0, exp: 0.95, env: 0.45,
    bg: (g, w, h) => {const r = g.createRadialGradient(w / 2, h * 0.47, 80, w / 2, h * 0.47, h * 0.75); r.addColorStop(0, '#f7f4ef'); r.addColorStop(0.6, '#e9e4db'); r.addColorStop(1, '#d6cfc3'); g.fillStyle = r; g.fillRect(0, 0, w, h);},
    floor: std(0xffffff, {map: wood('#e9d7b4', '#b48a55')}), base: std(0xddc79e, {map: wood('#dcc59c', '#a87d4a')}), wall: std(0xf4f1ec), trim: std(0xe2ddd4), tier: std(0xedeae4), desk: std(0xffffff, {map: wood('#eedcbb', '#c09868')}),
    carpet: std(0x93a7dc, {roughness: 0.95}), wains: std(0xffffff, {map: wood('#e3cba0', '#a87d4a')}),
    seat: std(0x5f7cc4, {roughness: 0.7}), seatOn: std(0xf4b42e, {roughness: 0.55, emissive: 0xf4b42e, emissiveIntensity: 0.22}),
    fig: () => std([0x6f8fd8, 0xf29a76, 0x8fcaa6, 0xbf9be6, 0xf1cf5e, 0x56688f, 0xe9a8c2, 0x6cc0c6, 0x9a8f7c][Math.floor(R() * 9)], {roughness: 0.75}),
    skin: () => std([0xf3d2b4, 0xe5b892, 0xc99a72, 0x9c6c4c][Math.floor(R() * 4)], {roughness: 0.7}), pres: std(0xffffff, {map: wood('#e2c79a', '#a87d4a')}), presFront: std(0x6a86cf, {roughness: 0.7}),
    glass: std(0xcfe2ee, {transparent: true, opacity: 0.45, roughness: 0.1}), win: std(0xa9d2f0, {roughness: 0.15, emissive: 0x9fd0ff, emissiveIntensity: 0.25}), board: ['#ffffff', '#1b1b22', '#8a8478'],
    plant: std(0x6fb36c), pot: std(0xd9946c), beaconOff: std(0x7a2a2e), folders: [0x6f8fd8, 0xf1cf5e, 0x8fcaa6, 0xf29a76, 0xbf9be6, 0xffffff],
    lights() {scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8478, 0.75)); const k = new THREE.DirectionalLight(0xfff0dc, 3.1); k.position.set(-3.6, 5.2, 3.0); return k;}, alarmK: 16},
  2: {light: false, bloom: 0.95, exp: 1.05, env: 0.35,
    bg: (g, w, h) => {const r = g.createRadialGradient(w / 2, h * 0.5, 60, w / 2, h * 0.5, h * 0.8); r.addColorStop(0, '#13214a'); r.addColorStop(0.5, '#0a1230'); r.addColorStop(1, '#03050d'); g.fillStyle = r; g.fillRect(0, 0, w, h);
      g.globalAlpha = 0.5; for (let i = 0; i < 120; i++) {g.fillStyle = '#6fd2ff'; g.fillRect(R() * w, R() * h, 2, 2);} g.globalAlpha = 1;},
    floor: std(0x070c1c, {roughness: 0.28, metalness: 0.5, emissive: 0xffffff, emissiveMap: (() => {const t = grid(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 4); return t;})(), emissiveIntensity: 0.18}),
    base: std(0x0a1124, {roughness: 0.3, metalness: 0.5}), wall: std(0x0e1834, {roughness: 0.25, metalness: 0.4, transparent: true, opacity: 0.88}), trim: glow(0x46c8ff, 1.2), tier: std(0x111c3a, {roughness: 0.3, metalness: 0.4}),
    desk: std(0x18274f, {roughness: 0.3, metalness: 0.45}), seat: std(0x22345f, {roughness: 0.4, metalness: 0.3}), seatOn: glow(0x8fe6ff, 2.2), fig: () => std(0x2a3c6e, {roughness: 0.35, metalness: 0.3, emissive: 0x0d2050, emissiveIntensity: 0.6}),
    skin: () => std(0x3a5590, {roughness: 0.3, metalness: 0.3, emissive: 0x15306a, emissiveIntensity: 0.6}), pres: std(0x16244a, {roughness: 0.3, metalness: 0.45}),
    glass: std(0x6fd2ff, {transparent: true, opacity: 0.25, roughness: 0.05, emissive: 0x1a5f8a, emissiveIntensity: 0.6}), win: glow(0x1d3d78, 0.7), board: ['#06102a', '#bfefff', '#4fa9d8'],
    plant: std(0x1f6b78, {emissive: 0x0b3a44, emissiveIntensity: 0.5}), pot: std(0x16244a), beaconOff: std(0x4a1018),
    lights() {scene.add(new THREE.HemisphereLight(0x6a8cff, 0x05070f, 0.6)); const k = new THREE.DirectionalLight(0x9ab8ff, 1.6); k.position.set(3, 6, 3); return k;}, alarmK: 30},
  3: {light: false, bloom: 0.55, exp: 1.1, env: 0.18, flat: true,
    bg: (g, w, h) => {g.fillStyle = '#0d0e12'; g.fillRect(0, 0, w, h);
      // blurred bookshelf back right, like the night dioramas
      g.save(); g.filter = 'blur(16px)'; const cols = ['#2a3a6a', '#234f38', '#6a5122', '#5c2328', '#382f5c', '#22485c', '#51442c', '#2b382e', '#44233e', '#1e3152'];
      for (let row = 0; row < 5; row++) {const y = 120 + row * 210; g.fillStyle = '#17171b'; g.fillRect(560, y + 170, 560, 24); let x = 580; while (x < 1100) {const bw = 18 + R() * 30, bh = 110 + R() * 55; g.fillStyle = cols[Math.floor(R() * cols.length)]; g.globalAlpha = 0.55; g.fillRect(x, y + 170 - bh, bw, bh); x += bw + 3;}}
      g.restore(); g.globalAlpha = 1; const v = g.createRadialGradient(w * 0.45, h * 0.55, 100, w * 0.45, h * 0.55, h * 0.8); v.addColorStop(0, 'rgba(20,24,34,0)'); v.addColorStop(1, 'rgba(4,4,7,0.85)'); g.fillStyle = v; g.fillRect(0, 0, w, h);},
    floor: std(0x9a7350, {map: wood('#9a7350', '#4a301c'), flatShading: true}), base: std(0x1e2026, {roughness: 0.6}), wall: std(0xcfc1a6, {flatShading: true}), trim: std(0xa8987e, {flatShading: true}),
    tier: std(0x5d4636, {flatShading: true}), desk: std(0x8a6446, {flatShading: true}), seat: std(0x2f4a66, {flatShading: true}), seatOn: glow(0xffc97a, 1.1),
    fig: () => std([0x3d4a63, 0x6b4f3f, 0x4f6b5a, 0x7a6a8a, 0x2e3340, 0x8a7a5a, 0x5a6f8a, 0x704848][Math.floor(R() * 8)], {flatShading: true}),
    skin: () => std([0xe8c3a2, 0xd6a47e, 0xb8835c, 0xf0d0b4][Math.floor(R() * 4)], {flatShading: true}), pres: std(0x6e5240, {flatShading: true}),
    glass: std(0x9fc0e0, {transparent: true, opacity: 0.3, roughness: 0.1}), win: glow(0xffc888, 0.9), board: ['#0b0d12', '#ffe2b0', '#c79a5e'],
    plant: std(0x3f7a4a, {flatShading: true}), pot: std(0x6b5444, {flatShading: true}), beaconOff: std(0x5a1a1e),
    lights() {scene.add(new THREE.HemisphereLight(0x6070a0, 0x101014, 0.5)); const k = new THREE.DirectionalLight(0x86a8ff, 1.9); k.position.set(5.5, 4.5, 1.5);
      for (const [x, z] of [[-1.2, -0.6], [1.2, -0.6], [0, 0.4], [0, -1.6]]) {const p = new THREE.PointLight(0xffbf7a, 2.2, 3.2, 2); p.position.set(x, 1.55, z); scene.add(p);} return k;}, alarmK: 12}}[ST];
if (S.light) document.body.classList.add('light');
renderer.toneMappingExposure = S.exp; scene.environmentIntensity = S.env;
scene.background = tex(540, 960, S.bg);
const key = S.lights(); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 4; key.shadow.bias = -0.0005; key.shadow.normalBias = 0.01;
Object.assign(key.shadow.camera, {left: -3.6, right: 3.6, top: 3.6, bottom: -3.6, near: 0.5, far: 20}); key.target.position.set(0, 0, -0.6); scene.add(key, key.target);

// ------------------------------------------------------------------ the hall
const G = grp(scene);
const X0 = -2.45, X1 = 2.45, Z0 = -2.25, Z1 = 1.15, WH = 1.45;
add(G, rbox(X1 - X0, 0.08, Z1 - Z0, 0.02), S.floor, 0, -0.04, (Z0 + Z1) / 2);
if (ST === 1) add(G, rbox(X1 - X0 + 0.16, 0.26, Z1 - Z0 + 0.16, 0.02), S.base, 0, -0.21, (Z0 + Z1) / 2);
if (ST === 2) {add(G, rbox(X1 - X0 + 0.2, 0.14, Z1 - Z0 + 0.2, 0.03), S.base, 0, -0.15, (Z0 + Z1) / 2);
  for (const [w, d, x, z] of [[X1 - X0 + 0.2, 0.012, 0, Z1 + 0.1], [0.012, Z1 - Z0 + 0.2, X1 + 0.1, (Z0 + Z1) / 2]]) add(G, new THREE.BoxGeometry(w, 0.012, d), glow(0x46c8ff, 2.5), x, -0.09, z, false);}
if (ST === 3) {add(G, rbox(X1 - X0 + 0.5, 0.32, Z1 - Z0 + 0.5, 0.04), S.base, 0, -0.24, (Z0 + Z1) / 2);
  for (const [w, d, x, z] of [[X1 - X0 + 0.5, 0.014, 0, Z1 + 0.25], [0.014, Z1 - Z0 + 0.5, X1 + 0.25, (Z0 + Z1) / 2], [0.014, Z1 - Z0 + 0.5, X0 - 0.25, (Z0 + Z1) / 2]]) add(G, new THREE.BoxGeometry(w, 0.016, d), glow(0xcfe0ff, 2.2), x, -0.385, z, false);}
// back wall and left wall (the room is cut open at the front and on the right, like a dollhouse)
add(G, rbox(X1 - X0, WH, 0.1, 0.02), S.wall, 0, WH / 2, Z0 + 0.05);
add(G, rbox(0.1, WH, Z1 - Z0, 0.02), S.wall, X0 + 0.05, WH / 2, (Z0 + Z1) / 2);
add(G, rbox(X1 - X0, 0.05, 0.13, 0.015), S.trim, 0, WH + 0.02, Z0 + 0.05); add(G, rbox(0.13, 0.05, Z1 - Z0, 0.015), S.trim, X0 + 0.05, WH + 0.02, (Z0 + Z1) / 2);
for (const x of [-1.85, 1.85]) {add(G, rbox(0.34, 0.95, 0.02, 0.01), S.win, x, 0.68, Z0 + 0.11, false); add(G, rbox(0.4, 0.04, 0.05, 0.01), S.trim, x, 0.19, Z0 + 0.12);}
for (const z of [0.25, 0.75]) {add(G, rbox(0.02, 0.95, 0.3, 0.01), S.win, X0 + 0.11, 0.68, z, false); add(G, rbox(0.05, 0.04, 0.36, 0.01), S.trim, X0 + 0.12, 0.19, z);}
// steps for the rows (annulus sectors), desks and chairs: 83 seats in five rows (10/13/17/20/23)
if (S.wains) {add(G, rbox(X1 - X0 - 0.12, 0.3, 0.02, 0.008), S.wains, 0.06, 0.15, Z0 + 0.11); add(G, rbox(0.02, 0.3, Z1 - Z0 - 0.12, 0.008), S.wains, X0 + 0.11, 0.15, (Z0 + Z1) / 2 + 0.06);}
const CC = V3(0, 0, -1.05), A = 80 * PI / 180, RAD = [0.78, 1.04, 1.3, 1.56, 1.82], CNT = [10, 13, 17, 20, 23];
function arcSlab(r0, r1, a0, a1, h, seg = 48) {const pts = []; for (let i = 0; i <= seg; i++) {const t = a0 + (a1 - a0) * i / seg; pts.push(new THREE.Vector2(r1 * Math.sin(t), -r1 * Math.cos(t)));}
  for (let i = seg; i >= 0; i--) {const t = a0 + (a1 - a0) * i / seg; pts.push(new THREE.Vector2(r0 * Math.sin(t), -r0 * Math.cos(t)));}
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts), {depth: h, bevelEnabled: false, curveSegments: 1}); g.rotateX(-PI / 2); return g;}
const SEATS = [];
if (S.carpet) add(G, arcSlab(0.42, 2.02, -A - 0.12, A + 0.12, 0.006, 64), S.carpet, CC.x, 0, CC.z);
RAD.forEach((r, i) => {const hT = 0.035 * (i + 1); add(G, arcSlab(r - 0.18, r + 0.12, -A - 0.06, A + 0.06, hT), S.tier, CC.x, 0, CC.z);
  add(G, arcSlab(r - 0.19, r - 0.12, -A - 0.04, A + 0.04, 0.1), S.desk, CC.x, hT, CC.z);
  for (let k = 0; k < CNT[i]; k++) {const th = -A + 2 * A * (k + 0.5) / CNT[i], C = grp(G, CC.x + r * Math.sin(th), hT, CC.z + r * Math.cos(th), th + PI);
    SEATS.push({C, th, row: i, k, hT});}});
// which seats light up: the 39 seats on the right side, plus two single seats somewhere else (the secret ballot: two votes came from other groups)
const byTh = [...SEATS].sort((a, b) => b.th - a.th); byTh.slice(0, 39).forEach(s => s.afd = true);
for (const s of [SEATS.find(q => q.row === 1 && q.k === 2), SEATS.find(q => q.row === 3 && q.k === 6)]) s.extra = true;
// chairs and seated figures
const figGeo = {body: new THREE.CapsuleGeometry(0.046, 0.065, 4, 10), head: new THREE.SphereGeometry(0.036, 14, 10), leg: new THREE.CylinderGeometry(0.018, 0.017, 0.1, 8), arm: new THREE.CapsuleGeometry(0.012, 0.07, 3, 6)};
const micM = std(0x2b2c33, {roughness: 0.5}), micGeo = new THREE.CylinderGeometry(0.0025, 0.0025, 0.07, 5), micHead = new THREE.SphereGeometry(0.007, 8, 6), foldGeo = new THREE.BoxGeometry(0.06, 0.006, 0.045);
function chair(s, on) {const m = on ? S.seatOn : S.seat;
  {const dy = 0.1 - s.hT * 0 + 0.0; const f = add(s.C, foldGeo, S.folders ? std(S.folders[Math.floor(R() * S.folders.length)], {roughness: 0.8}) : S.desk, 0.015, 0.103, 0.125); f.rotation.y = (R() - 0.5) * 0.4;
    const mc = add(s.C, micGeo, micM, -0.035, 0.125, 0.115, false); mc.rotation.x = 0.5; add(s.C, micHead, micM, -0.035, 0.155, 0.13, false);} add(s.C, rbox(0.1, 0.03, 0.09, 0.01), m, 0, 0.055, 0); add(s.C, rbox(0.1, 0.1, 0.022, 0.01), m, 0, 0.11, -0.045); add(s.C, new THREE.CylinderGeometry(0.008, 0.008, 0.05, 6), S.trim, 0, 0.025, 0);}
function seated(par, x, y, z) {const P = grp(par, x, y, z); add(P, figGeo.body, S.fig(), 0, 0.125, 0.005); add(P, figGeo.head, S.skin(), 0, 0.22, 0.01); return P;}
function standing(par, x, z, ry, o = {}) {const P = grp(par, x, 0, z, ry), body = S.fig(), skin = S.skin(); P.scale.setScalar(o.s || 1.25);
  for (const sx of [-1, 1]) {const L = add(P, figGeo.leg, ST === 2 ? body : S.trim, sx * 0.019, 0.05, 0); if (o.walk) L.rotation.x = sx * 0.35;}
  add(P, figGeo.body, body, 0, 0.165, 0); add(P, figGeo.head, skin, 0, 0.255, 0);
  for (const sx of [-1, 1]) {const Ar = grp(P, sx * 0.055, 0.21, 0); add(Ar, figGeo.arm, body, 0, -0.04, 0); Ar.rotation.z = sx * 0.12; if (o.walk) Ar.rotation.x = -sx * 0.4;
    if (o.oath && sx > 0) {Ar.rotation.z = 2.5; Ar.rotation.x = 0.25;}} return P;}
SEATS.forEach(s => {const on = MO === 1 && (s.afd || s.extra); chair(s, on); if (MO === 1 || s.afd) seated(s.C, 0, 0, 0.0);});

// Präsidium (raised desk), the speaker's desk, the ballot box
const PZ = -1.78; add(G, rbox(2.0, 0.16, 0.6, 0.02), S.tier, 0, 0.08, PZ); add(G, rbox(1.8, 0.2, 0.09, 0.02), S.pres, 0, 0.26, PZ + 0.24); if (S.presFront) add(G, rbox(1.4, 0.1, 0.01, 0.004), S.presFront, 0, 0.26, PZ + 0.29);
for (const x of [-0.45, 0, 0.45]) {const c = grp(G, x, 0.16, PZ - 0.04, 0); add(c, rbox(0.11, 0.14, 0.03, 0.01), S.seat, 0, 0.1, -0.05); seated(G, x, 0.16, PZ - 0.04);}
add(G, rbox(0.22, 0.2, 0.12, 0.02), S.pres, 0, 0.1, -0.98); add(G, rbox(0.26, 0.022, 0.15, 0.01), S.desk, 0, 0.205, -0.98).rotation.x = 0.2;
add(G, new THREE.CylinderGeometry(0.004, 0.004, 0.09, 6), S.trim, 0.06, 0.25, -0.98).rotation.x = -0.4;
if (MO === 2) standing(G, 0, -1.12, 0, {oath: true, s: 1.45});
if (MO === 1) {const U = grp(G, 0.5, 0, -1.25); add(U, rbox(0.16, 0.19, 0.16, 0.02), ST === 2 ? S.glass : S.desk, 0, 0.095, 0); add(U, rbox(0.17, 0.02, 0.17, 0.008), S.pres, 0, 0.195, 0);
  const paper = std(0xfbfaf6); for (const [x, y, rz] of [[0.0, 0.25, 0.1], [0.03, 0.31, -0.3]]) add(U, new THREE.BoxGeometry(0.07, 0.002, 0.1), ST === 2 ? glow(0xdff6ff, 1) : paper, x, y, 0).rotation.set(0.9, 0, rz);}
// scoreboard above the Präsidium
const [bb, bf, bs] = S.board;
const boardT = tex(1200, 440, (g, w, h) => {g.fillStyle = bb; g.beginPath(); g.roundRect(0, 0, w, h, 30); g.fill();
  if (MO === 1) {T2(g, '1. WAHLGANG', 70, 80, '600 50px Poppins', bs, 'left'); T2(g, 'Siegmund', 70, 250, '600 92px Poppins', bf, 'left'); T2(g, '41', 760, 250, '800 230px "Inter Tight"', bf);
    T2(g, 'nötig', 1040, 190, '600 48px Poppins', bs); T2(g, '42', 1040, 290, '800 120px "Inter Tight"', bs);}
  else {T2(g, '2. WAHLGANG', 70, 80, '600 50px Poppins', bs, 'left'); T2(g, 'Siegmund', 70, 250, '600 92px Poppins', bf, 'left'); T2(g, '44', 760, 250, '800 230px "Inter Tight"', bf);
    T2(g, 'gewählt', 1040, 250, '600 52px Poppins', bs);}});
add(G, rbox(1.56, 0.6, 0.04, 0.02), S.trim, 0, 0.92, Z0 + 0.12);
{const m = new THREE.MeshStandardMaterial({map: boardT, roughness: 0.6, emissive: ST === 1 ? 0x000000 : 0xffffff, emissiveMap: ST === 1 ? null : boardT, emissiveIntensity: ST === 2 ? 0.42 : 0.55});
  add(G, new THREE.PlaneGeometry(1.5, 0.55), m, 0, 0.92, Z0 + 0.145, false);}
// emergency exit in the left wall: door, green sign, fire alarm button, red flashing light (the red thread)
const DZ = -0.4; add(G, new THREE.PlaneGeometry(0.34, 0.6), new THREE.MeshBasicMaterial({color: ST === 1 ? 0x2b2a2e : 0x020203}), X0 + 0.101, 0.3, DZ, false).rotation.y = PI / 2;
{const D = grp(G, X0 + 0.11, 0, DZ - 0.17, PI / 2); const leaf = add(D, rbox(0.33, 0.58, 0.025, 0.01), S.trim, 0.165, 0.29, 0); D.rotation.y = MO === 2 ? PI / 2 - 1.25 : PI / 2;}
add(G, rbox(0.03, 0.04, 0.42, 0.01), S.trim, X0 + 0.11, 0.62, DZ);
{const sg = tex(320, 140, (g, w, h) => {g.fillStyle = '#12a150'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(16, 16, 110, 108); g.fillStyle = '#12a150';
    // running man (simple) and an arrow
    g.beginPath(); g.arc(80, 40, 11, 0, 7); g.fill(); g.lineWidth = 12; g.strokeStyle = '#12a150'; g.lineCap = 'round'; g.beginPath(); g.moveTo(74, 56); g.lineTo(62, 88); g.lineTo(40, 104); g.moveTo(62, 88); g.lineTo(84, 104); g.moveTo(70, 64); g.lineTo(96, 72); g.moveTo(70, 64); g.lineTo(46, 70); g.stroke();
    g.fillStyle = '#fff'; g.beginPath(); g.moveTo(160, 70); g.lineTo(250, 70); g.lineTo(250, 40); g.lineTo(300, 70); g.lineTo(250, 100); g.lineTo(250, 70); g.fill(); g.fillRect(160, 60, 100, 20);});
  const m = new THREE.MeshStandardMaterial({map: sg, emissive: 0xffffff, emissiveMap: sg, emissiveIntensity: ST === 1 ? 0.25 : 0.9}); add(G, new THREE.PlaneGeometry(0.24, 0.105), m, X0 + 0.104, 0.71, DZ, false).rotation.y = PI / 2;}
const ALARM = MO === 2;
const beaconM = ALARM ? new THREE.MeshStandardMaterial({color: 0xff2a2a, emissive: RED, emissiveIntensity: ST === 1 ? 2.2 : 4.0, roughness: 0.3}) : S.beaconOff;
add(G, new THREE.CylinderGeometry(0.035, 0.04, 0.03, 16), S.trim, X0 + 0.135, 0.92, DZ).rotation.z = PI / 2;
add(G, new THREE.SphereGeometry(0.036, 16, 10, 0, PI * 2, 0, PI / 2), beaconM, X0 + 0.15, 0.92, DZ, false).rotation.z = -PI / 2;
{const B = grp(G, X0 + 0.11, 0.42, DZ + 0.36); add(B, rbox(0.022, 0.1, 0.1, 0.01), new THREE.MeshStandardMaterial({color: RED, emissive: RED, emissiveIntensity: ALARM ? 0.6 : 0.15, roughness: 0.5}), 0, 0, 0);
  add(B, new THREE.CylinderGeometry(0.026, 0.026, 0.006, 20), std(0xf4f2ee), 0.012, 0, 0).rotation.z = PI / 2;}
if (ALARM) {const L = new THREE.PointLight(0xff2a2a, S.alarmK, 3.6, 1.6); L.position.set(X0 + 0.4, 0.95, DZ); scene.add(L);
  const L2 = new THREE.SpotLight(0xff2020, S.alarmK * 1.4, 6, 0.5, 0.7, 1.2); L2.position.set(X0 + 0.2, 0.95, DZ); L2.target.position.set(0.6, 0, -1.2); scene.add(L2, L2.target);
  const gt = tex(128, 128, (g, w, h) => {const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,60,60,1)'); r.addColorStop(0.3, 'rgba(255,40,40,0.45)'); r.addColorStop(1, 'rgba(255,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);});
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: gt, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: ST === 1 ? 0.8 : 0.9})); sp.scale.set(0.7, 0.7, 1); sp.position.set(X0 + 0.2, 0.92, DZ); scene.add(sp);
  // people leaving through the emergency exit along the left aisle
  for (const [x, z, ry] of [[-2.08, 0.85, PI + 0.1], [-2.02, 0.5, PI], [-2.1, 0.18, PI + 0.05], [-1.98, -0.1, PI - 0.15], [-2.12, -0.32, -PI / 2 + 0.3], [-1.7, 0.95, PI - 0.6]]) standing(G, x, z, ry, {walk: true});}
// plants in the corners
for (const [x, z] of [[2.15, -1.95], [2.2, 0.9], [-2.12, -1.95]]) {const P = grp(G, x, 0, z); add(P, new THREE.CylinderGeometry(0.07, 0.055, 0.12, 12), S.pot, 0, 0.06, 0);
  for (let i = 0; i < 4; i++) {const b = add(P, new THREE.IcosahedronGeometry(0.075, ST === 3 ? 0 : 1), S.plant, (R() - 0.5) * 0.08, 0.17 + i * 0.05, (R() - 0.5) * 0.08); b.scale.y = 1.2;}}

// wall clock, press cameras on tripods with their operators (front right)
{const C = grp(G, -1.2, 1.08, Z0 + 0.11); add(C, new THREE.CylinderGeometry(0.1, 0.1, 0.025, 32).rotateX(PI / 2), S.trim, 0, 0, 0);
  const face = tex(256, 256, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.strokeStyle = '#2b2b33'; g.lineCap = 'round';
    for (let i = 0; i < 12; i++) {const a = i * PI / 6; g.lineWidth = i % 3 ? 5 : 9; g.beginPath(); g.moveTo(128 + Math.sin(a) * 96, 128 - Math.cos(a) * 96); g.lineTo(128 + Math.sin(a) * 112, 128 - Math.cos(a) * 112); g.stroke();}
    const hand = (a, l, wd) => {g.lineWidth = wd; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.sin(a) * l, 128 - Math.cos(a) * l); g.stroke();}; hand((13 + 50 / 60) / 12 * 2 * PI, 60, 10); hand(50 / 60 * 2 * PI, 92, 7);});
  add(C, new THREE.CircleGeometry(0.09, 32), new THREE.MeshStandardMaterial({map: face, roughness: 0.6}), 0, 0, 0.014, false);}
const camM = std(0x34363f, {roughness: 0.45, metalness: 0.3});
for (const [x, z, ry] of [[1.98, 0.55, -2.3], [2.16, -0.2, -1.75]]) {const T = grp(G, x, 0, z, ry);
  for (let i = 0; i < 3; i++) {const a = i * 2 * PI / 3, L = add(T, new THREE.CylinderGeometry(0.005, 0.005, 0.3, 5), camM, Math.sin(a) * 0.05, 0.14, Math.cos(a) * 0.05, false); L.rotation.set(Math.cos(a) * 0.32, 0, -Math.sin(a) * 0.32);}
  add(T, rbox(0.07, 0.07, 0.13, 0.012), camM, 0, 0.32, 0.01); add(T, new THREE.CylinderGeometry(0.022, 0.026, 0.06, 14).rotateX(PI / 2), camM, 0, 0.325, 0.1);
  if (S.folders) add(T, rbox(0.072, 0.012, 0.09, 0.004), std(0x6cc0c6), 0, 0.36, 0.0);
  standing(T, 0, -0.14, 0, {s: 1.2});}

// ------------------------------------------------------------------ camera: fit the hall into the free band between the top text and the subtitles
function fit(pts, az, el, band = {}) {const B = {x0: 70, x1: 1010, y0: 560, y1: 1380, ...band}, c = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
  const a = az * PI / 180, e = el * PI / 180, dir = V3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)); const box = new THREE.Box3().setFromPoints(pts); let t = box.getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 40; it++) {c.position.copy(t).addScaledVector(dir, d); c.lookAt(t); c.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(c), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(13 * PI / 180), right = V3(1, 0, 0).applyQuaternion(c.quaternion), up = V3(0, 1, 0).applyQuaternion(c.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();}
fit([V3(X0, -0.2, Z1 + 0.1), V3(X1 + 0.1, -0.2, Z1 + 0.1), V3(X1 + 0.1, -0.2, Z0), V3(X0, WH, Z0), V3(X1, WH, Z0), V3(X0, WH, Z1)], 28, 46, {x0: 50, x1: 1030, y0: 545, y1: 1390});

// ------------------------------------------------------------------ texts
const $ = id => document.getElementById(id);
if (MO === 1) {$('num').innerHTML = '41 Stimmen<small>im 1. Wahlgang, nötig waren 42 von 83</small>'; $('sub').textContent = 'Im ersten Wahlgang fehlt Siegmund genau eine Stimme.';}
else {$('title').innerHTML = 'Feueralarm<br>mitten im Amtseid'; $('num').style.display = 'none'; $('sub').textContent = 'Als Siegmund den Amtseid ablegen will, geht plötzlich der Feueralarm los.';}
if (MO === 1) $('title').style.display = 'none';
$('src').textContent = 'Quelle: Landtag Sachsen-Anhalt, 08.12.2026 · Modell vereinfacht';

// ------------------------------------------------------------------ render
let composer = null;
if (S.bloom) {composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4})); composer.addPass(new RenderPass(scene, cam));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), S.bloom, 0.55, 0.78)); composer.addPass(new OutputPass());}
const draw = () => composer ? composer.render() : renderer.render(scene, cam);
window.TOTAL = 1; window.setT = () => {}; window.renderFrame = () => draw();
draw(); window.ready = true;
