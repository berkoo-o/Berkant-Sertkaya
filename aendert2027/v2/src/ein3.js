// Einstieg 3 · „Die Rechnung“: Ein Kassenbon wird gedruckt, drei Druckstöße setzen drei Posten, dann reißt er ab und der rote Punkt 1 wird zur Tablette
import {g, W, WARM, RED, BG, rgb, mixc, cl, mix, ss, K, G, nach, zuf, bild, rr, txt, um, mit, schatten, muenze, breite} from './werk.js';
const PI = Math.PI, SY = 1330, PB = 840, HIT = [.5455, 1.6364, 2.7273], RISS = 3.2727, TINTE = [22, 23, 29], ROT = [214, 24, 38];
export async function laden() {await Promise.all([600, 700, 800].map(w => document.fonts.load(`${w} 100px "Inter Tight"`, '2027 Rechnung?€+')));}
// ---------- Zeit ----------
// herausgeschobene Papierlänge: der Kopf läuft durch, dann je Posten ein kräftiger Stoß und ein kleiner Nachschub
const KOPF = 476, ZEILE = 130, ST = [KOPF, KOPF + 120, KOPF + ZEILE + 120, KOPF + 2 * ZEILE + 120], RU = [KOPF, KOPF + ZEILE + 6, KOPF + 2 * ZEILE + 6]; // nach dem Stoß, nach dem Nachschub
const SCH = [[-1, -30], [-.9, 20, 'none'], [.36, KOPF, 'power1.out'], [.44, KOPF]]; HIT.forEach((h, i) => SCH.push([h - .02, RU[i] - 12, 'power1.inOut'], [h + .115, ST[i + 1], 'power3.out'], ...(i < 2 ? [[h + .53, ST[i + 1]], [h + .62, RU[i + 1], 'power2.out'], [h + .97, RU[i + 1]]] : [[h + .30, ST[3]], [h + .42, KOPF + 3 * ZEILE + 6, 'power2.inOut']])));
const VOR = t => K(t, SCH);
const stoss = (t, f, d, ab = 0) => HIT.reduce((s, h, i) => s + (i === 2 ? 1.25 : 1) * nach(t - h - ab, f, d), 0);
const kam = t => K(t, [[-1, 1.215], [0, 1.19], [.55, 1.09, 'sine.inOut'], [1.64, 1.015, 'sine.inOut'], [2.85, .945, 'sine.inOut'], [3.5, .935, 'none']]) * (1 + .011 * stoss(t, 3.4, 8));
// ---------- Papierbild: u = Abstand von der Oberkante, doppelte Auflösung ----------
const UP = [0, 1, 2].map(i => KOPF + ZEILE * i + 60), PX = -320, PR = 44, TH = 900;
const papier = ohne => bild('bon' + ohne, PB * 2, TH * 2, () => {
  g.scale(2, 2); g.beginPath(); g.moveTo(0, TH); g.lineTo(0, 12); const n = 42, b = PB / n; for (let i = 0; i < n; i++) {g.lineTo((i + .5) * b, 1); g.lineTo((i + 1) * b, 12);} g.lineTo(PB, TH); g.closePath(); g.clip();
  let q = g.createLinearGradient(0, 0, PB, 0); [[0, [226, 222, 214]], [.03, [243, 240, 233]], [.3, [252, 250, 245]], [.62, [247, 244, 238]], [.95, [226, 222, 215]], [1, [206, 202, 196]]].forEach(([p, c]) => q.addColorStop(p, rgb(c))); g.fillStyle = q; g.fillRect(0, 0, PB, TH);
  for (let i = 0; i < 2600; i++) {const x = zuf(i, 1) * PB, y = zuf(i, 2) * TH, a = zuf(i, 3) * PI, l = 3 + 9 * zuf(i, 4); g.strokeStyle = zuf(i, 5) > .5 ? 'rgba(120,108,90,.055)' : 'rgba(255,255,255,.30)'; g.lineWidth = .9; g.beginPath(); g.moveTo(x, y); g.lineTo(x + l * Math.cos(a), y + l * Math.sin(a)); g.stroke();}
  const L0 = 56, R0 = PB - 64, M = (L0 + R0) / 2, BR = R0 - L0, grau = [112, 110, 112];
  txt('01.01.2027', L0 + 2, 66, 33, 600, grau, 1, 'left', .02); txt('00:00 Uhr', R0 - 2, 66, 33, 600, grau, 1, 'right', .02);
  const p1 = 100 * BR / breite('2027', 100, 800, -.035) * 1.012, p2 = 100 * BR / breite('Rechnung an dich', 100, 700, -.02); txt('2027', M - p1 * .017, 322, p1, 800, TINTE, 1, 'center', -.035); txt('Rechnung an dich', M, 322 + 36 + p2 * .727, p2, 700, TINTE, 1, 'center', -.02);
  const strich = (y, c = [150, 146, 142]) => {g.strokeStyle = rgb(c); g.lineWidth = 3; g.setLineDash([13, 9.05]); g.beginPath(); g.moveTo(L0, y); g.lineTo(R0, y); g.stroke(); g.setLineDash([]);}; strich(KOPF - 3);
  ['Apotheke', 'Fahren', 'Briefkasten'].forEach((s, i) => {const y = UP[i], x = PX + PB / 2; if (ohne && !i) {g.fillStyle = rgb(ROT, .16); g.beginPath(); g.arc(x, y, PR - 2, 0, 7); g.fill();} else {g.fillStyle = rgb(ROT); g.beginPath(); g.arc(x, y, PR, 0, 7); g.fill(); txt(String(i + 1), x, y + PR * .426, PR * 1.2, 800, [255, 246, 240], 1, 'center', -.03);}
    txt(s, x + PR + 24, y + 28, 78, 700, TINTE, 1, 'left', -.025); txt('+ ? €', R0, y + 29, 80, 800, ROT, 1, 'right', -.02); if (i < 2) strich(y + 67);});
});
// ---------- Papierlage: Streifen vom Schlitz nach oben, gewölbt, oben zurückgerollt ----------
const DS = 4; function lage(t) { // je Streifen: u (Papier), y (Höhe über dem Schlitz), sc (Nähe), h (Helligkeit)
  const a = .21 + .30 * stoss(t, 3.1, 6.5, .04) + .02 * Math.sin(t * 2.3), roll = mix(.42, 1.2, ss(500, 872, VOR(t))) - .25 * stoss(t, 2.6, 5, .07), S = []; let y = 0, z = 0;
  for (let i = 0; i < 260; i++) {const d = i * DS, u = VOR(t - .032 * d / 800) - d + 7 * stoss(t, 4.2, 9, .1) * (d / 600) ** 2; const th = a * Math.cos(PI * d / 560) - roll * cl(1 - u / 250) ** 1.7, hell = Math.cos(th + .62) / Math.cos(.62); S.push([Math.max(u, 0), y, 1 + z / 1500, hell]); if (u <= 0) break; y -= DS * Math.cos(th); z += DS * Math.sin(th);}
  return S;
}
const ort = (S, u) => {for (let i = 1; i < S.length; i++) if (S[i][0] <= u) {const k = (S[i - 1][0] - u) / (S[i - 1][0] - S[i][0] || 1); return [mix(S[i - 1][1], S[i][1], k), mix(S[i - 1][2], S[i][2], k)];} return [0, 1];};
const Q = 1.5, FB = 960, FH = 920, FU = 30; let fl = null, fx;
function bonbild(t, S, ab) { // fertiges Papier auf eigener Fläche, Ursprung = Schlitzmitte
  if (!fl) {fl = document.createElement('canvas'); fl.width = FB * Q; fl.height = (FH + FU) * Q; fx = fl.getContext('2d');} const T = papier(ab ? 1 : 0); fx.setTransform(1, 0, 0, 1, 0, 0); fx.globalCompositeOperation = 'source-over'; fx.globalAlpha = 1; fx.clearRect(0, 0, fl.width, fl.height); fx.setTransform(Q, 0, 0, Q, FB / 2 * Q, FH * Q);
  for (let i = 1; i < S.length; i++) {const [u1, y1, s1] = S[i - 1], [u0, y0, s0] = S[i], s = (s0 + s1) / 2, du = Math.max(u1 - u0, .05); fx.drawImage(T, 0, u0 * 2, PB * 2, du * 2 + 1, -PB / 2 * s - 1.5, y0, PB * s + 3, y1 - y0 + .7);}
  fx.globalCompositeOperation = 'destination-in'; fx.fillStyle = '#000'; fx.beginPath(); S.forEach(([, y, s], i) => fx[i ? 'lineTo' : 'moveTo'](-PB / 2 * s, i ? y : 2)); fx.lineTo(-PB / 2 * S.at(-1)[2], S.at(-1)[1] - 9); for (let i = S.length - 1; i >= 0; i--) {if (i === S.length - 1) fx.lineTo(PB / 2 * S[i][2], S[i][1] - 9); fx.lineTo(PB / 2 * S[i][2], i ? S[i][1] : 2);} fx.closePath(); fx.fill(); // glatte Seitenkanten
  fx.globalCompositeOperation = 'source-atop'; const oben = S.at(-1)[1], n = 28; let q = fx.createLinearGradient(0, oben, 0, 0), w = fx.createLinearGradient(0, oben, 0, 0);
  for (let i = 0; i <= n; i++) {const y = oben * (1 - i / n); let j = S.findIndex(s => s[1] <= y); if (j < 0) j = S.length - 1; const h = S[j][3]; q.addColorStop(i / n, `rgba(30,20,34,${cl((1 - h) * .62, 0, .6).toFixed(3)})`); w.addColorStop(i / n, `rgba(255,255,255,${cl((h - 1) * .8, 0, .17).toFixed(3)})`);}
  fx.fillStyle = q; fx.fillRect(-FB / 2, oben - 4, FB, -oben + 4); fx.fillStyle = w; fx.fillRect(-FB / 2, oben - 4, FB, -oben + 4);
  if (!ab) {q = fx.createLinearGradient(0, -46, 0, 0); q.addColorStop(0, 'rgba(18,12,22,0)'); q.addColorStop(.6, 'rgba(18,12,22,.11)'); q.addColorStop(1, 'rgba(14,9,18,.52)'); fx.fillStyle = q; fx.fillRect(-FB / 2, -46, FB, 46 + FU);}
  else {fx.globalCompositeOperation = 'destination-out'; fx.fillStyle = '#000'; fx.beginPath(); fx.moveTo(-FB / 2, FU); for (let x = -490; x <= 490; x += 14) {fx.lineTo(x, 0); fx.lineTo(x + 7, -9);} fx.lineTo(FB / 2, FU); fx.fill();}
}
// ---------- Drucker: Rückleiste, Schlitz, Abrisskante, Front ----------
const DB = 1400; const hinten = () => bild('dr_h', DB, 120, () => {
  let q = g.createLinearGradient(0, 30, 0, 110); q.addColorStop(0, rgb([92, 98, 114])); q.addColorStop(.07, rgb([58, 64, 79])); q.addColorStop(.5, rgb([33, 38, 50])); q.addColorStop(1, rgb([9, 11, 16])); g.fillStyle = q; g.fillRect(0, 30, DB, 90); q = g.createLinearGradient(0, 0, DB, 0); q.addColorStop(0, 'rgba(0,0,0,.55)'); q.addColorStop(.32, 'rgba(255,255,255,.10)'); q.addColorStop(.5, 'rgba(255,255,255,.16)'); q.addColorStop(.68, 'rgba(255,255,255,.08)'); q.addColorStop(1, 'rgba(0,0,0,.55)'); g.fillStyle = q; g.fillRect(0, 30, DB, 90); g.fillStyle = 'rgba(232,238,250,.5)'; g.fillRect(0, 30, DB, 1.6);});
const vorn = () => bild('dr_v', DB, 700, () => { // Ursprung y 20 = Papierlinie
  let q = g.createLinearGradient(0, 11, 0, 60); [[0, 236, 240, 248], [.17, 176, 184, 202], [.19, 84, 91, 108], [.27, 96, 104, 122], [.40, 150, 154, 166], [.47, 170, 174, 186], [.56, 112, 120, 138], [.8, 62, 69, 86], [1, 34, 39, 52]].forEach(([p, ...c]) => q.addColorStop(p, rgb(c))); g.fillStyle = q; g.beginPath(); g.moveTo(0, 60); for (let x = 0; x <= DB; x += 14) {g.lineTo(x, 20); g.lineTo(x + 7, 11);} g.lineTo(DB, 60); g.closePath(); g.fill();
  g.strokeStyle = 'rgba(20,24,34,.55)'; g.lineWidth = 1.5; for (let x = 0; x <= DB; x += 14) {g.beginPath(); g.moveTo(x, 20); g.lineTo(x, 30); g.stroke();} for (let i = 0; i < 34; i++) {g.fillStyle = zuf(i, 7) > .5 ? 'rgba(255,255,255,.045)' : 'rgba(0,0,0,.06)'; g.fillRect(0, 30 + i * .85, DB, .8);}
  q = g.createLinearGradient(0, 60, 0, 700); q.addColorStop(0, rgb([44, 49, 62])); q.addColorStop(.05, rgb([31, 35, 46])); q.addColorStop(.2, rgb([20, 23, 32])); q.addColorStop(1, rgb([9, 11, 16])); g.fillStyle = q; g.fillRect(0, 60, DB, 640); g.fillStyle = 'rgba(0,0,0,.6)'; g.fillRect(0, 57.5, DB, 3); g.fillStyle = 'rgba(210,220,240,.20)'; g.fillRect(0, 60.5, DB, 1.6);
  q = g.createLinearGradient(0, 0, DB, 0); q.addColorStop(0, 'rgba(0,0,0,.6)'); q.addColorStop(.3, 'rgba(0,0,0,.08)'); q.addColorStop(.5, 'rgba(0,0,0,0)'); q.addColorStop(.7, 'rgba(0,0,0,.08)'); q.addColorStop(1, 'rgba(0,0,0,.6)'); g.globalCompositeOperation = 'source-atop'; g.fillStyle = q; g.fillRect(0, 0, DB, 700);
  g.globalCompositeOperation = 'source-over';});
const schein = () => bild('dr_s', 1000, 120, () => {for (let i = 0; i < 60; i++) {const a = .34 * (1 - i / 60) ** 2, q = g.createLinearGradient(40, 0, 960, 0); q.addColorStop(0, 'rgba(255,248,236,0)'); q.addColorStop(.09, `rgba(255,248,236,${a})`); q.addColorStop(.91, `rgba(255,248,236,${a})`); q.addColorStop(1, 'rgba(255,248,236,0)'); g.fillStyle = q; g.fillRect(0, i * 2, 1000, 2);}});
const wandschatten = () => bild('dr_w', 500, 500, () => {g.filter = 'blur(26px)'; g.fillStyle = 'rgba(0,0,0,1)'; rr(70, 70, 360, 360, 8); g.fill(); g.filter = 'none';});
const glueh = () => bild('dr_g', 1000, 60, () => {for (let i = 0; i < 60; i++) {const a = (i / 59) ** 3, q = g.createLinearGradient(0, 0, 1000, 0); q.addColorStop(0, 'rgba(255,70,50,0)'); q.addColorStop(.1, `rgba(255,70,50,${a})`); q.addColorStop(.9, `rgba(255,70,50,${a})`); q.addColorStop(1, 'rgba(255,70,50,0)'); g.fillStyle = q; g.fillRect(0, i, 1000, 1);}});
// ---------- Scheibe mit zwei Schichten (vorn rot „1“, hinten Tablette), dreht sich um die Hochachse ----------
function wende(x, y, r, phi) {
  const c = Math.cos(phi), s = Math.sin(phi), d = r * .28 * s, ac = Math.max(Math.abs(c), .004), rote = {f: 'rot', inhalt: '1', glatt: true}, apo = {f: 'creme', inhalt: 'apo', glatt: true}; if (phi <= 0) return muenze(x, y, r, rote); if (phi >= PI) return muenze(x, y, r, apo);
  const band = (x0, x1, [h, m, k]) => {const q = g.createLinearGradient(0, -r, 0, r); q.addColorStop(0, rgb(h)); q.addColorStop(.4, rgb(m)); q.addColorStop(1, rgb(k)); g.fillStyle = q; for (const X of [x0, x1]) {g.beginPath(); g.ellipse(X, 0, r * ac, r, 0, 0, 7); g.fill();} g.fillRect(Math.min(x0, x1), -r, Math.abs(x1 - x0), 2 * r);}, R = [[255, 120, 122], [196, 24, 38], [110, 8, 20]], C = [[250, 246, 238], [214, 206, 190], [140, 128, 106]];
  g.save(); g.translate(x, y); const v = -d / 2, h = d / 2; if (c > 0) {band(h, 0, C); band(0, v, R);} else {band(v, 0, R); band(0, h, C);} g.restore(); um(x + (c > 0 ? v : h), y, ac, () => muenze(0, 0, r, c > 0 ? rote : apo), 0, 1);
}
// ---------- Abriss: dreht um die linke untere Ecke, kommt nach vorn, fliegt nach links unten weg ----------
const wurf = t => {const z = G(t, RISS - .11, RISS, 'power1.in'), a = G(t, RISS, RISS + .1, 'power2.out'), b = G(t, RISS + .05, RISS + .47, 'power2.in'); return {x: -420 - 1420 * b, y: 44 * a + 230 * b, w: (-.35 * z - 2.75 * a - 12 * b) * PI / 180, s: 1 + .035 * a, a, b};};
// ---------- Bühne ----------
const punkt = t => {const S = lage(Math.min(t, RISS)), [y, s] = ort(S, UP[0]), k = kam(t), q = wurf(t), px = PX * s + 420, c = Math.cos(q.w), n = Math.sin(q.w); return [540 + k * (q.x + q.s * (px * c - y * n)), SY + 9 * stoss(t, 4.6, 9) + k * (q.y + q.s * (px * n + y * c)), PR * s * k * q.s];}; 
export function male(t) {
  const k = kam(t), ab = t >= RISS, kick = 9 * stoss(t, 4.6, 9), sink = 720 * G(t, 3.33, 3.76, 'power2.in') + 720 * (1 - G(t, -1.4, -.85, 'power3.out')), u = t - RISS;
  const wu = wurf(t), los = wu.a, fort = wu.b;
  g.save(); g.translate(540, SY + kick); g.scale(k, k);
  const S = lage(Math.min(t, RISS)), oben = S.at(-1)[1], da = S[0][0] > 0 && fort < 1;
  const dunkel = 1 - .75 * ss(150, 560, sink); if (sink < 715) mit(1, () => g.drawImage(hinten(), -DB / 2, -88 + sink, DB, 120));
  const bon = () => {bonbild(t, S, ab); g.save(); g.translate(wu.x, wu.y); g.rotate(wu.w); g.scale(wu.s, wu.s); g.translate(420, 0);
    g.globalAlpha = .55; g.drawImage(wandschatten(), -420 - 105 + 26, oben - .194 * -oben + 34, 840 * 500 / 360 - 40, -oben * 500 / 360); g.globalAlpha = 1; g.drawImage(fl, -FB / 2, -FH, FB, FH + FU);
    if (!ab) {const gl = HIT.reduce((s, h) => s + ss(h - .03, h + .02, t) * (1 - ss(h + .08, h + .42, t)), 0) * .55 + .30 * (1 - ss(.3, .46, t)); mit(gl, () => g.drawImage(glueh(), -440, -46, 880, 52));} g.restore();};
  if (da && !ab) bon();
  if (sink < 715) {mit(1, () => g.drawImage(vorn(), -DB / 2, -20 + sink, DB, 700)); if (dunkel < 1) {g.fillStyle = rgb(BG, 1 - dunkel); g.fillRect(-DB / 2, -58 + sink, DB, 740);} const nah = da ? 1 - G(t, RISS, RISS + .25, 'none') : 0; mit(nah * cl(S[0][0] / 200), () => g.drawImage(schein(), -500, 2 + sink, 1000, 120));}
  if (u > 0 && u < .5) for (let i = 0; i < 16; i++) {const x = 400 - 820 * zuf(i, 11), t0 = .07 * (1 - (x + 420) / 840), v = u - t0; if (v <= 0) continue; const px = x + (zuf(i, 12) - .62) * 420 * v, py = -8 - (150 + 330 * zuf(i, 13)) * v + 1500 * v * v, s = (4 + 7 * zuf(i, 14)) * (1 - ss(.24, .42, v)); if (py > 60 || s < .2) continue; g.save(); g.translate(px, py); g.rotate(v * (9 + 14 * zuf(i, 15))); g.fillStyle = rgb(mixc([250, 247, 240], [170, 165, 160], zuf(i, 16))); g.beginPath(); g.moveTo(-s, -s * .5); g.lineTo(s * .8, -s * .7); g.lineTo(s * .4, s * .7); g.closePath(); g.fill(); g.restore();}
  if (da && ab) bon();
  g.restore();
  // Punkt 1 → Tablette
  const vorab = ss(3.06, 3.22, t); if (vorab > 0) {let [x, y, r] = punkt(Math.min(t, RISS + .17));
    if (!ab) {mit(vorab, () => muenze(x, y, r + .6, {f: 'rot', inhalt: '1', glatt: true}));}
    else {const e = G(t, RISS + .06, 3.92, 'power2.inOut'), lupf = G(t, RISS, RISS + .14, 'power2.out'), r1 = mix(r * (1 + .22 * lupf) + .6, 180, G(t, RISS + .08, 3.92, 'power2.inOut')), x1 = mix(x, 540, e), y1 = mix(y, 940, e) - 46 * Math.sin(PI * e) * (1 - e * .4) - 10 * nach(t - 3.92, 2.6, 7);
      schatten(x1 + 10 * lupf, y1 + r1 * .16 + 10 * lupf, r1 * 2.7, r1 * 2.7, .5 * lupf * (1 - ss(3.45, 3.7, t))); schatten(540, 1142, 330, 60, .5 * ss(3.62, 3.92, t)); wende(x1, y1, t >= 3.92 ? 180 : r1, PI * G(t, 3.40, 3.84, 'power1.inOut'));}
  }
}
export const licht = t => [620, 930, .95 + .13 * HIT.reduce((s, h) => s + ss(h - .03, h + .03, t) * (1 - ss(h + .05, h + .6, t)), 0), .15, .03, .045, 1];
