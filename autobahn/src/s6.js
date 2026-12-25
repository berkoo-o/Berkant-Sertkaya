// Stiltest 6 (Autobahn, 12.12.2026): Straßenatlas mit Spiralbindung auf dem Holzschreibtisch, streng von oben, harte Sonne.
// Die A7 ist mit rotem Textmarker nachgezogen, eine Lupe vergrößert das A7-Schild bei Würzburg, daneben Kaffeetasse, Autoschlüssel, Textmarker und ein Klebezettel.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, ll, loadGermany, ROUTES, smoothLine} from './common.js';
import {drawAtlas} from './atlas.js';
import {setRelief} from './map.js';
await fontsReady(); setRelief(1.6);
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.92, sky: 0xfff6ea, ground: 0x5a3c28, hemi: 0.62, key: 3.4, keyCol: 0xfff0dc, shadowR: 1.2, env: 0.3});
key.position.set(-5, 7.5, -4.5); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 5, bottom: -5, near: 0.5, far: 30});
document.body.style.background = '#5b3b26';
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};

// ---------- Schreibtisch aus Nussbaum ----------
const wood = canvasTex(1024, 2048, (g, w, h) => {g.fillStyle = '#6b4329'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 520; i++) {const x = R() * w, a = 0.03 + R() * 0.1, d = R() < 0.5; g.strokeStyle = d ? `rgba(40,22,10,${a})` : `rgba(160,110,70,${a * 0.8})`; g.lineWidth = 1 + R() * 4; g.beginPath(); g.moveTo(x, 0);
    for (let y = 0; y <= h; y += 40) g.lineTo(x + Math.sin(y * 0.004 + i) * 14 + Math.sin(y * 0.021 + i * 3) * 3, y); g.stroke();}
  for (let i = 0; i < 7; i++) {const x = R() * w, y = R() * h; g.strokeStyle = 'rgba(40,22,10,.18)'; for (let r = 6; r < 60; r += 7) {g.lineWidth = 1.5; g.beginPath(); g.ellipse(x, y, r * 0.5, r * 2.2, 0, 0, 7); g.stroke();}}
  for (let k = 1; k < 3; k++) {g.fillStyle = 'rgba(25,12,5,.55)'; g.fillRect(k * w / 3 - 2, 0, 3, h);}});
add(new THREE.PlaneGeometry(6, 10).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: wood, roughness: 0.55}), 0, 0, 0).castShadow = false;

// ---------- Atlas: zwei Seiten mit Spiralbindung, Deutschlandkarte über beide Seiten ----------
const geo = await loadGermany(), OUT = geo.outline, K = 0.75, OFF = [0, -0.012];
const AW = 3.0, PD = 1.92, GAP = 0.05, ST = 0.06, PXU = 600;            // Seitenbreite, Seitentiefe, Spalt, Blockdicke, Pixel je Einheit
const sx0 = -AW / 2, sz0 = -PD - GAP / 2, SW = AW, SD = 2 * PD + GAP;  // gemeinsames Rechteck beider Seiten (Karte läuft über den Spalt)
const toPx = (x, z) => [(x - sx0) * PXU, (z - sz0) * PXU];
const W7 = [9.93, 49.79];   // Würzburg: hier liegt die Lupe
const mapCanvas = document.createElement('canvas'); mapCanvas.width = Math.round(SW * PXU); mapCanvas.height = Math.round(SD * PXU);
{const g = mapCanvas.getContext('2d'); drawAtlas(g, {outline: OUT, k: K, off: OFF, toPx, s: PXU, rect: [sx0, sx0 + SW, sz0, sz0 + SD], grid: true, extra7: [[10.12, 49.72]], hsPx: 560, lab: 1.75, shield: 1.35, small: false, below: ['Köln', 'Dresden']});
  // Textmarker über der A7 (leicht unruhig, halbtransparent)
  const p = smoothLine(ROUTES[7], K, 400); g.save(); g.globalCompositeOperation = 'multiply'; g.strokeStyle = 'rgba(232,40,60,.55)'; g.lineWidth = 0.05 * PXU; g.lineCap = 'round'; g.lineJoin = 'round';
  g.beginPath(); p.forEach(([x, z], i) => {const [a, b] = toPx(x + OFF[0] + Math.sin(i * 0.37) * 0.003, z + OFF[1]); i ? g.lineTo(a, b) : g.moveTo(a, b);}); g.stroke(); g.restore();
  // Kreis mit Filzstift um Füssen und Flensburg
  for (const [lo, la] of [[10.7, 47.57], [9.43, 54.78]]) {const [x, z] = ll(lo, la, K), [a, b] = toPx(x + OFF[0], z + OFF[1]); g.strokeStyle = 'rgba(214,28,42,.9)'; g.lineWidth = 6; g.beginPath(); g.ellipse(a, b, 44, 34, 0.3, 0.2, 6.6); g.stroke();}
  // Seitenkopf, Seitenzahlen, Legende, Maßstab
  T(g, 'Übersichtskarte · Autobahnen Deutschland', 60, 50, '600 30px Poppins', '#5a5650', 'left'); T(g, '12', SW * PXU - 60, 50, '700 32px Poppins', '#5a5650', 'right');
  T(g, '13', SW * PXU - 60, SD * PXU - 46, '700 32px Poppins', '#5a5650', 'right');
  {const lx = SW * PXU - 470, ly = SD * PXU - 330; g.fillStyle = 'rgba(251,248,238,.94)'; g.fillRect(lx, ly, 400, 230); g.strokeStyle = '#b9b2a2'; g.lineWidth = 2; g.strokeRect(lx, ly, 400, 230);
    T(g, 'Zeichenerklärung', lx + 20, ly + 32, '700 24px Poppins', '#3b3a40', 'left');
    g.lineCap = 'round'; g.strokeStyle = '#6e5228'; g.lineWidth = 14; g.beginPath(); g.moveTo(lx + 24, ly + 80); g.lineTo(lx + 90, ly + 80); g.stroke(); g.strokeStyle = '#f5a623'; g.lineWidth = 9; g.stroke();
    T(g, 'Autobahn', lx + 110, ly + 80, '500 22px Poppins', '#3b3a40', 'left');
    {const c = document.createElement('canvas'); c.width = 84; c.height = 56; (await import('./common.js')).shieldDraw(7)(c.getContext('2d'), 84, 56); g.drawImage(c, lx + 30, ly + 106, 56, 37);}
    T(g, 'Autobahnnummer', lx + 110, ly + 125, '500 22px Poppins', '#3b3a40', 'left');
    g.strokeStyle = '#7fb2d6'; g.lineWidth = 6; g.beginPath(); g.moveTo(lx + 24, ly + 170); g.lineTo(lx + 90, ly + 170); g.stroke(); T(g, 'Fluss', lx + 110, ly + 170, '500 22px Poppins', '#3b3a40', 'left');
    g.fillStyle = '#3b3a40'; g.fillRect(lx + 24, ly + 205, 160, 5); g.fillStyle = '#fbf8ee'; g.fillRect(lx + 64, ly + 206, 40, 3); g.fillRect(lx + 144, ly + 206, 40, 3); T(g, '0     50    100 km', lx + 200, ly + 208, '500 18px Poppins', '#3b3a40', 'left');}
  // Kaffeerand auf dem unteren Seitenrand
  {const a = 0.16 * PXU, b = SD * PXU - 0.2 * PXU; g.strokeStyle = 'rgba(140,90,40,.22)'; g.lineWidth = 9; g.beginPath(); g.arc(a, b, 120, 0.4, 5.7); g.stroke(); g.lineWidth = 3; g.strokeStyle = 'rgba(140,90,40,.18)'; g.beginPath(); g.arc(a + 4, b - 3, 112, 0, 6.28); g.stroke();}
  // Schatten zur Bindung hin
  const mid = (PD + GAP / 2) * PXU, gr = g.createLinearGradient(0, mid - 90, 0, mid + 90); gr.addColorStop(0, 'rgba(60,40,20,0)'); gr.addColorStop(0.42, 'rgba(60,40,20,.18)'); gr.addColorStop(0.5, 'rgba(60,40,20,.25)'); gr.addColorStop(0.58, 'rgba(60,40,20,.18)'); gr.addColorStop(1, 'rgba(60,40,20,0)');
  g.fillStyle = gr; g.fillRect(0, mid - 90, SW * PXU, 180);}
const mapT = new THREE.CanvasTexture(mapCanvas); mapT.colorSpace = THREE.SRGBColorSpace; mapT.anisotropy = 8;
// Einband (dunkelblau), Seitenblöcke mit Papierkanten, bedruckte Seiten
const cover = mat(0x1f3a6e, 0.6), edgeT = canvasTex(256, 32, (g, w, h) => {g.fillStyle = '#f3efe4'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 2) {g.fillStyle = `rgba(120,110,90,${0.1 + R() * 0.15})`; g.fillRect(0, y, w, 1);}}, {rep: [6, 1]});
const edgeM = new THREE.MeshStandardMaterial({map: edgeT, roughness: 0.9});
for (const sz of [-1, 1]) {const zc = sz * (PD / 2 + GAP / 2);
  add(rbox(AW + 0.1, 0.02, PD + 0.07, 0.008), cover, 0, 0.01, zc + sz * 0.02);
  add(new THREE.BoxGeometry(AW, ST, PD), [edgeM, edgeM, mat(0xf3efe4), mat(0xf3efe4), edgeM, edgeM], 0, 0.02 + ST / 2, zc);
  const pg = new THREE.PlaneGeometry(AW, PD); pg.rotateX(-PI / 2); const uv = pg.attributes.uv, pos = pg.attributes.position;
  for (let i = 0; i < uv.count; i++) {const x = pos.getX(i), z = pos.getZ(i) + zc; uv.setXY(i, (x - sx0) / SW, 1 - (z - sz0) / SD);}
  add(pg, new THREE.MeshStandardMaterial({map: mapT, roughness: 0.8}), 0, 0.02 + ST + 0.0015, zc);}
// Spiralbindung über den Spalt
{const ring = mat(0xc9ccd3, 0.28, 0.9); for (let x = -AW / 2 + 0.1; x <= AW / 2 - 0.08; x += 0.115) {const t = add(new THREE.TorusGeometry(0.05, 0.0075, 8, 24), ring, x, 0.07, 0); t.rotation.y = PI / 2;}}

// ---------- Lupe über der A7 bei Würzburg: eigenes, schärferes Bild des Ausschnitts ----------
{const M = 2.3, LR = 0.42, [wx, wz] = ll(W7[0] + 0.55, W7[1] + 0.02, K), cx = wx + OFF[0], cz = wz + OFF[1], LP = 1100, half = LR / M;
  const lc = document.createElement('canvas'); lc.width = lc.height = LP; const lg = lc.getContext('2d'), sc = LP / (2 * half);
  drawAtlas(lg, {outline: OUT, k: K, off: OFF, toPx: (x, z) => [(x - (cx - half)) * sc, (z - (cz - half)) * sc], s: sc, rect: [cx - half, cx + half, cz - half, cz + half], extra7: [[10.12, 49.72]], hsPx: 300, lab: 1.75, shield: 1.35, small: false, below: ['Köln', 'Dresden']});
  {const p = smoothLine(ROUTES[7], K, 400); lg.save(); lg.globalCompositeOperation = 'multiply'; lg.strokeStyle = 'rgba(232,40,60,.55)'; lg.lineWidth = 0.05 * sc; lg.lineCap = 'round'; lg.lineJoin = 'round';
    lg.beginPath(); p.forEach(([x, z], i) => {const a = (x + OFF[0] + Math.sin(i * 0.37) * 0.003 - (cx - half)) * sc, b = (z + OFF[1] - (cz - half)) * sc; i ? lg.lineTo(a, b) : lg.moveTo(a, b);}); lg.stroke(); lg.restore();}
  // Glas: leichte Randabschattung und ein heller Lichtreflex
  const vg = lg.createRadialGradient(LP / 2, LP / 2, LP * 0.32, LP / 2, LP / 2, LP / 2); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(30,40,60,.32)'); lg.fillStyle = vg; lg.fillRect(0, 0, LP, LP);
  lg.save(); lg.globalCompositeOperation = 'screen'; const hg = lg.createRadialGradient(LP * 0.32, LP * 0.28, 10, LP * 0.32, LP * 0.28, LP * 0.3); hg.addColorStop(0, 'rgba(255,255,255,.55)'); hg.addColorStop(1, 'rgba(255,255,255,0)'); lg.fillStyle = hg; lg.fillRect(0, 0, LP, LP); lg.restore();
  const lt = new THREE.CanvasTexture(lc); lt.colorSpace = THREE.SRGBColorSpace; lt.anisotropy = 8;
  const L = new THREE.Group(); L.position.set(cx, 0.42, cz); scene.add(L);
  const disc = add(new THREE.CircleGeometry(LR, 64).rotateX(-PI / 2), new THREE.MeshBasicMaterial({map: lt, toneMapped: false}), 0, 0, 0, L); disc.castShadow = false; disc.material.color.setScalar(0.93);
  add(new THREE.TorusGeometry(LR + 0.012, 0.03, 14, 72).rotateX(PI / 2), mat(0x1d1d22, 0.35, 0.3), 0, 0, 0, L);
  const H = new THREE.Group(); H.position.set(LR + 0.03, -0.02, 0); H.rotation.y = -0.62; L.add(H);
  add(new THREE.CylinderGeometry(0.035, 0.035, 0.14, 16).rotateZ(PI / 2), mat(0xb08d4a, 0.3, 0.8), 0.07, 0, 0, H);
  add(new THREE.CapsuleGeometry(0.05, 0.62, 6, 18).rotateZ(PI / 2), mat(0x2a1d16, 0.45), 0.5, -0.01, 0, H);
  // Halterung der Lupe: kleiner Fuß, damit sie sichtbar über der Karte schwebt (Schatten zeigt die Höhe)
}

// ---------- Beiwerk: Kaffeetasse, Autoschlüssel, Textmarker mit Kappe, Klebezettel ----------
{const C = new THREE.Group(); C.position.set(1.8, 0, -0.95); C.scale.setScalar(0.9); scene.add(C); const cer = mat(0xf6f4ef, 0.3);
  add(new THREE.CylinderGeometry(0.27, 0.23, 0.42, 48, 1, true), cer, 0, 0.21, 0, C).material.side = THREE.DoubleSide;
  add(new THREE.CylinderGeometry(0.23, 0.23, 0.02, 48), cer, 0, 0.01, 0, C);
  const coffee = canvasTex(256, 256, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, w / 2); gr.addColorStop(0, '#3a2416'); gr.addColorStop(0.75, '#4a2e1b'); gr.addColorStop(0.9, '#b98a5a'); gr.addColorStop(1, '#c79b6b'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  add(new THREE.CircleGeometry(0.255, 48).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: coffee, roughness: 0.15}), 0, 0.36, 0, C);
  add(new THREE.TorusGeometry(0.27, 0.012, 8, 48).rotateX(PI / 2), cer, 0, 0.42, 0, C);
  const hd = add(new THREE.TorusGeometry(0.09, 0.025, 10, 24, PI * 1.2), cer, -0.27, 0.22, 0.0, C); hd.rotation.set(0, PI, PI / 2 + 0.6 * 0);}
{const Kk = new THREE.Group(); Kk.position.set(1.8, 0, 0.75); Kk.rotation.y = -0.5; scene.add(Kk);
  add(rbox(0.2, 0.06, 0.34, 0.05), mat(0x1c1d22, 0.45), 0, 0.03, 0, Kk);
  for (const [z, c] of [[-0.06, 0x2a2b31], [0.05, 0x2a2b31]]) add(new THREE.CylinderGeometry(0.035, 0.035, 0.01, 20), mat(c, 0.6), 0, 0.064, z, Kk);
  add(rbox(0.05, 0.02, 0.3, 0.01), mat(0xc9ccd3, 0.25, 0.9), 0, 0.02, -0.32, Kk);
  add(new THREE.TorusGeometry(0.09, 0.011, 8, 32).rotateX(PI / 2), mat(0xc9ccd3, 0.25, 0.9), 0, 0.012, 0.25, Kk);}
{const Hm = new THREE.Group(); Hm.position.set(-1.82, 0.07, -0.35); Hm.rotation.y = PI / 2 + 0.08; scene.add(Hm);
  add(new THREE.CylinderGeometry(0.07, 0.07, 0.8, 24).rotateZ(PI / 2), mat(RED, 0.4), 0, 0, 0, Hm);
  add(new THREE.CylinderGeometry(0.06, 0.07, 0.12, 24).rotateZ(PI / 2), mat(0xf2f0ea, 0.5), 0.46, 0, 0, Hm);
  add(new THREE.BoxGeometry(0.08, 0.05, 0.07), mat(0xe8505e, 0.6), 0.55, 0, 0, Hm);
  const cap = add(new THREE.CylinderGeometry(0.075, 0.075, 0.28, 24).rotateZ(PI / 2), mat(RED, 0.4), 0.15, 0, 0.55); cap.rotation.y = 0.5; cap.position.set(-1.86, 0.075, 0.62);}
{const t = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#ffe57a'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(0,0,0,.05)'; g.fillRect(0, 0, w, 70);
    T(g, 'Flensburg', 40, 160, '600 64px Poppins', '#1d2f6b', 'left'); T(g, '→ Füssen', 40, 250, '600 64px Poppins', '#1d2f6b', 'left'); T(g, '962 km!', 40, 380, '700 92px Poppins', '#d61c2a', 'left');});
  const n = add(new THREE.BoxGeometry(0.44, 0.004, 0.44), [mat(0xffe57a), mat(0xffe57a), new THREE.MeshStandardMaterial({map: t, roughness: 0.8}), mat(0xffe57a), mat(0xffe57a), mat(0xffe57a)], -1.2, 0.02 + ST + 0.004, -1.58); n.rotation.y = 0.12;}

// ---------- Kamera: streng von oben, Norden oben ----------
cam.fov = 18; cam.near = 1; cam.far = 60; cam.updateProjectionMatrix(); cam.up.set(0, 0, -1); cam.position.set(0, 24, 0.0); cam.lookAt(0, 0, 0.0); cam.updateMatrixWorld();
await overlay('dark', '40,25,15');
renderer.render(scene, cam); window.ready = true;
