// Stiltest 10 (Autobahn, 12.12.2026, Wunsch: „7 in ganzer Größe mit bisschen mehr Farbe“): das Autobahnkreuz (Kleeblatt A7/A2) als ganzes Architekturmodell
// auf einem Nussbaum-Sockel, farbig: Felder in Pastell (Wiese, Raps, Weizen, Acker), grünes Straßenbegleitgrün, Teich mit Bach, Mischwald, Dorf mit Kirche,
// Bauernhof mit Traktor, Rastplatz mit Tankstelle, Lärmschutzwand, bunte Autos und Lkw. Rot bleibt nur an der A7 (roter Faden).
// stiltest.html?s=10&v=1 ganzes Modell, v=2 Nahaufnahme Brücke und Schilderbrücke, v=3 steil von oben (Kleeblatt-Form); clean=1 ohne Texte (Vorlage für Higgsfield);
// window.renderFrame(f) für eine kurze Vorschau (Autos fahren, Kamera kreist langsam), window.TOTAL = 180 Bilder (6 s).
import {THREE, setup, canvasTex, overlay, setTexts, fontsReady, T, V3, PI, R, RED, rbox, fitCam, shieldDraw, prismGeo} from './common.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {HorizontalTiltShiftShader} from 'three/addons/shaders/HorizontalTiltShiftShader.js';
import {VerticalTiltShiftShader} from 'three/addons/shaders/VerticalTiltShiftShader.js';
await fontsReady();
const Q = new URLSearchParams(location.search), VIEW = Q.get('v') || '1', CLEAN = Q.get('clean') === '1';
// Vollbild (Wunsch vom 12.12.2026: „Karte über den ganzen Bildschirm“): größere Landschaft, die Kamera zeigt nur Landschaft, keinen Sockel und keinen Hintergrund
const ANIMV = (Q.get('anim') || '').split('-').filter(Boolean), FULL = ['2', '4', '5'].includes(VIEW) || Q.get('full') === '1' || ANIMV.some(v => v !== '1');
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, sky: 0xeef4ff, ground: 0x9c8f7c, hemi: 0.55, key: 3.6, keyCol: 0xfff0d8, shadowR: 2.5, env: 0.3});
key.position.set(-4.2, 5.4, 2.8); key.target.position.set(0, 0, 0); {const L = FULL ? 6.2 : 3.4; Object.assign(key.shadow.camera, {left: -L, right: L, top: L, bottom: -L, near: 0.5, far: 26});}
key.shadow.mapSize.set(4096, 4096);
// Hintergrund: weicher Verlauf von zartem Himmelblau oben zu warmem Sand unten
scene.background = canvasTex(8, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#bcd3e6'); gr.addColorStop(0.45, '#e4e3e0'); gr.addColorStop(1, '#ecd8c2'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
document.body.style.background = '#e6e6e2';
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
const sstep = (a, b, x) => {const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t);};
const line = (f, n, a, b) => Array.from({length: n + 1}, (_, i) => f(a + (b - a) * i / n));

// ---------- Maße: Sockel 3,6 × 5,2 (Nord–Süd länger, weil die A7 die Hauptachse ist) ----------
const PX = FULL ? 4.0 : 1.8, PZ = FULL ? 6.2 : 2.6, CW = 0.16, MED = 0.04, B = 0.13, YR = 0.004, LC = 0.53, LR = 0.3, RW = 0.07;
const a2y = x => B * (1 - sstep(0.85, 1.6, Math.abs(x)));
const HAMLETS = FULL ? [[-2.05, -2.75, 7], [2.2, 2.65, 6], [-2.3, 0.55, 5]] : [];
const yA2 = x => a2y(x) + 0.001;
// Außenrampen (Spline-Stützpunkte im Quadranten +x/+z, gespiegelt)
const OUT = [[1.5, 0.215], [1.2, 0.235], [1.0, 0.4], [0.92, 0.7], [0.7, 0.92], [0.4, 1.0], [0.235, 1.2], [0.215, 1.5]];
// Zufahrt zum Rastplatz (Ost, nördlich des Kreuzes, an der Richtungsfahrbahn Nord)
const REST = [[0.215, -1.68], [0.3, -1.78], [0.4, -1.88], [0.45, -2.0], [0.46, -2.12], [0.45, -2.24], [0.4, -2.34], [0.3, -2.42], [0.215, -2.5]];

// ---------- Sockel: Nussbaum mit Messingschild, darauf die bemalte Landschaftsplatte ----------
const walnut = canvasTex(1024, 128, (g, w, h) => {g.fillStyle = '#6a4c37'; g.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) {g.strokeStyle = `rgba(${R() < 0.5 ? '40,24,14' : '140,104,74'},${0.08 + R() * 0.12})`; g.lineWidth = 1 + R() * 3; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (R() - 0.5) * 30, w * 0.7, y + (R() - 0.5) * 30, w, y + (R() - 0.5) * 20); g.stroke();}});
const wood = new THREE.MeshStandardMaterial({map: walnut, roughness: 0.55});
add(new THREE.BoxGeometry(2 * PX + 0.16, 0.16, 2 * PZ + 0.16), wood, 0, -0.11, 0);
add(new THREE.BoxGeometry(2 * PX + 0.02, 0.03, 2 * PZ + 0.02), mat(0xece6da, 0.9), 0, -0.015, 0);
{const t = canvasTex(1400, 128, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#c9a45c'); gr.addColorStop(0.5, '#e8cf8f'); gr.addColorStop(1, '#b48d45'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(80,55,20,.55)'; g.lineWidth = 4; g.strokeRect(10, 10, w - 20, h - 20); T(g, 'AUTOBAHNKREUZ  ·  KLEEBLATT', 64, h / 2 + 2, '800 54px "Inter Tight"', '#3b2a12', 'left');
    const s = c => {const cv = document.createElement('canvas'); cv.width = 160; cv.height = 100; shieldDraw(c)(cv.getContext('2d'), 160, 100); return cv;};
    g.drawImage(s(7), w - 330, 24, 128, 80); g.drawImage(s(2), w - 180, 24, 128, 80);});
  const brass = mat(0xd8b56a, 0.35, 0.8); add(new THREE.BoxGeometry(1.4, 0.128, 0.006), [brass, brass, brass, brass, new THREE.MeshStandardMaterial({map: t, roughness: 0.35, metalness: 0.6}), brass], 0, -0.11, PZ + 0.083);}

// ---------- Landschaft als gemalte Textur (1 px = 2 mm Modell) ----------
const PXU = FULL ? 320 : 500, CWp = 2 * PX * PXU, CHp = 2 * PZ * PXU, cx = x => (x + PX) * PXU, cz = z => (z + PZ) * PXU;
const outerPts = (sx, sz, off) => {const cv = new THREE.CatmullRomCurve3(OUT.map(([x, z]) => V3(sx * x, 0, sz * z)), false, 'centripetal'); return cv.getSpacedPoints(60).map(p => [p.x + sx * off, p.z + sz * off]);};
const land = canvasTex(CWp, CHp, (g, w, h) => {
  // Flickenteppich aus Feldern: verzerrtes Gitter, jede Parzelle mit eigener Farbe und Furchen
  const F = ['#8fc464', '#7db556', '#f2cf2e', '#e6c16a', '#edd08a', '#a87d55', '#946c48', '#b4d873', '#6fa94c', '#d9b452'];
  const S = 0.34, nx = Math.ceil(2 * PX / S) + 2, nz = Math.ceil(2 * PZ / S) + 2, P = [];
  for (let i = 0; i <= nx; i++) {P[i] = []; for (let k = 0; k <= nz; k++) P[i][k] = [cx(-PX - S + i * S + (R() - 0.5) * S * 0.55), cz(-PZ - S + k * S + (R() - 0.5) * S * 0.55)];}
  for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) {const q = [P[i][k], P[i + 1][k], P[i + 1][k + 1], P[i][k + 1]], col = F[Math.floor(R() * F.length)];
    g.save(); g.beginPath(); q.forEach(([x, y], j) => j ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fillStyle = col; g.fill(); g.clip();
    const a = R() * PI, ca = Math.cos(a), sa = Math.sin(a), mx = (q[0][0] + q[2][0]) / 2, my = (q[0][1] + q[2][1]) / 2;
    g.strokeStyle = col === '#f2cf2e' ? 'rgba(170,140,30,.22)' : 'rgba(60,50,30,.12)'; g.lineWidth = 3;
    for (let d = -260; d <= 260; d += 11) {g.beginPath(); g.moveTo(mx + ca * d - sa * 300, my + sa * d + ca * 300); g.lineTo(mx + ca * d + sa * 300, my + sa * d - ca * 300); g.stroke();}
    for (let j = 0; j < 900; j++) {const x = mx + (R() - 0.5) * 420, y = my + (R() - 0.5) * 420; g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,.10)' : 'rgba(40,30,10,.10)'; g.fillRect(x, y, 3, 3);}
    g.restore();}
  // Hecken und Feldwege an manchen Parzellengrenzen
  for (let i = 0; i <= nx; i++) for (let k = 0; k <= nz; k++) for (const [di, dk] of [[1, 0], [0, 1]]) {if (i + di > nx || k + dk > nz) continue; const r = R(); if (r > 0.5) continue;
    const [x0, y0] = P[i][k], [x1, y1] = P[i + di][k + dk]; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1);
    if (r < 0.32) {g.strokeStyle = '#5f8f45'; g.lineWidth = 10;} else {g.strokeStyle = '#efe6d2'; g.lineWidth = 12;} g.lineCap = 'round'; g.stroke();}
  // Straßenbegleitgrün: Korridore entlang A7 und A2 und das Innere des Kreuzes bis hinter die Außenrampen
  g.fillStyle = '#8cc566';
  g.fillRect(cx(-0.34), 0, cx(0.34) - cx(-0.34), h); g.fillRect(0, cz(-0.34), w, cz(0.34) - cz(-0.34));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {const p = outerPts(sx, sz, 0.11); g.beginPath(); g.moveTo(cx(0), cz(0)); for (const [x, z] of p) g.lineTo(cx(x), cz(z)); g.closePath(); g.fill();}
  // Teich mit Bach (Nordwest) und Dorfstraße (Südwest), Hofplatz (Südost), Rastplatz-Fläche
  g.fillStyle = '#d9cfa9'; g.beginPath(); g.ellipse(cx(-1.15), cz(-2.02), 0.3 * PXU, 0.2 * PXU, 0.2, 0, PI * 2); g.fill();
  g.strokeStyle = '#7fb5d6'; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx(-1.35), cz(-1.98)); g.bezierCurveTo(cx(-1.5), cz(-1.7), cx(-1.62), cz(-1.95), cx(-PX - 0.05), cz(-1.6)); g.stroke();
  g.strokeStyle = '#c9cbcc'; g.lineWidth = 26; g.beginPath(); g.moveTo(cx(-0.42), cz(2.15)); g.bezierCurveTo(cx(-0.9), cz(2.05), cx(-1.25), cz(2.3), cx(-PX - 0.05), cz(2.2)); g.stroke();
  g.lineWidth = 20; g.beginPath(); g.moveTo(cx(-1.1), cz(2.17)); g.lineTo(cx(-1.15), cz(1.62)); g.stroke();
  g.strokeStyle = '#efe6d2'; g.lineWidth = 14; g.beginPath(); g.moveTo(cx(1.3), cz(2.15)); g.bezierCurveTo(cx(1.5), cz(2.3), cx(1.7), cz(2.45), cx(PX + 0.05), cz(2.5)); g.stroke();
  if (FULL) {g.strokeStyle = '#c9cbcc'; g.lineWidth = 20; for (const [p0, p1, p2, p3] of [[[-2.05, -2.75], [-2.4, -2.4], [-2.7, -3.0], [-PX - 0.05, -2.6]], [[2.2, 2.65], [2.5, 2.3], [2.8, 2.9], [PX + 0.05, 2.5]], [[-2.3, 0.55], [-2.6, 0.75], [-2.8, 0.4], [-PX - 0.05, 0.62]]]) {g.beginPath(); g.moveTo(cx(p0[0]), cz(p0[1])); g.bezierCurveTo(cx(p1[0]), cz(p1[1]), cx(p2[0]), cz(p2[1]), cx(p3[0]), cz(p3[1])); g.stroke();}
    for (const [hx, hz] of HAMLETS) {g.fillStyle = '#d8d0c0'; g.beginPath(); g.ellipse(cx(hx), cz(hz), 0.3 * PXU, 0.26 * PXU, 0, 0, PI * 2); g.fill();}}
  g.fillStyle = '#d8d0c0'; g.beginPath(); g.roundRect(cx(1.12), cz(1.9), 0.42 * PXU, 0.36 * PXU, 18); g.fill();
  g.fillStyle = '#8cc566'; g.beginPath(); g.roundRect(cx(0.36), cz(-2.62), 0.95 * PXU, 1.04 * PXU, 30); g.fill();
});
add(new THREE.PlaneGeometry(2 * PX, 2 * PZ).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: land, roughness: 0.95}), 0, 0.0005, 0).castShadow = false;

// ---------- Fahrbahn-Texturen (dunkler Asphalt, weiße Markierung, A7 mit kräftigen roten Randlinien) ----------
const laneT = (lanes, red) => {const t = canvasTex(128, 512, (g, w, h) => {g.fillStyle = '#71767d'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1800; i++) {g.fillStyle = `rgba(${R() < 0.5 ? '0,0,0' : '255,255,255'},${R() * 0.06})`; g.fillRect(R() * w, R() * h, 2, 2);}
    g.fillStyle = '#ffffff'; g.fillRect(6, 0, 5, h); g.fillRect(w - 11, 0, 5, h); for (let k = 1; k < lanes; k++) for (let y = 0; y < h; y += 128) g.fillRect(k * w / lanes - 2, y, 4, 64);
    if (red) {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, 13, h); g.fillRect(w - 13, 0, 13, h);}}); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;};
const T3 = laneT(3, false), T3r = laneT(3, true), T1 = laneT(1, false);
const concrete = mat(0xe3e0da, 0.88);
function road(pts, w, tex, o = {}) {const pos = [], uv = [], top = [], wall = [], N = pts.length; let s = 0;
  for (let i = 0; i < N; i++) {const a = pts[Math.max(0, i - 1)], b = pts[Math.min(N - 1, i + 1)], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1, nx = -dz / l * w / 2, nz = dx / l * w / 2, p = pts[i];
    if (i) s += pts[i].distanceTo(pts[i - 1]); const lo = o.thick ? p.y - o.thick : 0.0004, v = s / (o.vs ?? 0.5);
    pos.push(p.x + nx, p.y, p.z + nz, p.x - nx, p.y, p.z - nz, p.x + nx, lo, p.z + nz, p.x - nx, lo, p.z - nz); uv.push(0, v, 1, v, 0, v, 1, v);}
  for (let i = 0; i < N - 1; i++) {const a = i * 4, b = a + 4; top.push(a, b, a + 1, a + 1, b, b + 1); wall.push(a + 2, b + 2, a, a, b + 2, b, a + 1, b + 1, a + 3, a + 3, b + 1, b + 3);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  const idx = o.walls === false ? top : top.concat(wall); g.setIndex(idx); g.addGroup(0, top.length, 0); if (o.walls !== false) g.addGroup(top.length, wall.length, 1); g.computeVertexNormals();
  return add(g, [new THREE.MeshStandardMaterial({map: tex, roughness: 0.78}), new THREE.MeshStandardMaterial({color: 0xe3e0da, roughness: 0.9, side: THREE.DoubleSide})]);}

// ---------- A7 (Nord–Süd) mit roten Randlinien und rotem Mittelstreifen ----------
for (const sx of [-1, 1]) road(line(z => V3(sx * (MED / 2 + CW / 2), YR, z), 2, -PZ, PZ), CW, T3r, {walls: false, vs: 0.6});
add(new THREE.BoxGeometry(MED, 0.004, 2 * PZ), mat(0x8cc566, 0.9), 0, 0.002, 0);
add(new THREE.BoxGeometry(0.009, 0.014, 2 * PZ), mat(RED, 0.45, 0, {emissive: RED, emissiveIntensity: 0.2}), 0, 0.011, 0);
// ---------- A2 (West–Ost) auf Damm, Brücke über die A7 ----------
for (const [x0, x1] of [[-PX, -0.25], [0.25, PX]]) road(line(x => V3(x, a2y(x), 0), 60, x0, x1), 2 * CW + MED + 0.03, T1, {vs: 3});
road(line(x => V3(x, B, 0), 4, -0.27, 0.27), 2 * CW + MED + 0.03, T1, {thick: 0.035, vs: 3});
for (const sz of [-1, 1]) road(line(x => V3(x, a2y(x) + 0.003, sz * (MED / 2 + CW / 2)), 80, -PX, PX), CW, T3, {walls: false, vs: 0.6});
for (const sx of [-1, 1]) add(new THREE.BoxGeometry(0.03, B - 0.035, 2 * CW + MED + 0.03), concrete, sx * 0.255, (B - 0.035) / 2, 0);
add(new THREE.BoxGeometry(0.014, B - 0.035, 0.24), concrete, 0, (B - 0.035) / 2, 0);
for (const sz of [-1, 1]) add(new THREE.BoxGeometry(0.56, 0.022, 0.008), concrete, 0, B + 0.011, sz * (CW + MED / 2 + 0.012));
add(new THREE.BoxGeometry(0.56, 0.012, 0.01), mat(0x9fc283, 0.9), 0, B + 0.006, 0);

// ---------- Schleifen und Außenrampen (Fahrtrichtung für die Autos merken) ----------
const ramps = [];
for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
  const P = [], C = [sx * LC, sz * LC];
  for (let i = 0; i <= 8; i++) {const t = i / 8, x = sx * (0.34 + t * (LC - 0.34)), z = sz * (0.19 + 0.04 * sstep(0, 1, t)); P.push([x, z]);}
  const a0 = Math.atan2(-sz, 0), dir = sx * sz;
  for (let i = 1; i <= 60; i++) {const a = a0 + dir * (i / 60) * 1.5 * PI; P.push([C[0] + Math.cos(a) * LR, C[1] + Math.sin(a) * LR]);}
  for (let i = 1; i <= 8; i++) {const t = i / 8, z = sz * (LC - t * (LC - 0.34)), x = sx * (0.23 - 0.04 * sstep(0, 1, t)); P.push([x, z]);}
  const n = P.length, pts = P.map(([x, z], i) => {const t = Math.min(1, Math.max(0, (i - 8) / (n - 17))); return V3(x, (i <= 8 ? yA2(x) : yA2(sx * LC) * (1 - sstep(0, 1, t))) + 0.0015, z);});
  ramps.push({pts, fwd: dir > 0}); road(pts, RW, T1, {vs: 0.5});
  const cv = new THREE.CatmullRomCurve3(OUT.map(([x, z]) => V3(sx * x, 0, sz * z)), false, 'centripetal'), qs = cv.getSpacedPoints(80).map((p, i) => V3(p.x, yA2(p.x) * (1 - i / 80) + 0.0015, p.z));
  ramps.push({pts: qs, fwd: dir < 0}); road(qs, RW, T1, {vs: 0.5});}
// Rastplatz-Zufahrt
const restPts = new THREE.CatmullRomCurve3(REST.map(([x, z]) => V3(x, 0, z)), false, 'centripetal').getSpacedPoints(60).map(p => V3(p.x, 0.0035, p.z));
road(restPts, 0.06, T1, {walls: false, vs: 0.5});

// ---------- Schilderbrücke über der A7 (Süd) ----------
const signTex = (draw, w = 512, h = 320) => canvasTex(w, h, (g, W_, H_) => {g.fillStyle = '#1f5bb4'; g.beginPath(); g.roundRect(0, 0, W_, H_, 22); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 9; g.beginPath(); g.roundRect(12, 12, W_ - 24, H_ - 24, 14); g.stroke(); draw(g, W_, H_);});
const shieldImg = n => {const c = document.createElement('canvas'); c.width = 160; c.height = 100; shieldDraw(n)(c.getContext('2d'), 160, 100); return c;};
const arrow = (g, x, y, rot) => {g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, -95); g.lineTo(-40, -35); g.lineTo(-12, -35); g.lineTo(-12, 90); g.lineTo(12, 90); g.lineTo(12, -35); g.lineTo(40, -35); g.closePath(); g.fill(); g.restore();};
const steel = mat(0xc4c8cf, 0.35, 0.7), back = mat(0xa9adb5, 0.5, 0.3);
{const G = new THREE.Group(); G.position.set(0, 0, 0.98); scene.add(G);
  for (const x of [-0.235, 0.235]) add(new THREE.BoxGeometry(0.018, 0.27, 0.018), steel, x, 0.135, 0, G);
  for (const y of [0.25, 0.215]) add(new THREE.BoxGeometry(0.49, 0.01, 0.012), steel, 0, y, 0, G);
  const s1 = signTex((g, w) => {g.drawImage(shieldImg(7), 34, 40, 120, 75); T(g, 'Hamburg', 40, 180, '700 72px "Inter Tight"', '#fff', 'left'); T(g, 'Hannover', 40, 258, '600 52px "Inter Tight"', '#fff', 'left'); arrow(g, w - 80, 160, 0);});
  const s2 = signTex((g, w) => {g.drawImage(shieldImg(2), 34, 40, 120, 75); T(g, 'Berlin', 40, 180, '700 72px "Inter Tight"', '#fff', 'left'); T(g, 'Dortmund', 40, 258, '600 52px "Inter Tight"', '#fff', 'left'); arrow(g, w - 80, 160, PI / 4);});
  for (const [x, t] of [[0.06, s1], [0.2, s2]]) add(new THREE.BoxGeometry(0.13, 0.082, 0.006), [back, back, back, back, new THREE.MeshStandardMaterial({map: t, roughness: 0.5}), back], x, 0.205, 0.01, G);
  for (const x of [-0.07, -0.2]) add(new THREE.BoxGeometry(0.13, 0.082, 0.006), back, x, 0.205, -0.01, G);}
// Wegweiser zum Rastplatz (blaues P am Rand der Richtungsfahrbahn Nord, vor der Ausfahrt)
{const t = signTex((g, w, h) => T(g, 'P', w / 2, h / 2 + 8, '800 230px "Inter Tight"', '#fff'), 256, 256);
  add(new THREE.CylinderGeometry(0.0035, 0.0035, 0.09, 8), steel, 0.27, 0.045, -1.58); add(new THREE.BoxGeometry(0.05, 0.05, 0.004), [back, back, back, back, new THREE.MeshStandardMaterial({map: t, roughness: 0.5}), back], 0.27, 0.095, -1.578);}

// ---------- Lärmschutzwand an der A7 vor dem Dorf (Südwest) ----------
{const z0 = 1.66, z1 = Math.min(PZ, 2.6) - 0.04, n = 18, panel = mat(0x9fc1b4, 0.4, 0, {transparent: true, opacity: 0.85});
  add(new THREE.BoxGeometry(0.006, 0.045, z1 - z0), panel, -0.255, 0.0225, (z0 + z1) / 2);
  for (let i = 0; i <= n; i++) add(new THREE.BoxGeometry(0.009, 0.05, 0.009), steel, -0.255, 0.025, z0 + (z1 - z0) * i / n);}

// ---------- Fahrzeuge: bunte Autos und Lkw, alle in Fahrtrichtung (Rechtsverkehr) ----------
const COL = [0x2f6fd1, 0xf2c230, 0x3aa36b, 0xffffff, 0xc9ccd1, 0x2b2f36, 0x58b8c9, 0xe9e4da, 0x1f3f7a, 0x8fbf4a, 0xf4f4f2];
const carM = COL.map(c => mat(c, 0.32, 0.15)), glassM = mat(0x2c3440, 0.12, 0.4), cabM = [0xffffff, 0x2f6fd1, 0xf2c230, 0x3aa36b, 0x1f3f7a].map(c => mat(c, 0.4, 0.1));
const boxM = [0xf6f6f4, 0xdfe3e8, 0x2f6fd1, 0xf2c230, 0xffffff, 0x9aa3ad].map(c => mat(c, 0.55, 0.05));
function vehicle(truck) {const G = new THREE.Group(); scene.add(G);
  if (truck) {const L = 0.13; add(rbox(L, 0.042, 0.034, 0.004), boxM[Math.floor(R() * boxM.length)], -0.012, 0.026, 0, G); add(rbox(0.03, 0.036, 0.032, 0.006), cabM[Math.floor(R() * cabM.length)], 0.068, 0.022, 0, G);
    add(new THREE.BoxGeometry(0.004, 0.014, 0.026), glassM, 0.083, 0.03, 0, G); G.userData.len = 0.16;}
  else {add(rbox(0.06, 0.014, 0.028, 0.006), carM[Math.floor(R() * carM.length)], 0, 0.011, 0, G); add(rbox(0.032, 0.012, 0.024, 0.006), glassM, -0.003, 0.021, 0, G); G.userData.len = 0.07;}
  return G;}
// Pfad mit Bogenlänge; place() stellt das Fahrzeug auf die Stelle s, Nase entlang der Tangente (auch bergauf und bergab)
function path(pts) {const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + pts[i].distanceTo(pts[i - 1])); return {pts, L, len: L.at(-1)};}
const _m = new THREE.Matrix4(), _up = V3(0, 1, 0);
function place(o, P, s) {s = Math.min(P.len - 1e-4, Math.max(1e-4, s)); let i = 1; while (P.L[i] < s) i++; const a = P.pts[i - 1], b = P.pts[i], t = (s - P.L[i - 1]) / (P.L[i] - P.L[i - 1]);
  o.position.lerpVectors(a, b, t); const f = b.clone().sub(a).normalize(), zA = f.clone().cross(_up).normalize(), yA = zA.clone().cross(f); _m.makeBasis(f, yA, zA); o.quaternion.setFromRotationMatrix(_m);}
const TOTAL = 180, DUR = TOTAL / 30, movers = [];
function lane(pts, speed, trucks, n) {const P = path(pts), used = [];
  for (let k = 0, tries = 0; k < n && tries < 200; tries++) {const s0 = 0.1 + R() * (P.len - 0.2 - speed * DUR); if (used.some(u => Math.abs(u - s0) < 0.22)) continue; used.push(s0); k++;
    const o = vehicle(trucks && R() < 0.55); movers.push({o, P, s0, v: speed});}}
// Fahrbahnen: Mitte c, Richtung d, rechte Spur = +1 (rechts von der Fahrtrichtung): Lkw und langsam, linke Spur schnell
const SP = {[1]: 0.1, [0]: 0.15, [-1]: 0.2};
for (const sx of [-1, 1]) {const c = sx * (MED / 2 + CW / 2), north = sx > 0; // Ost = Richtung Nord (−z), West = Richtung Süd (+z)
  for (const k of [-1, 0, 1]) {const xr = north ? 1 : -1, x = c + xr * k * CW / 3, pts = line(z => V3(x, YR, z), 2, north ? PZ : -PZ, north ? -PZ : PZ); lane(pts, SP[k], k === 1, Math.round((k === 1 ? 5 : 4) * PZ / 2.6));}}
for (const sz of [-1, 1]) {const c = sz * (MED / 2 + CW / 2), east = sz > 0; // Süd = Richtung Ost, Nord = Richtung West
  for (const k of [-1, 0, 1]) {const zr = east ? 1 : -1, z = c + zr * k * CW / 3, pts = line(x => V3(x, a2y(x) + 0.003, z), 160, east ? -PX : PX, east ? PX : -PX); lane(pts, SP[k], k === 1, Math.round((k === 1 ? 3 : 2) * PX / 1.8));}}
for (const {pts, fwd} of ramps) {const p = fwd ? pts : [...pts].reverse(), P = path(p), o = vehicle(false); movers.push({o, P, s0: P.len * (0.22 + R() * 0.2), v: 0.09});}
const pose = t => {for (const m of movers) place(m.o, m.P, m.s0 + m.v * t);};
pose(0);

// ---------- Rastplatz: Parkfläche, Lkw und Autos, Raststätte, Tankstelle ----------
{const lot = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#7b8087'; g.fillRect(0, 0, w, h); g.strokeStyle = '#ffffff'; g.lineWidth = 4;
    for (let i = 0; i < 9; i++) {const y = 40 + i * 52; g.beginPath(); g.moveTo(40, y); g.lineTo(260, y + 30); g.stroke();} for (let i = 0; i < 12; i++) {const x = 300 + (i % 6) * 34, y = i < 6 ? 60 : 300; g.strokeRect(x, y, 30, 64);}});
  add(new THREE.BoxGeometry(0.62, 0.004, 0.58), new THREE.MeshStandardMaterial({map: lot, roughness: 0.8}), 0.8, 0.002, -2.08);
  for (let i = 0; i < 6; i++) {const o = vehicle(true); o.position.set(0.68, 0.004, -2.32 + i * 0.1); o.rotation.y = -0.25;}
  for (let i = 0; i < 7; i++) {const o = vehicle(false); o.position.set(1.0 + (i % 4) * 0.045, 0.004, i < 4 ? -2.2 : -1.88); o.rotation.y = PI / 2;}
  const G = new THREE.Group(); G.position.set(1.18, 0, -2.08); scene.add(G); const glass = mat(0x6f8fb0, 0.15, 0.3);
  add(rbox(0.12, 0.055, 0.26, 0.004), mat(0xf7f5f0, 0.7), 0, 0.0275, 0, G); add(new THREE.BoxGeometry(0.004, 0.026, 0.22), glass, -0.061, 0.03, 0, G);
  add(new THREE.BoxGeometry(0.14, 0.008, 0.28), mat(0x5b626c, 0.6), 0, 0.059, 0, G); add(new THREE.BoxGeometry(0.03, 0.014, 0.04), mat(0xcfd3d8, 0.5, 0.3), 0.02, 0.07, 0.06, G);
  const F = new THREE.Group(); F.position.set(0.62, 0, -1.86); scene.add(F); const white = mat(0xffffff, 0.5), blue = mat(0x1f5bb4, 0.5);
  for (const [x, z] of [[-0.07, -0.04], [0.07, -0.04], [-0.07, 0.04], [0.07, 0.04]]) add(new THREE.CylinderGeometry(0.004, 0.004, 0.06, 8), white, x, 0.03, z, F);
  add(new THREE.BoxGeometry(0.2, 0.012, 0.13), white, 0, 0.066, 0, F); add(new THREE.BoxGeometry(0.202, 0.005, 0.132), blue, 0, 0.06, 0, F);
  for (const x of [-0.035, 0.035]) add(new THREE.BoxGeometry(0.012, 0.024, 0.02), mat(0xdfe3e8, 0.4, 0.2), x, 0.012, 0, F);
  add(new THREE.CylinderGeometry(0.004, 0.004, 0.16, 8), steel, 0.42, 0.08, -2.4); add(new THREE.BoxGeometry(0.05, 0.05, 0.004), [back, back, back, back, new THREE.MeshStandardMaterial({map: signTex((g, w, h) => T(g, 'P', w / 2, h / 2 + 8, '800 230px "Inter Tight"', '#fff'), 256, 256)}), back], 0.42, 0.165, -2.398);}

// ---------- Teich (Nordwest) mit Schilf ----------
{const s = new THREE.Shape(); for (let i = 0; i <= 40; i++) {const a = i / 40 * PI * 2, r = 1 + 0.12 * Math.sin(3 * a) + 0.06 * Math.cos(5 * a); s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * 0.24 * r, Math.sin(a) * 0.15 * r);}
  const w = add(new THREE.ShapeGeometry(s, 40).rotateX(-PI / 2), mat(0x6eaed4, 0.12, 0.1, {envMapIntensity: 1.4}), -1.15, 0.0035, -2.02); w.rotation.y = -0.2; w.castShadow = false;
  const reed = mat(0x6f8f4a, 0.8); for (let i = 0; i < 40; i++) {const a = R() * PI * 2, x = -1.15 + Math.cos(a) * 0.26, z = -2.02 + Math.sin(a) * 0.17; if (R() < 0.45) continue; const hh = 0.02 + R() * 0.02; add(new THREE.CylinderGeometry(0.0012, 0.0012, hh, 4), reed, x, hh / 2, z);}}

// ---------- Bäume: grüne Kugeln und dunkle Nadelbäume, im Kreuz, als Wäldchen und am Teich ----------
const segs = ramps.map(r => r.pts).concat([restPts]);
const nearRoad = (x, z, m = 0.07) => Math.abs(x) < 0.27 + m - 0.07 || Math.abs(z) < 0.27 + m - 0.07 || segs.some(p => p.some(q => (q.x - x) ** 2 + (q.z - z) ** 2 < m * m));
const blocked = [[-1.15, -2.02, 0.3], [0.8, -2.08, 0.42], [1.18, -2.08, 0.2], [0.62, -1.86, 0.16], [-1.2, 2.05, 0.5], [1.33, 2.08, 0.3], [1.05, 1.72, 0.12], ...HAMLETS.map(([x, z]) => [x, z, 0.36])];
const free = (x, z) => Math.abs(x) < PX - 0.06 && Math.abs(z) < PZ - 0.06 && !nearRoad(x, z) && !blocked.some(([bx, bz, r]) => (x - bx) ** 2 + (z - bz) ** 2 < r * r);
const leaf = [], cone = [];
for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (let i = 0; i < 11; i++) {const a = R() * PI * 2, r = Math.sqrt(R()) * 0.17; leaf.push([sx * LC + Math.cos(a) * r, sz * LC + Math.sin(a) * r]);}
for (const [gx, gz, n, rr, conif] of [[-1.3, 0.75, 46, 0.38, 0.5], [1.3, -0.72, 40, 0.34, 0.3], [-1.32, -0.78, 34, 0.3, 0.6], [1.28, 0.8, 30, 0.3, 0.2], [-0.7, -1.45, 18, 0.22, 0.4], [1.45, -1.55, 22, 0.25, 0.7],
  [-1.55, -2.3, 16, 0.22, 0.3], [-0.75, 2.4, 10, 0.18, 0.2], [1.6, 1.55, 14, 0.2, 0.5], [0.75, -1.6, 8, 0.12, 0.2],
  ...(FULL ? [[-2.45, -1.25, 60, 0.5, 0.6], [2.45, 1.25, 55, 0.5, 0.4], [-2.4, 1.6, 40, 0.42, 0.3], [2.35, -2.55, 50, 0.5, 0.6], [-2.2, -3.7, 50, 0.55, 0.5], [1.5, -3.7, 40, 0.45, 0.4],
    [-0.85, -3.4, 22, 0.3, 0.2], [2.5, 3.6, 40, 0.45, 0.3], [-2.3, 3.6, 40, 0.45, 0.5], [0.95, 3.6, 18, 0.3, 0.2], [2.6, -0.65, 30, 0.38, 0.5], [-1.0, 3.3, 14, 0.25, 0.3], [0.9, -2.9, 14, 0.25, 0.3],
    ...Array.from({length: 26}, (_, i) => {const a = R() * PI * 2, d = 4.2 + R() * 1.6; return [Math.max(-3.6, Math.min(3.6, Math.cos(a) * d * 0.75)), Math.max(-5.8, Math.min(5.8, Math.sin(a) * d)), 30, 0.45, 0.5];})] : [])])
  for (let i = 0, t = 0; i < n && t < 400; t++) {const a = R() * PI * 2, r = Math.sqrt(R()) * rr, x = gx + Math.cos(a) * r, z = gz + Math.sin(a) * r; if (!free(x, z)) continue; (R() < conif ? cone : leaf).push([x, z]); i++;}
for (const [x, z] of [[-0.95, -1.95], [-1.0, -2.2], [-1.4, -1.85]]) leaf.push([x, z]);
{const M = new THREE.Matrix4(), q = new THREE.Quaternion(), greens = [0x5f9a45, 0x74ab52, 0x4f8a3c, 0x8cbf5e].map(c => mat(c, 0.75)), stemM = mat(0x8a6a4c, 0.8);
  greens.forEach((m, ci) => {const list = leaf.filter((_, i) => i % 4 === ci), crowns = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), m, list.length), stems = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.004, 0.005, 1, 6), stemM, list.length);
    list.forEach(([x, z], i) => {const r = 0.028 + R() * 0.02; M.compose(V3(x, 0.04 + r, z), q, V3(r, r * 1.08, r)); crowns.setMatrixAt(i, M); M.compose(V3(x, 0.022, z), q, V3(1, 0.044, 1)); stems.setMatrixAt(i, M);});
    for (const im of [crowns, stems]) {im.castShadow = im.receiveShadow = true; scene.add(im);}});
  const cm = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 1, 10), mat(0x3f6e3c, 0.8), cone.length);
  cone.forEach(([x, z], i) => {const r = 0.022 + R() * 0.01, hh = 0.09 + R() * 0.05; M.compose(V3(x, 0.012 + hh / 2, z), q, V3(r, hh, r)); cm.setMatrixAt(i, M);}); cm.castShadow = cm.receiveShadow = true; scene.add(cm);}

// ---------- Dorf mit Kirche (Südwest) und Bauernhof mit Silo und Traktor (Südost) ----------
const roofs = [0x545a63, 0x6b7380, 0x8b7262, 0x4a5058].map(c => mat(c, 0.7)), walls = [0xf8f5ee, 0xefe6d6, 0xe8eef2, 0xf3ead8, 0xdfe8dc].map(c => mat(c, 0.75));
const winT = canvasTex(128, 64, (g, w, h) => {g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#6d7f94'; for (let i = 0; i < 3; i++) g.fillRect(14 + i * 40, 22, 20, 24);});
function house(x, z, ry, w = 0.09, d = 0.07, h = 0.055) {const G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = ry; scene.add(G); const wm = walls[Math.floor(R() * walls.length)];
  add(new THREE.BoxGeometry(w, h, d), [wm, wm, wm, wm, new THREE.MeshStandardMaterial({map: winT, color: wm.color, roughness: 0.75}), new THREE.MeshStandardMaterial({map: winT, color: wm.color, roughness: 0.75})], 0, h / 2, 0, G);
  add(prismGeo(w + 0.012, 0.045, d + 0.014), roofs[Math.floor(R() * roofs.length)], 0, h, 0, G); return G;}
for (const [x, z, ry] of [[-0.62, 2.05, 0.1], [-0.78, 2.27, 0.05], [-0.92, 1.96, -0.1], [-1.02, 2.36, 0.15], [-1.32, 2.0, 0.08], [-1.45, 2.38, -0.05], [-1.6, 2.1, 0.12], [-1.25, 1.75, 1.5], [-0.98, 1.72, 1.6], [-1.68, 2.42, 0.1]]) house(x, z, ry);
for (const [hx, hz, n] of HAMLETS) for (let i = 0; i < n; i++) {const a = i / n * PI * 2 + R() * 0.4, r = 0.12 + R() * 0.14; house(hx + Math.cos(a) * r, hz + Math.sin(a) * r, R() * 0.4 - 0.2 + (i % 2) * PI / 2);}
{const G = new THREE.Group(); G.position.set(-1.18, 0, 2.2); scene.add(G); const wm = mat(0xf6f1e6, 0.75), rf = mat(0x4f5660, 0.7);
  add(new THREE.BoxGeometry(0.16, 0.07, 0.08), wm, 0, 0.035, 0, G); add(prismGeo(0.172, 0.055, 0.094), rf, 0, 0.07, 0, G);
  add(new THREE.BoxGeometry(0.05, 0.16, 0.05), wm, -0.1, 0.08, 0, G); add(new THREE.ConeGeometry(0.038, 0.1, 4).rotateY(PI / 4), rf, -0.1, 0.21, 0, G);
  const clock = canvasTex(64, 64, (g, w, h) => {g.fillStyle = '#2d3440'; g.beginPath(); g.arc(32, 32, 28, 0, PI * 2); g.fill(); g.strokeStyle = '#e8d6a0'; g.lineWidth = 4; g.beginPath(); g.moveTo(32, 32); g.lineTo(32, 12); g.moveTo(32, 32); g.lineTo(46, 36); g.stroke();});
  add(new THREE.PlaneGeometry(0.026, 0.026), new THREE.MeshStandardMaterial({map: clock, roughness: 0.5}), -0.1, 0.13, 0.0255, G);}
{const G = new THREE.Group(); G.position.set(1.33, 0, 2.08); scene.add(G); const barn = mat(0x8c6b52, 0.8), rf = mat(0x5a5f66, 0.7);
  add(new THREE.BoxGeometry(0.22, 0.07, 0.11), barn, 0, 0.035, -0.06, G); add(prismGeo(0.235, 0.06, 0.125), rf, 0, 0.07, -0.06, G);
  add(new THREE.BoxGeometry(0.11, 0.055, 0.08), mat(0xf6f1e6, 0.75), -0.06, 0.0275, 0.09, G); add(prismGeo(0.12, 0.04, 0.092), mat(0x6b7380, 0.7), -0.06, 0.055, 0.09, G);
  add(new THREE.CylinderGeometry(0.03, 0.03, 0.16, 20), mat(0xe9ecef, 0.4, 0.3), 0.14, 0.08, 0.06, G); add(new THREE.SphereGeometry(0.03, 20, 10, 0, PI * 2, 0, PI / 2), mat(0xc9ced4, 0.4, 0.4), 0.14, 0.16, 0.06, G);}
{const G = new THREE.Group(); G.position.set(1.05, 0, 1.72); G.rotation.y = 0.6; scene.add(G); const g1 = mat(0x3a9a55, 0.5, 0.1), tyre = mat(0x23262b, 0.8);
  add(rbox(0.045, 0.018, 0.026, 0.004), g1, 0, 0.022, 0, G); add(rbox(0.02, 0.022, 0.024, 0.003), mat(0x2c3440, 0.2, 0.3), -0.008, 0.042, 0, G);
  for (const [x, r] of [[-0.016, 0.014], [0.018, 0.009]]) for (const z of [-0.016, 0.016]) add(new THREE.CylinderGeometry(r, r, 0.008, 14).rotateX(PI / 2), tyre, x, r, z, G);}

// ---------- Kamera ----------
cam.fov = 28; cam.updateProjectionMatrix();
const ALL = [V3(-PX - 0.08, -0.19, -PZ - 0.08), V3(PX + 0.08, -0.19, -PZ - 0.08), V3(-PX - 0.08, -0.19, PZ + 0.08), V3(PX + 0.08, -0.19, PZ + 0.08), V3(-PX, 0.05, -PZ), V3(PX, 0.05, -PZ), V3(0, 0.27, 0.98)];
const VIEWS = {
  1: {pts: ALL, az: 8, el: 40, band: {x0: 40, x1: 1040, y0: 500, y1: 1410}, blur: 1.6},
  2: {pts: [V3(-0.75, 0, -0.75), V3(0.75, 0, -0.75), V3(-0.75, 0, 0.9), V3(0.75, 0, 0.9), V3(0, 0.27, 1.0)], az: 26, el: 36, band: {x0: 10, x1: 1070, y0: 500, y1: 1420}, blur: 5},
  4: {pts: [V3(-1.62, 0, -1.62), V3(1.62, 0, -1.62), V3(-1.62, 0, 1.62), V3(1.62, 0, 1.62), V3(0, 0.27, 0.98)], az: 6, el: 52, band: {x0: 0, x1: 1080, y0: 600, y1: 1420}, blur: 3},
  5: {pts: [V3(-1.6, 0, -1.6), V3(1.6, 0, -1.6), V3(-1.6, 0, 1.6), V3(1.6, 0, 1.6)], az: 0, el: 82, band: {x0: 0, x1: 1080, y0: 560, y1: 1400}, blur: 0.8},
  3: {pts: ALL, az: 0, el: 64, band: {x0: 40, x1: 1040, y0: 520, y1: 1400}, blur: 1.2}};
const VW = VIEWS[VIEW] || VIEWS[1], ANIM = ANIMV.length > 0, VA = VIEWS[ANIMV[0] === '1' && ANIMV.length === 1 ? '1' : ANIMV[0]] || VIEWS[1], VB = VIEWS[ANIMV[1] || '2'];
const poseOf = V => {fitCam(cam, V.pts, V.az, V.el, V.band); const d = V3(0, 0, -1).applyQuaternion(cam.quaternion), k = -cam.position.y / d.y; return {p: cam.position.clone(), t: cam.position.clone().addScaledVector(d, k)};};
const PA = poseOf(VA), PB = poseOf(VB);
fitCam(cam, VW.pts, VW.az, VW.el, VW.band);
const cam0 = {p: cam.position.clone(), t: new THREE.Vector3()}; {const d = V3(0, 0, -1).applyQuaternion(cam.quaternion); const k = -cam.position.y / d.y; cam0.t.copy(cam.position).addScaledVector(d, k);}
// Vorschau: langsam um den Zielpunkt kreisen (6°) und etwas näher heran
function camAt(t) {if (ANIM) {const u = Math.min(1, Math.max(0, (t - 0.6) / (DUR - 1.2))), e = u * u * u * (u * (6 * u - 15) + 10); cam.position.lerpVectors(PA.p, PB.p, e); cam.lookAt(new THREE.Vector3().lerpVectors(PA.t, PB.t, e));
    const bl = VA.blur + (VB.blur - VA.blur) * e; hp.uniforms.h.value = bl / 1080; vp.uniforms.v.value = bl / 1920; return;}
  const u = t / DUR, e = u * u * (3 - 2 * u), off = cam0.p.clone().sub(cam0.t); off.applyAxisAngle(_up, -e * 6 * PI / 180).multiplyScalar(1 - 0.05 * e); cam.position.copy(cam0.t).add(off); cam.lookAt(cam0.t);}
if (CLEAN) {document.getElementById('ov').style.display = 'none'; document.getElementById('shade').style.display = 'none';}
else if (FULL) {await overlay('light', '247,244,238'); document.getElementById('shade').style.background = 'linear-gradient(to bottom,rgba(247,244,238,.72) 0,rgba(247,244,238,.55) 250px,rgba(247,244,238,.16) 420px,transparent 520px),linear-gradient(to top,rgba(247,244,238,.78) 0,rgba(247,244,238,.58) 250px,rgba(247,244,238,.18) 410px,transparent 510px)';}
else {await overlay('light', '230,230,226'); document.getElementById('shade').style.background = 'linear-gradient(to bottom,rgba(188,211,230,.96) 0,rgba(195,215,231,.82) 330px,rgba(203,220,232,.3) 470px,transparent 590px),linear-gradient(to top,rgba(236,216,194,.97) 0,rgba(236,216,194,.84) 330px,rgba(236,216,194,.4) 470px,transparent 590px)';}
// Schlüsselbilder (Storyboard, kf=1|2|9|10): Texte je Station
const KF = {1: {title: 'Warum heißt die A7<br>eigentlich A7?', sub: 'Auf jedem Schild steht eine Nummer, und keine davon ist zufällig'},
  2: {num: '1975', small: 'Seit 1975 folgen die Nummern einem festen System', sub: 'Man muss nur wissen, wie man es liest'},
  9: {title: 'Hier treffen<br>Nord–Süd und West–Ost', sub: 'Die A7 kreuzt die A2, die ungerade Nummer die gerade'},
  10: {title: 'Welche Autobahn fährst<br>du am häufigsten?', sub: 'Schreib deine Nummer in die Kommentare'}}[Q.get('kf')];
if (KF && !CLEAN) setTexts(KF);
const comp = new EffectComposer(renderer); comp.setPixelRatio(1); comp.setSize(1080, 1920); comp.addPass(new RenderPass(scene, cam));
const hp = new ShaderPass(HorizontalTiltShiftShader), vp = new ShaderPass(VerticalTiltShiftShader);
hp.uniforms.h.value = VW.blur / 1080; vp.uniforms.v.value = VW.blur / 1920; hp.uniforms.r.value = vp.uniforms.r.value = 0.52; comp.addPass(hp); comp.addPass(vp); comp.addPass(new OutputPass());
window.TOTAL = TOTAL;
window.renderFrame = f => {const t = f / 30; pose(t); camAt(t); comp.render();};
window.renderFrame(0); window.ready = true;
