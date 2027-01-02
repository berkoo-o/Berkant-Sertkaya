// Anfang und Schleifenende „Sperrbildschirm“: Neujahrsnacht, drei Abbuchungen klappen als Mitteilungen auf das Glas, das rote Zeichen der ersten wird zur Tablette
import {g, W, H, WARM, RED, BG, rgb, mixc, cl, mix, ss, K, G, nach, zuf, ease, bild, rr, txt, breite, um, mit, glut, schatten, muenze} from './werk.js';
const PI = Math.PI, GR = PI / 180, KW = 912, KX = 84, VX = 540, VY = 948, D = 1800, Q = 1.3, P = 6, ECKE = 50, LUECKE = 20, KL = 184;
const R = [.2727, 1.3636, 2.4545], BETRAG = ['−2,50 €', '−3,80 €', '−0,20 €'], HS = [1.3, 1.12, .95], HH = HS.map(s => 330 * s);
const TINTE = [20, 26, 38], GRAU = [88, 100, 124], ROT = [212, 22, 36];

// ---------- Nacht mit unscharfem Feuerwerk ----------
const FARBEN = {blau: [88, 138, 226], eis: [170, 200, 244], rot: [226, 48, 62], nacht: [52, 78, 150]};
const punktbild = f => bild('bokeh' + f, 200, 200, () => {const q = g.createRadialGradient(100, 100, 0, 100, 100, 98), c = FARBEN[f]; q.addColorStop(0, rgb(mixc(c, [255, 255, 255], .2), .74)); q.addColorStop(.35, rgb(c, .60)); q.addColorStop(.62, rgb(c, .38)); q.addColorStop(.84, rgb(c, .10)); q.addColorStop(1, rgb(c, 0)); g.fillStyle = q; g.fillRect(0, 0, 200, 200);});
// eine Rakete, weich unscharf vorgezeichnet: gebogene Funkenspuren mit hellen Spitzen in drei Kränzen
const rakete = (s, f1, f2, n, blur) => bild('rakete' + s, 960, 960, () => {g.filter = `blur(${blur}px)`; g.lineCap = 'round'; for (const [ring, m] of [[1, n * 1.5 | 0], [.74, n * 1.2 | 0], [.46, n * .8 | 0]]) for (let i = 0; i < m; i++) {const ph = (i + 1.5 * zuf(i, s + ring * 7)) / m * 2 * PI, rr0 = 410 * ring * (.66 + .36 * zuf(i, s + 3 + ring) ** .6), c = FARBEN[zuf(i, s + 5 + ring) < .72 ? f1 : f2], ex = 480 + Math.cos(ph) * rr0, ey = 470 + Math.sin(ph) * rr0 + 46 * ring, ax = 480 + Math.cos(ph) * rr0 * .3, ay = 470 + Math.sin(ph) * rr0 * .3, mx = 480 + Math.cos(ph) * rr0 * .7, my = 470 + Math.sin(ph) * rr0 * .7 - 4, q = g.createLinearGradient(ax, ay, ex, ey); q.addColorStop(0, rgb(c, 0)); q.addColorStop(.45, rgb(c, .42)); q.addColorStop(.85, rgb(mixc(c, [255, 255, 255], .25), .9)); q.addColorStop(1, rgb(c, .2)); g.strokeStyle = q; g.lineWidth = 4 + 9 * zuf(i, s + 8) ** 2; g.beginPath(); g.moveTo(ax, ay); g.quadraticCurveTo(mx, my, ex, ey); g.stroke(); g.fillStyle = rgb(mixc(c, [255, 255, 255], .45), .95); g.beginPath(); g.arc(ex, ey, 3 + 12 * zuf(i, s + 6) ** 2, 0, 7); g.fill();} g.filter = 'none';});
const HIMMEL = [[846, 640, 560, 'blau', 'eis', 34, 11, .74, 0], [196, 1246, 480, 'blau', 'nacht', 30, 12, .8, .35], [930, 1262, 380, 'rot', 'rot', 26, 12, .9, .2], [150, 640, 300, 'nacht', 'rot', 20, 13, .7, .5]];
function nacht(t, a) {
  if (a <= .004) return; g.save(); g.translate(.35 * 11 * brumm(t), 0); const puls = stoss(t, 4.5);
  HIMMEL.forEach(([x, y, d, f1, f2, n, bl, al, v], s) => {const w = 1 - .42 * Math.exp(-(t + 1 + v) * .5) + .018 * puls, q = d * 2 * w * .62; g.globalAlpha = a; glut(x, y + 9 * t, d * .8, .16, FARBEN[f1]); g.globalAlpha = a * al * (.86 + .14 * puls); g.drawImage(rakete(s, f1, f2, n, bl), x - q / 2, y - q / 2 + 9 * t, q, q);});
  for (let i = 0; i < 26; i++) {const nah = zuf(i, 25) ** 2, X = -40 + 1160 * zuf(i, 21) + 16 * (t - 1.5) * (zuf(i, 22) - .5) * (1 + 2 * nah), Y = 590 + 770 * zuf(i, 23) + (4 + 12 * nah) * t, r = 12 + 74 * nah, zone = 1 - .8 * Math.max(1 - ss(560, 660, Y), ss(1320, 1410, Y)); g.globalAlpha = a * zone * mix(.34, .11, nah); g.drawImage(punktbild(['blau', 'nacht', 'eis', 'rot', 'blau'][i % 5]), X - r, Y - r, 2 * r, 2 * r);}
  // Kopf- und Fußzone ruhig halten, dazu ein schmaler Lichtstreif auf dem Displayglas
  g.globalAlpha = 1; for (const [y0, y1] of [[640, 500], [1310, 1420]]) {const q = g.createLinearGradient(0, y0, 0, y1); q.addColorStop(0, rgb([13, 18, 28], 0)); q.addColorStop(1, rgb([13, 18, 28], .72 * a)); g.fillStyle = q; g.fillRect(-20, y0 > y1 ? 0 : y0, W + 40, y0 > y1 ? y0 : H - y0);}
  const X = -420 + 90 * t, q = g.createLinearGradient(X, 0, X + 1180, 680); q.addColorStop(0, 'rgba(205,222,255,0)'); q.addColorStop(.30, `rgba(205,222,255,${.045 * a})`); q.addColorStop(.44, `rgba(205,222,255,${.07 * a})`); q.addColorStop(.445, `rgba(205,222,255,${.018 * a})`); q.addColorStop(.7, 'rgba(205,222,255,0)'); g.fillStyle = q; g.fillRect(-20, 0, W + 40, H); g.restore();
}

// ---------- rotes App-Zeichen mit Minus; kreuz 0 → 1: das Minus wird zum Apothekenkreuz ----------
const knopf = () => bild('knopf', 400, 400, () => {let q = g.createLinearGradient(90, 10, 300, 395); q.addColorStop(0, rgb([255, 92, 98])); q.addColorStop(.45, rgb([230, 32, 46])); q.addColorStop(1, rgb([168, 12, 28])); g.fillStyle = q; g.beginPath(); g.arc(200, 200, 196, 0, 7); g.fill(); q = g.createLinearGradient(0, 4, 0, 396); q.addColorStop(0, 'rgba(255,255,255,.75)'); q.addColorStop(.3, 'rgba(255,255,255,.08)'); q.addColorStop(.8, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(70,0,8,.5)'); g.strokeStyle = q; g.lineWidth = 7; g.beginPath(); g.arc(200, 200, 192, 0, 7); g.stroke();});
function marke(x, y, r, kreuz = 0, hell = 0) {
  g.drawImage(knopf(), x - r, y - r, 2 * r, 2 * r); if (hell > 0) {g.save(); g.beginPath(); g.arc(x, y, r * 1.01 * hell, 0, 7); g.clip(); muenze(x, y, r, {f: 'creme', inhalt: ''}); g.restore();}
  const e = r * 1.02 / 64, l = mix(r * .54, 24 * e, kreuz), d = mix(r * .115, 8 * e, kreuz), hoch = mix(d, 24 * e, kreuz), ec = mix(d, 0, kreuz), c = mixc([255, 255, 255], [150, 136, 110], ss(.05, .5, hell));
  for (const [o, col, a] of [[3 * r / 260, [0, 0, 0], .22], [0, c, 1]]) {g.fillStyle = rgb(col, a); g.beginPath(); g.roundRect(x - l + o, y - d + o, 2 * l, 2 * d, ec); if (kreuz > 0) {g.roundRect(x - d + o, y - hoch + o, 2 * d, hoch - d, [ec, ec, 0, 0]); g.roundRect(x - d + o, y + d + o, 2 * d, hoch - d, [0, 0, ec, ec]);} g.fill();}
}

// ---------- Karte: k 0 = groß und neu, 1 = kompakt ----------
function koerper(h) {rr(0, 0, KW, h, ECKE); g.save(); g.clip(); let q = g.createLinearGradient(0, 0, KW * .35, h); q.addColorStop(0, 'rgb(250,252,255)'); q.addColorStop(.5, 'rgb(233,239,249)'); q.addColorStop(1, 'rgb(212,221,238)'); g.fillStyle = q; g.fillRect(0, 0, KW, h);
  glut(KW * .93, h * 1.02, 330, .20, [232, 70, 84]); glut(KW * .30, h * 1.15, 380, .20, [84, 130, 222]); glut(KW * .74, -30, 300, .55, [255, 255, 255]);
  q = g.createLinearGradient(0, h - 34, 0, h); q.addColorStop(0, 'rgba(70,92,140,0)'); q.addColorStop(1, 'rgba(70,92,140,.20)'); g.fillStyle = q; g.fillRect(0, h - 34, KW, 34); g.restore();
  q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.4, 'rgba(255,255,255,.55)'); q.addColorStop(1, 'rgba(255,255,255,.85)'); g.strokeStyle = q; g.lineWidth = 3; rr(1.5, 1.5, KW - 3, h - 3, ECKE - 1.5); g.stroke();}
const ico = (i, k) => {const s = HS[i]; return [mix(94 * s, 92, k), mix(90 * s, 92, k), mix(50 * s, 50, k)];};
function karte(i, h, k, mitZeichen = true) {
  const s = HS[i]; koerper(h); if (mitZeichen) {const [x, y, r] = ico(i, k); schatten(x, y + r * .22, r * 2.5, r * 2.5, .28); marke(x, y, r);}
  const a = 1 - ss(0, .35, k); txt('2027', 170 * s, 79 * s, 43 * s, 800, TINTE, a, 'left', -.01); txt('jetzt', KW - 48 * s, 79 * s, 36 * s, 600, GRAU, a, 'right');
  // „Abbuchung 1 von 3“ bricht kompakt in zwei Zeilen, der Betrag rückt erst nach rechts, dann hoch
  const kt = ss(0, .6, k), kx = ss(0, .95, k), kp = ss(0, .7, k), ky = k ** 1.5, px = mix(38 * s, 39, kt), xa = mix(170 * s, 166, kt), ba = mix(126 * s, 82, kt);
  txt('Abbuchung', xa, ba, px, 600, mixc(GRAU, TINTE, kt), 1, 'left'); if (k < .25) txt(`${i + 1} von 3`, xa + breite('Abbuchung ', px, 600, 0), ba, px, 600, GRAU, 1 - ss(0, .2, k), 'left'); txt(`${i + 1} von 3`, 166, 132, 39, 600, GRAU, ss(.78, 1, k), 'left');
  const pb = mix(164 * s, 112, kp), wb = breite(BETRAG[i], pb, 800, -.025); txt(BETRAG[i], mix(43 * s, 796 - wb, kx), Math.min(mix(276 * s, 133, ky), h - .19 * pb - 14), pb, 800, ROT, 1, 'left', -.025);
}
const kbild = (i, k, z = true) => bild(`karte${i}|${k}|${z}`, Math.ceil((KW + 2 * P) * Q), Math.ceil(((k ? KL : HH[i]) + 2 * P) * Q), () => {g.scale(Q, Q); g.translate(P, P); karte(i, k ? KL : HH[i], k, z);});
const rand = h => bild('rand' + h, Math.ceil((KW + 2 * P) * Q), Math.ceil((h + 2 * P) * Q), () => {g.scale(Q, Q); g.translate(P, P); const q = g.createLinearGradient(0, 0, KW, 0); q.addColorStop(0, 'rgb(150,166,196)'); q.addColorStop(.3, 'rgb(244,248,255)'); q.addColorStop(.7, 'rgb(186,200,226)'); q.addColorStop(1, 'rgb(130,146,178)'); g.fillStyle = q; rr(0, 0, KW, h, ECKE); g.fill();});
const wurf = () => bild('wurf', KW + 240, 560, () => {g.filter = 'blur(38px)'; g.fillStyle = '#000'; rr(120, 120, KW, 320, ECKE); g.fill(); g.filter = 'none';});
const scheinbild = () => bild('schein', KW + 360, 760, () => {g.filter = 'blur(58px)'; g.fillStyle = rgb([236, 34, 50]); rr(180, 180, KW, 400, ECKE); g.fill(); g.filter = 'none';});
const scheinK = (y, h, a) => {if (a <= .004) return; g.save(); g.globalAlpha *= a; g.drawImage(scheinbild(), KX - 180, y - 180, KW + 360, h + 360); g.restore();};
const schattenK = (y, h, a, tief = 26) => {if (a <= .004) return; g.save(); g.globalAlpha *= a; g.drawImage(wurf(), KX - 120, y - 120 * Math.min(1, h / 200) + tief, KW + 240, h + 240 * Math.min(1, h / 200)); g.restore();};

// ---------- Kamera und Brummen ----------
const brumm = t => R.reduce((s, r) => {const u = t - r; if (u <= 0 || u > .5) return s; return s + Math.sin(2 * PI * 13.5 * u) * Math.exp(-7.5 * u);}, 0);
/** 0 → 1 bei jedem Aufschlag, klingt mit f ab */
const stoss = (t, f) => cl(R.reduce((s, r) => s + (t > r - .03 ? ss(-.03, .03, t - r) * Math.exp(-f * Math.max(0, t - r)) : 0), 0));
const cam = t => ({Z: K(t, [[-.4, 1], [3.15, 1.028, 'none'], [3.85, 1, 'power2.inOut']]) - .010 * R.reduce((s, r) => s + nach(t - r, 2.2, 8), 0), sx: 11 * brumm(t), sy: 0});
/** Karte in Perspektive: um die Oberkante gekippt (th > 0 Unterkante kommt auf uns zu), zeilenweise auf das Pixelraster */
function klappe(img, h, yT, th, hub, C, hinten = 0) {
  const c = Math.cos(th), s = Math.sin(th), z0 = hub - hinten * c, y0 = yT + hinten * s, pr = v => VY + C.sy + (y0 + v * c - VY) * C.Z * D / (D - z0 - v * s), inv = Y => {const q = (Y - VY - C.sy) / D / C.Z; return (q * (D - z0) + VY - y0) / (c + q * s);};
  const Ya = Math.floor(pr(-P)), Yb = Math.ceil(pr(h + P)), st = 2; g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  for (let Y = Ya; Y < Yb; Y += st) {const v1 = inv(Y), v2 = inv(Y + st), vm = (v1 + v2) / 2, S = C.Z * D / (D - z0 - vm * s), sy = (v1 + P) * Q, sh = (v2 - v1) * Q; if (sh <= 0 || sy + sh < 0 || sy > img.height) continue; g.drawImage(img, 0, sy, img.width, sh, VX + C.sx - (KW / 2 + P) * S, Y, (KW + 2 * P) * S, st);}
  g.restore();
}
const unten = (h, yT, th, hub) => VY + (yT + h * Math.cos(th) - VY) * D / (D - hub - h * Math.sin(th)); // Unterkante im Bild, ohne Kamera

// ---------- Ablauf ----------
const T1 = VY - HH[0] / 2, T2 = VY - (HH[1] + LUECKE + KL) / 2, T3 = VY - (HH[2] + 2 * (LUECKE + KL)) / 2, FL = .36;
function anflug(i, t) { // [Winkel, Hub, Oberkante]
  if (i === 0) {const u = t / R[0]; let e = .35 * u + .65 * Math.max(0, u) ** 2.5; if (t < 0) {const q = cl(1 + t / AUF), a = 1 - 79.5 / 29; e = (2 * q ** 3 - 3 * q * q + 1) * a + (q ** 3 - 2 * q * q + q) * 1.5 + (q ** 3 - q * q) * .35 / R[0] * AUF;} /* am Filmende klappt sie aus der Kante auf und läuft mit gleichem Tempo in Bild 0 */ return [29 * (1 - e) * GR, 50 * (1 - e), T1 - 26 * (1 - e)];}
  const u = cl((t - R[i] + FL) / FL), e = u ** 1.9; return [75 * (1 - e) * GR, (i === 1 ? 80 : 0) * (1 - e), [0, T2, T3][i] - (i === 1 ? 34 : 0) * (1 - e)];
}
const smax = (a, b, k = 14) => {const h = cl(.5 + .5 * (a - b) / k); return mix(b, a, h) + k * h * (1 - h);};
const WEG = [3.13, 3.04, 2.95], DW = .36, AUF = .76;
const kante = y => 90 + Math.atan((VY - y) / D) / GR; // bei diesem Winkel sieht man die weggeklappte Karte genau von der Kante

export function male(t) {
  const da = (1 - ss(3.16, 3.72, t)) * ss(-1.25, -.35, t), ein0 = ss(-AUF, -AUF + .3, t); nacht(t, da); const C = cam(t);
  g.save(); g.translate(VX + C.sx, VY + C.sy); g.scale(C.Z, C.Z); g.translate(-VX, -VY);
  // Lage der liegenden Karten: die neue drückt die Oberkante, die Unterkante gleitet mit
  const st2 = R[1] - FL, st3 = R[2] - FL, sl = (r, A, v = 0) => A * nach(t - r - v, 2.9, 9), P1 = [], P2 = [];
  let y1 = T1, b1 = T1 + HH[0], y2 = T2, b2 = T2 + HH[1];
  if (t > st2) {const [th, hb, yT] = anflug(1, t), z1 = T2 + HH[1] + LUECKE, e = G(t, st2 + .05, R[1], 'power1.inOut'); y1 = t < R[1] ? Math.min(z1, smax(T1, unten(HH[1], yT, th, hb) + LUECKE)) : z1; b1 = Math.max(mix(T1 + HH[0], z1 + KL, e), y1 + KL);}
  if (t > st3) {const [th, hb, yT] = anflug(2, t), z2 = T3 + HH[2] + LUECKE, z1 = z2 + KL + LUECKE, e = G(t, st3 + .05, R[2], 'power1.inOut'); y2 = t < R[2] ? Math.min(z2, smax(T2, unten(HH[2], yT, th, hb) + LUECKE)) : z2; b2 = Math.max(mix(T2 + HH[1], z2 + KL, e), y2 + KL); y1 = b2 + LUECKE; b1 = y1 + KL;}
  const o1 = sl(R[1], 26) + sl(R[2], 24, .03), o2 = sl(R[2], 24), o0 = 0;
  const liegt = (i, y, b, o) => {const h = b - y, k = cl((HH[i] - h) / (HH[i] - KL)); um(KX + KW / 2, y + o + h / 2, 1 - .016 * nach(t - R[i], 3, 9), () => {g.translate(-KW / 2, -h / 2); karte(i, h, k, true);});};
  const glanzK = (i, y, h) => {const p = (t - R[i] - .06) / .62; if (p <= 0 || p >= 1) return; g.save(); rr(KX, y, KW, h, ECKE); g.clip(); const X = KX + mix(-300, KW + 200, ease('power1.inOut')(p)), q = g.createLinearGradient(X, y, X + 220, y + 70); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(.5, 'rgba(255,255,255,.55)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(KX, y, KW, h); g.restore();};
  const Y = [y1 + o1, y2 + o2, T3], B = [b1 + o1, b2 + o2, T3 + HH[2]], letzte = t > R[2] - FL ? 2 : t > R[1] - FL ? 1 : 0;
  for (let i = 0; i <= letzte; i++) {const vor = i === 0 && t < R[0] ? .30 + .4 * cl(t / R[0]) ** 2 : 0, u = t - R[i]; scheinK(t < R[i] ? T1 + 10 : Y[i], t < R[i] ? HH[i] - 10 : B[i] - Y[i], Math.max(vor, u > -.02 ? .78 * ss(-.02, .02, u) * Math.exp(-3.6 * Math.max(u, 0)) : 0) * (i && u < 0 ? 0 : 1) * ein0);}
  for (let i = 0; i <= letzte; i++) schattenLage(i);
  function schattenLage(i) {if (t < R[i]) {const [th, hb, yT] = anflug(i, t), s = Math.sin(th); schattenK(yT + 10, HH[i] * Math.cos(th), .62 * (1 - .55 * s) * (i ? ss(R[i] - FL, R[i] - FL + .12, t) : ein0), 26 + 120 * s);} else schattenK(Y[i], B[i] - Y[i], .62 * (1 - ss(WEG[i], WEG[i] + .24, t)));}
  for (let i = 0; i <= letzte; i++) {
    if (t < R[i]) {const [th, hb, yT] = anflug(i, t), ein = i ? ss(R[i] - FL, R[i] - FL + .07, t) : ss(-AUF, -AUF + .06, t); mit(ein, () => {klappe(rand(HH[i]), HH[i], yT, th, hb, C, 13); klappe(kbild(i, 0, i > 0 || t > -.05), HH[i], yT, th, hb, C);});}
    else if (t < WEG[i]) {if (i === 0 && t < st2 || i === 1 && t < st3 || i === 2) {liegt(i, Y[i], B[i], 0); glanzK(i, Y[i], B[i] - Y[i]);} else liegt(i, Y[i], B[i], 0);}
    else if (t < WEG[i] + DW) {const u = (t - WEG[i]) / DW, e = u * u, h = B[i] - Y[i]; mit(1 - ss(.92, 1, u), () => {const w = -kante(Y[i]) * e * GR; klappe(rand(Math.round(h)), h, Y[i], w, 0, C, 13); klappe(kbild(i, i < 2 ? 1 : 0, i > 0), h, Y[i], w, 0, C);});}
  }
  g.restore();
  // rotes Zeichen der ersten Karte → Tablette
  if (t >= WEG[0]) {
    const [ix, iy] = ico(0, 1), kw = kante(y1) * GR * cl((t - WEG[0]) / DW) ** 2, kS = C.Z * D / (D + iy * Math.sin(kw)), sX = VX + C.sx + (KX + ix - VX) * kS, sY = VY + (y1 + iy * Math.cos(kw) - VY) * kS, f = G(t, 3.27, 3.90, 'power2.inOut'), fx = G(t, 3.27, 3.90, 'power1.inOut'), l = t - 3.90, fe = l > 0 ? nach(l, 3, 15) * (1 - ss(.1, .2, l)) : 0, vor = nach((t - 3.18) / 1, 2.6, 9) * (1 - f) * .06;
    const x = mix(sX, 540, mix(f, fx, .5)), y = mix(sY, 940, f) - 90 * Math.sin(PI * f) - 10 * nach(t - 3.92, 2.6, 7), /* gleiche Federung wie apotheke() */ r = mix(50, 180, f) * (1 + .035 * fe + vor), kreuz = ss(.06, .40, f), hell = G(t, 3.53, 3.76, 'power2.inOut'), fertig = ss(3.77, 3.88, t);
    schatten(x, mix(y + r * 1.0, 1142, f), 330 * r / 180, mix(r * 1.2, 60, f), .5 * ss(.1, 1, f));
    if (fertig < 1) marke(x, y, r, kreuz, hell); if (fertig > 0) muenze(x, y, r, {f: 'creme', inhalt: 'apo', glatt: true, a: fertig});
  }
}

// ---------- Filmende: die sechs Themen schieben sich hinter das erste, sein Kreuz wird zum Minus, dahinter klappt die erste Mitteilung auf ----------
/** u = t − Filmlänge (−1,67 … 0), themen [[Zeichen, Farbe]], plaetze [[x, y]] wie in frage() */
export function ende(u, themen, plaetze) {
  male(u); if (u > -.05) return; const [ax, ay] = plaetze[0], lauf = [3, 1, 4, 2, 5], an = lauf.map((_, k) => -1.66 + .06 * k), DS = .40, stups = an.reduce((s, a) => s + nach(u - a - DS, 3.2, 11), 0);
  for (let k = 4; k >= 0; k--) {const i = lauf[k], v = cl((u - an[k]) / DS); if (v >= 1) continue; const e = ease('power2.in')(v), x = mix(plaetze[i][0], ax, e), y = mix(plaetze[i][1], ay, e); schatten(x, y + mix(114, 96, e), 190, 40, .4 * (1 - ss(.6, 1, v))); muenze(x, y, mix(104, 96, e), {f: themen[i][1], inhalt: themen[i][0]});}
  const [th, hb, yT] = anflug(0, u), [ix, iy, ir] = ico(0, 0), C = cam(u), pS = v => C.Z * D / (D - hb - v * Math.sin(th)), pY = v => VY + (yT + v * Math.cos(th) - VY) * pS(v), S0 = pS(iy);
  const f = G(u, -1.04, -.42, 'power2.inOut'), b = G(u, -.5, -.08, 'power1.inOut'), x = mix(ax, VX + (KX + ix - VX) * S0, f), y = mix(ay, pY(iy), f), q = mix(104 * (1 + .035 * stups), ir * S0, f), flach = mix(1, (pY(iy + ir) - pY(iy - ir)) / (2 * ir * S0), b), knopfA = ss(-1.06, -.92, u);
  schatten(x, mix(y + 114, y + q * .22, f), mix(190, q * 2.5, f), mix(40, q * 2.5 * flach, f), mix(.4, .28, f)); um(x, y, 1, () => {if (knopfA > 0) marke(0, 0, q, 1 - G(u, -.94, -.56, 'power2.inOut')); if (knopfA < 1) muenze(0, 0, q, {f: 'rot', inhalt: 'apo', a: 1 - knopfA});}, 0, flach);
}
export const licht = t => {const s = cl(R.reduce((q, r) => q + (t > r - .05 ? ss(-.05, .05, t - r) * Math.exp(-Math.max(0, t - r) * 2.1) : 0), t < R[0] ? .75 : 0)), k = ss(3.3, 3.9, t), a = [540, 930, .95, mix(.035, .150, s), mix(.055, .036, s), mix(.120, .062, s)], b = [500, 930, .95, .045, .07, .125]; return [...a.map((v, i) => mix(v, b[i], k)), 1];};

/** freigestelltes Motiv fürs Thumbnail: Handy in der Neujahrsnacht, davor die drei Mitteilungen */
export const motiv = (k = 2) => bild('motiv', 1040 * k, 1240 * k, () => {g.scale(k, k); const bw = 590, bh = 1170, bx = 520 - bw / 2, by = 24; let q = g.createLinearGradient(bx, by, bx + bw, by + bh); q.addColorStop(0, 'rgb(120,130,150)'); q.addColorStop(.25, 'rgb(46,52,66)'); q.addColorStop(.7, 'rgb(28,33,44)'); q.addColorStop(1, 'rgb(96,106,126)'); g.fillStyle = q; rr(bx, by, bw, bh, 96); g.fill(); g.fillStyle = 'rgb(6,8,13)'; rr(bx + 7, by + 7, bw - 14, bh - 14, 90); g.fill();
  g.save(); rr(bx + 20, by + 20, bw - 40, bh - 40, 78); g.clip(); q = g.createLinearGradient(0, by, 0, by + bh); q.addColorStop(0, 'rgb(22,32,58)'); q.addColorStop(.5, 'rgb(38,24,46)'); q.addColorStop(1, 'rgb(12,16,28)'); g.fillStyle = q; g.fillRect(bx, by, bw, bh); for (const [s, x, y, d, f1, f2, n, bl] of [[0, 700, 250, 430, 'blau', 'eis', 34, 11], [1, 330, 1100, 430, 'blau', 'nacht', 30, 12], [2, 720, 1110, 360, 'rot', 'rot', 26, 12]]) g.drawImage(rakete(s, f1, f2, n, bl), x - d / 2, y - d / 2, d, d); txt('Fr., 1. Januar', 520, 168, 38, 600, [226, 234, 250], 1, 'center'); txt('0:00', 520, 310, 158, 700, [255, 255, 255], 1, 'center', -.03); g.restore();
  g.fillStyle = '#000'; rr(520 - 62, by + 36, 124, 34, 17); g.fill(); let y = 372; for (const [i, kk] of [[2, 0], [1, 1], [0, 1]]) {const h = kk ? KL : HH[i]; g.save(); rr(bx, by, bw, bh, 96); g.clip(); g.translate(64 - KX, 0); schattenK(y, h, .75, 24); g.restore(); g.drawImage(kbild(i, kk), 64 - P, y - P, KW + 2 * P, h + 2 * P); y += h + LUECKE;}}).toDataURL('image/png');
