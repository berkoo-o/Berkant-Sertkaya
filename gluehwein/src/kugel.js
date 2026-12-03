// „Wo landen deine 5 € für den Glühwein?“ – Look „Nachtmarkt in der Schneekugel“ (gewählt am 03.12.2026, Licht danach weicher).
// Ein nächtlicher Weihnachtsmarkt als Miniatur in einer Schneekugel. Die Kamera bleibt immer außerhalb des Glases und fährt mit Teleobjektiv an die Stellen heran.
// Roter Faden: das rote Preisschild „5,00 €“ am Sockel und der rote Kostenbalken oben, von dem bei jedem Posten ein Stück abbricht, bis nur der Rest für den Betreiber übrig ist.
// Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
import {THREE, W, H, RED, REDS, PI, R, canvasTex, T, fit, stall, person, tree, bokehBg, woodTex, STD as M} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
const Q = new URLSearchParams(location.search);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u), eo = u => 1 - Math.pow(1 - u, 3), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '500 170px Poppins', '600 40px "Inter Tight"', '700 40px "Inter Tight"', '800 96px "Inter Tight"', '900 96px "Inter Tight"'].map(f => document.fonts.load(f)));
const VO = 0.15, OUT0 = 54.6, END_V = 58.3;
const WORDS = (await (await fetch('voice/words.json')).json()).words;
const $ = id => document.getElementById(id);
document.body.className = 'dark';

// ------------------------------------------------------------------ Renderer und Licht (Werte aus dem Stiltest s6, weiches Licht)
const renderer = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = bokehBg('#070b18', '#16203a', 70, ['255,190,110', '140,170,255', '255,215,150']);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.18;
scene.add(new THREE.HemisphereLight(0x5a74b0, 0x14141c, 0.5));
const moon = new THREE.DirectionalLight(0x9db4ff, 1.3); moon.position.set(-3, 5, 3); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); moon.shadow.bias = -0.0004; moon.shadow.normalBias = 0.01;
Object.assign(moon.shadow.camera, {left: -2, right: 2, top: 2.5, bottom: -1, near: 1, far: 12}); scene.add(moon);
const rim = new THREE.DirectionalLight(0xffc890, 0.8); rim.position.set(3, 2, -4); scene.add(rim);
const top = new THREE.SpotLight(0xfff2e0, 3.5, 12, 0.32, 0.5, 1.2); top.position.set(0.6, 6, 2); top.target.position.set(0, 1.0, 0); scene.add(top, top.target);
const glowIn = new THREE.PointLight(0xffb060, 0.25, 1.6, 1.6); glowIn.position.set(0, 1.4, 0.3); scene.add(glowIn);
const under = new THREE.PointLight(0xffb060, 0.5, 2.5, 1.5); under.position.set(0, 0.35, 1.6); scene.add(under);
const focus = new THREE.PointLight(0xffe2b8, 0, 0.9, 1.6); scene.add(focus);   // Fokuslicht folgt dem Blickpunkt in den Nahaufnahmen

// ------------------------------------------------------------------ Tisch, Sockel, rotes Schild
const table = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), M(0xffffff, {map: woodTex('#2a1a12', 'rgba(0,0,0,', 200, [3, 3]), rough: 0.5})); table.rotation.x = -PI / 2; table.receiveShadow = true; scene.add(table);
const pts = [[0, 0], [1.02, 0], [1.05, 0.04], [1.0, 0.1], [0.94, 0.42], [0.98, 0.46], [0.9, 0.5], [0, 0.5]].map(p => new THREE.Vector2(p[0], p[1]));
const base = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), M(0xffffff, {map: woodTex('#3b2216', 'rgba(10,4,0,', 200, [4, 1]), rough: 0.35})); base.castShadow = base.receiveShadow = true; scene.add(base);
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.93, 0.025, 12, 80), M(0xd8b060, {metal: 1, rough: 0.25})); ring.rotation.x = PI / 2; ring.position.y = 0.47; scene.add(ring);
const plT = canvasTex(512, 200, (g, w, h) => {g.fillStyle = REDS; g.fillRect(0, 0, w, h); T(g, '5,00 €', w / 2, h * 0.54, '800 120px "Inter Tight"', '#fff');});
const pl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.2, 0.03), [M(RED), M(RED), M(RED), M(RED), M(0xffffff, {map: plT, rough: 0.4}), M(RED)]); pl.position.set(0, 0.25, 0.985); pl.rotation.x = -0.12; scene.add(pl);

// ------------------------------------------------------------------ Markt in der Kugel (Boden auf y = 0,52)
const C = new THREE.Group(); C.position.y = 0.5; scene.add(C);
const stones = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#2a2f3b'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 26) for (let x = (y / 26 % 2) * 14; x < w; x += 28) {const c = 64 + R() * 30; g.fillStyle = `rgb(${c},${c + 4},${c + 14})`; g.beginPath(); g.roundRect(x + 2, y + 2, 24, 22, 6); g.fill();}
  for (let i = 0; i < 700; i++) {g.fillStyle = `rgba(235,240,250,${0.3 + R() * 0.5})`; g.beginPath(); g.arc(R() * w, R() * h, 2 + R() * 6, 0, 7); g.fill();}});
const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.86, 0.86, 0.04, 96), [M(0xdfe4ee), M(0xffffff, {map: stones, rough: 0.85}), M(0xdfe4ee)]); disc.receiveShadow = true; C.add(disc);
for (let i = 0; i < 30; i++) {const a = i / 30 * PI * 2 + R() * 0.1; const s = new THREE.Mesh(new THREE.SphereGeometry(0.1 + R() * 0.07, 16, 10), M(0xe6ebf4, {rough: 0.95})); s.scale.y = 0.45; s.position.set(Math.cos(a) * 0.8, 0.02, Math.sin(a) * 0.8); s.receiveShadow = true; C.add(s);}
const warm = (x, y, z, i = 0.8, d = 0.6) => {const l = new THREE.PointLight(0xffb060, i, d, 1.6); l.position.set(x, y, z); C.add(l);};
const main = stall(M, {snow: true, bulbs: true, glow: true, wood: 0x7a4c2c, roof: 0x2c4636, bulbI: 2.6, badge: false, vendor: false}); main.scale.setScalar(0.42); main.position.set(0, 0.02, 0.12); C.add(main);
warm(0, 0.5, -0.02, 0.3, 0.5); warm(0, 0.35, 0.5, 0.35, 0.55);
const sideS = {};
const side = (x, z, ry, sign, roof, wood) => {const s = stall(M, {snow: true, bulbs: true, glow: true, sign, roof, wood, signBg: '#3a2a20', badge: false, bulbI: 2.6}); s.position.set(x, 0.02, z); s.rotation.y = ry; s.scale.setScalar(0.34); C.add(s); warm(x, 0.35, z + 0.05, 0.6, 0.5); return s;};
side(-0.5, -0.28, 0.6, 'Gebrannte Mandeln', 0x5a3040, 0x8a6040); sideS.crepes = side(0.5, -0.28, -0.6, 'Crêpes', 0x2e3f5e, 0x86603e);
const big = tree(M, 1.12, 0x234a35, true); big.position.set(0, 0.02, -0.46); C.add(big);
const lb = M(0xffd890, {emi: 0xffc060, emiI: 3});
for (let i = 0; i < 46; i++) {const t = R(), y = 0.2 + t * 0.85, r = (1 - t) * 0.37 + 0.03, a = R() * PI * 2; const b = new THREE.Mesh(new THREE.SphereGeometry(0.009, 8, 6), lb); b.position.set(Math.cos(a) * r, y, -0.46 + Math.sin(a) * r); C.add(b);}
warm(0, 0.55, -0.3, 0.6, 0.6);
const chain = (a, b, sag) => {for (let i = 0; i <= 14; i++) {const t = i / 14, p = a.clone().lerp(b, t); p.y -= Math.sin(t * PI) * sag; const m = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), lb); m.position.copy(p); C.add(m);}};
chain(new THREE.Vector3(-0.42, 0.52, -0.2), new THREE.Vector3(0, 1.0, -0.42), 0.08); chain(new THREE.Vector3(0.42, 0.52, -0.2), new THREE.Vector3(0, 1.0, -0.42), 0.08);
const PEOPLE = [[-0.4, 0.42, 0x8a3a46, 0xe9e1d0, 0.4], [-0.33, 0.58, 0x3c5a7a, 0x2f4a3a, 0.2], [0.38, 0.45, 0x5a6b3a, 0xd9cfb8, -0.5], [0.5, 0.3, 0xc79a3a, 0x3a3a48, -0.4], [-0.62, 0.12, 0x4a4a6a, 0xe9e1d0, 0.8]];
const GUESTS = PEOPLE.map(([x, z, c, h, ry]) => {const p = person(M, 0.42, c, h, 0xf0c8a8, {mug: true}); p.position.set(x, 0.02, z); p.rotation.y = ry; C.add(p); return p;});
const tbl = new THREE.Group(); tbl.position.set(0.3, 0.02, 0.6); tbl.scale.setScalar(0.42); C.add(tbl);
{const tm = M(0x4a3020, {rough: 0.8}); const tt = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 28), tm); tt.position.y = 0.6; const tl = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.6, 12), tm); tl.position.y = 0.3; tbl.add(tt, tl);}

// ------------------------------------------------------------------ neue Teile in der Glühweinbude (Koordinaten der Bude, Maßstab 0,42)
const addTo = (par, geo, mat, x, y, z) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};
// zwei Verkäufer rechts hinter der Theke, damit Topf und Kanister links frei bleiben
const V1 = person(M, 1.0, 0xd9a03a, 0x2f4a3a); V1.position.set(0.14, 0.04, -0.03); main.add(V1);
const V2 = person(M, 1.0, 0x6a3a4a, 0x8a3a46); V2.position.set(0.4, 0.04, 0.0); V2.rotation.y = -0.3; main.add(V2);
// Kanister „Glühwein 10 l“ links neben dem Topf
const kanT = canvasTex(256, 320, (g, w, h) => {g.fillStyle = '#f1ede4'; g.fillRect(0, 0, w, h); g.fillStyle = '#5a1a24'; g.fillRect(0, h * 0.58, w, h * 0.42);
  T(g, 'Glühwein', w / 2, h * 0.2, fit(g, 'Glühwein', w * 0.86, 800, 70), '#3a2a20'); T(g, '10 l', w / 2, h * 0.42, '800 76px "Inter Tight"', '#3a2a20');});
const KAN = new THREE.Group(); KAN.position.set(-0.45, 0.615, -0.2); main.add(KAN);
{const km = M(0xf1ede4, {rough: 0.45}); addTo(KAN, new THREE.BoxGeometry(0.13, 0.17, 0.09), [km, km, km, km, M(0xffffff, {map: kanT, rough: 0.45}), km], 0, 0.085, 0);
  addTo(KAN, new THREE.TorusGeometry(0.03, 0.009, 8, 16, PI), km, 0, 0.17, 0); addTo(KAN, new THREE.CylinderGeometry(0.016, 0.016, 0.02, 12), M(0x2f4a3a, {rough: 0.5}), 0.04, 0.18, 0.02);}
// Glühwein im Topf und eine Schöpfkelle, die am Rand lehnt (bleibt stehen, steckt nur im Wein)
{const wine = addTo(main, new THREE.CircleGeometry(0.1, 40), M(0x4a0f18, {rough: 0.15}), -0.25, 0.787, -0.2); wine.rotation.x = -PI / 2;
  const LAD = new THREE.Group(); LAD.position.set(-0.25 + 0.035, 0.787, -0.2 + 0.02); LAD.rotation.z = -0.2; main.add(LAD); const st = M(0xc8ccd2, {metal: 0.85, rough: 0.3});
  addTo(LAD, new THREE.CylinderGeometry(0.007, 0.007, 0.2, 10), st, 0, 0.06, 0); const hk = addTo(LAD, new THREE.TorusGeometry(0.014, 0.004, 8, 16, PI), st, -0.014, 0.16, 0);}
// Becherstapel, Spülschüssel und Kartenterminal auf der Theke
const STACK = new THREE.Group(); STACK.position.set(-0.53, 0.513, 0.34); STACK.scale.setScalar(1.3); main.add(STACK);
for (let i = 0; i < 4; i++) {const pts2 = [[0, 0], [0.024, 0], [0.028, 0.05], [0.026, 0.05], [0.022, 0.004], [0, 0.004]].map(p => new THREE.Vector2(p[0], p[1])); addTo(STACK, new THREE.LatheGeometry(pts2, 24), M(0xf3efe6, {rough: 0.35}), 0, i * 0.022, 0);}
const BOWL = new THREE.Group(); BOWL.position.set(-0.2, 0.513, 0.34); BOWL.scale.setScalar(1.25); main.add(BOWL);
{const bp = [[0, 0], [0.04, 0], [0.065, 0.045], [0.06, 0.045], [0.036, 0.006], [0, 0.006]].map(p => new THREE.Vector2(p[0], p[1])); addTo(BOWL, new THREE.LatheGeometry(bp, 32), M(0xb8bcc2, {metal: 0.8, rough: 0.3}), 0, 0, 0);
  const wt = addTo(BOWL, new THREE.CircleGeometry(0.058, 32), M(0x9fc4d8, {rough: 0.05, metal: 0.1, transparent: true, opacity: 0.8}), 0, 0.035, 0); wt.rotation.x = -PI / 2;}
const TERM = new THREE.Group(); TERM.position.set(0.1, 0.513, 0.36); TERM.rotation.y = -0.2; TERM.scale.setScalar(1.4); main.add(TERM);
{const dk = M(0x2b2d31, {rough: 0.45}); addTo(TERM, new THREE.BoxGeometry(0.05, 0.012, 0.09), dk, 0, 0.006, 0); const tb = addTo(TERM, new THREE.BoxGeometry(0.046, 0.008, 0.07), dk, 0, 0.02, -0.005); tb.rotation.x = -0.35;
  const scr = addTo(TERM, new THREE.PlaneGeometry(0.034, 0.03), M(0x7fb6ff, {emi: 0x5a90ff, emiI: 0.8}), 0, 0.026, -0.016); scr.rotation.x = -PI / 2 - 0.35;}
// Klapptafeln auf dem Dach: „19 %“ auf der Glühweinbude, „7 %“ auf der Crêpes-Bude (klappen um die waagerechte Achse hoch)
const tafTex = s => canvasTex(400, 240, (g, w, h) => {g.fillStyle = '#26313f'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d8b060'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); T(g, s, w / 2, h * 0.54, fit(g, s, w * 0.78, 800, 170), '#fff');});
function tafel(par, txt) {const wd = M(0x6b4a2e, {rough: 0.8}); addTo(par, new THREE.BoxGeometry(0.44, 0.03, 0.06), wd, 0, 1.655, 0.2);
  const P = new THREE.Group(); P.position.set(0, 1.67, 0.2); par.add(P);
  addTo(P, new THREE.BoxGeometry(0.4, 0.24, 0.02), [wd, wd, wd, wd, M(0xffffff, {map: tafTex(txt), rough: 0.6}), wd], 0, 0.12, 0); P.rotation.x = PI / 2; return P;}
const TAF19 = tafel(main, '19 %'), TAF7 = tafel(sideS.crepes, '7 %');
// leuchtende, gestrichelte Linie um die Grundfläche der Glühweinbude (Standgebühr)
const OUTW = 0.66, OUTD = 0.48;
const outT = canvasTex(1320, 960, (g, w, h) => {g.strokeStyle = '#ffd27a'; g.lineWidth = 16; g.setLineDash([46, 30]); g.lineCap = 'round'; g.beginPath(); g.roundRect(14, 14, w - 28, h - 28, 30); g.stroke();});
const OUTL = new THREE.Mesh(new THREE.PlaneGeometry(OUTW, OUTD), new THREE.MeshBasicMaterial({map: outT, transparent: true, depthWrite: false, opacity: 0, color: 0xffe0a0}));
OUTL.rotation.x = -PI / 2; OUTL.position.set(0, 0.0215, 0.13); C.add(OUTL);

// ------------------------------------------------------------------ Dampf über Topf und Bechern
const steamT = canvasTex(128, 128, (g, w, h) => {const gr = g.createRadialGradient(64, 64, 4, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,0.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const STEAM = [];
const steamAt = (par, x, y, z, s, n = 3) => {for (let k = 0; k < n; k++) {const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: steamT, transparent: true, depthWrite: false, opacity: 0})); par.add(sp); STEAM.push({sp, x, y, z, s, ph: k / n});}};
steamAt(main, -0.25, 0.79, -0.2, 0.09); steamAt(main, 0.3, 0.57, 0.36, 0.05, 2); steamAt(main, -0.38, 0.57, 0.36, 0.05, 2);

// ------------------------------------------------------------------ Schnee, Goldflitter und Schneefall draußen (fallen langsam, starten oben neu, nie durch Glas, Dächer oder Figuren)
const flakeT = canvasTex(64, 64, (g, w, h) => {const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.45, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const BLOCK = [[0, 0.12, 0.37], [-0.5, -0.28, 0.3], [0.5, -0.28, 0.3], [0, -0.46, 0.4], [0.3, 0.6, 0.12], ...PEOPLE.map(p => [p[0], p[1], 0.08])];   // Kreise (x, z, Radius) ohne Schneefall
const free = (x, z) => BLOCK.every(([bx, bz, r]) => (x - bx) ** 2 + (z - bz) ** 2 > r * r);
function flakes(n, make, size, color = 0xffffff, opacity = 1) {
  const F = []; let guard = 0; while (F.length < n && guard++ < n * 50) {const f = make(); if (f) F.push(f);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(F.length * 3), 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({map: flakeT, size, transparent: true, depthWrite: false, color, opacity})); p.frustumCulled = false; scene.add(p);
  return {p, F, size};}
const inside = (sp, swayA) => () => {const r = Math.sqrt(R()) * 0.82, a = R() * PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r; if (!free(x, z)) return null;
  const top = 1.04 + Math.sqrt(0.86 * 0.86 - r * r) - 0.03, bot = 0.53; if (top - bot < 0.12) return null; return {x, z, top, bot, sp: sp[0] + R() * (sp[1] - sp[0]), ph: R(), sw: R() * 6, swA: swayA};};
const SNOW_IN = flakes(1300, inside([0.05, 0.11], 0.012), 0.04);
const GLIT = flakes(260, inside([0.025, 0.05], 0.015), 0.022, 0xffd27a);
const SNOW_OUT = flakes(1700, () => {const x = -4 + R() * 8, z = -5 + R() * 5.9; if (Math.hypot(x, z) < 1.25) return null; return {x, z, top: 4.5, bot: 0, sp: 0.22 + R() * 0.15, ph: R(), sw: R() * 6, swA: 0.05};}, 0.065, 0xffffff, 0.9);
const SNOW_NEAR = flakes(70, () => {const x = (R() < 0.5 ? -1 : 1) * (0.8 + R() * 1.0), z = 3.5 + R() * 4; return {x, z, top: 3.6, bot: 0.3, sp: 0.25 + R() * 0.1, ph: R(), sw: R() * 6, swA: 0.06};}, 0.16, 0xffffff, 0.55);
function snowAt(S, v, k) {const a = S.p.geometry.attributes.position;
  S.F.forEach((f, i) => {const span = f.top - f.bot, y = f.top - ((f.ph * span + f.sp * v) % span + span) % span; a.setXYZ(i, f.x + Math.sin(v * 0.7 + f.sw) * f.swA, y, f.z + Math.cos(v * 0.6 + f.sw) * f.swA * 0.6);});
  a.needsUpdate = true; S.p.material.size = S.size * k;}
// warmer Lichtschein hinter der Kugel
const halo = new THREE.Sprite(new THREE.SpriteMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, map: canvasTex(512, 512, (g, w, h) => {const gr = g.createRadialGradient(256, 256, 60, 256, 256, 256); gr.addColorStop(0, 'rgba(255,170,80,0.26)'); gr.addColorStop(0.45, 'rgba(255,140,60,0.22)'); gr.addColorStop(1, 'rgba(255,120,40,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);})}));
halo.scale.set(4.2, 4.2, 1); halo.position.set(0, 1.25, -1.4); scene.add(halo);
// Glas
const glass = new THREE.MeshPhysicalMaterial({color: 0xffffff, transmission: 1, roughness: 0.03, thickness: 0.15, ior: 1.2, specularIntensity: 1, envMapIntensity: 5, transparent: true, depthWrite: false});
const globe = new THREE.Mesh(new THREE.SphereGeometry(1.0, 96, 64, 0, PI * 2, 0, PI * 0.86), glass); globe.position.y = 1.04; scene.add(globe);

// ------------------------------------------------------------------ Kamera (immer außerhalb des Glases): [Zeit, Kamera x, y, z, Blickpunkt x, y, z, Brennweite als fov]
const cam = new THREE.PerspectiveCamera(22, W / H, 0.05, 80);
const KEYS = [
  [0.0, 0, 3.6, 10.2, 0, 0.72, 0, 22], [0.5, 0, 3.6, 10.2, 0, 0.72, 0, 22],
  [3.3, 0.0, 1.0, 2.45, 0, 0.9, 0.2, 22], [7.5, 0.1, 0.99, 2.35, 0, 0.9, 0.2, 22],              // Haken: Glühweinbude mit dampfendem Becher
  [9.2, 1.1, 1.6, 4.3, 0.25, 1.06, -0.05, 28], [15.7, 1.2, 1.55, 4.15, 0.25, 1.06, -0.05, 28],     // Steuer: Glühwein- und Crêpes-Bude mit den Klapptafeln
  [17.3, -0.24, 0.86, 1.95, -0.15, 0.79, 0.0, 14], [23.0, -0.12, 0.86, 1.9, -0.15, 0.79, 0.0, 14],   // Wein: Topf und Kanister, unter der Lichterkette durch
  [24.8, 0.75, 3.4, 3.3, -0.02, 0.83, -0.13, 31], [35.3, 0.6, 3.3, 3.1, -0.02, 0.83, -0.13, 31],          // Platz: Markt von schräg oben, Linie um die Bude
  [36.9, 0.12, 1.0, 2.3, 0.0, 0.86, 0.1, 28], [41.3, 0.06, 1.0, 2.25, 0.0, 0.86, 0.1, 28],         // Personal: zwei Verkäufer
  [42.5, 0.0, 0.95, 2.15, 0.0, 0.86, 0.15, 31], [46.2, 0.08, 0.95, 2.12, 0.05, 0.86, 0.15, 31],  // Nebenkosten: Becherstapel, Spülschüssel, Kartenterminal
  [47.4, 0.08, 0.95, 2.12, 0.05, 0.86, 0.15, 31], [50.9, 0, 3.6, 10.2, 0, 0.72, 0, 22], [END_V + 0.2, 0, 3.4, 9.6, 0, 0.72, 0, 22]];   // zurück in die Totale
const LOOK = new THREE.Vector3();
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const a = KEYS[i], b = KEYS[i + 1], u = eio(seg(v, a[0], b[0]));
  cam.position.set(lerp(a[1], b[1], u), lerp(a[2], b[2], u), lerp(a[3], b[3], u)); LOOK.set(lerp(a[4], b[4], u), lerp(a[5], b[5], u), lerp(a[6], b[6], u)); cam.lookAt(LOOK);
  cam.fov = lerp(a[7], b[7], u); cam.updateProjectionMatrix();}

// ------------------------------------------------------------------ Texte im Bild
const wordsN = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBG = [['In deinem Glühwein für 5 Euro', 6], ['stecken oft nur 50 Cent Wein.', 6], ['Wo landet der Rest?', 4], ['Rechnen wir einen Becher durch.', 5],
  ['80 Cent gehen direkt an den Staat,', 7], ['denn auf Getränke fallen', 4], ['19 Prozent Mehrwertsteuer an.', 4], ['Auf die Crêpes nebenan übrigens nur 7.', 7],
  ['Der Glühwein selbst wird oft', 5], ['im großen Kanister eingekauft.', 4], ['Mit Gewürzen kostet er den Stand', 6], ['pro Becher nur etwa 50 Cent.', 6],
  ['Teurer ist der Platz.', 4], ['Auf größeren Märkten verlangen Städte', 5], ['für eine Bude schnell ein paar tausend,', 7], ['teils über 10.000 Euro pro Saison.', 6],
  ['Mit Strom und Wasser ist das', 6], ['in unserer Rechnung rund 1 Euro pro Becher.', 8], ['Etwa genauso viel kostet das Personal,', 6], ['denn seit Januar gilt ein Mindestlohn', 6],
  ['von 13,90 Euro.', 4], ['Becher, Spülen, Bude und Versicherung', 5], ['kommen noch mit etwa 60 Cent dazu.', 7], ['Am Ende bleibt ungefähr 1 Euro pro Becher,', 8],
  ['und das nur, wenn genug los ist.', 7], ['Ist dir ein Glühwein 5 Euro wert?', 7]];
const SUBS = []; {let i = 0; SUBG.forEach(([s, n]) => {SUBS.push([wordsN[i].start - 0.05, wordsN[i + n - 1].end + 0.25, s]); i += n;}); if (i !== wordsN.length) console.log('LOG Wortzahl passt nicht', i, wordsN.length); for (let k = 0; k < SUBS.length - 1; k++) SUBS[k][1] = Math.min(SUBS[k][1], SUBS[k + 1][0]);}
const TITLES = [[-1, 2.75, 'Wo landen deine 5 €<br>für den Glühwein?'], [51.3, OUT0, 'Ist dir ein Glühwein<br>5 € wert?']];
const NUMS = [[2.8, 5.95, '50 Cent', 'Wein stecken oft in einem Glühwein für 5 €'], [6.0, 7.78, '5,00 €', 'kostet der Becher (0,2 l) in unserer Rechnung'],
  [7.8, 15.95, '0,80 €', 'Mehrwertsteuer: 19 % auf Getränke, 7 % auf Essen'], [19.2, 23.15, '0,50 €', 'Glühwein, Gewürze und Zucker pro Becher'],
  [24.85, 31.65, '10.000 €', 'und mehr kann eine Bude pro Saison auf großen Märkten kosten'], [31.68, 35.72, '1,00 €', 'Standgebühr, Strom und Wasser pro Becher'],
  [35.74, 41.55, '1,10 €', 'Personal pro Becher, Mindestlohn seit Januar: 13,90 €'], [41.57, 46.15, '0,60 €', 'Becher, Spülen, Bude, Versicherung, Kartengebühren'],
  [46.3, 51.25, '≈ 1 €', 'bleibt dem Betreiber pro Becher, vor Einkommensteuer', true]];
const SRC = 'Quellen: IHK (Mehrwertsteuer), Bundesregierung (Mindestlohn), hessenschau (Standgebühren), Coupons.de (Preise 2026), für-gründer.de (Wareneinsatz) · Beispielrechnung · Modell vereinfacht';
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
let lastNum = '', lastTitle = '', lastSub = '';
$('src').textContent = SRC;
function overlays(v) {const ti = TITLES.find(q => v >= q[0] && v < q[1]); const tt = ti ? ti[2] : ''; if (tt !== lastTitle) {$('title').innerHTML = tt; lastTitle = tt;}
  $('title').style.opacity = ti ? (ti[0] < 0 ? 1 - seg(v, ti[1] - 0.22, ti[1]) : fadeIn(v, ti[0], ti[1])) : 0; $('title').style.transform = ti && ti[0] >= 0 ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = `<span style="color:${n[4] ? REDS : '#fff'}">${n[2]}</span><small>${n[3]}</small>`; if (html !== lastNum) {$('num').innerHTML = html; lastNum = html;} $('num').style.opacity = fadeIn(v, n[0], n[1]); $('num').style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else $('num').style.opacity = 0;
  const s = SUBS.find(q => v >= q[0] && v < q[1]); const st = s ? s[2] : ''; if (st !== lastSub) {$('sub').textContent = st; lastSub = st;}
  $('sub').style.opacity = s ? Math.min(1, (v - s[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0;
  $('src').style.opacity = 1 - seg(v, OUT0 - 0.1, OUT0 + 0.25); $('logo').style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);}

// ------------------------------------------------------------------ Kostenbalken (5 €): anfangs ganz rot, bei jedem Posten bricht ein Stück ab und wird farbig, Rot bleibt nur für den Rest
const hud = $('hud').getContext('2d');
const BX = 78, BW = 924, BY = 582, BH = 34;
const PARTS = [['Steuer', 0.8, '#8b93a6', 8.3], ['Wein', 0.5, '#d9a03a', 21.95], ['Platz', 1.0, '#6f8ea0', 34.2], ['Personal', 1.1, '#9a86b8', 37.25], ['Rest', 0.6, '#cfc6b4', 44.85]];
const PROFIT = 1.0, BAR_ON = 6.0, PROFIT_T = 47.6;
const hexA = (hx, a) => {const n = parseInt(hx.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;};
const mix = (c1, c2, u) => {const a = parseInt(c1.slice(1), 16), b = parseInt(c2.slice(1), 16); const ch = s => Math.round(lerp((a >> s) & 255, (b >> s) & 255, u)); return `rgb(${ch(16)},${ch(8)},${ch(0)})`;};
const eur = x => x.toFixed(2).replace('.', ',') + ' €';
function bar(v) {hud.clearRect(0, 0, W, H); const show = seg(v, BAR_ON, BAR_ON + 0.4) * (1 - seg(v, 51.05, 51.35)); if (show <= 0) return;
  hud.save(); hud.globalAlpha = show; hud.shadowColor = 'rgba(0,0,0,0.6)'; hud.shadowBlur = 12;
  T(hud, 'Dein Becher: 5,00 €', BX, BY - 18, '600 28px Poppins', '#fff', 'left', 'alphabetic');
  hud.shadowBlur = 0; let x = BX;
  const segs = [...PARTS, ['bleibt', PROFIT, REDS, 1e9]];
  segs.forEach(([name, val, col, t0], k) => {const w = val / 5 * BW, u = sm(seg(v, t0, t0 + 0.4)), dip = Math.sin(PI * seg(v, t0, t0 + 0.4)) * 8;
    const isP = k === segs.length - 1, pulse = isP ? Math.sin(PI * seg(v, PROFIT_T, PROFIT_T + 0.6)) * 0.25 : 0;
    hud.fillStyle = isP ? REDS : mix(REDS, col, u); hud.beginPath(); hud.roundRect(x + 2, BY + dip - pulse * 8, w - 4, BH + pulse * 16, 8); hud.fill();
    const la = isP ? seg(v, PROFIT_T - 0.2, PROFIT_T + 0.3) : u;
    if (la > 0) {hud.globalAlpha = show * la; hud.shadowColor = 'rgba(0,0,0,0.95)'; hud.shadowBlur = 14;
      T(hud, isP ? '≈ 1 €' : eur(val), x + w / 2, BY + BH + 34, '800 28px "Inter Tight"', '#fff', 'center', 'alphabetic');
      T(hud, name, x + w / 2, BY + BH + 62, '500 22px Poppins', 'rgba(255,255,255,0.85)', 'center', 'alphabetic'); hud.shadowBlur = 0; hud.globalAlpha = show;}
    x += w;});
  hud.restore();}

// ------------------------------------------------------------------ Outro: Bild wird dunkler, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endG = $('end').getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010; endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LWID = endG.measureText('function').width, DW = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LWID + DW) / 2, DOTX = LX + LWID + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#1a1a2a'); bg.addColorStop(0.55, '#10111c'); bg.addColorStop(1, '#05060a');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = REDS; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = REDS; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ das Bild zur Stimm-Zeit v
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.55, 0.5, 0.85);
const comp = new EffectComposer(renderer); comp.setSize(W, H); comp.addPass(new RenderPass(scene, cam)); comp.addPass(bloom); comp.addPass(new OutputPass());
const EMI = []; scene.traverse(o => {if (o.isMesh && !Array.isArray(o.material) && o.material.emissiveIntensity > 0 && o.material.emissive && o.material.emissive.getHex() && !EMI.some(e => e[0] === o.material)) EMI.push([o.material, o.material.emissiveIntensity]);});
if (Q.has('noglass')) globe.visible = false;
const FOCUS = [[2.6, 7.6], [16.6, 23.1], [36.3, 47.4]];   // Nahaufnahmen mit Fokuslicht
const tmpV = new THREE.Vector3();
function setT(v) {camAt(v);
  // Punktgröße so, dass Flocken in Totale und Nahaufnahme gleich groß wirken
  const visH = 2 * cam.position.distanceTo(LOOK) * Math.tan(cam.fov * PI / 360), k = visH / 3.9;
  const zf = clamp((visH - 0.6) / 2.6); bloom.strength = lerp(0.2, 0.55, zf); EMI.forEach(([m, b]) => {m.emissiveIntensity = b * lerp(0.4, 1, zf);});
  snowAt(SNOW_IN, v, k); snowAt(GLIT, v, k); snowAt(SNOW_OUT, v, k); snowAt(SNOW_NEAR, v, 1); SNOW_NEAR.p.material.opacity = 0.55 * sm(seg(cam.position.z, 7.5, 9.5)); SNOW_NEAR.p.visible = SNOW_NEAR.p.material.opacity > 0.001;
  for (const S of STEAM) {const u = ((v * 0.35 + S.ph) % 1 + 1) % 1; S.sp.position.set(S.x + Math.sin(u * 5 + S.ph * 9) * 0.01, S.y + u * S.s * 1.6, S.z); S.sp.scale.set(S.s * (0.4 + 0.6 * u), S.s * (0.9 + 1.2 * u), 1); S.sp.material.opacity = Math.sin(PI * u) * 0.22;}
  TAF19.rotation.x = PI / 2 * (1 - eo(seg(v, 11.0, 11.55))); TAF7.rotation.x = PI / 2 * (1 - eo(seg(v, 14.9, 15.45)));
  {const d = sm(seg(v, 23.3, 24.6)) * (1 - sm(seg(v, 35.4, 36.2))); OUTL.material.opacity = d * (0.75 + 0.25 * Math.sin(v * 3)); OUTL.visible = d > 0.001; OUTL.material.map.offset.x = 0;}
  {const f = FOCUS.reduce((m, [a, b]) => Math.max(m, Math.min(sm(seg(v, a, a + 0.6)), 1 - sm(seg(v, b - 0.4, b)))), 0); focus.intensity = 0.15 * f; tmpV.copy(cam.position).sub(LOOK).normalize().multiplyScalar(0.25); focus.position.copy(LOOK).add(tmpV);}
  GUESTS.forEach((p, i) => {p.rotation.z = Math.sin(v * 0.9 + i * 1.7) * 0.015;});
  V1.rotation.y = Math.sin(v * 0.8) * 0.12; V2.rotation.y = -0.3 + Math.sin(v * 0.7 + 1) * 0.1;
  overlays(v); bar(v); outro(v);}
window.setT = setT;
// Prüfung: Abstand der Kamera zur Kugelmitte (muss überall > 1,1 sein, sonst wäre sie im Glas) und Abstände der neuen Teile auf der Theke
window.CHECK = () => {let minD = 99, at = 0; for (let v = 0; v <= END_V; v += 0.05) {camAt(v); const d = cam.position.distanceTo(new THREE.Vector3(0, 1.04, 0)); if (d < minD) {minD = d; at = v;}}
  const objs = [KAN, STACK, BOWL, TERM, V1, V2, ...main.children.filter(o => o.type === 'Group' && o !== KAN && o !== STACK && o !== BOWL && o !== TERM && o !== V1 && o !== V2)];
  main.updateMatrixWorld(true); const bx = objs.map(o => new THREE.Box3().setFromObject(o)), out = [];
  for (let i = 0; i < bx.length; i++) for (let j = i + 1; j < bx.length; j++) if (bx[i].intersectsBox(bx[j])) out.push([i, j]);
  return {camMin: +minD.toFixed(3), at: +at.toFixed(2), overlaps: out, n: objs.length};};
// Prüfung: Bildhöhe (px) der roten Plakette über die Zeit, damit sie nur kurz durch die Untertitelzeile fährt
window.PLAQ = () => {const out = [], p = new THREE.Vector3(); for (let v = 0; v <= END_V; v += 0.05) {camAt(v); cam.updateMatrixWorld(); p.set(0, 0.25, 0.99).project(cam); out.push([+v.toFixed(2), Math.round((1 - p.y) / 2 * H)]);} return out;};
window.TOTAL = Math.round((END_V + VO) * 30);
const FPSQ = +(Q.get('fps') || 30);
window.renderFrame = f => {setT(f / FPSQ - VO); comp.render();};
const q0 = Q.get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * FPSQ));
window.ready = true;
