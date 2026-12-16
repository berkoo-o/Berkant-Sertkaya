// Stiltest 2 (Autobahn, 12.12.2026): Miniatur-Autobahn in der Blauen Stunde. Sechsspurige Autobahn auf einer Modellplatte, die in den Dunst führt,
// Schilderbrücke mit blauen Wegweisern („A 7 Hamburg Hannover“), Autos mit Scheinwerfern, Leitplanken, Bäume. Roter Faden: das rote Auto auf der A7.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, glowSprite, shieldDraw} from './common.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, sky: 0x8fa6e0, ground: 0x2a2f45, hemi: 1.05, key: 1.3, keyCol: 0xffc9a8, shadowR: 4, env: 0.25});
document.body.style.background = '#0b1430';
// Himmelskuppel mit Verlauf der Blauen Stunde; der Dunst hat die Farbe des Horizonts, damit die Straße weich im Himmel verschwindet
const HZ = new THREE.Color(0xb38ba6); scene.fog = new THREE.Fog(HZ, 3.0, 11);
{const t = canvasTex(16, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#08112b'); gr.addColorStop(0.28, '#132250'); gr.addColorStop(0.4, '#2e3a78');
    gr.addColorStop(0.46, '#6c5d97'); gr.addColorStop(0.495, '#d99a92'); gr.addColorStop(0.5, '#b38ba6'); gr.addColorStop(1, '#2a2440'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const dome = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 32), new THREE.MeshBasicMaterial({map: t, side: THREE.BackSide, fog: false, depthWrite: false})); dome.position.set(0, -0.3, 0); scene.add(dome);
  // ein paar Sterne
  const sg = new THREE.BufferGeometry(), sp = []; for (let i = 0; i < 160; i++) {const a = R() * PI - PI, e = 0.12 + R() * 0.9; sp.push(Math.cos(e) * Math.sin(a) * 28, Math.sin(e) * 28, Math.cos(e) * Math.cos(a) * 28);}
  sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); scene.add(new THREE.Points(sg, new THREE.PointsMaterial({color: 0xdfe6ff, size: 0.05, fog: false, transparent: true, opacity: 0.7})));}
key.position.set(2.5, 2.2, -6); key.target.position.set(0, 0, -1.5); Object.assign(key.shadow.camera, {left: -3, right: 3, top: 4, bottom: -6});
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};

// ---------- Gelände: Wiese bis in den Dunst, Böschungen ----------
const grassT = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#3f5a3c'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) {g.fillStyle = `rgba(${40 + R() * 60},${70 + R() * 60},${40 + R() * 40},.5)`; g.fillRect(R() * w, R() * h, 2, 2);}}, {rep: [30, 30]});
add(new THREE.PlaneGeometry(60, 60).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: grassT, roughness: 1}), 0, -0.002, -8);

// ---------- Autobahn: zwei Richtungsfahrbahnen mit je drei Spuren, Mittelstreifen, Leitplanken ----------
const LW = 0.07, CW = 3 * LW + 0.05, MED = 0.06, ZF = 2.6, ZB = -16, LEN = ZF - ZB, ZC = (ZF + ZB) / 2;
const roadT = canvasTex(512, 1024, (g, w, h) => {g.fillStyle = '#3b3d45'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) {const v = 40 + R() * 40; g.fillStyle = `rgba(${v},${v},${v + 6},.35)`; g.fillRect(R() * w, R() * h, 2, 2);}
  const sx = x => x / CW * w; g.fillStyle = '#f2f2ee';
  g.fillRect(sx(0.012), 0, 6, h); g.fillRect(sx(0.012 + 3 * LW) , 0, 6, h);            // Randlinien (rechts Standstreifen)
  for (let k = 1; k < 3; k++) for (let y = 0; y < h; y += 256) g.fillRect(sx(0.012 + k * LW) - 3, y, 6, 120);}, {rep: [1, LEN / 1.2]});
for (const side of [-1, 1]) {const x = side * (MED / 2 + CW / 2); const m = new THREE.MeshStandardMaterial({map: roadT, roughness: 0.82});
  const r = add(new THREE.PlaneGeometry(CW, LEN).rotateX(-PI / 2), m, x, 0.004, ZC); if (side < 0) r.rotation.y = PI;}
add(new THREE.BoxGeometry(MED, 0.006, LEN), mat(0x4f6b45, 1), 0, 0.003, ZC);
// Leitplanken: Mitte doppelt, außen einfach, mit Pfosten
const rail = mat(0xc3c7cf, 0.35, 0.6), postM = mat(0x8d929c, 0.5, 0.4);
for (const x of [-0.012, 0.012, -(MED / 2 + CW + 0.006), MED / 2 + CW + 0.006]) {add(new THREE.BoxGeometry(0.004, 0.012, LEN), rail, x, 0.024, ZC);
  const posts = new THREE.InstancedMesh(new THREE.BoxGeometry(0.005, 0.026, 0.005), postM, 140); let i = 0;
  for (let z = ZF; z > ZB && i < 140; z -= 0.14) {posts.setMatrixAt(i++, new THREE.Matrix4().makeTranslation(x, 0.013, z));} posts.count = i; posts.castShadow = true; scene.add(posts);}
// Böschung mit Lärmschutzwall links, Baumreihen beidseitig
{const tm = [mat(0x2f4a35, 0.95), mat(0x385a3c, 0.95), mat(0x2b4030, 0.95)], trunk = mat(0x4a3a2c, 0.9);
  for (let z = ZF; z > -9; z -= 0.16 + R() * 0.12) for (const side of [-1, 1]) {if (R() < 0.25) continue; const x = side * (0.62 + R() * 0.9), s = 0.6 + R() * 0.7;
    if (R() < 0.5) {add(new THREE.ConeGeometry(0.06 * s, 0.26 * s, 8), tm[0], x, 0.13 * s + 0.02, z); add(new THREE.CylinderGeometry(0.008, 0.01, 0.04, 6), trunk, x, 0.02, z);}
    else {add(new THREE.IcosahedronGeometry(0.075 * s, 1), tm[1 + (R() < 0.5 ? 1 : 0)], x, 0.11 * s + 0.03, z); add(new THREE.CylinderGeometry(0.008, 0.012, 0.1 * s, 6), trunk, x, 0.05 * s, z);}}}

// ---------- Schilderbrücke mit zwei Wegweisern über der rechten Fahrbahn und einem über der linken ----------
const GZ = -0.55, GH = 0.36, gal = mat(0x9aa0aa, 0.4, 0.7);
const span = MED + 2 * CW + 0.12;
for (const sx of [-1, 1]) {const x = sx * span / 2; for (const dz of [-0.03, 0.03]) add(new THREE.BoxGeometry(0.012, GH + 0.05, 0.012), gal, x, (GH + 0.05) / 2, GZ + dz);
  for (let y = 0.04; y < GH; y += 0.06) add(new THREE.BoxGeometry(0.004, 0.004, 0.06), gal, x, y, GZ);
  add(new THREE.BoxGeometry(0.06, 0.02, 0.1), mat(0x777b84, 0.7), x, 0.01, GZ);}
for (const dy of [0, 0.05]) for (const dz of [-0.03, 0.03]) add(new THREE.BoxGeometry(span + 0.02, 0.008, 0.008), gal, 0, GH + dy - 0.005, GZ + dz);
for (let x = -span / 2; x < span / 2; x += 0.05) add(new THREE.BoxGeometry(0.004, 0.05, 0.004), gal, x, GH + 0.02, GZ + 0.03);
const BLUE = '#1f5bb4';
const signT = (draw, w, h) => canvasTex(w, h, (g, ww, hh) => {g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(0, 0, ww, hh, 22); g.fill(); g.fillStyle = BLUE; g.beginPath(); g.roundRect(12, 12, ww - 24, hh - 24, 16); g.fill(); draw(g, ww, hh);});
const shield = (g, n, x, y, h) => {const c = document.createElement('canvas'); c.width = h * 1.7; c.height = h; shieldDraw(n)(c.getContext('2d'), c.width, c.height); g.drawImage(c, x, y);};
const arrowUp = (g, x, y, s) => {g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + s * 0.5, y + s * 0.55); g.lineTo(x + s * 0.18, y + s * 0.55); g.lineTo(x + s * 0.18, y + s * 1.1); g.lineTo(x - s * 0.18, y + s * 1.1); g.lineTo(x - s * 0.18, y + s * 0.55); g.lineTo(x - s * 0.5, y + s * 0.55); g.closePath(); g.fill();};
const signs = [
  {x: MED / 2 + CW * 0.36, w: 0.2, h: 0.13, t: signT((g, w, h) => {shield(g, 7, 40, 34, 96); T(g, 'Hamburg', 40, 190, '600 64px "Inter Tight"', '#fff', 'left'); T(g, 'Hannover', 40, 262, '600 64px "Inter Tight"', '#fff', 'left'); arrowUp(g, w - 90, 40, 110);}, 512, 330)},
  {x: MED / 2 + CW * 0.86, w: 0.13, h: 0.13, t: signT((g, w, h) => {T(g, 'Kassel-', 34, 110, '600 54px "Inter Tight"', '#fff', 'left'); T(g, 'Nord', 34, 172, '600 54px "Inter Tight"', '#fff', 'left'); g.save(); g.translate(w - 70, 250); g.rotate(PI / 4); arrowUp(g, 0, -60, 90); g.restore();}, 330, 330)},
  {x: -(MED / 2 + CW * 0.5), w: 0.2, h: 0.13, t: signT((g, w, h) => {shield(g, 7, 40, 34, 96); T(g, 'Würzburg', 40, 190, '600 64px "Inter Tight"', '#fff', 'left'); T(g, 'Ulm', 40, 262, '600 64px "Inter Tight"', '#fff', 'left');}, 512, 330), back: true}];
for (const s of signs) {const m = new THREE.MeshStandardMaterial({map: s.t, roughness: 0.4, emissive: 0xffffff, emissiveMap: s.t, emissiveIntensity: 0.32}), b = mat(0x6d727c, 0.6, 0.5);
  const S = add(new THREE.BoxGeometry(s.w, s.h, 0.006), [b, b, b, b, s.back ? b : m, s.back ? m : b], s.x, GH - s.h / 2 + 0.015, GZ + (s.back ? -0.04 : 0.04));}

// ---------- Autos: rechts weg von der Kamera (Rücklichter), links entgegen (Scheinwerfer); das rote Auto ist die A7-Heldin ----------
const glassM = mat(0x1a2233, 0.15, 0.3), tyre = mat(0x16171b, 0.8), headM = new THREE.MeshStandardMaterial({color: 0xfff6e0, emissive: 0xfff1d0, emissiveIntensity: 3}), tailM = new THREE.MeshStandardMaterial({color: 0x7a1a1a, emissive: 0xff3a2a, emissiveIntensity: 1.4});
function car(x, z, col, dir, len = 0.11, truck = false) {const G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = dir > 0 ? 0 : PI; scene.add(G); const body = mat(col, 0.35, 0.3);
  if (truck) {add(rbox(0.055, 0.07, 0.22, 0.006), mat(0xe8e6e1, 0.6), 0, 0.045, 0.03, G); add(rbox(0.055, 0.05, 0.05, 0.008), body, 0, 0.034, -0.11, G); add(rbox(0.052, 0.022, 0.012, 0.004), glassM, 0, 0.045, -0.136, G);}
  else {add(rbox(0.05, 0.022, len, 0.008), body, 0, 0.018, 0, G); add(rbox(0.042, 0.018, len * 0.5, 0.008), glassM, 0, 0.034, len * 0.04, G); add(rbox(0.044, 0.004, len * 0.46, 0.002), body, 0, 0.044, len * 0.04, G);}
  for (const sx of [-1, 1]) for (const dz of [-0.035, 0.035]) add(new THREE.CylinderGeometry(0.009, 0.009, 0.008, 12).rotateZ(PI / 2), tyre, sx * 0.024, 0.009, dz * (truck ? 2 : 1), G);
  const fz = -(truck ? 0.136 : len / 2), bz = truck ? 0.142 : len / 2;
  for (const sx of [-1, 1]) {add(new THREE.BoxGeometry(0.01, 0.006, 0.003), headM, sx * 0.016, 0.02, fz - 0.001, G); add(new THREE.BoxGeometry(0.01, 0.005, 0.003), tailM, sx * 0.018, 0.024, bz + 0.001, G);}
  // Lichtkegel vorn (nur entgegenkommende sieht man) und weiches Leuchten hinten
  const hg = glowSprite('255,236,200', 0.09, 0.9); hg.position.set(0, 0.022, fz - 0.01); G.add(hg);
  const tg = glowSprite('255,70,50', 0.05, 0.55); tg.position.set(0, 0.024, bz + 0.006); G.add(tg); return G;}
const laneX = (side, k) => side * (MED / 2 + 0.012 + LW * (k + 0.5));
const CARS = [[1, 1, -0.25, RED], [1, 2, -1.15, 0x2a3550, true], [1, 0, -0.9, 0xe9e7e2], [1, 1, -1.4, 0xc9ccd2], [1, 0, -2.6, 0x3c4350], [1, 2, -3.4, 0xe9e7e2], [1, 1, -4.6, 0x5b6170], [1, 0, -5.8, 0xd8d6d0],
  [-1, 1, 0.1, 0xd9d7d2], [-1, 0, -0.9, 0x4a5262], [-1, 2, -2.0, 0xe6e4df, true], [-1, 1, -3.2, 0x2c3445], [-1, 0, -4.4, 0xc4c7cd], [-1, 2, -6.0, 0x8b909a]];
for (const [side, k, z, c, tr] of CARS) car(laneX(side, side > 0 ? k : 2 - k), z, c, side > 0 ? 1 : -1, 0.11, tr);

// ---------- Licht: Himmel kühl, ein warmer Rest am Horizont von vorn, Schilder leicht angestrahlt ----------
const fill = new THREE.DirectionalLight(0x9fb3ff, 0.55); fill.position.set(-3, 4, 4); scene.add(fill);
const sp = new THREE.SpotLight(0xfff0d8, 9, 3, 0.5, 0.8, 1.5); sp.position.set(0, 0.9, GZ + 0.8); sp.target.position.set(0, GH - 0.06, GZ); scene.add(sp, sp.target);

// ---------- Kamera: hinter dem roten Auto, etwas erhöht über der rechten Fahrbahn ----------
cam.fov = 30; cam.far = 70; cam.updateProjectionMatrix(); cam.position.set(0.3, 0.32, 2.2); cam.lookAt(0.05, 0.12, -2.5); cam.updateMatrixWorld();
await overlay('dark', '10,14,32');
renderer.render(scene, cam); window.ready = true;
