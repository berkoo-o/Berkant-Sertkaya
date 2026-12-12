// Gemeinsames für die Autobahn-Stiltests 1–4 (kopiert aus israel/src/common.js): Renderer, Szene, Kamera-Fit, Canvas-Texturen, Karte und Strecken.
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
// Texte im Bild: für alle Stiltests gleich (Hook), damit man die Looks direkt vergleichen kann
export async function overlay(theme = '', bg = '255,255,255', o = {}) {
  await fontsReady();
  document.body.className = theme + ' titled' + (o.layout ? ' ' + o.layout : ''); if (o.col) document.getElementById('ov').style.color = o.col;
  const st = document.body.style; st.setProperty('--bg', `rgba(${bg},.96)`); st.setProperty('--bg8', `rgba(${bg},.82)`); st.setProperty('--bg3', `rgba(${bg},.34)`); st.setProperty('--bg4', `rgba(${bg},.44)`);
  document.getElementById('title').innerHTML = o.title ?? 'Warum heißt die A7<br>eigentlich A7?';
  document.getElementById('sub').textContent = o.sub ?? 'Hinter jeder Autobahnnummer steckt ein System';
  document.getElementById('src').textContent = o.src ?? 'Autobahn GmbH, ADAC · Stand 12.12.2026 · Modell vereinfacht';
}
// ---------- Karte: Deutschland-Umriss (Natural Earth, vermoegen/germany.json) und Strecken in Länge/Breite ----------
// x = 0,4014 · (Länge − 10,45), z = −0,64 · (Breite − 51,15): Norden ist −z, Osten +x (wie MOTIFS.autobahn in thumbs/knete_studio.js)
export const ll = (lon, lat, k = 1) => [0.4014 * (lon - 10.45) * k, -0.64 * (lat - 51.15) * k];
export const loadGermany = async () => (await (await fetch('./germany.json')).json());
// Hauptstrecken (vereinfacht über die großen Städte), Länge/Breite
export const ROUTES = {
  1: [[11.0, 54.37], [10.69, 53.87], [10.05, 53.55], [8.8, 53.08], [8.05, 52.28], [7.63, 51.96], [7.47, 51.51], [7.18, 51.26], [6.96, 50.94], [6.7, 50.45], [6.64, 49.75], [7.0, 49.23]],
  2: [[6.85, 51.47], [7.47, 51.55], [8.53, 52.02], [9.73, 52.37], [10.52, 52.27], [11.63, 52.13], [12.6, 52.38], [13.1, 52.4]],
  3: [[6.25, 51.83], [6.85, 51.47], [6.78, 51.22], [6.96, 50.94], [8.1, 50.3], [8.68, 50.11], [9.93, 49.79], [11.08, 49.45], [12.1, 49.01], [13.43, 48.57]],
  4: [[6.08, 50.78], [6.96, 50.94], [7.85, 51.03], [9.6, 50.83], [10.32, 50.98], [11.03, 50.98], [11.59, 50.93], [12.92, 50.83], [13.74, 51.05], [14.99, 51.15]],
  5: [[9.6, 50.83], [8.68, 50.58], [8.68, 50.11], [8.65, 49.87], [8.69, 49.4], [8.4, 49.01], [7.85, 48.0], [7.59, 47.6]],
  6: [[7.0, 49.23], [7.77, 49.44], [8.47, 49.49], [9.22, 49.14], [10.0, 49.25], [11.08, 49.45], [11.86, 49.44], [12.5, 49.64]],
  7: [[9.33, 54.8], [9.67, 54.3], [9.98, 54.07], [9.95, 53.55], [9.8, 52.37], [9.93, 51.53], [9.5, 51.31], [9.68, 50.55], [9.93, 49.79], [10.0, 48.4], [10.3, 47.73], [10.7, 47.57]],
  8: [[6.38, 49.47], [7.17, 49.35], [8.4, 49.01], [9.18, 48.78], [10.0, 48.4], [10.9, 48.37], [11.58, 48.14], [12.13, 47.86], [12.95, 47.77]],
  9: [[13.2, 52.3], [12.24, 51.84], [12.2, 51.4], [11.85, 50.9], [11.92, 50.31], [11.58, 49.95], [11.08, 49.45], [11.42, 48.76], [11.58, 48.14]],
};
export const RIVERS = {
  rhein: [[7.59, 47.58], [7.55, 47.85], [7.8, 48.6], [8.4, 49.05], [8.47, 49.49], [8.27, 50.0], [7.6, 50.36], [7.1, 50.73], [6.96, 50.94], [6.78, 51.22], [6.6, 51.6], [6.12, 51.86]],
  elbe: [[14.25, 50.88], [13.74, 51.05], [13.47, 51.16], [13.0, 51.56], [12.65, 51.87], [12.25, 51.86], [11.63, 52.13], [11.75, 53.0], [10.6, 53.35], [9.99, 53.54], [8.7, 53.87]],
  donau: [[8.5, 47.95], [9.22, 48.09], [10.0, 48.4], [11.42, 48.76], [12.1, 49.01], [13.47, 48.57]],
};
export const CITIES = {Berlin: [13.4, 52.52], Hamburg: [10.0, 53.55], München: [11.58, 48.14], Köln: [6.96, 50.94], Frankfurt: [8.68, 50.11], Stuttgart: [9.18, 48.78], Düsseldorf: [6.78, 51.22],
  Leipzig: [12.37, 51.34], Dortmund: [7.47, 51.51], Bremen: [8.8, 53.08], Dresden: [13.74, 51.05], Hannover: [9.73, 52.37], Nürnberg: [11.08, 49.45], Kassel: [9.5, 51.31], Würzburg: [9.93, 49.79], Ulm: [10.0, 48.4], Flensburg: [9.43, 54.78], Füssen: [10.7, 47.57]};
// geglättete Linie (Catmull-Rom) durch Kartenpunkte, als [x, z]-Liste
export function smoothLine(lonlat, k = 1, n = 200) {const P = lonlat.map(([lo, la]) => {const [x, z] = ll(lo, la, k); return new THREE.Vector3(x, 0, z);});
  return new THREE.CatmullRomCurve3(P, false, 'centripetal').getSpacedPoints(n).map(p => [p.x, p.z]);}
// flaches Band entlang einer [x, z]-Linie (Straße, Fluss), Oberseite bei y, mit Seitenkanten der Höhe h
export function ribbon(pts, w, y, h = 0) {const pos = [], idx = []; const N = pts.length;
  const side = i => {const a = pts[Math.max(0, i - 1)], b = pts[Math.min(N - 1, i + 1)]; let dx = b[0] - a[0], dz = b[1] - a[1]; const l = Math.hypot(dx, dz) || 1; return [-dz / l * w / 2, dx / l * w / 2];};
  for (let i = 0; i < N; i++) {const [sx, sz] = side(i), [x, z] = pts[i]; pos.push(x + sx, y, z + sz, x - sx, y, z - sz); if (h > 0) pos.push(x + sx, y - h, z + sz, x - sx, y - h, z - sz);}
  const S = h > 0 ? 4 : 2;
  for (let i = 0; i < N - 1; i++) {const a = i * S, b = (i + 1) * S; idx.push(a, b, a + 1, a + 1, b, b + 1);
    if (h > 0) {idx.push(a + 2, b + 2, a, a, b + 2, b); idx.push(a + 1, b + 1, a + 3, a + 3, b + 1, b + 3);}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;}
// Punkt im Polygon (für Bäume und Felder nur innerhalb Deutschlands)
export function inPoly(x, z, poly) {let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {const [xi, zi] = poly[i], [xj, zj] = poly[j];
  if (((zi > z) !== (zj > z)) && (x < (xj - xi) * (z - zi) / (zj - zi) + xi)) c = !c;} return c;}
// blaues Autobahn-Nummernschild (Zeichen 405): blau mit weißem Rand und weißer Nummer
export const shieldDraw = (n, blue = '#1f5bb4', red = false) => (g, w, h) => {const r = h * 0.28; g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(2, 2, w - 4, h - 4, r); g.fill();
  g.fillStyle = red ? '#E01E2B' : blue; g.beginPath(); g.roundRect(h * 0.08, h * 0.08, w - h * 0.16, h - h * 0.16, r * 0.8); g.fill();
  T(g, String(n), w / 2, h * 0.54, `800 ${Math.round(h * 0.64)}px "Inter Tight"`, '#ffffff');};
// Texte eines Schlüsselbilds setzen (nach overlay()): title = Überschrift, oder num + small = große Zahl mit Erklärzeile; sub = Untertitel
export function setTexts(o = {}) {const b = document.body;
  if (o.num != null) {b.classList.remove('titled'); document.getElementById('num').innerHTML = o.num + (o.small ? '<small>' + o.small + '</small>' : '');}
  else if (o.title != null) {b.classList.add('titled'); document.getElementById('title').innerHTML = o.title;}
  if (o.sub != null) document.getElementById('sub').textContent = o.sub; if (o.src != null) document.getElementById('src').textContent = o.src;}
