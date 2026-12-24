// Eine einzige Kamerafahrt ohne Schnitt: beginnt tief an der Dominokette, folgt ihr links durch die Stadt nach hinten, rechts wieder nach vorn und endet wieder am Anfang (Bild bei t = L = Bild bei t = 0).
// werte(t) → [[x, y, z], Azimut, Höhe, Bildbreite am Ziel, Abstand, Blende]. Zwischen den Stützen weiche Kurve ohne Überschwingen (Fritsch-Carlson), rundum geschlossen.
import * as Z from './zeit.js'; const {ort} = await import('./rtw.js').catch(() => ({ort: () => ({x: 9, y: 45})}));
const {B, E, L, LOS} = Z, F = LOS.feuerwehr, S = LOS.schule, P0 = LOS.polizei, R = LOS.rathaus, K = LOS.kasse, X = LOS.strasse;
//   Zeit, Ziel x, y, z, Azimut, Höhe, Breite, Abstand, Blende
export const PKT = [
  [0, 2.6, -7.4, 3.0, -15, 18.5, 24.5, 56, 0.28],                               // tief über der Kette, Theater dahinter
  [LOS.theater + 0.2, 1.4, -4.6, 3.2, -19, 19.5, 22, 64, 0.35],
  [E('steuer') + 0.2, 1.0, -3.4, 3.4, -23, 21, 22.5, 84, 0.5],
  [E('frage') - 0.5, 2.4, -6.0, 3.0, -25, 22, 26, 98, 0.6],
  [B('lohn') + 1.15, 8.7, -30.0, 2.75, -30, 19, 10.4, 110, 1.0],
  [E('lohn') - 0.05, 8.8, -30.1, 2.8, -30, 19, 9.6, 110, 1.0],
  [B('kasse') + 0.8, 17.2, -25.6, 4.6, -28.5, 21, 18.4, 110, 0.8],
  [E('kasse') + 0.05, 17.2, -25.4, 4.6, -28, 21, 19, 110, 0.8],
  [B('theater') + 0.55, 6.6, -9, 4.4, -25, 21.5, 29, 110, 0.7],
  [B('theater') + 1.7, 0.2, 3, 4.2, -22, 23, 22.6, 110, 0.7],
  [E('theater') + 0.2, 0, 3.4, 4.0, -20, 23.5, 21.6, 110, 0.7],
  [F - 0.7, 0.6, 34.6, 5.8, -28, 22, 26.4, 110, 0.7],
  [E('feuer') + 0.45, 1.8, 34.4, 4.6, -30, 24, 24, 110, 0.7],
  [Z.RTW_LOS + 0.9, 8.2, 30.2, 2.4, -31, 25.5, 17.5, 110, 0.8],
  [E('warum') - 0.1, 12, 34, 2.4, -31, 25.6, 16, 110, 0.8],
  [B('kassen') + 1.6, 16, 44, 2.6, -31, 25.3, 21, 110, 0.8],
  [B('klinik') - 0.2, 9.6, 58.5, 3.0, -31, 25, 18.5, 110, 0.8],
  [B('klinik') + 1.3, 1.4, 66.6, 6.6, -30, 23, 27, 110, 0.7],
  [E('klinik') - 0.3, 0.6, 66.6, 6.6, -30, 23, 26.4, 110, 0.7],
  [B('muell') + 0.75, -5.6, 55, 1.0, -30, 25, 20.5, 110, 0.8],
  [E('muell') - 0.3, 6.6, 55.6, 1.8, -30, 25.5, 19.5, 110, 0.8],
  [X - 0.2, 14.4, 56, 1.6, -30, 28, 18.6, 110, 0.8],
  [E('strasse') - 0.45, 16.4, 55, 0.6, -31, 30, 15.6, 110, 0.8],
  [E('strasse') + 0.3, 25.5, 60, 3.2, -31, 26, 24, 110, 0.8],
  [S + 0.7, 36, 66.4, 4.9, -29, 23, 23.6, 110, 0.7],
  [E('schule') - 1.55, 36, 66.4, 4.3, -27.5, 21.5, 18.8, 110, 0.7],
  [E('schule') - 0.1, 36, 66.4, 4.5, -28, 23, 23, 110, 0.7],
  [P0 + 0.6, 34.2, 34.6, 5.2, -30, 23, 26.5, 110, 0.7],
  [E('polizei') + 0.05, 34.6, 31, 5.4, -30, 23, 27, 110, 0.6],
  [R + 1.0, 35.4, 2.6, 6.8, -29, 21.5, 26, 110, 0.6],
  [E('rathaus') + 1.0, 33.4, -1.2, 4.2, -29, 24, 24.4, 110, 0.7],
  [B('antwort') + 0.9, 22.4, -20, 3.6, -30, 24, 24.5, 110, 0.7],
  [K - 0.4, 17.6, -26.4, 3.9, -30, 23.5, 20.4, 110, 0.7],
  [E('antwort') + 0.15, 17.2, -27.2, 3.4, -31, 23.5, 18.6, 105, 0.7],
  [B('welches') + 1.7, 17.6, 12, 2.0, -31, 33, 70, 96, 0.15],
  [B('welches') + 2.7, 16.4, 9, 2.2, -29.5, 31.5, 65, 92, 0.15],
  [L - 1.35, 9.8, -5, 2.6, -21, 23.5, 36, 68, 0.2]];
const G = PKT.map(p => [p[0], p[1], p[2], p[3], p[4], p[5], Math.log(p[6]), Math.log(p[7]), p[8]]), n = G.length;
for (let i = 1; i < n; i++) if (G[i][0] <= G[i - 1][0]) throw new Error('Kamerastützen nicht aufsteigend: ' + i + ' ' + G[i][0]);
const rund = i => {const k = Math.floor(i / n), j = i - k * n; return [G[j][0] + k * L, ...G[j].slice(1)];};
const steig = (i, c) => {const a = rund(i - 1), b = rund(i), d = rund(i + 1), h = b[0] - a[0], g = d[0] - b[0], u = (b[c] - a[c]) / h, v = (d[c] - b[c]) / g; if (u * v <= 0) return 0; const w1 = 2 * g + h, w2 = g + 2 * h; return (w1 + w2) / (w1 / u + w2 / v);};
const M = Array.from({length: n + 1}, (_, i) => Array.from({length: 9}, (_, c) => c ? steig(i, c) : 0));
export function werte(t) {t = ((t % L) + L) % L; let i = 0; while (i + 1 < n && G[i + 1][0] <= t) i++; const a = rund(i), b = rund(i + 1), h = b[0] - a[0], u = (t - a[0]) / h, v = [0];
  for (let c = 1; c < 9; c++) v[c] = (2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * M[i][c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * M[i + 1][c];
  const f0 = Z.RTW_LOS + 0.2, f1 = B('klinik') + 0.4, k = Z.s5(f0, f0 + 1.5, t) * (1 - Z.s5(f1 - 1.3, f1, t)); if (k > 0) {const o = ort(t); v[1] += k * (o.x - v[1]); v[2] += k * (o.y + 0.8 - v[2]); v[3] += k * (2.0 - v[3]);}      // dem Rettungswagen nach
  return [[v[1], v[2], v[3]], v[4], v[5], Math.exp(v[6]), Math.exp(v[7]), v[8]];}
