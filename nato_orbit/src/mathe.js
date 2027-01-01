import * as THREE from 'three';
export const Q = new URLSearchParams(location.search), W = +(Q.get('w') || 1080), H = Math.round(W * 16 / 9), R = 6.371, RAD = Math.PI / 180;
export const V = (...a) => new THREE.Vector3(...a), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, u) => a + (b - a) * u;
export const ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, s5 = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10);};
export const ort = (la, lo, r = 1) => V(Math.cos(la * RAD) * Math.cos(lo * RAD), Math.cos(la * RAD) * Math.sin(lo * RAD), Math.sin(la * RAD)).multiplyScalar(r);
export const stufen = (t, v, ...S) => {for (const [a, b, z] of S) v = mix(v, z, s5(a, b, t)); return v;}; // Wert v, der in [a, b] weich auf z übergeht
