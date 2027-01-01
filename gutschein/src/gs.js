// „Dein Gutschein läuft ab“ im Knete-Look (Kurzvideo, etwa 30 s, Drehbuch vom 04.12.2026).
// Eine Knetplatte mit drei Stationen in einer Reihe: A das Geschenk unter dem Baum mit dem Gutschein, B der Zeitstrahl mit den Kalenderblöcken 2026 bis 2029
// (die rote Fristlinie ist der rote Faden, sie beginnt erst am Jahresende 2026 und endet am 31.12.2029; dahinter bekommt ein alter Gutschein den Stempel „verjährt“),
// C das Podest mit der Klapptafel „1 Jahr gültig“ → „zu kurz“ und dem Richterhammer. Am Ende zeigt die Kamera die ganze Platte.
// Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
import {THREE, RED, PI, clamp, lerp, seg, sm, eo, eio, popIn, V3, R, renderer, scene, cam, lightRig, tex, add, grp, rbox, clay, redClay, PAL, T2,
  decal, plinth, person, arm, fit, K, makeCam, makeOverlays, subsFromWords, outro, dimLights} from '../../kit/knete_kit.js';

const VO = 0.15, OUT0 = 26.6, END_V = 30.3;
const WORDS = (await (await fetch('voice/words.json')).json()).words;
const S = new THREE.Group(); scene.add(S);
const XA = -3.0, XB = 0, XC = 3.5, ZS = -0.15;
plinth(S, 9.6, 2.7, [[-1, -1], [1, -1], [-1, 1], [1, 1]]);
lightRig(0, 0, 5.6);
const MT = 0.03;   // top of the coloured mats
const mat = (par, w, d, c, x = 0) => add(par, rbox(w, MT, d, 0.012), clay(c, {bumpScale: 2.6}), x, MT / 2, 0);
const snow = clay(0xf7f9ff, {bumpScale: 1.2, roughness: 0.8});
for (const [x, z, r] of [[-4.2, 0.95, 0.12], [-1.85, 1.0, 0.1], [2.35, 1.0, 0.11], [4.35, 0.2, 0.09], [-4.3, -0.6, 0.1], [0.3, -1.05, 0.1]]) {const b = add(S, new THREE.SphereGeometry(r, 18, 12), snow, x, 0, z); b.scale.y = 0.45;}

// the voucher card (same picture for the gift and for the old one at the end of the timeline)
const VT = tex(840, 540, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.beginPath(); g.roundRect(0, 0, w, h, 46); g.fill();
  g.strokeStyle = '#c4a8f0'; g.lineWidth = 14; g.setLineDash([26, 18]); g.beginPath(); g.roundRect(30, 30, w - 60, h - 60, 30); g.stroke(); g.setLineDash([]);
  T2(g, 'GUTSCHEIN', w / 2, 140, '800 92px "Inter Tight"', '#5b4a9a'); T2(g, '50 €', w / 2, 290, '800 170px "Inter Tight"', '#2b2b38'); T2(g, 'Weihnachten 2026', w / 2, 430, '600 48px Poppins', '#8d867c');});
function voucher(par) {const G = grp(par); add(G, rbox(0.42, 0.27, 0.012, 0.012), clay(0xfbf8f1, {bumpScale: 1}), 0, 0, 0);
  decal(G, 0.41, 0.264, VT, 0, 0, 0.0065, {bump: 0.2}); return G;}

// ------------------------------------------------------------------ A: the gift under the snowy fir, the voucher leans against it
const A = grp(S, XA, 0, ZS); mat(A, 1.8, 1.3, PAL.pink);
{const T = grp(A, -0.45, MT, -0.3); add(T, new THREE.CylinderGeometry(0.06, 0.07, 0.16, 12), clay(0xa0704a), 0, 0.08, 0);
  [[0.46, 0.5, 0.4], [0.36, 0.44, 0.74], [0.25, 0.38, 1.02]].forEach(([r, h, y], i) => {add(T, new THREE.ConeGeometry(r, h, 28), clay(PAL.tree[i % 3]), 0, y, 0); add(T, new THREE.ConeGeometry(r * 0.42, h * 0.42, 28), snow, 0, y + h * 0.29 + 0.004, 0);});
  add(T, new THREE.IcosahedronGeometry(0.075, 1), clay(PAL.yellow, {emissive: PAL.yellow, emissiveIntensity: 0.3}), 0, 1.25, 0);
  for (let i = 0; i < 22; i++) {const u = i / 21, y = 0.24 + u * 0.9, r = 0.47 - u * 0.37, a = u * PI * 6.5 + 0.6, c = [0xfff1c4, 0xffd27a, 0xbfe3ff][i % 3];
    add(T, new THREE.SphereGeometry(0.022, 10, 8), new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: 0.8}), Math.sin(a) * r, y, Math.cos(a) * r).castShadow = false;}}
const GIFT = grp(A, 0.2, MT, 0.12); {const GB = 0.5, GH = 0.36; add(GIFT, rbox(GB, GH, GB, 0.03), clay(PAL.sky), 0, GH / 2, 0);
  const rib = clay(PAL.lilac); add(GIFT, rbox(0.08, GH + 0.01, GB + 0.02, 0.01), rib, 0, GH / 2, 0); add(GIFT, rbox(GB + 0.02, GH + 0.01, 0.08, 0.01), rib, 0, GH / 2, 0);
  for (const s of [-1, 1]) {const b = add(GIFT, new THREE.TorusGeometry(0.07, 0.025, 10, 24), rib, s * 0.07, GH + 0.05, 0); b.rotation.set(0, s * 0.5, s * 0.5);}
  add(GIFT, new THREE.SphereGeometry(0.04, 14, 10), rib, 0, GH + 0.03, 0);}
// leans on the front of the gift: bottom edge on the mat, top edge just in front of the ribbon (z 0.275)
const VA = voucher(A); VA.position.set(0.2, MT + 0.135, 0.44); VA.rotation.x = -0.2;
const P1 = person(A, 0.72, 0.32, {body: PAL.yellow, ry: -1.1, s: 1.05});

// ------------------------------------------------------------------ B: the timeline with four calendar blocks, the red deadline line on the ruler
const B = grp(S, XB, 0, ZS); mat(B, 3.75, 1.3, PAL.mint, 0.275);
const YEARS = [2026, 2027, 2028, 2029], YC = ['#f6b38f', '#9cc8f2', '#c4a8f0', '#f7dd7c'], BX = [-1.05, -0.35, 0.35, 1.05];
const CAL = YEARS.map((y, i) => {const G = grp(B, BX[i], MT, -0.25); add(G, rbox(0.56, 0.62, 0.3, 0.04), clay(0xfbf8f1, {bumpScale: 1.4}), 0, 0.31, 0);
  add(G, rbox(0.58, 0.16, 0.32, 0.04), clay(new THREE.Color(YC[i]).getHex()), 0, 0.58, 0);
  decal(G, 0.54, 0.14, tex(540, 140, (g, w, h) => T2(g, String(y), w / 2, h / 2 + 4, '800 112px "Inter Tight"', '#2b2b38')), 0, 0.58, 0.162, {bump: 0.2});
  decal(G, 0.5, 0.4, tex(500, 400, (g, w, h) => {for (let m = 0; m < 12; m++) {const c = m % 4, r = Math.floor(m / 4), x = 20 + c * 120, yy = 20 + r * 125;
    g.fillStyle = i === 0 && m === 11 ? '#9cc8f2' : '#efe8da'; g.beginPath(); g.roundRect(x, yy, 100, 105, 16); g.fill();
    T2(g, ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D'][m], x + 50, yy + 55, '800 52px "Inter Tight"', i === 0 && m === 11 ? '#ffffff' : '#a39b8e');}}), 0, 0.25, 0.152, {bump: 0.2});
  return G;});
// the ruler in front of the blocks, a small post at every turn of the year
const RZ = 0.3, RX0 = -1.4, RX1 = 1.4, RY = MT + 0.02;
add(B, rbox(RX1 - RX0 + 0.06, 0.02, 0.14, 0.008), clay(0xfbf8f1, {bumpScale: 1.4}), 0, MT + 0.01, RZ);
for (let k = 0; k <= 4; k++) add(B, rbox(0.022, 0.05, 0.16, 0.008), clay(PAL.deep), RX0 + k * 0.7, MT + 0.025, RZ);
// the red line from the end of 2026 to the end of 2029 (drawn along), a red pin where it starts
const LINE = add(B, new THREE.TubeGeometry(new THREE.LineCurve3(V3(-0.7, RY + 0.035, RZ + 0.035), V3(RX1, RY + 0.035, RZ + 0.035)), 120, 0.022, 12), redClay(0.2));
const LINEN = LINE.geometry.index.count;
const PIN = grp(B, -0.7, RY, RZ + 0.035); add(PIN, new THREE.CylinderGeometry(0.008, 0.008, 0.16, 8), clay(PAL.deep), 0, 0.08, 0); add(PIN, new THREE.SphereGeometry(0.045, 18, 12), redClay(0.2), 0, 0.17, 0);
// Christmas 2026: a tiny gift on the mat in front of the ruler, just before the turn of the year
const GPIN = grp(B, -0.78, MT, 0.5); add(GPIN, rbox(0.1, 0.08, 0.1, 0.012), clay(PAL.sky), 0, 0.04, 0); add(GPIN, rbox(0.02, 0.085, 0.104, 0.004), clay(PAL.lilac), 0, 0.04, 0);
add(GPIN, rbox(0.104, 0.085, 0.02, 0.004), clay(PAL.lilac), 0, 0.04, 0);
// the end: a post with the calendar sheet „31. Dez. 2029“ (red header, end of the red thread)
const ENDS = grp(B, 1.5, MT, RZ); add(ENDS, new THREE.CylinderGeometry(0.014, 0.016, 0.42, 10), clay(PAL.deep), 0, 0.21, 0);
{const sh = grp(ENDS, 0, 0.58, 0.02); add(sh, rbox(0.3, 0.34, 0.03, 0.02), clay(0xfbf8f1, {bumpScale: 1}), 0, 0, 0); add(sh, rbox(0.31, 0.09, 0.034, 0.02), redClay(0.15), 0, 0.13, 0);
  decal(sh, 0.28, 0.08, tex(280, 80, (g, w, h) => T2(g, 'Dez. 2029', w / 2, h / 2 + 3, '800 46px "Inter Tight"', '#ffffff')), 0, 0.13, 0.018, {bump: 0.1});
  decal(sh, 0.28, 0.22, tex(280, 220, (g, w, h) => T2(g, '31', w / 2, h / 2 + 8, '800 170px "Inter Tight"', '#2b2b38')), 0, -0.04, 0.016, {bump: 0.1});}
// behind the end: the old voucher lies on the mat and gets the stamp „verjährt“
const VB = grp(B, 1.86, MT + 0.006, 0.12, -0.15); {const v = voucher(VB); v.rotation.x = -PI / 2;}
const STAMPMARK = decal(VB, 0.38, 0.127, tex(600, 200, (g, w, h) => {g.save(); g.translate(w / 2, h / 2); g.rotate(-0.12); g.fillStyle = 'rgba(251,248,241,0.94)'; g.beginPath(); g.roundRect(-280, -88, 560, 176, 26); g.fill(); g.strokeStyle = '#E01E2B'; g.lineWidth = 12; g.beginPath(); g.roundRect(-270, -78, 540, 156, 22); g.stroke();
  T2(g, 'VERJÄHRT', 0, 6, '800 104px "Inter Tight"', '#E01E2B'); g.restore();}), 0, 0.009, 0, {bump: 0.1});
STAMPMARK.rotation.x = -PI / 2;
const STAMP = grp(B, 1.86, 0, 0.12, -0.15); {add(STAMP, rbox(0.32, 0.03, 0.14, 0.01), clay(0x8f2a36), 0, 0.015, 0); add(STAMP, rbox(0.34, 0.07, 0.16, 0.025), clay(PAL.deep), 0, 0.065, 0);
  add(STAMP, new THREE.CylinderGeometry(0.03, 0.04, 0.16, 14), clay(0xc49a64), 0, 0.18, 0); add(STAMP, new THREE.SphereGeometry(0.065, 18, 12), clay(0xc49a64), 0, 0.29, 0);}

// ------------------------------------------------------------------ C: the podium with the flip board „1 Jahr gültig“ → „zu kurz“ and the gavel
const C = grp(S, XC, 0, ZS); mat(C, 1.7, 1.3, PAL.yellow);
const PODH = 0.3; add(C, new THREE.CylinderGeometry(0.4, 0.42, PODH, 40), clay(PAL.lilac), -0.25, MT + PODH / 2, -0.05);
const SIGN = grp(C, -0.25, MT + PODH, -0.05); add(SIGN, rbox(0.8, 0.05, 0.22, 0.025), clay(PAL.cream), 0, 0.025, 0);
for (const sx of [-1, 1]) {add(SIGN, rbox(0.045, 0.3, 0.05, 0.018), clay(PAL.deep), sx * 0.37, 0.05 + 0.15, 0); add(SIGN, new THREE.SphereGeometry(0.03, 16, 10), clay(PAL.deep), sx * 0.37, 0.35, 0);}
const SIGNR = grp(SIGN, 0, 0.32, 0);   // axle height: the board (half height 0.19) clears the base (top 0.05)
add(SIGNR, rbox(0.66, 0.38, 0.035, 0.02), clay(0xfbf8f1, {bumpScale: 1}), 0, 0, 0);
decal(SIGNR, 0.62, 0.34, tex(620, 340, (g, w, h) => {T2(g, 'Gutschein', w / 2, 90, '600 58px Poppins', '#8d867c'); T2(g, '1 Jahr gültig', w / 2, 210, '800 92px "Inter Tight"', '#2b2b38');}), 0, 0, 0.0185, {bump: 0.2});
{const bk = decal(SIGNR, 0.62, 0.34, tex(620, 340, (g, w, h) => {T2(g, 'Gericht:', w / 2, 90, '600 58px Poppins', '#8d867c'); T2(g, 'zu kurz', w / 2, 210, '800 118px "Inter Tight"', '#5b4a9a');}), 0, 0, -0.0185, {bump: 0.2});
  bk.rotation.x = PI;}   // upside down on the back: after the board tips over (top away from the camera) it reads right
const BLOCK = add(C, new THREE.CylinderGeometry(0.13, 0.14, 0.06, 32), clay(0x8f5a36), 0.42, MT + 0.03, 0.2);
const GY = MT + 0.06 + 0.085, GL = 0.4;
add(C, new THREE.CylinderGeometry(0.022, 0.028, GY - MT - 0.02, 10), clay(PAL.deep), 0.42 + GL, MT + (GY - MT - 0.02) / 2, 0.2);
const GAV = grp(C, 0.42 + GL, GY, 0.2); {const m = clay(0x8f5a36); add(GAV, new THREE.CylinderGeometry(0.055, 0.055, 0.17, 24), m, -GL, 0, 0);
  for (const s of [-1, 1]) add(GAV, new THREE.CylinderGeometry(0.06, 0.06, 0.02, 24), clay(0xc49a64), -GL, s * 0.06, 0);
  add(GAV, new THREE.CylinderGeometry(0.016, 0.018, GL - 0.05, 10).rotateZ(PI / 2), m, -GL / 2 + 0.005, 0, 0); add(GAV, new THREE.SphereGeometry(0.026, 12, 10), m, 0, 0, 0);}

// ------------------------------------------------------------------ camera
S.updateMatrixWorld(true);
const wx = (G, x, y, z) => G.localToWorld(V3(x, y, z));
const ptsA = [[-0.85, 0, -0.6], [0.95, 0, -0.6], [-0.85, 1.32, -0.3], [0.95, 0.5, -0.6], [-0.85, 0, 0.62], [0.95, 0, 0.62]].map(p => wx(A, ...p));
const ptsA0 = [[-0.5, 0, 0.5], [0.95, 0, 0.5], [-0.5, 1.0, -0.3], [0.95, 0.4, -0.3], [-0.5, 0, -0.1]].map(p => wx(A, ...p));
const ptsB = [[-1.45, 0, 0.6], [1.7, 0, 0.6], [-1.45, 0.8, -0.4], [1.7, 0.8, 0.3], [1.7, 0, -0.4]].map(p => wx(B, ...p));
const ptsB2 = [[0.75, 0, 0.45], [2.1, 0, 0.45], [0.75, 0.66, -0.4], [2.1, 0.3, -0.2], [0.75, 0, -0.4]].map(p => wx(B, ...p));
const ptsC = [[-0.8, 0, 0.55], [0.95, 0, 0.55], [-0.8, 0.95, -0.3], [0.95, 0.4, -0.3]].map(p => wx(C, ...p));
const ptsW = [V3(-4.8, -0.36, 1.35), V3(4.8, -0.36, 1.35), V3(-4.8, 0, -1.35), V3(4.8, 0, -1.35), V3(-3.4, 1.4, -0.45), V3(0, 0.8, -0.4)];
const FA0 = fit(ptsA, -6, 16), FA = fit(ptsA, -12, 14), FB = fit(ptsB, -6, 30), FB2 = fit(ptsB2, -10, 34), FC = fit(ptsC, -12, 13), FW = fit(ptsW, -24, 38, {y0: 560}), FO = fit(ptsW, -24, 36, {y0: 640, y1: 1300});
const CAM = [K(0, FA0, 1.0), K(2.9, FA0, 0.93), K(4.0, FB), K(15.2, FB, 0.93), K(16.3, FC), K(21.0, FC, 0.93), K(22.0, FB2), K(23.5, FB2, 0.96), K(24.6, FW), K(OUT0, FW, 0.97), K(OUT0 + 1.0, FO), K(END_V + 1, FO)];
const camAt = makeCam(CAM);

// ------------------------------------------------------------------ texts
const SUBS = subsFromWords(WORDS, ['Dieser Gutschein läuft ab, und du merkst es nicht.', 'Ein Gutschein ohne Datum gilt drei Jahre.', 'Die Frist startet aber erst am Ende des Jahres.',
  'Bekommst du ihn an Weihnachten 2026,', 'gilt er bis zum 31. Dezember 2029.', 'Und steht nur ein Jahr drauf?', 'Gerichte haben so kurze Fristen schon gekippt,', 'zum Beispiel bei Amazon.',
  'Nach drei Jahren kann der Laden aber ablehnen.', 'Wie viele vergessene Gutscheine liegen bei dir?']);
const NUMS = [[3.45, 8.6, '3 Jahre', 'gilt ein Gutschein ohne Ablaufdatum'], [12.3, 15.3, '31.12.2029', 'letzter Tag für einen Gutschein von Weihnachten 2026'],
  [17.45, 21.15, '1 Jahr', 'zu kurz, urteilte das OLG München 2008 über Amazon-Gutscheine'], [21.3, 23.65, 'nach 3 Jahren', 'muss der Laden nicht mehr einlösen, alles andere ist Kulanz']];
const TITLES = [[-1, 3.25, 'Dein Gutschein läuft ab'], [23.75, OUT0, 'Wie viele Gutscheine liegen bei dir?']];
const SRCS = [[-1, 17.4, 'Quelle: §§ 195, 199 BGB, Verbraucherzentrale · Modell vereinfacht'], [17.4, 21.2, 'Quelle: OLG München, Urteil vom 17.01.2008, Az. 29 U 3193/07'],
  [21.2, OUT0, 'Quelle: Verbraucherzentrale, LG Oldenburg 16 S 702/12 · Modell vereinfacht']];
const overlays = makeOverlays({SUBS, NUMS, TITLES, SRCS, OUT0});

// ------------------------------------------------------------------ the frame at voice time v
const pop = (o, v, a, d = 0.35) => {const p = popIn(v, a, d); o.scale.setScalar(Math.max(1e-3, p)); o.visible = p > 0.01;};
function setT(v) {
  camAt(v); overlays(v);
  // A: the figure looks at the gift and points at the voucher on „läuft ab“
  arm(P1, 1, 0.1 + 1.1 * sm(seg(v, 1.0, 1.4)) * (1 - sm(seg(v, 2.8, 3.2)))); P1.head.rotation.x = 0.12;
  // B: the years 2027–2029 pop up on „drei Jahre“, the red pin on „Ende des Jahres“, the little gift on „Weihnachten“
  CAL.forEach((G, i) => {if (i) pop(G, v, 4.55 + (i - 1) * 0.28, 0.4);});
  pop(PIN, v, 7.45, 0.4); pop(GPIN, v, 9.45, 0.35);
  {const u = eio(seg(v, 11.5, 13.3)); LINE.geometry.setDrawRange(0, Math.floor(u * LINEN / 72) * 72); LINE.visible = u > 0.01;}
  pop(ENDS, v, 12.3, 0.45); ENDS.rotation.z = Math.sin((v - 12.3) * 7) * 0.08 * Math.exp(-Math.max(0, v - 12.3) * 2.2) * (v > 12.3 ? 1 : 0);
  // C: the gavel rises on „Gerichte“, strikes on „gekippt“, the board tips over to „zu kurz“
  {const up = sm(seg(v, 17.6, 18.5)) * (1 - eio(seg(v, 18.95, 19.2))) + 0.25 * sm(seg(v, 19.25, 19.5)) * (1 - sm(seg(v, 19.55, 19.85)));
    GAV.rotation.z = -0.75 * up;
    const f = eio(seg(v, 19.25, 19.85)), st = seg(v, 19.85, 20.4); SIGNR.rotation.x = -f * PI + Math.sin(st * PI * 2) * 0.07 * (1 - st);}
  // B again: the old voucher appears behind the end, the stamp comes down, leaves „verjährt“ and goes up again
  pop(VB, v, 21.35, 0.35);
  {const dn = eio(seg(v, 21.75, 22.2)), upS = eio(seg(v, 22.55, 23.2)); const y = MT + 0.012 + (1 - dn) * 1.6 + upS * 1.6;
    STAMP.position.y = y; STAMP.visible = v > 21.6 && v < 23.3;}
  STAMPMARK.visible = v >= 22.2; STAMPMARK.material.opacity = sm(seg(v, 22.2, 22.4));
  dimLights(v, OUT0); outro(v, OUT0);}

// collision check: the stamp never sinks into the voucher, the gavel head never goes below the sound block, the board clears its base
window.CHECK = () => {const out = []; const hb = new THREE.Box3(), bb = new THREE.Box3();
  for (let v = 0; v < END_V; v += 0.05) {setT(v); S.updateMatrixWorld(true);
    if (STAMP.position.y < MT + 0.011) out.push(['stamp', v.toFixed(2)]);
    const head = GAV.children[0]; hb.setFromObject(head); bb.setFromObject(BLOCK); if (hb.min.y < bb.max.y - 0.002) out.push(['gavel', v.toFixed(2), (hb.min.y - bb.max.y).toFixed(3)]);
    const board = SIGNR.children[0]; hb.setFromObject(board); if (hb.min.y < SIGN.localToWorld(V3(0, 0.05, 0)).y) out.push(['board', v.toFixed(2)]);}
  return out.slice(0, 20);};
window.setT = setT;
window.TOTAL = Math.round((END_V + VO) * 30);
window.renderFrame = f => {setT(f / 30 - VO); renderer.render(scene, cam);};
const q0 = new URLSearchParams(location.search).get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * 30));
window.ready = true;
