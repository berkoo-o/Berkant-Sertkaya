// Tagesansicht „31. Dezember“: Datumsrad, Stunden bis Mitternacht, die Zeile „Resturlaub“ vor dem roten Feld, Hinweis „Löschen angehalten“ (Szenen 1, 2 und 9)
import * as B from './basis.js'; import * as E from './teile.js'; import {T, L} from './zeit.js';
const {g, BG, SLATE, WARM, RED, rgb, mixc, cl, mix, ss, u01, eIO, stoss, txt, rolle, rr, glut} = B, {R, FL, FL2, GRAU, karte, flaeche, rand, mit, linie} = E;
export const ZEILE = R(84, 690, 912, 240, 46), HUB = 318, KACHEL = i => R(442 + i * 104, 810, 92, 92, 26), HINWEIS = R(84, 962, 800, 166, 42);

const spannung = t => {const [a, b] = T.spannt; return t < a || t > b + 1.2 ? 0 : .042 * ss(a, b - .02, t) * (1 - B.feder(t - b, 2.3, 8));}; // noch ein Versuch: 13 px weiter, dann schnellt sie zurück
// ---------- Wie weit ist die Zeile aufgezogen? 0 = zu, 1 = eingerastet. t läuft vor der Naht ins Negative ----------
export function zug(t) {
  if (t < T.zieht || t > T.zurueck[1] + .4) return 0; const e = T.rastet, d = e - .12 - T.zieht;
  let p = .80 * E.fahrt(t - T.zieht, d, .40, .55) + .20 * ss(e - .11, e + .015, t) + .030 * stoss(t - e, 4.6, 8); p += .005 * Math.sin((t - e) * 5.2) * ss(e + .5, e + 1, t) + spannung(t);
  return p * (1 - eIO(u01(...T.zurueck, t)));}
const naht = t => t > L / 2 ? t - L : t;
// ---------- Datumsrad ----------
const JAHR = ['1. Januar', '31. März', '30. Juni', '30. September', '31. Dezember'], RASTE = JAHR.length - 1; // fünf Stationen, damit man jede lesen kann
export const lauf = t => E.fahrt(t - T.blatt[0], T.blatt[1] - T.blatt[0], .4, .6);
const raste = q => {const i = Math.floor(q); return mix(q, i + ss(.14, .86, q - i), .85);}; // das Rad hält an jeder Station kurz inne
function rad(t) {
  const vorn = t < L / 2, S = vorn ? ['31. Dezember', '1. Januar'] : JAHR, p = vorn ? eIO(u01(...T.neujahr, t)) : raste(lauf(t) * RASTE);
  for (let i = Math.max(0, Math.floor(p) - 1); i <= Math.min(S.length - 1, Math.ceil(p) + 1); i++) {const d = i - p, w = d * .92; if (Math.abs(d) > 1.2) continue; const a = Math.max(0, Math.cos(cl(w * 1.95, -1.57, 1.57))) ** 1.2; g.save(); g.translate(84, 611 + 84 * Math.sin(w)); g.scale(1, Math.cos(w)); txt(S[i], -3, 31, 86, 800, WARM, a, 'left', -.012); g.restore();}
  const dr = vorn ? ss(T.neujahr[0] - .16, T.neujahr[0], t) * (1 - ss(T.neujahr[0] + .1, T.neujahr[0] + .5, t)) : ss(T.blatt[0] - .12, T.blatt[0] + .05, t) * (1 - ss(T.blatt[1] - .5, T.blatt[1] - .1, t)); // „weiter“ ist gedrückt
  for (const [x, r] of [[884, -1], [962, 1]]) {const k = r > 0 ? dr : 0, q = R(x - 34, 577, 68, 68, 34), m = 1 - .06 * k; g.save(); g.translate(x, 611); g.scale(m, m); g.translate(-x, -611); flaeche(q, mixc(FL, WARM, .9 * k), .75 + .25 * k); rand(q, SLATE, .26 * (1 - k)); E.winkel(x + r * 2, 611, 24, r, mixc(GRAU, BG, k), 1, 5); g.restore();}}
// ---------- Stunden bis Mitternacht ----------
const MITTE = 1232, ABST = 110;
function stunden(t) {
  const vorn = t < L / 2, jetzt = vorn ? 1 : ss(T.blatt[1] - .50, T.blatt[1] - .13, t); g.save(); rr(84, 968, 800, 386, 0); g.clip();
  for (let k = -3; k <= 2; k++) {const y = MITTE + k * ABST, a = (vorn && k < 0 ? 1 - ss(T.hinweis - .05, T.hinweis + .2, t) : 1) * ss(972, 1010, y) * (1 - ss(1262, 1325, y)); if (a <= 0) continue; const h = ((24 + k) % 24 + 24) % 24; if (h === 0) continue; txt(`${h} Uhr`, 84, y + 10, 29, 600, SLATE, a * .85); linie(196, y, 884, y, SLATE, a * .22, 2); linie(196, y + ABST / 2, 884, y + ABST / 2, SLATE, a * .09, 2);} // auf Mitternacht liegt nur die Uhr
  if (jetzt > 0) {const y = MITTE, nj = vorn ? u01(T.neujahr[0] + .10, T.neujahr[1] - .08, t) : 0; // die letzten Sekunden des Jahres: ab dem Hinweis steht die Uhr, zu Neujahr springt sie um
    txt('1. Januar', 884, y + 50, 31, 600, SLATE, jetzt * (1 - ss(0, .5, nj)), 'right'); linie(258, y, 884, y, WARM, .8 * jetzt, 3); g.fillStyle = rgb(WARM, jetzt); g.beginPath(); g.arc(258, y, 8, 0, 7); g.fill(); flaeche(R(84, y - 27, 164, 54, 27), WARM, jetzt); g.save(); g.globalAlpha *= jetzt; uhr(naht(t), y + 12, nj); g.restore();}
  g.restore();}
const Z0 = [103, 121.5, 141, 150, 168.5, 188, 197, 215.5]; // feste Plätze, damit nichts wackelt
function uhr(u, y, nj) {
  const n = Math.min(3, Math.floor(u)), k = u >= 4 || n <= -2 ? 1 : ss(0, .16, u - n), z = i => `${56 + i}`; if (nj >= 1) {[...'00:00:00'].forEach((c, i) => txt(c, Z0[i] + (c === ':' ? 4.5 : 9.2), y - (c === ':' ? 2 : 0), 31, 800, BG, 1, 'center')); return;}
  for (let i = 0; i < 8; i++) {const c = '23:59:'[i], x = Z0[i] + (c === ':' ? 4.5 : 9.2); if (c === ':') txt(c, x, y - 2, 31, 800, BG, 1, 'center'); else {const neu = z(n)[i - 6], alt = z(n - 1)[i - 6], w = i < 6 ? c : neu; if (nj > 0) {rolle1(w, x, y, 1, nj); rolle1('0', x, y, nj, 0);} else if (i < 6 || neu === alt) txt(w, x, y, 31, 800, BG, 1, 'center'); else {rolle1(alt, x, y, 1, k); rolle1(neu, x, y, k, 0);}}}}
const rolle1 = (s, x, y, kIn, kOut) => {if (kIn <= 0 || kOut >= 1) return; g.save(); g.beginPath(); g.rect(x - 14, y - 29, 28, 36); g.clip(); txt(s, x, y + (1 - kIn) * 34 - kOut * 34, 31, 800, BG, 1, 'center'); g.restore();};
// ---------- die Zeile ----------
export function zeile(t, a = 1, kacheln = true) {
  if (a <= .004) return; const u = naht(t), p = zug(u), s = HUB * p, v = (p - zug(u - .03)) / .03, Z = ZEILE, rX = Z.x + Z.w; g.save(); g.globalAlpha *= a;
  if (s > 1) glut(rX - s * .4, Z.y + 120, 330 + s * .6, .20 * cl(s / 200) * (1 + .12 * Math.sin(u * 3.4)));
  karte(Z, FL, 1, 1); g.save(); E.pfad(Z); g.clip();
  if (s > 1) {const q = g.createLinearGradient(rX - HUB, 0, rX, 0); q.addColorStop(0, rgb([232, 36, 50])); q.addColorStop(1, rgb([205, 22, 36])); g.fillStyle = q; g.fillRect(rX - s - 60, Z.y, s + 60, Z.h);
    const x = rX - s / 2, e = u - T.rastet, gr = mix(.50, 1, ss(40, 230, s)) * (1 + .10 * stoss(e, 3.4, 7)), b = ss(206, 250, s); E.korb(x, mix(810, 784, b), 92 * gr, WARM, ss(14, 44, s), cl(ss(0, .12, e) * (1 + .5 * stoss(e, 3, 6)) * (1 - ss(T.zurueck[0], T.zurueck[0] + .3, u)))); txt('Löschen', x, 879, 46, 800, WARM, ss(228, 256, s), 'center', -.005);}
  g.save(); g.translate(-s, 0); g.shadowColor = `rgba(50,0,6,${.55 * cl(s / 40)})`; g.shadowBlur = 34; g.shadowOffsetX = 10; g.fillStyle = rgb(FL2); E.pfad(Z); g.fill(); g.shadowColor = 'transparent'; const h = g.createLinearGradient(0, Z.y, 0, Z.y + Z.h); h.addColorStop(0, 'rgba(255,255,255,.15)'); h.addColorStop(.4, 'rgba(255,255,255,.03)'); h.addColorStop(1, 'rgba(255,255,255,0)'); g.strokeStyle = h; g.lineWidth = 2; rr(Z.x + 1, Z.y + 1, Z.w - 2, Z.h - 2, Z.r - 1); g.stroke();
  const l = 1 - ss(84, 176, s); txt('5', 239, 846, 158, 800, WARM, l, 'center'); txt('Tage', 242, 897, 45, 600, GRAU, l, 'center'); linie(400, 734, 400, 886, SLATE, .26 * l, 2); txt('Resturlaub', 439, 785, 70, 800, WARM, 1, 'left', -.012);
  if (kacheln) for (let i = 0; i < 5; i++) {const q = KACHEL(i), e = u - T.rastet - i * .018, f = u - T.zurueck[1] + .16 - (4 - i) * .02; q.x += cl(v, -1.2, 1.2) * 7 * (i - 2) * .5 - 7 * stoss(e, 4.2, 9) + 4 * stoss(f, 3.4, 8); E.tag(q, t);}
  g.restore(); g.restore(); rand(Z, SLATE, .16); g.restore();}
// ---------- Hinweis; aus ihm wird die Mustermail ----------
export function hinweis(t) {
  const a = ss(T.hinweis, T.hinweis + .3, t) * (t < T.mail[0] ? 1 : 0); if (a <= 0) return; const q = HINWEIS, d = 1 - .018 * (ss(T.mail[0] - .30, T.mail[0] - .17, t) - ss(T.mail[0] - .16, T.mail[0] - .02, t)); g.save(); g.globalAlpha *= a; g.translate(484, q.y + q.h / 2); g.scale(d, d); g.translate(-484, -q.y - q.h / 2); karte(q, FL); hinweisInhalt(q, 1); g.restore();}
export function hinweisInhalt(q, a) {mit(a, () => {const y = q.y; rand(q, WARM, .38, 2.5, [13, 11]); E.umschlag(168, y + 83, 84, 60, WARM, .9, 4.5, [11, 9]); txt('Löschen angehalten', 246, y + 76, 47, 800, WARM, 1, 'left', -.008); txt('Es fehlt: Warnung vom Arbeitgeber', 247, y + 124, 34, 600, GRAU);});}
export function tagesansicht(t) {
  const a = t < L / 2 ? 1 - ss(T.mail[0] + .04, T.mail[0] + .58, t) : ss(T.zeile[0] + .12, T.zeile[1] - .06, t); if (a <= .004) return; const k = mix(.955, 1, t < L / 2 ? 1 - eIO(u01(T.mail[0], T.mail[0] + .8, t)) : eIO(u01(T.zeile[0], T.zeile[1], t)));
  g.save(); g.globalAlpha *= a; g.translate(540, 900); g.scale(k, k); g.translate(-540, -900); rad(t); stunden(t); zeile(t, t < L / 2 ? 1 : ss(T.zeile[0] + .36, T.zeile[1], t), t < L / 2 || t >= T.zeile[1]); hinweis(t); g.restore();}
