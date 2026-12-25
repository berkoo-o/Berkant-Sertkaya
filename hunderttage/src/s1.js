// Stil 1: weißes Architekturmodell aus Gips und Karton auf Birkensperrholz, helles Tageslicht, weiche Schatten.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, W, H, R, BLUE} from './common.js';
const A = BLUE ? 0x1f8fd6 : 0x8c857b, AS = BLUE ? '#1f8fd6' : '#8c857b';
await fontsReady();
import {buildHall} from './hc.js';
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.02, env: 0.55, key: 2.6, hemi: 0.75, ground: 0xb9b2a6, shadowR: 6});
document.body.style.background = 'radial-gradient(ellipse 110% 70% at 50% 48%,#f3f1ec 0%,#e4e0d8 55%,#cfc9bf 100%)';
key.position.set(-4, 8, 5); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4});
const plaster = (c = 0xf4f2ee, r = 0.9) => new THREE.MeshStandardMaterial({color: c, roughness: r});
const birch = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#e2cfae'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) {g.strokeStyle = `rgba(${150 + R() * 40},${110 + R() * 30},${70 + R() * 20},${0.06 + R() * 0.1})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (R() - 0.5) * 3); g.stroke();}});
const P = {
  base: new THREE.MeshStandardMaterial({map: birch, roughness: 0.75}), step: plaster(0xf2f0eb), desk: plaster(0xffffff, 0.85),
  seatA: plaster(A, BLUE ? 0.6 : 0.8), seatB: plaster(0xfbfaf7, 0.9), presid: plaster(0xeeebe5),
  boardFrame: plaster(0xffffff, 0.8), boardMat: t => new THREE.MeshStandardMaterial({map: t, roughness: 0.9}),
  boardC: {bg: '#fbfaf7', ink: '#2a2a30', box: '#4a4a52', line: 'rgba(0,0,0,.08)'},
  calBody: plaster(0xffffff), calMat: t => new THREE.MeshStandardMaterial({map: t, roughness: 0.9}), calC: {bg: '#fbfaf7', top: AS, topInk: '#ffffff', ink: '#2a2a30', ring: '#c9c3b8'},
  pen: new THREE.MeshStandardMaterial({color: 0xE01E2B, roughness: 0.4}), penTip: plaster(0x222222, 0.5), penCap: new THREE.MeshStandardMaterial({color: 0xE01E2B, roughness: 0.35}),
  labelCol: '#3a3a40', labelMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false})};
const hall = buildHall(scene, P);
// kleine Modellbäume aus Draht und Watte an den Ecken
for (const [x, z] of [[-2.45, 0.9], [2.45, 0.9], [-2.45, -3.3], [2.45, -3.3], [-2.15, -3.4], [2.2, 0.62]]) {
  const t = new THREE.Mesh(new THREE.IcosahedronGeometry(0.13, 1), plaster(0xf7f6f2, 1)); t.position.set(x, 0.24, z); t.castShadow = true; scene.add(t);
  const s = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.01, 0.12, 8), plaster(0xbfb8ac)); s.position.set(x, 0.06, z); scene.add(s);}
fitCam(cam, hall.pts, 0, 50);
await overlay('light', '240,238,233', {hl: BLUE ? '#1f8fd6' : ''});
renderer.render(scene, cam); window.ready = true;
