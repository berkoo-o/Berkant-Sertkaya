// Wasser und Sand für „Der Kalender-Strand“: Wellenform (GLSL und dieselbe Form in JS für alles, was schwimmt), gebackene Muster (Schaum, Kräuselung, Sand), Materialien.
// Maße in Metern, z ist oben, Meer bei +y. Ruhewasser z = SL, Uferlinie bei y = 6.
import * as THREE from 'three';
export const SL = -0.28, U = {uT: {value: 0}, uR: {value: 0}, uRm: {value: 0}, uG: {value: 1}, uH: {value: 1}, uB: {value: 1}, uSw: {value: 13}, tS: {value: null}, tW: {value: null}, tSand: {value: null}, tSpur: {value: null}, tBild: {value: null}, tTiefe: {value: null}, uNF: {value: new THREE.Vector2()}, uRes: {value: new THREE.Vector2(1080, 1920)}, uSo: {value: new THREE.Vector3(0, 0, 1)}};
const KOPF = Object.keys(U).map(k => `uniform ${k[0] === 't' ? 'sampler2D' : {uNF: 'vec2', uRes: 'vec2', uSo: 'vec3'}[k] || 'float'} ${k};`).join('\n');

// ---------- Wellenform ----------
const ss = (a, b, x) => {x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x);};
export const boden = y => -0.045 * y - 0.010 * Math.max(y - 5, 0) ** 2;
const lob = x => 0.20 * Math.sin(x * 1.15 + 0.6) + 0.12 * Math.sin(x * 2.7 + 2.1) + 0.05 * Math.sin(x * 6.3 + 1.3);
const Y0 = x => 5.6 - 1.1 * (1 - ss(-4.5, -0.5, x)), Ym = x => 2.3 - 3.7 * (1 - ss(-2.95, -0.95, x)) - 0.5 * ss(1.2, 5.5, x);
export const front = (x, r = U.uR.value) => Y0(x) + (Ym(x) - Y0(x)) * r + lob(x) * (0.4 + 0.6 * r);
export const kamm = x => front(x) * 0.5 + 0.5 * (5.6 + (2.2 - 5.6) * U.uR.value) + U.uG.value;
export function eta(x, y) {const d = y - front(x), c = y - kamm(x), t = U.uT.value, a = ss(5.5, 12, y), T = 0.016 + 0.045 * (1 - Math.exp(-Math.max(d, 0) * 9)) + 0.15 * ss(0.4, 4, d);
  const sw = a * (0.07 * Math.sin(y * 1.25 + x * 0.22 + t * 1.5) + 0.05 * Math.sin(y * 2.1 - x * 0.5 + t * 2)), A = boden(y) + T, B = SL + sw, k = 0.08, h = Math.max(k - Math.abs(A - B), 0) / k;
  return Math.max(A, B) + h * h * k * 0.25 + U.uH.value * Math.exp(-((c / (c < 0 ? 0.62 : 1.9)) ** 2)) * ss(0, U.uG.value * 0.8, d);}
// Zustand zur Zeit t: Auflauf bis 1,05 s (Parabel), dann zieht das Wasser zurück (Glocke, am Scheitel ohne Knick)
export function zeit(t) {const r = t < 1.05 ? 1 - ((1.05 - t) / 1.28) ** 2 : 1 - 0.68 * (1 - Math.exp(-(((t - 1.05) / 1.27) ** 2))); U.uT.value = t; U.uR.value = r; U.uRm.value = t < 1.05 ? r : 1; U.uG.value = (0.85 + 2.4 * (1 - Math.exp(-Math.max(t + 0.1, 0) / 0.95))) * (t < 1.05 ? 1 : 0.35 + 0.65 * r); U.uH.value = 0.12 + 1.05 * Math.exp(-Math.max(t, 0) / 1.3); U.uB.value = 0.80 + 0.35 * Math.exp(-Math.max(t - 0.6, 0) / 2.2); U.uSw.value = 15.6 - 0.95 * t;}
export const WELLE = KOPF + `
float boden(float y){ float q = max(y - 5., 0.); return -.045 * y - .010 * q * q; }
float lob(float x){ return .20 * sin(x * 1.15 + .6) + .12 * sin(x * 2.7 + 2.1) + .05 * sin(x * 6.3 + 1.3); }
float fro(float x, float r){ float a = 5.6 - 1.1 * (1. - smoothstep(-4.5, -.5, x)), b = 2.3 - 3.7 * (1. - smoothstep(-2.95, -.95, x)) - .5 * smoothstep(1.2, 5.5, x); return mix(a, b, r) + lob(x) * (.4 + .6 * r); }
float kam(float x){ return fro(x, uR) * .5 + .5 * mix(5.6, 2.2, uR) + uG; }
// Schaumdichte 0..1 und mitgeführte Lage des Musters
float dichte(vec2 p, float d){ if (d < 0.) return 0.; float c = p.y - kam(p.x), n = texture2D(tS, p / 17. + vec2(.13, uT * .004)).b, m = texture2D(tS, vec2(p.x / 9., (p.y - uR * 2.) / 14.) + .4).b;
  float sb = smoothstep(.30, .72, texture2D(tS, p / 5.1 + .21).b), saum = exp(-pow(max(d - .015, 0.) / (.028 + .30 * sb * sb), 2.)) * (.70 + .34 * sb), spitze = smoothstep(-1.7, -.35, c) * (1. - smoothstep(.35, 2.1, c + (n - .5) * 1.6)) * uB * (.72 + .55 * m);
  float netz = (.30 + .42 * smoothstep(.36, .62, m)) * smoothstep(0., .5, d) * (1. - smoothstep(-1.2, .6, c)), spur = .62 * smoothstep(-.2, 1.2, c) * exp(-max(c - .6, 0.) / 1.9) * (.45 + 1.1 * smoothstep(.35, .65, n));
  float fern = uSw - p.y + (n - .5) * .9 + .25 * sin(p.x * .7); float kr = exp(-pow((fern) / (fern > 0. ? .14 : 1.10), 2.)) * smoothstep(.42, .72, n) * .66;
  return clamp(max(max(saum, spitze), max(max(netz, spur), kr)), 0., 1.15); }
vec2 mit(vec2 p){ float y = p.y - (mix(5.6, 2.2, uR) * .55 + fro(p.x, uR) * .30); return vec2(p.x + .10 * sin(uT * .9 + p.y * .8), y); }
// Schaum: x = Deckung, y = Dicke
vec2 schaum(vec2 p, float D){ vec2 q = mit(p); vec4 a = texture2D(tS, q / vec2(5.2, 4.3)), b = texture2D(tS, q.yx / 1.75 + .37); float v = a.r * .60 + b.r * .27 + texture2D(tS, q / 1.9).g * .17, th = 1.02 - D * 1.02; return vec2((.40 * smoothstep(th - .13, th + .01, v) + .60 * smoothstep(th - .01, th + .20, v)) * smoothstep(0., .10, D), clamp((v - th) * 1.7, 0., 1.)); }
float hoch(vec2 p, float turb){ float d = p.y - fro(p.x, uR), c = p.y - kam(p.x), a = smoothstep(5.5, 12., p.y); float T = .016 + .045 * (1. - exp(-max(d, 0.) * 9.)) + .15 * smoothstep(.4, 4., d);
  float sw = a * (.07 * sin(p.y * 1.25 + p.x * .22 + uT * 1.5) + .05 * sin(p.y * 2.1 - p.x * .5 + uT * 2.)), A = boden(p.y) + T, B = ${SL.toFixed(3)} + sw, h = max(.08 - abs(A - B), 0.) / .08;
  float fs = p.y - uSw + .25 * sin(p.x * .7); sw = .34 * exp(-pow(fs / (fs < 0. ? .55 : 1.7), 2.));
  float z = max(A, B) + h * h * .02 + sw + uH * exp(-pow(c / (c < 0. ? .62 : 1.9), 2.)) * smoothstep(0., uG * .8, d) * (.86 + .28 * sin(p.x * 1.9 + 1.) * sin(p.x * .8));
  if (turb > 0.) {float D = dichte(p, d); vec4 k = textureLod(tS, mit(p) / 6., 2.5); vec4 k2 = textureLod(tS, mit(p) / 2.9 + .4, 2.); z += D * D * ((k.r - .4) * .20 + (k.b - .5) * .30 + (k2.r - .4) * .10) * smoothstep(.3, 1.8, d);} return z; }
`;

// ---------- gebackene, kachelbare Muster ----------
const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const RAUSCH = `vec2 h2(vec2 p, float s){ vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973) + s * .137); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float vn(vec2 p, float n, float s){ vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(mix(h2(mod(i, n), s).x, h2(mod(i + vec2(1, 0), n), s).x, f.x), mix(h2(mod(i + vec2(0, 1), n), s).x, h2(mod(i + 1., n), s).x, f.x), f.y); }
float fbk(vec2 u, float n, float s){ float a = .5, r = 0.; for (int i = 0; i < 5; i++) {r += a * vn(u * n, n, s + float(i)); n *= 2.; a *= .5;} return r / .97; }
float wo(vec2 u, float n, float s){ vec2 p = u * n, i = floor(p), f = fract(p); float m = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {vec2 g = vec2(x, y); vec2 r = g + h2(mod(i + g, n), s) - f; m = min(m, dot(r, r));} return sqrt(m); }\n`;
export function backe(r, w, h, frag, uni = {}, opt = {}) {const rt = new THREE.WebGLRenderTarget(w, h, {depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, ...opt}); rt.texture.anisotropy = 8;
  const m = new THREE.ShaderMaterial({vertexShader: vs, fragmentShader: 'varying vec2 vUv;\n' + RAUSCH + frag, uniforms: uni, depthTest: false}), s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); r.setRenderTarget(rt); r.render(s, oc); r.setRenderTarget(null); m.dispose(); return rt.texture;}
export function muster(r) {
  U.tS.value = backe(r, 2048, 2048, `vec2 wirbel(vec2 u){ float e = .002; vec2 g = vec2(fbk(u + vec2(e, 0), 5., 3.) - fbk(u - vec2(e, 0), 5., 3.), fbk(u + vec2(0, e), 5., 3.) - fbk(u - vec2(0, e), 5., 3.)) / (2. * e); return vec2(g.y, -g.x); }
    void main(){ vec2 u = vUv; for (int i = 0; i < 9; i++) u += wirbel(u) * .00125; float a = wo(u, 13., 1.), b = wo(u + .31, 31., 2.), c = wo(u + .7, 73., 5.), k = fbk(vUv, 24., 9.);
      float v = a * .56 + b * .30 + c * .17 + (k - .5) * .22; gl_FragColor = vec4(clamp((v - .14) / .72, 0., 1.), clamp(wo(vUv, 150., 7.) * 1.1, 0., 1.), clamp((fbk(vUv, 3., 11.) - .5) * 1.7 + .5, 0., 1.), k); }`);
  // Kräuselung: 46 kachelbare Teilwellen, RG = Steigung, B = Höhe
  let s = '', q = 7; const z = () => {q = (q * 16807) % 2147483647; return q / 2147483647;}; for (let i = 0; i < 46; i++) {const k = 3 + 34 * (i / 46) ** 1.5, a = (z() - 0.5) * 2.5 + 1.57, x = Math.round(Math.cos(a) * k), y = Math.round(Math.sin(a) * k) || 1, l = Math.hypot(x, y), A = 0.9 / l ** 1.05; s += `p = dot(vUv, vec2(${x}., ${y}.)) * 6.2831853 + ${(z() * 6.283).toFixed(4)}; h += ${A.toFixed(5)} * sin(p); g += ${(A * 0.42).toFixed(5)} * cos(p) * vec2(${x}., ${y}.);\n`;}
  U.tW.value = backe(r, 1024, 1024, `void main(){ float p, h = 0.; vec2 g = vec2(0.); ${s} gl_FragColor = vec4(g * .16 + .5, h * .5 + .5, 1.); }`);}

// ---------- Sand: gebackene Höhen mit Spuren (Karte 18 × 24 m, x −9..9, y −13..11) ----------
export const FELD = [-9, -13, 18, 24];
export function sandKarten(r, spuren, abdruck) {const uni = {tA: {value: spuren}, tB: {value: abdruck}}, kopf = `uniform sampler2D tA, tB;
    vec3 hoehe(vec2 u){ vec2 p = u * vec2(18., 24.); vec2 wa = vec2(fbk(p / 24. + .21, 120., 21.), fbk(p / 24. + .53, 120., 25.)) - .5, wb = vec2(fbk(p / 24. + .11, 60., 31.), fbk(p / 24. + .43, 60., 35.)) - .5; float a = texture2D(tA, u + (wa * .10 + wb * .10) / vec2(18., 24.)).r - .5, b = texture2D(tB, u + (wa * .10 + wb * .05) / vec2(18., 24.)).r - .5; float g = (fbk(p / 24., 9., 1.) - .5) * .075, m = (fbk(p / 24. + .3, 46., 4.) - .5) * .030, f = (fbk(p / 24. + .6, 190., 6.) - .5) * .008;
      float w = fbk(p / 24. + .1, 14., 8.), rp = sin((p.y * 1.0 + p.x * .22 + w * 1.6 + .25 * vn(p * 1.7, 999., 3.)) * 58.), z = smoothstep(.46, .60, fbk(p / 24. + .77, 7., 12.)); float trocken = 1. - smoothstep(16.2, 17.6, p.y + (w - .5) * 1.5);
      return vec3((g * .7 + m * 1.15 + f + rp * .0036 * z + a * .120) * mix(.10, 1., trocken) * mix(.62, 1., smoothstep(6.6, 8.6, p.y)), g * .35 + f * .6 + b * .17, trocken); }\n`;
  const n = i => `void main(){ vec2 e = vec2(1. / 2048., 1. / 2730.); float h = hoehe(vUv).${i}, x = hoehe(vUv + vec2(e.x, 0.)).${i} - hoehe(vUv - vec2(e.x, 0.)).${i}, y = hoehe(vUv + vec2(0., e.y)).${i} - hoehe(vUv - vec2(0., e.y)).${i}; float ho = 0.; for (int i = 0; i < 8; i++) {float w = float(i) * .7854; ho += hoehe(vUv + vec2(cos(w), sin(w)) * e * 9.).${i};}
      gl_FragColor = vec4(clamp(vec2(x, y) / (2. * 18. / 2048.) * .9 + .5, 0., 1.), clamp(.5 + (h - ho / 8.) * 26., 0., 1.), hoehe(vUv).z); }`;
  const o = {wrapS: THREE.MirroredRepeatWrapping, wrapT: THREE.MirroredRepeatWrapping}; U.tSand.value = backe(r, 2048, 2730, kopf + n('x'), uni, o); U.tSpur.value = backe(r, 2048, 2730, kopf + n('y'), uni, o);}

export function sandMaterial(loecher) {const m = new THREE.MeshStandardMaterial({color: '#fff', roughness: 1, metalness: 0});
  m.onBeforeCompile = s => {Object.assign(s.uniforms, U, {uLoch: {value: loecher.map(l => new THREE.Vector2(...l))}}); s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vW = position;');
    s.fragmentShader = 'varying vec3 vW; uniform vec2 uLoch[4];\n' + WELLE + `
      float kaustik(vec2 u, float t){ vec2 p = mod(u * 6.2831853, 6.2831853) - 250., i = p; float c = 1.; for (int n = 0; n < 4; n++) {float q = t * (1. - 3.5 / float(n + 1)); i = p + vec2(cos(q - i.x) + sin(q + i.y), sin(q - i.y) + cos(q + i.x)); c += 1. / length(vec2(p.x / (sin(i.x + q) / .005), p.y / (cos(i.y + q) / .005)));} c = 1.17 - pow(c / 4., 1.4); return min(pow(abs(c), 8.), 2.2); }
      float hs(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }\n` + s.fragmentShader
    .replace('#include <color_fragment>', `vec2 P = vW.xy, su = (P + vec2(9., 13.)) / vec2(18., 24.); vec4 k1 = texture2D(tSand, su), k2 = texture2D(tSpur, su), gr = texture2D(tS, P / 5.3), gx = texture2D(tS, P / 1.31 + .5);
      float dm = P.y - fro(P.x, uRm) + (gr.b - .5) * .16, dj = P.y - fro(P.x, uR), alt = smoothstep(3.0, 3.5, P.y + (gr.b - .5) * .8 + .2 * sin(P.x * .9)), neu = smoothstep(-.05, .10, dm), nass = max(alt * .7, neu); float tief = max(hoch(P, 0.) - vW.z, 0.) * step(0., dj);
      vec2 kn = floor(P * 330.); float korn = hs(kn), k3 = hs(floor(P * 140.) + 7.); vec3 sand = mix(vec3(.535, .420, .285), vec3(.660, .535, .385), clamp(.5 + (gr.b - .5) * .9 + (gx.a - .5) * .9, 0., 1.)); sand *= .84 + .32 * korn; sand = mix(sand, vec3(.30, .21, .14), step(.982, k3) * .55); sand = mix(sand, vec3(.93, .88, .80), step(k3, .010) * .7);
      float loch = mix(k1.b, .5, neu * .8) + (k2.b - .5); sand *= clamp(.62 + loch * .76, .42, 1.18);
      for (int i = 0; i < 4; i++) {vec2 lv = P - uLoch[i]; float lr = length(lv * vec2(1., 1.1)) + (gx.b - .5) * .10; sand *= mix(1., .16, smoothstep(.175, .12, lr)); sand *= mix(1., .80, smoothstep(.36, .16, lr));} vec3 nf = sand * vec3(.47, .415, .36); sand = mix(sand, nf, nass);
      float Dr = exp(-pow((dm - .05) / .07, 2.)) * .62 * step(dj, 0.) * smoothstep(.0, .06, uRm - uR) + neu * step(dj, 0.) * .30 * smoothstep(.45, .7, gr.b); vec2 sr = schaum(P, Dr); sand = mix(sand, vec3(.90, .91, .90), sr.x * .8);
      diffuseColor.rgb = sand;`)
    .replace('#include <roughnessmap_fragment>', 'float glanz = neu * step(dj, 0.); float roughnessFactor = mix(.96, mix(.42, .16, glanz), nass);')
    .replace('#include <normal_fragment_maps>', 'vec2 nh = (k1.rg - .5) * mix(1., .22, neu) + (k2.rg - .5) * mix(1., .75, neu); nh *= -2.5; normal = normalize((viewMatrix * vec4(normalize(vec3(nh.x, nh.y + .05, 1.)), 0.)).xyz);')
    .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      if (tief > .001) {float st = smoothstep(.03, .30, tief) * (1. - .65 * smoothstep(1., 2.6, tief)); float ka = min(kaustik(P / 2.3 + gr.ab * .05, uT * 1.1 + 23.), kaustik(P.yx / 3.1 + .3, uT * .9 + 11.) * 1.5 + .12); reflectedLight.directDiffuse *= mix(1., .62 + ka * 1.9, st);
        vec2 pf = P + uSo.xy / uSo.z * tief * .75; vec2 f = schaum(pf, dichte(pf, pf.y - fro(pf.x, uR))); reflectedLight.directDiffuse *= 1. - .62 * f.x * smoothstep(.01, .06, tief);}`);};
  return m;}

export function wasserMaterial() {const m = new THREE.MeshStandardMaterial({color: '#fff', roughness: 1, metalness: 0});
  m.onBeforeCompile = s => {Object.assign(s.uniforms, U); s.vertexShader = 'varying vec3 vW, vN;\n' + WELLE + s.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 wp = position; float z0 = hoch(wp.xy, 1.), zx = hoch(wp.xy + vec2(.06, 0.), 1.), zy = hoch(wp.xy + vec2(0., .06), 1.); vec3 objectNormal = normalize(vec3((z0 - zx) / .06, (z0 - zy) / .06, 1.));').replace('#include <begin_vertex>', 'wp.z = z0; vec3 transformed = wp; vW = wp; vN = objectNormal;');
    s.fragmentShader = 'varying vec3 vW, vN;\n' + WELLE + `float ferne(vec2 u){ float z = texture2D(tTiefe, u).r; return uNF.x * uNF.y / (uNF.y - z * (uNF.y - uNF.x)); }\n` + s.fragmentShader
    .replace('#include <color_fragment>', `vec2 P = vW.xy; vec2 uv = gl_FragCoord.xy / uRes; float dj = P.y - fro(P.x, uR), dn = dj + (texture2D(tS, P / 2.3).b - .5) * .20 + (texture2D(tS, P / .9 + .2).b - .5) * .05; if (dn < 0.) discard; float zw = vViewPosition.z, zs = ferne(uv); if (zs < zw - .004) discard;
      float D = dichte(P, dn), c = P.y - kam(P.x), Ls = max(vW.z - boden(P.y), 0.) * 1.155, La = max(zs - zw, 0.); float ding = smoothstep(.03, .10, Ls - La); D = max(D, ding * exp(-La * 9.) * .95 * smoothstep(.0, .06, Ls));
      vec2 f = schaum(P, D); vec2 f2 = schaum(P + uSo.xy * .045, D); float f3 = texture2D(tS, mit(P) / 1.7 + .2).r; float relief = clamp(1. + (f.y - f2.y) * 1.7 + (f3 - .45) * .22 * f.x, .52, 1.20);
      float fa = f.x * clamp(.62 + f.y * 1.5, 0., 1.); diffuseColor.rgb = vec3(1.);`)
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.12, .9, fa);')
    .replace('#include <normal_fragment_maps>', `float ruhe = smoothstep(.02, .9, Ls); vec2 r1 = texture2D(tW, P / 4.7 + vec2(.012, -.045) * uT).rg - .5, r2 = texture2D(tW, P.yx / 2.1 + vec2(-.05, .03) * uT + .3).gr - .5, r3 = texture2D(tW, P / 11. + vec2(.0, -.03) * uT).rg - .5;
      vec2 st = (r1 * .62 + r2 * .42 + r3 * .55) * mix(.16, .66, ruhe) + (texture2D(tS, mit(P) / 2.6).ab - .5) * .55 * smoothstep(.1, .9, D) * (1. - fa); vec3 Nw = normalize(vec3(vN.xy / vN.z + st, 1.)); normal = normalize((viewMatrix * vec4(Nw, 0.)).xyz);`)
    .replace('vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;', `vec3 E = totalDiffuse; totalSpecular = min(totalSpecular, vec3(1.6)); vec2 vor = (normal.xy) * min(La, 1.2) * .020 * vec2(1.78, 1.); float z2 = ferne(uv + vor); vec2 u2 = z2 > zw ? uv + vor : uv; float L = max(ferne(u2) - zw, 0.);
      vec3 S = texture2D(tBild, u2).rgb, tr = exp(-L * vec3(2.1, .33, .215)); float tq = 1. - exp(-L * .62); vec3 trueb = mix(vec3(.018, .36, .40), vec3(.004, .115, .235), smoothstep(.5, 3.4, L)); vec3 wa = S * tr + E * trueb * tq;
      float gr = smoothstep(-2.6, .3, c) * (1. - smoothstep(.8, 3.6, c)); wa = mix(wa, E * vec3(.36, .44, .39), gr * .30 * (1. - exp(-L * 4.)));
      float dw = smoothstep(.10, .55, -vN.y) * smoothstep(.06, .35, vW.z - max(boden(P.y), ${SL.toFixed(2)})); wa += E * vec3(.03, .30, .27) * dw * .8;
      vec3 sf = E * vec3(.925, .955, .965) * relief * mix(.80, 1.0, f.y); vec3 co = mix(wa, sf, fa) + totalSpecular * mix(.55, .25, fa); float ea = smoothstep(0., .015, dn); vec3 outgoingLight = mix(texture2D(tBild, uv).rgb, co, ea);`);};
  return m;}
