// Körper auf der Platte (Reichstag, Münzen): gemeinsames Licht mit Sonne, Himmel, Goldschein von unten und Schattenkarte
import * as THREE from 'three'; import {R, V} from './mathe.js'; import {u, r, LUFT} from './erde.js';
export const dinge = new THREE.Scene(), SK = new THREE.WebGLRenderTarget(1536, 1536, {type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter}), sonnenkamera = new THREE.OrthographicCamera(-.13, .13, .13, -.13, .05, 1.2);
u.sk.value = SK.texture;
export const licht = {sonne: u.sonne, auge: u.auge, sk: u.sk, skM: u.skM, skAn: u.skAn, saeule: u.saeule};
export const LICHT = `${LUFT} uniform vec3 sonne, auge; uniform sampler2D sk; uniform mat4 skM; uniform float skAn;
  float schatten(vec3 p, vec3 n){ if (skAn < .5) return 1.; vec4 q = skM * vec4(p + n * .0006, 1.); vec3 z = q.xyz * .5 + .5; return textureLod(sk, z.xy, 0.).r < z.z - .0012 ? 0. : 1.; }
  vec3 beleuchte(vec3 al, vec3 n, vec3 p, float ao, float sch){ vec3 hoch = normalize(p); float mu = dot(hoch, sonne), a = .5 + .5 * dot(n, hoch); vec3 so = 3. * sonnenfarbe(mu); return ausgleich(mu) * al * (so * max(dot(n, sonne), 0.) * sch + himmel(mu) * (.55 + 1.1 * a) * ao * 1.35 + so * max(mu, 0.) * vec3(.62, .46, .24) * (1. - a) * .42 * ao); }`;
const tiefe = new THREE.ShaderMaterial({vertexShader: 'varying float z; void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); z = gl_Position.z * .5 + .5; }', fragmentShader: 'precision highp float; varying float z; void main(){ gl_FragColor = vec4(z, 0., 0., 1.); }', side: THREE.DoubleSide});
// Schattenkarte um einen Ort, die Sonne wackelt je Teilbild, dadurch werden die Schatten weich
export function schattenkarte(was, mitte, wx, wy) {
  const s = u.sonne.value, a = V(-s.y, s.x, 0).normalize(), b = V().crossVectors(s, a), d = s.clone().addScaledVector(a, wx * .02).addScaledVector(b, wy * .02).normalize(); sonnenkamera.position.copy(mitte).addScaledVector(d, .6); sonnenkamera.up.copy(b); sonnenkamera.lookAt(mitte); sonnenkamera.updateMatrixWorld(); sonnenkamera.updateProjectionMatrix(); u.skM.value.multiplyMatrices(sonnenkamera.projectionMatrix, sonnenkamera.matrixWorldInverse);
  const alt = was.overrideMaterial; was.overrideMaterial = tiefe; r.setRenderTarget(SK); r.setClearColor(0xffffff, 1); r.clear(); r.render(was, sonnenkamera); was.overrideMaterial = alt;}
