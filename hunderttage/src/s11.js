// Stil 1, überarbeitet: weißes Architekturmodell auf Birkensperrholz mit fünf Stationen in einer Reihe (wie im Szenenplan).
// 1 Landtag als aufgeschnittenes Gebäude (Pfeiler mit Acrylglas, Besuchertribüne, Regierungsbank, Maßstabsfiguren), 2 Programmtafel mit rotem Stift,
// 3 Staatskanzlei mit Ministerien und Ausschusstisch, 4 Haushalt mit Waage und Koffer, 5 Funkturm und Wegweiser zum Bund. Blau nur für die 39 AfD-Sitze.
// ?v=w zeigt das ganze Modell, ?dof=0 schaltet die Tiefenunschärfe aus.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, rbox, boxPts, winDraw} from './common.js';
import {buildHall, listDraw, calDraw} from './hc.js';
import {AFD, AFDS, label, pen, figure} from './x.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const Q = new URLSearchParams(location.search), WIDE = Q.get('v') === 'w', STN = Q.get('v') === 's', DOF = Q.get('dof') === '1';
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.92, env: 0.18, key: 4.2, hemi: 0.3, sky: 0xeef2ff, ground: 0x9a8c74, shadowR: 3, keyCol: 0xffe1bd});
key.position.set(-7, 6.5, 4.5); key.target.position.set(5.5, 0, -0.8); Object.assign(key.shadow.camera, {left: -10, right: 10, top: 6, bottom: -6, far: 40});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.5, 60, w / 2, h * 0.5, h * 0.72);
  gr.addColorStop(0, '#f2efe9'); gr.addColorStop(0.5, '#dcd6cb'); gr.addColorStop(1, '#a9a093'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const plaster = (c = 0xf4f2ee, r = 0.9) => new THREE.MeshStandardMaterial({color: c, roughness: r});
const W0 = plaster(0xf6f4f0), W1 = plaster(0xeceae4), acryl = new THREE.MeshPhysicalMaterial({color: 0xe8f0f4, roughness: 0.08, transmission: 0.85, thickness: 0.02, transparent: true, opacity: 0.45});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
// Sockel aus Birkensperrholz mit sichtbaren Schichten an der Kante
const birch = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#dcc49c'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) {g.strokeStyle = `rgba(${150 + R() * 40},${110 + R() * 30},${70 + R() * 20},${0.05 + R() * 0.09})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (R() - 0.5) * 3); g.stroke();}}, {rep: [4, 1.2]});
const ply = canvasTex(256, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#d9c39c' : '#c9ae82'; g.fillRect(0, i * h / 8, w, h / 8);}}, {rep: [30, 1]});
const PX0 = -3.1, PX1 = 13.4, PZ0 = -4.0, PZ1 = 1.75, side = new THREE.MeshStandardMaterial({map: ply, roughness: 0.8}), top = new THREE.MeshStandardMaterial({map: birch, roughness: 0.75});
add(new THREE.BoxGeometry(PX1 - PX0, 0.18, PZ1 - PZ0), [side, side, top, side, side, side], (PX0 + PX1) / 2, -0.09, (PZ0 + PZ1) / 2);
// Rasenflächen aus Filz zwischen den Stationen und ein heller Weg vorne
for (const [x0, x1, z0, z1] of [[2.95, 4.1, -3.8, 0.75], [6.65, 7.3, -3.8, 0.75], [10.1, 10.85, -3.8, 0.75]]) add(rbox(x1 - x0, 0.014, z1 - z0, 0.006), plaster(0xc6d1b6, 1), (x0 + x1) / 2, 0.007, (z0 + z1) / 2);
add(rbox(PX1 - PX0 - 0.3, 0.01, 0.62, 0.004), plaster(0xf5f2ec, 0.95), (PX0 + PX1) / 2, 0.005, 1.38);
const sh = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), new THREE.ShadowMaterial({opacity: 0.18})); sh.rotation.x = -PI / 2; sh.position.y = -0.18; sh.receiveShadow = true; scene.add(sh);
const floorLabel = (s, x, z = 1.38, wd = 1.6) => {const l = label(s, '#4a4640', wd, {ar: 9}); l.rotation.x = -PI / 2; l.position.set(x, 0.012, z); scene.add(l); return l;};
const tree = (x, z, s = 1) => {add(new THREE.CylinderGeometry(0.014 * s, 0.02 * s, 0.3 * s, 8), plaster(0x9c8f7c), x, 0.15 * s, z);
  const c = add(new THREE.IcosahedronGeometry(0.15 * s, 1), plaster(0xb9c8a6, 1), x, 0.36 * s, z); c.scale.y = 1.25; c.rotation.y = R() * 3;};
const people = []; const person = (x, z, ry = 0, s = 0.42) => {const f = figure(W0, W0, 0); f.position.set(x, 0, z); f.rotation.y = ry; f.scale.setScalar(s); scene.add(f); people.push(f); return f;};

// ---------- Station 1: Landtag ----------
const P = {plinth: false, faceShadow: false, step: plaster(0xf2f0eb), desk: plaster(0xffffff, 0.85), seatA: plaster(AFD, 0.6), seatB: plaster(0xfbfaf7), presid: plaster(0xeeebe5),
  boardFrame: W0, boardMat: t => new THREE.MeshBasicMaterial({map: t}), boardC: {bg: '#fff', ink: '#000', box: '#000', line: '#000'},
  calBody: W0, calMat: t => new THREE.MeshBasicMaterial({map: t}), calC: {bg: '#fff', top: '#000', topInk: '#fff', ink: '#000'}, pen: W0, labelCol: '#000', labelMat: t => new THREE.MeshBasicMaterial({map: t})};
const hall = buildHall(scene, P); hall.board.visible = hall.cal.visible = false; hall.root.traverse(o => {if (o.userData.noEdge) o.visible = false;});
// Hülle: Pfeiler mit Acrylglas, oben ein Gurt; vorne offen
const HX = 2.68, HZ0 = -2.78, HZ1 = 1.0, HH = 0.62;
const wall = (x0, z0, x1, z1) => {const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 0.36), ry = Math.atan2(-(z1 - z0), x1 - x0);
  for (let i = 0; i <= n; i++) {const u = i / n; const p = add(new THREE.BoxGeometry(0.07, HH, 0.07), W0, x0 + (x1 - x0) * u, HH / 2, z0 + (z1 - z0) * u); p.rotation.y = ry;}
  const g = add(new THREE.BoxGeometry(L + 0.07, 0.06, 0.09), W0, (x0 + x1) / 2, HH + 0.03, (z0 + z1) / 2); g.rotation.y = ry;
  const s = add(new THREE.BoxGeometry(L, 0.05, 0.09), W1, (x0 + x1) / 2, 0.025, (z0 + z1) / 2); s.rotation.y = ry;
  const a = new THREE.Mesh(new THREE.BoxGeometry(L, HH - 0.05, 0.012), acryl); a.position.set((x0 + x1) / 2, HH / 2 + 0.02, (z0 + z1) / 2); a.rotation.y = ry; scene.add(a);};
wall(-HX, HZ0, HX, HZ0); wall(-HX, HZ0, -HX, HZ1); wall(HX, HZ0, HX, HZ1);
// Besuchertribüne an der Rückwand mit Geländer und Figuren
add(new THREE.BoxGeometry(2 * HX - 0.2, 0.22, 0.3), W1, 0, 0.11, HZ0 + 0.2);
const rail = new THREE.Mesh(new THREE.BoxGeometry(2 * HX - 0.2, 0.08, 0.01), acryl); rail.position.set(0, 0.26, HZ0 + 0.35); scene.add(rail);
for (let i = 0; i < 9; i++) {const f = person(-2.1 + i * 0.52 + (R() - 0.5) * 0.12, HZ0 + 0.2, 0, 0.32); f.position.y = 0.22;}
// Regierungsbank links vorn, zum Saal gerichtet
add(rbox(0.95, 0.06, 0.22, 0.015), W1, -1.45, 0.03, 0.5); add(rbox(0.95, 0.03, 0.1, 0.008), plaster(0xffffff, 0.85), -1.45, 0.1, 0.42);
for (let i = 0; i < 8; i++) {const x = -1.85 + i * 0.115; add(rbox(0.085, 0.028, 0.075, 0.01), W0, x, 0.095, 0.52); add(rbox(0.085, 0.085, 0.02, 0.008), W0, x, 0.135, 0.565);}
// Figur am Rednerpult, ein paar Besucher vor dem Saal
person(0, 0.4, PI, 0.42); person(-2.3, 1.45, 0.4); person(-2.05, 1.55, -0.5); person(2.4, 1.5, 0.2); person(3.5, 1.3, 1.4); person(6.9, 1.5, -1.2); person(7.1, 1.35, 1.9); person(9.9, 1.45, 1.3); person(10.6, 1.5, -0.4);
floorLabel('Andere Fraktionen · 44', -1.25, 1.3, 2.0); const la = label('AfD · 39', AFDS, 1.4, {ar: 7}); la.rotation.x = -PI / 2; la.position.set(1.45, 0.012, 1.3); scene.add(la);

// ---------- Station 2: Programmtafel ----------
const S2 = 0.95;
const bd = new THREE.Group(); bd.position.set(S2, 0.3, -3.45); bd.rotation.x = -0.12; bd.scale.setScalar(0.92); scene.add(bd);
add(rbox(1.5, 1.92, 0.05, 0.02), W0, 0, 1.12, 0, bd);
const bf = new THREE.Mesh(new THREE.PlaneGeometry(1.44, 1.84), new THREE.MeshStandardMaterial({map: canvasTex(1024, 1300, listDraw({bg: '#fbfaf7', ink: '#2a2a30', box: '#4a4a52', line: 'rgba(0,0,0,.08)'})), roughness: 0.9}));
bf.position.set(0, 1.12, 0.027); bd.add(bf);
for (const x of [-0.6, 0.6]) {add(rbox(0.05, 1.5, 0.05, 0.01), W1, x, 0.45, -0.05, bd);}
add(rbox(1.5, 0.04, 0.13, 0.012), W0, 0, 0.15, 0.06, bd);
const rp = pen(new THREE.MeshStandardMaterial({color: 0xE01E2B, roughness: 0.4}), plaster(0x222222, 0.5)); rp.position.set(0.3, 0.195, 0.08); rp.rotation.z = 0.05; bd.add(rp);
{add(rbox(0.86, 0.5, 0.4, 0.02), W1, -1.45, 0.25, -3.3); const c = new THREE.Group(); c.position.set(-1.45, 0.5, -3.3); c.rotation.set(-0.2, 0.12, 0); scene.add(c);
 add(rbox(0.78, 0.92, 0.22, 0.03), W0, 0, 0.46, 0, c);
 const f = new THREE.Mesh(new THREE.PlaneGeometry(0.74, 0.87), new THREE.MeshStandardMaterial({map: canvasTex(700, 820, calDraw({bg: '#fbfaf7', top: AFDS, topInk: '#ffffff', ink: '#2a2a30', ring: '#c9c3b8'})), roughness: 0.9}));
 f.position.set(0, 0.46, 0.111); c.add(f);}

// ---------- Station 3: Staatskanzlei, Ministerien, Ausschuss ----------
const S3 = 5.4, wt = canvasTex(512, 256, winDraw('#f6f4f0', '#dedad2', 8, 3), {}), wt2 = canvasTex(256, 256, winDraw('#f6f4f0', '#dedad2', 3, 4));
const sk = add(rbox(2.1, 0.62, 0.8, 0.02), [W0], S3, 0.31, -2.2); sk.material = [new THREE.MeshStandardMaterial({map: wt, roughness: 0.9})];
add(rbox(2.2, 0.05, 0.9, 0.015), W1, S3, 0.645, -2.2);
for (let i = 0; i < 6; i++) add(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 14), W0, S3 - 0.6 + i * 0.24, 0.25, -1.72);
add(rbox(1.5, 0.04, 0.2, 0.01), W1, S3, 0.52, -1.7);
{const t = label('STAATSKANZLEI', '#4a4640', 0.9, {ar: 9}); t.position.set(S3, 0.72, -2.2); t.rotation.x = -0.6; scene.add(t);}
for (let i = 0; i < 8; i++) {const x = S3 - 0.94 + i * 0.27, m = add(rbox(0.21, 0.34, 0.24, 0.012), new THREE.MeshStandardMaterial({map: wt2, roughness: 0.9}), x, 0.17, -0.95);
  add(rbox(0.23, 0.025, 0.26, 0.008), W1, x, 0.352, -0.95);}
add(rbox(0.8, 0.035, 0.34, 0.012), plaster(0xffffff, 0.85), S3, 0.13, 0.25);
for (const [x, z] of [[-0.3, 0.25], [0.3, 0.25]]) add(new THREE.BoxGeometry(0.04, 0.11, 0.28), W1, S3 + x, 0.055, z);
for (let i = 0; i < 4; i++) for (const s of [-1, 1]) {const x = S3 - 0.3 + i * 0.2, z = 0.25 + s * 0.26; add(rbox(0.085, 0.028, 0.075, 0.01), W0, x, 0.06, z); add(rbox(0.085, 0.085, 0.02, 0.008), W0, x, 0.1, z + s * 0.045);}
{const lp = new THREE.Group(); lp.position.set(S3 + 0.15, 0.155, 0.25); lp.rotation.y = 0.6; scene.add(lp);
 const r = add(new THREE.TorusGeometry(0.06, 0.012, 12, 32), plaster(0x9a9a9a, 0.3), 0, 0.012, 0, lp); r.rotation.x = PI / 2;
 const gl = new THREE.Mesh(new THREE.CircleGeometry(0.055, 32), acryl); gl.rotation.x = -PI / 2; gl.position.y = 0.013; lp.add(gl);
 add(rbox(0.13, 0.02, 0.025, 0.008), plaster(0x3a3a3a, 0.5), 0.12, 0.012, 0, lp);}
floorLabel('Staatskanzlei und Ausschuss', S3, 1.38, 1.9);

// ---------- Station 4: Haushalt ----------
const S4 = 8.45, PY = 1.0, HL = 0.7, tilt = 0.085;
add(rbox(0.6, 0.06, 0.34, 0.02), W1, S4, 0.03, -0.9); add(new THREE.CylinderGeometry(0.025, 0.035, PY - 0.06, 20), W0, S4, 0.06 + (PY - 0.06) / 2, -0.9);
const beam = new THREE.Group(); beam.position.set(S4, PY, -0.9); beam.rotation.z = -tilt; scene.add(beam);
add(new THREE.BoxGeometry(2 * HL, 0.035, 0.04), W0, 0, 0, 0, beam); add(new THREE.SphereGeometry(0.04, 20, 12), W0, 0, 0.01, 0, beam);
[-1, 1].forEach((s, j) => {const e = V3(S4 + s * HL * Math.cos(tilt), PY - s * HL * Math.sin(tilt), -0.9), py = e.y - 0.6;
  for (let i = 0; i < 3; i++) {const a = i * PI * 2 / 3 + PI / 6, p = V3(e.x + Math.cos(a) * 0.25, py + 0.02, -0.9 + Math.sin(a) * 0.25), d = p.clone().sub(e), l = d.length();
    const c = add(new THREE.CylinderGeometry(0.004, 0.004, l, 6), plaster(0xbdb7ad), (e.x + p.x) / 2, (e.y + p.y) / 2, (e.z + p.z) / 2); c.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize());}
  add(new THREE.CylinderGeometry(0.28, 0.24, 0.03, 40), W0, e.x, py, -0.9);
  const n = j ? [11, 11, 11, 11] : [13, 13, 13], pos = j ? [[-0.09, -0.09], [0.09, -0.09], [-0.09, 0.09], [0.09, 0.09]] : [[-0.1, 0.06], [0.1, 0.06], [0, -0.11]];
  const chip = new THREE.CylinderGeometry(0.06, 0.06, 0.014, 28), m1 = j ? plaster(0xfbfaf7, 0.6) : plaster(AFD, 0.5), m2 = j ? plaster(0xe6e2da, 0.6) : plaster(0x167fc4, 0.5);
  n.forEach((c, k) => {for (let i = 0; i < c; i++) add(chip, i % 2 ? m1 : m2, e.x + pos[k][0], py + 0.022 + i * 0.0155, -0.9 + pos[k][1]);});});
{const k = new THREE.Group(); k.position.set(S4 + 1.15, 0, -0.55); k.rotation.y = -0.4; scene.add(k);
 add(rbox(0.56, 0.38, 0.16, 0.03), W0, 0, 0.19, 0, k); add(new THREE.TorusGeometry(0.06, 0.014, 10, 24, PI), W1, 0, 0.38, 0, k);
 add(rbox(0.09, 0.1, 0.04, 0.01), plaster(0xbfb9ae, 0.4), 0, 0.22, 0.09, k); const tg = label('2027', '#4a4640', 0.16, {ar: 2.2, bg: '#ffffff'}); tg.position.set(0.0, 0.12, 0.112); k.add(tg);
 const fs = add(rbox(0.3, 0.19, 0.012, 0.01), new THREE.MeshStandardMaterial({map: canvasTex(512, 320, (g, w, h) => {g.fillStyle = '#f3dfe3'; g.fillRect(0, 0, w, h); T(g, 'FÜHRERSCHEIN', w / 2, 70, '700 52px Poppins', '#6a5a60');
   g.fillStyle = '#e2c7cd'; g.fillRect(40, 120, 120, 150); for (let i = 0; i < 4; i++) g.fillRect(190, 130 + i * 36, 250 - i * 30, 14);}), roughness: 0.7}), 0.0, 0.1, 0.3, k); fs.rotation.x = -0.35;}
person(S4 - 0.95, 0.35, PI + 0.3);
floorLabel('Haushalt 2027', S4 + 0.2);

// ---------- Station 5: Funkturm und Bund ----------
const S5 = 12.2;
add(new THREE.CylinderGeometry(0.05, 0.085, 2.2, 24), W0, S5, 1.1, -1.6); add(new THREE.CylinderGeometry(0.2, 0.16, 0.16, 32), W0, S5, 1.72, -1.6);
add(new THREE.CylinderGeometry(0.23, 0.23, 0.03, 32), W1, S5, 1.81, -1.6); add(new THREE.CylinderGeometry(0.012, 0.02, 0.6, 10), W1, S5, 2.5, -1.6);
add(rbox(0.5, 0.05, 0.5, 0.015), W1, S5, 0.025, -1.6);
{const t = label('MDR', '#4a4640', 0.5, {ar: 2.6, bg: '#ffffff'}); t.position.set(S5, 0.32, -1.3); scene.add(t); add(rbox(0.52, 0.22, 0.03, 0.01), W1, S5, 0.32, -1.32);}
{const c = new THREE.Group(); c.position.set(S5 - 0.85, 0, -0.75); c.rotation.set(-0.15, 0.3, 0); scene.add(c);
 add(rbox(0.5, 0.58, 0.14, 0.02), W0, 0, 0.29, 0, c);
 const f = new THREE.Mesh(new THREE.PlaneGeometry(0.47, 0.55), new THREE.MeshStandardMaterial({map: canvasTex(700, 820, (g, w, h) => {g.fillStyle = '#fbfaf7'; g.fillRect(0, 0, w, h); g.fillStyle = '#8c857b'; g.fillRect(0, 0, w, h * 0.22);
   T(g, 'FRÜHESTENS', w / 2, h * 0.115, '700 60px Poppins', '#ffffff'); T(g, '2028', w / 2, h * 0.6, `800 ${Math.round(w * 0.34)}px "Inter Tight"`, '#2a2a30');}), roughness: 0.9}));
 f.position.set(0, 0.29, 0.071); c.add(f);}
{const sp = new THREE.Group(); sp.position.set(S5 + 0.55, 0, 0.1); sp.rotation.y = -0.35; scene.add(sp);
 add(new THREE.CylinderGeometry(0.018, 0.018, 0.9, 12), W1, 0, 0.45, 0, sp);
 const ar = canvasTex(600, 140, (g, w, h) => {g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w - 60, 0); g.lineTo(w, h / 2); g.lineTo(w - 60, h); g.lineTo(0, h); g.fill(); T(g, 'Bundesgesetz', (w - 60) / 2, h / 2 + 3, '700 62px Poppins', '#4a4640');});
 const a = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.15, 0.02), [W1, W1, W1, W1, new THREE.MeshStandardMaterial({map: ar, transparent: true, roughness: 0.8}), W1]); a.position.set(0.28, 0.8, 0.02); a.castShadow = true; sp.add(a);
 a.material[0] = a.material[1] = a.material[2] = a.material[3] = a.material[5] = new THREE.MeshStandardMaterial({map: ar, transparent: true, alphaTest: 0.5});}
person(S5 - 0.2, 0.5, PI);
floorLabel('Rundfunk und Bund', S5);
// Bäume an den Rändern und zwischen den Stationen
for (const [x, z, s] of [[-2.9, 0.9, 1], [-2.9, -3.7, 1.1], [3.2, -3.5, 1], [3.6, -2.4, 0.8], [3.35, -0.2, 0.9], [3.75, 0.45, 0.75], [6.9, -3.5, 1.05], [7.0, -2.2, 0.85], [6.95, 0.4, 0.75], [10.4, -3.4, 1], [10.5, -1.9, 0.85], [10.45, 0.5, 0.8], [13.1, 0.9, 0.9], [13.1, -3.6, 1]]) tree(x, z, s);

// Kamera und Bild
scene.traverse(o => {if (o.isMesh && o.material !== acryl && !o.material.transparent) {o.castShadow = true; o.receiveShadow = true;}});
let focusPt;
if (STN) {fitCam(cam, boxPts(S4 - 1.25, S4 + 1.45, 0, 1.12, -1.25, 0.55), -8, 22, {x0: 40, x1: 1040, y0: 560, y1: 1370}); focusPt = V3(S4, 0.5, -0.8);}
else if (WIDE) {const pts = boxPts(PX0, PX1, -0.18, 1.2, PZ0, PZ1); pts.push(V3(S5, 2.8, -1.6)); fitCam(cam, pts, -90, 57, {x0: 40, x1: 1040, y0: 330, y1: 1390}); focusPt = V3(6.0, 0.3, -0.7);}
else {fitCam(cam, [...boxPts(-2.35, 2.35, 0, 0.3, -2.75, 1.0), V3(S2 - 0.7, 2.3, -3.6), V3(S2 + 0.7, 2.3, -3.6)], 6, 40, {x0: 30, x1: 1050, y0: 470, y1: 1390}); focusPt = V3(0, 0.15, -1.0);}
await overlay('light', '240,238,233', {hl: AFDS});
if (WIDE || STN) {document.getElementById('num').style.display = 'none'; document.getElementById('sub').textContent = STN ? 'Für Gesetze und den Haushalt braucht Siegmund aber eine Mehrheit.' : 'Fünf Stationen: Landtag, Programm, Staatskanzlei, Haushalt, Rundfunk und Bund.';}
if (!DOF) {renderer.render(scene, cam); window.ready = true;} else {
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1080, 1920, {samples: 4, type: THREE.HalfFloatType}));
comp.addPass(new RenderPass(scene, cam));
{const fd = focusPt.clone().applyMatrix4(cam.matrixWorldInverse).z * -1; comp.addPass(new BokehPass(scene, cam, {focus: fd, aperture: Number(Q.get('ap') ?? (WIDE ? 0.0002 : 0.0007)), maxblur: 0.003}));}
comp.addPass(new OutputPass()); comp.render(); window.ready = true;}
