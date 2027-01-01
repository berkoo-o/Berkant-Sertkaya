// Stil 3 „Nacht-Diorama“ (wie das Strom-Video): ein Fitnessstudio als Modell auf dicker dunkler Platte mit LED-Kante, dunkles Zimmer, kühles Licht von rechts.
// Hinter der Glasfront stehen sechs Laufbänder, nur auf einem läuft jemand. Roter Faden: die rote LED-Anzeige an der Rückwand („HEUTE DA: 1“).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {overlay} from './ov.js';
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const q = new URLSearchParams(location.search);
document.body.style.background = '#0f0f12';
await overlay('');
let seed = 31; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const rbox = (w, h, d, r = 0.01) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
function canvasTex(w, h, draw) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;}
const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const _m = {}; const mat = (c, r = 0.85, m = 0) => _m[c + '_' + r + '_' + m] || (_m[c + '_' + r + '_' + m] = new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m}));
const hdr = (c, i) => new THREE.Color(c).multiplyScalar(i);
const glowMat = (c, i) => new THREE.MeshBasicMaterial({color: hdr(c, i)});
function mesh(par, geo, m, x = 0, y = 0, z = 0, cast = true) {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;}
const box = (par, w, h, d, m, x, y, z, cast = true) => mesh(par, new THREE.BoxGeometry(w, h, d), m, x, y, z, cast);
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const dotTex = canvasTex(128, 128, (g, w, h) => {const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.2, 'rgba(255,255,255,.7)'); r.addColorStop(.5, 'rgba(255,255,255,.16)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);});
const poolTex = canvasTex(128, 128, (g, w, h) => {const r = g.createRadialGradient(64, 64, 10, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,.95)'); r.addColorStop(.45, 'rgba(255,255,255,.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);});
const halo = (par, c, i, s, x, y, z) => {const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: dotTex, color: hdr(c, i), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true})); sp.scale.set(s, s, 1); sp.position.set(x, y, z); par.add(sp); return sp;};
const pool = (par, c, i, s, x, z, sz = s) => {const p = new THREE.Mesh(new THREE.PlaneGeometry(s, sz), new THREE.MeshBasicMaterial({map: poolTex, color: hdr(c, i), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false})); p.rotation.x = -PI / 2; p.position.set(x, 0.006, z); par.add(p); return p;};

const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0f0f12);
const cam = new THREE.PerspectiveCamera(24, W / H, 0.1, 200);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}));
composer.addPass(new RenderPass(scene, cam)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.42, 0.6, 0.85)); composer.addPass(new OutputPass());

// ------------------------------------------------------------------ Zimmer: Tisch, unscharfes Bücherregal hinten rechts, kühles Licht von rechts
{const tt = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#0f0f12'; g.fillRect(0, 0, w, h); const b = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w * 0.45); b.addColorStop(0, '#1c1c20'); b.addColorStop(0.5, '#17171a'); b.addColorStop(1, '#0f0f12'); g.fillStyle = b; g.fillRect(0, 0, w, h); const r = g.createRadialGradient(w * 0.78, h * 0.4, 0, w * 0.78, h * 0.4, w * 0.42); r.addColorStop(0, 'rgba(52,58,104,1)'); r.addColorStop(0.5, 'rgba(38,42,70,0.6)'); r.addColorStop(1, 'rgba(26,26,29,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);});
  const table = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({map: tt})); table.position.set(0, -0.42, 0); table.rotation.x = -PI / 2; scene.add(table);
  const shelf = canvasTex(1664, 512, (g, w, h) => {g.fillStyle = '#0f0f12'; g.fillRect(0, 0, w, h); const cols = ['#2a3a6a', '#234f38', '#6a5122', '#5c2328', '#382f5c', '#22485c', '#51442c', '#2b382e', '#44233e', '#1e3152', '#604824', '#2e544b']; let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    g.filter = 'blur(5px)'; for (let row = 0; row < 5; row++) {const y0 = row * 102; g.fillStyle = '#19181c'; g.fillRect(0, y0 + 94, w, 9); let x = 20; while (x < w - 20) {const bw = 14 + r() * 24, bh = 58 + r() * 30; if (r() < 0.08) {x += bw * 1.6; continue;} g.fillStyle = cols[Math.floor(r() * cols.length)]; g.globalAlpha = 0.5 + r() * 0.5; g.fillRect(x, y0 + 94 - bh, bw - 3, bh); x += bw;}} g.globalAlpha = 1; g.filter = 'none';
    const v = g.createLinearGradient(0, 0, w, 0); v.addColorStop(0, 'rgba(15,15,18,1)'); v.addColorStop(0.42, 'rgba(15,15,18,0.55)'); v.addColorStop(0.7, 'rgba(15,15,18,0.15)'); v.addColorStop(1, 'rgba(15,15,18,0.3)'); g.fillStyle = v; g.fillRect(0, 0, w, h);});
  const sp = new THREE.Mesh(new THREE.PlaneGeometry(14, 4.3), new THREE.MeshBasicMaterial({map: shelf, fog: false})); sp.position.set(-0.6, 1.6, -6.5); sp.rotation.y = PI / 5; scene.add(sp);}
scene.add(new THREE.HemisphereLight(0x8c95b8, 0x1a1612, 0.42));
const moon = new THREE.DirectionalLight(0xb8c6f0, 0.55); moon.position.set(5, 7, 4); moon.castShadow = true; moon.shadow.mapSize.set(4096, 4096);
Object.assign(moon.shadow.camera, {left: -3, right: 3, top: 3, bottom: -3, near: 1, far: 20}); moon.shadow.bias = -0.0005; moon.shadow.normalBias = 0.01; moon.shadow.radius = 4; scene.add(moon);
const rim = new THREE.DirectionalLight(0x5c6cdc, 0.5); rim.position.set(6, 2, -3); scene.add(rim);

// ------------------------------------------------------------------ Platte mit LED-Kante
const PW = 3.5, PD = 2.4;
box(scene, PW + 0.12, 0.3, PD + 0.12, new THREE.MeshStandardMaterial({color: 0x2b2a2e, roughness: 0.8}), 0, -0.27, 0);
box(scene, PW, 0.12, PD, mat(0x8a8782, 0.9), 0, -0.06, 0);
{const lm = glowMat(0xcfe0ff, 1.1); for (const [w, d, x, z] of [[PW + 0.1, 0.02, 0, PD / 2 + 0.055], [PW + 0.1, 0.02, 0, -PD / 2 - 0.055], [0.02, PD + 0.1, PW / 2 + 0.055, 0], [0.02, PD + 0.1, -PW / 2 - 0.055, 0]]) box(scene, w, 0.018, d, lm, x, -0.12, z, false);}
// Bodenflächen: Wiese, Gehweg, Straße
box(scene, PW, 0.01, PD, mat(0x47583f, 0.95), 0, 0.005, 0);
box(scene, PW, 0.016, 0.42, mat(0x8d8a86, 0.9), 0, 0.008, 0.44);
box(scene, PW, 0.012, 0.5, mat(0x2c2e33, 0.85), 0, 0.006, 0.9);
for (let x = -1.6; x < 1.7; x += 0.32) box(scene, 0.16, 0.004, 0.025, mat(0xdcdad2, 0.7), x, 0.013, 0.9, false);
box(scene, PW, 0.03, 0.04, mat(0xb7b3ab, 0.85), 0, 0.015, 0.65);   // Bordstein

// ------------------------------------------------------------------ Studio (Glasfront nach vorne)
const BW = 2.5, BD = 0.92, BH = 0.84, BZ = -0.26;
const S = grp(scene, 0, 0, BZ);
const wallM = mat(0x4a4c55, 0.85), inM = mat(0xe8e2d6, 0.9), frameM = mat(0x24262c, 0.5, 0.3);
box(S, BW, BH, 0.06, wallM, 0, BH / 2, -BD / 2 + 0.03);                              // Rückwand außen
box(S, BW - 0.12, BH - 0.06, 0.01, inM, 0, BH / 2, -BD / 2 + 0.065, false);          // Rückwand innen (hell)
for (const sx of [-1, 1]) {box(S, 0.06, BH, BD, wallM, sx * (BW / 2 - 0.03), BH / 2, 0); box(S, 0.01, BH - 0.06, BD - 0.1, inM, sx * (BW / 2 - 0.065), BH / 2, 0, false);}
box(S, BW - 0.12, 0.02, BD - 0.06, mat(0x5a5b63, 0.9), 0, 0.03, 0);                 // Gummiboden
box(S, BW + 0.1, 0.05, BD + 0.1, mat(0x33353c, 0.7), 0, BH + 0.025, 0);              // Dach
box(S, BW + 0.06, 0.1, 0.05, frameM, 0, BH - 0.05, BD / 2);                          // Blende über dem Glas
box(S, BW, 0.05, 0.05, frameM, 0, 0.025, BD / 2);                                    // Sockel
// Glas und Pfosten: fünf Fensterfelder, rechts die Tür in einem eigenen Feld
const glassM = new THREE.MeshStandardMaterial({color: 0xa8c4dc, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.12, depthWrite: false});
const gl = new THREE.Mesh(new THREE.PlaneGeometry(BW - 0.08, BH - 0.15), glassM); gl.position.set(0, 0.05 + (BH - 0.15) / 2, BD / 2); S.add(gl);
const posts = [-1.21, -0.6, 0.0, 0.63, 0.86, 1.21];
for (const x of posts) box(S, 0.028, BH - 0.14, 0.04, frameM, x, 0.05 + (BH - 0.14) / 2, BD / 2);
{const D = grp(S, 1.035, 0, BD / 2 + 0.005); box(D, 0.012, 0.42, 0.012, mat(0xc9ccd6, 0.3, 0.8), -0.12, 0.3, 0.02); box(D, 0.33, 0.02, 0.03, frameM, 0, 0.5, 0);}
// Dachschild (Firmenschild gehört aufs Dach)
{const t = canvasTex(1024, 220, (g, w, h) => {g.clearRect(0, 0, w, h); T(g, 'FITNESS', w / 2, h / 2 + 8, '800 170px "Inter Tight"', '#ffffff');});
  const sg = grp(S, -0.2, BH + 0.05, BD / 2 - 0.12);
  box(sg, 0.03, 0.12, 0.03, frameM, -0.4, 0.06, -0.02); box(sg, 0.03, 0.12, 0.03, frameM, 0.4, 0.06, -0.02);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.24), new THREE.MeshBasicMaterial({map: t, color: hdr(0xf4f7ff, 1.6), transparent: true})); p.position.set(0, 0.22, 0); sg.add(p);
  halo(sg, 0xdfe8ff, 0.12, 0.9, 0, 0.22, -0.05);}
// Licht innen: warmweiß, gleichmäßig
for (const x of [-0.8, 0, 0.8]) {const L = new THREE.PointLight(0xfff1dc, 0.9, 2.2, 1.4); L.position.set(x, BH - 0.12, 0); S.add(L);
  box(S, 0.5, 0.012, 0.05, glowMat(0xfff4e6, 1.4), x, BH - 0.012, 0.15, false); box(S, 0.5, 0.012, 0.05, glowMat(0xfff4e6, 1.4), x, BH - 0.012, -0.3, false);}
// Lichtschein vor der Glasfront auf dem Gehweg
pool(scene, 0xffd9a8, 0.33, 1, 0, 0.42, 1).scale.set(2.6, 0.75, 1);
// Laufbänder (Blick zur Straße, also nach +z)
const tmM = mat(0x2e3038, 0.6, 0.2), beltM = mat(0x16171b, 0.9), postM = mat(0xc9ccd6, 0.35, 0.6);
const scr = canvasTex(128, 64, (g, w, h) => {g.fillStyle = '#7fd0ff'; g.fillRect(0, 0, w, h);});
function treadmill(x, z) {const G = grp(S, x, 0.04, z);
  mesh(G, rbox(0.17, 0.045, 0.4, 0.015), tmM, 0, 0.0225, 0); box(G, 0.13, 0.006, 0.34, beltM, 0, 0.047, -0.01, false);
  for (const sx of [-1, 1]) {const p = mesh(G, new THREE.CylinderGeometry(0.008, 0.008, 0.3, 8), postM, sx * 0.075, 0.18, 0.17); p.rotation.x = 0.12; box(G, 0.014, 0.014, 0.13, postM, sx * 0.082, 0.27, 0.12);}
  const C = grp(G, 0, 0.33, 0.2); C.rotation.x = 0.5; mesh(C, rbox(0.18, 0.08, 0.03, 0.01), tmM, 0, 0, 0);
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.045), new THREE.MeshBasicMaterial({color: hdr(0x7fd0ff, 1.2)})); sc.position.set(0, 0, -0.016); sc.rotation.y = PI; C.add(sc);
  return G;}
const TX = [-0.98, -0.66, -0.34, -0.02, 0.3, 0.62];
TX.forEach(x => treadmill(x, 0.06));
// Läuferin auf dem dritten Band, mitten im Schritt
function figure(par, x, y, z, ry, body, o = {}) {const G = grp(par, x, y, z, ry); const s = o.s || 1; G.scale.setScalar(s);
  const skin = mat(0xe0a87e, 0.8), dark = mat(0x2b2b33, 0.8), bm = mat(body, 0.75);
  const legs = [-1, 1].map(sx => {const L = grp(G, sx * 0.022, 0.13, 0); mesh(L, new THREE.CapsuleGeometry(0.017, 0.1, 4, 8), dark, 0, -0.065, 0); return L;});
  mesh(G, new THREE.CapsuleGeometry(0.04, 0.08, 4, 10), bm, 0, 0.19, 0);
  const arms = [-1, 1].map(sx => {const A = grp(G, sx * 0.05, 0.24, 0); mesh(A, new THREE.CapsuleGeometry(0.012, 0.07, 4, 8), bm, 0, -0.045, 0); return A;});
  mesh(G, new THREE.SphereGeometry(0.035, 16, 12), skin, 0, 0.29, 0); mesh(G, new THREE.SphereGeometry(0.037, 16, 10, 0, PI * 2, 0, PI * 0.45), mat(o.hair ?? 0x3b2a20, 0.9), 0, 0.296, -0.004);
  return {G, legs, arms};}
{const r = figure(S, -0.34, 0.09, 0.02, 0, 0xf2a7c3, {hair: 0xd9a441}); r.legs[0].rotation.x = 0.5; r.legs[1].rotation.x = -0.45; r.arms[0].rotation.x = -0.6; r.arms[1].rotation.x = 0.6;}
// Rückwand innen: Spiegel, Hantelablage, rote LED-Anzeige (roter Faden)
{const mt = canvasTex(512, 128, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, '#5b6577'); gr.addColorStop(0.5, '#8d98aa'); gr.addColorStop(1, '#5b6577'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.26), new THREE.MeshStandardMaterial({map: mt, roughness: 0.2, metalness: 0.3})); m.position.set(-0.62, 0.3, -BD / 2 + 0.072); S.add(m);
  const rack = grp(S, 0.75, 0.03, -BD / 2 + 0.16); for (const y of [0.07, 0.15]) box(rack, 0.5, 0.015, 0.1, tmM, 0, y, 0);
  for (const sx of [-1, 1]) box(rack, 0.015, 0.17, 0.1, tmM, sx * 0.24, 0.085, 0);
  for (let i = 0; i < 6; i++) for (const y of [0.09, 0.17]) {const d = mesh(rack, new THREE.CylinderGeometry(0.016, 0.016, 0.06, 8), mat([0x5b8ef0, 0xf2a7c3, 0x9fe0c6][i % 3], 0.7), -0.2 + i * 0.08, y, 0); d.rotation.z = PI / 2;}
  const led = canvasTex(640, 200, (g, w, h) => {g.fillStyle = '#120608'; g.fillRect(0, 0, w, h); g.font = '800 92px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ff2a35'; g.fillText('HEUTE DA: 1', w / 2, h / 2 + 4); g.fillStyle = 'rgba(18,6,8,0.55)'; for (let x = 0; x < w; x += 8) g.fillRect(x, 0, 2, h); for (let y = 0; y < h; y += 8) g.fillRect(0, y, w, 2);});
  box(S, 0.48, 0.17, 0.03, frameM, 0.39, 0.4, -BD / 2 + 0.08);
  const lp = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.14), new THREE.MeshBasicMaterial({map: led, color: hdr(0xffffff, 1.5)})); lp.position.set(0.39, 0.4, -BD / 2 + 0.097); S.add(lp);
  halo(S, RED, 0.18, 0.5, 0.39, 0.4, -BD / 2 + 0.15);}
// Empfangstresen hinter der Tür
{const G = grp(S, 1.0, 0.04, -0.2); mesh(G, rbox(0.3, 0.16, 0.12, 0.02), mat(0xe8e2d6, 0.8), 0, 0.08, 0); mesh(G, rbox(0.1, 0.07, 0.01, 0.004), glowMat(0x9fd4ff, 0.9), 0.05, 0.2, -0.03);}

// ------------------------------------------------------------------ Draußen: Laternen, Bäume, Autos, Fußgänger mit Pizza
function lamp(x, z) {const G = grp(scene, x, 0, z); mesh(G, new THREE.CylinderGeometry(0.01, 0.014, 0.62, 8), mat(0x3a3d44, 0.6, 0.4), 0, 0.31, 0);
  box(G, 0.09, 0.016, 0.03, mat(0x3a3d44, 0.6, 0.4), 0, 0.62, 0.035); box(G, 0.06, 0.008, 0.03, glowMat(0xffd39a, 2.2), 0, 0.61, 0.05, false);
  halo(G, 0xffc98a, 0.5, 0.35, 0, 0.6, 0.05); pool(G, 0xffc07a, 0.5, 0.75, 0, 0.08);}
lamp(-1.38, 0.6); lamp(1.38, 0.6);
function tree(x, z, s = 1) {const G = grp(scene, x, 0, z); G.scale.setScalar(s); mesh(G, new THREE.CylinderGeometry(0.02, 0.028, 0.2, 8), mat(0x4a3526, 0.9), 0, 0.1, 0);
  for (const [dx, dy, dz, r] of [[0, 0.3, 0, 0.14], [0.07, 0.38, 0.02, 0.1], [-0.06, 0.36, -0.03, 0.1]]) mesh(G, new THREE.IcosahedronGeometry(r, 1), mat(0x2f5a3a, 0.9), dx, dy, dz);}
tree(-1.55, -0.2, 1.1); tree(-1.5, 0.3, 0.9); tree(1.55, -0.3, 1.05); tree(1.58, 0.15, 0.85);
function car(x, z, dir, col, lightsOn) {const G = grp(scene, x, 0, z, dir > 0 ? 0 : PI); const cm = mat(col, 0.4, 0.3);
  mesh(G, rbox(0.3, 0.07, 0.14, 0.02), cm, 0, 0.055, 0); mesh(G, rbox(0.17, 0.06, 0.125, 0.02), cm, -0.02, 0.11, 0);
  box(G, 0.172, 0.045, 0.127, mat(0x1b2230, 0.15, 0.5), -0.02, 0.112, 0, false);
  for (const [wx, wz] of [[-0.09, -0.07], [0.09, -0.07], [-0.09, 0.07], [0.09, 0.07]]) {const w = mesh(G, new THREE.CylinderGeometry(0.03, 0.03, 0.02, 14), mat(0x111114, 0.8), wx, 0.03, wz); w.rotation.x = PI / 2;}
  for (const s of [-1, 1]) {box(G, 0.006, 0.014, 0.026, glowMat(0xfff4e0, lightsOn ? 2.4 : 0.3), 0.151, 0.065, s * 0.045, false); box(G, 0.006, 0.012, 0.026, glowMat(RED, lightsOn ? 1.6 : 0.4), -0.151, 0.07, s * 0.045, false);}
  if (lightsOn) {const p = pool(G, 0xfff0d0, 0.35, 0.5, 0.38, 0, 0.3); p.position.y = 0.014;}
  return G;}
car(-0.55, 0.77, 1, 0x6f8fb0, false); car(0.75, 1.02, -1, 0xc9b27a, true);
{const p = figure(scene, -1.56, 0.016, 0.47, PI / 2, 0x5b8ef0, {s: 1.05}); p.legs[0].rotation.x = 0.35; p.legs[1].rotation.x = -0.35; p.arms[0].rotation.x = -0.9; p.arms[1].rotation.x = -0.9;
  mesh(p.G, new THREE.BoxGeometry(0.1, 0.018, 0.1), mat(0xe0c9a0, 0.9), 0, 0.2, 0.08);}
// Fahrradständer mit Rad
{const G = grp(scene, 1.56, 0, 0.42); for (let i = 0; i < 3; i++) {const t = mesh(G, new THREE.TorusGeometry(0.04, 0.006, 6, 16, PI), mat(0x9aa0aa, 0.4, 0.6), i * 0.06 - 0.06, 0, 0); t.rotation.y = PI / 2;}
  for (const dz of [-0.07, 0.07]) {const w = mesh(G, new THREE.TorusGeometry(0.045, 0.006, 6, 20), mat(0x22252b, 0.6), 0.0, 0.05, dz); w.rotation.y = PI / 2;}
  box(G, 0.008, 0.008, 0.14, mat(0xc04a4a, 0.5), 0, 0.075, 0);}

// ------------------------------------------------------------------ Kamera
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
function fit(pts, az, el, B) {const c = new THREE.PerspectiveCamera(24, W / H, 0.1, 200); const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  let t = new THREE.Box3().setFromPoints(pts).getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 40; it++) {c.position.copy(t).addScaledVector(dir, d); c.lookAt(t); c.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const v = p.clone().project(c), px = (v.x + 1) / 2 * W, py = (1 - v.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)); const vh = 2 * d * Math.tan(12 * PI / 180), right = V3(1, 0, 0).applyQuaternion(c.quaternion), up = V3(0, 1, 0).applyQuaternion(c.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  cam.position.copy(c.position); cam.quaternion.copy(c.quaternion);}
const pts = []; for (const x of [-PW / 2, PW / 2]) for (const y of [-0.42, 0.96]) for (const z of [-PD / 2, PD / 2]) pts.push(V3(x, y, z));
fit(pts, +(q.get('az') || -12), +(q.get('el') || 15), {x0: 40, x1: 1040, y0: 600, y1: 1390});
composer.render(); window.ready = true;
