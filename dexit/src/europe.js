// Europa-Karte für das Dexit-Video (12.12.2026): Länder aus europe.json (schon projiziert wie autobahn/: x = 0,4014·(Länge − 10,45), z = −0,64·(Breite − 51,15)),
// auf ein Rechteck zugeschnitten (Sutherland–Hodgman) und auf den Faktor k verkleinert. shapes() liefert THREE.Shape-Listen für ExtrudeGeometry (Grundriss in x, −z).
import * as THREE from 'three';
export const llx = (lo, la, k = 1) => [0.4014 * (lo - 10.45) * k, -0.64 * (la - 51.15) * k];
function clip(ring, x0, x1, z0, z1) {let out = ring;
  const edges = [[p => p[0] >= x0, (a, b) => {const t = (x0 - a[0]) / (b[0] - a[0]); return [x0, a[1] + t * (b[1] - a[1])];}],
    [p => p[0] <= x1, (a, b) => {const t = (x1 - a[0]) / (b[0] - a[0]); return [x1, a[1] + t * (b[1] - a[1])];}],
    [p => p[1] >= z0, (a, b) => {const t = (z0 - a[1]) / (b[1] - a[1]); return [a[0] + t * (b[0] - a[0]), z0];}],
    [p => p[1] <= z1, (a, b) => {const t = (z1 - a[1]) / (b[1] - a[1]); return [a[0] + t * (b[0] - a[0]), z1];}]];
  for (const [inside, cut] of edges) {const inp = out; out = []; if (!inp.length) break;
    for (let i = 0; i < inp.length; i++) {const a = inp[(i + inp.length - 1) % inp.length], b = inp[i];
      if (inside(b)) {if (!inside(a)) out.push(cut(a, b)); out.push(b);} else if (inside(a)) out.push(cut(a, b));}}
  return out;}
const area = r => {let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += (r[j][0] - r[i][0]) * (r[j][1] + r[i][1]); return s / 2;};
// Länder laden: Rechteck in Länge/Breite, Verkleinerung k; liefert [{name, eu, rings: [[[x, z], …], …], main: größter Ring}]
export async function loadEurope(url, {lo0, lo1, la0, la1, k}) {const d = await (await fetch(url)).json();
  const [x0, z1] = llx(lo0, la0, 1), [x1, z0] = llx(lo1, la1, 1), res = [];
  for (const c of d.countries) {const rings = [];
    for (const r of c.polys) {const cr = clip(r, x0, x1, z0, z1); if (cr.length < 3 || Math.abs(area(cr)) < 0.0004) continue; rings.push(cr.map(([x, z]) => [x * k, z * k]));}
    if (!rings.length) continue; rings.sort((a, b) => Math.abs(area(b)) - Math.abs(area(a))); res.push({name: c.name, eu: c.eu, rings, main: rings[0]});}
  return {countries: res, box: {x0: x0 * k, x1: x1 * k, z0: z0 * k, z1: z1 * k}};}
export const shapes = c => c.rings.map(r => new THREE.Shape(r.map(([x, z]) => new THREE.Vector2(x, -z))));
// Planare UV (für Texturen, die über die ganze Karte gemalt sind)
export function planarUV(geo, box) {const p = geo.attributes.position, uv = geo.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - box.x0) / (box.x1 - box.x0), 1 - (p.getZ(i) - box.z0) / (box.z1 - box.z0)); uv.needsUpdate = true; return geo;}
// geschlossene Linie entlang eines Rings (für den roten Umriss), gleichmäßig verteilt
export function ringCurve(ring, y, n = 400) {const P = ring.map(([x, z]) => new THREE.Vector3(x, y, z)); const c = new THREE.CatmullRomCurve3(P, true, 'centripetal'); return c;}
// Ring vereinfachen (Douglas–Peucker), für Knete: weichere, ruhigere Umrisse
export function simplify(ring, tol) {if (ring.length < 8) return ring;
  const keep = new Uint8Array(ring.length); keep[0] = keep[ring.length - 1] = 1; const st = [[0, ring.length - 1]];
  while (st.length) {const [a, b] = st.pop(); let md = 0, mi = -1; const [ax, az] = ring[a], [bx, bz] = ring[b], dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1e-9;
    for (let i = a + 1; i < b; i++) {const d = Math.abs((ring[i][0] - ax) * dz - (ring[i][1] - az) * dx) / L; if (d > md) {md = d; mi = i;}}
    if (md > tol && mi > 0) {keep[mi] = 1; st.push([a, mi], [mi, b]);}}
  const out = ring.filter((_, i) => keep[i]); return out.length >= 3 ? out : ring;}
// Nachbarn über gemeinsame Grenzpunkte (Raster), für eine Einfärbung, bei der Nachbarn verschiedene Farben bekommen
export function colorize(countries, n, cell = 0.01) {const grid = new Map();
  countries.forEach((c, ci) => c.rings.forEach(r => r.forEach(([x, z]) => {const k = Math.round(x / cell) + ',' + Math.round(z / cell); if (!grid.has(k)) grid.set(k, new Set()); grid.get(k).add(ci);})));
  const nb = countries.map(() => new Set()); for (const s of grid.values()) if (s.size > 1) for (const a of s) for (const b of s) if (a !== b) nb[a].add(b);
  const col = countries.map(() => -1); const order = countries.map((_, i) => i).sort((a, b) => nb[b].size - nb[a].size);
  for (const i of order) {const used = new Set([...nb[i]].map(j => col[j])); let k = 0; while (used.has(k % n) && k < n) k++; col[i] = k % n;}
  return col;}
export const centroid = ring => {let x = 0, z = 0; for (const p of ring) {x += p[0]; z += p[1];} return [x / ring.length, z / ring.length];};
export function inRing(x, z, poly) {let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {const [xi, zi] = poly[i], [xj, zj] = poly[j];
  if (((zi > z) !== (zj > z)) && (x < (xj - xi) * (z - zi) / (zj - zi) + xi)) c = !c;} return c;}
// Land an einer Stelle: Index des Landes oder −1 (Meer)
export function countryAt(countries, x, z) {for (let i = 0; i < countries.length; i++) {const c = countries[i]; if (!c.bb) {let a = 1e9, b = -1e9, d = 1e9, e = -1e9; for (const r of c.rings) for (const [px, pz] of r) {a = Math.min(a, px); b = Math.max(b, px); d = Math.min(d, pz); e = Math.max(e, pz);} c.bb = [a, b, d, e];}
    if (x < c.bb[0] || x > c.bb[1] || z < c.bb[2] || z > c.bb[3]) continue; for (const r of c.rings) if (inRing(x, z, r)) return i;} return -1;}
export const CAPITALS = {Berlin: [13.4, 52.52], Paris: [2.35, 48.86], Madrid: [-3.7, 40.42], Rom: [12.5, 41.9], Warschau: [21.01, 52.23], Wien: [16.37, 48.21], Prag: [14.42, 50.08],
  Brüssel: [4.35, 50.85], Amsterdam: [4.9, 52.37], Kopenhagen: [12.57, 55.68], Stockholm: [18.07, 59.33], Budapest: [19.04, 47.5], Lissabon: [-9.14, 38.72], Dublin: [-6.26, 53.35],
  London: [-0.13, 51.5], Bern: [7.45, 46.95], Oslo: [10.75, 59.91], Athen: [23.73, 37.98], Bukarest: [26.1, 44.43], Ljubljana: [14.5, 46.05], Zagreb: [15.98, 45.81], Bratislava: [17.11, 48.15],
  Luxemburg: [6.13, 49.61], Riga: [24.1, 56.95], Vilnius: [25.28, 54.69], Tallinn: [24.75, 59.44], Helsinki: [24.94, 60.17], Sofia: [23.32, 42.7], Belgrad: [20.46, 44.8], Kiew: [30.52, 50.45], Minsk: [27.56, 53.9]};
export const BIGCITIES = {Hamburg: [10.0, 53.55], München: [11.58, 48.14], Köln: [6.96, 50.94], Frankfurt: [8.68, 50.11], Stuttgart: [9.18, 48.78], Düsseldorf: [6.78, 51.23], Leipzig: [12.37, 51.34], Dresden: [13.74, 51.05],
  Hannover: [9.73, 52.37], Nürnberg: [11.08, 49.45], Bremen: [8.8, 53.08], Dortmund: [7.47, 51.51], Essen: [7.01, 51.46], Lyon: [4.84, 45.76], Marseille: [5.37, 43.3], Toulouse: [1.44, 43.6], Bordeaux: [-0.58, 44.84],
  Lille: [3.06, 50.63], Barcelona: [2.17, 41.39], Valencia: [-0.38, 39.47], Mailand: [9.19, 45.46], Neapel: [14.27, 40.85], Turin: [7.69, 45.07], Krakau: [19.94, 50.06], Breslau: [17.04, 51.11], Danzig: [18.65, 54.35],
  Rotterdam: [4.48, 51.92], Antwerpen: [4.4, 51.22], Göteborg: [11.97, 57.71], Malmö: [13.0, 55.6], Manchester: [-2.24, 53.48], Birmingham: [-1.9, 52.48], Zürich: [8.54, 47.37], Genf: [6.14, 46.2], Porto: [-8.61, 41.15],
  Sevilla: [-5.98, 37.39], Thessaloniki: [22.94, 40.64], Brünn: [16.61, 49.2], Graz: [15.44, 47.07], Venedig: [12.32, 45.44], Florenz: [11.25, 43.77], Posen: [16.93, 52.41], Lodz: [19.46, 51.76]};
// Höhe für den roten Umriss an jedem Punkt: Oberkante des Nachbarlandes direkt außerhalb (oder Meereshöhe), geglättet
export function rimHeights(ring, countries, skip, topOf, seaY, off = 0.02, smooth = 4) {let A = 0; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) A += (ring[j][0] - ring[i][0]) * (ring[j][1] + ring[i][1]);
  const sgn = A > 0 ? 1 : -1, n = ring.length, ys = new Array(n);
  for (let i = 0; i < n; i++) {const a = ring[(i + n - 1) % n], b = ring[(i + 1) % n]; let tx = b[0] - a[0], tz = b[1] - a[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    let best = seaY; for (const s of [1, -1]) {const x = ring[i][0] + s * tz * off, z = ring[i][1] - s * tx * off, ci = countryAt(countries, x, z); if (ci >= 0 && ci !== skip) best = Math.max(best, topOf(countries[ci]));}
    ys[i] = best;}
  const out = ys.map((_, i) => {let s = 0, m = 0; for (let k = -smooth; k <= smooth; k++) {s += ys[(i + k + n) % n]; m++;} return Math.max(s / m, ys[i] - 0.0);});
  return out;}
export function ringCurveH(ring, ys) {return new THREE.CatmullRomCurve3(ring.map(([x, z], i) => new THREE.Vector3(x, ys[i], z)), true, 'centripetal');}
