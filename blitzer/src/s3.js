// Stil 3 „Filz“: alles aus Wollfilz mit Fasern, weichen Kanten und Ziernähten, wie ein Stop-Motion-Film. Bäume und Büsche sind Pompons.
import {THREE, PI, setup, fitCam, boxPts, rbox, canvasTex, glowSprite, FRAME, R, RED} from './common.js';
import {overlay} from './ov.js';
import {buildStreet} from './street.js';
import {makeK} from './kgen.js';
const BG = '233,224,210';
document.body.style.background = 'repeating-linear-gradient(0deg,rgba(120,100,80,.05) 0 2px,transparent 2px 5px), repeating-linear-gradient(90deg,rgba(120,100,80,.05) 0 2px,transparent 2px 5px), #e9e0d2';
await overlay('light', BG);
const {renderer, scene, cam} = setup({env: 0.3, key: 2.0, hemi: 0.8, shadowR: 6, exposure: 0.9, ground: 0xa08a70});
// Filzstruktur: feine Fasern als Farb- und Bump-Textur
const fuzz = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); g.lineCap = 'round';
  for (let i = 0; i < 14000; i++) {const x = R() * w, y = R() * h, a = R() * PI * 2, l = 3 + R() * 10; const v = R() < 0.55 ? 0 : 255; g.strokeStyle = `rgba(${v},${v},${v},${0.08 + R() * 0.12})`; g.lineWidth = 0.6 + R(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();}}, {rep: [3, 3]});
const fuzzB = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 12000; i++) {const x = R() * w, y = R() * h, a = R() * PI * 2, l = 2 + R() * 8, v = R() < 0.5 ? 40 : 220;
  g.strokeStyle = `rgba(${v},${v},${v},0.25)`; g.lineWidth = 0.8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();}}, {rep: [3, 3], data: 1});
const _m = {}; const felt = (c, rep = 1) => {const k = c + '_' + rep; if (_m[k]) return _m[k]; const a = fuzz.clone(), b = fuzzB.clone(); a.repeat.set(rep, rep); b.repeat.set(rep, rep); a.needsUpdate = b.needsUpdate = true;
  return (_m[k] = new THREE.MeshPhysicalMaterial({color: c, map: a, bumpMap: b, bumpScale: 4, roughness: 1, sheen: 1, sheenRoughness: 0.5, sheenColor: new THREE.Color(c).lerp(new THREE.Color(0xffffff), 0.5)}));};
// Ziernaht oben auf großen Flächen (gestrichelte Linie als transparente Textur)
function stitch(p, w, d, x, y, z, col = 'rgba(255,250,240,0.9)', front = 0) {const px = 220, cw = Math.round(px * w), ch = Math.round(px * d); if (cw > 2048 || ch > 2048) return;
  const t = canvasTex(cw, ch, (g, W2, H2) => {g.strokeStyle = col; g.lineWidth = 2.4; g.setLineDash([7, 6]); const m = 0.022 * px; g.beginPath(); g.roundRect(m, m, W2 - 2 * m, H2 - 2 * m, 8); g.stroke();});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 1, depthWrite: false})); if (front) m.position.set(x, y, z + 0.003); else {m.rotation.x = -PI / 2; m.position.set(x, y + 0.002, z);} m.receiveShadow = true; p.add(m);}
const C = {grass: 0x7fbf6a, walk: 0xe9dcc4, road: 0x6c6f7d, line: 0xfaf6ec, pillar: 0xd8d6d0, dark: 0x3b3a48, glass: 0xbfe0f0, tire: 0x34323a, light: 0xfff1b0, tail: 0xe8935a,
  skin: 0xf0c4a0, carA: 0x5b8ec9, carB: 0x8cc9a8, carC: 0xf2c75c, pole: 0x8b8c96, ring: '#cf4f48', house: [0xe8a07a, 0xc9b3e0, 0xf3d39a], roof: [0x9a6b8f, 0x5f7fa6],
  win: '#5a6a8a', winFrame: '#faf3e6', rathaus: 0xf3ead8, rathausTrim: 0xfbf6ec, rathausRoof: 0x6aa58a, ink: '#3b3a48', door: 0x8a5a3a, bush: 0x5fa85a, lamp: 0xfff1b0,
  pants: 0x46507a, shirt: 0xe58aa6, hair: 0x5a3a28, bike: 0xf2c75c};
const K = makeK(scene, {C, round: 2.2, coinH: 0.022,
  mat: (c, o = {}) => felt(c, Math.max(1, Math.round(Math.max(o.w || 0.2, o.d || 0.2) * 4))), glass: c => new THREE.MeshStandardMaterial({color: c, roughness: 0.25, transparent: true, opacity: 0.85}),
  plateMat: t => new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 1, bumpMap: fuzzB, bumpScale: 1.2}),
  afterBox: (K, p, m, w, h, d, col, x, y0, z, o) => {if (o.glass) return; if (w > 0.12 && d > 0.1) stitch(p, w, d, x, y0 + h, z);
    if (h > 0.08 && w > 0.1) {const f = stitch(p, w, h, x, y0 + h / 2, z + d / 2, 'rgba(255,250,240,0.85)', 1);}},
  base: (K, w, d) => {K.add(K.root, rbox(w + 0.12, 0.12, d + 0.12, 0.05), felt(0x9a7bb8), 0, -0.06, 0); stitch(K.root, w + 0.12, d + 0.12, 0, 0.0, 0, 'rgba(250,240,255,0.85)');},
  tree: (K, p, x, z, s) => {K.add(p, new THREE.CylinderGeometry(0.028 * s, 0.034 * s, 0.16 * s, 14), felt(0x9a6a48), x, 0.03 + 0.08 * s, z);
    const crown = [[0, 0.27, 0, 0.14], [0.07, 0.36, 0.02, 0.1], [-0.06, 0.34, -0.03, 0.095]];
    for (const [dx, dy, dz, r] of crown) K.add(p, new THREE.IcosahedronGeometry(r * s, 4), felt([0x5fa85a, 0x78bd62, 0x4f9a5e][Math.floor(R() * 3)]), x + dx * s, 0.03 + dy * s, z + dz * s);},
  coin: (K, p, x, y, z, o) => {const m = K.add(p, new THREE.CylinderGeometry(0.048, 0.048, 0.02, 28), felt(0xe9b83e), x, y + 0.01, z);
    return m;},
  flash: (K, p, x, y, z) => {// roter Filzstern mit Strahlen, der aus dem Blitzfenster kommt
    const s = new THREE.Shape(); const n = 9; for (let i = 0; i <= 2 * n; i++) {const a = i / (2 * n) * PI * 2, r = i % 2 ? 0.075 : 0.17; const px = Math.cos(a) * r, py = Math.sin(a) * r; i ? s.lineTo(px, py) : s.moveTo(px, py);}
    const g = new THREE.ExtrudeGeometry(s, {depth: 0.02, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 2});
    const m = K.add(p, g, new THREE.MeshPhysicalMaterial({color: RED, map: fuzz, bumpMap: fuzzB, bumpScale: 2, roughness: 1, sheen: 1, sheenColor: new THREE.Color(0xff8090), emissive: RED, emissiveIntensity: 0.35}), x + 0.02, y, z + 0.02); m.rotation.y = PI / 2 - 0.35;
    const L = new THREE.PointLight(0xff2035, 3.5, 1.5, 1.4); L.position.set(x + 0.22, y - 0.05, z + 0.2); p.add(L);}});
buildStreet(K);
fitCam(cam, boxPts(...FRAME), 18, 30, {y0: 545, y1: 1365});
renderer.render(scene, cam); window.ready = true;
