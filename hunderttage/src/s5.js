// Stil 5: Tuschezeichnung. Alles wie mit Feder auf cremefarbenem Papier gezeichnet: Kantenlinien, Kreuzschraffur in den Schatten,
// nur die 39 Sitze bekommen eine helle Ocker-Lavierung. Überschrift als Zeitungskopf.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, W, H, PI, R, BLUE} from './common.js';
const WASH = BLUE ? '#62aee6' : '#E9C27E';
import {buildHall} from './hc.js';
import {hatchMat, edgeSetup} from './npr.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const PAPER = '#F3EEE3', INK = '#1f1d22';
const {renderer, scene, cam, key, hemi} = setup({tone: THREE.NoToneMapping, env: 0, hemi: 0.5, key: 1.55, sky: 0xffffff, ground: 0x777777, shadowR: 1.5, keyCol: 0xffffff});
key.position.set(-5, 8, 2.5); Object.assign(key.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5});
scene.background = canvasTex(1080, 1920, (g, w, h) => {g.fillStyle = PAPER; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 9000; i++) {g.fillStyle = `rgba(120,100,70,${R() * 0.05})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}});
const hm = (base, o = {}) => hatchMat({base, ink: INK, gap: 8, lo: [0.8, 0.5, 0.28], ...o});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), hm(PAPER, {lo: [0.7, 0.42, 0.2]})); floor.rotation.x = -PI / 2; floor.position.set(0, 0, -1.2); floor.receiveShadow = true; scene.add(floor);
const faceMat = t => new THREE.MeshBasicMaterial({map: t});
const P = {plinth: false, faceShadow: false,
  step: hm(PAPER), desk: hm(PAPER), seatA: hm(WASH, {lo: [0.55, 0.32, 0.18]}), seatB: hm(PAPER), presid: hm(PAPER),
  boardFrame: hm(PAPER), boardMat: faceMat, boardTilt: -0.32, boardC: {bg: PAPER, ink: INK, box: INK, line: 'rgba(31,29,34,.18)'},
  calBody: hm(PAPER), calTilt: -0.25, calMat: faceMat, calC: {bg: PAPER, top: WASH, topInk: INK, ink: INK, ring: INK},
  pen: new THREE.MeshLambertMaterial({color: 0xE01E2B}), penTip: new THREE.MeshLambertMaterial({color: 0x222222}),
  labelCol: INK, labelMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false})};
const hall = buildHall(scene, P);
fitCam(cam, hall.pts, 0, 44, {y0: 560});
await overlay('light lay-paper', '243,238,227', {kick: 'SACHSEN-ANHALT · 100-TAGE-PLAN', hl: BLUE ? '#1f8fd6' : ''});
const ed = edgeSetup(renderer, scene, cam, {ink: INK, width: 1.5, ns: 2.2, ds: 90});
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, {samples: 4}));
comp.addPass(new RenderPass(scene, cam)); comp.addPass(ed.pass); comp.addPass(new OutputPass());
ed.prep(); comp.render(); window.ready = true;
