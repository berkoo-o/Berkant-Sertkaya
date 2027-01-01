// Dexit-Stiltest 1 (12.12.2026): Knete-Look. Mitteleuropa als Knetkarte auf der lila Knetplatte, EU-Länder in Pastellfarben, die übrigen Länder grau,
// Deutschland wird aus seinem Platz gehoben, ein roter Knetwulst zeigt die Lücke (roter Faden). stiltest.html?s=1, clean=1 ohne Texte.
import {THREE, scene, cam, renderer, lightRig, focus, key, hemi, clay, redClay, add, grp, rbox, plinth, tree, tex, PAL, V3, PI, R, RED, fit, makeCam, boxPts} from '../../kit/knete_kit.js';
import {loadEurope, shapes, simplify, ringCurve, ringCurveH, rimHeights, colorize, countryAt, centroid, CAPITALS} from './europe.js';
const Q = new URLSearchParams(location.search), CLEAN = Q.get('clean') === '1';
const KF = 0.3, LO0 = -3, LO1 = 25, LA0 = 39.5, LA1 = 58.5;
const EU = await loadEurope('./europe.json', {lo0: LO0, lo1: LO1, la0: LA0, la1: LA1, k: KF}), BOX = EU.box;
const area = r => {let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += (r[j][0] - r[i][0]) * (r[j][1] + r[i][1]); return Math.abs(s / 2);};
const C = EU.countries.map(c => ({...c, rings: c.rings.map(r => simplify(r, 0.0035)).filter(r => r.length > 3 && area(r) > 0.0008)})).filter(c => c.rings.length);
C.forEach(c => {c.rings.sort((a, b) => area(b) - area(a)); c.main = c.rings[0];});
const P = (lo, la) => [0.4014 * (lo - 10.45) * KF, -0.64 * (la - 51.15) * KF];
const GI = C.findIndex(c => c.name === 'Deutschland'), DE = C[GI];
const BW = BOX.x1 - BOX.x0, BD = BOX.z1 - BOX.z0, BCX = (BOX.x0 + BOX.x1) / 2, BCZ = (BOX.z0 + BOX.z1) / 2;
const SEA_Y = 0.03, HE = 0.055, HN = 0.032, HDE = 0.09, LIFT = 0.5, NORTH = 0.3, BEV = 0.009;
const topY = c => SEA_Y + (c === DE ? HDE : c.eu ? HE : HN);

// ---------- Knetplatte und Meer ----------
const root = grp(scene, -BCX, 0, -BCZ);    // Karte in die Mitte der Platte
plinth(scene, BW + 0.42, BD + 0.42, []);
add(scene, rbox(BW + 0.02, SEA_Y, BD + 0.02, 0.012), clay(0x8cc2e6, {bumpScale: 1.6}), 0, SEA_Y / 2, 0);
// kleine Wellen im Meer
{const wv = clay(0xc9e5f4, {bumpScale: 0.8}); for (let i = 0; i < 70; i++) {const x = BOX.x0 + R() * BW, z = BOX.z0 + R() * BD; if (countryAt(C, x, z) >= 0) continue;
  const w = add(root, new THREE.TorusGeometry(0.03, 0.004, 6, 12, PI * 0.7), wv, x, SEA_Y + 0.001, z); w.rotation.x = -PI / 2; w.rotation.z = R() * 0.6; w.castShadow = false;}}

// ---------- Länder ----------
const PAL_EU = [0x7fd6b4, 0xb592ee, 0xf4a37a, 0xef93b8, 0xa6d48a, 0xffc58f, 0x8fb5f2];
const cols = colorize(C, PAL_EU.length);
const DEG = grp(scene);   // Deutschland mit allem, was darauf steht
C.forEach((c, i) => {const h = topY(c) - SEA_Y; const gg = new THREE.ExtrudeGeometry(shapes(c), {depth: h - BEV, bevelEnabled: true, bevelThickness: BEV, bevelSize: BEV, bevelOffset: -BEV, bevelSegments: 3, curveSegments: 2});
  gg.rotateX(-PI / 2); gg.translate(0, SEA_Y + BEV * 0.0, 0);
  const m = add(i === GI ? DEG : root, gg, clay(i === GI ? 0xf7d65c : c.eu ? PAL_EU[cols[i]] : 0xd3ccc1, {bumpScale: 1.5}));});

// ---------- die Lücke, wo Deutschland war ----------
{const s = new THREE.Shape(DE.main.map(([x, z]) => new THREE.Vector2(x, -z))); const g = new THREE.ShapeGeometry(s); g.rotateX(-PI / 2);
  const m = add(root, g, clay(0xcfc6b6, {bumpScale: 1.2}), 0, SEA_Y + 0.002, 0); m.castShadow = false;
  const ys = rimHeights(DE.main, C, GI, c => topY(c), SEA_Y + 0.004).map(y => y + 0.004); const t = add(root, new THREE.TubeGeometry(ringCurveH(DE.main, ys), 1200, 0.011, 10, true), redClay(0.16));}
const [gcx, gcz] = centroid(DE.main);
DEG.position.set(gcx - BCX + 0.03, LIFT, gcz - BCZ - NORTH); DEG.children.forEach(m => m.position.set(-gcx, -SEA_Y, -gcz)); DEG.rotation.set(0.1, 0.06, -0.07);
const segD = (x, z, [ax, az], [bx, bz]) => {const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1e-9))); return Math.hypot(x - ax - t * dx, z - az - t * dz);};
const nearDE = (x, z, d) => {const r = DE.main; for (let i = 0; i < r.length; i++) if (segD(x, z, r[i], r[(i + 1) % r.length]) < d) return true; return false;};
const onDE = (o) => {o.position.x -= gcx; o.position.z -= gcz; o.position.y -= SEA_Y; DEG.add(o);};

// ---------- Häuser in den Hauptstädten, Bäume, Schiffe, EU-Flagge ----------
const wallM = clay(0xf6f1e8), roofM = [clay(0xe58f6d), clay(0x8f9fc4), clay(0xd9a35f)];
const roofGeo = (() => {const s = new THREE.Shape(); s.moveTo(-0.5, 0); s.lineTo(0.5, 0); s.lineTo(0, 0.55); s.closePath(); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); return g;})();
function house(x, z, y, s, ry) {const H = new THREE.Group(); H.position.set(x, y, z); H.rotation.y = ry; H.scale.setScalar(s);
  add(H, rbox(1, 0.8, 0.8, 0.12), wallM, 0, 0.4, 0); const r = add(H, roofGeo, roofM[Math.floor(R() * 3)], 0, 0.78, 0); r.scale.set(1.12, 1, 0.92); return H;}
for (const [n, [lo, la]] of Object.entries(CAPITALS)) {if (lo < LO0 + 0.5 || lo > LO1 - 0.5 || la < LA0 + 0.3 || la > LA1 - 0.3) continue; const [x, z] = P(lo, la), ci = countryAt(C, x, z); if (ci < 0) continue;
  const y = topY(C[ci]) - 0.002; for (let i = 0; i < 4; i++) {const a = i / 4 * PI * 2 + R(), d = 0.028 + R() * 0.012, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d; if (countryAt(C, px, pz) !== ci || (ci !== GI && nearDE(px, pz, 0.05))) continue;
    const H = house(px, pz, y, 0.05 + R() * 0.014, R() * PI); if (ci === GI) onDE(H); else root.add(H);}
}
// Berlin: kleines Reichstagsgebäude mit Kuppel
{const [x, z] = P(13.4, 52.52), y = topY(DE) - 0.002, Rg = new THREE.Group(); Rg.position.set(x, y, z);
  add(Rg, rbox(0.11, 0.04, 0.07, 0.01), wallM, 0, 0.02, 0); for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(Rg, rbox(0.022, 0.055, 0.022, 0.006), wallM, sx * 0.05, 0.0275, sz * 0.03);
  add(Rg, new THREE.SphereGeometry(0.022, 16, 10, 0, PI * 2, 0, PI / 2), clay(0xbfd8e8, {roughness: 0.4}), 0, 0.04, 0); onDE(Rg);}
// Bäume
for (let k = 0; k < 70; k++) {const cx = BOX.x0 + R() * BW, cz = BOX.z0 + R() * BD; for (let j = 0, n = 2 + Math.floor(R() * 4); j < n; j++) {const x = cx + (R() - 0.5) * 0.12, z = cz + (R() - 0.5) * 0.12, ci = countryAt(C, x, z); if (ci < 0) continue;
  let ok = true; for (const [, [lo, la]] of Object.entries(CAPITALS)) {const [px, pz] = P(lo, la); if (Math.hypot(px - x, pz - z) < 0.08) ok = false;} if (!ok || (ci !== GI && nearDE(x, z, 0.045))) continue;
  const T = tree(root, x, z, 0.17 + R() * 0.08, topY(C[ci]) - 0.003); if (ci === GI) {root.remove(T); onDE(T);}}}
// Schiffe
for (const [lo, la, ry] of [[3.5, 54.4, 0.5], [6.8, 55.2, -0.3], [16.5, 55.0, 1.0], [19.6, 56.3, 0.2], [0.5, 50.6, 0.2], [12.6, 44.2, 2.3], [5.0, 42.6, -0.5], [9.5, 40.6, 1.4], [17.6, 41.6, 0.8]]) {
  const [x, z] = P(lo, la); if (countryAt(C, x, z) >= 0 || x < BOX.x0 + 0.08 || x > BOX.x1 - 0.08 || z < BOX.z0 + 0.08 || z > BOX.z1 - 0.08) continue;
  const S = grp(root, x, SEA_Y, z, ry); add(S, rbox(0.1, 0.022, 0.035, 0.01), clay(0x5b6a8a), 0, 0.011, 0); add(S, rbox(0.05, 0.022, 0.026, 0.008), clay(0xf6f4f8), -0.012, 0.031, 0);
  add(S, new THREE.CylinderGeometry(0.006, 0.006, 0.02, 10), clay(0xf7dd7c), 0.016, 0.04, 0);}
// EU-Flagge in Brüssel
{const [x, z] = P(4.35, 50.85), y = topY(C[countryAt(C, x, z)]) - 0.003, F = grp(root, x, y, z, -0.4);
  add(F, new THREE.CylinderGeometry(0.005, 0.006, 0.3, 12), clay(0xf3ece0), 0, 0.15, 0); add(F, new THREE.SphereGeometry(0.01, 12, 8), clay(0xf7dd7c), 0, 0.305, 0);
  const ft = tex(600, 400, (g, w, h) => {g.fillStyle = '#2f4fae'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd84a';
    for (let i = 0; i < 12; i++) {const a = i / 12 * PI * 2, cx = w / 2 + Math.cos(a) * h * 0.32, cy = h / 2 + Math.sin(a) * h * 0.32; g.beginPath();
      for (let k = 0; k < 10; k++) {const r = k % 2 ? 9 : 21, b = -PI / 2 + k * PI / 5; g.lineTo(cx + Math.cos(b) * r, cy + Math.sin(b) * r);} g.closePath(); g.fill();}});
  const fg = new THREE.BoxGeometry(0.15, 0.1, 0.008, 20, 2, 1); const fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) {const u = (fp.getX(i) + 0.075) / 0.15; fp.setZ(i, fp.getZ(i) + Math.sin(u * 6) * 0.008 * u);} fg.computeVertexNormals();
  const fm = clay(0xffffff, {map: ft, bumpScale: 0.6}); add(F, fg, [clay(0x2f4fae), clay(0x2f4fae), clay(0x2f4fae), clay(0x2f4fae), fm, fm], 0.078, 0.24, 0);}

// ---------- Licht und Kamera ----------
lightRig(0, 0, 2.6); key.position.set(-1.6, 8.5, 1.2);
const pts = []; for (const [lo, la] of [[2.5, 54.8], [20, 54.8], [2.5, 45.8], [20, 45.8]]) {const [x, z] = P(lo, la); pts.push(V3(x - BCX, 0.05, z - BCZ));}
pts.push(V3(gcx - BCX, LIFT + 0.12, gcz - BCZ - NORTH - 0.72));
const f = fit(pts, -6, 47, {y0: 560, y1: 1380, x0: 30, x1: 1050});
makeCam([[0, ...f], [1, ...f]])(0); focus.intensity = 3.5; key.intensity = 2.4; hemi.intensity = 0.7; scene.environmentIntensity = 0.3;
if (CLEAN) document.getElementById('ov').style.display = document.getElementById('shade').style.display = 'none';
else {document.body.className = 'titled'; document.getElementById('title').innerHTML = 'Was wäre, wenn<br>Deutschland aus<br>der EU austritt?';
  document.getElementById('sub').textContent = 'Ein Gedankenexperiment in Zahlen'; document.getElementById('src').textContent = 'IW Köln, Destatis, bpb · Stand 12.12.2026 · Modell vereinfacht';}
window.TOTAL = 30; window.renderFrame = () => renderer.render(scene, cam); renderer.render(scene, cam); window.ready = true;
