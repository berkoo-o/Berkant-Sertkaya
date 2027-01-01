// Stil 4: Wahlabend-Studio. Dunkles Fernsehstudio mit spiegelndem Boden, gebogener LED-Wand, Lichttraverse und
// dem Landtag als leuchtende AR-Grafik auf einer runden Bühne. Keine Senderlogos.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, W, H, PI, R, boxPts} from './common.js';
import {buildHall, ROWS, R0, DR} from './hc.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.05, env: 0.25, key: 0.9, hemi: 0.25, sky: 0x6f8cff, ground: 0x05060c, keyCol: 0xbfd0ff});
scene.background = new THREE.Color(0x05060c);
const glow = (c, i = 1) => new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: i, roughness: 0.4, toneMapped: false});
// Spiegelnder Boden, leicht abgedunkelt
const refl = new Reflector(new THREE.PlaneGeometry(30, 30), {textureWidth: 1024, textureHeight: 1820, color: 0x6a7080}); refl.rotation.x = -PI / 2; refl.position.set(0, -0.002, -2); scene.add(refl);
const dim = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({color: 0x0a0c14, roughness: 0.35, metalness: 0.2, transparent: true, opacity: 0.84}));
dim.rotation.x = -PI / 2; dim.position.set(0, 0.0, -2); dim.receiveShadow = true; scene.add(dim);
// runde Bühne mit Lichtkante
const stage = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.55, 0.08, 128), new THREE.MeshStandardMaterial({color: 0x10131d, roughness: 0.3, metalness: 0.5})); stage.position.set(0, 0.04, -0.9); stage.receiveShadow = true; scene.add(stage);
const edge = new THREE.Mesh(new THREE.TorusGeometry(2.53, 0.012, 8, 200), glow(0x4f8dff, 2)); edge.rotation.x = -PI / 2; edge.position.set(0, 0.075, -0.9); scene.add(edge);
const P = {plinth: false,
  base: glow(0x223), step: new THREE.MeshStandardMaterial({color: 0x2a4f9a, emissive: 0x1d3d88, emissiveIntensity: 0.5, transparent: true, opacity: 0.62, roughness: 0.3}),
  desk: glow(0x7fb2ff, 1.4), seatA: glow(0xffb347, 2.2), seatB: glow(0xdce8ff, 0.9), presid: new THREE.MeshStandardMaterial({color: 0x1a2236, roughness: 0.25, metalness: 0.6}),
  boardFrame: new THREE.MeshStandardMaterial({color: 0x0d1018, roughness: 0.3, metalness: 0.7}), faceShadow: false, boardTilt: -0.05,
  boardMat: t => new THREE.MeshBasicMaterial({map: t, toneMapped: false}),
  boardC: {bg: '#0d1a3a', head: '#1f4fd1', headInk: '#ffffff', ink: '#e6eeff', box: '#8fb4ff', line: 'rgba(140,180,255,.16)'},
  calBody: new THREE.MeshStandardMaterial({color: 0x0d1018, roughness: 0.3, metalness: 0.7}), calTilt: -0.05, calMat: t => new THREE.MeshBasicMaterial({map: t, toneMapped: false}),
  calC: {bg: '#0d1a3a', top: '#ffb347', topInk: '#1a1206', ink: '#ffffff', ring: '#ffd9a8'},
  pen: glow(0xE01E2B, 1.2), penTip: new THREE.MeshStandardMaterial({color: 0x111111}), labelCol: '#cfe0ff', labelMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false, toneMapped: false})};
const hall = buildHall(scene, P); hall.root.position.y = 0.08; hall.board.visible = false; hall.cal.visible = false;
// gebogene LED-Wand mit Hochrechnungs-Grafik
const wallT = canvasTex(2400, 900, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0b1d4d'); gr.addColorStop(1, '#06102b'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(120,170,255,.08)'; g.lineWidth = 2; for (let x = 0; x < w; x += 60) {g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();}
  T(g, 'LANDTAG SACHSEN-ANHALT', w / 2, 95, '800 80px "Inter Tight"', '#ffffff');
  // links: Sitze als Balken mit Mehrheitslinie
  T(g, 'SITZE IM LANDTAG', 190, 230, '700 46px Poppins', '#9fbfff', 'left');
  const bx = 400, bw = 640, y1 = 300, y2 = 480, bh = 120, sc = bw / 44;
  g.fillStyle = '#ffb347'; g.fillRect(bx, y1, 39 * sc, bh); g.fillStyle = '#dce8ff'; g.fillRect(bx, y2, 44 * sc, bh);
  T(g, 'AfD', bx - 30, y1 + bh / 2, '700 56px Poppins', '#ffffff', 'right'); T(g, 'Andere', bx - 30, y2 + bh / 2, '700 56px Poppins', '#ffffff', 'right');
  T(g, '39', bx + 39 * sc - 24, y1 + bh / 2 + 4, '800 84px "Inter Tight"', '#1a1206', 'right'); T(g, '44', bx + 44 * sc - 24, y2 + bh / 2 + 4, '800 84px "Inter Tight"', '#0b1d4d', 'right');
  g.setLineDash([20, 14]); g.strokeStyle = '#ffffff'; g.lineWidth = 5; g.beginPath(); g.moveTo(bx + 42 * sc, y1 - 30); g.lineTo(bx + 42 * sc, y2 + bh + 30); g.stroke(); g.setLineDash([]);
  T(g, 'Mehrheit ab 42', bx + 42 * sc, y2 + bh + 80, '700 44px Poppins', '#ffffff');
  // rechts: das Sofortprogramm als Liste
  T(g, '100-TAGE-PROGRAMM', 1330, 230, '700 46px Poppins', '#9fbfff', 'left');
  ['Rundfunkverträge kündigen', 'Mehr Abschiebehaft', 'Arbeitspflicht für Asylbewerber', 'Eigene Klassen', 'Weniger Geld für Demokratieprojekte',
   'Führerschein-Zuschuss', 'Ein Ministerium weniger', 'Corona-Ausschuss', 'Sicherheitsdienst an Schulen', '#deutschdenken'].forEach((t, i) => {const y = 300 + i * 56;
    g.strokeStyle = '#8fb4ff'; g.lineWidth = 4; g.strokeRect(1330, y - 18, 36, 36); T(g, t, 1390, y + 2, '500 38px Poppins', '#e6eeff', 'left');});});
const wallR = 8, wall = new THREE.Mesh(new THREE.CylinderGeometry(wallR, wallR, 3.0, 96, 1, true, PI - 0.42, 0.84), new THREE.MeshBasicMaterial({map: wallT, side: THREE.BackSide, toneMapped: false}));
wallT.wrapS = THREE.RepeatWrapping; wallT.repeat.x = -1; wall.position.set(0, 1.5, 3.6); scene.add(wall);
const frame = new THREE.Mesh(new THREE.BoxGeometry(6.9, 0.1, 0.4), new THREE.MeshStandardMaterial({color: 0x0b0d14, metalness: 0.8, roughness: 0.3})); frame.position.set(0, 0.05, -4.25); scene.add(frame);
// Lichttraverse mit Scheinwerfern und weichen Lichtkegeln
const truss = new THREE.Mesh(new THREE.BoxGeometry(7.5, 0.08, 0.08), new THREE.MeshStandardMaterial({color: 0x2a2f3c, metalness: 0.8, roughness: 0.4})); truss.position.set(0, 3.9, 0.3); 
const beamT = canvasTex(64, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
for (const [x, c] of [[-2.6, 0x6f8cff], [-0.9, 0xffffff], [0.9, 0xffffff], [2.6, 0x6f8cff]]) {
  const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 0.2, 20), new THREE.MeshStandardMaterial({color: 0x1a1d26, metalness: 0.7, roughness: 0.4})); sp.position.set(x, 3.77, 0.3); 
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.08, 20), glow(c, 2)); lens.rotation.x = PI / 2; lens.position.set(x, 3.665, 0.3); 
  const cone = new THREE.Mesh(new THREE.ConeGeometry(0.9, 3.6, 40, 1, true), new THREE.MeshBasicMaterial({map: beamT, color: c, transparent: true, opacity: 0.12, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide}));
  cone.position.set(x * 0.95, 2.1, 0.0); cone.rotation.x = 0.12; if (Math.abs(x) > 2) scene.add(cone);
  const sl = new THREE.SpotLight(c, 6, 8, 0.45, 0.6, 1.5); sl.position.set(x, 3.6, 0.3); sl.target.position.set(x * 0.6, 0, -0.9); scene.add(sl, sl.target);}
const rim = new THREE.PointLight(0x7a4dff, 3, 7, 2); rim.position.set(-3.2, 1.2, -3); scene.add(rim);
const rim2 = new THREE.PointLight(0x2f7dff, 3, 7, 2); rim2.position.set(3.2, 1.2, -3); scene.add(rim2);
fitCam(cam, [...hall.pts, ...boxPts(-2.9, 2.9, 0, 2.6, -4.3, 0.9)], 0, 30);
await overlay('');
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}));
comp.addPass(new RenderPass(scene, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.6, 0.55, 0.8)); comp.addPass(new OutputPass());
comp.render(); window.ready = true;
