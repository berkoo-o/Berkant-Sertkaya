// Mustermail mit Marker, Postfach mit rollender Liste, „0 Treffer“ und Aufgabenkarte „Warnung beweisen“ (Szenen 3 bis 5)
import * as B from './basis.js'; import * as E from './teile.js'; import {T} from './zeit.js'; import {HINWEIS, hinweisInhalt} from './tag.js';
const {g, BG, SLATE, TIEF, WARM, RED, rgb, mixc, cl, mix, ss, u01, oC, eIO, eWeg, feder, stoss, sicht, txt, rolle, rr, glut} = B, {R, mixR, FL, FL2, GRAU, DUNKEL, TINTE, karte, flaeche, rand, mit, linie, txtS, breite} = E;
export const MAIL = R(84, 590, 800, 746, 50), REIHE = R(84, 944, 800, 112, 32), AUFGABE = R(84, 952, 800, 380, 50), CHIP = [R(136, 1172, 340, 104, 52), R(492, 1172, 340, 104, 52)];
const SCHIENE = R(124, 1160, 720, 128, 64);

// ---------- Mail ----------
const TEXT = [['Dir stehen 2026', '20 Urlaubstage zu.'], ['Bitte beantrage sie', 'rechtzeitig.'], ['Sonst verfallen sie', 'am 31. Dezember.']], TX = 176, TP = 62, ZY = (i, j) => 250 + i * 172 + j * 70; // Grundlinien ab Oberkante der Mail
const sanft = u => mix(cl(u), ss(0, 1, u), .7);
function kopf(q, k, a) { // Absender und Betreff: in der Mail und in der Zeile dasselbe Ding (k 0 → 1)
  if (a <= .004) return; const x = q.x, y = q.y, r = mix(40, 35, k), ax = x + mix(82, 62, k), ay = y + mix(84, 56, k); g.save(); g.globalAlpha *= a; g.fillStyle = rgb(TINTE); g.beginPath(); g.arc(ax, ay, r, 0, 7); g.fill(); txtS('A', ax, ay + r * .37, r * 1.05, 800, WARM, 1, 'center');
  txtS('Arbeitgeber', x + mix(142, 118, k), y + mix(76, 49, k), mix(43, 37, k), 800, TINTE); txtS('Dein Urlaub 2026', x + mix(142, 118, k), y + mix(121, 89, k), mix(35, 32, k), 600, DUNKEL);
  const p = R(x + mix(624, 636, k), y + mix(58, 31, k), 132, 50, 25); rand(p, DUNKEL, .55, 2.5); txt('Muster', p.x + 66, p.y + 35, 30, 600, DUNKEL, 1, 'center'); g.restore();}
function marker(t, q) {
  const bahn = [], strich = (i, j, k, a) => {const w = breite(TEXT[i][j], TP, 800) + 26, x = q.x + TX - 13 - 34, y = q.y + ZY(i, j); return {x: x, y: y - 55, w, h: 68, k, i, j, a};};
  const S = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) S.push({...strich(i, j, sanft(u01(T.m[i][j * 2], T.m[i][j * 2 + 1], t)), 1), t0: T.m[i][j * 2], t1: T.m[i][j * 2 + 1]});
  for (const s of S) if (s.k > 0) {const rot = s.i === 2; flaeche(R(s.x, s.y, s.w * s.k, s.h, 12), rot ? RED : [164, 183, 212], rot ? 1 : .62);}
  const a = sicht(S[0].t0 - .30, S[0].t0 - .02, S[5].t1 + .30, S[5].t1 + .62, t); if (a <= 0) return S; let x = S[0].x, y = S[0].y; // die Markerspitze: fährt Zeile für Zeile nach unten
  for (let n = 0; n < 6; n++) {const s = S[n], v = S[n - 1]; if (v && t > v.t1) {const z = Math.min(s.t0 - v.t1, .62), k = eIO(u01(s.t0 - z, s.t0, t)); x = mix(v.x + v.w, s.x, k); y = mix(v.y, s.y, k);} if (t > s.t0) {x = s.x + s.w * s.k; y = s.y;}}
  const r = mixc([92, 112, 146], [150, 12, 26], ss(S[4].t0 - .5, S[4].t0, t)); g.save(); g.shadowColor = 'rgba(20,28,42,.35)'; g.shadowBlur = 14; g.shadowOffsetY = 6; flaeche(R(x - 9, y - 7, 18, 84, 9), r, a); g.restore(); return S;}
export function mail(t) {
  if (t < T.mail[0] || t > T.klein[1] + .55) return; const o = eIO(u01(...T.mail, t)), k = eIO(u01(...T.klein, t)), q = mixR(mixR(HINWEIS, MAIL, o), REIHE, k), voll = ss(.10, .62, o), weg = ss(T.klein[1] + .12, T.klein[1] + .42, t); // danach bleibt nur der Rahmen, der sucht
  if (weg < 1) {karte(q, mixc(FL, WARM, voll), 1 - weg, 1); g.save(); E.pfad(q); g.clip(); hinweisInhalt(R(q.x, q.y, 800, 166, 42), 1 - ss(0, .22, o)); g.globalAlpha *= 1 - ss(T.klein[1] + .10, T.klein[1] + .28, t);
    const b = (1 - ss(0, .34, k)), an = (v) => ss(T.mail[0] + v, T.mail[0] + v + .34, t); kopf(q, k, an(.34)); linie(q.x + 44, q.y + 162, q.x + 756, q.y + 162, DUNKEL, .20 * b * an(.5), 2.5);
    if (b > 0) mit(b, () => {const S = marker(t, q); TEXT.forEach((z, i) => {const e = an(.46 + i * .09), dy = (1 - oC(u01(T.mail[0] + .46 + i * .09, T.mail[0] + 1.0 + i * .09, t))) * 26, fertig = feder(t - T.m[i][3] + .12, 2.4, 13), cx = q.x + 82, cy = q.y + ZY(i, 0) + 14 + dy;
      g.save(); g.globalAlpha *= e; rand(R(cx - 33, cy - 33, 66, 66, 33), DUNKEL, .45, 3); if (fertig > 0) flaeche(R(cx - 33 * fertig, cy - 33 * fertig, 66 * fertig, 66 * fertig, 33 * fertig), i === 2 ? RED : TINTE); txt(`${i + 1}`, cx, cy + 13, 36, 800, mixc(DUNKEL, WARM, cl(fertig)), 1, 'center');
      z.forEach((s, j) => {const x = q.x + TX - 34, y = q.y + ZY(i, j) + dy, m = S[i * 2 + j]; txt(s, x, y, TP, 800, TINTE, 1, 'left', 0); if (i === 2 && m.k > 0) {g.save(); g.beginPath(); g.rect(m.x, m.y - 8, m.w * m.k, m.h + 16); g.clip(); txt(s, x, y, TP, 800, WARM, 1, 'left', 0); g.restore();}}); g.restore();});});
    g.restore();}}

// ---------- Postfach ----------
const POST = [['Dezember', 'Team', 'Urlaub zwischen den Jahren', '22. Dez.'], ['Dezember', 'Kantine', 'Betriebsurlaub der Kantine', '21. Dez.'], ['Dezember', 'IT-Service', 'Urlaubsvertretung geklärt', '18. Dez.'], ['November', 'Buchhaltung', 'Urlaubsgeld: Abrechnung', '26. Nov.'], ['Oktober', 'Team', 'Urlaubsgrüße aus Südtirol', '14. Okt.'], ['September', 'Empfang', 'Zurück aus dem Urlaub', '8. Sep.'], ['August', 'Einkauf', 'Urlaub: Wer gießt die Blumen?', '19. Aug.'],
  ['Juli', 'Kantine', 'Eis für alle vor dem Urlaub', '9. Juli'], ['Juni', 'IT-Service', 'Urlaub: Abwesenheit einrichten', '23. Juni'], ['Mai', 'Team', 'Urlaubsvertretung im Juni', '20. Mai'], ['April', 'Empfang', 'Post während deines Urlaubs', '15. Apr.'], ['März', 'Betriebsrat', 'Urlaubskalender ist online', '25. März'], ['Februar', 'Einkauf', 'Urlaubsfotos fürs Intranet', '11. Feb.'], ['Januar', 'Arbeitgeber', 'Dein Urlaub 2026', '12. Jan.'], ['Januar', 'Team', 'Urlaubsgrüße aus den Bergen', '2. Jan.']], ZIEL = 13, AB = 118; // alles echte Treffer für „Urlaub“, je Monat eine Mail; vom Arbeitgeber gibt es nur eine
export const stelle = t => mix(2, ZIEL, E.fahrt(t - T.rollt[0], T.rollt[1] - T.rollt[0], .50, .95));
function reihe([, wer, was, wann], y, a, hell, buch) {const q = R(84, y - 56, 800, 112, 32), c = mixc(WARM, TINTE, hell), d = mixc(SLATE, DUNKEL, hell); g.save(); g.globalAlpha *= a; g.fillStyle = rgb(mixc(FL2, TINTE, hell)); g.beginPath(); g.arc(q.x + 62, y, 35, 0, 7); g.fill(); txt(wer[0], q.x + 62, y + 13, 37, 800, mixc(GRAU, WARM, hell), 1, 'center'); txt(wer, q.x + 118, y - 7, 37, 800, c, buch); txt(was, q.x + 118, y + 33, 32, 600, d, buch); txt(wann, q.x + 766, y - 7, 29, 600, d, buch, 'right'); if (wer === 'Arbeitgeber') {const p = R(q.x + 648, y + 5, 118, 40, 20); rand(p, d, .55, 2.5); txt('Muster', p.x + 59, p.y + 29, 27, 600, d, 1, 'center');} g.restore();}
export function postfach(t) {
  const da = 1 - ss(T.konto[0] - .08, T.konto[0] + .16, t); if (t < T.klein[0] || da <= .004) return; g.save(); g.globalAlpha *= da; // frei, bevor das Konto heranwächst
  const p = stelle(t), weg = i => ss(T.leer + i * .03, T.leer + .34 + i * .03, t), blink = (t * 1.0) % 1 < .55 ? 1 : 0;
  // Suchfeld und Reiter
  const F = R(84, 604, 800, 90, 45); flaeche(F, FL); rand(F, SLATE, .34, 2.5); E.lupe(136, 649, 44, GRAU, 1, 5); txt('Urlaub', 176, 665, 46, 800, WARM); linie(176 + breite('Urlaub', 46, 800) + 10, 628, 176 + breite('Urlaub', 46, 800) + 10, 671, WARM, .9 * blink, 3.5); g.fillStyle = rgb(SLATE, .30); g.beginPath(); g.arc(838, 649, 21, 0, 7); g.fill(); linie(830, 641, 846, 657, WARM, .9, 4); linie(846, 641, 830, 657, WARM, .9, 4);
  let x = 84; ['Mails', 'Briefe', 'Portal'].forEach((s, i) => {const w = breite(s, 32, 600) + 52, q = R(x, 720, w, 58, 29), an = i === 0; flaeche(q, an ? WARM : FL, an ? 1 : .8); rand(q, SLATE, an ? 0 : .30); txt(s, x + 26, 760, 32, 600, an ? TINTE : GRAU); x += w + 12;});
  // Monat am Rand
  const wm = 1 - ss(T.leer, T.leer + .3, t); if (wm > 0) mit(wm, () => {for (let i = 0; i < POST.length; i++) if (i === 0 || POST[i][0] !== POST[i - 1][0]) {let e = i; while (POST[e + 1]?.[0] === POST[i][0]) e++; const ein = i === 0 ? 1 : ss(i - .52, i - .24, p), aus = e === POST.length - 1 ? 0 : ss(e + .24, e + .52, p); rolleS(POST[i][0], 884, 764, 48, ein, aus);}});
  // Liste
  g.save(); g.beginPath(); g.rect(60, 792, 850, 546); g.clip(); const ein = eIO(u01(T.hell, T.hell + .46, t)), aus = eIO(u01(T.leer, T.leer + .46, t)), hell = ein > 0 && aus < 1 ? 1 : 0, dim = 1 - .45 * ss(T.hell, T.hell + .35, t);
  for (let i = Math.max(0, Math.floor(p) - 3); i < Math.min(POST.length, p + 4); i++) {const y = 1000 + (i - p) * AB, a = ss(800, 850, y - 14) * (1 - ss(1262, 1330, y)), z = i === ZIEL, w = z ? ss(T.leer + .05, T.leer + .38, t) : weg(Math.max(0, i - 10)); if (a <= 0 || w >= 1) continue; if (z) continue; reihe(POST[i], y - 14 * oC(w), a * (1 - w) * dim * (i === 2 ? ss(T.klein[1] + .28, T.klein[1] + .50, t) : 1), 0, 1); linie(202, y + 59 - 14 * oC(w), 850, y + 59 - 14 * oC(w), SLATE, .16 * a * (1 - w), 2);}
  const e = 1000 + (POST.length - p) * AB; if (e < 1400) txt('Keine älteren Nachrichten aus 2026', 202, e + 4, 30, 600, SLATE, .75 * (1 - ss(1262, 1330, e)) * (1 - weg(5)) * dim); g.restore();
  // Suchrahmen und Fund
  const r0 = ss(T.klein[1] + .10, T.klein[1] + .40, t), y = 1000 + (ZIEL - p) * AB, zu = u01(...T.aufgabe, t);
  if (y < 1400) {const a = (1 - ss(1262, 1330, y)), teil = (x1, x2, fn) => {if (x2 - x1 < .5) return; g.save(); g.beginPath(); g.rect(x1, y - 90, x2 - x1, 200); g.clip(); fn(); g.restore();}, l = x => mix(74, 894, x); const s = 1 + .016 * stoss(t - T.hell - .16, 2.4, 7); g.save(); g.beginPath(); g.rect(40, 792, 900, 546); g.clip(); g.translate(484, y); g.scale(s, s); g.translate(-484, -y); if (ein < 1) teil(l(ein), 1000, () => reihe(POST[ZIEL], y, a, 0, 1)); if (hell) teil(l(aus), l(ein), () => {karte(R(84, y - 56, 800, 112, 32), WARM, 1, .8); reihe(POST[ZIEL], y, a, 1, 1);}); g.restore();}
  if (r0 > 0 && zu <= 0) {const w = ss(T.leer + .1, T.leer + .4, t), l = 1 + .012 * stoss(t - T.rollt[1] + .1, 3, 8); g.save(); g.translate(484, 1000); g.scale(l, l); g.translate(-484, -1000); if (w < 1) {flaeche(REIHE, WARM, .05 * r0 * (1 - ein)); rand(REIHE, WARM, .85 * r0 * (1 - ein), 4);} rand(REIHE, WARM, .42 * w, 3, [14, 12]); g.restore();}
  // 0 Treffer
  const n = u01(T.treffer - .10, T.treffer + .28, t); if (n > 0) rolle('0 Treffer', 80, 909, 126, 800, WARM, n); g.restore();}
const rolleS = (s, x, y, px, kIn, kOut) => txt(s, x, y + (1 - kIn - kOut) * px * .62, px, 800, WARM, (kIn * (1 - kOut)) ** 1.6, 'right', -.01); // blendet beim Rollen, statt an einer Kante abgeschnitten zu werden

// ---------- Aufgabe „Warnung beweisen“: der Suchrahmen wird zum Chip „Du“, gleitet zu „Arbeitgeber“ ----------
export function chipR(t) {const a = eIO(u01(...T.aufgabe, t)), l = eIO(u01(T.chip[0] + .05, T.chip[1], t)), r = eIO(u01(T.chip[0], T.chip[1] - .08, t)), s = 4 * stoss(t - T.chip[1], 3.6, 9), c0 = CHIP[0], c1 = CHIP[1], x1 = mix(c0.x, c1.x, l) + s, x2 = mix(c0.x + c0.w, c1.x + c1.w, r) + s; return mixR(REIHE, R(x1, c0.y, x2 - x1, c0.h, 52), a);}
export function aufgabe(t, inhalt = 1, flaecheAn = true) {
  if (t < T.aufgabe[0] || t > T.konto[1]) return; const u = eIO(u01(...T.aufgabe, t)), q = mixR(REIHE, AUFGABE, u), a = ss(T.aufgabe[0], T.aufgabe[0] + .25, t), c = ss(T.aufgabe[0] + .42, T.aufgabe[0] + .80, t) * inhalt; if (flaecheAn) {karte(q, FL, a, a); rand(q, SLATE, .20 * a);}
  mit(c, () => {txt('Warnung beweisen', 126, 1036, 58, 800, WARM, 1, 'left', -.01); txt('Zuständig im Streitfall', 128, 1092, 35, 600, GRAU); rand(R(786, 992, 52, 52, 26), SLATE, .7, 4); flaeche(SCHIENE, BG, .55); rand(SCHIENE, SLATE, .22); txt('Du', 306, 1240, 46, 800, SLATE, 1, 'center'); txt('Arbeitgeber', 662, 1240, 46, 800, SLATE, 1, 'center');});
  if (inhalt > 0 || t < T.konto[0]) {const p = chipR(t), f = ss(T.aufgabe[0] + .1, T.aufgabe[0] + .55, t), k = t - T.chip[1]; if (f < 1) rand(p, WARM, .42 * (1 - f), 3, [14, 12]); if (k > 0 && k < .7) {const e = oC(k / .7); rand(R(p.x - 16 * e, p.y - 16 * e, p.w + 32 * e, p.h + 32 * e, p.r + 16 * e), WARM, .45 * (1 - k / .7) ** 1.6, 3);}
    if (t < T.konto[0]) {karte(p, WARM, f, .55 * f); g.save(); E.pfad(p); g.clip(); chipText(p, t, t < T.chip[0] ? ss(T.aufgabe[0] + .52, T.aufgabe[0] + .84, t) : 1); g.restore();}}}
export function chipText(p, t, a) { // Beim Entstehen und Vergehen klebt das Wort am Schalter, nur beim Umschalten gleitet der Schalter über die festen Wörter
  const wort = (s, x, y) => txt(s, x, y, 46, 800, TINTE, a, 'center'); if (t < T.chip[0]) wort('Du', p.x + p.w / 2, p.y + p.h / 2 + 16); else if (t < T.konto[0]) {wort('Du', 306, 1240); wort('Arbeitgeber', 662, 1240);} else wort('Arbeitgeber', p.x + p.w / 2, p.y + p.h / 2 + 16);}
