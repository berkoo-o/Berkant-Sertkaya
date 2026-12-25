// Stiltest 3 (Autobahn, 12.12.2026): Straßenatlas von oben im Knolling-Look. Eine gefaltete Deutschlandkarte auf blauem Papier, harte Sonnenschatten,
// der rote Faden liegt als echter roter Faden mit zwei Pinnnadeln auf der A7 (Flensburg–Füssen); daneben Spielzeugauto, Lineal, Bleistift und ein A7-Schild als Magnet.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, ll, loadGermany, ROUTES, RIVERS, CITIES, smoothLine, shieldDraw} from './common.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.9, sky: 0xffffff, ground: 0xa9b6cb, hemi: 0.7, key: 3.6, keyCol: 0xfff3e2, shadowR: 1.0, env: 0.3});
key.position.set(-6, 4, -3); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 5, bottom: -5});
document.body.style.background = '#bcd0e8';
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
// Papier als Untergrund
const paperT = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#bcd0e8'; g.fillRect(0, 0, w, h); for (let i = 0; i < 30000; i++) {const v = R() < 0.5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},.035)`; g.fillRect(R() * w, R() * h, 2, 2);}}, {rep: [3, 5]});
add(new THREE.PlaneGeometry(12, 20).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: paperT, roughness: 0.95}), 0, 0, 0).castShadow = false;

// ---------- gefaltete Karte mit gedruckter Deutschlandkarte ----------
const geo = await loadGermany(), K = 0.6, MW = 2.9, MD = 3.75, MZ = 0.25, PXU = 520;   // PXU: Pixel pro Einheit auf der Karte
const tx = (x) => (x + MW / 2) * PXU, tz = (z) => (z - MZ + MD / 2) * PXU;           // Weltkoordinaten (Karte) -> Texturpixel
const mapT = canvasTex(Math.round(MW * PXU), Math.round(MD * PXU), (g, w, h) => {
  g.fillStyle = '#ebe7de'; g.fillRect(0, 0, w, h);
  // Deutschland hell, mit Bundesgebiet leicht getönt
  const pathOf = pts => {g.beginPath(); pts.forEach(([x, z], i) => {const X = tx(x * K), Y = tz(z * K); i ? g.lineTo(X, Y) : g.moveTo(X, Y);}); g.closePath();};
  pathOf(geo.outline); g.fillStyle = '#fbf6e9'; g.fill(); g.lineWidth = 7; g.strokeStyle = '#b9a9c9'; g.setLineDash([22, 10]); g.stroke(); g.setLineDash([]);
  // Wälder als blasse grüne Flecken
  g.save(); pathOf(geo.outline); g.clip(); for (let i = 0; i < 70; i++) {const x = R() * w, y = R() * h, r = 30 + R() * 80; g.fillStyle = 'rgba(160,196,140,.28)'; g.beginPath(); g.ellipse(x, y, r, r * (0.6 + R() * 0.5), R() * 3, 0, 7); g.fill();} g.restore();
  const line = (lonlat, lw, col) => {const p = smoothLine(lonlat, K, 240); g.beginPath(); p.forEach(([x, z], i) => i ? g.lineTo(tx(x), tz(z)) : g.moveTo(tx(x), tz(z))); g.lineWidth = lw; g.strokeStyle = col; g.lineJoin = g.lineCap = 'round'; g.stroke();};
  for (const r of Object.values(RIVERS)) line(r, 7, '#8fb8d8');
  for (const r of Object.values(ROUTES)) line(r, 17, '#5a4a2a');
  for (const r of Object.values(ROUTES)) line(r, 11, '#f2b33d');
  // Städte als Punkte mit Namen
  for (const [n, [lo, la]] of Object.entries(CITIES)) {const [x, z] = ll(lo, la, K); g.fillStyle = '#2b2b38'; g.beginPath(); g.arc(tx(x), tz(z), 9, 0, 7); g.fill();
    const left = ['Kassel', 'Frankfurt', 'Stuttgart'].includes(n), on7 = ['Hamburg', 'Hannover', 'Würzburg', 'Ulm', 'Flensburg', 'Füssen'].includes(n), X = tx(x) + (left ? -18 : on7 ? 26 : 16), Y = tz(z) - 18;
    g.font = '600 30px Poppins'; g.textAlign = left ? 'right' : 'left'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 9; g.strokeStyle = '#fbf6e9'; g.strokeText(n, X, Y); g.fillStyle = '#2b2b38'; g.fillText(n, X, Y);}
  // gedruckte Nummernschilder an jeder Strecke
  const SH = {1: [8.4, 52.7], 2: [11.0, 52.2], 3: [12.7, 48.8], 4: [12.2, 50.88], 5: [8.1, 48.5], 6: [10.6, 49.3], 8: [11.2, 48.25], 9: [11.9, 50.6]};
  for (const [n, [lo, la]] of Object.entries(SH)) {const [x, z] = ll(lo, la, K), c = document.createElement('canvas'); c.width = 96; c.height = 58; shieldDraw(n)(c.getContext('2d'), 96, 58); g.drawImage(c, tx(x) - 48, tz(z) - 29);}
  // Falzlinien
  g.strokeStyle = 'rgba(80,70,60,.18)'; g.lineWidth = 3; for (const f of [1 / 3, 2 / 3]) {g.beginPath(); g.moveTo(w * f, 0); g.lineTo(w * f, h); g.stroke();} g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke();
  // Titelfeld der Karte
  g.fillStyle = '#1f5bb4'; g.fillRect(50, 50, 470, 120); T(g, 'AUTOBAHNEN', 285, 92, '800 46px "Inter Tight"', '#fff'); T(g, 'Deutschland', 285, 140, '600 32px Poppins', '#dbe6ff');});
// sechs Felder mit leichtem Knick (Zickzack der Falten), damit die Karte nicht wie ein Brett wirkt
{const cols = 3, rows = 2, fw = MW / cols, fd = MD / rows;
  for (let i = 0; i < cols; i++) for (let k = 0; k < rows; k++) {const gg = new THREE.PlaneGeometry(fw, fd, 1, 1); gg.rotateX(-PI / 2);
    const uv = gg.attributes.uv; for (let v = 0; v < uv.count; v++) uv.setXY(v, (i + uv.getX(v)) / cols, 1 - (k + 1 - uv.getY(v)) / rows);
    const p = gg.attributes.position; for (let v = 0; v < p.count; v++) {const lx = p.getX(v) / fw + 0.5; p.setY(v, 0.012 + (i % 2 === 0 ? lx : 1 - lx) * 0.018);}
    gg.computeVertexNormals(); add(gg, new THREE.MeshStandardMaterial({map: mapT, roughness: 0.88, side: THREE.DoubleSide}), -MW / 2 + fw * (i + 0.5), 0, MZ - MD / 2 + fd * (k + 0.5));}}
const mapY = (x) => {const i = Math.min(2, Math.max(0, Math.floor((x + MW / 2) / (MW / 3)))), lx = ((x + MW / 2) - i * MW / 3) / (MW / 3); return 0.012 + (i % 2 === 0 ? lx : 1 - lx) * 0.018;};

// ---------- roter Faden auf der A7 mit zwei Pinnnadeln ----------
{const p = smoothLine(ROUTES[7], K, 260).map(([x, z]) => V3(x, mapY(x) + 0.014, z + 0));
  add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 400, 0.011, 8), new THREE.MeshStandardMaterial({color: RED, roughness: 0.65, emissive: RED, emissiveIntensity: 0.1}));
  for (const q of [p[0], p[p.length - 1]]) {add(new THREE.CylinderGeometry(0.004, 0.004, 0.08, 8), mat(0xc9ccd4, 0.3, 0.8), q.x, q.y + 0.04, q.z); add(new THREE.SphereGeometry(0.05, 20, 16), mat(RED, 0.35), q.x, q.y + 0.09, q.z);}}

// ---------- Beiwerk: A7-Magnet, Spielzeugauto, Lineal, Bleistift ----------
{const t = canvasTex(340, 200, shieldDraw(7, '#1f5bb4'));
  const m = add(rbox(0.42, 0.06, 0.25, 0.03), [mat(0xffffff, 0.5), mat(0xffffff, 0.5), new THREE.MeshStandardMaterial({map: t, roughness: 0.4}), mat(0xffffff, 0.5), mat(0xffffff, 0.5), mat(0xffffff, 0.5)], 1.17, 0.06, 0.48);
  m.rotation.y = 0.18;}
{const G = new THREE.Group(); G.position.set(1.8, 0, 1.15); G.rotation.y = 0.2; scene.add(G); const body = mat(0xf4f2ee, 0.4, 0.2), glassM = mat(0x2a3345, 0.15, 0.3);
  add(rbox(0.32, 0.09, 0.66, 0.04), body, 0, 0.075, 0, G); add(rbox(0.28, 0.08, 0.34, 0.04), glassM, 0, 0.15, 0.03, G); add(rbox(0.29, 0.012, 0.3, 0.006), body, 0, 0.19, 0.03, G);
  for (const sx of [-1, 1]) for (const dz of [-0.2, 0.2]) add(new THREE.CylinderGeometry(0.055, 0.055, 0.04, 18).rotateZ(PI / 2), mat(0x1d1e22, 0.8), sx * 0.16, 0.055, dz, G);
  add(rbox(0.3, 0.02, 0.06, 0.008), mat(0x1f5bb4, 0.5), 0, 0.122, -0.2, G);}
{const rul = canvasTex(1024, 96, (g, w, h) => {g.fillStyle = '#e9d29d'; g.fillRect(0, 0, w, h); g.fillStyle = '#3b3326'; for (let i = 0; i <= 100; i++) {const x = 20 + i * 9.8; g.fillRect(x, 0, 2, i % 10 === 0 ? 40 : i % 5 === 0 ? 28 : 18); if (i % 10 === 0) T(g, String(i / 10), x + 1, 60, '600 22px Poppins', '#3b3326');}});
  const r = add(new THREE.BoxGeometry(2.4, 0.03, 0.24), [mat(0xd8bf86), mat(0xd8bf86), new THREE.MeshStandardMaterial({map: rul, roughness: 0.7}), mat(0xd8bf86), mat(0xd8bf86), mat(0xd8bf86)], -1.86, 0.015, 0.75); r.rotation.y = PI / 2 + 0.03;}
{const P = new THREE.Group(); P.position.set(1.86, 0.045, -0.85); P.rotation.y = PI / 2 + 0.12; scene.add(P);
  const b = new THREE.CylinderGeometry(0.045, 0.045, 1.2, 6).rotateZ(PI / 2); add(b, mat(0xf2c230, 0.55), 0, 0, 0, P);
  add(new THREE.ConeGeometry(0.045, 0.16, 6).rotateZ(-PI / 2), mat(0xe8cfa2, 0.8), 0.68, 0, 0, P); add(new THREE.ConeGeometry(0.012, 0.045, 6).rotateZ(-PI / 2), mat(0x2b2b30, 0.5), 0.75, 0, 0, P);
  add(new THREE.CylinderGeometry(0.047, 0.047, 0.08, 12).rotateZ(PI / 2), mat(0xc0c4cc, 0.3, 0.8), -0.64, 0, 0, P); add(new THREE.CylinderGeometry(0.046, 0.046, 0.08, 12).rotateZ(PI / 2), mat(0xf2a7c3, 0.8), -0.72, 0, 0, P);}

// ---------- Kamera: streng von oben (Norden oben) ----------
cam.fov = 18; cam.near = 1; cam.far = 60; cam.updateProjectionMatrix(); cam.up.set(0, 0, -1); cam.position.set(0, 24, 0.28); cam.lookAt(0, 0, 0.28); cam.updateMatrixWorld();
await overlay('light', '188,208,232');
renderer.render(scene, cam); window.ready = true;
