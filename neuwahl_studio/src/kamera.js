// Kamerafahrt: eine durchgehende Fahrt durch denselben Raum, in sich geschlossen (Bild L = Bild 0 in Lage und Geschwindigkeit).
// Stützen: [t, x, y, z, az, ho, breite, abstand, blende] · Ziel (x, y, z) · az = 0 schaut in den Saal (+y), az > 0 Kamera steht rechts · ho = Höhe in Grad · breite = Bildbreite am Ziel in m · abstand Kamera–Ziel in m · blende = Linsenradius in m
import {L, wort, B, E} from '../../neuwahl/src/zeit.js';
export const KAM = [
  // 1 Saal: nah an den ersten Reihen, dann zurück in die Totale
  [0, 1.2, 4.0, 3.7, 4, 23, 12.8, 14.5, .05],
  [2.0, .2, -.6, 2.7, 2, 28, 25, 31, .05],
  [3.7, 0, -1.9, 2.4, 0, 30, 28.5, 35, .05],
  [4.75, 0, -3.2, 2.4, -2, 28, 26, 32, .05],
  // 2 Umfragen
  [6.2, -.10, -10.2, 2.42, -15, 9, 7.7, 11, .10],
  [9.15, -.05, -10.8, 2.42, -11, 10, 7.4, 11, .10],
  [10.2, 0, -11.4, 1.3, -5, 9, 4.9, 8.4, .06],
  // 3 AfD, Grüne, Linke
  [12.0, 4.9, 5.6, 2.9, -24, 25, 9.5, 14, .05],
  [12.9, 4.4, 5.3, 3.0, -18, 26, 12.4, 16.5, .05],
  [14.35, .3, -1.9, 2.4, -2, 30, 28.5, 35, .05],
  [16.9, 0, -2.2, 2.4, 2, 29, 27.5, 34, .05],
  [18.5, -3.4, 5.4, 3.6, 13, 27, 15.5, 20, .05],
  [19.7, -4.8, 3.2, 3.2, 14, 23, 13, 17, .05],
  // 4 Hürde, Kanzlersessel
  [21.0, -4.6, -8.0, 1.75, 9, 9, 7.3, 11, .10],
  [23.9, -4.5, -8.1, 1.85, 2, 8, 6.5, 10, .10],
  [25.4, 0, .4, 1.55, -9, 12, 5.6, 9.5, .10],
  [26.5, 0, .4, 1.50, -4, 10, 4.7, 8.0, .08],
  // 5 Mehrheit und Zweierbündnisse
  [28.25, 0, -3.6, 2.2, 0, 31, 27, 34, .05],
  [31.0, 0, -4.0, 2.0, 3, 30, 25.5, 32, .05],
  [33.9, 0, -4.4, 1.9, -5, 29, 24, 31, .05],
  // 6 Glaswände
  [35.6, -3.4, -8.4, 1.75, -30, 15, 9.4, 13, .09],
  [37.9, -3.3, -8.4, 1.75, -26, 14, 8.8, 12.4, .09],
  [40.2, -4.8, -8.4, 1.75, -31, 14, 9.0, 12.4, .09],
  [41.5, -4.7, -8.4, 1.75, -27, 15, 8.8, 13, .09],
  [43.4, 0, -4.2, 2.0, 0, 29, 25.5, 32, .05],
  [46.3, 0, -4.6, 1.9, 5, 30, 24, 31, .05],
  // 7 Umfragefehler, Lichtring
  [47.9, 0, -6.4, 1.3, 0, 38, 21.5, 28, .05],
  [49.0, 0, -6.2, 1.2, 0, 41, 20.5, 26, .05],
  [50.35, 0, .0, .2, -4, 61, 8.6, 15, .05],
  [51.8, 0, .05, .2, 4, 63, 8.0, 14.4, .05],
  // 8 Abstimmung, Unterschrift, Auflösung
  [53.2, 0, -1.6, 2.1, 8, 9, 6.2, 10, .10],
  [55.35, 0, -1.6, 2.15, 1, 8, 5.9, 9.6, .10],
  [56.55, 2.38, -4.66, 1.20, -8, 38, 1.42, 3.1, .018],
  [57.25, 2.42, -4.70, 1.18, -4, 36, 1.22, 2.9, .017],
  [58.55, .3, 0, 2.6, 3, 28, 24, 30, .05],
  // 9 zurück an den Anfang
  [59.9, 0, -1.5, 2.5, 5, 29, 28, 35, .05],
  [61.7, 0, -1.4, 2.5, 3, 29, 26.8, 33.5, .05]
];
// Helligkeit des Saals: tritt zurück, solange vorn etwas gezeigt wird [t, Wert]
const HELL = [[0, 1], [4.8, 1], [5.7, .42], [9.7, .42], [10.9, 1], [19.7, 1], [20.7, .50], [24.3, .46], [25.5, .30], [26.7, .34], [27.5, 1], [34.0, 1], [35.0, .80], [41.6, .80], [42.4, 1], [48.0, 1], [49.4, .55], [51.8, .55], [52.8, .40], [55.2, .40], [56.0, .55], [57.3, .75], [58.1, 1], [L, 1]];
export const saalhell = t => {t = ((t % L) + L) % L; const i = HELL.findLastIndex(h => h[0] <= t), a = HELL[i], b = HELL[i + 1] || a; const u = b === a ? 0 : (t - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * u * u * (3 - 2 * u);};
const C = KAM[0].length, K = KAM.map(k => k.map((v, c) => c >= 6 ? Math.log(Math.max(1e-4, v)) : v)), n = K.length; for (let i = 1; i < n; i++) if (K[i][0] <= K[i - 1][0]) throw new Error('Kamerastützen nicht aufsteigend bei ' + K[i][0]);
const rund = i => {const k = Math.floor(i / n), q = [...K[i - k * n]]; q[0] += k * L; return q;}, steig = (i, c) => {const a = rund(i - 1), b = rund(i), d = rund(i + 1), h = b[0] - a[0], g = d[0] - b[0], u = (b[c] - a[c]) / h, v = (d[c] - b[c]) / g; if (u * v <= 0) return 0; const p = 2 * g + h, q = g + 2 * h; return (p + q) / (p / u + q / v);}, S = Array.from({length: n}, (_, i) => Array.from({length: C}, (_, c) => c ? steig(i, c) : 0));
const roh = t => {t = ((t % L) + L) % L; let i = -1; while (i + 1 < n && K[i + 1][0] <= t) i++; const a = rund(i), b = rund(i + 1), h = b[0] - a[0], u = (t - a[0]) / h, p = S[(i + n) % n], q = S[(i + 1) % n], v = []; for (let c = 1; c < C; c++) v.push((2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * p[c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * q[c]); return v;};
// Glättung über rund ±0,3 s, damit auch die Beschleunigung nirgends springt
const G = [-4, -3, -2, -1, 0, 1, 2, 3, 4].map(j => [j * .08, Math.exp(-j * j / 7)]), GS = G.reduce((s, g) => s + g[1], 0);
export const kamera = t => {const v = new Array(C - 1).fill(0); for (const [d, g] of G) roh(t + d).forEach((x, c) => v[c] += x * g / GS); for (const c of [5, 6, 7]) v[c] = Math.exp(v[c]); return v;};
