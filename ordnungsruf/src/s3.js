// Stil 3: Stillleben als Makroaufnahme. Auf einem dunklen Nussbaumtisch liegt ein Blatt aus dem Plenarprotokoll (Text nur angedeutet,
// lesbar sind die typischen Klammervermerke). Ein Holzstempel ist gerade abgehoben, sein Abdruck „ORDNUNGSGELD 2.000 €“ ist das Rot (roter Faden).
// Dazu ein Füller und ein Stapel Drucksachen (Glocke und Stempelkissen sind ausgeblendet, damit nichts angeschnitten ist). Warmes Licht einer Schreibtischlampe, geringe Schärfentiefe.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, fitCam} from './common.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, env: 0.25, key: 5.5, hemi: 0.12, sky: 0xffe9cf, ground: 0x2a1a10, shadowR: 6, keyCol: 0xffd7a6});
key.position.set(-1.6, 3.2, -0.6); key.target.position.set(0.15, 0, 0.15); Object.assign(key.shadow.camera, {left: -1.6, right: 1.6, top: 1.6, bottom: -1.6, near: 0.5, far: 8}); key.shadow.bias = -0.0002;
scene.background = new THREE.Color(0x120c08);
const mat = (c, r = 0.6, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};

// ---------- Tisch aus Nussbaum ----------
const walnut = canvasTex(2048, 2048, (g, w, h) => {g.fillStyle = '#4a2f1d'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 520; i++) {const y = R() * h, a = 0.05 + R() * 0.12; g.strokeStyle = R() < 0.5 ? `rgba(28,16,9,${a})` : `rgba(120,78,46,${a})`; g.lineWidth = 1 + R() * 5; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 48) g.lineTo(x, y + Math.sin(x * 0.004 + i * 0.7) * 18 + Math.sin(x * 0.02 + i) * 3); g.stroke();}}, {rep: [1.2, 1.2]});
const desk = add(new THREE.PlaneGeometry(8, 8), mat(0xffffff, 0.42, {map: walnut, envMapIntensity: 0.6}), 0, 0, 0); desk.rotation.x = -PI / 2;

// ---------- Protokollblatt ----------
const PW = 1.0, PH = 1.414;
const proto = canvasTex(1400, 1980, (g, w, h) => {g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) {g.fillStyle = `rgba(120,100,70,${R() * 0.05})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}
  const ink = '#26272c', grey = 'rgba(38,39,44,0.5)', L = 110, Rr = w - 110;
  T(g, 'Deutscher Bundestag', L, 120, '600 40px "Inter Tight"', ink, 'left'); T(g, 'Stenografischer Bericht', Rr, 120, '400 34px Poppins', ink, 'right');
  g.fillStyle = ink; g.fillRect(L, 150, Rr - L, 3);
  // Zeilen als angedeuteter Text, dazwischen lesbare Vermerke
  const lines = [['t', 0.92], ['t', 0.97], ['t', 0.6], ['n', '(Zuruf)'], ['t', 0.95], ['t', 0.88], ['n', '(Unruhe)'], ['t', 0.93], ['t', 0.4], ['p', 'Präsidium:'], ['s', 'Ich erteile Ihnen einen Ordnungsruf.'],
    ['n', '(Glocke)'], ['t', 0.96], ['t', 0.9], ['t', 0.7], ['n', '(Zuruf)'], ['t', 0.94], ['t', 0.83], ['n', '(Beifall)'], ['t', 0.97], ['t', 0.91], ['t', 0.55], ['n', '(Zuruf)'], ['t', 0.89], ['t', 0.95], ['t', 0.62]];
  let y = 230;
  for (const [k, v] of lines) {
    if (k === 't') {let x = L; while (x < L + (Rr - L) * v) {const ww = 30 + R() * 110; g.fillStyle = grey; g.fillRect(x, y - 9, Math.min(ww, L + (Rr - L) * v - x), 16); x += ww + 14;} y += 58;}
    else if (k === 'n') {T(g, v, L + 40, y, 'italic 400 40px Poppins', 'rgba(38,39,44,0.85)', 'left'); y += 64;}
    else if (k === 'p') {T(g, v, L, y, '600 40px Poppins', ink, 'left'); y += 58;}
    else {T(g, v, L, y, '400 40px Poppins', ink, 'left'); y += 64;}}
  // Stempelabdruck: rote Stempelfarbe mit Fehlstellen, leicht schräg
  g.save(); g.translate(w * 0.56, h * 0.69); g.rotate(-0.12); g.globalAlpha = 1;
  g.strokeStyle = '#c8101c'; g.lineWidth = 14; g.beginPath(); g.roundRect(-430, -150, 860, 300, 26); g.stroke(); g.lineWidth = 5; g.beginPath(); g.roundRect(-400, -122, 800, 244, 16); g.stroke();
  T(g, 'ORDNUNGSGELD', 0, -50, '800 92px "Inter Tight"', '#c8101c'); T(g, '2.000 €', 0, 60, '800 120px "Inter Tight"', '#c8101c');
  g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 2600; i++) {g.fillStyle = `rgba(0,0,0,${0.15 + R() * 0.6})`; const r = R() * 3; g.beginPath(); g.arc((R() - 0.5) * 900, (R() - 0.5) * 320, r, 0, PI * 2); g.fill();}
  g.restore();});
const paper = add(new THREE.BoxGeometry(PW, 0.002, PH), [0, 0, 0, 0, 0, 0].map((_, i) => i === 2 ? mat(0xffffff, 0.85, {map: proto}) : mat(0xf3eee5, 0.9)), 0.05, 0.004, 0.1); paper.rotation.y = 0.16;
// zwei Blätter darunter, leicht versetzt
for (const [x, z, ry] of [[0.12, 0.05, 0.24], [0.02, 0.14, 0.08]]) add(new THREE.BoxGeometry(PW, 0.002, PH), mat(0xeee8dd, 0.9), x, 0.0015, z, scene).rotation.y = ry;

// ---------- Holzstempel (gerade abgehoben) ----------
const STX = 0.36, STZ = -0.12, STY = 0.38;
const stamp = new THREE.Group(); stamp.position.set(STX, STY, STZ); stamp.rotation.set(-0.55, 0.5, 0.18); scene.add(stamp);
const beech = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#c99a63'; g.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) {g.strokeStyle = `rgba(120,78,40,${0.08 + R() * 0.12})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + 10, w * 0.6, y - 10, w, y + R() * 8); g.stroke();}});
const wood = mat(0xffffff, 0.55, {map: beech});
add(rbox(0.52, 0.07, 0.22, 0.012), wood, 0, 0.045, 0, stamp);
add(rbox(0.5, 0.018, 0.2, 0.004), mat(0x2b2b2e, 0.85), 0, 0.002, 0, stamp);
{const face = canvasTex(1024, 400, (g, w, h) => {g.fillStyle = '#7a0f16'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c4202b'; g.lineWidth = 12; g.strokeRect(30, 30, w - 60, h - 60);
   g.save(); g.scale(-1, 1); T(g, 'ORDNUNGSGELD', -w / 2, h * 0.38, '800 100px "Inter Tight"', '#d02631'); T(g, '2.000 €', -w / 2, h * 0.7, '800 120px "Inter Tight"', '#d02631'); g.restore();});
 const f = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.2), mat(0xffffff, 0.7, {map: face})); f.rotation.x = PI / 2; f.position.y = -0.0075; stamp.add(f);}
add(new THREE.CylinderGeometry(0.045, 0.06, 0.12, 32), wood, 0, 0.14, 0, stamp);
add(new THREE.SphereGeometry(0.085, 32, 24), mat(0x2d1d12, 0.35, {envMapIntensity: 0.9}), 0, 0.26, 0, stamp).scale.y = 0.85;

// ---------- Stempelkissen ----------
const pad = new THREE.Group(); pad.position.set(0.68, 0, 0.98); pad.rotation.y = -0.4; pad.visible = false; scene.add(pad);
add(rbox(0.46, 0.04, 0.3, 0.012), mat(0x1d1e22, 0.4, {metalness: 0.4}), 0, 0.02, 0, pad);
add(new THREE.BoxGeometry(0.4, 0.006, 0.24), mat(RED, 0.9), 0, 0.041, 0, pad);
const lid = add(rbox(0.46, 0.012, 0.3, 0.006), mat(0x1d1e22, 0.4, {metalness: 0.4}), 0, 0.06, -0.16, pad); lid.rotation.x = -1.2; lid.position.set(0, 0.15, -0.2);

// ---------- Messingglocke des Präsidiums ----------
const brass = mat(0xc8a04c, 0.22, {metalness: 1, envMapIntensity: 1.2});
const bell = new THREE.Group(); bell.position.set(-0.5, 0, -0.66); bell.visible = false; scene.add(bell);
{const pts = []; for (let i = 0; i <= 30; i++) {const u = i / 30; pts.push(new THREE.Vector2(0.06 + 0.16 * Math.pow(u, 2.2) + 0.012 * Math.sin(u * PI), 0.3 - u * 0.3));}
 const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), mat(0xc8a04c, 0.22, {metalness: 1, envMapIntensity: 1.2, side: THREE.DoubleSide})); b.castShadow = true; b.receiveShadow = true; bell.add(b);
 add(new THREE.TorusGeometry(0.22, 0.012, 12, 64), brass, 0, 0.01, 0, bell).rotation.x = PI / 2;
 add(new THREE.CylinderGeometry(0.025, 0.035, 0.18, 24), brass, 0, 0.38, 0, bell);
 add(new THREE.SphereGeometry(0.055, 24, 18), mat(0x2d1d12, 0.35), 0, 0.5, 0, bell);}

// ---------- Füller und Drucksachen ----------
const pen = new THREE.Group(); pen.position.set(-0.62, 0.016, 0.55); pen.rotation.y = 0.7; scene.add(pen);
add(new THREE.CylinderGeometry(0.016, 0.016, 0.42, 24), mat(0x101114, 0.25, {envMapIntensity: 1}), 0, 0, 0, pen).rotation.z = PI / 2;
add(new THREE.ConeGeometry(0.016, 0.07, 24), brass, 0.245, 0, 0, pen).rotation.z = -PI / 2;
add(new THREE.CylinderGeometry(0.018, 0.018, 0.04, 24), brass, -0.1, 0, 0, pen).rotation.z = PI / 2;
for (let i = 0; i < 7; i++) {const t = add(new THREE.BoxGeometry(0.9, 0.012, 1.27), mat(i % 3 ? 0xd9d3c7 : 0xcdd4dc, 0.9), 0.15 + (R() - 0.5) * 0.03, 0.006 + i * 0.012, -1.45 + (R() - 0.5) * 0.03); t.rotation.y = -0.1 + (R() - 0.5) * 0.06;}
{const t = canvasTex(1024, 300, (g, w, h) => {g.fillStyle = '#e8e2d6'; g.fillRect(0, 0, w, h); T(g, 'Drucksache 21/1539', 60, h / 2, '600 64px "Inter Tight"', '#3a3a40', 'left');});
 const l = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.18), mat(0xffffff, 0.9, {map: t})); l.rotation.x = -PI / 2; l.rotation.z = 0.1; l.position.set(0.1, 0.091, -1.2); scene.add(l);}

// Lampenlicht: warmer Lichtkegel von links oben, kühles Fülllicht von rechts
const spot = new THREE.SpotLight(0xffc98a, 18, 8, 0.65, 0.8, 1.6); spot.position.set(-1.2, 2.4, -0.4); spot.target.position.set(0.25, 0, 0.35); spot.castShadow = true; spot.shadow.mapSize.set(2048, 2048); scene.add(spot, spot.target);
const fill = new THREE.DirectionalLight(0x9fb6d6, 0.35); fill.position.set(3, 2, 2); scene.add(fill);

// ---------- Kamera: tief und nah über dem Blatt ----------
cam.fov = 30; cam.updateProjectionMatrix();
fitCam(cam, [V3(-0.42, 0, 0.82), V3(0.72, 0, 0.82), V3(-0.48, 0.0, -0.42), V3(0.62, 0.0, -0.42), V3(STX, 0.62, STZ)], 10, 46, {x0: 40, x1: 1040, y0: 520, y1: 1400});
await overlay('', '18,12,8', {layout: 'lay-center'});
document.getElementById('src').textContent = 'Deutscher Bundestag, Drucksache 21/1539 · Modell vereinfacht';
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1080, 1920, {samples: 4, type: THREE.HalfFloatType}));
comp.addPass(new RenderPass(scene, cam));
const fd = V3(0.2, 0.0, 0.35).applyMatrix4(cam.matrixWorldInverse).z * -1; comp.addPass(new BokehPass(scene, cam, {focus: fd, aperture: 0.006, maxblur: 0.012}));
comp.addPass(new OutputPass()); comp.render(); window.ready = true;
window.PROJ = (x, y, z) => {const q = V3(x, y, z).project(cam); return [(q.x + 1) / 2 * 1080, (1 - q.y) / 2 * 1920];};
