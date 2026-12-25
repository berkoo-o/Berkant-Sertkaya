// Stil 7: Kreidetafel. Dunkelgrüne Schultafel mit Wischspuren, alles in weißer Kreide gezeichnet (gebrochene Kantenlinien,
// lockere Schraffur auf den hellen Flächen), die 39 Sitze in gelber Kreide, der Stift wird zum roten Kreidestück.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, W, H, PI, R} from './common.js';
import {buildHall} from './hc.js';
import {hatchMat, edgeSetup} from './npr.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const BOARD = '#22302a', CHALK = '#e8ede4', YEL = '#f1d36a';
const {renderer, scene, cam, key, hemi} = setup({tone: THREE.NoToneMapping, env: 0, hemi: 0.45, key: 1.6, sky: 0xffffff, ground: 0x666666, shadowR: 1.5, keyCol: 0xffffff});
key.position.set(-4, 8, 4);
scene.background = canvasTex(1080, 1920, (g, w, h) => {g.fillStyle = BOARD; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) {const x = R() * w, y = R() * h, r = 80 + R() * 260, gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, `rgba(220,235,225,${0.02 + R() * 0.035})`); gr.addColorStop(1, 'rgba(220,235,225,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);}
  g.strokeStyle = 'rgba(225,235,228,.05)'; for (let i = 0; i < 40; i++) {g.lineWidth = 20 + R() * 40; g.beginPath(); const y = R() * h; g.moveTo(-50, y); g.bezierCurveTo(w * 0.3, y + (R() - 0.5) * 200, w * 0.7, y + (R() - 0.5) * 200, w + 50, y + (R() - 0.5) * 100); g.stroke();}
  for (let i = 0; i < 6000; i++) {g.fillStyle = `rgba(230,240,232,${R() * 0.06})`; g.fillRect(R() * w, R() * h, 1, 1);}});
const ch = (ink = CHALK, o = {}) => hatchMat({base: BOARD, ink, mode: 1, gap: 9, lo: [0.12, -0.25, -0.6], ...o});
const faceMat = t => new THREE.MeshBasicMaterial({map: t});
const P = {plinth: false, faceShadow: false,
  step: ch(), desk: ch(), seatA: ch(YEL, {lo: [0.4, 0.1, -0.3], gap: 4}), seatB: ch(), presid: ch(),
  boardFrame: ch(), boardMat: faceMat, boardTilt: -0.3, boardC: {bg: BOARD, ink: CHALK, box: CHALK, line: 'rgba(232,237,228,.14)'},
  calBody: ch(), calTilt: -0.25, calMat: faceMat, calC: {bg: BOARD, top: 'rgba(241,211,106,.85)', topInk: BOARD, ink: CHALK, ring: CHALK},
  pen: new THREE.MeshLambertMaterial({color: 0xE01E2B}), penTip: new THREE.MeshLambertMaterial({color: 0xE01E2B}),
  labelCol: CHALK, labelMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false})};
const hall = buildHall(scene, P);
// Kreidestück statt Filzstift: kürzer, ohne Spitze und Kappe
hall.pen.scale.set(0.55, 1.25, 1.25); hall.pen.children.slice(1).forEach(c => c.visible = false);
// gezeichneter Boden: nur eine Grundlinie aus Kreide unter dem Saal
const base = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 0.018), new THREE.MeshBasicMaterial({color: CHALK})); base.rotation.x = -PI / 2; base.position.set(0, 0.001, 0.95); base.userData.noEdge = true; scene.add(base);
fitCam(cam, hall.pts, 0, 44);
await overlay('lay-center', '34,48,42', {col: '#f2f4ee'});
document.getElementById('shade').style.background = 'linear-gradient(to bottom,rgba(34,48,42,.85) 0,rgba(34,48,42,.6) 420px,rgba(34,48,42,0) 600px),linear-gradient(to top,rgba(34,48,42,.9) 0,rgba(34,48,42,.6) 400px,rgba(34,48,42,0) 600px)';
const ed = edgeSetup(renderer, scene, cam, {ink: CHALK, width: 1.5, jitter: 0.3});
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {samples: 4}));
comp.addPass(new RenderPass(scene, cam)); comp.addPass(ed.pass); comp.addPass(new OutputPass());
ed.prep(); comp.render(); window.ready = true;
