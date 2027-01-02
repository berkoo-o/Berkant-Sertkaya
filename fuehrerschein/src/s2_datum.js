// Szene 2 „Datum“ (15,63 bis 26,86): Karte C, Nahsicht auf Feld 4a, Textmarker, „03“ hebt sich ab, wird zu 2002, daraus rollen 2003 und 2004 hervor, Kalenderblatt 19. Januar 2027, es wird abgerissen, Stempel UNGÜLTIG, die Farbe weicht aus der Karte.
import * as B from './buehne.js'; import * as K from './karten.js'; import * as R from './requisiten.js';
import {cl, mix, lmix, ss, sanft, gleit, rein, raus, puls, feder, ruck, haltung, TAU} from './bewegung.js'; import {SZENE, MITTE, RUHE, W} from './zeit.js';
const PI = Math.PI, [VON, BIS] = SZENE[2];

// ---------- Zeiten ----------
const T = {tauch: [15.90, 16.76], datum: [W('Datum') - .05, 17.30], feld: [W('vier', 17) - .02, 17.98], hebt: [18.28, 18.92], auf: [18.34, 19.08], lang: [18.96, 19.34], rolle: [19.02, 19.42], drei: [20.20, 20.60], vier: [20.80, 21.20], heim: [22.14, 22.68], flug: [22.52, 22.90], ring: [W('Januar', 23), 23.70], weg: [24.84, 25.28], druck: W('ungültig') - .02, hoch: [25.86, 26.18], grau: [25.86, 26.46]};

// ---------- Karte C mit allen Erschütterungen ----------
const hinten = t => gleit(...T.auf, t, .3, .45) * (1 - sanft(22.20, 22.66, t));   // die Karte liegt zurückgenommen hinter den Jahreszahlen
function karteC(t) {
  const o = {...MITTE}, h = hinten(t), b = t - T.flug[1], s = t - T.druck, d = t - T.heim[1]; o.s *= 1 - .05 * h; o.y += 10 * h; o.r += -.022 * h;
  o.matt = .52 * h + .34 * ss(T.flug[1] - .12, T.flug[1] + .25, t) * (1 - ss(T.weg[0] + .02, T.weg[1], t)); o.unsch = 3.4 * h + 1.8 * ss(T.flug[1] - .1, T.flug[1] + .25, t) * (1 - ss(T.weg[0], T.weg[1] - .08, t));
  for (const q of [T.drei[1] - .05, T.vier[1] - .05]) o.y += 5 * ruck(t - q, 4.5, 11); o.y += 5 * ruck(d + .02, 5, 12); o.s *= 1 - .012 * ruck(d + .02, 5, 12);
  const k = ruck(b, 4.4, 9); o.y += 12 * k; o.s *= 1 - .016 * k; o.r += -.007 * k;   // Kalenderblatt landet
  const p = ruck(s, 4.2, 8.5); o.y += 30 * p; o.s *= 1 - .050 * p; o.r += .016 * p; o.luft = 12 - 8 * cl(p * 1.6, 0, 1); return o;}

// ---------- Ansicht ----------
const SCHLEIER = '#2b3854';   // Farbe der abgedunkelten Karte
const ZEILE = {u: 618.5, v: 378.5, b: 385, h: 62}, NAH = {u: 620, v: 378.5, x: 540, y: 842, z: 3.9, r: .010}, nah = t => gleit(...T.tauch, t, .32, .44) * (1 - gleit(...T.auf, t, .30, .46)), dimm = t => ss(15.90, 16.34, t) * (1 - ss(18.72, 19.10, t));
function wucht(t) {const b = t - T.flug[1], s = t - T.druck, d = t - T.heim[1]; let sx = 0, sy = 0; for (const q of [T.drei[1] - .05, T.vier[1] - .05]) sy += 5 * ruck(t - q, 7, 12);
  sy += 9 * ruck(b, 7, 11) + 24 * ruck(s, 8, 9) + 4 * ruck(d, 7, 13); sx += -7 * ruck(b, 6, 11) + 15 * ruck(s + .008, 9.5, 9) * (s > 0);
  const e = s > 0 ? Math.exp(-6 * s) * (1 - Math.exp(-50 * s)) * Math.cos(TAU * 2.1 * s) : 0, zu = ss(22.8, 24.9, t) * (1 - sanft(24.95, 25.5, t)), an = ss(25.28, 25.68, t) * (1 - ss(T.druck, T.druck + .16, t));
  return {x: 540 - 16 * zu, y: 985, z: 1 + .035 * ss(19.1, 21.9, t) * (1 - sanft(22.13, 22.66, t)) + .040 * zu - .030 * an + .060 * e + .012 * ruck(t - T.tauch[1], 3.2, 9), sx, sy, r: -.004 * zu + .008 * ruck(s, 6, 8) + .003 * ruck(b, 5, 9)};}
function blick(t) {   // wie im Einstieg: Der angefahrene Punkt wandert auf gerader Linie, die Größe wächst dabei gleichmäßig
  const w = wucht(t), n = nah(t); if (n < 1e-5) return w; const q = cl((t - 16.5) / 2.1), P = K.ort(karteC(t), NAH.u + 10 * q, NAH.v), z = (NAH.z * (1 + .035 * q)) ** n * w.z, r = (NAH.r - .016 * q) * n + w.r, X = (mix(P[0], NAH.x, n) - 540) / z, Y = (mix(P[1], NAH.y, n) - 985) / z, c = Math.cos(r), s = Math.sin(r);
  return {...w, x: P[0] - c * X - s * Y, y: P[1] + s * X - c * Y, z, r};}
const zuB = (o, v) => {const [x, y] = B.zuBild(o.x, o.y, {...v, sx: 0, sy: 0}); return {...o, x, y, h: o.h * v.z, r: (o.r || 0) + v.r, luft: (o.luft || 0) * v.z};};   // Lage in der Szene → Lage im Bild
const vorn = t => {const v = B.sicht(), m = blick(t); return {x: 540, y: 985, z: v.z / m.z, r: v.r - m.r, sx: v.sx, sy: v.sy};};   // Ansicht für alles, was fest vor dem Bild steht (nur Schweben und Stöße)

// ---------- Jahreszahlen: eine Kachel, die sich nach links verlängert und deren letzte Ziffer wie an einem Zählwerk weiterrollt ----------
const E = 60.4, HW = [39.56, 76.28], ZELLE = 36.72, LUFT = 14;   // Maße der Kachel in Zeicheneinheiten: Höhe, halbe Breite mit 2 und 4 Zeichen, Breite eines Zeichens
function jahr({x, y, h, r = 0, zahl, alt = zahl, rolle = 1, lang = 1, ...o}) {   // x, y = Mitte der sichtbaren Kachel, lang 0 = nur die letzten beiden Ziffern, 1 = alle vier, rolle 0 → 1 dreht von alt auf zahl
  const s = h / E, hw = mix(HW[0], HW[1], lang), c = Math.cos(r), n = Math.sin(r), bei = (u, v = 0) => ({x: x + c * u * s - n * v * s, y: y + n * u * s + c * v * s}), mitte = hw - HW[1], ecke = Math.min(30, 4.2 * s), zeigt = rolle >= .5 ? zahl : alt, offen = lang < .999;
  if (!offen) K.kachel('=' + zeigt, {...o, x, y, h, r}); else {
    B.form({x, y, b: 2 * hw * s, h, r, ecke, farbe: [.62, .42, .03], luft: o.luft, dick: 4.5 * h / 300, deck: o.deck});
    K.kachel('=' + zeigt, {...o, ...bei(mitte), h, r, schatten: 0, zuschnitt: {...bei(1.5), b: (2 * hw - 3) * s, h: h + 40, r}}); K.kachel('=' + zeigt, {...o, ...bei(HW[1] - hw), h, r, schatten: 0, blitz: 0, schein: 0, zuschnitt: {...bei(-hw + 1.6), b: 3.6 * s, h: h + 40, r}});}
  if (rolle > 0 && rolle < 1) {const u = mitte + 1.5 * ZELLE, z = {...bei(u), b: ZELLE * s, h: h - 1, r}, auf = zahl > alt ? -1 : 1; B.form({...z, farbe: [.016, .013, .010]});   // Schlitz des Zählwerks, darin laufen zwei Felder der Walze
    for (const [name, v] of [[alt, auf * rolle], [zahl, auf * (rolle - 1)]]) {const w = v * 1.02; K.kachel('=' + name, {...o, ...bei(mitte, w * E), h, r, schatten: 0, dick: 0, schein: 0, hell: (o.hell ?? 1) * (1 - .62 * Math.abs(w) ** 1.4), zuschnitt: z});}
    const k = ss(0, .12, rolle) * (1 - ss(.88, 1, rolle)); for (const q of [-.5, .5]) B.form({...bei(u + q * ZELLE), b: .55 * s, h: h - 4, r, farbe: [.05, .035, .01], deck: .7 * k});}}
const einrasten = (a, b, t) => {const u = cl((t - a) / (b - a)); return u < 1 ? gleit(a, b, t, .30, .22) : 1;};   // schiebt sich heraus und rastet ein
function jahre(t) {
  if (t < T.hebt[0] || t > T.heim[1]) return; const auf = K.stelle('C.03', karteC(t)), sitz = {...zuB(auf, blick(t)), luft: .4}, hb = gleit(...T.hebt, t, .28, .42), e1 = einrasten(...T.drei, t), e2 = einrasten(...T.vier, t), zu = gleit(T.heim[0], T.heim[0] + .30, t, .35, .3), f = gleit(T.heim[0] + .10, T.heim[1], t, .35, .30);
  const nr = 1 + (e1 + e2) * (1 - zu), H = e2 > 0 ? lmix(250, 205, e2) : lmix(300, 250, e1), ab = H + LUFT, steht = {x: 540, y: 1000 - ab * (e1 + e2) / 2 * (1 - zu) + 4 * Math.sin(TAU * .31 * (t - 19)) * hb, h: H * (1 + .012 * ss(19.4, 20.2, t) * (1 - e1)), r: 0, luft: 44};
  let m = haltung(sitz, steht, hb * (1 - f)); m.h *= 1 + .07 * Math.sin(PI * hb) * (1 - f) + .05 * Math.sin(PI * f); m.y -= 24 * Math.sin(PI * hb) + 30 * Math.sin(PI * f); m.r += .035 * Math.sin(PI * hb) - .05 * Math.sin(PI * f); m.luft += 26 * Math.sin(PI * f);
  const blitz = (ab, k = 1) => k * puls(t, ab, .10, .60), scan = i => {const u = (t - 21.34 - .09 * i) / .62; return u > 0 && u < 1 ? mix(-2.9, 2.9, u) : -999;}, c = Math.cos(m.r), s = Math.sin(m.r), reihe = i => ({...m, x: m.x - s * ab * m.h / H * i, y: m.y + c * ab * m.h / H * i});
  if (t < T.lang[0]) {K.kachel('C.03', {...m, blitz: Math.max(.9 * puls(t, T.hebt[0] - .04, .14, .6), .06 * hb)}); return;}
  const lang = einrasten(...T.lang, t) * (1 - gleit(T.heim[0] + .16, T.heim[0] + .44, t, .3, .3));
  if (e2 > 0 && zu < 1) jahr({...reihe((e1 + e2) * (1 - zu)), luft: m.luft * .72, zahl: 2004, alt: 2003, rolle: gleit(T.vier[0] + .06, T.vier[1] - .01, t, .25, .25), blitz: blitz(W('vier', 20)), scan: scan(2)});
  if (e1 > 0 && zu < 1) jahr({...reihe(e1 * (1 - zu)), luft: m.luft * .86, zahl: 2003, alt: 2002, rolle: gleit(T.drei[0] + .06, T.drei[1] - .01, t, .25, .25), blitz: blitz(W('drei') - .02), scan: scan(1)});
  const zurueck = gleit(T.heim[0] + .12, T.heim[0] + .40, t, .25, .25); jahr({...m, lang, zahl: zurueck > 0 ? 2003 : 2002, alt: zurueck > 0 ? 2002 : 2003, rolle: zurueck > 0 ? zurueck : gleit(...T.rolle, t, .25, .25), blitz: Math.max(blitz(19.24), .5 * puls(t, T.heim[1] - .12, .1, .1)), scan: scan(0)});}

// ---------- Kalenderblatt ----------
let BLATT, STEMPEL, ABDRUCK, RING;
const ELL = {x: 254, y: 322, a: 208, b: 152};   // gelber Kreis um die 19, mit der Hand gezogen (Maße des Blatts)
function ringZeichnen(g, u) {   // Filzstift: eine Runde mit leichtem Überlappen, Strichbreite und Rand unregelmäßig
  if (u <= 0) return; const N = Math.round(150 * u), p = []; for (let i = 0; i <= N; i++) {const k = i / 150, w = -2.25 + k * (TAU + .42), q = 1 + .030 * Math.sin(w * 2 + .6) - .075 * k + .05; p.push([ELL.x + ELL.a * q * Math.cos(w), ELL.y + ELL.b * q * Math.sin(w) + 10 * k - 4]);}
  g.lineCap = 'round'; g.lineJoin = 'round'; for (const [b, f] of [[19, 'rgba(255,222,40,1)'], [12, 'rgba(255,212,18,1)']]) {g.strokeStyle = f; g.lineWidth = b; g.beginPath(); p.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.stroke();}}
function kalender(t) {
  const [a, b] = T.flug; if (t < a || t > T.weg[1] + .02) return; const u = cl((t - a) / (b - a)), w = u * (.62 + .38 * u), q = Math.max(0, t - b), l = Math.exp(-11 * q), nach = ruck(q, 3.6, 9), heb = ss(T.weg[0] - .10, T.weg[0] + .08, t), f = rein(T.weg[0], T.weg[1], t, 2.1);
  const o = {x: mix(1960, 486, w) - 20 * (1 - l), y: mix(-60, 985, w) + 8 * (1 - l) - 4, groesse: lmix(1.95, .97, w), r: mix(.62, -.030, w) - .018 * (1 - l) + .012 * nach, kipp: -.95 * (1 - w) + .05 * nach, luft: mix(200, 9, w) + 10 * Math.max(0, nach), lack: .25};
  o.luft += 34 * heb + 90 * f; o.groesse *= 1 + .035 * heb + .16 * f; o.r += .020 * heb - .36 * f; o.kipp += .16 * heb + .95 * f; o.x += 16 * heb - 1330 * f; o.y += -6 * heb - 30 * f;
  B.bild(BLATT, o); const r = gleit(...T.ring, t, .25, .35); if (r > 0) {B.sage(() => B.g.blendFunc(B.g.DST_COLOR, B.g.ONE_MINUS_SRC_ALPHA)); B.bild(RING.neu(Math.round(150 * r), Math.round(150 * r) / 150), {...o, luft: 0, lack: 0}); B.sage(() => B.g.blendFunc(B.g.ONE, B.g.ONE_MINUS_SRC_ALPHA));}}

// ---------- Stempel ----------
const ZIEL = {u: 808, v: 727, g: .80, r: -.150};   // Lage des Abdrucks auf der Karte: unter dem Datum und unter der Folgen-Blase
function abdruck(t, k) {if (t < T.druck) return; const [x, y] = K.ort(k, ZIEL.u, ZIEL.v), o = {x, y, groesse: ZIEL.g * k.s / .6, r: k.r + ZIEL.r, anker: 'mitte'}; B.sage(() => B.g.blendFunc(B.g.DST_COLOR, B.g.ONE_MINUS_SRC_ALPHA)); B.bild(ABDRUCK, o); B.sage(() => B.g.blendFunc(B.g.ONE, B.g.ONE_MINUS_SRC_ALPHA)); B.bild(ABDRUCK, {...o, deck: .5});}   // Stempelfarbe: lässt den Aufdruck durch und deckt zur Hälfte
function stempel(t, k) {
  const a = T.druck - .42; if (t < a || t > T.hoch[1] + .06) return; const [zx, zy] = K.ort(k, ZIEL.u, ZIEL.v), u = cl((t - a) / (T.druck - a)) ** 2.3, q = t - T.druck, f = gleit(T.hoch[0], T.hoch[1] + .06, t, .6, .05), d = puls(q, -.01, .05, .14), h = u < 1 ? 1 - u : f;
  B.bild(STEMPEL, {x: zx + (u < 1 ? 230 * h : -60 * h), y: zy - (u < 1 ? 1980 : 1760) * h, groesse: ZIEL.g * 1.012 * (k.s / .6) * lmix(1, u < 1 ? 2.0 : 1.75, h) * (1 - .018 * d), r: k.r + ZIEL.r + (u < 1 ? -.34 * h : .26 * h) + .010 * ruck(q, 5, 10), anker: 'mitte', luft: 4 + 190 * Math.min(1, h * 1.5), lack: .5, schatten: 1});}

// ---------- Die Farbe weicht von der Einschlagstelle aus der Karte ----------
const GRAU = {farb: .06, hell: .90}, MARKE = {x: 464.5, y: 380, bx: 32, by: 27.9, e: 1};
function karteMitFarbe(t, k) {
  const g = T.grau, u = (t - g[0]) / (g[1] - g[0]); if (u <= 0) return K.karte('C', k); if (u >= 1) return K.karte('C', {...k, ...GRAU}); K.karte('C', k); const [x, y] = K.ort(k, ZIEL.u, ZIEL.v), rad = lmix(90, 900, cl(u * .96 + .04)), N = 5;
  for (let i = 0; i < N; i++) {const q = (i + 1) / N, r = rad - 26 * i * (1 + u); if (r > 4) K.karte('C', {...k, schatten: 0, farb: mix(1, GRAU.farb, q), hell: mix(1, GRAU.hell, q), zuschnitt: {x, y, b: 2 * r, h: 2 * r, ecke: r}});}}

export const szene = {
  nach: .5,   // bleibt liegen, bis Karte A sie zugedeckt hat
  async laden() {await R.laden(); BLATT = B.motiv(R.kalenderblatt()); STEMPEL = B.motiv(R.stempel()); ABDRUCK = B.motiv(R.stempelabdruck()); RING = B.zeichnung(520, 640, ringZeichnen);},
  ansicht(t) {if (t > BIS) return {...RUHE}; const h = hinten(t), s = t - T.druck; return {...blick(t), gy: -46 * h, gx: 34 * h, dunkel: .46 * h + .16 * ss(T.flug[1], T.flug[1] + .3, t) * (1 - ss(T.weg[0], T.weg[1], t)), warm: {x: 540, y: 1000, weite: 820, farbe: [.16, .40, 1], kraft: .26 * ss(18.9, 19.4, t) * (1 - ss(22.08, 22.48, t))}};},
  zeichne(t) {
    const k = dimm(t), a = karteC(t), marken = [K.marke('C.datum', gleit(...T.datum, t, .2, .3)), {...MARKE, zug: gleit(...T.feld, t, .2, .3), kraft: 1}], weg = t > T.hebt[0] + .04 && t < T.heim[1], c = {...a, marken, mulde: weg ? K.mulde('C.03') : null};
    if (k > .001) {K.karte('C', {...c, matt: mix(a.matt, 1, k), hell: lmix(1, .125, k), farb: 1 - .86 * Math.sqrt(k)}); B.mitAnsicht({}, () => B.form({x: 540, y: 960, b: 1500, h: 2400, farbe: SCHLEIER, deck: .58 * k, luft: 0, schatten: 0, lack: 0, korn: 0}));} else karteMitFarbe(t, c);   // der große Aufdruck steht genau hinter Titel und Untertitel, deshalb nur halb so stark
    if (k > .01) {const [x, y] = K.ort(a, ZEILE.u, ZEILE.v), m = {x, y, b: ZEILE.b * a.s, h: ZEILE.h * a.s, r: a.r, ecke: 9 * a.s}; B.form({...m, farbe: [.55, .36, .36], luft: 7 * k, schatten: 1.1 * k, matt: a.matt}); K.karte('C', {...c, schatten: 0, zuschnitt: m});}
    if (t > T.grau[0]) for (const q of [K.marke('C.datum', 1), MARKE]) {const [x, y] = K.ort(a, q.x, q.y); K.karte('C', {...c, schatten: 0, zuschnitt: {x, y, b: 2 * q.bx * a.s, h: 2 * q.by * a.s, r: a.r, ecke: 3.6 * a.s}});}   // das gelb markierte Datum behält seine Farbe
    abdruck(t, a); if (t >= T.hebt[0] && t <= T.heim[1]) B.mitAnsicht(vorn(t), () => jahre(t)); kalender(t); stempel(t, a);}};

// ---------- Ereignisse für den Ton (Namen wie in SOUNDS.md, dahinter die passende Datei) ----------
const x = p => +((p - 540) / 540).toFixed(2);
export const EREIGNISSE = [{t: 15.60, was: 'karte_landet', dauer: .2, x: 0}, {t: T.tauch[0], was: 'eintauchen', dauer: T.tauch[1] - T.tauch[0], x: 0}, {t: T.datum[0], was: 'marker', dauer: T.datum[1] - T.datum[0], x: .2}, {t: T.feld[0], was: 'marker', dauer: T.feld[1] - T.feld[0], x: -.7}, {t: T.hebt[0], was: 'abheben', dauer: .35, x: .6}, {t: T.auf[0], was: 'aufziehen', dauer: T.auf[1] - T.auf[0], x: 0},
  {t: T.rolle[0], was: 'walze', dauer: T.rolle[1] - T.rolle[0], x: .4}, {t: T.rolle[1] - .03, was: 'rasten', dauer: .15, x: .4}, {t: T.drei[0], was: 'walze', dauer: T.drei[1] - T.drei[0], x: .35}, {t: T.drei[1] - .05, was: 'rasten', dauer: .15, x: .35}, {t: T.vier[0], was: 'walze', dauer: T.vier[1] - T.vier[0], x: .3}, {t: T.vier[1] - .05, was: 'rasten', dauer: .15, x: .3}, {t: 21.36, was: 'lichtzug', dauer: .8, x: 0},
  {t: T.heim[0] + .06, was: 'zusammenschieben', dauer: .4, x: 0}, {t: T.heim[1], was: 'einrasten', dauer: .15, x: -.05}, {t: T.flug[1], was: 'kalender_landet', dauer: .5, x: x(486)}, {t: T.ring[0], was: 'marker', dauer: T.ring[1] - T.ring[0], x: x(486)}, {t: T.weg[0], was: 'kalender_abgerissen', dauer: T.weg[1] - T.weg[0], x: -.5}, {t: T.druck, was: 'stempel', dauer: .6, x: 0}, {t: T.hoch[0], was: 'stempel_hebt', dauer: .3, x: 0}];
