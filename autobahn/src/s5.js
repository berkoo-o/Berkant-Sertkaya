// Stiltest 5 (Autobahn, 12.12.2026): Höhenschichtenmodell aus gelaserten Birkenholz-Schichten auf dunklem Sockel, Streiflicht von Westen.
// Alpen und Mittelgebirge als Stufen, Autobahnen als weiße Acrylstreifen (zweistellige schmaler), die A7 rot, Flüsse blau, Städte weiße Klötzchen, Wälder als Schaumkugeln.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, ll, loadGermany, ROUTES, RIVERS, CITIES, smoothLine, inPoly, shieldDraw, fitCam} from './common.js';
import {ROUTES2, RIVERS2, LAKES, MORE_CITIES, setRelief, heightXZ, ribbonY, maskCanvas, levelShapes, routePoint} from './map.js';
await fontsReady(); setRelief(1.75);
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.95, sky: 0xfff4e6, ground: 0x2a2420, hemi: 0.55, key: 3.4, keyCol: 0xffe2c0, shadowR: 2, env: 0.35});
key.position.set(-6, 3.4, -1.6); key.target.position.set(0, 0, 0.1); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 20}); key.shadow.normalBias = 0.03; key.shadow.bias = -0.0008;
document.body.style.background = 'radial-gradient(ellipse 100% 62% at 50% 52%,#3a332d 0%,#1d1a18 55%,#0c0b0a 100%)';
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};

const geo = await loadGermany(), OUT = geo.outline;
// ---------- dunkler Sockel mit Nordpfeil, Maßstab und Messingschild ----------
const BW = 4.05, BD = 5.3, BZ = 0.04, BASE = 0.03, L = 0.021, HS = 0.34;
add(rbox(BW, 0.22, BD, 0.02), mat(0x2b2a2e, 0.7), 0, -0.11, BZ);
{const t = canvasTex(1024, 1024, (g, w, h) => {g.clearRect(0, 0, w, h); g.strokeStyle = g.fillStyle = 'rgba(236,228,214,.85)'; g.lineWidth = 6;
    g.beginPath(); g.moveTo(160, 120); g.lineTo(200, 300); g.lineTo(160, 260); g.lineTo(120, 300); g.closePath(); g.fill(); T(g, 'N', 160, 70, '700 64px "Inter Tight"', 'rgba(236,228,214,.9)');
    g.fillRect(360, 250, 520, 6); for (let i = 0; i <= 4; i++) g.fillRect(360 + i * 130 - 3, i % 2 ? 236 : 226, 6, i % 2 ? 20 : 30);
    for (let i = 0; i < 4; i += 2) g.fillRect(360 + i * 130, 250, 130, 18);
    ['0', '50', '100', '150', '200 km'].forEach((s, i) => T(g, s, 360 + i * 130, 200, '600 34px Poppins', 'rgba(236,228,214,.85)'));});
  const p = add(new THREE.PlaneGeometry(1.0, 1.0).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.6}), 1.38, 0.0015, -2.28); p.castShadow = false;}
{const plate = canvasTex(1024, 160, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#d9b76a'); gr.addColorStop(0.5, '#f0d48c'); gr.addColorStop(1, '#b8954c'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    T(g, 'BUNDESAUTOBAHNEN', 60, h / 2 - 18, '800 52px "Inter Tight"', '#3d2f15', 'left'); T(g, 'Höhenschichten · Modell vereinfacht', 60, h / 2 + 32, '600 30px Poppins', '#5a4622', 'left');});
  add(new THREE.BoxGeometry(1.7, 0.13, 0.008), mat(0xd9b76a, 0.35, 0.6, {map: plate}), -1.1, -0.11, BZ + BD / 2 + 0.004);}

// ---------- Gelände: gelaserte Birkenschichten aus Höhenlinien (Marching Squares), Kanten dunkel gebrannt ----------
const hs = (x, z) => Math.pow(Math.max(0, heightXZ(x, z)), 0.8) * HS;
const hq = (x, z) => Math.floor(hs(x, z) / L + 0.25) * L;
const X0 = -1.9, X1 = 1.89, Z0 = -2.46, Z1 = 2.54, CELL = 0.0075, NX = Math.round((X1 - X0) / CELL), NZ = Math.round((Z1 - Z0) / CELL);
{const mc = maskCanvas(OUT, X0, X1, Z0, Z1, NX), md = mc.getContext('2d').getImageData(0, 0, NX, NZ).data, V = new Float32Array(NX * NZ);
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) {const k = j * NX + i, x = X0 + (i + 0.5) * CELL, z = Z0 + (j + 0.5) * CELL; V[k] = md[k * 4] > 127 ? hs(x, z) + 0.25 * L : -1;}
  const toXZ = (u, v) => [X0 + u * CELL, Z0 + v * CELL];
  const top = [mat(0xecd9b6, 0.82), mat(0xe1cba3, 0.82)], edge = mat(0x5c3f29, 0.9);
  for (let lv = 1; lv < 30; lv++) {const shapes = levelShapes(V, NX, NZ, lv * L, toXZ, 0.0004); if (!shapes.length) break;
    const g = new THREE.ExtrudeGeometry(shapes, {depth: L, bevelEnabled: false}); g.rotateX(-PI / 2); add(g, [top[lv % 2], edge], 0, BASE + (lv - 1) * L, 0);}}
// unterste Platte (Umriss Deutschland)
{const sh = new THREE.Shape(OUT.map(([x, z]) => new THREE.Vector2(x, -z))), g = new THREE.ExtrudeGeometry(sh, {depth: BASE, bevelEnabled: false}); g.rotateX(-PI / 2);
  add(g, [mat(0xe8d5b0, 0.82), mat(0x5c3f29, 0.9)], 0, 0, 0);}

// ---------- Flüsse, Seen, Autobahnen (über Stufen hinweg auf der höheren Schicht) ----------
const over = (x, z, r) => Math.max(hq(x, z), hq(x + r, z), hq(x - r, z), hq(x, z + r), hq(x, z - r));
const drape = (lonlat, w, lift, th, m, n = 520) => {const p = smoothLine(lonlat, 1, n); return add(ribbonY(p, w, (x, z) => BASE + over(x, z, w * 0.9 + 0.006) + lift, th), m);};
const water = mat(0x7eaed0, 0.35, 0.1);
for (const r of [...Object.values(RIVERS), ...Object.values(RIVERS2)]) drape(r, 0.011, 0.0015, 0.0015, water, 260).castShadow = false;
for (const [lo, la, rx, rz, a] of LAKES) {const [x, z] = ll(lo, la), e = add(new THREE.CircleGeometry(1, 40).rotateX(-PI / 2), water, x, BASE + hq(x, z) + 0.002, z); e.scale.set(rx * 0.4014, 1, rz * 0.64); e.rotation.y = a; e.castShadow = false;}
const white = mat(0xf7f6f2, 0.45), grey = mat(0xd4d2cc, 0.5), redM = mat(RED, 0.45, 0, {emissive: RED, emissiveIntensity: 0.16});
for (const r of Object.values(ROUTES2)) drape(r, 0.014, 0.004, 0.004, grey, 300);
for (const [n, r] of Object.entries(ROUTES)) n !== '7' && drape(r, 0.024, 0.006, 0.006, white);
drape(ROUTES[7], 0.034, 0.011, 0.011, redM, 700);

// ---------- Städte (weiße Klötzchen), Wälder (Schaumkugeln, vor allem im Bergland) ----------
const lineS = [...Object.values(ROUTES), ...Object.values(ROUTES2)].map(r => smoothLine(r, 1, 160));
const nearRoad = (x, z, d) => lineS.some(p => p.some(q => (q[0] - x) ** 2 + (q[1] - z) ** 2 < d * d));
const BIG = {Berlin: 1.7, Hamburg: 1.35, München: 1.35, Köln: 1.15, Frankfurt: 1.2};
const blocks = [];
for (const [name, [lo, la]] of Object.entries({...CITIES, ...MORE_CITIES})) {if (name === 'Flensburg' || name === 'Füssen') continue; const [cx, cz] = ll(lo, la), s = BIG[name] ?? (CITIES[name] ? 0.85 : 0.5);
  for (let i = 0, t = 0; i < Math.round(4 + s * 8) && t < 80; t++) {const a = R() * PI * 2, r = Math.sqrt(R()) * 0.075 * s, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r * 0.9; if (nearRoad(x, z, 0.022)) continue; i++;
    const w = 0.012 + R() * 0.012, h = 0.01 + R() * 0.028 * s; blocks.push([x, z, w, h, w * (0.8 + R() * 0.6)]);}}
{const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat(0xffffff, 0.6), blocks.length), M = new THREE.Matrix4();
  blocks.forEach(([x, z, w, h, d], i) => {M.compose(V3(x, BASE + over(x, z, w) + h / 2, z), new THREE.Quaternion(), V3(w, h, d)); im.setMatrixAt(i, M);}); im.castShadow = im.receiveShadow = true; scene.add(im);}
{const trees = []; for (let k = 0; k < 40000 && trees.length < 1500; k++) {const x = X0 + R() * (X1 - X0), z = Z0 + R() * (Z1 - Z0); if (!inPoly(x, z, OUT)) continue;
    const hh = heightXZ(x, z), dens = 0.12 + hh * 2.2 + 0.4 * Math.max(0, Math.sin(x * 6.1 + 1.3) * Math.cos(z * 5.3 - 0.7)); if (R() > dens * 0.35) continue;
    if (nearRoad(x, z, 0.03) || Object.values({...CITIES, ...MORE_CITIES}).some(([lo, la]) => {const [cx, cz] = ll(lo, la); return (cx - x) ** 2 + (cz - z) ** 2 < 0.012;})) continue;
    trees.push([x, z, 0.008 + R() * 0.006]);}
  const cols = [0x7d9466, 0x6f875c, 0x92a679].map(c => mat(c, 0.95));
  cols.forEach((m, ci) => {const list = trees.filter((_, i) => i % 3 === ci), im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), m, list.length), M = new THREE.Matrix4();
    list.forEach(([x, z, r], i) => {M.compose(V3(x, BASE + hq(x, z) + r * 0.9, z), new THREE.Quaternion(), V3(r, r, r)); im.setMatrixAt(i, M);}); im.castShadow = im.receiveShadow = true; scene.add(im);});}

// ---------- Nummernschilder auf Stäben: einstellige größer, die 7 in Rot ----------
const poleM = mat(0xb9bcc4, 0.35, 0.6);
function shield(n, x, z, s) {const G = new THREE.Group(); G.position.set(x, BASE + over(x, z, 0.03), z - 0.03); scene.add(G); const red = n === '7';
  add(new THREE.CylinderGeometry(0.0035, 0.0035, 0.12 * s, 8), poleM, 0, 0.06 * s, 0, G);
  const t = canvasTex(320, 180, shieldDraw(n, '#1f5bb4', red));
  add(new THREE.BoxGeometry(0.1 * s * (String(n).length > 1 ? 1.25 : 1), 0.056 * s, 0.006), [mat(0xffffff), mat(0xffffff), mat(0xffffff), mat(0xffffff), new THREE.MeshStandardMaterial({map: t, roughness: 0.45}), mat(0xdfe3ea)], 0, 0.12 * s + 0.024 * s, 0.004, G);}
const SH1 = {1: [8.4, 52.7], 2: [11.0, 52.2], 3: [12.7, 48.8], 4: [12.2, 50.88], 5: [8.1, 48.5], 6: [10.6, 49.3], 7: [9.72, 51.45], 8: [11.2, 48.25], 9: [11.9, 50.6]};
const nearest = (r, lo, la) => {const [x, z] = ll(lo, la); let b = null, d = 1e9; for (const p of smoothLine(r, 1, 200)) {const e = Math.hypot(p[0] - x, p[1] - z); if (e < d) {d = e; b = p;}} return b;};
for (const [n, [lo, la]] of Object.entries(SH1)) {const p = nearest(ROUTES[n], lo, la); shield(n, p[0], p[1], n === '7' ? 2.5 : 1.9);}
for (const [n, u] of [[20, 0.35], [24, 0.5], [44, 0.55], [45, 0.45], [61, 0.55], [81, 0.62], [93, 0.3], [14, 0.4], [96, 0.55]]) {const p = routePoint(ROUTES2[n], u); shield(n, p[0], p[1], 1.25);}

// ---------- Kamera ----------
cam.fov = 26; cam.updateProjectionMatrix();
const pts = [V3(-BW / 2, -0.2, BZ - BD / 2), V3(BW / 2, -0.2, BZ - BD / 2), V3(-BW / 2, -0.22, BZ + BD / 2), V3(BW / 2, -0.22, BZ + BD / 2), V3(0, 0.4, -2.3)];
fitCam(cam, pts, -16, 38, {x0: 20, x1: 1060, y0: 470, y1: 1490});
await overlay('dark', '14,12,11');
renderer.render(scene, cam); window.ready = true;
