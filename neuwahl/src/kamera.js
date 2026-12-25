// Kamerafahrt: eine einzige geschlossene Fahrt durch den Saal (erste Stütze = letzte, gleiche Lage und Geschwindigkeit).
// Stütze: [t, x, y, z, az, ho, breite, abstand, blende]. Ziel (x, y, z) in Metern; az = 0 schaut nach +y (zu den Rängen), az < 0 steht links davon und schaut nach rechts; ho > 0 schaut von oben herab, ho < 0 hinauf;
// breite = Bildbreite am Ziel (Hochformat, Bildhöhe = breite × 1,78), blende = Linsenradius (.045 bei 17 m, Nahaufnahme etwa .006). Zwischen den Stützen glatt und ohne Überschwingen.
import {L, wort, B, E} from './zeit.js';
export const STUETZEN = [
  // Regel für alle Übersichten: Die große Anzeige steht ganz unter dem Titel (Oberkante ab etwa y 525) oder ganz über dem Bild, die Namensschilder liegen immer unter dem Titel. Durch das Titelfeld zieht die Tafel nur kurz und ohne Inhalt (anzeige.js, DUNKEL).
  // 1 Wahl: vorderste Plätze von SPD (links), Grünen und Union (rechts), dahinter der volle Saal; die Kamera gleitet über die Naht hinweg noch bis 1,9 s heran und zieht dann mit der Welle zurück
  [0, .02, 8.3, 1.62, 0, 9.4, 7.0, 7.0, .016], [1.95, .2, 8.2, 1.52, 0, 9.2, 6.1, 6.5, .015], [4.3, 0, 9.2, 4.2, 1.5, 19.6, 23.6, 16.9, .045], [5.2, 0, 9.1, 4.2, 0, 19.7, 23.2, 16.7, .045],
  // 2 Umfragen: Tisch der Stenografen
  [6.95, -2.75, 4.68, .77, -4, 60, 1.16, 2.25, .008], [8.5, -2.75, 4.68, .77, 1, 62, 1.10, 2.15, .008], [9.15, -2.75, 4.70, .77, 3, 62, 1.07, 2.1, .008], [9.85, -2.75, 4.755, .775, 5, 64, .52, 1.12, .005], [10.25, -2.75, 4.76, .78, 5, 63, .54, 1.16, .005],
  // 3 AfD (nah, während die Plätze aufsteigen; auf „rund zweihundert“ steht die Übersicht mit der Anzeige), dann Grüne und Linke
  [10.8, -2.2, 5.6, .9, -2, 42, 3.2, 4.6, .012], [11.8, 3.75, 9.7, 1.75, -18, 12.5, 8.4, 8.8, .018], [12.8, 3.9, 10.4, 2.0, -16, 13, 9.0, 9.2, .020], [14.2, 1.0, 9.3, 4.4, -8, 19.0, 23.0, 16.6, .045], [17.35, .4, 9.3, 4.45, 0, 18.6, 21.4, 16.0, .045],
  [18.4, -3.4, 10.2, 2.25, 8, 14.2, 9.8, 9.3, .024], [19.85, -3.7, 10.3, 2.25, 10, 14, 9.4, 9.1, .024],
  // 4 Hürde, Kanzlersessel
  [21.15, 0, 5.35, 1.30, -6, 11.5, 3.9, 3.5, .010], [23.8, 0, 5.35, 1.36, 4, 10.5, 3.6, 3.35, .010], [25.75, 5.45, 2.60, .98, -72, 22, 2.6, 3.0, .013], [26.7, 5.45, 2.60, 1.0, -66, 20, 2.2, 2.65, .013],
  // 5 Mehrheit, Zweierbündnisse: langsamer Bogen um die Tafel
  [28.45, .3, 9.2, 4.2, 6, 19.6, 23.8, 16.9, .045], [34.7, .2, 9.4, 4.62, -5, 17.0, 20.9, 15.8, .042],
  // 6 Glaswände (alle fünf Blöcke bleiben im Bild), Dreierbündnis: Bogen in die Gegenrichtung
  [36.6, 1.2, 9.6, 4.75, -7, 15.8, 20.6, 15.5, .042], [38.3, 1.15, 9.6, 4.75, -5, 15.8, 20.4, 15.4, .042], [40.3, -1.15, 9.6, 4.75, 5, 15.8, 20.7, 15.5, .042], [41.8, -1.1, 9.6, 4.75, 8, 15.8, 20.7, 15.5, .042], [44.6, -.6, 9.4, 4.6, 5, 17.0, 20.8, 15.8, .042], [48.4, .3, 9.2, 4.2, -5, 19.6, 23.4, 16.8, .045],
  // 7 Zeitraffer unter der Kuppel
  [50.4, 0, 13, 9.3, 0, -13, 18.6, 13.4, .040], [51.75, 0, 13, 9.5, 0, -14, 18.2, 13.2, .040],
  // 8 Urne, Unterschrift, Auflösung (die Übersicht steht, wenn die Plätze versinken)
  [53.3, 0, -1.78, 1.90, 0, 8, 1.0, 1.05, .0045], [55.45, .02, -1.78, 1.90, 0, 9.5, .94, 1.0, .0045], [56.2, .50, -1.83, 1.66, 0, 50, .50, .82, .004], [56.95, .50, -1.83, 1.66, 0, 52, .47, .80, .004], [58.3, 0, 9.2, 4.2, -2, 19.6, 23.4, 16.8, .045], [60.85, 0, 9.2, 4.15, 1, 19.6, 22.6, 16.5, .045], [62.1, 0, 8.4, 1.8, 0, 9.6, 7.9, 7.6, .017],
];
// Zwischen den Stützen laufen Standort, Blickrichtung, Brennweite und Schärfe-Entfernung je für sich (nicht das Ziel): dadurch wandert die Kamera auf einem geraden, ruhigen Weg wie an einem Kran.
const G = Math.PI / 180, blick = (az, ho) => [-Math.sin(az * G) * Math.cos(ho * G), Math.cos(az * G) * Math.cos(ho * G), -Math.sin(ho * G)];
export function kamerafahrt() {
  const K = STUETZEN.map(([t, x, y, z, az, ho, b, d, bl]) => {const r = blick(az, ho); return [t, x - r[0] * d, y - r[1] * d, z - r[2] * d, az, ho, Math.log(1080 * d / b), Math.log(d), Math.log(bl)];}), n = K.length, C = 9; for (let i = 1; i < n; i++) if (K[i][0] <= K[i - 1][0]) throw new Error('Kamerastützen nicht aufsteigend bei ' + K[i][0]);
  const rund = i => {const k = Math.floor(i / n), q = [...K[i - k * n]]; q[0] += k * L; return q;}, steig = (i, c) => {const a = rund(i - 1), b = rund(i), d = rund(i + 1), h = b[0] - a[0], g = d[0] - b[0], u = (b[c] - a[c]) / h, v = (d[c] - b[c]) / g; if (u * v <= 0) return 0; const w1 = 2 * g + h, w2 = g + 2 * h; return (w1 + w2) / (w1 / u + w2 / v);}, S = Array.from({length: n}, (_, i) => Array.from({length: C}, (_, c) => c ? steig(i, c) : 0));
  return t => {t = ((t % L) + L) % L; let i = n - 1; while (i > 0 && K[i][0] > t) i--; const a = K[i], b = rund(i + 1), h = b[0] - a[0], u = (t - a[0]) / h, sa = S[i], sb = S[(i + 1) % n], v = []; for (let c = 1; c < C; c++) v.push((2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * sa[c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * sb[c]); const [px, py, pz, az, ho] = v, f = Math.exp(v[5]), d = Math.exp(v[6]), r = blick(az, ho); return [px + r[0] * d, py + r[1] * d, pz + r[2] * d, az, ho, 1080 * d / f, d, Math.exp(v[7])];};}
