// Stil 3: Fallblattanzeige wie auf einem Bahnhof, abends in einer großen Bahnhofshalle. Die Anzeige zeigt das Ergebnis der Abstimmung in der Knesset,
// die „61“ der Mehrheit steht auf roten Blättern (roter Faden). Im Video klappern die Blätter bei jeder neuen Zahl um.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, boxPts, glowSprite, clockDraw} from './common.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.05, env: 0.22, key: 1.4, hemi: 0.18, sky: 0x9fb4d8, ground: 0x2a241f, shadowR: 6, keyCol: 0xffe2bc});
key.position.set(-4, 9, 7); key.target.position.set(0, 3, 0); Object.assign(key.shadow.camera, {left: -8, right: 8, top: 8, bottom: -3, far: 40});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0d1018'); gr.addColorStop(0.6, '#1b2130'); gr.addColorStop(1, '#0b0c10'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
scene.fog = new THREE.Fog(0x141823, 18, 40);
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
const mat = (c, r = 0.6, m = 0) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m});
const steel = mat(0x23262c, 0.5, 0.6), steel0 = () => steel;
// ---------------------------------------------------------------- Halle
const floorTex = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#6d6a66'; g.fillRect(0, 0, w, h); const n = 8, s = w / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {const v = 100 + R() * 16; g.fillStyle = `rgb(${v + 6},${v + 3},${v})`; g.fillRect(i * s + 3, j * s + 3, s - 6, s - 6);}}, {rep: [6, 6]});
const floor = add(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({map: floorTex, roughness: 0.32, metalness: 0.05}), 0, 0, 0); floor.rotation.x = -PI / 2;
// Rückwand mit hohen Bogenfenstern (Abenddämmerung)
const winTex = canvasTex(512, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2c3b5e'); gr.addColorStop(0.55, '#6d7fa6'); gr.addColorStop(1, '#d9a27c'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#141720'; g.lineWidth = 14; for (let x = 0; x <= w; x += w / 4) {g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();} for (let y = 0; y <= h; y += h / 8) {g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();}});
const wall = mat(0x3a3632, 0.85), WZ = -13;
add(new THREE.BoxGeometry(40, 18, 0.4), wall, 0, 9, WZ - 0.2);
for (const x of [-12, -6, 0, 6, 12]) {const sh = new THREE.Shape(); sh.moveTo(-2.1, 0); sh.lineTo(2.1, 0); sh.lineTo(2.1, 7.5); sh.absarc(0, 7.5, 2.1, 0, PI, false); sh.lineTo(-2.1, 0);
  const geo = new THREE.ShapeGeometry(sh, 24); const uv = geo.attributes.uv, pos = geo.attributes.position; for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) + 2.1) / 4.2, pos.getY(i) / 9.6);
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({map: winTex, fog: false})); m.position.set(x, 1.6, WZ + 0.01); scene.add(m);
  add(new THREE.BoxGeometry(4.6, 0.3, 0.3), mat(0x4a453f, 0.8), x, 1.5, WZ + 0.1);}
for (const x of [-15, -9, -3, 3, 9, 15]) add(new THREE.BoxGeometry(0.8, 18, 0.8), mat(0x2e2b28, 0.8), x, 9, WZ + 0.3);
// Seitliche Säulenreihen der Halle
for (const z of [-9, -5, -1, 3]) for (const x of [-7.5, 7.5]) {add(new THREE.CylinderGeometry(0.22, 0.26, 11, 16), steel0(), x, 5.5, z); add(new THREE.BoxGeometry(0.7, 0.3, 0.7), steel0(), x, 0.15, z);}
// Stahlträger unter dem Dach
for (const z of [-9, -5, -1, 3]) {add(new THREE.BoxGeometry(16, 0.25, 0.18), steel, 0, 11.4, z); for (let x = -7.5; x <= 7.5; x += 0.75) {const d = add(new THREE.BoxGeometry(0.05, 0.9, 0.05), steel, x, 11.0, z); d.rotation.z = (Math.round(x / 0.75) % 2 ? 1 : -1) * 0.55;} add(new THREE.BoxGeometry(16, 0.12, 0.12), steel, 0, 10.6, z);}
// Hängelampen mit warmem Licht
for (const [x, z] of [[-4.8, 2.5], [4.8, 2.5], [-4.2, -4], [4.2, -4], [-5.2, -9], [5.2, -9]]) {add(new THREE.CylinderGeometry(0.01, 0.01, 4, 6), steel, x, 8.6, z);
  add(new THREE.SphereGeometry(0.3, 20, 14), new THREE.MeshStandardMaterial({color: 0xfff0d0, emissive: 0xffd9a0, emissiveIntensity: 2.2}), x, 6.6, z);
  const pl = new THREE.PointLight(0xffd29a, 7, 10, 1.6); pl.position.set(x, 6.2, z); scene.add(pl); const s = glowSprite('255,214,150', 1.7, 0.5); s.position.set(x, 6.6, z); scene.add(s);}
// ---------------------------------------------------------------- Anzeigetafel
const ROWS = [['KNESSET', '10.12.2026', null], ['JA', '58', 0x5fb3b3], ['NEIN', '50', 0x8c93a6], ['ENTHALTUNG', '11', 0xd9bf8e], ['KOALITION', '54', 0x7e9ce0], ['MEHRHEIT AB', '61', RED]];
const NC = 20, CW = 0.16, CH = 0.24, GX = 0.018, GY = 0.07, BW = NC * (CW + GX) + 0.5, BH = ROWS.length * (CH + GY) + 0.7, BY = 4.6, BZ = 0;
const chars = {}, charMat = (ch, red) => chars[ch + red] ??= new THREE.MeshStandardMaterial({roughness: 0.6, envMapIntensity: 0.3,
  map: canvasTex(128, 192, (g, w, h) => {g.fillStyle = red ? '#E01E2B' : '#17181c'; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,.07)'); gr.addColorStop(0.5, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(0,0,0,.18)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (ch !== ' ') T(g, ch, w / 2, h / 2 + 6, '700 132px "Inter Tight"', red ? '#ffffff' : '#f1ede4'); g.fillStyle = 'rgba(0,0,0,.85)'; g.fillRect(0, h / 2 - 2, w, 4);})});
const board = new THREE.Group(); board.position.set(0, BY, BZ); scene.add(board);
add(rbox(BW, BH, 0.3, 0.05), mat(0x1f232b, 0.5, 0.3), 0, 0, -0.16, board);
add(rbox(BW - 0.12, BH - 0.12, 0.04, 0.03), mat(0x0f1115, 0.7), 0, 0, 0.0, board);
// Kopfleiste
const hdr = canvasTex(2048, 128, (g, w, h) => {g.fillStyle = '#1f232b'; g.fillRect(0, 0, w, h); T(g, 'VERTRAUENSABSTIMMUNG', 40, h / 2, '600 68px Poppins', '#e9e4da', 'left'); T(g, 'ERGEBNIS', w - 40, h / 2, '600 68px Poppins', '#9aa3b5', 'right');});
add(new THREE.PlaneGeometry(BW - 0.3, (BW - 0.3) / 16), new THREE.MeshStandardMaterial({map: hdr, roughness: 0.6}), 0, BH / 2 - 0.2, 0.03, board).castShadow = false;
const flapGeo = rbox(CW, CH, 0.02, 0.012), plane = new THREE.PlaneGeometry(CW - 0.008, CH - 0.008), dark = mat(0x101114, 0.5);
const pin = new THREE.CylinderGeometry(0.009, 0.009, 0.03, 8); pin.rotateZ(PI / 2);
ROWS.forEach(([lab, val, col], r) => {const y = BH / 2 - 0.55 - r * (CH + GY) - CH / 2, txt = (lab + ' '.repeat(NC)).slice(0, NC - val.length - 1) + ' ' + val;
  for (let c = 0; c < NC; c++) {const x = -BW / 2 + 0.25 + CW / 2 + c * (CW + GX), red = col === RED && c >= NC - val.length;
    add(flapGeo, dark, x, y, 0.03, board); const p = new THREE.Mesh(plane, charMat(txt[c], red)); p.position.set(x, y, 0.0415); board.add(p);
    add(pin, mat(0x3a3d44, 0.4, 0.7), x - CW / 2 - 0.004, y, 0.03, board); add(pin, mat(0x3a3d44, 0.4, 0.7), x + CW / 2 + 0.004, y, 0.03, board);}
  // Farblämpchen der Zeile links neben der Tafel
  if (col && col !== RED) add(new THREE.CylinderGeometry(0.05, 0.05, 0.03, 20).rotateX(PI / 2), new THREE.MeshStandardMaterial({color: col, emissive: col, emissiveIntensity: 0.9}), -BW / 2 + 0.12, y, 0.04, board);});
// Aufhängung
for (const x of [-BW / 2 + 0.5, BW / 2 - 0.5]) add(new THREE.CylinderGeometry(0.03, 0.03, 4.4, 8), steel, x, BH / 2 + 2.2, -0.1, board);
// Licht auf die Tafel
const spot = new THREE.SpotLight(0xfff1dc, 28, 16, 0.4, 0.6, 1.4); spot.position.set(0, 2.2, 6.5); spot.target = board; scene.add(spot);
// ---------------------------------------------------------------- Reisende im Hintergrund
const coats = [0x4b5a6e, 0x7a5a48, 0x5c6b52, 0x8a7c6a, 0x3f4450, 0x9a6a5c, 0x5a5e6a, 0x6e5a72];
const person = (x, z, ry, c, h = 1.0) => {const G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = ry; G.scale.setScalar(h); scene.add(G);
  add(new THREE.CylinderGeometry(0.16, 0.2, 0.95, 14), mat(c, 0.8), 0, 0.95, 0, G); add(new THREE.CylinderGeometry(0.06, 0.06, 0.5, 8), mat(0x26272b, 0.8), -0.08, 0.25, 0, G); add(new THREE.CylinderGeometry(0.06, 0.06, 0.5, 8), mat(0x26272b, 0.8), 0.08, 0.25, 0, G);
  add(new THREE.SphereGeometry(0.13, 16, 12), mat(0xd9c2a8, 0.7), 0, 1.58, 0, G); add(new THREE.SphereGeometry(0.135, 16, 12, 0, PI * 2, 0, PI / 2.2), mat(0x2c2622, 0.9), 0, 1.6, 0, G);
  if (R() > 0.5) add(rbox(0.32, 0.4, 0.16, 0.04), mat(0x2b2a2e, 0.7), 0.24, 0.6, 0, G);};
[[-4.4, -6.2, 0.2], [-2.3, -8.6, -0.3], [3.1, -7.0, 0.4], [4.8, -9.6, 0.1], [1.2, -10.4, -0.2], [-5.6, -10.2, 0.3], [-0.6, -11.6, 0.2]].forEach(([x, z, r], i) => person(x, z, PI + r, coats[i % coats.length], 0.9 + R() * 0.15));
// Bänke
for (const [x, z] of [[-5.2, -2.8], [5.2, -1.2]]) {add(rbox(1.6, 0.08, 0.45, 0.02), mat(0x6b4a33, 0.6), x, 0.45, z); add(new THREE.BoxGeometry(0.06, 0.45, 0.4), steel, x - 0.7, 0.22, z); add(new THREE.BoxGeometry(0.06, 0.45, 0.4), steel, x + 0.7, 0.22, z);}

cam.fov = 40; cam.far = 120; cam.updateProjectionMatrix();
fitCam(cam, boxPts(-BW / 2, BW / 2, BY - BH / 2, BY + BH / 2, 0, 0.1), 0, -9, {x0: 80, x1: 1000, y0: 330, y1: 930});
await overlay('', '12,14,20', {layout: 'lay-bottom', kick: 'ISRAEL · KNESSET'});
renderer.render(scene, cam); window.ready = true;
