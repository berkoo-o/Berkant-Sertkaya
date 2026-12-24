// Geometrien der Klötze. 'box' und 'zyl' sind Einheitsformen: Ecke/Rand als ±1 in position, die echte Größe samt gleichmäßig runder Kante setzt der Shader aus aMass (halbe Maße + Kantenradius).
// Alle anderen Formen entstehen in echter Größe mit gefaster Kante. Läuft in Node (für die Stoßhüllen) und im Browser.
import * as THREE from 'three';
import {mergeVertices, toCreasedNormals} from 'three/addons/utils/BufferGeometryUtils.js';
const geo = (P, N) => {const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); return g;};
export function einheitsbox() {   // 6 Flächen, 12 Kanten, 8 Ecken = 44 Dreiecke; Normalen laufen über die Kanten weich
  const P = [], N = [], put = (c, n) => {P.push(...c); N.push(...n);}, ax = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  const tri = (a, b, c) => {const m = [0, 1, 2].map(i => a[1][i] + b[1][i] + c[1][i] + 0.01 * (a[0][i] + b[0][i] + c[0][i])), pos = v => [0, 1, 2].map(i => v[0][i] * 0.9 + v[1][i] * 0.1), A = pos(a), B = pos(b), C = pos(c), u = [0, 1, 2].map(i => B[i] - A[i]), w = [0, 1, 2].map(i => C[i] - A[i]),
    k = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; const f = k[0] * m[0] + k[1] * m[1] + k[2] * m[2] < 0; for (const v of f ? [a, c, b] : [a, b, c]) put(v[0], v[1]);};
  for (let a = 0; a < 3; a++) for (const s of [-1, 1]) {const n = ax[a].map(v => v * s), u = (a + 1) % 3, w = (a + 2) % 3, c = (i, j) => {const q = [0, 0, 0]; q[a] = s; q[u] = i; q[w] = j; return [q, n];}; tri(c(-1, -1), c(1, -1), c(1, 1)); tri(c(-1, -1), c(1, 1), c(-1, 1));}
  for (let a = 0; a < 3; a++) {const u = (a + 1) % 3, w = (a + 2) % 3; for (const i of [-1, 1]) for (const j of [-1, 1]) {const nu = [0, 0, 0], nw = [0, 0, 0]; nu[u] = i; nw[w] = j; const c = (z, n) => {const q = [0, 0, 0]; q[a] = z; q[u] = i; q[w] = j; return [q, n];}; tri(c(-1, nu), c(1, nu), c(1, nw)); tri(c(-1, nu), c(1, nw), c(-1, nw));}}
  for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) tri([[x, y, z], [x, 0, 0]], [[x, y, z], [0, y, 0]], [[x, y, z], [0, 0, z]]);
  return mergeVertices(geo(P, N));}
export function einheitszyl(n = 28) {const P = [], N = [], v = (c, q) => {P.push(...c); N.push(...q);}, r = i => {const a = i / n * 2 * Math.PI; return [Math.cos(a), Math.sin(a)];};
  for (let i = 0; i < n; i++) {const [a, b] = r(i), [c, d] = r(i + 1), A = [a, b, 0], C = [c, d, 0];
    v([a, b, -1], A); v([c, d, -1], C); v([c, d, 1], C); v([a, b, -1], A); v([c, d, 1], C); v([a, b, 1], A);
    for (const z of [-1, 1]) {const Z = [0, 0, z]; const q = [[[a, b, z], A], [[c, d, z], C], [[c, d, z], Z], [[a, b, z], A], [[c, d, z], Z], [[a, b, z], Z]], m = [[[a, b, z], Z], [[c, d, z], Z], [[0, 0, z], Z]];
      for (const l of [q, m]) {if (z < 0) l.reverse(); for (const [p, k] of l) v(p, k);}}}
  return mergeVertices(geo(P, N));}
const zieh = (sh, l, r, seg = 10) => {const g = new THREE.ExtrudeGeometry(sh, {depth: l - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelOffset: -r, bevelSegments: 2, curveSegments: seg}); g.translate(0, 0, -(l - 2 * r) / 2); return g;};
const zeichne = pts => {const s = new THREE.Shape(); pts.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); s.closePath(); return s;};
export function echte(form, [b, t, h], r = 0.035) {let g;
  r = Math.min(r, b / 6, t / 6, h / 6);
  if (form === 'prisma') {g = zieh(zeichne([[-t / 2, -h / 2], [t / 2, -h / 2], [0, h / 2]]), b, r); g.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)));}
  else if (form === 'keil') {g = zieh(zeichne([[-t / 2, -h / 2], [t / 2, -h / 2], [t / 2, h / 2]]), b, r); g.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)));}
  else if (form === 'halb') {const s = new THREE.Shape(); s.moveTo(-t / 2, -h / 2); s.lineTo(t / 2, -h / 2); s.absellipse(0, -h / 2, t / 2, h, 0, Math.PI, false); s.closePath(); g = zieh(s, b, r, 16); g.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)));}
  else if (form === 'bogen') {const w = Math.min(b * 0.32, h * 0.72), s = new THREE.Shape(); s.moveTo(-b / 2, -h / 2); s.lineTo(-w, -h / 2); s.absarc(0, -h / 2, w, Math.PI, 0, true); s.lineTo(b / 2, -h / 2); s.lineTo(b / 2, h / 2); s.lineTo(-b / 2, h / 2); s.closePath(); g = zieh(s, t, r, 14); g.rotateX(Math.PI / 2);}
  else if (form === 'kugel') {g = new THREE.SphereGeometry(0.5, 24, 16); g.rotateX(Math.PI / 2); g.scale(b, t, h); return g;}
  else if (form === 'kegel') {g = new THREE.ConeGeometry(0.5, 1, 28); g.rotateX(Math.PI / 2); g.scale(b, t, h); return g;}
  else if (form === 'pyramide') {g = new THREE.ConeGeometry(Math.SQRT1_2, 1, 4); g.rotateY(Math.PI / 4); g.rotateX(Math.PI / 2); g.scale(b, t, h); return toCreasedNormals(g, 0.3);}
  else throw new Error('unbekannte Form ' + form);
  return toCreasedNormals(g, 0.6);}
// Stoßkörper einer Form: Liste aus {art: 'quader'|'zylinder'|'kugel'|'huelle', …} in Formkoordinaten (Mitte = 0)
export function stoss(form, [b, t, h]) {const e = 0.004;      // ein Hauch kleiner, damit sich gestapelte Klötze nicht schon zu Beginn wegdrücken
  const q = (b, t, h, x = 0, y = 0, z = 0) => ({art: 'quader', h: [b / 2 - e, t / 2 - e, h / 2 - e / 2], p: [x, y, z]});
  if (form === 'box') return [q(b, t, h)]; if (form === 'zyl') return [{art: 'zylinder', r: Math.min(b, t) / 2 - e, h: h / 2 - e / 2}]; if (form === 'kugel') return [{art: 'kugel', r: Math.min(b, t, h) / 2}];
  if (form === 'bogen') {const w = Math.min(b * 0.32, h * 0.72), f = b / 2 - w, o = h - w; return [q(f, t, h, -b / 2 + f / 2), q(f, t, h, b / 2 - f / 2), q(b, t, o, 0, 0, h / 2 - o / 2)];}
  const P = form === 'prisma' ? [-1, 1].flatMap(x => [[x * b / 2, -t / 2, -h / 2], [x * b / 2, t / 2, -h / 2], [x * b / 2, 0, h / 2]]) : form === 'keil' ? [-1, 1].flatMap(x => [[x * b / 2, -t / 2, -h / 2], [x * b / 2, t / 2, -h / 2], [x * b / 2, t / 2, h / 2]])
    : form === 'halb' ? [-1, 1].flatMap(x => Array.from({length: 9}, (_, i) => [x * b / 2, Math.cos(i / 8 * Math.PI) * t / 2, -h / 2 + Math.sin(i / 8 * Math.PI) * h])) : [[0, 0, h / 2], ...Array.from({length: form === 'pyramide' ? 4 : 12}, (_, i) => {const a = form === 'pyramide' ? Math.PI / 4 + i * Math.PI / 2 : i / 12 * 2 * Math.PI, k = form === 'pyramide' ? Math.SQRT1_2 : 0.5; return [Math.cos(a) * b * k, Math.sin(a) * t * k, -h / 2];})];
  return [{art: 'huelle', P: P.map(p => p.map(v => v * 0.996))}];}
