// „Wohin geht eigentlich dein Steuergeld?“ – realistische Miniatur-Stadt (30.11.2026, Wunsch des Nutzers: kein Knete-Look).
// Eine Straße läuft in die Tiefe, acht Stationen liegen abwechselnd links und rechts (Staatskasse, Rentenkasse, Bundeswehr, Jobcenter, Bank, Schule, Brücke, Polizei/Krankenhaus).
// Die 100 Münzen der Staatskasse fliegen weg, an jeder Station regnen so viele Münzen auf einen Stapel, wie Euro dorthin gehen (eine Münze = 1 €).
// Werkzeuge (Boden, Figuren, Autos, Fassaden, Licht, Nachbearbeitung) aus auto/src/strasse.js. Seite: stadt.html?s=1|2|3 (1 Morgen-Miniatur, 2 Nacht, 3 Wintermorgen).
// Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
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
const NIGHT = STYLE === 2, SNOW = STYLE === 3, DUSK = STYLE === 4;   // 4 = Abendsonne: low warm sun, first lit windows and street lamps
const VO = 0.15, OUT0 = 58.59, END_V = 62.24;   // +9.84 s: the Ukraine sentence (voice 40.64 s, words_ukraine.json)
const UKT0 = 41.75, UKF = 0.95;   // the two coins leave „alles andere“ for the Ukraine (lift-off of the first coin, flight time)
const WORDS = (await (await fetch('voice/words.json')).json()).words;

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
const EMIT = []; const emitM = (c, day, night) => {const m = glow(c, NIGHT ? night : (DUSK ? (day + night) * 0.4 : day)); EMIT.push(m); return m;};
const pic = (w, h, draw, o = {}) => M(0xffffff, {map: tex(w, h, draw), roughness: o.r ?? 0.6, ...(o.emissive ? {emissive: 0xffffff, emissiveMap: tex(w, h, draw), emissiveIntensity: o.emissive} : {})});
const LIGHTS = []; const lamp = (par, x, y, z, c, I, dist = 9) => {const p = new THREE.PointLight(c, NIGHT ? I : (SNOW ? I * 0.25 : (DUSK ? I * 0.3 : 0)), dist, 1.7); p.position.set(x, y, z); par.add(p); LIGHTS.push(p); return p;};

// ------------------------------------------------------------------ looks
const LOOK = {
  1: {bg: 0xeadbc4, slab: 0xc9ad86, slabTop: 0xcdb493, exp: 0.95, env: 0.35, hemi: [0xfff0dc, 0xc9b498, 0.55], sun: [0xffd9a8, 4.4, 34, 52], grass: 0x8dbb58, asph: '#6d7077', walk: '#d6d0c6'},
  2: {bg: 0x0a0c14, slab: 0x1a1c26, slabTop: 0x23262f, exp: 1.15, env: 0.06, hemi: [0x5d70a8, 0x15131c, 0.22], sun: [0x8ea6ff, 0.55, 48, -40], grass: 0x4c6a45, asph: '#3e4047', walk: '#8d8a86'},
  3: {bg: 0xd3dbe5, slab: 0xaeb9c7, slabTop: 0xe9edf2, exp: 0.95, env: 0.45, hemi: [0xe6eefa, 0x9aa6b6, 0.8], sun: [0xffc58a, 2.6, 14, 58], grass: 0xf3f6fa, asph: '#4c4f57', walk: '#cfd3d8'},
  4: {bg: 0xe9cdb2, slab: 0xa98a6c, slabTop: 0xb99c7e, exp: 1.0, env: 0.25, hemi: [0xffd9b8, 0x8a7a9a, 0.5], sun: [0xffa860, 4.6, 13, 68], grass: 0x8aae52, asph: '#686b73', walk: '#d2c8ba'}}[STYLE];
renderer.toneMappingExposure = LOOK.exp; scene.background = new THREE.Color(LOOK.bg); scene.environmentIntensity = LOOK.env;
scene.add(new THREE.HemisphereLight(...LOOK.hemi));

// ------------------------------------------------------------------ ground: road along z, sidewalks, lots, grass
const X0 = -20, X1 = 20, Z0 = -45, Z1 = 29, RW = 3.5, SW = 2.0;
const WORLD = new THREE.Group(); scene.add(WORLD);
const SLABTOP_M = M(LOOK.slabTop, {visible: false});
add(WORLD, new THREE.BoxGeometry(X1 - X0, 1.2, Z1 - Z0), [M(LOOK.slab), M(LOOK.slab), SLABTOP_M, M(LOOK.slab), M(LOOK.slab), M(LOOK.slab)], 0, -0.6, (Z0 + Z1) / 2);   // the top face lies 5 mm under the grass and is never seen; drawing it let one of its triangles win the depth test in a single overview frame (v 32.52), so it is not drawn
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
  for (const [za, zb] of [[Z0, -26.5], [-23.5, 5.5], [8.5, Z1]]) add(WORLD, new THREE.BoxGeometry(0.16, 0.14, zb - za), M(0xb9b6b0, {roughness: 0.8}), s * (RW + 0.08), 0.07, (za + zb) / 2);}   // curbs, open at the two zebra crossings
add(WORLD, new THREE.BoxGeometry(SW * 2 + RW * 2, 0.12, 0.01), M(LOOK.slab), 0, 0.06, Z1);   // closes the walkway edge
// lane markings: dashed centre line, solid edge lines, a zebra crossing
const paint = M(SNOW ? 0xe8ecf0 : 0xf2f0ea, {roughness: 0.6});
for (let z = Z0 + 1; z < Z1 - 1; z += 4) if (z > -37.8 && z + 2.2 < 23.4 && Math.abs(z + 1.1 - 7.0) > 2.7 && Math.abs(z + 1.1 + 25.0) > 2.7) add(WORLD, new THREE.BoxGeometry(0.14, 0.01, 2.2), paint, 0, 0.026, z + 1.1, false);   // only between the tunnel portals and not on the zebras
for (const s of [-1, 1]) for (const [za, zb] of [[-37.8, -26.6], [-23.4, 5.4], [8.6, 23.4]]) add(WORLD, new THREE.BoxGeometry(0.12, 0.01, zb - za), paint, s * (RW - 0.3), 0.026, (za + zb) / 2, false);
for (const zz of [7.0, -25.0]) for (let i = 0; i < 7; i++) add(WORLD, new THREE.BoxGeometry(0.55, 0.012, 3.0), paint, -RW + 0.55 + i * 1.0, 0.03, zz, false);   // two zebra crossings (people cross here, cars stop)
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
  for (const s of [-1, 1]) add(G, rb(0.08, 0.5, 0.08, 0.02), darkM, s * w * 0.35, 0.1, -0.06); SIGNS.push(G);
  if (NIGHT) lamp(G, 0, 0.75, 1.2, new THREE.Color(fg).getHex(), 3, 5); return G;}
// building box with a window band; facades get a texture with real window frames
function facadeTex(cols, rows, wallC, frameC, lit = 0, door = -1) {return tex(512, 512, (g, w, h) => {g.fillStyle = wallC; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 1500; i++) {g.fillStyle = `rgba(0,0,0,${R() * 0.04})`; g.fillRect(R() * w, R() * h, 2, 2);}
  const cw = w / cols, rh = h / rows; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {if (r === rows - 1 && c === door) continue; const x = c * cw + cw * 0.18, y = r * rh + rh * 0.2, ww = cw * 0.64, hh = rh * 0.55;
    g.fillStyle = frameC; g.fillRect(x - 5, y - 5, ww + 10, hh + 10); const on = lit && R() < lit; g.fillStyle = on ? '#ffd79a' : (NIGHT ? '#1c2230' : '#8fa6b8'); g.fillRect(x, y, ww, hh);
    if (!on) {const gr = g.createLinearGradient(x, y, x + ww, y + hh); gr.addColorStop(0, 'rgba(255,255,255,0.35)'); gr.addColorStop(0.5, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x, y, ww, hh);}
    g.fillStyle = frameC; g.fillRect(x + ww / 2 - 2, y, 4, hh); g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(x - 6, y + hh + 5, ww + 12, 6);}});}
function snowCap(par, w, d, x, y, z) {if (!SNOW) return; add(par, rb(w + 0.1, 0.18, d + 0.1, 0.08), snowM, x, y + 0.09, z);}

// ------------------------------------------------------------------ buildings
const hexc = c => '#' + new THREE.Color(c).getHexString();
const LIT = NIGHT ? 0.6 : (SNOW ? 0.35 : (DUSK ? 0.4 : 0));
const facM = (t, i = 0.7) => M(0xffffff, {map: t, roughness: 0.85, emissive: NIGHT || SNOW || DUSK ? 0xffffff : 0, emissiveMap: NIGHT || SNOW || DUSK ? t : null, emissiveIntensity: NIGHT ? i : 0.2});
// a block with window facades on the front (+z) and both sides, a flat roof with a rim and a door in the front (no window behind the door)
function block(par, x, z, ry, w, d, floors, wallC, o = {}) {const G = grp(par, x, 0, z, ry), hgt = floors * 2.9, cols = o.cols ?? Math.round(w / 2.2), door = o.door ?? Math.floor(cols / 2);
  const fT = facadeTex(cols, floors, hexc(wallC), o.frame ?? '#f6f4ef', LIT, door), sT = facadeTex(o.scols ?? Math.round(d / 2.3), floors, hexc(wallC), o.frame ?? '#f6f4ef', LIT * 0.7);
  const wall = M(wallC, {roughness: 0.85}), fM = facM(fT), sM = facM(sT, 0.6);
  add(G, new THREE.BoxGeometry(w, hgt, d), [sM, sM, wall, wall, fM, wall], 0, hgt / 2, 0);
  add(G, rb(w + 0.3, 0.35, d + 0.3, 0.05), M(o.roof ?? 0x5d6470, {roughness: 0.6}), 0, hgt + 0.17, 0); snowCap(G, w + 0.3, d + 0.3, 0, hgt + 0.35, 0);
  if (door >= 0) {const dx = (door + 0.5) / cols * w - w / 2; add(G, rb(Math.min(1.5, w / cols * 0.8), 2.3, 0.14, 0.03), M(o.doorC ?? 0x3a3f48, {roughness: 0.4}), dx, 1.15, d / 2 + 0.07);
    add(G, rb(Math.min(2.2, w / cols * 1.1), 0.12, 1.0, 0.03), M(o.roof ?? 0x5d6470), dx, 2.55, d / 2 + 0.5);}
  G.userData.h = hgt; return G;}
const SIGNS = [];   // signs on the roofs (never over windows)
// big golden coins: one coin = 1 €
const CR = 0.75, CH = 0.24, coinGeo = new THREE.CylinderGeometry(CR, CR, CH, 48);
const coinTop = tex(256, 256, (g, w, h) => {g.fillStyle = '#f0c04e'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c99a2e'; g.lineWidth = 12; g.beginPath(); g.arc(w / 2, h / 2, w * 0.41, 0, 7); g.stroke();
  g.fillStyle = '#c38f27'; g.font = '800 140px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('€', w / 2 - 4, h / 2 + 6);});
const cEdge = M(0xe0a93a, {roughness: 0.3, metalness: 0.75, emissive: NIGHT ? 0x5a3c0c : 0}), cTop = M(0xffffff, {map: coinTop, roughness: 0.3, metalness: 0.6, emissive: NIGHT ? 0x4a3410 : 0});
const COINM = [cEdge, cTop, cTop], GHOSTM = COINM.map(m => {const g = m.clone(); g.transparent = true; g.opacity = 0.3; g.depthWrite = false; return g;});
const coin = (par, m = COINM) => add(par, coinGeo, m, 0, 0, 0);
const padM = concreteM;

// stations along the road, alternating left (side -1) and right (+1), from the front to the back
const ST = [{k: 'kasse', side: -1, z: 19}, {k: 'rente', side: 1, z: 11, n: 23, name: 'Rente'}, {k: 'bund', side: -1, z: 3, n: 20, name: 'Bundeswehr'}, {k: 'sozial', side: 1, z: -5, n: 13, name: 'Bürgergeld & Co.'},
  {k: 'zins', side: -1, z: -13, n: 7, name: 'Zinsen'}, {k: 'bild', side: 1, z: -21, n: 7, name: 'Bildung & Forschung'}, {k: 'verk', side: -1, z: -29, n: 5, name: 'Straßen & Schienen'}, {k: 'rest', side: 1, z: -37, n: 25, name: 'Alles andere'},
  {k: 'ukr', side: -1, z: -43.8, n: 2, name: 'Ukraine'}];   // „gut zwei Euro davon“: two of the 25 coins fly over to the Ukraine aid depot (left, beside the back tunnel)
const B = Object.fromEntries(ST.map(s => [s.k, s]));
const XB = 13.2, XS = 8.0, ZS = 5.2;   // building centre |x|, coin stack |x| and its z offset (beside the front end of the building, near the road)
// the buildings face the road (their front +z turns to the road), so the camera looks across the road at each station and no station stands in front of another
for (const s of ST) {s.xb = s.side * XB; s.xs = s.side * XS; s.zs = s.z + ZS; s.G = grp(WORLD, s.xb, 0, s.z - 1.2, s.side < 0 ? PI / 2 : -PI / 2);
  if (s.k === 'ukr') {s.xs = -10.5; s.zs = -38.6; s.G.position.set(-15.9, 0, -40.9);}   // the stack 4.3 m away from the back tunnel hill, so the hill never hides it
  plane(WORLD, s.side < 0 ? -RW - SW - 13.8 : RW + SW, s.side < 0 ? -RW - SW : RW + SW + 13.8, s.k === 'ukr' ? -44.6 : s.z - 6.6, s.k === 'ukr' ? -35.8 : s.z + (s.k === 'kasse' ? 9.0 : 6.6), lotM, 0.04);   // the lot of the station
  if (s.n) add(WORLD, new THREE.CylinderGeometry(CR + 0.35, CR + 0.45, 0.16, 40), padM, s.xs, 0.12, s.zs);}

// Staatskasse: podium, six columns, frieze with the name, pediment; the 100 coins on the forecourt
{const s = B.kasse, G = s.G, stone = M(0xebe4d6, {roughness: 0.8}), stone2 = M(0xf6f2ea, {roughness: 0.7});
  add(G, rb(10.4, 0.8, 9.4, 0.06), M(0xd9d1c1, {roughness: 0.85}), -1.0, 0.4, 0);
  for (let i = 0; i < 3; i++) add(G, rb(6.0, 0.27, 0.6, 0.03), M(0xd9d1c1), -1.0, 0.13 + i * 0.27, 4.85 + (2 - i) * 0.55);
  const sT = facadeTex(3, 2, '#ebe4d6', '#f6f2ea', LIT * 0.7); const sM = facM(sT, 0.6);
  add(G, new THREE.BoxGeometry(8.6, 6.4, 6.4), [sM, sM, stone, stone, stone, stone], -1.0, 4.0, -1.0);
  add(G, rb(1.8, 3.2, 0.14, 0.03), M(0x5a4030, {roughness: 0.5}), -1.0, 2.4, 2.27);
  for (let i = 0; i < 6; i++) add(G, new THREE.CylinderGeometry(0.33, 0.38, 5.6, 18), stone2, -1.0 - 4.0 + i * 1.6, 3.6, 3.7);
  add(G, rb(9.6, 1.1, 2.8, 0.05), stone2, -1.0, 6.95, 3.0);
  const fr = tex(1024, 110, (g, w, h) => {g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, w, h); T2(g, 'STAATSKASSE', w / 2, h / 2 + 4, '800 78px "Inter Tight"', NIGHT ? '#2a2c31' : '#3b3f4a');});
  SIGNS.push(add(G, new THREE.PlaneGeometry(8.6, 0.93), M(0xffffff, {map: fr, roughness: 0.7, emissive: NIGHT ? 0xffffff : 0, emissiveMap: NIGHT ? fr : null, emissiveIntensity: 0.35}), -1.0, 6.95, 4.41, false));
  add(G, rb(9.8, 0.5, 8.6, 0.05), stone2, -1.0, 7.7, 0.1); add(G, rb(10.0, 0.18, 8.8, 0.04), M(0xd9d1c1), -1.0, 8.0, 0.1); snowCap(G, 10.0, 8.8, -1.0, 8.09, 0.1);   // flat roof with a cornice (a gable would cut the sign)
  roofSign(G, 1.2, 8.1, -0.4, s.side * PI / 3, 'STAATSKASSE', '#ffffff', '#3b3f4a', 6.4);
  if (NIGHT || SNOW) lamp(G, -1.0, 5.5, 5.5, 0xffe2b0, 14, 10);}
const KC = []; {const s = B.kasse; for (let c = 0; c < 2; c++) for (let r = 0; r < 5; r++) {const x = s.side * (9.9 + r * 1.9), z = s.z + 6.0 + c * 1.9;   // 4 m from the walkway: the green tunnel hill must not hide any stack
    add(WORLD, new THREE.CylinderGeometry(CR + 0.1, CR + 0.15, 0.12, 32), padM, x, 0.1, z);
    for (let j = 0; j < 10; j++) {const m = coin(WORLD); m.position.set(x, 0.16 + CH * (j + 0.5), z); m.rotation.y = R() * 6; KC.push({m, x, z, y: m.position.y, c, r, j});}}}
// Rentenkasse: three floors with balconies, an older couple on a bench
{const s = B.rente, G = block(s.G, 0, 0, 0, 9.0, 7.0, 3, 0xe9c2a6, {roof: 0x6b5a50});
  for (let f = 1; f < 3; f++) for (const bx of [-2.9, 2.9]) {add(G, rb(2.2, 0.15, 1.0, 0.03), M(0xf4efe6), bx, f * 2.9, 3.95); add(G, rb(2.2, 0.8, 0.06, 0.02), M(0xf4efe6, {transparent: true, opacity: 0.85}), bx, f * 2.9 + 0.45, 4.43);}
  roofSign(G, -2.4, G.userData.h + 0.35, 0.8, s.side * PI / 3, 'RENTENKASSE', '#ffffff', '#5b3f8a', 6.6);
  bench(WORLD, s.side * 14.6, s.z + 4.6, PI);
  human(WORLD, s.side * 13.6, s.z + 5.8, -0.4, {shirt: 0x8d9bb0, pants: 0x4a4f5a, hair: 0xe6e2da, skin: SKIN[0]});
  human(WORLD, s.side * 15.4, s.z + 5.7, 0.3, {shirt: 0xb59ac8, pants: 0x5a5560, hair: 0xf2efe8, skin: SKIN[1]});
  add(WORLD, new THREE.CylinderGeometry(0.03, 0.03, 1.0, 8), M(0x6b4a2a), s.side * 13.2, 0.62, s.z + 5.9);
  bush(WORLD, s.side * 18.6, s.z + 5.6, 1.0); tree(WORLD, s.side * 18.4, s.z - 5.4, 0.85);}
// Bundeswehr: barracks with a sign on the roof, a gate barrier and an olive truck
{const s = B.bund, G = block(s.G, 0, 0, 0, 10.0, 6.4, 2, 0xcfc9a8, {roof: 0x5c6046, frame: '#e9e5d0'});
  roofSign(G, 2.6, G.userData.h + 0.35, 0.6, s.side * PI / 3, 'BUNDESWEHR', '#3e4a2f', '#ffffff', 6.4);
  const ol = M(0x5d6a45, {roughness: 0.6}), T = grp(WORLD, s.side * 15.6, 0, s.z + 5.4, 0);
  add(T, rb(4.0, 2.2, 2.3, 0.08), M(0x6a7650, {roughness: 0.7}), -1.0, 1.75, 0); add(T, rb(1.8, 1.9, 2.3, 0.15), ol, 1.95, 1.45, 0); add(T, rb(0.06, 0.8, 2.0, 0.02), M(0x1b2129, {roughness: 0.1, metalness: 0.5}), 2.86, 1.85, 0, false);
  add(T, rb(5.8, 0.25, 2.2, 0.05), M(0x2a2c31), 0.0, 0.6, 0);
  for (const wx of [-2.2, -1.0, 2.0]) for (const wz of [-1, 1]) add(T, new THREE.CylinderGeometry(0.5, 0.5, 0.35, 20).rotateX(PI / 2), M(0x1b1c20, {roughness: 0.85}), wx, 0.5, wz * 1.05);
  {const gb = grp(WORLD, s.side * 6.3, 0, s.z - 5.6); add(gb, rb(0.4, 1.1, 0.4, 0.05), M(0xe8e6e0), 0, 0.55, 0); add(gb, rb(0.12, 0.12, 4.4, 0.03), M(0xf2f2f0), 0, 1.0, -2.2);
    for (let i = 0; i < 4; i++) add(gb, rb(0.13, 0.13, 0.5, 0.02), M(0x2a2c31), 0, 1.0, -0.6 - i * 1.0);}
  human(WORLD, s.side * 8.6, s.z - 2.0, -s.side * PI / 2 + 0.5, {shirt: 0x5d6a45, pants: 0x4c5638, hair: 0x2a1d16, cap: 0x4c5638});}
// Jobcenter: office with people waiting at the door
{const s = B.sozial, G = block(s.G, 0, 0, 0, 9.0, 7.0, 3, 0xc5d0da, {roof: 0x56606c});
  roofSign(G, -2.4, G.userData.h + 0.35, 0.8, s.side * PI / 3, 'JOBCENTER', '#ffffff', '#26375a', 6.0);
  [[0xb07a5a, 0x2b2f38], [0x5f7f6d, 0x3a3a40], [0x8a5a7a, 0x34363d], [0x37506b, 0x2b2f38]].forEach(([sh, pa], i) => human(WORLD, s.side * (8.7 + i * 0.12), s.z - 2.6 + i * 0.95, PI + 0.15, {shirt: sh, pants: pa, hair: [0x3b2a20, 0x6b4a2c, 0x1e1612, 0x8a6a4a][i], skin: SKIN[i % 3]}));
  bush(WORLD, s.side * 18.6, s.z + 5.4, 1.1); tree(WORLD, s.side * 18.5, s.z - 5.6, 0.9, 'fir');}
// Bank: a glass tower with a percent sign on the roof
{const s = B.zins, G = grp(s.G, 0, 0, 0), hgt = 3 * 2.9;
  const gT = tex(512, 512, (g, w, h) => {g.fillStyle = NIGHT ? '#1a2332' : '#7f97ad'; g.fillRect(0, 0, w, h); for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) {const on = LIT && R() < LIT * 0.8;
      g.fillStyle = on ? '#ffe1a8' : (NIGHT ? '#22304a' : '#9fb6ca'); g.fillRect(c * 128 + 8, r * 170 + 14, 112, 142); if (!on) {const gr = g.createLinearGradient(c * 128, r * 170, c * 128 + 128, r * 170 + 170); gr.addColorStop(0, 'rgba(255,255,255,0.4)'); gr.addColorStop(0.6, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(c * 128 + 8, r * 170 + 14, 112, 142);}}
    g.fillStyle = '#d8dde3'; for (let c = 0; c <= 4; c++) g.fillRect(c * 128 - 4, 0, 8, h); for (let r = 0; r <= 3; r++) g.fillRect(0, r * 170 - 4, w, 10);});
  const gM = facM(gT, 0.8); gM.roughness = 0.2; gM.metalness = 0.3;
  add(G, new THREE.BoxGeometry(7.6, hgt, 6.6), [gM, gM, M(0xd8dde3), M(0xd8dde3), gM, gM], 0, hgt / 2, 0);
  add(G, rb(7.9, 0.4, 6.9, 0.05), M(0xc9ced6, {roughness: 0.5}), 0, hgt + 0.2, 0); snowCap(G, 7.9, 6.9, 0, hgt + 0.4, 0);
  add(G, rb(8.4, 3.0, 7.4, 0.05), M(0xe6e8ec, {roughness: 0.6}), 0, 1.5, 0); add(G, rb(2.0, 2.4, 0.14, 0.03), M(0x2e3640, {roughness: 0.3}), 0, 1.2, 3.75);
  const pT = tex(256, 256, (g, w, h) => {g.fillStyle = '#26375a'; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 4, 0, 7); g.fill(); T2(g, '%', w / 2, h / 2 + 8, '800 170px "Inter Tight"', '#ffffff');});
  const pc = grp(G, 0, hgt + 0.4, -0.6, s.side * PI / 3); SIGNS.push(pc); add(pc, rb(0.3, 1.2, 0.3, 0.05), darkM, 0, 0.6, 0); add(pc, new THREE.CylinderGeometry(1.6, 1.6, 0.22, 40).rotateX(PI / 2), M(0x26375a), 0, 2.6, 0);
  add(pc, new THREE.CircleGeometry(1.55, 40), M(0xffffff, {map: pT, roughness: 0.4, emissive: NIGHT ? 0xffffff : 0, emissiveMap: NIGHT ? pT : null, emissiveIntensity: 0.9}), 0, 2.6, 0.115, false);
  {const bT = tex(512, 96, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); T2(g, 'BANK', w / 2, h / 2 + 4, '800 72px "Inter Tight"', '#26375a');});
    SIGNS.push(add(G, new THREE.PlaneGeometry(3.0, 0.56), M(0xffffff, {map: bT, roughness: 0.4}), 0, 2.71, 3.71, false));}   // flat on the windowless base, above the door
  car(WORLD, s.side * 15.4, s.z + 4.9, PI, 0x2e3a4d, {plate: 'F·ZN 27', snowRoof: SNOW}); tree(WORLD, s.side * 18.4, s.z - 5.4, 0.9);}
// Schule with an observatory dome on the roof, a child with a backpack
{const s = B.bild, G = block(s.G, 0, 0, 0, 10.0, 7.0, 2, 0xe9cf8a, {roof: 0x7a6a50, door: 2, cols: 5});
  roofSign(G, -2.4, G.userData.h + 0.35, 0.8, s.side * PI / 3, 'SCHULE', '#ffffff', '#3a5a2e', 4.4);
  add(G, new THREE.CylinderGeometry(1.4, 1.4, 1.0, 32), M(0xeeeeee), 3.0, G.userData.h + 0.85, -1.2); add(G, new THREE.SphereGeometry(1.4, 32, 16, 0, PI * 2, 0, PI / 2), M(0xf6f6f6, {roughness: 0.35, metalness: 0.2}), 3.0, G.userData.h + 1.35, -1.2);
  add(G, rb(0.4, 1.3, 0.4, 0.05), darkM, 3.0, G.userData.h + 2.2, -0.4).rotation.x = -0.6;
  {const c = tex(128, 128, (g) => {g.fillStyle = '#fff'; g.beginPath(); g.arc(64, 64, 60, 0, 7); g.fill(); g.strokeStyle = '#2a2c31'; g.lineWidth = 6; g.beginPath(); g.arc(64, 64, 56, 0, 7); g.stroke(); g.lineWidth = 7; g.beginPath(); g.moveTo(64, 64); g.lineTo(64, 24); g.moveTo(64, 64); g.lineTo(92, 74); g.stroke();});
    add(G, new THREE.CircleGeometry(0.6, 32), M(0xffffff, {map: c}), -4.0, G.userData.h - 0.95, 3.52, false);}   // clock high up, between the window columns
  human(WORLD, s.side * 11.6, s.z + 4.8, PI + 0.4, {shirt: 0xe07aa0, pants: 0x3a4a6a, hair: 0x8a5a3a, skin: SKIN[0]}).G.scale.setScalar(0.7);
  human(WORLD, s.side * 12.8, s.z + 5.3, PI - 0.3, {shirt: 0x4a8ac4, pants: 0x2b2f38, hair: 0x2a1d16, skin: SKIN[2]}).G.scale.setScalar(0.65);
}
// Straßen und Schienen: a railway bridge with a train over a side road, a road works corner
{const s = B.verk, G = grp(s.G, 0, 0, 0); const con = M(0xcfcac0, {roughness: 0.85, bumpMap: NZ, bumpScale: 0.4});
  plane(G, -6.0, 6.0, -1.6, 1.6, asphM, 0.06);
  for (const px of [-4.2, 4.2]) add(G, rb(1.0, 4.4, 2.6, 0.05), con, px, 2.2, -2.6);
  add(G, rb(12.6, 0.7, 2.8, 0.05), con, 0, 4.75, -2.6); add(G, rb(12.6, 0.35, 0.15, 0.02), metalM, 0, 5.3, -1.25); add(G, rb(12.6, 0.35, 0.15, 0.02), metalM, 0, 5.3, -3.95);
  for (const rz of [-2.1, -3.1]) add(G, rb(12.6, 0.12, 0.12, 0.02), metalM, 0, 5.17, rz, false);
  for (let i = 0; i < 2; i++) {const tx = -3.0 + i * 5.6, T = grp(G, tx, 5.2, -2.6); add(T, rb(5.2, 2.4, 2.4, 0.3), M(0xf2f2f0, {roughness: 0.45}), 0, 1.35, 0);
    add(T, rb(5.22, 0.4, 2.42, 0.06), M(0x2aa198), 0, 0.5, 0); const wM = M(NIGHT ? 0xffe0b0 : 0x2b3442, {roughness: 0.1, metalness: 0.4, emissive: NIGHT ? 0xffd090 : 0, emissiveIntensity: 0.9});
    add(T, rb(4.6, 0.7, 2.43, 0.05), wM, 0, 1.7, 0, false);}
  car(G, 1.5, 0.0, 0, 0xd9a43a, {plate: 'B·AU 5', snowRoof: SNOW}).position.y = 0.06;
  for (let i = 0; i < 4; i++) {const cz = add(G, new THREE.ConeGeometry(0.25, 0.75, 16), M(0xf08a2c), -1.0 + i * 0.9, 0.42, 3.4); add(G, new THREE.CylinderGeometry(0.22, 0.22, 0.12, 16), M(0xf6f6f6), -1.0 + i * 0.9, 0.5, 3.4, false);}
  add(G, rb(3.4, 0.9, 0.12, 0.03), pic(256, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#ffffff' : '#f08a2c'; g.beginPath(); g.moveTo(i * 36, h); g.lineTo(i * 36 + 36, 0); g.lineTo(i * 36 + 72, 0); g.lineTo(i * 36 + 36, h); g.fill();}}), 2.6, 0.9, 3.6);
}
// Alles andere: police station with a patrol car, a hospital
{const s = B.rest, P = block(s.G, 3.0, 0.4, 0, 5.4, 6.2, 2, 0xf3f3f5, {roof: 0x4a5260, cols: 2, door: 0});   // the lower police station in front, the hospital behind it (its sign stays visible above)
  add(P, rb(5.45, 0.5, 6.25, 0.02), M(0x2f6fd6, {roughness: 0.5}), 0, 2.95, 0); roofSign(P, -0.6, P.userData.h + 0.35, 0.6, s.side * PI / 3, 'POLIZEI', '#2f6fd6', '#ffffff', 4.2);
  const Hh = block(s.G, -2.6, -0.4, 0, 5.2, 7.0, 3, 0xf6f6f8, {roof: 0x8a94a2, cols: 2, door: 1});
  {const hs = grp(Hh, 0, Hh.userData.h + 0.35, 0.6); SIGNS.push(hs); add(hs, rb(0.12, 1.0, 0.12, 0.02), darkM, -0.8, 0.5, 0); add(hs, rb(0.12, 1.0, 0.12, 0.02), darkM, 0.8, 0.5, 0);
    const hT = tex(128, 128, (g, w, h) => {g.fillStyle = '#2f6fd6'; g.fillRect(0, 0, w, h); T2(g, 'H', w / 2, h / 2 + 6, '800 100px "Inter Tight"', '#ffffff');});
    add(hs, rb(2.2, 2.2, 0.16, 0.05), darkM, 0, 2.0, -0.06); add(hs, new THREE.PlaneGeometry(2.0, 2.0), M(0xffffff, {map: hT, roughness: 0.4, emissive: NIGHT ? 0xffffff : 0, emissiveMap: NIGHT ? hT : null, emissiveIntensity: 0.8}), 0, 2.0, 0.03, false);}
  const pcar = car(WORLD, s.side * 12.4, s.z + 5.7, 0, 0xf4f4f2, {plate: 'POL 110', snowRoof: SNOW});
  add(pcar.userData.B, rb(4.2, 0.18, 1.86, 0.03), M(0x2f6fd6, {roughness: 0.4}), 0, 0.72, 0, false); add(pcar.userData.B, rb(0.9, 0.16, 1.0, 0.05), emitM(0x3aa0ff, 0.6, 2.4), -0.4, 1.47, 0, false);
  human(WORLD, s.side * 15.6, s.z + 5.6, PI + 0.3, {shirt: 0x2f4f8f, pants: 0x2a2f45, hair: 0x2a1d16, cap: 0x2a2f45, skin: SKIN[1]});
}
// more of the town: lamps, bins, bus stop, bikes, parked cars, playground, road works, tunnels
const LAMPZ = []; for (let z = Z1 - 6; z > Z0 + 6; z -= 10) {streetLamp(WORLD, -RW - 0.6, z, -1); LAMPZ.push([-RW - 0.6, z]); if (z - 5 > -37.5) {streetLamp(WORLD, RW + 0.6, z - 5, 1); LAMPZ.push([RW + 0.6, z - 5]);}}   // none inside the tunnel hills
// bins next to some lamps (outside the walking line at |x| 4.6)
for (const [x, z] of LAMPZ.filter((_, i) => i % 3 === 0).filter(([, z]) => z + 1.2 < 23.0 && z + 1.2 > -37.5)) {const b = grp(WORLD, Math.sign(x) * 5.25, 0.12, z + 1.2); add(b, new THREE.CylinderGeometry(0.22, 0.19, 0.8, 16), M(0x3e5a4a, {roughness: 0.6}), 0, 0.4, 0); add(b, new THREE.CylinderGeometry(0.24, 0.24, 0.05, 16), darkM, 0, 0.82, 0);}
// a bicycle (two wheels, a frame, handlebar and saddle), front along +x
function bike(par, x, z, ry, col) {const G = grp(par, x, 0.12, z, ry); const tyre = M(0x1d1d20, {roughness: 0.8}), fr = M(col, {roughness: 0.4, metalness: 0.3});
  for (const wx of [-0.52, 0.52]) add(G, new THREE.TorusGeometry(0.33, 0.035, 8, 24), tyre, wx, 0.36, 0, false);
  const tube = (a, b) => {const d = b.clone().sub(a), m = add(G, new THREE.CylinderGeometry(0.022, 0.022, d.length(), 6), fr, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2, false); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); return m;};
  const p = {r: V3(-0.52, 0.36, 0), b: V3(-0.05, 0.36, 0), s: V3(-0.2, 0.82, 0), h: V3(0.38, 0.92, 0), f: V3(0.52, 0.36, 0)};
  tube(p.r, p.b); tube(p.b, p.s); tube(p.r, p.s); tube(p.s, p.h); tube(p.b, p.h); tube(p.h, p.f);
  add(G, rb(0.22, 0.05, 0.1, 0.02), darkM, -0.22, 0.86, 0, false); add(G, rb(0.04, 0.04, 0.5, 0.01), darkM, 0.38, 0.95, 0, false); return G;}
const bikeRack = (x, z, ry, n) => {const G = grp(WORLD, x, 0, z, ry); for (let i = 0; i < n; i++) {add(G, new THREE.TorusGeometry(0.32, 0.03, 6, 16, PI), metalM, 0, 0.12, -1.0 + i * 0.7).rotation.y = PI / 2;
  if (i % 2 === 0 || n < 3) bike(G, 0.1, -1.0 + i * 0.7 + 0.1, 0, [0x2f6fb0, 0x3e8a4f, 0xd9a33a, 0x6b6f86][i % 4]);} return G;};
// planters and low hedges along the lot fronts (low, so they never hide a facade)
function planter(x, z, w = 1.6) {const G = grp(WORLD, x, 0.04, z); add(G, rb(0.7, 0.45, w, 0.05), concreteM, 0, 0.23, 0); for (let i = 0; i < 3; i++) add(G, new THREE.IcosahedronGeometry(0.32, 1), M([0x6f9a50, 0x7fa65a, 0x5f8a48][i], {roughness: 0.95, flatShading: true}), (R() - 0.5) * 0.2, 0.6, -w / 3 + i * w / 3);
  for (let i = 0; i < 4; i++) add(WORLD, new THREE.SphereGeometry(0.07, 8, 6), M([0xf2c230, 0xe88ab0, 0xffffff, 0x9a7ad8][i]), x + (R() - 0.5) * 0.4, 0.82, z - w / 2.5 + i * w / 5, false); return G;}
const hedge = (x, z, len, alongZ = true) => add(WORLD, rb(alongZ ? 0.6 : len, 0.8, alongZ ? len : 0.6, 0.2), M(0x5f8a48, {roughness: 0.95, bumpMap: NZF, bumpScale: 1.2}), x, 0.44, z);
// grass strips between the lots: trees, bushes, benches
for (const [x, z] of [[-12, 11.0], [12, 2.9], [-12, -5.0], [12, -13.0], [-12, -21.0], [12, -29.0]]) {tree(WORLD, Math.sign(x) * 17.8, z, 0.75 + R() * 0.2, R() < 0.35 ? 'fir' : 'round'); bush(WORLD, Math.sign(x) * 10.5, z, 0.8);}
for (const [x, z] of [[-18.6, 26.5], [18.6, 26.6], [-18.6, -8.6], [18.7, -40.2], [-18.6, -40.4]]) {const t = tree(WORLD, x, z, 0.7 + R() * 0.3, R() < 0.3 ? 'fir' : 'round');
  if (x < 0 && (z > 20 || z < -40)) WORLD.remove(t);}   // no tree at the left corners any more (front: the coins of the Staatskasse, back: the Ukraine aid depot); built and removed so the random sequence stays the same
// bus stop with a shelter in the grass strip between Jobcenter and Rentenkasse, people waiting
{const BS = grp(WORLD, 6.6, 0.12, 3.0, PI); const gl = new THREE.MeshStandardMaterial({color: 0xcfe2ee, transparent: true, opacity: 0.35, roughness: 0.05, depthWrite: false});
  add(BS, rb(1.3, 0.1, 2.6, 0.03), darkM, 0, 2.5, 0); for (const z of [-1.25, 1.25]) add(BS, rb(0.08, 2.5, 0.08, 0.02), darkM, -0.55, 1.25, z);
  add(BS, new THREE.PlaneGeometry(2.5, 2.0).rotateY(PI / 2), gl, -0.6, 1.2, 0, false); add(BS, rb(0.4, 0.06, 1.8, 0.02), M(0x9a6a43), -0.3, 0.48, 0);
  add(BS, new THREE.CylinderGeometry(0.04, 0.04, 2.8, 8), metalM, 0.5, 1.4, -1.6); add(BS, new THREE.CylinderGeometry(0.3, 0.3, 0.04, 20).rotateX(PI / 2), pic(64, 64, (g) => {g.fillStyle = '#f2c230'; g.beginPath(); g.arc(32, 32, 31, 0, 7); g.fill(); g.fillStyle = '#2e7d3a'; g.beginPath(); g.arc(32, 32, 26, 0, 7); g.fill(); T2(g, 'H', 32, 34, '800 36px "Inter Tight"', '#f2c230');}), 0.5, 2.7, -1.6).rotation.y = PI / 2;
  human(WORLD, 6.3, 2.4, -PI / 2, {shirt: 0x9b7a4a, pants: 0x3a3a40, hair: 0x7a5a3a, skin: SKIN[1]}); human(WORLD, 6.3, 3.7, -PI / 2 - 0.3, {shirt: 0x4a6a9a, pants: 0x2b2f38, hair: 0x2a1d16, skin: SKIN[2], short: true});}
// parked cars on the lots (behind the buildings or at the plate edge, never in front of a facade)
car(WORLD, 18.0, 8.6, PI / 2, 0x8d9299, {plate: 'R·EN 1'}); car(WORLD, 18.0, -7.0, PI / 2, 0x2e3a4d, {plate: 'J·C 22'});
// bike racks and planters in front of the Jobcenter, the school and the Rentenkasse
bikeRack(7.2, -10.4, 0, 4); bikeRack(7.2, -26.2, 0, 4); bikeRack(-7.2, -18.4, PI, 3);
planter(6.1, 8.0); planter(6.1, -8.8); planter(-6.1, 6.5); planter(-6.1, -16.0); planter(6.1, -23.4); planter(-6.1, 15.2, 1.4);
hedge(19.4, -22.6, 9.2); hedge(-19.4, -13.0, 12.4);
// the Bundeswehr lot gets a fence along the back and a guard house at the gate
{const s = B.bund; for (let i = 0; i <= 12; i++) add(WORLD, rb(0.08, 1.6, 0.08, 0.02), metalM, -19.4, 0.8, s.z - 6.2 + i * 1.03, false); add(WORLD, rb(0.05, 0.05, 12.4, 0.01), metalM, -19.4, 1.5, s.z, false); add(WORLD, rb(0.05, 0.05, 12.4, 0.01), metalM, -19.4, 0.7, s.z, false);
  const GH = grp(WORLD, -7.0, 0, s.z - 3.6); add(GH, rb(1.4, 2.3, 1.4, 0.05), M(0xcfc9a8), 0, 1.15, 0); add(GH, rb(1.6, 0.15, 1.6, 0.03), M(0x5c6046), 0, 2.38, 0); add(GH, new THREE.PlaneGeometry(0.9, 0.7).rotateY(PI / 2), M(0x9db3c3, {roughness: 0.05, metalness: 0.3}), 0.71, 1.5, 0, false);}
// school: a small playground (swing and slide) at the front corner, away from the stack
{const PG = grp(WORLD, 17.6, 0.04, -16.0); add(PG, rb(3.2, 0.03, 3.6, 0.05), M(0xd8b98a, {roughness: 1}), 0, 0.02, 0);
  for (const sz of [-1.2, 1.2]) {const a = add(PG, rb(0.08, 2.2, 0.08, 0.02), M(0x2f6fb0), -0.4, 1.0, sz); a.rotation.x = sz * 0.12; const b = add(PG, rb(0.08, 2.2, 0.08, 0.02), M(0x2f6fb0), 0.4, 1.0, sz); b.rotation.x = sz * 0.12;}
  add(PG, rb(0.08, 0.08, 2.5, 0.02), M(0x2f6fb0), 0, 2.08, 0); for (const sz of [-0.5, 0.5]) {add(PG, rb(0.4, 0.05, 0.25, 0.02), M(0xd9a33a), 0, 0.5, sz); add(PG, new THREE.CylinderGeometry(0.01, 0.01, 1.55, 4), darkM, 0, 1.3, sz - 0.1, false); add(PG, new THREE.CylinderGeometry(0.01, 0.01, 1.55, 4), darkM, 0, 1.3, sz + 0.1, false);}
  human(PG, 0.9, 1.1, -PI / 2, {shirt: 0xe07aa0, pants: 0x3a4a6a, hair: 0xd9a441, skin: SKIN[0]}).G.scale.setScalar(0.62);}
// hospital: an ambulance in front of the entrance side, at the plate edge
{const A = grp(WORLD, 18.3, 0.02, -33.6, PI / 2); add(A, rb(5.0, 2.2, 2.0, 0.12), M(0xf6f6f4, {roughness: 0.4}), 0, 1.45, 0); add(A, rb(5.02, 0.35, 2.02, 0.05), M(0xf2a23a), 0, 1.1, 0);
  add(A, rb(1.0, 0.7, 1.9, 0.05), M(0x1b2129, {roughness: 0.1, metalness: 0.5}), 2.1, 1.95, 0, false); add(A, rb(0.6, 0.18, 1.0, 0.05), emitM(0x3aa0ff, 0.6, 2.2), 0.8, 2.64, 0, false);
  for (const wx of [-1.6, 1.6]) for (const wz of [-1, 1]) add(A, new THREE.CylinderGeometry(0.42, 0.42, 0.3, 20).rotateX(PI / 2), M(0x1b1c20, {roughness: 0.85}), wx, 0.42, wz * 0.95);}
// road works next to the railway bridge: a small excavator and workers in orange
{const s = B.verk, E = grp(WORLD, -17.2, 0.04, s.z + 5.6, 0.4); const yel = M(0xf2c230, {roughness: 0.5});
  add(E, rb(2.4, 0.5, 1.6, 0.08), M(0x2a2c31), 0, 0.3, 0); add(E, rb(1.8, 1.1, 1.5, 0.1), yel, 0, 1.1, 0); add(E, rb(0.9, 0.9, 1.3, 0.06), M(0x1b2129, {roughness: 0.1, metalness: 0.4}), -0.35, 1.9, 0);
  const arm1 = add(E, rb(2.2, 0.25, 0.25, 0.05), yel, 1.6, 2.0, 0); arm1.rotation.z = 0.5; const arm2 = add(E, rb(1.6, 0.2, 0.2, 0.05), yel, 2.9, 1.6, 0); arm2.rotation.z = -1.0; add(E, rb(0.6, 0.4, 0.6, 0.05), darkM, 3.3, 0.7, 0);
  for (const [hx, hz, r] of [[-14.8, s.z + 6.4, 0.6], [-13.6, s.z + 5.6, -2.2]]) human(WORLD, hx, hz, r, {shirt: 0xf28a2c, pants: 0x2f3a55, hair: 0x2a1d16, cap: 0xf2c230, vest: 0xf28a2c, skin: SKIN[(hz > 0) ? 1 : 2]});}
// the tunnels at both ends of the street: the traffic drives into a hill and comes out of the other one (closed loop)
const TUN = {front: {z0: 23.5, z1: 29.0, open: -1}, back: {z0: -45.0, z1: -38.0, open: 1}};
for (const [k, t] of Object.entries(TUN)) {const G = grp(WORLD, 0, 0, 0), zc = (t.z0 + t.z1) / 2, d = t.z1 - t.z0, hillM = M(LOOK.grass, {roughness: 0.95, bumpMap: NZF, bumpScale: 1.2});
  const zo = t.open < 0 ? t.z0 : t.z1;   // the side with the portal
  const zEnd = t.open < 0 ? t.z1 : t.z0, inner = M(0x121316, {roughness: 1, side: THREE.DoubleSide});
  for (const sx of [-1, 1]) {add(G, rb(2.0, 2.7, d, 0.2), hillM, sx * 4.8, 1.35, zc); add(G, new THREE.PlaneGeometry(d, 2.6).rotateY(PI / 2), inner, sx * 3.79, 1.32, zc, false);}
  add(G, rb(12.4, 0.56, d + 0.1, 0.22), hillM, 0, 2.86, zc); add(G, new THREE.PlaneGeometry(7.6, d).rotateX(PI / 2), inner, 0, 2.56, zc, false);   // one continuous top
  if (k === 'back') add(G, new THREE.PlaneGeometry(7.6, 2.6), inner, 0, 1.32, -40.2, false);   // a dark curtain: the cars wrap around behind it, out of sight
  add(G, rb(7.6, 2.62, 0.3, 0.05), hillM, 0, 1.31, zEnd + t.open * 0.15); add(G, new THREE.PlaneGeometry(7.6, 2.6), inner, 0, 1.32, zEnd + t.open * 0.31, false);
  add(G, new THREE.PlaneGeometry(7.6, d), M(0x1a1b1f, {roughness: 1}), 0, 0.045, zc, false).rotation.x = -PI / 2;   // dark road inside (above the road, no markings there)
  const port = grp(G, 0, 0, zo + t.open * 0.08); const pc = M(0xb9b4aa, {roughness: 0.85, bumpMap: NZ, bumpScale: 0.4});
  add(port, rb(1.2, 3.4, 0.4, 0.04), pc, -4.4, 1.7, 0); add(port, rb(1.2, 3.4, 0.4, 0.04), pc, 4.4, 1.7, 0); add(port, rb(10.0, 0.8, 0.4, 0.04), pc, 0, 3.0, 0);   // opening 7.6 wide, 2.6 high
  {const nT = tex(512, 80, (g, w, h) => {g.fillStyle = '#b9b4aa'; g.fillRect(0, 0, w, h); T2(g, k === 'front' ? 'TUNNEL NORD' : 'TUNNEL SÜD', w / 2, h / 2 + 3, '800 44px "Inter Tight"', '#4a4d55');});
    const np = add(port, new THREE.PlaneGeometry(4.0, 0.62), M(0xffffff, {map: nT, roughness: 0.8}), 0, 3.0, t.open * 0.21, false); np.rotation.y = t.open > 0 ? 0 : PI; SIGNS.push(np);}
  for (const [x, s] of [[-4.6, 0.7], [-1.4, 0.85], [2.2, 0.7], [4.8, 0.8]]) tree(G, x, zc + (R() - 0.5) * 1.5, s).position.y = 3.0;
  bush(G, -5.2, zc, 0.8).position.y = 2.6; bush(G, 5.2, zc + 0.8, 0.8).position.y = 2.6;}

// ------------------------------------------------------------------ traffic: cars on a closed loop (lane A to the back at x -1.75, lane B to the front at x +1.75, through the tunnels)
// a car is hidden only inside a tunnel; it stops for people on a zebra crossing and keeps its distance to the car ahead. All positions are simulated once (deterministic), so every frame is a pure function of time.
const LANE = 1.75, ZA0 = 26.2, ZA1 = -42.6, LA = ZA0 - ZA1, LH = 7.0, LOOP = 2 * LA + 2 * LH;
const ZEBRA = [7.0, -25.0];
const onLoop = u => {u = ((u % LOOP) + LOOP) % LOOP; if (u < LA) return {x: -LANE, z: ZA0 - u, ry: PI / 2, vis: true}; u -= LA; if (u < LH) return {vis: false, x: -LANE, z: ZA1, ry: PI / 2}; u -= LH;
  if (u < LA) return {x: LANE, z: ZA1 + u, ry: -PI / 2, vis: true}; return {vis: false, x: LANE, z: ZA0, ry: -PI / 2};};
const zebraU = []; for (const zc of ZEBRA) {zebraU.push({zc, lane: -1, u: ZA0 - zc}); zebraU.push({zc, lane: 1, u: LA + LH + (zc - ZA1)});}
// people walking: down the left walkway, over the zebra at z -25, up the right walkway, over the zebra at z +7 (closed loop, 83 m)
const WX = 4.6, PZ0 = ZEBRA[0], PZ1 = ZEBRA[1], PL1 = PZ0 - PZ1, PL2 = 2 * WX, PLOOP = 2 * PL1 + 2 * PL2, PSPD = 1.3;
const pedAt = q => {q = ((q % PLOOP) + PLOOP) % PLOOP; if (q < PL1) return {x: -WX, z: PZ0 - q, ry: PI}; q -= PL1; if (q < PL2) return {x: -WX + q, z: PZ1, ry: PI / 2}; q -= PL2;
  if (q < PL1) return {x: WX, z: PZ1 + q, ry: 0}; q -= PL1; return {x: WX - q, z: PZ0, ry: -PI / 2};};
// two small groups (three and two people, one behind the other): fewer crossings, so the traffic still flows and the cars wait only now and then
const PEDS = [[0, 0x8a5a7a, 0x34363d, 0x6b4a2c, 1], [-1.1, 0x37506b, 0x2b2f38, 0x2a1d16, 2], [-2.2, 0xd9a33a, 0x3a4a6a, 0x8a5a3a, 0], [41.6, 0x5f7f6d, 0x3a3a40, 0x1e1612, 1], [40.5, 0xe07aa0, 0x2b2f38, 0x3b2a20, 0]]
  .map(([q0, sh, pa, ha, sk], i) => ({q0, h: human(WORLD, 0, 0, 0, {shirt: sh, pants: pa, hair: ha, skin: SKIN[sk], short: i % 2 === 0})}));
const pedPos = (p, t) => pedAt(p.q0 + PSPD * t);
// is anybody on (or about to step on) the zebra at zc in the x range of a lane during [t, t + look]?
// somebody is anywhere on the crossing (both lanes, as the law wants) or will step on it within `look` seconds
const zebraBusy = (zc, lane, t, look = 2.6) => {for (const p of PEDS) for (let k = 0; k <= 14; k++) {const q = pedPos(p, t + look * k / 14); if (Math.abs(q.z - zc) < 0.6 && Math.abs(q.x) < RW + 1.2) return true;} return false;};
const CARS = [[0, 0x7e9bb8], [25, 0xc9c1b0], [52, 0x2f6fb0], [76, 0xd9d6cf], [101, 0x5f7f6d], [126, 0x41526b]].map(([u0, col], i) => ({u0, g: car(WORLD, 0, 0, 0, col, {plate: ['B·ST ' + (100 + i), 'K·HH 2' + i, 'M·AX 3' + i][i % 3], lightsOn: false})}));
const SIM_T0 = -40, SIM_T1 = END_V + 2, SIM_DT = 1 / 60, SIM_N = Math.ceil((SIM_T1 - SIM_T0) / SIM_DT) + 1;
{const st = CARS.map(c => ({u: c.u0, v: 6.5})); CARS.forEach(c => c.U = new Float32Array(SIM_N));
  for (let n = 0; n < SIM_N; n++) {const t = SIM_T0 + n * SIM_DT;
    st.forEach((s, i) => {CARS[i].U[n] = s.u;});
    const next = st.map((s, i) => {let vd = 7.0; const uu = ((s.u % LOOP) + LOOP) % LOOP;
      // keep the distance to the car ahead (on the loop)
      let gap = 1e9, vl = 0; st.forEach((o, j) => {if (j === i) return; let d = ((o.u - s.u) % LOOP + LOOP) % LOOP; if (d > 0 && d < gap) {gap = d; vl = o.v;}});
      if (gap < 14) vd = Math.min(vd, Math.max(0, (gap - 6.5) * 1.1), vl + Math.max(0, gap - 8.0) * 0.6);
      // stop before a zebra crossing if somebody is on it or about to step on it (front of the car 1 m before the stripes)
      for (const zb of zebraU) {const stopU = zb.u - 1.5 - 1.0 - 2.2; let d = ((stopU - uu) % LOOP + LOOP) % LOOP; if (d > LOOP - 8) d -= LOOP;
        if (d > -0.3 && d < 24 && zebraBusy(zb.zc, zb.lane, t, 3.5)) vd = Math.min(vd, d <= 0.02 ? 0 : Math.sqrt(2 * 2.5 * d));}
      // safety net: nobody may be in the lane in front of the car within its braking distance in the next 1.5 s
      {const p0 = onLoop(s.u); if (p0.vis) {const dir = p0.ry > 0 ? -1 : 1, front = p0.z + dir * 2.25;
        for (const p of PEDS) for (let k = 0; k <= 6; k++) {const q = pedPos(p, t + k * 0.25), ahead = (q.z - front) * dir; if (Math.abs(q.x - p0.x) < 1.7 && ahead > -0.5 && ahead < s.v * s.v / 5 + 3) vd = 0;}}}
      const a = vd < s.v ? Math.max(-8, (vd - s.v) / SIM_DT) : Math.min(2.5, (vd - s.v) * 2.2); const v = Math.max(0, s.v + a * SIM_DT); return {u: s.u + v * SIM_DT, v};});
    next.forEach((nn, i) => {st[i].u = nn.u; st[i].v = nn.v;});}}
const carU = (c, t) => {const f = (t - SIM_T0) / SIM_DT, n = clamp(Math.floor(f), 0, SIM_N - 2), r = clamp(f - n, 0, 1); return lerp(c.U[n], c.U[n + 1], r);};
function trafficAt(v) {
  for (const c of CARS) {const u = carU(c, v), p = onLoop(u); c.g.visible = p.vis; c.g.position.set(p.x, 0.02, p.z); c.g.rotation.y = p.ry; c.g.userData.wheels.forEach(w => {w.rotation.z = -u / 0.33;});}
  for (const p of PEDS) {const q = pedPos(p, v), h = p.h, ph = (p.q0 + PSPD * v) / 0.72 * PI; h.G.position.set(q.x, lerp(0.03, 0.12, clamp((Math.abs(q.x) - (RW - 0.2)) / 0.4)), q.z);
    // turn smoothly at the corners: look a little ahead along the path
    const a = pedPos(p, v + 0.35); h.G.rotation.y = Math.atan2(a.x - q.x, a.z - q.z) || q.ry;
    h.legs.forEach((L, i) => {const s = Math.sin(ph + i * PI); L.L.rotation.x = 0.42 * s; L.K.rotation.x = 0.5 * Math.max(0, -Math.sin(ph + i * PI + 0.6));});
    h.arms.forEach((A, i) => {A.S.rotation.x = -0.32 * Math.sin(ph + i * PI);}); h.HP.position.y = P.hip + Math.abs(Math.cos(ph)) * 0.025;}}

// ------------------------------------------------------------------ the coins at the stations, the cards, the IOU and the red stamp
const RAIN = {ukr: [UKT0, 0.22], rente: [13.25, 0.045], bund: [17.6, 0.035], sozial: [20.15, 0.055], zins: [24.05, 0.07], bild: [30.0, 0.07], verk: [33.55, 0.08], rest: [35.85, 0.045]};
const FALL = 0.42, HFALL = 2.8;
function cardTex(name, amount, tail = 0) {return tex(512, 300, (g, w, h) => {g.clearRect(0, 0, w, h); const tx = w / 2 + tail;   // tail: the tip sits off-centre (overview: the card body moves toward the road)
  g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(8, 8, w - 16, h - 46, 40); g.fill(); g.beginPath(); g.moveTo(tx - 26, h - 40); g.lineTo(tx + 26, h - 40); g.lineTo(tx, h - 6); g.fill();
  T2(g, name, w / 2, 82, '600 44px Poppins', '#5b5e66'); T2(g, amount, w / 2, 176, '800 104px "Inter Tight"', '#17171c');});}
const OVL = new THREE.Scene();   // cards and tags: drawn after the ambient occlusion, on top of everything (no ghost shading, no lamp through a card)
const card = (name, amount, wdt = 4.4, tail = 0) => {const G = grp(OVL, 0, 0, 0); const mk = tl => new THREE.MeshBasicMaterial({map: cardTex(name, amount, tl), transparent: true, depthWrite: false, depthTest: false, toneMapped: false});
  const mesh = add(G, new THREE.PlaneGeometry(wdt, wdt * 300 / 512), mk(0), 0, wdt * 300 / 512 / 2, 0, false); mesh.renderOrder = 10; G.userData.c = mesh;
  // overview variant: same card, the body moved toward the road and the tip still on the stack (else a card hides the first letter of the neighbour's roof sign, e.g. „RENTENKASSE“)
  if (tail) {const o = add(G, new THREE.PlaneGeometry(wdt, wdt * 300 / 512), mk(tail), -tail / 512 * wdt, wdt * 300 / 512 / 2, 0, false); o.renderOrder = 10; o.visible = false; G.userData.o = o;}
  return G;};
for (const s of ST) {if (!s.n) continue; s.coins = []; const [t0, dt] = RAIN[s.k];
  for (let j = 0; j < s.n; j++) {const m = coin(WORLD); m.rotation.y = s.k === 'ukr' ? B.rest.coins[B.rest.n - 1 - j].m.rotation.y : R() * 6; s.coins.push({m, t: t0 + j * dt, y: 0.2 + CH * (j + 0.5)});}   // no random number for the Ukraine coins (keeps the town the same); same turn as the rest coin they replace
  s.landed = t0 + (s.n - 1) * dt + (s.k === 'ukr' ? UKF : FALL); s.top = 0.2 + CH * (s.k === 'zins' ? 14 : s.n);
  s.card = card(s.name, s.n + ' €', 4.4, s.side > 0 ? 180 : 0); s.card.position.set(s.xs, s.top + 0.3, s.zs);}
{const s = B.rest; s.card.userData.t = [[s.card.userData.c.material.map, cardTex('Alles andere', '23 €')], [s.card.userData.o.material.map, cardTex('Alles andere', '23 €', 180)]];}   // 25 € → 23 € when two coins leave for the Ukraine   // clear of the see-through 2030 coins   // lower and further to the front: the police sign behind stays free
const GHOST = []; for (let j = 0; j < 7; j++) {const m = coin(WORLD, GHOSTM); m.position.set(B.zins.xs, 0.2 + CH * (7 + j + 0.5), B.zins.zs); m.rotation.y = j; GHOST.push(m);}
const GTAG = grp(OVL, B.zins.xs + 3.6, 2.1, B.zins.zs + 1.2); {const t = tex(512, 140, (g, w, h) => {g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 34); g.fill(); T2(g, '2030: fast doppelt', w / 2, h / 2 + 3, '600 52px Poppins', '#26375a');});
  const m = add(GTAG, new THREE.PlaneGeometry(5.6, 1.53), new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false, depthTest: false, toneMapped: false}), 0, 0, 0, false); m.renderOrder = 10;}
// the IOU: a big sheet on a stand where the coins of the Staatskasse were
// its two legs stand right in the middle of two coin pads (x -13.7 | z +7.9 and x -9.9 | z +6.0), not half in them
const IOU = grp(WORLD, -11.8, 0, B.kasse.z + 6.95, Math.atan2(1, 2));
const SHEETT = tex(600, 800, (g, w, h) => {g.fillStyle = '#fffdf6'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d9d3c4'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  T2(g, 'SCHULDSCHEIN', w / 2, 110, '800 64px "Inter Tight"', '#3b3f4a'); g.fillStyle = '#d9d3c4'; g.fillRect(60, 160, w - 120, 6);
  T2(g, '21 €', w / 2, 330, '800 210px "Inter Tight"', '#17171c'); T2(g, 'von 100 €', w / 2, 490, '600 66px Poppins', '#5b5e66');});
const SHEET = grp(IOU, 0, 3.6, 0); add(SHEET, rb(4.6, 6.1, 0.14, 0.03), M(0xe8e2d4), 0, 0, -0.08); add(SHEET, new THREE.PlaneGeometry(4.5, 6.0), M(0xffffff, {map: SHEETT, roughness: 0.7, emissive: NIGHT ? 0xffffff : 0, emissiveMap: NIGHT ? SHEETT : null, emissiveIntensity: 0.35}), 0, 0, 0.0, false);
for (const sx of [-2.124, 2.124]) {add(IOU, rb(0.16, 1.04, 0.16, 0.03), darkM, sx, 0.68, -0.08); add(IOU, new THREE.CylinderGeometry(0.2, 0.22, 0.04, 20), darkM, sx, 0.18, -0.08);}
const MARKT = tex(500, 170, (g, w, h) => {g.strokeStyle = '#E01E2B'; g.lineWidth = 12; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 16); g.stroke(); T2(g, 'GELIEHEN', w / 2, h / 2 + 4, '800 104px "Inter Tight"', '#E01E2B');});
const MARK = add(SHEET, new THREE.PlaneGeometry(3.6, 1.22), new THREE.MeshStandardMaterial({map: MARKT, transparent: true, roughness: 0.7, depthWrite: false, emissive: 0xffffff, emissiveMap: MARKT, emissiveIntensity: NIGHT ? 0.5 : 0.05}), 0, -1.75, 0.02, false);
MARK.rotation.z = -0.1; MARK.material.opacity = 0;
const STAMP = grp(SHEET, 0, 0, 0); {add(STAMP, rb(3.0, 0.5, 1.3, 0.08), M(RED, {roughness: 0.5, emissive: RED, emissiveIntensity: NIGHT ? 0.3 : 0.05}), 0, 0, 0); add(STAMP, new THREE.CylinderGeometry(0.28, 0.28, 1.6, 18), M(0x5a4030, {roughness: 0.6}), 0, 1.05, 0);
  add(STAMP, new THREE.SphereGeometry(0.55, 20, 14), M(0x5a4030, {roughness: 0.6}), 0, 2.05, 0);}

// ------------------------------------------------------------------ light
const sun = new THREE.DirectionalLight(LOOK.sun[0], LOOK.sun[1]);
{const el = LOOK.sun[2] * PI / 180, az = LOOK.sun[3] * PI / 180, d = V3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az));
  sun.position.copy(d.multiplyScalar(70)).add(V3(0, 0, -5)); sun.target.position.set(0, 0, -5); scene.add(sun, sun.target); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.04; Object.assign(sun.shadow.camera, {left: -42, right: 42, top: 42, bottom: -42, near: 10, far: 170});}
if (!NIGHT) {const f = new THREE.DirectionalLight(DUSK ? 0xb8a8ff : 0xfff6ee, SNOW ? 0.35 : (DUSK ? 0.35 : 0.45)); f.position.set(-20, 30, 40); scene.add(f);}

// falling snow
let FLAKES = null;
if (SNOW) {const n = 3000, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) {pos[i * 3] = X0 - 4 + R() * (X1 - X0 + 8); pos[i * 3 + 1] = R() * 24; pos[i * 3 + 2] = Z0 - 4 + R() * (Z1 - Z0 + 8);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const sp = tex(64, 64, (c) => {const gr = c.createRadialGradient(32, 32, 0, 32, 32, 30); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 64);});
  FLAKES = new THREE.Points(g, new THREE.PointsMaterial({size: 0.38, map: sp, transparent: true, depthWrite: false, opacity: 0.9, sizeAttenuation: true})); FLAKES.userData.base = pos.slice(); scene.add(FLAKES);}

// Ukraine-Hilfe: a depot hall with two roll-up doors and a loading ramp, aid pallets in front, a flag pole with the Ukrainian flag (blue and yellow, no red)
// (built after everything that uses random numbers, so the rest of the town stays exactly the same)
// the roof sign pops up only when Tom says „Ukraine“: before that the depot stands far back in other views, where the train would hide half of the sign („AINE-HILFE“)
let UKS = null;
{const s = B.ukr, G = s.G, WD = 7.0, DP = 5.0, HH = 3.4;
  add(G, rb(WD, HH, DP, 0.08), M(0xdde2e8, {roughness: 0.8}), 0, HH / 2, 0);
  add(G, rb(WD + 0.3, 0.32, DP + 0.3, 0.06), M(0x5d6672, {roughness: 0.6}), 0, HH + 0.16, 0); snowCap(G, WD + 0.3, DP + 0.3, 0, HH + 0.32, 0);
  for (const dx of [-1.6, 1.6]) {add(G, rb(2.3, 2.6, 0.08, 0.02), M(0x7d8794, {roughness: 0.5, metalness: 0.25}), dx, 1.3, DP / 2 + 0.02);
    for (let i = 1; i < 9; i++) add(G, rb(2.3, 0.025, 0.03, 0.005), M(0x646d78), dx, i * 0.29, DP / 2 + 0.075);}
  add(G, rb(WD, 0.12, 0.9, 0.03), concreteM, 0, 0.06, DP / 2 + 0.45);
  UKS = roofSign(G, 1.0, HH + 0.32, 0.2, s.side * PI / 3, 'UKRAINE-HILFE', '#0057b7', '#ffd500', 6.8);
  const FP = grp(WORLD, -11.9, 0.04, -44.0); add(FP, new THREE.CylinderGeometry(0.35, 0.45, 0.2, 16), concreteM, 0, 0.1, 0);
  add(FP, new THREE.CylinderGeometry(0.06, 0.08, 6.6, 12), metalM, 0, 3.3, 0); add(FP, new THREE.SphereGeometry(0.11, 12, 8), metalM, 0, 6.66, 0);
  const fT = tex(256, 172, g => {g.fillStyle = '#0057b7'; g.fillRect(0, 0, 256, 86); g.fillStyle = '#ffd500'; g.fillRect(0, 86, 256, 86);});
  const fg = new THREE.PlaneGeometry(2.1, 1.4, 14, 1); {const a = fg.attributes.position; for (let i = 0; i < a.count; i++) {const x = a.getX(i) + 1.05; a.setZ(i, 0.12 * Math.sin(x * 2.6) * (x / 2.1));} fg.computeVertexNormals();}
  const FG = grp(FP, 0, 5.85, 0, 0.4); add(FG, fg, M(0xffffff, {map: fT, side: THREE.DoubleSide, roughness: 0.8}), 1.12, 0, 0, false);
  for (const [x, z, n] of [[-11.9, -40.4, 2], [-11.9, -41.9, 1]]) {const P = grp(WORLD, x, 0.04, z); add(P, rb(1.0, 0.14, 1.2, 0.02), M(0xc49a63, {roughness: 0.9}), 0, 0.07, 0);
    for (let k = 0; k < n; k++) {add(P, rb(0.9, 0.55, 1.1, 0.03), M(0xc8a06e, {roughness: 0.85}), 0, 0.14 + 0.275 + k * 0.56, 0); add(P, rb(0.92, 0.05, 0.12, 0.01), M(0xe9e2d2), 0, 0.14 + 0.55 + k * 0.56, 0);}}
  human(WORLD, -11.0, -41.5, -PI / 2, {shirt: 0xf2c230, pants: 0x34363d, hair: 0x2a1d16, skin: SKIN[0]});}

// ------------------------------------------------------------------ camera
function fit(pts, az, el, fov, band = {}) {const Bd = {x0: 60, x1: 1020, y0: 560, y1: 1400, ...band}, c = new THREE.PerspectiveCamera(fov, W / H, 0.5, 400);
  const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  let t = new THREE.Box3().setFromPoints(pts).getCenter(V3(0, 0, 0)), d = 60;
  for (let it = 0; it < 60; it++) {c.position.copy(t).addScaledVector(dir, d); c.lookAt(t); c.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const p of pts) {const q = p.clone().project(c), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (Bd.x1 - Bd.x0), (y1 - y0) / (Bd.y1 - Bd.y0)), vh = 2 * d * Math.tan(fov / 2 * PI / 180), right = V3(1, 0, 0).applyQuaternion(c.quaternion), up = V3(0, 1, 0).applyQuaternion(c.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (Bd.x0 + Bd.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (Bd.y0 + Bd.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return [t.x, t.y, t.z, d];}
const FOV = 24; cam.fov = FOV; cam.far = 600; cam.updateProjectionMatrix();
function setCam(tg, d, az, el) {const A = az * PI / 180, E = el * PI / 180; cam.position.set(tg[0] + d * Math.cos(E) * Math.sin(A), tg[1] + d * Math.sin(E), tg[2] + d * Math.cos(E) * Math.cos(A)); cam.lookAt(tg[0], tg[1], tg[2]); cam.updateMatrixWorld();}
const BX = (x0, x1, z0, z1, y1 = 4) => [V3(x0, 0, z0), V3(x1, 0, z0), V3(x0, 0, z1), V3(x1, 0, z1), V3(x0, y1, z0), V3(x1, y1, z0), V3(x0, y1, z1), V3(x1, y1, z1)];
const VK = (box, az, el, b = {}) => {const f = fit(box, az, el, FOV, b); return [f[0], f[1], f[2], f[3], az, el];};
const EL = NIGHT ? 30 : 32;
const stBox = s => {const x0 = s.side < 0 ? -17.2 : 3.0, x1 = s.side < 0 ? -3.0 : 17.2, top = Math.max(s.k === 'zins' ? 12.5 : 9.5, s.n ? s.top + 4.0 : 0); return BX(x0, x1, s.z - 6.4, s.z + 6.4, top);};
// camera per station: azimuth, elevation and zoom found by an automatic search (scratchpad camsearch.mjs, 01.12.2026): no sign is cut at the edge of the picture,
// no sign lies under the big number or the title, the station with its stack and card stays fully in the picture, also at the end of the slow push-in (zoom × 0.96)
const CAMP = {kasse: [52, 34, 0.9], rente: [-18, 50, 0.84], bund: [12, 42, 1.0], sozial: [-4, 38, 0.9], zins: [24, 30, 0.95], bild: [-22, 38, 1.0], verk: [34, 44, 0.84], rest: [-28, 36, 1.0], iou: [28, 42, 1.0], ukr: [52, 36, 0.95], tr: [20, 50, 0.95]};   // ukr and tr (the two coins fly over the road): camsearch4/5.mjs, also no sign cut and nothing in front of the stacks, the doors or the flag   // kasse, iou and sozial searched again with camsearch2/3.mjs: also no coin stack and no part of the IOU hidden (tunnel hill, bus shelter)
const KV = Object.fromEntries(ST.filter(s => s.n).map(s => [s.k, VK(s.k === 'zins' ? [...stBox(s), ...BX(-5.2, -2.0, s.zs - 1, s.zs + 1, 5)] : stBox(s), CAMP[s.k][0], CAMP[s.k][1])]));
KV.kasse = VK(BX(-19.2, -5.6, 12.4, 28.0, 10), CAMP.kasse[0], CAMP.kasse[1]);
KV.iou = VK(BX(-15.6, -6.5, 13.0, 27.4, 9.0), CAMP.iou[0], CAMP.iou[1]);
KV.ukr = VK(BX(-19.3, -6.0, -44.8, -36.0, 7.6), CAMP.ukr[0], CAMP.ukr[1]);   // the depot with its flag and the two coins
const KTR = VK(BX(-17.0, 15.5, -44.5, -30.5, 9.0), CAMP.tr[0], CAMP.tr[1]);   // both stacks and the arc of the two coins over the road
const KALL = VK(BX(X0, X1, Z0, Z1, 7), 8, 38, {x0: 30, x1: 1050, y0: 470, y1: 1420});
const KK = (t, k, push = 1) => [t, k[0], k[1], k[2], k[3] * push, k[4], k[5]];
const KS = (t, k, f = 1) => KK(t, KV[k], CAMP[k][2] * f);   // a station view at its zoom (f = 0.96: end of the slow push-in)
const KEYS = [KS(0, 'kasse'), KS(12.2, 'kasse', 0.96), KS(13.1, 'rente'), KS(16.9, 'rente', 0.96), KS(17.75, 'bund'), KS(19.35, 'bund', 0.96), KS(20.2, 'sozial'), KS(22.9, 'sozial', 0.96),
  KS(24.05, 'zins'), KS(29.25, 'zins', 0.96), KS(30.05, 'bild'), KS(32.85, 'bild', 0.96), KS(33.6, 'verk'), KS(34.95, 'verk', 0.96), KS(35.85, 'rest'), KS(40.2, 'rest', 0.96),
  KK(40.95, KTR, CAMP.tr[2]), KK(43.45, KTR, CAMP.tr[2] * 0.97), KS(44.25, 'ukr'), KS(50.3, 'ukr', 0.96), KS(51.34, 'iou'), KS(54.19, 'iou', 0.96), KK(56.24, KALL), KK(OUT0, KALL, 0.97), KK(END_V + 1, KALL, 0.95)];
const smr = u => u * u * u * (u * (u * 6 - 15) + 10);
let CAMD = 30;
function camAt(v) {let k = 0; while (k < KEYS.length - 2 && v >= KEYS[k + 1][0]) k++;
  const a = KEYS[k], b = KEYS[k + 1], u = smr(seg(v, a[0], b[0])), q = a.map((x, i) => lerp(x, b[i], u));
  const [, tx, ty, tz, d, az0, el] = q, az = az0 + 0.5 * Math.sin(v * 0.17); CAMD = d; setCam([tx, ty, tz], d, az, el);}
// which station is in front of the camera (its card stays; the others hide, so no card is cut off at the edge); in the overview all cards show
const HOLD = {rente: [13.1, 16.9], bund: [17.75, 19.6], sozial: [20.2, 22.9], zins: [24.05, 29.25], bild: [30.05, 32.85], verk: [33.6, 34.95], rest: [35.85, 40.2], ukr: [44.25, 50.3]};

// ------------------------------------------------------------------ post-processing
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setSize(W, H); composer.addPass(new RenderPass(scene, cam));
let bokeh = null;
const AOHIDE = () => [...GHOST, FLAKES, MARK].filter(Boolean);
if (!NIGHT) {const ao = new GTAOPass(scene, cam, W, H); ao.updateGtaoMaterial({radius: 1.2, distanceExponent: 1.4, thickness: 2.0, scale: 1.0, samples: 16}); ao.blendIntensity = 0.7; composer.addPass(ao);
  const r0 = ao.render.bind(ao); ao.render = (...a) => {const hid = AOHIDE().map(o => [o, o.visible]); hid.forEach(([o]) => o.visible = false); r0(...a); hid.forEach(([o, vv]) => o.visible = vv);};}
{const op = new RenderPass(OVL, cam); op.clear = false; composer.addPass(op);}
if (NIGHT) {bokeh = new BokehPass(scene, cam, {focus: 40, aperture: 0.00012, maxblur: 0.005}); composer.addPass(bokeh);}
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), NIGHT ? 0.7 : 0.12, 0.6, NIGHT ? 0.8 : 0.95));
composer.addPass(new OutputPass());
if (!NIGHT) {const hs = new ShaderPass(HorizontalTiltShiftShader), vs = new ShaderPass(VerticalTiltShiftShader); const k = SNOW ? 1.3 : 1.7; hs.uniforms.h.value = k / W; vs.uniforms.v.value = k / H; hs.uniforms.r.value = vs.uniforms.r.value = 0.5; composer.addPass(hs); composer.addPass(vs);}
const GRADE = new ShaderPass({uniforms: {tDiffuse: {value: null}, t: {value: 0}, con: {value: NIGHT ? 0.1 : 0.3}, sat: {value: NIGHT ? 1.05 : (SNOW ? 1.0 : (DUSK ? 1.12 : 1.15))}, vig: {value: NIGHT ? 0.5 : 0.18}, grain: {value: NIGHT ? 0.04 : 0.02}, tint: {value: NIGHT ? V3(0.98, 0.98, 1.02) : (SNOW ? V3(0.99, 1.0, 1.03) : (DUSK ? V3(1.06, 0.98, 0.9) : V3(1.03, 1.0, 0.95)))}},
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float t, vig, grain, con, sat; uniform vec3 tint; varying vec2 vUv; float h(vec2 p){return fract(sin(dot(p, vec2(12.9898,78.233)) + t*7.13) * 43758.5453);}
    void main(){vec4 c = texture2D(tDiffuse, vUv); vec2 q = vUv - 0.5; q.x *= 0.62; float d = length(q); c.rgb *= tint; c.rgb = mix(c.rgb, smoothstep(0.0, 1.0, c.rgb), con); float l = dot(c.rgb, vec3(0.299, 0.587, 0.114)); c.rgb = mix(vec3(l), c.rgb, sat); c.rgb *= 1.0 - vig * smoothstep(0.18, 0.62, d); c.rgb += (h(vUv * vec2(1080.0, 1920.0)) - 0.5) * grain; gl_FragColor = c;}`});
composer.addPass(GRADE);

// ------------------------------------------------------------------ texts (title, big number, subtitles, source, logo)
const $ = id => document.getElementById(id);
const eo = u => 1 - Math.pow(1 - u, 3), ei = u => u * u * u, eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const popIn = (t, a, d = 0.35) => back(seg(t, a, a + d));
const wordsN = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBG = ['Wohin geht eigentlich dein Steuergeld?', 'Der größte Brocken überrascht fast jeden.', 'Der Bund gibt nächstes Jahr', 'rund 560 Milliarden Euro aus.', 'Stell dir vor, das wären 100 Euro.',
  'Fast ein Viertel, 23 Euro,', 'geht in die Rente.', 'Das ist der größte Posten.', 'Knapp 20 Euro bekommt die Bundeswehr.', 'Dreizehn Euro fließen in Bürgergeld,', 'Grundsicherung und Arbeitsmarkt.',
  'Gut sieben Euro zahlt der Bund nur für Zinsen,', 'und bis 2030 soll sich das fast verdoppeln.', 'Knapp sieben Euro gehen in Bildung,', 'Familie und Forschung,', 'knapp fünf in Straßen und Schienen.',
  'Die restlichen 25 Euro verteilen sich auf alles andere,', 'von der Polizei bis zur Gesundheit.', 'Gut zwei Euro davon gehen an die Ukraine.', 'Seit Kriegsbeginn sind es laut Bundesregierung', 'rund 100 Milliarden Euro,', 'die Hilfe für Geflüchtete eingerechnet.',
  'Und mehr als jeder fünfte dieser 100 Euro ist geliehen.', 'Wofür sollte der Staat mehr ausgeben?', 'Schreib’s in die Kommentare.'];
const SUBS = []; {let i = 0; SUBG.forEach(s => {const n = s.split(' ').length; SUBS.push([wordsN[i].start - 0.05, wordsN[i + n - 1].end + 0.25, s]); i += n;}); for (let k = 0; k < SUBS.length - 1; k++) SUBS[k][1] = Math.min(SUBS[k][1], SUBS[k + 1][0]);}
const TITLES = [[-1, 5.3, 'Wohin geht dein<br>Steuergeld?'], [56.04, OUT0, 'Wofür sollte der Staat<br>mehr ausgeben?']];
const NUMS = [[5.45, 10.0, '≈ 560 Mrd. €', 'gibt der Bund 2027 aus'], [10.05, 12.6, '100 €', 'eine Münze = 1 €'], [13.6, 17.3, '23 €', 'Zuschuss zur Rente'], [17.65, 19.75, '20 €', 'Bundeswehr'],
  [19.85, 23.8, '13 €', 'Bürgergeld, Grundsicherung und Arbeitsmarkt'], [23.95, 27.0, '7 €', 'Zinsen für die Schulden des Bundes'], [27.0, 29.7, '≈ 81 Mrd. €', 'Zinsen im Jahr 2030 (2027: 42 Mrd. €)', 'cont'],
  [29.75, 33.05, '7 €', 'Bildung, Familie und Forschung'], [33.1, 35.3, '5 €', 'Straßen und Schienen'], [35.9, 40.55, '25 €', 'alles andere, von Polizei bis Gesundheit'],
  [40.95, 43.6, '2 €', 'davon an die Ukraine (2027: 11,6 Mrd. €)'], [43.6, 50.45, '≈ 101 Mrd. €', 'seit Kriegsbeginn, inkl. Hilfe für Geflüchtete', 'cont'], [50.84, 54.44, '21 €', 'von den 100 € sind geliehen']];
const SRC0 = 'Quelle: Bundeshaushalt 2027 (Kernhaushalt, Beschluss des Haushaltsausschusses), Finanzplan bis 2030 · nur Bund, ohne Länder und Gemeinden · Modell vereinfacht';
const SRCS = [[-1, 40.75, SRC0], [40.75, 50.5, 'Quellen: Bundeshaushalt 2027, Kapitel 6002 (11,6 Mrd. € Ukraine-Hilfe) · Bundesregierung, Stand 30.06.2026: 100,9 Mrd. € seit Kriegsbeginn, militärisch und zivil inkl. Geflüchtete · Modell vereinfacht'], [50.5, OUT0, SRC0]];
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
let lastNum = '', lastTitle = '', lastSrc = '', lastSub = '';
function overlays(v) {const ti = TITLES.find(q => v >= q[0] && v < q[1]); const tt = ti ? ti[2] : ''; if (tt !== lastTitle) {$('title').innerHTML = tt; lastTitle = tt;}
  $('title').style.opacity = ti ? fadeIn(v, ti[0], ti[1]) : 0; $('title').style.transform = ti ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2] + '<small>' + n[3] + '</small>'; if (html !== lastNum) {$('num').innerHTML = html; lastNum = html;}
    const cont = n[4] === 'cont'; $('num').style.opacity = cont ? 1 - seg(v, n[1] - 0.22, n[1]) : fadeIn(v, n[0], n[1]); $('num').style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * (cont ? 0 : 16)}px)`;}
  else $('num').style.opacity = 0;
  const s = SUBS.find(q => v >= q[0] && v < q[1]); const st = s ? s[2] : ''; if (st !== lastSub) {$('sub').textContent = st; lastSub = st;}
  $('sub').style.opacity = s ? Math.min(1, (v - s[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0;
  const r = SRCS.find(q => v >= q[0] && v < q[1]); const rt2 = r ? r[2] : ''; if (rt2 !== lastSrc) {$('src').textContent = rt2; lastSrc = rt2;} $('src').style.opacity = r ? fadeIn(v, r[0], r[1]) : 0;
  $('logo').style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);}
// outro: the picture gets darker, „function“ fades in letter by letter, the red dot pops in
const endG = $('end').getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010; await document.fonts.load('500 170px Poppins'); endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2c2247'); bg.addColorStop(0.55, '#1a1430'); bg.addColorStop(1, '#07070b');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,8,20,${0.4 * f})`); g.addColorStop(1, 'rgba(10,8,20,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ the frame at voice time v
function setT(v) {camAt(v);   // camera first: the cards copy its rotation
  trafficAt(v);
  // Staatskasse: the stacks hop on „hundert Euro“, then all coins fly up out of the picture
  for (const c of KC) {const k = c.r + c.c * 5, hop = Math.sin(PI * seg(v, 11.1 + k * 0.03, 11.45 + k * 0.03)) * 0.35, t0 = 12.15 + (9 - c.j) * 0.03 + k * 0.012, u = seg(v, t0, t0 + 0.6);
    c.m.visible = u < 1; c.m.position.y = c.y + hop + ei(u) * 60; c.m.rotation.x = ei(u) * 2.0;}
  // rain: every coin falls from HFALL above its place (so it never passes through the one below) and settles with a tiny bounce
  for (const s of ST) {if (!s.n) continue;
    if (s.k === 'ukr') {const Rs = B.rest; s.coins.forEach((c, k) => {const src = Rs.coins[Rs.n - 1 - k], u = seg(v, c.t, c.t + UKF), e = eio(u);   // the top coins of „alles andere“ fly over the road in a high arc (clear of the lamps), flip twice and land flat
        c.m.visible = u > 0; c.m.position.set(Rs.xs + (s.xs - Rs.xs) * e, src.y + (c.y - src.y) * e + 5.5 * Math.sin(PI * e), Rs.zs + (s.zs - Rs.zs) * e); c.m.rotation.x = e * PI * 4; c.m.scale.setScalar(1);});}
    else s.coins.forEach((c, j) => {const u = seg(v, c.t, c.t + FALL), g = sm(clamp(u / 0.3)); c.m.visible = u > 0 && !(s.k === 'rest' && j >= s.n - 2 && v >= B.ukr.coins[s.n - 1 - j].t); c.m.position.set(s.xs, c.y + HFALL * (1 - u * u), s.zs); c.m.scale.setScalar(Math.max(1e-3, g));});
    const h = HOLD[s.k], all = popIn(v, 56.14 + ST.indexOf(s) * 0.08, 0.35) * (1 - sm(seg(v, OUT0 - 0.1, OUT0 + 0.25))); let here = popIn(v, s.landed + 0.02, 0.35) * (1 - sm(seg(v, h[1] - 0.1, h[1] + 0.2))), bump = 1;
    if (s.k === 'rest') {here = Math.max(here, popIn(v, 40.95, 0.35) * (1 - sm(seg(v, 43.35, 43.65)))); const k = v >= UKT0 ? 1 : 0; s.card.userData.t.forEach(([a, b], i) => {(i ? s.card.userData.o : s.card.userData.c).material.map = k ? b : a;}); bump = 1 + 0.1 * Math.sin(PI * seg(v, UKT0, UKT0 + 0.3));}
    const p = Math.max(here, all) * bump; s.card.visible = p > 0.01; s.card.scale.setScalar(Math.max(1e-3, p)); s.card.quaternion.copy(cam.quaternion);
    if (s.card.userData.o) {const ov = all > here; s.card.userData.o.visible = ov; s.card.userData.c.visible = !ov;}}
  GHOST.forEach((m, j) => {const p = popIn(v, 27.1 + j * 0.2, 0.3); m.visible = p > 0.01; m.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p));});
  {const p = popIn(v, 28.6, 0.35) * (1 - sm(seg(v, 29.15, 29.45))); GTAG.visible = p > 0.01; GTAG.scale.setScalar(Math.max(1e-3, p)); GTAG.quaternion.copy(cam.quaternion);}
  // the IOU pops up where the coins were; the stamp comes down on „geliehen“ (its rubber face touches the sheet at local z 0.28)
  {const p = popIn(v, 40.95, 0.45); UKS.visible = p > 0.01; UKS.scale.setScalar(Math.max(1e-3, p));}
  {const p = popIn(v, 51.44, 0.45); IOU.visible = p > 0.01; IOU.scale.setScalar(Math.max(1e-3, p));
    const T0 = 53.19, down = sm(seg(v, T0, T0 + 0.35)), up = sm(seg(v, T0 + 0.55, T0 + 0.95));
    STAMP.visible = v > T0 - 0.3 && v < T0 + 1.4; STAMP.position.set(1.2 * (1 - down) + 1.8 * up, -1.75 + 1.0 * (1 - down) + 1.6 * up, 0.28 + 3.0 * (1 - down) + 3.2 * up);
    STAMP.rotation.set(PI / 2, -0.1, 0); STAMP.scale.setScalar(Math.max(1e-3, sm(seg(v, T0 - 0.3, T0)) * (1 - sm(seg(v, T0 + 1.1, T0 + 1.4)))));
    MARK.material.opacity = sm(seg(v, T0 + 0.33, T0 + 0.4));}
  if (FLAKES) {const p = FLAKES.geometry.attributes.position, b = FLAKES.userData.base; for (let i = 0; i < p.count; i++) {p.setY(i, ((b[i * 3 + 1] - v * 1.6) % 24 + 24) % 24); p.setX(i, b[i * 3] + Math.sin(v * 0.8 + i) * 0.3);} p.needsUpdate = true;}
  overlays(v);
  if (bokeh) bokeh.uniforms.focus.value = CAMD;
  GRADE.uniforms.t.value = v; outro(v);}
window.setT = setT;
// for the checks (agent): the moving things and the stations
window.DBG2 = {SIGNS, stBox, VK, BX, setCam, KV, B, ST, OVL};
window.DBG = {CARS, PEDS, ST, KC, GHOST, WORLD, scene, cam, onLoop, pedPos, carU, RW, SW, LANE, ZEBRA, TUN, CH, CR, OUT0, END_V, VO};
window.CHECK = () => {const out = []; for (const s of ST) if (s.n) for (let j = 1; j < s.n; j++) if (s.coins[j].t < s.coins[j - 1].t) out.push([s.k, j]); return out;};
window.TOTAL = Math.round((END_V + VO) * 30);
const FPSQ = +(Q.get('fps') || 30);   // &fps=45 for render-pc.mjs (kit/preview.mjs converts to 30 itself)
window.renderFrame = f => {setT(f / FPSQ - VO); composer.render();};
const q0 = Q.get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * FPSQ));
window.ready = true;
