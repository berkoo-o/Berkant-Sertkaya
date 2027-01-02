// Muster-Führerschein als Zeichnung in beliebiger Auflösung. Karteneinheiten: 1600 x 1009 (echte Karte 85,6 x 53,98 mm, also 18,69 Einheiten je mm).
// Aufbau nach dem amtlichen Muster (Anlage 8 FeV). Immer mit „MUSTER“, erfundenen Musterdaten, eigenem Linienmuster und eigenem Hologramm: kein Abbild der echten Sicherheitsmerkmale.
//   await laden();  karte({seite: 'vorn'|'hinten', ebene: 'farbe'|'relief'|'holo', skala: 4, x, y, w, h, daten: {...}}) → OffscreenCanvas des Ausschnitts
// farbe = Aufdruck (deckend, ohne Ecken), relief = Höhe der fühlbaren Laserschrift (Grau, weiß = hoch), holo = R: Deckung, G: Farbphase, B: 0 (schwarz = nichts)
import {portrait, rng} from './portrait.js';
export const B = 1600, H = 1009, ECKE = 59;   // Eckradius 3,18 mm
const MONO = 'OcrMuster', DIN = 'DinMuster';
export async function laden() {
  const f = [new FontFace(MONO, "url(/node_modules/@fontsource/anonymous-pro/files/anonymous-pro-latin-400-normal.woff2)", {weight: '400'}), new FontFace(DIN, "local('Bahnschrift'), url(/node_modules/@fontsource/barlow-semi-condensed/files/barlow-semi-condensed-latin-500-normal.woff2)", {weight: '300 700', stretch: '75% 100%'}),
    new FontFace('HohlMuster', "url(/node_modules/@fontsource/barlow-semi-condensed/files/barlow-semi-condensed-latin-700-normal.woff2)", {weight: '700'}), new FontFace('SlabMuster', "local('Courier New Bold'), local('Courier New')", {weight: '700'})];
  await Promise.all(f.map(async x => {await x.load(); document.fonts.add(x);}));
  await document.fonts.load(`400 40px ${MONO}`);
}
// Felder in Karteneinheiten (Mitte x, Mitte y, Breite, Höhe): Ziele für Kamera und Licht
export const FELD = {nr5_letzte: [893, 560, 34, 42], nr5: [706, 560, 404, 46], f4a: [650, 380, 294, 44], f4b: [650, 500, 294, 44], name: [690, 140, 370, 46], klassen: [176, 788, 156, 40], bild: [225, 511, 376, 480],
  h_f12: [1196, 55, 60, 40], h_c1: [1118, 399, 90, 34], h_ce: [1196, 683, 320, 34], h_l: [1130, 826, 150, 34], h_unten: [235, 942, 110, 40], h_a: [1100, 256, 60, 34], h_b: [1100, 352, 60, 34]};
// ohneBild: In diesen Zeilen fehlt das Fahrzeugbild, weil die Zuschauer die 174 erraten sollen (der Traktor wäre die Lösung). wasser: 0 lässt das Wasserzeichen auf der Rückseite weg (für die vergrößerten Kacheln)
// Stimmige Musterdaten: Klasse 3 mit 18 Jahren (24.09.82, also ohne A1), umgetauscht am 22.01.25, Karte 15 Jahre gültig, CE je 5 Jahre; die 95 steht in neuen Karten nicht mehr
export const DATEN = {name: 'Mustermann', vorname: 'Erika', geb: '12.08.64', ort: 'Berlin', a4: '22.01.25', b4: '21.01.40', c4: ['Landratsamt', 'Musterhausen am See'], nr: 'B072RRE2I55', klassen: 'AM/B/BE/C1/C1E/CE/L',
  f12: {C1: '171', CE: '79(C1E>12000kg,L≤3)', L: '174,175'}, unten: '01.06', ohneBild: ['L', 'T'], f10: {AM: '24.09.82', B: '24.09.82', C1: '24.09.82', BE: '24.09.82', C1E: '24.09.82', CE: '24.09.82', L: '24.09.82'}, f11: {CE: '21.01.30'}};
const BLAU = '#33499b', BLAU2 = '#2c3f92', TINTE = '#17161a';
const BILDER = {};   // Lichtbilder je Person: daten.foto = 1 (Vorgabe) oder 2 (auch 'kurz')

function grund(g, hinten) {   // Papierfarbe: Grün außen, Rosa in der Mitte, dazu feine Linien
  const l = g.createLinearGradient(0, 0, B, 0); for (const [p, c] of hinten ? [[0, '#b9d6c0'], [.2, '#c6d8c6'], [.32, '#e6bfc4'], [.72, '#e5b9c2'], [.88, '#cfd2c6'], [1, '#b6d5bd']] : [[0, '#c3dbc6'], [.18, '#d2dccb'], [.34, '#eac6c6'], [.66, '#ebc3c3'], [.82, '#d8d4c6'], [1, '#bcd8c1']]) l.addColorStop(p, c);
  g.fillStyle = l; g.fillRect(-20, -20, B + 40, H + 40);
  const v = g.createLinearGradient(0, 0, 0, H); v.addColorStop(0, 'rgba(255,255,255,.34)'); v.addColorStop(.5, 'rgba(255,255,255,0)'); v.addColorStop(1, hinten ? 'rgba(190,120,135,.1)' : 'rgba(205,120,125,.2)'); g.fillStyle = v; g.fillRect(-20, -20, B + 40, H + 40);
  g.lineWidth = .42; for (let k = 0; k < 3; k++) {const gr = g.createLinearGradient(0, 0, B, 0); const r = [[206, 104, 116], [96, 152, 116], [150, 118, 146]][k]; for (let i = 0; i <= 10; i++) {const m = Math.sin(Math.PI * i / 10) ** 1.4, a = [.1 + .5 * m, .66 * (1 - m) + .1, .2][k]; gr.addColorStop(i / 10, `rgba(${r},${a})`);} g.strokeStyle = gr;
    const ab = [2.9, 3.3, 4.6][k], st = [.34, -.34, .9][k]; for (let i = -420; i < 780; i++) {if (i * ab + 800 * Math.abs(st) < -40 || i * ab - 800 * Math.abs(st) > H + 40) continue; g.beginPath(); for (let x = -20; x <= B + 20; x += 8) {const y = i * ab + st * (x - 800) + [5.5, 5, 1.2][k] * Math.sin(x / [61, 47, 23][k] + i * [.11, .13, .3][k]) + [3, 3, .8][k] * Math.sin(x / 19 + k); x < -19 ? g.moveTo(x, y) : g.lineTo(x, y);} g.stroke();}}
}
const text = (g, s, x, y, px, font, farbe, o = {}) => {g.save(); g.font = `${o.w || 400} ${px}px ${font}`; if (o.stretch) g.fontStretch = o.stretch; g.fillStyle = farbe; g.textBaseline = 'alphabetic'; g.letterSpacing = (o.ls || 0) + 'px'; g.textAlign = 'left';
  g.translate(x, y); if (o.rot) g.rotate(o.rot); let sx = o.sx || 1; if (o.breite) sx = o.breite / g.measureText(s).width; g.scale(sx, 1); o.hohl ? (g.strokeStyle = farbe, g.lineWidth = o.hohl, g.strokeText(s, 0, 0)) : g.fillText(s, 0, 0); g.restore();};
const PITCH = 36.72;   // Laserschrift mit fester Breite, je Zeichen gesetzt
function laser(g, s, x, y, o = {}) {   // schlanke Schrift, mit rundem Strich nachgezogen (runde Enden); die Null ist ein schmales O und bleibt offen
  const px = o.px || 62, p = o.p || PITCH; g.save(); g.font = `400 ${px}px ${MONO}`; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = g.strokeStyle = o.f || TINTE; g.lineWidth = px * .017 + (o.lw || 0); g.lineJoin = g.lineCap = 'round';
  [...s].forEach((c, i) => {if (c === ' ') return; g.save(); g.translate(x + p * (i + .5), y); if (c === '0') {c = 'O'; g.scale(.88, 1);} g.fillText(c, 0, 0); g.strokeText(c, 0, 0); g.restore();}); g.restore();}

// ---------- kleine Fahrzeuge für Spalte 9 (Grundlinie y = 0, Höhe rund 30) ----------
const rad = (g, x, r = 5) => {g.beginPath(); g.arc(x, -r, r, 0, 7); g.fill(); g.save(); g.fillStyle = '#e9ccd2'; g.beginPath(); g.arc(x, -r, r * .42, 0, 7); g.fill(); g.restore();};
const poly = (g, p) => {g.beginPath(); p.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.closePath(); g.fill();}, loch = (g, x, y, w, h) => {g.save(); g.fillStyle = '#e9ccd2'; g.fillRect(x, y, w, h); g.restore();};
const ICON = {
  rad2(g, gross) {g.lineWidth = gross ? 3 : 2.2; for (const x of [8, 42]) {g.beginPath(); g.arc(x, -9, gross ? 8.4 : 7.6, 0, 7); g.stroke();} g.beginPath(); g.moveTo(8, -9); g.lineTo(20, -20); g.lineTo(33, -20); g.lineTo(42, -9); g.moveTo(33, -20); g.lineTo(30, -29); g.lineTo(25, -29); g.stroke(); poly(g, gross ? [[10, -23], [22, -24], [34, -23], [31, -8], [18, -8]] : [[11, -23], [24, -24], [25, -19], [12, -19]]);},
  auto(g) {poly(g, [[0, -6], [1, -16], [11, -18], [18, -27], [38, -27], [46, -17], [54, -15], [55, -6]]); loch(g, 19, -24, 8, 6); loch(g, 30, -24, 8, 6); rad(g, 12); rad(g, 43);},
  quad(g) {poly(g, [[0, -6], [0, -26], [34, -26], [42, -16], [54, -14], [55, -6]]); loch(g, 25, -23, 8, 6); rad(g, 12); rad(g, 43);},
  lkw(g, l = 58) {g.fillRect(0, -28, l - 17, 21); poly(g, [[l - 15, -7], [l - 15, -24], [l - 5, -24], [l, -15], [l, -7]]); loch(g, l - 12, -21, 7, 6); rad(g, 11); if (l > 62) rad(g, 23); rad(g, l - 9);},
  bus(g, l = 60) {g.fillRect(0, -28, l, 22); for (let x = 4; x < l - 8; x += 10) loch(g, x, -25, 7, 8); rad(g, 13); if (l > 80) rad(g, 25); rad(g, l - 12);},
  haenger(g, l = 42) {g.fillRect(0, -27, l, 19); g.fillRect(l, -10, 6, 2.4); rad(g, l * .35); rad(g, l * .68);},
  trecker(g, gross) {rad(g, 12, gross ? 11 : 10); rad(g, 42, 6.5); poly(g, [[6, -18], [10, -32], [26, -32], [27, -20], [48, -18], [48, -8], [18, -8]]); loch(g, 13, -29, 10, 9);}};
const ZEILEN = [['AM', g => ICON.rad2(g)], ['A1', g => ICON.rad2(g)], ['A2', g => ICON.rad2(g, 1)], ['A', g => ICON.rad2(g, 1)], ['B1', ICON.quad], ['B', ICON.auto], ['C1', g => ICON.lkw(g)], ['C', g => ICON.lkw(g, 74)], ['D1', g => ICON.bus(g, 62)], ['D', g => ICON.bus(g, 94)],
  ['BE', g => {ICON.haenger(g); g.translate(52, 0); ICON.auto(g);}], ['C1E', g => {ICON.haenger(g); g.translate(50, 0); ICON.lkw(g, 54);}], ['CE', g => {ICON.haenger(g); g.translate(50, 0); ICON.lkw(g, 70);}], ['D1E', g => {ICON.haenger(g, 36); g.translate(44, 0); ICON.bus(g, 62);}], ['DE', g => {ICON.haenger(g, 36); g.translate(44, 0); ICON.bus(g, 92);}],
  ['L', g => ICON.trecker(g)], ['T', g => ICON.trecker(g, 1)]];
export const ZEILE_Y = i => 81 + 49.2 * i, KLASSE = k => ZEILEN.findIndex(z => z[0] === k);
const SP = [433, 667, 835, 1001, 1388];   // Spaltengrenzen 9, 10, 11, 12

const UNTER = ['FÜHRERSCHEIN · Permis de conduire · Driving Licence · Patente di guida', 'Ajokortti · Körkort · Kørekort · Rijbewijs · Prawo jazdy · Vozačka', 'Permiso de Conducción · Carta de Condução · Řidičský průkaz · Vodičský', 'Άδεια Οδήγησης · Vezetői engedély · Juhiluba · Vadītāja apliecība', 'Свидетелство за управление · Ceadúnas Tiomána · Permis de conducere', 'Vairuotojo pažymėjimas · Liċenzja tas-Sewqan · Vozniško dovoljenje'];
const stern = (g, x, y, r, f) => {g.beginPath(); for (let i = 0; i < 10; i++) {const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r * .4 : r; g[i ? 'lineTo' : 'moveTo'](x + q * Math.cos(a), y + q * Math.sin(a));} g.closePath(); f ? g.fill() : g.stroke();};

function vornFarbe(g, d) {
  grund(g, false);
  for (let i = 0; i < 12; i++) text(g, UNTER[i % 6] + ' · ' + UNTER[(i + 2) % 6], 430 - 90 * (i % 3), 150 + 61 * i, 46, DIN, 'rgba(176,118,120,.15)', {w: 700, stretch: 'normal', ls: 2});
  // Straße mit Brücke und Reifen, nur aus feinen Linien
  g.save(); g.lineWidth = .8; const R0 = [1452, 292], L = t => [R0[0] - 40 * (1 - t) - 400 * t * t, R0[1] + 520 * t], RR = t => [R0[0] + 20 - 210 * t * t, R0[1] + 520 * t];
  for (let i = 0; i < 260; i++) {const t = i / 260; if (Math.abs(t - .42) < .07 || Math.abs(t - .78) < .05) continue; const a = L(t), b = RR(t); g.strokeStyle = `rgba(190,62,128,${.3 + .2 * Math.sin(i * .9)})`; g.beginPath(); g.moveTo(...a); g.lineTo(b[0], b[1] + 5 * Math.sin(i)); g.stroke();}
  g.strokeStyle = 'rgba(40,140,140,.6)'; for (let i = 0; i < 16; i++) {g.beginPath(); g.moveTo(1262 + i * 1.5, 274 + i * 1.6); g.lineTo(1540 - i * 1.5, 274 + i * 1.6); g.stroke();} for (const x of [1296, 1484]) for (let i = 0; i < 20; i++) {g.beginPath(); g.moveTo(x + i * 1.7, 300); g.lineTo(x + i * 1.7, 330); g.stroke();}
  for (let i = 0; i < 74; i++) {const q = i / 74, rx = 62 + 76 * q, ry = 84 + 92 * q; g.strokeStyle = `rgba(104,92,176,${q > .52 ? .5 : .3})`; g.beginPath(); for (let a = 0; a <= 6.3; a += .05) {const z = q > .6 ? 3.2 * Math.sin(a * 34 + i * .8) : 0; g[a ? 'lineTo' : 'moveTo'](1408 + (rx + z) * Math.cos(a) * .92, 640 + (ry + z) * Math.sin(a));} g.stroke();}
  for (let i = 0; i < 5; i++) for (let k = 0; k < 9; k++) {const a = i * 1.2566 + k * .035; g.strokeStyle = 'rgba(104,92,176,.4)'; g.beginPath(); g.moveTo(1408 + 16 * Math.cos(a), 640 + 20 * Math.sin(a)); g.lineTo(1408 + 57 * Math.cos(a), 640 + 82 * Math.sin(a)); g.stroke();} g.restore();
  // Europafeld
  g.fillStyle = '#2f57a8'; g.fillRect(34, 38, 372, 204); g.fillStyle = '#f3c93e'; for (let i = 0; i < 12; i++) stern(g, 220 + 79 * Math.sin(i * Math.PI / 6), 140 - 79 * Math.cos(i * Math.PI / 6), 13.5, 1); text(g, 'D', 196, 169, 78, DIN, '#f4f5f7', {w: 600, breite: 48});
  text(g, 'FÜHRERSCHEIN', 436, 92, 70, DIN, '#2b3157', {w: 700, breite: 378}); text(g, 'BUNDESREPUBLIK DEUTSCHLAND', 850, 82, 60, DIN, '#4a62b4', {w: 400, breite: 684}); text(g, 'FÜHRERSCHEIN BUNDESREPUBLIK DEUTSCHLAND '.repeat(4), 851, 95, 8, DIN, '#4a62b4', {w: 600, breite: 683});
  const n = (s, x, y) => text(g, s, x, y, 47, DIN, '#4459a8', {w: 400, sx: .86}); n('1.', 436, 156); n('2.', 436, 276); n('3.', 436, 337); n('4a.', 436, 397); n('4c.', 876, 397); n('4b.', 436, 517); n('5.', 436, 577); n('7.', 436, 732); n('9.', 52, 803);
  const foto = !d.foto || d.foto === 1 ? 1 : 2; BILDER[foto] ||= portrait(undefined, undefined, foto); g.drawImage(BILDER[foto], 37, 271, 376, 480); text(g, `${d.vorname} ${d.name}`.toUpperCase(), 424, 750, 9, DIN, TINTE, {w: 600, rot: -Math.PI / 2, ls: .6});
  const M = 503; laser(g, d.name, M, 156); laser(g, d.vorname, M, 276); laser(g, d.geb, M, 337); laser(g, d.ort, 873, 337); laser(g, d.a4, M, 397); laser(g, d.c4[0], 951, 397); laser(g, d.c4[1], M, 457); laser(g, d.b4, M, 517); laser(g, d.nr, M, 577); laser(g, d.klassen, 100, 803, {px: 46, p: 25});
  unterschrift(g); text(g, 'MUSTER', 1252, 218, 66, 'SlabMuster', '#16161a', {w: 700, breite: 292}); text(g, d.druck ?? '© 2013', 53, 971, 20, DIN, '#7a5a5c');   // druck: Aufdruck unten links, '' = keiner (Karten vor 2013)
}
function unterschrift(g) {   // frei geschwungen, keine echte Unterschrift
  g.save(); g.strokeStyle = '#1b1a20'; g.lineCap = g.lineJoin = 'round'; const P = [[514, 748], [556, 706], [606, 655], [668, 592], [700, 578], [676, 612], [640, 664], [628, 690], [650, 682], [690, 640], [712, 622], [704, 648], [694, 676], [714, 672], [740, 648], [744, 662], [736, 680], [760, 676], [790, 640], [820, 600], [806, 626], [782, 668], [786, 684], [812, 668], [828, 656], [824, 674], [836, 680], [862, 656], [856, 676], [878, 678], [900, 656], [894, 674], [912, 676], [936, 654], [930, 674], [950, 674], [974, 654], [970, 672], [994, 666], [1040, 660]];
  const cr = (a, b, c, e, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t * t * t); let v = P[0]; for (let i = 0; i < P.length - 1; i++) for (let k = 1; k <= 14; k++) {const t = k / 14, a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], e = P[Math.min(P.length - 1, i + 2)], q = [cr(a[0], b[0], c[0], e[0], t), cr(a[1], b[1], c[1], e[1], t)];
    const auf = q[1] < v[1]; g.lineWidth = (auf ? 1.5 : 2.7) + .4 * Math.sin(i * 1.7) + .25 * Math.sin(k * 2.1 + i); g.globalAlpha = .86 + .12 * Math.sin(i * 2.3 + k * .4); g.beginPath(); g.moveTo(...v); g.lineTo(...q); g.stroke(); v = q;} g.restore();}

function hintenFarbe(g, d) {
  grund(g, true); if (d.wasser !== 0) for (let i = 0; i < 9; i++) text(g, 'MUSTER · MODELL · '.repeat(6), i === 8 ? 345 : i % 2 ? -330 : -120, 200 + 97 * i, 62, DIN, 'rgba(255,250,250,.36)', {w: 700, stretch: 'normal', ls: 3});
  const n = (s, x, y) => text(g, s, x, y, 40, DIN, '#2d3f8c', {w: 400, sx: .9}); n('13.', 30, 122); n('14.(10.)', 30, 216); n('12.', 112, 957);
  g.strokeStyle = BLAU2; g.lineWidth = 1.7; g.beginPath(); for (let i = 0; i <= 17; i++) {g.moveTo(SP[0], ZEILE_Y(i)); g.lineTo(SP[4], ZEILE_Y(i));} for (const x of SP.slice(1, 4)) {g.moveTo(x, 36); g.lineTo(x, ZEILE_Y(17));} g.stroke();
  [[545, '9.'], [740, '10.'], [905, '11.'], [1176, '12.']].forEach(([x, s]) => n(s, x - 10, 70));
  ZEILEN.forEach(([k, f], i) => {const y = ZEILE_Y(i + 1); g.save(); text(g, k, 440, y - 8, 41, DIN, BLAU2, {w: 400, sx: .95}); g.fillStyle = g.strokeStyle = BLAU2; g.translate(k.length > 2 ? 522 : 517, y - 7); g.scale(.98, .98); if (!d.ohneBild?.includes(k)) f(g); g.restore();
    const hat = d.f10[k]; const strich = (x, w) => {g.strokeStyle = TINTE; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y - 24); g.lineTo(x + w, y - 24); g.stroke();};
    if (hat) laser(g, hat, 681, y - 9, {px: 31, p: 17.9}); else {strich(706, 92); strich(873, 92);} if (d.f11[k]) laser(g, d.f11[k], 848, y - 9, {px: 31, p: 17.9}); if (d.f12[k]) laser(g, d.f12[k], 1012, y - 9, {px: 31, p: 17.9});});
  if (d.unten) laser(g, d.unten, 176, 957, {px: 40, p: 23.5});
  g.fillStyle = 'rgba(250,246,244,.82)'; g.beginPath(); g.roundRect(66, 590, 322, 108, 14); g.fill(); text(g, 'MUSTER', 110, 668, 62, 'SlabMuster', 'rgba(60,58,64,.8)', {w: 700, breite: 232});
  text(g, 'FÜHRERSCHEIN '.repeat(13), SP[0], 929, 9, DIN, BLAU2, {w: 600, breite: SP[4] - SP[0]});
  const e = ['1. Name  2. Vorname  3. Geburtsdatum und -ort  4a. Ausstellungsdatum', '4b. Ablaufdatum  4c. Ausstellungsbehörde  5. Führerscheinnummer', '10. Gültig ab  11. Gültig bis  12. Beschränkungen/Zusatzangaben']; e.forEach((s, i) => text(g, s, 1489 + i * 36, 930, 28, DIN, '#3a4a92', {w: 500, rot: -Math.PI / 2, sx: .93}));
}
function relief(g, d, hinten) {   // fühlbare Schrift: Name, Geburtsdatum, Nummer liegen höher als der Rest
  g.fillStyle = '#000'; g.fillRect(-20, -20, B + 40, H + 40); const hoch = {f: '#fff', lw: 1.2}, flach = {f: '#4a4a4a'}, M = 503;
  if (!hinten) {laser(g, d.name, M, 156, hoch); laser(g, d.geb, M, 337, hoch); laser(g, d.ort, 873, 337, hoch); laser(g, d.nr, M, 577, hoch); laser(g, d.vorname, M, 276, flach); laser(g, d.a4, M, 397, flach); laser(g, d.b4, M, 517, flach); laser(g, d.c4[0], 951, 397, flach); laser(g, d.c4[1], M, 457, flach); laser(g, d.klassen, 100, 803, {px: 46, p: 25, ...flach});}
  else {for (const [k, i] of ZEILEN.map((z, i) => [z[0], i])) {const y = ZEILE_Y(i + 1) - 9; if (d.f10[k]) laser(g, d.f10[k], 681, y, {px: 31, p: 17.9, ...flach}); if (d.f11[k]) laser(g, d.f11[k], 848, y, {px: 31, p: 17.9, ...flach}); if (d.f12[k]) laser(g, d.f12[k], 1012, y, {px: 31, p: 17.9, ...flach});} if (d.unten) laser(g, d.unten, 176, 957, {px: 40, p: 23.5, ...flach});}
}
function holo(g, d, hinten) {   // eigenes Hologramm: Sterne, Straße, Lenkrad und „MUSTER“-Wellen
  g.fillStyle = '#000'; g.fillRect(-20, -20, B + 40, H + 40); const f = (a, p) => `rgb(${Math.round(255 * a)},${Math.round(255 * (((p % 1) + 1) % 1))},0)`; g.lineJoin = 'round';
  if (hinten) {for (let y = -40; y < H + 40; y += 46) {g.fillStyle = f(.9, y / 300); g.save(); g.translate(1418, y); g.beginPath(); g.moveTo(-15, 0); g.lineTo(15, -26); g.lineTo(15, 14); g.lineTo(-15, 40); g.fill(); g.restore();} for (let i = 0; i < 9; i++) text(g, 'MUSTER', 1428, 110 * i + 90, 17, DIN, '#000', {w: 700, rot: -Math.PI / 2, ls: 2}); return;}
  const welle = (s, x0, y0, px, amp, len, hohl, p0, dx) => {g.save(); g.font = `700 ${px}px HohlMuster`; let x = x0; for (const c of s) {const w = g.measureText(c).width + dx, y = y0 + amp * Math.sin(x / len), a = Math.atan(amp / len * Math.cos(x / len)); g.save(); g.translate(x, y); g.rotate(a); if (hohl) {g.strokeStyle = f(.95, p0 + x / 900); g.lineWidth = 1.6; g.strokeText(c, 0, 0);} else {g.fillStyle = f(.85, p0 + x / 900); g.fillText(c, 0, 0);} g.restore(); x += w;} g.restore();};
  welle('MUSTER  MUSTER  MUSTER  MUSTER', -40, 262, 84, 30, 210, 0, 0, 8); welle('FÜHRERSCHEIN  MUSTER  FÜHRERSCHEIN', 380, 742, 92, 44, 260, 1, .3, 7);
  for (let i = 0; i < 24; i++) {const x = 20 + i * 42, y = 118 + 62 * (i / 23) ** 2, s = .6 + i / 40; g.strokeStyle = f(.9, i / 24); g.lineWidth = 1.8; g.beginPath(); g.moveTo(x, y - 11 * s); g.lineTo(x + 22 * s, y - 11 * s); g.lineTo(x + 32 * s, y); g.lineTo(x + 22 * s, y + 11 * s); g.lineTo(x, y + 11 * s); g.lineTo(x + 10 * s, y); g.closePath(); g.stroke();}
  const umriss = (x, y, s, p, zug) => {g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = f(.9, p); g.lineWidth = 1.5; g.beginPath(); zug(); g.stroke(); g.restore();}, rd = x => {g.moveTo(x + 9, 0); g.arc(x, 0, 9, 0, 7); g.moveTo(x + 4, 0); g.arc(x, 0, 4, 0, 7);};
  umriss(1020, 156, 1, .1, () => {g.moveTo(-4, -4); g.lineTo(-2, -18); g.lineTo(16, -22); g.lineTo(28, -38); g.lineTo(62, -38); g.lineTo(76, -22); g.lineTo(92, -18); g.lineTo(94, -4); g.closePath(); rd(16); rd(74);}); umriss(1150, 156, 1, .45, () => {g.rect(-4, -44, 108, 40); for (let i = 0; i < 5; i++) g.rect(3 + i * 20, -38, 15, 15); rd(20); rd(82);});
  for (let i = 0; i < 9; i++) for (let k = 0; k < 4; k++) {g.strokeStyle = f(.8, i / 9 + k * .1); g.lineWidth = 1.5; stern(g, 120 + 76 * i, 905 - 120 * Math.sin(i / 2.6), 34 - 7.5 * k);}
  g.save(); g.translate(330, 672); g.scale(.62, .62); for (let k = 0; k < 9; k++) {g.strokeStyle = f(.95, k / 9); g.lineWidth = 1.7; g.beginPath(); g.arc(0, 0, 112 - 4 * k, 0, 7); g.stroke();} for (let a = 0; a < 3; a++) for (let k = -4; k < 5; k++) {const t = a * 2.094 + Math.PI / 2; g.strokeStyle = f(.95, a / 3 + k / 14); g.beginPath(); g.moveTo(30 * Math.cos(t + k * .09), 30 * Math.sin(t + k * .09)); g.lineTo(80 * Math.cos(t + k * .034), 80 * Math.sin(t + k * .034)); g.stroke();} for (let k = 0; k < 5; k++) {g.strokeStyle = f(.95, k / 5); g.beginPath(); g.arc(0, 0, 30 - 5 * k, 0, 7); g.stroke();} g.restore();
  for (let i = 0; i < 46; i++) {const t = i / 46; g.strokeStyle = f(.45, t * 2); g.lineWidth = 1.2; g.beginPath(); g.moveTo(880 + 240 * t, 1009); g.bezierCurveTo(960 + 170 * t, 860, 1180 + 60 * t, 700 + 30 * t, 1330 + 6 * t, 470 + 20 * t); g.stroke();}
}
export function karte({seite = 'vorn', ebene = 'farbe', skala = 4, x = 0, y = 0, w = B, h = H, daten = {}} = {}) {
  const c = new OffscreenCanvas(Math.round(w * skala), Math.round(h * skala)), g = c.getContext('2d'), d = {...DATEN, ...daten}, hi = seite === 'hinten'; g.scale(skala, skala); g.translate(-x, -y);
  if (ebene === 'farbe') hi ? hintenFarbe(g, d) : vornFarbe(g, d); else if (ebene === 'relief') relief(g, d, hi); else holo(g, d, hi); return c;
}
