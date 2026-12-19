// „Was wäre, wenn die AfD Deutschland regieren würde?“ – drei Stiltests für den Einstieg (Hook 2, 19.12.2026).
// Alle zeigen dieselbe Szene: ein Hebelpult wie in einem alten Stellwerk. Eine gesichtslose Figur legt zwei Hebel um
// („Waffen“, „Sanktionen“), vier weitere Hebel sind mit Kette und rotem Vorhängeschloss gesperrt („Grundgesetz“, „Bundesrat“,
// „Atomkraft“, „Rundfunk“). Die Kamera beginnt nah an der Hand und fährt zurück, bis man das ganze Pult sieht.
// s=1 „Architekturmodell“: alles weiß wie ein Modell bei Tageslicht, in der Ferne das Reichstagsgebäude.
// s=2 „Kontrollraum“: dunkler Raum, Pendelleuchten mit Lichtkegeln, durch das Fenster der Reichstag bei Nacht.
// s=3 „Weißes Studio“: helle Hohlkehle, lackiertes Pult, kräftige Farben an den Griffen.
// Maße in Metern. ?t=<Sekunde> setzt die Zeit (0–4), window.renderFrame(f) für Vorschau-Clips (30 fps, 120 Bilder).
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {makeHuman} from './human.js';

const W = 1080, H = 1920, PI = Math.PI, RED = '#E01E2B';
const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 1);
await Promise.all(['700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Renderer ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMappingExposure = {1: 1.0, 2: 1.05, 3: 1.0}[STYLE];
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 2000);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.004) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const phys = (c, o = {}) => new THREE.MeshPhysicalMaterial({color: c, roughness: 0.4, metalness: 0, ...o});
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const $ = id => document.getElementById(id);
const glow = (c, i = 1) => new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color(c), emissiveIntensity: i});
const NODEPTH = [];   // durchscheinende Lichtkegel: nicht in die Tiefenkarte der Unschärfe schreiben

// ---------- Farben je Stil ----------
const LOOK = {
  1: {cab: std('#f4f1ea', {roughness: 0.85}), cabDark: std('#e2ddd3', {roughness: 0.9}), top: std('#f7f5f0', {roughness: 0.8}), trim: std('#e9e4da', {roughness: 0.8}),
    steel: std('#d9d6cf', {roughness: 0.5, metalness: 0.1}), quad: std('#ebe7df', {roughness: 0.75}), grip: ['#2f3d52', '#2f3d52', '#8d8a84', '#8d8a84', '#8d8a84', '#8d8a84'],
    slot: std('#b9b3a8', {roughness: 0.9}), plateBg: '#2a2e35', plateInk: '#ffffff', plateSub: RED, plateFree: '#59606b', plateEdge: '#cfc9bd', chain: std('#a9a59d', {roughness: 0.4, metalness: 0.5}),
    lock: std(RED, {roughness: 0.45, metalness: 0.15}), shackle: std('#cfccc6', {roughness: 0.3, metalness: 0.8}), suit: '#2f3d52', skin: '#d9b294', hair: '#8f8a84', led: null},
  2: {cab: std('#1e2724', {roughness: 0.5, metalness: 0.25}), cabDark: std('#141a18', {roughness: 0.6, metalness: 0.2}), top: std('#232c29', {roughness: 0.42, metalness: 0.3}),
    trim: std('#b08a4e', {roughness: 0.32, metalness: 0.85}), steel: std('#b9bcc0', {roughness: 0.25, metalness: 0.9}), quad: std('#2b3431', {roughness: 0.45, metalness: 0.4}),
    grip: ['#141416', '#141416', '#141416', '#141416', '#141416', '#141416'], slot: std('#060807', {roughness: 0.9}), plateBg: '#efe6cf', plateInk: '#17171a', plateSub: '#c0161f', plateFree: '#36423c', plateEdge: '#b08a4e',
    chain: std('#8c8f94', {roughness: 0.3, metalness: 0.9}), lock: std('#c8141f', {roughness: 0.35, metalness: 0.2}), shackle: std('#c9ccd0', {roughness: 0.2, metalness: 0.95}),
    suit: '#22262e', skin: '#c99a78', hair: '#6d6862', led: true},
  3: {cab: std('#f6f4f0', {roughness: 0.28, metalness: 0}), cabDark: std('#e4e0d9', {roughness: 0.4}), top: std('#fbfaf7', {roughness: 0.22}), trim: std('#d9bd93', {roughness: 0.4, metalness: 0.1}),
    steel: std('#cfd2d6', {roughness: 0.2, metalness: 0.85}), quad: std('#eceae5', {roughness: 0.3}), grip: ['#2f5fa8', '#24877c', '#9097a6', '#9097a6', '#9097a6', '#9097a6'],
    slot: std('#c9c4bb', {roughness: 0.6}), plateBg: '#26344a', plateInk: '#ffffff', plateSub: RED, plateFree: '#4a5f80', plateEdge: '#d9bd93', chain: std('#b4b7bc', {roughness: 0.25, metalness: 0.85}),
    lock: std(RED, {roughness: 0.3, metalness: 0.1}), shackle: std('#d8dbdf', {roughness: 0.2, metalness: 0.9}), suit: '#3d5a86', skin: '#d3a07c', hair: '#4b3020', led: null}}[STYLE];

// ---------- Hebelpult ----------
const LEVERS = [{k: 'WAFFEN', sub: 'Regierung entscheidet'}, {k: 'SANKTIONEN', sub: 'Veto in der EU'},
  {k: 'GRUNDGESETZ', sub: 'nur mit 2/3', lock: true}, {k: 'BUNDESRAT', sub: '4 von 69 Stimmen', lock: true},
  {k: 'ATOMKRAFT', sub: 'Rückbau läuft', lock: true}, {k: 'RUNDFUNK', sub: 'Sache der Länder', lock: true}];
const NL = LEVERS.length, SP = 0.3, XS = LEVERS.map((_, i) => (i - (NL - 1) / 2) * SP);
const CW = 2.1, CD = 0.62, TOP = 0.83, PIV = 0.73, REST = 0.18, PULL = -0.40, GRIP = 0.58;
const BANK = grp(scene);
// Unterbau, Korpus, Deckplatte, Zierleisten
add(BANK, rbox(CW - 0.06, 0.08, CD - 0.06, 0.01), LOOK.cabDark, 0, 0.04, 0);
add(BANK, rbox(CW, 0.70, CD, 0.014), LOOK.cab, 0, 0.43, 0);
add(BANK, rbox(CW + 0.08, 0.05, CD + 0.08, 0.012), LOOK.top, 0, TOP - 0.025, 0);
for (const y of [0.72, 0.2]) add(BANK, rbox(CW + 0.012, 0.022, 0.012, 0.004), LOOK.trim, 0, y, CD / 2 + 0.002);
for (const x of [-CW / 2 + 0.05, CW / 2 - 0.05]) add(BANK, rbox(0.04, 0.5, 0.012, 0.004), LOOK.trim, x, 0.46, CD / 2 + 0.002);
add(BANK, rbox(CW + 0.06, 0.06, 0.05, 0.01), LOOK.cab, 0, TOP + 0.03, -CD / 2 + 0.01);   // hintere Kante als Handauflage
// Schilder: oben das Schlagwort, unten ein Band (rot bei gesperrten Hebeln)
function plateTex(L) {return tex(640, 400, (g, w, h) => {
  const band = h * 0.36; g.fillStyle = LOOK.plateBg; g.fillRect(0, 0, w, h);
  g.fillStyle = L.lock ? LOOK.plateSub : LOOK.plateFree; g.fillRect(0, h - band, w, band);
  g.strokeStyle = LOOK.plateEdge; g.lineWidth = 12; g.strokeRect(6, 6, w - 12, h - 12);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = LOOK.plateInk;
  let fs = 104; g.font = `800 ${fs}px "Inter Tight"`; while (g.measureText(L.k).width > w - 64) {fs -= 2; g.font = `800 ${fs}px "Inter Tight"`;}
  g.fillText(L.k, w / 2, (h - band) / 2 + 6);
  g.fillStyle = STYLE === 2 ? '#f3ead4' : '#ffffff'; fs = 58; g.font = `700 ${fs}px Poppins`; while (g.measureText(L.sub).width > w - 60) {fs -= 2; g.font = `700 ${fs}px Poppins`;}
  g.fillText(L.sub, w / 2, h - band / 2 + 3);});}
LEVERS.forEach((L, i) => {const m = std('#ffffff', {map: plateTex(L), roughness: STYLE === 2 ? 0.25 : 0.4});
  add(BANK, rbox(0.27, 0.169, 0.008, 0.006), [LOOK.trim, LOOK.trim, LOOK.trim, LOOK.trim, m, LOOK.trim], XS[i], 0.49, CD / 2 + 0.006);   // nur die Vorderseite trägt die Schrift
  for (const sx of [-1, 1]) add(BANK, new THREE.CylinderGeometry(0.007, 0.007, 0.006, 12), LOOK.trim, XS[i] + sx * 0.118, 0.49, CD / 2 + 0.012).rotation.x = PI / 2;});
// Hebel: Schlitz mit Rahmen, Stange, Messingring, Griff mit Knauf, Handfalle; Lampe davor
const LV = [];
LEVERS.forEach((L, i) => {const x = XS[i];
  add(BANK, rbox(0.05, 0.004, 0.15, 0.002), LOOK.slot, x, TOP + 0.0005, 0, false);
  for (const sx of [-1, 1]) add(BANK, rbox(0.008, 0.008, 0.17, 0.002), LOOK.steel, x + sx * 0.03, TOP + 0.004, 0);
  for (const sz of [-1, 1]) add(BANK, rbox(0.068, 0.008, 0.008, 0.002), LOOK.steel, x, TOP + 0.004, sz * 0.081);
  const lv = grp(BANK, x, PIV, 0); lv.rotation.x = REST;
  add(lv, rbox(0.032, 0.53, 0.02, 0.005), LOOK.steel, 0, 0.255, 0);
  add(lv, rbox(0.007, 0.36, 0.007, 0.003), LOOK.steel, 0, 0.3, -0.016);                       // Klinkenstange hinten
  add(lv, new THREE.CylinderGeometry(0.024, 0.024, 0.018, 20), LOOK.trim, 0, 0.525, 0);
  const gm = std(LOOK.grip[i], {roughness: STYLE === 2 ? 0.35 : 0.45});
  add(lv, new THREE.CylinderGeometry(0.022, 0.025, 0.1, 22), gm, 0, GRIP, 0);
  add(lv, new THREE.SphereGeometry(0.027, 20, 14), gm, 0, GRIP + 0.062, 0);
  add(lv, rbox(0.011, 0.12, 0.011, 0.004), LOOK.steel, 0, GRIP - 0.005, -0.044);                 // Handfalle
  for (const y of [GRIP - 0.055, GRIP + 0.045]) add(lv, rbox(0.009, 0.011, 0.03, 0.003), LOOK.steel, 0, y, -0.028);
  add(BANK, new THREE.CylinderGeometry(0.02, 0.023, 0.012, 20), LOOK.trim, x, TOP + 0.006, 0.17);
  const lamp = add(BANK, new THREE.SphereGeometry(0.015, 18, 10, 0, PI * 2, 0, PI / 2),
    L.lock ? glow('#ff1e2c', STYLE === 2 ? 2.4 : 1.6) : std('#3a3530', {roughness: 0.2, emissive: new THREE.Color('#ffd9a0'), emissiveIntensity: 0}), x, TOP + 0.012, 0.17, false);
  LV.push({g: lv, L, x, a: REST, lamp});});
// Gesperrte Hebel: Kette dreimal um die Stange, rotes Vorhängeschloss vorne, Kette hinunter zu einer Öse neben dem Schlitz
const linkGeo = new THREE.TorusGeometry(0.0105, 0.0028, 8, 18); linkGeo.scale(1, 1.55, 1);
const chainAlong = (par, pts) => {const c = new THREE.CatmullRomCurve3(pts), len = c.getLength(), n = Math.max(2, Math.round(len / 0.026));
  for (let j = 0; j < n; j++) {const u = (j + 0.5) / n, p = c.getPointAt(u), d = c.getTangentAt(u);
    const l = add(par, linkGeo, LOOK.chain, p.x, p.y, p.z); l.quaternion.setFromUnitVectors(V3(0, 1, 0), d); l.rotateY(j % 2 ? PI / 2 : 0);}};
LV.forEach(v => {if (!v.L.lock) return; const x = v.x, H0 = 0.3, R = 0.036;
  const coil = []; for (let j = 0; j <= 48; j++) {const a = j / 48 * PI * 4 + PI / 2; coil.push(V3(R * Math.cos(a), H0 + 0.05 * j / 48, R * Math.sin(a)));}
  chainAlong(v.g, coil);
  // Vorhängeschloss hängt lotrecht (gegen die Neigung des Hebels gedreht), Bügel durch das vordere Kettenglied
  const lk = grp(v.g, 0, H0 - 0.004, R + 0.002); lk.rotation.x = -REST;
  const sh = add(lk, new THREE.TorusGeometry(0.019, 0.005, 10, 24, PI), LOOK.shackle, 0, -0.02, 0);
  for (const sx of [-1, 1]) add(lk, new THREE.CylinderGeometry(0.005, 0.005, 0.024, 10), LOOK.shackle, sx * 0.019, -0.032, 0);
  add(lk, rbox(0.062, 0.054, 0.024, 0.009), LOOK.lock, 0, -0.071, 0);
  add(lk, new THREE.CylinderGeometry(0.0065, 0.0065, 0.003, 16), std('#1a1a1a', {roughness: 0.5}), 0, -0.076, 0.0125).rotation.x = PI / 2;
  add(lk, rbox(0.004, 0.012, 0.003, 0.001), std('#1a1a1a', {roughness: 0.5}), 0, -0.085, 0.0125);
  // Öse neben dem Schlitz und Kette dorthin
  const ex = x + 0.085, ez = 0.02;
  add(BANK, new THREE.CylinderGeometry(0.012, 0.016, 0.01, 16), LOOK.steel, ex, TOP + 0.005, ez);
  const er = add(BANK, new THREE.TorusGeometry(0.015, 0.004, 8, 22), LOOK.steel, ex, TOP + 0.026, ez); er.rotation.y = PI / 2;
  v.g.updateMatrixWorld(true); BANK.updateMatrixWorld(true);
  const s0 = v.g.localToWorld(V3(R, H0 + 0.006, 0)), s1 = V3(ex, TOP + 0.035, ez), mid = s0.clone().lerp(s1, 0.5); mid.y -= 0.018;
  chainAlong(scene, [s0, mid, s1]);
  v.lock = lk;});

// ---------- Figur (gesichtslos, wie in „Abschiebungen“) ----------
const FX = (XS[0] + XS[1]) / 2, FZ = -0.48;
const hum = makeHuman({seed: 4711, top: LOOK.suit, pants: LOOK.suit, skin: LOOK.skin, hair: LOOK.hair, hairStyle: 'short', shoes: '#141416'});
hum.g.scale.setScalar(5); hum.g.position.set(FX, 0, FZ); scene.add(hum.g); hum.pose('stand');
{// Hemdkragen und Krawatte als Abziehbild, das der Rundung der Jacke folgt (Profil wie in human.js)
  const TP = [[-0.04, 0.0], [-0.03, 0.166], [0.08, 0.156], [0.2, 0.168], [0.3, 0.186], [0.38, 0.19], [0.42, 0.175], [0.45, 0.12], [0.475, 0.05], [0.48, 0.0]];
  const rAt = y => {for (let i = 0; i < TP.length - 1; i++) if (y <= TP[i + 1][0]) {const u = (y - TP[i][0]) / (TP[i + 1][0] - TP[i][0]); return TP[i][1] + (TP[i + 1][1] - TP[i][1]) * u;} return 0;};
  const X0 = -0.06, X1 = 0.06, Y0 = 0.29, Y1 = 0.474, tie = STYLE === 2 ? '#8a1c27' : '#6b1f2b';
  const dt = tex(256, 392, (g, w, h) => {const px = x => (x - X0) / (X1 - X0) * w, py = y => (Y1 - y) / (Y1 - Y0) * h;
    g.fillStyle = STYLE === 2 ? '#b9b1a3' : '#f6f4ef'; g.beginPath(); g.moveTo(px(-0.05), py(0.474)); g.lineTo(px(0.05), py(0.474)); g.lineTo(px(0), py(0.31)); g.closePath(); g.fill();
    g.fillStyle = tie; g.beginPath(); g.moveTo(px(-0.012), py(0.462)); g.lineTo(px(0.012), py(0.462)); g.lineTo(px(0.009), py(0.44)); g.lineTo(px(0.017), py(0.335));
    g.lineTo(px(0), py(0.318)); g.lineTo(px(-0.017), py(0.335)); g.lineTo(px(-0.009), py(0.44)); g.closePath(); g.fill();});
  const geo = new THREE.PlaneGeometry(X1 - X0, Y1 - Y0, 12, 24), P = geo.attributes.position;
  for (let i = 0; i < P.count; i++) {const x = P.getX(i), y = P.getY(i) + (Y0 + Y1) / 2, r = rAt(y), rx = r * 1.12, rz = r * 0.64;
    P.setXYZ(i, x, y, rz * Math.sqrt(Math.max(0, 1 - (x / Math.max(rx, 1e-4)) ** 2)) + 0.0016);}
  geo.computeVertexNormals();
  const dm = std('#ffffff', {map: dt, roughness: 0.7, transparent: true, alphaTest: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
  const dc = new THREE.Mesh(geo, dm); dc.receiveShadow = true; hum.J.torso.add(dc);}
// Zwei-Gelenk-IK für einen Arm: Hand (Mitte) auf ein Ziel in Weltkoordinaten, Ellbogen zur Polrichtung
const _m = new THREE.Matrix4();
function armIK(k, target, pole) {const J = hum.J, sh = J['sh' + k], el = J['el' + k], T = J.torso;
  hum.g.updateMatrixWorld(true);
  const tL = T.worldToLocal(target.clone()), qT = new THREE.Quaternion(); T.getWorldQuaternion(qT);
  const pL = pole.clone().applyQuaternion(qT.clone().invert());
  const d = tL.clone().sub(sh.position), L1 = 0.3, L2 = 0.3, D = clamp(d.length(), 0.08, L1 + L2 - 0.002), dn = d.clone().normalize();
  const A = Math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1)), B = Math.acos(clamp((L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2), -1, 1));
  const pd = pL.clone().sub(dn.clone().multiplyScalar(pL.dot(dn))).normalize();
  const u = dn.clone().multiplyScalar(Math.cos(A)).add(pd.clone().multiplyScalar(Math.sin(A))).normalize();
  const elbow = sh.position.clone().add(u.clone().multiplyScalar(L1)), f = tL.clone().sub(elbow).normalize();
  let n = u.clone().cross(f); if (n.lengthSq() < 1e-8) n = V3(1, 0, 0); n.normalize();
  const y = u.clone().negate(), z = n.clone().cross(y).normalize();
  sh.quaternion.setFromRotationMatrix(_m.makeBasis(n, y, z)); el.rotation.set(PI - B, 0, 0); el.updateMatrix();
  return D;}

// ---------- Umgebung ----------
function reichstag(par, o) {   // Reichstagsgebäude in echter Größe, Front zu +z, Mitte der Front bei x=0
  const g = grp(par), M = o.mat, Md = o.matDark || M;
  const facade = tex(2048, 512, (c, w, h) => {c.fillStyle = o.wall; c.fillRect(0, 0, w, h);
    for (let r = 0; r < 3; r++) for (let i = 0; i < 46; i++) {const x = 20 + i * (w - 40) / 46, y = h * (0.2 + r * 0.25);
      if (Math.abs(x - w / 2) < w * 0.11) continue; c.fillStyle = o.win(r, i); c.fillRect(x + 6, y, (w - 40) / 46 - 14, h * 0.15);}
    c.fillStyle = 'rgba(0,0,0,0.08)'; c.fillRect(0, h * 0.9, w, h * 0.1);});
  const fm = std('#ffffff', {map: facade, roughness: 0.85, ...(o.emis ? {emissiveMap: facade, emissive: new THREE.Color('#ffffff'), emissiveIntensity: o.emis} : {})});
  add(g, new THREE.BoxGeometry(141, 7, 66), Md, 0, 3.5, -33);
  const body = add(g, new THREE.BoxGeometry(137, 25, 60), [M, M, M, M, fm, M], 0, 7 + 12.5, -32);
  for (const sx of [-1, 1]) for (const z of [-11, -53]) {add(g, new THREE.BoxGeometry(24, 36, 22), M, sx * 57, 18, z);
    add(g, new THREE.BoxGeometry(26, 2, 24), Md, sx * 57, 36.5, z);}
  // Portikus mit sechs Säulen, Gebälk, Giebel und Inschrift
  for (let s = 0; s < 6; s++) add(g, new THREE.BoxGeometry(36 - s * 0.6, 1.2, 14 - s * 1.6), Md, 0, 0.6 + s * 1.2, 7 - s * 0.8);
  for (let i = 0; i < 6; i++) add(g, new THREE.CylinderGeometry(1.0, 1.1, 18, 20), M, -12.5 + i * 5, 7 + 9, 4);
  add(g, new THREE.BoxGeometry(31, 4.2, 6.5), M, 0, 27.1, 3.2);
  const ins = tex(1024, 128, (c, w, h) => {c.fillStyle = o.wall; c.fillRect(0, 0, w, h); c.fillStyle = o.ink; c.font = '700 74px "Inter Tight"'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('DEM DEUTSCHEN VOLKE', w / 2, h / 2 + 4);});
  const ip = add(g, new THREE.PlaneGeometry(26, 3.2), std('#ffffff', {map: ins, roughness: 0.9, ...(o.emis ? {emissiveMap: ins, emissive: new THREE.Color('#ffffff'), emissiveIntensity: o.emis * 0.6} : {})}), 0, 27.1, 6.46, false);
  const ped = new THREE.Shape([new THREE.Vector2(-16, 0), new THREE.Vector2(16, 0), new THREE.Vector2(0, 7.5)]);
  add(g, new THREE.ExtrudeGeometry(ped, {depth: 5.5, bevelEnabled: false}), M, 0, 29.2, 0.2);
  add(g, new THREE.BoxGeometry(32, 1, 6.5), Md, 0, 29.4, 3.2);
  // Glaskuppel mit Rippen und Spiegelkegel
  const dg = grp(g, 0, 32, -32);
  add(dg, new THREE.CylinderGeometry(21, 21, 2, 48), Md, 0, 1, 0);
  const dome = add(dg, new THREE.SphereGeometry(20, 48, 20, 0, PI * 2, 0, PI / 2), o.glass, 0, 2, 0, false); dome.scale.y = 1.15;
  for (let i = 0; i < 24; i++) {const a = i / 24 * PI * 2, pts = [];
    for (let j = 0; j <= 16; j++) {const b = j / 16 * PI / 2; pts.push(V3(Math.cos(a) * 20.15 * Math.sin(b), 2 + 23.2 * Math.cos(b), Math.sin(a) * 20.15 * Math.sin(b)));}
    add(dg, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.16, 5), o.rib, 0, 0, 0, false);}
  for (let j = 1; j < 8; j++) {const b = j / 8 * PI / 2, r = 20.15 * Math.sin(b), y = 2 + 23.2 * Math.cos(b);
    const ring = add(dg, new THREE.TorusGeometry(r, 0.14, 5, 64), o.rib, 0, y, 0, false); ring.rotation.x = PI / 2;}
  add(dg, new THREE.CylinderGeometry(1.5, 8, 18, 32, 1, true), o.cone, 0, 12, 0, false);
  return g;}
const placeRT = (g, dist, y = 0) => {const a = 26 * PI / 180; g.position.set(2.35 - dist * Math.sin(a), y, 4.14 - dist * Math.cos(a)); g.rotation.y = a; g.updateMatrixWorld(true);};
const sky = (top, mid, bot) => tex(16, 512, (c, w, h) => {const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, top); gr.addColorStop(0.55, mid); gr.addColorStop(1, bot); c.fillStyle = gr; c.fillRect(0, 0, w, h);});

let key = null, focusLight = null;
if (STYLE === 1) {   // Architekturmodell bei Tageslicht
  const bg = sky('#dfe3e6', '#ece9e3', '#efeae2'); bg.mapping = THREE.EquirectangularReflectionMapping; scene.background = bg; scene.fog = new THREE.Fog('#ece9e3', 80, 2600);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.5;
  const fl = add(scene, new THREE.PlaneGeometry(3000, 3000), std('#ece7de', {roughness: 0.95}), 0, 0, 0, false); fl.rotation.x = -PI / 2;
  const wm = std('#e9e5de', {roughness: 0.9}), wd = std('#dcd6cc', {roughness: 0.9});
  const rg = reichstag(scene, {mat: wm, matDark: wd, wall: '#e9e5de', ink: '#8a857c', win: () => '#c4bcb0', glass: phys('#e8eef0', {roughness: 0.15, transmission: 0.0, transparent: true, opacity: 0.55}), rib: std('#ffffff', {roughness: 0.7}), cone: std('#dcdcdc', {roughness: 0.3, metalness: 0.6})});
  placeRT(rg, 900);
  // Modellbäume (weiß, rund) links und rechts des Gebäudes wie im Tiergarten
  const tm = std('#f1eee8', {roughness: 0.95}), trunk = std('#dcd6cc', {roughness: 0.9});
  for (let i = 0; i < 18; i++) {const side = i % 2 ? 1 : -1, k = i >> 1, x = side * (84 + k * 17 + (i % 3) * 4), z = -6 - ((k * 29) % 62), r = 7 + (i % 3) * 1.6;
    add(rg, new THREE.CylinderGeometry(0.7, 0.9, 8, 8), trunk, x, 4, z); add(rg, new THREE.SphereGeometry(r, 18, 12), tm, x, 8 + r * 0.8, z);}
  scene.add(new THREE.HemisphereLight('#ffffff', '#d9d2c4', 0.9));
  key = new THREE.DirectionalLight('#fff3e2', 3.2); key.position.set(-4, 7, 5); key.castShadow = true; key.shadow.mapSize.set(4096, 4096);
  Object.assign(key.shadow.camera, {left: -3, right: 3, top: 3, bottom: -1.5, near: 1, far: 20}); key.shadow.bias = -0.0002; key.shadow.normalBias = 0.01; key.shadow.radius = 3; scene.add(key);
  const fill = new THREE.DirectionalLight('#e8eeff', 0.8); fill.position.set(5, 3, 6); scene.add(fill);
} else if (STYLE === 2) {   // Kontrollraum bei Nacht
  const nb = tex(16, 1024, (c, w, h) => {const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#02040a'); gr.addColorStop(0.3, '#060c1e');
    gr.addColorStop(0.44, '#13224a'); gr.addColorStop(0.5, '#33406a'); gr.addColorStop(0.53, '#1a1f2c'); gr.addColorStop(1, '#0b0c10'); c.fillStyle = gr; c.fillRect(0, 0, w, h);});
  nb.mapping = THREE.EquirectangularReflectionMapping; scene.background = nb;
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.12;
  const floorT = tex(1024, 1024, (c, w, h) => {c.fillStyle = '#16130f'; c.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) {c.fillStyle = i % 2 ? '#1a1612' : '#14110e'; c.fillRect(0, i * h / 16, w, h / 16 - 2);}});
  floorT.wrapS = floorT.wrapT = THREE.RepeatWrapping; floorT.repeat.set(4, 4);
  const fl = add(scene, new THREE.PlaneGeometry(14, 14), std('#ffffff', {map: floorT, roughness: 0.35, metalness: 0.1}), 0, 0, 0, false); fl.rotation.x = -PI / 2;
  const wall = std('#1a1d22', {roughness: 0.85}), frame = std('#2a2d33', {roughness: 0.5, metalness: 0.4});
  const WZ = -3.2, X0 = -2.7, X1 = 2.7, Y0 = 0.9, Y1 = 3.7;
  add(scene, new THREE.BoxGeometry(14, Y0, 0.2), wall, 0, Y0 / 2, WZ); add(scene, new THREE.BoxGeometry(14, 1.6, 0.2), wall, 0, Y1 + 0.8, WZ);
  for (const s of [-1, 1]) add(scene, new THREE.BoxGeometry(7 - X1, Y1 - Y0, 0.2), wall, s * (X1 + (7 - X1) / 2), (Y0 + Y1) / 2, WZ);
  for (const x of [X0, -0.9, 0.9, X1]) add(scene, new THREE.BoxGeometry(0.08, Y1 - Y0, 0.14), frame, x, (Y0 + Y1) / 2, WZ + 0.04);
  for (const y of [Y0, 3.05, Y1]) add(scene, new THREE.BoxGeometry(X1 - X0 + 0.08, 0.08, 0.14), frame, 0, y, WZ + 0.04);
  add(scene, new THREE.BoxGeometry(X1 - X0 + 0.3, 0.06, 0.32), frame, 0, Y0 - 0.03, WZ + 0.12);   // Fensterbank
  for (const s of [-1, 1]) add(scene, new THREE.BoxGeometry(0.2, 4.5, 14), wall, s * 7, 2.25, 0);
  // draußen: Nachthimmel und angestrahlter Reichstag
  const wm = std('#c9b89a', {roughness: 0.9, emissive: new THREE.Color('#ffcf8a'), emissiveIntensity: 0.05}), wd = std('#8f826c', {roughness: 0.9});
  const rg = reichstag(scene, {mat: wm, matDark: wd, wall: '#7a6b56', ink: '#f6e2b8', emis: 0.55, win: (r, i) => ((r * 7 + i * 13) % 5 === 0 ? '#ffd79a' : (r * 3 + i) % 4 === 0 ? '#c9a46c' : '#4a4236'),
    glass: new THREE.MeshStandardMaterial({color: '#1a1a22', emissive: new THREE.Color('#ffd9a0'), emissiveIntensity: 0.22, transparent: true, opacity: 0.9, roughness: 0.3}),
    rib: glow('#ffe7bf', 0.8), cone: glow('#ffeccc', 0.45)});
  placeRT(rg, 900, -1);
  const fa = new THREE.SpotLight('#ffcf8a', 7e3, 400, 0.22, 0.8, 1.6); fa.position.copy(rg.localToWorld(V3(0, 4, 120))); fa.target.position.copy(rg.localToWorld(V3(0, 20, 0))); scene.add(fa, fa.target);
  scene.add(new THREE.HemisphereLight('#3a4a70', '#120f0c', 0.35));
  const moon = new THREE.DirectionalLight('#9fb4ff', 0.35); moon.position.set(2, 4, -6); scene.add(moon);
  const front = new THREE.SpotLight('#ffe2b8', 6, 9, 0.5, 0.85, 1.5); front.position.set(1.6, 1.5, 3.6); front.target.position.set(0, 0.5, 0.3); scene.add(front, front.target);   // weiches Licht auf die Schilder
  // drei Pendelleuchten mit Lichtkegeln
  const shadeM = std('#2b4a3a', {roughness: 0.45, metalness: 0.3, side: THREE.DoubleSide}), innerM = glow('#fff2d6', 1.0);
  const coneMat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: {c: {value: new THREE.Color('#ffdca8')}, k: {value: 0.11}},
    vertexShader: 'varying float vY; varying vec3 vN; varying vec3 vV; void main(){ vY = uv.y; vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
    fragmentShader: 'uniform vec3 c; uniform float k; varying float vY; varying vec3 vN; varying vec3 vV; void main(){ float e = pow(abs(dot(vN, vV)), 1.6); float a = k * e * smoothstep(0.0, 0.35, vY) * (0.35 + 0.65 * vY); gl_FragColor = vec4(c * a, a); }'});
  for (const lx of [-0.75, 0, 0.75]) {const lg = grp(scene, lx, 2.45, 0.05);
    add(lg, new THREE.CylinderGeometry(0.004, 0.004, 1.6, 6), std('#111'), 0, 0.8 + 0.1, 0);
    add(lg, new THREE.CylinderGeometry(0.05, 0.26, 0.2, 32, 1, true), shadeM, 0, 0, 0);
    add(lg, new THREE.CylinderGeometry(0.045, 0.05, 0.04, 20), shadeM, 0, 0.11, 0);
    add(lg, new THREE.SphereGeometry(0.06, 16, 12), innerM, 0, -0.04, 0, false);
    const sl = new THREE.SpotLight('#ffdcaa', 9, 6, 0.62, 0.55, 1.4); sl.position.set(lx, 2.38, 0.05); sl.target.position.set(lx, 0, 0.05);
    sl.castShadow = true; sl.shadow.mapSize.set(1536, 1536); sl.shadow.bias = -0.0002; sl.shadow.normalBias = 0.01; scene.add(sl, sl.target);
    const cone = add(scene, new THREE.CylinderGeometry(0.24, 1.15, 2.3, 48, 1, true), coneMat, lx, 2.38 - 1.15, 0.05, false); cone.castShadow = false; cone.receiveShadow = false; NODEPTH.push(cone);}
  // Staub in den Lichtkegeln
  const N = 420, pos = new Float32Array(N * 3); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < N; i++) {const lx = [-0.75, 0, 0.75][i % 3], yy = 0.9 + r() * 1.4, rad = (0.24 + (2.38 - yy) / 2.3 * 0.9) * Math.sqrt(r()), a = r() * PI * 2;
    pos[i * 3] = lx + Math.cos(a) * rad; pos[i * 3 + 1] = yy; pos[i * 3 + 2] = 0.05 + Math.sin(a) * rad;}
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dust = new THREE.Points(pg, new THREE.PointsMaterial({color: '#ffe3b8', size: 0.005, transparent: true, opacity: 0.32, depthWrite: false, blending: THREE.AdditiveBlending}));
  scene.add(dust); NODEPTH.push(dust); window.DUST = dust;
} else {   // Weißes Studio
  const bg = '#e2ddd5'; scene.background = new THREE.Color(bg); scene.fog = new THREE.Fog(bg, 14, 34);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.6;
  const ft = tex(1024, 1024, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, '#f6f3ee'); gr.addColorStop(0.5, '#ece8e1'); gr.addColorStop(1, bg); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const fl = add(scene, new THREE.CircleGeometry(9, 96), std('#ffffff', {map: ft, roughness: 0.55}), 0, 0, 0.5, false); fl.rotation.x = -PI / 2;
  const fo = add(scene, new THREE.PlaneGeometry(200, 200), std(bg, {roughness: 0.95}), 0, -0.01, 0, false); fo.rotation.x = -PI / 2;
  scene.add(new THREE.HemisphereLight('#ffffff', '#cfc6b8', 0.65));
  key = new THREE.DirectionalLight('#fff6ea', 3.3); key.position.set(-3.5, 6.5, 4.2); key.castShadow = true; key.shadow.mapSize.set(4096, 4096);
  Object.assign(key.shadow.camera, {left: -3, right: 3, top: 3, bottom: -1.5, near: 1, far: 20}); key.shadow.bias = -0.0002; key.shadow.normalBias = 0.01; key.shadow.radius = 4; scene.add(key);
  const rim = new THREE.DirectionalLight('#eaf0ff', 1.2); rim.position.set(3, 4, -5); scene.add(rim);
  const fill = new THREE.DirectionalLight('#ffffff', 0.5); fill.position.set(4, 2, 6); scene.add(fill);}
// Fokuslicht: hellt die gezeigte Stelle auf
focusLight = new THREE.PointLight(STYLE === 2 ? '#ffe2b8' : '#ffffff', STYLE === 2 ? 0.0 : 0.6, 4, 2); scene.add(focusLight);

// ---------- Kamera: eine Fahrt von der Hand zurück auf das ganze Pult ----------
const K = (t, tg, az, el, d, fov = 30, ap = 0, foc = null) => ({t, tg, az, el, d, fov, ap, foc: foc || tg});
const KEYS = [K(0, V3(-0.73, 1.29, 0.05), 24, 4, 0.95, 30, 0.006), K(1.4, V3(-0.6, 1.25, 0.0), 22, 5, 1.55, 30, 0.004),
  K(2.6, V3(-0.3, 1.09, 0.05), 26, 6, 2.9, 33, 0.002), K(4.0, V3(0.02, 0.99, 0.1), 30, 6.5, 4.7, 36, 0.001)];
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
function camAt(t) {const ts = KEYS.map(k => k.t), f = g => mono(ts, KEYS.map(g), t);
  const k = {tg: V3(f(k => k.tg.x), f(k => k.tg.y), f(k => k.tg.z)), az: f(k => k.az), el: f(k => k.el), d: Math.exp(f(k => Math.log(k.d))), fov: f(k => k.fov), ap: f(k => k.ap)};
  const A = k.az * PI / 180, E = k.el * PI / 180;
  cam.position.copy(k.tg).add(V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)).multiplyScalar(k.d)); cam.fov = k.fov;
  cam.near = clamp(0.03 * k.d, 0.01, 0.5); cam.far = 2000; cam.updateProjectionMatrix(); cam.lookAt(k.tg); cam.updateMatrixWorld(); return k;}

// ---------- Nachbearbeitung ----------
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, cam));
const bokeh = new BokehPass(scene, cam, {focus: 1, aperture: 0, maxblur: 0.012}); composer.addPass(bokeh);
{const r0 = bokeh.render.bind(bokeh); bokeh.render = (...a) => {const hid = NODEPTH.filter(o => o.visible), bg = scene.background; hid.forEach(o => o.visible = false); scene.background = null;
  r0(...a); hid.forEach(o => o.visible = true); scene.background = bg;};}
if (STYLE === 2) composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.55, 0.6, 0.82));
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.08 + 0.5 - 0.01, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.06); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }'}));
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.9; vg.uniforms.darkness.value = STYLE === 2 ? 1.1 : 0.7; composer.addPass(vg);}

// ---------- Overlay ----------
if (STYLE !== 2) document.body.classList.add('light');
$('title').innerHTML = 'Was wäre, wenn die<br>AfD regiert?';
$('src').textContent = 'Modell vereinfacht';

// ---------- Zeit ----------
const leverAngle = (t, t0) => {const u = seg(t, t0, t0 + 0.75), e = eio(u), bounce = u >= 1 ? 0.025 * Math.exp(-(t - t0 - 0.75) * 9) * Math.sin((t - t0 - 0.75) * 30) : 0;
  return REST + (PULL - REST) * e + bounce;};
const HANDOFF = V3(0, 0, -0.004);   // Handmitte auf der Griffachse: die Hand umschließt den Griff
function gripWorld(v) {return new THREE.Vector3(0, GRIP, 0).applyAxisAngle(V3(1, 0, 0), v.a).add(V3(v.x, PIV, 0)).add(HANDOFF);}
function setT(t) {
  LV[0].a = leverAngle(t, 0.45); LV[1].a = leverAngle(t, 1.55);
  for (const v of LV) v.g.rotation.x = v.a;
  for (const v of LV.slice(0, 2)) {const on = seg(v.a, REST - 0.12, PULL + 0.03); v.lamp.material.emissiveIntensity = on * (STYLE === 2 ? 3.2 : 2.2);}
  const p0 = 1 - seg(LV[0].a, PULL, REST), p1 = 1 - seg(LV[1].a, PULL, REST);
  hum.J.pelvis.rotation.set(0.02 - 0.02 * (p0 + p1), 0.04 * (p0 - p1), 0); hum.J.torso.rotation.set(0.1 - 0.065 * (p0 + p1), 0.05 * (p0 - p1), 0);
  hum.J.head.rotation.set(0.16 + 0.03 * (p0 + p1), -0.16 + 0.32 * p1 * (1 - p0 * 0.5), 0);
  window.REACH = [armIK('L', gripWorld(LV[0]), V3(-0.35, -1, -0.15)), armIK('R', gripWorld(LV[1]), V3(0.35, -1, -0.15))];
  const k = camAt(t);
  bokeh.uniforms.focus.value = cam.position.distanceTo(k.tg); bokeh.uniforms.aperture.value = k.ap;
  focusLight.position.copy(cam.position).lerp(k.tg, 0.6).add(V3(0, 0.4, 0));
  $('sub').textContent = t < 1.9 ? 'Stell dir vor, die AfD stellt morgen den Kanzler.' : 'Welche Hebel könnte sie sofort umlegen, und welche wären blockiert?';
  if (window.DUST) window.DUST.rotation.y = 0.0;}
window.TOTAL = 120;
window.renderFrame = f => {setT(f / 30); composer.render();};
window.DBG = {renderer, scene, cam, THREE, LV, hum, gripWorld, setT};
setT(Q.has('t') ? +Q.get('t') : 3.9); composer.render();
window.ready = true;
