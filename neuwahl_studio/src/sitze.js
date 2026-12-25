// Die 630 Sitze: Lage im Halbrund (Verteilung 2025), Stuhl aus gefrästem Metall mit Lichtkante, Schächte, Stufen mit echten Öffnungen, Schein der Sitze auf Stufen und Boden.
// Bewegung und Licht kommen allein aus neuwahl/src/ablauf.js (zustand). Je Zeitstufe wird nur eine kleine Textur (630 × 2) neu gefüllt, alles andere rechnet die Grafikkarte.
import * as THREE from 'three'; import {PI, V, cl, sm, GLSL, LICHTF, METALLF, fase, verschmelze, patch} from './bau.js'; import {verteile, zustand, PARTEI, T as ZEIT} from '../../neuwahl/src/ablauf.js'; import {L} from '../../neuwahl/src/zeit.js';
export const REIHEN = 15, R0 = 4.45, D = .58, STEIG = .37, Z0 = .30, GANG = .64, A0 = 9.5 * PI / 180, A1 = PI - A0, HUB = 1.42, LOCH = .228;   // HUB = Tiefe der Schächte, LOCH = halbe Öffnung
export const rr = i => R0 + i * D, zz = i => Z0 + i * STEIG, RAUS = rr(REIHEN - 1) + D / 2 + .16;
export const FOLGE = ['linke', 'spd', 'gruene', 'union', 'afd'];   // von links nach rechts aus Sicht der Kamera
export const SITZE = [], BLOCK = {}; {
  const mitteR = rr((REIHEN - 1) / 2), gW = GANG / mitteR, w0 = (A1 - A0 - 4 * gW) / 629; let a = A1;
  for (const k of FOLGE) {const n = PARTEI[k].alt + (k === 'gruene' ? 1 : 0), breit = PARTEI[k].alt * w0, von = a, bis = a - breit, mid = (von + bis) / 2; a = bis - gW; BLOCK[k] = {von, bis, mid};
    const lae = [...Array(REIHEN)].map((_, i) => (breit + gW) * rr(i) - GANG), S = lae.reduce((x, y) => x + y), roh = lae.map(l => n * l / S), zahl = roh.map(Math.floor); let rest = n - zahl.reduce((x, y) => x + y); roh.map((r, i) => [r - zahl[i], i]).sort((x, y) => y[0] - x[0]).slice(0, rest).forEach(([, i]) => zahl[i]++);
    for (let i = 0; i < REIHEN; i++) for (let j = 0; j < zahl[i]; j++) {const l = lae[i], w = mid - ((j + .5) / zahl[i] * l - l / 2) / rr(i); SITZE.push({partei: k === 'gruene' && i === REIHEN - 1 && j === zahl[i] - 1 ? 'ssw' : k, reihe: i, a: w, th: PI - w, x: rr(i) * Math.cos(w), y: rr(i) * Math.sin(w), z: zz(i)});}}
  verteile(SITZE); SITZE.forEach((s, i) => {s.i = i; const h = Math.sin(i * 12.9898) * 43758.5453; s.zufall = h - Math.floor(h);});}
export const STAND = {}, GLANZ = {};   // stehende Sitze je Partei und mittlere Helligkeit des Blocks zur zuletzt gestellten Zeit

// ---------- Daten für die Grafikkarte ----------
const n = SITZE.length, feld = new Float32Array(n * 2 * 4), tZ = new THREE.DataTexture(feld, n, 2, THREE.RGBAFormat, THREE.FloatType); tZ.minFilter = tZ.magFilter = THREE.NearestFilter;
const BINS = 2048, B0 = A0 - .12, B1 = A1 + .12, plan = new Float32Array(BINS * REIHEN * 4), tP = new THREE.DataTexture(plan, BINS, REIHEN, THREE.RGBAFormat, THREE.FloatType); tP.minFilter = tP.magFilter = THREE.NearestFilter; {
  const R = [...Array(REIHEN)].map((_, i) => SITZE.filter(s => s.reihe === i)); for (let i = 0; i < REIHEN; i++) for (let b = 0; b < BINS; b++) {const a = B0 + (B1 - B0) * (b + .5) / BINS, s = R[i].reduce((m, q) => Math.abs(q.a - a) < Math.abs(m.a - a) ? q : m); plan.set([s.a, s.i + .5, 0, 1], (i * BINS + b) * 4);} tP.needsUpdate = true;}
const LW = 512, LH = 80, RA = 1.0, RB = 16, WA = -.75, WB = PI + .75;
const F = v => v.toFixed(5), KOPF = `uniform sampler2D tZ, tP, tL;
  vec3 schein(vec2 p){ float a = atan(p.y, p.x); if (a < -1.4) a += 6.2831853; vec2 u = vec2((a - (${F(WA)})) / ${F(WB - WA)}, (length(p) - ${F(RA)}) / ${F(RB - RA)}); vec2 r = smoothstep(vec2(0.), vec2(.04), u) * smoothstep(vec2(0.), vec2(.04), 1. - u); return texture2D(tL, u).rgb * r.x * r.y; }\n`;
export class Sitze {
  constructor(w) {
    this.w = w; this.g = new THREE.Group(); w.S.add(this.g); this.hell = 1; const rt = this.rt = new THREE.WebGLRenderTarget(LW, LH, {type: THREE.HalfFloatType, depthBuffer: false}); this.U = {tZ: {value: tZ}, tP: {value: tP}, tL: {value: rt.texture}}; this._karte(); this._stuehle(); this._schaechte(); this._stufen(); w.vorher.push(r => this._schein(r));}
  // Schein: je Sitz ein weicher Fleck in Polarkoordinaten, additiv
  _karte() {const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('o', new THREE.InstancedBufferAttribute(new Float32Array(SITZE.flatMap(s => [s.a, rr(s.reihe), s.i])), 3)); g.instanceCount = n;
    const m = new THREE.ShaderMaterial({uniforms: this.U, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: `uniform sampler2D tZ; attribute vec3 o; varying vec2 q; varying vec3 c; void main(){ vec4 z = texelFetch(tZ, ivec2(int(o.z + .5), 0), 0), y = texelFetch(tZ, ivec2(int(o.z + .5), 1), 0); c = z.rgb * y.x * (.12 + .88 * z.a); float e = 1.7; q = position.xy * e; vec2 u = vec2((o.x + q.x / o.y - (${F(WA)})) / ${F(WB - WA)}, (o.y + q.y - ${F(RA)}) / ${F(RB - RA)}); gl_Position = vec4(u * 2. - 1., 0., 1.); }`,
      fragmentShader: 'varying vec2 q; varying vec3 c; void main(){ float d = dot(q, q); gl_FragColor = vec4(c * (.60 * exp(-d / .16) + .075 * exp(-d / .9)), 1.); }'}); const o = new THREE.Mesh(g, m); o.frustumCulled = false; this.kS = new THREE.Scene(); this.kS.add(o); this.kC = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);}
  _schein(r) {r.setRenderTarget(this.rt); r.setClearColor(0, 1); r.clear(); r.render(this.kS, this.kC);}

  // ---------- Stuhl: Grundplatte (schließt den Schacht), Säule, Schale, Lehne mit Glasfeld und Lichtkante, Armlehnen ----------
  _stuehle() {
    const T = []; let teile = []; const teil = (art, g, x, y, z, rx = 0) => {const c = g.attributes.position.count, o = [g, x, y, z, rx]; teile.push(o); const p = g.attributes.position, N = g.attributes.normal; g.computeBoundingBox(); const B = g.boundingBox; for (let i = 0; i < c; i++) T.push(art, p.getX(i) / B.max.x, p.getZ(i) / B.max.z, N.getY(i) < -.5 ? 1 : 0);};
    // Arten: 0 Metall · 1 Glasfeld der Lehne · 2 Sitzpolster · 3 Lichtkante · 4 Grundplatte · 5 dunkles Metall
    teil(4, fase(.440, .440, .030, .008), 0, 0, -.015); teil(0, fase(.095, .095, .56, .010), 0, .02, -.305); teil(5, fase(.15, .15, .022, .006), 0, .02, .011); teil(0, fase(.062, .062, .32, .012), 0, .02, .175); teil(5, fase(.20, .22, .026, .008), 0, .015, .338);
    teil(0, fase(.375, .365, .052, .014), 0, -.005, .377); teil(2, fase(.325, .315, .030, .012), 0, -.012, .412);
    const LZ = .70, LY = .196, NG = -.13; teil(0, fase(.385, .040, .560, .013), 0, LY, LZ, NG); teil(1, fase(.318, .012, .420, .004), 0, LY - .024, LZ + .026, NG); teil(3, fase(.350, .013, .013, .004), 0, LY + .028, LZ + .279, NG); teil(5, fase(.075, .030, .24, .008), 0, .178, .46, NG);
    for (const s of [-1, 1]) {teil(5, fase(.026, .235, .022, .007), s * .204, .015, .572); teil(5, fase(.018, .030, .19, .006), s * .204, -.055, .475);}
    const g = verschmelze(teile); g.setAttribute('aT', new THREE.Float32BufferAttribute(T, 4)); this.dreiecke = g.attributes.position.count / 3;
    const M = new Float32Array(n * 3); SITZE.forEach((s, i) => M.set([i, s.zufall, s.reihe], i * 3)); g.setAttribute('aN', new THREE.InstancedBufferAttribute(M, 3));
    const sink = `{ vec4 z0 = texelFetch(tZ, ivec2(int(aN.x + .5), 0), 0); transformed.z -= (1. - z0.a) * ${F(HUB)}; }\n`, vk = 'attribute vec4 aT; attribute vec3 aN; uniform sampler2D tZ; varying vec4 vT; varying vec3 vC, vM; varying vec4 vE;\n';
    const m = patch(new THREE.MeshStandardMaterial({color: '#fff', metalness: 1, roughness: .32, envMapIntensity: .95}), 'stuhl', {uni: this.U, vkopf: vk, vert: `vT = aT; { vec4 z0 = texelFetch(tZ, ivec2(int(aN.x + .5), 0), 0), z1 = texelFetch(tZ, ivec2(int(aN.x + .5), 1), 0); vC = z0.rgb; vE = z1; transformed.z -= (1. - z0.a) * ${F(HUB)}; vM = vec3(aN.y, aN.z, transformed.z); }`, kopf: KOPF + 'varying vec4 vT; varying vec3 vC, vM; varying vec4 vE;\n',
      farbe: `int art = int(vT.x + .5); float zi = n2(vec2((vO.x + vO.y) * 70. + vM.x * 50., vO.z * 5. + vM.x * 9.)), nahS = clamp(1.5 - fwidth(vO.x) * 60., 0., 1.); vec3 ton = mix(vec3(.17, .18, .195), vC * .55 + .03, .42); if (art == 1) diffuseColor.rgb = vC * .10 + .012; else if (art == 2) diffuseColor.rgb = mix(vec3(.030, .032, .036), vC * .16, .5); else if (art == 4) diffuseColor.rgb = vec3(.055, .058, .064); else if (art == 5) diffuseColor.rgb = vec3(.085, .09, .10); else diffuseColor.rgb = ton; diffuseColor.rgb *= mix(1., .74 + .5 * zi, nahS) * (1. - .5 * vE.w);`,
      rau: 'roughnessFactor = art == 1 ? .42 : art == 2 ? .55 : clamp(.32 + (zi - .5) * .2 * nahS, .1, 1.);',
      normale: 'if (art == 1 || art == 2) metalnessFactor = 0.;',
      glut: `{ float e = vE.x, u = abs(vT.y), v = vT.z; if (art == 1) { float re = max(smoothstep(.80, .97, u), smoothstep(.86, .98, abs(v))), lin = 1. - smoothstep(.02, .05, abs(u - .5)); float k = (.13 + .30 * smoothstep(-1.1, 1., v) + 1.05 * re + .10 * lin) * (.35 + .65 * vT.w); totalEmissiveRadiance += vC * k * e; }
        else if (art == 3) totalEmissiveRadiance += mix(vC, vec3(dot(vC, vec3(.4))), .12) * 1.55 * e; else if (art == 2) { float re = max(smoothstep(.86, .99, u), 0.); totalEmissiveRadiance += vC * (.055 + .25 * re) * e; } else if (art == 4) totalEmissiveRadiance += vC * .05 * e;
        vec3 na = schein(vW.xy); totalEmissiveRadiance += na * diffuseColor.rgb * (art == 1 ? .1 : .9) * (.35 + .65 * exp(-max(vM.z, 0.) * 1.6)); if (vM.z < 0.) totalEmissiveRadiance *= .30; }`});
    m.userData.nach = s => {s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight *= vM.z < 0. ? .45 : 1.;\n#include <opaque_fragment>');};
    const o = this.stuehle = new THREE.InstancedMesh(g, m, n), E = new THREE.Matrix4(), q = new THREE.Quaternion(), ac = V(0, 0, 1); SITZE.forEach((s, i) => o.setMatrixAt(i, E.compose(V(s.x, s.y, s.z), q.setFromAxisAngle(ac, s.a - PI / 2), V(1, 1, 1)))); o.castShadow = o.receiveShadow = true; o.frustumCulled = false;
    const t = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking}); t.onBeforeCompile = s => {s.uniforms.tZ = this.U.tZ; s.vertexShader = 'attribute vec3 aN; uniform sampler2D tZ;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + sink);}; o.customDepthMaterial = t; this.g.add(o);}

  // ---------- Schächte: Innenwände unter der Öffnung, Glimmen oben am Rand ----------
  _schaechte() {
    const b = LOCH, h = HUB + .06, g = new THREE.BoxGeometry(2 * b, 2 * b, h); g.translate(0, 0, -h / 2 - .001); const M = new Float32Array(n); SITZE.forEach((s, i) => M[i] = i); g.setAttribute('aN', new THREE.InstancedBufferAttribute(M, 1));
    const m = new THREE.ShaderMaterial({uniforms: this.U, side: THREE.BackSide, vertexShader: `uniform sampler2D tZ; attribute float aN; varying vec3 p, c; varying float o; void main(){ vec4 z0 = texelFetch(tZ, ivec2(int(aN + .5), 0), 0), z1 = texelFetch(tZ, ivec2(int(aN + .5), 1), 0); p = position; c = z0.rgb * z1.y; o = step(z0.a, .998); gl_Position = projectionMatrix * viewMatrix * modelMatrix * instanceMatrix * vec4(position * o, 1.); }`,
      fragmentShader: `varying vec3 p, c; varying float o; void main(){ if (p.z > -.004) discard; float t = -p.z, ri = step(.5, fract(t * 7.)) * .12; vec3 w = c * (.95 * exp(-t * 26.) + .20 * exp(-t * 4.2)) * (1. - ri) + vec3(.004, .0045, .005); if (abs(p.x) < .012 && abs(p.y) > ${F(b - .01)}) w += c * .10 * exp(-t * 2.); gl_FragColor = vec4(w, 1.); }`});
    const o = new THREE.InstancedMesh(g, m, n), E = new THREE.Matrix4(), q = new THREE.Quaternion(), ac = V(0, 0, 1); SITZE.forEach((s, i) => o.setMatrixAt(i, E.compose(V(s.x, s.y, s.z), q.setFromAxisAngle(ac, s.a - PI / 2), V(1, 1, 1)))); o.frustumCulled = false; this.g.add(o); this.w.ohneSpiegel.push(o);}

  // ---------- Stufen: schwarz eloxierte Ringe mit Fase, Lichtfuge, Öffnungen und glimmendem Rand ----------
  _stufen() {
    const P = [[R0 - D / 2 - .02, 0]], fa = .020; for (let i = 0; i < REIHEN; i++) {const ri = rr(i) - D / 2, ra = i === REIHEN - 1 ? RAUS : rr(i) + D / 2; P.push([ri, zz(i) - fa], [ri + fa, zz(i)], [ra, zz(i)]);} P.push([RAUS, 0]);
    const pos = [], nor = [], ia = 220, a0 = A0 - .045, a1 = A1 + .045, pk = (r, z, a) => [r * Math.cos(a), r * Math.sin(a), z]; this.enden = [a0, a1];
    for (let k = 0; k < P.length - 1; k++) {const [r0, z0] = P[k], [r1, z1] = P[k + 1], l = Math.hypot(r1 - r0, z1 - z0), nr = -(z1 - z0) / l, nz = (r1 - r0) / l; for (let j = 0; j < ia; j++) {const a = a0 + (a1 - a0) * j / ia, b = a0 + (a1 - a0) * (j + 1) / ia, q = [pk(r0, z0, a), pk(r1, z1, a), pk(r1, z1, b), pk(r0, z0, b)], m = [a, a, b, b].map(w => [nr * Math.cos(w), nr * Math.sin(w), nz]); for (const t of [0, 1, 2, 0, 2, 3]) {pos.push(...q[t]); nor.push(...m[t]);}}}
    for (const [a, s] of [[a0, 1], [a1, -1]]) {const sh = new THREE.ShapeGeometry(new THREE.Shape(P.map(p => new THREE.Vector2(...p)))), p = sh.attributes.position, id = sh.index.array; for (let t = 0; t < id.length; t += 3) for (const o of s > 0 ? [0, 1, 2] : [0, 2, 1]) {const v = id[t + o]; pos.push(...pk(p.getX(v), p.getY(v), a)); nor.push(s * Math.sin(a), -s * Math.cos(a), 0);}}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    const m = patch(new THREE.MeshStandardMaterial({color: '#0a0b0e', metalness: .7, roughness: .40, side: THREE.DoubleSide, envMapIntensity: .24}), 'stufe', {uni: this.U, kopf: KOPF,
      farbe: `float r_ = length(vW.xy), a_ = atan(vW.y, vW.x); int i_ = int(clamp(floor((r_ - ${F(R0 - D / 2)}) / ${F(D)}), 0., ${F(REIHEN - 1)})); float hs_ = ${F(Z0)} + float(i_) * ${F(STEIG)}; vec3 ring = vec3(0.); bool deck = vNo.z > .9 && vW.z > hs_ - .01;
        if (deck) { vec4 p_ = texelFetch(tP, ivec2(int(clamp((a_ - (${F(B0)})) / ${F(B1 - B0)}, 0., .9999) * ${F(BINS)}), i_), 0); int s_ = int(p_.y); vec4 z0 = texelFetch(tZ, ivec2(s_, 0), 0), z1 = texelFetch(tZ, ivec2(s_, 1), 0); vec2 l_ = vec2(r_ * sin(a_ - p_.x), r_ * cos(a_ - p_.x) - (${F(R0)} + float(i_) * ${F(D)})), q_ = abs(l_) - ${F(LOCH - .035)}; float d_ = length(max(q_, 0.)) + min(max(q_.x, q_.y), 0.) - .035; if (z0.a < .998 && d_ < 0.) discard;
          float px = fwidth(r_) * .7; ring = z0.rgb * (z1.y * (1.5 * smoothstep(-px - .001, .002, d_) * (1. - smoothstep(.012, .018 + px, d_)) + .30 * exp(-max(d_ - .012, 0.) * 32.)) + .04 * exp(-max(d_, 0.) * 40.) * z1.x); }
        float ri_ = n2(vec2(r_ * 90., a_ * 5.)), nahR = clamp(1.4 - fwidth(r_) * 40., 0., 1.); diffuseColor.rgb *= mix(1., .82 + .36 * n2(vec2(r_ * 60., a_ * 3.)), nahR);`,
      rau: 'roughnessFactor = clamp(roughnessFactor + (ri_ - .5) * .22 * nahR, .1, 1.);',
      glut: `{ vec3 sw = schein(vW.xy); float u_ = max(hs_ - vW.z, 0.); totalEmissiveRadiance += sw * .115 * exp(-max(u_ - .03, 0.) * 2.4) * (.75 + .4 * mix(.5, ri_, nahR)); totalEmissiveRadiance += ring; if (vNo.z < .5 && abs(vNo.z) < .5 && length(vNo.xy) > .5) { float f_ = 1. - smoothstep(.004, .010 + fwidth(vW.z), abs(u_ - .052)); vec2 rn = normalize(vW.xy); if (abs(dot(vNo.xy, rn)) > .8) totalEmissiveRadiance += (vec3(.11, .125, .15) + sw * .35) * f_; else totalEmissiveRadiance += (vec3(.10, .115, .14) + sw * .5) * f_ + sw * .10 * exp(-u_ * 1.5); } }`});
    const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; this.g.add(o);}

  // ---------- Zustand zur Zeit t ----------
  stelle(t) {
    const u = t > L / 2 ? t - L : t, W = welle(u), ruhe = sm(-1.9, -1.3, u) * (1 - sm(1.9, 2.3, u)), luecke = sm(2.0, 2.6, t) * (1 - sm(5.0, 5.7, t)), leer = sm(ZEIT.aus + .35, ZEIT.aus + 1.0, t) * (1 - sm(ZEIT.auf + .5, ZEIT.auf + 1.7, t)), ALLE = {}; for (const k in PARTEI) STAND[k] = GLANZ[k] = ALLE[k] = 0;
    SITZE.forEach((s, i) => {const z = platz(s, t), a = 1 - z.oben; if (z.oben > .5) STAND[z.partei]++;
      const w = W.k * Math.exp(-(((s.q - W.q) / .058) ** 2)) * z.oben, hub = .42 * w;   // Lichtwelle: hebt die Stühle an und läuft schon über die Naht hinweg
      const ab = s.weg && t < 6 ? ZEIT.raus[s.partei] + s.rang * WEG[s.partei] : 0, blitz = ab ? sm(ab - .42, ab - .12, t) * (1 - sm(ab + .45, ab + .8, t)) : 0;   // die 83 geräumten Stühle leuchten kurz auf, bevor sie sinken
      const an = s.weg && s.neu !== 'afd' ? ZEIT.rein[s.neu] + s.rang * DAZU[s.neu] : 0, neu = an ? sm(an, an + .3, t) * (1 - sm(20.0, 20.6, t)) : 0;   // 26 und 8 neue Sitze bleiben heller stehen, bis die Kamera weiterfährt
      const c0 = LICHTF[z.partei], bl = Math.max(.50 * blitz, .22 * neu, .20 * w), c = c0.map(x => x + (.86 - x) * bl);
      const be = 3.2 * z.oben * a, ex = s.weg && s.neu === 'afd' && !(z.matt || z.licht) ? sm(16.25, 16.6, t) * (1 - sm(17.55, 17.9, t)) : 0, al = s.partei === 'afd' && !s.weg ? .55 * sm(16.25, 16.6, t) * (1 - sm(17.55, 17.9, t)) : 0;   // Sitze glimmen heller, solange sie fahren; bei „152“ treten die 49 neuen AfD-Sitze zurück
      const zurueck = (1 - .48 * ruhe) * (1 - .42 * luecke * (1 - blitz) * (ab ? .4 : 1)) * (1 - .30 * sm(18.0, 18.5, t) * (1 - sm(20.0, 20.6, t)) * (1 - neu));   // alle Blöcke gleich
      const e = 1.12 * zurueck * (1 - .90 * z.matt) * (1 - .72 * ex) * (1 + 1.05 * z.licht + 2.3 * w + .55 * be + al + 1.1 * blitz + .9 * neu) * this.hell * (.90 + .16 * s.zufall);
      const offen = (Math.min(1, a * 6) * (1 - .80 * sm(.35, 1, a)) * (1 - .8 * z.matt) + .20 * sm(.5, 1, a) * (1 - z.matt * .8)) * (1 + 1.7 * (ab ? luecke : 0) + 1.6 * leer) + .6 * w; GLANZ[z.partei] += (1 - .9 * z.matt) * (1 + .8 * z.licht) * (.45 + .55 * z.oben); ALLE[z.partei]++; feld.set([c[0], c[1], c[2], z.oben + hub / HUB], i * 4); feld.set([e, offen, z.licht, z.matt], (n + i) * 4);}); for (const k in PARTEI) GLANZ[k] /= Math.max(1, ALLE[k]); tZ.needsUpdate = true;}
}
// ---------- Ablauf dieser Fassung: wie ablauf.js, dazu die Lichtwelle und der Schluss ----------
// Zur Schlussfrage füllt sich der Saal nach den Umfragen (passend zu den Zahlen der Stelen und zu „316“). Eine Lichtwelle setzt ihn kurz vor der Naht auf die Verteilung 2025 zurück, mit der das Video beginnt.
const WEG = {union: 1.15, spd: .7}, DAZU = {afd: 1.15, gruene: .45, linke: .3}, Q0 = Math.min(...SITZE.map(s => s.th)), Q1 = Math.max(...SITZE.map(s => s.th)); SITZE.forEach(s => {s.q = (s.th - Q0) / (Q1 - Q0);});
export const WELLE = [[-1.65, -.74, 1.16, -.16], [-.50, 1.02, -.16, 1.16], [1.12, 2.16, 1.16, .60]];   // [von, bis, Ort am Anfang, Ort am Ende]; 0 = links (Linke), 1 = rechts (AfD), Zeit ab der Naht
export const welle = u => {const f = WELLE.find(w => u >= w[0] && u <= w[1]); if (!f) return {q: 9, k: 0}; const [a, b, p, q] = f, v = cl((u - a) / (b - a)), e = v * v * (3 - 2 * v) * .55 + v * .45; return {q: p + (q - p) * e, k: f === WELLE[2] ? 1 - sm(.80, 1, v) : 1};};
export const platz = (s, t) => {const z = zustand(s, t); if (s.weg && t > ZEIT.aus) {const u = t - L, [a, b, p, q] = WELLE[0]; if (u < a || welle(u).q > s.q && u < b) z.partei = s.neu;} return z;};
// Stehende Sitze je Partei zu einer festen Zeit (für Ziffern und Stelen, gerastert, damit eine Zahl innerhalb eines Bildes nicht wechselt)
const MERK = new Map(); export const stand = t => {const k = Math.round(t * 25); if (MERK.has(k)) return MERK.get(k); const o = {}; for (const p in PARTEI) o[p] = 0; for (const s of SITZE) {const z = platz(s, k / 25); if (z.oben > .5) o[z.partei]++;} if (MERK.size > 400) MERK.clear(); MERK.set(k, o); return o;};
export {KOPF as KOPF_SCHEIN};
