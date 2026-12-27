// Kamerafahrt: die Tabellen in fahrt/ bilden zusammen EINE geschlossene Kurve, die über SIG Sekunden geglättet wird (kein Ruck an den Grenzen der Stationen).
import {L} from './zeit.js'; import {V, GR, richtung, mix, cl, sm} from './orte.js';
import {F1, L1} from './fahrt/f1.js'; import {F2, L2} from './fahrt/f2.js'; import {F3, L3} from './fahrt/f3.js'; import {F4, L4} from './fahrt/f4.js'; import {F5, L5} from './fahrt/f5.js'; import {F6, L6} from './fahrt/f6.js';
export const MODULE = ['himmel_film', 'skyline', 'platz', 's1_rakete', 's2_batterie', 's3_kreisel', 's4_airbag', 's5_karton', 's6_vulkan'];      // ?nur=1,3,4 lädt nur diese (ab 1 gezählt)
// Station, deren Licht Vorrang hat: [ab Sekunde, Modulname]
export const VORRANG = [[0, 's1_rakete'], [10.9, 's2_batterie'], [26.3, 's3_kreisel'], [32.2, 's4_airbag'], [39.3, 's5_karton'], [47.7, 's6_vulkan'], [55.9, 's1_rakete']];
const SIG = .085, HZ = 100;
const steil = (ka, kb, kd, c) => {const h = kb[0] - ka[0], g = kd[0] - kb[0], u = (kb[c] - ka[c]) / h, v = (kd[c] - kb[c]) / g; if (u * v <= 0) return 0; const a = 2 * g + h, b = g + 2 * h; return (a + b) / (a / u + b / v);};
function ring(K) {K = K.map(k => [...k]).sort((a, b) => a[0] - b[0]); const n = K.length, C = K[0].length; for (let i = 1; i < n; i++) if (K[i][0] - K[i - 1][0] < .02) throw new Error('Kamerazeilen zu dicht oder doppelt bei ' + K[i][0]);
  const rund = i => {const k = Math.floor(i / n), q = [...K[i - k * n]]; q[0] += k * L; return q;}, S = K.map((_, i) => K[0].map((_, c) => c ? steil(rund(i - 1), rund(i), rund(i + 1), c) : 0));
  return t => {t = ((t % L) + L) % L; let i = -1; while (i + 1 < n && K[i + 1][0] <= t) i++; const a = rund(i), b = rund(i + 1), h = b[0] - a[0], u = (t - a[0]) / h, v = []; for (let c = 1; c < C; c++) {const ma = S[(i + n) % n][c], mb = S[(i + 1) % n][c]; v.push((2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * ma + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * mb);} return v;};}
// kamerafahrt()(t) → {p, z, az, el, hfov, scharf, roll, blende, weit, key: {I, d}, mitte}
export function kamerafahrt() {const ort = ring([F1, F2, F3, F4, F5, F6].flat().map(k => [...k.slice(0, 6), Math.log(Math.tan(k[6] * GR / 2)), Math.log(k[7]), k[8]])), li = ring([L1, L2, L3, L4, L5, L6].flat().map(k => [k[0], Math.log(k[1]), Math.log(k[2]), ...k.slice(3)])), roh = t => [...ort(t), ...li(t)];
  const N = Math.round(L * HZ), dt = L / N, T = Array.from({length: N}, (_, i) => roh(i * dt)), C = T[0].length, m = Math.ceil(3 * SIG / dt), g = Array.from({length: 2 * m + 1}, (_, i) => Math.exp(-.5 * ((i - m) * dt / SIG) ** 2)), s = g.reduce((a, b) => a + b);
  const W = T.map((_, i) => {const o = new Float64Array(C); for (let j = -m; j <= m; j++) {const v = T[((i + j) % N + N) % N], w = g[j + m] / s; for (let c = 0; c < C; c++) o[c] += v[c] * w;} return o;});
  return t => {t = ((t % L) + L) % L; const q = t / dt, i = Math.floor(q), u = q - i, o = [], h = (j, c) => W[((j % N) + N) % N][c]; for (let c = 0; c < C; c++) {const a = h(i - 1, c), b = h(i, c), d = h(i + 1, c), e = h(i + 2, c); o.push(b + .5 * u * (d - a + u * (2 * a - 5 * b + 4 * d - e + u * (3 * (b - d) + e - a))));}
    const [x, y, z, az, el, lw, ls, roll, lb, ll, I, dx, dy, dz] = o, p = V(x, y, z), r = richtung(az, el), scharf = Math.exp(ls), ziel = p.clone().addScaledVector(r, scharf), weit = Math.exp(ll);
    const mitte = p.clone().addScaledVector(r, Math.min(scharf, weit * .8)); if (z > 6) mitte.lerp(V(p.x + r.x * 12, p.y + r.y * 12, Math.max(0, z - 30)), sm(6, 20, z));
    return {p, z: ziel, az, el, hfov: 2 * Math.atan(Math.exp(lw)) / GR, scharf, roll, blende: Math.exp(lb), weit, key: {I, d: V(dx, dy, dz)}, mitte};};}
