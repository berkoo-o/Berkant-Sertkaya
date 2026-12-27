// Stiltest 3 „Zeitlupenlabor“: Zeitlauf (Zeitlupe ↔ Echtzeit), Flugbahn, Funken mit Schwung und Aufprall, Papierfetzen, Feuerwerk am Himmel. Alles ist eine Funktion der Zeit.
import * as THREE from 'three';
import {PI, V} from '../zeichen3/src/bau.js';
import {SCHNUR, DUESE} from './feuerwerk_3_zeitlupe_rakete.js';
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, mi = (a, b, k) => a + (b - a) * k;
let sd = 4242; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647, zw = (a, b) => a + (b - a) * rnd(), nv = () => {const a = rnd() * 2 * PI, z = zw(-1, 1), r = Math.sqrt(1 - z * z); return [Math.cos(a) * r, Math.sin(a) * r, z];}, gs = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(2 * PI * rnd());

// ---------- Zeitlauf: ZUEND = Sekunde im Clip, tau = Weltzeit seit der Zündung ----------
export const ZUEND = 1.2, ENDE = 4, PLATZ = 2.04;
export const tempo = t => t < 1.2 ? mi(.30, .036, ss(1.04, 1.2, t)) : t < 2.02 ? .036 : t < 3.26 ? mi(.036, .62, Math.pow(ss(2.02, 2.36, t), 1.5)) : mi(.62, .40, ss(3.26, 3.42, t));
const TAB = new Float64Array(6001); for (let i = 1; i <= 6000; i++) TAB[i] = TAB[i - 1] + tempo((i - .5) / 1000 - 1) / 1000;   // von −1 bis 5 s
const roh = t => {const f = cl((t + 1) * 1000, 0, 5999.99), i = f | 0; return TAB[i] + (TAB[i + 1] - TAB[i]) * (f - i);}, T0 = roh(ZUEND); export const tau = t => roh(t) - T0;
const A1 = 110, TA = .35, H1 = .5 * A1 * TA * TA, V1 = A1 * TA, A2 = 8;
export const steig = u => u <= 0 ? 0 : u < TA ? .5 * A1 * u * u : H1 + V1 * (u - TA) + .5 * A2 * (u - TA) ** 2, steigV = u => u <= 0 ? 0 : u < TA ? A1 * u : V1 + A2 * (u - TA);
export const TB = tau(3.28), HB = DUESE + steig(TB) + .07;     // Zerleger: Weltzeit und Höhe
const L0 = tau(0); export const brand = u => cl(.02 + .98 * (u - L0) / -L0);   // abgebrannter Anteil der Zündschnur
export const spitze = u => SCHNUR.getPointAt(cl(1 - brand(u), .001, 1)).add(V(0, 0, DUESE));
export const flacker = u => .86 + .10 * Math.sin(u * 310) + .07 * Math.sin(u * 523 + 1) + .05 * Math.sin(u * 911 + 2);

// ---------- Leuchtspuren: Kapseln zwischen zwei Punkten, addierend ----------
export const LINSE = {uD: {value: .3}, uB: {value: .002}, uN: {value: 24}, uP: {value: .001}, uVor: {value: new THREE.Matrix4()}};     // Schärfe, Linsenradius, Teilbilder, Bildpunktgröße bei 1 m
export class Spuren {
  constructor(n) {this.n = n; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const at = (k, s) => {const a = new THREE.InstancedBufferAttribute(new Float32Array(n * s), s); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a;}; this.A = at('pa', 4); this.B = at('pb', 4); this.C = at('fa', 3); this.i = 0;
    this.o = new THREE.Mesh(g, new THREE.ShaderMaterial({uniforms: LINSE, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, side: THREE.DoubleSide, vertexShader: `attribute vec4 pa, pb; attribute vec3 fa; uniform float uD, uB, uN, uP; uniform mat4 uVor; varying vec2 q; varying float L, m; varying vec3 c; varying float eB;
      void main(){ vec4 a = viewMatrix * vec4(pa.xyz, 1.), b = viewMatrix * (pb.w < 0. ? vec4(pb.xyz, 1.) : uVor * vec4(pb.xyz, 1.)); float nah = .018; if (a.z > -nah && b.z > -nah) { gl_Position = vec4(2., 2., 2., 1.); return; } if (a.z > -nah) a = mix(b, a, (b.z + nah) / (b.z - a.z)); if (b.z > -nah) b = mix(a, b, (a.z + nah) / (a.z - b.z));
        vec2 d = b.xy / -b.z - a.xy / -a.z; float l = length(d); vec2 r = l > 1e-7 ? d / l : vec2(1., 0.), n = vec2(-r.y, r.x); vec4 p = mix(a, b, position.x); float z = -p.z, w0 = pa.w, un = uB * abs(z - uD) / uD * 1.5 / sqrt(uN), px = uP * z * .75, w = sqrt(w0 * w0 + un * un + px * px);
        float lang = distance(a.xyz, b.xyz) / w; c = fa * (w0 * w0 / (w * w)) * mix(1., w / w0, clamp(lang * .5, 0., 1.)); eB = abs(pb.w); L = l * z / w; q = vec2(mix(-1., L + 1., position.x), position.y); m = position.x; p.xy += r * (position.x * 2. - 1.) * w + n * position.y * w; gl_Position = projectionMatrix * p; }`,
      fragmentShader: 'varying vec2 q; varying float L, m, eB; varying vec3 c; void main(){ float x = q.x < 0. ? q.x : max(0., q.x - L), r = x * x + q.y * q.y; if (r > 1.) discard; float k = clamp(q.x / max(L, 1e-3), 0., 1.); gl_FragColor = vec4(c * pow(1. - r, 1.35) * mix(1., eB, pow(k, .55)), 1.); }'})); this.o.frustumCulled = false; this.o.renderOrder = 6;}
  neu() {this.i = 0;}
  // von (hell) nach (Schweif, Helligkeit × eb), halbe Breite w, Farbe
  setze(ax, ay, az, bx, by, bz, w, r, g, b, eb = .12) {const i = this.i; if (i >= this.n) return; this.A.setXYZW(i, ax, ay, az, w); this.B.setXYZW(i, bx, by, bz, eb); this.C.setXYZ(i, r, g, b); this.i++;}
  fertig() {this.o.geometry.instanceCount = this.i; for (const a of [this.A, this.B, this.C]) {a.clearUpdateRanges(); a.addUpdateRange(0, Math.max(1, this.i) * a.itemSize); a.needsUpdate = true;}}}

// ---------- Flug eines Funkens: Schwung, Luftwiderstand, Schwerkraft, Aufprall am Boden ----------
const G = 9.81, bodenZ = (x, y, r) => (x * x + y * y < .00204 ? .0078 : 0) + r;
const ort = (s, u, o) => {const e = (1 - Math.exp(-s.k * u)) / s.k; o[0] = s.p[0] + s.v[0] * e; o[1] = s.p[1] + s.v[1] * e; o[2] = s.p[2] + (s.v[2] + G / s.k) * e - G * u / s.k; return o;};
function bahn(p, v, k, t0, life, r, federn = .35, reib = .72, max = 5) {const S = []; let t = 0; const o = [0, 0, 0]; for (let j = 0; j <= max; j++) {const s = {t: t0 + t, p, v, k}; S.push(s); if (p[2] > 4 && v[2] > -30) break; let u = 0, hit = -1; const st = .0006; while (t + u < life) {u += u < .05 ? st : st * 4; ort(s, u, o); if (o[2] < bodenZ(o[0], o[1], r)) {hit = u; break;}} if (hit < 0) break; ort(s, Math.max(0, hit - st * .5), o); const e = Math.exp(-k * hit), w = [v[0] * e, v[1] * e, (v[2] + G / k) * e - G / k]; t += hit; p = [o[0], o[1], bodenZ(o[0], o[1], r) + .0001]; const f = -w[2] * federn * zw(.5, 1.3), q = Math.hypot(w[0], w[1]) * .25 + .15; v = [w[0] * reib + gs() * q * .5, w[1] * reib + gs() * q * .5, Math.max(f, .02)];} return S;}
const wo = (S, t, o) => {let s = S[0]; for (let i = S.length - 1; i > 0; i--) if (t >= S[i].t) {s = S[i]; break;} return ort(s, Math.max(0, t - s.t), o);};
// Farbe nach Alter (0 frisch … 1 verglüht)
const glut = (a, k, o) => {const h = 1 - a; o[0] = k * (10 * Math.pow(h, .8) + .5); o[1] = k * (5.2 * Math.pow(h, 1.8) + .07); o[2] = k * (2.0 * Math.pow(h, 3.6) + .003); return o;};

export function funkenbau() {
  const F = [];      // {t0, l, S, w, k(Helligkeit), aeste}
  const zweige = (f, n, v, w) => {const o = [0, 0, 0]; wo(f.S, f.t0 + f.l, o); for (let i = 0; i < n; i++) {const d = nv(), q = v * zw(.5, 1.1), l = zw(.010, .030); F.push({t0: f.t0 + f.l, l, S: [{t: f.t0 + f.l, p: [...o], v: d.map(x => x * q), k: 30}], w, k: 1.1, kurz: .45});}};
  // Zündschnur: feine Funken aus dem brennenden Ende
  for (let i = 0; i < 1500; i++) {const e = L0 - .30 + (-L0 + .30) * (i + rnd()) / 1500, p = spitze(e), r = cl(1 - brand(e), .01, 1), d = SCHNUR.getTangentAt(r), n = nv(), q = zw(.9, 4.2) * (rnd() < .12 ? 1.5 : 1), v = V(d.x + n[0] * .85, d.y + n[1] * .85, d.z + n[2] * .85).normalize().multiplyScalar(q), l = zw(.035, .15) * (rnd() < .18 ? 2.0 : 1), f = {t0: e, l, w: zw(.00014, .00036), k: zw(.8, 1.7), S: bahn(p.toArray(), v.toArray(), zw(7, 14), e, l, .0004)}; F.push(f); if (rnd() < .30) zweige(f, 4 + (rnd() * 3 | 0), 1.7, .00017);}
  // Zündung in der Zeitlupe: harter Strahl nach unten, prallt vom Stahl ab und fächert auf
  for (let i = 0; i < 3400; i++) {const e = Math.pow(rnd(), 1.4) * .052, z = DUESE + steig(e) + .001, wi = rnd() * 2 * PI, seit = i < 2300, el = seit ? zw(.10, .62) : zw(1.05, 1.55), q = seit ? zw(3.0, 17) * (rnd() < .35 ? .45 : 1) : zw(5, 19), c = Math.cos(el) * q, l = zw(.05, .34), r0 = seit ? .011 : .003, v = [Math.cos(wi) * c, Math.sin(wi) * c, seit ? Math.sin(el - .42) * q * .9 : -Math.sin(el) * q];
    const f = {t0: e, l, w: zw(.00010, .00030) * (rnd() < .10 ? 2.1 : 1), k: zw(1.0, 2.4), S: bahn([Math.cos(wi) * r0, Math.sin(wi) * r0, z], v, zw(3.5, 11), e, l, .0005)}; F.push(f); if (rnd() < .10) {f.l = zw(.006, .030); zweige(f, 5 + (rnd() * 4 | 0), 3.2, .00020);}}
  // Glühende Schlacketropfen
  for (let i = 0; i < 60; i++) {const e = rnd() * .02, wi = rnd() * 2 * PI, q = zw(1.4, 5.5), el = zw(-.5, .35), l = zw(.12, .5), r = zw(.0008, .0016); F.push({t0: e, l, w: r, k: .8, S: bahn([Math.cos(wi) * .010, Math.sin(wi) * .010, DUESE], [Math.cos(wi) * Math.cos(el) * q, Math.sin(wi) * Math.cos(el) * q, Math.sin(el) * q], zw(1.5, 4), e, l, r, .42, .8), kurz: .5});}
  // Flug: Funkenregen hinter dem Treibsatz
  for (let i = 0; i < 11000; i++) {const e = .045 + (TB - .045) * Math.pow((i + rnd()) / 11000, .92), z = DUESE + steig(e), vv = steigV(e), a = zw(3, 30), w = rnd() * 2 * PI, s = Math.pow(rnd(), 1.9) * 5.5 + .1, l = zw(.16, .60) * (rnd() < .2 ? 1.6 : 1); F.push({t0: e, l, w: zw(.0005, .0013) * (rnd() < .06 ? 2.0 : 1), k: zw(.7, 1.9), flug: 1, S: bahn([Math.cos(w) * .004, Math.sin(w) * .004, z], [Math.cos(w) * s, Math.sin(w) * s, vv * .82 - a], zw(2.2, 6), e, l, .001)});}
  F.sort((a, b) => a.t0 - b.t0); const a = [0, 0, 0], b = [0, 0, 0], c = [0, 0, 0];
  // t = Weltzeit, d = Belichtung eines Teilschritts (Weltzeit), s0 = Mindestlänge des Schweifs in Sekunden, dick = Breite × dick
  return (P, t, d, s0, dick = 1, hell = 1) => {for (const f of F) {if (f.t0 > t) break; const u = t - f.t0; if (u >= f.l) continue; const sw = Math.max(d, s0 * (f.kurz || 1)); wo(f.S, t, a); wo(f.S, Math.max(f.t0, t - sw), b); const al = u / f.l; glut(Math.pow(al, .85), f.k * hell * (1 - ss(.82, 1, al)), c); const m = [0, 0, 0];
    // Schweif über einem Aufprall in zwei Stücke teilen, damit er nicht abkürzt
    let kn = null; for (let i = f.S.length - 1; i > 0; i--) if (f.S[i].t < t && f.S[i].t > t - sw) {kn = f.S[i]; break;} if (kn) {const q = (t - kn.t) / sw; P.setze(a[0], a[1], a[2], kn.p[0], kn.p[1], kn.p[2], f.w * dick, c[0], c[1], c[2], 1 - .88 * q); P.setze(kn.p[0], kn.p[1], kn.p[2], b[0], b[1], b[2], f.w * dick, c[0] * (1 - .88 * q), c[1] * (1 - .88 * q), c[2] * (1 - .88 * q), .12 / (1 - .88 * q));} else P.setze(a[0], a[1], a[2], b[0], b[1], b[2], f.w * dick, c[0], c[1], c[2]);}};}

// ---------- Papierfetzen der Düsenkappe ----------
export function fetzen(n = 74) {
  const geo = new THREE.PlaneGeometry(1, 1, 7, 4), p = geo.attributes.position; for (let i = 0; i < p.count; i++) {const x = p.getX(i), y = p.getY(i), k = Math.abs(x) > .49 || Math.abs(y) > .49; p.setXYZ(i, x + (k ? Math.sin(i * 7.3) * .11 : 0), y + (k ? Math.sin(i * 4.1) * .14 : 0), .22 * (x * x * 2 - .25) + .10 * Math.sin(y * 5));} geo.computeVertexNormals();
  const o = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({side: THREE.DoubleSide, roughness: .75}), n), K = [], C = ['#f1ece0', '#f1ece0', '#b98f5b', '#e4530c', '#16264c'], E = []; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; for (let i = 0; i < n; i++) {o.setColorAt(i, new THREE.Color(C[rnd() * C.length | 0])); let w = rnd() * 2 * PI; if (Math.abs(((w + PI / 2 + 3 * PI) % (2 * PI)) - PI) < .30) w += 1.2; const el = zw(-.35, .46), q = zw(2.2, 11); E.push(new THREE.Vector3(...nv())); K.push({S: bahn([Math.cos(w) * .012, Math.sin(w) * .012, DUESE - .001], [Math.cos(w) * Math.cos(el) * q, Math.sin(w) * Math.cos(el) * q, Math.sin(el) * q], zw(9, 24), .0004 + rnd() * .004, 3, .003, .2, .5, 3), t0: .0004, s: [zw(.0035, .0105), zw(.0028, .0068)], w: zw(25, 130) * (rnd() < .5 ? 1 : -1), f: rnd() * 6});}
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), a = [0, 0, 0]; return {o, stelle(t) {o.visible = t > .0004 && t < 1.2; if (!o.visible) return; K.forEach((k, i) => {const u = Math.max(0, t - k.S[0].t); wo(k.S, t, a); q.setFromAxisAngle(E[i], k.f + k.w * (1 - Math.exp(-u * 3)) / 3); const g = ss(0, .003, u); o.setMatrixAt(i, M.compose(V(a[0], a[1], Math.max(a[2], .0035)), q, V(k.s[0] * g + 1e-6, k.s[1] * g + 1e-6, k.s[0] * g + 1e-6)));}); o.instanceMatrix.needsUpdate = true;}};}

// ---------- Feuerwerk am Himmel: Sterne mit echter Flugbahn und Schweif, dazu die aufsteigenden Kometen ----------
const kugelV = (n, o = .06) => Array.from({length: n}, (_, i) => {const z = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - z * z), a = i * 2.39996; return [Math.cos(a) * r + gs() * o, Math.sin(a) * r + gs() * o, z + gs() * o];});
export function himmelsfeuer(ORT) {   // ORT = Kamera am Ende, von dort aus sind die Richtungen angegeben
  const B = [], az = (a, e, d) => {a *= PI / 180; e *= PI / 180; return [ORT[0] + Math.sin(a) * Math.cos(e) * d, ORT[1] + Math.cos(a) * Math.cos(e) * d, ORT[2] + Math.sin(e) * d];}, EIS = [2.2, 4.4, 9.0], GOLD = [10, 5.0, 1.3], ROT = [10, 1.6, .7], WEISS = [7.5, 7.0, 7.0];
  const t1 = tau(2.85), neu = (c, tb, v, k, n, f, l, w, o = {}) => B.push({c, tb, v, k, l, w, f, g: o.g ?? 6, sw: o.sw ?? .34, st: kugelV(n, o.str ?? .05).map(d => ({d, q: zw(.86, 1.06), h: zw(.6, 1.2), l: zw(.75, 1.1), innen: 0})), auf: o.auf, ...o});
  neu(az(-17, 33, 92), t1 - .42, 50, 1.9, 120, EIS, 1.7, .085); neu(az(17, 42, 118), t1 - .85, 52, 1.6, 130, GOLD, 2.4, .10, {sw: .55}); neu(az(-6, 56, 130), t1 + .16, 58, 1.9, 120, ROT, 1.7, .10); neu(az(22, 20, 150), t1 - .30, 48, 1.7, 90, EIS, 1.6, .12); neu(az(-23, 15, 170), t1 + .30, 46, 1.7, 90, GOLD, 1.8, .13, {auf: 1}); neu(az(9, 12, 210), t1 - .7, 50, 1.7, 80, WEISS, 1.7, .15); neu(az(5, 27, 190), t1 + .42, 52, 1.8, 90, EIS, 1.7, .14, {auf: 1});
  // unsere Rakete: goldene Chrysantheme mit orangem Rand
  const E = {c: [0, 0, HB], tb: TB, v: 25, k: 2.1, l: 1.5, w: .017, f: [8.4, 4.6, 1.35], g: 8, sw: .24, eigen: 1, st: kugelV(300, .045).map((d, i) => ({d, q: i % 4 === 0 ? zw(.45, .62) : zw(.90, 1.05), h: zw(.7, 1.3), l: zw(.8, 1.1), innen: i % 4 === 0 ? 1 : 0}))}; B.push(E);
  const o = [0, 0, 0], p = [0, 0, 0], ortS = (b, s, u, o) => {const e = (1 - Math.exp(-b.k * u)) / b.k * b.v * s.q; o[0] = b.c[0] + s.d[0] * e; o[1] = b.c[1] + s.d[1] * e; o[2] = b.c[2] + s.d[2] * e - b.g * .5 * u * u / (1 + .5 * b.k * u);};
  const setze = (P, t) => {for (const b of B) {const u = t - b.tb; if (u < 0) {if (b.auf && u > -1.1) {for (let j = 0; j < 9; j++) {const z = x => b.c[2] + 34 * x, a = u - j * .035, c = u - (j + 1) * .035, h = 1 - j / 9; P.setze(b.c[0] + a * 1.5, b.c[1], z(a), b.c[0] + c * 1.5, b.c[1], z(c), b.w * .8, 4 * h * h, 2.2 * h * h, .7 * h * h, -.8);}} continue;} if (u > b.l) continue;
      const N = b.eigen ? 9 : 7, sw = Math.min(b.sw, u * .85), a = u / b.l, hell = (1 + 2.2 * Math.exp(-u * 9)) * Math.pow(1 - cl(a), .9);
      for (const s of b.st) {const f = cl(1 - u / (b.l * s.l)); if (f <= 0) continue; const w = hell * s.h * Math.pow(f, .5) * (.82 + .18 * Math.sin(u * 60 * s.l + s.h * 40)); ortS(b, s, u, o); for (let j = 0; j < N; j++) {ortS(b, s, Math.max(0, u - sw * (j + 1) / N), p); const h = Math.pow(1 - j / N, 1.7) * w * (j ? .55 : 1), e = Math.pow(1 - (j + 1) / N, 1.7) / Math.pow(1 - j / N, 1.7), y = j / N, g = s.innen ? [6.5, 6.4, 6.6] : b.f; P.setze(o[0], o[1], o[2], p[0], p[1], p[2], b.w * (j ? .62 : 1), g[0] * h, g[1] * h * (1 - .45 * y), g[2] * h * (1 - .6 * y), -(e || .02)); o[0] = p[0]; o[1] = p[1]; o[2] = p[2];}}}};
  // Schein für Wolken: Ort und Stärke je Bukett
  const schein = t => B.map(b => {const u = t - b.tb; return {c: b.c, f: b.f, k: u < 0 ? 0 : (b.eigen ? 1.5 : 1) * (Math.exp(-u * 9) * .9 + .55 * Math.exp(-u * 1.6)) * ss(0, .012, u)};});
  return {setze, schein, n: B.length};}
