// „Wohin geht eigentlich dein Steuergeld?“ (30.11.2026). Der Bund gibt 2027 rund 560 Mrd. € aus, gerechnet auf 100 €:
// Rente 23 · Bundeswehr 20 · Bürgergeld & Co. 13 · Zinsen 7 · Bildung & Forschung 7 · Straßen & Schiene 5 · alles andere 25 (Faktencheck im Drehbuch).
// Eine lange Platte mit acht Stationen in zwei Reihen links und rechts eines Wegs (so passt die Gesamtansicht ins Hochformat):
// links von vorn nach hinten Staatskasse, Rente, Bundeswehr, Jobcenter; rechts von hinten nach vorn Bank (Zinsen), Schule, Brücke, Polizei und Krankenhaus.
// Die 100 Münzen der Staatskasse fliegen nach oben weg, an jeder Station regnen so viele Münzen auf einen Stapel, wie Euro dorthin gehen (eine Münze = 1 €).
// Am Ende: ein Schuldschein an der Staatskasse, ein roter Stempel „GELIEHEN“ (roter Faden), dann die Gesamtansicht mit der Frage.
// Looks: ?s=1 Knete, 2 Morgen-Miniatur (Tilt-Shift), 3 Nacht-Diorama (LED-Kante, warme Fenster), 4 Podest Violett (glänzend). Nur Material, Licht und Hintergrund ändern sich.
// Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
import {THREE, W, H, RED, PI, clamp, lerp, seg, sm, eo, ei, eio, back, popIn, hash, V3, R, renderer, scene, cam, hemi, key, rim, focus, lightRig, tex, add, grp, rbox, clay, glass, PAL, T2, fitText,
  decal, text3d, hex, fit, boxPts, K, makeCam, makeOverlays, subsFromWords, outro} from '../../kit/knete_kit.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {HorizontalTiltShiftShader} from 'three/addons/shaders/HorizontalTiltShiftShader.js';
import {VerticalTiltShiftShader} from 'three/addons/shaders/VerticalTiltShiftShader.js';

const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 1);
const KNETE = STYLE === 1, MINI = STYLE === 2, NIGHT = STYLE === 3, GLOSS = STYLE === 4;
const VO = 0.15, OUT0 = 48.75, END_V = 52.4;
const WORDS = (await (await fetch('voice/words.json')).json()).words;

// ------------------------------------------------------------------ looks
const LOOK = {
  1: {bg: ['#2c2247', '#1a1430', '#07070b'], side: PAL.purple, top: PAL.walk, path: 0xe7d6b8, grass: PAL.grass, exp: 1.0, env: 0.4, hemi: [0xffe8f0, 0x6a5a80, 0.85], key: [0xffeedd, 2.0], rim: 0.7, focus: 1.0},
  2: {bg: ['#f3ece0', '#e6dac6', '#cdbb9f'], side: 0x8a6a4a, top: 0xd6cdbd, path: 0xbdb5a8, grass: 0x6f9e45, exp: 0.98, env: 0.3, hemi: [0xfff0dc, 0xb9a488, 0.55], key: [0xffd29a, 4.2], rim: 0, focus: 0.35},
  3: {bg: ['#141827', '#0b0d16', '#030407'], side: 0x1b1d27, top: 0x2b2e38, path: 0x55565c, grass: 0x3f5a3e, exp: 1.1, env: 0.07, hemi: [0x5d70a8, 0x15131c, 0.28], key: [0x8ea6ff, 0.9], rim: 0.25, focus: 0.9},
  4: {bg: ['#9a88ff', '#5b45d8', '#21175a'], side: 0x6a55e0, top: 0xf6f4fb, path: 0xd9d0ff, grass: 0x9fe0c6, exp: 1.0, env: 0.45, hemi: [0xffffff, 0x6a56e0, 0.75], key: [0xfff6ee, 1.7], rim: 0.6, focus: 0.5}}[STYLE];
renderer.toneMappingExposure = LOOK.exp; scene.environmentIntensity = LOOK.env;
hemi.color.set(LOOK.hemi[0]); hemi.groundColor.set(LOOK.hemi[1]); hemi.intensity = LOOK.hemi[2]; key.color.set(LOOK.key[0]); key.intensity = LOOK.key[1]; rim.intensity = LOOK.rim;
if (GLOSS) rim.color.set(0xe8e0ff);
scene.background = tex(540, 960, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.55, 20, w / 2, h * 0.55, h * 0.75); gr.addColorStop(0, LOOK.bg[0]); gr.addColorStop(0.5, LOOK.bg[1]); gr.addColorStop(1, LOOK.bg[2]); g.fillStyle = gr; g.fillRect(0, 0, w, h);});

// one material function for all looks: clay (1), smooth paint (2, 3) or glossy plastic (4)
const MC = new Map();
const mat = (c, o = {}) => {const k = c + JSON.stringify(o, (kk, vv) => vv && vv.isTexture ? vv.uuid : vv); if (MC.has(k)) return MC.get(k);
  const {bumpScale, ...r} = o; let m;
  if (KNETE) m = clay(c, o);
  else if (GLOSS) m = new THREE.MeshPhysicalMaterial({color: c, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.15, ...r});
  else m = new THREE.MeshStandardMaterial({color: c, roughness: NIGHT ? 0.62 : 0.72, ...r});
  MC.set(k, m); return m;};
const BUMP = KNETE ? 0.5 : 0;   // decals: clay fingerprints only in the clay look
// a facade texture with windows (and a gap at the bottom middle for the door); at night the windows glow
const LIT = [];
function facade(wall, win, cols, rows, door = -1) {const draw = (g, w, h, night) => {g.fillStyle = night ? '#000000' : wall; g.fillRect(0, 0, w, h); const cw = w / cols, rh = h / rows;
    for (let i = 0; i < cols; i++) for (let k = 0; k < rows; k++) {if (k === rows - 1 && (i === door || (door === -2 && (i === Math.floor((cols - 1) / 2) || i === Math.ceil((cols - 1) / 2))))) continue;
      const on = !night || hash(i * 7 + k * 13 + cols) > 0.25; g.fillStyle = night ? (on ? '#ffd9a0' : '#000000') : win; g.beginPath(); g.roundRect(i * cw + cw * 0.24, k * rh + rh * 0.2, cw * 0.52, rh * 0.56, 6); g.fill();}};
  const t = tex(256, 256, (g, w, h) => draw(g, w, h, false));
  const o = {map: t}; if (NIGHT) {o.emissive = 0xffffff; o.emissiveMap = tex(256, 256, (g, w, h) => draw(g, w, h, true)); o.emissiveIntensity = 1.1;}
  return mat(0xffffff, o);}
// a board with text (signs, cards); light looks get a slight glow at night so they stay readable
function board(par, w, h, lines, x, y, z, o = {}) {const g = grp(par, x, y, z); add(g, rbox(w, h, o.d ?? 0.035, Math.min(0.03, h / 4)), mat(o.bg ?? 0xfbf8f1), 0, 0, 0);
  const t = tex(Math.round(w * 900), Math.round(h * 900), (c, ww, hh) => {const n = lines.length; let yy = 0; const tot = lines.reduce((s, l) => s + (l[2] || 1), 0);
    lines.forEach(([s, f, wt = 1, col]) => {const lh = hh * wt / tot, [weight, px, ...fam] = f.split(' '); c.font = fitText(c, s, ww - 40, weight, +px.replace('px', ''), fam.join(' '));
      T2(c, s, ww / 2, yy + lh / 2 + 3, c.font, col ?? o.ink ?? '#2b2b38'); yy += lh;});});
  decal(g, w - 0.012, h - 0.012, t, 0, 0, (o.d ?? 0.035) / 2 + 0.001, {bump: BUMP, glow: NIGHT ? 0.55 : 0}); return g;}
const roofSign = (par, w, txt, x, y, z, col = '#5b4a9a') => {const rs = grp(par, x, y, z); for (const sx of [-1, 1]) add(rs, rbox(0.035, 0.09, 0.035, 0.012), mat(0xe7dfd0), sx * (w / 2 - 0.08), 0.045, 0);
  board(rs, w, 0.17, [[txt, '800 120px "Inter Tight"', 1, col]], 0, 0.17, 0); return rs;};
// a prism (pitched roof or pediment): triangle w × h, depth d
const prism = (w, h, d) => {const s = new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, h)]); const g = new THREE.ExtrudeGeometry(s, {depth: d, bevelEnabled: false}); g.translate(0, 0, -d / 2); return g;};
// figures (as kit person, with the look's materials)
function fig(par, x, z, o = {}) {const G = grp(par, x, o.y || 0, z, o.ry || 0); G.scale.setScalar(o.s || 1); const B = grp(G);
  const body = mat(o.body ?? 0x5b8ef0), leg = mat(o.leg ?? PAL.dark), skin = mat(o.skin ?? PAL.skin[0]);
  for (const sx of [-1, 1]) {const L = grp(G, sx * 0.036, 0.18, 0); add(L, new THREE.CylinderGeometry(0.039, 0.036, 0.18, 14), leg, 0, -0.09, 0);}
  add(B, new THREE.CapsuleGeometry(0.09, 0.135, 6, 16), body, 0, 0.3, 0);
  for (const sx of [-1, 1]) {const A = grp(B, sx * 0.0945, 0.385, 0); add(A, new THREE.CapsuleGeometry(0.0204, 0.09, 4, 10), body, 0, -0.085, 0); A.rotation.z = sx * (o.arm ?? 0.1);}
  const head = grp(B, 0, 0.495, 0); add(head, new THREE.SphereGeometry(0.072, 20, 16), skin, 0, 0, 0);
  for (const sx of [-1, 1]) add(head, new THREE.SphereGeometry(0.0102, 8, 6), mat(0x22222a), sx * 0.0255, 0.009, 0.0645).castShadow = false;
  if (o.cap) {add(head, new THREE.CylinderGeometry(0.078, 0.08, 0.04, 18), mat(o.cap), 0, 0.055, 0); add(head, rbox(0.1, 0.012, 0.05, 0.005), mat(0x22222a), 0, 0.04, 0.07);}
  else add(head, new THREE.SphereGeometry(0.0765, 18, 10, 0, PI * 2, 0, PI * 0.42), mat(o.hair ?? PAL.hair[0]), 0, 0.009, -0.006);
  if (o.cane) add(G, new THREE.CylinderGeometry(0.008, 0.008, 0.3, 8), mat(0x6b4a2a), 0.13, 0.15, 0.04);
  if (o.pack) add(B, rbox(0.12, 0.14, 0.06, 0.02), mat(o.pack), 0, 0.32, -0.11);
  return G;}
function tree(par, x, z, s = 1) {const T = grp(par, x, 0, z); T.scale.setScalar(s); add(T, new THREE.CylinderGeometry(0.02, 0.026, 0.14, 10), mat(0xa0704a), 0, 0.07, 0);
  const leaf = NIGHT ? [0x2f5a3a, 0x37633f, 0x3d6a35] : PAL.tree;
  add(T, new THREE.IcosahedronGeometry(0.15, 2), mat(leaf[Math.floor(R() * 3)]), 0, 0.27, 0); if (R() < 0.6) add(T, new THREE.IcosahedronGeometry(0.1, 2), mat(leaf[Math.floor(R() * 3)]), 0.06, 0.4, 0.02); return T;}
function bench(par, x, z, ry = 0) {const G = grp(par, x, 0, z, ry); add(G, rbox(0.34, 0.025, 0.1, 0.008), mat(0xb08a5a), 0, 0.1, 0); add(G, rbox(0.34, 0.08, 0.02, 0.008), mat(0xb08a5a), 0, 0.16, -0.045);
  for (const sx of [-1, 1]) add(G, rbox(0.02, 0.1, 0.08, 0.005), mat(0x3e3f5a), sx * 0.14, 0.05, 0); return G;}
function car(par, x, z, ry, col, s = 1, police = false) {const G = grp(par, x, 0, z, ry); G.scale.setScalar(s);
  add(G, rbox(0.46, 0.12, 0.22, 0.04), mat(col), 0, 0.1, 0); add(G, rbox(0.26, 0.1, 0.2, 0.04), mat(col), -0.03, 0.2, 0);
  add(G, rbox(0.27, 0.07, 0.205, 0.03), mat(0x2b3040, {roughness: 0.3}), -0.03, 0.2, 0);
  if (police) {add(G, rbox(0.47, 0.03, 0.225, 0.01), mat(0x2f6fd6), 0, 0.1, 0); add(G, rbox(0.06, 0.03, 0.08, 0.01), mat(0x3aa0ff, {emissive: 0x3aa0ff, emissiveIntensity: NIGHT ? 1.5 : 0.4}), -0.03, 0.265, 0);}
  for (const [wx, wz] of [[-0.15, 1], [0.15, 1], [-0.15, -1], [0.15, -1]]) add(G, new THREE.CylinderGeometry(0.05, 0.05, 0.04, 16).rotateX(PI / 2), mat(0x1e1f26), wx, 0.05, wz * 0.11);
  return G;}

// ------------------------------------------------------------------ the plate
const S = new THREE.Group(); scene.add(S);
const PW = 5.6, PD = 11.2;
add(S, rbox(PW, 0.34, PD, 0.13), mat(LOOK.side, {bumpScale: 1.4}), 0, -0.19, 0);
add(S, rbox(PW - 0.12, 0.05, PD - 0.12, 0.03), mat(LOOK.top), 0, -0.025, 0);
add(S, rbox(0.84, 0.024, PD - 0.5, 0.01), mat(LOOK.path, {bumpScale: 2}), 0, 0.012, 0);
if (NIGHT) {const led = new THREE.MeshStandardMaterial({color: 0xbfe0ff, emissive: 0x9cd0ff, emissiveIntensity: 2.2});
  for (const [w, d, x, z] of [[PW + 0.02, 0.025, 0, PD / 2 + 0.005], [PW + 0.02, 0.025, 0, -PD / 2 - 0.005], [0.025, PD, PW / 2 + 0.005, 0], [0.025, PD, -PW / 2 - 0.005, 0]]) add(S, new THREE.BoxGeometry(w, 0.025, d), led, x, -0.06, z).castShadow = false;}
if (GLOSS) {const sh = add(scene, new THREE.PlaneGeometry(60, 60).rotateX(-PI / 2), new THREE.ShadowMaterial({color: 0x24166e, opacity: 0.35}), 0, -0.36, 0); sh.castShadow = false;}
lightRig(0, 0, 7.5);
if (MINI) key.position.set(-7, 4.2, 6); if (NIGHT) key.position.set(7, 6, 2); if (GLOSS) key.position.set(-3, 6.5, 5);

// stations: two rows, the path in the middle. side -1 = left, +1 = right
const ZR = [3.75, 1.25, -1.25, -3.75];
const ST = [
  {k: 'kasse', side: -1, z: ZR[0]}, {k: 'rente', side: -1, z: ZR[1], n: 23, name: 'Rente'}, {k: 'bund', side: -1, z: ZR[2], n: 20, name: 'Bundeswehr'},
  {k: 'sozial', side: -1, z: ZR[3], n: 13, name: 'Bürgergeld & Co.'}, {k: 'zins', side: 1, z: ZR[3], n: 7, name: 'Zinsen'}, {k: 'bild', side: 1, z: ZR[2], n: 7, name: 'Bildung & Forschung'},
  {k: 'verk', side: 1, z: ZR[1], n: 5, name: 'Straßen & Schiene'}, {k: 'rest', side: 1, z: ZR[0], n: 25, name: 'Alles andere'}];
const XB = 1.95, XS = 0.78, ZS = 0.45;   // building centre |x|, stack centre |x| and z offset
for (const s of ST) {s.xb = s.side * XB; s.xs = s.side * XS; s.zs = s.z + ZS;
  // a patch of grass under each station
  add(S, rbox(2.05, 0.02, 2.0, 0.08), mat(LOOK.grass, {bumpScale: 1.8}), s.side * 1.55, 0.01, s.z);
  s.G = grp(S, s.xb, 0.02, s.z - 0.15, s.side * -0.26);}   // the building turns a little towards the path (and the camera)
const B = Object.fromEntries(ST.map(s => [s.k, s]));

// Staatskasse: steps, columns, frieze with the name, pediment
{const G = B.kasse.G, cream = 0xf2ead8;
  add(G, rbox(1.02, 0.06, 0.78, 0.02), mat(0xe2d8c4), 0, 0.03, 0); add(G, rbox(0.86, 0.5, 0.52, 0.03), mat(cream), 0, 0.31, -0.06);
  add(G, rbox(0.18, 0.3, 0.02, 0.01), mat(0x6b4a2a), 0, 0.21, 0.205);
  for (const cx of [-0.33, -0.17, 0.17, 0.33]) {add(G, new THREE.CylinderGeometry(0.032, 0.036, 0.5, 14), mat(0xfbf7ee), cx, 0.31, 0.3);}
  add(G, rbox(0.98, 0.1, 0.72, 0.02), mat(0xfbf7ee), 0, 0.61, 0.02);
  board(G, 0.9, 0.085, [['STAATSKASSE', '800 120px "Inter Tight"', 1, '#5b4a9a']], 0, 0.61, 0.38, {d: 0.01, bg: 0xfbf7ee});
  add(G, prism(0.98, 0.2, 0.72), mat(0xfbf7ee), 0, 0.66, 0.02);}
// Rente: a house with a pitched roof, an older couple next to a bench
{const G = B.rente.G, f = facade('#f6b38f', '#7a5a8a', 3, 2, 1);
  add(G, rbox(0.82, 0.5, 0.56, 0.04), [f, f, mat(0xf6b38f), mat(0xf6b38f), f, f], 0, 0.25, 0); add(G, rbox(0.16, 0.24, 0.02, 0.01), mat(0x6b4a2a), 0, 0.12, 0.285);
  add(G, prism(0.92, 0.28, 0.64), mat(0x9a6f5a), 0, 0.5, 0); roofSign(G, 0.5, 'RENTE', 0, 0.78, 0.02);
  bench(S, B.rente.side * 1.27, B.rente.z + 0.28, B.rente.side * -0.3);
  fig(S, B.rente.side * 1.37, B.rente.z + 0.58, {body: 0x9fb0c8, hair: 0xe8e4dc, ry: B.rente.side * -0.5, s: 0.92, cane: true});
  fig(S, B.rente.side * 1.17, B.rente.z + 0.64, {body: 0xc4a8f0, hair: 0xf2efe8, ry: B.rente.side * -0.6, s: 0.88});}
// Bundeswehr: a low barracks with a sign on the roof and an olive truck
{const G = B.bund.G, f = facade('#a3a982', '#4a5240', 4, 2, -2), ol = 0x5f6b45;
  add(G, rbox(0.92, 0.46, 0.56, 0.03), [f, f, mat(0x8d936e), mat(0x8d936e), f, f], 0, 0.23, 0); add(G, rbox(0.22, 0.22, 0.02, 0.01), mat(0x3e4434), 0, 0.11, 0.285);
  add(G, rbox(0.96, 0.04, 0.6, 0.015), mat(0x8d936e), 0, 0.47, 0); roofSign(G, 0.74, 'BUNDESWEHR', 0, 0.49, 0.02);
  {const T = grp(S, B.bund.side * 1.12, 0, B.bund.z + 0.15, PI / 2); add(T, rbox(0.4, 0.2, 0.22, 0.03), mat(ol), -0.06, 0.16, 0); add(T, rbox(0.15, 0.16, 0.2, 0.03), mat(ol), 0.2, 0.14, 0);
    add(T, rbox(0.02, 0.07, 0.17, 0.01), mat(0x2b3040, {roughness: 0.3}), 0.278, 0.17, 0);
    for (const [wx, wz] of [[-0.16, 1], [0.0, 1], [0.2, 1], [-0.16, -1], [0.0, -1], [0.2, -1]]) add(T, new THREE.CylinderGeometry(0.05, 0.05, 0.035, 16).rotateX(PI / 2), mat(0x1e1f26), wx, 0.05, wz * 0.11);}}
// Jobcenter: an office with people waiting on a bench
{const G = B.sozial.G, f = facade('#9cc8f2', '#4a5a8a', 3, 3, 1);
  add(G, rbox(0.8, 0.68, 0.56, 0.03), [f, f, mat(0x86b4e0), mat(0x86b4e0), f, f], 0, 0.34, 0); add(G, rbox(0.16, 0.2, 0.02, 0.01), mat(0x3e3f5a), 0, 0.1, 0.285);
  add(G, rbox(0.84, 0.04, 0.6, 0.015), mat(0x86b4e0), 0, 0.69, 0); roofSign(G, 0.7, 'JOBCENTER', 0, 0.71, 0.02);
  bench(S, B.sozial.side * 1.25, B.sozial.z + 0.3, B.sozial.side * -0.3);
  fig(S, B.sozial.side * 1.22, B.sozial.z + 0.6, {body: PAL.mint, hair: PAL.hair[1], ry: B.sozial.side * -0.4, s: 0.9});}
// Bank: grey-lilac with a big percent sign on the roof
{const G = B.zins.G, f = facade('#c9ccd6', '#4a4a6a', 3, 2, 1);
  add(G, rbox(0.82, 0.56, 0.56, 0.03), [f, f, mat(0xb6b9c6), mat(0xb6b9c6), f, f], 0, 0.28, 0); add(G, rbox(0.16, 0.24, 0.02, 0.01), mat(0x3e3f5a), 0, 0.12, 0.285);
  add(G, rbox(0.86, 0.04, 0.6, 0.015), mat(0xb6b9c6), 0, 0.57, 0);
  board(G, 0.4, 0.08, [['BANK', '800 120px "Inter Tight"', 1, '#3e3f5a']], 0, 0.5, 0.29, {d: 0.01, bg: 0xeef0f5});
  const pc = text3d(G, '%', 0.34, 0.08, mat(PAL.deep, {bumpScale: 1})); pc.position.set(0, 0.59, 0.02);}
// Schule with an observatory dome on the roof
{const G = B.bild.G, f = facade('#f7dd7c', '#5a6a9a', 4, 2, -2);
  add(G, rbox(0.92, 0.5, 0.56, 0.03), [f, f, mat(0xe9cc68), mat(0xe9cc68), f, f], 0, 0.25, 0); add(G, rbox(0.22, 0.24, 0.02, 0.01), mat(0x6b4a2a), 0, 0.12, 0.285);
  add(G, rbox(0.96, 0.04, 0.6, 0.015), mat(0xe9cc68), 0, 0.51, 0); roofSign(G, 0.5, 'SCHULE', -0.18, 0.53, 0.04);
  add(G, new THREE.CylinderGeometry(0.13, 0.13, 0.1, 24), mat(0xf6f4f8), 0.27, 0.58, -0.08); add(G, new THREE.SphereGeometry(0.13, 24, 12, 0, PI * 2, 0, PI / 2), mat(0xf6f4f8), 0.27, 0.63, -0.08);
  add(G, rbox(0.04, 0.12, 0.03, 0.01), mat(0x3e3f5a), 0.27, 0.7, 0.03).rotation.x = -0.5;
  fig(S, B.bild.side * 1.15, B.bild.z + 0.55, {body: PAL.pink, hair: PAL.hair[2], ry: B.bild.side * -0.5, s: 0.7, pack: PAL.sky});}
// Straßen und Schienen: a bridge with a little train, a road with a car underneath
{const G = B.verk.G;
  add(G, rbox(1.1, 0.02, 0.36, 0.01), mat(0x6b6f86), 0, 0.01, 0.12);
  for (const px of [-0.4, 0.4]) add(G, rbox(0.1, 0.38, 0.3, 0.02), mat(0xd8cfc0), px, 0.19, -0.12);
  add(G, rbox(1.16, 0.06, 0.34, 0.015), mat(0xd8cfc0), 0, 0.41, -0.12);
  for (const sz of [-1, 1]) add(G, rbox(1.16, 0.012, 0.012, 0.004), mat(0x8a8f9a), 0, 0.447, -0.12 + sz * 0.06);
  for (const [tx, col] of [[-0.2, 0xf6f4f8], [0.18, 0xf6f4f8]]) {add(G, rbox(0.34, 0.16, 0.18, 0.04), mat(col), tx, 0.53, -0.12);
    add(G, rbox(0.345, 0.035, 0.185, 0.01), mat(0x2aa198), tx, 0.5, -0.12); add(G, rbox(0.28, 0.05, 0.186, 0.015), mat(0x2b3040, {roughness: 0.3}), tx, 0.565, -0.12);}
  car(G, 0.05, 0.14, 0, 0xf7dd7c, 0.75);}
// Alles andere: police station with a patrol car, a small hospital
{const G = B.rest.G, fp = facade('#f6f4f8', '#4a5a8a', 2, 2, 0), fh = facade('#f2f2f4', '#5a7a9a', 2, 3, 1);
  const P = grp(G, -0.24, 0, -0.06); add(P, rbox(0.44, 0.46, 0.46, 0.03), [fp, fp, mat(0xe6e6ee), mat(0xe6e6ee), fp, fp], 0, 0.23, 0); add(P, rbox(0.45, 0.05, 0.465, 0.01), mat(0x2f6fd6), 0, 0.3, 0);
  add(P, rbox(0.13, 0.2, 0.02, 0.01), mat(0x3e3f5a), -0.12, 0.1, 0.235); roofSign(P, 0.42, 'POLIZEI', 0, 0.47, 0.02, '#2f6fd6');
  const Hh = grp(G, 0.27, 0, -0.1); add(Hh, rbox(0.4, 0.62, 0.44, 0.03), [fh, fh, mat(0xe6e6ee), mat(0xe6e6ee), fh, fh], 0, 0.31, 0);
  add(Hh, rbox(0.13, 0.18, 0.02, 0.01), mat(0x3e3f5a), 0, 0.09, 0.225);
  {const hs = grp(Hh, 0, 0.63, 0.02); for (const sx of [-1, 1]) add(hs, rbox(0.03, 0.08, 0.03, 0.01), mat(0xe7dfd0), sx * 0.08, 0.04, 0);
    board(hs, 0.2, 0.2, [['H', '800 150px "Inter Tight"', 1, '#ffffff']], 0, 0.18, 0, {bg: 0x2f6fd6});}
  car(S, B.rest.side * 1.22, B.rest.z + 0.55, PI / 2 + 0.3, 0xf6f4f8, 0.8, true);
  fig(S, B.rest.side * 1.52, B.rest.z + 0.86, {body: 0x2f4f8f, cap: 0x2f4f8f, ry: -0.5, s: 0.85});}
// trees along the outer edges and between the rows
for (const [x, z, s] of [[-2.55, 5.0, 0.9], [2.55, 5.05, 0.85], [-2.5, 2.5, 0.8], [2.5, 2.5, 0.75], [-2.55, 0.0, 0.85], [2.55, 0.0, 0.9], [-2.5, -2.5, 0.8], [2.5, -2.45, 0.8], [-2.5, -5.0, 0.9], [2.55, -5.0, 0.85], [-0.7, -5.15, 0.7], [0.7, -5.15, 0.75]]) tree(S, x, z, s);

// ------------------------------------------------------------------ coins (one coin = 1 €)
const CR2 = 0.13, CH2 = 0.05, coinGeo = new THREE.CylinderGeometry(CR2, CR2, CH2, 40);
const coinTop = tex(256, 256, (g, w, h) => {g.fillStyle = '#f4c34f'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d99a2b'; g.lineWidth = 14; g.beginPath(); g.arc(w / 2, h / 2, w * 0.4, 0, 7); g.stroke();
  g.fillStyle = '#d6952a'; g.font = '800 140px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('€', w / 2 - 4, h / 2 + 6);});
const cEdge = KNETE ? clay(0xe2a632, {roughness: 0.5, metalness: 0.25, bumpScale: 0.8}) : new THREE.MeshStandardMaterial({color: 0xe2a632, roughness: 0.32, metalness: 0.65, emissive: NIGHT ? 0x6a4a10 : 0x000000});
const cTop = KNETE ? clay(0xffffff, {map: coinTop, roughness: 0.45, metalness: 0.25, bumpScale: 0.6}) : new THREE.MeshStandardMaterial({map: coinTop, roughness: 0.32, metalness: 0.55, emissive: NIGHT ? 0x5a4010 : 0x000000});
const coinM = [cEdge, cTop, cTop];
const ghostM = [cEdge, cTop, cTop].map(m => {const g = m.clone(); g.transparent = true; g.opacity = 0.3; g.depthWrite = false; return g;});
const coin = (par, m = coinM) => add(par, coinGeo, m);
const PAD = 0.03;   // top of the round pad under each stack
// Staatskasse: 100 coins in ten stacks of ten next to the building
const KC = []; {const s = B.kasse; for (let c = 0; c < 2; c++) for (let r = 0; r < 5; r++) for (let j = 0; j < 10; j++) {
  const m = coin(S); const x = s.side * (XS + 0.18) + (c - 0.5) * 0.29, z = s.z - 0.45 + r * 0.29; m.position.set(x, PAD + CH2 * (j + 0.5), z);
  m.rotation.y = hash(c * 50 + r * 10 + j) * 6; KC.push({m, x, z, y: m.position.y, i: KC.length, j, c, r});}
  add(S, rbox(0.72, 0.02, 1.62, 0.05), mat(0xd8c9ad, {bumpScale: 1.5}), s.side * (XS + 0.18), 0.02, s.z + 0.13);}
// rain timing per station: [start of the rain, gap between coins]
const RAIN = {rente: [13.25, 0.045], bund: [17.75, 0.05], sozial: [20.15, 0.055], zins: [24.05, 0.07], bild: [30.0, 0.07], verk: [33.55, 0.08], rest: [35.85, 0.045]};
const FALL = 0.5, HFALL = 3.4;
for (const s of ST) {if (!s.n) continue;
  add(S, new THREE.CylinderGeometry(CR2 + 0.05, CR2 + 0.06, 0.02, 32), mat(0xd8c9ad, {bumpScale: 1.5}), s.xs, 0.02, s.zs);
  s.coins = []; const [t0, dt] = RAIN[s.k]; for (let j = 0; j < s.n; j++) {const m = coin(S); m.rotation.y = hash(j * 3.1 + s.n) * 6; s.coins.push({m, t: t0 + j * dt, y: PAD + CH2 * (j + 0.5)});}
  s.landed = t0 + (s.n - 1) * dt + FALL;
  // the card with name and amount floats above the stack and faces the camera
  s.card = grp(S, s.xs, PAD + CH2 * (s.k === 'zins' ? 14 : s.n) + 0.36, s.zs); board(s.card, 0.92, 0.42, [[s.name, '600 110px Poppins', 0.8, '#5a5870'], [s.n + ' €', '800 210px "Inter Tight"', 1.25, '#2b2b38']], 0, 0, 0);}
// Zinsen 2030: seven see-through coins on top, with a tag
const GHOST = []; {const s = B.zins; for (let j = 0; j < 7; j++) {const m = coin(S, ghostM); m.position.set(s.xs, PAD + CH2 * (7 + j + 0.5), s.zs); m.rotation.y = j; GHOST.push(m);}}
const GTAG = grp(S, B.zins.xs - 0.56, PAD + CH2 * 11, B.zins.zs); board(GTAG, 0.8, 0.27, [['2030: fast doppelt', '600 110px Poppins', 1, '#5b4a9a']], 0, 0, 0, {d: 0.02});
// the IOU at the Staatskasse and the red stamp (red thread)
const IOU = grp(S, B.kasse.side * (XS + 0.18), 0.02, B.kasse.z + 0.25), SHEET = board(IOU, 0.62, 0.8, [['SCHULDSCHEIN', '800 100px "Inter Tight"', 0.7, '#3e3f5a'], ['21 €', '800 300px "Inter Tight"', 1.25, '#2b2b38'], [' ', '500 80px Poppins', 0.75, '#5a5870']], 0, 0.46, 0, {d: 0.02, bg: 0xfffdf6});
SHEET.rotation.x = -0.12; add(IOU, rbox(0.5, 0.06, 0.18, 0.02), mat(0xb08a5a), 0, 0.03, -0.04);
const STAMPMARK = decal(SHEET, 0.5, 0.17, tex(500, 170, (g, w, h) => {g.strokeStyle = '#E01E2B'; g.lineWidth = 12; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 16); g.stroke(); T2(g, 'GELIEHEN', w / 2, h / 2 + 4, '800 104px "Inter Tight"', '#E01E2B');}), 0.0, -0.265, 0.016, {bump: 0});
STAMPMARK.rotation.z = -0.1; STAMPMARK.material.opacity = 0;
const STAMP = grp(SHEET, 0, 0, 0); {add(STAMP, rbox(0.3, 0.05, 0.12, 0.015), mat(RED, {emissive: RED, emissiveIntensity: KNETE ? 0.14 : 0.08}), 0, 0, 0); add(STAMP, new THREE.CylinderGeometry(0.035, 0.035, 0.18, 14), mat(0x6b4a2a), 0, 0.11, 0);
  add(STAMP, new THREE.SphereGeometry(0.06, 16, 12), mat(0x6b4a2a), 0, 0.22, 0);}

// ------------------------------------------------------------------ camera
const pts = s => {const top = s.n ? PAD + CH2 * s.n + 0.6 : 0.8; return [...boxPts(s.xb - 0.5, s.xb + 0.5, 0, 0.95, s.z - 0.6, s.z + 0.35), ...boxPts(s.xs - 0.48, s.xs + 0.48, 0, top, s.zs - 0.2, s.zs + 0.2)];};
const AZ = s => s.side < 0 ? 16 : -16, EL = 28;
const F = Object.fromEntries(ST.map(s => [s.k, fit(pts(s), AZ(s), EL)]));
F.kasse = fit([...boxPts(B.kasse.xb - 0.55, B.kasse.xb + 0.5, 0, 0.9, B.kasse.z - 0.6, B.kasse.z + 0.35), ...boxPts(-1.3, -0.65, 0, 0.55, B.kasse.z - 0.6, B.kasse.z + 0.85)], 16, EL);
F.zins = fit([...pts(B.zins), ...boxPts(B.zins.xs - 1.0, B.zins.xs + 0.75, 0, PAD + CH2 * 14 + 0.3, B.zins.zs - 0.2, B.zins.zs + 0.2)], AZ(B.zins), EL);
F.iou = fit([...boxPts(B.kasse.xb - 0.5, B.kasse.xb + 0.5, 0, 0.9, B.kasse.z - 0.5, B.kasse.z + 0.3), ...boxPts(-1.3, -0.65, 0, 0.95, B.kasse.z + 0.1, B.kasse.z + 0.4)], 14, 22);
F.all = fit(boxPts(-PW / 2, PW / 2, -0.36, 1.9, -PD / 2, PD / 2), 0, 36, {x0: 45, x1: 1035, y0: 470, y1: 1400});
const CAM = [K(0, F.kasse, 0.9), K(5.0, F.kasse, 1.0), K(12.2, F.kasse, 1.02), K(13.1, F.rente), K(16.9, F.rente, 0.97), K(17.75, F.bund), K(19.35, F.bund, 0.97), K(20.2, F.sozial), K(22.9, F.sozial, 0.97),
  K(24.05, F.zins), K(29.25, F.zins, 0.97), K(30.05, F.bild), K(32.85, F.bild, 0.97), K(33.6, F.verk), K(34.95, F.verk, 0.97), K(35.85, F.rest), K(40.2, F.rest, 0.96), K(41.4, F.iou),
  K(44.35, F.iou, 0.94), K(46.3, F.all), K(48.7, F.all, 0.97), K(END_V + 0.5, F.all, 0.95)];
const camAt = makeCam(CAM);

// ------------------------------------------------------------------ texts
const SUBS = subsFromWords(WORDS, ['Wohin geht eigentlich dein Steuergeld?', 'Der größte Brocken überrascht fast jeden.', 'Der Bund gibt nächstes Jahr', 'rund 560 Milliarden Euro aus.',
  'Stell dir vor, das wären 100 Euro.', 'Fast ein Viertel, 23 Euro,', 'geht in die Rente.', 'Das ist der größte Posten.', 'Knapp 20 Euro bekommt die Bundeswehr.', 'Dreizehn Euro fließen in Bürgergeld,',
  'Grundsicherung und Arbeitsmarkt.', 'Gut sieben Euro zahlt der Bund nur für Zinsen,', 'und bis 2030 soll sich das fast verdoppeln.', 'Knapp sieben Euro gehen in Bildung,', 'Familie und Forschung,',
  'knapp fünf in Straßen und Schienen.', 'Die restlichen 25 Euro verteilen sich auf alles andere,', 'von der Polizei bis zur Gesundheit.', 'Und mehr als jeder fünfte dieser 100 Euro ist geliehen.',
  'Wofür sollte der Staat mehr ausgeben?', "Schreib's in die Kommentare."]);
const TITLES = [[0, 5.3, 'Wohin geht dein Steuergeld?'], [44.75, OUT0, 'Wofür sollte der Staat mehr ausgeben?']];
const NUMS = [[5.45, 10.0, '≈ 560 Mrd. €', 'gibt der Bund 2027 aus'], [10.05, 12.6, '100 €', 'eine Münze = 1 €'], [13.6, 17.3, '23 €', 'Zuschuss zur Rente'], [17.65, 19.75, '20 €', 'Bundeswehr'],
  [19.85, 23.8, '13 €', 'Bürgergeld, Grundsicherung und Arbeitsmarkt'], [23.95, 27.0, '7 €', 'Zinsen für die Schulden des Bundes'], [27.0, 29.7, '≈ 81 Mrd. €', 'Zinsen im Jahr 2030 (2027: 42 Mrd. €)', 'cont'],
  [29.75, 33.05, '7 €', 'Bildung, Familie und Forschung'], [33.1, 35.3, '5 €', 'Straßen und Schienen'], [35.9, 40.55, '25 €', 'alles andere, von Polizei bis Gesundheit'], [41.0, 44.6, '21 €', 'von den 100 € sind geliehen']];
const SRCS = [[0, OUT0, 'Quelle: Bundeshaushalt 2027 (Kernhaushalt, Beschluss des Haushaltsausschusses), Finanzplan bis 2030 · nur Bund, ohne Länder und Gemeinden · Modell vereinfacht']];
const overlays = makeOverlays({SUBS, NUMS, TITLES, SRCS, OUT0});

// ------------------------------------------------------------------ post-processing
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setSize(W, H); composer.addPass(new RenderPass(scene, cam));
if (NIGHT) composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.55, 0.6, 0.82));
composer.addPass(new OutputPass());
if (MINI) {const hs = new ShaderPass(HorizontalTiltShiftShader), vs = new ShaderPass(VerticalTiltShiftShader); hs.uniforms.h.value = 2.2 / W; vs.uniforms.v.value = 2.2 / H; hs.uniforms.r.value = vs.uniforms.r.value = 0.5; composer.addPass(hs); composer.addPass(vs);}

// ------------------------------------------------------------------ the frame at voice time v
const BASE = {key: key.intensity, hemi: hemi.intensity, env: LOOK.env};
function setT(v) {
  camAt(v); focus.intensity *= LOOK.focus; overlays(v);
  // Staatskasse: the stacks hop on „hundert Euro“, then all coins fly up out of the picture, one after another
  for (const c of KC) {const hop = Math.sin(PI * seg(v, 11.1 + c.r * 0.06 + c.c * 0.03, 11.45 + c.r * 0.06 + c.c * 0.03)) * 0.06;
    const t0 = 12.15 + (9 - c.j) * 0.035 + (c.r + c.c * 5) * 0.012, u = seg(v, t0, t0 + 0.55);
    c.m.visible = u < 1; c.m.position.y = c.y + hop + ei(u) * 5.5; c.m.rotation.x = ei(u) * 2.5;}
  // rain: each coin falls from HFALL above its place (so a coin never passes through the one below it) and settles with a tiny bounce
  for (const s of ST) {if (!s.n) continue;
    for (const c of s.coins) {const u = seg(v, c.t, c.t + FALL); c.m.visible = u > 0; const b = Math.sin(PI * seg(v, c.t + FALL, c.t + FALL + 0.12)) * 0.012;
      c.m.position.set(s.xs, c.y + HFALL * (1 - u * u) + b, s.zs);}
    const p = popIn(v, s.landed + 0.02, 0.35); s.card.visible = p > 0.01; s.card.scale.setScalar(Math.max(1e-3, p)); s.card.quaternion.copy(cam.quaternion);}
  // Zinsen 2030: the see-through coins pop in one by one, then the tag
  GHOST.forEach((m, j) => {const p = popIn(v, 27.1 + j * 0.2, 0.3); m.visible = p > 0.01; m.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p));});
  {const p = popIn(v, 28.6, 0.35) * (1 - sm(seg(v, 45.4, 45.8))); GTAG.visible = p > 0.01; GTAG.scale.setScalar(Math.max(1e-3, p)); GTAG.quaternion.copy(cam.quaternion);}
  // the IOU pops up on the empty place of the Staatskasse; the stamp comes down on „geliehen“
  {const p = popIn(v, 41.55, 0.4); IOU.visible = p > 0.01; IOU.scale.setScalar(Math.max(1e-3, p));
    const T0 = 43.35, down = sm(seg(v, T0, T0 + 0.35)), up = sm(seg(v, T0 + 0.55, T0 + 0.95));
    // the stamp is a child of the sheet: it comes in from the front, its rubber face touches the sheet at local z 0.043 (face 0.025 below its centre, the mark at 0.016)
    STAMP.visible = v > T0 - 0.3 && v < T0 + 1.4; STAMP.position.set(0.0 + 0.2 * (1 - down) + 0.3 * up, -0.265 + 0.15 * (1 - down) + 0.25 * up, 0.043 + 0.45 * (1 - down) + 0.5 * up);
    STAMP.rotation.set(PI / 2, -0.1, 0); STAMP.scale.setScalar(Math.max(1e-3, sm(seg(v, T0 - 0.3, T0)) * (1 - sm(seg(v, T0 + 1.1, T0 + 1.4)))));
    STAMPMARK.material.opacity = sm(seg(v, T0 + 0.33, T0 + 0.4));}
  // the outro dims the light a little
  {const o = eio(clamp((v - OUT0) / 0.7)); key.intensity = BASE.key * (1 - 0.5 * o); hemi.intensity = BASE.hemi * (1 - 0.5 * o); scene.environmentIntensity = BASE.env * (1 - 0.5 * o); focus.intensity *= 1 - o;}
  outro(v, OUT0);}

window.CHECK = () => {const out = []; for (const s of ST) if (s.n) for (let j = 1; j < s.n; j++) if (s.coins[j].t < s.coins[j - 1].t) out.push([s.k, j]); return out;};
window.setT = setT;
window.TOTAL = Math.round((END_V + VO) * 30);
window.renderFrame = f => {setT(f / 30 - VO); composer.render();};
const q0 = Q.get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * 30));
window.ready = true;
