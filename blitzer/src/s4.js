// Stil 4 „Comic“: flache Toon-Farben mit dicken schwarzen Konturen, Rasterpunkte im Hintergrund, der rote Blitz als Comic-Explosion „BLITZ!“ mit Speedlines.
import {THREE, PI, setup, fitCam, boxPts, rbox, canvasTex, FRAME, R, RED, T} from './common.js';
import {mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
import {overlay} from './ov.js';
import {buildStreet} from './street.js';
import {makeK} from './kgen.js';
const BG = '255,238,190';
document.body.style.background = 'radial-gradient(circle,rgba(160,90,20,.13) 2px,transparent 2.4px) 0 0/16px 16px, radial-gradient(ellipse 90% 60% at 50% 50%,#fff8e0 0%,#ffe6a6 70%,#ffd682 100%)';
await overlay('light', BG);
const {renderer, scene, cam, key, hemi} = setup({env: 0, key: 2.6, hemi: 1.1, shadowR: 1, tone: THREE.NoToneMapping, sky: 0xffffff, ground: 0xb0a090});
const grad = canvasTex(4, 1, (g) => {for (const [i, v] of [[0, 120], [1, 185], [2, 255], [3, 255]]) {g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(i, 0, 1, 1);}}, {nearest: 1, data: 1});
const _m = {}; const toon = c => _m[c] || (_m[c] = new THREE.MeshToonMaterial({color: c, gradientMap: grad}));
const ink = new THREE.ShaderMaterial({side: THREE.BackSide, uniforms: {t: {value: 0.012}}, vertexShader: 'uniform float t; void main(){ vec3 p = position + normal * t; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }', fragmentShader: 'void main(){ gl_FragColor = vec4(0.09,0.08,0.11,1.0); }'});
function outline(o) {if (!o.isMesh || o.userData.noInk) return; const g = o.geometry.clone(); for (const k of Object.keys(g.attributes)) if (k !== 'position') g.deleteAttribute(k);
  const mg = mergeVertices(g, 1e-4); mg.computeVertexNormals(); const l = new THREE.Mesh(mg, ink); l.userData.noInk = true; o.add(l);}
const C = {grass: 0x7ccf5a, walk: 0xf3e4c4, road: 0x5c6274, line: 0xffffff, pillar: 0xe8eaf0, dark: 0x2c2f3a, glass: 0x9fd8ff, tire: 0x26262e, light: 0xfff07a, tail: 0xff9a3c,
  skin: 0xffcf9e, carA: 0x2f86ff, carB: 0x3cc98a, carC: 0xffc52e, pole: 0x8a8f9c, ring: '#e5463e', house: [0xff9f5a, 0xb48cff, 0xffd45c], roof: [0x7a4fd0, 0x2f6fd0],
  win: '#2f5fb0', winFrame: '#ffffff', rathaus: 0xfff3dc, rathausTrim: 0xffffff, rathausRoof: 0x2fae7c, ink: '#1a1a22', door: 0x9a5a2a, bush: 0x3aa84a, lamp: 0xfff07a,
  pants: 0x2f4f9f, shirt: 0xff6fa0, hair: 0x3a2a1a, bike: 0xffc52e};
const K = makeK(scene, {C, round: 1.2, coinH: 0.022, onMesh: outline,
  mat: c => toon(c), glass: c => toon(c),
  plateMat: t => new THREE.MeshBasicMaterial({map: t, transparent: true}),
  base: (K, w, d) => K.add(K.root, rbox(w + 0.12, 0.14, d + 0.12, 0.04), toon(0xff7a59), 0, -0.07, 0),
  tree: (K, p, x, z, s) => {K.add(p, new THREE.CylinderGeometry(0.026 * s, 0.032 * s, 0.16 * s, 12), toon(0xa0622e), x, 0.03 + 0.08 * s, z); K.add(p, new THREE.IcosahedronGeometry(0.15 * s, 3), toon(0x46b84e), x, 0.03 + 0.29 * s, z);},
  coin: (K, p, x, y, z) => K.add(p, new THREE.CylinderGeometry(0.048, 0.048, 0.02, 24), toon(0xffc21a), x, y + 0.01, z),
  flash: (K, p, x, y, z) => {const L = new THREE.PointLight(0xff2035, 3.0, 1.5, 1.4); L.position.set(x + 0.2, y - 0.05, z + 0.2); p.add(L);}});
buildStreet(K);
fitCam(cam, boxPts(...FRAME), 18, 30, {y0: 545, y1: 1365});
// Comic-Explosion am Blitzfenster, zur Kamera gedreht
{const s = new THREE.Shape(), n = 12; for (let i = 0; i <= 2 * n; i++) {const a = i / (2 * n) * PI * 2 + 0.1, r = (i % 2 ? 0.12 : 0.21) * (0.85 + 0.3 * R()); const px = Math.cos(a) * r * 1.25, py = Math.sin(a) * r; i ? s.lineTo(px, py) : s.moveTo(px, py);}
  const G = new THREE.Group(); G.position.set(-0.29, 0.55, -0.34); G.scale.setScalar(0.82); scene.add(G); G.lookAt(cam.position);
  const outer = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({color: 0x17141c})); outer.scale.setScalar(1.08); outer.position.z = -0.004; G.add(outer);
  G.add(new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({color: RED})));
  const inner = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({color: 0xffe14a})); inner.scale.setScalar(0.62); inner.position.z = 0.003; G.add(inner);
  const t = canvasTex(512, 256, (g, w, h) => {g.font = '800 150px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 22; g.strokeStyle = '#17141c'; g.lineJoin = 'round'; g.strokeText('BLITZ!', w / 2, h / 2 + 6); g.fillStyle = '#ffffff'; g.fillText('BLITZ!', w / 2, h / 2 + 6);});
  const tx = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.15), new THREE.MeshBasicMaterial({map: t, transparent: true})); tx.position.z = 0.006; tx.rotation.z = 0.12; G.add(tx);}
// Speedlines hinter dem geblitzten Auto (es fährt nach links)
for (const [y, l, dz] of [[0.1, 0.26, -0.06], [0.16, 0.34, 0.0], [0.22, 0.22, -0.03], [0.07, 0.18, 0.05]]) {const m = new THREE.Mesh(rbox(l, 0.012, 0.012, 0.005), new THREE.MeshBasicMaterial({color: 0x17141c})); m.position.set(0.36 + l / 2 + R() * 0.05, y, -0.15 + dz); scene.add(m);}
renderer.render(scene, cam); window.ready = true;
