// Stil 8: Hürdenlauf. Eine Laufbahn mit zehn Hürden für die zehn Punkte, Ziel bei „Tag 100“. Was Siegmund allein kann, ist eine niedrige Hürde,
// was den Landtag braucht, eine Wand, was der Bund regelt, eine hohe Wand. Die Anzeigetafel zeigt 39 zu 44.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, rbox} from './common.js';
import {AFD, AFDS, label, figure} from './x.js';
await fontsReady();
const {renderer, scene, cam, key} = setup({exposure: 0.95, env: 0.5, key: 2.6, hemi: 0.75, sky: 0xfffaf0, ground: 0x9aa48a, shadowR: 5});
document.body.style.background = 'linear-gradient(#cfe3ef 0%,#eef1ea 60%,#e7e2d6 100%)';
key.position.set(-2.5, 7, 4.5); Object.assign(key.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5});
const M = (c, r = 0.8, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const add = (g, m, x, y, z, ry = 0) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.y = ry; o.castShadow = o.receiveShadow = true; scene.add(o); return o;};
// Gelände: heller Platz, Rasen innen und außen, Laufbahn in Graphit mit weißen Linien
add(rbox(9.6, 0.12, 4.2, 0.04), M(0xe9e4da), 0.0, -0.06, -0.3);
add(rbox(8.8, 0.02, 0.9, 0.01), M(0xa9c98d, 0.95), 0.0, 0.01, 0.95); add(rbox(8.8, 0.02, 1.0, 0.01), M(0xa9c98d, 0.95), 0.0, 0.01, -1.55);
const L0 = -3.9, L1 = 4.0, TW = 1.05;
add(new THREE.BoxGeometry(L1 - L0, 0.03, TW), M(0x4b4f58, 0.9), (L0 + L1) / 2, 0.015, 0);
for (const z of [-TW / 2 + 0.02, -TW / 6, TW / 6, TW / 2 - 0.02]) add(new THREE.BoxGeometry(L1 - L0, 0.032, 0.012), M(0xffffff, 0.6), (L0 + L1) / 2, 0.016, z);
const startT = label('TAG 1', '#ffffff', 0.5, {ar: 4}); startT.rotation.set(-PI / 2, 0, -PI / 2); startT.position.set(-3.75, 0.034, 0); scene.add(startT);
add(new THREE.BoxGeometry(0.03, 0.033, TW), M(0xffffff, 0.6), -3.55, 0.016, 0);
// zehn Hürden: niedrig (allein), Wand (Landtag), hohe Wand (Bund)
const H = [['Ministerium weniger', 0], ['Corona-Ausschuss', 0], ['Rundfunk kündigen', 1], ['Eigene Klassen', 1], ['Demokratie-Projekte', 1], ['Führerschein-Zuschuss', 1],
  ['Sicherheitsdienst', 1], ['#deutschdenken', 1], ['Abschiebehaft', 2], ['Arbeitspflicht', 2]];
const head = ['ALLEIN', 'LANDTAG', 'BUND'], HT = [0.13, 0.14, 0.3, 0.33, 0.36, 0.39, 0.42, 0.45, 0.62, 0.76], fill = ['#ffffff', '#e9e6e0', '#cfcac2'];
H.forEach(([s, k], i) => {const x = -2.35 + i * 0.6, h = HT[i], y0 = k ? 0.04 : 0.17;
  for (const z of [-0.46, 0.46]) add(new THREE.BoxGeometry(0.035, y0 + h, 0.035), M(0xf2f2f2, 0.5), x, (y0 + h) / 2 + 0.03, z);
  const t = canvasTex(1024, Math.round(1024 * h / 0.92), (g, w, ht) => {g.fillStyle = fill[k]; g.fillRect(0, 0, w, ht); g.fillStyle = 'rgba(0,0,0,.07)'; g.fillRect(0, ht - 10, w, 10);
    T(g, head[k], w / 2, k === 2 ? ht * 0.14 : k ? ht * 0.3 : ht * 0.32, `700 ${k ? 70 : 50}px "Inter Tight"`, k === 2 ? '#5e574c' : '#8a8173'); {let f = k ? 96 : 66; g.font = `700 ${f}px Poppins`; while (g.measureText(s).width > w * 0.88) {f -= 2; g.font = `700 ${f}px Poppins`;} T(g, s, w / 2, k === 2 ? ht * 0.3 : k ? ht * 0.58 : ht * 0.7, g.font, '#26262c');}});
  const b = add(new THREE.BoxGeometry(0.03, h, 0.92), [M(0xffffff, 0.6, {map: t}), M(0xffffff), M(0xffffff), M(0xffffff), M(0xffffff), M(0xffffff)], x, y0 + h / 2 + 0.03, 0);
  b.material[1] = new THREE.MeshStandardMaterial({map: t, roughness: 0.6}); b.material[0] = M(fill[k] === '#ffffff' ? 0xffffff : 0xdedad3);
});
// Läufer in Blau am Start, gesichtslose Gliederpuppe
const run = figure(M(AFD, 0.55), M(0xf3efe8, 0.7), 1); run.position.set(-3.38, 0.03, 0); run.scale.setScalar(1.5); scene.add(run);
// Ziel „Tag 100“ mit rotem Zielband
const fx = 3.7; for (const z of [-0.62, 0.62]) add(rbox(0.07, 1.05, 0.07, 0.02), M(0xffffff, 0.5), fx, 0.55, z);
const ban = canvasTex(1024, 220, (g, w, h) => {g.fillStyle = '#26262c'; g.fillRect(0, 0, w, h); T(g, 'TAG 100', w / 2, h / 2 + 4, '800 130px "Inter Tight"', '#ffffff');});
const bn = add(new THREE.BoxGeometry(0.04, 0.27, 1.3), M(0x26262c), fx, 1.0, 0); bn.material = [M(0x26262c), new THREE.MeshStandardMaterial({map: ban, roughness: 0.7}), M(0x26262c), M(0x26262c), M(0x26262c), M(0x26262c)];
add(new THREE.BoxGeometry(0.012, 0.012, 1.24), M(0xE01E2B, 0.5), fx, 0.36, 0);
// Anzeigetafel neben der Bahn
const sc = canvasTex(1024, 420, (g, w, h) => {g.fillStyle = '#1d1f25'; g.fillRect(0, 0, w, h); T(g, 'LANDTAG · 83 SITZE', w / 2, 70, '600 52px "Inter Tight"', '#9aa0aa');
  T(g, 'AfD', 200, 220, '700 70px Poppins', '#ffffff'); T(g, '39', 200, 330, '800 120px "Inter Tight"', AFDS);
  T(g, ':', w / 2, 290, '800 100px "Inter Tight"', '#5a5f69'); T(g, 'Andere', 824, 220, '700 70px Poppins', '#ffffff'); T(g, '44', 824, 330, '800 120px "Inter Tight"', '#ffffff');});
const SB = new THREE.Group(); SB.position.set(2.5, 0, -1.6); SB.rotation.y = -1.0; scene.add(SB);
{const sb = new THREE.Mesh(rbox(1.75, 0.72, 0.07, 0.02), M(0x2a2d34)); sb.position.y = 1.0; sb.castShadow = true; SB.add(sb);
 const sf = new THREE.Mesh(new THREE.PlaneGeometry(1.65, 1.65 * 420 / 1024), new THREE.MeshBasicMaterial({map: sc, toneMapped: false})); sf.position.set(0, 1.0, 0.04); SB.add(sf);
 for (const x of [-0.6, 0.6]) {const p = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.66, 12), M(0x8d8f94, 0.4, {metalness: 0.5})); p.position.set(x, 0.33, -0.02); p.castShadow = true; SB.add(p);}}
// ein paar Bäume am Rand
for (const [x, z] of [[-4.1, -1.6], [-3.7, -1.9], [4.4, -1.7], [-4.2, 1.2], [4.3, 1.3]]) {add(new THREE.IcosahedronGeometry(0.26, 1), M(0x8fb877, 0.9), x, 0.5, z);
  add(new THREE.CylinderGeometry(0.03, 0.04, 0.3, 8), M(0x8a6d4c), x, 0.15, z);}
const pts = [V3(-3.9, 0, 0.6), V3(-3.9, 0, -0.6), V3(4.0, 0, 0.6), V3(fx, 1.15, -0.65), V3(fx, 1.15, 0.65), V3(2.0, 1.36, -0.85), V3(3.0, 1.36, -2.35), V3(3.1, 0.7, 0)];
fitCam(cam, pts, -62, 29, {x0: 40, x1: 1040, y0: 520, y1: 1370});
await overlay('light', '238,240,236', {layout: 'lay-center', hl: AFDS});
renderer.render(scene, cam); window.ready = true;
