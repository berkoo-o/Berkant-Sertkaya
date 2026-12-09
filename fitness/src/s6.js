// Stil 6 „Papier-Scherenschnitt“: ausgeschnittene Papierlagen von vorne, mit weichen Schatten zwischen den Lagen.
// Das Studio als Papierzimmer: Fenster mit Schnee (Januar), Kalender, zwei leere Laufbänder mit Spinnweben, Münzstapel.
// Roter Faden: ein echter roter Faden, an dem 24 Wimpel hängen, einer pro Monat; nur der Januar-Wimpel hat einen Haken.
import * as THREE from 'three';
import {overlay} from './ov.js';
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const q = new URLSearchParams(location.search);
const BG = '244,234,216';
document.body.style.background = `rgb(${BG})`;
await overlay('light', BG);
let seed = 9; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function canvasTex(w, h, draw, rep) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep);} return t;}
const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const fiber = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(0,0,0,0.035)' : 'rgba(255,255,255,0.5)'; g.fillRect(R() * w, R() * h, 1 + R() * 3, 1);}
  g.strokeStyle = 'rgba(0,0,0,0.04)'; for (let i = 0; i < 120; i++) {g.beginPath(); const x = R() * w, y = R() * h; g.moveTo(x, y); g.lineTo(x + (R() - 0.5) * 30, y + (R() - 0.5) * 30); g.stroke();}}, [3, 3]);
const _pm = {}; const paper = c => _pm[c] || (_pm[c] = new THREE.MeshStandardMaterial({color: c, map: fiber, roughness: 1}));

const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setClearColor(0, 0); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.add(new THREE.HemisphereLight(0xffffff, 0xd8c8b0, 1.45));
const sun = new THREE.DirectionalLight(0xfff3e2, 1.7); sun.position.set(-1.6, 2.6, 5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 7; sun.shadow.blurSamples = 16; sun.shadow.bias = -0.0003;
Object.assign(sun.shadow.camera, {left: -1.6, right: 1.6, top: 2.2, bottom: -0.8, near: 1, far: 12}); sun.target.position.set(0, 0.8, 0); scene.add(sun, sun.target);
// eine Papierlage aus einer Form (x, y in der Bildebene), z = Tiefe der Lage
function cut(shape, col, z, o = {}) {const g = new THREE.ExtrudeGeometry(shape, {depth: 0.006, bevelEnabled: false, curveSegments: 28}); const m = new THREE.Mesh(g, o.mat || paper(col)); m.position.z = z; m.castShadow = o.cast ?? true; m.receiveShadow = true; scene.add(m); return m;}
const rrect = (x0, y0, x1, y1, r) => {const s = new THREE.Shape(); s.moveTo(x0 + r, y0); s.lineTo(x1 - r, y0); s.quadraticCurveTo(x1, y0, x1, y0 + r); s.lineTo(x1, y1 - r); s.quadraticCurveTo(x1, y1, x1 - r, y1); s.lineTo(x0 + r, y1); s.quadraticCurveTo(x0, y1, x0, y1 - r); s.lineTo(x0, y0 + r); s.quadraticCurveTo(x0, y0, x0 + r, y0); return s;};
const circ = (x, y, r) => {const s = new THREE.Shape(); s.absarc(x, y, r, 0, PI * 2); return s;};
const poly = pts => {const s = new THREE.Shape(); pts.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); s.closePath(); return s;};
const wave = (x0, x1, yb, yt, amp, f, ph) => {const s = new THREE.Shape(); s.moveTo(x0, yb); for (let i = 0; i <= 40; i++) {const x = x0 + (x1 - x0) * i / 40; s.lineTo(x, yt + Math.sin(x * f + ph) * amp);} s.lineTo(x1, yb); s.closePath(); return s;};
// gerader Streifen von a nach b mit Breite w
const strip = (a, b, w) => {const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), nx = -dy / L * w / 2, ny = dx / L * w / 2; return poly([[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]]);};

// ------------------------------------------------------------------ Hintergrund und Zimmer
{const bg = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), paper(0xf4ead8)); bg.position.set(0, 0.8, -0.01); bg.receiveShadow = true; scene.add(bg);}
const X0 = -0.6, X1 = 0.6, Y0 = 0.3, Y1 = 1.36;
cut(rrect(X0, Y0, X1, Y1, 0.09), 0xf3bf9e, 0.0);                                         // Rückwand
cut(rrect(X0 + 0.04, Y0, X1 - 0.04, Y1 - 0.04, 0.07), 0xf8d4b8, 0.02);                    // Innenwand (heller)
// Fenster mit Winternacht und Schnee
cut(rrect(-0.47, 0.86, -0.1, 1.2, 0.03), 0x3d5a8a, 0.035);
cut(wave(-0.47, -0.1, 0.86, 0.93, 0.02, 14, 1), 0xf7f7f4, 0.04);
for (let i = 0; i < 16; i++) cut(circ(-0.45 + R() * 0.33, 0.95 + R() * 0.23, 0.006 + R() * 0.006), 0xffffff, 0.041, {cast: false});
{const fr = paper(0xfbf3e6); for (const s of [rrect(-0.485, 0.845, -0.085, 0.86, 0.004), rrect(-0.485, 1.2, -0.085, 1.215, 0.004), rrect(-0.485, 0.845, -0.47, 1.215, 0.004), rrect(-0.1, 0.845, -0.085, 1.215, 0.004), rrect(-0.293, 0.86, -0.277, 1.2, 0.004), rrect(-0.47, 1.022, -0.1, 1.036, 0.004)]) cut(s, 0, 0.05, {mat: fr});}
// Kalender
{const t = canvasTex(256, 320, (g, w, h) => {g.fillStyle = '#fffdf8'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9853b'; g.fillRect(0, 0, w, 84); T(g, '2027', w / 2, 44, '800 52px "Inter Tight"', '#fff');
    T(g, 'JANUAR', w / 2, 172, '800 54px "Inter Tight"', '#2b2b38'); T(g, 'Neues Jahr, neues Ich', w / 2, 250, '500 20px Poppins', '#8a7a6a');});
  cut(rrect(0.16, 0.86, 0.42, 1.19, 0.012), 0xfffdf8, 0.045);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(0.25, 0.32), new THREE.MeshStandardMaterial({map: t, roughness: 1})); p.position.set(0.29, 1.025, 0.052); p.receiveShadow = true; scene.add(p);
  cut(circ(0.29, 1.205, 0.012), 0x8a7a6a, 0.056);}
// Spinnennetz in der oberen linken Ecke (Papier-Spitze)
{const cx = X0 + 0.04, cy = Y1 - 0.04; const m = paper(0xffffff);
  for (let i = 0; i <= 5; i++) {const a = -PI / 2 + i / 5 * PI / 2; cut(strip([cx, cy], [cx + Math.cos(a) * 0.125, cy + Math.sin(a) * 0.125], 0.0035), 0, 0.055, {mat: m, cast: false});}
  for (const r of [0.045, 0.08, 0.112]) for (let i = 0; i < 5; i++) {const a0 = -PI / 2 + i / 5 * PI / 2, a1 = -PI / 2 + (i + 1) / 5 * PI / 2; cut(strip([cx + Math.cos(a0) * r, cy + Math.sin(a0) * r], [cx + Math.cos(a1) * r, cy + Math.sin(a1) * r], 0.003), 0, 0.055, {mat: m, cast: false});}}
// Boden des Studios
cut(wave(X0, X1, Y0 - 0.02, 0.44, 0.008, 9, 0.4), 0x8fb3c9, 0.06);
// Laufbänder in der Seitenansicht (Läufer würde nach links laufen)
function treadmill(x, z) {const c = paper(0x2f4a6b), c2 = paper(0x5fb3a8);
  cut(poly([[x - 0.2, 0.43], [x + 0.2, 0.43], [x + 0.21, 0.47], [x - 0.19, 0.49]]), 0, z, {mat: c2});            // Lauffläche
  cut(rrect(x - 0.2, 0.415, x + 0.21, 0.432, 0.006), 0, z + 0.004, {mat: c});                                   // Rahmen unten
  cut(strip([x - 0.17, 0.47], [x - 0.22, 0.75], 0.022), 0, z - 0.008, {mat: c});                                  // Säule
  const con = strip([x - 0.26, 0.76], [x - 0.15, 0.8], 0.05); cut(con, 0, z - 0.004, {mat: c});                    // Konsole
  cut(strip([x - 0.2, 0.7], [x + 0.02, 0.7], 0.014), 0, z + 0.006, {mat: c});                                     // Haltegriff
  cut(circ(x + 0.205, 0.44, 0.016), 0, z + 0.008, {mat: c}); cut(circ(x - 0.19, 0.44, 0.016), 0, z + 0.008, {mat: c});}
treadmill(-0.25, 0.08); treadmill(0.17, 0.1);
// Münzstapel rechts (24 Monatsbeiträge, Seitenansicht)
for (let i = 0; i < 12; i++) {const y = 0.44 + i * 0.022, dx = (R() - 0.5) * 0.008; cut(rrect(0.43 + dx, y, 0.55 + dx, y + 0.02, 0.008), i % 2 ? 0xf2c24e : 0xe6b23e, 0.12 + i * 0.0005);}
// Boden draußen und Pflanzen im Vordergrund
cut(wave(-1.2, 1.2, -0.6, 0.3, 0.02, 5, 0), 0xb9cfa0, 0.14);
cut(wave(-1.2, 1.2, -0.6, 0.22, 0.03, 4, 2), 0x8db07a, 0.17);
for (const [x, s, c] of [[-0.64, 1, 0x5f9e6a], [-0.56, 0.75, 0x7cbf7a], [0.62, 0.9, 0x5f9e6a], [0.54, 0.7, 0x7cbf7a]]) {const leaf = new THREE.Shape(); leaf.moveTo(0, 0); leaf.quadraticCurveTo(0.06 * s, 0.12 * s, 0, 0.26 * s); leaf.quadraticCurveTo(-0.06 * s, 0.12 * s, 0, 0);
  for (const a of [-0.5, 0, 0.45]) {const m = cut(leaf, c, 0.19); m.position.x = x; m.position.y = 0.2; m.rotation.z = a;}}

// ------------------------------------------------------------------ Roter Faden mit 24 Wimpeln (ganz vorne oben)
{const xa = -0.72, xb = 0.72, ya = 1.47, sag = 0.1; const P = u => [xa + (xb - xa) * u, ya - sag * 4 * u * (1 - u)];
  const pts = []; for (let i = 0; i <= 60; i++) {const [x, y] = P(i / 60); pts.push(new THREE.Vector3(x, y, 0.24));}
  const thread = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.0045, 8), new THREE.MeshStandardMaterial({color: RED, roughness: 0.7}));
  thread.castShadow = true; scene.add(thread);
  const cols = [0xf7dd7c, 0x9fe0c6, 0xf2a7c3, 0x9cc8f2];
  const check = canvasTex(128, 160, (g, w, h) => {g.strokeStyle = '#2f5fd0'; g.lineWidth = 14; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(30, 60); g.lineTo(56, 88); g.lineTo(100, 34); g.stroke();});
  for (let i = 0; i < 24; i++) {const u = (i + 0.5) / 24, [x, y] = P(u), [x2, y2] = P(u + 0.01), a = Math.atan2(y2 - y, x2 - x);
    const s = poly([[-0.022, 0], [0.022, 0], [0, -0.06]]); const m = cut(s, cols[i % 4], 0.236); m.position.x = x; m.position.y = y; m.rotation.z = a;
    if (i === 0) {const p = new THREE.Mesh(new THREE.PlaneGeometry(0.036, 0.045), new THREE.MeshStandardMaterial({map: check, transparent: true, roughness: 1})); p.position.set(x, y - 0.022, 0.2435); p.rotation.z = a; scene.add(p);}}}

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 20), W / H, 0.1, 50);
cam.position.set(0, +(q.get('cy') || 0.9), +(q.get('cz') || 7.8)); cam.lookAt(0, +(q.get('cy') || 0.9), 0);
renderer.render(scene, cam); window.ready = true;
