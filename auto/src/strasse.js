// „Was kostet dein Auto wirklich im Monat?“ – eine Straße mit vier Stationen (29.11.2026). Kein Knete-Look, drei Looks zur Auswahl.
// Die Straße läuft in die Tiefe (von vorn nach hinten), die Stationen liegen abwechselnd links und rechts, damit sich nichts verdeckt:
// Tankstelle (links vorn), Versicherung (rechts), Werkstatt (links), Autohaus (rechts hinten). Ein Kompaktwagen ohne Logo fährt von Station zu Station
// und zieht die rote Navi-Route hinter sich her (roter Faden). Seite: strasse.html?s=1|2|3 (1 Morgen-Miniatur, 2 Nacht, 3 Wintermorgen), &view=0..5 Testbild.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {HorizontalTiltShiftShader} from 'three/addons/shaders/HorizontalTiltShiftShader.js';
import {VerticalTiltShiftShader} from 'three/addons/shaders/VerticalTiltShiftShader.js';

const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 1), VIEW = +(Q.get('view') ?? 0);
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u);
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '800 96px "Inter Tight"'].map(f => document.fonts.load(f)));
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const NIGHT = STYLE === 2, SNOW = STYLE === 3;

// ------------------------------------------------------------------ renderer and helpers
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 0.5, 400);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const add = (par, geo, m, x = 0, y = 0, z = 0, sh = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const rb = (w, h, d, r = 0.05) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const MC = new Map(); const M = (c, o = {}) => {const k = c + JSON.stringify(o, (key, val) => val && val.isTexture ? val.uuid : val); if (!MC.has(k)) MC.set(k, new THREE.MeshStandardMaterial({color: c, roughness: 0.72, ...o})); return MC.get(k);};
const tex = (w, h, draw, rep) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);} return t;};
const noise = (w, amp, n = 4000) => {const t = tex(w, w, (g) => {g.fillStyle = '#808080'; g.fillRect(0, 0, w, w); for (let i = 0; i < n; i++) {const v = R() < 0.5 ? 255 : 0;
  g.fillStyle = `rgba(${v},${v},${v},${amp})`; g.fillRect(R() * w, R() * w, 1 + R() * 2, 1 + R() * 2);}}, [1, 1]); t.colorSpace = THREE.NoColorSpace; return t;};
const NZ = noise(256, 0.18), NZF = noise(512, 0.35, 30000);
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const glow = (c, i) => new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: i, roughness: 0.4});
const EMIT = []; const emitM = (c, day, night) => {const m = glow(c, NIGHT ? night : day); EMIT.push(m); return m;};
const pic = (w, h, draw, o = {}) => M(0xffffff, {map: tex(w, h, draw), roughness: o.r ?? 0.6, ...(o.emissive ? {emissive: 0xffffff, emissiveMap: tex(w, h, draw), emissiveIntensity: o.emissive} : {})});
const LIGHTS = []; const lamp = (par, x, y, z, c, I, dist = 9) => {const p = new THREE.PointLight(c, NIGHT ? I : (SNOW ? I * 0.25 : 0), dist, 1.7); p.position.set(x, y, z); par.add(p); LIGHTS.push(p); return p;};

// ------------------------------------------------------------------ looks
const LOOK = {
  1: {bg: 0xeadbc4, slab: 0xc9ad86, slabTop: 0xcdb493, exp: 0.95, env: 0.35, hemi: [0xfff0dc, 0xc9b498, 0.55], sun: [0xffd9a8, 4.4, 34, 52], grass: 0x8dbb58, asph: '#6d7077', walk: '#d6d0c6'},
  2: {bg: 0x0a0c14, slab: 0x1a1c26, slabTop: 0x23262f, exp: 1.15, env: 0.06, hemi: [0x5d70a8, 0x15131c, 0.22], sun: [0x8ea6ff, 0.55, 48, -40], grass: 0x4c6a45, asph: '#3e4047', walk: '#8d8a86'},
  3: {bg: 0xd3dbe5, slab: 0xaeb9c7, slabTop: 0xe9edf2, exp: 0.95, env: 0.45, hemi: [0xe6eefa, 0x9aa6b6, 0.8], sun: [0xffc58a, 2.6, 14, 58], grass: 0xf3f6fa, asph: '#4c4f57', walk: '#cfd3d8'}}[STYLE];
renderer.toneMappingExposure = LOOK.exp; scene.background = new THREE.Color(LOOK.bg); scene.environmentIntensity = LOOK.env;
scene.add(new THREE.HemisphereLight(...LOOK.hemi));

// ------------------------------------------------------------------ ground: road along z, sidewalks, lots, grass
const X0 = -18, X1 = 18, Z0 = -28, Z1 = 28, RW = 3.5, SW = 2.0;
const WORLD = new THREE.Group(); scene.add(WORLD);
add(WORLD, new THREE.BoxGeometry(X1 - X0, 1.2, Z1 - Z0), [M(LOOK.slab), M(LOOK.slab), M(LOOK.slabTop), M(LOOK.slab), M(LOOK.slab), M(LOOK.slab)], 0, -0.6, 0);
const asphT = tex(512, 512, (g, w, h) => {g.fillStyle = LOOK.asph; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) {const v = R() < 0.5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},${0.04 + R() * 0.06})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}
  for (let i = 0; i < 6; i++) {g.strokeStyle = 'rgba(20,20,24,0.25)'; g.lineWidth = 1 + R() * 2; g.beginPath(); let x = R() * w, y = R() * h; g.moveTo(x, y); for (let k = 0; k < 8; k++) {x += (R() - 0.5) * 60; y += R() * 40; g.lineTo(x, y);} g.stroke();}}, [3, 12]);
const asphM = M(0xffffff, {map: asphT, roughness: NIGHT || SNOW ? 0.45 : 0.85, bumpMap: NZ, bumpScale: 0.3});
const paverT = (base, n = 6) => tex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); const s = w / n;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {const k = 0.93 + R() * 0.12; g.fillStyle = `rgba(${k > 1 ? 255 : 0},${k > 1 ? 255 : 0},${k > 1 ? 255 : 0},${Math.abs(k - 1) * 0.6})`; g.fillRect(x * s, y * s, s, s);}
  g.strokeStyle = 'rgba(60,55,50,0.35)'; g.lineWidth = 2; for (let i = 0; i <= n; i++) {g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, h); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke();}});
const walkT = paverT(LOOK.walk); walkT.wrapS = walkT.wrapT = THREE.RepeatWrapping;
const grassM = M(LOOK.grass, {roughness: SNOW ? 0.8 : 0.95, bumpMap: NZF, bumpScale: SNOW ? 0.4 : 1.2});
const lotM = M(0xffffff, {map: tex(512, 512, (g, w, h) => {g.fillStyle = NIGHT ? '#4a4c52' : (SNOW ? '#62656c' : '#7b7e84'); g.fillRect(0, 0, w, h); for (let i = 0; i < 7000; i++) {const v = R() < 0.5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},${0.05})`; g.fillRect(R() * w, R() * h, 2, 2);}}, [4, 4]), roughness: SNOW ? 0.5 : 0.85});
const plane = (par, x0, x1, z0, z1, m, y = 0.0, rep = null) => {const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-PI / 2); const o = add(par, g, m, (x0 + x1) / 2, y, (z0 + z1) / 2, false);
  if (rep && m.map) {const mm = m.clone(); mm.map = m.map.clone(); mm.map.repeat.set((x1 - x0) / rep, (z1 - z0) / rep); mm.map.needsUpdate = true; o.material = mm;} return o;};
plane(WORLD, X0, X1, Z0, Z1, grassM, 0.005);
plane(WORLD, -RW, RW, Z0, Z1, asphM, 0.02);
const walkM = M(0xffffff, {map: walkT, roughness: SNOW ? 0.6 : 0.8});
for (const s of [-1, 1]) {plane(WORLD, s < 0 ? -RW - SW : RW, s < 0 ? -RW : RW + SW, Z0, Z1, walkM, 0.12, 1.2);
  add(WORLD, new THREE.BoxGeometry(0.16, 0.14, Z1 - Z0), M(0xb9b6b0, {roughness: 0.8}), s * (RW + 0.08), 0.07, 0);}   // curbs
add(WORLD, new THREE.BoxGeometry(SW * 2 + RW * 2, 0.12, 0.01), M(LOOK.slab), 0, 0.06, Z1);   // closes the walkway edge
// lane markings: dashed centre line, solid edge lines, a zebra crossing
const paint = M(SNOW ? 0xe8ecf0 : 0xf2f0ea, {roughness: 0.6});
for (let z = Z0 + 1; z < Z1 - 1; z += 4) add(WORLD, new THREE.BoxGeometry(0.14, 0.01, 2.2), paint, 0, 0.026, z + 1.1, false);
for (const s of [-1, 1]) add(WORLD, new THREE.BoxGeometry(0.12, 0.01, Z1 - Z0 - 0.4), paint, s * (RW - 0.3), 0.026, 0, false);
for (let i = 0; i < 7; i++) add(WORLD, new THREE.BoxGeometry(0.55, 0.012, 3.0), paint, -RW + 0.55 + i * 1.0, 0.027, -0.8, false);
if (SNOW) {for (const s of [-1, 1]) {const g = new THREE.BoxGeometry(0.5, 0.08, Z1 - Z0); add(WORLD, g, M(0xf6f8fb, {roughness: 0.85, bumpMap: NZF, bumpScale: 0.6}), s * (RW - 0.25), 0.05, 0, false);}}
// manhole covers
for (const [x, z] of [[1.8, 12], [-1.5, -10], [1.6, -22]]) add(WORLD, new THREE.CylinderGeometry(0.35, 0.35, 0.02, 24), M(0x3a3b3f, {roughness: 0.5, metalness: 0.4}), x, 0.03, z, false);

// ------------------------------------------------------------------ people (same build as in the Kinderzimmer video)
const SKIN = [0xf1c8a6, 0xd8a47f, 0x9c6b4e];
const P = {hip: 0.95, thigh: 0.44, shin: 0.44, foot: 0.07, torso: 0.6, sw: 0.4, hw: 0.1, limb: 0.06, upper: 0.32, fore: 0.29, head: 0.12, neck: 0.07, depth: 0.22};
function human(par, x, z, ry, o) {const G = grp(par, x, 0.12, z, ry), HP = grp(G, 0, P.hip, 0);
  const skin = M(o.skin ?? SKIN[0], {roughness: 0.6}), shirt = M(o.shirt, {roughness: 0.85}), pants = M(o.pants, {roughness: 0.85}), shoe = M(o.shoes ?? 0x2a2a2e, {roughness: 0.6}), hair = M(o.hair ?? 0x3b2a20, {roughness: 0.75});
  const legs = [-1, 1].map(s => {const L = grp(HP, s * P.hw, 0, 0); add(L, new THREE.CapsuleGeometry(P.limb * 1.15, P.thigh, 6, 12), pants, 0, -P.thigh / 2, 0);
    const K = grp(L, 0, -P.thigh, 0); add(K, new THREE.CapsuleGeometry(P.limb, P.shin, 6, 12), pants, 0, -P.shin / 2, 0);
    const F = grp(K, 0, -P.shin, 0); add(F, rb(P.limb * 2.3, P.foot, P.limb * 3.9, P.foot * 0.45), shoe, 0, -P.foot / 2, P.limb * 0.8); return {L, K, F};});
  add(HP, new THREE.SphereGeometry(P.sw * 0.42, 16, 12), pants, 0, 0.01, 0).scale.set(1, 0.55, P.depth / (P.sw * 0.84));
  const TJ = grp(HP, 0, 0, 0);
  {const prof = [[0, 0.78], [0.1, 0.82], [0.35, 0.78], [0.6, 0.86], [0.82, 0.92], [0.93, 0.8], [0.985, 0.48], [1, 0.05]].map(([y, r]) => new THREE.Vector2(r * P.sw / 2, y * P.torso));
    add(TJ, new THREE.LatheGeometry(prof, 24), shirt, 0, 0, 0).scale.z = P.depth / (P.sw * 0.92);
    if (o.vest) add(TJ, new THREE.LatheGeometry(prof.map(v => new THREE.Vector2(v.x * 1.04, v.y * 0.98)), 24), M(o.vest, {roughness: 0.8}), 0, 0.01, 0).scale.z = P.depth / (P.sw * 0.92);}
  add(TJ, new THREE.CylinderGeometry(P.head * 0.32, P.head * 0.36, P.neck + 0.05, 12), skin, 0, P.torso + P.neck / 2 - 0.01, 0);
  const HJ = grp(TJ, 0, P.torso + P.neck + P.head * 0.92, 0), h = P.head;
  add(HJ, new THREE.SphereGeometry(h, 24, 18), skin).scale.set(1, 1.06, 0.97);
  for (const s of [-1, 1]) add(HJ, new THREE.SphereGeometry(h * 0.1, 10, 8), M(0x2a2228, {roughness: 0.3}), s * h * 0.34, h * 0.03, h * 0.9, false).scale.set(1, 1.15, 0.6);
  add(HJ, new THREE.SphereGeometry(h * 1.05, 24, 14, 0, PI * 2, 0, PI * 0.5), hair, 0, h * 0.04, -h * 0.06).rotation.x = -0.3;
  if (o.cap) {add(HJ, new THREE.SphereGeometry(h * 1.08, 20, 12, 0, PI * 2, 0, PI * 0.45), M(o.cap), 0, h * 0.1, 0); add(HJ, rb(h * 1.4, h * 0.08, h * 0.9, 0.01), M(o.cap), 0, h * 0.45, h * 0.75);}
  const arms = [-1, 1].map(s => {const S = grp(TJ, s * (P.sw / 2 - P.limb * 0.2), P.torso - P.limb * 1.7, 0); add(S, new THREE.SphereGeometry(P.limb * 1.1, 12, 10), shirt);
    add(S, new THREE.CapsuleGeometry(P.limb * 0.98, P.upper, 6, 12), shirt, 0, -P.upper / 2, 0); const E = grp(S, 0, -P.upper, 0);
    add(E, new THREE.CapsuleGeometry(P.limb * 0.86, P.fore, 6, 12), o.short ? skin : shirt, 0, -P.fore / 2, 0);
    const Hd = grp(E, 0, -P.fore, 0); add(Hd, new THREE.SphereGeometry(P.limb * 1.08, 12, 10), skin, 0, -P.limb * 0.4, 0).scale.set(0.9, 1.1, 0.75);
    S.rotation.z = s * 0.08; return {S, E, Hd};});
  return {G, HP, TJ, HJ, legs, arms};}

// ------------------------------------------------------------------ the car: a modern compact hatchback without a logo (front points along +x)
function plateTex(txt) {return tex(256, 56, (g, w, h) => {g.fillStyle = '#f7f7f2'; g.fillRect(0, 0, w, h); g.strokeStyle = '#222'; g.lineWidth = 3; g.strokeRect(2, 2, w - 4, h - 4);
  g.fillStyle = '#1f3c9c'; g.fillRect(3, 3, 26, h - 6); T2(g, 'D', 16, h - 14, '600 15px Poppins', '#fff'); T2(g, txt, 142, h / 2 + 2, '600 34px Poppins', '#16161a');});}
function car(par, x, z, ry, color, o = {}) {const G = grp(par, x, 0.02, z, ry), B = grp(G, 0, 0, 0);
  const paintM = M(color, {roughness: 0.28, metalness: 0.35, envMapIntensity: 1.2}), glass = M(0x1b2129, {roughness: 0.08, metalness: 0.6}), trim = M(0x1a1b1e, {roughness: 0.5}),
    chromeM = M(0xd0d4da, {roughness: 0.25, metalness: 0.9});
  const ext = (pts, depth, bevel = 0.05) => {const s = pts instanceof THREE.Shape ? pts : new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
    const g = new THREE.ExtrudeGeometry(s, {depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 14}); g.translate(0, 0, -depth / 2); return g;};
  const taper = (g) => {const p = g.attributes.position; for (let i = 0; i < p.count; i++) {const y = p.getY(i); p.setZ(i, p.getZ(i) * (1 - 0.13 * clamp((y - 0.95) / 0.45)));} g.computeVertexNormals(); return g;};
  // body side profile with real wheel arches (the bevel adds 7 cm all round: sides at ±0.90, nose at x ≈ 2.19, tail at x ≈ -2.2)
  const bs = new THREE.Shape(); bs.moveTo(-2.06, 0.36); bs.lineTo(-1.79, 0.36); bs.absarc(-1.33, 0.33, 0.46, PI, 0, true); bs.lineTo(0.86, 0.36); bs.absarc(1.32, 0.33, 0.46, PI, 0, true);
  bs.lineTo(2.0, 0.36); bs.lineTo(2.12, 0.48); bs.lineTo(2.12, 0.64); bs.lineTo(2.0, 0.78); bs.lineTo(1.1, 0.93); bs.lineTo(-1.88, 0.98); bs.lineTo(-2.08, 0.9); bs.lineTo(-2.13, 0.56); bs.closePath();
  add(B, ext(bs, 1.66, 0.07), paintM);
  add(B, taper(ext([[1.12, 0.93], [0.1, 1.38], [-1.38, 1.37], [-1.96, 1.0], [-1.96, 0.93]], 1.46, 0.08)), paintM);
  // glass sits just outside the cabin surfaces
  {const ws = add(B, rb(0.03, 0.96, 1.36, 0.015), glass, 0.646, 1.237, 0, false); ws.rotation.z = 1.155;
    const rw = add(B, rb(0.03, 0.44, 1.2, 0.015), glass, -1.648, 1.305, 0, false); rw.rotation.z = 2.139;
    add(B, taper(rb(0.32, 0.05, 1.34, 0.02).translate(-1.42, 1.43, 0)), paintM, 0, 0, 0);   // roof spoiler
    for (const s of [-1, 1]) {add(B, taper(ext([[0.98, 1.0], [0.12, 1.34], [-0.58, 1.34], [-0.58, 1.0]], 0.01, 0.005).translate(0, 0, s * 0.818)), glass, 0, 0, 0, false);
      add(B, taper(ext([[-0.68, 1.0], [-0.68, 1.34], [-1.28, 1.33], [-1.56, 1.04]], 0.01, 0.005).translate(0, 0, s * 0.818)), glass, 0, 0, 0, false);
      add(B, taper(rb(0.08, 0.36, 0.02, 0.01).translate(-0.63, 1.17, s * 0.826)), trim, 0, 0, 0, false);   // B-pillar
      const mir = grp(B, 0.86, 1.0, s * 0.95); add(mir, rb(0.2, 0.12, 0.16, 0.04), paintM, 0, 0, 0); add(mir, rb(0.08, 0.04, 0.12, 0.01), trim, 0.06, -0.06, -s * 0.07);
      for (const xh of [0.3, -0.95]) add(B, rb(0.16, 0.03, 0.03, 0.01), chromeM, xh, 0.86, s * 0.912, false);   // door handles
      for (const [sx, y0, y1] of [[0.86, 0.5, 0.95], [-0.62, 0.42, 0.97], [-1.5, 0.78, 0.97]]) add(B, rb(0.008, y1 - y0, 0.008, 0.002), trim, sx, (y0 + y1) / 2, s * 0.902, false);   // door seams
      add(B, rb(1.7, 0.1, 0.03, 0.02), trim, 0, 0.38, s * 0.9, false);}}   // sill between the wheels
  // lights, grille, plates, bumpers
  const hl = o.lightsOn ?? NIGHT; const headM = hl ? glow(0xfff4dc, 2.2) : M(0xe8eef4, {roughness: 0.1, metalness: 0.5}), tailM = hl ? glow(0x8a2a2a, 0.9) : M(0x3a2325, {roughness: 0.2, metalness: 0.3});
  for (const s of [-1, 1]) {add(B, rb(0.08, 0.09, 0.42, 0.03), headM, 2.13, 0.71, s * 0.56, false).rotation.z = 0.707;
    add(B, rb(0.04, 0.1, 0.42, 0.03), tailM, -2.2, 0.84, s * 0.6, false); add(B, rb(0.3, 0.09, 0.02, 0.02), tailM, -2.02, 0.84, s * 0.905, false);}
  add(B, rb(0.04, 0.025, 0.66, 0.01), hl ? glow(0xdfe8ff, 1.2) : chromeM, 2.12, 0.73, 0, false).rotation.z = 0.707;
  add(B, rb(0.03, 0.03, 0.72, 0.01), tailM, -2.205, 0.84, 0, false);
  add(B, rb(0.04, 0.09, 0.95, 0.03), trim, 2.2, 0.6, 0, false); add(B, rb(0.05, 0.08, 1.4, 0.03), trim, 2.1, 0.39, 0, false); add(B, rb(0.05, 0.08, 1.5, 0.03), trim, -2.18, 0.42, 0, false);
  const plM = M(0xffffff, {map: plateTex(o.plate ?? 'B·FN 543'), roughness: 0.5});
  add(B, new THREE.PlaneGeometry(0.52, 0.115).rotateY(PI / 2), plM, 2.212, 0.5, 0, false); add(B, new THREE.PlaneGeometry(0.52, 0.115).rotateY(-PI / 2), plM, -2.212, 0.64, 0, false);
  if (o.snowRoof) add(B, rb(1.3, 0.07, 1.2, 0.04), M(0xf6f8fb, {roughness: 0.9}), -0.62, 1.47, 0);
  // wheels under dark arch liners
  const wheels = [];
  for (const [wx, s] of [[1.32, 1], [1.32, -1], [-1.33, 1], [-1.33, -1]]) {if (s > 0) add(B, new THREE.CylinderGeometry(0.4, 0.4, 1.7, 24, 1, true, PI / 2, PI).rotateX(PI / 2), M(0x141416, {roughness: 0.9, side: THREE.DoubleSide}), wx, 0.33, 0, false);
    const Wg = grp(G, wx, 0.33, s * 0.765); add(Wg, new THREE.CylinderGeometry(0.33, 0.33, 0.24, 28).rotateX(PI / 2), M(0x18181b, {roughness: 0.85}), 0, 0, 0);
    const rim = grp(Wg, 0, 0, s * 0.115); add(rim, new THREE.CylinderGeometry(0.22, 0.22, 0.02, 24).rotateX(PI / 2), M(0xb9bec6, {roughness: 0.3, metalness: 0.85}), 0, 0, 0, false);
    for (let k = 0; k < 5; k++) {const sp = add(rim, rb(0.05, 0.19, 0.02, 0.01), M(0x8e949c, {roughness: 0.3, metalness: 0.85}), 0, 0, s * 0.012, false); sp.rotation.z = k * PI * 2 / 5; sp.position.set(Math.sin(k * PI * 2 / 5) * 0.09, Math.cos(k * PI * 2 / 5) * 0.09, s * 0.012);}
    add(rim, new THREE.CylinderGeometry(0.05, 0.05, 0.03, 16).rotateX(PI / 2), M(0x2d2f33, {roughness: 0.4}), 0, 0, s * 0.02, false); wheels.push(Wg);}
  // price sign behind the windscreen (used at the dealership)
  let sign = null;
  if (o.sign) {sign = grp(B, 0.9, 1.145, 0); const st = add(sign, new THREE.PlaneGeometry(0.62, 0.37), o.sign, 0, 0, 0, false); st.rotation.y = PI / 2; sign.rotation.z = 1.155;}
  G.userData = {wheels, B, sign}; return G;}

// ------------------------------------------------------------------ small props
const metalM = M(0x5c6068, {roughness: 0.4, metalness: 0.6}), darkM = M(0x2a2c31, {roughness: 0.5}), whiteM = M(0xf4f2ee, {roughness: 0.55}), concreteM = M(0xc8c4bc, {roughness: 0.9, bumpMap: NZ, bumpScale: 0.4});
const snowM = M(0xf7f9fc, {roughness: 0.9, bumpMap: NZF, bumpScale: 0.5});
function tree(par, x, z, s = 1, kind = 'round') {const G = grp(par, x, 0, z); G.scale.setScalar(s);
  add(G, new THREE.CylinderGeometry(0.12, 0.18, 2.0, 10), M(0x6b4f3a, {roughness: 0.9}), 0, 1.0, 0);
  if (kind === 'fir') {for (let i = 0; i < 4; i++) {add(G, new THREE.ConeGeometry(1.25 - i * 0.25, 1.3, 12), M(SNOW ? 0x3f5b4a : 0x4f7a52, {roughness: 0.9}), 0, 1.5 + i * 0.75, 0);
      if (SNOW) add(G, new THREE.ConeGeometry(0.9 - i * 0.2, 0.55, 12), snowM, 0, 1.85 + i * 0.75, 0);}}
  else {const c = SNOW ? 0xe9edf2 : (NIGHT ? 0x3f6040 : [0x7fa65a, 0x8fb062, 0x6f9a52][Math.floor(R() * 3)]);
    for (const [px, py, pz, r] of [[0, 2.6, 0, 1.15], [0.6, 2.3, 0.3, 0.8], [-0.55, 2.35, -0.2, 0.85], [0.1, 3.2, -0.1, 0.8], [-0.2, 2.2, 0.6, 0.7]]) {
      add(G, new THREE.IcosahedronGeometry(r, 1), M(c, {roughness: 0.95, flatShading: true}), px, py, pz);}}
  return G;}
function bush(par, x, z, s = 1) {const G = grp(par, x, 0, z); for (let i = 0; i < 3; i++) add(G, new THREE.IcosahedronGeometry(0.45 * s * (0.8 + R() * 0.4), 1), M(SNOW ? 0xe7ecf1 : (NIGHT ? 0x355434 : 0x6f9a50), {roughness: 0.95, flatShading: true}), (R() - 0.5) * 0.6 * s, 0.35 * s, (R() - 0.5) * 0.6 * s); return G;}
function streetLamp(par, x, z, side) {const G = grp(par, x, 0.12, z); add(G, new THREE.CylinderGeometry(0.07, 0.09, 5.2, 10), darkM, 0, 2.6, 0);
  add(G, rb(1.1, 0.08, 0.1, 0.03), darkM, -side * 0.5, 5.15, 0); const head = add(G, rb(0.5, 0.12, 0.26, 0.05), darkM, -side * 1.0, 5.08, 0);
  add(G, rb(0.42, 0.02, 0.2, 0.01), emitM(0xfff1d0, 0.0, 3.0), -side * 1.0, 5.01, 0, false); lamp(G, -side * 1.0, 4.7, 0, 0xffe2b0, 22, 11); return G;}
function bench(par, x, z, ry) {const G = grp(par, x, 0.12, z, ry); const wd = M(0x9a6a43, {roughness: 0.8}); for (let i = 0; i < 3; i++) add(G, rb(1.6, 0.05, 0.12, 0.02), wd, 0, 0.45, -0.15 + i * 0.15);
  for (let i = 0; i < 2; i++) add(G, rb(1.6, 0.12, 0.04, 0.02), wd, 0, 0.62 + i * 0.16, -0.26); for (const s of [-1, 1]) add(G, rb(0.06, 0.45, 0.5, 0.02), darkM, s * 0.7, 0.23, -0.05); return G;}
function sign(par, x, z, ry, kind) {const G = grp(par, x, 0.12, z, ry); add(G, new THREE.CylinderGeometry(0.04, 0.04, 2.4, 8), metalM, 0, 1.2, 0);
  const t = tex(128, 128, (g, w, h) => {if (kind === 'stop') {g.fillStyle = '#fff'; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill(); g.fillStyle = '#2f62b0'; g.beginPath(); g.arc(64, 64, 54, 0, 7); g.fill(); T2(g, 'P', 64, 68, '800 80px "Inter Tight"', '#fff');}
    else {g.fillStyle = '#2f62b0'; g.fillRect(4, 4, 120, 120); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(64, 18); g.lineTo(108, 104); g.lineTo(20, 104); g.closePath(); g.fill(); g.fillStyle = '#222'; g.fillRect(56, 50, 16, 40);}});
  add(G, new THREE.PlaneGeometry(0.6, 0.6), M(0xffffff, {map: t, roughness: 0.5, side: THREE.DoubleSide}), 0, 2.2, 0.05, false); return G;}
// roof sign: letters on a board that stands on the roof (never over windows)
function roofSign(par, x, y, z, ry, txt, bg, fg, w = 5.2) {const G = grp(par, x, y, z, ry);
  if (NIGHT && (bg === '#ffffff' || bg === '#fff')) {bg = '#24272e'; fg = '#ffffff';}   // at night light signs turn dark with lit letters
  const t = tex(1024, 200, (g, cw, ch) => {g.fillStyle = bg; g.fillRect(0, 0, cw, ch); T2(g, txt, cw / 2, ch / 2 + 6, '800 120px "Inter Tight"', fg);});
  const te = NIGHT ? tex(1024, 200, (g, cw, ch) => {g.fillStyle = '#000'; g.fillRect(0, 0, cw, ch); T2(g, txt, cw / 2, ch / 2 + 6, '800 120px "Inter Tight"', fg);}) : null;
  const m = NIGHT ? M(0xffffff, {map: t, emissive: 0xffffff, emissiveMap: te, emissiveIntensity: 0.9, roughness: 0.4}) : M(0xffffff, {map: t, roughness: 0.4});
  add(G, rb(w + 0.2, w / 5.12 + 0.2, 0.18, 0.04), darkM, 0, 0.75, -0.06); add(G, new THREE.PlaneGeometry(w, w / 5.12), m, 0, 0.75, 0.04, false);
  for (const s of [-1, 1]) add(G, rb(0.08, 0.5, 0.08, 0.02), darkM, s * w * 0.35, 0.1, -0.06);
  if (NIGHT) lamp(G, 0, 0.75, 1.2, new THREE.Color(fg).getHex(), 3, 5); return G;}
// building box with a window band; facades get a texture with real window frames
function facadeTex(cols, rows, wallC, frameC, lit = 0) {return tex(512, 512, (g, w, h) => {g.fillStyle = wallC; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 1500; i++) {g.fillStyle = `rgba(0,0,0,${R() * 0.04})`; g.fillRect(R() * w, R() * h, 2, 2);}
  const cw = w / cols, rh = h / rows; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {const x = c * cw + cw * 0.18, y = r * rh + rh * 0.2, ww = cw * 0.64, hh = rh * 0.55;
    g.fillStyle = frameC; g.fillRect(x - 5, y - 5, ww + 10, hh + 10); const on = lit && R() < lit; g.fillStyle = on ? '#ffd79a' : (NIGHT ? '#1c2230' : '#8fa6b8'); g.fillRect(x, y, ww, hh);
    if (!on) {const gr = g.createLinearGradient(x, y, x + ww, y + hh); gr.addColorStop(0, 'rgba(255,255,255,0.35)'); gr.addColorStop(0.5, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x, y, ww, hh);}
    g.fillStyle = frameC; g.fillRect(x + ww / 2 - 2, y, 4, hh); g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(x - 6, y + hh + 5, ww + 12, 6);}});}
function snowCap(par, w, d, x, y, z) {if (!SNOW) return; add(par, rb(w + 0.1, 0.18, d + 0.1, 0.08), snowM, x, y + 0.09, z);}

// ------------------------------------------------------------------ stations
const ST = new THREE.Group(); WORLD.add(ST);
// 1 Tankstelle (left front): canopy over two pump islands, shop along the left edge, price pylon at the road
{const G = grp(ST, -10.6, 0, 15); plane(G, -6.9, 5.1, -5.5, 5.5, lotM, 0.04);
  const canC = NIGHT ? 0xe9eef2 : 0xf3f5f6, accent = 0x1f8a8a;
  add(G, rb(9.6, 0.7, 7.4, 0.08), M(canC, {roughness: 0.4}), 0.6, 4.95, 0); add(G, rb(9.7, 0.22, 7.5, 0.06), M(accent, {roughness: 0.4}), 0.6, 4.62, 0);
  add(G, new THREE.PlaneGeometry(9.2, 7.0).rotateX(PI / 2), emitM(0xf4f6ff, 0.15, 0.8), 0.6, 4.5, 0, false); snowCap(G, 9.6, 7.4, 0.6, 5.3, 0);
  for (const [px, pz] of [[-2.6, -2.4], [3.8, -2.4], [-2.6, 2.4], [3.8, 2.4]]) add(G, rb(0.4, 4.5, 0.4, 0.08), M(0xdfe3e6, {roughness: 0.4, metalness: 0.2}), px, 2.25, pz);
  for (const lx of [-1.5, 1.8, 3.0]) for (const lz of [-2.5, 0, 2.5]) if (NIGHT || SNOW) lamp(G, lx, 4.3, lz, 0xf2f5ff, 6, 7);
  const pumpScreen = tex(128, 128, (g, w, h) => {g.fillStyle = '#0d2a2a'; g.fillRect(0, 0, w, h); T2(g, '43,18 €', 64, 44, '600 26px Poppins', '#9ff2e0'); T2(g, '26,4 l', 64, 86, '600 22px Poppins', '#9ff2e0');});
  for (const ix of [-1.8, 3.6]) {const I = grp(G, ix, 0, 0); add(I, rb(1.0, 0.2, 5.4, 0.06), concreteM, 0, 0.1, 0); for (const s of [-1, 1]) add(I, new THREE.CylinderGeometry(0.09, 0.09, 1.0, 10), M(0xe8c547, {roughness: 0.5}), 0, 0.6, s * 2.85);
    for (const pz of [-1.2, 1.2]) {const Pp = grp(I, 0, 0.2, pz); add(Pp, rb(0.7, 1.75, 0.5, 0.06), M(0xf1f3f4, {roughness: 0.4}), 0, 0.88, 0); add(Pp, rb(0.72, 0.3, 0.52, 0.05), M(accent, {roughness: 0.4}), 0, 1.65, 0);
      for (const s of [-1, 1]) {add(Pp, new THREE.PlaneGeometry(0.42, 0.42), M(0xffffff, {map: pumpScreen, emissive: 0xffffff, emissiveMap: pumpScreen, emissiveIntensity: NIGHT ? 1.0 : 0.25}), s * 0.36, 1.15, 0, false).rotation.y = s * PI / 2;
        for (const k of [-1, 1]) {add(Pp, rb(0.08, 0.22, 0.08, 0.02), M(k < 0 ? 0x2c2d31 : 0x2e8b3a, {roughness: 0.4}), s * 0.38, 0.75, k * 0.14, false);
          const hose = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V3(s * 0.36, 1.4, k * 0.14), V3(s * 0.55, 0.9, k * 0.18), V3(s * 0.42, 0.62, k * 0.14)]), 12, 0.022, 6); add(Pp, hose, darkM, 0, 0, 0, false);}}}}
  // shop with glass front facing the road (+x)
  const S = grp(G, -5.6, 0, 1.5); add(S, rb(2.6, 3.4, 7.6, 0.06), M(0xeef0f1, {roughness: 0.6}), 0, 1.7, 0); add(S, rb(2.8, 0.35, 7.8, 0.05), M(accent, {roughness: 0.4}), 0, 3.5, 0); snowCap(S, 2.8, 7.8, 0, 3.6, 0);
  const shopGlass = M(NIGHT ? 0xffe2b0 : 0x9cb4c4, {roughness: 0.08, metalness: 0.3, emissive: NIGHT ? 0xffd9a0 : 0x000000, emissiveIntensity: NIGHT ? 0.9 : 0});
  add(S, new THREE.PlaneGeometry(4.8, 2.3).rotateY(PI / 2), shopGlass, 1.32, 1.45, -0.9, false);
  for (let i = 0; i <= 4; i++) add(S, rb(0.07, 2.4, 0.07, 0.02), darkM, 1.34, 1.45, -3.3 + i * 1.2, false);
  add(S, rb(0.06, 2.3, 1.4, 0.02), M(0x9cb4c4, {roughness: 0.05, metalness: 0.3}), 1.34, 1.15, 2.6, false); add(S, rb(0.08, 0.08, 1.5, 0.02), darkM, 1.35, 2.33, 2.6, false);
  for (let i = 0; i < 3; i++) {const sh = add(S, rb(0.5, 1.4, 1.2, 0.03), M(0xd7dadd), 0.5, 0.75, -3 + i * 1.6); for (let k = 0; k < 3; k++) add(S, rb(0.42, 0.18, 1.1, 0.02), M([0xd8a03a, 0x3d7fc2, 0x7cb35a][(i + k) % 3]), 0.52, 0.35 + k * 0.42, -3 + i * 1.6, false);}
  if (NIGHT || SNOW) lamp(S, 0.5, 2.6, -1, 0xffe0b0, 5, 6);
  roofSign(S, 0.2, 3.7, 0, PI / 2, 'TANKSTELLE', '#1f8a8a', '#ffffff', 5.2);
  // extras: air pump, bins, ice box, gas cage, bollards
  {const A = grp(G, -3.0, 0, -4.8); add(A, rb(0.5, 1.2, 0.4, 0.06), M(0x3b78b8), 0, 0.6, 0); add(A, rb(0.36, 0.3, 0.05, 0.02), M(0xf3f3f3), 0, 0.9, 0.21, false);}
  for (const bz of [-3.3, 3.3]) {add(G, new THREE.CylinderGeometry(0.25, 0.22, 0.75, 16), M(0x5a6b5f, {roughness: 0.6}), -1.8, 0.4, bz); add(G, new THREE.CylinderGeometry(0.27, 0.27, 0.06, 16), darkM, -1.8, 0.8, bz);}
  add(G, rb(1.1, 0.9, 0.7, 0.05), M(0xeaf2f7), -3.6, 0.45, 5.0);
  // price pylon by the road
  const PY = grp(G, -5.6, 0, -4.4); add(PY, rb(0.4, 5.6, 0.4, 0.06), M(0xdfe3e6, {roughness: 0.4, metalness: 0.2}), 0, 2.8, 0);
  const prT = tex(256, 512, (g, w, h) => {g.fillStyle = '#1f8a8a'; g.fillRect(0, 0, w, h); T2(g, 'TANKEN', w / 2, 60, '800 52px "Inter Tight"', '#fff'); g.fillStyle = '#10181c'; g.fillRect(14, 112, w - 28, 380);
    [['Super', '1,77'], ['E10', '1,71'], ['Diesel', '1,65']].forEach(([n, p], i) => {T2(g, n, 30, 168 + i * 116, '600 30px Poppins', '#e8f1f1', 'left'); T2(g, p, w - 26, 168 + i * 116, '800 52px "Inter Tight"', '#ffd56a', 'right'); T2(g, '9', w - 20, 148 + i * 116, '600 18px Poppins', '#ffd56a', 'left');});});
  const prM = M(0xffffff, {map: prT, emissive: 0xffffff, emissiveMap: prT, emissiveIntensity: NIGHT ? 1.1 : 0.15, roughness: 0.4});
  add(PY, rb(1.5, 3.0, 0.3, 0.06), M(0xdfe3e6, {roughness: 0.4}), 0, 4.2, 0); for (const s of [-1, 1]) add(PY, new THREE.PlaneGeometry(1.36, 2.8), prM, 0, 4.2, s * 0.16, false).rotation.y = s > 0 ? 0 : PI;
  snowCap(PY, 1.5, 0.3, 0, 5.7, 0);
  human(G, 3.65, 0.4, -PI / 2, {shirt: 0x37506b, pants: 0x2b2f38, hair: 0x2a1d16}).G.position.y = 0.2;   // a man refuelling at the second island
  car(G, 2.1, 0.6, PI / 2, 0xd9d6cf, {plate: 'M·KL 802', snowRoof: SNOW});}

// 2 Versicherung (right): two-storey office facing the camera (+z), parking bays in front, a mailbox with the tax letter
{const G = grp(ST, 11, 0, 4); plane(G, -5.5, 6.5, -5.5, 5.5, lotM, 0.04);
  const fT = facadeTex(4, 2, '#e4ded4', '#f7f5f0', NIGHT ? 0.55 : (SNOW ? 0.35 : 0)), fM = M(0xffffff, {map: fT, roughness: 0.8, emissive: NIGHT || SNOW ? 0xffffff : 0, emissiveMap: NIGHT || SNOW ? fT : null, emissiveIntensity: NIGHT ? 0.7 : 0.25});
  const sideT = facadeTex(3, 2, '#e4ded4', '#f7f5f0', NIGHT ? 0.4 : 0), sM = M(0xffffff, {map: sideT, roughness: 0.8, emissive: NIGHT ? 0xffffff : 0, emissiveMap: NIGHT ? sideT : null, emissiveIntensity: 0.6});
  const B = grp(G, 1.5, 0, -3.0); const wall = M(0xe4ded4, {roughness: 0.85});
  add(B, new THREE.BoxGeometry(7.4, 6.4, 5.0), [sM, sM, wall, wall, fM, wall], 0, 3.2, 0); add(B, rb(7.7, 0.3, 5.3, 0.05), M(0x5d6470, {roughness: 0.6}), 0, 6.5, 0); snowCap(B, 7.7, 5.3, 0, 6.65, 0);
  add(B, rb(1.8, 2.5, 0.12, 0.03), M(0x2e3640, {roughness: 0.3}), -2.6, 1.25, 2.52); add(B, new THREE.PlaneGeometry(1.5, 2.2), M(NIGHT ? 0xffe0b0 : 0x9db3c3, {roughness: 0.05, metalness: 0.3, emissive: NIGHT ? 0xffd090 : 0, emissiveIntensity: 0.8}), -2.6, 1.2, 2.59, false);
  add(B, rb(2.6, 0.12, 1.2, 0.03), M(0x5d6470), -2.6, 2.75, 3.0);   // canopy over the door
  roofSign(B, 0, 6.65, 1.2, 0, 'VERSICHERUNG', '#26375a', '#ffffff', 6.2);
  add(B, rb(0.6, 0.05, 0.6, 0.02), M(0xf3f3f3), 3.2, 6.68, -1.2); add(B, rb(1.4, 0.8, 1.0, 0.05), M(0xb8bcc2, {metalness: 0.4, roughness: 0.5}), 2.4, 7.05, -1.4);   // AC unit on the roof
  // parking bays in front, lines and wheel stops
  for (let i = 0; i < 4; i++) {add(G, new THREE.BoxGeometry(0.1, 0.012, 4.6), paint, -2.3 + i * 2.6, 0.05, 2.6, false);}
  car(G, 4.2, 2.7, PI / 2, 0x41526b, {plate: 'K·AR 117', snowRoof: SNOW});
  // mailbox with the letter
  const MB = grp(G, -6.0, 0.12, -3.0); add(MB, rb(0.12, 1.0, 0.12, 0.02), darkM, 0, 0.5, 0); add(MB, rb(0.55, 0.65, 0.42, 0.08), M(0xf2c230, {roughness: 0.45}), 0, 1.25, 0); add(MB, rb(0.35, 0.03, 0.05, 0.01), darkM, 0, 1.42, 0.22, false);
  snowCap(MB, 0.5, 0.4, 0, 1.55, 0);
  bush(G, 5.6, 4.6, 1.1); bush(G, 5.8, -0.6, 1.0); tree(G, 5.6, -5.0, 0.9);
  // bike rack and planters by the entrance
  for (let i = 0; i < 4; i++) add(G, new THREE.TorusGeometry(0.3, 0.03, 6, 16, PI), metalM, 2.6 + i * 0.5, 0.12, 0.3).rotation.y = PI / 2;
  for (const px of [-0.4, 3.6]) {add(G, rb(0.8, 0.6, 0.8, 0.05), concreteM, px, 0.42, -0.1); bush(G, px, -0.1, 0.6).position.y = 0.72;}
  human(G, -1.6, 0.6, 0.4, {shirt: 0x8a5a7a, pants: 0x34363d, hair: 0x6b4a2c, skin: SKIN[1]});}

// 3 Werkstatt (left): hall with doors on the front (+z, open) and back, a lift in the middle, tyre rack outside
{const G = grp(ST, -10.6, 0, -7); plane(G, -6.9, 5.1, -5.5, 5.5, lotM, 0.04);
  const H2 = grp(G, -1.0, 0, -0.6); const wallT = tex(512, 256, (g, w, h) => {g.fillStyle = '#d8d4cc'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 2; for (let x = 0; x < w; x += 24) {g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();}}, [3, 1]);
  const wm = M(0xffffff, {map: wallT, roughness: 0.75}), floor = M(0x9b9a96, {roughness: 0.6});
  const HW = 8.0, HD = 8.4, HH = 5.0;   // hall: x width, z depth
  add(H2, new THREE.BoxGeometry(0.3, HH, HD), wm, -HW / 2, HH / 2, 0);   // left wall
  add(H2, new THREE.BoxGeometry(0.3, HH, HD), wm, HW / 2, HH / 2, 0);    // right wall (road side)
  add(H2, new THREE.BoxGeometry(HW + 0.3, 0.3, HD + 0.3), M(0x7c828c, {roughness: 0.6}), 0, HH + 0.15, 0); snowCap(H2, HW + 0.3, HD + 0.3, 0, HH + 0.3, 0);
  plane(H2, -HW / 2, HW / 2, -HD / 2, HD / 2, floor, 0.06);
  for (const s of [-1, 1]) {const z = s * HD / 2; add(H2, new THREE.BoxGeometry(HW + 0.3, 1.0, 0.3), wm, 0, HH - 0.5, z);   // lintel over the open doors
    add(H2, new THREE.BoxGeometry(1.2, HH - 1.0, 0.3), wm, -HW / 2 + 0.6, (HH - 1.0) / 2, z); add(H2, new THREE.BoxGeometry(1.2, HH - 1.0, 0.3), wm, HW / 2 - 0.6, (HH - 1.0) / 2, z);
    add(H2, new THREE.BoxGeometry(0.7, HH - 1.0, 0.3), wm, 0, (HH - 1.0) / 2, z);
    for (const dx of [-1.85, 1.85]) {add(H2, rb(2.5, 0.5, 0.5, 0.1), M(0x9aa1ab, {roughness: 0.5, metalness: 0.4}), dx, HH - 1.2, z + s * 0.1);}}   // rolled-up doors
  // lifts: one with a car up in the far bay, one empty (our car drives on)
  for (const lx of [-1.85, 1.85]) {for (const s of [-1, 1]) add(H2, rb(0.3, 3.0, 0.3, 0.05), M(0x2f5f9e, {roughness: 0.45}), lx + s * 1.35, 1.5, 1.4);
    add(H2, rb(3.0, 0.15, 0.3, 0.04), M(0x2f5f9e), lx, 3.0, 1.4);}
  const up = car(H2, -1.85, 1.4, 0, 0x6e7a5e, {plate: 'S·WE 33'}); up.rotation.y = PI / 2; up.position.y = 1.5;
  for (const s of [-1, 1]) for (const k of [-1, 1]) add(H2, rb(0.9, 0.08, 0.12, 0.02), darkM, -1.85 + s * 0.8, 1.48, 1.4 + k * 1.3).rotation.y = s * 0.4;
  // tool wall, toolbox, compressor, oil drums
  add(H2, new THREE.PlaneGeometry(4.5, 1.6).rotateY(PI / 2), pic(512, 180, (g, w, h) => {g.fillStyle = '#8f949c'; g.fillRect(0, 0, w, h); for (let y = 10; y < h; y += 16) for (let x = 10; x < w; x += 16) {g.fillStyle = '#6e737a'; g.fillRect(x, y, 3, 3);}
    for (let i = 0; i < 22; i++) {g.fillStyle = ['#2b2c30', '#c9cdd3', '#3a6fb0', '#d9a33a'][i % 4]; g.fillRect(14 + i * 22, 30 + (i % 3) * 40, 8, 40 + (i % 2) * 30);}}), -HW / 2 + 0.17, 2.4, 0.5, false);
  add(H2, rb(1.4, 1.1, 0.6, 0.05), M(0x2c5b9a, {roughness: 0.4}), -HW / 2 + 0.5, 0.6, 2.6).rotation.y = PI / 2; for (let i = 0; i < 4; i++) add(H2, rb(0.62, 0.02, 1.3, 0.01), chromeLine(), -HW / 2 + 0.81, 0.3 + i * 0.22, 2.6, false);
  for (let i = 0; i < 3; i++) add(H2, new THREE.CylinderGeometry(0.3, 0.3, 0.9, 18), M([0x3d6b8f, 0x3e8a4f, 0x3d6b8f][i], {roughness: 0.5}), -HW / 2 + 0.6 + i * 0.65, 0.5, -3.5);
  if (NIGHT || SNOW) {lamp(H2, -1.8, 4.4, 0, 0xf4f6ff, 10, 9); lamp(H2, 1.8, 4.4, 0, 0xf4f6ff, 10, 9);}
  for (const lx of [-1.85, 1.85]) add(H2, rb(2.6, 0.06, 0.3, 0.02), emitM(0xf4f6ff, 0.3, 2.2), lx, HH - 0.08, 0.8, false);
  roofSign(H2, 0.0, HH + 0.3, 2.6, 0, 'WERKSTATT', '#2a2e36', '#ffd56a', 5.4);
  // tyre rack outside on the road side, a pile of tyres
  const TR = grp(G, 4.2, 0, -1.4); add(TR, rb(0.9, 2.0, 2.8, 0.03), M(0x6c7079, {metalness: 0.5, roughness: 0.4, transparent: true, opacity: 0.0}), 0, 1.0, 0, false);
  for (const s of [-1, 1]) for (const k of [-1, 1]) add(TR, rb(0.06, 2.0, 0.06, 0.02), metalM, s * 0.4, 1.0, k * 1.35);
  for (let r = 0; r < 3; r++) {add(TR, rb(0.9, 0.04, 2.8, 0.01), metalM, 0, 0.2 + r * 0.7, 0, false); for (let i = 0; i < 5; i++) add(TR, new THREE.TorusGeometry(0.24, 0.1, 10, 20), M(0x1d1d20, {roughness: 0.85}), 0, 0.5 + r * 0.7, -1.1 + i * 0.55).rotation.y = 0;}
  for (let i = 0; i < 4; i++) add(G, new THREE.TorusGeometry(0.28, 0.11, 10, 20).rotateX(PI / 2), M(0x1d1d20, {roughness: 0.85}), 4.2, 0.18 + i * 0.22, 2.4);
  human(H2, -0.1, 2.9, -0.5, {shirt: 0x2f4f7a, pants: 0x2f4f7a, vest: 0x2f4f7a, hair: 0x1e1612, skin: SKIN[2], cap: 0x2a2c31});
  tree(G, -5.6, 4.6, 0.8, 'fir'); bush(G, -5.8, -4.6, 1.2);}
function chromeLine() {return M(0xc9cdd3, {roughness: 0.3, metalness: 0.8});}

// 4 Autohaus (right back): glass showroom facing the camera, a row of used cars with price signs, flags
const priceSign = (txt, red) => M(0xffffff, {map: tex(256, 154, (g, w, h) => {g.fillStyle = red ? '#E01E2B' : '#ffffff'; g.fillRect(0, 0, w, h); if (!red) {g.strokeStyle = '#d6d6d6'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);}
  T2(g, txt, w / 2, h / 2 + 4, '800 60px "Inter Tight"', red ? '#ffffff' : '#16161a');}), roughness: 0.5, side: THREE.DoubleSide, ...(red ? {emissive: 0xffffff, emissiveIntensity: NIGHT ? 0.35 : 0.06} : {})});
const OUR_SIGN = priceSign('34.349 €', true);
{const G = grp(ST, 11, 0, -18.5); plane(G, -5.5, 6.5, -6.0, 6.0, lotM, 0.04);
  const SR = grp(G, 1.2, 0, -3.4); const frameM = M(0x30343b, {roughness: 0.4, metalness: 0.5});
  add(SR, rb(9.6, 0.5, 4.6, 0.05), M(0xeceff2, {roughness: 0.5}), 0, 4.75, 0); snowCap(SR, 9.6, 4.6, 0, 5.0, 0);
  add(SR, new THREE.BoxGeometry(9.4, 0.1, 4.4), M(0xd9dce0, {roughness: 0.3}), 0, 0.12, 0);
  add(SR, new THREE.BoxGeometry(9.4, 4.5, 0.2), M(0xe2e5e9, {roughness: 0.7}), 0, 2.3, -2.2);   // back wall
  const glassM = new THREE.MeshStandardMaterial({color: NIGHT ? 0xbfd8ff : 0xb9d0de, roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.28, depthWrite: false});
  add(SR, new THREE.PlaneGeometry(9.4, 4.4), glassM, 0, 2.3, 2.25, false); add(SR, new THREE.PlaneGeometry(4.4, 4.4).rotateY(PI / 2), glassM, 4.7, 2.3, 0, false); add(SR, new THREE.PlaneGeometry(4.4, 4.4).rotateY(-PI / 2), glassM, -4.7, 2.3, 0, false);
  for (let i = 0; i <= 6; i++) add(SR, rb(0.1, 4.5, 0.1, 0.02), frameM, -4.7 + i * (9.4 / 6), 2.3, 2.25, false);
  for (const s of [-1, 1]) for (let i = 0; i <= 2; i++) add(SR, rb(0.1, 4.5, 0.1, 0.02), frameM, s * 4.7, 2.3, -2.2 + i * 2.2, false);
  add(SR, rb(9.5, 0.12, 0.12, 0.02), frameM, 0, 0.18, 2.25, false);
  car(SR, -2.2, 0.2, -PI / 2 + 0.5, 0x2f6fb0, {plate: 'NEU', lightsOn: false}).position.y = 0.17; car(SR, 2.4, 0.0, -PI / 2 - 0.45, 0xeeeeea, {plate: 'NEU', lightsOn: false}).position.y = 0.17;
  for (const sx of [-3, 0, 3]) add(SR, rb(1.6, 0.04, 0.6, 0.02), emitM(0xffffff, 0.4, 0.9), sx, 4.48, 0, false);
  if (NIGHT || SNOW) {lamp(SR, -2.5, 3.8, 0.5, 0xfff6e8, 12, 9); lamp(SR, 2.5, 3.8, 0.5, 0xfff6e8, 12, 9);}
  roofSign(SR, 0, 5.0, 0.6, 0, 'AUTOHAUS', '#ffffff', '#24272e', 5.4);
  // row of used cars facing the camera with white price signs; our car takes the free slot (x = 1.0)
  const cols = [0x8d9299, 0x2e3a4d, 0xc9c1b0, 0x5f7f6d];
  [[-4.2, '18.900 €'], [-1.6, '21.450 €'], [3.6, '16.990 €']].forEach(([x, p], i) => {car(G, x, 2.4, -PI / 2, cols[i], {plate: 'GW ' + (40 + i), sign: priceSign(p, false), lightsOn: false, snowRoof: SNOW});
    add(G, new THREE.BoxGeometry(0.1, 0.012, 4.6), paint, x + 1.3, 0.05, 2.4, false);});
  add(G, new THREE.BoxGeometry(0.1, 0.012, 4.6), paint, -5.5, 0.05, 2.4, false);
  // flags and a pennant line
  for (const [fx, c] of [[-5.0, 0xf2f2f2], [-3.8, 0x24272e], [5.6, 0xf2f2f2], [6.0, 0x24272e]]) {add(G, new THREE.CylinderGeometry(0.05, 0.05, 6, 8), metalM, fx, 3.0, 5.4);
    const fg = new THREE.PlaneGeometry(0.7, 2.4, 6, 1); const fl = add(G, fg, M(c, {roughness: 0.8, side: THREE.DoubleSide}), fx + 0.38, 4.6, 5.4, false); fl.name = 'flag';}
  {const pts = []; for (let i = 0; i <= 24; i++) {const u = i / 24; pts.push(V3(-5.0 + 10.6 * u, 4.2 - Math.sin(u * PI) * 0.6, 5.4));} add(G, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.012, 4), darkM, 0, 0, 0, false);
    for (let i = 1; i < 24; i++) {const p = pts[i]; const tri = new THREE.BufferGeometry().setFromPoints([V3(-0.14, 0, 0), V3(0.14, 0, 0), V3(0, -0.32, 0)]); tri.computeVertexNormals();
      add(G, tri, M([0xf2f2f2, 0x3a6fb0, 0xf2c230][i % 3], {side: THREE.DoubleSide, roughness: 0.8}), p.x, p.y, p.z, false);}}
  human(G, -2.9, 4.6, 0.6, {shirt: 0xf0efe9, pants: 0x2b2f38, hair: 0x2a1d16, vest: 0x24272e});}

// ------------------------------------------------------------------ the rest of the street: houses, park, bus stop, lamps, trees
function house(par, x, z, ry, wallC, roofC, w = 6, d = 5, floors = 2) {const G = grp(par, x, 0, z, ry), hgt = floors * 2.8;
  const fT = facadeTex(3, floors, wallC, '#f6f4ef', NIGHT ? 0.6 : (SNOW ? 0.4 : 0)), fM = M(0xffffff, {map: fT, roughness: 0.85, emissive: NIGHT || SNOW ? 0xffffff : 0, emissiveMap: NIGHT || SNOW ? fT : null, emissiveIntensity: NIGHT ? 0.6 : 0.2});
  const wall = M(wallC, {roughness: 0.85}); add(G, new THREE.BoxGeometry(w, hgt, d), [wall, wall, wall, wall, fM, wall], 0, hgt / 2, 0);
  const roof = new THREE.CylinderGeometry(0.01, d * 0.72, w + 0.4, 4, 1).rotateZ(PI / 2).rotateX(PI / 4); const rf = add(G, roof, M(roofC, {roughness: 0.8, flatShading: true}), 0, hgt + d * 0.33, 0); rf.scale.set(1, 0.7, 1.05);
  if (SNOW) {const sr = add(G, roof.clone(), snowM, 0, hgt + d * 0.33 + 0.08, 0); sr.scale.set(0.98, 0.7, 1.02);}
  add(G, rb(1.0, 2.0, 0.1, 0.03), M(0x6b4a33, {roughness: 0.6}), w * 0.3, 1.0, d / 2 + 0.05);
  add(G, rb(0.5, 1.3, 0.5, 0.05), M(0x9a6a5a, {roughness: 0.8}), -w * 0.3, hgt + d * 0.45, -d * 0.1);   // chimney
  return G;}
bush(WORLD, -7.2, 6.6, 1.2); bush(WORLD, -15.8, 7.4, 1.0); bush(WORLD, -12.5, 2.0, 0.9); bench(WORLD, -10.5, 6.0, 0); bench(WORLD, -14.0, 3.5, PI / 2); tree(WORLD, -16.2, 1.0, 0.85, 'fir');
{const sb = grp(WORLD, -11.0, 0, 2.6); add(sb, rb(2.4, 0.3, 2.4, 0.05), M(0xb48a5a, {roughness: 0.9}), 0, 0.15, 0); add(sb, new THREE.BoxGeometry(2.1, 0.06, 2.1), M(SNOW ? 0xf3f5f8 : 0xe9d8b0, {roughness: 1}), 0, 0.28, 0);}
house(WORLD, -11.5, -21.5, 0, 0xd5dde3, 0x5f6a78, 7, 6, 2); tree(WORLD, -7.2, -25.5, 1.0, 'fir'); bush(WORLD, -15.5, -15.5, 1.1);
// right front: small park with a bench, bus stop on the walkway
for (const [tx, tz, s, k] of [[9, 14, 1.0, 'round'], [14.5, 17, 1.15, 'fir'], [9.5, 23, 0.9, 'round'], [15, 24.5, 1.0, 'round']]) tree(WORLD, tx, tz, s, k);
bench(WORLD, 12, 12, PI); bush(WORLD, 7.2, 19, 1.0); bush(WORLD, 16.5, 11.5, 1.2);
{const BS = grp(WORLD, 4.6, 0.12, 20); const gl = new THREE.MeshStandardMaterial({color: 0xcfe2ee, transparent: true, opacity: 0.35, roughness: 0.05, depthWrite: false});
  add(BS, rb(1.2, 0.1, 3.0, 0.03), darkM, 0, 2.5, 0); snowCap(BS, 1.2, 3.0, 0, 2.55, 0); for (const z of [-1.45, 1.45]) add(BS, rb(0.08, 2.5, 0.08, 0.02), darkM, 0.5, 1.25, z);
  add(BS, new THREE.PlaneGeometry(2.9, 2.2).rotateY(-PI / 2), gl, 0.55, 1.2, 0, false); add(BS, rb(0.4, 0.06, 2.0, 0.02), M(0x9a6a43), 0.25, 0.48, 0);
  add(BS, new THREE.CylinderGeometry(0.04, 0.04, 2.8, 8), metalM, -0.3, 1.4, 1.9); add(BS, new THREE.CylinderGeometry(0.3, 0.3, 0.04, 20).rotateX(PI / 2), pic(64, 64, (g) => {g.fillStyle = '#f2c230'; g.beginPath(); g.arc(32, 32, 31, 0, 7); g.fill(); g.fillStyle = '#2e7d3a'; g.beginPath(); g.arc(32, 32, 26, 0, 7); g.fill(); T2(g, 'H', 32, 34, '800 36px "Inter Tight"', '#f2c230');}), -0.3, 2.7, 1.9).rotation.y = PI / 2;
  human(BS, 0.0, -0.4, -PI / 2, {shirt: 0x9b7a4a, pants: 0x3a3a40, hair: 0x7a5a3a, skin: SKIN[1]});}
for (const z of [-21, -9, 3, 15, 27]) streetLamp(WORLD, -RW - 0.6, z, -1); for (const z of [24, 14, -6, -26]) streetLamp(WORLD, RW + 0.6, z, 1);
sign(WORLD, RW + 0.7, 26, PI / 2, 'cross'); sign(WORLD, -RW - 0.7, 0.5, -PI / 2, 'cross'); sign(WORLD, RW + 0.7, -12.4, PI / 2, 'stop');
for (const z of [26, 22]) tree(WORLD, -RW - 1.2, z, 0.75);

// ------------------------------------------------------------------ our car and the red route (red thread)
const CAR = car(WORLD, 0, 0, 0, NIGHT ? 0x9fb3c8 : 0x7e9bb8, {sign: OUR_SIGN, plate: 'B·FN 543'}); CAR.userData.sign.visible = false;
const ROUTE = [[1.75, 27], [1.75, 22.5], [0.2, 20.4], [-4.5, 19.6], [-8.6, 19.0], [-10.6, 17.4], [-10.9, 15.0], [-10.9, 12.6], [-9.4, 10.6], [-4.5, 9.8], [0, 9.5], [4.8, 8.8], [7.0, 7.6], [7.4, 6.2], [7.4, 2.0], [6.4, -1.0],
  [2.0, -2.0], [-4.0, -2.2], [-8.6, -2.6], [-9.8, -4.0], [-9.8, -7.6], [-9.8, -11.2], [-8.6, -13.0], [-4.0, -13.8], [1.6, -14.4], [5.6, -15.6], [9.6, -17.0], [12.0, -16.6], [12.0, -15.6]];
const curve = new THREE.CatmullRomCurve3(ROUTE.map(([x, z]) => V3(x, 0.06, z)), false, 'centripetal', 0.5);
const NSEG = 900, rPos = [], rIdx = [];
for (let i = 0; i <= NSEG; i++) {const u = i / NSEG, p = curve.getPointAt(u), t = curve.getTangentAt(u), n = V3(-t.z, 0, t.x).normalize().multiplyScalar(0.2);
  rPos.push(p.x + n.x, 0.075, p.z + n.z, p.x - n.x, 0.075, p.z - n.z); if (i < NSEG) {const a = i * 2; rIdx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);}}
const rGeo = new THREE.BufferGeometry(); rGeo.setAttribute('position', new THREE.Float32BufferAttribute(rPos, 3)); rGeo.setIndex(rIdx); rGeo.computeVertexNormals();
const routeM = new THREE.MeshStandardMaterial({color: RED, emissive: RED, emissiveIntensity: NIGHT ? 1.4 : 0.35, roughness: 0.5, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2});
const ROUTE_MESH = add(WORLD, rGeo, routeM, 0, 0, 0, false);
const nearU = (x, z) => {let best = 0, bd = 1e9; for (let i = 0; i <= 2000; i++) {const p = curve.getPointAt(i / 2000), d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < bd) {bd = d; best = i / 2000;}} return best;};
const STOPS = [0, nearU(-10.9, 15.0), nearU(7.4, 4.6), nearU(-9.8, -6.2), 1];   // route progress at start, Tankstelle, Versicherung, Werkstatt (lift), Autohaus
function placeCar(u, liftY = 0) {const p = curve.getPointAt(clamp(u, 0, 1)), t = curve.getTangentAt(clamp(u, 0.0005, 0.9995)); CAR.position.set(p.x, 0.02 + liftY, p.z); CAR.rotation.y = Math.atan2(-t.z, t.x);
  rGeo.setDrawRange(0, Math.max(0, Math.floor(clamp(u) * NSEG)) * 6);}

// ------------------------------------------------------------------ light
const sun = new THREE.DirectionalLight(LOOK.sun[0], LOOK.sun[1]);
{const el = LOOK.sun[2] * PI / 180, az = LOOK.sun[3] * PI / 180, d = V3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az));
  sun.position.copy(d.multiplyScalar(60)); sun.target.position.set(0, 0, 0); scene.add(sun, sun.target); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.04; Object.assign(sun.shadow.camera, {left: -34, right: 34, top: 34, bottom: -34, near: 10, far: 140});}
if (!NIGHT) {const f = new THREE.DirectionalLight(0xfff6ee, SNOW ? 0.35 : 0.45); f.position.set(-20, 30, 40); scene.add(f);}
// our car's headlights at night
if (NIGHT) {const hl = new THREE.SpotLight(0xfff2d8, 40, 18, 0.5, 0.6, 1.4); hl.position.set(2.0, 0.7, 0); hl.target.position.set(8, 0, 0); CAR.add(hl, hl.target);}

// falling snow
let FLAKES = null;
if (SNOW) {const n = 2600, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) {pos[i * 3] = X0 - 4 + R() * (X1 - X0 + 8); pos[i * 3 + 1] = R() * 22; pos[i * 3 + 2] = Z0 - 4 + R() * (Z1 - Z0 + 8);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const sp = tex(64, 64, (c) => {const gr = c.createRadialGradient(32, 32, 0, 32, 32, 30); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 64);});
  FLAKES = new THREE.Points(g, new THREE.PointsMaterial({size: 0.38, map: sp, transparent: true, depthWrite: false, opacity: 0.9, sizeAttenuation: true})); FLAKES.userData.base = pos.slice(); scene.add(FLAKES);}

// ------------------------------------------------------------------ camera
function fit(pts, az, el, fov, band = {}) {const B = {x0: 60, x1: 1020, y0: 560, y1: 1400, ...band}, c = new THREE.PerspectiveCamera(fov, W / H, 0.5, 400);
  const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  let t = new THREE.Box3().setFromPoints(pts).getCenter(V3(0, 0, 0)), d = 60;
  for (let it = 0; it < 60; it++) {c.position.copy(t).addScaledVector(dir, d); c.lookAt(t); c.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const p of pts) {const q = p.clone().project(c), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(fov / 2 * PI / 180), right = V3(1, 0, 0).applyQuaternion(c.quaternion), up = V3(0, 1, 0).applyQuaternion(c.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return [t.x, t.y, t.z, d];}
const AZ = 10, EL = NIGHT ? 34 : 40, FOV = 24; cam.fov = FOV; cam.updateProjectionMatrix();
const allPts = [V3(X0, -1.2, Z0), V3(X1, -1.2, Z0), V3(X0, -1.2, Z1), V3(X1, -1.2, Z1), V3(X0, 6, Z0), V3(X1, 6, Z0)];
const FR = fit(allPts, AZ, EL, FOV, {x0: 30, x1: 1050, y0: 500, y1: 1450});
function setCam(tg, d, az, el) {const A = az * PI / 180, E = el * PI / 180; cam.position.set(tg[0] + d * Math.cos(E) * Math.sin(A), tg[1] + d * Math.sin(E), tg[2] + d * Math.cos(E) * Math.cos(A)); cam.lookAt(tg[0], tg[1], tg[2]); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ post-processing
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setSize(W, H); composer.addPass(new RenderPass(scene, cam));
let bokeh = null;
if (!NIGHT) {const ao = new GTAOPass(scene, cam, W, H); ao.updateGtaoMaterial({radius: 1.2, distanceExponent: 1.4, thickness: 2.0, scale: 1.0, samples: 16}); ao.blendIntensity = 0.7; composer.addPass(ao);
  const r0 = ao.render.bind(ao); ao.render = (...a) => {const hid = [ROUTE_MESH, FLAKES].filter(Boolean).map(o => [o, o.visible]); hid.forEach(([o]) => o.visible = false); r0(...a); hid.forEach(([o, vv]) => o.visible = vv);};}
if (NIGHT) {bokeh = new BokehPass(scene, cam, {focus: 40, aperture: 0.00012, maxblur: 0.005}); composer.addPass(bokeh);}
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), NIGHT ? 0.7 : 0.12, 0.6, NIGHT ? 0.8 : 0.95));
composer.addPass(new OutputPass());
if (!NIGHT) {const hs = new ShaderPass(HorizontalTiltShiftShader), vs = new ShaderPass(VerticalTiltShiftShader); const k = SNOW ? 1.3 : 1.7; hs.uniforms.h.value = k / W; vs.uniforms.v.value = k / H; hs.uniforms.r.value = vs.uniforms.r.value = 0.5; composer.addPass(hs); composer.addPass(vs);}
const GRADE = new ShaderPass({uniforms: {tDiffuse: {value: null}, t: {value: 0}, con: {value: NIGHT ? 0.1 : 0.3}, sat: {value: NIGHT ? 1.05 : (SNOW ? 1.0 : 1.15)}, vig: {value: NIGHT ? 0.5 : 0.18}, grain: {value: NIGHT ? 0.04 : 0.02}, tint: {value: NIGHT ? V3(0.98, 0.98, 1.02) : (SNOW ? V3(0.99, 1.0, 1.03) : V3(1.03, 1.0, 0.95))}},
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float t, vig, grain, con, sat; uniform vec3 tint; varying vec2 vUv; float h(vec2 p){return fract(sin(dot(p, vec2(12.9898,78.233)) + t*7.13) * 43758.5453);}
    void main(){vec4 c = texture2D(tDiffuse, vUv); vec2 q = vUv - 0.5; q.x *= 0.62; float d = length(q); c.rgb *= tint; c.rgb = mix(c.rgb, smoothstep(0.0, 1.0, c.rgb), con); float l = dot(c.rgb, vec3(0.299, 0.587, 0.114)); c.rgb = mix(vec3(l), c.rgb, sat); c.rgb *= 1.0 - vig * smoothstep(0.18, 0.62, d); c.rgb += (h(vUv * vec2(1080.0, 1920.0)) - 0.5) * grain; gl_FragColor = c;}`});
composer.addPass(GRADE);

// ------------------------------------------------------------------ test views (the timeline follows after the look is chosen)
const $ = id => document.getElementById(id);
const BX = (x0, x1, z0, z1, y1 = 4) => [V3(x0, 0, z0), V3(x1, 0, z0), V3(x0, 0, z1), V3(x1, 0, z1), V3(x0, y1, z0), V3(x1, y1, z0), V3(x0, y1, z1), V3(x1, y1, z1)];
const VIEWS = [
  {u: 0.02, title: 'Was kostet dein Auto<br>im Monat?', sub: 'Dein Auto kostet dich wahrscheinlich doppelt so viel, wie du denkst.', box: BX(-0.5, 4.0, 22.5, 27.5, 1.6), az: 24, el: 15},
  {u: STOPS[1], num: ['157 €', 'im Monat für Sprit und Pflege'], sub: 'Fürs Tanken und die Pflege zahlst du rund 160 Euro im Monat.', box: BX(-16.5, -4.5, 10, 20.5, 4.5), az: 26, el: 22},
  {u: STOPS[2], num: ['116 €', 'im Monat für Versicherung und Steuer'], sub: 'Versicherung und Steuer kosten etwa 115 Euro,', box: BX(5.5, 17, -1, 9.5, 6.5), az: -22, el: 22},
  {u: STOPS[3], lift: 1.5, num: ['87 €', 'im Monat für Werkstatt und Reifen'], sub: 'Werkstatt und Reifen noch einmal knapp 90.', box: BX(-15.5, -5.5, -9, -2.5, 4.5), az: 12, el: 16},
  {u: STOPS[4], sign: true, num: ['182 €', 'Wertverlust im Monat, in 5 Jahren 10.920 €'], sub: 'Der größte Posten fehlt aber noch: der Wertverlust.', box: BX(7, 16.5, -21, -13, 3), az: -24, el: 20},
  {u: 1.0, sign: true, num: ['543 €', 'im Monat für einen neuen VW Golf'], sub: 'Zusammen sind das über 540 Euro im Monat.', all: true}];
VIEWS.forEach(V => {if (V.box) V.fr = fit(V.box, V.az, V.el, FOV, {x0: 60, x1: 1020, y0: 600, y1: 1400});});
const SRC = 'Quelle: ADAC-Autokosten, VW Golf 1.5 TSI GOAL, 5 Jahre, 15.000 km im Jahr · Modell vereinfacht';
function show(k, time = 3) {const V = VIEWS[k]; placeCar(V.u, V.lift ?? 0); CAR.userData.sign.visible = !!V.sign;
  if (V.all) {const [x, y, z, d] = FR; setCam([x, y, z], d, AZ, EL);} else setCam(V.fr.slice(0, 3), V.fr[3], V.az, V.el);
  $('title').innerHTML = V.title || ''; $('title').style.opacity = V.title ? 1 : 0;
  if (V.num) {$('num').innerHTML = V.num[0] + '<small>' + V.num[1] + '</small>'; $('num').style.opacity = 1;} else $('num').style.opacity = 0;
  $('sub').textContent = V.sub; $('sub').style.opacity = 1; $('src').textContent = SRC; $('src').style.opacity = 1;
  for (const w of CAR.userData.wheels) w.rotation.z = -time * 3;
  ST.traverse(o => {if (o.name === 'flag') {const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) {const x = p.getX(i); p.setZ(i, Math.sin(x * 6 + time * 4 + p.getY(i)) * 0.06 * (x + 0.35));} p.needsUpdate = true;}});
  if (FLAKES) {const p = FLAKES.geometry.attributes.position, b = FLAKES.userData.base; for (let i = 0; i < p.count; i++) {p.setY(i, ((b[i * 3 + 1] - time * 1.6) % 22 + 22) % 22); p.setX(i, b[i * 3] + Math.sin(time * 0.8 + i) * 0.3);} p.needsUpdate = true;}
  if (bokeh) bokeh.uniforms.focus.value = cam.position.distanceTo(CAR.position);
  GRADE.uniforms.t.value = time;}
window.TOTAL = 1;
window.renderFrame = () => {show(VIEW); composer.render();};
window.renderView = k => {show(k); composer.render();};
window.renderFrame(0);
window.ready = true;
