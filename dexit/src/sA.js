// Dexit-Stiltest A „Runder Tisch“ (15.12.2026): helles Studio, EU-Tisch mit zwölf Sternen und 27 Stühlen mit Flaggen.
// Deutschlands Stuhl rückt vom Tisch weg und wird gold, ein roter gestrichelter Umriss markiert den leeren Platz. Aufruf: stiltest.html?s=A (&t=<Sekunde> für ein Standbild)
import {THREE, PI, RED, V3, rbox, setup, fitCam, overlay, boxPts} from './common.js';
import {EU, flagTex, starGeo, dashPath, rrect2, sm, seg, lerp, run} from './eu.js';
const {renderer, scene, cam} = setup({env: 0.45, hemi: 0.72, key: 2.4, sky: 0xffffff, ground: 0xcfc4b3, shadowR: 6});
await overlay('light', '233,226,214', {title: 'Deutschland raus<br>aus der EU?', sub: '', src: 'Stiltest A „Runder Tisch“ · Modell vereinfacht'});
document.getElementById('logo').style.display = 'none'; document.body.style.background = '#e9e2d6';
document.getElementById('shade').style.background = 'linear-gradient(to top,rgba(233,226,214,.96) 0,rgba(233,226,214,.82) 330px,rgba(233,226,214,.44) 470px,rgba(233,226,214,0) 600px)';
const subEl = document.getElementById('sub');
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...o});
const add = (geo, mat, x = 0, y = 0, z = 0, par = scene) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};
const flat = m => {m.rotation.x = -PI / 2; m.castShadow = false; return m;};

// ---------- Boden und Teppich
flat(add(new THREE.PlaneGeometry(60, 60), M(0xddd5c8, {roughness: 0.95})));
flat(add(new THREE.CircleGeometry(2.32, 128), M(0x1d2b55, {roughness: 1}), 0, 0.002, 0));
flat(add(new THREE.RingGeometry(2.13, 2.165, 128), M(0xd2ac3e, {roughness: 0.7}), 0, 0.003, 0));

// ---------- Tisch: EU-Blau mit zwölf goldenen Sternen
const blue = new THREE.MeshPhysicalMaterial({color: 0x1f409a, roughness: 0.5, clearcoat: 0.25, clearcoatRoughness: 0.4, envMapIntensity: 0.5}), navy = M(0x18306f, {roughness: 0.5});
const gold = M(0xf0bf2c, {metalness: 0.55, roughness: 0.32});
add(new THREE.LatheGeometry([[0, 0], [0.97, 0], [1, 0.025], [1, 0.06], [0.985, 0.075], [0, 0.075]].map(p => new THREE.Vector2(...p)), 128), blue, 0, 0.6, 0);
add(new THREE.TorusGeometry(0.993, 0.008, 10, 128), gold, 0, 0.672, 0).rotation.x = PI / 2;
add(new THREE.CylinderGeometry(0.3, 0.4, 0.57, 64), navy, 0, 0.315, 0); add(new THREE.CylinderGeometry(0.6, 0.64, 0.03, 64), navy, 0, 0.015, 0);
for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.085, 0.012), gold, Math.sin(a) * 0.5, 0.676, -Math.cos(a) * 0.5).rotation.x = -PI / 2;}

// ---------- 27 Stühle mit Flagge, Namensschild und Blatt auf dem Tisch
const RC = 1.36, N = 27, iDE = EU.indexOf('DE'), TH0 = 38 * PI / 180;
const white = M(0xf6f2ea, {roughness: 0.55}), pad = M(0x2a4fae, {roughness: 0.8}), steel = M(0xb4b7be, {metalness: 0.7, roughness: 0.35}), paper = M(0xfbf9f3, {roughness: 0.9});
function chair(code, th) {const g = new THREE.Group(), fr = code === 'DE' ? white.clone() : white, pd = code === 'DE' ? pad.clone() : pad;
  add(rbox(0.2, 0.03, 0.2, 0.012), fr, 0, 0.345, 0, g); add(rbox(0.176, 0.022, 0.176, 0.01), pd, 0, 0.368, 0, g);
  add(rbox(0.2, 0.25, 0.028, 0.012), fr, 0, 0.5, 0.098, g); add(rbox(0.17, 0.19, 0.012, 0.005), pd, 0, 0.5, 0.08, g);
  for (const [x, z] of [[-0.085, -0.085], [0.085, -0.085], [-0.085, 0.1], [0.085, 0.1]]) add(new THREE.CylinderGeometry(0.01, 0.008, 0.335, 10), fr, x, 0.1675, z, g);
  add(new THREE.CylinderGeometry(0.0055, 0.0055, 0.52, 10), steel, 0, 0.78, 0.119, g); add(new THREE.SphereGeometry(0.011, 12, 8), steel, 0, 1.047, 0.119, g);
  const fl = new THREE.Group(); fl.position.set(0, 0.955, 0.119); const fg = new THREE.PlaneGeometry(0.225, 0.15); fg.translate(0.118, 0, 0);
  add(fg, new THREE.MeshStandardMaterial({map: flagTex(code), roughness: 0.75, side: THREE.DoubleSide}), 0, 0, 0, fl).receiveShadow = false; g.add(fl);
  g.position.set(Math.sin(th) * RC, 0, Math.cos(th) * RC); g.rotation.y = th; scene.add(g);
  add(rbox(0.1, 0.036, 0.012, 0.003), paper, Math.sin(th) * 0.905, 0.694, Math.cos(th) * 0.905).rotation.y = th;
  add(new THREE.BoxGeometry(0.085, 0.002, 0.115), paper, Math.sin(th) * 0.79, 0.677, Math.cos(th) * 0.79).rotation.y = th + ((i7 = (i7 * 7 + 3) % 11) - 5) * 0.03;
  return {g, fl, fr, pd, code};}
let i7 = 1;
const chairs = EU.map((code, i) => chair(code, TH0 + (i - iDE) * 2 * PI / N));
const de = chairs[iDE], GOLD1 = new THREE.Color(0xf1c232), GOLD2 = new THREE.Color(0xd9a11b), W0 = white.color.clone(), P0 = pad.color.clone();

// ---------- roter Umriss am leeren Platz (auf dem Boden)
const red = new THREE.MeshBasicMaterial({color: RED, toneMapped: false});
const outline = dashPath(rrect2(0.32, 0.34, 0.05).map(([x, z]) => V3(Math.sin(TH0) * RC + x * Math.cos(TH0) + (z + 0.012) * Math.sin(TH0), 0.008, Math.cos(TH0) * RC - x * Math.sin(TH0) + (z + 0.012) * Math.cos(TH0))), 0.045, 0.028, 0.02, red);
scene.add(outline);

// ---------- Ablauf (5 s)
const PTS = boxPts(-1.52, 1.68, 0, 1.03, -1.52, 1.9);
run(5, t => {
  const u = sm(seg(t, 0.7, 2.3)), sw = sm(seg(t, 1.2, 2.5)), cu = sm(seg(t, 0.9, 1.9)), r = RC + 0.8 * u;
  de.g.position.set(Math.sin(TH0) * r, 0, Math.cos(TH0) * r); de.g.rotation.y = TH0 + 0.5 * sw;
  de.fr.color.copy(W0).lerp(GOLD1, cu); de.pd.color.copy(P0).lerp(GOLD2, cu);
  outline.show(seg(t, 1.5, 2.7));
  const az = lerp(-7, 7, t / 5), el = lerp(43, 40.5, sm(t / 5)); fitCam(cam, PTS, az, el, {x0: 36, x1: 1044, y0: lerp(600, 452, sm(seg(t, 0.3, 4.7))), y1: 1400});   // ruhige Fahrt heran, die ganze Runde bleibt im Bild
  for (const c of chairs) c.fl.rotation.y = az * PI / 180 - c.g.rotation.y;
  subEl.textContent = t < 2.5 ? 'Am Tisch der EU sitzen 27 Staaten' : 'Dann wären es nur noch 26';
  subEl.style.opacity = t < 2.5 ? 1 - seg(t, 2.3, 2.5) : seg(t, 2.5, 2.7);
  renderer.render(scene, cam);});
