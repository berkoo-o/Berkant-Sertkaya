// Dinge am Kalender-Strand: Sonnenschirm mit Datum, Holzliege mit Leinenauflage, Tasche, Buch, Hut, Handtuch, Muscheln. Alles aus Formeln, Maße in Metern, z oben.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const PI = Math.PI, V = (...a) => new THREE.Vector3(...a);
export const RAD = 1.28, MAST = 2.02, KEGEL = 0.40; // Radius, Höhe der Schirmkante, Höhe des Dachs
export const zufall = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
export const M = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'ZYX')), Array.isArray(s) ? V(...s) : V(s, s, s));

// Sammler: viele Teile mit Farbe je Ecke zu einem Netz
export class Netz {
  constructor() {this.G = [];}
  dazu(g, m, farbe, rau = 0.7, tun) {
    g = g.index ? g.toNonIndexed() : g.clone(); for (const k of Object.keys(g.attributes)) if (!['position', 'normal'].includes(k)) g.deleteAttribute(k);
    if (tun) {const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, ...tun(p.getX(i), p.getY(i), p.getZ(i))); g.computeVertexNormals();}
    const p = g.attributes.position, n = p.count, F = new Float32Array(n * 3), R = new Float32Array(n).fill(rau), c = new THREE.Color(typeof farbe === 'string' ? farbe : '#fff');
    for (let i = 0; i < n; i++) {if (typeof farbe === 'function') {const j = i - i % 3; c.set(farbe((p.getX(j) + p.getX(j + 1) + p.getX(j + 2)) / 3, (p.getY(j) + p.getY(j + 1) + p.getY(j + 2)) / 3, (p.getZ(j) + p.getZ(j + 1) + p.getZ(j + 2)) / 3));} F.set([c.r, c.g, c.b], i * 3);}
    if (m) g.applyMatrix4(m); g.setAttribute('color', new THREE.BufferAttribute(F, 3)); g.setAttribute('aRau', new THREE.BufferAttribute(R, 1)); this.G.push(g); return this;}
  weich(g, ...r) {const n = this.G.length; this.dazu(g, ...r); return this.G[n];}
  netz(o, m) {for (const g of o.G) {const h = g.clone(); if (m) h.applyMatrix4(m); this.G.push(h);} return this;}
  geo() {return mergeGeometries(this.G);}
}
// verformte Teile brauchen glatte Normalen: gemeinsame Ecken behalten, erst danach auflösen
const formen = (g, tun) => {const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, ...tun(p.getX(i), p.getY(i), p.getZ(i))); g.computeVertexNormals(); return g;};
export function dingMaterial() {
  const m = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 1, metalness: 0, side: THREE.DoubleSide, shadowSide: THREE.DoubleSide});
  m.onBeforeCompile = s => {s.vertexShader = 'attribute float aRau; varying float vRau; varying vec3 vL;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vRau = aRau; vL = position;');
    s.fragmentShader = `varying float vRau; varying vec3 vL; float h1(vec3 p){ p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
      float n1(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h1(i), h1(i + vec3(1,0,0)), f.x), mix(h1(i + vec3(0,1,0)), h1(i + vec3(1,1,0)), f.x), f.y), mix(mix(h1(i + vec3(0,0,1)), h1(i + vec3(1,0,1)), f.x), mix(h1(i + vec3(0,1,1)), h1(i + 1.), f.x), f.y), f.z); }\n` + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        float ho = step(vRau, .56) * step(.54, vRau); diffuseColor.rgb *= mix(.93 + .14 * n1(vL * 26.), .66 + .56 * n1(vL * vec3(60., 5., 60.)), ho);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vRau;');};
  return m;}
const HOLZ = '#a9764a', HOLZR = 0.55, stab = (r, l, n = 8) => new THREE.CylinderGeometry(r, r, l, n, 1).rotateX(PI / 2);

// ---------- Schirm: Ursprung = Fußpunkt des Mastes, Dach oben, 8 Bahnen, eine davon zeigt genau nach vorn ----------
const NA = 192, rand = th => {const al = ((th + PI / 8) % (PI / 4) + PI / 4) % (PI / 4) - PI / 8; return [al, RAD * Math.cos(PI / 8) / Math.cos(al) * (1 - 0.022 * Math.cos(4 * al))];};
function dach() {
  const Q = 16, P = [], I = [], T = [];
  for (let q = 0; q <= Q; q++) for (let a = 0; a < NA; a++) {const th = a / NA * 2 * PI, [al, rb] = rand(th), u = q / Q, r = rb * u, sag = Math.cos(4 * al), falt = 0.0050 * Math.sin(al * 38 + Math.sin(th * 3) * 2) * u ** 3 * sag + 0.007 * Math.sin(al * 17 + 1 + 3 * Math.sin(th * 2)) * u * sag * Math.sin(u * 9 + th * 5);
    P.push(r * Math.cos(th), r * Math.sin(th), MAST + KEGEL * (1 - u ** 1.22) - 0.062 * sag * Math.sin(PI * Math.min(1, u * 0.92)) * u ** 0.6 + falt); T.push(0.5 + r * Math.cos(th) / 2.72, 0.5 + r * Math.sin(th) / 2.72);}
  for (let q = 0; q < Q; q++) for (let a = 0; a < NA; a++) {const b = (a + 1) % NA, i = q * NA + a, j = q * NA + b; if (q) I.push(i, i + NA, j); I.push(j, i + NA, j + NA);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); g.computeVertexNormals(); return g;}
// Dachstoff: Leinwandbindung, leichte Verfärbung, Licht scheint ein wenig durch
export function stoffMaterial(map) {const m = new THREE.MeshStandardMaterial({map, roughness: 0.82, metalness: 0, side: THREE.DoubleSide, shadowSide: THREE.DoubleSide, emissive: '#fff', emissiveMap: map, emissiveIntensity: 0.16}); m.userData.nass = {value: 0};
  m.onBeforeCompile = s => {s.uniforms.uNass = m.userData.nass; s.fragmentShader = `uniform float uNass; float h9(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); } float n9(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(h9(i), h9(i + vec2(1, 0)), f.x), mix(h9(i + vec2(0, 1)), h9(i + 1.), f.x), f.y); }\n` + s.fragmentShader
    .replace('#include <color_fragment>', 'diffuseColor.rgb *= .88 + .10 * n9(vMapUv * 9.) + .12 * n9(vMapUv * 31. + 5.) + .05 * n9(vMapUv * vec2(300., 90.)); diffuseColor.rgb *= mix(1., .74, uNass);')
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.82, .46, uNass);')
    .replace('#include <normal_fragment_maps>', 'vec2 w9 = vec2(n9(vMapUv * 24. + 3.) - .5 + (n9(vMapUv * 60.) - .5) * .6, n9(vMapUv * 24. + 40.) - .5 + (n9(vMapUv * 60. + 9.) - .5) * .6); normal = normalize(normal + vec3(w9 * .20, 0.));');};
  return m;}
export function schirmGeo() {
  const N = new Netz(), P = [], I = [], K = 4, n = NA; // Volant mit heller Kante
  for (let k = 0; k <= K; k++) for (let a = 0; a < n; a++) {const th = a / n * 2 * PI, [al, rb] = rand(th), v = k / K, r = rb + 0.004 + v * (0.010 + 0.006 * Math.sin(al * 26)), z = MAST + 0.002 - v * (0.15 - 0.006 * Math.abs(Math.sin(al * 8))); P.push(r * Math.cos(th), r * Math.sin(th), z);}
  for (let k = 0; k < K; k++) for (let a = 0; a < n; a++) {const b = (a + 1) % n; I.push(k * n + a, (k + 1) * n + a, k * n + b, k * n + b, (k + 1) * n + a, (k + 1) * n + b);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); N.dazu(g, null, (x, y, z) => z < MAST - 0.115 ? '#efe4d2' : '#981a23', 0.85);
  const saum = new THREE.CatmullRomCurve3([...Array(96)].map((_, i) => {const th = i / 96 * 2 * PI, [, rb] = rand(th); return V(rb * Math.cos(th), rb * Math.sin(th), MAST + 0.004);}), true); N.dazu(new THREE.TubeGeometry(saum, 192, 0.0085, 5, true), null, '#efe4d2', 0.8);
  const ho = MAST + KEGEL; N.dazu(stab(0.024, ho - 0.02, 14), M(0, 0, (ho - 0.02) / 2), HOLZ, HOLZR); N.dazu(stab(0.031, 0.14, 14), M(0, 0, 1.02), '#b99a5c', 0.3); N.dazu(stab(0.045, 0.07, 14), M(0, 0, MAST + 0.03), '#8a5c37', HOLZR);
  N.dazu(new THREE.SphereGeometry(0.036, 14, 10), M(0, 0, ho + 0.035), '#8a5c37', HOLZR); N.dazu(new THREE.CylinderGeometry(0.05, 0.062, 0.018, 16).rotateX(PI / 2), M(0, 0, ho + 0.004), '#efe4d2', 0.8);
  for (let i = 0; i < 8; i++) {const th = (i + 0.5) * PI / 4, ri = V(Math.cos(th), Math.sin(th), 0), a = V(0, 0, ho - 0.05), b = ri.clone().multiplyScalar(RAD - 0.02).setZ(MAST - 0.025), c = ri.clone().multiplyScalar(0.04).setZ(MAST + 0.03), e = a.clone().lerp(b, 0.52);
    for (const [p, q, r] of [[a, b, 0.010], [c, e, 0.008]]) N.dazu(stab(r, p.distanceTo(q), 6), new THREE.Matrix4().compose(p.clone().lerp(q, 0.5), new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), q.clone().sub(p).normalize()), V(1, 1, 1)), HOLZ, HOLZR);}
  return {dach: dach(), rest: N.geo()};}
export function dachBild(tag, wt) {
  const c = document.createElement('canvas'); c.width = c.height = 768; const g = c.getContext('2d'), k = 768 / 2.72, m = 384; g.fillStyle = '#971c25'; g.fillRect(0, 0, 768, 768);
  for (let i = 0; i < 8; i++) {g.save(); g.translate(m, m); g.rotate((i + 0.5) * PI / 4); const gr = g.createLinearGradient(0, -26, 0, 26); for (const [p, f] of [[0, 'rgba(60,0,8,0)'], [0.46, 'rgba(60,0,8,.20)'], [0.5, 'rgba(255,190,180,.20)'], [0.54, 'rgba(60,0,8,.22)'], [1, 'rgba(60,0,8,0)']]) gr.addColorStop(p, f); g.fillStyle = gr; g.fillRect(0, -26, 400, 52);
    g.strokeStyle = 'rgba(70,4,12,.55)'; g.lineWidth = 1.6; g.setLineDash([5, 3]); for (const o of [-4, 4]) {g.beginPath(); g.moveTo(14, o); g.lineTo(370, o); g.stroke();} g.restore();}
  g.globalAlpha = 0.05; g.fillStyle = '#000'; for (let i = 0; i < 768; i += 4) {g.fillRect(i, 0, 1.4, 768); g.fillRect(0, i, 768, 1.4);} g.globalAlpha = 1;
  g.fillStyle = '#fbf3e4'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; let f = 176; g.letterSpacing = '-2px'; do {g.font = `800 ${f--}px "Inter Tight"`;} while (g.measureText(tag).width > 556);
  const y = m + 0.075 * k + f * 0.728; g.fillText(tag, m, y); g.letterSpacing = '4px'; let q = 60; do {g.font = `600 ${q--}px "Inter Tight"`;} while (g.measureText(wt).width > 372); g.fillText(wt, m + 2, y + 26 + q * 0.728);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;}

// ---------- Liege: Länge entlang y, Fußende bei +y (Meer), Rückenteil bei −y hochgestellt ----------
const KN = -0.28, WI = 0.42;
const bieg = (x, y, z, h = 0.30) => {if (y > KN) return [x, y, z + h]; const s = KN - y; return [x, KN - s * Math.cos(WI) + z * Math.sin(WI), h + s * Math.sin(WI) + z * Math.cos(WI)];};
const quader = (b, l, h, r = 0.01, s = 2) => new RoundedBoxGeometry(b, l, h, s, r);
const polster = (b, l, h, naht) => (x, y, z) => {const ex = Math.min(1, (b / 2 - Math.abs(x)) / 0.05), ey = Math.min(1, (l / 2 - Math.abs(y)) / 0.05), rund = Math.sqrt(Math.max(0, 1 - (1 - ex) ** 2)) * Math.sqrt(Math.max(0, 1 - (1 - ey) ** 2)), q = ((y + 20) / naht) % 1, na = Math.exp(-((Math.min(q, 1 - q) * naht / 0.022) ** 2));
  return [x * (1 - 0.012 * na), y, z * (0.45 + 0.55 * rund) * (z > 0 ? 1 - 0.4 * na : 1) + (z > 0 ? h * 0.10 * Math.cos(x / b * PI) + 0.004 * Math.sin(x * 31 + y * 17) * rund : 0)];};
export function liegeGeo() {
  const R = new Netz(), P = new Netz(), b = 0.68, l = 1.94;
  for (const s of [-1, 1]) {R.dazu(quader(0.045, l, 0.075), M(s * b / 2, 0, 0.245), HOLZ, HOLZR); for (const y of [-0.78, 0.80]) R.dazu(quader(0.05, 0.06, 0.24), M(s * (b / 2 - 0.03), y, 0.12), '#9a6a40', HOLZR); R.dazu(new THREE.BoxGeometry(0.035, 0.72, 0.04, 1, 12, 1), null, HOLZ, HOLZR, (x, y, z) => bieg(x + s * (b / 2 - 0.05), y - 0.60, z - 0.005));}
  for (let i = 0; i < 15; i++) R.dazu(quader(b - 0.06, 0.075, 0.018, 0.005, 1), null, i % 3 ? HOLZ : '#b5835a', HOLZR, (x, y, z) => bieg(x, y + 0.92 - i * 0.128, z - 0.012));
  for (const s of [-1, 1]) R.dazu(quader(b, 0.05, 0.07), M(0, s * 0.955, 0.245), HOLZ, HOLZR);
  const f = polster(0.60, 1.86, 0.085, 0.24), kf = polster(0.46, 0.26, 0.10, 9);
  P.dazu(formen(new THREE.BoxGeometry(0.60, 1.86, 0.085, 14, 88, 3), (x, y, z) => {const q = f(x, y, z); return bieg(q[0], q[1], q[2] + 0.045);}), null, '#ffffff', 0.92);
  P.dazu(formen(new THREE.BoxGeometry(0.46, 0.26, 0.10, 14, 10, 3), (x, y, z) => {const q = kf(x, y, z); return bieg(q[0], q[1] - 0.74, q[2] + 0.135);}), null, '#fffaf0', 0.92);
  return {rahmen: R.geo(), polster: P.geo()};}

// ---------- Kleine Dinge (auf oder neben den Liegen), Ursprung wie Liege ----------
export function handtuch(f1, f2, von = 0.74, l = 0.95, b = 0.50) {const N = new Netz(), y0 = von - l / 2, g = formen(new THREE.BoxGeometry(b, l, 0.012, 12, 60, 1), (x, y, z) => bieg(x + 0.012 * Math.sin(y * 9), y + y0, z + 0.112 + 0.005 * Math.sin(y * 21 + x * 6) + 0.004 * Math.sin(x * 26 + y * 4))); N.dazu(g, null, (x, y) => {const q = Math.floor((von - y) / (l / 60)) % 12; return q > 7 && q < 11 ? f2 : f1;}, 0.95); return N;}
export function buch(f) {const N = new Netz(); N.dazu(quader(0.15, 0.215, 0.026, 0.004), M(0, 0, 0.013), '#efe8d8', 0.9); for (const z of [0.0285, 0]) N.dazu(quader(0.158, 0.225, 0.005, 0.002), M(0.002, 0, z), f, 0.45); N.dazu(quader(0.10, 0.03, 0.002, 0.0008), M(0.002, 0.05, 0.032), '#efe8d8', 0.6); return N;}
export function tasche(f = '#c09a62', leder = '#7d4c2c') {const N = new Netz(), k = Object.assign(new THREE.CylinderGeometry(1, 0.82, 0.30, 30, 9, true).rotateX(PI / 2)); N.dazu(formen(k, (x, y, z) => [x * 0.215 * (1 + 0.012 * Math.sin(z * 90)), y * 0.12 * (1 + 0.02 * Math.sin(z * 90)), z]), M(0, 0, 0.15), (x, y, z) => Math.floor((z + 1) / 0.034) % 2 ? f : '#a9844f', 0.95);
  N.dazu(new THREE.CircleGeometry(1, 24), M(0, 0, 0.21, 0, 0, 0, [0.205, 0.11, 1]), '#3a2c20', 1); N.dazu(quader(0.20, 0.13, 0.05, 0.02), M(0.03, 0, 0.255, 0.1, 0.2, 0.1), '#e8e1d3', 0.95); for (const s of [-1, 1]) N.dazu(new THREE.TorusGeometry(0.095, 0.0095, 8, 26, PI), M(0, s * 0.112, 0.29, PI / 2 - s * 0.55, 0, 0), leder, 0.5); return N;}
export function hut() {const N = new Netz(), P = [[0.001, 0.115], [0.05, 0.113], [0.078, 0.098], [0.09, 0.06], [0.094, 0.012], [0.12, 0.006], [0.17, 0.002], [0.215, 0.012]].map(p => new THREE.Vector2(...p)); N.dazu(formen(new THREE.LatheGeometry(P, 44).rotateX(PI / 2), (x, y, z) => [x, y * 1.06, z + 0.012 * Math.sin(Math.atan2(y, x) * 2) * (Math.hypot(x, y) > 0.12 ? 1 : 0)]), null, (x, y, z) => {const r = Math.hypot(x, y); return r < 0.096 && r > 0.088 ? '#2b3440' : r % 0.02 < 0.01 ? '#dcc391' : '#cfb27c';}, 0.9); return N;}
export function sandalen(f = '#6b4226') {const N = new Netz(); for (const s of [-1, 1]) {const m = M(s * 0.065, s * 0.03, 0, 0, 0, s * 0.14); N.dazu(new THREE.CylinderGeometry(1, 1, 0.022, 24, 1).rotateX(PI / 2), m.clone().multiply(M(0, 0, 0.011)), '#b98f5e', 0.8, (x, y, z) => [x * (0.043 + 0.008 * y), y * 0.13, z]); for (const [y, r] of [[0.045, 0.045], [-0.03, 0.043]]) N.dazu(new THREE.TorusGeometry(r, 0.008, 6, 16, PI), m.clone().multiply(M(0, y, 0.018, PI / 2, 0, 0)), f, 0.5);} return N;}
export function muschel(f) {const N = new Netz(); N.dazu(formen(new THREE.SphereGeometry(1, 18, 8, 0, 2 * PI, 0, PI / 2).rotateX(PI / 2), (x, y, z) => {const r = 1 - 0.05 * Math.abs(Math.sin(Math.atan2(y + 0.9, x) * 11)); return [x * r * (1 + 0.25 * y), y * 0.9 * r, z * 0.42 * r];}), null, f, 0.45); return N;}
export function tang(R, f) {const N = new Netz(), p = [V(0, 0, 0.012)]; let w = R() * 6.28; for (let i = 0; i < 6; i++) {w += (R() - 0.5) * 1.8; p.push(p.at(-1).clone().add(V(Math.cos(w) * 0.05, Math.sin(w) * 0.05, 0)));} N.dazu(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 18, 0.006 + R() * 0.006, 4), null, f, 0.6); return N;}
