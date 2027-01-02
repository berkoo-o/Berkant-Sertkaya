// Alle Karten und die herausgehobenen Stellen (gelbe Kacheln). Texturen entstehen erst beim ersten Gebrauch.
//   karte('A', {x, y, s, r, kipp, …})   ·   kachel('A.5', {x, y, h, …})   ·   stelle('A.5', haltung) → Kachelhaltung genau über dem Aufdruck   ·   ort(haltung, u, v) → Punkt auf der Karte im Bild
import {laden, karte as roheKarte, ZEILE_Y, KLASSE} from '../karte/karte.js'; import {KARTE_B, KARTE_C} from '../karte/personen.js'; import * as B from './buehne.js'; import {cl, mix} from './bewegung.js';
await laden();
// Die vielen feinen Linien zeichnet der Prozessor sechsmal schneller als die Grafikkarte (5 statt 28 s je Karte), deshalb wird während des Zeichnens jede Canvas ohne Beschleunigung angelegt
const roh = OffscreenCanvas.prototype.getContext, zeichneKarte = o => {OffscreenCanvas.prototype.getContext = function (a, q) {return roh.call(this, a, a === '2d' ? {willReadFrequently: true, ...q} : q);}; try {return roheKarte(o);} finally {OffscreenCanvas.prototype.getContext = roh;}};
export const KB = 1600, KH = 1009, CX = 800, CY = 504.5;

// ---------- Personen und Karten ----------
const ALT = (nr, a4, b4) => ({nr: 'B072RRE2I5' + nr, a4, b4});
export const KARTEN = {
  A: {}, A1: ALT(1, '14.06.99', ''), A2: ALT(2, '03.05.06', ''), A3: ALT(3, '11.09.13', '10.09.28'), A4: ALT(4, '08.03.19', '07.03.34'),
  B: KARTE_B, C: KARTE_C};   // vollständige Datensätze aus karte/personen.js
const KLEIN = {A1: 1, A2: 1, A3: 1, A4: 1};   // nur klein zu sehen, kleinere Texturen
const SP = {}, hole = (k, f) => SP[k] ||= f();
const flaeche = (k, hinten) => {const d = KARTEN[k], seite = hinten ? 'hinten' : 'vorn', R = KLEIN[k] ? 'A' : k; return {
  farbe: hole(`${k}.${seite}.farbe`, () => B.textur(zeichneKarte({seite, skala: KLEIN[k] ? 1.5 : 3, daten: d}), {srgb: true})), relief: hole(`${R}.${seite}.relief`, () => B.textur(zeichneKarte({seite, ebene: 'relief', skala: 2, daten: KARTEN[R]}), {art: 'R'})), holo: hole(`${seite}.holo`, () => B.textur(zeichneKarte({seite, ebene: 'holo', skala: 2.5}), {art: 'RG'}))};};

// ---------- Stellen mit Laserschrift ----------
// x0 = linke Kante des ersten Zeichens, y = Grundlinie, e = Schriftgröße im Verhältnis zur Nummer auf der Vorderseite (62), p = Zeichenabstand. Die Kachel steht immer mittig auf den genannten Zeichen
const V = {x0: 503, e: 1}, R12 = k => ({hinten: 1, x0: 1012, y: ZEILE_Y(KLASSE(k) + 1) - 9, e: .5, p: 17.9, setz: s => ({f12: {[k]: s}})}), LEER = {name: '', vorname: '', geb: '', ort: '', a4: '', b4: '', c4: ['', ''], nr: '', klassen: '', f10: {}, f11: {}, f12: {}, unten: '', wasser: 0};
const nummer = (text, i) => ({...V, y: 577, p: 36.72, ab: i, text, setz: s => ({nr: s})}), ausg = (text, i) => ({...V, y: 397, p: 36.72, ab: i, text, setz: s => ({a4: s})});
export const STELLEN = {
  'A.5': nummer('5', 10), 'A1.1': nummer('1', 10), 'A2.2': nummer('2', 10), 'A3.3': nummer('3', 10), 'A4.4': nummer('4', 10),
  'C.datum': ausg('14.05.03', 0), 'C.03': ausg('03', 6),
  'A.01.06': {hinten: 1, x0: 176, y: 957, e: 40 / 62, p: 23.5, ab: 0, text: '01.06', setz: s => ({unten: s})}, 'A.171': {...R12('C1'), ab: 0, text: '171'}, 'A.174': {...R12('L'), ab: 0, text: '174'}, 'B.78': {...R12('B'), ab: 0, text: '78'}};
const frei = text => nummer(text, Math.max(0, 9 - Math.floor(text.length / 2)));   // Kachel mit beliebigem Text: kachel('=2003', …)
const HH = 30.2, MH = 27.9, RAND = 2.84, MRAND = .74;   // halbe Höhe von Kachel und Marker, Überstand über die Zeichenzellen (in Zeicheneinheiten)

// Abstand zum Rand der Schrift → Höhe → Neigung: die Laserschrift als flacher Wulst
function wulst(mitte, ohne, nb, nh, NS) {
  const a = mitte, b = ohne, d = new Float32Array(nb * nh), inf = 1e9; for (let i = 0; i < d.length; i++) {const l = b[i * 4] + b[i * 4 + 1] + b[i * 4 + 2]; d[i] = (l - a[i * 4] - a[i * 4 + 1] - a[i * 4 + 2]) / (l + 1) > .45 ? 1e7 : 0;}
  let x0 = 1e9, x1 = -1, y0 = 1e9, y1 = -1; for (let y = 0; y < nh; y++) for (let x = 0; x < nb; x++) if (d[y * nb + x]) {x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);}
  const eins = (f, n) => {const v = new Int32Array(n), z = new Float64Array(n + 1), o = new Float32Array(n); let k = 0; v[0] = 0; z[0] = -inf; z[1] = inf; for (let q = 1; q < n; q++) {let s; do {const r = v[k]; s = (f[q] + q * q - f[r] - r * r) / (2 * q - 2 * r);} while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = inf;} k = 0; for (let q = 0; q < n; q++) {while (z[k + 1] < q) k++; o[q] = (q - v[k]) ** 2 + f[v[k]];} return o;}, s = new Float32Array(nh);
  for (let x = 0; x < nb; x++) {for (let y = 0; y < nh; y++) s[y] = d[y * nb + x]; const o = eins(s, nh); for (let y = 0; y < nh; y++) d[y * nb + x] = o[y];} for (let y = 0; y < nh; y++) d.set(eins(d.slice(y * nb, y * nb + nb), nb), y * nb);
  const r = 2.3 * NS, h = new Float32Array(nb * nh); for (let i = 0; i < d.length; i++) {const u = d[i] > 0 ? cl((Math.sqrt(d[i]) + .30 * NS) / r) : 0; h[i] = Math.sqrt(1 - (1 - u) ** 2);}
  const weich = (a, k) => {const b = new Float32Array(a.length), c = new Float32Array(a.length), g = 1 / (2 * k + 1); for (let y = 0; y < nh; y++) {let m = 0; for (let x = -k; x < nb; x++) {m += a[y * nb + Math.min(nb - 1, x + k)] || 0; if (x - k > 0) m -= a[y * nb + x - k - 1]; if (x >= 0) b[y * nb + x] = m * g;}} for (let x = 0; x < nb; x++) {let m = 0; for (let y = -k; y < nh; y++) {m += b[Math.min(nh - 1, y + k) * nb + x]; if (y - k > 0) m -= b[(y - k - 1) * nb + x]; if (y >= 0) c[y * nb + x] = m * g;}} return c;};
  const g = weich(weich(weich(h, 5), 4), 3), n = weich(weich(h, 9), 9), o = new Uint8Array(nb * nh * 4);
  for (let y = 0; y < nh; y++) for (let x = 0; x < nb; x++) {const i = y * nb + x, dx = (g[y * nb + Math.min(nb - 1, x + 1)] - g[y * nb + Math.max(0, x - 1)]) * r / 2, dy = (g[Math.min(nh - 1, y + 1) * nb + x] - g[Math.max(0, y - 1) * nb + x]) * r / 2; o[i * 4] = 127.5 + 127.5 * cl(-dx / 2.2, -1, 1); o[i * 4 + 1] = 127.5 + 127.5 * cl(-dy / 2.2, -1, 1); o[i * 4 + 2] = 255 * g[i]; o[i * 4 + 3] = 255 * n[i];}
  return {o, kasten: [x0, y0, x1, y1]};}
const P2 = OffscreenCanvasRenderingContext2D.prototype, strich = P2.stroke, ohneUnterschrift = f => {P2.stroke = function (...a) {if (this.lineCap !== 'round') strich.apply(this, a);}; try {return f();} finally {P2.stroke = strich;}};   // die Unterschrift läuft sonst durch die Nummer
export const kachelsatz = name => hole('k:' + name, () => {
  const f = name[0] === '=' ? frei(name.slice(1)) : STELLEN[name]; if (!f) throw new Error(`Kachel „${name}“ gibt es nicht`); const k = name.split('.')[0], daten = {...(KARTEN[k] || {}), ...LEER}, e = f.e, NZ = f.text.length, seite = f.hinten ? 'hinten' : 'vorn';
  const mx = f.x0 + f.p * (f.ab + NZ / 2), my = f.y - 19.5 * e, bw = (NZ * 36.72 / 2 + RAND + 10.8) * e, bh = (HH + 7.8) * e, R = {x: mx - bw, y: my - bh, w: 2 * bw, h: 2 * bh}, NS = 8, GS = NZ > 5 ? 9 : 12;
  const mach = (s, skala) => zeichneKarte({seite, skala, ...R, daten: {...daten, ...f.setz(s)}}), voll = ' '.repeat(f.ab) + f.text, [mit, ohne, mk, ok] = ohneUnterschrift(() => [mach(voll, GS / e), mach('', GS / e), mach(voll, NS / e), mach('', NS / e)]), nb = mk.width, nh = mk.height, px = c => c.getContext('2d').getImageData(0, 0, nb, nh).data, w = wulst(px(mk), px(ok), nb, nh, NS), [x0, y0, x1, y1] = w.kasten;
  const gx = /^(=\d{4}|C\.03)$/.test(name) ? mx - 3 * e : R.x + (x0 + x1 + 1) / 2 / NS * e, gy = R.y + (y0 + y1 + 1) / 2 / NS * e;   // Mitte der Zeichen auf der Karte; die Jahreszahlen bekommen alle denselben Versatz, sonst springt das „200“ beim Weiterrollen
  return {streifen: B.textur(mit, {srgb: true}), leer: B.textur(ohne, {srgb: true}), wulst: B.textur(w.o, {b: nb, h: nh}), rect: [R.x / e, R.y / e, R.w / e, R.h / e], mitte: [gx / e, gy / e], karte: [gx, gy], e, hw: NZ * 18.36 + RAND, mw: NZ * 18.36 + MRAND, hinten: !!f.hinten, k};});
export const kachelmass = (name, h = 1) => {const k = kachelsatz(name); return {b: h * k.hw / HH, h};};   // Breite einer Kachel der Höhe h

// ---------- Lagen ----------
export const ort = (o, u, v) => {const k = o.kipp || 0, c = Math.cos(k), vorn = c >= 0, x = (u - CX) * o.s * (vorn ? 1 : -1), y = (v - CY) * o.s, w = 1 + x * Math.sin(k) / 2600, r = o.r || 0, px = x * c / w, py = y / w; return [o.x + px * Math.cos(r) - py * Math.sin(r), o.y + px * Math.sin(r) + py * Math.cos(r)];};   // u, v in Karteneinheiten der sichtbaren Seite
export const stelle = (name, o) => {const k = kachelsatz(name), [x, y] = ort(o, ...k.karte); return {x, y, h: 2 * HH * k.e * o.s, r: o.r || 0};};   // so liegt die Kachel deckungsgleich auf dem Aufdruck
export const marke = (name, zug = 1, kraft = 1) => {const k = kachelsatz(name); return {x: k.karte[0], y: k.karte[1], bx: k.mw, by: MH, e: k.e, zug, kraft};};   // gelber Textmarker auf der Karte: karte('C', {…, marken: [marke('C.datum', zug)]}), zug 0 → 1 zieht ihn von links nach rechts
export const mulde = (name, kraft = 1) => {const k = kachelsatz(name); return [k.karte[0], k.karte[1], k.mw * k.e * kraft, MH * k.e * kraft];};   // Loch an der Stelle, aus der die Kachel gerissen wurde

// ---------- Zeichnen ----------
// karte(name, {x, y, s, r, kipp, luft, schatten, farb: 0 = grau, hell, matt: 0…1 zurückgenommen ins Blau, alter: 0…1 vergilbt, unsch: Bildpunkte, deck, lack, marken: [marke(…)] höchstens 3, mulde, zuschnitt})
export function karte(name, o) {
  const kipp = o.kipp || 0, c = Math.cos(kipp), hinten = c < 0, k = hinten ? kipp - Math.PI : kipp, v = B.sicht(), p = B.lage(o), s = o.s * v.z, hb = [CX * s, CY * s], e = 59 * s, E = [e, e, e, e], f = p.unsch, T = flaeche(name, hinten), ac = Math.abs(c), luft = ((o.luft ?? 12) + Math.abs(Math.sin(kipp)) * 110 * o.s) * v.z, li = B.lichtstand(), deck = o.deck ?? 1, kante = .8 + 2.4 * Math.abs(Math.sin(kipp)) * (.4 + s), cl2 = B.zuschnitt(o.zuschnitt), N0 = [0, 0, 0, 0];
  const mk = [0, 1, 2].map(i => o.marken?.[i]), M1 = mk.flatMap(m => m ? [m.x, m.y, m.bx, m.by] : N0), M2 = mk.flatMap(m => m ? [m.zug, m.kraft, m.e, 0] : N0), gem = {uDreh: p.r, uKipp: k, uEcke: E, uHell: o.hell ?? 1, uMatt: o.matt || 0, uDeck: deck, ...cl2}; if (deck <= .002) return;
  B.sage(() => {const V = B.versatz(f); B.schattenwurf(p, [Math.max(3, hb[0] * ac), hb[1]], Math.min(e, Math.max(3, hb[0] * ac)), luft, (o.schatten ?? 1) * deck, cl2); B.male('kern', {...gem, uMitte: [p.x + .8 * ac, p.y + 2.6], uHalb: hb, uRand: 2, uBreiter: kante, uVersatz: V});
    if (ac > .004) {B.nimm('farbe', T.farbe); B.nimm('relief', T.relief); B.nimm('holo', T.holo); B.male('karte', {...gem, uMitte: [p.x, p.y], uHalb: hb, uRand: 2, uS: s, uLod: .55 * Math.max(1, f * .45), uFarb: o.farb ?? 1, uAlter: o.alter || 0, uSpot: o.spot || 0, uLack: o.lack ?? 1, uLoch: o.mulde || N0, uMarken: M1, uMarkF: M2, uBlitz: o.blitz || 0, uVersatz: V, ...li});}});}
// kachel(name, {x, y, h: Höhe in Bildpunkten, r, kipp, hinten: Name der Rückseite, luft, schatten, dick: Materialstärke, mark: 0…1 Marker, blitz: 0…1 leuchtet auf (mit Schein), schein: 0…1 nur Schein, scan: -2.3 … 2.3 Lichtzug, matt, hell, farb, unsch, deck, zuschnitt})
export function kachel(name, o) {
  const kipp = o.kipp || 0, c = Math.cos(kipp), um = c < 0, K = kachelsatz(um && o.hinten ? o.hinten : name), k = um ? kipp - Math.PI : kipp, v = B.sicht(), p = B.lage(o), h = o.h * v.z, s = h / (2 * HH), hb = [K.hw * s, h / 2], ecke = mix(4.2 * s, Math.min(30, 4.2 * s), cl((h - 120) / 300)), E = [ecke, ecke, ecke, ecke], ac = Math.abs(c), li = B.lichtstand(), deck = o.deck ?? 1, gross = cl((h - 60) / 400), dick = (o.dick ?? mix(1.6, 6.5, gross)) * v.z ** .5, luft = ((o.luft ?? 14) + Math.abs(Math.sin(kipp)) * K.hw * s * .25) * v.z, bl = o.blitz || 0, sch = Math.max(bl, o.schein || 0), c2 = B.zuschnitt(o.zuschnitt), f = p.unsch; if (deck <= .002) return;
  const holo = hole(`${K.hinten ? 'hinten' : 'vorn'}.holo`, () => B.textur(zeichneKarte({seite: K.hinten ? 'hinten' : 'vorn', ebene: 'holo', skala: 2.5}), {art: 'RG'})), gem = {uDreh: p.r, uKipp: k, uEcke: E, uHell: o.hell ?? 1, uMatt: o.matt || 0, uDeck: deck, ...c2}, hs = [Math.max(3, hb[0] * ac), hb[1]];
  B.sage(() => {const V = B.versatz(f); B.schattenwurf(p, hs, Math.min(ecke, hs[0]), luft, (o.schatten ?? 1) * deck, c2);
    if (sch > .002) for (const [w, t, st] of [[.24, [.95, .58, .09, .55], .30], [.08, [1, .68, .10, .7], .72]]) {const q = Math.max(8, w * h), r = Math.max(ecke, q * .8); B.leuchten({uMitte: [p.x, p.y], uHalb: hs, uRand: q * 3.2, uDreh: p.r, uEcke: [r, r, r, r], uSigma: q, uVersatz: V, ...c2}, t, st * sch * deck, .24);}
    B.male('kern', {...gem, uMitte: [p.x + dick * .3, p.y + dick], uHalb: hb, uRand: 2, uBreiter: Math.abs(Math.sin(kipp)) * dick * .7, uVersatz: V});
    if (ac > .01) {B.nimm('streifen', K.streifen); B.nimm('leer', K.leer); B.nimm('wulst', K.wulst); B.nimm('holo', holo); B.male('kachel', {...gem, uMitte: [p.x, p.y], uHalb: hb, uRand: 2, uS: s, uE: K.e, uBereich: K.mitte, uStreif: K.rect, uMarkH: [K.mw, MH], uMark: o.mark ?? 1, uBlitz: bl, uScan: o.scan ?? -999, uFarb: o.farb ?? 1, uTiefe: mix(1.5, 3, gross), uLack: o.lack ?? 1, uLod: .55 * Math.max(1, f * .45), uVersatz: V, ...li});}});}
