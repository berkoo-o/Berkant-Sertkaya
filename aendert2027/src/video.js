// „Das ändert sich 2027“ als 2D-Motion: neun Stationen untereinander, die Ansicht gleitet von einer zur nächsten und kommt am Ende wieder bei der ersten an.
import * as B from '../../urlaub2027/src/basis.js'; import {T, L, N as BILDER} from './zeit.js'; import {setOv} from './ov.js';
const {g, W, H, RED, WARM, SLATE, BG, rgb, mixc, cl, mix, ss, u01, oC, iC, eIO, feder, stoss, zuf, txt, rr, glut} = B;
const GREEN = [34, 158, 88], HGR = [84, 214, 140], HROT = [255, 104, 110], GOLD = [240, 190, 88], GRAND = [203, 146, 48], DUNKEL = [24, 35, 56], KANTE = [44, 60, 90], JEANS = [47, 78, 124], JEANS2 = [58, 93, 145], BRAUN = [110, 102, 88];
const AB = 1000, OX = 84, OY = 568, BR = 912, HO = 800; // Abstand der Stationen, linke obere Ecke und Größe des Spielfelds
const euro = (v, n = 2) => v.toLocaleString('de-DE', {minimumFractionDigits: n, maximumFractionDigits: n}) + ' €';

// ---------- Bausteine ----------
const IC = {
  apo: 'M24 8h16v16h16v16H40v16H24V40H8V24h16z', zug: 'M18 7h28a8 8 0 0 1 8 8v24a8 8 0 0 1-8 8H18a8 8 0 0 1-8-8V15a8 8 0 0 1 8-8zM18 16v13h28V16zM20 36a3.600 3.600 0 1 0 .1 0zM44 36a3.600 3.600 0 1 0 .1 0zM18 50h7l-4 7h-7zM39 50h7l4 7h-7z', brief: 'M8 15h48L32 34zM8 21l24 19 24-19v28H8z', strom: 'M37 5 13 37h15l-3 22 25-33H34z',
  bett: 'M6 14h6v22h46a0 0 0 0 1 0 0v14h-6v-7H12v7H6zM16 24h10a5 5 0 0 1 5 5v3H16zM35 24h15a8 8 0 0 1 8 8H35z', sprit: 'M12 8h24a4 4 0 0 1 4 4v20h3a6 6 0 0 1 6 6v8a2.500 2.500 0 0 0 5 0V27l-7-7 3.500-3.500 7 7A6 6 0 0 1 59 27v19a7.500 7.500 0 0 1-15 0v-8a1 1 0 0 0-1-1h-3v19H8V12a4 4 0 0 1 4-4zM14 14v14h20V14z', lohn: 'M32 6a26 26 0 1 0 .1 0zM32 12a20 20 0 1 1-.1 0zM29 17h6v14l10 6-3 5-13-8z'};
const P2 = Object.fromEntries(Object.entries(IC).map(([k, d]) => [k, new Path2D(d)]));
function zeichen(k, x, y, s, col, a = 1) {g.save(); g.translate(x - s / 2, y - s / 2); g.scale(s / 64, s / 64); g.fillStyle = rgb(col, a); g.fill(P2[k], 'evenodd'); g.restore();}
function platte(x, y, w, h, r, f, a = 1, rand = null, ra = 1) {if (a <= .003) return; g.fillStyle = rgb(f, a); rr(x, y, w, h, r); g.fill(); if (rand) {g.strokeStyle = rgb(rand, a * ra); g.lineWidth = 2.5; rr(x + 1.25, y + 1.25, w - 2.5, h - 2.5, r - 1); g.stroke();}}
function schatten(x, y, w, h, r, a) {if (a <= .01) return; g.save(); g.shadowColor = `rgba(0,0,0,${.5 * a})`; g.shadowBlur = 46; g.shadowOffsetY = 22; g.fillStyle = 'rgba(0,0,0,1)'; rr(x + 8, y + 8, w - 16, h - 16, r); g.fill(); g.restore();}
const um = (x, y, k, f, rot = 0) => {if (k <= .002) return; g.save(); g.translate(x, y); if (rot) g.rotate(rot); g.scale(k, k); f(); g.restore();}; // um einen Punkt vergrößern
const mit = (a, f) => {if (a <= .004) return; g.save(); g.globalAlpha *= cl(a); f(); g.restore();};
function muenze(x, y, d, o = {}) { // 1 Münze = 1 Euro, teil = sichtbarer Anteil von links
  const {k = 1, rot = false, gr = false, a = 1, teil = 1, dreh = 0} = o; if (k <= .01 || a <= .01) return; const r = d / 2, f = rot ? RED : gr ? GREEN : GOLD, q = rot ? [168, 14, 28] : gr ? [20, 112, 60] : GRAND;
  g.save(); g.globalAlpha *= cl(a); g.translate(x, y); g.scale(k, k); if (teil < 1) {g.beginPath(); g.rect(-r - 1, -r - 1, d * teil + 1, d + 2); g.clip();}
  g.fillStyle = rgb(q); g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.fillStyle = rgb(f); g.beginPath(); g.arc(0, -d * .018, r * .955, 0, 7); g.fill(); g.strokeStyle = rgb(q, .75); g.lineWidth = Math.max(1.5, d * .032); g.beginPath(); g.arc(0, -d * .018, r * .76, 0, 7); g.stroke();
  if (d > 40) {if (dreh) g.rotate(dreh); txt('€', 0, d * .185, d * .56, 800, rot || gr ? WARM : [134, 90, 20], 1, 'center');} g.restore();}
function kopfkarte(y, ic, name, unter, betrag, col, k, hell = true) { // Kopfzeile einer Station: Zeichen, Name, Unterzeile, Betrag
  if (k <= 0) return; const h = 148; um(BR / 2, y + h / 2, .9 + .1 * k, () => mit(ss(0, .5, k), () => {g.translate(-BR / 2, -h / 2); if (hell) schatten(0, 0, BR, h, 34, 1); platte(0, 0, BR, h, 34, hell ? WARM : DUNKEL, 1, hell ? null : KANTE); platte(22, 22, 104, 104, 28, col); zeichen(ic, 74, 74, 64, WARM);
    txt(name, 152, unter ? 68 : 90, 46, 800, hell ? BG : WARM, 1, 'left', -.01); if (unter) txt(unter, 153, 112, 32, 600, hell ? BRAUN : mixc(SLATE, WARM, .35)); if (betrag) txt(betrag, BR - 34, 96, 62, 800, hell ? col : col === RED ? HROT : HGR, 1, 'right', -.02);}));}
function rollzahl(a, b, k, x, y, px, col, wo = 'left', wt = 800) { // jede Stelle, die sich ändert, rollt in ihrem Fenster nach oben
  B.fnt(wt, px, -.02); const br = s => g.measureText(s).width, n = Math.max(a.length, b.length); a = a.padStart(n); b = b.padStart(n); const wk = eIO(k), ba = mix(br(a), br(b), wk); let xa = wo === 'right' ? x - ba : wo === 'center' ? x - ba / 2 : x;
  for (let i = 0; i < n; i++) {const wi = mix(br(a[i]), br(b[i]), wk); if (a[i] === b[i]) txt(b[i], xa, y, px, wt, col, 1, 'left', -.02); else {const e = eIO(cl(k * (1 + .05 * (n - 1)) - (n - 1 - i) * .05)); g.save(); g.beginPath(); g.rect(xa - 20, y - px * .86, wi + 40, px * 1.1); g.clip(); txt(a[i], xa, y - e * px * 1.1, px, wt, col, 1, 'left', -.02); txt(b[i], xa, y + (1 - e) * px * 1.1, px, wt, col, 1, 'left', -.02); g.restore();} xa += wi;}}
const pop = (t, t0, f = 2.3, d = 10) => t <= t0 ? 0 : feder(t - t0, f, d);

// ---------- 1 und 5: die Tasche ----------
const HAUF = Array.from({length: 24}, (_, i) => {const r = i / 24; return {x: 196 + (i * 211 % 520), y: 372 + (i % 4) * 30 + 16 * zuf(i, 3), d: 100 + 12 * zuf(i, 1), v: i % 2, w: (zuf(i, 2) - .5) * 1.2, r};});
function taschenweg() {g.beginPath(); g.moveTo(130, 404); g.lineTo(782, 404); g.lineTo(782, 660); g.quadraticCurveTo(782, 704, 744, 722); g.lineTo(486, 788); g.quadraticCurveTo(456, 797, 426, 788); g.lineTo(168, 722); g.quadraticCurveTo(130, 704, 130, 660); g.closePath();}
function kachel27(y, col, k = 1, dx = 0, rot = 0) {um(456 + dx, y, k, () => {schatten(-170, -94, 340, 188, 46, .8); platte(-170, -94, 340, 188, 46, col); g.strokeStyle = 'rgba(255,255,255,.28)'; g.lineWidth = 2.5; rr(-168, -92, 336, 184, 44); g.stroke(); txt('2027', -2, 39, 112, 800, WARM, 1, 'center', -.03);}, rot);}
const AN = [[-128, 92, 92], [-44, 112, 100], [48, 108, 96], [132, 88, 90]]; // Münzen, die an der Kachel hängen
function tasche(t, zeiten, gibt) {
  const col = gibt ? GREEN : RED, n = zeiten.length; let stand = gibt ? 0 : 3, ruck = 0, zahl = 0;
  for (const [i, z] of zeiten.entries()) {stand += (gibt ? 3 / n : -1) * ss(z + (gibt ? .02 : .12), z + .55, t); ruck += stoss(t - z, 3.1, 7.5) * (gibt ? .8 : 1); if (t >= z) zahl = i + 1;}
  const tief = (3 - stand) * 37, zieh = 9 * ruck; g.save(); g.translate(0, zieh);
  const haufen = v => {for (const [i, m] of HAUF.entries()) if (m.v === v) {const hu = Math.max(0, ...zeiten.map(z => Math.sin(Math.PI * u01(z + .02, z + .36, t)))) * (16 + 22 * zuf(i, 5)); muenze(m.x, m.y + tief - hu, m.d, {dreh: m.w});}};
  haufen(0);
  for (const [i, z] of zeiten.entries()) { // Kachel taucht ein und kommt wieder heraus
    const ab = iC(u01(z - .36, z, t)), vor = eIO(u01(z - .98, z - .40, t)), auf = eIO(u01(z + .10, z + .80, t)); if (t < z - 1 || t > z + .82) continue; const oben = gibt ? -460 : i ? -235 : mix(-235, 78, vor), y = t < z + .10 ? mix(oben, 426, ab) : mix(426, -250, auf), dx = (i % 2 ? 1 : -1) * 34 * (1 - ab) + (i % 2 ? -1 : 1) * 40 * auf, rot = (i % 2 ? 1 : -1) * (.10 * (1 - ab) - .09 * Math.sin(Math.PI * auf));
    const voll = gibt ? 1 - ss(z - .02, z + .10, t) : ss(z + .02, z + .12, t); for (const [j, [ax, ay, d]] of AN.entries()) {const nach = auf * 30 * Math.sin(3 * auf + j); muenze(456 + dx + ax * (1 + .06 * nach / 10), y + ay + nach * .5, d, {a: voll, dreh: (j - 1.5) * .3});}
    kachel27(y, col, 1, dx, rot);
    if (!gibt) {const u = t - z - .36; if (u > 0 && u < .5) {const x0 = 456 + (i % 2 ? -150 : 150); muenze(x0 + (i % 2 ? -60 : 60) * u, 150 + 1500 * u * u - 90 * u, 84, {dreh: u * 5});}}            // eine Münze fällt zurück
  }
  haufen(1);
  if (gibt) {const u = u01(28.55, 29.62, t); if (u > 0 && u < 1) {const x = 470 + 190 * u * Math.sin(u * 5) + 26 * Math.sin(t * 9), y = mix(440, 20, oC(u)) + 20 * Math.sin(t * 13), fl = .35 + .65 * Math.abs(Math.sin(t * 24)); g.save(); g.globalAlpha *= 1 - ss(.80, 1, u); g.translate(x, y); g.rotate(.35 * Math.sin(t * 7)); g.scale(1.5, 1.5); for (const s of [-1, 1]) {g.save(); g.scale(s * fl, 1); g.fillStyle = rgb([196, 178, 146]); g.beginPath(); g.ellipse(20, -8, 22, 14, -.5, 0, 7); g.fill(); g.fillStyle = rgb([168, 148, 116]); g.beginPath(); g.ellipse(15, 10, 15, 11, .5, 0, 7); g.fill(); g.fillStyle = rgb([120, 102, 78]); g.beginPath(); g.arc(24, -9, 4, 0, 7); g.fill(); g.restore();} g.fillStyle = rgb([92, 78, 60]); rr(-4, -15, 8, 34, 4); g.fill(); g.strokeStyle = rgb([92, 78, 60]); g.lineWidth = 2; g.beginPath(); g.moveTo(-2, -14); g.lineTo(-9, -27); g.moveTo(2, -14); g.lineTo(9, -27); g.stroke(); g.restore();}} // aus der leeren Tasche flattert eine Motte
  taschenweg(); g.save(); g.shadowColor = `rgba(0,0,0,${window.OHNE ? 0 : .45})`; g.shadowBlur = 40; g.shadowOffsetY = 18; g.fillStyle = rgb(JEANS); g.fill(); g.restore(); g.save(); taschenweg(); g.clip(); const q = g.createLinearGradient(0, 404, 0, 800); q.addColorStop(0, rgb(JEANS2)); q.addColorStop(1, rgb(mixc(JEANS, BG, .28))); g.fillStyle = q; g.fillRect(120, 400, 680, 400);
  g.strokeStyle = 'rgba(255,255,255,.035)'; g.lineWidth = 3; g.beginPath(); for (let i = -40; i < 80; i++) {g.moveTo(100 + i * 11, 400); g.lineTo(100 + i * 11 + 190, 800);} g.stroke(); g.fillStyle = 'rgba(255,255,255,.07)'; g.fillRect(120, 400, 680, 58); g.restore();
  g.strokeStyle = rgb(GOLD, .9); g.lineWidth = 4; g.lineCap = 'round'; g.setLineDash([15, 11]); for (const y of [418, 446]) {g.beginPath(); g.moveTo(150, y); g.lineTo(762, y); g.stroke();} g.save(); g.translate(456, 590); g.scale(.945, .93); g.translate(-456, -590); g.beginPath(); g.moveTo(130, 462); g.lineTo(130, 660); g.quadraticCurveTo(130, 704, 168, 722); g.lineTo(426, 788); g.quadraticCurveTo(456, 797, 486, 788); g.lineTo(744, 722); g.quadraticCurveTo(782, 704, 782, 660); g.lineTo(782, 462); g.stroke(); g.restore(); g.setLineDash([]); g.lineCap = 'butt';
  for (const x of [156, 756]) {g.fillStyle = rgb([150, 92, 48]); g.beginPath(); g.arc(x, 432, 11, 0, 7); g.fill(); g.fillStyle = rgb([214, 150, 92]); g.beginPath(); g.arc(x - 1, 430, 7.500, 0, 7); g.fill();}
  if (gibt) {const e = pop(t, zeiten[0]); um(456, 590, e, () => txt('+', 0, 62, 210, 800, WARM, 1, 'center'));} else if (zahl) {const z = zeiten[zahl - 1]; um(456, 600, .8 + .2 * pop(t, z, 2.6, 9), () => txt(`${zahl}×`, 0, 52, 156, 800, WARM, ss(z, z + .06, t), 'center', -.02));}
  g.restore();
}

// ---------- 2: Apotheke und Krankenhaus ----------
function blister(t) { // Tablettenstreifen, bis die Münzen kommen; eine Tablette wird herausgedrückt
  const e = pop(t, T.fahrt[0][1] + .02, 1.9, 9), a = eIO(u01(T.alt - .42, T.alt + .02, t)), d = T.fahrt[0][1] + .62; if (e <= 0 || a >= 1) return;
  um(456, mix(296, 250, a), (.85 + .15 * e) * (1 - .35 * a) * (1 + .02 * stoss(t - d, 3, 9)), () => mit(ss(0, .4, e) * (1 - ss(.35, 1, a)), () => {schatten(-360, -116, 720, 232, 34, 1); const q = g.createLinearGradient(-360, -116, 360, 116); q.addColorStop(0, 'rgb(196,206,220)'); q.addColorStop(.45, 'rgb(232,238,246)'); q.addColorStop(.6, 'rgb(184,196,212)'); q.addColorStop(1, 'rgb(214,222,234)'); g.fillStyle = q; rr(-360, -116, 720, 232, 34); g.fill(); g.strokeStyle = 'rgba(70,86,112,.28)'; g.lineWidth = 3; g.setLineDash([9, 9]); g.beginPath(); g.moveTo(-340, 0); g.lineTo(340, 0); g.stroke(); g.setLineDash([]);
    for (let i = 0; i < 10; i++) {const x = -276 + (i % 5) * 138, y = i < 5 ? -58 : 58, r = i === 2; g.fillStyle = 'rgba(70,86,112,.22)'; g.beginPath(); g.arc(x, y + 5, 45, 0, 7); g.fill(); const u = r ? u01(d, d + .62, t) : 0; if (r && u > 0) {g.fillStyle = 'rgb(120,134,156)'; g.beginPath(); g.arc(x, y, 38, 0, 7); g.fill();} if (u >= 1) continue; g.save(); g.translate(x + 40 * u, y - 250 * u + 420 * u * u); g.rotate(1.6 * u); g.globalAlpha *= 1 - ss(.75, 1, u); g.fillStyle = rgb([228, 218, 200]); g.beginPath(); g.arc(0, 2, 37, 0, 7); g.fill(); g.fillStyle = rgb([255, 251, 243]); g.beginPath(); g.arc(0, -2, 36, 0, 7); g.fill(); g.strokeStyle = rgb([214, 202, 182]); g.lineWidth = 5; g.beginPath(); g.moveTo(-24, -2); g.lineTo(24, -2); g.stroke(); g.restore();}
  }));}
function reihe(y, jahr, n, rot, d, st, t, t0, tr, schritt, puls = 0, a = 1) { // eine Zeile Münzen
  const X = 168; txt(jahr, 2, y + 15, 42, 800, jahr === '2027' ? WARM : mixc(SLATE, WARM, .25), a * ss(t0 - .25, t0, t)); for (let i = 0; i < Math.ceil(n); i++) {const k = pop(t, t0 + i * schritt, 2.6, 12); muenze(X + d / 2 + i * st, y, d, {k: k * (1 + .10 * Math.sin(Math.PI * u01(puls + i * .04, puls + i * .04 + .34, t))), a});}
  for (let i = 0; i < Math.ceil(rot); i++) {const z = tr + i * .15 * (d > 60 ? 1.4 : .6), u = u01(z - .26, z, t); if (u <= 0) continue; muenze(X + d / 2 + (n + i) * st, y - (1 - iC(u)) * 210 - 12 * Math.abs(stoss(t - z, 2.6, 9)), d, {rot: true, a: ss(0, .35, u), teil: Math.min(1, rot - i)});}}
function apotheke(t) {
  const zu = ss(T.kh - .5, T.kh - .05, t); g.save(); g.translate(0, 176 * (1 - eIO(u01(T.kh - .62, T.kh + .12, t)))); kopfkarte(0, 'apo', 'Medikament', 'auf Rezept, Zuzahlung', '+2,50 €', RED, pop(t, T.fahrt[0][0] + .35, 1.8, 9));
  blister(t); mit(1 - .55 * zu, () => {reihe(214, '2026', 5, 0, 86, 96, t, T.alt, 0, .09, T.statt); reihe(324, '2027', 5, 2.5, 86, 96, t, T.neu, T.rot, .06);}); g.restore();
  const k = pop(t, T.kh - .12, 1.8, 9); g.save(); g.translate(0, (1 - oC(u01(T.kh - .2, T.kh + .35, t))) * 120); kopfkarte(420, 'bett', 'Krankenhaus', 'pro Tag, höchstens 28 Tage im Jahr', '+5 €', RED, k); g.restore();
  reihe(630, '2026', 10, 0, 44, 48.5, t, T.khAlt, 0, .035, T.khStatt); reihe(716, '2027', 10, 5, 44, 48.5, t, T.khAlt + .35, T.khNeu + .1, .02);
}

// ---------- 3: Deutschlandticket ----------
const MON = ['Jan', 'Feb', 'Mär', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez'];
function ticket(t) {
  kopfkarte(0, 'zug', 'Deutschlandticket', 'jeden Monat', '+3,80 €', RED, pop(t, T.fahrt[1][0] + .35, 1.8, 9));
  const e = pop(t, T.ticket - .35, 1.6, 8), zu = eIO(u01(T.monat[0] - .55, T.monat[0] + .1, t)), y = mix(214, 196, zu), h = mix(420, 190, zu), sch = 7 * stoss(t - T.preis, 3, 7);
  um(456, y + h / 2, .86 + .14 * e, () => mit(ss(0, .4, e), () => {g.translate(-456, -h / 2); const rk = mix(34, 24, zu), R = 40; g.save(); g.beginPath(); g.moveTo(R, 0); g.arcTo(912, 0, 912, R, R); g.lineTo(912, h / 2 - rk); g.arc(912, h / 2, rk, -Math.PI / 2, Math.PI / 2, true); g.arcTo(912, h, 912 - R, h, R); g.arcTo(0, h, 0, h - R, R); g.lineTo(0, h / 2 + rk); g.arc(0, h / 2, rk, Math.PI / 2, -Math.PI / 2, true); g.arcTo(0, 0, R, 0, R); g.closePath(); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 46; g.shadowOffsetY = 22; g.fillStyle = rgb([38, 62, 104]); g.fill(); g.restore();
    mit(1 - ss(0, .5, zu), () => {txt('Deutschland', 62, 102, 54, 800, WARM); txt('TICKET', 64, 148, 34, 800, mixc(SLATE, WARM, .5), 1, 'left', .08); txt('Abo im Monat', 64, h - 52, 36, 600, mixc(SLATE, WARM, .5)); for (let i = 0; i < 9; i++) for (let j = 0; j < 9; j++) if (zuf(i * 9 + j, 7) > .46 || (i < 3 && j < 3) || (i > 5 && j < 3) || (i < 3 && j > 5)) {g.fillStyle = rgb(WARM, .92); g.fillRect(716 + i * 15, 52 + j * 15, 15.4, 15.4);}});
    {const u = u01(16.05, 17.0, t); if (u > 0 && u < 1) {g.save(); rr(0, 0, 912, h, 40); g.clip(); const x = mix(-260, 1100, eIO(u)), q = g.createLinearGradient(x, 0, x + 200, 60); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(.5, 'rgba(255,255,255,.20)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 912, h); g.restore();}}
    g.setLineDash([14, 12]); g.strokeStyle = rgb(WARM, .25); g.lineWidth = 3; g.beginPath(); g.moveTo(660, 30); g.lineTo(660, h - 30); g.stroke(); g.setLineDash([]);
    rollzahl('63,00 €', '66,80 €', u01(T.preis - .15, T.preis + .75, t), 62, mix(h * .5 + 82, h * .5 + 36, zu) + sch * .3, mix(148, 104, zu), mixc(WARM, [255, 214, 214], ss(T.preis, T.preis + .5, t)));
    mit(ss(.5, 1, zu), () => txt('im Monat', 700, h / 2 + 14, 40, 600, WARM));}));
  const su = [T.monat[0], T.monat[1]], st = (su[1] - su[0]) / 12; let n = 0;
  for (let i = 0; i < 12; i++) {const x = (i % 6) * 154.4, yy = 420 + (i / 6 | 0) * 144, k = oC(u01(T.monat[0] - .45 + i * .02, T.monat[0] - .05 + i * .02, t)), z = su[0] + i * st, v = ss(z, z + .12, t); n += v >= .5 ? 1 : 0; if (k > 0) um(x + 70, yy + 64, (.8 + .2 * k) * (1 + .09 * Math.sin(Math.PI * u01(z, z + .28, t))), () => mit(k, () => {platte(-70, -64, 140, 128, 28, mixc(DUNKEL, RED, v), 1, mixc(KANTE, [245, 90, 98], v)); txt(MON[i], 0, -14, 32, 600, mixc(SLATE, WARM, .4 + .6 * v), 1, 'center'); txt('+3,80', 0, 36, 42, 800, WARM, v, 'center', -.02);}));}
  mit(ss(T.monat[0] - .2, T.monat[0] + .1, t), () => {txt('Summe', 0, 772, 46, 800, mixc(SLATE, WARM, .4)); txt('+' + euro(3.8 * n), BR, 778, 78, 800, HROT, 1, 'right', -.02);});
}

// ---------- 4: Brief ----------
function marke(wert, col, a = 1) {mit(a, () => {const w = 176, h = 214; g.fillStyle = rgb([255, 252, 246]); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.fill(); g.fillStyle = rgb([226, 214, 194]); for (let i = 0; i <= 11; i++) for (const s of [-1, 1]) {g.beginPath(); g.arc(-w / 2 + i * w / 11, s * h / 2, 5.2, 0, 7); g.fill();} for (let i = 1; i < 13; i++) for (const s of [-1, 1]) {g.beginPath(); g.arc(s * w / 2, -h / 2 + i * h / 13, 5.2, 0, 7); g.fill();}
  platte(-w / 2 + 16, -h / 2 + 16, w - 32, h - 32, 10, col); zeichen('brief', 0, -34, 74, WARM, .95); txt(wert, 0, 66, 54, 800, WARM, 1, 'center', -.03);});}
function brief(t) {
  kopfkarte(0, 'brief', 'Standardbrief', 'innerhalb Deutschlands', '+0,20 €', RED, pop(t, T.fahrt[2][0] + .35, 1.8, 9)); const e = pop(t, T.brief - .35, 1.6, 8), s = stoss(t - T.marke, 2.8, 7);
  um(456, 478 + 10 * s, .88 + .12 * e, () => mit(ss(0, .4, e), () => {
    const w = 856, h = 510; schatten(-w / 2, -h / 2, w, h, 26, 1); platte(-w / 2, -h / 2, w, h, 26, WARM); g.strokeStyle = rgb([220, 208, 186]); g.lineWidth = 4; g.beginPath(); g.moveTo(-w / 2 + 14, h / 2 - 12); g.lineTo(-70, 30); g.moveTo(w / 2 - 14, h / 2 - 12); g.lineTo(70, 30); g.stroke();
    platte(-w / 2 + 52, -h / 2 + 56, 190, 15, 7, [206, 196, 178]); platte(-w / 2 + 52, -h / 2 + 88, 140, 15, 7, [206, 196, 178]); for (const [i, b] of [330, 272, 300].entries()) platte(-150, 42 + i * 50, b, 22, 11, [70, 76, 90]);
    const X = w / 2 - 136, Y = -h / 2 + 146, ab = eIO(u01(T.marke - .62, T.marke - .05, t)), hin = 1 + .12 * Math.sin(Math.PI * u01(T.markeAlt, T.markeAlt + .5, t)); // alte Marke löst sich und liegt danach unten links
    um(mix(X, -w / 2 + 142, ab), mix(Y, h / 2 - 140, ab) - 60 * Math.sin(Math.PI * ab), mix(1, .88, ab) * hin, () => {marke('0,95', mixc([96, 112, 140], [132, 140, 154], ab)); const d = oC(u01(T.markeAlt - .05, T.markeAlt + .35, t)); if (d > 0) {g.strokeStyle = rgb(RED); g.lineWidth = 11; g.lineCap = 'round'; g.beginPath(); g.moveTo(-84, 92); g.lineTo(-84 + 168 * d, 92 - 184 * d); g.stroke(); g.lineCap = 'butt';}}, -.16 * ab);
    const u = u01(T.marke - .24, T.marke, t); if (u > 0) um(X, Y, mix(2.1, 1, iC(u)) * (1 + .05 * s), () => marke('1,15', RED, ss(0, .5, u)), .05 * (1 - iC(u)));
    const st = oC(u01(T.marke + .28, T.marke + .5, t)); if (st > 0) {g.save(); g.globalAlpha *= st * .8; g.translate(X - 148, Y + 20); g.scale(mix(1.3, 1, st), mix(1.3, 1, st)); g.strokeStyle = rgb([40, 48, 66]); g.lineWidth = 5; g.beginPath(); g.arc(0, 0, 74, 0, 7); g.stroke(); txt('01.01.', 0, -2, 36, 800, [40, 48, 66], 1, 'center'); txt('2027', 0, 34, 34, 800, [40, 48, 66], 1, 'center'); for (let i = 0; i < 4; i++) {g.beginPath(); for (let x = 0; x <= 130; x += 5) g.lineTo(-210 + x, -36 + i * 24 + 7 * Math.sin(x * .09)); g.stroke();} g.restore();}
  }));
}

// ---------- 6: Mindestlohn ----------
function lohn(t) {
  const e = pop(t, T.fahrt[4][0] + .3, 1.8, 9), cx = 214, cy = 240, r = 190, u = eIO(u01(T.uhr[0], T.uhr[1], t));
  um(cx, cy, .8 + .2 * e, () => mit(ss(0, .4, e), () => {g.fillStyle = rgb(DUNKEL); g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.lineWidth = 26; g.strokeStyle = rgb(KANTE); g.beginPath(); g.arc(0, 0, r - 13, 0, 7); g.stroke(); g.strokeStyle = rgb(GREEN); g.lineCap = 'round'; if (u > .002) {g.beginPath(); g.arc(0, 0, r - 13, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * u); g.stroke();}
    g.lineWidth = 5; for (let i = 0; i < 12; i++) {const a = i * Math.PI / 6, q = i % 3 ? 138 : 128; g.strokeStyle = rgb(mixc(SLATE, WARM, i % 3 ? .2 : .8)); g.beginPath(); g.moveTo(q * Math.sin(a), -q * Math.cos(a)); g.lineTo(148 * Math.sin(a), -148 * Math.cos(a)); g.stroke();}
    const zg = (a, l, b, c) => {g.strokeStyle = rgb(c); g.lineWidth = b; g.beginPath(); g.moveTo(-18 * Math.sin(a), 18 * Math.cos(a)); g.lineTo(l * Math.sin(a), -l * Math.cos(a)); g.stroke();}; zg(Math.PI / 6 * (8 + u), 78, 15, WARM); zg(2 * Math.PI * u, 118, 10, WARM); g.fillStyle = rgb(GREEN); g.beginPath(); g.arc(0, 0, 14, 0, 7); g.fill(); g.lineCap = 'butt';}));
  mit(ss(T.uhr[0] - .2, T.uhr[0] + .2, t), () => {txt('1 Stunde', 468, 122, 46, 800, mixc(SLATE, WARM, .45)); rollzahl('13,90 €', '14,60 €', u01(T.lohn - .5, T.lohn + .35, t), 464, 246, 122, WARM);});
  const p = pop(t, T.lohn + .1, 2.2, 9); um(596, 332, p, () => {platte(-132, -50, 264, 100, 50, GREEN); txt('+0,70 €', 0, 21, 60, 800, WARM, 1, 'center', -.02);});
  const k = pop(t, T.woche - .3, 1.8, 9); kopfkarte(482, 'lohn', '40-Stunden-Woche', 'vor Steuern und Abgaben', '+28 €', GREEN, k); // 40 × 0,70 €
  for (let i = 0; i < 28; i++) muenze(33 + (i % 14) * 65, 678 + (i / 14 | 0) * 64, 56, {k: pop(t, T.woche - .2 + i * .012, 2.6, 12), gr: true});
}

// ---------- 7: Stromsteuer ----------
function strom(t) {
  kopfkarte(0, 'strom', 'Stromsteuer', 'je Kilowattstunde', '', GREEN, pop(t, T.fahrt[5][0] + .3, 1.8, 9)); const f = iC(u01(T.faellt[0], T.faellt[1] - .25, t)), nach = Math.abs(stoss(t - T.faellt[1] + .25, 2.2, 6)) * 16, hoch = 2.05 * (1 - f) + .1 * f;
  mit(1, () => rollzahl('2,05 Cent', '0,10 Cent', u01(T.faellt[0], T.faellt[1], t), BR - 34, 95, 58, GREEN, 'right'));
  const e = pop(t, T.fahrt[5][0] + .5, 1.8, 9), y0 = 520, hm = 300, mx = 239 * (1 - eIO(u01(T.zaehler[0] - .75, T.zaehler[0] - .1, t))); g.save(); g.translate(mx, 0); mit(ss(0, .4, e), () => {platte(0, 184, 434, 366, 34, DUNKEL, 1, KANTE); g.setLineDash([14, 11]); g.strokeStyle = rgb(SLATE, .8 * ss(.05, .3, f)); g.lineWidth = 4; rr(137, y0 - hm + 2, 160, hm - 2, 22); g.stroke(); g.setLineDash([]); const hh = Math.max(15, hm * hoch / 2.05 * e) + nach; platte(135, y0 - hh, 164, hh, Math.min(24, hh / 2), mixc([255, 196, 70], HGR, f)); if (f < .5) zeichen('strom', 217, y0 - hh / 2 - 4, 96 * (1 - 2 * f), BG, .85);}); g.restore();
  const z = pop(t, T.zaehler[0] - .35, 1.8, 9), kwh = Math.round(3000 * eIO(u01(T.zaehler[0], T.zaehler[1], t))); um(695, 367, .85 + .15 * z, () => mit(ss(0, .4, z), () => {platte(-217, -183, 434, 366, 34, DUNKEL, 1, KANTE); txt('Verbrauch im Jahr', 0, -112, 36, 600, mixc(SLATE, WARM, .45), 1, 'center'); const s = String(kwh).padStart(4, '0'); for (let i = 0; i < 4; i++) {platte(-180 + i * 92, -66, 84, 128, 18, [10, 15, 24], 1, KANTE); txt(s[i], -138 + i * 92, 30, 92, 800, WARM, 1, 'center');} txt('Kilowattstunden', 0, 128, 40, 800, WARM, 1, 'center');}));
  const s = pop(t, T.siebzig - .1, 2, 9), aus = ss(T.wenn - .1, T.wenn + .25, t) * (1 - ss(T.an, T.an + .25, t)); um(456, 644, (.85 + .15 * s) * (1 + .05 * stoss(t - T.an, 2.4, 7)), () => mit(ss(0, .4, s), () => {platte(-456, -74, 912, 148, 34, GREEN, 1 - .88 * aus); g.setLineDash([16, 12]); g.strokeStyle = rgb(HGR, aus); g.lineWidth = 4; rr(-453, -71, 906, 142, 32); g.stroke(); g.setLineDash([]); txt('Ersparnis im Jahr', -418, 18, 48, 800, WARM, 1 - .35 * aus); txt('≈ 70 €', 420, 30, 88, 800, WARM, 1 - .35 * aus, 'right', -.02);}));
  const w = pop(t, T.wenn - .15, 1.8, 9), an = eIO(u01(T.an - .18, T.an + .12, t)); um(456, 756, .9 + .1 * w, () => mit(ss(0, .4, w), () => {txt('Anbieter gibt es weiter', -418, 15, 42, 600, WARM); platte(300, -33, 120, 66, 33, mixc([70, 82, 106], HGR, an)); g.fillStyle = rgb(WARM); g.beginPath(); g.arc(mix(333, 387, an), 0, 26, 0, 7); g.fill();}));
}

// ---------- 8: Tankstelle ----------
function tank(t) {
  const e = pop(t, T.fahrt[6][0] + .3, 1.7, 9), w = 912, h = 760, x0 = 40, x1 = 872, d = t - T.rabatt;
  const wander = ss(T.wandert, T.wandert + .3, t) * (1 - ss(52.1, 52.5, t)), de = eIO(u01(T.deckel - .55, T.deckel + .1, t)), yD = mix(-60, 300, de) + 8 * stoss(t - T.deckel - .1, 2.6, 8) + wander * 46 * Math.sin((t - T.wandert) * 3.6);
  const roh = q => 440 + 46 * Math.sin(q * 1.35 + .4) + 26 * Math.sin(q * 2.9 + 1.1) + 9 * Math.sin(q * 6.1) - 165 * ss(T.rabatt + .02, T.rabatt + .5, q), linie = x => {const q = t - (x1 - 96 - x) / 250, y = roh(q); return de > .01 ? Math.max(y, yD + 15 - (1 - de) * 400) : y;};
  um(456, h / 2, .9 + .1 * e, () => mit(ss(0, .4, e), () => {g.translate(-456, -h / 2); platte(0, 0, w, h, 40, DUNKEL, 1, KANTE); g.save(); rr(3, 3, w - 6, h - 6, 38); g.clip();
    g.strokeStyle = rgb(KANTE, .75); g.lineWidth = 2; for (let i = 1; i < 6; i++) {g.beginPath(); g.moveTo(0, i * 127); g.lineTo(w, i * 127); g.stroke();} for (let i = 0; i < 9; i++) {const x = ((i * 125 - t * 250) % 1125 + 1125) % 1125 - 60; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();}
    const xe = x1 - 96, k = ss(T.zone - .5, T.zone, t); if (k > 0) {const q = g.createLinearGradient(0, yD, 0, h); q.addColorStop(0, rgb(HGR, .26 * k)); q.addColorStop(1, rgb(HGR, .03 * k)); g.fillStyle = q; g.fillRect(0, yD, w, h);}
    g.beginPath(); for (let x = -10; x <= xe; x += 6) g.lineTo(x, linie(x)); g.strokeStyle = rgb(GOLD); g.lineWidth = 12; g.lineJoin = 'round'; g.stroke(); g.lineTo(xe, h); g.lineTo(-10, h); g.closePath(); {const q = g.createLinearGradient(0, 250, 0, h); q.addColorStop(0, rgb(GOLD, .22)); q.addColorStop(1, rgb(GOLD, 0)); g.fillStyle = q; g.fill();}
    const ye = linie(xe); if (de > 0) {platte(0, yD - 15, w, 20, 0, RED); g.fillStyle = 'rgba(255,255,255,.22)'; g.fillRect(0, yD - 15, w, 3); platte(40, yD - 117, 420, 88, 26, RED); txt('Höchstpreis', 250, yD - 54, 54, 800, WARM, 1, 'center', -.01); const p = wander; if (p > .01) mit(p, () => {g.strokeStyle = rgb(WARM); g.lineWidth = 9; g.lineCap = 'round'; g.lineJoin = 'round'; const a = 560, b = yD - 72; g.beginPath(); g.moveTo(a, b - 34); g.lineTo(a, b + 34); g.moveTo(a - 17, b - 18); g.lineTo(a, b - 36); g.lineTo(a + 17, b - 18); g.moveTo(a - 17, b + 18); g.lineTo(a, b + 36); g.lineTo(a + 17, b + 18); g.stroke(); g.lineCap = 'butt'; txt('beweglich', 600, b + 16, 44, 800, WARM);});}
    glut(xe, ye, 90, .5, GOLD); g.fillStyle = rgb(GOLD); g.beginPath(); g.arc(xe, ye, 54, 0, 7); g.fill(); zeichen('sprit', xe + 1, ye, 62, BG);
    const r = pop(t, T.fahrt[6][1] + .35, 2, 9); if (r > 0 && d < 1.1) {const fa = Math.max(0, d), yy = mix(roh(t) + 150, 640, .5) + 1500 * fa * fa, kn = ss(T.rabatt - .35, T.rabatt, t); um(560 + 5 * Math.sin(t * 60) * kn * (d < 0), yy, r, () => {platte(-170, -48, 340, 96, 48, GREEN); txt('Tankrabatt', 0, 18, 52, 800, WARM, 1, 'center', -.01);}, .5 * fa);}
    g.restore();}));
}

// ---------- 9: Abstimmung ----------
const WAHL = [['apo', 'Apotheke', RED], ['lohn', 'Mindestlohn', GREEN], ['zug', 'Ticket', RED], ['strom', 'Strom', GREEN], ['brief', 'Brief', RED], ['sprit', 'Tanken', [214, 150, 40]]];
function wahl(t) {for (const [i, [ic, n, c]] of WAHL.entries()) {const k = pop(t, T.wahl - .45 + i * .07, 2, 9), z = T.wahl + .42 + i * .38, h = ss(z - .19, z - .10, t) * (1 - ss(z + .19, z + .28, t)); if (k <= 0) continue; um((i % 2) * 468 + 222, (i / 2 | 0) * 262 + 120, (.8 + .2 * k) * (1 + .035 * h), () => mit(ss(0, .4, k), () => {if (h > .05) schatten(-222, -120, 444, 240, 40, h); platte(-222, -120, 444, 240, 40, mixc(DUNKEL, WARM, h), 1, mixc(KANTE, WARM, h)); platte(-194, -92, 108, 108, 30, c); zeichen(ic, -140, -38, 66, WARM); txt(n, -192, 88, 54, 800, mixc(WARM, BG, h), 1, 'left', -.01);}));}}

// ---------- Ablauf ----------
const ST = [t => tasche(t > L / 2 ? t - L : t, T.griff, false), apotheke, ticket, brief, t => tasche(t, T.gabe, true), lohn, strom, tank, wahl], M = ST.length;
const fahrt = t => T.fahrt.reduce((s, [a, b]) => s + eIO(u01(a, b, t)), 0);
function male(t) {
  t = ((t % L) + L) % L; const s = fahrt(t), gr = ss(27.9, 28.9, t) * (1 - ss(41.9, 42.9, t)), am = ss(41.9, 42.9, t) * (1 - ss(55.6, 56.6, t)); const puls = (t > 50 || t < 8 ? T.griff : t < 34 ? T.gabe : []).reduce((q, z) => q + (t >= z ? Math.exp(-(t - z) * 5) : 0), 0); glut(540, 960, 980, .17 + .04 * am + .13 * puls, mixc(mixc(RED, GREEN, gr), [70, 110, 190], am));
  for (let i = 0; i <= M; i++) {const d = i - s; if (Math.abs(d) >= .999) continue; g.save(); g.translate(OX + BR / 2, OY + HO / 2 + d * AB); const k = 1 - .10 * Math.abs(d); g.scale(k, k); g.translate(-BR / 2, -HO / 2); g.globalAlpha = 1 - ss(.35, .95, Math.abs(d)); ST[i % M](t); g.restore();}
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-out'; for (const [a, b] of [[548, 470], [1374, 1402]]) {const q = g.createLinearGradient(0, a, 0, b); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(0,0,0,1)'); g.fillStyle = q; if (a > b) g.fillRect(0, 0, W, a); else g.fillRect(0, a, W, H - a);} g.restore(); // oben und unten bleibt Platz für die Schrift
}
const licht = () => [540, 960, .9], Q = new URLSearchParams(location.search), NN = +(Q.get('n') || 8), FPS = +(Q.get('fps') || 50);
window.setT = (t, n = NN) => {t = ((t % L) + L) % L; B.ausgabe(t, n, male, licht, Math.round(t * 50)); setOv(t);}; window.TOTAL = Math.round(BILDER * FPS / 50); window.renderFrame = f => window.setT(f * L / window.TOTAL); window.T = T; window.LAENGE = L;
const FS = await Promise.all([600, 800].map(q => document.fonts.load(`${q} 48px "Inter Tight"`, 'Aäöüß≈€123'))); if (FS.some(q => !q.length)) throw new Error('Schrift fehlt'); setT(+(Q.get('t') || 0)); window.ready = true;
if (Q.has('spiel')) {const a = performance.now(), f = () => {setT((performance.now() - a) / 1000 + +(Q.get('t') || 0), 1); requestAnimationFrame(f);}; f();}
window.frei = (t, k = 1.5) => {window.OHNE = true; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H); g.save(); g.translate(540 - 456 * k, 700); g.scale(k, k); tasche(t, T.griff, false); g.restore(); return g.canvas.toDataURL('image/png');}; // freigestellte Tasche für das Thumbnail (thumb.mjs)
