// Strecke: Orte der Wandabschnitte (Weltmaß x in dm, die Wand ist nach P = 504 geschlossen), Licht je Abschnitt und die Kamerafahrt durch alle Stationen.
import {P} from './wand.js'; import {L} from './zeit.js';
// [Modul, Mitte x0, Höhe z0 des örtlichen Nullpunkts, halbe Breite]; Boden örtlich bei −36 − z0
export const STATIONEN = [['w1_garderobe', 0, 0, 31], ['w2_fuenfte', 64, -15, 33], ['w3_aerzte', 118, -15, 21], ['w4_op', 171, -15, 32], ['w5_strasse', 229, -15, 26], ['w6_kunden', 277, -15, 22], ['w7_wohnungen', 319, -15, 20], ['w8_staat', 378, -15, 39], ['w9_waage', 445, -15, 28]];
// Lichtfarbe je Abschnitt: key = Hauptlicht, fuell = weiches Raumlicht (Faktoren auf die Grundwerte), fenster = Fensterschatten 0…1
export const LICHTER = [
  {key: [1, 1, 1], fuell: [1, 1, 1]}, {key: [1.18, 1.05, .86], fuell: [1.05, 1, .92]}, {key: [.86, .97, 1.12], fuell: [1.25, 1.35, 1.45]}, {key: [.84, 1, 1.06], fuell: [1.15, 1.3, 1.32]}, {key: [1.12, 1, .84], fuell: [1.05, 1.05, 1.05]},
  {key: [1.26, 1.06, .80], fuell: [1.1, 1.12, 1.2], fenster: 1}, {key: [1.16, 1.02, .82], fuell: [1, 1, .95]}, {key: [.96, .95, .94], fuell: [1.1, 1.12, 1.15]}, {key: [1.12, 1, .82], fuell: [.9, .92, 1]}];
export const toene = () => STATIONEN.map(([, x, , b], i) => ({von: x - b, bis: x + b, ...LICHTER[i]}));
// Kamerastützen eines Moduls: [t, x, z, az, ho, breite, abstand, blende, {y, hell, lx, lz, lr}] in örtlichen Maßen. Ziel (x, y, z); az < 0: Kamera steht links vom Ziel und schaut nach rechts die Wand entlang; ho > 0: von oben;
// breite = Bildbreite am Ziel in dm (Bildhöhe = 1,78 × breite); abstand = Kamera zum Ziel; blende = Linsenradius in dm; hell = Belichtung; lx, lz = Lichtkreis verschieben (in Bildbreiten), lr = dessen Größe.
// Zwischen den Stützen läuft eine glatte Kurve ohne Überschwingen. Eine Koordinate, die von einer Stütze zur nächsten gleich bleibt, steht wirklich still.
const STD = {y: 0, hell: 1, lx: 0, lz: .04, lr: 1};
export function kamerafahrt(M) {
  const K = []; M.forEach((m, i) => (m && m.kamera || []).forEach(k => {const o = {...STD, ...(k[8] || {})}, [, x0, z0] = STATIONEN[i], dx = i === 0 && k[0] > L / 2 ? P : 0; K.push([k[0], k[1] + x0 + dx, k[2] + z0, k[3], k[4], Math.log(k[5]), Math.log(k[6]), k[7], o.y, o.hell, o.lx, o.lz, o.lr]);})); K.sort((a, b) => a[0] - b[0]);
  if (!K.length) K.push([0, 0, 0, 0, 0, Math.log(50), Math.log(92), .3, 0, 1, 0, .04, 1]); const n = K.length, C = K[0].length; for (let i = 1; i < n; i++) if (K[i][0] <= K[i - 1][0]) throw new Error('Kamerastützen nicht aufsteigend bei ' + K[i][0]);
  const rund = i => {const k = Math.floor(i / n), j = i - k * n, q = [...K[j]]; q[0] += k * L; q[1] += k * P; return q;}, steig = (i, c) => {const a = rund(i - 1), b = rund(i), d = rund(i + 1), h = b[0] - a[0], g = d[0] - b[0], u = (b[c] - a[c]) / h, v = (d[c] - b[c]) / g; if (u * v <= 0) return 0; const w1 = 2 * g + h, w2 = g + 2 * h; return (w1 + w2) / (w1 / u + w2 / v);}, S = Array.from({length: n}, (_, i) => Array.from({length: C}, (_, c) => c ? steig(i, c) : 0));
  return t => {t = ((t % L) + L) % L; let i = -1; while (i + 1 < n && K[i + 1][0] <= t) i++; const a = rund(i), b = rund(i + 1), h = b[0] - a[0], u = (t - a[0]) / h, sa = S[(i + n) % n], sb = S[(i + 1) % n], v = []; for (let c = 1; c < C; c++) v.push((2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * sa[c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * sb[c]); v[4] = Math.exp(v[4]); v[5] = Math.exp(v[5]); return v;};}
