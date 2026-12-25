// Stil 4 „Holzspielzeug“: alles aus lackiertem Holz auf einem Birkenbrett, Steckfiguren statt Menschen.
// Eine Kugelbahn bringt jeden Monat eine Münze vom Sofa ins Studio. Roter Faden: die eine rote Perle auf dem Rechenschieber „Besuche“.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {overlay} from './ov.js';
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const q = new URLSearchParams(location.search);
const BG = '214,228,206';
document.body.style.background = `radial-gradient(ellipse 110% 70% at 50% 50%, rgb(232,240,226) 0%, rgb(${BG}) 60%, rgb(196,214,188) 100%)`;
await overlay('light', BG);
let seed = 5; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const rbox = (w, h, d, r = 0.015) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
function canvasTex(w, h, draw, rep) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep);} return t;}
const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
// Maserung: helle Grundfarbe mit feinen, leicht welligen Linien
const grain = (base, line, a = 0.16) => canvasTex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 90; i++) {const y0 = R() * h, amp = 2 + R() * 6, f = 0.006 + R() * 0.01, ph = R() * 6; g.strokeStyle = line; g.globalAlpha = a * (0.4 + R()); g.lineWidth = 0.6 + R() * 1.6;
    g.beginPath(); for (let x = 0; x <= w; x += 8) {const y = y0 + Math.sin(x * f + ph) * amp; x ? g.lineTo(x, y) : g.moveTo(x, y);} g.stroke();} g.globalAlpha = 1;}, [1, 1]);
const birchT = grain('#e8d3b0', '#b58d5c', 0.22), birchMat = new THREE.MeshStandardMaterial({map: birchT, roughness: 0.62});
const _pm = {}; const paint = c => _pm[c] || (_pm[c] = new THREE.MeshStandardMaterial({color: c, map: grain('#ffffff', '#9a8a78', 0.1), roughness: 0.45}));
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setClearColor(0, 0); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.45;
scene.add(new THREE.HemisphereLight(0xfff6e8, 0x8a9a80, 0.9));
const key = new THREE.DirectionalLight(0xfff0dc, 2.2); key.position.set(-3, 6, 4); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 4; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.012;
Object.assign(key.shadow.camera, {left: -2.6, right: 2.6, top: 2.6, bottom: -2.6, near: 1, far: 16}); scene.add(key);
const mesh = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const blk = (par, w, h, d, m, x, y, z, r = 0.015) => mesh(par, rbox(w, h, d, r), m, x, y + h / 2, z);   // Klotz, steht mit der Unterseite auf y
const decal = (par, w, h, t, x, y, z, ry = 0, rx = 0) => {const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.5})); p.position.set(x, y, z); p.rotation.set(rx, ry, 0); p.receiveShadow = true; par.add(p); return p;};
// Schatten auf dem Hintergrund
{const sp = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.ShadowMaterial({opacity: 0.18})); sp.rotation.x = -PI / 2; sp.position.y = -0.14; sp.receiveShadow = true; scene.add(sp);}

// ------------------------------------------------------------------ Brett
blk(scene, 3.3, 0.13, 2.0, birchMat, 0, -0.13, 0, 0.04);
// Steckfigur (Kegel aus Holz mit Kopf, Haare und Kleidung bemalt)
function peg(par, x, y, z, body, hair, s = 1) {const G = grp(par, x, y, z); G.scale.setScalar(s);
  mesh(G, new THREE.CylinderGeometry(0.055, 0.07, 0.2, 28), paint(body), 0, 0.1, 0);
  mesh(G, new THREE.SphereGeometry(0.06, 28, 20), paint(0xf1cfa8), 0, 0.255, 0);
  mesh(G, new THREE.SphereGeometry(0.062, 28, 12, 0, PI * 2, 0, PI * 0.45), paint(hair), 0, 0.262, -0.004);
  for (const sx of [-1, 1]) mesh(G, new THREE.SphereGeometry(0.0075, 8, 6), paint(0x2b2b33), sx * 0.021, 0.26, 0.057);
  return G;}

// ------------------------------------------------------------------ Studio (links): offene Kiste mit zwei Laufbändern
const GX = -0.95;
blk(scene, 1.35, 0.03, 1.25, paint(0x9fb6d8), GX, 0, -0.25, 0.01);                       // Bodenplatte
blk(scene, 1.35, 0.78, 0.08, birchMat, GX, 0, -0.91, 0.02);                              // Rückwand
blk(scene, 0.08, 0.78, 1.3, birchMat, GX - 0.71, 0, -0.27, 0.02);                        // Seitenwand
{const t = canvasTex(1024, 220, (g, w, h) => {g.fillStyle = '#2f6f8f'; g.beginPath(); g.roundRect(0, 0, w, h, 40); g.fill(); T(g, 'FITNESS', w / 2, h / 2 + 6, '800 150px "Inter Tight"', '#fff');});
  blk(scene, 0.04, 0.12, 0.04, birchMat, GX - 0.3, 0.78, -0.91); blk(scene, 0.04, 0.12, 0.04, birchMat, GX + 0.3, 0.78, -0.91);
  blk(scene, 0.9, 0.2, 0.05, paint(0x2f6f8f), GX, 0.88, -0.91, 0.02); decal(scene, 0.86, 0.18, t, GX, 0.98, -0.882);}
// Kalender an der Rückwand
{const t = canvasTex(256, 320, (g, w, h) => {g.fillStyle = '#fbf7ee'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9a23b'; g.fillRect(0, 0, w, 80); T(g, '2027', w / 2, 42, '800 50px "Inter Tight"', '#fff');
    T(g, 'JANUAR', w / 2, 170, '800 52px "Inter Tight"', '#2b2b38'); T(g, 'Neues Jahr, neues Ich', w / 2, 245, '500 20px Poppins', '#777');});
  decal(scene, 0.26, 0.32, t, GX - 0.666, 0.5, -0.05, PI / 2);}
function treadmill(x, z) {const G = grp(scene, x, 0.03, z);
  blk(G, 0.3, 0.08, 0.62, paint(0x5aa0d8), 0, 0, 0, 0.03); blk(G, 0.22, 0.012, 0.52, paint(0x34343c), 0, 0.08, 0.02, 0.005);
  for (const sx of [-1, 1]) {mesh(G, new THREE.CylinderGeometry(0.018, 0.018, 0.48, 14), birchMat, sx * 0.12, 0.3, -0.27); }
  const C = grp(G, 0, 0.56, -0.29); C.rotation.x = -0.5; blk(C, 0.32, 0.12, 0.06, paint(0xf4efe4), 0, -0.06, 0, 0.025);
  const st = canvasTex(256, 128, (g, w, h) => {g.fillStyle = '#2b3b4f'; g.beginPath(); g.roundRect(0, 0, w, h, 20); g.fill(); T(g, '0,0 km', w / 2, h / 2, '800 52px "Inter Tight"', '#9fe0c6');});
  decal(C, 0.2, 0.08, st, 0, 0, 0.0305);
  mesh(G, new THREE.CylinderGeometry(0.012, 0.012, 0.3, 12), birchMat, 0, 0.46, -0.24).rotation.z = PI / 2;
  return G;}
treadmill(GX - 0.32, -0.38); treadmill(GX + 0.08, -0.38);
// Spardose des Studios (unten an der Kugelbahn)
{const G = grp(scene, GX + 0.5, 0.03, -0.62); blk(G, 0.24, 0.2, 0.2, paint(0xe9a23b), 0, 0, 0, 0.04); blk(G, 0.1, 0.012, 0.025, paint(0x3a2a1a), 0, 0.2, 0, 0.004);}

// ------------------------------------------------------------------ Kugelbahn (hinten in der Mitte): drei Rinnen im Zickzack, Münzen rollen ins Studio
const KX0 = -0.36, KX1 = 0.36, KZ = -0.62;
for (const x of [KX0 - 0.03, KX1 + 0.03]) {mesh(scene, new THREE.CylinderGeometry(0.022, 0.022, 0.96, 14), birchMat, x, 0.48, KZ - 0.08); blk(scene, 0.12, 0.04, 0.12, birchMat, x, 0, KZ - 0.08, 0.015);}
const coinTop = canvasTex(256, 256, (g, w, h) => {g.fillStyle = '#f2c24e'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c9952a'; g.lineWidth = 14; g.beginPath(); g.arc(w / 2, h / 2, w * 0.4, 0, 7); g.stroke(); T(g, '€', w / 2 - 4, h / 2 + 8, '800 140px "Inter Tight"', '#c9952a');});
const coinM = [new THREE.MeshStandardMaterial({color: 0xe0a83a, roughness: 0.32, metalness: 0.7}), new THREE.MeshStandardMaterial({map: coinTop, roughness: 0.32, metalness: 0.55})];
function ramp(xa, ya, xb, yb, coins = []) {const L = Math.hypot(xb - xa, yb - ya), a = Math.atan2(yb - ya, xb - xa); const G = grp(scene, (xa + xb) / 2, (ya + yb) / 2, KZ); G.rotation.z = a;
  mesh(G, rbox(L, 0.02, 0.1, 0.008), paint(0x7cc4a4), 0, -0.01, 0);
  for (const s of [-1, 1]) mesh(G, rbox(L, 0.05, 0.016, 0.006), paint(0x7cc4a4), 0, 0.015, s * 0.058);
  for (const u of coins) {const c = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.016, 32), [coinM[0], coinM[1], coinM[1]]); c.rotation.x = PI / 2; c.position.set((u - 0.5) * L, 0.045, 0); c.castShadow = true; G.add(c);}}
ramp(KX1 + 0.05, 0.9, KX0, 0.72, [0.3]); ramp(KX0, 0.6, KX1, 0.42, [0.55, 0.85]); ramp(KX1, 0.3, GX + 0.62, 0.24, [0.4]);
// Trichter oben rechts, in den die Münze vom Sofa fällt
mesh(scene, new THREE.CylinderGeometry(0.09, 0.04, 0.1, 24, 1, true), paint(0xe9a23b), KX1 + 0.08, 0.98, KZ).material.side = THREE.DoubleSide;

// ------------------------------------------------------------------ Zuhause (rechts): Sofa mit Steckfigur, Fernseher, Teppich
const HX = 0.98;
mesh(scene, new THREE.CylinderGeometry(0.5, 0.5, 0.012, 48), paint(0xf2c7a8), HX, 0.006, 0.0);
{const S = grp(scene, HX, 0, -0.25);
  blk(S, 0.86, 0.16, 0.36, paint(0xe8846a), 0, 0, 0, 0.04); blk(S, 0.86, 0.3, 0.1, paint(0xe8846a), 0, 0.12, -0.13, 0.04);
  for (const sx of [-1, 1]) blk(S, 0.1, 0.26, 0.36, paint(0xe8846a), sx * 0.43, 0, 0, 0.04);
  for (const sx of [-1, 1]) blk(S, 0.37, 0.05, 0.28, paint(0xf2a08a), sx * 0.19, 0.16, 0.03, 0.02);
  peg(S, -0.15, 0.21, 0.04, 0x5b8ef0, 0x3b2a20);
  blk(S, 0.12, 0.1, 0.03, paint(0xf7dd7c), 0.22, 0.2, -0.06, 0.03);}
{const G = grp(scene, HX + 0.5, 0, 0.16, -PI / 2 - 0.55); blk(G, 0.5, 0.12, 0.16, birchMat, 0, 0, 0, 0.02); blk(G, 0.42, 0.26, 0.04, paint(0x2b2b33), 0, 0.12, 0, 0.015);
  const st = canvasTex(256, 160, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#7fb8e8'); gr.addColorStop(1, '#4a7fc0'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  decal(G, 0.37, 0.21, st, 0, 0.25, 0.021);}
// ------------------------------------------------------------------ Rechenschieber „Besuche“: 24 Perlen, nur eine rote ist auf die andere Seite geschoben
{const G = grp(scene, -0.12, 0, 0.55, 0.08); const L = 0.86;
  blk(G, L + 0.1, 0.04, 0.16, birchMat, 0, 0, 0, 0.015);
  for (const sx of [-1, 1]) blk(G, 0.05, 0.36, 0.1, birchMat, sx * (L / 2 + 0.01), 0.04, 0, 0.015);
  const pal = [0xf2a7c3, 0x9fe0c6, 0xf7dd7c];
  [0.13, 0.22, 0.31].forEach((y, r) => {mesh(G, new THREE.CylinderGeometry(0.006, 0.006, L, 8), paint(0x9aa0aa), 0, y, 0).rotation.z = PI / 2;
    for (let i = 0; i < 8; i++) {const first = r === 0 && i === 0, x = first ? -L / 2 + 0.06 : L / 2 - 0.06 - (r === 0 ? i - 1 : i) * 0.058;
      const b = mesh(G, new THREE.SphereGeometry(0.027, 20, 14), first ? new THREE.MeshStandardMaterial({color: RED, roughness: 0.35, emissive: RED, emissiveIntensity: 0.08}) : paint(pal[r]), x, y, 0); b.scale.x = 0.85;}});
  const t = canvasTex(512, 96, (g, w, h) => {T(g, 'BESUCHE', w / 2, h / 2, '800 70px "Inter Tight"', '#5a4026');});
  decal(G, 0.4, 0.075, t, 0, 0.02, 0.081);}

// ------------------------------------------------------------------ Kamera
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const cam = new THREE.PerspectiveCamera(26, W / H, 0.1, 100);
function fit(pts, az, el, B) {const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)); let t = new THREE.Box3().setFromPoints(pts).getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 40; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const v = p.clone().project(cam), px = (v.x + 1) / 2 * W, py = (1 - v.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)); const vh = 2 * d * Math.tan(13 * PI / 180), right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}}
const pts = []; for (const x of [-1.65, 1.65]) for (const y of [-0.13, 1.08]) for (const z of [-1.0, 1.0]) pts.push(V3(x, y, z));
fit(pts, +(q.get('az') || 14), +(q.get('el') || 26), {x0: 50, x1: 1030, y0: 600, y1: 1380});
renderer.render(scene, cam); window.ready = true;
