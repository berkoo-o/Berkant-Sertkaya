// Gemeinsames für die Stiltests 1–4 (100-Tage-Plan, kopiert aus blitzer/src/common.js): Renderer, Szene, Kamera-Fit, Canvas-Texturen.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE};
export const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
let seed = 31; export const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
export function canvasTex(w, h, draw, o = {}) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = o.data ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8; if (o.rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.rep);} if (o.nearest) {t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;} return t;}
export const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
export const rbox = (w, h, d, r = 0.02, seg = 3) => new RoundedBoxGeometry(w, h, d, seg, Math.max(0.0005, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)));
export function setup(o = {}) {
  const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, alpha: true, preserveDrawingBuffer: true});
  renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.setClearColor(0, 0);
  renderer.toneMapping = o.tone ?? THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = o.exposure ?? 1; renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(); if (o.env !== 0) {scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = o.env ?? 0.5;}
  const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
  const hemi = new THREE.HemisphereLight(o.sky ?? 0xffffff, o.ground ?? 0x8a8070, o.hemi ?? 0.9); scene.add(hemi);
  const key = new THREE.DirectionalLight(o.keyCol ?? 0xfff2e2, o.key ?? 2.2); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = o.shadowR ?? 4; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.012;
  key.position.set(-3.5, 7, 5); Object.assign(key.shadow.camera, {left: -3.2, right: 3.2, top: 3.2, bottom: -3.2, near: 1, far: 30}); scene.add(key, key.target);
  return {renderer, scene, cam, hemi, key};}
// Kamera so stellen, dass alle Punkte in das Band passen (wie fit() in kit/knete_kit.js)
export function fitCam(cam, pts, az, el, band = {}) {
  const B = {x0: 95, x1: 985, y0: 540, y1: 1360, ...band}, A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  const box = new THREE.Box3().setFromPoints(pts); let t = box.getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 50; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(cam.fov / 2 * PI / 180);
    const right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();}
export const boxPts = (x0, x1, y0, y1, z0, z1) => [V3(x0, y0, z0), V3(x1, y0, z0), V3(x0, y1, z0), V3(x1, y1, z0), V3(x0, y0, z1), V3(x1, y0, z1), V3(x0, y1, z1), V3(x1, y1, z1)];
// Fassaden-, Schild- und Uhr-Texturen (für alle Stile gleich gezeichnet, nur Farben verschieden)
export const winDraw = (wall, win, cols, rows, frame) => (g, w, h) => {g.fillStyle = wall; g.fillRect(0, 0, w, h); const cw = w / cols, rh = h / rows;
  for (let i = 0; i < cols; i++) for (let k = 0; k < rows; k++) {if (frame) {g.fillStyle = frame; g.beginPath(); g.roundRect(i * cw + cw * 0.2, k * rh + rh * 0.17, cw * 0.6, rh * 0.62, 6); g.fill();}
    g.fillStyle = win; g.beginPath(); g.roundRect(i * cw + cw * 0.26, k * rh + rh * 0.23, cw * 0.48, rh * 0.5, 5); g.fill();}};
export const signDraw = (ring, bg = '#ffffff', ink = '#1d1d24') => (g, w, h) => {g.beginPath(); g.arc(w / 2, h / 2, w * 0.48, 0, PI * 2); g.fillStyle = bg; g.fill();
  g.lineWidth = w * 0.11; g.strokeStyle = ring; g.beginPath(); g.arc(w / 2, h / 2, w * 0.405, 0, PI * 2); g.stroke(); T(g, '50', w / 2, h * 0.53, `800 ${Math.round(w * 0.42)}px "Inter Tight"`, ink);};
export const clockDraw = (face = '#fffdf6', ink = '#2b2b38') => (g, w, h) => {g.fillStyle = face; g.beginPath(); g.arc(w / 2, h / 2, w * 0.47, 0, PI * 2); g.fill();
  g.strokeStyle = ink; g.lineWidth = w * 0.045; g.beginPath(); g.arc(w / 2, h / 2, w * 0.43, 0, PI * 2); g.stroke(); g.lineCap = 'round';
  g.lineWidth = w * 0.05; g.beginPath(); g.moveTo(w / 2, h / 2); g.lineTo(w / 2 + w * 0.18, h / 2 - w * 0.08); g.stroke(); g.lineWidth = w * 0.035; g.beginPath(); g.moveTo(w / 2, h / 2); g.lineTo(w / 2 - w * 0.02, h / 2 - w * 0.32); g.stroke();};
// Dachformen: Satteldach (First entlang x, Unterkante bei y = 0) und Pyramide
export function prismGeo(w, h, d) {const s = new THREE.Shape(); s.moveTo(-d / 2, 0); s.lineTo(d / 2, 0); s.lineTo(0, h); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth: w, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 2}); g.translate(0, 0, -w / 2); g.rotateY(PI / 2); return g;}
export function pyramidGeo(w, h) {const g = new THREE.ConeGeometry(w / Math.SQRT2, h, 4); g.rotateY(PI / 4); g.translate(0, h / 2, 0); return g;}
export const hexStr = c => '#' + new THREE.Color(c).getHexString();
export function glowSprite(col = '255,40,50', size = 0.6, op = 1) {const t = canvasTex(256, 256, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, `rgba(${col},${op})`); gr.addColorStop(0.4, `rgba(${col},${op * 0.35})`); gr.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: t, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); s.scale.set(size, size, 1); return s;}
export const fontsReady = () => Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
// Texte im Bild für alle vier Stiltests gleich, damit man die Looks direkt vergleichen kann.
// ?b=1: Variante in Blau und Rot (Blau nur für die 39 AfD-Sitze, Rot nur für den Stift)
export const BLUE = new URLSearchParams(location.search).has('b');
export async function overlay(theme = '', bg = '255,255,255', o = {}) {
  await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
  document.body.className = theme + (o.layout ? ' ' + o.layout : ''); if (o.kick) document.getElementById('kick').textContent = o.kick; if (o.col) document.getElementById('ov').style.color = o.col;
  const st = document.body.style; st.setProperty('--bg', `rgba(${bg},.96)`); st.setProperty('--bg8', `rgba(${bg},.82)`); st.setProperty('--bg3', `rgba(${bg},.34)`); st.setProperty('--bg4', `rgba(${bg},.44)`);
  document.getElementById('num').innerHTML = (o.hl ? `<span style="color:${o.hl}">39</span>` : '39') + ' von 83<small>Sitzen hat die AfD im Landtag von Sachsen-Anhalt. Für eine Mehrheit braucht man 42.</small>';
  document.getElementById('sub').textContent = 'Kann der erste AfD-Ministerpräsident seinen Plan überhaupt umsetzen?';
  document.getElementById('src').textContent = 'Landtag Sachsen-Anhalt · Modell vereinfacht';
}
