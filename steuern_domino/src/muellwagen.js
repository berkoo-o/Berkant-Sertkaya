// Müllwagen als Spielzeugauto aus Klötzen: cremeweiße Kabine, runder oranger Behälter, türkises Band und türkise Seitenklötze (er lebt von Gebühren), hinten zwei Tonnen am Lift.
// Er fährt in Stadtkoordinaten nach +x auf der Spur y = 53,15 und bremst vor dem Loch in der Straße. ort(t).x ist die MITTE des Wagens, die Vorderkante liegt LANG/2 davor. Klotz 0 = Aufbau, 1 … 6 = Räder.
import {Haus} from './haus.js'; import {TUERKIS} from './plan.js'; import {MUELL_LOS, LOS, zur, cl, s5} from './zeit.js';
export const LANG = 8.6, SPUR = 53.15, BODEN = -0.06, START = -12, HALT = 14.1 - LANG / 2;      // START: Heck bei −16,3, denn die Dominokette steht bei x −18 … −16,9
const RAD = 0.5, PI = Math.PI, O = '#e88a2a', O2 = '#d1761c', C = '#f1e9da', C2 = '#e6dac4', A = '#3c444d', G = '#4e6a7c';
export function bauen() {
  const h = new Haus('muellwagen'), a = h.stein('box', [6.9, 1.1, 0.5], [0.1, 0, 0.62], {farbe: A, g: 'aufbau'}), d = (f, s, p, o) => h.deko(a, f, s, p, o);
  // Behälter: türkises Band, gerade Seiten für die Schrift, runde Decke mit Rippen
  const X = -0.37, L = 5.44; d('box', [L + 0.06, 2.5, 0.34], [X, 0, 1.12], {farbe: TUERKIS}); d('box', [L, 2.4, 1.14], [X, 0, 1.46], {farbe: O, rund: 0.02}); d('halb', [L, 2.4, 0.74], [X, 0, 2.56], {farbe: O, rund: 0.03});
  d('box', [L + 0.04, 2.45, 0.08], [X, 0, 2.53], {farbe: C}); for (const x of [-2.5, -0.37, 1.76]) d('halb', [0.2, 2.48, 0.79], [X + 0.37 + x, 0, 2.56], {farbe: O2, rund: 0.03});
  for (const s of [-1, 1]) h.schild(a, {text: 'MÜLLABFUHR', farbe: '#fffaf0', gross: 1.02, sperr: 0.02}, [5.2, 0.98], [X, s * 1.222, 1.995], {glut: 0.3, dreh: [0, 0, s > 0 ? PI : 0]});
  // Heck: Schüttung mit runder Haube, dunkle Öffnung, Lift mit zwei Tonnen
  d('box', [0.62, 2.36, 1.52], [-3.4, 0, 1.08], {farbe: O2, rund: 0.05}); d('halb', [0.62, 2.36, 0.5], [-3.4, 0, 2.56], {farbe: O2, rund: 0.05}); d('box', [0.1, 1.9, 0.72], [-3.7, 0, 1.76], {farbe: A, mat: 'matt'}); d('box', [0.14, 2.1, 0.12], [-3.74, 0, 1.6], {farbe: C2});
  for (const [y, f] of [[-0.6, '#e9b949'], [0.6, '#3f6fa3']]) {d('box', [0.46, 0.72, 0.92], [-4.02, y, 0.52], {farbe: '#59636e', rund: 0.07}); d('box', [0.54, 0.82, 0.12], [-4.03, y, 1.44], {farbe: f, rund: 0.04}); d('zyl', [0.2, 0.2, 0.62], [-4.14, y, 0.19], {farbe: A, dreh: [PI / 2, 0, 0]});}
  // Kabine: große Scheiben, Tür, Spiegel, Stoßfänger, Scheinwerfer, gelbe Rundumleuchten
  const K = 3.4; d('box', [0.16, 1.9, 1.6], [2.44, 0, 1.12], {farbe: A}); d('box', [1.7, 2.36, 2.44], [K, 0, 0.44], {farbe: C, rund: 0.2}); d('box', [1.74, 2.42, 0.34], [K, 0, 1.12], {farbe: TUERKIS, rund: 0.06});
  d('box', [0.1, 2.02, 1.06], [4.22, 0, 1.6], {farbe: G, mat: 'glas', rund: 0.05}); d('box', [0.2, 2.44, 0.42], [4.2, 0, 0.42], {farbe: A, rund: 0.07}); d('box', [0.3, 2.1, 0.12], [4.16, 0, 2.74], {farbe: O});
  for (const s of [-1, 1]) {d('box', [1.12, 0.1, 0.94], [K + 0.06, s * 1.16, 1.64], {farbe: G, mat: 'glas', rund: 0.05}); d('box', [1.12, 0.06, 0.5], [K + 0.06, s * 1.17, 0.56], {farbe: C2}); d('box', [0.3, 0.08, 0.07], [K - 0.28, s * 1.2, 0.94], {farbe: A}); d('box', [0.5, 0.12, 0.1], [K + 0.06, s * 1.17, 0.42], {farbe: A});
    d('box', [0.12, 0.2, 0.6], [4.12, s * 1.36, 1.72], {farbe: A, rund: 0.05}); d('box', [0.06, 0.4, 0.2], [4.285, s * 0.86, 0.6], {farbe: '#fff3d6', mat: 'licht', glut: 0.9}); d('zyl', [0.3, 0.3, 0.08], [3.3, s * 0.78, 2.87], {farbe: A}); d('zyl', [0.24, 0.24, 0.2], [3.3, s * 0.78, 2.94], {farbe: '#f2b63a', mat: 'licht', glut: 0.8, rund: 0.06});
    for (const x of [-0.27, 0.82]) d('box', [1.05, 2.4, 0.66], [x, 0, 0.44], {farbe: TUERKIS}); d('box', [0.1, 0.44, 0.6], [-3.32, s * 0.98, 0.42], {farbe: A});}
  // sechs Räder als eigene Körper: Reifen, cremefarbene Felge, fünf Löcher (damit man das Drehen sieht), Nabe
  for (const x of [1.95, -1.5, -2.64]) for (const s of [-1, 1]) {const q = {dreh: [PI / 2, 0, 0]}, z = (r, b, y, f, dx = 0, dz = 0) => [[2 * r, 2 * r, b], [x + dx, s * y, RAD + dz - b / 2], {farbe: f, ...q}], [m, p, o] = z(RAD, 0.4, 1.0, A), k = h.stein('zyl', m, p, {...o, g: 'rad', rund: 0.07});
    h.deko(k, 'zyl', ...z(0.31, 0.06, 1.195, C)); h.deko(k, 'zyl', ...z(0.1, 0.1, 1.215, O2)); for (let i = 0; i < 5; i++) {const w = i / 5 * 2 * PI; h.deko(k, 'zyl', ...z(0.055, 0.04, 1.222, A, Math.cos(w) * 0.205, Math.sin(w) * 0.205));}}
  return h;}

// ---------- Fahrt ----------
const T0 = MUELL_LOS, TA = 1.4, TB = LOS.strasse + 0.1, DB = 0.5, V = (HALT - START) / (TA / 2 + (TB - T0 - TA) + DB / 2), Z = zur(5);      // weich anfahren (TA), gleichmäßig rollen, ab TB in DB Sekunden scharf bis zum Stand
const tempo = t => {if (t <= T0 || t >= TB + DB) return 0; const u = cl((t - T0) / TA), b = cl((t - TB) / DB); return V * u * u * (3 - 2 * u) * (1 - b);};
const weg = t => {const u = cl((t - T0) / TA), b = cl((t - TB) / DB); return V * (TA * (u ** 3 - u ** 4 / 2) + Math.max(0, Math.min(t, TB) - T0 - TA) + DB * (b - b * b / 2));};
// Nicken: Feder mit Dämpfung, angeregt von der Beschleunigung, einmal vorab gerechnet (jedes Bild bleibt von der Reihenfolge unabhängig)
const DT = 1 / 400, NICK = (() => {const N = [], w = 2 * PI * 1.75, z = 0.2, k = 0.0034; let p = 0, v = 0; for (let t = T0; t < TB + 5; t += DT) {const a = (tempo(t + DT) - tempo(t)) / DT; v += (w * w * (-k * a - p) - 2 * z * w * v) * DT; p += v * DT; N.push(p);} return N;})();
const nick = t => {const u = (t - T0) / DT; if (u <= 0 || u >= NICK.length - 1) return 0; const i = Math.floor(u); return NICK[i] + (NICK[i + 1] - NICK[i]) * (u - i);};
export function ort(t) {const s = weg(t) * (t <= Z[0] ? 1 : 1 - s5(Z[0], Z[1], t)); return {x: START + s, y: SPUR, az: 0, nick: t < Z[0] ? nick(t) : 0};}
export function pose(o, t) {const {x, y, nick: n} = ort(t), c = Math.cos(n), s = Math.sin(n), hy = Math.sin(n / 2), hw = Math.cos(n / 2), w = (x - START) / RAD, q = (win, [a, b, c2, d]) => {const e = Math.sin(win / 2), f = Math.cos(win / 2); return {x: f * a + e * c2, y: f * b + e * d, z: f * c2 - e * a, w: f * d - e * b};};      // Drehung um die Querachse mal Ausgangslage
  o.h.K.forEach((k, i) => {const [a, b, z] = k.p; if (i) o.setze(i, [x + a, y + b, BODEN + z], q(w, k.q)); else o.setze(0, [x + c * a + s * (z - RAD), y + b, BODEN + RAD - s * a + c * (z - RAD)], {x: 0, y: hy, z: 0, w: hw});}); o.auf();}
