// Stiltest „Schweizer Plakat“: reine 2D-Typografie auf Canvas 2D, Bewegungsunschärfe über Teilzeiten (WebGL2 sammelt in linearem Licht), dazu Papierkorn.
// setT(t) zeichnet jedes Bild nur aus t. ?t=<s> Einzelbild, ?n=<Teilzeiten>, ?spiel läuft in Echtzeit.
const W = 1080, H = 1920, Q = new URLSearchParams(location.search), N = +(Q.get('n') || 14), SHUT = .0125;
const P = '#F2EDE2', K = '#100F0E', R = '#E01E2B', G = '#A9AFB4';

// ---------- eine Zeittabelle: alle Bewegungen hängen an diesen Wörtern ----------
// (Anfang der Wörter aus urlaub2027/voice/test_worte.json)
const Z = {klaut: .72, vier: 1.28, feiertage: 1.6, satz2: 2.85, erste: 2.92, mai: 3.28, dritte: 3.88, oktober: 4.16, und: 4.8, beide: 5.12, weih: 5.44, fallen: 6.24, jahr: 6.56, aufs: 7.92, wochen: 8.16, ende: 9.2};

// ---------- Feiertage, Wochentage gerechnet ----------
const MON = ['Januar', '', 'März', '', 'Mai', '', '', '', '', 'Oktober', '', 'Dezember'], WT = ['SO', 'MO', 'DI', 'MI', 'DO', 'FR', 'SA'];
const TAGE = [[1, 1], [26, 3], [29, 3], [1, 5], [6, 5], [17, 5], [3, 10], [25, 12], [26, 12]].map(([d, m], i) => {
  const w = new Date(Date.UTC(2027, m - 1, d)).getUTCDay(); return {i, d, m, mon: MON[m - 1], w, wt: WT[w], weg: w === 0 || w === 6};});
const WEG = TAGE.filter(f => f.weg), REST = TAGE.filter(f => !f.weg); if (WEG.length !== 4) throw new Error('Feiertage falsch');

// ---------- Kurven ----------
const cl = x => x < 0 ? 0 : x > 1 ? 1 : x, sg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, x) => a + (b - a) * x;
const outE = x => x >= 1 ? 1 : (1 - 2 ** (-9 * x)) / (1 - 2 ** -9), out3 = x => 1 - (1 - x) ** 3, in2 = x => x * x, in3 = x => x ** 3;
const io3 = x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, io5 = x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2;
const back = (x, s = 1.6) => 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2;                               // schießt einmal über
const fed = (t, t0, f = 5, d = 9) => t < t0 ? 0 : Math.min(1, (t - t0) / .018) * Math.exp(-d * (t - t0)) * Math.cos((t - t0) * f * 6.2832);  // Ausschwingen nach einem Schlag (startet bei 1)

// ---------- Zeichenfläche und Schrift ----------
const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d', {alpha: false}); const CAP = .727, BEAR = {};
const font = (g, w, tr) => {c.font = `${w} ${g}px IT`; c.letterSpacing = (tr * g).toFixed(3) + 'px';};
function lage(s, w, tr) {const k = s + w + tr; if (!BEAR[k]) {font(1000, w, tr); c.textAlign = 'left'; const m = c.measureText(s); BEAR[k] = {l: -m.actualBoundingBoxLeft / 1000, r: m.actualBoundingBoxRight / 1000};} return BEAR[k];}
const breite = (s, g, w = 800, tr = -.013) => (lage(s, w, tr).r - lage(s, w, tr).l) * g;
// y = Oberkante der Großbuchstaben, x = optische linke Kante
function tx(s, x, y, g, w, farbe, {tr = w === 800 ? -.013 : .006, rechts = false, strich = 0, dash = null} = {}) {
  const L = lage(s, w, tr); font(g, w, tr); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; const X = rechts ? x - L.r * g : x - L.l * g, Y = y + CAP * g;
  if (strich) {c.strokeStyle = farbe; c.lineWidth = strich; c.lineJoin = 'miter'; c.miterLimit = 3; if (dash) c.setLineDash(dash); c.strokeText(s, X, Y); if (dash) c.setLineDash([]);} else {c.fillStyle = farbe; c.fillText(s, X, Y);}
}
const box = (x, y, w, h, f) => {if (w > 0 && h > 0) {c.fillStyle = f; c.fillRect(x, y, w, h);}};
const mitClip = (x, y, w, h, fn) => {if (w <= 0 || h <= 0) return; c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); fn(); c.restore();};

// ---------- Raster ----------
const OX = 84, OY = 596, CW = 304, CH = 248, UY = OY + 3 * CH, UX = OX + 3 * CW;
const NG = 172, NX = 16, NY = 58;                          // Zahl in der Kachel
function inhalt(f, s, fa = P, zeigeWT = true) {            // Inhalt einer Kachel, Ursprung = linke obere Ecke
  if (zeigeWT) tx(f.wt, NX * s, 18 * s, 28 * s, 600, fa); tx(String(f.d), (NX - 2) * s, NY * s, NG * s, 800, fa, {tr: -.03}); tx(f.mon, NX * s, 204 * s, 32 * s, 600, fa);}
const zelle = i => [OX + (i % 3) * CW, OY + Math.floor(i / 3) * CH];

// ---------- Glyphen vermessen: Stamm der 1, dickste Stelle der 3 ----------
const GL = {};
function vermessen() {
  const n = 500, k = document.createElement('canvas'); k.width = k.height = n; const x = k.getContext('2d', {willReadFrequently: true}); x.font = `800 ${n}px IT`; x.textBaseline = 'alphabetic';
  const bild = s => {x.fillStyle = '#fff'; x.fillRect(0, 0, n, n); x.fillStyle = '#000'; const m = x.measureText(s); x.fillText(s, m.actualBoundingBoxLeft + 0, CAP * n); return x.getImageData(0, 0, n, n).data;};
  let d = bild('1'), y = Math.round(CAP * n * .6), a = 0, b = 0; const an = (u, v) => u >= 0 && v >= 0 && u < n && v < n && d[(v * n + u) * 4] < 128;
  for (let u = 0; u < n; u++) if (an(u, y)) {if (!a) a = u; b = u + 1;} GL.stamm = [a / n, b / n];
  d = bild('3'); let best = [0, 0, 0];
  for (let v = 120; v < 250; v += 2) for (let u = 60; u < 320; u += 2) {if (!an(u, v)) continue; let r = 1; for (; r < 90; r += 1) {let ok = true; for (let w = 0; w < 24 && ok; w++) ok = an(Math.round(u + r * Math.cos(w * .2618)), Math.round(v + r * Math.sin(w * .2618))); if (!ok) break;} if (r > best[2]) best = [u, v, r];}
  GL.drei = best.map(q => q / n);
}

// ---------- Untertitel, Quelle, Titel ----------
const SUB = () => [[-1, Z.satz2 - .12, ['Der Kalender klaut dir 4 Feiertage.']], [Z.satz2 - .06, Z.fallen - .06, ['Der 1. Mai, der 3. Oktober', 'und beide Weihnachtstage']], [Z.fallen - .06, 99, ['fallen 2027 aufs Wochenende.']]];
const TON = {p: '#E8E1D3', k: '#1D1B19', r: '#CE1925'};
function unten(t, fa, grund = fa === K ? 'p' : 'k') {tx('2027', -14, 1648, 478, 800, TON[grund], {tr: -.035}); for (const [a, b, z] of SUB()) if (t >= a && t < b) z.forEach((s, i) => tx(s, 84, 1400 + 58 * i, 48, 600, fa)); tx('ADAC, 21.08.2026 · bundesweite Feiertage', 84, 1540, 24, 600, fa, {tr: .012});}
// Zeilen gleiten aus ihrer eigenen Grundlinie herauf und nach oben hinaus
function titel(t, zeilen, a, b, fa, {y = 288, g = 104, zv = 108, x = 84, aus = .16} = {}) {
  if (t < a || t > b + .06 * zeilen.length + aus) return;
  zeilen.forEach((s, i) => {const p = outE(sg(t, a + .06 * i, a + .06 * i + .38)), q = in2(sg(t, b + .05 * i, b + .05 * i + aus)), Y = y + zv * i, h = g * 1.04; if (p <= 0 || q >= 1) return;
    mitClip(0, Y - g * .13, W, g * 1.1, () => tx(s, x, Y + (1 - p) * h - q * h, g, 800, fa));});}

// ==================================================================== 1 Der Klau
function plakat(t) {
  const k0 = Z.klaut, TD = Z.erste - .46, TE = Z.erste - .04;                      // Tauchgang ins Loch des 1. Mai
  box(0, 0, W, H, P);
  titel(t, ['2027 fehlen dir', '4 Feiertage'], -9, TD - .14, K);
  unten(t, K);
  // Kamera: Zoom um den Punkt, der die kleine 1 genau auf die riesige 1 legt
  const s1 = A.g / NG, tx1 = 84 - (OX + NX - 2) * s1, ty1 = A.oben - (OY + CH + NY) * s1, fx = tx1 / (1 - s1), fy = ty1 / (1 - s1);
  const e = sg(t, TD, TE), ez = e < 1 ? mix(in3(e) , io3(e), .55) : 1, zug = -.035 * Math.sin(Math.PI * sg(t, TD - .22, TD + .06)), s = Math.exp(Math.log(s1) * ez + zug);
  const st = fed(t, k0 + .1, 7, 11), dy = 16 * st, dx = -9 * fed(t, k0 + .13, 9, 12);
  c.save(); c.translate(fx, fy); c.scale(s, s); c.translate(-fx, -fy); c.translate(dx, dy);
  // Linienstärke: spannt sich, schnappt zu, federt zurück
  const span = in2(sg(t, .3, k0 - .02)) * (t < k0 ? 1 : 0), L = 5 + 20 * Math.exp(-10 * Math.max(0, t - .12)) * (t < k0 ? 1 : 0) + 17 * span + (t >= k0 ? 34 * Math.exp(-13 * (t - k0)) * (.55 + .45 * Math.cos((t - k0) * 40)) : 0);
  // Bild 0: rotes Band über die ganze Breite; die ersten Schnitte trennen die Ränder ab, sie schießen aus dem Bild
  for (const [li, a] of [[1, .1], [0, .13]]) {const q = in3(sg(t, a, a + .17)); if (q < 1) box(li ? -120 - 104 * q : UX + 104 * q, OY, li ? 120 + OX : 200, 3 * CH, R);}
  box(OX, OY, 3 * CW, 3 * CH, K);
  for (const f of TAGE) {const [x, y] = zelle(f.i); if (f.weg && t > k0 - .3) continue; kachel1(f, x, y, t, k0);}
  // die vier gestohlenen
  WEG.forEach((f, j) => {const [x, y] = zelle(f.i), a = k0 - .02 + [0, .045, .09, .135][j], p = in2(sg(t, a, a + .1)); if (t <= k0 - .3) return;
    const zit = (t < a ? 3.2 * in2(sg(t, .42, a)) : 0) * Math.sin(t * 92 + j * 2);
    if (p < 1) mitClip(x, y + p * CH / 2, CW, (1 - p) * CH, () => {box(x, y, CW, CH, R); c.save(); c.translate(x + zit, y); inhalt(f, 1); c.restore();});
    // Rest wird als roter Strich an der Linie entlang aus dem Bild gerissen
    const q = sg(t, a + .06, a + .3); if (q > 0 && q < 1) {const li = j === 0, ym = y + CH / 2, kopf = in2(sg(t, a + .06, a + .2)), ende = in2(sg(t, a + .1, a + .27)), weit = li ? x + CW + 200 : W + 200 - x, h = 26 * (1 - q) + 6;
      if (li) box(x + CW - weit * kopf - 0, ym - h / 2, weit * (kopf - ende) + CW * (1 - kopf) * 0 + 1, h, R); else box(x + weit * ende, ym - h / 2, weit * (kopf - ende), h, R);}
  });
  // Geister: Umriss der fehlenden Zahlen
  WEG.forEach((f, j) => {const a = Z.vier - .04 + j * .17, p = io3(sg(t, a, a + .42)) * (j ? 1 - in2(sg(t, TD + .1, TD + .3)) : 1); if (p <= 0) return; const [x, y] = zelle(f.i), tief = j ? 1 : 1;
    const len = 940; c.save(); c.translate(x, y); tx(String(f.d), NX - 2, NY, NG, 800, R, {tr: -.03, strich: 5 / (j ? Math.sqrt(s) : s), dash: [len * p, len]});
    const q = outE(sg(t, a + .18, a + .5)) * (1 - sg(t, TD, TD + .16)); if (q > 0) {c.globalAlpha = q; tx(f.wt, NX, 18, 28, 600, G); tx(f.mon, NX, 204, 32, 600, G);} c.restore();});
  linien(t, L, s);
  c.restore();
  if (e > 0) {   // Loch wächst über das ganze Bild; Untertitel wechselt an der Kante die Farbe
    const [hx, hy] = zelle(3), X0 = fx + (hx + dx - fx) * s, Y0 = fy + (hy + dy - fy) * s, w2 = in3(sg(e, .45, 1)) * 700; LOCH = [X0 - w2, Y0 - w2, CW * s + 2 * w2, 2 * CH * s + 2 * w2];
    if (e > .4) {c.save(); c.beginPath(); c.rect(...LOCH); c.rect(X0 + 3 * s, Y0 + 3 * s, CW * s - 6 * s, 2 * CH * s - 6 * s); c.clip('evenodd'); box(0, 0, W, H, K); c.restore();}
    c.save(); c.beginPath(); c.rect(...LOCH); c.rect(X0, Y0 + CH * s, 3 * CW * s, CH * s); c.clip(); unten(t, P); c.restore();
  }
}
let LOCH = [0, 0, 0, 0];
function kachel1(f, x, y, t, k0) {
  const r = Math.floor(f.i / 3), nach = t > k0 ? .075 * fed(t, k0 + .03 + .02 * (f.i % 4), 5.5, 9) : .07 * fed(t, .1 + .035 * (f.i % 3) + .05 * r, 5, 11), sc = 1 - nach;
  box(x, y, CW, CH, R); c.save(); mitClip(x, y, CW, CH, () => {c.translate(x + NX, y + CH / 2); c.scale(sc, sc); c.translate(-NX, -CH / 2); inhalt(f, 1);}); c.restore();
}
function linien(t, L, s) {
  const z = (a, d = .17) => io3(sg(t, a, a + d)), q = [[1, .07, 0], [2, .15, 1], [0, .22, 0], [3, .26, 1]], v = [[0, .015, 0], [3, .045, 1], [1, .11, 0], [2, .19, 1]];
  for (const [i, a, r] of q) {const p = z(a), y = OY + i * CH; box(r ? W - (W + 0) * p : 0, y - L / 2, W * p, L, K);}
  for (const [i, a, r] of v) {const p = z(a, .15), x = OX + i * CW, h = 3 * CH + L; box(x - L / 2, r ? UY + L / 2 - h * p : OY - L / 2, L, h * p, K);}
}

// ==================================================================== 2 Ziffer, vom Wochentag gespalten
const HC = 640, A = {g: HC / CAP, oben: 890 - HC / 2}, BH = 256, YC = 890;
function ziffer(d, fa, auf, {fuell = 1, umriss = null, punkt = 1, sk = 1} = {}) {
  const o = auf * BH / 2, g = A.g, b1 = lage(d, 800, -.03), b2 = lage(d + '.', 800, -.03), pw = breite('.', g, 800, -.03), px = 84 + (b2.r - b1.l) * g - pw, pr = pw / 2, py = A.oben + HC - pr;
  const male = () => {if (umriss && fuell < 1) tx(d, 84, A.oben, g, 800, umriss, {tr: -.03, strich: 5}); if (fuell > 0) mitClip(0, A.oben + (HC + 24) * (1 - fuell) - 12, W, HC * 1.3, () => tx(d, 84, A.oben, g, 800, fa, {tr: -.03}));
    if (punkt > 0) {c.fillStyle = fa; c.beginPath(); c.arc(px + pr, py, pr * punkt, 0, 7); c.fill();}};
  c.save(); c.translate(W / 2, YC); c.scale(sk, sk); c.translate(-W / 2, -YC);
  if (o <= 0) male(); else for (const u of [-1, 1]) {c.save(); c.beginPath(); c.rect(-W, u < 0 ? YC - o - 1500 : YC + o, 3 * W, 1500); c.clip(); c.translate(0, u * o); male(); c.restore();}
  c.restore();
}
function balken(t, wort, a, b, {fa = P, sf = K, li = true, sk = 1} = {}) {   // Linie schießt quer durch, klappt zum Balken auf
  const l = io3(sg(t, a, a + .11)), zu = in2(sg(t, b, b + .1)), auf = t < a + .08 ? 0 : t < b ? back(sg(t, a + .08, a + .3), 1.9) : 1 - zu;
  const weg = io3(sg(t, b + .06, b + .17)); if (l <= 0 || weg >= 1) return 0; const h = Math.max(7, BH * auf * sk + 1); box(li ? W * weg : W - W * l, YC - h / 2, W * l * (1 - weg), h, fa); if (h < 24) return 0;
  const g = 206, p = outE(sg(t, a + .08, a + .36)); mitClip(0, YC - h / 2, W, h, () => tx(wort, 84, YC - 91 + (1 - p) * 230, g, 800, sf, {tr: -.028}));
  return Math.max(0, auf);
}
const balkenAuf = (t, a, b) => t < a + .08 ? 0 : t < b ? back(sg(t, a + .08, a + .28), 1.8) : t < b + .1 ? 1 - in2(sg(t, b, b + .1)) : 0;
// kleines Monatsblatt in der dritten Rasterspalte, aus dem Datum gerechnet
function monat(t, f, a, fa, we, kasten, zahl) {
  const x0 = 692, b = CW / 7, y0 = 448, zh = 46, erster = (new Date(Date.UTC(2027, f.m - 1, 1)).getUTCDay() + 6) % 7, n = new Date(Date.UTC(2027, f.m, 0)).getUTCDate(), g = 25;
  const setz = (s, i, r, farbe, w = 600) => {const p = outE(sg(t, a + .028 * i + .035 * r, a + .028 * i + .035 * r + .3)), y = y0 + r * zh; if (p > 0) mitClip(x0 + i * b, y - 8, b, 36, () => tx(s, x0 + i * b + b / 2 - breite(s, g, w, 0) / 2, y + (1 - p) * 36, g, w, farbe, {tr: 0}));};
  ['MO', 'DI', 'MI', 'DO', 'FR', 'SA', 'SO'].forEach((s, i) => setz(s, i, 0, i > 4 ? we : fa)); const l = io3(sg(t, a, a + .3)); box(x0, y0 + 32, CW * l, 3, fa);
  for (let d = 1; d <= n; d++) {const k = erster + d - 1, i = k % 7, r = 1 + Math.floor(k / 7); if (d === f.d) {const q = back(sg(t, a + .2, a + .42), 2.4), z = 44 * q; if (q > 0) {box(x0 + (i + .5) * b - z / 2, y0 + r * zh + 9 - z / 2, z, z, kasten); setz(String(d), i, r, zahl, 800);}} else setz(String(d), i, r, i > 4 ? we : fa);}
}
function tafelA(t) {
  box(0, 0, W, H, K); const a = Z.erste - .04, bA = Z.mai - .06, aus = Z.dritte - .18, f = outE(sg(t, a - .02, a + .2));
  const auf = balkenAuf(t, bA, 99), sk = 1 + .02 * sg(t, a, aus) - .025 * fed(t, bA + .1, 6, 10);
  unten(t, P); monat(t, TAGE[3], a + .06, '#7F8489', P, R, P);
  ziffer('1', R, auf, {fuell: f, umriss: R, sk, punkt: back(sg(t, a + .08, a + .28), 2.2)}); balken(t, 'Samstag', bA, 99, {sk}); titel(t, ['1. Mai'], Z.erste, 99, P);
  // Stamm der 1 schließt sich durch den Balken und schießt aus dem Bild
  const v = in2(sg(t, aus, aus + .08)); if (v > 0) {const [x0, x1] = stamm(sk), o = auf * BH / 2 * sk + 1, ob = A.oben - o; box(x0, YC - o, x1 - x0, o * v, R); box(x0, YC + o * (1 - v), x1 - x0, o * v, R); box(x0, mix(ob, -4, v), x1 - x0, YC - o - mix(ob, -4, v), R); box(x0, YC + o, x1 - x0, mix(HC / 2, H - YC, v), R);}
}
const stamm = sk => [0, 1].map(i => W / 2 + (84 + GL.stamm[i] * A.g - W / 2) * sk);
function tafelB(t) {
  const a = Z.dritte - .04, bA = Z.oktober - .04, zu = Z.beide - .42; box(0, 0, W, H, R);
  const auf = balkenAuf(t, bA, zu), sk = 1 + .05 * (1 - outE(sg(t, a - .06, a + .3))) + .02 * sg(t, a, zu) - .025 * fed(t, bA + .1, 6, 10);
  const e = sg(t, zu + .07, Z.beide - .1), ez = mix(in3(e), io3(e), .3);
  unten(t, P, 'r');
  const mq = in2(sg(t, zu - .06, zu + .1)); if (mq < 1) mitClip(692, 420, CW, 330 * (1 - mq), () => monat(t, TAGE[6], a + .1, '#7A0F16', K, K, P));
  if (e > 0) {const [gx, gy] = GL.drei, X = 84 + gx * A.g, Y = A.oben + gy * A.g, S = sk * Math.exp(Math.log(28) * ez), m = io3(e); c.save(); c.translate(mix(W / 2 + (X - W / 2) * sk, W / 2, m), mix(YC + (Y - YC) * sk, 960, m)); c.scale(S, S); c.translate(-X, -Y); ziffer('3', K, 0); c.restore(); if (e >= 1) box(0, 0, W, H, K); unterK(t, e);}
  else ziffer('3', K, auf, {sk, punkt: back(sg(t, a + .06, a + .26), 2.2)});
  balken(t, 'Sonntag', bA, zu, {li: false, sk}); titel(t, ['3. Oktober'], Z.dritte - .02, zu - .04, P);
}
function unterK(t, e) {if (e > .8) c.globalAlpha = 1; const f = SUB().find(([a, b]) => t >= a && t < b); if (f) f[2].forEach((s, i) => tx(s, 84, 1400 + 58 * i, 48, 600, P)); tx('ADAC, 21.08.2026 · bundesweite Feiertage', 84, 1540, 24, 600, P, {tr: .012});}

// ==================================================================== 3 Zwei Schächte: Samstag und Sonntag
function woche(t) {
  const tb = Z.beide, tw = Z.weih, tf = Z.fallen, h25 = tb + .07, h26 = tw + .12, hF = tf + .24, h1 = Z.jahr + .3, h3 = Z.jahr + .62, tz = h3 + .26, lid = Z.wochen + .05;
  const e1 = io3(sg(t, tw - .16, tw + .2)), e2 = io3(sg(t, tf - .06, tf + .36)), v3 = (a, b, d) => mix(mix(a, b, e1), d, e2), g3 = (a, b, d) => Math.exp(v3(Math.log(a), Math.log(b), Math.log(d)));
  const s = g3(3, 1.5, 1), xSA = mix(84, 388, e2), stoss = [[h25, 26], [h26, 20], [hF, 12], [h1, 14], [h3, 14], [lid, 18]].reduce((q, [a, m]) => q + m * fed(t, a, 6, 12), 0);
  const boden = mix(2050, UY, outE(sg(t, tb - .12, tb + .12))) + stoss * .55, X = wx => xSA + (wx - 388) * s, Y = wy => boden + (wy - UY) * s;
  // Rütteln am Riegel: Die Kacheln springen hoch und kommen nicht heraus
  const huepf = [[lid + .4, 12], [lid + .56, 8]].reduce((q, [a, h]) => {const p = sg(t, a, a + .15); return q + h * 4 * p * (1 - p);}, 0);
  box(0, 0, W, H, P);
  if (e2 > 0) werktage(t, X, Y, s, e2);
  const ob = t < tz ? -400 : boden + (mix(-400, OY, in2(sg(t, tz, tz + .12))) - UY) - 10 * fed(t, tz + .12, 6, 12) * (t > tz + .12), li = xSA - (1 - e2) * 700, re = X(996) + (1 - e2) * 900;
  box(li, ob, re - li, boden - ob, K);
  // Kacheln
  const hoch = (f, spalte, hit, hh) => {if (t < hit - .2) return; const p = in2(sg(t, hit - .2, hit)), w = CW * s, h0 = mix(744, CH, in2(sg(t, tf, hF))), sq = .05 * fed(t, hit, 7, 11) * (t < hF) + .07 * fed(t, hF, 7, 11), h = h0, y2 = boden - (1 - p) * (boden + 60) - huepf, x = X(spalte);
    c.save(); c.translate(x, y2); c.scale(1, 1 - sq); box(3 * e1, -h, w - 6 * e1, h, R); const m = g3(92, 56, 32), pad = v3(56, 40, 20.7), g = g3(690, 336, NG), px = v3(42, 24, NX);
    tx(f.mon, px, -pad - CAP * m, m, 600, P); const yz = -h + v3(57, 42, NY); tx(String(f.d), px - .012 * g, yz, g, 800, P, {tr: -.03}); const q = outE(sg(t, hF, hF + .3)); if (q > 0) mitClip(0, -h, w, 48, () => tx(f.wt, NX, 18 - CH + (1 - q) * 34, 28, 600, P)); c.restore();};
  const fall = (f, spalte, hit) => {if (t < hit - .24) return; const p = in2(sg(t, hit - .24, hit)), y = mix(-CH - 80, OY + CH, p) + (boden - UY) - huepf, sq = .055 * fed(t, hit, 7, 11); c.save(); c.translate(X(spalte), y + CH); c.scale(1, 1 - sq); c.translate(0, -CH); box(3, 0, CW * s - 6, CH - 5, R); inhalt(f, s, P); c.restore();};
  hoch(TAGE[7], 388, h25); hoch(TAGE[8], 692, h26); fall(TAGE[3], 388, h1); fall(TAGE[6], 692, h3);
  // Trennlinie zwischen den Schächten
  const tl = io3(sg(t, tw - .08, tw + .12)), o2 = Math.max(ob, -10); box(X(692) - 3, o2, 6, (boden - o2) * tl, P);
  // Wochentag über der Kachel, solange die Kamera nah ist
  if (t < tf + .06) {const q = in2(sg(t, tf - .14, tf)), p1 = outE(sg(t, tb + .1, tb + .4)), p2 = outE(sg(t, tw + .1, tw + .4)), g = mix(206, 100, e1), yT = 288;
    mitClip(X(388), yT - 30, CW * s, g * 1 + 36, () => tx('Samstag', X(388) + mix(0, 24, e1), yT + (1 - p1) * 230 - q * 150, g, 800, P, {tr: -.02}));
    mitClip(X(692), yT - 30, CW * s, 136, () => tx('Sonntag', X(692) + 24, yT + (1 - p2) * 150 - q * 150, 100, 800, P, {tr: -.02}));}
  // Deckel: SA und SO fallen in die oberste Rasterzeile, darunter schießt der Riegel zu
  if (t > lid - .2) {const y0 = boden - 3 * CH - Math.max(0, huepf - 8);
    [['SA', 388], ['SO', 692]].forEach(([w, x], j) => {const p = in2(sg(t, lid - .16 + j * .06, lid + j * .06)), sq = .05 * fed(t, lid + j * .06, 7, 11); mitClip(x, OY - 30, CW, CH + 30, () => {c.translate(x + NX, y0 + 196 - (1 - p) * 270); c.scale(1, 1 - sq); tx(w, 0, -CAP * 204, 204, 800, P, {tr: -.03});});});
    box(388, y0 + 220, 608 * io3(sg(t, lid + .05, lid + .2)), 12, P);}
  titel(t, ['Mehr als 4', 'trifft es nie'], tz + .1, 99, K);
  const uz = outE(sg(t, tz + .28, tz + .6)); if (uz > 0) mitClip(0, 500, W, 60, () => tx('bundesweit, in keinem Jahr', 84, 510 + (1 - uz) * 54, 42, 600, K));
  if (boden < H) mitClip(0, boden, W, H, () => unten(t, K)); mitClip(0, 0, W, boden, () => {if (boden > 1400) unten(t, P);});
}
function werktage(t, X, Y, s, e) {
  const tk = ['MO', 'DI', 'MI', 'DO', 'FR'], b = CW / 5, y0 = Y(OY), y1 = Y(UY), a = Z.fallen + .1;
  for (let i = 0; i < 5; i++) {const x = X(84 + i * b), p = io3(sg(t, a + .05 * (4 - i), a + .3 + .05 * (4 - i))); box(x - 1.5, y1 - (y1 - y0) * p, 3, (y1 - y0) * p, K);
    const q = outE(sg(t, a + .2 + .04 * i, a + .5 + .04 * i)); mitClip(x, y0, b * s, 60, () => tx(tk[i], x + b / 2 - breite(tk[i], 25, 600, .006) / 2, y0 + 18 + (1 - q) * 50, 25, 600, K));}
  box(X(84) - 1.5, y1 - 3, 304 * s * e, 3, K);
  const st = {}; REST.forEach((f, j) => {const i = f.w - 1, n = st[i] = (st[i] || 0) + 1, h = Z.jahr + 1.12 + j * .08, p = in3(sg(t, h - .14, h)); if (p <= 0) return; const x = X(84 + i * b), hh = CH / 2, y = mix(y0 + 60, y1 - n * hh - 3 * (n - 1), p);
    c.save(); c.beginPath(); c.rect(x, y0 + 60, b, y1 - y0); c.clip(); box(x + 4, y, b - 8, hh, G); c.translate(x + b / 2, y + hh - 12); c.rotate(-Math.PI / 2); tx(`${f.d}. ${f.mon}`, 0, -9.5, 26, 600, K); c.restore();});
}

// ==================================================================== Ablauf
function zeichne(t) {
  c.globalAlpha = 1; c.setTransform(1, 0, 0, 1, 0, 0);
  if (t < Z.erste - .04) return plakat(t);
  if (t >= Z.beide - .1) return woche(t);
  const w0 = Z.dritte - .1, w1 = Z.dritte + .06; if (t >= w1) return tafelB(t); tafelA(t);          // Stamm der 1 wird zur roten Fläche, die 3 ist darin ausgestanzt
  if (t > w0) {const b = io5(sg(t, w0 - .02, w1)), [x0, x1] = stamm(1.02), X0 = mix(x0, -4, b); mitClip(X0, 0, mix(x1, W + 4, b) - X0, H, () => tafelB(t));}
}

// ==================================================================== WebGL: Teilzeiten in linearem Licht mitteln, Korn
const gc = document.getElementById('gl'), gl = gc.getContext('webgl2', {preserveDrawingBuffer: true, antialias: false, alpha: false}); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
const VS = `#version 300 es
in vec2 p;out vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0,1);}`;
const prog = fs => {const q = gl.createProgram(); for (const [ty, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;in vec2 u;out vec4 o;' + fs]]) {const h = gl.createShader(ty); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(q, h);} gl.bindAttribLocation(q, 0, 'p'); gl.linkProgram(q); return q;};
const pA = prog(`uniform sampler2D a;uniform float k;void main(){vec3 q=texture(a,vec2(u.x,1.-u.y)).rgb;o=vec4(pow(q,vec3(2.2))*k,k);}`);
const pB = prog(`uniform sampler2D a;uniform float z;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
void main(){vec4 s=texture(a,u);vec3 q=pow(s.rgb/s.a,vec3(1./2.2));vec2 p=gl_FragCoord.xy;
 float hell=dot(q,vec3(.3,.6,.1)),k=(h(p+z*37.)-.5)*.5+(n(p*.62+z*19.)-.5)*.9,fl=(n(p*.013)-.5)*.6+(n(p*.045+9.)-.5)*.4;
 q+=k*mix(.03,.02,hell)+fl*.016;o=vec4(q,1);}`);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
const tex = () => {const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return x;};
const tQ = tex(), tS = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, W, H, 0, gl.RGBA, gl.FLOAT, null); const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tS, 0);

window.setT = t => {
  gl.viewport(0, 0, W, H); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(pA); gl.uniform1f(gl.getUniformLocation(pA, 'k'), 1 / N);
  for (let i = 0; i < N; i++) {zeichne(Math.max(0, t + (N > 1 ? ((i + .5) / N - .5) * SHUT : 0))); gl.bindTexture(gl.TEXTURE_2D, tQ); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv); gl.drawArrays(gl.TRIANGLES, 0, 3);}
  gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(pB); gl.uniform1f(gl.getUniformLocation(pB, 'z'), Math.floor(t * 12.5 + 1e-4) % 97); gl.bindTexture(gl.TEXTURE_2D, tS); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
};
window.Z = Z;
const F = '../node_modules/@fontsource/inter-tight/files/inter-tight-latin-';
for (const w of [600, 800]) {const f = new FontFace('IT', `url(${F}${w}-normal.woff2)`, {weight: String(w)}); await f.load(); document.fonts.add(f); await document.fonts.load(`${w} 100px IT`);}
vermessen(); window.GL = GL; window.setT(+(Q.get('t') || 0)); window.ready = true;
if (Q.has('spiel')) {const t0 = performance.now(), l = () => {window.setT(((performance.now() - t0) / 1000) % Z.ende); requestAnimationFrame(l);}; l();}
