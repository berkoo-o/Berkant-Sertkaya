// Urlaubskonto mit zwanzig Tagen, Extratage, Foto des Urlaubsstands, Karte „Urlaubs-Check“ und Rückweg zur Zeile (Szenen 6 bis 9)
import * as B from './basis.js'; import * as E from './teile.js'; import {T} from './zeit.js'; import {AUFGABE, aufgabe, chipR, chipText} from './post.js'; import {KACHEL} from './tag.js';
const {g, BG, SLATE, WARM, RED, rgb, mixc, cl, mix, ss, u01, oC, eIO, eWeg, feder, stoss, sicht, txt, rolle, rr} = B, {haken, R, mixR, FL, FL2, GRAU, DUNKEL, TINTE, karte, flaeche, rand, mit, linie} = E;
export const KONTO = R(84, 584, 800, 752, 50), unten = t => mix(1172, 1336, eIO(u01(...T.extra, t))); const KX = i => 124 + i * 106, KY = z => (z < 4 ? 726 : 744) + z * 86, KACH = (z, i) => R(KX(i), KY(z), 96, 76, 22), CX = 700; // vier Wochen zu fünf Tagen, darunter zwei Wochen extra
const abgehakt = n => T.haken[0] + n * (T.haken[1] - T.haken[0]) / 15;

const welle = (a, d, t) => Math.sin(Math.PI * u01(a, a + d, t)) ** 2, gross = (q, k) => R(q.x - q.w * k / 2, q.y - q.h * k / 2, q.w * (1 + k), q.h * (1 + k), q.r * (1 + k)); // kurzes, weiches Anheben
function teilzeit(y) { // 4 Tage: 16 · 3 Tage: 12 · 2 Tage: 8 · 1 Tag: 4 – gleichmäßig auf die Breite des Kontos verteilt, die Ergebnisse hell
  const Z = [['4 Tage: ', '16'], ['3 Tage: ', '12'], ['2 Tage: ', '8'], ['1 Tag: ', '4']], px = 36, bw = Z.map(([a, b]) => [E.breite(a, px, 600), E.breite(b, px, 800)]), luft = (720 - bw.flat().reduce((a, b) => a + b)) / 3; let x = 124;
  Z.forEach(([a, b], i) => {txt(a, x, y, px, 600, GRAU); txt(b, x + bw[i][0], y, px, 800, WARM); x += bw[i][0] + bw[i][1]; if (i < 3) {g.fillStyle = rgb(SLATE, .8); g.beginPath(); g.arc(x + luft / 2, y - 12, 3.5, 0, 7); g.fill();} x += luft;});}
function inhalt(t) {
  const auf = u01(...T.konto, t), rein = ss(.66, 1, auf), ex = eIO(u01(...T.extra, t)) * (1 - eIO(u01(...T.stand, t))), n = Math.max(0, Math.min(15, Math.floor((t - T.haken[0]) / (T.haken[1] - T.haken[0]) * 15 + 1e-6) + (t >= T.haken[0] ? 1 : 0))), datum = u01(T.stand[0] + .15, T.stand[0] + .6, t);
  mit(rein, () => {txt('Urlaubskonto', 124, 658, 50, 800, WARM, 1, 'left', -.01); rolle('2026', 844, 656, 36, 600, GRAU, 1, datum, 'right'); rolle('27.12.2026', 844, 656, 36, 800, WARM, datum, 0, 'right');
    const w = ss(T.woche - .1, T.woche + .25, t); ['Mo', 'Di', 'Mi', 'Do', 'Fr'].forEach((s, i) => txt(s, KX(i) + 48, 708, 27, 800, mixc(SLATE, WARM, w * .9), .55 + .45 * w, 'center'));});
  // Extratage liegen hinter der letzten Reihe und schieben sich heraus; ihre Sonnen erscheinen erst, wenn die Kachel frei liegt
  if (ex > 0) for (const z of [5, 4]) for (let i = 0; i < 5; i++) {const q = KACH(z, i); q.y = mix(KY(3), q.y, z === 4 ? cl(ex * 1.9) : ex); E.tag(q, t, {blass: 1, sch: 0, a: ss(0, .25, ex), sym: z === 4 ? ss(.34, .52, ex) : ss(.80, .98, ex)});}
  // drei Wochen fächern aus der Reihe mit den fünf offenen Tagen auf
  for (let z = 0; z < 3; z++) for (let i = 0; i < 5; i++) {const e = eIO(u01(...T.faecher, t)), q = KACH(z, i); if (e <= 0) continue; q.y = mix(KY(3), q.y, e); const m = z * 5 + i, h = abgehakt(m), k = ss(h, h + .22, t); q.y -= 5 * Math.sin(Math.PI * u01(h, h + .30, t)); E.tag(q, t, {n: k, hk: u01(h + .05, h + .28, t), sch: .4, a: ss(0, .12, e), sym: ss(.66, .93, e)});}
  const s = u01(T.konto[0] + .24, T.konto[1] + .06, t); if (s >= 1) for (let i = 0; i < 5; i++) {const h = welle(T.offen + i * .09, .40, t), q = gross(KACH(3, i), .10 * h); q.y -= 6 * h; E.tag(q, t, {sch: .5});} // die fünf offenen Tage (vorher teilt sich der Chip)
  // rechts: gezählt, Gesetz, Extra
  const z0 = ss(T.haken[0] - .1, T.haken[0] + .15, t), g0 = eIO(u01(T.gesetz, T.gesetz + .65, t)), x0 = 676, y1 = KY(0), y2 = KY(3) + 76, ym = (y1 + y2) / 2;
  const zahl = (1 - ss(T.gesetz - .15, T.gesetz + .1, t)) * z0; mit(zahl, () => {txt(`${n}`, CX, ym - 26, 118, 800, WARM, 1, 'left', -.03); txt('genommen', CX, ym + 18, 30, 600, GRAU);});
  if (g0 > 0) {const h = (y2 - y1) / 2 * g0; g.strokeStyle = rgb(WARM, .8); g.lineWidth = 3.5; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(x0 - 14 * g0, ym - h); g.lineTo(x0, ym - h); g.lineTo(x0, ym + h); g.lineTo(x0 - 14 * g0, ym + h); g.stroke(); g.lineCap = 'butt'; g.lineJoin = 'miter'; mit(ss(T.gesetz + .12, T.gesetz + .45, t), () => {txt('20', CX, ym + 4, 104, 800, WARM, 1, 'left', -.03); txt('Gesetz', CX, ym + 52, 40, 800, GRAU);});}
  if (ex > .2) {const a = ss(.90, 1, ex), e1 = KY(4), e2 = KY(5) + 76, em = (e1 + e2) / 2; mit(a, () => {g.strokeStyle = rgb(SLATE, .8); g.lineWidth = 3; g.setLineDash([9, 8]); g.beginPath(); g.moveTo(x0 - 14, e1); g.lineTo(x0, e1); g.lineTo(x0, e2); g.lineTo(x0 - 14, e2); g.stroke(); g.setLineDash([]); txt('Extra:', CX, em - 22, 40, 800, WARM); txt('Vertrag', CX, em + 20, 32, 600, GRAU); txt('oder Tarif', CX, em + 58, 32, 600, GRAU);});}
  mit(sicht(T.woche + .1, T.woche + .5, T.stand[0], T.stand[0] + .3, t), () => teilzeit(unten(t) - 34));
  // Stand zum Fotografieren
  mit(ss(T.stand[1] - .20, T.stand[1] + .18, t), () => {const a = R(124, 1094, 348, 202, 36), b = R(496, 1094, 348, 202, 36); flaeche(a, FL2); rand(a, SLATE, .22); const feld = ([z, s, q, f, d]) => {txt(z, q.x + 34, q.y + 116, 118, 800, f, 1, 'left', -.03); txt(s, q.x + 37, q.y + 168, 38, 600, d);}; feld(['15', 'genommen', a, WARM, GRAU]); haken(a.x + a.w - 62, a.y + 58, 52, 1, GRAU, 6);
    const k = 1 + .032 * welle(T.offen + .66, .60, t), mx = b.x + b.w / 2, my = b.y + b.h / 2; g.translate(mx, my); g.scale(k, k); g.translate(-mx, -my); flaeche(b, WARM); feld(['5', 'offen', b, TINTE, DUNKEL]); E.sonne(b.x + b.w - 62, b.y + 60, 62, 1, mixc(TINTE, FL2, .3), 2 * Math.PI * t / 48);});} // auf „offenen Tage belegen“ melden sich erst die fünf Kacheln, dann „5 offen“

// ---------- Foto: Konto unter der Kamera ----------
const CARD = R(84, 590, 800, 746, 50), DAUMEN = {x: 772, y: 104, k: .178, w: .07};
const karteY = t => 802 * (1 - eWeg(u01(...T.karte, t)));
function fotoLage(t) {const f = feder(t - T.foto - .10, 1.4, 8), k = eIO(u01(...T.ablage, t)); return {f: cl(f), k, x: mix(484, DAUMEN.x, k), y: mix(960, CARD.y + DAUMEN.y, k), s: mix(mix(1, .955, eIO(u01(...T.rahmen, t))) + .015 * ss(T.foto + .5, T.ablage[0], t) - .008 * stoss(t - T.foto - .10, 1.6, 6), DAUMEN.k, k), w: mix(-.012 * f, DAUMEN.w, k), rand: mix(15 * cl(f), 62, k)};}
export function konto(t) {
  if (t < T.konto[0] || t > T.zeile[1]) return; const u = eIO(u01(...T.konto, t)), foto = t > T.rahmen[0], L = foto ? fotoLage(t) : null, weg = 1 - ss(T.zeile[0], T.zeile[0] + .18, t); if (weg <= 0) return;
  g.save(); g.globalAlpha *= weg; if (L) {g.translate(L.x, L.y); g.rotate(L.w); g.scale(L.s, L.s); g.translate(-484, -960);}
  if (L && L.rand > .2) {const r = L.rand, q = R(KONTO.x - r, KONTO.y - r, KONTO.w + 2 * r, KONTO.h + 2 * r, KONTO.r + r * .5); g.save(); g.shadowColor = 'rgba(2,5,10,.6)'; g.shadowBlur = 50; g.shadowOffsetY = 20; flaeche(q, [253, 250, 244]); g.restore();}
  const q = mixR(AUFGABE, KONTO, u); q.h = mix(AUFGABE.y + AUFGABE.h, unten(t), u) - q.y; karte(q, FL, 1, 1 - (L ? L.f : 0)); rand(q, SLATE, .20); aufgabe(t, 1 - ss(T.konto[0], T.konto[0] + .24, t), false); inhalt(t);
  const s = u01(T.konto[0] + .24, T.konto[1] + .06, t); if (s < 1) {const c = chipR(t), ziel = [0, 1, 2, 3, 4].map(i => KACH(3, i)), str = eIO(u01(T.konto[0], T.konto[1] - .16, t)), band = R(KX(0), KY(3), 520, 76, 30), v = mixR(c, band, str), k = eIO(cl((s - .25) / .75)); if (k <= 0) karte(v, WARM, 1, .45); else E.teilen(v, ziel, k, t, ss(.45, .95, k)); chipText(v, t, 1 - ss(T.konto[0], T.konto[0] + .2, t));}
  if (t > T.foto - .06 && t < T.foto + .6) {const b = t < T.foto ? ss(T.foto - .06, T.foto, t) : (1 - u01(T.foto, T.foto + .5, t)) ** 2; flaeche(KONTO, [255, 252, 245], .82 * b);} g.restore();}
export function kamera(t) { // heller Sucherrahmen zieht sich zusammen, löst einmal aus
  const a = sicht(T.rahmen[0], T.rahmen[0] + .22, T.foto + .14, T.foto + .50, t); if (a <= 0) return; const k = eIO(u01(...T.rahmen, t)), q = mixR(R(62, 550, 844, 816, 40), R(77, 576, 814, 768, 40), k), z = 5 * stoss(t - T.foto, 3, 9), x1 = q.x + z, y1 = q.y + z, x2 = q.x + q.w - z, y2 = q.y + q.h - z, l = mix(168, 92, k), r = 34; // alle vier Ecken bleiben im sichtbaren Bereich von TikTok
  g.save(); g.globalAlpha *= a; g.beginPath(); g.rect(0, 500, 1080, 880); g.roundRect(x1, y1, x2 - x1, y2 - y1, 60); const sch = g.createLinearGradient(0, 500, 0, 1380); sch.addColorStop(0, 'rgba(4,7,12,0)'); sch.addColorStop(.08, 'rgba(4,7,12,.5)'); sch.addColorStop(.92, 'rgba(4,7,12,.5)'); sch.addColorStop(1, 'rgba(4,7,12,0)'); g.fillStyle = sch; g.fill('evenodd');
  g.strokeStyle = rgb([255, 252, 245]); g.lineWidth = 9; g.lineCap = g.lineJoin = 'round'; g.beginPath(); for (const [x, y, a, b] of [[x1, y1, 1, 1], [x2, y1, -1, 1], [x2, y2, -1, -1], [x1, y2, 1, -1]]) {g.moveTo(x + a * l, y); g.lineTo(x + a * r, y); g.quadraticCurveTo(x, y, x, y + b * r); g.lineTo(x, y + b * l);} g.stroke(); g.restore();}

// ---------- Karte „Urlaubs-Check“; am Ende schrumpft sie zu den fünf Tagen der Zeile ----------
const SCHRITT = ['Mails ab Januar durchsuchen.', 'Genommene Tage zählen.', 'Urlaubsstand fotografieren.'];
export function check(t) {
  if (t < T.karte[0] || t >= T.zeile[1]) return; const y = karteY(t), k = u01(...T.zeile, t); if (k <= 0) {const q = R(CARD.x, CARD.y + y, CARD.w, CARD.h, CARD.r); karte(q, WARM); checkInhalt(t, q, 1); return;}
  const str = eIO(u01(0, .82, k)), band = R(442, 810, 508, 92, 34), v = mixR(CARD, band, str), auf = eIO(cl((k - .50) / .50)); if (auf <= 0) {karte(v, WARM, 1, 1); g.save(); E.pfad(v); g.clip(); checkInhalt(t, CARD, 1 - ss(0, .26, k)); g.restore();} else E.teilen(v, [0, 1, 2, 3, 4].map(KACHEL), auf, t, ss(.45, .95, auf));}
function checkInhalt(t, q, a) {mit(a, () => {const x = q.x, y = q.y; txt('Urlaubs-Check', x + 44, y + 118, 74, 800, TINTE, 1, 'left', -.015); linie(x + 44, y + 192, x + 756, y + 192, DUNKEL, .22, 2.5);
  SCHRITT.forEach((s, i) => {const m = y + 262 + i * 108; flaeche(R(x + 44, m - 34, 68, 68, 34), TINTE); txt(`${i + 1}`, x + 78, m + 13, 37, 800, WARM, 1, 'center'); txt(s, x + 136, m + 16, 44, 800, TINTE, 1, 'left', -.008);});
  linie(x + 44, y + 554, x + 756, y + 554, DUNKEL, .22, 2.5); txt('Gewarnt:', x + 44, y + 664, 62, 800, TINTE, 1, 'left', -.012); linie(x + 330, y + 678, x + 756, y + 678, TINTE, .75, 4); if ((t * 1.0) % 1 < .56) linie(x + 348, y + 612, x + 348, y + 668, TINTE, .9, 5);});}
