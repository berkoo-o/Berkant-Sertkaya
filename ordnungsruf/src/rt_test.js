// Testbilder für den Reichstag in Variante 2 (Sand und Navy): ?v=1 Gesamtansicht (Hook), ?v=2 Blick in den Plenarsaal, ?v=3 Portal mit Kuppel.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, V3, PI, boxPts} from './common.js';
import {buildReichstag} from './rt_model.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const Q = new URLSearchParams(location.search), V = Q.get('v') || '1', CLEAN = Q.get('clean') === '1';
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.92, env: 0.45, key: 3.6, hemi: 0.42, sky: 0xe4ecff, ground: 0x51607e, keyCol: 0xfff0dc, shadowR: 3});
key.position.set(-5.5, 8.5, 6.5); Object.assign(key.shadow.camera, {left: -4.6, right: 4.6, top: 4.6, bottom: -4.6, far: 30}); key.shadow.camera.updateProjectionMatrix();
// Hintergrund wie bei Stiltest 1 (Wunsch vom 11.12.2026): warmes Hellgrau mit radialem Verlauf
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.52, 60, w / 2, h * 0.52, h * 0.72);
  gr.addColorStop(0, '#f3f0ea'); gr.addColorStop(0.5, '#ddd7cc'); gr.addColorStop(1, '#a89f92'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
scene.background.colorSpace = THREE.SRGBColorSpace;
const sh = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({opacity: 0.2})); sh.rotation.x = -PI / 2; sh.position.y = -0.16; sh.receiveShadow = true; scene.add(sh);
const M = buildReichstag(scene), B = M.bounds;
let focus = null;
if (V === '1') {fitCam(cam, boxPts(B.x0, B.x1, -0.16, M.dome.y + M.dome.h, B.z0, B.z1), -14, 44, {x0: 25, x1: 1055, y0: 560, y1: 1420});
  if (!CLEAN) await overlay('light', '240,238,233');}
if (V === '2') {const h = M.hall; fitCam(cam, [...boxPts(-1.35, 1.35, 0, 0.85, h.z0 - 0.05, h.cz + 1.1), M.pinTop], -8, 50, {y0: 560, y1: 1380}); focus = M.pinTop;
  if (!CLEAN) await overlay('light', '240,238,233', {num: 'Ordnungsruf', small: 'Offizielle Rüge des Präsidiums, steht im Protokoll', sub: 'Wer im Bundestag beleidigt oder die Sitzung stört, bekommt vom Präsidium einen Ordnungsruf.'});}
if (V === '3') {fitCam(cam, [...boxPts(-1.2, 1.2, 0, M.dome.y + M.dome.h, M.BZ - 0.2, M.BZ + 1.0), V3(0, M.dome.y + M.dome.h, M.dome.z)], 14, 12, {y0: 600, y1: 1340});
  if (!CLEAN) await overlay('light', '240,238,233', {num: '135', small: 'Ordnungsrufe von 2021 bis 2025', sub: 'In der Wahlperiode danach waren es hundertfünfunddreißig, also fast dreimal so viele.'});}
if (Q.get('nodome')) M.dome.g.visible = false;
if (CLEAN) document.getElementById('ov').style.display = document.getElementById('shade').style.display = 'none';
const comp = new EffectComposer(renderer); comp.addPass(new RenderPass(scene, cam));
if (focus) {const fd = -focus.clone().applyMatrix4(cam.matrixWorldInverse).z; comp.addPass(new BokehPass(scene, cam, {focus: fd, aperture: 0.0005, maxblur: 0.004}));}
comp.addPass(new OutputPass()); comp.render(); window.ready = true;
