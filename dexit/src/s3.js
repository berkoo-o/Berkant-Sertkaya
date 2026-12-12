// Dexit, Stil 1 weiterentwickelt (Wunsch vom 12.12.2026): Karte über das ganze Bild, alle EU-Länder in einer Farbe, die übrigen Länder hell,
// weiches Licht wie im Knete-Look, aber glatte Oberflächen (kaum Knete-Struktur). Deutschland hebt sich heraus und wechselt dabei die Farbe,
// der rote Umriss zeichnet die Lücke nach (roter Faden).
// stiltest.html?s=3&u=0..1 (Fortschritt des Austritts), de=grau|gold (neue Farbe Deutschlands), clean=1 ohne Texte; ohne u läuft die Animation (TOTAL, renderFrame).
import {THREE, scene, cam, renderer, lightRig, focus, key, hemi, add, grp, rbox, tex, V3, PI, R, RED, fit, makeCam, clamp, seg, eio, lerp} from '../../kit/knete_kit.js';
import {loadEurope, shapes, simplify, ringCurveH, rimHeights, countryAt, centroid, CAPITALS, BIGCITIES} from './europe.js';
const Q = new URLSearchParams(location.search), CLEAN = Q.get('clean') === '1', UQ = Q.get('u'), DECOL = Q.get('de') || 'grau';
const KF = 0.3, LO0 = -26, LO1 = 50, LA0 = 30, LA1 = 72;
const EU = await loadEurope('./europe.json', {lo0: LO0, lo1: LO1, la0: LA0, la1: LA1, k: KF}), BOX = EU.box;
const area = r => {let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += (r[j][0] - r[i][0]) * (r[j][1] + r[i][1]); return Math.abs(s / 2);};
const C = EU.countries.map(c => ({...c, rings: c.rings.map(r => simplify(r, 0.0025)).filter(r => r.length > 3 && area(r) > 0.0005)})).filter(c => c.rings.length);
C.forEach(c => {c.rings.sort((a, b) => area(b) - area(a)); c.main = c.rings[0]; if (c.name === 'Åland') c.eu = true;});
const P = (lo, la) => [0.4014 * (lo - 10.45) * KF, -0.64 * (la - 51.15) * KF];
const GI = C.findIndex(c => c.name === 'Deutschland'), DE = C[GI];
const SEA_Y = 0.0, HE = 0.05, HN = 0.03, LIFT = 0.5, NORTH = 0.3, BEV = 0.006;
const topY = c => SEA_Y + (c.eu ? HE : HN);
// glatte Materialien: nur ein Hauch Struktur, damit es nicht nach Plastik aussieht
const grainT = tex(512, 512, (g, w, h) => {g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) {const v = R() < 0.5 ? 150 : 106; g.fillStyle = `rgba(${v},${v},${v},0.35)`; g.fillRect(R() * w, R() * h, 2, 2);}});
grainT.wrapS = grainT.wrapT = THREE.RepeatWrapping; grainT.repeat.set(6, 6); grainT.colorSpace = THREE.NoColorSpace;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.82, bumpMap: grainT, bumpScale: 0.25, ...o});
const NOC = 0xdccfb8, EUC = new THREE.Color(0x4f78d6), DEC = new THREE.Color(DECOL === 'gold' ? 0xf2c64e : NOC);

// ---------- Meer ----------
const seaT = tex(2048, 2048, (g, w, h) => {g.fillStyle = '#8fb9da'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 900; i++) {const x = R() * w, y = R() * h, l = 24 + R() * 60; g.strokeStyle = `rgba(255,255,255,${0.1 + R() * 0.14})`; g.lineWidth = 2.2; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 5, x + l, y); g.stroke();}});
seaT.wrapS = seaT.wrapT = THREE.RepeatWrapping; seaT.repeat.set(9, 9);
const sea = add(scene, new THREE.PlaneGeometry(60, 60).rotateX(-PI / 2), new THREE.MeshStandardMaterial({color: 0xd2d8de, map: seaT, roughness: 0.95, envMapIntensity: 0.4}), 0, SEA_Y - 0.001, 0); sea.castShadow = false;
scene.background = new THREE.Color(0x8fb9da);

// ---------- Länder ----------
const DEG = grp(scene);   // Deutschland mit allem, was darauf steht
const deMat = mat(EUC.clone());
const euMat = mat(EUC), noMat = mat(NOC), sideEU = mat(0x3d63bf), sideNo = mat(0xc7b99f);
C.forEach((c, i) => {const h = topY(c) - SEA_Y; const gg = new THREE.ExtrudeGeometry(shapes(c), {depth: h - BEV, bevelEnabled: true, bevelThickness: BEV, bevelSize: BEV, bevelOffset: -BEV, bevelSegments: 2, curveSegments: 1});
  gg.rotateX(-PI / 2); gg.translate(0, SEA_Y, 0);
  add(i === GI ? DEG : scene, gg, i === GI ? [deMat, deMat] : c.eu ? [euMat, sideEU] : [noMat, sideNo]);});

// ---------- die Lücke und der rote Umriss ----------
{const s = new THREE.Shape(DE.main.map(([x, z]) => new THREE.Vector2(x, -z))); const g = new THREE.ShapeGeometry(s); g.rotateX(-PI / 2);
  const m = add(scene, g, mat(0xe9eef2), 0, SEA_Y + 0.0015, 0); m.castShadow = false;}
const ys = rimHeights(DE.main, C, GI, c => topY(c), SEA_Y + 0.004).map(y => y + 0.004);
const rimGeo = new THREE.TubeGeometry(ringCurveH(DE.main, ys), 1400, 0.009, 10, true), RIM_N = rimGeo.index.count;
const rim = add(scene, rimGeo, mat(RED, {emissive: RED, emissiveIntensity: 0.12, bumpScale: 0}));
const [gcx, gcz] = centroid(DE.main);
DEG.children.forEach(m => m.position.set(-gcx, 0, -gcz));
const onDE = o => {o.position.x -= gcx; o.position.z -= gcz; DEG.add(o);};

// ---------- Städte als kleine weiße Häuser, Reichstag, EU-Flagge, Schiffe ----------
const wallM = mat(0xfbf9f4), roofM = [mat(0xd9dde6), mat(0xc8ccd6), mat(0xeceef3)];
const roofGeo = (() => {const s = new THREE.Shape(); s.moveTo(-0.5, 0); s.lineTo(0.5, 0); s.lineTo(0, 0.5); s.closePath(); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); return g;})();
const segD = (x, z, [ax, az], [bx, bz]) => {const dx = bx - ax, dz = bz - az, t = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1e-9)); return Math.hypot(x - ax - t * dx, z - az - t * dz);};
const nearDE = (x, z, d) => {const r = DE.main; for (let i = 0; i < r.length; i++) if (segD(x, z, r[i], r[(i + 1) % r.length]) < d) return true; return false;};
function house(x, z, y, s, ry, tall) {const H = new THREE.Group(); H.position.set(x, y, z); H.rotation.y = ry; H.scale.setScalar(s);
  const hh = tall ? 1.6 + R() * 1.4 : 0.7 + R() * 0.3; add(H, rbox(0.8, hh, 0.8, 0.06), wallM, 0, hh / 2, 0);
  if (!tall) {const r = add(H, roofGeo, roofM[Math.floor(R() * 3)], 0, hh, 0); r.scale.set(0.9, 0.9, 0.82);} return H;}
const cities = [...Object.entries(CAPITALS).map(([n, p]) => [n, p, 1]), ...Object.entries(BIGCITIES).map(([n, p]) => [n, p, 0])];
for (const [n, [lo, la], cap] of cities) {if (!cap) continue; const [x, z] = P(lo, la), ci = countryAt(C, x, z); if (ci < 0) continue; const y = topY(C[ci]);
  const N = 6, rad = 0.045;
  for (let i = 0; i < N; i++) {const a = i / N * PI * 2 + R() * 0.7, d = (i < 2 && cap ? 0.2 : 0.45 + R() * 0.55) * rad, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d;
    if (countryAt(C, px, pz) !== ci || (ci !== GI && nearDE(px, pz, 0.03))) continue;
    if (n === 'Berlin' && d < 0.035) continue;
    const H = house(px, pz, y, 0.03 + R() * 0.008, R() * PI, i < 2); if (ci === GI) onDE(H); else scene.add(H);}}
// Berlin: kleines Reichstagsgebäude mit Glaskuppel
{const [x, z] = P(13.4, 52.52), Rg = new THREE.Group(); Rg.position.set(x, topY(DE), z); Rg.rotation.y = 0.2;
  add(Rg, rbox(0.09, 0.03, 0.058, 0.006), wallM, 0, 0.015, 0); for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(Rg, rbox(0.018, 0.042, 0.018, 0.004), wallM, sx * 0.041, 0.021, sz * 0.024);
  add(Rg, new THREE.SphereGeometry(0.017, 20, 12, 0, PI * 2, 0, PI / 2), new THREE.MeshStandardMaterial({color: 0xcfe4f2, roughness: 0.15, metalness: 0.2}), 0, 0.03, 0); onDE(Rg);}
// EU-Flagge in Brüssel
{const [x, z] = P(4.35, 50.85), F = grp(scene, x, topY(C[countryAt(C, x, z)]), z, -0.4);
  add(F, new THREE.CylinderGeometry(0.003, 0.0036, 0.2, 12), mat(0xf4f4f6, {metalness: 0.4, roughness: 0.4}), 0, 0.1, 0); add(F, new THREE.SphereGeometry(0.006, 12, 8), mat(0xf2c64e), 0, 0.203, 0);
  const ft = tex(600, 400, (g, w, h) => {g.fillStyle = '#2f4fae'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd84a';
    for (let i = 0; i < 12; i++) {const a = i / 12 * PI * 2, cx = w / 2 + Math.cos(a) * h * 0.32, cy = h / 2 + Math.sin(a) * h * 0.32; g.beginPath();
      for (let k = 0; k < 10; k++) {const r = k % 2 ? 9 : 21, b = -PI / 2 + k * PI / 5; g.lineTo(cx + Math.cos(b) * r, cy + Math.sin(b) * r);} g.closePath(); g.fill();}});
  const fg = new THREE.PlaneGeometry(0.1, 0.066, 20, 2); const fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) {const u = (fp.getX(i) + 0.05) / 0.1; fp.setZ(i, Math.sin(u * 6) * 0.005 * u);} fg.computeVertexNormals();
  add(F, fg, new THREE.MeshStandardMaterial({map: ft, roughness: 0.8, side: THREE.DoubleSide}), 0.051, 0.165, 0);}
// Schiffe
for (const [lo, la, ry] of [[3.5, 54.4, 0.5], [6.8, 55.2, -0.3], [16.5, 55.0, 1.0], [19.6, 56.3, 0.2], [0.5, 50.6, 0.2], [-4.5, 47.0, 1.1], [12.6, 44.2, 2.3], [5.0, 42.6, -0.5], [9.5, 40.6, 1.4], [17.6, 41.6, 0.8], [-7.5, 44.6, 0.3]]) {
  const [x, z] = P(lo, la); if (countryAt(C, x, z) >= 0) continue;
  const S = grp(scene, x, SEA_Y, z, ry); add(S, rbox(0.06, 0.012, 0.018, 0.005), mat(0x3f4c66), 0, 0.006, 0); add(S, rbox(0.03, 0.012, 0.014, 0.004), mat(0xfbf9f4), -0.008, 0.017, 0);
  const wake = add(S, new THREE.PlaneGeometry(0.1, 0.01).rotateX(-PI / 2), new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.45, depthWrite: false}), -0.075, 0.0008, 0); wake.castShadow = false;}

// ---------- Licht, Kamera, Ablauf ----------
lightRig(0, 0, 3.2); key.position.set(-1.6, 8.5, 1.2); key.intensity = 2.3; hemi.intensity = 0.8; scene.environmentIntensity = 0.35;
const pts = []; for (const [lo, la] of [[2.5, 55.4], [20, 55.4], [2.5, 45.6], [20, 45.6]]) {const [x, z] = P(lo, la); pts.push(V3(x, 0.05, z));}
pts.push(V3(gcx, LIFT + 0.12, gcz - NORTH - 0.72));
const f = fit(pts, -6, 48, {y0: 560, y1: 1380, x0: 30, x1: 1050});
makeCam([[0, ...f], [1, ...f]])(0); focus.intensity = 1.4; focus.position.set(gcx + 0.4, 3.2, gcz + 1.6); focus.target.position.set(gcx, 0.2, gcz - NORTH * 0.5); focus.target.updateMatrixWorld();
const shade = document.getElementById('shade'); shade.style.background = 'linear-gradient(to bottom,rgba(14,22,44,.78) 0,rgba(14,22,44,.55) 330px,rgba(14,22,44,.18) 520px,rgba(14,22,44,0) 640px),linear-gradient(to top,rgba(14,22,44,.86) 0,rgba(14,22,44,.62) 330px,rgba(14,22,44,.25) 480px,rgba(14,22,44,0) 600px)';
document.body.style.background = '#8fb9da';
if (CLEAN) document.getElementById('ov').style.display = shade.style.display = 'none';
else {document.body.className = 'titled'; document.getElementById('title').innerHTML = 'Was wäre, wenn<br>Deutschland aus<br>der EU austritt?';
  document.getElementById('src').textContent = 'IW Köln, Destatis, bpb · Stand 12.12.2026 · Modell vereinfacht';}
// Austritt: erst gerade nach oben (nichts streift die Nachbarn), dann nach Norden und leicht gekippt; Farbe wechselt im Aufstieg, der Umriss zeichnet sich nach
function setU(u) {const up = eio(seg(u, 0, 0.75)), side = eio(seg(u, 0.45, 1));
  DEG.position.set(gcx + 0.03 * side, SEA_Y + LIFT * up, gcz - NORTH * side); DEG.rotation.set(0.1 * side, 0.06 * side, -0.07 * side);
  deMat.color.copy(EUC).lerp(DEC, eio(seg(u, 0.12, 0.6)));
  const r = seg(u, 0.3, 0.85); rim.visible = r > 0; rimGeo.setDrawRange(0, Math.floor(RIM_N * eio(r) / 6) * 6);
  if (!CLEAN) document.getElementById('sub').textContent = u < 0.55 ? 'Ein Gedankenexperiment in Zahlen' : 'Dann wären es nur noch 26';}
const T0 = 0.6, T1 = 4.2;
window.TOTAL = 150; window.renderFrame = fr => {setU(UQ != null ? +UQ : seg(fr / 30, T0, T1)); renderer.render(scene, cam);};
window.renderFrame(UQ != null ? 0 : 150); window.ready = true;
