// Baukasten des Plenarsaals (Meter, z oben, Ursprung = Mitte des Sitzfächers am Boden, +y zeigt vom Präsidium zu den Rängen, +x von dort aus nach rechts).
// Teile: kiste, zyl, rohr, gitter, wand, ring … liefern Geometrien; setz(S, Geometrie(n), Material) legt ein Netz an, viele(S, g, m, Matrizen, Farben) viele gleiche.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries, mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
export const PI = Math.PI, GR = PI / 180, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), pol = (r, th, z = 0) => V(Math.sin(th) * r, Math.cos(th) * r, z);
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, mi = (a, b, t) => a + (b - a) * t;
let sd = 11; export const saat = s => {sd = s;}, rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, zw = (a, b) => a + (b - a) * rnd();

// ---------- Schatten: Licht 0 = Sonne, Licht 1 = Himmel (Kuppel bzw. Raum), Licht 2 = nur die zweite, genauere Schattenkarte des Himmels rund ums Kameraziel (für Nahaufnahmen, gestellt von werk.js) ----------
export const NAH = {nahAn: {value: 0}};
{const C = THREE.ShaderChunk; if (!C._saal) {C._saal = 1;    // Schatten mit 5 statt 17 Abfragen: der Rest kommt aus der Mehrfachbelichtung
  const a = C.shadowmap_pars_fragment.indexOf('#if defined( SHADOWMAP_TYPE_PCF )'), b = C.shadowmap_pars_fragment.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )');
  C.shadowmap_pars_fragment = C.shadowmap_pars_fragment.slice(0, a) + `#if defined( SHADOWMAP_TYPE_PCF )
      vec2 ts = shadowRadius / shadowMapSize; vec2 q = shadowCoord.xy; float z = shadowCoord.z;
      shadow = (texture2DCompare(shadowMap, q, z) + texture2DCompare(shadowMap, q + ts * vec2(.9, .35), z) + texture2DCompare(shadowMap, q + ts * vec2(-.35, .9), z) + texture2DCompare(shadowMap, q + ts * vec2(-.9, -.35), z) + texture2DCompare(shadowMap, q + ts * vec2(.35, -.9), z)) * .2;
    ` + C.shadowmap_pars_fragment.slice(b);}}
const LICHTNAH = (() => {const c = THREE.ShaderChunk.lights_fragment_begin, a = c.indexOf('#if ( NUM_DIR_LIGHTS > 0 )'), b = c.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )'); if (a < 0 || b < a) console.error('Schattenersatz passt nicht zu dieser three-Fassung'); return c.slice(0, a) + `#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
  DirectionalLight directionalLight;
  #pragma unroll_loop_start
  for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
    #if UNROLLED_LOOP_INDEX < 2
    directionalLight = directionalLights[ i ]; getDirectionalLightInfo( directionalLight, directLight );
    #if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
    if ( receiveShadow ) { float sA = 1.; gNah = 0.;
      #if UNROLLED_LOOP_INDEX == 1 && NUM_DIR_LIGHT_SHADOWS > 2
      sA = nahSchatten( directionalShadowMap[ 2 ], vDirectionalShadowCoord[ 2 ], directionalLightShadows[ 2 ].shadowBias, directionalLightShadows[ 2 ].shadowMapSize.x );
      #endif
      if ( gNah < .999 ) sA = mix( getShadow( directionalShadowMap[ i ], directionalLightShadows[ i ].shadowMapSize, 1., directionalLightShadows[ i ].shadowBias, directionalLightShadows[ i ].shadowRadius, vDirectionalShadowCoord[ i ] ), sA, gNah );
      directLight.color *= sA; }
    #endif
    RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
    #endif
  }
  #pragma unroll_loop_end
#endif
` + c.slice(b);})();

// ---------- Material: Muster aus der Lage im Raum (vW), je Instanz eine Zufallszahl vI ----------
export const RAUSCH = `varying vec3 vW, vO; varying float vI;
  float hs(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float ns(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hs(i), hs(i + vec3(1,0,0)), f.x), mix(hs(i + vec3(0,1,0)), hs(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs(i + vec3(0,0,1)), hs(i + vec3(1,0,1)), f.x), mix(hs(i + vec3(0,1,1)), hs(i + vec3(1,1,1)), f.x), f.y), f.z); }
  float fb(vec3 p){ return ns(p) * .5 + ns(p * 2.03 + 7.) * .27 + ns(p * 4.1 + 3.) * .15 + ns(p * 8.3) * .08; }
  float h1(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); } float hg(vec2 p){ return h1(floor(p + .5)); }
  uniform float nahAn; float gNah = 0.;\n`;
const NAHF = `
  float nahSchatten(sampler2D t, vec4 c, float bias, float gr){ if (nahAn < .001) return 1.; vec2 e = min(c.xy, 1. - c.xy); gNah = c.z > 1. ? 0. : smoothstep(.0, .10, min(e.x, e.y)) * nahAn; if (gNah < .001) return 1.; float z = c.z + bias, p = 1. / gr;
    return (texture2DCompare(t, c.xy, z) + texture2DCompare(t, c.xy + p * vec2(1.3, .5), z) + texture2DCompare(t, c.xy + p * vec2(-.5, 1.3), z) + texture2DCompare(t, c.xy + p * vec2(-1.3, -.5), z) + texture2DCompare(t, c.xy + p * vec2(.5, -1.3), z)) * .2; }\n`;
const key = s => {let h = 5381; for (let i = 0; i < s.length; i++) h = (h * 33 ^ s.charCodeAt(i)) >>> 0; return h.toString(36) + s.length;};
// mat({color, roughness, metalness, …}, {farbe, rau, norm, glut, kopf, uni, glanz}): farbe ändert diffuseColor.rgb, rau roughnessFactor, norm normal, glut totalEmissiveRadiance. aLicht: Netz hat je Instanz ein Attribut aL (0…1), im Shader als vL.
export function mat(o = {}, {farbe = '', rau = '', norm = '', glut = '', kopf = '', uni = {}, aLicht = false, art = THREE.MeshStandardMaterial} = {}) {const m = new art({metalness: 0, roughness: .7, ...o});
  m.onBeforeCompile = s => {Object.assign(s.uniforms, NAH, uni); s.vertexShader = `varying vec3 vW, vO; varying float vI;${aLicht ? 'attribute float aL; varying float vL;' : ''}\n` + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 wq = vec4(transformed, 1.); vO = transformed; vI = 0.; ${aLicht ? 'vL = aL;' : ''}
      #ifdef USE_INSTANCING
        wq = instanceMatrix * wq; vI = fract(dot(instanceMatrix[3].xyz, vec3(3.17, 5.31, 0.)));
      #endif
      vW = (modelMatrix * wq).xyz;`);
    s.fragmentShader = RAUSCH + (aLicht ? 'varying float vL;\n' : '') + kopf + s.fragmentShader.replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>\n#ifdef USE_SHADOWMAP\n' + NAHF + '#endif\n').replace('#include <color_fragment>', '#include <color_fragment>\n{' + farbe + '}').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n{' + rau + '}')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{' + norm + '}').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{' + glut + '}').replace('#include <lights_fragment_begin>', LICHTNAH);
    if (m.userData.shader) m.userData.shader(s);};
  const k = 'saal' + key(farbe + '|' + rau + '|' + norm + '|' + glut + '|' + kopf + '|' + aLicht); m.customProgramCacheKey = () => k; return m;}
export const glueh = (c, k = 1, o = {}) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), ...o});
// Glas: dünne Scheibe mit Spiegelung der Umgebung, an streifenden Flächen dichter
export const glas = (o = {}) => {const m = new THREE.MeshStandardMaterial({color: '#dfeaee', roughness: .04, metalness: 0, transparent: true, opacity: .10, depthWrite: false, envMapIntensity: 1.5, side: THREE.DoubleSide, ...o}); m.onBeforeCompile = s => {s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `float fr = pow(1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), 3.); diffuseColor.a = clamp(diffuseColor.a + fr * .55, 0., 1.);\n#include <opaque_fragment>`);}; m.customProgramCacheKey = () => 'glas'; return m;};
export const EICHE = {farbe: `float g = ns(vec3(vW.xy * 9., vW.z * 1.3) + vI * 31.) * .6 + ns(vec3(vW.xy * 38., vW.z * 2.) + vI * 17.) * .4; diffuseColor.rgb *= .70 + .55 * g; diffuseColor.rgb *= .86 + .28 * vI;`};
const TEPP = {farbe: 'diffuseColor.rgb *= .74 + .26 * ns(vec3(vW.x * .8 + vW.y * .6, vW.y * .8 - vW.x * .6, vW.z) * 113.) + .24 * ns(vec3(vW.x * .3 - vW.y * .95, vW.y * .3 + vW.x * .95, vW.z + 3.) * 231.);'}; const M = {};
// Fertige Stoffe, je einmal vorhanden: eiche, stein, teppich, stahl, chrom, dunkel, schwarz, papier, leder, messing, bunt (Vertex-Farben)
export const stoff = k => M[k] ||= ({eiche: () => mat({color: '#7f6146', roughness: .5}, EICHE), teppich: () => mat({color: '#565c63', roughness: .95}, TEPP), stahl: () => mat({color: '#b9bcbe', roughness: .28, metalness: .9}), chrom: () => mat({color: '#d5d9dc', roughness: .16, metalness: .95}), dunkel: () => mat({color: '#34383d', roughness: .45, metalness: .3}), schwarz: () => mat({color: '#121417', roughness: .35, metalness: .3}),
  papier: () => mat({color: '#d8d5cd', roughness: .85}), leder: () => mat({color: '#4a3a2e', roughness: .48}, {farbe: 'diffuseColor.rgb *= .86 + .28 * fb(vW * 14.);'}), messing: () => mat({color: '#b89455', roughness: .3, metalness: .9}), putz: () => mat({color: '#9b9c9b', roughness: .7}), bunt: () => mat({vertexColors: true, roughness: .55}), buntM: () => mat({vertexColors: true, roughness: .38, metalness: .45, envMapIntensity: 1.2}), haut: () => mat({vertexColors: true, roughness: .8})})[k]();

// ---------- Flächen und Teile ----------
export function gitter(nu, nv, f) {const P = [], U = [], I = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {const p = f(i / nu, j / nv); P.push(p.x, p.y, p.z); U.push(i / nu, j / nv);} const w = nu + 1; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {const a = j * w + i; I.push(a, a + 1, a + w + 1, a, a + w + 1, a + w);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g;}
export const wand = (r, a, b, z0, z1, n = 60) => gitter(n, 1, (u, v) => pol(r, a + (b - a) * u, z0 + (z1 - z0) * v));                    // schaut zum Ursprung
export const ring = (r0, r1, a, b, z0, z1 = z0, n = 60) => gitter(n, 1, (u, v) => pol(r0 + (r1 - r0) * v, a + (b - a) * u, z0 + (z1 - z0) * v));   // schaut nach oben
export const L = (p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) => new THREE.Matrix4().compose(V(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r, 'ZYX')), V(...(Array.isArray(s) ? s : [s, s, s])));
export const kiste = (s, p = [0, 0, 0], r = .01, rot = [0, 0, 0], seg = 2) => (r ? new RoundedBoxGeometry(...s, seg, Math.min(r, ...s.map(x => x / 2.02))) : new THREE.BoxGeometry(...s)).applyMatrix4(L(p, rot));
export const zyl = (r1, r2, h, p = [0, 0, 0], seg = 20, rot = [0, 0, 0]) => new THREE.CylinderGeometry(r2, r1, h, seg).rotateX(PI / 2).applyMatrix4(L(p, rot));   // r1 unten
export const kugel = (r, p = [0, 0, 0], s = [1, 1, 1], seg = 20) => new THREE.SphereGeometry(r, seg, Math.round(seg * .7)).applyMatrix4(L(p, [0, 0, 0], s));
export const dreh = (pts, p = [0, 0, 0], seg = 40) => new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(...q)), seg).rotateX(PI / 2).applyMatrix4(L(p));   // Umriss [Radius, Höhe] von unten nach oben
export const rohr = (P, r, n = 16, seg = 6) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map(p => p.isVector3 ? p : V(...p))), n, r, seg);
const nackt = (x, behalten) => {const y = x.index ? x.toNonIndexed() : x.clone(); for (const k of Object.keys(y.attributes)) if (!behalten.includes(k)) y.deleteAttribute(k); return y;};
export const bunt = (g, c) => {g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, A = new Float32Array(n * 3), k = new THREE.Color(c).toArray(); for (let i = 0; i < n; i++) A.set(k, i * 3); g.setAttribute('color', new THREE.BufferAttribute(A, 3)); return g;};
export const eins = T => mergeVertices(mergeGeometries(T.map(x => nackt(x, ['position', 'normal', 'color'])), false), 1e-5);
export function setz(S, g, m, {wirft = true, faengt = true, seite, uv = false, reihe = 0} = {}) {if (Array.isArray(g)) g = mergeGeometries(g.map(x => nackt(x, uv ? ['position', 'normal', 'uv', 'color'] : ['position', 'normal', 'color'])), false); if (seite) m.side = seite; const o = new THREE.Mesh(g, m); o.castShadow = wirft; o.receiveShadow = faengt; o.renderOrder = reihe; S.add(o); return o;}
export function viele(S, g, m, A, C, o = {}) {const n = Array.isArray(A) ? A.length : A, x = new THREE.InstancedMesh(g, m, n); if (Array.isArray(A)) A.forEach((a, i) => {x.setMatrixAt(i, a); if (C) x.setColorAt(i, C[i]);}); else {x.count = 0; if (C) x.setColorAt(0, new THREE.Color());} x.frustumCulled = false; x.castShadow = o.wirft ?? true; x.receiveShadow = o.faengt ?? true; x.renderOrder = o.reihe || 0; S.add(x); return x;}
export const NORM = '"Inter Tight"', TEXT = 'Poppins';
// Bemalte Fläche: leinwand(b, h in m, px je m, malen(g, W, H)) → Textur mit .neu(malen)
export function leinwand(w, h, px, malen) {const c = document.createElement('canvas'); c.width = Math.round(w * px); c.height = Math.round(h * px); const g = c.getContext('2d', {willReadFrequently: true}), t = new THREE.Texture(null); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; t.neu = f => {g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, c.width, c.height); g.fillStyle = 'rgba(0,0,0,.004)'; g.fillRect(0, 0, c.width, c.height); f(g, c.width, c.height); t.image = g.getImageData(0, 0, c.width, c.height); t.needsUpdate = true;}; t.neu(malen || (() => {})); return t;}   // Der leere Grund hat 1/255 Deckkraft: Ganz leere Kacheln wurden auf dem Mietrechner (RTX 4090, Linux) in den verkleinerten Stufen der Textur pink (25.12.2026)
export const schirm = (w, h, malen, px, {glut = 1, durch = true} = {}) => {const t = leinwand(w, h, px, malen); return new THREE.MeshBasicMaterial({map: t, transparent: durch, color: new THREE.Color(glut, glut, glut), depthWrite: !durch});};
export const halton = (i, b) => {let f = 1, r = 0; while (i > 0) {f /= b; r += f * (i % b); i = Math.floor(i / b);} return r;};
