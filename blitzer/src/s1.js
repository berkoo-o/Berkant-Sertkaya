// Stil 1 „Knete“: die Blitzer-Straße aus Knete auf der lila Knetplatte (Kanal-Standard, kit/knete_kit.js).
import {THREE, PI, scene, renderer, cam, lightRig, tex, add, grp, rbox, clay, glass, PAL, decal, plinth, tree, fit, K as KF, makeCam, boxPts, mkCoin} from '../../kit/knete_kit.js';
import {overlay} from './ov.js';
import {buildStreet} from './street.js';
import {prismGeo, pyramidGeo, hexStr, glowSprite, RED, FRAME} from './common.js';
await overlay('');
const root = grp(scene);
const C = {grass: PAL.grass, walk: PAL.walk, road: PAL.street, line: 0xf6f4f8, pillar: 0xd9dbe6, dark: PAL.dark, glass: 0xcfe6ff, tire: 0x34344a, light: 0xfff2b8, tail: 0xf0a07a,
  skin: PAL.skin[0], carA: PAL.sky, carB: PAL.mint, carC: PAL.yellow, pole: 0x8a8ca0, ring: '#d9534f', house: [PAL.peach, PAL.lilac, PAL.apricot], roof: [0xa47ce0, 0x6f8fb0],
  win: '#5b5f86', winFrame: '#f6f4f8', rathaus: 0xf3ece0, rathausTrim: 0xffffff, rathausRoof: 0x58b48c, ink: '#3e3f5a', door: 0x8a5a3a, bush: 0x4fb07a, lamp: 0xfff2b8,
  pants: PAL.dark, shirt: PAL.pink, hair: 0x3b2a20, bike: PAL.yellow};
const K = {root: root, C, hex: hexStr, coinH: 0.02,
  G: (p, x, y, z, ry = 0) => grp(p, x, y, z, ry),
  base: (w, d) => plinth(root, w, d),
  box: (p, w, h, d, col, x, y0, z, o = {}) => add(p, rbox(w, h, d, o.r ?? 0.02), o.glass ? glass(col, 0.7) : clay(col, {bumpScale: h < 0.05 ? 1.0 : 2.0}), x, y0 + h / 2, z),
  cyl: (p, r, h, col, x, y0, z, o = {}) => {if (o.ring) {const m = add(p, new THREE.TorusGeometry(r, 0.009, 8, 24), clay(col), x, y0, z); return m;}
    const m = add(p, new THREE.CylinderGeometry(r, r, h, 20), clay(col), x, o.axis ? y0 : y0 + h / 2, z); if (o.axis === 'z') m.rotation.x = PI / 2; return m;},
  ball: (p, r, col, x, y, z, o = {}) => {const m = add(p, new THREE.IcosahedronGeometry(r, 3), clay(col), x, y, z); if (o.squash) m.scale.y = o.squash; return m;},
  prism: (p, w, h, d, col, x, y0, z, o = {}) => add(p, o.pyramid ? pyramidGeo(w, h) : prismGeo(w, h, d), clay(col), x, y0, z),
  plate: (p, w, h, draw, x, y, z, o = {}) => decal(p, w, h, tex(o.px || 512, Math.round((o.px || 512) * h / w), draw), x, y, z, {ry: o.ry}),
  tree: (p, x, z, s) => tree(p, x, z, s * 1.1, 0.03),
  coin: (p, x, y, z, o = {}) => {const m = mkCoin(p); m.scale.set(0.6, 0.6, 0.6); m.position.set(x, y + 0.01, z); if (o.lie) m.rotation.y = o.lie; return m;},
  flash: (p, x, y, z) => {const m = add(p, new THREE.CylinderGeometry(0.035, 0.035, 0.02, 20), clay(RED, {emissive: RED, emissiveIntensity: 0.9, bumpScale: 0.6}), x - 0.005, y, z); m.rotation.z = PI / 2;
    const s = glowSprite('255,30,45', 0.95, 1); s.position.set(x + 0.06, y, z + 0.05); p.add(s);
    const L = new THREE.PointLight(0xff2035, 4.5, 1.6, 1.4); L.position.set(x + 0.2, y - 0.1, z + 0.18); p.add(L);}};
buildStreet(K);
lightRig(0, 0, 3.2);
const f = fit(boxPts(...FRAME), +(new URLSearchParams(location.search).get('az') || 18), 30, {y0: 545, y1: 1365});
makeCam([KF(0, f), KF(1, f)])(0);
renderer.render(scene, cam); window.ready = true;
