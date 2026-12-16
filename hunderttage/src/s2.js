// Stil 2: Glas und Licht. Mattes Acrylglas auf dunkel spiegelndem Sockel, warme Lichtkanten für die 39 Sitze, Leuchtschrift, leichter Glow.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, W, H, PI, R} from './common.js';
import {buildHall, ROWS, R0, DR} from './hc.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, env: 0.35, key: 1.3, hemi: 0.35, sky: 0x9cbcff, ground: 0x0a0f1a, keyCol: 0xcfe0ff});
scene.background = canvasTex(540, 960, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.52, 0, w / 2, h * 0.52, h * 0.62);
  gr.addColorStop(0, '#1a2c4c'); gr.addColorStop(0.45, '#0c1628'); gr.addColorStop(1, '#04070d'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
key.position.set(4, 7, 3);
const glass = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.38, transmission: 0.9, thickness: 0.25, ior: 1.45, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.2, ...o});
const floorT = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#0a1322'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(120,170,255,.10)'; g.lineWidth = 2;
  for (let i = 0; i <= 16; i++) {g.beginPath(); g.moveTo(i * w / 16, 0); g.lineTo(i * w / 16, h); g.stroke(); g.beginPath(); g.moveTo(0, i * h / 16); g.lineTo(w, i * h / 16); g.stroke();}});
const amber = new THREE.MeshStandardMaterial({color: 0xffc27a, emissive: 0xff9a2e, emissiveIntensity: 1.1, roughness: 0.3});
const P = {
  base: new THREE.MeshPhysicalMaterial({map: floorT, roughness: 0.16, metalness: 0.4, clearcoat: 1, clearcoatRoughness: 0.08}),
  step: glass(0xbcd4f5, {roughness: 0.5, transmission: 0.82}), desk: new THREE.MeshStandardMaterial({color: 0xa9cbff, emissive: 0x3d7dff, emissiveIntensity: 0.55, roughness: 0.3}),
  seatA: amber, seatB: glass(0xeef5ff, {roughness: 0.3}), presid: glass(0xd5e4fb, {roughness: 0.42}),
  boardFrame: glass(0xcfe0ff, {roughness: 0.25, transmission: 0.95}), boardTilt: -0.3,
  boardMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, toneMapped: false}),
  boardC: {bg: 'rgba(16,34,64,0.72)', head: 'rgba(80,140,255,0.28)', ink: '#eaf3ff', headInk: '#ffffff', box: '#9fc6ff', line: 'rgba(150,195,255,.14)'},
  calBody: glass(0xcfe0ff, {roughness: 0.3}), calMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, toneMapped: false}),
  calC: {bg: 'rgba(16,34,64,0.72)', top: 'rgba(255,170,80,0.85)', topInk: '#1a1206', ink: '#ffffff', ring: '#ffd9a8'},
  pen: new THREE.MeshStandardMaterial({color: 0xE01E2B, emissive: 0xE01E2B, emissiveIntensity: 0.6, roughness: 0.3}), penTip: new THREE.MeshStandardMaterial({color: 0x111111}),
  labelCol: '#d6e6ff', labelMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false, toneMapped: false})};
const hall = buildHall(scene, P);
// Leuchtkanten: Außenring des Saals und dünne Linie unter der Checkliste
const ringMat = new THREE.MeshBasicMaterial({color: 0x6fa8ff, toneMapped: false});
const rOut = R0 + (ROWS.length - 1) * DR + 0.16;
const ring = new THREE.Mesh(new THREE.TorusGeometry(rOut, 0.007, 8, 160, PI * 0.93), ringMat); ring.rotation.x = -PI / 2; ring.rotation.z = PI * 0.035; ring.position.y = 0.006; scene.add(ring);
const ring2 = new THREE.Mesh(new THREE.TorusGeometry(R0 - 0.2, 0.006, 8, 120, PI * 0.93), ringMat); ring2.rotation.copy(ring.rotation); ring2.position.y = 0.006; scene.add(ring2);
// schwache Lichtpunkte im Raum
const dots = new THREE.BufferGeometry(), N = 140, pos = new Float32Array(N * 3);
for (let i = 0; i < N; i++) {pos[i * 3] = (R() - 0.5) * 6; pos[i * 3 + 1] = 0.3 + R() * 2.4; pos[i * 3 + 2] = -3.6 + R() * 4.6;}
dots.setAttribute('position', new THREE.BufferAttribute(pos, 3));
scene.add(new THREE.Points(dots, new THREE.PointsMaterial({color: 0x9cc4ff, size: 0.012, transparent: true, opacity: 0.6, toneMapped: false})));
const warm = new THREE.PointLight(0xffa64d, 2.2, 3.5, 2); warm.position.set(1.2, 0.6, -0.9); scene.add(warm);
fitCam(cam, hall.pts, 0, 50);
await overlay('');
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}));
comp.addPass(new RenderPass(scene, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.55, 0.5, 0.78)); comp.addPass(new OutputPass());
comp.render(); window.ready = true;
