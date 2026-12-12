// Stil 6: Aufblasbar. Alles wirkt wie glänzende Luftkissen und Ballons in einem hellen Fotostudio mit nahtlosem Hintergrund.
// Die 39 Sitze sind sonnengelbe Kissen, die „100“ schwebt als Ballon an einer Schnur. Überschrift unten über dem Untertitel.
import {THREE, setup, fitCam, overlay, fontsReady, rbox, V3, PI, BLUE} from './common.js';
const A = BLUE ? 0x1a8fdc : 0xf29f25;
import {buildHall} from './hc.js';
import {FontLoader} from 'three/addons/loaders/FontLoader.js';
import {TextGeometry} from 'three/addons/geometries/TextGeometry.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 0.86, env: 0.45, key: 2.4, hemi: 0.45, sky: 0xfff8f0, ground: 0xa9bcd4, shadowR: 7});
document.body.style.background = BLUE ? 'radial-gradient(ellipse 120% 80% at 50% 36%,#f7f5f1 0%,#e9e6e0 50%,#cfcac1 100%)' : 'radial-gradient(ellipse 120% 80% at 50% 36%,#f6f1ea 0%,#dfe7f1 50%,#b4c7de 100%)';
key.position.set(-3, 9, 4); Object.assign(key.shadow.camera, {left: -4.5, right: 4.5, top: 4.5, bottom: -4.5});
const puff = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.12, sheen: 0.4, sheenColor: new THREE.Color(0xffffff), ...o});
const sh = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.ShadowMaterial({opacity: 0.22})); sh.rotation.x = -PI / 2; sh.position.set(0, 0, -1.2); sh.receiveShadow = true; scene.add(sh);
const P = {plinth: false, bevel: 0.022,
  step: puff(BLUE ? 0xf1eee9 : 0x9fc2e6), desk: puff(0xffffff), seatA: puff(A, {roughness: 0.26}), seatB: puff(0xffffff), presid: puff(0xffffff),
  chair: {seat: rbox(0.088, 0.04, 0.08, 0.019), back: rbox(0.088, 0.09, 0.032, 0.015)},
  boardFrame: puff(0xffffff), boardTilt: -0.28, boardMat: t => new THREE.MeshStandardMaterial({map: t, roughness: 0.55}),
  boardC: {bg: '#ffffff', ink: '#28303c', box: '#7f97b3', line: 'rgba(40,48,60,.08)'},
  calBody: puff(0xffffff), calMat: t => new THREE.MeshStandardMaterial({map: t, roughness: 0.6}), calC: {bg: '#ffffff', top: BLUE ? '#1a8fdc' : '#f29f25', topInk: '#ffffff', ink: '#28303c', ring: '#b8c6d8'},
  pen: puff(0xE01E2B, {roughness: 0.25}), penTip: puff(0x2a2a2a), penCap: puff(0xE01E2B, {roughness: 0.25}),
  labelCol: '#4a5566', labelMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false})};
const hall = buildHall(scene, P);
hall.cal.visible = false;
// Ballon-„100“ an einer Schnur, festgebunden an einem kleinen Gewicht dort, wo sonst der Kalender steht
const font = await new FontLoader().loadAsync('./node_modules/three/examples/fonts/helvetiker_bold.typeface.json');
const tg = new TextGeometry('100', {font, size: 0.5, depth: 0.16, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.09, bevelSize: 0.05, bevelSegments: 8});
tg.computeBoundingBox(); tg.translate(-(tg.boundingBox.max.x + tg.boundingBox.min.x) / 2, 0, 0);
const bal = new THREE.Mesh(tg, puff(BLUE ? 0x1a8fdc : 0x4f93d6, {roughness: 0.22, clearcoatRoughness: 0.06})); bal.position.set(-1.45, 1.05, -2.75); bal.rotation.set(0.06, 0.2, -0.05); scene.add(bal);
const anchor = V3(-1.35, 0.06, -2.4);
const wt = new THREE.Mesh(new THREE.SphereGeometry(0.075, 32, 16), puff(0xffffff)); wt.scale.y = 0.8; wt.position.copy(anchor); wt.castShadow = true; scene.add(wt);
const top = V3(-1.47, 1.03, -2.72), mid = V3(-1.32, 0.55, -2.5);
const str = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(anchor.clone().setY(0.12), mid, top), 40, 0.006, 6), new THREE.MeshStandardMaterial({color: 0x9aa6b6, roughness: 0.8})); scene.add(str);
const tagC = document.createElement('canvas'); tagC.width = 512; tagC.height = 128; const g = tagC.getContext('2d'); g.font = '600 64px "Inter Tight"'; g.fillStyle = '#4a5566'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TAGE', 256, 64);
const tt = new THREE.CanvasTexture(tagC); tt.colorSpace = THREE.SRGBColorSpace;
const tag = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.125), new THREE.MeshBasicMaterial({map: tt, transparent: true, depthWrite: false})); tag.position.set(-1.45, 0.88, -2.6); tag.rotation.set(-0.15, 0.2, 0); scene.add(tag);
for (const s of [hall.root]) s.traverse(o => {if (o.isMesh) {o.castShadow = true; o.receiveShadow = true;}});
const pts = [...hall.pts, V3(-1.95, 1.75, -2.75), V3(-0.95, 1.75, -2.75)];
fitCam(cam, pts, 0, 40, {x0: 55, x1: 1025, y0: 300, y1: 1060});
await overlay('light', '242,240,238', {layout: 'lay-bottom', kick: '100-TAGE-PLAN · SACHSEN-ANHALT', hl: BLUE ? '#1a8fdc' : ''});
renderer.render(scene, cam); window.ready = true;
