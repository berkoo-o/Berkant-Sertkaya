// Einheitliche, gesichtslose Figur für „Abschiebungen“ (Wunsch 19.12.2026: realistisch proportioniert, in allen Einstellungen dasselbe Modell).
// Überarbeitet (19.12.2026, „zu einfache Figuren“): Körper aus Querschnitten (Schultern, Brust, Taille, Hüfte), Hals, Ohren, Hände mit Daumen, Schuhe mit Sohle,
// Kleidung je nach seed (Jacke, Pullover, Hoodie, Sakko, Hemd/Bluse, Steppjacke, Mantel) mit Kragen, Reißverschluss, Bündchen, Taschen, Gürtel,
// Frisuren mit Volumen (kurz, lang, Dutt, Locken, Mütze) und Bundespolizei-Uniform (uniform/police: true): Schirmmütze, hellblauer Hemdkragen mit Krawatte,
// Schulterklappen, Ärmelabzeichen, Funkgerät, Einsatzgürtel mit Holster, Reflexstreifen und „POLIZEI“ auf Brust und Rücken als echte Geometrie.
// Gebaut in Metern (1,75 m groß), im Modell mit 0,2 skaliert. Gelenke und Gliedmaßenlängen wie bisher (Schulter ±0,19, Oberarm 0,30, Unterarm 0,27, Hüfte ±0,09, Ober-/Unterschenkel 0,45/0,44).
// Jede Gelenkgruppe trägt genau EIN Mesh mit Vertex-Farben (wenige Draw-Calls für die laufenden Figuren); bake(h) fasst alles zu einer Geometrie zusammen.
// makeHuman(o) → {g, J, pose(name, phase)}; bake(h) → BufferGeometry mit Vertex-Farben; bakedMat() → passendes Material.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

const PI = Math.PI, TAU = 2 * PI, V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const SCALE = 0.2;
export const SKIN = ['#e9c3a2', '#d3a07c', '#b07a58', '#8a5a3e', '#f1d2b8', '#c48d68', '#6e4630'];
export const HAIR = ['#2a1d15', '#4b3020', '#7a5232', '#a8a29a', '#16120f', '#c49a6a', '#3a2a22'];
export const TOPS = ['#33445e', '#8a6a4a', '#5c6b4f', '#a24f3d', '#d2c3a6', '#4f6f8f', '#7a4f6a', '#c79a3e', '#e5e0d6', '#2f3238', '#6d8fa8', '#b46a4a'];
export const PANTS = ['#2a2f3a', '#3b3631', '#5a5f66', '#d8d0c0', '#24364f', '#4a4038'];
const SHIRTS = ['#f2f0ea', '#dfe7f0', '#ece4d4', '#e9eef2'], SCARF = ['#c9b79a', '#7b8a74', '#a8574a', '#d9d2c4', '#4d5d78', '#b99a5a'];
const BEANIE = ['#2f3640', '#8c4a3c', '#c8b796', '#4f6b5a', '#d9d4ca', '#3f4f6e'], BAGS = ['#2b2f38', '#7d8a96', '#b9a07a', '#3f5b78', '#9a5a46', '#dcd6cc'];
const SNEAK = ['#f1efea', '#2a2c31', '#8d939b', '#d9cfbf', '#3d4a5c'], LEATHER = ['#2a211c', '#4a3324', '#1d1d20', '#6b4a32'];

let LOD = 1;
const sg = (n, m = 4) => Math.max(m, Math.round(n * LOD));
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const ss = (c, e) => Math.sign(c) * Math.pow(Math.abs(c), e), clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, t) => a + (b - a) * t;
const sm = t => {t = clamp(t, 0, 1); return t * t * (3 - 2 * t);};
const col = c => c instanceof THREE.Color ? c : new THREE.Color(c), shade = (c, k) => col(c).clone().multiplyScalar(k), mix = (a, b, t) => col(a).clone().lerp(col(b), t);

// ---------- Geometrie-Bausteine ----------
// Gitterfläche: f(i, j) → Vector3. i läuft um (wrap) oder 0..ni, j = 0..nj; Normale = dI × dJ (nach außen bei x = sin φ, z = cos φ und j aufwärts)
function grid(ni, nj, f, o = {}) {
  const wrap = !!o.wrap, p0 = !!o.pole0, p1 = !!o.pole1, cols = wrap ? ni : ni + 1, pos = [], st = [], idx = [];
  const pole = j => (j === 0 && p0) || (j === nj && p1);
  for (let j = 0; j <= nj; j++) {st.push(pos.length / 3); for (let i = 0; i < (pole(j) ? 1 : cols); i++) {const p = f(i, j); pos.push(p.x, p.y, p.z);}}
  const at = (i, j) => pole(j) ? st[j] : st[j] + (wrap ? i % ni : i);
  for (let j = 0; j < nj; j++) for (let i = 0; i < ni; i++) {const a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), d = at(i, j + 1);
    if (a !== b) idx.push(a, b, d); if (c !== d) idx.push(b, c, d);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;}
function flipIdx(g) {const ix = g.index.array; for (let k = 0; k < ix.length; k += 3) {const t = ix[k + 1]; ix[k + 1] = ix[k + 2]; ix[k + 2] = t;} g.computeVertexNormals(); return g;}
// Wicklung prüfen: inside(p, k) liefert einen Punkt im Inneren; zeigen die Normalen überwiegend hinein, wird gedreht
function orient(g, inside) {const p = g.attributes.position, n = g.attributes.normal, v = V3(); let d = 0;
  for (let k = 0; k < p.count; k++) {v.fromBufferAttribute(p, k); const c = inside(v, k); d += n.getX(k) * (v.x - c.x) + n.getY(k) * (v.y - c.y) + n.getZ(k) * (v.z - c.z);}
  return d < 0 ? flipIdx(g) : g;}
// Drehkörper: pts [[r, y], …] von oben nach unten (Radius 0 an einem Ende = geschlossen)
function lathe(pts, seg) {const p = pts.slice().reverse(), n = p.length;
  return grid(seg, n - 1, (i, j) => {const a = i / seg * TAU, [r, y] = p[j]; return V3(r * Math.sin(a), y, r * Math.cos(a));}, {wrap: true, pole0: p[0][0] < 1e-5, pole1: p[n - 1][0] < 1e-5});}
// Profil mit Halbkugel oben (r0) und, falls r1 > 0, unten; mid [[y, r], …] von oben nach unten
function capsule(r0, mid, r1, k = 4) {const out = [[0, mid[0][0] + r0]], y1 = mid[mid.length - 1][0];
  for (let i = 1; i < k; i++) {const a = i / k * PI / 2; out.push([r0 * Math.sin(a), mid[0][0] + r0 * Math.cos(a)]);}
  const rg = LOD >= 0.7;   // Zusatzringe am Übergang (Normalen bleiben radial, keine Helligkeitsstufe an Knie und Ellbogen)
  if (rg) out.push([mid[0][1], mid[0][0] + 0.003]); for (const [y, r] of mid) out.push([r, y]);
  if (r1 > 0 && rg) out.push([mid[mid.length - 1][1], y1 - 0.003]);
  if (r1 > 0) for (let i = 1; i <= k; i++) {const b = i / k * PI / 2; out.push([i === k ? 0 : r1 * Math.cos(b), y1 - r1 * Math.sin(b)]);}
  return out;}
// Aufgesetztes Teil (Tasche, Revers, Buchstabe …) auf einer Fläche S(u, v, off); q = Ecken [u, v] (00, 10, 01, 11); der Rand fällt bis unter die Oberfläche
function pillow(S, q, off, nu = 1, nv = 1, base = -0.002) {
  const at = (s, t) => [lerp(lerp(q[0][0], q[1][0], s), lerp(q[2][0], q[3][0], s), t), lerp(lerp(q[0][1], q[1][1], s), lerp(q[2][1], q[3][1], s), t)];
  const g = grid(nu + 2, nv + 2, (i, j) => {const e = i === 0 || i === nu + 2 || j === 0 || j === nv + 2, [u, v] = at(clamp(i - 1, 0, nu) / nu, clamp(j - 1, 0, nv) / nv); return S(u, v, e ? base : off);});
  const [uc, vc] = at(0.5, 0.5), n = S(uc, vc, 0.01).sub(S(uc, vc, 0)), na = g.attributes.normal; let d = 0;
  for (let k = 0; k < na.count; k++) d += na.getX(k) * n.x + na.getY(k) * n.y + na.getZ(k) * n.z;
  return d < 0 ? flipIdx(g) : g;}
// Flacher Aufdruck (Buchstaben): Viereck dicht über der Fläche, ohne Rand
function decal(S, q, off) {const g = grid(1, 1, (i, j) => S(...q[j * 2 + i], off)), n = S(...q[0], off + 0.01).sub(S(...q[0], off)), na = g.attributes.normal;
  return na.getX(0) * n.x + na.getY(0) * n.y + na.getZ(0) * n.z < 0 ? flipIdx(g) : g;}
// Beidseitige Platte: S(u, v) → {p, n}; Dicke t (Zahl oder Funktion t(u, v)) — Mützenschirm, Haarfall
function slab(S, nu, nv, t) {const T = typeof t === 'function' ? t : () => t, pos = [], idx = [], vid = (l, i, j) => l * (nu + 1) * (nv + 1) + j * (nu + 1) + i;
  for (const sgn of [1, -1]) for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {const {p, n} = S(i / nu, j / nv), h = T(i / nu, j / nv) / 2 * sgn; pos.push(p.x + n.x * h, p.y + n.y * h, p.z + n.z * h);}
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {idx.push(vid(0, i, j), vid(0, i + 1, j), vid(0, i, j + 1), vid(0, i + 1, j), vid(0, i + 1, j + 1), vid(0, i, j + 1));
    idx.push(vid(1, i, j), vid(1, i, j + 1), vid(1, i + 1, j), vid(1, i + 1, j), vid(1, i, j + 1), vid(1, i + 1, j + 1));}
  const loop = []; for (let i = 0; i < nu; i++) loop.push([i, 0]); for (let j = 0; j < nv; j++) loop.push([nu, j]); for (let i = nu; i > 0; i--) loop.push([i, nv]); for (let j = nv; j > 0; j--) loop.push([0, j]);
  loop.forEach(([i0, j0], k) => {const [i1, j1] = loop[(k + 1) % loop.length], a = vid(0, i0, j0), b = vid(0, i1, j1), c = vid(1, i1, j1), d = vid(1, i0, j0); idx.push(a, d, b, b, d, c);});
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const {n} = S(0.5, 0.5), na = g.attributes.normal, c = vid(0, nu >> 1, nv >> 1); return na.getX(c) * n.x + na.getY(c) * n.y + na.getZ(c) * n.z < 0 ? flipIdx(g) : g;}
// Gurt entlang eines Pfads: pts [{p, n}] (n = Flächennormale), Breite w, Dicke t
function strap(pts, w, t) {const curve = new THREE.CatmullRomCurve3(pts.map(q => q.p)), N = Math.max(8, pts.length * 3);
  const nrm = s => {const f = s * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)); return pts[i].n.clone().lerp(pts[i + 1].n, f - i).normalize();};
  const g = grid(4, N, (i, j) => {const s = j / N, p = curve.getPointAt(s), n = nrm(s), b = curve.getTangentAt(s).cross(n).normalize(), [cb, cn] = [[-1, 0], [1, 0], [1, 1], [-1, 1]][i % 4];
    return p.addScaledVector(b, cb * w / 2).addScaledVector(n, cn * t);}, {wrap: true});
  return orient(g, (v, k) => {const s = Math.floor(k / 4) / N; return curve.getPointAt(s).addScaledVector(nrm(s), t / 2);});}
const rbox = (w, h, d, r, s = 1) => new RoundedBoxGeometry(w, h, d, s, Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4));
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const ball = (r, a = 8, b = 6) => new THREE.SphereGeometry(r, a, b);

// Querschnitts-Rumpf: rings [y, halbe Breite, Tiefe vorn, Tiefe hinten, Exponent], add = Kleidungsdicke
// P(φ, y, off) (φ = 0 vorn, π/2 = +x), F(x, y, Seite ±1, off) über die Breite vorn/hinten, FN wie F mit Normale
function mkLoft(rings, add = 0) {const N = rings.length, K = (i, k) => rings[clamp(i, 0, N - 1)][k] + (k >= 1 && k <= 3 ? add : 0);
  const R = y => {let i = 0; while (i < N - 2 && y > rings[i + 1][0]) i++; const y0 = K(i, 0), y1 = K(i + 1, 0), h = y1 - y0, t = clamp((y - y0) / h, 0, 1), t2 = t * t, t3 = t2 * t, out = [];
    for (let k = 1; k < 5; k++) {const m0 = (K(i + 1, k) - K(i - 1, k)) / (K(i + 1, 0) - K(i - 1, 0)) * h, m1 = (K(i + 2, k) - K(i, k)) / (K(i + 2, 0) - K(i, 0)) * h;
      out.push((2 * t3 - 3 * t2 + 1) * K(i, k) + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * K(i + 1, k) + (t3 - t2) * m1);}
    return out;};
  const base = (ph, y) => {const [w, df, db, n] = R(y), s = Math.sin(ph), c = Math.cos(ph), e = 2 / n; return V3(w * ss(s, e), y, (c > 0 ? df : db) * ss(c, e));};
  const P = (ph, y, off = 0) => {const p = base(ph, y); if (!off) return p; const h = 1e-3, a = base(ph + h, y).sub(base(ph - h, y)), b = base(ph, y + h).sub(base(ph, y - h)); return p.addScaledVector(a.cross(b).normalize(), off);};
  const phi = (x, y, side) => {const [w, , , n] = R(y), a = Math.asin(Math.pow(Math.min(1, Math.abs(x) / w), n / 2)) * Math.sign(x); return side > 0 ? a : PI - a;};
  const F = (x, y, side, off = 0) => P(phi(x, y, side), y, off);
  const FN = (x, y, side, off = 0) => ({p: F(x, y, side, off), n: F(x, y, side, off + 0.01).sub(F(x, y, side, off)).normalize()});
  // Hülle von y0 bis y1 (unten nach innen geschlossen, oben Pol), q(y) = zusätzlicher Abstand (Steppung)
  const geo = (y0, y1, nu, nv, q = () => 0, cap0 = 0.03) => {const o = cap0 === null ? 1 : 0;   // cap0 = null: unten offen (verdeckt)
    return grid(nu, nv + 2 - o, (i, j) => {j += o; if (j === 0) return V3(0, y0 + cap0, 0); if (j === nv + 2) return V3(0, y1 + 0.012, 0);
      const y = lerp(y0, y1, (j - 1) / nv); return P(i / nu * TAU, y, q(y));}, {wrap: true, pole0: !o, pole1: true});};
  // Ringband um den Rumpf zwischen ya und yb im Abstand off (Bündchen, Gürtel, Reflexstreifen)
  const band = (ya, yb, off, nu, base = -0.002) => grid(nu, 3, (i, j) => P(i / nu * TAU, j < 2 ? ya : yb, j === 0 || j === 3 ? base : off), {wrap: true});
  return {R, P, F, FN, phi, geo, band};}

// Rumpf (Meter, Rumpfgruppe = Becken + 0,06): y, halbe Breite, Tiefe vorn, Tiefe hinten, Exponent; unterhalb von −0,24 nur für den Mantel
const BODY = {
  m: [[-0.62, 0.205, 0.132, 0.14, 2.2], [-0.48, 0.2, 0.127, 0.134, 2.2], [-0.34, 0.19, 0.118, 0.126, 2.2], [-0.24, 0.174, 0.104, 0.115, 2.2], [-0.12, 0.17, 0.101, 0.113, 2.2], [-0.03, 0.16, 0.099, 0.104, 2.2],
    [0.06, 0.15, 0.098, 0.097, 2.25], [0.14, 0.151, 0.104, 0.098, 2.35], [0.22, 0.155, 0.112, 0.102, 2.5], [0.3, 0.158, 0.116, 0.107, 2.65], [0.36, 0.165, 0.11, 0.109, 2.8],
    [0.41, 0.182, 0.096, 0.102, 2.9], [0.445, 0.17, 0.08, 0.086, 2.6], [0.475, 0.125, 0.065, 0.069, 2.3], [0.497, 0.072, 0.052, 0.055, 2.1]],
  f: [[-0.62, 0.205, 0.132, 0.14, 2.2], [-0.48, 0.2, 0.127, 0.134, 2.2], [-0.34, 0.19, 0.118, 0.126, 2.2], [-0.24, 0.177, 0.105, 0.118, 2.2], [-0.12, 0.173, 0.102, 0.116, 2.2], [-0.03, 0.158, 0.098, 0.104, 2.2],
    [0.06, 0.138, 0.092, 0.094, 2.2], [0.14, 0.14, 0.098, 0.094, 2.3], [0.22, 0.148, 0.115, 0.098, 2.4], [0.28, 0.152, 0.123, 0.102, 2.5], [0.34, 0.156, 0.113, 0.104, 2.7],
    [0.41, 0.176, 0.094, 0.098, 2.8], [0.445, 0.164, 0.078, 0.084, 2.6], [0.475, 0.12, 0.063, 0.067, 2.3], [0.497, 0.07, 0.05, 0.053, 2.1]]};
// Becken mit Hose (Beckengruppe)
const PELV = {m: [[-0.15, 0.06, 0.04, 0.06, 2.2], [-0.12, 0.13, 0.066, 0.094, 2.2], [-0.07, 0.163, 0.084, 0.112, 2.3], [-0.01, 0.167, 0.097, 0.108, 2.3], [0.05, 0.158, 0.099, 0.1, 2.2], [0.1, 0.15, 0.096, 0.096, 2.2]],
  f: [[-0.15, 0.06, 0.04, 0.062, 2.2], [-0.12, 0.134, 0.066, 0.098, 2.2], [-0.07, 0.168, 0.084, 0.116, 2.3], [-0.01, 0.168, 0.096, 0.11, 2.3], [0.05, 0.152, 0.095, 0.098, 2.2], [0.1, 0.142, 0.092, 0.093, 2.2]]};
// Kleidung: Abstand zum Körper, Saum (Rumpfkoordinaten), Bündchenhöhe, Kragen, Extras
const GAR = {
  jacket: {off: 0.013, hem: -0.14, band: 0.03, cuff: 1, collar: 'stand', zip: 1, pockets: 'welt'},
  sweater: {off: 0.008, hem: -0.1, band: 0.035, cuff: 1, collar: 'crew'},
  hoodie: {off: 0.014, hem: -0.12, band: 0.035, cuff: 1, collar: 'hood', pockets: 'kanga'},
  blazer: {off: 0.011, hem: -0.17, collar: 'lapel', pockets: 'flap', shirt: 1, buttons: [0.1]},
  shirt: {off: 0.004, hem: -0.005, collar: 'shirt', placket: 1, belt: 1},
  blouse: {off: 0.004, hem: -0.005, collar: 'shirt', belt: 1},
  puffer: {off: 0.024, hem: -0.13, band: 0.03, cuff: 1, collar: 'stand', zip: 1, quilt: 0.072},
  coat: {off: 0.016, hem: -0.58, collar: 'lapel', pockets: 'coat', shirt: 1, buttons: [0.16, 0.06, -0.04]},
  uniform: {off: 0.013, hem: -0.053, collar: 'uniform', zip: 1}};
// Blockbuchstaben für „POLIZEI“ (Einheiten, Höhe 5): Rechtecke [x0, y0, x1, y1] oder Vierecke [[x, y] ×4], ohne Überlappung
const GLYPH = {P: [[0, 0, 1, 5], [1, 4, 3, 5], [2, 2, 3, 4], [1, 2, 2, 3]], O: [[0, 0, 1, 5], [2, 0, 3, 5], [1, 4, 2, 5], [1, 0, 2, 1]], L: [[0, 0, 1, 5], [1, 0, 2.8, 1]], I: [[0, 0, 1, 5]],
  Z: [[0, 4, 3, 5], [0, 0, 3, 1], [[0, 1], [1.25, 1], [1.75, 4], [3, 4]]], E: [[0, 0, 1, 5], [1, 4, 3, 5], [1, 2, 2.5, 3], [1, 0, 3, 1]]};
const GW = {P: 3, O: 3, L: 2.8, I: 1, Z: 3, E: 3};

// Kopf (Kopfgruppe): Ellipsoid mit schmalerem Kiefer und vollerem Hinterkopf, ohne Gesicht
const HA = 0.078, HB = 0.112, HC = 0.098;
function headPt(ph, th, off = 0) {const s = Math.sin(th), dx = s * Math.sin(ph), dy = Math.cos(th), dz = s * Math.cos(ph);
  const x = HA * dx * (dy < 0 ? 1 - 0.2 * dy * dy : 1), y = HB * dy, z = HC * dz * (dz < 0 ? 1.04 : 1) + (dy < 0 && dz > 0 ? 0.004 * dz * -dy : 0);
  if (!off) return V3(x, y, z); const n = V3(x / (HA * HA), y / (HB * HB), z / (HC * HC)).normalize(); return V3(x + n.x * off, y + n.y * off, z + n.z * off);}
const wrapA = a => Math.atan2(Math.sin(a), Math.cos(a));
// Haaransatz als Polarwinkel ab Scheitel je Richtung: vorn f, hinten b, Aussparung über den Ohren
const hairline = (ph, f, b, notch) => {const a = Math.abs(wrapA(ph)); return f + (b - f) * (1 - Math.cos(a)) / 2 - notch * Math.exp(-(((a - PI / 2) / 0.33) ** 2));};

let LIVE = null;
// o: {seed, top, pants, skin, hair, shoes, hairStyle: 'short'|'long'|'bun'|'curly'|'beanie'|'none', garment, coat, uniform|police, cap (false = ohne Mütze), fem,
//     bag: 'roller'|'backpack'|null, bagColor, pose, phase, lod}
export function makeHuman(o = {}) {
  const R = rng(o.seed || 1), pick = a => a[Math.floor(R() * a.length)], chance = p => R() < p;
  LOD = o.lod || 1; const det = LOD >= 0.75, police = !!(o.uniform || o.police);
  const topC = col(o.top || pick(TOPS)), pantsC = col(o.pants || pick(PANTS)), skinC = col(o.skin || pick(SKIN)), hairC = col(o.hair || pick(HAIR));
  const hs = o.hairStyle || pick(['short', 'short', 'long', 'bun', 'short', 'long', 'curly', 'beanie']);
  const fem = o.fem ?? (hs === 'long' || hs === 'bun'), standOnly = ['stand', 'hold', 'look'].includes(o.pose);
  let gar = police ? 'uniform' : o.garment || (o.coat ? 'coat' : null);
  if (!gar) gar = pick(['jacket', 'jacket', 'sweater', 'hoodie', 'blazer', fem ? 'blouse' : 'shirt', 'puffer', ...(standOnly ? ['coat', 'coat'] : [])]);
  if (gar === 'coat' && !standOnly && !o.coat && o.garment !== 'coat') gar = 'jacket';   // langer Mantel nur für Stehende (gehende oder sitzende Beine liefen hindurch)
  if (gar === 'hoodie' && (hs === 'long' || o.bag === 'backpack')) gar = 'sweater';
  const walker = !o.pose || o.pose === 'walk';   // gehende Figuren: Jacke und Sakko etwas kürzer, damit die schwingenden Oberschenkel nicht durch den Saum stoßen
  const G = walker && (gar === 'jacket' || gar === 'blazer') ? {...GAR[gar], hem: -0.115} : GAR[gar], rib = shade(topC, 0.8), shirtC = col(police ? '#a9c6e4' : pick(SHIRTS)), capOn = police && o.cap !== false;
  const scarf = !police && hs !== 'long' && ['jacket', 'coat', 'puffer', 'blazer'].includes(gar) && chance(0.3) ? col(pick(SCARF)) : null;
  const shoeT = police ? 'boot' : gar === 'blazer' || gar === 'coat' ? pick(['leather', 'leather', 'sneaker']) : pick(['sneaker', 'sneaker', 'leather', 'boot']);
  const shoeC = col(o.shoes || (shoeT === 'sneaker' ? pick(SNEAK) : police ? '#151619' : pick(LEATHER)));
  const tie = police || (gar === 'blazer' && chance(0.4)), tieC = col(police ? '#1a2234' : pick(['#3a3f52', '#6a2f36', '#2f4a5a']));
  const turnUp = !police && gar !== 'coat' && (pantsC.r + pantsC.g + pantsC.b > 0.5 || chance(0.25)), beanieC = col(pick(BEANIE)), pompom = chance(0.5);
  const beltC = col(pick(['#2a211c', '#1c1c1f', '#5a3e2a'])), bagC = col(o.bagColor || pick(o.bag === 'backpack' ? ['#2f3a44', '#7a3f35', '#4a5a3a', '#c4a464', '#5a6470'] : BAGS));

  // Teile sammeln: je Gelenkgruppe eine Liste, am Ende zu einem Mesh verschmolzen
  const parts = new Map(), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  const push = (grp, geo, c) => {for (const k of Object.keys(geo.attributes)) if (k !== 'position' && k !== 'normal') geo.deleteAttribute(k);
    if (!geo.index) geo.setIndex([...Array(geo.attributes.position.count).keys()]);
    const n = geo.attributes.position.count, cc = col(c), a = new Float32Array(n * 3); for (let i = 0; i < n; i++) {a[i * 3] = cc.r; a[i * 3 + 1] = cc.g; a[i * 3 + 2] = cc.b;}
    geo.setAttribute('color', new THREE.BufferAttribute(a, 3)); if (!parts.has(grp)) parts.set(grp, []); parts.get(grp).push(geo); return geo;};
  const put = (grp, geo, c, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) => {M4.compose(V3(...p), Q.setFromEuler(E.set(...r)), V3(...s)); geo.applyMatrix4(M4); return push(grp, geo, c);};
  const putN = (grp, geo, c, p, n) => {M4.lookAt(n, V3(), Math.abs(n.y) > 0.95 ? V3(0, 0, 1) : V3(0, 1, 0)); M4.setPosition(p); geo.applyMatrix4(M4); return push(grp, geo, c);};   // +z der Geometrie zeigt entlang n
  const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
  const root = new THREE.Group(), g = grp(root); g.scale.setScalar(SCALE);
  const pelvis = grp(g, 0, 0.95, 0), torso = grp(pelvis, 0, 0.06, 0), head = grp(torso, 0, 0.62, 0.005);
  const J = {pelvis, torso, head};

  // ---------- Rumpf, Becken, Hals ----------
  const TL = mkLoft(fem ? BODY.f : BODY.m, G.off), PL = mkLoft(fem ? PELV.f : PELV.m), YC = -0.06, nuT = sg(26, 12), qOn = G.quilt && LOD >= 0.7;
  const quilt = qOn ? y => 0.0075 * (0.5 - 0.5 * Math.cos(TAU * (y - G.hem) / G.quilt)) : () => 0;
  put(torso, TL.geo(G.hem, 0.497, nuT, qOn ? Math.round((0.497 - G.hem) / G.quilt * 4) : sg(20, 9), quilt), topC);
  put(pelvis, PL.geo(YC, 0.1, sg(24, 10), sg(10, 5), () => 0, null), pantsC);   // Hose bis zum Schritt; darunter setzen die Oberschenkel mit dem halben Beckenquerschnitt an
  put(torso, lathe([[0.047, 0.6], [0.049, 0.55], [0.053, 0.48], [0.056, 0.44]], sg(12, 6)), skinC);
  if (G.band) put(torso, TL.band(G.hem, G.hem + G.band, 0.004 + (G.quilt ? 0.006 : 0), nuT), rib);   // Bündchen
  if (det) put(pelvis, pillow((u, v, off) => PL.F(u, v, 1, off), [[-0.004, -0.04], [0.004, -0.04], [-0.004, 0.03], [0.004, 0.03]], 0.0018, 1, 2, -0.001), shade(pantsC, 0.8));   // Hosennaht vorn
  if (det && gar !== 'uniform' && gar !== 'coat') for (const s of [-1, 1]) put(pelvis, pillow((u, v, off) => PL.F(s * u, v, -1, off), [[0.035, -0.07], [0.11, -0.07], [0.035, 0.0], [0.11, 0.0]], 0.003), shade(pantsC, 0.88));   // Gesäßtaschen
  if (G.belt) {put(pelvis, PL.band(0.045, 0.082, 0.009, sg(24, 10)), beltC); const b = PL.FN(0, 0.0635, 1, 0.012); putN(pelvis, box(0.036, 0.03, 0.006), '#b9a77a', b.p, b.n);}

  // ---------- Kragen, Front, Taschen ----------
  const FS = side => (u, v, off) => TL.F(side * u, v, side, off);   // Fläche vorn (1) oder hinten (−1), u = x in Leserichtung
  const ring = (rx, rz, y0, h, drop, open = 0, th = 0.006) => {   // Kragenring um den Hals (vorn um drop tiefer, vorn offen um ±open), mit Innenwand
    const nu = sg(22, 10), rows = [[-1, 0], [0, 0], [0, 1], [-1, 1], [-1, 0.15]];
    return grid(nu, 4, (i, j) => {const a = open ? lerp(open, TAU - open, i / nu) : i / nu * TAU, [dr, k] = rows[j], dy = -drop * (0.5 + 0.5 * Math.cos(a));
      return V3((rx + dr * th) * Math.sin(a), y0 + dy + k * h, (rz + dr * th) * Math.cos(a));}, {wrap: !open});};
  const CY = 0.462;
  if (G.collar === 'stand' && !scarf) put(torso, ring(0.072 + G.off * 0.3, 0.074 + G.off * 0.3, CY, 0.07, 0.03, 0.12), gar === 'puffer' ? topC : rib);
  if (G.collar === 'crew') put(torso, new THREE.TorusGeometry(0.066, 0.011, sg(6, 4), sg(22, 10)), rib, [0, 0.486, 0.004], [PI / 2 + 0.32, 0, 0], [1.12, 1.05, 1]);
  if (G.collar === 'shirt' || G.shirt || police) {   // Hemdkragen und Kragenecken
    const sc = G.collar === 'shirt' ? topC : shirtC;
    put(torso, ring(0.06, 0.061, CY + 0.012, 0.05, 0.034, 0.16, 0.004), sc);
    for (const s of [-1, 1]) put(torso, pillow(FS(1), [[s * 0.012, 0.452], [s * 0.046, 0.468], [s * 0.016, 0.494], [s * 0.05, 0.49]], G.collar === 'shirt' ? 0.008 : 0.01, 1, 1, 0.0), sc);}
  if (G.shirt || police) {   // Hemd im Ausschnitt, Krawatte
    const vy = police ? 0.405 : gar === 'coat' ? 0.3 : 0.2;
    put(torso, pillow(FS(1), [[-0.003, vy], [0.003, vy], [-0.062, 0.492], [0.062, 0.492]], 0.003, sg(6, 3), 4, -0.003), shirtC);
    if (tie) {put(torso, pillow(FS(1), [[-0.013, vy + 0.008], [0.013, vy + 0.008], [-0.008, 0.452], [0.008, 0.452]], 0.006, 1, 3), tieC);
      put(torso, pillow(FS(1), [[-0.01, 0.45], [0.01, 0.45], [-0.012, 0.47], [0.012, 0.47]], 0.0085, 1, 1), tieC);}}
  if (G.collar === 'lapel') for (const s of [-1, 1]) {const vy = gar === 'coat' ? 0.28 : 0.18;   // Revers
    put(torso, pillow(FS(1), [[s * 0.003, vy], [s * 0.07, vy + 0.07], [s * 0.05, 0.47], [s * 0.098, 0.44]], 0.006, sg(3, 2), 4), shade(topC, 0.93));
    put(torso, pillow(FS(1), [[s * 0.05, 0.47], [s * 0.098, 0.44], [s * 0.042, 0.49], [s * 0.086, 0.476]], 0.0075, 1, 1), shade(topC, 0.9));}
  if (G.collar === 'uniform') for (const s of [-1, 1]) put(torso, pillow(FS(1), [[s * 0.004, 0.405], [s * 0.048, 0.413], [s * 0.054, 0.48], [s * 0.096, 0.452]], 0.007, 1, 2), shade(topC, 0.9));   // Jackenkragen am Ausschnitt
  if (G.placket) put(torso, pillow(FS(1), [[-0.007, G.hem + 0.01], [0.007, G.hem + 0.01], [-0.007, 0.452], [0.007, 0.452]], 0.003, 1, 3), shade(topC, 0.95));
  if (G.collar === 'shirt' && det) for (let k = 0; k < 4; k++) {const b = TL.FN(0, 0.42 - k * 0.1, 1, 0.0055); putN(torso, new THREE.CylinderGeometry(0.0045, 0.0045, 0.002, 6).rotateX(PI / 2), shade(topC, 0.72), b.p, b.n);}
  if (G.zip) {const zy = police ? 0.405 : CY + 0.02; put(torso, pillow(FS(1), [[-0.0035, G.hem + 0.005], [0.0035, G.hem + 0.005], [-0.0035, zy], [0.0035, zy]], 0.0035, 1, 4), shade(topC, 0.62));
    if (det && !police && !scarf) {const b = TL.FN(0, CY - 0.008, 1, 0.009); putN(torso, box(0.008, 0.022, 0.004), '#a9adb3', b.p, b.n);}}
  if (G.buttons && det) for (const by of G.buttons) for (const bx of gar === 'coat' ? [-0.045, 0.045] : [0]) {const b = TL.FN(bx, by, 1, 0.008 + (gar === 'blazer' ? 0.003 : 0)); putN(torso, new THREE.CylinderGeometry(0.008, 0.008, 0.004, 8).rotateX(PI / 2), shade(topC, 0.55), b.p, b.n);}
  if (G.pockets === 'welt' && det) for (const s of [-1, 1]) put(torso, pillow(FS(1), [[s * 0.075, -0.07], [s * 0.088, -0.07], [s * 0.1, 0.03], [s * 0.113, 0.03]], 0.003, 1, 2), shade(topC, 0.7));
  if (G.pockets === 'flap' && det) for (const s of [-1, 1]) put(torso, pillow(FS(1), [[s * 0.05, -0.06], [s * 0.13, -0.06], [s * 0.05, -0.03], [s * 0.13, -0.03]], 0.004, 2, 1), shade(topC, 0.9));
  if (G.pockets === 'coat' && det) for (const s of [-1, 1]) put(torso, pillow(FS(1), [[s * 0.07, -0.26], [s * 0.15, -0.26], [s * 0.07, -0.225], [s * 0.15, -0.225]], 0.004, 2, 1), shade(topC, 0.88));
  if (G.pockets === 'kanga') put(torso, pillow(FS(1), [[-0.105, -0.085], [0.105, -0.085], [-0.07, 0.06], [0.07, 0.06]], 0.006, 4, 2), shade(topC, 0.95));
  if (gar === 'coat') put(torso, TL.band(-0.02, 0.025, 0.007, nuT), shade(topC, 0.9));   // Gürtel am Mantel
  if (G.collar === 'hood') {   // Kapuze: Wulst um den Nacken, flach auf dem Rücken, Kordeln vorn
    const A0 = 0.62, na = sg(16, 8), nb = sg(8, 5), tr = a => 0.02 * (0.55 + 0.45 * Math.sin((a - A0) / (TAU - 2 * A0) * PI));
    const cen = a => V3((0.085 + tr(a)) * Math.sin(a), 0.488 - 0.03 * (0.5 + 0.5 * Math.cos(a)), (0.087 + tr(a)) * Math.cos(a) - 0.006);
    put(torso, orient(grid(nb, na + 2, (i, j) => {const a = lerp(A0, TAU - A0, clamp(j - 1, 0, na) / na), c = cen(a); if (j === 0 || j === na + 2) return c;
      const b = i / nb * TAU, r = tr(a); return c.addScaledVector(V3(Math.sin(a), 0, Math.cos(a)), r * Math.cos(b)).add(V3(0, r * Math.sin(b), 0));}, {wrap: true, pole0: true, pole1: true}),
      v => cen(clamp(((Math.atan2(v.x, v.z) % TAU) + TAU) % TAU, A0, TAU - A0))), topC);
    put(torso, pillow(FS(-1), [[-0.035, 0.33], [0.035, 0.33], [-0.1, 0.47], [0.1, 0.47]], 0.012, 2, 3), shade(topC, 0.95));
    if (det) for (const s of [-1, 1]) {const a = TL.F(s * 0.03, 0.452, 1, 0.013), b = TL.F(s * 0.033, 0.35, 1, 0.009), L = a.distanceTo(b);
      putN(torso, new THREE.CylinderGeometry(0.0035, 0.0035, L, 5).rotateX(PI / 2), '#f1eee8', a.clone().add(b).multiplyScalar(0.5), b.clone().sub(a).normalize());}}
  if (scarf) {put(torso, new THREE.TorusGeometry(0.074, 0.022, sg(7, 4), sg(20, 10)), scarf, [0, 0.49, 0.0], [PI / 2 + 0.3, 0, 0], [1.12, 1.06, 1]);
    for (const [x0, x1, yb, off] of [[-0.035, 0.012, 0.24, 0.018], [0.0, 0.05, 0.3, 0.027]]) put(torso, pillow(FS(1), [[x0 - 0.006, yb], [x1 - 0.006, yb], [x0 + 0.012, 0.46], [x1 + 0.012, 0.46]], off, 1, 4, 0.0), shade(scarf, off > 0.02 ? 1 : 0.9));}

  // ---------- Bundespolizei ----------
  if (police) {const silver = '#e4e7eb', refl = '#bfc5cd', black = '#17181b', board = mix(topC, '#4a5a7a', 0.35);
    const text = (word, y0, unit, side, c) => {let w = (word.length - 1) * 0.75; for (const ch of word) w += GW[ch]; let x = -w / 2;
      for (const ch of word) {for (const st of GLYPH[ch]) {const q = Array.isArray(st[0]) ? st : [[st[0], st[1]], [st[2], st[1]], [st[0], st[3]], [st[2], st[3]]];
          put(torso, decal(FS(side), q.map(([a, b]) => [(x + a) * unit, y0 + b * unit]), 0.0028), c);}
        x += GW[ch] + 0.75;}};
    if (det) {text('POLIZEI', 0.297, 0.0068, 1, silver); text('POLIZEI', 0.296, 0.0112, -1, silver);}
    put(torso, TL.band(0.226, 0.247, 0.004, nuT), refl);   // Reflexstreifen um den Rumpf
    for (const s of [-1, 1]) {const S = (u, v, off) => TL.P(s * u, v, off);   // Schulterklappen mit Sternen
      put(torso, pillow(S, [[PI / 2 - 0.17, 0.428], [PI / 2 + 0.17, 0.428], [PI / 2 - 0.12, 0.49], [PI / 2 + 0.12, 0.49]], 0.0065, 2, 3), board);
      if (det) for (const y of [0.444, 0.465]) {const p = TL.P(s * PI / 2, y, 0.009); put(torso, ball(0.0055, 6, 4), silver, [p.x, p.y, p.z], [0, 0, 0], [1, 0.5, 1]);}}
    // Funkgerät auf der linken Brust, Lautsprechermikrofon an der Schulter, Spiralkabel
    const rp = TL.FN(0.118, 0.345, 1, 0.012); putN(torso, box(0.042, 0.07, 0.022), black, rp.p, rp.n);
    if (det) {put(torso, new THREE.CylinderGeometry(0.004, 0.004, 0.03, 6), '#222327', [rp.p.x + 0.012, rp.p.y + 0.045, rp.p.z]);
      const mp = TL.FN(0.105, 0.442, 1, 0.009); putN(torso, box(0.026, 0.034, 0.014), black, mp.p, mp.n);
      const c0 = rp.p.clone().add(V3(-0.01, 0.036, 0.004)), c2 = mp.p.clone().add(V3(0, -0.017, 0)), c1 = c0.clone().lerp(c2, 0.5).add(TL.FN(0.11, 0.39, 1).n.multiplyScalar(0.012));
      put(torso, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([c0, c1, c2]), 6, 0.0032, 4), '#202125');}
    // Einsatzgürtel mit Schnalle, Holster (rechte Hüfte), Magazin-, Handschuh- und Handschellentasche
    put(pelvis, PL.band(-0.042, -0.002, 0.013, sg(24, 10)), black);
    {const b = PL.FN(0, -0.022, 1, 0.016); putN(pelvis, box(0.04, 0.032, 0.008), '#aeb3ba', b.p, b.n);}
    const ha = -(PI / 2 + 0.25), hp = PL.P(ha, -0.06, 0.03), hn = PL.P(ha, -0.06, 0.04).sub(hp).normalize();
    putN(pelvis, box(0.058, 0.12, 0.032), black, hp, hn); const gp = PL.P(ha - 0.05, 0.02, 0.03);
    put(pelvis, box(0.026, 0.05, 0.03), '#26272b', [gp.x, gp.y, gp.z], [0, 0, 0.12]);
    if (det) for (const [a, y, dim] of [[PI / 2 - 0.75, -0.045, [0.034, 0.055, 0.02]], [-(PI / 2 + 1.05), -0.035, [0.048, 0.048, 0.026]], [PI / 2 + 0.6, -0.04, [0.04, 0.05, 0.022]]]) {
      const p = PL.P(a, y, 0.013 + dim[2] / 2), n = PL.P(a, y, 0.04).sub(PL.P(a, y, 0)).normalize(); putN(pelvis, box(...dim), '#1d1e22', p, n);}}

  // ---------- Kopf, Ohren, Haare, Mütze ----------
  {const nu = sg(22, 10), nv = sg(14, 7); put(head, grid(nu, nv, (i, j) => headPt(i / nu * TAU, PI * (1 - j / nv)), {wrap: true, pole0: true, pole1: true}), skinC);}
  const longH = hs === 'long', hst = {short: [0.33, 0.7, 0.085, 0.008, 0.008], long: [0.3, 0.76, 0, 0.011, 0.006], bun: [0.31, 0.72, 0.06, 0.006, 0.003], curly: [0.32, 0.7, 0.07, 0.02, 0.004], beanie: [0.33, 0.7, 0.085, 0.006, 0.0]}[hs];
  if (!longH) for (const s of [-1, 1]) put(head, ball(1, sg(8, 5), sg(6, 4)), skinC, [s * 0.077, -0.016, -0.008], [0, s * 0.35, 0], [0.012, 0.027, 0.019]);
  if (hst) {const [f, b, notch, t0, front] = hst, nu = sg(hs === 'curly' ? 34 : 26, 10), nv = sg(hs === 'curly' ? 12 : 9, 4), tc = capOn ? 0.004 : t0, fc = capOn ? 0 : front;
    put(head, grid(nu, nv + 1, (i, j) => {const ph = i / nu * TAU, th0 = hairline(ph, f * PI, b * PI, notch * PI); if (j === 0) return headPt(ph, th0, -0.002);
      const v = (j - 1) / nv, th = th0 * (1 - v), e = Math.min(1, (th0 - th) / 0.35); let t = tc * (0.3 + 0.7 * Math.sqrt(e)) + fc * Math.max(0, Math.cos(ph)) * e + (capOn ? 0 : 0.003 * e * (1 - th / th0));
      if (hs === 'curly') t += 0.007 * e * (0.5 + 0.5 * Math.sin(ph * 9 + 2 * Math.sin(th * 7)) * Math.sin(th * 15));
      return headPt(ph, th, t);}, {wrap: true, pole1: true}), hairC);}
  if (hs === 'bun') {const low = capOn, bp = low ? [0, -0.03, -0.122] : [0, 0.05, -0.125]; put(head, ball(low ? 0.034 : 0.04, sg(12, 6), sg(9, 5)), hairC, bp, [0, 0, 0], [1, 0.92, 0.95]);
    put(head, new THREE.TorusGeometry(low ? 0.026 : 0.03, 0.005, 4, sg(12, 6)), shade(hairC, 0.6), [bp[0], bp[1] + (low ? 0.012 : 0.016), bp[2] + 0.014], [low ? 0.9 : 0.5, 0, 0]);}
  if (longH) {   // lange Haare: Kappe am Kopf, der Fall hängt am Rumpf (kippt beim Hochschauen nicht in den Rücken)
    const yb0 = o.bag === 'backpack' ? 0.44 : 0.3, yb = u => yb0 + 0.05 * (2 * u - 1) ** 2, al = 0.5 * PI;
    const mid = (u, y) => {const a = PI + (u * 2 - 1) * al, tk = sm((y - 0.62) / 0.06), hp = V3(lerp(0.089, 0.074, tk) * Math.sin(a), y, 0.004 + lerp(0.112, 0.092, tk) * Math.cos(a));
      const W = lerp(0.085, 0.1, clamp((0.47 - y) / 0.16, 0, 1)), bp = TL.F(-(u * 2 - 1) * W, Math.min(y, 0.49), -1, 0.006); bp.y = y; return bp.lerp(hp, sm((y - 0.47) / 0.1));};
    const thick = (u, v) => {const y = lerp(yb(u), 0.68, v); return (0.004 + 0.013 * Math.sin(u * PI) ** 0.6) * (0.3 + 0.7 * sm((y - yb(u)) / 0.06)) * (1 - 0.6 * sm((y - 0.62) / 0.06));};
    put(torso, slab((u, v) => {const y = lerp(yb(u), 0.68, v), p = mid(u, y), n = p.clone().sub(V3(0, y, y > 0.5 ? 0.005 : -0.02)).setY(0).normalize(); return {p: p.addScaledVector(n, thick(u, v) / 2), n};},
      sg(18, 8), sg(12, 6), thick), hairC);}
  if (hs === 'beanie') {const nu = sg(24, 10), nv = sg(7, 4);
    put(head, grid(nu, nv + 2, (i, j) => {const ph = i / nu * TAU, th0 = hairline(ph, 0.4 * PI, 0.62 * PI, 0.05 * PI); if (j === 0) return headPt(ph, th0, 0.004);
      const v = (j - 1) / (nv + 1), th = th0 * (1 - v), fold = th0 - th < 0.11 * PI ? 0.021 : 0.015; return headPt(ph, th, fold + 0.006 * (1 - th / th0));}, {wrap: true, pole1: true}), beanieC);
    if (pompom) put(head, ball(0.026, sg(10, 6), sg(8, 5)), shade(beanieC, 1.15), [0, HB + 0.03, -0.01]);}
  if (capOn) {   // Schirmmütze: dunkelblauer Deckel, silbergraues Band, schwarzer Schirm, Mützenabzeichen; leicht nach vorn geneigt
    const CM = new THREE.Matrix4().makeRotationX(0.07).setPosition(0, 0.004, -0.002), nu = sg(26, 12), navy = '#1b2438';
    const bandR = (a, k) => V3(0.0895 * k * Math.sin(a), 0, 0.1085 * k * Math.cos(a) - 0.002);
    const CR = [[0.074, 0.985], [0.084, 1.06], [0.102, 1.17], [0.118, 1.235], [0.128, 1.245], [0.136, 1.2], [0.141, 1.0], [0.144, 0.6]];
    const crown = (a, row) => {const [y, k] = CR[row], p = bandR(a, k); p.y = y + (row >= 2 ? 0.013 * Math.max(0, Math.cos(a)) ** 2 : 0); return p;};
    const gBand = grid(nu, 3, (i, j) => {const [y, k] = [[0.028, 0.97], [0.03, 1.0], [0.074, 1.0], [0.076, 0.985]][j], p = bandR(i / nu * TAU, k); p.y = y; return p;}, {wrap: true});
    const gCrown = grid(nu, CR.length, (i, j) => j === CR.length ? V3(0, 0.146, -0.002) : crown(i / nu * TAU, j), {wrap: true, pole1: true});
    const gVis = slab((u, v) => {const a = (u - 0.5) * 1.85, L = 0.056 * Math.cos(a * 0.9) ** 0.8, dir = V3(Math.sin(a), 0, Math.cos(a)), p = bandR(a, 1).addScaledVector(dir, v * L);
      p.y = 0.031 - v * L * 0.3 - 0.008 * ((u - 0.5) * 2) ** 2 * v; return {p, n: V3(0, 1, 0).addScaledVector(dir, 0.3).normalize()};}, sg(10, 5), 3, 0.0045);
    for (const [geo, c] of [[gBand, '#8f98a4'], [gCrown, navy], [gVis, '#141518']]) put(head, geo.applyMatrix4(CM), c);
    const bp = crown(0, 2).applyMatrix4(CM), bn = V3(0, 0.25, 1).normalize();
    putN(head, new THREE.CylinderGeometry(0.012, 0.012, 0.004, 10).rotateX(PI / 2), '#c7ccd3', bp.clone().addScaledVector(bn, 0.002), bn);
    if (det) putN(head, ball(0.005, 6, 4), '#c9a54a', bp.clone().addScaledVector(bn, 0.0045), bn);}

  // ---------- Beine, Schuhe ----------
  for (const s of [-1, 1]) {const k = s < 0 ? 'L' : 'R';
    const hip = grp(pelvis, s * 0.09, -0.02, 0), knee = grp(hip, 0, -0.45, 0), ank = grp(knee, 0, -0.44, 0);
    {// Oberschenkel: oben der halbe Beckenquerschnitt (innen flach an der Mittelebene, hinten Gesäß), nach unten weich in den runden Schenkel übergehend
      const yc = YC + 0.02, thR = y => y >= -0.06 ? 0.079 : y >= -0.2 ? lerp(0.079, 0.072, (-0.06 - y) / 0.14) : y >= -0.36 ? lerp(0.072, 0.063, (-0.2 - y) / 0.16) : lerp(0.063, 0.057, (-0.36 - y) / 0.09);
      const half = (dx, dz, yh) => {const [w, df, db, n] = PL.R(Math.max(yh - 0.02, YC)); let a = 0, b = 0.25;
        for (let it = 0; it < 22; it++) {const m = (a + b) / 2, xp = s * 0.09 + m * dx, z = m * dz; if (xp * s >= 0 && Math.abs(xp / w) ** n + Math.abs(z / (z > 0 ? df : db)) ** n < 1) a = m; else b = m;}
        return a - 0.0006 - 0.006 * sm((yh - yc) / 0.03);};
      const rows = (LOD >= 0.75 ? [0.03, 0, -0.04, -0.06, -0.08, -0.1, -0.12, -0.15, -0.2, -0.3, -0.447] : [0.03, -0.01, -0.05, -0.09, -0.14, -0.25, -0.447]).map(y => [y, 0]);
      for (let i = 0; i <= 2; i++) {const b = i / 2 * PI / 2; rows.push([-0.45 - 0.055 * Math.sin(b), i === 2 ? -1 : 0.055 * Math.cos(b)]);}   // Kappe etwas kleiner: steckt immer im Knie
      rows.reverse(); const nth = sg(14, 8);
      const tg = grid(nth, rows.length, (i, j) => {if (j === rows.length) return V3(0, 0.03, 0); const [y, rc] = rows[j]; if (rc < 0) return V3(0, y, 0);
        const th = i / nth * TAU, dx = Math.sin(th), dz = Math.cos(th); if (y <= -0.45) return V3(rc * dx, y, rc * dz);
        const b = sm((yc - y) / 0.11), t = b >= 1 ? thR(y) : lerp(half(dx, dz, y), thR(y), b); return V3(t * dx, y, t * dz);}, {wrap: true, pole0: true, pole1: true});
      put(hip, tg, pantsC);}
    const hemR = shoeT === 'boot' ? 0.056 : 0.051;
    put(knee, lathe([...capsule(0.0575, [[0, 0.0575], [-0.1, 0.056], [-0.2, 0.051], [-0.32, 0.047], [-0.4, hemR - 0.002], [-0.416, hemR]], 0, 3), [hemR - 0.006, -0.421], [0, -0.414]], sg(14, 8)), pantsC);
    if (det && turnUp) put(knee, lathe([[hemR - 0.003, -0.378], [hemR + 0.003, -0.38], [hemR + 0.004, -0.414], [hemR - 0.002, -0.418]], sg(14, 8)), shade(pantsC, 0.92));   // umgeschlagener Saum
    // Schuh: Schaft und Sohle (bei Turnschuhen hell, beim Lederschuh mit Absatz), Spitze nach +z
    const L0 = -0.085, LL = 0.27, boot = shoeT === 'boot', soleH = shoeT === 'sneaker' ? 0.022 : boot ? 0.02 : 0.013, yS = -0.044, ty = yS + soleH - 0.003;
    const W = t => 0.03 + 0.009 * sm(t / 0.4) + 0.006 * sm((t - 0.4) / 0.3) - 0.017 * sm((t - 0.78) / 0.22), env = (t, p) => Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * t - 1), p)), 0.5);
    const H = t => (boot ? 0.115 : 0.07) * (1 - sm((t - 0.2) / 0.3)) + 0.055 * sm((t - 0.2) / 0.3) * (1 - sm((t - 0.45) / 0.3)) + 0.033 * sm((t - 0.45) / 0.3);
    const nu = sg(12, 8), nv = sg(10, 6);
    put(ank, grid(nu, nv, (i, j) => {const t = j / nv, a = i / nu * TAU, e = env(t, 6), w = W(t) * 0.97 * e, h = Math.max(0.004, H(t)) * e, sn = Math.sin(a);
      return V3(w * ss(Math.cos(a), 0.8), ty + h * (sn >= 0 ? sn : 0.15 * sn), L0 + LL * t);}, {wrap: true, pole0: true, pole1: true}), shoeC);
    const toe = t => 0.008 * sm((t - 0.82) / 0.18), sh = t => shoeT === 'leather' ? soleH + 0.012 * (1 - sm((t - 0.24) / 0.04)) : soleH;
    put(ank, grid(nu, nv, (i, j) => {const t = j / nv, a = i / nu * TAU, e = env(t, 10), w = (W(t) + 0.004) * e, hh = sh(t) / 2;
      return V3(w * ss(Math.cos(a), 0.45), yS + hh + toe(t) + hh * ss(Math.sin(a), 0.3), L0 - 0.004 + (LL + 0.008) * t);}, {wrap: true, pole0: true, pole1: true}),
      shoeT === 'sneaker' ? '#f4f2ed' : shoeT === 'leather' ? '#1b1714' : '#121214');
    if (det && shoeT === 'sneaker') for (const t of [0.42, 0.5, 0.58]) put(ank, box(0.034, 0.004, 0.007), shoeC.r + shoeC.g + shoeC.b > 2.2 ? '#c9c4ba' : '#f4f2ed', [0, ty + H(t) + 0.0015, L0 + LL * t], [-0.55, 0, 0]);
    J['hip' + k] = hip; J['knee' + k] = knee; J['ank' + k] = ank;}

  // ---------- Arme, Hände ----------
  const sl = G.off * 0.45 + (G.quilt ? 0.006 : 0), qa = qOn ? y => 0.0045 * (0.5 - 0.5 * Math.cos(TAU * y / 0.07)) : () => 0;
  const UA = [[0, 0.05], [-0.06, 0.049], [-0.16, 0.045], [-0.3, 0.041]];
  const uaR = y => {for (let i = 0; i < UA.length - 1; i++) if (y >= UA[i + 1][0]) return lerp(UA[i][1], UA[i + 1][1], (y - UA[i][0]) / (UA[i + 1][0] - UA[i][0])) + sl; return 0.041 + sl;};
  const fr = sl, cuffY = -0.205, FA = [[0, 0.041], [-0.07, 0.04], [-0.14, 0.036], [cuffY + 0.01, 0.034]], faR = y => {for (let i = 0; i < FA.length - 1; i++) if (y >= FA[i + 1][0]) return lerp(FA[i][1], FA[i + 1][1], (y - FA[i][0]) / (FA[i + 1][0] - FA[i][0])) + fr; return 0.034 + fr;};
  const samp = (f, y0, y1, n) => Array.from({length: n + 1}, (_, i) => {const y = lerp(y0, y1, i / n); return [y, f(y)];});
  for (const s of [-1, 1]) {const k = s < 0 ? 'L' : 'R';
    const sh = grp(torso, s * 0.19, 0.385, 0), el = grp(sh, 0, -0.3, 0), hand = grp(el, 0, -0.27, 0);
    put(sh, lathe(capsule(0.05 + sl, samp(y => uaR(y) + qa(y), 0, -0.3, qOn ? 12 : 4), 0.0395 + sl, 4), sg(12, 6)), topC);
    put(el, lathe([...capsule(0.0415 + fr, samp(y => faR(y) + qa(y + 0.03), 0, cuffY + 0.01, qOn ? 9 : 3), 0, 4), [0.036 + fr, cuffY - 0.006], [0.03, cuffY - 0.011], [0.0255, cuffY - 0.006], [0, cuffY + 0.01]], sg(12, 6)), topC);
    if (G.cuff) put(el, lathe([[0.03 + fr, cuffY + 0.032], [0.037 + fr, cuffY + 0.03], [0.038 + fr, cuffY - 0.008], [0.03, cuffY - 0.012]], sg(12, 6)), rib);
    if (G.shirt) put(el, lathe([[0.027, cuffY - 0.004], [0.031, cuffY - 0.006], [0.031, cuffY - 0.02], [0.025, cuffY - 0.022]], sg(10, 6)), shirtC);
    put(el, new THREE.CylinderGeometry(0.0235, 0.0225, 0.085, sg(10, 6), 1, true), skinC, [0, -0.232, 0]);   // Handgelenk
    if (police) {put(sh, lathe([[uaR(-0.128) - 0.002, -0.128], [uaR(-0.128) + 0.004, -0.13], [uaR(-0.152) + 0.004, -0.152], [uaR(-0.152) - 0.002, -0.154]], sg(12, 6)), '#bfc5cd');   // Reflexstreifen
      if (s > 0) {const S = (u, v, off) => {const a = PI / 2 + (u - 0.5) * 1.0, r = uaR(v) + off; return V3(r * Math.sin(a), v, r * Math.cos(a));};   // Ärmelabzeichen am linken Oberarm
        put(sh, pillow(S, [[0.3, -0.112], [0.7, -0.112], [0, -0.05], [1, -0.05]], 0.004, 2, 2), '#c9ced6');
        if (det) put(sh, pillow(S, [[0.36, -0.104], [0.64, -0.104], [0.12, -0.057], [0.88, -0.057]], 0.006, 2, 2), '#23345c');}}
    // Hand: Fäustling mit Daumen (Handfläche nach innen, Daumen nach vorn, Finger leicht gekrümmt)
    const sec = [[-0.104, 0, 0], [-0.099, 0.008, 0.017], [-0.088, 0.013, 0.029], [-0.065, 0.0155, 0.035], [-0.035, 0.0175, 0.036], [-0.01, 0.016, 0.028], [0.006, 0.012, 0.02]], nh = sg(12, 6);
    put(hand, grid(nh, sec.length - 1, (i, j) => {const [y, hx, hz] = sec[j], a = i / nh * TAU, curl = y < -0.05 ? -s * 0.011 * ((-y - 0.05) / 0.054) ** 2 : 0;
      return V3(curl + hx * Math.sin(a), y, hz * Math.cos(a) + (y < -0.06 ? -0.003 : 0));}, {wrap: true, pole0: true}), skinC);
    put(hand, lathe(capsule(0.0105, [[0, 0.0105], [-0.034, 0.0088]], 0.0088, 3), sg(8, 5)), skinC, [-s * 0.004, -0.016, 0.022], [-0.5, 0, -s * 0.32]);
    J['sh' + k] = sh; J['el' + k] = el; J['hand' + k] = hand;}

  // ---------- Gepäck ----------
  let bag = null;
  if (o.bag === 'roller') {bag = grp(g, 0.32, 0, 0); const dk = '#1a1b1e';
    put(bag, rbox(0.21, 0.5, 0.36, 0.035, 2), bagC, [0, 0.335, 0]);
    if (det) for (const sx of [-1, 1]) for (const z of [-0.095, 0, 0.095]) put(bag, box(0.008, 0.43, 0.026), shade(bagC, 1.07), [sx * 0.105, 0.335, z]);   // Rillen der Schale
    {const sp = new THREE.Shape(), w = 0.183, h = 0.253, r = 0.038; sp.moveTo(-w + r, -h); sp.lineTo(w - r, -h); sp.quadraticCurveTo(w, -h, w, -h + r); sp.lineTo(w, h - r); sp.quadraticCurveTo(w, h, w - r, h);
      sp.lineTo(-w + r, h); sp.quadraticCurveTo(-w, h, -w, h - r); sp.lineTo(-w, -h + r); sp.quadraticCurveTo(-w, -h, -w + r, -h);
      put(bag, new THREE.ExtrudeGeometry(sp, {depth: 0.012, bevelEnabled: false, curveSegments: 3}), dk, [-0.006, 0.335, 0], [0, PI / 2, 0]);}   // Reißverschlussnaht ringsum
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {put(bag, box(0.034, 0.03, 0.036), dk, [sx * 0.068, 0.072, sz * 0.14]); put(bag, new THREE.CylinderGeometry(0.024, 0.024, 0.018, sg(10, 6)), '#2a2b2f', [sx * 0.068, 0.028, sz * 0.14], [0, 0, PI / 2]);}
    put(bag, box(0.05, 0.012, 0.15), dk, [0, 0.589, 0]);
    for (const z of [-0.05, 0.05]) {put(bag, new THREE.CylinderGeometry(0.0085, 0.0085, 0.1, 6), '#9a9ea6', [0, 0.64, z]); put(bag, new THREE.CylinderGeometry(0.0065, 0.0065, 0.1, 6), '#b9bcc2', [0, 0.735, z]);}
    put(bag, box(0.032, 0.026, 0.14), dk, [0, 0.775, 0]);   // Griff (die Hand greift ihn in der Pose 'hold')
    put(bag, box(0.09, 0.02, 0.022), dk, [0, 0.5, 0.183]);}   // Tragegriff an der Schmalseite
  if (o.bag === 'backpack') {const dk = shade(bagC, 0.7); let zb = 0; for (let y = 0.02; y <= 0.43; y += 0.03) zb = Math.min(zb, TL.F(0, y, -1, 0.004).z);
    put(torso, rbox(0.28, 0.4, 0.13, 0.045, 2), bagC, [0, 0.225, zb - 0.065]);
    put(torso, rbox(0.2, 0.17, 0.045, 0.02, 1), shade(bagC, 0.92), [0, 0.135, zb - 0.135]);   // Fronttasche
    if (det) {put(torso, box(0.004, 0.36, 0.012), dk, [0, 0.235, zb - 0.131]); put(torso, new THREE.TorusGeometry(0.02, 0.005, 4, 8, PI), dk, [0, 0.425, zb - 0.06], [0, PI / 2, 0]);}
    for (const s of [-1, 1]) {const x = s * 0.1, pts = [{p: V3(x, 0.4, zb - 0.02), n: V3(0, 0, -1)}, TL.FN(x, 0.462, -1, 0.004), TL.FN(s * 0.098, 0.493, 1, 0.006), TL.FN(s * 0.104, 0.455, 1, 0.004), TL.FN(s * 0.114, 0.38, 1, 0.004), TL.FN(s * 0.124, 0.3, 1, 0.004)];
      put(torso, strap(pts, 0.042, 0.008), dk); if (det) {const q = TL.FN(s * 0.124, 0.31, 1, 0.012); putN(torso, box(0.044, 0.014, 0.006), '#1a1b1e', q.p, q.n);}}}

  // je Gelenkgruppe ein Mesh
  LIVE = LIVE || bakedMat();
  for (const [gr, list] of parts) {const m = new THREE.Mesh(mergeGeometries(list, false), LIVE); m.castShadow = true; m.receiveShadow = true; gr.add(m);}
  const h = {g: root, inner: g, J, bag, o: {...o, uniform: police}, garment: gar};
  h.pose = (name, ph = 0) => pose(h, name, ph); h.pose(o.pose || 'stand', o.phase || 0);
  return h;}

// Posen: stand (leicht entspannt; Polizei mit etwas abgestellten Armen wegen des Gürtels), hold (rechte Hand am Kofferbügel), look (schaut hoch), walk (Gehzyklus, ph in Radiant), sit
export function pose(h, name, ph = 0) {const J = h.J, pol = h.o && h.o.uniform;
  const set = (o, x = 0, y = 0, z = 0) => o.rotation.set(x, y, z);
  J.pelvis.position.y = 0.95; set(J.pelvis); set(J.torso); set(J.head); set(J.handL); set(J.handR);
  if (name === 'walk') {const s = Math.sin(ph), c = Math.cos(ph);
    set(J.hipL, -0.42 * s); set(J.hipR, 0.42 * s);
    set(J.kneeL, 0.08 + 0.62 * Math.max(0, Math.sin(ph - 1.1))); set(J.kneeR, 0.08 + 0.62 * Math.max(0, Math.sin(ph + PI - 1.1)));
    set(J.ankL, 0.25 * Math.max(0, -s) - 0.1 * Math.max(0, s)); set(J.ankR, 0.25 * Math.max(0, s) - 0.1 * Math.max(0, -s));
    set(J.shL, 0.32 * s, 0, -0.05); set(J.shR, -0.32 * s, 0, 0.05); set(J.elL, -0.25 - 0.15 * Math.max(0, s)); set(J.elR, -0.25 - 0.15 * Math.max(0, -s));
    J.pelvis.position.y = 0.95 - 0.012 + 0.012 * Math.abs(c); J.pelvis.rotation.y = 0.06 * s; J.torso.rotation.y = -0.1 * s;
    if (h.bag) {set(J.shR, 0.0, 0, 0.215); set(J.elR, -0.04);}}
  else if (name === 'sit') {set(J.hipL, -PI / 2 + 0.05, 0, 0.05); set(J.hipR, -PI / 2 + 0.05, 0, -0.05); set(J.kneeL, PI / 2 - 0.05); set(J.kneeR, PI / 2 - 0.05); set(J.ankL); set(J.ankR);
    set(J.shL, -0.35, 0, 0.1); set(J.shR, -0.35, 0, -0.1); set(J.elL, -0.9); set(J.elR, -0.9); J.pelvis.position.y = 0.5;}
  else {   // stand / hold / look
    set(J.hipL, 0, 0, 0.03); set(J.hipR, 0, 0, -0.03); set(J.kneeL, 0.02); set(J.kneeR, 0.02); set(J.ankL); set(J.ankR);
    const out = pol ? 0.12 : 0.055; set(J.shL, 0.04, 0, -out); set(J.shR, 0.04, 0, out); set(J.elL, pol ? -0.2 : -0.12); set(J.elR, pol ? -0.2 : -0.12);
    if (name === 'hold' && h.bag) {set(J.shR, 0.0, 0, 0.215); set(J.elR, -0.04);}
    if (name === 'look') {set(J.head, -0.28); set(J.torso, -0.03);}   // schaut zur Tafel hoch
    J.pelvis.rotation.y = 0.04 * Math.sin(ph); J.torso.rotation.y = -0.03 * Math.sin(ph);}}

// Statische Figur zu einer einzigen Geometrie mit Vertex-Farben zusammenfassen (Weltlage relativ zur Figur)
export function bake(h) {h.g.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(h.g.matrixWorld).invert(), geos = [];
  h.g.traverse(m => {if (!m.isMesh) return; const gg = m.geometry.clone(); if (!gg.index) gg.setIndex([...Array(gg.attributes.position.count).keys()]);
    for (const k of Object.keys(gg.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'color') gg.deleteAttribute(k);
    if (!gg.attributes.color) {const c = m.material.color, n = gg.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) {a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b;} gg.setAttribute('color', new THREE.BufferAttribute(a, 3));}
    gg.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld)); geos.push(gg);});
  return mergeGeometries(geos, false);}
// Für kleine Bewegungen ohne viele Netze: Kopf und (auf Wunsch) Rumpf samt Armen getrennt zusammenfassen, z zeigt nach oben. → {rest, rumpf, kopf, hals, taille} (Drehpunkte in derselben Lage)
export function teile(h, trenne = ['kopf']) {h.g.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(h.g.matrixWorld).invert(), T = {rest: [], rumpf: [], kopf: []}, auf = o => new THREE.Vector3().setFromMatrixPosition(o.matrixWorld).applyMatrix4(inv).applyMatrix4(new THREE.Matrix4().makeRotationX(PI / 2));
  h.g.traverse(m => {if (!m.isMesh) return; let k = 'rest'; for (let o = m; o; o = o.parent) {if (o === h.J.head && trenne.includes('kopf')) {k = 'kopf'; break;} if (o === h.J.torso && trenne.includes('rumpf')) {k = 'rumpf'; break;}} T[k].push(m.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld)).rotateX(PI / 2));});
  const r = {hals: auf(h.J.head), taille: auf(h.J.torso)}; for (const [k, l] of Object.entries(T)) if (l.length) r[k] = mergeGeometries(l, false); return r;}
export const bakedMat = () => new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.78, metalness: 0});
