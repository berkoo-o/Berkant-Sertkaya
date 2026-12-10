// Stil 10: Debattensaal. Statt Halbrund sitzen sich zwei Seiten gegenüber: links 39 blaue Plätze (AfD) in drei Reihen, rechts 44 weiße in vier Reihen.
// In der Mitte der lange Tisch mit Programm, rotem Stift und Tischkalender, am Kopfende die Anzeigetafel 39 : 44. Helles Architekturmodell von schräg oben.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, rbox} from './common.js';
import {AFD, AFDS, parquet, label, pen, sheet} from './x.js';
import {calDraw} from './hc.js';
await fontsReady();
const {renderer, scene, cam, key} = setup({exposure: 1.0, env: 0.6, key: 2.4, hemi: 0.7, sky: 0xffffff, ground: 0xb8ad9c, shadowR: 5});
document.body.style.background = 'radial-gradient(ellipse 110% 70% at 50% 50%,#f4f2ee 0%,#e2ded6 60%,#cdc7bc 100%)';
key.position.set(-3, 8, 3); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4});
const M = (c, r = 0.8, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
const white = M(0xf7f5f1), oak = M(0xd9bf96, 0.6), seatW = M(0xf2efe9, 0.7), seatB = M(AFD, 0.55);
// Grundplatte, Parkett, niedrige Schnittwände
const FW = 4.4, FD = 5.0, FZ = -0.25;
add(rbox(FW + 0.3, 0.14, FD + 0.3, 0.04), white, 0, -0.07, FZ);
add(new THREE.BoxGeometry(FW, 0.01, FD), new THREE.MeshStandardMaterial({map: parquet('#d8bf98', '#cfb48a', [3, 4]), roughness: 0.6}), 0, 0.005, FZ);
for (const [w, d, x, z] of [[FW + 0.3, 0.12, 0, FZ - FD / 2 - 0.09], [0.12, FD + 0.3, -FW / 2 - 0.09, FZ], [0.12, FD + 0.3, FW / 2 + 0.09, FZ]]) add(new THREE.BoxGeometry(w, 0.42, d), white, x, 0.21, z);
// Reihen: Podest je Reihe, Pultband zum Gang hin, Stühle mit Lehne außen
const Z0 = -1.55, Z1 = 1.2;
function bank(side, rows, per, col) {for (let r = 0; r < rows; r++) {const x = side * (0.62 + r * 0.34), y = r * 0.06;
    if (r) add(new THREE.BoxGeometry(0.34, y, Z1 - Z0 + 0.3), white, x, y / 2, (Z0 + Z1) / 2);
    add(rbox(0.07, 0.11, Z1 - Z0 + 0.2, 0.012), oak, x - side * 0.13, y + 0.055, (Z0 + Z1) / 2);
    add(new THREE.BoxGeometry(0.11, 0.012, Z1 - Z0 + 0.2), oak, x - side * 0.12, y + 0.115, (Z0 + Z1) / 2);
    for (let i = 0; i < per; i++) {const z = Z0 + (i + 0.5) * (Z1 - Z0) / per;
      add(rbox(0.11, 0.035, 0.12, 0.012), col, x + side * 0.02, y + 0.06, z); add(rbox(0.025, 0.1, 0.12, 0.01), col, x + side * 0.085, y + 0.11, z);
      add(new THREE.CylinderGeometry(0.008, 0.008, 0.045, 8), M(0x777777, 0.4, {metalness: 0.6}), x + side * 0.02, y + 0.022, z);}}}
bank(-1, 3, 13, seatB); bank(1, 4, 11, seatW);
// Mitteltisch mit Programm, Stift und Kalender
add(rbox(0.5, 0.05, 2.3, 0.02), oak, 0, 0.16, -0.25); for (const z of [-1.25, 0.75]) add(new THREE.BoxGeometry(0.4, 0.13, 0.05), oak, 0, 0.065, z);
const sh = sheet({bg: '#fbfaf7', ink: '#2a2a30', box: '#4a4a52', line: 'rgba(0,0,0,.08)'}, 0.4); sh.position.set(0, 0.188, 0.2); scene.add(sh);
const p = pen(M(0xE01E2B, 0.4), M(0x222222, 0.5)); p.scale.setScalar(0.6); p.position.set(0.12, 0.205, 0.5); p.rotation.y = 0.9; scene.add(p);
const cal = new THREE.Group(); cal.position.set(0, 0.185, -0.6); cal.rotation.x = -0.35; scene.add(cal);
{const ct = canvasTex(700, 820, calDraw({bg: '#fbfaf7', top: AFDS, topInk: '#ffffff', ink: '#2a2a30', ring: '#c9c3b8'})); const b = add(rbox(0.3, 0.35, 0.04, 0.01), white, 0, 0.175, 0, cal);
 const f = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.33), new THREE.MeshStandardMaterial({map: ct, roughness: 0.9})); f.position.set(0, 0.175, 0.021); cal.add(f);}
// Kopfende: Präsidium auf Podest, dahinter die Anzeigetafel
add(rbox(1.5, 0.12, 0.6, 0.02), white, 0, 0.06, -2.3); add(rbox(1.2, 0.16, 0.18, 0.02), oak, 0, 0.2, -2.12);
for (const x of [-0.35, 0, 0.35]) {add(rbox(0.12, 0.035, 0.12, 0.012), seatW, x, 0.18, -2.42); add(rbox(0.12, 0.1, 0.025, 0.01), seatW, x, 0.23, -2.5);}
const sc = canvasTex(1024, 380, (g, w, h) => {g.fillStyle = '#1d1f25'; g.fillRect(0, 0, w, h); T(g, 'ABSTIMMUNG · 83 SITZE', w / 2, 62, '600 48px "Inter Tight"', '#9aa0aa');
  T(g, 'AfD', 220, 170, '700 64px Poppins', '#ffffff'); T(g, '39', 220, 280, '800 120px "Inter Tight"', '#3aa6ee');
  T(g, 'Andere', 804, 170, '700 64px Poppins', '#ffffff'); T(g, '44', 804, 280, '800 120px "Inter Tight"', '#ffffff'); g.fillStyle = '#3a3e48'; g.fillRect(w / 2 - 2, 130, 4, 190);});
add(rbox(1.9, 0.72, 0.06, 0.02), M(0x2a2d34), 0, 0.78, -2.72);
const sf = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.8 * 380 / 1024), new THREE.MeshBasicMaterial({map: sc, toneMapped: false})); sf.position.set(0, 0.78, -2.685); scene.add(sf);
// Bodenschilder am vorderen Ende
const lA = label('AfD · 39', AFDS, 1.0, {ar: 7}), lB = label('Andere Fraktionen · 44', '#3a3a40', 1.3, {ar: 9});
lA.rotation.x = lB.rotation.x = -PI / 2; lA.position.set(-0.95, 0.012, 1.62); lB.position.set(1.15, 0.012, 1.62); scene.add(lA, lB);
// Pflanzen in den Ecken
for (const [x, z] of [[-1.95, -2.5], [1.95, -2.5], [-1.95, 1.95], [1.95, 1.95]]) {add(new THREE.CylinderGeometry(0.09, 0.07, 0.16, 20), white, x, 0.08, z); add(new THREE.IcosahedronGeometry(0.16, 1), M(0x8fb877, 0.9), x, 0.3, z);}
const pts = [V3(-FW / 2 - 0.2, 0, FZ + FD / 2 + 0.2), V3(FW / 2 + 0.2, 0, FZ + FD / 2 + 0.2), V3(-FW / 2 - 0.2, 0.42, FZ - FD / 2 - 0.2), V3(FW / 2 + 0.2, 0.42, FZ - FD / 2 - 0.2), V3(0, 1.15, -2.72)];
fitCam(cam, pts, 0, 44, {x0: 40, x1: 1040, y0: 500, y1: 1370});
await overlay('light', '240,238,233', {hl: AFDS});
renderer.render(scene, cam); window.ready = true;
