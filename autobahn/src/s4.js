// Stiltest 4 (Autobahn, 12.12.2026): Knete-Look wie „Wem gehört Deutschland?“. Deutschland als grüne Knetplatte auf der lila Platte mit cremefarbener Oberseite,
// Autobahnen als graue Knetwürste, die A7 als roter Faden von Flensburg bis Füssen, blaue Knet-Nummernschilder, kleine Häuser an den Städten, Autos und Bäume.
import {THREE, renderer, scene, cam, key, hemi, rim, focus, PAL, RED, PI, R, V3, clay, redClay, add, grp, rbox, tex, decal, tree, plinth, fit, T2} from '../../kit/knete_kit.js';
import {overlay, ll, loadGermany, ROUTES, RIVERS, CITIES, smoothLine, inPoly} from './common.js';
const S = scene, K = 0.82;
renderer.toneMappingExposure = 0.94;

const geo = await loadGermany(), OUT = geo.outline.map(([x, z]) => [x * K, z * K]);
// ---------- lila Knetplatte mit cremefarbener Oberseite und Büschen an den Ecken ----------
const PW = 3.7, PD = 4.65, PZ = 0.04;
{const P = grp(S, 0, 0, PZ); plinth(P, PW, PD);}
// ---------- Deutschland als grüne Knetplatte ----------
const D = 0.07, TOP = 0.0 + D + 0.02;
{const sh = new THREE.Shape(OUT.map(([x, z]) => new THREE.Vector2(x, -z)));
  const g = new THREE.ExtrudeGeometry(sh, {depth: D, bevelEnabled: true, bevelSize: 0.018, bevelThickness: 0.02, bevelSegments: 3}); g.rotateX(-PI / 2);
  add(S, g, [clay(PAL.grass, {bumpScale: 2.6}), clay(0x6fb86e, {bumpScale: 1.6})], 0, 0.0, 0);}

// ---------- Flüsse (hellblaue Knete), Autobahnen (graue Würste), A7 rot ----------
const tube = (pts, r, m, y) => {const P = pts.map(([x, z]) => V3(x, y, z)); const t = add(S, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), Math.max(60, P.length * 2), r, 10), m); t.scale.y = 0.55; t.position.y = y * 0.45; return t;};
for (const r of Object.values(RIVERS)) tube(smoothLine(r, K, 120), 0.014, clay(0x9cc8f2, {bumpScale: 1.2}), TOP + 0.004);
const lines = {};
for (const [n, r] of Object.entries(ROUTES)) {const p = smoothLine(r, K, 160); lines[n] = p.map(([x, z]) => V3(x, 0, z)); const red = n === '7';
  tube(p, red ? 0.04 : 0.025, red ? redClay(0.16) : clay(PAL.street, {bumpScale: 1}), TOP + (red ? 0.022 : 0.012));}

// ---------- Städte als kleine Knethäuser ----------
const HOUSE = [PAL.peach, PAL.yellow, PAL.pink, PAL.sky, PAL.lilac, PAL.apricot, PAL.mint, PAL.white];
const ROOF = [0xe0707a, 0x8f74d6, 0x6b6f86, 0xd98a5a];
const near = (x, z, d) => Object.values(lines).some(L => L.some(p => (p.x - x) ** 2 + (p.z - z) ** 2 < d * d));
const BIG = {Berlin: 5, Hamburg: 4, München: 4, Köln: 3, Frankfurt: 3};
for (const [name, [lo, la]] of Object.entries(CITIES)) {if (name === 'Flensburg' || name === 'Füssen') continue; const [cx, cz] = ll(lo, la, K), n = BIG[name] ?? 2;
  for (let i = 0, tries = 0; i < n && tries < 60; tries++) {const a = R() * PI * 2, r = 0.05 + R() * 0.1, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
    if (near(x, z, 0.055)) continue; i++;
    const w = 0.07 + R() * 0.03, h = 0.06 + R() * 0.05, G = grp(S, x, TOP, z, R() * PI);
    add(G, rbox(w, h, w * 0.9, 0.015), clay(HOUSE[Math.floor(R() * HOUSE.length)], {bumpScale: 1.4}), 0, h / 2, 0);
    const rf = add(G, new THREE.ConeGeometry(w * 0.74, 0.045, 4), clay(ROOF[Math.floor(R() * ROOF.length)], {bumpScale: 1.2}), 0, h + 0.022, 0); rf.rotation.y = PI / 4;}}

// ---------- Bäume, nicht auf den Straßen ----------
for (let i = 0, tries = 0; i < 46 && tries < 900; tries++) {const x = (R() - 0.5) * 3.2, z = (R() - 0.5) * 4.2;
  if (!inPoly(x, z, OUT) || near(x, z, 0.09)) continue; const ok = Object.values(CITIES).every(([lo, la]) => {const [cx, cz] = ll(lo, la, K); return (cx - x) ** 2 + (cz - z) ** 2 > 0.04;}); if (!ok) continue;
  i++; tree(S, x, z, 0.32 + R() * 0.12, TOP);}

// ---------- kleine Autos auf den Strecken ----------
function car(x, z, c, ry, s = 0.32) {const C = grp(S, x, TOP + 0.034 + 0.02 * s, z, ry); C.scale.setScalar(s); const m = clay(c);
  add(C, rbox(0.34, 0.08, 0.16, 0.035), m, 0, 0.06, 0); add(C, rbox(0.2, 0.07, 0.15, 0.03), m, -0.02, 0.13, 0);
  for (const sx of [-1, 1]) add(C, rbox(0.004, 0.045, 0.12, 0.002), clay(0xdff0ff, {roughness: 0.3, bumpScale: 0}), -0.02 + sx * 0.1005, 0.13, 0);
  for (const [wx, wz] of [[-0.11, 0.08], [0.11, 0.08], [-0.11, -0.08], [0.11, -0.08]]) add(C, new THREE.CylinderGeometry(0.03, 0.03, 0.025, 14).rotateX(PI / 2), clay(PAL.dark), wx, 0.03, wz);}
const onLine = (n, u) => {const L = lines[n], i = Math.floor(u * (L.length - 2)), a = L[i], b = L[i + 1]; return [a.x, a.z, Math.atan2(-(b.z - a.z), b.x - a.x)];};
for (const [n, u, c] of [['7', 0.3, PAL.sky], ['7', 0.62, PAL.yellow], ['3', 0.55, PAL.mint], ['2', 0.4, PAL.pink], ['8', 0.7, PAL.apricot], ['9', 0.35, PAL.white], ['1', 0.45, PAL.lilac], ['4', 0.6, PAL.peach]]) {
  const [x, z, ry] = onLine(n, u); car(x, z, c, ry);}

// ---------- blaue Knet-Nummernschilder auf Pfosten neben den Strecken ----------
const signT = (n, red) => tex(400, 260, (g, w, h) => {g.fillStyle = red ? '#e01e2b' : '#3f73d8'; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 64); g.fill();
  g.strokeStyle = '#ffffff'; g.lineWidth = 14; g.beginPath(); g.roundRect(22, 22, w - 44, h - 44, 48); g.stroke(); T2(g, 'A' + n, w / 2, h / 2 + 8, '800 150px "Inter Tight"', '#ffffff');});
function sign(n, lo, la, s = 1, ry = -0.25) {const [x, z] = ll(lo, la, K), G = grp(S, x, TOP, z, ry); G.scale.setScalar(s);
  add(G, new THREE.CylinderGeometry(0.008, 0.008, 0.16, 8), clay(0xc9ccd6, {roughness: 0.55, bumpScale: 0.4}), 0, 0.08, 0);
  add(G, rbox(0.17, 0.11, 0.022, 0.03), clay(n === '7' ? RED : 0x3f73d8, {bumpScale: 0.8}), 0, 0.2, 0);
  decal(G, 0.158, 0.1, signT(n, n === '7'), 0, 0.2, 0.0115, {bump: 0.25}); return G;}
for (const [n, lo, la] of [['1', 8.35, 52.75], ['2', 11.0, 52.48], ['3', 7.7, 50.72], ['4', 12.2, 51.18], ['5', 8.95, 49.55], ['6', 7.9, 49.7], ['8', 9.4, 48.4], ['9', 12.45, 50.55]]) sign(n, lo, la, 1.45);

// ---------- großes A7-Schild im Nordosten, damit die rote Linie frei bleibt ----------
{const [x, z] = ll(6.35, 47.95, K), G = grp(S, x, 0, z, -0.16); G.scale.setScalar(0.9);
  for (const sx of [-0.2, 0.2]) add(G, new THREE.CylinderGeometry(0.02, 0.02, 0.5, 12), clay(0xc9ccd6, {roughness: 0.5, bumpScale: 0.5}), sx, 0.25, 0);
  add(G, rbox(0.74, 0.44, 0.06, 0.08), clay(0x3f73d8, {bumpScale: 1}), 0, 0.66, 0);
  decal(G, 0.7, 0.4, tex(700, 400, (g, w, h) => {g.strokeStyle = '#ffffff'; g.lineWidth = 18; g.beginPath(); g.roundRect(26, 26, w - 52, h - 52, 56); g.stroke();
    T2(g, 'A7', w / 2, h / 2 + 10, '800 240px "Inter Tight"', '#ffffff');}), 0, 0.66, 0.031, {bump: 0.2});}
// rote Knet-Fähnchen an den Enden der A7 (Flensburg, Füssen)
for (const [lo, la] of [[9.33, 54.8], [10.7, 47.57]]) {const [x, z] = ll(lo, la, K), G = grp(S, x, TOP, z);
  add(G, new THREE.CylinderGeometry(0.006, 0.006, 0.2, 8), clay(PAL.white, {bumpScale: 0.4}), 0, 0.1, 0);
  const f = add(G, new THREE.BoxGeometry(0.09, 0.055, 0.012), redClay(0.12), 0.045, 0.17, 0);}

// ---------- Licht und Kamera ----------
key.position.set(-3.2, 7.5, 4.2); key.target.position.set(0, 0, 0); key.intensity = 2.1;
Object.assign(key.shadow.camera, {left: -3.4, right: 3.4, top: 3.4, bottom: -3.4, near: 1, far: 20}); key.shadow.camera.updateProjectionMatrix();
rim.position.set(4, 3, -4); hemi.intensity = 0.72;
const pts = [V3(-PW / 2, -0.36, -PD / 2 + PZ), V3(PW / 2, -0.36, -PD / 2 + PZ), V3(-PW / 2, -0.36, PD / 2 + PZ), V3(PW / 2, -0.36, PD / 2 + PZ), V3(0, 0.9, -1.6)];
const [tx, ty, tz, d, az, el] = fit(pts, -10, 52, {x0: 40, x1: 1040, y0: 520, y1: 1440});
{const A = az * PI / 180, E = el * PI / 180; cam.position.set(tx + d * Math.cos(E) * Math.sin(A), ty + d * Math.sin(E), tz + d * Math.cos(E) * Math.cos(A)); cam.lookAt(tx, ty, tz); cam.updateMatrixWorld();
  focus.position.set(tx + 0.6, ty + 3.6, tz + 1.8); focus.target.position.set(tx, ty, tz); focus.target.updateMatrixWorld(); focus.intensity = 5; focus.angle = 0.6;}
await overlay('dark', '14,10,26');
renderer.render(S, cam);
window.ready = true;
