// Kleine Helfer, die panzer.js braucht (aus nato_fahnen2/src/kern.js), ohne dessen Bühne
import * as THREE from 'three'; export {THREE};
export const PI = Math.PI, V = (...a) => new THREE.Vector3(...a), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mi = (a, b, u) => a + (b - a) * u, weich = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);};
export const std = o => new THREE.MeshStandardMaterial(o), scene = new THREE.Group(), tex = (w, h, f, a = 8) => {const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); f(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = a; return t;};
export const zufall = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
