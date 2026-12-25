// Stil 2 „Knolling“: alle Sportsachen ordentlich von oben auf türkisem Papier, harte Sonnenschatten.
// Roter Faden: die Stempelkarte mit 24 Feldern, nur eines ist gestempelt, die übrigen 23 sind rote gestrichelte Kreise. Daneben der Kassenbon über 1.080 €.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {overlay} from './ov.js';
const W = 1080, H = 1920, PI = Math.PI, REDS = '#E01E2B';
const q = new URLSearchParams(location.search);
const BG = '86,196,178';
document.body.style.background = `rgb(${BG})`;
await overlay('light', BG);
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const rbox = (w, h, d, r = 0.01, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
function canvasTex(w, h, draw, o = {}) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (o.rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.rep);} return t;}
const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const fitF = (g, s, maxW, weight, start, fam = '"Inter Tight"') => {let fs = start; do {g.font = `${weight} ${fs}px ${fam}`; fs -= 2;} while (g.measureText(s).width > maxW && fs > 6); return g.font;};

const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.3;
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, map: o.map || null, roughness: o.rough ?? 0.6, metalness: o.metal ?? 0, transparent: !!o.transparent, opacity: o.opacity ?? 1});
scene.add(new THREE.HemisphereLight(0xffffff, 0x56c4b2, 1.3));
const sun = new THREE.DirectionalLight(0xfff4e0, 3.0); sun.position.set(-1.6, 3.2, -1.2); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 1.5; sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.006;
Object.assign(sun.shadow.camera, {left: -0.8, right: 0.8, top: 0.8, bottom: -0.8, near: 1, far: 7}); scene.add(sun);
const paper = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = `rgb(${BG})`; g.fillRect(0, 0, w, h); for (let i = 0; i < 26000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,60,50,0.05)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}}, {rep: [3, 3]});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), M(0xffffff, {map: paper, rough: 0.95})); floor.rotation.x = -PI / 2; floor.receiveShadow = true; scene.add(floor);
const G0 = (x, z, ry = 0) => {const G = new THREE.Group(); G.position.set(x, 0, z); G.rotation.y = ry; scene.add(G); return G;};
const mesh = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
// flache Form (in der Draufsicht) hochziehen: Shape-Koordinaten x nach rechts, y nach oben im Bild
const slab = (shape, h, m, bev = 0.006) => {const g = new THREE.ExtrudeGeometry(shape, {depth: h - bev * 2, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 3, curveSegments: 24}); g.rotateX(-PI / 2); g.translate(0, bev, 0); return new THREE.Mesh(g, m);};
const topBox = (w, h, d, side, map) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [M(side), M(side), M(0xffffff, {map, rough: 0.9}), M(side), M(side), M(side)]);

// ------------------------------------------------------------------ Turnschuhe (Paar, Spitzen nach oben)
function shoe(x, z, mirror, col) {
  const G = G0(x, z); const s = mirror ? -1 : 1, L = 0.27;
  const sh = new THREE.Shape(); const P = (u, v) => [s * u, v];
  sh.moveTo(...P(0.0, -L / 2)); sh.bezierCurveTo(...P(0.05, -L / 2), ...P(0.05, -L * 0.3), ...P(0.045, -L * 0.1));
  sh.bezierCurveTo(...P(0.04, L * 0.1), ...P(0.058, L * 0.25), ...P(0.05, L * 0.38)); sh.bezierCurveTo(...P(0.04, L / 2 + 0.01), ...P(-0.03, L / 2 + 0.01), ...P(-0.04, L * 0.36));
  sh.bezierCurveTo(...P(-0.05, L * 0.2), ...P(-0.038, -L * 0.05), ...P(-0.04, -L * 0.25)); sh.bezierCurveTo(...P(-0.045, -L / 2), ...P(-0.01, -L / 2), ...P(0.0, -L / 2));
  const sole = slab(sh, 0.026, M(0xf7f5f0, {rough: 0.7})); sole.castShadow = sole.receiveShadow = true; G.add(sole);
  const up = slab(sh, 0.05, M(col, {rough: 0.75}), 0.014); up.scale.set(0.82, 1, 0.9); up.position.y = 0.022; up.castShadow = up.receiveShadow = true; G.add(up);
  // Einstieg (dunkel) und Schnürsenkel
  const op = mesh(G, new THREE.CircleGeometry(0.032, 28), M(0x2b2b33, {rough: 0.9}), s * 0.0, 0.0735, -0.075 * -1); op.rotation.x = -PI / 2; op.scale.set(1, 1.5, 1); op.position.z = L * 0.27;
  for (let i = 0; i < 5; i++) mesh(G, rbox(0.052, 0.005, 0.008, 0.003), M(0xffffff, {rough: 0.6}), s * 0.004, 0.074, L * 0.12 - i * 0.026);
  return G;}
shoe(-0.385, -0.255, false, 0xf2a07a); shoe(-0.265, -0.255, true, 0xf2a07a);

// ------------------------------------------------------------------ Trinkflasche (liegend)
{const G = G0(0.17, -0.33, 0); const pts = [[0, 0], [0.034, 0], [0.036, 0.008], [0.036, 0.17], [0.03, 0.19], [0.02, 0.2], [0.02, 0.215], [0, 0.215]].map(p => new THREE.Vector2(p[0], p[1]));
  const B = new THREE.Group(); B.rotation.z = -PI / 2; B.position.set(-0.11, 0.036, 0); G.add(B);
  mesh(B, new THREE.LatheGeometry(pts, 40), M(0x9fd8f0, {rough: 0.25}));
  mesh(B, new THREE.CylinderGeometry(0.023, 0.023, 0.034, 28), M(0x3e3f5a, {rough: 0.5}), 0, 0.23, 0);
  mesh(B, new THREE.CylinderGeometry(0.0368, 0.0368, 0.06, 40, 1, true), M(0xffffff, {rough: 0.7}), 0, 0.09, 0);}
// ------------------------------------------------------------------ Kopfhörer
{const G = G0(-0.33, 0.03, 0.0);
  const band = mesh(G, new THREE.TorusGeometry(0.062, 0.009, 10, 40, PI), M(0x3e3f5a, {rough: 0.5}), 0, 0.01, 0.012); band.rotation.x = -PI / 2;
  for (const sx of [-1, 1]) {mesh(G, new THREE.CylinderGeometry(0.03, 0.03, 0.03, 32), M(0x3e3f5a, {rough: 0.5}), sx * 0.062, 0.015, 0.02); mesh(G, new THREE.CylinderGeometry(0.022, 0.022, 0.032, 32), M(0x9aa3b8, {rough: 0.8}), sx * 0.062, 0.016, 0.02);}}

// ------------------------------------------------------------------ Stempelkarte (Held, roter Faden)
const cardW = 0.36, cardD = 0.24;
const stampT = canvasTex(1440, 960, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, w, h);
  T(g, 'MEINE BESUCHE', 70, 90, '800 70px "Inter Tight"', '#2b2b38', 'left'); T(g, '24 Monate Vertrag', w - 70, 92, '500 44px Poppins', '#6a6a7a', 'right');
  g.fillStyle = '#2b2b38'; g.fillRect(70, 150, w - 140, 5);
  const cols = 8, rows = 3, cx0 = 70 + 75, dx = (w - 140 - 150) / (cols - 1), cy0 = 300, dy = 230;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {const x = cx0 + c * dx, y = cy0 + r * dy, i = r * cols + c;
    if (i === 0) {g.fillStyle = '#2f5fd0'; g.beginPath(); g.arc(x, y, 68, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 14; g.lineCap = 'round'; g.lineJoin = 'round';
      g.beginPath(); g.moveTo(x - 32, y + 2); g.lineTo(x - 8, y + 26); g.lineTo(x + 34, y - 24); g.stroke(); T(g, 'JAN', x, y + 100, '600 30px Poppins', '#2f5fd0');}
    else {g.strokeStyle = REDS; g.lineWidth = 8; g.setLineDash([18, 13]); g.lineCap = 'round'; g.beginPath(); g.arc(x, y, 64, 0, 7); g.stroke(); g.setLineDash([]);}}});
{const G = G0(0.03, 0.0, 0); const m = topBox(cardW, 0.0025, cardD, 0xfbf8f1, stampT); m.position.y = 0.00125; m.castShadow = m.receiveShadow = true; G.add(m);}

// ------------------------------------------------------------------ Handtuch (gefaltet) und Kurzhantel
{const t = canvasTex(512, 384, (g, w, h) => {g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, w, h); g.fillStyle = '#5b8ef0'; g.fillRect(0, h * 0.7, w, 26); g.fillRect(0, h * 0.7 + 40, w, 10);
    for (let i = 0; i < 9000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.25)' : 'rgba(0,0,0,0.05)'; g.fillRect(R() * w, R() * h, 2, 2);}});
  const G = G0(0.345, -0.03, 0); const m = new THREE.Mesh(rbox(0.16, 0.04, 0.2, 0.014), M(0xffffff, {map: t, rough: 0.95})); m.position.y = 0.02; m.castShadow = m.receiveShadow = true; G.add(m);}
{const G = G0(-0.33, 0.255, 0); const neo = M(0xb59ae8, {rough: 0.8});
  const h = mesh(G, new THREE.CylinderGeometry(0.014, 0.014, 0.12, 20), M(0x8a8ea8, {rough: 0.4, metal: 0.4}), 0, 0.036, 0); h.rotation.z = PI / 2;
  for (const sx of [-1, 1]) {const b = mesh(G, new THREE.CylinderGeometry(0.036, 0.036, 0.06, 6), neo, sx * 0.09, 0.036, 0); b.rotation.z = PI / 2;}}
// ------------------------------------------------------------------ Vorhängeschloss und Mitgliedskarte
{const G = G0(-0.08, 0.25, 0.0);
  mesh(G, rbox(0.05, 0.022, 0.046, 0.008), M(0xd9b24a, {rough: 0.35, metal: 0.6}), 0, 0.011, 0.012);
  const sh = mesh(G, new THREE.TorusGeometry(0.016, 0.0045, 10, 24, PI), M(0xc9ccd6, {rough: 0.3, metal: 0.8}), 0, 0.008, -0.01); sh.rotation.x = -PI / 2;}
{const t = canvasTex(860, 540, (g, w, h) => {g.fillStyle = '#2b2b38'; g.fillRect(0, 0, w, h); T(g, 'FITNESS', 60, 110, '800 96px "Inter Tight"', '#fff', 'left'); T(g, 'Mitgliedskarte', 60, 200, '500 44px Poppins', '#b9bccd', 'left');
    g.fillStyle = '#fff'; for (let i = 0; i < 46; i++) {const bw = 3 + (i * 7 % 5) * 2; g.fillRect(60 + i * 15, 330, bw, 130);}});
  const G = G0(0.1, 0.255, 0.06); const m = topBox(0.086, 0.002, 0.054, 0x2b2b38, t); m.position.y = 0.001; m.castShadow = m.receiveShadow = true; G.add(m);}
// ------------------------------------------------------------------ Kassenbon
{const t = canvasTex(400, 1000, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
    T(g, 'FITNESS-ABO', w / 2, 70, fitF(g, 'FITNESS-ABO', w - 60, 800, 52), '#2b2b38');
    T(g, 'Monatsbeitrag', 30, 170, '500 27px Poppins', '#444', 'left'); T(g, '45,00 €', w - 30, 170, '600 27px Poppins', '#444', 'right');
    T(g, '× 24 Monate', 30, 222, '500 27px Poppins', '#444', 'left');
    g.fillStyle = '#2b2b38'; g.fillRect(26, 280, w - 52, 4);
    T(g, 'SUMME', 30, 340, '800 34px "Inter Tight"', '#222', 'left'); T(g, '1.080,00 €', w - 30, 340, '800 34px "Inter Tight"', '#222', 'right');
    T(g, 'Besuche', 30, 430, '500 27px Poppins', '#444', 'left'); T(g, '1', w - 30, 430, '600 27px Poppins', '#444', 'right');
    T(g, 'pro Besuch', 30, 485, '600 27px Poppins', REDS, 'left'); T(g, '1.080,00 €', w - 30, 485, '800 30px "Inter Tight"', REDS, 'right');
    g.strokeStyle = '#bbb'; g.lineWidth = 3; g.setLineDash([10, 8]); g.beginPath(); g.moveTo(26, 560); g.lineTo(w - 26, 560); g.stroke(); g.setLineDash([]);
    T(g, 'Danke und bis bald!', w / 2, 620, '500 30px Poppins', '#777');
    g.fillStyle = '#333'; for (let i = 0; i < 40; i++) g.fillRect(50 + i * 7.5, 700, (i * 5 % 3) + 2, 90);
    g.fillStyle = '#fbfaf6'; for (let x = 0; x < w; x += 20) {g.beginPath(); g.moveTo(x, h); g.lineTo(x + 10, h - 12); g.lineTo(x + 20, h); g.fill();}});
  const G = G0(0.34, 0.255, -0.04); const m = topBox(0.11, 0.0012, 0.275, 0xfbfaf6, t); m.position.y = 0.0006; m.castShadow = m.receiveShadow = true; G.add(m);}

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 22), W / H, 0.5, 20); cam.up.set(0, 0, -1);
const oz = +(q.get('oz') || 0.02); cam.position.set(0, +(q.get('h') || 4.6), oz); cam.lookAt(0, 0, oz);
renderer.render(scene, cam); window.ready = true;
