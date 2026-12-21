// „Was wäre, wenn die AfD regiert?“ – Einstieg A „Sitz-Mosaik“ als Szenenmodul für das ganze Video (afdregierung/src/video.js).
// Inhalt wie der freigegebene Test hookA.js (20.12.2026): 630 Sitze, 200 davon blau, schreiben „AfD“, biegen sich zum Halbrund,
// das Blau fließt in den Block rechts. Hier ohne eigene Einblendungen (die legt der Rahmen darüber) und mit einer Kamera, die über
// 7,5 s hinaus weiterfährt: Bei 7,35–7,85 s blendet der Rahmen in das helle Modellland über, dessen Kamera dort dieselbe Einstellung zeigt.
// create({renderer, W, H}) → {render(t)}, t = Sprechzeit in Sekunden; der Zustand hängt nur von t ab.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {WT, AFD} from './hookov.js';

// Kamera der Einstellung (für den Bildabgleich mit dem Modellland): siehe KEYS unten
export const MATCH = {R0: 0.417, ROWS: 14, outer: 0.417 + 13 * 0.068};

export async function create({renderer, W = 1080, H = 1920}) {
const PI = Math.PI;

await Promise.all(['800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Renderer ----------
const setRenderer = () => {renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = true; renderer.autoClear = true;};
setRenderer();
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(34, W / H, 0.05, 200);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const rbox = (w, h, d, r = 0.004) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3);
const NODEPTH = [];

// ---------- Sitzordnung: 14 Reihen, zusammen genau 630 Sitze ----------
// Flach: Reihe j liegt bei z = -j·DR, die Sitze im festen Abstand DX (ungerade Anzahl, damit die Spalten aller Reihen fluchten).
// Gebogen: Reihe j wird ein Halbkreis mit Radius r_j = R0 + j·DR um den Mittelpunkt (0, 0, R0) – dort steht das Rednerpult.
const ROWS = 14, DX = 0.06, DR = 0.068, R0 = 0.417;
const NJ = []; for (let j = 0; j < ROWS; j++) {let n = Math.round(PI * (R0 + j * DR) / DX); if (n % 2 === 0) n += (PI * (R0 + j * DR) / DX > n ? 1 : -1); NJ.push(n);}
{let tot = NJ.reduce((a, b) => a + b, 0), j = ROWS - 1; while (tot !== 630) {const d = tot > 630 ? -2 : 2; NJ[j] += d; tot += d; j = j > 4 ? j - 1 : ROWS - 1;}}
const SEATS = [];
for (let j = 0; j < ROWS; j++) for (let i = 0; i < NJ[j]; i++) {
  const x = (i - (NJ[j] - 1) / 2) * DX, th1 = PI * x / (NJ[j] * DX);   // Winkel im Halbrund: -90° (links) bis +90° (rechts)
  SEATS.push({j, i, x, z: -j * DR, r: R0 + j * DR, th1});}
const N = SEATS.length;   // 630

// „AfD“ als Mosaik: Schrift auf eine Leinwand zeichnen und je Sitz die Deckung messen; die 200 Sitze mit der größten Deckung sind blau.
{const S = 220, cw = Math.round(2.2 * S), ch = Math.round(1.1 * S), c = document.createElement('canvas'); c.width = cw; c.height = ch; const g = c.getContext('2d');
  const CAP = 11.2 * DR, BASE = -1.55 * DR;   // Versalhöhe in Metern, Grundlinie (z) knapp hinter der zweiten Reihe
  g.fillStyle = '#000'; g.fillRect(0, 0, cw, ch); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  const px = CAP * S / 0.727; g.font = `800 ${px}px "Inter Tight"`; if (g.letterSpacing !== undefined) g.letterSpacing = `${0.02 * px}px`;
  const bx = cw / 2, by = ch * 0.93; g.fillText('AfD', bx, by);
  const img = g.getImageData(0, 0, cw, ch).data, cov = s => {   // Deckung im Feld DX × DR um den Sitz
    const u0 = bx + s.x * S, v0 = by - (BASE - s.z) * S; let a = 0, n = 0;
    for (let du = -0.42; du <= 0.42; du += 0.12) for (let dv = -0.42; dv <= 0.42; dv += 0.12) {const u = Math.round(u0 + du * DX * S), v = Math.round(v0 + dv * DR * S);
      if (u >= 0 && v >= 0 && u < cw && v < ch) a += img[(v * cw + u) * 4]; n++;}
    return a / n / 255;};
  SEATS.forEach(s => s.cov = cov(s));
  const order = SEATS.map((s, k) => k).sort((a, b) => SEATS[b].cov - SEATS[a].cov);
  order.forEach((k, r) => SEATS[k].L = r < 200);
  window.MOSAIC = {natural: SEATS.filter(s => s.cov > 0.5).length, min200: SEATS[order[199]].cov};}
// Block der AfD im Halbrund: die 200 Sitze ganz rechts (größter Winkel), also ein Keil über alle Reihen
{const order = SEATS.map((s, k) => k).sort((a, b) => SEATS[b].th1 - SEATS[a].th1 || SEATS[a].j - SEATS[b].j); order.forEach((k, r) => SEATS[k].B = r < 200);
  // Farbwelle: Jeder Buchstaben-Sitz, der grau wird, gibt sein Blau an einen Block-Sitz ab (Paare), damit immer 200 Sitze blau sind.
  // Links in den Buchstaben beginnt es, rechts außen im Block kommt es an: Das Blau fließt sichtbar nach rechts.
  const out = SEATS.filter(s => s.L && !s.B).sort((a, b) => a.th1 - b.th1 || a.j - b.j), inn = SEATS.filter(s => s.B && !s.L).sort((a, b) => b.th1 - a.th1 || a.j - b.j);
  out.forEach((s, r) => s.ft = r / Math.max(1, out.length - 1)); inn.forEach((s, r) => s.ft = r / Math.max(1, inn.length - 1));
  window.FLOWN = [out.length, inn.length];}

// Lage eines Sitzes bei Biegung k (0 = flach, 1 = Halbrund). Biegen wie ein Blatt: Reihe j mit Krümmung k/r_j um den Punkt (0, z_j + r_j/k).
// Bei k = 1 haben alle Reihen denselben Mittelpunkt (0, R0). Die kleine Korrektur (1-k)·(x - r_j·θ1) hält das flache Raster exakt.
function seatAt(s, k, out) {
  if (k < 1e-5) {out.x = s.x; out.z = s.z; out.a = 0; return out;}
  const rho = s.r / k, a = k * s.th1;
  out.x = rho * Math.sin(a) + (1 - k) * (s.x - s.r * s.th1);
  out.z = s.z + 2 * rho * Math.sin(a / 2) ** 2; out.a = -a; return out;}

// ---------- Hintergrund: Blaue Stunde ----------
scene.background = tex(16, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h);
  [[0, '#05070f'], [0.35, '#0a1028'], [0.62, '#16204a'], [0.8, '#263266'], [1, '#121a3a']].forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
scene.fog = new THREE.Fog('#0b1126', 7, 16);

// Boden: dunkler, leicht glänzender Saalboden mit hellerem Feld unter dem Sitz-Mosaik
{const ft = tex(1024, 1024, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, '#2a3146'); gr.addColorStop(0.45, '#1b2132'); gr.addColorStop(1, '#0d111c'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const fl = new THREE.Mesh(new THREE.CircleGeometry(4.2, 128), std('#ffffff', {map: ft, roughness: 0.42, metalness: 0.15})); fl.rotation.x = -PI / 2; fl.position.set(0, 0, -0.25); fl.receiveShadow = true; scene.add(fl);
  const fo = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), std('#0b0f19', {roughness: 0.9, depthWrite: false})); fo.rotation.x = -PI / 2; fo.position.y = -0.06; fo.renderOrder = -10; scene.add(fo);}

// ---------- Sitze ----------
// Ein Stuhl: Sitzpolster, Lehne, Fuß – zusammengeführt, Ursprung am Fuß, Sitzfläche zeigt nach +z (zum Rednerpult)
const chairGeo = (() => {const seat = rbox(0.046, 0.012, 0.04, 0.005); seat.translate(0, 0.026, 0.0);
  const back = rbox(0.046, 0.042, 0.01, 0.004); back.rotateX(-0.12); back.translate(0, 0.05, -0.019);
  const stem = new THREE.CylinderGeometry(0.0045, 0.006, 0.02, 10); stem.translate(0, 0.01, 0.0);
  const foot = new THREE.CylinderGeometry(0.014, 0.016, 0.003, 18); foot.translate(0, 0.0015, 0);
  return mergeGeometries([seat.toNonIndexed(), back.toNonIndexed(), stem.toNonIndexed(), foot.toNonIndexed()]);})();
const glowAttr = new THREE.InstancedBufferAttribute(new Float32Array(N), 1); chairGeo.setAttribute('aGlow', glowAttr);
const chairMat = std('#ffffff', {roughness: 0.5});
chairMat.onBeforeCompile = sh => {
  sh.vertexShader = 'attribute float aGlow;\nvarying float vGlow;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = aGlow;');
  sh.fragmentShader = 'varying float vGlow;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n#ifdef USE_COLOR\ntotalEmissiveRadiance += vColor.rgb * vGlow;\n#endif');};
const chairs = new THREE.InstancedMesh(chairGeo, chairMat, N); chairs.castShadow = true; chairs.receiveShadow = true; scene.add(chairs);
// Sockel unter jedem Sitz: wächst bei den Buchstaben (Mosaik in 3D) und bildet im Halbrund die ansteigenden Reihen
const plinthGeo = rbox(0.052, 1, 0.054, 0.006); plinthGeo.translate(0, 0.5, 0);
const plinths = new THREE.InstancedMesh(plinthGeo, std('#ffffff', {roughness: 0.55}), N); plinths.castShadow = true; plinths.receiveShadow = true; scene.add(plinths);
const GREY = new THREE.Color('#c9ced8'), BLUE = new THREE.Color(AFD), PL_G = new THREE.Color('#2a3142'), PL_B = new THREE.Color('#1667a6');
const tmpC = new THREE.Color(), tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(), tmpS = V3(1, 1, 1), tmpP = V3(0, 0, 0), YAX = V3(0, 1, 0), P = {};

// ---------- Licht ----------
scene.add(new THREE.HemisphereLight('#4a5a8c', '#0d0b10', 0.55));
const key = new THREE.DirectionalLight('#fff1dc', 2.6); key.position.set(-2.2, 4.2, 2.4); key.target.position.set(0, 0, -0.35); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, {left: -1.8, right: 1.8, top: 1.6, bottom: -1.6, near: 1, far: 10}); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.012; key.shadow.radius = 3;
scene.add(key, key.target);
const rim = new THREE.DirectionalLight('#7f9cff', 1.1); rim.position.set(2.5, 2.2, -4); scene.add(rim);
// Licht aus der Kuppel: Spot von oben mit sichtbarem Lichtkegel, wird im Halbrund heller
const dome = new THREE.SpotLight('#dfe6ff', 0, 9, 0.5, 0.7, 1.2); dome.position.set(0, 4.2, -0.2); dome.target.position.set(0, 0, -0.2); scene.add(dome, dome.target);
const coneMat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  uniforms: {c: {value: new THREE.Color('#d6e0ff')}, k: {value: 0}},
  vertexShader: 'varying float vY; varying vec3 vN; varying vec3 vV; void main(){ vY = uv.y; vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform vec3 c; uniform float k; varying float vY; varying vec3 vN; varying vec3 vV; void main(){ float e = pow(abs(dot(vN, vV)), 1.8); float a = k * e * smoothstep(0.0, 0.5, vY) * (0.25 + 0.75 * vY); gl_FragColor = vec4(c * a, a); }'});
const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 1.9, 4.0, 64, 1, true), coneMat); cone.position.set(0, 2.05, -0.2); scene.add(cone); NODEPTH.push(cone);

// ---------- Kamera: eine durchgehende Fahrt ----------
const K = (t, tg, az, el, d, fov, ap) => ({t, tg, az, el, d, fov, ap});
// ab Bild 0 in Bewegung: langsame Rückfahrt mit leichtem Kran nach unten; das Mosaik steht von Anfang an ganz im Bild (Prüfung 20.12.2026)
// ein Schlüssel vor Bild 0: die Fahrt ist schon im ersten Bild in voller Bewegung (Prüfung 21.12.2026), sichtbare Rückfahrt mit Kran
const KEYS = [K(-0.7, V3(0, 0.02, -0.52), 0, 66.6, 5.15, 42, 0.0017), K(0.0, V3(0, 0.02, -0.5), 0, 65, 5.5, 42, 0.0016), K(1.8, V3(0, 0.02, -0.48), 0, 62.5, 6.45, 42, 0.0014),
  K(3.8, V3(0.0, 0.04, -0.3), 0, 60, 7.25, 42, 0.0008), K(5.65, V3(0, 0.05, -0.36), 0, 53, 7.6, 42, 0.0008), K(7.5, V3(0, 0.05, -0.42), 0, 46, 7.9, 42, 0.0009), K(8.4, V3(0, 0.05, -0.45), 0, 43, 8.1, 42, 0.0009)];
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
function camAt(t) {const ts = KEYS.map(k => k.t), f = g => mono(ts, KEYS.map(g), t);
  const k = {tg: V3(f(k => k.tg.x), f(k => k.tg.y), f(k => k.tg.z)), az: f(k => k.az), el: f(k => k.el), d: Math.exp(f(k => Math.log(k.d))), fov: f(k => k.fov), ap: f(k => k.ap)};
  const A = k.az * PI / 180, E = k.el * PI / 180;
  cam.position.copy(k.tg).add(V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)).multiplyScalar(k.d)); cam.fov = k.fov;
  cam.updateProjectionMatrix(); cam.lookAt(k.tg); cam.updateMatrixWorld(); return k;}

// ---------- Nachbearbeitung ----------
const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4});
const composer = new EffectComposer(renderer, rt); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, cam));
const bokeh = new BokehPass(scene, cam, {focus: 2, aperture: 0, maxblur: 0.01}); composer.addPass(bokeh);
{const r0 = bokeh.render.bind(bokeh); bokeh.render = (...a) => {const hid = NODEPTH.filter(o => o.visible), bg = scene.background; hid.forEach(o => o.visible = false); scene.background = null;
  r0(...a); hid.forEach(o => o.visible = true); scene.background = bg;};}
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.5, 0.55, 0.8));
composer.addPass(new OutputPass());
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.95; vg.uniforms.darkness.value = 1.05; composer.addPass(vg);}

// ---------- Zeit ----------
// Biegung: 1,95–3,75 s („Was wäre, wenn sie regiert?“), Farbwelle ins rechte Drittel: 4,05–5,7 s („… sofort ändern, und was wäre blockiert?“)
const BEND0 = 1.6, BEND1 = 3.45, FLOW0 = 4.0;   // Biegung beginnt direkt nach „AfD.“ (Prüfung 21.12.2026)
function setT(t) {
  const k = eio(seg(t, BEND0, BEND1));
  // Buchstaben-Sockel: stehen ab Bild 0 leicht erhöht, wachsen bei „AfD.“ in einer Welle von links nach rechts und senken sich beim Biegen
  const rise = t2 => 0.012 + 0.05 * eo(seg(t, 0.05 + t2 * 0.6, 0.05 + t2 * 0.6 + 0.55));
  const sweep = t2 => {const u = (t - 0.05 - t2 * 0.6) / 0.55; return u > 0 && u < 1 ? Math.sin(PI * u) : 0;};   // Lichtwelle läuft mit dem Anheben von links nach rechts
  const down = 1 - eio(seg(t, BEND0 - 0.05, BEND0 + 0.9));
  let glowSum = 0;
  for (let n = 0; n < N; n++) {const s = SEATS[n]; seatAt(s, k, P);
    const sig = (s.th1 + PI / 2) / PI;                                 // 0 = ganz links, 1 = ganz rechts
    let b = s.L ? 1 : 0;                                                // Blau-Anteil
    if (s.L && !s.B) b = 1 - eio(seg(t, FLOW0 + s.ft * 1.25, FLOW0 + s.ft * 1.25 + 0.4));
    if (s.B && !s.L) b = eio(seg(t, FLOW0 + s.ft * 1.25, FLOW0 + s.ft * 1.25 + 0.4));
    const lift = s.L ? rise((s.x + 1) / 2) * down : 0;
    const tier = k * (0.004 + s.j * 0.017);
    const h = 0.004 + tier + lift;
    tmpQ.setFromAxisAngle(YAX, P.a);
    tmpM.compose(tmpP.set(P.x, 0, P.z), tmpQ, tmpS.set(1, h, 1)); plinths.setMatrixAt(n, tmpM);
    tmpM.compose(tmpP.set(P.x, h, P.z), tmpQ, tmpS.set(1, 1, 1)); chairs.setMatrixAt(n, tmpM);
    chairs.setColorAt(n, tmpC.copy(GREY).lerp(BLUE, b)); plinths.setColorAt(n, tmpC.copy(PL_G).lerp(PL_B, b * (s.L ? 0.35 + 0.65 * down : 0.35)));
    glowAttr.array[n] = 0.14 * b + (s.L ? 0.22 * sweep((s.x + 1) / 2) : 0); glowSum += b;}
  chairs.instanceMatrix.needsUpdate = plinths.instanceMatrix.needsUpdate = true; chairs.instanceColor.needsUpdate = plinths.instanceColor.needsUpdate = true; glowAttr.needsUpdate = true;
  chairs.computeBoundingSphere(); plinths.computeBoundingSphere();
  // Kuppellicht
  const dl = eio(seg(t, 3.2, 5.0)); dome.intensity = 6 * dl; coneMat.uniforms.k.value = 0.055 * dl;
  const kk = camAt(t);
  bokeh.uniforms.focus.value = cam.position.distanceTo(kk.tg); bokeh.uniforms.aperture.value = kk.ap;
  return kk;}

function render(t) {setRenderer(); renderer.setRenderTarget(null); setT(t); composer.render();}
setT(0);
return {render, camAt, KEYS, cam};
}
