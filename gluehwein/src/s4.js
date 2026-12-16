// Stil 4 „Glas mit Kostenschichten“: ein großer Glühweinbecher aus Glas im Studio, der Inhalt liegt in Schichten wie ein Balkendiagramm. Roter Faden: die rote Weinschicht.
import {THREE, W, H, RED, PI, R, q, canvasTex, overlay, done, STD as M} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await overlay('dark');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(q.get('ex') || 1.0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0x0e1411, 12, 22);
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w * 0.5, h * 0.45, 50, w * 0.5, h * 0.5, h * 0.7); gr.addColorStop(0, '#2c3a33'); gr.addColorStop(1, '#0c110f'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.6;
scene.add(new THREE.HemisphereLight(0xf4f0e8, 0x1a201c, 0.4));
const key = new THREE.SpotLight(0xfff2e0, 60, 20, 0.45, 0.6, 1.5); key.position.set(-2.2, 5, 3); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0003; scene.add(key);
const rim = new THREE.DirectionalLight(0xcfe0ff, 1.6); rim.position.set(3, 2.5, -3); scene.add(rim);
// Fläche
const floor = new THREE.Mesh(new THREE.CircleGeometry(40, 64), M(0x1c2420, {rough: 0.35})); floor.rotation.x = -PI / 2; floor.receiveShadow = true; scene.add(floor);

// Becher: Glas, innen die Schichten
const prof = [[0, 0], [0.5, 0], [0.54, 0.05], [0.56, 0.12], [0.6, 1.3], [0.64, 1.62], [0.6, 1.62], [0.56, 1.3], [0.52, 0.14], [0, 0.14]].map(p => new THREE.Vector2(p[0], p[1]));
const glass = new THREE.MeshPhysicalMaterial({color: 0xffffff, transmission: 1, roughness: 0.04, thickness: 0.08, ior: 1.4, specularIntensity: 1, envMapIntensity: 1.5, transparent: true});
const cup = new THREE.Mesh(new THREE.LatheGeometry(prof, 96), glass); scene.add(cup);
const handle = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.07, 20, 48, PI * 1.1), glass); handle.rotation.z = -PI * 0.55; handle.position.set(0.66, 0.78, 0); scene.add(handle);
// Schichten (unten nach oben); Anteile nur Platzhalter, bis der Faktencheck steht
const L = [['Wein', 0.14, RED], ['Zucker & Gewürze', 0.08, 0xd9a03a], ['Becher & Spülen', 0.1, 0xcfc6b4], ['Standmiete', 0.24, 0x5b7a8c], ['Personal', 0.24, 0x7c6a9a], ['Steuer & Gewinn', 0.2, 0x8aa070]];
const y0 = 0.15, top = 1.42; let y = y0; const mids = [];
const rAt = yy => 0.515 + (0.555 - 0.515) * (yy - 0.14) / (1.3 - 0.14) + (yy > 1.3 ? 0.13 * (yy - 1.3) / 0.32 : 0);
for (const [name, f, col] of L) {const h = (top - y0) * f; const g = new THREE.CylinderGeometry(rAt(y + h) - 0.012, rAt(y) - 0.012, h - 0.006, 64);
  const m = new THREE.Mesh(g, M(col, {rough: 0.25})); m.position.y = y + h / 2; m.receiveShadow = true; scene.add(m); mids.push([name, y + h / 2, col]); y += h;}
// Dampf
const steam = canvasTex(256, 512, (g, w, h) => {for (let i = 0; i < 3; i++) {g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); const x0 = 60 + i * 70; g.moveTo(x0, h - 10); for (let yy = h - 10; yy > 30; yy -= 10) g.lineTo(x0 + Math.sin(yy / 50 + i) * 22, yy); g.stroke();}
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const sp = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 1.0), new THREE.MeshBasicMaterial({map: steam, transparent: true, opacity: 0.35, depthWrite: false})); sp.position.set(0, 2.0, 0); scene.add(sp);
// Deko: Zimtstangen, Sternanis, Orangenscheibe
const cin = M(0x7a4426, {rough: 0.8});
for (const [x, z, ry] of [[-1.0, 0.5, 0.4], [-0.92, 0.62, 0.2]]) {const c = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.8, 16), cin); c.rotation.z = PI / 2; c.rotation.y = ry; c.position.set(x, 0.05, z); c.castShadow = true; scene.add(c);}
const anis = new THREE.Group(); anis.position.set(0.95, 0.03, 0.75); scene.add(anis);
for (let i = 0; i < 8; i++) {const p = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.14, 12), M(0x5a2e1a, {rough: 0.7})); p.rotation.z = -PI / 2; p.position.set(Math.cos(i * PI / 4) * 0.07, 0, Math.sin(i * PI / 4) * 0.07); p.rotation.y = -i * PI / 4; p.castShadow = true; anis.add(p);}
const oT = canvasTex(256, 256, (g, w, h) => {g.fillStyle = '#e88a1e'; g.beginPath(); g.arc(128, 128, 126, 0, 7); g.fill(); g.fillStyle = '#fff2d6'; g.beginPath(); g.arc(128, 128, 112, 0, 7); g.fill();
  for (let i = 0; i < 10; i++) {g.fillStyle = '#f5a02a'; g.beginPath(); g.moveTo(128, 128); g.arc(128, 128, 104, i * PI / 5 + 0.04, (i + 1) * PI / 5 - 0.04); g.fill();}});
const orange = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.04, 48), [M(0xe88a1e), M(0xffffff, {map: oT, rough: 0.4}), M(0xe88a1e)]); orange.position.set(0.85, 0.02, 0.15); orange.castShadow = true; scene.add(orange);

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 26), W / H, 0.1, 60);
cam.position.set(0, +(q.get('cy') || 2.8), +(q.get('cz') || 11.5)); cam.lookAt(+(q.get('lx') ?? 0.75), +(q.get('ly') || 1.0), 0);
const comp = new EffectComposer(renderer); comp.setSize(W, H); comp.addPass(new RenderPass(scene, cam)); comp.addPass(new OutputPass()); comp.render();

// Beschriftung rechts neben den Schichten
const ov = document.getElementById('ov'); const box = document.createElement('div'); ov.appendChild(box);
const css = document.createElement('style'); css.textContent = '.lab{position:absolute;font-family:Poppins;font-weight:500;font-size:34px;color:#fff;white-space:nowrap;transform:translateY(-50%);display:flex;align-items:center;gap:16px}.lab i{display:block;height:3px;background:rgba(255,255,255,.55)}.lab.red{font-weight:700;color:#fff}.lab.red i{background:#E01E2B;height:5px}';
document.head.appendChild(css);
const v = new THREE.Vector3();
for (const [name, yy, col] of mids) {v.set(1.12, yy, 0).project(cam); const x = (v.x + 1) / 2 * W, y = (1 - v.y) / 2 * H;
  const d = document.createElement('div'); d.className = 'lab' + (col === RED ? ' red' : ''); d.style.left = (x + 10) + 'px'; d.style.top = y + 'px'; d.innerHTML = `<i style="width:${44}px"></i>${name}`; box.appendChild(d);}
done();
