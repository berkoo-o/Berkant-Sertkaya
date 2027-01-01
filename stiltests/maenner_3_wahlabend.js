// Stiltest „Wahlabend als 2D-Motion“: 100 Wähler, zwei Schieberegler, fünf Balken. Canvas 2D, danach WebGL für Bewegungsunschärfe, Licht und Körnung.
// window.setT(t) zeichnet jedes Bild nur aus t. Zahlen: maenner45/zahlen.md (repräsentative Wahlstatistik 2025).
import {textebene} from '../schrift/schrift.js';
const T = {alter: [.02, 1.10], geschl: [1.32, 2.16], flug: 2.56, balken: 3.06, ende: 6}; // Regler Alter, Regler Geschlecht, Stimmen fliegen, Balken stellen sich um
const W = 1080, H = 1920, BG = [13, 19, 28], IVORY = [247, 240, 226], SLATE = [126, 143, 168], TINTE = [17, 25, 37];
const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, u01 = (a, b, x) => cl((x - a) / (b - a));
function bez(x1, y1, x2, y2) {return x => {if (x <= 0) return 0; if (x >= 1) return 1; let a = 0, b = 1, m; for (let i = 0; i < 22; i++) {m = (a + b) / 2; const v = 3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3; if (v < x) a = m; else b = m;} return 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3;};}
const eSchub = bez(.34, 0, .22, 1), eIO = bez(.6, 0, .2, 1), eFlug = bez(.5, 0, .35, 1);
const stoss = (u, f = 6, d = 11) => u <= 0 ? 0 : Math.exp(-d * u) * Math.sin(2 * Math.PI * f * u);
const zuf = (i, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};

// ---------- Zahlen ----------
const P = [ // Name, echtes Ergebnis, nur Männer ab 45, Farbe hell / dunkel
  {n: 'Union', a: 28.52, b: 34.05, A: '29', B: '34', h: [166, 172, 181], d: [84, 90, 100]},
  {n: 'AfD', a: 20.80, b: 23.40, A: '21', B: '23', h: [58, 134, 196], d: [24, 74, 122]},
  {n: 'SPD', a: 16.41, b: 17.49, A: '16', B: '17', h: [206, 62, 66], d: [126, 28, 38]},
  {n: 'Grüne', a: 11.61, b: 9.20, A: '12', B: '9', h: [88, 160, 92], d: [36, 96, 54]},
  {n: 'Linke', a: 8.78, b: 4.75, A: '9', B: '5', unter: true, h: [178, 72, 152], d: [104, 34, 92]}];
const STIMME = {3: [0, 1, 0, 2, 5, 1, 0, 3, 1, 0, 5, 2, 0, 1, 4, 0, 1, 2, 0, 1, 3, 5], 4: [0, 2, 0, 1, 2, 0, 3, 0, 2, 5]}; // Stimmen der 32 Männer nach Altersgruppe, gerundet. 45–69: 7/6/3/2/1 und 3 Sonstige; ab 70: 4/1/3/1/0 und 1 Sonstige

// ---------- Raster ----------
const X0 = 84, X1 = 996, CX = 246, CY = 612, CH = 290, TY = 540, TH = 60, GW = 150, PAD = 8, PIT = (X1 - CX - 2 * PAD) / 26;
const X45 = CX + PAD + 9 * PIT, YG = CY + 145; // Schnittkanten: Alter 45, Männer
const AXA = [[18, CX], [25, CX + PAD + 1.7 * PIT], [35, CX + PAD + 5 * PIT], [45, X45]]; // Alter an der Kante, nach der Verteilung der Wähler
const alterBei = x => {for (let i = 1; i < AXA.length; i++) if (x <= AXA[i][1] || i === AXA.length - 1) {const [a, xa] = AXA[i - 1], [b, xb] = AXA[i]; return mix(a, b, (x - xa) / (xb - xa));}};
const wegX = t => mix(CX, X45, eSchub(u01(...T.alter, t))), wegY = t => mix(CY, YG, eSchub(u01(...T.geschl, t))), kanteX = t => wegX(t) + 7 * stoss(t - T.alter[1] + .05, 4.0, 12), kanteY = t => wegY(t) + 5 * stoss(t - T.geschl[1] + .05, 4.0, 12); // mit kurzem Nachfedern beim Einrasten
const LEUTE = [];
for (const m of [0, 1]) { // 0 Frauen, 1 Männer; Gruppen 18–24, 25–44, 45–69, ab 70 aus der Wahlstatistik (auf 100 gerundet)
  const n = m ? [3, 14, 22, 10] : [3, 14, 22, 12], k = [0, 0, 0, 0, 0]; let i = 0;
  n.forEach((anz, g) => {for (let j = 0; j < anz; j++, i++) {
    const jung = i < 17, q = jung ? i + 1 : i - 17, sp = q >> 1, r = q % 2, pit = !jung && m ? 17 * PIT / 16 : PIT;
    LEUTE.push({m, g: g + 1, x: (jung ? CX + PAD : X45) + (sp + .5) * pit, y: CY + 73 + (m ? 145 : 0) + r * 66, jung, r: zuf(LEUTE.length), s: 1.13 + (zuf(LEUTE.length, 2) - .5) * .05, v: m && g > 1 ? STIMME[g + 1][k[g + 1]++] : -1});
  }});
}
for (const l of LEUTE) {l.aus = 99; const f = l.jung ? t => kanteX(t) >= l.x + 2 : t => !l.m && kanteY(t) >= l.y - 34 + (l.x - X45) * .02; for (let t = 0; t < 2.6; t += .004) if (f(t)) {l.aus = t; break;}}
const WAHL = LEUTE.filter(l => l.v >= 0); [...WAHL].sort((a, b) => a.x + a.r * 160 - b.x - b.r * 160).forEach((l, i) => {l.los = T.flug + i * .017;});
const S = 8.7, BASIS = 1304, BW = 142, BL = 32, bx = i => X0 + i * (BW + BL), DAU = 1.02, bk = (i, t) => eIO(u01(T.balken + i * .05, T.balken + i * .05 + DAU, t));

// ---------- Zeichenhilfen ----------
const mach = (w = W, h = H) => {const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high'; return q;}, g = mach();
const fnt = (c, wt, px, ls = 0) => {c.font = `${wt} ${px}px "Inter Tight"`; c.letterSpacing = `${(ls * px).toFixed(3)}px`;};
const rr = (c, x, y, w, h, r) => {c.beginPath(); c.roundRect(x, y, Math.max(w, .01), Math.max(h, .01), Array.isArray(r) ? r : Math.max(0, Math.min(r, w / 2, h / 2)));};
const text = (c, s, x, y, wt, px, f, al = 'left', ls = 0) => {fnt(c, wt, px, ls); c.textAlign = al; c.textBaseline = 'alphabetic'; c.fillStyle = f; c.fillText(s, x, y);};
const MESS = {}, breite = (s, wt, px, ls = 0) => {const k = `${s}|${wt}|${px}|${ls}`; if (MESS[k] === undefined) {g.save(); fnt(g, wt, px, ls); MESS[k] = g.measureText(s).width; g.restore();} return MESS[k];};

// ---------- Personen-Symbole: Einheiten 1/4 Pixel, Füße bei y 0, Kopf bei etwa −222 ----------
function figur(c, typ) {
  const poly = (p, r = 2.5) => {c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.lineJoin = 'round'; c.lineWidth = r * 2; c.fill(); c.stroke();}, sp = (p, r) => {poly(p, r); poly(p.map(([x, y]) => [-x, y]), r);};
  const el = (x, y, a, b, w = 0) => {c.beginPath(); c.ellipse(x, y, a, b, w, 0, 7); c.fill();}, zug = (p, w) => {c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.lineJoin = c.lineCap = 'round'; c.lineWidth = w; c.stroke();};
  const weg = f => {c.globalCompositeOperation = 'destination-out'; f(); c.globalCompositeOperation = 'source-over';}, arm = (p, w, hand = 5) => {zug(p, w); const [x, y] = p.at(-1); el(x, y + 5, hand, hand + 1.5);}, bs = f => [-1, 1].forEach(f);
  c.fillStyle = c.strokeStyle = '#000';
  if (typ === 'm1') { // 18–24: T-Shirt, Rucksack, volles Haar
    poly([[-27, -168], [27, -168], [29, -122], [-29, -122]], 4); weg(() => poly([[-20, -172], [20, -172], [21, -112], [-21, -112]], 4));
    el(0, -196, 13, 16); el(1, -204, 14.5, 12.5); poly([[-12, -205], [-7, -216], [5, -219], [13, -213], [14, -204]], 2); poly([[-5, -184], [5, -184], [6, -168], [-6, -168]], 1);
    sp([[0, -170], [12, -170], [22, -164], [19, -140], [18, -98], [0, -98]]); bs(q => arm([[q * 24, -160], [q * 28, -128], [q * 27, -98]], 9.5, 4.5)); weg(() => bs(q => {zug([[q * 19, -146], [q * 21, -104]], 3); zug([[q * 11, -170], [q * 12, -132]], 3); zug([[q * 21, -138], [q * 34, -136]], 3);}));
    sp([[2, -98], [18, -98], [17, -50], [16, -6], [6, -6], [6, -50]], 1.5); sp([[5, -5], [16, -5], [20, -1], [5, -1]], 1.5); weg(() => zug([[-20, -99], [20, -99]], 2.6));
  } else if (typ === 'm2') { // 25–44: Hemd, Umhängetasche
    el(0, -203, 13.5, 17); el(0, -209, 14.8, 12); poly([[-6, -190], [6, -190], [7, -174], [-7, -174]], 1);
    sp([[0, -177], [12, -177], [27, -170], [25, -140], [22, -98], [0, -98]]); bs(q => arm([[q * 29, -165], [q * 33, -128], [q * 32, -94]], 11.5)); weg(() => {bs(q => zug([[q * 23.5, -150], [q * 25.5, -102]], 3)); zug([[15, -178], [-20, -112]], 4); poly([[-5, -179], [5, -179], [0, -166]], .5);});
    sp([[1.5, -98], [22, -98], [20, -50], [18, -6], [6, -6], [5, -50]], 1.5); sp([[5, -5], [18, -5], [23, -1], [5, -1]], 1.5); weg(() => {zug([[-24, -98], [24, -98]], 2.6); poly([[-45, -122], [-14, -122], [-14, -84], [-45, -84]], 5);}); poly([[-42, -118], [-18, -118], [-18, -89], [-42, -89]], 2.5); weg(() => zug([[-42, -107], [-18, -107]], 2.4));
  } else if (typ === 'm3') { // 45–69: Sakko, Krawatte
    el(0, -203, 14, 17.5); poly([[-7, -190], [7, -190], [8, -174], [-8, -174]], 1);
    sp([[0, -178], [12, -178], [28, -171], [28, -140], [27, -90], [0, -90]]); bs(q => arm([[q * 30.5, -164], [q * 35, -126], [q * 34, -92]], 12, 5));
    weg(() => {poly([[-9, -182], [9, -182], [0, -140]], .8); bs(q => {zug([[q * 24.5, -148], [q * 28, -94]], 3.2); zug([[q * 9.5, -178], [q * 13, -162], [q * 3, -141]], 2.2);}); zug([[0, -140], [0, -90]], 2.6);}); poly([[-2.6, -177], [2.6, -177], [3.2, -154], [0, -147], [-3.2, -154]], .6);
    sp([[1.5, -92], [24, -92], [21, -50], [19, -6], [6, -6], [5, -50]], 1.5); sp([[5, -5], [19, -5], [25, -1], [5, -1]], 1.5); weg(() => zug([[-31, -89], [31, -89]], 2.6));
  } else if (typ === 'm4') { // ab 70: Schirmmütze, Mantel, Gehstock
    el(3, -188, 13.5, 16); weg(() => poly([[-16, -193], [26, -191], [26, -189], [-16, -190]], .5)); poly([[-13, -194], [-13, -203], [-2, -210], [12, -207], [18, -199], [28, -195], [24, -193]], 2); poly([[-6, -176], [7, -176], [8, -162], [-8, -162]], 1);
    poly([[-10, -166], [13, -166], [29, -157], [30, -120], [31, -66], [-29, -66], [-29, -120], [-28, -156]]); arm([[-31, -150], [-35, -118], [-32, -90]], 12); arm([[32, -150], [40, -122], [44, -96]], 12);
    weg(() => {zug([[-24, -136], [-27, -72]], 3.2); zug([[26, -136], [30, -100], [30, -68]], 3.2); poly([[-6, -168], [9, -168], [2, -146]], .8); zug([[2, -146], [2, -66]], 2.6);});
    poly([[-22, -64], [-3, -64], [-5, -6], [-18, -6]], 1.5); poly([[5, -64], [24, -64], [21, -6], [8, -6]], 1.5); poly([[-23, -5], [-5, -5], [-5, -1], [-25, -1]], 1.5); poly([[8, -5], [22, -5], [28, -1], [8, -1]], 1.5); weg(() => zug([[-32, -64], [33, -64]], 2.6)); zug([[37, -98], [50, -98], [52, -2]], 5);
  } else if (typ === 'w1') { // 18–24: Pferdeschwanz, schmale Hose
    poly([[6, -206], [20, -205], [27, -192], [24, -168], [17, -160], [17, -184]], 2); weg(() => el(0, -193, 14.5, 17.5)); el(0, -193, 12.5, 15.5); el(0, -199, 13.5, 11); poly([[-4, -180], [4, -180], [5, -164], [-5, -164]], 1);
    sp([[0, -167], [9, -167], [20, -161], [15, -132], [19, -104], [0, -104]], 2.5); bs(q => arm([[q * 23, -156], [q * 25, -128], [q * 27, -100]], 8.5, 4)); weg(() => bs(q => zug([[q * 18.5, -146], [q * 17, -132], [q * 21, -108]], 3)));
    sp([[1.5, -104], [19.5, -104], [15, -50], [13, -6], [5, -6], [5, -50]], 1.5); sp([[4, -5], [13, -5], [17, -1], [4, -1]], 1.5); weg(() => zug([[-21, -105], [21, -105]], 2.6));
  } else if (typ === 'w2') { // 25–44: langes Haar, Kleid
    el(0, -199, 16.5, 16); poly([[-14, -200], [14, -200], [18, -170], [10, -164], [-10, -164], [-18, -170]], 3); weg(() => poly([[-7, -183], [7, -183], [8, -160], [-8, -160]], 1.5)); el(0, -194, 11.5, 14.5); poly([[-4, -182], [4, -182], [5, -165], [-5, -165]], 1);
    weg(() => bs(q => zug([[q * 6, -163], [q * 25, -157]], 3))); sp([[0, -166], [9, -164], [21, -158], [14, -130], [29, -74], [0, -74]], 2.5); bs(q => arm([[q * 24, -153], [q * 29, -126], [q * 33, -100]], 8.5, 4)); weg(() => {bs(q => zug([[q * 19, -146], [q * 18, -131], [q * 27, -98]], 3)); zug([[-16, -130], [16, -130]], 2.6);});
    sp([[5, -74], [15, -74], [13, -40], [12, -6], [6, -6], [5, -40]], 1.2); sp([[5, -5], [12, -5], [15, -1], [5, -1]], 1.5); weg(() => zug([[-33, -72.5], [33, -72.5]], 2.6));
  } else if (typ === 'w3') { // 45–69: Bob, Blazer, Handtasche
    el(0, -199, 17.5, 16); poly([[-14, -198], [14, -198], [14, -186], [11, -181], [-11, -181], [-14, -186]], 3.5); weg(() => zug([[-11, -178], [11, -178]], 3)); poly([[-4.5, -180], [4.5, -180], [6, -165], [-6, -165]], 1);
    sp([[0, -168], [10, -168], [24, -161], [19, -132], [26, -84], [0, -84]], 2.5); bs(q => arm([[q * 27, -156], [q * 31, -126], [q * 32, -98]], 10, 4.5)); weg(() => {bs(q => zug([[q * 22, -146], [q * 21.5, -130], [q * 27, -96]], 3)); poly([[-7, -171], [7, -171], [0, -140]], .8); zug([[0, -140], [0, -84]], 2.6);});
    poly([[-23, -84], [23, -84], [21, -50], [-21, -50]], 2); sp([[4, -48], [16, -48], [13, -6], [6, -6]], 1.2); sp([[5, -5], [13, -5], [17, -1], [5, -1]], 1.5); weg(() => {zug([[-29, -83], [29, -83]], 2.6); zug([[-26, -47], [26, -47]], 2);}); zug([[31, -100], [31, -82]], 2.5); weg(() => poly([[19, -84], [45, -84], [45, -54], [19, -54]], 4)); poly([[23, -80], [42, -80], [44, -59], [21, -59]], 2.5);
  } else { // w4, ab 70: Dutt, langer Mantel, Gehstock
    el(-9, -203, 7.5, 7); weg(() => el(1, -186, 14.5, 16)); el(1, -186, 13, 14.5); poly([[-5, -174], [6, -174], [7, -158], [-7, -158]], 1);
    poly([[-9, -161], [12, -161], [25, -154], [24, -122], [31, -48], [-29, -48], [-22, -122], [-24, -153]], 2.5); arm([[-26, -148], [-29, -118], [-26, -94]], 10, 4.5); arm([[27, -148], [35, -120], [39, -94]], 10, 4.5);
    weg(() => {zug([[-20, -136], [-22.5, -96]], 3); zug([[21, -136], [26, -98]], 3); poly([[-6, -164], [9, -164], [1.5, -144]], .8); zug([[1.5, -144], [1.5, -48]], 2.6);}); poly([[-15, -46], [-4, -46], [-5, -6], [-13, -6]], 1.2); poly([[6, -46], [17, -46], [15, -6], [7, -6]], 1.2); poly([[-15, -5], [-4, -5], [-4, -1], [-18, -1]], 1.5); poly([[7, -5], [16, -5], [20, -1], [7, -1]], 1.5); weg(() => zug([[-33, -46], [34, -46]], 2.6)); zug([[32, -96], [45, -96], [47, -2]], 5);
  }
}
const SK = .75, SW = 96, SH = 186, SPR = {}; // Vorlagen in dreifacher Größe
function sprite(typ, farbe, name) {const k = `${typ}|${name}`; if (SPR[k]) return SPR[k]; const c = mach(SW, SH); c.translate(SW / 2, SH - 8); c.scale(SK, SK); figur(c, typ); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-in'; const q = c.createLinearGradient(0, 8, 0, SH); q.addColorStop(0, rgb(farbe[0])); q.addColorStop(1, rgb(farbe[1])); c.fillStyle = q; c.fillRect(0, 0, SW, SH); return SPR[k] = c.canvas;}
const HELL = [[255, 250, 240], [206, 200, 190]], MATT = [[62, 77, 99], [44, 56, 74]], SONST = [[112, 124, 142], [84, 94, 110]];
function person(c, l, farbe, name, a, dy = 0) {if (a <= .004) return; const s = l.s / 3; c.save(); c.globalAlpha *= a; c.translate(l.x, l.y + dy); c.scale(l.r > .5 ? -s : s, s); c.drawImage(sprite(`${l.m ? 'm' : 'w'}${l.g}`, farbe, name), -SW / 2, -SH + 8); c.restore();}

// ---------- Regler ----------
function trog(c, x, y, w, h, r) {c.fillStyle = 'rgba(4,8,14,.55)'; rr(c, x, y, w, h, r); c.fill(); c.strokeStyle = 'rgba(150,170,200,.20)'; c.lineWidth = 1.5; rr(c, x + .75, y + .75, w - 1.5, h - 1.5, r - .75); c.stroke();}
function helle(c, x, y, w, h, r) {c.save(); c.shadowColor = 'rgba(0,3,8,.55)'; c.shadowBlur = 18; c.shadowOffsetY = 5; const q = c.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, '#fffaf0'); q.addColorStop(1, '#ddd5c6'); c.fillStyle = q; rr(c, x, y, w, h, r); c.fill(); c.restore();}
function regler(t) {
  const c = g, kx = kanteX(t), ky = kanteY(t), wx = Math.min(45, Math.round(alterBei(Math.max(kx, CX)))), R = 17;
  text(c, 'Alter', X0, TY + 43, 600, 36, rgb(mixc(SLATE, IVORY, .45)));
  // Alter: heller Bereich beginnt an der Schnittkante, die Beschriftung kehrt sich an der Kante um
  trog(c, CX, TY, X1 - CX, TH, R); helle(c, kx, TY, X1 - kx, TH, R);
  const L = `ab ${wx}`, lx = kx + 38, aussen = 'unter 45', ax = (CX + X45) / 2;
  c.save(); c.beginPath(); c.rect(CX, TY, kx - CX, TH); c.clip(); text(c, aussen, ax, TY + 43, 600, 36, rgb(SLATE, .85), 'center'); c.restore();
  c.save(); rr(c, kx, TY, X1 - kx, TH, R); c.clip(); c.fillStyle = rgb(TINTE, .38); for (const q of [14, 21]) {rr(c, kx + q, TY + 17, 3, TH - 34, 1.5); c.fill();} text(c, L, lx, TY + 43.5, 800, 38, rgb(TINTE), 'left', -.01); text(c, `${LEUTE.filter(l => l.aus > t).length} von 100`, X1 - 22, TY + 43.5, 600, 36, rgb(TINTE, .72), 'right'); c.restore();
  // Geschlecht: gleiche Bauart, senkrecht neben den Reihen der Frauen und Männer
  trog(c, X0, CY, GW, CH, R); helle(c, X0, ky, GW, CY + CH - ky, R);
  const worte = f => {text(c, 'Frauen', X0 + GW / 2, CY + 86, 600, 36, f, 'center'); text(c, 'Männer', X0 + GW / 2, CY + 231, 600, 36, f, 'center');};
  c.save(); c.beginPath(); c.rect(X0, CY, GW, ky - CY); c.clip(); worte(rgb(SLATE, .8)); c.restore();
  c.save(); rr(c, X0, ky, GW, CY + CH - ky, R); c.clip(); worte(rgb(TINTE)); c.fillStyle = rgb(TINTE, .38); for (const q of [12, 19]) {rr(c, X0 + GW / 2 - 20, ky + q, 40, 3, 1.5); c.fill();} c.restore();
}

// ---------- Feld der 100 Wähler ----------
function feld(t) {
  const c = g, kx = kanteX(t), ky = kanteY(t), R = 17;
  trog(c, CX, CY, X1 - CX, CH, R); const x = kx, y = ky, w = X1 - kx, h = CY + CH - ky, rast = Math.max(Math.exp(-((t - T.alter[1] + .02) ** 2) / .006), Math.exp(-((t - T.geschl[1] + .02) ** 2) / .008));
  const q = c.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, rgb(IVORY, .15 + .08 * rast)); q.addColorStop(1, rgb(IVORY, .07 + .05 * rast)); c.fillStyle = q; rr(c, x, y, w, h, R); c.fill(); c.strokeStyle = rgb(IVORY, .55 + .4 * rast); c.lineWidth = 2.5; rr(c, x + 1.25, y + 1.25, w - 2.5, h - 2.5, R - 1); c.stroke();
  const vx = Math.abs(wegX(t + .01) - wegX(t - .01)) / .02, vy = Math.abs(wegY(t + .01) - wegY(t - .01)) / .02, la = ss(20, 260, vx), lb = ss(20, 160, vy);
  if (la > .01) {const z = c.createLinearGradient(kx - 60, 0, kx + 90, 0); z.addColorStop(0, rgb(IVORY, 0)); z.addColorStop(.4, rgb(IVORY, .42 * la)); z.addColorStop(1, rgb(IVORY, 0)); c.fillStyle = z; c.fillRect(kx - 60 < CX ? CX : kx - 60, CY + 2, 150, CH - 4);}
  if (lb > .01) {const z = c.createLinearGradient(0, ky - 44, 0, ky + 66); z.addColorStop(0, rgb(IVORY, 0)); z.addColorStop(.4, rgb(IVORY, .34 * lb)); z.addColorStop(1, rgb(IVORY, 0)); c.fillStyle = z; const ya = Math.max(CY + 2, ky - 44); c.fillRect(kx, ya, X1 - kx, ky + 66 - ya);}
  for (const l of LEUTE) {
    const u = t - l.aus; if (u <= 0) {
      if (l.v < 0) {person(c, l, HELL, 'hell', 1); continue;}
      const v = t - l.los, dy = -5 * Math.exp(-(((v - .04) / .07) ** 2)), k = cl(v / .22), p = P[l.v]; person(c, l, HELL, 'hell', 1 - k, dy); person(c, l, p ? [mixc(p.h, [255, 255, 255], l.v ? .16 : .5), l.v ? p.h : mixc(p.h, [255, 255, 255], .12)] : SONST, p ? p.n : 'sonst', k, dy); continue;
    }
    person(c, l, MATT, 'matt', cl(u / .16)); const f = cl(u / .42); person(c, l, HELL, 'hell', (1 - f) ** 1.6, l.jung ? 22 * f * f : 14 * f * f); // helle Gestalt sinkt ab und verlischt, der Umriss bleibt matt stehen
  }
}

// ---------- Stimmen fliegen in die Balken ----------
function stimmen(t) {
  const c = g; for (const l of WAHL) {
    if (l.v > 4) continue; const u = (t - l.los - .06) / .78; if (u <= 0 || u >= 1.16) continue; const i = l.v, p = P[i], x0 = l.x, y0 = l.y - 36, x3 = bx(i) + BW / 2 + (l.r - .5) * BW * .62, y3 = BASIS - mix(p.a, p.b, bk(i, t)) * S + 8;
    const pkt = k => {const m = 1 - k, y1 = y0 + 150, y2 = y3 - 190; return [m ** 3 * x0 + 3 * m * m * k * x0 + 3 * m * k * k * x3 + k ** 3 * x3, m ** 3 * y0 + 3 * m * m * k * y1 + 3 * m * k * k * y2 + k ** 3 * y3];};
    const kopf = eFlug(Math.min(u, 1)), schwanz = eFlug(cl(u - .20)), col = mixc(p.h, [255, 255, 255], .3), al = ss(0, .08, u) * (1 - ss(1, 1.14, u)); c.lineCap = 'round';
    for (let j = 0; j < 12; j++) {const a = pkt(mix(schwanz, kopf, j / 12)), b = pkt(mix(schwanz, kopf, (j + 1) / 12)); c.strokeStyle = rgb(col, al * .62 * ((j + 1) / 12) ** 1.5); c.lineWidth = 1.5 + 9.5 * j / 12; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke();}
    if (u < 1) {const [x, y] = pkt(kopf); c.fillStyle = rgb(col, al); c.beginPath(); c.arc(x, y, 5.6, 0, 7); c.fill();}
  }
}

// ---------- Balken ----------
function balken(t) {
  const c = g, ruhe = 1 - .52 * ss(.15, .7, t) * (1 - ss(T.flug, T.balken + .1, t)); // während die Auswahl läuft, tritt das alte Ergebnis zurück
  c.save(); c.globalAlpha = ruhe;
  P.forEach((p, i) => {
    const k = bk(i, t), v = mix(p.a, p.b, k), x = bx(i), h = v * S, y = BASIS - h, unter = p.unter ? ss(T.balken + i * .05 + DAU - .45, T.balken + i * .05 + DAU + .05, t) : 0, vh = p.a * S;
    if (h < vh - .5) {c.fillStyle = rgb(p.h, .17); c.fillRect(x, BASIS - vh, BW, vh - h + 6); c.fillStyle = rgb(p.h, .4); c.fillRect(x, BASIS - vh, 1.5, vh - h + 6); c.fillRect(x + BW - 1.5, BASIS - vh, 1.5, vh - h + 6);} // was verloren ging
    c.save(); c.shadowColor = 'rgba(0,3,9,.6)'; c.shadowBlur = 34; c.shadowOffsetX = 10; c.shadowOffsetY = 6; const q = c.createLinearGradient(0, BASIS - 34 * S, 0, BASIS); q.addColorStop(0, rgb(mixc(p.h, [255, 255, 255], .06))); q.addColorStop(1, rgb(p.d)); c.fillStyle = q; rr(c, x, y, BW, h, [6, 6, 0, 0]); c.fill(); c.restore();
    c.save(); rr(c, x, y, BW, h, [6, 6, 0, 0]); c.clip(); let z = c.createRadialGradient(x, y, 0, x, y, 300); z.addColorStop(0, 'rgba(255,255,255,.20)'); z.addColorStop(.5, 'rgba(255,255,255,.05)'); z.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = z; c.fillRect(x, y, BW, h);
    if (unter) {c.fillStyle = rgb(BG, .45 * unter); c.fillRect(x, y, BW, h);} c.fillStyle = rgb(mixc(p.h, [255, 255, 255], .55), .95); c.fillRect(x, y, BW, 3); c.fillStyle = rgb(mixc(p.h, [255, 255, 255], .4), .42); c.fillRect(x, y, 1.5, h); c.fillStyle = 'rgba(0,3,9,.28)'; c.fillRect(x + BW - 1.5, y, 1.5, h);
    const an = Math.exp(-(((t - T.balken - .42) / .28) ** 2)) * .35; if (an > .01) {z = c.createLinearGradient(0, y, 0, y + 70); z.addColorStop(0, `rgba(255,255,255,${an})`); z.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = z; c.fillRect(x, y, BW, 70);} c.restore();
  });
  c.fillStyle = rgb(mixc(SLATE, IVORY, .3), .75); c.fillRect(X0, BASIS, X1 - X0, 2.5);
  // 5-Prozent-Linie
  const y5 = BASIS - 5 * S, hv = Math.exp(-(((t - T.balken - DAU - .12) / .32) ** 2)); c.save(); c.shadowColor = 'rgba(0,3,9,.7)'; c.shadowBlur = 5; c.strokeStyle = rgb(IVORY, .82 + .18 * hv); c.lineWidth = 2.5 + 1.2 * hv; c.setLineDash([11, 8]); c.beginPath(); c.moveTo(X0, y5); c.lineTo(X1, y5); c.stroke(); c.restore();
  text(c, '5 %', X1, y5 - 12, 600, 30, rgb(IVORY, .9), 'right');
  P.forEach((p, i) => { // Marke: echtes Ergebnis aller Wähler
    const x = bx(i) - 9, y = BASIS - p.a * S; c.save(); c.shadowColor = 'rgba(0,3,9,.75)'; c.shadowBlur = 7; c.shadowOffsetY = 2; c.fillStyle = rgb(IVORY); rr(c, x, y - 2, BW + 18, 4, 2); c.fill(); c.restore();
  });
  c.globalAlpha = 1; stimmen(t); c.globalAlpha = ruhe;
  P.forEach((p, i) => { // Zahl und Name
    const v = Math.max(mix(p.a, p.b, bk(i, t)), p.a), cx = bx(i) + BW / 2, by = BASIS - v * S - 20, k = eIO(u01(T.balken + i * .05 + .26, T.balken + i * .05 + .66, t)), px = 82;
    const zahl = (s, dy) => {const w1 = breite(s, 800, px, -.03), w2 = breite('%', 800, 44), x = cx - (w1 + 7 + w2) / 2; text(c, s, x, by + dy, 800, px, rgb(IVORY), 'left', -.03); text(c, '%', x + w1 + 7, by + dy, 800, 44, rgb(IVORY));};
    c.save(); c.beginPath(); c.rect(cx - 90, by - 66, 180, 76); c.clip(); if (k < 1) zahl(p.A, -k * 84); if (k > 0) zahl(p.B, (1 - k) * 84); c.restore();
    if (p.unter) {const q = u01(T.balken + .20 + .48, T.balken + .20 + .80, t), r = 1 - (1 - q) ** 3; if (q > 0) text(c, 'unter', cx, by - 74 + (1 - r) * 14, 600, 34, rgb(IVORY, r), 'center');} // erst wenn die alte Zahl weg ist
    text(c, p.n, cx, BASIS + 48, 600, 38, rgb(IVORY, .92), 'center');
  });
  // Legende der Marke
  const lt = 'echtes Ergebnis', lw = breite(lt, 600, 30); text(c, lt, X1, 944, 600, 30, rgb(mixc(SLATE, IVORY, .6)), 'right'); c.fillStyle = rgb(IVORY); rr(c, X1 - lw - 58, 931, 42, 4, 2); c.fill();
  c.restore();
}

function male(t) {g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H); feld(t); regler(t); balken(t);}

// ---------- WebGL: Teilbilder in linearem Licht mitteln, Hintergrund, Randabdunklung, Körnung ----------
const gl = document.getElementById('c').getContext('webgl2', {alpha: false, antialias: false, preserveDrawingBuffer: true}); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
const VS = `#version 300 es
in vec2 p; out vec2 v; void main(){v=p*.5+.5; gl_Position=vec4(p,0.,1.);}`;
function prog(fs) {const Q = gl.createProgram(); for (const [a, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {const q = gl.createShader(a); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); gl.attachShader(Q, q);} gl.bindAttribLocation(Q, 0, 'p'); gl.linkProgram(Q); return Q;}
const PA = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform vec3 L; uniform float n;
void main(){vec2 q=vec2(v.x*1080.,(1.-v.y)*1920.); vec3 g=mix(vec3(.066,.094,.140),vec3(.030,.038,.054),smoothstep(0.,1.,q.y/1920.));
 float d=length((q-L.xy)*vec2(1.,.8))/700.; g+=vec3(.050,.066,.092)*L.z*exp(-d*d*1.5); float e=length((q-vec2(420.,1180.))*vec2(.8,1.))/560.; g+=vec3(.030,.040,.058)*exp(-e*e*1.7);
 vec2 z=v-.5; g*=1.-.34*smoothstep(.28,.75,length(z*vec2(.86,1.))); vec4 c=texture(b,v); vec3 r=g*(1.-c.a)+c.rgb; o=vec4(pow(max(r,0.),vec3(2.2))/n,1.);}`);
const PB = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform float s;
float h(vec3 p){p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z);}
void main(){vec3 c=pow(texture(b,v).rgb,vec3(1./2.2)); vec2 f=floor(gl_FragCoord.xy); float n=h(vec3(f,s))+h(vec3(f+17.,s+3.))-1.; c+=n*.0125*(1.-.55*dot(c,vec3(.33))); o=vec4(c,1.);}`);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function tex(int, ty) {const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, int, W, H, 0, gl.RGBA, ty, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t;}
const tB = tex(gl.RGBA8, gl.UNSIGNED_BYTE), tA = tex(gl.RGBA32F, gl.FLOAT), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tA, 0);
gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
const uL = gl.getUniformLocation(PA, 'L'), uN = gl.getUniformLocation(PA, 'n'), uS = gl.getUniformLocation(PB, 's'), arg = new URLSearchParams(location.search), OFFEN = .010; // Belichtungszeit 180° bei 50 Bildern/s
const setOv = textebene({TITEL: [['t', -1, 99, '<b class="h">Wenn nur Männer<br>ab 45 wählen</b>']], SUB: [[-1, 3.0, 'Was wäre, wenn nur Männer | ab 45 gewählt hätten?'], [3.06, 99, 'Die Union käme auf 34 Prozent, | die AfD auf 23.']], QUELLEN: [[-1, 'Bundeswahlleiterin, Wahlstatistik 2025 · eigene Rechnung']]});
window.setT = (t, n) => {
  n = n || (t > 4.7 ? 1 : t > T.flug && t < 3.95 ? 18 : 10); setOv(t); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (let i = 0; i < n; i++) {
    const q = Math.max(0, t + (n > 1 ? ((i + .5) / n - .5) * OFFEN : 0)); male(q); gl.useProgram(PA); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(uN, n);
    gl.bindTexture(gl.TEXTURE_2D, tB); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, g.canvas); gl.uniform3f(uL, mix(540, 640, ss(0, 1.2, q)), mix(720, 760, ss(1.2, 2.3, q)), .9); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(PB); gl.uniform1f(uS, Math.round(t * 50) % 97 + 1); gl.bindTexture(gl.TEXTURE_2D, tA); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); return true;
};
if (arg.has('figuren')) { // Prüfblatt der Symbole
  g.fillStyle = '#111a26'; g.fillRect(0, 0, W, H);
  ['w1', 'w2', 'w3', 'w4', 'm1', 'm2', 'm3', 'm4'].forEach((k, i) => {const x = 140 + (i % 4) * 265, y = 700 + (i / 4 | 0) * 700, c = mach(300, 620); c.translate(150, 600); c.scale(2.5, 2.5); figur(c, k); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-in'; c.fillStyle = '#f7f0e2'; c.fillRect(0, 0, 300, 620); g.drawImage(c.canvas, x - 150, y - 600); g.drawImage(sprite(k, HELL, 'hell'), x - 100, y + 6, SW / 3, SH / 3);});
  document.getElementById('ov').remove(); document.getElementById('c').replaceWith(g.canvas);
} else setT(+(arg.get('t') || 0));
window.ready = true;
if (arg.has('spiel')) {const t0 = performance.now(), f = () => {setT(((performance.now() - t0) / 1000) % T.ende, 1); requestAnimationFrame(f);}; f();}
