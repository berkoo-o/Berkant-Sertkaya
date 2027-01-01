// Stiltest 7 (Autobahn, 12.12.2026): Autobahnkreuz (Kleeblatt A7/A2) als weißes Architekturmodell in der Nahaufnahme, Miniatur-Unschärfe oben und unten.
// A7 von Nord nach Süd mit roten Randlinien (roter Faden), A2 auf Damm und Brücke, vier Schleifen, vier Außenrampen, Schilderbrücke „7 Hamburg“,
// Autos und Lkw in Fahrtrichtung, Holzkugel-Bäume, Lärmschutzwand, Dorf und zwei Windräder.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, fitCam, shieldDraw, prismGeo} from './common.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {HorizontalTiltShiftShader} from 'three/addons/shaders/HorizontalTiltShiftShader.js';
import {VerticalTiltShiftShader} from 'three/addons/shaders/VerticalTiltShiftShader.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.95, sky: 0xffffff, ground: 0xa89f92, hemi: 0.5, key: 3.8, keyCol: 0xfff1de, shadowR: 2, env: 0.32});
key.position.set(-3.6, 4.6, 2.6); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -2.6, right: 2.6, top: 2.6, bottom: -2.6, near: 0.5, far: 20});
const BG = 0xdcd6cc; scene.background = new THREE.Color(BG); document.body.style.background = '#dcd6cc';
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
const sstep = (a, b, x) => {const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t);};

// ---------- Sockel: Birkenholz, darauf weißer Schaumkarton mit Feldern ----------
const PH = 1.8, foam = mat(0xf4f2ee, 0.9);
add(new THREE.BoxGeometry(2 * PH + 0.16, 0.14, 2 * PH + 0.16), mat(0xd9c29a, 0.7), 0, -0.1, 0);
add(new THREE.BoxGeometry(2 * PH, 0.03, 2 * PH), foam, 0, -0.015, 0);
const fieldT = canvasTex(2048, 2048, (g, w, h) => {g.fillStyle = '#f3f1ec'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) {const x = R() * w, y = R() * h, fw = 120 + R() * 320, fh = 90 + R() * 260, a = (R() - 0.5) * 0.5; g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = ['#ece9e2', '#e6e2d9', '#efede7', '#e3dfd5'][i % 4]; g.fillRect(-fw / 2, -fh / 2, fw, fh); g.strokeStyle = 'rgba(150,140,125,.18)'; g.lineWidth = 2;
    for (let k = -fh / 2; k < fh / 2; k += 9) {g.beginPath(); g.moveTo(-fw / 2, k); g.lineTo(fw / 2, k); g.stroke();} g.restore();}
  g.strokeStyle = 'rgba(150,140,125,.35)'; g.lineWidth = 5; for (let i = 0; i < 9; i++) {g.beginPath(); g.moveTo(R() * w, 0); g.bezierCurveTo(R() * w, h * 0.3, R() * w, h * 0.7, R() * w, h); g.stroke();}});
add(new THREE.PlaneGeometry(2 * PH, 2 * PH).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: fieldT, roughness: 0.92}), 0, 0.0005, 0).castShadow = false;

// ---------- Fahrbahn-Texturen ----------
const laneT = (lanes, red) => {const t = canvasTex(128, 512, (g, w, h) => {g.fillStyle = '#b7bbc1'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1600; i++) {g.fillStyle = `rgba(0,0,0,${R() * 0.05})`; g.fillRect(R() * w, R() * h, 2, 2);}
    g.fillStyle = '#ffffff'; g.fillRect(5, 0, 5, h); g.fillRect(w - 10, 0, 5, h); for (let k = 1; k < lanes; k++) for (let y = 0; y < h; y += 128) g.fillRect(k * w / lanes - 2, y, 4, 64);
    if (red) {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, 9, h); g.fillRect(w - 9, 0, 9, h);}}, {rep: [1, 1]}); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;};
const T3 = laneT(3, false), T3r = laneT(3, true), T1 = laneT(1, false);
// Straßenband mit UV (u quer, v längs) und Seitenwänden bis zum Boden oder um „thick“ nach unten
function road(pts, w, tex, o = {}) {const pos = [], uv = [], top = [], wall = [], N = pts.length; let s = 0;
  for (let i = 0; i < N; i++) {const a = pts[Math.max(0, i - 1)], b = pts[Math.min(N - 1, i + 1)], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1, nx = -dz / l * w / 2, nz = dx / l * w / 2, p = pts[i];
    if (i) s += pts[i].distanceTo(pts[i - 1]); const lo = o.thick ? p.y - o.thick : 0.0004, v = s / (o.vs ?? 0.5);
    pos.push(p.x + nx, p.y, p.z + nz, p.x - nx, p.y, p.z - nz, p.x + nx, lo, p.z + nz, p.x - nx, lo, p.z - nz); uv.push(0, v, 1, v, 0, v, 1, v);}
  for (let i = 0; i < N - 1; i++) {const a = i * 4, b = a + 4; top.push(a, b, a + 1, a + 1, b, b + 1); wall.push(a + 2, b + 2, a, a, b + 2, b, a + 1, b + 1, a + 3, a + 3, b + 1, b + 3);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  const idx = o.walls === false ? top : top.concat(wall); g.setIndex(idx); g.addGroup(0, top.length, 0); if (o.walls !== false) g.addGroup(top.length, wall.length, 1); g.computeVertexNormals();
  return add(g, [new THREE.MeshStandardMaterial({map: tex, roughness: 0.75}), new THREE.MeshStandardMaterial({color: 0xf4f2ee, roughness: 0.9, side: THREE.DoubleSide})]);}
const line = (f, n, a, b) => Array.from({length: n + 1}, (_, i) => f(a + (b - a) * i / n));

// ---------- A7 (Nord–Süd, Boden) mit roten Randlinien, Mittelstreifen mit Leitplanke ----------
const CW = 0.16, MED = 0.04, B = 0.13, YR = 0.004;
for (const sx of [-1, 1]) road(line(z => V3(sx * (MED / 2 + CW / 2), YR, z), 2, -PH, PH), CW, T3r, {walls: false, vs: 0.6});
add(new THREE.BoxGeometry(MED, 0.004, 2 * PH), mat(0xdfe6d8, 0.9), 0, 0.002, 0);
add(new THREE.BoxGeometry(0.008, 0.014, 2 * PH), mat(RED, 0.45, 0, {emissive: RED, emissiveIntensity: 0.15}), 0, 0.011, 0);
// ---------- A2 (West–Ost) auf Damm, Brücke über die A7 ----------
const a2y = x => B * (1 - sstep(0.85, 1.6, Math.abs(x)));
for (const [x0, x1] of [[-PH, -0.25], [0.25, PH]]) road(line(x => V3(x, a2y(x), 0), 60, x0, x1), 2 * CW + MED + 0.03, T1, {vs: 3});
road(line(x => V3(x, B, 0), 4, -0.27, 0.27), 2 * CW + MED + 0.03, T1, {thick: 0.035, vs: 3});
for (const sz of [-1, 1]) road(line(x => V3(x, a2y(x) + 0.003, sz * (MED / 2 + CW / 2)), 80, -PH, PH), CW, T3, {walls: false, vs: 0.6});
for (const sx of [-1, 1]) add(new THREE.BoxGeometry(0.03, B - 0.035, 2 * CW + MED + 0.03), foam, sx * 0.255, (B - 0.035) / 2, 0);
add(new THREE.BoxGeometry(0.014, B - 0.035, 0.24), foam, 0, (B - 0.035) / 2, 0);
for (const sz of [-1, 1]) add(new THREE.BoxGeometry(0.56, 0.022, 0.008), foam, 0, B + 0.011, sz * (CW + MED / 2 + 0.012));

// ---------- Schleifen und Außenrampen ----------
const LC = 0.53, LR = 0.3, RW = 0.07, ramps = [];
const yA2 = x => a2y(x) + 0.001;
for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
  // Schleife: Ende A mündet in die A2 (Dammhöhe), 270° außen herum, Ende B mündet in die A7 (Boden)
  const P = [], C = [sx * LC, sz * LC];
  for (let i = 0; i <= 8; i++) {const t = i / 8, x = sx * (0.34 + t * (LC - 0.34)), z = sz * (0.19 + 0.04 * sstep(0, 1, t)); P.push([x, z]);}
  const a0 = Math.atan2(-sz, 0), dir = sx * sz; // vom Punkt nahe der A2 außen herum zum Punkt nahe der A7
  for (let i = 1; i <= 60; i++) {const a = a0 + dir * (i / 60) * 1.5 * PI; P.push([C[0] + Math.cos(a) * LR * (sx > 0 ? 1 : 1), C[1] + Math.sin(a) * LR]);}
  for (let i = 1; i <= 8; i++) {const t = i / 8, z = sz * (LC - t * (LC - 0.34)), x = sx * (0.23 - 0.04 * sstep(0, 1, t)); P.push([x, z]);}
  const n = P.length, pts = P.map(([x, z], i) => {const t = Math.min(1, Math.max(0, (i - 8) / (n - 17))); return V3(x, (i <= 8 ? yA2(x) : yA2(sx * LC) * (1 - sstep(0, 1, t))) + 0.0015, z);});
  ramps.push(pts); road(pts, RW, T1, {vs: 0.5});
  // Außenrampe: von der A2 weit außen um die Schleife herum zur A7
  const Q = [[1.5, 0.215], [1.2, 0.235], [1.0, 0.4], [0.92, 0.7], [0.7, 0.92], [0.4, 1.0], [0.235, 1.2], [0.215, 1.5]].map(([x, z]) => new THREE.Vector3(sx * x, 0, sz * z));
  const cv = new THREE.CatmullRomCurve3(Q, false, 'centripetal'), qs = cv.getSpacedPoints(80).map((p, i) => V3(p.x, yA2(p.x) * (1 - i / 80) + 0.0015, p.z));
  ramps.push(qs); road(qs, RW, T1, {vs: 0.5});}

// ---------- Schilderbrücke über der A7 (Süd), Vorwegweiser A2 ----------
const signTex = (draw, w = 512, h = 320) => canvasTex(w, h, (g, W_, H_) => {g.fillStyle = '#1f5bb4'; g.beginPath(); g.roundRect(0, 0, W_, H_, 22); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 9; g.beginPath(); g.roundRect(12, 12, W_ - 24, H_ - 24, 14); g.stroke(); draw(g, W_, H_);});
const shieldImg = n => {const c = document.createElement('canvas'); c.width = 160; c.height = 100; shieldDraw(n)(c.getContext('2d'), 160, 100); return c;};
{const G = new THREE.Group(); G.position.set(0, 0, 0.98); scene.add(G); const steel = mat(0xc4c8cf, 0.35, 0.7);
  for (const x of [-0.235, 0.235]) add(new THREE.BoxGeometry(0.018, 0.27, 0.018), steel, x, 0.135, 0, G);
  for (const y of [0.25, 0.215]) add(new THREE.BoxGeometry(0.49, 0.01, 0.012), steel, 0, y, 0, G);
  const s1 = signTex((g, w, h) => {g.drawImage(shieldImg(7), 34, 40, 120, 75); T(g, 'Hamburg', 40, 180, '700 72px "Inter Tight"', '#fff', 'left'); T(g, 'Hannover', 40, 258, '600 52px "Inter Tight"', '#fff', 'left');
    g.fillStyle = '#fff'; g.beginPath(); g.moveTo(w - 80, 50); g.lineTo(w - 120, 110); g.lineTo(w - 92, 110); g.lineTo(w - 92, 270); g.lineTo(w - 68, 270); g.lineTo(w - 68, 110); g.lineTo(w - 40, 110); g.closePath(); g.fill();});
  const s2 = signTex((g, w, h) => {g.drawImage(shieldImg(2), 34, 40, 120, 75); T(g, 'Berlin', 40, 180, '700 72px "Inter Tight"', '#fff', 'left'); T(g, 'Dortmund', 40, 258, '600 52px "Inter Tight"', '#fff', 'left');
    g.save(); g.translate(w - 80, 160); g.rotate(PI / 4); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, -95); g.lineTo(-40, -35); g.lineTo(-12, -35); g.lineTo(-12, 90); g.lineTo(12, 90); g.lineTo(12, -35); g.lineTo(40, -35); g.closePath(); g.fill(); g.restore();});
  const back = mat(0xa9adb5, 0.5, 0.3);
  for (const [x, t] of [[0.06, s1], [0.2, s2]]) add(new THREE.BoxGeometry(0.13, 0.082, 0.006), [back, back, back, back, new THREE.MeshStandardMaterial({map: t, roughness: 0.5}), back], x, 0.205, 0.01, G);
  for (const x of [-0.07, -0.2]) add(new THREE.BoxGeometry(0.13, 0.082, 0.006), back, x, 0.205, -0.01, G);}

// ---------- Fahrzeuge (in Fahrtrichtung, Rechtsverkehr) ----------
const carM = [mat(0xfbfbfa, 0.35, 0.1), mat(0xe3e4e6, 0.35, 0.2), mat(0xc9ccd1, 0.35, 0.3), mat(0x9aa0a8, 0.4, 0.3), mat(0x4a4f58, 0.4, 0.3)], glassM = mat(0x3a4250, 0.15, 0.4);
function car(x, y, z, ry, truck = false) {const G = new THREE.Group(); G.position.set(x, y, z); G.rotation.y = ry; scene.add(G); const m = carM[Math.floor(R() * carM.length)];
  if (truck) {add(rbox(0.13, 0.042, 0.034, 0.004), carM[0], -0.012, 0.026, 0, G); add(rbox(0.03, 0.036, 0.032, 0.006), m, 0.068, 0.022, 0, G); add(new THREE.BoxGeometry(0.004, 0.014, 0.026), glassM, 0.083, 0.03, 0, G);}
  else {add(rbox(0.06, 0.014, 0.028, 0.006), m, 0, 0.011, 0, G); add(rbox(0.032, 0.012, 0.024, 0.006), glassM, -0.003, 0.021, 0, G);}}
const lane = (k) => (k - 1) * CW / 3;
for (let i = 0; i < 14; i++) {const z = -PH + 0.15 + R() * (2 * PH - 0.3), k = Math.floor(R() * 3); if (Math.abs(z - 0.98) < 0.06) continue; car(-(MED / 2 + CW / 2) - lane(k) * 0, YR, z, -PI / 2 + 0 * k, R() < 0.25); scene.children.at(-1).position.x = -(MED / 2 + CW / 2) + lane(k);}
for (let i = 0; i < 14; i++) {const z = -PH + 0.15 + R() * (2 * PH - 0.3), k = Math.floor(R() * 3); if (Math.abs(z - 0.98) < 0.06) continue; car(MED / 2 + CW / 2 + lane(k), YR, z, PI / 2, R() < 0.25);}
for (let i = 0; i < 12; i++) {const x = -PH + 0.15 + R() * (2 * PH - 0.3), k = Math.floor(R() * 3); car(x, a2y(x) + 0.003, -(MED / 2 + CW / 2) + lane(k), PI, R() < 0.25);}
for (let i = 0; i < 12; i++) {const x = -PH + 0.15 + R() * (2 * PH - 0.3), k = Math.floor(R() * 3); car(x, a2y(x) + 0.003, MED / 2 + CW / 2 + lane(k), 0, R() < 0.25);}
for (const pts of ramps) {const i = Math.floor(pts.length * (0.3 + R() * 0.4)), p = pts[i], q = pts[i + 1]; car(p.x, p.y, p.z, -Math.atan2(q.z - p.z, q.x - p.x));}

// ---------- Bäume (Holzkugeln), in den Schleifen und als Wäldchen; Lärmschutzwand; Dorf; Windräder ----------
const segs = [...ramps]; const nearRoad = (x, z) => Math.abs(x) < 0.3 || Math.abs(z) < 0.3 || segs.some(p => p.some(q => (q.x - x) ** 2 + (q.z - z) ** 2 < 0.07 * 0.07));
const treeM = [mat(0xd9b88a, 0.7), mat(0xcda574, 0.7), mat(0xe3c79e, 0.7)], stemM = mat(0xb08a5c, 0.7), trees = [];
for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (let i = 0; i < 9; i++) {const a = R() * PI * 2, r = Math.sqrt(R()) * 0.17; trees.push([sx * LC + Math.cos(a) * r, sz * LC + Math.sin(a) * r]);}
for (const [cx, cz, n, rr] of [[-1.25, 1.2, 40, 0.35], [1.3, -0.55, 30, 0.3], [-1.35, -0.6, 26, 0.25], [1.25, 1.35, 22, 0.25], [0.6, -1.4, 20, 0.22]])
  for (let i = 0, t = 0; i < n && t < 300; t++) {const a = R() * PI * 2, r = Math.sqrt(R()) * rr, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; if (Math.abs(x) > PH - 0.05 || Math.abs(z) > PH - 0.05 || nearRoad(x, z)) continue; trees.push([x, z]); i++;}
{const M = new THREE.Matrix4(), q = new THREE.Quaternion(); treeM.forEach((m, ci) => {const list = trees.filter((_, i) => i % 3 === ci), crowns = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), m, list.length), stems = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.004, 0.004, 1, 6), stemM, list.length);
  list.forEach(([x, z], i) => {const r = 0.028 + R() * 0.018; M.compose(V3(x, 0.045 + r, z), q, V3(r, r, r)); crowns.setMatrixAt(i, M); M.compose(V3(x, 0.025, z), q, V3(1, 0.05, 1)); stems.setMatrixAt(i, M);});
  for (const im of [crowns, stems]) {im.castShadow = im.receiveShadow = true; scene.add(im);}});}
for (const [x, z, ry] of [[1.05, -1.25, 0.2], [1.22, -1.12, 0.1], [1.35, -1.32, 0.3], [1.12, -1.45, 0.15], [1.45, -1.1, 0.0], [1.3, -1.5, 0.25], [1.55, -1.38, 0.1]]) {
  const G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = ry; scene.add(G); const w = 0.09 + R() * 0.04, d = 0.07, h = 0.06;
  add(new THREE.BoxGeometry(w, h, d), mat(0xffffff, 0.7), 0, h / 2, 0, G); add(prismGeo(w + 0.01, 0.05, d + 0.012), mat(0xf0ece6, 0.7), 0, h, 0, G);}

// ---------- Kamera, Miniatur-Unschärfe ----------
cam.fov = 30; cam.updateProjectionMatrix();
const pts = [V3(-0.9, 0, -0.9), V3(0.9, 0, -0.9), V3(-0.9, 0, 0.9), V3(0.9, 0, 0.9), V3(0, 0.27, 1.0)];
fitCam(cam, pts, 26, 30, {x0: 10, x1: 1070, y0: 480, y1: 1430});
await overlay('light', '220,214,204');
const comp = new EffectComposer(renderer); comp.setPixelRatio(1); comp.setSize(1080, 1920); comp.addPass(new RenderPass(scene, cam));
const hp = new ShaderPass(HorizontalTiltShiftShader), vp = new ShaderPass(VerticalTiltShiftShader);
hp.uniforms.h.value = 5.5 / 1080; vp.uniforms.v.value = 5.5 / 1920; hp.uniforms.r.value = vp.uniforms.r.value = 0.5; comp.addPass(hp); comp.addPass(vp); comp.addPass(new OutputPass());
comp.render(); window.ready = true;
