// Knesset-Modell als Baustein (aus s1n.js herausgelöst am 11.12.2026): buildKnesset({p, k, sky}) baut Szene, Licht und Himmel
// und gibt die Teile zurück, die der Stiltest (s1n.js) und das Video (video.js) animieren.
// p = Farbwelt (1 Sand & Navy, 2 Weiß & Salbei, 3 Jerusalem-Stein & Olive), k = Kontrast (0 normal, 1 hell, 2 dunkel mit Spot), sky = Himmel (0 keiner, 1 Abendrot, 2 Blaue Stunde, 3 heller Tag).
import {THREE, setup, canvasTex, fontsReady, T, V3, PI, R, RED, rbox, glowSprite} from './common.js';
const Q0 = new URLSearchParams(location.search);
export async function buildKnesset(o = {}) {
await fontsReady();
const PN = String(o.p ?? '1'), K = String(o.k ?? '0'), SKY = String(o.sky ?? '0');
let seatIM, backIM, govTable, LECT;
// sky = Himmel im Hintergrund (Wunsch vom 11.12.2026: „Himmel mit schönem Verlauf“), nur zusammen mit k=2: 1 Abendrot, 2 Blaue Stunde, 3 heller Tag. Animiert: renderFrame(f), TOTAL = 5 s
// k = Kontrast (Wunsch vom 11.12.2026: „deutlich mehr Kontrast, kräftigere Typografie, Parlamentsgebäude als Mittelpunkt“): 1 hell mit harter Sonne, 2 dunkel mit Spotlicht
const PAL = {
  1: {bg: ['#f3efe8', '#e2dbcf', '#b3a998'], ov: '241,237,230', stone: 0xe9dbc2, stone2: 0xd9c7a8, stoneC: '#e9dbc2', roof: 0xf2ece1, gravel: '#e4dac8', glass: ['#3d4f72', '#26334f'], mull: '#efe4d0',
    baseTop: '#dcc49c', ply: ['#d9c39c', '#c9ae82'], grain: [150, 110, 70], lawn: 0xb9cc9c, hedge: 0x8eaa7c, crown: [0xa7c08f, 0x96b382, 0xb4c99c], olive: [0xaab79c, 0x9cab8e], cypress: 0x6e8f6c, pine: 0x88a578,
    pave: '#efe8dc', paveJ: 'rgba(150,130,100,.22)', carpet: '#3e5078', wood: ['#c9a57a', '#b8946a'], accent: 0x2b3a56, water: 0x8fb0c8, asphalt: '#b8b3ab', key: 0xffe3c2,
    cars: [0xf5f2ec, 0x2b3a56, 0xcfc9be, 0xe6d6b8, 0x8e98a9, 0x4d5f83, 0xffffff], figs: [0x2b3a56, 0xe9d7a8, 0x9fb7cf, 0xf3ece0, 0x7f8fa8, 0xd8c3a0, 0x56688c],
    coal: [0x4d9ea3, 0xe2b23c, 0x6a8fd8, 0x93b35a, 0xae8ed4], raam: 0xcfae7f, free: 0xfbf9f5, flowers: [0xf0b6c6, 0xfaf3e6, 0xc9b6e8]},
  2: {bg: ['#f4f4f2', '#e3e4e1', '#b4b8b4'], ov: '243,243,241', stone: 0xf7f6f3, stone2: 0xebe9e4, stoneC: '#f7f6f3', roof: 0xfbfbf9, gravel: '#eeede9', glass: ['#b9c9c3', '#93aaa2'], mull: '#fbfbf9',
    baseTop: '#d8d6d0', ply: ['#e4e2dc', '#cfccc4'], grain: [120, 118, 112], lawn: 0xcbd9c0, hedge: 0x9db69a, crown: [0xa9c3a3, 0x9bb898, 0xbdd1b3], olive: [0xb9c6b2, 0xa9b9a3], cypress: 0x7c9c87, pine: 0x95b391,
    pave: '#f6f5f2', paveJ: 'rgba(120,120,110,.16)', carpet: '#8fae9c', wood: ['#e2cfae', '#d4bf9b'], accent: 0x7f9c8e, water: 0xb5cfd0, asphalt: '#c9c8c4', key: 0xfff1e2,
    cars: [0xffffff, 0xe9e8e4, 0xa9bdb3, 0xd8d6d0, 0xc4d2cb, 0xf4f3ef], figs: [0xffffff, 0xa9bdb3, 0xe9e8e4, 0x8fae9c, 0xd8d6d0, 0xc9d8cf],
    coal: [0x4fa3a0, 0xe3b648, 0x6d92d4, 0x8db45f, 0xa98fd0], raam: 0xd3b88b, free: 0xffffff, flowers: [0xf3c3cf, 0xffffff, 0xd2c4ea]},
  3: {bg: ['#f5eee4', '#e8dccb', '#bfa98d'], ov: '244,237,227', stone: 0xedd6ae, stone2: 0xdfc193, stoneC: '#edd6ae', roof: 0xf3e5ca, gravel: '#e9d9bb', glass: ['#6f7f6a', '#4d5b4a'], mull: '#f3e5ca',
    baseTop: '#d99a74', ply: ['#d69772', '#c27f5b'], grain: [170, 100, 70], lawn: 0xb3b783, hedge: 0x8c9a62, crown: [0x9aa56c, 0x8a9a62, 0xa9b27a], olive: [0xa7ad8d, 0x98a07e], cypress: 0x5f7450, pine: 0x7f9160,
    pave: '#f3e8d6', paveJ: 'rgba(160,120,80,.22)', carpet: '#86935f', wood: ['#c99b6a', '#b68858'], accent: 0x5a6a4c, water: 0x9cc0bf, asphalt: '#bdb2a4', key: 0xffdcb4,
    cars: [0xf6efe2, 0x5a6a4c, 0xd9c8a8, 0xe9d9bd, 0x9c9a8a, 0xffffff, 0xb9a27c], figs: [0x5a6a4c, 0xf3e5ca, 0xd9b48a, 0x8c9a62, 0xf6efe2, 0xb9a27c],
    coal: [0x3f9a9e, 0xe6b23a, 0x6a8ed6, 0x7fa84e, 0xa98ad0], raam: 0xc7a06a, free: 0xfcf7ee, flowers: [0xf2b7c4, 0xfdf6e8, 0xd7c2e6]}}[PN];
if (K !== '0') Object.assign(PAL, {coal: [0x0fa3a6, 0xf6b10f, 0x3a74e6, 0x6fbf2c, 0xa064ea], raam: 0xd69a45, carpet: '#1f2d52', glass: ['#2a3b63', '#121a30'], accent: 0x1b2647});
if (K === '1') Object.assign(PAL, {stone: 0xf4ead8, stoneC: '#f4ead8', roof: 0xfbf7f0, baseTop: '#c2b296', lawn: 0xa3b78b, pave: '#e9e1d3'});
if (K === '2') Object.assign(PAL, {bg: ['#2a3858', '#151d33', '#06080f'], ov: '9,12,22', stone: 0xf4ead8, stoneC: '#f4ead8', roof: 0xfbf7f0});

const LT = {'0': {exposure: 0.95, env: 0.24, key: 3.8, hemi: 0.36, shadowR: 3}, '1': {exposure: 1.0, env: 0.14, key: 5.6, hemi: 0.14, shadowR: 1.2}, '2': {exposure: 1.05, env: 0.05, key: 0.9, hemi: 0.05, shadowR: 1.2}}[K];
const {renderer, scene, cam, key, hemi} = setup({...LT, sky: 0xeef2ff, ground: 0x9a8c74, keyCol: PAL.key});
key.position.set(-6, 7.5, 5.5); key.target.position.set(0, 0, 0.3); if (K !== '0') key.position.set(-5.5, 6.2, 3.2);
// Spotlicht auf das Gebäude, damit es der hellste Punkt im Bild ist (nur bei k=1|2)
let spot; if (K !== '0') {const sp = spot = new THREE.SpotLight(K === '2' ? 0xfff0dc : 0xffffff, K === '2' ? 520 : 90, 18, K === '2' ? 0.3 : 0.4, 0.55, 2); sp.position.set(1.4, 7.8, 4.6); sp.target.position.set(0, 0.2, -0.15);
  if (K === '2') {sp.castShadow = true; sp.shadow.mapSize.set(2048, 2048); sp.shadow.bias = -0.0004; sp.shadow.normalBias = 0.01; sp.shadow.radius = 1.5;} scene.add(sp, sp.target);} Object.assign(key.shadow.camera, {left: -4.8, right: 4.8, top: 4.8, bottom: -4.8, far: 30});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.52, 60, w / 2, h * 0.52, h * 0.72);
  gr.addColorStop(0, PAL.bg[0]); gr.addColorStop(0.5, PAL.bg[1]); gr.addColorStop(1, PAL.bg[2]); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
// Licht passend zum Himmel: Abendrot warm und flach, Blaue Stunde kühl mit warmem Spot und Licht in den Fenstern, heller Tag mit klarer Sonne
if (SKY !== '0') {scene.background = null;
  const L = {1: {key: [0xffb27a, 3.4, [-6, 3.4, 4.6]], hemi: [0x8f98d0, 0x6b4a3a, 0.42], spot: [0xffd6a8, 300], env: 0.1},
    2: {key: [0x9fb4ff, 0.8, [-5, 6, 3]], hemi: [0x6a82c8, 0x2a2a3a, 0.5], spot: [0xffe2b8, 440], env: 0.07},
    3: {key: [0xfff3e2, 5.2, [-5.5, 7, 3.5]], hemi: [0xbfd8ff, 0x9a8c74, 0.34], spot: [0xffffff, 60], env: 0.16}}[SKY];
  key.color.set(L.key[0]); key.intensity = L.key[1]; key.position.set(...L.key[2]); hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2];
  if (spot) {spot.color.set(L.spot[0]); spot.intensity = L.spot[1];} scene.environmentIntensity = L.env;
  // Blaue Stunde: warmes Saallicht von der Präsidiumsseite, damit die Vorderseiten von Sitzen, Pult und Regierungstisch in den Nahaufnahmen nicht im Dunkeln liegen (ohne Schatten)
  if (SKY === '2') {const f = new THREE.SpotLight(0xffe4c4, 34, 9, 0.55, 0.9, 2); f.position.set(0, 2.6, -3.0); f.target.position.set(0, 0.1, -0.5); scene.add(f, f.target);}}
const mcache = {}, mat = (c = 0xf4f2ee, r = 0.85, m = 0) => mcache[c + '_' + r + '_' + m] ??= new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m});
const tmat = (t, r = 0.85) => new THREE.MeshStandardMaterial({map: t, roughness: r});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
// Viele gleiche Teile als InstancedMesh: list = [{p:[x,y,z], r:ry, s:[sx,sy,sz] | Zahl, c:Farbe}]
const _o = new THREE.Object3D();
function inst(geo, m, list, shadow = true) {if (!list.length) return; const im = new THREE.InstancedMesh(geo, m, list.length);
  list.forEach((e, i) => {_o.position.set(...e.p); _o.rotation.set(e.rx || 0, e.r || 0, 0); const s = e.s ?? 1; typeof s === 'number' ? _o.scale.setScalar(s) : _o.scale.set(...s); _o.updateMatrix(); im.setMatrixAt(i, _o.matrix);
    if (e.c !== undefined) im.setColorAt(i, new THREE.Color(e.c));});
  im.castShadow = shadow; im.receiveShadow = true; scene.add(im); return im;}
// Ringsegment (flach, Höhe h): Winkel wie bei den Sitzen, x = r·sin(phi), z = r·cos(phi)
function arcGeo(r0, r1, a0, a1, h, seg = 40) {const s = new THREE.Shape(), P = (r, a) => [r * Math.sin(a), -r * Math.cos(a)];
  s.moveTo(...P(r1, a0)); for (let i = 1; i <= seg; i++) s.lineTo(...P(r1, a0 + (a1 - a0) * i / seg)); for (let i = seg; i >= 0; i--) s.lineTo(...P(r0, a0 + (a1 - a0) * i / seg)); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth: h, bevelEnabled: false, curveSegments: 1}); g.rotateX(-PI / 2); return g;}
const pick = a => a[Math.floor(R() * a.length)];

// ---------- Texturen ----------
const noise = (g, w, h, n, a, c = '0,0,0') => {for (let i = 0; i < n; i++) {g.fillStyle = `rgba(${c},${a * (0.4 + R() * 0.6)})`; g.fillRect(R() * w, R() * h, 1 + R() * 2.5, 1 + R() * 2.5);}};
const stoneTex = (rep) => canvasTex(512, 512, (g, w, h) => {g.fillStyle = PAL.stoneC; g.fillRect(0, 0, w, h); const rows = 8, rh = h / rows;
  for (let k = 0; k < rows; k++) {let x = -(k % 2) * 40; while (x < w) {const bw = 60 + R() * 50; g.fillStyle = `rgba(${R() < 0.5 ? '255,255,255' : '120,100,70'},${0.03 + R() * 0.06})`; g.fillRect(x, k * rh, bw, rh); x += bw;
      g.fillStyle = 'rgba(110,90,60,.16)'; g.fillRect(x - 1.5, k * rh, 2, rh);} g.fillStyle = 'rgba(110,90,60,.2)'; g.fillRect(0, k * rh, w, 2);} noise(g, w, h, 2500, 0.05);}, {rep});
const glassTex = (cols) => {const lit = []; const map = canvasTex(1024, 256, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, PAL.glass[0]); gr.addColorStop(1, PAL.glass[1]); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 9; i++) {g.fillStyle = 'rgba(255,255,255,.07)'; g.beginPath(); const x = R() * w; g.moveTo(x, 0); g.lineTo(x + 50, 0); g.lineTo(x - 30, h); g.lineTo(x - 80, h); g.fill();}
  const cw = w / cols; for (let i = 0; i < cols; i++) {if (R() < (SKY === '2' ? 0.5 : 0.18)) {const rc = [i * cw + 3, R() < 0.5 ? 8 : h / 2 + 6, cw - 6, h / 2 - 14]; lit.push(rc); g.fillStyle = 'rgba(255,236,200,.18)'; g.fillRect(...rc);}
    g.fillStyle = PAL.mull; g.fillRect(i * cw - 2, 0, 4, h);}
  g.fillStyle = PAL.mull; g.fillRect(0, 0, w, 8); g.fillRect(0, h / 2 - 6, w, 12); g.fillRect(0, h - 8, w, 8);});
  const em = canvasTex(1024, 256, (g, w, h) => {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffc982'; for (const rc of lit) g.fillRect(...rc);});
  const m = new THREE.MeshStandardMaterial({map, roughness: 0.25}); if (SKY === '2') {m.emissiveMap = em; m.emissive.set(0xffffff); m.emissiveIntensity = 1.1;} return m;};
const gravel = canvasTex(512, 512, (g, w, h) => {g.fillStyle = PAL.gravel; g.fillRect(0, 0, w, h); noise(g, w, h, 9000, 0.09); noise(g, w, h, 4000, 0.25, '255,255,255');}, {rep: [3, 3]});
const paving = (rep) => canvasTex(512, 512, (g, w, h) => {g.fillStyle = PAL.pave; g.fillRect(0, 0, w, h); const n = 8, s = w / n;
  for (let i = 0; i < n; i++) for (let k = 0; k < n; k++) {g.fillStyle = `rgba(${R() < 0.5 ? '255,255,255' : '140,120,90'},${0.03 + R() * 0.05})`; g.fillRect(i * s, k * s, s, s);}
  g.fillStyle = PAL.paveJ; for (let i = 0; i <= n; i++) {g.fillRect(i * s - 1, 0, 2, h); g.fillRect(0, i * s - 1, w, 2);}}, {rep});
const woodPanel = canvasTex(512, 128, (g, w, h) => {const n = 28, s = w / n; for (let i = 0; i < n; i++) {g.fillStyle = i % 2 ? PAL.wood[0] : PAL.wood[1]; g.fillRect(i * s, 0, s, h); g.fillStyle = 'rgba(60,40,20,.25)'; g.fillRect(i * s, 0, 1.5, h);}
  noise(g, w, h, 1500, 0.06);}, {rep: [3, 1]});
const carpet = canvasTex(256, 256, (g, w, h) => {g.fillStyle = PAL.carpet; g.fillRect(0, 0, w, h); noise(g, w, h, 5000, 0.08); noise(g, w, h, 2000, 0.06, '255,255,255');}, {rep: [4, 4]});
const road = canvasTex(1024, 128, (g, w, h) => {g.fillStyle = PAL.asphalt; g.fillRect(0, 0, w, h); noise(g, w, h, 6000, 0.07); g.fillStyle = 'rgba(255,255,255,.9)';
  for (let x = 10; x < w; x += 64) g.fillRect(x, h / 2 - 2, 34, 4); g.fillRect(0, 8, w, 3); g.fillRect(0, h - 11, w, 3);}, {rep: [6, 1]});
const parkTex = canvasTex(256, 512, (g, w, h) => {g.fillStyle = PAL.asphalt; g.fillRect(0, 0, w, h); noise(g, w, h, 4000, 0.07); g.fillStyle = 'rgba(255,255,255,.85)';
  for (let k = 0; k <= 12; k++) {g.fillRect(0, k * h / 12 - 1.5, w * 0.36, 3); g.fillRect(w * 0.64, k * h / 12 - 1.5, w * 0.36, 3);}});
const screen = canvasTex(512, 160, (g, w, h) => {g.fillStyle = '#2a3142'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.14)'; for (let i = 0; i < 6; i++) g.fillRect(30, 26 + i * 20, 140 + R() * 300, 7);});

// ---------- Sockel ----------
const PX0 = -2.95, PX1 = 2.95, PZ0 = -2.35, PZ1 = 3.25;
const birch = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = PAL.baseTop; g.fillRect(0, 0, w, h); const [r0, g0, b0] = PAL.grain;
  for (let i = 0; i < 260; i++) {g.strokeStyle = `rgba(${r0 + R() * 40},${g0 + R() * 30},${b0 + R() * 20},${0.04 + R() * 0.08})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (R() - 0.5) * 3); g.stroke();} noise(g, w, h, 3000, 0.04);}, {rep: [2, 1.6]});
const ply = canvasTex(256, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = PAL.ply[i % 2]; g.fillRect(0, i * h / 8, w, h / 8);}}, {rep: [12, 1]});
const side = tmat(ply, 0.8);
add(new THREE.BoxGeometry(PX1 - PX0, 0.18, PZ1 - PZ0), [side, side, tmat(birch, 0.75), side, side, side], 0, -0.09, (PZ0 + PZ1) / 2);
{const plate = canvasTex(1024, 128, (g, w, h) => {g.fillStyle = '#f7f4ee'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 3; g.strokeRect(6, 6, w - 12, h - 12);
    T(g, 'KNESSET  ·  JERUSALEM', 50, h / 2 + 2, '600 50px "Inter Tight"', '#3a3a44', 'left'); T(g, 'M 1:1000', w - 50, h / 2 + 2, '600 44px "Inter Tight"', '#6a6a74', 'right');});
  add(new THREE.BoxGeometry(1.3, 0.11, 0.006), tmat(plate, 0.5), -1.4, -0.09, PZ1 + 0.003);}
const sh = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), new THREE.ShadowMaterial({opacity: 0.18})); sh.rotation.x = -PI / 2; sh.position.y = -0.18; sh.receiveShadow = true; scene.add(sh);

// ---------- Gelände: Rasen, Wege, Vorplatz, Straße, Parkplatz ----------
const LAWN = mat(PAL.lawn, 1), CURB = mat(0xf2efe9, 0.9), PAVE = tmat(paving([3, 3]), 0.9);
const slab = (x0, x1, z0, z1, m, y = 0.006, h = 0.012) => add(rbox(x1 - x0, h, z1 - z0, 0.004), m, (x0 + x1) / 2, y, (z0 + z1) / 2);
// Vorplatz und Wege in Stein
slab(-0.8, 0.8, 1.13, 2.28, PAVE, 0.004, 0.008);
slab(-2.85, 2.85, -1.62, -1.5, PAVE, 0.004, 0.008); slab(-1.86, -1.74, -1.5, 1.13, PAVE, 0.004, 0.008); slab(1.74, 1.86, -1.5, 1.13, PAVE, 0.004, 0.008);
// Rasenfelder (leicht erhöht, mit Kante)
for (const [x0, x1, z0, z1] of [[-2.85, -0.86, 1.17, 2.22], [0.86, 2.85, 1.17, 2.22], [-2.85, -1.88, -1.44, 1.13], [-2.85, 2.85, -2.3, -1.68], [-2.85, 2.85, 2.8, 3.2]])
  slab(x0, x1, z0, z1, LAWN, 0.009, 0.018);
// rechte Seite: Parkplatz mit Stellplätzen
{const pk = add(rbox(0.9, 0.01, 2.3, 0.004), tmat(parkTex, 0.95), 2.37, 0.005, -0.3); pk.receiveShadow = true;}
slab(1.92, 1.95, -1.44, 0.85, CURB, 0.012, 0.024); slab(2.8, 2.85, -1.44, 0.85, CURB, 0.012, 0.024); slab(1.92, 2.85, 0.85, 1.13, LAWN, 0.009, 0.018);
// Straße vor dem Haus mit Gehwegen
{const rd = add(new THREE.BoxGeometry(PX1 - PX0 - 0.02, 0.008, 0.34), tmat(road, 0.95), 0, 0.004, 2.5);}
slab(-2.94, 2.94, 2.29, 2.33, CURB, 0.01, 0.02); slab(-2.94, 2.94, 2.67, 2.78, PAVE, 0.008, 0.016);

// ---------- Knesset: Podest, Treppe, Glasfassade, Pfeiler, Dach ----------
const BX = 1.55, BZ0 = -1.3, BZ1 = 0.95, HB = 0.6, PD = 0.07;
const STONE = tmat(stoneTex([3, 0.4])), STONE2 = mat(PAL.stone2), W0 = mat(PAL.roof, 0.9);
add(rbox(2 * BX + 0.36, PD, BZ1 - BZ0 + 0.36, 0.01), [STONE, STONE, mat(PAL.stone2, 0.9), STONE, STONE, STONE], 0, PD / 2, (BZ0 + BZ1) / 2);
for (let i = 0; i < 5; i++) add(rbox(1.1 - i * 0.04, 0.014, 0.06, 0.003), STONE2, 0, 0.007 + i * 0.014, BZ1 + 0.18 + 0.24 - i * 0.055);
for (const sx of [-1, 1]) add(rbox(0.05, 0.075, 0.3, 0.006), STONE2, sx * 0.58, 0.0375, BZ1 + 0.32); // Wangen der Treppe
const IN = 0.11, wallH = HB - 0.02;
for (const [w, x, z, ry, cols] of [[2 * BX - 2 * IN, 0, BZ1 - IN, 0, 30], [2 * BX - 2 * IN, 0, BZ0 + IN, PI, 30], [BZ1 - BZ0 - 2 * IN, BX - IN, (BZ0 + BZ1) / 2, PI / 2, 22], [BZ1 - BZ0 - 2 * IN, -BX + IN, (BZ0 + BZ1) / 2, -PI / 2, 22]]) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, wallH, 0.02), [W0, W0, W0, W0, glassTex(cols), mat(0xf1eee8)]);
  m.position.set(x, PD + wallH / 2, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; scene.add(m);}
// Geschossdecke als schmales Band zwischen Pfeilern und Glas
for (const [w, d, x, z] of [[2 * BX, 0.09, 0, BZ1 - 0.055], [2 * BX, 0.09, 0, BZ0 + 0.055], [0.09, BZ1 - BZ0 - 0.2, BX - 0.055, (BZ0 + BZ1) / 2], [0.09, BZ1 - BZ0 - 0.2, -BX + 0.055, (BZ0 + BZ1) / 2]])
  add(new THREE.BoxGeometry(w, 0.012, d), W0, x, PD + HB * 0.5, z);
// hohe Pfeiler mit Fuß und Kapitell
const pl = [], pb = [];
const pillar = (x, z, ry) => {pl.push({p: [x, PD + HB / 2, z], r: ry}); pb.push({p: [x, PD + 0.01, z], r: ry}); pb.push({p: [x, PD + HB - 0.008, z], r: ry});};
for (let i = 0, n = 17; i < n; i++) {const x = -BX + 0.035 + i * (2 * BX - 0.07) / (n - 1); pillar(x, BZ1 - 0.025, 0); pillar(x, BZ0 + 0.025, 0);}
for (let i = 1, n = 12; i < n - 1; i++) {const z = BZ0 + 0.025 + i * (BZ1 - BZ0 - 0.05) / (n - 1); pillar(-BX + 0.025, z, PI / 2); pillar(BX - 0.025, z, PI / 2);}
inst(rbox(0.045, HB, 0.07, 0.006), mat(PAL.stone, 0.8), pl); inst(rbox(0.06, 0.02, 0.085, 0.004), STONE2, pb);
// Dachrand über dem offenen Saal, Kiesdach, Attika, Geräte, Oberlichter
const RY = PD + HB + 0.025, OX0 = -1.34, OX1 = 1.34, OZ0 = -1.14, OZ1 = 0.76, GRAV = tmat(gravel, 1);
const roofPart = (w, d, x, z) => {add(rbox(w, 0.05, d, 0.008), [W0, W0, GRAV, W0, W0, W0], x, RY, z);};
roofPart(2 * BX + 0.08, OZ0 - BZ0 + 0.04, 0, (BZ0 - 0.04 + OZ0) / 2); roofPart(2 * BX + 0.08, BZ1 - OZ1 + 0.04, 0, (BZ1 + 0.04 + OZ1) / 2);
roofPart(OX0 + BX + 0.04, OZ1 - OZ0, (-BX - 0.04 + OX0) / 2, (OZ0 + OZ1) / 2); roofPart(BX + 0.04 - OX1, OZ1 - OZ0, (BX + 0.04 + OX1) / 2, (OZ0 + OZ1) / 2);
{const at = 0.018, top = RY + 0.025 + at / 2; // Attika außen
  for (const [w, d, x, z] of [[2 * BX + 0.08, 0.016, 0, BZ1 + 0.032], [2 * BX + 0.08, 0.016, 0, BZ0 - 0.032], [0.016, BZ1 - BZ0 + 0.08, BX + 0.032, (BZ0 + BZ1) / 2], [0.016, BZ1 - BZ0 + 0.08, -BX - 0.032, (BZ0 + BZ1) / 2]])
    add(new THREE.BoxGeometry(w, at, d), W0, x, top, z);
  const ac = [], fan = [], sky = []; const rt = RY + 0.025;
  for (const [x, z] of [[-1.1, -1.24], [-0.8, -1.24], [0.6, -1.24], [0.9, -1.24], [1.2, -1.24], [1.46, -0.6], [1.46, -0.3], [-1.46, 0.1], [-1.46, 0.4]]) {ac.push({p: [x, rt + 0.018, z]}); fan.push({p: [x, rt + 0.037, z]});}
  inst(rbox(0.1, 0.036, 0.06, 0.006), mat(0xdcdad5, 0.6), ac); inst(new THREE.CylinderGeometry(0.02, 0.02, 0.004, 20), mat(0x8a8f98, 0.5), fan);
  for (let i = 0; i < 8; i++) sky.push({p: [-1.05 + i * 0.3, rt + 0.006, (BZ1 + OZ1) / 2]});
  inst(rbox(0.16, 0.012, 0.07, 0.004), new THREE.MeshStandardMaterial({color: new THREE.Color(PAL.glass[0]), roughness: 0.15, metalness: 0.3}), sky);
  // Geländer an der Dachkante zum offenen Saal
  const rail = []; for (let i = 0; i <= 26; i++) {const x = OX0 + 0.02 + i * (OX1 - OX0 - 0.04) / 26; rail.push({p: [x, rt + 0.018, OZ1 + 0.012]}); rail.push({p: [x, rt + 0.018, OZ0 - 0.012]});}
  inst(new THREE.CylinderGeometry(0.0022, 0.0022, 0.036, 6), mat(0xbfc2c8, 0.4, 0.6), rail, false);
  for (const z of [OZ1 + 0.012, OZ0 - 0.012]) add(new THREE.BoxGeometry(OX1 - OX0, 0.004, 0.005), mat(0xbfc2c8, 0.4, 0.6), 0, rt + 0.037, z);}

// ---------- Innenraum: Böden, Plenarsaal mit Holzwänden ----------
add(new THREE.BoxGeometry(2 * BX - 2 * IN - 0.02, 0.01, BZ1 - BZ0 - 2 * IN - 0.02), tmat(paving([6, 4]), 0.9), 0, PD + 0.005, (BZ0 + BZ1) / 2);
const hallC = V3(0, PD + 0.01, -0.66), HX = 1.12, HZ0 = -1.15, HZ1 = 0.3;
add(new THREE.BoxGeometry(2 * HX, 0.004, HZ1 - HZ0), tmat(carpet, 1), 0, PD + 0.012, (HZ0 + HZ1) / 2);
{const WP = tmat(woodPanel, 0.7), WH = 0.17;
  add(new THREE.BoxGeometry(2 * HX + 0.02, WH, 0.016), [W0, W0, W0, W0, W0, WP], 0, PD + WH / 2, HZ0 - 0.008); // Rückwand (Holz innen)
  for (const sx of [-1, 1]) {const m = new THREE.Mesh(new THREE.BoxGeometry(0.016, WH, HZ1 - HZ0), [sx < 0 ? WP : W0, sx < 0 ? W0 : WP, W0, W0, W0, W0]);
    m.position.set(sx * (HX + 0.008), PD + WH / 2, (HZ0 + HZ1) / 2); m.castShadow = m.receiveShadow = true; scene.add(m);}
  // vorne nur eine niedrige Glasbrüstung, damit die vorderen Reihen sichtbar bleiben
  const gl = new THREE.MeshStandardMaterial({color: 0xdfeaf0, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.28});
  for (const sx of [-1, 1]) {const g = add(new THREE.BoxGeometry(HX - 0.18, 0.04, 0.004), gl, sx * (HX + 0.18) / 2, PD + 0.032, HZ1); g.castShadow = false;}}

// ---------- Plenarsaal: Hufeisen mit fünf Stufen, Gängen, Pulten, 120 Sitzen ----------
const ROWS = 5, R0 = 0.36, DR = 0.118, rad = [...Array(ROWS)].map((_, i) => R0 + i * DR), sum = rad.reduce((a, b) => a + b, 0);
let cnt = rad.map(r => Math.round(120 * r / sum)); cnt[ROWS - 1] += 120 - cnt.reduce((a, b) => a + b, 0);
const A0 = -PI / 2 - 0.16, A1 = PI / 2 + 0.16, AISLE = [-1.02, -0.34, 0.34, 1.02], TH = 0.016;
const RISER = mat(PAL.stone2, 0.85), seats = [];
for (let i = 0; i < ROWS; i++) add(arcGeo(rad[i] - DR / 2, rad[i] + DR / 2, A0 - 0.06, A1 + 0.06, TH * (i + 1), 96), RISER, hallC.x, hallC.y, hallC.z);
const DESK = mat(new THREE.Color(PAL.wood[0]).getHex(), 0.6), AIS = tmat(carpet, 1);
for (let i = 0; i < ROWS; i++) {const r = rad[i], gw = 0.03 / r, segs = []; let a = A0;
  for (const g of AISLE) {segs.push([a, g - gw]); a = g + gw;} segs.push([a, A1]);
  const L = segs.reduce((s, [p, q]) => s + q - p, 0), sp = L / cnt[i];
  for (let k = 0; k < cnt[i]; k++) {let d = (k + 0.5) * sp; for (const [p, q] of segs) {if (d <= q - p) {seats.push({phi: p + d, r, y: hallC.y + TH * (i + 1)}); break;} d -= q - p;}}
  for (const [p, q] of segs) add(arcGeo(r - 0.054, r - 0.034, p + 0.01 / r, q - 0.01 / r, 0.026, 24), DESK, hallC.x, hallC.y + TH * (i + 1), hallC.z);
  for (const g of AISLE) {const st = add(new THREE.BoxGeometry(2 * gw * r * 0.8, 0.002, DR * 0.9), AIS, hallC.x + r * Math.sin(g), hallC.y + TH * (i + 1) + 0.001, hallC.z + r * Math.cos(g)); st.rotation.y = g;}}
seats.sort((a, b) => a.phi - b.phi);
// Sitzordnung vereinfacht: Koalition (54) von links, Ra'am (8) ganz rechts am anderen Ende, davor die Gemeinsame Liste (11), damit nichts eine Summe über die 61-Linie andeutet
const col = []; PAL.coal.forEach((c, j) => {for (let k = 0; k < [27, 5, 8, 7, 7][j]; k++) col.push(c);}); while (col.length < 112) col.push(PAL.free); for (let k = 0; k < 8; k++) col.push(PAL.raam);
{const sl = [], bl = [], mic = [];
  seats.forEach((s, i) => {const x = hallC.x + s.r * Math.sin(s.phi), z = hallC.z + s.r * Math.cos(s.phi), ox = Math.sin(s.phi), oz = Math.cos(s.phi);
    sl.push({p: [x, s.y + 0.014, z], r: s.phi, c: col[i]}); bl.push({p: [x + ox * 0.027, s.y + 0.042, z + oz * 0.027], r: s.phi, c: col[i]});
    if (i % 2 === 0) mic.push({p: [x - ox * 0.044, s.y + 0.036, z - oz * 0.044], r: s.phi, rx: 0.5});});
  seatIM = inst(rbox(0.054, 0.02, 0.046, 0.007), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.6}), sl);
  backIM = inst(rbox(0.054, 0.05, 0.012, 0.004), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.6}), bl);
  inst(new THREE.CylinderGeometry(0.0015, 0.0015, 0.02, 5), mat(0x2e3138, 0.5), mic, false);}
// rote Linie bei 61 Sitzen (roter Faden): zwischen Sitz 61 und 62, auf jeder Stufe ein kurzes Stück, dazu Fähnchen „61“
let flag = [];
const PHI = (seats[60].phi + seats[61].phi) / 2, red = new THREE.MeshStandardMaterial({color: RED, roughness: 0.45});
for (let i = 0; i < ROWS; i++) {const b = add(new THREE.BoxGeometry(0.014, 0.005, DR * 0.98), red, hallC.x + rad[i] * Math.sin(PHI), hallC.y + TH * (i + 1) + 0.003, hallC.z + rad[i] * Math.cos(PHI)); b.rotation.y = PHI;}
{const r1 = rad[ROWS - 1] + DR / 2 + 0.05; const b = add(new THREE.CylinderGeometry(0.006, 0.006, 0.26, 8), red, hallC.x + r1 * Math.sin(PHI), hallC.y + 0.13, hallC.z + r1 * Math.cos(PHI));
  const fl = canvasTex(128, 80, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); T(g, '61', w / 2, h / 2 + 3, '800 56px "Inter Tight"', '#fff');});
  const f = add(new THREE.BoxGeometry(0.11, 0.07, 0.004), new THREE.MeshStandardMaterial({map: fl, roughness: 0.6}), b.position.x + 0.058, hallC.y + 0.22, b.position.z); f.rotation.y = -0.15; flag = [b, f];}
// Regierungstisch (gebogen) mit Stühlen, Präsidium auf Podest, Rednerpult, Bildschirm an der Rückwand
{govTable = add(arcGeo(0.2, 0.236, -0.75, 0.75, 0.03, 32), DESK, hallC.x, hallC.y, hallC.z);
  const gc = []; for (let k = 0; k < 11; k++) {const a = -0.68 + k * 0.136; gc.push({p: [hallC.x + 0.262 * Math.sin(a), hallC.y + 0.012, hallC.z + 0.262 * Math.cos(a)], r: a});}
  inst(rbox(0.034, 0.03, 0.03, 0.006), mat(0x8e97a6, 0.6), gc);
  const pz = HZ0 + 0.13; add(rbox(0.86, 0.04, 0.2, 0.008), STONE2, 0, hallC.y + 0.02, pz); add(rbox(0.66, 0.05, 0.06, 0.008), DESK, 0, hallC.y + 0.065, pz + 0.035);
  const pc = []; for (const x of [-0.2, 0, 0.2]) pc.push({p: [x, hallC.y + 0.06, pz - 0.03]}); inst(rbox(0.04, 0.05, 0.035, 0.006), mat(PAL.accent, 0.6), pc);
  // Rednerpult für die Nahaufnahmen (Wunsch vom 11.12.2026: „mehr Details im Sprecherpult, die Figur soll detailliert sein“):
  // Podest mit Teppich, Holzkorpus mit Sockel, Gesims und senkrechten Kanneluren, Emblem mit Menora, schräge Ablage mit Mappe und Manuskript,
  // Leselampe, zwei Schwanenhals-Mikrofone mit Schaumstoffkappen, seitliche Ablage mit Wasserglas.
  // Redner als detaillierte Modellfigur: Anzug mit Revers, Hemd, Krawatte, Schuhe, Glatze mit grauem Haarkranz, Ohren, Hände auf dem Pult.
  LECT = V3(0, hallC.y, pz + 0.15); {const g0 = new THREE.Group(); g0.position.copy(LECT); scene.add(g0);
    const NAVY = mat(PAL.accent, 0.75), CARP = mat(new THREE.Color(PAL.carpet).getHex(), 1), WOOD2 = mat(new THREE.Color(PAL.wood[1]).getHex(), 0.55), BRASS = new THREE.MeshStandardMaterial({color: 0xb08a52, roughness: 0.32, metalness: 0.75});
    // Podest: niedrige Stufe mit Teppich und heller Steinkante (endet vor dem Präsidium)
    add(rbox(0.13, 0.006, 0.086, 0.002), STONE2, 0, 0.003, -0.005, g0); add(new THREE.BoxGeometry(0.12, 0.0012, 0.076), CARP, 0, 0.0066, -0.005, g0);
    const g = new THREE.Group(); g.position.y = 0.006; g0.add(g);
    // Korpus mit Sockel und Gesims
    add(rbox(0.078, 0.05, 0.044, 0.004), DESK, 0, 0.026, 0, g); add(rbox(0.086, 0.006, 0.05, 0.002), WOOD2, 0, 0.003, 0.0, g); add(rbox(0.084, 0.004, 0.049, 0.0015), WOOD2, 0, 0.0505, 0, g);
    // senkrechte Kanneluren auf der Vorderseite
    for (let k = 0; k < 7; k++) add(rbox(0.0062, 0.036, 0.003, 0.0012), WOOD2, -0.0315 + k * 0.0105, 0.028, 0.0228, g);
    // Emblem: Bronzering, Scheibe mit Menora und Ölzweigen
    {const em = canvasTex(256, 256, (c, w, h) => {c.fillStyle = '#1b2647'; c.beginPath(); c.arc(w / 2, h / 2, w / 2, 0, PI * 2); c.fill(); c.strokeStyle = '#d9b46e'; c.fillStyle = '#d9b46e'; c.lineCap = 'round';
        c.lineWidth = 9; c.beginPath(); c.moveTo(128, 70); c.lineTo(128, 170); c.stroke(); for (const r of [22, 42, 62]) {c.beginPath(); c.arc(128, 112, r, 0, PI); c.stroke();}
        for (const x of [66, 86, 106, 128, 150, 170, 190]) {c.beginPath(); c.moveTo(x, 70); c.lineTo(x, 112); c.stroke();} c.fillRect(104, 168, 48, 10); c.fillRect(96, 178, 64, 8);
        c.lineWidth = 5; for (const sx of [-1, 1]) {c.beginPath(); c.arc(128 + sx * 6, 120, 92, sx < 0 ? 0.62 * PI : 0.08 * PI, sx < 0 ? 0.92 * PI : 0.38 * PI); c.stroke();
          for (let i = 0; i < 6; i++) {const an = (sx < 0 ? 0.66 : 0.12) * PI + i * 0.045 * PI, x = 128 + sx * 6 + 92 * Math.cos(an), y = 120 + 92 * Math.sin(an); c.beginPath(); c.ellipse(x - sx * 8, y - 4, 9, 4, sx * 0.8, 0, PI * 2); c.fill();}}});
      add(new THREE.TorusGeometry(0.0118, 0.0011, 8, 40), BRASS, 0, 0.03, 0.0258, g); const d = add(new THREE.CircleGeometry(0.0118, 40), new THREE.MeshStandardMaterial({map: em, roughness: 0.5, metalness: 0.2}), 0, 0.03, 0.0262, g); d.castShadow = false;}
    // schräge Ablage mit vorderer Leiste, Mappe und zwei Blättern Manuskript
    const top = new THREE.Group(); top.position.set(0, 0.056, 0); top.rotation.x = -0.22; g.add(top);
    add(rbox(0.088, 0.006, 0.054, 0.002), DESK, 0, 0, 0, top); add(rbox(0.03, 0.004, 0.004, 0.0012), WOOD2, 0, 0.004, -0.025, top);   // Leiste nur unter dem Manuskript, die Unterarme liegen links und rechts davon
    add(rbox(0.032, 0.0016, 0.04, 0.0006), NAVY, 0, 0.0038, 0.002, top);
    add(new THREE.BoxGeometry(0.026, 0.0006, 0.034), mat(0xfbfaf6, 0.9), -0.002, 0.0049, 0.001, top).rotation.y = 0.07;
    add(new THREE.BoxGeometry(0.026, 0.0006, 0.034), mat(0xf3f0e8, 0.9), 0.002, 0.0056, 0.003, top).rotation.y = -0.05;
    // Leselampe aus Messing rechts vorne auf der Ablage, der Schirm bleibt seitlich (nie vor dem Gesicht)
    {const c = new THREE.QuadraticBezierCurve3(V3(0.037, 0.003, 0.019), V3(0.038, 0.026, 0.016), V3(0.031, 0.024, 0.004)); add(new THREE.TubeGeometry(c, 14, 0.0008, 6), BRASS, 0, 0, 0, top);
      add(new THREE.CylinderGeometry(0.003, 0.003, 0.0015, 12), BRASS, 0.037, 0.0035, 0.019, top); const sh = add(new THREE.CylinderGeometry(0.0018, 0.0042, 0.006, 14, 1, true), BRASS, 0.03, 0.0222, 0.003, top); sh.rotation.x = -0.45;}
    // Mikrofone: Fuß, Schwanenhals, Schaumstoffkappe, auf den Mund des Redners gerichtet
    const mk = mat(0x2a2d35, 0.45, 0.3), foam = mat(0x1d1f25, 1);
    for (const sx of [-1, 1]) {const c = new THREE.QuadraticBezierCurve3(V3(sx * 0.03, 0.062, 0.014), V3(sx * 0.029, 0.082, 0.01), V3(sx * 0.0175, 0.0785, -0.009));   // Köpfe seitlich unter dem Kinn, das Gesicht bleibt frei
      add(new THREE.CylinderGeometry(0.0032, 0.0036, 0.003, 12), mk, sx * 0.03, 0.0612, 0.014, g); add(new THREE.TubeGeometry(c, 18, 0.0009, 6), mk, 0, 0, 0, g);
      const h = add(new THREE.CapsuleGeometry(0.0026, 0.0045, 4, 10), foam, sx * 0.0163, 0.0778, -0.0135, g); h.rotation.x = 1.2; h.rotation.z = -sx * 0.45;}
    // seitliche Ablage rechts mit Wasserglas
    add(rbox(0.018, 0.003, 0.03, 0.001), WOOD2, 0.0475, 0.044, -0.006, g);
    {const gl = new THREE.MeshStandardMaterial({color: 0xe8f2f8, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.45}); const gs = add(new THREE.CylinderGeometry(0.0036, 0.003, 0.011, 16), gl, 0.0475, 0.051, -0.008, g); gs.castShadow = false;
      add(new THREE.CylinderGeometry(0.0031, 0.0028, 0.007, 16), new THREE.MeshStandardMaterial({color: 0xbfd9e6, roughness: 0.1, transparent: true, opacity: 0.6}), 0.0475, 0.049, -0.008, g).castShadow = false;}
    // Redner hinter dem Pult, Blick in den Saal (+z)
    const SUIT = mat(0x1f2638, 0.7), TROU = mat(0x1a2030, 0.7), SHOE = mat(0x15171c, 0.35), SKIN = mat(0xdcb393, 0.75), HAIR = mat(0x8e8a85, 0.95), EYE = mat(0x2a2420, 0.4), SHIRT = mat(0xf7f6f2, 0.8), TIE = mat(0x52688f, 0.6);
    const limb = (a, b, r, m) => {const d = b.clone().sub(a), o = add(new THREE.CapsuleGeometry(r, Math.max(0.0001, d.length() - 2 * r), 4, 10), m, 0, 0, 0, g); o.position.copy(a).add(b).multiplyScalar(0.5); o.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); return o;};
    const fz = -0.036;
    for (const sx of [-1, 1]) {add(rbox(0.0062, 0.0035, 0.012, 0.0015), SHOE, sx * 0.0046, 0.00175, fz + 0.002, g); limb(V3(sx * 0.0046, 0.004, fz), V3(sx * 0.0048, 0.034, fz), 0.0036, TROU);}
    {const t = add(new THREE.CylinderGeometry(0.0118, 0.0106, 0.034, 20), SUIT, 0, 0.051, fz, g); t.scale.set(1.25, 1, 0.78);
      const hem = add(new THREE.CylinderGeometry(0.0108, 0.0114, 0.006, 20), SUIT, 0, 0.036, fz, g); hem.scale.set(1.25, 1, 0.8);
      const sh = add(new THREE.CapsuleGeometry(0.0062, 0.017, 4, 10), SUIT, 0, 0.0655, fz - 0.0005, g); sh.rotation.z = PI / 2; sh.scale.set(1, 1, 0.85);}
    // Hemd, Krawatte und Revers auf der Vorderseite
    {const zf = fz + 0.0093, sv = add(new THREE.BoxGeometry(0.0072, 0.016, 0.001), SHIRT, 0, 0.0605, zf, g); sv.rotation.x = -0.12;
      const tie = add(new THREE.BoxGeometry(0.0026, 0.0145, 0.0012), TIE, 0, 0.0595, zf + 0.0009, g); tie.rotation.x = -0.12; add(new THREE.BoxGeometry(0.0034, 0.0026, 0.0016), TIE, 0, 0.0668, zf + 0.0002, g);
      for (const sx of [-1, 1]) {const l = add(new THREE.BoxGeometry(0.0034, 0.017, 0.0012), mat(0x171d2c, 0.6), sx * 0.0047, 0.0598, zf + 0.0006, g); l.rotation.z = sx * 0.28; l.rotation.x = -0.12;}
      add(new THREE.CylinderGeometry(0.0047, 0.0052, 0.003, 14), SHIRT, 0, 0.0705, fz + 0.0006, g);}
    // Arme: Schulter, Ellbogen leicht nach außen, Hände auf der Ablage
    for (const sx of [-1, 1]) {const S = V3(sx * 0.0158, 0.0645, fz), E = V3(sx * 0.021, 0.0548, -0.0345), Hd = V3(sx * 0.0205, 0.0572, -0.019);
      limb(S, E, 0.0034, SUIT); limb(E, Hd, 0.0031, SUIT); add(new THREE.CylinderGeometry(0.0027, 0.0027, 0.0016, 10), SHIRT, 0, 0, 0, g).position.copy(Hd.clone().lerp(E, 0.08));
      const hd = add(new THREE.SphereGeometry(0.0031, 12, 10), SKIN, Hd.x, Hd.y + 0.0004, Hd.z + 0.002, g); hd.scale.set(0.9, 0.62, 1.25);}
    // Hals, Kopf, Ohren, Nase, grauer Haarkranz (Glatze oben), keine Brille
    add(new THREE.CylinderGeometry(0.0042, 0.0046, 0.007, 12), SKIN, 0, 0.0735, fz, g);
    {const hz = fz + 0.0006, hy = 0.0838; const hd = add(new THREE.SphereGeometry(0.0094, 24, 18), SKIN, 0, hy, hz, g); hd.scale.set(0.95, 1.1, 1.0);
      const hr = add(new THREE.SphereGeometry(0.0098, 24, 18, PI - 0.22, PI + 0.44, 0.42 * PI, 0.28 * PI), HAIR, 0, hy, hz - 0.0003, g); hr.scale.set(0.97, 1.1, 1.0);
      for (const sx of [-1, 1]) {const e = add(new THREE.SphereGeometry(0.0022, 10, 8), SKIN, sx * 0.0095, hy - 0.0006, hz, g); e.scale.set(0.45, 1, 0.75);}
      const n = add(new THREE.ConeGeometry(0.0016, 0.0032, 8), SKIN, 0, hy - 0.0012, hz + 0.0097, g); n.rotation.x = PI / 2;
      // kleine dunkle Augen wie bei bemalten Modellfiguren
      if (!Q0.has('noeyes')) for (const sx of [-1, 1]) {const ey = add(new THREE.SphereGeometry(0.00075, 10, 8), EYE, sx * 0.0031, hy + 0.0009, hz + 0.0086, g); ey.scale.set(1, 1.15, 0.6);}}}
  add(new THREE.BoxGeometry(0.5, 0.11, 0.006), tmat(screen, 0.4), 0, PD + 0.11, HZ0 + 0.004);}
// Besuchertribünen links und rechts: drei Stufen mit Bänken und Besuchern, Glasbrüstung
{const fl = [], hd = []; const gl = new THREE.MeshStandardMaterial({color: 0xdfeaf0, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.3});
  for (const sx of [-1, 1]) {for (let j = 0; j < 3; j++) {const x = sx * (0.95 + j * 0.05), h = 0.018 * (j + 1); add(rbox(0.05, h, 1.0, 0.004), mat(PAL.stone2, 0.85), x, PD + h / 2, -0.5);
      for (let k = 0; k < 11; k++) if (R() < 0.62) {const z = -0.95 + k * 0.09; fl.push({p: [x, PD + h + 0.02, z], c: pick(PAL.figs)}); hd.push({p: [x, PD + h + 0.05, z]});}}
    const g = add(new THREE.BoxGeometry(0.004, 0.05, 1.0), gl, sx * 0.92, PD + 0.035, -0.5); g.castShadow = false;}
  inst(new THREE.CylinderGeometry(0.011, 0.014, 0.04, 10), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.8}), fl); inst(new THREE.SphereGeometry(0.009, 12, 8), mat(0xf3eee6, 0.8), hd);}

// ---------- Büros, Ausschusssäle und Lobby rund um den Saal ----------
{const IW = mat(0xf6f3ee, 0.9), dk = [], ch = [], mon = [], pot = [], plant = [];
  // vordere Zone: Lobby in der Mitte, Büros links und rechts
  for (const [x, z, w, d] of [[-0.5, 0.58, 0.012, 0.46], [0.5, 0.58, 0.012, 0.46], [-0.97, 0.58, 0.012, 0.46], [0.97, 0.58, 0.012, 0.46], [-1.43 + 0.47, 0.37, 0.94, 0.012], [1.43 - 0.47, 0.37, 0.94, 0.012]])
    add(new THREE.BoxGeometry(w, 0.1, d), IW, x, PD + 0.06, z);
  for (const x0 of [-1.4, -0.94, 0.53, 0.99]) for (let k = 0; k < 2; k++) {const x = x0 + 0.1 + k * 0.2, z = 0.5 + (k % 2) * 0.17;
    dk.push({p: [x, PD + 0.03, z]}); ch.push({p: [x, PD + 0.02, z + 0.055], c: 0x7f8796}); mon.push({p: [x, PD + 0.055, z - 0.015]});}
  for (const [x, z] of [[-1.36, 0.78], [-0.56, 0.42], [0.56, 0.42], [1.36, 0.78], [-0.42, 0.78], [0.42, 0.78]]) {pot.push({p: [x, PD + 0.018, z]}); plant.push({p: [x, PD + 0.05, z], s: 0.8 + R() * 0.4});}
  // Lobby: geschwungener Empfangstresen, Sofas, Teppich, Besucher
  add(arcGeo(0.16, 0.19, -0.7, 0.7, 0.04, 24), mat(PAL.stone2, 0.6), 0, PD + 0.01, 0.42);
  add(new THREE.CylinderGeometry(0.2, 0.2, 0.003, 40), mat(new THREE.Color(PAL.carpet).getHex(), 1), 0, PD + 0.012, 0.66);
  for (const sx of [-1, 1]) {add(rbox(0.05, 0.03, 0.16, 0.008), mat(PAL.accent, 0.8), sx * 0.33, PD + 0.025, 0.66); add(rbox(0.014, 0.05, 0.16, 0.006), mat(PAL.accent, 0.8), sx * 0.355, PD + 0.035, 0.66);}
  // seitliche Zonen: Ausschusssäle mit langen Tischen
  for (const sx of [-1, 1]) {
    for (const z0 of [-1.0, -0.45]) {add(new THREE.BoxGeometry(0.29, 0.1, 0.012), IW, sx * 1.29, PD + 0.06, z0 - 0.17);
      add(rbox(0.09, 0.03, 0.26, 0.006), DESK, sx * 1.29, PD + 0.03, z0 + 0.05);
      for (let k = 0; k < 4; k++) for (const s2 of [-1, 1]) ch.push({p: [sx * 1.29 + s2 * 0.065, PD + 0.02, z0 - 0.045 + k * 0.065], c: pick([0x8e97a6, PAL.accent])});}
    add(new THREE.BoxGeometry(0.29, 0.1, 0.012), IW, sx * 1.29, PD + 0.06, 0.1);}
  inst(rbox(0.14, 0.012, 0.07, 0.004), DESK, dk); inst(rbox(0.035, 0.035, 0.035, 0.008), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.7}), ch);
  inst(rbox(0.05, 0.03, 0.006, 0.002), mat(0x2e3240, 0.4), mon); inst(new THREE.CylinderGeometry(0.014, 0.011, 0.03, 12), mat(0xe8e2d8, 0.8), pot);
  inst(new THREE.IcosahedronGeometry(0.028, 1), mat(PAL.crown[1], 1), plant);}

// ---------- Draußen: Wasserbecken, Menora, Bäume, Hecken, Rosengarten, Laternen, Bänke ----------
{add(rbox(0.66, 0.02, 0.5, 0.006), STONE2, 0, 0.012, 1.72);
  const water = new THREE.MeshStandardMaterial({color: PAL.water, roughness: 0.08, metalness: 0.25}); add(new THREE.BoxGeometry(0.6, 0.004, 0.44), water, 0, 0.022, 1.72).castShadow = false;
  const jet = []; for (let i = 0; i < 7; i++) jet.push({p: [-0.24 + i * 0.08, 0.035, 1.72]}); inst(new THREE.CylinderGeometry(0.003, 0.006, 0.026, 8), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.2, transparent: true, opacity: 0.8}), jet, false);}
// Menora aus Bronze auf dem Rasen (sieben Arme)
{const br = new THREE.MeshStandardMaterial({color: 0x9a7448, roughness: 0.38, metalness: 0.7}), M0 = V3(-1.15, 0.018, 1.62);
  add(rbox(0.18, 0.05, 0.11, 0.01), STONE2, M0.x, M0.y + 0.025, M0.z); add(new THREE.CylinderGeometry(0.012, 0.016, 0.2, 12), br, M0.x, M0.y + 0.15, M0.z);
  for (let k = 1; k <= 3; k++) {const r0 = k * 0.042; const arc = new THREE.Mesh(new THREE.TorusGeometry(r0, 0.007, 8, 32, PI), br); arc.position.set(M0.x, M0.y + 0.25, M0.z); arc.rotation.z = PI; arc.castShadow = true; scene.add(arc);
    for (const sx of [-1, 1]) add(new THREE.CylinderGeometry(0.007, 0.007, 0.05, 8), br, M0.x + sx * r0, M0.y + 0.275, M0.z);}
  add(new THREE.CylinderGeometry(0.007, 0.007, 0.05, 8), br, M0.x, M0.y + 0.275, M0.z);}
// Bäume: Laubbäume, Oliven (breit, graugrün), Zypressen (schlank), Pinien (Schirm)
const trunks = [], crowns = [], olives = [], cyp = [], pines = [], pineT = [];
const decid = (x, z, s = 1) => {trunks.push({p: [x, 0.11 * s, z], s}); crowns.push({p: [x, 0.27 * s, z], s: [s * (0.9 + R() * 0.25), s * (1.05 + R() * 0.2), s * (0.9 + R() * 0.25)], r: R() * 3, c: pick(PAL.crown)});};
const olive = (x, z, s = 1) => {trunks.push({p: [x, 0.06 * s, z], s: [s * 1.3, s * 0.55, s * 1.3]}); olives.push({p: [x, 0.15 * s, z], s: [s * 1.2, s * 0.75, s * 1.15], r: R() * 3, c: pick(PAL.olive)});};
const cypress = (x, z, s = 1) => {const sy = s * (0.9 + R() * 0.25); cyp.push({p: [x, 0.2 * sy + 0.01, z], s: [s, sy, s], c: PAL.cypress});};
const pine = (x, z, s = 1) => {pineT.push({p: [x, 0.16 * s, z], s}); pines.push({p: [x, 0.33 * s, z], s: [s, s * 0.5, s], r: R() * 3, c: PAL.pine});};
// seitliche Alleen
for (let i = 0; i < 6; i++) {decid(-2.1, -1.2 + i * 0.44, 0.9 + R() * 0.15); decid(1.893, -1.2 + i * 0.44, 0.55);}
for (let i = 0; i < 5; i++) olive(-2.5 + (i % 2) * 0.25, -1.1 + i * 0.5, 0.95);
// hinten: Zypressenreihe und Pinien
for (let i = 0; i < 16; i++) cypress(-2.7 + i * 0.36, -2.18, 0.85 + R() * 0.2);
for (const x of [-2.3, -1.3, -0.2, 0.9, 2.0]) pine(x, -1.95 + R() * 0.1, 1.0);
// vorne neben dem Vorplatz: Oliven, Rosengarten, Zypressen an den Ecken
for (const sx of [-1, 1]) {for (let i = 0; i < 3; i++) olive(sx * (1.0 + i * 0.32), 2.08, 0.9); cypress(sx * 2.75, 1.35, 0.9);}
for (let i = 0; i < 3; i++) olive(2.2 + i * 0.22, 1.48 + (i % 2) * 0.06, 0.8);
// Rosenpark hinter der Straße
for (let i = 0; i < 9; i++) {(i % 3 === 1 ? pine : decid)(-2.6 + i * 0.65, 3.0, 0.8);}
const trunkM = mat(0x9c8f7c, 0.9);
inst(new THREE.CylinderGeometry(0.012, 0.016, 0.22, 8), trunkM, trunks); inst(new THREE.IcosahedronGeometry(0.12, 1), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 1, flatShading: true}), crowns);
inst(new THREE.IcosahedronGeometry(0.1, 1), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 1, flatShading: true}), olives);
inst(new THREE.ConeGeometry(0.045, 0.4, 10), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 1}), cyp);
inst(new THREE.CylinderGeometry(0.008, 0.012, 0.32, 8), trunkM, pineT); inst(new THREE.SphereGeometry(0.15, 16, 10), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 1, flatShading: true}), pines);
// Hecken und Rosenbeete
{const hm = mat(PAL.hedge, 1);
  for (const sx of [-1, 1]) {add(rbox(1.0, 0.04, 0.05, 0.015), hm, sx * 1.45, 0.038, 1.26); add(rbox(0.05, 0.04, 0.6, 0.015), hm, sx * 2.0, 0.038, 1.7);}
  const fl = []; for (const [cx, cz] of [[-1.55, 1.7], [-2.4, 1.72], [1.25, 1.75], [2.4, 1.85]]) {add(new THREE.CylinderGeometry(0.17, 0.17, 0.014, 32), mat(PAL.hedge, 1), cx, 0.022, cz).scale.set(1.3, 1, 0.75);
    for (let k = 0; k < 60; k++) {const a = R() * PI * 2, r = Math.sqrt(R()) * 0.15; fl.push({p: [cx + Math.cos(a) * r * 1.3, 0.036, cz + Math.sin(a) * r * 0.75], s: 1.0 + R() * 0.7, c: pick(PAL.flowers)});}}
  inst(new THREE.IcosahedronGeometry(0.012, 0), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.9}), fl);}
// Laternen, Bänke, Poller
{const pole = [], head = [], bench = [], bback = [], bol = [];
  for (let i = 0; i < 6; i++) {const z = 1.2 + i * 0.2; pole.push({p: [-0.84, 0.07, z]}); head.push({p: [-0.84, 0.142, z]}); pole.push({p: [0.84, 0.07, z]}); head.push({p: [0.84, 0.142, z]});}
  for (let i = 0; i < 14; i++) {const x = -2.7 + i * 0.42; pole.push({p: [x, 0.07, 2.73]}); head.push({p: [x, 0.142, 2.73]});}
  for (const [x, z, r] of [[-0.68, 1.45, PI / 2], [-0.68, 1.95, PI / 2], [0.68, 1.45, -PI / 2], [0.68, 1.95, -PI / 2], [-1.8, -0.6, PI / 2], [-1.8, 0.3, PI / 2]]) {
    bench.push({p: [x, 0.02, z], r}); bback.push({p: [x - Math.sin(r) * 0.012, 0.034, z - Math.cos(r) * 0.012], r});}
  for (let i = 0; i < 13; i++) bol.push({p: [-0.72 + i * 0.12, 0.018, 2.26]});
  inst(new THREE.CylinderGeometry(0.0035, 0.0045, 0.14, 6), mat(0x4a4f5a, 0.5, 0.4), pole); inst(rbox(0.016, 0.01, 0.016, 0.003), SKY === '2' ? new THREE.MeshStandardMaterial({color: 0xfff6df, emissive: 0xffc77a, emissiveIntensity: 2}) : mat(0xfff6df, 0.4), head);
  if (SKY === '2') for (const h of head) {const sp = glowSprite('255,200,120', 0.11, 0.9); sp.position.set(...h.p); scene.add(sp);}
  inst(rbox(0.09, 0.008, 0.026, 0.003), DESK, bench); inst(rbox(0.09, 0.022, 0.006, 0.002), DESK, bback); inst(new THREE.CylinderGeometry(0.008, 0.008, 0.032, 10), mat(0xe8e4dc, 0.6), bol);}
// Wachhäuschen mit Schranke an der Einfahrt zum Parkplatz
{add(rbox(0.09, 0.08, 0.08, 0.008), mat(0xf6f3ee, 0.8), 2.05, 0.058, 1.0); add(rbox(0.1, 0.012, 0.09, 0.004), mat(PAL.accent, 0.6), 2.05, 0.104, 1.0);
  add(new THREE.BoxGeometry(0.07, 0.03, 0.082), new THREE.MeshStandardMaterial({color: new THREE.Color(PAL.glass[0]), roughness: 0.2}), 2.05, 0.073, 1.0);
  const arm = canvasTex(256, 16, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#ffffff' : '#555b66'; g.fillRect(i * w / 8, 0, w / 8, h);}});
  add(new THREE.BoxGeometry(0.34, 0.008, 0.008), tmat(arm, 0.5), 2.29, 0.07, 0.93);}

// ---------- Autos, Bus, Fußgänger ----------
const traffic = [];
{const body = [], cab = [];
  const car = (x, z, r, c, L = 0.13) => {body.push({p: [x, 0.026, z], r, s: [L / 0.13, 1, 1], c}); cab.push({p: [x - Math.cos(r) * 0.006, 0.052, z + Math.sin(r) * 0.006], r, s: [L / 0.13, 1, 1]});};
  // Straße: zwei Spuren
  for (const [x, ln] of [[-2.4, 0], [-1.55, 0], [-0.35, 0], [1.05, 0], [2.0, 0], [-2.0, 1], [-0.95, 1], [0.5, 1], [1.7, 1]]) {traffic.push({i: body.length, x, z: ln ? 2.58 : 2.42, r: ln ? PI : 0, v: (ln ? -1 : 1) * (0.07 + R() * 0.03)}); car(x, ln ? 2.58 : 2.42, ln ? PI : 0, pick(PAL.cars));}
  // Parkplatz: zwei Reihen
  for (let k = 0; k < 12; k++) {const z = -1.354 + k * 0.1917; if (R() < 0.8) car(2.09, z, PI, pick(PAL.cars)); if (R() < 0.75) car(2.65, z, 0, pick(PAL.cars));}
  traffic.body = inst(rbox(0.13, 0.03, 0.06, 0.012), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.35, metalness: 0.1}), body);
  traffic.cab = inst(rbox(0.075, 0.026, 0.054, 0.01), new THREE.MeshStandardMaterial({color: new THREE.Color(PAL.glass[1]), roughness: 0.15, metalness: 0.3}), cab);
  // Bus
  traffic.bus = new THREE.Group(); traffic.bus.position.z = 2.58; scene.add(traffic.bus);
  add(rbox(0.36, 0.08, 0.07, 0.012), mat(0xf6f4ef, 0.4), 0.0, 0.05, 0, traffic.bus); add(new THREE.BoxGeometry(0.34, 0.025, 0.072), new THREE.MeshStandardMaterial({color: new THREE.Color(PAL.glass[1]), roughness: 0.15}), 0.0, 0.065, 0, traffic.bus);
  add(new THREE.BoxGeometry(0.36, 0.008, 0.071), mat(PAL.accent, 0.5), 0.0, 0.028, 0, traffic.bus);}
{const fb = [], fh = [];
  const fig = (x, z, y = 0) => {fb.push({p: [x, y + 0.03, z], c: pick(PAL.figs)}); fh.push({p: [x, y + 0.063, z]});};
  for (let i = 0; i < 26; i++) {let x, z; do {x = -0.75 + R() * 1.5; z = 1.18 + R() * 1.05;} while ((Math.abs(x) < 0.38 && z > 1.42 && z < 2.02) || (Math.abs(x) < 0.64 && z < 1.46) || (Math.abs(Math.abs(x) - 0.68) < 0.07 && Math.abs(z - 1.7) > 0.17)); fig(x, z);}
  for (let i = 0; i < 12; i++) fig(-2.8 + R() * 5.6, 2.7 + R() * 0.06);
  for (let i = 0; i < 6; i++) fig(-0.4 + R() * 0.8, BZ1 + 0.11 + R() * 0.04, PD);
  for (let i = 0; i < 7; i++) fig((R() - 0.5) * 0.5, 0.67 + R() * 0.07, PD);
  inst(new THREE.CylinderGeometry(0.01, 0.013, 0.045, 10), new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.8}), fb); inst(new THREE.SphereGeometry(0.0095, 12, 8), mat(0xf3eee6, 0.8), fh);}

// ---------- Himmel (2D-Canvas hinter dem 3D-Bild): Verlauf, Sonne, Wolken, Sterne ----------
const SKYDEF = {
  1: {stops: [[0, '#141d44'], [0.1, '#2b2f6c'], [0.17, '#6a4688'], [0.23, '#c4647c'], [0.28, '#f2946a'], [0.33, '#ffcb8c'], [1, '#ffe0ad']], top: '20,29,68', sun: [840, 590, 46, '255,214,150', 520],
    streaks: ['92,70,140', '196,96,128', '250,150,120', '255,196,150']},
  2: {stops: [[0, '#08122b'], [0.12, '#16295a'], [0.2, '#3a5796'], [0.27, '#8b8fbf'], [0.31, '#e2aab0'], [0.35, '#f6c8a6'], [1, '#f7d8bc']], top: '8,18,43', stars: true,
    streaks: ['40,58,112', '70,88,150', '150,130,180', '220,160,170']},
  3: {stops: [[0, '#1f63bd'], [0.12, '#3f86d8'], [0.24, '#86bdee'], [0.32, '#dcedfa'], [0.38, '#f6f3ec'], [1, '#f7f3ea']], top: '24,80,170', sun: [930, 150, 0, '255,250,225', 560], puffy: true}}[SKY];
let rs = 7; const SR = () => (rs = (rs * 16807) % 2147483647) / 2147483647;
const clouds = SKYDEF ? [...Array(SKYDEF.puffy ? 8 : 13)].map((_, i) => ({x: SR() * 1300 - 110, y: SKYDEF.puffy ? (i % 2 ? 50 + SR() * 70 : 520 + SR() * 90) : 110 + SR() * 520, w: SKYDEF.puffy ? 150 + SR() * 170 : 220 + SR() * 380,
  h: 14 + SR() * 34, v: 7 + SR() * 10, a: 0.35 + SR() * 0.45, blobs: [...Array(9)].map(() => [SR() - 0.5, SR() * 0.7, 0.35 + SR() * 0.4])})) : [];
const stars = [...Array(140)].map(() => [SR() * 1080, SR() * 420, 0.6 + SR() * 1.4, SR() * 6]);
let skyCv; if (SKYDEF) {skyCv = document.createElement('canvas'); skyCv.width = 1080; skyCv.height = 1920; skyCv.style.cssText = 'position:absolute;left:0;top:0'; document.body.insertBefore(skyCv, document.getElementById('gl'));}
function drawSky(t) {const g = skyCv.getContext('2d'), W = 1080, H = 1920, D = SKYDEF; g.filter = 'none';
  const gr = g.createLinearGradient(0, 0, 0, H); for (const [o, c] of D.stops) gr.addColorStop(o, c); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  if (D.stars) for (const [x, y, r, ph] of stars) {g.fillStyle = `rgba(255,255,255,${(0.25 + 0.35 * (1 - y / 420)) * (0.75 + 0.25 * Math.sin(t * 2 + ph))})`; g.beginPath(); g.arc(x, y, r, 0, PI * 2); g.fill();}
  if (D.sun) {const [sx, sy, sr, sc, gl] = D.sun, rg = g.createRadialGradient(sx, sy, 0, sx, sy, gl); rg.addColorStop(0, `rgba(${sc},.75)`); rg.addColorStop(0.25, `rgba(${sc},.3)`); rg.addColorStop(1, `rgba(${sc},0)`);
    g.fillStyle = rg; g.fillRect(0, 0, W, H); if (sr) {g.fillStyle = `rgba(${sc},1)`; g.beginPath(); g.arc(sx, sy, sr, 0, PI * 2); g.fill();}}
  for (const c of clouds) {const x = c.x + c.v * t;
    if (D.puffy) {g.filter = 'blur(4px)'; for (const [bx, by, br] of c.blobs) {const cx = x + bx * c.w, cy = c.y - by * c.w * 0.35, r = br * c.w * 0.45;
        const rg = g.createRadialGradient(cx, cy - r * 0.3, r * 0.1, cx, cy, r); rg.addColorStop(0, 'rgba(255,255,255,.95)'); rg.addColorStop(0.7, 'rgba(240,246,252,.85)'); rg.addColorStop(1, 'rgba(225,236,248,0)'); g.fillStyle = rg; g.beginPath(); g.arc(cx, cy, r, 0, PI * 2); g.fill();}
      g.fillStyle = 'rgba(180,200,225,.35)'; g.beginPath(); g.ellipse(x, c.y + c.w * 0.05, c.w * 0.5, c.w * 0.07, 0, 0, PI * 2); g.fill();}
    else {const k = Math.min(D.streaks.length - 1, Math.floor((c.y - 110) / 520 * D.streaks.length)); g.filter = 'blur(7px)'; g.fillStyle = `rgba(${D.streaks[k]},${c.a})`; g.beginPath(); g.ellipse(x, c.y, c.w / 2, c.h / 2, 0, 0, PI * 2); g.fill();
      g.filter = 'blur(3px)'; g.fillStyle = `rgba(255,230,200,${c.a * (D.sun ? 0.35 : 0.12)})`; g.beginPath(); g.ellipse(x, c.y + c.h * 0.25, c.w * 0.42, c.h * 0.18, 0, 0, PI * 2); g.fill();}}
  g.filter = 'none';}

// ---------- Verkehr (für Animationen)
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _p = new THREE.Vector3();
// Autos und Bus fahren endlos: am Rand des Sockels schrumpfen sie weg und tauchen auf der anderen Seite wieder auf (nichts springt sichtbar)
const wrapX = x => -2.75 + ((x + 2.75) % 5.5 + 5.5) % 5.5, edgeK = x => Math.min(1, Math.max(0, (2.75 - Math.abs(x)) / 0.2));
function moveCars(t) {for (const c of traffic) {const x = wrapX(c.x + c.v * t), k = Math.max(0.001, edgeK(x));
    for (const [im, dx, y] of [[traffic.body, 0, 0.026], [traffic.cab, -Math.cos(c.r) * 0.006, 0.052]]) {im.getMatrixAt(c.i, _m); _m.decompose(_p, _q, _s); _p.set(x + dx * k, y * k, c.z); _s.setScalar(k); _m.compose(_p, _q, _s); im.setMatrixAt(c.i, _m); im.instanceMatrix.needsUpdate = true;}}
  const bx = wrapX(-0.06 * t); traffic.bus.position.x = bx; traffic.bus.scale.setScalar(Math.max(0.001, edgeK(bx)));}
// Sitzfarben einzeln setzen (Index in der Reihenfolge von links nach rechts, wie seats)
const _c = new THREE.Color();
function setSeat(i, c) {_c.set(c); seatIM.setColorAt(i, _c); backIM.setColorAt(i, _c);}
function seatsDone() {seatIM.instanceColor.needsUpdate = true; backIM.instanceColor.needsUpdate = true;}
return {renderer, scene, cam, key, hemi, spot, PAL, SKYDEF, skyCv, drawSky, moveCars, seats, col, setSeat, seatsDone, hallC, rad, ROWS, DR, PHI, BX, BZ0, BZ1, HB, PD, govTable, LECT, HZ0, HZ1, flag};
}
