// Stil 2 „Knolling“: der Einkauf ordentlich von oben auf gelbem Papier, harte Sonnenschatten. Roter Faden: rote gestrichelte Umrisse dessen, was nicht mehr drin ist.
import {THREE, W, H, RED, REDS, PI, R, rbox, canvasTex, T, overlay, done, product, lay} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const q = new URLSearchParams(location.search);
await overlay('light', '242,204,91');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.3;
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, map: o.map || null, roughness: o.rough ?? 0.6, metalness: o.metal ?? 0, transparent: !!o.transparent, opacity: o.opacity ?? 1});
scene.add(new THREE.HemisphereLight(0xffffff, 0xf2cc5b, 1.3));
const sun = new THREE.DirectionalLight(0xfff4e0, 3.0); sun.position.set(-1.6, 3.2, -1.2); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 1.5; sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.006;
Object.assign(sun.shadow.camera, {left: -0.8, right: 0.8, top: 0.8, bottom: -0.8, near: 1, far: 7}); scene.add(sun);
// Papier
const paper = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#f2cc5b'; g.fillRect(0, 0, w, h); for (let i = 0; i < 26000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(120,80,0,0.05)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}}, {rep: [3, 3]});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), M(0xffffff, {map: paper, rough: 0.95})); floor.rotation.x = -PI / 2; floor.receiveShadow = true; scene.add(floor);

const place = (k, x, z, ry = 0) => {const P = lay(product(k, M)); P.position.set(x, 0, z); P.rotation.y = ry; scene.add(P); return P;};
// gestrichelter roter Umriss
function ghost(w, d, x, z, tri = false, ry = 0) {
  const pad = 0.014, pw = w + pad * 2, pd = d + pad * 2, S = 1400;
  const t = canvasTex(Math.round(S * pw), Math.round(S * pd), (g, cw, ch) => {g.strokeStyle = REDS; g.lineWidth = 7; g.setLineDash([22, 14]); g.lineCap = 'round'; g.lineJoin = 'round';
    const p = 8; g.beginPath(); if (tri) {g.moveTo(p, ch / 2); g.lineTo(cw - p, p); g.lineTo(cw - p, ch - p); g.closePath();} else g.roundRect(p, p, cw - p * 2, ch - p * 2, 16); g.stroke();});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(pw, pd), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.9})); m.rotation.x = -PI / 2; m.rotation.z = ry; m.position.set(x, 0.0008, z); m.receiveShadow = true; scene.add(m);
}
// Reihe 1: Kartons und Flasche
place('milch', -0.36, -0.2); place('saft', -0.2, -0.2); place('nudeln', -0.045, -0.205); ghost(0.085, 0.16, 0.115, -0.2); place('oel', 0.29, -0.19);
// Reihe 2
place('brot', -0.27, 0.075); place('eier', 0.07, 0.075); place('butter', 0.33, 0.075, PI / 2);
// Reihe 3: Äpfel, Käse fehlt, Kassenbon
place('apfel', -0.29, 0.27);
ghost(0.16, 0.106, -0.04, 0.27, true);
const bon = canvasTex(320, 800, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); T(g, 'EINKAUF', w / 2, 60, '800 44px "Inter Tight"', '#333');
  const rows = [['Milch', ''], ['Saft', ''], ['Spaghetti', ''], ['Rapsöl', ''], ['Brot', ''], ['Eier', ''], ['Butter', ''], ['Äpfel', '']];
  g.fillStyle = '#555'; rows.forEach(([a], i) => {T(g, a, 30, 140 + i * 56, '500 30px Poppins', '#444', 'left'); g.fillStyle = '#bbb'; g.fillRect(170, 140 + i * 56, 110, 3);});
  g.fillStyle = '#333'; g.fillRect(24, 600, w - 48, 4); T(g, 'SUMME', 28, 660, '800 32px "Inter Tight"', '#222', 'left'); T(g, '100,00 €', w - 24, 660, '800 32px "Inter Tight"', '#222', 'right');
  g.fillStyle = '#fbfaf6'; for (let x = 0; x < w; x += 20) {g.beginPath(); g.moveTo(x, h); g.lineTo(x + 10, h - 12); g.lineTo(x + 20, h); g.fill();}});
const bm = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.0012, 0.21), [M(0xfbfaf6), M(0xfbfaf6), M(0xffffff, {map: bon, rough: 0.9}), M(0xfbfaf6), M(0xfbfaf6), M(0xfbfaf6)]);
bm.position.set(0.2, 0.0006, 0.28); bm.rotation.y = 0; bm.castShadow = bm.receiveShadow = true; scene.add(bm);
const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 22), W / H, 0.5, 20); cam.up.set(0, 0, -1);
cam.position.set(0, +(q.get('h') || 4.0), +(q.get('oz') || 0.035)); cam.lookAt(0, 0, +(q.get('oz') || 0.035));
renderer.render(scene, cam); done();
