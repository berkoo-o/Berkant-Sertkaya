// Stiltest „Die Ermittlerwand“: alles Gedruckte und Geschriebene (Monatsblätter, Karteikarten, Tafeln, Polaroids, Landkarte, Notizen) als Canvas-Texturen.
// Maße in Dezimetern, D = Pixel je Dezimeter. Wochentage werden gerechnet (Date.UTC), nicht abgetippt.
import * as THREE from 'three';
export const zufall = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
const h2 = (x, y) => {const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s);}, gl = t => t * t * (3 - 2 * t), mi = (a, b, t) => a + (b - a) * t, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const vn = (x, y) => {const i = Math.floor(x), j = Math.floor(y), u = gl(x - i), v = gl(y - j); return mi(mi(h2(i, j), h2(i + 1, j), u), mi(h2(i, j + 1), h2(i + 1, j + 1), u), v);};
export const fb = (x, y, n = 4) => {let a = .5, s = 0, g = 0; for (let k = 0; k < n; k++) {s += a * vn(x, y); g += a; x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; a *= .5;} return s / g;};
export const HAND = '"Segoe Print"';
await Promise.all(['600 40px "Inter Tight"', '700 40px "Inter Tight"', '800 40px "Inter Tight"', `400 40px ${HAND}`, `700 40px ${HAND}`].map(f => document.fonts.load(f, 'Aäß19')));

export function tafel(w, h, D, malen) {const c = document.createElement('canvas'); c.width = Math.round(w * D); c.height = Math.round(h * D); const g = c.getContext('2d', {willReadFrequently: true}); malen(g, c.width, c.height, D); return c;}
export function textur(c) {const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;}
// Papiergrund: Farbe, Wolken, Fasern, nachgedunkelte Ränder
export function papier(g, w, h, farbe = '#ece5d6', {alt = 1, saat = 1} = {}) {
  g.fillStyle = farbe; g.fillRect(0, 0, w, h); const d = g.getImageData(0, 0, w, h), a = d.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {const i = (y * w + x) * 4, wo = (vn(x / 90 + saat * 9, y / 90) - .5) * 9 * alt, ko = (h2(x + saat, y) - .5) * 7, fa = (vn(x / 14 + saat, y / 2.4) - .5) * 5, r = Math.min(x, y, w - x, h - y) / w, ra = Math.exp(-r * 38) * 16 * alt, s = wo + ko + fa - ra; a[i] += s; a[i + 1] += s - ra * .12; a[i + 2] += s - ra * .45;}
  g.putImageData(d, 0, 0);}
const druck = (g, t, x, y, px, gew, farbe, al = 'left', sp = 0) => {g.font = `${gew} ${px}px "Inter Tight"`; g.letterSpacing = `${sp * px}px`; g.textAlign = al; g.textBaseline = 'alphabetic'; g.fillStyle = farbe; g.fillText(t, x, y); g.letterSpacing = '0px';};
// Druckfarbe leicht ungleichmäßig, sonst wirkt sie wie ein Bildschirm
export function abrieb(g, w, h, k = .10) {const d = g.getImageData(0, 0, w, h), a = d.data; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {const i = (y * w + x) * 4; if (a[i] > 190 && a[i + 2] > 160) continue; const n = (h2(x * 1.3, y * 1.7) * .6 + vn(x / 5, y / 5) * .4) * k * 120; a[i] += n; a[i + 1] += n; a[i + 2] += n * .9;} g.putImageData(d, 0, 0);}

export const MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'], TAGE = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'];
const wt = (m, d) => (new Date(Date.UTC(2027, m - 1, d)).getUTCDay() + 6) % 7, tageIm = m => new Date(Date.UTC(2027, m, 0)).getUTCDate();
export const wochentag = (m, d) => TAGE[wt(m, d)];
// ---- Monatsblatt ----
export const CW = .60, CH = .485, RL = .14, KO = .76, WO = .25; // Zelle, Rand links, Kopf, Wochentagszeile
export const blattMass = m => {const z = Math.ceil((wt(m, 1) + tageIm(m)) / 7); return {w: 7 * CW + 2 * RL, h: KO + WO + z * CH + .13, z};};
export const zelle = (m, d) => {const k = wt(m, 1) + d - 1; return {x: RL + (k % 7) * CW, y: KO + WO + Math.floor(k / 7) * CH};}; // linke obere Ecke im Blatt, y nach unten
const FEST = {1: {1: 'Neujahr'}, 3: {26: 'Karfreitag', 29: 'Ostermontag'}, 5: {1: 'Tag der Arbeit', 6: 'Himmelfahrt', 17: 'Pfingstmontag'}, 10: {3: 'Tag der Dt. Einheit'}, 12: {25: '1. Weihnachtstag', 26: '2. Weihnachtstag'}};
export function monatsblatt(m, D, {notiz} = {}) {const M = blattMass(m); return tafel(M.w, M.h, D, (g, w, h) => {
  papier(g, w, h, '#ebe4d5', {saat: m}); const s = D, tinte = '#191613', rot = '#a81622';
  druck(g, MONATE[m - 1].toUpperCase(), RL * s, .60 * s, .50 * s, 800, tinte, 'left', -.005); g.font = `800 ${.50 * s}px "Inter Tight"`; const b = g.measureText(MONATE[m - 1].toUpperCase()).width; druck(g, '2027', RL * s + b + .13 * s, .60 * s, .27 * s, 600, '#7b7266');
  g.fillStyle = tinte; g.fillRect(RL * s, KO * s, 7 * CW * s, .022 * s);
  ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'].forEach((t, i) => druck(g, t, (RL + (i + .5) * CW) * s, (KO + .19) * s, .15 * s, 700, i > 4 ? rot : '#5a5349', 'center', .03));
  g.fillStyle = 'rgba(120,96,64,.10)'; g.fillRect((RL + 5 * CW) * s, (KO + WO) * s, 2 * CW * s, M.z * CH * s);
  g.strokeStyle = 'rgba(70,58,44,.42)'; g.lineWidth = .009 * s; for (let i = 0; i <= 7; i++) {const x = (RL + i * CW) * s; g.beginPath(); g.moveTo(x, (KO + WO) * s); g.lineTo(x, (KO + WO + M.z * CH) * s); g.stroke();} for (let j = 0; j <= M.z; j++) {const y = (KO + WO + j * CH) * s; g.beginPath(); g.moveTo(RL * s, y); g.lineTo((RL + 7 * CW) * s, y); g.stroke();}
  for (let d = 1; d <= tageIm(m); d++) {const z = zelle(m, d), f = FEST[m]?.[d], we = wt(m, d) > 4; druck(g, `${d}`, (z.x + CW / 2) * s, (z.y + (f ? .315 : .345)) * s, (f ? .30 : .275) * s, f ? 800 : 600, f || we ? rot : tinte, 'center', -.01); if (f) druck(g, f, (z.x + CW / 2) * s, (z.y + .425) * s, .062 * s, 700, rot, 'center');}
  abrieb(g, w, h); notiz?.(g, s, zelle);});}
// Kugelschreiber: leicht zittrige Linie bzw. Ellipse
export function strich(g, P, farbe, br) {g.strokeStyle = farbe; g.lineCap = g.lineJoin = 'round'; for (let i = 1; i < P.length; i++) {g.lineWidth = br * (.8 + .4 * vn(i * .4, 3)); g.beginPath(); g.moveTo(...P[i - 1]); g.lineTo(...P[i]); g.stroke();}}
export const kringel = (g, x, y, rx, ry, farbe, br, saat = 1) => {const P = []; for (let i = 0; i <= 70; i++) {const a = -2.2 + i / 70 * 2 * Math.PI * 1.12, r = 1 + (vn(i * .09, saat) - .5) * .16 + i / 70 * .05; P.push([x + Math.cos(a) * rx * r, y + Math.sin(a) * ry * r]);} strich(g, P, farbe, br);};

// ---- Karteikarte zum Tatort ----
export function karteikarte(nr, datum, tag, name, W, H, D) {return tafel(W, H, D, (g, w, h) => {papier(g, w, h, '#f1ebdd', {saat: 20 + nr}); const s = D;
  g.strokeStyle = 'rgba(90,120,150,.30)'; g.lineWidth = .008 * s; for (let y = .34; y < H; y += .2) {g.beginPath(); g.moveTo(0, y * s); g.lineTo(w, y * s); g.stroke();}
  g.fillStyle = '#b3222b'; g.fillRect(0, .115 * s, w, .02 * s);
  let px = .50 * s; g.font = `800 ${px}px "Inter Tight"`; g.letterSpacing = `${-.01 * px}px`; const br = g.measureText(datum).width; if (br > (W - .30) * s) px *= (W - .30) * s / br;
  druck(g, datum, .15 * s, .645 * s, px, 800, '#1f1b18', 'left', -.01); druck(g, tag, .15 * s, 1.005 * s, .30 * s, 800, '#a81622', 'left', .02); abrieb(g, w, h);});}
// ---- gelbe Spurentafel (nur die Fläche) ----
export function spur(nr, W, H, D) {return tafel(W, H, D, (g, w, h) => {const s = D; g.fillStyle = '#e3ab14'; g.fillRect(0, 0, w, h); const d = g.getImageData(0, 0, w, h), a = d.data; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {const i = (y * w + x) * 4, n = (h2(x, y) - .5) * 5 + (vn(x / 40 + nr * 5, y / 40) - .5) * 14; a[i] += n; a[i + 1] += n; a[i + 2] += n * .5;} g.putImageData(d, 0, 0);
  g.strokeStyle = '#17140f'; g.lineWidth = .022 * s; g.strokeRect(.045 * s, .045 * s, w - .09 * s, h - .09 * s); druck(g, `${nr}`, w / 2, .665 * s, .70 * s, 800, '#17140f', 'center');
  g.fillStyle = '#17140f'; for (let i = 0; i <= 12; i++) g.fillRect((.10 + i * (W - .20) / 12) * s - 1, (H - .13) * s, 2, (i % 2 ? .035 : .06) * s);});}
// ---- was bleibt: kleine Kalenderblättchen ----
export function rest(monat, tag, wtag, W, H, D, saat) {return tafel(W, H, D, (g, w, h) => {papier(g, w, h, '#efe9db', {saat}); const s = D; g.fillStyle = '#2f4a40'; g.fillRect(0, 0, w, .30 * s); druck(g, monat, w / 2, .25 * s, .17 * s, 700, '#efe9db', 'center', .06); druck(g, tag, w / 2, .72 * s, .50 * s, 800, '#25211d', 'center', -.02); druck(g, wtag, w / 2, .89 * s, .145 * s, 700, '#5b544a', 'center', .01); abrieb(g, w, h);});}

export function zettel(W, H, D, farbe, zeilen, {px = .2, saat = 5, tinte = '#27303f', liniert = 0, zeile = 1.35, gew = 700} = {}) {return tafel(W, H, D, (g, w, h) => {papier(g, w, h, farbe, {saat}); const s = D; if (liniert) {g.strokeStyle = 'rgba(80,110,150,.35)'; g.lineWidth = .008 * s; for (let y = liniert; y < H; y += liniert) {g.beginPath(); g.moveTo(0, y * s); g.lineTo(w, y * s); g.stroke();}}
  g.fillStyle = tinte; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.font = `${gew} ${px * s}px ${HAND}`; zeilen.forEach((z, i) => g.fillText(z, .12 * s, (.12 + px * (1 + i * zeile)) * s));});}

// ---- Polaroids: Landschaften, je Bildpunkt gerechnet ----
const RGB = (a, b, t) => a.map((v, i) => mi(v, b[i], t));
export function landschaft(art, w, h, saat) {const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), d = g.createImageData(w, h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {const x = i / w, y = j / h; let f;
    const wolke = cl((fb(x * 3 + saat, y * 9 + saat, 5) - .5) * 3.2);
    if (art === 'meer') {const hz = .46, sx = .64, sy = .37, so = Math.hypot(x - sx, (y - sy) * 1.05); if (y < hz) {f = RGB([70, 96, 128], [240, 170, 104], cl(y / hz) ** 1.6); f = RGB(f, [255, 214, 160], wolke * .5 * (y / hz)); f = RGB(f, [255, 244, 214], cl(Math.exp(-so * 9) * 1.3)); if (so < .035) f = [255, 250, 232];}
      else {const t = (y - hz) / (1 - hz), we = fb(x * (26 - 16 * t), y * 120 * (1 - .72 * t) + saat, 3); f = RGB([92, 104, 118], [24, 54, 70], cl(t * 1.6)); f = RGB(f, [255, 206, 142], cl((we - .52) * 6) * Math.exp(-(((x - sx) / (.05 + t * .22)) ** 2)) * .95); const ufer = .86 + .05 * Math.sin(x * 4 + 1) + .02 * fb(x * 8, 2); if (y > ufer) f = RGB([146, 116, 84], [92, 70, 50], cl((y - ufer) * 7)); else if (y > ufer - .022) f = [226, 216, 200];}}
    else if (art === 'berge') {f = RGB([92, 132, 172], [214, 222, 224], cl(y / .55)); f = RGB(f, [246, 244, 240], wolke * .75); const kamm = (b, a, fr, n) => b - a * (1 - Math.abs(2 * fb(x * fr + n, n, 5) - 1)) * 1.0; const k1 = kamm(.50, .34, 2.4, saat), k2 = kamm(.60, .22, 3.6, saat + 4), k3 = .69 - .06 * fb(x * 7, 3, 5) - .10 * Math.abs(x - .45);
      if (y > k1) {const fe = fb(x * 30, y * 22, 4), sch = cl((k1 + .13 - y + (fe - .5) * .16) * 14); f = RGB([104, 116, 132], [232, 236, 240], sch * (fb(x * 16 + 3, y * 9, 3) > .47 ? 1 : .55));} if (y > k2) f = RGB([62, 82, 84], [92, 108, 100], fb(x * 40, y * 30, 3)); if (y > k3) {const z = fb(x * 60, y * 14, 3); f = RGB([26, 44, 36], [52, 70, 48], z);}
      if (y > .72) {const t = (y - .72) / .28, sp = fb(x * 7, y * 46, 3); f = RGB([84, 120, 132], [28, 62, 76], cl(t * 1.3)); f = RGB(f, [196, 214, 218], cl((sp - .5) * 3) * .5 * (1 - t)); f = RGB(f, [30, 48, 44], cl(1 - t * 3.2) * .75);}}
    else {f = RGB([96, 150, 186], [226, 224, 208], cl(y / .5)); f = RGB(f, [250, 248, 242], wolke * .6); const k = .50 - .10 * fb(x * 3 + saat, 1, 4); if (y > k) f = RGB([96, 118, 126], [122, 136, 126], fb(x * 20, y * 20, 3)); if (y > .53) {const t = (y - .53) / .47; f = RGB([150, 140, 84], [104, 112, 52], fb(x * (30 - 20 * t), y * 60, 4)); const mitte = .5 + .12 * Math.sin(t * 3.4) * (1 - t * .3), b = .012 + t * t * .19; const e = Math.abs(x - mitte); if (e < b) f = RGB([128, 124, 118], [92, 90, 88], fb(x * 60, y * 60, 2)); if (e < b * .05 && Math.sin(18 / (t + .12)) > .1) f = [232, 228, 214]; else if (Math.abs(e - b * .92) < b * .035) f = [226, 222, 210];} const zyp = (cx, br, ho) => Math.abs(x - cx) < br * Math.sqrt(cl((y - .57 + ho) / ho)) * (.8 + .4 * fb(y * 50, cx * 9, 2)) && y > .57 - ho && y < .57; if (zyp(.22, .022, .25) || zyp(.31, .016, .17) || zyp(.79, .026, .28)) f = RGB([28, 40, 26], [50, 62, 36], fb(x * 80, y * 60, 2));}
    const vi = 1 - .34 * Math.hypot(x - .5, y - .5) ** 2 * 2.4, ko = (h2(i, j) - .5) * 9, l = f[0] * .3 + f[1] * .59 + f[2] * .11, q = (j * w + i) * 4; for (let k = 0; k < 3; k++) d.data[q + k] = (mi(l, f[k], .86) * .90 + [18, 13, 12][k]) * vi + ko; d.data[q + 3] = 255;}
  g.putImageData(d, 0, 0); return c;}
export function polaroid(art, text, W, H, D, saat) {return tafel(W, H, D, (g, w, h) => {papier(g, w, h, '#ece7db', {saat, alt: .6}); const r = .09 * D, b = w - 2 * r, ho = b * .98; g.drawImage(landschaft(art, 300, 294, saat), r, r, b, ho); g.strokeStyle = 'rgba(30,22,14,.5)'; g.lineWidth = 2; g.strokeRect(r, r, b, ho); g.fillStyle = '#2a3142'; g.textAlign = 'center'; g.font = `700 ${.155 * D}px ${HAND}`; if (text) g.fillText(text, w / 2, r + ho + .215 * D);});}
// ---- Landkarte ----
export function landkarte(U, W, H, D) {return tafel(W, H, D, (g, w, h) => {papier(g, w, h, '#cfd3c6', {saat: 8}); const s = D, k = h * .94, ox = (w - U.breite * k) / 2, oy = h * .03, weg = L => {g.beginPath(); L.forEach(([x, y], i) => i ? g.lineTo(ox + x * k, oy + y * k) : g.moveTo(ox + x * k, oy + y * k));};
  g.save(); g.beginPath(); U.rand.forEach(L => L.forEach(([x, y], i) => i ? g.lineTo(ox + x * k, oy + y * k) : g.moveTo(ox + x * k, oy + y * k))); g.fillStyle = '#e2d9bd'; g.fill('evenodd'); g.clip('evenodd'); const R = zufall(9);
  for (let i = 0; i < 90; i++) {const x = R() * w, y = R() * h, r = (.05 + R() * .32) * s; const v = g.createRadialGradient(x, y, 0, x, y, r); v.addColorStop(0, R() > .4 ? 'rgba(120,142,92,.30)' : 'rgba(176,140,92,.26)'); v.addColorStop(1, 'rgba(120,142,92,0)'); g.fillStyle = v; g.fillRect(x - r, y - r, 2 * r, 2 * r);}
  for (let i = 0; i < 46; i++) {let x = R() * w, y = R() * h, a = R() * 6.3; const P = [[x, y]]; for (let q = 0; q < 60; q++) {a += (R() - .5) * .5; x += Math.cos(a) * .035 * s; y += Math.sin(a) * .035 * s; P.push([x, y]);} strich(g, P, i % 3 ? (i % 3 === 1 ? '#c98a3c' : '#a8655a') : '#6f97b0', (i % 3 ? .010 : .014) * s);} g.restore();
  g.lineJoin = 'round'; g.strokeStyle = 'rgba(120,70,80,.65)'; g.lineWidth = .014 * s; U.innen.forEach(L => {weg(L); g.stroke();}); g.strokeStyle = '#7c4450'; g.lineWidth = .026 * s; U.rand.forEach(L => {weg(L); g.stroke();});
  g.strokeStyle = 'rgba(60,60,60,.16)'; g.lineWidth = .006 * s; for (let x = .4; x < W; x += .5) {g.beginPath(); g.moveTo(x * s, 0); g.lineTo(x * s, h); g.stroke();} for (let y = .4; y < H; y += .5) {g.beginPath(); g.moveTo(0, y * s); g.lineTo(w, y * s); g.stroke();}
  for (let i = 1; i < 4; i++) {const x = w * i / 4, v = g.createLinearGradient(x - .07 * s, 0, x + .07 * s, 0); v.addColorStop(0, 'rgba(60,40,20,0)'); v.addColorStop(.48, 'rgba(60,40,20,.20)'); v.addColorStop(.52, 'rgba(255,250,235,.28)'); v.addColorStop(1, 'rgba(255,250,235,0)'); g.fillStyle = v; g.fillRect(x - .07 * s, 0, .14 * s, h);}
  for (const q of [1 / 3, 2 / 3]) {const y = h * q, v = g.createLinearGradient(0, y - .07 * s, 0, y + .07 * s); v.addColorStop(0, 'rgba(60,40,20,0)'); v.addColorStop(.48, 'rgba(60,40,20,.18)'); v.addColorStop(.52, 'rgba(255,250,235,.26)'); v.addColorStop(1, 'rgba(255,250,235,0)'); g.fillStyle = v; g.fillRect(0, y - .07 * s, w, .14 * s);}});}
// ---- Holzmaserung ----
export function holz(w, h, hell, dunkel, saat = 1, dicht = 1) {const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), d = g.createImageData(w, h), A = new THREE.Color(hell).convertLinearToSRGB(), B = new THREE.Color(dunkel).convertLinearToSRGB();
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {const v = y / h * 6 * dicht + fb(x / w * 3 + saat, y / h * 2 * dicht, 3) * 2.6, ring = .5 + .5 * Math.sin(v * 7), fa = vn(x / 60 + saat, y / 1.6) * .55 + vn(x / 22, y / 1.1 + 40) * .45, po = vn(x / 26 + 3, y / 1.3 + 90) > .80 ? .75 : 1, t = cl(ring * .45 + fa * .62 - .04), q = (y * w + x) * 4; d.data[q] = 255 * mi(B.r, A.r, t) * po; d.data[q + 1] = 255 * mi(B.g, A.g, t) * po; d.data[q + 2] = 255 * mi(B.b, A.b, t) * po; d.data[q + 3] = 255;}
  g.putImageData(d, 0, 0); return c;}
// ---- Prägeband: schwarzes Kunststoffband, weiße gestanzte Buchstaben ----
export function praege(text, W, H, D) {return tafel(W, H, D, (g, w, h) => {g.fillStyle = '#1b1c1d'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.05)'; for (let x = 0; x < w; x += 3) if (h2(x, 4) > .5) g.fillRect(x, 0, 1, h); g.shadowColor = 'rgba(255,255,255,.35)'; g.shadowBlur = 5; druck(g, text, w / 2, h * .70, .275 * D, 700, '#f0ece2', 'center', .05); g.shadowBlur = 0;});}
