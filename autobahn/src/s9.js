// Stiltest 9 (Autobahn, 12.12.2026): Explosionszeichnung wie in einer Architektur-Präsentation. Drei schwebende Ebenen übereinander:
// 01 Gelände (gedruckte Reliefkarte), 02 Netz (klare Acrylplatte mit allen Autobahnen, die A7 rot), 03 Nummern (Acrylplatte mit stehenden Schildern).
// Gestrichelte Verbindungslinien zwischen den Ebenen, rot an Flensburg und Füssen. Beschriftung links.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, ll, loadGermany, ROUTES, RIVERS, CITIES, smoothLine, shieldDraw, fitCam} from './common.js';
import {ROUTES2, RIVERS2, LAKES, setRelief, heightLL, xzToLL, hillshade, routePoint} from './map.js';
await fontsReady(); setRelief(1.5);
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.95, sky: 0xffffff, ground: 0xb9b2a6, hemi: 0.8, key: 2.4, keyCol: 0xfff3e4, shadowR: 4, env: 0.5});
key.position.set(-3, 9, 3); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 30});
document.body.style.background = 'radial-gradient(ellipse 110% 70% at 50% 52%,#f3f0ea 0%,#e5e0d7 60%,#d6d0c5 100%)';
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};

const geo = await loadGermany(), OUT = geo.outline, G = 1.5, SH = new THREE.Shape(OUT.map(([x, z]) => new THREE.Vector2(x, -z)));
const X0 = -1.9, X1 = 1.9, Z0 = -2.46, Z1 = 2.54, PX = 1400, toPx = (x, z) => [(x - X0) / (X1 - X0) * PX, (z - Z0) / (X1 - X0) * PX], CH = Math.round((Z1 - Z0) / (X1 - X0) * PX);
// Textur in Form-Koordinaten (x, −z) über das Rechteck legen
const capTex = c => {const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.repeat.set(1 / (X1 - X0), 1 / (Z1 - Z0)); t.offset.set(-X0 / (X1 - X0), Z1 / (Z1 - Z0)); return t;};
const cv = () => {const c = document.createElement('canvas'); c.width = PX; c.height = CH; return c;};
const strokeLine = (g, lonlat, w, col, n = 240) => {const p = smoothLine(lonlat, 1, n); g.beginPath(); p.forEach(([x, z], i) => {const [a, b] = toPx(x, z); i ? g.lineTo(a, b) : g.moveTo(a, b);}); g.lineWidth = w; g.strokeStyle = col; g.lineCap = g.lineJoin = 'round'; g.stroke();};
const outlinePath = g => {g.beginPath(); OUT.forEach(([x, z], i) => {const [a, b] = toPx(x, z); i ? g.lineTo(a, b) : g.moveTo(a, b);}); g.closePath();};

// ---------- 01 Gelände: Reliefkarte mit Wäldern, Flüssen, Seen ----------
{const c = cv(), g = c.getContext('2d'); g.fillStyle = '#e2d9bd'; g.fillRect(0, 0, PX, CH);
  for (let i = 0; i < 380; i++) {const lo = 6 + R() * 9, la = 47.3 + R() * 7.6, h = heightLL(lo, la); if (R() > 0.2 + h * 2.4) continue; const [x, z] = ll(lo, la), [a, b] = toPx(x, z), r = 14 + R() * 40;
    g.fillStyle = `rgba(${95 + R() * 30},${140 + R() * 30},${85 + R() * 20},.5)`; g.beginPath(); g.ellipse(a, b, r, r * (0.6 + R() * 0.4), R() * 3, 0, 7); g.fill();}
  const hs = hillshade(OUT, X0, X1, Z0, Z1, 520, (x, z) => heightLL(...xzToLL(x, z)), {ex: 6, str: 0.8}); g.drawImage(hs, 0, 0, PX, CH);
  for (const r of [...Object.values(RIVERS), ...Object.values(RIVERS2)]) strokeLine(g, r, 5, '#6fa6d0');
  for (const [lo, la, rx, rz, a] of LAKES) {const [x, z] = ll(lo, la), [px, py] = toPx(x, z), s = PX / (X1 - X0); g.save(); g.translate(px, py); g.rotate(a); g.fillStyle = '#8fbde0'; g.beginPath(); g.ellipse(0, 0, rx * 0.4014 * s, rz * 0.64 * s, 0, 0, 7); g.fill(); g.restore();}
  const e = new THREE.ExtrudeGeometry(SH, {depth: 0.09, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 2}); e.rotateX(-PI / 2);
  add(e, [new THREE.MeshStandardMaterial({map: capTex(c), roughness: 0.85}), mat(0xcfc6b2, 0.8)], 0, 0, 0);}
// ---------- 02 Netz: klare Platte mit gedrucktem Autobahnnetz ----------
const glassM = () => new THREE.MeshStandardMaterial({color: 0xdfeef5, roughness: 0.08, metalness: 0, transparent: true, opacity: 0.32, depthWrite: false});
const edgeM = () => new THREE.MeshStandardMaterial({color: 0x8fb4c2, roughness: 0.1, transparent: true, opacity: 0.95});
function plate(y) {const e = new THREE.ExtrudeGeometry(SH, {depth: 0.03, bevelEnabled: false}); e.rotateX(-PI / 2); const m = add(e, [glassM(), edgeM()], 0, y, 0); m.castShadow = false; m.renderOrder = 1; return m;}
plate(G);
{const c = cv(), g = c.getContext('2d'); g.clearRect(0, 0, PX, CH);
  outlinePath(g); g.strokeStyle = 'rgba(60,70,90,.55)'; g.lineWidth = 3; g.setLineDash([14, 8]); g.stroke(); g.setLineDash([]);
  for (const r of Object.values(ROUTES2)) strokeLine(g, r, 9, '#59606f', 180);
  for (const [n, r] of Object.entries(ROUTES)) if (n !== '7') strokeLine(g, r, 16, '#23262f');
  strokeLine(g, ROUTES[7], 26, '#E01E2B', 400);
  for (const [n, [lo, la]] of Object.entries(CITIES)) {const [x, z] = ll(lo, la), [a, b] = toPx(x, z); g.fillStyle = '#fff'; g.strokeStyle = '#2b2f3a'; g.lineWidth = 4; g.beginPath(); g.arc(a, b, 9, 0, 7); g.fill(); g.stroke();}
  const sg = new THREE.ShapeGeometry(SH, 1); sg.rotateX(-PI / 2); const m = add(sg, new THREE.MeshStandardMaterial({map: capTex(c), transparent: true, roughness: 0.6, depthWrite: false}), 0, G + 0.031, 0); m.castShadow = false; m.renderOrder = 2;}
// ---------- 03 Nummern: Platte mit stehenden Schildern ----------
plate(2 * G);
{const c = cv(), g = c.getContext('2d'); g.clearRect(0, 0, PX, CH); outlinePath(g); g.strokeStyle = 'rgba(60,70,90,.55)'; g.lineWidth = 3; g.setLineDash([14, 8]); g.stroke(); g.setLineDash([]);
  const sg = new THREE.ShapeGeometry(SH, 1); sg.rotateX(-PI / 2); const m = add(sg, new THREE.MeshStandardMaterial({map: capTex(c), transparent: true, roughness: 0.6, depthWrite: false}), 0, 2 * G + 0.031, 0); m.castShadow = false; m.renderOrder = 2;}
const poleM = mat(0xb9bcc4, 0.35, 0.6);
function shield(n, x, z, s) {const Gp = new THREE.Group(); Gp.position.set(x, 2 * G + 0.03, z); scene.add(Gp); const red = String(n) === '7', wide = String(n).length > 1 ? 1.3 : 1;
  add(new THREE.CylinderGeometry(0.006, 0.006, 0.16 * s, 8), poleM, 0, 0.08 * s, 0, Gp);
  const t = canvasTex(320, 180, shieldDraw(n, '#1f5bb4', red)), w = mat(0xffffff, 0.5);
  add(new THREE.BoxGeometry(0.13 * s * wide, 0.075 * s, 0.008), [w, w, w, w, new THREE.MeshStandardMaterial({map: t, roughness: 0.45}), mat(0xdfe3ea)], 0, 0.16 * s + 0.03 * s, 0.005, Gp);}
const SH1 = {1: [8.4, 52.7], 2: [11.0, 52.2], 3: [12.7, 48.8], 4: [12.2, 50.88], 5: [8.1, 48.5], 6: [10.6, 49.3], 7: [9.72, 51.45], 8: [11.2, 48.25], 9: [11.9, 50.6]};
const nearest = (r, lo, la) => {const [x, z] = ll(lo, la); let b = null, d = 1e9; for (const p of smoothLine(r, 1, 200)) {const e = Math.hypot(p[0] - x, p[1] - z); if (e < d) {d = e; b = p;}} return b;};
for (const [n, [lo, la]] of Object.entries(SH1)) {const p = nearest(ROUTES[n], lo, la); shield(n, p[0], p[1], n === '7' ? 2.1 : 1.5);}
for (const [n, u] of [[20, 0.35], [24, 0.5], [45, 0.45], [61, 0.55], [81, 0.62], [93, 0.3], [96, 0.55], [10, 0.62], [31, 0.45]]) {const p = routePoint(ROUTES2[n], u); shield(n, p[0], p[1], 1.0);}
// ---------- gestrichelte Verbindungen zwischen den Ebenen ----------
const dash = (x, z, col, y0, y1) => {const g = new THREE.BufferGeometry().setFromPoints([V3(x, y0, z), V3(x, y1, z)]); const l = new THREE.Line(g, new THREE.LineDashedMaterial({color: col, dashSize: 0.05, gapSize: 0.035})); l.computeLineDistances(); scene.add(l);
  for (const y of [y0, y1]) {const d = add(new THREE.SphereGeometry(0.018, 12, 10), new THREE.MeshBasicMaterial({color: col}), x, y, z); d.castShadow = false;}};
for (const [lo, la] of [[6.1, 50.75], [14.95, 51.1], [8.0, 47.65], [13.8, 54.15]]) {const [x, z] = ll(lo, la); dash(x, z, 0x6a6e78, 0.1, 2 * G + 0.03);}
for (const [lo, la] of [[9.33, 54.8], [10.7, 47.57]]) {const [x, z] = ll(lo, la); dash(x, z, RED, 0.1, 2 * G + 0.03);}

// ---------- Kamera, Beschriftung der Ebenen ----------
cam.fov = 24; cam.updateProjectionMatrix();
const pts = []; for (const y of [0, G, 2 * G + 0.35]) OUT.filter((_, i) => i % 8 === 0).forEach(([x, z]) => pts.push(V3(x, y, z)));
fitCam(cam, pts, -10, 24, {x0: 250, x1: 1050, y0: 470, y1: 1445});
await overlay('light', '229,224,215');
const ov = document.getElementById('ov');
[['01', 'Gelände', 0.05], ['02', 'Netz', G], ['03', 'Nummern', 2 * G]].forEach(([n, t, y]) => {
  // Anker: westlichster Punkt der Ebene
  let best = null; for (const [x, z] of OUT) {const q = V3(x, y, z).project(cam); if (!best || q.x < best.x) best = q;}
  const sx = (best.x + 1) / 2 * 1080, sy = (1 - best.y) / 2 * 1920, d = document.createElement('div');
  d.style.cssText = `position:absolute;left:66px;top:${sy - 34}px;width:${Math.max(40, sx - 86)}px;color:#1d1d24;font-family:Poppins;font-weight:500;font-size:30px;line-height:1.1`;
  d.innerHTML = `<div style="font-family:'Inter Tight';font-weight:800;font-size:22px;letter-spacing:2px;color:${n === '02' ? '#E01E2B' : '#6a6e78'}">${n}</div>${t}<div style="height:2px;background:#1d1d24;opacity:.35;margin-top:8px"></div>`;
  ov.appendChild(d);});
renderer.render(scene, cam); window.ready = true;
