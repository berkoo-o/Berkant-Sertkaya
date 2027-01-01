// Grundlagen: Rechenhelfer, Himmel und Dunst, Material, Bauteile. Maße in Metern, z oben. Der Dunst liest die Sonnenrichtung aus scene.fog.color (drei freie Zahlen, die jedes Material mitbekommt)
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE}; export {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
export const PA = new URLSearchParams(location.search), PI = Math.PI, V = (...a) => new THREE.Vector3(...a), KL = +(PA.get('k') || 1), W = Math.round(1080 * KL), H = Math.round(1920 * KL);
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mi = (a, b, u) => a + (b - a) * u, weich = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10);};
export const zufall = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
export const kurve = P => { // glatte Kurve durch Stützwerte [[t, wert], …] ohne Überschwingen (Fritsch-Carlson)
  const n = P.length, d = [], m = []; for (let i = 0; i < n - 1; i++) d.push((P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0])); m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 / (1 / d[i - 1] + 1 / d[i]);
  return t => {if (t <= P[0][0]) return P[0][1]; if (t >= P[n - 1][0]) return P[n - 1][1]; let i = 0; while (t > P[i + 1][0]) i++; const h = P[i + 1][0] - P[i][0], x = (t - P[i][0]) / h, x2 = x * x, x3 = x2 * x; return P[i][1] * (2 * x3 - 3 * x2 + 1) + h * m[i] * (x3 - 2 * x2 + x) + P[i + 1][1] * (3 * x2 - 2 * x3) + h * m[i + 1] * (x3 - x2);};};
await Promise.all(['500', '600', '700', '800'].map(g => document.fonts.load(`${g} 60px "Inter Tight"`, 'Aäüß')));

export const cv = document.getElementById('gl'), renderer = new THREE.WebGLRenderer({canvas: cv, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.NeutralToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;

// ---------- Himmel und Dunst (dieselbe Formel, damit der Horizont nahtlos ist) ----------
export const RAUSCH = `float hs(vec2 p){ p = fract(p * vec2(.1031, .11369)); p += dot(p, p.yx + 19.19); return fract((p.x + p.y) * p.x * 7.31 + p.y); }
float ns(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(hs(i), hs(i + vec2(1, 0)), f.x), mix(hs(i + vec2(0, 1)), hs(i + vec2(1, 1)), f.x), f.y); }
float fb(vec2 p){ float a = 0., b = .5; for (int i = 0; i < 5; i++) { a += b * ns(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 3.7; b *= .5; } return a; }\n`;
export const DUNST = `vec3 dunst(vec3 d, vec3 so){ float m = max(dot(normalize(vec3(d.xy, d.z * .7)), so), 0.); return vec3(.82, .83, .85) + vec3(.70, .41, .13) * pow(m, 3.4) + vec3(1.3, .92, .50) * pow(m, 42.); }\n`;
const HIMMEL = DUNST + `vec3 himmel(vec3 d, vec3 so){ float z = max(d.z, 0.); vec3 u = dunst(d, so), c = mix(u, vec3(.30, .47, .78), 1. - exp(-z * 2.7)); float m = max(dot(d, so), 0.); c += vec3(.62, .38, .15) * pow(m, 6.); vec2 q = d.xy / (z + .16); float w = fb(q * vec2(.62, 1.5) + 4.3), w2 = fb(q * vec2(.9, 2.3) + 11.); float k = smoothstep(.50, .80, w * .75 + w2 * .30) * smoothstep(.02, .22, z);
  c = mix(c, vec3(1.02, .96, .92) + vec3(1.1, .70, .34) * pow(m, 4.), k * .62); return c; }\n`;
export const C = THREE.ShaderChunk;
C.fog_pars_vertex = '#ifdef USE_FOG\n varying vec3 vFW;\n#endif'; C.fog_vertex = '#ifdef USE_FOG\n vFW = (inverse(viewMatrix) * mvPosition).xyz;\n#endif';
C.fog_pars_fragment = `#ifdef USE_FOG\n varying vec3 vFW; uniform vec3 fogColor; uniform float fogDensity;\n${DUNST}\n#endif`;
C.fog_fragment = `#ifdef USE_FOG\n { vec3 d = vFW - cameraPosition; float l = length(d); d /= l; float f = 1. - exp(-pow(l * fogDensity, 1.35)); gl_FragColor.rgb = mix(gl_FragColor.rgb, dunst(vec3(d.xy, abs(d.z)), fogColor), f); }\n#endif`;
export const S = V(), S0 = V(-0.60, 0.74, 0.335).normalize(), SAZ0 = Math.atan2(0.60, 0.74) * 180 / PI, SEL0 = Math.asin(S0.z) * 180 / PI;      // S = Sonnenrichtung jetzt, S0 = Morgenlicht des Anfangs: hinten links, knapp 20 Grad hoch
export const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2('#ffffff', 0.0115);
export const kuppel = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 32), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, uniforms: {so: {value: S0.clone()}}, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: `varying vec3 vD; uniform vec3 so; ${RAUSCH}${HIMMEL} void main(){ gl_FragColor = vec4(himmel(normalize(vec3(vD.xy, abs(vD.z))), so), 1.); }`})); kuppel.frustumCulled = false; kuppel.renderOrder = -10; scene.add(kuppel);
S.copy(S0); export const sonneNach = (az, el, glut = 1) => {const a = az * PI / 180, e = el * PI / 180; S.set(-Math.sin(a) * Math.cos(e), Math.cos(a) * Math.cos(e), Math.sin(e)); scene.fog.color.setRGB(S.x * glut, S.y * glut, S.z * glut); kuppel.material.uniforms.so.value.copy(S).multiplyScalar(glut); scene.environmentRotation.z = (az - SAZ0) * PI / 180;}; // az: Grad links von +y; glut < 1 dämpft den Schein um die Sonne, wenn sie quer durchs Bild wandert

// ---------- Licht ----------
const licht = (c, k, g) => {const l = new THREE.DirectionalLight(c, k); l.castShadow = true; l.shadow.mapSize.set(g, g); l.shadow.bias = -0.0005; l.shadow.normalBias = 0.03; l.shadow.radius = 1.4; scene.add(l, l.target); return l;};
export const sonne = licht('#ffcd96', 7.6, 4096), oben = licht('#cfe0f6', 1.9, 1024), UL = {value: [V(), V()]};
{const e = new THREE.Scene(); e.add(kuppel.clone()); const b = new THREE.Mesh(new THREE.CircleGeometry(300, 40), new THREE.MeshBasicMaterial({color: new THREE.Color(0.40, 0.40, 0.41)})); b.position.z = -6; e.add(b); const s = new THREE.Mesh(new THREE.CircleGeometry(16, 24), new THREE.MeshBasicMaterial({color: new THREE.Color(16, 11.5, 7)})); s.position.copy(S0).multiplyScalar(120); s.lookAt(0, 0, 0); e.add(s);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(e, 0, 0.1, 500).texture; scene.environmentIntensity = 0.62;}

// ---------- Material und Bauteile ----------
export const std = o => new THREE.MeshStandardMaterial(o);
export const mitOrt = (m, teile, glut = 0) => {m.onBeforeCompile = s => { // glut > 0: Bauteil je Mast, das vom Licht am Mastfuß (aG) angestrahlt wird
  s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;${glut ? ' attribute vec3 aG; varying vec3 vG;' : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\n vO = position;${glut ? ' vG = aG;' : ''}`);
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO;${glut ? ' varying vec3 vG;' : ''}\n` + RAUSCH); for (const [a, b] of teile) s.fragmentShader = s.fragmentShader.replace(a, a + '\n' + b);
  if (glut) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n totalEmissiveRadiance += vG * ${glut.toFixed(3)} * (exp(-vO.z * 1.3) + .22 * exp(-vO.z * .42));`);}; m.customProgramCacheKey = () => teile.map(q => q[1]).join() + glut; return m;};
const STEIN = [['#include <color_fragment>', '{ float a = ns(vO.xy * 95. + vO.z * 71.), b = ns(vO.yx * 40. + vO.z * 33. + 7.); diffuseColor.rgb *= .84 + .22 * a + .14 * step(.80, b) - .16 * step(.83, a); }']];
export const alu = g => mitOrt(std({color: '#e6e9ed', metalness: 0.86, roughness: 0.27, envMapIntensity: 1.55}), [['#include <roughnessmap_fragment>', 'float br = ns(vec2(atan(vO.y, vO.x) * 34., vO.z * 1.6)); roughnessFactor += (br - .5) * .22; diffuseColor.rgb *= .92 + .13 * br;']], g);
export const stein = g => mitOrt(std({color: '#b9b2a7', roughness: 0.62}), STEIN, g);
export const gold = std({color: '#f0b755', metalness: 0.9, roughness: 0.30, envMapIntensity: 1.9}), stahl = std({color: '#d4d8dc', metalness: 1, roughness: 0.22}), seil = std({color: '#e8e4da', roughness: 0.8});
export const tex = (w, h, f, a = 8) => {const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); f(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = a; return t;};
export const lat = (P, n = 28) => {const g = new THREE.LatheGeometry(P.map(p => new THREE.Vector2(...p)), n); g.rotateX(PI / 2); return g;}, kiste = (a, b, c, x, y, z, r = 0.012) => {const g = r ? new RoundedBoxGeometry(a, b, c, 2, r) : new THREE.BoxGeometry(a, b, c); g.translate(x, y, z); return g;};
