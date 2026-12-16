// Stil 5 „80er-Aerobic-Video“: Neon-Gitterboden bis zum Horizont, gestreifte Retro-Sonne, ein schwarzes Laufband mit Neonkanten,
// davor die VHS-Kassette „Neues Ich · Jan 2027“. Darüber der Camcorder-Look mit Bildzeilen und leichtem Farbversatz.
// Roter Faden: der rote Aufnahmepunkt „● REC“, der am Ende zum Punkt im Logo wird.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {overlay} from './ov.js';
const W = 1080, H = 1920, PI = Math.PI;
const q = new URLSearchParams(location.search);
document.body.style.background = '#0c0420';
await overlay('');
const rbox = (w, h, d, r = 0.01) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
function canvasTex(w, h, draw, rep) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep);} return t;}
const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const hdr = (c, i) => new THREE.Color(c).multiplyScalar(i);
const glow = (c, i) => new THREE.MeshBasicMaterial({color: hdr(c, i)});
const mesh = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const PINK = 0xff3fa4, CYAN = 0x38e8ff;

const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0c0420); scene.fog = new THREE.Fog(0x9a2470, 12, 64);
const cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 200);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}));
composer.addPass(new RenderPass(scene, cam)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.7, 0.55, 0.72)); composer.addPass(new OutputPass());

// ------------------------------------------------------------------ Himmel (Bildschirm-Verlauf), Retro-Sonne, Berge, Neon-Gitter bis zum Horizont
const CAM = [+(q.get('cx') || 1.5), +(q.get('cy') || 0.9), +(q.get('cz') || 6.9)], LOOK = [+(q.get('lx') || 0.1), +(q.get('ly') || 0.8), 0];
scene.background = canvasTex(64, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#06021a'); gr.addColorStop(0.3, '#1d0844'); gr.addColorStop(0.45, '#6a1466'); gr.addColorStop(0.49, '#d83a7c'); gr.addColorStop(0.52, '#3a0d52'); gr.addColorStop(1, '#12052a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
{const pos = []; for (let i = 0; i < 260; i++) pos.push((Math.random() - 0.5) * 260, 10 + Math.random() * 110, -95);
  scene.add(new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)), new THREE.PointsMaterial({size: 0.45, color: 0xffffff, fog: false})));}
{const t = canvasTex(512, 512, (g, w, h) => {const cx = w / 2, cy = h / 2, r = w / 2 - 4; const sg = g.createLinearGradient(0, 0, 0, h); sg.addColorStop(0, '#ffe66b'); sg.addColorStop(0.5, '#ff8a3d'); sg.addColorStop(1, '#ff2f8e');
    g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fillStyle = sg; g.fill(); g.globalCompositeOperation = 'destination-out'; for (let k = 0; k < 7; k++) g.fillRect(0, cy + 12 + k * 33, w, 4 + k * 3.4);});
  const dir = new THREE.Vector3(LOOK[0] - CAM[0], 0, LOOK[2] - CAM[2]).normalize();
  const sun = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshBasicMaterial({map: t, transparent: true, fog: false, color: hdr(0xffffff, 1.25)}));
  sun.position.set(CAM[0] + dir.x * 78, 3.0, CAM[2] + dir.z * 78); sun.lookAt(CAM[0], 3.0, CAM[2]); scene.add(sun);
  const mm = new THREE.MeshBasicMaterial({color: 0x1c0734, fog: false});
  for (const [a, d, r, hgt] of [[-26, 72, 9, 6], [-17, 70, 7, 4.5], [-11, 74, 6, 3.4], [12, 72, 8, 5], [19, 70, 10, 7], [28, 73, 7, 4]]) {
    const ang = Math.atan2(dir.x, dir.z) + a * PI / 180; const m = new THREE.Mesh(new THREE.ConeGeometry(r, hgt, 4), mm); m.position.set(CAM[0] + Math.sin(ang) * d, hgt / 2 - 0.2, CAM[2] + Math.cos(ang) * d); m.rotation.y = R4(); scene.add(m);}}
function R4() {return Math.random() * PI;}
{const t = canvasTex(256, 256, (g, w, h) => {g.fillStyle = '#12052a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#ff4fd0'; g.lineWidth = 6; g.strokeRect(0, 0, w, h);}, [100, 100]);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(150, 150), new THREE.MeshStandardMaterial({map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: 0.9, roughness: 0.5})); fl.rotation.x = -PI / 2; fl.position.z = -40; fl.receiveShadow = true; scene.add(fl);}
scene.add(new THREE.HemisphereLight(0x9a7cff, 0x3a0b40, 0.7));
const key = new THREE.DirectionalLight(0xffc0e8, 1.8); key.position.set(2.5, 4, 3); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, {left: -2, right: 2, top: 2, bottom: -2, near: 1, far: 12}); key.shadow.bias = -0.0005; scene.add(key);
const rimL = new THREE.DirectionalLight(CYAN, 2.2); rimL.position.set(-3, 2, -2); scene.add(rimL);
const rimR = new THREE.DirectionalLight(PINK, 1.6); rimR.position.set(3, 1.5, -2.5); scene.add(rimR);

// ------------------------------------------------------------------ Laufband: schwarz glänzend mit Neonkanten, schräg zur Kamera
const blackM = new THREE.MeshStandardMaterial({color: 0x15121c, roughness: 0.25, metalness: 0.6}), chromeM = new THREE.MeshStandardMaterial({color: 0xd8d8e8, roughness: 0.18, metalness: 1.0});
{const G = grp(scene, 0.05, 0, -0.15, -0.55);
  mesh(G, rbox(0.62, 0.12, 1.5, 0.04), blackM, 0, 0.06, 0); mesh(G, rbox(0.48, 0.016, 1.32, 0.006), new THREE.MeshStandardMaterial({color: 0x08070c, roughness: 0.9}), 0, 0.125, 0.03);
  for (const sx of [-1, 1]) {mesh(G, new THREE.BoxGeometry(0.012, 0.012, 1.48), glow(PINK, 2.2), sx * 0.315, 0.1, 0);
    const p = mesh(G, new THREE.CylinderGeometry(0.03, 0.03, 1.0, 16), chromeM, sx * 0.27, 0.6, -0.62); p.rotation.x = -0.18;
    mesh(G, new THREE.CylinderGeometry(0.022, 0.022, 0.5, 14), chromeM, sx * 0.3, 0.95, -0.47).rotation.x = PI / 2;}
  const C = grp(G, 0, 1.12, -0.72); C.rotation.x = -0.6; mesh(C, rbox(0.7, 0.28, 0.1, 0.04), blackM, 0, 0, 0);
  const st = canvasTex(512, 200, (g, w, h) => {g.fillStyle = '#04141a'; g.fillRect(0, 0, w, h); T(g, '0,0 km', w / 2, h / 2 + 4, '800 120px "Inter Tight"', '#5ff2ff');});
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.18), new THREE.MeshBasicMaterial({map: st, color: hdr(0xffffff, 1.6)})); sc.position.set(0, 0, 0.051); C.add(sc);
  mesh(C, new THREE.BoxGeometry(0.66, 0.01, 0.01), glow(CYAN, 2), 0, -0.14, 0.05);}
// Kurzhanteln mit pinken Scheiben (links vorne)
for (const [x, z, ry] of [[-0.98, -0.95, 0.5], [-0.8, -0.62, 0.25]]) {const G = grp(scene, x, 0.07, z, ry);
  mesh(G, new THREE.CylinderGeometry(0.02, 0.02, 0.34, 14), chromeM, 0, 0, 0).rotation.z = PI / 2;
  for (const s of [-1, 1]) {const p = mesh(G, new THREE.CylinderGeometry(0.07, 0.07, 0.05, 6), new THREE.MeshStandardMaterial({color: PINK, roughness: 0.35, emissive: PINK, emissiveIntensity: 0.25}), s * 0.13, 0, 0); p.rotation.z = PI / 2;}}
// VHS-Kassette „Neues Ich“ (rechts vorne, steht aufrecht, Etikett zur Kamera)
{const G = grp(scene, 0.8, 0, 0.25, -0.05); G.scale.setScalar(0.6);
  mesh(G, rbox(0.62, 0.36, 0.08, 0.012), new THREE.MeshStandardMaterial({color: 0x101014, roughness: 0.55}), 0, 0.18, 0);
  const t = canvasTex(1024, 420, (g, w, h) => {g.fillStyle = '#fbf6ea'; g.fillRect(0, 0, w, h); g.fillStyle = '#ff3fa4'; g.fillRect(0, 0, w, 60); g.fillStyle = '#38c8ff'; g.fillRect(0, 60, w, 24);
    T(g, 'NEUES ICH', w / 2, 200, '800 150px "Inter Tight"', '#1d1830'); T(g, 'Januar 2027  ·  E-180', w / 2, 330, '600 58px Poppins', '#6a5a7a');});
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.205), new THREE.MeshStandardMaterial({map: t, roughness: 0.7, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: 0.25})); lab.position.set(0, 0.2, 0.0415); G.add(lab);}
// ------------------------------------------------------------------ Camcorder-Look: Bildzeilen, Farbversatz, REC
document.getElementById('gl').style.filter = 'drop-shadow(3px 0 0 rgba(255,40,120,0.28)) drop-shadow(-3px 0 0 rgba(40,230,255,0.28)) saturate(1.1)';
{const c = document.createElement('canvas'); c.width = W; c.height = H; c.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none'; document.body.insertBefore(c, document.getElementById('shade'));
  const g = c.getContext('2d'); for (let y = 0; y < H; y += 4) {g.fillStyle = 'rgba(0,0,0,0.13)'; g.fillRect(0, y, W, 2);}
  for (let i = 0; i < 2500; i++) {g.fillStyle = `rgba(255,255,255,${Math.random() * 0.06})`; g.fillRect(Math.random() * W, Math.random() * H, 2, 1);}
  const v = g.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.5)'); g.fillStyle = v; g.fillRect(0, 0, W, H);}
{const c = document.createElement('canvas'); c.width = W; c.height = H; c.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none'; document.getElementById('ov').appendChild(c);
  const g = c.getContext('2d'); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 6;
  g.fillStyle = '#E01E2B'; g.beginPath(); g.arc(842, 126, 17, 0, 7); g.fill();
  T(g, 'REC', 1004, 128, '800 50px "Inter Tight"', '#ffffff', 'right'); T(g, 'JAN. 01 2027', 1004, 190, '600 34px "Inter Tight"', '#ffffff', 'right');}

cam.position.set(...CAM); cam.lookAt(...LOOK);
composer.render(); window.ready = true;
