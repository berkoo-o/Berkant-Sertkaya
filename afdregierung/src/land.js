// „Was wäre, wenn die AfD regiert?“ – Szene „Modellland“ für das ganze Video nach dem Einstieg A (20.12.2026).
// Grundlage ist das Modellland aus gruene/src/land.js (vier Schichtholzplatten in einer Reihe, x von links nach rechts):
//   P  Plenarsaal: 630 Sitzstifte, die 200 rechts sind blau (AfD), rote Schnur an der Schwelle 316 (rechts vom Mittelgang 316 Sitze)
//   L  Landschaft mit den Vorhaben: Schild „Asyl“ an der Autobahn, Atomkraftwerk (Kühltürme ohne Dampf), Güterzug am roten Signal
//      mit Schild „Sanktionen“, Ring der 27 EU-Staaten mit Schild „Bund europäischer Nationen“, Rüstungsbetrieb mit Lkw und Schranke
//   R1 blockiert: Gebäude „Grundgesetz“ (Siegel 2/3) und „Menschenwürde“ (Siegel NIE), Bundesrat mit 69 Stiften (4 blau), „Abschiebung“ (Siegel LÄNDER)
//   R2 „Rundfunk“ (Siegel LÄNDER), Atomkraftwerk im Rückbau (Siegel RÜCKBAU), Reliefkarte der Länder (Sachsen-Anhalt hebt sich),
//      kleiner Landtag mit 83 Stiften (39 AfD, 4 BSW, Schnur an der Mehrheit 42)
// create({renderer, W, H, hook}) → {render(t), camAt}; t = Sprechzeit in Sekunden (Take neu_take1). Der ganze Zustand hängt nur von t ab.
// hook = {keys, R0, outer} aus einstieg.js: die Kamera setzt dessen Fahrt maßstäblich über dem Plenarsaal fort (Überblendung 6,7–7,2 s Videozeit).
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';

// Zeitpunkte der sichtbaren Ereignisse (Sprechzeit in s, Take neu_take1); dieselben Werte stehen in afdregierung/events.json für das Tonskript.
export const EVENTS = {blende0: 6.55, blende1: 7.05, n200: 12.95, n316: 17.2, luecke: 17.75, ablehnen: 20.55,
  klappt: 23.15, asyl: 25.9, akw: 29.7, sankt: 30.85, eu: 32.95, ben: 33.95,
  waffen: 38.05, stopp: 42.2, haken1: 42.75, eu27: 44.9, nein: 47.1, frei: 48.35, haken2: 49.0,
  siegel1: 53.89, siegel2: 57.15, st4a: 59.6, st4: 60.39, siegel3: 64.2, siegel4: 64.6, siegel5: 67.44,
  st: 69.5, landtag: 72.6, mehrheit: 74.95, stelle: 76.95, haken3: 78.69, bsw: 82.14, totale: 83.84};
const E = EVENTS;

export async function create({renderer, W = 1080, H = 1920, hook = null}) {
const PI = Math.PI, RED = '#E01E2B', AFD = '#1a8fdc', INK = '#1d1d1b', GOLD = '#e2b443', BSW = '#a35bff';
const Q = new URLSearchParams(location.search);
// Stil (21.12.2026): dunkles Modellland wie im Video über die Grünen (Platten, Autobahn, Straßen, Verkehr, Bäume, Häuser), aber im Nachtlook des Einstiegs.
// ?look=studio zeigt die Fassung davor (einzelne Exponate im leeren dunklen Studio), ?look=hell das verworfene helle Modellland.
const LOOK = Q.get('look'), HELL = LOOK === 'hell', STUDIO = LOOK === 'studio', DARK = !HELL, NIGHT = DARK && !STUDIO;
// Leuchtende Details im Nachtlook (Fenster, Scheinwerfer, Laternen): Farbwerte über 1, die das Material als Eigenlicht ausgibt
const HDR = (hex, k) => new THREE.Color(hex).multiplyScalar(k), LAMPC = NIGHT ? HDR('#ffe9b0', 3.2) : '#fff3c4', GLOW = m => {m.onBeforeCompile = sh => {sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>',
  '#include <emissivemap_fragment>\n#ifdef USE_COLOR\n{float gl = step(1.4, max(vColor.r, max(vColor.g, vColor.b))); totalEmissiveRadiance += vColor.rgb * gl * 0.55; diffuseColor.rgb *= 1.0 - gl;}\n#endif');}; return m;};
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));
const setRenderer = () => {renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMappingExposure = DARK ? 1.05 : 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = true; renderer.autoClear = true;};
setRenderer();
// N8AO: video.html kennt in seiner Importmap weder "n8ao" noch dessen Abhängigkeiten. Wenn der direkte Import scheitert, wird die Datei geladen und mit aufgelösten Pfaden als Modul eingebunden.
const {N8AOPass} = await import('n8ao').catch(async () => {const nm = new URL('../../node_modules/', import.meta.url).href; let src = await (await fetch(nm + 'n8ao/dist/N8AO.js')).text();
  src = src.replace('from "three/examples/jsm/postprocessing/Pass.js"', 'from "three/addons/postprocessing/Pass.js"').replace('from "postprocessing"', 'from "' + nm + 'postprocessing/build/index.js"').replace(/\/\/# sourceMappingURL=.*/, '');
  const url = URL.createObjectURL(new Blob([src], {type: 'text/javascript'})); try {return await import(url);} finally {URL.revokeObjectURL(url);}});
const scene = new THREE.Scene();
const DROP = [], KIDS = () => scene.children.length;   // Landschaft, Platten und Stadtdetails: im dunklen Studio am Ende aus der Szene genommen
const GEO = await (await fetch(new URL('../data/bundeslaender.geo.json', import.meta.url))).json();   // Umrisse: isellsoap/deutschlandGeoJSON (gemeinfrei)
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
  dark: std('#55534f', {roughness: 0.7}), glass: std('#4b525b', {roughness: 0.25, metalness: 0.2}), afd: std(AFD, {roughness: 0.55}), pv: std('#3d4b5e', {roughness: 0.35, metalness: 0.2}),
  white: std('#fbfaf6', {roughness: 0.6}), tyre: std('#3b3a39', {roughness: 0.8})};
if (DARK) {M.card2 = std('#232a3a', {roughness: 0.62, metalness: 0.06}); M.glass = std('#1a2030', {roughness: 0.22, metalness: 0.35});
  for (const m of [M.card2, M.glass]) m.userData.keep = true;}
const TREEC = ['#a3c47e', '#8db56b', '#b5cf8e', '#7ea663'];   // Laub: gelbliches Grün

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
// Nachtlook: Fenster der Dorfhäuser als Leuchtkarte (drei Fassungen, je ein oder zwei der drei Fenster erleuchtet)
const wallE = [[1, 0, 1], [0, 1, 0], [1, 1, 0]].map(on => tex(256, 128, (g, w, h) => {g.fillStyle = '#000000'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffffff'; on.forEach((o, i) => {if (o) {g.fillRect(31 + i * 76, 35, 18, 22); g.fillRect(55 + i * 76, 35, 18, 22); g.fillRect(31 + i * 76, 63, 18, 24); g.fillRect(55 + i * 76, 63, 18, 24);}});}));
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
const D0 = KIDS(), BGO = [], LEDM = [];
{const FL0 = '#ddd7cc', FL1 = '#9e988d', RF = 280;   // der Boden nimmt keine Schatten an: neben den Platten liegt nur ihr eigener weicher Schatten
  const ft = tex(1024, 1024, (g, w) => {const c = w / 2, gr = g.createRadialGradient(c, c, 0, c, c, c); for (let i = 0; i <= 12; i++) gr.addColorStop(0.14 + i / 12 * 0.5, mixHex(FL0, FL1, smooth(i / 12))); g.fillStyle = gr; g.fillRect(0, 0, w, w);});
  const fi = add(scene, new THREE.CircleGeometry(RF, 128), std('#ffffff', {map: ft, roughness: 0.95}), XC, -0.98, 0, false); fi.rotation.x = -PI / 2; fi.receiveShadow = false;
  const fo = add(scene, new THREE.RingGeometry(RF, 1100, 128, 1), std(FL1, {roughness: 0.95}), XC, -0.98, 0, false); fo.rotation.x = -PI / 2; fo.receiveShadow = false;
  const bt = tex(8, 512, (g, w, h) => {const gr = g.createLinearGradient(0, h, 0, 0); for (let i = 0; i <= 12; i++) gr.addColorStop(0.01 + i / 12 * 0.43, mixHex(MID, BG, smooth(i / 12))); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const bd = new THREE.Mesh(new THREE.CylinderGeometry(760, 760, 250, 96, 1, true), new THREE.MeshBasicMaterial({map: bt, side: THREE.BackSide, fog: false})); bd.position.set(XC, 124, 0); scene.add(bd); BGO.push(fi, fo, bd);}
const plyM = (rep) => {const t = plyT.clone(); t.repeat.set(rep, 1); t.needsUpdate = true; return std('#ffffff', {map: t, roughness: 0.62});};
for (const [x0, x1] of PLATES) {const w = x1 - x0, cx = (x0 + x1) / 2, vt = veneerT.clone(); vt.repeat.set(w / 5.3, 3); vt.offset.set(cx * 0.13, 0); vt.needsUpdate = true; const vm = std('#ffffff', {map: vt, roughness: 0.6});
  add(scene, new THREE.BoxGeometry(w, 0.72, BD), [plyM(5), plyM(5), vm, vm, plyM(w / 2.65), plyM(w / 2.65)], cx, -0.36, BCZ);
  {const lm = std('#9c8f78', {roughness: 0.9}); LEDM.push(lm); add(scene, new THREE.BoxGeometry(w - 0.7, 0.26, BD - 0.7), lm, cx, -0.85, BCZ, false);}   // zurückgesetzter Sockel (Schattenfuge)
  add(scene, new THREE.BoxGeometry(w - 0.9, G, BZ * 2), M.card, cx, G / 2, 0);}                                    // Kartonplatte
{const SX = XR - XL + 18, SZ = 32, st = tex(2048, 1024, (g, w, h) => {const kx = w / SX, kz = h / SZ, cx = w / 2, cz = h / 2; g.clearRect(0, 0, w, h); g.fillStyle = '#ffffff';   // weicher Schatten der Plattenreihe auf dem Boden
    for (const [bl, ox, oz, al, gr] of [[26, 0.5, -0.4, 0.62, 0.1], [8, 0.16, -0.12, 0.55, 0]]) {g.filter = `blur(${bl}px)`; g.globalAlpha = al; g.fillRect(cx + (ox - (XR - XL) / 2 - gr) * kx, cz + (oz - BD / 2 - gr) * kz, (XR - XL + 2 * gr) * kx, (BD + 2 * gr) * kz);} g.filter = 'none'; g.globalAlpha = 1;});
  const sp = add(scene, new THREE.PlaneGeometry(SX, SZ), new THREE.MeshBasicMaterial({color: '#8b867d', map: st, transparent: true, depthWrite: false}), XC, -0.972, BCZ, false); sp.rotation.x = -PI / 2; sp.receiveShadow = false; BGO.push(sp);}
DROP.push(...scene.children.slice(D0));
// Grundstücke auf der Landschaftsplatte (Autobahn-Koordinaten a, b): Betrieb am Dorfrand und Bahnhof an der Strecke. Dort stehen weder Häuser noch Bäume.
const LOTS = [{a0: 2.84, a1: 5.04, b0: -1.97, b1: -0.47}, {a0: -4.55, a1: -2.98, b0: 0.1, b1: 3.7}];
const inLot = (x, z, m = 0) => {const [a, b] = Lp(x, z); return LOTS.some(L => a > L.a0 - m && a < L.a1 + m && b > L.b0 - m && b < L.b1 + m);};
const WAG = [];

const D1 = KIDS();
// Maßstabsbalken, Beschriftung, Nordpfeil auf dem Holzrand vorn
{const sx = 1.2, sz = BZ + 0.72, n = 5, sl = 0.6;
  for (let i = 0; i < n; i++) add(scene, new THREE.BoxGeometry(sl, 0.03, 0.11), i % 2 ? M.white : M.dark, sx + sl * (i + 0.5), 0.015, sz);
  add(scene, new THREE.BoxGeometry(n * sl + 0.05, 0.012, 0.16), M.grey, sx + n * sl / 2, 0.006, sz);
  const lt = tex(1024, 128, (g, w, h) => {g.clearRect(0, 0, w, h); g.fillStyle = '#5b4a30'; g.font = '600 78px "Inter Tight"'; g.textBaseline = 'middle';
    g.textAlign = 'left'; g.fillText('0', 10, h / 2 + 4); g.textAlign = 'center'; g.fillText('25', w / 2, h / 2 + 4); g.textAlign = 'right'; g.fillText('50 m', w - 10, h / 2 + 4);});
  const lp = add(scene, new THREE.PlaneGeometry(3.42, 3.42 / 8), new THREE.MeshBasicMaterial({map: lt, transparent: true, depthWrite: false}), sx + n * sl / 2 + 0.16, 0.004, sz - 0.36, false); lp.rotation.x = -PI / 2; lp.receiveShadow = false;
  const ng = grp(scene, -6.9, 0, BZ + 0.66);   // Nordpfeil: Ring mit Dreieck
  const ring = add(ng, new THREE.TorusGeometry(0.3, 0.018, 8, 48), M.dark, 0, 0.012, 0); ring.rotation.x = PI / 2;
  // Kompassrose statt eines einzelnen Dreiecks (das wirkte im Durchzug wie ein Mauszeiger, Prüfung 21.12.2026): lange Nord-Süd-Raute, kurze Ost-West-Raute, Nordhälfte hell
  const dia = (a, b) => new THREE.Shape([new THREE.Vector2(0, a), new THREE.Vector2(b, 0), new THREE.Vector2(0, -a), new THREE.Vector2(-b, 0)]);
  const ns = add(ng, new THREE.ExtrudeGeometry(dia(0.26, 0.06), {depth: 0.016, bevelEnabled: false}), M.grey, 0, 0.001, 0); ns.rotation.x = -PI / 2;
  const ew = add(ng, new THREE.ExtrudeGeometry(dia(0.045, 0.19), {depth: 0.012, bevelEnabled: false}), M.dark, 0, 0.001, 0); ew.rotation.x = -PI / 2;
  const nh = add(ng, new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(0, 0.26), new THREE.Vector2(0.06, 0), new THREE.Vector2(-0.06, 0)]), {depth: 0.02, bevelEnabled: false}), M.white, 0, 0.001, 0); nh.rotation.x = -PI / 2;}
// ---------- Gelände: Hügel aus Kartonschichten ----------
const HILLS = [{cx: -2.3, cz: -5.35, rx: 2.6, rz: 1.5, n: 4, p1: 0.4, p2: 1.9}, {cx: 7.45, cz: -1.6, rx: 1.3, rz: 4.4, n: 3, p1: 2.1, p2: 0.3}, {cx: -6.95, cz: 1.35, rx: 1.35, rz: 1.6, n: 3, p1: 1.2, p2: 2.6}];
const LAYER = 0.1, blobR = (h, th) => 1 + 0.07 * Math.sin(2 * th + h.p1) + 0.05 * Math.sin(3 * th + h.p2), layerF = (h, k) => 1 - k * 0.72 / h.n;
function hillH(x, z) {let best = 0; for (const h of HILLS) {const dx = (x - h.cx) / h.rx, dz = (z - h.cz) / h.rz, rho = Math.hypot(dx, dz) / blobR(h, Math.atan2(dz, dx)); let c = 0; for (let k = 0; k < h.n; k++) if (rho < layerF(h, k)) c++; best = Math.max(best, c * LAYER);} return best;}
{const geos = [[], []];
  for (const h of HILLS) for (let k = 0; k < h.n; k++) {const pts = []; for (let i = 0; i < 96; i++) {const th = i / 96 * PI * 2, r = blobR(h, th) * layerF(h, k); pts.push([h.cx + Math.cos(th) * r * h.rx, h.cz + Math.sin(th) * r * h.rz]);}
    const c = clip(pts); if (c.length > 2) geos[k % 2].push(slab(c, G, G + (k + 1) * LAYER));}
  add(scene, merge(geos[0]), std('#d3e2b4', {roughness: 0.92})); add(scene, merge(geos[1]), std('#c2d6a0', {roughness: 0.92}));}
const gy = (x, z) => G + (STUDIO ? 0 : hillH(x, z));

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
const PLANT = {x0: -7.2, x1: -4.3, z0: -4.6, z1: -1.0};
const EUA = 3.1, EUB = -3.8, EUP = Wp(EUA, EUB), EUR = 1.7;   // Ring der 27 EU-Staaten rechts der Autobahn (Mitte, Radius der Kartonscheibe)
{const R = rng(5), geos = [], tones = ['#cfe0a8', '#b9d391', '#ecd58c', '#e6d9b4', '#dfc070', '#c5d99c', '#d9c594', '#f0dd9a', '#a8cc8a'];
  const cols = [[-4.7, -3.05], [-6.6, -4.75], [-8.7, -6.65], [-11.5, -8.75], [1.32, 2.9], [2.95, 4.9], [4.95, 7.0], [7.05, 9.3], [9.35, 12]];
  cols.forEach(([a0, a1], ci) => {let b = -13 + R() * 1.5; while (b < 11) {const len = 1.5 + R() * 2.1, p = rectL(a0, a1, b, b + len - 0.055); b += len;
    if (p.length < 3 || area(p) < 0.25) {R(); R(); R(); continue;}
    const hgt = 0.018 + Math.floor(R() * 4) * 0.009, dir = R() < 0.5, f = [0, 2.2, 3.2, 4.4][Math.floor(R() * 4)], tone = tones[Math.floor(R() * tones.length)];
    geos.push(paint(slab(p, G, G + hgt, f ? (x, z) => {const q = Lp(x, z); return dir ? [q[0] * 0.5, q[1] * f] : [q[1] * 0.5, q[0] * f];} : () => [0.5, 0.02]), tone));}});
  geos.push(paint(slab(rectL(-2.42, -1.27, -14, 12), G, G + 0.034, () => [0.5, 0.02]), '#c6dba6'));   // Streifen zwischen Autobahn und Bahn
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
{const CL = 1.15, GAP = 0.045, NC = 4, y0 = RY + 0.022 + 0.045, R = rng(61);
  const ribT = tex(256, 64, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 24; i++) {g.fillStyle = 'rgba(0,0,0,0.13)'; g.fillRect(i * w / 24, 0, 3, h); g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillRect(i * w / 24 + 4, 0, 2, h);}
    g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, 0, w, 4); g.fillRect(0, h - 4, w, 4);});
  const CONT = ['#c8805f', '#d9d4c8', '#6f9c9a', '#d6a84a', '#b86f52', '#9aa4ad'], frame = std('#4a4845', {roughness: 0.6});
  for (let i = 0; i < NC; i++) {const cg = grp(TRAIN, 0, y0, (i - (NC - 1) / 2) * (CL + GAP)); WAG.push(cg);
    for (const s of [-1, 1]) {add(cg, new THREE.BoxGeometry(0.19, 0.04, 0.22), M.dark, 0, -0.02, s * (CL / 2 - 0.22));   // Drehgestelle mit Rädern
      for (const q of [-0.065, 0.065]) {const wg = new THREE.CylinderGeometry(0.03, 0.03, 0.2, 14); wg.rotateZ(PI / 2); add(cg, wg, M.tyre, 0, -0.035, s * (CL / 2 - 0.22) + q);}}
    if (i === NC - 1) {   // Lok vorn: Rahmen, Maschinenraum, Führerhaus mit Fenstern, Dachaufbauten
      add(cg, rbox(0.21, 0.035, CL - 0.06, 0.008), frame, 0, 0.018, 0);
      add(cg, rbox(0.2, 0.19, CL - 0.12, 0.035, 3), std('#5b6470', {roughness: 0.5}), 0, 0.13, -0.02);
      add(cg, new THREE.BoxGeometry(0.204, 0.024, CL - 0.16), M.white, 0, 0.09, -0.02);
      for (const z of [CL / 2 - 0.1, -CL / 2 + 0.06]) add(cg, new THREE.BoxGeometry(0.17, 0.06, 0.012), M.glass, 0, 0.18, z, false);
      for (const z of [-0.2, 0.0, 0.2]) add(cg, new THREE.BoxGeometry(0.12, 0.02, 0.12), M.grey, 0, 0.235, z);
      for (const x of [-0.06, 0.06]) add(cg, new THREE.BoxGeometry(0.03, 0.016, 0.008), std('#fff3c4', {emissive: '#fff3c4', emissiveIntensity: NIGHT ? 2.2 : 0.4}), x, 0.06, CL / 2 - 0.055, false);
    } else {   // Containertragwagen mit zwei 20-Fuß-Containern
      add(cg, new THREE.BoxGeometry(0.19, 0.03, CL - 0.04), frame, 0, 0.015, 0);
      for (const s of [-1, 1]) {const c = new THREE.Color(CONT[Math.floor(R() * CONT.length)]), cm = std(c, {map: ribT, roughness: 0.6}), em = std(c, {roughness: 0.6});
        add(cg, new THREE.BoxGeometry(0.2, 0.19, 0.52), [cm, cm, em, em, em, em], 0, 0.03 + 0.095, s * 0.28);}}}}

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
}


// ---------- Fahrzeuge ----------
const carGeo = (() => {const cyl = (x, z) => {const g = new THREE.CylinderGeometry(0.036, 0.036, 0.034, 14); g.rotateZ(PI / 2); g.translate(x, 0.036, z); return g;};
  const body = merge([moved(rbox(0.19, 0.072, 0.44, 0.028, 3), 0, 0.068, 0), moved(rbox(0.166, 0.062, 0.24, 0.026, 3), 0, 0.128, -0.02)]);
  const det = merge([paint(moved(new THREE.BoxGeometry(0.17, 0.034, 0.19), 0, 0.128, -0.02), '#454b53'), paint(moved(new THREE.BoxGeometry(0.146, 0.034, 0.244), 0, 0.128, -0.02), '#454b53'),
    ...[[-0.083, 0.135], [0.083, 0.135], [-0.083, -0.135], [0.083, -0.135]].map(([x, z]) => paint(cyl(x, z), '#3a3938')),
    ...[-0.062, 0.062].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.02, 0.01), x, 0.078, 0.218), LAMPC)), ...[-0.062, 0.062].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.016, 0.01), x, 0.08, -0.218), '#8d8a85'))]);
  return {body, det};})();
const truckGeo = (() => {const cyl = (x, z) => {const g = new THREE.CylinderGeometry(0.044, 0.044, 0.04, 14); g.rotateZ(PI / 2); g.translate(x, 0.044, z); return g;};
  const body = merge([moved(rbox(0.2, 0.17, 0.17, 0.02, 3), 0, 0.135, 0.33), moved(rbox(0.21, 0.215, 0.62, 0.012, 2), 0, 0.172, -0.085)]);
  const det = merge([paint(moved(new THREE.BoxGeometry(0.18, 0.034, 0.78), 0, 0.055, 0.0), '#55524e'), paint(moved(new THREE.BoxGeometry(0.17, 0.06, 0.012), 0, 0.17, 0.412), '#454b53'),
    ...[[-0.085, 0.33], [0.085, 0.33], [-0.085, -0.2], [0.085, -0.2], [-0.085, -0.31], [0.085, -0.31]].map(([x, z]) => paint(cyl(x, z), '#3a3938')),
    ...[-0.066, 0.066].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.02, 0.01), x, 0.078, 0.417), LAMPC))]);
  return {body, det};})();
const busGeo = (() => {const cyl = (x, z) => {const g = new THREE.CylinderGeometry(0.04, 0.04, 0.036, 14); g.rotateZ(PI / 2); g.translate(x, 0.04, z); return g;};
  const body = merge([moved(rbox(0.2, 0.2, 0.8, 0.03, 3), 0, 0.15, 0)]);
  const det = merge([paint(moved(new THREE.BoxGeometry(0.204, 0.07, 0.7), 0, 0.185, -0.01), '#454b53'), paint(moved(new THREE.BoxGeometry(0.17, 0.085, 0.012), 0, 0.175, 0.397), '#454b53'), paint(moved(new THREE.BoxGeometry(0.18, 0.012, 0.74), 0, 0.045, 0), '#55524e'),
    ...[[-0.085, 0.27], [0.085, 0.27], [-0.085, -0.25], [0.085, -0.25]].map(([x, z]) => paint(cyl(x, z), '#3a3938')), ...[-0.066, 0.066].map(x => paint(moved(new THREE.BoxGeometry(0.036, 0.018, 0.01), x, 0.085, 0.398), LAMPC))]);
  return {body, det};})();
const LANES = [{a: -0.245, dir: 1, v: 2.5}, {a: -0.5, dir: 1, v: 1.95}, {a: -0.757, dir: 1, v: 1.4}, {a: 0.245, dir: -1, v: 2.5}, {a: 0.5, dir: -1, v: 1.95}, {a: 0.757, dir: -1, v: 1.4}];
const CARS = [], TRUCKS = [];
{const R = rng(23), cc = ['#fbfaf6', '#f3efe6', '#5b7fa3', '#d9d4c8', '#c7c9ca', '#d6a84a', '#fbfaf6', '#6f9c9a', '#c7c9ca', '#4d4f53', '#44464a', '#35445c', '#e6e1d6', '#d0b55f', '#6c879d', '#cf8a55'];
  LANES.forEach((L, li) => {const [b0, b1] = lineRange(L.a, 0); L.b0 = b0; L.b1 = b1; L.per = b1 - b0 + 1.2; let p = R() * 1.5;
    while (p < L.per - 1.6) {const truck = li % 3 === 2 && R() < 0.26; (truck ? TRUCKS : CARS).push({L, p: p + (truck ? 0.2 : 0), c: truck ? ['#fbfaf6', '#ece7dc', '#ddd6c7'][Math.floor(R() * 3)] : cc[Math.floor(R() * cc.length)]});
      p += (truck ? 1.7 : 1.05) + R() * (li % 3 === 0 ? 3.2 : 1.9);}});}
const vMat = std('#ffffff', {roughness: 0.42}), dMat = GLOW(std('#ffffff', {vertexColors: true, roughness: 0.5}));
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
    add(g, new THREE.CylinderGeometry(0.036, 0.078, TH, 24), M.gips, 0, TH / 2, 0);
    add(g, nac, M.gips, 0, TH + 0.04, -0.02); add(g, hub, M.white, 0, TH + 0.04, 0.235);
    const r = add(g, rot, M.white, 0, TH + 0.04, 0.25); ROTORS.push({r, ph, g});});}

DROP.push(...scene.children.slice(D1));
// ---------- Ring der 27 EU-Staaten (Kartonscheibe über den Feldern, runder Tisch in der Mitte; die Stifte folgen unten) ----------
{const [cx, cz] = EUP, Y = G + 0.075, cp = []; for (let i = 0; i < 96; i++) {const a = i / 96 * PI * 2; cp.push([cx + Math.cos(a) * EUR, cz + Math.sin(a) * EUR]);}
  add(scene, slab(cp, G, Y), M.card2);
  const ri = add(scene, new THREE.TorusGeometry(EUR - 0.02, 0.012, 8, 120), M.card, cx, Y, cz); ri.rotation.x = PI / 2;
  add(scene, new THREE.CylinderGeometry(0.16, 0.22, 0.16, 32), M.gips, cx, Y + 0.08, cz); add(scene, new THREE.CylinderGeometry(0.9, 0.9, 0.04, 72), M.white, cx, Y + 0.18, cz);   // runder Tisch
  const tr = add(scene, new THREE.TorusGeometry(0.9, 0.012, 8, 96), M.grey, cx, Y + 0.2, cz); tr.rotation.x = PI / 2;
}

// ---------- Atomkraftwerk (abgeschaltet: die Kühltürme dampfen nicht) ----------
const STEAM = [], NSTEAM = 0;   // kein Dampf: das Kraftwerk ist abgeschaltet
const AK0 = KIDS(), AKDX = STUDIO ? 2.0 : 0;   // dunkles Studio: Kraftwerk 2 m nach rechts, damit die Stationen in Sprechreihenfolge stehen (Asyl, Atomkraft, Sanktionen, EU)
{add(scene, slab([[PLANT.x0, PLANT.z0], [PLANT.x1, PLANT.z0], [PLANT.x1, PLANT.z1], [PLANT.x0, PLANT.z1]], G, G + 0.07), M.card2);
  const Y = G + 0.07, wall = std('#dccbb4', {roughness: 0.85}), pl = std('#dcd6cb', {roughness: 0.8}), pd = std('#c4beb2', {roughness: 0.9});
  const tower = (x, z, Ht, sc) => {const g = grp(scene, x, Y, z), yt = Ht * 0.72, rt = 0.5 * sc, c = yt / Math.sqrt((0.88 * sc / rt) ** 2 - 1), pts = [];
    for (let i = 0; i <= 40; i++) {const y = Ht * i / 40; pts.push(new THREE.Vector2(rt * Math.sqrt(1 + ((y - yt) / c) ** 2), y));}
    add(g, new THREE.LatheGeometry(pts, 72), std('#dad4c9', {roughness: 0.8, side: THREE.DoubleSide}));
    const rTop = pts[40].x; const rim = add(g, new THREE.TorusGeometry(rTop, 0.018, 8, 72), pl, 0, Ht, 0); rim.rotation.x = PI / 2;
    const lid = add(g, new THREE.CircleGeometry(rTop * 0.97, 48), std('#bdb7ab', {roughness: 1}), 0, Ht - 0.16, 0, false); lid.rotation.x = -PI / 2;
    add(g, new THREE.CylinderGeometry(pts[0].x + 0.012, pts[0].x + 0.03, 0.09, 72, 1, true), std('#a9a498', {roughness: 0.9}), 0, 0.045, 0);
    const n = 28; inst(g, new THREE.BoxGeometry(0.02, 0.1, 0.03), pl, Array.from({length: n}, (_, i) => {const a = i / n * PI * 2, r = pts[0].x + 0.028; return {p: [Math.cos(a) * r, 0.05, Math.sin(a) * r], r: [0, -a, 0]};}));
    return {x, y: Y + Ht, z, r: rTop};};
  const t1 = tower(-6.2, -3.55, 2.15, 1), t2 = tower(-6.35, -1.85, 1.8, 0.82);
  // Reaktorgebäude: Zylinder mit Kuppel und Ringband, daneben Maschinenhaus mit Lüftern, Trafos, Zaun
  const rx = -4.85, rz = -3.25, RR = 0.42, RH = 0.86, dm = std('#e9e4da', {roughness: 0.6});
  add(scene, new THREE.CylinderGeometry(RR, RR + 0.02, RH, 56), wall, rx, Y + RH / 2, rz); add(scene, new THREE.SphereGeometry(RR, 56, 22, 0, PI * 2, 0, PI / 2), dm, rx, Y + RH, rz);
  for (const y of [0.18, RH - 0.06]) add(scene, new THREE.CylinderGeometry(RR + 0.012, RR + 0.012, 0.035, 56), pd, rx, Y + y, rz);
  add(scene, rbox(0.5, 0.3, 0.3, 0.012), pl, rx + 0.12, Y + 0.15, rz + 0.5);   // Schleuse vorn
  add(scene, rbox(0.7, 0.62, 1.35, 0.015), wall, -4.95, Y + 0.31, -2.05); add(scene, rbox(0.74, 0.04, 1.39, 0.01), pd, -4.95, Y + 0.64, -2.05);
  for (let i = 0; i < 6; i++) add(scene, new THREE.BoxGeometry(0.012, 0.3, 0.12), std('#bdb7ab'), -5.303, Y + 0.34, -2.6 + i * 0.22);
  for (let i = 0; i < 3; i++) add(scene, new THREE.CylinderGeometry(0.07, 0.07, 0.03, 20), M.dark, -4.95, Y + 0.675, -2.5 + i * 0.45);   // Lüfter auf dem Dach
  for (let i = 0; i < 2; i++) {const tx = -4.5, tz = -1.95 + i * 0.42; add(scene, rbox(0.2, 0.2, 0.26, 0.01), std('#9d978c', {roughness: 0.6}), tx, Y + 0.1, tz);   // Trafos
    for (let k = 0; k < 3; k++) add(scene, new THREE.CylinderGeometry(0.012, 0.016, 0.1, 8), M.white, tx - 0.05 + k * 0.05, Y + 0.25, tz);}
  const fp = []; for (let i = 0; i <= 26; i++) {const z = PLANT.z0 + 0.12 + i * (PLANT.z1 - PLANT.z0 - 0.24) / 26; fp.push({p: [PLANT.x1 - 0.1, Y + 0.05, z]});}   // Zaun zur Bahn hin
  inst(scene, new THREE.BoxGeometry(0.014, 0.1, 0.014), M.grey, fp);
  add(scene, new THREE.BoxGeometry(0.006, 0.07, PLANT.z1 - PLANT.z0 - 0.24), M.grey, PLANT.x1 - 0.1, Y + 0.075, (PLANT.z0 + PLANT.z1) / 2, false);}
if (AKDX) {for (const o of scene.children.slice(AK0)) o.position.x += AKDX; PLANT.x0 += AKDX; PLANT.x1 += AKDX;}
const AKFAB = DARK ? scene.children.slice(AK0) : [];   // dunkles Studio: wächst bei „Atomkraft“ aus dem Boden
const D2 = KIDS();
// ---------- Dorf ----------
const HOUSES = [], STREETS = [[[3.0, 6.3], [3.85, 4.75]], [[3.85, 4.75], [5.0, 3.9]], [[5.0, 3.9], [6.3, 3.5]], [[6.3, 3.5], [7.8, 3.3]], [[5.0, 3.9], [4.75, 2.75]]];
const segDist = (x, z, [[ax, az], [bx, bz]]) => {const dx = bx - ax, dz = bz - az, u = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); return Math.hypot(x - ax - dx * u, z - az - dz * u);};
{const sm = std('#b7b1a5', {roughness: 0.9}), sg = [];
  for (const [[ax, az], [bx, bz]] of STREETS) {const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz), nx = -dz / l * 0.12, nz = dx / l * 0.12, ex = dx / l * 0.1, ez = dz / l * 0.1;
    const p = clip([[ax - ex + nx, az - ez + nz], [bx + ex + nx, bz + ez + nz], [bx + ex - nx, bz + ez - nz], [ax - ex - nx, az - ez - nz]]); if (p.length > 2) sg.push(slab(p, G, G + 0.056));}
  add(scene, merge(sg), sm);
  const R = rng(41), roofG = (() => {const s = new THREE.Shape([new THREE.Vector2(-0.5, 0), new THREE.Vector2(0.5, 0), new THREE.Vector2(0, 1)]); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); g.rotateY(PI / 2); return g;})();
  const roofM = ['#c8805f', '#b86f52', '#d69a78', '#8a929b'].map(c => std(c, {roughness: 0.85})), FAC = ['#f7f5f0', '#f1e5cb', '#ead2a0', '#d8e0e7', '#efd8d0'].map((c, i) => ({p: std(c, {roughness: 0.85}), w: std(c, {map: wallT, roughness: 0.85, ...(NIGHT ? {emissive: '#ffc46b', emissiveIntensity: 1.5, emissiveMap: wallE[i % 3]} : {})})}));
  const house = (x, z, rot, w, d, hw, hr, solar, rm) => {const g = grp(scene, x, G, z), fc = FAC[HOUSES.length * 3 % FAC.length]; g.rotation.y = rot; HOUSES.push([x, z]); rm = (rm + HOUSES.length) % roofM.length;
    add(g, new THREE.BoxGeometry(w, hw, d), [fc.p, fc.p, fc.p, fc.p, fc.w, fc.w], 0, hw / 2, 0);
    const rf = add(g, roofG, roofM[rm], 0, hw, 0); rf.scale.set(w + 0.05, hr, d + 0.06);
    add(g, new THREE.BoxGeometry(0.05, hr * 0.7, 0.05), M.gips, w * 0.25, hw + hr * 0.75, -d * 0.12);
    if (solar) {const half = d / 2 + 0.03, phi = Math.atan2(hr, half), sl = Math.hypot(hr, half), side = Math.cos(rot) >= 0 ? 1 : -1;
      const pv = add(g, new THREE.BoxGeometry(w * 0.74, 0.014, sl * 0.66), M.pv, 0, hw + hr / 2 + Math.cos(phi) * 0.008, side * (half / 2 + Math.sin(phi) * 0.008)); pv.rotation.x = side * phi;}};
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
// Standorte der Schildermasten auf der Landschaftsplatte (dort wachsen keine Bäume): Asyl, Atomkraft, Sanktionen, Bund europäischer Nationen, Waffenlieferungen, Signal
const P_ASYL = STUDIO ? [-7.6, 2.9] : Wp(1.75, 2.9), P_AKW = [-4.45 + AKDX, -1.15], P_SANKT = STUDIO ? [1.1, -0.45] : Wp(-4.2, 3.4), P_BEN = [EUP[0] + 0.3, EUP[1] - 2.0], P_SIG = Wp(-3.15, 4.5);
const SIGNPOS = [P_ASYL, P_AKW, P_SANKT, P_BEN, P_SIG];
{const R = rng(9), trees = [];
  const ok = (x, z, r) => {if (Math.abs(x) > BX - 0.25 || Math.abs(z) > BZ - 0.25) return false; const [a, b] = Lp(x, z); if (inLot(x, z, 0.14 + r)) return false;
    if (Math.abs(a) < 1.34 + r || Math.abs(a - RA) < 0.52 + r) return false; if (Math.abs(a) < 2.0 && Math.abs(b - GB) < 0.7) return false;
    if (Math.hypot(x - EUP[0], z - EUP[1]) < EUR + 0.15 + r) return false;
    if (SIGNPOS.some(([sx, sz]) => Math.hypot(x - sx, z - sz) < 0.24 + r)) return false;
    if (x > PLANT.x0 - 0.1 - r && x < PLANT.x1 + 0.1 + r && z > PLANT.z0 - 0.1 - r && z < PLANT.z1 + 0.1 + r) return false;
    if (HOUSES.some(h => Math.hypot(h[0] - x, h[1] - z) < 0.46 + r) || STREETS.some(s => segDist(x, z, s) < 0.17 + r) || TURB0.some(t => Math.hypot(t[0] - x, t[1] - z) < 0.42 + r)) return false;
    return !trees.some(t => Math.hypot(t.x - x, t.z - z) < (t.r + r) * 0.82);};
  const put = (x, z, r, con) => {if (ok(x, z, r)) trees.push({x, z, r, con, th: 0.1 + R() * 0.1, c: TREEC[Math.floor(R() * 4)]});};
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

DROP.push(...scene.children.slice(D2));
// ================= Ergänzungen zum Stiltest =================
const back = x => {const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);};
const pop = (t, T, d = 0.42) => {const u = seg(t, T - 0.12, T + d); return u <= 0 ? 0 : eio(u) * (1 + 0.035 * Math.sin(PI * u));};   // wächst weich ab 0, kaum Überschwingen (ruhiger Kanal-Stil)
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

// ---------- Schilder der Vorhaben: Asyl, Atomkraft, Sanktionen, Bund europäischer Nationen, Waffenlieferungen; Haken-Fähnchen, „Nein“ ----------
const keep = m => {m.userData.keep = true; return m;};
const lockIcon = (g, cx, cy, sz, open = false) => {g.save(); g.strokeStyle = INK; g.fillStyle = INK; g.lineWidth = sz * 0.16; g.lineCap = 'round';
  g.beginPath(); if (open) g.arc(cx + sz * 0.55, cy - sz * 0.35, sz * 0.42, PI, PI * 1.98); else g.arc(cx, cy - sz * 0.35, sz * 0.42, PI, 0); g.stroke();
  if (!open) {g.beginPath(); g.moveTo(cx - sz * 0.42, cy - sz * 0.35); g.lineTo(cx - sz * 0.42, cy - sz * 0.05); g.moveTo(cx + sz * 0.42, cy - sz * 0.35); g.lineTo(cx + sz * 0.42, cy - sz * 0.05); g.stroke();}
  g.beginPath(); g.roundRect(cx - sz * 0.62, cy - sz * 0.08, sz * 1.24, sz * 0.95, sz * 0.12); g.fill(); g.fillStyle = '#fbfaf6'; g.beginPath(); g.arc(cx, cy + sz * 0.3, sz * 0.12, 0, PI * 2); g.fill(); g.fillRect(cx - sz * 0.045, cy + sz * 0.3, sz * 0.09, sz * 0.28); g.restore();};
const asylT = tex(700, 760, (g, w, h) => {paper(g, w, h); g.fillStyle = INK; g.textAlign = 'center'; fit(g, 'Asyl', IT8, 190, w - 120); g.fillText('Asyl', w / 2, 190);
  // Umriss Deutschlands aus den 16 Ländern, ein Pfeil führt hinaus
  const prj = ([lo, la]) => [140 + (lo - 5.8) * 0.63 * 62, 735 - (la - 47.2) * 62];
  g.fillStyle = '#d9d3c6'; g.strokeStyle = '#d9d3c6'; g.lineWidth = 2.5; g.lineJoin = 'round';
  for (const f of GEO.features) {const polys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates];
    for (const pl of polys) {g.beginPath(); pl[0].forEach((q, i) => {const [x, y] = prj(q); i ? g.lineTo(x, y) : g.moveTo(x, y);}); g.closePath(); g.fill(); g.stroke();}}
  const [ax, ay] = prj([10.3, 51.0]), bx = 640, by = ay - 40; g.strokeStyle = INK; g.lineWidth = 22; g.lineCap = 'round'; g.beginPath(); g.moveTo(ax, ay); g.quadraticCurveTo((ax + bx) / 2, ay - 70, bx - 30, by); g.stroke();
  g.fillStyle = INK; g.beginPath(); g.moveTo(bx + 18, by - 4); g.lineTo(bx - 52, by - 42); g.lineTo(bx - 40, by + 34); g.closePath(); g.fill();
  g.beginPath(); g.arc(ax, ay, 22, 0, PI * 2); g.fill();});
const akwT = tex(620, 680, (g, w, h) => {paper(g, w, h); const cx = w / 2, cy = 290, R = 190; g.fillStyle = INK;
  for (const c of [-150, -30, 90]) {const a0 = (c - 30) * PI / 180, a1 = (c + 30) * PI / 180; g.beginPath(); g.arc(cx, cy, R, a0, a1); g.arc(cx, cy, R * 0.3, a1, a0, true); g.closePath(); g.fill();}
  g.beginPath(); g.arc(cx, cy, R * 0.19, 0, PI * 2); g.fill();
  g.textAlign = 'center'; fit(g, 'Atomkraft', IT8, 120, w - 90); g.fillText('Atomkraft', cx, 620);});
// Schloss mit Bügel, der sich bei „und sie laufen aus“ hebt und zur Seite schwenkt (k = 0 zu, 1 offen)
const lockIconK = (g, cx, cy, sz, k) => {g.save(); g.strokeStyle = INK; g.fillStyle = INK; g.lineWidth = sz * 0.16; g.lineCap = 'round';
  const lift = sz * 0.26 * smooth(clamp(k * 1.8)), rot = 0.72 * smooth(clamp((k - 0.4) / 0.6));
  g.save(); g.translate(cx + sz * 0.42, cy - sz * 0.05 - lift); g.rotate(rot); g.beginPath(); g.moveTo(-sz * 0.84, 0); g.lineTo(-sz * 0.84, -sz * 0.3); g.arc(-sz * 0.42, -sz * 0.3, sz * 0.42, PI, 0); g.lineTo(0, 0); g.stroke(); g.restore();
  g.beginPath(); g.roundRect(cx - sz * 0.62, cy - sz * 0.08, sz * 1.24, sz * 0.95, sz * 0.12); g.fill(); g.fillStyle = '#fbfaf6'; g.beginPath(); g.arc(cx, cy + sz * 0.3, sz * 0.12, 0, PI * 2); g.fill(); g.fillRect(cx - sz * 0.045, cy + sz * 0.3, sz * 0.09, sz * 0.28); g.restore();};
const drawSankt = (g, w, h, k) => {paper(g, w, h); lockIconK(g, w / 2, 158, 120, k); g.fillStyle = INK; g.textAlign = 'center'; fit(g, 'Sanktionen', IT8, 150, w - 100); g.fillText('Sanktionen', w / 2, 440);};
const sanktT = tex(820, 500, (g, w, h) => drawSankt(g, w, h, 0)); let sanktK = 0;
const setSankt = k => {k = Math.round(clamp(k) * 30) / 30; if (k === sanktK) return; sanktK = k; const c = sanktT.image; drawSankt(c.getContext('2d'), c.width, c.height, k); sanktT.needsUpdate = true;};
const benT = tex(820, 560, (g, w, h) => {paper(g, w, h); g.textAlign = 'center'; g.fillStyle = '#444444'; g.font = PO6.replace('#', 112); g.fillText('statt EU', w / 2, 140);
  g.fillStyle = INK; const px = Math.min(fit(g, 'Bund europäischer', IT8, 120, w - 90), fit(g, 'Nationen', IT8, 120, w - 90)); g.font = IT8.replace('#', px); g.fillText('Bund europäischer', w / 2, 318); g.fillText('Nationen', w / 2, 318 + px * 1.12);});
const waffT = tex(700, 820, (g, w, h) => {paper(g, w, h); g.fillStyle = INK; g.textAlign = 'center'; const px = Math.min(fit(g, 'Waffen-', IT8, 130, w - 100), fit(g, 'lieferungen', IT8, 130, w - 100)); g.font = IT8.replace('#', px);
  g.fillText('Waffen-', w / 2, 170); g.fillText('lieferungen', w / 2, 170 + px * 1.08); g.fillStyle = '#444444'; fit(g, 'an die Ukraine', PO6, 92, w - 110); g.fillText('an die Ukraine', w / 2, 452);   // passt sicher aufs Schild
  const bx = w / 2 - 160, by = 520, bw = 320, bh = 230; g.fillStyle = '#9a8658'; g.fillRect(bx, by, bw, bh);   // Holzkiste aus Latten
  g.fillStyle = '#6b5a36'; for (let i = 1; i < 4; i++) g.fillRect(bx, by + i * bh / 4 - 4, bw, 8); for (const x of [bx, bx + bw - 34]) g.fillRect(x, by, 34, bh);
  g.fillStyle = '#4c3f24'; for (const x of [bx + 17, bx + bw - 17]) for (const y of [by + 18, by + bh - 18]) {g.beginPath(); g.arc(x, y, 6, 0, Math.PI * 2); g.fill();}
  g.strokeStyle = '#4c3f24'; g.lineWidth = 8; g.strokeRect(bx, by, bw, bh);});
const neinT = tex(420, 240, (g, w, h) => {paper(g, w, h); g.fillStyle = RED; g.textAlign = 'center'; fit(g, 'Nein', IT8, 160, w - 70); g.fillText('Nein', w / 2, 178);});
const stelleT = tex(660, 420, (g, w, h) => {paper(g, w, h); g.fillStyle = INK; g.textAlign = 'center'; fit(g, 'Stelle', IT8, 170, w - 90); g.fillText('Stelle', w / 2, 200);
  g.fillStyle = '#6f6a60'; fit(g, 'für Remigration', PO6, 86, w - 60); g.fillText('für Remigration', w / 2, 338);});   // auf dem Handy lesbar
const FLAGC = DARK ? '#eef0f4' : AFD, flagT = tex(330, 210, (g, w, h) => {g.fillStyle = FLAGC; g.fillRect(0, 0, w, h); g.strokeStyle = DARK ? INK : '#ffffff'; g.lineWidth = 30; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(96, 108); g.lineTo(146, 156); g.lineTo(238, 58); g.stroke();});
function mastSign(x, y, z, rot, w, h, y0, t, flag, par = scene, fs = 1) {const g = grp(par, x, y, z); g.rotation.y = rot * PI / 180; const mh = y0 + h * 0.9;
  add(g, new THREE.CylinderGeometry(0.026, 0.032, mh, 12), M.steel, 0, mh / 2, 0); add(g, new THREE.CylinderGeometry(0.07, 0.085, 0.03, 16), M.grey, 0, 0.015, 0);
  boardMesh(g, w, h, t, 0, y0 + h / 2, 0.052); let fg = null, fl = null;
  if (flag) {fg = grp(g, -w / 2 + 0.14, y0 + h, 0.052); add(fg, new THREE.CylinderGeometry(0.018, 0.018, fs, 10), M.steel, 0, fs / 2, 0); fl = grp(fg, 0.018, 0.68 * fs, 0);
    const fm = DARK ? keep(std(FLAGC, {roughness: 0.5})) : M.afd; add(fl, new THREE.BoxGeometry(0.94 * fs, 0.6 * fs, 0.014), [fm, fm, fm, fm, keep(std('#ffffff', {map: flagT, roughness: 0.5})), fm], 0.47 * fs, 0, 0);}
  return {g, fg, fl};}

// ---------- Rüstungsbetrieb am Dorfrand: Werkhalle mit Sheddach, Büro, Kisten, Lkw an der Rampe, Schranke an der Ausfahrt ----------
let WAFF, BOOM, TRUCK; const WF0 = KIDS(), WFD = STUDIO ? [-2.0, 3.0] : [0, 0];   // dunkles Studio: Betrieb nach vorn links, frei vom EU-Ring
{const L = LOTS[0], ca = (L.a0 + L.a1) / 2, cb = (L.b0 + L.b1) / 2, Y = G + 0.07; add(scene, slab(rectL(L.a0 + 0.1, L.a1 - 0.1, L.b0 + 0.1, L.b1 - 0.1), G, Y), M.card2);
  const p = Wp(ca, cb), g = grp(scene, p[0], Y, p[1]); g.rotation.y = HA; const wall = std('#e4dfd0', {roughness: 0.85}), roof = std('#9aa4ad', {roughness: 0.85});
  halle(grp(g, 0.3, 0, -0.2), 1.3, 0.7, 0.4, 4, wall, roof); add(g, new THREE.BoxGeometry(0.34, 0.3, 0.012), std('#a9a498'), 0.12, 0.15, 0.157, false);   // Hallentor
  add(g, rbox(0.45, 0.3, 0.4, 0.012), M.gips, -0.72, 0.15, -0.2); add(g, rbox(0.49, 0.03, 0.44, 0.01), roof, -0.72, 0.315, -0.2);
  for (const z of [-0.33, -0.07]) add(g, new THREE.BoxGeometry(0.003, 0.08, 0.12), M.glass, -0.946, 0.17, z, false);
  const crate = std('#7d7350', {roughness: 0.75}), band = std('#5b5339', {roughness: 0.7});
  for (const [x, z, k] of [[0.98, 0.36, 0], [1.16, 0.36, 0], [1.07, 0.36, 1], [1.2, 0.54, 0]]) {add(g, rbox(0.15, 0.1, 0.13, 0.008), crate, x, 0.05 + k * 0.1, z); add(g, new THREE.BoxGeometry(0.152, 0.02, 0.132), band, x, 0.05 + k * 0.1, z, false);}
  // Lkw mit offener Pritsche, Kisten geladen, Fahrerhaus zur Ausfahrt (−a)
  const tk = grp(g, 0.0, 0, 0.44); tk.rotation.y = -PI / 2; const cab = std('#d9d4c8', {roughness: 0.45}); TRUCK = tk; tk.userData.x0 = 0.0;
  {const lamp = keep(std('#fff6dc', {emissive: '#fff1c8', emissiveIntensity: 0, roughness: 0.3})); tk.userData.lamp = lamp; for (const s of [-1, 1]) add(tk, new THREE.BoxGeometry(0.035, 0.022, 0.008), lamp, s * 0.07, 0.09, 0.397, false);}
  add(tk, merge([moved(rbox(0.2, 0.17, 0.17, 0.02, 3), 0, 0.135, 0.31)]), cab); add(tk, new THREE.BoxGeometry(0.17, 0.06, 0.012), M.glass, 0, 0.17, 0.396, false);
  add(tk, new THREE.BoxGeometry(0.18, 0.034, 0.78), std('#55524e'), 0, 0.055, 0.0); add(tk, new THREE.BoxGeometry(0.21, 0.02, 0.56), std('#8f8a80'), 0, 0.082, -0.09);
  for (const s of [-1, 1]) add(tk, new THREE.BoxGeometry(0.008, 0.05, 0.56), std('#8f8a80'), s * 0.101, 0.115, -0.09);
  for (const [x, z] of [[-0.085, 0.31], [0.085, 0.31], [-0.085, -0.2], [0.085, -0.2], [-0.085, -0.31], [0.085, -0.31]]) {const wg = new THREE.CylinderGeometry(0.044, 0.044, 0.04, 14); wg.rotateZ(PI / 2); add(tk, wg, M.tyre, x, 0.044, z);}
  for (const [x, z, k] of [[-0.045, -0.24, 0], [0.045, -0.24, 0], [-0.045, -0.06, 0], [0.045, -0.06, 0], [0, -0.15, 1]]) {add(tk, rbox(0.085, 0.07, 0.15, 0.006), crate, x, 0.127 + k * 0.07, z); add(tk, new THREE.BoxGeometry(0.087, 0.014, 0.152), band, x, 0.127 + k * 0.07, z, false);}
  // Schranke vor dem Lkw: Pfosten, rot-weißer Baum (dreht um die waagerechte Achse, offen = senkrecht)
  const bt = tex(32, 512, (c, w, h) => {for (let i = 0; i < 8; i++) {c.fillStyle = i % 2 ? '#ffffff' : RED; c.fillRect(0, i * h / 8, w, h / 8 + 1);}});
  add(g, new THREE.CylinderGeometry(0.04, 0.046, 0.2, 14), M.grey, -0.56, 0.1, 0.22); add(g, rbox(0.1, 0.09, 0.1, 0.012), M.white, -0.56, 0.2, 0.22);
  add(g, new THREE.CylinderGeometry(0.014, 0.016, 0.17, 10), M.grey, -0.56, 0.085, 0.92); add(g, rbox(0.05, 0.03, 0.05, 0.008), M.grey, -0.56, 0.17, 0.92);   // Auflage auf der anderen Seite
  BOOM = grp(g, -0.56, 0.2, 0.22); add(BOOM, new THREE.CylinderGeometry(0.019, 0.019, 0.7, 14).rotateX(PI / 2), std('#ffffff', {map: bt, roughness: 0.5}), 0, 0, 0.36);
  const q = STUDIO ? [-0.6, 6.1] : Wp(ca - 0.9, cb + 0.55); WAFF = {q, rot: STUDIO ? -8 : -10};}
const WFAB = scene.children.slice(WF0); if (STUDIO) for (const o of WFAB) {o.position.x += WFD[0]; o.position.z += WFD[1];}   // wächst bei „Waffenlieferungen“ aus dem Boden

const D3 = KIDS();
// ---------- Bahnhof an der Strecke ----------
let SIGR, SIGG; const TS = 1.9;   // Halt des Zuges (Zugmitte): steht am roten Signal, bis die Sanktionen auslaufen
{const Y = G + 0.05, PY = RY + 0.05; add(scene, slab(rectL(-4.5, -3.0, 0.15, 3.65), G, Y), M.card2); add(scene, slab(rectL(-3.44, -3.02, 0.2, 3.6), G, PY), std('#dbd5c9', {roughness: 0.9}));
  {const o = add(scene, new THREE.BoxGeometry(0.03, 0.004, 3.3), M.white, 0, PY + 0.002, 0, false); o.position.copy(W3(-3.07, PY + 0.002, 1.9)); o.rotation.y = HA;}
  const p = Wp(-3.9, 1.9), g = grp(scene, p[0], Y, p[1]); g.rotation.y = HA; const rt = std('#c8805f', {roughness: 0.85});
  add(g, new THREE.BoxGeometry(0.44, 0.36, 1.05), std('#f1e5cb', {roughness: 0.85}), 0, 0.18, 0); const rf = add(g, prism, rt, 0, 0.36, 0); rf.scale.set(0.52, 0.2, 1.13);
  for (const z of [-0.33, 0.33]) add(g, new THREE.BoxGeometry(0.008, 0.13, 0.17), M.glass, 0.223, 0.2, z, false); add(g, new THREE.BoxGeometry(0.008, 0.22, 0.13), std('#a9a498'), 0.223, 0.11, 0, false);
  add(g, new THREE.BoxGeometry(0.4, 0.022, 2.4), M.white, 0.67, 0.5, 0.1); for (const z of [-0.9, 0.1, 1.1]) add(g, new THREE.BoxGeometry(0.03, 0.429, 0.03), M.steel, 0.55, 0.2745, z);
  for (const z of [-0.5, 0.6]) add(g, new THREE.BoxGeometry(0.07, 0.035, 0.26), M.wood, 0.5, PY - Y + 0.05, z);
  // Lichtsignal hinter der Bahnsteigspitze, Lampen zur Kamera hin: rot, bis die Sanktionen auslaufen, dann grün
  const sg = grp(scene, P_SIG[0], G + 0.045, P_SIG[1]); sg.rotation.y = HA; add(sg, rbox(0.12, 0.04, 0.12, 0.01), M.grey, 0, 0.02, 0);
  add(sg, new THREE.CylinderGeometry(0.018, 0.022, 0.62, 12), M.steel, 0, 0.33, 0); add(sg, rbox(0.1, 0.2, 0.06, 0.015), M.dark, 0, 0.62, 0);
  add(sg, new THREE.CylinderGeometry(0.075, 0.075, 0.012, 24).rotateX(PI / 2), M.dark, 0, 0.62, 0.035);
  SIGR = std('#5a1a1c', {roughness: 0.3, emissive: RED, emissiveIntensity: 0}); SIGG = std('#183a24', {roughness: 0.3, emissive: '#3fd07a', emissiveIntensity: 0});
  for (const [m, y] of [[SIGR, 0.665], [SIGG, 0.575]]) for (const z of [0.033, -0.033]) add(sg, new THREE.SphereGeometry(0.024, 16, 10), m, 0, y, z, false);}
DROP.push(...scene.children.slice(D3));
const [TB0, TB1] = lineRange(RA, 0);
function trainB(t) {const u = Math.max(0, t - E.frei - 0.35); return TS + (u < 3.2 ? 0.22 * u * u : 2.2528 + 1.408 * (u - 3.2));}   // steht bis kurz nach Grün, fährt dann an und aus der Platte

// ---------- Schilder der Vorhaben auf der Landschaftsplatte ----------
const ASYL = mastSign(P_ASYL[0], G + 0.03, P_ASYL[1], -18, 1.4, 1.52, 1.0, asylT, false);
const AKWS = mastSign(P_AKW[0], G + 0.07, P_AKW[1], -14, 1.2, 1.32, 1.45, akwT, false);
const SANKT = mastSign(P_SANKT[0], gy(P_SANKT[0], P_SANKT[1]), P_SANKT[1], -18, 1.6, 0.98, 0.8, sanktT, true);
const BEN = mastSign(P_BEN[0], G + 0.03, P_BEN[1], -2, 1.8, 1.22, 0.9, benT, false);
const WAFFS = mastSign(WAFF.q[0], G + (STUDIO ? 0.03 : 0.07), WAFF.q[1], WAFF.rot, 1.3, 1.52, 1.0, waffT, true);
// rotes „Stopp“ legt sich quer über die Kiste, sobald die Schranke zu ist (sonst liest sich der Haken wie „Waffenlieferungen: ja“; Prüfung 21.12.2026)
const STOPP = grp(WAFFS.g, 0, 1.0 + 1.52 * 0.226, 0.087); STOPP.rotation.z = 0.04;   // deckt die Kiste ganz ab
{const st = tex(550, 260, (g, w, h) => {g.fillStyle = RED; g.fillRect(0, 0, w, h); g.strokeStyle = '#ffffff'; g.lineWidth = 8; g.strokeRect(13, 13, w - 26, h - 26); g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    fit(g, 'Stopp', IT8, 170, w - 110); g.fillText('Stopp', w / 2, 188);}), rm = keep(std(RED, {roughness: 0.55}));
  add(STOPP, new THREE.BoxGeometry(1.1, 0.52, 0.03), [rm, rm, rm, rm, faceM(st), rm], 0, 0, 0);}
const EUS = mastSign(EUP[0], G + 0.075 + 0.2, EUP[1] - 0.25, 0, 0.95, 0.6, 0.55, tex(475, 300, (c, w, h) => {paper(c, w, h); c.fillStyle = INK; c.textAlign = 'center'; fit(c, 'EU', IT8, 230, w - 120); c.fillText('EU', w / 2, 232);}), false);

// ================= Stifte =================
const pinG = (r, h) => merge([moved(new THREE.CylinderGeometry(r, r * 1.06, h - r * 0.6, 16), 0, (h - r * 0.6) / 2, 0), moved(new THREE.SphereGeometry(r, 16, 8, 0, PI * 2, 0, PI / 2).scale(1, 0.6, 1), 0, h - r * 0.6, 0)]);
const pinM = keep(std('#ffffff', {roughness: 0.5})), C_N = new THREE.Color(DARK ? '#c9ced8' : '#d9d4ca'), C_G = new THREE.Color(AFD), C_GREY = new THREE.Color('#a39f97'), C_EU = new THREE.Color('#b9c5d8'), tmpC = new THREE.Color();
if (DARK) pinM.onBeforeCompile = sh => {sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n#ifdef USE_COLOR\ntotalEmissiveRadiance += vColor.rgb * 0.16 * smoothstep(0.25, 0.6, vColor.b - vColor.r);\n#endif');};
const pins = (geo, n) => {const m = new THREE.InstancedMesh(geo, pinM, n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return m;};
const setPin = (m, i, x, y, z, kg, c0, bump = 0, sc = 1) => {dum.position.set(x, y, z); dum.rotation.set(0, 0, 0); dum.scale.set(sc, sc * (1 + bump), sc); dum.updateMatrix(); m.setMatrixAt(i, dum.matrix); m.setColorAt(i, tmpC.copy(c0).lerp(C_G, kg));};
const done = m => {m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true;};
const turn = (t, T, d = 0.26) => {const k = seg(t, T, T + d); return [smooth(k), k > 0 && k < 1 ? 0.45 * Math.sin(PI * k) : 0];};   // Stift wird grün und hüpft dabei kurz
const C_EUOFF = new THREE.Color('#4b5164'), C_GOLD = new THREE.Color(GOLD), C_RED = new THREE.Color(RED), C_BSW = new THREE.Color(BSW), C_PALE = new THREE.Color('#8fd3ff'), C_OFF = new THREE.Color('#596071'), C_HYP = new THREE.Color('#6aa9dc'), C_PLG = new THREE.Color('#2a3142'), C_PLB = new THREE.Color('#2a3142').lerp(new THREE.Color('#1667a6'), 0.35), tmpC2 = new THREE.Color();
const setPinC = (m, i, x, y, z, col, bump = 0, sc = 1) => {dum.position.set(x, y, z); dum.rotation.set(0, 0, 0); dum.scale.set(sc, sc * (1 + bump), sc); dum.updateMatrix(); m.setMatrixAt(i, dum.matrix); m.setColorAt(i, col);};
// Ring der 27: Deutschland (Stift 0) steht vorn zur Kamera hin; über ihm erscheint später das „Nein“ auf einem Stäbchen
const EUN = 27, EUA0 = -18 * PI / 180, EUPIN = Array.from({length: EUN}, (_, i) => {const a = EUA0 + i / EUN * PI * 2; return [EUP[0] + Math.sin(a) * 1.46, EUP[1] + Math.cos(a) * 1.46];}), EUM = pins(pinG(0.062, 0.2), EUN);
const NA = EUA0 - (DARK ? 180 / EUN : 0) * PI / 180, NR = DARK ? 1.46 : 1.62, NEIN = grp(scene, EUP[0] + Math.sin(NA) * NR, G + 0.075, EUP[1] + Math.cos(NA) * NR); NEIN.rotation.y = DARK ? 0 : NA;   // in der Lücke links neben Deutschland: verdeckt keinen Stift
{const ph = DARK ? 0.88 : 0.66, bw = DARK ? 0.96 : 0.66, bh = DARK ? 0.55 : 0.38; add(NEIN, new THREE.CylinderGeometry(0.014, 0.014, ph, 10), M.steel, 0, ph / 2, 0); boardMesh(NEIN, bw, bh, neinT, 0, ph + bh / 2 - 0.03, 0.026, 0.022);}
const lawn = (x0, x1, z0, z1) => add(scene, slab([[x0, z0], [x1, z0], [x1, z1], [x0, z1]], G, G + 0.018), std('#dde5ca', {roughness: 0.93}));

// ================= Platte P: Plenarsaal =================
// Sitzordnung genau wie im Einstieg (14 Reihen, je Reihe dieselbe Sitzzahl und dieselben Winkel, maßstäblich HS0): Die Überblendung passt Sitz für Sitz.
// Nach der Blende öffnet sich der Mittelgang (die inneren Sitze rücken nach außen, der äußerste bleibt stehen): rechts vom Gang 316 Sitze (Kanzlermehrheit), links 314.
const ER0 = 0.417, EDR = 0.068, EDX = 0.06, PROWS = 14, HS0 = 4.05 / (ER0 + EDR * (PROWS - 1));
const PCX = -13.5, PCZ = 1.6, PR0 = ER0 * HS0, PDR = EDR * HS0, PRO = PR0 + PDR * (PROWS - 0.5), SEATS = [];
const GANG = 0.16, AISLE = [16.2, 17.0];   // halbe Gangbreite bis zur Sitzmitte; Öffnen des Gangs (Sprechzeit)
{const NJ = []; for (let j = 0; j < PROWS; j++) {let n = Math.round(PI * (ER0 + j * EDR) / EDX); if (n % 2 === 0) n += (PI * (ER0 + j * EDR) / EDX > n ? 1 : -1); NJ.push(n);}
  {let tot = NJ.reduce((a, b) => a + b, 0), j = PROWS - 1; while (tot !== 630) {const d = tot > 630 ? -2 : 2; NJ[j] += d; tot += d; j = j > 4 ? j - 1 : PROWS - 1;}}
  const CR = j => j % 2 === 0 || j === 13;   // Mittelsitz geht nach rechts (8 Reihen) oder links (6 Reihen): 308 + 8 = 316
  for (let j = 0; j < PROWS; j++) {const n = NJ[j], r = PR0 + PDR * j, c = (n - 1) / 2, aMax = PI / 2 * (n - 1) / n, ga = GANG / r, cR = CR(j);
    for (let i = 0; i < n; i++) {const a0 = PI * (i - c) / n, side = i > c || (i === c && cR) ? 1 : -1, aIn = (side > 0) === cR ? 0 : PI / n;
      const k = (Math.abs(a0) - aIn) / Math.max(1e-6, aMax - aIn), a1 = side * (ga + k * (aMax - ga));
      SEATS.push({j, r, a0, a1, side, th1: a0, ang: PI / 2 + a1, h: HS0 * (0.008 + 0.017 * j)});}}
  // AfD-Block wie im Einstieg: die 200 Sitze mit dem größten Winkel (bei gleichem Winkel die vordere Reihe zuerst); dann die 116 bis zur Mehrheit
  const order = SEATS.map((s, k) => k).sort((a, b) => SEATS[b].th1 - SEATS[a].th1 || SEATS[a].j - SEATS[b].j); order.forEach((k, r) => {SEATS[k].afd = r < 200; SEATS[k].rank = r;});
  const gap = SEATS.filter(q => q.side > 0 && !q.afd).sort((p, q) => q.a1 - p.a1); gap.forEach((q, r) => q.gr = r / (gap.length - 1));
  const oth = SEATS.filter(q => q.side < 0).sort((p, q) => p.a1 - q.a1); oth.forEach((q, r) => q.or = r / (oth.length - 1));}
// Stühle auf Sockeln wie im Einstieg (dieselbe Form, maßstäblich), Glanz der blauen Sitze über ein eigenes Attribut
const SEATM = (() => {const S = HS0, seat = rbox(0.046 * S, 0.012 * S, 0.04 * S, 0.005 * S); seat.translate(0, 0.026 * S, 0);
  const bk = rbox(0.046 * S, 0.042 * S, 0.01 * S, 0.004 * S); bk.rotateX(-0.12); bk.translate(0, 0.05 * S, -0.019 * S);
  const stem = new THREE.CylinderGeometry(0.0045 * S, 0.006 * S, 0.02 * S, 10); stem.translate(0, 0.01 * S, 0); const foot = new THREE.CylinderGeometry(0.014 * S, 0.016 * S, 0.003 * S, 18); foot.translate(0, 0.0015 * S, 0);
  const geo = merge([seat, bk, stem, foot]); geo.setAttribute('aGlow', new THREE.InstancedBufferAttribute(new Float32Array(SEATS.length), 1));
  const m = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.5}); m.userData.keep = true;
  m.onBeforeCompile = sh => {sh.vertexShader = 'attribute float aGlow;\nvarying float vGlow;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = aGlow;');
    sh.fragmentShader = 'varying float vGlow;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n#ifdef USE_COLOR\ntotalEmissiveRadiance += vColor.rgb * vGlow;\n#endif');};
  const o = new THREE.InstancedMesh(geo, m, SEATS.length); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; scene.add(o); return o;})();
const PLINTHM = (() => {const g = rbox(0.052 * HS0, 1, 0.054 * HS0, 0.006 * HS0); g.translate(0, 0.5, 0); const m = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.55}); m.userData.keep = true;
  const o = new THREE.InstancedMesh(g, m, SEATS.length); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; scene.add(o); return o;})();
const PRISE = [];   // Saalwand, Präsidium, Pult, Bänke, Pfosten: wachsen nach der Überblendung aus dem Boden
let CORD, CORDL, PG;
{const tone = DARK ? keep(std('#2a3142', {roughness: 0.5, metalness: 0.12, side: THREE.DoubleSide})) : std('#efeae0', {roughness: 0.9, side: THREE.DoubleSide}), WT = 0.88;   // halbrunde Saalwand hinter der letzten Reihe
  PG = grp(scene, 0, G, 0); PRISE.push(PG); const g0 = -G;   // alles hier wächst gemeinsam aus dem Boden (y relativ zum Boden)
  const pts = [new THREE.Vector2(PRO + 0.12, 0), new THREE.Vector2(PRO + 0.12, WT), new THREE.Vector2(PRO, WT), new THREE.Vector2(PRO, 0)];
  const lg = new THREE.LatheGeometry(pts, 144, PI / 2, PI).toNonIndexed(); lg.computeVertexNormals(); add(PG, lg, tone, PCX, 0, PCZ);
  for (const s of [-1, 1]) add(PG, rbox(0.24, WT + 0.1, 0.24, 0.012), DARK ? tone : M.gips, PCX + s * (PRO + 0.06), (WT + 0.1) / 2, PCZ + 0.03);
  const fl = []; for (let i = 0; i <= 48; i++) {const a = i / 48 * PI; fl.push([PCX - Math.cos(a) * (PR0 - PDR / 2), PCZ - Math.sin(a) * (PR0 - PDR / 2)]);}
  const fm = DARK ? keep(std('#1f2534', {roughness: 0.45, metalness: 0.12})) : std('#e6e0d4', {roughness: 0.92}); add(PG, slab(fl, 0, 0.012), fm); add(PG, new THREE.BoxGeometry(3.3, 0.03, 1.15), fm, PCX, 0.015, PCZ + 0.62);
  if (NIGHT) {add(scene, slab(fl, G, G + 0.005), fm); add(scene, new THREE.BoxGeometry(3.3, 0.005, 1.15), fm, PCX, G + 0.0025, PCZ + 0.62);}   // Nachtlook: der Hallenboden liegt von Anfang an dunkel da
  const PM = DARK ? keep(std('#8e8a83', {roughness: 0.86})) : M.gips;   // Präsidium, Pult und Bänke: im dunklen Studio mattes Mittelgrau (Gips glühte unter dem Kuppellicht wie eine Lampe)
  add(PG, rbox(1.9, 0.1, 0.6, 0.012), M.card2, PCX, 0.08, PCZ + 0.74); add(PG, rbox(1.5, 0.24, 0.24, 0.014), PM, PCX, 0.25, PCZ + 0.8);   // Präsidium
  add(PG, rbox(0.3, 0.3, 0.2, 0.014), PM, PCX, 0.18, PCZ + 0.2);                                                                           // Rednerpult
  for (const s of [-1, 1]) {const o = add(PG, rbox(0.62, 0.18, 0.2, 0.014), PM, PCX + s * 1.2, 0.102, PCZ + 0.78); o.rotation.y = -s * 0.14;}   // Regierungs- und Bundesratsbank neben dem Präsidium (wie im Bundestag)
  // rote Schnur an der Schwelle 316: vom Pfosten vor der ersten Reihe durch den Mittelgang zum Pfosten auf der Saalwand
  const A = V3(PCX, G + 0.012 + 0.3, PCZ - 1.1), B = V3(PCX, G + WT + 0.12, PCZ - PRO - 0.06); add(PG, new THREE.CylinderGeometry(0.02, 0.024, 0.3, 12), M.steel, A.x, A.y - 0.15 + g0, A.z); add(PG, new THREE.CylinderGeometry(0.02, 0.024, 0.12, 12), M.steel, B.x, B.y - 0.06 + g0, B.z);
  for (const q of [A, B]) add(PG, new THREE.SphereGeometry(0.036, 14, 10), M.steel, q.x, q.y + g0, q.z);
  const d = B.clone().sub(A); CORDL = d.length(); const cg = new THREE.CylinderGeometry(0.05, 0.05, 1, 12); cg.translate(0, 0.5, 0); CORD = add(scene, cg, std(RED, {roughness: 0.6}), A.x, A.y, A.z); CORD.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize());
}
// Treppe im Mittelgang: füllt den Graben zwischen den hohen Sockeln, sobald sich der Gang öffnet (sonst stünde dort ein schwarzes Loch, Prüfung 21.12.2026)
const STEPS = grp(scene, PCX, G, PCZ);
{const sm = keep(std('#5a658f', {roughness: 0.82})), sw = 2 * GANG - 0.052 * HS0 - 0.012;
  for (let j = 0; j < PROWS; j++) {const h = HS0 * (0.008 + 0.017 * j) - 0.016; if (h < 0.008) continue; add(STEPS, new THREE.BoxGeometry(sw, h, PDR + 0.002), sm, 0, h / 2, -(PR0 + PDR * j));}}

// ================= Platte R1: Grundgesetz (2/3) und Menschenwürde (nie) blockiert, Bundesrat mit 69 Stimmen (4 aus Sachsen-Anhalt), Abschiebungen (Länder) =================
// Die Reihe geht auf R2 weiter: Rundfunkbeitrag (Länder) und das Atomkraftwerk im Rückbau. Alle bekommen dasselbe Absperrband mit rundem Siegel.
const BZ0 = 1.0, BLD = [
  {x: 10.25, W: 2.4, D: 1.5, H: 1.45, name: ['GRUND-', 'GESETZ'], tint: '#f3e7cc', roof: '#8a929b', seal: '2/3', T: E.siegel1, cols: [0.66, 0.87, 1.08], ww: 0.13, rows: [[0.16, 0.4], [0.64, 0.9], [1.04, 1.3]]},
  {x: 12.95, W: 2.2, D: 1.5, H: 1.08, name: ['MENSCHEN-', 'WÜRDE'], tint: '#dde6ee', roof: '#a59488', seal: 'NIE', T: E.siegel2, cols: [0.72, 0.96], ww: 0.17, rows: [[0.14, 0.4], [0.64, 0.94]]},
  {x: STUDIO ? 23.1 : 22.45, W: 2.3, D: 1.5, H: 1.24, name: ['ABSCHIE-', 'BUNGEN'], tint: '#efdcae', roof: '#737d88', seal: 'LÄNDER', T: E.siegel3, cols: [0.72, 1.0], ww: 0.16, rows: [[0.14, 0.4], [0.64, 1.08]]},
  {x: STUDIO ? 26.05 : 26.75, W: 1.9, D: 1.5, H: 1.16, name: ['RUNDFUNK-', 'BEITRAG'], tint: '#e3e8dc', roof: '#b86f52', seal: 'LÄNDER', T: E.siegel4, cols: [0.7, 0.94], ww: 0.16, rows: [[0.14, 0.4], [0.64, 1.0]]},
  {x: 29.17, z: 0.9, W: 1.66, D: 1.4, akw: true, seal: 'RÜCKBAU', T: E.siegel5}];
// Atomkraftwerk im Rückbau (Modell auf eigener Kartonplatte): Kühlturm nur noch als Stumpf, Reaktorkuppel zu einem Viertel abgetragen,
// Turmdrehkran hebt ein Kuppelstück, Mulde mit Schutt, Betonteile; vorn am Reaktor das gelbe Strahlenzeichen
function akwModel(g, b, Y0) {
  add(g, new THREE.BoxGeometry(b.W + 0.1, Y0, b.D + 0.1), M.card2, 0, Y0 / 2, 0);
  const wall = std('#dccbb4', {roughness: 0.85}), dm = std('#e9e4da', {roughness: 0.6, side: THREE.DoubleSide}), band = std('#c4beb2', {roughness: 0.9}), conc = std('#cfc9bd', {roughness: 0.9});
  {const x = -0.48, z = -0.36, Ht = 0.62, rb = 0.27, pts = []; for (let i = 0; i <= 24; i++) {const y = Ht * i / 24, q = y / Ht; pts.push(new THREE.Vector2(rb * (1 - 0.34 * Math.sin(q * PI * 0.62)), y));}
    add(g, new THREE.LatheGeometry(pts, 56), std('#d6d0c4', {roughness: 0.85, side: THREE.DoubleSide}), x, Y0, z);
    add(g, new THREE.CircleGeometry(rb * 0.95, 40).rotateX(-PI / 2), std('#a9a498', {roughness: 1}), x, Y0 + 0.12, z, false);}
  const rx = -0.28, rz = 0.24, RR = 0.32, RH = 0.5;
  add(g, new THREE.CylinderGeometry(RR, RR + 0.015, RH, 48), wall, rx, Y0 + RH / 2, rz);
  add(g, new THREE.SphereGeometry(RR, 48, 18, PI, PI * 1.5, 0, PI / 2), dm, rx, Y0 + RH, rz);   // offenes Viertel vorn rechts
  add(g, new THREE.CylinderGeometry(RR + 0.012, RR + 0.012, 0.03, 48), band, rx, Y0 + 0.16, rz);
  add(g, new THREE.PlaneGeometry(0.17, 0.17), std('#ffffff', {roughness: 0.5, map: tex(256, 256, (c, w) => {c.fillStyle = '#f2c230'; c.fillRect(0, 0, w, w); c.strokeStyle = '#1d1d1b'; c.lineWidth = 10; c.strokeRect(5, 5, w - 10, w - 10);
    const m = w / 2, R = 92; c.fillStyle = '#1d1d1b'; for (const a of [-150, -30, 90]) {const a0 = (a - 30) * PI / 180, a1 = (a + 30) * PI / 180; c.beginPath(); c.arc(m, m, R, a0, a1); c.arc(m, m, R * 0.3, a1, a0, true); c.closePath(); c.fill();}
    c.beginPath(); c.arc(m, m, R * 0.19, 0, PI * 2); c.fill();})}), rx, Y0 + 0.31, rz + RR + 0.008, false);
  // Turmdrehkran, Ausleger zum offenen Teil der Kuppel hin
  const cy = std('#e3bd55', {roughness: 0.55}), kr = grp(g, 0.45, Y0, -0.35), CH = 1.34; kr.rotation.y = 0.68;
  add(kr, new THREE.BoxGeometry(0.16, 0.06, 0.16), M.grey, 0, 0.03, 0); add(kr, new THREE.BoxGeometry(0.055, CH, 0.055), cy, 0, 0.06 + CH / 2, 0);
  const jy = 0.06 + CH; add(kr, new THREE.BoxGeometry(1.2, 0.04, 0.04), cy, -0.36, jy + 0.02, 0); add(kr, new THREE.BoxGeometry(0.05, 0.13, 0.05), cy, 0, jy + 0.1, 0);
  add(kr, rbox(0.12, 0.09, 0.1, 0.01), M.dark, 0.2, jy - 0.02, 0); add(kr, rbox(0.07, 0.07, 0.07, 0.008), M.white, -0.02, jy - 0.05, 0.06);
  const hy = Y0 + RH + RR + 0.2 - Y0; add(kr, new THREE.CylinderGeometry(0.004, 0.004, jy - hy - 0.04, 6), M.dark, -0.8, (jy + hy + 0.04) / 2, 0);
  add(kr, rbox(0.22, 0.05, 0.15, 0.008), conc, -0.8, hy, 0);
  // Mulde mit Schutt und gestapelte Betonteile
  {const m = grp(g, 0.06, Y0, -0.5); add(m, rbox(0.32, 0.12, 0.18, 0.012), std('#9d978c', {roughness: 0.7}), 0, 0.06, 0); for (const [x, z, s] of [[-0.07, 0.02, 0.06], [0.05, -0.03, 0.07], [0.09, 0.04, 0.05]]) add(m, rbox(s, s * 0.8, s, 0.008), conc, x, 0.12 + s * 0.3, z);}
  for (const [x, z, k] of [[0.62, 0.15, 0], [0.62, 0.15, 1], [0.62, -0.05, 0]]) add(g, rbox(0.22, 0.06, 0.12, 0.008), conc, x, Y0 + 0.03 + k * 0.06, z);
  // Pfosten für das Absperrband an den vier Ecken
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(g, new THREE.CylinderGeometry(0.016, 0.018, 0.34, 10), M.grey, sx * (b.W / 2 + 0.12), Y0 + 0.17, sz * (b.D / 2 + 0.12));
}
{const tapeG = new THREE.BoxGeometry(1, 0.11, 0.014); tapeG.translate(0.5, 0, 0); const tapeM = std(RED, {roughness: 0.5}), sealM = std(RED, {roughness: 0.45});
  const win = (g, x, y, w, h) => {g.fillStyle = DARK ? '#4a5366' : '#aab2ba'; g.fillRect(x, y, w, h); g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(x + w / 2 - 1.5, y, 3, h); g.fillRect(x, y + h * 0.45, w, 3); g.strokeStyle = '#e2ddd1'; g.lineWidth = 5; g.strokeRect(x, y, w, h);};
  const sideT = tex(600, 500, (g, w, h) => {g.fillStyle = '#f6f3ec'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9e4d9'; g.fillRect(0, h - 40, w, 40); for (const x of [120, 300, 480]) for (const y of [90, 280]) win(g, x - 36, y, 72, 110);}), sideM = c => std(c, {map: sideT, roughness: 0.85});
  for (const b of BLD) {const g = grp(scene, b.x, G, b.z ?? BZ0), S = 400, Y0 = 0.05; b.g = g;
    if (b.akw) akwModel(g, b, Y0);
    else {const ft = tex(Math.round(b.W * S), Math.round(b.H * S), (c, w, h) => {const X = x => (x + b.W / 2) * S, Yp = y => h - y * S; c.fillStyle = '#f6f3ec'; c.fillRect(0, 0, w, h); c.fillStyle = '#e9e4d9'; c.fillRect(0, Yp(0.1), w, 0.1 * S);
        c.fillStyle = '#e2ddd1'; c.fillRect(X(-0.31), Yp(0.68), 0.62 * S, 0.68 * S); c.fillStyle = '#a9a498'; c.fillRect(X(-0.25), Yp(0.62), 0.5 * S, 0.62 * S); c.fillStyle = '#e2ddd1'; c.fillRect(X(0) - 2.5, Yp(0.62), 5, 0.62 * S);   // Tür im freien Mittelfeld
        for (const s of [-1, 1]) for (const x of b.cols) for (const [y0, y1] of b.rows) win(c, X(s * x - b.ww / 2), Yp(y1), b.ww * S, (y1 - y0) * S);});
      add(g, new THREE.BoxGeometry(b.W + 0.24, Y0, b.D + 0.24), M.card2, 0, Y0 / 2, 0);
      const sm = sideM(b.tint), pm = std(b.tint, {roughness: 0.85}); add(g, new THREE.BoxGeometry(b.W, b.H, b.D), [sm, sm, pm, pm, std(b.tint, {map: ft, roughness: 0.85}), pm], 0, Y0 + b.H / 2, 0);
      add(g, rbox(b.W + 0.12, 0.07, b.D + 0.12, 0.01), std(b.roof, {roughness: 0.85}), 0, Y0 + b.H + 0.035, 0);
      const sy = Y0 + b.H + 0.07, zs = b.D / 2 - 0.14; for (const s of [-1, 1]) add(g, new THREE.BoxGeometry(0.05, 0.56, 0.05), M.grey, s * 0.78, sy + 0.28, zs - 0.0426);   // Namensschild auf dem Dach
      boardMesh(g, 2.1, 0.68, tex(1050, 340, (c, w, h) => {paper(c, w, h); c.fillStyle = INK; c.textAlign = 'center'; const px = Math.min(...b.name.map(s => fit(c, s, IT8, 150, w - 110))); c.font = IT8.replace('#', px); c.fillText(b.name[0], w / 2, 146); c.fillText(b.name[1], w / 2, 296);}), 0, sy + 0.12 + 0.34, zs, 0.035);}
    const ty = Y0 + (b.akw ? 0.2 : 0.55), off = b.akw ? 0.12 : 0.03; b.tape = [[-b.W / 2 - off, b.D / 2 + off, 0, b.W + 2 * off], [b.W / 2 + off, b.D / 2 + off, PI / 2, b.D + 2 * off], [b.W / 2 + off, -b.D / 2 - off, PI, b.W + 2 * off], [-b.W / 2 - off, -b.D / 2 - off, -PI / 2, b.D + 2 * off]]
      .map(([x, z, r, len]) => {const m = add(g, tapeG, tapeM, x, ty, z); m.rotation.y = r; m.userData.len = len; return m;});
    const SRd = b.akw ? 0.27 : 0.5, sg = grp(g, b.akw ? 0.4 : 0, Y0 + (b.akw ? 0.3 : 0.66), b.D / 2 + off + (b.akw ? 0.2 : 0.008)); sg.rotation.z = -0.09; b.sg = sg; b.sz = sg.position.z;   // rundes Siegel auf Band und Tür
    const sc = new THREE.CylinderGeometry(SRd, SRd, 0.05, 56); sc.rotateX(PI / 2); add(sg, sc, sealM, 0, 0, 0.025);
    add(sg, new THREE.CircleGeometry(SRd, 56), std('#ffffff', {roughness: 0.45, map: tex(512, 512, (c, w) => {const m = w / 2; c.fillStyle = RED; c.fillRect(0, 0, w, w); c.strokeStyle = '#ffffff'; c.lineWidth = 9; c.beginPath(); c.arc(m, m, m * 0.86, 0, PI * 2); c.stroke();
      c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; const px = fit(c, b.seal, IT8, 250, w * 0.74); c.fillText(b.seal, m, m + px * 0.355);})}), 0, 0, 0.0505, false);}
  // Grundgesetz: breite Stufen; Menschenwürde: zwei Pflanzkübel; Abschiebungen: Hecken und Zypressen; Rundfunk: Sendemast auf dem Dach
  add(scene, new THREE.BoxGeometry(1.1, 0.03, 0.3), M.card2, BLD[0].x, G + 0.015, BZ0 + BLD[0].D / 2 + 0.27);
  for (const s of [-1, 1]) {const x = BLD[1].x + s * 0.62, z = BZ0 + BLD[1].D / 2 + 0.3; add(scene, new THREE.CylinderGeometry(0.1, 0.085, 0.12, 20), M.gips, x, G + 0.06, z); add(scene, new THREE.IcosahedronGeometry(0.11, 2), std('#9dbd78', {roughness: 0.95}), x, G + 0.2, z);}
  {const hm = std('#c3d4ab', {roughness: 0.95}), x = BLD[2].x, z = BZ0 + BLD[2].D / 2 + 0.5; for (const s of [-1, 1]) {add(scene, rbox(0.62, 0.17, 0.17, 0.04), hm, x + s * 0.8, G + 0.085, z); const c = new THREE.ConeGeometry(0.09, 0.52, 14); add(scene, c, hm, x + s * 1.3, G + 0.26, BZ0 - 0.3);}}
  {const b = BLD[3], y = G + 0.05 + b.H + 0.07, x = b.x - 0.85, z = BZ0 - 0.42; add(scene, new THREE.CylinderGeometry(0.012, 0.02, 0.62, 8), M.steel, x, y + 0.31, z);
    for (const h of [0.24, 0.42]) {const r = add(scene, new THREE.TorusGeometry(0.05, 0.006, 6, 20), M.steel, x, y + h, z); r.rotation.x = PI / 2;}
    const d = add(scene, new THREE.SphereGeometry(0.11, 24, 12, 0, PI * 2, 0, PI / 2.6), M.white, x + 0.42, y + 0.02, z + 0.1); d.rotation.x = -0.9;}
}
const LAENDER = [['BW', 6], ['BY', 6], ['BE', 4], ['BB', 4], ['HB', 3], ['HH', 3], ['HE', 5], ['MV', 3], ['NI', 6], ['NW', 6], ['RP', 4], ['SL', 3], ['SN', 4], ['ST', 4], ['SH', 4], ['TH', 4]];
const BRX = 17.7, BRZ = -1.0, TRAYS = [], BRP = [], C_CARD = new THREE.Color(DARK ? '#d3d8e0' : '#f4f0e7'), C_MARK = new THREE.Color('#bcd6ec');
{LAENDER.forEach(([kz, n], i) => {const gr = kz === 'ST' ? 1 : 0, x = BRX + (i % 4 - 1.5) * 1.38, z = BRZ + (Math.floor(i / 4) - 1.5) * 1.25, mat = keep(std('#f4f0e7', {roughness: 0.9}));
    const top = keep(std('#f4f0e7', {roughness: 0.9, map: tex(520, 328, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(62,56,46,0.78)'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = IT7.replace('#', 118); g.fillText(kz, w / 2, 282);
      g.strokeStyle = 'rgba(70,62,50,0.16)'; g.lineWidth = 3; g.strokeRect(12, 12, w - 24, h - 24);})}));
    const g = grp(scene, x, G, z); add(g, new THREE.BoxGeometry(1.3, 0.07, 0.82), [mat, mat, top, mat, mat, mat], 0, 0.035, 0); TRAYS.push({g, mat, top, gr, x, z});
    for (let q = 0; q < n; q++) BRP.push({tr: i, x: x + (q - (n - 1) / 2) * 0.2, z: z - 0.17, gr});});
  let q = 0; for (const p of BRP) p.q = p.gr ? q++ : -1;}
const BRM = pins(pinG(0.062, 0.2), BRP.length);

// ================= Platte R2: Reliefkarte der Länder (Sachsen-Anhalt hebt sich und wird blau), Stelle für Remigration, Landtag mit 83 Stiften =================
const MX = 33.0, MZ = -1.8, MAPH = 6.4, LANDM = []; let STM = null, STH = 0, STP = null;
{const k = MAPH / (55.06 - 47.27), c0 = Math.cos(51.2 * PI / 180), prj = ([lo, la]) => [(lo - 10.45) * c0 * k, (la - 51.165) * k];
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
  const tones = DARK ? ['#e4e7ec', '#d3d8e0', '#dcdfe6', '#c9ced8'] : ['#f3ead6', '#e9dcc0', '#efe4cc', '#e2d3b5'], BT = 0.012;
  GEO.features.forEach((f, i) => {const id = f.properties.id, polys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates], shapes = []; let ca = 0, cx = 0, cy = 0;
    for (const pl of polys) {const o = ring(pl[0], 0.013); if (!o || Math.abs(sArea(o.map(v => [v.x, v.y]))) < 0.012) continue; const sh = new THREE.Shape(o);
      const ar = Math.abs(sArea(o.map(v => [v.x, v.y]))); if (ar > ca) {ca = ar; cx = o.reduce((s, v) => s + v.x, 0) / o.length; cy = o.reduce((s, v) => s + v.y, 0) / o.length;}
      for (const hr of pl.slice(1)) {const hp = ring(hr, -0.013); if (hp && Math.abs(sArea(hp.map(v => [v.x, v.y]))) > 0.01) sh.holes.push(new THREE.Path(hp));} shapes.push(sh);}
    const city = ['DE-BE', 'DE-HB', 'DE-HH'].includes(id), h = city ? 0.17 : 0.09 + (i * 7 % 4) * 0.018;
    const eg = new THREE.ExtrudeGeometry(shapes, {depth: h, bevelEnabled: true, bevelThickness: BT, bevelSize: 0.01, bevelOffset: -0.01, bevelSegments: 1, curveSegments: 1}); eg.rotateX(-PI / 2);
    const m = add(scene, eg, keep(std(tones[i % 4], {roughness: 0.85})), MX, G + 0.05 + BT, MZ); m.userData.c0 = new THREE.Color(tones[i % 4]); LANDM.push(m); if (id === 'DE-ST') {STM = m; STH = h + BT; STP = [MX + cx, MZ - cy];}});
  if (!STM) throw new Error('Karte: Sachsen-Anhalt fehlt');}
// neben dem Landtag: kleines Amtsgebäude und Schild „Stelle für Remigration“ mit Fähnchen (erscheinen bei E.stelle)
const YP0 = G + 0.02;   // Pflasterhöhe (wie YP weiter unten)
const STG = grp(scene, 34.2, YP0, 2.3), STW = grp(STG, 0, 0, 0);   // rechts hinter dem Landtag (Prüfung 21.12.2026: vorher auf der Karte, die Kamera pendelte dreimal zwischen Karte und Landtag)
{const bg = grp(STW, -0.3, 0, 0.12); add(bg, rbox(0.36, 0.22, 0.26, 0.012), M.gips, 0, 0.11, 0); add(bg, rbox(0.4, 0.03, 0.3, 0.008), std('#8a929b', {roughness: 0.85}), 0, 0.235, 0);
  for (const x of [-0.12, 0, 0.12]) add(bg, new THREE.BoxGeometry(0.06, 0.045, 0.004), M.glass, x, 0.172, 0.131, false);
  for (const x of [-0.12, 0.12]) add(bg, new THREE.BoxGeometry(0.06, 0.045, 0.004), M.glass, x, 0.095, 0.131, false); add(bg, new THREE.BoxGeometry(0.1, 0.11, 0.004), std('#a9a498'), 0, 0.055, 0.131, false);}
const STS = mastSign(0.2, 0, -0.02, 0, 0.84, 0.53, 0.42, stelleT, true, STW, 0.55);
// Landtag von Sachsen-Anhalt im Kleinen: 83 Stifte in fünf Halbkreisreihen, rechts die 39 der AfD, links davon die 4 des BSW; rote Schnur an der Mehrheit 42
const LT0 = KIDS();
const LCX = 33.0, LCZ = 4.3, LROWS = 5, LR0 = 0.72, LDR = 0.19, LRO = LR0 + LDR * (LROWS - 0.5), ltY = k => G + 0.05 + 0.024 * k, LSEATS = [];
{// Mittelgang in der Saalmitte: links 41, rechts 42 Sitze, damit die Schnur der Mehrheit im Gang liegt und keinen Stift berührt
  const EDG = 0.1, AW = 0.07, half = k => (LR0 + LDR * k) * PI / 2 - EDG - AW, tot = Array.from({length: LROWS}, (_, k) => half(k)).reduce((a, b) => a + b, 0);
  const split = N => {const n = Array.from({length: LROWS}, (_, k) => Math.floor(half(k) / tot * N)), rem = n.map((x, k) => [half(k) / tot * N - x, k]).sort((p, q) => q[0] - p[0]);
    for (let i = 0, m = N - n.reduce((a, b) => a + b, 0); i < m; i++) n[rem[i][1]]++; return n;};
  const nL = split(41), nR = split(42);
  for (let k = 0; k < LROWS; k++) {const r = LR0 + LDR * k, t0 = EDG / r, ta = PI / 2 - AW / r, tb = PI / 2 + AW / r;
    for (let i = 0; i < nL[k]; i++) {const ang = t0 + (i + 0.5) / nL[k] * (ta - t0); LSEATS.push({x: LCX - r * Math.cos(ang), y: ltY(k), z: LCZ - r * Math.sin(ang), ang, k});}
    for (let i = 0; i < nR[k]; i++) {const ang = tb + (i + 0.5) / nR[k] * (PI - t0 - tb); LSEATS.push({x: LCX - r * Math.cos(ang), y: ltY(k), z: LCZ - r * Math.sin(ang), ang, k});}}
  LSEATS.sort((p, q) => p.ang - q.ang || p.k - q.k);}
const LTM = pins(pinG(0.052, 0.16), LSEATS.length), LCB = PI / 2;
let LCORD, LCORDL; const LSIGN = [];
{const tone = DARK ? keep(std('#2a3142', {roughness: 0.5, metalness: 0.12, side: THREE.DoubleSide})) : std('#efeae0', {roughness: 0.9, side: THREE.DoubleSide}), WT = 0.34;
  const pts = [new THREE.Vector2(LRO + 0.07, 0), new THREE.Vector2(LRO + 0.07, WT), new THREE.Vector2(LRO, WT)];
  for (let k = LROWS - 1; k >= 0; k--) {const y = ltY(k) - G; pts.push(new THREE.Vector2(LR0 + LDR * (k + 0.5), y), new THREE.Vector2(LR0 + LDR * (k - 0.5), y));}
  pts.push(new THREE.Vector2(LR0 - LDR / 2, 0));
  const lg = new THREE.LatheGeometry(pts, 96, PI / 2, PI).toNonIndexed(); lg.computeVertexNormals(); add(scene, lg, tone, LCX, G, LCZ);
  const pw = LRO + 0.07 - (LR0 - LDR / 2); for (const s of [-1, 1]) {add(scene, new THREE.BoxGeometry(pw, 0.2, 0.05), M.gips, LCX + s * (LR0 - LDR / 2 + pw / 2), G + 0.1, LCZ + 0.025);
    add(scene, rbox(0.12, WT + 0.06, 0.12, 0.01), M.gips, LCX + s * (LRO + 0.035), G + (WT + 0.06) / 2, LCZ + 0.02);}
  const fl = []; for (let i = 0; i <= 32; i++) {const a = i / 32 * PI; fl.push([LCX - Math.cos(a) * (LR0 - LDR / 2), LCZ - Math.sin(a) * (LR0 - LDR / 2)]);}
  const fm = DARK ? keep(std('#1f2534', {roughness: 0.45, metalness: 0.12})) : std('#e6e0d4', {roughness: 0.92}); add(scene, slab(fl, G, G + 0.03), fm); add(scene, new THREE.BoxGeometry(1.5, 0.03, 0.7), fm, LCX, G + 0.015, LCZ + 0.35);
  add(scene, rbox(1.0, 0.08, 0.3, 0.01), M.card2, LCX, G + 0.07, LCZ + 0.48); add(scene, rbox(0.8, 0.16, 0.14, 0.012), M.gips, LCX, G + 0.11, LCZ + 0.52);   // Präsidium
  add(scene, rbox(0.18, 0.18, 0.12, 0.01), M.gips, LCX, G + 0.12, LCZ + 0.14);                                                                                  // Rednerpult
  // Schnur an der Mehrheit 42: vom Pfosten in der Saalmitte über die Reihen zum Pfosten auf der Wand
  const dx = -Math.cos(LCB), dz = -Math.sin(LCB), A = V3(LCX + dx * 0.36, G + 0.03 + 0.34, LCZ + dz * 0.36), B = V3(LCX + dx * (LRO + 0.1), G + WT + 0.1, LCZ + dz * (LRO + 0.1));
  add(scene, new THREE.CylinderGeometry(0.014, 0.017, 0.34, 10), M.steel, A.x, A.y - 0.17, A.z); add(scene, new THREE.CylinderGeometry(0.014, 0.017, 0.1, 10), M.steel, B.x, B.y - 0.05, B.z);
  for (const q of [A, B]) add(scene, new THREE.SphereGeometry(0.026, 12, 8), M.steel, q.x, q.y, q.z);
  const d = B.clone().sub(A); LCORDL = d.length(); const cg = new THREE.CylinderGeometry(0.022, 0.022, 1, 10); cg.translate(0, 0.5, 0); LCORD = add(scene, cg, std(RED, {roughness: 0.6}), A.x, A.y, A.z);
  LCORD.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize());
  const sg = grp(scene, LCX, G + WT + 0.2, LCZ - LRO - 0.035); sg.rotation.x = -0.35; LSIGN.push(sg); LSIGN.base = V3(LCX, G + WT, LCZ - LRO - 0.035);   // Namensschild über der Rückwand (die Schnur endet darunter), leicht zur Kamera geneigt
  for (const s of [-1, 1]) LSIGN.push(add(scene, new THREE.BoxGeometry(0.035, 0.24, 0.035), M.grey, LCX + s * 0.4, G + WT + 0.12, LCZ - LRO - 0.035));
  boardMesh(sg, 1.1, 0.32, tex(1040, 288, (c, w, h) => {paper(c, w, h); c.fillStyle = INK; c.textAlign = 'center'; fit(c, 'Landtag', IT8, 170, w - 110); c.fillText('Landtag', w / 2, 200);}), 0, 0.16, 0, 0.025);
}

const LTFAB = scene.children.slice(LT0).filter(o => o !== LCORD && !LSIGN.includes(o));
const D4 = KIDS();
// ================= Details auf den drei Modellplatten: Plätze, Straßen, Häuser, Grün, Verkehr =================
// Alles Unbewegte wird eingefärbt gesammelt und am Ende zu einem einzigen Netz verschmolzen; Bäume und Fahrzeuge sind Instanzen.
const RW = rng(77);   // welche Fenster nachts erleuchtet sind
const DECO = [], TREES = [], VEH = {car: [], bus: [], truck: []}, RD = rng(151), pick = a => a[Math.floor(RD() * a.length)];
const COL = {asph: '#9d978d', pave: '#ded4c2', plaza: '#e6dbc6', lot: '#cbc3b5', lawn: '#c7dca3', hedge: '#9dbd78', water: '#a6d0df', wood: '#c7a06c', iron: '#6f6c66', white: '#fbfaf5', stone: '#ece5d8'};
const WALLS = ['#f4efe4', '#f0e3c8', '#e9cf9c', '#d6dee6', '#e6e8da', '#eed6ce'], ROOFS = ['#c8805f', '#b86f52', '#d69a78', '#8a929b', '#a59488', '#737d88'];
const CITY = ['#fbfaf6', '#e6e1d6', '#5b7fa3', '#c7c9ca', '#d6a84a', '#6f9c9a', '#4d4f53', '#35445c', '#cf8a55', '#f3efe6', '#8aa0b4', '#d9d4c8'];
const YR = G + 0.03, YS = G + 0.042, YP = G + 0.02, YL = G + 0.018, YI = G + 0.027;   // Oberkanten: Fahrbahn, Gehweg, Pflaster, Rasen, Raseninsel
const dk = (geo, col, x = 0, y = 0, z = 0, ry = 0) => {const g = geo.index ? geo.toNonIndexed() : geo.clone(); if (ry) g.rotateY(ry); g.translate(x, y, z); DECO.push(paint(g, col));};
const bx = (w, h, d, col, x, y, z, ry = 0) => dk(new THREE.BoxGeometry(w, h, d), col, x, y + h / 2, z, ry);     // y = Unterkante
const rect = (x0, x1, z0, z1, y1, col) => bx(x1 - x0, y1 - G, z1 - z0, col, (x0 + x1) / 2, G, (z0 + z1) / 2);   // Fläche auf dem Karton
const loc = (x, z, ry, lx, lz) => [x + lx * Math.cos(ry) + lz * Math.sin(ry), z - lx * Math.sin(ry) + lz * Math.cos(ry)];
const tree = (x, z, r = 0.14, con = false, y = YL) => {TREES.push({x, y, z, r, con, th: 0.1 + RD() * 0.07, c: pick(TREEC)});};
const lamp = (x, z, ry = 0, y = YP) => {dk(new THREE.CylinderGeometry(0.008, 0.011, 0.4, 6), COL.iron, x, y + 0.2, z); const a = loc(x, z, ry, 0.035, 0), b = loc(x, z, ry, 0.06, 0);
  bx(0.1, 0.012, 0.028, COL.iron, a[0], y + 0.4, a[1], ry); bx(0.045, 0.008, 0.024, NIGHT ? HDR('#ffe2a0', 4.2) : '#fff6d8', b[0], y + 0.392, b[1], ry);};
const bench = (x, z, ry = 0, y = YP) => {bx(0.24, 0.014, 0.075, COL.wood, x, y + 0.045, z, ry); for (const s of [-1, 1]) {const p = loc(x, z, ry, s * 0.09, 0); bx(0.014, 0.045, 0.06, COL.iron, p[0], y, p[1], ry);}
  const q = loc(x, z, ry, 0, -0.034); bx(0.24, 0.05, 0.012, COL.wood, q[0], y + 0.065, q[1], ry);};
const rack = (x, z, ry = 0, y = YP) => {for (let i = -2; i <= 2; i++) {const p = loc(x, z, ry, i * 0.055, 0); bx(0.008, 0.065, 0.1, COL.iron, p[0], y, p[1], ry);}};
const hedge = (x0, x1, z0, z1, h = 0.12) => dk(rbox(x1 - x0, h, z1 - z0, 0.035), COL.hedge, (x0 + x1) / 2, G + h / 2, (z0 + z1) / 2);
const fountain = (x, z, r, y) => {dk(new THREE.CylinderGeometry(r, r * 1.05, 0.07, 40), COL.stone, x, y + 0.035, z); dk(new THREE.CylinderGeometry(r * 0.86, r * 0.86, 0.01, 40), COL.water, x, y + 0.07, z);
  dk(new THREE.CylinderGeometry(0.03, 0.045, 0.17, 12), COL.stone, x, y + 0.155, z); dk(new THREE.CylinderGeometry(0.075, 0.03, 0.02, 16), COL.stone, x, y + 0.25, z); dk(new THREE.SphereGeometry(0.03, 12, 8), COL.water, x, y + 0.27, z);};
const pond = (x, z, rx, rz, y = YL) => dk(new THREE.CylinderGeometry(1, 1, 0.008, 48).scale(rx, 1, rz), COL.water, x, y + 0.004, z);
const gable = prism.clone().rotateY(PI / 2), pult = sawG.clone().translate(-0.5, 0, 0), hip = (() => {const g = new THREE.ConeGeometry(Math.SQRT1_2, 1, 4).toNonIndexed(); g.computeVertexNormals(); g.rotateY(PI / 4); g.translate(0, 0.5, 0); return g;})();
function haus(x, z, ry, w, d, h, kind, wall, roof, y = G) {bx(w, h, d, wall, x, y, z, ry);   // kind: 0 Satteldach, 1 Flachdach, 2 Walmdach, 3 Pultdach
  if (kind === 1) {bx(w + 0.05, 0.03, d + 0.05, roof, x, y + h, z, ry); const a = loc(x, z, ry, w * 0.2, 0); bx(w * 0.25, 0.05, d * 0.35, COL.stone, a[0], y + h + 0.03, a[1], ry);}
  else dk([gable, null, hip, pult][kind].clone().scale(w + 0.06, kind === 3 ? h * 0.32 : 0.16 + d * 0.22, d + 0.06), roof, x, y + h, z, ry);
  const n = Math.max(1, Math.floor(w / 0.19)), rows = h > 0.4 ? 2 : 1;
  for (let r = 0; r < rows; r++) for (let i = 0; i < n; i++) for (const s of [-1, 1]) {const p = loc(x, z, ry, (i - (n - 1) / 2) * (w / n), s * (d / 2 + 0.001)); bx(0.07, 0.085, 0.01, NIGHT ? (RW() < 0.55 ? HDR('#ffc46b', 2.6) : '#3a4252') : '#8f9ba6', p[0], y + (rows === 2 ? 0.09 + r * (h - 0.26) : h * 0.42), p[1], ry);}}
// Bänder entlang eines geschlossenen Wegs (Fahrbahn, Gehwege): Oberseite und beide Kanten
function ribbon(pts, o0, o1, y0, y1) {const P = [], N = [], U = [], tri = (a, b, c, n) => {const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const f = (uy * vz - uz * vy) * n[0] + (uz * vx - ux * vz) * n[1] + (ux * vy - uy * vx) * n[2]; for (const p of f >= 0 ? [a, b, c] : [a, c, b]) {P.push(p[0], p[1], p[2]); N.push(n[0], n[1], n[2]); U.push(0, 0);}};
  const quad = (a, b, c, d, n) => {tri(a, b, c, n); tri(a, c, d, n);}, m = pts.length;
  for (let i = 0; i < m; i++) {const a = pts[i], b = pts[(i + 1) % m], A0 = [a.x + a.nx * o0, a.z + a.nz * o0], A1 = [a.x + a.nx * o1, a.z + a.nz * o1], B0 = [b.x + b.nx * o0, b.z + b.nz * o0], B1 = [b.x + b.nx * o1, b.z + b.nz * o1];
    quad([A0[0], y1, A0[1]], [A1[0], y1, A1[1]], [B1[0], y1, B1[1]], [B0[0], y1, B0[1]], [0, 1, 0]);
    quad([A1[0], y0, A1[1]], [B1[0], y0, B1[1]], [B1[0], y1, B1[1]], [A1[0], y1, A1[1]], [a.nx, 0, a.nz]); quad([A0[0], y0, A0[1]], [B0[0], y0, B0[1]], [B0[0], y1, B0[1]], [A0[0], y1, A0[1]], [-a.nx, 0, -a.nz]);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); return g;}
// Geschlossene Runde als abgerundetes Rechteck (Mittellinie); gefahren wird gegen den Uhrzeigersinn (Rechtsverkehr um die Insel). n zeigt nach außen.
function loopPath(cx, cz, hx, hz, r) {const pts = [];
  [[cx + hx - r, cz + hz - r], [cx + hx - r, cz - hz + r], [cx - hx + r, cz - hz + r], [cx - hx + r, cz + hz - r]].forEach(([ox, oz], k) => {for (let i = 0; i <= 14; i++) {const a = (k + i / 14) * PI / 2, p = {x: ox + Math.sin(a) * r, z: oz + Math.cos(a) * r, nx: Math.sin(a), nz: Math.cos(a)}, q = pts[pts.length - 1];
    if (!q || Math.hypot(q.x - p.x, q.z - p.z) > 1e-6) pts.push(p);}});
  if (Math.hypot(pts[0].x - pts[pts.length - 1].x, pts[0].z - pts[pts.length - 1].z) < 1e-6) pts.pop();
  const m = pts.length, S = [0]; for (let i = 0; i < m; i++) {const a = pts[i], b = pts[(i + 1) % m]; S.push(S[i] + Math.hypot(b.x - a.x, b.z - a.z));} const L = S[m];
  const at = s => {s = ((s % L) + L) % L; let i = 0; while (i < m - 1 && S[i + 1] < s) i++; const a = pts[i], b = pts[(i + 1) % m], u = (s - S[i]) / (S[i + 1] - S[i]); let nx = a.nx + (b.nx - a.nx) * u, nz = a.nz + (b.nz - a.nz) * u; const l = Math.hypot(nx, nz); nx /= l; nz /= l;
    return {x: a.x + (b.x - a.x) * u, z: a.z + (b.z - a.z) * u, nx, nz, yaw: Math.atan2(nz, -nx)};};
  const near = (x, z) => {let bs = 0, bd = 1e9; for (let i = 0; i < 800; i++) {const s = i / 800 * L, p = at(s), d = Math.hypot(p.x - x, p.z - z); if (d < bd) {bd = d; bs = s;}} return bs;};
  return {pts, L, at, near};}
function street(P, w, sw = 0.14) {dk(ribbon(P.pts, -w / 2, w / 2, G, YR), COL.asph); dk(ribbon(P.pts, w / 2, w / 2 + sw, G, YS), COL.pave); dk(ribbon(P.pts, -w / 2 - sw, -w / 2, G, YS), COL.pave);
  dk(slab(P.pts.map(p => [p.x - p.nx * (w / 2 + sw), p.z - p.nz * (w / 2 + sw)]), G, YI), COL.lawn);}   // Raseninsel in der Mitte
const zebra = (P, x, z, w) => {const p = P.at(P.near(x, z)); for (let k = -2; k <= 2; k++) bx(0.042, 0.004, 0.2, COL.white, p.x + p.nx * k * w / 5.4, YR - 0.001, p.z + p.nz * k * w / 5.4, p.yaw);};
// Fahrzeuge einer Runde fahren alle gleich schnell: die Abstände bleiben das ganze Video über gleich
const drive = (P, kinds, v, seed) => {const R = rng(seed), n = kinds.length; kinds.forEach((k, i) => VEH[k].push({P, s0: (i + (R() - 0.5) * 0.3) * P.L / n, v, y: YR, c: k === 'bus' ? pick(['#e3bd55', '#6f9c9a']) : k === 'truck' ? pick(['#fbfaf6', '#ece7dc']) : pick(CITY)}));};
const park = (x, z, yaw, y = YP, c = pick(CITY), k = 'car') => {VEH[k].push({fix: [x, y, z, yaw], c});};
const lot = (x0, n, z, yaw, y, fill) => {for (let i = 0; i < n; i++) {const x = x0 + i * 0.31; if (i) bx(0.012, 0.003, 0.5, COL.white, x - 0.155, y, z); if (RD() < fill) park(x, z, yaw === null ? (RD() < 0.5 ? 0 : PI) : yaw, y);}};

{ // ---------- Platte P: Gebäuderahmen um den Saal, Vorplatz mit Vorfahrt und Brunnen, Park hinter dem Haus ----------
  const X0 = -17.92, X1 = -9.08, ZB = -2.82, Rw = PRO + 0.112, HF = 0.78, sh = new THREE.Shape();
  sh.moveTo(X0, -PCZ); sh.lineTo(X0, -ZB); sh.lineTo(X1, -ZB); sh.lineTo(X1, -PCZ); sh.lineTo(PCX + Rw, -PCZ); sh.absarc(PCX, -PCZ, Rw, 0, PI, false); sh.closePath();
  for (const [h, y, c] of [[HF, G, '#eadfc8'], [0.018, G + HF, '#a9b3bc']]) {const g = new THREE.ExtrudeGeometry(sh, {depth: h, bevelEnabled: false, curveSegments: 72}); g.rotateX(-PI / 2); dk(g, c, 0, y, 0);}
  for (const s of [-1, 1]) {bx(0.5, 0.09, 0.34, '#dcd6ca', PCX + s * 3.85, G + HF + 0.018, -2.3); bx(0.22, 0.06, 0.22, '#c9d3da', PCX + s * 3.3, G + HF + 0.018, -2.55);}
  rect(X0, PCX - 1.35, PCZ, 5.92, YP, COL.plaza); rect(PCX + 1.35, X1, PCZ, 5.92, YP, COL.plaza); rect(PCX - 1.35, PCX + 1.35, PCZ + 1.195, 5.92, YP, COL.plaza);
  const P1 = loopPath(PCX, 4.6, 3.7, 0.8, 0.8); street(P1, 0.42);
  dk(new THREE.CylinderGeometry(0.42, 0.42, 0.034, 40), COL.plaza, PCX, G + 0.017, 4.6); fountain(PCX, 4.6, 0.27, G + 0.034);
  zebra(P1, PCX, 3.8, 0.42); zebra(P1, PCX, 5.4, 0.42); zebra(P1, PCX - 2.4, 3.8, 0.42); zebra(P1, PCX + 2.4, 3.8, 0.42);
  drive(P1, ['car', 'car', 'bus', 'car', 'car'], 0.85, 31);
  for (const s of [-1, 1]) {
    for (const o of [0.95, 1.65, 2.35, 3.05]) tree(PCX + s * o, 4.6, 0.15, false, YI); for (const o of [1.3, 2.7]) lamp(PCX + s * o, 4.6, s > 0 ? 0 : PI, YI);
    const xa = PCX + s * 3.2; rect(xa - 0.82, xa + 0.82, 2.84, 3.4, G + 0.024, COL.lot); lot(xa - 0.62, 5, 3.12, null, G + 0.024, 0.8);
    for (const o of [2.0, 2.8, 3.6]) {dk(new THREE.CylinderGeometry(0.11, 0.11, 0.03, 16), '#cfc6b4', PCX + s * o, YP + 0.015, 2.3); tree(PCX + s * o, 2.3, 0.15, false, YP + 0.03);}
    bench(PCX + s * 2.4, 2.75); lamp(PCX + s * 1.62, 3.22, s > 0 ? PI : 0); rack(PCX + s * 1.0, 3.12); lamp(PCX + s * 4.2, 2.6, s > 0 ? PI : 0);
    for (const o of [0.9, 2.7]) lamp(PCX + s * o, 5.7, PI / 2, YS);
    tree(PCX + s * 4.1, 5.62, 0.15, false, YP); tree(PCX + s * 4.15, 3.78, 0.13, false, YP);
    for (let k = 0; k < 5; k++) for (const dz of [-0.4, 0.4]) tree(PCX + s * (1.05 + 0.75 * k), -4.4 + dz, 0.15 + RD() * 0.02);
    for (const o of [1.42, 2.92]) lamp(PCX + s * o, -4.62, PI / 2, YL); for (const o of [2.17, 3.67]) bench(PCX + s * o, -4.2, 0, YL);
    hedge(PCX + s * 2.4 - 1.8, PCX + s * 2.4 + 1.8, -3.16, -3.02); tree(PCX + s * 4.15, -5.6, 0.13, true); tree(PCX + s * 3.7, -5.72, 0.11, true);}
  rect(X0, X1, -5.9, -2.8, YL, COL.lawn); rect(X0 + 0.2, X1 - 0.2, -4.51, -4.29, G + 0.024, COL.pave); rect(PCX - 0.11, PCX + 0.11, -4.29, -2.82, G + 0.024, COL.pave);
  dk(new THREE.CylinderGeometry(0.6, 0.6, 0.03, 48), COL.plaza, PCX, G + 0.015, -4.4); dk(new THREE.CylinderGeometry(0.2, 0.22, 0.07, 24), COL.stone, PCX, G + 0.065, -4.4); tree(PCX, -4.4, 0.2, false, G + 0.1);
  pond(PCX - 2.3, -5.36, 0.8, 0.3);
  {const x = PCX + 2.3, z = -5.38, y = YL; bx(1.3, 0.006, 0.62, '#d9a57c', x, y, z); for (const s of [-1, 1]) {bx(1.2, 0.003, 0.012, COL.white, x, y + 0.006, z + s * 0.26); bx(0.012, 0.003, 0.532, COL.white, x + s * 0.6, y + 0.006, z);} bx(0.012, 0.003, 0.508, COL.white, x, y + 0.006, z);}
}
{ // ---------- Platte R1 links: Straße vor „Grundgesetz“ und „Menschenwürde“, Parkplatz und Wohnstraße dahinter ----------
  rect(9.02, 14.4, 0, 4.3, YP, COL.plaza); rect(9.02, 14.4, 4.3, 5.9, YL, COL.lawn); rect(9.02, 14.4, -2.6, 0, G + 0.022, COL.lot); rect(9.02, 14.4, -5.9, -2.6, YL, COL.lawn);
  const PA = loopPath(11.71, 3.425, 2.33, 0.475, 0.475); street(PA, 0.4, 0.12);
  for (let k = 0; k < 5; k++) tree(11.71 + (k - 2) * 0.82, 3.425, 0.125, false, YI); for (const o of [-1.23, -0.41, 0.41, 1.23]) lamp(11.71 + o, 3.425, PI / 2, YI);
  zebra(PA, 10.25, 2.95, 0.4); zebra(PA, 12.95, 2.95, 0.4); zebra(PA, 11.71, 3.9, 0.4);
  drive(PA, ['car', 'car', 'car', 'car'], 0.8, 32);
  bench(9.45, 2.3); bench(11.71, 2.3); bench(14.05, 2.3); rack(11.4, 2.05); for (const x of [9.15, 11.1, 14.25]) lamp(x, 2.55, -PI / 2);
  lot(9.75, 15, -0.6, 0, G + 0.022, 0.62); lot(9.75, 15, -2.0, PI, G + 0.022, 0.62);
  tree(9.3, -1.3, 0.14, false, G + 0.022); tree(14.15, -1.3, 0.14, false, G + 0.022); for (const x of [10.9, 12.55]) lamp(x, -1.3, 0, G + 0.022); hedge(9.2, 14.3, -2.72, -2.6, 0.1);
  const PB = loopPath(11.71, -4.1, 2.25, 0.75, 0.6); street(PB, 0.4, 0.12); zebra(PB, 11.71, -3.35, 0.4); zebra(PB, 11.71, -4.85, 0.4); drive(PB, ['car', 'car', 'car'], 0.75, 33);
  for (let k = 0; k < 4; k++) haus(10.35 + 0.95 * k, -4.1, 0, 0.5 + RD() * 0.12, 0.42, 0.3 + RD() * 0.14, [0, 2, 3, 1][k], WALLS[(k * 2 + 1) % 5], ROOFS[(k * 5 + 3) % 6], YI);
  for (let k = 0; k < 5; k++) {const x = 9.8 + 1.02 * k; haus(x, -5.52, 0, 0.52 + RD() * 0.14, 0.4, 0.3 + RD() * 0.16, [2, 0, 1, 0, 3][k], WALLS[(k * 3) % 5], ROOFS[(k * 2) % 6], YL); if (k < 4) tree(x + 0.51, -5.5, 0.11, k % 3 === 1);}
  for (const x of [10.5, 12.9]) lamp(x, -3.07, PI / 2, YS);
}
{ // ---------- Platte R1 Mitte: Bundesrat als gefasster Platz mit Hecken, davor ein Teich ----------
  rect(14.65, 20.8, -3.62, 2.2, YP, COL.plaza); rect(14.4, 20.96, -5.9, -3.88, YL, COL.lawn); rect(14.4, 20.96, 2.2, 5.9, YL, COL.lawn);
  hedge(14.65, 20.8, -3.85, -3.71); hedge(14.44, 14.58, -3.85, 2.2); hedge(20.84, 20.96, -3.85, 2.2);
  for (let k = 0; k < 7; k++) tree(15.0 + 0.9 * k, -4.25, 0.13);
  rect(16.3, 19.1, 2.2, 2.42, G + 0.03, COL.stone); pond(17.7, 4.6, 1.25, 0.42);
  bench(16.0, 1.9); bench(19.4, 1.9); for (const [x, z] of [[14.8, 1.9], [20.65, 1.9], [14.8, -3.45], [20.65, -3.45]]) lamp(x, z, x < 17.7 ? 0 : PI);
  for (const [x, z] of [[15.1, 5.3], [16.0, 5.5], [19.4, 5.5], [20.3, 5.3]]) tree(x, z, 0.15);
}
{ // ---------- Platte R1 rechts: Vorplatz mit Brunnen vor „Abschiebungen“, dahinter eine kleine Siedlung ----------
  rect(20.96, 24.65, -0.4, 4.3, YP, COL.plaza); rect(20.96, 24.65, 4.3, 5.9, YL, COL.lawn); rect(20.96, 24.65, -5.9, -0.4, YL, COL.lawn);
  fountain(22.45, 3.3, 0.26, YP); for (const s of [-1, 1]) {bench(22.45 + s * 0.75, 3.3, PI / 2); tree(22.45 + s * 1.55, 3.3, 0.15, false, YP); lamp(22.45 + s * 1.15, 2.45, s > 0 ? PI : 0);}
  for (let k = 0; k < 4; k++) tree(21.4 + 0.7 * k, 5.2, 0.14);
  for (let k = 0; k < 3; k++) haus(21.55 + 1.2 * k, -2.0, 0, 0.62, 0.48, 0.34 + RD() * 0.12, [0, 2, 3][k], WALLS[(k * 2 + 2) % 6], ROOFS[(k * 3 + 1) % 6], YL);
  for (let k = 0; k < 3; k++) haus(21.55 + 1.2 * k, -3.6, 0, 0.6, 0.46, 0.3 + RD() * 0.12, [2, 1, 0][k], WALLS[(k * 3 + 1) % 6], ROOFS[(k * 2 + 4) % 6], YL);
  for (const [x, z] of [[21.2, -5.0], [22.1, -5.2], [23.0, -4.9], [23.9, -5.25], [24.35, -1.2], [21.2, -1.2]]) tree(x, z, 0.14, x > 23.5);
}
{ // ---------- Platte R2: Platz vor „Rundfunkbeitrag“ und dem Kraftwerk im Rückbau, Parkdeck dahinter, Park mit Teich, Platz um Karte und Landtag ----------
  rect(25.85, 29.9, -5.9, -3.35, YL, COL.lawn); rect(25.85, 29.95, -3.35, 2.5, YP, COL.plaza); rect(25.85, 35.72, 2.5, 5.92, YP, COL.plaza); rect(29.95, 35.72, -5.75, 2.5, YP, COL.plaza);
  {const cx = 27.0, cz = -2.68, y = YP; for (let i = 0; i < 6; i++) for (const s of [-1, 1]) bx(0.04, 0.2, 0.04, COL.stone, cx - 0.8 + i * 0.32, y, cz + s * 0.33);   // Parkdeck: Stützen, Deck, Brüstung, Rampe
    bx(1.74, 0.03, 0.76, '#d9d2c5', cx, y + 0.2, cz); for (const s of [-1, 1]) bx(1.74, 0.06, 0.02, COL.stone, cx, y + 0.23, cz + s * 0.37); bx(0.02, 0.06, 0.72, COL.stone, cx - 0.86, y + 0.23, cz);
    for (let i = 0; i < 5; i++) if (RD() < 0.8) park(cx - 0.62 + i * 0.32, cz, RD() < 0.5 ? 0 : PI, y); for (let i = 0; i < 4; i++) if (RD() < 0.8) park(cx - 0.6 + i * 0.36, cz, RD() < 0.5 ? 0 : PI, y + 0.23);
    const rg = new THREE.BoxGeometry(0.64, 0.02, 0.3); rg.rotateZ(-0.36); dk(rg, '#d9d2c5', cx + 1.16, y + 0.113, cz);}
  haus(29.3, -2.72, 0, 1.0, 0.55, 0.36, 1, WALLS[1], ROOFS[4], YP);
  rect(25.95, 30.3, 2.95, 5.8, YI, COL.lawn); pond(28.1, 4.45, 1.3, 0.45, YI);
  for (const [x, z] of [[26.25, 3.3], [30.0, 3.3], [26.3, 5.4], [27.2, 5.6], [29.0, 5.6], [29.95, 5.35]]) tree(x, z, 0.15, false, YI);
  hedge(26.3, 27.5, 2.56, 2.68, 0.09); hedge(28.3, 29.5, 2.56, 2.68, 0.09); bench(27.9, 2.62); for (const x of [26.5, 29.3]) lamp(x, 2.84, -PI / 2);
  for (let k = 0; k < 9; k++) {if (k < 6) tree(30.2, -5.3 + k * 0.8, 0.11, false, YP); else tree(26.3, 3.85 + (k - 6) * 0.53, 0.13, false, YI);}   // die letzten drei standen direkt am Absperrband des Kraftwerks: jetzt am Rand der Wiese
  fountain(30.78, 3.55, 0.22, YP); bench(30.72, 2.8, PI / 2); bench(30.72, 4.35, PI / 2); lamp(30.6, 1.95, 0); lamp(35.55, 1.95, PI);
  for (const x of [32.0, 34.0]) lamp(x, 5.65, PI / 2); for (const [x, z] of [[35.2, 3.0], [35.25, 5.1], [31.0, 5.4]]) tree(x, z, 0.14, false, YP);
}
{const tm = std('#ffffff', {roughness: 0.95}), rd = TREES.filter(t => !t.con), cn = TREES.filter(t => t.con), cg = new THREE.ConeGeometry(1, 1, 14); cg.translate(0, 0.5, 0);
  inst(scene, new THREE.IcosahedronGeometry(1, 3), tm, rd.map(t => ({p: [t.x, t.y + t.th + t.r * 0.82, t.z], s: [t.r, t.r * 0.95, t.r], c: t.c})));
  inst(scene, cg, tm, cn.map(t => ({p: [t.x, t.y + t.th * 0.6, t.z], s: [t.r * 0.72, t.r * 3.3, t.r * 0.72], c: t.c})));
  inst(scene, new THREE.CylinderGeometry(0.014, 0.018, 1, 6), std('#b7a585', {roughness: 0.8}), TREES.map(t => ({p: [t.x, t.y + t.th / 2, t.z], s: [1, t.th + 0.04, 1]})));
  add(scene, merge(DECO), GLOW(std('#ffffff', {vertexColors: true, roughness: 0.86})));}
const cityI = {car: mk(carGeo, VEH.car), bus: mk(busGeo, VEH.bus), truck: mk(truckGeo, VEH.truck)};
function driveCity(t) {for (const k in VEH) {const I = cityI[k]; VEH[k].forEach((c, i) => {if (c.P) {const p = c.P.at(c.s0 + c.v * t); dum.position.set(p.x, c.y, p.z); dum.rotation.set(0, p.yaw, 0);} else {dum.position.set(c.fix[0], c.fix[1], c.fix[2]); dum.rotation.set(0, c.fix[3], 0);}
    dum.scale.setScalar(1); dum.updateMatrix(); I[0].setMatrixAt(i, dum.matrix); I[1].setMatrixAt(i, dum.matrix);}); I[0].instanceMatrix.needsUpdate = true; I[1].instanceMatrix.needsUpdate = true;}}

DROP.push(...scene.children.slice(D4));
// ---------- Zählungen nachrechnen (bricht ab, wenn eine nicht stimmt) ----------
const COUNTS = {sitze: SEATS.length, afd: 200, rechts_der_schnur: SEATS.filter(s => s.ang > PI / 2).length, bundesrat: BRP.length, laendergruppen: TRAYS.length, st: BRP.filter(p => p.gr).length,
  eu: EUN, karte: LANDM.length, landtag: LSEATS.length, landtag_afd: 39, landtag_bsw: 4, mehrheit: LSEATS.filter(s => s.ang > LCB).length};
if (COUNTS.sitze !== 630 || COUNTS.rechts_der_schnur !== 316 || COUNTS.bundesrat !== 69 || COUNTS.laendergruppen !== 16 || COUNTS.st !== 4 || COUNTS.eu !== 27 || COUNTS.karte !== 16 || COUNTS.landtag !== 83 || COUNTS.mehrheit !== 42) throw new Error('Zählung stimmt nicht: ' + JSON.stringify(COUNTS));

// ---------- Licht: der Schattenbereich folgt der Kamera (auf Texel gerastet, damit Schattenkanten nicht wandern) ----------
const HEMI = DARK ? new THREE.HemisphereLight('#4a5a8c', '#0d0b10', 0.55) : new THREE.HemisphereLight('#f4f6ff', '#cfc4b0', 0.5), HEMI0 = HEMI.intensity; scene.add(HEMI);
const key = new THREE.DirectionalLight(DARK ? '#fff1dc' : '#fff0db', DARK ? 2.6 : 3.4); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 3.5; scene.add(key, key.target);
const fill = DARK ? new THREE.DirectionalLight('#7f9cff', 1.1) : new THREE.DirectionalLight('#e6eeff', 0.35); if (DARK) fill.position.set(10, 9, -16); else fill.position.set(9, 6, 6); scene.add(fill);   // dunkel: kühles Gegenlicht von hinten rechts wie im Einstieg
const LDIR = V3(-11, 17, 8.5).normalize(), LR = V3().crossVectors(V3(0, 1, 0), LDIR).normalize(), LU = V3().crossVectors(LDIR, LR).normalize();
function aimLight(c, S) {const tx = 2 * S / 4096, a = c.dot(LR), b = c.dot(LU), p = c.clone().addScaledVector(LR, Math.round(a / tx) * tx - a).addScaledVector(LU, Math.round(b / tx) * tx - b);
  key.target.position.copy(p); key.position.copy(p).addScaledVector(LDIR, 70); const sc = key.shadow.camera; sc.left = -S; sc.right = S; sc.top = S; sc.bottom = -S; sc.near = 5; sc.far = 150; sc.updateProjectionMatrix(); key.target.updateMatrixWorld(); key.updateMatrixWorld();}

// ---------- Kamera: eine durchgehende Fahrt ohne Schnitt (Stützpunkte: Zeit, Ziel, Azimut, Höhenwinkel, Abstand, Blende, Bildwinkel) ----------
// Bis 8,4 s läuft genau die Fahrt des Einstiegs weiter, maßstäblich über den Plenarsaal gelegt (Sitzhalbkreis außen 1,301 → 4,05).
// So passt das Bild während der Überblendung 6,7–7,2 s Sitz für Sitz; danach übernimmt die eigene Fahrt.
const K = (t, x, y, z, az, el, d, ap, fov = 26) => ({t, x, y, z, az, el, ld: Math.log(d), la: Math.log(ap), fov}), CUT = k => {k.cut = true; return k;};
const HOOK = hook || {R0: 0.417, outer: 0.417 + 13 * 0.068, keys: [{t: 3.8, tg: V3(0, 0.04, -0.3), az: 0, el: 60, d: 6.5, fov: 42, ap: 0.0008}, {t: 5.65, tg: V3(0, 0.05, -0.36), az: 0, el: 53, d: 7.2, fov: 42, ap: 0.0008},
  {t: 7.5, tg: V3(0, 0.05, -0.42), az: 0, el: 46, d: 7.7, fov: 42, ap: 0.0009}, {t: 8.4, tg: V3(0, 0.05, -0.45), az: 0, el: 43, d: 7.95, fov: 42, ap: 0.0009}]};
const HSC = (PR0 + PDR * (PROWS - 1)) / HOOK.outer;
const TOT = (Q.get('tot') || '8,0,2,-78,50,86,26').split(',').map(Number);   // Totale: Ziel x,y,z, az, el, d, fov
const HK = HOOK.keys.filter(k => k.t > 3).map(k => K(k.t, PCX + HSC * k.tg.x, G + HSC * k.tg.y, PCZ + HSC * (k.tg.z - HOOK.R0), k.az, k.el, k.d * HSC, k.ap / HSC, k.fov));
// Eine durchgehende Fahrt in eine Richtung (Prüfung 21.12.2026): kein Hin und Zurück, an den Stationen bremst die Kamera nur ab und driftet weiter
const KEYS_STUDIO = [...HK,                                                                                                                 // 1 Plenarsaal, frontal und symmetrisch, ganz im Bild
  K(11.0, -13.5, 0.35, -1.05, 0, 40, 25.0, 0.0004, 42), K(14.4, -13.47, 0.4, -1.2, 0.6, 38.5, 24.4, 0.0005, 42),                              //   28 %, 200 von 630
  K(17.1, -13.42, 0.45, -1.35, 1.3, 38, 23.5, 0.0005, 42), K(19.6, -13.35, 0.42, -1.3, 2.6, 39.5, 23.1, 0.0005, 42),                          //   316: Schnur im Mittelgang, Lücke
  K(22.2, -13.2, 0.38, -1.2, 5.5, 41, 23.2, 0.0004, 42), K(23.9, -12.9, 0.42, -1.0, 7.5, 40.5, 22.6, 0.0004, 42),                             //   „lehnen ab“, „es klappt“: kreist nur nach rechts
  K(26.4, -7.8, 1.15, 2.7, -10, 27, 14.8, 0.0008, 28), K(27.9, -7.4, 1.15, 2.62, -8.5, 27.5, 14.3, 0.0008, 28),                               // 2 Programm (Sprechreihenfolge, nach rechts): Asyl
  K(30.0, -3.1, 1.3, -0.65, -6, 30, 20.5, 0.0006, 28), K(31.0, -2.0, 1.3, -0.7, -5, 30.5, 21.5, 0.0006, 28),                                 //   Atomkraft wächst
  K(32.4, 0.6, 1.25, -0.6, -1, 32, 21.5, 0.0006, 28),                                                                                         //   Sanktionen
  K(34.0, 4.3, 1.05, 0.0, 11, 35, 17.8, 0.0007, 28), K(35.8, 4.55, 1.05, 0.05, 13, 35.5, 17.1, 0.0007, 28),                                   //   EU, Bund europäischer Nationen
  K(37.7, 2.3, 0.85, 2.9, 0, 47, 24.5, 0.0005, 28),                                                                                           // 3 zurück und hoch: Ring oben, Betrieb wächst unten
  K(39.4, 0.6, 0.9, 5.7, -2, 51, 17.9, 0.0008, 28), K(43.0, 0.65, 0.9, 5.6, -1.5, 50.5, 17.0, 0.0009, 28),                                    //   Waffenlieferungen: Lkw rollt, Schranke schließt
  K(45.4, 2.95, 0.75, -0.3, -8, 44, 24.4, 0.0007, 28), K(49.2, 3.05, 0.75, -0.3, -6.5, 43.5, 23.8, 0.0007, 28),                                 //   über den Betrieb nach vorn: Ring der 27, Nein, Sanktionen in einem Bild
  K(53.2, 11.55, 2.0, 1.8, -2.5, 26, 22.6, 0.0005), K(57.4, 11.85, 2.0, 1.8, -2, 26.5, 23.4, 0.0005),                                           // 4 blockiert: Grundgesetz, Menschenwürde
  K(59.5, 17.55, 0.1, -0.95, 0, 43, 27.3, 0.0006), K(61.6, 17.95, 0.1, -0.95, 0, 43.5, 26.6, 0.0006),                                        //   Bundesrat, mittig mit Rand
  K(63.8, 24.35, 1.6, 1.8, 0, 31, 25.2, 0.0005), K(65.1, 24.75, 1.6, 1.8, 0.5, 31.5, 24.4, 0.0005),                                          //   Sache der Länder
  K(66.7, 29.2, 0.75, 1.1, -4, 31, 14.4, 0.0010), K(68.0, 29.3, 0.75, 1.1, -3.5, 31.5, 13.9, 0.0010),                                        //   Atomkraft im Rückbau, mittig
  K(69.5, 33.4, 0.2, -1.4, -2, 50, 25.5, 0.0006), K(70.4, 33.35, 0.2, -1.25, -1.5, 50.5, 25.0, 0.0006),                                      // 5 Sachsen-Anhalt
  K(72.2, 33.0, 0.25, 3.0, 0, 59, 17.3, 0.0007), K(75.0, 33.0, 0.2, 3.3, 0, 60, 16.2, 0.0008),                                               //   erst kippen, dann wächst der Landtag: 39 von 83, Schnur bei 42
  K(77.0, 33.6, 0.45, -2.1, 0, 55, 14.0, 0.0008), K(80.0, 33.6, 0.45, -2.25, 0, 55.5, 13.3, 0.0008),                                        //   Stelle für Remigration: Nahaufnahme Sachsen-Anhalt (der Landtag bleibt unten aus dem Bild)
  K(82.0, 33.0, 0.2, 3.4, 0, 60, 16.0, 0.0008), K(83.4, 33.0, 0.2, 3.45, 0, 60.5, 15.6, 0.0008),                                            //   AfD und BSW: 43
  // 6 Schluss: ruhiger Kran hoch und zurück über Sachsen-Anhalt (statt Rückflug zur Totale, Prüfung 21.12.2026)
  K(87.8, 31.9, 0.3, 0.95, -6, 54, 34, 0.0003), K(91.44, 31.8, 0.3, 0.85, -7.5, 54.5, 35.6, 0.0003)];
// Fahrt über das Modellland (Standard): Plenarsaal wie oben, dann die Landschaftsplatte mit Autobahn, Kraftwerk, Bahnhof und EU-Ring, die blockierten Vorhaben, Sachsen-Anhalt, am Ende die Totale
const KEYS_LAND = [...HK,
  // Regeln (Prüfung 21.12.2026): im Halt läuft die Kamera in Ankunftsrichtung langsam weiter (nicht dagegen), Halte ohne seitliche Drift, nach jeder Pointe mindestens 0,7 s Ruhe
  K(10.2, -13.5, 0.35, -1.05, 0, 40.5, 25.0, 0.0004, 42),                                                                                    // 1 Plenarsaal: Totale, 28 %
  K(12.7, -11.45, 0.5, -0.3, 10.5, 34, 13.2, 0.0011, 42), K(16.0, -11.3, 0.5, -0.22, 12.5, 33, 12.4, 0.0011, 42),                            //   nah an den blauen Block: Welle bei „200 von 630“
  K(17.3, -13.2, 0.55, -0.95, 10.5, 29, 9.6, 0.0018, 42), K(19.4, -13.3, 0.55, -1.0, 9, 27.5, 9.0, 0.0018, 42),                              //   Detail mit geringer Tiefenschärfe: Gang öffnet sich, Schnur bei 316, Lücke leuchtet
  K(20.9, -13.5, 0.42, -1.2, 1.5, 39.5, 25.0, 0.0005, 42),                                                                                   //   zurück in die Totale, mittig: „lehnen ab“
  K(22.4, -13.5, 0.4, -1.2, 0.8, 40.3, 25.2, 0.0004, 42), K(24.3, -13.5, 0.4, -1.2, 0, 41, 25.5, 0.0004, 42),                                //   „es klappt“: die Lücke füllt sich, dann erst Abfahrt
  K(26.2, -1.75, 1.45, 3.2, -12, 26.5, 21.0, 0.0008, 28), K(28.4, -1.5, 1.45, 3.4, -14, 26, 20.5, 0.0008, 28),                                // 2 Programm: Asyl an der Autobahn
  K(30.0, -3.95, 1.4, -0.9, -6, 29, 23.8, 0.0005, 28), K(32.0, -4.0, 1.4, -1.0, -6, 29.3, 23.8, 0.0005, 28),                                    //   zurück und hoch: Atomkraft wächst, Sanktionen am Bahnhof (Kraftwerk in der Bildmitte)
  K(33.7, 4.15, 1.3, 0.2, -18.5, 29, 22.5, 0.0006, 28), K(35.9, 4.22, 1.3, 0.25, -20, 29.5, 21.7, 0.0006, 28),                                //   EU, Bund europäischer Nationen (Ring mittig)
  K(38.0, 3.5, 1.3, 2.0, 6, 30, 21.6, 0.0007, 28), K(39.8, 3.45, 1.3, 2.05, 7, 30, 21.0, 0.0007, 28),                                         // 3 ginge sofort: Betrieb wächst, Waffenlieferungen
  K(41.3, 3.2, 1.85, 2.65, -10.5, 25.5, 13.1, 0.0012, 28), K(43.6, 3.15, 1.85, 2.7, -12, 25, 12.6, 0.0012, 28),                               //   nah ans Werkstor: Lkw rollt an, Schranke zu, „Stopp“, Haken
  K(45.0, 4.29, 0.75, -0.04, 14, 45, 17.4, 0.0008, 28), K(49.4, 4.29, 0.75, -0.04, 17.5, 45.5, 17.8, 0.0008, 28),                             //   Ring der 27 (mittig): alle golden, Nein aus Berlin, die übrigen erlöschen reihum
  K(52.1, 11.55, 2.0, 1.8, -2, 26.5, 22.6, 0.0005), K(57.9, 11.55, 2.0, 1.8, -2.4, 26, 23.3, 0.0005),                                         // 4 blockiert: eine weiche Fahrt zu Grundgesetz und Menschenwürde (kein Abstecher zum Bahnhof mehr)
  K(59.7, 17.72, 0.1, -0.95, 0, 43, 27.0, 0.0006), K(61.9, 17.72, 0.1, -0.95, 0, 43.4, 27.4, 0.0006),                                         //   Bundesrat, mittig
  K(63.6, 24.6, 1.6, 1.8, 0, 28, 30.2, 0.0005), K(65.5, 24.6, 1.6, 1.8, 0, 28.4, 30.6, 0.0005),                                               //   Sache der Länder: Abschiebungen, Rundfunkbeitrag
  K(67.0, 29.2, 0.8, 1.1, -4, 31, 11.0, 0.0013), K(68.3, 29.25, 0.8, 1.1, -4.5, 31.4, 10.7, 0.0013),                                        //   Atomkraft im Rückbau
  K(69.7, 33.0, 0.2, -1.4, 0, 50, 25.5, 0.0006), K(71.2, 33.0, 0.2, -1.35, 0, 50.4, 25.2, 0.0006),                                            // 5 Sachsen-Anhalt: Karte frontal und mittig
  K(72.6, 33.0, 0.25, 3.05, 0, 59, 17.2, 0.0007), K(75.9, 33.0, 0.22, 3.2, 0, 60, 16.6, 0.0008),                                              //   Landtag: 39 von 83, Schnur bei 42 in Ruhe
  K(77.4, 34.45, 0.95, 2.3, -5, 43, 6.8, 0.0022), K(79.5, 34.5, 0.95, 2.3, -6.5, 42, 6.5, 0.0022),                                              //   Detail: Stelle für Remigration neben dem Landtag
  K(81.0, 33.0, 0.22, 3.25, 0, 60, 16.4, 0.0008), K(83.5, 33.0, 0.2, 3.3, 0, 60.4, 16.8, 0.0008),                                             //   zurück auf den Landtag: AfD und BSW, 43
  K(86.6, 3.8, 1.6, 0.5, -68, 33, 139, 0.00002), K(91.44, 3.8, 1.6, 0.5, -67.3, 33.3, 136.2, 0.00002)];                                       // 6 Totale: das ganze Modell bei Nacht
const KEYS = STUDIO ? KEYS_STUDIO : KEYS_LAND;
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
const SHOTS = []; for (const k of KEYS) {if (!SHOTS.length || k.cut) SHOTS.push({t0: k.t, ks: []}); SHOTS[SHOTS.length - 1].ks.push(k);}
for (const S of SHOTS) {S.T = S.ks.map(k => k.t); S.ch = {}; for (const c of ['x', 'y', 'z', 'az', 'el', 'ld', 'la', 'fov']) S.ch[c] = S.ks.map(k => k[c]);}
let CAMO = Q.get('cam') ? Q.get('cam').split(',').map(Number) : null;   // Prüfansicht: ?cam=x,y,z,az,el,d,fov
// Glättung: gleitendes Mittel (Hann-Fenster ±SMW) über die Schlüsselbild-Kurve. Fahrten laufen damit weich an und aus, statt einzurasten (Prüfung 21.12.2026).
// Im Einstieg bleibt die Kurve unverändert, damit die Überblendung Sitz für Sitz deckungsgleich bleibt.
const SMW = 0.34;
function chan(S, c, t) {const w = SMW * smooth(seg(t, 8.6, 9.8)); if (w < 1e-3) return mono(S.T, S.ch[c], t); let a = 0, n = 0;
  for (let i = -4; i <= 4; i++) {const k = 0.5 + 0.5 * Math.cos(PI * i / 5); a += k * mono(S.T, S.ch[c], t + w * i / 4); n += k;} return a / n;}
function camAt(t) {let S = SHOTS[0]; for (let i = 1; i < SHOTS.length; i++) if (t >= SHOTS[i].t0 - 1e-4) S = SHOTS[i];
  const f = CAMO ? c => ({x: CAMO[0], y: CAMO[1], z: CAMO[2], az: CAMO[3], el: CAMO[4], ld: Math.log(CAMO[5]), la: Math.log(0.0001), fov: CAMO[6]})[c] : c => chan(S, c, t), tg = V3(f('x'), f('y'), f('z')), A = f('az') * PI / 180, El = f('el') * PI / 180, d = Math.exp(f('ld'));
  cam.position.copy(tg).add(V3(Math.cos(El) * Math.sin(A), Math.sin(El), Math.cos(El) * Math.cos(A)).multiplyScalar(d)); cam.fov = f('fov');
  cam.near = clamp(d * 0.25, 1.5, 30); cam.far = 1500; cam.updateProjectionMatrix(); cam.lookAt(tg); cam.updateMatrixWorld(); return {tg, d, ap: Math.exp(f('la'))};}

// ---------- Dunkles Studio wie im Einstieg ----------
// Hintergrund und Nebel aus dem Einstieg; der Boden ist ein dunkler, leicht glänzender Saalboden mit einer helleren Insel unter jedem Exponat.
// Die Insel unter dem Plenarsaal ist genau die Bodenscheibe des Einstiegs (maßstäblich), damit die Überblendung nahtlos bleibt.
const NODEPTH = [];
if (DARK) {
  for (const o of STUDIO ? DROP : BGO) scene.remove(o);
  scene.background = tex(16, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h);
    [[0, '#05070f'], [0.35, '#0a1028'], [0.62, '#16204a'], [0.8, '#263266'], [1, '#121a3a']].forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  scene.fog = new THREE.Fog('#0b1126', 20, 50); scene.environmentIntensity = 0.12;
  if (STUDIO) {const FX0 = -36, FX1 = 52, FZ0 = -22, FZ1 = 22, PXU = 44, pc = (x, z) => [(x - FX0) * PXU, (z - FZ0) * PXU];
  const isl = [[PCX, PCZ + HSC * (-0.25 - HOOK.R0), 4.2 * HSC]];   // Plenarsaal: Bodenscheibe des Einstiegs
  const pos = o => {const v = new THREE.Vector3(); o.getWorldPosition(v); return v;};
  for (const [o, r] of [[ASYL.g, 3.2], [AKWS.g, 3.0], [SANKT.g, 2.6], [BEN.g, 2.4], [WAFFS.g, 2.6]]) {const v = pos(o); isl.push([v.x, v.z, r]);}
  isl.push([(PLANT.x0 + PLANT.x1) / 2, (PLANT.z0 + PLANT.z1) / 2, 3.6], [EUP[0], EUP[1], 3.4]);
  {const v = pos(BOOM); isl.push([v.x, v.z, 2.6]);}
  for (const b of BLD) isl.push([b.x, b.z ?? BZ0, 2.9]);
  isl.push([BRX, BRZ, 4.6], [MX, MZ, 5.2], [LCX, LCZ - 0.4, 3.4]);
  const ft = tex((FX1 - FX0) * PXU, (FZ1 - FZ0) * PXU, (g, w, h) => {g.fillStyle = '#0b0f19'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'lighten';
    for (const [x, z, r] of isl) {const [u, v] = pc(x, z), R = r * PXU, gr = g.createRadialGradient(u, v, 0, u, v, R);
      gr.addColorStop(0, '#2a3146'); gr.addColorStop(0.45, '#1b2132'); gr.addColorStop(0.97, '#0d111c'); gr.addColorStop(1, '#0b0f19'); g.fillStyle = gr; g.beginPath(); g.arc(u, v, R, 0, PI * 2); g.fill();}
    g.globalCompositeOperation = 'source-over';
    const id = g.getImageData(0, 0, w, h), d = id.data, R = rng(77); for (let i = 0; i < d.length; i += 4) {const n = (R() - 0.5) * 2.2; d[i] += n; d[i + 1] += n; d[i + 2] += n;} g.putImageData(id, 0, 0);});   // feines Rauschen gegen Stufen im Verlauf
  const fl = add(scene, new THREE.PlaneGeometry(FX1 - FX0, FZ1 - FZ0), std('#ffffff', {map: ft, roughness: 0.62, metalness: 0.06}), (FX0 + FX1) / 2, G, (FZ0 + FZ1) / 2, false); fl.rotation.x = -PI / 2;
  // Außenfläche deutlich tiefer, ohne Tiefe und zuerst gezeichnet: lag sie nur 4 mm unter dem Boden, gewann sie in einzelnen Bildern den Tiefentest (Flackern, 20.12.2026)
  const fo = add(scene, new THREE.PlaneGeometry(3000, 3000), std('#0b0f19', {roughness: 0.9, depthWrite: false}), (FX0 + FX1) / 2, G - 0.2, 0, false); fo.rotation.x = -PI / 2; fo.renderOrder = -10;
  for (const o of [fl, fo]) o.material.userData.keep = true;
  } else {
    // ---------- Nachtlook für das Modellland: Boden, Lichtkante unter den Platten, Landschaft in gedämpftem Nachtblau ----------
    // Farbabbildung: Helligkeit gestaucht auf einen nachtblauen Verlauf, vom Farbton bleibt ein kleiner Rest (Wiesen, Dächer, Wasser bleiben unterscheidbar)
    const NL = +(Q.get('nl') || 1.9), NLO = [0.040, 0.058, 0.110], NHI = [0.040 + 0.215 * NL, 0.058 + 0.245 * NL, 0.110 + 0.300 * NL], NCH = +(Q.get('nch') || 0.5);
    const nmap = (r, g, b) => {const y = 0.2126 * r + 0.7152 * g + 0.0722 * b, u = Math.pow(clamp(y), 1.3), k = NCH * (0.35 + 0.65 * u);
      return [clamp(NLO[0] + (NHI[0] - NLO[0]) * u + (r - y) * k), clamp(NLO[1] + (NHI[1] - NLO[1]) * u + (g - y) * k), clamp(NLO[2] + (NHI[2] - NLO[2]) * u + (b - y) * k)];};
    const tc = new THREE.Color(), rgb = {}, nightC = c => {c.getRGB(rgb, THREE.SRGBColorSpace); const q = nmap(rgb.r, rgb.g, rgb.b); return c.setRGB(q[0], q[1], q[2], THREE.SRGBColorSpace);};
    const nightArr = a => {for (let i = 0; i < a.length; i += 3) {if (Math.max(a[i], a[i + 1], a[i + 2]) > 1.4) continue; tc.setRGB(a[i], a[i + 1], a[i + 2]); nightC(tc); a[i] = tc.r; a[i + 1] = tc.g; a[i + 2] = tc.b;}};
    const NSRC = new Set();
    for (const t of [plyT, veneerT, roadT, railT]) {const c = t.image, g = c.getContext('2d'), id = g.getImageData(0, 0, c.width, c.height), d = id.data;
      for (let i = 0; i < d.length; i += 4) {const q = nmap(d[i] / 255, d[i + 1] / 255, d[i + 2] / 255); d[i] = q[0] * 255; d[i + 1] = q[1] * 255; d[i + 2] = q[2] * 255;} g.putImageData(id, 0, 0); t.needsUpdate = true; t.source.needsUpdate = true; NSRC.add(t.source);}
    // Boden des Studios: dunkel, unter den Platten ein weicher Lichtschein der Lichtkante
    const SX = XR - XL + 60, SZ = 70, gt = tex(1024, 512, (g, w, h) => {const kx = w / SX, kz = h / SZ; g.fillStyle = '#000000'; g.fillRect(0, 0, w, h); g.filter = 'blur(13px)'; g.fillStyle = '#ffffff';
      for (const [x0, x1] of PLATES) g.fillRect(w / 2 + (x0 - XC - 0.35) * kx, h / 2 - (BD / 2 + 0.35) * kz, (x1 - x0 + 0.7) * kx, (BD + 0.7) * kz); g.filter = 'none';}, false);
    const fl = add(scene, new THREE.PlaneGeometry(SX, SZ), std('#0a0e18', {roughness: 0.6, metalness: 0.08, emissive: '#5f86ff', emissiveMap: gt, emissiveIntensity: 0.2}), XC, -0.98, BCZ, false); fl.rotation.x = -PI / 2;
    const fo = add(scene, new THREE.PlaneGeometry(3000, 3000), std('#0a0e18', {roughness: 0.9, depthWrite: false}), XC, -1.2, 0, false); fo.rotation.x = -PI / 2; fo.renderOrder = -10;
    for (const o of [fl, fo]) o.material.userData.keep = true;
    for (const m of LEDM) {m.color.set('#0c1019'); m.emissive.set('#8fb0ff'); m.emissiveIntensity = 1.3; m.userData.keep = true;}   // zurückgesetzter Sockel als Lichtkante
    // Landschaft umfärben. Materialien, die auch die Exponate nutzen, bekommen für die Landschaft eine eigene dunkle Kopie.
    const land = new Set(); for (const o of DROP) o.traverse(q => land.add(q));
    const outside = new Set(); scene.traverse(q => {if (q.isMesh && !land.has(q)) for (const m of [].concat(q.material)) outside.add(m);});
    const copy = new Map(), doneM = new Set(), doneG = new Set();
    for (const q of land) {if (!q.isMesh || !q.parent) continue; const ic = q.isInstancedMesh && q.instanceColor;
      if (ic && !doneG.has(q)) {doneG.add(q); nightArr(q.instanceColor.array); q.instanceColor.needsUpdate = true;}
      const vc = q.geometry.attributes.color; if (vc && [].concat(q.material).some(m => m.vertexColors) && !doneG.has(q.geometry)) {doneG.add(q.geometry); nightArr(vc.array); vc.needsUpdate = true;}
      const ms = [].concat(q.material).map(m => {if (m.isMeshBasicMaterial) {if (!doneM.has(m)) {doneM.add(m); m.color.set('#5d6780');} return m;}
        if (!m.isMeshStandardMaterial || m.userData.keep) return m;
        let t = m; if (outside.has(m)) {t = copy.get(m); if (!t) {t = m.clone(); copy.set(m, t);}}
        if (!doneM.has(t)) {doneM.add(t); const lit = t.emissiveIntensity > 0 && t.emissive.getHex() && !t.emissiveMap;
          if (!t.vertexColors && !ic && !(t.map && NSRC.has(t.map.source)) && !lit) nightC(t.color); t.userData.keep = true;}
        return t;});
      q.material = Array.isArray(q.material) ? ms : ms[0];}
  }
  // Kuppellicht über dem Plenarsaal mit sichtbarem Lichtkegel (wie im Einstieg, maßstäblich)
  const S = HSC, X = x => PCX + S * x, Y = y => G + S * y, Z = z => PCZ + S * (z - HOOK.R0);
  const dome = new THREE.SpotLight('#dfe6ff', 6 * Math.pow(S, 1.2), 9 * S, 0.5, 0.7, 1.2); dome.position.set(X(0), Y(4.2), Z(-0.2)); dome.target.position.set(X(0), G, Z(-0.2)); scene.add(dome, dome.target);
  const coneMat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: {c: {value: new THREE.Color('#d6e0ff')}, k: {value: 0.055}},
    vertexShader: 'varying float vY; varying vec3 vN; varying vec3 vV; void main(){ vY = uv.y; vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
    fragmentShader: 'uniform vec3 c; uniform float k; varying float vY; varying vec3 vN; varying vec3 vV; void main(){ float e = pow(abs(dot(vN, vV)), 1.8); float a = k * e * smoothstep(0.0, 0.5, vY) * (0.25 + 0.75 * vY); gl_FragColor = vec4(c * a, a); }'});
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.35 * S, 1.9 * S, 4.0 * S, 64, 1, true), coneMat); cone.position.set(X(0), Y(2.05), Z(-0.2)); scene.add(cone); NODEPTH.push(cone);
  // Umfärben: alles Unbunte wird kühler Modellgips (hell) oder dunkles Grau; die Signalfarben Rot, Blau, Gold, Lila und Leuchtendes bleiben
  const ACC = new Set([RED, AFD, GOLD, BSW, '#1667a6'].map(h => new THREE.Color(h).getHex())), lo = new THREE.Color('#1e2433'), hi = new THREE.Color('#eef0f4'), hsl = {}, seen = new Set();
  scene.traverse(o => {if (!o.isMesh) return; for (const m of [].concat(o.material)) {if (!m || seen.has(m) || !m.isMeshStandardMaterial) continue; seen.add(m);
    if (m.userData.keep || ACC.has(m.color.getHex()) || (m.emissiveIntensity > 0 && m.emissive.getHex())) continue;
    if (m.map && m.color.getHex() === 0xffffff) continue;
    m.color.getHSL(hsl, THREE.SRGBColorSpace); const u = smooth(clamp((hsl.l - 0.18) / 0.74)); m.color.lerpColors(lo, hi, m.map ? Math.max(u, 0.9) : u);}});
}

// ---------- Nachbearbeitung: Kontaktschatten (N8AO), Tiefenschärfe, leichte Vignette; doppelte Auflösung gegen Treppchen ----------
const SS = +(Q.get('ss') || 2);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W * SS, H * SS, {type: THREE.HalfFloatType})); composer.setPixelRatio(SS); composer.setSize(W, H);
const ao = new N8AOPass(scene, cam, W * SS, H * SS); Object.assign(ao.configuration, {aoRadius: 0.55, distanceFalloff: 1, intensity: 3.4, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, gammaCorrection: false, color: new THREE.Color(DARK ? '#04060c' : '#3a2f22')});
composer.addPass(ao);
const BOKEH = [0, 1].map(() => {const b = new BokehPass(scene, cam, {focus: 10, aperture: 0, maxblur: 0.015}); composer.addPass(b);
  const r0 = b.render.bind(b); b.render = (...a) => {const bg = scene.background, hid = NODEPTH.filter(o => o.visible); hid.forEach(o => o.visible = false); scene.background = null; r0(...a); scene.background = bg; hid.forEach(o => o.visible = true);}; return b;});
if (DARK) composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.5, 0.55, 0.8));
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.06 + 0.5, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.15); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }'}));
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = DARK ? 0.95 : 0.85; vg.uniforms.darkness.value = DARK ? 1.05 : 0.55; composer.addPass(vg);}
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } void main(){ vec4 c = texture2D(tDiffuse, vUv); float n = h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 17.3) - 1.0; gl_FragColor = vec4(c.rgb + n * 1.5 / 255.0, c.a); }'}));   // feines, festes Rauschen gegen Farbstufen

// ---------- Zeit: der ganze Zustand aus t ----------
const STC = new THREE.Color(AFD), ST0 = STM.material.color.clone(), CENTER = V3(XC, 0, 0.5);
// Wachsen aus dem Boden: die ganze Gruppe wird von unten durch den Boden hochgeschoben (alles Darunterliegende verdeckt der Boden), nichts wird flach gestaucht
const grow = (list, r) => {if (list.H === undefined) {const B = new THREE.Box3(); for (const o of list) B.expandByObject(o); list.H = B.max.y - G + 0.04;}
  for (const o of list) {o.userData.y0 ??= o.position.y; o.visible = r > 1e-3; o.position.y = o.userData.y0 - (1 - r) * list.H;}};
function setT(t) {
  // Landschaft: Verkehr, Windräder; der Güterzug steht am roten Signal, bis die Sanktionen auslaufen
  driveAll(t); driveCity(t); for (const o of ROTORS) o.r.rotation.z = o.ph - t * 1.5;
  ROTORS[3].g.visible = !(t > 42.6 && t < 60.5); ROTORS[2].g.visible = !(t > 31.0 && t < 60.5);   // das Windrad vor dem EU-Ring stünde in der Aufsicht im Vordergrund vor Schild und Ring, das zweite zöge bei der Fahrt zum Grundgesetz hinter dem Titel vorbei; beide verschwinden und kommen wieder, während sie samt Schatten außerhalb des Bildes liegen (Kraftwerk bzw. Werkstor, Bundesrat)
  {const b = trainB(t), p = Wp(RA, b); TRAIN.position.set(p[0], 0, p[1]); for (const w of WAG) {const bw = b + w.position.z; w.scale.setScalar(Math.max(1e-4, smooth(clamp(Math.min(bw - TB0 - 0.62, TB1 - 0.62 - bw) / 0.25)))); w.visible = w.scale.x > 1e-3;}}
  {const g = smooth(seg(t, E.frei, E.frei + 0.25)); SIGR.emissiveIntensity = 2.4 * (1 - g); SIGG.emissiveIntensity = 2.4 * g;}
  // Vorhaben: Schilder ploppen auf; Haken-Fähnchen für das, was ginge
  show(ASYL.g, pop(t, E.asyl)); show(AKWS.g, pop(t, E.akw)); show(SANKT.g, pop(t, E.sankt)); show(EUS.g, pop(t, E.eu, 0.5)); show(BEN.g, pop(t, E.ben)); show(WAFFS.g, pop(t, E.waffen));
  for (const [s, T] of [[WAFFS, E.haken1], [SANKT, E.haken2]]) {show(s.fg, pop(t, T, 0.36)); s.fl.scale.x = Math.max(1e-3, back(seg(t, T + 0.14, T + 0.56)));}
  BOOM.rotation.x = -PI / 2 * (1 - eio(seg(t, E.stopp - 0.1, E.stopp + 0.55))); show(STOPP, pop(t, E.stopp + 0.38, 0.36));
  TRUCK.position.x = TRUCK.userData.x0 + 0.34 * (1 - eio(seg(t, 40.2, 42.1))); TRUCK.userData.lamp.emissiveIntensity = 1.6 * smooth(seg(t, 38.6, 39.4));   // Lkw rollt zur Ausfahrt, Schranke schließt vor ihm
  setSankt(seg(t, E.frei, E.frei + 0.62));
  if (DARK) {grow(WFAB, eio(seg(t, 36.7, 38.1))); grow(AKFAB, eio(seg(t, E.akw - 0.85, E.akw - 0.05))); grow(LTFAB, eio(seg(t, 70.9, 72.4)));
    {const k = Math.max(pop(t, 72.5, 0.4), 1e-3), b = LSIGN.base; for (const o of LSIGN) {const u = o.userData; u.p0 ??= o.position.clone(); o.visible = k > 2e-3; o.scale.setScalar(k); o.position.copy(u.p0).sub(b).multiplyScalar(k).add(b);}}
    const dl = Math.max(smooth(seg(t, 70.55, 71.45)), 1 - smooth(seg(t, 67.9, 69.3)));   // Karte dunkel, bis die Kamera zu ihr fährt (sie lenkte am Kraftwerk ab), und wieder, sobald der Landtag im Blick ist (auch in der Totale)
    for (const m of LANDM) if (m !== STM) m.material.color.copy(m.userData.c0).multiplyScalar(1 - 0.85 * dl);}   // Schranke schließt vor dem Lkw mit den Kisten
  // Ring der 27: alle werden gold (verlängern), Deutschland zuletzt; dann wird Deutschland rot („Nein“) und die übrigen verblassen (laufen aus)
  {for (let i = 0; i < EUN; i++) {const [kg, bg] = turn(t, E.eu27 + (i ? i - 1 : 26) * 0.053); tmpC2.copy(C_EU).lerp(C_GOLD, kg); let bp = bg;
      if (i === 0) {const [kr, br] = turn(t, E.nein, 0.3); tmpC2.lerp(C_RED, kr); bp += br;}
      else {const u = E.frei + Math.min(i, EUN - i) / (EUN / 2) * 0.5; tmpC2.lerp(C_EUOFF, smooth(seg(t, u, u + 0.4)));}   // „und sie laufen aus“: die Stifte erlöschen reihum, von Deutschland aus in beide Richtungen
      setPinC(EUM, i, EUPIN[i][0], G + 0.075, EUPIN[i][1], tmpC2, bp);} done(EUM); show(NEIN, pop(t, E.nein + 0.05, 0.4));}
  // Plenarsaal: Wand, Pult und Bänke wachsen nach der Blende aus dem Boden, der Mittelgang öffnet sich; die 200 Sitze der AfD hüpfen bei „200“; rote Schnur an der Schwelle 316;
  // die 116 fehlenden Sitze leuchten hellblau und pulsieren; bei „lehnen eine Zusammenarbeit ab“ werden alle anderen Sitze dunkel
  {grow(PRISE, eio(seg(t, E.blende1 + 0.05, E.blende1 + 1.25)));
    const o = eio(seg(t, AISLE[0], AISLE[1])), gl = SEATM.geometry.attributes.aGlow;
    SEATS.forEach((s, n) => {const a = s.a0 + (s.a1 - s.a0) * o, x = PCX + s.r * Math.sin(a), z = PCZ - s.r * Math.cos(a); let bp = 0, glow = 0;
      if (s.afd) {bp = turn(t, E.n200 + s.rank * 0.004)[1]; tmpC2.copy(C_G); const u = (t - E.n200 + 0.1 - s.rank * 0.004) / 0.55; glow = 0.14 + (u > 0 && u < 1 ? 0.5 * Math.sin(PI * u) : 0);}   // Lichtwelle bei „200“
      else {const d0 = E.ablehnen + (s.side > 0 ? 0.3 + s.gr * 0.35 : s.or * 0.6), off = smooth(seg(t, d0, d0 + 0.35)); tmpC2.copy(C_N);
        if (s.side > 0) {const u = E.luecke + s.gr * 0.45, on = smooth(seg(t, u, u + 0.3)), pulse = 0.7 + 0.3 * Math.cos((t - u) * PI * 2 / 1.2);
          tmpC2.lerp(C_PALE, on); glow = 0.24 * on * pulse; bp = on > 0 && on < 1 ? 0.3 * Math.sin(PI * on) : 0;}
        tmpC2.lerp(C_OFF, off); glow *= 1 - off;
        if (s.side > 0) {const u = E.klappt + s.gr * 0.4, hp = smooth(seg(t, u, u + 0.3)); tmpC2.lerp(C_HYP, hp); glow += 0.07 * hp; if (hp > 0 && hp < 1) bp = 0.3 * Math.sin(PI * hp);}}   // „Nehmen wir an, es klappt“: die Lücke füllt sich (heller als die 200)
      dum.position.set(x, G, z); dum.rotation.set(0, -a, 0); dum.scale.set(1, s.h, 1); dum.updateMatrix(); PLINTHM.setMatrixAt(n, dum.matrix); PLINTHM.setColorAt(n, s.afd ? C_PLB : C_PLG);
      dum.position.set(x, G + s.h, z); dum.scale.set(1, 1 + bp, 1); dum.updateMatrix(); SEATM.setMatrixAt(n, dum.matrix); SEATM.setColorAt(n, tmpC2); gl.array[n] = glow;});
    done(SEATM); done(PLINTHM); gl.needsUpdate = true; STEPS.visible = o > 0.02; STEPS.scale.x = Math.max(1e-3, o);}
  {const c = eio(seg(t, E.n316, E.n316 + 0.6)); CORD.visible = c > 1e-3; CORD.scale.set(1, Math.max(1e-3, CORDL * c), 1);}
  // Gebäude und Kraftwerk: Absperrband legt sich herum, dann setzt das Siegel auf
  for (const b of BLD) {const U = seg(t, b.T - 0.95, b.T - 0.2) * 4; b.tape.forEach((m, i) => {const k = clamp(U - i); m.visible = k > 1e-3; m.scale.x = Math.max(1e-3, m.userData.len * k);});
    const us = seg(t, b.T - 0.3, b.T), a = t - b.T; b.sg.visible = us > 0; b.sg.position.z = b.sz + 0.9 * (1 - us * us); b.sg.scale.setScalar((0.6 + 0.4 * us) * (1 + (a > 0 ? 0.1 * Math.exp(-a * 11) * Math.cos(a * 24) : 0)));}
  // Bundesrat: Sachsen-Anhalt hebt sich leicht, dann werden seine 4 Stifte blau
  for (const tr of TRAYS) {const k = tr.gr ? eio(seg(t, E.st4a, E.st4a + 0.45)) : 0; tr.lift = 0.06 * k; tr.g.position.y = G + tr.lift; tr.mat.color.copy(C_CARD).lerp(C_MARK, k); tr.top.color.copy(tr.mat.color);}
  BRP.forEach((p, i) => {const [kg, bp] = p.gr ? turn(t, E.st4 + p.q * 0.07) : [0, 0]; setPin(BRM, i, p.x, G + 0.07 + TRAYS[p.tr].lift, p.z, kg, C_N, bp);}); done(BRM);
  // Karte: Sachsen-Anhalt hebt sich und wird blau; darauf erscheint die Stelle für Remigration, das Fähnchen folgt
  {const k = eio(seg(t, E.st, E.st + 0.9)); STM.position.y = G + 0.05 + 0.012 + 0.34 * k; STM.material.color.copy(ST0).lerp(STC, smooth(seg(t, E.st + 0.15, E.st + 0.8)));
    STM.material.color.multiplyScalar((1 - 0.85 * (1 - smooth(seg(t, 67.9, 69.3)))) * (1 - 0.62 * smooth(seg(t, 71.3, 71.9)) * (1 - smooth(seg(t, 73.3, 73.9))))); show(STW, pop(t, E.stelle)); show(STS.fg, pop(t, E.haken3, 0.36)); STS.fl.scale.x = Math.max(1e-3, back(seg(t, E.haken3 + 0.14, E.haken3 + 0.56)));}   // beim Schwenk zum Landtag wandert die Karte unter den Titel: so lange ist auch Sachsen-Anhalt gedimmt (wieder hell, sobald es oben aus dem Bild ist)
  // Landtag: 39 Stifte der AfD werden von rechts blau, die Schnur zeigt die Mehrheit 42, dann kommen die 4 des BSW dazu (43)
  LSEATS.forEach((s, i) => {let bp = 0; tmpC2.copy(C_N);
    if (i >= 44) {const [kg, b] = turn(t, E.landtag + (82 - i) * 0.03); tmpC2.lerp(C_G, kg); bp = b;}
    else if (i >= 40) {const [kb, b] = turn(t, E.bsw + (43 - i) * 0.09); tmpC2.lerp(C_BSW, kb); bp = b;}
    setPinC(LTM, i, s.x, s.y, s.z, tmpC2, bp);}); done(LTM);
  {const c = eio(seg(t, E.mehrheit, E.mehrheit + 0.6)); LCORD.visible = c > 1e-3; LCORD.scale.set(1, Math.max(1e-3, LCORDL * c), 1);}
  // Kamera, Licht, Schärfe
  const k = camAt(t), w = smooth(seg(k.d, 30, 80)); HEMI.intensity = HEMI0 * (1 + 1.6 * w);   // Totale: alle Stationen heller und gleichmäßiger ausgeleuchtet
  if (DARK) {scene.fog.near = 0.91 * k.d; scene.fog.far = 2.08 * k.d;} aimLight(V3(k.tg.x, 0, k.tg.z).lerp(CENTER, w), clamp(0.42 * k.d, 13, 30));
  for (const b of BOKEH) {b.uniforms.focus.value = cam.position.distanceTo(k.tg); b.uniforms.aperture.value = k.ap * 0.7;}}
function render(t) {setRenderer(); renderer.setRenderTarget(null); setT(t); composer.render();}
globalThis.LAND = {setCam: v => {CAMO = v;}, scene, cam, THREE, setT, camAt, composer, COUNTS, KEYS, SHOTS, VEH, BLD, EVENTS, STN: {ASYL: ASYL.g, AKWS: AKWS.g, SANKT: SANKT.g, EUS: EUS.g, BEN: BEN.g, WAFFS: WAFFS.g, NEIN, BOOM}, WFAB, AKFAB, LTFAB};
setT(0);
return {render, camAt};
}
