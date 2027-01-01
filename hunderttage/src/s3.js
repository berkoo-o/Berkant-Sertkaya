// Stil 3: Schweizer Infografik. Fast orthografische Kamera, Papierboden mit feinem Raster, nur Schwarz, Warmgrau und Senfgelb, klare Schatten.
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, W, H, PI} from './common.js';
import {buildHall, seatList, ROWS, R0, DR} from './hc.js';
await fontsReady();
const PAPER = '#EEE9DF', INK = '#1D1D21', MUST = '#E9B21C', GREY = '#CFC8BA';
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, env: 0, key: 1.9, hemi: 1.55, sky: 0xffffff, ground: 0xd8d0c2, shadowR: 2.5, keyCol: 0xffffff});
document.body.style.background = PAPER; cam.fov = 11; cam.near = 12; cam.far = 300; cam.updateProjectionMatrix();
key.position.set(-5, 9, 3.5); Object.assign(key.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5});
const flat = c => new THREE.MeshStandardMaterial({color: c, roughness: 1, metalness: 0});
const gridT = canvasTex(2048, 2048, (g, w, h) => {g.fillStyle = PAPER; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(29,29,33,.09)'; g.lineWidth = 2;
  for (let i = 0; i <= 32; i++) {g.beginPath(); g.moveTo(i * w / 32, 0); g.lineTo(i * w / 32, h); g.stroke(); g.beginPath(); g.moveTo(0, i * h / 32); g.lineTo(w, i * h / 32); g.stroke();}});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), new THREE.MeshStandardMaterial({map: gridT, roughness: 1})); floor.rotation.x = -PI / 2; floor.position.set(0, 0, -1.2); floor.receiveShadow = true; scene.add(floor);
const P = {plinth: false, faceShadow: false,
  base: flat(0xffffff), step: flat(0xF7F4EE), desk: flat(0xA89F90), seatA: flat(0x1D1D21), seatB: flat(0xCFC8BA), presid: flat(0xE9B21C),
  boardFrame: flat(0xF7F4EE), boardMat: t => new THREE.MeshStandardMaterial({map: t, roughness: 1}), boardTilt: -0.42,
  boardC: {bg: '#F7F4EE', head: INK, headInk: '#F7F4EE', ink: INK, box: INK, line: 'rgba(29,29,33,.12)'},
  calBody: flat(0xF7F4EE), calMat: t => new THREE.MeshStandardMaterial({map: t, roughness: 1}), calTilt: -0.4,
  calC: {bg: '#F7F4EE', top: MUST, topInk: INK, ink: INK, ring: INK},
  pen: flat(0xE01E2B), penTip: flat(0x1D1D21), labelCol: INK, labelMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true, depthWrite: false})};
const hall = buildHall(scene, P);
// Grafische Elemente: gelbe Halbscheibe im Innenraum, schwarzer Außenbogen, Markierung der Mehrheit bei Sitz 42
const half = new THREE.Mesh(new THREE.CircleGeometry(R0 - 0.2, 96, 0, PI), flat(0xE9B21C)); half.rotation.x = -PI / 2; half.position.y = 0.003; half.receiveShadow = true; scene.add(half);
const rOut = R0 + (ROWS.length - 1) * DR + 0.2;
const arc = new THREE.Mesh(new THREE.RingGeometry(rOut, rOut + 0.018, 160, 1, 0, PI), flat(0x1D1D21)); arc.rotation.x = -PI / 2; arc.position.y = 0.003; scene.add(arc);
const sorted = seatList().sort((p, q) => p.a - q.a), aM = (sorted[41].a + sorted[42].a) / 2;
const mk = new THREE.Mesh(new THREE.PlaneGeometry(0.02, rOut + 0.35 - (R0 - 0.2)), flat(0x1D1D21));
mk.rotation.x = -PI / 2; mk.rotation.z = aM - PI / 2; const rm = (rOut + 0.35 + R0 - 0.2) / 2; mk.position.set(rm * Math.cos(aM), 0.004, -rm * Math.sin(aM)); scene.add(mk);
// Pfeiler der Markierung mit Schild „Mehrheit ab 42“
const tagT = canvasTex(1024, 256, (g, w, h) => {g.fillStyle = INK; g.fillRect(0, 0, w, h); T(g, 'Mehrheit ab 42', w / 2, h / 2 + 4, '800 120px "Inter Tight"', '#F7F4EE');});
const rt = rOut + 0.42, tag = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.25), new THREE.MeshBasicMaterial({map: tagT}));
tag.position.set(rt * Math.cos(aM), 0.62, -rt * Math.sin(aM)); scene.add(tag);
const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.5, 8), flat(0x1D1D21)); pole.position.set(rt * Math.cos(aM), 0.25, -rt * Math.sin(aM)); pole.castShadow = true; scene.add(pole);
fitCam(cam, hall.pts, 0, 48);
tag.quaternion.copy(cam.quaternion);
await overlay('light', '238,233,223');
renderer.render(scene, cam); window.ready = true;
