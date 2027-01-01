// „Was wäre, wenn die Grünen allein regieren würden?“ – Stiltest s=2 „Regierungsschreibtisch“ (19.12.2026).
// Warmes Stillleben wie ein Produktfoto: Nussbaum-Schreibtisch am Morgen, Seitenlicht durch ein hohes Fenster links,
// sieben grüne Gesetzesmappen (vier frei, drei mit roter Banderole und Siegel), die oberste liegt aufgeschlagen vorn,
// ein Füllfederhalter schreibt die Unterschrift. Die Kamera beginnt an der Federspitze und fährt zurück.
// Maße in Metern, Tischplatte bei y = 0, +z zeigt zum Betrachter. ?t=<Sekunde 0–4> für ein Standbild, window.renderFrame(f) für Clips.
// Der Stift schreibt bewusst ohne Hand: Eine stilisierte Hand würde neben den realistischen Materialien wie ein Fremdkörper wirken.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {N8AOPass} from 'n8ao';

const W = 1080, H = 1920, PI = Math.PI, RED = '#E01E2B';
const Q = new URLSearchParams(location.search);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Grundlagen ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMappingExposure = 1.06; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 400);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const rng = seed => {let s = seed >>> 0; return () => {s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};};
const canvas = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c;};
const texOf = (c, srgb = true) => {const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;};
const tex = (w, h, draw, srgb = true) => texOf(canvas(w, h, draw), srgb);
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.002) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0002, Math.min(r, w / 2 - 0.0001, h / 2 - 0.0001, d / 2 - 0.0001)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const phys = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.4, metalness: 0, ...o});
const interp = (pts, x) => {if (x <= pts[0][0]) return pts[0][1]; for (let i = 0; i < pts.length - 1; i++) if (x <= pts[i + 1][0]) return lerp(pts[i][1], pts[i + 1][1], (x - pts[i][0]) / (pts[i + 1][0] - pts[i][0])); return pts[pts.length - 1][1];};
const lathe = (par, pts, m, n = 48) => add(par, new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), n), m);
// Platte mit runden Ecken: liegt auf y = 0…h, UV der Oberseite 0…1 (v = 1 an der hinteren Kante, Schrift steht für den Betrachter aufrecht)
function slab(w, d, h, r = 0.004, bev = 0) {
  const ww = w - 2 * bev, dd = d - 2 * bev, x = -ww / 2, y = -dd / 2, s = new THREE.Shape(); r = Math.max(0.0002, Math.min(r, ww / 2 - 1e-4, dd / 2 - 1e-4));
  s.moveTo(x + r, y); s.lineTo(x + ww - r, y); s.absarc(x + ww - r, y + r, r, -PI / 2, 0); s.lineTo(x + ww, y + dd - r); s.absarc(x + ww - r, y + dd - r, r, 0, PI / 2);
  s.lineTo(x + r, y + dd); s.absarc(x + r, y + dd - r, r, PI / 2, PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, PI, PI * 1.5);
  const g = new THREE.ExtrudeGeometry(s, {depth: h - 2 * bev, bevelEnabled: bev > 0, bevelThickness: bev, bevelSize: bev, bevelSegments: 3, curveSegments: 8});
  g.rotateX(-PI / 2); g.translate(0, bev, 0);
  const P = g.attributes.position, U = g.attributes.uv; for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / w + 0.5, 0.5 - P.getZ(i) / d);
  return g;}
// Fläche aus einer Funktion (u, v) → [x, y, z]
function surf(nu, nv, f) {const pos = [], uv = [], idx = [];
  for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) {const p = f(i / nu, j / nv); pos.push(p[0], p[1], p[2]); uv.push(i / nu, j / nv);}
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {const a = i * (nv + 1) + j, b = a + nv + 1; idx.push(a, b, a + 1, b, b + 1, a + 1);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;}

// ---------- Texturen ----------
function woodCanvas(w, h, seed) {return canvas(w, h, (g) => {const R = rng(seed), NP = 5, ph = h / NP;
  g.fillStyle = '#50311c'; g.fillRect(0, 0, w, h);
  for (let p = 0; p < NP; p++) {const y0 = p * ph, o = R() * 5000; g.save(); g.beginPath(); g.rect(0, y0, w, ph); g.clip();
    g.fillStyle = R() < 0.5 ? `rgba(24,11,4,${0.06 + R() * 0.16})` : `rgba(150,98,52,${0.05 + R() * 0.12})`; g.fillRect(0, y0, w, ph);
    const warp = (x, y) => 30 * Math.sin((x + o) * 0.0015 + y * 0.0033) + 13 * Math.sin((x + o) * 0.0044 + y * 0.0021 + 1.3) + 5 * Math.sin((x + o) * 0.0105 + y * 0.017);
    for (let i = 0; i < 520; i++) {const yy = y0 - 40 + R() * (ph + 80), a = 0.05 + R() * R() * 0.42, dark = R() < 0.62;
      g.strokeStyle = dark ? `rgba(26,12,5,${a})` : `rgba(172,118,68,${a * 0.55})`; g.lineWidth = 0.7 + R() * R() * 3.4; g.beginPath();
      const part = R() < 0.35, x0 = part ? R() * w : 0, x1 = part ? x0 + 300 + R() * 1400 : w;
      for (let x = x0; x <= x1 + 20; x += 20) {const y = yy + warp(x, yy); x === x0 ? g.moveTo(x, y) : g.lineTo(x, y);} g.stroke();}
    for (let i = 0; i < 9000; i++) {const x = R() * w, yy = y0 + R() * ph, y = yy + warp(x, yy) * 0.2, l = 5 + R() * 22; g.strokeStyle = `rgba(18,8,3,${0.12 + R() * 0.3})`; g.lineWidth = 0.6 + R() * 0.8;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y + (R() - 0.5) * 1.2); g.stroke();}
    g.restore(); g.fillStyle = 'rgba(10,4,2,0.6)'; g.fillRect(0, y0 - 1, w, 2.2); g.fillStyle = 'rgba(190,140,90,0.10)'; g.fillRect(0, y0 + 1.5, w, 1.5);}});}
function noiseCanvas(w, h, seed, base, n, draw) {return canvas(w, h, (g) => {const R = rng(seed); g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < n; i++) draw(g, R, w, h);});}
const cardC = noiseCanvas(1024, 1024, 11, '#f2f2f2', 26000, (g, R, w, h) => {const x = R() * w, y = R() * h, a = R() * PI, l = 2 + R() * 9; g.strokeStyle = R() < 0.5 ? `rgba(255,255,255,${0.1 + R() * 0.25})` : `rgba(0,0,0,${0.03 + R() * 0.07})`; g.lineWidth = 0.6 + R();
  g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();});
const cardT = texOf(cardC); cardT.wrapS = cardT.wrapT = THREE.RepeatWrapping;
const coverT = tex(900, 1200, (g, w, h) => {g.drawImage(cardC, 0, 0, w, h);
  for (const [x0, y0, x1, y1] of [[0, 0, 70, 0], [w, 0, w - 70, 0], [0, 0, 0, 70], [0, h, 0, h - 70]]) {const gr = g.createLinearGradient(x0, y0, x1, y1); gr.addColorStop(0, 'rgba(0,0,0,0.16)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);}
  const i = 34; g.lineWidth = 3; g.strokeStyle = 'rgba(0,0,0,0.2)'; g.beginPath(); g.roundRect(i, i, w - 2 * i, h - 2 * i, 14); g.stroke(); g.strokeStyle = 'rgba(255,255,255,0.2)'; g.beginPath(); g.roundRect(i + 3, i + 3, w - 2 * i - 6, h - 2 * i - 6, 12); g.stroke();});
const bandT = tex(1024, 128, (g, w, h) => {g.fillStyle = RED; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,0.42)'; g.fillRect(0, 15, w, 4); g.fillRect(0, h - 19, w, 4); g.fillStyle = 'rgba(120,0,0,0.25)'; g.fillRect(0, 0, w, 3); g.fillRect(0, h - 3, w, 3);});
const leatherC = noiseCanvas(1024, 1024, 23, '#808080', 60000, (g, R, w, h) => {const x = R() * w, y = R() * h, r = 1.2 + R() * 3.2; g.fillStyle = R() < 0.5 ? `rgba(255,255,255,${0.05 + R() * 0.1})` : `rgba(0,0,0,${0.06 + R() * 0.14})`; g.beginPath(); g.ellipse(x, y, r, r * (0.6 + R() * 0.6), R() * PI, 0, PI * 2); g.fill();});
const leatherB = texOf(leatherC, false); leatherB.wrapS = leatherB.wrapT = THREE.RepeatWrapping; leatherB.repeat.set(7, 5);
const paperC = noiseCanvas(512, 512, 31, '#808080', 9000, (g, R, w, h) => {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.07)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);});
const paperB = texOf(paperC, false); paperB.wrapS = paperB.wrapT = THREE.RepeatWrapping; paperB.repeat.set(3, 4);

// ---------- Materialien ----------
const GREEN = '#0f7a36', GREEN_IN = '#15853e';
const M = {
  card: std(GREEN, {map: cardT, roughness: 0.78}), cover: std(GREEN, {map: coverT, roughness: 0.76}), cardIn: std(GREEN_IN, {map: cardT, roughness: 0.85}), cardEdge: std('#0d6630', {roughness: 0.85}),
  pages: std('#efe7d4', {roughness: 0.9}), cream: std('#f4ecd9', {roughness: 0.85}),
  brass: phys('#c9a04e', {metalness: 1, roughness: 0.24, envMapIntensity: 1.4}), brassDark: phys('#8a6a2e', {metalness: 1, roughness: 0.4}), gold: phys('#eec877', {metalness: 1, roughness: 0.14, envMapIntensity: 2.0}),
  steel: phys('#cfd2d6', {metalness: 1, roughness: 0.2}), black: phys('#0d0d0f', {roughness: 0.3, clearcoat: 0.6, clearcoatRoughness: 0.2}),
  lacquer: phys('#0d4a2f', {roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.05}),
  porcelain: phys('#f3eee4', {roughness: 0.22, clearcoat: 0.7, clearcoatRoughness: 0.1}),
  band: std('#ffffff', {map: bandT, roughness: 0.5}), bandSide: std(RED, {roughness: 0.55}), wax: phys('#ffffff', {roughness: 0.32, clearcoat: 0.7, clearcoatRoughness: 0.2}),
};

// ---------- Schreibtisch und Schreibunterlage ----------
const woodC = woodCanvas(4096, 2048, 7), woodT = texOf(woodC), woodBT = texOf(woodC, false);
const DESK = {x0: -1.25, x1: 1.25, z0: -0.82, z1: 0.66};
const deskM = phys('#ffffff', {map: woodT, bumpMap: woodBT, bumpScale: 0.6, roughness: 0.36, clearcoat: 0.55, clearcoatRoughness: 0.22});
add(scene, slab(DESK.x1 - DESK.x0, DESK.z1 - DESK.z0, 0.045, 0.012, 0.003), deskM, 0, -0.045, (DESK.z0 + DESK.z1) / 2);
add(scene, rbox(DESK.x1 - DESK.x0 - 0.1, 0.12, DESK.z1 - DESK.z0 - 0.1, 0.004), std('#2c1a0e', {roughness: 0.6}), 0, -0.105, (DESK.z0 + DESK.z1) / 2);   // Zarge
const PAD = {x0: -0.56, x1: 0.128, z0: 0.062, z1: 0.457, h: 0.0035};
const leatherM = phys('#3a2a1f', {roughness: 0.58, bumpMap: leatherB, bumpScale: 1.2, clearcoat: 0.15, clearcoatRoughness: 0.5});
add(scene, slab(PAD.x1 - PAD.x0, PAD.z1 - PAD.z0, PAD.h, 0.014, 0.0012), leatherM, (PAD.x0 + PAD.x1) / 2, 0, (PAD.z0 + PAD.z1) / 2);
{// Ziernaht ringsum (helle Stiche, liegen knapp auf dem Leder)
  const sm = std('#b9966a', {roughness: 0.7}), sg = rbox(0.0042, 0.0007, 0.0011, 0.0003), ins = 0.011, y = PAD.h + 0.0002;
  const st = (x, z, rot) => {const o = add(scene, sg, sm, x, y, z, false); o.rotation.y = rot;};
  for (let x = PAD.x0 + ins + 0.006; x < PAD.x1 - ins - 0.004; x += 0.0068) {st(x, PAD.z0 + ins, 0); st(x, PAD.z1 - ins, 0);}
  for (let z = PAD.z0 + ins + 0.006; z < PAD.z1 - ins - 0.004; z += 0.0068) {st(PAD.x0 + ins, z, PI / 2); st(PAD.x1 - ins, z, PI / 2);}}

// ---------- Mappen ----------
const FW = 0.24, FD = 0.32, CT = 0.0013, PT = 0.0042, FT = CT * 2 + PT;   // Breite, Tiefe, Kartonstärke, Papierlage, Gesamtdicke
const LW = 0.224, LD = 0.064, LPX = 8000;                                 // Etikett: Breite, Tiefe, Pixel je Meter
const LABELS = {tempo: ['TEMPOLIMIT', '130'], lohn: ['MINDESTLOHN', '15 €'], kohle: ['KOHLEAUSSTIEG', '2030'], miete: ['MIETPREIS-', 'BREMSE'],
  steuer: ['VERMÖGEN-', 'STEUER'], bremse: ['SCHULDEN-', 'BREMSE'], wahl: ['WAHLALTER', '16']};
// Die Leinwände haben exakt das Seitenverhältnis ihrer Fläche (Etikett 224 × 64 mm = 1792 × 512 px). Gedehnt wirkte die Schrift nur, weil die Kamera am Ende
// unter 45° auf liegende Flächen schaut (Höhe × sin 45° = 0,71). Deshalb wird Schrift auf liegenden Flächen um FLAT höher gezeichnet; im Schlussbild steht Inter Tight 800 dann in natürlichen Proportionen.
const FLAT = 1.3;
const flatText = (g, s, x, y, k = FLAT) => {g.save(); g.translate(x, y); g.scale(1, k); g.fillText(s, 0, 0); g.restore();};
const LFS = (() => {const g = document.createElement('canvas').getContext('2d'); g.font = '800 100px "Inter Tight"'; let m = 0; for (const k in LABELS) for (const l of LABELS[k]) m = Math.max(m, g.measureText(l).width);
  return Math.min(Math.floor((LD - 0.011) * LPX / (1.76 * FLAT)), Math.floor((LW - 0.028) * LPX / m * 100));})();   // eine Schriftgröße für alle Etiketten
function labelTex(lines) {return tex(Math.round(LW * LPX), Math.round(LD * LPX), (g, w, h) => {
  const r = 0.004 * LPX; g.clearRect(0, 0, w, h); g.fillStyle = '#f6eeda'; g.beginPath(); g.roundRect(0, 0, w, h, r); g.fill();
  g.strokeStyle = 'rgba(28,60,40,0.55)'; g.lineWidth = 5; g.beginPath(); g.roundRect(16, 16, w - 32, h - 32, r * 0.6); g.stroke();
  g.fillStyle = GREEN; g.fillRect(0.0075 * LPX, 0.0085 * LPX, 0.003 * LPX, h - 0.017 * LPX);
  g.fillStyle = '#16241c'; g.font = `800 ${LFS}px "Inter Tight"`; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const lh = LFS * 1.04 * FLAT, cap = LFS * 0.72 * FLAT, y0 = h / 2 - ((lines.length - 1) * lh + cap) / 2 + cap;
  lines.forEach((l, i) => flatText(g, l, 0.0155 * LPX, y0 + i * lh));});}
const labelSide = std('#e9dfc6', {roughness: 0.9});
const labelMesh = (par, lines, x, y, z) => add(par, slab(LW, LD, 0.0003, 0.004), [std('#ffffff', {map: labelTex(lines), roughness: 0.8, alphaTest: 0.5}), labelSide], x, y, z, false);
function sealTex(lines) {return tex(640, 640, (g, w, h) => {
  g.fillStyle = '#cf1722'; g.fillRect(0, 0, w, h);
  const gr = g.createRadialGradient(w / 2, h / 2, w * 0.1, w / 2, h / 2, w * 0.5); gr.addColorStop(0, 'rgba(255,90,90,0.22)'); gr.addColorStop(0.7, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(60,0,0,0.35)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#fff3df'; g.lineWidth = 6; g.beginPath(); g.arc(w / 2, h / 2, w * 0.355, 0, PI * 2); g.stroke();   // Zierring am Fuß des Wulstes
  g.fillStyle = '#fff3df'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  const k = 1.18;   // liegende Fläche: Schrift etwas höher, siehe FLAT
  if (lines.length === 1) {g.font = '800 214px "Inter Tight"'; flatText(g, lines[0], w / 2, h / 2 + 0.36 * 214 * k, k);}
  else {let fs = 124; g.font = `800 ${fs}px "Inter Tight"`; fs = Math.floor(211 / Math.hypot(Math.max(...lines.map(l => g.measureText(l).width)) / (2 * fs), 0.85 * k)); g.font = `800 ${fs}px "Inter Tight"`;   // beide Zeilen gleich groß, die Ecken bleiben sicher innerhalb des Rings
    lines.forEach((l, i) => flatText(g, l, w / 2, h / 2 + (-0.13 + i * 0.98) * fs * k, k));}});}
const SR = 0.043;   // Siegelradius
function sealMesh(par, lines, x, y, z, seed) {const R = rng(seed), ph = [R() * 6, R() * 6, R() * 6];
  const g = new THREE.LatheGeometry([[0, 0.0021], [SR * 0.74, 0.0021], [SR * 0.78, 0.0030], [SR * 0.87, 0.0036], [SR * 0.95, 0.0030], [SR, 0.0016], [SR * 1.005, 0.0006], [SR * 0.99, 0]].reverse().map(p => new THREE.Vector2(p[0], p[1])), 72);
  const P = g.attributes.position, U = g.attributes.uv; for (let i = 0; i < P.count; i++) {let px = P.getX(i), pz = P.getZ(i); const r = Math.hypot(px, pz), a = Math.atan2(pz, px);
    if (r > SR * 0.76) {const k = 1 + 0.035 * seg(r, SR * 0.76, SR) * (Math.sin(a * 3 + ph[0]) + 0.6 * Math.sin(a * 5 + ph[1]) + 0.4 * Math.sin(a * 9 + ph[2])); px *= k; pz *= k; P.setX(i, px); P.setZ(i, pz);}
    U.setXY(i, px / (SR * 2.1) + 0.5, 0.5 - pz / (SR * 2.1));}
  g.computeVertexNormals(); const m = M.wax.clone(); m.map = sealTex(lines); return add(par, g, m, x, y, z);}
function folder(par, key, o = {}) {const g = grp(par);
  add(g, slab(FW, FD, CT, 0.006), [M.card, M.cardEdge], 0, 0, 0);
  add(g, slab(FW - 0.011, FD - 0.008, PT, 0.002), M.pages, 0.0035, CT, 0);
  add(g, rbox(CT, FT - 0.0002, FD - 0.012, 0.0004), M.cardEdge, -FW / 2 + CT / 2, FT / 2, 0);                 // Rücken links
  add(g, slab(FW, FD, CT, 0.006), [M.cover, M.cardEdge], 0, CT + PT, 0);
  labelMesh(g, LABELS[key], 0, FT + 0.00015, FD / 2 - 0.007 - LD / 2);
  if (o.seal) {const zb = FD / 2 - 0.007 - LD - 0.0045 - SR * 1.03;                                                  // Banderole quer über die Mappe, Siegel darauf
    add(g, slab(FW + 0.0016, 0.032, 0.00035, 0.0004), [M.band, M.bandSide], 0, FT + 0.0001, zb, false);
    for (const s of [-1, 1]) add(g, rbox(0.0005, FT + 0.0003, 0.032, 0.0002), M.bandSide, s * (FW / 2 + 0.00055), FT / 2 + 0.0001, zb, false);
    sealMesh(g, o.seal, 0.062, FT + 0.00048, zb, o.seed || 1);}
  return g;}
// Stapel der freien Mappen (links hinter der aufgeschlagenen), nach hinten gefächert: jede untere zeigt vorn ihr Etikett
const SG = 0.083, GX = -0.075, GZ = -0.128;
const stackG = grp(scene, GX, 0, GZ); stackG.rotation.y = 0.03;
['miete', 'kohle', 'lohn'].forEach((k, i) => {const f = folder(stackG, k); f.position.set(-0.01 * i, FT * i, -SG * i); f.rotation.y = 0.012 * (i - 1);});
// Die drei Mappen, die nicht allein gehen: abseits rechts, mit Banderole und Siegel
const SS = 0.17, SX = 0.266, SZ = 0.062;
const stackS = grp(scene, SX, 0, SZ); stackS.rotation.y = -0.035;
[['wahl', ['2/3'], 5], ['bremse', ['2/3'], 9], ['steuer', ['BUNDES', 'RAT'], 14]].forEach(([k, s, sd], i) => {const f = folder(stackS, k, {seal: s, seed: sd}); f.position.set(-0.008 * i, FT * i, -SS * i); f.rotation.y = 0.018 * (1 - i);});

// ---------- Aufgeschlagene Mappe „Tempolimit“ mit Gesetzblatt ----------
const OX = -0.125, OZ = 0.245, OY = PAD.h;   // Falz
const OPEN = grp(scene, OX, OY, OZ); OPEN.rotation.y = -0.012;
add(OPEN, slab(FW * 2 + 0.008, FD, CT, 0.006), [M.cardIn, M.cardEdge], 0, 0, 0);
for (const s of [-1, 1]) add(OPEN, slab(0.0012, FD - 0.002, 0.00012, 0.0002), std('#0c5e2c', {roughness: 0.9}), s * 0.004, CT + 0.00005, 0, false);   // Falzlinien
{const pocket = new THREE.Shape([new THREE.Vector2(-FW / 2 + 0.004, -FD / 2 + 0.003), new THREE.Vector2(FW / 2 - 0.006, -FD / 2 + 0.003), new THREE.Vector2(FW / 2 - 0.006, -FD / 2 + 0.07), new THREE.Vector2(-FW / 2 + 0.004, -FD / 2 + 0.135)]);
  const pg = new THREE.ExtrudeGeometry(pocket, {depth: 0.0007, bevelEnabled: false}); pg.rotateX(-PI / 2);
  add(OPEN, pg, [M.card, M.cardEdge], -0.004 - FW / 2, CT + 0.0001, 0);}                                        // Einstecktasche innen im Deckel
labelMesh(OPEN, LABELS.tempo, -0.004 - FW / 2, CT + 0.00015, -FD / 2 + 0.012 + LD / 2);
const SHW = 0.21, SHD = 0.297, SHT = 0.0016, SPX = 9752;
const sheetTex = tex(Math.round(SHW * SPX), Math.round(SHD * SPX), (g, w, h) => {const R = rng(5), m = 0.022 * SPX;
  g.fillStyle = '#f8f3e7'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.35)' : 'rgba(120,100,70,0.05)'; g.fillRect(R() * w, R() * h, 1 + R() * 3, 1 + R() * 2);}
  g.fillStyle = '#1b1c1f'; g.fillRect(m, 0.021 * SPX, w - 2 * m, 0.0013 * SPX); g.fillRect(m, 0.0236 * SPX, w - 2 * m, 0.00035 * SPX);
  let fs = Math.round(0.0225 * SPX / 1.22); const HL = ['Gesetz zur', 'Einführung eines', 'Tempolimits']; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  g.font = `800 ${fs}px "Inter Tight"`; while (Math.max(...HL.map(l => g.measureText(l).width)) > w - 2 * m) {fs -= 2; g.font = `800 ${fs}px "Inter Tight"`;}
  const hl = fs * 1.06 * FLAT; HL.forEach((l, i) => flatText(g, l, m - 4, 0.049 * SPX + i * hl));   // liegendes Blatt: Schrift um FLAT höher
  let y = 0.049 * SPX + 2 * hl + 0.0105 * SPX; g.fillStyle = GREEN; g.fillRect(m, y, 0.034 * SPX, 0.0016 * SPX);
  y += 0.0115 * SPX; const lh = 0.0058 * SPX, th = 0.0014 * SPX;
  for (let p = 0; p < 3; p++) {g.fillStyle = '#2a2b2f'; g.fillRect(m, y, 0.011 * SPX, 0.0021 * SPX); g.fillRect(m + 0.014 * SPX, y, (0.03 + R() * 0.03) * SPX, 0.0021 * SPX); y += lh * 1.25;
    const n = [5, 4, 3][p]; for (let i = 0; i < n; i++) {g.fillStyle = '#8f897e'; const full = w - 2 * m, len = i === n - 1 ? full * (0.35 + R() * 0.3) : full * (0.94 + R() * 0.06); g.fillRect(m, y, len, th); y += lh;}
    y += lh * 0.9;}
  const ly = (SHD / 2 + 0.105) * SPX; g.fillStyle = '#a7a196'; g.fillRect(m, ly - 0.0006 * SPX, 0.045 * SPX, th); g.fillRect(m, ly - 0.0006 * SPX - lh, 0.03 * SPX, th);   // Ort und Datum, angedeutet
  g.fillStyle = '#1b1c1f'; g.fillRect((SHW / 2 - 0.06) * SPX, ly, 0.138 * SPX, 0.00045 * SPX);});                                                              // Unterschriftenzeile
const SHEET = grp(OPEN, 0.004 + FW / 2 + 0.002, CT + 0.0001, 0.001); SHEET.rotation.y = 0.006;
add(SHEET, slab(SHW, SHD, SHT, 0.0012), [std('#ffffff', {map: sheetTex, roughness: 0.9, bumpMap: paperB, bumpScale: 0.25}), M.pages], 0, 0, 0);
// Unterschrift: eine geschwungene Linie, die mit der Feder wächst (eigene Tintenebene knapp über dem Blatt)
const SIG = (() => {const U = 0.00105, x0 = -0.054, zB = 0.1035;
  const raw = [[0, 16], [3, 8], [7, 0], [9.5, 3], [7, 13], [5.5, 24], [8.5, 20], [12, 12.5], [15, 14], [14.5, 21], [18, 19], [22, 12.5], [25, 14], [24.2, 21], [28, 19], [32, 11], [36, 1.5], [38.2, 5], [35.5, 15], [34.5, 23], [38.5, 20], [43, 13.5], [46, 15],
    [45.2, 21], [49, 19], [54, 13.5], [57, 15], [56.2, 21], [61, 18.5], [66, 14.5], [72, 15.5], [71, 20.5], [65, 24], [57, 26.5], [68, 26], [82, 21], [93, 13.5], [101, 7]];
  const c = new THREE.CatmullRomCurve3(raw.map(p => V3(x0 + p[0] * U, 0, zB + (p[1] - 22) * U)), false, 'centripetal'), N = 900, pts = c.getSpacedPoints(N);
  return {pts, N, at: p => {const f = clamp(p) * N, i = Math.min(N - 1, Math.floor(f)); return pts[i].clone().lerp(pts[i + 1], f - i);}, dir: p => {const i = Math.min(N - 1, Math.floor(clamp(p) * N)); return pts[i + 1].clone().sub(pts[i]).normalize();}};})();
const INK = {x0: -0.06, x1: 0.058, z0: 0.0745, z1: 0.1145, px: 18000};
const inkC = document.createElement('canvas'); inkC.width = Math.round((INK.x1 - INK.x0) * INK.px); inkC.height = Math.round((INK.z1 - INK.z0) * INK.px);
const inkG = inkC.getContext('2d'), inkT = texOf(inkC);
{const m = add(SHEET, new THREE.PlaneGeometry(INK.x1 - INK.x0, INK.z1 - INK.z0), std('#ffffff', {map: inkT, transparent: true, roughness: 0.88, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2}), (INK.x0 + INK.x1) / 2, SHT + 0.00006, (INK.z0 + INK.z1) / 2, false);
  m.rotation.x = -PI / 2;}
function drawInk(p) {const g = inkG, k = INK.px, n = Math.floor(clamp(p) * SIG.N); g.clearRect(0, 0, inkC.width, inkC.height); g.lineCap = 'round'; g.strokeStyle = '#0e1530';
  const X = q => (q.x - INK.x0) * k, Y = q => (q.z - INK.z0) * k;
  for (let i = 0; i < n; i++) {const a = SIG.pts[i], b = i + 1 === n ? SIG.at(p) : SIG.pts[i + 1], ang = Math.atan2(b.z - a.z, b.x - a.x);
    g.lineWidth = (0.00085 + 0.00055 * Math.abs(Math.sin(ang + 0.6)) + 0.0001 * Math.sin(i * 0.05)) * k; g.beginPath(); g.moveTo(X(a), Y(a)); g.lineTo(X(b), Y(b)); g.stroke();}
  if (n < SIG.N) {const a = SIG.pts[n], b = SIG.at(p); g.lineWidth = 0.0009 * k; g.beginPath(); g.moveTo(X(a), Y(a)); g.lineTo(X(b), Y(b)); g.stroke();}
  inkT.needsUpdate = true;}

// ---------- Füllfederhalter ----------
const PEN = grp(scene);
{const R = 0.0046, NL = 0.025, D = 0.003, wAt = y => interp([[0, 0.0004], [0.0025, 0.0015], [0.007, 0.004], [0.0125, 0.0066], [0.016, 0.0074], [0.0185, 0.0067], [0.021, 0.0057], [0.025, 0.0052]], y), zc = y => R * Math.pow(y / NL, 0.9), sh = pts => pts.map(q => [q[0], q[1] + D]);
  const nibM = phys('#f0ca78', {metalness: 1, roughness: 0.13, envMapIntensity: 2.2, side: THREE.DoubleSide});
  add(PEN, surf(40, 16, (u, v) => {const y = u * NL, th = (v - 0.5) * wAt(y) / R; return [R * Math.sin(th), y, R * Math.cos(th) - R + zc(y)];}), nibM);
  const dark = std('#1a1206', {roughness: 0.6, side: THREE.DoubleSide});
  add(PEN, surf(16, 1, (u, v) => {const y = 0.0006 + u * 0.012; return [(v - 0.5) * 0.00019, y, zc(y) + 0.00004];}), dark, 0, 0, 0, false);                 // Federspalt
  const hy = 0.0128, sl = (zc(hy + 0.0002) - zc(hy - 0.0002)) / 0.0004, hole = add(PEN, new THREE.CircleGeometry(0.00072, 20), dark, 0, hy, zc(hy) + 0.00005, false); hole.rotation.x = Math.atan(sl);
  add(PEN, new THREE.SphereGeometry(0.00034, 14, 10), M.gold, 0, 0.0001, 0.00006);                                                                     // Schreibkorn
  add(PEN, surf(14, 20, (u, v) => {const y = 0.0075 + u * 0.0145, r = lerp(0.0006, 0.003, u), a = v * PI * 2; return [r * Math.cos(a), y, zc(y) - r - 0.0002 + r * Math.sin(a)];}), M.black);   // Tintenleiter unter der Feder
  lathe(PEN, sh([[0, 0.0186], [0.0040, 0.0186], [0.0043, 0.0196], [0.0043, 0.024], [0.0047, 0.032], [0.0054, 0.039], [0.0056, 0.041]]), M.black);          // Griffstück
  lathe(PEN, sh([[0.0054, 0.0405], [0.0060, 0.0408], [0.0060, 0.0422], [0.0056, 0.0425]]), M.gold);
  lathe(PEN, sh([[0.0056, 0.0420], [0.0061, 0.045], [0.00635, 0.07], [0.0062, 0.098]]), M.lacquer);                                                         // Schaft
  lathe(PEN, sh([[0.0062, 0.0962], [0.0073, 0.0966], [0.0073, 0.1026], [0.0070, 0.1031]]), M.gold);                                                         // Kappenring
  lathe(PEN, sh([[0.0070, 0.1028], [0.0071, 0.125], [0.0069, 0.148], [0.0064, 0.154], [0.005, 0.1575], [0.0026, 0.159], [0, 0.1593]]), M.lacquer);          // aufgesteckte Kappe
  lathe(PEN, sh([[0.0069, 0.1478], [0.0073, 0.1482], [0.0073, 0.1502], [0.0068, 0.1506]]), M.gold);
  add(PEN, rbox(0.0025, 0.037, 0.0012, 0.0005), M.gold, 0, 0.1312 + D, 0.0071 + 0.0012);                                                                    // Clip
  add(PEN, rbox(0.0025, 0.003, 0.002, 0.0005), M.gold, 0, 0.1492 + D, 0.0071 + 0.0008);
  add(PEN, new THREE.SphereGeometry(0.0014, 14, 10), M.gold, 0, 0.1132 + D, 0.0071 + 0.0011);}
const PEN_AXIS = V3(0.762, 0.574, 0.30).normalize();   // 35° zum Papier, wie von einer rechten Hand geführt
const PEN_ROLL = 1.05;   // die Feder ist etwas zum Betrachter gedreht, damit man das Gold sieht
function posePen(tip, axis) {const y = axis.clone().normalize(), up = V3(0, 1, 0), z0 = up.sub(y.clone().multiplyScalar(y.y)).normalize(), x0 = y.clone().cross(z0), z = z0.multiplyScalar(Math.cos(PEN_ROLL)).add(x0.multiplyScalar(Math.sin(PEN_ROLL))), x = y.clone().cross(z);
  PEN.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); PEN.position.copy(tip);}

// ---------- Schreibtischlampe: Bankers Lamp (Messing, länglicher halbrunder Schirm aus smaragdgrünem Überfangglas) ----------
const LAMP = grp(scene, -0.312, 0, -0.165); LAMP.rotation.y = 0.5;
let lampSpot, lampCone;
{const foot = lathe(LAMP, [[0, 0], [0.066, 0], [0.068, 0.003], [0.066, 0.007], [0.056, 0.011], [0.04, 0.014], [0.022, 0.02], [0.013, 0.03], [0.0105, 0.036]], M.brass, 64); foot.scale.set(1.3, 1, 0.9);   // ovaler Fuß
  const L = 0.236, r = 0.05, YH = 0.236, E = r * 0.85, LS = L - 2 * E, A0 = -0.14, A1 = PI + 0.14, GT = 0.0032;   // Schirmlänge, Radius, Höhe der Schirmöffnung, Rundung der Enden, Glasstärke
  lathe(LAMP, [[0.0105, 0.034], [0.0135, 0.04], [0.0105, 0.046], [0.0078, 0.056], [0.0078, 0.118], [0.0125, 0.124], [0.0125, 0.131], [0.0078, 0.137], [0.0078, YH + 0.03]], M.brass, 32);   // Messingarm mittig, führt von unten in den Schirm zur Fassung
  const SH = grp(LAMP, 0, YH, 0); SH.rotation.x = -0.12;   // die Öffnung zeigt leicht nach vorn auf die Arbeitsfläche
  // Halbzylinder mit gerundeten Enden: u läuft über die Länge (Bogenlänge samt Endkappen), v über den Bogen von der vorderen zur hinteren Kante
  const pt = (dr, u, v) => {const rr0 = r - dr, e = E - dr, s = u * (LS + e * PI); let x, rr;
    if (s < e * PI / 2) {const ph = PI / 2 - s / e; x = -LS / 2 - e * Math.sin(ph); rr = rr0 * Math.cos(ph);}
    else if (s < e * PI / 2 + LS) {x = -LS / 2 + s - e * PI / 2; rr = rr0;}
    else {const ph = (s - e * PI / 2 - LS) / e; x = LS / 2 + e * Math.sin(ph); rr = rr0 * Math.cos(ph);}
    const a = lerp(A0, A1, v); return [x, rr * Math.sin(a) * 0.92, rr * Math.cos(a)];};
  const NU = 80, NV = 30, shell = dr => {const g = surf(NU, NV, (u, v) => pt(dr, u, v)), N = g.attributes.normal, cp = (to, from) => N.setXYZ(to, N.getX(from), N.getY(from), N.getZ(from));
    cp(0, 1); cp(NU * (NV + 1) + NV, NU * (NV + 1) + NV - 1); return g;};   // die zwei Polpunkte ohne gültiges Dreieck übernehmen die Normale des Nachbarn
  const glowT = tex(256, 128, (g, w, h) => {g.fillStyle = '#4c4c4c'; g.fillRect(0, 0, w, h); g.translate(w / 2, h / 2); g.scale(1, 0.6);   // das Leuchtmittel sitzt in der Mitte: dort scheint das Glas am hellsten durch
    const gr = g.createRadialGradient(0, 0, 4, 0, 0, w * 0.4); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.5, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(-w, -h * 2, w * 2, h * 4);});
  const glass = phys('#06532f', {roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.04, emissive: new THREE.Color('#14aa56'), emissiveIntensity: 1.35, emissiveMap: glowT, envMapIntensity: 1.5});
  add(SH, shell(0), glass, 0, 0, 0, false);
  const opal = new THREE.MeshStandardMaterial({color: '#fff3d6', emissive: new THREE.Color('#ffdca0'), emissiveIntensity: 2.2, side: THREE.DoubleSide, roughness: 0.9});
  add(SH, shell(GT), new THREE.MeshStandardMaterial({color: '#fff3d6', emissive: new THREE.Color('#ffdca0'), emissiveIntensity: 2.2, side: THREE.BackSide, roughness: 0.9}), 0, 0, 0, false);   // weiße Innenschicht, vom Leuchtmittel angestrahlt
  for (const v of [0, 1]) add(SH, surf(NU, 1, (u, w) => {const a = pt(0, u, v), b = pt(GT, u, v); return [lerp(a[0], b[0], w), lerp(a[1], b[1], w), lerp(a[2], b[2], w)];}), opal, 0, 0, 0, false);   // helle Glaskante ringsum
  add(SH, new THREE.CylinderGeometry(0.0125, 0.0125, 0.05, 20), M.brass, 0, 0.02, 0, false).rotation.z = PI / 2;                                         // Fassung
  add(SH, new THREE.CapsuleGeometry(0.0105, 0.1, 8, 16), new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color('#ffe2a8'), emissiveIntensity: 3}), 0, 0.016, 0.004, false).rotation.z = PI / 2;   // Leuchtmittel
  const y0 = r * 0.92 - 0.0005; add(SH, rbox(0.034, 0.0034, 0.024, 0.0012), M.brass, 0, y0, 0, false);                                                    // Messingsattel auf dem Scheitel
  lathe(SH, [[0, y0 + 0.0015], [0.0072, y0 + 0.0015], [0.0076, y0 + 0.0045], [0.0044, y0 + 0.008], [0.0058, y0 + 0.0125], [0.003, y0 + 0.017], [0, y0 + 0.0176]], M.brass, 24);   // Knauf
  for (let i = 0; i < 20; i++) add(LAMP, new THREE.SphereGeometry(0.0019, 10, 8), M.brass, 0.046, YH + 0.004 - i * 0.0051, 0.02);                          // Zugkette
  add(LAMP, new THREE.SphereGeometry(0.0042, 12, 10), M.brass, 0.046, YH + 0.004 - 20 * 0.0051 - 0.003, 0.02);
  LAMP.traverse(o => {if (o.isMesh && o !== foot) o.castShadow = false;});
  // warmer Lichtkegel: Strahler unter dem Schirm mit länglichem, weichem Lichtfleck, dazu ein ganz zarter Schein in der Luft
  lampSpot = new THREE.SpotLight('#ffac5c', 0.44, 1.4, 1.0, 0.6, 2); lampSpot.position.set(0, YH + 0.012, 0.03); lampSpot.target.position.set(0, 0, 0.16); LAMP.add(lampSpot, lampSpot.target);
  lampSpot.map = tex(256, 256, (g, w, h) => {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.translate(w / 2, h / 2); g.scale(1, 0.74); const gr = g.createRadialGradient(0, 0, 0, 0, 0, w * 0.48);
    gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.35, '#e2e2e2'); gr.addColorStop(0.7, '#8a8a8a'); gr.addColorStop(1, '#000000'); g.fillStyle = gr; g.fillRect(-w, -h, w * 2, h * 2);});
  lampSpot.castShadow = true; lampSpot.shadow.mapSize.set(1024, 1024); lampSpot.shadow.bias = -0.0004; lampSpot.shadow.normalBias = 0.003; lampSpot.shadow.radius = 5; lampSpot.shadow.camera.near = 0.03; lampSpot.shadow.camera.far = 1.4;
  lampCone = new THREE.Mesh(surf(48, 1, (u, v) => {const a = u * PI * 2, c = Math.cos(a), s = Math.sin(a); return [lerp(c * L * 0.42, c * 0.19, v), lerp(YH - 0.004, 0.003, v), lerp(s * r * 0.8, s * 0.14 + 0.1, v)];}),
    new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'varying vec3 vN; varying vec3 vV; varying float vH; void main(){ vec4 p = modelViewMatrix * vec4(position, 1.0); vN = normalMatrix * normal; vV = -p.xyz; vH = uv.y; gl_Position = projectionMatrix * p; }',
      fragmentShader: 'varying vec3 vN; varying vec3 vV; varying float vH; void main(){ float f = abs(dot(normalize(vN), normalize(vV))); float a = pow(f, 2.2) * mix(1.0, 0.0, smoothstep(0.0, 1.0, vH)); gl_FragColor = vec4(vec3(1.0, 0.62, 0.3) * 0.11, a); }'}));
  lampCone.castShadow = false; lampCone.receiveShadow = false; lampCone.renderOrder = 5; LAMP.add(lampCone);}

// ---------- Requisiten ----------
{// Tasse mit Untertasse, rechts vorn
  const c = grp(scene, 0.305, 0, 0.385);
  lathe(c, [[0, 0.0045], [0.026, 0.0045], [0.03, 0.003], [0.034, 0.0022], [0.05, 0.0056], [0.066, 0.0105], [0.0685, 0.012], [0.066, 0.0128], [0.05, 0.008], [0.036, 0.0052], [0.03, 0.0062], [0, 0.0062]], M.porcelain, 64);
  lathe(c, [[0.0685, 0.012], [0.0691, 0.0124], [0.0685, 0.0128]], M.gold, 64);
  const cup = [[0, 0.0075], [0.02, 0.0075], [0.0225, 0.0062], [0.025, 0.0075], [0.032, 0.02], [0.0365, 0.04], [0.0385, 0.058], [0.0372, 0.0586], [0.0352, 0.04], [0.0305, 0.021], [0.024, 0.0105], [0, 0.0098]];
  lathe(c, cup, M.porcelain, 64);
  lathe(c, [[0.0385, 0.058], [0.0389, 0.0585], [0.038, 0.059], [0.0372, 0.0586]], M.gold, 64);
  add(c, new THREE.CircleGeometry(0.0362, 48), phys('#2a1508', {roughness: 0.08, clearcoat: 1}), 0, 0.051, 0, false).rotation.x = -PI / 2;                  // Kaffee
  const hd = add(c, new THREE.TorusGeometry(0.0145, 0.0034, 12, 32, PI * 1.15), M.porcelain, 0.0355, 0.036, 0); hd.rotation.z = -PI * 0.575; c.rotation.y = -0.6;
  const sp = grp(c, -0.045, 0.0122, 0.03); sp.rotation.y = 0.9;                                                                                            // Löffel auf der Untertasse
  const bowl = add(sp, new THREE.SphereGeometry(0.009, 20, 12), M.steel, 0, 0.001, 0); bowl.scale.set(1.5, 0.28, 1); add(sp, rbox(0.06, 0.0014, 0.0034, 0.0006), M.steel, 0.04, 0.0012, 0);}
{// Brille auf dem aufgeschlagenen Deckel
  const b = grp(OPEN, -0.004 - FW / 2 + 0.012, CT + 0.0008, 0.085); b.rotation.y = 0.42;
  const fr = phys('#20140c', {roughness: 0.25, clearcoat: 0.8}), lens = phys('#dfeaf0', {roughness: 0.03, transparent: true, opacity: 0.22, clearcoat: 1, depthWrite: false});
  const top = grp(b, 0, 0.0075, 0); top.rotation.x = -PI / 2 + 0.1;
  for (const s of [-1, 1]) {const rim = add(top, new THREE.TorusGeometry(0.0225, 0.0016, 12, 48), fr, s * 0.0325, 0, 0); rim.scale.y = 0.84; const l = add(top, new THREE.CircleGeometry(0.0222, 40), lens, s * 0.0325, 0, 0, false); l.scale.y = 0.84;
    add(top, rbox(0.0045, 0.006, 0.003, 0.001), fr, s * 0.0572, 0.004, -0.0008);
    const t = add(b, rbox(0.118, 0.0024, 0.0028, 0.001), fr, s * 0.004, 0.0014 + (s > 0 ? 0.0026 : 0), 0.016 + s * 0.004); t.rotation.y = s * 0.09;}   // eingeklappte Bügel
  add(top, new THREE.TorusGeometry(0.0085, 0.0014, 10, 20, PI), fr, 0, 0.004, 0);}
{// Namensschild-Aufsteller „Bundeskanzleramt“
  const n = grp(scene, 0.175, 0, -0.62); n.rotation.y = -0.1;
  const pr = new THREE.Shape([new THREE.Vector2(-0.03, 0), new THREE.Vector2(0.03, 0), new THREE.Vector2(0.006, 0.06), new THREE.Vector2(-0.004, 0.06)]);
  const pg = new THREE.ExtrudeGeometry(pr, {depth: 0.27, bevelEnabled: true, bevelThickness: 0.0015, bevelSize: 0.0015, bevelSegments: 2}); pg.translate(0, 0, -0.135); pg.rotateY(PI / 2);
  add(n, pg, phys('#2a170c', {roughness: 0.35, clearcoat: 0.5}), 0, 0, 0);
  const pt = tex(2048, 400, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#e3c27a'); gr.addColorStop(0.5, '#cfa957'); gr.addColorStop(1, '#b98f3f'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const R = rng(3); for (let i = 0; i < 900; i++) {g.fillStyle = `rgba(${R() < 0.5 ? '255,240,200' : '90,60,10'},${0.03 + R() * 0.05})`; g.fillRect(0, R() * h, w, 1 + R() * 2);}
    g.strokeStyle = 'rgba(60,38,8,0.75)'; g.lineWidth = 6; g.strokeRect(26, 26, w - 52, h - 52);
    g.fillStyle = '#2a1a06'; g.textAlign = 'center'; g.textBaseline = 'middle'; if ('letterSpacing' in g) g.letterSpacing = '14px'; let fs = 200; g.font = `700 ${fs}px "Inter Tight"`; while (g.measureText('BUNDESKANZLERAMT').width > w - 150) {fs -= 4; g.font = `700 ${fs}px "Inter Tight"`;}
    g.fillText('BUNDESKANZLERAMT', w / 2 + 7, h / 2 + 8);});
  const a = Math.atan2(0.024, 0.06), pl = add(n, new THREE.PlaneGeometry(0.25, 0.25 * 400 / 2048), phys('#ffffff', {map: pt, metalness: 0.75, roughness: 0.34}), 0, 0.03, 0.018 + 0.0019, false); pl.rotation.x = -a;}
let secHand;
{// kleine Tischuhr aus Messing
  const c = grp(scene, -0.03, 0, -0.6); c.rotation.y = 0.12;
  add(c, rbox(0.07, 0.008, 0.034, 0.002), M.brass, 0, 0.004, 0); const body = grp(c, 0, 0.048, 0); body.rotation.x = -0.12;
  add(body, new THREE.CylinderGeometry(0.041, 0.041, 0.028, 64), M.brass, 0, 0, 0).rotation.x = PI / 2;
  add(body, new THREE.TorusGeometry(0.039, 0.0032, 12, 64), M.gold, 0, 0, 0.014);
  const ft = tex(512, 512, (g, w, h) => {g.fillStyle = '#f5efdf'; g.fillRect(0, 0, w, h); g.translate(w / 2, h / 2); for (let i = 0; i < 60; i++) {g.save(); g.rotate(i * PI / 30); g.fillStyle = '#1d1a16'; i % 5 ? g.fillRect(-1.5, -232, 3, 14) : g.fillRect(-5, -236, 10, 44); g.restore();}});
  add(body, new THREE.CircleGeometry(0.0368, 48), std('#ffffff', {map: ft, roughness: 0.5}), 0, 0, 0.0142, false);
  const hand = (len, wd, ang, m, z) => {const g = grp(body, 0, 0, z); g.rotation.z = -ang; add(g, rbox(wd, len, 0.0006, 0.0002), m, 0, len / 2 - 0.004, 0, false); return g;};
  const hm = std('#17140f', {roughness: 0.4}); hand(0.021, 0.0026, (7 + 12 / 60) / 12 * PI * 2, hm, 0.0148); hand(0.031, 0.0019, 12 / 60 * PI * 2, hm, 0.0154); secHand = hand(0.033, 0.0007, 0, std(RED, {roughness: 0.4}), 0.016);
  add(body, new THREE.CylinderGeometry(0.0022, 0.0022, 0.003, 12), M.gold, 0, 0, 0.0158).rotation.x = PI / 2;
  const gl = add(body, new THREE.CircleGeometry(0.0375, 48), phys('#ffffff', {roughness: 0.03, transparent: true, opacity: 0.12, clearcoat: 1, depthWrite: false}), 0, 0, 0.0175, false);}
{// Stempel mit Holzgriff auf dem Stempelkissen
  const s = grp(scene, 0.345, 0, -0.565); s.rotation.y = -0.25;
  add(s, rbox(0.118, 0.012, 0.078, 0.004), phys('#15171a', {roughness: 0.3, metalness: 0.6}), 0, 0.006, 0);
  add(s, rbox(0.104, 0.002, 0.064, 0.0008), std('#17233f', {roughness: 0.95}), 0, 0.0128, 0, false);
  const lid = add(s, rbox(0.118, 0.006, 0.078, 0.003), phys('#15171a', {roughness: 0.3, metalness: 0.6}), 0, 0.042, -0.0465); lid.rotation.x = PI / 2 - 0.25;
  const st = grp(s, 0.012, 0.0138, 0.004); st.rotation.y = 0.3; const wood = phys('#b98a52', {roughness: 0.4, clearcoat: 0.4});
  add(st, rbox(0.056, 0.004, 0.022, 0.001), std('#3a1c1a', {roughness: 0.9}), 0, 0.002, 0); add(st, rbox(0.06, 0.012, 0.026, 0.002), wood, 0, 0.01, 0);
  lathe(st, [[0, 0.016], [0.009, 0.016], [0.0075, 0.024], [0.0065, 0.034], [0.0085, 0.044], [0.0125, 0.056], [0.0135, 0.066], [0.011, 0.075], [0.006, 0.0795], [0, 0.0805]], wood, 32);}
{// kleiner Stapel Papier mit Büroklammer, hinten links
  const p = grp(scene, -0.185, 0, -0.615); p.rotation.y = -0.16; const PW = 0.148, PD = 0.21;
  const nt = tex(740, 1050, (g, w, h) => {const R = rng(8); g.fillStyle = '#f6f0e2'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2b2f'; g.fillRect(70, 96, 300, 16); g.fillStyle = '#aaa398';
    for (let i = 0; i < 22; i++) {if (i % 6 === 5) continue; g.fillRect(70, 170 + i * 36, (w - 140) * (i % 6 === 4 ? 0.4 + R() * 0.3 : 0.94 + R() * 0.06), 7);}});
  for (let i = 0; i < 5; i++) {const sh = add(p, slab(PW, PD, 0.0011, 0.001), i === 4 ? [std('#ffffff', {map: nt, roughness: 0.9}), M.pages] : M.cream, (i % 2 ? 0.002 : -0.0015), i * 0.0012, i * 0.0012); sh.rotation.y = [0.0, 0.02, -0.012, 0.008, 0][i];}
  const pts = [[1.5, 8], [1.5, 24], [2.4, 26.6], [4.5, 27.6], [6.6, 26.6], [7.5, 24], [7.5, 3.5], [6.6, 1], [3.75, 0], [0.9, 1], [0, 3.5], [0, 20], [0.9, 22.3], [3, 23.2], [5.1, 22.3], [6, 20], [6, 7]].map(q => V3((q[0] - 3.75) * 0.0011, 0, (q[1] - 27.6) * 0.0011));
  const cl = add(p, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.3), 120, 0.00045, 8), M.steel, -PW / 2 + 0.022, 0.0064, -PD / 2 + 0.0165); cl.rotation.y = 0.12;}

// ---------- Raum: Wand mit hohem Fenster links, draußen Morgenhimmel und eine Glaskuppel ----------
{const sky = tex(32, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#a9c6e6'); gr.addColorStop(0.38, '#d6e3ee'); gr.addColorStop(0.5, '#fbeed6'); gr.addColorStop(0.56, '#e7dcc8'); gr.addColorStop(1, '#bdb6a8'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  sky.mapping = THREE.EquirectangularReflectionMapping; scene.background = sky; scene.backgroundIntensity = 3.4;
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
  const WZ = -1.85, X0 = -1.62, X1 = -0.2, Y0 = -0.47, Y1 = 2.6, FLOOR = -0.76;
  const wall = std('#a89c8a', {roughness: 0.95}), trim = std('#e8e2d6', {roughness: 0.6}), frame = std('#6a6258', {roughness: 0.6}), dark = std('#3b2a1c', {roughness: 0.6});   // Rahmen im Gegenlicht dunkel
  const box = (x0, x1, y0, y1, z, d, m) => add(scene, new THREE.BoxGeometry(x1 - x0, y1 - y0, d), m, (x0 + x1) / 2, (y0 + y1) / 2, z);
  box(-6, X0, FLOOR, 3.2, WZ, 0.24, wall); box(X1, 6, FLOOR, 3.2, WZ, 0.24, wall); box(X0, X1, FLOOR, Y0, WZ, 0.24, wall); box(X0, X1, Y1, 3.2, WZ, 0.24, wall);
  box(-6, 6, FLOOR, FLOOR + 0.12, WZ + 0.13, 0.03, trim); box(X1 + 0.14, 6, FLOOR + 0.12, 0.12, WZ + 0.125, 0.015, std('#8f8473', {roughness: 0.9}));
  box(X0 - 0.07, X0 + 0.004, Y0, Y1, WZ + 0.1, 0.1, frame); box(X1 - 0.004, X1 + 0.07, Y0, Y1, WZ + 0.1, 0.1, frame); box(X0 - 0.1, X1 + 0.1, Y0 - 0.05, Y0 + 0.006, WZ + 0.14, 0.2, dark);   // stehen etwas über, damit nichts deckungsgleich auf der Laibung liegt
  for (const x of [lerp(X0, X1, 1 / 3), lerp(X0, X1, 2 / 3)]) box(x - 0.022, x + 0.022, Y0, Y1, WZ, 0.06, frame);
  for (let y = Y0 + 0.62; y < Y1; y += 0.62) box(X0, X1, y - 0.018, y + 0.018, WZ, 0.05, frame);
  const fl = add(scene, new THREE.PlaneGeometry(14, 6), std('#3a2a1e', {roughness: 0.5}), 0, FLOOR, WZ + 3, false); fl.rotation.x = -PI / 2;
  // schwerer Vorhang rechts neben dem Fenster
  const cur = surf(60, 2, (u, v) => [X1 + 0.02 + u * 0.5, lerp(FLOOR + 0.02, 3.0, v), WZ + 0.2 + 0.035 * Math.sin(u * 34) + 0.012 * Math.sin(u * 71 + 1)]);
  add(scene, cur, std('#56614f', {roughness: 0.95, side: THREE.DoubleSide}), 0, 0, 0);
  // draußen: Dächer und eine Glaskuppel als Silhouette im Dunst
  const haze = new THREE.MeshBasicMaterial({color: '#4d6078'}), haze2 = new THREE.MeshBasicMaterial({color: '#5a6d86'}), hazeG = new THREE.MeshBasicMaterial({color: '#6f87a2'});
  const O = grp(scene, -7.9, -3.75, -43.3); O.scale.setScalar(0.55);
  add(O, new THREE.BoxGeometry(26, 5, 10), haze, 0, -2.5, 0, false); for (const s of [-1, 1]) add(O, new THREE.BoxGeometry(4.2, 7.4, 4.2), haze, s * 11, -1.3, 2.5, false);
  add(O, new THREE.CylinderGeometry(2.75, 2.75, 0.5, 40), haze2, 0, 0.25, 0, false);
  const dm = add(O, new THREE.SphereGeometry(2.6, 40, 20, 0, PI * 2, 0, PI / 2), hazeG, 0, 0.5, 0, false); dm.scale.y = 1.12;
  for (let i = 0; i < 12; i++) {const r = add(O, new THREE.TorusGeometry(2.62, 0.035, 5, 40, PI), haze, 0, 0.5, 0, false); r.scale.y = 1.12; r.rotation.y = i * PI / 12;}
  add(O, new THREE.CylinderGeometry(0.5, 0.5, 0.35, 16), haze, 0, 0.5 + 2.6 * 1.12 + 0.1, 0, false);
  {// zweite, kleinere Glaskuppel tief unten im Hof: Sie erscheint erst im Schlussbild, wenn die Kamera steil über die Fensterbank nach draußen schaut
    const O2 = grp(scene, -4.82, -20.38, -32.7); O2.scale.setScalar(0.5); const hz = new THREE.MeshBasicMaterial({color: '#6c8098'}), hzG = new THREE.MeshBasicMaterial({color: '#8a9db2'});
    add(O2, new THREE.CylinderGeometry(2.75, 2.75, 9, 40), hz, 0, -4.5, 0, false); add(O2, new THREE.CylinderGeometry(2.9, 2.9, 0.5, 40), hz, 0, 0.25, 0, false);
    const d2 = add(O2, new THREE.SphereGeometry(2.6, 40, 20, 0, PI * 2, 0, PI / 2), hzG, 0, 0.5, 0, false); d2.scale.y = 1.12;
    for (let i = 0; i < 8; i++) {const r = add(O2, new THREE.TorusGeometry(2.62, 0.045, 5, 40, PI), hz, 0, 0.5, 0, false); r.scale.y = 1.12; r.rotation.y = i * PI / 8;}
    add(O2, new THREE.CylinderGeometry(0.5, 0.5, 0.35, 16), hz, 0, 0.5 + 2.6 * 1.12 + 0.1, 0, false);}
  for (let i = 0; i < 9; i++) add(scene, new THREE.BoxGeometry(5 + (i * 37 % 7), 4 + (i * 13 % 5), 6), i % 2 ? haze2 : haze, -34 + i * 7.5, -12 - (i % 3), -60 - (i % 4) * 5, false);}

// ---------- Licht ----------
scene.add(new THREE.HemisphereLight('#ffe9cf', '#2a1c12', 0.28));
const key = new THREE.SpotLight('#ffe3bd', 72, 12, 0.3, 0.6, 1.7); key.position.set(-3.0, 2.35, -1.25); key.target.position.set(-0.02, 0, 0.02);
key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.00012; key.shadow.normalBias = 0.0018; key.shadow.radius = 5; key.shadow.blurSamples = 16; key.shadow.camera.near = 2; key.shadow.camera.far = 8; scene.add(key, key.target);
// Fensterkreuz: Die Sprossen werden als Streifen auf der Tischebene festgelegt und durch die Lichtkamera in die Lichtmaske projiziert, so liegen ihre Schatten genau dort,
// wo sie sollen: zwei Bahnen quer hinter den Stapeln und vor der aufgeschlagenen Mappe, eine Bahn längs links neben der Mappe. Unterschrift und Etiketten bleiben im Licht.
key.updateMatrixWorld(); key.target.updateMatrixWorld(); key.shadow.updateMatrices(key);
const BARS = {along: [-1.37, -0.46, 0.475, 1.39], across: [-1.3, -0.365, 0.6]};   // z bei x = 0 (Bahnen in Lichtrichtung) und x bei z = 0 (Bahnen quer dazu)
const cookie = tex(1024, 1024, (g, w, h) => {const P = (x, z) => {const v = V3(x, 0, z).project(key.shadow.camera); return [(v.x * 0.5 + 0.5) * w, (0.5 - v.y * 0.5) * h];};
  const d1 = [0.921, 0.39], d2 = [-0.39, 0.921];
  const bar = (px, pz, d, n, wd, len) => {g.beginPath(); [[-len, -wd / 2], [len, -wd / 2], [len, wd / 2], [-len, wd / 2]].forEach(([l, o], i) => {const q = P(px + d[0] * l + n[0] * o, pz + d[1] * l + n[1] * o); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]);}); g.closePath(); g.fill();};
  g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.filter = 'blur(3px)'; g.fillStyle = '#56524d';
  for (const z of BARS.along) bar(0, z, d1, d2, 0.052, 1.7); for (const x of BARS.across) bar(x, 0, d2, d1, 0.072, 1.7);
  g.filter = 'none';});
key.map = cookie;
const fill = new THREE.DirectionalLight('#cfdcf2', 0.42); fill.position.set(1.6, 2.2, 2.6); scene.add(fill);
const rim = new THREE.DirectionalLight('#ffeed8', 0.45); rim.position.set(-1.2, 1.2, -3); scene.add(rim);

// ---------- Kamera: von der Federspitze zurück auf den ganzen Tisch ----------
SHEET.updateWorldMatrix(true, false);
const sigW = p => SHEET.localToWorld(SIG.at(p).setY(SHT + 0.0003));
const prog = t => 0.1 + 0.9 * (1 - Math.pow(1 - seg(t, 0, 3.55), 1.7));
const P0 = sigW(prog(0)), PM = sigW(0.5);
const K = (t, tg, az, el, d, fov = 30, ap = 0) => ({t, tg, az, el, d, fov, ap});
const KEYS = [K(0, P0.clone().add(V3(0.012, 0.011, -0.004)), 9, 17, 0.36, 30, 0.05), K(1.3, PM.clone().add(V3(0.012, 0.02, -0.03)), 9, 22, 0.66, 30, 0.02),
  K(2.4, V3(-0.022, 0.004, -0.02), 5, 43, 2.96, 30, 0.0014), K(4.0, V3(-0.024, 0.0, -0.04), 4, 45, 3.06, 30, 0.0011)];
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
function camAt(t) {const ts = KEYS.map(k => k.t), f = g => mono(ts, KEYS.map(g), t);
  const k = {tg: V3(f(k => k.tg.x), f(k => k.tg.y), f(k => k.tg.z)), az: f(k => k.az), el: f(k => k.el), d: Math.exp(f(k => Math.log(k.d))), fov: f(k => k.fov), ap: Math.exp(f(k => Math.log(k.ap)))};
  const A = k.az * PI / 180, E = k.el * PI / 180;
  cam.position.copy(k.tg).add(V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)).multiplyScalar(k.d)); cam.fov = k.fov;
  cam.near = clamp(0.1 * k.d, 0.02, 0.4); cam.far = 400; cam.updateProjectionMatrix(); cam.lookAt(k.tg); cam.updateMatrixWorld(); return k;}

// ---------- Nachbearbeitung ----------
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType})); composer.setPixelRatio(1); composer.setSize(W, H);
const ao = new N8AOPass(scene, cam, W, H); ao.beautyRenderTarget.samples = 4;
Object.assign(ao.configuration, {aoRadius: 0.035, distanceFalloff: 1, intensity: 2.6, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, gammaCorrection: false, color: new THREE.Color('#1a0d05')});
{const r0 = ao.render.bind(ao); ao.render = (...a) => {const pn = performance.now; performance.now = () => 1000; try {r0(...a);} finally {performance.now = pn;}};}   // festes Rauschmuster: das Bild hängt nur von f ab
composer.addPass(ao);
const bokeh = new BokehPass(scene, cam, {focus: 1, aperture: 0, maxblur: 0.013}); composer.addPass(bokeh);
{const r0 = bokeh.render.bind(bokeh); bokeh.render = (...a) => {const bg = scene.background; scene.background = null; lampCone.visible = false; r0(...a); lampCone.visible = true; scene.background = bg;};}   // der Lichtschein hat keine Tiefe
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.22, 0.6, 4.2));
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.07 + 0.5 - 0.008, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.08); x *= vec3(1.02, 1.0, 0.965); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }'}));
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.92; vg.uniforms.darkness.value = 0.82; composer.addPass(vg);}

// ---------- Overlay ----------
$('title').innerHTML = 'Was wäre, wenn die<br>Grünen allein regieren?';
$('sub').textContent = 'Stell dir vor, die Grünen regieren ab morgen allein.';
$('shade').style.background = 'linear-gradient(to bottom,rgba(6,7,14,.3) 0,rgba(6,7,14,.34) 170px,rgba(6,7,14,.44) 250px,rgba(6,7,14,.26) 430px,rgba(6,7,14,0) 600px),linear-gradient(to top,rgba(6,7,14,.95) 0,rgba(6,7,14,.86) 330px,rgba(6,7,14,.55) 470px,rgba(6,7,14,0) 600px)';
$('src').textContent = 'Quelle: Bundestagswahlprogramm Bündnis 90/Die Grünen 2025 · Modell vereinfacht';

// ---------- Zeit ----------
function setT(t) {t = clamp(t, 0, 4);
  const p = prog(t), tip = sigW(p), v = SIG.dir(p).applyQuaternion(SHEET.getWorldQuaternion(new THREE.Quaternion())), sp = 1 - seg(t, 3.0, 3.55);
  drawInk(p);
  posePen(tip, PEN_AXIS.clone().add(V3(v.x, 0, v.z).multiplyScalar(0.07 * sp)).add(V3(0, 0.02 * Math.sin(t * 2.1), 0)));
  secHand.rotation.z = -(38 + Math.floor(t)) / 60 * PI * 2;
  const k = camAt(t);
  bokeh.uniforms.focus.value = cam.position.distanceTo(tip.clone().lerp(k.tg, seg(t, 1.2, 3.2))); bokeh.uniforms.aperture.value = k.ap; bokeh.uniforms.maxblur.value = lerp(0.013, 0.0075, seg(t, 1.3, 2.4));   // im Schlussbild bleibt die Kuppel draußen erkennbar
  if (Q.has('top')) {cam.position.set(0, 4.6, 0.3); cam.fov = 30; cam.near = 0.5; cam.updateProjectionMatrix(); cam.lookAt(0, 0, -0.1); cam.updateMatrixWorld(); bokeh.uniforms.aperture.value = 0;}}   // nur zur Kontrolle des Lichts
window.TOTAL = 120;
window.renderFrame = f => {setT(f / 30); composer.render();};
window.DBG = {renderer, scene, cam, THREE, setT, KEYS, key, composer};
setT(Q.has('t') ? +Q.get('t') : 4); composer.render();
window.ready = true;
