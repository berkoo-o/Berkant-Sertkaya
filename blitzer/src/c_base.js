// Grundlage für den Cockpit-Look (Stil 6, gewählt am 09.12.2026: „etwas heller, nicht so dunkel, mit ganz vielen Details“).
// Blaue Stunde statt Nacht: Himmel mit Verlauf, helles Umgebungslicht, Straße mit zwei Spuren und zwei Kreuzungen, Gehwege, Kamera am Fahrersitz.
// Die Module c_houses.js (moderne Häuser), c_street.js (Straßendetails) und c_cockpit.js (Innenraum) hängen sich über ctx hier ein.
//
// Koordinaten in Metern: die Straße läuft von z = +5 nach z = -260 (Fahrtrichtung -z). Fahrbahn x -3.5 … 3.5 (Mittellinie x = 0),
// Bordstein bei |x| = 3.55, Gehweg bis |x| = 6.5, Bauflucht ab |x| = 7.5. Querstraßen bei z -58 … -70 und -128 … -140.
// Frei halten (Szene in s6.js): Blitzersäule bei (4.15, -24), Schild „50“ bei (4.1, -14), Gegenverkehr auf der linken Spur bei z -46.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import * as BGU from 'three/addons/utils/BufferGeometryUtils.js';
export {THREE, BGU};
export const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
export const ROAD = {half: 3.5, curb: 3.55, walk: 6.5, build: 7.5, z0: 16, z1: -260};   // z0 16 statt 5 (Fassung 3): Straße und Gehwege reichen hinter den Start, für den Blick von schräg hinten
export const CROSS = [[-70, -58], [-140, -128]];
export const KEEP = [{x: 4.15, z: -24, r: 2.2, what: 'Blitzersäule'}, {x: 4.1, z: -14, r: 1.2, what: 'Schild 50'}, {x: -1.8, z: -46, r: 3.2, what: 'Gegenverkehr'}];
export const CAM = {pos: [1.38, 1.22, 0], look: [1.1, 0.95, -30], fov: 72};
export const inCross = (z, m = 0) => CROSS.some(([a, b]) => z > a - m && z < b + m);

export function makeRand(s) {return () => (s = (s * 16807) % 2147483647) / 2147483647;}
export function canvasTex(w, h, draw, o = {}) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = o.data ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8; if (o.rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.rep);} return t;}
export const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
export const rbox = (w, h, d, r = 0.02, seg = 2) => new RoundedBoxGeometry(w, h, d, seg, Math.max(0.0005, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)));
export function glowSprite(col = '255,40,50', size = 0.6, op = 1) {const t = canvasTex(256, 256, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, `rgba(255,235,230,${op})`); gr.addColorStop(0.08, `rgba(${col},${op})`); gr.addColorStop(0.4, `rgba(${col},${op * 0.32})`); gr.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: t, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending})); s.scale.set(size, size, 1); return s;}

export async function base(o = {}) {
  await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
  const R = makeRand(o.seed || 11);
  const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
  renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = o.exposure ?? 1.12;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  // Himmel der blauen Stunde: oben tiefes Blau, zum Horizont heller, ganz unten ein warmer Pfirsich-Schimmer
  const skyT = canvasTex(64, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1c3566'); gr.addColorStop(0.32, '#3d64a8'); gr.addColorStop(0.43, '#7d9fd3');
    gr.addColorStop(0.48, '#c9b8cf'); gr.addColorStop(0.5, '#f2c39a'); gr.addColorStop(0.52, '#8a7f96'); gr.addColorStop(1, '#2a2c3a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 24), new THREE.MeshBasicMaterial({map: skyT, side: THREE.BackSide, fog: false, depthWrite: false})); scene.add(sky);
  scene.fog = new THREE.Fog(0x8a9cc4, 60, 230);
  // Umgebung aus demselben Himmel, damit Glas und Lack den Abendhimmel spiegeln
  const pm = new THREE.PMREMGenerator(renderer), envS = new THREE.Scene(); envS.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.MeshBasicMaterial({map: skyT, side: THREE.BackSide})));
  scene.environment = pm.fromScene(envS, 0.02).texture; scene.environmentIntensity = o.env ?? 0.55;
  const hemi = new THREE.HemisphereLight(0xaecaf5, 0x4a4250, o.hemi ?? 1.35); scene.add(hemi);
  const dusk = new THREE.DirectionalLight(0xffc89a, o.dusk ?? 1.1); dusk.position.set(-30, 18, -120); dusk.target.position.set(0, 0, -40);
  dusk.castShadow = true; dusk.shadow.mapSize.set(4096, 4096); dusk.shadow.bias = -0.0005; dusk.shadow.normalBias = 0.03; dusk.shadow.radius = 4;
  Object.assign(dusk.shadow.camera, {left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 260}); scene.add(dusk, dusk.target);
  const fill = new THREE.DirectionalLight(0x9fb8ff, 0.5); fill.position.set(20, 30, 20); scene.add(fill);
  const cam = new THREE.PerspectiveCamera(CAM.fov, W / H, 0.05, 900); cam.position.set(...CAM.pos); cam.lookAt(...CAM.look); scene.add(cam);
  const _m = {}; const std = (c, x = {}) => {const k = c + JSON.stringify(x); return _m[k] || (_m[k] = new THREE.MeshStandardMaterial({color: c, roughness: 0.85, ...x}));};
  const add = (p, geo, m, x = 0, y = 0, z = 0, sh = true) => {const ob = new THREE.Mesh(geo, m); ob.position.set(x, y, z); ob.castShadow = sh; ob.receiveShadow = true; p.add(ob); return ob;};
  // ---------------------------------------------------------------- Fahrbahn, Markierungen, Bordsteine, Gehwege
  const L = ROAD.z0 - ROAD.z1, ZM = (ROAD.z0 + ROAD.z1) / 2;
  const asphalt = canvasTex(512, 1024, (g, w, h) => {g.fillStyle = '#4a4d55'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40000; i++) {const v = 58 + R() * 34; g.fillStyle = `rgb(${v},${v},${v + 5})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}
    for (let i = 0; i < 7; i++) {const x = R() * w, y = R() * h, r = 40 + R() * 70, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(34,36,42,0.28)'); gr.addColorStop(1, 'rgba(34,36,42,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);}
    g.strokeStyle = 'rgba(25,26,30,0.5)'; g.lineWidth = 1.5; for (let i = 0; i < 14; i++) {let x = R() * w, y = R() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 8; k++) {x += (R() - 0.5) * 30; y += R() * 26; g.lineTo(x, y);} g.stroke();}}, {rep: [2, 24]});
  const road = add(scene, new THREE.PlaneGeometry(ROAD.half * 2, L), std(0xffffff, {map: asphalt, roughness: 0.72}), 0, 0, ZM, false); road.rotation.x = -PI / 2;
  for (const [a, b] of CROSS) {const c = add(scene, new THREE.PlaneGeometry(80, b - a), std(0xffffff, {map: asphalt, roughness: 0.72}), 0, 0.002, (a + b) / 2, false); c.rotation.x = -PI / 2;}
  const lineM = std(0xf2f2ec, {roughness: 0.55});
  const lines = [];
  for (let z = 10; z > ROAD.z1; z -= 9) if (!inCross(z - 1.5, 1)) lines.push(new THREE.PlaneGeometry(0.14, 3).rotateX(-PI / 2).translate(0, 0.012, z - 1.5));
  const SEG = [[ROAD.z0, CROSS[0][1]], [CROSS[0][0], CROSS[1][1]], [CROSS[1][0], ROAD.z1]];                                                      // Straßenstücke zwischen den Kreuzungen
  for (const s of [-1, 1]) for (const [za, zb] of SEG) lines.push(new THREE.PlaneGeometry(0.15, za - zb - 2).rotateX(-PI / 2).translate(s * 3.3, 0.012, (za + zb) / 2));
  for (const [a, b] of CROSS) {for (let i = 0; i < 9; i++) lines.push(new THREE.PlaneGeometry(0.5, 3.2).rotateX(-PI / 2).translate(-3.0 + i * 0.75, 0.013, b + 2.2));      // Zebrastreifen vor der Kreuzung
    lines.push(new THREE.PlaneGeometry(3.3, 0.4).rotateX(-PI / 2).translate(1.75, 0.013, b + 4.4));}                                                                       // Haltelinie
  add(scene, BGU.mergeGeometries(lines), lineM, 0, 0, 0, false);
  const pave = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#9a9aa0'; g.fillRect(0, 0, w, h); const s = 64; for (let y = 0; y < h; y += s / 2) for (let x = 0; x < w; x += s) {const v = 150 + R() * 22; g.fillStyle = `rgb(${v},${v},${v + 3})`; g.fillRect(x + ((y / (s / 2)) % 2 ? s / 2 : 0) + 1, y + 1, s - 2, s / 2 - 2);}
    for (let i = 0; i < 3000; i++) {g.fillStyle = 'rgba(0,0,0,0.06)'; g.fillRect(R() * w, R() * h, 2, 2);}}, {rep: [2, 90]});
  for (const s of [-1, 1]) {
    for (const [za, zb] of SEG) {const len = za - zb, zc = (za + zb) / 2;
      const PW = ROAD.build + 0.05;                                                                                                                       // Pflaster bis an die Hauswand
      const wk = add(scene, new THREE.BoxGeometry(PW - ROAD.curb, 0.14, len), std(0xffffff, {map: pave, roughness: 0.9}), s * (ROAD.curb + PW) / 2, 0.07, zc, false); wk.material.map.repeat.set(2, len / 3);
      add(scene, rbox(0.24, 0.16, len, 0.04), std(0xc9c9cf, {roughness: 0.7}), s * ROAD.curb, 0.08, zc, false);
      add(scene, new THREE.BoxGeometry(40, 0.12, len), std(0x6f7a6a), s * (ROAD.walk + 20), 0.06, zc, false);}}
  // ---------------------------------------------------------------- Rendern mit leichtem Bloom
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}));
  composer.addPass(new RenderPass(scene, cam)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), o.bloom ?? 0.42, 0.5, 0.86)); composer.addPass(new OutputPass());
  const ctx = {SEG, THREE, BGU, scene, cam, R, canvasTex, rbox, T, add, std, glowSprite, ROAD, CROSS, KEEP, inCross, PI, RED};
  return {THREE, scene, cam, renderer, composer, ctx, hemi, dusk, render: () => {composer.render(); window.ready = true;}};
}
