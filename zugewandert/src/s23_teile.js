// Gemeinsame Helfer der Doppelseiten 2 (Menschenkette) und 3 (Ärztinnen und Ärzte): glatte Umrisse, gestrichelte Linien, Zuschneiden auf Streifen
import * as THREE from 'three';
import {F, poly, rect} from './papier.js';
export const HAUT = ['#f0d6b8', '#eac9a4', '#c08a62', '#8f6242'], HAAR = {braun: '#4a3a30', nuss: '#8a6440', schwarz: '#2f2f36', blond: '#c9a066', grau: '#c9c6c0', kupfer: '#a8623e'}, PERG = '#fdf5e0', STRICH = '#566c7e';
// Linienzug [x, z, 1 = Ecke] → dichter Punktzug, weich durch alle Punkte ohne Ecke
export function glatt(P, n = 6, zu = true) {const Q = [], N = P.length, l = zu ? N : N - 1, d = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-6;
  for (let i = 0; i < l; i++) {const a = P[i], b = P[(i + 1) % N], v = P[(i - 1 + N) % N], w = P[(i + 2) % N], L = d(a, b), ea = a[2] || (!zu && i === 0), eb = b[2] || (!zu && i === l - 1); if (ea && eb) {Q.push([a[0], a[1]]); continue;}
    const m = (p, q, e) => e ? [b[0] - a[0], b[1] - a[1]] : [(q[0] - p[0]) / d(p, q) * L, (q[1] - p[1]) / d(p, q) * L], A = m(v, b, ea), B = m(a, w, eb); for (let j = 0; j < n; j++) {const u = j / n, u2 = u * u, u3 = u2 * u; Q.push([0, 1].map(k => (2 * u3 - 3 * u2 + 1) * a[k] + (u3 - 2 * u2 + u) * A[k] + (3 * u2 - 2 * u3) * b[k] + (u3 - u2) * B[k]));}}
  if (!zu) Q.push([P[N - 1][0], P[N - 1][1]]); return Q;}
// rechte Hälfte (von oben Mitte nach unten Mitte) → ganzer Umriss, gespiegelt an x = 0
export const ganz = P => [...P, ...P.slice().reverse().filter(p => Math.abs(p[0]) > 1e-6).map(p => [-p[0], p[1], p[2]])];
export const schieb = (P, dx, dz = 0, k = 1) => P.map(p => [p[0] * k + dx, p[1] * k + dz, p[2]]);
const flaeche = P => P.reduce((s, p, i) => {const q = P[(i + 1) % P.length]; return s + p[0] * q[1] - q[0] * p[1];}, 0) / 2;
// Umriss um w nach außen (+) oder innen (−) versetzen
export function rand(P, w) {const s = Math.sign(flaeche(P)), N = P.length; return P.map((p, i) => {const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], e = (u, v) => {const l = Math.hypot(v[0] - u[0], v[1] - u[1]) || 1e-6; return [s * (v[1] - u[1]) / l, -s * (v[0] - u[0]) / l];}, m = e(a, p), n = e(p, b), x = m[0] + n[0], y = m[1] + n[1], l = Math.hypot(x, y) || 1, k = Math.min(1.6, 2 / l); return [p[0] + x / l * w * k, p[1] + y / l * w * k];});}
// gestrichelte Linie entlang eines geschlossenen Punktzugs: Liste schmaler Bänder [[x, z], …]
export function strichel(P, lang = .17, luecke = .11, breit = .045, zu = true) {const Q = zu ? [...P, P[0]] : P, S = [0]; for (let i = 1; i < Q.length; i++) S.push(S[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1])); const L = S[S.length - 1], n = Math.max(1, Math.round(L / (lang + luecke))), f = L / n / (lang + luecke), o = [];
  const at = s => {s = Math.max(0, Math.min(L - 1e-6, s)); let i = 0; while (S[i + 1] < s) i++; const u = (s - S[i]) / (S[i + 1] - S[i] || 1); return [Q[i][0] + (Q[i + 1][0] - Q[i][0]) * u, Q[i][1] + (Q[i + 1][1] - Q[i][1]) * u];};
  for (let k = 0; k < n; k++) {const a = k * (lang + luecke) * f, m = 5, l = [], r = []; for (let j = 0; j <= m; j++) {const s = a + lang * f * j / m, p = at(s), q0 = at(s - .012), q1 = at(s + .012), h = Math.hypot(q1[0] - q0[0], q1[1] - q0[1]) || 1, nx = -(q1[1] - q0[1]) / h * breit / 2, nz = (q1[0] - q0[0]) / h * breit / 2; l.push([p[0] + nx, p[1] + nz]); r.push([p[0] - nx, p[1] - nz]);} o.push([...l, ...r.reverse()]);} return o;}
// Vieleck auf den Streifen x0 … x1 zuschneiden (Sutherland-Hodgman); null, wenn nichts übrig bleibt
export function streifen(P, x0, x1) {let Q = P; for (const [g, s] of [[x0, 1], [x1, -1]]) {const R = []; for (let i = 0; i < Q.length; i++) {const a = Q[i], b = Q[(i + 1) % Q.length], ia = (a[0] - g) * s >= 0, ib = (b[0] - g) * s >= 0; if (ia) R.push(a); if (ia !== ib) {const u = (g - a[0]) / (b[0] - a[0]); R.push([g, a[1] + (b[1] - a[1]) * u]);}} Q = R; if (Q.length < 3) return null;} const o = Q.filter((p, i) => {const a = Q[(i - 1 + Q.length) % Q.length]; return Math.hypot(p[0] - a[0], p[1] - a[1]) > 1e-4;}); return o.length > 2 && Math.abs(flaeche(o)) > 2e-5 ? o : null;}
export const kreisP = (cx, cz, r, n = 26) => Array.from({length: n}, (_, i) => {const a = i / n * 6.28318; return [cx + Math.cos(a) * r, cz + Math.sin(a) * r];});
export const ellP = (cx, cz, rx, rz, n = 26, z = 0, k = 0, ph = 0) => Array.from({length: n}, (_, i) => {const a = i / n * 6.28318, r = 1 + (z ? k * Math.abs(Math.sin(a * z / 2 + ph)) - k / 2 : 0); return [cx + Math.cos(a) * rx * r, cz + Math.sin(a) * rz * r];});
export const rechtP = (x0, z0, x1, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
export const plus = (cx, cz, r, d) => poly([[-d, -r], [d, -r], [d, -d], [r, -d], [r, d], [d, d], [d, r], [-d, r], [-d, d], [-r, d], [-r, -d], [-d, -d]].map(([x, z]) => [cx + x, cz + z]));
export const herz = (cx, cz, r) => poly(Array.from({length: 40}, (_, i) => {const a = i / 40 * 6.28318; return [cx + r * Math.sin(a) ** 3, cz + r * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 16];}).reverse());
// Schrift mit fester Größe fs (Meter)
export const wortbild = (text, farbe, fs, sperr = .02, gew = 800) => (g, W, H, k) => {g.font = `${gew} ${fs * k}px "Inter Tight"`; g.letterSpacing = `${sperr * fs * k}px`; g.fillStyle = farbe; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText(text, W / 2 + sperr * fs * k / 2, H / 2 + .365 * fs * k);};
export {rect, F};
