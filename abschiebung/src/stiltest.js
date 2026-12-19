// „Abschiebungen“: drei Stiltests für den Einstieg (19.12.2026). Alle zeigen dieselbe Szene: eine große Abflugtafel mit echten
// Fallblatt-Klappen; zwölf geplante Rückführungen stehen auf „GEPLANT“, sieben davon fallen auf ein rotes „GESCHEITERT“ (7 von 12 ≈ 59 %).
// s=1 „Terminal-Modell“: weißes Architekturmodell einer Abflughalle bei Tageslicht, bunte Reisende, Flugzeug vor dem Fenster.
// s=2 „Blaue Stunde“: dieselbe Halle als realistische Miniatur am Abend, warmes Licht drinnen, blauer Himmel und Vorfeld-Lichter draußen.
// s=3 „Anzeigetafel Noir“: nur die Tafel im Dunkeln auf spiegelndem Boden, Lichtkegel von oben, ferne Lichter unscharf dahinter.
// ?t=<Sekunde> setzt die Zeit (0–4), window.renderFrame(f) für Vorschau-Clips (30 fps, 120 Bilder).
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {HorizontalTiltShiftShader} from 'three/addons/shaders/HorizontalTiltShiftShader.js';
import {VerticalTiltShiftShader} from 'three/addons/shaders/VerticalTiltShiftShader.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {makeBoard} from './board.js';

const W = 1080, H = 1920, PI = Math.PI, RED = '#E01E2B';
const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 1);
await Promise.all(['700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Renderer ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 300);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.004) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const phys = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.4, metalness: 0, ...o});
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const $ = id => document.getElementById(id);
const glow = (c, i = 1) => new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color(c), emissiveIntensity: i});

// ---------- Tafel (12 Rückführungen, sieben scheitern) ----------
const ROWS = [['06:10', 'ISTANBUL', 1], ['06:25', 'TIFLIS', 0], ['06:40', 'SKOPJE', 1], ['07:05', 'TIRANA', 1], ['07:20', 'BELGRAD', 0], ['07:45', 'CHISINAU', 1],
  ['08:10', 'MADRID', 0], ['08:30', 'WIEN', 1], ['08:55', 'ALGIER', 1], ['09:15', 'LAGOS', 0], ['09:40', 'ISLAMABAD', 1], ['10:05', 'ERBIL', 0]]
  .map(([time, dest, fail]) => ({time, dest, fail: !!fail}));
const BOARDLOOK = {
  1: {flap: '#1e2026', flapHi: '#2b2e36', flapLo: '#16181d', gap: '#08090b', pin: '#3a3d45', ink: '#f4f1ea', red: '#ff3341', headBg: '#121318', headInk: '#f4f1ea', headSub: '#8b8f99', glow: '#ffffff', glowI: 0.05, rough: 0.4},
  2: {flap: '#1b1d22', flapHi: '#272a31', flapLo: '#131418', gap: '#060607', pin: '#34373e', ink: '#ece4d2', red: '#ff3341', headBg: '#101114', headInk: '#ece4d2', headSub: '#878a92', glow: '#ffffff', glowI: 0.07, rough: 0.38, ledI: 2.4},
  3: {flap: '#17181c', flapHi: '#24262c', flapLo: '#0f1013', gap: '#040405', pin: '#2c2e34', ink: '#f2f0ea', red: '#ff2b3a', headBg: '#0c0d10', headInk: '#f2f0ea', headSub: '#7d808a', glow: '#ffffff', glowI: 0.06, rough: 0.34, ledI: 3}}[STYLE];
const BOARD = makeBoard({rows: ROWS, look: BOARDLOOK, t0: 0.45, stagger: 0.13, dt: 0.05, seed: 11, clock: ['06:58', '06:59', 1.1],
  frameMat: std(STYLE === 1 ? '#2a2c32' : '#1c1d21', {metalness: 0.55, roughness: 0.42}), railMat: std('#2e3036', {metalness: 0.6, roughness: 0.4}), backMat: std('#060607', {roughness: 0.9})});
const BW = BOARD.W, BH = BOARD.H;

// ---------- Reisende ----------
const SKIN = ['#f0c9a8', '#d9a982', '#b98463', '#8a5a3c', '#f4d3b8', '#c99572'], HAIR = ['#2a1d14', '#5a3a22', '#9a9a98', '#c9a36b', '#151313', '#7a4a2a'];
const CLOTH1 = ['#e58f6f', '#6f9fd8', '#f2c14e', '#7cc6a4', '#b48ad6', '#ef8fa8', '#4f7bbd', '#f0a85e', '#5fb3b3', '#9bbf5a'];
const CLOTH2 = ['#2e4266', '#6b4a3a', '#3f5d4b', '#7a6a58', '#4a4f6a', '#8a5f4a', '#5a6670', '#2f3a3f', '#6d5a7a', '#9a8a70'];
const BAGS1 = ['#f2c14e', '#e58f6f', '#6f9fd8', '#7cc6a4', '#ffffff', '#b48ad6'], BAGS2 = ['#2b2f38', '#7a5a3a', '#3e4a5e', '#8b8f96', '#5a3e2e'];
const MC = new Map(), MM = (c, r = 0.6, o = {}) => {const k = c + r; if (!MC.has(k)) MC.set(k, std(c, {roughness: r, ...o})); return MC.get(k);};
function traveler(par, x, z, ry, seed, light) {const R = rng(seed), pick = a => a[Math.floor(R() * a.length)];
  const g = grp(par, x, 0, z); g.rotation.y = ry; g.scale.setScalar(1.2);
  const top = MM(pick(light ? CLOTH1 : CLOTH2), 0.7), pants = MM(pick(light ? ['#2e3a52', '#e9e3d6', '#5a6b8a', '#3b3b42'] : ['#22252c', '#3a3530', '#2c3440']), 0.75);
  const skin = MM(pick(SKIN), 0.5), hair = MM(pick(HAIR), 0.8), woman = R() < 0.45;
  for (const sx of [-1, 1]) add(g, new THREE.CapsuleGeometry(0.011, 0.13, 4, 10), pants, sx * 0.013, 0.075, 0);
  for (const sx of [-1, 1]) add(g, rbox(0.022, 0.012, 0.036, 0.005), MM('#1c1c20', 0.6), sx * 0.013, 0.006, 0.006);
  const ty = 0.2, torso = add(g, new THREE.CapsuleGeometry(0.026, 0.06, 6, 14), top, 0, ty, 0); torso.scale.set(1.12, 1, 0.74);
  add(g, new THREE.CylinderGeometry(0.0075, 0.009, 0.016, 10), skin, 0, ty + 0.05, 0);
  const head = add(g, new THREE.SphereGeometry(0.0185, 18, 14), skin, 0, ty + 0.073, 0.002); head.scale.set(0.92, 1.06, 0.98);
  const hm = add(g, new THREE.SphereGeometry(0.0195, 18, 12, 0, PI * 2, 0, woman ? PI * 0.62 : PI * 0.5), hair, 0, ty + 0.075, -0.002); hm.scale.set(0.95, 1.05, 1.02); hm.rotation.x = -0.35;
  if (woman && R() < 0.7) {const b = add(g, new THREE.CapsuleGeometry(0.0155, 0.02, 4, 12), hair, 0, ty + 0.06, -0.009); b.scale.set(1.08, 1, 0.7);}
  const bag = R() < 0.65, pack = !bag && R() < 0.6;
  for (const sx of [-1, 1]) {const sh = grp(g, sx * 0.03, ty + 0.03, 0); add(sh, new THREE.CapsuleGeometry(0.0085, 0.045, 4, 10), top, 0, -0.026, 0);
    const el = grp(sh, 0, -0.052, 0); add(el, new THREE.CapsuleGeometry(0.008, 0.04, 4, 10), top, 0, -0.022, 0); add(el, new THREE.SphereGeometry(0.0082, 10, 8), skin, 0, -0.048, 0);
    sh.rotation.z = sx * (bag && sx > 0 ? 0.26 : 0.06); sh.rotation.x = 0.04; el.rotation.x = -0.1;}
  if (bag) {const bm = MM(pick(light ? BAGS1 : BAGS2), 0.45), b = grp(g, 0.066, 0, 0.012);
    add(b, rbox(0.03, 0.1, 0.066, 0.008), bm, 0, 0.062, 0); for (const zz of [-0.024, 0.024]) add(b, new THREE.CylinderGeometry(0.0055, 0.0055, 0.006, 10), MM('#1c1c20'), 0, 0.006, zz).rotation.z = PI / 2;
    for (const zz of [-0.008, 0.008]) add(b, new THREE.CylinderGeometry(0.0018, 0.0018, 0.05, 6), MM('#9a9ca2', 0.3, {metalness: 0.8}), 0, 0.135, zz);
    add(b, rbox(0.008, 0.007, 0.024, 0.003), MM('#1c1c20'), 0, 0.16, 0);}
  if (pack) add(g, rbox(0.044, 0.06, 0.026, 0.008), MM(pick(light ? BAGS1 : BAGS2), 0.6), 0, ty - 0.004, -0.03);
  return g;}

// ---------- Halle (s=1 und s=2) ----------
const BY = 0.78 + BH / 2, WALLZ = -1.0, CEIL = 3.25;
function plane3D(par, o) {   // Verkehrsflugzeug, Rumpf entlang x, Bug bei +x
  const g = grp(par), L = 6.6, Rr = 0.36;
  const fus = tex(2048, 512, (c, w, h) => {c.fillStyle = o.body; c.fillRect(0, 0, w, h);
    c.fillStyle = o.belly; c.fillRect(0, h * 0.0, w, h * 0.04); c.fillRect(0, h * 0.42, w, h * 0.16);
    c.fillStyle = o.stripe; c.fillRect(0, h * 0.075, w, h * 0.018);
    for (let i = 0; i < 46; i++) {const y = h * (0.06 + i * 0.0172 + 0.12); if (y > h * 0.9) break;}
    // Fensterreihe (Seite zur Kamera, etwas über der Mitte): u ≈ 0.97 → x nahe dem rechten Rand
    c.fillStyle = o.win; for (let i = 0; i < 38; i++) {const y = h * (0.2 + i * 0.019); c.beginPath(); c.ellipse(w * 0.968, y, w * 0.0042, h * 0.0062, 0, 0, 7); c.fill();}
    c.fillStyle = o.stripe; c.fillRect(w * 0.982, 0, w * 0.006, h);});
  const fm = std('#ffffff', {map: fus, roughness: 0.35, ...(o.winGlow ? {emissiveMap: fus, emissive: new THREE.Color(o.winGlow), emissiveIntensity: 0.9} : {})});
  if (o.winGlow) fm.onBeforeCompile = sh => {sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>',
    '#ifdef USE_EMISSIVEMAP\nvec4 emc = texture2D(emissiveMap, vEmissiveMapUv); float wk = step(0.5, emc.r) * step(emc.b, 0.75) * step(0.55, emc.g); totalEmissiveRadiance *= wk;\n#endif');};
  const body = new THREE.CylinderGeometry(Rr, Rr, L, 48, 1, true); body.rotateZ(-PI / 2);
  add(g, body, fm, 0, 0, 0);
  const nose = add(g, new THREE.SphereGeometry(Rr, 40, 24, 0, PI * 2, 0, PI / 2), MM(o.body, 0.35), L / 2, 0, 0); nose.rotation.z = -PI / 2; nose.scale.set(1, 1.55, 1);
  const cock = add(g, rbox(0.12, 0.05, 0.36, 0.02), MM(o.cockpit, 0.2), L / 2 + 0.36, 0.14, 0); cock.rotation.z = -0.35;
  const tail = new THREE.CylinderGeometry(Rr, 0.08, 1.7, 40, 1, true); tail.rotateZ(PI / 2); const tm = add(g, tail, MM(o.body, 0.35), -L / 2 - 0.85, 0.12, 0); tm.scale.set(1, 1, 1);
  // Seitenleitwerk
  const fin = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(1.05, 0), new THREE.Vector2(0.55, 1.25), new THREE.Vector2(0.15, 1.25)].map(v => v));
  const fg = new THREE.ExtrudeGeometry(fin, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.015, bevelSegments: 2}); fg.translate(-0.5, 0, -0.025); fg.scale(-1, 1, 1);
  add(g, fg, MM(o.tail, 0.35), -L / 2 - 0.7, 0.3, 0);
  for (const sz of [-1, 1]) {const hs = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(0.7, 0), new THREE.Vector2(0.45, 1.1), new THREE.Vector2(0.15, 1.1)]);
    const hg = new THREE.ExtrudeGeometry(hs, {depth: 0.03, bevelEnabled: false}); hg.rotateX(sz * PI / 2); hg.scale(-1, 1, 1); add(g, hg, MM(o.body, 0.35), -L / 2 - 0.85, 0.16, sz * 0.05);
    // Tragflügel mit Pfeilung, Triebwerk darunter
    const ws = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(1.55, 0), new THREE.Vector2(0.55, 2.9), new THREE.Vector2(0.15, 2.9)]);
    const wg = new THREE.ExtrudeGeometry(ws, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 1}); wg.rotateX(sz * PI / 2); wg.scale(-1, 1, 1);
    add(g, wg, MM(o.body, 0.35), 0.55, -0.2, sz * 0.2);
    const eng = grp(g, 0.25, -0.42, sz * 1.15);
    add(eng, new THREE.CylinderGeometry(0.17, 0.15, 0.7, 32), MM(o.engine, 0.3), 0, 0, 0).rotation.z = PI / 2;
    add(eng, new THREE.CylinderGeometry(0.13, 0.13, 0.02, 32), MM('#2a2c31', 0.5), 0.355, 0, 0).rotation.z = PI / 2;
    add(eng, rbox(0.4, 0.16, 0.05, 0.02), MM(o.body, 0.35), -0.05, 0.14, 0);
    // Fahrwerk
    add(g, new THREE.CylinderGeometry(0.02, 0.02, 0.32, 10), MM('#8a8d93', 0.3, {metalness: 0.7}), -0.1, -0.5, sz * 0.45);
    for (const dx of [-0.07, 0.07]) add(g, new THREE.CylinderGeometry(0.085, 0.085, 0.07, 20), MM('#1a1b1e', 0.8), -0.1 + dx, -0.6, sz * 0.45).rotation.x = PI / 2;}
  add(g, new THREE.CylinderGeometry(0.016, 0.016, 0.34, 10), MM('#8a8d93', 0.3, {metalness: 0.7}), L / 2 - 0.4, -0.5, 0);
  for (const dz of [-0.04, 0.04]) add(g, new THREE.CylinderGeometry(0.06, 0.06, 0.05, 20), MM('#1a1b1e', 0.8), L / 2 - 0.4, -0.6, dz).rotation.x = PI / 2;
  if (o.beacon) {add(g, new THREE.SphereGeometry(0.025, 12, 8), glow(o.beacon, 3), 0, Rr + 0.02, 0, false); add(g, new THREE.SphereGeometry(0.025, 12, 8), glow('#9fe7ff', 3), 0.5, 0.0, -3.05, false);}
  g.position.y = 0.66; return g;}

function terrazzo(base, dots, seed) {return tex(1024, 1024, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed);
  for (let i = 0; i < 9000; i++) {g.fillStyle = dots[Math.floor(R() * dots.length)]; g.globalAlpha = 0.35 + R() * 0.5; g.beginPath(); g.arc(R() * w, R() * h, 0.6 + R() * 2.4, 0, 7); g.fill();}
  g.globalAlpha = 0.18; g.strokeStyle = '#ffffff'; g.lineWidth = 2; for (let x = 0; x <= w; x += 256) {g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke();}});}
function signTex(txt, bg, fg) {return tex(256, 160, (g, w, h) => {g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = '700 104px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, w / 2, h / 2 + 4);});}

function hall(o) {
  const H0 = grp(scene);
  // Boden innen
  const ft = o.floorTex; ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(5, 4);
  const fl = add(H0, new THREE.PlaneGeometry(14, 9), o.floor, 0, 0, WALLZ + 4.5, false); fl.rotation.x = -PI / 2; fl.material.map = ft;
  // Glasfassade mit Pfosten, Riegeln und Brüstung
  for (let i = -9; i <= 9; i++) add(H0, new THREE.BoxGeometry(0.035, CEIL, 0.06), o.mull, i * 0.62, CEIL / 2, WALLZ);
  for (const y of [1.18, 2.28]) add(H0, new THREE.BoxGeometry(12, 0.026, 0.05), o.mull, 0, y, WALLZ);
  add(H0, new THREE.BoxGeometry(12, 0.1, 0.1), o.mull, 0, 0.05, WALLZ);
  const glass = add(H0, new THREE.PlaneGeometry(12, CEIL), new THREE.MeshPhysicalMaterial({color: o.glass, transparent: true, opacity: o.glassOp, roughness: 0.05, metalness: 0, depthWrite: false}), 0, CEIL / 2, WALLZ + 0.005, false);
  glass.receiveShadow = false;
  // Decke mit Trägern und Lichtbändern
  const ceil = add(H0, new THREE.PlaneGeometry(14, 9), o.ceil, 0, CEIL, WALLZ + 4.5, false); ceil.rotation.x = PI / 2;
  for (let i = -6; i <= 6; i++) add(H0, new THREE.BoxGeometry(0.06, 0.16, 9), o.beam, i * 0.93, CEIL - 0.08, WALLZ + 4.5);
  for (let i = -6; i < 6; i++) add(H0, new THREE.BoxGeometry(0.05, 0.012, 8.6), glow(o.strip, o.stripI), (i + 0.5) * 0.93, CEIL - 0.006, WALLZ + 4.6, false);
  // Tafel an zwei Seilen
  BOARD.group.position.set(0, BY, 0); H0.add(BOARD.group);
  for (const sx of [-1, 1]) add(H0, new THREE.CylinderGeometry(0.004, 0.004, CEIL - (BY + BH / 2), 6), o.cable, sx * (BW / 2 - 0.25), (CEIL + BY + BH / 2) / 2, -0.03, false);
  // Check-in-Schalter unter der Tafel mit Nummernschildern und Band
  const cz = 0.62;
  add(H0, rbox(3.3, 0.05, 0.11, 0.01), o.belt, 0, 0.07, cz - 0.17);
  for (let i = 0; i < 5; i++) {const x = (i - 2) * 0.64, c = grp(H0, x, 0, cz);
    add(c, rbox(0.4, 0.19, 0.15, 0.012), o.desk, 0, 0.095, 0); add(c, rbox(0.42, 0.016, 0.17, 0.006), o.deskTop, 0, 0.198, 0);
    add(c, rbox(0.4, 0.05, 0.004, 0.002), o.deskStripe, 0, 0.13, 0.077, false);
    add(c, rbox(0.075, 0.05, 0.006, 0.003), MM('#1d1f24', 0.3), -0.08, 0.235, -0.04).rotation.x = -0.25;
    add(c, new THREE.CylinderGeometry(0.004, 0.004, 0.2, 8), o.pole, 0.16, 0.3, -0.05);
    const sn = add(c, rbox(0.09, 0.056, 0.012, 0.004), o.signBox, 0.16, 0.42, -0.05);
    add(c, new THREE.PlaneGeometry(0.08, 0.05), new THREE.MeshStandardMaterial({map: signTex(String(31 + i), o.signBg, o.signFg), roughness: 0.5, emissive: new THREE.Color(o.signGlow || '#000'), emissiveMap: signTex(String(31 + i), o.signBg, o.signFg)}), 0.16, 0.42, -0.043, false);}
  // Absperrbänder vor den Schaltern
  const posts = []; for (let i = 0; i < 9; i++) posts.push(V3(-1.6 + i * 0.4, 0, 1.12));
  for (const p of posts) {add(H0, new THREE.CylinderGeometry(0.006, 0.006, 0.13, 10), o.pole, p.x, 0.065, p.z); add(H0, new THREE.CylinderGeometry(0.022, 0.024, 0.008, 18), o.pole, p.x, 0.004, p.z);}
  for (let i = 0; i < posts.length - 1; i++) if (i !== 4) add(H0, new THREE.BoxGeometry(0.39, 0.016, 0.003), o.tape, (posts[i].x + posts[i + 1].x) / 2, 0.118, posts[i].z, false);
  // Reisende: Schlangen vor den Schaltern, ein paar Gruppen im Vordergrund
  const spots = [[-1.28, 0.86, 0.1], [-1.28, 1.0, 0.05], [-0.64, 0.86, -0.1], [-0.72, 1.02, 0.4], [0.0, 0.88, 0.05], [0.64, 0.86, -0.15], [0.7, 1.02, 0.1], [1.28, 0.88, 0.2],
    [-1.95, 1.55, 0.9], [-1.8, 1.7, 2.6], [1.7, 1.5, -0.8], [1.95, 1.75, 3.6], [-0.4, 1.62, 1.8], [0.35, 1.7, -2.6], [-2.6, 0.95, 1.2], [2.55, 1.0, -1.4]];
  spots.forEach(([x, z, ry], i) => traveler(H0, x, z, PI + ry, 100 + i * 7, o.light));
  // Pflanzen und Sitzbank
  for (const [x, z] of [[-2.55, 0.45], [2.6, 0.55]]) {add(H0, new THREE.CylinderGeometry(0.11, 0.09, 0.18, 32), o.planter, x, 0.09, z); const R = rng(x * 10 + 50);
    for (let k = 0; k < 9; k++) {const s = add(H0, new THREE.IcosahedronGeometry(0.08 + R() * 0.05, 1), o.leaf, x + (R() - 0.5) * 0.16, 0.3 + R() * 0.32, z + (R() - 0.5) * 0.16); s.scale.y = 1.15;}}
  const bench = grp(H0, -1.2, 0, 2.05); add(bench, rbox(1.1, 0.02, 0.05, 0.005), o.pole, 0, 0.06, 0);
  for (let k = 0; k < 4; k++) {add(bench, rbox(0.24, 0.014, 0.1, 0.006), o.seat, -0.39 + k * 0.26, 0.1, 0); add(bench, rbox(0.24, 0.1, 0.012, 0.006), o.seat, -0.39 + k * 0.26, 0.16, -0.05);}
  for (const sx of [-0.5, 0.5]) add(bench, rbox(0.02, 0.1, 0.08, 0.004), o.pole, sx, 0.05, 0);
  // Draußen: Vorfeld, Flugzeug am Gate, Fluggastbrücke, Tower
  const ap = add(scene, new THREE.PlaneGeometry(200, 200), o.apron, 0, -0.3, WALLZ - 100, false); ap.rotation.x = -PI / 2;
  for (const [x0, z0, x1, z1] of [[-12, -3.2, 14, -3.2], [-12, -6.5, 14, -6.5]]) add(scene, new THREE.BoxGeometry(x1 - x0, 0.002, 0.03), o.line, (x0 + x1) / 2, -0.298, z0, false);
  const pl = plane3D(scene, o.plane); pl.position.set(1.4, pl.position.y - 0.3, -4.6);
  const jb = grp(scene, -2.4, 0.22, WALLZ - 0.1); add(jb, rbox(0.34, 0.3, 2.5, 0.04), o.bridge, 0, 0.18, -1.25); add(jb, new THREE.CylinderGeometry(0.03, 0.03, 0.55, 10), o.pole, 0, -0.25, -2.2);
  for (let k = 0; k < 6; k++) add(jb, new THREE.PlaneGeometry(0.22, 0.06), o.bridgeWin, 0.171, 0.22, -0.3 - k * 0.38, false).rotation.y = PI / 2;
  const tw = grp(scene, -6.5, -0.3, -16); add(tw, new THREE.CylinderGeometry(0.18, 0.28, 4.2, 24), o.tower, 0, 2.1, 0); add(tw, new THREE.CylinderGeometry(0.6, 0.45, 0.5, 24), o.towerTop, 0, 4.45, 0);
  add(tw, new THREE.CylinderGeometry(0.62, 0.62, 0.06, 24), o.tower, 0, 4.73, 0); add(tw, new THREE.CylinderGeometry(0.01, 0.01, 0.7, 6), o.pole, 0, 5.1, 0);
  // ferner Terminal-Riegel am Horizont
  add(scene, new THREE.BoxGeometry(18, 0.9, 1.6), o.far, 3, 0.15, -22);
  return H0;}

function skyGrad(stops, stars = 0) {return tex(512, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); stops.forEach(([s, c]) => gr.addColorStop(s, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  const R = rng(3); for (let i = 0; i < stars; i++) {g.fillStyle = `rgba(255,255,255,${0.2 + R() * 0.6})`; g.beginPath(); g.arc(R() * w, Math.pow(R(), 1.8) * h * 0.4, 0.4 + R() * 0.9, 0, 7); g.fill();}});}

// ---------- s=1: Terminal-Modell bei Tageslicht ----------
function buildModel() {
  scene.background = skyGrad([[0, '#a9c7e6'], [0.45, '#d3e3f1'], [0.62, '#f1ede6'], [1, '#f4efe7']]);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.6;
  scene.fog = new THREE.Fog('#e4ebf2', 22, 70);
  hall({light: true, floorTex: terrazzo('#e2dcd2', ['#c4baab', '#a99f90', '#f4f0e8', '#cfc5b6'], 4), floor: std('#ffffff', {roughness: 0.42}),
    mull: std('#f7f6f3', {roughness: 0.5}), glass: '#dfeaf2', glassOp: 0.12, ceil: std('#e3cfae', {roughness: 0.75}), beam: std('#cfb28a', {roughness: 0.65}), strip: '#fffaf0', stripI: 1.6,
    cable: std('#8c8f96', {metalness: 0.8, roughness: 0.3}), belt: std('#4a4e57', {roughness: 0.6}), desk: std('#fbfaf8', {roughness: 0.6}), deskTop: std('#d8bd96', {roughness: 0.5}),
    deskStripe: std('#6f9fd8', {roughness: 0.5}), pole: std('#b9bcc2', {metalness: 0.7, roughness: 0.3}), signBox: std('#2a2d34'), signBg: '#2a2d34', signFg: '#ffffff', tape: std('#4f7bbd', {roughness: 0.6}),
    planter: std('#f4f2ee', {roughness: 0.6}), leaf: std('#8fb48a', {roughness: 0.8}), seat: std('#6f9fd8', {roughness: 0.55}),
    apron: std('#d9d6d0', {roughness: 0.9}), line: std('#f2c14e'), bridge: std('#f2f1ee', {roughness: 0.6}), bridgeWin: std('#9fb6cc', {roughness: 0.2}),
    tower: std('#f6f5f2'), towerTop: std('#a8c0d6', {roughness: 0.2}), far: std('#e6e3dd'),
    plane: {body: '#f7f7f5', belly: '#eceae6', stripe: '#6f9fd8', win: '#33404f', cockpit: '#2e3a48', tail: '#6f9fd8', engine: '#eef0f2'}});
  scene.add(new THREE.HemisphereLight('#ffffff', '#cfc5b6', 0.8));
  const sun = new THREE.DirectionalLight('#fff3e2', 4.4); sun.position.set(-4, 7, -6.5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
  Object.assign(sun.shadow.camera, {left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30}); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.01; scene.add(sun);
  const fill = new THREE.DirectionalLight('#eef3ff', 1.5); fill.position.set(2.5, 3.5, 8); scene.add(fill);
  return {target: V3(0, BY, 0), az: [-17, -12], el: [7, 5], fov: 30, band: [64, 1016, 470, 1385], ao: false, tilt: 0.35, vignette: [0.9, 0.75], light: true, fit: 'hall'};}

// ---------- s=2: Blaue Stunde ----------
function buildDusk() {
  scene.background = skyGrad([[0, '#0b1433'], [0.3, '#1a2d63'], [0.46, '#3b5596'], [0.56, '#7d80ad'], [0.62, '#d79a7c'], [0.66, '#f0b27a'], [1, '#1b1a22']], 160);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.22;
  scene.fog = new THREE.Fog('#4a5684', 24, 60);
  hall({light: false, floorTex: terrazzo('#4a443d', ['#2e2a26', '#6a6157', '#3a3530'], 6), floor: phys('#ffffff', {roughness: 0.22, clearcoat: 0.6, clearcoatRoughness: 0.18}),
    mull: std('#2a2d33', {roughness: 0.5, metalness: 0.4}), glass: '#7f95c4', glassOp: 0.1, ceil: std('#3a352f', {roughness: 0.8}), beam: std('#4a443c', {roughness: 0.7}), strip: '#ffd9a6', stripI: 2.4,
    cable: std('#6a6d74', {metalness: 0.8, roughness: 0.3}), belt: std('#1e2024', {roughness: 0.6}), desk: std('#5e4632', {roughness: 0.5}), deskTop: std('#c7b49a', {roughness: 0.35}),
    deskStripe: std('#2a2d33', {roughness: 0.5}), pole: std('#9a9da3', {metalness: 0.8, roughness: 0.28}), signBox: std('#15161a'), signBg: '#15161a', signFg: '#ffe2b0', signGlow: '#ffffff', tape: std('#26324d', {roughness: 0.6}),
    planter: std('#2c2a27', {roughness: 0.5}), leaf: std('#3f5a3a', {roughness: 0.8}), seat: std('#2f2b28', {roughness: 0.5}),
    apron: std('#2b3142', {roughness: 0.85}), line: glow('#e6b84a', 0.6), bridge: std('#8a8f99', {roughness: 0.5}), bridgeWin: glow('#ffd59a', 1.6),
    tower: std('#9aa2b4'), towerTop: glow('#bfe0ff', 0.8), far: std('#1f2433'),
    plane: {body: '#e9ebef', belly: '#dfe2e7', stripe: '#3d5a86', win: '#ffd38a', cockpit: '#1c2430', tail: '#3d5a86', engine: '#d7dbe2', winGlow: '#ffcf87', beacon: '#ffffff'}});
  // Lichter draußen: Mastleuchten, Rollweg-Feuer (blau), ferne Fenster
  for (const [x, z] of [[-4.2, -7], [5.5, -8.5], [-9, -14]]) {const m = grp(scene, x, -0.3, z); add(m, new THREE.CylinderGeometry(0.03, 0.04, 3.4, 8), std('#3a3f4a'), 0, 1.7, 0);
    add(m, rbox(0.42, 0.08, 0.16, 0.02), std('#2a2d33'), 0, 3.42, 0); add(m, new THREE.PlaneGeometry(0.38, 0.12), glow('#ffd9a0', 4), 0, 3.38, 0.0, false).rotation.x = PI / 2;
    const sl = new THREE.SpotLight('#ffcf8a', 30, 14, 0.75, 0.6, 1.4); sl.position.set(x, 3.3, z); sl.target.position.set(x * 0.7, -0.3, z + 2.5); scene.add(sl, sl.target);}
  for (let i = 0; i < 46; i++) add(scene, new THREE.SphereGeometry(0.028, 10, 8), glow(i % 2 ? '#3f7bff' : '#4a86ff', 5), -12 + i * 0.6, -0.27, -9.4, false);
  for (let i = 0; i < 30; i++) add(scene, new THREE.SphereGeometry(0.022, 8, 6), glow('#6dff9a', 3), -10 + i * 0.8, -0.28, -8.0, false);
  const R = rng(9); for (let i = 0; i < 70; i++) add(scene, new THREE.PlaneGeometry(0.16, 0.08), glow(R() < 0.7 ? '#ffcf8a' : '#cfe3ff', 1.2 + R() * 1.6), -6 + R() * 18, 0.0 + R() * 0.65, -21.15, false);
  // Licht drinnen: warmes Grundlicht, Strahler auf die Tafel, Pendel über den Schaltern
  scene.add(new THREE.HemisphereLight('#5a73b8', '#2a2018', 0.55));
  const key = new THREE.SpotLight('#ffe2b8', 8, 14, 0.42, 0.6, 1.2); key.position.set(-1.2, CEIL - 0.1, 3.6); key.target.position.set(0, BY, 0); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; scene.add(key, key.target);
  for (const x of [-1.6, 0, 1.6]) {const p = new THREE.SpotLight('#ffc98a', 9, 4, 0.3, 0.6, 1.3); p.position.set(x * 1.0, CEIL - 0.3, 0.95); p.target.position.set(x, 0, 0.95); scene.add(p, p.target);}
  for (let i = 0; i < 5; i++) {const x = (i - 2) * 0.64; add(scene, new THREE.CylinderGeometry(0.0025, 0.0025, CEIL - 1.0, 6), std('#2a2a2a'), x, (CEIL + 1.0) / 2, 0.75, false);
    add(scene, new THREE.CylinderGeometry(0.05, 0.07, 0.05, 24, 1, true), std('#1c1c1e', {side: THREE.DoubleSide}), x, 0.98, 0.75, false); add(scene, new THREE.CircleGeometry(0.06, 24), glow('#ffd8a0', 3.5), x, 0.957, 0.75, false).rotation.x = PI / 2;}
  const moon = new THREE.DirectionalLight('#8fa8ff', 0.9); moon.position.set(3, 6, -8); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048);
  Object.assign(moon.shadow.camera, {left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30}); scene.add(moon);
  return {target: V3(0, BY, 0), az: [-17, -12], el: [7, 5], fov: 30, band: [64, 1016, 470, 1385], ao: false, bloom: [0.32, 0.4, 0.92], tilt: 1.2, vignette: [0.95, 1.15], light: false, fit: 'hall'};}

// ---------- s=3: Anzeigetafel Noir ----------
function buildNoir() {
  scene.background = tex(256, 512, (g, w, h) => {const gr = g.createRadialGradient(w * 0.45, h * 0.38, 0, w * 0.45, h * 0.38, h * 0.6); gr.addColorStop(0, '#1a1c25'); gr.addColorStop(0.55, '#0b0c11'); gr.addColorStop(1, '#040405'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.08;
  const G = grp(scene, 0, 0, 0); G.rotation.y = 0.22;
  BOARD.group.position.set(0, BY, 0); G.add(BOARD.group);
  // Seile ins Dunkle
  for (const sx of [-1, 1]) add(G, new THREE.CylinderGeometry(0.004, 0.004, 4, 6), std('#7d8088', {metalness: 0.9, roughness: 0.25}), sx * (BW / 2 - 0.25), BY + BH / 2 + 2, -0.03, false);
  // Spiegelboden, leicht abgedunkelt
  const mir = new Reflector(new THREE.PlaneGeometry(60, 60), {textureWidth: 1080, textureHeight: 1920, color: 0x55575e, clipBias: 0.002}); mir.rotation.x = -PI / 2; scene.add(mir);
  const dim = add(scene, new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({color: '#050506', transparent: true, opacity: 0.38, roughness: 0.6, depthWrite: false}), 0, 0.002, 0, false); dim.rotation.x = -PI / 2;
  // ferne Lichter (Vorfeld, Terminal) als weiche Punkte weit hinten
  const bok = tex(128, 128, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.55, 'rgba(255,255,255,.55)'); gr.addColorStop(0.8, 'rgba(255,255,255,.15)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const R = rng(17);
  for (let i = 0; i < 90; i++) {const warm = R() < 0.65; const m = new THREE.SpriteMaterial({map: bok, color: warm ? '#ffb46a' : '#6f95ff', transparent: true, opacity: 0.12 + R() * 0.28, depthWrite: false, fog: false});
    const s = new THREE.Sprite(m); const sz = 0.25 + R() * 0.7; s.scale.set(sz, sz, 1); s.position.set(-11 + R() * 22, 0.25 + Math.pow(R(), 2) * 1.6, -9 - R() * 8); scene.add(s);}
  // Lichtkegel von oben (sichtbarer Dunst)
  const cone = new THREE.Mesh(new THREE.ConeGeometry(1.9, 5.2, 48, 1, true), new THREE.MeshBasicMaterial({color: '#c9d4ff', transparent: true, opacity: 0.045, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending}));
  cone.position.set(-0.75, BY + 2.4, 1.9); cone.rotation.set(0.5, 0, 0.2); cone.material.opacity = 0.03; scene.add(cone);
  scene.add(new THREE.HemisphereLight('#6a78a8', '#000000', 0.25));
  const key = new THREE.SpotLight('#eef2ff', 42, 16, 0.4, 0.65, 1.3); key.position.set(-1.4, BY + 4.2, 3.4); key.target.position.set(0, BY - 0.1, 0); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; scene.add(key, key.target);
  const rim = new THREE.SpotLight('#ff9a6a', 25, 12, 0.5, 0.7, 1.4); rim.position.set(3.5, BY + 1.5, -3); rim.target.position.set(0, BY, 0); scene.add(rim, rim.target);
  return {target: V3(0, BY, 0), az: [-27, -21], el: [6, 4], fov: 28, band: [40, 1040, 470, 1330], bloom: [0.45, 0.4, 0.86], tilt: 0.3, vignette: [0.95, 1.3], light: false};}

const look = {1: buildModel, 2: buildDusk, 3: buildNoir}[STYLE]();

// ---------- Kamera: Tafel und Schalter in den freien Bereich zwischen Zahl und Untertitel ----------
const FIT = [];
BOARD.group.updateMatrixWorld(true);
for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) FIT.push(BOARD.group.localToWorld(V3(x * BW / 2, y * BH / 2, 0)));
if (look.fit === 'hall') FIT.push(V3(-1.45, 0, 0.95), V3(1.45, 0, 0.95));
function fitCam(az, el) {const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  const [bx0, bx1, by0, by1] = look.band; let t = look.target.clone(), d = 9;
  for (let it = 0; it < 90; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of FIT) {const q = p.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (bx1 - bx0), (y1 - y0) / (by1 - by0)), vh = 2 * d * Math.tan(cam.fov / 2 * PI / 180);
    const right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (bx0 + bx1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (by0 + by1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {t, d};}
cam.fov = look.fov; cam.updateProjectionMatrix();
const END = fitCam(look.az[1], look.el[1]);
function camAt(t) {const k = eio(seg(t, 0, 4)), az = (look.az[0] + (look.az[1] - look.az[0]) * k) * PI / 180, el = (look.el[0] + (look.el[1] - look.el[0]) * k) * PI / 180;
  const d = END.d * (1.08 - 0.08 * k); cam.position.copy(END.t).add(V3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)).multiplyScalar(d)); cam.lookAt(END.t); cam.updateMatrixWorld();}

// ---------- Nachbearbeitung ----------
// GTAO ist in den Hallen-Stilen aus: Es erzeugte hinter dem Fenster einen schwarzen Bereich im Normalen-Puffer und damit Störmuster in der untersten Tafelzeile.
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, cam));
if (look.ao && !Q.has('noao')) {const ao = new GTAOPass(scene, cam, W, H); ao.blendIntensity = 0.85; ao.updateGtaoMaterial({radius: 0.05, distanceExponent: 1.5, thickness: 0.15, scale: 1, samples: 16}); ao.updatePdMaterial({radius: 6, rings: 2, samples: 8}); composer.addPass(ao);}
if (look.bloom) composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), ...look.bloom));
if (look.tilt && !Q.has('notilt')) {const hs = new ShaderPass(HorizontalTiltShiftShader), vs = new ShaderPass(VerticalTiltShiftShader);
  hs.uniforms.h.value = look.tilt / W; vs.uniforms.v.value = look.tilt / H; hs.uniforms.r.value = vs.uniforms.r.value = 0.42; composer.addPass(hs); composer.addPass(vs);}
composer.addPass(new OutputPass());
if (look.vignette) {const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = look.vignette[0]; vg.uniforms.darkness.value = look.vignette[1]; composer.addPass(vg);}

// ---------- Overlay ----------
if (look.light) document.body.classList.add('light');
$('title').style.display = 'none';
$('num').innerHTML = '<span id="cnt">59</span> %<small>der geplanten Abschiebungen sind 2025 gescheitert</small>';
$('sub').textContent = 'Fast sechzig Prozent aller geplanten Abschiebungen in Deutschland scheitern.';
$('src').textContent = 'Quelle: Bundesregierung, Bundespolizei · Stand 2025 · Modell vereinfacht';

function setT(t) {camAt(t); BOARD.setT(t);}
window.TOTAL = 120;
window.renderFrame = f => {setT(f / 30); composer.render();};
setT(Q.has('t') ? +Q.get('t') : 1.55); composer.render();
window.ready = true;
