// Szene 5 „Bus“ (38,67 bis 44,28). Ablauf: Karte A schiebt sich über B, die 171 hebt sich ab und steht groß da. Sie fällt, die Ansicht stürzt ihr nach, hinunter auf eine abendliche Straße: Dort kommt der Bus und fängt sie mit seiner Anzeige auf („Bus“).
// Die Kamera fährt mit ihm an die Haltestelle, drei von fünf Leuten winken, er bremst. Auf „Aber nur ohne“ klappt die Anzeige auf LEERFAHRT, er gibt Gas und fährt mit leeren Sitzen vorbei. Die Arme sinken, einer schaut hinterher, die Ansicht steigt wieder zu Karte A hinauf.
// Die Straße liegt unter der Karte in derselben Welt: senkrecht fährt die Ansicht (y), seitlich rollt die Straße unter ihr durch (c = Straßenmeter in der Bildmitte), damit der Grund nur leicht mitgeht.
import * as B from './buehne.js'; import * as K from './karten.js'; import * as R from './requisiten.js';
import {cl, mix, lmix, ss, sanft, gleit, rein, raus, puls, feder, ruck, zufall, haltung, TAU} from './bewegung.js'; import {SZENE, MITTE, W} from './zeit.js';
const PI = Math.PI, [VON, BIS] = SZENE[5];

// ---------- Zeiten ----------
const T = {an: [VON, 39.12], marker: [39.02, 39.22], hebt: [39.20, 39.74], scan: [39.95, 40.65], holt: [40.60, 40.78], fall: [40.78, W('Bus')], runter: [40.82, 41.46], um: [41.47, 41.63], brems: [41.42, 42.12], klapp: 42.14, gas: 42.96, fort: 43.72, rauf: [43.60, 44.24]};
const DY = 1650, BODEN = 985 + DY + 218;   // so tief liegt die Straße unter der Karte; BODEN = Höhe, auf der die Räder stehen

// ---------- Fahrt des Busses: Tempo in Bildpunkten je Sekunde, daraus der Weg (Tabelle alle 2 ms) ----------
const tempo = t => mix(mix(2800, 150, ss(...T.brems, t)), 5200, ss(T.gas, T.fort, t) ** 1.15), T0 = 40.5, DT = .002, WEG = (() => {const o = [0]; for (let i = 1; i < 2200; i++) o.push(o[i - 1] + tempo(T0 + (i - .5) * DT) * DT); return o;})();
const roh = t => {const k = cl((t - T0) / DT, 0, WEG.length - 1.001), i = Math.floor(k); return mix(WEG[i], WEG[i + 1], k - i);}, NULL = roh(T.klapp);
const nase = t => 330 + roh(t) - NULL;   // Straßenmeter der Busnase
const abstand = t => mix(-820, 400, raus(40.80, 41.92, t, 2.4)), LOS = T.gas + .05, FEST = nase(LOS) - abstand(LOS);
const mitte = t => t < LOS ? nase(t) - abstand(t) : FEST + (tempo(LOS) * .24) * (1 - Math.exp(-(t - LOS) / .24)) + 26 * (t - LOS);   // Kamera: holt den Bus ab, fährt mit ihm und lässt ihn an der Haltestelle ziehen

// ---------- Ansicht ----------
const unten = t => gleit(...T.runter, t, .34, .46) - gleit(...T.rauf, t, .34, .46);
function blick(t) {
  const u = unten(t), q = t - T.fall[1], nah = ss(41.30, 42.30, t), b = t - T.brems[0];
  const zk = 1 + .035 * ss(39.2, 40.7, t) * (1 - ss(43, 43.5, t)), zs = mix(1.13, 1.285, nah) * (1 + .012 * ss(42.3, 43.5, t));
  return {x: 540, y: 985 + DY * u, z: lmix(zk, zs, u), r: .016 * Math.sin(PI * u) * (t < 42 ? 1 : -1), sx: 5 * ruck(q, 7, 12) + 7 * ruck(b - .5, 2.2, 6), sy: 15 * ruck(q + .004, 6.5, 10) * (q > 0) + 9 * ruck(t - T.an[1] + .06, 5, 11)};}
const sx = (X, t) => 540 + X - mitte(t);   // Straßenmeter → Lage in der Szene
const zuB = (o, v) => {const [x, y] = B.zuBild(o.x, o.y, v); return {...o, x, y, h: o.h * v.z, r: (o.r || 0) + v.r, luft: (o.luft || 0) * v.z};};
const zuS = (o, v) => {const c = Math.cos(v.r) / v.z, s = Math.sin(v.r) / v.z, X = o.x - 540 - v.sx, Y = o.y - 985 - v.sy; return {...o, x: v.x + c * X + s * Y, y: v.y - s * X + c * Y, h: o.h / v.z, r: (o.r || 0) - v.r, luft: (o.luft || 0) / v.z};};

// ---------- Karte und Kachel ----------
function karteA(t) {
  const u = raus(...T.an, t, 2.5), q = t - T.an[1], ab = t > 42; if (ab) return {...MITTE, kipp: PI};
  const o = haltung({x: 1740, y: 905, s: .665, r: .17, luft: 120}, MITTE, u); o.kipp = PI + .30 * (1 - u) ** 1.3; const k = gleit(...T.hebt, t, .3, .4) ; o.matt = .55 * k; o.unsch = 3.2 * k; o.hell = 1 - .18 * k;
  const l = ruck(t - T.hebt[0], 4.6, 11); o.s *= 1 - .010 * l + .006 * ruck(q + .03, 4, 10) * (q < 0 ? 1 : 1); return o;}
const GROSS = {x: 540, y: 985, h: 404, r: -.016, luft: 58};
function busLage(t) {   // Federung: nickt beim Bremsen, sinkt beim Anfahren hinten ein, zittert auf der Fahrbahn
  const d = t - T.brems[0], g = t - T.gas, q = t - T.fall[1], v = tempo(t) / 2800, nick = .0125 * ss(.02, .30, d) * (1 - ss(.50, .74, d)) - .0052 * ruck(d - .66, 1.7, 4.2) - .0135 * ss(0, .24, g) * (1 - .55 * ss(.35, .95, g));
  return {x: sx(nase(t), t) - 1352 + 700, y: BODEN, r: nick, hub: 7 * ruck(q, 3.0, 7) + 5 * ss(.05, .3, d) * (1 - ss(.45, .8, d)) + 4 * ss(0, .25, g) * (1 - ss(.5, 1, g)) + v * (1.6 * Math.sin(TAU * 5.1 * t) + 1.1 * Math.sin(TAU * 7.7 * t + 1)), dreh: roh(t) / 62};}
const am = (L, u, v) => {const x = u - 700, y = v - 440, c = Math.cos(L.r), s = Math.sin(L.r); return [L.x + c * x - s * y, L.y - 56 + L.hub + s * x + c * y];};   // Punkt am Wagenkasten (Einheiten des Busses) → Lage in der Szene
const FELD = [980, 147, 284, 78];   // Anzeige: Mitte, Breite, Höhe
function kachel(t) {
  const sitz = {...K.stelle('A.171', karteA(t)), luft: .6, kipp: 0}, k = gleit(...T.hebt, t, .24, .42), q = t - T.fall[1]; if (t < T.hebt[0]) return null;
  let o = haltung(sitz, GROSS, k); o.y -= 54 * Math.sin(PI * k); o.r += .07 * Math.sin(PI * k) * (1 - k); o.h *= 1 + .05 * ruck(t - T.hebt[1] + .05, 2.6, 8); o.blitz = Math.max(.10, .95 * puls(t, T.hebt[0] - .02, .16, .75), .5 * puls(t, W('Damit') - .02, .12, .5)); o.h *= 1 + .022 * puls(t, W('Damit') - .02, .14, .45) + .02 * ss(39.8, 40.7, t);
  o.y += 5 * Math.sin(TAU * .55 * (t - 39.74)) * ss(39.74, 40.0, t); o.scan = t > T.scan[0] && t < T.scan[1] ? mix(-2.6, 2.6, (t - T.scan[0]) / (T.scan[1] - T.scan[0])) : -999;
  const h = ss(...T.holt, t); o.y -= 30 * h; o.h *= 1 + .035 * h; o.r += .02 * h; if (t <= T.fall[0]) return o;
  const L = busLage(t), [fx, fy] = am(L, FELD[0], FELD[1]), ziel = {x: fx, y: fy, h: 74, r: L.r, luft: 1.5, kipp: 0};   // im Bild gerechnet: Die Kachel fällt zuerst schneller als die Ansicht, dann holt die Ansicht sie ein
  if (q >= 0) {const um = (t - T.um[0]) / (T.um[1] - T.um[0]); if (um >= 1) return null; return {...ziel, h: 74 * (1 + .16 * ruck(q + .02, 4, 13)), kipp: PI / 2 * rein(0, 1, um, 1.6), blitz: Math.exp(-5 * q), luft: 1.5 + 10 * Math.max(0, um)};}
  const v = blick(t), u = cl((t - T.fall[0]) / (T.fall[1] - T.fall[0])), w = u * u * (1.9 - .9 * u), a = zuB(o, blick(T.fall[0])), b = zuB(ziel, v), m = haltung(a, b, w), unter = (985 + DY - v.y) * v.z * (1 - ss(.72, 1, u)); b.y -= unter; m.x = mix(a.x, b.x, ss(.10, 1, u)); m.y = mix(a.y, b.y, w) + 120 * Math.sin(PI * u ** .8); m.kipp = TAU * ss(.06, .97, u); m.r = mix(a.r, b.r, u) + .16 * Math.sin(PI * u); m.luft = mix(60, 4, u); m.blitz = mix(.25, 1, ss(.55, 1, u)); m.scan = -999; return zuS(m, v);}

// ---------- Leute: von links nach rechts, auf = Arm geht hoch, ab = Arm sinkt, takt = Winktempo, hoch = wie weit. Der Mann mit Tasche und der mit Mütze (auf: 99) warten nur ----------
const LEUTE = [{nr: 0, x: -184, y: 4}, {nr: 1, x: -44, y: -9}, {nr: 2, x: 92, y: 8}, {nr: 3, x: 216, y: -7}, {nr: 4, x: 346, y: 5}].map((p, i) => ({...p, auf: [41.72, 99, 41.90, 42.02, 99][i], takt: [1.9, 0, 2.5, 1.55, 0][i], hoch: [1, 0, .92, 1, 0][i], ab: 43.10 + .09 * i})), MAST = -338, STUFEN = 12, FUSS = BODEN + 70;
const TIEFE = LEUTE.map((_, i) => i).sort((a, b) => LEUTE[a].y - LEUTE[b].y);   // hinten zuerst: Ein sinkender Arm geht hinter dem vorbei, der weiter vorn steht
const SCHAUT = 1;   // dieser Mann dreht den Kopf und sieht dem Bus nach
let M = null;

// ---------- Kulisse: Häuserzeile in zwei Ebenen, Lichtkegel, Licht aus den Fenstern ----------
function haeuser(g, b, h, {saat, von, bis, oben, unten, licht}) {
  let x = 0, n = saat; const z = () => zufall(n++); while (x < b) {
    const w = 96 + 120 * z(), hh = mix(von, bis, z()), y = h - hh, art = z(); g.fillStyle = (() => {const v = g.createLinearGradient(0, y, 0, h); v.addColorStop(0, oben); v.addColorStop(1, unten); return v;})(); g.beginPath();
    if (art < .42) {const s = 26 + 22 * z(); g.moveTo(x, h); g.lineTo(x, y + s); g.lineTo(x + w / 2, y); g.lineTo(x + w, y + s); g.lineTo(x + w, h);} else if (art < .6) {g.roundRect(x, y, w, hh + 10, [5, 5, 0, 0]); g.rect(x + w * .2, y - 16, 15, 18);} else g.roundRect(x, y, w, hh + 10, [5, 5, 0, 0]); g.fill();
    g.save(); g.clip(); g.strokeStyle = 'rgba(120,170,255,.20)'; g.lineWidth = 3; g.stroke(); const sp = 30, r = 42; for (let i = 0; i < Math.floor((w - 20) / sp); i++) for (let j = 0; j < Math.floor((hh - 74) / r); j++) {const q = z(), fx = x + (w - Math.floor((w - 20) / sp) * sp) / 2 + i * sp + 7, fy = y + 62 + j * r; g.fillStyle = q < licht ? (z() < .7 ? 'rgba(255,222,158,.82)' : 'rgba(206,228,255,.75)') : 'rgba(4,12,50,.34)'; g.beginPath(); g.roundRect(fx, fy, 16, 22, 2); g.fill();} g.restore(); x += w + (z() < .25 ? 20 + 40 * z() : 2);}}
const kegel = g => {   // Licht der Scheinwerfer: ein Kegel in der Luft und ein Fleck auf der Fahrbahn. Die Lampe sitzt bei (20, 110)
  g.save(); g.filter = 'blur(16px)'; let v = g.createLinearGradient(20, 0, 900, 0); v.addColorStop(0, 'rgba(206,226,255,.50)'); v.addColorStop(.25, 'rgba(190,216,255,.20)'); v.addColorStop(1, 'rgba(180,210,255,0)'); g.fillStyle = v; g.beginPath(); g.moveTo(22, 102); g.lineTo(900, 46); g.lineTo(900, 262); g.lineTo(22, 120); g.fill();
  g.filter = 'blur(9px)'; g.translate(400, 244); g.scale(1, .085); v = g.createRadialGradient(-90, 0, 10, 0, 0, 380); v.addColorStop(0, 'rgba(222,236,255,.85)'); v.addColorStop(.5, 'rgba(200,222,255,.34)'); v.addColorStop(1, 'rgba(190,214,255,0)'); g.fillStyle = v; g.fillRect(-420, -400, 840, 800); g.restore();};
const fensterlicht = g => {g.filter = 'blur(13px)'; for (const [a, b, k] of [[74, 236, 1], [244, 420, 1], [428, 590, 1], [604, 820, .55], [834, 1128, 1], [1142, 1256, .5]]) {const v = g.createLinearGradient(0, 10, 0, 130); v.addColorStop(0, `rgba(214,230,255,${.52 * k})`); v.addColorStop(1, 'rgba(200,220,255,0)'); g.fillStyle = v; g.beginPath(); g.moveTo(a + 4, 14); g.lineTo(b - 4, 14); g.lineTo(b + 26, 128); g.lineTo(a - 8, 128); g.fill();}};

// ---------- Klappanzeige: Die Buchstaben sind Streifen aus dem fertigen Anzeigebild, jede Klappe fällt dreimal ----------
let SPALTEN = [];
function spalten(teil) {   // Lücken zwischen den Buchstaben suchen
  const c = teil.bild, g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data, an = []; for (let x = 0; x < c.width; x++) {let m = 0; for (let y = Math.round(c.height * .1); y < c.height * .92; y++) {const i = (y * c.width + x) * 4; if (d[i] > 200 && d[i + 1] > 130) m++;} an.push(m > 3);}
  const L = []; let a = -1, leer = 0; for (let x = 0; x < an.length; x++) {if (an[x]) {if (a < 0) a = x; leer = 0;} else if (a >= 0 && ++leer > teil.skala * 2.4) {L.push([a, x - leer + 1]); a = -1;}} if (a >= 0) L.push([a, an.length]);
  const k = L.map(([p, q]) => [p / teil.skala, q / teil.skala]); return k.map(([p, q], i) => ({m: (p + q) / 2, a: i ? (k[i - 1][1] + p) / 2 : 1, b: i < k.length - 1 ? (q + k[i + 1][0]) / 2 : teil.w - 1}));}
function anzeige(t, L) {
  const [cx, cy] = am(L, FELD[0], FELD[1]), c = Math.cos(L.r), s = Math.sin(L.r), ort = (dx, dy) => [cx + c * dx - s * dy, cy + s * dx + c * dy], [, , b, h] = FELD, gem = {x: cx, y: cy, r: L.r, b}, an = ss(T.um[0] + .05, T.um[1] + .02, t) ;
  if (t < T.klapp) {B.bild(M.aus171, gem); B.bild(M.a171, {...gem, deck: an}); B.bild(M.a171, {...gem, addieren: 1, deck: .9 * puls(t, T.um[0] + .08, .08, .35)});}
  else {const N = SPALTEN.length, FL = .062, glut = .55 * puls(t, T.klapp + .32, .12, .5); B.bild(M.aus171, gem);
    for (let i = 0; i < N; i++) {
      const S = SPALTEN[i], q = (t - T.klapp - .016 * i) / FL, n = Math.floor(q), f = q - n, bild = j => j <= 0 ? -1 : j >= 3 ? i : (i * 4 + j * 3 + 2) % N, br = S.b - S.a, mx = (S.a + S.b) / 2 - b / 2;
      const streifen = (j, sy, teil, hell = 1) => {const Q = bild(j), [zx, zy] = ort(mx, teil * h / 4 * sy), src = Q < 0 ? 0 : S.m - SPALTEN[Q].m, [px, py] = ort(src, 0); B.bild(Q < 0 ? M.a171 : M.leer, {x: px, y: py, r: L.r, b, sy, hell, zuschnitt: {x: zx, y: zy, b: br - .7, h: h / 2 * sy - .2, r: L.r}});};
      if (q <= 0) {streifen(0, 1, -1); streifen(0, 1, 1); continue;} if (q >= 3) {streifen(3, 1, -1); streifen(3, 1, 1); continue;}
      streifen(n + 1, 1, -1, .55 + .45 * f); streifen(n, 1, 1, 1 - .35 * f); const w = Math.cos(PI * f); if (Math.abs(w) > .03) streifen(w > 0 ? n : n + 1, Math.abs(w), w > 0 ? -1 : 1, .5 + .5 * Math.abs(w));}
    if (glut > .002) B.bild(M.leer, {...gem, addieren: 1, deck: glut});}
  const [lx, ly] = ort(0, 0); B.form({x: lx, y: ly, b, h: 1.1, r: L.r, farbe: '#020308', deck: .8 * ss(T.klapp - .02, T.klapp + .03, t)});}

// ---------- Zeichnen ----------
function bus(t) {
  const L = busLage(t), [bx, by] = am(L, 700, 440), v = blick(t), links = sx(nase(t), t) - 1352, breit = 560 / v.z; if (links > 540 + breit + 60 || links + 1400 < 540 - breit - 900) return;
  B.form({x: L.x, y: BODEN + 1, b: 1230, h: 17, ecke: 8, farbe: '#01030a', deck: .62, unsch: 7}); for (const r of ['hinten', 'vorn']) B.form({x: links + M.bus.anker[r][0] + 6, y: BODEN + 1, b: 120, h: 12, ecke: 6, farbe: '#000105', deck: .7, unsch: 4});
  B.bild(M.bus, {x: bx, y: by, anker: [700, 440], r: L.r, groesse: 1, hell: .90});
  for (const r of ['hinten', 'vorn']) {const o = {x: links + M.bus.anker[r][0], y: BODEN - 62, groesse: 1}; B.bild(M.rad, {...o, r: L.dreh, hell: .86}); B.bild(M.radlicht, o);}
  anzeige(t, L); B.bild(M.buslicht, {x: bx, y: by, anker: [700, 440], r: L.r, groesse: 1, addieren: 1, deck: 1 + .5 * ss(0, .2, t - T.brems[0]) * (1 - ss(.6, .8, t - T.brems[0]))});}
function leute(t) {
  const n = nase(t), v = tempo(t);
  for (const i of TIEFE) {const p = LEUTE[i];
    const x = sx(p.x, t); if (Math.abs(x - 540) > 640) continue; const auf = feder(t - p.auf, 1.35, 8.5), ab = gleit(p.ab, p.ab + .34, t, .5, .2), nachs = p.takt ? ruck(t - p.ab - .34, 1.9, 7) : 0, wink = Math.sin(TAU * (p.takt * (t - p.auf) + .23 * i)) * ss(p.auf + .28, p.auf + .5, t) * (1 - ss(p.ab - .12, p.ab, t)), hub = cl(auf) * p.hoch * (1 - ab), K0 = M.leute[p.nr];
    const wind = .016 * puls(t, 43.16 + .05 * i, .16, .5) * (1 - .1 * i), r = -.012 * cl(auf) * (1 - ab) + .010 * Math.sin(TAU * .5 * (t + i * .37)) * .5 + wind, y = FUSS + p.y, licht = Math.exp(-(((n + 190 - p.x) / 260) ** 2)) * cl(v / 900), hell = .80 + .28 * licht;
    B.form({x: x + 4, y: y - 1, b: 78, h: 13, ecke: 6.5, farbe: '#01030c', deck: .55, unsch: 5}); const c = Math.cos(r), s = Math.sin(r), F = K0.koerper.anker.fuss, an = ([u, w]) => [x + c * (u - F[0]) - s * (w - F[1]), y + s * (u - F[0]) + c * (w - F[1])];
    const gem = {groesse: 1, hell, matt: .10}, sack = 1 - .010 * ab; koerper(K0, {...gem, x, y, r, sy: sack}, i === SCHAUT ? gleit(43.34, 43.64, t, .3, .4) : 0, an);
    const st = Math.round(hub * STUFEN), A = K0.arm[st], rest = -(hub - st / STUFEN) * 126 * PI / 180 * -1, [ax, ay] = an(A.anker.schulter); B.bild(A, {...gem, x: ax, y: ay + 2.2 * ab, anker: 'schulter', r: r + rest + .085 * wink + .10 * nachs + .10 * (auf - cl(auf)), luft: 2.6, schatten: .55});}}
const ACHSE = 103.2, KOPFY = 92;   // Drehachse des Kopfs im Personenbild
function koerper(K0, o, dreh, an) {
  const gem = {...o, anker: 'fuss', luft: 9, schatten: .75}; if (!K0.kopf) return B.bild(K0.koerper, gem);
  const [x, y] = an([ACHSE, KOPFY]), k = {...o, x, y: y + 250 * (1 - o.sy), sy: 1, luft: 9, schatten: .75}; B.bild(K0.hinterkopf, k); if (Math.abs(Math.cos(PI * dreh)) > .26) B.bild(K0.kopf, {...k, kipp: PI * dreh, luft: 0}); B.bild(K0.koerper, gem);}
// Der Mann, der dem Bus nachschaut: Kopf und Rumpf getrennt. Der Kragen liegt vor dem Hals, dahinter dreht sich das Profil vor dem Hinterkopf
function kopfteile(nr, gr) {
  const f = 1.53 * gr, t = R.person({nr, nur: 'koerper'}), S = t.skala, [fx, fy] = t.anker.fuss, neu = (w, h) => {const c = new OffscreenCanvas(w * S, h * S), g = c.getContext('2d'); g.scale(S, S); return [c, g];}, cm = g => {g.translate(fx, fy); g.scale(f, f);};
  const ueberKragen = g => {g.beginPath(); g.moveTo(-60, -149.4); g.lineTo(-10.9, -149.4); g.bezierCurveTo(-9.6, -153, -9, -156.4, -6.6, -156.9); g.bezierCurveTo(-2, -158, 5, -158.4, 10.2, -155.8); g.bezierCurveTo(12.4, -153.6, 13, -150, 13.7, -146.8); g.lineTo(60, -146.8); g.lineTo(60, -260); g.lineTo(-60, -260); g.closePath(); g.fill();};
  const [rc, r] = neu(t.w, t.h); r.drawImage(t.bild, 0, 0, t.w, t.h); r.globalCompositeOperation = 'destination-out'; cm(r); ueberKragen(r);
  const [kc, k] = neu(80, 110); k.translate(40 - ACHSE, 55 - KOPFY); k.drawImage(t.bild, 0, 0, t.w, t.h); k.globalCompositeOperation = 'destination-in'; cm(k); ueberKragen(k);
  const [hc, h] = neu(80, 110); h.translate(40 - ACHSE, 55 - KOPFY); cm(h); const kx = -.5, ky = -164.5, stueck = (P, o) => {const q = R.form({s: S * f, box: [kx - 14, ky - 18, 28, 42], maske: g => g.fill(R.glatt(P.map(([x, y]) => [kx + x, ky + y]))), art: 'blase', hoch: .85, ...o}); h.drawImage(q.c, q.x, q.y, q.w, q.h);};
  stueck([[-4.9, 2], [4.9, 2], [5.6, 20], [-5.6, 20]], {farbe: '#c99a7c', mat: 'haut', rund: 6, hell: .8}); for (const v of [-1, 1]) stueck([[v * 6.6, -3.4], [v * 8.7, -4], [v * 9, -.5], [v * 7.6, 3.2], [v * 6.4, 2]], {farbe: '#c99a7c', mat: 'haut', rund: 2, hell: .9});
  stueck([[-7.7, -3], [-6.6, -9.2], [-3, -12.6], [1, -13], [4.6, -11.6], [7.2, -7.6], [7.7, -2], [6.9, 3.6], [4.4, 7.4], [0, 8.4], [-4.4, 7.4], [-6.9, 3.6]], {farbe: '#8d8d90', mat: 'stoff', matDazu: {r: .42, g: .9}, rund: 7.5, korn: (x, y) => .88 + .24 * R.sn(x * 2.6, y * .55)});
  return {koerper: B.motiv({...t, bild: rc}), kopf: B.motiv(kc, S), hinterkopf: B.motiv(hc, S)};}
const reihe = (bild, b, versatz, fn) => {const v = B.sicht(), halb = 620 / v.z; let x = (((versatz % b) + b) % b) - b; while (x - b / 2 < 540 + halb) {if (x + b / 2 > 540 - halb) fn(x); x += b;}};
function strasse(t) {
  const c = mitte(t); if (unten(t) < .03) return;
  for (const [m, f, y, h, u] of [[M.fern, .30, -34, .80, 2.2], [M.nah, .55, -40, .74, 1.1]]) reihe(m, m.b, 540 - c * f, x => B.bild(m, {x, y: BODEN + y - m.h / 2, groesse: 1, hell: h, unsch: u}));
  reihe(M.bahn, 1526, 540 - c, x => B.bild(M.bahn, {x, y: BODEN - 62 + 48, groesse: 1, hell: .46, matt: .55}));
  const L = busLage(t), [lx, ly] = am(L, 1342, 356); B.bild(M.kegel, {x: lx, y: ly, anker: [20, 110], r: L.r * .6, groesse: 1, addieren: 1, deck: .62}); bus(t);
  reihe(M.stein, 1526, 540 + 60 - c, x => B.bild(M.stein, {x, y: BODEN - 11 + 88, groesse: 1, hell: .30, matt: .62, luft: 22}));
  B.bild(M.boden, {x: L.x, y: BODEN + 66, groesse: 1, addieren: 1, deck: .34}); const mx = sx(MAST, t); if (Math.abs(mx - 540) < 620) {B.form({x: mx + 3, y: FUSS + 5, b: 44, h: 9, ecke: 4.5, farbe: '#01030c', deck: .5, unsch: 4}); B.bild(M.mast, {x: mx, y: FUSS + 6, anker: 'fuss', groesse: .80, luft: 9, schatten: .7, hell: .88, matt: .08, r: .006 * ruck(t - 41.8, 3.2, 5)});}
  leute(t);}

export const szene = {
  async laden() {
    await R.laden(); const b = R.bus({skala: 2}), rad = R.busrad({skala: 2}), a = (text, hell = 1) => R.anzeige({skala: 3, text, hell}), l = a('LEERFAHRT'), m = (q, sk = 2) => B.motiv(q, sk); SPALTEN = spalten(l); const male = (w, h, s, f) => {const c = new OffscreenCanvas(w * s, h * s), g = c.getContext('2d'); g.scale(s, s); f(g); return B.motiv(c, s);};
    M = {bus: m(b), buslicht: m(b.licht), rad: m(rad), radlicht: m(rad.licht), a171: m(a('171')), aus171: m(a('171', 0)), leer: m(l), stein: m(R.bordstein({skala: 1.4, w: 1530})), bahn: m(R.fahrbahn({skala: 1.4, w: 1530})), mast: m(R.mast({skala: 2})),
      fern: male(2000, 520, 1.3, g => haeuser(g, 2000, 520, {saat: 11, von: 300, bis: 470, oben: '#12409f', unten: '#0c2c7c', licht: .10})), nah: male(2300, 420, 1.3, g => haeuser(g, 2300, 420, {saat: 420, von: 170, bis: 330, oben: '#0c2f82', unten: '#08205c', licht: .24})), kegel: male(920, 320, 1, kegel), boden: male(1400, 150, 1, fensterlicht),
      leute: LEUTE.map((p, i) => ({...(i === SCHAUT ? kopfteile(p.nr, 1.045) : {koerper: m(R.person({nr: p.nr, nur: 'koerper'}))}), arm: Array.from({length: STUFEN + 1}, (_, i) => m(R.person({nr: p.nr, hub: i / STUFEN, nur: 'arm'})))}))};},
  ansicht(t) {const u = unten(t); return {...blick(t), saum: .80 * ss(.18, .72, u), dunkel: .42 * u, gx: -95 * ss(41.1, 42.3, t) * (1 - gleit(43.5, 44.26, t, .3, .5))};},
  zeichne(t) {
    strasse(t); const k = karteA(t), v = B.sicht(); if (unten(t) < .96) K.karte('A', {...k, marken: t < 42 && t > T.marker[0] ? [K.marke('A.171', ss(...T.marker, t))] : []});
    const z = kachel(t); if (z) K.kachel('A.171', z);},
};
const seite = (X, t) => (sx(X, t) - 540) * 1.28 / 540;   // Straßenmeter → Seite im Bild (−1 … 1)
export const EREIGNISSE = [{t: T.an[0], was: 'karte_schiebt', dauer: .40, x: .5}, {t: T.an[1] - .06, was: 'karte_landet', dauer: .2, x: 0}, {t: T.marker[0], was: 'marker', dauer: T.marker[1] - T.marker[0], x: .33}, {t: T.hebt[0], was: 'abheben', dauer: .4, x: .1}, {t: T.scan[0], was: 'lichtzug', dauer: T.scan[1] - T.scan[0], x: 0},
  {t: T.runter[0], was: 'eintauchen', dauer: T.runter[1] - T.runter[0], x: -.2}, {t: 41.02, was: 'bus_kommt', dauer: T.brems[1] - 41.02, x: -.3}, {t: T.fall[1], was: 'einrasten', dauer: .2, x: -.45}, {t: LEUTE[0].auf, was: 'arme', dauer: .6, x: .3}, {t: 41.90, was: 'bremse', dauer: .5, x: .1},
  {t: T.klapp, was: 'anzeige', dauer: .32, x: .05}, {t: T.gas, was: 'bus_gas', dauer: .95, x: .3}, {t: LEUTE[0].ab, was: 'arme', dauer: LEUTE[4].ab + .36 - LEUTE[0].ab, x: seite(LEUTE[2].x, 43.1)}, {t: T.rauf[0], was: 'aufziehen', dauer: T.rauf[1] - T.rauf[0], x: 0}];
