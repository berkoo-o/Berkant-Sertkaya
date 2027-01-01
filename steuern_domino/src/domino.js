// Die Dominokette der Steuern: rote Steine mit €-Zeichen laufen von der Staatskasse zu jedem Haus, das von Steuern lebt, und zum Schluss zurück zur Kasse. Reine Rechnung (Node und Browser).
// Jeder Zustand hängt nur von der Videozeit ab: front(r, t) = wie weit die Welle in Strecke r ist (Steinnummer als Kommazahl), daraus folgen alle Winkel ohne Durchdringen (jeder Stein lehnt am nächsten).
import * as THREE from 'three'; import * as Z from './zeit.js'; import {LOCH} from './plan.js';
export const HO = 2.1, BR = 1.08, DI = 0.34, AB = 1.0;            // Höhe, Breite, Dicke, Abstand
const {LOS} = Z, SP = AB - DI, TH0 = Math.asin(SP / HO), PI = Math.PI;
// Strecken: [Name, Elternstrecke, Punkte, Zeitstützen [Anteil der Länge, Videozeit], Winkel des letzten Steins beim Treffer (Grad), danach]
const S = [
  ['A', null, [[13.4, -18.6], [10.6, -16.4], [6.6, -14.4], [3.2, -12.4], [1.45, -9.6], [1.3, -6.4], [1.3, -3.95]], [[0, 0.02], [1, LOS.theater]], 70, 78],
  ['B', 'A', [[7.6, -14.9], [3.0, -13.9], [-4, -13.8], [-10.4, -13.6], [-12.7, -11.4], [-12.8, -6], [-12.8, 6], [-12.7, 14], [-10.6, 17.2], [-8.0, 18.4], [-7.0, 21], [-7, 25], [-7, 29.95]], [[0, 0.42], [0.30, 2.9], [0.42, 12.4], [0.66, 16.2], [1, LOS.feuerwehr]], 70, 88],
  ['C', 'B', [[-12.8, 6], [-12.8, 14], [-12.8, 30], [-12.9, 42], [-15.4, 47], [-17.2, 51], [-17.3, 60], [-17.2, 77], [-14.6, 81.4], [-10, 82], [4, 82], [14.4, 82], [17.4, 80], [18, 76.5], [18, 68], [18, 60.1]], [[0, 14.4], [0.2, 18.8], [0.42, 31.5], [0.86, 37.6], [1, LOS.strasse]], 82, 88],
  ['D', 'C', [[10, 82], [16, 82], [20.0, 81.6], [22.0, 79], [22.1, 74], [22.1, 63.5], [23.6, 60.3], [26.5, 59.3], [33, 59.2], [35.5, 60.0], [36, 61.95]], [[0, 36.6], [0.3, 39.4], [0.62, 42.2], [1, LOS.schule]], 70, 88],
  ['E', 'D', [[22.1, 70], [22.1, 60], [22.1, 40], [22.4, 36.4], [23.9, 34.7], [25.55, 34.5]], [[0, 41.6], [0.35, 45.5], [0.65, 48.8], [1, LOS.polizei]], 70, 88],
  ['F', 'E', [[22.1, 48], [22.1, 40], [22.1, 20], [22.1, -3], [22.9, -7], [25.6, -8.8], [33, -8.9], [35.4, -8.0], [36, -6.2], [36, -4.2]], [[0, 47.4], [0.35, 50.4], [0.75, 52.4], [1, LOS.rathaus]], 70, 88],
  ['G', 'F', [[22.1, 2], [22.2, -5], [23.2, -11], [25.2, -18], [26.0, -25.5], [23.66, -31.16], [18, -33.5], [14.0, -33.0], [12.9, -31.6], [13.6, -30.4], [14.75, -31.13]], [[0, 51.9], [0.28, 55.6], [1, LOS.kasse]], 70, 80]];
S[6][2] = [[22.1, 2], [22.2, -5], [23.2, -11], [25.4, -18], [26.0, -25.5], [23.66, -31.16], [18, -33.5], [15.4, -33.2], [14.2, -32.2], [14.95, -30.8]];      // Bogen um den Platz, am Ende zur Tür der Kasse
const boden = (x, y) => {const inR = [0, 1, 2].some(k => y > 32 * k - 12.5 && y < 32 * k - 6), q = x > 14.7 && x < 21.3 && y > -12.5; return inR || q ? -0.06 : (y > -15 && y < -12.5) || [0, 1, 2].some(k => y >= 32 * k - 6 && y <= 32 * k) || (x > 13.2 && x < 22.8) || y <= -15 ? 0 : -0.02;};
export const STEINE = [], STRECKEN = {};
for (const [name, eltern, P, zeit, wEnde, wLieg] of S) {
  const k = new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(p[0], p[1], 0)), false, 'centripetal'); k.arcLengthDivisions = 800; const len = k.getLength(), n = Math.max(2, Math.round(len / AB)), R = {name, eltern, st: [], T: [], wEnde: wEnde * PI / 180, wLieg: wLieg * PI / 180, len};
  for (let i = 0; i <= n; i++) {const a = i / n, p = k.getPointAt(a), q = k.getTangentAt(Math.min(1, a + 0.35 / n)); const s = {x: p.x, y: p.y, z: boden(p.x, p.y), az: Math.atan2(q.y, q.x), nr: i, r: name, letzter: i === n};
    if (eltern && STEINE.some(o => o.r !== name && Math.hypot(o.x - s.x, o.y - s.y) < (i < 14 ? 0.92 : 0.4))) {if (i < n * 0.5) {R.vor = i + 1; continue;}} R.st.push(s); s.a = a; STEINE.push(s);}
  // Zeiten: Beginn = wenn der nächstgelegene Stein der Elternstrecke fällt, Ende = Treffer am Haus; dazwischen die Stützen
  const e = R.st[0]; let t0 = zeit[0][1]; if (eltern) {const V = STRECKEN[eltern]; let m = 1e9; V.st.forEach((o, i) => {const d = Math.hypot(o.x - e.x, o.y - e.y); if (d < m) {m = d; t0 = V.T[i + 1];}}); R.luecke = m;}
  const tE = zeit[zeit.length - 1][1], K = [[e.a, t0], ...zeit.slice(1, -1).filter(z => z[0] > e.a + 0.03 && z[1] > t0 + 0.1), [1, tE - 0.36]], zt = a => {let i = 0; while (i + 2 < K.length && K[i + 1][0] < a) i++; const [a0, x] = K[i], [a1, y] = K[i + 1]; return x + (y - x) * (a - a0) / (a1 - a0);};
  R.T = R.st.map(s => zt(s.a)); R.T.push(tE); STRECKEN[name] = R;}      // T[j] = Augenblick, in dem Stein j angestoßen wird; T[n] = Treffer am Haus
// Winkel eines Steins, der am nächsten lehnt (Tabelle über den Winkel des nächsten)
const G = (() => {const T = []; for (let i = 0; i <= 900; i++) {const w = i / 900 * PI / 2, c = Math.cos(w), s = Math.sin(w); // Rückseite des nächsten Steins: Gerade durch die hintere Unterkante des gekippten Steins
    let lo = 0, hi = PI / 2; const drin = th => {const x = HO * Math.sin(th) - AB, z = HO * Math.cos(th), qx = x * c - z * s; return qx > -DI && x * s + z * c < HO + 0.02 && z >= 0;};      // obere Vorderkante (Drehpunkt vorn unten) im Rahmen des nächsten Steins hinter dessen Rückseite?
    for (let k = 0; k < 30; k++) {const m = (lo + hi) / 2; if (drin(m)) hi = m; else lo = m;} T.push(lo);} return w => {const u = Math.min(899.999, Math.max(0, w / (PI / 2) * 900)), i = Math.floor(u); return T[i] + (T[i + 1] - T[i]) * (u - i);};})();
let _e = 0.9; for (let i = 0; i < 60; i++) _e = G(_e); export const W_ENDE = _e;
// Front der Welle: Steinnummer mit Nachkommaanteil des gerade fallenden Steins; n + x = auch der letzte liegt
export function front(name, t) {const R = STRECKEN[name], n = R.st.length, z = Z.zur({A: 0, B: 2, C: 3, D: 4, E: 3, F: 1, G: 0}[name]);
  const vor = t => {if (t <= R.T[0]) return 0; if (t >= R.T[n]) return n + Math.min(1, (t - R.T[n]) / 0.22); let lo = 0, hi = n; while (hi - lo > 1) {const m = (lo + hi) >> 1; if (R.T[m] <= t) lo = m; else hi = m;} const d = Math.min(R.T[lo + 1] - R.T[lo], 0.34); return lo + Math.max(0, (t - (R.T[lo + 1] - d)) / d);};
  if (t <= z[0]) return vor(t); if (t >= z[1]) return 0; const u = (t - z[0]) / (z[1] - z[0]); return vor(z[0]) * (1 - u * u * (3 - 2 * u));}
export function winkel(name, p) {const R = STRECKEN[name], n = R.st.length, W = new Float64Array(n), j = Math.floor(p), f = p - j; if (p <= 0) return W;
  let i; if (j >= n) {W[n - 1] = R.wEnde + (R.wLieg - R.wEnde) * Math.min(1, p - n); i = n - 2;} else {W[j] = (j === n - 1 ? R.wEnde : TH0) * Math.pow(f, 1.9); i = j - 1;}
  for (; i >= 0; i--) W[i] = Math.max(G(W[i + 1]), 0); return W;}
// Lage eines Steins bei Winkel w: gedreht um die vordere Unterkante (in Laufrichtung). Rückgabe Mitte und Drehung
const Qz = new THREE.Quaternion(), Qy = new THREE.Quaternion(), ZA = new THREE.Vector3(0, 0, 1), YA = new THREE.Vector3(0, 1, 0);
export function lage(s, w, p = new THREE.Vector3(), q = new THREE.Quaternion()) {Qz.setFromAxisAngle(ZA, s.az); Qy.setFromAxisAngle(YA, w); q.copy(Qz).multiply(Qy); p.set(-DI / 2, 0, HO / 2).applyAxisAngle(YA, w); p.x += DI / 2; p.applyAxisAngle(ZA, s.az); p.x += s.x; p.y += s.y; p.z += s.z; return {p, q};}
export function endlage(filter) {const O = []; for (const n in STRECKEN) {const R = STRECKEN[n], W = winkel(n, R.st.length + 1); R.st.forEach((s, i) => {if (filter(s)) O.push(lage(s, W[i]));});} return O;}
export const abstand = (x, y) => {let m = 1e9; for (const s of STEINE) m = Math.min(m, Math.hypot(s.x - x, s.y - y)); return m;};      // Entfernung zum nächsten Dominostein (Umfeld: mindestens 1,3 m frei lassen)
