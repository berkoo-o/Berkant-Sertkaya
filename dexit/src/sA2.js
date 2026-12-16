// Dexit-Stiltest A2 (15.12.2026): Stil A (helles Studio, EU-Blau, dunkelblauer Teppich) ohne Stühle, in drei Fassungen:
//   v=1 Fahnenständer rund um den Tisch · v=2 Spielfiguren mit Flagge · v=3 runde Scheibe aus 27 Teilen mit Tischflaggen.
// Deutschland rückt heraus und wird gold, ein roter gestrichelter Umriss markiert die Lücke. Aufruf: stiltest.html?s=A2&v=1|2|3 (&t=<Sekunde> für ein Standbild)
import {THREE, PI, RED, V3, setup, fitCam, overlay, boxPts} from './common.js';
import {EU, flagTex, starGeo, dashPath, sm, seg, lerp, run} from './eu.js';
const VAR = new URLSearchParams(location.search).get('v') || '1', NAME = {1: 'Fahnenständer', 2: 'Spielfiguren', 3: 'Scheibe aus 27 Teilen'}[VAR];
const {renderer, scene, cam} = setup({env: 0.45, hemi: 0.72, key: 2.4, sky: 0xffffff, ground: 0xcfc4b3, shadowR: 6});
await overlay('light', '233,226,214', {title: 'Deutschland raus<br>aus der EU?', sub: '', src: `Stiltest A${VAR} „${NAME}“ · Modell vereinfacht`});
document.getElementById('logo').style.display = 'none'; document.body.style.background = '#e9e2d6';
document.getElementById('shade').style.background = 'linear-gradient(to top,rgba(233,226,214,.96) 0,rgba(233,226,214,.82) 330px,rgba(233,226,214,.44) 470px,rgba(233,226,214,0) 600px)';
const subEl = document.getElementById('sub');
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...o});
const add = (geo, mat, x = 0, y = 0, z = 0, par = scene) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};
const flat = m => {m.rotation.x = -PI / 2; m.castShadow = false; return m;};
const lathe = (pts, n = 96) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), n);

// ---------- Boden und Teppich
flat(add(new THREE.PlaneGeometry(60, 60), M(0xddd5c8, {roughness: 0.95})));
flat(add(new THREE.CircleGeometry(2.36, 128), M(0x1d2b55, {roughness: 1}), 0, 0.002, 0));
flat(add(new THREE.RingGeometry(2.17, 2.205, 128), M(0xd2ac3e, {roughness: 0.7}), 0, 0.003, 0));
const blue = new THREE.MeshPhysicalMaterial({color: 0x1f409a, roughness: 0.5, clearcoat: 0.25, clearcoatRoughness: 0.4, envMapIntensity: 0.5}), navy = M(0x18306f, {roughness: 0.5});
const gold = M(0xf0bf2c, {metalness: 0.55, roughness: 0.32}), white = M(0xf6f2ea, {roughness: 0.42}), steel = M(0xb4b7be, {metalness: 0.7, roughness: 0.35});
const GOLD = new THREE.Color(0xf1c232), N = 27, iDE = EU.indexOf('DE'), STEP = 2 * PI / N;

// ---------- Flaggen: wehen leicht und zeigen immer zur Kamera
const flags = [];
function mkFlag(code, w, h) {const g = new THREE.Group(), geo = new THREE.PlaneGeometry(w, h, 14, 1); geo.translate(w / 2 + 0.007, 0, 0);
  add(geo, new THREE.MeshStandardMaterial({map: flagTex(code), roughness: 0.75, side: THREE.DoubleSide}), 0, 0, 0, g).receiveShadow = false;
  flags.push({g, geo, base: geo.attributes.position.array.slice(), w, ph: flags.length * 1.7, par: null}); return g;}
function wave(t, az) {for (const f of flags) {const p = f.geo.attributes.position; for (let i = 0; i < p.count; i++) {const x = f.base[i * 3]; p.setZ(i, Math.sin(x * 24 - t * 4.5 + f.ph) * 0.011 * Math.max(0, x) / f.w);}
    p.needsUpdate = true; f.geo.computeVertexNormals(); f.g.rotation.y = az - f.par.rotation.y;}}
const table = (r = 1) => {add(lathe([[0, 0], [r - 0.03, 0], [r, 0.025], [r, 0.06], [r - 0.015, 0.075], [0, 0.075]], 128), blue, 0, 0.6, 0);
  add(new THREE.TorusGeometry(r - 0.007, 0.008, 10, 128), gold, 0, 0.672, 0).rotation.x = PI / 2; flat(add(new THREE.RingGeometry(0.76, 0.772, 96), gold, 0, 0.6762, 0));
  add(new THREE.CylinderGeometry(0.3, 0.4, 0.57, 64), navy, 0, 0.315, 0); add(new THREE.CylinderGeometry(0.6, 0.64, 0.03, 64), navy, 0, 0.015, 0);
  for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.085, 0.012), gold, Math.sin(a) * 0.5, 0.676, -Math.cos(a) * 0.5).rotation.x = -PI / 2;}};
const red = new THREE.MeshBasicMaterial({color: RED, toneMapped: false});
const ringPts = (cx, cz, r, n = 40) => Array.from({length: n}, (_, i) => V3(cx + Math.cos(i / n * 2 * PI) * r, 0.008, cz + Math.sin(i / n * 2 * PI) * r));
let de, outline, PTS, TH0, R0, DR, sub0, fill;

if (VAR === '1') {   // ---------- Fahnenständer rund um den Tisch
  table(); TH0 = 38 * PI / 180; R0 = 1.43; DR = 0.8; sub0 = 'Rund um den Tisch stehen 27 Flaggen';
  const items = EU.map((code, i) => {const th = TH0 + (i - iDE) * STEP, g = new THREE.Group(), m = code === 'DE' ? white.clone() : white;
    add(lathe([[0, 0], [0.085, 0], [0.09, 0.01], [0.08, 0.026], [0.02, 0.04], [0.014, 0.09], [0, 0.09]], 32), m, 0, 0, 0, g); add(new THREE.CylinderGeometry(0.0085, 0.0085, 1.03, 12), m, 0, 0.6, 0, g); add(new THREE.SphereGeometry(0.02, 16, 12), gold, 0, 1.128, 0, g);
    const fl = mkFlag(code, 0.3, 0.2); fl.position.y = 0.99; g.add(fl); flags[flags.length - 1].par = g; g.position.set(Math.sin(th) * R0, 0, Math.cos(th) * R0); scene.add(g); return {g, m};});
  de = items[iDE]; outline = dashPath(ringPts(Math.sin(TH0) * R0, Math.cos(TH0) * R0, 0.135), 0.045, 0.03, 0.02, red); PTS = boxPts(-1.56, 1.78, 0, 1.12, -1.56, 1.98);
} else if (VAR === '2') {   // ---------- Spielfiguren mit Flagge
  table(); TH0 = 38 * PI / 180; R0 = 1.36; DR = 0.8; sub0 = 'Am Tisch der EU stehen 27 Staaten';
  const pawn = lathe([[0, 0], [0.086, 0], [0.092, 0.012], [0.086, 0.032], [0.062, 0.062], [0.042, 0.2], [0.031, 0.31], [0.056, 0.326], [0.056, 0.342], [0.03, 0.356], [0, 0.356]], 40), head = new THREE.SphereGeometry(0.064, 32, 24);
  const items = EU.map((code, i) => {const th = TH0 + (i - iDE) * STEP, g = new THREE.Group(), m = code === 'DE' ? white.clone() : white;
    add(pawn, m, 0, 0, 0, g); add(head, m, 0, 0.412, 0, g);
    add(new THREE.CylinderGeometry(0.006, 0.006, 0.86, 10), steel, 0, 0.43, 0.125, g); add(new THREE.CylinderGeometry(0.03, 0.034, 0.012, 20), steel, 0, 0.006, 0.125, g); add(new THREE.SphereGeometry(0.012, 12, 8), gold, 0, 0.868, 0.125, g);
    const fl = mkFlag(code, 0.235, 0.157); fl.position.set(0, 0.765, 0.125); g.add(fl); flags[flags.length - 1].par = g; g.position.set(Math.sin(th) * R0, 0, Math.cos(th) * R0); g.rotation.y = th; scene.add(g); return {g, m};});
  de = items[iDE]; outline = dashPath(ringPts(Math.sin(TH0) * (R0 + 0.03), Math.cos(TH0) * (R0 + 0.03), 0.16), 0.045, 0.03, 0.02, red); PTS = boxPts(-1.52, 1.7, 0, 0.9, -1.52, 1.92);
} else {   // ---------- runde Scheibe aus 27 Teilen, Deutschland vorn in der Mitte
  TH0 = 0; R0 = 0; DR = 0.7; sub0 = 'Die EU besteht aus 27 Staaten';
  const HT = 0.26, R1 = 0.63, R2 = 1.32, GAP = 0.02, A0 = -STEP / 2 + GAP / 2, A1 = STEP / 2 - GAP / 2;
  add(lathe([[0, 0], [0.6, 0], [0.6, HT + 0.02], [0.585, HT + 0.035], [0, HT + 0.035]], 128), blue, 0, 0, 0); add(new THREE.TorusGeometry(0.59, 0.007, 10, 128), gold, 0, HT + 0.032, 0).rotation.x = PI / 2;
  for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.066, 0.012), gold, Math.sin(a) * 0.4, HT + 0.036, -Math.cos(a) * 0.4).rotation.x = -PI / 2;}
  const sh = new THREE.Shape(); sh.absarc(0, 0, R2, A0, A1, false); sh.absarc(0, 0, R1, A1, A0, true); sh.closePath();
  const wGeo = new THREE.ExtrudeGeometry(sh, {depth: HT - 0.024, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelOffset: -0.012, bevelSegments: 3}); wGeo.rotateX(-PI / 2); wGeo.translate(0, 0.012, 0);
  const wBlue = new THREE.MeshPhysicalMaterial({color: 0x2a4fb0, roughness: 0.5, clearcoat: 0.2, clearcoatRoughness: 0.4, envMapIntensity: 0.5});
  const items = EU.map((code, i) => {const th = (i - iDE) * STEP, g = new THREE.Group(), m = code === 'DE' ? wBlue.clone() : wBlue;
    add(wGeo, m, 0, 0, 0, g); add(new THREE.CylinderGeometry(0.022, 0.026, 0.012, 20), steel, 1.17, HT + 0.006, 0, g); add(new THREE.CylinderGeometry(0.0055, 0.0055, 0.29, 10), steel, 1.17, HT + 0.145, 0, g); add(new THREE.SphereGeometry(0.011, 12, 8), gold, 1.17, HT + 0.296, 0, g);
    const fl = mkFlag(code, 0.22, 0.147); fl.position.set(1.17, HT + 0.205, 0); g.add(fl); flags[flags.length - 1].par = g; g.rotation.y = th - PI / 2; scene.add(g); return {g, m};});
  de = items[iDE]; const o = []; for (let i = 0; i <= 8; i++) {const a = lerp(A0, A1, i / 8); o.push(V3(Math.sin(a) * (R2 - 0.02), 0.008, Math.cos(a) * (R2 - 0.02)));} for (let i = 0; i <= 8; i++) {const a = lerp(A1, A0, i / 8); o.push(V3(Math.sin(a) * (R1 + 0.03), 0.008, Math.cos(a) * (R1 + 0.03)));}
  outline = dashPath(o, 0.045, 0.03, 0.018, red); PTS = boxPts(-1.36, 1.45, 0, 0.58, -1.36, 2.06);
  // die Lücke leuchtet am Boden rot, damit man sie zwischen den Nachbarn sofort sieht
  const gs = new THREE.Shape(); gs.absarc(0, 0, R2 - 0.02, A0, A1, false); gs.absarc(0, 0, R1 + 0.03, A1, A0, true); gs.closePath();
  fill = new THREE.Mesh(new THREE.ShapeGeometry(gs, 10), new THREE.MeshBasicMaterial({color: RED, transparent: true, opacity: 0, toneMapped: false, depthWrite: false})); fill.rotation.set(-PI / 2, 0, -PI / 2); fill.position.y = 0.006; scene.add(fill);
}
scene.add(outline);
const C0 = de.m.color.clone(), CREAM = new THREE.Color(0xf6efdc);

// ---------- Ablauf (5 s)
run(5, t => {
  const u = sm(seg(t, 0.7, 2.3)), cu = sm(seg(t, 0.9, 1.9)), r = R0 + DR * u;
  de.g.position.set(Math.sin(TH0) * r, 0, Math.cos(TH0) * r);
  if (VAR === '3') {const c1 = sm(seg(t, 0.75, 1.05)), c2 = sm(seg(t, 1.0, 1.5)); de.m.color.copy(C0).lerp(CREAM, c1).lerp(GOLD, c2); fill.material.opacity = 0.42 * sm(seg(t, 1.5, 2.6));}   // erst hell, dann gold: kein grauer Zwischenton
  else de.m.color.copy(C0).lerp(GOLD, cu);
  outline.show(seg(t, 1.5, 2.7));
  const az = lerp(-7, 7, t / 5), el = lerp(43, 40.5, sm(t / 5)); fitCam(cam, PTS, az, el, {x0: 36, x1: 1044, y0: lerp(600, 452, sm(seg(t, 0.3, 4.7))), y1: 1400});
  wave(t, az * PI / 180);
  subEl.textContent = t < 2.5 ? sub0 : 'Dann wären es nur noch 26';
  subEl.style.opacity = t < 2.5 ? 1 - seg(t, 2.3, 2.5) : seg(t, 2.5, 2.7);
  renderer.render(scene, cam);});
