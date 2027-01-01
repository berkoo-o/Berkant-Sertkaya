// Staatskasse und Lohnabrechnung auf dem Platz, alles in STADTkoordinaten und Videozeit t. bauen() → Haus, pose(o, t) stellt Münzen, Tür, Tafel (mit B.haus(bauen(), [0, 0, 0], {beweglich: true})).
// Staatskasse: rundes Schatzhaus, darin ein Zylinder aus Münzstapeln. Es verschwinden immer die UNTERSTEN Münzen (sie sinken in den Sockel und bleiben dort versteckt), so sackt jeder Stapel Münze für Münze nach.
// Lohnabrechnung: roter Balken streicht die Lohnsteuer, das Netto zählt hoch, daneben wachsen drei Münzstapel aus dem Boden (gleiche Rechnung, nur umgekehrt).
import * as THREE from 'three'; import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {Haus} from './haus.js'; import {einheitszyl} from './formen.js'; import {ROT, TUERKIS, KASSE} from './plan.js'; import {B, E, LOS, L, zur, cl, ss, s5} from './zeit.js';
const PI = Math.PI, G = PI / 180, C1 = '#f1e9da', C2 = '#e6dac4', HOLZ = '#d9b07c', KUPFER = '#79ad9b', GOLD = ['#f2b948', '#eaae40', '#f6c55f'], INK = '#33302b', TEXT = '#6f4d24';
const zufall = n => {const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x);};

// ---------- Zeitplan ----------
const K0 = LOS.kasse, T1 = [B('kasse') - 0.1, E('kasse') + 0.4], T2 = [T1[1], B('antwort')], T3 = [K0, K0 + 1.55], TUER = [K0 + 0.1, K0 + 0.5], ROLL = [K0 + 0.95, K0 + 1.12, K0 + 1.3], RUHE = K0 + 3.3, ZR = zur(0);
const STRICH = [B('lohn') + 1.7, B('lohn') + 2.15], ZAEHL = [B('lohn') + 2.25, B('lohn') + 3.45], STAPEL = [B('lohn') + 2.25, B('lohn') + 3.75];
// Rückwärtslauf: Videozeit → „Zustandszeit“, die durch die Ereignisse zurückläuft (Münzen rollen heim, Kasse füllt sich, Tafel wird wieder heil)
const lin = (P, x) => {let i = 0; while (i + 2 < P.length && P[i + 1][0] < x) i++; const [a, u] = P[i], [b, v] = P[i + 1]; return u + (v - u) * cl((x - a) / (b - a));}, weich = x => x < 0.12 ? x * x / 0.2112 : x > 0.88 ? 1 - (1 - x) * (1 - x) / 0.2112 : (x - 0.06) / 0.88;
const zustand = (t, P) => t <= ZR[0] ? Math.min(t, P[0][1]) : t >= ZR[1] ? P[P.length - 1][1] : lin(P, weich((t - ZR[0]) / (ZR[1] - ZR[0])));
const RK = [[0, RUHE], [0.4, ROLL[0]], [0.58, T3[0]], [0.73, T2[0]], [1, T1[0]]], RL = [[0, STAPEL[1]], [0.3, STAPEL[1]], [1, STRICH[0]]];

// ---------- Lage: Kasse in Polarform (r, Azimut wie bei der Kamera), Tafel in (u rechts, v nach hinten, z) ----------
const [KX, KY] = KASSE, AT = -30, AS = -28, rund = (r, az) => [KX + r * Math.sin(az * G), KY - r * Math.cos(az * G)], tuer = (u, w) => [KX + w * Math.sin(AT * G) + u * Math.cos(AT * G), KY - w * Math.cos(AT * G) + u * Math.sin(AT * G)];
const TM = [8.2, -30.0], tafel = (u, v) => [TM[0] + u * Math.cos(AT * G) - v * Math.sin(AT * G), TM[1] + u * Math.sin(AT * G) + v * Math.cos(AT * G)], TD = [0, 0, AT * G];
const S1 = [4.4, 0.25], S2 = [3.84, 0.5], S3 = [3.4, 0.75], ZB = 0.77, RS = 2.85, ROH = 0.6, ZS = S3[1] + ROH, ZG = 5.95;      // Stufen [Radius, Oberkante], Münzboden, Säulenkreis, rote Steine, Säulenfuß, Unterkante Gebälk
const MD = 0.55, MH = 0.12, NM = 38, RI = [[0, 1], [0.6, 6], [1.2, 13], [1.8, 19]], P = {};                                          // Münze, Münzen je Stapel, Stapelringe [Radius, Anzahl]; P = Nummern der bewegten Klötze

function muenze(h, x, y, z, i, o = {}) {const k = h.stein('zyl', [MD, MD, MH], [x, y, z], {farbe: GOLD[Math.floor(zufall(i) * 3)], mat: 'metall', rauh: 0.42, metall: 0.35, rund: 0.022, ...o}); return k;}
const praegung = (h, k, x, y, z, seiten = [1]) => {for (const s of seiten) h.deko(k, 'zyl', [MD * 0.7, MD * 0.7, 0.014], [x, y, s > 0 ? z + MH - 0.004 : z - 0.01], {farbe: '#f8d582', mat: 'metall', rauh: 0.4, metall: 0.35, rund: 0.004});};

export function bauen() {const h = new Haus('kasse'), F = {fest: true}; h.dauer = 0;
  // ---------- Staatskasse ----------
  for (const [i, [r, z]] of [S1, S2, S3].entries()) h.stein('zyl', [2 * r, 2 * r, 0.25], [KX, KY, z - 0.25], {farbe: i === 1 ? C2 : C1, mat: 'stein', ...F, rund: 0.03}); h.stein('zyl', [4.46, 4.46, 0.06], [KX, KY, ZB - 0.06], {farbe: HOLZ, mat: 'holz', ...F, rund: 0.015});
  const luecke = 52, teil = (360 - luecke) / 9;                       // zehn Säulen, vorn eine breitere Lücke für die Tür
  for (let i = 0; i < 10; i++) {const az = AT + luecke / 2 + i * teil, [x, y] = rund(RS, az), d = [0, 0, az * G];
    h.stein('box', [0.86, 0.74, ROH], [x, y, S3[1]], {farbe: ROT, dreh: d, ...F}); const s = h.stein('zyl', [0.48, 0.48, ZG - ZS], [x, y, ZS], {farbe: C1, ...F, rund: 0.04}); h.deko(s, 'zyl', [0.66, 0.66, 0.16], [x, y, ZS], {farbe: C2}); h.deko(s, 'zyl', [0.6, 0.6, 0.1], [x, y, ZG - 0.28], {farbe: C2}); h.deko(s, 'box', [0.72, 0.72, 0.18], [x, y, ZG - 0.18], {farbe: C2, dreh: d});
    if (i < 9) {const am = az + teil / 2, [a, b] = rund(RS * Math.cos(teil / 2 * G), am); h.stein('box', [2 * RS * Math.sin(teil / 2 * G) - 0.9, 0.42, 0.42], [a, b, S3[1]], {farbe: C2, dreh: [0, 0, am * G], ...F});}}
  // Gebälk mit rundumlaufender Schrift, Gesims, Stufenringe, Kuppel, Laterne, Goldkugel
  const ring = (r, z, t, o) => h.stein('zyl', [2 * r, 2 * r, t], [KX, KY, z], {...F, ...o}), ge = ring(3.26, ZG, 1.0, {farbe: C1, rund: 0.04}); ring(3.34, ZG - 0.02, 0.14, {farbe: C2}); ring(3.52, ZG + 1.0, 0.22, {farbe: C2, rund: 0.05}); ring(3.05, ZG + 1.22, 0.2, {farbe: C1}); ring(2.8, ZG + 1.42, 0.18, {farbe: C2});
  h.stein('kugel', [5.2, 5.2, 2.5], [KX, KY, ZG + 1.6 - 1.25], {farbe: KUPFER, ...F}); ring(0.52, ZG + 2.76, 0.12, {farbe: C2}); ring(0.38, ZG + 2.88, 0.34, {farbe: C1}); h.stein('kugel', [0.66, 0.66, 0.66], [KX, KY, ZG + 3.16], {farbe: GOLD[0], mat: 'metall', rauh: 0.28, metall: 0.45, ...F});
  const W = {S: 0.655, T: 0.63, A: 0.735, K: 0.7, E: 0.6}, fs = 0.85, sp = 0.035, txt = 'STAATSKASSE', br = [...txt].map(c => W[c] + sp), ges = br.reduce((a, b) => a + b); let u = -ges / 2;
  [...txt].forEach((c, i) => {const az = AS + (u + br[i] / 2) * fs / 3.28 / G; u += br[i]; h.schild(ge, {malen: (g, w, H) => {g.font = `800 ${fs * w}px "Inter Tight"`; g.fillStyle = TEXT; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText(c, w / 2, H / 2 + 0.365 * fs * w);}}, [br[i] * fs, 0.8], [...rund(3.275, az), ZG + 0.57], {dreh: [0, 0, az * G], dichte: 200});});
  // Türrahmen mit Eurotaler, zwei Türflügel (bewegt)
  const TW = 2.78, TB = 0.58, TH = 1.72, dt = [0, 0, AT * G]; for (const s of [-1, 1]) h.stein('box', [0.16, 0.3, TH], [...tuer(s * (TB + 0.08), TW), S3[1]], {farbe: C1, dreh: dt, ...F}); const st = h.stein('box', [1.66, 0.4, 0.26], [...tuer(0, TW), S3[1] + TH], {farbe: C2, dreh: dt, ...F});
  h.deko(st, 'zyl', [0.62, 0.62, 0.12], [...tuer(0, TW + 0.22), S3[1] + TH + 0.16], {farbe: GOLD[0], mat: 'metall', rauh: 0.42, metall: 0.35, dreh: [PI / 2, AT * G, 0]}); h.schild(st, {text: '€', farbe: TEXT, gross: 1.0}, [0.5, 0.5], [...tuer(0, TW + 0.285), S3[1] + TH + 0.225], {dreh: dt, dichte: 300});
  P.tuer = [-1, 1].map(s => {const k = h.stein('box', [TB - 0.015, 0.09, TH - 0.03], [...tuer(s * TB / 2, TW + 0.05), S3[1] + 0.01], {farbe: HOLZ, mat: 'holz', dreh: dt, g: 'tuer'}); for (const z of [0.16, 0.92]) h.deko(k, 'box', [0.36, 0.13, 0.62], [...tuer(s * TB / 2, TW + 0.05), S3[1] + z], {farbe: '#c99c66', mat: 'holz', dreh: dt, rund: 0.03}); h.deko(k, 'kugel', [0.1, 0.1, 0.1], [...tuer(s * 0.075, TW + 0.15), S3[1] + 0.8], {farbe: GOLD[0], mat: 'metall'}); return {k, s};});
  // Münzstapel: innen genügen die obersten Münzen, der Rest ist nie zu sehen
  P.stapel = []; let nr = 0; RI.forEach(([r, n], q) => {for (let i = 0; i < n; i++) {const az = AT + i * 360 / n, [x, y] = rund(r, az), H = NM - (q === 3 ? 1 : 0) + Math.floor(zufall(nr + 3) * 3) - 1, vorn = q === 3 && (i < 2 || i === n - 1), von = q < 2 ? H - 13 : 0, m = [];
      for (let j = von; j < H; j++) {const id = nr * 50 + j, a = zufall(id) * 6.28, d = 0.015 * zufall(id + 0.5), p = [x + d * Math.cos(a), y + d * Math.sin(a), ZB + j * MH], top = j === H - 1, k = muenze(h, ...p, id, {g: 'kasse'}); if (top) praegung(h, k, ...p, vorn ? [1, -1] : [1]); m.push({k, j, x: p[0], y: p[1]});}
      const welle = 0.5 + 0.5 * Math.sin((az - AT) * G + r * 1.1); P.stapel.push({m, H, d1: 0.3 * welle, d2: zufall(nr + 9) * 3.4, d3: vorn ? 0 : 0.1 + 0.25 * (0.5 - 0.5 * Math.cos((az - AT) * G)) * r / 1.8 * 0.8 + 0.1 * zufall(nr + 5), rest: vorn ? 1 : 0}); if (vorn) P.stapel[P.stapel.length - 1].rolle = i === 0 ? 0 : i === 1 ? 1 : 2; nr++;}});
  // ---------- Lohnabrechnung ----------
  const Z0 = 0.5, TB2 = 3.8, TH2 = 4.6, box = (b, t, hh, u, v, z, o) => ['box', [b, t, hh], [...tafel(u, v), z], {dreh: TD, ...o}]; for (const s of [-1, 1]) {h.stein('box', [0.62, 0.95, Z0], [...tafel(s * 1.25, 0.02), 0], {farbe: '#c89a78', dreh: TD, ...F});}
  const ta = h.stein('box', [TB2 - 0.2, 0.16, TH2 - 0.2], [...tafel(0, 0.05), Z0 + 0.1], {farbe: '#fffaf0', mat: 'matt', maser: 0, glut: 0.2, dreh: TD, ...F}); for (const s of [-1, 1]) {h.deko(ta, 'box', [0.17, 0.34, TH2], [...tafel(s * (TB2 / 2 - 0.085), 0), Z0], {farbe: HOLZ, mat: 'holz', dreh: TD}); h.deko(ta, 'box', [TB2 - 0.34, 0.34, 0.2], [...tafel(0, 0), s < 0 ? Z0 : Z0 + TH2 - 0.2], {farbe: HOLZ, mat: 'holz', dreh: TD});}
  h.deko(ta, 'box', [0.9, 0.4, 0.2], [...tafel(0, 0), Z0 + TH2 - 0.06], {farbe: '#3c444d', dreh: TD, rund: 0.05}); h.deko(ta, 'box', [0.34, 0.3, 0.16], [...tafel(0, 0), Z0 + TH2 + 0.13], {farbe: '#3c444d', dreh: TD, rund: 0.05});      // Klemme
  for (const [z, f] of [[ZEILE[1], ROT], [ZEILE[2], TUERKIS]]) h.deko(ta, 'box', [0.2, 0.14, 0.2], [...tafel(-1.53, -0.05), z - 0.1], {farbe: f, dreh: TD, rund: 0.03});                       // Rot = Steuern, Türkis = Beiträge
  h.schild(ta, {malen: malePapier}, [PB, PH], [...tafel(0, -0.034), Z0 + TH2 / 2], {dreh: TD, dichte: 300, rauh: 0.85}); P.tSteuer = h.T.length; h.schild(ta, {malen: (g, w, H) => maleSteuer(g, w, H, 0)}, [PB, 0.5], [...tafel(0, -0.036), ZEILE[1]], {dreh: TD, dichte: 300, rauh: 0.85}); P.tNetto = h.T.length; h.schild(ta, {malen: (g, w, H) => maleNetto(g, w, H, 3054, 0)}, [PB, 1.36], [...tafel(0, -0.036), 1.5], {dreh: TD, dichte: 300, rauh: 0.85});
  P.lohn = [[2.45, 0.1, 11, 0], [3.05, -0.02, 16, 0.18], [2.72, -0.5, 7, 0.4]].map(([u, v, n, d], q) => {const [x, y] = tafel(u, v), m = []; for (let j = 0; j < n; j++) {const id = 9000 + q * 40 + j, a = zufall(id) * 6.28, e = 0.018 * zufall(id + 0.5), p = [x + e * Math.cos(a), y + e * Math.sin(a), j * MH], k = muenze(h, ...p, id, {g: 'lohn'}); if (j === n - 1) praegung(h, k, ...p); m.push({k, j, x: p[0], y: p[1]});} return {m, H: n, d};});
  h.frei = () => Infinity; return h;}

// ---------- Schrift auf der Tafel ----------
const PB = 3.46, PH = 4.2, ZEILE = [3.86, 3.28, 2.7];      // Papier (Breite, Höhe), Höhe der drei Zeilen über dem Boden
const punkt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, '.') + ' €';
const zeile = (g, m, y, a, b, fa, fb) => {g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = fa; g.font = `600 ${0.25 * m}px "Inter Tight"`; g.fillText(a, 0.36 * m, y + 0.091 * m); g.textAlign = 'right'; g.fillStyle = fb; g.font = `800 ${0.278 * m}px "Inter Tight"`; g.fillText(b, (PB - 0.15) * m, y + 0.1 * m);};
function malePapier(g, w, H) {const m = w / PB, y = z => H / 2 - (z - 2.8) * m; g.clearRect(0, 0, w, H); g.fillStyle = INK; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.font = `800 ${0.4 * m}px "Inter Tight"`; g.fillText('Lohnabrechnung', 0.14 * m, y(4.36));
  g.fillRect(0.14 * m, y(4.2), (PB - 0.28) * m, 0.035 * m); zeile(g, m, y(ZEILE[0]), 'Brutto', '4.851 €', INK, INK); zeile(g, m, y(ZEILE[2]), 'Sozialabgaben', '−1.055 €', INK, INK); g.fillStyle = '#d8cdb8'; for (const z of [3.57, 2.99]) g.fillRect(0.14 * m, y(z), (PB - 0.28) * m, 0.014 * m); g.fillStyle = INK; g.fillRect(0.14 * m, y(2.36), (PB - 0.28) * m, 0.035 * m);}
function maleSteuer(g, w, H, weg) {const m = w / PB; g.clearRect(0, 0, w, H); g.globalAlpha = 1 - 0.2 * weg; zeile(g, m, H / 2, 'Lohnsteuer', '−742 €', ROT, ROT); g.globalAlpha = 1;}
function maleNetto(g, w, H, n, hell) {const m = w / PB; g.clearRect(0, 0, w, H); if (hell > 0) {g.fillStyle = '#f3cf6b'; g.globalAlpha = 0.85; g.beginPath(); g.roundRect(0.1 * m, 0.02 * m, (PB - 0.2) * m * hell, H - 0.04 * m, 0.08 * m); g.fill(); g.globalAlpha = 1;}
  g.fillStyle = INK; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.font = `600 ${0.36 * m}px "Inter Tight"`; g.fillText('Netto', 0.2 * m, 0.4 * m); g.textAlign = 'right'; g.font = `800 ${0.8 * m}px "Inter Tight"`; g.fillText(punkt(n), (PB - 0.22) * m, 1.16 * m);}

// ---------- Rollende Münzen: Bahn von Hand (u rechts, w nach vorn, gemessen an der Türachse), Fall über die Stufen gerechnet ----------
const RAD = MD / 2, BAHN = [
  {P: [[0, 1.8], [-0.2, 2.75], [-0.86, 3.75], [-1.75, 4.25], [-2.75, 3.68], [-3.35, 3.12]], T: 1.6, um: 1},                      // läuft links um die Stufen herum
  {P: [[0.585, 1.703], [0.36, 2.75], [0.9, 3.8], [1.7, 4.2], [2.45, 3.86]], T: 1.48, um: -1},                                        // rechts
  {P: [[-0.585, 1.703], [-0.36, 2.75], [-0.84, 3.7], [-1.3, 4.36], [-1.62, 4.5]], T: 1.38, um: 1}];                                 // bleibt vorn links liegen
const hoehe = r => r < 2.23 ? ZB : r < S3[0] ? S3[1] : r < S2[0] ? S2[1] : r < S1[0] ? S1[1] : 0;
function bahn({P: pt, T, um}) {const c = new THREE.CatmullRomCurve3(pt.map(([u, w]) => new THREE.Vector3(...tuer(u, w), 0)), false, 'centripetal'); c.arcLengthDivisions = 400; const len = c.getLength(), dt = 1 / 400, n = Math.ceil(T / dt), A = []; let z = ZB + RAD, vz = 0;
  const weg = t => {const x = cl(t / T), a = 0.16, b = 0.52, v = 1 / (1 - a / 2 - b / 2); return len * (x < a ? v * x * x / 2 / a : x < 1 - b ? v * (x - a / 2) : 1 - v * (1 - x) * (1 - x) / 2 / b);};      // anrollen, gleiten, auslaufen
  for (let i = 0; i <= n; i++) {const s = weg(i * dt), p = c.getPointAt(cl(s / len)), q = c.getTangentAt(cl(s / len)); let g = 0; for (let k = -8; k <= 8; k++) {const o = k / 8 * RAD * 0.98; g = Math.max(g, hoehe(Math.hypot(p.x + q.x * o - KX, p.y + q.y * o - KY)) + Math.sqrt(RAD * RAD - o * o));}
    if (i) {vz -= 9.81 * dt; z += vz * dt; if (z <= g) {z = g; vz = vz < -0.5 ? -vz * 0.22 : 0;}} A.push([p.x, p.y, z, Math.atan2(q.y, q.x), s / RAD]);}
  return {A, T, um, dt};}
const qz = new THREE.Quaternion(), qx = new THREE.Quaternion(), qy = new THREE.Quaternion(), Q0 = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -PI / 2), AX = new THREE.Vector3(1, 0, 0), AY = new THREE.Vector3(0, 1, 0), AZ = new THREE.Vector3(0, 0, 1);
const dreh = (kurs, kipp, roll) => {qz.setFromAxisAngle(AZ, kurs); qx.setFromAxisAngle(AX, -kipp); qy.setFromAxisAngle(AY, roll); return qz.clone().multiply(qx).multiply(qy).multiply(Q0);};
const AUF = 0.26, UM = 0.3;      // Dauer des Aufrichtens und des Umfallens
function rolle(b, x, y, tau) {const {A, T, um} = b, e = MH / 2, a0 = A[0]; if (tau <= 0) return null;
  if (tau < AUF) {const k = (1 - ss(0, 1, tau / AUF)) * PI / 2; return [[x + (a0[0] - x) * (1 - k * 2 / PI), y + (a0[1] - y) * (1 - k * 2 / PI), ZB + RAD * Math.cos(k) + e * Math.sin(k)], dreh(a0[3], -k * um, 0)];}      // liegt → steht auf der Kante
  const f = cl((tau - AUF) / T) * (A.length - 1), i = Math.min(A.length - 2, Math.floor(f)), u = f - i, p = A[i].map((v, c) => v + (A[i + 1][c] - v) * u); const v = (tau - AUF - T + 0.12) / UM; let k = 0;      // Neigung: kippt beschleunigt, prallt zweimal klein zurück
  if (v > 0) k = v < 1 ? v ** 2.3 : v < 1.6 ? 1 - 0.09 * Math.sin((v - 1) / 0.6 * PI) : v < 1.95 ? 1 - 0.025 * Math.sin((v - 1.6) / 0.35 * PI) : 1; k *= PI / 2; const s = Math.sin(k), c = Math.cos(k), q = um * (e - e * c + RAD * s), n = [-Math.sin(p[3]), Math.cos(p[3])];
  return [[p[0] + n[0] * q, p[1] + n[1] * q, p[2] - RAD + RAD * c + e * s], dreh(p[3], um * k, p[4])];}

// ---------- Stellung zur Zeit t ----------
const stufe = (g, hart) => {const f = g - Math.floor(g); return Math.floor(g) + (hart ? (f < 0.93 ? 0 : ((f - 0.93) / 0.07) ** 2) : f + (ss(0.15, 1, f) - f) * 0.6);}, gerade = x => {x = cl(x); return x < 0.15 ? x * x / 0.255 : x > 0.85 ? 1 - (1 - x) * (1 - x) / 0.255 : (x - 0.075) / 0.85;};
const versenkt = (m, g, boden) => m.j < g ? boden + Math.max(-MH - 0.03, (m.j - g) * MH - 0.03 * cl(g - m.j)) : boden + (m.j - g) * MH;      // Unterkante einer Münze, wenn unten g Münzen verschwunden sind
// Große Scheiben (Stufen, Gebälk) bekommen eine feinere Rundung als die Einheitsform mit 28 Ecken
function feineScheiben(o) {for (const b of [...o.dynB]) {if (b.form !== 'zyl') continue; const I = b.S.map((_, i) => i).filter(i => b.S[i].s[0] > 0.7 && b.S[i].s[1] > 0.7), n = I.length, g = einheitszyl(88), m = new THREE.InstancedMesh(g, b.m.material, n), c = new THREE.Color();
  for (const a of ['aMass', 'aStoff']) {const q = b.m.geometry.attributes[a], z = new Float32Array(n * 4); I.forEach((i, k) => {for (let j = 0; j < 4; j++) {z[k * 4 + j] = q.array[i * 4 + j]; if (a === 'aMass') q.array[i * 4 + j] = 0;}}); q.needsUpdate = true; g.setAttribute(a, new THREE.InstancedBufferAttribute(z, 4));}
  I.forEach((i, k) => {b.m.getColorAt(i, c); m.setColorAt(k, c);}); m.customDepthMaterial = b.m.customDepthMaterial; m.castShadow = m.receiveShadow = true; m.frustumCulled = false; o.gruppe.add(m); o.dynB.push({form: 'scheibe', m, S: I.map(i => b.S[i]), L: I.map(i => b.L[i])});}}
function vorbereiten(o) {feineScheiben(o); const g = new RoundedBoxGeometry(1, 0.1, 0.066, 3, 0.028), m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color: ROT, roughness: 0.42, metalness: 0})); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.position.set(...tafel(0, -0.09), ZEILE[1]); m.rotation.z = AT * G; m.userData.x = Float32Array.from(g.attributes.position.array); o.gruppe.add(m);
  const txt = i => {const map = o.T[i].m.material.map, c = map.image, g = c.getContext('2d'); let alt = ''; return (s, malen) => {if (s === alt) return; alt = s; malen(g, c.width, c.height); map.needsUpdate = true;};}; return {strich: m, steuer: txt(P.tSteuer), netto: txt(P.tNetto), bahn: BAHN.map(bahn), eins: new THREE.Quaternion()};}
export function pose(o, t) {const D = o.kasse ||= vorbereiten(o), t0 = zustand(t, RK), tl = zustand(t, RL), rueck = t > ZR[0], q1 = D.eins;
  // Kasse: Münzstand je Stapel
  for (const s of P.stapel) {const n1 = Math.round(0.45 * s.H), n2 = Math.round(0.7 * s.H) - n1, n3 = s.H - s.rest - n1 - n2, g1 = n1 * gerade((t0 - T1[0] - s.d1) / (T1[1] - T1[0] - 0.3)), g2 = n2 * cl((t0 - T2[0] - s.d2) / (T2[1] - T2[0] - 3.4)), g3 = n3 * gerade((t0 - T3[0] - s.d3) / (s.rest ? 0.92 : T3[1] - T3[0] - 0.42)), g = g1 + g2 + g3, w = rueck ? g : stufe(g, g2 > 0 && g2 < n2);
    for (const m of s.m) {const top = s.rolle !== undefined && m.j === s.H - 1, r = top && rolle(D.bahn[s.rolle], m.x, m.y, t0 - ROLL[s.rolle]); if (r) o.setze(m.k, r[0], r[1]); else o.setze(m.k, [m.x, m.y, versenkt(m, w, ZB) + MH / 2], q1);}}
  // Tür springt auf, wenn der letzte Dominostein auf die Stufen schlägt
  const f = cl((t0 - TUER[0]) / (TUER[1] - TUER[0])), auf = (1 - (1 - f) ** 2.6 + 0.07 * Math.sin(cl((t0 - TUER[1]) / 0.35) * PI) * -1) * 118; for (const {k, s} of P.tuer) {const a = (AT + s * auf) * G, [x, y] = tuer(s * TBH, TWH), b = -s * TBH / 2; o.setze(k, [x + b * Math.cos(a), y + b * Math.sin(a), S3[1] + 0.01 + 0.845], qz.setFromAxisAngle(AZ, a));}
  // Tafel: Strich, Netto, Stapel
  const l = gerade((tl - STRICH[0]) / (STRICH[1] - STRICH[0])), a = D.strich.geometry.attributes.position, X = D.strich.userData.x, von = -1.33, bis = PB / 2 - 0.08; D.strich.visible = l > 0.002; if (D.strich.visible) {const len = Math.max(0.08, (bis - von) * l); for (let i = 0; i < X.length; i += 3) a.array[i] = X[i] < 0 ? von + X[i] + 0.5 : von + len + X[i] - 0.5; a.needsUpdate = true;}
  const weg = Math.round(20 * ss(STRICH[1] - 0.1, STRICH[1] + 0.3, tl)) / 20, n = Math.round(3054 + 742 * s5(ZAEHL[0], ZAEHL[1], tl)), hell = Math.round(60 * ss(ZAEHL[0] - 0.15, ZAEHL[0] + 0.45, tl)) / 60; D.steuer('s' + weg, (g, w, H) => maleSteuer(g, w, H, weg)); D.netto(n + '|' + hell, (g, w, H) => maleNetto(g, w, H, n, hell));
  for (const s of P.lohn) {const g = s.H * (1 - gerade((tl - STAPEL[0] - s.d) / (STAPEL[1] - STAPEL[0] - 0.4))), w = rueck ? g : stufe(g, false); for (const m of s.m) o.setze(m.k, [m.x, m.y, versenkt(m, w, 0) + MH / 2], q1);}
  o.auf();}
const TBH = 0.58, TWH = 2.83;      // Türangel: Abstand von der Türmitte und von der Kassenmitte
