// „Umtausch ist kein Recht“ im Knete-Look (17.12.2026, kurzes Video von etwa 45 s, Vorlage: blackfriday/src/bf.js).
// Eine Knetplatte mit vier Stationen in einer Reihe, die Kamera fährt ruhig von Station zu Station:
// A Laden mit Theke (das Geschenk wird zurückgeschoben, Klapptafel „RECHT?“ → „KULANZ“, Kassenbon mit Zusage),
// B Haustür mit Paket (Klapptafel „14 TAGE“ → „31. JAN.“, Pfeil zurück), C Spielzeugauto, dem ein Rad abfällt (Schild „2 JAHRE“),
// D Kommode mit Schublade und altem Gutschein von 2023, daneben der Kalender „31.12.“. Am Ende die ganze Platte mit der Frage.
// Rot ist nur die Geschenkschleife (roter Faden). Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1), im Video beginnt die Stimme bei 0,15 s.
import {THREE, W, H, RED, PI, clamp, lerp, seg, sm, eo, eio, back, popIn, V3, renderer, scene, cam, lightRig, tex, add, grp, rbox, clay, redClay, PAL, T2,
  decal, text3d, plinth, person, arm, tree, fit, K, makeCam, makeOverlays, outro, dimLights} from '../../kit/knete_kit.js';

const VO = 0.15, OUT0 = 43.75, END_V = 46.75;
const FPSQ = +(new URLSearchParams(location.search).get('fps') || 30);
const WORDS = (await (await fetch('umtausch/voice/words.json')).json()).words;
await Promise.all(['800 60px "Inter Tight"', '600 40px Poppins', '500 40px Poppins'].map(f => document.fonts.load(f)));
const S = new THREE.Group(); scene.add(S);
const XS = [-3.5, -1.17, 1.17, 3.5], ZS = -0.2;
plinth(S, 9.8, 2.9, [[-1, -1], [1, -1], [-1, 1], [1, 1]]);
add(S, rbox(9.4, 0.02, 0.62, 0.01), clay(0xe7dccb, {bumpScale: 2}), 0, 0.01, 0.92);
lightRig(0, 0, 5.6);
const mat = (par, w, d, c) => add(par, rbox(w, 0.03, d, 0.012), clay(c, {bumpScale: 2.6}), 0, 0.015, 0);
for (const [x, z, s] of [[-2.335, -1.12, 0.7], [0, -1.12, 0.66], [2.335, -1.12, 0.7], [-4.55, -0.35, 0.68], [4.55, -0.35, 0.68]]) tree(S, x, z, s);
const DEEP = clay(PAL.deep), INK = '#3e3f5a';
// a gift with the red ribbon (the red thread of the video)
function gift(par, w, h, d, col, bow = 1) {const G = grp(par); add(G, rbox(w, h, d, Math.min(w, h, d) * 0.12), clay(col), 0, h / 2, 0);
  const rm = redClay(0.16); add(G, rbox(w + 0.006, h + 0.006, 0.028 * bow, 0.008), rm, 0, h / 2, 0); add(G, rbox(0.028 * bow, h + 0.006, d + 0.006, 0.008), rm, 0, h / 2, 0);
  for (const sx of [-1, 1]) {const l = add(G, new THREE.TorusGeometry(0.03 * bow, 0.011 * bow, 10, 20), rm, sx * 0.03 * bow, h + 0.022 * bow, 0); l.rotation.y = PI / 2; l.rotation.x = sx * 0.5;}
  add(G, new THREE.SphereGeometry(0.016 * bow, 12, 10), rm, 0, h + 0.012 * bow, 0); return G;}
// a flip sign (like blackfriday): front and back text; it tips over the horizontal axle, so nothing swings sideways into anything
function flipSign(par, x, z, bw, front, back, size) {const G = grp(par, x, 0, z); add(G, rbox(bw + 0.08, 0.06, 0.24, 0.03), clay(PAL.cream), 0, 0.03, 0);
  for (const sx of [-1, 1]) {add(G, rbox(0.05, 0.3, 0.06, 0.02), DEEP, sx * (bw / 2 + 0.02), 0.06 + 0.15, 0); add(G, new THREE.SphereGeometry(0.032, 18, 12), DEEP, sx * (bw / 2 + 0.02), 0.3, 0);}
  const Rr = grp(G, 0, 0.3, 0); add(Rr, rbox(bw - 0.04, 0.3, 0.04, 0.02), clay(0xfbf8f1, {bumpScale: 1}), 0, 0, 0);
  const a = text3d(Rr, front, size, 0.05, DEEP); a.position.set(0, -0.37 * size, 0.055);
  const b = text3d(Rr, back, size, 0.05, DEEP); b.rotation.x = PI; b.position.set(0, 0.37 * size, -0.055); return {G, Rr};}

// ------------------------------------------------------------------ A: the shop with the counter
const A = grp(S, XS[0], 0, ZS); mat(A, 1.85, 1.3, PAL.pink);
add(A, rbox(1.55, 1.05, 0.55, 0.06), clay(PAL.peach), 0, 0.525, -0.3);
decal(A, 0.95, 0.5, tex(760, 400, (g, w, h) => {g.fillStyle = '#cfe6f7'; g.fillRect(0, 0, w, h); g.fillStyle = '#b6d6ee'; g.fillRect(0, h * 0.72, w, h * 0.28);
  [[80, 160, 150, 120, '#9fe0c6'], [290, 200, 120, 80, '#f7dd7c'], [460, 140, 190, 140, '#c4a8f0'], [60, 300, 150, 40, '#f2a7c3'], [330, 300, 160, 40, '#9cc8f2'], [530, 300, 140, 40, '#f7dd7c']].forEach(([x, y, ww, hh, c]) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, ww, hh, 12); g.fill();});
  g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 10; g.beginPath(); g.moveTo(60, 40); g.lineTo(180, 0); g.moveTo(110, 60); g.lineTo(260, 0); g.stroke();}), 0.2, 0.47, -0.023);
add(A, rbox(1.0, 0.06, 0.04, 0.02), clay(PAL.cream), 0.2, 0.19, -0.01);
add(A, rbox(0.3, 0.62, 0.03, 0.03), DEEP, -0.52, 0.31, -0.02);
add(A, new THREE.SphereGeometry(0.018, 12, 10), clay(PAL.yellow), -0.42, 0.31, 0.0);
{const aw = grp(A, 0, 0.84, 0.02); aw.rotation.x = 0.55;
  add(aw, rbox(1.55, 0.03, 0.34, 0.012), clay(0xffffff, {map: tex(512, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#f3ece0' : '#9fe0c6'; g.fillRect(i * w / 8, 0, w / 8 + 1, h);}})}), 0, 0, 0.17);}
add(A, rbox(1.0, 0.24, 0.06, 0.04), clay(PAL.cream), 0, 1.2, -0.26);
decal(A, 0.92, 0.2, tex(800, 170, (g, w, h) => T2(g, 'GESCHENKE', w / 2, h / 2 + 4, '800 112px "Inter Tight"', '#5b4a9a')), 0, 1.2, -0.228);
// the counter, the shop assistant behind it, the customer on the right
add(A, rbox(0.62, 0.3, 0.2, 0.04), clay(PAL.lilac), 0.3, 0.15, 0.3);
add(A, rbox(0.66, 0.03, 0.24, 0.012), clay(PAL.cream), 0.3, 0.315, 0.3);
const CLERK = person(A, 0.3, 0.07, {body: PAL.mint, s: 0.98});
const BUYER = person(A, 0.84, 0.33, {body: PAL.sky, ry: -PI / 2, s: 1.0});
const GIFT = gift(A, 0.15, 0.12, 0.15, PAL.yellow); GIFT.position.set(0.5, 0.33, 0.3);
const SIGNA = flipSign(A, -0.47, 0.48, 0.78, 'RECHT?', 'KULANZ', 0.108);
// the receipt hovering above the customer: lines, a total, and later the green promise „Umtausch bis 15.01.“
const RC = grp(A, 0.62, 1.02, 0.62); RC.scale.setScalar(1.18); const RCI = grp(RC);
{const t = tex(380, 500, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, 0); for (let i = 0; i <= 10; i++) g.lineTo(w - i * w / 10, h - (i % 2 ? 0 : 16)); g.closePath(); g.fill();
    T2(g, 'KASSENBON', w / 2, 52, '800 44px "Inter Tight"', INK); g.fillStyle = '#c9c4bb'; for (let i = 0; i < 4; i++) g.fillRect(40, 100 + i * 36, i % 2 ? 200 : 250, 12);
    g.fillRect(40, 250, w - 80, 4); T2(g, 'Summe', 40, 286, '600 34px Poppins', INK, 'left'); T2(g, '29,99 €', w - 40, 286, '600 34px Poppins', INK, 'right');});
  decal(RCI, 0.36, 0.474, t, 0, 0, 0, {double: false});}
const STAMP = decal(RCI, 0.32, 0.14, tex(400, 175, (g, w, h) => {g.strokeStyle = '#3f9a63'; g.lineWidth = 9; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 18); g.stroke();
  T2(g, 'UMTAUSCH', w / 2, 62, '800 58px "Inter Tight"', '#3f9a63'); T2(g, 'BIS 15.01.', w / 2, 122, '800 50px "Inter Tight"', '#3f9a63');}), 0, -0.135, 0.004);
STAMP.rotation.z = 0.08; STAMP.material.opacity = 0; STAMP.material.depthWrite = false; STAMP.renderOrder = 2;

// ------------------------------------------------------------------ B: the front door, the parcel arrives
const B = grp(S, XS[1], 0, ZS); mat(B, 1.85, 1.3, PAL.sky);
add(B, rbox(1.1, 1.05, 0.4, 0.06), clay(PAL.apricot), 0, 0.525, -0.4);
add(B, rbox(1.2, 0.08, 0.5, 0.03), clay(PAL.deep), 0, 1.09, -0.4);
add(B, rbox(0.34, 0.64, 0.04, 0.03), clay(0x6f8fb0), 0, 0.32, -0.19);
add(B, new THREE.SphereGeometry(0.02, 12, 10), clay(PAL.yellow), 0.11, 0.32, -0.16);
for (const sx of [-1, 1]) {add(B, rbox(0.26, 0.3, 0.03, 0.02), clay(PAL.cream), sx * 0.36, 0.62, -0.19); add(B, rbox(0.2, 0.24, 0.02, 0.015), clay(0xcfe6f7, {roughness: 0.4}), sx * 0.36, 0.62, -0.175);}
add(B, rbox(0.4, 0.02, 0.24, 0.008), clay(0xa0704a), 0, 0.03, 0.05);
const PARCEL = grp(B, 0, 0.04, 0.05);
{const P = gift(PARCEL, 0.3, 0.2, 0.22, 0xd9a46a, 1.15); add(P, rbox(0.306, 0.02, 0.06, 0.006), clay(0xe9c79a), 0, 0.201, 0.06);}
const SIGNB = flipSign(B, 0.55, 0.36, 0.66, '14 TAGE', '31. JAN.', 0.088);
// the way back: a curved arrow from the parcel to the upper left
const ARROW = (() => {const curve = new THREE.QuadraticBezierCurve3(V3(-0.08, 0.36, 0.12), V3(-0.42, 0.95, 0.36), V3(-0.7, 0.2, 0.46));
  const n = 64, geo = new THREE.TubeGeometry(curve, n, 0.028, 10, false); const m = add(B, geo, DEEP); m.castShadow = false;
  const tip = add(B, new THREE.ConeGeometry(0.07, 0.15, 16), DEEP); const p = curve.getPoint(1), d = curve.getTangent(1); tip.position.copy(p).addScaledVector(d, 0.04);
  tip.quaternion.setFromUnitVectors(V3(0, 1, 0), d); return {m, tip, idx: geo.index.count};})();

// ------------------------------------------------------------------ C: the toy car that loses a wheel
const C = grp(S, XS[2], 0, ZS); mat(C, 1.85, 1.3, PAL.mint);
gift(C, 0.46, 0.3, 0.36, PAL.pink, 1.6).position.set(-0.36, 0.03, -0.2);
const CAR = grp(C, 0.12, 0.03, 0.22); CAR.scale.setScalar(1.4);
add(CAR, rbox(0.44, 0.12, 0.22, 0.05), clay(PAL.yellow), 0, 0.115, 0);
add(CAR, rbox(0.22, 0.11, 0.19, 0.05), clay(PAL.sky), -0.03, 0.22, 0);
for (const sx of [-1, 1]) add(CAR, rbox(0.035, 0.035, 0.03, 0.012), clay(0xfbf8f1), sx * 0.215, 0.12, -0.06);
const WHEELS = [[-0.14, -0.115], [0.14, -0.115], [-0.14, 0.115], [0.14, 0.115]].map(([x, z]) => {const w = grp(CAR, x, 0.055, z);
  const t = add(w, new THREE.CylinderGeometry(0.055, 0.055, 0.04, 22), clay(0x3e3f5a)); t.rotation.x = PI / 2; const h = add(w, new THREE.CylinderGeometry(0.022, 0.022, 0.044, 14), clay(0xfbf8f1)); h.rotation.x = PI / 2; return w;});
const KID = person(C, -0.66, 0.38, {body: PAL.peach, s: 0.8, ry: 0.85});
const SHIELD = grp(C, 0.52, 0, -0.24);
{add(SHIELD, rbox(0.06, 0.3, 0.06, 0.02), DEEP, 0, 0.15, 0); add(SHIELD, rbox(0.56, 0.3, 0.05, 0.05), clay(0xfbf8f1, {bumpScale: 1}), 0, 0.44, 0);
  const t = text3d(SHIELD, '2 JAHRE', 0.08, 0.04, DEEP); t.position.set(0, 0.44 - 0.03, 0.045);}

// ------------------------------------------------------------------ D: the chest of drawers with the old gift card, the calendar 31.12.
const D = grp(S, XS[3], 0, ZS); mat(D, 1.85, 1.3, PAL.apricot);
add(D, rbox(0.9, 0.5, 0.4, 0.04), clay(PAL.sage), -0.12, 0.25, -0.25);
for (const sx of [-1, 1]) add(D, rbox(0.06, 0.04, 0.06, 0.015), clay(0xa0704a), -0.12 + sx * 0.38, 0.02, -0.1);
add(D, rbox(0.8, 0.17, 0.03, 0.03), clay(0xcde6b8), -0.12, 0.15, -0.04);
add(D, new THREE.SphereGeometry(0.022, 12, 10), clay(PAL.cream), -0.12, 0.15, -0.015);
const DRAWER = grp(D, -0.12, 0.36, -0.04);
{add(DRAWER, rbox(0.8, 0.17, 0.03, 0.03), clay(0xcde6b8), 0, 0, 0); add(DRAWER, new THREE.SphereGeometry(0.022, 12, 10), clay(PAL.cream), 0, 0, 0.025);
  const wm = clay(0xb9d6a2); add(DRAWER, rbox(0.72, 0.015, 0.3, 0.006), wm, 0, -0.065, -0.165); for (const sx of [-1, 1]) add(DRAWER, rbox(0.015, 0.12, 0.3, 0.006), wm, sx * 0.355, -0.01, -0.165);
  add(DRAWER, rbox(0.72, 0.12, 0.015, 0.006), wm, 0, -0.01, -0.31);}
const CARD = grp(D, -0.12, 0.4, 0.1); const CARDI = grp(CARD);
const CARDM = clay(0xfbf3df, {bumpScale: 1}); add(CARDI, rbox(0.5, 0.3, 0.016, 0.02), CARDM, 0, 0, 0);
const CARDT = decal(CARDI, 0.48, 0.28, tex(480, 280, (g, w, h) => {T2(g, 'GUTSCHEIN', 26, 62, '800 54px "Inter Tight"', INK, 'left'); T2(g, '50 €', 26, 150, '800 84px "Inter Tight"', INK, 'left');
  T2(g, 'gekauft 2023', 26, 232, '600 34px Poppins', '#6b6680', 'left');}), 0, 0, 0.0095);
{const rm = redClay(0.16); const r1 = add(CARDI, rbox(0.035, 0.38, 0.02, 0.008), rm, 0.17, 0, 0.004); r1.rotation.z = -0.62;
  const bw = grp(CARDI, 0.2, 0.1, 0.02); for (const sx of [-1, 1]) {const l = add(bw, new THREE.TorusGeometry(0.03, 0.011, 10, 20), rm, sx * 0.03, 0, 0); l.rotation.y = sx * 0.3;} add(bw, new THREE.SphereGeometry(0.016, 12, 10), rm, 0, 0, 0.004);}
const CAL = grp(D, 0.56, 0, 0.26);
{add(CAL, rbox(0.38, 0.36, 0.08, 0.03), clay(0xfbf8f1, {bumpScale: 1}), 0, 0.18, 0); add(CAL, rbox(0.39, 0.09, 0.085, 0.03), DEEP, 0, 0.33, 0);
  for (const sx of [-1, 1]) add(CAL, new THREE.TorusGeometry(0.022, 0.007, 8, 16), clay(PAL.cream), sx * 0.09, 0.385, 0);
  decal(CAL, 0.34, 0.22, tex(340, 220, (g, w, h) => T2(g, '31.12.', w / 2, h / 2 + 6, '800 104px "Inter Tight"', INK)), 0, 0.15, 0.042);}

// ------------------------------------------------------------------ camera
S.updateMatrixWorld(true);
const wx = (G, x, y, z) => G.localToWorld(V3(x, y, z));
const P = (G, arr) => arr.map(p => wx(G, ...p));
const ptsA = P(A, [[-0.9, 0, 0.6], [0.95, 0, 0.6], [-0.85, 1.32, -0.55], [0.95, 1.32, -0.55], [-0.9, 0, -0.55], [0.98, 1.36, 0.62], [0.98, 0.7, 0.62]]);
const ptsR = P(A, [[0.25, 0.3, 0.62], [1.0, 0.3, 0.62], [0.3, 1.42, 0.62], [1.0, 1.42, 0.62], [-0.05, 0.0, 0.42], [-0.56, 1.33, -0.23], [-0.56, 1.07, -0.23]]);
const ptsB = P(B, [[-0.8, 0, 0.55], [0.95, 0, 0.55], [-0.6, 1.13, -0.6], [0.6, 1.13, -0.6], [0.95, 0.5, 0.4]]);
const ptsC = P(C, [[-0.85, 0, 0.55], [0.85, 0, 0.55], [-0.6, 0.4, -0.4], [0.8, 0.6, -0.26], [-0.85, 0.5, 0.3]]);
const ptsD = P(D, [[-0.6, 0, 0.5], [0.8, 0, 0.5], [-0.6, 0.65, -0.45], [0.8, 0.65, -0.45], [-0.4, 0.66, 0.12], [0.2, 0.66, 0.12]]);
const ptsW = [V3(-4.9, -0.36, 1.45), V3(4.9, -0.36, 1.45), V3(-4.9, 0, -1.45), V3(4.9, 0, -1.45), V3(-3.5, 1.35, -0.8), V3(3.5, 0.7, -0.6), V3(0, 0.9, -1.4)];
const FA0 = fit(ptsA, -12, 14), FA = fit(ptsA, -8, 16), FR = fit(ptsR, -8, 14), FB = fit(ptsB, -8, 14), FC = fit(ptsC, -10, 20), FD = fit(ptsD, -26, 18), FW = fit(ptsW, -36, 26, {y0: 560}), FO = fit(ptsW, -36, 24, {y0: 640, y1: 1300});
const CAM = [K(0, FA0, 1.0), K(3.4, FA0, 0.95), K(4.4, FA), K(10.3, FA, 0.97), K(11.7, FR), K(14.8, FR, 0.96), K(16.1, FB), K(25.3, FB, 0.93), K(26.3, FC), K(31.1, FC, 0.93), K(32.1, FD), K(39.3, FD, 0.94),
  K(40.6, FW), K(OUT0, FW, 0.97), K(OUT0 + 1.0, FO), K(END_V + 1, FO)];
const camAt = makeCam(CAM);

// ------------------------------------------------------------------ texts
const wordsN = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBG = [[5, 'Der Laden muss dein Geschenk'], [2, 'nicht zurücknehmen.'], [4, 'Auch nicht mit Kassenbon.'], [6, 'Umtauschen ist im Geschäft kein Recht,'], [2, 'sondern Kulanz.'],
  [5, 'Viele Händler machen es trotzdem,'], [2, 'aber freiwillig.'], [6, 'Verlassen kannst du dich nur darauf,'], [5, 'wenn der Händler es zusagt,'], [5, 'zum Beispiel auf dem Bon.'],
  [4, 'Online ist das anders.'], [6, 'Da hast du 14 Tage Widerrufsrecht,'], [8, 'ab dem Tag, an dem das Paket ankommt.'], [6, 'Bei Amazon kannst du viele Weihnachtskäufe'],
  [5, 'sogar bis Ende Januar zurückgeben.'], [4, 'Ist das Geschenk kaputt,'], [6, 'hast du überall 2 Jahre Gewährleistung,'], [5, 'im Laden genauso wie online.'],
  [5, 'Und schau in deine Schublade:'], [3, 'Gutscheine ohne Ablaufdatum,'], [4, 'die 2023 gekauft wurden,'], [4, 'verfallen am 31. Dezember.'],
  [4, 'Welches Geschenk würdest du'], [3, 'am liebsten umtauschen?'], [5, 'Schreib es in die Kommentare.']];
const SUBS = []; {let i = 0; SUBG.forEach(([n, s]) => {SUBS.push([wordsN[i].start - 0.05, wordsN[i + n - 1].end + 0.25, s]); i += n;}); if (i !== wordsN.length) console.error('subtitle word count', i, wordsN.length);
  for (let k = 0; k < SUBS.length - 1; k++) SUBS[k][1] = Math.min(SUBS[k][1], SUBS[k + 1][0]);}
const NUMS = [[17.15, 21.3, '14 Tage', 'Widerrufsrecht bei Online-Käufen, ab Lieferung'], [21.4, 25.5, '31.01.', 'Rückgabe vieler Weihnachtskäufe bei Amazon'],
  [27.85, 31.3, '2 Jahre', 'Gewährleistung bei Mängeln, im Laden und online'], [37.85, 39.62, '31.12.2026', 'verfallen Gutscheine von 2023 ohne Ablaufdatum']];
const TITLES = [[-1, 4.05, 'Umtausch ist kein Recht'], [4.1, 10.15, 'Im Laden: nur Kulanz'], [10.2, 15.2, 'Sicher nur mit Zusage'], [15.4, 17.1, 'Online: Widerrufsrecht'],
  [25.6, 27.8, 'Geschenk kaputt?'], [31.4, 37.8, 'Alte Gutscheine'], [39.65, OUT0, 'Was würdest du umtauschen?']];
const SRCS = [[-1, 15.2, 'Quelle: Verbraucherzentrale · Modell vereinfacht'], [15.4, 25.5, 'Quelle: § 355 BGB, Amazon (Käufe 1.11.–25.12.2026) · Modell vereinfacht'],
  [25.6, 31.3, 'Quelle: § 438 BGB, Verbraucherzentrale · Modell vereinfacht'], [31.4, 39.62, 'Quelle: Verbraucherzentrale, § 195 BGB · Modell vereinfacht']];
const overlays = makeOverlays({SUBS, NUMS, TITLES, SRCS, OUT0});

// ------------------------------------------------------------------ the frame at voice time v
const shake = (v, a, b, f = 9, amp = 0.32) => v > a && v < b ? Math.sin((v - a) * f) * amp * (1 - seg(v, b - 0.4, b)) : 0;
function setT(v) {
  camAt(v); overlays(v);
  // A: the gift slides to the clerk, comes back on „nicht zurücknehmen“, goes over again on „machen es trotzdem“
  {const go1 = eio(seg(v, 0.15, 0.85)), back1 = back(seg(v, 1.5, 2.15)), go2 = eio(seg(v, 8.0, 8.8));
    GIFT.position.x = lerp(lerp(lerp(0.5, 0.13, go1), 0.5, back1), 0.13, go2); GIFT.rotation.y = 0.15 * Math.sin(PI * seg(v, 1.5, 2.15));
    CLERK.head.rotation.y = shake(v, 1.4, 2.5) + shake(v, 3.25, 3.95, 9, 0.24); CLERK.head.rotation.x = v > 8.0 && v < 9.2 ? -Math.abs(Math.sin((v - 8.0) * 7)) * 0.16 * (1 - seg(v, 8.8, 9.2)) : 0;
    arm(CLERK, 1, 0.1 + 0.9 * sm(seg(v, 0.75, 1.1)) * (1 - sm(seg(v, 1.4, 1.75)))); arm(CLERK, -1, 0.1 + 0.8 * sm(seg(v, 8.6, 9.0)) * (1 - sm(seg(v, 9.6, 10.0))));
    arm(BUYER, -1, 0.1 + 0.7 * sm(seg(v, 0.0, 0.3)) * (1 - sm(seg(v, 0.85, 1.2))) + 0.9 * sm(seg(v, 3.1, 3.45)) * (1 - sm(seg(v, 4.3, 4.7))));
    BUYER.head.rotation.x = v > 2.0 && v < 2.9 ? 0.12 * Math.sin(PI * seg(v, 2.0, 2.9)) : 0;}
  {const p = popIn(v, 4.15, 0.45) * (1 - sm(seg(v, 9.95, 10.35))); SIGNA.G.scale.setScalar(Math.max(1e-3, p)); SIGNA.G.visible = p > 0.002;
    const f = eio(seg(v, 6.35, 6.95)), st = seg(v, 6.95, 7.55); SIGNA.Rr.rotation.x = -f * PI + Math.sin(v * 2.4) * 0.04 * (1 - f) + Math.sin(st * PI * 2) * 0.08 * (1 - st);}
  {const p = popIn(v, 3.15, 0.4) * (1 - sm(seg(v, 14.95, 15.35))); RC.scale.setScalar(Math.max(1e-3, p)); RC.visible = p > 0.002; RCI.position.y = 0.012 * Math.sin(v * 1.9); RCI.rotation.z = 0.03 * Math.sin(v * 1.3);
    const s = sm(seg(v, 12.7, 13.0)); STAMP.material.opacity = s; STAMP.scale.setScalar(1 + 0.35 * (1 - back(seg(v, 12.7, 13.05))) * (s > 0 ? 1 : 0));}
  // B: the sign pops on „vierzehn“, the parcel drops on „Paket“, the sign flips on „Ende Januar“, the arrow draws on „zurückgeben“
  {const p = popIn(v, 17.15, 0.45); SIGNB.G.scale.setScalar(Math.max(1e-3, p)); SIGNB.G.visible = p > 0.002;
    const f = eio(seg(v, 23.85, 24.45)), st = seg(v, 24.45, 25.05); SIGNB.Rr.rotation.x = -f * PI + Math.sin(v * 2.4) * 0.04 * (1 - f) + Math.sin(st * PI * 2) * 0.08 * (1 - st);
    const d = seg(v, 19.95, 20.4), bo = seg(v, 20.4, 20.8); PARCEL.visible = v > 19.9; PARCEL.position.y = 0.04 + (1 - d * d) * 0.75 + Math.sin(PI * bo) * 0.06 * (1 - bo);
    const sq = Math.sin(PI * seg(v, 20.38, 20.55)) * 0.12, gr = Math.max(1e-3, eo(seg(v, 19.9, 20.15))); PARCEL.scale.set(gr * (1 + sq * 0.5), gr * (1 - sq), gr * (1 + sq * 0.5));
    const a = seg(v, 24.6, 25.35); ARROW.m.geometry.setDrawRange(0, Math.floor(a * ARROW.idx / 60) * 60); ARROW.m.visible = a > 0; ARROW.tip.visible = a >= 1; ARROW.tip.scale.setScalar(Math.max(1e-3, popIn(v, 25.3, 0.25)));}
  // C: the front right wheel comes off on „kaputt“ and rolls away, the car sags; the sign „2 JAHRE“ pops on „zwei Jahre“
  {const w = WHEELS[3], off = seg(v, 26.3, 26.75), roll = eo(seg(v, 26.6, 27.6)), fall = sm(seg(v, 27.4, 27.8));
    w.position.set(0.14 + 0.18 * roll, 0.055 - 0.03 * fall, 0.115 + 0.07 * off + 0.12 * roll); w.rotation.z = -roll * 6; w.rotation.x = -fall * PI / 2;
    const sag = sm(seg(v, 26.5, 26.85)); CAR.rotation.x = 0.07 * sag; CAR.rotation.z = -0.05 * sag; CAR.position.y = 0.03 - 0.016 * sag;
    KID.head.rotation.x = 0.25 * sm(seg(v, 26.5, 26.9)); arm(KID, 1, 0.1 + 1.6 * sm(seg(v, 26.6, 27.0)) * (1 - sm(seg(v, 28.2, 28.6))));
    const p = popIn(v, 27.85, 0.45); SHIELD.scale.setScalar(Math.max(1e-3, p)); SHIELD.visible = p > 0.002;}
  // D: the drawer opens on „Schublade“, the gift card rises on „Gutscheine“, the calendar pops on „einunddreißigsten“, the card fades on „Dezember“
  {DRAWER.position.z = -0.04 + 0.32 * eio(seg(v, 32.1, 32.8));
    const r = eo(seg(v, 33.05, 33.75)), p = popIn(v, 33.05, 0.5); CARD.visible = v > 33.0; CARD.scale.setScalar(Math.max(1e-3, p)); CARD.position.y = 0.4 + 0.26 * r;
    const fade = sm(seg(v, 38.4, 39.1)); CARDI.rotation.x = -0.12 - 0.35 * fade + 0.02 * Math.sin(v * 1.7); CARD.position.y -= 0.06 * fade;
    CARDM.color.setHex(0xfbf3df).lerp(new THREE.Color(0xb9b5ae), fade); CARDT.material.opacity = 1 - 0.55 * fade;
    const c = popIn(v, 37.85, 0.45); CAL.scale.setScalar(Math.max(1e-3, c)); CAL.visible = c > 0.002;}
  dimLights(v, OUT0); outro(v, OUT0);}

window.CHECK = () => {const out = []; const box = o => new THREE.Box3().setFromObject(o);
  for (let v = 0; v < END_V; v += 0.1) {setT(v); S.updateMatrixWorld(true);
    const g = box(GIFT), clerk = box(CLERK.G), buyer = box(BUYER.G), sign = box(SIGNA.Rr), card = box(CARD), cal = box(CAL), dr = box(DRAWER), par = box(PARCEL), sb = box(SIGNB.Rr);
    if (g.intersectsBox(clerk)) out.push(['gift-clerk', v.toFixed(1)]); if (g.intersectsBox(buyer)) out.push(['gift-buyer', v.toFixed(1)]);
    if (SIGNA.G.visible && sign.intersectsBox(g)) out.push(['signA-gift', v.toFixed(1)]); if (CARD.visible && CAL.visible && card.intersectsBox(cal)) out.push(['card-cal', v.toFixed(1)]);
    if (CAL.visible && dr.intersectsBox(cal)) out.push(['drawer-cal', v.toFixed(1)]); if (PARCEL.visible && SIGNB.G.visible && par.intersectsBox(sb)) out.push(['parcel-sign', v.toFixed(1)]);}
  return out.slice(0, 20);};
window.setT = setT;
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
const q0 = new URLSearchParams(location.search).get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * FPSQ));
window.ready = true;
