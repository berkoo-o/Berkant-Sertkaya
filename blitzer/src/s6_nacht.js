// ALT (Stiltest vom 09.12.2026, abgelöst durch die helle Fassung in s6.js): stiltest.html?s=6_nacht
// Stil 6 „Cockpit bei Nacht“: Blick vom Fahrersitz durch die Frontscheibe. Vorne rechts blitzt die Säule rot, der Tacho zeigt 63, das Schild sagt 50.
// Straße, Laternen, Häuser mit Licht in den Fenstern und Gegenverkehr; Armaturenbrett, Lenkrad und A-Säule hängen an der Kamera.
import {THREE, PI, R, canvasTex, rbox, glowSprite, RED, T} from './common.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {overlay} from './ov.js';
import {signDraw} from './common.js';
await overlay('');
const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene(); const SKY = 0x0b1020; scene.background = new THREE.Color(SKY); scene.fog = new THREE.Fog(SKY, 25, 120);
scene.add(new THREE.HemisphereLight(0x3a4a78, 0x0a0a10, 0.55));
const cam = new THREE.PerspectiveCamera(72, W / H, 0.05, 300); cam.position.set(1.38, 1.22, 0); cam.lookAt(1.1, 0.95, -30); scene.add(cam);
const add = (p, geo, m, x, y, z) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); p.add(o); return o;};
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.85, ...o});

// ---------------------------------------------------------------- Straße
const asphalt = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#2a2c33'; g.fillRect(0, 0, w, h); for (let i = 0; i < 20000; i++) {const v = 30 + R() * 30; g.fillStyle = `rgb(${v},${v},${v + 4})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}}, {rep: [3, 40]});
const road = add(scene, new THREE.PlaneGeometry(7, 260), std(0xffffff, {map: asphalt, roughness: 0.75}), 0, 0, -125); road.rotation.x = -PI / 2;
const lineM = std(0xe8e8e0, {roughness: 0.6, emissive: 0x222222});
for (let z = -2; z > -250; z -= 9) {const d = add(scene, new THREE.PlaneGeometry(0.14, 3), lineM, 0, 0.01, z - 1.5); d.rotation.x = -PI / 2;}
for (const x of [-3.35, 3.35]) {const l = add(scene, new THREE.PlaneGeometry(0.14, 260), lineM, x, 0.01, -125); l.rotation.x = -PI / 2;}
for (const s of [-1, 1]) {add(scene, new THREE.BoxGeometry(3, 0.14, 260), std(0x5a5c66), s * 5, 0.07, -125); add(scene, new THREE.BoxGeometry(0.2, 0.16, 260), std(0x8a8c96), s * 3.55, 0.08, -125);
  add(scene, new THREE.BoxGeometry(30, 0.1, 260), std(0x1d2a22), s * 21.5, 0.05, -125);}
// ---------------------------------------------------------------- Häuser mit Licht in den Fenstern
function facade(cols, rows) {return canvasTex(256, 256, (g, w, h) => {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); const cw = w / cols, rh = h / rows;
  for (let i = 0; i < cols; i++) for (let k = 0; k < rows; k++) {const on = R() < 0.42; g.fillStyle = on ? ['#ffd88a', '#ffc76a', '#fff0c0', '#9fc8ff'][Math.floor(R() * 4)] : '#0c0d12'; g.fillRect(i * cw + cw * 0.22, k * rh + rh * 0.22, cw * 0.56, rh * 0.5);}});}
for (const s of [-1, 1]) for (let z = -6; z > -150;) {const w = 9 + R() * 8, h = 7 + R() * 9, d = 8, x = s * (8.5 + d / 2 + R() * 1.5);
  const cols = Math.round(w / 2.6), rows = Math.round(h / 3), ft = facade(cols, rows), wall = [0x2a2630, 0x252a33, 0x302a28, 0x23262c][Math.floor(R() * 4)];
  const mats = [0, 1, 2, 3, 4, 5].map(i => (s > 0 ? i === 1 : i === 0) ? new THREE.MeshStandardMaterial({color: wall, roughness: 0.9, emissive: 0xffffff, emissiveMap: ft, emissiveIntensity: 0.9}) : std(wall));
  const b = add(scene, new THREE.BoxGeometry(d, h, w), mats, x, h / 2, z - w / 2); z -= w + 1 + R() * 3;}
// ---------------------------------------------------------------- Laternen, Bäume
const lampM = new THREE.MeshStandardMaterial({color: 0xffe2a8, emissive: 0xffd590, emissiveIntensity: 3});
for (const s of [-1, 1]) for (let z = -8 - (s > 0 ? 6 : 0); z > -140; z -= 24) {const x = s * 4.3;
  add(scene, new THREE.CylinderGeometry(0.07, 0.09, 7, 10), std(0x3a3c44), x, 3.5, z); add(scene, new THREE.BoxGeometry(1.4, 0.1, 0.18), std(0x3a3c44), x - s * 0.6, 7, z);
  add(scene, new THREE.BoxGeometry(0.5, 0.08, 0.3), lampM, x - s * 1.15, 6.94, z);
  if (z > -70) {const L = new THREE.PointLight(0xffd59a, 30, 14, 1.6); L.position.set(x - s * 1.1, 6.5, z); scene.add(L);}}
for (const s of [-1, 1]) for (let z = -20; z > -140; z -= 24) {add(scene, new THREE.CylinderGeometry(0.12, 0.16, 2.2, 8), std(0x2a2320), s * 5.6, 1.1, z); const c = add(scene, new THREE.IcosahedronGeometry(1.5, 1), std(0x142018, {flatShading: true}), s * 5.6, 3.1, z); c.scale.y = 1.2;}
// ---------------------------------------------------------------- Schild 50 und Blitzersäule rechts, die gerade rot blitzt
{const x = 4.1, z = -12; add(scene, new THREE.CylinderGeometry(0.05, 0.05, 2.4, 10), std(0x8a8c96, {metalness: 0.4}), x, 1.2, z);
  const p = add(scene, new THREE.CircleGeometry(0.42, 40), new THREE.MeshStandardMaterial({map: canvasTex(512, 512, signDraw('#d9534f')), roughness: 0.5, emissive: 0xffffff, emissiveMap: canvasTex(512, 512, signDraw('#d9534f')), emissiveIntensity: 0.35}), x, 2.55, z + 0.06); p.rotation.y = -0.12;}
{const x = 4.15, z = -24, G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = -0.15; scene.add(G);
  add(G, rbox(0.55, 3.0, 0.55, 0.06), std(0x7c808a, {roughness: 0.55}), 0, 1.5 + 0.14, 0); add(G, rbox(0.62, 0.12, 0.62, 0.03), std(0x2a2c33), 0, 3.2, 0);
  add(G, rbox(0.4, 0.42, 0.04, 0.02), std(0x101116, {roughness: 0.2}), 0, 2.35, 0.28);
  add(G, new THREE.CircleGeometry(0.15, 32), new THREE.MeshStandardMaterial({color: RED, emissive: RED, emissiveIntensity: 6}), 0, 1.75, 0.3);
  const s = glowSprite('255,25,40', 3.6, 0.95); s.position.set(0, 1.75, 0.5); G.add(s);
  const L = new THREE.PointLight(0xff1830, 110, 26, 1.6); L.position.set(-2.6, 1.4, 3.2); G.add(L);}
// ---------------------------------------------------------------- Gegenverkehr mit Scheinwerfern
{const z = -46, x = -1.8, G = new THREE.Group(); G.position.set(x, 0, z); scene.add(G);
  add(G, rbox(1.8, 0.8, 4.2, 0.2), std(0x1c1e26, {roughness: 0.4, metalness: 0.3}), 0, 0.65, 0); add(G, rbox(1.6, 0.6, 2.2, 0.2), std(0x101218, {roughness: 0.2}), 0, 1.3, 0.2);
  for (const sx of [-0.6, 0.6]) {add(G, new THREE.SphereGeometry(0.13, 16, 12), new THREE.MeshStandardMaterial({color: 0xffffff, emissive: 0xfff4d8, emissiveIntensity: 8}), sx, 0.7, 2.1); const s = glowSprite('255,240,210', 2.2, 0.8); s.position.set(sx, 0.7, 2.3); G.add(s);}}
// eigene Scheinwerfer
{const S = new THREE.SpotLight(0xfff1d8, 120, 60, 0.42, 0.7, 1.2); S.position.set(1.75, 0.8, -2); S.target.position.set(1.6, 0, -24); scene.add(S, S.target);}

// ---------------------------------------------------------------- Innenraum (an der Kamera befestigt)
const I = new THREE.Group(); cam.add(I);
const dashM = new THREE.MeshStandardMaterial({color: 0x15161b, roughness: 0.75}), trimM = new THREE.MeshStandardMaterial({color: 0x25272e, roughness: 0.5, metalness: 0.2});
add(I, rbox(2.4, 0.5, 0.7, 0.12), dashM, 0.25, -0.62, -0.95);                                // Armaturenbrett
add(I, rbox(0.62, 0.16, 0.3, 0.07), dashM, 0.0, -0.36, -0.86);                               // Hutze über dem Tacho
const tacho = canvasTex(1024, 512, (g, w, h) => {g.fillStyle = '#07080b'; g.fillRect(0, 0, w, h);
  const cx = w * 0.5, cy = h * 0.62, r = h * 0.48; g.lineCap = 'round';
  g.strokeStyle = '#2a3446'; g.lineWidth = 10; g.beginPath(); g.arc(cx, cy, r, PI * 0.8, PI * 2.2); g.stroke();
  for (let v = 0; v <= 200; v += 10) {const a = PI * 0.8 + v / 200 * PI * 1.4, l = v % 50 ? 18 : 34; g.strokeStyle = v > 50 && v < 70 ? '#ffffff' : '#9fb4d8'; g.lineWidth = v % 50 ? 4 : 7;
    g.beginPath(); g.moveTo(cx + Math.cos(a) * (r - 8), cy + Math.sin(a) * (r - 8)); g.lineTo(cx + Math.cos(a) * (r - 8 - l), cy + Math.sin(a) * (r - 8 - l)); g.stroke();
    if (v % 50 === 0) T(g, String(v), cx + Math.cos(a) * (r - 78), cy + Math.sin(a) * (r - 78), '600 34px "Inter Tight"', '#9fb4d8');}
  const a = PI * 0.8 + 63 / 200 * PI * 1.4; g.strokeStyle = '#ff8a3c'; g.lineWidth = 9; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a) * (r - 30), cy + Math.sin(a) * (r - 30)); g.stroke();
  g.fillStyle = '#20232c'; g.beginPath(); g.arc(cx, cy, 26, 0, 7); g.fill();
  T(g, '63', cx, cy + 92, '800 96px "Inter Tight"', '#ffffff'); T(g, 'km/h', cx, cy + 160, '600 36px Poppins', '#9fb4d8');});
const hud = canvasTex(1024, 360, (g, w, h) => {g.shadowColor = 'rgba(120,220,255,0.9)'; g.shadowBlur = 18; T(g, '63', w * 0.36, h * 0.5, '800 230px "Inter Tight"', '#e8fbff'); T(g, 'km/h', w * 0.6, h * 0.66, '600 64px Poppins', '#bfefff', 'left');
  g.shadowBlur = 0; g.lineWidth = 16; g.strokeStyle = '#d9534f'; g.fillStyle = '#ffffff'; g.beginPath(); g.arc(w * 0.87, h * 0.42, 70, 0, 7); g.fill(); g.stroke(); T(g, '50', w * 0.87, h * 0.45, '800 72px "Inter Tight"', '#1d1d24');});
add(I, new THREE.PlaneGeometry(0.36, 0.127), new THREE.MeshBasicMaterial({map: hud, transparent: true, opacity: 0.92, depthWrite: false}), -0.03, -0.235, -1.0);
// Lenkrad
{const G = new THREE.Group(); G.position.set(-0.04, -0.6, -0.72); G.rotation.x = -0.35; I.add(G);
  add(G, new THREE.TorusGeometry(0.21, 0.026, 16, 64), new THREE.MeshStandardMaterial({color: 0x30323a, roughness: 0.35, metalness: 0.3}), 0, 0, 0);
  for (const a of [PI * 0.5 + 0.0, PI * 1.15, PI * 1.85]) {const sp = add(G, new THREE.BoxGeometry(0.03, 0.17, 0.02), trimM, Math.cos(a - PI / 2) * 0.0, 0, 0); sp.rotation.z = a; sp.position.set(Math.cos(a) * 0.1, Math.sin(a) * 0.1, 0);}
  add(G, new THREE.CylinderGeometry(0.06, 0.06, 0.04, 24), trimM, 0, 0, 0).rotation.x = PI / 2;}
// A-Säule links, Dachkante, Innenspiegel
{const p = add(I, rbox(0.12, 1.4, 0.1, 0.04), dashM, -0.56, 0.08, -0.9); p.rotation.z = -0.42;
  add(I, rbox(2.4, 0.2, 0.6, 0.06), dashM, 0.2, 0.58, -0.9);
  const m = add(I, rbox(0.26, 0.08, 0.03, 0.02), dashM, 0.2, 0.42, -0.62); add(I, new THREE.PlaneGeometry(0.23, 0.06), new THREE.MeshStandardMaterial({color: 0x2a3550, roughness: 0.1, metalness: 0.6}), 0.2, 0.42, -0.604);}
// der rote Blitz färbt den Innenraum kurz rot
{const L = new THREE.PointLight(0xff2035, 2.2, 3, 1.5); L.position.set(0.5, 0.2, -1.4); I.add(L); I.add(new THREE.AmbientLight(0x404858, 0.6));}

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}));
composer.addPass(new RenderPass(scene, cam)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.55, 0.55, 0.82)); composer.addPass(new OutputPass());
composer.render(); window.ready = true;
