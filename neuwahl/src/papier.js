// Papier-Baukasten für das Pop-up-Buch: Papiermaterial (Faser, Prägelinien, Druckmuster), Bögen aus mehreren Lagen, Klapphäuser mit echten Falzen
// Bogen-Koordinaten: x nach rechts, z = Höhe am Bogen (s), y = Tiefe (0 = vorderste Lage, T = Rückseite). z ist oben, Maße in Metern.
import * as THREE from 'three';
export const V = (...a) => new THREE.Vector3(...a);
export const F = {creme: '#f1e4ca', weiss: '#faf4e8', salbei: '#a7bf9c', salbeiD: '#77977a', moos: '#5d7f66', himmel: '#a5c9de', himmelD: '#6b9cba', honig: '#eabb5e', honigD: '#cc9138', schiefer: '#566c7e', schieferD: '#3e5161', apricot: '#efc39c', apricotD: '#dd9f6e', flieder: '#b7b4d6', fliederD: '#8683b3', rot: '#E01E2B', tk: '#17a69c', mint: '#cfe5dc', licht: '#ffd789', holz: '#c89b6c'};
export const zufall = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
const Zf = zufall(7);

// ---------- Faser: r = Helligkeit, g/b = Steigung (für die Prägung) ----------
function faser() {const N = 512, R = zufall(11), h = new Float32Array(N * N);
  for (const [z, k] of [[64, .30], [128, .30], [256, .22], [512, .28]]) {const g = Array.from({length: z * z}, R), sc = z / N; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {const u = x * sc, v = y * sc, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, G = (p, q) => g[(q % z) * z + p % z]; h[y * N + x] += k * ((G(i, j) * (1 - a) + G(i + 1, j) * a) * (1 - b) + (G(i, j + 1) * (1 - a) + G(i + 1, j + 1) * a) * b);}}
  for (let f = 0; f < 900; f++) {let x = R() * N, y = R() * N, w = R() * 6.28; const k = (R() - .4) * .34, L = 12 + R() * 34; for (let i = 0; i < L; i++) {w += (R() - .5) * .35; x += Math.cos(w); y += Math.sin(w); h[((y | 0) & 511) * N + ((x | 0) & 511)] += k * Math.sin(Math.PI * i / L);}}
  const d = new Uint8Array(N * N * 4), H = (x, y) => h[(y & 511) * N + (x & 511)]; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {const i = (y * N + x) * 4, c = v => Math.max(0, Math.min(255, v)); d[i] = c(H(x, y) * 255); d[i + 1] = c(128 + (H(x + 1, y) - H(x - 1, y)) * 150); d[i + 2] = c(128 + (H(x, y + 1) - H(x, y - 1)) * 150); d[i + 3] = 255;}
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;}
let FA;
// aP = (Muster, Glut). Muster: 1 Ziegel, 2 Quader, 3 Schindeln, 4 senkrechte Rillen, 5 Bretter, 6 feine Rillen, 7 Blattadern, 8 Buchblock, 9 Innenseite
export function papier(uG = {value: 1}, o = {}) {FA ||= faser(); const m = new THREE.MeshStandardMaterial({vertexColors: !o.map, roughness: .9, metalness: 0, ...o});
  m.onBeforeCompile = s => {s.uniforms.tF = {value: FA}; s.uniforms.uG = uG;
    s.vertexShader = (o.map ? '#define KARTE\n' : 'attribute vec2 aP;\n') + 'varying vec2 vP; varying vec3 vO; varying vec3 vNo;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vO = position; vNo = normal;
      #ifdef KARTE
      vP = vec2(0.);
      #else
      vP = aP;
      #endif`);
    s.fragmentShader = `varying vec2 vP; varying vec3 vO; varying vec3 vNo; uniform sampler2D tF; uniform float uG; uniform mat3 normalMatrix; vec3 gF = vec3(0.);
      float li(float d, float w){ float f = max(fwidth(d), .0005); return 1. - smoothstep(w - f * .5, w + f, abs(d)); }
      float ra(float x, float p){ return (fract(x / p + .5) - .5) * p; }\n` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      { vec3 an = abs(vNo); bool f = an.y > .6; vec2 q = f ? vO.xz : an.x > .6 ? vO.yz : vO.xy; vec3 fa = texture2D(tF, q * .30).rgb; vec2 gr = (fa.gb - .5) * 2.; vec3 fb = texture2D(tF, q * .083 + .37).rgb;
        gF = f ? vec3(gr.x, 0., gr.y) : an.x > .6 ? vec3(0., gr.x, gr.y) : vec3(gr, 0.); diffuseColor.rgb *= .90 + .12 * fa.r + .08 * fb.r;
        float p = vP.x, l = 0.; if (f && vNo.y < 0.) {
          if (p > .5 && p < 1.5) { float r = floor(q.y / .17); l = max(li(ra(q.y, .17), .010), li(ra(q.x + mod(r, 2.) * .19, .38), .008) ); l *= .20; }
          else if (p < 2.5 && p > 1.5) { float r = floor(q.y / .40 + .5); l = max(li(ra(q.y - .20, .40), .013), li(ra(q.x + mod(r, 2.) * .42, .84), .012)) * .24; }
          else if (p < 3.5 && p > 2.5) { float r = floor(q.y / .24); vec2 c = vec2(ra(q.x + mod(r, 2.) * .16, .32), q.y - (r + 1.) * .24 + .02); float dd = length(c * vec2(1., .95)) - .175; l = li(dd, .014) * .34 + smoothstep(.0, -.10, dd) * .05 + fract(r * .37 + floor((q.x + mod(r, 2.) * .16) / .32 + .5) * .61) * .10; }
          else if (p < 4.5 && p > 3.5) l = li(ra(q.x, .34), .012) * .26;
          else if (p < 5.5 && p > 4.5) l = li(ra(q.y, .21), .011) * .22;
          else if (p < 6.5 && p > 5.5) l = li(ra(q.x, .105), .016) * .26;
          else if (p < 7.5 && p > 6.5) l = (li(ra(q.x + q.y * .8, .22), .009) + li(ra(q.x - q.y * .8, .22), .009)) * .13; }
        if (f && vNo.y > 0. && p < 8.5) l = max(li(ra(q.x, .5), .007), li(ra(q.y, .5), .007)) * .09;
        if (p > 7.5 && p < 8.5) l = .12 + .30 * li(ra(vO.z, .055), .013) + .12 * li(ra(vO.z + .02, .13), .016);
        diffuseColor.rgb *= 1. - l; if (vP.y > 0.) diffuseColor.rgb = mix(vec3(.30, .40, .46), diffuseColor.rgb, clamp(uG, 0., 1.)); }`)
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n normal = normalize(normal - normalMatrix * gF * .30);')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = diffuseColor.rgb * vP.y * uG;');};
  m.customProgramCacheKey = () => 'papier' + (o.map ? 1 : 0); return m;}

// ---------- Formen ----------
export const poly = p => {const s = new THREE.Shape(); p.forEach(([x, z], i) => i ? s.lineTo(x, z) : s.moveTo(x, z)); s.closePath(); return s;};
export const rect = (x0, z0, x1, z1) => poly([[x0, z0], [x1, z0], [x1, z1], [x0, z1]]);
export const rrect = (x0, z0, x1, z1, r) => {const s = new THREE.Shape(); s.moveTo(x0 + r, z0); s.lineTo(x1 - r, z0); s.absarc(x1 - r, z0 + r, r, -Math.PI / 2, 0); s.lineTo(x1, z1 - r); s.absarc(x1 - r, z1 - r, r, 0, Math.PI / 2); s.lineTo(x0 + r, z1); s.absarc(x0 + r, z1 - r, r, Math.PI / 2, Math.PI); s.lineTo(x0, z0 + r); s.absarc(x0 + r, z0 + r, r, Math.PI, Math.PI * 1.5); s.closePath(); return s;};
export const bogen = (cx, z0, w, h) => {const s = new THREE.Shape(), r = w / 2; s.moveTo(cx - r, z0); s.lineTo(cx + r, z0); s.lineTo(cx + r, z0 + h - r); s.absarc(cx, z0 + h - r, r, 0, Math.PI, false); s.closePath(); return s;};
export const kreis = (cx, cz, r) => {const s = new THREE.Shape(); s.absarc(cx, cz, r, 0, Math.PI * 2, false); return s;};
export const mit = (s, ...l) => {s.holes.push(...l.flat()); return s;};
export const blob = (cx, cz, rx, rz, z = 7, k = .08, ph = 0, n = 44) => poly(Array.from({length: n}, (_, i) => {const a = i / n * 6.28318, r = 1 + k * Math.abs(Math.sin(a * z / 2 + ph)) - k / 2; return [cx + Math.cos(a) * rx * r, cz + Math.sin(a) * rz * r];}));
export const zahn = (x0, x1, z0, z1, n) => {const p = [[x0, z1]], b = (x1 - x0) / (2 * n - 1), m = (z0 + z1) / 2 + (z1 - z0) * .1; for (let i = 0; i < n; i++) {const a = x0 + 2 * i * b; if (i) p.push([a, m]); p.push([a, z0], [a + b, z0]); if (i < n - 1) p.push([a + b, m]);} p.push([x1, z1]); return poly(p.reverse());};
export const girlande = (x0, x1, z, tief, d) => {const o = [], u = [], n = 14; for (let i = 0; i <= n; i++) {const k = i / n, x = x0 + (x1 - x0) * k, c = z - tief * (1 - (2 * k - 1) ** 2), dd = d * (.45 + .75 * Math.sin(Math.PI * k)) * (1 + .22 * (i % 2)); o.push([x, c + dd * .4]); u.push([x, c - dd * .6]);} return poly([...u, ...o.reverse()]);};
export const stern = (cx, cz, R, r, n) => poly(Array.from({length: 2 * n}, (_, i) => {const a = Math.PI / 2 + i * Math.PI / n, q = i % 2 ? r : R; return [cx + Math.cos(a) * q, cz + Math.sin(a) * q];}));

// ---------- Druckbogen (ein gemeinsames Bild für alle Schriften und Zeichen einer Doppelseite) ----------
const AK = 150, AB = 2048; let ac, ag, ax, ay, ah, aM, DM;
// neuer Druckbogen (einer je Doppelseite, damit der Platz reicht); druckFertig() nach dem Bauen aufrufen
export function druckNeu() {ac = document.createElement('canvas'); ac.width = ac.height = AB; ag = ac.getContext('2d'); ax = ay = 4; ah = 0; aM = new Map(); DM = null;}
export function druckbild(key, w, h, malen) {if (aM.has(key)) return aM.get(key); const k = Math.min(AK, 1000 / Math.max(w, h)), W = Math.ceil(w * k), H = Math.ceil(h * k); if (ax + W + 4 > AB) {ax = 4; ay += ah + 6; ah = 0;} if (ay + H > AB) console.warn('[Druck] voll'); ag.save(); ag.translate(ax, ay); ag.beginPath(); ag.rect(0, 0, W, H); ag.clip(); malen(ag, W, H, k); ag.restore(); const r = [ax / AB, 1 - (ay + H) / AB, (ax + W) / AB, 1 - ay / AB]; ax += W + 6; ah = Math.max(ah, H); aM.set(key, r); return r;}
export const schrift = (text, farbe, {gew = 800, fam = 'Inter Tight', sperr = .04, gross = .92} = {}) => (g, W, H) => {let fs = H * gross; g.fillStyle = farbe; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const st = () => {g.font = `${gew} ${fs}px "${fam}"`; g.letterSpacing = `${sperr * fs}px`;}; st(); const b = g.measureText(text).width; if (b > W * .97) {fs *= W * .97 / b; st();} const m = g.measureText(text); g.fillText(text, W / 2 + sperr * fs / 2, H / 2 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);};
export const druckMat = () => {if (!DM) {const t = new THREE.CanvasTexture(ac); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 12; DM = new THREE.MeshStandardMaterial({map: t, alphaTest: .45, roughness: .85, metalness: 0});} return DM;};
export const druckFertig = () => {druckMat(); DM.map.needsUpdate = true;};

// ---------- Bogen aus Papierlagen ----------
export const T = .20, LAGE = {v: [.186, .010], 0: [.165, .028], 1: [.118, .026], 2: [.073, .026], 3: [.028, .028]};
const C = new THREE.Color(), INA = new THREE.Color('#eadcc2').toArray(), WEA = new THREE.Color('#fffaf0').toArray();
export class Blatt {constructor(off = 0, flach = false) {this.off = off; this.flach = flach; this.p = []; this.n = []; this.c = []; this.a = []; this.loch = []; this.dr = {p: [], n: [], u: []};}
  roh(g, farbe, muster = 0, glut = 0, ton = .03) {const P = g.attributes.position.array, N = g.attributes.normal.array, k = 1 + (Zf() - .5) * ton; C.set(farbe); const f = [C.r * k, C.g * k, C.b * k], inn = [0, 1, 2].map(i => f[i] * .30 + INA[i] * .70), ka = [0, 1, 2].map(i => f[i] * .55 + WEA[i] * .45);
    for (let i = 0; i < P.length; i++) this.p.push(P[i]), this.n.push(N[i]); for (let i = 1; i < N.length; i += 3) {const q = this.flach || glut || muster === 8 ? f : N[i] < -.6 ? f : N[i] > .6 ? inn : ka; this.c.push(q[0], q[1], q[2]); this.a.push(muster, glut);} return this;}
  // Lage: 0 = tragender Bogen, 1 bis 3 = aufgeklebte Lagen davor, 'v' = Pergament dahinter; oder [Rückseite y, Stärke]
  lage(form, l, farbe, {muster = 0, glut = 0, seg = 8, ton} = {}) {const [y, d] = Array.isArray(l) ? l : LAGE[l]; for (const s of Array.isArray(form) ? form : [form]) {const g = new THREE.ExtrudeGeometry(s, {depth: d, bevelEnabled: false, curveSegments: seg}); g.rotateX(Math.PI / 2); g.translate(0, y + this.off, 0); this.roh(g, farbe, muster, glut, ton);} return this;}
  wand(form, farbe, o) {form.holes.push(...this.loch); this.loch = []; return this.lage(form, 0, farbe, o);}
  fenster(cx, z0, w, h, {rund = false, rahmen = F.weiss, breit = .07, sp = [1, 2], bank = rahmen, licht = F.licht, glut = .55, sturz = null, d = .045} = {}) {const fo = (e, u = 0) => rund ? bogen(cx, z0 - u, w + 2 * e, h + u + e) : rect(cx - w / 2 - e, z0 - u, cx + w / 2 + e, z0 + h + e); this.loch.push(fo(0));
    this.lage(mit(fo(breit, breit), fo(-.012, -.012)), 1, rahmen); const [a, b] = sp, st = []; for (let i = 1; i <= a; i++) st.push(rect(cx - w / 2 + w * i / (a + 1) - d / 2, z0, cx - w / 2 + w * i / (a + 1) + d / 2, z0 + h - (rund && a > 1 ? w * .1 : .0))); const hh = rund ? h - w / 2 : h; for (let i = 1; i <= b; i++) {const z = z0 + hh * i / (rund ? b : b + 1); st.push(rect(cx - w / 2, z - d / 2, cx + w / 2, z + d / 2));} this.lage(st, [.143, .018], rahmen);
    if (bank) this.lage(rect(cx - w / 2 - breit - .06, z0 - breit - .06, cx + w / 2 + breit + .06, z0 - breit + .02), 2, bank); if (sturz) this.lage(rund ? poly([[cx - .07, z0 + h - .04], [cx + .07, z0 + h - .04], [cx + .11, z0 + h + .17], [cx - .11, z0 + h + .17]]) : rect(cx - w / 2 - breit - .05, z0 + h + breit - .02, cx + w / 2 + breit + .05, z0 + h + breit + .07), 2, sturz);
    this.lage(rect(cx - w / 2 - .05, z0 - .05, cx + w / 2 + .05, z0 + h + .05), 'v', licht, {glut, ton: .16}); return this;}
  druck(key, w, h, x, z, malen, {y = LAGE[2][0] - LAGE[2][1], hinten = false} = {}) {const [u0, v0, u1, v1] = druckbild(key, w, h, malen), e = .004, yy = (hinten ? T + e : y - e) + this.off, a = x - w / 2, b = x + w / 2, c = z - h / 2, d = z + h / 2, D = this.dr;
    const E = hinten ? [[a, d], [b, d], [b, c], [a, c]] : [[a, c], [b, c], [b, d], [a, d]], U = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]; for (const i of [0, 1, 2, 0, 2, 3]) {D.p.push(E[i][0], yy, E[i][1]); D.n.push(0, hinten ? 1 : -1, 0); D.u.push(...U[i]);} return this;}
  spiegel(L) {for (const [p, n] of [[this.p, this.n], [this.dr.p, this.dr.n]]) for (let i = 0; i < p.length; i += 9) {for (const j of [0, 3, 6]) {p[i + j] = L - p[i + j]; n[i + j] *= -1;} for (let k = 0; k < 3; k++) {[p[i + 3 + k], p[i + 6 + k]] = [p[i + 6 + k], p[i + 3 + k]]; [n[i + 3 + k], n[i + 6 + k]] = [n[i + 6 + k], n[i + 3 + k]];}} for (let i = 0; i < this.c.length; i += 9) for (let k = 0; k < 3; k++) [this.c[i + 3 + k], this.c[i + 6 + k]] = [this.c[i + 6 + k], this.c[i + 3 + k]]; return this;}
  netz(mat, ziel) {const g = new THREE.BufferGeometry(), A = (n, d, k) => g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(d), k)); A('position', this.p, 3); A('normal', this.n, 3); A('color', this.c, 3); A('aP', this.a, 2); const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; ziel.add(m);
    if (this.dr.p.length) {const d = new THREE.BufferGeometry(); d.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.dr.p), 3)); d.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(this.dr.n), 3)); d.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.dr.u), 2)); const e = new THREE.Mesh(d, druckMat()); e.receiveShadow = true; ziel.add(e);} return m;}}

// ---------- Klapphaus: parallele Bögen mit Falz am Boden, Seiten und Dächer als Klappen an den Bogenkanten ----------
// phi = Winkel zur Seite: 90° aufrecht, 0 = flach nach vorn. Klappen öffnen sich beim Zusammenlegen wie das Netz einer Schachtel nach außen und liegen am Ende in der Ebene ihres Bogens.
const HP = Math.PI / 2, Mx = new THREE.Matrix4();
export class Klapphaus {constructor(szene, x, y, z0 = .19) {this.g = new THREE.Group(); this.g.position.set(x, y, 0); szene.add(this.g); this.z0 = z0; this.E = []; this.uG = {value: 1}; this.mat = papier(this.uG);}
  bogen(dy, bau) {const g = new THREE.Group(), B = new Blatt(); g.position.y = dy; this.g.add(g); bau(B); B.netz(this.mat, g); const e = {g, dy, K: []}; this.E.push(e); return e;}
  // Falz von A nach B (x, s); außen liegt links der Laufrichtung. ruhe = Winkel nach hinten im aufrechten Zustand; um = true: Klappe legt sich beim Zusammenklappen auf die Rückseite (Turm)
  klappe(e, A, B, ruhe, bau, {spiegel = false, um = false} = {}) {const L = Math.hypot(B[0] - A[0], B[1] - A[1]), a = V((B[0] - A[0]) / L, 0, (B[1] - A[1]) / L), o = V(-a.z, 0, a.x), g = new THREE.Group(), b = new Blatt(-T); bau(b, L); if (spiegel) b.spiegel(L); g.matrixAutoUpdate = false; e.g.add(g); b.netz(this.mat, g); e.K.push({g, a, o, A, ruhe: ruhe * Math.PI / 180, um}); return this;}
  seiten(e, w, h, tief, bau) {this.klappe(e, [-w / 2, 0], [-w / 2, h], 90, b => bau(b, h, tief)); this.klappe(e, [w / 2, h], [w / 2, 0], 90, b => bau(b, h, tief), {spiegel: true}); return this;}
  stelle(phi) {let vor = 0; this.E.forEach((e, k) => {const p = Math.max(phi[k] ?? phi[phi.length - 1], vor); vor = p; const f = Math.min(1, p / HP), w = 1 - THREE.MathUtils.smoothstep(p, .22, 1.05); e.g.position.z = w * (this.z0 + k * (T + .045)); e.g.rotation.x = HP - p; e.phi = p;
    for (const q of e.K) {const r = q.um ? q.ruhe + (Math.PI - q.ruhe) * (1 - f) : q.ruhe * f, Z = q.o.clone().multiplyScalar(Math.cos(r)).add(V(0, Math.sin(r), 0)), Y = Z.clone().cross(q.a); Mx.makeBasis(q.a, Y, Z).setPosition(q.A[0], T, q.A[1]); q.g.matrix.copy(Mx); q.g.matrixWorldNeedsUpdate = true;}}); return this;}}
