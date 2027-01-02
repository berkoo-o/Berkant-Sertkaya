// Szene 1 „Hook“ (-0,40 bis 15,63): Schwärzung, die 5 reißt sich los, fällt an ihren Platz zurück (Nahsicht auf die Nummer), hebt sich ab, Treppe der früheren Karten, drei verschwinden, Zählreihe, fünf Fragezeichen, Karte C kommt.
import * as B from './buehne.js'; import * as K from './karten.js'; import {cl, mix, lmix, ss, sanft, gleit, rein, raus, puls, feder, ruck, einschlag, zufall, haltung, TAU} from './bewegung.js'; import {SZENE, START, MITTE, W} from './zeit.js';
const PI = Math.PI, [VON, BIS] = SZENE[1];

// ---------- Zeiten ----------
const T = {hoch: [-.38, -.13], knall: 1.00, da: 1.19, dich: W('dich') - .01, tauch: [2.00, 2.72], frei: [2.30, 2.68], hebt: [W('Ziffer') - .03, 3.68], auf: [3.50, 4.22], weg: 3.55, raus: [W('wie', 4), 4.55, 4.89, 5.20], zaehl: [0, 1, 2, 3].map(i => 5.80 + .17 * i), fuenf: W('Fünf', 6), sprung: [7.52, 7.82], kippelt: 8.45, oben: 5.76, verloren: W('Verloren') - .03, geklaut: W('geklaut'), tausch: [10.26, 11.14], reihe: [0, 1, 2, 3, 4].map(i => 11.17 + .205 * i), klapp: [0, 1, 2, 3, 4].map(i => 13.42 + .21 * i), c: [14.93, 15.59]};
export const KLAPP = T.klapp.map(t => t + .24);   // in diesem Moment zeigt die Kachel ihr Fragezeichen, die Felder 2 bis 6 der Quizleiste leuchten mit

// ---------- Balken: Mitte und Größe in Karteneinheiten, Zeit des Aufschlags, Wucht ----------
const zeile = (u0, n, v, ta, kraft = 1, p = 36.72) => ({u: u0 + n * p / 2, v, b: n * p + 14, h: 49, ta, kraft});
const BALKEN = [{u: 225, v: 463, b: 312, h: 82, ta: -.24, kraft: 1.5, r: -.02, fall: 1}, zeile(503, 10, 137, -.15, 1.2), zeile(503, 5, 257, -.05), zeile(503, 8, 318, .038, 1.1), zeile(873, 6, 318, .135), zeile(503, 8, 378, .225), zeile(951, 11, 378, .315), zeile(503, 19, 438, .405), zeile(503, 8, 498, .495),
  {...zeile(100, 19, 788, .69, 1, 25), h: 40}, {u: 776, v: 665, b: 552, h: 58, ta: .59, kraft: 1.1, r: -.085}, {...zeile(503, 10, 558, .88, 2.8), h: 56, fall: 1}];
const ZUG = .105, FALL = .15;   // gewöhnliche Balken streichen die Zeile von links nach rechts durch, die beiden wichtigsten (fall) schlagen von oben auf

// ---------- Treppe (Maße aus dem gewählten Stil) ----------
const TS = .32, TREPPE = i => ({x: 316 + 48 * i, y: 768 + 98 * i, s: TS, r: 0, kipp: 0, luft: 11}), ALT = ['A1', 'A2', 'A3', 'A4'], NR = ['A1.1', 'A2.2', 'A3.3', 'A4.4'], REITER = {h: 86, dx: 800 * TS + 22, dy: -504.5 * TS + 50}, SITZ = {x: 822, y: 1104, h: 196, r: 0, luft: 20}, SCHWEBE = {x: 868, y: 762, h: 298, r: 0, luft: 52};
const REIHE = i => ({x: 540 + (i - 2) * 186, y: 748, h: 226, r: 0, luft: 26}), UNTEN = {x: 540, y: 1124, s: .455, r: 0, kipp: 0, luft: 14};
const schnapp = t => t <= 0 ? 0 : 1 - Math.exp(-10.5 * t) * Math.cos(TAU * 1.35 * t);   // springt sofort los und schwingt einmal über

// Durchzählen: jede frühere Karte hüpft mit ihrem Reiter aus dem Stapel (5,80 bis 6,31), auf „Fünf“ macht Karte A mit. Geklaut: der Ruck geht durch die übrigen Karten
const hoppeln = (t, i) => {const a = i < 4 ? T.zaehl[i] : T.fuenf - .03, u = t - a; return u <= 0 ? 0 : ss(0, .085, u) * (1 - ss(.085, .30, u)) - .16 * ruck(u - .27, 4.4, 11);};
const zerren = t => ruck(t - T.geklaut + .02, 3.6, 9) + .7 * ruck(t - T.geklaut - .16, 3.2, 8);
// Lage von Karte A mit allen Erschütterungen
function karteA(t) {
  const rueck = t - T.da, auf = gleit(...T.auf, t, .3, .45), hin = sanft(11.12, 12.05, t); let o = {...START}, x = 0, r = 0;
  for (const b of BALKEN) {const q = ruck(t - b.ta, 6.5, 15) * b.kraft; x += 5.5 * q; r += .0035 * q * (b.v < 504 ? 1 : -1);}
  const stoss = rueck > 0 ? 1 - Math.exp(-9 * rueck) : 0, nach = ruck(rueck, 2.4, 6); o.s *= 1 - .045 * stoss - .055 * nach; o.y += 4 * stoss + 30 * nach; o.r += -.006 * stoss + .020 * nach; o.x += x; o.r += r;
  o.matt = .50 * ss(T.knall + .06, T.da + .22, t) * (1 - ss(T.tauch[0], 2.42, t)); o.unsch = 3.4 * ss(T.knall + .05, T.da + .2, t) * (1 - ss(T.tauch[0], 2.36, t)); if (auf > 0) o = {...haltung(o, TREPPE(4), auf), matt: o.matt, unsch: o.unsch};
  for (const q of T.raus) o.y += 9 * ruck(t - q, 4.5, 12); const s = ruck(t - T.sprung[1], 3.4, 7.5); o.y += 30 * s; o.r += .016 * s; o.s *= 1 - .018 * s; const z = auf >= 1 ? hoppeln(t, 4) : 0; o.y -= 26 * z; o.s *= 1 + .045 * z; o.luft += 34 * z; const zs = auf >= 1 ? zerren(t) : 0; o.x += 9 * zs; const l = ruck(t - T.tausch[1], 5, 11); o.y += 8 * l; if (hin > 0) o = haltung(o, UNTEN, hin); return o;}
function frueher(i, t) {   // frühere Karte i (0 bis 3)
  const a = karteA(t), ziel = TREPPE(i), u = schnapp(t - T.raus[i]); if (t <= T.raus[i]) return null; const o = haltung({...a, matt: 0, unsch: 0}, ziel, u); o.alter = [.95, .7, .42, .2][i]; o.matt = .05 * (3 - i); o.r += .05 * (1 - u) * (i % 2 ? 1 : -1); const s = ruck(t - T.sprung[1] - .055 * (4 - i), 3.4, 7.5), z = hoppeln(t, i); o.y += 24 * s; o.r += .012 * s * (i % 2 ? 1 : -1); o.y -= (i ? 32 : 14) * z; o.x -= 9 * z; o.s *= 1 + .05 * z; o.luft += 46 * Math.max(0, z); o.r -= .016 * z; if (i > 1) o.x += (12 - 2 * i) * zerren(t) * (1 - ss(T.tausch[0], T.tausch[0] + .1, t));
  if (i === 0 && t > T.kippelt) {const d = T.verloren - T.kippelt, v = cl((t - T.kippelt) / d), q = Math.max(0, t - T.verloren), f = Math.max(0, q - .02); o.x -= 44 * (v * v + 2 * q / d) + 940 * f ** 1.5; o.r -= .060 * (v * v + 2 * q / d) + 2.1 * f ** 1.5 - .020 * Math.sin(TAU * 3.1 * (t - T.kippelt)) * ss(0, .3, v) * (1 - ss(.02, .2, q)); o.y += 1560 * f ** 2 - 5 * v * v; o.kipp = -1.1 * Math.max(0, f - .12) ** 1.1; o.luft = 11 + 12 * v * v + 70 * ss(0, .35, q); if (o.x < -420) return null;}   // rutscht links vom Stapel und fällt: ist aus dem Bild, bevor sie den Untertitel erreicht
  if (i === 1 && t > T.geklaut - .05) {const q = t - T.geklaut, z = raus(-.05, .05, q, 2.6), w = rein(.15, .50, q, 1.75); o.x += 62 * z + 1250 * w; o.y -= 9 * z + 170 * w; o.r += .030 * z - .020 * ruck(q - .03, 7, 14) - .20 * w; o.luft = 11 + 8 * z + 44 * w; if (w >= 1) return null;}
  if (i === 3 && t > T.tausch[0]) {const [p, q] = T.tausch, hoch = {x: 432, y: 786, s: .352, r: 0, luft: 62}, u1 = gleit(p, p + .36, t), u2 = gleit(q - .36, q, t, .5, .22); const h = haltung(haltung(o, hoch, u1), {...karteA(t), matt: 0, unsch: 0}, u2); h.kipp = TAU * gleit(p + .12, q - .16, t, .3, .35); h.alter = h.kipp > PI ? 0 : .2; h.matt = 0; h.neu = h.kipp > PI; if (t > q + .02) return null; return h;}
  if (i === 2 && t > 11.1) {const a2 = karteA(t), u3 = sanft(11.1, 11.75, t); const h = haltung(o, {...a2, s: a2.s * .96}, u3); h.alter = .42; if (u3 >= 1) return null; return h;}
  return o;}
// Nahsicht: Punkt u, v der Karte liegt auf x, y im Bild, z-fach vergrößert (die Zeile steht über der Knopfspalte von TikTok, die erst bei y 953 beginnt)
const ZEILE = {u: 674, v: 558, b: 492, h: 64}, NAH = {u: 672, v: 558, x: 540, y: 842, z: 2.95, r: .031}, nah = t => gleit(...T.tauch, t, .34, .44) * (1 - gleit(...T.auf, t, .30, .46)), dimm = t => ss(2.10, 2.66, t) * (1 - ss(3.54, 3.98, t));   // dimm: die ganze Karte tritt ins Dunkelblau zurück, nur die Zeile mit der Nummer bleibt hell
const zuB = (o, v) => {const [x, y] = B.zuBild(o.x, o.y, v); return {...o, x, y, h: o.h * v.z, r: (o.r || 0) + v.r, luft: (o.luft || 0) * v.z};};   // Lage in der Szene → Lage im Bild
const zuS = (o, v) => {const c = Math.cos(v.r) / v.z, s = Math.sin(v.r) / v.z, X = o.x - 540 - v.sx, Y = o.y - 985 - v.sy; return {...o, x: v.x + c * X + s * Y, y: v.y - s * X + c * Y, h: o.h / v.z, r: (o.r || 0) - v.r, luft: (o.luft || 0) / v.z};};   // und zurück
function wucht(t) {   // Stöße und langsames Heranfahren, ohne die Nahsicht
  const q = t - T.da, e = q > 0 ? Math.exp(-5.5 * q) : 0, l = t - T.sprung[1], d = t - T.dich, n = t - T.tauch[1]; let sx = 0, sy = 0; for (const b of BALKEN) {sx += 2.6 * b.kraft * ruck(t - b.ta, 8, 16); sy += 1.1 * b.kraft * ruck(t - b.ta - .01, 9, 16);}
  return {x: 540, y: 985, z: 1 + .042 * ss(-.15, .96, t) * (1 - ss(1.0, 1.2, t)) + .040 * ss(1.2, 2.2, t) * (1 - ss(2.05, 2.6, t)) + .055 * e * (1 - Math.exp(-55 * Math.max(0, q))) * Math.cos(TAU * 2.2 * q) + .024 * ss(4.3, 8.7, t) * (1 - ss(11.1, 12.0, t)) + .020 * ruck(d, 3.2, 9) + .010 * ruck(n, 3.4, 9), sx: sx + 26 * ruck(q, 8.5, 9), sy: sy + 20 * ruck(q + .012, 7, 9) * (q > 0) + 7 * ruck(l, 7, 11) + 6 * ruck(n, 6, 12), r: .010 * ruck(q, 6.5, 8)};}
function blick(t) {   // vollständige Ansicht: Der angefahrene Punkt wandert im Bild auf gerader Linie, die Größe wächst dabei gleichmäßig
  const w = wucht(t), n = nah(t); if (n < 1e-5) return w; const P = K.ort(karteA(t), NAH.u, NAH.v), z = (NAH.z * (1 + .035 * cl((t - 2.55) / 1.1))) ** n * w.z, r = NAH.r * n + w.r, X = (mix(P[0], NAH.x, n) - 540) / z, Y = (mix(P[1], NAH.y, n) - 985) / z, c = Math.cos(r), s = Math.sin(r);
  return {...w, x: P[0] - c * X - s * Y, y: P[1] + s * X - c * Y, z, r};}
function kachel5(t) {   // die Hauptfigur
  const a = karteA(t), sitz = K.stelle('A.5', a), hoch = gleit(...T.hoch, t, .4, .4), zg = cl((t - T.knall) / (T.da - T.knall)), zug = zg ** 3 * (4 - 3 * zg), q = t - T.da, pochen = puls(t, .30, .12, .2) * .035 + puls(t, .62, .1, .18) * .04, stoss = ruck(t - .88, 7, 9), bruch = ss(T.knall - .08, T.knall, t) * (1 - ss(T.knall, T.knall + .05, t));
  let o = {...sitz, x: sitz.x + 5 * hoch, y: sitz.y + 3 * hoch, h: lmix(sitz.h, 196, hoch) * (1 + pochen) * (1 - .07 * bruch), luft: mix(.3, 24, hoch) - 10 * bruch, r: START.r + .05 * hoch + .07 * stoss, blitz: .55 * hoch + .25 * pochen / .04 + .3 * bruch}; o.x += 13 * stoss;
  if (t > T.knall) {const f = {x: 540, y: 1002, h: 810, r: -.055, luft: 110}; o = {...haltung(o, f, zug), blitz: mix(o.blitz, 1, zug)};}
  if (q > 0) {const e = Math.exp(-6.2 * q), c = Math.cos(TAU * 2.15 * q); o.h = 560 * (1 + .446 * e * c) * (1 + .028 * ss(.4, 1.9, q)); o.r = -.018 - .037 * e * Math.cos(TAU * 1.7 * q); o.luft = 46 + 64 * e * c; o.y = 1002 + 10 * e * Math.sin(TAU * 1.9 * q); o.blitz = .24 + .76 * Math.exp(-3.6 * q); o.kipp = .50 * Math.exp(-3.4 * q) * Math.sin(TAU * 1.12 * q); const d = puls(t, T.dich - .05, .09, .34); o.h *= 1 + .085 * d; o.luft += 26 * d; o.blitz = Math.max(o.blitz, .85 * d); o.scan = t > 1.60 && t < 2.12 ? mix(-2, 2, (t - 1.60) / .52) : -999;}
  if (t > T.tauch[0] && t <= T.auf[1] + .02) {   // im Bild gerechnet: fällt an ihren Platz am Ende der Nummer zurück, leuchtet, hebt sich als Abzug wieder ab und bleibt stehen, während die Ansicht darunter aufgeht
    const v = blick(t), sb = zuB({...sitz, luft: 2.2}, v), u = gleit(...T.tauch, t, .30, .42), da = t - T.tauch[1], lz = puls(t, W('letzte') - .02, .11, .42), hb = gleit(...T.hebt, t, .26, .42), gr = 1.05 + .13 * lz - .05 * ruck(da, 4, 10), an = {...sb, x: sb.x + .35 * sb.h * (gr - 1), h: sb.h * gr, luft: 7 + 10 * lz, blitz: Math.max(.20, .9 * lz, .7 * Math.exp(-5 * Math.max(0, da)) * ss(-.12, 0, da)), kipp: 0};
    let m = {...haltung({...zuB(o, wucht(t)), kipp: o.kipp || 0}, an, u)}; const e = zuB(o, wucht(t)), up = gleit(T.tauch[0], T.tauch[1] - .17, t, .30, .5); m.x = mix(e.x, an.x, up); m.y = mix(e.y, an.y, up) - 26 * Math.sin(PI * up); m.blitz = mix(o.blitz, an.blitz, u); m.scan = u > .3 ? -999 : o.scan;
    if (hb > 0) {m = haltung(m, {...SCHWEBE, kipp: 0}, hb); m.h *= 1 + .10 * Math.sin(PI * hb); m.blitz = Math.max(mix(an.blitz, .10, ss(.3, 1, hb)), .95 * puls(t, T.hebt[0] - .03, .12, .7));}
    o = zuS(m, v);}
  else if (t > T.auf[1]) o = {...SCHWEBE, blitz: .10, kipp: 0, scan: -999};
  const aus = ss(5.72, 5.95, t) * (1 - ss(6.60, 7.0, t)), holt = sanft(7.02, 7.46, t) * (1 - ss(T.sprung[0], T.sprung[1], t)); o.x += 14 * aus; o.y -= 10 * aus + 20 * holt; o.r = (o.r || 0) - .055 * holt; o.h *= 1 + .05 * holt; o.luft += 18 * holt;
  const f = t - T.fuenf; o.h *= 1 + .16 * puls(f, 0, .13, .55) + .05 * ruck(f - .1, 3, 6); o.blitz = Math.max(o.blitz, puls(f, -.02, .12, 1.0)); o.y += 5 * Math.sin(TAU * (t - 3.9) * .42) * ss(3.9, 4.5, t) * (1 - ss(7.3, 7.55, t));
  const [p, e] = T.sprung; if (t > p) {const u = cl((t - p) / (e - p)), w = u < 1 ? u ** 2.1 : 1; o.y = mix(o.y, SITZ.y, w) - 58 * Math.sin(PI * Math.min(1, u * 1.15)) * (1 - w); o.x = mix(o.x, SITZ.x, ss(0, 1, u)) + 22 * Math.sin(PI * u); o.h = lmix(o.h * (1 + .07 * Math.sin(PI * Math.min(1, u * 1.6))), SITZ.h, w); o.r = (o.r || 0) * (1 - u) + .09 * Math.sin(PI * u) * (1 - u); o.luft = mix(64, SITZ.luft, w);
    if (u >= 1) {const s = t - e, k = ruck(s, 4.6, 9); o.h *= 1 - .085 * k; o.y += 30 * ruck(s, 3.4, 7.5); o.r = .03 * ruck(s, 3.4, 8); o.blitz = Math.max(o.blitz * (1 - ss(0, .3, s)), Math.exp(-3.2 * s));}}
  return o;}
const reiterAn = (i, c) => ({x: c.x + REITER.dx * c.s / TS, y: c.y + REITER.dy * c.s / TS, h: REITER.h * c.s / TS, r: 0, luft: 5});
function reiter(i, t) {   // Reiter 1 bis 4, später die Kacheln der Zählreihe
  const an = T.raus[i] + .15; if (t < an) return null; const ruhig = ss(8.28, T.kippelt, t), c = ruhig >= 1 ? TREPPE(i) : haltung(frueher(i, t), TREPPE(i), ruhig), o = reiterAn(i, c), u = schnapp((t - an) * .9); o.kipp = PI / 2 * (1 - u) * .98; o.h *= 1 + .10 * puls(t - an, .05, .12, .3); o.blitz = puls(t - an, .02, .12, .75);
  const z = puls(t, T.zaehl[i], .08, .30); o.blitz = Math.max(o.blitz, z); o.h *= 1 + (i ? .40 : .26) * z; o.x -= 10 * z; o.luft += 16 * z;
  const weg = [T.verloren, T.geklaut, 1e9, T.tausch[0]][i], frei = ss(weg, weg + .4, t); o.luft += 20 * frei; o.y += 4 * frei * Math.sin(TAU * .6 * (t - weg)) - 4 * frei; o.h *= 1 + .05 * puls(t, weg, .1, .3); o.blitz = Math.max(o.blitz, .7 * puls(t, weg, .1, .6)); return o;}
function inReihe(i, t, o) {   // Kachel i wandert in die Zählreihe, klappt zum Fragezeichen um und verschwindet unter Karte C
  const ab = T.reihe[i], u = gleit(ab, ab + .50, t, .3, .35); if (u > 0) {const b = o.blitz || 0; o = haltung({...o, kipp: 0}, REIHE(i), u); o.y -= 46 * Math.sin(PI * u) * (i === 4 ? 1 : .5); o.blitz = Math.max(b * (1 - u), puls(t, ab + .42, .10, .55)); o.h *= 1 + .07 * puls(t, ab + .40, .10, .30);}
  const s = t - 12.42 - .10 * i; if (s > 0 && s < .8) o.scan = mix(-1.8, 1.8, s / .8); const k = T.klapp[i], f = gleit(k, k + .46, t, .3, .35); if (f > 0) {o.kipp = PI * f; o.hinten = '=?'; o.h *= 1 + .09 * Math.sin(PI * f); o.y -= 14 * Math.sin(PI * f); o.luft += 30 * Math.sin(PI * f); o.blitz = puls(t, k + .22, .12, .55);}
  const z = puls(t, W('Zahlen') - .02, .12, .5); o.blitz = Math.max(o.blitz || 0, .55 * z); o.h *= 1 + .035 * z; return o;}
const WEITE = 1180, fahrt = t => gleit(...T.c, t, .34, .46), karteC = t => ({...MITTE, x: MITTE.x + WEITE * (1 - fahrt(t)), luft: 12});

// ---------- Funken beim Losreißen: kurze, glühende Striche wie vom Laser, der die Ziffer eingebrannt hat ----------
const FUNKEN = Array.from({length: 54}, (_, i) => {const w = TAU * (i + .9 * zufall(i)) / 54, c = Math.cos(w), s = Math.sin(w), k = 1 / Math.max(Math.abs(c) / 200, Math.abs(s) / 290); return {x: k * c, y: k * s, c, s, v: 900 + 2600 * zufall(i + 50) ** 1.7, d: .13 + .20 * zufall(i + 20), b: 1 + 1.3 * zufall(i + 90)};});
function funken(t) {const q = t - T.da + .05; if (q < 0 || q > .5) return; for (const f of FUNKEN) {const u = q / f.d; if (u >= 1) continue; const br = 6, w = f.v * (1 - Math.exp(-br * q)) / br, v = f.v * Math.exp(-br * q), l = 4 + .020 * v, h = (1 - u) ** 1.2;
  B.schein({x: 540 + f.x + w * f.c, y: 1002 + f.y + w * f.s + 500 * q * q, b: l, h: .5, r: Math.atan2(v * f.s + 1000 * q, v * f.c), weite: f.b, farbe: [1, .66 - .30 * u, .22 - .16 * u], deckend: 0, darueber: 1, kraft: 7 * h});}}

export const szene = {
  ansicht(t) {const q = t - T.da, auf = gleit(...T.auf, t) * (1 - sanft(11.1, 12.1, t));
    return {...blick(t), gx: -50 * auf, gy: -52 * auf + 26 * ss(T.knall, T.da, t) * (1 - ss(2.0, 2.8, t)),
      warm: {x: 540, y: 1000, weite: 820, farbe: [.16, .40, 1], kraft: .42 * ss(T.knall, T.da, t) * Math.exp(-4.5 * Math.max(0, q))}, dunkel: .50 * ss(T.knall, T.da + .3, t) * (1 - ss(3.54, 4.0, t))};},
  zeichne(t) {
    if (t > T.c[0]) K.karte('C', karteC(t)); if (t >= T.c[1]) return; const v = B.sicht(); B.mitAnsicht({...v, x: v.x + WEITE * fahrt(t)}, () => alt(t));},
};
function alt(t) {
    const a = karteA(t), q = t - T.da;
    const f = [0, 1, 2, 3].map(i => frueher(i, t)), tausch = f[3] && t > T.tausch[0] && f[3].neu, r = [0, 1, 2, 3].map(i => reiter(i, t)), frei = t > T.reihe[0] - .1;
    for (let i = 0; i < 4; i++) {if (f[i] && !(i === 3 && tausch)) K.karte(ALT[i], f[i]); if (r[i] && t < T.oben) K.kachel(NR[i], r[i]);}   // ab dem Durchzählen liegen alle Reiter über den Karten, damit keine hüpfende Karte eine Zahl verdeckt
    const k = dimm(t), fern = {matt: mix(a.matt, 1, k), hell: lmix(1, .125, k), farb: 1 - .86 * Math.sqrt(k)}; K.karte('A', {...a, ...fern, mulde: t > T.knall + .015 && t < 2.45 ? K.mulde('A.5') : null, marken: t > T.knall && t < 2.45 ? [] : [K.marke('A.5')], spot: .9 * ss(-.3, -.1, t) * (1 - ss(1, 1.2, t))});
    if (k > .01) {const [x, y] = K.ort(a, ZEILE.u, ZEILE.v), m = {x, y, b: ZEILE.b * a.s, h: ZEILE.h * a.s, r: a.r, ecke: 9 * a.s}; B.form({...m, farbe: [.55, .36, .36], luft: 7 * k, schatten: 1.1 * k}); K.karte('A', {...a, schatten: 0, zuschnitt: m, marken: [K.marke('A.5')]});}
    for (const [i, b] of BALKEN.entries()) {
      const k1 = einschlag(t, b.ta, b.fall ? FALL : ZUG, b.fall ? .018 : .03, 7, 17), nr = i === BALKEN.length - 1, los = T.weg + .012 * i, w = nr ? gleit(...T.frei, t, .3, .2) : rein(los, los + .18, t, 1.7); if (k1 <= -1 || w >= 1) continue; const [x, y] = K.ort(a, b.u, b.v), h = b.fall ? cl(-k1) : 0, g = b.fall ? 1 : 1 + k1, v = a.s * (1 + (nr ? .8 : 1.5) * h), rr = a.r + (b.r || 0), s = ((w + g) / 2 - .5) * b.b * a.s; if (g - w < .01) continue;
      B.balken({x: x + s * Math.cos(rr) + (nr ? 62 : -30) * h, y: y + s * Math.sin(rr) - 90 * h, b: b.b * v * (g - w), h: b.h * v, r: rr - .16 * h, luft: 3.6 + 130 * h, matt: a.matt * .6 * (1 - k), hell: 1 - .35 * k, unsch: a.unsch, schatten: .8, deck: ss(0, .25, 1 - h)});}
    if (tausch) K.karte('A', {...f[3], marken: [K.marke('A.5')]});
    // Lichtschein beim Aufprall
    const z5 = kachel5(t); if (q > -.1 && t < 2.3) B.schein({x: z5.x, y: z5.y, b: z5.h * .6, h: z5.h * .9, weite: 190, farbe: [1, .60, .10], deckend: .1, kraft: .42 * ss(-.1, 0, q) * (.25 + .75 * Math.exp(-3 * Math.max(0, q))) * (1 - ss(1.95, 2.3, t))});
    B.mitAnsicht({z: B.sicht().z, x: B.sicht().x}, () => funken(t)); if (t >= T.oben) for (let i = 0; i < 4; i++) if (r[i]) K.kachel(NR[i], frei ? inReihe(i, t, r[i]) : r[i]);
    K.kachel('A.5', inReihe(4, t, z5));}

// ---------- Ereignisse für den Ton ----------
const x = p => +((p - 540) / 540).toFixed(2);
export const EREIGNISSE = [...BALKEN.map(b => ({t: b.ta, was: b.fall ? 'balken_schwer' : 'balken', dauer: .1, x: x(60 + b.u * .6)})), {t: T.hoch[0], was: 'abheben', dauer: .25, x: .1}, {t: T.knall, was: 'losreissen', dauer: T.da - T.knall, x: .1}, {t: T.da, was: 'knall', dauer: .9, x: 0}, {t: T.dich, was: 'pochen', dauer: .35, x: 0}, {t: T.tauch[0], was: 'eintauchen', dauer: T.tauch[1] - T.tauch[0], x: .2}, {t: T.frei[0], was: 'balken_weg', dauer: T.frei[1] - T.frei[0], x: .1}, {t: T.tauch[1], was: 'einrasten', dauer: .15, x: .7}, {t: W('letzte'), was: 'leuchten', dauer: .5, x: .7}, {t: T.hebt[0], was: 'abheben', dauer: .35, x: .65}, {t: T.auf[0], was: 'aufziehen', dauer: T.auf[1] - T.auf[0], x: 0},
  ...T.raus.flatMap((t, i) => [{t, was: 'karte_schnellt', dauer: .2, x: x(316 + 48 * i)}, {t: t + .19, was: 'reiter', dauer: .1, x: x(594 + 48 * i)}]), ...[0, 1, 2, 3].map(i => ({t: T.zaehl[i], was: 'zaehlen', dauer: .1, x: x(594 + 48 * i)})), {t: T.fuenf, was: 'leuchten', dauer: .7, x: x(868)}, {t: T.sprung[0], was: 'sprung', dauer: .3, x: x(850)}, {t: T.sprung[1], was: 'setzen', dauer: .4, x: x(822)}, {t: T.verloren, was: 'faellt', dauer: .50, x: -.7}, {t: T.geklaut + .16, was: 'weggezogen', dauer: .32, x: .6}, {t: T.tausch[0] + .12, was: 'umdrehen', dauer: .6, x: -.2}, {t: T.tausch[1], was: 'karte_landet', dauer: .2, x: -.05},
  ...T.reihe.map((t, i) => ({t: t + .46, was: 'kachel', dauer: .12, x: x(REIHE(i).x)})), {t: 12.42, was: 'lichtzug', dauer: 1.2, x: 0}, ...KLAPP.map((t, i) => ({t, was: 'klappen', dauer: .2, x: x(REIHE(i).x)})), {t: T.c[0] + .06, was: 'fahrt', dauer: .5, x: .5}];
