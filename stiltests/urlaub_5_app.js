// Stiltest 5 „Die Kalender-App“: reine 2D-Bewegtgrafik (Canvas 2D, danach WebGL für Bewegungsunschärfe, Licht und Körnung).
// window.setT(t) zeichnet jedes Bild nur aus t. Alle Bewegungen hängen an der Zeittabelle T (Toms Wortzeiten aus urlaub2027/voice/test_worte.json).
const T = {klaut: .72, vier: 1.28, ende1: 2.52, mai: 3.30, okt: 4.28, dez: 5.46, dez2: 5.80, fallen: 6.24, jahr: 6.56, aufs: 7.92, woche: 8.16, ende: 9.2};
const Z = {zoom: T.ende1 - .10, okLos: T.okt - .56, dezLos: T.dez - .70, raus: T.fallen - .06, spalten: T.jahr + .12, titel2: T.aufs - .30}; // abgeleitete Startpunkte
window.T = T; window.Z = Z;

const W = 1080, H = 1920, BG = [11, 16, 23], SLATE = [126, 143, 168], WARM = [246, 240, 229], RED = [224, 30, 43];
const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, u01 = (a, b, x) => cl((x - a) / (b - a));
const oC = x => 1 - (1 - cl(x)) ** 3, oQ = x => 1 - (1 - cl(x)) ** 4, iC = x => cl(x) ** 3, iQ = x => cl(x) ** 2;
function bez(x1, y1, x2, y2) {return x => {if (x <= 0) return 0; if (x >= 1) return 1; let a = 0, b = 1, m; for (let i = 0; i < 22; i++) {m = (a + b) / 2; const v = 3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3; if (v < x) a = m; else b = m;} return 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3;};}
const eCam = bez(.52, 0, .08, 1), eIO = bez(.65, 0, .2, 1), eFly = bez(.45, 0, .12, 1), eRaus = bez(.5, 0, .14, 1), eSchub = bez(.6, 0, .25, 1), eHop = bez(.5, 0, .3, 1);
const feder = (u, f = 3.2, d = 13) => {if (u <= 0) return 0; const w = 2 * Math.PI * f; return 1 - Math.exp(-d * u) * (Math.cos(w * u) + d / w * Math.sin(w * u));}; // Sprungantwort: 0 → 1 mit Überschwingen
const stoss = (u, f = 6, d = 11) => u <= 0 ? 0 : Math.exp(-d * u) * Math.sin(2 * Math.PI * f * u); // Nachschwingen um 0
const zuf = (i, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};

// ---------- Kalender 2027, aus dem Datum gerechnet ----------
const MON = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'], WT = ['MO', 'DI', 'MI', 'DO', 'FR', 'SA', 'SO'];
const BW = 250, BX = 275, BY = 200, X0 = 84, Y0 = 570, PX = BW / 7, PY = 26, ROW0 = 46; // Maße der Jahresansicht
const FEST = {'0-1': 1, '2-26': 1, '2-29': 1, '4-1': 1, '4-6': 1, '4-17': 1, '9-3': 1, '11-25': 1, '11-26': 1}, HELD = ['4-1', '9-3', '11-25', '11-26'];
const KLEIN = ['Tag der Arbeit', 'Deutsche Einheit', '1. Weihnachtstag', '2. Weihnachtstag'], MONK = ['Mai', 'Oktober', 'Dezember', 'Dezember'];
const TAGE = [], BL = MON.map((n, m) => ({n, x: X0 + (m % 3) * BX, y: Y0 + (m / 3 | 0) * BY, wochen: 0}));
for (let i = 0; i < 365; i++) {
  const d = new Date(Date.UTC(2027, 0, 1 + i)), m = d.getUTCMonth(), t = d.getUTCDate(), wt = (d.getUTCDay() + 6) % 7, erst = (new Date(Date.UTC(2027, m, 1)).getUTCDay() + 6) % 7, zeile = (erst + t - 1) / 7 | 0, k = `${m}-${t}`;
  BL[m].wochen = zeile + 1; TAGE.push({i, m, t, wt, zeile, wo: (i + 4) / 7 | 0, fest: !!FEST[k], held: HELD.indexOf(k), x: BL[m].x + PX * (wt + .5), y: BL[m].y + ROW0 + zeile * PY, r: zuf(i), r2: zuf(i, 1)});
}
const KW = 33, KH = s => mix(31, 24.4, ss(1, 6, s)); // Breite und Höhe einer roten Kachel in Weltmaß
const HD = HELD.map((_, i) => TAGE.find(d => d.held === i)); window.TAGE = TAGE;

// ---------- Kamera: ein durchgehender Zoom (van Wijk/Nuij), Ziel = Tag an fester Bildstelle ----------
const S8 = 8, SAX = 452, SOX = SAX + PX * S8; // Samstag und Sonntag stehen bei jedem Halt an derselben Stelle
const blick = (d, ay) => {const ax = d.wt === 5 ? SAX : SOX; return [d.x - (ax - 540) / S8, d.y - (ay - 960) / S8, W / S8];};
const RY = [772, 772, 972], JAHR = [540, 960, W], ZM = blick(HD[0], RY[0]), ZO = blick(HD[1], RY[1]), ZD = blick(HD[2], RY[2]);
function flug(p0, p1, rho = 1.15) {
  const [x0, y0, w0] = p0, [x1, y1, w1] = p1, dx = x1 - x0, dy = y1 - y0, d2 = dx * dx + dy * dy, r2 = rho * rho, r4 = r2 * r2, d1 = Math.sqrt(d2);
  const b0 = (w1 * w1 - w0 * w0 + r4 * d2) / (2 * w0 * r2 * d1), b1 = (w1 * w1 - w0 * w0 - r4 * d2) / (2 * w1 * r2 * d1), a = Math.log(Math.sqrt(b0 * b0 + 1) - b0), b = Math.log(Math.sqrt(b1 * b1 + 1) - b1), S = (b - a) / rho;
  return k => {const s = k * S, c = Math.cosh(a), u = w0 / (r2 * d1) * (c * Math.tanh(rho * s + a) - Math.sinh(a)); return [x0 + u * dx, y0 + u * dy, w0 * c / Math.cosh(rho * s + a)];};
}
const F1 = flug(JAHR, ZM), F2 = flug(ZM, ZO), F3 = flug(ZO, ZD), F4 = flug(ZD, JAHR);
const lock = [T.mai, T.okt, T.dez, T.dez2];
function cam(t) {
  let v; const f = (F, a, b, e = eCam) => F(e(u01(a, b, t)));
  if (t < Z.okLos) v = f(F1, Z.zoom, T.mai + .30); else if (t < Z.dezLos) v = f(F2, Z.okLos, T.okt + .34); else if (t < Z.raus) v = f(F3, Z.dezLos, T.dez + .30); else v = f(F4, Z.raus, Z.raus + .86, eRaus);
  let s = W / v[2], x = v[0]; const y = v[1], nah = ss(2, 7, s);
  lock.forEach((l, i) => {x -= stoss(t - l, 5, 13) * (i === 3 ? 1.4 : 1.9) * nah; s *= 1 + .022 * stoss(t - l, 3.4, 9) * nah;}); // haptischer Rückstoß beim Einrasten
  const at = 1 + .020 * ss(-.4, T.klaut, t) - .012 * feder(t - T.klaut, 2.4, 9); if (t < Z.okLos) s *= mix(at, 1, nah);
  return {x, y, s};
}
let C = {x: 540, y: 960, s: 1}; const sx = x => (x - C.x) * C.s + 540, sy = y => (y - C.y) * C.s + 960;

// ---------- Wellen im Raster ----------
const tippT = [T.klaut - .60, T.klaut - .47, T.klaut - .35, T.klaut - .27], WEL = [];
HD.forEach((d, i) => WEL.push([d.x, d.y, tippT[i], 5, 42, 520], [d.x, d.y, T.klaut + i * .025, 11, 74, 620])); lock.forEach((l, i) => WEL.push([HD[i].x, HD[i].y, l, 2.1, 38, 420]));
let WA = [];
function schub(d) {let x = 0, y = 0; for (const [wx, wy, q, A, Lw, v] of WA) {const ex = d.x - wx, ey = d.y - wy, r = Math.hypot(ex, ey); if (r < 1 || r > Lw * 5) continue; const u = q - r / v; if (u <= 0 || u > .8) continue; const a = A * Math.exp(-r / Lw) * Math.exp(-u * 9) * Math.sin(u * 26) / r; x += ex * a; y += ey * a;} return [x, y];}

// ---------- Zeichenflächen ----------
const mach = () => {const c = document.createElement('canvas'); c.width = W; c.height = H; return c.getContext('2d');};
const g = mach(), w = mach(); // g = Bild (Vordergrund), w = Kalenderwelt
const fnt = (c, wt, px, ls = 0) => {c.font = `${wt} ${px}px "Inter Tight"`; c.letterSpacing = `${(ls * px).toFixed(3)}px`;};
const rr = (c, x, y, ww, hh, r) => {c.beginPath(); c.roundRect(x, y, Math.max(ww, .01), Math.max(hh, .01), Math.max(0, Math.min(r, ww / 2, hh / 2)));};
const MESS = {}, breite = (s, wt, px, ls = 0) => {const k = `${s}|${wt}|${px}|${ls}`; if (MESS[k] === undefined) {g.save(); fnt(g, wt, px, ls); MESS[k] = g.measureText(s).width; g.restore();} return MESS[k];};
const LINKS = {}, kante = (s, wt, px) => {const k = `${s[0]}|${wt}`; if (LINKS[k] === undefined) {g.save(); fnt(g, wt, 200); g.textAlign = 'left'; LINKS[k] = g.measureText(s[0]).actualBoundingBoxLeft / 200 - (/[OCGQSÖ02-9]/.test(s[0]) ? .010 : /[WVYATJ1]/.test(s[0]) ? .012 : 0); g.restore();} return LINKS[k] * px;}; // optische linke Kante wie in schrift.js
function glut(c, x, y, r, a) {if (a <= .003 || r <= 0) return; const q = c.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, rgb(RED, a)); q.addColorStop(.35, rgb(RED, a * .42)); q.addColorStop(.7, rgb(RED, a * .09)); q.addColorStop(1, rgb(RED, 0)); c.fillStyle = q; c.fillRect(x - r, y - r, 2 * r, 2 * r);}

// ---------- rote Kachel (ein Feiertag): Zahl und Name wachsen mit ----------
function kachel(c, o) {
  const {x, y, w: ww, h: hh, zahl = '', name = '', nk = 0, k = 1, rot = 0, qx = 1, qy = 1, f = RED, a = 1, glow = 0, zs = .56, zc = WARM, alt = null, rk = 1} = o; if (a <= .003 || k <= .01) return;
  if (glow) glut(c, x, y, Math.max(ww, hh) * k * 1.35, glow * a);
  c.save(); c.globalAlpha *= a; c.translate(x, y); c.rotate(rot); c.scale(k * qx, k * qy);
  const r = o.r || Math.min(ww, hh) * .235, lift = nk * hh * .115;
  c.fillStyle = rgb(f); rr(c, -ww / 2, -hh / 2, ww, hh, r); c.fill();
  if (hh * k > 60) {const q = c.createLinearGradient(0, -hh / 2, 0, hh / 2); q.addColorStop(0, 'rgba(255,255,255,.34)'); q.addColorStop(.35, 'rgba(255,255,255,.05)'); q.addColorStop(1, 'rgba(255,255,255,0)'); c.strokeStyle = q; c.lineWidth = 2; rr(c, -ww / 2 + 1, -hh / 2 + 1, ww - 2, hh - 2, r - 1); c.stroke();}
  const px = hh * zs; if (px * k < 11) {c.restore(); return;} fnt(c, 800, 100, -.03); c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.fillStyle = rgb(zc);
  const ziffer = (s, dy, al) => {if (!s || al <= .01) return; c.save(); c.globalAlpha *= al; c.translate(-px * .012, px * .363 - lift + dy); c.scale(px / 100, px / 100); c.fillText(s, 0, 0); c.restore();};
  if (alt && rk < 1) {c.save(); rr(c, -ww / 2, -hh / 2, ww, hh, r); c.clip(); ziffer(alt, -rk * hh * .8, 1 - rk); ziffer(zahl, (1 - rk) * hh * .8, rk); c.restore();} else ziffer(zahl, 0, 1);
  if (name && nk > .01) {const np = hh * (o.ns || .137); c.save(); rr(c, -ww / 2, -hh / 2, ww, hh, r); c.clip(); c.globalAlpha *= cl(nk * 1.4 - .3); fnt(c, 600, 100, 0); c.translate(0, hh * .345 + (1 - nk) * hh * .2); c.scale(np / 100, np / 100); c.fillText(name, 0, 0); c.restore();}
  c.restore();
}

// ---------- Schrift mit Masken: Zeilen gleiten durch ein Fenster, gleiche Buchstaben bleiben stehen ----------
function zeile(c, s, x, by, px, wt, ls, kIn, kOut, farbe) { // kIn 0→1 von unten herein, kOut 0→1 nach oben hinaus
  if (kIn <= 0 || kOut >= 1) return; const h = px * 1.08; c.save(); c.beginPath(); c.rect(x - 20, by - px * .80, 1000, px * 1.04); c.clip();
  fnt(c, wt, px, ls); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = farbe; c.fillText(s, x + kante(s, wt, px), by + (1 - oQ(kIn)) * h - iC(kOut) * h); c.restore();
}
function wechsel(c, a, b, x, by, px, wt, ls, t, t0, farbe, kOut = 0) { // gleich lange Wörter: nur die verschiedenen Buchstaben rollen (Samstag → Sonntag)
  if (kOut >= 1) return; const h = px * 1.08, n = a.length, x0 = x + kante(a, wt, px); let j = 0;
  c.save(); c.beginPath(); c.rect(x - 20, by - px * .80, 1000, px * 1.04); c.clip(); c.translate(0, -iC(kOut) * h);
  fnt(c, wt, px, ls); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = farbe;
  for (let i = 0; i < n; i++) {
    const xa = breite(a.slice(0, i), wt, px, ls), xb = breite(b.slice(0, i), wt, px, ls);
    if (a[i] === b[i]) c.fillText(a[i], x0 + mix(xa, xb, eIO(u01(t0, t0 + .3, t))), by);
    else {const k = eIO(u01(t0 + j * .03, t0 + .28 + j * .03, t)); j++; if (k < 1) c.fillText(a[i], x0 + mix(xa, xb, k), by - k * h); if (k > 0) c.fillText(b[i], x0 + mix(xa, xb, k), by + (1 - k) * h);}
  }
  c.restore();
}
const BL1 = 364, BL2 = 471, TP = 104, TL = -.013; // Grundlinien und Größe des Titels (schrift/ANLEITUNG.md)

// ---------- Ansicht „ein Jahr in sieben Spalten“ und Schlussbild ----------
const KOPF = t => mix(628, 662, cl(feder(t - T.woche + .06, 2.5, 11))), SPO = t => KOPF(t) + 26, SPU = 1330; // Zeile der Wochentage, Unterkante der Spalten
function spalten(t) { // Mitte und Breite der sieben Spalten; auf „Wochenende“ springen SA und SO auf
  const k = feder(t - T.woche + .06, 2.5, 11), a = [], bw = mix(800 / 7, 60, k), bs = mix(800 / 7, 250, k); let x = 84;
  for (let i = 0; i < 7; i++) {const b = i < 5 ? bw : bs; a.push([x + b / 2, b]); x += b;} return a;
}
const flussK = (d, t) => eFly(u01(0, 1, (t - Z.spalten - d.m * .030 - d.wt * .012 - d.zeile * .010) / .62)), spY = d => 676 + d.wo * 12.25;

// ---------- Welt: Jahr, Monate, Tage ----------
function welt(t) {
  const c = w; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H);
  const s = C.s, nah = ss(3.2, 6.6, s), kn = ss(2.2, 4.6, s), sp = t > Z.spalten - .05, aus = sp ? 1 - ss(Z.spalten, Z.spalten + .34, t) : 1;
  WA = WEL.map(([a, b, t0, ...q]) => [a, b, t - t0, ...q]).filter(q => q[2] > 0 && q[2] < 1.3);
  if (aus > 0) for (let m = 0; m < 12; m++) { // Monatsblöcke: Wochenend-Band, Name, feine Linien
    const b = BL[m], x = sx(b.x), y = sy(b.y), bw = BW * s; if (x > W + 40 || x + bw < -40 || y > H + 40 || y + BY * s < -40) continue;
    const y1 = sy(b.y + ROW0 - PY / 2), y2 = sy(b.y + ROW0 + (b.wochen - .5) * PY), xa = sx(b.x + 5 * PX), xb = sx(b.x + 7 * PX);
    c.fillStyle = rgb(WARM, .052 * aus * (1 - nah)); rr(c, xa, y1 - 3 * s, xb - xa, y2 - y1 + 6 * s, 7); c.fill();
    if (nah > .01) for (let q = 0; q < 2; q++) {const auf = Math.max(...HD.map((d, i) => d.m === m && d.wt === 5 + q ? cl(feder(t - lock[i] + .10, 2.2, 9), 0, 1.3) : 0)), al = nah * aus * (.075 + .115 * auf), xq = mix(xa, xb, q / 2) + 4, ya = Math.max(y1 + 2, -200), gv = c.createLinearGradient(0, ya, 0, Math.max(ya + 10, Math.min(y2, 1360))); gv.addColorStop(0, rgb(WARM, al)); gv.addColorStop(1, rgb(WARM, al * .22)); c.fillStyle = gv; rr(c, xq, ya, (xb - xa) / 2 - 8, y2 - ya, 26); c.fill();}
    c.strokeStyle = rgb(SLATE, aus * .30); c.lineWidth = mix(1.5, 2, nah); c.beginPath(); c.moveTo(x, sy(b.y + 29)); c.lineTo(x + bw, sy(b.y + 29)); c.stroke();
    if (kn > .01) {c.strokeStyle = rgb(SLATE, .20 * kn * aus); c.beginPath(); for (let z = 1; z < b.wochen; z++) {const yy = sy(b.y + ROW0 + (z - .5) * PY), kz = oC(kn * 1.6 - z * .08); c.moveTo(x, yy); c.lineTo(x + bw * kz, yy);} c.stroke();}
    const an = aus * (1 - dock(m, t)[1]) * (1 - ss(1.6, 3.1, s)); if (an > .01) {c.save(); c.translate(sx(b.x), sy(b.y + 19)); c.scale(s * .24, s * .24); fnt(c, 800, 100, -.005); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = rgb(WARM, .74 * an); c.fillText(b.n, kante(b.n, 800, 100), 0); c.restore();}
  }
  const SP = sp ? spalten(t) : null, heiss = TAGE.filter(d => d.fest && (d.held < 0 || t < T.klaut || t > lock[d.held]));
  c.textAlign = 'center'; c.textBaseline = 'alphabetic';
  for (const d of TAGE) {
    if (d.held >= 0) continue; let x = sx(d.x), y = sy(d.y); if (!sp && (x < -120 || x > W + 120 || y < -60 || y > H + 60)) continue;
    const [vx, vy] = schub(d); x += vx * Math.min(s, 3.2); y += vy * Math.min(s, 3.2); let r = 5.1 * s ** .62, a = d.wt > 4 ? .36 : .86, f = 0, gr = 1;
    if (sp) { // Tage fließen in sieben Spalten; auf „aufs Wochenende“ fallen Montag bis Freitag heraus
      const k = flussK(d, t), bo = Math.sin(Math.PI * k) * (d.r - .5) * 90; f = k; x = mix(x, SP[d.wt][0], k) + bo; y = mix(y, spY(d), k); r = mix(r, 4.3, k); a = mix(a, d.wt > 4 ? .95 : .62, k);
      if (d.wt < 5) {const q = t - (T.aufs - .02 + d.wt * .035 + (52 - d.wo) * .0026 + d.r2 * .05); if (q > 0) {y += 2600 * q * q + 60 * q; a *= 1 - ss(.16, .34, q);}}
      else {const q = ss(T.woche - .10 + d.r * .06, T.woche + .16 + d.r * .06, t); a *= 1 - q; gr = 1 - q; x += q * (d.r - .5) * 60;}
    }
    if (a <= .01) continue;
    if (d.fest) {const zu = kn * .62 * (1 - f), z = mix(1, .50, f) * gr; kachel(c, {x, y, w: KW * s, h: KH(s) * s, zahl: `${d.t}`, f: mixc(RED, BG, zu), zc: mixc(WARM, BG, zu * .6), a: Math.min(1, a * 1.7), k: z, glow: .32 * (1 - kn) * (1 - f * .5)}); continue;}
    if (kn < 1) {
      let col = SLATE, na = 0; if (s < 3) for (const h of heiss) {const q = (d.x - h.x) ** 2 + (d.y - h.y) ** 2; if (q < 9000) na += Math.exp(-q / 1500);} na = cl(na) * (1 - f); if (d.wt > 4 && f) col = mixc(SLATE, WARM, f * .8);
      c.fillStyle = rgb(mixc(col, [255, 92, 84], na * .62), (a + na * .25) * (1 - kn)); c.beginPath(); c.arc(x, y, r * (1 - kn * .5), 0, 7); c.fill();
    }
    if (kn > .01) {const px = 7.4 * s; c.save(); c.translate(x, y + px * .36); c.scale(px / 100, px / 100); fnt(c, 600, 100, -.02); c.fillStyle = rgb(d.wt > 4 ? mixc(SLATE, WARM, .55) : SLATE, kn * (d.wt > 4 ? .72 : .62)); c.fillText(`${d.t}`, 0, 0); c.restore();}
  }
  HD.forEach((d, i) => { // leere Plätze der vier gestohlenen Tage
    const a0 = u01(T.klaut + .02 + i * .025, T.klaut + .16 + i * .025, t); if (a0 <= 0 || t > lock[i] + .04 || sp) return; const x = sx(d.x), y = sy(d.y), ww = KW * s, hh = KH(s) * s; if (x < -300 || x > W + 300 || y < -200 || y > H + 200) return;
    const kk = mix(1.7, 1, feder(t - T.klaut - .02 - i * .025, 3, 12)), p = mix(2.6, 3.4, nah), wi = ww - p, hi = hh - p, r = Math.min(ww, hh) * .235, n = 10, U = 2 * (wi + hi) - (8 - 2 * Math.PI) * r;
    c.save(); c.translate(x, y); c.scale(kk, kk); c.setLineDash([U / n * .56, U / n * .44]); c.lineDashOffset = -t * U / n * 1.1; c.lineCap = 'round'; c.lineWidth = p; c.strokeStyle = rgb(WARM, .95 * a0); rr(c, -wi / 2, -hi / 2, wi, hi, r); c.stroke(); c.restore();
  });
  for (const q of [1, 0]) HD.forEach((d, i) => {if (weltTag(i, t)) heldTag(c, i, t, SP, q);}); // gelandete Tage, sobald der Stapel weitergeflogen ist
  // Ränder weich ausblenden: oben unter dem Titel, unten über dem Untertitel, links und rechts beim Zoom
  c.globalCompositeOperation = 'destination-in'; const oben = mix(520, 690, nah), ob = mix(16, 34, nah); let q = c.createLinearGradient(0, 0, 0, H); const st = (y, a) => q.addColorStop(cl(y / H), `rgba(0,0,0,${a})`);
  st(oben - ob, 0); st(oben, 1); st(mix(1338, 1270, nah), 1); st(mix(1378, 1364, nah), 0); c.fillStyle = q; c.fillRect(0, 0, W, H);
  if (nah > .01) {q = c.createLinearGradient(0, 0, W, 0); q.addColorStop(.030, `rgba(0,0,0,${1 - nah})`); q.addColorStop(.125, 'rgba(0,0,0,1)'); q.addColorStop(.86, 'rgba(0,0,0,1)'); q.addColorStop(.985, `rgba(0,0,0,${1 - nah})`); c.fillStyle = q; c.fillRect(0, 0, W, H);}
  c.globalCompositeOperation = 'source-over';
}
const weltTag = (i, t) => i < 2 && t >= [Z.okLos, Z.dezLos][i] + .16 && t < Z.spalten + .25; // ab dann gehört der Tag zur Welt und wird unter dem Titel ausgeblendet
function heldTag(c, i, t, SP, schein) { // Feiertag i an seinem Platz im Kalender, in den Spalten und im Schlussbild
  const d = HD[i], s = C.s; let x = sx(d.x), y = sy(d.y), ww = KW * s, hh = KH(s) * s, nk = oC(u01(lock[i] + .02, lock[i] + .30, t)) * ss(3.6, 6, s), zs = mix(.56, .60, ss(1, 6, s)), name = KLEIN[i], glow = mix(.42, .30, ss(1, 6, s)), ns = .137, r = 0;
  let k = 1 + (i > 1 ? .09 : .14) * stoss(t - lock[i], 3.6, 9) * ss(2, 6, s);
  if (SP) {
    const f = flussK(d, t), g1 = feder(t - (T.woche - .04 + i * .045), 2.6, 16.5), sxx = SP[d.wt][0]; x = mix(mix(x, sxx, f), sxx, cl(g1)); y = mix(mix(y, spY(d), f), [852, 852, 1166, 1166][i], g1); // 1. Mai und 25.12. unter SA, 3.10. und 26.12. unter SO
    ww = mix(mix(ww, 72, f), 220, g1); hh = mix(mix(hh, 50, f), 300, g1); name = MONK[i]; ns = .125; r = mix(Math.min(ww, hh) * .235, 28, cl(g1)); nk = oC(u01(T.woche + .10 + i * .045, T.woche + .36 + i * .045, t)); zs = mix(.56, .50, cl(g1)); glow = mix(.42, .26, cl(g1));
    const pt = t - (T.aufs - .40 + i * .085); if (pt > 0) k *= 1 + .42 * Math.exp(-pt * 7) * Math.sin(Math.PI * cl(pt / .14, 0, .5)) * (1 - cl(g1)); // die vier melden sich nacheinander
    const zu = t - T.woche - .50 - (i % 2) * .05; if (zu > 0) {const z = stoss(zu, 4.2, 8); x -= Math.max(0, z) * 15 - Math.max(0, -z) * 5;} // will heraus, kommt nicht weg
  }
  if (schein) glut(c, x, y, Math.max(ww, hh) * k * 1.35, glow); else kachel(c, {x, y, w: ww, h: hh, zahl: `${d.t}`, name, nk, k, zs, ns, r}); // erst alle Scheine, dann alle Kacheln: kein roter Schleier auf der Nachbarkachel
}

// ---------- Monatsname dockt aus dem Raster in den Titel ----------
function dock(m, t) { // [Weg 0..1, im Raster unsichtbar 0/1, Beginn]
  const i = m === 4 ? 0 : m === 9 ? 1 : m === 11 ? 2 : -1; if (i < 0) return [0, 0, 0];
  const a = [Z.zoom + .10, Z.okLos + .12, Z.dezLos + .14][i], b = lock[i] + [-.10, -.02, -.10][i], e = [Z.okLos + .30, Z.dezLos + .30, Z.raus + .30][i]; return [eIO(u01(a, b, t)), t >= a && t < e ? 1 : 0, a, eIO(u01(a, a + (b - a) * .62, t))];
}

// ---------- der Stapel: vier Tage in einer Hand ----------
const MARKE = [84 + 92, 954], an = i => T.klaut + .43 + i * .055; // Marke in der Meldung, Ankunft der Tage
const HANG = [[560, 700], [300, 1080], [640, 1130], [800, 880]];
function stapelLage(t) { // Bildschirmlage des fliegenden Stapels
  const seg = t < Z.okLos ? 0 : t < Z.dezLos ? 1 : 2, d = HD[seg], a = [Z.zoom, Z.okLos, Z.dezLos][seg], l = lock[seg], tx = sx(d.x), ty = sy(d.y);
  const von = seg === 0 ? MARKE : [seg === 1 ? SAX : SOX, 772], hx = 190, hy = [800, 812, 952][seg], k1 = eIO(u01(a, l - .20, t)), k2 = eSchub(u01(l - .26, l, t));
  const x = mix(mix(von[0], hx, k1), tx, k2), y = mix(mix(von[1], hy, k1) - Math.sin(Math.PI * k1) * (seg === 0 ? 40 : -70), ty, k2); return {x, y, seg, k1, k2, a, l};
}
function held(t) {
  const c = g;
  // 1) im Raster: antippen, wackeln, herausspringen, in die Marke fliegen
  HD.forEach((d, i) => {
    if (t > an(i)) return; const x0 = sx(d.x), y0 = sy(d.y), tt = tippT[i], kl = T.klaut + i * .025, u = t - tt; let x = x0, y = y0, k = 1, rot = 0, sel = 0;
    k += -.26 * ss(-.10, -.01, u) * (1 - ss(0, .05, u)); if (u > 0) {const fs = feder(u, 3.6, 11); k += .80 * fs; if (i > 1) x += (i === 2 ? -19 : 11) * feder(t - tippT[2], 3.6, 11) * (1 - ss(kl - .02, kl + .1, t)); sel = cl(u / .08); rot = .15 * Math.sin(2 * Math.PI * 8.5 * u + i * 1.7) * ss(.10, .22, u) * (1 - ss(kl - .10, kl - .02, t));}
    k -= .55 * ss(kl - .11, kl - .01, t) * (1 - ss(kl - .01, kl + .05, t)); // Anlauf: kurz zusammenziehen
    if (t > kl) {
      const b = u01(kl, an(i), t), e = b < .5 ? .5 * oC(b * 2) : .5 + .5 * iQ(b * 2 - 1) ** 1.25, [hx, hy] = HANG[i], qx = 2 * hx - (x0 + MARKE[0]) / 2, qy = 2 * hy - (y0 + MARKE[1]) / 2, m = 1 - e;
      x = m * m * x + 2 * m * e * qx + e * e * MARKE[0]; y = m * m * y0 + 2 * m * e * qy + e * e * MARKE[1]; k = mix(1.6, 4.3, oC(b * 2.2)) * mix(1, .92, iC(b * 2 - 1)); rot = (i % 2 ? -1 : 1) * .16 * Math.sin(Math.PI * cl(b * 1.1)) * (1 - iC(b));
    }
    kachel(c, {x, y, w: KW, h: 31, zahl: `${d.t}`, k, rot, glow: mix(.42, .30, u01(kl, kl + .2, t))});
    if (sel && t < kl + .06) {c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.strokeStyle = rgb(WARM, sel * (1 - u01(kl, kl + .06, t))); c.lineWidth = 2; rr(c, -19.5, -18.5, 39, 37, 10); c.stroke(); c.restore();}
    const ring = u01(0, .42, u); // jedes Antippen läuft als Ring aus
    if (ring > 0 && ring < 1) {c.strokeStyle = rgb(WARM, .55 * (1 - ring) ** 1.5); c.lineWidth = mix(5, 1, ring); c.beginPath(); c.arc(x0, y0, 24 + 62 * oC(ring), 0, 7); c.stroke();}
  });
  if (t < T.klaut + .10) { // die unsichtbare Hand: ein heller Berührungspunkt läuft über die vier Tage
    const P = [[820, 1090, -.12], ...HD.map((d, i) => [sx(d.x), sy(d.y), tippT[i]]), [sx(HD[3].x) - 40, sy(HD[3].y) - 90, T.klaut + .10]]; let i = 0; while (i < P.length - 2 && t > P[i + 1][2] + .015) i++;
    const a = P[i], b = P[i + 1], e = eIO(u01(a[2] + .015, b[2] - .005, t)), druck = Math.max(...tippT.map(q => Math.exp(-(((t - q) / .030) ** 2)))), al = .40 * (1 - ss(T.klaut - .02, T.klaut + .09, t)), rad = mix(38, 26, druck);
    c.fillStyle = rgb(WARM, al * mix(.75, 1.15, druck)); c.beginPath(); c.arc(mix(a[0], b[0], e), mix(a[1], b[1], e) - Math.sin(Math.PI * e) * 24, rad, 0, 7); c.fill();
  }
  // 2) Systemhinweis: die Marke zählt die Tage, daraus klappt die Meldung auf
  const mz = Z.zoom - .02, zu = iC(u01(mz - .20, mz, t));
  if (t > an(0) && t < Z.zoom) {
    const n = [0, 1, 2, 3].filter(i => t >= an(i)).length, auf = feder(t - an(1), 2.6, 12), bw = mix(mix(184, 800, auf), 150, zu), bh = mix(mix(150, 184, cl(auf)), 140, zu), x = 84, y = MARKE[1] - bh / 2, nz = T.vier + .52, schuettel = 15 * stoss(t - nz, 7.5, 8.5);
    const da = ss(an(1) - .01, an(1) + .05, t) * (1 - ss(mz - .05, mz, t)); c.save(); c.translate(schuettel, 0);
    if (da > 0) {
      c.save(); c.globalAlpha = da; c.shadowColor = 'rgba(2,5,10,.55)'; c.shadowBlur = 60; c.shadowOffsetY = 24; c.fillStyle = rgb(WARM); rr(c, x, y, bw, bh, 52); c.fill(); c.restore();
      c.save(); rr(c, x, y, bw, bh, 52); c.clip(); const tx = 282, k1 = u01(an(1) + .10, an(1) + .42, t), k2 = u01(nz - .02, nz + .26, t), k0 = u01(an(1) + .18, an(1) + .50, t); c.globalAlpha = da * (1 - zu); c.textAlign = 'left'; c.textBaseline = 'alphabetic';
      c.save(); c.beginPath(); c.rect(tx - 10, y + 24, 620, 78); c.clip(); fnt(c, 800, 68, -.018); c.fillStyle = rgb(BG); c.fillText('Feiertage entfernt', tx + kante('F', 800, 68) - zu * 60, y + 86 + (1 - oQ(k1)) * 84); c.restore();
      c.save(); c.beginPath(); c.rect(tx - 10, y + 102, 620, 52); c.clip(); fnt(c, 600, 37, 0); c.fillStyle = rgb(mixc(SLATE, BG, .52)); c.fillText('Rückgängig machen', tx + kante('R', 600, 37), y + 140 + (1 - oQ(k0)) * 46 - eIO(k2) * 46); c.fillStyle = rgb(RED); c.fillText('Rückgängig nicht möglich', tx + kante('R', 600, 37), y + 140 + (1 - eIO(k2)) * 46); c.restore();
      const bl = 566, bk = 1 - ss(0, 1, u01(an(1) + .30, mz - .16, t)) * .98, ba = ss(an(1) + .24, an(1) + .42, t) * (1 - zu); c.globalAlpha = da * ba; c.fillStyle = rgb(BG, .10); rr(c, tx, y + 159, bl, 5, 2.5); c.fill(); c.fillStyle = rgb(RED); rr(c, tx, y + 159, bl * bk, 5, 2.5); c.fill(); c.globalAlpha = 1; // Restzeit der Meldung läuft ab
      const tp = t - nz + .02, pp = ss(-.10, -.02, tp) * (1 - ss(.02, .16, tp)); if (pp > 0) {c.fillStyle = rgb(BG, .16 * pp); c.beginPath(); c.arc(460, y + 126, mix(64, 44, ss(-.1, 0, tp)), 0, 7); c.fill();}
      c.restore();
    }
    const lt = an(n - 1), pu = 1 + .20 * Math.exp(-(t - lt) * 16) * Math.cos((t - lt) * 34) * (n < 4 ? .8 : 1.25), gr = mix(136, 132, zu); // Marke mit laufender Zahl
    kachel(c, {x: MARKE[0], y: MARKE[1], w: gr, h: gr, zahl: `${n}`, alt: n > 1 ? `${n - 1}` : null, rk: n > 1 ? eIO(u01(lt, lt + .10, t)) : 1, k: pu, zs: .64, glow: .34 * (1 - da)}); c.restore();
  }
  // 3) der Stapel fliegt mit der Kamera und legt an jedem Halt einen Tag ab
  if (t < Z.zoom) return;
  lock.forEach((l, i) => {const u = t - l; if (u > 0 && u < .5 && C.s > 5) {const q = u / .5, d = HD[i], p = 10 + 74 * oC(q); c.strokeStyle = rgb(WARM, .7 * (1 - q) ** 2); c.lineWidth = mix(6, 1, q); rr(c, sx(d.x) - 132 - p, sy(d.y) - 98 - p, 264 + 2 * p, 196 + 2 * p, 46 + p); c.stroke();}});
  const gel = i => t >= lock[i], TON = j => mixc(RED, BG, .24 + j * .15), L = stapelLage(t);
  if (t < lock[L.seg]) { // unterwegs
    const {seg, k1, k2, x, y} = L, gr = mix(1, .74, Math.sin(Math.PI * cl(k1 * .5)) * (1 - k2)), kk = seg ? 1 : k1, ww = mix(132, KW * S8, kk) * gr, hh = mix(132, 24.4 * S8, kk) * gr, rest = 3 - seg, auff = seg ? 1 : oC(u01(Z.zoom, Z.zoom + .22, t));
    const v = (stapelLage(t + .006).x - stapelLage(t - .006).x) / .012, qx = 1 + cl(Math.abs(v) / 9000, 0, .22); glut(c, x, y, ww * 1.4, .34);
    for (let j = rest; j > 0; j--) kachel(c, {x: x + j * 11 * auff * ww / 252 - cl(v / 9000, -1, 1) * 16 * j, y: y - j * 13 * auff * hh / 188, w: ww, h: hh, qx, f: TON(j)});
    kachel(c, {x, y, w: ww, h: hh, zahl: `${[1, 3, 25][seg]}`, alt: seg ? null : '4', rk: seg ? 1 : eIO(u01(Z.zoom + .10, Z.zoom + .34, t)), qx, qy: 1 / qx, zs: seg ? .60 : mix(.64, .60, k1), k: 1 + (seg ? .05 * Math.sin(Math.PI * u01(L.a, L.a + .3, t)) : 0)});
  }
  HD.forEach((d, i) => { // gelandet, der Rest des Stapels steckt noch dahinter
    if (!gel(i) || weltTag(i, t) || !(i < 2 ? t < [Z.okLos, Z.dezLos][i] : i === 2 && t < T.dez2 - .22)) return; const x = sx(d.x), y = sy(d.y), ww = KW * C.s, hh = KH(C.s)*C.s, k = 1 + (i > 1 ? .09 : .14) * stoss(t - lock[i], 3.6, 9);
    for (let j = 3 - i; j > 0; j--) kachel(c, {x: x + j * 11 * ww / 252, y: y - j * 13 * hh / 188, w: ww, h: hh, k, f: TON(j)});
  });
  if (t >= T.dez2 - .22 && t < T.dez2) {const u = u01(T.dez2 - .22, T.dez2, t), e = eHop(u), a = HD[2], b = HD[3], x = mix(sx(a.x) + 11, sx(b.x), e), y = mix(sy(a.y) - 13, sy(b.y), e) - Math.sin(Math.PI * e) * 74; kachel(c, {x, y, w: KW * C.s, h: KH(C.s)*C.s, zahl: '26', zs: .60, f: mixc(TON(1), RED, ss(0, .4, u)), rot: .07 * Math.sin(Math.PI * e), glow: .3 * u});}
  const SP = t > Z.spalten - .05 ? spalten(t) : null; for (const q of [1, 0]) HD.forEach((d, i) => {if (gel(i) && !weltTag(i, t)) heldTag(c, i, t, SP, q);});
}

// ---------- Kopfzeile der Wochentage ----------
function kopf(t) {
  const c = g, s = C.s, zeig = ss(4.6, 7.2, s); c.textAlign = 'center'; c.textBaseline = 'alphabetic';
  if (zeig > .01) {
    const seg = t < Z.okLos + .3 ? 0 : t < Z.dezLos + .3 ? 1 : 2, m = [4, 9, 11][seg], Lx = t < lock[seg] ? stapelLage(t).x : -999;
    for (let i = 3; i < 7; i++) {
      const x = sx(BL[m].x + PX * (i + .5)), rand = ss(30, 130, x) * (1 - ss(1010, 1060, x)); if (rand <= 0) continue;
      let h = i > 4 ? ss(lock[seg] - .45, lock[seg] - .1, t) * .45 : 0; HD.forEach((d, j) => {if (d.m === m && d.wt === i) h = Math.max(h, feder(t - lock[j] + .03, 3, 9));}); h = Math.max(h, Math.exp(-(((x - Lx) / 120) ** 2)) * .7);
      const px = 46 * (1 + .16 * cl(h, 0, 1.3)); c.save(); c.globalAlpha = zeig * rand; c.translate(x, 616); c.scale(px / 100, px / 100); fnt(c, 800, 100, .01); c.fillStyle = rgb(mixc(SLATE, WARM, cl(h))); c.fillText(WT[i], 0, 0); c.restore();
    }
  }
  if (t > Z.spalten) {
    const SP = spalten(t), k = cl(feder(t - T.woche + .06, 2.5, 11), 0, 1.2);
    for (let i = 0; i < 7; i++) {
      const e = u01(Z.spalten + .22 + i * .035, Z.spalten + .56 + i * .035, t); if (e <= 0) continue; const [x, b] = SP[i], we = i > 4, px = we ? mix(38, 80, k) : mix(38, 29, k);
      c.save(); c.beginPath(); c.rect(x - b / 2 - 10, KOPF(t) - 76, b + 20, 86); c.clip(); c.translate(x, KOPF(t) + (1 - oQ(e)) * 80); c.scale(px / 100, px / 100); fnt(c, 800, 100, .005); c.fillStyle = rgb(we ? mixc(SLATE, WARM, mix(.55, 1, cl(k))) : SLATE, .95); c.fillText(WT[i], 0, 0); c.restore();
    }
  }
}
function baender(t) { // Spaltenlinien und Licht unter SA und SO
  if (t < Z.spalten) return; const c = g, SP = spalten(t), k = cl(feder(t - T.woche + .06, 2.5, 11), 0, 1.15), y0 = SPO(t);
  for (let i = 0; i < 7; i++) {
    const [x, b] = SP[i], e = oQ(u01(Z.spalten + .18 + i * .04, Z.spalten + .70 + i * .04, t)); if (e <= 0) continue; const h = (SPU - y0) * e;
    if (i > 4) {const a = mix(.06, .155, k) + (t > T.woche ? .10 * Math.exp(-(t - T.woche) * 7) : 0), q = c.createLinearGradient(0, y0, 0, SPU); q.addColorStop(0, rgb(WARM, a)); q.addColorStop(1, rgb(WARM, a * .28)); c.fillStyle = q; rr(c, x - b / 2 + 3, y0, b - 6, h, mix(8, 38, cl(k))); c.fill();}
    else {const a = .05 * (1 - cl(k)); if (a > .003) {c.fillStyle = rgb(SLATE, a); rr(c, x - b / 2 + 3, y0, b - 6, h, 8); c.fill();} if (k > .02) {const su = Math.exp(-(((t - T.woche - .44 - i * .075) / .085) ** 2)); if (su > .01) {c.fillStyle = rgb(WARM, .13 * su); rr(c, x - b / 2 + 4, y0, b - 8, h, 16); c.fill();} c.strokeStyle = rgb(mixc(SLATE, WARM, su * .7), (.42 + .4 * su) * cl(k)); c.lineWidth = 2; rr(c, x - b / 2 + 4, y0, b - 8, h, 16); c.stroke();}}
  }
}

// ---------- Titel, Untertitel, Quelle ----------
const DAT = [['1.', 'Mai', 'Samstag', 4], ['3.', 'Oktober', 'Sonntag', 9], ['25.', 'Dezember', 'Samstag', 11]], DENDE = [Z.okLos + .10, Z.dezLos + .10, Z.raus + .08];
const UT = [[-1, 2.62, ['Der Kalender klaut dir', '4 Feiertage.']], [2.80, T.fallen - .06, ['Der 1. Mai, der 3. Oktober', 'und beide Weihnachtstage']], [T.fallen - .06, 99, ['fallen 2027', 'aufs Wochenende.']]];
function monatsflug(t) { // fliegt hinter der roten Kachel und nie über den Untertitel
  const c = g; DAT.forEach(([z, mo, , m], i) => {
    const [k, , a, kx] = dock(m, t); if (t < a || k >= 1) return; const px = mix(24 * C.s, TP, k), xM = 84 + kante(z, 800, TP) + breite(z + ' ', 800, TP, TL), y = mix(sy(BL[m].y + 19), BL1, k);
    c.save(); c.globalAlpha = mix(.74, 1, k) * (i ? cl((t - a) / .06) * (1 - ss(1180, 1330, y)) : 1); c.translate(mix(sx(BL[m].x), xM, kx), y); c.scale(px / 100, px / 100); fnt(c, 800, 100, TL); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = rgb(WARM); c.fillText(mo, kante(mo, 800, 100), 0); c.restore();
  });
}
function texte(t) {
  const c = g, weiss = rgb(WARM), matt = rgb(mixc(SLATE, WARM, .42)), o0 = Z.zoom - .06;
  zeile(c, '2027 fehlen dir', 84, BL1, TP, 800, TL, 1, u01(o0, o0 + .26, t), weiss); zeile(c, '4 Feiertage', 84, BL2, TP, 800, TL, 1, u01(o0 + .05, o0 + .31, t), weiss);
  DAT.forEach(([z, mo, wt, m], i) => { // Zahl und Wochentag rollen herein, der Monatsname fliegt aus dem Raster dazu
    const [k, , a] = dock(m, t), o = u01(DENDE[i], DENDE[i] + .22, t), o2 = u01(DENDE[i] + .04, DENDE[i] + .26, t); if (t < a || o2 >= 1) return;
    const l = lock[i], xM = 84 + kante(z, 800, TP) + breite(z + ' ', 800, TP, TL), ein = u01(l - .34, l - .04, t), ein2 = u01(l - .10, l + .22, t), kz = i === 2 ? T.dez2 - .16 : 99;
    if (t < kz) {zeile(c, z, 84, BL1, TP, 800, TL, ein, o, weiss); zeile(c, wt, 84, BL2, TP, 800, TL, ein2, o2, matt);} else {wechsel(c, '25.', '26.', 84, BL1, TP, 800, TL, t, kz, weiss, o); wechsel(c, 'Samstag', 'Sonntag', 84, BL2, TP, 800, TL, t, kz + .02, matt, o2);}
    if (k >= 1) zeile(c, mo, xM, BL1, TP, 800, TL, 1, o, weiss);
  });
  const a = Z.titel2; zeile(c, 'Mehr als 4', 84, BL1, TP, 800, TL, u01(a, a + .42, t), 0, weiss); zeile(c, 'trifft es nie', 84, BL2, TP, 800, -.022, u01(a + .06, a + .48, t), 0, weiss); zeile(c, 'bundesweit, in keinem Jahr', 84, 540, 42, 600, .006, u01(a + .16, a + .6, t), 0, matt);
  for (const [ua, b, z] of UT) if (t >= ua && t < b) {c.globalAlpha = Math.min(ua > 0 && ua < 4 ? cl((t - ua) / .1) : 1, b < 4 ? cl((b - t) / .12) : 1); fnt(c, 600, 48, .006); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = weiss; z.forEach((q, i) => c.fillText(q, 84 + kante(q, 600, 48), 1435 + i * 58)); c.globalAlpha = 1;}
  fnt(c, 600, 24, .012); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = rgb(mixc(SLATE, WARM, .35), .92); c.fillText('ADAC, 21.08.2026 · bundesweite Feiertage', 84 + kante('A', 600, 24), 1557);
}

// ---------- ein Zeitpunkt ----------
function male(t) {
  C = cam(t); const tief = ss(an(0) - .12, an(1) + .16, t) * (1 - ss(Z.zoom - .20, Z.zoom + .10, t)); welt(t);
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.setLineDash([]); g.clearRect(0, 0, W, H);
  g.save(); g.globalAlpha = (1 - .58 * tief) * (1 - .38 * ss(T.klaut - .62, T.klaut - .2, t) * (1 - ss(an(0) - .12, an(1) + .16, t))); if (tief > .02) {g.filter = `blur(${(7 * tief).toFixed(2)}px)`; const q = 1 - .035 * tief; g.translate(484, 954); g.scale(q, q); g.translate(-484, -954);} g.drawImage(w.canvas, 0, 0); g.restore();
  baender(t); monatsflug(t); held(t); kopf(t); texte(t);
}
const LP = [[0, 540, 900, .55], [Z.zoom, 420, 950, .8], [T.mai, 470, 800, 1], [T.okt, 700, 800, 1], [T.dez, 560, 980, 1], [T.jahr + .3, 484, 950, .6], [T.woche, 644, 960, 1.15], [T.ende + 1, 644, 960, 1.15]];
function licht(t) {let i = 0; while (i < LP.length - 2 && t > LP[i + 1][0]) i++; const a = LP[i], b = LP[i + 1], k = ss(a[0], b[0], t); return [1, 2, 3].map(j => mix(a[j], b[j], k));} // weiches Licht im Hintergrund folgt dem Hauptmotiv

// ---------- WebGL: Teilbilder in linearem Licht mitteln, Hintergrund, Randabdunklung, Körnung ----------
const gl = document.getElementById('c').getContext('webgl2', {alpha: false, antialias: false, preserveDrawingBuffer: true}); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
const VS = `#version 300 es
in vec2 p; out vec2 v; void main(){v=p*.5+.5; gl_Position=vec4(p,0.,1.);}`;
function prog(fs) {const P = gl.createProgram(); for (const [a, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {const q = gl.createShader(a); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); gl.attachShader(P, q);} gl.bindAttribLocation(P, 0, 'p'); gl.linkProgram(P); return P;}
const PA = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform vec3 L; uniform float n;
void main(){vec2 q=vec2(v.x*1080.,(1.-v.y)*1920.); vec3 top=vec3(.071,.098,.140), un=vec3(.028,.040,.060); vec3 g=mix(top,un,smoothstep(0.,1.,q.y/1920.));
 float d=length((q-L.xy)*vec2(1.,.72))/760.; g+=vec3(.040,.054,.076)*L.z*exp(-d*d*1.6); vec2 z=v-.5; g*=1.-.30*smoothstep(.28,.75,length(z*vec2(.86,1.))); vec4 c=texture(b,v); vec3 r=g*(1.-c.a)+c.rgb; o=vec4(pow(max(r,0.),vec3(2.2))/n,1.);}`);
const PB = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform float s;
float h(vec3 p){p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z);}
void main(){vec3 c=pow(texture(b,v).rgb,vec3(1./2.2)); vec2 f=floor(gl_FragCoord.xy); float n=h(vec3(f,s))+h(vec3(f+17.,s+3.))-1.; c+=n*.0125*(1.-.55*dot(c,vec3(.33))); o=vec4(c,1.);}`);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function tex(int, ty) {const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, int, W, H, 0, gl.RGBA, ty, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t;}
const tB = tex(gl.RGBA8, gl.UNSIGNED_BYTE), tA = tex(gl.RGBA32F, gl.FLOAT), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tA, 0);
gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
const uL = gl.getUniformLocation(PA, 'L'), uN = gl.getUniformLocation(PA, 'n'), uS = gl.getUniformLocation(PB, 's'), arg = new URLSearchParams(location.search), N0 = +(arg.get('n') || 16), OFFEN = .011; // Teilbilder und Belichtungszeit (rund 200° bei 50 Bildern/s)
window.setT = (t, n = N0) => {
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (let i = 0; i < n; i++) {
    const q = Math.max(0, t + (n > 1 ? ((i + .5) / n - .5) * OFFEN : 0)); male(q); gl.useProgram(PA); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(uN, n);
    gl.bindTexture(gl.TEXTURE_2D, tB); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, g.canvas); gl.uniform3f(uL, ...licht(q)); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(PB); gl.uniform1f(uS, Math.round(t * 50) % 97 + 1); gl.bindTexture(gl.TEXTURE_2D, tA); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); return true;
};
const FS = await Promise.all([600, 800].map(q => document.fonts.load(`${q} 48px "Inter Tight"`, 'Aäöüß„123'))); if (FS.some(q => !q.length)) throw new Error('Schrift fehlt');
setT(+(arg.get('t') || 0)); window.ready = true;
if (arg.has('spiel')) {const t0 = performance.now(), f = () => {setT(((performance.now() - t0) / 1000) % T.ende, 1); requestAnimationFrame(f);}; f();}
