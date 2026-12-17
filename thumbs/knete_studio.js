// Knete-Motive für die Thumbnails (Wunsch des Nutzers 22.11.2026: „mach alle in Knete oder Wem-gehört-Deutschland-Stil“).
// Jedes Video bekommt ein eigenes kleines Knetmodell auf der lila Knetplatte aus „Wem gehört Deutschland?“, mit denselben Pastellfarben,
// derselben Knete-Struktur und demselben weichen Licht. Rot bleibt dem roten Faden des jeweiligen Videos vorbehalten.
// Aufruf: knete.html?m=<name>   (transparenter Hintergrund; node thumbs/knete_render.mjs rendert alle nach thumbs/motive_knete/)
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {TTFLoader} from 'three/addons/loaders/TTFLoader.js';
import {FontLoader} from 'three/addons/loaders/FontLoader.js';
import {TextGeometry} from 'three/addons/geometries/TextGeometry.js';

await Promise.all(['800 90px "Inter Tight"', '600 40px Poppins'].map(f => document.fonts.load(f)));
const Q = new URLSearchParams(location.search), MOT = Q.get('m') || 'gesetze';
const W = 1080, H = 1920, RED = 0xE01E2B, PI = Math.PI;
let seed = 23; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(+(Q.get('pr') || 1)); renderer.setSize(W, H); renderer.setClearColor(0x000000, 0); document.body.appendChild(renderer.domElement);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.4;
const cam = new THREE.PerspectiveCamera(24, W / H, 0.05, 80);
const S = new THREE.Group(); scene.add(S);

// ------------------------------------------------------------------ helpers (same clay recipe as vermoegen/src/knete.js)
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const rbox = (w, h, d, r = 0.05) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)));
const clayBump = tex(512, 512, (g, w, h) => {g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2600; i++) {const x = R() * w, y = R() * h, r = 2 + R() * 12; const gr = g.createRadialGradient(x, y, 0, x, y, r); const v = R() < 0.5 ? 255 : 0;
    gr.addColorStop(0, `rgba(${v},${v},${v},0.09)`); gr.addColorStop(1, 'rgba(128,128,128,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);}
  g.lineWidth = 1.2; for (let i = 0; i < 40; i++) {const x = R() * w, y = R() * h; g.strokeStyle = 'rgba(70,70,70,0.10)'; for (let k = 0; k < 6; k++) {g.beginPath(); g.arc(x, y, 5 + k * 3.5, R() * 3, R() * 3 + 2.5); g.stroke();}}});
clayBump.wrapS = clayBump.wrapT = THREE.RepeatWrapping; clayBump.colorSpace = THREE.NoColorSpace;
const clay = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.93, bumpMap: clayBump, bumpScale: 2.2, ...o});
const redClay = () => clay(RED, {bumpScale: 1.3, emissive: RED, emissiveIntensity: 0.14});
const glass = (c = 0xcfe6ff, op = 0.38) => new THREE.MeshStandardMaterial({color: c, roughness: 0.12, metalness: 0.05, transparent: true, opacity: op, depthWrite: false});
const PAL = {grass: 0x8fd18a, street: 0x6b6f86, walk: 0xf3e3c8, cream: 0xf3ece0, white: 0xf6f4f8, dark: 0x3e3f5a, ink: '#2b2b38',
  peach: 0xf6b38f, sky: 0x9cc8f2, yellow: 0xf7dd7c, lilac: 0xc4a8f0, mint: 0x9fe0c6, pink: 0xf2a7c3, apricot: 0xffd2a6, sage: 0xb8d8a0, purple: 0x8f74d6, deep: 0x5b4a9a,
  tree: [0x5fc46a, 0x4fb07a, 0x7fcf5a], hair: [0x3b2a20, 0x8a5a3a, 0xd9a441, 0x2b2b33, 0x6b4a2a, 0xc9c3b8]};
const face = (x, z, tx, tz) => Math.atan2(tx - x, tz - z);
const BODY = [0x5b8ef0, 0xf2a7c3, 0x9fe0c6, 0xf7dd7c, 0xa47ce0, 0xf6b38f, 0x6f8fb0, 0x58b48c, 0xffd2a6];
// a flat picture on a face (labels, screens, number plates): transparent canvas, slightly in front of the face
function decal(par, w, h, t, x, y, z, o = {}) {const m = new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: o.rough ?? 0.85, bumpMap: clayBump, bumpScale: o.bump ?? 0.5,
    emissive: o.glow ? 0xffffff : 0x000000, emissiveMap: o.glow ? t : null, emissiveIntensity: o.glow || 0});
  const p = add(par, new THREE.PlaneGeometry(w, h), m, x, y, z); p.castShadow = false; if (o.ry) p.rotation.y = o.ry; if (o.rx) p.rotation.x = o.rx; return p;}
const FONT = new FontLoader().parse(new TTFLoader().parse(await (await fetch('node_modules/@fontsource/inter-tight/files/inter-tight-latin-800-normal.woff')).arrayBuffer()));
function text3d(par, s, size, depth, m) {const g = new TextGeometry(s, {font: FONT, size, depth, curveSegments: 10, bevelEnabled: true, bevelThickness: depth * 0.25, bevelSize: size * 0.02, bevelSegments: 3});
  g.computeBoundingBox(); const b = g.boundingBox; g.translate(-(b.min.x + b.max.x) / 2, -(b.min.y + b.max.y) / 2, -(b.min.z + b.max.z) / 2); return add(par, g, m);}
// the purple clay plate with the cream top (like „Wem gehört Deutschland?“), small bushes in the chosen corners
function plinth(w, d, bush = [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {add(S, rbox(w, 0.3, d, 0.12), clay(PAL.purple, {bumpScale: 1.4}), 0, -0.17, 0);
  add(S, rbox(w - 0.12, 0.05, d - 0.12, 0.03), clay(PAL.walk), 0, -0.025, 0);
  for (const [sx, sz] of bush) {const b = add(S, new THREE.IcosahedronGeometry(0.11, 2), clay(PAL.tree[Math.floor(R() * 3)]), sx * (w / 2 - 0.19), 0.07, sz * (d / 2 - 0.19)); b.scale.y = 0.75;}}
function person(par, x, z, o = {}) {const G = grp(par, x, o.y || 0, z, o.ry || 0); G.scale.setScalar(o.s || 1);
  const body = clay(o.body ?? BODY[Math.floor(R() * BODY.length)]), leg = clay(o.leg ?? PAL.dark), skin = clay(o.skin ?? 0xf3c9a5);
  for (const sx of [-1, 1]) add(G, new THREE.CylinderGeometry(0.039, 0.036, 0.18, 14), leg, sx * 0.036, 0.09, 0);
  add(G, new THREE.CapsuleGeometry(0.09, 0.135, 6, 16), body, 0, 0.3, 0);
  for (const sx of [-1, 1]) {if ((o.up || []).includes(sx)) {const a = add(G, new THREE.CapsuleGeometry(0.0204, 0.11, 4, 10), body, sx * 0.105, 0.44, 0.01); a.rotation.z = -sx * 0.28; continue;}
    const a = add(G, new THREE.CapsuleGeometry(0.0204, 0.09, 4, 10), body, sx * 0.0945, 0.294, 0); a.rotation.z = -sx * 0.1;}
  add(G, new THREE.SphereGeometry(0.072, 20, 16), skin, 0, 0.495, 0);
  for (const sx of [-1, 1]) add(G, new THREE.SphereGeometry(0.0102, 8, 6), clay(0x22222a, {bumpScale: 0}), sx * 0.0255, 0.504, 0.0645).castShadow = false;
  if (o.helmet) {add(G, new THREE.SphereGeometry(0.082, 18, 10, 0, PI * 2, 0, PI * 0.5), clay(o.helmet), 0, 0.51, 0); add(G, new THREE.CylinderGeometry(0.098, 0.098, 0.01, 24), clay(o.helmet), 0, 0.512, 0.004);}
  else add(G, new THREE.SphereGeometry(0.0765, 18, 10, 0, PI * 2, 0, PI * 0.42), clay(o.hair ?? PAL.hair[Math.floor(R() * PAL.hair.length)]), 0, 0.504, -0.006);
  if (o.pack) add(G, rbox(0.12, 0.14, 0.06, 0.02), clay(o.pack), 0, 0.32, -0.11);
  return G;}
function tree(par, x, z, s = 1, y = 0) {const T = grp(par, x, y, z); T.scale.setScalar(s);
  add(T, new THREE.CylinderGeometry(0.02, 0.026, 0.14, 10), clay(0xa0704a), 0, 0.07, 0);
  add(T, new THREE.IcosahedronGeometry(0.15, 2), clay(PAL.tree[Math.floor(R() * 3)]), 0, 0.27, 0); if (R() < 0.6) add(T, new THREE.IcosahedronGeometry(0.1, 2), clay(PAL.tree[Math.floor(R() * 3)]), 0.06, 0.4, 0.02); return T;}
function car(par, x, z, c, ry = 0, s = 1, y = 0) {const C = grp(par, x, y + 0.022 * s, z, ry); C.scale.setScalar(s); const m = clay(c);
  add(C, rbox(0.34, 0.08, 0.16, 0.035), m, 0, 0.06, 0); add(C, rbox(0.2, 0.07, 0.15, 0.03), m, -0.02, 0.13, 0);
  for (const sx of [-1, 1]) add(C, rbox(0.004, 0.045, 0.12, 0.002), clay(0xdff0ff, {roughness: 0.3, bumpScale: 0}), -0.02 + sx * 0.1005, 0.13, 0);
  for (const [wx, wz] of [[-0.11, 0.08], [0.11, 0.08], [-0.11, -0.08], [0.11, -0.08]]) add(C, new THREE.CylinderGeometry(0.03, 0.03, 0.025, 14).rotateX(PI / 2), clay(PAL.dark), wx, 0.03, wz);
  return C;}
function house(par, x, z, c, roof, w = 0.42, h = 0.36, ry = 0) {const G = grp(par, x, 0, z, ry);
  const wt = tex(256, 256, (g, ww, hh) => {g.fillStyle = '#' + new THREE.Color(c).getHexString(); g.fillRect(0, 0, ww, hh); g.fillStyle = '#5b5a8a';
    for (const [px, py] of [[0.2, 0.25], [0.6, 0.25], [0.2, 0.6], [0.6, 0.6]]) {g.beginPath(); g.roundRect(px * ww, py * hh, ww * 0.2, hh * 0.2, 6); g.fill();}});
  const wm = clay(0xffffff, {map: wt}), pm = clay(c);
  add(G, rbox(w, h, w, 0.05), [wm, wm, pm, pm, wm, wm], 0, h / 2, 0);
  const r = new THREE.Shape(); r.moveTo(-w / 2 - 0.03, 0); r.lineTo(w / 2 + 0.03, 0); r.lineTo(0, w * 0.4); r.closePath();
  const g = new THREE.ExtrudeGeometry(r, {depth: w + 0.04, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 3}); g.translate(0, 0, -(w + 0.04) / 2);
  add(G, g, clay(roof), 0, h, 0); return G;}
const coinTopT = tex(256, 256, (g, w, h) => {g.fillStyle = '#f4c34f'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d99a2b'; g.lineWidth = 14; g.beginPath(); g.arc(w / 2, h / 2, w * 0.4, 0, 7); g.stroke();
  g.fillStyle = '#d6952a'; g.font = '800 140px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('€', w / 2 - 4, h / 2 + 6);});
const coinSideM = clay(0xe2a632, {roughness: 0.5, metalness: 0.25, bumpScale: 0.8}), coinTopM = new THREE.MeshStandardMaterial({map: coinTopT, roughness: 0.45, metalness: 0.25, bumpMap: clayBump, bumpScale: 0.6});
const CR = 0.085, CH = 0.034, coinGeo = new THREE.CylinderGeometry(CR, CR, CH, 36);
function coins(par, x, z, n, y = 0) {for (let i = 0; i < n; i++) {const m = add(par, coinGeo, [coinSideM, coinTopM, coinTopM], x + (R() - 0.5) * 0.012, y + CH * (i + 0.5), z + (R() - 0.5) * 0.012); m.rotation.y = R() * 6;}}
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
// a tube that lies on the ground (and on hills): xz points, height from a surface function
function groundTube(pts, surf, r, m, lift = 0.0) {const P = pts.map(([x, z, y]) => new THREE.Vector3(x, y ?? (surf(x, z) + r * 0.7 + lift), z));
  const cv = new THREE.CatmullRomCurve3(P); const fine = cv.getSpacedPoints(160).map(p => (p.y = Math.max(p.y, surf(p.x, p.z) + r * 0.7 + lift), p));
  return add(S, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(fine), 240, r, 10), m);}
// a license plate texture (EU strip, letters, two small seals)
function plateTex(city, rest, redCity = false) {return tex(1040, 232, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 26); g.fill();
  g.lineWidth = 9; g.strokeStyle = '#2b2b38'; g.beginPath(); g.roundRect(14, 14, w - 28, h - 28, 20); g.stroke();
  g.fillStyle = '#3b5fc6'; g.beginPath(); g.roundRect(18, 18, 108, h - 36, [16, 0, 0, 16]); g.fill();
  for (let k = 0; k < 12; k++) {const a = k / 12 * PI * 2; g.fillStyle = '#f7d54a'; g.beginPath(); g.arc(72 + Math.cos(a) * 28, 78 + Math.sin(a) * 28, 5, 0, 7); g.fill();}
  T2(g, 'D', 72, 165, '800 58px "Inter Tight"', '#fff');
  g.font = '800 150px "Inter Tight"'; const cw = g.measureText(city).width; T2(g, city, 160, h / 2 + 6, '800 150px "Inter Tight"', redCity ? '#E01E2B' : '#2b2b38', 'left');
  const sx = 160 + cw + 52; for (const [yy, c] of [[82, '#9cc8f2'], [150, '#8fd18a']]) {g.fillStyle = c; g.beginPath(); g.arc(sx, yy, 26, 0, 7); g.fill(); g.strokeStyle = '#2b2b38'; g.lineWidth = 3; g.stroke();}
  T2(g, rest, sx + 52, h / 2 + 6, '800 150px "Inter Tight"', '#2b2b38', 'left');});}

// ------------------------------------------------------------------ the motifs
const MOTIFS = {};
let VIEW = {az: -0.32, el: 0.4, fov: 24};

MOTIFS.gesetze = () => {   // five podiums 5 → 1 with the five laws (without the red §, Wunsch des Nutzers)
  plinth(4.15, 1.95, [[-1, -1], [1, 1]]);
  const cols = [PAL.mint, PAL.sky, PAL.yellow, PAL.lilac, PAL.peach], hs = [0.42, 0.56, 0.7, 0.84, 1.0], labs = ['WEHRDIENST', 'AGRARDIESEL', 'HEIZUNGSGESETZ', 'CORONA-REGELN', 'HARTZ IV'];
  const P = hs.map((h, i) => {const G = grp(S, -1.5 + i * 0.75, 0, 0.18 - i * 0.09); add(G, rbox(0.66, h, 0.66, 0.07), clay(cols[i]), 0, h / 2, 0);
    const fh = h - 0.12, t = tex(512, Math.round(512 * fh / 0.54), (g, w, hh) => {T2(g, String(5 - i), w / 2, hh * 0.42, `800 ${Math.min(330, hh * 0.6)}px "Inter Tight"`, PAL.ink);
      g.fillStyle = 'rgba(255,255,255,0.88)'; g.beginPath(); g.roundRect(34, hh - 118, w - 68, 80, 32); g.fill(); T2(g, labs[i], w / 2, hh - 76, `800 ${labs[i].length > 12 ? 40 : 50}px "Inter Tight"`, PAL.ink);});
    decal(G, 0.54, fh, t, 0, h / 2, 0.332); return G;});
  // 5 Wehrdienst: a soldier with helmet and backpack
  person(P[0], 0, 0, {y: hs[0], body: 0x7d8a55, leg: 0x5a6340, helmet: 0x6b7848, pack: 0x5a6340, ry: 0.25, s: 1.05});
  // 4 Agrardiesel: a tractor with a puff of smoke
  {const T = grp(P[1], 0.02, hs[1], 0.02, 0.55); const gm = clay(0x58b48c);
    add(T, rbox(0.42, 0.1, 0.18, 0.03), gm, 0.02, 0.12, 0); add(T, rbox(0.2, 0.12, 0.16, 0.04), gm, 0.12, 0.22, 0);
    add(T, rbox(0.18, 0.2, 0.2, 0.03), clay(0xcfe6f7, {roughness: 0.4, bumpScale: 0.5}), -0.08, 0.31, 0); add(T, rbox(0.23, 0.035, 0.24, 0.015), gm, -0.08, 0.425, 0);
    for (const sz of [-1, 1]) {add(T, new THREE.CylinderGeometry(0.11, 0.11, 0.07, 24).rotateX(PI / 2), clay(PAL.dark), -0.09, 0.11, sz * 0.135); add(T, new THREE.CylinderGeometry(0.05, 0.05, 0.075, 16).rotateX(PI / 2), clay(PAL.yellow), -0.09, 0.11, sz * 0.137);
      add(T, new THREE.CylinderGeometry(0.065, 0.065, 0.05, 20).rotateX(PI / 2), clay(PAL.dark), 0.15, 0.065, sz * 0.11); add(T, new THREE.CylinderGeometry(0.03, 0.03, 0.055, 12).rotateX(PI / 2), clay(PAL.yellow), 0.15, 0.065, sz * 0.112);}
    add(T, new THREE.CylinderGeometry(0.013, 0.013, 0.15, 10), clay(PAL.dark), 0.17, 0.34, -0.05);
    [[0.18, 0.46, 0.04], [0.15, 0.55, 0.055], [0.1, 0.66, 0.07]].forEach(([x, y, r]) => add(T, new THREE.SphereGeometry(r, 16, 12), clay(0xeceaf2, {bumpScale: 1}), x, y, -0.05));}
  // 3 Heizungsgesetz: a heat pump
  {const Hp = grp(P[2], 0, hs[2], 0.02, 0.3);
    for (const sx of [-1, 1]) add(Hp, rbox(0.08, 0.04, 0.2, 0.015), clay(PAL.dark), sx * 0.15, 0.02, 0);
    add(Hp, rbox(0.48, 0.34, 0.22, 0.05), clay(PAL.white), 0, 0.21, 0);
    add(Hp, new THREE.CylinderGeometry(0.12, 0.12, 0.02, 32).rotateX(PI / 2), clay(0x5d5f7a), -0.08, 0.21, 0.11);
    for (const r of [0.12, 0.075]) add(Hp, new THREE.TorusGeometry(r, 0.01, 8, 32), clay(0xdedbe6), -0.08, 0.21, 0.122);
    for (let k = 0; k < 3; k++) {const b = add(Hp, rbox(0.1, 0.035, 0.01, 0.01), clay(0xdedbe6), -0.08, 0.21, 0.125); b.rotation.z = k * 2.09; b.geometry.translate(0.05, 0, 0);}
    for (let k = 0; k < 4; k++) add(Hp, rbox(0.12, 0.014, 0.01, 0.005), clay(0xc9c5d4), 0.15, 0.13 + k * 0.05, 0.111);}
  // 2 Corona-Regeln: a face mask leaning on a little stand
  {add(P[3], rbox(0.16, 0.13, 0.1, 0.03), clay(PAL.cream), 0, hs[3] + 0.065, -0.08);
    const Mk = grp(P[3], 0, hs[3] + 0.108, 0.03); Mk.rotation.set(-0.38, 0.2, 0);
    add(Mk, rbox(0.36, 0.21, 0.05, 0.045), clay(0x9cd7e8, {bumpScale: 1.4}), 0, 0, 0);
    for (const y of [-0.05, 0, 0.05]) add(Mk, rbox(0.33, 0.012, 0.016, 0.005), clay(0x82bfd4), 0, y, 0.027);
    for (const sx of [-1, 1]) {const l = add(Mk, new THREE.TorusGeometry(0.065, 0.009, 6, 22), clay(PAL.white), sx * 0.2, 0, -0.005); l.scale.x = 0.75;}}
  // 1 Hartz IV: a clipboard with a letter from the job centre
  {add(P[4], rbox(0.2, 0.15, 0.1, 0.03), clay(PAL.cream), 0, hs[4] + 0.075, -0.07);
    const Cb = grp(P[4], 0, hs[4] + 0.215, 0.05); Cb.rotation.set(-0.3, -0.12, 0);
    add(Cb, rbox(0.34, 0.44, 0.03, 0.02), clay(0xc49a64), 0, 0, 0);
    decal(Cb, 0.29, 0.37, tex(290, 370, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, w, h); T2(g, 'JOBCENTER', 22, 40, '800 30px "Inter Tight"', PAL.ink, 'left');
      T2(g, 'Bescheid', 22, 84, '600 24px Poppins', '#6a6a7a', 'left'); g.fillStyle = '#c9c5d4'; for (let k = 0; k < 7; k++) g.fillRect(22, 120 + k * 30, k % 3 === 2 ? 150 : 240, 9);
      g.strokeStyle = '#9a96aa'; g.lineWidth = 5; g.beginPath(); g.arc(215, 320, 32, 0, 7); g.stroke();}), 0, -0.01, 0.017);
    add(Cb, rbox(0.12, 0.05, 0.04, 0.015), clay(0xc9ccd6, {roughness: 0.5}), 0, 0.205, 0.02);}
  // das rote § über Podest 1 hat der Nutzer am 22.11.2026 entfernen lassen
  VIEW = {az: -0.28, el: 0.36, fov: 24};
};

MOTIFS.geldautomat = () => {   // the cash machine with a 100-euro note coming out of the slot
  plinth(2.7, 1.95, [[-1, -1], [1, -1], [1, 1]]);
  const A = grp(S, 0.25, 0, -0.18);
  add(A, rbox(1.1, 0.95, 0.72, 0.08), clay(PAL.sky), 0, 0.475, 0);
  add(A, rbox(1.1, 0.9, 0.5, 0.08), clay(PAL.lilac), 0, 1.4, -0.11);
  add(A, rbox(1.16, 0.22, 0.62, 0.07), clay(PAL.cream), 0, 1.93, -0.08);
  decal(A, 0.95, 0.14, tex(760, 112, (g, w, h) => T2(g, '€  GELDAUTOMAT', w / 2, h / 2 + 4, '800 66px "Inter Tight"', '#5b4a9a')), 0, 1.93, 0.232);
  add(A, rbox(0.74, 0.54, 0.06, 0.04), clay(PAL.dark), 0, 1.47, 0.15);
  decal(A, 0.64, 0.44, tex(640, 440, (g, w, h) => {g.fillStyle = '#dff0ff'; g.fillRect(0, 0, w, h); g.fillStyle = '#9cc8f2'; g.fillRect(0, 0, w, 78);
    T2(g, 'Betrag wählen', w / 2, 42, '800 44px "Inter Tight"', '#2b3a6a');
    [['50 €', 40, 120], ['100 €', 340, 120], ['200 €', 40, 270], ['500 €', 340, 270]].forEach(([s, x, y], k) => {g.fillStyle = k === 1 ? '#7ee08f' : '#ffffff'; g.beginPath(); g.roundRect(x, y, 260, 110, 22); g.fill();
      T2(g, s, x + 130, y + 58, '800 52px "Inter Tight"', '#2b3a6a');});}), 0, 1.47, 0.183, {glow: 0.35, bump: 0.1, rough: 0.5});
  const L = grp(A, 0, 1.0, 0.25); L.rotation.x = 0.32;
  add(L, rbox(0.94, 0.06, 0.34, 0.03), clay(PAL.cream), 0, 0, 0);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) add(L, rbox(0.072, 0.03, 0.055, 0.012), clay(0xfffdf8), -0.3 + c * 0.09, 0.04, -0.105 + r * 0.07);
  [PAL.grass, PAL.yellow, PAL.pink].forEach((c, r) => add(L, rbox(0.11, 0.03, 0.055, 0.012), clay(c), -0.0, 0.04, -0.105 + r * 0.07));
  add(L, rbox(0.22, 0.05, 0.12, 0.02), clay(PAL.dark), 0.27, 0.04, -0.02); add(L, rbox(0.16, 0.012, 0.02, 0.004), clay(0x22222a), 0.27, 0.066, -0.02);
  add(L, new THREE.SphereGeometry(0.018, 12, 10), redClay(), 0.27, 0.07, 0.07);
  add(A, rbox(0.6, 0.09, 0.07, 0.03), clay(PAL.dark), 0, 0.72, 0.36);
  const note = grp(A, 0, 0.73, 0.43); note.rotation.x = 0.12;
  add(note, rbox(0.46, 0.012, 0.28, 0.004), clay(0x9fd8b0, {bumpScale: 0.8}), 0, 0, 0.0);
  decal(note, 0.44, 0.26, tex(440, 260, (g, w, h) => {g.fillStyle = '#a9dfba'; g.fillRect(0, 0, w, h); g.strokeStyle = '#5fa27a'; g.lineWidth = 8; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#c9ecd4'; g.beginPath(); g.arc(300, 130, 70, 0, 7); g.fill(); T2(g, '100', 40, 80, '800 80px "Inter Tight"', '#2f6a4a', 'left'); T2(g, 'EURO', 40, 200, '800 40px "Inter Tight"', '#2f6a4a', 'left');}), 0, 0.007, 0, {rx: -PI / 2});
  add(A, rbox(1.14, 0.1, 0.76, 0.05), clay(PAL.purple), 0, 0.05, 0);
  person(S, -0.78, 0.42, {body: PAL.pink, hair: 0x8a5a3a, ry: 0.75, s: 2.3});
  VIEW = {az: -0.38, el: 0.3, fov: 24};
};

MOTIFS.strom = () => {   // wind turbine on a hill, a red cable runs over the ground to the plug in the socket
  plinth(3.3, 2.1, [[1, -1], [-1, 1]]);
  add(S, rbox(1.55, 0.024, 1.8, 0.01), clay(PAL.grass, {bumpScale: 3}), -0.8, 0.012, -0.02);
  const MX = -0.85, MZ = -0.3, MR = 0.55, MH = 0.36;
  const mound = add(S, new THREE.SphereGeometry(MR, 32, 16, 0, PI * 2, 0, PI / 2), clay(0x7fcf5a, {bumpScale: 3}), MX, 0.01, MZ); mound.scale.y = MH / MR;
  const surf = (x, z) => {const d = Math.hypot(x - MX, z - MZ); return d < MR ? 0.01 + MH * Math.sqrt(1 - (d / MR) ** 2) : 0.0;};
  const Tw = grp(S, MX, MH - 0.02, MZ);
  const wm = clay(PAL.white);
  add(Tw, new THREE.CylinderGeometry(0.045, 0.085, 2.0, 24), wm, 0, 1.0, 0);
  add(Tw, rbox(0.18, 0.17, 0.38, 0.06), wm, 0, 2.06, -0.05);
  add(Tw, new THREE.SphereGeometry(0.03, 12, 10), redClay(), 0, 2.16, -0.17);
  const hub = grp(Tw, 0, 2.06, 0.17); add(hub, new THREE.SphereGeometry(0.075, 20, 16), wm, 0, 0, 0); add(hub, new THREE.ConeGeometry(0.06, 0.1, 20).rotateX(PI / 2), wm, 0, 0, 0.08);
  for (let k = 0; k < 3; k++) {const a = PI / 2 + 0.3 + k * 2 * PI / 3, B = grp(hub, 0, 0, 0.02); B.rotation.z = a - PI / 2;
    const bl = add(B, new THREE.CapsuleGeometry(0.045, 0.72, 6, 14), wm, 0, 0.45, 0); bl.scale.set(1, 1, 0.32);}
  add(Tw, rbox(0.06, 0.12, 0.02, 0.01), clay(PAL.lilac), 0, 0.12, 0.08);
  // socket on a little peach wall on the right, with the plug in it
  const So = grp(S, 0.95, 0, 0.05, -0.35);
  add(So, rbox(0.78, 0.9, 0.16, 0.06), clay(PAL.peach), 0, 0.45, 0);
  add(So, rbox(0.42, 0.42, 0.05, 0.08), clay(0xfaf6ee), 0, 0.47, 0.1);
  add(So, new THREE.CylinderGeometry(0.15, 0.15, 0.03, 32).rotateX(PI / 2), clay(0xe6e0d6), 0, 0.47, 0.125);
  add(So, new THREE.CylinderGeometry(0.11, 0.12, 0.16, 28).rotateX(PI / 2), clay(PAL.white), 0, 0.47, 0.215);
  for (let k = 0; k < 4; k++) add(So, new THREE.TorusGeometry(0.115, 0.008, 6, 24), clay(0xdedbe6), 0, 0.47, 0.17 + k * 0.03);
  add(So, new THREE.CylinderGeometry(0.045, 0.06, 0.08, 18).rotateX(PI / 2), clay(PAL.white), 0, 0.47, 0.33);
  So.updateMatrixWorld(true); const p0 = new THREE.Vector3(0, 0.47, 0.36).applyMatrix4(So.matrixWorld), p1 = new THREE.Vector3(0, 0.3, 0.52).applyMatrix4(So.matrixWorld);
  groundTube([[p0.x, p0.z, p0.y], [p1.x, p1.z, p1.y], [p1.x - 0.08, p1.z + 0.2], [0.25, 0.62], [-0.3, 0.52], [-0.65, 0.12], [MX + 0.02, MZ + 0.15]], surf, 0.028, redClay());
  house(S, 1.0, -0.6, PAL.sky, 0xe07f6a, 0.46, 0.4, -0.2); tree(S, 0.42, -0.62, 0.9); tree(S, -1.35, 0.55, 0.8);
  VIEW = {az: -0.3, el: 0.3, fov: 24};
};

MOTIFS.rundfunk = () => {   // the old TV without reception and the coins of the licence fee
  plinth(2.9, 1.95, [[-1, -1], [1, -1]]);
  const T = grp(S, -0.2, 0, -0.12, 0.14);
  for (const [x, z] of [[-0.5, 0.24], [0.5, 0.24], [-0.5, -0.24], [0.5, -0.24]]) {const l = add(T, new THREE.CylinderGeometry(0.022, 0.03, 0.28, 10), clay(PAL.deep), x, 0.13, z); l.rotation.z = Math.sign(x) * 0.12;}
  add(T, rbox(1.45, 1.02, 0.82, 0.17), clay(PAL.peach), 0, 0.77, 0);
  add(T, rbox(0.98, 0.78, 0.06, 0.1), clay(PAL.dark), -0.16, 0.77, 0.4);
  decal(T, 0.86, 0.66, tex(860, 660, (g, w, h) => {const bars = ['#f6f4f8', '#f7dd7c', '#9fe0c6', '#8fd18a', '#c4a8f0', '#f2a7c3', '#9cc8f2'];
    bars.forEach((c, k) => {g.fillStyle = c; g.fillRect(k * w / 7, 0, w / 7 + 1, h * 0.62);});
    g.fillStyle = '#3e3f5a'; g.fillRect(0, h * 0.62, w, h * 0.38);
    for (let i = 0; i < 9000; i++) {const v = Math.floor(R() * 255); g.fillStyle = `rgba(${v},${v},${v},0.22)`; g.fillRect(R() * w, R() * h, 3, 3);}
    g.fillStyle = 'rgba(255,255,255,0.92)'; g.beginPath(); g.roundRect(w / 2 - 250, h * 0.74, 500, 92, 46); g.fill(); T2(g, 'KEIN EMPFANG', w / 2, h * 0.74 + 48, '800 54px "Inter Tight"', PAL.ink);}),
    -0.16, 0.77, 0.434, {glow: 0.25, bump: 0.1, rough: 0.45});
  add(T, rbox(0.26, 0.82, 0.04, 0.04), clay(PAL.apricot), 0.53, 0.77, 0.41);
  for (const y of [1.0, 0.8]) {add(T, new THREE.CylinderGeometry(0.07, 0.07, 0.06, 24).rotateX(PI / 2), clay(PAL.deep), 0.53, y, 0.45); add(T, rbox(0.016, 0.07, 0.02, 0.006), clay(PAL.cream), 0.53, y + 0.02, 0.485);}
  for (let k = 0; k < 5; k++) add(T, rbox(0.17, 0.016, 0.012, 0.006), clay(0xb98a6e), 0.53, 0.44 + k * 0.045, 0.432);
  add(T, new THREE.SphereGeometry(0.025, 12, 10), redClay(), 0.53, 0.64, 0.435);
  add(T, new THREE.SphereGeometry(0.11, 20, 12, 0, PI * 2, 0, PI / 2), clay(PAL.deep), 0.1, 1.27, 0);
  for (const s of [-1, 1]) {const a = s * 0.45, rod = add(T, new THREE.CylinderGeometry(0.012, 0.012, 0.72, 8), clay(0xc9ccd6, {roughness: 0.5}), 0.1 - Math.sin(a) * 0.36, 1.33 + Math.cos(a) * 0.36, 0); rod.rotation.z = a;
    add(T, new THREE.SphereGeometry(0.028, 12, 10), clay(PAL.cream), 0.1 - Math.sin(a) * 0.73, 1.33 + Math.cos(a) * 0.73, 0);}
  coins(S, 0.95, 0.35, 7); coins(S, 1.1, 0.0, 4); coins(S, 0.78, 0.62, 2);
  {const c = add(S, coinGeo, [coinSideM, coinTopM, coinTopM], 0.55, CR + 0.002, 0.7); c.rotation.set(PI / 2, 0, 0.25);}
  VIEW = {az: -0.3, el: 0.3, fov: 24};
};

MOTIFS.merz = () => {   // the Reichstag with its glass dome, on the lawn a little poll chart whose last bar is red
  plinth(3.4, 2.35, [[-1, 1], [1, -1]]);
  add(S, rbox(3.0, 0.024, 0.78, 0.01), clay(PAL.grass, {bumpScale: 3}), 0, 0.012, 0.7);
  const B = grp(S, 0, 0, -0.38), stone = 0xf1ece2;
  const wt = (cols, rows) => tex(512, 256, (g, w, h) => {g.fillStyle = '#f1ece2'; g.fillRect(0, 0, w, h); const cw = w / cols, rh = h / rows; g.fillStyle = '#8a7cc0';
    for (let i = 0; i < cols; i++) for (let k = 0; k < rows; k++) {g.beginPath(); g.roundRect(i * cw + cw * 0.3, k * rh + rh * 0.22, cw * 0.4, rh * 0.56, [12, 12, 3, 3]); g.fill();}});
  const wmF = clay(0xffffff, {map: wt(12, 2)}), wmS = clay(0xffffff, {map: wt(7, 2)}), pm = clay(stone);
  add(B, rbox(2.15, 0.08, 1.22, 0.03), clay(0xe2d9c8), 0, 0.04, 0);
  add(B, rbox(2.0, 0.6, 1.1, 0.05), [wmS, wmS, pm, pm, wmF, wmF], 0, 0.38, 0);
  const tw = clay(0xffffff, {map: wt(2, 3)});
  for (const [x, z] of [[-0.92, -0.47], [0.92, -0.47], [-0.92, 0.47], [0.92, 0.47]]) {add(B, rbox(0.42, 0.8, 0.42, 0.05), [tw, tw, pm, pm, tw, tw], x, 0.48, z); add(B, rbox(0.46, 0.05, 0.46, 0.02), clay(0xfaf6ee), x, 0.905, z);
    const F = grp(B, x, 0.93, z); add(F, new THREE.CylinderGeometry(0.008, 0.008, 0.34, 8), clay(PAL.cream), 0, 0.17, 0);
    const fl = decal(F, 0.2, 0.12, tex(120, 72, (g, w, h) => {['#2b2b33', '#d8524c', '#f2c14e'].forEach((c, k) => {g.fillStyle = c; g.fillRect(0, k * h / 3, w, h / 3 + 1);});}), 0.1, 0.27, 0, {bump: 0.3}); fl.material.side = THREE.DoubleSide; fl.castShadow = true;}
  add(B, rbox(1.1, 0.08, 0.3, 0.03), clay(0xe2d9c8), 0, 0.04, 0.62);
  for (let i = 0; i < 6; i++) add(B, new THREE.CylinderGeometry(0.04, 0.045, 0.5, 16), clay(0xfaf6ee), -0.4 + i * 0.16, 0.33, 0.66);
  add(B, rbox(1.0, 0.09, 0.24, 0.03), clay(0xfaf6ee), 0, 0.625, 0.6);
  decal(B, 0.8, 0.05, tex(800, 50, (g, w, h) => T2(g, 'DEM DEUTSCHEN VOLKE', w / 2, h / 2 + 2, '800 38px "Inter Tight"', '#8a7f70')), 0, 0.625, 0.722);
  {const sh = new THREE.Shape(); sh.moveTo(-0.52, 0); sh.lineTo(0.52, 0); sh.lineTo(0, 0.2); sh.closePath();
    add(B, new THREE.ExtrudeGeometry(sh, {depth: 0.2, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2}), clay(0xfaf6ee), 0, 0.67, 0.5);}
  const D = grp(B, 0, 0.68, -0.05);
  add(D, rbox(0.95, 0.06, 0.95, 0.03), clay(0xe2d9c8), 0, 0.03, 0);
  add(D, new THREE.SphereGeometry(0.4, 40, 20, 0, PI * 2, 0, PI / 2), glass(0xd6ecff, 0.42), 0, 0.06, 0).castShadow = false;
  for (let k = 0; k < 8; k++) {const r = add(D, new THREE.TorusGeometry(0.4, 0.009, 6, 32, PI), clay(0xdfe3ee, {roughness: 0.5}), 0, 0.06, 0); r.rotation.y = k * PI / 8;}
  for (const f of [0.35, 0.65, 0.88]) {const r = add(D, new THREE.TorusGeometry(0.4 * Math.cos(f * PI / 2 * 0.95), 0.008, 6, 40), clay(0xdfe3ee, {roughness: 0.5}), 0, 0.06 + 0.4 * Math.sin(f * PI / 2 * 0.95), 0); r.rotation.x = PI / 2;}
  add(D, new THREE.CylinderGeometry(0.13, 0.02, 0.3, 20), clay(0xe8ecf4, {roughness: 0.35, metalness: 0.2}), 0, 0.22, 0);
  // poll chart on the lawn: approval sinks, the last bar is red
  const Ch = grp(S, 1.02, 0, 0.72, -0.45);
  add(Ch, rbox(0.74, 0.05, 0.28, 0.02), clay(PAL.cream), 0, 0.025, 0);
  [[0.5, PAL.sky], [0.4, PAL.lilac], [0.3, PAL.yellow], [0.17, RED]].forEach(([h, c], i) => add(Ch, rbox(0.13, h, 0.13, 0.03), c === RED ? redClay() : clay(c), -0.25 + i * 0.165, 0.05 + h / 2, 0));
  {const ar = new THREE.Shape(); ar.moveTo(0, 0); ar.lineTo(0.05, 0.05); ar.lineTo(0.02, 0.05); ar.lineTo(0.02, 0.17); ar.lineTo(-0.02, 0.17); ar.lineTo(-0.02, 0.05); ar.lineTo(-0.05, 0.05); ar.closePath();
    const a = add(Ch, new THREE.ExtrudeGeometry(ar, {depth: 0.03, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 2}), redClay(), 0.245, 0.27, -0.015); a.scale.setScalar(1.1);}
  tree(S, -1.25, 0.72, 0.85); tree(S, -0.85, 0.86, 0.7); tree(S, 0.45, 0.88, 0.6);
  VIEW = {az: -0.3, el: 0.42, fov: 24};
};

MOTIFS.jahr2027 = () => {   // tear-off calendar on 1 January 2027, circled with the red pen; piggy bank, coins, Deutschlandticket
  plinth(2.9, 1.95, [[-1, -1], [1, -1]]);
  add(S, rbox(1.28, 0.08, 0.5, 0.04), clay(PAL.purple), -0.25, 0.04, -0.25);
  const K = grp(S, -0.25, 0.07, -0.25); K.rotation.x = -0.13;
  add(K, rbox(1.16, 1.5, 0.1, 0.06), clay(PAL.lilac), 0, 0.75, -0.07);
  add(K, rbox(1.0, 1.2, 0.12, 0.025), clay(0xfbf7ef, {bumpScale: 1}), 0, 0.64, 0.04);
  decal(K, 0.96, 1.16, tex(480, 580, (g, w, h) => {g.fillStyle = '#9cc8f2'; g.fillRect(0, 0, w, 120); T2(g, 'JANUAR 2027', w / 2, 64, '800 52px "Inter Tight"', '#ffffff');
    T2(g, '1', w / 2, 310, '800 260px "Inter Tight"', PAL.ink);
    g.strokeStyle = '#E01E2B'; g.lineWidth = 13; g.lineCap = 'round'; g.beginPath(); for (let a = 0; a <= 7.1; a += 0.05) {const r = 150 + a * 3, x = w / 2 + Math.cos(a - 1.2) * r * 0.82, y = 305 + Math.sin(a - 1.2) * r; a ? g.lineTo(x, y) : g.moveTo(x, y);} g.stroke();
    T2(g, 'Freitag · Neujahr', w / 2, 520, '600 34px Poppins', '#6a6a7a');}), 0, 0.64, 0.101);
  add(K, rbox(1.1, 0.17, 0.24, 0.07), clay(PAL.deep), 0, 1.3, 0.02);
  for (const x of [-0.3, 0.3]) {const r = add(K, new THREE.TorusGeometry(0.05, 0.012, 8, 20), clay(0xc9ccd6, {roughness: 0.4}), x, 1.25, 0.14); r.rotation.y = PI / 2;}
  // the red felt pen lying in front
  {const P = grp(S, 0.28, 0.048, 0.56, 0.45); const pr = redClay();
    add(P, new THREE.CylinderGeometry(0.046, 0.046, 0.46, 20).rotateZ(PI / 2), pr, 0, 0, 0);
    add(P, new THREE.CylinderGeometry(0.05, 0.05, 0.17, 20).rotateZ(PI / 2), clay(0xb81624, {bumpScale: 1}), -0.29, 0.002, 0);
    add(P, rbox(0.14, 0.014, 0.02, 0.006), clay(0xb81624), -0.27, 0.05, 0);
    add(P, new THREE.CylinderGeometry(0.03, 0.046, 0.06, 18).rotateZ(-PI / 2), clay(PAL.cream), 0.26, 0, 0); add(P, new THREE.ConeGeometry(0.02, 0.05, 14).rotateZ(-PI / 2), pr, 0.31, 0, 0);}
  // piggy bank
  {const Pg = grp(S, 0.92, 0, -0.02, -0.65), pk = clay(PAL.pink);
    const b = add(Pg, new THREE.SphereGeometry(0.27, 28, 20), pk, 0, 0.34, 0); b.scale.set(1.28, 1, 1);
    add(Pg, new THREE.CylinderGeometry(0.09, 0.095, 0.08, 22).rotateZ(PI / 2), pk, 0.36, 0.32, 0);
    for (const s of [-1, 1]) {add(Pg, new THREE.SphereGeometry(0.016, 8, 6), clay(0xc9708f), 0.401, 0.33, s * 0.03); add(Pg, new THREE.SphereGeometry(0.018, 8, 6), clay(0x22222a, {bumpScale: 0}), 0.27, 0.43, s * 0.11);
      const e = add(Pg, new THREE.ConeGeometry(0.06, 0.09, 4), pk, 0.15, 0.6, s * 0.12); e.rotation.set(s * 0.3, 0, -0.35);}
    for (const [x, z] of [[-0.18, -0.13], [-0.18, 0.13], [0.16, -0.13], [0.16, 0.13]]) add(Pg, new THREE.CylinderGeometry(0.055, 0.05, 0.12, 14), pk, x, 0.06, z);
    add(Pg, rbox(0.14, 0.012, 0.03, 0.006), clay(0x9a4f6a), -0.02, 0.612, 0);
    const tl = add(Pg, new THREE.TorusGeometry(0.035, 0.012, 8, 16, PI * 1.5), pk, -0.36, 0.38, 0); tl.rotation.y = PI / 2;}
  coins(S, 0.75, 0.42, 5); coins(S, 0.98, 0.62, 3); coins(S, 1.15, 0.5, 2);
  {const C = grp(S, -0.95, 0.008, 0.58, 0.35); add(C, rbox(0.4, 0.014, 0.26, 0.02), clay(0x7f6fe0), 0, 0, 0);
    decal(C, 0.38, 0.24, tex(380, 240, (g, w, h) => {g.fillStyle = '#7f6fe0'; g.fillRect(0, 0, w, h); T2(g, 'Deutschland', 24, 50, '800 40px "Inter Tight"', '#fff', 'left'); T2(g, 'ticket', 24, 96, '800 40px "Inter Tight"', '#fff', 'left');
      g.fillStyle = '#fff'; g.fillRect(250, 130, 96, 96); g.fillStyle = '#2b2b38'; for (let i = 0; i < 6; i++) for (let k = 0; k < 6; k++) if (R() < 0.5) g.fillRect(258 + i * 14, 138 + k * 14, 12, 12);}), 0, 0.008, 0, {rx: -PI / 2});}
  VIEW = {az: -0.3, el: 0.36, fov: 24};
};

MOTIFS.steuern = () => {   // Wohin geht dein Steuergeld? Die Staatskasse, davor sieben Münzstapel wie im Video (Rente, Bundeswehr, Bürgergeld, Zinsen, Bildung, Verkehr, alles andere), vorn der Schuldschein mit dem roten Stempel „GELIEHEN“ (roter Faden)
  plinth(3.3, 2.25, [[-1, -1], [1, -1], [1, 1]]);
  bank(S, -0.45, -0.52, 'STAATSKASSE');
  const C = grp(S, 0.46, 0, 0.64); C.scale.setScalar(1.25);
  [12, 10, 7, 4, 4, 3, 13].forEach((n, i) => coins(C, -0.62 + i * 0.205, (i % 2) * 0.05, n));
  const P = grp(S, -1.02, 0.012, 0.5, 0.32);
  add(P, rbox(0.62, 0.02, 0.8, 0.008), clay(0xfbf8f1, {bumpScale: 0.6}), 0, 0, 0);
  decal(P, 0.58, 0.76, tex(580, 760, (g, w, h) => {g.strokeStyle = '#d9d3c4'; g.lineWidth = 12; g.strokeRect(10, 10, w - 20, h - 20);
    T2(g, 'SCHULDSCHEIN', w / 2, 92, '800 56px "Inter Tight"', '#3b3f4a'); g.fillStyle = '#d9d3c4'; g.fillRect(60, 142, w - 120, 6);
    T2(g, '21 €', w / 2, 300, '800 190px "Inter Tight"', '#17171c');
    g.save(); g.translate(w / 2, 560); g.rotate(-0.12); g.strokeStyle = '#E01E2B'; g.lineWidth = 14; g.beginPath(); g.roundRect(-220, -78, 440, 156, 18); g.stroke();
    T2(g, 'GELIEHEN', 0, 6, '800 92px "Inter Tight"', '#E01E2B'); g.restore();}), 0, 0.012, 0, {rx: -PI / 2});
  tree(S, -1.38, -0.3, 0.9);
  VIEW = {az: -0.28, el: 0.5, fov: 24};
};
function bank(par, x, z, label = 'B A N K') {const B = grp(par, x, 0, z);
  add(B, rbox(1.9, 0.07, 1.12, 0.03), clay(0xe2d9c8), 0, 0.035, 0); add(B, rbox(1.78, 0.07, 1.0, 0.03), clay(0xece5d8), 0, 0.105, 0);
  add(B, rbox(1.6, 0.95, 0.72, 0.05), clay(0xf1ece2), 0, 0.615, -0.08);
  add(B, rbox(0.3, 0.46, 0.04, 0.03), clay(PAL.deep), 0, 0.37, 0.29);
  for (const sx of [-1, 1]) add(B, rbox(0.24, 0.32, 0.03, 0.03), clay(0x8a7cc0), sx * 0.5, 0.6, 0.285);
  for (let i = 0; i < 6; i++) {const cx = -0.7 + i * 0.28; add(B, new THREE.CylinderGeometry(0.05, 0.056, 0.8, 18), clay(0xfaf6ee), cx, 0.54, 0.42); add(B, rbox(0.14, 0.04, 0.14, 0.012), clay(0xfaf6ee), cx, 0.95, 0.42);}
  add(B, rbox(1.72, 0.14, 0.34, 0.03), clay(0xfaf6ee), 0, 1.04, 0.33);
  if (label) decal(B, 0.7, 0.1, tex(560, 80, (g, w, h) => T2(g, label, w / 2, h / 2 + 3, '800 60px "Inter Tight"', '#8a7f70')), 0, 1.04, 0.502);
  add(B, rbox(1.64, 0.06, 0.78, 0.03), clay(0xe7dfd0), 0, 1.12, -0.08);
  const sh = new THREE.Shape(); sh.moveTo(-0.86, 0); sh.lineTo(0.86, 0); sh.lineTo(0, 0.34); sh.closePath();
  add(B, new THREE.ExtrudeGeometry(sh, {depth: 0.3, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2}), clay(0xfaf6ee), 0, 1.11, 0.18);
  return B;}
function atm(par, x, z, ry, txt) {const A = grp(par, x, 0, z, ry);
  add(A, rbox(0.42, 0.8, 0.34, 0.05), clay(PAL.lilac), 0, 0.4, 0); add(A, rbox(0.46, 0.1, 0.38, 0.04), clay(PAL.cream), 0, 0.85, 0);
  add(A, rbox(0.32, 0.22, 0.03, 0.02), clay(PAL.dark), 0, 0.6, 0.17);
  decal(A, 0.28, 0.18, tex(280, 180, (g, w, h) => {g.fillStyle = '#2a2c40'; g.fillRect(0, 0, w, h); T2(g, txt, w / 2, h / 2 + 4, '800 74px "Inter Tight"', '#ff4a55');}), 0, 0.6, 0.187, {glow: 0.6, bump: 0});
  add(A, rbox(0.3, 0.05, 0.12, 0.02), clay(PAL.cream), 0, 0.44, 0.2); add(A, rbox(0.2, 0.03, 0.03, 0.01), clay(PAL.dark), 0, 0.3, 0.17);
  return A;}

MOTIFS.bankrun1 = () => {   // everyone queues at the bank, the cash machine says LEER
  plinth(3.4, 2.35, [[-1, -1], [1, 1]]);
  bank(S, -0.3, -0.5); atm(S, 1.0, -0.35, -0.25, 'LEER');
  const Qp = [[-0.3, 0.15], [-0.52, 0.32], [-0.78, 0.42], [-1.05, 0.48], [-1.3, 0.62], [-1.32, 0.9], [-1.05, 0.95], [-0.78, 0.98], [0.98, 0.12], [1.12, 0.42], [0.92, 0.66]];
  Qp.forEach(([x, z], i) => person(S, x, z, {ry: (i < 8 ? face(x, z, -0.3, 0.06) : face(x, z, 1.0, -0.35)) + (R() - 0.5) * 0.6, s: 0.95 + R() * 0.1}));
  tree(S, 0.4, 0.85, 0.7);
  VIEW = {az: -0.32, el: 0.4, fov: 24};
};

MOTIFS.bankrun2 = () => {   // the open vault is almost empty, the queue waits in front of it
  plinth(3.3, 2.25, [[1, -1], [1, 1]]);
  const V = grp(S, 0.2, 0, -0.45), steel = 0xb9b4d6;
  add(V, rbox(1.75, 1.4, 0.9, 0.1), clay(steel), 0, 0.7, 0);
  add(V, rbox(1.85, 0.1, 1.0, 0.04), clay(PAL.purple), 0, 0.05, 0);
  add(V, new THREE.CylinderGeometry(0.47, 0.47, 0.03, 48).rotateX(PI / 2), clay(0x34304a, {bumpScale: 0.6}), 0, 0.72, 0.452);
  for (const y of [0.58, 0.86]) {add(V, rbox(0.74, 0.035, 0.16, 0.012), clay(PAL.cream), 0, y, 0.53);}
  coins(V, -0.15, 0.53, 1, 0.5975); coins(V, 0.2, 0.53, 2, 0.8775);
  add(V, new THREE.TorusGeometry(0.5, 0.045, 12, 48), clay(0xd9dce6, {roughness: 0.5}), 0, 0.72, 0.455);
  add(V, new THREE.SphereGeometry(0.06, 16, 12, 0, PI * 2, 0, PI / 2), redClay(), 0, 1.4, 0.3);
  const Dg = grp(V, 0.5, 0.72, 0.52); Dg.rotation.y = 1.95;
  const dm = clay(0xd9dce6, {roughness: 0.55, metalness: 0.15});
  add(Dg, new THREE.CylinderGeometry(0.47, 0.47, 0.14, 48).rotateX(PI / 2), dm, -0.48, 0, 0.07);
  add(Dg, new THREE.CylinderGeometry(0.3, 0.3, 0.03, 40).rotateX(PI / 2), clay(0xc5c9d6), -0.48, 0, -0.012);
  for (let k = 0; k < 8; k++) {const a = k * PI / 4, b = add(Dg, new THREE.CylinderGeometry(0.035, 0.035, 0.12, 12), clay(0xeef0f5, {roughness: 0.4}), -0.48 + Math.cos(a) * 0.47, Math.sin(a) * 0.47, 0.07); b.rotation.z = a - PI / 2;}
  const wh = grp(Dg, -0.48, 0, 0.16); add(wh, new THREE.TorusGeometry(0.15, 0.02, 10, 32), clay(0xa9adbd), 0, 0, 0);
  for (let k = 0; k < 3; k++) {const s = add(wh, rbox(0.3, 0.025, 0.025, 0.01), clay(0xa9adbd), 0, 0, 0); s.rotation.z = k * PI / 3;}
  add(Dg, new THREE.CylinderGeometry(0.04, 0.04, 0.3, 12), clay(0xa9adbd), 0, 0, 0.0);
  const Qp = [[-0.35, 0.25], [-0.62, 0.38], [-0.9, 0.48], [-1.18, 0.58], [-1.36, 0.85], [-1.08, 0.92], [-0.8, 0.95], [-0.52, 0.98]];
  Qp.forEach(([x, z], i) => person(S, x, z, {ry: face(x, z, 0.2, 0.0) + (R() - 0.5) * 0.6, s: 0.95 + R() * 0.1}));
  VIEW = {az: -0.36, el: 0.36, fov: 24};
};

MOTIFS.genz = () => {   // Gen-Z-Protest: junge Knetfiguren mit Schildern und Handys vor dem Parlament, vorne das rote Megafon
  plinth(3.3, 2.35, [[-1, -1], [1, -1]]);
  const Gv = bank(S, 0, -0.62, 'PARLAMENT');
  add(Gv, new THREE.SphereGeometry(0.3, 32, 16, 0, PI * 2, 0, PI / 2), clay(0xe7dfd0), 0, 1.15, -0.1);
  add(Gv, new THREE.CylinderGeometry(0.06, 0.07, 0.08, 16), clay(0xfaf6ee), 0, 1.47, -0.1);
  {const F = grp(Gv, 0, 1.5, -0.1); add(F, new THREE.CylinderGeometry(0.008, 0.008, 0.34, 8), clay(PAL.cream), 0, 0.17, 0);
    const fl = decal(F, 0.22, 0.13, tex(120, 72, (g, w, h) => {['#2b2b33', '#d8524c', '#f2c14e'].forEach((c, k) => {g.fillStyle = c; g.fillRect(0, k * h / 3, w, h / 3 + 1);});}), 0.11, 0.27, 0, {bump: 0.3}); fl.material.side = THREE.DoubleSide; fl.castShadow = true;}
  const SIGNS = [['GEN Z', '#fbf8f1'], ['HÖRT UNS ZU', '#f7dd7c'], ['ZUKUNFT?', '#9fe0c6'], ['WIR SIND LAUT', '#f2a7c3'], ['#GENZ', '#9cc8f2']];
  const HAIR = [0x3b2a20, 0x8a5a3a, 0xd9a441, 0x2b2b33, 0x6b4a2a, 0x9a7fe0, 0x6fc3d0], SKIN = [0xf3c9a5, 0xe0a87e, 0xc08a62, 0x8f5f40, 0xf6d3b8];
  const sign = (G, sx, k) => {add(G, new THREE.CylinderGeometry(0.008, 0.008, 0.42, 8), clay(0xa0704a), sx * 0.13, 0.66, 0);
    const [txt, bg] = SIGNS[k % SIGNS.length]; add(G, rbox(0.4, 0.22, 0.02, 0.012), clay(new THREE.Color(bg).getHex(), {bumpScale: 1}), sx * 0.13, 0.9, 0.012);
    decal(G, 0.38, 0.2, tex(380, 200, (g, w, h) => {g.fillStyle = bg; g.fillRect(0, 0, w, h); let fs = 70; g.font = `800 ${fs}px "Inter Tight"`; while (g.measureText(txt).width > w - 40) {fs -= 2; g.font = `800 ${fs}px "Inter Tight"`;} T2(g, txt, w / 2, h / 2 + 4, g.font, PAL.ink);}), sx * 0.13, 0.9, 0.0235, {bump: 0.3});};
  const phone = (G, sx) => {add(G, rbox(0.05, 0.09, 0.012, 0.008), clay(PAL.dark, {bumpScale: 0.3}), sx * 0.13, 0.57, 0.03);
    decal(G, 0.04, 0.075, tex(40, 75, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9cc8f2'); gr.addColorStop(1, '#c4a8f0'); g.fillStyle = gr; g.fillRect(0, 0, w, h);}), sx * 0.13, 0.57, 0.0372, {glow: 0.5, bump: 0});};
  const CREW = [
    [-0.92, 0.05, 'sign', -1], [-0.45, 0.0, 'sign', 1], [0.02, 0.04, 'sign', 1], [0.62, 0.02, 'sign', 1],
    [-1.08, 0.42, 'phone', -1], [-0.55, 0.4, 'none', 0], [0.0, 0.38, 'phone', -1], [0.55, 0.42, 'phone', 1], [1.02, 0.4, 'sign', 1],
    [-0.8, 0.8, 'phone', 1], [-0.27, 0.82, 'mega', 1], [0.3, 0.8, 'none', 0], [0.82, 0.78, 'phone', -1]];
  let k = 0;
  CREW.forEach(([x, z, what, sx]) => {const G = person(S, x, z, {ry: (R() - 0.5) * 0.4, up: what === 'none' ? [] : [sx], s: 0.98 + R() * 0.08, hair: HAIR[Math.floor(R() * HAIR.length)], skin: SKIN[Math.floor(R() * SKIN.length)], pack: R() < 0.45 ? BODY[Math.floor(R() * BODY.length)] : undefined});
    if (what === 'sign') sign(G, sx, k++);
    if (what === 'phone') phone(G, sx);
    if (what === 'mega') {const Mg = grp(G, sx * 0.13, 0.53, 0.07); Mg.rotation.x = -0.35; const rm = redClay();
      add(Mg, new THREE.CylinderGeometry(0.075, 0.025, 0.18, 24, 1, true).rotateX(PI / 2), rm, 0, 0, 0.1).material.side = THREE.DoubleSide;
      add(Mg, new THREE.CylinderGeometry(0.028, 0.028, 0.06, 16).rotateX(PI / 2), rm, 0, 0, -0.01); add(Mg, rbox(0.025, 0.06, 0.03, 0.008), clay(PAL.dark), 0, -0.04, -0.01);}});
  tree(S, -1.35, -0.25, 0.8); tree(S, 1.35, -0.2, 0.75);
  VIEW = {az: -0.22, el: 0.32, fov: 24};
};

MOTIFS.blackfriday = () => {   // shop with awning and the big red sale sign, shoppers with bags
  plinth(2.9, 1.95, [[-1, -1], [1, -1]]);
  const A = grp(S, 0, 0, -0.35);
  add(A, rbox(1.7, 1.05, 0.6, 0.06), clay(PAL.peach), 0, 0.525, 0);
  decal(A, 1.0, 0.5, tex(760, 400, (g, w, h) => {g.fillStyle = '#cfe6f7'; g.fillRect(0, 0, w, h); [[90, 150, 160, 110, '#5b4a9a'], [300, 190, 120, 90, '#f7dd7c'], [470, 130, 200, 130, '#3e3f5a'], [60, 290, 140, 40, '#f2a7c3'], [320, 300, 160, 40, '#9fe0c6']].forEach(([x, y, ww, hh, c]) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, ww, hh, 12); g.fill();});}), 0.25, 0.45, 0.302);
  add(A, rbox(0.3, 0.62, 0.03, 0.03), clay(PAL.deep), -0.55, 0.31, 0.3);
  {const aw = grp(A, 0, 0.84, 0.32); aw.rotation.x = 0.55; add(aw, rbox(1.7, 0.03, 0.34, 0.012), clay(0xffffff, {map: tex(512, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#f3ece0' : '#c4a8f0'; g.fillRect(i * w / 8, 0, w / 8 + 1, h);}})}), 0, 0, 0.17);}
  add(A, rbox(1.2, 0.24, 0.06, 0.04), clay(PAL.cream), 0, 1.2, 0.05); decal(A, 1.1, 0.2, tex(880, 160, (g, w, h) => T2(g, 'SALE  SALE', w / 2, h / 2 + 4, '800 120px "Inter Tight"', '#5b4a9a')), 0, 1.2, 0.082);
  const sg = grp(S, 0.66, 0, 0.5); add(sg, new THREE.CylinderGeometry(0.26, 0.3, 0.08, 32), clay(PAL.cream), 0, 0.04, 0);
  const t = text3d(sg, '-50%', 0.42, 0.12, redClay()); t.position.y = 0.08 + 0.21; t.rotation.y = -0.15;
  [[-0.95, 0.4, 0.5, PAL.sky, PAL.yellow], [-0.55, 0.6, 0.2, PAL.mint, PAL.lilac]].forEach(([x, z, ry, c, b]) => {const P = person(S, x, z, {body: c, ry, s: 1.15}); add(P, rbox(0.12, 0.14, 0.05, 0.015), clay(b), 0.13, 0.2, 0.02);});
  VIEW = {az: -0.3, el: 0.32, fov: 24};
};

MOTIFS.brutto = () => {   // the money tower on its cart: coloured slices for pension, health, care, unemployment, tax, the red net part at the bottom
  plinth(3.0, 2.0, [[-1, -1], [1, 1]]);
  const C = grp(S, -0.25, 0, 0.2);
  add(C, rbox(0.7, 0.06, 0.7, 0.025), clay(0xc49a64), 0, 0.1, 0);
  for (const [x, z] of [[-0.26, 0.29], [0.26, 0.29], [-0.26, -0.29], [0.26, -0.29]]) add(C, new THREE.CylinderGeometry(0.07, 0.07, 0.04, 20).rotateX(PI / 2), clay(PAL.dark), x, 0.07, z);
  const U = 0.5 / 1000; let y = 0.13; [[2054, RED], [293, 0xb9b4d6], [39, PAL.yellow], [72, PAL.pink], [262, PAL.mint], [279, PAL.sky]].forEach(([e, c]) => {const h = e * U;
    add(C, rbox(0.54, h, 0.54, Math.min(0.03, h / 2 - 0.001)), c === RED ? redClay() : clay(c), 0, y + h / 2, 0); y += h;});
  {const L = grp(C, 0, 0.62, 0.29); add(L, rbox(0.46, 0.2, 0.03, 0.02), redClay(), 0, 0, 0); decal(L, 0.44, 0.19, tex(440, 190, (g, w, h) => {T2(g, 'netto', w / 2, 52, '600 46px Poppins', '#ffffff'); T2(g, '2.054 €', w / 2, 128, '800 76px "Inter Tight"', '#ffffff');}), 0, 0, 0.016, {bump: 0.2});}
  {const L = grp(C, 0, y + 0.16, 0); add(L, rbox(0.56, 0.18, 0.03, 0.02), clay(0xfbf8f1), 0, 0, 0); decal(L, 0.54, 0.17, tex(540, 170, (g, w, h) => T2(g, '3.000 €', w / 2, h / 2 + 4, '800 110px "Inter Tight"', '#2b2b38')), 0, 0, 0.016, {bump: 0.2});}
  [[0.55, PAL.sky, 0x6f9fd8], [1.05, PAL.mint, 0x58b48c], [0.85, 0xb9b4d6, 0x7a72a8]].forEach(([x, c, r], i) => house(S, x, -0.5 + (i === 2 ? 0.0 : 0) - (i === 1 ? 0.05 : 0), c, r, 0.42, 0.42, -0.1));
  const fl = add(S, rbox(0.4, 0.1, 0.4, 0.03), clay(PAL.lilac), 0.35, 1.35, -0.05); fl.rotation.set(0.3, 0.5, 0.2);
  person(S, 0.45, 0.5, {body: PAL.mint, ry: -0.5, s: 1.2});
  VIEW = {az: -0.3, el: 0.3, fov: 24};
};

MOTIFS.paket = () => {   // the parcel with the red tape, a smaller one and the delivery van
  plinth(3.3, 2.0, [[-1, -1], [1, 1]]);
  const P = grp(S, -0.55, 0, 0.05, 0.22), kraft = 0xdcae74;
  add(P, rbox(1.15, 0.72, 0.85, 0.05), clay(kraft), 0, 0.36, 0);
  add(P, rbox(0.22, 0.014, 0.87, 0.005), redClay(), 0, 0.721, 0);
  for (const s of [-1, 1]) add(P, rbox(0.22, 0.3, 0.014, 0.005), redClay(), 0, 0.57, s * 0.428);
  decal(P, 0.36, 0.24, tex(360, 240, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.beginPath(); g.roundRect(0, 0, w, h, 14); g.fill(); g.fillStyle = '#c9c5d4';
    for (let k = 0; k < 3; k++) g.fillRect(24, 30 + k * 30, k ? 200 : 260, 12); g.fillStyle = '#2b2b38'; for (let i = 0; i < 40; i++) {const bw = 2 + Math.floor(R() * 5); g.fillRect(24 + i * 7.5, 140, bw, 70);}}), 0.34, 0.33, 0.427);
  decal(P, 0.18, 0.2, tex(180, 200, (g, w, h) => {g.strokeStyle = '#6a5a4a'; g.lineWidth = 12; g.lineCap = 'round'; for (const x of [55, 125]) {g.beginPath(); g.moveTo(x, 170); g.lineTo(x, 40); g.moveTo(x - 30, 70); g.lineTo(x, 34); g.lineTo(x + 30, 70); g.stroke();}}), -0.4, 0.42, 0.427);
  {const P2 = grp(S, 0.55, 0, 0.58, -0.15); add(P2, rbox(0.5, 0.38, 0.42, 0.04), clay(0xe8c08a), 0, 0.19, 0); add(P2, rbox(0.1, 0.012, 0.43, 0.004), clay(0xf3e3c8), 0, 0.381, 0);}
  {const Vn = grp(S, 1.0, 0, -0.32, -0.55), vm = clay(PAL.sky); Vn.scale.setScalar(0.85);
    add(Vn, rbox(0.82, 0.5, 0.46, 0.08), vm, -0.08, 0.34, 0); add(Vn, rbox(0.3, 0.3, 0.45, 0.07), vm, 0.45, 0.24, 0);
    add(Vn, rbox(0.03, 0.16, 0.36, 0.02), clay(0xdff0ff, {roughness: 0.3, bumpScale: 0}), 0.585, 0.32, 0); add(Vn, rbox(0.08, 0.15, 0.003, 0.002), clay(0xdff0ff, {roughness: 0.3, bumpScale: 0}), 0.44, 0.31, 0.226);
    decal(Vn, 0.3, 0.24, tex(300, 240, (g, w, h) => {g.fillStyle = '#dcae74'; g.beginPath(); g.roundRect(70, 50, 160, 140, 14); g.fill(); g.fillStyle = '#E01E2B'; g.fillRect(135, 50, 30, 140);}), -0.08, 0.36, 0.232);
    for (const [x, z] of [[-0.3, 0.2], [0.38, 0.2], [-0.3, -0.2], [0.38, -0.2]]) {add(Vn, new THREE.CylinderGeometry(0.085, 0.085, 0.06, 20).rotateX(PI / 2), clay(PAL.dark), x, 0.085, z); add(Vn, new THREE.CylinderGeometry(0.035, 0.035, 0.065, 12).rotateX(PI / 2), clay(PAL.cream), x, 0.085, z);}}
  VIEW = {az: -0.3, el: 0.36, fov: 24};
};

function discTex(bg, draw) {const t = tex(512, 512, (g, w, h) => {g.fillStyle = bg; g.fillRect(0, 0, w, h); draw(g, w, h);}); t.center.set(0.5, 0.5); t.rotation = PI / 2; return t;}
function disc(par, x, y, z, r, t, side, ry = 0) {const G = grp(par, x, 0, z, ry);
  add(G, rbox(r * 0.9, 0.07, 0.34, 0.03), clay(PAL.cream), 0, 0.035, 0); add(G, rbox(0.12, y - r * 0.6, 0.08, 0.03), clay(PAL.cream), 0, (y - r * 0.6) / 2 + 0.05, -0.06);
  const topM = new THREE.MeshStandardMaterial({map: t, roughness: 0.85, bumpMap: clayBump, bumpScale: 1});
  add(G, new THREE.CylinderGeometry(r, r, 0.1, 64).rotateX(PI / 2), [clay(side, {bumpScale: 1.4}), topM, clay(side)], 0, y, 0.02);
  return G;}

MOTIFS.tuev = () => {   // the TÜV sticker: year in the middle, the month at the top
  plinth(2.7, 1.9, [[-1, -1], [1, -1]]);
  const t = discTex('#e5303b', (g, w, h) => {g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, w * 0.46, 0, 7); g.stroke();
    for (let m = 1; m <= 12; m++) {const a = -PI / 2 + m / 12 * PI * 2; g.save(); g.translate(w / 2 + Math.cos(a) * w * 0.37, h / 2 + Math.sin(a) * h * 0.37); g.rotate(a + PI / 2); T2(g, String(m), 0, 0, '800 50px "Inter Tight"', '#fff'); g.restore();}
    g.fillStyle = '#1d1b22'; g.beginPath(); g.moveTo(w / 2 - 22, 0); g.lineTo(w / 2 + 22, 0); g.lineTo(w / 2 + 9, h * 0.075); g.lineTo(w / 2 - 9, h * 0.075); g.closePath(); g.fill();
    T2(g, '26', w / 2, h / 2 + 8, '800 180px "Inter Tight"', '#1d1b22');});
  disc(S, 0.25, 0.8, -0.15, 0.66, t, 0xc71f2c, -0.18);
  {const Pl = grp(S, -0.55, 0, 0.45, 0.32); add(Pl, rbox(0.2, 0.1, 0.18, 0.03), clay(PAL.cream), 0, 0.05, -0.04);
    const pp = grp(Pl, 0, 0.125, 0); pp.rotation.x = -0.2; add(pp, rbox(1.06, 0.24, 0.035, 0.03), clay(0xfbfaf6), 0, 0, 0); decal(pp, 1.04, 0.232, plateTex('K', 'FN 26'), 0, 0, 0.019, {bump: 0.2});}
  car(S, -0.75, -0.35, PAL.sky, 0.5, 2.3);
  VIEW = {az: -0.28, el: 0.3, fov: 24};
};

MOTIFS.umwelt = () => {   // the green sticker in front, yellow and red behind, little cars on the ring road
  plinth(3.1, 2.05, []);
  const road = add(S, new THREE.TorusGeometry(0.8, 0.1, 10, 80), clay(PAL.street, {bumpScale: 1.4}), 0, 0.012, 0.02); road.rotation.x = PI / 2; road.scale.set(1.38, 1, 0.16 * 0 + 1); road.scale.z = 0.12;
  const grass = add(S, new THREE.CylinderGeometry(0.69, 0.69, 0.024, 64), clay(PAL.grass, {bumpScale: 3}), 0, 0.012, 0.02); grass.scale.x = 1.38;
  for (let k = 0; k < 28; k++) {const a = k / 28 * PI * 2; const d = add(S, rbox(0.06, 0.006, 0.015, 0.003), clay(0xf7f1e6), Math.cos(a) * 0.8 * 1.38, 0.028, 0.02 + Math.sin(a) * 0.8); d.rotation.y = -Math.atan2(Math.cos(a) * 0.8, -Math.sin(a) * 0.8 * 1.38);}
  const nt = (bg, n) => discTex(bg, (g, w, h) => {g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 8; g.beginPath(); g.arc(w / 2, h / 2, w * 0.46, 0, 7); g.stroke();
    T2(g, n, w / 2, h * 0.38, '800 230px "Inter Tight"', '#1d1b22'); g.fillStyle = '#fbfaf6'; g.beginPath(); g.roundRect(w * 0.18, h * 0.62, w * 0.64, h * 0.17, 16); g.fill();
    T2(g, 'K · FN 4', w / 2, h * 0.71, '800 50px "Inter Tight"', '#2b2b38');});
  disc(S, -0.72, 0.52, -0.3, 0.34, nt('#f7d54a', '3'), 0xd9b43a, 0.35);
  disc(S, 0.74, 0.52, -0.3, 0.34, nt('#e5303b', '2'), 0xc71f2c, -0.35);
  disc(S, 0.0, 0.6, 0.1, 0.48, nt('#5fc46a', '4'), 0x46a352, -0.05);
  [[0.4, PAL.sky], [1.5, PAL.yellow], [2.6, PAL.pink], [3.6, PAL.mint], [4.7, PAL.lilac], [5.6, PAL.apricot]].forEach(([a, c]) => {const x = Math.cos(a) * 0.8 * 1.38, z = 0.02 + Math.sin(a) * 0.8;
    car(S, x, z, c, Math.atan2(-Math.cos(a) * 0.8, -Math.sin(a) * 0.8 * 1.38), 0.8);});
  VIEW = {az: -0.22, el: 0.42, fov: 24};
};

MOTIFS.autobahn = async () => {   // Germany as a clay plate, the A7 in red from Flensburg to Füssen, a big blue A7 sign
  const geo = await (await fetch('../vermoegen/germany.json')).json(), K = 0.72;
  const sh = new THREE.Shape(geo.outline.map(([x, z]) => new THREE.Vector2(x * K, -z * K)));
  const g = new THREE.ExtrudeGeometry(sh, {depth: 0.2, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.04, bevelSegments: 3}); g.rotateX(-PI / 2);
  const slab = add(S, g, [clay(PAL.grass, {bumpScale: 2.5}), clay(PAL.purple, {bumpScale: 1.4})], 0, -0.24, 0);
  const ll = (lon, lat) => [0.4014 * (lon - 10.45) * K, -0.64 * (lat - 51.15) * K];
  const flat = () => 0.0;
  const road = (pts, red) => {const m = red ? redClay() : clay(PAL.street, {bumpScale: 1}); const P = pts.map(([lon, lat]) => ll(lon, lat)); const tb = groundTube(P, flat, red ? 0.034 : 0.024, m, -0.012); tb.scale.y = 0.6; return tb;};
  road([[7.47, 51.51], [9.73, 52.37], [11.6, 52.2], [13.4, 52.52]]);                       // A2
  road([[13.4, 52.52], [12.37, 51.34], [11.08, 49.45], [11.58, 48.14]]);                   // A9
  road([[6.96, 50.94], [8.68, 50.11], [9.93, 49.79], [11.08, 49.45]]);                     // A3
  road([[6.96, 50.94], [7.47, 51.51], [8.8, 53.08], [10.0, 53.55]]);                       // A1
  road([[8.68, 50.11], [8.4, 49.01], [7.59, 47.75]]);                                       // A5
  road([[9.18, 48.78], [9.99, 48.4], [11.58, 48.14]]);                                      // A8
  road([[9.43, 54.78], [10.0, 53.55], [9.73, 52.37], [9.5, 51.31], [9.93, 49.79], [9.99, 48.4], [10.7, 47.57]], true);   // A7
  for (const [n, [x, z]] of Object.entries(geo.cities)) {const c = add(S, new THREE.CylinderGeometry(0.055, 0.055, 0.03, 20), clay(PAL.cream), x * K, 0.015, z * K);}
  for (const [lon, lat, ry] of [[9.6, 52.9, 1.3], [9.8, 50.6, 1.6], [10.1, 48.9, 1.4]]) {const [x, z] = ll(lon, lat); car(S, x + 0.06, z, [PAL.sky, PAL.yellow, PAL.mint][Math.floor(R() * 3)], ry, 0.45);}
  for (const [lon, lat] of [[8.0, 52.6], [12.0, 53.3], [7.5, 49.6], [12.6, 48.9], [10.9, 50.9], [13.6, 51.1], [8.6, 48.1]]) {const [x, z] = ll(lon, lat); tree(S, x, z, 0.6);}
  // the big sign in the north-east, so the red line stays visible
  {const [x, z] = ll(12.7, 52.1), Sg = grp(S, x, 0, z, -0.2);
    for (const sx of [-0.24, 0.24]) add(Sg, new THREE.CylinderGeometry(0.022, 0.022, 0.72, 10), clay(0xc9ccd6, {roughness: 0.5}), sx, 0.36, 0);
    add(Sg, rbox(0.86, 0.5, 0.06, 0.08), clay(0x4a7fe0, {bumpScale: 1}), 0, 0.88, 0.02);
    decal(Sg, 0.8, 0.44, tex(800, 440, (g, w, h) => {g.strokeStyle = '#ffffff'; g.lineWidth = 18; g.beginPath(); g.roundRect(26, 26, w - 52, h - 52, 60); g.stroke(); T2(g, 'A7', w / 2, h / 2 + 12, '800 270px "Inter Tight"', '#ffffff');}), 0, 0.88, 0.052, {bump: 0.2});}
  VIEW = {az: -0.18, el: 0.62, fov: 24};
};

MOTIFS.benzin = () => {   // the fuel pump and the litre column: the red part goes to the state
  plinth(2.9, 1.95, [[-1, -1], [1, -1]]);
  const Pm = grp(S, -0.5, 0, -0.15, 0.18);
  add(Pm, rbox(1.0, 0.1, 0.72, 0.04), clay(0xe2d9c8), 0, 0.05, 0);
  add(Pm, rbox(0.64, 0.52, 0.44, 0.07), clay(PAL.lilac), 0, 0.36, 0);
  add(Pm, rbox(0.62, 0.86, 0.42, 0.07), clay(PAL.cream), 0, 1.04, 0);
  add(Pm, rbox(0.7, 0.24, 0.48, 0.07), clay(PAL.lilac), 0, 1.58, 0);
  decal(Pm, 0.6, 0.15, tex(600, 150, (g, w, h) => T2(g, 'Super E10', w / 2, h / 2 + 4, '800 88px "Inter Tight"', '#ffffff')), 0, 1.58, 0.242);
  add(Pm, rbox(0.5, 0.46, 0.04, 0.03), clay(PAL.dark), 0, 1.08, 0.21);
  decal(Pm, 0.44, 0.4, tex(440, 400, (g, w, h) => {g.fillStyle = '#26283a'; g.fillRect(0, 0, w, h);
    [['EURO', '2,11', 80], ['LITER', '1,00', 200], ['€/L', '2,11', 320]].forEach(([a, b, y]) => {T2(g, a, 30, y, '600 34px Poppins', '#a9adc6', 'left'); T2(g, b, w - 30, y, '800 86px "Inter Tight"', '#7ee08f', 'right');});}), 0, 1.08, 0.232, {glow: 0.45, bump: 0});
  for (let k = 0; k < 3; k++) add(Pm, rbox(0.1, 0.06, 0.03, 0.015), clay(0xfffdf8), -0.13 + k * 0.13, 0.75, 0.215);
  add(Pm, rbox(0.09, 0.22, 0.15, 0.03), clay(PAL.dark), 0.355, 0.95, 0.02);
  const nz = grp(Pm, 0.42, 0.9, 0.06); add(nz, rbox(0.07, 0.2, 0.09, 0.025), clay(0x4a4c66), 0, 0, 0); const sp = add(nz, new THREE.CylinderGeometry(0.016, 0.016, 0.16, 10), clay(0xc9ccd6, {roughness: 0.4}), 0.02, 0.1, 0.06); sp.rotation.x = 0.9;
  Pm.updateMatrixWorld(true); const a0 = new THREE.Vector3(0.31, 0.5, 0.1).applyMatrix4(Pm.matrixWorld), a1 = new THREE.Vector3(0.43, 0.8, 0.06).applyMatrix4(Pm.matrixWorld);
  add(S, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a0, new THREE.Vector3(a0.x + 0.08, 0.17, a0.z + 0.1), new THREE.Vector3(a0.x + 0.16, 0.2, a0.z + 0.03), new THREE.Vector3(a1.x + 0.04, 0.5, a1.z), a1]), 60, 0.022, 8), clay(0x4a4c66));
  // litre column: glass with two clay layers
  const C = grp(S, 0.72, 0, 0.18);
  add(C, new THREE.CylinderGeometry(0.36, 0.38, 0.08, 40), clay(PAL.lilac), 0, 0.04, 0);
  add(C, new THREE.CylinderGeometry(0.29, 0.29, 0.55, 40), redClay(), 0, 0.08 + 0.275, 0);
  add(C, new THREE.CylinderGeometry(0.29, 0.29, 0.6, 40), clay(0xf5c451), 0, 0.08 + 0.55 + 0.3, 0);
  add(C, new THREE.CylinderGeometry(0.33, 0.33, 1.2, 40, 1, true), glass(0xe6f2ff, 0.3), 0, 0.68, 0).castShadow = false;
  add(C, new THREE.TorusGeometry(0.33, 0.02, 8, 40), clay(PAL.lilac), 0, 1.28, 0).rotation.x = PI / 2;
  const tg = grp(C, 0.22, 0, 0.5, -0.3); add(tg, new THREE.CylinderGeometry(0.012, 0.012, 0.3, 8), clay(PAL.cream), 0, 0.15, 0);
  add(tg, rbox(0.5, 0.24, 0.03, 0.03), clay(0xfbf8f1), 0.1, 0.4, 0); decal(tg, 0.48, 0.22, tex(480, 220, (g, w, h) => {T2(g, '≈ 1 €', w / 2, 72, '800 84px "Inter Tight"', '#E01E2B'); T2(g, 'an den Staat', w / 2, 165, '600 50px Poppins', PAL.ink);}), 0.1, 0.4, 0.017);
  VIEW = {az: -0.3, el: 0.3, fov: 24};
};

MOTIFS.kennzeichen = () => {   // three plates, only Köln has a single letter (red K), the cathedral behind
  plinth(3.1, 2.05, [[1, 1], [-1, -1]]);
  {const D = grp(S, 0.88, 0, -0.2, -0.2), st = clay(0xbdb3a6, {bumpScale: 1.8});
    add(D, rbox(0.62, 0.55, 0.85, 0.04), st, 0, 0.275, -0.25);
    const sh = new THREE.Shape(); sh.moveTo(-0.33, 0); sh.lineTo(0.33, 0); sh.lineTo(0, 0.22); sh.closePath(); add(D, new THREE.ExtrudeGeometry(sh, {depth: 0.85, bevelEnabled: false}), clay(0x9a8f84), 0, 0.55, -0.675);
    for (const sx of [-1, 1]) {add(D, rbox(0.25, 1.1, 0.25, 0.03), st, sx * 0.17, 0.55, 0.22); add(D, new THREE.ConeGeometry(0.16, 0.62, 4).rotateY(PI / 4), st, sx * 0.17, 1.41, 0.22); add(D, new THREE.SphereGeometry(0.025, 10, 8), clay(PAL.cream), sx * 0.17, 1.73, 0.22);
      for (const y of [0.45, 0.8]) add(D, rbox(0.08, 0.2, 0.02, 0.03), clay(0x6b6488), sx * 0.17, y, 0.346);}
    add(D, rbox(0.12, 0.26, 0.02, 0.05), clay(0x6b6488), 0, 0.2, 0.18);}
  const plate = (x, z, s, city, rest, red, lift) => {const G = grp(S, x, 0, z, 0.18); G.scale.setScalar(s); const ph = 0.22 + lift;
    for (const sx of [-0.45, 0.45]) {add(G, new THREE.CylinderGeometry(0.02, 0.02, ph, 8), clay(0xc9ccd6, {roughness: 0.5}), sx, ph / 2, -0.03); add(G, rbox(0.14, 0.04, 0.14, 0.015), clay(PAL.cream), sx, 0.02, -0.03);}
    add(G, rbox(1.32, 0.3, 0.04, 0.035), clay(0xfbfaf6), 0, 0.37 + lift, 0); decal(G, 1.3, 0.29, plateTex(city, rest, red), 0, 0.37 + lift, 0.021, {bump: 0.2});};
  plate(-0.55, -0.5, 0.8, 'NEA', 'FN 7', false, 0.62); plate(-0.38, 0.02, 0.9, 'EU', 'FN 12', false, 0.31); plate(-0.12, 0.55, 1.0, 'K', 'FN 56', true, 0);
  car(S, 0.95, 0.6, PAL.sky, 0.35, 1.5);
  VIEW = {az: -0.3, el: 0.34, fov: 24};
};

MOTIFS.wasserscheide = () => {   // a ridge, a drop on the top, the red line is the divide; left to the North Sea, right to the Black Sea
  plinth(3.5, 2.3, []);
  const BX = 1.1, TX = 0.14, TY = 0.72, Z0 = -0.95, Z1 = 0.3;
  const sh = new THREE.Shape(); sh.moveTo(-BX, 0); sh.lineTo(-TX, TY); sh.quadraticCurveTo(0, TY + 0.07, TX, TY); sh.lineTo(BX, 0); sh.closePath();
  const rg = new THREE.ExtrudeGeometry(sh, {depth: Z1 - Z0, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2});
  add(S, rg, [clay(0x7fcf5a, {bumpScale: 3}), clay(0x6fbf5a, {bumpScale: 3})], 0, 0, Z0);
  const surf = (x, z) => {if (z < Z0 || z > Z1 + 0.02) return 0; const ax = Math.abs(x); if (ax > BX) return 0; if (ax < TX) return TY + 0.07 * (1 - (ax / TX) ** 2) * 0.5 + 0.02; return TY * (BX - ax) / (BX - TX) + 0.02;};
  for (let z = Z0 + 0.06; z < Z1 + 0.01; z += 0.12) add(S, rbox(0.05, 0.03, 0.075, 0.012), redClay(), 0, TY + 0.055, z);
  const blue = clay(0x6fb6f0, {roughness: 0.4, bumpScale: 0.6});
  groundTube([[-0.16, 0.05], [-0.45, 0.12], [-0.7, 0.0], [-0.95, 0.18], [-1.17, 0.24], [-1.25, 0.45], [-1.24, 0.62]], surf, 0.035, blue, -0.005);
  groundTube([[0.16, 0.05], [0.42, -0.06], [0.7, 0.12], [0.95, 0.08], [1.17, 0.24], [1.25, 0.45], [1.24, 0.62]], surf, 0.035, blue, -0.005);
  for (const sx of [-1, 1]) {const p = add(S, new THREE.CylinderGeometry(0.34, 0.34, 0.03, 40), blue, sx * 1.22, 0.015, 0.68); p.scale.x = 1.15;
    const Bt = grp(S, sx * 1.2, 0.03, 0.64, sx * 0.6); add(Bt, rbox(0.16, 0.04, 0.07, 0.02), clay(PAL.cream), 0, 0.02, 0); add(Bt, new THREE.CylinderGeometry(0.006, 0.006, 0.14, 6), clay(0xa0704a), 0, 0.1, 0);
    const sl = new THREE.Shape(); sl.moveTo(0, 0); sl.lineTo(0.07, 0); sl.lineTo(0, 0.11); sl.closePath(); add(Bt, new THREE.ExtrudeGeometry(sl, {depth: 0.006, bevelEnabled: false}), clay(0xfbfaf6), 0.006, 0.05, 0);
    const Sg = grp(S, sx * 0.6, 0, 0.9, -sx * 0.1); add(Sg, new THREE.CylinderGeometry(0.012, 0.012, 0.3, 8), clay(0xa0704a), 0, 0.15, 0);
    add(Sg, rbox(0.5, 0.12, 0.025, 0.02), clay(0xfbf8f1), 0, 0.3, 0); decal(Sg, 0.48, 0.11, tex(480, 110, (g, w, h) => T2(g, sx < 0 ? 'NORDSEE' : 'SCHWARZES MEER', w / 2, h / 2 + 3, `800 ${sx < 0 ? 64 : 50}px "Inter Tight"`, '#3b6fa8')), 0, 0.3, 0.014);}
  const Dr = grp(S, 0, TY + 0.36, -0.18); add(Dr, new THREE.SphereGeometry(0.15, 28, 20), clay(0x6fb6f0, {roughness: 0.35, bumpScale: 0.4}), 0, 0, 0); add(Dr, new THREE.ConeGeometry(0.143, 0.24, 28, 1, true), clay(0x6fb6f0, {roughness: 0.35, bumpScale: 0.4}), 0, 0.16, 0);
  add(Dr, new THREE.SphereGeometry(0.035, 12, 10), clay(0xeaf6ff, {roughness: 0.2, bumpScale: 0}), -0.06, 0.05, 0.12).castShadow = false;
  for (const [x, z, s] of [[-0.55, -0.7, 0.7], [-0.8, -0.35, 0.6], [0.62, -0.75, 0.7], [0.82, -0.3, 0.6], [-0.35, -0.85, 0.55], [0.4, 0.2, 0.55]]) tree(S, x, z, s, surf(x, z) - 0.03);
  VIEW = {az: -0.12, el: 0.42, fov: 24};
};

MOTIFS.weihnachtsgeld = () => {   // verschneiter Tannenbaum mit Lichterkette, roter Umschlag „Weihnachtsgeld“, die Karte zeigt rot 1.684 €, daneben der Geldturm mit dem roten Netto-Teil
  plinth(3.0, 1.95, [[-1, -1], [1, 1]]);
  const snow = clay(0xf7f9ff, {bumpScale: 1.2, roughness: 0.8});
  const T = grp(S, -0.75, 0, -0.35); add(T, new THREE.CylinderGeometry(0.07, 0.08, 0.2, 12), clay(0xa0704a), 0, 0.1, 0);
  [[0.58, 0.6, 0.48], [0.46, 0.54, 0.88], [0.33, 0.46, 1.23]].forEach(([r, h, y], i) => {add(T, new THREE.ConeGeometry(r, h, 28), clay(PAL.tree[i % 3]), 0, y, 0); add(T, new THREE.ConeGeometry(r * 0.42, h * 0.42, 28), snow, 0, y + h * 0.29 + 0.004, 0);});
  add(T, new THREE.IcosahedronGeometry(0.09, 1), clay(PAL.yellow, {emissive: PAL.yellow, emissiveIntensity: 0.3}), 0, 1.53, 0);
  for (let i = 0; i < 30; i++) {const u = i / 29, y = 0.28 + u * 1.12, r = 0.6 - u * 0.48, a = u * PI * 7.5 + 0.6, c = [0xfff1c4, 0xffd27a, 0xbfe3ff][i % 3];
    add(T, new THREE.SphereGeometry(0.026, 10, 8), new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: 0.9}), Math.sin(a) * r, y, Math.cos(a) * r);}
  const E = grp(S, -0.15, 0, 0.35, -0.2); add(E, rbox(0.8, 0.52, 0.07, 0.035), redClay(), 0, 0.26, 0);
  decal(E, 0.72, 0.15, tex(720, 150, (g, w, h) => T2(g, 'Weihnachtsgeld', w / 2, h / 2 + 4, '800 96px "Inter Tight"', '#ffffff')), 0, 0.16, 0.037, {bump: 0.2});
  {const C = grp(E, 0, 0.74, 0); add(C, rbox(0.66, 0.32, 0.025, 0.012), clay(0xfbf8f1, {bumpScale: 1}), 0, 0, 0); decal(C, 0.64, 0.3, tex(640, 300, (g, w, h) => T2(g, '1.684 €', w / 2, h / 2 + 6, '800 150px "Inter Tight"', '#E01E2B')), 0, 0, 0.014, {bump: 0.15});}
  const W = grp(S, 0.95, 0, -0.05); add(W, rbox(0.62, 0.06, 0.62, 0.025), clay(0xc49a64), 0, 0.1, 0);
  for (const [x, z] of [[-0.24, 0.26], [0.24, 0.26], [-0.24, -0.26], [0.24, -0.26]]) add(W, new THREE.CylinderGeometry(0.06, 0.06, 0.04, 20).rotateX(PI / 2), clay(PAL.dark), x, 0.065, z);
  {const U = 0.5 / 1000; let y = 0.13; [[1683.5, RED], [664, 0xb9b4d6], [652.5, PAL.mint]].forEach(([e, c]) => {const h = e * U; add(W, rbox(0.48, h, 0.48, 0.03), c === RED ? redClay() : clay(c), 0, y + h / 2, 0); y += h;});}
  const P = person(S, 0.4, 0.55, {body: PAL.sky, ry: -0.4, s: 1.2, up: [-1, 1]});
  for (const [x, z, r] of [[-1.3, 0.75, 0.12], [1.32, -0.75, 0.11], [0.2, -0.8, 0.09], [-1.25, -0.2, 0.08]]) {const b = add(S, new THREE.SphereGeometry(r, 18, 12), snow, x, 0.0, z); b.scale.y = 0.45;}
  VIEW = {az: -0.25, el: 0.3, fov: 24};
};

MOTIFS.karten = () => {   // Kartenspiel (überarbeitet 27.11.2026): 11 verschiedene Karten (ohne 6 und 9, die man gedreht verwechseln könnte) fächern sich aus ihrer Schachtel auf, der rote Faden läuft über allen Eckzeichen entlang („die eine Reihenfolge“); ohne Knetfigur und ohne Schriftzug (Wunsch des Nutzers)
  plinth(2.5, 1.6, [[-1, -1], [1, 1]]);
  const RK = ['A', '7', 'K', '3', '10', 'D', '5', 'B', '2', '8', '4'], SU = ['♠', '♥', '♣', '♦'];
  const cardT = (r, su) => tex(420, 600, (g, w, h) => {const col = (su === '♥' || su === '♦') ? '#e0607e' : '#2b2b38', fr = r === '10' ? 64 : 80;
    g.fillStyle = '#fffdf8'; g.beginPath(); g.roundRect(0, 0, w, h, 34); g.fill(); g.strokeStyle = '#eadfcc'; g.lineWidth = 7; g.beginPath(); g.roundRect(12, 12, w - 24, h - 24, 26); g.stroke();
    T2(g, r, 62, 94, `800 ${fr}px "Inter Tight"`, col); T2(g, su, 62, 166, '700 56px "Inter Tight"', col);
    g.save(); g.translate(w - 62, h - 94); g.rotate(PI); T2(g, r, 0, 0, `800 ${fr}px "Inter Tight"`, col); T2(g, su, 0, -72, '700 56px "Inter Tight"', col); g.restore();});
  const FX = 0, FZ = -0.05, FS = 1.55, N = 11, CWd = 0.42, CHt = 0.6, PIV = 0.2, OFF = 0.36, pts = [], F = grp(S, FX, 0, FZ);
  // the card box the fan comes out of: front label with the four suits (ohne Schriftzug, Wunsch des Nutzers), open lid leaning back
  add(F, rbox(0.6, 0.34, 0.36, 0.045), clay(PAL.deep), 0, 0.17, 0);
  add(F, rbox(0.6, 0.012, 0.17, 0.005), clay(PAL.deep), 0, 0.42, -0.24).rotation.x = -0.55;
  decal(F, 0.5, 0.24, tex(500, 240, (g, w, h) => {g.fillStyle = '#f3ece0'; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 26); g.fill();
    ['♠', '♥', '♣', '♦'].forEach((c, i) => T2(g, c, w / 2 + (i - 1.5) * 96, h / 2 + 6, '700 92px "Inter Tight"', (c === '♥' || c === '♦') ? '#e0607e' : '#2b2b38'));}), 0, 0.17, 0.182, {bump: 0.12});
  for (let k = 0; k < N; k++) {const a = (66 - k * 132 / (N - 1)) * PI / 180, z = -0.1 + k * 0.014, C = grp(F, 0, PIV, z); C.rotation.z = a;
    add(C, rbox(CWd, CHt, 0.01, 0.004), clay(0xfffdf8, {bumpScale: 0.6}), 0, OFF, 0);
    decal(C, CWd, CHt, cardT(RK[k], SU[k % 4]), 0, OFF, 0.0062, {bump: 0.1, glow: 0.12});
    const c = new THREE.Vector3(-0.148, OFF + 0.272, 0.022).applyAxisAngle(new THREE.Vector3(0, 0, 1), a); pts.push(new THREE.Vector3(c.x * FS + FX, (c.y + PIV) * FS, (c.z + z) * FS + FZ));}
  F.scale.setScalar(FS);
  {const m = redClay(); add(S, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, 'centripetal'), 200, 0.0105, 10, false), m);
    pts.forEach(p => add(S, new THREE.SphereGeometry(0.0135, 12, 10), m, p.x, p.y, p.z));}
  VIEW = {az: 0.08, el: 0.22, fov: 24};
};

MOTIFS.schatten = () => {   // A und B haben dieselbe Farbe: Schachbrett aus Knete, grüner Zylinder wirft seinen Schatten auf B, A und B mit roten Rahmen (roter Faden) und kleinen Namensschildern
  plinth(2.7, 1.9, [[1, -1], [-1, 1]]);
  const Bd = grp(S, 0, 0, 0.05), Q = 0.34; add(Bd, rbox(1.94, 0.12, 1.94, 0.05), clay(0x4a3426, {bumpScale: 1}), 0, 0.06, 0);
  for (let j = 0; j < 5; j++) for (let i = 0; i < 5; i++) add(Bd, rbox(Q - 0.006, 0.02, Q - 0.006, 0.006), clay((i + j) % 2 ? 0x5f5d6c : 0xece5d6, {bumpScale: 0.8}), (i - 2) * Q, 0.13, (j - 2) * Q);
  add(Bd, new THREE.CylinderGeometry(0.2, 0.2, 0.95, 48), clay(0x5fae6e, {bumpScale: 1.2}), -0.37, 0.14 + 0.475, 0.55);   // the key light comes from the front left, so its shadow falls exactly onto B
  const frame = (x, z) => {const m = redClay(), w = Q + 0.05, t = 0.035; for (const [dx, dz, sx, sz] of [[0, -w / 2, w + t, t], [0, w / 2, w + t, t], [-w / 2, 0, t, w], [w / 2, 0, t, w]]) add(Bd, rbox(sx, 0.03, sz, 0.012), m, x + dx, 0.155, z + dz);};
  const tag = (x, z, s) => {const T = grp(Bd, x, 0.14, z - Q / 2 - 0.14); add(T, rbox(0.2, 0.24, 0.05, 0.03), clay(0xfbf8f1), 0, 0.12, 0); decal(T, 0.17, 0.2, tex(170, 200, (g, w, h) => T2(g, s, w / 2, h / 2 + 8, '800 150px "Inter Tight"', '#2b2b38')), 0, 0.12, 0.027, {bump: 0.15});};
  const A = [1 * Q, -2 * Q], B = [0, 0]; frame(...A); frame(...B); tag(...A, 'A'); tag(...B, 'B');
  VIEW = {az: 0.35, el: 0.5, fov: 24};
};

// a bigger hatchback for the car motif (front at +x): body, window band, roof, lights, wheels with hubcaps
function hatch(par, x, z, c, ry = 0, s = 1) {const C = grp(par, x, 0, z, ry); C.scale.setScalar(s); const m = clay(c), win = clay(0x56648a, {roughness: 0.3, bumpScale: 0.2});
  add(C, rbox(0.92, 0.2, 0.42, 0.08), m, 0, 0.18, 0);
  const sh = new THREE.Shape(); sh.moveTo(-0.37, 0); sh.lineTo(0.2, 0); sh.lineTo(0.07, 0.15); sh.lineTo(-0.32, 0.15); sh.closePath();
  const cg = new THREE.ExtrudeGeometry(sh, {depth: 0.3, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.035, bevelSegments: 4}); cg.translate(0, 0, -0.15); add(C, cg, m, 0, 0.27, 0);
  const ws = new THREE.Shape(); ws.moveTo(-0.33, 0.02); ws.lineTo(0.16, 0.02); ws.lineTo(0.055, 0.14); ws.lineTo(-0.3, 0.14); ws.closePath();
  for (const sz of [-1, 1]) {add(C, new THREE.ExtrudeGeometry(ws, {depth: 0.006, bevelEnabled: false}), win, 0, 0.27, sz * 0.186 - 0.003);
    add(C, rbox(0.04, 0.13, 0.012, 0.004), m, -0.1, 0.35, sz * 0.19);}
  {const L = Math.hypot(0.13, 0.15), a = Math.atan2(0.15, -0.13), wf = add(C, rbox(L * 0.8, 0.008, 0.28, 0.004), win, 0.135 + 0.026, 0.27 + 0.075 + 0.022, 0); wf.rotation.z = a;
    const wr = add(C, rbox(0.12, 0.008, 0.28, 0.004), win, -0.345 - 0.03, 0.27 + 0.075, 0); wr.rotation.z = Math.atan2(0.15, 0.05);}
  for (const sz of [-1, 1]) {add(C, rbox(0.02, 0.04, 0.09, 0.012), clay(0xfff4d6, {emissive: 0xfff2c8, emissiveIntensity: 0.25}), 0.455, 0.2, sz * 0.14);
    add(C, rbox(0.02, 0.045, 0.06, 0.012), clay(0xf28c5a), -0.455, 0.23, sz * 0.15);
    add(C, rbox(0.05, 0.03, 0.03, 0.01), m, 0.12, 0.31, sz * 0.225);
    for (const wx of [-0.27, 0.27]) {add(C, new THREE.CylinderGeometry(0.095, 0.095, 0.07, 24).rotateX(PI / 2), clay(PAL.dark), wx, 0.095, sz * 0.19);
      add(C, new THREE.CylinderGeometry(0.05, 0.05, 0.075, 18).rotateX(PI / 2), clay(0xdedbe6, {bumpScale: 0.6}), wx, 0.095, sz * 0.191);}}
  add(C, rbox(0.02, 0.05, 0.22, 0.01), clay(PAL.dark), 0.458, 0.15, 0);
  return C;}
MOTIFS.auto = () => {   // Was kostet dein Auto wirklich im Monat? Das Auto fährt an vier Münzstapeln vorbei (ohne rote Route, Wunsch des Nutzers vom 30.11.2026, wie im Video): Sprit, Versicherung, Werkstatt und zuletzt der höchste, der Wertverlust
  plinth(2.9, 1.95, [[-1, -1], [1, -1]]);
  const RZ = 0.32; add(S, rbox(2.5, 0.03, 0.78, 0.015), clay(PAL.street, {bumpScale: 1.4}), 0, 0.015, RZ);
  for (let k = 0; k < 9; k++) add(S, rbox(0.14, 0.008, 0.03, 0.004), clay(0xf7f1e6), -1.1 + k * 0.275, 0.034, RZ);
  for (const sz of [-1, 1]) add(S, rbox(2.5, 0.05, 0.08, 0.02), clay(PAL.walk), 0, 0.025, RZ + sz * 0.43);
  const CX = 0.5, LZ = RZ + 0.17; hatch(S, CX, LZ, PAL.sky, 0, 0.95);
  const C = grp(S, 0, 0, -0.42); C.scale.setScalar(1.6);
  [[-0.66, 12], [-0.24, 9], [0.18, 7], [0.6, 14]].forEach(([x, n]) => coins(C, x, 0, n));
  tree(S, -0.72, -0.78, 1.2); tree(S, 0.62, -0.8, 1.1);
  VIEW = {az: -0.3, el: 0.46, fov: 24};
};

MOTIFS.inflation = () => {   // So viel ist dein Geld in 10 Jahren noch wert: links die volle Einkaufstüte, rechts das dunkle Zählbrett mit 25 Münzen wie im Video; die hintere Reihe ist rot (roter Faden: das, was die Inflation wegnimmt), zwei rote Münzen heben schon ab
  plinth(3.05, 2.05, [[1, -1], [-1, 1]]);
  // Einkaufstüte aus Packpapier mit gefaltetem Rand und zwei gedrehten Henkeln außen, oben schauen Baguette, Milch, Lauch, Bananen und ein grüner Apfel heraus
  const B = grp(S, -0.7, 0, -0.1, 0.22), kraft = clay(0xd9ae74, {bumpScale: 1.6}), BH = 0.56;
  add(B, rbox(0.7, BH, 0.42, 0.04), kraft, 0, BH / 2, 0); add(B, rbox(0.72, 0.07, 0.44, 0.02), clay(0xc99a5e, {bumpScale: 1.6}), 0, BH - 0.02, 0);
  for (const x of [-0.2, 0.2]) add(B, rbox(0.012, BH - 0.12, 0.012, 0.004), clay(0xc99a5e), x, BH / 2 - 0.02, 0.212);   // Falzkanten vorn
  for (const sz of [-1, 1]) add(B, new THREE.TorusGeometry(0.13, 0.016, 8, 28, PI), clay(0xb8874e), 0, BH - 0.07, sz * 0.228);
  {const bg = add(B, new THREE.CapsuleGeometry(0.065, 0.66, 6, 16), clay(0xdc9c55), -0.2, BH + 0.24, -0.05); bg.rotation.set(0.1, 0, 0.42);
    for (let i = 0; i < 3; i++) {const c = add(B, new THREE.SphereGeometry(0.05, 12, 8), clay(0xf0cf95), -0.2 - Math.sin(0.42) * (i - 1) * 0.16, BH + 0.24 + Math.cos(0.42) * (i - 1) * 0.16, 0.01); c.scale.set(0.55, 0.25, 1.1); c.rotation.z = 0.42;}}
  {const M = grp(B, 0.08, BH - 0.12, -0.04, -0.25); add(M, rbox(0.19, 0.42, 0.19, 0.02), clay(PAL.white), 0, 0.21, 0);
    const rf = new THREE.Shape(); rf.moveTo(-0.095, 0); rf.lineTo(0.095, 0); rf.lineTo(0, 0.09); rf.closePath();
    add(M, new THREE.ExtrudeGeometry(rf, {depth: 0.19, bevelEnabled: false}).translate(0, 0, -0.095), clay(PAL.sky), 0, 0.42, 0);
    add(M, rbox(0.192, 0.11, 0.192, 0.015), clay(PAL.sky), 0, 0.27, 0);}
  {const L = grp(B, 0.24, BH - 0.1, -0.1, 0); const st = add(L, new THREE.CylinderGeometry(0.04, 0.045, 0.46, 14), clay(0xf2f6e8), 0.02, 0.22, 0); st.rotation.z = -0.2;
    for (let k = 0; k < 3; k++) {const lf = add(L, rbox(0.055, 0.32, 0.022, 0.01), clay(PAL.tree[k]), 0.09 + k * 0.03, 0.52 + k * 0.02, (k - 1) * 0.04); lf.rotation.z = -0.3 - k * 0.15;}}
  {const Bn = grp(B, 0.1, BH + 0.03, 0.15, 0); for (let k = 0; k < 3; k++) {const bn = add(Bn, new THREE.TorusGeometry(0.15, 0.033, 10, 24, 1.5), clay(PAL.yellow), 0, 0, -k * 0.055); bn.rotation.set(0.15, 0, 3.6 + k * 0.08);}}
  add(B, new THREE.SphereGeometry(0.085, 20, 14), clay(0x9bd35a), -0.22, BH + 0.03, 0.12);
  // das Zählbrett: 5 × 5 Mulden, 25 Münzen; in der hinteren Reihe sind drei Münzen rot, zwei sind schon weg und haben nur ihren roten Kreis hinterlassen (wie im Video)
  const T = grp(S, 0.66, 0, 0.12, -0.12), SP = 0.215, trayM = clay(0x34405e, {bumpScale: 1.2}); T.scale.setScalar(1.12);
  add(T, rbox(1.18, 0.06, 1.18, 0.05), trayM, 0, 0.03, 0);
  const red = redClay();
  for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) {const x = (c - 2) * SP, z = (r - 2) * SP;
    add(T, new THREE.CylinderGeometry(CR + 0.012, CR + 0.012, 0.006, 32), clay(0x283149, {bumpScale: 0.6}), x, 0.061, z).castShadow = false;
    if (r === 0 && c >= 3) {const ring = add(T, new THREE.TorusGeometry(CR - 0.004, 0.011, 8, 40), red, x, 0.068, z); ring.rotation.x = PI / 2; ring.castShadow = false; continue;}
    const m = add(T, coinGeo, r === 0 ? red : [coinSideM, coinTopM, coinTopM], x, 0.062 + CH / 2, z); m.rotation.y = R() * 6;}
  VIEW = {az: -0.3, el: 0.6, fov: 24};
};

MOTIFS.gluehwein = () => {   // Wo landen deine 5 € für den Glühwein? Die verschneite Glühweinbude mit grünem Schild, Lichterkette und Topf, vorn der große Becher mit Dampf und das rote Preisschild „5 €“ (roter Faden wie die rote Plakette im Video), daneben ein kleiner Münzstapel
  plinth(2.9, 1.95, [[-1, -1], [1, -1]]);
  const snow = clay(0xf7f9ff, {bumpScale: 1.2, roughness: 0.8}), wood = clay(0xb8794a, {bumpScale: 1.8}), dwood = clay(0x8f5a36, {bumpScale: 1.8});
  const B = grp(S, 0, 0, -0.42);
  add(B, rbox(1.5, 0.5, 0.62, 0.04), wood, 0, 0.25, 0);                       // Theke
  for (let k = 0; k < 7; k++) add(B, rbox(0.012, 0.42, 0.012, 0.004), dwood, -0.6 + k * 0.2, 0.25, 0.315);
  add(B, rbox(1.6, 0.05, 0.72, 0.02), dwood, 0, 0.52, 0.03);                  // Thekenbrett
  add(B, rbox(1.5, 0.62, 0.06, 0.03), dwood, 0, 0.85, -0.29);                 // Rückwand
  for (const sx of [-1, 1]) add(B, rbox(0.08, 0.9, 0.08, 0.03), wood, sx * 0.76, 0.98, 0.3);
  const rf = new THREE.Shape(); rf.moveTo(-0.95, 0); rf.lineTo(0.95, 0); rf.lineTo(0, 0.42); rf.closePath();
  const rg = new THREE.ExtrudeGeometry(rf, {depth: 0.86, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 3}); rg.translate(0, 0, -0.43);
  add(B, rg, dwood, 0, 1.42, 0.02);
  const sr = new THREE.Shape(); sr.moveTo(-0.9, 0.02); sr.lineTo(0.9, 0.02); sr.lineTo(0, 0.4); sr.closePath();
  add(B, new THREE.ExtrudeGeometry(sr, {depth: 0.9, bevelEnabled: true, bevelSize: 0.035, bevelThickness: 0.03, bevelSegments: 3}).translate(0, 0, -0.45), snow, 0, 1.45, 0.02);
  add(B, rbox(1.36, 0.24, 0.05, 0.03), clay(0x2f6a4a), 0, 1.3, 0.36);          // grünes Schild
  decal(B, 1.3, 0.22, tex(1300, 220, (g, w, h) => T2(g, 'Glühwein', w / 2, h / 2 + 6, '800 160px "Inter Tight"', '#fff6e0')), 0, 1.3, 0.388, {bump: 0.2, glow: 0.25});
  for (let i = 0; i < 13; i++) {const x = -0.72 + i * 0.12, y = 1.14 - Math.sin(i / 12 * PI) * 0.06;
    add(B, new THREE.SphereGeometry(0.024, 10, 8), new THREE.MeshStandardMaterial({color: 0xffe3a0, emissive: 0xffd27a, emissiveIntensity: 1.0}), x, y, 0.34).castShadow = false;}
  {const P = grp(B, -0.35, 0.545, -0.05); add(P, new THREE.CylinderGeometry(0.2, 0.18, 0.3, 32), clay(0xc9ccd6, {roughness: 0.45, metalness: 0.35, bumpScale: 0.5}), 0, 0.15, 0);
    add(P, new THREE.CylinderGeometry(0.185, 0.185, 0.01, 32), clay(0x6e1a28, {bumpScale: 0.4}), 0, 0.29, 0);
    const k = add(P, new THREE.CylinderGeometry(0.012, 0.012, 0.45, 8), clay(0x9aa0ad, {metalness: 0.3}), 0.08, 0.38, 0); k.rotation.z = -0.3;}
  [[0.2, 0], [0.33, 0.05], [0.46, -0.02]].forEach(([x, z], i) => {const c = grp(B, x, 0.545, z); add(c, new THREE.CylinderGeometry(0.055, 0.048, 0.12, 20), clay([0xf6f4f8, 0x9cc8f2, 0xf2a7c3][i]), 0, 0.06, 0);});
  person(B, 0.02, -0.12, {body: 0x58b48c, s: 1.15, y: 0.2, hair: 0x3b2a20});
  // vorn der große Becher mit Glühwein und Dampf
  const M = grp(S, -0.42, 0, 0.42, 0.35); M.scale.setScalar(1.25);
  add(M, new THREE.CylinderGeometry(0.2, 0.17, 0.4, 36), clay(0xf6f4f8), 0, 0.2, 0);
  add(M, new THREE.CylinderGeometry(0.205, 0.205, 0.03, 36), clay(0xf6f4f8), 0, 0.4, 0); add(M, new THREE.CylinderGeometry(0.17, 0.17, 0.012, 36), clay(0x7a1a2c, {roughness: 0.3, bumpScale: 0.3}), 0, 0.414, 0);
  {const h = add(M, new THREE.TorusGeometry(0.09, 0.03, 12, 24, PI), clay(0xf6f4f8), 0.18, 0.21, 0); h.rotation.z = -PI / 2;}
  add(M, new THREE.TorusGeometry(0.2, 0.018, 10, 40).rotateX(PI / 2), clay(PAL.sky), 0, 0.3, 0);
  for (const [dx, k] of [[-0.06, 0], [0.05, 1]]) {const P = []; for (let i = 0; i <= 8; i++) P.push(new THREE.Vector3(dx + Math.sin(i * 0.9 + k * 2) * 0.035, 0.46 + i * 0.04, 0)); const st = add(M, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 40, 0.016, 8), clay(0xffffff, {transparent: true, opacity: 0.8})); st.castShadow = false;}
  // das rote Preisschild „5 €“ lehnt am Becher
  const Tg = grp(S, 0.18, 0, 0.58, -0.25); const tg = add(Tg, rbox(0.42, 0.3, 0.05, 0.04), redClay(), 0, 0.17, 0); tg.rotation.x = -0.18;
  {const d = decal(Tg, 0.38, 0.24, tex(380, 240, (g, w, h) => T2(g, '5 €', w / 2, h / 2 + 6, '800 170px "Inter Tight"', '#ffffff')), 0, 0.175, 0.03, {bump: 0.2}); d.rotation.x = -0.18;}
  coins(S, 0.75, 0.45, 6); coins(S, 0.98, 0.5, 3);
  for (const [x, z, r] of [[-1.2, 0.7, 0.12], [1.25, 0.72, 0.1], [-1.15, -0.1, 0.09], [1.2, -0.2, 0.08]]) {const b = add(S, new THREE.SphereGeometry(r, 18, 12), snow, x, 0.0, z); b.scale.y = 0.45;}
  VIEW = {az: -0.28, el: 0.4, fov: 24};
};

// ------------------------------------------------------------------ Foto-Beiträge (Slides, 22.11.2026): Hauptmotive, kleine Symbole und Deko
const extr = (shape, d = 0.08) => {const g = new THREE.ExtrudeGeometry(shape, {depth: d, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 3, curveSegments: 16}); g.center(); return g;};
const tubeM = (pts, r, m) => add(S, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), 80, r, 14, false), m);
function battery(par, x, z, s = 1, fill = 4) {const B = grp(par, x, 0, z); B.scale.setScalar(s);
  add(B, rbox(0.5, 0.06, 0.5, 0.025), clay(PAL.dark), 0, 0.03, 0);
  for (let i = 0; i < 5; i++) add(B, rbox(0.46, 0.17, 0.46, 0.04), i < fill ? clay(PAL.mint) : glass(0xe8f4ff, 0.35), 0, 0.06 + 0.09 + i * 0.185, 0);
  add(B, rbox(0.5, 0.05, 0.5, 0.025), clay(PAL.dark), 0, 0.06 + 5 * 0.185 + 0.01, 0); add(B, rbox(0.2, 0.08, 0.2, 0.03), clay(PAL.dark), 0, 0.06 + 5 * 0.185 + 0.07, 0); return B;}
function phone(par, x, y, z, s, screen) {const P = grp(par, x, y, z); P.scale.setScalar(s); add(P, rbox(0.62, 1.2, 0.08, 0.1), clay(PAL.dark), 0, 0, 0);
  decal(P, 0.54, 1.08, tex(540, 1080, screen), 0, 0, 0.042, {bump: 0.15, glow: 0.25}); return P;}
function clock(par, x, z, s, col, face) {const C = grp(par, x, 0, z); C.scale.setScalar(s); const m = clay(col);
  const body = add(C, new THREE.CylinderGeometry(0.32, 0.32, 0.18, 40).rotateX(PI / 2), m, 0, 0.42, 0);
  decal(C, 0.5, 0.5, tex(400, 400, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.beginPath(); g.arc(w / 2, h / 2, w / 2, 0, 7); g.fill(); face(g, w, h);}), 0, 0.42, 0.092, {bump: 0.15});
  for (const sx of [-1, 1]) {add(C, new THREE.SphereGeometry(0.1, 20, 12, 0, PI * 2, 0, PI / 2), m, sx * 0.2, 0.7, 0).rotation.z = -sx * 0.5; add(C, new THREE.CylinderGeometry(0.025, 0.03, 0.16, 10), clay(PAL.dark), sx * 0.2, 0.12, 0).rotation.z = sx * 0.4;}
  return C;}
function cup(par, x, z, s, col) {const C = grp(par, x, 0, z); C.scale.setScalar(s); add(C, new THREE.CylinderGeometry(0.2, 0.16, 0.36, 32), clay(col), 0, 0.18, 0);
  add(C, new THREE.CylinderGeometry(0.17, 0.17, 0.02, 32), clay(0x6b4a2a, {bumpScale: 0.5}), 0, 0.35, 0); const h = add(C, new THREE.TorusGeometry(0.09, 0.03, 12, 24), clay(col), 0.21, 0.19, 0); h.rotation.y = 0;
  add(C, new THREE.CylinderGeometry(0.28, 0.28, 0.03, 32), clay(PAL.cream), 0, 0.015, 0); return C;}
function loaf(par, x, y, z, s, ry = 0) {const L = grp(par, x, y, z, ry); L.scale.setScalar(s); const b = add(L, new THREE.SphereGeometry(0.5, 40, 24), clay(0xd99a55), 0, 0, 0); b.scale.set(1, 0.55, 0.6);
  for (let i = 0; i < 3; i++) {const c = add(L, new THREE.SphereGeometry(0.1, 16, 10), clay(0xf0cf95), -0.22 + i * 0.22, 0.255, 0); c.scale.set(0.35, 0.18, 1.5); c.rotation.y = 0.5;} return L;}
function slice(par, x, y, z, s, rx = 0) {const L = grp(par, x, y, z); L.scale.setScalar(s); L.rotation.x = rx; const sh = new THREE.Shape(); sh.moveTo(-0.22, -0.2); sh.lineTo(0.22, -0.2); sh.lineTo(0.24, 0.05);
  sh.absarc(0, 0.08, 0.24, 0, PI, false); sh.lineTo(-0.22, -0.2); add(L, extr(sh, 0.04), [clay(0xf3dfb4), clay(0xb87a3c)], 0, 0, 0); return L;}
const star = (r1 = 0.3, r2 = 0.14) => {const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) {const a = PI / 2 + i * PI / 5, r = i % 2 ? r2 : r1; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r);} return sh;};
const heart = () => {const sh = new THREE.Shape(); sh.moveTo(0, -0.28); sh.bezierCurveTo(-0.45, 0.0, -0.3, 0.32, 0, 0.14); sh.bezierCurveTo(0.3, 0.32, 0.45, 0.0, 0, -0.28); return sh;};

MOTIFS.slide_akku = () => {   // Handy auf dem Ständer zeigt 80 %, daneben ein großer Knete-Akku mit vier von fünf Feldern, rotes Ladekabel zum Stecker
  plinth(2.7, 1.8, [[-1, -1], [1, 1]]);
  add(S, rbox(0.5, 0.08, 0.36, 0.03), clay(PAL.lilac), -0.45, 0.04, 0.05); const st = add(S, rbox(0.42, 0.5, 0.06, 0.03), clay(PAL.lilac), -0.45, 0.3, -0.12); st.rotation.x = -0.3;
  const P = phone(S, -0.45, 0.68, 0.02, 0.95, (g, w, h) => {g.fillStyle = '#eef6ff'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3e3f5a'; g.lineWidth = 16; g.beginPath(); g.roundRect(120, 300, 300, 520, 40); g.stroke();
    g.fillStyle = '#3e3f5a'; g.fillRect(220, 268, 100, 34); g.fillStyle = '#58b48c'; g.beginPath(); g.roundRect(142, 426, 256, 372, 22); g.fill(); T2(g, '80 %', w / 2, 950, '800 120px "Inter Tight"', '#2b2b38'); T2(g, '9:41', w / 2, 120, '600 60px Poppins', '#3e3f5a');});
  P.rotation.x = -0.3;
  battery(S, 0.55, -0.1, 1.15, 4);
  {const pl = grp(S, -1.05, 0, 0.55); add(pl, rbox(0.22, 0.16, 0.26, 0.05), clay(0xfbf8f1), 0, 0.08, 0); for (const sx of [-1, 1]) add(pl, new THREE.CylinderGeometry(0.018, 0.018, 0.1, 10).rotateX(PI / 2), clay(0xc9c3b8, {metalness: 0.4, roughness: 0.4}), sx * 0.05, 0.08, -0.17);}
  tubeM([[-0.45, 0.11, 0.24], [-0.5, 0.04, 0.45], [-0.75, 0.035, 0.62], [-1.05, 0.08, 0.66]], 0.028, redClay());
  VIEW = {az: -0.25, el: 0.28, fov: 24};
};
MOTIFS.slide_nap = () => {   // Knetfigur schläft auf dem Sofa unter einer Decke, Zzz darüber, roter Wecker auf 20 Minuten, Kaffeetasse
  plinth(2.7, 1.8, [[-1, -1], [1, 1]]);
  const So = grp(S, -0.15, 0, -0.1); add(So, rbox(1.6, 0.3, 0.7, 0.1), clay(PAL.sky), 0, 0.2, 0); add(So, rbox(1.6, 0.5, 0.2, 0.1), clay(PAL.sky), 0, 0.5, -0.27);
  for (const sx of [-1, 1]) add(So, rbox(0.2, 0.45, 0.7, 0.09), clay(PAL.sky), sx * 0.75, 0.3, 0); for (const sx of [-1, 1]) add(So, new THREE.CylinderGeometry(0.03, 0.03, 0.06, 10), clay(PAL.dark), sx * 0.7, 0.03, 0.28);
  const pil = add(So, rbox(0.34, 0.14, 0.42, 0.07), clay(0xfbf8f1), -0.52, 0.42, 0.02); pil.rotation.z = 0.25;
  const P = person(So, -0.02, 0.05, {body: PAL.mint, hair: 0x3b2a20, s: 1.15}); P.rotation.z = PI / 2; P.position.set(0.02, 0.45, 0.04);
  const bl = add(So, rbox(0.72, 0.2, 0.5, 0.08), clay(PAL.lilac), 0.02, 0.47, 0.04);
  const zz = clay(PAL.deep, {bumpScale: 1}); [[0.16, -0.35, 0.95], [0.12, -0.15, 1.18], [0.09, 0.02, 1.36]].forEach(([sz, x, y]) => {const t = text3d(So, 'Z', sz, 0.05, zz); t.position.set(x, y, 0.05); t.rotation.z = 0.15;});
  const tb = grp(S, 0.95, 0, 0.25); add(tb, new THREE.CylinderGeometry(0.28, 0.28, 0.05, 32), clay(0xc49a64), 0, 0.42, 0); add(tb, new THREE.CylinderGeometry(0.04, 0.05, 0.4, 12), clay(0xb08a5a), 0, 0.2, 0); add(tb, new THREE.CylinderGeometry(0.16, 0.18, 0.03, 24), clay(0xb08a5a), 0, 0.015, 0);
  const ck = clock(tb, -0.05, -0.05, 0.42, RED, (g, w, h) => {T2(g, '20', w / 2, h / 2 + 8, '800 150px "Inter Tight"', '#2b2b38'); T2(g, 'min', w / 2, h / 2 + 100, '600 44px Poppins', '#6a6a7a');}); ck.position.y = 0.44; ck.children.forEach(c => {if (c.material && c.material.color && c.material.color.getHex() === RED) c.material = redClay();});
  cup(tb, 0.13, 0.12, 0.32, PAL.yellow).position.y = 0.445;
  VIEW = {az: -0.25, el: 0.3, fov: 24};
};
MOTIFS.slide_brot = () => {   // Brotlaib und Scheiben auf dem Holzbrett, dahinter ein Kühlschrank mit rotem Verbotsschild, rechts der Tontopf
  plinth(2.7, 1.8, [[-1, -1], [1, 1]]);
  const F = grp(S, -0.75, 0, -0.35); add(F, rbox(0.75, 1.5, 0.6, 0.1), clay(0xf6f4f8), 0, 0.75, 0); add(F, rbox(0.71, 0.02, 0.02, 0.008), clay(0xd6d2dc), 0, 1.02, 0.3);
  for (const y of [0.75, 1.25]) add(F, rbox(0.05, 0.22, 0.05, 0.02), clay(0xc9c3b8), 0.27, y, 0.32);
  {const N = grp(F, -0.02, 0.6, 0.31); add(N, new THREE.TorusGeometry(0.2, 0.04, 14, 40), redClay(), 0, 0, 0); const sl = add(N, rbox(0.38, 0.06, 0.05, 0.02), redClay(), 0, 0, 0); sl.rotation.z = -PI / 4;
    const lb = loaf(N, 0, 0, -0.02, 0.28); lb.rotation.x = PI / 2.4;}
  add(S, rbox(1.2, 0.06, 0.62, 0.03), clay(0xc49a64), 0.25, 0.03, 0.3); loaf(S, 0.05, 0.22, 0.3, 0.95, 0.2);
  [0, 1, 2].forEach(i => {const sl = slice(S, 0.62 + i * 0.07, 0.27, 0.33, 0.9); sl.rotation.y = -0.6;});
  {const T = grp(S, 0.95, 0, -0.35); add(T, new THREE.CylinderGeometry(0.3, 0.25, 0.5, 32), clay(0xc8794f), 0, 0.25, 0); add(T, new THREE.CylinderGeometry(0.33, 0.33, 0.08, 32), clay(0xb86a42), 0, 0.53, 0); add(T, new THREE.SphereGeometry(0.06, 16, 10), clay(0xb86a42), 0, 0.6, 0);}
  VIEW = {az: -0.22, el: 0.3, fov: 24};
};
// kleine Symbole für die zweite Slide (ohne Platte)
MOTIFS.ic_akku1 = () => {battery(S, 0, 0, 1, 4); VIEW = {az: -0.35, el: 0.3, fov: 24};};
MOTIFS.ic_akku2 = () => {const m = clay(0xfbf8f1); add(S, new THREE.CylinderGeometry(0.09, 0.09, 0.9, 24), m, 0, 0.65, 0); add(S, new THREE.SphereGeometry(0.17, 24, 16), clay(0xf28c5a), 0, 0.17, 0);
  add(S, new THREE.CylinderGeometry(0.045, 0.045, 0.75, 16), clay(0xf28c5a), 0, 0.55, 0.03); const sun = add(S, new THREE.SphereGeometry(0.22, 24, 16), clay(PAL.yellow), 0.42, 0.95, -0.1);
  for (let i = 0; i < 8; i++) {const a = i * PI / 4, r = add(S, new THREE.ConeGeometry(0.05, 0.14, 10), clay(PAL.yellow), 0.42 + Math.cos(a) * 0.33, 0.95 + Math.sin(a) * 0.33, -0.1); r.rotation.z = a - PI / 2;} VIEW = {az: -0.2, el: 0.15, fov: 24};};
MOTIFS.ic_akku3 = () => {phone(S, 0, 0.6, 0, 0.9, (g, w, h) => {g.fillStyle = '#eef6ff'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3e3f5a'; g.lineWidth = 16; g.beginPath(); g.roundRect(120, 300, 300, 520, 40); g.stroke();
    g.fillStyle = '#3e3f5a'; g.fillRect(220, 268, 100, 34); g.fillStyle = '#f28c5a'; g.beginPath(); g.roundRect(142, 724, 256, 74, 18); g.fill(); T2(g, '20 %', w / 2, 950, '800 120px "Inter Tight"', '#2b2b38');}); VIEW = {az: -0.3, el: 0.15, fov: 24};};
MOTIFS.ic_nap1 = () => {clock(S, 0, 0, 1, PAL.sky, (g, w, h) => {T2(g, '20', w / 2, h / 2 + 8, '800 150px "Inter Tight"', '#2b2b38'); T2(g, 'min', w / 2, h / 2 + 100, '600 44px Poppins', '#6a6a7a');}); VIEW = {az: -0.3, el: 0.2, fov: 24};};
MOTIFS.ic_nap2 = () => {cup(S, 0, 0, 1, PAL.yellow); for (let i = 0; i < 3; i++) add(S, new THREE.SphereGeometry(0.06 - i * 0.01, 14, 10), clay(0xfbf8f1), 0.03 * Math.sin(i * 2), 0.48 + i * 0.13, 0); VIEW = {az: -0.3, el: 0.3, fov: 24};};
MOTIFS.ic_nap3 = () => {add(S, new THREE.SphereGeometry(0.3, 28, 18), clay(PAL.yellow), 0, 0, 0); for (let i = 0; i < 10; i++) {const a = i * PI / 5, r = add(S, new THREE.ConeGeometry(0.06, 0.18, 10), clay(0xf6b38f), Math.cos(a) * 0.45, Math.sin(a) * 0.45, 0); r.rotation.z = a - PI / 2;} VIEW = {az: -0.2, el: 0.1, fov: 24};};
MOTIFS.ic_brot1 = () => {add(S, new THREE.CylinderGeometry(0.3, 0.25, 0.5, 32), clay(0xc8794f), 0, 0.25, 0); add(S, new THREE.CylinderGeometry(0.33, 0.33, 0.08, 32), clay(0xb86a42), 0, 0.53, 0); add(S, new THREE.SphereGeometry(0.06, 16, 10), clay(0xb86a42), 0, 0.6, 0); VIEW = {az: -0.3, el: 0.3, fov: 24};};
MOTIFS.ic_brot2 = () => {[0, 1, 2].forEach(i => slice(S, -0.12 + i * 0.12, 0.25, 0, 1)); add(S, rbox(0.62, 0.6, 0.3, 0.06), glass(0xd6ecff, 0.4), 0, 0.27, 0); add(S, rbox(0.66, 0.06, 0.06, 0.02), clay(PAL.sky), 0, 0.6, 0);
  const fl = add(S, extr(star(0.12, 0.05), 0.02), clay(0xffffff), 0.32, 0.55, 0.16); fl.scale.setScalar(1); VIEW = {az: -0.3, el: 0.2, fov: 24};};
MOTIFS.ic_brot3 = () => {add(S, rbox(0.8, 0.55, 0.55, 0.08), clay(0xf6f4f8), 0, 0.3, 0); decal(S, 0.6, 0.32, tex(600, 320, (g, w, h) => {g.fillStyle = '#3e3f5a'; g.beginPath(); g.roundRect(0, 0, w, h, 30); g.fill(); g.fillStyle = '#f6a04d'; g.beginPath(); g.roundRect(30, 40, w - 60, h - 80, 20); g.fill();}), -0.05, 0.3, 0.28, {glow: 0.6});
  for (let i = 0; i < 2; i++) add(S, new THREE.CylinderGeometry(0.04, 0.04, 0.03, 16).rotateX(PI / 2), clay(PAL.dark), 0.33, 0.42 - i * 0.12, 0.28); VIEW = {az: -0.3, el: 0.2, fov: 24};};
// Deko
MOTIFS.d_star = () => {add(S, extr(star(), 0.08), clay(PAL.yellow)); VIEW = {az: -0.4, el: 0.2, fov: 24};};
MOTIFS.d_heart = () => {add(S, extr(heart(), 0.1), clay(PAL.pink)); VIEW = {az: -0.4, el: 0.2, fov: 24};};
MOTIFS.d_flower = () => {for (let i = 0; i < 5; i++) {const a = i * 2 * PI / 5; add(S, new THREE.SphereGeometry(0.13, 20, 14), clay(0xf7a8c8), Math.cos(a) * 0.15, Math.sin(a) * 0.15, 0).scale.z = 0.5;} add(S, new THREE.SphereGeometry(0.09, 20, 14), clay(PAL.yellow), 0, 0, 0.04); VIEW = {az: -0.3, el: 0.25, fov: 24};};
MOTIFS.d_blob = () => {add(S, new THREE.SphereGeometry(0.2, 24, 16), clay(PAL.mint)); VIEW = {az: -0.3, el: 0.3, fov: 24};};
MOTIFS.d_wave = () => {const P = []; for (let i = 0; i <= 20; i++) P.push([-0.5 + i * 0.05, Math.sin(i / 20 * PI * 2) * 0.1, 0]); tubeM(P, 0.04, clay(PAL.yellow)); VIEW = {az: -0.2, el: 0.2, fov: 24};};

MOTIFS.gutschein = () => {   // Dein Gutschein läuft ab: der 50-€-Gutschein lehnt vor seinem Umschlag und trägt den roten Abdruck „ABGELAUFEN“ (roter Faden wie der Stempel im Video), rechts der Holzstempel und der Abreißkalender mit dem 31. Dezember, links das Geschenk
  plinth(2.7, 1.8, [[-1, 1], [1, -1]]);
  const lean = (x, z, ry, rx) => {const G = grp(S, x, 0, z, ry); const L = new THREE.Group(); L.rotation.x = rx; G.add(L); return L;};
  // Umschlag aus Packpapier, leicht nach hinten gelehnt, mit aufgemalter Lasche
  {const E = lean(-0.2, -0.16, 0.08, -0.16), kraft = clay(0xf0b777, {bumpScale: 1.4});
    add(E, rbox(1.12, 0.66, 0.07, 0.03), kraft, 0, 0.33, 0);
    decal(E, 1.08, 0.62, tex(1080, 620, (g, w, h) => {g.fillStyle = 'rgba(176,112,52,0.35)'; g.beginPath(); g.moveTo(6, 6); g.lineTo(w - 6, 6); g.lineTo(w / 2, h * 0.58); g.closePath(); g.fill();
      g.strokeStyle = 'rgba(150,92,40,0.55)'; g.lineWidth = 7; g.lineJoin = 'round'; g.stroke(); g.beginPath(); g.moveTo(6, h - 6); g.lineTo(w * 0.4, h * 0.45); g.moveTo(w - 6, h - 6); g.lineTo(w * 0.6, h * 0.45); g.stroke();}), 0, 0.33, 0.037, {bump: 0.3});}
  // der Gutschein: türkiser Abschnitt mit Geschenk-Symbol, cremefarbene Karte mit „GUTSCHEIN 50 €“, darüber der rote Stempelabdruck
  {const V = lean(-0.02, 0.24, -0.06, -0.2), VW = 1.22, VH = 0.62;
    add(V, rbox(VW, VH, 0.035, 0.03), clay(0xfbf3e2, {bumpScale: 0.9}), 0, VH / 2 + 0.01, 0);
    add(V, rbox(0.3, VH + 0.004, 0.04, 0.03), clay(0x2f8a7c, {bumpScale: 0.9}), -VW / 2 + 0.15, VH / 2 + 0.01, 0);
    decal(V, 0.22, 0.22, tex(400, 400, (g, w, h) => {g.fillStyle = '#fbf3e2'; g.fillRect(70, 150, 260, 190); g.fillRect(50, 100, 300, 60);
      g.fillStyle = '#2f8a7c'; g.fillRect(185, 100, 30, 240); g.strokeStyle = '#fbf3e2'; g.lineWidth = 26; for (const sx of [-1, 1]) {g.beginPath(); g.ellipse(200 + sx * 52, 70, 50, 32, sx * 0.4, 0, 7); g.stroke();}}), -VW / 2 + 0.15, VH / 2 + 0.01, 0.022, {bump: 0.3});
    decal(V, 0.86, 0.58, tex(1720, 1160, (g, w, h) => {T2(g, 'GUTSCHEIN', w / 2, 200, '800 170px "Inter Tight"', '#2f8a7c'); T2(g, '50 €', w / 2, 520, '800 400px "Inter Tight"', '#2b2b38');}), 0.15, VH / 2 + 0.01, 0.019, {bump: 0.3});
    decal(V, 0.56, 0.205, tex(1320, 480, (g, w, h) => {g.translate(w / 2, h / 2); g.rotate(-0.08); g.strokeStyle = '#E01E2B'; g.lineWidth = 30; g.strokeRect(-600, -190, 1200, 380); g.lineWidth = 12; g.strokeRect(-560, -150, 1120, 300);
      T2(g, 'ABGELAUFEN', 0, 10, '800 168px "Inter Tight"', '#E01E2B'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < 1800; i++) {g.fillStyle = `rgba(0,0,0,${0.3 + R() * 0.6})`; g.beginPath(); g.arc(R() * w, R() * h, 1 + R() * 5, 0, 7); g.fill();}}), 0.16, 0.14, 0.021, {bump: 0.2, glow: 0.08});}
  // Holzstempel rechts vorn: Gummiplatte, Holzblock, Griff mit Knauf
  {const T = grp(S, 0.9, 0, 0.45, -0.4), wood = clay(0xc89a64, {bumpScale: 1.6}), dw = clay(0x8a5636, {bumpScale: 1.2});
    add(T, rbox(0.38, 0.03, 0.17, 0.012), clay(0x3e3f5a), 0, 0.015, 0); add(T, rbox(0.4, 0.1, 0.19, 0.03), wood, 0, 0.08, 0);
    add(T, new THREE.CylinderGeometry(0.04, 0.05, 0.2, 20), dw, 0, 0.23, 0); add(T, new THREE.SphereGeometry(0.085, 24, 16), dw, 0, 0.37, 0).scale.y = 0.8;}
  // Abreißkalender rechts hinten: türkise Leiste „DEZ“, großes „31“
  {const C = lean(0.98, -0.36, -0.35, -0.12);
    add(C, rbox(0.42, 0.46, 0.12, 0.03), clay(0xfbf3e2, {bumpScale: 0.9}), 0, 0.23, 0); add(C, rbox(0.43, 0.12, 0.13, 0.03), clay(0x2f8a7c, {bumpScale: 0.9}), 0, 0.42, 0);
    decal(C, 0.36, 0.1, tex(720, 200, (g, w, h) => T2(g, 'DEZEMBER', w / 2, h / 2 + 4, '800 110px "Inter Tight"', '#fbf3e2')), 0, 0.42, 0.068, {bump: 0.2});
    decal(C, 0.34, 0.3, tex(680, 600, (g, w, h) => T2(g, '31', w / 2, h / 2 + 10, '800 460px "Inter Tight"', '#2b2b38')), 0, 0.2, 0.062, {bump: 0.2});}
  // Geschenk links: dunkelblau mit cremefarbenem Band und Schleife
  {const B = grp(S, -0.98, 0, 0.32, 0.35), band = clay(0xf6e6bf, {bumpScale: 0.9}), bs = 0.44;
    add(B, rbox(bs, 0.4, bs, 0.04), clay(0x34508f, {bumpScale: 1.2}), 0, 0.2, 0);
    add(B, rbox(0.08, 0.41, bs + 0.01, 0.02), band, 0, 0.2, 0); add(B, rbox(bs + 0.01, 0.41, 0.08, 0.02), band, 0, 0.2, 0);
    for (const sx of [-1, 1]) {const l = add(B, new THREE.TorusGeometry(0.075, 0.026, 10, 24), band, sx * 0.075, 0.45, 0); l.rotation.set(0, sx * 0.5, sx * 0.5); l.scale.y = 0.75;}
    add(B, new THREE.SphereGeometry(0.035, 14, 10), band, 0, 0.42, 0);}
  VIEW = {az: -0.3, el: 0.42, fov: 24};
};

MOTIFS.silvester = () => {   // So viel Geld verballern wir: die rote Rakete (roter Faden wie im Video) steckt in der Sektflasche und startet aus einem Stapel Geldscheinen, darüber ein pastelliger Funkenstern; rechts die Batterie, links Münzen und Böller
  plinth(2.7, 1.8, [[-1, -1], [1, 1]]);
  // Stapel 50-€-Scheine, leicht verdreht
  const note = (par, x, y, z, ry) => {const N = grp(par, x, y, z, ry); add(N, rbox(0.62, 0.016, 0.33, 0.006), clay(0xf2b880, {bumpScale: 0.7}), 0, 0.008, 0);
    decal(N, 0.6, 0.31, tex(1200, 620, (g, w, h) => {g.strokeStyle = 'rgba(150,90,40,0.55)'; g.lineWidth = 14; g.strokeRect(24, 24, w - 48, h - 48); T2(g, '50', 170, 150, '800 170px "Inter Tight"', 'rgba(120,70,30,0.75)');
      T2(g, '50', w - 150, h - 140, '800 120px "Inter Tight"', 'rgba(120,70,30,0.6)'); g.fillStyle = 'rgba(255,240,220,0.7)'; g.beginPath(); g.arc(w * 0.62, h * 0.48, 150, 0, 7); g.fill(); T2(g, 'EURO', w * 0.62, h * 0.5, '800 64px "Inter Tight"', 'rgba(120,70,30,0.55)');}), 0, 0.0165, 0, {rx: -PI / 2, bump: 0.25});};
  for (let i = 0; i < 6; i++) note(S, -0.12 + (R() - 0.5) * 0.05, i * 0.017, 0.2 + (R() - 0.5) * 0.04, -0.15 + (R() - 0.5) * 0.22);
  // Sektflasche auf dem Geldstapel, darin die rote Rakete
  const B = grp(S, -0.12, 0.102, 0.2), bot = clay(0x5f9e7a, {roughness: 0.55, bumpScale: 0.6});
  add(B, new THREE.CylinderGeometry(0.13, 0.135, 0.5, 32), bot, 0, 0.25, 0); add(B, new THREE.CylinderGeometry(0.05, 0.13, 0.2, 32), bot, 0, 0.6, 0); add(B, new THREE.CylinderGeometry(0.048, 0.05, 0.16, 24), bot, 0, 0.78, 0);
  add(B, new THREE.CylinderGeometry(0.056, 0.05, 0.12, 24), clay(0xe8c86a, {bumpScale: 0.8}), 0, 0.8, 0);
  add(B, new THREE.CylinderGeometry(0.137, 0.137, 0.2, 32, 1, true), clay(0xf6efe0, {bumpScale: 0.7}), 0, 0.28, 0);
  decal(B, 0.16, 0.1, tex(400, 250, (g, w, h) => {T2(g, 'SEKT', w / 2, h / 2 + 6, '800 120px "Inter Tight"', '#3e5a48');}), 0, 0.28, 0.139, {bump: 0.2});
  {const K = grp(B, 0, 0.86, 0, 0); K.rotation.z = -0.1; const st = clay(0xd9b57a, {bumpScale: 1.4});
    add(K, new THREE.CylinderGeometry(0.017, 0.017, 0.62, 10), st, 0, 0.06, 0);   // Stab steckt mittig im Flaschenhals, die Rakete sitzt seitlich daran
    const RX = -0.093; add(K, new THREE.CylinderGeometry(0.075, 0.075, 0.48, 28), redClay(), RX, 0.4, 0); add(K, new THREE.ConeGeometry(0.085, 0.2, 28), redClay(), RX, 0.74, 0);
    for (const y of [0.24, 0.56]) add(K, new THREE.CylinderGeometry(0.078, 0.078, 0.035, 28), clay(0xf6efe0, {bumpScale: 0.6}), RX, y, 0);
    for (let i = 0; i < 4; i++) {if (i === 0) continue; const f = add(K, new THREE.ConeGeometry(0.04, 0.12, 4), redClay(), RX + Math.cos(i * PI / 2) * 0.08, 0.2, Math.sin(i * PI / 2) * 0.08); f.rotation.y = -i * PI / 2; f.scale.z = 0.25;}
    // Funkenstern über der Spitze: Kugeln auf dünnen Spuren in Gold, Rosa, Mint und Himmelblau
    const cols = [0xf7dd7c, 0xf2a7c3, 0x9fe0c6, 0x9cc8f2, 0xffd2a6, 0xc4a8f0], C0 = new THREE.Vector3(RX, 1.24, 0);
    for (let i = 0; i < 26; i++) {const u = (i + 0.5) / 26, th = Math.acos(1 - 2 * u), ph = i * 2.39996, d = new THREE.Vector3(Math.sin(th) * Math.cos(ph), Math.cos(th) * 0.8, Math.sin(th) * Math.sin(ph) * 0.55).normalize();
      const L = 0.4 + R() * 0.1, c = clay(cols[i % cols.length], {bumpScale: 0.8, emissive: cols[i % cols.length], emissiveIntensity: 0.12});
      const tr = add(K, new THREE.CylinderGeometry(0.008, 0.014, L * 0.72, 8), c, 0, 0, 0); tr.position.copy(C0).addScaledVector(d, L * 0.42); tr.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
      add(K, new THREE.SphereGeometry(0.036, 14, 10), c).position.copy(C0).addScaledVector(d, L * 0.84);}
    add(K, new THREE.SphereGeometry(0.06, 18, 12), clay(0xfff2c8, {emissive: 0xffe9a8, emissiveIntensity: 0.35})).position.copy(C0);
    for (let i = 0; i < 5; i++) add(K, new THREE.SphereGeometry(0.016 - i * 0.002, 10, 8), clay(0xf7dd7c, {emissive: 0xf7dd7c, emissiveIntensity: 0.2}), RX + (R() - 0.5) * 0.03, 0.88 + i * 0.05, (R() - 0.5) * 0.03);}
  // Batterie rechts: Kartonwürfel mit 5×5 Rohren, Zündschnur
  {const T = grp(S, 0.78, 0, 0.05, -0.35); add(T, rbox(0.56, 0.42, 0.56, 0.04), clay(0x8fb3e8, {bumpScale: 1.1}), 0, 0.21, 0);
    add(T, rbox(0.57, 0.08, 0.57, 0.03), clay(0xf7dd7c, {bumpScale: 1.0}), 0, 0.3, 0);
    for (let i = 0; i < 5; i++) for (let k = 0; k < 5; k++) {add(T, new THREE.CylinderGeometry(0.038, 0.038, 0.03, 16), clay(0xf6efe0, {bumpScale: 0.6}), -0.2 + i * 0.1, 0.43, -0.2 + k * 0.1); add(T, new THREE.CylinderGeometry(0.024, 0.024, 0.032, 14), clay(0x3e3f5a), -0.2 + i * 0.1, 0.434, -0.2 + k * 0.1);}
    tubeM([[0.98, 0.05, 0.25], [1.08, 0.03, 0.36], [1.12, 0.012, 0.5]].map(([x, y, z]) => [x, y, z]), 0.008, clay(0x8a5636));
    decal(T, 0.4, 0.12, tex(800, 240, (g, w, h) => {T2(g, 'BATTERIE', w / 2, h / 2 + 6, '800 120px "Inter Tight"', '#2b3a64');}), 0, 0.15, 0.282, {bump: 0.2});}
  // Münzen und zwei Böller links vorn
  coins(S, -0.82, 0.5, 6); coins(S, -0.6, 0.62, 3); coins(S, -0.95, 0.22, 2);
  for (const [x, z, ry, c] of [[-0.86, -0.25, 0.5, 0xf2a7c3], [-0.62, -0.38, -0.3, 0x9fe0c6]]) {const G = grp(S, x, 0.045, z, ry);
    add(G, new THREE.CylinderGeometry(0.045, 0.045, 0.26, 20).rotateZ(PI / 2), clay(c, {bumpScale: 0.9}), 0, 0, 0); add(G, new THREE.CylinderGeometry(0.047, 0.047, 0.05, 20).rotateZ(PI / 2), clay(0xf6efe0), 0.05, 0, 0);
    add(G, new THREE.CylinderGeometry(0.007, 0.007, 0.08, 8).rotateZ(PI / 2), clay(0x8a5636), 0.17, 0, 0);}
  // Konfetti auf der Platte
  for (let i = 0; i < 60; i++) {const x = (R() - 0.5) * 2.3, z = (R() - 0.5) * 1.4; if (Math.hypot(x + 0.12, z - 0.2) < 0.42 || (Math.abs(x - 0.78) < 0.42 && Math.abs(z - 0.05) < 0.42) || Math.hypot(x + 0.8, z - 0.45) < 0.3) continue;
    const c = add(S, rbox(0.05, 0.012, 0.025, 0.004), clay([0xf7dd7c, 0xf2a7c3, 0x9fe0c6, 0x9cc8f2, 0xc4a8f0][i % 5], {bumpScale: 0.5}), x, 0.006, z); c.rotation.y = R() * PI;}
  VIEW = {az: -0.28, el: 0.3, fov: 24};
};

MOTIFS.landtag = () => {   // Feueralarm beim Amtseid: am Rednerpult hebt eine Figur die Hand zum Schwur, über dem Notausgang blinkt die rote Blitzleuchte (roter Faden wie im Video), zwei Abgeordnete gehen hinaus, rechts der Koffer mit blauen Schallwellen
  plinth(2.9, 2.0, [[1, -1], [-1, 1]]);
  // Rückwand mit Sockelleiste, Tür zum Notausgang, grünem Schild, Blitzleuchte, Uhr und Anzeigetafel
  const WZ = -0.74;
  add(S, rbox(2.5, 1.0, 0.1, 0.04), clay(0xe9def6, {bumpScale: 1.2}), 0, 0.5, WZ);
  add(S, rbox(2.52, 0.12, 0.12, 0.03), clay(PAL.sage, {bumpScale: 1.2}), 0, 0.06, WZ + 0.01);
  const DX = -0.78; add(S, rbox(0.42, 0.66, 0.05, 0.03), clay(0xfaf6ee), DX, 0.33, WZ + 0.06);
  add(S, rbox(0.34, 0.6, 0.05, 0.025), clay(PAL.peach, {bumpScale: 1.4}), DX, 0.3, WZ + 0.085);
  add(S, new THREE.SphereGeometry(0.022, 12, 10), clay(0xe8c86a), DX + 0.12, 0.3, WZ + 0.12);
  add(S, rbox(0.34, 0.12, 0.04, 0.02), clay(0x58b48c, {bumpScale: 0.9}), DX, 0.76, WZ + 0.07);
  decal(S, 0.3, 0.1, tex(600, 200, (g, w, h) => {g.fillStyle = '#ffffff'; g.lineCap = 'round'; g.strokeStyle = '#ffffff'; g.lineWidth = 16;
    const x = 200, y = 100; g.beginPath(); g.arc(x, y - 52, 15, 0, 7); g.fill(); g.beginPath(); g.moveTo(x - 6, y - 30); g.lineTo(x - 18, y + 12); g.lineTo(x - 48, y + 52); g.moveTo(x - 18, y + 12); g.lineTo(x + 18, y + 30); g.lineTo(x + 12, y + 62);
    g.moveTo(x - 30, y - 12); g.lineTo(x - 6, y - 30); g.lineTo(x + 22, y - 8); g.stroke(); g.beginPath(); g.moveTo(330, 100); g.lineTo(470, 100); g.moveTo(430, 58); g.lineTo(472, 100); g.lineTo(430, 142); g.stroke();}), DX, 0.76, WZ + 0.092, {bump: 0.2});
  // Blitzleuchte: Sockel, rote Kuppel, rote Lichtstrahlen in der Wandebene
  add(S, new THREE.CylinderGeometry(0.075, 0.085, 0.04, 24).rotateX(PI / 2), clay(PAL.dark), DX, 0.91, WZ + 0.07);
  add(S, new THREE.SphereGeometry(0.085, 28, 16, 0, PI * 2, 0, PI / 2).rotateX(PI / 2), clay(RED, {bumpScale: 0.8, emissive: RED, emissiveIntensity: 0.55}), DX, 0.91, WZ + 0.09);
  for (let i = 0; i < 7; i++) {const a = PI * (0.08 + 0.84 * i / 6), r = add(S, new THREE.CapsuleGeometry(0.014, 0.08, 4, 10), redClay(), DX + Math.cos(a) * 0.17, 0.91 + Math.sin(a) * 0.17, WZ + 0.1); r.rotation.z = a - PI / 2;}
  // Uhr und Anzeigetafel „44“
  {const C = grp(S, 0.0, 0.8, WZ + 0.06); add(C, new THREE.CylinderGeometry(0.1, 0.1, 0.03, 32).rotateX(PI / 2), clay(0xfaf6ee), 0, 0, 0); add(C, new THREE.TorusGeometry(0.1, 0.012, 10, 32), clay(PAL.deep), 0, 0, 0.012);
    const h1 = add(C, rbox(0.012, 0.06, 0.01, 0.004), clay(PAL.dark), 0.02, 0.022, 0.02); h1.rotation.z = -0.8; const h2 = add(C, rbox(0.01, 0.085, 0.01, 0.004), clay(PAL.dark), -0.008, 0.04, 0.022); h2.rotation.z = 0.2;}
  add(S, rbox(0.62, 0.4, 0.05, 0.03), clay(PAL.dark), 0.72, 0.58, WZ + 0.07);
  decal(S, 0.56, 0.34, tex(560, 340, (g, w, h) => {T2(g, '44', w / 2, 150, '800 180px "Inter Tight"', '#f7dd7c'); T2(g, 'von 83 Stimmen', w / 2, 285, '800 54px "Inter Tight"', '#9fe0c6');}), 0.72, 0.58, WZ + 0.097, {bump: 0.15, glow: 0.35});
  // Rednerpult mit Mikrofon, dahinter die Figur mit erhobener Schwurhand
  const PX = 0.06, PZ = -0.22;
  person(S, PX, PZ - 0.2, {up: [1], body: 0x6f8fb0, hair: 0x6b4a2a, s: 1.45, ry: 0});
  {const P = grp(S, PX, 0, PZ); add(P, rbox(0.42, 0.46, 0.26, 0.05), clay(PAL.sky, {bumpScale: 1.6}), 0, 0.23, 0); add(P, rbox(0.46, 0.05, 0.3, 0.02), clay(PAL.cream), 0, 0.48, -0.01);
    add(P, rbox(0.43, 0.06, 0.012, 0.005), clay(PAL.yellow), 0, 0.33, 0.131);
    add(P, new THREE.CylinderGeometry(0.008, 0.008, 0.16, 8), clay(PAL.dark), -0.12, 0.56, 0.05).rotation.x = -0.4; add(P, new THREE.SphereGeometry(0.022, 12, 10), clay(PAL.dark), -0.12, 0.63, 0.08);}
  // halbrunde Sitzreihen vor dem Pult, alle Plätze leer, auf zwei Tischen Laptop und Mappe
  const cols = [PAL.mint, PAL.lilac, PAL.yellow, PAL.pink, PAL.sky, PAL.apricot];
  [[0.66, 6], [1.02, 8]].forEach(([r, n], ri) => {for (let k = 0; k < n; k++) {const a = -1.05 + 2.1 * k / (n - 1), x = PX + Math.sin(a) * r, z = PZ + Math.cos(a) * r;
      if (x < -0.98 || x > 1.25) continue; const G = grp(S, x, 0, z, a + PI);
      add(G, rbox(0.17, 0.1, 0.09, 0.025), clay(0xfaf6ee), 0, 0.05 + ri * 0.0, -0.06); add(G, rbox(0.19, 0.025, 0.11, 0.01), clay(PAL.cream), 0, 0.115, -0.06);
      const c = clay(cols[(k + ri * 2) % cols.length]); add(G, rbox(0.11, 0.05, 0.1, 0.02), c, 0, 0.05, 0.06); add(G, rbox(0.11, 0.13, 0.03, 0.015), c, 0, 0.13, 0.11);
      if ((k + ri) % 3 === 0) add(G, rbox(0.07, 0.008, 0.05, 0.003), clay(PAL.deep), 0.02, 0.132, -0.06);}});
  // zwei Abgeordnete gehen zum Notausgang
  person(S, -1.0, -0.28, {body: PAL.pink, hair: PAL.hair[2], ry: face(-1.0, -0.28, DX, WZ + 0.2), s: 1.1});
  person(S, -0.42, -0.5, {body: PAL.mint, hair: PAL.hair[0], ry: face(-0.42, -0.5, DX + 0.1, WZ + 0.25), s: 1.1});
  // Koffer mit blauen Schallwellen rechts vorn
  {const K = grp(S, 1.08, 0, 0.55, -0.5); add(K, rbox(0.22, 0.3, 0.11, 0.04), clay(PAL.apricot, {bumpScale: 1.6}), 0, 0.17, 0);
    add(K, rbox(0.1, 0.025, 0.025, 0.01), clay(PAL.dark), 0, 0.335, 0); for (const sx of [-1, 1]) add(K, rbox(0.016, 0.04, 0.016, 0.006), clay(PAL.dark), sx * 0.05, 0.32, 0);
    for (const sx of [-1, 1]) add(K, new THREE.CylinderGeometry(0.02, 0.02, 0.016, 14).rotateZ(PI / 2), clay(PAL.dark), sx * 0.07, 0.02, 0.0);
    add(K, rbox(0.12, 0.12, 0.012, 0.01), clay(0xd9c3a5), 0, 0.17, 0.058);
    for (let i = 0; i < 3; i++) {const t = add(K, new THREE.TorusGeometry(0.1 + i * 0.07, 0.012, 8, 28, 1.3), clay(0x5b8ef0, {bumpScale: 0.6, emissive: 0x5b8ef0, emissiveIntensity: 0.15}), 0.08, 0.2, 0.06); t.rotation.z = -0.65;}}
  VIEW = {az: -0.3, el: 0.34, fov: 24};
};

MOTIFS.blitzer = () => {   // Teurer als der Blitzer: Straße mit Blitzersäule, deren rote Linse blitzt (roter Faden wie im Video), ein Auto fährt vorbei, vorn links das Handy mit der Blitzer-App-Warnung, rechts der Münzstapel mit dem Bußgeld
  plinth(2.9, 2.0, [[1, -1], [-1, 1]]);
  // Straße mit Mittelstreifen und Bordsteinen, dahinter ein Gehweg
  add(S, rbox(2.7, 0.03, 0.64, 0.012), clay(PAL.street, {bumpScale: 1.4}), 0, 0.015, 0.08);
  for (let k = 0; k < 7; k++) add(S, rbox(0.17, 0.006, 0.035, 0.003), clay(0xf7f1e6), -1.15 + k * 0.38, 0.033, 0.08);
  for (const z of [-0.255, 0.415]) add(S, rbox(2.7, 0.045, 0.04, 0.015), clay(0xfaf6ee), 0, 0.022, z);
  add(S, rbox(2.7, 0.02, 0.34, 0.01), clay(PAL.walk, {bumpScale: 1.6}), 0, 0.01, -0.45);
  // Blitzersäule hinter der Straße: helle Säule, dunkles Fenster mit zwei Linsen, oben die rote Blitzlinse mit Strahlen
  {const BX = 0.58, BZ = -0.47, B = grp(S, BX, 0, BZ);
    add(B, rbox(0.28, 0.06, 0.28, 0.02), clay(PAL.dark), 0, 0.03, 0);
    add(B, rbox(0.22, 1.0, 0.22, 0.07), clay(0xeceaf2, {bumpScale: 1.5}), 0, 0.55, 0);
    add(B, rbox(0.235, 0.05, 0.235, 0.02), clay(PAL.lilac), 0, 0.22, 0);
    add(B, rbox(0.17, 0.36, 0.03, 0.02), clay(PAL.dark), 0, 0.68, 0.105);
    for (const y of [0.6, 0.73]) {add(B, new THREE.CylinderGeometry(0.04, 0.04, 0.02, 24).rotateX(PI / 2), clay(0x6f86b8, {roughness: 0.35, bumpScale: 0.3}), 0, y, 0.122);
      add(B, new THREE.TorusGeometry(0.042, 0.008, 8, 24), clay(0x9aa3c0, {bumpScale: 0.4}), 0, y, 0.124);}
    add(B, new THREE.CylinderGeometry(0.052, 0.052, 0.02, 28).rotateX(PI / 2), clay(PAL.dark), 0, 0.92, 0.112);
    add(B, new THREE.SphereGeometry(0.046, 24, 14, 0, PI * 2, 0, PI / 2).rotateX(PI / 2), clay(RED, {bumpScale: 0.8, emissive: RED, emissiveIntensity: 0.6}), 0, 0.92, 0.122);
    for (let i = 0; i < 8; i++) {const a = PI * (-0.15 + 1.3 * i / 7), r = add(B, new THREE.CapsuleGeometry(0.013, 0.075, 4, 10), redClay(), Math.cos(a) * 0.15, 0.92 + Math.sin(a) * 0.15, 0.13); r.rotation.z = a - PI / 2;}}
  // Bäume auf dem Gehweg
  tree(S, -0.55, -0.48, 1.25); tree(S, 1.15, -0.5, 1.1); tree(S, -1.1, -0.5, 0.95);
  // Auto auf der Straße, links von der Säule, damit nichts verdeckt wird
  {const C = car(S, -0.12, 0.08, PAL.sky, 0, 1.9);
    for (const sz of [-1, 1]) add(C, new THREE.SphereGeometry(0.018, 12, 10), clay(0xfff4c8, {emissive: 0xfff0b0, emissiveIntensity: 0.5, bumpScale: 0.3}), 0.171, 0.07, sz * 0.05);}
  // Handy vorn links auf einem kleinen Ständer, Bildschirm mit der Warnung der Blitzer-App
  {const P = grp(S, -0.86, 0, 0.62, 0.42);
    add(P, rbox(0.3, 0.05, 0.2, 0.025), clay(PAL.deep, {bumpScale: 1.2}), 0, 0.025, -0.02);
    const ph = grp(P, 0, 0.05, 0); ph.rotation.x = -0.2;
    add(ph, rbox(0.4, 0.74, 0.045, 0.06), clay(PAL.dark, {bumpScale: 0.8}), 0, 0.37, 0);
    decal(ph, 0.36, 0.69, tex(520, 1000, (g, w, h) => {g.fillStyle = '#f7c948'; g.beginPath(); g.roundRect(0, 0, w, h, 60); g.fill();
      g.fillStyle = '#3e3f5a'; g.beginPath(); g.arc(w / 2, 330, 150, 0, 7); g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(w / 2 - 92, 270, 184, 130, 26); g.fill(); g.beginPath(); g.roundRect(w / 2 - 40, 246, 80, 40, 12); g.fill();
      g.fillStyle = '#3e3f5a'; g.beginPath(); g.arc(w / 2, 336, 44, 0, 7); g.fill(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(w / 2, 336, 24, 0, 7); g.fill();
      T2(g, 'Blitzer', w / 2, 600, '800 104px "Inter Tight"', '#2b2b38'); T2(g, 'in 300 m', w / 2, 730, '800 92px "Inter Tight"', '#2b2b38');
      g.fillStyle = 'rgba(43,43,56,0.16)'; g.beginPath(); g.roundRect(w / 2 - 70, 900, 140, 16, 8); g.fill();}), 0, 0.37, 0.024, {bump: 0.15, glow: 0.3});}
  // Münzstapel rechts vorn und ein Bußgeldzettel
  coins(S, 1.0, 0.6, 8); coins(S, 1.22, 0.5, 5); coins(S, 1.2, 0.76, 3);
  {const Z = grp(S, 0.6, 0, 0.74, -0.3); const pp = grp(Z, 0, 0.0, 0); pp.rotation.x = -1.25;
    add(pp, rbox(0.3, 0.2, 0.012, 0.01), clay(0xfbfaf6, {bumpScale: 0.8}), 0, 0.1, 0);
    decal(pp, 0.28, 0.18, tex(560, 360, (g, w, h) => {T2(g, 'Bußgeld', w / 2, 90, '800 64px "Inter Tight"', '#6a6a80'); T2(g, '75 €', w / 2, 230, '800 150px "Inter Tight"', '#2b2b38');}), 0, 0.1, 0.008, {bump: 0.15});}
  VIEW = {az: -0.3, el: 0.34, fov: 24};
};

MOTIFS.hunderttage = () => {   // Siegmunds 100-Tage-Plan: Halbrund mit Sitzen in Fraktionsfarben (AfD blau rechts), dahinter die Tafel „100-Tage-Programm“, auf der der rote Stift zwei Punkte abhakt (roter Faden wie im Video), links der Kalender „100 Tage“
  plinth(2.9, 2.0, [[1, -1], [-1, 1]]);
  const WZ = -0.66, CX = 0.0, CZ = 0.62;
  // Tafel „100-Tage-Programm“ auf zwei Beinen, zehn Punkte, zwei davon rot abgehakt
  {const B = grp(S, 0.32, 0, WZ);
    for (const sx of [-1, 1]) add(B, rbox(0.06, 0.42, 0.06, 0.02), clay(PAL.deep, {bumpScale: 1.2}), sx * 0.36, 0.21, 0);
    add(B, rbox(0.98, 0.98, 0.07, 0.05), clay(0xfaf6ee, {bumpScale: 1.3}), 0, 0.86, 0);
    add(B, rbox(1.0, 0.05, 0.12, 0.02), clay(PAL.lilac, {bumpScale: 1.2}), 0, 0.37, 0.03);
    decal(B, 0.9, 0.9, tex(900, 900, (g, w, h) => {T2(g, '100-Tage-Programm', 70, 92, '800 70px "Inter Tight"', '#2b2b38', 'left');
      g.fillStyle = 'rgba(43,43,56,0.25)'; g.fillRect(70, 140, 760, 6);
      const L = [560, 470, 610, 420, 640, 500, 450, 580, 520, 380];
      for (let i = 0; i < 10; i++) {const y = 200 + i * 66; g.lineWidth = 7; g.strokeStyle = '#3e3f5a'; g.strokeRect(74, y - 20, 40, 40);
        g.fillStyle = i === 5 || i === 6 ? 'rgba(43,43,56,0.55)' : 'rgba(43,43,56,0.28)'; g.beginPath(); g.roundRect(144, y - 10, L[i], 20, 10); g.fill();}
      g.strokeStyle = '#E01E2B'; g.lineWidth = 15; g.lineCap = 'round'; g.lineJoin = 'round';
      for (const i of [5, 6]) {const y = 200 + i * 66; g.beginPath(); g.moveTo(66, y - 2); g.lineTo(92, y + 24); g.lineTo(138, y - 34); g.stroke();}}), 0, 0.86, 0.037, {bump: 0.2});
    // roter Stift lehnt rechts unten an der Tafel, die Spitze zeigt auf den zweiten Haken
    const P = grp(B, 0, 0, 0); P.rotation.set(0, 0, -2.18);
    add(P, new THREE.CapsuleGeometry(0.035, 0.42, 6, 16), redClay(), 0, 0.0, 0);
    add(P, new THREE.CylinderGeometry(0.037, 0.037, 0.1, 16), clay(PAL.dark), 0, -0.16, 0);
    add(P, new THREE.ConeGeometry(0.028, 0.07, 16).rotateX(PI), clay(PAL.dark), 0, -0.27, 0);
    P.position.set(-0.05, 0.565, 0.09);}
  // Kalender „100 Tage“ links neben der Tafel
  {add(S, rbox(0.56, 0.3, 0.34, 0.06), clay(PAL.lilac, {bumpScale: 1.3}), -0.72, 0.15, WZ + 0.1);
    const K = grp(S, -0.72, 0.3, WZ + 0.1, 0.18);
    add(K, rbox(0.44, 0.52, 0.14, 0.05), clay(0xfaf6ee, {bumpScale: 1.3}), 0, 0.26, 0);
    add(K, rbox(0.45, 0.14, 0.15, 0.04), clay(0x4fa3e0, {bumpScale: 1.1}), 0, 0.46, 0);
    for (const sx of [-1, 1]) add(K, new THREE.TorusGeometry(0.03, 0.01, 8, 16), clay(PAL.dark), sx * 0.12, 0.54, 0);
    decal(K, 0.4, 0.12, tex(400, 120, (g, w, h) => T2(g, 'TAGE', w / 2, h / 2 + 4, '800 72px "Inter Tight"', '#ffffff')), 0, 0.46, 0.077, {bump: 0.15});
    decal(K, 0.4, 0.3, tex(400, 300, (g, w, h) => T2(g, '100', w / 2, h / 2 + 8, '800 190px "Inter Tight"', '#2b2b38')), 0, 0.22, 0.072, {bump: 0.15});}
  // Halbrund mit drei Stufen: 33 Sitze, anteilig wie im Landtag (AfD 16, CDU 6, BSW 2, SPD 3, Grüne 3, Linke 3)
  const seats = []; [[0.5, 9], [0.76, 11], [1.02, 13]].forEach(([r, n], ri) => {for (let k = 0; k < n; k++) {const a = -1.2 + 2.4 * k / (n - 1); seats.push({a, ri, x: CX + Math.sin(a) * r, z: CZ - Math.cos(a) * r});}});
  const COL = [[16, 0x4fa3e0], [6, 0x4a4a58], [2, 0x8e4a7e], [3, 0xd9675f], [3, 0x6cbf55], [3, 0xd65a9c]].flatMap(([n, c]) => Array(n).fill(c));
  seats.sort((p, q) => q.a - p.a).forEach((s_, i) => {const G = grp(S, s_.x, 0, s_.z, PI - s_.a), h = 0.02 + s_.ri * 0.07;
    add(G, rbox(0.24, h, 0.3, 0.02), clay(PAL.cream, {bumpScale: 1.2}), 0, h / 2, 0);
    add(G, rbox(0.19, 0.025, 0.08, 0.01), clay(0xfaf6ee), 0, h + 0.1, -0.09); add(G, rbox(0.17, 0.09, 0.03, 0.012), clay(0xfaf6ee), 0, h + 0.045, -0.11);
    const c = clay(COL[i], {bumpScale: 1.2}); add(G, rbox(0.12, 0.05, 0.1, 0.02), c, 0, h + 0.035, 0.03); add(G, rbox(0.12, 0.13, 0.03, 0.015), c, 0, h + 0.1, 0.085);});
  // Rednerpult in der Mitte vorn
  {const P = grp(S, CX, 0, CZ + 0.12, PI); add(P, rbox(0.24, 0.26, 0.16, 0.04), clay(0xfaf6ee, {bumpScale: 1.4}), 0, 0.13, 0); add(P, rbox(0.27, 0.03, 0.19, 0.012), clay(PAL.lilac), 0, 0.27, 0);}
  tree(S, 1.22, -0.62, 0.95); tree(S, -1.2, -0.2, 0.8);
  VIEW = {az: -0.25, el: 0.42, fov: 24};
};

MOTIFS.ordnungsruf = () => {   // Ordnungsruf im Bundestag: Präsidiumstisch mit großer Messingglocke (schwingt), daneben Geldbündel mit Zettel „2.000 €“, vorn ein Bogen Sitze in Fraktionsfarben, auf einem Platz steckt die rote Nadel (roter Faden wie im Video)
  plinth(2.9, 2.0, [[1, -1], [-1, -1]]);
  const brass = clay(0xd9a63a, {roughness: 0.42, metalness: 0.35, bumpScale: 0.7});
  // Präsidiumstisch hinten, darauf die Glocke und die Geldbündel
  {const D = grp(S, 0, 0, -0.5);
    add(D, rbox(1.9, 0.14, 0.62, 0.06), clay(PAL.cream, {bumpScale: 1.3}), 0, 0.07, 0);
    add(D, rbox(1.7, 0.4, 0.4, 0.06), clay(0x4a5268, {bumpScale: 1.2}), 0, 0.34, 0.0);
    add(D, rbox(1.76, 0.05, 0.46, 0.03), clay(0x5a6378, {bumpScale: 1.1}), 0, 0.56, 0.0);
    // Glocke mit Holzgriff, leicht gekippt, daneben zwei kleine Klang-Bögen
    const G = grp(D, -0.28, 0.585, 0.0); G.rotation.z = 0.32;
    add(G, new THREE.CylinderGeometry(0.11, 0.24, 0.34, 32, 1, false), brass, 0, 0.17, 0);
    add(G, new THREE.TorusGeometry(0.235, 0.025, 10, 32).rotateX(PI / 2), brass, 0, 0.01, 0);
    add(G, new THREE.SphereGeometry(0.11, 24, 16, 0, PI * 2, 0, PI / 2), brass, 0, 0.34, 0);
    add(G, new THREE.CylinderGeometry(0.035, 0.04, 0.12, 16), brass, 0, 0.48, 0);
    add(G, new THREE.CapsuleGeometry(0.06, 0.18, 6, 16), clay(0x8a5a36, {bumpScale: 1.2}), 0, 0.66, 0);
    // zwei Geldbündel übereinander, mit Banderole, und ein Zettel „2.000 €“
    const bill = tex(256, 128, (g, w, h) => {g.fillStyle = '#86bf92'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(40,96,62,0.25)'; for (let x = 0; x < w; x += 12) g.fillRect(x, 0, 4, h); g.fillStyle = '#f5f2ea'; g.fillRect(w * 0.44, 0, w * 0.12, h);});
    for (let k = 0; k < 3; k++) {const B = add(D, rbox(0.5, 0.09, 0.26, 0.03), clay(0xffffff, {map: bill, bumpScale: 0.9}), 0.42 + (k % 2) * 0.03, 0.625 + k * 0.092, 0.02 - k * 0.01); B.rotation.y = -0.12 + k * 0.1;}
    const Z = grp(D, 0.44, 0.92, 0.04); Z.rotation.set(-0.35, -0.1, 0.06);
    add(Z, rbox(0.42, 0.2, 0.02, 0.012), clay(0xfaf6ee, {bumpScale: 1.0}), 0, 0.1, 0);
    decal(Z, 0.38, 0.16, tex(380, 160, (g, w, h) => T2(g, '2.000 €', w / 2, h / 2 + 6, '800 92px "Inter Tight"', '#2b2b38')), 0, 0.1, 0.012, {bump: 0.15});}
  // ein Bogen mit sieben Sitzen in Fraktionsfarben (AfD, CDU/CSU, SPD, Grüne, Linke), die rote Nadel steckt im Platz der Linken
  const COL = [0x4fa3e0, 0x4fa3e0, 0x4a4a58, 0x4a4a58, 0xee7a68, 0x6cbf55, 0xd65a9c], CZ = -0.55; let hot = null;
  COL.forEach((col, k) => {const a = -0.8 + 1.6 * k / 6, r = 1.12, G = grp(S, Math.sin(a) * r, 0, CZ + Math.cos(a) * r, a), h = 0.05; G.scale.setScalar(1.25);
    add(G, rbox(0.3, h, 0.34, 0.02), clay(PAL.cream, {bumpScale: 1.2}), 0, h / 2, 0);
    const c = clay(col, {bumpScale: 1.2}); add(G, rbox(0.2, 0.06, 0.15, 0.025), c, 0, h + 0.04, -0.03); add(G, rbox(0.2, 0.19, 0.045, 0.018), c, 0, h + 0.13, 0.08);
    if (k === 6) hot = {G, h};});
  {const P = grp(hot.G, 0, hot.h + 0.07, -0.03); add(P, new THREE.CylinderGeometry(0.014, 0.014, 0.55, 10), clay(0xd8dde3, {roughness: 0.3, metalness: 0.6, bumpScale: 0.3}), 0, 0.27, 0); add(P, new THREE.SphereGeometry(0.11, 24, 16), redClay(), 0, 0.58, 0);}
  // Rednerpult in der Mitte
  {const P = grp(S, 0, 0, -0.05); add(P, rbox(0.28, 0.3, 0.18, 0.04), clay(0xfaf6ee, {bumpScale: 1.4}), 0, 0.15, 0); add(P, rbox(0.31, 0.03, 0.21, 0.012), clay(PAL.lilac), 0, 0.31, 0);}
  VIEW = {az: -0.18, el: 0.46, fov: 24};
};

MOTIFS.umtausch = () => {   // Umtausch ist kein Recht: Ladentheke mit großem Geschenk (rote Schleife = roter Faden wie im Video), daneben der Kassenbon mit grünem Stempel, vorne die Klapptafel „KULANZ“
  plinth(2.7, 2.0, [[-1, 1], [1, -1]]);
  const DEEPM = clay(PAL.deep);
  {const T = grp(S, 0.05, 0, -0.3); add(T, rbox(1.7, 0.44, 0.6, 0.06), clay(PAL.lilac), 0, 0.22, 0); add(T, rbox(1.78, 0.04, 0.68, 0.02), clay(PAL.cream, {bumpScale: 1.2}), 0, 0.46, 0);
    add(T, rbox(1.5, 0.05, 0.02, 0.015), clay(0xb69be6), 0, 0.2, 0.305);}
  {const G = grp(S, -0.12, 0.48, -0.3), w = 0.62, h = 0.46, d = 0.5, rm = redClay(); add(G, rbox(w, h, d, 0.05), clay(PAL.yellow), 0, h / 2, 0);
    add(G, rbox(w + 0.008, h + 0.008, 0.07, 0.015), rm, 0, h / 2, 0); add(G, rbox(0.07, h + 0.008, d + 0.008, 0.015), rm, 0, h / 2, 0);
    for (const sx of [-1, 1]) {const l = add(G, new THREE.TorusGeometry(0.085, 0.03, 14, 28), rm, sx * 0.085, h + 0.06, 0); l.rotation.y = PI / 2; l.rotation.x = sx * 0.5;}
    add(G, new THREE.SphereGeometry(0.045, 16, 12), rm, 0, h + 0.035, 0);}
  {const R = grp(S, 0.6, 0.48, -0.32); R.rotation.y = -0.22; R.rotation.z = -0.04;
    add(R, rbox(0.4, 0.56, 0.015, 0.01), clay(0xfbfaf6, {bumpScale: 0.6}), 0, 0.29, 0);
    decal(R, 0.38, 0.54, tex(380, 540, (g, w, h) => {T2(g, 'KASSENBON', w / 2, 52, '800 44px "Inter Tight"', '#3e3f5a'); g.fillStyle = '#c9c4bb'; for (let i = 0; i < 4; i++) g.fillRect(40, 100 + i * 36, i % 2 ? 200 : 250, 12);
      g.fillRect(40, 250, w - 80, 4); T2(g, 'Summe', 40, 288, '600 34px Poppins', '#3e3f5a', 'left'); T2(g, '29,99 €', w - 40, 288, '600 34px Poppins', '#3e3f5a', 'right');
      g.save(); g.translate(w / 2, 420); g.rotate(-0.08); g.strokeStyle = '#3f9a63'; g.lineWidth = 9; g.beginPath(); g.roundRect(-150, -62, 300, 124, 18); g.stroke();
      T2(g, 'UMTAUSCH?', 0, -14, '800 46px "Inter Tight"', '#3f9a63'); T2(g, 'NUR KULANZ', 0, 36, '800 36px "Inter Tight"', '#3f9a63'); g.restore();}), 0, 0.29, 0.009, {bump: 0.1});}
  {const F = grp(S, -0.15, 0, 0.5); add(F, rbox(1.26, 0.07, 0.3, 0.03), clay(PAL.cream), 0, 0.035, 0);
    for (const sx of [-1, 1]) {add(F, rbox(0.07, 0.44, 0.08, 0.025), DEEPM, sx * 0.6, 0.29, 0); add(F, new THREE.SphereGeometry(0.045, 18, 12), DEEPM, sx * 0.6, 0.52, 0);}
    add(F, rbox(1.12, 0.4, 0.05, 0.025), clay(0xfbf8f1, {bumpScale: 1}), 0, 0.37, 0);
    const t = text3d(F, 'KULANZ', 0.155, 0.07, DEEPM); t.position.set(0, 0.37, 0.07);}
};
MOTIFS.rundfunk_la = () => {   // Sachsen-Anhalt will die Rundfunkverträge kündigen: sieben Vertragsmappen auf dem Tisch, darüber schwebt der Stempel „GEKÜNDIGT“ und landet nie, rote gestrichelte Linie um die Mappen (roter Faden wie im Video), links die Landesflagge, rechts der Münzstapel mit 18,36 €
  plinth(2.9, 2.0, [[-1, 1]]);
  const TZ = -0.12, TOP = 0.16;
  // Tisch mit blauem Schild „RUNDFUNKSTAATSVERTRÄGE“ an der Vorderkante
  {const T = grp(S, 0, 0, TZ); add(T, rbox(2.5, TOP, 0.78, 0.06), clay(PAL.cream, {bumpScale: 1.3}), 0, TOP / 2, 0);
    add(T, rbox(1.9, 0.09, 0.03, 0.015), clay(0x3d67a8, {bumpScale: 0.9}), 0, 0.08, 0.395);
    decal(T, 1.84, 0.08, tex(1840, 80, (g, w, h) => {g.letterSpacing = '10px'; T2(g, 'RUNDFUNKSTAATSVERTRÄGE', w / 2, h / 2 + 3, '700 52px Poppins', '#ffffff');}), 0, 0.08, 0.412, {bump: 0.1});}
  // sieben Mappen in Blau- und Türkistönen mit weißem Etikett und Griffloch
  const FCOL = [0x2f4f8f, 0x3d67a8, 0x4f86c6, 0x4f9fca, 0x3f9aa6, 0x2e8b84, 0x5aa58f], NAMES = [['Medien'], ['Beitrag'], ['Finan-', 'zierung'], ['ARD'], ['ZDF'], ['Deutsch-', 'landradio'], ['MDR']];
  const FW = 0.27, FH = 0.42, FD = 0.11, GAP = 0.045, X0 = -(7 * FW + 6 * GAP) / 2 + FW / 2;
  NAMES.forEach((lines, i) => {const F = grp(S, X0 + i * (FW + GAP), TOP, TZ);
    add(F, rbox(FW, FH, FD, 0.03), clay(FCOL[i], {bumpScale: 1.1}), 0, FH / 2, 0);
    add(F, rbox(FW - 0.05, 0.17, 0.012, 0.01), clay(0xfaf6ee, {bumpScale: 0.6}), 0, 0.27, FD / 2 + 0.002);
    decal(F, FW - 0.06, 0.16, tex(420, 300, (g, w, h) => {g.font = '700 10px Poppins'; const fs = Math.min(lines.length > 1 ? 74 : 104, Math.floor(10 * 380 / Math.max(...lines.map(q => g.measureText(q).width))));
      lines.forEach((q, k) => T2(g, q, w / 2, h / 2 + 6 + (k - (lines.length - 1) / 2) * fs * 1.1, `700 ${fs}px Poppins`, '#1b2033'));}), 0, 0.27, FD / 2 + 0.01, {bump: 0.1});
    add(F, new THREE.TorusGeometry(0.03, 0.009, 10, 24), clay(0xf3ece0, {bumpScale: 0.5}), 0, 0.09, FD / 2 + 0.004);});
  // rote gestrichelte Linie um die Mappenreihe
  {const w = 7 * FW + 6 * GAP + 0.08, d = FD + 0.1, n = 19, t = 0.022;
    for (let i = 0; i < n; i++) for (const z of [-d / 2, d / 2]) add(S, rbox(w / n * 0.55, t, t, 0.008), redClay(), -w / 2 + w * (i + 0.5) / n, TOP + t / 2, TZ + z);
    for (const x of [-w / 2, w / 2]) add(S, rbox(t, t, d * 0.45, 0.008), redClay(), x, TOP + t / 2, TZ);}
  // der Stempel schwebt knapp über den Mappen: dunkelblauer Block, rote Gummiplatte, Etikett „GEKÜNDIGT“, Messingring und Griff
  {const P = grp(S, 0, TOP + FH + 0.16, TZ); P.rotation.z = 0.035;
    add(P, rbox(2.2, 0.035, 0.26, 0.012), redClay(), 0, 0.0175, 0);
    add(P, rbox(2.26, 0.26, 0.32, 0.05), clay(0x2b3a6b, {bumpScale: 1.0}), 0, 0.165, 0);
    decal(P, 2.12, 0.19, tex(2120, 190, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.roundRect(0, 0, w, h, 26); g.fill(); g.strokeStyle = '#E01E2B'; g.lineWidth = 12; g.beginPath(); g.roundRect(16, 16, w - 32, h - 32, 16); g.stroke();
      g.letterSpacing = '64px'; T2(g, 'GEKÜNDIGT', w / 2 + 32, h / 2 + 8, '800 130px "Inter Tight"', '#E01E2B');}), 0, 0.165, 0.162, {bump: 0.1});
    const brass = clay(0xd9a63a, {roughness: 0.42, metalness: 0.35, bumpScale: 0.7});
    add(P, new THREE.CylinderGeometry(0.09, 0.12, 0.06, 28), brass, 0, 0.325, 0);
    add(P, new THREE.CylinderGeometry(0.055, 0.065, 0.2, 20), clay(0xead8b8, {bumpScale: 1.0}), 0, 0.45, 0);
    add(P, new THREE.SphereGeometry(0.13, 28, 18), clay(0xead8b8, {bumpScale: 1.0}), 0, 0.62, 0);}
  // Landesflagge Sachsen-Anhalt (Gelb über Schwarz) links hinten
  {const F = grp(S, -1.18, 0, -0.68); add(F, new THREE.CylinderGeometry(0.018, 0.022, 1.25, 12), clay(0xd8dde3, {roughness: 0.4, metalness: 0.4, bumpScale: 0.3}), 0, 0.625, 0);
    add(F, new THREE.SphereGeometry(0.035, 14, 10), clay(0xd9a63a, {roughness: 0.42, metalness: 0.35}), 0, 1.26, 0);
    add(F, rbox(0.34, 0.15, 0.025, 0.01), clay(0xf1cf5e, {bumpScale: 1.0}), 0.19, 1.13, 0); add(F, rbox(0.34, 0.15, 0.025, 0.01), clay(0x3b3d48, {bumpScale: 1.0}), 0.19, 0.98, 0);
    add(F, new THREE.CylinderGeometry(0.1, 0.12, 0.05, 20), clay(PAL.dark), 0, 0.025, 0);}
  // Münzstapel vorn rechts mit Zettel „18,36 €“
  coins(S, 0.98, 0.62, 7); coins(S, 1.2, 0.52, 4); coins(S, 1.16, 0.74, 2);
  {const Z = grp(S, 0.5, 0, 0.84); Z.rotation.set(-0.55, -0.12, 0);
    add(Z, rbox(0.4, 0.2, 0.02, 0.012), clay(0xfaf6ee, {bumpScale: 1.0}), 0, 0.12, 0);
    decal(Z, 0.36, 0.16, tex(360, 160, (g, w, h) => T2(g, '18,36 €', w / 2, h / 2 + 6, '800 92px "Inter Tight"', '#2b2b38')), 0, 0.12, 0.012, {bump: 0.15});}
  VIEW = {az: -0.2, el: 0.42, fov: 24};
};

MOTIFS.bahn = () => {   // Warum ist die Bahn so oft zu spät?: Knete-ICE am Bahnsteig, Bahnhofsuhr 17:47, rotes Schild „+5“ am Uhrarm (roter Faden wie im Video), rotes Signal
  plinth(2.6, 1.75, [[-1, -1], [1, 1], [1, -1]]);
  // Gleis: Schotterbett, Schwellen, zwei Schienen
  const GZ = 0.12;
  add(S, rbox(2.42, 0.05, 0.62, 0.025), clay(0xcdbb98, {bumpScale: 1.6}), 0, 0.025, GZ);
  for (let x = -1.12; x <= 1.13; x += 0.16) add(S, rbox(0.07, 0.035, 0.56, 0.012), clay(0x8a6f58, {bumpScale: 1.0}), x, 0.065, GZ);
  for (const z of [-0.17, 0.17]) add(S, rbox(2.38, 0.03, 0.035, 0.01), clay(0x8d9098, {roughness: 0.45, metalness: 0.35, bumpScale: 0.4}), 0, 0.095, GZ + z);
  // Bahnsteig hinten mit heller Kante
  add(S, rbox(2.42, 0.16, 0.46, 0.04), clay(0xd9d2c4, {bumpScale: 1.2}), 0, 0.08, -0.53); add(S, rbox(2.42, 0.025, 0.06, 0.01), clay(0xf6f1e4, {bumpScale: 0.6}), 0, 0.17, -0.31);
  // ICE: weißer Wagenkasten, lange runde Nase nach rechts, Fensterband, roter Streifen, Drehgestelle
  const T = grp(S, -0.08, 0.11, GZ), white = clay(0xf7f5f0, {bumpScale: 1.0}), ink = clay(0x2c333c, {bumpScale: 0.5, roughness: 0.4});
  for (const x of [-0.8, 0.22]) {add(T, rbox(0.46, 0.08, 0.3, 0.03), clay(0x46474a, {bumpScale: 0.6}), x, 0.04, 0); for (const dx of [-0.13, 0.13]) for (const z of [-0.15, 0.15]) {const w = add(T, new THREE.CylinderGeometry(0.05, 0.05, 0.03, 20), clay(0x2b2c2e, {bumpScale: 0.4}), x + dx, 0.05, z); w.rotation.x = PI / 2;}}
  add(T, rbox(1.5, 0.36, 0.36, 0.12), white, -0.42, 0.27, 0);
  {const n = add(T, new THREE.SphereGeometry(0.18, 40, 28), white, 0.33, 0.25, 0); n.scale.set(3.2, 1.0, 1.0);}
  add(T, rbox(1.3, 0.085, 0.012, 0.03), ink, -0.45, 0.36, 0.182); add(T, rbox(1.3, 0.085, 0.012, 0.03), ink, -0.45, 0.36, -0.182);
  {const w = add(T, new THREE.SphereGeometry(0.1, 32, 20), ink, 0.47, 0.375, 0); w.scale.set(1.7, 0.6, 1.72);}
  add(T, rbox(1.42, 0.03, 0.012, 0.012), redClay(), -0.42, 0.18, 0.182); {const r = add(T, rbox(0.5, 0.028, 0.012, 0.012), redClay(), 0.33, 0.165, 0.17); r.rotation.z = -0.08;}
  for (const x of [-1.0, -0.2]) add(T, rbox(0.012, 0.32, 0.37, 0.004), clay(0xd6d2c8, {bumpScale: 0.4}), x, 0.27, 0);
  add(T, new THREE.SphereGeometry(0.022, 14, 10), clay(0xfff2c4, {emissive: 0xfff2c4, emissiveIntensity: 0.6}), 0.86, 0.19, 0.06);
  // Bahnhofsuhr auf dem Bahnsteig: 17:47, am Arm hängt das rote Schild „+5“
  {const C = grp(S, 0.78, 0.17, -0.58); const steel = clay(0x5d6670, {roughness: 0.45, metalness: 0.3, bumpScale: 0.4});
    add(C, new THREE.CylinderGeometry(0.025, 0.03, 1.05, 14), steel, 0, 0.525, 0);
    const F = grp(C, 0, 1.2, 0.0); add(F, new THREE.CylinderGeometry(0.2, 0.2, 0.06, 40), steel, 0, 0, 0).rotation.x = PI / 2;
    decal(F, 0.36, 0.36, tex(360, 360, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.arc(w / 2, h / 2, 176, 0, PI * 2); g.fill(); g.fillStyle = '#2a2a2a';
      for (let i = 0; i < 60; i++) {g.save(); g.translate(w / 2, h / 2); g.rotate(i * PI / 30); if (i % 5) g.fillRect(-2, -164, 4, 12); else g.fillRect(-6, -168, 12, 32); g.restore();}
      const hand = (a, len, wd) => {g.save(); g.translate(w / 2, h / 2); g.rotate(a); g.fillRect(-wd / 2, -len, wd, len + 18); g.restore();};
      hand((17.783 % 12) / 12 * 2 * PI, 92, 16); hand(47 / 60 * 2 * PI, 136, 10); g.beginPath(); g.arc(w / 2, h / 2, 12, 0, PI * 2); g.fill();}), 0, 0, 0.032, {bump: 0.1});
    add(C, rbox(0.34, 0.03, 0.03, 0.01), steel, -0.17, 0.93, 0.0);
    const G = grp(C, -0.3, 0.915, 0.02); add(G, rbox(0.012, 0.06, 0.012, 0.004), clay(0x6b6f73), 0, -0.03, 0);
    add(G, rbox(0.3, 0.19, 0.035, 0.03), redClay(), 0, -0.16, 0);
    decal(G, 0.26, 0.15, tex(520, 300, (g, w, h) => T2(g, '+5', w / 2, h / 2 + 10, '800 210px "Inter Tight"', '#ffffff')), 0, -0.16, 0.019, {bump: 0.1});}
  // Signal hinten links: Mast, dunkler Schirm, rotes Licht leuchtet
  {const G = grp(S, -1.05, 0.17, -0.55); add(G, new THREE.CylinderGeometry(0.022, 0.026, 0.8, 12), clay(0x5d6670, {roughness: 0.45, metalness: 0.3}), 0, 0.4, 0);
    add(G, rbox(0.14, 0.26, 0.08, 0.03), clay(0x2c333c, {bumpScale: 0.5}), 0, 0.88, 0);
    add(G, new THREE.SphereGeometry(0.035, 16, 12), clay(0xff3b45, {emissive: 0xE01E2B, emissiveIntensity: 0.9}), 0, 0.94, 0.04); add(G, new THREE.SphereGeometry(0.032, 16, 12), clay(0x43484e), 0, 0.83, 0.04);}
  // wartende Knetfiguren am Bahnsteig
  for (const [x, col, s] of [[0.3, 0x7a6aa0, 1.0], [0.5, 0x5f8fb5, 0.85]]) {const P = grp(S, x, 0.17, -0.64); P.scale.setScalar(s);
    add(P, rbox(0.13, 0.26, 0.1, 0.05), clay(col), 0, 0.2, 0); add(P, new THREE.SphereGeometry(0.065, 20, 14), clay(0xe0b48f), 0, 0.4, 0);
    for (const dx of [-0.035, 0.035]) add(P, rbox(0.045, 0.1, 0.05, 0.02), clay(0x3d4350), dx, 0.05, 0);}
  VIEW = {az: -0.38, el: 0.36, fov: 24};
};

MOTIFS.bahn_iso = () => {MOTIFS.bahn(); VIEW = {az: -0.72, el: 0.92, fov: 24};};   // dasselbe Modell schräg von oben (Blickwinkel wie im Thumbnail des Nutzers vom 18.12.2026)

// ------------------------------------------------------------------ build, light, frame, render
await (MOTIFS[MOT] || MOTIFS.gesetze)();
const box = new THREE.Box3().setFromObject(S), size = box.getSize(new THREE.Vector3()), ctr = box.getCenter(new THREE.Vector3());
scene.add(new THREE.HemisphereLight(0xffe8f0, 0x6a5a80, 0.85));
const key = new THREE.DirectionalLight(0xffeedd, 2.0); key.position.set(ctr.x - 4, ctr.y + 8, ctr.z + 6); key.target.position.copy(ctr); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 5;
const ext = Math.max(size.x, size.y, size.z) * 0.85; Object.assign(key.shadow.camera, {left: -ext, right: ext, top: ext, bottom: -ext, near: 1, far: 30}); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.015; scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0x9a88ff, 0.7); rim.position.set(ctr.x + 5, ctr.y + 3, ctr.z - 4); scene.add(rim);
// camera: fit the whole model into the frame (width is the limit for the thumbnail)
{const {az, el, fov} = VIEW; cam.fov = fov; cam.updateProjectionMatrix();
  const pts = []; for (let i = 0; i < 8; i++) pts.push(new THREE.Vector3(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z));
  const dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)); const T = ctr.clone(); let d = size.length() * 2.5;
  for (let it = 0; it < 40; it++) {cam.position.copy(T).addScaledVector(dir, d); cam.lookAt(T); cam.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const p of pts) {const q = p.clone().project(cam); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y);}
    const hh = Math.tan(fov * PI / 360) * d, hw = hh * cam.aspect, right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), up = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1);
    T.addScaledVector(right, (x0 + x1) / 2 * hw * 0.8).addScaledVector(up, (y0 + y1) / 2 * hh * 0.8);
    d *= Math.pow(Math.max((x1 - x0) / 1.9, (y1 - y0) / 1.9), 0.8);}}
renderer.render(scene, cam);
window.ready = true;
