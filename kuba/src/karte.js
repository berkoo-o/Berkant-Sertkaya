// Kartendaten: Weltmaß = Mercator in Tausendstel Radiant um Havanna; 10-m-Karte für die Karibik, 50-m-Karte für die Welt, dazu ein gezeichneter Nachtplan des Hafens
import {feature} from '../../node_modules/topojson-client/src/index.js'; import {mach, zuf, mixc, rgb} from './basis.js';
const RD = Math.PI / 180, Y = b => -Math.log(Math.tan(Math.PI / 4 + b * RD / 2)) * 1000, X0 = -82.36 * RD * 1000, Y0 = Y(23.14);
export const wx = l => l * RD * 1000 - X0, wy = b => Y(b) - Y0;
const lade = async n => {const w = await (await fetch(`../node_modules/world-atlas/countries-${n}.json`)).json(); return feature(w, w.objects.countries).features;};
function pfade(F, box, namen) {
  const P = {alle: new Path2D(), rest: new Path2D()}; for (const k in namen) P[k] = new Path2D();
  for (const f of F) {const k = Object.keys(namen).find(q => namen[q] === f.id) || 'rest', G = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
    for (const poly of G) {const r = poly[0]; let a = 999, b = -999, c = 999, d = -999; for (const [x, y] of r) {a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, y); d = Math.max(d, y);} if (b < box[0] || a > box[2] || d < box[1] || c > box[3] || b - a > 200) continue;
      for (const ring of poly) for (const q of [P[k], P.alle]) {ring.forEach(([x, y], i) => i ? q.lineTo(wx(x), wy(Math.max(-75, Math.min(82, y)))) : q.moveTo(wx(x), wy(Math.max(-75, Math.min(82, y))))); q.closePath();}}}
  return P;}
export const NAH = pfade(await lade('10m'), [-92, 14, -66, 33], {us: '840', cu: '192'}), FERN = pfade(await lade('50m'), [-130, -20, 60, 74], {us: '840', cu: '192', fr: '250', de: '276'});
export const LICHTER = [[-80.2, 25.78, 5], [-80.14, 26.12, 4], [-80.06, 26.7, 3], [-81.8, 24.56, 2.4], [-81.8, 26.15, 2.6], [-81.87, 26.62, 2.8], [-82.46, 27.95, 4.4], [-81.38, 28.54, 4.4], [-81.66, 30.33, 4], [-80.6, 28.1, 2.4], [-82.38, 23.11, 4.6], [-81.58, 23.04, 2.6], [-83.7, 22.42, 2], [-80.45, 22.15, 2.2], [-79.97, 22.4, 2.3], [-78.76, 21.84, 1.9], [-77.92, 21.38, 2.6], [-76.95, 20.89, 2.1], [-76.26, 20.89, 2.3], [-75.83, 20.02, 2.9], [-75.2, 20.14, 2], [-77.35, 25.05, 2.6], [-86.85, 21.16, 2.8], [-82.75, 22.81, 1.4], [-81.2, 23.15, 1.8], [-79.44, 21.93, 1.6],
  [2.35, 48.86, 5], [-.1, 51.5, 5], [13.4, 52.52, 4.4], [11.58, 48.14, 3.6], [6.96, 50.94, 3.8], [10, 53.55, 3.8], [8.68, 50.11, 3.6], [4.84, 45.76, 3.2], [5.37, 43.3, 3.2], [-3.7, 40.42, 4.2], [2.17, 41.39, 3.6], [4.35, 50.85, 3.4], [4.9, 52.37, 3.6], [9.19, 45.46, 3.8], [12.5, 41.9, 3.8], [16.37, 48.2, 3.4], [14.42, 50.09, 3], [21, 52.23, 3.4], [1.44, 43.6, 2.6], [-.58, 44.84, 2.6], [12.57, 55.68, 3]];

// ---------- Hafen von Havanna, vereinfacht: Küste, Bucht, Häuser mit Licht, Kais, Werft, Schiffe ----------
const D = 18000, LA = -82.42, LB = -82.26, BA = 23.195, BB = 23.07, KB = 1 / Math.cos(23.13 * RD); export const HW = Math.round((LB - LA) * D), HH = Math.round((BA - BB) * D * KB);
const px = ([l, b]) => [(l - LA) * D, (BA - b) * D * KB];
const LAND = [[-82.50, 23.128], [-82.415, 23.1345], [-82.402, 23.1415], [-82.386, 23.1462], [-82.371, 23.1418], [-82.3592, 23.1474], [-82.3532, 23.1436], [-82.3482, 23.1386], [-82.3476, 23.1332], [-82.3518, 23.1284], [-82.3552, 23.1226], [-82.3478, 23.1204], [-82.3402, 23.1228], [-82.3335, 23.1162], [-82.3222, 23.1172], [-82.3246, 23.1236], [-82.3162, 23.1272], [-82.3184, 23.1322], [-82.329, 23.1336], [-82.3382, 23.1394], [-82.3466, 23.1446], [-82.3556, 23.1514], [-82.345, 23.1568], [-82.325, 23.1606], [-82.300, 23.1668], [-82.24, 23.179], [-82.24, 23.0], [-82.50, 23.0]].map(px);
const weich = P => {const q = new Path2D(), n = P.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; q.moveTo(...m(P[n - 1], P[0])); P.forEach((p, i) => q.quadraticCurveTo(...p, ...m(p, P[(i + 1) % n]))); q.closePath(); return q;};
export const HAFEN = (() => {
  const c = mach(HW, HH), land = weich(LAND); let q = c.createLinearGradient(0, 0, 0, HH); q.addColorStop(0, '#12304a'); q.addColorStop(1, '#0d2438'); c.fillStyle = q; c.fillRect(0, 0, HW, HH);
  for (let i = 0; i < 2600; i++) {const x = zuf(i, 1) * HW, y = zuf(i, 2) * HH; c.fillStyle = `rgba(150,195,225,${.03 + .07 * zuf(i, 3)})`; c.fillRect(x, y, 14 + 34 * zuf(i, 4), 1.6);}
  for (const [w, a] of [[90, .10], [50, .13], [22, .2]]) {c.strokeStyle = `rgba(74,142,168,${a})`; c.lineWidth = w; c.lineJoin = 'round'; c.stroke(land);}
  c.fillStyle = '#2b3646'; c.fill(land); c.save(); c.clip(land);
  for (let k = 0; k < 2; k++) {const w = k ? .52 : -.24, cx = k ? HW * .80 : HW * .3; c.save(); c.translate(cx, HH * .55); c.rotate(w); // Häuserblöcke, westlich und östlich der Bucht verschieden gedreht
    for (let i = -48; i < 48; i++) for (let j = -48; j < 48; j++) {const x = i * 37, y = j * 30, X = cx + x * Math.cos(w) - y * Math.sin(w), z = zuf(i * 97 + j, 5 + k); if ((X > HW * .585) !== !!k || z > (k ? .62 : .95)) continue; const h = zuf(i * 31 + j * 7, 9);
      c.fillStyle = 'rgba(8,13,22,.55)'; c.fillRect(x + 4, y + 5, 29, 22); c.fillStyle = rgb(mixc([58, 70, 88], [104, 116, 132], h)); c.fillRect(x, y, 29, 22); c.fillStyle = 'rgba(255,255,255,.07)'; c.fillRect(x, y, 29, 3);
      if (h > .3) {const n = h > .8 ? 3 : h > .55 ? 2 : 1; for (let e = 0; e < n; e++) {c.fillStyle = `rgba(255,${198 + 24 * zuf(i + e, 13)},${118 + 40 * zuf(j + e, 14)},${.6 + .4 * zuf(i + j * 53 + e, 11)})`; c.fillRect(x + 4 + 8 * e, y + 7 + 8 * zuf(i * 5 + j + e, 12), 5, 5);}}} c.restore();}
  c.strokeStyle = 'rgba(255,196,120,.62)'; c.shadowColor = 'rgba(255,176,90,.9)'; c.shadowBlur = 16; c.lineWidth = 6; for (const P of [[[-82.42, 23.128], [-82.39, 23.139], [-82.371, 23.136], [-82.356, 23.137], [-82.357, 23.12], [-82.36, 23.07]], [[-82.315, 23.07], [-82.306, 23.12], [-82.309, 23.142], [-82.30, 23.158]], [[-82.42, 23.11], [-82.357, 23.116], [-82.31, 23.112], [-82.26, 23.12]]]) {c.stroke(weichLinie(P.map(px)));}
  c.restore(); c.strokeStyle = 'rgba(226,218,196,.75)'; c.lineWidth = 4; c.stroke(land);
  const kasten = (l, b, w, h, r, f, dach) => {const [x, y] = px([l, b]); c.save(); c.translate(x, y); c.rotate(r); c.fillStyle = 'rgba(4,8,14,.5)'; c.fillRect(-w / 2 + 9, -h / 2 + 11, w, h); c.fillStyle = f; c.fillRect(-w / 2, -h / 2, w, h); if (dach) {c.fillStyle = 'rgba(255,255,255,.12)'; c.fillRect(-w / 2, -h / 2, w, h / 2); c.strokeStyle = 'rgba(10,16,26,.35)'; c.lineWidth = 2; for (let x = -w / 2 + 16; x < w / 2; x += 16) {c.beginPath(); c.moveTo(x, -h / 2); c.lineTo(x, h / 2); c.stroke();}} c.restore();};
  kasten(-82.3222, 23.1368, 470, 260, .10, '#4a5464'); // Werftgelände
  kasten(-82.3262, 23.1378, 150, 62, .10, '#9aa3ad', 1); kasten(-82.3170, 23.1384, 170, 70, .10, '#8b95a2', 1); kasten(-82.3212, 23.1352, 120, 54, .10, '#a7adb3', 1); kasten(-82.3168, 23.1348, 96, 60, .10, '#7f8997', 1);
  for (const [l, b, r] of [[-82.3265, 23.1318, .1], [-82.3228, 23.1312, .1], [-82.3196, 23.1306, .1]]) kasten(l, b, 26, 118, r, '#8d8676'); // Piers
  for (const [l, b, r] of [[-82.3485, 23.1362, 1.45], [-82.3492, 23.1318, 1.9]]) kasten(l, b, 26, 96, r, '#8d8676');
  const schiff = (l, b, w, h, r, f) => {const [x, y] = px([l, b]); c.save(); c.translate(x, y); c.rotate(r); c.fillStyle = 'rgba(4,10,18,.45)'; c.beginPath(); c.ellipse(6, 8, w * .62, h * .54, 0, 0, 7); c.fill(); c.fillStyle = f; c.beginPath(); c.moveTo(-w / 2, h / 2); c.lineTo(-w / 2, -h * .26); c.quadraticCurveTo(-w / 2, -h * .44, 0, -h / 2); c.quadraticCurveTo(w / 2, -h * .44, w / 2, -h * .26); c.lineTo(w / 2, h / 2); c.closePath(); c.fill(); c.fillStyle = 'rgba(20,28,40,.55)'; c.fillRect(-w * .28, -h * .1, w * .56, h * .22); c.fillStyle = '#ffd596'; c.fillRect(-3, h * .2, 6, 6); c.restore();};
  schiff(-82.3246, 23.1314, 26, 118, .1, '#8fa0b2'); schiff(-82.3211, 23.1307, 24, 104, .1, '#a4b2c0'); schiff(-82.3345, 23.1265, 30, 150, 1.05, '#b7a98f'); schiff(-82.3405, 23.1302, 22, 92, .5, '#8fa0b2'); schiff(-82.3505, 23.1428, 20, 84, -.72, '#c9c2b2'); schiff(-82.3300, 23.1212, 24, 110, 1.4, '#a4b2c0');
  c.globalCompositeOperation = 'destination-in'; q = c.createRadialGradient(HW * .54, HH * .5, HH * .34, HW * .54, HH * .5, HH * .62); q.addColorStop(0, '#000'); q.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = q; c.fillRect(0, 0, HW, HH); return c.canvas;
})();
function weichLinie(P) {const q = new Path2D(); q.moveTo(...P[0]); for (let i = 1; i < P.length - 1; i++) q.quadraticCurveTo(...P[i], (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2); q.lineTo(...P.at(-1)); return q;}
export const HX = wx(LA), HY = wy(BA), HS = (wx(LB) - wx(LA)) / HW;
export const WERFT = [-82.3215, 23.1366];
