// Zeitplan des Videos (Sekunden ab Videobeginn), läuft in Node und im Browser. Alles hängt an Toms Sätzen (gleiche Aufnahme wie ohnesteuern/).
//   B('theater'), E('theater') = Beginn, Ende eines Satzes · L = Länge (31 Takte bei 110 BPM, nahtloser Loop) · KARTE.theater(t) = Sekunde im Einsturz zur Videozeit t (samt Zeitlupe und Rückwärtslauf)
export const SATZ = {steuer: [0.04, 3.017], frage: [3.48, 5.244], lohn: [5.72, 10.23], kasse: [10.56, 11.882], theater: [12.36, 16.035], feuer: [16.44, 21.851], rtw: [23.302, 25.775], warum: [26.302, 27.42],
  kassen: [27.919, 31.844], klinik: [32.262, 34.337], muell: [34.702, 38.009], gerettet: [38.409, 39.4], nein: [40.718, 41.42], strasse: [41.691, 43.787], schule: [44.131, 50.392], polizei: [51.591, 53.149],
  rathaus: [53.521, 55.567], antwort: [56.964, 61.517], welches: [62.284, 65.898], denn: [66.3, 67.596]};
export const TAKT = 240 / 110, L = 31 * TAKT, FPS = 50, N = Math.round(L * FPS);
export const B = n => SATZ[n][0], E = n => SATZ[n][1];
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, s5 = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10);};
const _r0 = B('welches') + 0.95;                                   // „… zuerst wieder auf“: alles läuft zurück
export const zur = (i, n = 6) => {const d = Math.max(2.6, L - 0.45 - _r0); return [_r0 + i * 0.16, _r0 + i * 0.16 + d - (n - 1) * 0.16];};
export const R0 = _r0;
// stückweise lineare Zuordnung Videozeit → Sekunde im Einsturz. P = [[t, tau], …]; davor heil, danach steht tau. z = [t0, t1]: dort läuft alles weich bis tau = 0 zurück
export function Karte(P, z) {
  const vor = t => {if (t <= P[0][0]) return 0; if (t >= P[P.length - 1][0]) return P[P.length - 1][1]; let i = 0; while (P[i + 1][0] < t) i++; const [a, x] = P[i], [b, y] = P[i + 1]; return x + (y - x) * (t - a) / (b - a);};
  const f = t => {if (t <= z[0]) return vor(t); if (t >= z[1]) return 0; const u = (t - z[0]) / (z[1] - z[0]); return vor(z[0]) * (1 - u * u * (3 - 2 * u));};
  f.P = P; f.z = z; f.ende = P[P.length - 1][1];
  f.geburt = tau => {for (let i = 0; i + 1 < P.length; i++) {const [a, x] = P[i], [b, y] = P[i + 1]; if (y > x && tau <= y) return a + (b - a) * Math.max(0, tau - x) / (y - x);} return P[P.length - 1][0] + tau - P[P.length - 1][1];};
  f.zurueck = t => t > z[0]; return f;}
// ---------- Ereignisse: Beginn (tau = 0) ist jeweils der Augenblick, in dem der letzte Dominostein die roten Steine des Hauses trifft ----------
export const LOS = {theater: 1.30, feuerwehr: B('feuer') + 2.35, strasse: E('gerettet') + 0.12, schule: B('schule') + 0.45, polizei: B('polizei') - 0.30, rathaus: B('rathaus') + 0.05, kasse: B('antwort') + 2.6};
export const KARTE = {
  theater: Karte([[LOS.theater, 0], [LOS.theater + 3.0, 3.0], [B('theater') + 0.45, 3.45], [B('theater') + 6.6, 9.6]], zur(0)),      // Säulenfront fällt auf „Steuern“; der Saal wartet (fast angehalten), bis Tom vom Theater spricht
  feuerwehr: Karte([[LOS.feuerwehr, 0], [LOS.feuerwehr + 9, 9]], zur(2)),
  strasse: Karte([[LOS.strasse, 0], [LOS.strasse + 5, 5]], zur(5)),
  schule: Karte([[LOS.schule, 0], [LOS.schule + 1.75, 1.75], [E('schule') - 1.3, 2.05], [E('schule') + 5.7, 9.05]], zur(4)),          // Vorderwand fällt, Blick in die Klassen in Zeitlupe, dann bricht die Mitte
  polizei: Karte([[LOS.polizei, 0], [LOS.polizei + 9, 9]], zur(3)),
  rathaus: Karte([[LOS.rathaus, 0], [LOS.rathaus + 9, 9]], zur(1))};
export const RTW_LOS = B('rtw') - 0.55, MUELL_LOS = B('muell') - 0.2, FOLGEN = [E('klinik') - 0.2, E('klinik') + 3.6];
