// Szene 3 „Brille“ (26,86 bis 35,83): Karte A fegt die ungültige C beiseite, dreht sich schwer auf die Rückseite, Nahsicht auf die unterste Zeile, 01.06 hebt sich groß ab. Ohne Brille verschwimmt alles, in den Gläsern steht 01.06 gestochen scharf, auf „fahren“ klappt die Schärfe auf.
// Auf „Ohne“ geht die Brille wieder, alles verschwimmt, auf „fünfundzwanzig“ klatscht der Verwarnungszettel darauf. Er bleibt auf Karte A liegen, bis Szene 4 ihn mit Karte B zudeckt.
import * as B from './buehne.js'; import * as K from './karten.js'; import * as R from './requisiten.js'; import {cl, mix, lmix, ss, sanft, gleit, rein, raus, puls, feder, ruck, zufall, haltung, TAU} from './bewegung.js'; import {SZENE, MITTE, W, WE} from './zeit.js'; import {szene as vorher} from './s2_datum.js';
const PI = Math.PI, [VON, BIS] = SZENE[3], ALLEIN = +(new URLSearchParams(location.search).get('nur') || 0) === 3;
let BRILLE, MASKE, GLAS, ZETTEL, KREUZ;

// ---------- Zeiten ----------
const T = {rein: [VON, 27.36], weg: [26.93, 27.34], dreh: [W('dreh') + .02, 28.03], nah: [27.97, 28.66], mark: [W('Null', 28), 28.98], hebt: [W('Punkt') - .04, 29.66], auf: [29.30, 30.02], unsch: [W('nur', 30) - .04, 31.18], brille: [31.00, 31.72], klapp: [W('fahren', 32) - .02, 33.00], ab: [W('Ohne', 33) - .03, 33.88], glanz: W('Kontaktlinsen') + .06, zettel: W('fünfundzwanzig') - .01, kreuz: W('Euro') - .01};

// ---------- Karte A ----------
function karteA(t) {
  const u = gleit(...T.rein, t, .16, .58), [p, q] = T.dreh, f = gleit(p, q, t, .46, .24), hub = Math.sin(PI * cl((t - p) / (q - p)) ** .9), auf = t - q; const o = haltung({x: -600, y: 940, s: .66, r: -.13, luft: 90}, MITTE, u);
  o.kipp = PI * f - .07 * puls(t, p - .10, .12, .16) + .05 * ruck(auf, 4.2, 11); o.luft = 12 + (o.luft - 12) + 34 * hub; o.s *= 1 + .040 * hub - .020 * ruck(auf, 4.5, 10); o.y += -6 * hub + 9 * ruck(auf, 4.5, 10); o.r += .028 * hub - .008 * ruck(auf, 3.6, 9); return o;}
function alteC(t) {   // Karte C mit Stempel: wird nach rechts hinausgefegt (gezeichnet von Szene 2, hier nur verschoben)
  const w = rein(...T.weg, t, 1.9); if (ALLEIN || w >= 1) return; const v = B.sicht(); B.mitAnsicht({...v, x: v.x - 1240 * w, r: v.r + .085 * w}, () => vorher.zeichne(VON - .0005));}

// ---------- Ansicht: Nahsicht auf die unterste Zeile wie in Szene 1 ----------
const ZEILE = {u: 203, v: 944, b: 222, h: 52}, NAH = {u: 203, v: 944, x: 572, y: 885, z: 4.4, r: -.022}, nah = t => gleit(...T.nah, t, .36, .44) * (1 - gleit(...T.auf, t, .30, .46)), dimm = t => ss(27.95, 28.36, t) * (1 - ss(29.62, 29.98, t));
const zuB = (o, v) => {const [x, y] = B.zuBild(o.x, o.y, v); return {...o, x, y, h: o.h * v.z, r: (o.r || 0) + v.r, luft: (o.luft || 0) * v.z};};
const zuS = (o, v) => {const c = Math.cos(v.r) / v.z, s = Math.sin(v.r) / v.z, X = o.x - 540 - v.sx, Y = o.y - 985 - v.sy; return {...o, x: v.x + c * X + s * Y, y: v.y - s * X + c * Y, h: o.h / v.z, r: (o.r || 0) - v.r, luft: (o.luft || 0) / v.z};};
function wucht(t) {const d = t - T.dreh[1], n = t - T.nah[1], b = t - T.brille[1], z = t - T.zettel;
  return {x: 540, y: 985, z: 1 + .050 * ss(30.0, 33.3, t) * (1 - ss(33.5, 35.75, t)) - .012 * ruck(d, 3.2, 8) + .010 * ruck(n, 3.2, 9) + .008 * ruck(b, 4, 10) + .030 * ruck(z, 3.4, 8), sx: 5 * ruck(d, 6, 11) + 11 * ruck(z, 7.5, 10), sy: 11 * ruck(d, 5.5, 10) + 6 * ruck(b, 6, 12) + 17 * ruck(z + .01, 6.5, 9), r: .007 * ruck(z, 6, 9)};}
function blick(t) {
  const w = wucht(t), n = nah(t); if (n < 1e-5) return w; const P = K.ort(karteA(t), NAH.u, NAH.v), z = (NAH.z * (1 + .05 * cl((t - 28.4) / 1.2))) ** n * w.z, r = NAH.r * n + w.r, X = (mix(P[0], NAH.x, n) - 540) / z, Y = (mix(P[1], NAH.y, n) - 985) / z, c = Math.cos(r), s = Math.sin(r);
  return {...w, x: P[0] - c * X - s * Y, y: P[1] + s * X - c * Y, z, r};}

// ---------- Kachel 01.06 ----------
const GROSS = {x: 540, y: 985, h: 268, r: 0, luft: 46}, IMGLAS = {...GROSS, h: 232, luft: 30};
function zahl(t) {
  const [p, e] = T.hebt; if (t < p) return null; const v = blick(t), w = wucht(t), sitz = {...K.stelle('A.01.06', karteA(t)), luft: .4}, u = gleit(p, e, t, .26, .42), k = sanft(T.unsch[0], T.brille[0] + .45, t), ziel = haltung(GROSS, IMGLAS, k); ziel.y += 5 * Math.sin(TAU * (t - 29.7) * .40) * ss(29.7, 30.3, t) * (1 - k);
  let m = haltung(zuB(sitz, v), zuB(ziel, w), u); m.h *= 1 + .09 * Math.sin(PI * u); m.y -= 40 * Math.sin(PI * u); m = zuS(m, v); m.blitz = .9 * puls(t, p - .02, .12, .75) + .5 * puls(t, W('sechs') - .02, .12, .5) + .75 * puls(t, T.klapp[0] + .02, .12, .7); m.h *= 1 + .045 * puls(t, W('sechs') - .02, .12, .35) + .07 * puls(t, T.klapp[0] + .04, .14, .5);
  const s = t - 30.16; m.scan = s > 0 && s < .74 ? mix(-3.6, 3.6, s / .74) : -999; return m;}

// ---------- Brille ----------
const SITZ = {x: 540, y: 985, b: 936, r: -.012, luft: 26};
function brille(t) {
  const [p, e] = T.brille, [a, z] = T.ab; if (t < p || t > z) return null; const u = gleit(p, e, t, .20, .52), s = t - e; let o = haltung({x: 1760, y: 880, b: 1290, r: .30, luft: 190}, SITZ, u); o.b = lmix(1290, SITZ.b, u); o.y += 7 * ruck(s, 4.2, 10); o.b *= 1 - .016 * ruck(s, 4.2, 10); o.luft = Math.max(8, o.luft - 9 * ruck(s, 4.2, 9)); o.unsch = 7 * (1 - u) ** 1.5;
  o.b *= 1 + .020 * puls(t, T.klapp[0], .14, .5); if (t > a) {const h = gleit(a, a + .30, t, .4, .4), w = rein(a + .10, z, t, 2.1); o.b *= 1 + .10 * h + .22 * w; o.luft += 70 * h + 60 * w; o.y -= 26 * h + 70 * w; o.x += 1420 * w; o.r += .05 * h + .24 * w; o.unsch = 6 * w;}
  return o;}
const glaeser = (o, k) => [-1, 1].map(s => {const q = o.b / 1000, d = 236 * s * q; return {x: o.x + d * Math.cos(o.r), y: o.y + d * Math.sin(o.r), q};});
function unscharf(t) {const o = brille(t), a = ss(...T.unsch, t) * (1 - ss(T.klapp[0] + .26, T.klapp[1], t)), b = ss(T.ab[0], T.ab[0] + .26, t) * (1 - ss(BIS, BIS + .26, t)), k = cl((t - T.klapp[0]) / (T.klapp[1] - T.klapp[0]));   // k: die Schärfe klappt von den Gläsern aus über das ganze Bild auf
  B.schaerfe({unsch: 27 * Math.max(a, b), zone: o ? () => {B.bild(MASKE, {...o, luft: 0}); if (k > 0 && t < T.ab[0]) {const g = k ** 1.7; for (const l of glaeser(o)) B.form({x: l.x, y: l.y, b: 2 * lmix(178 * l.q, 1500, g), h: 2 * lmix(128 * l.q, 1500, g), ecke: 2000, unsch: 6 + 60 * g});}} : null, lupen: o && k <= 0 ? glaeser(o).map(l => ({x: l.x, y: l.y, radius: 200 * l.q, z: 1 + .05 * (1 - ss(T.klapp[0] - .22, T.klapp[0] - .02, t))})) : []});
  if (!o) return; B.bild(GLAS, {...o, luft: 0, deck: .9}); const gl = (t - T.glanz) / .56; if (gl > 0 && gl < 1) for (const l of glaeser(o)) B.form({x: l.x + mix(-330, 330, gl) * l.q, y: l.y, b: 74 * l.q, h: 420 * l.q, r: .42, farbe: '#ffffff', deck: .30 * Math.sin(PI * gl) ** .5, unsch: 13, lack: 0, zuschnitt: {x: l.x, y: l.y + 2, b: 368 * l.q, h: 262 * l.q, r: o.r, ecke: 124 * l.q}});   // ein Lichtzug wandert über beide Gläser
  B.bild(BRILLE, {...o, schatten: 1.1});}

// ---------- Verwarnungszettel ----------
const ZB = 820, ZH = 520, LIEGT = {x: 540, y: 983, b: 806, r: -.045, luft: 9};
function malZettel() {
  const s = 2, c = new OffscreenCanvas(ZB * s, ZH * s), g = c.getContext('2d'), sn = R.sn, text = (q, t, x, y, px, w, f, al = 'left', ls = 0) => {q.font = `${w} ${px}px ReqTitel`; q.letterSpacing = ls + 'px'; q.textAlign = al; q.textBaseline = 'alphabetic'; q.fillStyle = f; q.fillText(t, x, y);};
  const umriss = (dx = 0, dy = 0) => {const p = new Path2D(); for (let i = 0; i <= 198; i++) {const x = 14 + i * 4, y = 15 + 2.6 * Math.abs(Math.sin(x * .1963)) + 1.6 * (zufall(i) - .5); p[i ? 'lineTo' : 'moveTo'](x + dx, y + dy);} p.lineTo(806 + dx, 446 + dy); p.quadraticCurveTo(803 + dx, 488 + dy, 758 + dx, 505 + dy); p.lineTo(20 + dx, 507 + dy); p.quadraticCurveTo(14 + dx, 507 + dy, 14 + dx, 501 + dy); p.closePath(); return p;};   // oben vom Block abgerissen, untere Ecke steht hoch
  const ink = '#14171f', blatt = R.form({s, box: [8, 6, ZB - 14, ZH - 10], maske: q => q.fill(umriss()), rund: 2.2, hoch: .7, mat: 'papier', hell: 1.12, farbe: '#f5f1e6', korn: (x, y) => .966 + .05 * sn(x * .7, y * .7) + .022 * sn(x * .05, y * .05),
    neig: (x, y) => {const e = cl((x * .62 + y * .78 - 760) / 150), d = x - 392 - .02 * y, k = Math.exp(-Math.abs(d) / 46) * (d < 0 ? -1 : 1); return [-.34 * e * e + .085 * k, -.42 * e * e + .04 * Math.sin(y * .008)];},   // ein Knick in der Mitte: war gefaltet
    malt: q => {q.fillStyle = '#1a2133'; q.fillRect(0, 34, ZB, 92); text(q, 'VERWARNUNGSGELD', 46, 98, 50, 800, '#f7f4ec', 'left', 2.5); q.strokeStyle = 'rgba(247,244,236,.72)'; q.lineWidth = 2.4; q.beginPath(); q.roundRect(628, 58, 138, 44, 8); q.stroke(); text(q, 'MUSTER', 698, 89, 27, 700, 'rgba(247,244,236,.86)', 'center', 1);
      text(q, '25 €', 406, 380, 308, 800, ink, 'center', -6); q.fillStyle = 'rgba(20,23,31,.30)'; for (let x = 46; x < 772; x += 11) q.fillRect(x, 415, 6, 2.4); q.strokeStyle = ink; q.lineWidth = 3.6; q.beginPath(); q.roundRect(47, 437, 42, 42, 5); q.stroke(); text(q, 'Ohne Brille gefahren', 110, 470, 37, 700, ink); text(q, 'BKatV Nr. 169', 704, 469, 23, 600, 'rgba(20,23,31,.62)', 'right');},
    dazu: q => {q.strokeStyle = '#4c4c4c'; q.lineWidth = 1.4; q.beginPath(); q.moveTo(14, 33); q.lineTo(806, 33); q.stroke();}, tief: 1});
  g.scale(s, s); g.save(); g.filter = `blur(${.4 * s}px)`; g.fillStyle = '#b5b6ba'; g.fill(umriss(1.3, 2.8)); g.restore(); g.drawImage(blatt.c, blatt.x, blatt.y, blatt.w, blatt.h);
  g.save(); g.clip(umriss()); const l = g.createLinearGradient(716, 418, 794, 502); for (const [p, f] of [[0, 'rgba(20,30,60,0)'], [.38, 'rgba(20,30,60,.13)'], [.6, 'rgba(20,30,60,.03)'], [.78, 'rgba(255,255,255,.55)'], [1, 'rgba(255,255,255,.12)']]) l.addColorStop(p, f); g.fillStyle = l; g.fillRect(0, 0, ZB, ZH); g.restore(); return c;}
const malKreuz = (g, k) => {g.lineCap = 'round'; g.strokeStyle = '#1b3fae'; for (const [i, [a, b, c, d, e, f]] of [[12, 16, 34, 34, 60, 66], [62, 8, 40, 30, 10, 62]].entries()) {const u = cl(k * 2 - i); if (u <= 0) continue; g.lineWidth = 7.5; g.beginPath(); for (let j = 0; j <= 20; j++) {const q = u * j / 20, x = (1 - q) ** 2 * a + 2 * q * (1 - q) * c + q * q * e, y = (1 - q) ** 2 * b + 2 * q * (1 - q) * d + q * q * f; g[j ? 'lineTo' : 'moveTo'](x, y);} g.stroke();}};   // Kugelschreiberkreuz im Kästchen
function zettel(t) {
  const q = t - T.zettel, f = .26; if (q < -f) return; const u = cl(1 + q / f), flug = {x: -700, y: 1050, b: 1060, r: -.30, luft: 170}; let o = {...LIEGT};
  if (q < 0) {o = haltung(flug, LIEGT, u); o.x = mix(flug.x, LIEGT.x, raus(0, 1, u, 1.7)); o.b = lmix(flug.b, LIEGT.b, u ** 1.8); o.luft = mix(flug.luft, LIEGT.luft, u ** 1.8); o.unsch = 7 * (1 - u);}   // wird flach hereingeworfen und klatscht auf
  else {const k = ruck(q, 4.6, 9); o.b *= 1 - .030 * k; o.r += .012 * ruck(q, 3.4, 8); o.y += 6 * k; o.luft += 5 * Math.abs(ruck(q, 2.6, 6));}
  B.bild(ZETTEL, {...o, lack: .12}); const k = ss(T.kreuz, T.kreuz + .30, t); if (k > 0) {const m = o.b / ZB, dx = (70 - ZB / 2) * m, dy = (456 - ZH / 2) * m; B.bild(KREUZ.neu(Math.round(t * 50) > Math.round((T.kreuz + .32) * 50) ? 'fertig' : Math.round(t * 50), ss(T.kreuz, T.kreuz + .30, Math.round(t * 50) / 50)), {x: o.x + dx * Math.cos(o.r) - dy * Math.sin(o.r), y: o.y + dx * Math.sin(o.r) + dy * Math.cos(o.r), b: 74 * m, r: o.r});}}

export const szene = {
  nach: .66,   // Karte A mit dem Zettel bleibt liegen, bis Karte B sie ganz zugedeckt hat
  async laden() {await R.laden(); const b = R.brille(); BRILLE = B.motiv(b); MASKE = B.motiv(b.maske, b.skala); GLAS = B.motiv(b.glas, b.skala); ZETTEL = B.motiv(malZettel(), 2); KREUZ = B.zeichnung(74, 74, malKreuz, 2);
    vorher.nach = 0;},   // Karte C bewegt sich beim Wechsel, deshalb zeichnet diese Szene sie selbst (alteC)
  ansicht(t) {return {...blick(t), dunkel: .45 * dimm(t) + .18 * Math.max(ss(...T.unsch, t) * (1 - ss(...T.klapp, t)), ss(T.ab[0], T.ab[0] + .3, t) * (1 - ss(35.15, BIS, t)))};},
  zeichne(t) {
    alteC(t); const a = karteA(t), k = dimm(t), zug = gleit(...T.mark, t, .2, .3), marken = t > T.mark[0] ? [K.marke('A.01.06', zug)] : []; K.karte('A', {...a, marken, matt: k, hell: lmix(1, .125, k), farb: 1 - .86 * Math.sqrt(k)});
    if (k > .01) {const [x, y] = K.ort(a, ZEILE.u, ZEILE.v), m = {x, y, b: ZEILE.b * a.s, h: ZEILE.h * a.s, r: a.r, ecke: 8 * a.s}; B.form({...m, farbe: [.55, .36, .36], luft: 5 * k, schatten: 1.1 * k}); K.karte('A', {...a, schatten: 0, zuschnitt: m, marken});}
    const z = zahl(t); if (z) K.kachel('A.01.06', z); if (t > T.unsch[0] - .02) unscharf(t); zettel(t);},
};

// ---------- Ereignisse für den Ton ----------
export const EREIGNISSE = [{t: T.rein[0], was: 'karte_schiebt', dauer: .48, x: -.5}, {t: T.weg[0] + .06, was: 'weggezogen', dauer: .32, x: .7}, {t: T.dreh[0], was: 'umdrehen', dauer: T.dreh[1] - T.dreh[0], x: 0}, {t: T.dreh[1], was: 'karte_landet', dauer: .3, x: 0}, {t: T.nah[0], was: 'eintauchen', dauer: T.nah[1] - T.nah[0], x: -.2}, {t: T.mark[0], was: 'marker', dauer: T.mark[1] - T.mark[0], x: .05}, {t: T.hebt[0], was: 'abheben', dauer: .4, x: .05}, {t: T.auf[0], was: 'aufziehen', dauer: T.auf[1] - T.auf[0], x: 0}, {t: 30.16, was: 'lichtzug', dauer: .7, x: 0},
  {t: T.unsch[0], was: 'unscharf', dauer: T.unsch[1] - T.unsch[0], x: 0}, {t: T.brille[0] + .08, was: 'brille_kommt', dauer: .6, x: .6}, {t: T.brille[1] - .02, was: 'brille_sitzt', dauer: .2, x: 0}, {t: T.klapp[0], was: 'scharf', dauer: T.klapp[1] - T.klapp[0], x: 0}, {t: T.ab[0], was: 'brille_ab', dauer: .3, x: 0}, {t: T.ab[0] + .05, was: 'unscharf', dauer: .25, x: 0}, {t: T.ab[0] + .36, was: 'luftzug', dauer: .3, x: .8}, {t: T.zettel, was: 'zettel_klatscht', dauer: .4, x: 0}, {t: T.kreuz, was: 'kreuz', dauer: .3, x: -.6}];
