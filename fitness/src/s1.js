// Stil 1 „Knete-Studio“: links das leere Fitnessstudio (Laufbänder, Hanteln, Spiegel, Spinnweben), rechts das Wohnzimmer mit der Figur auf dem Sofa,
// dazwischen der Münzturm aus 24 Monatsbeiträgen. Roter Faden: die rote Mitgliedskarte auf dem Couchtisch.
import {THREE, PI, V3, R, scene, renderer, cam, lightRig, tex, add, grp, rbox, clay, redClay, PAL, T2, fitText, decal, plinth, person, arm, tree, fit, K, makeCam, boxPts, mkCoin, CH} from '../../kit/knete_kit.js';
import {overlay} from './ov.js';
await overlay('');
const q = new URLSearchParams(location.search);
const P = grp(scene);
plinth(P, 4.2, 2.7);
const ink = '#2b2b38';

// ------------------------------------------------------------------ Studio (links)
const GX = -1.0;
add(P, rbox(2.05, 0.03, 2.05, 0.02), clay(0x9aa6c8, {bumpScale: 1.2}), GX, 0.015, -0.2);              // Gummiboden
add(P, rbox(2.15, 1.05, 0.12, 0.04), clay(0xbfe6d6), GX, 0.525, -1.24);                               // Rückwand
add(P, rbox(0.12, 1.05, 2.1, 0.04), clay(0xbfe6d6), -2.03, 0.525, -0.25);                             // Seitenwand
add(P, rbox(2.15, 0.08, 0.14, 0.03), clay(0x8fcfb6), GX, 0.04, -1.23);                                // Sockelleiste
// Spiegel und Schriftzug an der Rückwand
const mirT = tex(512, 256, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#dff1fb'); gr.addColorStop(1, '#b9d9ef'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(255,255,255,0.55)'; for (const x of [70, 120, 330]) {g.beginPath(); g.moveTo(x, h); g.lineTo(x + 60, h); g.lineTo(x + 160, 0); g.lineTo(x + 100, 0); g.fill();}});
add(P, rbox(1.36, 0.5, 0.03, 0.02), clay(0xf6f4f8), GX - 0.18, 0.5, -1.17);
decal(P, 1.3, 0.44, mirT, GX - 0.18, 0.5, -1.152, {rough: 0.3, bump: 0.1});
const signT = tex(1024, 160, (g, w, h) => {T2(g, 'FITNESS', w / 2, h / 2 + 6, fitText(g, 'FITNESS', w * 0.95, 800, 150), '#3e3f5a');});
decal(P, 1.1, 0.17, signT, GX - 0.18, 0.88, -1.175);
// Abreißkalender an der Rückwand (zeigt Januar)
const calT = tex(256, 320, (g, w, h) => {g.fillStyle = '#f6f4f8'; g.fillRect(0, 0, w, h); g.fillStyle = '#5b8ef0'; g.fillRect(0, 0, w, 90);
  T2(g, '2027', w / 2, 48, '800 54px "Inter Tight"', '#fff'); T2(g, 'JANUAR', w / 2, 170, fitText(g, 'JANUAR', w * 0.86, 800, 64), ink); T2(g, 'Neues Jahr, neues Ich', w / 2, 250, '500 21px Poppins', '#6a6a80');});
add(P, rbox(0.3, 0.37, 0.03, 0.02), clay(0xf6f4f8), 0.0, 0.76, -1.17);
decal(P, 0.27, 0.34, calT, 0.0, 0.76, -1.152);

// Laufband (Läufer schaut zum Spiegel, also nach -z)
const webT = tex(256, 256, (g, w, h) => {g.strokeStyle = 'rgba(70,72,96,0.75)'; g.lineWidth = 3; const cx = 8, cy = 8;
  for (let i = 0; i < 7; i++) {const a = i / 6 * PI / 2; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a) * 250, cy + Math.sin(a) * 250); g.stroke();}
  for (let r = 40; r < 250; r += 36) {g.beginPath(); for (let i = 0; i <= 6; i++) {const a = i / 6 * PI / 2, rr = r * (0.92 + 0.08 * Math.sin(i * 2.1)); const x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr; i ? g.quadraticCurveTo(cx + Math.cos(a - PI / 24) * rr * 0.9, cy + Math.sin(a - PI / 24) * rr * 0.9, x, y) : g.moveTo(x, y);} g.stroke();}});
const scrT = tex(256, 128, (g, w, h) => {g.fillStyle = '#2e3352'; g.fillRect(0, 0, w, h); T2(g, '0,0 km', w / 2, h / 2, '800 54px "Inter Tight"', '#9fe0c6');});
function treadmill(x, z, web) {
  const G = grp(P, x, 0.03, z);
  add(G, rbox(0.32, 0.08, 0.7, 0.035), clay(PAL.sky), 0, 0.04, 0);
  add(G, rbox(0.23, 0.014, 0.6, 0.006), clay(0x3e3f5a, {bumpScale: 0.6}), 0, 0.083, 0.03);
  for (const sx of [-1, 1]) {const p = add(G, new THREE.CylinderGeometry(0.019, 0.019, 0.52, 12), clay(0xf6f4f8), sx * 0.135, 0.31, -0.29); p.rotation.x = -0.14;
    add(G, rbox(0.03, 0.03, 0.26, 0.012), clay(0xf6f4f8), sx * 0.15, 0.47, -0.2);}
  const C = grp(G, 0, 0.6, -0.34); C.rotation.x = -0.55;
  add(C, rbox(0.34, 0.15, 0.06, 0.028), clay(0xf6f4f8), 0, 0, 0);
  decal(C, 0.2, 0.09, scrT, 0, 0.005, 0.0315, {rough: 0.4, bump: 0.1});
  if (web) {const wb = decal(G, 0.27, 0.27, webT, -0.135, 0.47, -0.25, {bump: 0}); wb.material.opacity = 0.9; wb.rotation.y = 0;
    const w2 = decal(G, 0.16, 0.16, webT, 0.08, 0.16, 0.36, {bump: 0}); w2.rotation.x = -PI / 2; w2.rotation.z = PI;}
  return G;}
treadmill(-1.62, -0.42, true); treadmill(-1.15, -0.42, false); treadmill(-0.68, -0.42, true);
// Hantelablage an der Rückwand
{const G = grp(P, -0.12, 0.03, -0.95);
  for (const y of [0.14, 0.3]) add(G, rbox(0.62, 0.035, 0.22, 0.015), clay(0x6b6f86), 0, y, 0);
  for (const sx of [-1, 1]) add(G, rbox(0.04, 0.34, 0.2, 0.015), clay(0x6b6f86), sx * 0.29, 0.17, 0);
  const cols = [PAL.pink, PAL.mint, PAL.yellow, PAL.lilac];
  [[0.3, 0], [0.3, 1], [0.14, 2], [0.14, 3]].forEach(([y, i]) => {for (const dx of [-0.12, 0.12]) {const D = grp(G, dx, y + 0.055, 0); D.rotation.y = PI / 2;
    add(D, new THREE.CylinderGeometry(0.012, 0.012, 0.16, 10), clay(0x8a8ea8), 0, 0, 0).rotation.z = PI / 2;
    for (const s of [-1, 1]) add(D, new THREE.CylinderGeometry(0.038, 0.038, 0.05, 8), clay(cols[i]), s * 0.065, 0, 0).rotation.z = PI / 2;}});}
// Hantelbank vorne in der Mitte, Kettlebells links vorne
{const G = grp(P, -1.05, 0.03, 0.42, 0.25);
  add(G, rbox(0.62, 0.07, 0.2, 0.03), clay(PAL.pink), 0, 0.22, 0);
  for (const sx of [-1, 1]) {add(G, rbox(0.05, 0.19, 0.05, 0.015), clay(0x6b6f86), sx * 0.22, 0.095, 0); add(G, rbox(0.06, 0.03, 0.24, 0.012), clay(0x6b6f86), sx * 0.22, 0.015, 0);}}
for (const [x, z, c] of [[-1.78, 0.38, PAL.yellow], [-1.6, 0.5, PAL.lilac]]) {const G = grp(P, x, 0.03, z);
  add(G, new THREE.SphereGeometry(0.075, 18, 14), clay(c), 0, 0.075, 0);
  add(G, new THREE.TorusGeometry(0.045, 0.014, 8, 20, PI), clay(0x3e3f5a), 0, 0.13, 0);}
// Wasserspender rechts hinten
{const G = grp(P, 0.0, 0.03, -0.55);
  add(G, rbox(0.16, 0.36, 0.16, 0.03), clay(0xf6f4f8), 0, 0.18, 0);
  add(G, new THREE.CylinderGeometry(0.06, 0.06, 0.17, 18), clay(PAL.sky, {transparent: true, opacity: 0.85}), 0, 0.45, 0);}

// ------------------------------------------------------------------ Münzturm aus 24 Monatsbeiträgen (in der Lücke zwischen den Stationen, hinten)
for (let i = 0; i < 24; i++) {const c = mkCoin(P); c.position.set(0.5 + (R() - 0.5) * 0.012, 0.03 + CH / 2 + i * CH, -0.8 + (R() - 0.5) * 0.012); c.rotation.y = R() * 6;}
add(P, new THREE.CylinderGeometry(0.11, 0.11, 0.03, 30), clay(0x6b6f86), 0.5, 0.015, -0.8);

// ------------------------------------------------------------------ Wohnzimmer (rechts)
const LX = 1.32;
add(P, new THREE.CylinderGeometry(0.62, 0.62, 0.014, 48), clay(0xf2c4d6, {bumpScale: 1.6}), LX, 0.007, -0.05);
const S = grp(P, LX, 0, -0.5);
add(S, rbox(0.98, 0.2, 0.42, 0.06), clay(PAL.peach), 0, 0.1, 0);
for (const sx of [-1, 1]) add(S, rbox(0.43, 0.07, 0.36, 0.035), clay(0xf8c4a4), sx * 0.22, 0.235, 0.02);
add(S, rbox(0.98, 0.36, 0.14, 0.06), clay(PAL.peach), 0, 0.33, -0.15);
for (const sx of [-1, 1]) add(S, rbox(0.13, 0.32, 0.44, 0.05), clay(PAL.peach), sx * 0.49, 0.16, 0);
add(S, rbox(0.2, 0.16, 0.08, 0.05), clay(PAL.yellow), 0.3, 0.33, -0.07).rotation.z = 0.15;
// Figur auf dem Sofa (sitzt, Beine angewinkelt)
const fig = person(S, -0.12, 0.08, {body: 0x5b8ef0, s: 1.0, y: 0.09});
for (const L of fig.legs) {L.rotation.x = -PI / 2; add(L, new THREE.CylinderGeometry(0.037, 0.035, 0.24, 12), clay(PAL.dark), 0, -0.17, -0.12).rotation.x = PI / 2;}
arm(fig, -1, 0.3); arm(fig, 1, 0.35); fig.arms[1].rotation.x = -0.75;
// Fernbedienung in der rechten Hand
add(fig.arms[1].userData.hand, rbox(0.03, 0.09, 0.02, 0.008), clay(0x2b2b33), 0, -0.01, 0.02);
// Couchtisch mit Chips und der roten Mitgliedskarte
{const G = grp(P, LX, 0, 0.2);
  add(G, rbox(0.62, 0.035, 0.3, 0.015), clay(0xe7d3b3), 0, 0.17, 0);
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(G, new THREE.CylinderGeometry(0.018, 0.018, 0.16, 10), clay(0xc9a77a), sx * 0.27, 0.08, sz * 0.12);
  const bowl = add(G, new THREE.SphereGeometry(0.075, 20, 12, 0, PI * 2, PI / 2, PI / 2), clay(PAL.sky), -0.16, 0.262, 0.0); bowl.scale.y = 0.8;
  for (let i = 0; i < 7; i++) {const c = add(G, new THREE.SphereGeometry(0.028, 10, 6), clay(PAL.yellow), -0.16 + (R() - 0.5) * 0.08, 0.255, (R() - 0.5) * 0.07); c.scale.y = 0.3; c.rotation.set(R(), R(), R());}
  const cardT = tex(512, 320, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); T2(g, 'MITGLIED', w / 2, h * 0.42, fitText(g, 'MITGLIED', w * 0.8, 800, 96), '#fff');
    g.fillStyle = 'rgba(255,255,255,0.85)'; g.fillRect(w * 0.12, h * 0.68, w * 0.5, 16); g.fillRect(w * 0.12, h * 0.78, w * 0.32, 12);});
  const card = add(G, rbox(0.2, 0.014, 0.125, 0.008), redClay(0.12), 0.1, 0.194, 0.0); card.rotation.y = -0.2;
  const ct = decal(G, 0.19, 0.115, cardT, 0.1, 0.2015, 0.0, {rx: -PI / 2, bump: 0.3}); ct.rotation.z = -0.2;}
// Stehlampe und Pflanze
{const G = grp(P, LX + 0.7, 0, -0.62);
  add(G, new THREE.CylinderGeometry(0.06, 0.07, 0.03, 16), clay(0x3e3f5a), 0, 0.015, 0);
  add(G, new THREE.CylinderGeometry(0.012, 0.012, 0.72, 10), clay(0x3e3f5a), 0, 0.37, 0);
  add(G, new THREE.CylinderGeometry(0.07, 0.12, 0.14, 20, 1, true), clay(PAL.yellow, {side: THREE.DoubleSide, emissive: 0xffe9a8, emissiveIntensity: 0.35}), 0, 0.75, 0);}
{const G = grp(P, LX - 0.55, 0, 0.62);
  add(G, new THREE.CylinderGeometry(0.08, 0.06, 0.14, 16), clay(0xd98b6a), 0, 0.07, 0);
  for (let i = 0; i < 6; i++) {const l = add(G, new THREE.SphereGeometry(0.07, 10, 8), clay(PAL.tree[i % 3]), Math.cos(i) * 0.05, 0.2 + i * 0.035, Math.sin(i * 1.7) * 0.05); l.scale.set(0.55, 1.4, 0.55); l.rotation.z = Math.cos(i * 2.3) * 0.5;}}

// ------------------------------------------------------------------ Licht und Kamera
lightRig(0, -0.1, 3.2);
const f = fit(boxPts(-2.05, 2.0, 0, 1.0, -1.25, 0.55), +(q.get('az') || 16), +(q.get('el') || 25), {x0: 40, x1: 1040, y0: 610, y1: 1380});
makeCam([K(0, f), K(10, f)])(0);
renderer.render(scene, cam);
window.ready = true;
