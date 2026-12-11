// Stil 1: weißes Architekturmodell des Reichstagsgebäudes auf Birkensperrholz, Dach über dem Plenarsaal abgenommen.
// Vier Ecktürme, Westportal mit sechs Säulen und „DEM DEUTSCHEN VOLKE“, gläserne Kuppel mit Spiegelkegel und Rampen.
// Im Saal sitzen die Fraktionen in ihren Farben (vom Präsidium aus links nach rechts: Linke, Grüne, SPD, CDU/CSU, AfD; ein Drittel der Sitze).
// Rot nur für die Markierungsnadel am Platz des Abgeordneten mit dem Ordnungsgeld (roter Faden). ?dof=1 schaltet die Tiefenunschärfe ein.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, boxPts, winDraw, prismGeo} from './common.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const Q = new URLSearchParams(location.search), DOF = Q.get('dof') === '1';
const {renderer, scene, cam, key} = setup({exposure: 0.95, env: 0.2, key: 4.0, hemi: 0.32, sky: 0xeef2ff, ground: 0x9a8c74, shadowR: 3, keyCol: 0xffe3c2});
key.position.set(-6, 7.5, 5.5); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -4.5, right: 4.5, top: 4.5, bottom: -4.5, far: 30});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.52, 60, w / 2, h * 0.52, h * 0.72);
  gr.addColorStop(0, '#f3f0ea'); gr.addColorStop(0.5, '#ddd7cc'); gr.addColorStop(1, '#a89f92'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const plaster = (c = 0xf4f2ee, r = 0.9) => new THREE.MeshStandardMaterial({color: c, roughness: r});
const W0 = plaster(0xf6f4f0), W1 = plaster(0xe9e6df), W2 = plaster(0xdedad2);
const acryl = new THREE.MeshPhysicalMaterial({color: 0xe8f0f4, roughness: 0.06, transmission: 0.9, thickness: 0.01, transparent: true, opacity: 0.3, depthWrite: false});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};

// ---------- Sockel aus Birkensperrholz, Rasen aus Filz, Wege ----------
const birch = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#dcc49c'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) {g.strokeStyle = `rgba(${150 + R() * 40},${110 + R() * 30},${70 + R() * 20},${0.05 + R() * 0.09})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (R() - 0.5) * 3); g.stroke();}}, {rep: [2, 1.4]});
const ply = canvasTex(256, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#d9c39c' : '#c9ae82'; g.fillRect(0, i * h / 8, w, h / 8);}}, {rep: [12, 1]});
const PX0 = -2.95, PX1 = 2.95, PZ0 = -2.35, PZ1 = 3.25, side = new THREE.MeshStandardMaterial({map: ply, roughness: 0.8}), top = new THREE.MeshStandardMaterial({map: birch, roughness: 0.75});
add(new THREE.BoxGeometry(PX1 - PX0, 0.18, PZ1 - PZ0), [side, side, top, side, side, side], 0, -0.09, (PZ0 + PZ1) / 2);
const sh = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), new THREE.ShadowMaterial({opacity: 0.18})); sh.rotation.x = -PI / 2; sh.position.y = -0.18; sh.receiveShadow = true; scene.add(sh);
const felt = plaster(0xbfd3a8, 1);
// Platz der Republik vor dem Westportal: zwei Rasenflächen, Weg in der Mitte
add(rbox(2.3, 0.016, 1.05, 0.006), felt, -1.42, 0.008, 2.5); add(rbox(2.3, 0.016, 1.05, 0.006), felt, 1.42, 0.008, 2.5);
add(rbox(PX1 - PX0 - 0.25, 0.008, 0.32, 0.003), plaster(0xf3efe7, 0.95), 0, 0.004, 1.88);
// Plakette an der Vorderkante
{const t = canvasTex(1400, 140, (g, w, h) => {g.fillStyle = '#efe9dd'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8f8676'; g.lineWidth = 4; g.strokeRect(10, 10, w - 20, h - 20);
  T(g, 'REICHSTAGSGEBÄUDE · BERLIN', w / 2, h / 2 + 3, '600 64px "Inter Tight"', '#4e483f');});
 const m = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.15), new THREE.MeshStandardMaterial({map: t, roughness: 0.6, metalness: 0.1})); m.position.set(0, -0.09, PZ1 + 0.002); scene.add(m);}

// ---------- Gebäude: Flügel um zwei Innenhöfe, Ecktürme, Portal ----------
const BX = 1.98, BZ = 1.5, WH = 0.62, WD = 0.34;
const facade = (cols, rows) => new THREE.MeshStandardMaterial({map: canvasTex(cols * 48, rows * 70, winDraw('#f5f3ef', '#cfcbc2', cols, rows, '#e6e2da')), roughness: 0.9});
const wing = (x0, x1, z0, z1, h = WH) => {const w = x1 - x0, d = z1 - z0, long = w > d, n = Math.round((long ? w : d) / 0.13);
  const fm = facade(n, 3), mats = [long ? W0 : fm, long ? W0 : fm, W1, W0, long ? fm : W0, long ? fm : W0];
  add(new THREE.BoxGeometry(w, h, d), mats, (x0 + x1) / 2, h / 2, (z0 + z1) / 2);
  add(new THREE.BoxGeometry(w + 0.03, 0.03, d + 0.03), W0, (x0 + x1) / 2, h + 0.015, (z0 + z1) / 2);
  add(new THREE.BoxGeometry(w + 0.02, 0.05, d + 0.02), W2, (x0 + x1) / 2, 0.025, (z0 + z1) / 2);};
wing(-BX, BX, BZ - WD, BZ); wing(-BX, BX, -BZ, -BZ + WD);
wing(-BX, -BX + WD, -BZ + WD, BZ - WD); wing(BX - WD, BX, -BZ + WD, BZ - WD);
// Querflügel zwischen Innenhöfen und Plenarsaal (niedriger)
const HXS = 1.22; wing(-HXS - 0.12, -HXS, -BZ + WD, BZ - WD, 0.5); wing(HXS, HXS + 0.12, -BZ + WD, BZ - WD, 0.5);
// Innenhöfe: heller Kies
for (const s of [-1, 1]) add(new THREE.BoxGeometry(BX - WD - HXS - 0.12 - 0.02, 0.012, 2 * (BZ - WD) - 0.02), plaster(0xe4dfd4, 1), s * ((BX - WD + HXS + 0.12) / 2), 0.006, 0);
// Ecktürme mit Gesims und kleinen Ecktürmchen
for (const sx of [-1, 1]) for (const sz of [-1, 1]) {const x = sx * (BX - 0.22), z = sz * (BZ - 0.22);
  add(new THREE.BoxGeometry(0.5, 0.86, 0.5), [facade(3, 4), facade(3, 4), W1, W0, facade(3, 4), facade(3, 4)], x, 0.43, z);
  add(new THREE.BoxGeometry(0.55, 0.04, 0.55), W0, x, 0.88, z); add(new THREE.BoxGeometry(0.46, 0.06, 0.46), W1, x, 0.93, z);
  for (const ax of [-1, 1]) for (const az of [-1, 1]) add(new THREE.CylinderGeometry(0.028, 0.028, 0.1, 12), W0, x + ax * 0.22, 0.95, z + az * 0.22);}
// Westportal: Treppe, Podest, sechs Säulen, Gebälk mit Inschrift, Giebel
const PW = 1.45, PZf = BZ + 0.3;
for (let i = 0; i < 4; i++) add(new THREE.BoxGeometry(PW + 0.3 - i * 0.04, 0.025, 0.12), W0, 0, 0.0125 + i * 0.025, PZf + 0.18 - i * 0.05);
add(new THREE.BoxGeometry(PW + 0.1, 0.1, 0.34), W1, 0, 0.05, BZ + 0.16);
for (let i = 0; i < 6; i++) {const x = -PW / 2 + 0.1 + i * (PW - 0.2) / 5; add(new THREE.CylinderGeometry(0.04, 0.045, 0.5, 20), W0, x, 0.35, PZf - 0.04);
  add(new THREE.BoxGeometry(0.1, 0.03, 0.1), W0, x, 0.115, PZf - 0.04); add(new THREE.BoxGeometry(0.1, 0.03, 0.1), W0, x, 0.615, PZf - 0.04);}
{const frieze = canvasTex(1600, 160, (g, w, h) => {g.fillStyle = '#f2efe9'; g.fillRect(0, 0, w, h); T(g, 'DEM DEUTSCHEN VOLKE', w / 2, h / 2 + 4, '600 92px "Inter Tight"', '#8e877b');});
 add(new THREE.BoxGeometry(PW + 0.06, 0.1, 0.36), [W0, W0, W0, W0, new THREE.MeshStandardMaterial({map: frieze, roughness: 0.9}), W0], 0, 0.68, BZ + 0.15);
 const ped = add(prismGeo(PW + 0.08, 0.2, 0.36), W0, 0, 0.73, BZ + 0.15);}
// Glaskuppel über dem Saal: Ringbalken, Rippen, Glas, Spiegelkegel, zwei Rampen
const DY = WH + 0.02, DR = 0.64, DH = 0.6;
const prof = []; for (let i = 0; i <= 24; i++) {const u = i / 24; prof.push(new THREE.Vector2(DR * Math.sqrt(Math.max(0, 1 - u * u * 0.94)) * (1 - 0.08 * u), u * DH));}
const glass = new THREE.Mesh(new THREE.LatheGeometry(prof, 64), new THREE.MeshPhysicalMaterial({color: 0xeaf2f6, roughness: 0.05, transmission: 0.95, thickness: 0.005, transparent: true, opacity: 0.07, side: THREE.DoubleSide, depthWrite: false}));
glass.position.y = DY; scene.add(glass);
const steel = plaster(0xf8f8f6, 0.5), ribPt = (u, a, r0 = 1) => {const p = prof[Math.round(u * 24)]; return V3(Math.cos(a) * p.x * r0, DY + p.y, Math.sin(a) * p.x * r0);};
for (let k = 0; k < 14; k++) {const a = k / 14 * PI * 2, pts = []; for (let i = 0; i <= 24; i++) pts.push(ribPt(i / 24, a)); add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.0045, 6), steel, 0, 0, 0);}
for (let i = 8; i < 24; i += 8) {const p = prof[i]; const r = add(new THREE.TorusGeometry(p.x, 0.004, 6, 96), steel, 0, DY + p.y, 0); r.rotation.x = PI / 2;}
{const top = add(new THREE.TorusGeometry(prof[24].x + 0.01, 0.012, 8, 64), steel, 0, DY + DH, 0); top.rotation.x = PI / 2;
 const ring = add(new THREE.TorusGeometry(DR + 0.02, 0.022, 10, 96), W0, 0, DY, 0); ring.rotation.x = PI / 2;
 for (const [x, z, w, d] of [[0, -0.97, 0.06, 0.6], [0, 0.97, 0.06, 0.6]]) add(new THREE.BoxGeometry(w, 0.04, d), W0, x * (x ? 0.98 : 1), DY, z);}
{const cone = new THREE.Mesh(new THREE.LatheGeometry([new THREE.Vector2(0.02, 0), new THREE.Vector2(0.06, 0.12), new THREE.Vector2(0.16, 0.3), new THREE.Vector2(0.26, 0.48)], 48),
  new THREE.MeshStandardMaterial({color: 0xdfe4e8, roughness: 0.15, metalness: 0.85})); cone.position.y = DY - 0.02; cone.castShadow = true; scene.add(cone);}
for (const off of [0, PI]) {const pts = []; for (let i = 0; i <= 120; i++) {const u = 0.08 + i / 120 * 0.8, a = off + u * PI * 4.2, p = prof[Math.round(u * 24)]; pts.push(V3(Math.cos(a) * (p.x - 0.07), DY + u * DH * 0.98, Math.sin(a) * (p.x - 0.07)));}
  add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 300, 0.006, 6), W0, 0, 0, 0);}

// ---------- Plenarsaal (offen, Wände aus Acrylglas) ----------
const SX = HXS, SZ0 = -BZ + WD, SZ1 = BZ - WD;
add(new THREE.BoxGeometry(2 * SX, 0.02, SZ1 - SZ0), plaster(0xc9d2de, 0.95), 0, 0.01, (SZ0 + SZ1) / 2);
// Rückwand mit Adler-Fläche (abstrakt, ohne Wappen) und Präsidium
add(new THREE.BoxGeometry(1.0, 0.42, 0.03), W2, 0, 0.23, SZ0 + 0.03);
add(rbox(0.62, 0.13, 0.13, 0.01), W0, 0, 0.065, SZ0 + 0.16); add(rbox(0.66, 0.02, 0.16, 0.006), plaster(0xffffff, 0.8), 0, 0.14, SZ0 + 0.16);
// Regierungsbank und Bundesratsbank links und rechts vom Präsidium
for (const s of [-1, 1]) {add(rbox(0.6, 0.07, 0.11, 0.01), W0, s * 0.68, 0.035, SZ0 + 0.2); add(rbox(0.62, 0.015, 0.13, 0.005), plaster(0xffffff, 0.8), s * 0.68, 0.078, SZ0 + 0.2);}
// Rednerpult
add(rbox(0.14, 0.1, 0.08, 0.01), W0, 0, 0.05, SZ0 + 0.36); add(rbox(0.16, 0.012, 0.09, 0.004), plaster(0xffffff, 0.8), 0, 0.105, SZ0 + 0.36);
// Maßstabsfiguren: Präsidium (drei), Rednerin, Regierungsbank
const fig = (x, z, ry = 0, s = 1, m = W0) => {const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; g.scale.setScalar(s);
  add(new THREE.CapsuleGeometry(0.016, 0.05, 4, 10), m, 0, 0.055, 0, g); add(new THREE.SphereGeometry(0.014, 14, 10), m, 0, 0.11, 0, g); scene.add(g); return g;};
for (const x of [-0.18, 0, 0.18]) fig(x, SZ0 + 0.09, 0, 1).position.y = 0.05;
fig(0, SZ0 + 0.43, PI); for (let i = 0; i < 5; i++) fig(-0.88 + i * 0.1, SZ0 + 0.14, 0, 0.9);
// Sitzreihen: Ellipsenbögen um das Rednerpult, steigen nach hinten an. Fraktionen als Keile nach Sitzanteil.
const PARTIES = [['AfD', 152, 0x2f8fd8], ['CDU/CSU', 208, 0x3c3d45], ['SPD', 121, 0xc9614f], ['Grüne', 85, 0x5aa83f], ['Linke', 64, 0xb84a8e]];
const TOT = PARTIES.reduce((a, p) => a + p[1], 0), CZ = SZ0 + 0.36, EZ = 1.12, A0 = -PI * 0.44, A1 = PI * 0.44;
const seatGeo = rbox(0.044, 0.034, 0.038, 0.007), backGeo = rbox(0.044, 0.05, 0.01, 0.003);
const seats = [], cols = [];
for (let r = 0; r < 8; r++) {const rad = 0.38 + r * 0.1, y = 0.02 + r * 0.016, arc = (A1 - A0) * rad * 1.06, n = Math.floor(arc / 0.06);
  for (let i = 0; i < n; i++) {const u = (i + 0.5) / n, a = A0 + (A1 - A0) * u;
    let acc = 0, col = PARTIES[0][2]; for (const p of PARTIES) {acc += p[1] / TOT; if (u <= acc) {col = p[2]; break;}}
    seats.push({x: Math.sin(a) * rad, z: CZ + Math.cos(a) * rad * EZ, y, a, r, u}); cols.push(col);}
  // Pultstreifen vor jeder Reihe
  const ring = new THREE.Mesh(new THREE.RingGeometry(rad - 0.042, rad - 0.028, 96, 1, PI / 2 - A1, A1 - A0), plaster(0xffffff, 0.8)); ring.rotation.x = -PI / 2; ring.scale.y = EZ; ring.position.set(0, y + 0.034, CZ); ring.receiveShadow = true; scene.add(ring);
  const step = new THREE.Mesh(new THREE.RingGeometry(rad - 0.05, rad + 0.05, 96, 1, PI / 2 - A1, A1 - A0), plaster(0xd6dde6, 0.95)); step.rotation.x = -PI / 2; step.scale.y = EZ; step.position.set(0, y, CZ); step.receiveShadow = true; scene.add(step);}
const imSeat = new THREE.InstancedMesh(seatGeo, plaster(0xffffff, 0.7), seats.length), imBack = new THREE.InstancedMesh(backGeo, plaster(0xffffff, 0.7), seats.length);
const M = new THREE.Matrix4(), Qt = new THREE.Quaternion(), S1 = V3(1, 1, 1), C = new THREE.Color();
// Platz mit dem Ordnungsgeld: Reihe 5, im Keil der Linken (vom Saal aus rechts)
const hot = seats.reduce((b, s, i) => (s.r === 4 && s.u > 0.93 && s.u < 0.97 && b < 0 ? i : b), -1);
seats.forEach((s, i) => {const ang = Math.atan2(s.x, (s.z - CZ) / EZ); Qt.setFromAxisAngle(V3(0, 1, 0), ang);
  M.compose(V3(s.x, s.y + 0.017, s.z), Qt, S1); imSeat.setMatrixAt(i, M);
  const bk = V3(0, 0.042, 0.02).applyQuaternion(Qt); M.compose(V3(s.x + bk.x, s.y + bk.y, s.z + bk.z), Qt, S1); imBack.setMatrixAt(i, M);
  C.set(i === hot ? RED : cols[i]); imSeat.setColorAt(i, C); imBack.setColorAt(i, C);});
imSeat.castShadow = imSeat.receiveShadow = imBack.castShadow = imBack.receiveShadow = true; scene.add(imSeat, imBack);
// Markierungsnadel über dem Platz (roter Faden)
const HP = seats[hot]; {const red = new THREE.MeshStandardMaterial({color: RED, roughness: 0.35, emissive: RED, emissiveIntensity: 0.12});
  add(new THREE.CylinderGeometry(0.005, 0.005, 0.5, 8), plaster(0xd9d9d9, 0.3), HP.x, HP.y + 0.27, HP.z); add(new THREE.SphereGeometry(0.05, 24, 16), red, HP.x, HP.y + 0.54, HP.z);}
// Wände des Saals aus Acrylglas mit schlanken Pfosten
for (const [x0, z0, x1, z1] of [[-SX, SZ0, -SX, SZ1], [SX, SZ0, SX, SZ1], [-SX, SZ1, SX, SZ1]]) {const L = Math.hypot(x1 - x0, z1 - z0), ry = Math.atan2(-(z1 - z0), x1 - x0);
  const a = new THREE.Mesh(new THREE.BoxGeometry(L, 0.5, 0.008), acryl); a.position.set((x0 + x1) / 2, 0.27, (z0 + z1) / 2); a.rotation.y = ry; scene.add(a);
  for (let i = 0, n = Math.round(L / 0.25); i <= n; i++) {const u = i / n; add(new THREE.BoxGeometry(0.018, 0.5, 0.018), W0, x0 + (x1 - x0) * u, 0.27, z0 + (z1 - z0) * u);}}
// Bäume und Besucher auf dem Platz
const tree = (x, z, s = 1) => {add(new THREE.CylinderGeometry(0.012 * s, 0.016 * s, 0.22 * s, 8), plaster(0x9c8f7c), x, 0.11 * s, z);
  const c = add(new THREE.IcosahedronGeometry(0.12 * s, 1), plaster(0xb7cba2, 1), x, 0.28 * s, z); c.scale.y = 1.2; c.rotation.y = R() * 3;};
for (let i = 0; i < 5; i++) {tree(-2.5 + i * 0.16, 2.95 - (i % 2) * 0.12, 0.9); tree(2.5 - i * 0.16, 2.95 - (i % 2) * 0.12, 0.9);}
for (const [x, z] of [[-2.6, -1.9], [-2.6, -0.6], [-2.6, 0.7], [2.6, -1.9], [2.6, -0.6], [2.6, 0.7]]) tree(x, z, 1.05);
for (const [x, z, ry] of [[-0.35, 2.15, 0.3], [-0.2, 2.25, -0.4], [0.42, 2.05, 2.8], [0.6, 2.35, 1.4], [-1.2, 1.95, 1.0], [1.35, 1.98, -1.2], [-0.05, 2.6, 0.1]]) fig(x, z, ry, 1.6);

// ---------- Kamera und Bild ----------
scene.traverse(o => {if (o.isMesh && o.material !== acryl && !o.material.transparent) {o.castShadow = true; o.receiveShadow = true;}});
fitCam(cam, [...boxPts(-BX - 0.05, BX + 0.05, 0, 0.9, -BZ, BZ + 0.45), V3(0, DY + DH, 0)], -12, 52, {x0: 30, x1: 1050, y0: 540, y1: 1360});
await overlay('light', '240,238,233');
if (!DOF) {renderer.render(scene, cam); window.ready = true;} else {
  const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1080, 1920, {samples: 4, type: THREE.HalfFloatType}));
  comp.addPass(new RenderPass(scene, cam));
  const fd = V3(HP.x, HP.y, HP.z).applyMatrix4(cam.matrixWorldInverse).z * -1; comp.addPass(new BokehPass(scene, cam, {focus: fd, aperture: 0.0006, maxblur: 0.003}));
  comp.addPass(new OutputPass()); comp.render(); window.ready = true;}
window.PROJ = (x, y, z) => {const q = V3(x, y, z).project(cam); return [(q.x + 1) / 2 * 1080, (1 - q.y) / 2 * 1920];};
window.HOT = () => window.PROJ(HP.x, HP.y + 0.54, HP.z);
