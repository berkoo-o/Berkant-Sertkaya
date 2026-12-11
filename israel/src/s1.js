// Stil 1: helles Architekturmodell der Knesset auf Birkensperrholz, Dach über dem Plenarsaal abgenommen.
// Flacher Bau aus hellem Jerusalem-Stein mit hohen eckigen Pfeilern ringsum, schmale Fensterschlitze dahinter.
// Im Saal 120 Sitze in fünf Stufen (Hufeisen), Koalition (54) in fünf Farben von links, Ra'am (8) sandfarben, die übrigen weiß.
// Rot nur für die Linie bei 61 Sitzen (Mehrheit, roter Faden).
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, boxPts} from './common.js';
await fontsReady();
const {renderer, scene, cam, key} = setup({exposure: 0.95, env: 0.2, key: 4.0, hemi: 0.32, sky: 0xeef2ff, ground: 0x9a8c74, shadowR: 3, keyCol: 0xffe3c2});
key.position.set(-6, 7.5, 5.5); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -4.5, right: 4.5, top: 4.5, bottom: -4.5, far: 30});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.52, 60, w / 2, h * 0.52, h * 0.72);
  gr.addColorStop(0, '#f3f0ea'); gr.addColorStop(0.5, '#ddd7cc'); gr.addColorStop(1, '#a89f92'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const mat = (c = 0xf4f2ee, r = 0.85) => new THREE.MeshStandardMaterial({color: c, roughness: r});
const STONE = mat(0xefe6d6), STONE2 = mat(0xe4d9c5), W0 = mat(0xf7f5f1), FLOOR = mat(0xe9e5dd), DARK = mat(0x56607a, 0.5);
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};

// ---------- Sockel aus Birkensperrholz, Rasen, Wege ----------
const birch = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#dcc49c'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) {g.strokeStyle = `rgba(${150 + R() * 40},${110 + R() * 30},${70 + R() * 20},${0.05 + R() * 0.09})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (R() - 0.5) * 3); g.stroke();}}, {rep: [2, 1.4]});
const ply = canvasTex(256, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#d9c39c' : '#c9ae82'; g.fillRect(0, i * h / 8, w, h / 8);}}, {rep: [12, 1]});
const PX0 = -2.75, PX1 = 2.75, PZ0 = -2.1, PZ1 = 2.85, side = new THREE.MeshStandardMaterial({map: ply, roughness: 0.8}), top = new THREE.MeshStandardMaterial({map: birch, roughness: 0.75});
add(new THREE.BoxGeometry(PX1 - PX0, 0.18, PZ1 - PZ0), [side, side, top, side, side, side], 0, -0.09, (PZ0 + PZ1) / 2);
const sh = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), new THREE.ShadowMaterial({opacity: 0.18})); sh.rotation.x = -PI / 2; sh.position.y = -0.18; sh.receiveShadow = true; scene.add(sh);
const felt = mat(0xc4d8a6, 1), path = mat(0xf2eee6, 0.95);
add(rbox(1.75, 0.012, 1.25, 0.004), felt, -1.72, 0.006, 2.0); add(rbox(1.75, 0.012, 1.25, 0.004), felt, 1.72, 0.006, 2.0);
add(rbox(1.2, 0.01, 1.4, 0.004), path, 0, 0.005, 2.05);
add(rbox(0.55, 0.012, 2.9, 0.004), felt, -2.35, 0.006, -0.55); add(rbox(0.55, 0.012, 2.9, 0.004), felt, 2.35, 0.006, -0.55);

// ---------- Knesset: Podest, Pfeiler, Wände mit Fensterschlitzen, Dachrahmen ----------
const BX = 1.55, BZ0 = -1.3, BZ1 = 0.95, HB = 0.6, PD = 0.07;
add(rbox(2 * BX + 0.36, PD, BZ1 - BZ0 + 0.36, 0.01), STONE2, 0, PD / 2, (BZ0 + BZ1) / 2);
for (let i = 0; i < 4; i++) add(rbox(0.9 - i * 0.04, 0.018, 0.07, 0.004), STONE2, 0, 0.009 + i * 0.0175, BZ1 + 0.18 + 0.2 - i * 0.065);
const slit = (cols) => canvasTex(1024, 256, (g, w, h) => {g.fillStyle = '#e6dccb'; g.fillRect(0, 0, w, h); const cw = w / cols;
  for (let i = 0; i < cols; i++) {g.fillStyle = '#6f7a8c'; g.fillRect(i * cw + cw * 0.36, h * 0.08, cw * 0.28, h * 0.84); g.fillStyle = 'rgba(255,255,255,.25)'; g.fillRect(i * cw + cw * 0.37, h * 0.1, cw * 0.06, h * 0.8);}});
const IN = 0.11, wallH = HB - 0.02;
for (const [w, x, z, ry, cols] of [[2 * BX - 2 * IN, 0, BZ1 - IN, 0, 26], [2 * BX - 2 * IN, 0, BZ0 + IN, PI, 26], [BZ1 - BZ0 - 2 * IN, BX - IN, (BZ0 + BZ1) / 2, PI / 2, 18], [BZ1 - BZ0 - 2 * IN, -BX + IN, (BZ0 + BZ1) / 2, -PI / 2, 18]]) {
  const t = slit(cols); const m = new THREE.Mesh(new THREE.BoxGeometry(w, wallH, 0.02), [STONE, STONE, STONE, STONE, new THREE.MeshStandardMaterial({map: t, roughness: 0.7}), STONE]);
  m.position.set(x, PD + wallH / 2, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; scene.add(m);}
// hohe Pfeiler ringsum
const pil = rbox(0.06, HB, 0.06, 0.006);
for (let i = 0, n = 15; i < n; i++) {const x = -BX + 0.04 + i * (2 * BX - 0.08) / (n - 1); add(pil, STONE, x, PD + HB / 2, BZ1 - 0.02); add(pil, STONE, x, PD + HB / 2, BZ0 + 0.02);}
for (let i = 1, n = 10; i < n - 1; i++) {const z = BZ0 + 0.02 + i * (BZ1 - BZ0 - 0.04) / (n - 1); add(pil, STONE, -BX + 0.02, PD + HB / 2, z); add(pil, STONE, BX - 0.02, PD + HB / 2, z);}
// Dachrahmen (über dem Saal abgenommen), dünne Dachplatte mit Überstand
const RY = PD + HB + 0.025, OX0 = -1.34, OX1 = 1.34, OZ0 = -1.14, OZ1 = 0.76;
add(rbox(2 * BX + 0.08, 0.05, OZ0 - BZ0 + 0.04, 0.008), W0, 0, RY, (BZ0 - 0.04 + OZ0) / 2);
add(rbox(2 * BX + 0.08, 0.05, BZ1 - OZ1 + 0.04, 0.008), W0, 0, RY, (BZ1 + 0.04 + OZ1) / 2);
add(rbox(OX0 + BX + 0.04, 0.05, OZ1 - OZ0, 0.008), W0, (-BX - 0.04 + OX0) / 2, RY, (OZ0 + OZ1) / 2);
add(rbox(BX + 0.04 - OX1, 0.05, OZ1 - OZ0, 0.008), W0, (BX + 0.04 + OX1) / 2, RY, (OZ0 + OZ1) / 2);
// Innenboden und Saalwände
add(new THREE.BoxGeometry(2 * BX - 2 * IN - 0.02, 0.01, BZ1 - BZ0 - 2 * IN - 0.02), FLOOR, 0, PD + 0.005, (BZ0 + BZ1) / 2);
const hallC = V3(0, PD + 0.01, -0.66);
// ---------- Plenarsaal: Hufeisen mit fünf Stufen, 120 Sitze ----------
const ROWS = 5, R0 = 0.36, DR = 0.118, rad = [...Array(ROWS)].map((_, i) => R0 + i * DR), sum = rad.reduce((a, b) => a + b, 0);
let cnt = rad.map(r => Math.round(120 * r / sum)); cnt[ROWS - 1] += 120 - cnt.reduce((a, b) => a + b, 0);
const RISER = mat(0xd9d3c8), seats = [];
for (let i = ROWS - 1; i >= 0; i--) {const y = 0.016 * (i + 1); const g = new THREE.CylinderGeometry(rad[i] + DR / 2, rad[i] + DR / 2, y, 72, 1, false, -PI / 2 - 0.22, PI + 0.44);
  add(g, RISER, hallC.x, hallC.y + y / 2, hallC.z);}
for (let i = 0; i < ROWS; i++) for (let k = 0; k < cnt[i]; k++) {const a0 = -PI / 2 - 0.16, a1 = PI / 2 + 0.16, phi = a0 + (a1 - a0) * (k + 0.5) / cnt[i];
  seats.push({phi, r: rad[i], y: hallC.y + 0.016 * (i + 1)});}
seats.sort((a, b) => a.phi - b.phi);
const COAL = [[0x4fa3a5, 27], [0xe2b33c, 5], [0x6f8fd6, 8], [0x9ab65a, 7], [0xb08ad0, 7]], RAAM = 0xd8bd8a;
const col = []; for (const [c, n] of COAL) for (let k = 0; k < n; k++) col.push(c); for (let k = 0; k < 8; k++) col.push(RAAM); while (col.length < 120) col.push(0xffffff);
const seatG = rbox(0.05, 0.02, 0.044, 0.006), backG = rbox(0.05, 0.046, 0.011, 0.004), mats = {};
seats.forEach((s, i) => {const m = mats[col[i]] ??= mat(col[i], 0.6); const g = new THREE.Group(); g.position.set(hallC.x + s.r * Math.sin(s.phi), s.y, hallC.z + s.r * Math.cos(s.phi)); g.rotation.y = s.phi;
  add(seatG, m, 0, 0.014, 0, g); add(backG, m, 0, 0.04, 0.026, g); scene.add(g);});
// rote Linie bei 61 Sitzen: zwischen Sitz 61 und 62, auf jeder Stufe ein kurzes Stück
const PHI = (seats[60].phi + seats[61].phi) / 2, red = new THREE.MeshStandardMaterial({color: RED, roughness: 0.45});
for (let i = 0; i < ROWS; i++) {const b = add(new THREE.BoxGeometry(0.014, 0.005, DR * 0.98), red, hallC.x + rad[i] * Math.sin(PHI), hallC.y + 0.016 * (i + 1) + 0.002, hallC.z + rad[i] * Math.cos(PHI)); b.rotation.y = PHI;}
{const r1 = rad[ROWS - 1] + DR / 2 + 0.05; const b = add(new THREE.CylinderGeometry(0.006, 0.006, 0.26, 8), red, hallC.x + r1 * Math.sin(PHI), hallC.y + 0.13, hallC.z + r1 * Math.cos(PHI));
  const fl = canvasTex(128, 80, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); T(g, '61', w / 2, h / 2 + 3, '800 56px "Inter Tight"', '#fff');});
  const f = add(new THREE.BoxGeometry(0.11, 0.07, 0.004), new THREE.MeshStandardMaterial({map: fl, roughness: 0.6}), b.position.x + 0.058, hallC.y + 0.22, b.position.z); f.rotation.y = -0.15;}
// Regierungstisch in der Mitte, Präsidium mit Rückwand am offenen Ende
add(rbox(0.36, 0.035, 0.08, 0.008), mat(0xcfc6b5), hallC.x, hallC.y + 0.018, hallC.z + 0.13);
add(rbox(0.7, 0.07, 0.1, 0.01), mat(0xcfc6b5), hallC.x, hallC.y + 0.035, hallC.z - 0.3);
add(rbox(0.07, 0.06, 0.05, 0.008), mat(0xbfb5a2), hallC.x, hallC.y + 0.03, hallC.z - 0.17);
add(rbox(1.05, 0.34, 0.03, 0.01), mat(0xe7e1d6), hallC.x, hallC.y + 0.17, hallC.z - 0.42);
// Tribünen an den Seiten
for (const sx of [-1, 1]) {add(rbox(0.2, 0.06, 1.1, 0.01), mat(0xe9e5dd), sx * 1.24, PD + 0.03, -0.3); for (let k = 0; k < 10; k++) {const c = mat([0xc9b6e8, 0x9fd6c6, 0xf3a98a, 0xe9d7a8][k % 4], 0.8); add(new THREE.CylinderGeometry(0.012, 0.015, 0.045, 10), c, sx * 1.24, PD + 0.083, -0.78 + k * 0.105); add(new THREE.SphereGeometry(0.01, 12, 8), mat(0xf6f4f0), sx * 1.24, PD + 0.116, -0.78 + k * 0.105);}}

// ---------- Bäume, Besucher ----------
const tree = (x, z, s = 1) => {add(new THREE.CylinderGeometry(0.012 * s, 0.016 * s, 0.22 * s, 8), mat(0x9c8f7c), x, 0.11 * s, z);
  const c = add(new THREE.IcosahedronGeometry(0.12 * s, 1), mat(0xa9c68f, 1), x, 0.28 * s, z); c.scale.y = 1.15; c.rotation.y = R() * 3;};
for (let i = 0; i < 6; i++) {tree(-2.45 + (i % 2) * 0.12, -1.85 + i * 0.52, 1); tree(2.45 - (i % 2) * 0.12, -1.85 + i * 0.52, 1);}
for (let i = 0; i < 4; i++) {tree(-1.0 - i * 0.3, 2.62 - (i % 2) * 0.1, 0.85); tree(1.0 + i * 0.3, 2.62 - (i % 2) * 0.1, 0.85);}
const fig = (x, z, c) => {const m = mat(c, 0.8); add(new THREE.CylinderGeometry(0.012, 0.015, 0.05, 10), m, x, 0.035, z); add(new THREE.SphereGeometry(0.01, 12, 8), mat(0xf6f4f0), x, 0.07, z);};
[[-0.3, 1.75, 0xc9b6e8], [-0.15, 1.9, 0x9fd6c6], [0.32, 1.7, 0xf3a98a], [0.45, 2.1, 0xe9d7a8], [-0.4, 2.35, 0x8fc7a8], [0.1, 2.5, 0xf0b8c8], [-1.4, 2.2, 0xa9c9e8], [1.5, 1.95, 0xf2c46d]].forEach(([x, z, c]) => fig(x, z, c));

// Innenräume neben dem Saal: niedrige Wände mit Türöffnungen, Schreibtische
const IW = mat(0xf3f0ea);
for (const [x, z, w, d] of [[-1.25, 0.45, 0.46, 0.012], [-1.02, 0.6, 0.012, 0.3], [1.25, 0.45, 0.46, 0.012], [1.02, 0.6, 0.012, 0.3], [-0.55, 0.5, 0.012, 0.4], [0.55, 0.5, 0.012, 0.4]]) add(new THREE.BoxGeometry(w, 0.12, d), IW, x, PD + 0.07, z);
for (const [x, z] of [[-1.2, 0.62], [-0.78, 0.62], [1.2, 0.62], [0.78, 0.62], [-0.3, 0.6], [0.3, 0.6]]) {add(rbox(0.14, 0.03, 0.07, 0.006), mat(0xd6c7ad), x, PD + 0.04, z); add(rbox(0.04, 0.04, 0.04, 0.006), mat(0x8e98aa, 0.6), x, PD + 0.03, z + 0.07);}
// Knesset-Menora aus Bronze auf dem Rasen vor dem Haus (sieben Arme)
{const br = new THREE.MeshStandardMaterial({color: 0x9a7448, roughness: 0.38, metalness: 0.7}), M0 = V3(-0.92, 0, 1.62);
  add(rbox(0.16, 0.05, 0.1, 0.01), mat(0xd9cfbd), M0.x, 0.025, M0.z); add(new THREE.CylinderGeometry(0.012, 0.016, 0.2, 12), br, M0.x, 0.15, M0.z);
  for (let k = 1; k <= 3; k++) {const r0 = k * 0.042; const arc = new THREE.Mesh(new THREE.TorusGeometry(r0, 0.007, 8, 32, PI), br); arc.position.set(M0.x, 0.25, M0.z); arc.rotation.z = PI; arc.castShadow = true; scene.add(arc);
    for (const sx of [-1, 1]) add(new THREE.CylinderGeometry(0.007, 0.007, 0.05, 8), br, M0.x + sx * r0, 0.275, M0.z);}
  add(new THREE.CylinderGeometry(0.007, 0.007, 0.05, 8), br, M0.x, 0.275, M0.z);}

// ---------- Kamera und Bild ----------
fitCam(cam, [...boxPts(-BX - 0.1, BX + 0.1, 0, 0.72, BZ0 - 0.1, BZ1 + 0.3)], -12, 56, {x0: 30, x1: 1050, y0: 560, y1: 1360});
await overlay('light', '240,238,233');
renderer.render(scene, cam); window.ready = true;
