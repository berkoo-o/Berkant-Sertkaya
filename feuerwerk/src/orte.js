// Orte im Weltmaß (Meter): x rechts (Osten), y nach vorn (Norden, zur Skyline), z oben. Die Altstadtgasse endet bei y = 17, dahinter liegt der Platz am Turm (x −20 … 13, y 17 … 62), dahinter die Hochhäuser.
import * as THREE from 'three'; import {im, wort, B, E} from './zeit.js';
export const PI = Math.PI, GR = PI / 180, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, mix = (a, b, k) => a + (b - a) * k;
// Blickrichtung: az = Grad nach rechts (0 = Norden), el = Grad nach oben
export const richtung = (az, el = 0) => V(Math.sin(az * GR) * Math.cos(el * GR), Math.cos(az * GR) * Math.cos(el * GR), Math.sin(el * GR));
export const ORTE = {
  kasten: {p: [3.17, .32, .10], b: [.40, .30]},                         // Getränkekasten im geräumten Schnee am Straßenrand, Boden z = .10
  f3: [3.10, .22, .16], f2: [3.235, .32, .16], f2a: [3.10, .42, .16],   // Fuß der Leitstäbe (Mitte des Etiketts liegt .5035 höher): F3 bleibt stehen, f2 nimmt die Kamera mit, f2a startet in Bild 0
  nem2: {p: [1.95, 1.35, .34], az: -4},                                 // zweite Packung mit „NEM: 2,4 g“ auf einer Holzkiste (Schluss)
  bat: [[-7.4, 30, 0], [-6.1, 30.1, 0], [-4.8, 30, 0]],                 // drei Batterien, Etikett schaut nach Süden (−y); 34 cm breit, 26 tief, 26 hoch
  nem: {p: [1.5, 37, 0], az: 20},                                       // Kreiselschachtel, Vorderseite schaut zur Kamera, die in Richtung az blickt
  lenkrad: {p: [8.6, 27, 1.05], az: 60}, karton: {p: [11.5, 28.7, .15], az: 60},
  vulkan: [1.0, 8.0, 0]};
// Bereiche ohne Schneewall, Laternen, Bänke usw.: [x, y, Halbmesser]; dort liegt der Boden genau auf z = 0
export const FREI = [[-6.1, 29.4, 3.0], [1.5, 36.6, 3.4], [8.6, 27.2, 2.4], [11, 28.4, 2.4], [1.0, 4.5, 1.6], [1.0, 8, 1.6]];
export const kurve = K => {const n = K.length, m = K[0].length - 1, H = [], D = Array.from({length: n}, () => []); for (let i = 0; i < n - 1; i++) H.push(K[i + 1][0] - K[i][0]); for (let c = 1; c <= m; c++) {const d = H.map((h, i) => (K[i + 1][c] - K[i][c]) / h); for (let i = 0; i < n; i++) {if (i === 0) D[i].push(d[0]); else if (i === n - 1) D[i].push(d[n - 2]); else {const a = d[i - 1], b = d[i]; if (a * b <= 0) D[i].push(0); else {const w1 = 2 * H[i] + H[i - 1], w2 = H[i] + 2 * H[i - 1]; D[i].push((w1 + w2) / (w1 / a + w2 / b));}}}}
  return t => {if (t <= K[0][0]) return K[0].slice(1); if (t >= K[n - 1][0]) return K[n - 1].slice(1); let i = 0; while (t > K[i + 1][0]) i++; const h = H[i], u = (t - K[i][0]) / h, u2 = u * u, u3 = u2 * u, o = []; for (let c = 1; c <= m; c++) o.push((2 * u3 - 3 * u2 + 1) * K[i][c] + (u3 - 2 * u2 + u) * h * D[i][c - 1] + (3 * u2 - 2 * u3) * K[i + 1][c] + (u3 - u2) * h * D[i + 1][c - 1]); return o;};};
// Flug der F2-Rakete, die die Kamera mitnimmt: Fuß des Leitstabs. Start auf „F zwei“, Zerlegung auf „Fünf“
export const T_START = im('rakete', 'zwei') + .14, T_PLATZ = B('fuenf') - .02;
const W = kurve([[0, 3.235, .32, .16], [.10, 3.237, .325, .30], [.28, 3.27, .42, 2.3], [.55, 3.6, 1.7, 9.0], [.95, 5.0, 8.5, 20.5], [1.45, 7.8, 24, 35.5], [2.05, 9.6, 40, 54], [2.65, 8.2, 55, 73], [T_PLATZ - T_START, 3.0, 70, 92]]);
export const flug = t => {const u = cl(t - T_START, 0, T_PLATZ - T_START); return V(...W(u));};
export const flugrichtung = t => {const u = cl(t, T_START + .02, T_PLATZ - .02), d = flug(u + .02).sub(flug(u - .02)); return t < T_START + .02 ? V(0, 0, 1) : d.lengthSq() < 1e-9 ? V(0, 0, 1) : d.normalize();};
export const ETIKETT = .5035;      // Höhe der Etikettmitte über dem Fuß des Leitstabs
