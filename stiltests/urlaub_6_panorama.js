// Stiltest 6 „Das Jahres-Panorama“: eine flache Plakatlandschaft läuft von Januar bis Dezember, die neun Feiertage hängen als rote Sonnen darüber.
// Reines 2D: Die Ebenen werden einmal mit Canvas 2D gemalt (Farbe und Schatten getrennt), WebGL setzt sie mit Parallaxe, Körnung und Bewegungsunschärfe zusammen.
// setT(t) zeichnet jedes Bild nur aus t.  ?t=<s> zeigt ein Bild, &n=<Teilbilder> legt die Bewegungsunschärfe fest, ?spiel spielt ab.
const Q = new URLSearchParams(location.search), BB = 1080, HH = 1920;

// ---------- Zeiten: Toms Aufnahme (urlaub2027/voice/test_worte.json) ----------
const W = {klaut: .72, vier: 1.28, satz1: 2.52, satz2: 2.853, mai: 2.92, maiEnde: 3.68, okt: 3.88, oktEnde: 4.72, weihn: 5.12, tage: 5.44, fallen: 6.24, jahr: 6.56, wochenende: 8.16, ende: 9.2};
const T = {schnitt: W.klaut - .56, weg: W.klaut - .03, tauch: W.satz1 - .12, mai: W.mai + .06, maiUnter: W.maiEnde - .18, okt: W.okt + .08, oktUnter: W.oktEnde - .10, dez: W.weihn + .06, dez2: W.tage + .02, dezUnter: W.fallen, unten: W.fallen + .95,
  landung: [W.jahr + .42, W.jahr + .68, W.jahr + .94, W.jahr + 1.20], fest: W.wochenende + .04};

// ---------- Hilfen ----------
const kl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => {const k = kl((x - a) / (b - a)); return k * k * (3 - 2 * k);};
const rng = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
const bez = (x1, y1, x2, y2) => x => {
  if (x <= 0) return 0; if (x >= 1) return 1; let a = 0, b = 1, u = x;
  for (let i = 0; i < 22; i++) {u = (a + b) / 2; if (3 * u * (1 - u) ** 2 * x1 + 3 * u * u * (1 - u) * x2 + u ** 3 < x) a = u; else b = u;}
  return 3 * u * (1 - u) ** 2 * y1 + 3 * u * u * (1 - u) * y2 + u ** 3;
};
const FAHRT = bez(.66, -.03, .16, 1.012), AUS = bez(.16, .9, .3, 1), KURZ = bez(.6, 0, .2, 1.15), LINIE = bez(.5, 0, .3, 1), TAUCH = bez(.60, 0, .14, 1);
const backOut = (x, s = 1.25) => {x = kl(x) - 1; return x * x * ((s + 1) * x + s) + 1;}, st = (t, a, d, e = AUS) => e(kl((t - a) / d));
const feder = (t, f = 3, d = 6) => t <= 0 ? 0 : Math.exp(-d * t) * Math.sin(t * f * 6.2832);
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), mix = (a, b, k) => {const p = hex(a), q = hex(b); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * kl(k)).toString(16).padStart(2, '0')).join('');};
const kurve = p => x => {   // weiche Linie durch Stützpunkte
  if (x <= p[0][0]) return p[0][1]; const n = p.length; if (x >= p[n - 1][0]) return p[n - 1][1];
  let i = 0; while (p[i + 1][0] < x) i++;
  const m = j => j <= 0 || j >= n - 1 ? 0 : (p[j + 1][1] - p[j - 1][1]) / (p[j + 1][0] - p[j - 1][0]), h = p[i + 1][0] - p[i][0], u = (x - p[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * p[i][1] + (u3 - 2 * u2 + u) * h * m(i) + (3 * u2 - 2 * u3) * p[i + 1][1] + (u3 - u2) * h * m(i + 1);
};

// ---------- Farben: fünf Töne, alles andere ist aus ihnen gemischt ----------
const NACHT = '#10243A', PETROL = '#2B6275', SALBEI = '#7C9A70', CREME = '#F6E9CF', GOLD = '#E3A540', ROT = '#E01E2B';
const ROST = mix(mix(GOLD, ROT, .38), NACHT, .22), SCHNEE = mix(CREME, '#DDEBF2', .55), WEISS = mix(CREME, '#FFFFFF', .3);

// ---------- Ebenen malen: Welt = Übersichtsbild in Pixeln, das Jahr läuft von x 0 bis 1080 ----------
const XA = -70, XB = 1270, K = 2.9;
const neu = (w, h) => {const c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); return c;};
const ebene = (y0, y1) => {
  const a = neu((XB - XA) * K, (y1 - y0) * K), b = neu(a.width / 2, a.height / 2), c = a.getContext('2d'), s = b.getContext('2d');
  c.setTransform(K, 0, 0, K, -XA * K, -y0 * K); s.setTransform(K / 2, 0, 0, K / 2, -XA * K / 2, -y0 * K / 2); return {a, b, c, s, y0, y1};
};
// form: Fläche füllen; dazu Schatten 'd', Licht 'h', Glühen 'g' als Verläufe: ['d', x0, y0, x1, y1, von, bis] oder rund ['d', x, y, r0, r1, von, bis, 'r']
const kan = {d: v => `rgb(${v * 255 | 0},0,0)`, h: v => `rgb(0,${v * 255 | 0},0)`, g: v => `rgb(0,0,${v * 255 | 0})`};
function form(E, pfad, fuell, ...sch) {
  const {c, s} = E;
  if (fuell) {c.fillStyle = fuell; c.beginPath(); pfad(c); c.fill();}
  s.save(); s.beginPath(); pfad(s); if (fuell) {s.fillStyle = '#000'; s.fill();} s.clip(); s.globalCompositeOperation = 'lighter';
  for (const [k, a, b, d, e, v, w, r] of sch) {
    const g = r ? s.createRadialGradient(a, b, d, a, b, e) : s.createLinearGradient(a, b, d, e);
    g.addColorStop(0, kan[k](v)); g.addColorStop(1, kan[k](w)); s.fillStyle = g; s.fillRect(XA, E.y0, XB - XA, E.y1 - E.y0);
  }
  s.restore();
}
const grad = (c, stops) => {const g = c.createLinearGradient(XA, 0, XB, 0); for (const [x, f] of stops) g.addColorStop(kl((x - XA) / (XB - XA)), f); return g;};
const huegel = (f, unten, x0 = XA, x1 = XB) => c => {c.moveTo(x0, unten); for (let x = x0; x <= x1; x += 2) c.lineTo(x, f(x)); c.lineTo(x1, f(x1)); c.lineTo(x1, unten); c.closePath();};
const poly = (...p) => c => {c.moveTo(...p[0]); for (let i = 1; i < p.length; i++) c.lineTo(...p[i]); c.closePath();};
const kreis = (x, y, r) => c => {c.moveTo(x + r, y); c.arc(x, y, r, 0, 7);};
const strich = (c, f, b, pfad) => {c.strokeStyle = f; c.lineWidth = b; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); pfad(c); c.stroke();};

const yM = kurve([[-70, 1040], [60, 1056], [150, 1064], [235, 1044], [325, 1058], [412, 1050], [472, 1078], [512, 1142], [560, 1174], [612, 1170], [640, 1118], [664, 1076], [700, 1060], [770, 1042], [850, 1058], [925, 1040], [1010, 1054], [1100, 1034], [1270, 1044]]);
const yN = kurve([[-70, 1104], [45, 1130], [130, 1112], [215, 1137], [300, 1120], [390, 1142], [470, 1132], [530, 1182], [580, 1206], [640, 1190], [700, 1142], [770, 1126], [850, 1146], [950, 1126], [1040, 1140], [1130, 1118], [1270, 1128]]);
const yV = kurve([[-70, 1206], [60, 1226], [170, 1242], [290, 1230], [390, 1250], [500, 1242], [590, 1268], [680, 1250], [770, 1242], [870, 1254], [970, 1242], [1080, 1218], [1270, 1208]]);
const UFER = 1318, GLEIS = 1097;

function tanne(E, x, y, h, f, schnee = 0) {   // Stufen mit gebogener Unterkante, Schnee liegt als Haube darauf
  const n = 4, w = h * .25; strich(E.c, mix(f, NACHT, .5), h * .05, c => {c.moveTo(x, y - h * .12); c.lineTo(x, y);});
  for (let i = n - 1; i >= 0; i--) {
    const a = y - h + h * .84 * i * .22, b = y - h + h * .92 * (i + 1.25) / (n + .25), k = w * (.36 + .64 * (i + 1) / n), st = (u, m) => c => {c.moveTo(x, a); c.quadraticCurveTo(x + k * .30 * m, lerp(a, b, .62), x + k * m, b - u); c.quadraticCurveTo(x, b + (b - a) * .17 - u * 1.25, x - k * m, b - u); c.quadraticCurveTo(x - k * .30 * m, lerp(a, b, .62), x, a);};
    form(E, st(0, 1), f, ['d', 0, a, 0, b, i ? .9 : .2, 0], ['d', x - k * .2, 0, x + k, 0, 0, .6]);
    if (schnee) form(E, st((b - a) * .20, .84), schnee, ['d', x - k * .15, 0, x + k * .7, 0, 0, .85], ['d', 0, a, 0, lerp(a, b, .6), i ? .55 : 0, 0]);
  }
}
function laub(E, x, y, h, f, z, spitz = .5) {   // Herbstbaum: blattförmige Krone, rechte Hälfte im Schatten, Stamm und Äste als feine Linien
  const w = h * (.25 + z() * .07), o = y - h, u = y - h * .17, m = lerp(u, o, .40), pf = c => {c.moveTo(x, o); c.bezierCurveTo(x + w * lerp(1, .45, spitz), o + h * .06, x + w * 1.15, m - h * .10, x + w, m + h * .08); c.bezierCurveTo(x + w * .85, u, x + w * .3, u, x, u); c.bezierCurveTo(x - w * .3, u, x - w * .85, u, x - w, m + h * .08); c.bezierCurveTo(x - w * 1.15, m - h * .10, x - w * lerp(1, .45, spitz), o + h * .06, x, o);};
  form(E, pf, f, ['d', x - w * .1, 0, x + w * .9, 0, .05, .85], ['h', x - w * .5, m - h * .15, 0, w * 1.1, .75, 0, 'r'], ['d', 0, m, 0, u, 0, .35]);
  const l = mix(f, NACHT, .62); strich(E.c, l, h * .032, c => {c.moveTo(x, y); c.lineTo(x, o + h * .30);}); strich(E.c, l, h * .018, c => {for (const [v, q] of [[.42, 1], [.54, -1], [.64, 1]]) {c.moveTo(x, y - h * v + h * .06); c.lineTo(x + q * w * .48, y - h * v - h * .07);}});
}
function krone(E, x, y, r, f, z, stamm = NACHT) {   // runder Baum aus mehreren Kreisen, Licht von links oben
  const k = []; for (let i = 0; i < 6; i++) {const a = i / 6 * 6.283 + z() * .7; k.push([x + Math.cos(a) * r * .46, y + Math.sin(a) * r * .36, r * (.52 + z() * .16)]);} k.push([x, y - r * .1, r * .72]);
  if (stamm) strich(E.c, stamm, Math.max(.8, r * .13), c => {c.moveTo(x, y + r * 1.55); c.lineTo(x, y);});
  form(E, c => k.forEach(q => kreis(...q)(c)), f, ['d', x - r * .5, y - r * .5, x + r * .75, y + r * .85, 0, .95], ['h', x - r * .45, y - r * .55, 0, r * .95, .85, 0, 'r']);
}
function pappel(E, x, y, h, f) {
  const w = h * .15; strich(E.c, NACHT, h * .025, c => {c.moveTo(x, y - h * .12); c.lineTo(x, y);});
  form(E, c => {c.moveTo(x, y - h); c.bezierCurveTo(x + w * 1.1, y - h * .7, x + w * 1.25, y - h * .22, x, y - h * .06); c.bezierCurveTo(x - w * 1.25, y - h * .22, x - w * 1.1, y - h * .7, x, y - h);}, f, ['d', x - w * .3, 0, x + w, 0, 0, .95], ['h', x - w, 0, x, 0, .6, 0]);
}
function haus(E, x, y, b, h, o = {}) {   // Giebel links, Längsseite rechts
  const {wand = CREME, dach = NACHT, schnee, licht, seite = 1.25} = o, g = b * .5, w2 = b * seite, dh = h * .62, u = b * .09, df = schnee || dach;
  form(E, poly([x + b, y - h], [x + b + w2, y - h], [x + b + w2, y], [x + b, y]), mix(wand, NACHT, .30), ['d', 0, y - h, 0, y, .75, .1]);
  form(E, poly([x, y], [x, y - h], [x + g, y - h - dh], [x + b, y - h], [x + b, y]), wand, ['d', 0, y - h * .4, 0, y + h * .3, 0, .5]);
  form(E, poly([x + b + w2 * .5, y - h - dh * .5], [x + b + w2 * .5, y - h - dh * 1.45], [x + b + w2 * .64, y - h - dh * 1.45], [x + b + w2 * .64, y - h - dh * .5]), mix(wand, NACHT, .45));
  form(E, poly([x + g, y - h - dh], [x + g + w2, y - h - dh], [x + b + w2 + u, y - h + u * 1.2], [x + b + u, y - h + u * 1.2]), df, ['d', x + g, 0, x + b + w2, 0, schnee ? .1 : 0, .5]);
  form(E, poly([x + g, y - h - dh - u], [x + g, y - h - dh + u * .9], [x - u, y - h + u * 1.9], [x - u * 1.4, y - h + u * .4]), df);
  form(E, poly([x + g, y - h - dh - u], [x + g, y - h - dh + u * .9], [x + b + u, y - h + u * 1.9], [x + b + u * 1.4, y - h + u * .4]), mix(df, NACHT, .35));
  const q = (fx, fy, fw, fh) => {
    E.c.fillStyle = licht ? mix(GOLD, CREME, .35) : mix(PETROL, NACHT, .4); E.c.fillRect(fx, fy, fw, fh);
    if (licht) form(E, c => c.rect(fx - 9 * fw, fy - 9 * fh, 19 * fw, 19 * fh), null, ['g', fx + fw / 2, fy + fh / 2, 0, fh * 1.9, .26, 0, 'r']);
  };
  q(x + b * .22, y - h * .72, b * .18, h * .34); q(x + b * .60, y - h * .72, b * .18, h * .34); for (let i = 0; i < 3; i++) q(x + b + w2 * (.14 + i * .29), y - h * .70, b * .17, h * .34);
}
function kirche(E, x, y, h, o = {}) {
  const {wand = CREME, dach = PETROL, schnee, licht} = o, b = h * .17;
  haus(E, x + b * .8, y, b * 1.25, h * .26, {wand, dach, schnee, licht, seite: 1.9});
  form(E, c => c.rect(x, y - h * .56, b, h * .56), wand, ['d', x, 0, x + b, 0, 0, .8]);
  form(E, poly([x - b * .16, y - h * .55], [x + b * .5, y - h], [x + b * 1.16, y - h * .55]), schnee ? mix(schnee, NACHT, .08) : dach, ['d', x + b * .4, 0, x + b * .6, 0, 0, .7]);
  E.c.fillStyle = licht ? mix(GOLD, CREME, .3) : mix(PETROL, NACHT, .5); E.c.beginPath(); E.c.arc(x + b * .5, y - h * .43, b * .2, Math.PI, 0); E.c.rect(x + b * .3, y - h * .43, b * .4, h * .08); E.c.fill();
  if (licht) form(E, c => c.rect(x - 20, y - h, 60, h), null, ['g', x + b * .5, y - h * .42, 0, h * .12, .3, 0, 'r']);
  strich(E.c, schnee || dach, h * .012, c => {c.moveTo(x + b * .5, y - h * .98); c.lineTo(x + b * .5, y - h * 1.08); c.moveTo(x + b * .32, y - h * 1.04); c.lineTo(x + b * .68, y - h * 1.04);});
}
function berg(E, x, spitze, wl, wr, fuss, hell, dunkel, fels, z) {   // Gipfel mit Lichtseite links, Schattenseite rechts und Felsbändern
  const h = fuss - spitze, grat = [[x, spitze]], n = 7; let gx = x; for (let i = 1; i <= n; i++) {gx += (z() - .42) * wr * .13; grat.push([gx, spitze + h * i / n]);}
  const kante = (w, s) => {const p = [[x, spitze]]; for (let i = 1; i <= 8; i++) {const k = i / 8; p.push([x + s * w * k + (z() - .5) * w * .07, spitze + h * Math.pow(k, .92) + (z() - .5) * h * .03]);} return p;}, L = kante(wl, -1), R = kante(wr, 1), zur = grat.slice().reverse();
  form(E, poly(...L, [x - wl, fuss + 5], [gx, fuss + 5], ...zur), hell, ['d', 0, spitze + h * .35, 0, fuss, 0, .42], ['h', x - wl * .2, spitze, 0, h * .5, .5, 0, 'r']);
  form(E, poly(...R, [x + wr, fuss + 5], [gx, fuss + 5], ...zur), dunkel, ['d', x, 0, x + wr, 0, .55, 0], ['d', 0, spitze + h * .5, 0, fuss, 0, .3]);
  for (let i = 0; i < 9; i++) {
    const k = .28 + z() * .5, s = z() < .55 ? -1 : 1, w = (s < 0 ? wl : wr) * k, px = x + s * w * (.25 + z() * .5), py = spitze + h * (k + .06), l = h * (.09 + z() * .14);
    form(E, poly([px, py], [px + s * l * .55, py + l], [px + s * l * .18, py + l * .8], [px - s * l * .12, py + l * 1.05]), s < 0 ? mix(hell, fels, .55) : mix(dunkel, fels, .7));
  }
}

function hang(E, f, x0, unten, links, farben, breite = 120, li = .5, rau = 0) {   // nächster Hang schiebt sich mit gewölbter Kante vor den vorigen (links = kommt von links, sonst von rechts)
  const y0 = f(x0), s = links ? 1 : -1, tief = unten - y0, kante = v => [x0 + s * breite * (Math.sqrt(v * 1.05) * .82 + v * .2) + rau * Math.sin(v * 31) * v, y0 + tief * v * .86], P = Array.from({length: 61}, (_, i) => kante((i / 60) ** 1.7));
  form(E, c => {if (links) {c.moveTo(XA, unten); for (let x = XA; x < x0; x += 2) c.lineTo(x, f(x) - .8);} else {c.moveTo(XB, unten); for (let x = XB; x > x0; x -= 2) c.lineTo(x, f(x) - .8);} for (const p of P) c.lineTo(...p); c.lineTo(P[60][0], unten); c.closePath();}, grad(E.c, farben), ['h', 0, y0 - 8, 0, y0 + 28, li, 0], ['d', 0, y0 + 40, 0, Math.max(y0 + 110, unten - 60), 0, .85]);
  E.s.save(); E.s.globalCompositeOperation = 'lighter'; for (const [b, v] of [[16, .10], [9, .12], [4, .14]]) {E.s.strokeStyle = kan.h(v * li * 2); E.s.lineWidth = b; E.s.beginPath(); P.forEach((p, i) => i < 46 && E.s[i ? 'lineTo' : 'moveTo'](p[0] - s * b * .5, p[1] + b * .3)); E.s.stroke();} E.s.restore();
}
function malen() {
  const z = rng(2027), bogen = (cx, f) => {cx.fillStyle = f; cx.beginPath(); cx.rect(470, GLEIS, 196, 17); for (let i = 0; i < 9; i++) {const x = 478 + i * 19.6 + 9.8; cx.moveTo(x - 7.4, GLEIS + 17.2); cx.lineTo(x - 7.4, GLEIS + 11.4); cx.arc(x, GLEIS + 11.4, 7.4, Math.PI, 0); cx.lineTo(x + 7.4, GLEIS + 17.2); cx.closePath();} cx.fill('evenodd');};
  // --- Fern: Gipfel, Meer, ferne Höhen
  const F = ebene(850, 1240), meer = F.c.createLinearGradient(0, 1046, 0, 1200); meer.addColorStop(0, mix(PETROL, CREME, .42)); meer.addColorStop(.25, mix(PETROL, CREME, .2)); meer.addColorStop(1, mix(PETROL, NACHT, .12));
  form(F, c => c.rect(440, 1046, 320, 190), meer, ['h', 0, 1046, 0, 1064, .5, 0]);
  for (let i = 0; i < 60; i++) {const y = 1050 + Math.pow(z(), 1.5) * 120, l = 6 + (y - 1046) * .26 * (.6 + z()), x = 470 + z() * 250; strich(F.c, CREME + '66', .5 + (y - 1046) * .008, c => {c.moveTo(x, y); c.quadraticCurveTo(x + l / 2, y - .8, x + l, y);});}
  form(F, c => {c.moveTo(560, 1047); c.bezierCurveTo(576, 1036, 590, 1029, 603, 1034); c.bezierCurveTo(616, 1030, 632, 1040, 646, 1047); c.closePath();}, mix(PETROL, CREME, .48), ['d', 580, 0, 646, 0, 0, .5]);
  const blau = mix(PETROL, CREME, .55), fern = kurve([[-70, 1000], [60, 1010], [180, 1004], [250, 1018], [330, 1010], [410, 1024], [466, 1045], [486, 1056], [497, 1080], [504, 1122], [510, 1240], [655, 1240], [682, 1110], [716, 1044], [780, 1024], [850, 1018], [900, 1012], [1010, 1008], [1270, 1000]]);
  for (const [x, s, a, b, h, d] of [[-40, 938, 100, 90, SCHNEE, mix(PETROL, CREME, .52)], [148, 930, 82, 96, SCHNEE, mix(PETROL, CREME, .50)], [62, 872, 118, 112, WEISS, mix(PETROL, CREME, .44)], [250, 968, 74, 86, mix(SCHNEE, blau, .25), mix(PETROL, CREME, .56)]]) berg(F, x, s, a, b, 1058, h, d, mix(PETROL, NACHT, .25), z);
  for (const [x, s, a, b] of [[884, 1000, 62, 66], [1118, 978, 110, 96], [975, 992, 84, 80], [1040, 984, 66, 74], [1206, 968, 90, 90]]) berg(F, x, s, a, b, 1058, mix(SCHNEE, PETROL, .48), mix(PETROL, NACHT, .42), mix(NACHT, PETROL, .3), z);
  form(F, huegel(fern, 1240, XA, 510), grad(F.c, [[0, mix(SCHNEE, PETROL, .30)], [200, mix(blau, SALBEI, .35)], [390, mix(SALBEI, CREME, .36)], [500, mix(SALBEI, CREME, .3)]]), ['h', 0, 1000, 0, 1040, .35, 0], ['d', 0, 1030, 0, 1090, 0, .5]);
  form(F, huegel(fern, 1240, 686, XB), grad(F.c, [[690, mix(GOLD, CREME, .45)], [770, mix(GOLD, ROST, .30)], [850, mix(ROST, PETROL, .45)], [930, mix(PETROL, NACHT, .30)], [1060, mix(PETROL, NACHT, .42)]]), ['h', 0, 1006, 0, 1040, .3, 0], ['d', 0, 1030, 0, 1090, 0, .55]);
  for (let x = 705; x < 850; x += 3.4 + z() * 2) krone(F, x, fern(x) + 1, 3.6 + z() * 2.6, mix(mix(GOLD, ROST, z() * .75), CREME, .18), z, 0);
  for (let x = 206; x < 300; x += 2.6 + z() * 3) if (z() < .7) tanne(F, x, fern(x) + 2, 7 + z() * 5, mix(PETROL, SALBEI, .35 + z() * .3));

  // --- Mitte: Felder, Leuchtturm, Viadukt, verschneite Hänge
  const M = ebene(985, 1360), vf = mix(CREME, PETROL, .22), mf = [[0, mix(SALBEI, CREME, .16)], [205, mix(SALBEI, CREME, .22)], [300, mix(SALBEI, GOLD, .18)], [520, mix(SALBEI, GOLD, .10)]];
  for (let i = 0; i < 9; i++) {const x = 478 + i * 19.6; form(M, poly([x - 2.3, GLEIS], [x + 2.3, GLEIS], [x + 3.4, 1200], [x - 3.4, 1200]), vf, ['d', x - 2, 0, x + 3, 0, 0, .8]);}   // Viadukt über die Bucht
  bogen(M.c, vf); bogen(M.s, '#000'); M.c.fillStyle = mix(vf, NACHT, .5); M.c.fillRect(470, GLEIS - 1, 196, 2);
  form(M, huegel(yM, 1360), grad(M.c, mf), ['h', 0, 1040, 0, 1074, .55, 0], ['d', 0, 1080, 0, 1150, 0, .7]);
  // Felder im Frühling und Mai: Die Ackerreihen laufen auf den Hang zu
  const feld = (a, b, v0, v1, f, linie, n, zug, kopf) => {
    const hang = 64, P = (u, v) => {const x = lerp(a, b, u) + (u - .5) * (b - a) * .42 * (v - v0) / (v1 - v0) + zug * (v - v0); return [x, yM(x) + 3 + hang * v];}, [, ym] = P(.5, v0);
    const pf = c => {c.moveTo(...P(0, v0)); for (let i = 1; i <= 24; i++) c.lineTo(...P(i / 24, v0)); for (let i = 1; i <= 8; i++) c.lineTo(...P(1, lerp(v0, v1, i / 8))); for (let i = 23; i >= 0; i--) c.lineTo(...P(i / 24, v1)); for (let i = 7; i > 0; i--) c.lineTo(...P(0, lerp(v0, v1, i / 8))); c.closePath();};
    form(M, pf, f, ['h', 0, ym, 0, ym + hang * (v1 - v0), .55, 0], ['d', 0, ym, 0, ym + hang * (v1 - v0) * 1.5, 0, .55]);
    M.c.save(); M.c.beginPath(); pf(M.c); M.c.clip(); M.c.fillStyle = linie; const w = (b - a) / n;
    for (let i = 0; i <= n; i++) {const p = P(i / n, v0), q = P(i / n, v1); M.c.beginPath(); M.c.moveTo(p[0] - w * .10, p[1] - 1); M.c.lineTo(p[0] + w * .10, p[1] - 1); M.c.lineTo(q[0] + w * .26, q[1] + 1); M.c.lineTo(q[0] - w * .26, q[1] + 1); M.c.fill();} M.c.restore();
    for (let i = 0; i < kopf; i++) {const [x, y] = P(i / kopf, v0); if (z() < .86) krone(M, x, y - 1.2, 1.7 + z() * 1.5, mix(PETROL, SALBEI, .45 + z() * .3), z, 0);}
  };
  const raps = mix(GOLD, CREME, .16), wiese = mix(SALBEI, CREME, .30);
  feld(168, 232, .02, .75, mix(SALBEI, CREME, .38), mix(SALBEI, NACHT, .06) + '88', 9, 14, 16); feld(236, 292, .10, .9, mix(SALBEI, PETROL, .16), mix(SALBEI, CREME, .25) + '77', 8, -6, 14);
  feld(296, 346, 0, .82, raps, mix(GOLD, ROST, .22), 9, 10, 0); feld(350, 404, .10, 1, wiese, mix(SALBEI, PETROL, .22) + '99', 10, -6, 18); feld(404, 456, 0, .62, raps, mix(GOLD, ROST, .22), 9, -16, 14);
  // Januar: Schnee mit Skispuren, Oktober: Waldreihen, Dezember: Schneehang mit Tannen
  const herbst = v => mix(mix(mix(GOLD, CREME, .10), ROST, Math.min(1, z() * 1.08)), NACHT, .03 + v * .20), reihen = (E, f, x0, x1, n, dy, h0, h1, ab, luecke) => {for (let r = 0; r < n; r++) {const v = r / Math.max(1, n - 1), h = lerp(h0, h1, v); for (let x = x0 + z() * 5; x < x1; x += h * (.36 + z() * .16)) {const y = f(x) + 3 + r * dy + z() * 2; if (luecke && luecke(x, y)) continue; laub(E, x, y, h * (.86 + z() * .30), z() < .10 ? mix(mix(PETROL, SALBEI, .2), NACHT, .1 + v * .2) : herbst(ab + v * .8), z, z());}}};
  hang(M, yM, 498, 1360, 0, [[498, mix(GOLD, CREME, .60)], [660, mix(GOLD, CREME, .64)]], 30, .5); hang(M, yM, 668, 1360, 0, [[668, mix(SALBEI, GOLD, .60)], [735, mix(GOLD, ROST, .12)], [880, mix(GOLD, ROST, .45)]], 12, .5);
  reihen(M, yM, 682, 900, 5, 11, 15, 21, 0);
  hang(M, yM, 118, 1360, 1, [[0, mix(SCHNEE, PETROL, .10)], [240, mix(SCHNEE, PETROL, .16)]], 105, .5, 3); hang(M, yM, 902, 1360, 0, [[780, mix(PETROL, SCHNEE, .40)], [960, mix(PETROL, SCHNEE, .46)], [1080, mix(PETROL, SCHNEE, .34)]], 112, .5, 3);
  for (const [a, b] of [[34, 100], [40, 112]]) strich(M.c, mix(SCHNEE, PETROL, .38), .7, c => {c.moveTo(a, yM(a) + 2); c.bezierCurveTo(a + 34, yM(a) + 16, a + 4, yM(a) + 30, b, yM(b) + 58);});
  for (let i = 0; i < 30; i++) {const x = -60 + z() * 184, y = yM(x) + 2 + i / 30 * 26; tanne(M, x, y, 9 + z() * 7 + i * .1, mix(PETROL, NACHT, .25 + z() * .3), z() < .7 ? SCHNEE : 0);}
  for (let i = 0; i < 84; i++) {const v = i / 84, x = 904 - v * 40 + z() * 350, y = yM(x) + 1 + v * 44; if (Math.sin(x * .07) + z() > .1) tanne(M, x, y, 10 + v * 9 + z() * 5, mix(PETROL, NACHT, .55 + z() * .25), z() < .8 ? mix(SCHNEE, PETROL, .26) : 0);}
  strich(M.c, mix(CREME, SALBEI, .55), 4, c => {c.moveTo(150, GLEIS + 1); c.lineTo(474, GLEIS + 1);}); strich(M.c, mix(NACHT, SALBEI, .4), 1, c => {c.moveTo(150, GLEIS - .6); c.lineTo(474, GLEIS - .6);});
  // Leuchtturm auf der Klippe
  {const rand = []; for (let x = 634; x <= 672; x += 2) rand.push([x, yM(x) - .6]); form(M, poly([622, 1215], [628, 1160], ...rand, [676, 1086], [671, 1100], [679, 1116], [672, 1134], [682, 1152], [674, 1176], [684, 1215]), mix(CREME, GOLD, .14), ['d', 632, 0, 682, 0, 0, .95], ['h', 634, 1090, 0, 40, .6, 0, 'r']);
    for (const [x, y, l] of [[646, 1128, 14], [652, 1142, 18], [640, 1156, 12], [656, 1164, 16], [645, 1178, 20]]) strich(M.c, mix(CREME, NACHT, .30), .8, c => {c.moveTo(x, y); c.lineTo(x + l * .4, y - 1.6); c.lineTo(x + l, y + .6);});}
  form(M, c => {c.moveTo(653, GLEIS + 1); c.lineTo(653, GLEIS - 6.6); c.arc(658.5, GLEIS - 6.6, 5.5, Math.PI, 0); c.lineTo(664, GLEIS + 1); c.closePath();}, mix(NACHT, PETROL, .12));
  {
    const x = 668, y = yM(668) + 3, h = 50, w = v => 5 - 1.7 * v; form(M, poly([x - 5, y], [x - 3.3, y - h], [x + 3.3, y - h], [x + 5, y]), CREME, ['d', x - 3, 0, x + 5, 0, 0, .85]);
    for (const [a, b] of [[.18, .36], [.56, .74]]) form(M, poly([x - w(a), y - h * a], [x - w(b), y - h * b], [x + w(b), y - h * b], [x + w(a), y - h * a]), PETROL, ['d', x - 3, 0, x + 5, 0, 0, .8]);
    M.c.fillStyle = NACHT; M.c.fillRect(x - 4.8, y - h - 1.6, 9.6, 1.8); M.c.fillStyle = mix(GOLD, CREME, .4); M.c.fillRect(x - 2.6, y - h - 7.4, 5.2, 6); form(M, poly([x - 3.8, y - h - 7.2], [x, y - h - 11.5], [x + 3.8, y - h - 7.2]), NACHT);
    form(M, c => c.rect(x - 30, y - h - 34, 60, 60), null, ['g', x, y - h - 4.5, 0, 16, .55, 0, 'r']); haus(M, x + 7, y + 1, 7, 6.5, {dach: PETROL});
  }

  // --- Nah: Wälder, Dorf, Kirschbäume
  const N = ebene(1010, 1420), nf = [[0, mix(SALBEI, PETROL, .22)], [205, mix(SALBEI, PETROL, .24)], [300, mix(SALBEI, PETROL, .34)], [520, mix(SALBEI, PETROL, .42)]];
  for (let i = 0; i < 9; i++) {const x = 326 + 136 * (i + z() * .8) / 9; if (Math.abs(x - 398) > 22) krone(N, x, yN(x) - 6.5 - z() * 3, 6.5 + z() * 3.2, z() < .55 ? WEISS : mix(SALBEI, PETROL, .3 + z() * .25), z);}
  form(N, huegel(yN, 1420), grad(N.c, nf), ['h', 0, 1112, 0, 1150, .42, 0], ['d', 0, 1150, 0, 1250, 0, .95]);
  form(N, c => {const a = 398, b = 352; c.moveTo(a, yN(a)); c.bezierCurveTo(a + 14, yN(a) + 26, b - 30, yN(b) + 44, b - 40, 1330); c.lineTo(b + 14, 1330); c.bezierCurveTo(b + 6, yN(b) + 48, a + 26, yN(a) + 26, a + 3.4, yN(a)); c.closePath();}, mix(CREME, SALBEI, .38), ['d', 0, 1150, 0, 1230, 0, .85]);
  haus(N, 408, yN(414) + 7, 13, 11, {dach: mix(PETROL, NACHT, .35)}); pappel(N, 402, yN(402) + 5, 34, mix(PETROL, SALBEI, .35)); pappel(N, 446, yN(446) + 5, 30, mix(PETROL, SALBEI, .25)); pappel(N, 453, yN(453) + 5, 24, mix(PETROL, SALBEI, .4));
  for (let i = 0; i < 26; i++) {const x = 172 + z() * 300, y = yN(x) + 12 + i / 26 * 32; if (Math.abs(x - lerp(400, 372, (y - 1140) / 100)) < 24) continue; const r = 4.6 + (y - 1130) * .055; krone(N, x, y - r * 1.4, r, z() < .5 ? WEISS : mix(SALBEI, PETROL, .28 + z() * .3), z);}
  kirche(N, 236, yN(240) + 5, 46, {dach: PETROL});
  hang(N, yN, 104, 1420, 1, [[0, mix(SCHNEE, PETROL, .22)], [240, mix(SCHNEE, PETROL, .22)]], 118, .45, 3);
  for (let i = 0; i < 26; i++) {const x = -60 + z() * 170 + i * .9, y = yN(x) + 3 + i / 26 * 52; if (x > 78 && x < 122 && y < 1150) continue; tanne(N, x, y, 20 + z() * 16, mix(PETROL, NACHT, .35 + z() * .3), SCHNEE);} haus(N, 88, yN(95) + 6, 13, 11, {wand: mix(GOLD, NACHT, .55), schnee: CREME, licht: 1});
  hang(N, yN, 498, 1420, 0, [[430, mix(GOLD, CREME, .42)], [560, mix(GOLD, CREME, .56)], [680, mix(GOLD, CREME, .50)]], 74, .5);
  for (const [x, y, r, f] of [[514, 1196, 8.5, CREME], [534, 1206, 9.5, mix(PETROL, CREME, .15)], [557, 1212, 9, GOLD], [577, 1224, 10, CREME]]) {   // Sonnenschirme
    form(N, c => c.ellipse(x + 7, y + 1, 9, 1.8, 0, 0, 7), null, ['d', x + 7, y, 0, 12, .7, .4, 'r']); strich(N.c, NACHT, .8, c => {c.moveTo(x, y); c.lineTo(x + 1.6, y - r * 1.7);});
    form(N, c => {c.moveTo(x - r + 1.6, y - r * 1.35); c.quadraticCurveTo(x - r * .6 + 1.6, y - r * 2.35, x + 1.6, y - r * 2.4); c.quadraticCurveTo(x + r * .8 + 1.6, y - r * 2.3, x + r + 1.6, y - r * 1.35); c.quadraticCurveTo(x + 1.6, y - r * 1.6, x - r + 1.6, y - r * 1.35);}, f, ['d', x - r * .2, 0, x + r, 0, 0, .8]);
  }
  // Oktober: dichter Wald mit Hütte
  hang(N, yN, 688, 1420, 0, [[640, mix(GOLD, SALBEI, .45)], [730, mix(GOLD, ROST, .50)], [880, mix(ROST, NACHT, .14)]], 66, .5);
  reihen(N, yN, 694, 900, 5, 13, 26, 36, .12, (x, y) => x > 738 && x < 802 && y < 1156); haus(N, 752, yN(762) + 9, 17, 14, {dach: mix(ROST, NACHT, .6), licht: 1}); laub(N, 744, yN(744) + 13, 34, mix(GOLD, ROST, .2), z, .3); laub(N, 797, yN(797) + 13, 30, mix(GOLD, ROST, .7), z, .7);
  hang(N, yN, 898, 1420, 0, [[760, mix(PETROL, SCHNEE, .26)], [960, mix(PETROL, SCHNEE, .24)], [1080, mix(PETROL, SCHNEE, .12)]], 140, .4, 3);
  // Dezember: Dorf mit Kirche
  const dorf = {wand: mix(PETROL, CREME, .30), schnee: mix(SCHNEE, PETROL, .14), licht: 1};
  for (let i = 0; i < 36; i++) {const x = 902 + z() * 350, y = yN(x) + 2 + i / 36 * 14; if (x > 898 && x < 1022) continue; tanne(N, x, y, 24 + z() * 16, mix(NACHT, PETROL, .12 + z() * .2), mix(SCHNEE, PETROL, .3));}
  for (const [x, dy, b] of [[902, 8, 11], [1004, 9, 11], [926, 4, 10], [982, 6, 11]]) haus(N, x, yN(x) + dy, b, b * .85, dorf); kirche(N, 956, yN(958) + 9, 60, dorf); for (const [x, dy, b] of [[910, 26, 14], [944, 30, 14], [984, 27, 14], [1020, 30, 13]]) haus(N, x, yN(x) + dy, b, b * .85, dorf);
  form(N, c => c.rect(860, 1040, 220, 200), null, ['g', 965, 1146, 0, 74, .10, 0, 'r']);
  for (let i = 0; i < 14; i++) {const x = 1036 + z() * 60, y = yN(x) + 36 + i / 14 * 42; tanne(N, x, y, 22 + z() * 12, mix(NACHT, PETROL, .10 + z() * .16), mix(SCHNEE, PETROL, .34));}

  // --- Vorn: dunkle Uferlinie mit Tannen, Gräsern und Laub
  const V = ebene(1090, 1340), vfb = [[0, mix(PETROL, SALBEI, .22)], [180, mix(PETROL, SALBEI, .28)], [390, mix(PETROL, SALBEI, .24)], [500, mix(PETROL, SALBEI, .34)], [600, mix(PETROL, GOLD, .34)], [690, mix(ROST, NACHT, .38)], [860, mix(ROST, NACHT, .62)]];
  form(V, huegel(yV, 1340), grad(V.c, [[780, mix(PETROL, NACHT, .34)], [1080, mix(PETROL, NACHT, .58)]]), ['h', 0, 1214, 0, 1250, .2, 0], ['d', 0, 1255, 0, 1318, 0, .7]); hang(V, yV, 872, 1340, 1, vfb.concat([[1000, mix(ROST, NACHT, .66)]]), 96, .22);

  for (let i = 0; i < 700; i++) {const x = 176 + z() * 664, y = yV(x) + 3 + z() * 50, h = 6 + z() * 9, n1 = (z() - .5) * 2, n2 = (z() - .4) * 5; strich(V.c, mix(mix(SALBEI, PETROL, .45 + z() * .5), x > 670 ? ROST : GOLD, sm(520, 690, x) * .5), .8, c => {c.moveTo(x, y); c.quadraticCurveTo(x + n1, y - h * .6, x + n2, y - h);});}
  for (let i = 0; i < 90; i++) {const x = 186 + z() * 330, y = yV(x) + 4 + z() * 34, h = 7 + z() * 8; strich(V.c, mix(SALBEI, PETROL, .5), .7, c => {c.moveTo(x, y); c.lineTo(x + 1, y - h);}); form(V, c => c.ellipse(x + 1, y - h, 1.9, 1.2, 0, 0, 7), z() < .7 ? CREME : GOLD, ['d', x, 0, x + 3, 0, 0, .6]);}
  hang(V, yV, 96, 1340, 1, [[0, mix(PETROL, SCHNEE, .26)], [240, mix(PETROL, SCHNEE, .34)]], 130, .25);
  for (let i = 0; i < 34; i++) {const x = -60 + Math.pow(z(), 1.1) * 150, y = yV(x) + 4 + i * .8; tanne(V, x, y, 40 + z() * 40, mix(PETROL, NACHT, .55 + z() * .3), z() < .8 ? mix(SCHNEE, PETROL, .12) : 0);}
  for (let i = 0; i < 40; i++) {const x = 1034 + z() * 230, y = yV(x) + 6 + i * .75; tanne(V, x, y, 42 + z() * 44, mix(NACHT, PETROL, z() * .22), z() < .8 ? mix(SCHNEE, PETROL, .42) : 0);}
  const ufer = x => UFER + Math.sin(x * .05) * 2.2 + Math.sin(x * .021 + 1) * 2.6; for (const cx of [V.c, V.s]) {cx.save(); cx.globalCompositeOperation = 'destination-out'; cx.beginPath(); huegel(ufer, 1345)(cx); cx.fill(); cx.restore();}
  return {F, M, N, V};
}

// ---------- Bildteile: Boote, Zug, Vögel, Laub, Wolken ----------
const TEIL = {};
function atlas() {
  const cv = neu(2048, 1024), c = cv.getContext('2d'), teil = (n, x, y, w, h, tu) => {TEIL[n] = [x / 2048, y / 1024, w / 2048, h / 1024, w / h]; c.save(); c.translate(x, y); tu(w, h); c.restore();};
  const boot = (seg, k) => () => {
    c.fillStyle = NACHT; c.beginPath(); c.moveTo(24, 208); c.lineTo(232, 200); c.quadraticCurveTo(210, 246, 176, 246); c.lineTo(66, 246); c.quadraticCurveTo(36, 240, 24, 208); c.fill(); c.fillStyle = mix(CREME, PETROL, .2); c.fillRect(30, 203, 190, 7); c.fillStyle = NACHT; c.fillRect(120, 10, 5, 195);
    c.fillStyle = seg; c.beginPath(); c.moveTo(130, 12); c.quadraticCurveTo(k ? 214 : 200, 110, 222, 188); c.lineTo(130, 188); c.fill(); c.fillStyle = mix(seg, PETROL, .28); c.beginPath(); c.moveTo(116, 30); c.quadraticCurveTo(70, 120, 34, 190); c.lineTo(116, 190); c.fill();
    c.fillStyle = mix(seg, PETROL, .14); c.beginPath(); c.moveTo(130, 120); c.lineTo(196, 104); c.quadraticCurveTo(206, 150, 222, 188); c.lineTo(130, 188); c.fill();
  };
  teil('boot1', 0, 0, 256, 256, boot(CREME, 0)); teil('boot2', 256, 0, 256, 256, boot(mix(CREME, GOLD, .45), 1));
  const wagen = lok => () => {
    c.fillStyle = NACHT; c.fillRect(8, 82, 496, 12); for (const x of [60, 110, 390, 440]) {c.beginPath(); c.arc(x, 96, 13, 0, 7); c.fill();}
    c.fillStyle = CREME; c.beginPath(); if (lok) {c.moveTo(4, 86); c.lineTo(4, 14); c.lineTo(400, 14); c.quadraticCurveTo(486, 22, 508, 74); c.lineTo(508, 86);} else c.roundRect(4, 14, 504, 72, 8); c.fill();
    c.fillStyle = mix(CREME, PETROL, .35); c.fillRect(8, 8, lok ? 380 : 496, 9); c.fillStyle = PETROL; c.fillRect(4, 62, lok ? 496 : 504, 13); c.fillStyle = mix(GOLD, CREME, .30); for (let i = 0; i < (lok ? 6 : 9); i++) c.fillRect(28 + i * 53, 27, 36, 25);
    if (lok) {c.beginPath(); c.moveTo(392, 27); c.lineTo(424, 29); c.quadraticCurveTo(462, 36, 476, 54); c.lineTo(392, 54); c.fill();}
  };
  teil('wagen', 520, 0, 512, 112, wagen(0)); teil('lok', 520, 120, 512, 112, wagen(1));
  for (let i = 0; i < 8; i++) teil('vogel' + i, 1040 + (i % 4) * 128, (i >> 2) * 128, 128, 128, () => {const a = Math.sin(i / 8 * 6.2832), y = -a * 34, k = -a * 12; c.fillStyle = '#fff'; c.beginPath(); c.moveTo(64, 60); c.quadraticCurveTo(40, 50 + y * .7, 6, 62 + y + k); c.quadraticCurveTo(40, 62 + y * .6, 60, 72); c.lineTo(68, 72); c.quadraticCurveTo(88, 62 + y * .6, 122, 62 + y + k); c.quadraticCurveTo(88, 50 + y * .7, 64, 60); c.fill();});
  teil('blatt1', 0, 260, 128, 128, () => {c.fillStyle = '#fff'; c.beginPath(); c.moveTo(12, 64); c.quadraticCurveTo(60, 14, 116, 64); c.quadraticCurveTo(60, 110, 12, 64); c.fill();});
  teil('halm', 480, 260, 256, 64, () => {c.fillStyle = '#fff'; c.beginPath(); c.moveTo(4, 32); c.quadraticCurveTo(110, 2, 252, 32); c.quadraticCurveTo(110, 62, 4, 32); c.fill();});
  teil('strahl', 760, 260, 512, 128, () => {const g = c.createLinearGradient(0, 0, 512, 0); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.25, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; for (const v of [1, .72, .44]) {c.globalAlpha = .36; c.beginPath(); c.moveTo(0, 61); c.lineTo(512, 64 - 60 * v); c.lineTo(512, 64 + 60 * v); c.lineTo(0, 67); c.fill();}});
  teil('punkt', 130, 260, 64, 64, () => {c.fillStyle = '#fff'; c.beginPath(); c.arc(32, 32, 28, 0, 7); c.fill();});
  teil('weich', 200, 260, 128, 128, () => {const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, '#fff'); g.addColorStop(.4, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);});
  teil('blase', 340, 260, 128, 128, () => {c.strokeStyle = '#fff'; c.lineWidth = 9; c.beginPath(); c.arc(64, 64, 54, 0, 7); c.stroke(); c.lineWidth = 10; c.lineCap = 'round'; c.beginPath(); c.arc(64, 64, 36, 3.5, 4.4); c.stroke();});
  const wolke = (seed, n) => (w, h) => {   // flache Unterseite, runde Oberseite
    const z = rng(seed), b = h * .82; c.beginPath(); c.rect(0, 0, w, b); c.clip(); c.fillStyle = '#fff'; c.beginPath(); c.roundRect(w * .02, b - h * .14, w * .96, h * .28, h * .07); c.fill();
    for (let i = 0; i < n; i++) {const u = (i + .5) / n, r = h * (.13 + .34 * Math.sin(u * 3.14) ** 1.4 * (.55 + z() * .45)); c.beginPath(); c.arc(w * (.09 + .82 * u), b - r * .55, r, 0, 7); c.fill();}
    c.globalCompositeOperation = 'source-atop'; const g = c.createLinearGradient(0, h * .2, 0, b); g.addColorStop(0, 'rgba(120,165,180,0)'); g.addColorStop(1, 'rgba(120,165,180,.55)'); c.fillStyle = g; c.fillRect(0, 0, w, h);
  };
  teil('wolke1', 0, 400, 760, 220, wolke(5, 7)); teil('wolke2', 780, 400, 620, 200, wolke(9, 6)); teil('wolke3', 1410, 400, 620, 150, wolke(14, 8));
  return cv;
}

// ---------- Sonnen: neun bundesweite Feiertage 2027 ----------
const TAGE = [[1, 1], [26, 3], [29, 3], [1, 5], [6, 5], [17, 5], [3, 10], [25, 12], [26, 12]], MON = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];
const WOTAG = TAGE.map(([d, m]) => new Date(Date.UTC(2027, m - 1, d)).getUTCDay()), WEG = WOTAG.map((w, i) => w === 0 || w === 6 ? i : -1).filter(i => i >= 0);   // gerechnet: Samstag oder Sonntag = 3, 6, 7, 8
const R0 = 82, ORT = [[143, 806], [227, 648], [311, 808], [395, 645], [479, 812], [563, 652], [716, 798], [849, 652], [933, 812]];
const HELD = {3: [500, 738, 222], 6: [500, 738, 222], 7: [292, 776, 196], 8: [702, 712, 196]}, SCHLITZ = {3: 187, 6: 387.7, 7: 588.3, 8: 789}, RU = 94;
function sonnenText() {
  const g = 512, cv = neu(g * 3, g * 3), c = cv.getContext('2d'); c.fillStyle = '#fff'; c.textAlign = 'center';
  TAGE.forEach(([d, m], i) => {const x = (i % 3 + .5) * g, y = ((i / 3 | 0) + .5) * g; c.font = '800 236px "Inter Tight"'; c.letterSpacing = '-7px'; c.fillText(d + '.', x + 3, y + 40); c.font = `700 ${m === 12 ? 82 : 86}px "Inter Tight"`; c.letterSpacing = '-1px'; c.fillText(MON[m - 1], x, y + 130);}); return cv;
}

// ---------- WebGL ----------
const gl = document.getElementById('bild').getContext('webgl2', {antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'});
gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear'); const ANI = gl.getExtension('EXT_texture_filter_anisotropic');
const KOPF = `#version 300 es
precision highp float; precision highp sampler2D;
`, KORN = `uniform sampler2D tn;
float korn(vec2 w, float s){   // Körnung klebt an der Landschaft und bleibt bei jeder Vergrößerung gleich fein
  float l=log2(max(s,.02)), f=floor(l), k=l-f; k=k*k*(3.-2.*k); vec2 q=w/(256.*1.35); float a=texture(tn,q*exp2(f)).r, b=texture(tn,q*exp2(f+1.)+.37).r; float n=mix(a,b,k);
  return clamp((n-.5)/sqrt(k*k+(1.-k)*(1.-k))+.5,0.,1.); }
float tupf(float v, float n){ v=v*1.5-.25; return smoothstep(n-.25,n+.25,v); }
`;
const prog = (vs, fs) => {
  const p = gl.createProgram(); for (const [t, q] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {const s = gl.createShader(t); gl.shaderSource(s, KOPF + q); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) + q.slice(0, 200)); gl.attachShader(p, s);}
  gl.bindAttribLocation(p, 0, 'p'); gl.bindAttribLocation(p, 1, 'uv0'); gl.bindAttribLocation(p, 2, 'col'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n);} return {p, u};
};
const VOLL = `in vec2 p; out vec2 S; void main(){ S=vec2((p.x*.5+.5)*1080.,(.5-p.y*.5)*1920.); gl_Position=vec4(p,0.,1.); }`;
const P = {
  himmel: prog(VOLL, KORN + `in vec2 S; out vec4 o; uniform vec4 cam; uniform vec3 pal[24]; uniform float mx[6]; uniform vec4 lo[4]; uniform float la[4]; uniform float kalt, vs, neig;
    void main(){
      float n=korn(S+cam.xy*vec2(.6,.2),1.), n2=texture(tn,S/173.+.21).r; float x=cam.x+(S.x-540.)/cam.z+(n2-.5)*26.; float v=clamp((S.y+vs)/1040.+(n-.5)*.085,0.,1.); x+=(1.-v)*(1.-v)*neig;
      int a=0; for(int i=0;i<5;i++) if(x>mx[i]) a=i; float k=smoothstep(0.,1.,clamp((x-mx[a])/(mx[a+1]-mx[a]),0.,1.));
      float q=v<.36?0.:v<.70?1.:2.; float f=v<.36?v/.36:v<.70?(v-.36)/.34:(v-.70)/.30; f=f*f*(3.-2.*f)*.5+f*.5; int j=int(q);
      vec3 c=mix(mix(pal[a*4+j],pal[a*4+j+1],f),mix(pal[a*4+4+j],pal[a*4+5+j],f),k);
      for(int i=0;i<4;i++){ float d=length(S-lo[i].xy)/lo[i].z; float w=la[i]*smoothstep(2.6,.9,d); w=mix(w,tupf(w,n),.55)*.62; c=mix(c,c*vec3(.60,.76,.90),w); }
      c=mix(c,c*vec3(.66,.78,.92),kalt*(.55+.45*tupf(v,n))); o=vec4(c,1.); }`),
  ebene: prog(`in vec2 p; uniform vec4 cam, box; out vec2 uv, w; void main(){ uv=p*.5+.5; w=box.xy+uv*box.zw; vec2 S=vec2(540.+(w.x-cam.x)*cam.z, cam.w+(w.y-cam.y)*cam.z); gl_Position=vec4(S.x/540.-1.,1.-S.y/960.,0.,1.); }`,
    KORN + `in vec2 uv, w; out vec4 o; uniform vec4 cam; uniform sampler2D tc, ts; uniform float kalt, funkel, glut;
    void main(){
      vec4 c=texture(tc,uv); if(c.a<.004) discard; vec3 r=c.rgb/c.a, s=texture(ts,uv).rgb; float n=korn(w,cam.z), n3=korn(w+37.,cam.z);
      float h=tupf(s.g,n3), d=tupf(s.r,n); r=mix(r,vec3(1.,.955,.84),h*.40); r=mix(r,r*vec3(.42,.52,.68),d*.78); r*=1.+(n-.5)*.045;
      r=mix(r,r*vec3(.56,.68,.86),kalt); r+=glut*vec3(1.,.42,.22)*.10*(1.-d); float g=tupf(s.b,n)*.5+s.b*.7; r=mix(r,vec3(1.,.80,.42),clamp(g,0.,1.)*funkel); o=vec4(r*c.a,c.a); }`),
  teil: prog(`in vec2 p, uv0; in vec4 col; out vec2 uv; out vec4 f; void main(){ uv=uv0; f=col; gl_Position=vec4(p.x/540.-1.,1.-p.y/960.,0.,1.); }`, `in vec2 uv; in vec4 f; out vec4 o; uniform sampler2D tc; void main(){ vec4 c=texture(tc,uv); o=vec4(c.rgb*f.rgb,c.a)*f.a; }`),
  sonne: prog(`in vec2 p; uniform vec4 ort; out vec2 q; void main(){ q=p*1.9; vec2 S=ort.xy+q*ort.z; gl_Position=vec4(S.x/540.-1.,1.-S.y/960.,0.,1.); }`,
    KORN + `in vec2 q; out vec4 o; uniform vec4 ort; uniform float rot, art, prog, nass; uniform vec2 zelle; uniform sampler2D tc;
    void main(){
      float d=length(q), px=1./ort.z; vec2 w=q*ort.z; float n=korn(w+zelle*97.,1.);
      if(art<.5){   // Scheibe mit Datum
        float a=1.-smoothstep(1.-px*.75,1.+px*.75,d); vec3 c=vec3(.878,.118,.169); float s=dot(normalize(vec2(.45,1.)),q);
        c=mix(c,vec3(.955,.235,.205),tupf(clamp(-s*.55+.02,0.,1.),n)*.62); c=mix(c,vec3(.70,.055,.13),tupf(clamp(s*.62-.02,0.,1.),n)*.60);
        float co=cos(-rot), si=sin(-rot); vec2 r=vec2(q.x*co-q.y*si,q.x*si+q.y*co); vec2 u=(zelle+.5+r*.5)/3.; float te=(abs(r.x)<.98&&abs(r.y)<.98)?texture(tc,u).a:0.; c=mix(c,vec3(1.,.965,.89),te); c=mix(c,c*vec3(.80,.80,.95),nass);
        float g=(1.-nass)*pow(max(0.,1.-max(d-1.,0.)/.9),2.6)*.42; g=(g*.65+tupf(g,n)*.35*g)*ort.w; o=vec4(c*a+vec3(1.,.86,.62)*(1.-a)*g,a+(1.-a)*g); }
      else {   // Loch im Himmel: gestrichelte Schnittlinie, innen kühl mit Schattenkante
        float w0=fract(atan(q.x,-q.y)/6.28318-rot); float zahl=30.; float s=abs(fract(w0*zahl)-.5); float seg=1.-smoothstep(.26,.30+px*3.,s); float zeig=1.-smoothstep(prog-.004,prog+.004,w0);
        float lin=1.-smoothstep(0.,px*1.2,abs(d-1.)-max(.0115,px*1.35)); float a=lin*seg*zeig;
        float in1=1.-smoothstep(1.-px,1.+px,d); float sch=clamp(1.-(1.-length(q-vec2(.10,.13)))/.32,0.,1.)*in1; sch=tupf(sch*.8,n)*.42+.10; vec4 loch=vec4(vec3(.07,.20,.30),1.)*in1*ort.w*sch;
        o=vec4(vec3(1.,.96,.87),1.)*a+loch*(1.-a); } }`),
  wasser: prog(VOLL, KORN + `in vec2 S; out vec4 o; uniform sampler2D ta; uniform vec4 cam; uniform float zeit, tief, sy;
    float w1(float x){ return sin(x*.050)*2.2+sin(x*.021+1.)*2.6; }
    void main(){
      float x=cam.x+(S.x-540.)/cam.z, ys=sy+w1(x)*cam.z; vec4 a=texture(ta,vec2(S.x/1080.,1.-S.y/1920.)); if(S.y<ys){ o=vec4(a.rgb,1.); return; }
      float d=(S.y-sy)/cam.z; float n=korn(vec2(x,d),cam.z);
      float am=1.4+d*.022, lt=log(d+9.), dx=(sin(lt*34.-zeit*3.0+sin(x*.02)*1.2)+.5*sin(lt*61.+zeit*2.3+x*.017))*am*cam.z, ry=ys-(S.y-ys)*.92-1.; vec3 r=vec3(0.); for(int i=0;i<5;i++) r+=texture(ta,vec2((S.x+dx*(1.+float(i)*.18))/1080.,1.-max(ry-float(i)*(.6+d*.018)*cam.z,2.)/1920.)).rgb*.2;
      float k=smoothstep(0.,400.,d); vec3 grund=mix(vec3(.140,.335,.405),vec3(.045,.120,.195),smoothstep(0.,460.,d)); grund=mix(grund,grund*vec3(.62,.70,.80),smoothstep(780.,1060.,x)*.8); vec3 c=mix(r*vec3(.52,.62,.70),grund,.24+.72*k);
      float zeile=9.+d*.055, z=floor(d/zeile), fr=fract(d/zeile)-.5, h=fract(sin(z*91.7)*437.5), g1=sin(x*(.040-.00004*d)+h*40.+zeit*(.7+h))+sin(x*.021-h*17.-zeit*.5); float str=1.-smoothstep(0.,1.,abs(fr)*zeile/max(.001,(g1-.95)*(1.3+d*.0035))); str*=step(.95,g1); c=mix(c,vec3(.93,.90,.80),str*.26*(1.-k*.6));
      // Tiefe: Schichten wie bei einem mehrfarbigen Druck
      vec3 t0=vec3(.170,.390,.455), t1=vec3(.095,.265,.350), t2=vec3(.060,.180,.265), t3=vec3(.042,.125,.200); float b1=46.+sin(x*.016+zeit*.5)*9., b2=128.+sin(x*.011-zeit*.4+2.)*13., b3=236.+sin(x*.009+zeit*.3+4.)*14.;
      vec3 q=t0; q=mix(q,t1,smoothstep(-1.,1.,d-b1)); q=mix(q,t2,smoothstep(-1.,1.,d-b2)); q=mix(q,t3,smoothstep(-1.,1.,d-b3));
      float s=0.; s+=tupf(clamp(1.-(b1-d)/22.,0.,1.)*step(d,b1)*.6,n); s+=tupf(clamp(1.-(b2-d)/34.,0.,1.)*step(d,b2)*.6,n); s+=tupf(clamp(1.-(b3-d)/44.,0.,1.)*step(d,b3)*.6,n); q*=1.-s*.24;
      float strahl=(sin((x+d*.42)*.021+zeit*.12)*.5+.5); strahl=smoothstep(.42,1.,strahl)*(1.-smoothstep(120.,420.,d)); q+=vec3(.11,.15,.13)*tupf(strahl*.8,n)*.60;
      c=mix(c,q,tief); float rand=1.-smoothstep(0.,2.6,abs(S.y-ys)); c=mix(c,vec3(.96,.92,.82),rand*(.35+.35*tief)); o=vec4(c,1.); }`),
  boden: prog(VOLL, KORN + `in vec2 S; out vec4 o; uniform vec4 cam; uniform float boden, tief; uniform vec4 last, sx;
    void main(){
      float x=cam.x+(S.x-540.)/cam.z, b=boden+sin(x*.013+2.)*7.+sin(x*.041)*2.5; float b0=b; for(int i=0;i<4;i++){ float d=abs(S.x-sx[i])/95.; b-=last[i]*8.*exp(-pow((d-1.06)/.20,2.)); }
      float a=smoothstep(-1.,1.,S.y-b)*tief; if(a<=0.) discard; float d=S.y-b, n=korn(S+cam.xy,1.); vec3 c=vec3(.056,.130,.200); c=mix(c,vec3(.150,.300,.370),tupf(clamp(1.-d/40.,0.,1.)*.66,n)*.85);
      d=S.y-b0; float g1=122.+sin(x*.010+1.)*18.+sin(x*.031)*4., g2=262.+sin(x*.008+3.)*24., g3=430.+sin(x*.007+5.)*22.; float s=0.; s+=tupf(clamp(1.-(g1-d)/60.,0.,1.)*step(d,g1)*.7,n); s+=tupf(clamp(1.-(g2-d)/80.,0.,1.)*step(d,g2)*.7,n); s+=tupf(clamp(1.-(g3-d)/90.,0.,1.)*step(d,g3)*.7,n);
      c=mix(c,vec3(.044,.108,.172),smoothstep(-1.,1.,d-g1)); c=mix(c,vec3(.034,.088,.146),smoothstep(-1.,1.,d-g2)); c=mix(c,vec3(.026,.070,.120),smoothstep(-1.,1.,d-g3)); c*=1.-s*.30;
      for(int i=0;i<4;i++){ float q=abs(S.x-sx[i])/95.; c+=last[i]*vec3(.34,.05,.05)*exp(-q*q*.9)*exp(-max(S.y-b,0.)/26.)*(.55+.45*n); }
      o=vec4(c*a,a); }`),
  sammeln: prog(VOLL, `in vec2 S; out vec4 o; uniform sampler2D ta; uniform float g; void main(){ vec3 c=texture(ta,vec2(S.x/1080.,1.-S.y/1920.)).rgb; o=vec4(c*c*g,g); }`),
  fertig: prog(VOLL, `in vec2 S; out vec4 o; uniform sampler2D ta, tn; uniform vec2 sprung; uniform float unten; void main(){
    vec3 c=sqrt(texture(ta,vec2(S.x/1080.,1.-S.y/1920.)).rgb); float u=smoothstep(1330.,1430.,S.y)*unten; c*=mix(vec3(1.),vec3(.55,.62,.72),u); float ob=1.-smoothstep(330.,620.,S.y); c*=mix(vec3(1.),vec3(.80,.86,.92),ob*.55);
    vec2 v=(S-vec2(540.,960.))/vec2(1080.,1920.); c*=1.-dot(v,v)*.22; float n=texture(tn,(S+sprung)/256.).r-.5, m=texture(tn,(S.yx+sprung*1.7)/256.+.5).r-.5; c+=n*.012+m*.006; o=vec4(c,1.); }`)
};
const voll = gl.createVertexArray(), tva = gl.createVertexArray(), tbuf = gl.createBuffer(); gl.bindVertexArray(voll); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
gl.bindVertexArray(tva); gl.bindBuffer(gl.ARRAY_BUFFER, tbuf); for (const [i, n, o] of [[0, 2, 0], [1, 2, 8], [2, 4, 16]]) {gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 32, o);}
const tex = (q, o = {}) => {
  const t = gl.createTexture(), par = (a, b) => gl.texParameteri(gl.TEXTURE_2D, a, b), w = o.wdh ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !o.wdh);
  if (q.data) gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, q.w, q.h, 0, gl.RED, gl.UNSIGNED_BYTE, q.data); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, q);
  par(gl.TEXTURE_WRAP_S, w); par(gl.TEXTURE_WRAP_T, w); par(gl.TEXTURE_MAG_FILTER, gl.LINEAR); par(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.generateMipmap(gl.TEXTURE_2D); if (ANI) gl.texParameterf(gl.TEXTURE_2D, ANI.TEXTURE_MAX_ANISOTROPY_EXT, 4); return t;
};
const ziel = () => {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, BB, HH); for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return {t, f};
};
const bind = (i, t) => {gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t);};
function rauschen() {   // gleichverteilte, feine Körnung ohne Flecken
  const n = 256, z = rng(77); let a = new Float32Array(n * n).map(() => z());
  for (let r = 0; r < 2; r++) {const b = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {let s = 0; for (const [i, j, w] of [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, .6], [1, -1, .6], [-1, 1, .6], [-1, -1, .6]]) s += w * a[((y + j + n) % n) * n + (x + i + n) % n]; b[y * n + x] = a[y * n + x] - s / 6.4 * (r ? .5 : .8);} a = b;}
  const o = [...a.keys()].sort((i, j) => a[i] - a[j]), d = new Uint8Array(n * n); o.forEach((i, k) => {d[i] = k / (n * n) * 256;}); return {data: d, w: n, h: n};
}

// ---------- Kamera ----------
const FY = 1040, POSE = {jahr: [540, 1040, 1], mai: [390, 1066, 2.80], okt: [768, 1062, 2.80], dez: [992, 1064, 2.72], unten: [540, 1398, 1]};
function kamera(t) {
  let [x, y] = POSE.jahr, l = 0;
  const fahr = (a, d, p, dip = 0, e = FAHRT) => {const k = e(kl((t - a) / d)), b = Math.sin(kl((t - a) / d) * Math.PI) ** 2; x = lerp(x, p[0], k); y = lerp(y, p[1], k); l = lerp(l, Math.log2(p[2]), k) - dip * b; return k;};
  l += lerp(-.088, -.022, st(t, -.02, .55)) + .026 * sm(.2, 2.6, t); const auf = fahr(T.tauch, .58, POSE.mai); fahr(T.maiUnter + .06, .50, POSE.okt, .42); fahr(T.oktUnter + .10, .52, POSE.dez, .30); const ab = fahr(T.dezUnter + .06, .98, POSE.unten, 0, TAUCH);
  const nah = sm(T.tauch + .2, T.mai, t) * (1 - sm(T.dezUnter, T.dezUnter + .5, t)); x += nah * 5 * Math.sin((t - 3) * 1.5) + (1 - nah) * 3 * Math.sin(t * .9); l += nah * .020 * Math.sin(t * 1.3) + .024 * ab * sm(T.unten - .2, W.ende + .4, t);
  for (let i = 0; i < 4; i++) y -= 5 * feder(t - (T.weg + .30 + i * .055), 5, 9); for (const s of T.landung) y -= 2.2 * feder(t - s, 5, 10); y -= 4 * feder(t - T.fest, 5, 9);   // Einschläge
  return {x, y, z: 2 ** l, auf, ab};
}
const EB = {F: [.72, .86], M: [.88, .95], N: [1, 1], V: [1.2, 1]};   // Parallaxe: Vergrößerung und Neigung je Ebene
const lage = (k, n) => {const [e, q] = EB[n]; return [k.x, FY + (k.y - FY) * lerp(1, q, kl(k.ab)), k.z ** e, FY];};
const zu = (L, x, y) => [540 + (x - L[0]) * L[2], L[3] + (y - L[1]) * L[2]];

// ---------- Sonnen in der Zeit ----------
const HOCH = {3: T.mai, 6: T.okt, 7: T.dez, 8: T.dez2}, RUNTER = {3: T.maiUnter, 6: T.oktUnter, 7: T.dezUnter - .02, 8: T.dezUnter + .06}, STATION = {3: 'mai', 6: 'okt', 7: 'dez', 8: 'dez'};
function sonnen(t, k) {
  const aus = [];
  for (let i = 0; i < 9; i++) {
    const [ox, oy] = ORT[i], w = t - (.01 + i * .045), stoss = Math.sin(kl(w / .30) * Math.PI) - .28 * Math.sin(kl((w - .30) / .22) * Math.PI), puls = 1 + .035 * stoss, n = WEG.indexOf(i), [ux, uy] = zu([k.x, k.y, k.z ** 1.7, FY], ox, oy + 4 * Math.sin(t * 1.5 + i * 1.3) - 30 * stoss), ur = R0 * k.z ** .7;
    if (n < 0) {const nach = feder(t - T.weg - .1 - Math.abs(i - 5) * .03, 2.2, 3.6) * 9; if (t < T.tauch + .46) aus.push({i, x: ux, y: uy + nach, r: ur * puls, rot: feder(t - T.weg - .1, 1.8, 3) * .06 * (i % 2 ? 1 : -1), art: 0, vor: 0}); continue;}
    // Schnittlinie und Loch
    const P0 = POSE[STATION[i]], H = HELD[i], kk = k.auf, zz = k.z / P0[2], hx = 540 + (H[0] - 540) * zz + (P0[0] - k.x) * 4.9 * zz, hy = FY + (H[1] - FY) * zz + (P0[1] - k.y) * 2.6 * zz;
    const rx = lerp(ox + (ux - ox) * (1 - kl(kk)), hx, kk), ry = lerp(uy, hy, kk), rr = lerp(ur, H[2] * zz, kk), tf = T.weg + n * .045, ruck = 1 + .10 * Math.sin(kl((t - W.vier - n * .07) / .26) * Math.PI);
    if (k.ab < .6) aus.push({i, x: rx, y: ry, r: rr * lerp(1.065, 1.045, kl(kk)) * ruck, rot: (t - .5) * .012, art: 1, prog: st(t, T.schnitt + n * .03, .36, LINIE) * 1.01, loch: sm(tf, tf + .06, t), vor: -1});
    // Scheibe: hängt, fällt auf „klaut“ aus dem Loch
    if (t < tf + .5) {const d = t - tf; aus.push({i, x: rx + (d > 0 ? d * (n % 2 ? 60 : -50) : 0), y: ry + (d > 0 ? .5 * 9800 * d * d - 70 * d : -12 * sm(-.16, 0, d)), r: ur * puls, rot: d > 0 ? d * d * (n % 2 ? 7 : -7) : 0, art: 0, vor: d > 0 ? 1 : 0});}
    // Rückblick in der Nahaufnahme: steigt ins Loch und geht auf ihr Wort unter
    const a = HOCH[i] - .40, b = RUNTER[i]; if (t > a && t < b + .5) {const p = kl((t - a) / .46), d = t - b, e = backOut(p, .55); aus.push({i, x: rx, y: ry + 760 * (1 - e) - 18 * Math.sin(kl((d + .09) / .18) * Math.PI) + (d > 0 ? .5 * 10500 * d * d : 0), r: rr, rot: lerp(-.22, 0, e) + (d > 0 ? d * d * (n === 3 ? -4 : 4) : 0), art: 0, vor: 2});}
  }
  return aus.sort((a, b) => a.vor - b.vor);
}
const BODEN = 1610, FALL = .66, einX = i => ORT[i][0] * .55 + SCHLITZ[i] * .45;
const versunken = (t, k) => WEG.map((i, n) => {   // unten im Wasser, am Ende fest im Grund
  const t1 = T.landung[n], q = kl((t - t1) / FALL + 1); if (q <= 0) return null; const L = [k.x, k.y, k.z, FY], s = t - t1, kipp = [-.16, .12, -.10, .15][n], f = T.fest + n * .035;
  const x = lerp(einX(i), SCHLITZ[i], AUS(q)), y = lerp(UFER - RU * 1.1, BODEN - RU * .93, q ** 1.25) - (s > 0 ? 13 * Math.abs(Math.sin(s * 11)) * Math.exp(-s * 9) : 0) + 9 * st(t, f, .16, backOut);
  const rot = lerp(lerp(kipp * 4.5, kipp, AUS(q)) + kipp * .5 * feder(s, 1.5, 5), 0, st(t, f, .22, v => backOut(v, 1.6))), [sx, sy] = zu(L, x, y); return {i, x: sx, y: sy, r: RU * k.z, rot, t1, last: sm(t1 - .02, t1 + .1, t)};
});

// ---------- Ein Teilbild ----------
let X = null; const q4 = [], ECKEN = [[-.5, -.5, 0, 0], [.5, -.5, 1, 0], [-.5, .5, 0, 1], [.5, -.5, 1, 0], [.5, .5, 1, 1], [-.5, .5, 0, 1]];
const tl = (n, x, y, w, rot = 0, f = [1, 1, 1], a = 1, sx = 1) => {if (x < -w || x > BB + w || y < -w || y > HH + w) return; const [u, v, du, dv, as] = TEIL[n], h = w / as, c = Math.cos(rot), s = Math.sin(rot); for (const [ex, ey, eu, ev] of ECKEN) {const px = ex * w * sx, py = ey * h; q4.push(x + px * c - py * s, y + px * s + py * c, u + du * eu, v + dv * ev, f[0], f[1], f[2], a);}};
const los = () => {if (!q4.length) return; gl.useProgram(P.teil.p); bind(0, X.atlas); gl.uniform1i(P.teil.u.tc, 0); gl.bindVertexArray(tva); gl.bindBuffer(gl.ARRAY_BUFFER, tbuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(q4), gl.DYNAMIC_DRAW); gl.drawArrays(gl.TRIANGLES, 0, q4.length / 8); q4.length = 0; gl.bindVertexArray(voll);};
const rgb = h => hex(h).map(v => v / 255), quad = () => gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
const PAL1 = [[mix(NACHT, PETROL, .72), mix(PETROL, CREME, .10), mix(PETROL, CREME, .60), mix(CREME, '#E8F1F2', .4)], [mix(PETROL, NACHT, .10), mix(PETROL, SALBEI, .30), mix(mix(SALBEI, CREME, .58), PETROL, .10), CREME], [mix(PETROL, NACHT, .05), mix(PETROL, SALBEI, .40), mix(mix(SALBEI, CREME, .70), GOLD, .10), mix(CREME, GOLD, .10)],
  [mix(PETROL, NACHT, .18), mix(PETROL, CREME, .14), mix(PETROL, CREME, .62), CREME], [mix(ROST, NACHT, .55), mix(ROST, GOLD, .10), mix(GOLD, CREME, .18), mix(CREME, GOLD, .22)], [mix(NACHT, '#000000', .22), mix(NACHT, PETROL, .28), mix(PETROL, NACHT, .30), mix(PETROL, CREME, .30)]];
const PAL0 = PAL1.map(z => z.slice()); PAL0[4] = [mix(PETROL, NACHT, .42), mix(PETROL, NACHT, .10), mix(mix(GOLD, CREME, .42), PETROL, .16), mix(CREME, GOLD, .34)]; PAL0[5] = [mix(NACHT, '#000000', .10), mix(NACHT, PETROL, .34), mix(PETROL, NACHT, .16), mix(PETROL, CREME, .40)]; PAL0[0][0] = PAL0[1][0] = PAL0[2][0] = PAL0[3][0] = mix(PETROL, NACHT, .22); PAL0[0][1] = PAL0[1][1] = PAL0[2][1] = PAL0[3][1] = mix(PETROL, CREME, .10);
const flach = p => p.flat().map(rgb).flat(), PF = [flach(PAL0), flach(PAL1)], MITTEN = [40, 222, 385, 575, 768, 985];
const STERNE = (() => {const z = rng(12); return Array.from({length: 120}, () => [850 + z() * 420, 760 - z() * 700, .8 + z() * 1.7, z() * 6, z()]);})();
const WOLKEN = [['wolke2', 40, 925, 150, .8], ['wolke3', 172, 948, 190, .75], ['wolke1', 268, 906, 150, .85], ['wolke3', 452, 946, 200, .9], ['wolke1', 585, 965, 170, .95], ['wolke2', 672, 925, 130, .85], ['wolke3', 800, 958, 180, .55], ['wolke3', 1010, 936, 190, .20], ['wolke2', 1130, 900, 170, .16]];
const LAUB = (() => {const z = rng(41); return Array.from({length: 70}, () => ({x: 655 + z() * 250, y: z(), v: .12 + z() * .16, s: 3 + z() * 4.5, p: z() * 6.3, f: rgb(mix(GOLD, ROST, z()))}));})();
const FLOCKEN = (() => {const z = rng(42); return Array.from({length: 260}, (_, i) => ({x: i % 3 ? 868 + z() * 400 : -70 + z() * 215, y: z(), v: .10 + z() * .12, s: 1 + z() * 2.1, p: z() * 6.3, e: .9 + z() * .5}));})();
const VOEGEL = (() => {const z = rng(8); return Array.from({length: 22}, (_, i) => ({n: i, x: (z() - .5) * 80, y: (z() - .5) * 40, p: z() * 8, s: .8 + z() * .5}));})();

const PFLANZEN = [[34, 92, 5], [283, 54, 3], [690, 50, 3], [905, 120, 5], [968, 170, 7], [1040, 104, 5]];
const RAUCH = [[110.3, yN(95) - 14.9, [.97, .95, .90], .55], [781, yN(762) - 17.4, [.98, .90, .76], .50], [968, yN(944) + 8, [.66, .75, .82], .50], [921, yN(902) - 9.6, [.66, .75, .82], .42]];
function szene(t) {
  const k = kamera(t), S = sonnen(t, k), U = versunken(t, k), LF = lage(k, 'F'), LM = lage(k, 'M'), LN = lage(k, 'N'), LV = lage(k, 'V'), auf1 = kl(k.auf), ab1 = kl(k.ab), GR = [k.x, k.y, k.z, FY];
  const unter = [3, 6].reduce((s, i) => s + sm(RUNTER[i] + .06, RUNTER[i] + .26, t) * (1 - sm(RUNTER[i] + .30, RUNTER[i] + .48, t)), 0) + sm(RUNTER[7] + .05, RUNTER[7] + .3, t) * (1 - .55 * sm(T.unten, T.unten + .6, t));
  const kalt = .75 * unter + .16 * sm(T.weg, T.weg + .3, t) * (1 - auf1), glut = [3, 6, 7].reduce((s, i) => s + sm(HOCH[i] - .2, HOCH[i] + .05, t) * (1 - sm(RUNTER[i], RUNTER[i] + .2, t)), 0) * .8;
  const nahe = sm(.25, 1.1, Math.log2(k.z)) * (1 - ab1 * .999);
  gl.bindFramebuffer(gl.FRAMEBUFFER, X.A.f); gl.viewport(0, 0, BB, HH); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.bindVertexArray(voll);
  // Himmel, Sterne, Wolken
  let p = P.himmel; const L = S.filter(s => s.art === 1); gl.useProgram(p.p); bind(3, X.korn); gl.uniform1i(p.u.tn, 3); gl.uniform4f(p.u.cam, k.x, k.y, k.z ** 1.05, 0); gl.uniform3fv(p.u.pal, PF[0].map((v, i) => lerp(v, PF[1][i], nahe))); gl.uniform1fv(p.u.mx, MITTEN);
  gl.uniform4fv(p.u.lo, [0, 1, 2, 3].flatMap(i => L[i] ? [L[i].x, L[i].y, L[i].r, 0] : [0, -9999, 1, 0])); gl.uniform1fv(p.u.la, [0, 1, 2, 3].map(i => L[i] ? L[i].loch * .95 : 0)); gl.uniform1f(p.u.kalt, kalt); gl.uniform1f(p.u.vs, 54 * ab1); gl.uniform1f(p.u.neig, 300 * (1 - nahe)); quad();
  const nl = [k.x, FY + (k.y - FY) * lerp(1, .5, ab1), k.z ** .55, FY]; for (const [x, y, s, f, g] of STERNE) {const [a, b] = zu(nl, x, y); tl('punkt', a, b, s * 1.5 * k.z ** .3, 0, [1, .95, .82], (.45 + .5 * Math.sin(t * 2.4 + f)) * (.4 + .6 * g) * sm(860, 930, x));}
  const wl = [k.x, FY + (k.y - FY) * lerp(1, .7, ab1), k.z ** .62, FY]; WOLKEN.forEach(([n, x, y, w, a], i) => {const [sx, sy] = zu(wl, x + t * (3.5 + i % 3 * 1.6), y), c = x > 960 ? [.45, .62, .75] : x > 700 ? [1, .90, .74] : [1, .965, .90]; tl(n, sx, sy, w * wl[2], 0, c.map(v => v * (1 - kalt * .25)), a);}); los();
  for (let i = 0; i < 9; i++) {const m = i - 4, [a, b] = zu([k.x, k.y, k.z ** .9, FY], 700 + (t - 3.9) * 46 + m * 9 - Math.abs(m) * 6, 905 + Math.abs(m) * 6.5 + Math.sin(t * 2 + i) * 1.2 - (t - 4) * 5); tl('vogel' + ((t * 7 + i * 1.7 | 0) % 8), a, b, 12.5 * k.z ** .9, 0, [.10, .13, .20], .92);} los();
  // Sonnen und Löcher
  const son = s => {const p = P.sonne; gl.useProgram(p.p); bind(0, X.sonnen); bind(3, X.korn); gl.uniform1i(p.u.tc, 0); gl.uniform1i(p.u.tn, 3); gl.uniform4f(p.u.ort, s.x, s.y, s.r, s.art ? s.loch : s.hof ?? 1); gl.uniform1f(p.u.rot, s.rot || 0); gl.uniform1f(p.u.art, s.art); gl.uniform1f(p.u.prog, s.prog || 0); gl.uniform1f(p.u.nass, s.nass || 0); gl.uniform2f(p.u.zelle, s.i % 3, s.i / 3 | 0); quad();};
  for (const s of S) if (s.x > -600 && s.x < 1680 && s.y < 2700 && s.y > -700) son(s);
  // Vögel: aufgeschreckt, wenn die Sonnen hinter den Horizont schlagen; Gänse im Herbst
  const auff = t - (T.weg + .30); if (auff > 0 && auff < 2.6) for (const v of VOEGEL) {const g = v.n % 4, e = 1 - Math.exp(-auff * 1.6), [a, b] = zu(LF, ORT[WEG[g]][0] + v.x * (.4 + e * 1.5) + auff * 26 * (g % 2 ? 1 : -1), 1030 - 190 * e * v.s + v.y); tl('vogel' + ((t * 11 + v.p | 0) % 8), a, b, 30 * v.s * (.6 + .4 * e), 0, g > 1 ? [.55, .68, .78] : [.06, .14, .23], Math.min(1, auff * 9) * (1 - sm(1.3, 1.75, auff)));}
  los();
  const eb = (n, Lg, gz = 1) => {const E = X[n], p = P.ebene; gl.useProgram(p.p); bind(0, E.tc); bind(1, E.ts); bind(3, X.korn); gl.uniform1i(p.u.tc, 0); gl.uniform1i(p.u.ts, 1); gl.uniform1i(p.u.tn, 3); gl.uniform4f(p.u.cam, ...Lg); gl.uniform4f(p.u.box, XA, E.y0, XB - XA, E.y1 - E.y0); gl.uniform1f(p.u.kalt, kalt * .8); gl.uniform1f(p.u.glut, glut * gz); gl.uniform1f(p.u.funkel, .86 + .14 * Math.sin(t * 5.3) * Math.sin(t * 3.1)); quad();};
  for (const i of WEG) for (const [a, stark] of [[T.weg + WEG.indexOf(i) * .045 + .27, 1], [RUNTER[i] + .17, 1.5]]) {const d = t - a, h = S.find(s => s.i === i && s.art === 1); if (d > 0 && d < 1.3 && h) {const [, hy] = zu(LF, 0, 1022), v = (1 - Math.exp(-d * 14)) * Math.exp(-d * 2.6) * (1 - sm(.9, 1.3, d)); tl('weich', h.x, hy, h.r * (3.4 + d * 2.4), 0, [1, .42, .24], .85 * v); tl('weich', h.x, hy, h.r * (6.6 + d * 2) * stark ** .5, 0, [1, .66, .36], .42 * v);}} los();
  eb('F', LF);
  for (const [n, x, y, w, v, ph] of [['boot1', 545, 1072, 15, 5, 0], ['boot2', 604, 1066, 12, 4, 2], ['boot1', 626, 1092, 23, 7, 1], ['boot2', 520, 1100, 27, 9, 3], ['boot1', 575, 1128, 34, 10, 4]]) {const [a, b] = zu(LF, x + (t - 2) * v, y + Math.sin(t * 2.1 + ph) * .7); tl(n, a, b - w * .42 * LF[2], w * LF[2], Math.sin(t * 1.7 + ph) * .05);} los();
  eb('M', LM);
  for (let i = 0; i < 6; i++) {const len = 33, x = 452 + 32 * t - i * (len + .8), [a, b] = zu(LM, x, GLEIS - len * .105); if (x > 150 + len / 2 && x < 655 + len / 2) tl(i ? 'wagen' : 'lok', a, b, len * LM[2], 0, [1, 1, 1].map(q => q * (1 - kalt * .3)));} los();   // Zug
  {const [a, b] = zu(LM, 668, yM(668) - 51.5), c = Math.cos(t * 1.25 + .5), w = 170 * LM[2]; tl('strahl', a + c * w / 2, b - 1, w, 0, [1, .93, .74], (.34 + .46 * Math.abs(c)) * (1 - sm(-.35, 0, c)), c);} los();
  eb('N', LN);
  for (const [x, y, f, a0] of RAUCH) for (let j = 0; j < 10; j++) {const a = (t * .36 + j / 10) % 1, [px, py] = zu(LN, x + 13 * a * a + 1.4 * Math.sin(t * 1.6 + a * 6 + x) * a, y - 25 * a); tl('punkt', px, py, (1.6 + 5.6 * a) * LN[2], 0, f, a0 * sm(0, .1, a) * (1 - a) ** 1.3);} los();
  eb('V', LV, .4);
  // Wasser mit Spiegelbild
  gl.bindFramebuffer(gl.FRAMEBUFFER, X.B.f); gl.disable(gl.BLEND); p = P.wasser; const tief = sm(.35, .95, k.ab), ofl = zu(LV, 0, UFER + 1)[1]; gl.useProgram(p.p); bind(0, X.A.t); bind(3, X.korn); gl.uniform1i(p.u.ta, 0); gl.uniform1i(p.u.tn, 3); gl.uniform4f(p.u.cam, k.x, k.y, LV[2], FY); gl.uniform1f(p.u.zeit, t); gl.uniform1f(p.u.tief, tief); gl.uniform1f(p.u.sy, zu(LV, 0, UFER)[1]); quad(); gl.enable(gl.BLEND);
  const nass = U.filter(Boolean); if (tief > 0) {   // Wasserpflanzen am Grund, sie wiegen sich
    const bz = zu(GR, 0, BODEN)[1]; for (const [x0, h0, n0] of PFLANZEN) for (let j = 0; j < n0; j++) for (let q = 0; q < 9; q++) {const u = q / 8, [ax] = zu(GR, x0 + (j - n0 / 2) * 7 + Math.sin(t * 1.3 + u * 2.4 + j * .8 + x0) * 15 * u * u + (j - n0 / 2) * 5 * u, 0), h = h0 * (.62 + .38 * Math.abs(Math.sin(j * 2.3 + x0))); tl('halm', ax, bz + 14 - u * h, h * .34, (q % 2 ? -1.30 : -1.84) + Math.sin(t * 1.3 + u * 2.4 + j * .8 + x0) * .35 * u, [[.070, .195, .265], [.095, .255, .315]][j % 2], tief);} los();
    gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, BB, Math.max(0, HH - ofl)); for (const s of nass) son({...s, art: 0, nass: .22, hof: 0});
    p = P.boden; gl.useProgram(p.p); bind(3, X.korn); gl.uniform1i(p.u.tn, 3); gl.uniform4f(p.u.cam, ...GR); gl.uniform1f(p.u.boden, zu(GR, 0, BODEN)[1]); gl.uniform1f(p.u.tief, tief); gl.uniform4fv(p.u.last, U.map(s => s ? s.last : 0)); gl.uniform4fv(p.u.sx, U.map(s => s ? s.x : -999)); quad(); gl.disable(gl.SCISSOR_TEST);
  }
  // Blasen, aufgewirbelter Grund, Spritzer
  for (const s of nass) {
    const d = t - (s.t1 - FALL), z = rng(s.i * 91 + 5);
    for (let j = 0; j < 15; j++) {const a = d - j * .085 - z() * .05, zx = z() - .5, zv = z(), zs = z(); if (a <= 0 || a > 1.5) continue; const q = kl((d - a) / FALL), [ax, ay] = zu(GR, lerp(einX(s.i), SCHLITZ[s.i], AUS(q)) + zx * 120 + Math.sin(a * 7 + j) * 5, lerp(UFER, BODEN - RU, q) - 40 - a * (150 + zv * 130)); if (ay > ofl + 10) tl('blase', ax, ay, 7 + zs * 15, 0, [.80, .92, .92], .75 * (1 - sm(.8, 1.4, a)));}
    const e = t - s.t1; if (e > 0 && e < .9) for (let j = 0; j < 14; j++) {const w = (j / 13 - .5) * 2, b = 1 - Math.exp(-e * 5), [ax, ay] = zu(GR, SCHLITZ[s.i] + w * (62 + 72 * b), BODEN + 2 - (1 - w * w) * 16 * b - Math.abs(w) * 9 * b); tl('weich', ax, ay, 34 + 40 * b, 0, [.36, .53, .60], .30 * (1 - e / .9));}
    if (tief > .7 && d > 0 && d < .5) for (let j = 0; j < 12; j++) {const w = (j / 11 - .5) * 2 + (z() - .5) * .2, h = 60 + z() * 90, gr = 5 + z() * 7, y = ofl - (h * d * 5.2 - 900 * d * d) * (1 - Math.abs(w) * .45); if (y < ofl) tl('punkt', einX(s.i) + w * (40 + d * 210), y, gr, 0, [.93, .95, .90], .9 * (1 - d / .5));}
  }
  // Laub und Schnee vor allem anderen
  const wv = [k.x, k.y, k.z ** 1.05, FY], wz = 1 - .8 * ab1;
  for (const b of LAUB) {const y = (b.y + b.v * t) % 1, [a, c] = zu(wv, b.x + Math.sin(t * 1.4 + b.p) * 9 - t * 5 + 18, 900 + y * 390); if (c < ofl) tl('blatt1', a, c, b.s * k.z ** .95, t * 2.2 + b.p, b.f.map(v => v * (1 - kalt * .3)), sm(0, .08, y) * (1 - sm(.9, 1, y)) * wz, .35 + .65 * Math.abs(Math.cos(t * 3.1 + b.p)));}
  for (const b of FLOCKEN) {const y = (b.y + b.v * t) % 1, [a, c] = zu([k.x, k.y, k.z ** b.e, FY], b.x + Math.sin(t * .9 + b.p) * 6, 640 + y * 670); if (c < ofl) tl('punkt', a, c, b.s * k.z ** .85, 0, [1, .985, .94], sm(0, .15, y) * .85 * (b.x < 300 ? 1 - sm(110, 150, b.x) : sm(872, 905, b.x)) * wz);} los();
}

// ---------- Schrift ----------
const tx = document.getElementById('text').getContext('2d'), WO = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'];
function zeile(s, x, y, g, w, o = {}) {   // y = Oberkante der Großbuchstaben
  tx.save(); tx.globalAlpha *= o.a ?? 1; tx.font = `${w} ${g}px "Inter Tight"`; tx.letterSpacing = `${(o.ls ?? .006) * g}px`; tx.wordSpacing = `${(o.ws ?? .04) * g}px`; tx.textAlign = o.mitte ? 'center' : 'left'; tx.fillStyle = o.f || '#fff'; tx.shadowColor = `rgba(5,14,28,${o.sch ?? .30})`; tx.shadowBlur = o.bl ?? 14; tx.shadowOffsetY = 2;
  const px = x + (o.mitte ? 0 : tx.measureText(s).actualBoundingBoxLeft), py = y + g * .727; tx.fillText(s, px, py); tx.shadowColor = 'transparent'; tx.fillText(s, px, py); tx.restore();
}
function titel(t, von, bis, zeilen, klein, erst) {
  if (t < von || t > bis) return; const aus = 1 - kl((t - bis + .16) / .16);
  zeilen.concat(klein ? [klein] : []).forEach((s, i) => {
    const kz = klein && i === zeilen.length, d = von + (kz ? .16 : i * .06), a = (erst ? 1 : kl((t - d) / .22)) * aus, y = erst ? 0 : 22 * (1 - AUS(kl((t - d) / .42)));
    if (kz) zeile(s, 84, 288 + 108 * (zeilen.length - 1) + 114 + y, 42, 600, {a}); else zeile(s, 84, 288 + 108 * i + y, 104, 800, {a, ls: -.013, ws: .02});
  });
}
function wochenleiste(t) {   // kleine Kalenderwoche unter dem Wochentag, der rote Punkt wandert mit
  const a = T.mai - .24, b = T.dezUnter + .02; if (t < a || t > b + .2) return; const x = i => 116 + i * 92, y = 432;
  const p2 = lerp(lerp(x(5), x(6), st(t, T.okt - .20, .34, KURZ)), x(5), st(t, T.dez - .20, .34, KURZ)), da = backOut(kl((t - a - .24) / .26), 2), zw = backOut(kl((t - T.dez2 + .1) / .26), 2);
  tx.save(); tx.globalAlpha = 1 - kl((t - b) / .18); for (const [px, s] of [[p2, da], [x(6), zw]]) if (s > 0) {tx.fillStyle = ROT; tx.beginPath(); tx.arc(px, y + 15, 36 * s, 0, 7); tx.fill();}
  WO.forEach((w, i) => {const e = kl((t - a - i * .025) / .18), an = Math.max(kl(1 - Math.abs(p2 - x(i)) / 46) * kl(da), i === 6 ? kl(zw) : 0); zeile(w, x(i), y + 16 * (1 - AUS(e)), 40, an > .5 ? 800 : 600, {mitte: 1, a: e * lerp(.46, 1, an)});}); tx.restore();
}
function schrift(t) {
  tx.clearRect(0, 0, BB, HH);
  titel(t, 0, T.tauch + .10, ['2027 fehlen dir', '4 Feiertage'], 0, 1); titel(t, T.mai - .26, T.maiUnter + .16, ['Samstag']); titel(t, T.okt - .26, T.oktUnter + .20, ['Sonntag']); titel(t, T.dez - .26, T.dezUnter + .16, ['Samstag, Sonntag']); titel(t, T.unten - .15, 99, ['Mehr als 4', 'trifft es nie'], 'bundesweit, in keinem Jahr'); wochenleiste(t);
  const sub = (a, b, z) => {if (t >= a && t < b) z.forEach((s, i) => zeile(s, 84, 1400 + 58 * i, 48, 600, {sch: .55, bl: 11}));};
  sub(0, W.satz2 - .08, ['Der Kalender klaut dir 4 Feiertage.']); sub(W.satz2 - .08, W.fallen - .04, ['Der 1. Mai, der 3. Oktober', 'und beide Weihnachtstage']); sub(W.fallen - .04, 99, ['fallen 2027 aufs Wochenende.']);
  zeile('ADAC, 21.08.2026 · bundesweite Feiertage', 84, 1540, 24, 600, {ls: .012, f: 'rgba(255,255,255,.86)', sch: .5, bl: 12});
  if (t > W.vier - .1 && t < T.tauch + .35) {const k0 = kamera(t); for (const s of sonnen(t, k0)) if (s.art === 1) {const n = WEG.indexOf(s.i), e = kl((t - W.vier + .02 - n * .07) / .24), a = kl(e * 3) * (1 - kl(k0.auf * 9)); if (a <= 0) continue; tx.save(); tx.translate(s.x, s.y); const g = .55 + .45 * backOut(e, 2.4); tx.scale(g, g); zeile(WO[(WOTAG[s.i] + 6) % 7], 0, -22, 60, 700, {mitte: 1, a, f: CREME, sch: .25}); tx.restore();}}
  const k = kamera(t), GR = [k.x, k.y, k.z, FY];   // Wochentage unter den versunkenen Sonnen
  WEG.forEach((i, n) => {const e = kl((t - T.fest - n * .05) / .2); if (e > 0) {const [x, y] = zu(GR, SCHLITZ[i], BODEN + 34); zeile(WOTAG[i] === 6 ? 'Samstag' : 'Sonntag', x, y + 26 * (1 - backOut(e, 2)), 42, 700, {mitte: 1, a: kl(e * 2), sch: .3});}});
}

// ---------- Bild ----------
const BR = 1 / 50, BLENDE = .55;
function tempo(t) {   // schnellste Bewegung in Pixeln je Bild, daraus folgt die Zahl der Teilbilder
  const a = kamera(t), b = kamera(t + BR), f = sonnen(t, a), g = sonnen(t + BR, b); let m = (Math.hypot((b.x - a.x) * a.z, (b.y - a.y) * a.z) + Math.abs(Math.log2(b.z / a.z)) * 900) * 1.25;
  for (const s of f) {const q = g.find(e => e.i === s.i && e.art === s.art); if (q && s.y < 1500) m = Math.max(m, Math.hypot(q.x - s.x, q.y - s.y));} return m;
}
window.setT = t => {
  const n = +Q.get('n') || Math.round(kl(tempo(t) * BLENDE / 1.9, 5, 60)); gl.bindFramebuffer(gl.FRAMEBUFFER, X.C.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (let i = 0; i < n; i++) {szene(Math.max(0, t + ((i + .5) / n - .5) * BLENDE * BR)); gl.bindFramebuffer(gl.FRAMEBUFFER, X.C.f); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(P.sammeln.p); bind(0, X.B.t); gl.uniform1i(P.sammeln.u.ta, 0); gl.uniform1f(P.sammeln.u.g, 1 / n); quad();}
  const p = P.fertig, z = rng(Math.round(t * 25) * 7919 + 3), k = kamera(t); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(p.p); bind(0, X.C.t); bind(3, X.korn); gl.uniform1i(p.u.ta, 0); gl.uniform1i(p.u.tn, 3); gl.uniform2f(p.u.sprung, Math.floor(z() * 256), Math.floor(z() * 256)); gl.uniform1f(p.u.unten, .62 * kl(k.auf) * (1 - kl(k.ab)) + .18); quad(); gl.finish(); schrift(t); return n;
};

await Promise.all([600, 700, 800].map(w => document.fonts.load(`${w} 80px "Inter Tight"`, 'Fä1.')));
{
  const E = malen(); X = {atlas: tex(atlas()), sonnen: tex(sonnenText()), korn: tex(rauschen(), {wdh: 1}), A: ziel(), B: ziel(), C: ziel()};
  for (const n in E) {const e = E[n]; X[n] = {tc: tex(e.a), ts: tex(e.b), y0: e.y0, y1: e.y1}; e.a.width = e.b.width = 1;}
}
window.T = T; window.ENDE = W.ende; window.setT(+(Q.get('t') ?? 0)); const fehler = gl.getError(); if (fehler) console.log('WebGL', fehler); window.ready = true;
if (Q.has('spiel')) {const s = performance.now(), l = () => {window.setT(((performance.now() - s) / 1000) % W.ende); requestAnimationFrame(l);}; l();}
