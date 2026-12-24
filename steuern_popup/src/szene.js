// Bild: Bühne mit Klötzen (Instanzen), Licht und Mehrfachbelichtung. Jedes Bild ist das Mittel aus N Teilbildern mit leicht versetzter Sonne, Himmelsrichtung, Linse, Zeit und Pixelraster:
// daraus entstehen echte weiche Schatten, Schatten in Ecken und unter Klötzen, Tiefenschärfe, Bewegungsunschärfe und glatte Kanten, ohne Flackern, weil das Muster in jedem Bild gleich ist.
import * as THREE from 'three';
import {einheitsbox, einheitszyl, echte} from './formen.js';
export const W = 1080, H = 1920;
const M4 = () => new THREE.Matrix4(), V = (...a) => new THREE.Vector3(...a);

// ---------- Material: ein Standardmaterial für alle Klötze, Werte je Instanz ----------
function stoff({einheit, glas = false}) {
  const m = new THREE.MeshStandardMaterial({color: '#fff', roughness: 1, metalness: 1, transparent: false, side: THREE.FrontSide});
  const kopf = `attribute vec4 aMass; attribute vec4 aStoff; varying vec4 vStoff; varying vec3 vOrt; varying vec3 vHalb; varying float vNr;\n`, lage = einheit ? 'vec3 transformed = position * (aMass.xyz - aMass.w) + normal * aMass.w;' : 'vec3 transformed = position;';
  m.onBeforeCompile = s => {
    s.vertexShader = kopf + s.vertexShader.replace('#include <begin_vertex>', lage + ' vStoff = aStoff; vOrt = transformed; vHalb = aMass.xyz; vNr = fract(dot(instanceMatrix[3].xyz * 0. + aMass.xyz, vec3(3.1, 7.7, 5.3)) + float(gl_InstanceID) * .618034);');
    s.fragmentShader = `varying vec4 vStoff; varying vec3 vOrt; varying vec3 vHalb; varying float vNr;
      float hs(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
      float ns(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hs(i), hs(i + vec3(1,0,0)), f.x), mix(hs(i + vec3(0,1,0)), hs(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs(i + vec3(0,0,1)), hs(i + vec3(1,0,1)), f.x), mix(hs(i + vec3(0,1,1)), hs(i + vec3(1,1,1)), f.x), f.y), f.z); }
      float mas;\n` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      { vec3 q = vOrt + vNr * 37.; vec3 st = vHalb.x >= vHalb.y && vHalb.x >= vHalb.z ? vec3(.55, 9., 9.) : vHalb.y >= vHalb.z ? vec3(9., .55, 9.) : vec3(9., 9., .55);
        float a = ns(q * st) * .6 + ns(q * st * 2.7) * .4, b = ns(q * .8); mas = (a - .5) * vStoff.z; diffuseColor.rgb *= 1. + mas * .20 + (b - .5) * .05; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vStoff.x + mas * .12, .04, 1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vStoff.y;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = diffuseColor.rgb * vStoff.w;');};
  m.customProgramCacheKey = () => 'klotz' + (einheit ? 1 : 0); return m;}
function tiefe(einheit) {const m = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, side: THREE.FrontSide}); m.onBeforeCompile = s => {s.vertexShader = 'attribute vec4 aMass;\n' + s.vertexShader.replace('#include <begin_vertex>', einheit ? 'vec3 transformed = position * (aMass.xyz - aMass.w) + normal * aMass.w;' : 'vec3 transformed = position;');
  if (einheit) s.vertexShader = s.vertexShader.replace('#include <morphtarget_vertex>', '#include <morphtarget_vertex>');}; m.customProgramCacheKey = () => 'tiefe' + (einheit ? 1 : 0); return m;}
const ST = {e: stoff({einheit: true}), r: stoff({einheit: false})}, TI = {e: tiefe(true), r: tiefe(false)};
let EB, EZ;
const FC = new Map(), farbe = c => {if (!FC.has(c)) FC.set(c, new THREE.Color(c)); return FC.get(c);};

// ---------- Beschriftung ----------
export function bildTextur(w, h, malen, dichte = 110) {const c = document.createElement('canvas'), k = Math.min(dichte, 2048 / Math.max(w, h)); c.width = Math.round(w * k); c.height = Math.round(h * k); const g = c.getContext('2d'); malen(g, c.width, c.height, k); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;}
export function textMaler({text, farbe = '#fff', grund, schrift = '800', familie = 'Inter Tight', gross = 0.72, sperr = 0, zeilen}) {return (g, w, h) => {if (grund) {g.fillStyle = grund; g.fillRect(0, 0, w, h);} const Z = zeilen || [text]; let fs = h / Z.length * gross; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = farbe;
  const set = () => {g.font = `${schrift} ${fs}px "${familie}"`; g.letterSpacing = `${sperr * fs}px`;}; set(); const br = Math.max(...Z.map(z => g.measureText(z).width)); if (br > w * 0.94) {fs *= w * 0.94 / br; set();}
  Z.forEach((z, i) => {const m = g.measureText(z), hh = m.actualBoundingBoxAscent - m.actualBoundingBoxDescent; g.fillText(z, w / 2 + sperr * fs / 2, h * (i + 0.5) / Z.length + hh / 2);});};}

// ---------- Bühne ----------
export class Buehne {
  constructor() {this.scene = new THREE.Scene(); this.H = []; EB ||= einheitsbox(); EZ ||= einheitszyl(); this.setzer = [];}
  // Haus aus haus.js aufstellen. lagen = {bilder, bew, X} aus ladeLagen() oder null; ort = [x, y, z] der Zelle. Rückgabe: Objekt mit stelle(tau) und setze(k, pos, quat) für frei bewegte Teile (beweglich: true)
  haus(h, ort = [0, 0, 0], {lagen = null, beweglich = false, schatten = true} = {}) {
    const dyn = new Set(beweglich ? h.K.map((_, i) => i) : lagen ? lagen.bew : []), G = new Map();
    h.S.forEach(s => {const einheit = s.form === 'box' || s.form === 'zyl', key = (einheit ? s.form : `${s.form}|${s.s.map(v => v.toFixed(3))}|${s.rund}`) + (dyn.has(s.k) ? '|b' : '|f'); if (!G.has(key)) G.set(key, {einheit, form: s.form, S: [], dyn: dyn.has(s.k)}); G.get(key).S.push(s);});
    const o = {h, ort: V(...ort), gruppe: new THREE.Group(), dynB: [], pose: h.K.map(k => ({p: V(...k.p), q: new THREE.Quaternion(...k.q)})), lagen, tau: null};
    o.gruppe.position.copy(o.ort); this.scene.add(o.gruppe);
    for (const b of G.values()) {const n = b.S.length, g = (b.einheit ? (b.form === 'box' ? EB : EZ) : echte(b.form, b.S[0].s, b.S[0].rund)).clone(), A = new Float32Array(n * 4), C = new Float32Array(n * 4);
      b.S.forEach((s, i) => {const d = s.s, r = Math.min(s.rund, d[0] / 3, d[1] / 3, d[2] / 3); A.set([d[0] / 2, d[1] / 2, d[2] / 2, r], i * 4); C.set([s.m[0], s.m[1], s.m[2], s.glut], i * 4);});
      g.setAttribute('aMass', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('aStoff', new THREE.InstancedBufferAttribute(C, 4));
      const m = new THREE.InstancedMesh(g, b.einheit ? ST.e : ST.r, n); m.customDepthMaterial = b.einheit ? TI.e : TI.r; m.castShadow = schatten; m.receiveShadow = true; m.frustumCulled = false; b.S.forEach((s, i) => m.setColorAt(i, farbe(s.farbe)));
      b.m = m; b.L = b.S.map(s => ({k: s.k, m: M4().compose(V(...s.p), new THREE.Quaternion(...s.q), V(1, 1, 1))})); o.gruppe.add(m); if (b.dyn) {m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.dynB.push(b);} this._fuell(o, b);}
    o.T = h.T.map(t => {const mat = new THREE.MeshStandardMaterial({map: t.was.isTexture ? t.was : bildTextur(t.s[0], t.s[1], t.was.malen || textMaler(t.was), t.o.dichte), transparent: true, roughness: t.o.rauh ?? 0.5, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2, emissive: '#fff', emissiveIntensity: 0, side: THREE.FrontSide});
      if (t.o.glut) {mat.emissiveMap = mat.map; mat.emissiveIntensity = t.o.glut;} const g = new THREE.PlaneGeometry(t.s[0], t.s[1]); g.rotateX(Math.PI / 2); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.matrixAutoUpdate = false; const L = M4().compose(V(...t.p), new THREE.Quaternion(...t.q), V(1, 1, 1)); o.gruppe.add(m); const e = {k: t.k, m, L}; m.matrix.multiplyMatrices(M4().compose(o.pose[t.k].p, o.pose[t.k].q, V(1, 1, 1)), L); m.matrixWorldNeedsUpdate = true; return e;});
    const P = V(), Qa = new THREE.Quaternion(), Qb = new THREE.Quaternion(), eins = V(1, 1, 1), A = M4(), selbst = this;
    o.auf = () => {const K = new Map(); for (const k of dyn) {K.set(k, M4().compose(o.pose[k].p, o.pose[k].q, eins));} for (const b of o.dynB) {b.L.forEach((l, i) => {A.multiplyMatrices(K.get(l.k), l.m); A.toArray(b.m.instanceMatrix.array, i * 16);}); b.m.instanceMatrix.needsUpdate = true;} for (const e of o.T) if (K.has(e.k)) {e.m.matrix.multiplyMatrices(K.get(e.k), e.L); e.m.matrixWorldNeedsUpdate = true;}};
    o.setze = (k, p, q) => {o.pose[k].p.set(...p); if (q) o.pose[k].q.copy(q);};
    o.stelle = tau => {if (!lagen || o.tau === tau) return; o.tau = tau; const f = Math.max(0, Math.min(lagen.bilder - 1, tau * 50)), a = Math.floor(f), b = Math.min(lagen.bilder - 1, a + 1), u = f - a, n = lagen.bew.length, X = lagen.X;
      lagen.bew.forEach((k, j) => {const i = (a * n + j) * 7, l = (b * n + j) * 7, z = o.pose[k]; for (const [c, x] of [[0, 'x'], [1, 'y'], [2, 'z']]) z.p[x] = (X[i + c] * (1 - u) + X[l + c] * u) / 800; Qa.set(X[i + 3], X[i + 4], X[i + 5], X[i + 6]).normalize(); Qb.set(X[l + 3], X[l + 4], X[l + 5], X[l + 6]).normalize(); z.q.copy(Qa).slerp(Qb, u);}); o.auf();};
    this.H.push(o); return o;}
  _fuell(o, b) {const A = M4(), K = M4(), e = V(1, 1, 1); b.L.forEach((l, i) => {A.multiplyMatrices(K.compose(o.pose[l.k].p, o.pose[l.k].q, e), l.m); b.m.setMatrixAt(i, A);}); b.m.instanceMatrix.needsUpdate = true;}
}
export async function ladeLagen(name) {const [j, b] = await Promise.all([fetch(new URL(`../daten/${name}.json`, import.meta.url)).then(r => r.ok ? r.json() : null).catch(() => null), fetch(new URL(`../daten/${name}.bin`, import.meta.url)).then(r => r.ok ? r.arrayBuffer() : null).catch(() => null)]); return j && b ? {bilder: j.bilder, bew: j.bew, X: new Int16Array(b), kopf: j} : null;}

// ---------- Licht, Hintergrund, Kamera, Belichtung ----------
export class Kamera {      // Ziel, Azimut, Höhe (Grad), Bildbreite am Ziel in m, Abstand, Blende (Linsenradius in m)
  constructor() {this.cam = new THREE.PerspectiveCamera(20, W / H, 1, 600); this.cam.up.set(0, 0, 1); this.ziel = V(); this.w = 25; this.d = 100; this.blende = 0.6;}
  stelle([z, az, ho, w, d, blende = 0.6]) {const a = az * Math.PI / 180, e = ho * Math.PI / 180; this.ziel.set(...z); this.w = w; this.d = d; this.blende = blende; this.cam.position.set(Math.sin(a) * Math.cos(e), -Math.cos(a) * Math.cos(e), Math.sin(e)).multiplyScalar(d).add(this.ziel); this.cam.lookAt(this.ziel); this.cam.near = Math.max(0.5, d * 0.12); this.cam.far = d + 330; this.cam.fov = 2 * Math.atan(w * H / W / 2 / d) * 180 / Math.PI; this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();}}
const halton = (i, b) => {let f = 1, r = 0; while (i > 0) {f /= b; r += f * (i % b); i = Math.floor(i / b);} return r;};
export class Belichter {
  constructor(renderer, scene, {n = 32, zeiten = 4} = {}) {this.r = renderer; this.scene = scene; this.n = n; this.zeiten = zeiten;
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.NeutralToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.sonnenrichtung = V(-0.72, -0.34, 0.86).normalize(); this.sonne = this._licht('#ffe9cc', 2.6, 2048); this.himmel = this._licht('#dbe8f5', 2.3, 1024);
    this.hemi = new THREE.HemisphereLight('#cfe0ee', '#c9b8a4', 0.42); this.hemi.position.set(0, 0, 1); scene.add(this.hemi);
    const env = new THREE.Scene(), box = (w, h, c, k, p) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide})); m.position.set(...p); m.lookAt(0, 0, 0); env.add(m);};
    env.background = new THREE.Color('#8fa7b5'); box(9, 6, '#fff1dd', 7, [-9, -5, 8]); box(12, 12, '#e8f2fb', 2.2, [0, 0, 12]); box(6, 8, '#ffffff', 2.5, [10, -6, 4]); box(40, 40, '#b8a894', 0.5, [0, 0, -9]);
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(env, 0.02).texture; scene.environmentIntensity = 0.34;
    this.a = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 0}); this.sum = new THREE.WebGLRenderTarget(W, H, {type: THREE.FloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter});
    const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', q = m => {const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); return s;}; this.oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.addM = new THREE.ShaderMaterial({uniforms: {t: {value: this.a.texture}, k: {value: 1}}, vertexShader: vs, fragmentShader: 'varying vec2 vUv; uniform sampler2D t; uniform float k; void main(){ gl_FragColor = vec4(min(texture2D(t, vUv).rgb, vec3(12.)) * k, 1.); }', blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false}); this.addS = q(this.addM);
    this.endM = new THREE.ShaderMaterial({uniforms: {t: {value: this.sum.texture}, hell: {value: 1}}, vertexShader: vs, depthTest: false, fragmentShader: `varying vec2 vUv; uniform sampler2D t; uniform float hell; void main(){ vec3 c = texture2D(t, vUv).rgb * hell; vec2 p = vUv - .5; c *= 1. - .30 * smoothstep(.25, .95, length(p * vec2(1.05, 1.15)) * 1.25);
      float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, 1.10); gl_FragColor = vec4(max(c, 0.), 1.); #include <tonemapping_fragment>
      #include <colorspace_fragment>
      float r = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor.rgb += (r - .5) / 255.; }`.replace('1.); #include', '1.);\n#include')}); this.endS = q(this.endM);}
  _licht(c, k, g) {const l = new THREE.DirectionalLight(c, k); l.castShadow = true; l.shadow.mapSize.set(g, g); l.shadow.bias = -0.0006; l.shadow.normalBias = 0.03; l.shadow.radius = 1.6; this.scene.add(l, l.target); return l;}
  _richte(l, dir, K, weit) {const c = this.sc; l.target.position.copy(c); l.position.copy(c).addScaledVector(dir, 90); l.target.updateMatrixWorld(); l.updateMatrixWorld(); const s = l.shadow.camera; s.up.set(0.02, 1, 0); if (Math.abs(s.right - weit) > 1e-6) {s.left = s.bottom = -weit; s.right = s.top = weit; s.near = 1; s.far = 190; s.updateProjectionMatrix();}}
  // setT(t) stellt die Szene, K = Kamera; dt = Belichtungsdauer
  bild(t, setT, K, dt = 0.0095) {const r = this.r, n = this.n, cam = K.cam, sd = this.sonnenrichtung, u = V(0, 0, 1).cross(sd).normalize(), v = sd.clone().cross(u); r.setRenderTarget(this.sum); r.setClearColor(0, 0); r.clear(); const P = cam.projectionMatrix, right = V(), up = V(), pos = V(), je = Math.ceil(n / this.zeiten);
    for (let i = 0; i < n; i++) {
      if (i % je === 0) {setT(this.zeiten > 1 ? t + dt * ((Math.floor(i / je) + 0.5) / this.zeiten - 0.5) : t); cam.updateMatrixWorld(); right.setFromMatrixColumn(cam.matrixWorld, 0); up.setFromMatrixColumn(cam.matrixWorld, 1); pos.copy(cam.position);
        const weit = Math.min(75, Math.max(17, K.w * 1.12)); this.sc = K.ziel.clone().add(V(-Math.sin(0), 0, 0)); const back = V().subVectors(K.ziel, cam.position).setZ(0).normalize(); this.sc.addScaledVector(back, weit * 0.28); this.weit = weit;}
      const h2 = halton(i + 1, 2), h3 = halton(i + 1, 3), h5 = halton(i + 1, 5), h7 = halton(i + 1, 7), g = (i * 0.61803399) % 1;
      const a = 2 * Math.PI * h3, rs = Math.sqrt(h2) * 0.045; this._richte(this.sonne, sd.clone().addScaledVector(u, Math.cos(a) * rs).addScaledVector(v, Math.sin(a) * rs).normalize(), K, this.weit);
      const sz = Math.sqrt(1 - (i + 0.5) / n * 0.93), sr = Math.sqrt(1 - sz * sz), sa = 2 * Math.PI * g; this._richte(this.himmel, V(Math.cos(sa) * sr, Math.sin(sa) * sr, sz), K, this.weit);
      const la = 2 * Math.PI * ((i * 0.75487766) % 1), lr = Math.sqrt((i + 0.5) / n) * K.blende, lx = Math.cos(la) * lr, ly = Math.sin(la) * lr;
      cam.position.copy(pos).addScaledVector(right, lx).addScaledVector(up, ly); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
      const f = K.d, hh = Math.tan(cam.fov * Math.PI / 360), hw = hh * W / H; P.elements[8] += -lx / (f * hw) + (h5 - 0.5) * 2 / W; P.elements[9] += -ly / (f * hh) + (h7 - 0.5) * 2 / H; cam.projectionMatrixInverse.copy(P).invert();
      r.setRenderTarget(this.a); r.setClearColor(0, 1); r.clear(); r.render(this.scene, cam);
      const ac = r.autoClear; r.autoClear = false; r.setRenderTarget(this.sum); this.addM.uniforms.k.value = 1 / n; r.render(this.addS, this.oc); r.autoClear = ac;}
    cam.position.copy(pos); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); r.setRenderTarget(null); r.render(this.endS, this.oc);}
}
