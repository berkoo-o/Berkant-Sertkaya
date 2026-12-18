// „Kann die AfD verboten werden?“ (Bundesrat, 18.12.2026): Video in Stil 2 „Weißes Studio“ oder Stil 3 „Miniatur-Bundesrat“ (?s=2|3).
// Aufbau aus den Stiltests (stiltest.js) mit den Befunden der Prüf-Agenten vom 18.12.2026:
// Einstieg über die Schulter des Redners am Pult (rotes Mikrofonlicht), Kamera fährt in einer durchgehenden Bewegung zurück auf das ganze Halbrund,
// die Karte wächst bei „verboten“ aus dem Podest, die Namensschilder leuchten bei „Bundesrat“ als Welle auf, bei „Ministerpräsident“ erscheint das Etikett am Redner.
// Abstimmung: erst hebt der Stimmführer die Hand, dann färbt sich das Land und wächst, dann zählt die Grafik oben (?ov=A|B|C, siehe ovl.js).
// Zeiten: Stimm-Zeit aus voice/words.json (Take 2), im Video beginnt die Stimme bei VO = 0,15 s. ?t=<Sekunde> zeigt ein Standbild.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {HorizontalTiltShiftShader} from 'three/addons/shaders/HorizontalTiltShiftShader.js';
import {VerticalTiltShiftShader} from 'three/addons/shaders/VerticalTiltShiftShader.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {RectAreaLightUniformsLib} from 'three/addons/lights/RectAreaLightUniformsLib.js';
import {buildOverlay} from './ovl.js';

const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B, VO = 0.15;
const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 2), OVV = Q.get('ov') || 'C';
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));
const MAP = await (await fetch('./wahljahr/karte.json')).json();
const WORDS = (await (await fetch('./afdverbot/voice/words.json')).json()).words.filter(w => w.type === 'word' && !/^\[/.test(w.text));

// ---------- Wortzeiten (Videozeit) ----------
const clean = s => s.replace(/[.,:;?!„“"]/g, '');
const wt = (txt, n = 0, end = false) => {const m = WORDS.filter(w => clean(w.text) === txt); if (!m[n]) throw new Error('Wort fehlt: ' + txt); return (end ? m[n].end : m[n].start) + VO;};
const TM = {afd: wt('AfD'), verboten: wt('verboten'), genau: wt('Genau'), bundesrat: wt('Bundesrat'), minister: wt('Ministerpräsident'), gesprochen: wt('hat', 0, true),
  zwoelf: wt('Zwölf'), fuenfzig: wt('fünfzig'), noetig: wt('Nötig'), f35: wt('fünfunddreißig'), bayern: wt('Bayern'), sa: wt('Sachsen-Anhalt'), dagegen: wt('dagegen', 0, true),
  hessen: wt('Hessen'), sachsen: wt('Sachsen'), sich: wt('sich', 0, true), verboten2: wt('Verboten')};
const END_V = +(Q.get('end') || (TM.verboten2 - 0.05));   // vorerst: Vorschau bis zum Ende der Abstimmung

// ---------- Daten: Länder alphabetisch (Sitzordnung im Bundesrat), Stimmen nach Art. 51 GG, Abstimmung vom 18.12.2026 ----------
// J = dafür, N = dagegen, E = Enthaltung (zählt im Bundesrat wie ein Nein, deshalb Nein und Enthaltung in einer Graufamilie)
const LAND = [['BW', 6, 'J'], ['BY', 6, 'N'], ['BE', 4, 'J'], ['BB', 4, 'J'], ['HB', 3, 'J'], ['HH', 3, 'J'], ['HE', 5, 'E'], ['MV', 3, 'J'],
  ['NI', 6, 'J'], ['NW', 6, 'J'], ['RP', 4, 'J'], ['SL', 3, 'J'], ['SN', 4, 'E'], ['ST', 4, 'N'], ['SH', 4, 'J'], ['TH', 4, 'J']]
  .map(([k, v, s], i) => ({k, v, s, i, iso: 'DE-' + k}));
const NAME = {BY: 'Bayern', ST: 'Sachsen-Anhalt', HE: 'Hessen', SN: 'Sachsen'};
const WAPPEN = {};
await Promise.all(LAND.map(async L => {for (const p of [`./afdverbot/wappen/${L.iso}.png`, `./wahljahr/wappen/${L.iso}.png`, `./wahljahr/wappen/${L.iso}.svg`]) {
  try {const im = new Image(); im.src = p; await im.decode(); WAPPEN[L.k] = im; return;} catch (e) {}}}));
const PAL = {2: {J: '#2aa886', N: '#3a3d44', E: '#a9b0ba'}, 3: {J: '#3c9a78', N: '#2c2f35', E: '#9aa3ae'}}[STYLE];

// ---------- Renderer und Hilfen ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.01, 60);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.004) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const phys = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.4, metalness: 0, ...o});
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k;
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3), eo5 = x => 1 - Math.pow(1 - x, 5);
const backC = (x, c) => 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2), eback = x => backC(x, 1.45);
const bump = (t, a, d) => {const u = (t - a) / d; return u <= 0 || u >= 1 ? 0 : u < 0.3 ? eo(u / 0.3) : 1 - eio((u - 0.3) / 0.7);};
const $ = id => document.getElementById(id);

// ---------- Halbrund: 16 Länder auf zwei Reihen, Winkel nach Stimmen verteilt ----------
// Winkel φ: 0 = hinten Mitte, negativ = links (vom Rednerpult aus gesehen). Weltpunkt: (r·sinφ, y, −r·cosφ).
const R1 = 2.05, R2 = 2.5, TIER2 = 0.05, SPAN = 172 * PI / 180, GAPU = 1.25;
const KU = SPAN / LAND.reduce((s, L) => s + L.v + GAPU, 0);
let acc = -SPAN / 2;
for (const L of LAND) {const a = (L.v + GAPU) * KU; L.a0 = acc + GAPU * KU / 2; L.a1 = acc + a - GAPU * KU / 2; acc += a; L.n1 = Math.ceil(L.v / 2); L.n2 = L.v - L.n1;}
const P = (r, a, y = 0) => V3(r * Math.sin(a), y, -r * Math.cos(a));
const sector = (r0, r1, a0, a1, n = 28) => {const s = new THREE.Shape();
  for (let i = 0; i <= n; i++) {const a = a0 + (a1 - a0) * i / n, x = r1 * Math.sin(a), y = r1 * Math.cos(a); i ? s.lineTo(x, y) : s.moveTo(x, y);}
  for (let i = n; i >= 0; i--) {const a = a0 + (a1 - a0) * i / n; s.lineTo(r0 * Math.sin(a), r0 * Math.cos(a));} return s;};
function slabGeo(shp, h, y0 = 0, bevel = 0.003, curve = 2, inset = 0) {const b = Math.min(bevel, h * 0.3);
  const g = new THREE.ExtrudeGeometry(shp, {depth: Math.max(0.0005, h - 2 * b), bevelEnabled: b > 0 || inset > 0, bevelThickness: Math.max(b, 1e-5), bevelSize: b, bevelOffset: -b - inset, bevelSegments: b > 0 ? 2 : 1, curveSegments: curve});
  g.rotateX(-PI / 2); g.translate(0, y0 + Math.max(b, 1e-5), 0); return g;}
const slab = (par, shp, h, mat, y0 = 0, bevel = 0.003, curve = 2) => add(par, slabGeo(shp, h, y0, bevel, curve), mat);
// Umrisse der Länder einmal glätten (Chaikin), sehr lange Ringe vorher ausdünnen: keine Streifen an den Seitenwänden
const chaikin = r => {let q = r; if (q.length > 2 && q[0][0] === q[q.length - 1][0] && q[0][1] === q[q.length - 1][1]) q = q.slice(0, -1); if (q.length > 240) q = q.filter((_, i) => i % 2 === 0);
  const o = []; for (let i = 0; i < q.length; i++) {const a = q[i], b = q[(i + 1) % q.length]; o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]);} return o;};
const shapes = polys => polys.map(rings => {const v = r => chaikin(r).map(([x, y]) => new THREE.Vector2(x, y)); const s = new THREE.Shape(v(rings[0])); for (const h of rings.slice(1)) s.holes.push(new THREE.Path(v(h))); return s;});

// Sitzplätze: vordere Reihe ceil(v/2), hintere Reihe den Rest; der mittlere Platz vorne ist der Stimmführer
const SEATS = [];
for (const L of LAND) for (const [row, n, r, y] of [[0, L.n1, R1, 0], [1, L.n2, R2, TIER2]]) for (let j = 0; j < n; j++) {
  const a = L.a0 + (L.a1 - L.a0) * (j + 0.5) / n; SEATS.push({L, row, a, r, y, lead: row === 0 && j === Math.floor((n - 1) / 2)});}

// ---------- Szene ----------
const HALL = grp(scene), MAPG = grp(scene), PIECES = {}, DESKLED = [], PLATES = [], FIGS = [];
const DESK_D = 0.085, DESK_H = 0.135, DESK_IN = 0.165, LEC_Z = 1.70;
const MS = 0.43, MZ = 0.05, MH0 = {2: 0.05, 3: 0.045}[STYLE], CAPH = 0.008, DAIS_R = 1.42, DAIS_H = 0.028;
let micLed = null, micGlow = null, speaker = null, micHeadW = V3(0, 0.25, LEC_Z);
function mapPieces(matFn) {
  MAPG.scale.set(MS, 1, MS); MAPG.position.set(0, DAIS_H, MZ);
  for (const s of MAP.states) {const L = LAND.find(l => l.iso === s.iso); if (!L) continue;
    const g = grp(MAPG), m = matFn(L), shp = shapes(s.polys);
    // Körper ohne Fase (wird in der Höhe skaliert) und eine Kappe mit Fase, die oben mitfährt: die Fase wird nie verzerrt
    const body = add(g, slabGeo(shp, 1, 0, 0, 1, 0.0025), m); const cap = add(g, slabGeo(shp, CAPH, 0, 0.003, 1, 0.0025), m);
    let cx = 0, cy = 0, n = 0; const big = s.polys.reduce((a, p) => p[0].length > a[0].length ? p : a, s.polys[0]); for (const [x, y] of big[0]) {cx += x; cy += y; n++;}
    PIECES[L.k] = {g, m, body, cap, L, c: V3(cx / n * MS, 0, MZ - cy / n * MS), h: 0};}}
function setPieceH(pc, h) {pc.h = h; pc.g.visible = h > 1e-4; const b = Math.max(0, h - CAPH);
  pc.body.visible = b > 1e-4; pc.body.scale.y = Math.max(1e-4, b); pc.cap.position.y = b; pc.cap.scale.y = Math.min(1, Math.max(1e-4, h / CAPH));}

// Sitzreihen: Stufe, Pulte (mit Namensschild, Mikrofon, Mappe), Stühle, Figuren
const DET = {};
function hemicycle(o) {
  slab(HALL, sector(R2 - 0.2, R2 + 0.17, -SPAN / 2 - 0.03, SPAN / 2 + 0.03, 90), TIER2, o.step, 0, 0.004, 4);
  for (const L of LAND) for (const [row, r, y] of [[0, R1, 0], [1, R2, TIER2]]) {
    if (!(row ? L.n2 : L.n1)) continue;
    const da = 0.012, a0 = L.a0 - da, a1 = L.a1 + da, ri = r - DESK_IN - DESK_D / 2, ro = r - DESK_IN + DESK_D / 2;
    slab(HALL, sector(ri, ro, a0, a1, 24), 0.012, o.deskTop, y + DESK_H - 0.012, 0.003, 4);
    slab(HALL, sector(ri + 0.006, ro - 0.006, a0 + 0.004, a1 - 0.004, 24), DESK_H - 0.012, o.deskBody, y, 0.002, 4);
    if (o.led) {const m = std('#000', {emissive: new THREE.Color(o.ledIdle), emissiveIntensity: 1, roughness: 0.4});
      const led = slab(HALL, sector(ri - 0.004, ri + 0.002, a0 + 0.01, a1 - 0.01, 24), 0.007, m, y + DESK_H - 0.018, 0.001, 4); led.castShadow = false; DESKLED.push({m, L, idle: o.ledIdle});}
    if (o.front) {const m = o.front.clone(); m.emissive = new THREE.Color('#000'); const f = slab(HALL, sector(ri - 0.003, ri + 0.002, a0 + 0.008, a1 - 0.008, 24), DESK_H * 0.42, m, y + DESK_H * 0.3, 0.001, 4);
      f.castShadow = false; DESKLED.push({m, L, paint: true, idle: '#' + o.front.color.getHexString()});}
    if (row === 0) namePlate(L, (L.a0 + L.a1) / 2, ri, y, o);}
  // gemeinsame Geometrien für die kleinen Dinge am Platz
  DET.micGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V3(0, 0, 0), V3(0, 0.04, -0.004), V3(0, 0.064, -0.02), V3(0, 0.07, -0.04)]), 14, 0.0012, 5);
  DET.micBase = new THREE.CylinderGeometry(0.0042, 0.005, 0.003, 12); DET.micHead = new THREE.CapsuleGeometry(0.0026, 0.008, 3, 8);
  DET.folder = rbox(0.034, 0.0026, 0.025, 0.0008); DET.paper = new THREE.PlaneGeometry(0.026, 0.02);
  for (const s of SEATS) {const c = grp(HALL); c.position.copy(P(s.r, s.a, s.y)); c.rotation.y = -s.a; chair(c, o); seatDetails(c, s, o); s.g = c;
    if (o.figure) FIGS.push(o.figure(c, s));}}
// Mikrofon auf Schwanenhals (zwischen den Plätzen, zum Gesicht gebogen) und eine Mappe auf dem Pult
function seatDetails(c, s, o) {const R = rng(Math.round((s.a + 2) * 977) + s.row * 31), z0 = DESK_IN - DESK_D / 2 + 0.014, x0 = 0.046;
  add(c, DET.micBase, o.metalDark, x0, DESK_H + 0.0015, z0, false);
  const tube = add(c, DET.micGeo, o.metalDark, x0, DESK_H + 0.003, z0, false); tube.rotation.y = 0.5;
  const hd = add(c, DET.micHead, o.micHeadM, x0 - 0.04 * Math.sin(0.5), DESK_H + 0.073, z0 - 0.04 * Math.cos(0.5), false); hd.rotation.x = PI / 2; hd.rotation.z = -0.5;
  const f = add(c, DET.folder, o.folders[Math.floor(R() * o.folders.length)], -0.022 + (R() - 0.5) * 0.01, DESK_H + 0.0013, DESK_IN + (R() - 0.5) * 0.012, false); f.rotation.y = (R() - 0.5) * 0.5;
  if (R() < 0.5) {const p = add(c, DET.paper, o.paper, 0.012, DESK_H + 0.0007, DESK_IN + 0.012, false); p.rotation.x = -PI / 2; p.rotation.z = (R() - 0.5) * 0.6;}}
// Namensschild an der Pultfront: Wappen + Kürzel, liegt bündig auf der Front (Befund Prüf-Agent: vorher 12 mm davor)
function namePlate(L, a, r, y, o) {const t = tex(256, 128, (g, w, h) => {g.fillStyle = o.plateBg; g.fillRect(0, 0, w, h);
    if (WAPPEN[L.k]) {const im = WAPPEN[L.k], s = Math.min(96 / im.width, 104 / im.height); g.drawImage(im, 58 - im.width * s / 2, 64 - im.height * s / 2, im.width * s, im.height * s);}
    g.font = '700 64px "Inter Tight"'; g.fillStyle = o.plateFg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(L.k, WAPPEN[L.k] ? 172 : 128, 68);});
  const m = new THREE.MeshStandardMaterial({map: t, roughness: 0.5, emissive: new THREE.Color('#ffffff'), emissiveMap: t, emissiveIntensity: 0});
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.035), m);
  pl.position.copy(P(r + (o.front ? -0.0038 : 0.0052), a, y + DESK_H * (o.front ? 0.51 : 0.62))); pl.rotation.y = -a; HALL.add(pl); PLATES.push({m, L});}
function chair(c, o) {
  add(c, rbox(0.088, 0.022, 0.082, 0.009), o.chair, 0, 0.083, 0.004);
  const back = add(c, rbox(0.088, 0.12, 0.02, 0.009), o.chair, 0, 0.152, -0.038); back.rotation.x = -0.1;
  add(c, new THREE.CylinderGeometry(0.0045, 0.0045, 0.06, 8), o.metal, 0, 0.045, 0);
  for (let k = 0; k < 5; k++) {const a = k / 5 * PI * 2, leg = add(c, rbox(0.05, 0.006, 0.009, 0.002), o.metal, Math.sin(a) * 0.022, 0.012, Math.cos(a) * 0.022); leg.rotation.y = a + PI / 2;}
  for (const sx of [-1, 1]) add(c, rbox(0.008, 0.008, 0.06, 0.003), o.chair2 || o.chair, sx * 0.046, 0.112, 0);}
// Rednerpult vorne in der Mitte, zum Halbrund gedreht; Mikrofon zum Redner gebogen, roter Leuchtring am Fuß (roter Faden)
function lectern(o) {const g = grp(scene, 0, 0, LEC_Z); g.rotation.y = PI;
  add(g, rbox(0.17, 0.012, 0.12, 0.004), o.lecBase, 0, 0.006, 0);
  add(g, rbox(0.13, 0.16, 0.085, 0.008), o.lec, 0, 0.09, 0);
  add(g, rbox(0.118, 0.006, 0.004, 0.0015), o.lecTrim, 0, 0.15, 0.0435, false);   // Zierleiste vorne
  const top = grp(g, 0, 0.176, -0.004); top.rotation.x = -0.24; add(top, rbox(0.15, 0.014, 0.1, 0.004), o.lecTop);
  const p1 = add(top, new THREE.PlaneGeometry(0.052, 0.07), o.paper, -0.03, 0.0072, -0.012, false); p1.rotation.x = -PI / 2; p1.rotation.z = 0.06;
  const p2 = add(top, new THREE.PlaneGeometry(0.052, 0.07), o.paper, -0.026, 0.0076, -0.008, false); p2.rotation.x = -PI / 2; p2.rotation.z = -0.1;
  // Schwanenhals-Mikrofon rechts vom Redner (lokal x < 0 = Welt x > 0), roter Leuchtring hinter dem Mikrofonkopf wie bei Konferenzmikrofonen (roter Faden)
  const curve = new THREE.CatmullRomCurve3([V3(-0.036, 0.186, 0.03), V3(-0.036, 0.214, 0.024), V3(-0.031, 0.236, 0.006), V3(-0.024, 0.246, -0.014)]);
  add(g, new THREE.CylinderGeometry(0.0062, 0.0068, 0.005, 16), o.metalDark, -0.036, 0.1835, 0.03, false);
  add(g, new THREE.TubeGeometry(curve, 24, 0.0016, 6), o.metalDark, 0, 0, 0, false);
  const tip = curve.getPoint(1), dir = curve.getTangent(1).normalize();
  const hd = add(g, new THREE.CapsuleGeometry(0.0042, 0.013, 4, 12), o.micHeadM, tip.x + dir.x * 0.011, tip.y + dir.y * 0.011, tip.z + dir.z * 0.011, false); hd.quaternion.setFromUnitVectors(V3(0, 1, 0), dir);
  micLed = add(g, new THREE.TorusGeometry(0.0036, 0.0012, 8, 24), new THREE.MeshBasicMaterial({color: RED}), tip.x + dir.x * 0.001, tip.y + dir.y * 0.001, tip.z + dir.z * 0.001, false); micLed.quaternion.setFromUnitVectors(V3(0, 0, 1), dir);
  const gt = tex(128, 128, (c, w) => {const gr = c.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,70,70,0.95)'); gr.addColorStop(0.3, 'rgba(255,40,50,0.4)'); gr.addColorStop(1, 'rgba(255,30,40,0)'); c.fillStyle = gr; c.fillRect(0, 0, w, w);});
  micGlow = new THREE.Sprite(new THREE.SpriteMaterial({map: gt, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false})); micGlow.position.copy(micLed.position); micGlow.scale.setScalar(0.024); g.add(micGlow);
  g.updateMatrixWorld(true); micHeadW = hd.getWorldPosition(V3(0, 0, 0));
  // Redner: steht hinter dem Pult, Hände auf der Platte
  const sp = grp(g, 0, 0, -0.085); speaker = person(sp, {stand: true, seed: 999, style: STYLE === 2 ? 'studio' : null, lectern: true});
  return g;}
function dais(o) {add(scene, new THREE.CylinderGeometry(DAIS_R, DAIS_R + 0.01, DAIS_H, 128), o.dais, 0, DAIS_H / 2, MZ);
  // Ring um die Karte in den Farben der Bundesflagge (Wunsch 18.12.2026): je ein Drittel Schwarz, Rot, Gold,
  // von links über hinten nach rechts gelesen (Schwarz links vorne, Rot hinten, Gold rechts vorne); Trennstellen vorne in der Mitte und schräg hinten
  for (const [c, a0] of [[o.flag[0], 150], [o.flag[1], 30], [o.flag[2], -90]]) {
    const band = new THREE.RingGeometry(DAIS_R - 0.085, DAIS_R - 0.012, 64, 1, a0 * PI / 180, 120 * PI / 180); band.rotateX(-PI / 2);
    add(scene, band, c, 0, DAIS_H + 0.0006, MZ, false);
    const tor = new THREE.TorusGeometry(DAIS_R + 0.004, 0.0075, 10, 64, 120 * PI / 180); tor.rotateZ(a0 * PI / 180); tor.rotateX(-PI / 2);
    add(scene, tor, c, 0, DAIS_H - 0.002, MZ, false);}}

// ---------- Stil 2: Weißes Studio (Acryl) ----------
function buildStudio() {
  const bg = '#ddd7cd'; scene.background = new THREE.Color(bg); scene.fog = new THREE.Fog(bg, 30, 60);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
  // Boden mit weichem radialem Verlauf: gibt dem Weiß Tiefe
  const ft = tex(1024, 1024, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, '#f3f0ea'); gr.addColorStop(0.45, '#ebe7e0'); gr.addColorStop(1, '#ddd7cd'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const fl = add(scene, new THREE.CircleGeometry(9, 96), std('#ffffff', {map: ft, roughness: 0.95}), 0, 0, 0.3, false); fl.rotation.x = -PI / 2;
  const fo = add(scene, new THREE.PlaneGeometry(80, 80), std(bg, {roughness: 0.95}), 0, -0.03, 0, false); fo.rotation.x = -PI / 2;
  const o = {step: std('#f4f2ee', {roughness: 0.8}), deskTop: std('#d9bd93', {roughness: 0.55}), deskBody: std('#f6f4f0', {roughness: 0.7}),
    chair: std('#fbfaf7', {roughness: 0.55}), chair2: std('#e7e3dc', {roughness: 0.5}), metal: std('#c9c6c0', {metalness: 0.6, roughness: 0.35}), metalDark: std('#55555c', {metalness: 0.6, roughness: 0.4}),
    micHeadM: std('#2a2a2e', {roughness: 0.8}), paper: std('#ffffff', {roughness: 0.9}), folders: [std('#3d5a86', {roughness: 0.6}), std('#8a6f9a', {roughness: 0.6}), std('#c4795a', {roughness: 0.6}), std('#e9e4da', {roughness: 0.6})],
    front: std('#f6f4f0', {roughness: 0.7}), plateBg: '#ffffff', plateFg: '#2a2a30',
    lec: std('#f6f4f0', {roughness: 0.6}), lecTop: std('#d9bd93', {roughness: 0.5}), lecTrim: std('#d9bd93', {roughness: 0.5}), lecBase: std('#e7e3dc'),
    dais: std('#f7f5f1', {roughness: 0.7}), flag: [std('#151517', {roughness: 0.5}), std('#d40c12', {roughness: 0.5}), std('#f4bd00', {roughness: 0.45, metalness: 0.15})],
    figure: (c, s) => figure(c, s, 'studio')};
  hemicycle(o); lectern(o); dais(o);
  mapPieces(L => phys('#dcd6cb', {roughness: 0.06, transmission: 0.6, thickness: 0.12, ior: 1.45, attenuationColor: new THREE.Color('#ffffff'), attenuationDistance: 0.25, specularIntensity: 0.8, clearcoat: 1, clearcoatRoughness: 0.04}));
  scene.add(new THREE.HemisphereLight('#ffffff', '#cfc6b8', 0.6));
  const key = new THREE.DirectionalLight('#fff6ea', 3.4); key.position.set(-3.5, 7.5, 4.2); key.castShadow = true; key.shadow.mapSize.set(4096, 4096);
  Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20}); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.01; scene.add(key);
  const fill = new THREE.DirectionalLight('#eaf0ff', 0.7); fill.position.set(4, 3, 5); scene.add(fill);
  // langer Glanzstreifen über der Karte wie bei einem Produktfoto
  RectAreaLightUniformsLib.init(); const ra = new THREE.RectAreaLight('#ffffff', 6, 1.6, 0.25); ra.position.set(0, 2.2, 0.9); ra.lookAt(0, 0, MZ); scene.add(ra);
  return {rise: {J: 0.15, N: 0.0, E: 0.065}, el: 46, fov: 30, band: [80, 1000, 690, 1300], ao: true, tilt: 0.55, vignette: [1.0, 0.5], light: true, aperture: 0.0025};}

// ---------- Stil 3: Miniatur-Bundesrat ----------
function carpet() {return tex(1024, 1024, (g, w, h) => {g.fillStyle = '#56667f'; g.fillRect(0, 0, w, h); const R = rng(11);
  for (let i = 0; i < 90000; i++) {const v = R(); g.fillStyle = v < 0.5 ? 'rgba(30,40,60,0.10)' : 'rgba(150,165,190,0.08)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1);}
  g.strokeStyle = 'rgba(200,210,230,0.06)'; g.lineWidth = 2; for (let y = 0; y < h; y += 32) {g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();}});}
function wood(base, dark, seed) {return tex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed);
  for (let i = 0; i < 140; i++) {const y = R() * h; g.strokeStyle = dark; g.globalAlpha = 0.05 + R() * 0.12; g.lineWidth = 1 + R() * 3; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / 70 + i) * 4 + (R() - 0.5) * 3); g.stroke();} g.globalAlpha = 1;});}
// Holz, das bei der Abstimmung lackiert wird: Maserung bleibt leicht sichtbar, die Farbe ist für alle Länder gleich
function lacquer(map) {const m = std('#d4c2a6', {map, roughness: 0.62, envMapIntensity: 0.35}); m.userData.paint = {value: new THREE.Color('#ffffff')}; m.userData.mix = {value: 0};
  m.onBeforeCompile = sh => {sh.uniforms.uPaint = m.userData.paint; sh.uniforms.uMix = m.userData.mix;
    sh.fragmentShader = 'uniform vec3 uPaint; uniform float uMix;\n' + sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, uPaint * (0.86 + 0.14 * diffuseColor.r / max(0.2, diffuseColor.r)), uMix);');};
  m.customProgramCacheKey = () => 'lacquer'; return m;}
function buildMiniature() {
  scene.background = new THREE.Color('#2a2420');
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.45;
  const ct = carpet(); ct.wrapS = ct.wrapT = THREE.RepeatWrapping; ct.repeat.set(7, 7);
  const fl = add(scene, new THREE.CircleGeometry(4.2, 96), std('#ffffff', {map: ct, roughness: 0.95}), 0, 0, -0.2, false); fl.rotation.x = -PI / 2;
  const outer = add(scene, new THREE.PlaneGeometry(40, 40), std('#2d2925', {roughness: 0.9}), 0, -0.03, 0, false); outer.rotation.x = -PI / 2;
  const WR = 3.45, wallM = std('#e6e0d4', {roughness: 0.85}), panelM = std('#8a6446', {map: wood('#8a6446', '#3b2617', 5), roughness: 0.55});
  const nW = 15; for (let i = 0; i <= nW; i++) {const a = -1.62 + i * 3.24 / nW; const pier = grp(scene); pier.position.copy(P(WR, a)); pier.rotation.y = -a;
    add(pier, new THREE.BoxGeometry(0.42, 1.55, 0.14), wallM, 0, 0.775, 0); add(pier, new THREE.BoxGeometry(0.44, 0.28, 0.16), panelM, 0, 0.14, 0.012);}
  for (let i = 0; i < nW; i++) {const a = -1.62 + (i + 0.5) * 3.24 / nW; const win = grp(scene); win.position.copy(P(WR + 0.02, a)); win.rotation.y = -a;
    add(win, new THREE.BoxGeometry(0.3, 0.28, 0.12), panelM, 0, 0.14, 0); add(win, new THREE.BoxGeometry(0.3, 0.31, 0.12), wallM, 0, 1.395, 0);
    const gl = add(win, new THREE.PlaneGeometry(0.3, 0.96), std('#000', {emissive: new THREE.Color('#fff1d8'), emissiveIntensity: 1.3}), 0, 0.76, -0.03, false); gl.castShadow = false;
    for (const yy of [0.52, 0.84]) add(win, new THREE.BoxGeometry(0.3, 0.012, 0.03), wallM, 0, yy, 0);
    add(win, new THREE.BoxGeometry(0.012, 0.96, 0.03), wallM, 0, 0.76, 0);}
  add(scene, new THREE.CylinderGeometry(WR + 0.1, WR + 0.1, 0.12, 96, 1, true, PI - 1.68, 3.36), wallM, 0, 1.6, 0).material.side = THREE.DoubleSide;
  const walnut = wood('#5e3d27', '#23140b', 21), oak = wood('#b88d5f', '#5e4026', 23), light = wood('#d6b384', '#7a5a35', 35);
  const o = {step: std('#4f5d75', {map: ct, roughness: 0.95}), deskTop: std('#ffffff', {map: walnut, roughness: 0.42}), deskBody: std('#ffffff', {map: walnut, roughness: 0.55, color: '#c9b3a2'}),
    chair: phys('#2f4d8c', {roughness: 0.48, sheen: 0.6, sheenColor: new THREE.Color('#8fa8e0')}), chair2: std('#1d2333', {roughness: 0.5}),
    metal: std('#4a4a4e', {metalness: 0.7, roughness: 0.45}), metalDark: std('#3c3c40', {metalness: 0.7, roughness: 0.4}),
    micHeadM: std('#1c1c1e', {roughness: 0.85}), paper: std('#f4f1ea', {roughness: 0.9}), folders: [std('#1f3352', {roughness: 0.6}), std('#6b2f2f', {roughness: 0.6}), std('#2f3a2a', {roughness: 0.6}), std('#d8d2c4', {roughness: 0.6})],
    led: true, ledIdle: '#1a120c', plateBg: '#f3efe6', plateFg: '#2a2622',
    lec: std('#ffffff', {map: walnut, roughness: 0.45}), lecTop: std('#ffffff', {map: walnut, roughness: 0.35}), lecTrim: std('#c8a25a', {metalness: 1, roughness: 0.3}), lecBase: std('#3a2a1e'),
    dais: std('#f2ece4', {map: oak, roughness: 0.78, envMapIntensity: 0.3}), flag: [std('#0e0e10', {roughness: 0.8, envMapIntensity: 0.12}), std('#c8101a', {roughness: 0.5, envMapIntensity: 0.4}), std('#e9b10c', {metalness: 0.65, roughness: 0.32})],
    figure: (c, s) => figure(c, s, null)};
  hemicycle(o); lectern(o); dais(o);
  mapPieces(L => {const t = light.clone(); t.center.set(0.5, 0.5); t.rotation = L.i * 0.7; t.needsUpdate = true; return lacquer(t);});
  scene.add(new THREE.HemisphereLight('#fff4e6', '#4a3c30', 0.75));
  const sun = new THREE.DirectionalLight('#ffe2b8', 4.2); sun.position.set(-1.8, 4.2, -7.5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
  Object.assign(sun.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 20}); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.008; scene.add(sun);
  const fill = new THREE.DirectionalLight('#dfe8ff', 1.1); fill.position.set(2, 5, 6); scene.add(fill);   // ohne Schatten: vorher doppelte Schatten
  const spot = new THREE.SpotLight('#fff0d8', 8, 8, 0.25, 0.9, 1.5); spot.position.set(0.3, 4.5, 1.2); spot.target.position.set(0, 0, 0.05); scene.add(spot, spot.target);   // hellt die Nordhälfte der Karte auf
  return {rise: {J: 0.13, N: 0.0, E: 0.06}, el: 40, fov: 32, band: [40, 1040, 680, 1340], ao: true, tilt: 1.6, vignette: [0.9, 1.15], light: false, aperture: 0.0025};}

// ---------- Figuren ----------
const SUITS = ['#1f2a44', '#2b2b2f', '#4d5159', '#6e6250', '#24394a', '#3a3530', '#5a4a6a', '#20303a'], SKIN = ['#f0c9a8', '#d9a982', '#b98463', '#8a5a3c', '#f4d3b8'], HAIR = ['#2a1d14', '#5a3a22', '#9a9a98', '#c9a36b', '#151313', '#d8d6d0'];
// Studio-Stil (Wunsch 18.12.2026: „Abgeordnete mit etwas Farbe“): gedeckte Kleidungsfarben ohne Grün und Grau, damit nichts wie eine Stimmfarbe aussieht
const SUITS2 = ['#2e4266', '#5d7ea6', '#93acc9', '#7a5a80', '#b48aa6', '#c4795a', '#36507a', '#8e6f9a', '#4b6b94', '#a8607a', '#c98f6e', '#6d5a8c'];
const TIES = ['#c9a04a', '#7d9cc4', '#a2789c', '#d58e6a', '#e8e2d6', '#3d5a86'];
const MCACHE = new Map(), M = (c, k, o) => {const key = c + k; if (!MCACHE.has(key)) MCACHE.set(key, k === 's' ? phys(c, {roughness: 0.5, sheen: 0.5, sheenColor: new THREE.Color('#ffffff'), sheenRoughness: 0.6, ...o}) : std(c, o)); return MCACHE.get(key);};
const SHOE = std('#1d1c1f', {roughness: 0.5}), SHOEG = rbox(0.017, 0.022, 0.03, 0.006);
function person(par, {stand = false, seed = 1, lead = false, style = null, lectern = false} = {}) {const R = rng(seed), g = grp(par), studio = style === 'studio';
  const pick = a => a[Math.floor(R() * a.length)];
  const suit = studio ? M(pick(SUITS2), 's') : std(pick(SUITS), {roughness: 0.7}), skin = studio ? M(pick(SKIN), 's', {roughness: 0.45}) : std(pick(SKIN), {roughness: 0.55});
  const hair = M(pick(HAIR), studio ? 's' : 'h', {roughness: 0.8}), shirt = M('#f7f5f0', 'h', {roughness: 0.6});
  const woman = lectern ? false : R() < 0.42, tieC = pick(TIES);
  const y0 = stand ? 0.0 : 0.094;
  if (stand) for (const sx of [-1, 1]) {add(g, new THREE.CapsuleGeometry(0.011, 0.13, 4, 10), suit, sx * 0.012, 0.075, 0); add(g, SHOEG, SHOE, sx * 0.012, 0.011, 0.007);}
  else {for (const sx of [-1, 1]) {const th = add(g, new THREE.CapsuleGeometry(0.0115, 0.05, 4, 10), suit, sx * 0.014, y0 + 0.01, 0.03); th.rotation.x = PI / 2;
    add(g, new THREE.CapsuleGeometry(0.01, 0.06, 4, 10), suit, sx * 0.014, y0 - 0.035, 0.058); add(g, SHOEG, SHOE, sx * 0.014, 0.011, 0.064, false);}}
  const ty = stand ? 0.2 : y0 + 0.07;
  const torso = add(g, new THREE.CapsuleGeometry(0.026, 0.06, 6, 14), suit, 0, ty, 0); torso.scale.set(1.12, 1, 0.72);
  const sh = add(g, new THREE.CylinderGeometry(0.008, 0.013, 0.022, 10), shirt, 0, ty + 0.037, 0.009); sh.rotation.x = 0.25;
  if (!woman) {const tie = add(g, new THREE.BoxGeometry(0.0065, 0.032, 0.002), M(tieC, 'h', {roughness: 0.5}), 0, ty + 0.012, 0.0195, false); tie.rotation.x = -0.12;}
  add(g, new THREE.CylinderGeometry(0.0075, 0.009, 0.016, 10), skin, 0, ty + 0.05, 0);
  const head = add(g, new THREE.SphereGeometry(0.0185, 18, 14), skin, 0, ty + 0.073, 0.002); head.scale.set(0.92, 1.06, 0.98);
  const hs = R(); const hm = add(g, new THREE.SphereGeometry(0.0195, 18, 12, 0, PI * 2, 0, woman ? PI * 0.62 : hs < 0.25 ? PI * 0.32 : PI * 0.55), hair, 0, ty + 0.075, -0.002); hm.scale.set(0.95, 1.05, 1.02); hm.rotation.x = -0.35;
  if (woman && R() < 0.7) {const back = add(g, new THREE.CapsuleGeometry(0.0155, 0.018, 4, 12), hair, 0, ty + 0.062, -0.008); back.scale.set(1.08, 1, 0.7);}
  // Arme: Schulter- und Ellbogen-Gruppen; arms[0] ist der rechte Arm (sx = −1)
  const arms = [];
  for (const sx of [-1, 1]) {const s_ = grp(g, sx * 0.03, ty + 0.03, 0); add(s_, new THREE.CapsuleGeometry(0.0085, 0.045, 4, 10), suit, 0, -0.026, 0);
    const el = grp(s_, 0, -0.052, 0); add(el, new THREE.CapsuleGeometry(0.008, 0.04, 4, 10), suit, 0, -0.022, 0); add(el, new THREE.SphereGeometry(0.0082, 10, 8), skin, 0, -0.048, 0);
    s_.rotation.x = lectern ? -0.05 : stand ? -0.75 : -0.35; el.rotation.x = lectern ? -1.63 : stand ? -0.5 : -1.1; arms.push({sh: s_, el, sx});}
  return {g, arms, lead, head};}
function figure(c, s, style) {const f = person(c, {seed: Math.round((s.a + 2) * 1000) + s.row * 17, lead: s.lead, style}); f.g.position.z = 0.004; f.s = s; return f;}

const look = {2: buildStudio, 3: buildMiniature}[STYLE]();
for (const k in PIECES) setPieceH(PIECES[k], MH0);

// ---------- Kamera: eine durchgehende Fahrt vom Rednerpult zurück auf das ganze Halbrund, danach nur noch ganz langsames Drehen ----------
const FIT = [];
for (let i = 0; i <= 40; i++) {const a = -SPAN / 2 + SPAN * i / 40; FIT.push(P(R2 + 0.15, a, 0), P(R2 + 0.05, a, 0.25));}
FIT.push(V3(0, 0, LEC_Z + 0.13), V3(0, 0.3, LEC_Z));
function fitCam(az, el) {const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  const [bx0, bx1, by0, by1] = look.band; let t = V3(0, 0, 0), d = 12;
  for (let it = 0; it < 90; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of FIT) {const q = p.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (bx1 - bx0), (y1 - y0) / (by1 - by0)), vh = 2 * d * Math.tan(cam.fov / 2 * PI / 180);
    const right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (bx0 + bx1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (by0 + by1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {t, d};}
cam.fov = look.fov; cam.updateProjectionMatrix();
const END = fitCam(0, look.el);
if (scene.fog) {scene.fog.near = END.d * 1.8; scene.fog.far = END.d * 4;}
const qv = (k, d) => (Q.get(k) || d).split(',').map(Number);
const C0 = V3(...qv('c0', '0.1,0.35,1.99')), T0 = V3(...qv('t0', '-0.5,-0.06,-1.0')), FOV0 = +(Q.get('fov0') || 42);
// Position: Richtung um einen Ankerpunkt am Redner wird überblendet, der Abstand wächst exponentiell (gleichmäßig wirkende Rückwärtsfahrt, kein Ruck in der Nähe)
const ANCHOR = V3(0, 0.25, LEC_Z + 0.06), ENDP = END.t.clone().add(V3(0, Math.sin(look.el * PI / 180), Math.cos(look.el * PI / 180)).multiplyScalar(END.d));
const OS = C0.clone().sub(ANCHOR), OE = ENDP.clone().sub(ANCHOR), DS = OS.length(), DE = OE.length(); OS.normalize(); OE.normalize();
const MOVE = [-0.6, 5.6], U0 = eio(seg(0, ...MOVE)), AZ1 = 5;
function camAt(v) {const k = (eio(seg(v, ...MOVE)) - U0) / (1 - U0), kd = k;
  const dir = OS.clone().lerp(OE, kd).normalize(), pos = ANCHOR.clone().addScaledVector(dir, DS * Math.pow(DE / DS, k)), t = T0.clone().lerp(END.t, k);
  // danach ganz langsames Drehen um die Mitte bis az 0 (Abstand bleibt gleich)
  const az = AZ1 * (k - 1) * 0 + AZ1 * (1 - eio(seg(v, 6.5, 22.6))) * k; const c = Math.cos(az * PI / 180), sn = Math.sin(az * PI / 180), rel = pos.clone().sub(END.t);
  pos.copy(END.t).add(V3(rel.x * c + rel.z * sn, rel.y, -rel.x * sn + rel.z * c)); cam.fov = lerp(FOV0, look.fov, k); cam.updateProjectionMatrix();
  // Nahebene mitwachsen lassen: in der Nahaufnahme 1 cm, in der Totale etwa 30 cm, sonst reicht die Tiefengenauigkeit nicht (Flackern im Teppich, 18.12.2026)
  cam.near = clamp(0.035 * pos.distanceTo(ANCHOR), 0.01, 0.4); cam.updateProjectionMatrix();
  cam.position.copy(pos); cam.lookAt(t); cam.updateMatrixWorld(); return k;}

// ---------- Nachbearbeitung ----------
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, cam));
if (look.ao) {const ao = new GTAOPass(scene, cam, W, H); ao.blendIntensity = 0.9; ao.updateGtaoMaterial({radius: 0.12, distanceExponent: 1.5, thickness: 0.6, scale: 1, samples: 16}); ao.updatePdMaterial({radius: 6, rings: 2, samples: 8}); composer.addPass(ao);}
const bokeh = new BokehPass(scene, cam, {focus: 0.3, aperture: look.aperture, maxblur: 0.006}); composer.addPass(bokeh);
if (look.tilt) {const hs = new ShaderPass(HorizontalTiltShiftShader), vs = new ShaderPass(VerticalTiltShiftShader);
  hs.uniforms.h.value = look.tilt / W; vs.uniforms.v.value = look.tilt / H; hs.uniforms.r.value = vs.uniforms.r.value = 0.5; composer.addPass(hs); composer.addPass(vs);}
composer.addPass(new OutputPass());
if (look.vignette) {const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = look.vignette[0]; vg.uniforms.darkness.value = look.vignette[1]; composer.addPass(vg);}

// ---------- Zeitachse der Abstimmung: erst die Hand, dann Farbe und Höhe, dann zählt die Grafik ----------
const V0 = TM.zwoelf - 0.25, VL = 0.6, PCOUNT = 0.55;
const VD = (TM.fuenfzig - 0.03 - (V0 + PCOUNT * VL)) / 15;   // Thüringen wird genau bei „fünfzig“ gezählt
const tv = L => V0 + L.i * VD + PCOUNT * VL;                 // Zeitpunkt, an dem das Land gezählt wird
const vp = (L, v) => seg(v, V0 + L.i * VD, V0 + L.i * VD + VL);
let crossT = 99; {let c = 0; for (const L of LAND) if (L.s === 'J') {c += L.v; if (c >= 35) {crossT = tv(L); break;}}}
const COLS = {J: new THREE.Color(PAL.J), N: new THREE.Color(PAL.N), E: new THREE.Color(PAL.E)};
const LIN = {J: COLS.J.clone(), N: COLS.N.clone(), E: COLS.E.clone()};   // für den Lack-Shader (lineare Farben)

// ---------- Overlay ----------
if (look.light) document.body.classList.add('light');
const titleEl = $('title'), subEl = $('sub'), srcEl = $('src'), shadeB = $('shadeB');
titleEl.innerHTML = 'Kann die AfD<br>verboten werden?<small>Bundesrat · 18. Dezember 2026</small>';
const T_OUT = TM.zwoelf - 0.55, OV0 = TM.zwoelf - 0.45;
const OVL = buildOverlay({v: OVV, light: look.light, LAND, tv, t0: OV0, pulses: [TM.f35 + 0.05]});
const mkLab = (html, cls = '') => {const d = document.createElement('div'); d.className = 'lab ' + cls; d.innerHTML = html; $('ov').appendChild(d); return d;};
const LAB = {sieg: mkLab('<b>Ulrich Siegmund</b><span>Ministerpräsident Sachsen-Anhalt · AfD</span>', 'big')};
for (const k of ['BY', 'ST', 'HE', 'SN']) {const L = LAND.find(l => l.k === k); LAB[k] = mkLab(`<i style="background:${PAL[L.s]}"></i>${NAME[k]}`);}
function place(d, p, a, dy = 16, al = 'c') {d.style.visibility = a > 0.002 ? 'visible' : 'hidden'; if (a <= 0.002) return;
  const q = p.clone().project(cam), x = (q.x + 1) / 2 * W, y = (1 - q.y) / 2 * H, w = d.offsetWidth, off = al === 'l' ? w - 34 : al === 'r' ? 34 : w / 2;
  const x0 = clamp(x - off, 50, W - 110 - w); d.style.setProperty('--px', (x - x0) + 'px');
  d.style.opacity = a; d.style.transform = `translate(${x0}px, ${y - d.offsetHeight - dy - 10 * (1 - a)}px)`;}
const SRCS = [[2.4, 99, 'Quelle: Bundesrat, dpa · Stand 18.12.2026 · Modell vereinfacht']];
const SUBS = (() => {const groups = ['Kann die AfD verboten werden?', 'Genau das will der Bundesrat jetzt prüfen lassen,', 'und das am selben Tag,', 'an dem dort zum ersten Mal', 'ein Ministerpräsident der AfD gesprochen hat.',
  ['Zwölf von 16 Ländern stimmten dafür,', 6], ['das sind 50 von 69 Stimmen.', 6], ['Nötig waren 35.', 3], 'Bayern und Sachsen-Anhalt stimmten dagegen,', 'Hessen und Sachsen enthielten sich.',
  'Verboten ist damit aber noch nichts.', 'Bund und Länder sollen eine Arbeitsgruppe', 'mit Verfassungsschützern und Juristen bilden,', ['die bis November 2027 prüft,', 5], 'ob ein Verbotsantrag Chancen hätte.',
  'Ulrich Siegmund aus Sachsen-Anhalt', 'nannte das in seiner ersten Rede im Bundesrat', 'einen Angriff auf die Demokratie.', 'Befürworter wie Bremens Bürgermeister', 'Andreas Bovenschulte sagen dagegen:', 'Prüfen heißt nicht verbieten.',
  'Wir bleiben an diesem Verfahren dran,', 'also folg uns, damit du nichts verpasst.', 'Einen Verbotsantrag stellen können nur', 'der Bundestag, die Bundesregierung', 'oder der Bundesrat.', 'Entscheiden würde das Bundesverfassungsgericht,',
  ['und dort müssten 6 von 8 Richtern zustimmen.', 8], 'Verboten wurden in der Bundesrepublik', 'bisher nur zwei Parteien,', ['zuletzt 1956 die KPD.', 4], ['Die NPD galt 2017 zwar', 5], 'als verfassungsfeindlich,', 'war aber zu unbedeutend für ein Verbot.',
  'Findest du es richtig,', 'dass ein AfD-Verbot geprüft wird?', 'Schreib Ja oder Nein in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const txt = Array.isArray(g) ? g[0] : g, n = Array.isArray(g) ? g[1] : g.split(' ').length, a = WORDS[i].start + VO, b = WORDS[Math.min(WORDS.length, i + n) - 1].end + VO; i += n; return [a - 0.05, b + 0.25, txt];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < 0.15 ? all[k + 1][0] : s[1], s[2]] : s);
  if (i !== WORDS.length) console.error('Untertitel: Wortzahl', i, WORDS.length); return out.slice(1);})();   // der erste Satz steht schon groß als Titel
window.SUBS = SUBS;
let lastSub = '', lastSrc = '';

// ---------- setT(v): alles zur Videozeit v ----------
const camDist = p => cam.position.distanceTo(p);
function setT(v) {
  const k = camAt(v);
  // Tiefenschärfe nur im Einstieg: erst scharf auf das Mikrofon, bei „verboten“ wandert die Schärfe zum Halbrund, danach blendet sie aus
  const fp = eio(seg(v, TM.verboten - 0.15, TM.verboten + 0.45)), fpt = micHeadW.clone().lerp(V3(0, 0.15, -0.8), fp);
  bokeh.uniforms.focus.value = camDist(fpt); bokeh.uniforms.aperture.value = look.aperture * (1 - eio(seg(v, 1.9, 3.0))); bokeh.enabled = v < 3.0;
  // Karte wächst bei „verboten“ aus dem Podest (Länder in Sitzordnung versetzt, leichtes Überschwingen)
  const g0 = TM.verboten - 0.15;
  for (const L of LAND) {const pc = PIECES[L.k]; if (!pc) continue;
    const grow = backC(seg(v, g0 + L.i * 0.03, g0 + L.i * 0.03 + 0.55), 0.9), p = vp(L, v), pr = eback(seg(p, 0.35, 1)), col = eo(seg(p, 0.3, 0.8));
    const counted = v >= tv(L) && L.s === 'J', climax = counted ? 0.06 * bump(v, crossT, 0.42) : 0;
    const named = L.k === 'BY' ? bump(v, TM.bayern - 0.05, 1.0) : L.k === 'ST' ? bump(v, TM.sa - 0.05, 1.0) : L.k === 'HE' ? bump(v, TM.hessen - 0.05, 1.0) : L.k === 'SN' ? bump(v, TM.sachsen - 0.05, 1.0) : 0;
    setPieceH(pc, lerp(0.004, (MH0 + look.rise[L.s] * pr) * (1 + climax), grow));   // vor „verboten“ liegt die Karte flach wie eine Einlegearbeit im Podest pc.g.position.y = 0.014 * named;
    if (STYLE === 2) {const c = COLS[L.s]; pc.m.color.set('#dcd6cb').lerp(c, col); pc.m.attenuationColor.set('#ffffff').lerp(c, col); pc.m.transmission = 0.6 - (L.s === 'N' ? 0.45 : 0.32) * col;}
    else {pc.m.userData.paint.value.copy(LIN[L.s]); pc.m.userData.mix.value = 0.82 * col;}
    // Pultbänder: Siegmunds Land leuchtet warm, dann die Stimmfarbe; beim Erreichen der Mehrheit blitzen alle Ja-Länder kurz auf
    const warm = L.k === 'ST' ? bump(v, TM.minister - 0.1, TM.zwoelf - 0.4 - (TM.minister - 0.1)) : 0, flash = counted ? bump(v, crossT, 0.5) : 0;
    for (const d of DESKLED) if (d.L === L) {
      if (d.paint) {d.m.color.set(d.idle).lerp(COLS[L.s], col); d.m.emissive.set('#ffd9a8'); d.m.emissiveIntensity = 0.55 * warm + 0.35 * flash;}
      else {d.m.emissive.set(d.idle).lerp(COLS[L.s], col).lerp(new THREE.Color('#ffd9a8'), warm); d.m.emissiveIntensity = 1 + 1.6 * col * (L.s === 'N' ? 0.15 : 1) + 1.2 * warm + 1.4 * flash;}}}
  // Namensschilder: weiße Welle von links nach rechts bei „Bundesrat“
  for (const p of PLATES) p.m.emissiveIntensity = 0.55 * bump(v, TM.bundesrat - 0.1 + p.L.i * 0.045, 0.55) + (p.L.k === 'ST' ? 0.25 * bump(v, TM.minister - 0.1, TM.zwoelf - 0.4 - (TM.minister - 0.1)) : 0);
  // Stimmführer heben die rechte Hand, wenn ihr Land dafür stimmt, und senken sie nach der Abstimmung
  for (const f of FIGS) {const L = f.s.L, p = vp(L, v), up = f.lead && L.s === 'J' ? eback(seg(p, 0, 0.8)) * (1 - eio(seg(v, TM.sich - 0.1, TM.sich + 0.5))) : 0, ue = f.lead && L.s === 'J' ? eback(seg(p, 0.1, 0.9)) * (1 - eio(seg(v, TM.sich - 0.1, TM.sich + 0.5))) : 0;
    const a = f.arms[0]; a.sh.rotation.x = -0.35 - 2.35 * up; a.sh.rotation.z = 0.12 * up; a.el.rotation.x = -1.1 + 0.95 * ue;}
  // Redner: kleine Geste mit dem rechten Unterarm am Anfang
  if (speaker) speaker.arms[0].el.rotation.x = -1.63 + 0.21 * bump(v, -0.1, 0.8);
  if (micLed) {const pl = 0.78 + 0.22 * Math.sin(v * 3.4); micLed.material.color.set(RED).multiplyScalar(pl); micGlow.material.opacity = 0.75 * pl;}
  // Titel (Hook) und Grafik oben
  titleEl.style.opacity = 1 - eio(seg(v, T_OUT, T_OUT + 0.3)); titleEl.style.transform = `translateY(${-12 * eio(seg(v, T_OUT, T_OUT + 0.3))}px)`;
  titleEl.querySelector('small').style.opacity = eo(seg(v, TM.genau - 0.15, TM.genau + 0.25));
  shadeB.style.opacity = 0.3 + 0.7 * eio(seg(v, 2.3, 2.9));   // unten erst dunkler, wenn die Untertitel beginnen: im Einstieg bleibt das Mikrofon frei
  OVL.update(v); OVL.root.style.opacity = +OVL.root.style.opacity * (1 - eio(seg(v, TM.sich + 0.05, TM.sich + 0.35)));
  // Etiketten
  place(LAB.sieg, V3(0, 0.33, LEC_Z + 0.085), eo(seg(v, TM.minister - 0.1, TM.minister + 0.25)) * (1 - eio(seg(v, TM.zwoelf - 0.65, TM.zwoelf - 0.35))), 12);
  for (const [k, t0, t1, al] of [['BY', TM.bayern, TM.hessen - 0.15, 'c'], ['ST', TM.sa, TM.hessen - 0.15, 'r'], ['HE', TM.hessen, TM.sich + 0.3, 'l'], ['SN', TM.sachsen, TM.sich + 0.3, 'r']]) {
    const pc = PIECES[k]; place(LAB[k], pc.c.clone().setY(DAIS_H + pc.h + pc.g.position.y + 0.02), eo(seg(v, t0 - 0.08, t0 + 0.2)) * (1 - eio(seg(v, t1, t1 + 0.25))), 16, al);}
  // Untertitel und Quelle
  const si = SUBS.findIndex(q => v >= q[0] && v < q[1]), sb = SUBS[si], st_ = sb ? sb[2] : '';
  const jA = sb && si > 0 && sb[0] - SUBS[si - 1][1] < 0.001, jB = sb && si < SUBS.length - 1 && SUBS[si + 1][0] - sb[1] < 0.001; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? (jA ? 1 : seg(v, sb[0], sb[0] + 0.15)) * (jB ? 1 : 1 - seg(v, sb[1] - 0.12, sb[1])) : 0;
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]), rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? seg(v, r_[0], r_[0] + 0.3) : 0;
  return k;}

// ---------- Render-Vertrag ----------
window.TOTAL = Math.round(END_V * 30);
window.TM = TM; window.setT = setT; window.DBG = {renderer, scene, cam, THREE, crossT, VD, V0};
window.renderFrame = f => {setT(f / 30); composer.render();};
setT(Q.has('t') ? +Q.get('t') : 0); composer.render();
window.ready = true;
