// Station 6, reine Rechnung ohne Bild: Lage der Leitung, Flugweg des Hubschraubers und Sprünge des Suchlichts. Örtliche Meter (y + 203 = Weltmaß), Winkel in Grad.
// Der Flugweg entsteht aus Tempo und Richtung, die über die Zeit aufaddiert werden: So passen Ort, Kurve, Schräglage und Nicken immer zusammen und nichts springt. Fester Punkt: 45,17 s über der Kamera (80 cm rechts davon, damit der Rumpf neben dem Titel ins Bild kommt).
import {im, cl, ss, s5} from './zeit.js';
export const H = [5.2, -1.5], ABST = 13.5, HM = 1.25;      // Hauptpfahl, Abstand der Pfähle, Größe des Hubschraubers (Rotor 13,4 m, mittlere Klasse)
const BETA = 52 * Math.PI / 180; export const U = [-Math.sin(BETA), Math.cos(BETA)], KREUZ = (s, q = 0) => [H[0] + U[0] * s + U[1] * q, H[1] + U[1] * s - U[0] * q];      // Punkt auf der Leitung: s Meter nach links vorn, q seitlich nach rechts vorn
// weiche Kurve durch Stützen [t, a, b, …], monoton, außerhalb gleichbleibend
export function kurve(S) {const n = S.length, C = S[0].length, m = S.map((_, i) => Array.from({length: C}, (_, c) => {if (!c || !i || i === n - 1) return 0; const h = S[i][0] - S[i - 1][0], g = S[i + 1][0] - S[i][0], u = (S[i][c] - S[i - 1][c]) / h, v = (S[i + 1][c] - S[i][c]) / g; if (u * v <= 0) return 0; const a = 2 * g + h, b = g + 2 * h; return (a + b) / (a / u + b / v);}));
  return t => {if (t <= S[0][0]) return S[0].slice(1); if (t >= S[n - 1][0]) return S[n - 1].slice(1); let i = 0; while (t > S[i + 1][0]) i++; const h = S[i + 1][0] - S[i][0], u = (t - S[i][0]) / h; return S[i].slice(1).map((a, k) => {const c = k + 1; return (2 * u ** 3 - 3 * u * u + 1) * a + (u ** 3 - 2 * u * u + u) * h * m[i][c] + (3 * u * u - 2 * u ** 3) * S[i + 1][c] + (u ** 3 - u * u) * h * m[i + 1][c];});};}
export const UEBER = 45.17, VON = 44.2, BIS = 50.8;
// [t, Tempo m/s, Flugrichtung (Grad nach links), Nase weiter nach links als die Flugrichtung, Höhe der Kufen, Nicken (> 0 Nase hoch)]
const FL = kurve([[44.2, 20, -2, 0, 20.4, -7], [45.17, 18.5, -1, 0, 18.6, -8], [45.6, 17.5, 10, 0, 18.2, -8], [46.0, 17, 36, 2, 18.2, -5], [46.5, 17.5, 65, 3, 18.3, -2], [47.0, 15, 72, 9, 18.6, -1], [47.6, 11, 66, 17, 18.9, -3], [48.05, 11.5, 60, 20, 19.2, -6], [48.6, 20, 56, 6, 20.5, -11], [49.4, 29, 52, 0, 24, -9], [50.8, 34, 52, 0, 30, -7]]);
const D = .005, N = Math.round((BIS - VON) / D) + 40, R = Array.from({length: N}, (_, i) => FL(VON - .05 + i * D)), G = Math.PI / 180, X = [0], Y = [0]; for (let i = 1; i < N; i++) {const v = (R[i][0] + R[i - 1][0]) / 2, a = (R[i][1] + R[i - 1][1]) / 2 * G; X.push(X[i - 1] - Math.sin(a) * v * D); Y.push(Y[i - 1] + Math.cos(a) * v * D);}
const ort = t => {const q = cl((t - VON + .05) / D, 0, N - 1.001), i = Math.floor(q), u = q - i; return [X[i] + (X[i + 1] - X[i]) * u, Y[i] + (Y[i + 1] - Y[i]) * u];}, [NX, NY] = ort(UEBER);
// FLUG(t) → [x, y, z der Kufen, Gier (links > 0), Nicken, Rollen (rechts > 0)]
export const FLUG = t => {const [v, r, q, z, n] = FL(t), [x, y] = ort(t), dr = (FL(t + .12)[1] - FL(t - .12)[1]) / .24 * G, sw = .5 * Math.sin(t * 2.1) + .3 * Math.sin(t * 3.7 + 1); return [5.4 + x - NX, -3.22 + y - NY, z, r + q, n + sw * .8, -Math.atan(v * dr / 9.81 * .33) / G + sw * 1.1];};
// ---------- Suchlicht: Pfahl 1 liegt schon im Licht, auf „Hier“ springt es zum zweiten, dann von Pfahl zu Pfahl ----------
export const T1 = im('dach', 'Kontrolle'), T2 = im('dach', 'Hier'), TV = im('dach', 'verläuft'), TG = im('dach', 'Gasleitung'), LICHTAN = 46.2;
export const SPRUNG = [[46.34, 46.66, 1], [T2 - .04, T2 + .24, 2], [TV + .27, TV + .50, 3], [TG - .04, TG + .18, 4], [TG + .42, TG + .66, 5]];
export const lage = t => {let s = .35 * ABST; for (const [a, b, k] of SPRUNG) if (t > a) {const v = k === 1 ? .35 : k - 1; s = (v + (k - v) * s5(a, b, t)) * ABST;} return s;};      // Meter auf der Leitung
export const zuender = k => {const q = SPRUNG.find(s => s[2] === k); return q ? q[0] + (q[1] - q[0]) * .72 : Infinity;};      // Zeitpunkt, zu dem Pfahl k vom Licht getroffen wird
