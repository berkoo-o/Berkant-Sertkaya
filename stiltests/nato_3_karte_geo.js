// Kartendaten für den Stiltest „Landkarte als 2D-Motion“: world-atlas 1:10 Mio. (Natural Earth), Grenzpunkte nach Wichtigkeit geordnet (Visvalingam),
// flächentreue Azimutalprojektion, deren Mitte mitwandert. Je Bild werden nur so viele Punkte gezeichnet, wie der Maßstab zeigt, der Umriss springt dabei nie um mehr als einen halben Pixel.
import {mergeArcs, meshArcs} from 'topojson-client';
const R = 6371.0088, G = Math.PI / 180;
export const vek = (lon, lat) => {const c = Math.cos(lat * G); return [c * Math.cos(lon * G), c * Math.sin(lon * G), Math.sin(lat * G)];};
export const orte = v => [Math.atan2(v[1], v[0]) / G, Math.asin(v[2]) / G];
export const gross = (a, b, k) => {const d = Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]), w = Math.acos(d), s = Math.sin(w); if (s < 1e-9) return a; const p = Math.sin((1 - k) * w) / s, q = Math.sin(k * w) / s; return [a[0] * p + b[0] * q, a[1] * p + b[1] * q, a[2] * p + b[2] * q];};
export const km = (a, b) => R * Math.acos(Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]));
const MITGLIEDER = ['Albania', 'Belgium', 'Bulgaria', 'Denmark', 'Germany', 'Estonia', 'Finland', 'France', 'Greece', 'United Kingdom', 'Iceland', 'Italy', 'Canada', 'Croatia', 'Latvia', 'Lithuania', 'Luxembourg', 'Montenegro', 'Netherlands', 'Macedonia', 'Norway', 'Poland', 'Portugal', 'Romania', 'Sweden', 'Slovakia', 'Slovenia', 'Spain', 'Czechia', 'Turkey', 'Hungary', 'United States of America'];
const DAZU = {Greenland: 'Denmark', 'Faeroe Is.': 'Denmark', 'Åland': 'Finland', 'Isle of Man': 'United Kingdom', Jersey: 'United Kingdom', Guernsey: 'United Kingdom', Gibraltar: 'United Kingdom', 'St. Pierre and Miquelon': 'France'}; // gehören zum Vertragsgebiet

export async function karte() {
  const topo = await (await fetch('../node_modules/world-atlas/countries-10m.json')).json(), geo = topo.objects.countries.geometries, {scale: [kx, ky], translate: [tx, ty]} = topo.transform;
  if (MITGLIEDER.length !== 32) throw new Error('Mitglieder: ' + MITGLIEDER.length); for (const n of MITGLIEDER) if (!geo.some(q => q.properties.name === n)) throw new Error('fehlt: ' + n);
  // Grenzstücke: entschlüsseln, lange Stücke entlang der Breitenkreise unterteilen, Punkte nach Fläche des kleinsten Dreiecks gewichten
  const LL = topo.arcs.map(a => {let x = 0, y = 0; const o = []; for (const [dx, dy] of a) {x += dx; y += dy; const p = [x * kx + tx, y * ky + ty], v = o.at(-1); if (v && Math.abs(p[0] - v[0]) < 180) {const n = Math.ceil(Math.max(Math.abs(p[0] - v[0]), Math.abs(p[1] - v[1])) / .8); for (let i = 1; i < n; i++) o.push([v[0] + (p[0] - v[0]) * i / n, v[1] + (p[1] - v[1]) * i / n]);} o.push(p);} return o;});
  const B = LL.map(l => {
    const n = l.length, P = new Float64Array(n * 3), w = new Float32Array(n).fill(1e12), L = new Int32Array(n), Q = new Int32Array(n), S = new Float32Array(n * 2); let m = [0, 0, 0];
    l.forEach((p, i) => {const v = vek(...p); P.set(v, i * 3); m = m.map((a, j) => a + v[j]); L[i] = i - 1; Q[i] = i + 1;}); const b = Math.hypot(...m) || 1; m = m.map(a => a / b);
    const f = i => {const a = L[i] * 3, c = Q[i] * 3, j = i * 3, u = [P[j] - P[a], P[j + 1] - P[a + 1], P[j + 2] - P[a + 2]], q = [P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]]; return .5 * R * R * Math.hypot(u[1] * q[2] - u[2] * q[1], u[2] * q[0] - u[0] * q[2], u[0] * q[1] - u[1] * q[0]);};
    const H = [], K = new Float32Array(n), rauf = i => {while (i) {const p = (i - 1) >> 1; if (H[p][0] <= H[i][0]) break; [H[p], H[i]] = [H[i], H[p]]; i = p;}}, runter = () => {let i = 0; for (;;) {let c = 2 * i + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1][0] < H[c][0]) c++; if (H[i][0] <= H[c][0]) break; [H[c], H[i]] = [H[i], H[c]]; i = c;}};
    for (let i = 1; i < n - 1; i++) {K[i] = f(i); H.push([K[i], i]); rauf(H.length - 1);}
    let hoch = 0; while (H.length) {const [a, i] = H[0], z = H.pop(); if (H.length) {H[0] = z; runter();} if (w[i] < 1e12 || a !== K[i]) continue; hoch = Math.max(hoch, a); w[i] = hoch; const p = L[i], q = Q[i]; Q[p] = q; L[q] = p; for (const e of [p, q]) if (e > 0 && e < n - 1) {K[e] = f(e); H.push([K[e], e]); rauf(H.length - 1);}}
    let r = 1; for (let i = 0; i < n; i++) r = Math.min(r, P[i * 3] * m[0] + P[i * 3 + 1] * m[1] + P[i * 3 + 2] * m[2]);
    return {P, w, S, n, m, r: Math.acos(Math.max(-1, r)), z: 0, naht: l.map(p => Math.abs(p[0]) > 179.9)};});
  // Flächen: Mitglieder ohne Deutschland, Deutschland, alle übrigen (ohne innere Grenzen)
  const M = [], D = [], A = [], breite = ring => ring.reduce((s, i) => s + LL[i < 0 ? ~i : i].reduce((q, p) => q + p[1], 0) / LL[i < 0 ? ~i : i].length, 0) / ring.length;
  for (const q of geo) {const name = q.properties.name; if (!q.arcs || name === 'Antarctica') continue; const wer = DAZU[name] || (MITGLIEDER.includes(name) ? name : ''); for (const arcs of q.type === 'Polygon' ? [q.arcs] : q.arcs) {const nord = breite(arcs[0]) > 23.5, g = {type: 'Polygon', arcs, wer: nord ? wer : ''}; (g.wer === 'Germany' ? D : g.wer ? M : A).push(g);}}
  const flaeche = r => {let s = [0, 0, 0]; for (const i of r) {const b = B[i < 0 ? ~i : i], h = i < 0 ? -1 : 1; for (let k = 0; k < b.n - 1; k++) {const a = k * 3, c = a + 3; s[0] += h * (b.P[a + 1] * b.P[c + 2] - b.P[a + 2] * b.P[c + 1]); s[1] += h * (b.P[a + 2] * b.P[c] - b.P[a] * b.P[c + 2]); s[2] += h * (b.P[a] * b.P[c + 1] - b.P[a + 1] * b.P[c]);}} return .5 * R * R * Math.hypot(...s);};
  const ringe = g => mergeArcs(topo, g).arcs.flat().map(r => {let m = [0, 0, 0]; r.forEach(i => {const b = B[i < 0 ? ~i : i]; m = m.map((a, j) => a + b.m[j]);}); const h = Math.hypot(...m) || 1; m = m.map(a => a / h); return {r, km2: flaeche(r), m, w: Math.max(...r.map(i => {const b = B[i < 0 ? ~i : i]; return b.r + Math.acos(Math.min(1, b.m[0] * m[0] + b.m[1] * m[1] + b.m[2] * m[2]));}))};});
  const linien = (g, f) => meshArcs(topo, {type: 'GeometryCollection', geometries: g}, f).arcs.map(r => ({r, offen: true, km2: 1e9, m: null}));
  const F = {rest: ringe(A), bund: ringe(M), de: ringe(D), alle: ringe([...M, ...D]), innen: linien(M, (a, b) => a !== b && a.wer !== b.wer), fuge: linien([...M, ...D], (a, b) => a !== b && a.wer !== b.wer && (a.wer === 'Germany' || b.wer === 'Germany'))};

  let nr = 0, V = null;
  function blick(c, s, x, y) { // Mitte (Einheitsvektor), Maßstab in Pixel je km, Bildpunkt der Mitte; Norden an der Mitte zeigt nach oben
    const l = Math.hypot(c[0], c[1]), e = [-c[1] / l, c[0] / l, 0], n = [-c[2] * c[0] / l, -c[2] * c[1] / l, l]; nr++;
    V = {c, s, x, y, e, n, k: R * s, grob: .5 / (s * s), sicht: Math.min(Math.PI, 2 * Math.asin(Math.min(1, 1250 / (2 * R * s))))};
    return V.p = v => {const q = V.k * Math.sqrt(2 / Math.max(1e-6, 1 + v[0] * c[0] + v[1] * c[1] + v[2] * c[2])); return [x + q * (v[0] * e[0] + v[1] * e[1]), y - q * (v[0] * n[0] + v[1] * n[1] + v[2] * n[2])];};}
  function stueck(b) { // projiziert ein Grenzstück einmal je Bild
    if (b.nr === nr) return b; b.nr = nr; const {c, e, n, k, x, y, grob} = V, P = b.P, S = b.S; let z = 0; const na = b.naht, nl = b.nl || (b.nl = new Uint8Array(b.n));
    for (let i = 0; i < b.n; i++) {if (b.w[i] < grob) continue; const j = i * 3, X = P[j], Y = P[j + 1], Z = P[j + 2], q = k * Math.sqrt(2 / Math.max(1e-6, 1 + X * c[0] + Y * c[1] + Z * c[2])); S[z * 2] = x + q * (X * e[0] + Y * e[1]); S[z * 2 + 1] = y - q * (X * n[0] + Y * n[1] + Z * n[2]); nl[z] = na[i] ? 1 : 0; z++;}
    b.z = z; return b;}
  function pfad(F, linie = false) { // linie: Naht bei 180° auslassen
    const p = new Path2D(), c = V.c;
    for (const f of F) {
      if (f.km2 * V.s * V.s < 3) continue; if (f.m && Math.acos(Math.min(1, f.m[0] * c[0] + f.m[1] * c[1] + f.m[2] * c[2])) - f.w > V.sicht) continue;
      let neu = true; for (const i of f.r) {const b = B[i < 0 ? ~i : i]; if (f.offen && Math.acos(Math.min(1, b.m[0] * c[0] + b.m[1] * c[1] + b.m[2] * c[2])) - b.r > V.sicht) {neu = true; continue;} stueck(b); const S = b.S, z = b.z, nl = b.nl;
        for (let k = 0; k < z; k++) {const j = i < 0 ? z - 1 - k : k, v = i < 0 ? j + 1 : j - 1; if (neu) {p.moveTo(S[j * 2], S[j * 2 + 1]); neu = false;} else if (k) {if (linie && nl[j] && nl[v]) p.moveTo(S[j * 2], S[j * 2 + 1]); else p.lineTo(S[j * 2], S[j * 2 + 1]);}}}
      if (!f.offen && !linie) p.closePath(); }
    return p;}
  function netz(schritt) {const p = new Path2D(), c = V.c, lauf = f => {let da = false; for (let i = 0; i <= 180; i++) {const v = f(i / 180); if (v[0] * c[0] + v[1] * c[1] + v[2] * c[2] < Math.cos(V.sicht)) {da = false; continue;} const q = V.p(v); da ? p.lineTo(...q) : p.moveTo(...q); da = true;}};
    for (let l = -180; l < 180; l += schritt) lauf(k => vek(l, -30 + 105 * k)); for (let b = -30; b <= 75; b += schritt) for (let l = -180; l < 180; l += 60) lauf(k => vek(l + 60 * k, b)); return p;}
  return {F, blick, pfad, netz, p: v => V.p(v)};
}
