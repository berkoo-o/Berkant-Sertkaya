// „Was wäre, wenn die AfD regiert?“ – Einstieg B „Deutschland wird blau“ (7,5 s, Test vom 20.12.2026).
// Deutschland als dickes Reliefmodell aus 16 einzelnen Länderplatten in der Blauen Stunde. Bild 0 zeigt Sachsen-Anhalt schon in
// AfD-Blau (dort regiert seit Dezember 2026 der erste AfD-Ministerpräsident). Von dort läuft eine blaue Welle Land für Land
// über die Karte, die Kamera fährt zurück auf ganz Deutschland und gleitet dann nach Berlin auf die Kuppel des Reichstagsgebäudes zu
// (die nächste Szene schneidet durch die Kuppel in den Plenarsaal).
// Eine durchgehende Kamerafahrt, kein Schnitt. Platten bewegen sich nur senkrecht, zwischen ihnen bleibt eine Fuge.
// ?t=<Sekunde> zeigt ein Standbild, window.renderFrame(f) rendert Bild f (30 fps). Der ganze Zustand hängt nur von t ab.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import * as BGU from 'three/addons/utils/BufferGeometryUtils.js';
import {WT, TOTAL_S, AFD, overlay} from './hookov.js';

const W = 1080, H = 1920, PI = Math.PI;
const Q = new URLSearchParams(location.search);
await Promise.all(['800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Helfer ----------
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, smooth = x => x * x * (3 - 2 * x);
const bell = u => u <= 0 || u >= 1 ? 0 : Math.pow(Math.sin(PI * Math.pow(u, 0.72)), 2);   // weiche Glocke: schneller hoch, langsamer zurück
const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, metalness: 0, ...o});
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const hdr = (hex, k) => new THREE.Color(hex).multiplyScalar(k);

// ---------- Renderer ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMappingExposure = 1.12; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 600);
const HORIZON = new THREE.Color('#22375f'), ZENITH = new THREE.Color('#050916');
scene.fog = new THREE.Fog(HORIZON, 34, 170);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.16;

// Weltposition im Fragment-Shader: für die Lichtwelle auf den Platten und den hellen Schein auf dem Boden
const withWorld = (mat, uni, frag, at = '#include <emissivemap_fragment>') => {mat.onBeforeCompile = sh => {Object.assign(sh.uniforms, uni);
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;\n' + Object.keys(uni).map(k => `uniform ${typeof uni[k].value === 'number' ? 'float' : uni[k].value.isVector2 ? 'vec2' : 'vec3'} ${k};`).join('\n')).replace(at, at + '\n' + frag);};
  mat.customProgramCacheKey = () => frag; return mat;};

// ---------- Himmel und Boden ----------
{const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, fog: false, uniforms: {uH: {value: HORIZON}, uZ: {value: ZENITH}},
  vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform vec3 uH; uniform vec3 uZ; varying vec3 vD; void main(){ float h = clamp(normalize(vD).y, 0.0, 1.0); gl_FragColor = vec4(mix(uH, uZ, pow(h, 0.42)), 1.0); }'}));
  sky.frustumCulled = false; scene.add(sky);
  const gm = withWorld(std('#0c1220', {roughness: 0.62, metalness: 0.1}), {uGlow: {value: 2.3}}, 'diffuseColor.rgb *= 1.0 + uGlow * exp(-dot(vWP.xz, vWP.xz) / 70.0);', '#include <color_fragment>');
  const g = new THREE.Mesh(new THREE.CircleGeometry(380, 96), gm); g.rotation.x = -PI / 2; g.position.y = -0.004; g.receiveShadow = true; scene.add(g);}

// ---------- Licht: kühles Mondlicht von Nordwesten, blaues Himmelslicht ----------
scene.add(new THREE.HemisphereLight('#6f8fc9', '#0a0d16', 0.62));
const moon = new THREE.DirectionalLight('#b4caff', 1.9); moon.position.set(-9, 15, -7); moon.target.position.set(0, 0, 0); moon.castShadow = true; moon.shadow.mapSize.set(4096, 4096);
Object.assign(moon.shadow.camera, {left: -5.2, right: 5.2, top: 5.6, bottom: -5.6, near: 4, far: 36}); moon.shadow.bias = -0.0002; moon.shadow.normalBias = 0.012; moon.shadow.radius = 3; scene.add(moon, moon.target);
const rim = new THREE.DirectionalLight('#5f7fd0', 0.55); rim.position.set(8, 5, 9); scene.add(rim);

// ---------- Karte: 16 Länderplatten ----------
const MAPH = 8, K = MAPH / (55.06 - 47.27), C0 = Math.cos(51.2 * PI / 180);
const prj = ([lo, la]) => [(lo - 10.45) * C0 * K, (la - 51.165) * K];          // [x nach Osten, n nach Norden]; Welt: z = -n
const SH = 0.22, BT = 0.012, INSET = 0.016;                                     // Plattendicke, Fase, halbe Fugenbreite
const sArea = p => {let s = 0; for (let i = 0; i < p.length; i++) {const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1];} return s / 2;};
const insetRing = (p, d) => {const sg = Math.sign(sArea(p)) || 1, n = p.length;   // Rand um d nach innen (bei d < 0 nach außen) versetzen
  return p.map((q, i) => {const a = p[(i + n - 1) % n], b = p[(i + 1) % n];   // Gehrung: beide Kanten rücken gleich weit, an spitzen Ecken begrenzt
    let ax = -(q[1] - a[1]), ay = q[0] - a[0], bx = -(b[1] - q[1]), by = b[0] - q[0]; const la = Math.hypot(ax, ay) || 1, lb = Math.hypot(bx, by) || 1; ax /= la; ay /= la; bx /= lb; by /= lb;
    const k = sg * d * Math.min(2.2, 1 / Math.max(1e-3, 1 + ax * bx + ay * by)); return [q[0] + (ax + bx) * k, q[1] + (ay + by) * k];});};
const ringOf = (r, d) => {let p = r.map(prj); if (Math.hypot(p[0][0] - p[p.length - 1][0], p[0][1] - p[p.length - 1][1]) < 1e-9) p.pop(); return p.length < 3 ? null : insetRing(p, d);};
const inRing = (p, x, y) => {let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) {const a = p[i], b = p[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c;} return c;};

const noiseT = tex(512, 512, (g, w, h) => {const R = rng(77), d = g.createImageData(w, h);   // feine Körnung für die matte Oberfläche (kachelbar)
  for (let i = 0; i < w * h; i++) {const v = 118 + R() * 20; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255;} g.putImageData(d, 0, 0);
  g.globalAlpha = 0.5; for (let i = 0; i < 260; i++) {const x = R() * w, y = R() * h, r = 6 + R() * 26, v = R() < 0.5 ? 255 : 0; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${v},${v},${v},0.10)`); gr.addColorStop(1, `rgba(${v},${v},${v},0)`);
    g.fillStyle = gr; for (const ox of [-w, 0, w]) for (const oy of [-h, 0, h]) {g.beginPath(); g.arc(x + ox, y + oy, r, 0, PI * 2); g.fill();}}}, false);
noiseT.wrapS = noiseT.wrapT = THREE.RepeatWrapping; noiseT.repeat.set(1.3, 1.3);
const mottleT = tex(512, 512, (g, w, h) => {const R = rng(4242); g.fillStyle = '#e4e4e4'; g.fillRect(0, 0, w, h);   // sanfte, wolkige Helligkeitsunterschiede wie bei gegossenem Material (kachelbar)
  for (let i = 0; i < 150; i++) {const x = R() * w, y = R() * h, r = 30 + R() * 90, v = R() < 0.5 ? 255 : 150; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${v},${v},${v},0.2)`); gr.addColorStop(1, `rgba(${v},${v},${v},0)`);
    g.fillStyle = gr; for (const ox of [-w, 0, w]) for (const oy of [-h, 0, h]) {g.beginPath(); g.arc(x + ox, y + oy, r, 0, PI * 2); g.fill();}}}, false);
mottleT.wrapS = mottleT.wrapT = THREE.RepeatWrapping; mottleT.repeat.set(0.46, 0.46);

const C_SLATE = new THREE.Color('#343b49'), C_BLUE = new THREE.Color(AFD).lerp(new THREE.Color('#12406e'), 0.42), C_SIDE0 = new THREE.Color('#1b2029'), C_SIDE1 = new THREE.Color('#0f3d68');
const C_EDGE0 = hdr('#7e93b4', 0.5), C_EDGE1 = hdr('#8fd2ff', 1.0), C_EM = new THREE.Color(AFD), _c = new THREE.Color();
const WAVE = {uC: {value: new THREE.Vector2()}, uW: {value: 0.3}, uCol: {value: hdr('#59b8ff', 1)}};   // gemeinsame Werte der Lichtwelle
const WAVEFRAG = '{float dd = length(vWP.xz - uC); float bb = (dd - uR) / uW; totalEmissiveRadiance += uCol * exp(-bb * bb) * uAmp;}';
const geoData = await (await fetch(new URL('../data/bundeslaender.geo.json', import.meta.url))).json();   // Umrisse der Länder (gemeinfrei, wie in gruene/)
const LAND = [], byId = {};
// Berlin: Umriss mit mehr Punkten (Ecken zweimal abgerundet), damit er in der Nahaufnahme nicht zackig wirkt.
// Das Loch in Brandenburg wird aus demselben Umriss abgeleitet, so bleibt die Fuge ringsum gleich breit.
const chaikin = p => {const o = [], n = p.length; for (let i = 0; i < n; i++) {const a = p[i], b = p[(i + 1) % n]; o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]);} return o;};
const BER = (() => {const f = geoData.features.find(f => f.properties.id === 'DE-BE'); let p = f.geometry.coordinates[0].map(prj); if (Math.hypot(p[0][0] - p[p.length - 1][0], p[0][1] - p[p.length - 1][1]) < 1e-9) p.pop(); return p;})(), berRing = d => chaikin(chaikin(insetRing(BER, d)));   // erst versetzen, dann runden: keine Schleifen an engen Ecken
const BASE_BE = 0.05;   // Berlin steht als flacher Sockel etwas über dem Umland
for (const f of geoData.features) {
  const polys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates], shapes = [], parts = [], ribs = [];
  const isBE = f.properties.id === 'DE-BE', isBB = f.properties.id === 'DE-BB';
  for (const pl of polys) {const o = isBE ? berRing(INSET) : ringOf(pl[0], INSET); if (!o || Math.abs(sArea(o)) < 0.004) continue;
    const holes = isBB && pl.length > 1 ? [berRing(-INSET)] : pl.slice(1).map(hr => ringOf(hr, -INSET)).filter(hp => hp && Math.abs(sArea(hp)) > 0.004);
    const sh = new THREE.Shape(o.map(q => new THREE.Vector2(q[0], q[1]))); for (const hp of holes) sh.holes.push(new THREE.Path(hp.map(q => new THREE.Vector2(q[0], q[1]))));
    shapes.push(sh); parts.push({o, holes});
    // feine helle Grenzlinie auf der Oberseite, knapp innerhalb der Fase (rund um Berlin keine Linie: in der Nahaufnahme wäre sie ein breites Band)
    for (const [r, s] of isBE ? [] : isBB ? [[o, 1]] : [[o, 1], ...holes.map(hp => [hp, -1])]) {const a = insetRing(r, s * (BT + 0.005)), b = insetRing(r, s * (BT + 0.0155)), n = r.length, pos = [], idx = [];
      for (let i = 0; i < n; i++) pos.push(a[i][0], SH + 0.0035, -a[i][1], b[i][0], SH + 0.0035, -b[i][1]);
      for (let i = 0; i < n; i++) {const j = (i + 1) % n; idx.push(i * 2, i * 2 + 1, j * 2, j * 2, i * 2 + 1, j * 2 + 1);}
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); ribs.push(g);}}
  const eg = new THREE.ExtrudeGeometry(shapes, {depth: SH - 2 * BT, bevelEnabled: true, bevelThickness: BT, bevelSize: BT, bevelOffset: -BT, bevelSegments: 2, curveSegments: 1}); eg.rotateX(-PI / 2); eg.translate(0, BT, 0);
  const uni = {uR: {value: 0}, uAmp: {value: 0}};
  const top = withWorld(std(C_SLATE.clone(), {roughness: 0.78, map: mottleT, bumpMap: noiseT, bumpScale: 1.4, emissive: new THREE.Color(0, 0, 0)}), {...WAVE, ...uni}, WAVEFRAG), side = std(C_SIDE0.clone(), {roughness: 0.55, metalness: 0.15});
  const g = new THREE.Group(), slab = new THREE.Mesh(eg, [top, side]); slab.castShadow = slab.receiveShadow = true; g.add(slab);
  const edge = new THREE.MeshBasicMaterial({color: C_EDGE0.clone(), side: THREE.DoubleSide}); if (ribs.length) g.add(new THREE.Mesh(BGU.mergeGeometries(ribs), edge));
  scene.add(g);
  // Schwerpunkt (nach Fläche gewichtet) für die Reihenfolge der Welle
  let A = 0, cx = 0, cy = 0; for (const {o} of parts) {const a = Math.abs(sArea(o)); let sx = 0, sy = 0; for (const q of o) {sx += q[0]; sy += q[1];} A += a; cx += sx / o.length * a; cy += sy / o.length * a;}
  const L = {id: f.properties.id, g, top, side, edge, uni, parts, area: A, c: [cx / A, cy / A]}; LAND.push(L); byId[L.id] = L;}
const inLand = (L, x, y) => L.parts.some(({o, holes}) => inRing(o, x, y) && !holes.some(hp => inRing(hp, x, y)));
const landAt = (x, y) => LAND.find(L => inLand(L, x, y));
const ST = byId['DE-ST'], BE = byId['DE-BE']; if (!ST || !BE) throw new Error('Karte: Sachsen-Anhalt oder Berlin fehlt');
WAVE.uC.value.set(ST.c[0], -ST.c[1]);
// Welle: Start je Land nach dem Abstand seines Schwerpunkts zu Sachsen-Anhalt
const T_WAVE = WT.q1, DMAX = Math.max(...LAND.map(L => Math.hypot(L.c[0] - ST.c[0], L.c[1] - ST.c[1]))), VWAVE = DMAX / 1.32;
for (const L of LAND) {L.dist = Math.hypot(L.c[0] - ST.c[0], L.c[1] - ST.c[1]); L.t0 = T_WAVE + L.dist / VWAVE;}

// ---------- Stadtlichter: warme Punkte mit weichem Schein, dazu viele kleine Orte ----------
const haloT = tex(128, 128, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.42)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const CITIES = [['Hamburg', 9.99, 53.55, 1.25], ['München', 11.58, 48.14, 1.2], ['Köln', 6.96, 50.94, 1.15], ['Frankfurt', 8.68, 50.11, 1.1], ['Stuttgart', 9.18, 48.78, 1.0], ['Düsseldorf', 6.78, 51.23, 0.95],
  ['Leipzig', 12.37, 51.34, 1.0], ['Dresden', 13.74, 51.05, 0.95], ['Hannover', 9.73, 52.37, 0.95], ['Magdeburg', 11.63, 52.13, 0.9], ['Bremen', 8.80, 53.08, 0.9], ['Nürnberg', 11.08, 49.45, 0.95],
  ['Dortmund', 7.47, 51.51, 0.95], ['Essen', 7.01, 51.46, 0.85], ['Kiel', 10.13, 54.32, 0.75], ['Rostock', 12.10, 54.09, 0.75], ['Erfurt', 11.03, 50.98, 0.75], ['Kassel', 9.48, 51.31, 0.7], ['Saarbrücken', 7.00, 49.23, 0.7],
  ['Mainz', 8.27, 50.00, 0.7], ['Karlsruhe', 8.40, 49.01, 0.75], ['Freiburg', 7.85, 47.99, 0.7], ['Augsburg', 10.90, 48.37, 0.75], ['Halle', 11.97, 51.48, 0.8], ['Chemnitz', 12.92, 50.83, 0.75],
  ['Schwerin', 11.41, 53.63, 0.65], ['Münster', 7.63, 51.96, 0.75], ['Bielefeld', 8.53, 52.02, 0.75], ['Mannheim', 8.47, 49.49, 0.75], ['Regensburg', 12.10, 49.02, 0.65], ['Würzburg', 9.93, 49.79, 0.65], ['Cottbus', 14.33, 51.76, 0.6],
  ['Lübeck', 10.69, 53.87, 0.7], ['Oldenburg', 8.21, 53.14, 0.6], ['Osnabrück', 8.05, 52.28, 0.65], ['Braunschweig', 10.52, 52.27, 0.7], ['Ulm', 9.99, 48.40, 0.6], ['Koblenz', 7.59, 50.36, 0.6], ['Dessau', 12.24, 51.84, 0.55], ['Stendal', 11.86, 52.60, 0.5]];
const lampG = new THREE.SphereGeometry(1, 28, 10, 0, PI * 2, 0, PI / 2), lampM = new THREE.MeshBasicMaterial({color: hdr('#ffd9a0', 2.6)}), haloG = new THREE.PlaneGeometry(1, 1); haloG.rotateX(-PI / 2);
const haloM = new THREE.MeshBasicMaterial({map: haloT, color: hdr('#ffb866', 0.5), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false});
const NODEPTH = [];   // durchscheinender Schein: nicht in die Tiefenkarte der Unschärfe zeichnen
const CITYPOS = [];
for (const [name, lo, la, s] of CITIES) {const [x, n] = prj([lo, la]), L = landAt(x, n); if (!L) {console.warn('Stadt außerhalb der Platten:', name); continue;}
  const r = 0.018 * s, m = new THREE.Mesh(lampG, lampM); m.scale.set(r, r * 0.7, r); m.position.set(x, SH, -n); L.g.add(m);
  const hl = new THREE.Mesh(haloG, haloM); hl.scale.setScalar(0.42 * s); hl.position.set(x, SH + 0.006, -n); hl.renderOrder = 2; L.g.add(hl); NODEPTH.push(hl); CITYPOS.push([x, n]);}
{const R = rng(20261220), dotG = new THREE.SphereGeometry(1, 8, 4, 0, PI * 2, 0, PI / 2), dotM = new THREE.MeshBasicMaterial({color: '#ffffff'}), d = new THREE.Object3D(), col = new THREE.Color();
  for (const L of LAND) {if (L === BE) continue; const pts = [], want = Math.round(L.area * 13); let bx0 = 1e9, bx1 = -1e9, by0 = 1e9, by1 = -1e9;
    for (const {o} of L.parts) for (const q of o) {bx0 = Math.min(bx0, q[0]); bx1 = Math.max(bx1, q[0]); by0 = Math.min(by0, q[1]); by1 = Math.max(by1, q[1]);}
    for (let k = 0; k < want * 40 && pts.length < want; k++) {const x = bx0 + R() * (bx1 - bx0), y = by0 + R() * (by1 - by0), pr = R(), sz = R();
      let ok = inLand(L, x, y); for (let a = 0; ok && a < 6; a++) ok = inLand(L, x + Math.cos(a * PI / 3) * 0.07, y + Math.sin(a * PI / 3) * 0.07);   // Abstand zum Plattenrand
      if (ok) ok = !CITYPOS.some(c => Math.hypot(c[0] - x, c[1] - y) < 0.1) && !pts.some(c => Math.hypot(c[0] - x, c[1] - y) < 0.085);
      if (ok) pts.push([x, y, pr, sz]);}
    if (!pts.length) continue;
    const im = new THREE.InstancedMesh(dotG, dotM, pts.length); pts.forEach(([x, y, pr, sz], i) => {const r = 0.0085 + sz * sz * 0.0075; d.position.set(x, SH, -y); d.scale.set(r, r * 0.6, r); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
      im.setColorAt(i, col.set(pr < 0.2 ? '#fff1d6' : '#ffc98a').multiplyScalar(0.75 + sz * 1.0));});
    im.frustumCulled = false; L.g.add(im);}}

// ---------- Reichstagsgebäude in Berlin: Block mit vier Ecktürmen, Säulenvorbau, Glaskuppel mit Rippen (ohne Fahnen, ohne Schrift) ----------
// Gebaut in Metern (Front nach +z), dann verkleinert und so gedreht, dass die Front wie in Wirklichkeit nach Westen zeigt.
const RT = new THREE.Group(); let DOME_Y = 0, RS = 0.00098;
{const stone = std('#c2b6a0', {roughness: 0.82}), stoneD = std('#9c9282', {roughness: 0.85}), roof = std('#5f6873', {roughness: 0.6, metalness: 0.2}), steel = std('#dfe8f2', {roughness: 0.35, metalness: 0.6, emissive: new THREE.Color('#9fc4ff'), emissiveIntensity: 0.35});
  const winM = new THREE.MeshBasicMaterial({color: hdr('#ffcf8a', 1.9)}), paveM = std('#3b4350', {roughness: 0.8}), lawnM = std('#2a3a33', {roughness: 0.9});
  const B = [], BD = [], RF = [], WN = [], ST_ = [];
  const box = (arr, w, h, d, x, y, z) => {const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y + h / 2, z); arr.push(g);};
  const cyl = (arr, r0, r1, h, x, y, z, n = 20) => {const g = new THREE.CylinderGeometry(r0, r1, h, n); g.translate(x, y + h / 2, z); arr.push(g);};
  // Vorplatz mit Rasenfeld, Sockel, Baukörper, Gesims, Dachaufbau
  const pv = new THREE.BoxGeometry(172, 1.2, 150); pv.translate(0, 0.6, 22); const lw = new THREE.BoxGeometry(84, 0.5, 18); lw.translate(0, 1.45, 84);
  box(BD, 143, 3, 103, 0, 1.2, 0); box(B, 137, 24, 97, 0, 4.2, 0); box(BD, 140, 1.8, 100, 0, 28.2, 0); box(B, 133, 3, 93, 0, 30, 0); box(RF, 118, 2.4, 78, 0, 33, 0);
  // vier Ecktürme mit Gesims und Aufsatz
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {const x = sx * 61, z = sz * 41; box(B, 21, 40, 21, x, 4.2, z); box(BD, 23, 1.8, 23, x, 44.2, z); box(B, 17, 4, 17, x, 46, z); box(RF, 13, 2.2, 13, x, 50, z);
    for (const [dx, dz] of [[sx, 0], [0, sz]]) for (const yy of [13, 23, 34]) for (const o of [-4.2, 4.2]) box(WN, dx ? 0.9 : 3.2, 5.2, dz ? 0.9 : 3.2, x + dx * 10.5 + (dz ? o : 0), yy, z + dz * 10.5 + (dx ? o : 0));}
  // Mittelrisalit mit Freitreppe, sechs Säulen, Gebälk und Giebeldreieck
  box(B, 50, 26, 6, 0, 4.2, 51.5); for (let i = 0; i < 4; i++) box(BD, 54 - i * 1.2, 1.55, 17 - i * 2.6, 0, 1.2 + i * 1.55, 54.5 + 8.5 - i * 1.3);
  for (let i = 0; i < 6; i++) {const x = (i - 2.5) * 8.2; cyl(B, 1.55, 1.75, 18.6, x, 7.4, 60.2, 16); box(BD, 4.4, 0.9, 4.4, x, 7.4, 60.2); box(BD, 4.2, 0.9, 4.2, x, 25.1, 60.2);}
  box(B, 50, 3.2, 9.6, 0, 26, 58.3); box(BD, 52, 1.1, 10.6, 0, 29.2, 58.3);
  {const s = new THREE.Shape([new THREE.Vector2(-26, 0), new THREE.Vector2(26, 0), new THREE.Vector2(0, 9.5)]), g = new THREE.ExtrudeGeometry(s, {depth: 10.2, bevelEnabled: false}); g.translate(0, 30.3, 53.2); B.push(g.toNonIndexed());}
  for (let i = 0; i < 5; i++) box(WN, 3.6, 11, 0.9, (i - 2) * 8.2, 10, 54.5);                                  // hohe Portalfenster hinter den Säulen
  // Fensterreihen an allen vier Seiten (zwischen Türmen und Vorbau)
  for (const yy of [10.5, 20]) {for (const sz of [-1, 1]) for (let x = -45; x <= 45; x += 7.5) {if (sz > 0 && Math.abs(x) < 27) continue; box(WN, 3.2, 5.6, 0.9, x, yy, sz * 48.5);}
    for (const sx of [-1, 1]) for (let z = -26.25; z <= 26.25; z += 7.5) box(WN, 0.9, 5.6, 3.2, sx * 68.5, yy, z);}
  // Kuppel: Sockelring, Rippen, Ringe, Spiegeltrichter, Glas
  const DY = 35.4, DR = 24, DSY = 1.08; cyl(B, 26.5, 27.5, 2.6, 0, 33, 0, 48); cyl(ST_, 25.2, 25.2, 1.2, 0, DY - 0.2, 0, 48);
  for (let i = 0; i < 24; i++) {const g = new THREE.TorusGeometry(DR, 0.3, 5, 20, PI / 2 * 0.93); g.rotateY(i * PI / 12); g.scale(1, DSY, 1); g.translate(0, DY + 1, 0); ST_.push(g);}
  for (const a of [0.3, 0.62, 0.95, 1.25]) {const g = new THREE.TorusGeometry(DR * Math.cos(a), 0.28, 5, 48); g.rotateX(PI / 2); g.translate(0, DY + 1 + DR * DSY * Math.sin(a), 0); ST_.push(g);}
  cyl(ST_, 2.4, 2.4, 0.9, 0, DY + 1 + DR * DSY * Math.sin(PI / 2 * 0.93) - 0.2, 0, 24);
  const m = (arr, mat, cast = true) => {const o = new THREE.Mesh(BGU.mergeGeometries(arr.map(g => g.index ? g.toNonIndexed() : g)), mat); o.castShadow = cast; o.receiveShadow = true; RT.add(o); return o;};
  const p1 = new THREE.Mesh(pv, paveM), p2 = new THREE.Mesh(lw, lawnM); p1.receiveShadow = p2.receiveShadow = true; p1.castShadow = true; RT.add(p1, p2);
  m(B, stone); m(BD, stoneD); m(RF, roof); m(WN, winM, false); m(ST_, steel);
  const coneG = new THREE.CylinderGeometry(6.6, 1.3, 20, 28, 1, true); coneG.translate(0, DY + 1 + 11.5, 0);
  const cone = new THREE.Mesh(coneG, new THREE.MeshBasicMaterial({color: hdr('#dcecff', 1.25), side: THREE.DoubleSide})); RT.add(cone);
  const glowF = new THREE.Mesh(new THREE.CircleGeometry(23.6, 40), new THREE.MeshBasicMaterial({color: hdr('#ffe2b4', 0.8)})); glowF.rotation.x = -PI / 2; glowF.position.y = DY + 1.15; RT.add(glowF);
  const glassG = new THREE.SphereGeometry(DR - 0.25, 48, 20, 0, PI * 2, 0, PI / 2); glassG.scale(1, DSY, 1); glassG.translate(0, DY + 1, 0);
  const glass = new THREE.Mesh(glassG, new THREE.MeshPhysicalMaterial({color: '#bcd9ff', roughness: 0.08, metalness: 0, transparent: true, opacity: 0.2, emissive: new THREE.Color('#7fb2ff'), emissiveIntensity: 0.25, envMapIntensity: 5})); glass.renderOrder = 3; RT.add(glass);
  // Standort: Schwerpunkt der Berliner Platte; so weit verkleinern, dass Vorplatz und Gebäude sicher auf der Platte liegen
  // lokal (lx quer, lz zur Front) → Welt: Front zeigt nach Westen, also x = cx - lz und n = cn - lx
  const fits = (s, cx, cn) => {for (let i = 0; i <= 12; i++) for (let j = 0; j <= 12; j++) {const lx = (-86 + i * 172 / 12) * s, lz = (-53 + j * 150 / 12) * s;
    for (const [mx, my] of [[0.04, 0], [-0.04, 0], [0, 0.04], [0, -0.04]]) if (!inLand(BE, cx - lz + mx, cn - lx + my)) return false;} return true;};
  let cx = BE.c[0], cn = BE.c[1], ok = false;
  for (; RS > 0.0005 && !ok; RS *= ok ? 1 : 0.96) for (const dx of [0.02, 0.04, 0, 0.06, -0.02]) {for (const dn of [0, 0.02, -0.02, 0.04, -0.04]) if (fits(RS, BE.c[0] + dx, BE.c[1] + dn)) {cx = BE.c[0] + dx; cn = BE.c[1] + dn; ok = true; break;} if (ok) break;}
  if (!ok) console.warn('Reichstag passt nicht auf die Berliner Platte');
  RT.scale.setScalar(RS); RT.rotation.y = -PI / 2; RT.position.set(cx, SH, -cn); BE.g.add(RT); DOME_Y = SH + BASE_BE + (DY + 1 + DR * DSY * 0.55) * RS;
  // warmes Licht an der Westfront und kühles Licht aus der Kuppel
  const wl = (c, i, dist, lx, ly, lz) => {const l = new THREE.PointLight(c, i, dist, 2); l.position.set(lx, ly, lz); RT.add(l);};
  wl('#ffc98a', 0.017, 0.7, 0, 30, 105); wl('#ffc98a', 0.008, 0.6, -100, 26, 10); wl('#ffc98a', 0.008, 0.6, 100, 26, 10); wl('#ffc98a', 0.006, 0.6, 0, 26, -75); wl('#cfe2ff', 0.007, 0.4, 0, 72, 0);}
const DOME = V3(RT.position.x, DOME_Y, RT.position.z);

// ---------- Kamera: eine Fahrt – nah über Sachsen-Anhalt, zurück auf ganz Deutschland, dann auf die Kuppel zu ----------
const KEY = (t, tg, az, el, d, ap) => ({t, tg, az, el, d, ap});
const STC = V3(ST.c[0] + 0.02, SH, -ST.c[1] + 0.12);
const KEYS = [KEY(0, STC, 15, 25, 4.15, 0.0034), KEY(1.5, STC.clone().add(V3(-0.03, 0, 0.06)), 11.5, 28.5, 4.75, 0.003),
  KEY(3.55, V3(-0.05, 0.1, 0.3), -3, 55, 28.2, 0.0), KEY(4.25, V3(0.0, 0.1, 0.22), -7, 54, 26.6, 0.0),
  KEY(5.85, DOME.clone().add(V3(0, -0.02, 0)), -36, 27, 2.1, 0.008),   // das Blickziel liegt früh auf dem Reichstag, danach nur noch näher heran
  KEY(7.5, DOME.clone().add(V3(0, -0.006, 0)), -57, 14, 0.56, 0.045), KEY(8.6, DOME.clone(), -66, 11, 0.27, 0.06)];
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
const KT = KEYS.map(k => k.t);
function camAt(t) {const f = g => mono(KT, KEYS.map(g), t);
  // Das Ziel wandert im Bild mit konstantem Verhältnis zur Entfernung: dafür wird es über denselben Verlauf wie log(d) gemischt
  const k = {tg: V3(f(k => k.tg.x), f(k => k.tg.y), f(k => k.tg.z)), az: f(k => k.az), el: f(k => k.el), d: Math.exp(f(k => Math.log(k.d))), ap: f(k => k.ap)};
  const A = k.az * PI / 180, E = k.el * PI / 180;
  cam.position.copy(k.tg).add(V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)).multiplyScalar(k.d));
  cam.near = clamp(0.06 * k.d, 0.02, 2); cam.far = 900; cam.updateProjectionMatrix(); cam.lookAt(k.tg); cam.updateMatrixWorld(); return k;}

// ---------- Nachbearbeitung: Tiefenschärfe, sanftes Leuchten, Vignette, feines Raster gegen Farbstufen im Dunkeln ----------
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, cam));
const bokeh = new BokehPass(scene, cam, {focus: 1, aperture: 0, maxblur: 0.0085}); composer.addPass(bokeh);
{const r0 = bokeh.render.bind(bokeh); bokeh.render = (...a) => {const hid = NODEPTH.filter(o => o.visible), bg = scene.background; hid.forEach(o => o.visible = false); scene.background = null; r0(...a); hid.forEach(o => o.visible = true); scene.background = bg;};}
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.42, 0.55, 0.9));
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.06 + 0.5, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.08);
      x += (hash(floor(vUv * vec2(1080.0, 1920.0))) - 0.5) * (1.6 / 255.0); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }`}));   // das Raster steht still (hängt nur vom Bildpunkt ab)
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.9; vg.uniforms.darkness.value = 0.95; composer.addPass(vg);}

// Nur für diesen Einstieg: kräftigerer, höher reichender dunkler Verlauf hinter dem zweizeiligen Untertitel (blendet mit dem Anflug ein)
const SUBSHADE = document.createElement('div');
SUBSHADE.style.cssText = 'position:absolute;inset:0;pointer-events:none;opacity:0;background:linear-gradient(to top,rgba(6,7,14,.9) 0,rgba(6,7,14,.86) 330px,rgba(6,7,14,.78) 470px,rgba(6,7,14,.5) 600px,rgba(6,7,14,0) 780px)';
document.getElementById('ov').before(SUBSHADE);

// ---------- Zeit: der ganze Zustand aus t ----------
const T_UP0 = WT.afd, LIFT_ST = 0.095, LIFT = 0.1;
function setT(t) {
  const near = smooth(seg(t, 4.6, 6.0));   // Anflug auf Berlin: Grenzlinien etwas zurücknehmen, Unschärfe weiter öffnen
  const ring = VWAVE * (t - T_WAVE), ringA = smooth(seg(t, T_WAVE, T_WAVE + 0.18)) * (1 - smooth(seg(t, T_WAVE + 1.45, T_WAVE + 1.95))) * 0.4;
  for (const L of LAND) {let k, y, glow = 0;
    if (L === ST) {   // Sachsen-Anhalt: von Anfang an blau, hebt sich bei „AfD.“ und senkt sich wieder, sobald die Welle läuft
      k = 1; y = LIFT_ST * (eio(seg(t, T_UP0, T_UP0 + 0.8)) - eio(seg(t, T_WAVE + 0.5, T_WAVE + 1.5))); glow = 0.2 * bell(seg(t, T_UP0, T_UP0 + 1.25));
      const p = seg(t, T_UP0 + 0.05, T_UP0 + 1.0); L.uni.uR.value = t < T_WAVE ? -0.2 + p * 1.75 : ring; L.uni.uAmp.value = t < T_WAVE ? 0.42 * bell(p) : ringA;
    } else {const a = t - L.t0; k = smooth(seg(a, 0, 0.45)); y = LIFT * bell(a / 0.85); glow = 0.14 * bell(a / 0.9); L.uni.uR.value = ring; L.uni.uAmp.value = ringA;}
    L.g.position.y = y + (L === BE ? BASE_BE : 0); L.top.color.lerpColors(C_SLATE, C_BLUE, k); L.top.emissive.copy(C_EM).multiplyScalar(k * (0.11 + glow));
    L.side.color.lerpColors(C_SIDE0, C_SIDE1, k); L.edge.color.lerpColors(C_EDGE0, C_EDGE1, k).lerp(_c.copy(C_BLUE).multiplyScalar(1.22), near * 0.88);}
  const k = camAt(t);
  bokeh.uniforms.focus.value = cam.position.distanceTo(k.tg); bokeh.uniforms.aperture.value = k.ap; bokeh.uniforms.maxblur.value = 0.0085 + 0.0075 * near;
  scene.fog.near = 1.3 * k.d + 1.2; scene.fog.far = 6.2 * k.d + 12;   // Dunst rückt mit der Kamera heran: Tiefe in den Nahaufnahmen, klare Sicht in der Totale
  SUBSHADE.style.opacity = smooth(seg(t, 3.9, 4.7)).toFixed(3);
  overlay(t, {big: true, bigOut: 1.62, titleIn: 1.82, src: 'Modell vereinfacht'});}
window.TOTAL = TOTAL_S * 30;
window.renderFrame = f => {setT(f / 30); composer.render();};
window.DBG = {renderer, scene, cam, THREE, LAND, RT, setT, camAt, KEYS, RS};
setT(Q.has('t') ? +Q.get('t') : 0); composer.render();
window.ready = true;
