// Stiltest 1 (Autobahn, 12.12.2026): Reliefkarte als Architekturmodell. Deutschland als weiße Gipsplatte auf einem Birkensockel,
// Flüsse hellblau, Autobahnen als graue Bänder, die A7 als roter Faden, kleine blaue Nummernschilder auf Stäben, Städte als weiße Klötzchen.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, ll, loadGermany, ROUTES, RIVERS, CITIES, smoothLine, ribbon, inPoly, shieldDraw} from './common.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.92, sky: 0xffffff, ground: 0x8f8574, hemi: 0.75, key: 3.0, keyCol: 0xfff0de, shadowR: 3});
key.position.set(-4.2, 5.2, 2.2);
document.body.style.background = 'radial-gradient(ellipse 110% 70% at 50% 50%,#efe9e0 0%,#e2dace 60%,#d3cabd 100%)';
const mat = (c, r = 0.9, m = 0) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};

const geo = await loadGermany(), OUT = geo.outline;
// ---------- Sockel aus Birke mit Messingschild ----------
const birch = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#e7d6b8'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) {g.strokeStyle = `rgba(${150 + R() * 40},${110 + R() * 30},${70 + R() * 20},${0.04 + R() * 0.08})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (R() - 0.5) * 3); g.stroke();}}, {rep: [2, 2.4]});
const ply = canvasTex(256, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#d8c29c' : '#c4a77a'; g.fillRect(0, i * h / 8, w, h / 8);}}, {rep: [14, 1]});
const side = new THREE.MeshStandardMaterial({map: ply, roughness: 0.8}), top = new THREE.MeshStandardMaterial({map: birch, roughness: 0.75});
const BW = 4.5, BD = 5.75, BZ = 0.04;
add(new THREE.BoxGeometry(BW, 0.16, BD), [side, side, top, side, side, side], 0, -0.08, BZ);
{const plate = canvasTex(1024, 128, (g, w, h) => {g.fillStyle = '#f7f4ee'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 3; g.strokeRect(6, 6, w - 12, h - 12);
    T(g, 'BUNDESAUTOBAHNEN', 50, h / 2 + 2, '600 50px "Inter Tight"', '#3a3a44', 'left'); T(g, 'DEUTSCHLAND', w - 50, h / 2 + 2, '600 44px "Inter Tight"', '#6a6a74', 'right');});
  add(new THREE.BoxGeometry(1.5, 0.1, 0.006), new THREE.MeshStandardMaterial({map: plate, roughness: 0.5}), -1.2, -0.08, BZ + BD / 2 + 0.003);}

// ---------- Deutschland als Gipsplatte ----------
const D = 0.06, BV = 0.008, TOP = BV + D + BV;
{const sh = new THREE.Shape(OUT.map(([x, z]) => new THREE.Vector2(x, -z)));
  const g = new THREE.ExtrudeGeometry(sh, {depth: D, bevelEnabled: true, bevelSize: BV, bevelThickness: BV, bevelSegments: 3}); g.rotateX(-PI / 2);
  add(g, mat(0xf4f2ed, 0.92), 0, BV, 0);}

// ---------- Flüsse, Autobahnen, A7 ----------
const lines = {};
for (const [k, r] of Object.entries(RIVERS)) add(ribbon(smoothLine(r, 1, 160), 0.016, TOP + 0.0006), mat(0xa9c6db, 0.6)).castShadow = false;
for (const [n, r] of Object.entries(ROUTES)) {const p = smoothLine(r, 1, 220); lines[n] = p; const red = n === '7';
  add(ribbon(p, red ? 0.04 : 0.03, TOP + (red ? 0.011 : 0.006 + n * 0.0003), red ? 0.011 : 0.006), red ? new THREE.MeshStandardMaterial({color: RED, roughness: 0.55, emissive: RED, emissiveIntensity: 0.12}) : mat(0x5d6069, 0.7));}

// ---------- Städte als weiße Klötzchen ----------
const BIG = {Berlin: 1.6, Hamburg: 1.3, München: 1.3, Köln: 1.1, Frankfurt: 1.15};
const bm = mat(0xffffff, 0.85);
for (const [name, [lo, la]] of Object.entries(CITIES)) {if (name === 'Flensburg' || name === 'Füssen') continue; const [cx, cz] = ll(lo, la), s = BIG[name] ?? 0.8, n = Math.round(5 + s * 6);
  for (let i = 0; i < n; i++) {const a = R() * PI * 2, r = Math.sqrt(R()) * 0.07 * s, w = 0.014 + R() * 0.014, h = 0.01 + R() * 0.03 * s;
    add(rbox(w, h, w * (0.8 + R() * 0.6), 0.002), bm, cx + Math.cos(a) * r, TOP + h / 2, cz + Math.sin(a) * r * 0.9);}}

// ---------- Bäume: kleine Kugeln, nicht auf Straßen, Flüssen und Städten ----------
{const near = (x, z, d) => {for (const p of Object.values(lines)) for (let i = 0; i < p.length; i += 2) if (Math.hypot(p[i][0] - x, p[i][1] - z) < d) return true; return false;};
  const nearCity = (x, z) => Object.values(CITIES).some(([lo, la]) => {const [cx, cz] = ll(lo, la); return Math.hypot(cx - x, cz - z) < 0.13;});
  const tm = [mat(0x9db58a, 0.95), mat(0x8aa679, 0.95), mat(0xb3c59b, 0.95)];
  let n = 0; for (let k = 0; k < 6000 && n < 520; k++) {const x = -1.85 + R() * 3.7, z = -2.42 + R() * 4.9; if (!inPoly(x, z, OUT) || near(x, z, 0.05) || nearCity(x, z)) continue;
    // in Gruppen (Wälder): nur wenn eine Rauschfunktion hoch ist
    if (Math.sin(x * 5.1 + 1.3) * Math.cos(z * 4.3 - 0.7) + Math.sin(x * 11 + z * 7) * 0.35 < 0.25) continue;
    const r = 0.011 + R() * 0.008; add(new THREE.IcosahedronGeometry(r, 1), tm[n % 3], x, TOP + r * 0.9, z); n++;}}

// ---------- blaue Nummernschilder auf Stäben (die 7 in Rot) ----------
// Lage der Schilder (Länge/Breite), jeweils weit weg von anderen Strecken; das Schild steht nördlich hinter der Straße
const SHIELD = {1: [8.4, 52.7], 2: [11.0, 52.2], 3: [12.7, 48.8], 4: [12.2, 50.88], 5: [8.1, 48.5], 6: [10.6, 49.3], 7: [9.7, 51.45], 8: [11.2, 48.25], 9: [11.9, 50.6]};
const nearest = (n, lo, la) => {const [x, z] = ll(lo, la); let b = null, d = 1e9; for (const p of lines[n]) {const e = Math.hypot(p[0] - x, p[1] - z); if (e < d) {d = e; b = p;}} return b;};
const poleM = mat(0xb9bcc4, 0.4, 0.5);
for (const [n, [lo, la]] of Object.entries(SHIELD)) {const p = nearest(n, lo, la), red = n === '7', s = red ? 2.6 : 2.0;
  const G = new THREE.Group(); G.position.set(p[0], TOP, p[1] - 0.035); scene.add(G);
  add(new THREE.CylinderGeometry(0.0035, 0.0035, 0.12 * s, 8), poleM, 0, 0.06 * s, 0, G);
  const tx = canvasTex(320, 180, shieldDraw(n, '#1f5bb4', red));
  add(new THREE.BoxGeometry(0.1 * s, 0.056 * s, 0.006), [mat(0xffffff, 0.5), mat(0xffffff, 0.5), mat(0xffffff, 0.5), mat(0xffffff, 0.5), new THREE.MeshStandardMaterial({map: tx, roughness: 0.45}), mat(0xdfe3ea, 0.5)], 0, 0.12 * s + 0.024 * s, 0.004, G);}

// ---------- Kamera und Bild ----------
cam.fov = 26; cam.updateProjectionMatrix();
const pts = OUT.filter((_, i) => i % 6 === 0).map(([x, z]) => V3(x, TOP, z)).concat([V3(-BW / 2, 0, BZ + BD / 2), V3(BW / 2, 0, BZ + BD / 2)]);
fitCam(cam, pts, -8, 40, {x0: 10, x1: 1070, y0: 500, y1: 1500});
await overlay('light', '232,226,217');
renderer.render(scene, cam); window.ready = true;
