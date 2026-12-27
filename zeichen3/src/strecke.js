// Strecke der zweiten Nachtfahrt: Orte der Stationen (Weltmaß y in Metern, Straße geschlossen nach P = 240), feste Übergabestützen der Kamera, Wege des roten Autos und des Lasters.
import * as THREE from 'three'; import {P} from './werk.js'; import {L, cl, ss} from './zeit.js';
export const STATIONEN = [['s1_bruecke', 0], ['s2_nebel', 54], ['s3_laster', 80], ['s4_wald', 142], ['s5_baustelle', 178], ['s6_dach', 206], ['s7_bucht', 224], ['s_auto', 0]];
// Weg aus Geschwindigkeiten: fahrweg(y0, t0, [[t, v], …]) → {y(t), v(t), a(t)}; zwischen den Stützen weich, vor der ersten und nach der letzten gleichmäßig
export function fahrweg(y0, t0, S) {const D = .01, n = Math.round((S[S.length - 1][0] - S[0][0]) / D) + 1, T0 = S[0][0], v = t => {if (t <= S[0][0]) return S[0][1]; let i = 0; while (i < S.length - 1 && t > S[i + 1][0]) i++; if (i >= S.length - 1) return S[S.length - 1][1]; return S[i][1] + (S[i + 1][1] - S[i][1]) * ss(S[i][0], S[i + 1][0], t);}, Y = new Float64Array(n + 1); for (let i = 1; i <= n; i++) Y[i] = Y[i - 1] + v(T0 + (i - .5) * D) * D;
  const roh = t => {const q = (t - T0) / D; if (q <= 0) return q * D * S[0][1]; if (q >= n) return Y[n] + (q - n) * D * S[S.length - 1][1]; const i = Math.floor(q); return Y[i] + (Y[i + 1] - Y[i]) * (q - i);}, k = y0 - roh(t0); return {y: t => k + roh(t), v, a: t => (v(t + .02) - v(t - .02)) / .04};}
// Rotes Auto (Mittelpunkt, Weltmaß): zieht im Wald an uns vorbei, bremst vor dem Reh, fährt in der Baustelle nach links hinüber und davon
const aw = fahrweg(139, 31.55, [[30.6, 9.4], [32.75, 9.4], [34.15, 0], [35.25, 0], [37.0, 5.0], [41.9, 5.3], [44.4, 14.5]]);
export const AUTO = {von: 29.5, bis: 50.5, y: aw.y, v: aw.v, a: aw.a, x: t => 1.75 - 3.55 * ss(169, 189, aw.y(t)), gier: t => {const d = .02; return Math.atan2(AUTO.x(t + d) - AUTO.x(t - d), Math.max(.02, aw.y(t + d) - aw.y(t - d)));}, bremse: t => ss(32.72, 32.8, t) * (1 - ss(35.2, 35.35, t)), blinkt: t => t > 37.9 && t < 42.3 && ((t - 37.9) / .68 % 1) < .52}; // gier > 0 = nach rechts
// Laster mit dem A (Bezug: hintere Stoßstange, Mitte, Weltmaß). Fahrt 1 vor uns her, Fahrt 2 rollt vor der Brücke in die Haltebucht
const l1 = fahrweg(75.4, 21.2, [[18, 6], [30, 6]]), l2 = fahrweg(213, 60, [[47.2, 7.5], [48.6, 6.6], [51.3, 0]]);
export const LASTER = {lang: 9.6, breit: 2.55, eins: {von: 17.5, bis: 28.4, y: l1.y, v: l1.v, a: l1.a, x: () => 1.85, gier: () => 0}, zwei: {von: 46.4, bis: L, y: l2.y, v: l2.v, a: l2.a, x: t => 1.85 + 3.75 * ss(196, 212.5, l2.y(t)), gier: t => {const d = .02; return Math.atan2(LASTER.zwei.x(t + d) - LASTER.zwei.x(t - d), Math.max(.02, l2.y(t + d) - l2.y(t - d)));}}};
const STD = {E: 3.3, kegel: .34, dx: 0, dy: 0, dz: 0, blau: 1, abend: 1, regen: 1};
// Stützen: [t, x, y, z, az, ho, breite, abstand, blende, {E, kegel, dx, dy, dz, blau, abend, regen}]. Ziel (x, y, z); Kamera steht im Abstand davon: az = 0 schaut nach +y (Fahrtrichtung), az < 0 steht links und schaut nach rechts, az > 0 steht rechts; ho = Höhenwinkel; breite = Bildbreite am Ziel in m.
// Übergaben zwischen den Stationen in WELTMASS. Sie gehören niemandem allein: Die Station davor und die danach richten sich danach, geändert werden sie nur nach Absprache.
export const UEBERGABE = [
  [12.10, 1.5, 47, 1.7, -3, 6, 8.5, 13.5, .02],
  [19.95, 1.6, 74, 1.8, -4, 6, 8, 13, .02],
  [27.55, 2.2, 139, 1.7, -5, 5, 8, 12.5, .02],
  [36.55, 1.7, 172, 1.7, -2, 7, 9, 14, .02],
  [43.05, .6, 203.5, 2.4, 0, 5, 9, 13.5, .02],
  [49.20, 3.6, 222, 1.7, -4, 6, 8, 12, .02],
  [53.80, 2.5, 239.2, 2.0, 9, 1.8, 6.6, 11.0, .014]];
export function kamerafahrt(M) {
  const zeile = (k, y0) => {const o = {...STD, ...(k[9] || {})}; return [k[0], k[1], k[2] + y0, k[3], k[4], k[5], Math.log(k[6]), Math.log(k[7]), Math.log(Math.max(1e-4, k[8] ?? .02)), o.E, o.kegel, o.dx, o.dy, o.dz, o.blau, o.abend, o.regen];};
  const K = UEBERGABE.map(k => zeile(k, 0)); M.forEach((m, i) => (m && m.kamera || []).forEach(k => K.push(zeile(k, STATIONEN[i][1] + (i === 0 && k[0] > L / 2 ? P : 0))))); K.sort((a, b) => a[0] - b[0]);
  const n = K.length, C = K[0].length; for (let i = 1; i < n; i++) if (K[i][0] - K[i - 1][0] < .02) throw new Error('Kamerastützen zu dicht oder doppelt bei ' + K[i][0]);
  const rund = i => {const k = Math.floor(i / n), j = i - k * n, q = [...K[j]]; q[0] += k * L; q[2] += k * P; return q;}, steig = (i, c) => {const a = rund(i - 1), b = rund(i), d = rund(i + 1), h = b[0] - a[0], g = d[0] - b[0], u = (b[c] - a[c]) / h, v = (d[c] - b[c]) / g; if (u * v <= 0) return 0; const w1 = 2 * g + h, w2 = g + 2 * h; return (w1 + w2) / (w1 / u + w2 / v);}, S = Array.from({length: n}, (_, i) => Array.from({length: C}, (_, c) => c ? steig(i, c) : 0));
  return t => {t = ((t % L) + L) % L; let i = -1; while (i + 1 < n && K[i + 1][0] <= t) i++; const a = rund(i), b = rund(i + 1), h = b[0] - a[0], u = (t - a[0]) / h, sa = S[(i + n) % n], sb = S[(i + 1) % n], v = []; for (let c = 1; c < C; c++) v.push((2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * sa[c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * sb[c]); for (const c of [5, 6, 7]) v[c] = Math.exp(v[c]); return v;};}
