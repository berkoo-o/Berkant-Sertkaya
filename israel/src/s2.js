// Stil 2: Turm aus Holzklötzen auf einem Nussbaumtisch im dunklen Studio. Die Koalition sind 54 Klötze in fünf Farben (18 Lagen zu je 3),
// daneben ein Messstab mit roter Markierung bei 61 (roter Faden): Der Turm reicht nicht bis zur Mehrheit. Rechts ein kleiner Stapel mit 8 sandfarbenen Klötzen (Ra'am).
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, boxPts} from './common.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, env: 0.25, key: 5.2, hemi: 0.12, sky: 0xffe9d0, ground: 0x2a2018, shadowR: 5, keyCol: 0xffd8ac});
key.position.set(-5, 8, 6); key.target.position.set(0, 1.2, 0); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 5, bottom: -3, far: 30});
const rim = new THREE.DirectionalLight(0xbcd2ff, 1.6); rim.position.set(5, 5, -6); scene.add(rim);
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w * 0.5, h * 0.5, 40, w * 0.5, h * 0.5, h * 0.75);
  gr.addColorStop(0, '#4a3d33'); gr.addColorStop(0.45, '#2a221d'); gr.addColorStop(1, '#0d0b0a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
// Holzmaserung (hell, wird je Farbe eingefärbt) und Nussbaum für den Tisch
const grain = (base, line, n = 90, rep = [1, 1]) => canvasTex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < n; i++) {g.strokeStyle = line.replace('A', (0.05 + R() * 0.12).toFixed(2)); g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x * 0.012 + i) * 5 + (R() - 0.5) * 2); g.stroke();}}, {rep});
const blockTex = grain('#efe3cc', 'rgba(150,110,70,A)', 70);
const walnut = grain('#5a3b27', 'rgba(25,14,8,A)', 160, [3, 2]);
add(new THREE.BoxGeometry(9, 0.2, 7), new THREE.MeshStandardMaterial({map: walnut, roughness: 0.55}), 0, -0.1, 0);
const sh = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), new THREE.ShadowMaterial({opacity: 0.35})); sh.rotation.x = -PI / 2; sh.position.y = -0.2; scene.add(sh);
// Klötze: 0,75 × 0,15 × 0,25, abgerundete Kanten, leicht unregelmäßig gestapelt
const L = 0.75, BW = 0.25, BH = 0.15, geo = rbox(L, BH, BW, 0.018), mats = {};
const bm = c => mats[c] ??= new THREE.MeshStandardMaterial({color: c, map: blockTex, roughness: 0.62});
const COAL = [[0x5fb3b3, 27], [0xe8c15a, 5], [0x7e9ce0, 8], [0xa6c46a, 7], [0xbf9ad8, 7]], cols = [];
for (const [c, n] of COAL) for (let k = 0; k < n; k++) cols.push(c);
const TX = -0.35, TZ = 0;
for (let l = 0; l < 18; l++) for (let k = 0; k < 3; k++) {const c = cols[l * 3 + k], rot = l % 2 === 1, off = (k - 1) * BW * 1.01;
  const b = add(geo, bm(c), TX + (rot ? off : 0) + (R() - 0.5) * 0.012, BH / 2 + l * BH * 1.002, TZ + (rot ? 0 : off) + (R() - 0.5) * 0.012); b.rotation.y = (rot ? PI / 2 : 0) + (R() - 0.5) * 0.02;}
// Messstab mit Skala in Sitzen (3 Sitze je Lage) und roter Markierung bei 61
const SX = TX + 0.95, SZ = TZ - 0.15, per = BH / 3;
const TOP = 72;
const scale = canvasTex(320, 2048, (g, w, h) => {g.fillStyle = '#f4efe4'; g.fillRect(0, 0, w, h); const top = TOP;
  for (let v = 0; v <= top; v += 2) {const y = h - v / top * h; g.fillStyle = '#2b2620'; g.fillRect(0, y - 2, v % 10 ? 60 : 120, v % 10 ? 4 : 6); if (v % 10 === 0 && v > 0 && v < 60) {const k = (h / (TOP * BH / 3)) / (w / 0.2); g.save(); g.translate(225, y); g.scale(1, k); T(g, String(v), 0, 0, '700 150px "Inter Tight"', '#2b2620'); g.restore();}}
  const y61 = h - 61 / top * h; g.fillStyle = '#E01E2B'; g.fillRect(0, y61 - 9, w, 18);});
const stickH = TOP * per; add(new THREE.BoxGeometry(0.2, stickH, 0.03), [0, 0, 0, 0, new THREE.MeshStandardMaterial({map: scale, roughness: 0.5}), 0].map(m => m || new THREE.MeshStandardMaterial({color: 0xe8e0d0, roughness: 0.5})), SX, stickH / 2, SZ);
add(rbox(0.34, 0.04, 0.24, 0.01), new THREE.MeshStandardMaterial({color: 0x2b2620, roughness: 0.4}), SX, 0.02, SZ);
// rote Mehrheitslinie: gespannter roter Faden von der Markierung bis über den Turm, mit Fähnchen „61“
const Y61 = 61 * per, red = new THREE.MeshStandardMaterial({color: RED, roughness: 0.4});
{const a = V3(SX - 0.1, Y61, SZ + 0.02), b = V3(TX - 0.62, Y61, TZ + 0.02), len = a.distanceTo(b); const th = add(new THREE.CylinderGeometry(0.006, 0.006, len, 8), red, (a.x + b.x) / 2, Y61, (a.z + b.z) / 2); th.rotation.z = PI / 2;
  add(new THREE.SphereGeometry(0.018, 12, 8), red, b.x, b.y, b.z);
  const fl = canvasTex(512, 160, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); T(g, 'Mehrheit 61', w / 2, h / 2 + 4, '800 76px "Inter Tight"', '#fff');});
  add(new THREE.BoxGeometry(0.62, 0.195, 0.008), new THREE.MeshStandardMaterial({map: fl, roughness: 0.5}), SX + 0.43, Y61, SZ + 0.03);}
// Ra'am: kleiner Stapel mit 8 sandfarbenen Klötzen rechts
for (let i = 0; i < 8; i++) {const l = Math.floor(i / 3), k = i % 3, rot = l % 2 === 1, off = (k - 1) * BW * 1.01, X = 1.25, Z = 0.75;
  const b = add(geo, bm(0xd9bf8e), X + (rot ? off : 0), BH / 2 + l * BH, Z + (rot ? 0 : off)); b.rotation.y = (rot ? PI / 2 : 0) + 0.3 + (R() - 0.5) * 0.03;}
// Tischkärtchen
const card = (txt, sub, x, z, ry) => {const t = canvasTex(512, 256, (g, w, h) => {g.fillStyle = '#f6f1e7'; g.fillRect(0, 0, w, h); T(g, txt, w / 2, 96, '800 96px "Inter Tight"', '#2b2620'); T(g, sub, w / 2, 192, '600 58px Poppins', '#3d362e');});
  const G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = ry; scene.add(G);
  for (const s of [1, -1]) {const m = add(new THREE.BoxGeometry(0.62, 0.31, 0.004), s > 0 ? new THREE.MeshStandardMaterial({map: t, roughness: 0.7}) : new THREE.MeshStandardMaterial({color: 0xf6f1e7}), 0, 0.148, s * 0.055, G); m.rotation.x = -s * 0.36;}};
card('54', 'Koalition', TX, 1.0, 0.05); card('8', "Ra'am", 1.3, 1.5, -0.2);

fitCam(cam, [...boxPts(TX - 0.65, 1.6, 0, Y61 + 0.25, -0.5, 1.6)], 8, 12, {x0: 120, x1: 960, y0: 540, y1: 1380});
await overlay('', '20,16,14', {layout: 'lay-center'});
renderer.render(scene, cam); window.ready = true;
