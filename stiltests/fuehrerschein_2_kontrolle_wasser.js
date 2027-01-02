// Wasser als Höhenfeld: jeder Tropfen ist eine Kugelkappe mit unregelmäßigem Rand (bis zu drei verschmolzene Kreise), gezeichnet in Höhenkarten. Dazu die Brennlinien (Licht, das die Tropfen bündeln).
import * as THREE from 'three';
export const rng = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
export const HM = .029, HMH = .046;   // höchste Tropfen auf Karte und Haube
export const ziel = (w, h, typ, filter = THREE.LinearFilter, o = {}) => new THREE.WebGLRenderTarget(w, h, {format: THREE.RedFormat, type: typ, minFilter: filter, magFilter: filter, depthBuffer: false, generateMipmaps: false, ...o});
export class Tropfen {   // Liste → Höhenkarte
  constructor(max) {
    this.max = max; const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = ['iP', 'iQ', 'iR'].map(n => {const b = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); return b;});
    this.m = new THREE.ShaderMaterial({glslVersion: THREE.GLSL3, uniforms: {reg: {value: new THREE.Vector4()}}, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
      vertexShader: `in vec4 iP, iQ, iR; uniform vec4 reg; out vec2 q; out vec4 P, Q, R; void main(){ P = iP; Q = iQ; R = iR; q = position.xy * 2.5; vec2 w = iP.xy + q * iP.z; gl_Position = vec4((w - reg.xy) / reg.zw * 2. - 1., 0., 1.); }`,
      fragmentShader: `precision highp float; in vec2 q; in vec4 P, Q, R; out vec4 aus; float sx(float a, float b, float k){ float h = max(k - abs(a - b), 0.) / k; return max(a, b) + h * h * k * .25; }
        void main(){ vec2 p = q + .055 * sin(q.yx * 2.7 + Q.w) + .03 * sin(q.yx * 5.3 + Q.w * 2.1); float f = 1. - dot(p, p); vec2 a = p - Q.xy, b = p - R.xy; if (Q.z > 0.) f = sx(f, Q.z * Q.z - dot(a, a), .55); if (R.z > 0.) f = sx(f, R.z * R.z - dot(b, b), .45);
          if (f <= 0.) discard; float z0 = 1. / tan(P.w), h = (sqrt(f + z0 * z0) - z0) * P.z; aus = vec4(.05 * tanh(h / .05), 0., 0., 1.); }`});
    this.s = new THREE.Scene(); const me = new THREE.Mesh(g, this.m); me.frustumCulled = false; this.s.add(me); this.k = new THREE.Camera();}
  setze(L) {const [a, b, c] = this.a.map(x => x.array), n = Math.min(this.max, L.length); for (let i = 0; i < n; i++) {const d = L[i]; a.set([d.x, d.y, d.r, d.w], i * 4); b.set([...(d.b || [0, 0, 0]), d.s], i * 4); c.set([...(d.c || [0, 0, 0]), 0], i * 4);} this.g.instanceCount = n; this.a.forEach(x => x.needsUpdate = true);}
  male(r, rt, reg) {this.m.uniforms.reg.value.set(...reg); r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(this.s, this.k);}
}
const form = (z, r, gross) => {const d = {s: z() * 40}; if (r > gross && z() < .75) {const a = z() * 6.283, q = .45 + .5 * z(), e = .7 + .6 * z(); d.b = [e * Math.cos(a), e * Math.sin(a), q]; if (z() < .5) {const b = a + 1.6 + z() * 2.4, u = .35 + .4 * z(); d.c = [.9 * Math.cos(b), .9 * Math.sin(b), u];}} return d;};
// streut Tropfen ohne Überschneidung: n Versuche, Größe r0…r1 mit vielen kleinen; frei(x, y, r) sagt, ob die Stelle erlaubt ist
export function streue({n, r0, r1, hoch, reg, frei, keim, winkel, L = [], gross = .01}) {
  const z = rng(keim), Z = .08, key = (x, y) => Math.floor(x / Z) + ',' + Math.floor(y / Z), M = new Map(), ein = d => {const k = key(d.x, d.y); M.has(k) ? M.get(k).push(d) : M.set(k, [d]);}; L.forEach(ein);
  const gr = d => d.r * (d.b ? 1.45 : 1.04), R = Array.from({length: n}, () => {const u = z(); return (r0 ** -hoch + u * (r1 ** -hoch - r0 ** -hoch)) ** (-1 / hoch);}).sort((a, b) => b - a);
  for (const r of R) for (let v = 0; v < 6; v++) {const x = reg[0] + z() * reg[2], y = reg[1] + z() * reg[3], d = {x, y, r, w: winkel * (.82 + .3 * z()), ...form(z, r, gross)}, g = gr(d); if (!frei(x, y, g)) continue; let ok = true; const i0 = Math.floor(x / Z), j0 = Math.floor(y / Z), w = 2;
    for (let i = -w; i <= w && ok; i++) for (let j = -w; j <= w && ok; j++) for (const e of M.get(i0 + i + ',' + (j0 + j)) || []) if (Math.hypot(e.x - x, e.y - y) < gr(e) + g + .0006) {ok = false; break;} if (ok) {L.push(d); ein(d); break;}}
  return L;}
export class Brennlinien {   // Gitter aus Lichtstrahlen: trifft Wasser, wird gebrochen, landet verschoben auf der Karte; Helligkeit = alte Fläche / neue Fläche
  constructor(nx, ny) {const g = new THREE.PlaneGeometry(1, 1, nx, ny); g.deleteAttribute('normal');
    this.m = new THREE.ShaderMaterial({glslVersion: THREE.GLSL3, uniforms: {tW: {value: null}, reg: {value: new THREE.Vector4()}, L: {value: new THREE.Vector3()}, px: {value: 1}, e: {value: 1}}, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
      vertexShader: `precision highp float; precision highp sampler2D; uniform sampler2D tW; uniform vec4 reg; uniform vec3 L; uniform float e; out vec2 alt; float h(vec2 p){ vec2 u = (p - reg.xy) / reg.zw; return textureLod(tW, u, 0.).r * step(0., u.x) * step(u.x, 1.) * step(0., u.y) * step(u.y, 1.); }
        void main(){ vec2 p = reg.xy + uv * reg.zw; alt = p; vec3 l = normalize(vec3(p, 0.) - L); float T = ${HM.toFixed(4)} / -l.z, a = 0., b = T; vec3 o = vec3(p, 0.) - l * T; bool tr = false; for (int i = 1; i <= 26; i++) {float s = T * float(i) / 26.; vec3 x = o + l * s; if (x.z < h(x.xy) && !tr) {b = s; a = s - T / 26.; tr = true;}}
          vec2 q = p; if (tr) {for (int i = 0; i < 6; i++) {float m = (a + b) * .5; vec3 x = o + l * m; if (x.z < h(x.xy)) b = m; else a = m;} vec3 x = o + l * b; if (x.z > 1e-5) {vec3 n = normalize(vec3(h(x.xy - vec2(e, 0.)) - h(x.xy + vec2(e, 0.)), h(x.xy - vec2(0., e)) - h(x.xy + vec2(0., e)), 2. * e)); vec3 r = refract(l, n, .7502); q = x.xy + r.xy * (x.z / max(-r.z, .15));}}
          gl_Position = vec4((q - reg.xy) / reg.zw * 2. - 1., 0., 1.); }`,
      fragmentShader: `precision highp float; in vec2 alt; uniform float px; out vec4 aus; void main(){ vec2 a = dFdx(alt), b = dFdy(alt); aus = vec4(min(abs(a.x * b.y - a.y * b.x) / px, 40.), 0., 0., 1.); }`});
    this.s = new THREE.Scene(); const me = new THREE.Mesh(g, this.m); me.frustumCulled = false; this.s.add(me); this.k = new THREE.Camera();}
  male(r, rt, tex, reg, L, zelle) {const u = this.m.uniforms, [zx, zy, zw, zh] = zelle || [0, 0, rt.width, rt.height]; rt.viewport.set(zx, zy, zw, zh); rt.scissor.set(zx, zy, zw, zh); rt.scissorTest = !!zelle; u.tW.value = tex; u.reg.value.set(...reg); u.L.value.copy(L); u.px.value = reg[2] / zw * reg[3] / zh; u.e.value = 1.5 * reg[2] / tex.image.width; r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(this.s, this.k);}
}
