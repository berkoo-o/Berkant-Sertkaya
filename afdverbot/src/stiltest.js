// „AfD-Verbot: Bundesrat stimmt für Prüfung“: drei Stiltests als Standbild und 4-s-Bewegung (18.12.2026, Wunsch: „Animationen auf einen neuen Level“).
// Alle drei zeigen dieselbe Szene: das Halbrund des Bundesrats mit 69 Sitzen (Länder alphabetisch, wie im echten Plenarsaal),
// in der Mitte eine Deutschlandkarte (wahljahr/karte.json), auf der jedes Land nach seiner Stimme gefärbt wird und wächst,
// dazu oben die große Zahl mit einem Balken aus 69 Feldern und der roten Mehrheitslinie bei 35.
// s=1 „Spiegelsaal zur Blauen Stunde“: schwarzer Spiegelboden, in dem sich ein Abendhimmel spiegelt, leuchtende Pult-Kanten, Glassäulen, Lichtkegel aufs Rednerpult.
// s=2 „Weißes Studio“: helles Studio, Länder aus farbigem Acryl, Porzellanfiguren auf weißen Stühlen, weiche Schatten.
// s=3 „Miniatur-Bundesrat“: realistische Miniatur mit blauen Stühlen, Nussbaum-Pulten, kleinen Menschen, Sonnenstreifen durch die Fenster, Tilt-Shift.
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

const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 1);
await Promise.all(['700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));
const MAP = await (await fetch('./wahljahr/karte.json')).json();

// ---------- Daten: Länder alphabetisch (Sitzordnung im Bundesrat), Stimmen nach Art. 51 GG, Abstimmung vom 18.12.2026 ----------
// J = dafür, N = dagegen, E = Enthaltung (zählt im Bundesrat wie ein Nein)
const LAND = [['BW', 6, 'J'], ['BY', 6, 'N'], ['BE', 4, 'J'], ['BB', 4, 'J'], ['HB', 3, 'J'], ['HH', 3, 'J'], ['HE', 5, 'E'], ['MV', 3, 'J'],
  ['NI', 6, 'J'], ['NW', 6, 'J'], ['RP', 4, 'J'], ['SL', 3, 'J'], ['SN', 4, 'E'], ['ST', 4, 'N'], ['SH', 4, 'J'], ['TH', 4, 'J']]
  .map(([k, v, s], i) => ({k, v, s, i, iso: 'DE-' + k}));
const WAPPEN = {};
await Promise.all(LAND.map(async L => {for (const p of [`./afdverbot/wappen/${L.iso}.png`, `./wahljahr/wappen/${L.iso}.png`, `./wahljahr/wappen/${L.iso}.svg`]) {
  try {const im = new Image(); im.src = p; await im.decode(); WAPPEN[L.k] = im; return;} catch (e) {}}}));

// ---------- Stil-Paletten ----------
const PAL = {
  1: {J: '#36d6aa', N: '#59606e', E: '#e8b65e', base: '#141a28', bar0: 'rgba(255,255,255,.17)', barJ: '#36d6aa'},
  2: {J: '#2aa886', N: '#46423d', E: '#dcc59a', base: '#f2efe9', bar0: 'rgba(27,27,34,.12)', barJ: '#2aa886'},
  3: {J: '#3c9a78', N: '#3f3e3d', E: '#cfb98c', base: '#b48a5a', bar0: 'rgba(255,255,255,.2)', barJ: '#44b48c'}}[STYLE];

// ---------- Renderer ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 200);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.004) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const phys = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.4, metalness: 0, ...o});
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3);
const eback = x => {const c = 1.45; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);};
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
function slab(par, shp, h, mat, y0 = 0, bevel = 0.003, curve = 2) {const b = Math.min(bevel, h * 0.3);
  const g = new THREE.ExtrudeGeometry(shp, {depth: Math.max(0.0005, h - 2 * b), bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 2, curveSegments: curve});
  g.rotateX(-PI / 2); g.translate(0, y0 + b, 0); return add(par, g, mat);}
const shapes = polys => polys.map(rings => {const v = r => r.map(([x, y]) => new THREE.Vector2(x, y)); const s = new THREE.Shape(v(rings[0])); for (const h of rings.slice(1)) s.holes.push(new THREE.Path(v(h))); return s;});

// Sitzplätze: vordere Reihe ceil(v/2), hintere Reihe den Rest; der erste Platz vorne ist der Stimmführer
const SEATS = [];
for (const L of LAND) for (const [row, n, r, y] of [[0, L.n1, R1, 0], [1, L.n2, R2, TIER2]]) for (let j = 0; j < n; j++) {
  const a = L.a0 + (L.a1 - L.a0) * (j + 0.5) / n; SEATS.push({L, row, a, r, y, lead: row === 0 && j === Math.floor((n - 1) / 2)});}

// ---------- Szene je Stil ----------
const HALL = grp(scene), MAPG = grp(scene), PIECES = {}, DESKLED = [], FIGS = [], ARMS = [];
const DESK_D = 0.085, DESK_H = 0.135, DESK_IN = 0.165;   // Pulttiefe, -höhe, Abstand der Pultvorderkante vor dem Sitz
let dustPts = null, cone = null, micLed = null;
// Karte in der Mitte: Maßstab und Lage
const MS = 0.43, MZ = 0.05, MH0 = {1: 0.05, 2: 0.05, 3: 0.045}[STYLE], DAIS_R = 1.42, DAIS_H = 0.028;
function mapPieces(baseMatFn, edgeMat) {
  MAPG.scale.set(MS, 1, MS); MAPG.position.set(0, DAIS_H, MZ);
  for (const s of MAP.states) {const L = LAND.find(l => l.iso === s.iso); if (!L) continue;
    const g = grp(MAPG); const m = baseMatFn(L); const mesh = slab(g, shapes(s.polys), MH0, m, 0, 0.006, 1);
    if (edgeMat) for (const rings of s.polys) {const pts = rings[0].map(([x, y]) => V3(x, MH0 + 0.0015, -y)); pts.push(pts[0]);
      const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), edgeMat.clone()); g.add(ln); g.userData.edge = ln;}
    PIECES[L.k] = {g, m, mesh, L};}}

// Sitzreihen: Stufe, Pulte (mit Namensschild), Stühle
function hemicycle(o) {
  // Stufe der hinteren Reihe
  slab(HALL, sector(R2 - 0.2, R2 + 0.17, -SPAN / 2 - 0.03, SPAN / 2 + 0.03, 90), TIER2, o.step, 0, 0.004, 4);
  for (const L of LAND) for (const [row, r, y] of [[0, R1, 0], [1, R2, TIER2]]) {
    if (!(row ? L.n2 : L.n1)) continue;
    const da = 0.012, a0 = L.a0 - da, a1 = L.a1 + da, ri = r - DESK_IN - DESK_D / 2, ro = r - DESK_IN + DESK_D / 2;
    const top = slab(HALL, sector(ri, ro, a0, a1, 24), 0.012, o.deskTop, y + DESK_H - 0.012, 0.003, 4);
    const body = slab(HALL, sector(ri + 0.006, ro - 0.006, a0 + 0.004, a1 - 0.004, 24), DESK_H - 0.012, o.deskBody, y, 0.002, 4);
    if (o.led) {const m = std('#000', {emissive: new THREE.Color(o.ledIdle), emissiveIntensity: 1, roughness: 0.4});
      const led = slab(HALL, sector(ri - 0.004, ri + 0.002, a0 + 0.01, a1 - 0.01, 24), 0.007, m, y + DESK_H - 0.018, 0.001, 4); led.castShadow = false; DESKLED.push({m, L});}
    if (o.front) {const m = o.front.clone(); const f = slab(HALL, sector(ri - 0.003, ri + 0.002, a0 + 0.008, a1 - 0.008, 24), DESK_H * 0.42, m, y + DESK_H * 0.3, 0.001, 4); f.castShadow = false; DESKLED.push({m, L, paint: true});}
    if (row === 0) namePlate(L, (L.a0 + L.a1) / 2, ri, y, o);}
  for (const s of SEATS) {const c = grp(HALL); c.position.copy(P(s.r, s.a, s.y)); c.rotation.y = -s.a; chair(c, o); s.g = c;
    if (o.figure) {const f = o.figure(c, s); FIGS.push(f);}}}
// Namensschild auf dem Pult: Wappen + Kürzel, zum Halbrund-Inneren gedreht
function namePlate(L, a, r, y, o) {const t = tex(256, 128, (g, w, h) => {g.fillStyle = o.plateBg; g.fillRect(0, 0, w, h);
    if (WAPPEN[L.k]) {const im = WAPPEN[L.k], s = Math.min(96 / im.width, 104 / im.height); g.drawImage(im, 58 - im.width * s / 2, 64 - im.height * s / 2, im.width * s, im.height * s);}
    g.font = '700 64px "Inter Tight"'; g.fillStyle = o.plateFg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(L.k, WAPPEN[L.k] ? 172 : 128, 68);});
  const m = new THREE.MeshStandardMaterial({map: t, roughness: 0.5}); const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.035), m);
  const p = P(r - 0.0062, a, y + DESK_H * 0.62); pl.position.copy(p); pl.rotation.y = -a; HALL.add(pl);}
function chair(c, o) {
  add(c, rbox(0.088, 0.022, 0.082, 0.009), o.chair, 0, 0.083, 0.004);                 // Sitzfläche
  const back = add(c, rbox(0.088, 0.12, 0.02, 0.009), o.chair, 0, 0.152, -0.038); back.rotation.x = -0.1;   // Lehne
  add(c, new THREE.CylinderGeometry(0.0045, 0.0045, 0.06, 8), o.metal, 0, 0.045, 0);   // Säule
  for (let k = 0; k < 5; k++) {const a = k / 5 * PI * 2, leg = add(c, rbox(0.05, 0.006, 0.009, 0.002), o.metal, Math.sin(a) * 0.022, 0.012, Math.cos(a) * 0.022); leg.rotation.y = a + PI / 2;}
  for (const sx of [-1, 1]) add(c, rbox(0.008, 0.008, 0.06, 0.003), o.chair2 || o.chair, sx * 0.046, 0.112, 0);}
// Rednerpult vorne in der Mitte, zum Halbrund gedreht
function lectern(o) {const g = grp(scene, 0, 0, 1.62); g.rotation.y = PI;
  add(g, rbox(0.17, 0.012, 0.12, 0.004), o.lecBase, 0, 0.006, 0);
  add(g, rbox(0.13, 0.2, 0.085, 0.008), o.lec, 0, 0.11, 0);
  const top = add(g, rbox(0.15, 0.014, 0.1, 0.004), o.lecTop, 0, 0.218, -0.004); top.rotation.x = -0.24;
  if (o.lecPanel) add(g, new THREE.PlaneGeometry(0.1, 0.13), o.lecPanel, 0, 0.115, 0.0431, false);
  // Mikrofon mit kleinem rotem Licht (roter Faden: hier sprach Siegmund)
  const pts = [V3(0, 0.222, 0.02), V3(0, 0.25, 0.03), V3(0, 0.272, 0.05), V3(0, 0.28, 0.072)];
  add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.0022, 6), o.metal);
  add(g, new THREE.CylinderGeometry(0.004, 0.0035, 0.016, 10), o.micHead || std('#222', {roughness: 0.5}), 0, 0.282, 0.078).rotation.x = PI / 2 - 0.25;
  micLed = add(g, new THREE.SphereGeometry(0.0022, 10, 8), new THREE.MeshBasicMaterial({color: RED}), 0, 0.2265, 0.016, false);
  return g;}
// Podest der Karte
function dais(o) {const d = add(scene, new THREE.CylinderGeometry(DAIS_R, DAIS_R + 0.01, DAIS_H, 128), o.dais, 0, DAIS_H / 2, MZ);
  if (o.ring) {const r = add(scene, new THREE.TorusGeometry(DAIS_R + 0.005, 0.005, 8, 160), o.ring, 0, DAIS_H, MZ, false); r.rotation.x = PI / 2;} return d;}

// ---------- s=1: Spiegelsaal zur Blauen Stunde ----------
function skyTex() {return tex(1024, 2048, (g, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h);
  [[0, '#060a1a'], [0.2, '#0c1636'], [0.4, '#1b2c62'], [0.55, '#33407f'], [0.66, '#5e5893'], [0.76, '#a07390'], [0.86, '#d99a82'], [1, '#f6c99a']].forEach(([o, c]) => gr.addColorStop(o, c));
  g.fillStyle = gr; g.fillRect(0, 0, w, h); const R = rng(7);
  for (let i = 0; i < 520; i++) {const y = Math.pow(R(), 1.6) * h * 0.55; g.fillStyle = `rgba(255,255,255,${0.25 + R() * 0.6})`; g.beginPath(); g.arc(R() * w, y, R() * 1.4 + 0.3, 0, 7); g.fill();}
  for (let i = 0; i < 26; i++) {const y = h * (0.58 + R() * 0.3), x = R() * w, cw = 160 + R() * 380; const cg = g.createRadialGradient(x, y, 0, x, y, cw);
    cg.addColorStop(0, 'rgba(255,190,160,0.10)'); cg.addColorStop(1, 'rgba(255,190,160,0)'); g.fillStyle = cg; g.save(); g.translate(x, y); g.scale(1, 0.16); g.translate(-x, -y); g.beginPath(); g.arc(x, y, cw, 0, 7); g.fill(); g.restore();}});}
function buildNight() {
  const sky = skyTex();
  // Himmelskuppel (nur in der Spiegelung und als Umgebungslicht sichtbar)
  const dome = new THREE.Mesh(new THREE.SphereGeometry(40, 64, 32), new THREE.MeshBasicMaterial({map: sky, side: THREE.BackSide, fog: false}));
  dome.geometry.scale(1, 1, 1); const uv = dome.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, clamp((uv.getY(i) - 0.5) * 2 * 1.02));
  scene.add(dome);
  const pm = new THREE.PMREMGenerator(renderer); const es = new THREE.Scene(); es.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.MeshBasicMaterial({map: sky, side: THREE.BackSide})));
  scene.environment = pm.fromScene(es, 0.02).texture; scene.environmentIntensity = 0.55;
  scene.background = new THREE.Color('#05070f');
  // schwarzer Spiegelboden
  const mir = new Reflector(new THREE.CircleGeometry(30, 96), {textureWidth: 1080, textureHeight: 1920, color: 0x6b7189, clipBias: 0.002});
  mir.rotation.x = -PI / 2; mir.position.y = -0.0005; scene.add(mir);
  // matter dunkler Rand unter dem Halbrund (Teppichring), damit die Sitze Halt haben
  slab(HALL, sector(R1 - 0.24, R2 + 0.2, -SPAN / 2 - 0.05, SPAN / 2 + 0.05, 90), 0.004, std('#0b0f1a', {roughness: 0.85}), 0, 0.001, 4);
  const o = {step: std('#121726', {roughness: 0.45}), deskTop: phys('#1b2233', {roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.2}), deskBody: std('#121725', {roughness: 0.5}),
    chair: phys('#3d4866', {roughness: 0.42, sheen: 1, sheenColor: new THREE.Color('#6c7cb0'), sheenRoughness: 0.5}), metal: std('#8d94a6', {metalness: 1, roughness: 0.3}),
    led: true, ledIdle: '#1d2a44', plateBg: '#151b2b', plateFg: '#dfe6f5',
    lec: phys('#1a2131', {roughness: 0.3, clearcoat: 1}), lecTop: phys('#273048', {roughness: 0.25, clearcoat: 1}), lecBase: std('#0e121d'),
    lecPanel: std('#000', {emissive: new THREE.Color('#2a3c66'), emissiveIntensity: 0.6}), dais: phys('#0d1220', {roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.08}),
    ring: std('#000', {emissive: new THREE.Color('#5d7bc4'), emissiveIntensity: 1.2})};
  hemicycle(o); lectern(o); dais(o);
  mapPieces(L => phys(PAL.base, {roughness: 0.2, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.1, emissive: new THREE.Color(PAL[L.s]), emissiveIntensity: 0}),
    new THREE.LineBasicMaterial({color: '#7f9ce0', transparent: true, opacity: 0.55}));
  // Licht: kaltes Grundlicht, warmer Kegel aufs Rednerpult, kühles Gegenlicht
  scene.add(new THREE.HemisphereLight('#5f78c0', '#05060c', 0.5));
  const key = new THREE.SpotLight('#c9d8ff', 46, 16, 0.62, 0.7, 1.2); key.position.set(0.4, 6.2, 1.6); key.target.position.set(0, 0, -0.3); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; scene.add(key, key.target);
  const warm = new THREE.SpotLight('#ffc98f', 7, 8, 0.2, 0.55, 1.4); warm.position.set(0, 5.2, 2.3); warm.target.position.set(0, 0, 1.62); warm.castShadow = true; warm.shadow.mapSize.set(1024, 1024); scene.add(warm, warm.target);
  const rim = new THREE.DirectionalLight('#7aa0ff', 1.2); rim.position.set(-3, 3, -6); scene.add(rim);
  return {mapH0: 0.05, rise: {J: 0.16, N: 0.0, E: 0.07}, az: [-7, 0], el: [40, 35], fov: 30, band: [30, 1050, 700, 1330], bloom: [0.5, 0.45, 0.82], tilt: 0.9, vignette: [0.95, 1.25], light: false};}

// ---------- s=2: Weißes Studio (Acryl) ----------
function buildStudio() {
  const bg = '#ece8e1'; scene.background = new THREE.Color(bg); scene.fog = new THREE.Fog(bg, 30, 60);   // Nebel wird nach der Kameraberechnung gesetzt
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
  const fl = add(scene, new THREE.PlaneGeometry(80, 80), std('#e9e5de', {roughness: 0.95}), 0, 0, 0, false); fl.rotation.x = -PI / 2;
  const o = {step: std('#f4f2ee', {roughness: 0.8}), deskTop: std('#d9bd93', {roughness: 0.55}), deskBody: std('#f6f4f0', {roughness: 0.7}),
    chair: std('#fbfaf7', {roughness: 0.55}), chair2: std('#e7e3dc', {roughness: 0.5}), metal: std('#c9c6c0', {metalness: 0.6, roughness: 0.35}),
    front: std('#f6f4f0', {roughness: 0.7}), plateBg: '#ffffff', plateFg: '#2a2a30',
    lec: std('#f6f4f0', {roughness: 0.6}), lecTop: std('#d9bd93', {roughness: 0.5}), lecBase: std('#e7e3dc'), dais: std('#f7f5f1', {roughness: 0.7}), ring: std('#d9bd93', {roughness: 0.4, metalness: 0.2}),
    figure: (c, s) => figure(c, s, null, 'studio')};
  hemicycle(o); lectern(o); dais(o);
  mapPieces(L => phys('#dcd6cb', {roughness: 0.2, transmission: 0.85, thickness: 0.08, ior: 1.45, attenuationColor: new THREE.Color('#ffffff'), attenuationDistance: 0.8, specularIntensity: 0.7, clearcoat: 0.5}), null);
  scene.add(new THREE.HemisphereLight('#ffffff', '#cfc6b8', 0.6));
  const key = new THREE.DirectionalLight('#fff6ea', 3.4); key.position.set(-3.5, 7.5, 4.2); key.castShadow = true; key.shadow.mapSize.set(4096, 4096);
  Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20}); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.01; scene.add(key);
  const fill = new THREE.DirectionalLight('#eaf0ff', 0.7); fill.position.set(4, 3, 5); scene.add(fill);
  return {mapH0: 0.05, rise: {J: 0.15, N: 0.0, E: 0.065}, az: [-8, 0], el: [56, 50], fov: 30, band: [44, 1036, 650, 1300], ao: true, tilt: 0.55, light: true};}

// ---------- s=3: Miniatur-Bundesrat ----------
function carpet() {return tex(1024, 1024, (g, w, h) => {g.fillStyle = '#56667f'; g.fillRect(0, 0, w, h); const R = rng(11);
  for (let i = 0; i < 90000; i++) {const v = R(); g.fillStyle = v < 0.5 ? 'rgba(30,40,60,0.10)' : 'rgba(150,165,190,0.08)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1);}
  g.strokeStyle = 'rgba(200,210,230,0.06)'; g.lineWidth = 2; for (let y = 0; y < h; y += 32) {g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();}});}
function wood(base, dark, seed) {return tex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed);
  for (let i = 0; i < 140; i++) {const y = R() * h; g.strokeStyle = dark; g.globalAlpha = 0.05 + R() * 0.12; g.lineWidth = 1 + R() * 3; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / 70 + i) * 4 + (R() - 0.5) * 3); g.stroke();} g.globalAlpha = 1;});}
function buildMiniature() {
  scene.background = new THREE.Color('#2a2420');
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.45;
  const ct = carpet(); ct.wrapS = ct.wrapT = THREE.RepeatWrapping; ct.repeat.set(7, 7);
  const fl = add(scene, new THREE.CircleGeometry(4.2, 96), std('#ffffff', {map: ct, roughness: 0.95}), 0, 0, -0.2, false); fl.rotation.x = -PI / 2;
  const outer = add(scene, new THREE.PlaneGeometry(40, 40), std('#2d2925', {roughness: 0.9}), 0, -0.002, 0, false); outer.rotation.x = -PI / 2;
  // Rückwand mit hohen Fenstern (Licht fällt durch die Lücken)
  const WR = 3.45, wallM = std('#e6e0d4', {roughness: 0.85}), panelM = std('#8a6446', {map: wood('#8a6446', '#3b2617', 5), roughness: 0.55});
  const nW = 15; for (let i = 0; i <= nW; i++) {const a = -1.62 + i * 3.24 / nW; const pier = grp(scene); pier.position.copy(P(WR, a)); pier.rotation.y = -a;
    add(pier, new THREE.BoxGeometry(0.42, 1.55, 0.14), wallM, 0, 0.775, 0); add(pier, new THREE.BoxGeometry(0.44, 0.28, 0.16), panelM, 0, 0.14, 0.012);}
  for (let i = 0; i < nW; i++) {const a = -1.62 + (i + 0.5) * 3.24 / nW; const win = grp(scene); win.position.copy(P(WR + 0.02, a)); win.rotation.y = -a;
    add(win, new THREE.BoxGeometry(0.3, 0.28, 0.12), panelM, 0, 0.14, 0); add(win, new THREE.BoxGeometry(0.3, 0.31, 0.12), wallM, 0, 1.395, 0);
    const gl = add(win, new THREE.PlaneGeometry(0.3, 0.96), std('#000', {emissive: new THREE.Color('#fff1d8'), emissiveIntensity: 1.3}), 0, 0.76, -0.03, false); gl.castShadow = false;
    for (const yy of [0.52, 0.84]) add(win, new THREE.BoxGeometry(0.3, 0.012, 0.03), wallM, 0, yy, 0);
    add(win, new THREE.BoxGeometry(0.012, 0.96, 0.03), wallM, 0, 0.76, 0);}
  add(scene, new THREE.CylinderGeometry(WR + 0.1, WR + 0.1, 0.12, 96, 1, true, PI - 1.68, 3.36), wallM, 0, 1.6, 0).material.side = THREE.DoubleSide;
  const walnut = wood('#5e3d27', '#23140b', 21), oak = wood('#b88d5f', '#5e4026', 23);
  const o = {step: std('#4f5d75', {map: ct, roughness: 0.95}), deskTop: std('#ffffff', {map: walnut, roughness: 0.42}), deskBody: std('#ffffff', {map: walnut, roughness: 0.55, color: '#c9b3a2'}),
    chair: phys('#2f4d8c', {roughness: 0.48, sheen: 0.6, sheenColor: new THREE.Color('#8fa8e0')}), chair2: std('#1d2333', {roughness: 0.5}), metal: std('#b8b6b0', {metalness: 1, roughness: 0.32}),
    plateBg: '#f3efe6', plateFg: '#2a2622',
    lec: std('#ffffff', {map: walnut, roughness: 0.45}), lecTop: std('#ffffff', {map: walnut, roughness: 0.35}), lecBase: std('#3a2a1e'), dais: std('#ffffff', {map: oak, roughness: 0.45}), ring: std('#c8a25a', {metalness: 1, roughness: 0.3}),
    micHead: std('#222', {roughness: 0.6}), figure: (c, s) => figure(c, s, null)};
  hemicycle(o); const lec = lectern(o); dais(o);
  // Redner am Pult (von hinten), Hände am Pult
  const sp = grp(lec, 0, 0, -0.075); person(sp, {stand: true, seed: 999});
  const woods = [wood('#c49a6a', '#6b4a2b', 31), wood('#a8784d', '#4b301b', 33), wood('#d6b384', '#7a5a35', 35), wood('#8b5e3c', '#3b2416', 37)];
  mapPieces(L => std('#ffffff', {map: woods[L.i % 4], roughness: 0.45}), null);
  scene.add(new THREE.HemisphereLight('#fff4e6', '#4a3c30', 0.75));
  const sun = new THREE.DirectionalLight('#ffe2b8', 4.2); sun.position.set(-1.8, 4.2, -7.5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
  Object.assign(sun.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 20}); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.008; scene.add(sun);
  const fill = new THREE.DirectionalLight('#dfe8ff', 1.1); fill.position.set(2, 5, 6); fill.castShadow = true; fill.shadow.mapSize.set(2048, 2048);
  Object.assign(fill.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20}); fill.shadow.bias = -0.0004; scene.add(fill);
  return {mapH0: 0.045, rise: {J: 0.13, N: 0.0, E: 0.06}, az: [12, 18], el: [44, 40], fov: 32, band: [-60, 1140, 620, 1340], tilt: 2.2, vignette: [0.9, 1.15], ao: true, light: false};}

// ---------- Figuren ----------
const SUITS = ['#1f2a44', '#2b2b2f', '#4d5159', '#6e6250', '#24394a', '#3a3530', '#5a4a6a', '#20303a'], SKIN = ['#f0c9a8', '#d9a982', '#b98463', '#8a5a3c', '#f4d3b8'], HAIR = ['#2a1d14', '#5a3a22', '#9a9a98', '#c9a36b', '#151313', '#d8d6d0'];
// Studio-Stil (Wunsch 18.12.2026: „Abgeordnete mit etwas Farbe“): gedeckte, freundliche Kleidungsfarben, die sich nicht mit den Stimmfarben
// (Türkis = Ja, Dunkelgrau = Nein, Sand = Enthaltung) verwechseln lassen; Material wie hochwertige matte Sammelfiguren
const SUITS2 = ['#2e4266', '#5d7ea6', '#93acc9', '#7a5a80', '#b48aa6', '#c4795a', '#d4a64c', '#36507a', '#8e6f9a', '#e0b07a', '#4b6b94', '#a8607a'];
const TIES = ['#c9a04a', '#7d9cc4', '#a2789c', '#d58e6a', '#e8e2d6', '#3d5a86'];
const MCACHE = new Map(), M = (c, k, o) => {const key = c + k; if (!MCACHE.has(key)) MCACHE.set(key, k === 's' ? phys(c, {roughness: 0.5, sheen: 0.5, sheenColor: new THREE.Color('#ffffff'), sheenRoughness: 0.6, ...o}) : std(c, o)); return MCACHE.get(key);};
function person(par, {stand = false, seed = 1, mats = null, lead = false, style = null} = {}) {const R = rng(seed), g = grp(par), studio = style === 'studio';
  const pick = a => a[Math.floor(R() * a.length)];
  const suit = mats?.suit || (studio ? M(pick(SUITS2), 's') : std(pick(SUITS), {roughness: 0.7})), skin = mats?.skin || (studio ? M(pick(SKIN), 's', {roughness: 0.45}) : std(pick(SKIN), {roughness: 0.55}));
  const hair = mats ? null : M(pick(HAIR), studio ? 's' : 'h', {roughness: 0.8}), shirt = mats ? null : M('#f7f5f0', 'h', {roughness: 0.6});
  const woman = R() < 0.42, tieC = pick(TIES);
  const y0 = stand ? 0.0 : 0.094;
  if (stand) for (const sx of [-1, 1]) add(g, new THREE.CapsuleGeometry(0.011, 0.13, 4, 10), suit, sx * 0.012, 0.075, 0);
  else {for (const sx of [-1, 1]) {const th = add(g, new THREE.CapsuleGeometry(0.0115, 0.05, 4, 10), suit, sx * 0.014, y0 + 0.01, 0.03); th.rotation.x = PI / 2;
    add(g, new THREE.CapsuleGeometry(0.01, 0.06, 4, 10), suit, sx * 0.014, y0 - 0.035, 0.058);}}
  const ty = stand ? 0.2 : y0 + 0.07;
  const torso = add(g, new THREE.CapsuleGeometry(0.026, 0.06, 6, 14), suit, 0, ty, 0); torso.scale.set(1.12, 1, 0.72);
  if (shirt) {const sh = add(g, new THREE.CylinderGeometry(0.008, 0.013, 0.022, 10), shirt, 0, ty + 0.037, 0.009); sh.rotation.x = 0.25;
    if (!woman) {const tie = add(g, new THREE.BoxGeometry(0.0065, 0.032, 0.002), M(tieC, 'h', {roughness: 0.5}), 0, ty + 0.012, 0.0195, false); tie.rotation.x = -0.12;}}
  add(g, new THREE.CylinderGeometry(0.0075, 0.009, 0.016, 10), skin, 0, ty + 0.05, 0);
  const head = add(g, new THREE.SphereGeometry(0.0185, 18, 14), skin, 0, ty + 0.073, 0.002); head.scale.set(0.92, 1.06, 0.98);
  if (hair) {const hs = R(); const hm = add(g, new THREE.SphereGeometry(0.0195, 18, 12, 0, PI * 2, 0, woman ? PI * 0.62 : hs < 0.25 ? PI * 0.32 : PI * 0.55), hair, 0, ty + 0.075, -0.002); hm.scale.set(0.95, 1.05, 1.02); hm.rotation.x = -0.35;
    if (woman && R() < 0.7) {const back = add(g, new THREE.CapsuleGeometry(0.0155, 0.018, 4, 12), hair, 0, ty + 0.062, -0.008); back.scale.set(1.08, 1, 0.7);}}
  // Arme: Schulter-Gruppen, damit der Stimmführer die Hand heben kann
  const arms = [];
  for (const sx of [-1, 1]) {const sh = grp(g, sx * 0.03, ty + 0.03, 0); const up = add(sh, new THREE.CapsuleGeometry(0.0085, 0.045, 4, 10), suit, 0, -0.026, 0);
    const el = grp(sh, 0, -0.052, 0); add(el, new THREE.CapsuleGeometry(0.008, 0.04, 4, 10), suit, 0, -0.022, 0); add(el, new THREE.SphereGeometry(0.0082, 10, 8), skin, 0, -0.048, 0);
    sh.rotation.x = stand ? -0.75 : -0.35; el.rotation.x = stand ? -0.5 : -1.1; arms.push({sh, el, sx});}
  return {g, arms, lead};}
function figure(c, s, mats, style = null) {const f = person(c, {seed: Math.round((s.a + 2) * 1000) + s.row * 17, mats, lead: s.lead, style}); f.g.position.z = 0.004; f.s = s; return f;}

const look = {1: buildNight, 2: buildStudio, 3: buildMiniature}[STYLE]();
look.mapH0 = MH0;

// ---------- Kamera ----------
const FIT = [];
for (let i = 0; i <= 40; i++) {const a = -SPAN / 2 + SPAN * i / 40; FIT.push(P(R2 + 0.15, a, 0), P(R2 + 0.05, a, 0.25));}
FIT.push(V3(0, 0, 1.75), V3(0, 0.3, 1.62));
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
const END = fitCam(look.az[1], look.el[1]);
if (scene.fog) {scene.fog.near = END.d * 1.35; scene.fog.far = END.d * 2.6;}
function camAt(t) {const k = eio(seg(t, 0, 4)), az = (look.az[0] + (look.az[1] - look.az[0]) * k) * PI / 180, el = (look.el[0] + (look.el[1] - look.el[0]) * k) * PI / 180;
  const d = END.d * (1.1 - 0.1 * k); cam.position.copy(END.t).add(V3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)).multiplyScalar(d)); cam.lookAt(END.t); cam.updateMatrixWorld();}

// ---------- Nachbearbeitung ----------
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, cam));
if (look.ao) {const ao = new GTAOPass(scene, cam, W, H); ao.blendIntensity = 0.9; ao.updateGtaoMaterial({radius: 0.12, distanceExponent: 1.5, thickness: 0.6, scale: 1, samples: 16}); ao.updatePdMaterial({radius: 6, rings: 2, samples: 8}); composer.addPass(ao);}
if (look.bloom) composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), ...look.bloom));
if (look.tilt) {const hs = new ShaderPass(HorizontalTiltShiftShader), vs = new ShaderPass(VerticalTiltShiftShader);
  hs.uniforms.h.value = look.tilt / W; vs.uniforms.v.value = look.tilt / H; hs.uniforms.r.value = vs.uniforms.r.value = 0.5; composer.addPass(hs); composer.addPass(vs);}
composer.addPass(new OutputPass());
if (look.vignette) {const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = look.vignette[0]; vg.uniforms.darkness.value = look.vignette[1]; composer.addPass(vg);}

// ---------- Overlay: große Zahl mit Balken aus 69 Feldern, rote Mehrheitslinie bei 35 ----------
if (look.light) document.body.classList.add('light');
$('title').style.display = 'none';
$('num').innerHTML = '<span class="c r" id="cnt">0</span> von 69<small>Stimmen für die Prüfung eines AfD-Verbots</small><div id="bar"></div>';
const bar = $('bar'); Object.assign(bar.style, {position: 'relative', display: 'flex', gap: '3px', marginTop: '30px', height: '30px', width: '894px'});
const CELLS = [...Array(69)].map(() => {const d = document.createElement('div'); Object.assign(d.style, {width: '10px', height: '30px', borderRadius: '2px', background: PAL.bar0, transition: 'none'}); bar.appendChild(d); return d;});
const mk = document.createElement('div'); Object.assign(mk.style, {position: 'absolute', left: (35 * 13 - 3) + 'px', top: '-12px', width: '4px', height: '54px', borderRadius: '2px', background: '#E01E2B', transformOrigin: '50% 50%'}); bar.appendChild(mk);
const mkl = document.createElement('div'); Object.assign(mkl.style, {position: 'absolute', left: (35 * 13 + 10) + 'px', top: '46px', fontFamily: 'Poppins', fontWeight: 600, fontSize: '24px', letterSpacing: '0', color: look.light ? '#2a2a30' : 'rgba(255,255,255,.92)', whiteSpace: 'nowrap'});
mkl.textContent = 'Mehrheit: 35'; bar.appendChild(mkl);
$('sub').textContent = 'Zwölf von 16 Ländern stimmten dafür.';
$('src').textContent = 'Quelle: Bundesrat, dpa · Stand 18.12.2026 · Modell vereinfacht';
const COLS = {J: new THREE.Color(PAL.J), N: new THREE.Color(PAL.N), E: new THREE.Color(PAL.E)};

// ---------- Zeitachse ----------
const V0 = 0.55, VD = 0.155, VL = 0.5;
const vp = (L, t) => seg(t, V0 + L.i * VD, V0 + L.i * VD + VL);
function setT(t) {
  camAt(t);
  let cnt = 0;
  for (const L of LAND) {const p = vp(L, t), pc = eo(seg(p, 0, 0.55)), pr = eback(seg(p, 0.05, 1)), pc2 = PIECES[L.k];
    if (L.s === 'J' && p > 0.45) cnt += L.v;
    if (pc2) {const h = look.rise[L.s]; pc2.g.scale.y = 1 + h / look.mapH0 * pr; pc2.g.position.y = 0;
      if (STYLE === 1) {pc2.m.emissiveIntensity = (L.s === 'J' ? 0.42 : L.s === 'E' ? 0.32 : 0.0) * pc; pc2.m.color.set(PAL.base).lerp(COLS[L.s], pc * (L.s === 'N' ? 0.7 : 0.55));
        if (pc2.g.userData.edge) pc2.g.userData.edge.material.color.set('#7f9ce0').lerp(COLS[L.s], pc);}
      else if (STYLE === 2) {const c = COLS[L.s].clone(); pc2.m.color.set('#dcd6cb').lerp(c, pc); pc2.m.attenuationColor.set('#ffffff').lerp(c, pc); pc2.m.transmission = 0.85 - (L.s === 'N' ? 0.5 : 0.35) * pc;}
      else {pc2.m.color.set('#ffffff').lerp(COLS[L.s].clone().multiplyScalar(L.s === 'J' ? 1.55 : 1.15), pc);}}
    for (const d of DESKLED) if (d.L === L) {if (d.paint) d.m.color.set('#f6f4f0').lerp(COLS[L.s], pc);
      else {d.m.emissive.set('#1d2a44').lerp(COLS[L.s], pc); d.m.emissiveIntensity = 1 + (L.s === 'N' ? 0.2 : 1.6) * pc + 1.2 * Math.max(0, 1 - Math.abs(p - 0.3) * 4) * (L.s === 'N' ? 0.2 : 1);}}}
  // Stimmführer heben die Hand, wenn ihr Land dafür stimmt (wie im echten Bundesrat), und senken sie wieder
  for (const f of FIGS) {const L = f.s.L; const p = vp(L, t); const up = f.lead && L.s === 'J' ? eio(seg(p, 0, 0.45)) * (1 - eio(seg(t, 3.55, 3.95))) : 0;
    const a = f.arms[1]; a.sh.rotation.x = -0.35 - 2.35 * up; a.sh.rotation.z = -0.12 * up; a.el.rotation.x = -1.1 + 0.95 * up;}
  if (dustPts) {const pa = dustPts.geometry.attributes.position; dustPts.userData.base.forEach(([x, y, z, r], i) => {const yy = (y + t * (0.04 + r * 0.05)) % 4.3;
    pa.setXYZ(i, x + Math.sin(t * 0.7 + r * 9) * 0.02, yy + 0.1, z + Math.cos(t * 0.6 + r * 7) * 0.02);}); pa.needsUpdate = true;}
  if (micLed) micLed.material.color.set(RED).multiplyScalar(0.75 + 0.25 * Math.sin(t * 3));
  $('cnt').textContent = cnt;
  CELLS.forEach((c, i) => c.style.background = i < cnt ? PAL.barJ : PAL.bar0);
  const pulse = Math.max(0, 1 - Math.abs(t - crossT) / 0.25); mk.style.transform = `scaleY(${1 + 0.25 * pulse}) scaleX(${1 + 0.6 * pulse})`;}
// Zeitpunkt, an dem die Mehrheit von 35 erreicht ist
let crossT = 99; {let c = 0; for (const L of LAND) if (L.s === 'J') {c += L.v; if (c >= 35) {crossT = V0 + L.i * VD + VL * 0.45; break;}}}

window.TOTAL = 120;
window.renderFrame = f => {setT(f / 30); composer.render();};
setT(Q.has('t') ? +Q.get('t') : 3.45); composer.render();
window.ready = true;
