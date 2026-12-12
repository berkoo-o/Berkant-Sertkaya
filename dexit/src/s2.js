// Dexit-Stiltests 2 und 3 (12.12.2026): Europa als Kartenmodell über den ganzen Bildschirm, Deutschland schwebt aus seinem Platz heraus,
// ein roter Umriss zeigt die Lücke (roter Faden). k=1 farbiges Modell (EU-Länder farbig mit Feldern, Rest grau wie Gips), k=2 Nachtmodell mit leuchtenden EU-Grenzen.
// stiltest.html?s=2&k=1|2, clean=1 ohne Texte.
import {THREE, setup, canvasTex, overlay, setTexts, fontsReady, V3, PI, R, RED, fitCam, ll} from './common.js';
import {loadEurope, shapes, planarUV, ringCurve, ringCurveH, rimHeights, colorize, countryAt, centroid, CAPITALS, BIGCITIES} from './europe.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {Line2} from 'three/addons/lines/Line2.js';
import {LineMaterial} from 'three/addons/lines/LineMaterial.js';
import {LineGeometry} from 'three/addons/lines/LineGeometry.js';
await fontsReady();
const Q = new URLSearchParams(location.search), KS = Q.get('k') || '1', NIGHT = KS === '2', CLEAN = Q.get('clean') === '1';
const KF = 0.3;
const {renderer, scene, cam, key, hemi} = NIGHT
  ? setup({exposure: 1.05, sky: 0x8aa0e0, ground: 0x101420, hemi: 0.55, key: 1.4, keyCol: 0xb8c8ff, shadowR: 4, env: 0.15})
  : setup({exposure: 1.0, sky: 0xf2f6ff, ground: 0x9c8f7c, hemi: 0.75, key: 3.0, keyCol: 0xfff0d8, shadowR: 3, env: 0.35});
key.position.set(-2.2, 8, 1.6); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -3.6, right: 3.6, top: 3.6, bottom: -3.6, near: 0.5, far: 30});
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const SEA = NIGHT ? 0x060b16 : 0xb7d5e2; scene.background = new THREE.Color(SEA);
const EU = await loadEurope('./europe.json', {lo0: -12, lo1: 34, la0: 33, la1: 66, k: KF}), C = EU.countries, BOX = EU.box;
for (const c of C) if (c.name === 'Åland') c.eu = true;
const P = (lo, la) => ll(lo, la, KF);
const GI = C.findIndex(c => c.name === 'Deutschland'), DE = C[GI];
const HE = 0.06, HN = 0.035, HDE = 0.11, LIFT = 0.55, NORTH = 0.36;    // Höhe der EU-Länder, der übrigen Länder, Hubhöhe Deutschland
const topY = c => (c === DE ? HDE : c.eu ? HE : HN) + 0.004;   // inklusive Fase

// ---------- Meer ----------
const seaT = canvasTex(2048, 2048, (g, w, h) => {g.fillStyle = NIGHT ? '#070d1a' : '#b9d7e4'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2600; i++) {const x = R() * w, y = R() * h, l = 20 + R() * 60; g.strokeStyle = NIGHT ? `rgba(90,130,200,${0.03 + R() * 0.05})` : `rgba(255,255,255,${0.12 + R() * 0.18})`; g.lineWidth = 2;
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 4, x + l, y); g.stroke();}
  for (let i = 0; i < 8000; i++) {g.fillStyle = `rgba(0,0,0,${R() * 0.03})`; g.fillRect(R() * w, R() * h, 2, 2);}}, {rep: [6, 6]});
const sea = new THREE.Mesh(new THREE.PlaneGeometry(40, 40).rotateX(-PI / 2), mat(0xffffff, NIGHT ? 0.35 : 0.6, 0, {map: seaT})); sea.receiveShadow = true; scene.add(sea);

// ---------- Länder ----------
const fieldT = canvasTex(4096, 4096, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h);
  const S = 15, F = ['#ffffff', '#f1f3e6', '#fff6d6', '#e9efd9', '#f7ecd6', '#e3ead2', '#fffbe9'];
  for (let y = -S; y < h + S; y += S) for (let x = -S; x < w + S; x += S) {g.fillStyle = F[Math.floor(R() * F.length)]; const j = () => (R() - 0.5) * 5;
    g.beginPath(); g.moveTo(x + j(), y + j()); g.lineTo(x + S + j(), y + j()); g.lineTo(x + S + j(), y + S + j()); g.lineTo(x + j(), y + S + j()); g.closePath(); g.fill();}
  for (let i = 0; i < 60000; i++) {g.fillStyle = `rgba(40,70,30,${0.05 + R() * 0.1})`; g.beginPath(); g.arc(R() * w, R() * h, 1 + R() * 2.5, 0, PI * 2); g.fill();}
  for (let i = 0; i < 20000; i++) {g.fillStyle = `rgba(0,0,0,${R() * 0.04})`; g.fillRect(R() * w, R() * h, 2, 2);}});
const plasterT = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 16000; i++) {g.fillStyle = `rgba(0,0,0,${R() * 0.05})`; g.fillRect(R() * w, R() * h, 2, 2);}}, {rep: [5, 5]});
const PAL_EU = ['#9fcd78', '#7fbf9a', '#b8d68a', '#e3b98a', '#86bf80', '#a9d3b0', '#c9d98a'];
const PAL_N = NIGHT ? ['#171a22'] : ['#e7e3db', '#dedad1', '#ebe7df'];
const cols = colorize(C, PAL_EU.length);
const sideDE = NIGHT ? mat(0x1a2236, 0.7) : mat(0xe9dcc0, 0.9), side = NIGHT ? mat(0x0c0f16, 0.7) : mat(0xf4f0e7, 0.9), sideN = NIGHT ? mat(0x0c0e13, 0.8) : mat(0xe9e5dc, 0.92);
const DEG = new THREE.Group(); scene.add(DEG);     // Deutschland mit allem, was darauf steht
const meshes = [];
C.forEach((c, i) => {const h = topY(c) - 0.004; const gg = new THREE.ExtrudeGeometry(shapes(c), {depth: h, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 1, curveSegments: 1});
  gg.rotateX(-PI / 2); planarUV(gg, BOX);
  let top;
  if (NIGHT) top = mat(c.eu ? (i === GI ? 0x2c3a66 : 0x223058) : 0x1b1e27, 0.7, 0.05);
  else if (c.eu) top = mat(i === GI ? '#f3d25a' : PAL_EU[cols[i]], 0.92, 0, {map: fieldT});
  else top = mat(PAL_N[cols[i] % PAL_N.length], 0.95, 0, {map: plasterT});
  const m = new THREE.Mesh(gg, [top, i === GI ? sideDE : c.eu ? side : sideN]); m.castShadow = m.receiveShadow = true; (i === GI ? DEG : scene).add(m); meshes.push(m);});

// ---------- die Lücke, wo Deutschland war ----------
const ring = DE.main;
{const s = new THREE.Shape(ring.map(([x, z]) => new THREE.Vector2(x, -z))); const g = new THREE.ShapeGeometry(s); g.rotateX(-PI / 2);
  const m = new THREE.Mesh(g, mat(NIGHT ? 0x070a10 : 0xcdc4b4, 0.95)); m.position.y = 0.002; m.receiveShadow = true; scene.add(m);}
const RIM = rimHeights(ring, C, GI, c => topY(c), 0.004);
if (NIGHT) {const pos = []; ring.forEach(([x, z], i) => pos.push(x, RIM[i] + 0.003, z)); pos.push(ring[0][0], RIM[0] + 0.003, ring[0][1]);
  const lg = new LineGeometry(); lg.setPositions(pos); const lm = new LineMaterial({color: RED, linewidth: 6, worldUnits: false}); lm.resolution.set(1080, 1920);
  scene.add(new Line2(lg, lm));
  const lg2 = new LineGeometry(); lg2.setPositions(pos); const lm2 = new LineMaterial({color: 0xff4050, linewidth: 18, transparent: true, opacity: 0.25, worldUnits: false, depthWrite: false}); lm2.resolution.set(1080, 1920); scene.add(new Line2(lg2, lm2));}
else {const cv = ringCurveH(ring, RIM.map(y => y + 0.006)); const t = new THREE.Mesh(new THREE.TubeGeometry(cv, 2400, 0.0085, 8, true), mat(RED, 0.5, 0, {emissive: RED, emissiveIntensity: 0.15})); t.castShadow = true; scene.add(t);}
// Deutschland schwebt: angehoben und ganz leicht gekippt, als würde es herausgezogen
const [gcx, gcz] = centroid(ring);
DEG.position.set(gcx + 0.04, LIFT, gcz - NORTH); DEG.children.forEach(m => m.position.set(-gcx, 0, -gcz)); DEG.rotation.set(0.09, 0.05, -0.06);
const segD = (x, z, [ax, az], [bx, bz]) => {const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1e-9))); return Math.hypot(x - ax - t * dx, z - az - t * dz);};
const nearDE = (x, z, d) => {for (let i = 0; i < ring.length; i++) if (segD(x, z, ring[i], ring[(i + 1) % ring.length]) < d) return true; return false;};
const onDE = (o, x, z) => {o.position.x -= gcx; o.position.z -= gcz; DEG.add(o);};

// ---------- Grenzen bei Nacht: EU-Länder leuchten blau ----------
if (NIGHT) {const mk = (c, col, w, op, y) => {for (const r of c.rings) {if (r.length < 4) continue; const pos = []; for (const [x, z] of r) pos.push(x, y, z); pos.push(r[0][0], y, r[0][1]);
    const lg = new LineGeometry(); lg.setPositions(pos); const lm = new LineMaterial({color: col, linewidth: w, worldUnits: false, transparent: op < 1, opacity: op}); lm.resolution.set(1080, 1920); const L = new Line2(lg, lm);
    if (c === DE) {L.position.set(-gcx, 0, -gcz); DEG.add(L);} else scene.add(L);}};
  C.forEach(c => mk(c, c.eu ? 0x6f9bff : 0x4a5160, c.eu ? 2.6 : 1.3, c.eu ? 1 : 0.85, topY(c) + 0.0025));}

// ---------- Städte: kleine Häuser (Tag) oder warme Lichter (Nacht) ----------
const cityList = [...Object.entries(CAPITALS).map(([n, p]) => [n, p, 1]), ...Object.entries(BIGCITIES).map(([n, p]) => [n, p, 0])];
if (!NIGHT) {const hb = new THREE.BoxGeometry(1, 1, 1); hb.translate(0, 0.5, 0); const roof = new THREE.ConeGeometry(0.75, 0.5, 4); roof.rotateY(PI / 4); roof.translate(0, 1.25, 0);
  const wall = mat(0xfbf8f1, 0.85), rf = [mat(0xb6694b, 0.8), mat(0x8c96a3, 0.7), mat(0xd59a62, 0.8)];
  for (const [n, [lo, la], cap] of cityList) {const [x, z] = P(lo, la), ci = countryAt(C, x, z); if (ci < 0) continue; const y0 = topY(C[ci]), N = cap ? 34 : 14, rad = cap ? 0.05 : 0.03;
    for (let i = 0; i < N; i++) {const a = R() * PI * 2, d = Math.sqrt(R()) * rad, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d; if (countryAt(C, px, pz) !== ci || (ci !== GI && nearDE(px, pz, 0.025))) continue;
      const s = 0.007 + R() * 0.006, hh = s * (0.8 + R() * (cap && d < rad * 0.4 ? 2.6 : 0.9)), H = new THREE.Group();
      const b = new THREE.Mesh(hb, wall); b.scale.set(s, hh, s * (0.8 + R() * 0.6)); b.castShadow = b.receiveShadow = true; H.add(b);
      if (R() < 0.7) {const r = new THREE.Mesh(roof, rf[Math.floor(R() * 3)]); r.scale.set(s, s * 0.9, s); r.position.y = hh - 0.9 * s; r.castShadow = true; H.add(r);}
      H.position.set(px, y0, pz); H.rotation.y = R() * PI; if (ci === GI) onDE(H); else scene.add(H);}}}
else {const tex = canvasTex(64, 64, (g, w, h) => {const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,220,160,1)'); gr.addColorStop(0.3, 'rgba(255,180,100,.55)'); gr.addColorStop(1, 'rgba(255,150,80,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const sets = [[], []];   // [Europa, Deutschland]
  const dot = (x, z, y, gi) => sets[gi].push(x, y, z);
  for (const [n, [lo, la], cap] of cityList) {const [x, z] = P(lo, la), ci = countryAt(C, x, z); if (ci < 0) continue; const y = topY(C[ci]) + 0.003, N = cap ? 70 : 34, rad = cap ? 0.06 : 0.036;
    for (let i = 0; i < N; i++) {const a = R() * PI * 2, d = Math.pow(R(), 1.6) * rad, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d; if (countryAt(C, px, pz) !== ci) continue; dot(ci === GI ? px - gcx : px, ci === GI ? pz - gcz : pz, y, ci === GI ? 1 : 0);}}
  for (let i = 0; i < 30000; i++) {const x = BOX.x0 + R() * (BOX.x1 - BOX.x0), z = BOX.z0 + R() * (BOX.z1 - BOX.z0), ci = countryAt(C, x, z); if (ci < 0 || R() < (C[ci].eu ? 0.45 : 0.75)) continue;
    dot(ci === GI ? x - gcx : x, ci === GI ? z - gcz : z, topY(C[ci]) + 0.003, ci === GI ? 1 : 0);}
  sets.forEach((s, gi) => {const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(s, 3));
    const p = new THREE.Points(g, new THREE.PointsMaterial({map: tex, size: 0.03, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xffffff})); (gi ? DEG : scene).add(p);});}

// ---------- Wälder (Tag) ----------
if (!NIGHT) {const crown = new THREE.IcosahedronGeometry(1, 1), trees = [[], []], tc = [0x5d9a46, 0x4b8a3d, 0x6fac52, 0x3f7a38];
  // Waldgebiete als Haufen um zufällige Mittelpunkte
  for (let k = 0; k < 420; k++) {const cx = BOX.x0 + R() * (BOX.x1 - BOX.x0), cz = BOX.z0 + R() * (BOX.z1 - BOX.z0), ci = countryAt(C, cx, cz); if (ci < 0) continue;
    const n = 6 + Math.floor(R() * 14), rr = 0.02 + R() * 0.05;
    for (let i = 0; i < n; i++) {const a = R() * PI * 2, d = Math.sqrt(R()) * rr, x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d; if (countryAt(C, x, z) !== ci || (ci !== GI && nearDE(x, z, 0.022))) continue;
      trees[ci === GI ? 1 : 0].push([x, z, topY(C[ci]), 0.006 + R() * 0.005, tc[Math.floor(R() * 4)], C[ci].eu]);}}
  trees.forEach((L, gi) => {const im = new THREE.InstancedMesh(crown, mat(0xffffff, 0.85), L.length); const M = new THREE.Matrix4(), col = new THREE.Color();
    L.forEach(([x, z, y, s, c, eu], i) => {M.makeScale(s, s * 1.15, s).setPosition(gi ? x - gcx : x, y + s * 0.9, gi ? z - gcz : z); im.setMatrixAt(i, M); im.setColorAt(i, col.set(eu ? c : 0xc9c6bd));});
    im.castShadow = true; im.receiveShadow = true; (gi ? DEG : scene).add(im);});}

// ---------- Schiffe (Tag) ----------
if (!NIGHT) {for (const [lo, la, ry] of [[3.2, 54.6, 0.4], [6.5, 55.4, -0.2], [17.5, 55.3, 0.9], [20.2, 57.2, 0.3], [-1.2, 50.15, 0.1], [-5.8, 46.3, 1.2], [5.2, 42.2, -0.6], [15.2, 39.1, 0.3], [12.8, 43.7, 2.2], [-9.8, 42.6, 1.5], [24.5, 36.4, 0.7]]) {
    const [x, z] = P(lo, la); if (countryAt(C, x, z) >= 0) continue; const S = new THREE.Group(); S.position.set(x, 0, z); S.rotation.y = ry; scene.add(S);
    const hull = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.008, 0.014), mat(0x3b4656, 0.6)); hull.position.y = 0.004; hull.castShadow = true; S.add(hull);
    const deck = new THREE.Mesh(new THREE.BoxGeometry(0.036, 0.007, 0.012), mat(0xfaf7f0, 0.7)); deck.position.set(0.004, 0.011, 0); deck.castShadow = true; S.add(deck);
    const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.008, 0.01), mat(0xffffff, 0.6)); bridge.position.set(-0.016, 0.018, 0); S.add(bridge);
    const wake = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.012).rotateX(-PI / 2), new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.35, depthWrite: false})); wake.position.set(-0.07, 0.001, 0); S.add(wake);}}

// ---------- EU-Flagge in Brüssel ----------
{const [x, z] = P(4.35, 50.85), y0 = HE, F = new THREE.Group(); F.position.set(x, y0, z); scene.add(F);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.0022, 0.0026, 0.2, 10), mat(NIGHT ? 0xaab4c8 : 0xd8dbe0, 0.35, 0.6)); pole.position.y = 0.1; pole.castShadow = true; F.add(pole);
  const flagT = canvasTex(600, 400, (g, w, h) => {g.fillStyle = '#1f3f9a'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd23a';
    for (let i = 0; i < 12; i++) {const a = i / 12 * PI * 2, cx = w / 2 + Math.cos(a) * h * 0.33, cy = h / 2 + Math.sin(a) * h * 0.33; g.beginPath();
      for (let k = 0; k < 10; k++) {const r = k % 2 ? 9 : 22, b = -PI / 2 + k * PI / 5; g.lineTo(cx + Math.cos(b) * r, cy + Math.sin(b) * r);} g.closePath(); g.fill();}});
  const fg = new THREE.PlaneGeometry(0.11, 0.073, 24, 4); const fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) {const u = (fp.getX(i) + 0.055) / 0.11; fp.setZ(i, Math.sin(u * 7) * 0.006 * u);} fg.computeVertexNormals();
  const flag = new THREE.Mesh(fg, mat(0xffffff, 0.8, 0, {map: flagT, side: THREE.DoubleSide, emissive: NIGHT ? 0xffffff : 0x000000, emissiveMap: NIGHT ? flagT : null, emissiveIntensity: NIGHT ? 0.1 : 0}));
  flag.position.set(0.056, 0.16, 0); flag.castShadow = true; F.add(flag); F.rotation.y = -0.5;
}

// ---------- Licht auf Deutschland ----------
const spot = new THREE.SpotLight(NIGHT ? 0xffe2c0 : 0xfff6e8, NIGHT ? 7 : 3, 6, 0.32, 0.7, 1.2); spot.position.set(gcx - 0.4, 2.6, gcz + 1.4); spot.target.position.set(gcx, LIFT * 0.5, gcz - NORTH * 0.5); spot.castShadow = false; scene.add(spot, spot.target);

// ---------- Kamera ----------
const pts = []; for (const [lo, la] of [[1.5, 55.2], [20.5, 55.2], [1.5, 45.6], [20.5, 45.6]]) {const [x, z] = P(lo, la); pts.push(V3(x, 0, z));}
pts.push(V3(gcx, LIFT + 0.1, gcz - NORTH - 0.75));
fitCam(cam, pts, -6, 50, {y0: 560, y1: 1380, x0: 40, x1: 1040});
// Texte
if (CLEAN) document.getElementById('ov').style.display = document.getElementById('shade').style.display = 'none';
else await overlay(NIGHT ? 'dark' : 'light', NIGHT ? '10,18,32' : '214,232,240', {title: 'Was wäre, wenn<br>Deutschland aus<br>der EU austritt?', sub: 'Ein Gedankenexperiment in Zahlen', src: 'IW Köln, Destatis, bpb · Stand 12.12.2026 · Modell vereinfacht'});
const comp = new EffectComposer(renderer); comp.setPixelRatio(1); comp.setSize(1080, 1920); comp.addPass(new RenderPass(scene, cam));
if (NIGHT) comp.addPass(new UnrealBloomPass(new THREE.Vector2(1080, 1920), 0.75, 0.5, 0.55));
comp.addPass(new OutputPass());
window.TOTAL = 30; window.renderFrame = () => comp.render(); comp.render(); window.ready = true;
