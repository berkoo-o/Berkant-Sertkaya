// Szene 6 „offen“ mit Schluss (44,28 bis 51,96, danach übernimmt Szene 1). Ablauf: Schwarze Balken laufen die ganze Tabelle hinunter, nur die 174 bleibt frei. Sie reißt sich los und wird größer als alle Zahlen davor, der Raum zieht sich dunkel um sie zusammen.
// Darunter fährt die Antwortzeile heraus, „= Du da…“ wird noch geschrieben, dann knallt der Aktenbalken darüber. Die Zeile dreht sich um und ist jetzt das Kommentarfeld. Zum Schluss schwingt Karte A nach vorn und landet genau in START.
// Die Lösung ist nirgends zu sehen: Die Balken decken in JEDER Zeile auch das Fahrzeugbild zu, neben der 174 die 175. Die geschriebenen Buchstaben „Du da“ stehen so auch in den anderen Antworten und verraten nichts.
import * as B from './buehne.js'; import * as K from './karten.js'; import * as R from './requisiten.js'; import {ZEILE_Y, KLASSE} from '../karte/karte.js';
import {cl, mix, lmix, ss, sanft, gleit, rein, raus, puls, ruck, einschlag, haltung, TAU} from './bewegung.js'; import {SZENE, MITTE, START, W} from './zeit.js';
const PI = Math.PI, [VON, BIS] = SZENE[6];

// ---------- Zeiten ----------
const T = {welle: [44.38, 44.74], mark: [44.58, 44.78], los: 44.80, da: 45.27, fern: [44.84, 45.38], zeile: [45.90, 46.34], tipp: [46.33, 46.41, 46.49, 46.55, 46.63], balken: 46.72, nein: W('nicht', 47) + .01, zug: 47.72, um: [48.34, 48.72], feld: [49.01, 49.11, 49.21, 49.31, 49.41, 49.51], knopf: [49.60, 49.74], weg: [50.20, 50.27], hol: [50.38, 50.62], wurf: [50.60, 51.50], strich5: [51.56, 51.78]};

// ---------- Balken auf der Rückseite (Karteneinheiten): jede Zeile der Tabelle ganz, nur die 174 bleibt frei ----------
const L0 = KLASSE('L'), reihe = i => ZEILE_Y(i) + 25, zeit = i => mix(...T.welle, i / 16), leiste = (i, a, b, ta = zeit(i), kraft = .7) => ({u: (a + b) / 2, v: reihe(i), b: b - a, h: 42, ta, kraft});
const BALKEN = [{u: 236, v: 944, b: 152, h: 46, ta: 44.345, kraft: .8}, ...Array.from({length: 17}, (_, i) => i === L0 ? [leiste(i, 437, 1006), leiste(i, 1072, 1385, zeit(i) + .05, 1.6)] : [leiste(i, 437, 1385)]).flat()], ZUG = .11;

// ---------- Lagen im Bild: ein Block, links bündig mit der Schrift, rechts frei für die Knöpfe ----------
const ZAHL = '=174', LINKS = 84, BREIT = 806, MX = LINKS + BREIT / 2, GROSS = {x: 540, y: 985, h: 478}, OBEN = {x: MX, y: 846, h: BREIT / K.kachelmass(ZAHL).b}, TEXT = ' = Du da', HZ = BREIT / K.kachelmass('=' + TEXT).b, UNTEN = 1160;
const HINTEN = {...MITTE, kipp: PI}, FERN = t => {const u = gleit(...T.zeile, t); return {x: mix(540, MX, u), y: mix(985, OBEN.y, u), s: .36, r: .04, kipp: PI, luft: 30};};
const EINH = HZ / 60.4, stelle = i => LINKS + (2.84 + 36.72 * (i + .5)) * EINH;   // Mitte des i-ten Zeichens in der Antwortzeile

// ---------- Karte A ----------
function karteA(t) {
  const f = gleit(...T.fern, t, .25, .5), u = gleit(T.hol[1] - .04, T.wurf[1], t, .38, .02), q = t - T.wurf[1], ende = ss(0, .07, q) * (1 - ss(51.78, 51.94, t)), bogen = Math.sin(PI * u); let o = haltung(HINTEN, FERN(t), f); if (u > 0) o = haltung(o, {...START, kipp: PI}, u); o.y += (START.y - OBEN.y) * (sanft(T.hol[0] - .02, T.wurf[0] + .34, t) * (1 - u));
  let y = 0, r = 0; for (const b of BALKEN) {const k = ruck(t - b.ta, 6.5, 15) * b.kraft; o.x += 2.6 * k; r += .0011 * k; y += 1.6 * k;}
  o.kipp = PI - .30 * (ss(...T.hol, t) * (1 - ss(T.wurf[0], T.wurf[0] + .34, t))) + PI * u; o.s *= 1 + .10 * bogen - .026 * ruck(q, 3.0, 9) * ende; o.luft += 150 * bogen; o.y += y + 6 * bogen + 8 * ruck(q, 3.4, 9) * ende; o.r += r - .05 * bogen + .016 * ruck(q, 3.0, 8) * ende;
  const k = ss(T.los + .02, T.da + .05, t) * (1 - ss(T.hol[0] + .02, T.wurf[0] + .28, t)); return {o, dunkel: k};}

// ---------- Die 174 ----------
function zahl(t, a) {
  const sitz = K.stelle('A.174', a), z = cl((t - T.los) / (T.da - T.los)), u = z ** 3 * (4 - 3 * z), q = t - T.da, hoch = gleit(...T.zeile, t, .3, .45); let o = {...sitz, luft: .3, blitz: .9 * ss(T.los - .10, T.los + .04, t), kipp: 0};
  if (t > T.los) {o = {...haltung({...sitz, luft: 2}, {...GROSS, h: GROSS.h * 1.07, r: -.022, luft: 96}, u)}; o.y -= 40 * Math.sin(PI * u); o.r += .10 * Math.sin(PI * Math.min(1, z * 1.1)) * (1 - z); o.kipp = -.55 * Math.sin(PI * z) * (1 - z) ** .6; o.blitz = mix(.9, 1, u);}
  if (q > 0) {const e = Math.exp(-5.4 * q), c = Math.cos(TAU * 1.75 * q); o.h = GROSS.h * (1 + .07 * e * c) * (1 + .012 * ss(.3, 1.2, q)); o.r = -.022 * e * Math.cos(TAU * 1.3 * q); o.kipp = .20 * Math.exp(-3.6 * q) * Math.sin(TAU * .95 * q); o.luft = 60 + 36 * e * c; o.blitz = .16 + .84 * Math.exp(-3.2 * q); o.scan = q > .12 && q < .75 ? mix(-2.6, 2.6, (q - .12) / .63) : -999;}
  if (hoch > 0) {o = {...haltung(o, {...OBEN, r: 0, kipp: 0, luft: 44}, hoch), scan: o.scan}; o.blitz = mix(o.blitz, .10, hoch);}
  const s = ruck(t - T.balken, 5.2, 10), p = puls(t, W('es', 49) - .02, .14, .5); o.y += -9 * s; o.r += .006 * s; o.h *= 1 + .022 * p; o.blitz = Math.max(o.blitz, .8 * p); const l = (t - T.zug) / .62; if (l > 0 && l < 1) o.scan = mix(-2.6, 2.6, l);
  o.x += 1240 * rein(T.weg[1], T.weg[1] + .30, t, 2.3) - 16 * puls(t, T.weg[1] - .12, .12, .08); o.r += .10 * rein(T.weg[1], T.weg[1] + .30, t, 2); return o;}

// ---------- Antwortzeile, Balken, Kommentarfeld ----------
function lageZeile(t, z) {   // fährt unter der 174 hervor, schüttelt auf „nicht“ einmal den Kopf, dreht sich und fliegt am Ende nach rechts hinaus
  const u = gleit(...T.zeile, t, .28, .42), q = t - T.balken, s = ruck(q, 6, 11), n = t - T.nein, w = T.weg[0]; return {x: mix(z.x, MX, u) + 15 * ruck(n, 3.6, 6.5) + 1240 * rein(w, w + .30, t, 2.3) - 16 * puls(t, w - .12, .12, .08), y: mix(z.y, UNTEN, u) + 13 * s, r: -.007 * s + .010 * ruck(n, 3.6, 6.5) + .07 * rein(w, w + .30, t, 2), luft: mix(6, 24, u)};}
const wende = t => gleit(...T.um, t, .42, .10);
let FELD = {}, ZEILE = [], IRIS = null;
// Papier der Antwortzeile: wie die Karte, aber ohne deren Grundschrift, damit nichts wie eine durchscheinende Antwort aussieht. n = schon geschriebene Buchstaben nach dem Gleichheitszeichen
function papier(n) {
  const s = 2, c = new OffscreenCanvas(BREIT * s, Math.round(HZ * s)), g = c.getContext('2d'); g.scale(s, s); g.beginPath(); g.roundRect(0, 0, BREIT, HZ, 13); g.clip(); const v = g.createLinearGradient(0, 0, BREIT * .5, HZ * 1.6); v.addColorStop(0, '#f4d3d3'); v.addColorStop(1, '#e8bac0'); g.fillStyle = v; g.fillRect(0, 0, BREIT, HZ);
  g.lineWidth = 1.5; g.strokeStyle = 'rgba(196,84,118,.30)'; for (let i = -30; i < 34; i++) {g.beginPath(); for (let x = -10; x <= BREIT + 10; x += 12) g.lineTo(x, i * 10 + x * .22 + 9 * Math.sin(x / 120 + i * .09)); g.stroke();}
  const t = new OffscreenCanvas(c.width, c.height), d = t.getContext('2d'), e = EINH * s, schreib = (f, dx, dy) => {d.font = `400 ${62 * e}px OcrMuster`; d.textAlign = 'center'; d.lineJoin = d.lineCap = 'round'; d.lineWidth = 62 * e * .046; d.fillStyle = d.strokeStyle = f; [...TEXT.slice(0, n ? [2, 4, 5, 6, 7, 8][n] : 2)].forEach((z, i) => {if (z === ' ') return; const x = (stelle(i) - LINKS) * s + dx, y = (HZ / 2 + 19.5 * EINH) * s + dy; d.fillText(z, x, y); d.strokeText(z, x, y);});};
  g.setTransform(1, 0, 0, 1, 0, 0); schreib('#17161a', 0, 0); g.save(); g.filter = 'blur(5px)'; g.globalAlpha = .38; g.drawImage(t, 3, 6); g.restore(); g.drawImage(t, 0, 0); d.clearRect(0, 0, t.width, t.height); schreib('#fff4e6', 0, 0); d.globalCompositeOperation = 'destination-out'; schreib('#000', 2.5, 4); d.globalCompositeOperation = 'source-over'; g.filter = 'blur(1.2px)'; g.globalAlpha = .34; g.drawImage(t, 2, 3);   // Lichtkante oben links: die Schrift ist fühlbar wie auf der Karte
  g.filter = 'none'; g.globalAlpha = .8; g.lineWidth = 3; g.strokeStyle = '#fbe9e6'; g.beginPath(); g.roundRect(1.5, 1.5, c.width - 3, c.height - 3, 25); g.stroke(); return B.motiv(c, s);}
const zustand = t => {const n = T.feld.filter(a => t >= a).length, k = Math.round(cl((t - T.knopf[0]) / (T.knopf[1] - T.knopf[0])) * 5), tipp = t - T.feld[5], an = tipp < .10 || ((tipp - .10) % .56) >= .22; return n < 6 ? `${n}|1|0` : `6|${an ? 1 : 0}|${k}`;};
function zeile(t, z) {
  const o = lageZeile(t, z), k = PI * wende(t); if (k < PI / 2) {
    const g = mix(z.h / OBEN.h * .97, 1, ss(T.zeile[0], T.zeile[1], t)), n = t < T.balken + .1 ? T.tipp.filter(a => t >= a).length : 0, l = n ? t - T.tipp[n - 1] : 9; B.form({...o, b: BREIT * g, h: HZ * g, ecke: 13, kipp: k, farbe: '#eec6c8', farbe2: '#e3aeb4', dick: 4.5}); B.bild(ZEILE[n], {...o, luft: 0, b: BREIT * g, kipp: k, lack: .9});
    if (l < .4) B.schein({x: stelle([0, 3, 4, 4, 6, 7][n]) + 36 + o.x - MX, y: o.y + 8, b: 5, h: 50, weite: 15, farbe: [1, .55, .12], deckend: 0, darueber: .6, kraft: 1.5 * Math.exp(-16 * l)});   // der Laser glüht an der Stelle nach, die er gerade geschrieben hat
  } else {const q = t - T.um[1], M = FELD[zustand(t)], p = 1 + .11 * ruck(q + .03, 2.8, 8), kn = puls(t, T.knopf[0], .10, .26); B.bild(M, {...o, b: BREIT * 880 / 868 * p, kipp: k - PI + .17 * ruck(q, 2.5, 9), luft: 26 + 30 * (1 - wende(t))});
    if (kn > .01) {const m = BREIT / 868 * p, x = o.x + (798 - 440) * m, y = o.y + (84 - 88) * m; B.bild(M, {x, y, anker: 'knopf', b: BREIT * 880 / 868 * p * (1 + .15 * kn), zuschnitt: {x, y, b: 114 * m * (1 + .15 * kn), h: 114 * m * (1 + .15 * kn), ecke: 57 * m * (1 + .15 * kn)}});}}}

function balkenDrauf(t, z) {   // fällt vom Zuschauer her auf die Zeile, liegt deshalb immer über der 174, und dreht sich nachher mit der Zeile weg
  const o = lageZeile(t, z), k = PI * wende(t), b = einschlag(t, T.balken, .14, .02, 7, 15), h = cl(-b), v = 1 + .85 * h; if (b <= -1 || k >= PI / 2) return; const c = Math.cos(k), p = x => x * c / (1 + x * Math.sin(k) / 2600), l = p(stelle(2.55) - MX), r = p(BREIT / 2 - 20), m = (l + r) / 2, nah = 1 + m * Math.sin(k) / 2600;
  B.balken({x: o.x + m + 980 * h, y: o.y - 210 * h, b: (r - l) / Math.max(c, .02) * v, h: HZ * .70 * v / nah, r: o.r - .012 - .13 * h, kipp: k, luft: 5 + 150 * h, dick: 4, ecke: 7});}

// ---------- Licht: Der Raum zieht sich um die Zahl zusammen ----------
const enge = t => gleit(T.los - .04, T.da + .16, t, .3, .5) * (1 - sanft(50.30, 51.15, t));
export const szene = {
  async laden() {
    await R.laden(); const text = '174 = ', mach = (n, strich, k) => {FELD[`${n}|${strich}|${k}`] = B.motiv(R.kommentarfeld({text: text.slice(0, n), strich, aktiv: k / 5}));}; for (let n = 0; n <= 6; n++) mach(n, 1, 0); mach(6, 0, 0); for (let k = 1; k <= 5; k++) for (const s of [0, 1]) mach(6, s, k);
    ZEILE = [0, 1, 2, 3, 4, 5].map(papier);
    const c = new OffscreenCanvas(800, 1000), g = c.getContext('2d'); g.translate(400, 500); g.scale(1, .86); const v = g.createRadialGradient(0, 0, 0, 0, 0, 340); for (let i = 0; i <= 24; i++) {const r = i / 24, a = ss(.20, .74, r); v.addColorStop(r, `rgba(1,5,24,${(.90 * a).toFixed(4)})`);} g.fillStyle = v; g.fillRect(-400, -600, 800, 1200); IRIS = B.motiv(c, .25);},
  ansicht(t) {const q = t - T.da, b = t - T.balken, l = t - T.wurf[1], e = enge(t), ab = 1 - ss(50.2, 50.9, t), ende = ss(0, .07, l) * (1 - ss(51.78, 51.94, t));
    return {x: 540, y: 985, z: 1 + .020 * ss(VON + .04, T.los + .1, t) * (1 - ss(T.los + .1, T.da + .2, t)) + (.006 * ss(T.da + .2, T.zeile[0], t) + .026 * ss(T.balken, 49.9, t)) * ab + .020 * Math.max(0, q) ** 0 * (q > 0) * (1 - Math.exp(-30 * Math.max(0, q))) * Math.exp(-6 * Math.max(0, q)) * ab + .030 * ruck(b, 3.4, 10) * ab, sx: 11 * ruck(q, 6, 9) + 17 * ruck(b, 8, 10) + 4 * ruck(l, 7, 11) * ende, sy: 8 * ruck(q, 5, 9) + 24 * ruck(b + .004, 7, 10) * (b > 0) + 6 * ruck(l, 6.5, 11) * ende, r: .006 * ruck(b, 6, 9),
      dunkel: .55 * e, warm: {x: 540, y: 985, weite: 620, farbe: [.16, .40, 1], kraft: .20 * e}};},
  zeichne(t) {
    const {o: a, dunkel: k} = karteA(t), vorn = Math.cos(a.kipp) >= 0, fern = {matt: k, hell: lmix(1, .26, k), farb: 1 - .75 * Math.sqrt(k), unsch: 5 * k}, zug5 = cl((t - T.strich5[0]) / (T.strich5[1] - T.strich5[0]));
    K.karte('A', {...a, ...fern, mulde: !vorn && t > T.los + .015 ? K.mulde('A.174') : null, marken: vorn ? (zug5 > 0 ? [K.marke('A.5', zug5)] : []) : t < T.los + .015 && t > T.mark[0] ? [K.marke('A.174', cl((t - T.mark[0]) / (T.mark[1] - T.mark[0])))] : []});
    if (!vorn) for (const b of BALKEN) {const g = einschlag(t, b.ta, ZUG, .012, 7, 17); if (g <= -1) continue; const w = 1 + g, [x, y] = K.ort(a, b.u, b.v), s = (w / 2 - .5) * b.b * a.s, c = Math.cos(a.kipp); B.balken({x: x - c * s * Math.cos(a.r), y: y - c * s * Math.sin(a.r), b: b.b * a.s * w, h: b.h * a.s, r: a.r, kipp: a.kipp - PI, luft: 3.2, ecke: 3, dick: 1.6, schatten: .7, unsch: fern.unsch, matt: .6 * k, hell: 1 - .3 * k});}
    if (vorn && t > T.strich5[1]) K.kachel('A.5', {...K.stelle('A.5', a), luft: .3, blitz: 0, deck: ss(T.strich5[1], T.strich5[1] + .08, t)});   // genau so beginnt Szene 1
    const e = enge(t), z = zahl(t, a), mitte = gleit(...T.zeile, t); if (e > .001) B.mitAnsicht({}, () => B.bild(IRIS, {x: mix(z.x > 540 ? 540 : z.x, 500, mitte), y: mix(985, 985, mitte), groesse: lmix(3.6, 1, e) * (1 - .10 * puls(t, T.balken - .02, .06, .5)), deck: ss(0, .35, e)}));
    if (t > T.zeile[0] && t < T.weg[0] + .32) zeile(t, z);
    if (t > T.los - .12 && t < T.weg[1] + .32) K.kachel(ZAHL, z); if (t > T.balken - .2 && t < T.um[1]) balkenDrauf(t, z);}};

// ---------- Ereignisse für den Ton ----------
const px = x => +((x - 540) / 540).toFixed(2);
export const EREIGNISSE = [{t: BALKEN[0].ta, was: 'balken', dauer: .11, x: -.6}, ...[1, 6, 11].map(i => ({t: zeit(i) - .02, was: 'balken', dauer: .11, x: .05})), {t: zeit(L0) + .05, was: 'balken_schwer', dauer: .11, x: .4}, {t: T.los, was: 'losreissen', dauer: T.da - T.los, x: .2}, {t: T.da, was: 'gross', dauer: .6, x: 0}, {t: T.da - .3, was: 'raum_dunkel', dauer: .8, x: 0},
  {t: T.zeile[0], was: 'zeile_heraus', dauer: T.zeile[1] - T.zeile[0], x: px(MX)}, ...T.tipp.filter((_, i) => i !== 2).map((t, i) => ({t, was: 'laser', dauer: .05, x: px(stelle(3 + i))})), {t: T.balken, was: 'balken_schwer', dauer: .5, x: 0}, {t: T.nein, was: 'kopfschuetteln', dauer: .35, x: px(MX)}, {t: T.zug, was: 'lichtzug', dauer: .6, x: px(MX)},
  {t: T.um[0], was: 'umdrehen', dauer: T.um[1] - T.um[0], x: px(MX)}, {t: T.um[1] - .02, was: 'kommentar', dauer: .25, x: px(MX)}, ...T.feld.map((t, i) => ({t, was: 'tippen', dauer: .05, x: px(290 + 38 * i)})), {t: T.knopf[0], was: 'knopf', dauer: .2, x: px(817)}, {t: T.weg[0] + .04, was: 'weggezogen', dauer: .3, x: .6},
  {t: T.hol[0], was: 'fahrt', dauer: .4, x: 0}, {t: T.wurf[0] + .1, was: 'umdrehen', dauer: T.wurf[1] - T.wurf[0] - .1, x: 0}, {t: T.wurf[1], was: 'karte_landet', dauer: .25, x: 0}, {t: T.strich5[0], was: 'marker', dauer: T.strich5[1] - T.strich5[0], x: .1}];
