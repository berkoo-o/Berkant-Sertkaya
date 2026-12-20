// „Was wäre, wenn die AfD regiert?“ – Einstieg C „Schrift-Skulptur → Kabinettssaal“ (7,5 s, helles Studio).
// 0–1,8 s: „Die AfD.“ steht als gestapelte Schrift-Skulptur im weißen Studio, die Kamera gleitet tief daran entlang, ein weicher Lichtstreifen wandert über die Flächen.
// 1,8–3,5 s: eine durchgehende Fahrt auf das „A“ zu und durch sein Dreieck hindurch; dahinter taucht aus dem Dunst der Kabinettstisch auf.
// 3,9–7,5 s: ruhige Fahrt über den Tisch zu zwei Aktenstapeln vor dem Platz des Kanzlers: links „sofort“ (grün), rechts „blockiert“ (rotes Band).
// Alles steht in einer Welt (keine Schnitte): die Buchstaben bei z = 0, der Saal 84 m dahinter, dazwischen heller Dunst. Maße in Metern.
// ?t=<Sekunde> zeigt ein Standbild, window.renderFrame(f) rendert Bild f (30 fps), ?ss=2 rechnet in doppelter Auflösung.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {TTFLoader} from 'three/addons/loaders/TTFLoader.js';
import {FontLoader} from 'three/addons/loaders/FontLoader.js';
import {TextGeometry} from 'three/addons/geometries/TextGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {N8AOPass} from 'n8ao';
import {TOTAL_S, AFD, RED, overlay} from './hookov.js';

const W = 1080, H = 1920, PI = Math.PI;
const Q = new URLSearchParams(location.search), SS = +(Q.get('ss') || 1);
await Promise.all(['600 80px Poppins', '800 60px "Inter Tight"', '400 40px Poppins'].map(f => document.fonts.load(f)));
const FONT = new FontLoader().parse(new TTFLoader().parse(await (await fetch('node_modules/@fontsource/inter-tight/files/inter-tight-latin-800-normal.woff')).arrayBuffer()));

// ---------- Renderer und Helfer ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMappingExposure = 0.94;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 600);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), sm = u => u * u * (3 - 2 * u);
let seed = 4711; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;   // fester Zufall, nur beim Aufbau
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.01) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});

// ---------- Studio: heller Boden, der im Dunst in den Hintergrund übergeht (Hohlkehle ohne sichtbare Kante) ----------
const BG = '#dedad3';
scene.background = new THREE.Color(BG); scene.fog = new THREE.Fog(BG, 33.5, 46);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.5;
const FLOOR = add(scene, new THREE.PlaneGeometry(700, 700), std('#e7e3dc', {roughness: 0.5, transparent: true, opacity: 0.9}), 0, 0, -40, false); FLOOR.rotation.x = -PI / 2; FLOOR.renderOrder = 1;
const key = new THREE.DirectionalLight('#fff4e6', 2.6); key.castShadow = true; key.shadow.mapSize.set(4096, 4096);
Object.assign(key.shadow.camera, {left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 120}); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.03; key.shadow.radius = 3; scene.add(key, key.target);
key.target.position.set(-1.3, 0, -17); key.position.copy(key.target.position).addScaledVector(V3(-0.42, 0.78, 0.46).normalize(), 60);   // ein Schattenbereich für Buchstaben und Saal
const fill = new THREE.DirectionalLight('#e9f0ff', 0.7); fill.position.set(6, 3, 5); scene.add(fill);
const back = new THREE.DirectionalLight('#f4f8ff', 1.5); back.position.set(1.5, 5, -8); scene.add(back);   // Tageslicht von der Fensterseite
// weicher Lichtstreifen, der in den ersten Sekunden über die Buchstaben wandert
const sweep = new THREE.SpotLight('#ffffff', 0, 0, 0.2, 1, 2); sweep.castShadow = true; sweep.shadow.mapSize.set(2048, 2048); sweep.shadow.bias = -0.0004; sweep.shadow.normalBias = 0.03; sweep.shadow.radius = 4;
sweep.shadow.camera.near = 2; sweep.shadow.camera.far = 40; scene.add(sweep, sweep.target);

// ---------- Schrift-Skulptur „Die“ über „AfD.“ ----------
const CAP = 2.0, SIZE = CAP / 0.727, DEPTH = CAP * 0.35, BEV = 0.022;
const MAT_W = std('#f2eee6', {roughness: 0.82});
const MAT_B = new THREE.MeshPhysicalMaterial({color: new THREE.Color(AFD).lerp(new THREE.Color('#1c4f7a'), 0.22), roughness: 0.36, metalness: 0, clearcoat: 0.25, clearcoatRoughness: 0.45});
const LET = grp(scene), GLY = {};
const adv = ch => FONT.data.glyphs[ch].ha * SIZE / FONT.data.resolution;
// ein Buchstabe als Körper; fit: [unten, oben] streckt ihn minimal, damit alle Auflageflächen bündig sind (Rundungen ragen sonst wenige Zentimeter über)
function glyph(ch, x, y0, m, fit) {
  const g = new TextGeometry(ch, {font: FONT, size: SIZE, depth: DEPTH - 2 * BEV, curveSegments: 14, bevelEnabled: true, bevelThickness: BEV, bevelSize: BEV, bevelOffset: -BEV, bevelSegments: 3});
  g.computeBoundingBox(); const b = g.boundingBox, lo = fit[0] ?? b.min.y, hi = fit[1] ?? b.max.y, sy = (hi - lo) / (b.max.y - b.min.y);
  g.translate(0, -b.min.y, -(DEPTH - 2 * BEV) / 2); g.scale(1, sy, 1); g.translate(x, y0 + lo, 0); g.computeBoundingBox(); g.computeVertexNormals();
  GLY[ch + (y0 > 0 ? '2' : '')] = {x, y0, sy, b0: b.min.y, lo, box: g.boundingBox.clone()};
  return add(LET, g, m);}
const ROW1 = [['A', MAT_B, [0, CAP]], ['f', MAT_B, [0, CAP]], ['D', MAT_B, [0, CAP]], ['.', MAT_W, [0]]], ROW2 = [['D', MAT_W, [0, CAP]], ['i', MAT_W, [0]], ['e', MAT_W, [0]]];
const TRK = -0.04;   // Buchstaben etwas enger
const W1 = ROW1.reduce((s, r) => s + adv(r[0]) + TRK, 0) - TRK, X0 = -W1 / 2;
{let x = X0; for (const [ch, m, fit] of ROW1) {glyph(ch, x, 0, m, fit); x += adv(ch) + TRK;}
  x = X0; for (const [ch, m, fit] of ROW2) {glyph(ch, x, CAP, m, fit); x += adv(ch) + TRK;}}
const BLOCK = new THREE.Box3().setFromObject(LET);
// Spiegelbild im Boden (dezent): dieselben Körper, an der Bodenebene gespiegelt, schimmern durch den leicht durchscheinenden Boden
{const M = grp(scene); M.scale.y = -1; for (const o of LET.children) {const c = new THREE.Mesh(o.geometry, o.material); M.add(c);}}
// Dreieck im „A“: Mittelpunkt und freier Radius, daran wird die Kamerafahrt ausgerichtet
const HOLE = (() => {const sh = FONT.generateShapes('A', SIZE).find(s => s.holes.length), pts = sh.holes[0].getPoints(8), G = GLY.A;
  const P = pts.map(p => [p.x + G.x, (p.y - G.b0) * G.sy + G.lo]); let a = 0, cx = 0, cy = 0;
  for (let i = 0; i < P.length; i++) {const [x1, y1] = P[i], [x2, y2] = P[(i + 1) % P.length], k = x1 * y2 - x2 * y1; a += k; cx += (x1 + x2) * k; cy += (y1 + y2) * k;}
  cx /= 3 * a; cy /= 3 * a; cy += 0.05;   // etwas über dem Schwerpunkt durchfliegen
  let r = 1e9;
  for (let i = 0; i < P.length; i++) {const [x1, y1] = P[i], [x2, y2] = P[(i + 1) % P.length], dx = x2 - x1, dy = y2 - y1, u = clamp(((cx - x1) * dx + (cy - y1) * dy) / (dx * dx + dy * dy || 1)); r = Math.min(r, Math.hypot(cx - x1 - u * dx, cy - y1 - u * dy));}
  return {x: cx, y: cy, r};})();

// ---------- Kabinettssaal als Modell: 32 m hinter den Buchstaben, genau in der Flucht des Dreiecks im „A“; am Anfang liegt er vollständig im Dunst ----------
const Z0 = -32, RX = HOLE.x, ROOM = grp(scene, RX, 0, Z0);
const TA = 4.5, TB = 1.55, TN = 2.7, TOPY = 0.76, CARPET = 0.02;   // Tisch: Halbachsen, Form (Superellipse), Höhe der Platte
const sup = (a, b, n, N = 96) => {const s = new THREE.Shape(); for (let i = 0; i < N; i++) {const q = i / N * 2 * PI, c = Math.cos(q), d = Math.sin(q), x = a * Math.sign(c) * Math.pow(Math.abs(c), 2 / n), y = b * Math.sign(d) * Math.pow(Math.abs(d), 2 / n); i ? s.lineTo(x, y) : s.moveTo(x, y);} s.closePath(); return s;};
const slab = (shape, h, bev = 0) => {const g = new THREE.ExtrudeGeometry(shape, {depth: h - 2 * bev, bevelEnabled: bev > 0, bevelThickness: bev, bevelSize: bev, bevelOffset: -bev, bevelSegments: 3, curveSegments: 4}); g.translate(0, 0, bev); g.rotateX(-PI / 2); return g;};   // liegt flach, Unterkante bei y = 0
const oak = tex(2048, 1024, (g, w, h) => {g.fillStyle = '#c9a676'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 1100; i++) {const y = R() * h, l = 300 + R() * 1200, x = R() * w - 200; g.strokeStyle = `rgba(${R() < 0.6 ? '96,62,30' : '255,236,200'},${0.05 + R() * 0.09})`; g.lineWidth = 1 + R() * 2.5; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + l * 0.3, y + R() * 6 - 3, x + l * 0.7, y + R() * 6 - 3, x + l, y + R() * 4 - 2); g.stroke();}});
oak.repeat.set(1 / (2 * TA), 1 / (2 * TB)); oak.offset.set(0.5, 0.5);   // eine Textur über die ganze Platte, ohne Naht
add(ROOM, slab(sup(9.5, 5.6, 4), CARPET), std('#66758c', {roughness: 0.95}), 0, 0, 0, false);                                   // Teppich
add(ROOM, slab(sup(TA - 0.75, TB - 0.55, TN), TOPY - 0.07 - CARPET), std('#f3f0ea', {roughness: 0.7}), 0, CARPET, 0);             // Sockel
add(ROOM, slab(sup(TA, TB, TN), 0.07, 0.012), std('#ffffff', {map: oak, roughness: 0.42}), 0, TOPY - 0.07, 0);                   // Platte
// Stühle: 17 gleiche und der Platz des Kanzlers mit höherer Lehne in der Mitte der hinteren Längsseite
const M_SEAT = std('#3f4857', {roughness: 0.55}), M_LEG = std('#6f747c', {roughness: 0.35, metalness: 0.6});
function chair(x, z, ry, hb) {const C = grp(ROOM, x, CARPET, z); C.rotation.y = ry;
  add(C, new THREE.CylinderGeometry(0.26, 0.27, 0.025, 40), M_LEG, 0, 0.0125, 0);
  add(C, new THREE.CylinderGeometry(0.028, 0.028, 0.395, 20), M_LEG, 0, 0.025 + 0.1975, 0);
  add(C, rbox(0.52, 0.09, 0.5, 0.035), M_SEAT, 0, 0.465, 0.02);
  add(C, rbox(0.5, hb, 0.075, 0.035), M_SEAT, 0, 0.51 + hb / 2, -0.1925);
  return C;}
{const OFF = 0.43, N = 720, pts = []; let len = 0;
  for (let i = 0; i <= N; i++) {const q = -PI / 2 + i / N * 2 * PI, c = Math.cos(q), d = Math.sin(q), x = TA * Math.sign(c) * Math.pow(Math.abs(c), 2 / TN), z = TB * Math.sign(d) * Math.pow(Math.abs(d), 2 / TN);
    let nx = Math.sign(x) * Math.pow(Math.abs(x) / TA, TN - 1) / TA, nz = Math.sign(z) * Math.pow(Math.abs(z) / TB, TN - 1) / TB; const l = Math.hypot(nx, nz); nx /= l; nz /= l;
    const p = {x: x + nx * OFF, z: z + nz * OFF, nx, nz}; if (i) len += Math.hypot(p.x - pts[i - 1].x, p.z - pts[i - 1].z); p.s = len; pts.push(p);}
  for (let k = 0; k < 18; k++) {const s = k / 18 * len, p = pts.find(p => p.s >= s); chair(p.x, p.z, Math.atan2(-p.nx, -p.nz), k === 0 ? 0.84 : 0.62);}}
// Rückwand mit hohen Fenstern (weiches Tageslicht)
{const WZ = -6.4, WH = 7.2, M_WALL = std('#cfc8bc', {roughness: 0.9}), M_FR = std('#fbfaf7', {roughness: 0.6}), M_GL = new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color('#ffffff'), emissiveIntensity: 1.7, emissiveMap: tex(8, 256, (g, w, h) => {const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, '#cfe3f7'); l.addColorStop(0.75, '#f3f7fb'); l.addColorStop(1, '#fbfaf6'); g.fillStyle = l; g.fillRect(0, 0, w, h);})});
  add(ROOM, new THREE.BoxGeometry(22, WH, 0.4), M_WALL, 0, WH / 2, WZ - 0.2);
  add(ROOM, new THREE.BoxGeometry(22, 0.7, 0.05), std('#b08d5f', {roughness: 0.55}), 0, 0.35, WZ + 0.025);   // Holzsockel an der Wand
  for (let i = -3; i <= 3; i++) {const x = i * 3.0, w = 1.7, h = 4.9, y = 0.85 + h / 2, G = grp(ROOM, x, y, WZ);
    add(G, new THREE.PlaneGeometry(w, h), M_GL, 0, 0, 0.02, false);
    for (const s of [-1, 1]) {add(G, rbox(0.09, h + 0.18, 0.07, 0.01), M_FR, s * (w / 2 + 0.045), 0, 0.035); add(G, rbox(w, 0.09, 0.07, 0.01), M_FR, 0, s * (h / 2 + 0.045), 0.035);}
    add(G, rbox(0.045, h, 0.05, 0.008), M_FR, 0, 0, 0.05); add(G, rbox(w, 0.045, 0.05, 0.008), M_FR, 0, h * 0.2, 0.05);}}
// Zwei Aktenstapel vor dem Kanzlerplatz, davor je ein kleiner Aufsteller
const GREEN = '#1f9d61', FW = 0.46, FD = 0.33, FH = 0.03, NF = 5, SX = 0.37, SZ = -0.72, STACKTOP = TOPY + NF * FH;
const FCOL = ['#e9e4d8', '#c3ced9', '#dcc592', '#ece8de', '#b4c1ce'];
function stack(x, neat) {const S = grp(ROOM, x, TOPY, SZ);
  for (let i = 0; i < NF; i++) {const f = add(S, rbox(FW, FH, FD, 0.007), std(FCOL[(i + (neat ? 2 : 0)) % 5], {roughness: 0.7}), neat ? 0 : (R() - 0.5) * 0.022, FH / 2 + i * FH, neat ? 0 : (R() - 0.5) * 0.018); f.rotation.y = neat ? 0 : (R() - 0.5) * 0.09;}
  return S;}
const labelTex = (s, bg) => tex(920, 300, (g, w, h) => {g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '600 150px Poppins'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText(s, w / 2, h / 2 + 50);});
const CW = 0.46, CH = 0.15, CT = 0.005, TILT = 0.36;
function card(x, s, bg) {const C = grp(ROOM, x, TOPY, SZ + FD / 2 + 0.2), side = std(bg, {roughness: 0.6}), hy = Math.cos(TILT) * CH / 2 + Math.sin(TILT) * CT / 2, dz = Math.sin(TILT) * CH / 2 + CT * 0.6;
  const f = add(C, new THREE.BoxGeometry(CW, CH, CT), [side, side, side, side, std('#fff', {map: labelTex(s, bg), roughness: 0.6}), side], 0, hy, dz); f.rotation.x = -TILT;
  const b = add(C, new THREE.BoxGeometry(CW, CH, CT), side, 0, hy, -dz); b.rotation.x = TILT; return C;}
{const L = stack(-SX, false);   // links: „sofort“ mit grünem Reiter
  add(L, rbox(0.09, 0.004, 0.07, 0.002), std(GREEN, {roughness: 0.5}), 0.13, NF * FH + 0.002 + 0.0005, FD / 2 - 0.005);
  card(-SX, 'sofort', GREEN);
  const Rr = stack(SX, true), M_RIB = std(RED, {roughness: 0.45}), th = 0.003, bw = 0.04, e = 0.001, sh = NF * FH;   // rechts: „blockiert“, mit rotem Band verschnürt
  add(Rr, new THREE.BoxGeometry(FW + 2 * e + 2 * th, th, bw), M_RIB, 0, sh + th / 2, 0);
  for (const s of [-1, 1]) add(Rr, new THREE.BoxGeometry(th, sh, bw), M_RIB, s * (FW / 2 + e + th / 2), sh / 2, 0);
  add(Rr, new THREE.BoxGeometry(bw, th, FD + 2 * e + 2 * th), M_RIB, 0, sh + th * 1.5, 0);
  for (const s of [-1, 1]) add(Rr, new THREE.BoxGeometry(bw, sh + th, th), M_RIB, 0, (sh + th) / 2, s * (FD / 2 + e + th / 2));
  add(Rr, rbox(0.06, 0.022, 0.06, 0.009), M_RIB, 0, sh + 2 * th + 0.011, 0);   // Knoten
  card(SX, 'blockiert', RED);}

// ---------- Kamera: eine einzige Fahrt (Position und Blickpunkt als monotone Splines über die Zeit) ----------
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
const orbit = (az, d, y) => [Math.sin(az * PI / 180) * d, y, Math.cos(az * PI / 180) * d];
const CY = (BLOCK.min.y + BLOCK.max.y) / 2, hx = HOLE.x, hy = HOLE.y;
// t, Position, Blickpunkt, Brennweite (fov), Blende
const KEYS = [
  [-0.7, orbit(-50, 24, 0.85), [-0.5, CY + 0.2, 0], 30, 0.0005],
  [0.0, orbit(-40, 26.5, 0.9), [-0.45, CY + 0.25, 0], 30, 0.0005],
  [0.75, orbit(-11, 31.5, 1.1), [-0.12, CY + 0.3, 0], 30, 0.0005],
  [1.8, orbit(-2, 30.8, 1.2), [-0.12, CY + 0.28, 0], 30, 0.0004],
  [2.27, [hx, hy + 0.04, 11], [hx, hy + 0.1, 0], 36, 0],       // schon vor dem „A“ auf seiner Achse: gerade Anfahrt
  [2.5, [hx, hy, 2.4], [hx, hy, -22], 38, 0],                  // gerade durch das Dreieck im „A“ …
  [2.62, [hx, hy, -2.4], [hx, hy, -34], 38, 0],                // … und dahinter weiter
  [3.3, [hx, 10.5, Z0 + 12.5], [hx, 0.8, Z0 - 0.3], 44, 0.0005],   // von oben: der ganze ovale Tisch mit den 18 Stühlen
  [4.0, [hx, 2.95, Z0 + 4.45], [hx, 0.9, Z0 - 0.7], 34, 0.0012],   // über die vordere Stuhlreihe hinweg, ab hier liegt nur noch Tisch unten im Bild
  [5.0, [hx, 2.58, Z0 + 3.98], [hx, 0.9, Z0 - 0.8], 32, 0.002],
  [7.5, [hx, 2.44, Z0 + 3.75], [hx, 0.9, Z0 - 0.8], 32, 0.002],    // langsame, gleichmäßige Fahrt auf die beiden Stapel bis zum Schluss
  [8.6, [hx, 2.378, Z0 + 3.649], [hx, 0.9, Z0 - 0.8], 32, 0.002]];
const KT = KEYS.map(k => k[0]), kf = (g, t) => mono(KT, KEYS.map(g), t);
function camAt(t) {
  cam.position.set(kf(k => k[1][0], t), kf(k => k[1][1], t), kf(k => k[1][2], t)); const tg = V3(kf(k => k[2][0], t), kf(k => k[2][1], t), kf(k => k[2][2], t));
  cam.fov = kf(k => k[3], t); cam.near = 0.05; cam.updateProjectionMatrix(); cam.lookAt(tg); cam.updateMatrixWorld(); return {tg, ap: kf(k => k[4], t)};}

// ---------- Nachbearbeitung: Kontaktschatten (N8AO), sanfte Tiefenschärfe, leichte Vignette ----------
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W * SS, H * SS, {type: THREE.HalfFloatType})); composer.setPixelRatio(SS); composer.setSize(W, H);
const ao = new N8AOPass(scene, cam, W * SS, H * SS); ao.beautyRenderTarget.samples = 4;
Object.assign(ao.configuration, {aoRadius: 0.55, distanceFalloff: 1, intensity: 2.8, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, gammaCorrection: false, color: new THREE.Color('#2a241c')});
{const r0 = ao.render.bind(ao); ao.render = (...a) => {const pn = performance.now; performance.now = () => 1000; try {r0(...a);} finally {performance.now = pn;}};}   // festes Rauschmuster: das Bild hängt nur von f ab
composer.addPass(ao);
const bokeh = new BokehPass(scene, cam, {focus: 10, aperture: 0, maxblur: 0.008}); composer.addPass(bokeh);
{const r0 = bokeh.render.bind(bokeh); bokeh.render = (...a) => {const bg = scene.background; scene.background = null; r0(...a); scene.background = bg;};}
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.06 + 0.5, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.08); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }'}));
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.85; vg.uniforms.darkness.value = 0.5; composer.addPass(vg);}

// ---------- Zeit ----------
const FOCUS_END = V3(RX, STACKTOP, Z0 + SZ + 0.1);
function setT(t) {
  const k = camAt(t);
  // Lichtstreifen: wandert von links nach rechts über die Vorderseiten und blendet weich aus
  const sx = -4.6 + 5.4 * t; sweep.position.set(sx - 1.5, 4.2, 11); sweep.target.position.set(sx, CY - 0.1, DEPTH / 2); sweep.target.updateMatrixWorld();
  sweep.intensity = 520 * sm(seg(t, -0.5, 0.1) + 0.55 * (1 - seg(t, -0.5, 0.1))) * (1 - sm(seg(t, 1.5, 2.1)));
  const fd = t < 2.2 ? cam.position.distanceTo(V3(0, CY, DEPTH / 2)) : cam.position.distanceTo(k.tg.clone().lerp(FOCUS_END, sm(seg(t, 3.3, 4.6))));
  bokeh.uniforms.focus.value = fd; bokeh.uniforms.aperture.value = k.ap;
  overlay(t, {big: false, light: true, titleIn: 2.9});}   // Titel erst nach dem Durchflug durchs „A“
window.TOTAL = TOTAL_S * 30;
window.renderFrame = f => {setT(f / 30); composer.render();};
window.DBG = {RX, THREE, scene, cam, renderer, composer, setT, camAt, HOLE, BLOCK, GLY, LET, ROOM, Z0, DEPTH, STACKTOP, SX, SZ, TOPY, FD};
setT(Q.has('t') ? +Q.get('t') : 0); composer.render();
if (Q.has('bench')) {const gl = renderer.getContext(), px = new Uint8Array(4), t0 = performance.now(); for (let i = 0; i < 4; i++) {setT(i * 1.7); composer.render(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);} console.warn('ms je Bild', ((performance.now() - t0) / 4).toFixed(0)); setT(+Q.get('t') || 0); composer.render();}
window.ready = true;
