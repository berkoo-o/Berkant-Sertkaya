// Stiltest „Landkarte als 2D-Motion“ (Was wäre, wenn Deutschland aus der NATO austritt?), Karte in nato_3_karte_geo.js
//   Seite: ?t=<s> Standbild, &spiel läuft von selbst, &n=<Teilbilder>. window.setT(t, n) zeigt jedes Bild nur aus t berechnet.
import {textebene} from '../schrift/schrift.js';
import {karte, vek, gross, km} from './nato_3_karte_geo.js';
const W = 1080, H = 1920, IVORY = [248, 241, 227], TINTE = [20, 30, 46], arg = new URLSearchParams(location.search);
const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, u01 = (a, b, x) => cl((x - a) / (b - a)), mixc = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
function bez(x1, y1, x2, y2) {const T = new Float64Array(1025); for (let j = 0; j <= 1024; j++) {const x = j / 1024; let a = 0, b = 1, m = 0; for (let i = 0; i < 26; i++) {m = (a + b) / 2; if (3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3 < x) a = m; else b = m;} T[j] = 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3;} T[0] = 0; T[1024] = 1; return x => {if (x <= 0) return 0; if (x >= 1) return 1; const q = x * 1024, i = q | 0; return T[i] + (T[i + 1] - T[i]) * (q - i);};}
const eAus = x => 1 - (1 - cl(x)) ** 3, eRuck = bez(.30, 0, .08, 1), eZoom = bez(.42, 0, .32, 1), eFlug = bez(.58, 0, .44, 1), eRoll = bez(.5, 0, .15, 1);

// ---- Zeiten ----
const T = {ruck: [.05, .83], farbe: [.32, 1.22], zahl: [1.46, 1.92], leer: [2.98, 3.24], brief: [3.34, 3.72], zoom: [3.52, 6.36], flug: [3.80, 6.36], bruessel: 3.86, an: 6.30};
const SO = 'NATO-Vertrag, Artikel 13 · Gedankenspiel, Modell vereinfacht';
const setOv = textebene({
  TITEL: [['t', -1, 3.2, 'Deutschland<br>ohne NATO?'], ['t', 3.40, 99, 'Ein Schreiben<br>nach Washington']],
  SUB: [[-1, 3.3, 'Was wäre, wenn Deutschland | aus der NATO austritt?'], [3.5, 99, 'Rechtlich würde ein einziges | Schreiben nach Washington genügen.']], QUELLEN: [[-1, SO]]});

// ---- Karte und Kamera ----
const K = await karte(), BERLIN = vek(13.40, 52.52), BRUESSEL = vek(4.35, 50.85), WASH = vek(-77.04, 38.90), MITTE = vek(10.4, 51.25);
const S0 = .575, S1 = .0985, C0 = MITTE, C1 = gross(BERLIN, WASH, .5), STRECKE = km(BERLIN, WASH);
function kamera(t) {
  const e = eZoom(u01(...T.zoom, t)), s = Math.exp(mix(Math.log(S0) + .020 * Math.min(t, 6), Math.log(S1), e)), q = 1 / S0, w = cl((1 / s - q) / (1 / S1 - q)); // Mitte so mitgeführt, dass es ein reiner Zoom um einen festen Punkt ist
  return {s, e, c: w > 0 ? gross(C0, C1, w) : C0, x: mix(556, 541, w), y: mix(958, 930, w)};}
const QN = (() => {const a = BERLIN, b = WASH, n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], l = Math.hypot(...n); return n.map(v => v / l);})(); // Pol des Großkreises Berlin–Washington (zeigt nach Süden)
const BOGEN = .030, weg = u => {const v = gross(BERLIN, WASH, u), a = BOGEN * Math.sin(Math.PI * u) , w = v.map((x, i) => x + QN[i] * a), l = Math.hypot(...w); return w.map(x => x / l);};

const mach = (w = W, h = H) => {const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high'; return q;}, g = mach();
const fnt = (c, wt, px, ls = 0) => {c.font = `${wt} ${px}px "Inter Tight"`; c.letterSpacing = `${(ls * px).toFixed(3)}px`;};
const text = (c, s, x, y, wt, px, f, al = 'left', ls = 0) => {fnt(c, wt, px, ls); c.textAlign = al; c.textBaseline = 'alphabetic'; c.fillStyle = f; c.fillText(s, x, y);};
const breite = (s, wt, px, ls = 0) => {g.save(); fnt(g, wt, px, ls); const w = g.measureText(s).width; g.restore(); return w;};
const verlauf = (c, x0, y0, x1, y1, ...f) => {const q = c.createLinearGradient(x0, y0, x1, y1); f.forEach((v, i) => q.addColorStop(i / (f.length - 1), v)); return q;};
const LAENDER = [['Frankreich', 2.4, 47.1, 1], ['Polen', 19.4, 52.0, 1], ['Tschechien', 16.10, 49.62, 1], ['Österreich', 14.66, 47.30, 0], ['Schweiz', 8.15, 46.72, 0], ['Ungarn', 19.3, 47.1, 1]];

function kuvert(c, x, y, k, w, a) { // Rückseite eines Briefumschlags, 112 × 76
  if (k <= 0 || a <= 0) return; const B = 112, h = 76, r = 7; c.save(); c.translate(x, y); c.rotate(w); c.scale(k, k); c.globalAlpha *= a;
  c.save(); c.shadowColor = 'rgba(2,7,16,.62)'; c.shadowBlur = 26; c.shadowOffsetY = 15; c.fillStyle = '#fffaf0'; c.beginPath(); c.roundRect(-B / 2, -h / 2, B, h, r); c.fill(); c.restore();
  c.save(); c.beginPath(); c.roundRect(-B / 2, -h / 2, B, h, r); c.clip(); c.fillStyle = verlauf(c, 0, -h / 2, 0, h / 2, '#fffdf7', '#ece3d1'); c.fillRect(-B / 2, -h / 2, B, h);
  c.lineWidth = 1.8; c.strokeStyle = 'rgba(96,82,58,.42)'; c.beginPath(); c.moveTo(-B / 2, h / 2); c.lineTo(-9, 3); c.moveTo(B / 2, h / 2); c.lineTo(9, 3); c.stroke(); // untere Falze
  c.save(); c.shadowColor = 'rgba(70,56,32,.55)'; c.shadowBlur = 7; c.shadowOffsetY = 3; c.fillStyle = verlauf(c, 0, -h / 2, 0, 12, '#fffefa', '#f6eedf'); c.beginPath(); c.moveTo(-B / 2 - 2, -h / 2 - 2); c.lineTo(-6, 9); c.quadraticCurveTo(0, 14, 6, 9); c.lineTo(B / 2 + 2, -h / 2 - 2); c.closePath(); c.fill(); c.restore(); c.restore();
  c.lineWidth = 2; c.strokeStyle = 'rgba(28,40,60,.55)'; c.beginPath(); c.roundRect(-B / 2, -h / 2, B, h, r); c.stroke();
  c.fillStyle = '#2f5f9e'; c.beginPath(); c.arc(0, 8, 9.5, 0, 7); c.fill(); c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 1.5; c.beginPath(); c.arc(0, 8, 6, 0, 7); c.stroke(); // Siegel
  c.restore();}
function punkt(c, [x, y], r, farbe, ring, a) {if (a <= 0) return; c.save(); c.globalAlpha *= a; c.shadowColor = 'rgba(2,7,16,.7)'; c.shadowBlur = 10; c.fillStyle = ring; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.shadowColor = 'transparent'; c.fillStyle = farbe; c.beginPath(); c.arc(x, y, r * .56, 0, 7); c.fill(); c.restore();}
function schrift(c, s, x, y, wt, px, f, al, a, ls = 0) {if (a <= 0) return; c.save(); c.globalAlpha *= a; c.shadowColor = 'rgba(3,9,20,.75)'; c.shadowBlur = 12; c.shadowOffsetY = 1; text(c, s, x, y, wt, px, f, al, ls); c.restore();}

// ---- Die Karte entsteht einmal je Bild (Flächen als Masken, Kanten und Schatten daraus); die Teilbilder für die Bewegungsunschärfe zoomen und schieben die fertigen Ebenen ----
const E = {}, eb = n => {const c = E[n] || (E[n] = mach()); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.filter = 'none'; c.clearRect(0, 0, W, H); c.lineJoin = c.lineCap = 'round'; return c;};
const maske = (n, p, lage) => {const c = eb(n); lage?.(c); c.fillStyle = '#fff'; c.fill(p, 'evenodd'); return c.canvas;};
const toenen = (m, f, n = 'tmp') => {const c = eb(n); c.drawImage(m, 0, 0); c.globalCompositeOperation = 'source-in'; c.fillStyle = f; c.fillRect(0, 0, W, H); return c.canvas;};
const weich = (c, m, f, blur, dx = 0, dy = 0) => {const q = toenen(m, f); c.save(); c.filter = `blur(${blur.toFixed(2)}px)`; c.drawImage(q, dx, dy); c.restore();};
let ORTE = null; const mitte = t => {const z = zustand(t), [x, y] = K.p(BERLIN); ORTE = {B: [z.gm[0] + (x - z.gm[0]) * z.dz, z.gm[1] - z.hub + (y - z.gm[1]) * z.dz], X: K.p(BRUESSEL), W: K.p(WASH)};}; // Städte und ihre Namen ohne Bewegungsunschärfe, damit sie auch während der Fahrt lesbar bleiben
let Z = null; // Zustand des Bildes, aus dem die Ebenen stammen

function zustand(t) {
  const k = kamera(t); K.blick(k.c, k.s, k.x, k.y); const gr = k.s / S0, ruck = eRuck(u01(...T.ruck, t)), heben = ruck * (1 + .045 * Math.sin(Math.PI * u01(.45, 1.15, t)) * (t < 1.15)) + .05 * ss(1.0, 3.6, t);
  return {t, k, s: k.s, gr, dick: Math.max(.42, gr ** .62), heben, hub: 104 * gr * heben, dz: 1 + .035 * heben, farbe: u01(...T.farbe, t), spalt: ss(.06, .24, t), gm: K.p(MITTE)};}

function ebenen(t) {
  const z = Z = zustand(t), {k, gr, dick, heben, hub, dz, farbe, spalt, gm} = z, wand = 10 * dick;
  const pR = K.pfad(K.F.rest), pB = K.pfad(K.F.bund), pD = K.pfad(K.F.de), pI = K.pfad(K.F.innen, true), pRl = K.pfad(K.F.rest, true);
  const lage = c => {c.translate(gm[0], gm[1] - hub); c.scale(dz, dz); c.translate(-gm[0], -gm[1]);};
  const mR = maske('mR', pR), mB = maske('mB', pB), mD = maske('mD', pD), cA = eb('mA'); cA.drawImage(mB, 0, 0); cA.drawImage(mD, 0, 0); const mA = cA.canvas, c = eb('karte');

  // Meer: heller Saum an den Küsten, Gradnetz
  weich(c, mA, 'rgba(96,150,216,.40)', 46 * dick); weich(c, mR, 'rgba(84,112,150,.26)', 40 * dick); weich(c, mA, 'rgba(126,176,236,.34)', 12 * dick);
  const fein = ss(.26, .42, k.s); c.lineWidth = 1.4; c.strokeStyle = `rgba(150,184,226,${.14 * fein})`; if (fein > 0) c.stroke(K.netz(5)); c.strokeStyle = `rgba(150,184,226,${.14 * (1 - fein)})`; if (fein < 1) c.stroke(K.netz(15));

  // übrige Länder: Schiefer, ohne innere Grenzen; leere Form
  weich(c, mR, 'rgba(1,5,13,.35)', 9 * dick, 0, 6 * dick); c.drawImage(toenen(mR, verlauf(c, 0, 200, 0, 1700, '#404f68', '#303d52')), 0, 0); c.strokeStyle = 'rgba(160,182,212,.20)'; c.lineWidth = 1.5 * dick; c.stroke(pRl);
  c.drawImage(toenen(mD, verlauf(c, 0, gm[1] - 260 * gr, 0, gm[1] + 260 * gr, '#0a1424', '#14243c')), 0, 0);
  if (spalt > 0) {const n = eb('schraff'), a = 17 * gr; n.lineWidth = 2.2 * dick; n.strokeStyle = `rgba(150,192,240,${.34 * spalt * ss(.12, .3, gr)})`; n.beginPath(); if (gr > .13) for (let x = -34; x <= 34; x++) {n.moveTo(gm[0] + x * a - 300 * gr, gm[1] + 300 * gr); n.lineTo(gm[0] + x * a + 300 * gr, gm[1] - 300 * gr);} n.stroke(); n.globalCompositeOperation = 'destination-in'; n.drawImage(mD, 0, 0); c.drawImage(n.canvas, 0, 0);}

  // Bündnis: Schatten, Kante, Oberseite, innere Grenzen
  weich(c, spalt < 1 ? mA : mB, 'rgba(1,5,13,.55)', 15 * dick, 0, 17 * dick); if (spalt > 0) weich(c, mB, `rgba(1,5,13,${.55 * spalt})`, 8 * dick, 2, 14 * dick);
  for (let i = Math.ceil(wand); i >= 1; i--) c.drawImage(toenen(spalt < .5 ? mA : mB, rgb(mixc([58, 100, 154], [22, 46, 82], i / wand))), 0, Math.min(i, wand));
  const blau = verlauf(c, 120, 360, 900, 1560, '#689bd6', '#4577b7', '#345f95'); c.drawImage(toenen(mB, blau), 0, 0); if (spalt < 1) {c.lineWidth = 1.2; c.strokeStyle = blau; c.stroke(pD);}
  c.lineWidth = 2.1 * dick; c.strokeStyle = 'rgba(20,46,84,.62)'; c.stroke(pI);
  c.lineWidth = 2 * dick; if (spalt < 1) {c.strokeStyle = `rgba(196,222,252,${.72 * (1 - spalt)})`; c.stroke(K.pfad(K.F.alle, true));} if (spalt > 0) {c.strokeStyle = `rgba(196,222,252,${.72 * spalt})`; c.stroke(pB);}

  // Licht auf dem Land
  const [wx, wy] = K.p(WASH), hell = ss(T.an - .05, T.an + .55, t); c.globalCompositeOperation = 'source-atop';
  let q = c.createRadialGradient(gm[0] - 60, gm[1] - 120, 40, gm[0], gm[1], 900); q.addColorStop(0, 'rgba(214,232,255,.17)'); q.addColorStop(.45, 'rgba(160,190,230,.03)'); q.addColorStop(1, `rgba(6,14,28,${.16 * (1 - k.e)})`); c.fillStyle = q; c.fillRect(0, 0, W, H);
  if (hell > 0) {q = c.createRadialGradient(wx, wy, 0, wx, wy, 300 * (.4 + .6 * hell)); q.addColorStop(0, `rgba(226,240,255,${.66 * hell})`); q.addColorStop(.35, `rgba(196,224,255,${.26 * hell})`); q.addColorStop(1, 'rgba(180,214,255,0)'); c.fillStyle = q; c.fillRect(0, 0, W, H);} c.globalCompositeOperation = 'source-over';
  const nam = ss(.44, .55, k.s) * .92; if (nam > 0) for (const [s, lo, la, m] of LAENDER) {const [x, y] = K.p(vek(lo, la)); text(c, s, x, y + 10, 600, m ? 29 : 27, m ? `rgba(224,238,255,${.80 * nam})` : `rgba(176,192,214,${.85 * nam})`, 'center', .02);}

  // Deutschland: Schatten und Fuge auf der Karte, dann Seitenkante und Oberseite
  const mL = maske('mL', pD, lage), sch = eb('schatten'); if (heben > .002) {sch.globalAlpha = cl(heben * 6); weich(sch, mL, 'rgba(1,4,11,.46)', 26 * dick * heben + 1, 6 * gr * heben, hub * .84 + 6 * dick); weich(sch, mL, 'rgba(1,4,11,.40)', 9 * dick * heben + 1, 2 * gr * heben, hub * .26 + 6 * dick);
    sch.globalAlpha = 1; sch.lineWidth = 2.6 * dick; sch.strokeStyle = `rgba(206,228,255,${.95 * spalt})`; sch.stroke(pD);}
  const d = eb('de'), wd = 14 * dick * cl(heben * 1.4), [bx0, by0] = K.p(BERLIN), bx = gm[0] + (bx0 - gm[0]) * dz, by = gm[1] - hub + (by0 - gm[1]) * dz, band = 120 * gr, ra = farbe * (825 * k.s + band), rk = Math.max(0, ra - band);
  const fluss = (innen, aussen) => {if (farbe >= 1) return innen; if (farbe <= 0) return aussen; const q = c.createRadialGradient(bx, by, 0, bx, by, ra), a = rk / ra; q.addColorStop(0, innen); q.addColorStop(a, innen); q.addColorStop(1, aussen); return q;};
  for (let i = Math.ceil(wd); i >= 1; i--) {const f = i / Math.max(1, wd); d.drawImage(toenen(mL, fluss(rgb(mixc([214, 200, 172], [128, 112, 86], f)), rgb(mixc([58, 100, 154], [22, 46, 82], f)))), 0, Math.min(i, wd));}
  d.drawImage(toenen(mL, blau), 0, 0); if (farbe > 0) {d.drawImage(toenen(mL, fluss('rgba(243,234,216,1)', 'rgba(243,234,216,0)')), 0, 0); d.drawImage(toenen(mL, verlauf(d, gm[0] - 200 * gr, gm[1] - hub - 280 * gr, gm[0] + 160 * gr, gm[1] - hub + 280 * gr, `rgba(255,253,246,${.75 * farbe})`, 'rgba(255,250,238,0)', `rgba(150,128,92,${.24 * farbe})`)), 0, 0);}
  d.save(); lage(d); d.lineWidth = 2 * dick; if (spalt > 0) {d.globalAlpha = spalt; d.save(); d.setTransform(1, 0, 0, 1, 0, 0); const f = fluss('rgba(255,254,249,1)', 'rgba(206,228,255,.9)'); d.restore(); d.strokeStyle = f; d.stroke(pD); d.globalAlpha = 1;}
  if (spalt < 1) {d.lineWidth = 2.1 * dick; d.strokeStyle = `rgba(20,46,84,${.62 * (1 - spalt)})`; d.stroke(K.pfad(K.F.fuge, true));}
  d.restore(); const nd = ss(.33, .46, k.s) * (1 - ss(...T.leer, t)); if (nd > 0) {const [x0, y0] = K.p(vek(10.42, 51.12)), x = gm[0] + (x0 - gm[0]) * dz, y = gm[1] - hub + (y0 - gm[1]) * dz; text(d, 'Deutschland', x, y, 800, 47 * gr * dz, fluss(rgb(TINTE, nd), rgb([240, 247, 255], nd)), 'center', -.005);}
}

function male(t) {
  const c = g, z = zustand(t), {k, gm, hub, dz} = z, r = z.s / Z.s, hell = ss(T.an - .05, T.an + .55, t);
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, W, H); c.lineJoin = c.lineCap = 'round';
  const steht = Math.abs(r - 1) * 900 < .03 && Math.abs(hub - Z.hub) < .03, legen = (n, q, y0, y1) => {if (steht) c.drawImage(E[n].canvas, 0, 0); else {c.save(); c.translate(gm[0], gm[1] - y1); c.scale(q, q); c.translate(-Z.gm[0], -(Z.gm[1] - y0)); c.drawImage(E[n].canvas, 0, 0); c.restore();}};
  legen('karte', r, 0, 0); legen('schatten', r, 0, 0); legen('de', r * dz / Z.dz, Z.hub, hub);

  // Zähler in der Nordsee: 32 → 31
  const za = 1 - ss(...T.leer, t); if (za > 0) {
    const [zx, zy] = K.p(vek(3.35, 55.15)), px = 158, z = eRoll(u01(...T.zahl, t)), b3 = breite('3', 800, px, -.03), x = zx - (b3 + breite('2', 800, px)) / 2; c.save(); c.globalAlpha = za; c.shadowColor = 'rgba(3,9,20,.6)'; c.shadowBlur = 18; text(c, '3', x, zy, 800, px, '#fff', 'left', -.03);
    const za2 = za * (1 - ss(.08, .52, z)), za1 = za * ss(.42, .92, z); if (za2 > 0) {c.globalAlpha = za2; text(c, '2', x + b3, zy - 44 * z, 800, px, '#fff');} if (za1 > 0) {c.globalAlpha = za1; text(c, '1', x + b3, zy + 30 * (1 - z), 800, px, '#fff');} c.restore();
    schrift(c, 'Mitglieder', zx, zy + 46, 600, 40, '#fff', 'center', za);}

  // Weg des Schreibens
  const p = eFlug(u01(...T.flug, t)), da = eAus(u01(...T.brief, t)), ort = u => {const [x, y] = K.p(weg(u)), o = 1 - ss(0, .22, u); return [x + (x - gm[0]) * (dz - 1) * o, y - hub * o + (y - gm[1]) * (dz - 1) * o];};
  if (t > T.brief[0] - .1) {
    const N = 384, abst = STRECKE / N * k.s, B0 = ORTE.B, Bx = ORTE.X, W0 = ORTE.W, bin = ss(T.brief[0] - .08, T.brief[0] + .22, t), nah = ss(.41, .50, k.s);
    for (let i = 1; i < N && i / N < p; i++) {let l = 0; while (!(i >> l & 1)) l++; const a = ss(9, 13.5, abst * 2 ** l); if (a <= 0) continue; const [x, y] = ort(i / N); c.save(); c.globalAlpha = a * cl((p - i / N) * N / 3); c.shadowColor = 'rgba(3,9,20,.85)'; c.shadowBlur = 5; const aus = ss(.052, .066, i / N); c.shadowColor = `rgba(3,9,20,${.85 * aus})`; c.fillStyle = rgb(mixc([52, 66, 90], IVORY, aus)); c.beginPath(); c.arc(x, y, 3.1, 0, 7); c.fill(); c.restore();}
    punkt(c, B0, 11, rgb(TINTE), '#fff', bin); if (nah > 0) {c.save(); c.globalAlpha = bin * nah; text(c, 'Berlin', B0[0] + 26, B0[1] + 50, 800, 36, rgb(TINTE), 'right'); c.restore();} schrift(c, 'Berlin', B0[0] + 20, B0[1] + 12, 800, 36, '#fff', 'left', 1 - ss(.22, .29, k.s));
    const br = ss(T.bruessel, T.bruessel + .3, t); punkt(c, Bx, 10, '#7fb2ee', '#fff', br); schrift(c, 'Brüssel', Bx[0] - 4, Bx[1] + 50, 800, 36, '#fff', 'right', br); schrift(c, 'NATO-Sitz', Bx[0] - 4, Bx[1] + 84, 600, 27, 'rgba(226,238,255,.95)', 'right', br);
    const wd = ss(5.72, 6.02, t); if (hell > 0) for (const v of [0, .22]) {const u = u01(T.an + v, T.an + v + .95, t); if (u > 0 && u < 1) {c.strokeStyle = rgb(IVORY, .85 * (1 - u) ** 1.5); c.lineWidth = 4 - 2.5 * u; c.beginPath(); c.arc(...W0, 14 + 78 * eAus(u), 0, 7); c.stroke();}}
    if (hell > 0) {c.save(); const q = c.createRadialGradient(...W0, 0, ...W0, 74); q.addColorStop(0, `rgba(255,214,130,${.85 * hell})`); q.addColorStop(.4, `rgba(255,200,110,${.30 * hell})`); q.addColorStop(1, 'rgba(255,190,90,0)'); c.fillStyle = q; c.fillRect(W0[0] - 80, W0[1] - 80, 160, 160); c.restore();}
    punkt(c, W0, 11 + 4 * hell, hell > .5 ? '#d9a441' : '#7fb2ee', '#fff', wd); schrift(c, 'Washington', W0[0], W0[1] + 62, 800, 46, '#fff', 'center', wd); schrift(c, 'Regierung der USA', W0[0], W0[1] + 98, 600, 27, 'rgba(226,238,255,.95)', 'center', wd);
    const [ex, ey] = ort(p), [fx, fy] = ort(Math.min(1, p + .004)), auf = ss(.90, 1, p), start = 1 - ss(0, .05, p), nei = cl((fy - ey) / Math.max(4, Math.hypot(fx - ex, fy - ey)), -1, 1) * -.20 * ss(0, .05, p) * (1 - auf); kuvert(c, ex, ey - 62 * Math.max(auf, start) * (.4 + .6 * da), .35 + .65 * da - .08 * (1 - nah), nei, cl(da * 2.5));
  }
  const li = 1 - k.e; return [mix(541, gm[0], li), mix(900, gm[1] - 60, li), 1];
}

// ---- WebGL-Stufe nach maenner45/src/basis.js: Teilbilder in linearem Licht mitteln, Meer, Randabdunklung, ruhige Zonen für die Schrift, Körnung ----
const gl = document.getElementById('c').getContext('webgl2', {alpha: false, antialias: false, preserveDrawingBuffer: true}); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
const VS = `#version 300 es
in vec2 p; out vec2 v; void main(){v=p*.5+.5; gl_Position=vec4(p,0.,1.);}`;
function prog(fs) {const Q = gl.createProgram(); for (const [a, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {const q = gl.createShader(a); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); gl.attachShader(Q, q);} gl.bindAttribLocation(Q, 0, 'p'); gl.linkProgram(Q); return Q;}
const PA = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform vec3 L; uniform float n;
void main(){vec2 q=vec2(v.x*1080.,(1.-v.y)*1920.); vec3 g=mix(vec3(.072,.112,.180),vec3(.044,.066,.108),smoothstep(200.,1700.,q.y));
 float d=length((q-L.xy)*vec2(1.,.8))/720.; g+=vec3(.040,.062,.098)*L.z*exp(-d*d*1.4);
 vec4 c=texture(b,v); vec3 r=g*(1.-c.a)+c.rgb; vec2 z=v-.5; r*=1.-.30*smoothstep(.30,.76,length(z*vec2(.9,1.)));
 float ob=1.-smoothstep(330.,600.,q.y), un=smoothstep(1290.,1420.,q.y); vec3 na=vec3(.040,.062,.104); r=mix(r,na+r*.16,ob*.66); r=mix(r,na+r*.12,un*.80);
 o=vec4(pow(max(r,0.),vec3(2.2))/n,1.);}`);
const PB = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform float s;
float h(vec3 p){p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z);}
void main(){vec3 c=pow(texture(b,v).rgb,vec3(1./2.2)); vec2 f=floor(gl_FragCoord.xy); float n=h(vec3(f,s))+h(vec3(f+17.,s+3.))-1.; c+=n*.0125*(1.-.55*dot(c,vec3(.33))); o=vec4(c,1.);}`);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function tex(int, ty) {const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, int, W, H, 0, gl.RGBA, ty, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t;}
const tB = tex(gl.RGBA8, gl.UNSIGNED_BYTE), tA = tex(gl.RGBA32F, gl.FLOAT), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tA, 0);
gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
const uL = gl.getUniformLocation(PA, 'L'), uN = gl.getUniformLocation(PA, 'n'), uS = gl.getUniformLocation(PB, 's');
function belichte(n, zeichne, korn) {
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (let i = 0; i < n; i++) {const L = zeichne(i); gl.useProgram(PA); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(uN, n); gl.bindTexture(gl.TEXTURE_2D, tB); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, g.canvas); gl.uniform3f(uL, ...L); gl.drawArrays(gl.TRIANGLES, 0, 3);}
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(PB); gl.uniform1f(uS, korn); gl.bindTexture(gl.TEXTURE_2D, tA); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();}

const OFFEN = .010, N = +(arg.get('n') || 12); // Belichtungszeit 180° bei 50 Bildern/s
window.setT = (t, n = N) => {const te = t + (n > 1 ? OFFEN / 2 : 0); mitte(t); ebenen(te); belichte(n, i => male(Math.max(0, t + (n > 1 ? ((i + .5) / n - .5) * OFFEN : 0))), Math.round(t * 50) % 97 + 1); setOv(t);};
window.T = T; window.K = K;
const FS = await Promise.all([600, 800].map(q => document.fonts.load(`${q} 48px "Inter Tight"`, 'Aäöüß„123'))); if (FS.some(q => !q.length)) throw new Error('Schrift fehlt');
setT(+(arg.get('t') || 0)); window.ready = true;
if (arg.has('spiel')) {const a = performance.now(), f = () => {setT((performance.now() - a) / 1000 % 7.5, 1); requestAnimationFrame(f);}; f();}
