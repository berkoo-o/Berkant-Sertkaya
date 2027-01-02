// Wege der Fahrzeuge zwischen den Buchstabenzeilen (Karteneinheiten: x nach rechts, y nach unten). Nur Rechnung, kein three: läuft auch in Node für die Kollisionsprüfung (fuehrerschein_1_nachtfahrt_pruef.mjs).
// Die Gassen sind 19 Einheiten breit, ein Wagen 12: jede Gasse ist eine Einbahnstraße. Zeit 0 bis 8,6 s.
export const MASS = 6;   // Karteneinheiten je Meter
// Weg aus Eckpunkten mit gerundeten Ecken → Funktion s → [x, y, Richtungswinkel (0 = Osten, im Uhrzeigersinn), Krümmung]
export function weg(P, r = 20) {
  const T = []; let L = 0; const geh = (a, b) => {const l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l > 1e-6) {T.push({a: L, l, x: a[0], y: a[1], w: Math.atan2(b[1] - a[1], b[0] - a[0]), k: 0}); L += l;}};
  let v = P[0]; for (let i = 1; i < P.length - 1; i++) {const p = P[i], n = P[i + 1], w0 = Math.atan2(p[1] - P[i - 1][1], p[0] - P[i - 1][0]), w1 = Math.atan2(n[1] - p[1], n[0] - p[0]); let d = w1 - w0; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    const R = p[2] || r, q = R * Math.tan(Math.abs(d) / 2), A = [p[0] - q * Math.cos(w0), p[1] - q * Math.sin(w0)], Z = [p[0] + q * Math.cos(w1), p[1] + q * Math.sin(w1)]; geh(v, A); T.push({a: L, l: R * Math.abs(d), x: A[0], y: A[1], w: w0, k: Math.sign(d) / R}); L += R * Math.abs(d); v = Z;}
  geh(v, P.at(-1)); const f = s => {const e = T.find(e => s < e.a + e.l) || T.at(-1), q = s - e.a; if (!e.k) return [e.x + q * Math.cos(e.w), e.y + q * Math.sin(e.w), e.w, 0]; const w = e.w + q * e.k; return [e.x + (Math.sin(w) - Math.sin(e.w)) / e.k, e.y - (Math.cos(w) - Math.cos(e.w)) / e.k, w, e.k];}; f.L = L;
  f.bei = (x, y) => {let b = [1e9, 0]; for (let s = 0; s <= L; s += .5) {const p = f(s), d = Math.hypot(p[0] - x, p[1] - y); if (d < b[0]) b = [d, s];} return b[1];}; return f;}   // Weglänge am nächsten Punkt
// Mitten der Gassen: hinter der Nummer, hinter 4b, hinter Musterhausen, hinter 4a, hinter Geburtsdatum, unter dem Namen
const G1 = 527.3, G2 = 467.3, G3 = 407.3, G4 = 347.3, G45 = 286.7, G5 = 196;
export const WEGE = {
  held: weg([[467, 760], [467, G1], [931, G1, 17], [931, 617, 21.9], [887, 617, 21.9], [887, 585]], 17),   // hinter der Nummer entlang, rechts um die letzte 5 herum, wenden und davor halten
  s1o: weg([[467, 985], [467, G1, 17], [1250, G1, 17], [1250, 838]]), s1halt: weg([[467, 985], [467, G1, 17], [931, G1, 17], [931, 985]]),
  s2w: weg([[1330, 800], [1330, 490], [872, 490, 120], [792, G2, 120], [445, G2], [445, 700]], 24), s3o: weg([[467, 560], [467, G3], [1392, G3], [1392, 860]], 17), s4w: weg([[1450, 985], [1450, G4], [467, G4], [467, 40]], 17), s45o: weg([[445, 40], [445, G45], [1470, G45], [1470, 40]], 17),
  s5w: weg([[1580, G5 - 11], [430, G5 - 11]]), s5o: weg([[430, G5 + 11], [1580, G5 + 11]]), s7w: weg([[1570, 886], [30, 886]]), s7o: weg([[30, 908], [1570, 908]]), s8w: weg([[1570, 946], [30, 946]]), s8o: weg([[30, 968], [1570, 968]])};
// Fahrzeuge: [Weg, Ort [x, y] bei t = 2,6, Tempo (Einheiten/s), Lack]
export const ROT = '#b01019', SILBER = '#aab3bd', WEISS = '#dfe3e6', BLAU = '#17407e', SCHWARZ = '#0d0f13', GRUEN = '#1c5a46', GELB = '#dd9f12', GRAU = '#50565e';
export const AUTOS = [
  ['held', [931, 560], 0, ROT], ['s1halt', [770, G1], 0, WEISS], ['s1o', [1012, G1], 88, SILBER], ['s1o', [568, G1], 30, BLAU],
  ['s2w', [700, G2], 62, GELB], ['s2w', [1024, 490], 23, BLAU], ['s2w', [1068, 490], 23, WEISS], ['s2w', [560, G2], 62, GRAU],
  ['s3o', [690, G3], 66, WEISS], ['s3o', [860, G3], 66, ROT], ['s3o', [1030, G3], 66, SILBER], ['s3o', [540, G3], 66, GRUEN], ['s4w', [760, G4], 70, SCHWARZ], ['s4w', [930, G4], 70, WEISS], ['s4w', [1130, G4], 70, GELB], ['s4w', [1290, G4], 70, BLAU],
  ['s45o', [640, G45], 72, SILBER], ['s45o', [880, G45], 72, GRAU], ['s5w', [1180, 185], 80, ROT], ['s5w', [900, 185], 80, WEISS], ['s5o', [620, 207], 80, GELB], ['s5o', [800, 207], 80, SILBER], ['s5w', [1368, 185], 80, BLAU],
  ['s7o', [380, 908], 92, WEISS], ['s7o', [700, 908], 92, ROT], ['s7w', [1300, 886], 88, SILBER], ['s7w', [980, 886], 88, GELB], ['s7w', [640, 886], 88, BLAU], ['s7o', [276, 908], 92, GRUEN], ['s8w', [1150, 946], 80, WEISS], ['s8o', [520, 968], 84, SCHWARZ]];
export const LASTER = ['s2w', [968, 490], 23];
const ST = AUTOS.map(([k, p]) => WEGE[k].bei(...p));
// Zeitkurve aus Stützpunkten [t, s]: monoton und ohne Ruck (Fritsch-Carlson), außerhalb geradeaus weiter
export function kurve(P) {const n = P.length, d = [], m = []; for (let i = 0; i < n - 1; i++) d.push((P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0])); m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) {const a = P[i][0] - P[i - 1][0], b = P[i + 1][0] - P[i][0]; m[i] = d[i - 1] * d[i] <= 0 ? 0 : 3 * (a + b) / ((2 * b + a) / d[i - 1] + (b + 2 * a) / d[i]);}
  const f = t => {if (t <= P[0][0]) return P[0][1] + m[0] * (t - P[0][0]); if (t >= P[n - 1][0]) return P[n - 1][1] + m[n - 1] * (t - P[n - 1][0]); let i = 0; while (t > P[i + 1][0]) i++; const h = P[i + 1][0] - P[i][0], u = (t - P[i][0]) / h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * P[i][1] + (u3 - 2 * u2 + u) * h * m[i] + (3 * u2 - 2 * u3) * P[i + 1][1] + (u3 - u2) * h * m[i + 1];}; return f;}
const h = WEGE.held, hs = (x, y) => h.bei(x, y), j = WEGE.s1halt, js = (x, y) => j.bei(x, y);
// Der rote Wagen: fährt hinter der Nummer, biegt um die 5, wendet und hält vor ihr. Der weiße dahinter wartet an der Ecke.
const HELD = kurve([[-.5, hs(700, G1)], [1, hs(806, G1)], [2.3, hs(908, G1)], [2.75, hs(931, 557)], [3.35, hs(931, 594)], [3.95, hs(909, 617)], [4.55, hs(889, 605)], [4.95, hs(887, 600)], [4.96, hs(887, 600)], [9, hs(887, 600)]]);
const WART = kurve([[-.5, js(520, G1)], [1, js(614, G1)], [2.6, js(716, G1)], [4, js(800, G1)], [4.9, js(838, G1)], [5.3, js(842, G1)], [5.31, js(842, G1)], [9, js(842, G1)]]);
const LAUF = [HELD, WART];
// Vorder- und Hinterachse fahren auf dem Weg, die Karosserie spannt sich dazwischen: Sie schwenkt weich in die Kurve und wieder heraus
const HR = 1.28 * MASS, achsen = (f, s) => {const h = f(s - HR), v = f(s + HR), w = Math.atan2(v[1] - h[1], v[0] - h[0]); let d = v[2] - w; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return [(h[0] + v[0]) / 2, (h[1] + v[1]) / 2, w, Math.tan(d) / (2 * HR)];};
export const auto = (i, t) => {const a = AUTOS[i], s = LAUF[i] ? LAUF[i](t) : ST[i] + a[2] * (t - 2.6); return [...achsen(WEGE[a[0]], s), s];};
export const bremst = (i, t) => {if (!LAUF[i]) return 0; const v = (LAUF[i](t) - LAUF[i](t - .1)) / .1, w = (LAUF[i](t - .2) - LAUF[i](t - .3)) / .1; return Math.min(1, Math.max(0, (w - v) / 8 + Math.max(0, 1 - v / 6)));};   // 0 bis 1: Bremslicht
const LS = WEGE[LASTER[0]].bei(...LASTER[1]); export const laster = t => {const s = LS + LASTER[2] * (t - 2.6); return [...WEGE[LASTER[0]](s), s];};

// ---------- Auflösung: Rückflug der Kamera, Ankunft der früheren Karten, Bahn der Leuchtziffern (reine Rechnung, damit die Kollisionsprüfung dieselben Werte nimmt) ----------
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, mi = (a, b, k) => a + (b - a) * k;
export const glatt = (a, b, x) => {const z = cl((x - a) / (b - a)); return mi(z * z * (3 - 2 * z), z * z * z * (z * (6 * z - 15) + 10), .5);};   // weicher Anlauf und Auslauf
export const HOCH = 8.5, ZIEL = [886.9, 557.6], UNTEN = 577.9, REIHE = 1012;   // Höhe der Nummer · Mitte der letzten 5 · Unterkante der Nummer · Spalte der großen Ziffern rechts neben der Nummer
export const ZURUECK = [5.34, 6.42], AN = [6.34, 6.51, 6.68, 6.85], DAUER = .38, FUENF = 7.08, GLUT = .13;   // Rückflug · Landung der Karten 1 bis 4 · Gleitzeit · Akzent der Fünf · Glimmen in der Nahaufnahme
export const E2 = t => glatt(...ZURUECK, t);
// Ziffer i (4 = die echte 5): Sie ist ein einziger Körper, steht zuerst als Buchstabe in der Nummer, hebt ab, stellt sich zur Kamera und rückt rechts neben die Zeile. Mitte der Deckfläche x, y (Karte), z
// Die 5 wächst beim Rückflug genau so, dass sie im Bild groß bleibt und nur langsam kleiner wird (PX = Höhe im Bild)
const GROSS = [4.15, 4.9], ABSTAND = t => Math.exp(mi(Math.log(214), Math.log(3480), E2(t))), PX = t => mi(205, 39.5 * GROSS[1] * 1800 / 3480, ss(5.6, 6.5, t));
export function ziffer(i, t) {
  if (i === 4 && t < 1.75) {const v = 1 - glatt(.25, 1.68, t), gr = Math.exp(Math.log(2.6) * v), kipp = 20 * Math.PI / 180 * v, h = 20.4 * gr, dicke = HOCH * mi(1, .9, v);   // Im ersten Bild schwebt sie groß über ihrer Stelle, beim Anflug setzt sie sich in die Nummer
    return {x: ZIEL[0] + 16.5 * (gr - 1) + 3 * v, y: UNTEN + 2 * v - h * Math.cos(kipp), z: dicke * Math.cos(kipp) + 17 * ss(0, .22, v) + h * Math.sin(kipp), kipp, gr, dicke, k: mi(GLUT, .50, ss(0, .6, v)), a: v, auf: v > 0, vorn: true, rand: 1.7 * ss(.10, .45, v), stoss: 0};}
  const s5 = i === 4, a = s5 ? glatt(5.60, 6.44, t) : 1 - (1 - cl((t - AN[i] + .05) / .28)) ** 3, stoss = ss(FUENF - .06, FUENF + .05, t) * (1 - ss(FUENF + .07, FUENF + .42, t));
  const gr = s5 ? Math.exp(Math.log(Math.max(1, PX(t) * ABSTAND(t) / 39.5 / (1500 + 300 * E2(t)))) * ss(5.60, 5.84, t)) * (1 + .15 * stoss) : Math.exp(Math.log(GROSS[0]) * a), kipp = 50 * Math.PI / 180 * (s5 ? ss(5.62, 6.14, t) : a), dicke = s5 ? HOCH * gr * .58 * ss(0, 1, a) + HOCH * (1 - ss(0, 1, a)) : 20 * a + .05, hub = s5 ? 16 * ss(5.57, 5.72, t) + 26 * ss(5.60, 5.9, t) * (1 - ss(5.95, 6.42, t)) : 14 * a, h = 20.4 * gr;
  const k = s5 ? GLUT * (1 - ss(5.48, 5.60, t)) + ss(5.48, 5.60, t) * (.56 + .26 * Math.exp(-(((t - 5.63) / .14) ** 2))) + .75 * stoss + .10 * ss(FUENF, FUENF + .3, t) : ss(0, .12, t - AN[i] + .05);
  return {x: mi(ZIEL[0], REIHE, a), y: UNTEN - h * Math.cos(kipp), z: (s5 ? 0 : HOCH * .32) + dicke * Math.cos(kipp) + hub + h * Math.sin(kipp), kipp, gr, dicke, k, a, auf: s5 && t > 5.57, rand: 2.9 * (s5 ? ss(5.68, 5.92, t) : ss(.1, .7, a)), stoss};}
