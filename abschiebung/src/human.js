// Einheitliche, gesichtslose Figur für „Abschiebungen“ (Wunsch 19.12.2026: realistisch proportioniert, in allen Einstellungen dasselbe Modell).
// Gebaut in Metern (1,75 m groß, etwa 7,6 Kopflängen), im Modell mit 0,2 skaliert. Gelenke als Gruppen: Hüfte, Knie, Schulter, Ellbogen.
// makeHuman(o) → {g, J, pose(name, phase)}; bake(h) → eine Geometrie mit Vertex-Farben (für stehende oder sitzende Figuren, schnell zu zeichnen).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

const PI = Math.PI;
export const SCALE = 0.2;
// Lathe-Profil einer Kapsel mit zwei Radien (oben r0, unten r1), Ursprung am oberen Gelenk, Länge nach unten
let LOD = 1;
function taper(r0, r1, len, seg = 14) {seg = Math.max(6, Math.round(seg * LOD));const p = [];
  for (let i = 0; i <= 5; i++) {const a = i / 5 * PI / 2; p.push(new THREE.Vector2(Math.max(1e-4, r0 * Math.sin(a)), r0 * Math.cos(a)));}
  for (let i = 0; i <= 5; i++) {const b = i / 5 * PI / 2; p.push(new THREE.Vector2(Math.max(1e-4, r1 * Math.cos(b)), -len - r1 * Math.sin(b)));}
  return new THREE.LatheGeometry(p, seg);}
// Rumpf: Profil (y, Radius), elliptisch gestaucht (Breite sx, Tiefe sz)
function body(prof, sx, sz, seg = 24) {seg = Math.max(8, Math.round(seg * LOD));const g = new THREE.LatheGeometry(prof.map(([y, r]) => new THREE.Vector2(Math.max(1e-4, r), y)), seg); g.scale(sx, 1, sz); return g;}

export const SKIN = ['#e9c3a2', '#d3a07c', '#b07a58', '#8a5a3e', '#f1d2b8', '#c48d68', '#6e4630'];
export const HAIR = ['#2a1d15', '#4b3020', '#7a5232', '#a8a29a', '#16120f', '#c49a6a', '#3a2a22'];
export const TOPS = ['#33445e', '#8a6a4a', '#5c6b4f', '#a24f3d', '#d2c3a6', '#4f6f8f', '#7a4f6a', '#c79a3e', '#e5e0d6', '#2f3238', '#6d8fa8', '#b46a4a'];
export const PANTS = ['#2a2f3a', '#3b3631', '#5a5f66', '#d8d0c0', '#24364f', '#4a4038'];
const MATS = new Map();
const mat = (c, rough = 0.8) => {const k = c + rough; if (!MATS.has(k)) MATS.set(k, new THREE.MeshStandardMaterial({color: c, roughness: rough, metalness: 0})); return MATS.get(k);};
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};

// o: {seed, top, pants, skin, hair, shoes, hairStyle: 'short'|'long'|'bun'|'none', coat, uniform, bag: 'roller'|'backpack'|null}
export function makeHuman(o = {}) {
  const R = rng(o.seed || 1), pick = a => a[Math.floor(R() * a.length)]; LOD = o.lod || 1; const sg = n => Math.max(6, Math.round(n * LOD));
  const top = mat(o.top || pick(TOPS), 0.85), pants = mat(o.pants || pick(PANTS), 0.8), skin = mat(o.skin || pick(SKIN), 0.62);
  const hair = mat(o.hair || pick(HAIR), 0.75), shoes = mat(o.shoes || '#1c1b1e', 0.5);
  const hs = o.hairStyle || pick(['short', 'short', 'long', 'bun', 'short', 'long']);
  const add = (par, geo, m, x = 0, y = 0, z = 0) => {const me = new THREE.Mesh(geo, m); me.position.set(x, y, z); me.castShadow = true; me.receiveShadow = true; par.add(me); return me;};
  const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
  const root = new THREE.Group(), g = grp(root); g.scale.setScalar(SCALE);
  const pelvis = grp(g, 0, 0.95, 0);
  // Becken und Hose oben
  add(pelvis, body([[-0.13, 0.0], [-0.12, 0.11], [-0.06, 0.162], [0.04, 0.162], [0.08, 0.15], [0.1, 0.0]], 1.04, 0.6), pants, 0, 0, 0);
  // Oberkörper (Jacke/Pullover), Schultern abgerundet
  const torso = grp(pelvis, 0, 0.06, 0);
  const tp = o.coat ? [[-0.42, 0.0], [-0.41, 0.2], [-0.2, 0.185], [0.0, 0.17], [0.18, 0.175], [0.3, 0.19], [0.38, 0.185], [0.43, 0.15], [0.46, 0.08], [0.47, 0.0]]
    : [[-0.04, 0.0], [-0.03, 0.166], [0.08, 0.156], [0.2, 0.168], [0.3, 0.186], [0.38, 0.19], [0.42, 0.175], [0.45, 0.12], [0.475, 0.05], [0.48, 0.0]];
  add(torso, body(tp, 1.12, 0.64), top);
  if (o.uniform) {add(torso, new THREE.CylinderGeometry(0.175, 0.175, 0.04, 20).scale(1.12, 1, 0.66), mat('#1b1d22', 0.5), 0, 0.0, 0);}   // Gürtel
  add(torso, new THREE.CylinderGeometry(0.05, 0.056, 0.1, sg(14)), skin, 0, 0.5, 0.0);                    // Hals
  const head = grp(torso, 0, 0.62, 0.005);
  add(head, new THREE.SphereGeometry(1, sg(24), sg(18)).scale(0.078, 0.112, 0.098), skin, 0, 0, 0);              // Kopf, ohne Gesicht
  if (hs !== 'none') {const cap = add(head, new THREE.SphereGeometry(1, sg(24), sg(14), 0, PI * 2, 0, PI * (hs === 'short' ? 0.47 : 0.54)).scale(0.086, 0.121, 0.106), hair, 0, 0.006, -0.008); cap.rotation.x = -0.42;
    if (hs === 'long') add(head, body([[-0.2, 0.0], [-0.19, 0.075], [-0.05, 0.09], [0.06, 0.088], [0.08, 0.0]], 1.0, 0.75), hair, 0, 0.0, -0.035);
    if (hs === 'bun') add(head, new THREE.SphereGeometry(0.042, 14, 10), hair, 0, 0.06, -0.09);}
  // Beine: Oberschenkel, Unterschenkel, Schuh
  const J = {pelvis, torso, head};
  for (const s of [-1, 1]) {const k = s < 0 ? 'L' : 'R';
    const hip = grp(pelvis, s * 0.09, -0.02, 0); add(hip, taper(0.078, 0.056, 0.43), pants);
    const knee = grp(hip, 0, -0.45, 0); add(knee, taper(0.054, 0.04, 0.41), pants);
    const ank = grp(knee, 0, -0.44, 0); add(ank, new RoundedBoxGeometry(0.1, 0.075, 0.27, 2, 0.03), shoes, 0, -0.012, 0.045);
    J['hip' + k] = hip; J['knee' + k] = knee; J['ank' + k] = ank;}
  // Arme: Oberarm, Unterarm, Hand
  for (const s of [-1, 1]) {const k = s < 0 ? 'L' : 'R';
    const sh = grp(torso, s * 0.19, 0.385, 0); add(sh, taper(0.049, 0.041, 0.28), top);
    const el = grp(sh, 0, -0.3, 0); add(el, taper(0.041, 0.033, 0.23), top);
    const hand = grp(el, 0, -0.27, 0); add(hand, new THREE.SphereGeometry(1, sg(12), sg(10)).scale(0.034, 0.072, 0.022), skin, 0, -0.03, 0);
    J['sh' + k] = sh; J['el' + k] = el; J['hand' + k] = hand;}
  // Gepäck
  let bag = null;
  if (o.bag === 'roller') {bag = grp(g, 0.32, 0, 0.0); const bc = mat(o.bagColor || pick(['#2b2f38', '#7d8a96', '#b9a07a', '#3f5b78', '#9a5a46', '#dcd6cc']), 0.45);
    add(bag, new RoundedBoxGeometry(0.2, 0.56, 0.38, 3, 0.04), bc, 0, 0.36, 0);
    for (const z of [-0.15, 0.15]) add(bag, new THREE.CylinderGeometry(0.03, 0.03, 0.03, 12), mat('#18181a', 0.6), 0, 0.04, z).rotation.z = PI / 2;
    for (const z of [-0.05, 0.05]) add(bag, new THREE.CylinderGeometry(0.009, 0.009, 0.3, 8), mat('#9a9ca2', 0.3), 0, 0.79, z);
    add(bag, new RoundedBoxGeometry(0.04, 0.035, 0.14, 2, 0.012), mat('#18181a', 0.6), 0, 0.94, 0);}
  if (o.bag === 'backpack') add(torso, new RoundedBoxGeometry(0.3, 0.42, 0.16, 3, 0.05), mat(o.bagColor || pick(['#2f3a44', '#7a3f35', '#4a5a3a', '#c4a464']), 0.8), 0, 0.22, -0.2);
  const h = {g: root, inner: g, J, bag, o};
  h.pose = (name, ph = 0) => pose(h, name, ph); h.pose(o.pose || 'stand', o.phase || 0);
  return h;}

// Posen: stand (leicht entspannt), hold (rechte Hand am Kofferbügel), walk (Gehzyklus, ph in Radiant), sit
export function pose(h, name, ph = 0) {const J = h.J;
  const set = (o, x = 0, y = 0, z = 0) => o.rotation.set(x, y, z);
  J.pelvis.position.y = 0.95; set(J.pelvis); set(J.torso); set(J.head);
  if (name === 'walk') {const s = Math.sin(ph), c = Math.cos(ph);
    set(J.hipL, -0.42 * s); set(J.hipR, 0.42 * s);
    set(J.kneeL, 0.08 + 0.62 * Math.max(0, Math.sin(ph - 1.1))); set(J.kneeR, 0.08 + 0.62 * Math.max(0, Math.sin(ph + PI - 1.1)));
    set(J.ankL, 0.25 * Math.max(0, -s) - 0.1 * Math.max(0, s)); set(J.ankR, 0.25 * Math.max(0, s) - 0.1 * Math.max(0, -s));
    set(J.shL, 0.32 * s, 0, 0.06); set(J.shR, -0.32 * s, 0, -0.06); set(J.elL, -0.25 - 0.15 * Math.max(0, s)); set(J.elR, -0.25 - 0.15 * Math.max(0, -s));
    J.pelvis.position.y = 0.95 - 0.012 + 0.012 * Math.abs(c); J.pelvis.rotation.y = 0.06 * s; J.torso.rotation.y = -0.1 * s;
    if (h.bag) {set(J.shR, 0.0, 0, -0.18); set(J.elR, -0.05);}}
  else if (name === 'sit') {set(J.hipL, -PI / 2 + 0.05, 0, 0.05); set(J.hipR, -PI / 2 + 0.05, 0, -0.05); set(J.kneeL, PI / 2 - 0.05); set(J.kneeR, PI / 2 - 0.05); set(J.ankL); set(J.ankR);
    set(J.shL, -0.35, 0, 0.1); set(J.shR, -0.35, 0, -0.1); set(J.elL, -0.9); set(J.elR, -0.9); J.pelvis.position.y = 0.5;}
  else {   // stand / hold
    set(J.hipL, 0, 0, 0.03); set(J.hipR, 0, 0, -0.03); set(J.kneeL, 0.02); set(J.kneeR, 0.02); set(J.ankL, 0, 0.0, 0); set(J.ankR);
    set(J.shL, 0.04, 0, 0.07); set(J.shR, 0.04, 0, -0.07); set(J.elL, -0.12); set(J.elR, -0.12);
    if (name === 'hold' && h.bag) {set(J.shR, 0.0, 0, -0.2); set(J.elR, -0.05);}
    if (name === 'look') {set(J.head, -0.28); set(J.torso, -0.03);}   // schaut zur Tafel hoch
    J.pelvis.rotation.y = 0.04 * Math.sin(ph); J.torso.rotation.y = -0.03 * Math.sin(ph);}}

// Statische Figur zu einer einzigen Geometrie mit Vertex-Farben zusammenfassen (Weltlage relativ zur Figur)
export function bake(h) {h.g.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(h.g.matrixWorld).invert(), geos = [];
  h.g.traverse(m => {if (!m.isMesh) return; const gg = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
    for (const k of Object.keys(gg.attributes)) if (k !== 'position' && k !== 'normal') gg.deleteAttribute(k);
    gg.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld)); const c = m.material.color, n = gg.attributes.position.count, col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;} gg.setAttribute('color', new THREE.BufferAttribute(col, 3)); geos.push(gg);});
  return mergeGeometries(geos, false);}
export const bakedMat = () => new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.78, metalness: 0});
