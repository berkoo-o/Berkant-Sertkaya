// Stiltest 8 (Autobahn, 12.12.2026): Leuchtende Acrylkarte im dunklen Raum. Deutschland als dunkle Rauchglasplatte auf einem schwarzen Tisch,
// eingravierte Autobahnen leuchten kühlweiß (zweistellige blasser), die A7 glüht rot, Städte als warme Lichtpunkte, Verkehr als kurze Lichtspuren,
// kleine Acrylschilder mit leuchtenden Nummern. Echtes Glühen über Bloom.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, ll, loadGermany, ROUTES, RIVERS, CITIES, smoothLine, shieldDraw, fitCam} from './common.js';
import {ROUTES2, RIVERS2, MORE_CITIES, ribbonY, routePoint} from './map.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({tone: THREE.NeutralToneMapping, exposure: 0.9, sky: 0x8fa8d8, ground: 0x050608, hemi: 0.12, key: 0.6, keyCol: 0x9fb8ff, shadowR: 6, env: 0.25});
key.position.set(-3, 6, -4);
scene.background = new THREE.Color(0x07080d); document.body.style.background = '#07080d';
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const redG = i => {const m = new THREE.MeshStandardMaterial({color: 0x000000, emissive: 0xff1424, emissiveIntensity: i, roughness: 1}); m.toneMapped = false; return m;};
const glow = (c, i) => new THREE.MeshStandardMaterial({color: 0x000000, emissive: c, emissiveIntensity: i, roughness: 1});
const add = (geo, m, x = 0, y = 0, z = 0, par = scene) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};

// ---------- schwarzer, glänzender Tisch mit Lichtschein unter der Platte ----------
add(new THREE.PlaneGeometry(14, 14).rotateX(-PI / 2), mat(0x0b0c10, 0.32, 0.55), 0, 0, 0);
const geo = await loadGermany(), OUT = geo.outline, D = 0.07, TOP = D + 0.012;
{const c = document.createElement('canvas'); c.width = 1024; c.height = 1280; const g = c.getContext('2d'), X0 = -2.6, Z0 = -3.2, S = 1024 / 5.2;
  g.filter = 'blur(38px)'; g.beginPath(); OUT.forEach(([x, z], i) => {const a = (x - X0) * S, b = (z - Z0) * S; i ? g.lineTo(a, b) : g.moveTo(a, b);}); g.closePath(); g.lineWidth = 40; g.strokeStyle = 'rgba(90,150,255,.85)'; g.stroke();
  g.filter = 'blur(70px)'; g.fillStyle = 'rgba(60,110,220,.35)'; g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const p = add(new THREE.PlaneGeometry(5.2, 6.5).rotateX(-PI / 2), new THREE.MeshBasicMaterial({map: t, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.55}), -2.6 + 2.6, 0.002, -3.2 + 3.25); p.castShadow = p.receiveShadow = false;}
// ---------- Rauchglas-Platte mit leuchtender Kante ----------
{const sh = new THREE.Shape(OUT.map(([x, z]) => new THREE.Vector2(x, -z))), g = new THREE.ExtrudeGeometry(sh, {depth: D, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.006, bevelSegments: 2}); g.rotateX(-PI / 2);
  add(g, [mat(0x121a2a, 0.12, 0.3, {transparent: true, opacity: 0.93}), mat(0x8fbfff, 0.2, 0, {emissive: 0x4f88df, emissiveIntensity: 0.22})], 0, 0.006, 0);
  const edge = OUT.map(([x, z]) => [x, z]); edge.push(OUT[0]);
  add(ribbonY(edge, 0.006, () => TOP + 0.0005), glow(0x9fcbff, 0.9));}
// ---------- eingravierte Linien ----------
const eng = (lonlat, w, m, n = 300, lift = 0.001) => add(ribbonY(smoothLine(lonlat, 1, n), w, () => TOP + lift), m);
for (const r of [...Object.values(RIVERS), ...Object.values(RIVERS2)]) eng(r, 0.006, glow(0x2c6fc0, 0.45), 200);
for (const r of Object.values(ROUTES2)) eng(r, 0.008, glow(0x6fa6f0, 0.42), 200, 0.0015);
for (const [n, r] of Object.entries(ROUTES)) n !== '7' && eng(r, 0.014, glow(0xcfe4ff, 0.85), 300, 0.002);
eng(ROUTES[7], 0.024, redG(1.5), 500, 0.003);
// ---------- Städte als warme Lichtpunkte ----------
const BIG = {Berlin: 0.05, Hamburg: 0.042, München: 0.042, Köln: 0.036, Frankfurt: 0.036};
for (const [n, [lo, la]] of Object.entries({...CITIES, ...MORE_CITIES})) {if (n === 'Flensburg' || n === 'Füssen') continue; const [x, z] = ll(lo, la), r = BIG[n] ?? (CITIES[n] ? 0.024 : 0.014);
  add(new THREE.CircleGeometry(r, 24).rotateX(-PI / 2), glow(0xffd9a0, 1.2), x, TOP + 0.004, z); add(new THREE.RingGeometry(r * 1.6, r * 1.9, 32).rotateX(-PI / 2), glow(0xffd9a0, 0.4), x, TOP + 0.004, z);}
for (const [lo, la] of [[9.33, 54.8], [10.7, 47.57]]) {const [x, z] = ll(lo, la); add(new THREE.CircleGeometry(0.04, 24).rotateX(-PI / 2), redG(1.8), x, TOP + 0.005, z); add(new THREE.RingGeometry(0.06, 0.07, 32).rotateX(-PI / 2), redG(1.2), x, TOP + 0.005, z);}
// ---------- Verkehr: kurze Lichtspuren (vorne weiß, hinten rot) ----------
{const head = glow(0xffffff, 1.6), tail = glow(0xff5a3a, 0.9);
  for (const [n, r] of Object.entries({...ROUTES, ...Object.fromEntries(Object.entries(ROUTES2).filter((_, i) => i % 2 === 0))})) {const p = smoothLine(r, 1, 300);
    for (let k = 0; k < (n.length === 1 ? 7 : 2); k++) {const i = 4 + Math.floor(R() * (p.length - 12)), dir = R() < 0.5 ? 1 : -1, seg = p.slice(Math.min(i, i + dir * 6), Math.max(i, i + dir * 6) + 1);
      if (seg.length < 3) continue; add(ribbonY(seg, 0.006, () => TOP + 0.004), dir > 0 ? tail : head);}}}
// ---------- kleine Acrylschilder mit leuchtenden Nummern ----------
function tag(n, x, z, s) {const G = new THREE.Group(); G.position.set(x, TOP, z); G.rotation.y = -0.2; scene.add(G); const red = n === '7';
  add(new THREE.BoxGeometry(0.12 * s * (String(n).length > 1 ? 1.25 : 1) + 0.02, 0.09 * s, 0.008), mat(0x9fb8d8, 0.1, 0, {transparent: true, opacity: 0.25}), 0, 0.045 * s, 0, G);
  const t = canvasTex(320, 180, shieldDraw(n, '#1f5bb4', red));
  add(new THREE.PlaneGeometry(0.1 * s * (String(n).length > 1 ? 1.25 : 1), 0.056 * s), new THREE.MeshStandardMaterial({map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: red ? 0.75 : 0.55, transparent: true, roughness: 0.4}), 0, 0.048 * s, 0.0045, G);}
const SH1 = {1: [8.4, 52.7], 2: [11.0, 52.2], 3: [12.7, 48.8], 4: [12.2, 50.88], 5: [8.1, 48.5], 6: [10.6, 49.3], 7: [9.72, 51.45], 8: [11.2, 48.25], 9: [11.9, 50.6]};
const nearest = (r, lo, la) => {const [x, z] = ll(lo, la); let b = null, d = 1e9; for (const p of smoothLine(r, 1, 200)) {const e = Math.hypot(p[0] - x, p[1] - z); if (e < d) {d = e; b = p;}} return b;};
for (const [n, [lo, la]] of Object.entries(SH1)) {const p = nearest(ROUTES[n], lo, la); tag(n, p[0], p[1] - 0.05, n === '7' ? 2.3 : 1.6);}

// ---------- Kamera und Glühen ----------
cam.fov = 26; cam.updateProjectionMatrix();
const pts = OUT.filter((_, i) => i % 5 === 0).map(([x, z]) => V3(x, TOP, z));
fitCam(cam, pts, -12, 40, {x0: 70, x1: 1010, y0: 500, y1: 1420});
await overlay('dark', '7,8,13');
const comp = new EffectComposer(renderer); comp.setPixelRatio(1); comp.setSize(1080, 1920); comp.addPass(new RenderPass(scene, cam));
comp.addPass(new UnrealBloomPass(new THREE.Vector2(1080, 1920), 0.6, 0.35, 0.62)); comp.addPass(new OutputPass());
comp.render(); window.ready = true;
