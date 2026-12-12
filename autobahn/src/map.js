// Karten-Baukasten für die Autobahn-Stiltests 5–9 (12.12.2026): weitere Autobahnen (zweistellig), Flüsse, Seen, Höhenrelief und eine gedruckte Atlaskarte.
// Alle Strecken stark vereinfacht über Länge/Breite der Städte („Modell vereinfacht“).
import {THREE, R, ll, ROUTES, RIVERS, CITIES, smoothLine, inPoly, shieldDraw, T} from './common.js';

export const ROUTES2 = {
  10: Array.from({length: 25}, (_, i) => {const a = i / 24 * Math.PI * 2; return [13.4 + Math.cos(a) * 0.52, 52.5 + Math.sin(a) * 0.29];}),
  11: [[13.55, 52.78], [13.7, 53.0], [13.86, 53.3], [14.15, 53.4], [14.4, 53.38]],
  12: [[13.85, 52.36], [14.1, 52.35], [14.55, 52.33]],
  13: [[13.55, 52.22], [13.75, 52.05], [13.95, 51.87], [13.9, 51.5], [13.75, 51.12]],
  14: [[11.45, 53.95], [11.42, 53.6], [11.65, 53.0], [11.75, 52.6], [11.63, 52.13], [11.85, 51.75], [11.97, 51.48], [12.37, 51.34], [12.9, 51.15], [13.3, 51.08]],
  15: [[13.95, 51.87], [14.33, 51.76], [14.72, 51.62]],
  17: [[13.74, 51.05], [13.85, 50.9], [13.95, 50.8]],
  20: [[10.3, 53.94], [10.69, 53.87], [11.47, 53.9], [12.1, 54.09], [12.6, 54.0], [13.26, 53.56], [13.98, 53.48], [13.86, 53.3]],
  21: [[10.13, 54.3], [10.2, 54.1], [10.3, 53.94]],
  23: [[9.95, 53.6], [9.7, 53.75], [9.5, 53.92], [9.1, 54.2]],
  24: [[10.15, 53.55], [10.6, 53.45], [11.3, 53.4], [12.0, 53.15], [12.6, 52.85], [13.0, 52.75]],
  27: [[8.6, 53.55], [8.7, 53.3], [8.8, 53.08], [9.3, 52.95], [9.6, 52.86]],
  28: [[7.45, 53.23], [7.85, 53.2], [8.2, 53.14], [8.6, 53.07]],
  29: [[8.1, 53.53], [8.2, 53.14], [8.15, 52.8], [8.05, 52.45], [8.05, 52.28]],
  30: [[7.05, 52.27], [7.44, 52.28], [8.05, 52.28], [8.5, 52.22], [8.8, 52.2]],
  31: [[7.2, 53.37], [7.3, 52.95], [7.3, 52.7], [7.2, 52.3], [7.05, 51.95], [6.95, 51.52]],
  33: [[8.05, 52.28], [8.53, 52.02], [8.75, 51.72], [8.7, 51.52]],
  38: [[9.93, 51.53], [10.4, 51.48], [10.8, 51.5], [11.3, 51.47], [11.97, 51.4], [12.3, 51.3]],
  39: [[10.78, 52.42], [10.52, 52.27], [10.35, 52.1], [10.1, 51.98]],
  40: [[6.15, 51.37], [6.76, 51.43], [7.01, 51.45], [7.47, 51.52]],
  44: [[6.08, 50.78], [6.5, 51.1], [6.8, 51.3], [7.6, 51.53], [8.1, 51.57], [8.7, 51.52], [9.2, 51.45], [9.5, 51.31]],
  45: [[7.42, 51.5], [7.47, 51.36], [7.8, 51.1], [8.0, 50.87], [8.4, 50.7], [8.68, 50.58], [8.85, 50.3], [8.92, 50.13], [9.05, 50.0]],
  61: [[6.17, 51.32], [6.44, 51.19], [6.7, 50.95], [6.9, 50.6], [7.3, 50.4], [7.55, 50.3], [7.9, 49.97], [8.2, 49.75], [8.4, 49.5], [8.55, 49.33]],
  63: [[8.27, 49.98], [8.1, 49.7], [7.85, 49.45]],
  65: [[8.4, 49.47], [8.2, 49.35], [8.12, 49.2], [8.3, 49.05], [8.4, 49.01]],
  66: [[8.24, 50.08], [8.68, 50.11], [8.92, 50.13], [9.3, 50.2], [9.68, 50.55]],
  70: [[10.23, 50.05], [10.89, 49.89], [11.58, 49.95]],
  71: [[10.23, 50.05], [10.5, 50.4], [10.7, 50.6], [11.03, 50.98], [11.15, 51.2], [11.3, 51.47]],
  72: [[11.92, 50.31], [12.13, 50.5], [12.5, 50.7], [12.92, 50.83], [12.6, 51.1], [12.37, 51.34]],
  73: [[10.7, 50.6], [10.96, 50.26], [10.89, 49.89], [11.0, 49.6], [11.08, 49.45]],
  81: [[9.93, 49.79], [9.55, 49.45], [9.22, 49.14], [9.18, 48.78], [8.9, 48.5], [8.65, 48.1], [8.84, 47.76]],
  92: [[11.58, 48.25], [11.95, 48.4], [12.15, 48.54], [12.5, 48.65], [12.96, 48.84]],
  93: [[11.92, 50.31], [12.05, 49.9], [12.1, 49.45], [12.1, 49.01], [11.85, 48.75], [11.6, 48.6]],
  94: [[11.7, 48.14], [12.2, 48.2], [12.7, 48.25], [13.3, 48.35]],
  95: [[11.5, 48.08], [11.35, 47.8], [11.15, 47.55]],
  96: [[11.45, 48.12], [10.9, 48.05], [10.18, 47.98], [9.85, 47.75], [9.68, 47.55]],
  99: [[11.45, 48.22], [11.55, 48.28], [11.7, 48.25], [11.76, 48.12], [11.7, 48.02]],
};
export const RIVERS2 = {
  main: [[8.27, 50.0], [8.68, 50.1], [9.15, 49.98], [9.5, 49.75], [9.93, 49.79], [10.23, 50.05], [10.89, 49.89], [11.4, 50.0]],
  weser: [[9.65, 51.4], [9.4, 51.7], [9.2, 52.0], [9.1, 52.3], [8.95, 52.75], [8.8, 53.08], [8.55, 53.55]],
  mosel: [[6.37, 49.47], [6.64, 49.75], [7.0, 50.0], [7.3, 50.2], [7.6, 50.36]],
  neckar: [[8.5, 48.3], [9.05, 48.55], [9.18, 48.78], [9.22, 49.14], [8.95, 49.4], [8.47, 49.49]],
  oder: [[14.75, 51.0], [14.65, 51.6], [14.6, 52.1], [14.55, 52.6], [14.15, 52.95], [14.3, 53.4]],
  saale: [[11.9, 50.3], [11.6, 50.9], [11.95, 51.48], [11.8, 51.9]],
};
export const LAKES = [[9.35, 47.62, 0.32, 0.1, -0.35], [12.45, 47.87, 0.08, 0.05, 0], [12.7, 53.45, 0.1, 0.09, 0.4], [11.15, 47.9, 0.04, 0.07, 0.2]];   // Bodensee, Chiemsee, Müritz, Starnberger See
export const MORE_CITIES = {Kiel: [10.13, 54.32], Lübeck: [10.69, 53.87], Rostock: [12.1, 54.09], Schwerin: [11.42, 53.63], Magdeburg: [11.63, 52.13], Braunschweig: [10.52, 52.27],
  Osnabrück: [8.05, 52.28], Münster: [7.63, 51.96], Bielefeld: [8.53, 52.02], Essen: [7.01, 51.45], Erfurt: [11.03, 50.98], Chemnitz: [12.92, 50.83], Halle: [11.97, 51.48],
  Mainz: [8.27, 50.0], Karlsruhe: [8.4, 49.01], Mannheim: [8.47, 49.49], Freiburg: [7.85, 48.0], Augsburg: [10.9, 48.37], Regensburg: [12.1, 49.01], Saarbrücken: [7.0, 49.23],
  Koblenz: [7.6, 50.36], Aachen: [6.08, 50.78], Göttingen: [9.93, 51.53], Oldenburg: [8.2, 53.14], Bremerhaven: [8.58, 53.55], Passau: [13.43, 48.57], Rosenheim: [12.13, 47.86], Trier: [6.64, 49.75]};

// ---------- Höhenrelief (0 … etwa 1, grob nach den echten Gebirgen) ----------
let WF = 1; export const setRelief = f => {WF = f;};   // Breitenfaktor der Gebirge (Modelle wirken mit breiteren Rücken ruhiger)
const ss = (a, b, x) => {const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t);};
function ridge(lo, la, a0, b0, a1, b1, w, amp) {const c = 0.63, px = (lo - a0) * c, py = la - b0, dx = (a1 - a0) * c, dy = b1 - b0, L = dx * dx + dy * dy;
  const t = L ? Math.min(1, Math.max(0, (px * dx + py * dy) / L)) : 0, ex = px - t * dx, ey = py - t * dy; return amp * Math.exp(-(ex * ex + ey * ey) / (w * w * WF * WF));}
const peak = (lo, la, a, b, w, amp) => ridge(lo, la, a, b, a, b, w, amp);
export function heightLL(lo, la) {
  let h = peak(lo, la, 10.9, 48.1, 0.75, 0.15) + peak(lo, la, 9.6, 48.6, 0.5, 0.06) + 0.012 * Math.sin(lo * 3.1 + la * 4.7) * Math.cos(lo * 5.3 - la * 2.9);
  h += ridge(lo, la, 9.9, 47.33, 13.05, 47.5, 0.2, 0.72) + peak(lo, la, 10.98, 47.42, 0.1, 0.25) + peak(lo, la, 12.95, 47.55, 0.1, 0.12);
  h += ridge(lo, la, 8.1, 47.75, 8.35, 48.75, 0.15, 0.36) + ridge(lo, la, 8.75, 48.12, 10.4, 48.75, 0.09, 0.2);
  h += ridge(lo, la, 12.3, 49.55, 13.8, 48.75, 0.15, 0.32) + ridge(lo, la, 12.2, 50.0, 12.6, 49.45, 0.09, 0.16) + peak(lo, la, 11.85, 50.05, 0.1, 0.26);
  h += ridge(lo, la, 12.3, 50.42, 14.0, 50.78, 0.1, 0.32) + ridge(lo, la, 10.2, 50.95, 11.3, 50.45, 0.08, 0.26);
  h += ridge(lo, la, 10.25, 51.8, 11.2, 51.65, 0.09, 0.28) + peak(lo, la, 10.62, 51.8, 0.05, 0.1) + peak(lo, la, 9.95, 50.45, 0.14, 0.24) + peak(lo, la, 9.25, 50.5, 0.12, 0.2);
  h += ridge(lo, la, 7.9, 50.15, 8.6, 50.3, 0.08, 0.2) + peak(lo, la, 9.4, 50.0, 0.14, 0.15) + peak(lo, la, 8.95, 49.6, 0.14, 0.15);
  h += ridge(lo, la, 7.6, 51.2, 8.6, 51.02, 0.17, 0.24) + ridge(lo, la, 6.4, 50.5, 7.2, 50.15, 0.17, 0.2) + ridge(lo, la, 6.9, 49.7, 7.8, 49.95, 0.1, 0.2);
  h += peak(lo, la, 7.9, 50.6, 0.14, 0.16) + ridge(lo, la, 7.7, 49.05, 7.95, 49.5, 0.12, 0.17) + ridge(lo, la, 8.0, 52.25, 9.6, 51.9, 0.06, 0.08);
  return h;}
export const xzToLL = (x, z, k = 1) => [x / k / 0.4014 + 10.45, -z / k / 0.64 + 51.15];
export const heightXZ = (x, z, k = 1) => {const [lo, la] = xzToLL(x, z, k); return heightLL(lo, la);};

// ---------- Geometrie-Helfer ----------
// Band entlang einer [x, z]-Linie mit Höhe aus yf(x, z); mit Seitenwänden bis y − h
export function ribbonY(pts, w, yf, h = 0) {const pos = [], idx = [], N = pts.length;
  const side = i => {const a = pts[Math.max(0, i - 1)], b = pts[Math.min(N - 1, i + 1)]; const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1; return [-dz / l * w / 2, dx / l * w / 2];};
  for (let i = 0; i < N; i++) {const [sx, sz] = side(i), [x, z] = pts[i], y = yf(x, z, i); pos.push(x + sx, y, z + sz, x - sx, y, z - sz); if (h) pos.push(x + sx, y - h, z + sz, x - sx, y - h, z - sz);}
  const S = h ? 4 : 2;
  for (let i = 0; i < N - 1; i++) {const a = i * S, b = (i + 1) * S; idx.push(a, b, a + 1, a + 1, b, b + 1);
    if (h) {idx.push(a + 2, b + 2, a, a, b + 2, b); idx.push(a + 1, b + 1, a + 3, a + 3, b + 1, b + 3);}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;}
// Maske Deutschland (weiß innen) als Canvas über das Rechteck [x0,x1]×[z0,z1]
export function maskCanvas(outline, x0, x1, z0, z1, px = 1600) {const c = document.createElement('canvas'), w = px, h = Math.round(px * (z1 - z0) / (x1 - x0)); c.width = w; c.height = h;
  const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.beginPath(); outline.forEach(([x, z], i) => {const X = (x - x0) / (x1 - x0) * w, Y = (z - z0) / (z1 - z0) * h; i ? g.lineTo(X, Y) : g.moveTo(X, Y);});
  g.closePath(); g.fillStyle = '#fff'; g.fill(); return c;}
// Geländegitter über das Rechteck, Höhe aus hf(x, z); Norden ist −z
export function terrainGeo(x0, x1, z0, z1, nx, nz, hf) {const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, nx, nz); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, 0, (z0 + z1) / 2);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, hf(p.getX(i), p.getZ(i))); g.computeVertexNormals(); return g;}
// Schummerung (Licht von Nordwesten) als Canvas, nur innerhalb des Umrisses
export function hillshade(outline, x0, x1, z0, z1, px, hf, o = {}) {const w = px, h = Math.round(px * (z1 - z0) / (x1 - x0)), c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'), img = g.createImageData(w, h), dx = (x1 - x0) / w, dz = (z1 - z0) / h, ex = o.ex ?? 9;
  const H = new Float32Array(w * h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) H[j * w + i] = hf(x0 + (i + 0.5) * dx, z0 + (j + 0.5) * dz);
  const L = [-0.6, 0.65, -0.45], ln = Math.hypot(...L);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {const hx = (H[j * w + Math.min(w - 1, i + 1)] - H[j * w + Math.max(0, i - 1)]) / (2 * dx) * ex * 0.1, hz = (H[Math.min(h - 1, j + 1) * w + i] - H[Math.max(0, j - 1) * w + i]) / (2 * dz) * ex * 0.1;
    const n = [-hx, 1, -hz], nn = Math.hypot(...n), d = (n[0] * L[0] + n[1] * L[1] + n[2] * L[2]) / nn / ln, flat = L[1] / ln, s = d - flat, k = (j * w + i) * 4;
    const st = o.str ?? 1, v = s < 0 ? [70, 62, 80, Math.min(110 * st, Math.max(0, -s - 0.012) * 520 * st)] : [255, 252, 240, Math.min(80 * st, Math.max(0, s - 0.012) * 380 * st)]; img.data.set(v, k);}
  g.putImageData(img, 0, 0); g.globalCompositeOperation = 'destination-in'; g.drawImage(maskCanvas(outline, x0, x1, z0, z1, w), 0, 0, w, h); return c;}
export const allRoutes = () => ({...Object.fromEntries(Object.entries(ROUTES2).map(([n, r]) => [n, r])), ...ROUTES});
// Stelle für das Nummernschild einer Strecke: Punkt bei Anteil u der geglätteten Linie
export function routePoint(r, u, k = 1) {const p = smoothLine(r, k, 100); return p[Math.round(u * 99)];}
export {ROUTES, RIVERS, CITIES};

// ---------- Höhenlinien (Marching Squares wie d3-contour, ISC-Lizenz) → THREE.Shape-Liste je Schwelle ----------
const CASES = [[], [[[1, 1.5], [0.5, 1]]], [[[1.5, 1], [1, 1.5]]], [[[1.5, 1], [0.5, 1]]], [[[1, 0.5], [1.5, 1]]], [[[1, 1.5], [0.5, 1]], [[1, 0.5], [1.5, 1]]], [[[1, 0.5], [1, 1.5]]], [[[1, 0.5], [0.5, 1]]],
  [[[0.5, 1], [1, 0.5]]], [[[1, 1.5], [1, 0.5]]], [[[0.5, 1], [1, 0.5]], [[1.5, 1], [1, 1.5]]], [[[1.5, 1], [1, 0.5]]], [[[0.5, 1], [1.5, 1]]], [[[1, 1.5], [1.5, 1]]], [[[0.5, 1], [1, 1.5]]], []];
export function isorings(values, dx, dy, value) {const rings = [], byStart = new Map(), byEnd = new Map(), ab = v => v >= value ? 1 : 0, index = p => p[0] * 2 + p[1] * (dx + 1) * 4;
  let x, y, t0, t1, t2, t3;
  const stitch = line => {const start = [line[0][0] + x, line[0][1] + y], end = [line[1][0] + x, line[1][1] + y], si = index(start), ei = index(end); let f, g;
    if ((f = byEnd.get(si))) {if ((g = byStart.get(ei))) {byEnd.delete(f.end); byStart.delete(g.start); if (f === g) {f.ring.push(end); rings.push(f.ring);} else {const n = {start: f.start, end: g.end, ring: f.ring.concat(g.ring)}; byStart.set(n.start, n); byEnd.set(n.end, n);}}
      else {byEnd.delete(f.end); f.ring.push(end); f.end = ei; byEnd.set(ei, f);}}
    else if ((f = byStart.get(ei))) {if ((g = byEnd.get(si))) {byStart.delete(f.start); byEnd.delete(g.end); if (f === g) {f.ring.push(end); rings.push(f.ring);} else {const n = {start: g.start, end: f.end, ring: g.ring.concat(f.ring)}; byStart.set(n.start, n); byEnd.set(n.end, n);}}
      else {byStart.delete(f.start); f.ring.unshift(start); f.start = si; byStart.set(si, f);}}
    else {const n = {start: si, end: ei, ring: [start, end]}; byStart.set(si, n); byEnd.set(ei, n);}};
  x = y = -1; t1 = ab(values[0]); CASES[t1 << 1].forEach(stitch);
  while (++x < dx - 1) {t0 = t1; t1 = ab(values[x + 1]); CASES[t0 | t1 << 1].forEach(stitch);} CASES[t1 << 0].forEach(stitch);
  while (++y < dy - 1) {x = -1; t1 = ab(values[y * dx + dx]); t2 = ab(values[y * dx]); CASES[t1 << 1 | t2 << 2].forEach(stitch);
    while (++x < dx - 1) {t0 = t1; t1 = ab(values[y * dx + dx + x + 1]); t3 = t2; t2 = ab(values[y * dx + x + 1]); CASES[t0 | t1 << 1 | t2 << 2 | t3 << 3].forEach(stitch);}
    CASES[t1 | t2 << 3].forEach(stitch);}
  x = -1; t2 = ab(values[y * dx]); CASES[t2 << 2].forEach(stitch);
  while (++x < dx - 1) {t3 = t2; t2 = ab(values[y * dx + x + 1]); CASES[t2 << 2 | t3 << 3].forEach(stitch);} CASES[t2 << 3].forEach(stitch);
  const sm = (x, v0, v1) => {const d = (value - v0) / (v1 - v0); return isFinite(d) ? x - 1 + d : x;};
  for (const r of rings) for (const p of r) {const px = p[0], py = p[1], xt = px | 0, yt = py | 0, v1 = values[yt * dx + xt];
    if (px > 0 && px < dx && xt === px) p[0] = sm(px, values[yt * dx + xt - 1], v1); if (py > 0 && py < dy && yt === py) p[1] = sm(py, values[(yt - 1) * dx + xt], v1);}
  return rings;}
const ringArea = r => {let a = 0; for (let i = 0, n = r.length; i < n; i++) {const p = r[i], q = r[(i + 1) % n]; a += p[0] * q[1] - q[0] * p[1];} return a / 2;};
const inRing = (pt, r) => {let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) {const [xi, yi] = r[i], [xj, yj] = r[j]; if (((yi > pt[1]) !== (yj > pt[1])) && (pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi)) c = !c;} return c;};
// Ringe in Weltkoordinaten (x, z) umrechnen und zu Formen mit Löchern zusammensetzen (Form-Koordinaten: (x, −z), wie überall in den Stiltests)
export function levelShapes(values, dx, dy, value, toXZ, minArea = 0) {
  const rings = isorings(values, dx, dy, value).map(r => r.map(([u, v]) => {const [x, z] = toXZ(u, v); return [x, -z];})).filter(r => r.length > 3 && Math.abs(ringArea(r)) > minArea);
  const depth = rings.map((r, i) => rings.reduce((n, o, k) => n + (k !== i && Math.abs(ringArea(o)) > Math.abs(ringArea(r)) && inRing(r[0], o) ? 1 : 0), 0));
  const outer = rings.map((r, i) => depth[i] % 2 === 0 ? i : -1).filter(i => i >= 0), shapes = new Map();
  for (const i of outer) {let r = rings[i]; if (ringArea(r) < 0) r = r.slice().reverse(); shapes.set(i, new THREE.Shape(r.map(([a, b]) => new THREE.Vector2(a, b))));}
  rings.forEach((r, i) => {if (depth[i] % 2 === 0) return; let best = -1, ba = 1e9; for (const o of outer) {const A = Math.abs(ringArea(rings[o])); if (A < ba && A > Math.abs(ringArea(r)) && inRing(r[0], rings[o])) {ba = A; best = o;}}
    if (best < 0) return; let h = r; if (ringArea(h) > 0) h = h.slice().reverse(); shapes.get(best).holes.push(new THREE.Path(h.map(([a, b]) => new THREE.Vector2(a, b))));});
  return [...shapes.values()];}
