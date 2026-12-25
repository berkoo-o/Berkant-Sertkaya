// Kamerafahrt: eine einzige geschlossene Fahrt durch den Saal (erste Stütze = letzte, gleiche Lage und Geschwindigkeit).
// Stütze: [t, x, y, z, az, ho, breite, abstand, blende]. Ziel (x, y, z) in Metern; az = 0 schaut nach +y (zu den Rängen), az < 0 steht links davon und schaut nach rechts; ho > 0 schaut von oben herab, ho < 0 hinauf;
// breite = Bildbreite am Ziel (Hochformat, Bildhöhe = breite × 1,78), blende = Linsenradius (.045 bei 17 m, Nahaufnahme etwa .006). Zwischen den Stützen glatt und ohne Überschwingen.
import {L, wort, B, E} from './zeit.js';
export const STUETZEN = [
  // 1 Wahl: vorderste Plätze von SPD (links) und Union (rechts), dahinter der volle Saal; die Kamera gleitet über die Naht hinweg noch bis 1,9 s heran und zieht dann mit der Welle zurück
  [0, -.72, 8.7, 1.40, 0, 11, 6.5, 7.6, .018], [1.9, -.85, 8.4, 1.30, 0, 9.6, 5.3, 6.5, .016], [4.6, 0, 9.0, 3.84, 0, 20.5, 23.0, 16.45, .045], [5.0, -.05, 8.9, 3.7, 0, 21.5, 22.4, 16.0, .045],
  // 2 Umfragen: Tisch der Stenografen
  [6.95, -2.75, 4.75, .77, -4, 60, 1.16, 2.25, .008], [8.5, -2.75, 4.75, .77, 1, 62, 1.10, 2.15, .008], [9.75, -2.75, 4.755, .775, 5, 64, .52, 1.12, .005], [10.2, -2.75, 4.76, .78, 5, 63, .54, 1.16, .005],
  // 3 AfD, dann Grüne und Linke
  [11.75, 3.75, 9.7, 1.55, -18, 14, 7.8, 8.4, .018], [13.7, 4.1, 11.2, 2.0, -15, 15, 9.2, 9.4, .020], [16.3, 2.2, 9.6, 3.6, -7, 20.5, 21.2, 15.2, .040], [18.35, -3.4, 10.6, 1.8, 9, 21.5, 11.0, 10.2, .025], [19.75, -3.7, 10.8, 1.8, 11, 21.5, 10.6, 10.0, .025],
  // 4 Hürde, Kanzlersessel
  [21.15, 0, 5.35, 1.30, -6, 13, 3.9, 3.5, .010], [23.95, 0, 5.35, 1.36, 4, 12, 3.6, 3.35, .010], [25.75, 5.45, 2.60, .98, -72, 22, 2.6, 3.0, .013], [26.7, 5.45, 2.60, 1.0, -66, 20, 2.2, 2.65, .013],
  // 5 Mehrheit, Zweierbündnisse
  [28.45, 0, 9.0, 3.9, 0, 20.5, 23.2, 16.6, .045], [33.9, 0, 9.6, 4.0, 0, 20.5, 20.8, 15.6, .045],
  // 6 Glaswände, Dreierbündnis
  [36.3, 4.6, 11.4, 2.3, -11, 24, 12.0, 11.2, .030], [38.0, 4.5, 11.6, 2.3, -9, 25, 12.6, 11.6, .030], [40.3, -6.2, 10.6, 2.2, 12, 24, 12.4, 11.4, .030], [41.5, -6.1, 10.8, 2.2, 10, 25, 12.8, 11.7, .030], [43.9, 0, 9.6, 3.7, 0, 21, 22.6, 16.4, .045], [48.4, 0, 9.8, 3.8, 0, 20.5, 21.2, 15.8, .045],
  // 7 Zeitraffer unter der Kuppel
  [50.4, 0, 13, 9.3, 0, -13, 18.6, 13.4, .040], [51.75, 0, 13, 9.5, 0, -14, 18.2, 13.2, .040],
  // 8 Urne, Unterschrift, Auflösung
  [53.3, 0, -1.78, 1.86, 0, 13, 1.0, 1.05, .0045], [55.45, .02, -1.78, 1.86, 0, 15, .92, .98, .0045], [56.2, .50, -1.83, 1.66, 0, 50, .50, .82, .004], [57.0, .50, -1.83, 1.66, 0, 52, .47, .80, .004], [58.65, 0, 11, 2.9, 0, 17, 20.5, 15.0, .040], [59.5, 0, 11, 2.8, 0, 17, 20.0, 14.8, .040],
];
// Zwischen den Stützen laufen Standort, Blickrichtung, Brennweite und Schärfe-Entfernung je für sich (nicht das Ziel): dadurch wandert die Kamera auf einem geraden, ruhigen Weg wie an einem Kran.
const G = Math.PI / 180, blick = (az, ho) => [-Math.sin(az * G) * Math.cos(ho * G), Math.cos(az * G) * Math.cos(ho * G), -Math.sin(ho * G)];
export function kamerafahrt() {
  const K = STUETZEN.map(([t, x, y, z, az, ho, b, d, bl]) => {const r = blick(az, ho); return [t, x - r[0] * d, y - r[1] * d, z - r[2] * d, az, ho, Math.log(1080 * d / b), Math.log(d), Math.log(bl)];}), n = K.length, C = 9; for (let i = 1; i < n; i++) if (K[i][0] <= K[i - 1][0]) throw new Error('Kamerastützen nicht aufsteigend bei ' + K[i][0]);
  const rund = i => {const k = Math.floor(i / n), q = [...K[i - k * n]]; q[0] += k * L; return q;}, steig = (i, c) => {const a = rund(i - 1), b = rund(i), d = rund(i + 1), h = b[0] - a[0], g = d[0] - b[0], u = (b[c] - a[c]) / h, v = (d[c] - b[c]) / g; if (u * v <= 0) return 0; const w1 = 2 * g + h, w2 = g + 2 * h; return (w1 + w2) / (w1 / u + w2 / v);}, S = Array.from({length: n}, (_, i) => Array.from({length: C}, (_, c) => c ? steig(i, c) : 0));
  return t => {t = ((t % L) + L) % L; let i = n - 1; while (i > 0 && K[i][0] > t) i--; const a = K[i], b = rund(i + 1), h = b[0] - a[0], u = (t - a[0]) / h, sa = S[i], sb = S[(i + 1) % n], v = []; for (let c = 1; c < C; c++) v.push((2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * sa[c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * sb[c]); const [px, py, pz, az, ho] = v, f = Math.exp(v[5]), d = Math.exp(v[6]), r = blick(az, ho); return [px + r[0] * d, py + r[1] * d, pz + r[2] * d, az, ho, 1080 * d / f, d, Math.exp(v[7])];};}
