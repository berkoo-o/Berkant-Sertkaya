// „Was wäre, wenn die Grünen allein regieren würden?“ – Szene „Modellland“ für das ganze Video (20.12.2026).
// Aufbau: vier Schichtholzplatten in einer Reihe (x von links nach rechts):
//   P  Plenarsaal (630 Sitzstifte, 110 grün, rote Schnur an der Schwelle 316)
//   L  Landschaft aus dem Stiltest s1.js (Autobahn mit Klapptafel „130“, Zug, Windräder, Kraftwerk, Solarfeld, Dorf), dazu Betrieb, Bahnhof und Schilder
//   R1 drei Gebäude mit Absperrband und Siegel, Bundesrat mit 69 Stiften in 16 Gruppen
//   R2 Autowerk im Ring aus 27 Stiften, Reliefkarte der 16 Länder, zwei Sitzblöcke
// create({renderer, W, H}) → {render(t)}; t = Sprechzeit in Sekunden. Der ganze Zustand hängt nur von t ab.
// Die Landschaft (Abschnitte „Maße“ bis „Modellbäume“) ist aus s1.js übernommen; s1.js selbst bleibt unverändert.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';

// Zeitpunkte der sichtbaren Ereignisse (Sprechzeit in s); dieselben Werte stehen in gruene/events.json für das Tonskript.
export const EVENTS = {tafel: 2.9, rueckfahrt: 3.2, n110: 16.3, n316: 20.7, programm: 30.4, lohn: 31.3, kohle: 34.2, ticket: 37.1, haken1: 41.4, haken2: 43.1, umstritten: 48.9,
  siegel1: 58.55, siegel2: 59.85, siegel3: 66.45, n31: 74.4, eu: 77.3, bw_fahrt: 79.45, bw: 80.6, totale: 89.05};
const E = EVENTS;

export async function create({renderer, W = 1080, H = 1920}) {
const PI = Math.PI, RED = '#E01E2B', GREEN = '#1E9E46', INK = '#1d1d1b';
const Q = new URLSearchParams(location.search);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));
const setRenderer = () => {renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = true; renderer.autoClear = true;};
setRenderer();
// N8AO: video.html kennt in seiner Importmap weder "n8ao" noch dessen Abhängigkeiten. Wenn der direkte Import scheitert, wird die Datei geladen und mit aufgelösten Pfaden als Modul eingebunden.
const {N8AOPass} = await import('n8ao').catch(async () => {const nm = new URL('../../node_modules/', import.meta.url).href; let src = await (await fetch(nm + 'n8ao/dist/N8AO.js')).text();
  src = src.replace('from "three/examples/jsm/postprocessing/Pass.js"', 'from "three/addons/postprocessing/Pass.js"').replace('from "postprocessing"', 'from "' + nm + 'postprocessing/build/index.js"').replace(/\/\/# sourceMappingURL=.*/, '');
  const url = URL.createObjectURL(new Blob([src], {type: 'text/javascript'})); try {return await import(url);} finally {URL.revokeObjectURL(url);}});
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(28, W / H, 1, 1500);

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d', {willReadFrequently: true}), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.01, s = 2) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.85, metalness: 0, ...o});
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, smooth = x => x * x * (3 - 2 * x);
const $ = id => document.getElementById(id);
const rng = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
const paint = (geo, hex) => {const c = new THREE.Color(hex), n = geo.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) {a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b;} geo.setAttribute('color', new THREE.BufferAttribute(a, 3)); return geo;};
const moved = (geo, x, y, z) => {geo.translate(x, y, z); return geo;};
const merge = list => mergeGeometries(list.map(g => g.index ? g.toNonIndexed() : g), false);
const inst = (par, geo, mat, list, cast = true) => {const m = new THREE.InstancedMesh(geo, mat, list.length), d = new THREE.Object3D();   // list: {p:[x,y,z], r:[rx,ry,rz], s:[sx,sy,sz], c}
  list.forEach((o, i) => {d.position.set(...o.p); d.rotation.set(...(o.r || [0, 0, 0])); const s = o.s || [1, 1, 1]; d.scale.set(...(typeof s === 'number' ? [s, s, s] : s)); d.updateMatrix(); m.setMatrixAt(i, d.matrix); if (o.c) m.setColorAt(i, new THREE.Color(o.c));});
  m.castShadow = cast; m.receiveShadow = true; m.frustumCulled = false; par.add(m); return m;};

// ---------- Maße und Koordinaten ----------
// Welt: x nach rechts, z nach vorn (zur Kamera), y nach oben. Die Landschaftsplatte reicht von −BX…BX und −BZ…BZ, Oberkante bei y = G.
// Autobahn-Koordinaten (a, b): b läuft die Autobahn entlang (auf die Kamera zu), a quer dazu (von der Kamera aus nach rechts).
const BX = 7.5, BZ = 6, G = 0.12;
const HA = -40 * PI / 180, hx = Math.sin(HA), hz = Math.cos(HA), C0 = -0.5, C1 = 1.0;
const Wp = (a, b) => [C0 + b * hx + a * hz, C1 + b * hz - a * hx];
const Lp = (x, z) => {const dx = x - C0, dz = z - C1; return [dx * hz - dz * hx, dx * hx + dz * hz];};
const W3 = (a, y, b) => {const p = Wp(a, b); return V3(p[0], y, p[1]);};
function lineRange(a, m = 0) {let lo = -1e9, hi = 1e9;   // Bereich von b, in dem die Linie a = const auf der Platte liegt
  for (const [p, d, B] of [[C0 + a * hz, hx, BX - m], [C1 - a * hx, hz, BZ - m]]) {const t1 = (-B - p) / d, t2 = (B - p) / d; lo = Math.max(lo, Math.min(t1, t2)); hi = Math.min(hi, Math.max(t1, t2));}
  return [lo, hi];}
function clip(poly, X = BX, Z = BZ) {   // Sutherland–Hodgman gegen das Rechteck der Platte
  const planes = [[1, 0, X], [-1, 0, X], [0, 1, Z], [0, -1, Z]]; let out = poly;
  for (const [nx, nz, d] of planes) {const inp = out; out = []; if (!inp.length) break;
    for (let i = 0; i < inp.length; i++) {const a = inp[i], b = inp[(i + 1) % inp.length], da = d - (a[0] * nx + a[1] * nz), db = d - (b[0] * nx + b[1] * nz);
      if (da >= 0) out.push(a); if ((da >= 0) !== (db >= 0)) {const u = da / (da - db); out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]);}}}
  return out;}
const rectL = (a0, a1, b0, b1) => clip([Wp(a0, b0), Wp(a1, b0), Wp(a1, b1), Wp(a0, b1)]);
const area = p => {let s = 0; for (let i = 0; i < p.length; i++) {const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1];} return Math.abs(s) / 2;};
function slab(poly, y0, y1, uv = (x, z) => [x, z]) {   // Platte mit senkrechten Kanten über einem (sternförmigen) Grundriss
  const n = poly.length; let cx = 0, cz = 0; for (const p of poly) {cx += p[0]; cz += p[1];} cx /= n; cz /= n;
  const P = [], N = [], U = [], v = (x, y, z, nx, ny, nz) => {P.push(x, y, z); N.push(nx, ny, nz); const q = uv(x, z); U.push(q[0], q[1]);};
  for (let i = 0; i < n; i++) {let a = poly[i], b = poly[(i + 1) % n];
    if ((a[1] - cz) * (b[0] - cx) - (a[0] - cx) * (b[1] - cz) < 0) [a, b] = [b, a];
    v(cx, y1, cz, 0, 1, 0); v(a[0], y1, a[1], 0, 1, 0); v(b[0], y1, b[1], 0, 1, 0);
    a = poly[i]; b = poly[(i + 1) % n]; let nx = b[1] - a[1], nz = -(b[0] - a[0]); const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l;
    if (nx * ((a[0] + b[0]) / 2 - cx) + nz * ((a[1] + b[1]) / 2 - cz) < 0) {nx = -nx; nz = -nz;}
    const flip = -(b[1] - a[1]) * nx + (b[0] - a[0]) * nz < 0;
    for (const [p, y] of flip ? [[a, y0], [b, y1], [b, y0], [a, y0], [a, y1], [b, y1]] : [[a, y0], [b, y0], [b, y1], [a, y0], [b, y1], [a, y1]]) v(p[0], y, p[1], nx, 0, nz);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); return g;}
const uvL = (fa, fb = fa) => (x, z) => {const q = Lp(x, z); return [q[0] * fa, q[1] * fb];};

// ---------- Materialien ----------
const M = {
  card: std('#f4f0e7', {roughness: 0.92}), card2: std('#ebe5d8', {roughness: 0.92}), gips: std('#f7f5f0', {roughness: 0.8}),
  sand: std('#e3dac8', {roughness: 0.9}), wood: std('#dcc59c', {roughness: 0.7}), grey: std('#c8c3b9', {roughness: 0.7}), steel: std('#bdbab3', {roughness: 0.45, metalness: 0.35}),
  dark: std('#55534f', {roughness: 0.7}), glass: std('#4b525b', {roughness: 0.25, metalness: 0.2}), green: std(GREEN, {roughness: 0.55}), greenL: std('#35b35c', {roughness: 0.5}),
  white: std('#fbfaf6', {roughness: 0.6}), tyre: std('#3b3a39', {roughness: 0.8})};

// ---------- Texturen ----------
const R0 = rng(11);
const plyT = tex(512, 256, (g, w, h) => {const n = 9, bh = h / n;   // Schichtholz-Kante: helle und dunkle Furnierlagen
  for (let i = 0; i < n; i++) {g.fillStyle = i % 2 ? '#b8935f' : '#e2c999'; g.fillRect(0, i * bh, w, bh + 1);
    for (let k = 0; k < 220; k++) {g.fillStyle = `rgba(${i % 2 ? '90,60,30' : '150,110,60'},${0.05 + R0() * 0.1})`; g.fillRect(R0() * w, i * bh + R0() * bh, 6 + R0() * 40, 1);}}
  g.fillStyle = 'rgba(70,45,20,0.25)'; for (let i = 1; i < n; i++) g.fillRect(0, i * bh - 1, w, 1.5);});
plyT.wrapS = THREE.RepeatWrapping;
const veneerT = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#e4cfa6'; g.fillRect(0, 0, w, h);   // Deckfurnier mit feiner Maserung
  for (let k = 0; k < 900; k++) {const y = R0() * h, a = 0.03 + R0() * 0.07; g.strokeStyle = R0() < 0.5 ? `rgba(150,110,60,${a})` : `rgba(255,240,205,${a})`; g.lineWidth = 0.6 + R0() * 1.6;
    g.beginPath(); g.moveTo(0, y); const d = (R0() - 0.5) * 16; g.bezierCurveTo(w * 0.3, y + d, w * 0.6, y - d, w, y + (R0() - 0.5) * 10); g.stroke();}});
veneerT.wrapS = veneerT.wrapT = THREE.RepeatWrapping; veneerT.repeat.set(3, 3);
const roadT = tex(1024, 512, (g, w, h) => {const X = a => (a + 1.08) / 2.16 * w;   // Fahrbahn quer: a = −1,08…1,08; längs: 0,9 Einheiten je Wiederholung
  g.fillStyle = '#bdb7ab'; g.fillRect(0, 0, w, h); g.fillStyle = '#8d8a84'; g.fillRect(X(-0.9), 0, X(-0.1) - X(-0.9), h); g.fillRect(X(0.1), 0, X(0.9) - X(0.1), h);
  for (let k = 0; k < 5000; k++) {g.fillStyle = R0() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(60,55,50,0.05)'; g.fillRect(R0() * w, R0() * h, 2, 2);}
  g.fillStyle = '#fbfaf5'; for (const a of [-0.885, -0.115, 0.115, 0.885]) g.fillRect(X(a) - 5, 0, 10, h);   // Randlinien durchgezogen
  for (const a of [-0.628, -0.372, 0.372, 0.628]) g.fillRect(X(a) - 4, h * 0.08, 8, h * 0.36);});               // Leitlinien gestrichelt
roadT.wrapT = THREE.RepeatWrapping;
const furrowT = tex(256, 256, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) {const gr = g.createLinearGradient(0, i * 16, 0, i * 16 + 16);
  gr.addColorStop(0, 'rgba(60,50,30,0)'); gr.addColorStop(0.5, 'rgba(60,50,30,0.3)'); gr.addColorStop(1, 'rgba(60,50,30,0)'); g.fillStyle = gr; g.fillRect(0, i * 16, w, 16);}});
furrowT.wrapS = furrowT.wrapT = THREE.RepeatWrapping;
const railT = tex(128, 128, (g, w, h) => {g.fillStyle = '#b9b2a4'; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) {g.fillStyle = R0() < 0.5 ? 'rgba(255,255,255,0.25)' : 'rgba(90,80,65,0.18)'; g.fillRect(R0() * w, R0() * h, 2, 2);}
  g.fillStyle = '#877f71'; for (let i = 0; i < 2; i++) g.fillRect(w * 0.14, h * (0.12 + i * 0.5), w * 0.72, h * 0.2);});   // Schwellen
railT.wrapT = THREE.RepeatWrapping;
const wallT = tex(256, 128, (g, w, h) => {g.fillStyle = '#f6f3ec'; g.fillRect(0, 0, w, h); g.fillStyle = '#b9b2a4'; for (let i = 0; i < 3; i++) g.fillRect(30 + i * 76, 34, 44, 54); g.fillStyle = '#f6f3ec'; for (let i = 0; i < 3; i++) {g.fillRect(30 + i * 76 + 20, 34, 4, 54); g.fillRect(30 + i * 76, 58, 44, 4);}});
const pvT = tex(512, 128, (g, w, h) => {g.fillStyle = '#1c9a43'; g.fillRect(0, 0, w, h); g.strokeStyle = '#7fd69a'; g.lineWidth = 3; for (let i = 0; i <= 12; i++) {g.beginPath(); g.moveTo(i * w / 12, 0); g.lineTo(i * w / 12, h); g.stroke();}
  g.lineWidth = 2; g.strokeStyle = '#48b86a'; g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); g.strokeStyle = '#e9f6ec'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);});
function signTex(kind) {return tex(1024, 1024, (g, w) => {const c = w / 2, R = w / 2 - 6;
  g.clearRect(0, 0, w, w); g.fillStyle = '#fdfdfb'; g.beginPath(); g.arc(c, c, R, 0, PI * 2); g.fill();
  if (kind === 130) {   // Zeichen 274: roter Ring, schwarze Zahl
    const rw = R * 0.31; g.strokeStyle = RED; g.lineWidth = rw; g.beginPath(); g.arc(c, c, R * 0.975 - rw / 2, 0, PI * 2); g.stroke();
    g.fillStyle = '#111'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; let fs = 100; g.font = `800 ${fs}px "Inter Tight"`;
    const tw = R * 2 * 0.535; fs *= tw / g.measureText('130').width; g.font = `800 ${fs}px "Inter Tight"`;
    const m = g.measureText('130'), hgt = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent, cx = c - (m.actualBoundingBoxRight - m.actualBoundingBoxLeft) / 2;
    g.fillText('130', cx, c + hgt / 2 - m.actualBoundingBoxDescent);
  } else {   // Zeichen 282: Ende sämtlicher Streckenverbote, fünf schwarze Schrägstriche
    g.save(); g.beginPath(); g.arc(c, c, R * 0.9, 0, PI * 2); g.clip(); g.translate(c, c); g.rotate(-PI / 4); g.fillStyle = '#1a1a1a';
    for (let i = -2; i <= 2; i++) g.fillRect(-R, i * R * 0.078 - R * 0.019, 2 * R, R * 0.038); g.restore();
    g.strokeStyle = '#161616'; g.lineWidth = R * 0.034; g.beginPath(); g.arc(c, c, R * 0.972, 0, PI * 2); g.stroke();}});}


// ---------- Hintergrund und Platten ----------
// Der Studioboden ist um die Platten hell und läuft nach außen in einen ruhigen Mittelton, der am Horizont in eine Hohlkehle übergeht.
const XL = -18.55, XR = 36.2, XC = (XL + XR) / 2, BD = 13.9, BCZ = 0.5;
const PLATES = [[XL, -8.45], [-7.95, 7.95], [8.45, 24.75], [25.25, XR]];
const BG = '#e1dcd2', MID = '#b3ada1'; scene.background = new THREE.Color(BG); scene.fog = new THREE.Fog(MID, 300, 760);
const mixHex = (a, b, u) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), u).getHexString();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
{const FL0 = '#ddd7cc', FL1 = '#9e988d', RF = 280;   // der Boden nimmt keine Schatten an: neben den Platten liegt nur ihr eigener weicher Schatten
  const ft = tex(1024, 1024, (g, w) => {const c = w / 2, gr = g.createRadialGradient(c, c, 0, c, c, c); for (let i = 0; i <= 12; i++) gr.addColorStop(0.14 + i / 12 * 0.5, mixHex(FL0, FL1, smooth(i / 12))); g.fillStyle = gr; g.fillRect(0, 0, w, w);});
  const fi = add(scene, new THREE.CircleGeometry(RF, 128), std('#ffffff', {map: ft, roughness: 0.95}), XC, -0.98, 0, false); fi.rotation.x = -PI / 2; fi.receiveShadow = false;
  const fo = add(scene, new THREE.RingGeometry(RF, 1100, 128, 1), std(FL1, {roughness: 0.95}), XC, -0.98, 0, false); fo.rotation.x = -PI / 2; fo.receiveShadow = false;
  const bt = tex(8, 512, (g, w, h) => {const gr = g.createLinearGradient(0, h, 0, 0); for (let i = 0; i <= 12; i++) gr.addColorStop(0.01 + i / 12 * 0.43, mixHex(MID, BG, smooth(i / 12))); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const bd = new THREE.Mesh(new THREE.CylinderGeometry(760, 760, 250, 96, 1, true), new THREE.MeshBasicMaterial({map: bt, side: THREE.BackSide, fog: false})); bd.position.set(XC, 124, 0); scene.add(bd);}
const plyM = (rep) => {const t = plyT.clone(); t.repeat.set(rep, 1); t.needsUpdate = true; return std('#ffffff', {map: t, roughness: 0.62});};
for (const [x0, x1] of PLATES) {const w = x1 - x0, cx = (x0 + x1) / 2, vt = veneerT.clone(); vt.repeat.set(w / 5.3, 3); vt.offset.set(cx * 0.13, 0); vt.needsUpdate = true; const vm = std('#ffffff', {map: vt, roughness: 0.6});
  add(scene, new THREE.BoxGeometry(w, 0.72, BD), [plyM(5), plyM(5), vm, vm, plyM(w / 2.65), plyM(w / 2.65)], cx, -0.36, BCZ);
  add(scene, new THREE.BoxGeometry(w - 0.7, 0.26, BD - 0.7), std('#9c8f78', {roughness: 0.9}), cx, -0.85, BCZ);   // zurückgesetzter Sockel (Schattenfuge)
  add(scene, new THREE.BoxGeometry(w - 0.9, G, BZ * 2), M.card, cx, G / 2, 0);}                                    // Kartonplatte
{const SX = XR - XL + 18, SZ = 32, st = tex(2048, 1024, (g, w, h) => {const kx = w / SX, kz = h / SZ, cx = w / 2, cz = h / 2; g.clearRect(0, 0, w, h); g.fillStyle = '#ffffff';   // weicher Schatten der Plattenreihe auf dem Boden
    for (const [bl, ox, oz, al, gr] of [[26, 0.5, -0.4, 0.62, 0.1], [8, 0.16, -0.12, 0.55, 0]]) {g.filter = `blur(${bl}px)`; g.globalAlpha = al; g.fillRect(cx + (ox - (XR - XL) / 2 - gr) * kx, cz + (oz - BD / 2 - gr) * kz, (XR - XL + 2 * gr) * kx, (BD + 2 * gr) * kz);} g.filter = 'none'; g.globalAlpha = 1;});
  const sp = add(scene, new THREE.PlaneGeometry(SX, SZ), new THREE.MeshBasicMaterial({color: '#8b867d', map: st, transparent: true, depthWrite: false}), XC, -0.972, BCZ, false); sp.rotation.x = -PI / 2; sp.receiveShadow = false;}
// Grundstücke auf der Landschaftsplatte (Autobahn-Koordinaten a, b): Betrieb am Dorfrand und Bahnhof an der Strecke. Dort stehen weder Häuser noch Bäume.
const LOTS = [{a0: 2.84, a1: 5.04, b0: -1.97, b1: -0.47}, {a0: -4.55, a1: -2.98, b0: 0.1, b1: 3.7}];
const inLot = (x, z, m = 0) => {const [a, b] = Lp(x, z); return LOTS.some(L => a > L.a0 - m && a < L.a1 + m && b > L.b0 - m && b < L.b1 + m);};
const WAG = [];

// Maßstabsbalken, Beschriftung, Nordpfeil auf dem Holzrand vorn
{const sx = 1.2, sz = BZ + 0.72, n = 5, sl = 0.6;
  for (let i = 0; i < n; i++) add(scene, new THREE.BoxGeometry(sl, 0.03, 0.11), i % 2 ? M.white : M.dark, sx + sl * (i + 0.5), 0.015, sz);
  add(scene, new THREE.BoxGeometry(n * sl + 0.05, 0.012, 0.16), M.grey, sx + n * sl / 2, 0.006, sz);
  const lt = tex(1024, 128, (g, w, h) => {g.clearRect(0, 0, w, h); g.fillStyle = '#5b4a30'; g.font = '600 78px "Inter Tight"'; g.textBaseline = 'middle';
    g.textAlign = 'left'; g.fillText('0', 10, h / 2 + 4); g.textAlign = 'center'; g.fillText('25', w / 2, h / 2 + 4); g.textAlign = 'right'; g.fillText('50 m', w - 10, h / 2 + 4);});
  const lp = add(scene, new THREE.PlaneGeometry(3.42, 3.42 / 8), new THREE.MeshBasicMaterial({map: lt, transparent: true, depthWrite: false}), sx + n * sl / 2 + 0.16, 0.004, sz - 0.36, false); lp.rotation.x = -PI / 2; lp.receiveShadow = false;
  const ng = grp(scene, -6.9, 0, BZ + 0.66);   // Nordpfeil: Ring mit Dreieck
  const ring = add(ng, new THREE.TorusGeometry(0.3, 0.018, 8, 48), M.dark, 0, 0.012, 0); ring.rotation.x = PI / 2;
  const tri = new THREE.Shape([new THREE.Vector2(0, 0.26), new THREE.Vector2(0.13, -0.2), new THREE.Vector2(0, -0.1), new THREE.Vector2(-0.13, -0.2)]);
  const tm = add(ng, new THREE.ExtrudeGeometry(tri, {depth: 0.02, bevelEnabled: false}), M.dark, 0, 0.001, 0); tm.rotation.x = -PI / 2; tm.rotation.z = 0.5;}
// ---------- Gelände: Hügel aus Kartonschichten ----------
const HILLS = [{cx: -2.3, cz: -5.35, rx: 2.6, rz: 1.5, n: 4, p1: 0.4, p2: 1.9}, {cx: 7.45, cz: -1.6, rx: 1.3, rz: 4.4, n: 3, p1: 2.1, p2: 0.3}, {cx: -6.95, cz: 1.35, rx: 1.35, rz: 1.6, n: 3, p1: 1.2, p2: 2.6}];
const LAYER = 0.1, blobR = (h, th) => 1 + 0.07 * Math.sin(2 * th + h.p1) + 0.05 * Math.sin(3 * th + h.p2), layerF = (h, k) => 1 - k * 0.72 / h.n;
function hillH(x, z) {let best = 0; for (const h of HILLS) {const dx = (x - h.cx) / h.rx, dz = (z - h.cz) / h.rz, rho = Math.hypot(dx, dz) / blobR(h, Math.atan2(dz, dx)); let c = 0; for (let k = 0; k < h.n; k++) if (rho < layerF(h, k)) c++; best = Math.max(best, c * LAYER);} return best;}
{const geos = [[], []];
  for (const h of HILLS) for (let k = 0; k < h.n; k++) {const pts = []; for (let i = 0; i < 96; i++) {const th = i / 96 * PI * 2, r = blobR(h, th) * layerF(h, k); pts.push([h.cx + Math.cos(th) * r * h.rx, h.cz + Math.sin(th) * r * h.rz]);}
    const c = clip(pts); if (c.length > 2) geos[k % 2].push(slab(c, G, G + (k + 1) * LAYER));}
  add(scene, merge(geos[0]), std('#e4e9d6', {roughness: 0.92})); add(scene, merge(geos[1]), std('#d8e0c8', {roughness: 0.92}));}
const gy = (x, z) => G + hillH(x, z);

// ---------- Autobahn ----------
const HY = G + 0.05;   // Oberkante Fahrbahn
add(scene, slab(rectL(-1.24, 1.24, -14, 12), G, G + 0.028), M.sand);                                                    // Damm
add(scene, slab(rectL(-1.08, 1.08, -14, 12), G, HY, (x, z) => {const q = Lp(x, z); return [(q[0] + 1.08) / 2.16, q[1] / 0.9];}), std('#ffffff', {map: roadT, roughness: 0.88}));
const longBox = (a, y, w, h, mat, m = 0.02, cast = true) => {const [b0, b1] = lineRange(a, m), o = add(scene, new THREE.BoxGeometry(w, h, b1 - b0), mat, 0, y, 0, cast); o.position.copy(W3(a, y, (b0 + b1) / 2)); o.rotation.y = HA; return o;};
const along = (a, step, m = 0.1, off = 0) => {const [b0, b1] = lineRange(a, m), out = []; for (let b = Math.ceil((b0 - off) / step) * step + off; b <= b1; b += step) out.push(b); return out;};
longBox(0, HY + 0.04, 0.055, 0.08, M.gips);                                                                              // Betonschutzwand in der Mitte
for (const a of [-0.985, 0.985]) {longBox(a, HY + 0.07, 0.012, 0.03, M.steel);                                           // Leitplanken
  inst(scene, new THREE.BoxGeometry(0.014, 0.075, 0.014), M.steel, along(a, 0.22).map(b => {const p = W3(a, HY + 0.035, b); return {p: [p.x, p.y, p.z], r: [0, HA, 0]};}));}
{const pg = merge([paint(moved(new THREE.BoxGeometry(0.024, 0.085, 0.024), 0, 0.0425, 0), '#fbfaf6'), paint(moved(new THREE.BoxGeometry(0.026, 0.022, 0.026), 0, 0.066, 0), '#3d3c3a')]);   // Leitpfosten
  const list = []; for (const a of [-1.16, 1.16]) for (const b of along(a, 0.6, 0.12, a > 0 ? 0.3 : 0)) {const p = W3(a, G + 0.028, b); list.push({p: [p.x, p.y, p.z], r: [0, HA, 0]});}
  inst(scene, pg, std('#ffffff', {vertexColors: true, roughness: 0.7}), list);}

// ---------- Felder ----------
const SOLAR = {a0: 1.75, a1: 3.95, b0: -5.25, b1: -2.75}, PLANT = {x0: -7.2, x1: -4.3, z0: -4.6, z1: -1.0};
{const R = rng(5), geos = [], tones = ['#dde5ca', '#cddab6', '#ecdcae', '#e9e0cb', '#e2cd98', '#d5dfc0', '#ded2b6', '#eee2bb', '#e6dcc4'];
  const cols = [[-4.7, -3.05], [-6.6, -4.75], [-8.7, -6.65], [-11.5, -8.75], [1.32, 2.9], [2.95, 4.9], [4.95, 7.0], [7.05, 9.3], [9.35, 12]];
  cols.forEach(([a0, a1], ci) => {let b = -13 + R() * 1.5; while (b < 11) {const len = 1.5 + R() * 2.1, p = rectL(a0, a1, b, b + len - 0.055); b += len;
    if (p.length < 3 || area(p) < 0.25) {R(); R(); R(); continue;}
    const hgt = 0.018 + Math.floor(R() * 4) * 0.009, dir = R() < 0.5, f = [0, 2.2, 3.2, 4.4][Math.floor(R() * 4)], tone = tones[Math.floor(R() * tones.length)];
    geos.push(paint(slab(p, G, G + hgt, f ? (x, z) => {const q = Lp(x, z); return dir ? [q[0] * 0.5, q[1] * f] : [q[1] * 0.5, q[0] * f];} : () => [0.5, 0.02]), tone));}});
  geos.push(paint(slab(rectL(-2.42, -1.27, -14, 12), G, G + 0.034, () => [0.5, 0.02]), '#dae2c8'));   // Streifen zwischen Autobahn und Bahn
  add(scene, merge(geos), std('#ffffff', {vertexColors: true, map: furrowT, bumpMap: furrowT, bumpScale: 0.6, roughness: 0.93}));}

// ---------- Bahntrasse mit Oberleitung und Zug ----------
const RA = -2.7, RY = G + 0.06;
add(scene, slab(rectL(RA - 0.3, RA + 0.3, -14, 12), G, RY, (x, z) => {const q = Lp(x, z); return [(q[0] - RA + 0.3) / 0.6, q[1] / 0.25];}), std('#ffffff', {map: railT, roughness: 0.95}));
for (const s of [-1, 1]) longBox(RA + s * 0.085, RY + 0.011, 0.018, 0.022, std('#8f8c86', {roughness: 0.4, metalness: 0.5}));
{const MA = RA + 0.37, masts = along(MA, 1.3, 0.25, 0.4), list = [], arms = [];
  for (const b of masts) {const p = W3(MA, G + 0.034, b); list.push({p: [p.x, p.y + 0.34, p.z], r: [0, HA, 0]}); const q = W3(MA - 0.2, G + 0.034 + 0.6, b); arms.push({p: [q.x, q.y, q.z], r: [0, HA, 0]});}
  inst(scene, new THREE.BoxGeometry(0.03, 0.68, 0.03), M.steel, list); inst(scene, new THREE.BoxGeometry(0.44, 0.016, 0.016), M.steel, arms);
  longBox(RA, G + 0.034 + 0.56, 0.008, 0.008, M.dark, 0.25, false);}
const TRAIN = grp(scene); TRAIN.rotation.y = HA;
{const CL = 1.15, GAP = 0.045, NC = 4, y0 = RY + 0.022 + 0.045, bw = 0.23, bh = 0.2;
  for (let i = 0; i < NC; i++) {const cg = grp(TRAIN, 0, y0, (i - (NC - 1) / 2) * (CL + GAP)); WAG.push(cg); const end = i === 0 ? -1 : i === NC - 1 ? 1 : 0;
    const bl = end ? 0.78 : CL, bz = end ? -end * (CL - bl) / 2 : 0;
    add(cg, rbox(bw, bh, bl, 0.06, 4), M.white, 0, bh / 2, bz);
    add(cg, new THREE.BoxGeometry(bw + 0.004, 0.055, bl - (end ? 0.1 : 0.16)), M.glass, 0, bh * 0.64, bz - (end ? end * 0.03 : 0));
    add(cg, new THREE.BoxGeometry(bw + 0.006, 0.022, bl - 0.04), M.green, 0, bh * 0.34, bz);
    add(cg, new THREE.BoxGeometry(bw * 0.5, 0.012, bl - 0.2), M.grey, 0, bh + 0.003, bz);
    for (const s of [-1, 1]) add(cg, new THREE.BoxGeometry(bw * 0.8, 0.04, 0.2), M.dark, 0, -0.02, s * (CL / 2 - 0.22));
    if (end) {const nz = bz + end * (bl / 2 - 0.05), ng = new THREE.SphereGeometry(1, 32, 20); ng.scale(bw / 2, bh / 2, 0.44);
      add(cg, ng, M.white, 0, bh / 2, nz);
      const wg = new THREE.SphereGeometry(1, 24, 14); wg.scale(0.078, 0.046, 0.17); add(cg, wg, M.glass, 0, bh * 0.68, nz + end * 0.2);
     }}}

// ---------- Schilderbrücke mit Klapptafel ----------
const GB = 1.0, SR = 1.15, BEAM = 1.66, SY = BEAM + 0.24 + SR;   // Lage auf der Autobahn, Radius der Tafel, Oberkante Träger, Höhe der Tafelmitte
const GAN = grp(scene); GAN.position.copy(W3(0, HY, GB)); GAN.rotation.y = HA;
const ARROW = std('#ffffff', {roughness: 0.5, emissive: '#ffffff', emissiveIntensity: 0.3});
const strut = (par, a, b, r, mat) => {const d = b.clone().sub(a), o = add(par, new THREE.CylinderGeometry(r, r, d.length(), 8), mat); o.position.copy(a).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); return o;};
{const PXp = 1.44, y0 = G + 0.028 - HY;   // Pfosten stehen außen auf dem Damm
  for (const s of [-1, 1]) {add(GAN, rbox(0.12, BEAM - y0, 0.12, 0.012), M.gips, s * PXp, (BEAM + y0) / 2, 0); add(GAN, rbox(0.26, 0.05, 0.26, 0.01), M.grey, s * PXp, y0 + 0.025, 0);
    add(GAN, rbox(0.16, 0.03, 0.16, 0.008), M.grey, s * PXp, BEAM + 0.015, 0);}
  const yT = BEAM - 0.02, yB = BEAM - 0.3, zc = 0.1;   // Fachwerkträger: vier Gurte, Pfosten und Diagonalen
  for (const y of [yT, yB]) for (const z of [-zc, zc]) add(GAN, rbox(PXp * 2, 0.04, 0.04, 0.006), M.gips, 0, y, z);
  const NP = 10, dx = PXp * 2 / NP;
  for (let i = 0; i <= NP; i++) {const x = -PXp + i * dx; for (const z of [-zc, zc]) {if (i > 0 && i < NP) strut(GAN, V3(x, yB, z), V3(x, yT, z), 0.011, M.gips);
    if (i < NP) strut(GAN, V3(x, i % 2 ? yT : yB, z), V3(x + dx, i % 2 ? yB : yT, z), 0.011, M.gips);}
    if (i > 0 && i < NP) for (const y of [yT, yB]) strut(GAN, V3(x, y, -zc), V3(x, y, zc), 0.011, M.gips);}
  for (const a of [-0.75, -0.49, -0.23, 0.23, 0.49, 0.75]) {add(GAN, rbox(0.19, 0.19, 0.03, 0.01), M.dark, a, (yT + yB) / 2, zc + 0.036);   // Anzeigen über jeder Spur
    add(GAN, rbox(0.215, 0.215, 0.02, 0.01), M.grey, a, (yT + yB) / 2, zc + 0.024);
    const ag = grp(GAN, a, (yT + yB) / 2 + 0.0025, zc + 0.0527); add(ag, new THREE.BoxGeometry(0.014, 0.092, 0.003), ARROW, 0, 0.004, 0, false);   // feiner weißer Pfeil nach unten
    for (const s of [-1, 1]) {const hd = add(ag, new THREE.BoxGeometry(0.014, 0.06, 0.003), ARROW, s * 0.0185, -0.0285, 0, false); hd.rotation.z = -s * PI / 4;}}
  // Gabel, in der die Tafel hängt: zwei Stützen außerhalb des Schwenkkreises, Zapfen auf der Drehachse
  const FX = SR + 0.16;
  for (const s of [-1, 1]) {add(GAN, rbox(0.075, SY + 0.14 - BEAM, 0.1, 0.012), M.gips, s * FX, (SY + 0.14 + BEAM) / 2, 0);
    const pin = add(GAN, new THREE.CylinderGeometry(0.035, 0.035, 0.2, 16), M.steel, s * (SR + 0.075), SY, 0); pin.rotation.z = PI / 2;
    const cap = add(GAN, new THREE.CylinderGeometry(0.06, 0.06, 0.03, 20), M.steel, s * (FX + 0.05), SY, 0); cap.rotation.z = PI / 2;
    strut(GAN, V3(s * FX, BEAM, 0), V3(s * (FX - 0.42), BEAM, 0), 0.02, M.gips);}}
const FLAP = grp(GAN, 0, SY, 0);
{const rim = add(FLAP, new THREE.CylinderGeometry(SR, SR, 0.06, 96, 1, true), std('#d9d6cf', {roughness: 0.5, metalness: 0.2})); rim.rotation.x = PI / 2;
  const fm = t => std('#ffffff', {map: t, roughness: 0.42, transparent: false, alphaTest: 0.5});
  add(FLAP, new THREE.CircleGeometry(SR, 96), fm(signTex(282)), 0, 0, 0.0301);
  const back = add(FLAP, new THREE.CircleGeometry(SR, 96), fm(signTex(130)), 0, 0, -0.0301); back.rotation.x = PI;
  FLAP.traverse(o => {o.castShadow = false;});
  const n = 512, cv = document.createElement('canvas'); cv.width = cv.height = n; const g = cv.getContext('2d', {willReadFrequently: true}), im = g.createImageData(n, n), R = rng(303);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {const r = Math.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2), p = 1 - smooth(clamp((r - 0.55) / 0.33)), i = (y * n + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = R() < p ? 255 : 0;}
  g.putImageData(im, 0, 0); const dt = new THREE.CanvasTexture(cv); dt.magFilter = dt.minFilter = THREE.NearestFilter; dt.generateMipmaps = false;
  const caster = add(FLAP, new THREE.CircleGeometry(SR, 48), new THREE.MeshBasicMaterial({map: dt, alphaTest: 0.5, colorWrite: false, depthWrite: false, side: THREE.DoubleSide}), 0, 0, 0, true); caster.receiveShadow = false;}
const SIGN = W3(0, HY + SY, GB);

// ---------- Fahrzeuge ----------
const carGeo = (() => {const cyl = (x, z) => {const g = new THREE.CylinderGeometry(0.036, 0.036, 0.034, 14); g.rotateZ(PI / 2); g.translate(x, 0.036, z); return g;};
  const body = merge([moved(rbox(0.19, 0.072, 0.44, 0.028, 3), 0, 0.068, 0), moved(rbox(0.166, 0.062, 0.24, 0.026, 3), 0, 0.128, -0.02)]);
  const det = merge([paint(moved(new THREE.BoxGeometry(0.17, 0.034, 0.19), 0, 0.128, -0.02), '#454b53'), paint(moved(new THREE.BoxGeometry(0.146, 0.034, 0.244), 0, 0.128, -0.02), '#454b53'),
    ...[[-0.083, 0.135], [0.083, 0.135], [-0.083, -0.135], [0.083, -0.135]].map(([x, z]) => paint(cyl(x, z), '#3a3938')),
    ...[-0.062, 0.062].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.02, 0.01), x, 0.078, 0.218), '#fff3c4')), ...[-0.062, 0.062].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.016, 0.01), x, 0.08, -0.218), '#8d8a85'))]);
  return {body, det};})();
const truckGeo = (() => {const cyl = (x, z) => {const g = new THREE.CylinderGeometry(0.044, 0.044, 0.04, 14); g.rotateZ(PI / 2); g.translate(x, 0.044, z); return g;};
  const body = merge([moved(rbox(0.2, 0.17, 0.17, 0.02, 3), 0, 0.135, 0.33), moved(rbox(0.21, 0.215, 0.62, 0.012, 2), 0, 0.172, -0.085)]);
  const det = merge([paint(moved(new THREE.BoxGeometry(0.18, 0.034, 0.78), 0, 0.055, 0.0), '#55524e'), paint(moved(new THREE.BoxGeometry(0.17, 0.06, 0.012), 0, 0.17, 0.412), '#454b53'),
    ...[[-0.085, 0.33], [0.085, 0.33], [-0.085, -0.2], [0.085, -0.2], [-0.085, -0.31], [0.085, -0.31]].map(([x, z]) => paint(cyl(x, z), '#3a3938')),
    ...[-0.066, 0.066].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.02, 0.01), x, 0.078, 0.417), '#fff3c4'))]);
  return {body, det};})();
const LANES = [{a: -0.245, dir: 1, v: 2.5}, {a: -0.5, dir: 1, v: 1.95}, {a: -0.757, dir: 1, v: 1.4}, {a: 0.245, dir: -1, v: 2.5}, {a: 0.5, dir: -1, v: 1.95}, {a: 0.757, dir: -1, v: 1.4}];
const CARS = [], TRUCKS = [];
{const R = rng(23), cc = ['#fbfaf6', '#f3efe6', '#e6e1d6', '#d9d4c8', '#c7c9ca', '#b7babc', '#fbfaf6', '#eeeae0', '#c7c9ca', '#4d4f53', '#44464a', '#35445c', '#e6e1d6', '#d0b55f', '#6c879d', '#f3efe6'];
  LANES.forEach((L, li) => {const [b0, b1] = lineRange(L.a, 0); L.b0 = b0; L.b1 = b1; L.per = b1 - b0 + 1.2; let p = R() * 1.5;
    while (p < L.per - 1.6) {const truck = li % 3 === 2 && R() < 0.26; (truck ? TRUCKS : CARS).push({L, p: p + (truck ? 0.2 : 0), c: truck ? ['#fbfaf6', '#ece7dc', '#ddd6c7'][Math.floor(R() * 3)] : cc[Math.floor(R() * cc.length)]});
      p += (truck ? 1.7 : 1.05) + R() * (li % 3 === 0 ? 3.2 : 1.9);}});}
const vMat = std('#ffffff', {roughness: 0.42}), dMat = std('#ffffff', {vertexColors: true, roughness: 0.5});
const mk = (geo, list) => {const b = new THREE.InstancedMesh(geo.body, vMat, list.length), d = new THREE.InstancedMesh(geo.det, dMat, list.length);
  for (const m of [b, d]) {m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; scene.add(m);} list.forEach((c, i) => b.setColorAt(i, new THREE.Color(c.c))); return [b, d];};
const carI = mk(carGeo, CARS), truckI = mk(truckGeo, TRUCKS), dum = new THREE.Object3D();
function driveAll(t) {for (const [list, I, half] of [[CARS, carI, 0.24], [TRUCKS, truckI, 0.44]]) {list.forEach((c, i) => {const L = c.L, q = ((c.p + L.v * t) % L.per + L.per) % L.per, b = L.dir > 0 ? L.b0 - 0.6 + q : L.b1 + 0.6 - q;
    const k = smooth(clamp(Math.min(b - L.b0 - half, L.b1 - half - b) / 0.22)), p = Wp(L.a, b);
    dum.position.set(p[0], HY, p[1]); dum.rotation.set(0, L.dir > 0 ? HA : HA + PI, 0); dum.scale.setScalar(Math.max(k, 1e-4)); dum.updateMatrix(); I[0].setMatrixAt(i, dum.matrix); I[1].setMatrixAt(i, dum.matrix);});
    I[0].instanceMatrix.needsUpdate = true; I[1].instanceMatrix.needsUpdate = true;}}

// ---------- Windräder ----------
const TURB = [[-2.9, -5.3, 0.3], [-1.3, -5.3, 1.7], [6.95, -1.45, 0.9], [6.95, 1.7, 2.2]];   // im Einstiegsbild (t = 0) liegt jedes ganz außerhalb des Bildes
const TURB0 = [[-2.95, -5.05], [-0.45, -5.2], [6.75, -4.35], [6.95, -2.0], [6.95, 1.25]];     // frühere Standorte: halten die Baumverteilung unverändert
const ROTORS = [];
{const TH = 3.3, RR = 1.32, YAW = -30 * PI / 180;
  const sh = new THREE.Shape(); sh.moveTo(0.028, 0.02); sh.splineThru([new THREE.Vector2(0.036, RR * 0.2), new THREE.Vector2(0.026, RR * 0.6), new THREE.Vector2(0.008, RR * 0.97), new THREE.Vector2(0, RR)]);
  sh.splineThru([new THREE.Vector2(-0.012, RR * 0.96), new THREE.Vector2(-0.05, RR * 0.6), new THREE.Vector2(-0.1, RR * 0.24), new THREE.Vector2(-0.075, RR * 0.1), new THREE.Vector2(-0.03, 0.02)]); sh.lineTo(0.028, 0.02);
  const bl = new THREE.ExtrudeGeometry(sh, {depth: 0.016, bevelEnabled: true, bevelThickness: 0.007, bevelSize: 0.007, bevelSegments: 2, curveSegments: 24}); bl.translate(0, 0, -0.008);
  const rot = merge([0, 1, 2].map(i => {const g = bl.clone(); g.rotateY(0.12); g.rotateZ(i * PI * 2 / 3); return g;}));
  const nac = new THREE.CapsuleGeometry(0.082, 0.24, 8, 20); nac.rotateX(PI / 2);
  const hub = new THREE.SphereGeometry(0.075, 20, 14); hub.scale(1, 1, 1.5);
  TURB.forEach(([x, z, ph]) => {const g = grp(scene, x, gy(x, z), z); g.rotation.y = YAW;
    add(g, new THREE.CylinderGeometry(0.14, 0.16, 0.035, 24), M.gips, 0, 0.0175, 0);
    add(g, new THREE.CylinderGeometry(0.036, 0.078, TH, 24), M.green, 0, TH / 2, 0);
    add(g, nac, M.green, 0, TH + 0.04, -0.02); add(g, hub, M.greenL, 0, TH + 0.04, 0.235);
    const r = add(g, rot, M.greenL, 0, TH + 0.04, 0.25); ROTORS.push({r, ph});});}

// ---------- Solarfeld ----------
{add(scene, slab(rectL(SOLAR.a0 - 0.14, SOLAR.a1 + 0.14, SOLAR.b0 - 0.14, SOLAR.b1 + 0.14), G, G + 0.06), M.card2);
  const PL = (SOLAR.a1 - SOLAR.a0 - 0.1) / 2, rows = 8, tilt = 0.5, list = [], legs = [], pg = new THREE.BoxGeometry(PL - 0.05, 0.014, 0.2);
  for (let r = 0; r < rows; r++) for (let k = 0; k < 2; k++) {const a = SOLAR.a0 + 0.05 + PL * (k + 0.5), b = SOLAR.b0 + 0.18 + r * (SOLAR.b1 - SOLAR.b0 - 0.3) / (rows - 1), p = W3(a, G + 0.06 + 0.115, b);
    list.push({p: [p.x, p.y, p.z], r: [0, HA, 0]}); for (const s of [-1, 1]) {const q = W3(a + s * (PL / 2 - 0.12), G + 0.06 + 0.05, b - 0.02); legs.push({p: [q.x, q.y, q.z], r: [0, HA, 0]});}}
  const pm = new THREE.InstancedMesh(pg, [M.white, M.white, std('#ffffff', {map: pvT, roughness: 0.35}), M.grey, M.white, M.white], list.length), d = new THREE.Object3D();
  list.forEach((o, i) => {d.position.set(...o.p); d.rotation.set(0, 0, 0); d.rotateY(HA); d.rotateX(tilt); d.updateMatrix(); pm.setMatrixAt(i, d.matrix);}); pm.castShadow = pm.receiveShadow = true; pm.frustumCulled = false; scene.add(pm);
  inst(scene, new THREE.BoxGeometry(0.02, 0.1, 0.02), M.grey, legs);
  // niedriger Zaun: Pfosten an den Ecken und Seiten
  const fp = []; for (const [a, b] of [[SOLAR.a0 - 0.09, null], [SOLAR.a1 + 0.09, null], [null, SOLAR.b0 - 0.09], [null, SOLAR.b1 + 0.09]]) for (let i = 0; i <= 8; i++) {
    const aa = a ?? SOLAR.a0 - 0.09 + i * (SOLAR.a1 - SOLAR.a0 + 0.18) / 8, bb = b ?? SOLAR.b0 - 0.09 + i * (SOLAR.b1 - SOLAR.b0 + 0.18) / 8, p = W3(aa, G + 0.06 + 0.045, bb); fp.push({p: [p.x, p.y, p.z], r: [0, HA, 0]});}
  inst(scene, new THREE.BoxGeometry(0.014, 0.09, 0.014), M.grey, fp);}

// ---------- Kohlekraftwerk ----------
const STEAM = [], NSTEAM = 6;
{add(scene, slab([[PLANT.x0, PLANT.z0], [PLANT.x1, PLANT.z0], [PLANT.x1, PLANT.z1], [PLANT.x0, PLANT.z1]], G, G + 0.07), M.card2);
  const Y = G + 0.07, wall = std('#d6d0c5', {roughness: 0.85}), pl = std('#dcd6cb', {roughness: 0.8}), pd = std('#c4beb2', {roughness: 0.9});
  const tower = (x, z, Ht, sc) => {const g = grp(scene, x, Y, z), yt = Ht * 0.72, rt = 0.5 * sc, c = yt / Math.sqrt((0.88 * sc / rt) ** 2 - 1), pts = [];
    for (let i = 0; i <= 40; i++) {const y = Ht * i / 40; pts.push(new THREE.Vector2(rt * Math.sqrt(1 + ((y - yt) / c) ** 2), y));}
    add(g, new THREE.LatheGeometry(pts, 72), std('#dad4c9', {roughness: 0.8, side: THREE.DoubleSide}));
    const rTop = pts[40].x; const rim = add(g, new THREE.TorusGeometry(rTop, 0.018, 8, 72), pl, 0, Ht, 0); rim.rotation.x = PI / 2;
    const lid = add(g, new THREE.CircleGeometry(rTop * 0.97, 48), std('#bdb7ab', {roughness: 1}), 0, Ht - 0.16, 0, false); lid.rotation.x = -PI / 2;
    add(g, new THREE.CylinderGeometry(pts[0].x + 0.012, pts[0].x + 0.03, 0.09, 72, 1, true), std('#a9a498', {roughness: 0.9}), 0, 0.045, 0);
    const n = 28; inst(g, new THREE.BoxGeometry(0.02, 0.1, 0.03), pl, Array.from({length: n}, (_, i) => {const a = i / n * PI * 2, r = pts[0].x + 0.028; return {p: [Math.cos(a) * r, 0.05, Math.sin(a) * r], r: [0, -a, 0]};}));
    return {x, y: Y + Ht, z, r: rTop};};
  const t1 = tower(-6.2, -3.55, 2.15, 1), t2 = tower(-6.35, -1.85, 1.8, 0.82);
  // Dampf: je Turm wenige weiche, leicht durchscheinende Bäusche, die gestaffelt aufsteigen und nach oben kleiner werden
  const sm = std('#ffffff', {roughness: 1, transparent: true, opacity: 0.86}), R = rng(77);
  for (const tw of [t1, t2]) for (let i = 0; i < NSTEAM; i++) {const s = add(scene, new THREE.SphereGeometry(1, 28, 18), sm, 0, 0, 0, false); STEAM.push({s, tw, i, a: R() * 6.28, k: 0.94 + R() * 0.12});}
  // Kesselhaus, Maschinenhaus, Bunker, Schornstein, Förderband, Kohlehalde
  add(scene, rbox(0.85, 1.55, 1.05, 0.015), wall, -4.95, Y + 0.775, -3.45); add(scene, rbox(0.6, 0.12, 0.8, 0.01), pd, -4.95, Y + 1.61, -3.45);
  for (let i = 0; i < 5; i++) add(scene, new THREE.BoxGeometry(0.03, 1.3, 0.012), pd, -5.27 + i * 0.16, Y + 0.72, -2.92);
  add(scene, rbox(0.7, 0.62, 1.35, 0.015), wall, -4.95, Y + 0.31, -2.15); add(scene, rbox(0.74, 0.04, 1.39, 0.01), pd, -4.95, Y + 0.64, -2.15);
  for (let i = 0; i < 6; i++) add(scene, new THREE.BoxGeometry(0.012, 0.3, 0.12), std('#bdb7ab'), -5.303, Y + 0.34, -2.7 + i * 0.22);
  const CH = 2.9, ch = grp(scene, -4.62, Y, -4.3);   // Schornstein hinter dem Kesselhaus, frei neben dem Dampf der Kühltürme
  add(ch, new THREE.CylinderGeometry(0.075, 0.125, CH, 28), pl, 0, CH / 2, 0); add(ch, new THREE.CylinderGeometry(0.16, 0.18, 0.1, 28), pd, 0, 0.05, 0);
  for (const y of [CH - 0.55, CH - 0.25]) add(ch, new THREE.CylinderGeometry(0.089, 0.094, 0.1, 28), std('#9d978c'), 0, y, 0); add(ch, new THREE.CylinderGeometry(0.06, 0.06, 0.01, 20), M.dark, 0, CH, 0, false);
  const heap = (x, z, r, h) => add(scene, new THREE.ConeGeometry(r, h, 28), std('#77746e', {roughness: 0.95}), x, Y + h / 2, z);
  heap(-5.0, -1.32, 0.27, 0.19); heap(-4.66, -1.36, 0.17, 0.13);
  strut(scene, V3(-5.5, Y + 0.12, -1.45), V3(-5.25, Y + 0.95, -3.0), 0.035, M.steel);
  for (const [x, z, h] of [[-5.5, -1.45, 0.12], [-5.42, -1.97, 0.4], [-5.33, -2.5, 0.68]]) add(scene, new THREE.BoxGeometry(0.03, h, 0.03), M.steel, x, Y + h / 2, z);}

// ---------- Dorf ----------
const HOUSES = [], STREETS = [[[3.0, 6.3], [3.85, 4.75]], [[3.85, 4.75], [5.0, 3.9]], [[5.0, 3.9], [6.3, 3.5]], [[6.3, 3.5], [7.8, 3.3]], [[5.0, 3.9], [4.75, 2.75]]];
const segDist = (x, z, [[ax, az], [bx, bz]]) => {const dx = bx - ax, dz = bz - az, u = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); return Math.hypot(x - ax - dx * u, z - az - dz * u);};
{const sm = std('#b7b1a5', {roughness: 0.9}), sg = [];
  for (const [[ax, az], [bx, bz]] of STREETS) {const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz), nx = -dz / l * 0.12, nz = dx / l * 0.12, ex = dx / l * 0.1, ez = dz / l * 0.1;
    const p = clip([[ax - ex + nx, az - ez + nz], [bx + ex + nx, bz + ez + nz], [bx + ex - nx, bz + ez - nz], [ax - ex - nx, az - ez - nz]]); if (p.length > 2) sg.push(slab(p, G, G + 0.056));}
  add(scene, merge(sg), sm);
  const R = rng(41), roofG = (() => {const s = new THREE.Shape([new THREE.Vector2(-0.5, 0), new THREE.Vector2(0.5, 0), new THREE.Vector2(0, 1)]); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); g.rotateY(PI / 2); return g;})();
  const wallM = std('#ffffff', {map: wallT, roughness: 0.85}), roofM = [std('#d3a48c', {roughness: 0.85}), std('#c99a84', {roughness: 0.85}), std('#dcb39d', {roughness: 0.85})];
  const house = (x, z, rot, w, d, hw, hr, solar, rm) => {const g = grp(scene, x, G, z); g.rotation.y = rot; HOUSES.push([x, z]);
    add(g, new THREE.BoxGeometry(w, hw, d), [M.gips, M.gips, M.gips, M.gips, wallM, wallM], 0, hw / 2, 0);
    const rf = add(g, roofG, roofM[rm], 0, hw, 0); rf.scale.set(w + 0.05, hr, d + 0.06);
    add(g, new THREE.BoxGeometry(0.05, hr * 0.7, 0.05), M.gips, w * 0.25, hw + hr * 0.75, -d * 0.12);
    if (solar) {const half = d / 2 + 0.03, phi = Math.atan2(hr, half), sl = Math.hypot(hr, half), side = Math.cos(rot) >= 0 ? 1 : -1;
      const pv = add(g, new THREE.BoxGeometry(w * 0.74, 0.014, sl * 0.66), M.green, 0, hw + hr / 2 + Math.cos(phi) * 0.008, side * (half / 2 + Math.sin(phi) * 0.008)); pv.rotation.x = side * phi;}};
  HOUSES.push([5.3, 4.35], [5.6, 4.45], [5.9, 4.55], [6.2, 4.62], [5.7, 4.15], [5.8, 4.85]);   // Platz für die Kirche freihalten
  for (const sgm of STREETS) {const [[ax, az], [bx, bz]] = sgm, dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz), rot = -Math.atan2(dz, dx);
    for (let u = 0.36; u < l - 0.2; u += 0.66) for (const s of [-1, 1]) {const off = 0.42 + R() * 0.06, x = ax + dx / l * u - dz / l * off * s, z = az + dz / l * u + dx / l * off * s, w = 0.44 + R() * 0.14, d = 0.34 + R() * 0.08, hw = 0.26 + R() * 0.1, hr = 0.18 + R() * 0.08, sol = R() < 0.6, rm = Math.floor(R() * 3);
      if (Math.abs(x) > BX - 0.35 || Math.abs(z) > BZ - 0.35 ) continue; if (inLot(x, z, 0.4)) continue; if (STREETS.some(o => o !== sgm && segDist(x, z, o) < 0.38)) continue; if (HOUSES.some(h => Math.hypot(h[0] - x, h[1] - z) < 0.6)) continue;
      house(x, z, rot + (R() < 0.2 ? PI / 2 : 0), w, d, hw, hr, sol, rm);}}
  // Kirche am Abzweig
  const cg = grp(scene, 5.75, G, 4.5); cg.rotation.y = 0.3; cg.scale.setScalar(1.3);
  add(cg, new THREE.BoxGeometry(0.62, 0.34, 0.3), M.gips, 0.1, 0.17, 0); const cr = add(cg, roofG, roofM[1], 0.1, 0.34, 0); cr.scale.set(0.66, 0.2, 0.34);
  add(cg, new THREE.BoxGeometry(0.22, 0.72, 0.22), M.gips, -0.3, 0.36, 0); const sp = add(cg, new THREE.ConeGeometry(0.17, 0.42, 4), roofM[1], -0.3, 0.93, 0); sp.rotation.y = PI / 4;}

// ---------- Modellbäume ----------
{const R = rng(9), trees = [];
  const ok = (x, z, r) => {if (Math.abs(x) > BX - 0.25 || Math.abs(z) > BZ - 0.25) return false; const [a, b] = Lp(x, z); if (inLot(x, z, 0.14 + r)) return false;
    if (Math.abs(a) < 1.34 + r || Math.abs(a - RA) < 0.52 + r) return false; if (Math.abs(a) < 2.0 && Math.abs(b - GB) < 0.7) return false;
    if (a > SOLAR.a0 - 0.3 - r && a < SOLAR.a1 + 0.3 + r && b > SOLAR.b0 - 0.3 - r && b < SOLAR.b1 + 0.3 + r) return false;
    if (x > PLANT.x0 - 0.1 - r && x < PLANT.x1 + 0.1 + r && z > PLANT.z0 - 0.1 - r && z < PLANT.z1 + 0.1 + r) return false;
    if (HOUSES.some(h => Math.hypot(h[0] - x, h[1] - z) < 0.46 + r) || STREETS.some(s => segDist(x, z, s) < 0.17 + r) || TURB0.some(t => Math.hypot(t[0] - x, t[1] - z) < 0.42 + r)) return false;
    return !trees.some(t => Math.hypot(t.x - x, t.z - z) < (t.r + r) * 0.82);};
  const put = (x, z, r, con) => {if (ok(x, z, r)) trees.push({x, z, r, con, th: 0.1 + R() * 0.1, c: ['#b9cf9e', '#a4c189', '#b9cf9e', '#a4c189'][Math.floor(R() * 4)]});};
  const cluster = (cx, cz, rad, n, con = 0.3, rz = rad) => {for (let i = 0; i < n * 3 && n > 0; i++) {const a = R() * PI * 2, d = Math.sqrt(R()), k = trees.length; put(cx + Math.cos(a) * d * rad, cz + Math.sin(a) * d * rz, 0.12 + R() * 0.1, R() < con); if (trees.length > k) n--;}};
  for (const b of along(-1.86, 0.52, 0.3)) put(...Wp(-1.86 + (R() - 0.5) * 0.3, b + (R() - 0.5) * 0.2), 0.13 + R() * 0.06, false);   // Baumreihe zwischen Autobahn und Bahn
  for (const b of along(1.56, 0.74, 0.3)) if (R() < 0.75) put(...Wp(1.56 + (R() - 0.5) * 0.14, b), 0.12 + R() * 0.05, false);
  cluster(-6.95, 1.35, 1.1, 46, 0.55, 1.35); cluster(-4.6, 0.3, 0.7, 12, 0.3); cluster(-3.9, -4.3, 0.55, 8, 0.6); cluster(-7.0, -5.3, 0.4, 5, 0.4); cluster(-1.6, -3.2, 0.6, 9, 0.2);
  cluster(1.3, 4.7, 0.7, 12, 0.2); cluster(5.7, 1.7, 0.75, 14, 0.5); cluster(3.3, -4.2, 0.5, 7, 0.3); cluster(4.9, 4.0, 2.1, 16, 0.1, 1.7); cluster(7.0, 5.2, 0.5, 7, 0.6); cluster(2.4, 1.6, 0.45, 6, 0.3); cluster(6.9, -0.4, 0.5, 6, 0.6);
  const shown = trees.filter(t => !TURB.some(u => Math.hypot(u[0] - t.x, u[1] - t.z) < 0.42 + t.r));
  const tm = std('#ffffff', {roughness: 0.95}), round = shown.filter(t => !t.con), con = shown.filter(t => t.con);
  inst(scene, new THREE.IcosahedronGeometry(1, 3), tm, round.map(t => ({p: [t.x, gy(t.x, t.z) + t.th + t.r * 0.82, t.z], s: [t.r, t.r * 0.95, t.r], c: t.c})));
  const cgm = new THREE.ConeGeometry(1, 1, 16); cgm.translate(0, 0.5, 0);
  inst(scene, cgm, tm, con.map(t => ({p: [t.x, gy(t.x, t.z) + t.th * 0.6, t.z], s: [t.r * 0.72, t.r * 3.3, t.r * 0.72], c: t.c})));
  inst(scene, new THREE.CylinderGeometry(0.014, 0.018, 1, 6), std('#b7a585', {roughness: 0.8}), shown.map(t => ({p: [t.x, gy(t.x, t.z) + t.th / 2, t.z], s: [1, t.th + 0.04, 1]})));}

// ================= Ergänzungen zum Stiltest =================
const back = x => {const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);};
const pop = (t, T, d = 0.42) => {const u = seg(t, T, T + d); return u <= 0 ? 0 : back(u);};   // Aufploppen mit leichtem Überschwingen
const show = (o, s) => {o.visible = s > 1e-3; if (o.visible) o.scale.setScalar(s);};
const fit = (g, txt, tpl, px, maxW) => {g.font = tpl.replace('#', px); const w = g.measureText(txt).width; if (w > maxW) {px *= maxW / w; g.font = tpl.replace('#', px);} return px;};
const IT8 = '800 #px "Inter Tight"', IT7 = '700 #px "Inter Tight"', PO6 = '600 #px Poppins';
const paper = (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d5cfc2'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6); g.textBaseline = 'alphabetic';};
const faceM = t => std('#ffffff', {map: t, roughness: 0.55});
const boardMesh = (par, w, h, t, x, y, z, d = 0.03) => add(par, new THREE.BoxGeometry(w, h, d), [M.white, M.white, M.white, M.white, faceM(t), M.card2], x, y, z);
const prism = (() => {const s = new THREE.Shape([new THREE.Vector2(-0.5, 0), new THREE.Vector2(0.5, 0), new THREE.Vector2(0, 1)]); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); return g;})();   // Satteldach, First entlang z
const sawG = (() => {const s = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(1, 0), new THREE.Vector2(1, 1)]); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); return g;})();     // Sheddach-Zahn, Glasseite bei x = 1
function halle(par, w, d, h, n, wall, roof) {add(par, new THREE.BoxGeometry(w, h, d), wall, 0, h / 2, 0); const tw = w / n;
  for (let i = 0; i < n; i++) {const r = add(par, sawG, roof, -w / 2 + i * tw, h, 0); r.scale.set(tw, tw * 0.5, d); add(par, new THREE.BoxGeometry(0.012, tw * 0.3, d * 0.84), M.glass, -w / 2 + (i + 1) * tw + 0.005, h + tw * 0.27, 0, false);}}

// ---------- Schilder: Lohnzettel, Kalenderblatt, Fahrkarte, Haken-Fähnchen, Anhänger ----------
const lohnT = tex(550, 675, (g, w, h) => {paper(g, w, h); g.fillStyle = '#ddd8cc'; g.fillRect(44, 74, (w - 88) * 0.62, 22);
  g.fillStyle = '#ddd8cc'; for (const [y, l] of [[142, 0.8], [180, 0.55], [218, 0.68]]) g.fillRect(44, y, (w - 88) * l, 14); g.fillStyle = '#b9b3a6'; g.fillRect(44, 266, w - 88, 4);
  g.fillStyle = INK; g.textAlign = 'center'; fit(g, '15 €', IT8, 250, w - 96); g.fillText('15 €', w / 2, 500); g.fillStyle = '#ddd8cc'; g.fillRect(44, 566, (w - 88) * 0.5, 14); g.fillRect(44, 604, (w - 88) * 0.72, 14);});
const kalT = tex(600, 650, (g, w, h) => {paper(g, w, h); g.fillStyle = '#77736a'; g.fillRect(0, 0, w, 120); g.fillStyle = '#f3f0e8'; for (const x of [150, 450]) {g.beginPath(); g.arc(x, 60, 20, 0, PI * 2); g.fill();}
  g.textAlign = 'center'; g.fillStyle = INK; fit(g, '2030', IT8, 280, w - 90); g.fillText('2030', w / 2, 470);
  g.fillStyle = '#ddd8cc'; g.fillRect(60, 568, w - 120, 6);});
const ticketT = tex(700, 420, (g, w, h) => {paper(g, w, h); const R = rng(8); g.fillStyle = '#d5cfc2'; for (const y of [0, h]) {g.beginPath(); g.arc(176, y, 24, 0, PI * 2); g.fill();}
  g.setLineDash([12, 12]); g.lineWidth = 4; g.beginPath(); g.moveTo(176, 34); g.lineTo(176, h - 34); g.stroke(); g.setLineDash([]);
  g.fillStyle = '#b9b3a6'; for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) if (R() < 0.55) g.fillRect(42 + i * 20, 150 + j * 20, 18, 18);
  g.fillStyle = '#ddd8cc'; g.fillRect(214, 70, 250, 20); g.textAlign = 'left'; g.fillStyle = INK; fit(g, '49 €', IT8, 230, 430); g.fillText('49 €', 210, 300);
  g.fillStyle = '#ddd8cc'; g.fillRect(214, 350, 300, 12);});
const flagT = tex(330, 210, (g, w, h) => {g.fillStyle = GREEN; g.fillRect(0, 0, w, h); g.strokeStyle = '#ffffff'; g.lineWidth = 30; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(96, 108); g.lineTo(146, 156); g.lineTo(238, 58); g.stroke();});
const tagT = tex(950, 250, (g, w, h) => {paper(g, w, h); g.fillStyle = '#a9a498'; for (const x of [125, 825]) {g.beginPath(); g.arc(x, 34, 13, 0, PI * 2); g.fill();}
  g.fillStyle = INK; g.textAlign = 'center'; fit(g, 'umstritten', IT7, 170, 800); g.fillText('umstritten', w / 2, 190);});
function mastSign(x, y, z, rot, w, h, y0, t, flag) {const g = grp(scene, x, y, z); g.rotation.y = rot * PI / 180; const mh = y0 + h * 0.9;
  add(g, new THREE.CylinderGeometry(0.026, 0.032, mh, 12), M.steel, 0, mh / 2, 0); add(g, new THREE.CylinderGeometry(0.07, 0.085, 0.03, 16), M.grey, 0, 0.015, 0);
  boardMesh(g, w, h, t, 0, y0 + h / 2, 0.052); let fg = null, fl = null;
  if (flag) {fg = grp(g, -w / 2 + 0.14, y0 + h, 0.052); add(fg, new THREE.CylinderGeometry(0.018, 0.018, 1.0, 10), M.steel, 0, 0.5, 0); fl = grp(fg, 0.018, 0.68, 0);
    add(fl, new THREE.BoxGeometry(0.94, 0.6, 0.014), [M.green, M.green, M.green, M.green, std('#ffffff', {map: flagT, roughness: 0.5}), M.green], 0.47, 0, 0);}
  return {g, fg, fl};}

// ---------- Betrieb am Dorfrand (Werkhalle mit Sheddach, Büro, Tank) ----------
let LOHN;
{const L = LOTS[0], ca = (L.a0 + L.a1) / 2, cb = (L.b0 + L.b1) / 2, Y = G + 0.07; add(scene, slab(rectL(L.a0 + 0.1, L.a1 - 0.1, L.b0 + 0.1, L.b1 - 0.1), G, Y), M.card2);
  const p = Wp(ca, cb), g = grp(scene, p[0], Y, p[1]); g.rotation.y = HA; const wall = std('#ece7dc', {roughness: 0.85}), roof = std('#d6d0c4', {roughness: 0.85});
  halle(grp(g, 0.25, 0, -0.15), 1.35, 0.8, 0.4, 4, wall, roof); add(g, new THREE.BoxGeometry(0.34, 0.3, 0.012), std('#a9a498'), 0.1, 0.15, 0.257, false);
  add(g, rbox(0.5, 0.3, 0.45, 0.012), M.gips, -0.72, 0.15, 0.05); add(g, rbox(0.54, 0.03, 0.49, 0.01), roof, -0.72, 0.315, 0.05);
  add(g, new THREE.CylinderGeometry(0.11, 0.11, 0.46, 24), M.gips, 0.78, 0.23, 0.46); add(g, new THREE.SphereGeometry(0.11, 24, 10, 0, PI * 2, 0, PI / 2), M.card2, 0.78, 0.46, 0.46);
  for (const [x, z, s] of [[-0.02, 0.5, 1], [0.14, 0.52, 1], [0.06, 0.5, 2]]) add(g, new THREE.BoxGeometry(0.13, 0.07, 0.13), M.wood, x, 0.035 + (s - 1) * 0.07, z);
  const q = Wp(ca - 0.82, cb + 0.5); LOHN = mastSign(q[0], Y, q[1], -22, 1.3, 1.6, 1.0, lohnT, true);}

// ---------- Bahnhof an der Strecke ----------
let TICKET; const TS = 1.9;   // Halt des Zuges (Zugmitte)
{const Y = G + 0.05, PY = RY + 0.05; add(scene, slab(rectL(-4.5, -3.0, 0.15, 3.65), G, Y), M.card2); add(scene, slab(rectL(-3.44, -3.02, 0.2, 3.6), G, PY), std('#dbd5c9', {roughness: 0.9}));
  {const o = add(scene, new THREE.BoxGeometry(0.03, 0.004, 3.3), M.white, 0, PY + 0.002, 0, false); o.position.copy(W3(-3.07, PY + 0.002, 1.9)); o.rotation.y = HA;}
  const p = Wp(-3.9, 1.9), g = grp(scene, p[0], Y, p[1]); g.rotation.y = HA; const rt = std('#d3a48c', {roughness: 0.85});
  add(g, new THREE.BoxGeometry(0.44, 0.36, 1.05), M.gips, 0, 0.18, 0); const rf = add(g, prism, rt, 0, 0.36, 0); rf.scale.set(0.52, 0.2, 1.13);
  for (const z of [-0.33, 0.33]) add(g, new THREE.BoxGeometry(0.008, 0.13, 0.17), M.glass, 0.223, 0.2, z, false); add(g, new THREE.BoxGeometry(0.008, 0.22, 0.13), std('#a9a498'), 0.223, 0.11, 0, false);
  add(g, new THREE.BoxGeometry(0.4, 0.022, 2.4), M.white, 0.67, 0.5, 0.1); for (const z of [-0.9, 0.1, 1.1]) add(g, new THREE.BoxGeometry(0.03, 0.429, 0.03), M.steel, 0.55, 0.2745, z);
  for (const z of [-0.5, 0.6]) add(g, new THREE.BoxGeometry(0.07, 0.035, 0.26), M.wood, 0.5, PY - Y + 0.05, z);
  const q = Wp(-4.2, 3.4); TICKET = mastSign(q[0], gy(q[0], q[1]), q[1], -18, 1.7, 1.02, 0.8, ticketT, false);}
const [TB0, TB1] = lineRange(RA, 0);
function trainB(t) {if (t < 20) return -6 + t;                                   // Einstieg: fährt ruhig durchs Bild und verlässt die Platte, während die Kamera beim Plenarsaal ist
  if (t < 70) {if (t < 36.3) {const a = TB0 - 3.2; return TS - (TS - a) * Math.pow(1 - seg(t, 31.6, 36.3), 2);} const u = Math.max(0, t - 45.4); return TS + (u < 3.5 ? 0.25 * u * u : 3.0625 + 1.75 * (u - 3.5));}   // fährt in den Bahnhof ein, hält, fährt ab
  return TB0 - 3.2 + 1.2 * (t - 86);}                                            // Schluss: fährt durch die Totale

// ---------- Kalenderblatt auf dem Kesselhaus, Anhänger unter der Schilderbrücke ----------
const KAL = mastSign(-4.72, G + 0.07 + 1.67, -3.38, -14, 1.2, 1.3, 0.16, kalT, true);
const TAG = grp(GAN, 0, BEAM - 0.33, 0.17);
{for (const s of [-1, 1]) {add(TAG, new THREE.CylinderGeometry(0.007, 0.007, 0.1, 6), M.dark, s * 0.7, -0.05, 0, false); add(TAG, new THREE.BoxGeometry(0.05, 0.022, 0.03), M.steel, s * 0.7, 0, 0, false);}
  boardMesh(TAG, 1.9, 0.5, tagT, 0, -0.34, 0, 0.02);}

// ================= Stifte =================
const pinG = (r, h) => merge([moved(new THREE.CylinderGeometry(r, r * 1.06, h - r * 0.6, 16), 0, (h - r * 0.6) / 2, 0), moved(new THREE.SphereGeometry(r, 16, 8, 0, PI * 2, 0, PI / 2).scale(1, 0.6, 1), 0, h - r * 0.6, 0)]);
const pinM = std('#ffffff', {roughness: 0.5}), C_N = new THREE.Color('#d9d4ca'), C_G = new THREE.Color(GREEN), C_GREY = new THREE.Color('#a39f97'), C_EU = new THREE.Color('#b9c5d8'), tmpC = new THREE.Color();
const pins = (geo, n) => {const m = new THREE.InstancedMesh(geo, pinM, n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return m;};
const setPin = (m, i, x, y, z, kg, c0, bump = 0, sc = 1) => {dum.position.set(x, y, z); dum.rotation.set(0, 0, 0); dum.scale.set(sc, sc * (1 + bump), sc); dum.updateMatrix(); m.setMatrixAt(i, dum.matrix); m.setColorAt(i, tmpC.copy(c0).lerp(C_G, kg));};
const done = m => {m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true;};
const turn = (t, T, d = 0.26) => {const k = seg(t, T, T + d); return [smooth(k), k > 0 && k < 1 ? 0.45 * Math.sin(PI * k) : 0];};   // Stift wird grün und hüpft dabei kurz
const lawn = (x0, x1, z0, z1) => add(scene, slab([[x0, z0], [x1, z0], [x1, z1], [x0, z1]], G, G + 0.018), std('#dde5ca', {roughness: 0.93}));

// ================= Platte P: Plenarsaal =================
const PCX = -13.5, PCZ = 1.6, PROWS = 14, PR0 = 1.45, PDR = 0.2, PRO = PR0 + PDR * (PROWS - 0.5), tierY = k => G + 0.05 + 0.028 * k, SEATS = [];
{const AIS = 0.17, EDG = 0.11, arcs = Array.from({length: PROWS}, (_, k) => (PR0 + PDR * k) * PI / 2 - AIS - EDG), tot = arcs.reduce((a, b) => a + b, 0);
  const n = arcs.map(a => Math.floor(a / tot * 315)), rem = arcs.map((a, i) => [a / tot * 315 - n[i], i]).sort((p, q) => q[0] - p[0]);
  for (let i = 0, m = 315 - n.reduce((a, b) => a + b, 0); i < m; i++) n[rem[i][1]]++;
  // links vom Mittelgang 316 Sitze (die Kanzlermehrheit), rechts 314: zwei Reihen sind dafür um je einen Sitz versetzt
  for (const side of [-1, 1]) for (let k = 0; k < PROWS; k++) {const r = PR0 + PDR * k, c = n[k] + (side < 0 && k === PROWS - 1 ? 1 : 0) - (side > 0 && k === PROWS - 2 ? 1 : 0), t0 = EDG / r, t1 = PI / 2 - AIS / r;
    for (let i = 0; i < c; i++) {const th = t0 + (i + 0.5) / c * (t1 - t0), ang = side < 0 ? th : PI - th; SEATS.push({x: PCX - r * Math.cos(ang), y: tierY(k), z: PCZ - r * Math.sin(ang), ang, k});}}
  SEATS.sort((p, q) => p.ang - q.ang || p.k - q.k);}
const SEATM = pins(pinG(0.056, 0.17), SEATS.length);
let CORD, CORDL;
{const tone = std('#efeae0', {roughness: 0.9, side: THREE.DoubleSide}), WT = 0.75;   // Ränge als Kartonstufen, dahinter die halbrunde Saalwand
  const pts = [new THREE.Vector2(PRO + 0.12, 0), new THREE.Vector2(PRO + 0.12, WT), new THREE.Vector2(PRO, WT)];
  for (let k = PROWS - 1; k >= 0; k--) {const y = tierY(k) - G; pts.push(new THREE.Vector2(PR0 + PDR * (k + 0.5), y), new THREE.Vector2(PR0 + PDR * (k - 0.5), y));}
  pts.push(new THREE.Vector2(PR0 - PDR / 2, 0));
  const lg = new THREE.LatheGeometry(pts, 144, PI / 2, PI).toNonIndexed(); lg.computeVertexNormals(); add(scene, lg, tone, PCX, G, PCZ);
  const pw = PRO + 0.12 - (PR0 - PDR / 2); for (const s of [-1, 1]) {add(scene, new THREE.BoxGeometry(pw, 0.5, 0.09), M.gips, PCX + s * (PR0 - PDR / 2 + pw / 2), G + 0.25, PCZ + 0.045);
    add(scene, rbox(0.24, WT + 0.1, 0.24, 0.012), M.gips, PCX + s * (PRO + 0.06), G + (WT + 0.1) / 2, PCZ + 0.03);}
  const fl = []; for (let i = 0; i <= 48; i++) {const a = i / 48 * PI; fl.push([PCX - Math.cos(a) * (PR0 - PDR / 2), PCZ - Math.sin(a) * (PR0 - PDR / 2)]);}
  const fm = std('#e6e0d4', {roughness: 0.92}); add(scene, slab(fl, G, G + 0.012), fm); add(scene, new THREE.BoxGeometry(2.7, 0.03, 1.15), fm, PCX, G + 0.015, PCZ + 0.62);
  add(scene, rbox(1.9, 0.1, 0.6, 0.012), M.card2, PCX, G + 0.08, PCZ + 0.74); add(scene, rbox(1.5, 0.24, 0.24, 0.014), M.gips, PCX, G + 0.25, PCZ + 0.8);   // Präsidium
  add(scene, rbox(0.3, 0.3, 0.2, 0.014), M.gips, PCX, G + 0.18, PCZ + 0.2);                                                                                  // Rednerpult
  for (const s of [-1, 1]) {const o = add(scene, rbox(0.7, 0.18, 0.18, 0.014), M.gips, PCX + s * 0.78, G + 0.102, PCZ - 0.42); o.rotation.y = s * 0.5;}        // Regierungs- und Bundesratsbank
  // rote Schnur an der Schwelle 316: vom Pfosten vor der ersten Reihe über den Mittelgang zum Pfosten auf der Saalwand
  const A = V3(PCX, G + 0.012 + 0.3, PCZ - 1.1), B = V3(PCX, G + WT + 0.12, PCZ - PRO - 0.06); add(scene, new THREE.CylinderGeometry(0.02, 0.024, 0.3, 12), M.steel, A.x, A.y - 0.15, A.z); add(scene, new THREE.CylinderGeometry(0.02, 0.024, 0.12, 12), M.steel, B.x, B.y - 0.06, B.z);
  for (const q of [A, B]) add(scene, new THREE.SphereGeometry(0.036, 14, 10), M.steel, q.x, q.y, q.z);
  const d = B.clone().sub(A); CORDL = d.length(); const cg = new THREE.CylinderGeometry(0.05, 0.05, 1, 12); cg.translate(0, 0.5, 0); CORD = add(scene, cg, std(RED, {roughness: 0.6}), A.x, A.y, A.z); CORD.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize());
  lawn(-17.9, -14.7, 3.5, 5.6); lawn(-12.3, -9.1, 3.5, 5.6); lawn(-17.9, -9.1, -5.7, -3.4);}

// ================= Platte R1: drei blockierte Vorhaben, Bundesrat =================
const BZ0 = 1.0, BLD = [
  {x: 10.5, W: 2.5, D: 1.5, H: 1.45, name: ['SCHULDEN-', 'BREMSE'], seal: '2/3', T: E.siegel1, cols: [0.68, 0.9, 1.12], ww: 0.13, rows: [[0.16, 0.4], [0.64, 0.9], [1.04, 1.3]]},
  {x: 13.3, W: 2.3, D: 1.5, H: 1.08, name: ['WAHLALTER', '16'], seal: '2/3', T: E.siegel2, cols: [0.74, 1.0], ww: 0.19, rows: [[0.14, 0.4], [0.64, 0.94]]},
  {x: 16.0, W: 2.3, D: 1.5, H: 1.24, name: ['VERMÖGEN-', 'STEUER'], seal: 'BUNDESRAT', T: E.siegel3, cols: [0.72, 1.0], ww: 0.16, rows: [[0.14, 0.4], [0.64, 1.08]]}];
{const tapeG = new THREE.BoxGeometry(1, 0.11, 0.014); tapeG.translate(0.5, 0, 0); const tapeM = std(RED, {roughness: 0.5}), sealM = std(RED, {roughness: 0.45});
  const win = (g, x, y, w, h) => {g.fillStyle = '#aab2ba'; g.fillRect(x, y, w, h); g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(x + w / 2 - 1.5, y, 3, h); g.fillRect(x, y + h * 0.45, w, 3); g.strokeStyle = '#e2ddd1'; g.lineWidth = 5; g.strokeRect(x, y, w, h);};
  const sideT = tex(600, 500, (g, w, h) => {g.fillStyle = '#f6f3ec'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9e4d9'; g.fillRect(0, h - 40, w, 40); for (const x of [120, 300, 480]) for (const y of [90, 280]) win(g, x - 36, y, 72, 110);}), sideM = std('#ffffff', {map: sideT, roughness: 0.85});
  for (const b of BLD) {const g = grp(scene, b.x, G, BZ0), S = 400, Y0 = 0.05; b.g = g;
    const ft = tex(Math.round(b.W * S), Math.round(b.H * S), (c, w, h) => {const X = x => (x + b.W / 2) * S, Yp = y => h - y * S; c.fillStyle = '#f6f3ec'; c.fillRect(0, 0, w, h); c.fillStyle = '#e9e4d9'; c.fillRect(0, Yp(0.1), w, 0.1 * S);
      c.fillStyle = '#e2ddd1'; c.fillRect(X(-0.31), Yp(0.68), 0.62 * S, 0.68 * S); c.fillStyle = '#a9a498'; c.fillRect(X(-0.25), Yp(0.62), 0.5 * S, 0.62 * S); c.fillStyle = '#e2ddd1'; c.fillRect(X(0) - 2.5, Yp(0.62), 5, 0.62 * S);   // Tür im freien Mittelfeld
      for (const s of [-1, 1]) for (const x of b.cols) for (const [y0, y1] of b.rows) win(c, X(s * x - b.ww / 2), Yp(y1), b.ww * S, (y1 - y0) * S);});
    add(g, new THREE.BoxGeometry(b.W + 0.24, Y0, b.D + 0.24), M.card2, 0, Y0 / 2, 0);
    add(g, new THREE.BoxGeometry(b.W, b.H, b.D), [sideM, sideM, M.gips, M.gips, std('#ffffff', {map: ft, roughness: 0.85}), M.gips], 0, Y0 + b.H / 2, 0);
    add(g, rbox(b.W + 0.12, 0.07, b.D + 0.12, 0.01), M.card2, 0, Y0 + b.H + 0.035, 0);
    const sy = Y0 + b.H + 0.07, zs = b.D / 2 - 0.14; for (const s of [-1, 1]) add(g, new THREE.BoxGeometry(0.05, 0.56, 0.05), M.grey, s * 0.78, sy + 0.28, zs - 0.0426);   // Namensschild auf dem Dach
    boardMesh(g, 2.1, 0.68, tex(1050, 340, (c, w, h) => {paper(c, w, h); c.fillStyle = INK; c.textAlign = 'center'; const px = Math.min(...b.name.map(s => fit(c, s, IT8, 150, w - 110))); c.font = IT8.replace('#', px); c.fillText(b.name[0], w / 2, 146); c.fillText(b.name[1], w / 2, 296);}), 0, sy + 0.12 + 0.34, zs, 0.035);
    const ty = Y0 + 0.55, off = 0.03; b.tape = [[-b.W / 2 - off, b.D / 2 + off, 0, b.W + 2 * off], [b.W / 2 + off, b.D / 2 + off, PI / 2, b.D + 2 * off], [b.W / 2 + off, -b.D / 2 - off, PI, b.W + 2 * off], [-b.W / 2 - off, -b.D / 2 - off, -PI / 2, b.D + 2 * off]]
      .map(([x, z, r, len]) => {const m = add(g, tapeG, tapeM, x, ty, z); m.rotation.y = r; m.userData.len = len; return m;});
    const SRd = 0.56, sg = grp(g, 0, Y0 + 0.59, b.D / 2 + off + 0.008); sg.rotation.z = -0.09; b.sg = sg; b.sz = sg.position.z;   // rundes Siegel auf Band und Tür
    const sc = new THREE.CylinderGeometry(SRd, SRd, 0.05, 56); sc.rotateX(PI / 2); add(sg, sc, sealM, 0, 0, 0.025);
    add(sg, new THREE.CircleGeometry(SRd, 56), std('#ffffff', {roughness: 0.45, map: tex(512, 512, (c, w) => {const m = w / 2; c.fillStyle = RED; c.fillRect(0, 0, w, w); c.strokeStyle = '#ffffff'; c.lineWidth = 9; c.beginPath(); c.arc(m, m, m * 0.86, 0, PI * 2); c.stroke();
      c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; const px = fit(c, b.seal, IT8, 250, w * 0.8); c.fillText(b.seal, m, m + px * 0.355);})}), 0, 0, 0.0505, false);}
  // Finanzministerium: breite Stufen; Wahllokal: Urne mit Stimmzettel; Villa: Hecken und Zypressen
  add(scene, new THREE.BoxGeometry(1.1, 0.03, 0.3), M.card2, BLD[0].x, G + 0.015, BZ0 + BLD[0].D / 2 + 0.27);
  {const u = grp(scene, BLD[1].x - 0.78, G, BZ0 + BLD[1].D / 2 + 0.6); add(u, rbox(0.4, 0.4, 0.4, 0.02), M.gips, 0, 0.2, 0); add(u, rbox(0.44, 0.05, 0.44, 0.012), M.grey, 0, 0.425, 0); add(u, new THREE.BoxGeometry(0.24, 0.006, 0.03), M.dark, 0, 0.452, 0, false);
    const z = add(u, new THREE.BoxGeometry(0.2, 0.26, 0.008), M.white, 0, 0.56, 0.012); z.rotation.x = 0.16;}
  {const hm = std('#c3d4ab', {roughness: 0.95}), x = BLD[2].x, z = BZ0 + BLD[2].D / 2 + 0.5; for (const s of [-1, 1]) {add(scene, rbox(0.62, 0.17, 0.17, 0.04), hm, x + s * 0.8, G + 0.085, z); const c = new THREE.ConeGeometry(0.09, 0.52, 14); add(scene, c, hm, x + s * 1.3, G + 0.26, BZ0 - 0.3);}}
  lawn(9.3, 17.2, -5.6, -1.0); lawn(18.2, 23.9, 3.2, 5.6);}
const LAENDER = [['BW', 6, 1], ['BY', 6, 0], ['BE', 4, 0], ['BB', 4, 0], ['HB', 3, 1], ['HH', 3, 1], ['HE', 5, 0], ['MV', 3, 1], ['NI', 6, 1], ['NW', 6, 1], ['RP', 4, 0], ['SL', 3, 0], ['SN', 4, 0], ['ST', 4, 0], ['SH', 4, 1], ['TH', 4, 0]];
const BRX = 21.0, BRZ = -1.0, TRAYS = [], BRP = [], C_CARD = new THREE.Color('#f4f0e7'), C_MARK = new THREE.Color('#7fcf93');
{let mk = 0; LAENDER.forEach(([kz, n, gr], i) => {const x = BRX + (i % 4 - 1.5) * 1.38, z = BRZ + (Math.floor(i / 4) - 1.5) * 1.25, mat = std('#f4f0e7', {roughness: 0.9});
    const top = std('#f4f0e7', {roughness: 0.9, map: tex(520, 328, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(70,62,50,0.5)'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = IT7.replace('#', 118); g.fillText(kz, w / 2, 282);
      g.strokeStyle = 'rgba(70,62,50,0.16)'; g.lineWidth = 3; g.strokeRect(12, 12, w - 24, h - 24);})});
    const g = grp(scene, x, G, z); add(g, new THREE.BoxGeometry(1.3, 0.07, 0.82), [mat, mat, top, mat, mat, mat], 0, 0.035, 0); TRAYS.push({g, mat, top, gr, j: gr ? mk++ : -1, x, z});
    for (let q = 0; q < n; q++) BRP.push({tr: i, x: x + (q - (n - 1) / 2) * 0.2, z: z - 0.17, gr});});
  let q = 0; for (const p of BRP) p.q = p.gr ? q++ : -1;}
const BRM = pins(pinG(0.062, 0.2), BRP.length);

// ================= Platte R2: Autowerk im Ring der 27, Länderkarte, zwei Sitzblöcke =================
const EUX = 27.9, EUZ = 0.3, EUN = 27; let EUS;
{const pts = [new THREE.Vector2(1.98, 0), new THREE.Vector2(1.98, 0.07), new THREE.Vector2(1.62, 0.07), new THREE.Vector2(1.62, 0)], lg = new THREE.LatheGeometry(pts, 120).toNonIndexed(); lg.computeVertexNormals();
  add(scene, lg, std('#ebe6da', {roughness: 0.9, side: THREE.DoubleSide}), EUX, G, EUZ);
  const cp = []; for (let i = 0; i < 72; i++) {const a = i / 72 * PI * 2; cp.push([EUX + Math.cos(a) * 1.62, EUZ + Math.sin(a) * 1.62]);} add(scene, slab(cp, G, G + 0.02), M.card2);
  const em = pins(pinG(0.06, 0.2), EUN); for (let i = 0; i < EUN; i++) {const a = i / EUN * PI * 2; setPin(em, i, EUX + Math.sin(a) * 1.8, G + 0.07, EUZ + Math.cos(a) * 1.8, 0, C_EU);} done(em);
  const g = grp(scene, EUX, G + 0.02, EUZ); halle(grp(g, -0.3, 0, -0.45), 1.6, 0.85, 0.42, 4, std('#ece7dc', {roughness: 0.85}), std('#d6d0c4', {roughness: 0.85})); add(g, new THREE.BoxGeometry(0.4, 0.3, 0.012), std('#a9a498'), -0.3, 0.15, -0.019, false);
  const cc = ['#fbfaf6', '#e6e1d6', '#c7c9ca', '#f3efe6', '#d9d4c8'], cb = new THREE.InstancedMesh(carGeo.body, vMat, 5), cd = new THREE.InstancedMesh(carGeo.det, dMat, 5);   // geparkte Autos an Ladesäulen
  for (let i = 0; i < 5; i++) {dum.position.set(EUX - 1.0 + i * 0.36, G + 0.02, EUZ + 0.62); dum.rotation.set(0, PI, 0); dum.scale.setScalar(1); dum.updateMatrix(); cb.setMatrixAt(i, dum.matrix); cd.setMatrixAt(i, dum.matrix); cb.setColorAt(i, new THREE.Color(cc[i]));
    add(g, rbox(0.06, 0.2, 0.05, 0.012), M.white, -1.0 + i * 0.36, 0.1, 0.27); add(g, new THREE.BoxGeometry(0.036, 0.04, 0.004), M.glass, -1.0 + i * 0.36, 0.15, 0.297, false);}
  for (const m of [cb, cd]) {m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m);}
  EUS = mastSign(EUX - 1.3, G + 0.02, EUZ - 0.5, -6, 0.95, 0.6, 0.78, tex(475, 300, (c, w, h) => {paper(c, w, h); c.fillStyle = INK; c.textAlign = 'center'; fit(c, 'EU', IT8, 230, w - 120); c.fillText('EU', w / 2, 232);}), false);
  lawn(26.0, 29.8, 3.2, 5.6); lawn(26.0, 29.8, -5.6, -2.6);}
const MX = 33.0, MZ = -1.8, MAPH = 6.4, LANDM = []; let BWM = null;
{const geo = await (await fetch(new URL('../data/bundeslaender.geo.json', import.meta.url))).json();   // Umrisse: isellsoap/deutschlandGeoJSON (gemeinfrei), siehe data/QUELLE.txt
  const k = MAPH / (55.06 - 47.27), c0 = Math.cos(51.2 * PI / 180), prj = ([lo, la]) => [(lo - 10.45) * c0 * k, (la - 51.165) * k];
  const sArea = p => {let s = 0; for (let i = 0; i < p.length; i++) {const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1];} return s / 2;};
  const dp = (p, eps) => {const keep = new Uint8Array(p.length); keep[0] = keep[p.length - 1] = 1; const st = [[0, p.length - 1]];
    while (st.length) {const [a, b] = st.pop(); let md = 0, mi = -1; const ax = p[a][0], ay = p[a][1], dx = p[b][0] - ax, dy = p[b][1] - ay, l = Math.hypot(dx, dy) || 1;
      for (let i = a + 1; i < b; i++) {const d = Math.abs((p[i][0] - ax) * dy - (p[i][1] - ay) * dx) / l; if (d > md) {md = d; mi = i;}} if (md > eps) {keep[mi] = 1; st.push([a, mi], [mi, b]);}}
    return p.filter((_, i) => keep[i]);};
  const ring = (r, inset) => {let p = r.map(prj); if (Math.hypot(p[0][0] - p[p.length - 1][0], p[0][1] - p[p.length - 1][1]) < 1e-9) p.pop(); if (p.length < 4) return null;
    let far = 0, fd = 0; p.forEach((q, i) => {const d = Math.hypot(q[0] - p[0][0], q[1] - p[0][1]); if (d > fd) {fd = d; far = i;}});
    p = [...dp(p.slice(0, far + 1), 0.009).slice(0, -1), ...dp([...p.slice(far), p[0]], 0.009).slice(0, -1)]; if (p.length < 3) return null;
    const sg = Math.sign(sArea(p)) || 1, n = p.length;   // Kante leicht nach innen versetzen: zwischen den Länderplatten bleibt eine feine Fuge
    return p.map((q, i) => {const a = p[(i + n - 1) % n], b = p[(i + 1) % n]; let nx = -(b[1] - a[1]), ny = b[0] - a[0]; const l = Math.hypot(nx, ny) || 1; return new THREE.Vector2(q[0] + nx / l * sg * inset, q[1] + ny / l * sg * inset);});};
  add(scene, new THREE.BoxGeometry(5.2, 0.05, 6.9), M.card2, MX, G + 0.025, MZ);
  const tones = ['#f2eee5', '#e6e1d5', '#ece8de', '#ddd7ca'], BT = 0.012;
  geo.features.forEach((f, i) => {const id = f.properties.id, polys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates], shapes = [];
    for (const pl of polys) {const o = ring(pl[0], 0.013); if (!o || Math.abs(sArea(o.map(v => [v.x, v.y]))) < 0.012) continue; const sh = new THREE.Shape(o);
      for (const hr of pl.slice(1)) {const hp = ring(hr, -0.013); if (hp && Math.abs(sArea(hp.map(v => [v.x, v.y]))) > 0.01) sh.holes.push(new THREE.Path(hp));} shapes.push(sh);}
    const city = ['DE-BE', 'DE-HB', 'DE-HH'].includes(id), h = city ? 0.17 : 0.09 + (i * 7 % 4) * 0.018;
    const eg = new THREE.ExtrudeGeometry(shapes, {depth: h, bevelEnabled: true, bevelThickness: BT, bevelSize: 0.01, bevelOffset: -0.01, bevelSegments: 1, curveSegments: 1}); eg.rotateX(-PI / 2);
    const m = add(scene, eg, std(tones[i % 4], {roughness: 0.85}), MX, G + 0.05 + BT, MZ); LANDM.push(m); if (id === 'DE-BW') BWM = m;});
  if (!BWM) throw new Error('Karte: Baden-Württemberg fehlt');}
// zwei gleich große Sitzblöcke (je 7 × 8 = 56 Stifte): einer wird grün, der graue rückt heran – allein reicht es auch dort nicht
const BKZ = 3.6, BKN = 56, BKG = pins(pinG(0.056, 0.17), BKN), BKP = pins(pinG(0.056, 0.17), BKN), TRL = add(scene, new THREE.BoxGeometry(1.75, 0.07, 1.95), M.card, MX - 0.92, G + 0.035, BKZ), TRR = add(scene, new THREE.BoxGeometry(1.75, 0.07, 1.95), M.card, MX + 0.92, G + 0.035, BKZ);

// kleine, schräg liegende Schilder hinter den Blöcken (zwischen Karte und Block)
const blockSign = (txt, col) => {const g = grp(scene, MX, G + 0.016, BKZ - 1.5); g.rotation.x = -PI / 3;
  boardMesh(g, 1.5, 0.5, tex(750, 250, (c, w, h) => {paper(c, w, h); c.fillStyle = col; c.textAlign = 'center'; fit(c, txt, IT8, 150, w - 110); c.fillText(txt, w / 2, 172);}), 0, 0.25, 0, 0.03); return g;};
const LBG = blockSign('Grüne', GREEN), LBP = blockSign('Partner', '#6f6b64');

// ---------- einzelne Modellbäume auf den Rasenflächen der neuen Platten ----------
{const R = rng(63), list = [], spots = [[26.6, -4.6], [27.7, -3.6], [28.9, -4.7], [9.9, -4.8], [10.9, -3.9], [9.8, -2.6]];
  for (const [x, z] of spots) {const r = 0.15 + R() * 0.07; list.push({x, z, r, th: 0.12 + R() * 0.08, c: R() < 0.5 ? '#b9cf9e' : '#a4c189'});}
  inst(scene, new THREE.IcosahedronGeometry(1, 3), std('#ffffff', {roughness: 0.95}), list.map(t => ({p: [t.x, G + 0.018 + t.th + t.r * 0.82, t.z], s: [t.r, t.r * 0.95, t.r], c: t.c})));
  inst(scene, new THREE.CylinderGeometry(0.014, 0.018, 1, 6), std('#b7a585', {roughness: 0.8}), list.map(t => ({p: [t.x, G + 0.018 + t.th / 2, t.z], s: [1, t.th + 0.04, 1]})));}

// ---------- Zählungen nachrechnen (bricht ab, wenn eine nicht stimmt) ----------
const COUNTS = {sitze: SEATS.length, gruen: 110, links_der_schnur: SEATS.filter(s => s.ang < PI / 2).length, bundesrat: BRP.length, laendergruppen: TRAYS.length, gruene_laender: TRAYS.filter(t => t.gr).length, bundesrat_gruen: BRP.filter(p => p.gr).length,
  eu: EUN, karte: LANDM.length, block: BKN};
if (COUNTS.sitze !== 630 || COUNTS.links_der_schnur !== 316 || COUNTS.bundesrat !== 69 || COUNTS.laendergruppen !== 16 || COUNTS.gruene_laender !== 7 || COUNTS.bundesrat_gruen !== 31 || COUNTS.eu !== 27 || COUNTS.karte !== 16) throw new Error('Zählung stimmt nicht: ' + JSON.stringify(COUNTS));

// ---------- Licht: der Schattenbereich folgt der Kamera (auf Texel gerastet, damit Schattenkanten nicht wandern) ----------
scene.add(new THREE.HemisphereLight('#f4f6ff', '#cfc4b0', 0.5));
const key = new THREE.DirectionalLight('#fff0db', 3.4); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 3.5; scene.add(key, key.target);
const fill = new THREE.DirectionalLight('#e6eeff', 0.35); fill.position.set(9, 6, 6); scene.add(fill);
const LDIR = V3(-11, 17, 8.5).normalize(), LR = V3().crossVectors(V3(0, 1, 0), LDIR).normalize(), LU = V3().crossVectors(LDIR, LR).normalize();
function aimLight(c, S) {const tx = 2 * S / 4096, a = c.dot(LR), b = c.dot(LU), p = c.clone().addScaledVector(LR, Math.round(a / tx) * tx - a).addScaledVector(LU, Math.round(b / tx) * tx - b);
  key.target.position.copy(p); key.position.copy(p).addScaledVector(LDIR, 70); const sc = key.shadow.camera; sc.left = -S; sc.right = S; sc.top = S; sc.bottom = -S; sc.near = 5; sc.far = 150; sc.updateProjectionMatrix(); key.target.updateMatrixWorld(); key.updateMatrixWorld();}

// ---------- Kamera: eine durchgehende Fahrt (Stützpunkte: Zeit, Ziel, Azimut, Höhenwinkel, Abstand, Blende, Bildwinkel) ----------
const END = V3(-0.1, 0.85, 0.39), MIDP = SIGN.clone().lerp(END, 0.7), sx = SIGN.x, sy = SIGN.y, sz = SIGN.z;
const K = (t, x, y, z, az, el, d, ap, fov = 26) => ({t, x, y, z, az, el, ld: Math.log(d), la: Math.log(ap), fov});
const KEYS = [
  K(-3.3, sx, sy - 0.42, sz, -37.5, 2.5, 16.4, 0.005, 28), K(3.1, sx + 0.05, sy - 0.45, sz, -36, 5, 14.0, 0.004, 28), K(4.6, MIDP.x, MIDP.y + 1.3, MIDP.z, -32, 23, 38, 0.0003, 27),   // 1 Einstieg: Zufahrt auf die Tafel von Bild 0 an, Rückfahrt
  K(6.4, END.x, END.y, END.z, -29, 31, 68, 0.00002), K(10.3, -0.5, 0.85, 0.39, -27.5, 31.5, 65, 0.00002),
  K(13.6, -13.5, 0.3, 0.35, 0, 43, 42, 0.0008), K(19.6, -13.5, 0.3, 0.35, 0, 44.5, 41.2, 0.0007), K(23.7, -13.5, 0.3, 0.3, 0, 46.5, 40.6, 0.0004), K(26.3, -13.5, 0.3, 0.3, 0, 47.5, 40.2, 0.0004),   // 2 Plenarsaal, genau mittig
  K(28.3, -5.5, 4.4, 1.2, -16, 34, 36.5, 0.0005), K(29.9, 0.9, 3.15, 2.3, -30, 22, 32, 0.0006), K(31.8, 1.0, 3.15, 2.3, -29, 22.5, 31, 0.0006), K(33.9, -5.85, 3.3, -1.6, -18, 27, 30.5, 0.0006), K(37.7, -5.75, 3.3, -1.5, -16.5, 27.5, 29.6, 0.0006),      // 3 Programm
  K(40.8, -1.6, 2.0, -0.3, -12, 33, 47.5, 0.0001), K(44.4, -1.5, 2.0, -0.2, -13, 32.5, 46.2, 0.0001),                                                                                             // 4 ginge sofort
  K(48.3, sx + 0.5, sy - 1.42, sz + 0.47, -43, 5, 22.4, 0.003), K(51.5, sx + 0.5, sy - 1.42, sz + 0.47, -43.2, 5.2, 22.0, 0.003), K(55.0, sx + 0.5, sy - 1.42, sz + 0.47, -43.4, 5.4, 21.6, 0.003),                                        // Anhänger, 5 ruhig
  K(57.9, 11.45, 1.85, 1.5, -3, 24, 24.6, 0.0005), K(63.6, 11.48, 1.85, 1.5, -2, 24.3, 23.6, 0.0005), K(65.7, 15.05, 1.85, 1.5, -1, 24.5, 24.0, 0.0005), K(68.3, 15.1, 1.85, 1.5, 0, 24.6, 23.2, 0.0005),  // 6 blockiert: erst Haus 1 und 2, dann Haus 2 und 3
  K(70.3, 21.0, 0.1, -0.95, 0, 58, 26.0, 0.0006), K(75.4, 21.0, 0.1, -0.95, 0, 59, 25.2, 0.0006),                                                                                                // 7 Bundesrat
  K(77.5, 27.9, 0.4, 0.3, -6, 42, 21.4, 0.0008), K(79.4, 28.0, 0.4, 0.3, -5, 42.5, 20.8, 0.0008),                                                                                                 // 8 EU
  K(80.9, 33.0, 0.2, -1.4, -2, 54, 27.4, 0.0006), K(84.6, 33.0, 0.2, -1.4, -1, 54.5, 26.6, 0.0006), K(86.1, 33.1, 0.2, 0.0, -0.5, 50, 35.8, 0.0004), K(88.9, 33.1, 0.2, 0.0, 0, 50, 35.2, 0.0004),   // 9 Karte
  K(93.8, 3.8, 0, 0.5, -68, 33, 139, 0.00002), K(97.6, 3.8, 0, 0.5, -67.4, 33.3, 136.5, 0.00002)];                                                                                                    // 10 Totale
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
const KT = KEYS.map(k => k.t), KCH = {}; for (const c of ['x', 'y', 'z', 'az', 'el', 'ld', 'la', 'fov']) KCH[c] = KEYS.map(k => k[c]);
function camAt(t) {const f = c => mono(KT, KCH[c], t), tg = V3(f('x'), f('y'), f('z')), A = f('az') * PI / 180, El = f('el') * PI / 180, d = Math.exp(f('ld'));
  cam.position.copy(tg).add(V3(Math.cos(El) * Math.sin(A), Math.sin(El), Math.cos(El) * Math.cos(A)).multiplyScalar(d)); cam.fov = f('fov');
  cam.near = clamp(d * 0.25, 1.5, 30); cam.far = 1500; cam.updateProjectionMatrix(); cam.lookAt(tg); cam.updateMatrixWorld(); return {tg, d, ap: Math.exp(f('la'))};}

// ---------- Nachbearbeitung: Kontaktschatten (N8AO), Tiefenschärfe, leichte Vignette; doppelte Auflösung gegen Treppchen ----------
const SS = +(Q.get('ss') || 2);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W * SS, H * SS, {type: THREE.HalfFloatType})); composer.setPixelRatio(SS); composer.setSize(W, H);
const ao = new N8AOPass(scene, cam, W * SS, H * SS); Object.assign(ao.configuration, {aoRadius: 0.55, distanceFalloff: 1, intensity: 3.4, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, gammaCorrection: false, color: new THREE.Color('#3a2f22')});
composer.addPass(ao);
const BOKEH = [0, 1].map(() => {const b = new BokehPass(scene, cam, {focus: 10, aperture: 0, maxblur: 0.015}); composer.addPass(b);
  const r0 = b.render.bind(b); b.render = (...a) => {const bg = scene.background; scene.background = null; r0(...a); scene.background = bg;}; return b;});
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.06 + 0.5, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.08); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }'}));
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.85; vg.uniforms.darkness.value = 0.55; composer.addPass(vg);}

// ---------- Zeit: der ganze Zustand aus t ----------
const BWG = new THREE.Color(GREEN), BW0 = BWM.material.color.clone(), CENTER = V3(XC, 0, 0.5);
function setT(t) {
  // Landschaft: Klapptafel kippt 2,1–2,9 s über die waagerechte Achse und federt kurz nach; Verkehr, Windräder, Zug, Dampf
  const u = seg(t, 2.1, E.tafel), af = t - E.tafel; FLAP.rotation.x = PI * eio(u) + (af > 0 ? 0.09 * Math.exp(-af * 7) * Math.sin(af * 19) : 0);
  driveAll(t); for (const o of ROTORS) o.r.rotation.z = o.ph - t * 1.5;
  {const b = trainB(t), p = Wp(RA, b); TRAIN.position.set(p[0], 0, p[1]); for (const w of WAG) {const bw = b + w.position.z; w.scale.setScalar(Math.max(1e-4, smooth(clamp(Math.min(bw - TB0 - 0.62, TB1 - 0.62 - bw) / 0.25)))); w.visible = w.scale.x > 1e-3;}}
  const ks = 1 - smooth(seg(t, E.kohle, E.kohle + 2.6));   // Dampf versiegt mit dem Kohleausstieg
  for (const s of STEAM) {const ph = (((s.i + 0.3) / NSTEAM + t * 0.04) % 1 + 1) % 1, r = s.tw.r * (0.6 - 0.34 * ph) * s.k, w = s.tw.r * (0.12 + 0.14 * ph);
    s.s.position.set(s.tw.x + Math.cos(s.a) * w - ph * ph * 0.3, s.tw.y + ph * 1.25, s.tw.z + Math.sin(s.a) * w - ph * ph * 0.1); const q = Math.max(1e-4, ks * r * smooth(clamp((1 - ph) * 3.5)) * smooth(clamp(ph * 7 + 0.45))); s.s.scale.set(q, q * 0.9, q); s.s.visible = ks > 0.002;}
  show(LOHN.g, pop(t, E.lohn)); show(KAL.g, pop(t, E.kohle)); show(TICKET.g, pop(t, E.ticket)); show(EUS.g, pop(t, E.eu, 0.5));
  for (const [s, T] of [[LOHN, E.haken1], [KAL, E.haken2]]) {show(s.fg, pop(t, T, 0.36)); s.fl.scale.x = Math.max(1e-3, back(seg(t, T + 0.14, T + 0.56)));}
  {const a = t - E.umstritten; show(TAG, pop(t, E.umstritten, 0.3)); TAG.rotation.x = a > 0 ? -0.6 * Math.exp(-a * 1.9) * Math.cos(a * 5.4) : 0;}
  // Plenarsaal: 110 Sitze werden von links her grün, dann spannt sich die rote Schnur an der Schwelle 316
  SEATS.forEach((s, i) => {const [kg, bp] = i < 110 ? turn(t, E.n110 + i * 0.0145) : [0, 0]; setPin(SEATM, i, s.x, s.y, s.z, kg, C_N, bp);}); done(SEATM);
  {const c = eio(seg(t, E.n316, E.n316 + 0.6)); CORD.visible = c > 1e-3; CORD.scale.set(1, Math.max(1e-3, CORDL * c), 1);}
  // Gebäude: Absperrband legt sich herum, dann setzt das Siegel auf
  for (const b of BLD) {const U = seg(t, b.T - 0.95, b.T - 0.2) * 4; b.tape.forEach((m, i) => {const k = clamp(U - i); m.visible = k > 1e-3; m.scale.x = Math.max(1e-3, m.userData.len * k);});
    const us = seg(t, b.T - 0.3, b.T), a = t - b.T; b.sg.visible = us > 0; b.sg.position.z = b.sz + 0.9 * (1 - us * us); b.sg.scale.setScalar((0.6 + 0.4 * us) * (1 + (a > 0 ? 0.1 * Math.exp(-a * 11) * Math.cos(a * 24) : 0)));}
  // Bundesrat: sieben Ländergruppen heben sich leicht, dann werden ihre 31 Stifte grün
  for (const tr of TRAYS) {const k = tr.gr ? eio(seg(t, 70.0 + tr.j * 0.1, 70.45 + tr.j * 0.1)) : 0; tr.lift = 0.06 * k; tr.g.position.y = G + tr.lift; tr.mat.color.copy(C_CARD).lerp(C_MARK, k); tr.top.color.copy(tr.mat.color);}
  BRP.forEach((p, i) => {const [kg, bp] = p.gr ? turn(t, E.n31 + p.q * 0.024) : [0, 0]; setPin(BRM, i, p.x, G + 0.07 + TRAYS[p.tr].lift, p.z, kg, C_N, bp);}); done(BRM);
  // Karte: Baden-Württemberg hebt sich und wird grün; Sitzblöcke
  {const k = eio(seg(t, E.bw, E.bw + 0.9)); BWM.position.y = G + 0.05 + 0.012 + 0.34 * k; BWM.material.color.copy(BW0).lerp(BWG, smooth(seg(t, E.bw + 0.15, E.bw + 0.8)));
    const sl = 0.6 * (1 - eio(seg(t, 87.9, 89.1))), bs = pop(t, 85.85, 0.45), bv = bs > 1e-3, xl = MX - 0.92, xr = MX + 0.92 + sl;   // die Blöcke erscheinen erst, wenn die Kamera von der Karte zurückfährt
    TRL.position.x = LBG.position.x = xl; TRR.position.x = LBP.position.x = xr; for (const o of [TRL, TRR, LBG, LBP]) show(o, bs); BKG.visible = BKP.visible = bv;
    for (let i = 0; i < BKN; i++) {const c = i % 7, r = Math.floor(i / 7), lx = (c - 3) * 0.215 * bs, z = BKZ + (r - 3.5) * 0.215 * bs, [kg, bp] = turn(t, 86.5 + i * 0.016), sc = Math.max(bs, 1e-3); setPin(BKG, i, xl + lx, G + 0.07, z, kg, C_N, bp, sc); setPin(BKP, i, xr + lx, G + 0.07, z, 0, C_GREY, 0, sc);} done(BKG); done(BKP);}
  // Kamera, Licht, Schärfe
  const k = camAt(t), w = smooth(seg(k.d, 60, 110)); aimLight(V3(k.tg.x, 0, k.tg.z).lerp(CENTER, w), clamp(0.42 * k.d, 13, 30));
  for (const b of BOKEH) {b.uniforms.focus.value = cam.position.distanceTo(k.tg); b.uniforms.aperture.value = k.ap * 0.7;}}
function render(t) {setRenderer(); renderer.setRenderTarget(null); setT(t); composer.render();}
globalThis.LAND = {scene, cam, THREE, setT, camAt, composer, COUNTS, KEYS};
setT(0);
return {render};
}
