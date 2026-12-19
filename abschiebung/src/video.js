// „Warum scheitern so viele Abschiebungen?“ – Video im Stil 1 (Terminal-Modell bei Tageslicht), Stimme Take 1 (19.12.2026).
// Eine lange, helle Abflughalle mit Glasdach; die Kamera fährt in vier langen Einstellungen von Station zu Station,
// zwischen den Einstellungen liegen Match-Cuts (rote Leuchte → roter Spielstein, Spielstein-Raster → Koffer-Raster, Fenster → Vorfeld).
// A Abflugtafel (Fallblatt) · B Weg einer Rückführung mit Spielsteinen (100 Steine = 58.795) · C 232 Koffer (= 232.067 Ausreisepflichtige)
// und Schreibtisch mit Duldung · D Säulen der Abschiebungen 2021–2025 und Halbjahr 2026 · E Sammelflug Leipzig–Pakistan (aufgeschnittene Kabine).
// Alle Menschen sind dasselbe gesichtslose Modell aus human.js. ?t=<s> setzt die Zeit, window.renderFrame(f) für Vorschau und Endfassung.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {makeBoard} from './board.js';
import {makeHuman, bake, bakedMat} from './human.js';

const W = 1080, H = 1920, PI = Math.PI, RED = '#E01E2B', VO = 0.15;
const Q = new URLSearchParams(location.search);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Wortzeiten (Take 1) ----------
const WORDS = (await (await fetch('./abschiebung/voice/words.json')).json()).words.filter(w => w.type === 'word' && !/^\[/.test(w.text) && !/\]$/.test(w.text));
const clean = s => s.replace(/[.,:;?!„“"]/g, '');
const wt = (txt, n = 0, end = false) => {const m = WORDS.filter(w => clean(w.text) === txt); if (!m[n]) throw new Error('Wort fehlt: ' + txt); return (end ? m[n].end : m[n].start) + VO;};
const TM = {fast: wt('Fast'), j2025: wt('Zweitausendfünfundzwanzig'), n59: wt('neunundfünfzigtausend'), fast2: wt('Fast', 1), n35: wt('fünfunddreißigtausend'),
  mehr: wt('Mehr'), bevor: wt('bevor'), in21: wt('In'), n21: wt('einundzwanzigtausend'), warum: wt('warum'), andere: wt('Andere'), papiere: wt('ungültigen'),
  medi: wt('medizinischen'), flug: wt('Fluggesellschaft'), ausreise: wt('Ausreisepflichtig'), n232: wt('zweihundertzweiunddreißigtausend'), mehr2: wt('Mehr', 1),
  duldung: wt('Duldung'), ihre: wt('Ihre'), pass: wt('Pass'), herkunft: wt('Herkunftsland'), abgeschoben: wt('Abgeschoben'),
  n22: wt('zweiundzwanzigtausendsiebenhundertsiebenundachtzig'), fuenfte: wt('fünfte'), im: wt('Im'), n9: wt('neuntausendsechshundertdreiundsechzig'),
  fuenftel: wt('Fünftel'), wenn: wt('Wenn'), folg: wt('folg'), uns: wt('uns', 0, true), billig: wt('Billig'), sammel: wt('Sammelflug'), n518: wt('fünfhundertachtzehntausend'),
  frontex: wt('Frontex'), und: wt('Und'), hafen: wt('Flughafen'), scheitern: wt('scheitern'), an: wt('An'), n33: wt('dreiunddreißig'), n75: wt('fünfundsiebzig'), liegt: wt('Liegt'), schreib: wt('Schreib'), end: wt('Kommentare', 0, true)};
const OUT0 = TM.end + 0.5, END_V = +(Q.get('end') || (OUT0 + 3.0));

// ---------- Renderer und Helfer ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true, alpha: Q.has('thumb')});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMappingExposure = 0.88; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 400);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.004) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const phys = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.4, metalness: 0, ...o});
const glow = (c, i = 1) => new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color(c), emissiveIntensity: i});
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k;
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3), sm = u => u * u * (3 - 2 * u);
const backC = (x, c = 1.2) => x <= 0 ? 0 : x >= 1 ? 1 : 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
const $ = id => document.getElementById(id);
const MC = new Map(), MM = (c, r = 0.6, o = {}) => {const k = c + r + JSON.stringify(o); if (!MC.has(k)) MC.set(k, std(c, {roughness: r, ...o})); return MC.get(k);};
const textTex = (w, h, draw) => tex(w, h, draw);
const label3D = (txt, o = {}) => {const fs = o.fs || 120, font = `${o.w || 700} ${fs}px "${o.fam || 'Inter Tight'}"`;
  const c = document.createElement('canvas').getContext('2d'); c.font = font; const tw = Math.ceil(c.measureText(txt).width) + fs * 0.4, th = Math.ceil(fs * 1.35);
  const t = tex(tw, th, (g, w, h) => {if (o.bg) {g.fillStyle = o.bg; g.fillRect(0, 0, w, h);} else g.clearRect(0, 0, w, h); g.font = font; g.fillStyle = o.col || '#1b1b22'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, w / 2, h / 2 + fs * 0.04);});
  const hgt = o.h || 0.05, m = new THREE.Mesh(new THREE.PlaneGeometry(hgt * tw / th, hgt), new THREE.MeshStandardMaterial({map: t, transparent: !o.bg, roughness: 0.7, depthWrite: !!o.bg, polygonOffset: true, polygonOffsetFactor: -2}));
  m.castShadow = false; m.receiveShadow = true; return m;};

// ---------- Maße der Halle (1 Einheit ≈ 5 m) ----------
const CEIL = 3.25, WALLZ = -1.0, FRONTZ = 9.5, HX0 = -4.2, HX1 = 22.4;
const SUN_DIR = V3(-0.35, 0.62, -0.7).normalize();

// ---------- Tafel: Abflüge, dann zwei Zahlen ----------
const pad = (s, n) => (s + ' '.repeat(n)).slice(0, n), padL = (s, n) => (' '.repeat(n) + s).slice(-n);
const ROWS = [['06:10', 'ISTANBUL', 1], ['06:25', 'TIFLIS', 0], ['06:40', 'SKOPJE', 1], ['07:05', 'TIRANA', 1], ['07:20', 'BELGRAD', 0], ['07:45', 'CHISINAU', 1],
  ['08:10', 'MADRID', 0], ['08:30', 'WIEN', 1], ['08:55', 'ALGIER', 1], ['09:15', 'LAGOS', 0], ['09:40', 'ISLAMABAD', 1], ['10:05', 'ERBIL', 0]]
  .map(([time, dest, fail]) => ({time, dest, fail: !!fail}));
const line = (a, b, c) => pad(a, 5) + pad(b, 9) + pad(c, 11);
const STATES = [
  {t: -99, lines: ROWS.map(r => [line(r.time, r.dest, 'GEPLANT'), ''])},
  {t: -1.0, stagger: 0.17, lines: ROWS.map(r => [line(r.time, r.dest, r.fail ? 'GESCHEITERT' : 'ABGEFLOGEN'), r.fail ? ' '.repeat(14) + 'r'.repeat(11) : ''])},
  {t: TM.j2025 - 0.2, stagger: 0.05, cs: 0.012, c0: 0, lines: ROWS.map((r, i) => i === 4 ? [line('2025', padL('58.795', 8), 'GEPLANT'), ''] : ['', ''])},
  {t: TM.fast2 - 0.12, stagger: 0.05, cs: 0.012, c0: 0, lines: ROWS.map((r, i) => i === 4 ? [line('2025', padL('58.795', 8), 'GEPLANT'), ''] : i === 6 ? [line('', padL('34.848', 8), 'GESCHEITERT'), ' '.repeat(5) + 'r'.repeat(20)] : ['', ''])}];
const BOARDLOOK = {flap: '#1e2026', flapHi: '#2b2e36', flapLo: '#16181d', gap: '#08090b', pin: '#3a3d45', ink: '#f4f1ea', red: '#ff3341', headBg: '#121318', headInk: '#f4f1ea', headSub: '#8b8f99', glow: '#ffffff', glowI: 0.05, rough: 0.4, ledI: 0.9, ledCol: '#ff0716', ledBase: '#3a0206'};
const BOARD = makeBoard({rows: ROWS, states: STATES, look: BOARDLOOK, stagger: 0.13, dt: 0.05, seed: 11, clock: ['06:58', '06:59', 1.1],
  frameMat: std('#2a2c32', {metalness: 0.55, roughness: 0.42}), railMat: std('#2e3036', {metalness: 0.6, roughness: 0.4}), backMat: std('#060607', {roughness: 0.9})});
const BW = BOARD.W, BH = BOARD.H, BY = 0.78 + BH / 2;
const boardPt = (c, r) => V3(BOARD.cellX(c), BY + BOARD.rowY(r), 0.01);
const LED6 = V3(BOARD.leds[6].d.position.x, BY + BOARD.leds[6].d.position.y, 0.012);

// ---------- Menschen: ein Modell, viele Kleidungen ----------
const BMAT = bakedMat();
const CASUAL = ['#33445e', '#8a6a4a', '#5c6b4f', '#a24f3d', '#d2c3a6', '#4f6f8f', '#7a4f6a', '#c79a3e', '#e5e0d6', '#6d8fa8', '#b46a4a', '#9aa58a'];
const POLICE = {top: '#1f2b44', pants: '#1c2536', hairStyle: 'short', uniform: true};
function person(par, x, z, ry, o) {const h = makeHuman(o); const m = new THREE.Mesh(bake(h), BMAT); m.position.set(x, 0, z); m.rotation.y = ry; m.castShadow = true; m.receiveShadow = true; par.add(m); return m;}

// ---------- Szene ----------
scene.background = tex(512, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); [[0, '#9fc0e3'], [0.42, '#cfe0f0'], [0.6, '#eeebe5'], [1, '#f4efe7']].forEach(([s, c]) => gr.addColorStop(s, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.6;
scene.fog = new THREE.Fog('#e4ebf2', 30, 90);
const HALL = grp(scene);
const terr = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#e2dcd2'; g.fillRect(0, 0, w, h); const R = rng(4), dots = ['#c4baab', '#a99f90', '#f4f0e8', '#cfc5b6'];
  for (let i = 0; i < 9000; i++) {g.fillStyle = dots[Math.floor(R() * dots.length)]; g.globalAlpha = 0.35 + R() * 0.5; g.beginPath(); g.arc(R() * w, R() * h, 0.6 + R() * 2.4, 0, 7); g.fill();}
  g.globalAlpha = 0.18; g.strokeStyle = '#ffffff'; g.lineWidth = 2; for (let x = 0; x <= w; x += 256) {g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke();}});
terr.wrapS = terr.wrapT = THREE.RepeatWrapping; terr.repeat.set((HX1 - HX0) / 2.8, 10.5 / 2.8);
const FLOOR = add(HALL, new THREE.PlaneGeometry(HX1 - HX0, 10.5), std('#ffffff', {map: terr, roughness: 0.42}), (HX0 + HX1) / 2, 0, WALLZ + 5.25, false); FLOOR.rotation.x = -PI / 2;
// Bodenplatte: Kante sichtbar wie bei einem Architekturmodell
add(HALL, new THREE.BoxGeometry(HX1 - HX0 + 0.1, 0.18, 10.6), std('#d6d0c6', {roughness: 0.7}), (HX0 + HX1) / 2, -0.091, WALLZ + 5.25, false);
const MULL = std('#f7f6f3', {roughness: 0.45}), GLASS = new THREE.MeshPhysicalMaterial({color: '#dfeaf2', transparent: true, opacity: 0.12, roughness: 0.05, depthWrite: false});
const NODEPTH = [];
// viele gleiche Teile (Pfosten, Träger) zu einer Geometrie je Material zusammenfassen: weniger Zeichenaufrufe
const MERGE = new Map(), EU = new THREE.Euler(), MQ = new THREE.Matrix4();
const mb = (mat, geo, x, y, z, rx = 0, ry = 0, rz = 0) => {MQ.makeRotationFromEuler(EU.set(rx, ry, rz)).setPosition(x, y, z); const g = geo.clone().applyMatrix4(MQ); if (!MERGE.has(mat)) MERGE.set(mat, []); MERGE.get(mat).push(g);};
const flushMerge = par => {for (const [mat, list] of MERGE) add(par, mergeGeometries(list), mat); MERGE.clear();};   // ohne Tiefe für die Unschärfe (Glas, Lichtstrahlen)
// Fensterfront zum Vorfeld
for (let x = HX0; x <= HX1 + 1e-6; x += 0.62) mb(MULL, new THREE.BoxGeometry(0.035, CEIL, 0.06), x, CEIL / 2, WALLZ);
for (const y of [1.18, 2.28]) mb(MULL, new THREE.BoxGeometry(HX1 - HX0, 0.026, 0.05), (HX0 + HX1) / 2, y, WALLZ);
mb(MULL, new THREE.BoxGeometry(HX1 - HX0, 0.1, 0.1), (HX0 + HX1) / 2, 0.05, WALLZ);
{const g = add(HALL, new THREE.PlaneGeometry(HX1 - HX0, CEIL), GLASS, (HX0 + HX1) / 2, CEIL / 2, WALLZ + 0.005, false); g.receiveShadow = false; NODEPTH.push(g);}
// Seitenwände aus Glas
for (const x of [HX0, HX1]) {for (let z = WALLZ; z <= FRONTZ + 1e-6; z += 0.7) mb(MULL, new THREE.BoxGeometry(0.06, CEIL, 0.035), x, CEIL / 2, z);
  mb(MULL, new THREE.BoxGeometry(0.1, 0.1, FRONTZ - WALLZ), x, 0.05, (WALLZ + FRONTZ) / 2);
  const g = add(HALL, new THREE.PlaneGeometry(FRONTZ - WALLZ, CEIL), GLASS, x, CEIL / 2, (WALLZ + FRONTZ) / 2, false); g.rotation.y = PI / 2; g.receiveShadow = false; NODEPTH.push(g);}
// Decke wie im Stiltest: warmes Holz mit Trägern und Lichtbändern, darüber das Dach
const CEILM = std('#e3cfae', {roughness: 0.75}), BEAM = std('#cfb28a', {roughness: 0.65}), STRIP = glow('#fffaf0', 1.6);
{const c = add(HALL, new THREE.PlaneGeometry(HX1 - HX0, FRONTZ - WALLZ), CEILM, (HX0 + HX1) / 2, CEIL, (WALLZ + FRONTZ) / 2, false); c.rotation.x = PI / 2;}
for (let x = HX0 + 0.3; x <= HX1 - 0.2; x += 0.93) {mb(BEAM, new THREE.BoxGeometry(0.06, 0.16, FRONTZ - WALLZ), x, CEIL - 0.08, (WALLZ + FRONTZ) / 2); if (x + 0.93 < HX1) mb(STRIP, new THREE.BoxGeometry(0.05, 0.012, FRONTZ - WALLZ - 0.4), x + 0.465, CEIL - 0.006, (WALLZ + FRONTZ) / 2);}
add(HALL, new THREE.BoxGeometry(HX1 - HX0 + 0.2, 0.14, FRONTZ - WALLZ + 0.1), std('#d5d7da', {roughness: 0.8}), (HX0 + HX1) / 2, CEIL + 0.07, (WALLZ + FRONTZ) / 2);
flushMerge(HALL);
for (const m of HALL.children) if (m.material === STRIP) m.castShadow = false;

// ---------- Station A: Tafel und Check-in ----------
BOARD.group.position.set(0, BY, 0); HALL.add(BOARD.group);
for (const sx of [-1, 1]) add(HALL, new THREE.CylinderGeometry(0.004, 0.004, CEIL - (BY + BH / 2), 6), std('#8c8f96', {metalness: 0.8, roughness: 0.3}), sx * (BW / 2 - 0.25), (CEIL + BY + BH / 2) / 2, -0.03, false);
const POLE = std('#b9bcc2', {metalness: 0.7, roughness: 0.3});
function signTex(txt, bg, fg) {return tex(256, 160, (g, w, h) => {g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = '700 104px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, w / 2, h / 2 + 4);});}
{const cz = 0.62;
  add(HALL, rbox(3.3, 0.05, 0.11, 0.01), std('#4a4e57'), 0, 0.07, cz - 0.32);
  for (let i = 0; i < 5; i++) {const x = (i - 2) * 0.64, c = grp(HALL, x, 0, cz);
    add(c, rbox(0.4, 0.19, 0.15, 0.012), std('#fbfaf8'), 0, 0.095, 0); add(c, rbox(0.42, 0.016, 0.17, 0.006), std('#d8bd96', {roughness: 0.5}), 0, 0.198, 0);
    add(c, rbox(0.4, 0.05, 0.004, 0.002), std('#6f9fd8', {roughness: 0.5}), 0, 0.13, 0.077, false);
    add(c, rbox(0.075, 0.05, 0.006, 0.003), MM('#1d1f24', 0.3), -0.08, 0.235, -0.04).rotation.x = -0.25;
    add(c, new THREE.CylinderGeometry(0.004, 0.004, 0.2, 8), POLE, 0.16, 0.3, -0.05);
    add(c, rbox(0.09, 0.056, 0.012, 0.004), std('#2a2d34'), 0.16, 0.42, -0.05);
    const st = signTex(String(31 + i), '#2a2d34', '#ffffff'); add(c, new THREE.PlaneGeometry(0.08, 0.05), new THREE.MeshStandardMaterial({map: st, roughness: 0.5}), 0.16, 0.42, -0.043, false);
    // Personal hinter dem Schalter
    person(HALL, x - 0.07, cz - 0.17, 0, {seed: 300 + i, top: ['#7a2f3a', '#2f5d62'][i % 2], pants: '#2a2d34', pose: 'stand'});}
  const posts = []; for (let i = 0; i < 9; i++) posts.push(V3(-1.6 + i * 0.4, 0, 1.12));
  for (const p of posts) {add(HALL, new THREE.CylinderGeometry(0.006, 0.006, 0.13, 10), POLE, p.x, 0.065, p.z); add(HALL, new THREE.CylinderGeometry(0.022, 0.024, 0.008, 18), POLE, p.x, 0.004, p.z);}
  for (let i = 0; i < posts.length - 1; i++) if (i !== 4) add(HALL, new THREE.BoxGeometry(0.39, 0.016, 0.003), std('#4f7bbd'), (posts[i].x + posts[i + 1].x) / 2, 0.118, posts[i].z, false);
  // Reisende in der Schlange und vor der Tafel (alle gleiches Modell)
  [[-1.28, 0.86, 0.1, 'roller'], [-1.3, 1.0, -0.05, null], [-0.64, 0.86, -0.1, 'roller'], [-0.7, 1.0, 0.25, 'backpack'], [0.0, 0.88, 0.05, 'roller'], [0.64, 0.86, -0.15, null], [0.68, 1.0, 0.1, 'roller'], [1.28, 0.88, 0.2, 'backpack'],
    [-1.95, 1.55, 0.35, 'roller'], [1.75, 1.5, -0.4, null], [-0.42, 1.62, 0.12, 'backpack'], [2.45, 1.05, -0.7, 'roller']]
    .forEach(([x, z, ry, bag], i) => person(HALL, x, z, PI + ry, {seed: 100 + i * 7, bag, top: CASUAL[(i * 5) % CASUAL.length], pose: i >= 8 ? 'look' : bag === 'roller' ? 'hold' : 'stand'}));
  {const bench = grp(HALL, -1.2, 0, 2.05), seat = std('#6f9fd8', {roughness: 0.55}); add(bench, rbox(1.1, 0.02, 0.05, 0.005), POLE, 0, 0.06, 0);
    for (let k = 0; k < 4; k++) {add(bench, rbox(0.24, 0.014, 0.1, 0.006), seat, -0.39 + k * 0.26, 0.1, 0); add(bench, rbox(0.24, 0.1, 0.012, 0.006), seat, -0.39 + k * 0.26, 0.16, -0.05);}
    for (const sx of [-0.5, 0.5]) add(bench, rbox(0.02, 0.1, 0.08, 0.004), POLE, sx, 0.05, 0);}
  for (const [x, z] of [[-2.55, 0.45], [2.4, 0.4]]) {add(HALL, new THREE.CylinderGeometry(0.11, 0.09, 0.18, 32), std('#f4f2ee'), x, 0.09, z); const R = rng(x * 10 + 50);
    for (let k = 0; k < 9; k++) {const s = add(HALL, new THREE.IcosahedronGeometry(0.08 + R() * 0.05, 1), std('#8fb48a', {roughness: 0.8}), x + (R() - 0.5) * 0.16, 0.3 + R() * 0.32, z + (R() - 0.5) * 0.16); s.scale.y = 1.15;}}}

// ---------- Station B: Weg einer Rückführung (100 Spielsteine = 58.795 geplante Rückführungen) ----------
const TOK_R = 0.055, TOK_H = 0.022, LANEZ = 1.0, SPAWNX = 3.12, LANE_END = 9.15, TSPD = 0.42, TINT = 0.36, TSP0 = 1.0, FY0 = 0.004;
// Bodenleitlinie und Felder
const INLAY = std('#a49c90', {roughness: 0.55}), INLAY2 = std('#cdc6ba', {roughness: 0.55}), INLAY3 = std('#948c80', {roughness: 0.55});
add(HALL, new THREE.BoxGeometry(LANE_END + 0.04 - 3.45, 0.004, 0.17), INLAY, (LANE_END + 0.04 + 3.45) / 2, 0.002, LANEZ, false);
add(HALL, rbox(2.62, 0.004, 0.78, 0.0019), INLAY2, 5.105, 0.002, 1.525, false);
add(HALL, rbox(1.12, 0.004, 0.98, 0.0019), INLAY3, 9.77, 0.002, 1.0, false);
// Pavillon „Ausländerbehörde“: Steine kommen aus der Tür
{const P = grp(HALL, 3.12, 0, LANEZ), wall = std('#f6f4f0', {roughness: 0.6}), dark = std('#1a1b1f', {roughness: 0.9});
  add(P, rbox(0.62, 0.36, 0.5, 0.01), wall, -0.0, 0.18, 0);
  add(P, new THREE.PlaneGeometry(0.17, 0.26), dark, 0.311, 0.13, 0, false).rotation.y = PI / 2;
  add(P, rbox(0.66, 0.02, 0.54, 0.006), std('#d8d4cc'), 0, 0.37, 0);
  for (let k = 0; k < 2; k++) add(P, new THREE.PlaneGeometry(0.16, 0.12), std('#9fb6cc', {roughness: 0.15, metalness: 0.2}), -0.12 + k * 0.22, 0.2, 0.251, false);
  const s = label3D('AUSLÄNDERBEHÖRDE', {fs: 110, w: 700, col: '#ffffff', bg: '#2a2d34', h: 0.075}); s.position.set(0, 0.44, 0.05); P.add(s);
  add(P, rbox(s.geometry.parameters.width + 0.02, 0.09, 0.02, 0.006), std('#2a2d34'), 0, 0.44, 0.035);
  for (const sx of [-0.2, 0.2]) add(P, new THREE.CylinderGeometry(0.004, 0.004, 0.06, 6), POLE, sx, 0.4, 0.03);}
// Tore: Übergabe an die Bundespolizei, Abflug
// Emblem für das Bundespolizei-Schild: silberner Stern mit stilisiertem Adler (vereinfacht, kein offizielles Wappen)
const EMBLEM = tex(256, 256, (g, w, h) => {g.clearRect(0, 0, w, h); const cx = w / 2, cy = h / 2 + 4, pts = [];
  for (let k = 0; k < 10; k++) {const a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 54 : 120; pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);}
  g.beginPath(); pts.forEach(([px, py], k) => k ? g.lineTo(px, py) : g.moveTo(px, py)); g.closePath(); g.lineJoin = 'round';
  const gr = g.createLinearGradient(0, 10, 0, 246); gr.addColorStop(0, '#f4f6f9'); gr.addColorStop(0.55, '#c9d0da'); gr.addColorStop(1, '#9aa4b2'); g.fillStyle = gr; g.fill();
  g.lineWidth = 7; g.strokeStyle = '#e9edf3'; g.stroke();
  g.beginPath(); g.arc(cx, cy, 50, 0, 2 * Math.PI); g.fillStyle = '#f1c232'; g.fill(); g.lineWidth = 5; g.strokeStyle = '#1c3f78'; g.stroke();
  // Adler: Kopf, Körper, Flügel mit Federstufen, Schwanz
  g.fillStyle = '#16171b'; g.beginPath(); g.arc(cx, cy - 24, 9, 0, 2 * Math.PI); g.fill();
  g.beginPath(); g.ellipse(cx, cy + 2, 11, 21, 0, 0, 2 * Math.PI); g.fill();
  for (const sd of [-1, 1]) {g.beginPath(); g.moveTo(cx + sd * 8, cy - 12); g.lineTo(cx + sd * 40, cy - 22); g.lineTo(cx + sd * 38, cy - 10); g.lineTo(cx + sd * 33, cy - 9); g.lineTo(cx + sd * 34, cy + 1); g.lineTo(cx + sd * 27, cy + 1); g.lineTo(cx + sd * 27, cy + 10); g.lineTo(cx + sd * 18, cy + 8); g.lineTo(cx + sd * 9, cy + 12); g.closePath(); g.fill();}
  g.beginPath(); g.moveTo(cx - 10, cy + 20); g.lineTo(cx + 10, cy + 20); g.lineTo(cx + 15, cy + 33); g.lineTo(cx - 15, cy + 33); g.closePath(); g.fill();});
function gate(x, t1, t2, o = {}) {const G = grp(HALL, x, 0, LANEZ), alu = std('#e9e8e4', {roughness: 0.35, metalness: 0.4});
  // gelbe Haltelinie quer über den Weg, kleine Poller an den Enden
  add(G, new THREE.BoxGeometry(0.022, 0.004, 0.5), std('#e2b23a', {roughness: 0.5}), 0, 0.003, 0, false);
  for (const z of [-0.29, 0.29]) {add(G, new THREE.CylinderGeometry(0.012, 0.014, 0.09, 14), alu, 0, 0.045, z); add(G, new THREE.CylinderGeometry(0.0125, 0.0125, 0.012, 14), std('#e2b23a', {roughness: 0.5}), 0, 0.07, z);}
  // Stele mit Schild an der Fensterseite, zur Kamera gedreht
  const st = grp(G, -0.05, 0, -0.56); add(st, rbox(0.1, 0.012, 0.1, 0.004), alu, 0, 0.006, 0); add(st, new THREE.CylinderGeometry(0.008, 0.008, 0.24, 10), alu, 0, 0.12, 0);
  const sg = grp(st, 0, 0.31, 0); sg.rotation.y = -1.0;
  const bg = o.bg || '#2a2d34', lw = o.logo ? 0.125 : 0, b = label3D(t1, {fs: 110, w: 700, col: '#ffffff', bg, h: 0.052}), w = Math.max(0.3, b.geometry.parameters.width + 0.04 + lw);
  add(sg, rbox(w, t2 ? 0.15 : 0.1, 0.022, 0.008), std(bg), 0, 0, 0); b.position.set(lw / 2, t2 ? 0.026 : 0, 0.0115); sg.add(b);
  if (t2) {const c = label3D(t2, {fs: 90, w: 500, fam: 'Poppins', col: o.sub || '#c9ccd3', bg, h: 0.036}); c.position.set(lw / 2, -0.04, 0.0115); sg.add(c);}
  if (o.logo) {const e = new THREE.Mesh(new THREE.PlaneGeometry(0.112, 0.112), new THREE.MeshStandardMaterial({map: EMBLEM, transparent: true, roughness: 0.45, metalness: 0.15, polygonOffset: true, polygonOffsetFactor: -2}));
    e.position.set(-w / 2 + 0.072, 0, 0.0116); sg.add(e);}
  return G;}
const G2 = gate(7.0, 'BUNDESPOLIZEI', 'Übergabe', {bg: '#1c3f78', sub: '#d5deeb', logo: true}), G3 = gate(8.9, 'ABFLUG', 'Gate B 12');
person(HALL, 7.31, 0.47, -0.5, {seed: 501, ...POLICE, pose: 'stand'}); person(HALL, 7.47, 0.64, -0.75, {seed: 502, ...POLICE, pose: 'stand'});
add(HALL, rbox(0.16, 0.2, 0.1, 0.01), std('#2a2d34', {roughness: 0.4}), 9.2, 0.1, 0.58); person(HALL, 9.27, 0.47, -0.6, {seed: 503, top: '#7a2f3a', pants: '#2a2d34', pose: 'stand'});
// Spielsteine (eine Instanz-Gruppe, weiß oder rot)
const tokGeo = new THREE.LatheGeometry([[0, 0], [TOK_R - 0.006, 0], [TOK_R, 0.005], [TOK_R, TOK_H - 0.005], [TOK_R - 0.006, TOK_H], [TOK_R * 0.62, TOK_H], [TOK_R * 0.55, TOK_H - 0.003], [0, TOK_H - 0.003]].map(([x, y]) => new THREE.Vector2(x, y)), 40);
const TOKM = phys('#ffffff', {roughness: 0.42, clearcoat: 0.1, clearcoatRoughness: 0.35});
const RZ = []; for (let r = 0; r < 4; r++) for (let c = 0; c < 14; c++) RZ.push({x: 4.0 + c * 0.17 + (c >= 9 ? 0.09 : 0), z: 1.3 + r * 0.15, r, c});   // Lücke nach Spalte 9: dort läuft der gestrichelte Umriss
const GRID = []; for (let k = 0; k < 41; k++) {const row = [0, 3, 1, 4, 2, 5][k % 6], col = 6 - Math.floor(k / 6); GRID.push({x: 9.35 + col * 0.14, z: 0.65 + row * 0.14});}
// Pfade mit gerundeten Ecken, Bogenlänge, sanftes Abbremsen am Ziel
function mkPath(pts, r = 0.06) {const out = [pts[0]];
  for (let i = 1; i < pts.length - 1 && r > 0; i++) {const a = pts[i - 1], b = pts[i], c = pts[i + 1], d1 = b.clone().sub(a), d2 = c.clone().sub(b), l1 = d1.length(), l2 = d2.length(), rr = Math.min(r, l1 / 2, l2 / 2);
    const p0 = b.clone().addScaledVector(d1.normalize(), -rr), p1 = b.clone().addScaledVector(d2.normalize(), rr); for (let k = 0; k <= 6; k++) {const u = k / 6; out.push(p0.clone().multiplyScalar((1 - u) * (1 - u)).addScaledVector(b, 2 * u * (1 - u)).addScaledVector(p1, u * u));}}
  if (r <= 0) out.push(...pts.slice(1, -1)); out.push(pts[pts.length - 1]); const cum = [0]; for (let i = 1; i < out.length; i++) cum.push(cum[i - 1] + out[i].distanceTo(out[i - 1])); return {p: out, cum, L: cum[cum.length - 1]};}
function pathAt(P, s) {if (s <= 0) return P.p[0].clone(); if (s >= P.L) return P.p[P.p.length - 1].clone(); let i = 1; while (P.cum[i] < s) i++; const u = (s - P.cum[i - 1]) / Math.max(1e-9, P.cum[i] - P.cum[i - 1]); return P.p[i - 1].clone().lerp(P.p[i], u);}
const DEC = 0.22;
const sEff = (P, sl) => {if (sl < P.L - DEC) return sl; const u = clamp((sl - (P.L - DEC)) / (2 * DEC)); return P.L - DEC + 2 * DEC * (u - u * u / 2);};
const TOKS = [];
RZ.forEach((s, i) => {if (s.r >= 1 || s.c <= 5) TOKS.push({red: true, path: null, at: V3(s.x, FY0, s.z), slot: s});});   // 48 liegen schon im Feld
const NS = 52, kind = new Array(NS).fill('W'), peelSlot = {};
for (let k = 0; k < 8; k++) {const c = 13 - k, s = RZ.find(q => q.r === 0 && q.c === c), tp = 15.5 + 0.5 * k; let i = Math.round((tp - (s.x - SPAWNX) / TSPD - TSP0) / TINT);
  while (kind[i] !== 'W' || i >= 49) i++; kind[i] = 'P'; peelSlot[i] = s;}
kind[49] = 'G3a'; kind[50] = 'G3b'; kind[51] = 'G2';
let gk = 0;
for (let i = 0; i < NS; i++) {const sp = TSP0 + i * TINT, L0 = V3(SPAWNX, FY0, LANEZ); let pts;
  if (kind[i] === 'P') {const s = peelSlot[i]; pts = [L0, V3(s.x - 0.07, FY0, LANEZ), V3(s.x, FY0, LANEZ + 0.09), V3(s.x, FY0, s.z)];}
  else if (kind[i] === 'G2') pts = [L0, V3(6.62, FY0, LANEZ), V3(6.84, FY0, 0.8)];
  else if (kind[i] === 'G3a') pts = [L0, V3(8.5, FY0, LANEZ), V3(8.74, FY0, 0.8)];
  else if (kind[i] === 'G3b') pts = [L0, V3(8.5, FY0, LANEZ), V3(8.74, FY0, 1.2)];
  else {const g = GRID[gk++]; pts = [L0, V3(LANE_END, FY0, LANEZ), V3(LANE_END, FY0, g.z), V3(g.x, FY0, g.z)];}
  TOKS.push({red: kind[i] !== 'W', path: mkPath(pts, 0.05), sp, kind: kind[i]});}
const TOKI = new THREE.InstancedMesh(tokGeo, TOKM, TOKS.length); TOKI.castShadow = true; TOKI.receiveShadow = true; TOKI.frustumCulled = false; HALL.add(TOKI);
const CW_ = new THREE.Color('#f4f2ec'), CR_ = new THREE.Color('#c0101b');
TOKS.forEach((t, i) => TOKI.setColorAt(i, t.red ? CR_ : CW_));
const TK = V3(RZ.find(q => q.r === 2 && q.c === 3).x, FY0 + TOK_H, RZ.find(q => q.r === 2 && q.c === 3).z);   // Ziel des ersten Match-Cuts
const MX = new THREE.Matrix4(), Z0 = new THREE.Matrix4().makeScale(0, 0, 0);
function tokensAt(v) {TOKS.forEach((t, i) => {let p;
  if (!t.path) p = t.at; else {const sl = TSPD * (v - t.sp); if (sl < 0.02) {TOKI.setMatrixAt(i, Z0); return;} p = pathAt(t.path, sEff(t.path, sl));}
  MX.makeTranslation(p.x, p.y, p.z); TOKI.setMatrixAt(i, MX);}); TOKI.instanceMatrix.needsUpdate = true;}
// gestrichelter Umriss um 36 Steine (21.341 nicht zugeführt)
const DASH = (() => {const x0 = 3.87, x1 = 4.0 + 8 * 0.17 + 0.13, z0 = 1.17, z1 = 1.88, r = 0.08, pts = [];
  const arc = (cx, cz, a0) => {for (let k = 0; k <= 8; k++) {const a = a0 + k / 8 * PI / 2; pts.push(V3(cx + r * Math.cos(a), 0.006, cz + r * Math.sin(a)));}};
  arc(x1 - r, z0 + r, -PI / 2); arc(x1 - r, z1 - r, 0); arc(x0 + r, z1 - r, PI / 2); arc(x0 + r, z0 + r, PI); pts.push(pts[0].clone());
  const P = mkPath(pts, 0), n = Math.floor(P.L / 0.07), m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.042, 0.003, 0.013), new THREE.MeshStandardMaterial({color: RED, roughness: 0.5}), n);
  m.frustumCulled = false; m.receiveShadow = true; const items = [];
  for (let k = 0; k < n; k++) {const s = k * P.L / n, a = pathAt(P, s), b = pathAt(P, s + 0.01); items.push({p: a, ang: Math.atan2(-(b.z - a.z), b.x - a.x), u: k / n});}
  HALL.add(m); return {m, items, n};})();
function dashAt(v) {const k = eio(seg(v, TM.n21 - 0.1, TM.n21 + 0.9)); const out = 1 - eio(seg(v, TM.andere - 0.4, TM.andere + 0.1)), Mq = new THREE.Matrix4(), Ry = new THREE.Matrix4();
  DASH.items.forEach((it, i) => {const vis = it.u < k && out > 0.01; if (!vis) {DASH.m.setMatrixAt(i, Z0); return;} Ry.makeRotationY(it.ang); Mq.makeTranslation(it.p.x, it.p.y, it.p.z).multiply(Ry).scale(V3(1, 1, out)); DASH.m.setMatrixAt(i, Mq);});
  DASH.m.instanceMatrix.needsUpdate = true;}

// ---------- Station C: 232 Koffer (je 1.000 Ausreisepflichtige), 191 mit Duldung ----------
const SCX0 = 10.75, SCZ0 = 0.62, SPX = 0.1, SPZ = 0.08, CASEH = 0.118;
const CASES = []; for (let c = 0; c < 20; c++) for (let r = 0; r < 12; r++) if (r * 20 + c < 232) CASES.push({c, r, x: SCX0 + c * SPX, z: SCZ0 + r * SPZ});
CASES.sort((a, b) => a.c - b.c || a.r - b.r); CASES.forEach((k, i) => k.dul = i < 191);
const caseBody = (() => {const nb = g => (g.index ? g.toNonIndexed() : g), parts = [nb(rbox(0.074, CASEH, 0.046, 0.009))];
  for (const x of [-0.024, -0.008, 0.008, 0.024]) for (const z of [-0.0232, 0.0232]) parts.push(nb(rbox(0.0062, CASEH * 0.78, 0.004, 0.0019)).translate(x, 0, z));
  return mergeGeometries(parts);})();
const caseExtra = (() => {const parts = [];
  for (const x of [-0.014, 0.014]) parts.push(new THREE.BoxGeometry(0.005, 0.009, 0.008).translate(x, CASEH + 0.0105, 0));
  parts.push(new THREE.BoxGeometry(0.034, 0.0055, 0.009).translate(0, CASEH + 0.0165, 0));
  parts.push(new THREE.BoxGeometry(0.05, 0.003, 0.009).translate(0, CASEH + 0.0075, -0.0165));
  for (const x of [-0.028, 0.028]) for (const z of [-0.016, 0.016]) parts.push(new THREE.CylinderGeometry(0.0065, 0.0065, 0.006, 10).rotateZ(PI / 2).translate(x, 0.0065, z));
  parts.push(new THREE.BoxGeometry(0.03, 0.006, 0.004).translate(0, CASEH * 0.62, 0.024));
  return mergeGeometries(parts.map(g => g.index ? g.toNonIndexed() : g));})();
caseBody.translate(0, CASEH / 2 + 0.006, 0);
const CASEM = phys('#ffffff', {roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.4});
const CASEI = new THREE.InstancedMesh(caseBody, CASEM, CASES.length), CASEX = new THREE.InstancedMesh(caseExtra, std('#202227', {roughness: 0.45, metalness: 0.3}), CASES.length);
for (const m of [CASEI, CASEX]) {m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; HALL.add(m);}
const NEUTRAL = ['#4a4d54', '#7c7f86', '#a7a39b', '#d3ccbf', '#e8e4dc', '#8a7d6b', '#b9b4aa', '#6b5c50', '#c4b49a'].map(c => new THREE.Color(c)), DULC = new THREE.Color('#5d82ad');
{const R = rng(77); CASES.forEach((k, i) => {k.base = NEUTRAL[Math.floor(R() * NEUTRAL.length)]; k.ry = (R() - 0.5) * 0.12; MX.makeRotationY(k.ry); MX.setPosition(k.x, 0, k.z); CASEI.setMatrixAt(i, MX); CASEX.setMatrixAt(i, MX); CASEI.setColorAt(i, k.base);});}
add(HALL, rbox(2.2, 0.004, 1.12, 0.0019), INLAY2, SCX0 + 0.95, 0.002, SCZ0 + 0.44, false);
const TMPC = new THREE.Color();
function casesAt(v) {const t0 = TM.mehr2 - 0.05;
  CASES.forEach((k, i) => {const u = k.dul ? eio(seg(v, t0 + k.c * 0.075, t0 + k.c * 0.075 + 0.5)) : 0; TMPC.copy(k.base).lerp(DULC, u); CASEI.setColorAt(i, TMPC);}); CASEI.instanceColor.needsUpdate = true;}
// Schreibtisch: Duldung, leerer Platz für den Pass, Stempel, Stift
const DESK = V3(13.62, 0, 1.0), DTOP = 0.152;
const DOC_P = V3(DESK.x - 0.02, DTOP + 0.0012, DESK.z + 0.02);
{const D = grp(HALL, DESK.x, 0, DESK.z), wood = std('#cfb593', {roughness: 0.5}), leg = std('#2e3036', {metalness: 0.5, roughness: 0.4});
  add(D, rbox(0.42, 0.012, 0.22, 0.004), wood, 0, DTOP - 0.006, 0);
  for (const [x, z] of [[-0.19, -0.09], [0.19, -0.09], [-0.19, 0.09], [0.19, 0.09]]) add(D, new THREE.CylinderGeometry(0.005, 0.005, DTOP - 0.012, 8), leg, x, (DTOP - 0.012) / 2, z);
  add(D, rbox(0.38, 0.06, 0.006, 0.002), std('#e8e4dc'), 0, DTOP - 0.045, 0.1);
  // Monitor und Tastatur auf der Rückseite
  add(D, rbox(0.11, 0.065, 0.006, 0.002), std('#1c1d21', {roughness: 0.3}), 0.08, DTOP + 0.058, -0.075).rotation.x = -0.12;
  add(D, new THREE.CylinderGeometry(0.004, 0.004, 0.025, 8), leg, 0.08, DTOP + 0.013, -0.08); add(D, rbox(0.04, 0.003, 0.025, 0.001), leg, 0.08, DTOP + 0.0015, -0.08);
  add(D, rbox(0.085, 0.05, 0.012, 0.006), std('#585b63', {roughness: 0.55}), 0.08, DTOP + 0.058, -0.069).rotation.x = -0.12;   // Gehäuserückseite zum Betrachter
  add(D, rbox(0.075, 0.003, 0.025, 0.001), std('#d9d6d0'), 0.0, DTOP + 0.0015, -0.094);   // Tastatur vor der Mitarbeiterin
  // Akten
  for (let k = 0; k < 3; k++) {const f = add(D, rbox(0.05, 0.005, 0.066, 0.001), std(['#b7c4cf', '#d4c08e', '#a9b79a'][k], {roughness: 0.8}), -0.15 + k * 0.004, DTOP + 0.0025 + k * 0.005, -0.04 + k * 0.003); f.rotation.y = (k - 1) * 0.08;}
  // Duldung (Papier mit Text, gesichtslos)
  const doc = tex(600, 848, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); g.fillStyle = '#1d1e22';
    g.font = '500 26px Poppins'; g.fillText('Bescheinigung über die Aussetzung', 44, 70); g.fillText('der Abschiebung', 44, 104);
    g.font = '800 92px "Inter Tight"'; g.fillText('DULDUNG', 44, 214); g.fillStyle = '#d9d6cf'; g.fillRect(44, 246, 180, 220); g.fillStyle = '#b9b5ad'; g.beginPath(); g.arc(134, 330, 42, 0, 7); g.fill(); g.fillRect(84, 382, 100, 84);
    g.fillStyle = '#c9c6bf'; for (let i = 0; i < 6; i++) g.fillRect(250, 256 + i * 36, 300 - (i % 3) * 50, 14); for (let i = 0; i < 7; i++) g.fillRect(44, 510 + i * 34, 510 - (i % 4) * 60, 13);
    g.strokeStyle = 'rgba(60,82,140,.75)'; g.lineWidth = 7; g.beginPath(); g.arc(440, 750, 62, 0, 7); g.stroke(); g.lineWidth = 3; g.beginPath(); g.arc(440, 750, 48, 0, 7); g.stroke();
    g.fillStyle = 'rgba(60,82,140,.75)'; g.font = '700 22px Poppins'; g.textAlign = 'center'; g.fillText('BEHÖRDE', 440, 758);});
  const dm = add(D, new THREE.PlaneGeometry(0.06, 0.0848), std('#ffffff', {map: doc, roughness: 0.85}), DOC_P.x - DESK.x, DTOP + 0.0012, DOC_P.z - DESK.z, false); dm.rotation.set(-PI / 2, 0, 0.06);
  // gestrichelter Umriss: hier fehlt der Pass
  const pp = tex(256, 352, (g, w, h) => {g.clearRect(0, 0, w, h); g.strokeStyle = RED; g.lineWidth = 9; g.setLineDash([26, 16]); g.beginPath(); g.roundRect(10, 10, w - 20, h - 20, 22); g.stroke();
    g.setLineDash([]); g.fillStyle = RED; g.font = '700 30px Poppins'; g.textAlign = 'center'; g.fillText('PASS', w / 2, h / 2 + 10);});
  const pm = add(D, new THREE.PlaneGeometry(0.03, 0.0412), new THREE.MeshStandardMaterial({map: pp, transparent: true, roughness: 0.8, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2}), 0.07, DTOP + 0.0013, 0.045, false);
  pm.rotation.set(-PI / 2, 0, -0.08);
  // Stempel und Stift
  const sp = grp(D, -0.09, DTOP, 0.06); add(sp, new THREE.CylinderGeometry(0.012, 0.013, 0.008, 20), std('#2a2c31', {roughness: 0.4}), 0, 0.004, 0); add(sp, new THREE.CylinderGeometry(0.004, 0.006, 0.022, 14), std('#8a5a3a', {roughness: 0.5}), 0, 0.019, 0);
  add(sp, new THREE.SphereGeometry(0.008, 14, 10), std('#8a5a3a', {roughness: 0.5}), 0, 0.033, 0);
  const pen = add(D, new THREE.CylinderGeometry(0.0018, 0.0018, 0.05, 10), std('#1f3a66', {roughness: 0.3, metalness: 0.3}), 0.03, DTOP + 0.002, 0.07); pen.rotation.set(0, 0, PI / 2); pen.rotation.y = 0.5;
  // Stuhl, Mitarbeiterin dahinter
  add(D, rbox(0.09, 0.012, 0.09, 0.006), std('#2b2d33'), 0.0, 0.092, -0.2); add(D, rbox(0.09, 0.1, 0.012, 0.006), std('#2b2d33'), 0.0, 0.15, -0.25);
  add(D, new THREE.CylinderGeometry(0.004, 0.004, 0.085, 8), leg, 0, 0.045, -0.2);
  const oh = makeHuman({seed: 611, top: '#6d8fa8', pants: '#2a2f3a', hairStyle: 'bun', pose: 'sit'}); for (const k of ['shL', 'shR']) oh.J[k].rotation.x = -0.72; for (const k of ['elL', 'elR']) oh.J[k].rotation.x = -0.68;
  const off = new THREE.Mesh(bake(oh), BMAT); off.position.set(0, 0, -0.2); off.rotation.y = 0.35; off.castShadow = true; D.add(off);   // Unterarme liegen auf dem Tisch
  }   // kein Besucher vor dem Tisch: er stand beim Rückzug der Kamera groß im Bild

// ---------- Station D: Säulen der Abschiebungen ----------
const YEARS = [['2021', 11982], ['2022', 12945], ['2023', 16430], ['2024', 20084], ['2025', 22787]], H1 = [['1. Hj. 2025', 11807], ['1. Hj. 2026', 9663]];
const CH_X0 = 15.05, CH_DX = 0.36, CH_Z = 1.0, BARW = 0.24, BMAX = 1.1, PLY = 0.045;
const BARS = [];
add(HALL, rbox(3.15, PLY, 0.5, 0.008), std('#f1eee8', {roughness: 0.55}), 16.35, PLY / 2, CH_Z);
const barMat = phys('#ece7df', {roughness: 0.35, clearcoat: 0.4}), barMat2 = phys('#3d434e', {roughness: 0.35, clearcoat: 0.4}), barMat3 = phys('#c9cfd8', {roughness: 0.35, clearcoat: 0.4});
const barGeo = rbox(BARW, 1, BARW, 0.012); barGeo.translate(0, 0.5, 0);
const fmt = n => n.toLocaleString('de-DE');
function mkBar(x, val, mat, yl, w = BARW) {const m = add(HALL, barGeo, mat, x, PLY, CH_Z); m.receiveShadow = false; m.scale.set(w / BARW, 0.001, 1); const h = BMAX * val / 22787;
  const vl = label3D(fmt(val), {fs: 120, w: 800, col: '#1b1b22', h: 0.06}); vl.position.set(x, PLY + h + 0.05, CH_Z); vl.material.depthTest = false; vl.renderOrder = 10; HALL.add(vl);
  const yl3 = label3D(yl, {fs: 100, w: 600, col: '#5a5d66', h: 0.042}); yl3.position.set(x, PLY / 2 + 0.002, CH_Z + 0.2511); HALL.add(yl3); yl3.material.polygonOffsetFactor = -4;
  const b = {m, h, vl, x, yl: yl3}; BARS.push(b); return b;}
YEARS.forEach(([y, v], i) => mkBar(CH_X0 + i * CH_DX, v, i === 4 ? barMat2 : barMat, y));
H1.forEach(([y, v], i) => mkBar(17.24 + i * 0.36, v, i === 1 ? barMat2 : barMat3, y.replace('1. Hj. ', 'H1 ')));
// rot gestrichelt: was dem Halbjahr 2026 gegenüber dem Halbjahr 2025 fehlt (−18 %)
const GHOST = (() => {const x = 17.6, y0 = PLY + BMAX * 9663 / 22787 + 0.002, y1 = PLY + BMAX * 11807 / 22787, zf = CH_Z + BARW / 2 + 0.004, hw = BARW / 2 - 0.002;
  const pts = [V3(x - hw, y0, zf), V3(x - hw, y1, zf), V3(x + hw, y1, zf), V3(x + hw, y0, zf)], segs = []; let L = 0;
  for (let k = 0; k < 3; k++) {const l = pts[k].distanceTo(pts[k + 1]); segs.push({a: pts[k], b: pts[k + 1], l, s0: L}); L += l;}
  const n = Math.round(L / 0.036), m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.022, 0.0062, 0.004), new THREE.MeshStandardMaterial({color: RED, roughness: 0.5, emissive: RED, emissiveIntensity: 0.2}), n), items = [];
  m.frustumCulled = false; m.castShadow = false;
  for (let k = 0; k < n; k++) {const s = (k + 0.5) * L / n, sg = segs.find(q => s <= q.s0 + q.l + 1e-9) || segs[2], p = sg.a.clone().lerp(sg.b, (s - sg.s0) / sg.l); items.push({p, ang: Math.atan2(sg.b.y - sg.a.y, sg.b.x - sg.a.x), u: k / n});}
  HALL.add(m); const fillM = new THREE.MeshStandardMaterial({color: RED, transparent: true, opacity: 0, depthWrite: false, roughness: 0.6});
  const fill = add(HALL, rbox(BARW - 0.006, y1 - y0, BARW - 0.006, 0.008), fillM, x, (y0 + y1) / 2, CH_Z, false);
  const vw = label3D('9.663', {fs: 120, w: 800, col: '#ffffff', h: 0.06}); vw.material.depthTest = false; vw.renderOrder = 11; vw.position.set(x, y0 - 0.06, CH_Z); HALL.add(vw);   // Wert wandert weiß in den Balken, damit er nicht im Fehlblock steht
  return {m, items, n, fillM, fill, top: y1, vw, k: 0};})();
function ghostAt(v) {const k = eio(seg(v, TM.fuenftel - 0.15, TM.fuenftel + 0.55)), Mq = new THREE.Matrix4();
  GHOST.items.forEach((it, i) => {if (it.u >= k) {GHOST.m.setMatrixAt(i, Z0); return;} Mq.makeRotationZ(it.ang).setPosition(it.p); GHOST.m.setMatrixAt(i, Mq);}); GHOST.m.instanceMatrix.needsUpdate = true;
  GHOST.fillM.opacity = 0.16 * k; GHOST.fill.visible = k > 0.001; GHOST.k = eio(seg(v, TM.fuenftel - 0.35, TM.fuenftel + 0.05));}
// Betrachter neben den Säulen
person(HALL, 18.05, 0.55, 0.9 - PI, {seed: 701, top: CASUAL[3], bag: 'roller', pose: 'hold'});   // rechts neben dem letzten Balken, nicht im Weg der Kamera

// ---------- Vorfeld, Flugzeuge, Fahrzeuge ----------
const apTex = tex(1024, 1024, (g, w, h) => {const R = rng(31); g.fillStyle = '#a3a39f'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {const c = 150 + Math.floor(R() * 16); g.fillStyle = `rgb(${c},${c},${c - 4})`; g.fillRect(i * 256 + 2, j * 256 + 2, 252, 252);}
  for (let i = 0; i < 7000; i++) {const c = 120 + Math.floor(R() * 70); g.fillStyle = `rgba(${c},${c},${c},${0.18 + R() * 0.2})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}
  g.globalAlpha = 0.12; g.fillStyle = '#4a4a48'; for (let i = 0; i < 9; i++) {g.beginPath(); g.ellipse(R() * w, R() * h, 20 + R() * 60, 8 + R() * 30, R() * 3, 0, 7); g.fill();}
  g.globalAlpha = 1; g.fillStyle = '#7d7d79'; for (let i = 0; i <= 4; i++) {g.fillRect(i * 256 - 1, 0, 3, h); g.fillRect(0, i * 256 - 1, w, 3);}});
apTex.wrapS = apTex.wrapT = THREE.RepeatWrapping; apTex.repeat.set(100, 100);
const ap = add(scene, new THREE.PlaneGeometry(400, 400), std('#ffffff', {map: apTex, roughness: 0.92}), 8, -0.18, WALLZ - 200, false); ap.rotation.x = -PI / 2;
for (const [z0, z1] of [[-15.5, -21], [-28, -60]]) {const gr = add(scene, new THREE.PlaneGeometry(400, z0 - z1), std('#86a067', {roughness: 0.95}), 8, -0.177, (z0 + z1) / 2, false); gr.rotation.x = -PI / 2;}
for (const [x0, z0, x1, z1] of [[-30, -3.2, 40, -3.2]]) add(scene, new THREE.BoxGeometry(x1 - x0, 0.002, 0.03), std('#f2c14e'), (x0 + x1) / 2, -0.178, z0, false);
for (const x of [19.6]) add(scene, new THREE.BoxGeometry(0.03, 0.002, 14), std('#f2c14e'), x, -0.178, -8.5, false);
function plane3D(par, o) {   // Flugzeug an Gate A, Rumpf entlang x, Bug bei +x (aus dem Stiltest)
  const g = grp(par), L = 6.6, Rr = 0.36;
  const fus = tex(2048, 512, (c, w, h) => {c.fillStyle = o.body; c.fillRect(0, 0, w, h); c.fillStyle = o.belly; c.fillRect(0, h * 0.0, w, h * 0.04); c.fillRect(0, h * 0.42, w, h * 0.16);
    c.fillStyle = o.stripe; c.fillRect(0, h * 0.075, w, h * 0.018); c.fillStyle = o.win; for (let i = 0; i < 38; i++) {const y = h * (0.2 + i * 0.019); c.beginPath(); c.ellipse(w * 0.968, y, w * 0.0042, h * 0.0062, 0, 0, 7); c.fill();}
    c.fillStyle = o.stripe; c.fillRect(w * 0.982, 0, w * 0.006, h);});
  const body = new THREE.CylinderGeometry(Rr, Rr, L, 48, 1, true); body.rotateZ(-PI / 2); add(g, body, std('#ffffff', {map: fus, roughness: 0.35}), 0, 0, 0);
  const nose = add(g, new THREE.SphereGeometry(Rr, 40, 24, 0, PI * 2, 0, PI / 2), MM(o.body, 0.35), L / 2, 0, 0); nose.rotation.z = -PI / 2; nose.scale.set(1, 1.55, 1);
  const tail = new THREE.CylinderGeometry(Rr, 0.08, 1.7, 40, 1, true); tail.rotateZ(PI / 2); add(g, tail, MM(o.body, 0.35), -L / 2 - 0.85, 0.12, 0);
  const fin = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(1.05, 0), new THREE.Vector2(0.55, 1.25), new THREE.Vector2(0.15, 1.25)]);
  const fg = new THREE.ExtrudeGeometry(fin, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.015, bevelSegments: 2}); fg.translate(-0.5, 0, -0.025); fg.scale(-1, 1, 1);
  add(g, fg, MM(o.tail, 0.35, {side: THREE.DoubleSide}), -L / 2 - 0.7, 0.3, 0);
  for (const sz of [-1, 1]) {const hs = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(0.7, 0), new THREE.Vector2(0.45, 1.1), new THREE.Vector2(0.15, 1.1)]);
    const hg = new THREE.ExtrudeGeometry(hs, {depth: 0.03, bevelEnabled: false}); hg.rotateX(sz * PI / 2); hg.scale(-1, 1, 1); add(g, hg, MM(o.body, 0.35, {side: THREE.DoubleSide}), -L / 2 - 0.85, 0.16, sz * 0.05);
    const ws = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(1.55, 0), new THREE.Vector2(0.55, 2.9), new THREE.Vector2(0.15, 2.9)]);
    const wg = new THREE.ExtrudeGeometry(ws, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 1}); wg.rotateX(sz * PI / 2); wg.scale(-1, 1, 1);
    add(g, wg, MM(o.body, 0.35, {side: THREE.DoubleSide}), 0.55, -0.2, sz * 0.2);
    const eng = grp(g, 0.25, -0.42, sz * 1.15); add(eng, new THREE.CylinderGeometry(0.17, 0.15, 0.7, 32), MM(o.engine, 0.3), 0, 0, 0).rotation.z = PI / 2;
    add(eng, new THREE.CylinderGeometry(0.13, 0.13, 0.02, 32), MM('#2a2c31', 0.5), 0.355, 0, 0).rotation.z = PI / 2; add(eng, rbox(0.4, 0.16, 0.05, 0.02), MM(o.body, 0.35), -0.05, 0.14, 0);
    add(g, new THREE.CylinderGeometry(0.02, 0.02, 0.32, 10), MM('#8a8d93', 0.3, {metalness: 0.7}), -0.1, -0.5, sz * 0.45);
    for (const dx of [-0.07, 0.07]) add(g, new THREE.CylinderGeometry(0.085, 0.085, 0.07, 20), MM('#1a1b1e', 0.8), -0.1 + dx, -0.6, sz * 0.45).rotation.x = PI / 2;}
  add(g, new THREE.CylinderGeometry(0.016, 0.016, 0.34, 10), MM('#8a8d93', 0.3, {metalness: 0.7}), L / 2 - 0.4, -0.5, 0);
  for (const dz of [-0.04, 0.04]) add(g, new THREE.CylinderGeometry(0.06, 0.06, 0.05, 20), MM('#1a1b1e', 0.8), L / 2 - 0.4, -0.6, dz).rotation.x = PI / 2;
  g.position.y = 0.66; return g;}
{const pl = plane3D(scene, {body: '#f7f7f5', belly: '#eceae6', stripe: '#6f9fd8', win: '#33404f', tail: '#6f9fd8', engine: '#eef0f2'}); pl.position.set(1.4, 0.5, -4.6);
  const jb = grp(scene, -2.4, 0.22, WALLZ - 0.1); add(jb, rbox(0.34, 0.3, 2.5, 0.04), std('#f2f1ee'), 0, 0.18, -1.25); add(jb, new THREE.CylinderGeometry(0.03, 0.03, 0.55, 10), POLE, 0, -0.25, -2.2);
  for (let k = 0; k < 6; k++) add(jb, new THREE.PlaneGeometry(0.22, 0.06), std('#9fb6cc', {roughness: 0.2}), 0.171, 0.22, -0.3 - k * 0.38, false).rotation.y = PI / 2;
  const tw = grp(scene, -6.5, -0.18, -18); add(tw, new THREE.CylinderGeometry(0.18, 0.28, 4.2, 24), std('#f6f5f2'), 0, 2.1, 0); add(tw, new THREE.CylinderGeometry(0.6, 0.45, 0.5, 24), std('#a8c0d6', {roughness: 0.2}), 0, 4.45, 0);
  add(tw, new THREE.CylinderGeometry(0.62, 0.62, 0.06, 24), std('#f6f5f2'), 0, 4.73, 0);
  add(scene, new THREE.BoxGeometry(30, 0.9, 1.6), std('#e6e3dd'), 6, 0.27, -26);}

// ---------- Station E: Sammelflug, Rumpf entlang z, Bug zum Terminal (+z), Kabine aufschneidbar ----------
const PEX = 19.6, PL = 5.9, PR = 0.4, FY = 0.78, NOSEZ = -5.0, PEZ = NOSEZ - PL / 2 - 0.62;   // Rumpfmitte
const PLANE = grp(scene, PEX, -0.18, PEZ), ROOF = grp(PLANE), CABIN = grp(PLANE);
const PBODY = std('#f6f6f4', {roughness: 0.32}), PBELLY = std('#e9e8e5', {roughness: 0.4}), PSTRIPE = std('#3d5a86', {roughness: 0.4}), PDARK = std('#22262d', {roughness: 0.25});
const ROOFM = std('#f6f6f4', {roughness: 0.32, transparent: true, opacity: 1}), ROOFDARK = std('#22262d', {roughness: 0.25, transparent: true, opacity: 1});
const half = (r, len, t0, tl, segs = 40) => {const gg = new THREE.CylinderGeometry(r, r, len, segs, 1, true, t0, tl); gg.rotateX(PI / 2); return gg;};
add(PLANE, half(PR, PL, -PI / 2, PI), new THREE.MeshStandardMaterial({color: '#f6f6f4', roughness: 0.32, side: THREE.DoubleSide}), 0, FY, 0);
add(ROOF, half(PR, PL, PI / 2, PI), ROOFM, 0, FY, 0);
for (const sx of [-1, 1]) {const a = sx > 0 ? PI / 2 - 0.14 : -PI / 2 + 0.14 - 0.06; add(PLANE, half(PR + 0.0015, PL, a, 0.06, 4), PSTRIPE, 0, FY, 0, false);}
// Kabinenfenster (gehören zum Dach)
{const n = 30, wg = rbox(0.004, 0.044, 0.03, 0.0019), wm = new THREE.InstancedMesh(wg, ROOFDARK, 2 * n); let k = 0;
  for (const sx of [-1, 1]) for (let i = 0; i < n; i++) {const y = 0.1, x = sx * Math.sqrt(PR * PR - y * y); MX.makeRotationZ(sx * Math.asin(y / PR)); MX.setPosition(x + sx * 0.0015, FY + y, PL / 2 - 0.5 - i * 0.152); wm.setMatrixAt(k++, MX);}
  ROOF.add(wm);}
// Bug mit Cockpitfenstern, Heck mit Leitwerk
{const LN = 0.86, DR = 0.1, ng = new THREE.SphereGeometry(PR, 56, 32, 0, PI * 2, 0, PI / 2); ng.rotateX(PI / 2); ng.scale(1, 1, LN / PR);
  const ps = ng.attributes.position, nn = ng.attributes.normal;
  for (let i = 0; i < ps.count; i++) {const x = ps.getX(i), y = ps.getY(i), z = ps.getZ(i), n = V3(x / (PR * PR), y / (PR * PR), z / (LN * LN)).normalize();
    nn.setXYZ(i, n.x, n.y, n.z + 2 * DR * z / (LN * LN) * n.y); ps.setY(i, y - DR * (z / LN) ** 2);}   // Spitze leicht abgesenkt, am Rumpf tangential
  for (let i = 0; i < nn.count; i++) {const n = V3(nn.getX(i), nn.getY(i), nn.getZ(i)).normalize(); nn.setXYZ(i, n.x, n.y, n.z);}
  add(PLANE, ng, PBODY, 0, FY, PL / 2);
  const surf = (lx, ly) => {const f = z => (lx * lx + (ly + DR * (z / LN) ** 2) ** 2) / (PR * PR) + (z / LN) ** 2 - 1; let a = 0, b = LN; for (let k = 0; k < 40; k++) {const m = (a + b) / 2; if (f(m) < 0) a = m; else b = m;} return a;};
  PLANE.updateMatrixWorld(true); for (const [lx, ly, ww] of [[-0.052, 0.15, 0.094], [0.052, 0.15, 0.094], [-0.15, 0.135, 0.088], [0.15, 0.135, 0.088], [-0.236, 0.11, 0.07], [0.236, 0.11, 0.07]]) {
    const lz = surf(lx, ly), y0 = ly + DR * (lz / LN) ** 2, cw = add(PLANE, rbox(ww, 0.052, 0.004, 0.008), PDARK, lx, FY + ly, PL / 2 + lz + 0.0015, false);
    const n0 = V3(lx / (PR * PR), y0 / (PR * PR), lz / (LN * LN)).normalize(), nrm = V3(n0.x, n0.y, n0.z + 2 * DR * lz / (LN * LN) * n0.y).normalize(); cw.lookAt(cw.getWorldPosition(V3(0, 0, 0)).add(nrm));}
  const tg = new THREE.CylinderGeometry(0.07, PR, 1.7, 40, 1, true); tg.rotateX(-PI / 2); const pos = tg.attributes.position;
  for (let i = 0; i < pos.count; i++) {const z = pos.getZ(i); pos.setY(i, pos.getY(i) + 0.2 * clamp((-z + 0.85) / 1.7) ** 1.6);} tg.computeVertexNormals();
  add(PLANE, tg, PBODY, 0, FY, -PL / 2 - 0.85);
  const fin = new THREE.Shape([[0, 0], [1.0, -0.08], [1.45, 1.2], [1.08, 1.2]].map(([a, b]) => new THREE.Vector2(a, b)));
  const fg = new THREE.ExtrudeGeometry(fin, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 2}); fg.translate(0, 0, -0.025); fg.rotateY(PI / 2);
  add(PLANE, fg, std('#3d5a86', {roughness: 0.35}), 0, FY + PR - 0.08, -PL / 2 - 0.25);
  for (const sx of [-1, 1]) {const hs = new THREE.Shape([[0, 0], [0, 0.62], [sx * 1.05, 0.95], [sx * 1.05, 0.62]].map(([a, b]) => new THREE.Vector2(a, b)));
    const hg = new THREE.ExtrudeGeometry(hs, {depth: 0.025, bevelEnabled: false}); hg.rotateX(-PI / 2); add(PLANE, hg, std('#f2f2f0', {roughness: 0.35, side: THREE.DoubleSide}), sx * 0.04, FY + 0.12, -PL / 2 - 0.9);
    const ws = new THREE.Shape([[0, 0], [0, 1.3], [sx * 3.0, 1.85], [sx * 3.0, 1.45]].map(([a, b]) => new THREE.Vector2(a, b)));
    const wg = new THREE.ExtrudeGeometry(ws, {depth: 0.05, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 1}); wg.rotateX(-PI / 2);
    add(PLANE, wg, std('#f2f2f0', {roughness: 0.35, side: THREE.DoubleSide}), sx * 0.2, FY - 0.3, 0.55);
    const en = grp(PLANE, sx * 1.15, FY - 0.52, 0.72); add(en, new THREE.CylinderGeometry(0.17, 0.15, 0.68, 32), std('#eef0f2', {roughness: 0.3}), 0, 0, 0).rotation.x = PI / 2;
    add(en, new THREE.CylinderGeometry(0.135, 0.135, 0.02, 32), std('#2a2c31', {roughness: 0.5}), 0, 0, 0.345).rotation.x = PI / 2; add(en, rbox(0.05, 0.16, 0.42, 0.02), std('#f2f2f0'), 0, 0.15, -0.1);
    add(PLANE, new THREE.CylinderGeometry(0.02, 0.02, 0.4, 10), MM('#8a8d93', 0.3, {metalness: 0.7}), sx * 0.42, 0.28, -0.3);
    for (const dz of [-0.07, 0.07]) add(PLANE, new THREE.CylinderGeometry(0.085, 0.085, 0.07, 20), MM('#1a1b1e', 0.8), sx * 0.42, 0.085, -0.3 + dz).rotation.z = PI / 2;}
  add(PLANE, new THREE.CylinderGeometry(0.016, 0.016, 0.33, 10), MM('#8a8d93', 0.3, {metalness: 0.7}), 0, 0.225, PL / 2 - 0.1);
  for (const dx of [-0.04, 0.04]) add(PLANE, new THREE.CylinderGeometry(0.06, 0.06, 0.05, 20), MM('#1a1b1e', 0.8), dx, 0.06, PL / 2 - 0.1).rotation.z = PI / 2;
  // offene vordere Tür (links = +x) und Treppe
  const dz = PL / 2 - 0.3, dlo = Math.acos(0.17 / PR), dhi = Math.acos(-0.19 / PR);
  add(PLANE, half(PR + 0.002, 0.16, dlo, PI / 2 - dlo, 6), std('#1b1d22', {roughness: 0.9}), 0, FY, dz, false);
  add(ROOF, half(PR + 0.002, 0.16, PI / 2, dhi - PI / 2, 6), ROOFDARK, 0, FY, dz, false);
  const ST = grp(PLANE, 0.37, 0, dz), stm = std('#e8e6e1', {roughness: 0.5, metalness: 0.3}), top = FY - 0.17, stepH = top / 12;
  add(ST, rbox(0.1, 0.012, 0.17, 0.003), stm, 0.05, top - 0.006, 0);
  for (let i = 0; i < 12; i++) add(ST, rbox(0.075, 0.008, 0.16, 0.002), stm, 0.135 + i * 0.07, top - (i + 1) * stepH + 0.004, 0);
  const a0 = V3(0.1, top, 0), a1 = V3(0.135 + 11 * 0.07 + 0.04, 0.0, 0), dir = a1.clone().sub(a0), len = dir.length(), rz = Math.atan2(-dir.x, dir.y);
  for (const z of [-0.088, 0.088]) {const sd = add(ST, new THREE.BoxGeometry(0.014, len, 0.008), stm, (a0.x + a1.x) / 2, (a0.y + a1.y) / 2 - 0.01, z); sd.rotation.z = rz;
    const rl = add(ST, new THREE.CylinderGeometry(0.0045, 0.0045, len, 8), stm, (a0.x + a1.x) / 2, (a0.y + a1.y) / 2 + 0.17, z); rl.rotation.z = rz;
    for (let k = 0; k < 4; k++) {const u = (k + 0.5) / 4, px = a0.x + dir.x * u, py = a0.y + dir.y * u; add(ST, new THREE.CylinderGeometry(0.003, 0.003, 0.17, 6), stm, px, py + 0.085, z);}
    add(ST, new THREE.CylinderGeometry(0.03, 0.03, 0.025, 14), MM('#1a1b1e', 0.8), a1.x - 0.03, 0.03, z * 1.25).rotation.x = PI / 2;}
  for (const z of [-0.088, 0.088]) add(ST, new THREE.CylinderGeometry(0.004, 0.004, 0.17, 6), stm, 0.02, top + 0.085, z);}
ROOF.traverse(m => {if (m.isMesh) m.castShadow = false;});
// Kabine: Boden, 30 Reihen à 6 Sitze, 33 Abgeschobene zwischen je zwei Polizisten, dazu 9 weitere Polizisten
const CFL = FY - 0.17;
{const fw = 2 * Math.sqrt(PR * PR - 0.17 * 0.17); add(CABIN, new THREE.PlaneGeometry(fw, PL - 0.2), std('#d5d7db', {roughness: 0.9}), 0, CFL + 0.001, -0.05, false).rotation.x = -PI / 2;
  add(CABIN, new THREE.PlaneGeometry(0.1, PL - 0.6), std('#aeb4bf', {roughness: 0.9}), 0, CFL + 0.002, -0.05, false).rotation.x = -PI / 2;}
const SEATX = [-0.275, -0.185, -0.095, 0.095, 0.185, 0.275], ROW0 = PL / 2 - 0.62, RP = 0.152;
add(CABIN, rbox(0.7, 0.25, 0.014, 0.005), std('#e9e8e5', {roughness: 0.7}), 0, CFL + 0.125, ROW0 + 0.115);   // Trennwand vor Reihe 1 (verdeckt die Beine der ersten Reihe)
{const cush = rbox(0.084, 0.02, 0.08, 0.006), back = rbox(0.084, 0.13, 0.02, 0.008), seatM = std('#8593ab', {roughness: 0.8}), headM = std('#f1f2f4', {roughness: 0.8});
  const n = 30 * 6, ci = new THREE.InstancedMesh(cush, seatM, n), bi = new THREE.InstancedMesh(back, seatM, n), hi = new THREE.InstancedMesh(new THREE.BoxGeometry(0.07, 0.03, 0.006), headM, n); let k = 0;
  for (let r = 0; r < 30; r++) for (const x of SEATX) {const z = ROW0 - r * RP; MX.makeTranslation(x, CFL + 0.085, z); ci.setMatrixAt(k, MX);
    MX.makeRotationX(-0.16); MX.setPosition(x, CFL + 0.15, z - 0.05); bi.setMatrixAt(k, MX); MX.makeRotationX(-0.16); MX.setPosition(x, CFL + 0.2, z - 0.053); hi.setMatrixAt(k, MX); k++;}
  for (const m of [ci, bi, hi]) {m.castShadow = true; m.receiveShadow = true; CABIN.add(m);}}
const SEATED = (() => {const dep = [], pol = []; let row = 0, side = 0;
  for (let i = 0; i < 33; i++) {const base = side ? 3 : 0; pol.push([row, base]); dep.push([row, base + 1]); pol.push([row, base + 2]); side ^= 1; if (!side) row++;}
  const rest = []; for (let r = row; rest.length < 9; r++) for (let s = (r === row ? 3 * side : 0); s < 6 && rest.length < 9; s++) rest.push([r, s]);
  return {dep, pol: pol.concat(rest)};})();
const VAR = (arr, specs) => {const groups = specs.map(o => ({o, list: []})); arr.forEach((p, i) => groups[i % specs.length].list.push(p)); return groups;};
const DEPV = VAR(SEATED.dep, [{seed: 801, top: '#d2c3a6', pants: '#5a5f66'}, {seed: 802, top: '#8a6a4a', pants: '#2a2f3a'}, {seed: 803, top: '#9aa58a', pants: '#3b3631'}, {seed: 804, top: '#b46a4a', pants: '#24364f', hairStyle: 'long'}, {seed: 805, top: '#e5e0d6', pants: '#4a4038'}, {seed: 806, top: '#6d8fa8', pants: '#2a2f3a', hairStyle: 'bun'}]);
const POLV = VAR(SEATED.pol, [{seed: 821, ...POLICE}, {seed: 822, ...POLICE, hairStyle: 'bun'}, {seed: 823, ...POLICE, hair: '#a8a29a'}]);
for (const g of [...DEPV, ...POLV]) {const geo = bake(makeHuman({...g.o, lod: 0.55, pose: 'sit'})), m = new THREE.InstancedMesh(geo, BMAT, g.list.length);
  g.list.forEach(([r, s], i) => {MX.makeTranslation(SEATX[s], CFL, ROW0 - r * RP - 0.012); m.setMatrixAt(i, MX);}); m.castShadow = true; m.receiveShadow = true; CABIN.add(m);}
const DEP_C = (() => {let x = 0, z = 0; SEATED.dep.forEach(([r, s]) => {x += SEATX[s]; z += ROW0 - r * RP;}); return V3(PEX + x / 33, -0.18 + CFL + 0.2, PEZ + z / 33);})();
// Polizeifahrzeuge an der Treppe
function van(x, z, ry) {const g = grp(scene, x, -0.18, z); g.rotation.y = ry; const wb = std('#f4f4f2', {roughness: 0.35}), bl = std('#2c4a8a', {roughness: 0.4});
  add(g, rbox(0.4, 0.17, 0.17, 0.03), wb, 0, 0.13, 0); add(g, rbox(0.12, 0.1, 0.16, 0.02), wb, 0.25, 0.1, 0); add(g, new THREE.BoxGeometry(0.52, 0.025, 0.172), bl, 0.04, 0.1, 0);
  add(g, rbox(0.06, 0.06, 0.15, 0.01), std('#2a3240', {roughness: 0.15}), 0.27, 0.17, 0); for (const sx of [-0.1, 0.06]) add(g, new THREE.PlaneGeometry(0.1, 0.05), std('#2a3240', {roughness: 0.15}), sx, 0.18, 0.0855, false);
  add(g, rbox(0.06, 0.012, 0.05, 0.004), glow('#4a7dff', 1.2), 0.05, 0.222, 0);
  for (const sx of [-0.12, 0.22]) for (const sz of [-0.075, 0.075]) add(g, new THREE.CylinderGeometry(0.035, 0.035, 0.03, 16), MM('#1a1b1e', 0.8), sx, 0.035, sz).rotation.x = PI / 2;}
van(PEX + 1.55, NOSEZ + 0.3, -0.25); van(PEX + 1.95, NOSEZ - 0.4, -0.15);

// ---------- Fußgänger: geschlossene Runde hinter den Stationen (nicht vor den Hauptobjekten) ----------
const LOOP = (() => {const xa = -3.2, xb = 14.2, za = -0.7, zb = -0.45, r = (zb - za) / 2, zc = (za + zb) / 2, L1 = xb - xa, La = PI * r, L = 2 * L1 + 2 * La;
  return {L, at(s) {s = ((s % L) + L) % L; if (s < L1) return {x: xa + s, z: za, h: 0}; s -= L1; if (s < La) {const a = -PI / 2 + s / r; return {x: xb + r * Math.cos(a), z: zc + r * Math.sin(a), h: -a};}
    s -= La; if (s < L1) return {x: xb - s, z: zb, h: PI}; s -= L1; const a = PI / 2 + s / r; return {x: xa + r * Math.cos(a), z: zc + r * Math.sin(a), h: -a};}};})();
const WALKERS = Array.from({length: 16}, (_, i) => {const h = makeHuman({seed: 900 + i * 13, top: CASUAL[(i * 7 + 3) % CASUAL.length], bag: i % 3 === 0 ? 'roller' : i % 3 === 1 ? 'backpack' : null, lod: 0.8});
  h.g.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = true;}}); scene.add(h.g); return {h, s0: i * LOOP.L / 16 + (i % 2) * 0.4, spd: 0.25 + (i % 4) * 0.012};});
function walkersAt(v) {for (const w of WALKERS) {const s = w.s0 + w.spd * v, p = LOOP.at(s), q = LOOP.at(s + 0.02); w.h.g.position.set(p.x, 0, p.z);
  w.h.g.rotation.y = Math.atan2(q.x - p.x, q.z - p.z); w.h.pose('walk', s / 0.3 * 2 * PI);}}

// ---------- Licht: Sonne durchs Glasdach (Schatten folgen der Kamera), Himmel, Aufhellung von vorn ----------
scene.add(new THREE.HemisphereLight('#ffffff', '#cfc5b6', 0.8));
const sun = new THREE.DirectionalLight('#fff3e2', 4.4); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.006;
Object.assign(sun.shadow.camera, {near: 1, far: 80}); scene.add(sun, sun.target);
const fill = new THREE.DirectionalLight('#eef3ff', 1.5); fill.position.set(2.5, 3.5, 8); scene.add(fill);
const SR = V3(0, 1, 0).cross(SUN_DIR).normalize(), SU = SUN_DIR.clone().cross(SR).normalize();
function sunFollow(c, halfS) {const sc = sun.shadow.camera; sc.left = -halfS; sc.right = halfS; sc.top = halfS; sc.bottom = -halfS; sc.updateProjectionMatrix();
  const tx = 2 * halfS / 4096, a = Math.round(c.dot(SR) / tx) * tx, b = Math.round(c.dot(SU) / tx) * tx, d = c.dot(SUN_DIR);
  const p = SR.clone().multiplyScalar(a).addScaledVector(SU, b).addScaledVector(SUN_DIR, d); sun.target.position.copy(p); sun.position.copy(p).addScaledVector(SUN_DIR, 40); sun.target.updateMatrixWorld();}

// ---------- Lichtstrahlen durchs Dach (additiv, weich, verblassen in Kameranähe) ----------
const shaftMat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {uCol: {value: new THREE.Color('#fff1d6')}, uOp: {value: 0.12}},
  vertexShader: 'varying vec3 vN; varying vec3 vV; varying float vL; uniform float uLen; void main(){ vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.0); vV = mv.xyz; vL = position.y; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'varying vec3 vN; varying vec3 vV; varying float vL; uniform vec3 uCol; uniform float uOp; void main(){ float f = abs(dot(normalize(vN), normalize(-vV))); float e = pow(f, 2.2); float l = smoothstep(-0.5, 0.05, vL) * (1.0 - smoothstep(0.38, 0.5, vL)); float nr = smoothstep(0.8, 2.6, length(vV)); gl_FragColor = vec4(uCol * uOp * e * l * nr, 1.0); }'});
const SHAFTS = [];
for (let x = HX0 + 0.62; x < HX1 - 0.5; x += 1.24) {if (x > -2.0 && x < 1.5) continue; const y0 = 2.75, len = 2.3, w = 0.5, geo = new THREE.CylinderGeometry(w / 2, w / 2, 1, 20, 1, true); geo.scale(1, 1, 0.3);
  const m = new THREE.Mesh(geo, shaftMat); m.scale.set(1, len, 1); const top = V3(x, y0, WALLZ + 0.05), mid = top.clone().addScaledVector(SUN_DIR, -len / 2);
  m.position.copy(mid); m.quaternion.setFromUnitVectors(V3(0, 1, 0), SUN_DIR); m.castShadow = false; m.receiveShadow = false; m.renderOrder = 5; scene.add(m); SHAFTS.push(m); NODEPTH.push(m);}

// ---------- Kamera: Einstellungen aus Schlüsseln (Ziel, Winkel, Abstand, Brennweite, Blende), monotone kubische Interpolation ----------
const FIT = [];
BOARD.group.updateMatrixWorld(true);
for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) FIT.push(BOARD.group.localToWorld(V3(x * BW / 2, y * BH / 2, 0)));
FIT.push(V3(-1.45, 0, 0.95), V3(1.45, 0, 0.95));
function fitCam(az, el, pts, band, fov = 30) {const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  const [bx0, bx1, by0, by1] = band; let t = V3(0, BY, 0), d = 9; cam.fov = fov; cam.updateProjectionMatrix();
  for (let it = 0; it < 90; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (bx1 - bx0), (y1 - y0) / (by1 - by0)), vh = 2 * d * Math.tan(cam.fov / 2 * PI / 180);
    const right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (bx0 + bx1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (by0 + by1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {t, d};}
const HOOK = fitCam(-12, 5, FIT, [64, 1016, 470, 1385]), HB = fitCam(-15.5, 6.5, FIT.slice(0, 4), [92, 988, 575, 1395]);
const K = (t, tg, az, el, d, fov = 30, ap = 0, foc = null) => ({t, tg, az, el, d, fov, ap, foc: foc || tg});
const ROW5 = boardPt(15, 5).add(V3(0, 0.0, 0)), RZC = V3(5.1, 0.02, 1.52), Z36C = V3(4.68, 0.02, 1.52), GATEC = V3(7.95, 0.2, 1.0), GRIDC = V3(9.77, 0.02, 1.0);
const SCA = V3(11.2, CASEH + 0.03, 1.06), SCC = V3(11.7, 0.07, 1.06), CHC = V3(16.25, 0.6, 1.0), H1C = V3(17.36, 0.42, 1.0), NOSE = V3(PEX, -0.18 + FY + 0.02, NOSEZ - 0.35);
// Match-Cut 1: rote Leuchte → roter Stein in gleicher Bildgröße (Abstand im Verhältnis der Radien)
const LED_R = 0.0165, D_LED = 0.44, D_TOK = D_LED * TOK_R / LED_R;
// Match-Cut 2: Stein-Raster (Abstand 0,14) → Koffer-Raster (Abstand 0,10) in gleicher Bildteilung
const D_GRID = 1.55, D_CASE = D_GRID * SPX / 0.14;
// Match-Cut 3: durchs Fenster auf den Bug → draußen auf derselben Sichtlinie, Bildgröße über die Brennweite gehalten
const CAM_IN = V3(19.3, 1.55, 4.2), NV = CAM_IN.clone().sub(NOSE), D_IN = NV.length(), NOSE_AZ = Math.atan2(NV.x, NV.z) * 180 / PI, NOSE_EL = Math.asin(NV.y / D_IN) * 180 / PI;
const FOV_IN = 14, D_OUT = 4.0, FOV_OUT = 2 * Math.atan(Math.tan(FOV_IN / 2 * PI / 180) * D_IN / D_OUT) * 180 / PI;
const T1 = TM.mehr, T2 = TM.ausreise, T3 = TM.billig;
const SHOTS = [
  // eine durchgehende Fahrt durch die Halle: Tafel → Spielsteine → Tore → Koffer → Schreibtisch → Balken → Blick aufs Flugzeug
  [K(0, HB.t, -17, 7, HB.d), K(TM.und - 0.1, HB.t, -14.5, 6, HB.d * 0.97), K(TM.hafen + 0.75, HOOK.t, -12, 5, HOOK.d), K(8.8, HOOK.t.clone().lerp(ROW5, 0.35), -9, 4, HOOK.d * 0.93), K(12.5, HOOK.t.clone().lerp(ROW5, 0.6), -6, 3.5, HOOK.d * 0.86, 30, 0),
    K(TM.fast2 + 1.45, HOOK.t.clone().lerp(ROW5, 0.7), -7.8, 4.3, HOOK.d * 0.79, 30, 0),
    // Tafel → Spielsteine: ruhige Kranfahrt nach rechts, ohne an die Schrift heranzufahren und unter den Deckenträgern
    K(15.9, V3(2.6, 0.62, 0.9), -40, 20, 6.0, 30, 0.0005), K(17.9, V3(4.8, 0.02, 1.45), -77, 37, 4.55, 30, 0.002),
    // Spielsteine hochkant: Blick von der Ausländerbehörde die Bahn entlang, die ganze 21.341-Gruppe im Bild
    K(19.6, V3(4.74, 0.02, 1.47), -78.5, 35.5, 4.6, 30, 0.002), K(TM.in21 + 0.6, V3(4.58, 0.02, 1.52), -80, 34, 4.75, 30, 0.0022), K(TM.andere - 0.5, V3(4.6, 0.02, 1.5), -81.5, 33.5, 4.7, 30, 0.0022),
    // langsam die Bahn entlang nach vorn zu den Toren
    K(TM.andere + 2.0, V3(7.0, 0.18, 0.68), -73, 30, 3.3, 30, 0.0015), K(TM.flug - 0.8, V3(7.25, 0.18, 0.68), -71, 29.5, 3.25, 30, 0.0015), K(TM.flug + 0.6, V3(8.8, 0.2, 0.7), -68, 30.5, 3.3, 30, 0.0015),
    // weiter zu den Koffern, ohne Schnitt
    K(T2 + 0.3, V3(10.4, 0.1, 1.0), -61, 37, 3.7, 30, 0.001), K(TM.n232 + 0.9, V3(11.75, 0.06, 1.06), -50, 40, 3.9, 30, 0.001), K(TM.duldung - 0.45, V3(11.82, 0.06, 1.06), -45, 38, 3.7, 30, 0.001),
    // Schreibtisch halbnah, damit der Stempel bei „ausgesetzt“ gut zu sehen ist, dann langsam auf die Duldung
    K(TM.ihre + 0.85, V3(13.6, 0.13, 1.0), -28, 30, 1.6, 30, 0.012), K(TM.pass - 0.3, DOC_P.clone().add(V3(0.03, 0.035, 0.01)), -18, 32, 0.74, 30, 0.035, DOC_P), K(TM.abgeschoben - 0.8, DOC_P.clone().add(V3(0.03, 0.035, 0.01)), -11, 30, 0.68, 30, 0.035, DOC_P),
    // Schreibtisch → Balken: die Kamera hebt sich und schaut die Reihe entlang, die Balken stehen direkt hinter dem Tisch, dann schwenkt sie auf die Balken
    K(TM.abgeschoben + 0.5, V3(14.3, 0.2, 1.0), -80, 22, 2.4, 30, 0.003), K(TM.abgeschoben + 2.2, V3(16.0, 0.55, 1.0), -52, 15, 5.0, 30, 0),
    K(TM.im - 0.2, V3(16.4, 0.55, 1.0), -32, 12, 4.8, 30, 0), K(TM.fuenftel - 0.3, V3(17.15, 0.5, 1.0), -12, 10, 5.6, 30, 0),
    K(TM.wenn + 0.3, V3(17.3, 0.62, 1.0), -8, 8, 6.0, 30, 0), K(T3, NOSE, NOSE_AZ, NOSE_EL, D_IN, FOV_IN, 0.0015)],
  [K(T3, NOSE, NOSE_AZ, NOSE_EL, D_OUT, FOV_OUT, 0), K(T3 + 2.8, NOSE.clone().add(V3(0.1, 0.06, -0.5)), -8, 14, 4.8, 34, 0), K(TM.n518 + 0.5, V3(PEX, 0.5, PEZ + 0.8), 8, 40, 8.5, 32, 0),
    K(TM.an - 1.4, V3(PEX, 0.45, PEZ + 0.9), 2, 74, 10.4, 30, 0), K(TM.an + 0.4, V3(PEX, 0.42, PEZ + 0.95), 0, 88, 10.2, 30, 0), K(TM.liegt - 0.2, V3(PEX, 0.42, PEZ + 1.0), 0, 88.5, 10.0, 30, 0),
    K(TM.schreib, V3(PEX, 0.45, PEZ + 0.35), -4, 86, 10.6, 30, 0), K(END_V, V3(PEX, 0.45, PEZ + 0.2), -9, 85, 11.6, 30, 0)]];
const SHOT_T = [0, T3, 1e9];
// monotone kubische Interpolation je Kanal (keine Überschwinger, an Einstellungsgrenzen Stillstand)
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
function camKeyAt(v) {const si = SHOT_T.findIndex((t, i) => v >= t && v < SHOT_T[i + 1]), ks = SHOTS[Math.max(0, Math.min(SHOTS.length - 1, si))], ts = ks.map(k => k.t);
  const f = g => mono(ts, ks.map(g), v);
  return {tg: V3(f(k => k.tg.x), f(k => k.tg.y), f(k => k.tg.z)), az: f(k => k.az), el: f(k => k.el), d: Math.exp(f(k => Math.log(k.d))), fov: f(k => k.fov), ap: f(k => k.ap),
    foc: V3(f(k => k.foc.x), f(k => k.foc.y), f(k => k.foc.z)), shot: si};}
const CAMQ = Q.get('cam') ? Q.get('cam').split(',').map(Number) : null;   // Prüfkamera: ?cam=x,y,z,az,el,d[,fov]
function camAt(v) {const k = camKeyAt(v); if (CAMQ) {k.tg = V3(CAMQ[0], CAMQ[1], CAMQ[2]); k.az = CAMQ[3]; k.el = CAMQ[4]; k.d = CAMQ[5]; k.fov = CAMQ[6] || 30; k.ap = 0; k.foc = k.tg;}
  const A = k.az * PI / 180, E = k.el * PI / 180;
  cam.position.copy(k.tg).add(V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)).multiplyScalar(k.d)); cam.fov = k.fov;
  cam.near = clamp(0.03 * k.d, 0.004, 0.5); cam.far = 400; cam.updateProjectionMatrix(); cam.up.set(0, 1, 0); cam.lookAt(k.tg); cam.updateMatrixWorld(); return k;}

// ---------- Nachbearbeitung ----------
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, cam));
const bokeh = new BokehPass(scene, cam, {focus: 5, aperture: 0, maxblur: 0.009}); composer.addPass(bokeh);
{const r0 = bokeh.render.bind(bokeh); bokeh.render = (...a) => {const hid = NODEPTH.filter(o => o.visible), bg = scene.background; hid.forEach(o => o.visible = false); scene.background = null;
  r0(...a); hid.forEach(o => o.visible = true); scene.background = bg;};}
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.09 + 0.5 - 0.012, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.08); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }'}));
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.9; vg.uniforms.darkness.value = 0.75; composer.addPass(vg);}

// ---------- Overlay ----------
document.body.classList.add('light');
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src');
const HEAD = [[-1, TM.j2025 - 0.3, 'num', '59 %<small>der geplanten Abschiebungen sind 2025 <b style="color:#E01E2B;font-weight:600">gescheitert</b></small>'],
  [TM.j2025 - 0.05, TM.fast2 - 0.25, 'num', '58.795<small>Rückführungen hat die Bundespolizei 2025 geplant</small>'],
  [TM.fast2 - 0.05, 13.3, 'num', '34.848<small>davon sind gescheitert</small>'],   // endet, bevor die Tafel bei der Fahrt auf die Leuchte unter die Zahl wächst
  [T1 + 0.35, TM.in21 - 0.25, 'num', '33.031<small>scheiterten schon vor der Übergabe an die Bundespolizei</small>'],
  [TM.in21 - 0.05, TM.andere - 0.3, 'num', '21.341<small>Personen wurden gar nicht erst zur Bundespolizei gebracht</small>'],
  [TM.andere + 1.9, T2 - 0.4, 'title', 'Kurz vor<br>dem Abflug<small>464 scheiterten bei der Übergabe, 1.353 danach</small>'],
  [T2 + 0.35, TM.mehr2 - 0.25, 'num', '232.067<small>Menschen waren Ende 2025 ausreisepflichtig</small>'],
  [TM.mehr2 - 0.05, TM.ihre - 0.3, 'num', '82 %<small>von ihnen hatten eine Duldung</small>'],
  [TM.ihre - 0.05, TM.abgeschoben - 0.3, 'title', 'Duldung<small>Die Abschiebung ist ausgesetzt, oft weil ein Pass fehlt</small>'],
  [TM.abgeschoben - 0.05, TM.im - 0.3, 'num', '22.787<small>Abschiebungen 2025, das fünfte Jahr in Folge mehr</small>'],
  [TM.im - 0.05, TM.wenn - 0.3, 'num', '9.663<small>im ersten Halbjahr 2026, fast ein Fünftel weniger</small>'],
  [T3 + 0.25, TM.n518 - 0.3, 'title', 'Sammelflug<br>Leipzig – Pakistan<small>Mai 2026</small>'],
  [TM.n518 - 0.05, TM.an - 0.3, 'num', '518.000 €<small>bezahlt von der EU-Grenzschutzagentur Frontex</small>'],
  [TM.an - 0.05, TM.liegt - 0.3, 'num', '33 + 75<small>Abgeschobene und Bundespolizisten an Bord</small>'],
  [TM.liegt - 0.05, OUT0 + 0.3, 'title', 'Bei der Abschiebung selbst oder schon davor?<small>Schreib deine Meinung in die Kommentare.</small>']];
const mkLab = (html, cls = '') => {const d = document.createElement('div'); d.className = 'lab ' + cls; d.innerHTML = html; $('ov').appendChild(d); return d;};
const RD = '<i style="background:#E01E2B"></i>';
const LAB = {grund: mkLab(RD + 'Gründe nicht erfasst'), pap: mkLab(RD + 'ungültige Papiere'), med: mkLab(RD + 'medizinische Gründe'), bef: mkLab(RD + 'Beförderung verweigert'),
  dul: mkLab('<i style="background:#5d82ad"></i>Duldung'), ohne: mkLab('<i style="background:#8a8d93"></i>ohne Duldung'), pass: mkLab('Pass fehlt'),
  cta: mkLab('<i class="plus">+</i>Folgen', 'cta'), m18: mkLab('−18 %', 'm18'), dep: mkLab('<i style="background:#d2c3a6"></i>33 Abgeschobene'), pol: mkLab('<i style="background:#1f2b44"></i>75 Bundespolizisten')};
const _wp = V3(0, 0, 0), edgeFade = o => {o.getWorldPosition(_wp).project(cam); const x = (_wp.x + 1) / 2 * W, y = (1 - _wp.y) / 2 * H; return seg(Math.min(x, W - x), 45, 140) * (1 - seg(y, 1330, 1395)) * (_wp.z < 1 ? 1 : 0);};
function place(d, p, a, dy = 44, al = 'c') {const q = p.clone().project(cam), x = (q.x + 1) / 2 * W, y = (1 - q.y) / 2 * H;
  a *= (1 - seg(y - dy, 1290, 1370)) * seg(Math.min(x, W - x), 20, 90);   // nie in die Untertitelzeile oder über den Bildrand rutschen
  d.style.visibility = a > 0.002 ? 'visible' : 'hidden'; if (a <= 0.002) return;
  const w = d.offsetWidth, off = al === 'l' ? w - 34 : al === 'r' ? 34 : w / 2;
  const x0 = clamp(x - off, 50, W - 50 - w); d.style.setProperty('--px', (x - x0) + 'px');
  const ly = dy + 10 * (1 - a); d.style.setProperty('--lh', ly + 'px');
  d.style.opacity = a; d.style.transform = `translate(${x0}px, ${y - d.offsetHeight - ly}px)`;}
const SRCS = [[2.5, T2 - 0.3, 'Quelle: Bundespolizei, Bundesregierung · Stand 2025 · Modell vereinfacht'], [T2, TM.abgeschoben - 0.3, 'Quelle: BT-Drucksache 21/7371 · Stand Ende 2025 · Modell vereinfacht'],
  [TM.abgeschoben, T3 - 0.3, 'Quelle: Bundestag (hib 112/2026, BT-Drs. 21/7637) · Modell vereinfacht'], [T3, OUT0, 'Quelle: BT-Drucksache 21/5562 · Modell vereinfacht']];
const SUBS = (() => {const groups = [['', 6], ['', 3], ['Und meistens nicht am Flughafen.', 5], ['2025 hat die Bundespolizei', 4],
  ['knapp 59.000 Rückführungen geplant.', 4], ['Fast 35.000 davon sind gescheitert.', 5], ['Mehr als 33.000 scheitern schon,', 5], ['bevor die Polizei die Person überhaupt übernimmt.', 7],
  ['In über 21.000 Fällen wurde sie', 6], ['gar nicht erst zur Bundespolizei gebracht,', 6], ['und warum, erfasst die Bundesregierung nicht.', 6], ['Andere scheitern erst kurz vor dem Abflug,', 7],
  ['zum Beispiel an ungültigen Papieren,', 5], ['aus medizinischen Gründen', 3], ['oder weil die Fluggesellschaft', 4], ['die Beförderung verweigert.', 3], ['Ausreisepflichtig waren Ende 2025', 4],
  ['rund 232.000 Menschen.', 3], ['Mehr als vier von fünf hatten aber eine Duldung.', 9], ['Ihre Abschiebung ist also ausgesetzt,', 5], ['oft weil ein Pass fehlt', 5], ['oder das Herkunftsland sie nicht zurücknimmt.', 6],
  ['Abgeschoben wurden 2025 insgesamt', 4], ['22.787 Menschen,', 2], ['das fünfte Jahr in Folge mehr.', 6], ['Im ersten Halbjahr 2026', 4], ['waren es aber nur noch 9.663,', 6], ['fast ein Fünftel weniger.', 4],
  ['Wenn du solche Zahlen öfter sehen willst,', 7], ['folg uns.', 2], ['Billig ist eine Abschiebung übrigens nicht:', 6], ['Ein Sammelflug von Leipzig nach Pakistan', 6], ['kostete im Mai 518.000 Euro,', 5],
  ['bezahlt von der EU-Grenzschutzagentur Frontex.', 5], ['An Bord waren 33 Menschen', 5], ['und 75 Bundespolizisten.', 3], ['Liegt das Problem bei den Abschiebungen selbst', 7], ['oder schon davor?', 3],
  ['Schreib deine Meinung in die Kommentare.', 6]];
  let i = 0; const out = groups.map(([txt, n]) => {const a = WORDS[i].start + VO, b = WORDS[Math.min(WORDS.length, i + n) - 1].end + VO; i += n; return [a - 0.05, b + 0.25, txt];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < 0.15 ? all[k + 1][0] : s[1], s[2]] : s);
  if (i !== WORDS.length) console.error('Untertitel: Wortzahl', i, WORDS.length); return out;})();
window.SUBS = SUBS;
let lastSub = '', lastSrc = '', lastHead = '', lastKind = '';
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; for (const ch of 'function') LETX.push(LX + endG.measureText('function'.slice(0, LETX.length)).width);
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.6 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = backC(seg(u, 1.28, 1.62), 1.9), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = RED; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = RED; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ---------- setT(v) ----------
function setT(v) {
  const k = camAt(v);
  sunFollow(k.tg, clamp(k.d * 0.8, 2.2, 18));
  if (k.ap > 1e-5 && !Q.has('noap')) {bokeh.enabled = true; bokeh.uniforms.nearClip.value = cam.near; bokeh.uniforms.farClip.value = cam.far; bokeh.uniforms.focus.value = cam.position.distanceTo(k.foc); bokeh.uniforms.aperture.value = k.ap;} else bokeh.enabled = false;
  BOARD.setT(v); tokensAt(v); dashAt(v); casesAt(v); walkersAt(v); ghostAt(v);
  {const pu = Math.sin(PI * seg(v, TM.scheitern, TM.scheitern + 0.5)); if (pu > 0) for (const l of BOARD.leds) l.m.emissiveIntensity *= 1 + 1.6 * pu;}
  $('shade2').style.opacity = eio(seg(v, TM.andere - 0.4, TM.andere + 0.2)) * (1 - eio(seg(v, TM.ihre - 0.2, TM.ihre + 0.4)));
  // Säulen wachsen nacheinander, die Halbjahre später
  BARS.forEach((b, i) => {const t0 = i < 5 ? TM.abgeschoben + 0.2 + i * 0.32 : TM.im + 0.2 + (i - 5) * 0.45, e = backC(seg(v, t0, t0 + 0.85), 0.6); b.m.scale.y = Math.max(0.001, b.h * e); b.m.visible = e > 0.001;
    b.vl.position.y = PLY + b.h * e + 0.045; b.vl.quaternion.copy(cam.quaternion); b.vl.material.opacity = seg(v, t0 + 0.5, t0 + 0.8) * (i === 6 ? 1 - GHOST.k : 1); b.vl.visible = b.vl.material.opacity > 0.01;});
  for (const b of BARS) for (const o of [b.vl, b.yl]) if (o.visible !== false) {const e = edgeFade(o); if (o === b.yl) {o.material.opacity = e; o.visible = e > 0.01;} else {o.material.opacity *= e; o.visible = o.material.opacity > 0.01;}}
  GHOST.vw.quaternion.copy(cam.quaternion); GHOST.vw.material.opacity = GHOST.k * edgeFade(GHOST.vw); GHOST.vw.visible = GHOST.vw.material.opacity > 0.01;
  // Dach der Kabine hebt sich ab
  const ro = eio(seg(v, TM.an - 1.2, TM.an - 0.1)); ROOF.position.y = 1.2 * ro; ROOFM.opacity = ROOFDARK.opacity = 1 - ro; ROOF.visible = ro < 0.995; ROOFM.depthWrite = ROOFDARK.depthWrite = ro < 0.02;
  CABIN.visible = ro > 0.001 || v > TM.an + 3;
  // Kopfzeile oben
  const hh = HEAD.find(q => v >= q[0] && v < q[1]);
  for (const [el, kd] of [[numEl, 'num'], [titleEl, 'title']]) {if (hh && hh[2] === kd) {if (el.dataset.h !== hh[3]) {el.innerHTML = hh[3]; el.dataset.h = hh[3];}
    const i_ = eo(seg(v, hh[0], hh[0] + 0.35)), o_ = eio(seg(v, hh[1] - 0.3, hh[1])); el.style.opacity = i_ * (1 - o_); el.style.transform = `translateY(${12 * (1 - i_) - 12 * o_}px)`;} else el.style.opacity = 0;}
  // Etiketten
  scene.updateMatrixWorld();
  place(LAB.grund, V3(4.68, 0.03, 1.88), eo(seg(v, TM.warum - 0.1, TM.warum + 0.25)) * (1 - eio(seg(v, TM.andere - 0.4, TM.andere - 0.1))));
  place(LAB.pap, V3(6.84, 0.03, 0.8), eo(seg(v, TM.papiere - 0.05, TM.papiere + 0.3)) * (1 - eio(seg(v, TM.medi - 0.4, TM.medi - 0.12))), 44, 'r');
  place(LAB.med, V3(6.84, 0.03, 0.8), eo(seg(v, TM.medi - 0.05, TM.medi + 0.3)) * (1 - eio(seg(v, TM.flug - 0.75, TM.flug - 0.45))), 44, 'r');
  place(LAB.bef, V3(8.74, 0.03, 0.8), eo(seg(v, TM.flug - 0.05, TM.flug + 0.3)) * (1 - eio(seg(v, TM.flug + 1.0, TM.flug + 1.3))), 44, 'l');
  place(LAB.dul, V3(SCX0 + 0.75, CASEH + 0.08, SCZ0 + 0.44), eo(seg(v, TM.mehr2 + 0.9, TM.mehr2 + 1.2)) * (1 - eio(seg(v, TM.ihre + 0.2, TM.ihre + 0.5))), 44);
  place(LAB.ohne, V3(SCX0 + 1.8, CASEH + 0.08, SCZ0 + 0.4), eo(seg(v, TM.mehr2 + 1.2, TM.mehr2 + 1.5)) * (1 - eio(seg(v, TM.ihre + 0.2, TM.ihre + 0.5))), 44);
  place(LAB.pass, V3(DESK.x + 0.07, DTOP + 0.01, DESK.z + 0.045), eo(seg(v, TM.pass - 0.05, TM.pass + 0.3)) * (1 - eio(seg(v, TM.abgeschoben - 0.6, TM.abgeschoben - 0.3))), 44);
  place(LAB.m18, V3(17.6, GHOST.top + 0.06, CH_Z), eo(seg(v, TM.fuenftel - 0.1, TM.fuenftel + 0.25)) * (1 - eio(seg(v, TM.wenn + 0.3, TM.wenn + 0.6))), 14);
  {const a = eo(seg(v, TM.folg - 0.15, TM.folg + 0.2)) * (1 - eio(seg(v, TM.uns + 0.5, TM.uns + 0.8))), c = LAB.cta, pop = backC(seg(v, TM.folg - 0.15, TM.folg + 0.3), 1.6);
    c.style.visibility = a > 0.002 ? 'visible' : 'hidden'; c.style.opacity = a; c.style.setProperty('--px', '-999px');
    c.style.transform = `translate(${(W - c.offsetWidth) / 2}px, ${1185 - 16 * (1 - a)}px) scale(${0.85 + 0.15 * pop})`;}
  place(LAB.dep, DEP_C.clone().add(V3(0.0, 0, 0.6)), eo(seg(v, TM.n33 - 0.05, TM.n33 + 0.3)) * (1 - eio(seg(v, TM.liegt + 0.5, TM.liegt + 0.8))), 44, 'r');
  place(LAB.pol, DEP_C.clone().add(V3(0.0, 0, -0.6)), eo(seg(v, TM.n75 - 0.05, TM.n75 + 0.3)) * (1 - eio(seg(v, TM.liegt + 0.5, TM.liegt + 0.8))), 44, 'l');
  // Untertitel und Quelle
  const si = SUBS.findIndex(q => v >= q[0] && v < q[1]), sb = SUBS[si], st_ = sb ? sb[2] : '';
  const jA = sb && si > 0 && sb[0] - SUBS[si - 1][1] < 0.001, jB = sb && si < SUBS.length - 1 && SUBS[si + 1][0] - sb[1] < 0.001; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? (jA ? 1 : seg(v, sb[0], sb[0] + 0.15)) * (jB ? 1 : 1 - seg(v, sb[1] - 0.12, sb[1])) : 0;
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]), rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? seg(v, r_[0], r_[0] + 0.3) * (1 - seg(v, r_[1] - 0.3, r_[1])) : 0;
  outro(v);
  return k;}

// ---------- Render-Vertrag ----------
const FPSQ = +(Q.get('fps') || 30);
window.TOTAL = Math.round(END_V * FPSQ);
window.TM = TM; window.FLAPS = BOARD.events(); window.setT = setT; window.DBG = {renderer, scene, cam, THREE, camKeyAt, TOKS, SHOTS};
window.renderFrame = f => {setT(f / FPSQ); composer.render();};
// ?thumb: nur Tafel und Check-in (Station A) auf einem Terrazzo-Sockel, freigestellt (für thumbs/modell_render.mjs)
if (Q.has('thumb')) {scene.background = null; scene.fog = null; const bx = new THREE.Box3(), c = V3(0, 0, 0);
  for (const o of HALL.children) {if (o === BOARD.group) continue; bx.setFromObject(o); if (bx.isEmpty()) {o.visible = false; continue;} bx.getCenter(c);
    if (c.x < -2.8 || c.x > 2.8 || c.z < -0.4 || c.z > 2.5 || bx.max.y > 3.0 || bx.max.x - bx.min.x > 4 || bx.max.y < 0.004) o.visible = false;}
  for (const o of scene.children) if (!o.isLight && o !== HALL && o !== sun.target) o.visible = false;
  for (const o of [TOKI, DASH.m, CASEI, CASEX]) o.visible = false;
  // statt der Seile zur Decke: zwei schlanke Stelen tragen die Tafel
  for (const sx of [-1, 1]) {add(HALL, new THREE.CylinderGeometry(0.014, 0.014, BY - BH / 2 + 0.06, 16), std('#3a3d44', {metalness: 0.6, roughness: 0.35}), sx * (BW / 2 - 0.3), (BY - BH / 2 + 0.06) / 2, -0.05);
    add(HALL, new THREE.CylinderGeometry(0.05, 0.055, 0.012, 24), std('#3a3d44', {metalness: 0.6, roughness: 0.35}), sx * (BW / 2 - 0.3), 0.006, -0.05);}
  const tb = terr.clone(); tb.repeat.set(5.7 / 2.8, 2.95 / 2.8); tb.needsUpdate = true;
  add(HALL, rbox(5.7, 0.12, 2.95, 0.025), [std('#d6d0c6', {roughness: 0.7}), std('#d6d0c6', {roughness: 0.7}), std('#ffffff', {map: tb, roughness: 0.42}), std('#d6d0c6', {roughness: 0.7}), std('#d6d0c6', {roughness: 0.7}), std('#d6d0c6', {roughness: 0.7})], 0, -0.06, 1.0);}
setT(Q.has('t') ? +Q.get('t') : 1.6); composer.render();
window.ready = true;
