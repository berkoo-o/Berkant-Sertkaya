// Station 3: Kamerafahrt, geführt im Maß des fahrenden Lasters (y = 0 am Heck), damit Tafel und Abstand nicht pumpen.
// Zeile: t, Ziel x, Ziel y vom Heck aus, Ziel z, az, ho, breite, abstand, blende, E, kegel, dz, regen
import {LASTER} from './strecke.js';
const BAHN = [
  [19.95, 1.60, 6.10, 1.80, -4, 6.0, 8.00, 13.0, .020, 3.3, .34, 0, 1],
  [21.42, 1.34, .02, 2.03, -6, 3.2, 1.12, 3.10, .007, 2.7, .34, 0, 1],
  [22.45, 1.32, .02, 2.02, -10, 2.4, .84, 2.55, .005, 2.7, .34, 0, .9],
  [23.12, 1.30, .10, 1.98, -16, 2.6, 1.02, 2.68, .005, 2.7, .34, 0, .8],
  [24.05, .72, 1.30, 1.72, -31, 3.6, 4.10, 5.00, .010, 3.1, .44, 0, .45],
  [24.95, .60, 3.00, 1.35, -47, 4.2, 3.75, 4.30, .010, 3.3, .48, -.1, .35],
  [25.85, .60, 7.60, 1.72, -43, 3.6, 4.20, 4.45, .010, 3.7, .52, 0, .40],
  [26.60, 1.00, 14.0, 1.80, -26, 4.0, 5.60, 6.20, .014, 3.3, .42, 0, .8],
  [27.55, 2.20, 25.5, 1.70, -5, 5.0, 8.00, 12.5, .020, 3.3, .34, 0, 1]];
// monotone Kurve wie in strecke.js, an den Übergaben in Ruhe zum Laster; breite, abstand und blende logarithmisch
const LG = new Set([6, 7, 8]), K = BAHN.map(k => k.map((v, c) => LG.has(c) ? Math.log(v) : v)), n = K.length;
const S = K.map((_, i) => K[0].map((_, c) => {if (!c) return 0; if (i === 0 || i === n - 1) return 0; const h = K[i][0] - K[i - 1][0], g = K[i + 1][0] - K[i][0], u = (K[i][c] - K[i - 1][c]) / h, v = (K[i + 1][c] - K[i][c]) / g; if (u * v <= 0) return 0; const a = 2 * g + h, b = g + 2 * h; return (a + b) / (a / u + b / v);}));
export const bahn = t => {let i = 0; while (i < n - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], h = b[0] - a[0], u = (t - a[0]) / h; return a.map((_, c) => {if (!c) return t; const v = (2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * S[i][c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * S[i + 1][c]; return LG.has(c) ? Math.exp(v) : v;});};
export const kamera3 = y0 => {const l = []; for (let t = 20.30; t < 27.26; t += .175) {const [, x, y, z, az, ho, br, ab, bl, E, kegel, dz, regen] = bahn(t); l.push([t, x, LASTER.eins.y(t) - y0 + y, z, az, ho, br, ab, bl, {E, kegel, dz, regen}]);} return l;};
