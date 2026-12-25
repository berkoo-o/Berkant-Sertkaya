// Bühne der Nachtfahrt: nasse Straße (Länge P, in sich geschlossen), Himmel, Wald, Regen, Lampen, unser Scheinwerfer, Belichtung (Mittel aus n Teilbildern) und Lichthof.
import * as THREE from 'three'; import {WIR, baumNadel} from './bau.js'; import {L as LEN} from './zeit.js';
export const W = 1080, H = 1920, P = 240, PI = Math.PI;
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);};
const halton = (i, b) => {let f = 1, r = 0; while (i > 0) {f /= b; r += f * (i % b); i = Math.floor(i / b);} return r;};
// Gelände: flach bis |x| = 12, dann Hügel (in y mit P geschlossen)
export const hoehe = (x, y) => {const s = sm(12, 46, Math.abs(x)), w = 2 * PI * y / P, k = Math.sign(x); return s * (6.2 + 2.6 * Math.sin(w * 3 + k * 1.3) + 1.6 * Math.sin(w * 7 + 2 + k));};
const G_HOEHE = `uniform float uP; float hoehe(vec2 p){ float s = smoothstep(12., 46., abs(p.x)), w = 6.2831853 * p.y / uP, k = sign(p.x); return s * (6.2 + 2.6 * sin(w * 3. + k * 1.3) + 1.6 * sin(w * 7. + 2. + k)); }\n`;
const G_N = `float h1(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
  float n2(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1,0)), f.x), mix(h1(i + vec2(0,1)), h1(i + vec2(1,1)), f.x), f.y); }\n`;

export class Werk {
  constructor(canvas) {
    const r = this.r = new THREE.WebGLRenderer({canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = THREE.NeutralToneMapping;
    this.S = new THREE.Scene(); this.S.fog = new THREE.Fog('#3a4c78', 14, 95); this.cam = new THREE.PerspectiveCamera(30, W / H, .3, 420); this.cam.up.set(0, 0, 1); this.ohneSpiegel = []; this.lampen = [];
    this._strasse(); this._himmel(); this._regen(); this._licht(); this._belichter();}

  // ---------- Straße ----------
  _strasse() {
    const k = 64, c = document.createElement('canvas'); c.width = 18 * k; c.height = P * k; const g = this.g = c.getContext('2d'); g.setTransform(k, 0, 0, -k, 9 * k, P * k); g.fillStyle = '#000'; g.fillRect(-9, 0, 18, P);
    g.fillStyle = '#f00'; g.fillRect(-3.85, 0, 7.7, P); g.fillStyle = '#ff0'; for (const x of [-3.55, 3.55]) g.fillRect(x - .065, 0, .13, P); for (let y = 1; y < P; y += 4) g.fillRect(-.065, y, .13, 1.9);
    const t = this.maske = new THREE.CanvasTexture(c); t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; this.RT = new THREE.WebGLRenderTarget(W * .75, H * .75, {type: THREE.HalfFloatType});
    const U = this.U = {tM: {value: t}, tR: {value: this.RT.texture}, tm: {value: new THREE.Matrix4()}, saat: {value: 0}, an: {value: 1}, zeit: {value: 0}, nass: {value: 1}, uP: {value: P}, uC: {value: V()}};
    const geo = new THREE.PlaneGeometry(150, 190, 75, 95), m = new THREE.MeshStandardMaterial({color: '#fff', roughness: 1, metalness: 0, envMapIntensity: .5});
    m.onBeforeCompile = s => {Object.assign(s.uniforms, U);
      s.vertexShader = 'varying vec3 vW;\n' + G_HOEHE + s.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 wo = (modelMatrix * vec4(position, 1.)).xyz; vec3 objectNormal = normalize(vec3(hoehe(wo.xy - vec2(.6, 0.)) - hoehe(wo.xy + vec2(.6, 0.)), hoehe(wo.xy - vec2(0., .6)) - hoehe(wo.xy + vec2(0., .6)), 1.2));').replace('#include <begin_vertex>', 'vec3 transformed = vec3(position.xy, hoehe(wo.xy)); vW = vec3(wo.xy, transformed.z);');
      s.fragmentShader = `varying vec3 vW; uniform sampler2D tM, tR; uniform mat4 tm; uniform float saat, an, zeit, nass, uP; uniform vec3 uC; float gStr, gPf, gRau; vec2 gN;\n` + G_N + `float fb(vec2 p){ return n2(p) * .5 + n2(p * 2.03 + 7.) * .27 + n2(p * 4.1 + 3.) * .15 + n2(p * 8.3) * .08; }
        vec2 ringe(vec2 p, float zelle){ vec2 q = p / zelle, i = floor(q), o = vec2(0.); for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) { vec2 c = i + vec2(float(a), float(b)); if (h1(c + 3.7) > .62) continue; vec2 m = c + .2 + .6 * vec2(h1(c), h1(c + 9.1)), d = q - m; float r = length(d), z = fract(h1(c + 5.3) + zeit * (1. + floor(h1(c + 2.2) * 2.) * .5)), R = z * .62; float w = sin((r - R) * 46.) * exp(-pow((r - R) * 13., 2.)) * (1. - z); o += d / max(r, .001) * w; } return o; }\n` + s.fragmentShader
        .replace('#include <map_fragment>', `{ vec2 q = vec2(vW.x, mod(vW.y, uP)); float drin = step(abs(q.x), 8.98); vec3 k = texture2D(tM, vec2((q.x + 9.) / 18., vW.y / uP)).rgb * drin; gStr = smoothstep(.35, .65, k.r); float ent = distance(vW, uC), nah = 1. - smoothstep(14., 34., ent);
            float ab = fb(q * 3.1), gelb = smoothstep(.35, .65, k.g) * smoothstep(.22, .42, ab + .14) * gStr; float gr = fb(q * 1.3 + 4.), pf = smoothstep(.44, .64, fb(q * vec2(.62, .34) + 11.)); gPf = pf * gStr;
            float korn = mix(.5, n2(q * 62.) * .6 + n2(q * 130.) * .4, nah); vec3 asp = mix(vec3(.036, .044, .062), vec3(.062, .071, .092), gr) * (.72 + .56 * korn); float flick = smoothstep(.60, .62, n2(q * vec2(.28, .13) + 3.)); asp *= 1. - .22 * flick; asp = mix(asp, asp * .55, pf);
            vec3 gras = mix(vec3(.030, .072, .040), vec3(.062, .125, .052), fb(q * 1.9)) * (.65 + .7 * mix(.5, n2(q * 23.), nah)), kies = vec3(.13, .125, .13) * (.6 + .8 * n2(q * 30.)); diffuseColor.rgb = mix(mix(gras, kies, smoothstep(.3, .7, k.b)), asp, gStr); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.72, .75, .80), gelb);
            gN = vec2(n2(q * 42.) - .5, n2(q * 42. + 31.) - .5) * mix(.085, .010, pf) * nah + vec2(n2(q * 3.) - .5, n2(q * 3. + 9.) - .5) * .022; gN += (ringe(q, .34) + ringe(q + 13.7, .21) * .7) * mix(.05, .17, pf) * nah * nass; gN *= gStr; gRau = mix(.93, mix(.46, .10, pf), gStr); }`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gRau;').replace('#include <normal_fragment_maps>', 'normal = normalize(normal + (viewMatrix * vec4(gN, 0., 0.)).xyz);')
        .replace('#include <emissivemap_fragment>', `{ vec4 p = tm * vec4(vW.x, vW.y, 0., 1.); vec2 u = p.xy / p.w; vec2 fc = gl_FragCoord.xy; float a = h1(fc * .137 + saat * 1.71), b = h1(fc * .091 + saat * 2.93 + 5.); vec2 j = vec2(cos(6.2832 * a), sin(6.2832 * a)) * sqrt(-2. * log(max(b, 1e-3))) * .5; float ra = mix(1., .16, smoothstep(0., .8, gPf)); u += gN * vec2(.20, .42) + j * ra * vec2(.0085, .050);
            float ct = clamp(dot(normalize(vViewPosition), normal), 0., 1.), F = .36 + .64 * pow(1. - ct, 4.); vec3 r = min(texture2D(tR, clamp(u, .002, .998)).rgb, vec3(9.)); totalEmissiveRadiance += r * F * mix(.80, 1.15, gPf) * gStr * an * mix(.45, 1., nass); }`);};
    this.boden = new THREE.Mesh(geo, m); this.boden.receiveShadow = true; this.boden.frustumCulled = false; this.S.add(this.boden);}
  strasseFertig() {this.maske.needsUpdate = true;}

  // ---------- Himmel, ferne Hügel, Wald ----------
  _himmel() {
    const F = this.fern = new THREE.Group(); this.S.add(F); let sd = 11; const rnd = this.rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647, zw = (a, b) => a + (b - a) * rnd(); this.UH = {abend: {value: 1}, hell: {value: 1}};
    F.add(new THREE.Mesh(new THREE.SphereGeometry(300, 48, 32), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, uniforms: this.UH, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 d; uniform float abend, hell;\n' + G_N + `float fb(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 6; i++) { s += a * n2(p); p = p * 2.03 + 3.1; a *= .5; } return s; }
      void main(){ vec3 v = normalize(d); float e = v.z, az = atan(v.x, v.y); vec3 c = mix(vec3(.115, .205, .44), vec3(.030, .070, .205), smoothstep(.10, .62, e)); c = mix(vec3(.36, .37, .56), c, smoothstep(.0, .20, e)); float gl = exp(-pow((az + .34) / .55, 2.)); c = mix(c, vec3(1.02, .50, .30), exp(-max(e, 0.) * 7.) * (.34 + .5 * gl) * abend); c = mix(c, vec3(.75, .36, .40), exp(-pow((e - .11) / .07, 2.)) * .35 * (.4 + gl) * abend);
        vec2 q = vec2(az * 3.2, e * 13. + az * .8); float w = smoothstep(.46, .78, fb(q + 2.)); vec3 wc = mix(vec3(.17, .22, .42), vec3(.80, .42, .40), exp(-max(e, 0.) * 8.) * (.35 + .65 * gl) * abend); c = mix(c, wc, w * .62); c = mix(c, vec3(.10, .12, .20), smoothstep(0., -.08, e)); gl_FragColor = vec4(c * hell, 1.); }`})));
    this.matH = []; for (const [y, h, c, s] of [[95, 13, '#2b3f63', 3], [150, 24, '#3d5279', 8]]) for (const k of [1, -1]) {
      const p = [[-260, -10]]; for (let x = -260; x <= 260; x += 1.5) p.push([x, h + Math.sin(x * .045 + s + k) * h * .22 + Math.sin(x * .11 + s * 2) * h * .09 + Math.abs(Math.sin(x * 1.9)) * .35]); p.push([260, -10]);
      const g = new THREE.ShapeGeometry(new THREE.Shape(p.map(q => new THREE.Vector2(...q)))); g.rotateX(PI / 2); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({color: c, side: THREE.DoubleSide, fog: false})); m.userData.c = new THREE.Color(c); this.matH.push(m); m.position.y = k * y; F.add(m);
      const Q = []; for (let i = 0; i < 60; i++) Q.push(zw(-150, 150), k * (y - .5), h * zw(.35, .78)); const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(Q, 3)); F.add(new THREE.Points(lg, new THREE.PointsMaterial({color: new THREE.Color(2.2, 1.35, .62), size: 3, sizeAttenuation: false, fog: false})));}}
  wald(frei) {
    const {rnd} = this, zw = (a, b) => a + (b - a) * rnd(), arten = [0, 1, 2].map(i => baumNadel(i)), T = arten.map(() => []);
    for (let i = 0; i < 1250; i++) {const k = rnd() < .5 ? -1 : 1, x = k * (9.5 + Math.pow(rnd(), 1.25) * 50), y = zw(0, P), s = zw(.95, 1.75); if (frei(x, y)) continue; T[Math.floor(rnd() * 3)].push(new THREE.Matrix4().compose(V(x, y, hoehe(x, y) - .1), new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), rnd() * 6.28), V(s, s, s * zw(.95, 1.35))));}
    this.waelder = [0, 1].map(() => {const g = new THREE.Group(); T.forEach((l, i) => {const m = new THREE.InstancedMesh(arten[i].geo, arten[i].mat, l.length); l.forEach((a, j) => m.setMatrixAt(j, a)); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; g.add(m);}); this.S.add(g); return g;});}

  // ---------- Regen: Kasten um die Kamera, fällt ohne Sprung über die Naht ----------
  _regen() {
    const n = 5200, s = new Float32Array(n * 4); let sd = 5; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647; for (let i = 0; i < n * 4; i++) s[i] = rnd();
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('s', new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n;
    this.UR = {zeit: {value: 0}, ko: {value: V()}, kp: {value: V()}, re: {value: V(1, 0, 0)}, menge: {value: 1}, ...WIR};
    const m = new THREE.ShaderMaterial({uniforms: this.UR, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: `attribute vec4 s; uniform float zeit, menge, wI; uniform vec3 ko, kp, re, wP, wD; uniform vec2 wC; varying float a, v;
      void main(){ vec3 B = vec3(24., 30., 12.); vec3 p = vec3(s.xy * B.xy, s.z * B.z - zeit * 12. * floor(38. + s.w * 9.)); p = mod(p - ko + .5 * B, B) - .5 * B + ko; float d = distance(p, kp), b = .0011 + .00042 * d, l = .20 + .16 * s.w; vec3 e = p - wP; float le = length(e), k = smoothstep(wC.x, mix(wC.x, wC.y, .7), dot(e / le, wD)) * min(wI, 1.);
        a = (.07 + 1.25 * k / (1. + le * le * .004)) * (.5 + .6 * s.w) * smoothstep(1.4, 3., d) * smoothstep(17., 11., d) * step(s.w, menge) * step(.05, p.z); v = position.y; p += re * (position.x * b + position.y * .05 * l) + vec3(0., 0., position.y * l); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`, fragmentShader: 'varying float a, v; void main(){ gl_FragColor = vec4(vec3(.92, .98, 1.12) * a * .62 * mix(1., .15, v), 1.); }'});
    const o = this.regen = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 5; this.S.add(o); this.ohneSpiegel.push(o);}

  // ---------- Licht ----------
  _licht() {
    const S = this.S, dir = (c, k, g, weit) => {const l = new THREE.DirectionalLight(c, k); l.castShadow = true; l.shadow.mapSize.set(g, g); l.shadow.bias = -.0008; l.shadow.normalBias = .04; Object.assign(l.shadow.camera, {left: -weit, right: weit, top: weit, bottom: -weit, near: 1, far: 140}); S.add(l, l.target); return l;};
    this.blau = dir('#86aef0', 1.75, 1024, 17); this.abendL = dir('#ff9a66', 1, 1024, 22); this.hemi = new THREE.HemisphereLight('#7f9fe0', '#2b3352', .62); this.hemi.position.set(0, 0, 1); S.add(this.hemi);
    const w = this.wir = new THREE.SpotLight('#fff0d4', 330, 0, .34, .75, 2); w.castShadow = true; w.shadow.mapSize.set(2048, 2048); w.shadow.bias = -.0006; w.shadow.normalBias = .02; w.shadow.camera.near = .2; w.shadow.camera.far = 60; S.add(w, w.target);
    this.spots = Array.from({length: 5}, () => {const l = new THREE.SpotLight('#fff', 0, 0, .6, .8, 2); S.add(l, l.target); return l;}); this.punkte = Array.from({length: 6}, () => {const l = new THREE.PointLight('#fff', 0, 9, 2); S.add(l); return l;});}
  // Lampe einer Station: {p: [x, y, z], z: [x, y, z] (dann Spot), c, I, w (Öffnung), pen, d (Reichweite Punktlicht), an: 0…1}; p, z, an, I dürfen sich je Bild ändern. station = Gruppe (Verschiebung in y)
  lampe(o, station) {const l = {c: '#ffbd72', I: 20, w: .7, pen: .8, d: 9, an: 1, ...o, station}; l.farbe = new THREE.Color(l.c); this.lampen.push(l); return l;}
  _lampen() {
    const c = this.cam.position, a = {s: [], p: []}; for (const l of this.lampen) {const y = l.station.position.y, d = Math.hypot(l.p[0] - c.x, l.p[1] + y - c.y, l.p[2] - c.z), f = l.station.visible ? l.an * (1 - sm(38, 52, d)) : 0; if (f * l.I > .001) a[l.z ? 's' : 'p'].push([f * l.I / (8 + d * d), f, l]);}
    for (const [k, L] of [['s', this.spots], ['p', this.punkte]]) {const A = a[k].sort((x, y) => y[0] - x[0]); if (A.length > L.length && !this.warnte) {this.warnte = 1; console.warn(`[Licht] ${A.length} ${k === 's' ? 'Spots' : 'Punktlichter'} zugleich, höchstens ${L.length}`);}
      L.forEach((q, i) => {const e = A[i]; if (!e) {q.intensity = 0; return;} const l = e[2], y = l.station.position.y; q.color.copy(l.farbe); q.intensity = l.I * e[1]; q.position.set(l.p[0], l.p[1] + y, l.p[2]); if (k === 's') {q.angle = l.w; q.penumbra = l.pen; q.target.position.set(l.z[0], l.z[1] + y, l.z[2]);} else q.distance = l.d;});}}
  umgebung() {
    const {r, S} = this, rt = new THREE.WebGLCubeRenderTarget(256, {type: THREE.HalfFloatType}), cc = new THREE.CubeCamera(.3, 400, rt); cc.position.set(3.4, -1.5, 2.8); S.add(cc);
    const F = [[[16, 14, 9], 6, 34, [1.5, 1.9, 2.8]], [[14, 16, 1.6], 1.6, 34, [2.2, 1.25, .75]], [[3, 3, 17], 9, 26, [.9, 1.15, 1.8]]].map(([p, h, b, c]) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(b, h), new THREE.MeshBasicMaterial({color: new THREE.Color(...c), side: THREE.DoubleSide, fog: false})); m.up.set(0, 0, 1); m.position.set(...p); m.lookAt(cc.position); S.add(m); return m;});
    cc.updateMatrixWorld(); this.U.an.value = 0; this.ohneSpiegel.forEach(k => k.visible = false); r.shadowMap.needsUpdate = true; cc.update(r, S); this.U.an.value = 1; this.ohneSpiegel.forEach(k => k.visible = true); S.environment = new THREE.PMREMGenerator(r).fromCubemap(rt.texture).texture; S.remove(cc, ...F);}

  // ---------- Kamera: [x, y, z, az, ho, w, d, blende, E, kegel, dx, dy, dz, blau, abend, regen] in Weltmaßen ----------
  kamera(k) {
    const [x, y, z, az, ho, w, d, bl, E, ke, dx, dy, dz, blau, abend, regen] = k, a = az * PI / 180, e = ho * PI / 180, c = this.cam; this.k = {w, d, bl};
    c.position.set(Math.sin(a) * Math.cos(e), -Math.cos(a) * Math.cos(e), Math.sin(e)).multiplyScalar(d).add(V(x, y, z)); c.lookAt(x, y, z); c.fov = 2 * Math.atan(w * H / W / 2 / d) * 180 / PI; c.near = Math.max(.03, Math.min(.4, d * .08)); c.far = 420; c.updateProjectionMatrix(); c.updateMatrixWorld();
    const re = V().setFromMatrixColumn(c.matrixWorld, 0), zi = V(x + dx, y + dy, z + dz), vo = c.position.clone().addScaledVector(re, .10 * d).add(V(0, 0, -.12 * d)); vo.addScaledVector(V().subVectors(vo, zi).normalize(), .12 * d); vo.z = Math.max(.65, vo.z);
    this.wv = vo; this.wir.angle = ke; this.wir.penumbra = .75; this.wir.intensity = E * vo.distanceToSquared(zi); this.wir.target.position.copy(zi);
    WIR.wP.value.copy(vo); WIR.wD.value.subVectors(zi, vo).normalize(); WIR.wC.value.set(Math.cos(ke), Math.cos(ke * .45)); WIR.wI.value = E / 3.3; WIR.wA.value = vo.distanceTo(zi);
    this.blau.intensity = 1.75 * blau; this.hemi.intensity = .62 * blau; this.abendL.intensity = abend; this.UH.abend.value = abend; const hh = .35 + .65 * blau; this.UH.hell.value = hh; this.S.fog.color.set('#4a5f8f').multiplyScalar(.80 * hh); this.matH.forEach(m => m.material.color.copy(m.userData.c).multiplyScalar(hh)); this.S.environmentIntensity = hh; this.UR.menge.value = regen; this.U.nass.value = cl(regen * 2);
    this.fern.position.set(0, c.position.y, 0); this.boden.position.set(0, Math.round(c.position.y / 2) * 2 + 55, 0); const q = Math.floor((c.position.y - 60) / P); if (this.waelder) this.waelder.forEach((g, i) => g.position.y = (q + i) * P);
    const f = V(); c.getWorldDirection(f); this.mitte = V(x, y, 0).lerp(V(c.position.x, c.position.y, 0), .25).addScaledVector(f.setZ(0).normalize(), Math.min(6, d * .4));
    this.UR.kp.value.copy(c.position); this.UR.ko.value.copy(c.position).add(V().subVectors(V(x, y, z), c.position).normalize().multiplyScalar(8)); this.UR.re.value.copy(re); this.U.uC.value.copy(c.position); this._lampen();}
  zeit(t) {const u = t / LEN; this.UR.zeit.value = u; this.U.zeit.value = u * 64;}

  // ---------- Belichtung und Lichthof ----------
  _belichter() {
    const T = (w, h, o) => new THREE.WebGLRenderTarget(w, h, o), N = THREE.NearestFilter; this.a = T(W, H, {type: THREE.HalfFloatType}); this.sum = T(W, H, {type: THREE.FloatType, depthBuffer: false, minFilter: N, magFilter: N}); this.oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', blatt = (fs, u, o = {}) => {const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false, ...o}))); return {s, u};};
    this.plus = blatt('varying vec2 vUv; uniform sampler2D t; uniform float k; void main(){ gl_FragColor = vec4(min(max(texture2D(t, vUv).rgb, 0.), vec3(10.)) * k, 1.); }', {t: {value: this.a.texture}, k: {value: 1}}, {blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor}); this.vcam = new THREE.PerspectiveCamera(); this.bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
    this.hell = blatt('varying vec2 vUv; uniform sampler2D t; void main(){ vec3 s = vec3(0.); vec2 e = vec2(1. / 1080., 1. / 1920.); for (int i = 0; i < 4; i++) { vec3 c = texture2D(t, vUv + e * (vec2(float(i / 2), float(i - 2 * (i / 2))) - .5)).rgb; float m = max(c.r, max(c.g, c.b)); s += c * smoothstep(.95, 2.2, m); } gl_FragColor = vec4(s / 4., 1.); }', {t: {value: this.sum.texture}});
    this.wisch = blatt('varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -8; i <= 8; i++) { float g = exp(-float(i * i) / 22.); s += texture2D(t, vUv + d * float(i)).rgb * g; w += g; } gl_FragColor = vec4(s / w, 1.); }', {t: {value: null}, d: {value: new THREE.Vector2()}});
    const hf = {type: THREE.HalfFloatType, depthBuffer: false}; this.q0 = T(W / 2, H / 2, hf); this.HOF = Array.from({length: 6}, (_, i) => {const w = Math.round(W / 2 ** (i + 1)), h = Math.round(H / 2 ** (i + 1)); return {w, h, a: T(w, h, hf), b: T(w, h, hf)};});
    this.ende = blatt(`varying vec2 vUv; uniform sampler2D t, b0, b1, b2, b3, b4, b5; uniform float hell; void main(){ vec3 c = texture2D(t, vUv).rgb; vec3 g = texture2D(b0, vUv).rgb * .16 + texture2D(b1, vUv).rgb * .13 + texture2D(b2, vUv).rgb * .11 + texture2D(b3, vUv).rgb * .10 + texture2D(b4, vUv).rgb * .09 + texture2D(b5, vUv).rgb * .07; c = (c + g * .85) * hell; vec2 p = vUv - .5; c *= 1. - .30 * smoothstep(.25, .95, length(p * vec2(1.05, 1.1)) * 1.25);
      float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, 1.10); c += vec3(.002, .004, .011); gl_FragColor = vec4(max(c, 0.), 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      float r = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor.rgb += (r - .5) / 200.; }`, {t: {value: this.sum.texture}, ...Object.fromEntries(this.HOF.map((s, i) => ['b' + i, {value: s.b.texture}])), hell: {value: 1.18}});}
  _spiegel() {
    const c = this.cam, v = c.position, z = V(), q = this.vcam; c.getWorldDirection(z); q.position.set(v.x, v.y, -v.z); q.up.set(0, 0, 1); q.lookAt(v.x + z.x, v.y + z.y, -v.z - z.z); q.projectionMatrix.copy(c.projectionMatrix); q.projectionMatrixInverse.copy(c.projectionMatrixInverse); q.updateMatrixWorld(); this.U.tm.value.copy(this.bias).multiply(q.projectionMatrix).multiply(q.matrixWorldInverse);
    this.boden.visible = false; this.ohneSpiegel.forEach(k => k.visible = false); this.r.setRenderTarget(this.RT); this.r.setClearColor('#1a2747', 1); this.r.clear(); this.r.render(this.S, q); this.boden.visible = true; this.ohneSpiegel.forEach(k => k.visible = true);}
  // stelle(t) stellt Welt und Kamera; n Teilbilder in z Zeitstufen über dt Sekunden
  bild(t, stelle, n = 96, z = 8, dt = .0105) {
    const {r, cam} = this, mat = cam.projectionMatrix, right = V(), up = V(), pos = V(), wp = V(), je = Math.ceil(n / z); let mitteF; r.setRenderTarget(this.sum); r.setClearColor(0, 0); r.clear(); this.plus.u.k.value = 1 / n;
    for (let i = 0; i < n; i++) {
      if (i % je === 0) {stelle(z > 1 ? t + dt * ((Math.floor(i / je) + .5) / z - .5) : t); right.setFromMatrixColumn(cam.matrixWorld, 0); up.setFromMatrixColumn(cam.matrixWorld, 1); pos.copy(cam.position); wp.copy(this.wv); mitteF = this.mitte.clone().add(V(0, 6, 1));}
      const h2 = halton(i + 1, 2), h3 = halton(i + 1, 3), h5 = halton(i + 1, 5), h7 = halton(i + 1, 7), sz = Math.sqrt(1 - (i + .5) / n * .9), sr = Math.sqrt(1 - sz * sz), sa = 2 * PI * (i * .61803399 % 1), hh = Math.tan(cam.fov * PI / 360), hw = hh * W / H, D = this.k.d;
      this.blau.target.position.copy(this.mitte); this.blau.position.copy(this.mitte).add(V(Math.cos(sa) * sr, Math.sin(sa) * sr, sz).multiplyScalar(60)); this.abendL.target.position.copy(mitteF); this.abendL.position.copy(mitteF).add(V(-.10 + (h2 - .5) * .32, .92, .40 + (h3 - .5) * .20).normalize().multiplyScalar(70));
      const q = Math.min(1, D / 9); this.wir.position.copy(wp).addScaledVector(right, ((i % 2 ? .6 : -.6) + (h5 - .5) * .22) * q).add(V(0, 0, (h7 - .5) * .2 * q)); r.shadowMap.needsUpdate = true; this.U.saat.value = i * 1.37 + .5;
      cam.position.copy(pos); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); if (i % 2 === 0) this._spiegel();
      const la = 2 * PI * (i * .75487766 % 1), lr = Math.sqrt((i + .5) / n) * this.k.bl, lx = Math.cos(la) * lr, ly = Math.sin(la) * lr; cam.position.copy(pos).addScaledVector(right, lx).addScaledVector(up, ly); cam.updateMatrixWorld(); mat.elements[8] += -lx / (D * hw) + (h5 - .5) * 2 / W; mat.elements[9] += -ly / (D * hh) + (h7 - .5) * 2 / H; cam.projectionMatrixInverse.copy(mat).invert();
      r.setRenderTarget(this.a); r.setClearColor(0, 1); r.clear(); r.render(this.S, cam); r.autoClear = false; r.setRenderTarget(this.sum); r.render(this.plus.s, this.oc); r.autoClear = true;}
    cam.position.copy(pos); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); r.setRenderTarget(this.q0); r.render(this.hell.s, this.oc); let q = this.q0;
    for (const o of this.HOF) {this.wisch.u.t.value = q.texture; this.wisch.u.d.value.set(1 / o.w, 0); r.setRenderTarget(o.a); r.render(this.wisch.s, this.oc); this.wisch.u.t.value = o.a.texture; this.wisch.u.d.value.set(0, 1 / o.h); r.setRenderTarget(o.b); r.render(this.wisch.s, this.oc); q = o.b;}
    r.setRenderTarget(null); r.render(this.ende.s, this.oc);}
}
