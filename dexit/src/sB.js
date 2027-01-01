// Dexit-Stiltest B „Pop-up-Buch“ (15.12.2026): aufgeschlagenes Pop-up-Buch auf einem Schreibtisch im warmen Lampenlicht. 27 Papierflaggen klappen hoch,
// Deutschlands Flagge wird an einem Papierstreifen aus dem Buch gezogen und bekommt einen goldenen Rand, ein roter gestrichelter Umriss zeigt die Lücke. Aufruf: stiltest.html?s=B (&t=<Sekunde>)
import {THREE, PI, RED, R, V3, canvasTex, rbox, setup, fitCam, overlay} from './common.js';
import {EU, flagTex, starGeo, dashPath, rrect2, grain, sm, seg, lerp, back, run} from './eu.js';
const {renderer, scene, cam, key} = setup({env: 0.16, hemi: 0.3, key: 0.3, keyCol: 0x9fb4ff, sky: 0xffe2c0, ground: 0x2a1a10, exposure: 1.05});
key.castShadow = false;
const spot = new THREE.SpotLight(0xffdcae, 86, 0, 0.62, 0.8, 2); spot.position.set(-2.3, 3.8, 1.9); spot.target.position.set(0.1, 0.2, 0); spot.castShadow = true;
spot.shadow.mapSize.set(2048, 2048); spot.shadow.bias = -0.0006; spot.shadow.normalBias = 0.008; spot.shadow.radius = 5; spot.shadow.camera.near = 1; spot.shadow.camera.far = 12; scene.add(spot, spot.target);
await overlay('dark', '13,9,6', {title: 'Deutschland raus<br>aus der EU?', sub: '', src: 'Stiltest B „Pop-up-Buch“ · Modell vereinfacht'});
document.getElementById('logo').style.display = 'none'; document.body.style.background = '#0d0906';
document.getElementById('shade').style.background = 'linear-gradient(to bottom,rgba(13,9,6,.9) 0,rgba(13,9,6,.62) 300px,rgba(13,9,6,.2) 470px,rgba(13,9,6,0) 590px),linear-gradient(to top,rgba(13,9,6,.94) 0,rgba(13,9,6,.7) 300px,rgba(13,9,6,.25) 460px,rgba(13,9,6,0) 580px)';
// leichte Unschärfe oben und unten wie bei einem Makro-Objektiv
{const d = document.createElement('div'); d.innerHTML = '<div style="position:absolute;left:0;right:0;top:0;height:640px;backdrop-filter:blur(5px);-webkit-mask-image:linear-gradient(to bottom,#000 0,#000 45%,transparent 100%)"></div><div style="position:absolute;left:0;right:0;bottom:0;height:520px;backdrop-filter:blur(5px);-webkit-mask-image:linear-gradient(to top,#000 0,#000 40%,transparent 100%)"></div>';
  document.body.insertBefore(d, document.getElementById('shade'));}
const subEl = document.getElementById('sub');
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.9, ...o});
const add = (geo, mat, x = 0, y = 0, z = 0, par = scene) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};
const Y0 = 0.012, YP = Y0 + 0.05;   // Oberkante Schneidematte, Oberkante der liegenden Buchseite
const ZR = [-0.36, -0.04, 0.28], HS = [0.17, 0.115, 0.06], DX = 0.188, SLOTS = [];
for (let r = 0; r < 3; r++) for (let k = 0; k < 9; k++) SLOTS.push({r, k, x: (k - 4) * DX, z: ZR[r]});
const X2 = x => (x + 0.87) / 1.74 * 1024, Z2 = z => (z + 0.585) / 1.17 * 688, BH = 1.05;   // BH = Höhe der stehenden Rückwand

// ---------- Schreibtisch, Schneidematte, Kleinkram
const woodTex = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#5d3f2a'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) {const y = R() * h, a = 0.02 + R() * 0.06; g.strokeStyle = R() > 0.3 ? `rgba(28,14,6,${a})` : `rgba(255,214,170,${a * 0.5})`; g.lineWidth = 2 + R() * 7; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 128) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 5); g.stroke();}
  g.fillStyle = 'rgba(20,10,4,.5)'; for (let k = 0; k < 4; k++) g.fillRect(0, k * 256, w, 3);}, {rep: [7, 7]});
const desk = add(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({map: woodTex, roughness: 0.62})); desk.rotation.x = -PI / 2; desk.castShadow = false;
const matTex = canvasTex(1024, 768, (g, w, h) => {g.fillStyle = '#2b594d'; g.fillRect(0, 0, w, h); grain(g, w, h, 4000, 0.03);
  for (let x = 32; x < w; x += 32) {g.fillStyle = `rgba(255,255,255,${x % 160 ? 0.13 : 0.32})`; g.fillRect(x, 24, 1.5, h - 48);} for (let y = 32; y < h; y += 32) {g.fillStyle = `rgba(255,255,255,${y % 160 ? 0.13 : 0.32})`; g.fillRect(24, y, w - 48, 1.5);}
  g.strokeStyle = 'rgba(255,255,255,.4)'; g.lineWidth = 3; g.strokeRect(24, 24, w - 48, h - 48);});
const mat = add(rbox(2.7, Y0, 2.05, 0.005), new THREE.MeshStandardMaterial({map: matTex, roughness: 0.85}), 0.2, Y0 / 2, 0.24); mat.rotation.y = -0.07;
{const p = new THREE.Group(), lac = M(0x2c5fb5, {roughness: 0.4}); add(new THREE.CylinderGeometry(0.014, 0.014, 0.6, 6), lac, 0, 0, 0, p); add(new THREE.ConeGeometry(0.014, 0.05, 6), M(0xd9b382), 0, 0.325, 0, p); add(new THREE.ConeGeometry(0.005, 0.018, 6), M(0x2a2a2e), 0, 0.342, 0, p);
  add(new THREE.CylinderGeometry(0.0145, 0.0145, 0.03, 12), M(0xc8cbd2, {metalness: 0.7, roughness: 0.3}), 0, -0.315, 0, p); add(new THREE.CylinderGeometry(0.013, 0.013, 0.03, 12), M(0xe9a7a0), 0, -0.345, 0, p);
  p.rotation.set(0, 0.42, PI / 2); p.position.set(-0.66, Y0 + 0.0123, 0.98); scene.add(p);}
{add(new THREE.CylinderGeometry(0.04, 0.04, 0.17, 32), M(0xf4f1ea, {roughness: 0.5}), 0.98, Y0 + 0.085, 0.86); add(new THREE.CylinderGeometry(0.042, 0.042, 0.06, 32), M(0x24448f, {roughness: 0.5}), 0.98, Y0 + 0.2, 0.86);}
const goldP = M(0xf0bd2e, {roughness: 0.78}), blueP = M(0x234b9f), creamP = M(0xf3ead9, {roughness: 0.95});
for (const [x, z, w, d, m, a] of [[1.12, 0.3, 0.16, 0.05, blueP, 0.5], [1.2, 0.05, 0.07, 0.07, goldP, 0.2], [-1.05, 0.62, 0.13, 0.04, creamP, 1.1]]) add(new THREE.BoxGeometry(w, 0.002, d), m, x, Y0 + 0.0012, z).rotation.y = a;
for (const [x, z, a] of [[1.1, 0.42, 0.4], [-0.85, 0.86, 1.2]]) {const s = add(starGeo(0.045, 0.004, 0), goldP, x, Y0 + 0.0005, z); s.rotation.set(-PI / 2, 0, a);}

// ---------- Buch: liegende Seite und stehende Rückwand mit den zwölf Sternen
const linen = M(0x1d2a4a, {roughness: 0.95});
const pageTex = canvasTex(1024, 688, (g, w, h) => {g.fillStyle = '#f4ecdb'; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#cfdcf1'; g.lineWidth = 30; for (let r = 150; r < 1000; r += 130) {g.beginPath(); g.arc(w / 2, 0, r, 0, PI); g.stroke();} grain(g, w, h, 6000, 0.035);
  g.strokeStyle = 'rgba(70,50,30,.55)'; g.lineWidth = 2.5; for (const f of SLOTS) {g.beginPath(); g.moveTo(X2(f.x - 0.034), Z2(f.z)); g.lineTo(X2(f.x + 0.034), Z2(f.z)); g.stroke();}
  g.beginPath(); g.moveTo(X2(-0.031), Z2(ZR[2])); g.lineTo(X2(-0.031), h); g.moveTo(X2(0.031), Z2(ZR[2])); g.lineTo(X2(0.031), h); g.stroke();});
const backTex = canvasTex(1024, 618, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.34, 40, w / 2, h * 0.4, w * 0.62); gr.addColorStop(0, '#2c57b4'); gr.addColorStop(1, '#1b3c8c'); g.fillStyle = gr; g.fillRect(0, 0, w, h); grain(g, w, h, 7000, 0.04);
  g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 4; g.strokeRect(26, 26, w - 52, h - 52);});
add(rbox(1.86, 0.02, 1.27, 0.008), linen, 0, Y0 + 0.01, 0);
add(new THREE.BoxGeometry(1.74, 0.03, 1.17), creamP, 0, Y0 + 0.035, 0);
{const p = add(new THREE.PlaneGeometry(1.74, 1.17), new THREE.MeshStandardMaterial({map: pageTex, roughness: 0.95}), 0, YP + 0.0006, 0); p.rotation.x = -PI / 2; p.castShadow = false;}
const backG = new THREE.Group(); backG.position.set(0, YP, -0.585); backG.rotation.x = 83 * PI / 180; scene.add(backG);
add(new THREE.BoxGeometry(1.74, 0.03, BH), creamP, 0, -0.015, -BH / 2, backG);
add(rbox(1.86, 0.02, BH + 0.03, 0.008), linen, 0, -0.04, -BH / 2 - 0.05, backG);
{const p = add(new THREE.PlaneGeometry(1.74, BH), new THREE.MeshStandardMaterial({map: backTex, roughness: 0.95}), 0, 0.0006, -BH / 2, backG); p.rotation.x = -PI / 2; p.castShadow = false;}
for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.05, 0.006, 0), goldP, Math.sin(a) * 0.25, 0.03, -0.7 - Math.cos(a) * 0.25, backG).rotation.x = -PI / 2;}

// ---------- 27 Papierflaggen in drei Reihen, Deutschland vorn in der Mitte auf dem Zugstreifen
const cardM = M(0xfbf8f1, {roughness: 0.92}), iDEslot = 2 * 9 + 4, others = EU.filter(c => c !== 'DE'); let oi = 0;
function mkFlag(code, s) {const g = new THREE.Group(), h0 = HS[s.r], bm = code === 'DE' ? cardM.clone() : cardM;
  add(new THREE.BoxGeometry(0.024, h0 + 0.01, 0.003), cardM, 0, (h0 + 0.01) / 2, -0.0036, g);
  add(new THREE.BoxGeometry(0.172, 0.126, 0.004), bm, 0, h0 + 0.063, 0, g);
  add(new THREE.PlaneGeometry(0.154, 0.108), new THREE.MeshStandardMaterial({map: flagTex(code, 0, 4), roughness: 0.92}), 0, h0 + 0.063, 0.0024, g).castShadow = false;
  g.position.set(s.x, YP + 0.0045, s.z); g.rotation.order = 'YXZ'; g.rotation.y = -s.x * 0.22; scene.add(g); return {g, s, code, bm, t0: 0.3 + (2 - s.r) * 0 + s.r * 0.22 + Math.abs(s.k - 4) * 0.035};}
const flags = SLOTS.map((s, i) => mkFlag(i === iDEslot ? 'DE' : others[oi++], s)), de = flags[iDEslot];
const stripTex = canvasTex(128, 1024, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, w, h); grain(g, w, h, 900, 0.03); g.fillStyle = '#24448f'; g.beginPath(); g.moveTo(w / 2, h - 60); g.lineTo(w / 2 - 34, h - 130); g.lineTo(w / 2 + 34, h - 130); g.closePath(); g.fill(); g.fillRect(w / 2 - 9, h - 250, 18, 125);});
const strip = add(new THREE.BoxGeometry(0.05, 0.003, 0.5), [cardM, cardM, new THREE.MeshStandardMaterial({map: stripTex, roughness: 0.92}), cardM, cardM, cardM], 0, YP + 0.0027, ZR[2] + 0.19);
const C0 = cardM.color.clone(), GOLD = new THREE.Color(0xf1c232);

// ---------- roter gestrichelter Umriss an der leeren Stelle
const red = new THREE.MeshBasicMaterial({color: RED, toneMapped: false}), GY = YP + 0.0045 + HS[2];
const ghost = dashPath(rrect2(0.172, 0.126, 0.012, 3).map(([x, y]) => V3(x, GY + 0.063 + y, ZR[2])), 0.022, 0.014, 0.007, red); scene.add(ghost);
const ghostS = dashPath([V3(0, GY - 0.004, ZR[2]), V3(0, YP + 0.012, ZR[2])], 0.02, 0.012, 0.007, red, false); scene.add(ghostS);

// ---------- Ablauf (5 s)
const PTS = [V3(-0.95, 1.13, -0.73), V3(0.95, 1.13, -0.73), V3(-0.95, 0, -0.73), V3(0.95, 0, -0.73), V3(-0.95, 0, 0.66), V3(0.95, 0, 0.66), V3(-0.2, 0, 1.13), V3(0.2, 0, 1.13)];
run(5, t => {
  for (const f of flags) f.g.rotation.x = (1 - back(seg(t, f.t0, f.t0 + 0.5), 1.3)) * PI / 2 * 0.955;
  const pu = seg(t, 1.9, 3.2), dz = 0.42 * sm(pu); strip.position.z = ZR[2] + 0.19 + dz; de.g.position.z = ZR[2] + dz; de.g.rotation.x += -0.2 * Math.sin(PI * pu) * (1 - pu);
  de.bm.color.copy(C0).lerp(GOLD, sm(seg(t, 2.2, 3.1)));
  const gu = seg(t, 2.5, 3.5); ghost.show(gu); ghostS.show(seg(t, 3.3, 3.6));
  const az = lerp(-9, 8, t / 5), el = lerp(33, 30.5, sm(t / 5)); fitCam(cam, PTS, az, el, {x0: 50, x1: 1030, y0: 565, y1: 1435});
  subEl.textContent = t < 2.6 ? 'Die EU hat 27 Mitgliedstaaten' : 'Dann wären es nur noch 26';
  subEl.style.opacity = t < 2.6 ? seg(t, 0.2, 0.5) * (1 - seg(t, 2.4, 2.6)) : seg(t, 2.6, 2.8);
  renderer.render(scene, cam);});
