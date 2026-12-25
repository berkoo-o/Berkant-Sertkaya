// Stiltest 6 „Wahlnacht-Studio“: Fernsehstudio am Wahlabend. In der Mitte das Sitz-Halbrund aus 630 satinierten Glaskörpern, 83 davon (Union 62, SPD 21) klappen hoch und schweben als Umrisse davon.
// Welt in Metern, z oben, Kamera schaut nach +y (Blick vom Rednerpult: links Linke, SPD, Grüne, CDU/CSU, rechts AfD).
// Belichtung: Mittel aus n Teilbildern (weiche Schatten, Tiefenschärfe, raue Spiegelung in Boden und Podest) → Lichthof → Entwicklung. Alles hängt nur von HUB (0 … 1) ab.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import opentype from 'three/addons/libs/opentype.module.js';
import {makeHuman, bake} from './neuwahl_6_human.js';
const Q = new URLSearchParams(location.search), W = 1080, H = 1920, N = +(Q.get('n') || 112), PI = Math.PI;
if (Q.has('ohne')) document.body.classList.add('ohne');
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const halton = (i, b) => {let f = 1, r = 0; while (i > 0) {f /= b; r += f * (i % b); i = Math.floor(i / b);} return r;};
let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
await Promise.all(['800 40px "Inter Tight"', '500 40px Poppins', '600 21px Poppins'].map(f => document.fonts.load(f, 'Wählt 83ü')));
const FONT = Object.fromEntries(await Promise.all([600, 800].map(async g => [g, opentype.parse(await (await fetch(`../node_modules/@fontsource/inter-tight/files/inter-tight-latin-${g}-normal.woff`)).arrayBuffer())])));

// ---------- Kamera ----------
const KAM = {ziel: V(0, 0.3, 1.0), az: 5, ho: 24, w: 11.9, d: 16, blende: 0.034};
for (const k of ['az', 'ho', 'w', 'd', 'blende']) if (Q.has(k)) KAM[k] = +Q.get(k); if (Q.has('z')) KAM.ziel.set(...Q.get('z').split(',').map(Number));
const cam = new THREE.PerspectiveCamera(2 * Math.atan(KAM.w * H / W / 2 / KAM.d) * 180 / PI, W / H, 0.5, 120); cam.up.set(0, 0, 1);
{const a = KAM.az * PI / 180, e = KAM.ho * PI / 180; cam.position.set(Math.sin(a) * Math.cos(e), -Math.cos(a) * Math.cos(e), Math.sin(e)).multiplyScalar(KAM.d).add(KAM.ziel); cam.lookAt(KAM.ziel); cam.updateMatrixWorld();}

// ---------- Bausteine ----------
const scene = new THREE.Scene(), TEILE = {}; let M = new THREE.Matrix4();
const L = (p = [0, 0, 0], r = [0, 0, 0], s = 1) => new THREE.Matrix4().compose(V(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r, 'ZYX')), Array.isArray(s) ? V(...s) : V(s, s, s));
const mit = (m, f) => {const a = M; M = a.clone().multiply(m); f(); M = a;};
const FC = new Map(), farbe = c => {if (Array.isArray(c)) return c; if (!FC.has(c)) FC.set(c, new THREE.Color(c).toArray()); return FC.get(c);};
function add(art, geo, col, m) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone(), alt = g.attributes.color; for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal') g.deleteAttribute(k); g.morphAttributes = {}; g.clearGroups();
  g.applyMatrix4(m ? M.clone().multiply(m) : M); const n = g.attributes.position.count, A = new Float32Array(n * 3); if (col) {const c = farbe(col); for (let i = 0; i < n; i++) A.set(c, i * 3);} else for (let i = 0; i < n; i++) A.set([alt.getX(i), alt.getY(i), alt.getZ(i)], i * 3);
  g.setAttribute('color', new THREE.BufferAttribute(A, 3)); (TEILE[art] ||= []).push(g);}
const kiste = (art, col, s, p, r = 0.012, rot = [0, 0, 0], seg = 2) => add(art, new RoundedBoxGeometry(...s, seg, Math.min(r, s[0] / 2.01, s[1] / 2.01, s[2] / 2.01)), col, L(p, rot));
const RX = L([0, 0, 0], [PI / 2, 0, 0]);
const zyl = (art, col, r1, r2, h, p, rot = [0, 0, 0], seg = 24) => add(art, new THREE.CylinderGeometry(r2, r1, h, seg), col, L(p, rot).multiply(RX));      // Achse z
const rohr = (art, col, pts, r, n = 40, seg = 8) => add(art, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(...p))), n, r, seg), col);
const stab = (art, col, a, b, r, seg = 8, r2 = r) => {const A = V(...a), Z = V(...b), l = A.distanceTo(Z); add(art, new THREE.CylinderGeometry(r2, r, l, seg), col, new THREE.Matrix4().compose(A.clone().add(Z).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), Z.clone().sub(A).normalize()), V(1, 1, 1)));};
const XZ = new THREE.Matrix4().makeBasis(V(1, 0, 0), V(0, 0, 1), V(0, -1, 0));       // Umriss (x, z), gezogen nach vorn (−y)
function ring(art, col, r0, r1, a0, a1, z0, z1, f = .006, seg = 90) {
  const s = new THREE.Shape(); s.absarc(0, 0, r1 - f, a0, a1, false); if (r0 > 0) s.absarc(0, 0, r0 + f, a1, a0, true);
  add(art, new THREE.ExtrudeGeometry(s, {depth: z1 - z0 - 2 * f, bevelEnabled: f > 0, bevelSize: f, bevelThickness: f, bevelSegments: 2, curveSegments: seg}), col, L([0, 0, z0 + f]));}
function wort(text, gross, dick, fase, {g = 800, sperr = 0} = {}) {   // echte Buchstaben als Körper, mittig, Grundlinie z = 0, schaut nach −y
  const F = FONT[g], k = gross / F.unitsPerEm, S = []; let x = 0, vor = null;
  for (const gl of F.stringToGlyphs(text)) {
    if (vor) x += F.getKerningValue(vor, gl) * k; const p = new THREE.ShapePath(), X = v => x + v * k, Y = v => v * k;
    for (const c of gl.path.commands) {if (c.type === 'M') p.moveTo(X(c.x), Y(c.y)); else if (c.type === 'L') p.lineTo(X(c.x), Y(c.y)); else if (c.type === 'Q') p.quadraticCurveTo(X(c.x1), Y(c.y1), X(c.x), Y(c.y)); else if (c.type === 'C') p.bezierCurveTo(X(c.x1), Y(c.y1), X(c.x2), Y(c.y2), X(c.x), Y(c.y));}
    if (p.subPaths.length) S.push(...p.toShapes()); x += gl.advanceWidth * k + sperr * gross; vor = gl;}
  const geo = new THREE.ExtrudeGeometry(S, {depth: dick, bevelEnabled: fase > 0, bevelSize: fase * .6, bevelThickness: fase, bevelOffset: -fase * .6, bevelSegments: 3, curveSegments: 14}); geo.translate(-x / 2, 0, 0); geo.applyMatrix4(XZ); geo.userData.breite = x; return geo;}

// ---------- Sitzverteilung (Wahl 2025) ----------
const PARTEI = [['Linke', 64, '#b8437f', 0], ['SPD', 120, '#d3323b', 21], ['Grüne', 85, '#57a05a', 0], ['CDU/CSU', 208, '#33393f', 62], ['AfD', 152, '#35a6d8', 0]].map(([name, n, f, weg]) => ({name, n, f, weg}));
const HP = .34, REIHEN = 11, R0 = 2.12, DR = .29, ST = .165, RI = i => R0 + i * DR, ZI = i => HP + .10 + i * ST, A0 = 177.5 * PI / 180, A1 = 2.5 * PI / 180, LUECKE = 2.7 * PI / 180;
const SITZE = [];
{const summe = PARTEI.reduce((a, p) => a + p.n, 0) + 1, frei = A0 - A1 - LUECKE * (PARTEI.length - 1), rs = [...Array(REIHEN).keys()].map(RI), rsum = rs.reduce((x, y) => x + y); let a = A0;
  for (const p of PARTEI) {
    const ssw = p.name === 'Grüne' ? 1 : 0, n = p.n + ssw, w = frei * n / summe, roh = rs.map(r => n * r / rsum), k = roh.map(Math.floor), rest = n - k.reduce((x, y) => x + y); roh.map((v, i) => [v - k[i], i]).sort((x, y) => y[0] - x[0]).slice(0, rest).forEach(([, i]) => k[i]++);
    p.a = a; p.b = a - w; p.m = a - w / 2; const T = []; k.forEach((m, i) => {for (let j = 0; j < m; j++) T.push({p, i, j, m, w: a - w * (j + .5) / m, f: ssw && i === REIHEN - 1 && j === 0 ? '#2f4a86' : p.f});});
    [...T].sort((x, y) => y.i - x.i || (p.name === 'SPD' ? y.j - x.j : x.j - y.j)).slice(0, p.weg).forEach(s => {s.weg = true;}); SITZE.push(...T); a -= w + LUECKE;}}
console.log('INFO Sitze', SITZE.length, 'frei', SITZE.filter(s => s.weg).length, PARTEI.map(p => `${p.name} ${SITZE.filter(s => s.p === p && !s.weg).length}`).join(', '));

// Ein Sitz: Sitzfläche und Lehne aus einem Stück, Vorderseite zeigt zur Mitte (hier −y), Breite .152
const PROFIL = [[-.100, 0], [.100, 0], [.118, .235], [.062, .235], [.050, .092], [-.100, .080]], SB = .152;
const YZ = new THREE.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0));
const sitzGeo = (() => {const f = .011, s = new THREE.Shape(PROFIL.map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(s, {depth: SB - 2 * f, bevelEnabled: true, bevelSize: f, bevelThickness: f, bevelOffset: -f, bevelSegments: 2}); g.translate(0, 0, -SB / 2 + f); g.applyMatrix4(YZ); return g;})();
const kanteGeo = (() => {
  const G = [], r = .0046, e = (a, b) => {const A = V(...a), Z = V(...b), g = new THREE.CylinderGeometry(r, r, A.distanceTo(Z) + r, 5, 1); g.applyMatrix4(new THREE.Matrix4().compose(A.clone().add(Z).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), Z.clone().sub(A).normalize()), V(1, 1, 1))); G.push(g.toNonIndexed());};
  PROFIL.forEach((p, i) => {const q = PROFIL[(i + 1) % PROFIL.length]; for (const s of [-1, 1]) e([s * SB / 2, ...p], [s * SB / 2, ...q]); e([-SB / 2, ...p], [SB / 2, ...p]);}); return mergeGeometries(G);})();
const HUB = +(Q.get('hub') || 1);
const platz = (s, dr = 0, dz = 0, kipp = 0, dreh = 0) => {const r = RI(s.i) + dr; return new THREE.Matrix4().compose(V(Math.cos(s.w) * r, Math.sin(s.w) * r, ZI(s.i) + dz), new THREE.Quaternion().setFromEuler(new THREE.Euler(kipp, 0, s.w - PI / 2 + dreh, 'ZYX')), V(1, 1, 1));};
const glasMat = new THREE.MeshPhysicalMaterial({color: '#fff', roughness: .34, metalness: 0, clearcoat: .8, clearcoatRoughness: .12, envMapIntensity: .9});
glasMat.onBeforeCompile = s => {   // Satinglas: Licht steht im Körper, Kanten heller
  s.vertexShader = 'varying vec3 vO;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vO = position;');
  s.fragmentShader = 'varying vec3 vO;\n' + s.fragmentShader.replace('#include <emissivemap_fragment>', `{ float k = smoothstep(.052, .076, abs(vO.x)); k = max(k, smoothstep(.205, .235, vO.z)); float fr = pow(1. - clamp(dot(normalize(vViewPosition), normal), 0., 1.), 2.4); vec3 c = diffuseColor.rgb;
    float t = smoothstep(.02, .235, vO.z);
    totalEmissiveRadiance += c * (.02 + .34 * t * t) + (c * .9 + vec3(.035, .038, .045)) * (k * (.10 + .40 * t) + fr * .60); }`).replace('#include <color_fragment>', `#include <color_fragment>\n diffuseColor.rgb *= .50 + .34 * smoothstep(.0, .22, vO.z);`);};
const fest = SITZE.filter(s => !s.weg), hoch = SITZE.filter(s => s.weg), solide = [], geist = [];
hoch.forEach(s => {
  const spd = s.p.name === 'SPD', u = spd ? 1 - (s.j + .5) / s.m : (s.j + .5) / s.m, wel = .5 + .5 * Math.sin(u * 5.2 + s.i * .9 + (spd ? 1 : 0)), letzte = s.i === (spd ? 9 : 8);
  s.fort = HUB * (letzte ? .10 + .16 * wel : (s.i === REIHEN - 1 ? (spd ? .56 : .72) : .36) + .05 * wel + (spd ? .13 : .095) * (s.j % 3)); (letzte ? solide : geist).push(s);});
function sitze(L0, m, mat) {const o = new THREE.InstancedMesh(sitzGeo, mat, L0.length); L0.forEach((s, i) => {o.setMatrixAt(i, m(s)); o.setColorAt(i, new THREE.Color(s.f));}); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; scene.add(o); return o;}
sitze(fest, s => platz(s), glasMat); sitze(solide, s => platz(s, .10 * s.fort, 1.15 * s.fort, -1.6 * s.fort), glasMat);
const HUBH = 1.95, geistLage = s => platz(s, .30 * s.fort, HUBH * s.fort, -.16 * s.fort + .08 * Math.sin(s.j * 1.7 + s.i), .22 * Math.sin(s.j * 2.3 + s.i)).multiply(new THREE.Matrix4().makeScale(...Array(3).fill(1 + .52 * s.fort))), SCHWEBE = [];
const ROTG = '#ff4b50', GRAUG = '#cdd8e8';
for (const [geo, nurKante] of [[sitzGeo, 0], [kanteGeo, 1]]) {
  const g = geo.clone(), al = new Float32Array(geist.length); geist.forEach((s, i) => {al[i] = 1.25 - .55 * s.fort;}); g.setAttribute('al', new THREE.InstancedBufferAttribute(al, 1));
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute float al; varying float a; varying vec3 n, p, c; void main(){ a = al; c = instanceColor; vec4 m = modelViewMatrix * instanceMatrix * vec4(position, 1.); p = m.xyz; n = normalMatrix * mat3(instanceMatrix) * normal; gl_Position = projectionMatrix * m; }',
    fragmentShader: nurKante ? 'varying float a; varying vec3 n, p, c; void main(){ gl_FragColor = vec4(c * a * 1.15, 1.); }' : 'varying float a; varying vec3 n, p, c; void main(){ vec3 m = normalize(n); if (!gl_FrontFacing) discard; float f = pow(1. - abs(dot(m, normalize(-p))), 1.6); gl_FragColor = vec4(c * a * (.10 + .85 * pow(max(dot(m, normalize(vec3(-.25, .93, .25))), 0.), 1.5) + .20 * f), 1.); }'});
  const o = new THREE.InstancedMesh(g, m, geist.length); geist.forEach((s, i) => {o.setMatrixAt(i, geistLage(s)); o.setColorAt(i, new THREE.Color(s.p.name === 'SPD' ? ROTG : GRAUG));}); o.frustumCulled = false; o.renderOrder = 4; scene.add(o); SCHWEBE.push(o);}
{const P = [], C = [], rx = V().setFromMatrixColumn(cam.matrixWorld, 0), c0 = {SPD: new THREE.Color(ROTG), 'CDU/CSU': new THREE.Color(GRAUG)};     // feine Lichtspur vom leeren Platz zum schwebenden Umriss
  for (const s of geist) {const a = V().setFromMatrixPosition(platz(s)), b = V().setFromMatrixPosition(geistLage(s)), w = .0055, c = c0[s.p.name], q = [a.clone().addScaledVector(rx, -w), a.clone().addScaledVector(rx, w), b.clone().addScaledVector(rx, w), b.clone().addScaledVector(rx, -w)]; for (const j of [0, 1, 2, 0, 2, 3]) {P.push(...q[j].toArray()); const e = j > 1 ? .30 : .015; C.push(c.r * e, c.g * e, c.b * e);}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); const o = new THREE.Mesh(g, new THREE.MeshBasicMaterial({vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide})); o.renderOrder = 3; scene.add(o); SCHWEBE.push(o);}
for (const s of hoch) mit(platz(s, 0, .003), () => {for (const [w, d, x, y] of [[SB, .008, 0, -.10], [SB, .008, 0, .10], [.008, .2, -SB / 2, 0], [.008, .2, SB / 2, 0]]) kiste('glut', [.55, .66, .85], [w, d, .004], [x, y, 0], .001, [0, 0, 0], 1);});   // leerer Platz

// ---------- Stufen und Podest ----------
const STUFE = '#a9b4c6';
for (let i = 0; i < REIHEN; i++) ring('stufe', STUFE, RI(i) - DR / 2, RI(i) + DR / 2 - .002, A1 - .022, A0 + .022, HP, ZI(i), .006, 80);
{const r = RI(REIHEN - 1) + DR / 2, z = ZI(REIHEN - 1); ring('dunkel', '#141c2c', r + .004, r + .10, A1 - .022, A0 + .022, HP, z + .05, .01, 90); ring('glut', [1.5, 1.8, 2.3], r + .035, r + .069, A1 - .02, A0 + .02, z + .048, z + .060, .002, 90); ring('dunkel', '#141c2c', R0 - DR / 2 - .05, R0 - DR / 2 - .004, A1 - .022, A0 + .022, HP, HP + .13, .008, 60);}
for (const [al, s] of [[A1 - .022, 1], [A0 + .022, -1]]) mit(new THREE.Matrix4().makeBasis(V(Math.cos(al) * s, Math.sin(al) * s, 0), V(-Math.sin(al) * s, Math.cos(al) * s, 0), V(0, 0, 1)), () => {   // x nach außen (rechts) bzw. innen (links), y nach hinten
  const a = R0 - DR / 2 - .05, b = RI(REIHEN - 1) + DR / 2 + .10, P = [[a, HP], [b, HP], [b, ZI(REIHEN - 1) + .055]], K = []; for (let i = REIHEN - 1; i >= 0; i--) {const x = RI(i) - DR / 2 - .012, z = ZI(i) + .02; P.push([x, z]); K.push([x, z]); const u = i ? ZI(i - 1) + .02 : HP + .13; P.push([x, u]); K.push([x, u]);} P.push([a, HP + .13]);
  const sh = new THREE.Shape(P.map(p => new THREE.Vector2(p[0] * s, p[1]))); const g = new THREE.ExtrudeGeometry(sh, {depth: .035, bevelEnabled: true, bevelSize: .004, bevelThickness: .006, bevelOffset: -.004, bevelSegments: 2}); g.applyMatrix4(XZ); add('wange', g, '#5d6a83', L([0, -.012, 0]));
  for (let i = 0; i < K.length - 1; i++) {const [p, q] = [K[i], K[i + 1]], w = Math.abs(p[0] - q[0]), h = Math.abs(p[1] - q[1]); kiste('glut', [.95, 1.2, 1.7], [w + .014, .010, h + .014], [s * ((p[0] + q[0]) / 2 + .045), -.056, (p[1] + q[1]) / 2 - .045], .003, [0, 0, 0], 1);}
  for (let i = 1; i < 6; i++) {const x = a + (b - a) * i / 6, top = ZI(cl(Math.floor((x - R0 + DR / 2) / DR), 0, REIHEN - 1)) - .12; kiste('fuge', '#10182a', [.012, .006, top - HP], [s * x, -.055, (HP + top) / 2], .002, [0, 0, 0], 1);} kiste('glut', [.8, 1.05, 1.6], [b - a - .06, .010, .014], [s * (a + b) / 2, -.056, HP + .05], .003, [0, 0, 0], 1);});
const PR = 5.95; ring('dunkel', '#0c1424', 0, PR + .02, 0, 2 * PI, .20, HP - .004, .012, 140); ring('glut', [1.5, 1.85, 2.5], 0, PR - .03, 0, 2 * PI, .172, .198, 0, 140); ring('dunkel', '#0a1120', 0, PR - .05, 0, 2 * PI, .14, .19, 0, 140);
ring('dunkel', '#0c1424', 0, PR + .52, 0, 2 * PI, .045, .15, .012, 140); ring('glut', [.62, .80, 1.15], 0, PR + .47, 0, 2 * PI, .018, .045, 0, 140);

// ---------- Boden und Podestfläche: polierte Flächen mit echter Spiegelung ----------
const schnitt = new THREE.Plane(V(0, 0, 1), 1000);
function polier(h, geo, istPodest) {
  const rt = new THREE.WebGLRenderTarget(W * .6, H * .6, {type: THREE.HalfFloatType}), U = {tR: {value: rt.texture}, tm: {value: new THREE.Matrix4()}, saat: {value: 0}, an: {value: 1}}, m = new THREE.MeshStandardMaterial({color: '#fff', roughness: .5, metalness: 0, envMapIntensity: 0});
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vW = position;');
    s.fragmentShader = `varying vec3 vW; uniform sampler2D tR; uniform mat4 tm; uniform float saat, an; float h1(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
      float n2(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1,0)), f.x), mix(h1(i + vec2(0,1)), h1(i + vec2(1,1)), f.x), f.y); } float li(float d, float w){ return 1. - smoothstep(w * .6, w, abs(d)); }\n` + s.fragmentShader
      .replace('#include <map_fragment>', istPodest ? `float rr = length(vW.xy); diffuseColor.rgb = vec3(.016, .024, .044) * (.92 + .16 * n2(vW.xy * 9.));`
        : `float rr = length(vW.xy); vec2 qf = abs(fract(vW.xy / 1.6 + .5) - .5) * 1.6; float fu = max(li(qf.x, .008), li(qf.y, .008)); diffuseColor.rgb = vec3(.012, .019, .036) * (.85 + .3 * n2(vW.xy * 2.2)) * (1. - .6 * fu);`)
      .replace('#include <emissivemap_fragment>', `{ vec4 p = tm * vec4(vW, 1.); vec2 u = p.xy / p.w, fc = gl_FragCoord.xy; float a = h1(fc * .137 + saat * 1.71), b = h1(fc * .091 + saat * 2.93 + 5.); vec2 j = vec2(cos(6.2832 * a), sin(6.2832 * a)) * sqrt(-2. * log(max(b, 1e-3))) * .5;
          u += (vec2(n2(vW.xy * 1.7) - .5, n2(vW.xy * 1.7 + 9.) - .5) * vec2(.0022, .004) + j * vec2(.0040, .0105)) * ${istPodest ? '.62' : '1.'}; float ct = clamp(dot(normalize(vViewPosition), normal), 0., 1.), F = ${istPodest ? '.24' : '.26'} + .74 * pow(1. - ct, 4.);
          totalEmissiveRadiance += min(texture2D(tR, clamp(u, .002, .998)).rgb, vec3(2.0)) * F * an;
          ${istPodest ? 'totalEmissiveRadiance += vec3(.50, .66, 1.) * (li(rr - 5.74, .014) * 1.1 + li(rr - 1.80, .009) * .8);' : 'totalEmissiveRadiance += vec3(.42, .58, 1.) * (li(rr - 7.6, .016) * .85 + li(rr - 7.75, .007) * .35 + li(rr - 9.4, .010) * .35);'} }`);};
  m.customProgramCacheKey = () => 'polier' + istPodest; const o = new THREE.Mesh(geo, m); o.receiveShadow = true; scene.add(o); return {o, rt, U, h};}
const bodenG = new THREE.PlaneGeometry(60, 60), podG = new THREE.CircleGeometry(PR, 140); podG.translate(0, 0, HP);
const BODEN = polier(0, bodenG, false), PODEST = polier(HP, podG, true);

// ---------- Zahlen 328 → 245 ----------
const ZY = -2.36, ZG = 1.68, koerper = (geo, vorn, seite, x, y, z) => {const o = new THREE.Mesh(geo, [vorn, seite]); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; scene.add(o); return o;};
const stahl = new THREE.MeshStandardMaterial({color: '#aab6c8', roughness: .24, metalness: .92, envMapIntensity: 1.25}), stahlD = new THREE.MeshStandardMaterial({color: '#66748c', roughness: .30, metalness: .9, envMapIntensity: 1.0});
const hellF = new THREE.MeshStandardMaterial({color: '#ffffff', roughness: .35, emissive: '#eaf2ff', emissiveIntensity: .60}), mattF = new THREE.MeshStandardMaterial({color: '#8fa0ba', roughness: .30, metalness: .25, emissive: '#8fa3c4', emissiveIntensity: .30});
{const a = wort('328', ZG, .26, .026, {sperr: -.012}), b = wort('245', ZG, .26, .026, {sperr: -.012}), ba = a.userData.breite, bb = b.userData.breite, pf = 1.02, l = .36, ges = ba + bb + pf + 2 * l, x0 = -ges / 2, xa = x0 + ba / 2, xb = x0 + ges - bb / 2, xp = x0 + ba + l + pf / 2;
  koerper(a, mattF, stahlD, xa, ZY, HP + .012); koerper(b, hellF, stahl, xb, ZY, HP + .012);
  const s = new THREE.Shape([[-.51, -.075], [.18, -.075], [-.06, -.315], [.145, -.315], [.51, 0], [.145, .315], [-.06, .315], [.18, .075], [-.51, .075]].map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(s, {depth: .16, bevelEnabled: true, bevelSize: .012, bevelThickness: .02, bevelOffset: -.012, bevelSegments: 3}); g.applyMatrix4(XZ); koerper(g, hellF, stahl, xp, ZY - .04, HP + .012 + ZG * .364);
  stab('chrom', '#c5cfdd', [xp - .1, ZY - .12, HP], [xp - .1, ZY - .12, HP + ZG * .33], .014);
  for (const [x, w, z1, z2, k] of [[xa + .06, ba * .85, 'Union + SPD', 'Wahl 2025', .62], [xb - .06, bb * .85, 'Union + SPD', 'laut Umfragen', 1]]) {   // Glastafel davor
    const y = -3.90, h = .62; kiste('glas', '#27406e', [w, .035, h], [x, y, HP + h / 2 + .012], .008); kiste('glut', [.9 * k + .2, 1.1 * k + .2, 1.5 * k + .2], [w - .04, .012, .010], [x, y - .012, HP + h + .006], .002); for (const q of [-1, 1]) kiste('chrom', '#c5cfdd', [.10, .16, .05], [x + q * (w / 2 - .28), y, HP + .025], .012);
    add('text', wort(z1, .325, .008, 0, {g: 800}), k === 1 ? '#ffffff' : '#c3cfe2', L([x, y - .020, HP + .335])); add('text', wort(z2, .235, .006, 0, {g: 600}), k === 1 ? '#a9c8ff' : '#93a6c8', L([x, y - .020, HP + .085]));}}

// ---------- Parteinamen über dem Halbrund ----------
const zurK = (x, y) => Math.atan2(cam.position.x - x, -(cam.position.y - y));
for (const p of PARTEI) {
  const r = RI(REIHEN - 1) + .62, x = Math.cos(p.m) * r, rein = Math.abs(Math.cos(p.m)) > .8 ? -Math.sign(x) * (p.name === 'AfD' ? .30 : .52) : 0, y = Math.sin(p.m) * r, z0 = ZI(REIHEN - 1) + .05, z = z0 + (p.weg ? 2.42 : .50), g = wort(p.name + (p.weg ? '  \u2212' + p.weg : ''), .44, .03, .004), b = g.userData.breite;
  mit(L([x, y, z], [0, 0, zurK(x, y) * .8]).multiply(L([rein, 0, 0])), () => {add('text', g, '#ffffff'); kiste('textF', new THREE.Color(p.name === 'CDU/CSU' ? '#59626e' : p.f).toArray(), [b, .03, .055], [0, -.015, -.13], .006);}); stab('chrom', '#8fa0bc', [x, y + .02, z0 - .8], [x, y + .02, z - .16], .008);}

// ---------- Glaspult in der Mitte ----------
{const b = [PI * 1.18, PI * 1.82], c = 1.75; mit(L([0, c - .62, HP], [0, 0, 0], [.92, 1, .94]), () => {
  ring('glas', '#7fa6d8', c - .36, c + .10, ...b, 1.02, 1.055, .006, 40); ring('glut', [.9, 1.15, 1.6], c + .085, c + .105, ...b, 1.028, 1.044, .001, 40); ring('glas', '#1d3a70', c - .02, c + .01, b[0] + .06, b[1] - .06, .16, .98, .004, 40); ring('glut', [.55, .8, 1.5], c - .03, c + .02, b[0] + .06, b[1] - .06, .120, .140, .001, 40); ring('dunkel', '#0f1828', c - .22, c + .04, b[0] + .05, b[1] - .05, 0, .11, .008, 40);
  for (const [t, w, h, col, art] of [[.30, .21, .297, '#f4f5f7', 'papier'], [.345, .21, .297, '#e9ecf1', 'papier'], [.62, .19, .26, '#0a0d14', 'dunkel']]) {const a = b[0] + (b[1] - b[0]) * t; kiste(art, col, [w, h, .008], [Math.cos(a) * (c - .13), Math.sin(a) * (c - .13), 1.064 + t * .01], .003, [0, 0, a + PI / 2 + (t - .33) * 1.2]);}
  {const a = b[0] + (b[1] - b[0]) * .78; zyl('glas', '#cfe2ff', .033, .038, .13, [Math.cos(a) * (c - .16), Math.sin(a) * (c - .16), 1.125]);} for (const t of [0, 1]) {const a = b[0] + .06 + (b[1] - b[0] - .12) * t; kiste('glut', [.55, .8, 1.4], [.012, .012, .84], [Math.cos(a) * c, Math.sin(a) * c, .57], .003, [0, 0, a]);}
  for (const t of [.10, .5, .90]) {const a = b[0] + (b[1] - b[0]) * t; zyl('chrom', '#d7dee8', .022, .022, .92, [Math.cos(a) * (c - .2), Math.sin(a) * (c - .2), .56]);}});}

// ---------- LED-Wand und Studiobau ----------
const WR = 12.4, WA = 38.6 * PI / 180, WZ0 = .75, WZ1 = 8.5;
{const n = 120, P = [], U = [], I = []; for (let i = 0; i <= n; i++) {const a = -WA + 2 * WA * i / n; for (const z of [WZ0, WZ1]) {P.push(Math.sin(a) * WR, Math.cos(a) * WR, z); U.push(a * WR, z - WZ0);} if (i < n) {const k = i * 2; I.push(k, k + 2, k + 1, k + 1, k + 2, k + 3);}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
  scene.add(new THREE.Mesh(g, new THREE.ShaderMaterial({side: THREE.DoubleSide, uniforms: {t: {value: 0}}, vertexShader: 'varying vec2 q; void main(){ q = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec2 q; uniform float t; float h(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); } float n(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1,0)), f.x), mix(h(i + vec2(0,1)), h(i + vec2(1,1)), f.x), f.y); } float li(float d, float w){ return 1. - smoothstep(w * .5, w, abs(d)); }
      void main(){ vec2 c = vec2(q.x, q.y + .4); float r = length(c), a = atan(c.y, c.x); vec3 k = mix(vec3(.0045, .011, .034), vec3(.012, .040, .125), exp(-r * r / 40.)); k += vec3(.016, .060, .175) * exp(-pow((r - 4.6) / 2.1, 2.)) * .60; k *= .82 + .36 * n(vec2(a * 3. + 2., r * .35));
        for (int i = 0; i < 9; i++) { float fi = float(i), R = 5.4 + fi * .62 + (i > 4 ? .5 : 0.), d0 = h(vec2(fi, 3.)), g = smoothstep(.35, .75, n(vec2(a * (2.2 + d0 * 2.) + d0 * 40., fi * 7.))), m3 = mod(fi, 3.); k += vec3(.17, .36, .78) * li(r - R, m3 < .5 ? .030 : .016) * (.05 + .62 * g * g); if (m3 > .5 && m3 < 1.5) { float z = fract(a * R / .22); k += vec3(.20, .42, .85) * step(.34, z) * step(z, .66) * li(r - R - .22, .035) * .30 * g; } }
        float str = smoothstep(.60, .90, n(vec2(q.x * .22 + 4., q.y * 2.6))); k += vec3(.010, .032, .095) * str * .6;
        vec2 m = abs(fract(q / .5) - .5) * .5; float fu = max(1. - smoothstep(0., .012, .25 - m.x), 1. - smoothstep(0., .012, .25 - m.y)); k *= 1. - .30 * fu; float gr = dot(k, vec3(.25, .55, .2)); gl_FragColor = vec4(mix(vec3(gr), k, .86) * 1.12, 1.); }`})));}
{const a = PI / 2 - WA, b = PI / 2 + WA; ring('dunkel', '#0d1524', WR + .02, WR + .5, a - .01, b + .01, 0, WZ1 + .16, .01, 100); ring('dunkel', '#101a2c', WR - .22, WR + .1, a, b, 0, WZ0 - .10, .01, 100); ring('glut', [1.3, 1.65, 2.3], WR - .235, WR - .21, a, b, WZ0 - .19, WZ0 - .165, .001, 100); ring('dunkel', '#101a2c', WR - .10, WR + .1, a, b, WZ1, WZ1 + .16, .01, 100);
  for (const s of [-1, 1]) for (let i = 0; i < 16; i++) {const w = PI / 2 - s * (WA + .035 + i * .040), R = WR - .1 - (i % 2) * .10; mit(L([Math.cos(w) * R, Math.sin(w) * R, 0], [0, 0, w - PI / 2]), () => {kiste('holz', i % 2 ? '#4a3527' : '#5a4332', [.34, .24, 9.4], [0, 0, 4.7], .012); if (i % 4 === 1) kiste('glut', [2.3, 1.75, 1.1], [.026, .02, 8.6], [.235, -.10, 4.6], .004);});}}   // seitliche Lamellen mit Lichtfugen
{const o = new THREE.Mesh(new THREE.BoxGeometry(44, 44, 15), new THREE.MeshStandardMaterial({color: '#0b1322', roughness: .9, side: THREE.BackSide, envMapIntensity: .3})); o.position.set(0, 0, 7.4); scene.add(o);}   // Halle im Dunkeln

// ---------- Traversen, Scheinwerfer, Lichtkegel ----------
const KEGEL = [];
function traverse(a, b, w = .38) {
  const A = V(...a), Z = V(...b), l = A.distanceTo(Z), n = Math.round(l / w), d = Z.clone().sub(A).normalize(), q = V(0, 0, 1).cross(d).normalize(), P = (i, u, v) => A.clone().addScaledVector(d, l * i / n).addScaledVector(q, u * w / 2).add(V(0, 0, v * w / 2)).toArray();
  for (const u of [-1, 1]) for (const v of [-1, 1]) stab('metall', '#8a95a8', P(0, u, v), P(n, u, v), .024, 10); for (let i = 0; i < n; i++) {const k = i % 2 ? 1 : -1; for (const v of [-1, 1]) stab('metall', '#7b8699', P(i, k, v), P(i + 1, -k, v), .011, 6); for (const u of [-1, 1]) stab('metall', '#7b8699', P(i, u, k), P(i + 1, u, -k), .011, 6);}}
function scheinwerfer(p, z, {hell = 1, kegel = 0, gross = 1, art = 0} = {}) {
  const A = V(...p), d = V(...z).sub(A).normalize(), q = new THREE.Quaternion().setFromUnitVectors(V(0, 0, -1), d);
  stab('matt', '#0c0f15', [p[0], p[1], p[2] + .50], [p[0], p[1], p[2] + .22], .03); kiste('matt', '#11151d', [.44 * gross, .07, .05], [p[0], p[1], p[2] + .24], .01); for (const s of [-1, 1]) kiste('matt', '#11151d', [.03, .07, .34], [p[0] + s * .22 * gross, p[1], p[2] + .09], .01);
  mit(new THREE.Matrix4().compose(A, q, V(gross, gross, gross)), () => {
    if (art) {kiste('matt', '#141922', [.34, .34, .30], [0, 0, .04], .04, [0, 0, 0], 3); zyl('matt', '#0b0e14', .15, .17, .10, [0, 0, -.15]); for (let i = 0; i < 4; i++) mit(L([0, 0, -.2], [0, 0, i * PI / 2]), () => kiste('matt', '#0a0c11', [.30, .012, .20], [0, .22, -.07], .004, [.55, 0, 0]));}
    else {zyl('matt', '#141922', .155, .125, .40, [0, 0, .05]); zyl('matt', '#0b0e14', .17, .17, .07, [0, 0, -.16]); for (let i = 0; i < 5; i++) zyl('matt', '#1d2430', .145, .145, .012, [0, 0, .03 + i * .035]);}
    zyl('glut', [5.2 * hell, 5.8 * hell, 7 * hell], .125, .125, .012, [0, 0, -.202]);});
  if (kegel) {const lg = 9.5, o = new THREE.Mesh(new THREE.CylinderGeometry(.12, 1.05, lg, 40, 1, true), new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: {k: {value: kegel}}, vertexShader: 'varying vec3 n, p; varying float t; void main(){ t = uv.y; vec4 m = modelViewMatrix * vec4(position, 1.); p = m.xyz; n = normalMatrix * normal; gl_Position = projectionMatrix * m; }', fragmentShader: 'varying vec3 n, p; varying float t; uniform float k; void main(){ float a = abs(dot(normalize(n), normalize(-p))); gl_FragColor = vec4(vec3(.62, .78, 1.) * pow(a, 2.) * pow(t, 2.2) * k, 1.); }'}));
    o.position.copy(A).addScaledVector(d, lg / 2 + .2); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.clone().negate()); o.renderOrder = 6; scene.add(o); KEGEL.push(o);}}
traverse([-11, 5.4, 9.15], [11, 5.4, 9.15]); traverse([-11, 9.6, 9.9], [11, 9.6, 9.9]); for (const x of [-7.4, 7.4]) traverse([x, 5.6, 9.15], [x, 14, 9.6]);
[-7.6, -5.6, -3.7, -1.8, 0.1, 2.0, 3.9, 5.7, 7.6].forEach((x, i) => scheinwerfer([x, 5.4, 8.58], [x * .28, -.5 + (i % 2), 1], {hell: i % 2 ? .7 : 1, kegel: i % 2 ? 0 : .10, art: i % 2}));
[-6.6, -4.4, -2.2, 0, 2.2, 4.4, 6.6].forEach((x, i) => scheinwerfer([x, 9.6, 9.35], [x * .5, 2, 1], {hell: .55, art: (i + 1) % 2, gross: .9}));

// ---------- Kamerakran rechts oben ----------
mit(L([4.35, 3.1, 6.40], [0, 0, -.42]), () => {
  const e = [6.5, .9, .75]; for (const v of [-1, 1]) for (const u of [-1, 1]) stab('metall', '#3b4557', [.25, u * .05, .34 + v * .07], [e[0], e[1] + u * .13, e[2] + v * .17], .020, 8, .026);
  for (let i = 0; i < 16; i++) {const k = i % 2 ? 1 : -1, P = (t, v) => [.25 + (e[0] - .25) * t, e[1] * t - (.05 + .08 * t), .34 + (e[2] - .34) * t + v * (.07 + .10 * t)]; stab('metall', '#4a5568', P(i / 16, k), P((i + 1) / 16, -k), .010, 6);}
  rohr('matt', '#0a0d13', [[.1, 0, .46], [2, .3, .60], [4, .55, .80], [6.5, .9, 1.0]], .018, 30, 6); kiste('matt', '#10141c', [.34, .24, .20], [.12, 0, .34], .03); zyl('metall', '#5b667a', .07, .07, .26, [0, 0, .20]);
  for (const s of [-1, 1]) kiste('matt', '#10141c', [.05, .10, .52], [s * .21, 0, -.10], .015); kiste('matt', '#10141c', [.46, .10, .06], [0, 0, .13], .015);
  mit(L([0, 0, -.18], [-.55, 0, -.42]), () => {kiste('matt', '#171c26', [.27, .62, .30], [0, .06, 0], .03, [0, 0, 0], 3); zyl('matt', '#0b0e14', .105, .115, .34, [0, -.42, 0], [PI / 2, 0, 0]); kiste('matt', '#0b0e14', [.30, .10, .24], [0, -.62, 0], .02); zyl('chrom', '#33508a', .085, .085, .012, [0, -.675, 0], [PI / 2, 0, 0]); kiste('glut', [4.6, .16, .10], [.07, .03, .035], [0, -.28, .17], .008); kiste('matt', '#1b212c', [.12, .26, .10], [0, .10, .20], .02);});});

// ---------- Studiokamera mit Bedienung vorn rechts ----------
const KX = 2.72, KY = -7.92, KR = .34;
mit(L([KX, KY, 0], [0, 0, KR]), () => {
  zyl('matt', '#12161f', .44, .40, .16, [0, 0, .10]); for (let i = 0; i < 3; i++) {const a = i * 2.094 + .5; kiste('matt', '#0c0f15', [.22, .34, .16], [Math.cos(a) * .38, Math.sin(a) * .38, .09], .04, [0, 0, a]);} zyl('metall', '#8995a8', .12, .12, .55, [0, 0, .44]); zyl('metall', '#c3ccd9', .08, .08, .5, [0, 0, .82]);
  add('matt', new THREE.TorusGeometry(.30, .018, 10, 48), '#1c2330', L([0, 0, .74])); for (let i = 0; i < 3; i++) {const a = i * 2.094; stab('matt', '#1c2330', [0, 0, .74], [Math.cos(a) * .3, Math.sin(a) * .3, .74], .012);}
  kiste('matt', '#161b25', [.24, .34, .10], [0, 0, 1.12], .02); mit(L([0, 0, 1.36]), () => {
    kiste('matt', '#1a202b', [.28, .50, .34], [0, 0, 0], .03, [0, 0, 0], 3); kiste('matt', '#10141c', [.33, .56, .32], [0, .52, .01], .03, [0, 0, 0], 3); zyl('matt', '#0a0d13', .15, .16, .14, [0, .86, .01], [PI / 2, 0, 0]); kiste('metall', '#5b667a', [.05, .60, .03], [0, .05, .21], .008);
    for (const s of [-1, 1]) {stab('matt', '#0c0f15', [s * .12, -.2, -.14], [s * .27, -.62, -.10], .013); stab('gummi', '#0a0c10', [s * .27, -.60, -.10], [s * .285, -.72, -.09], .022);}
    kiste('matt', '#0c0f15', [.42, .06, .27], [0, -.20, .36], .015); kiste('glut', [4.4, .16, .1], [.10, .05, .04], [0, .30, .24], .01);});});
{const g = new THREE.PlaneGeometry(.37, .22); g.applyMatrix4(XZ); g.applyMatrix4(L([KX, KY, 0], [0, 0, KR]).multiply(L([0, -.232, 1.72]))); const c = document.createElement('canvas'); c.width = 370; c.height = 220; const x = c.getContext('2d'); x.fillStyle = '#0a1a3c'; x.fillRect(0, 0, 370, 220);
  for (const p of PARTEI) for (let r = 60; r < 130; r += 9) {x.strokeStyle = p.name === 'CDU/CSU' ? '#6a7482' : p.f; x.lineWidth = 6; x.beginPath(); x.arc(185, 170, r, -p.a, -p.b); x.stroke();} x.strokeStyle = 'rgba(255,255,255,.6)'; x.lineWidth = 2; x.strokeRect(18, 12, 334, 196); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; scene.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({map: t})));}   // Sucherbild
{const h = makeHuman({seed: 63, top: '#1b2130', pants: '#151923', skin: '#b9937b', hair: '#1d1a1c', shoes: '#0d0f14', hairStyle: 'short', garment: 'sweater', pose: 'stand', lod: 1.2}), J = h.J; J.shL.rotation.x = J.shR.rotation.x = -.62; J.elL.rotation.x = J.elR.rotation.x = -.85; J.torso.rotation.x = .06; J.head.rotation.x = .12;
  add('mensch', bake(h), null, new THREE.Matrix4().compose(V(KX + Math.sin(KR) * 1.02, KY - Math.cos(KR) * 1.02, 0), new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), KR + PI), V(5.1, 5.1, 5.1)).multiply(new THREE.Matrix4().makeRotationX(PI / 2)));}
rohr('gummi', '#0b0e14', [[KX, KY, .03], [KX + .8, KY - .6, .02], [KX + 1.4, KY - .2, .02], [KX + 3, KY - 1.2, .02]], .018, 50, 6);

// ---------- Materialien und Zusammenfassen ----------
const MA = {wange: {roughness: .36, metalness: .45, envMapIntensity: 1.0}, fuge: {roughness: .8}, stufe: {roughness: .38, envMapIntensity: .8}, dunkel: {roughness: .26, metalness: .35, envMapIntensity: .9}, holz: {roughness: .55, envMapIntensity: .7}, metall: {roughness: .34, metalness: .85}, chrom: {roughness: .14, metalness: .95, envMapIntensity: 1.3}, matt: {roughness: .48, metalness: .1}, gummi: {roughness: .6}, mensch: {roughness: .82}, glas: {roughness: .06, metalness: .1, transparent: true, opacity: .34, depthWrite: false, envMapIntensity: 1.8}};
for (const [k, T] of Object.entries(TEILE)) {
  const m = k === 'glut' ? new THREE.MeshBasicMaterial({vertexColors: true}) : new THREE.MeshStandardMaterial({vertexColors: true, ...(MA[k] || {roughness: .45})}), el = {text: '.72', textF: '1.1', stufe: '.10'}[k]; if (el) {m.onBeforeCompile = s => {s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += diffuseColor.rgb * ${el};`);}; m.customProgramCacheKey = () => 'e' + k;}
  const o = new THREE.Mesh(mergeGeometries(T, false), m); o.castShadow = !['glut', 'glas', 'text'].includes(k); o.receiveShadow = true; if (k === 'glas') o.renderOrder = 2; if (k === 'text') o.renderOrder = 5; scene.add(o);}
console.log('INFO Dreiecke', (Object.values(TEILE).flat().reduce((a, g) => a + g.attributes.position.count / 3, 0) + SITZE.length * sitzGeo.attributes.position.count / 3) | 0);

// ---------- Licht ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.toneMapping = THREE.NeutralToneMapping; renderer.clippingPlanes = [schnitt];
const flaeche = (c, k, g, weit) => {const l = new THREE.DirectionalLight(c, k); l.castShadow = true; l.shadow.mapSize.set(g, g); l.shadow.bias = -.0006; l.shadow.normalBias = .018; Object.assign(l.shadow.camera, {left: -weit, right: weit, top: weit, bottom: -weit, near: 1, far: 60}); scene.add(l, l.target); return l;};
const haupt = flaeche('#ffeacf', 2.75, 2048, 7.2), kuppel = flaeche('#c9d8f6', 1.0, 1024, 7.2), hemi = new THREE.HemisphereLight('#9db8ee', '#1a2238', .32); hemi.position.set(0, 0, 1); scene.add(hemi);
const spot = (c, I, p, z, a, pen) => {const l = new THREE.SpotLight(c, I, 0, a, pen, 2); l.position.set(...p); l.target.position.set(...z); scene.add(l, l.target); return l;};
spot('#8fb6ff', 520, [-6.5, 9, 8.5], [0, 2, 1.5], .5, .8); spot('#8fb6ff', 520, [6.5, 9, 8.5], [0, 2, 1.5], .5, .8); spot('#e4eaff', 270, [4.9, -3.4, 5.6], [KX + .15, KY - .5, 1.35], .24, .8); spot('#bcd3ff', 200, [8.5, 6, 9], [4.4, 3, 6.4], .4, .7); for (const q of [-1, 1]) for (const a of [40, 50, 60]) {const w = PI / 2 - q * a * PI / 180; spot('#ffd3a6', 46, [Math.cos(w) * (WR - 1.0), Math.sin(w) * (WR - 1.0), .1], [Math.cos(w) * (WR - .1), Math.sin(w) * (WR - .1), 4.2], .62, 1);}
{renderer.shadowMap.needsUpdate = true; KEGEL.concat(SCHWEBE).forEach(k => k.visible = false); haupt.position.set(-6, -11, 16); kuppel.position.set(4, 2, 18); const rt = new THREE.WebGLCubeRenderTarget(256, {type: THREE.HalfFloatType}), cc = new THREE.CubeCamera(.3, 100, rt); cc.position.set(0, -5.4, 3.4); scene.add(cc);
  const FLn = [[[-6, -9, 9], 7, 3, [3.0, 2.9, 2.7]], [[6, -9, 9], 7, 3, [2.4, 2.6, 3.0]], [[0, 2, 9.8], 12, 1.2, [2.4, 2.7, 3.3]], [[9, -4, 4], 1.0, 7, [1.6, 2.1, 3.2]], [[-9, -4, 4], 1.0, 7, [1.6, 2.1, 3.2]]].map(([p, b, h, c]) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(b, h), new THREE.MeshBasicMaterial({color: new THREE.Color(...c), side: THREE.DoubleSide})); m.up.set(0, 0, 1); m.position.set(...p); m.lookAt(0, 0, 1); scene.add(m); return m;});   // Lichtwannen, nur in den Spiegelungen
  cc.updateMatrixWorld(); BODEN.U.an.value = PODEST.U.an.value = 0; cc.update(renderer, scene); BODEN.U.an.value = PODEST.U.an.value = 1; scene.environment = new THREE.PMREMGenerator(renderer).fromCubemap(rt.texture).texture; scene.environmentIntensity = .85; KEGEL.concat(SCHWEBE).forEach(k => k.visible = true); scene.remove(cc, ...FLn);}

// ---------- Belichtung ----------
const rtA = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType}), sum = new THREE.WebGLRenderTarget(W, H, {type: THREE.FloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter});
const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), blatt = (fs, u, o = {}) => {const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false, ...o}))); return {s, u};};
const plus = blatt('varying vec2 vUv; uniform sampler2D t; uniform float k; void main(){ gl_FragColor = vec4(min(max(texture2D(t, vUv).rgb, 0.), vec3(8.)) * k, 1.); }', {t: {value: rtA.texture}, k: {value: 1 / N}}, {blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor});
const vcam = new THREE.PerspectiveCamera(), bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
function spiegel(F) {
  const v = cam.position, z = V(); cam.getWorldDirection(z); vcam.position.set(v.x, v.y, 2 * F.h - v.z); vcam.up.set(0, 0, 1); vcam.lookAt(v.x + z.x, v.y + z.y, 2 * F.h - v.z - z.z); vcam.projectionMatrix.copy(cam.projectionMatrix); vcam.projectionMatrixInverse.copy(cam.projectionMatrixInverse); vcam.near = cam.near; vcam.far = cam.far; vcam.updateMatrixWorld(); F.U.tm.value.copy(bias).multiply(vcam.projectionMatrix).multiply(vcam.matrixWorldInverse);
  BODEN.o.visible = PODEST.o.visible = false; KEGEL.forEach(k => k.visible = false); schnitt.constant = -F.h - .002; renderer.setRenderTarget(F.rt); renderer.setClearColor('#050a16', 1); renderer.clear(); renderer.render(scene, vcam); schnitt.constant = 1000; BODEN.o.visible = PODEST.o.visible = true; KEGEL.forEach(k => k.visible = true);}
const pos = cam.position.clone(), right = V().setFromMatrixColumn(cam.matrixWorld, 0), up = V().setFromMatrixColumn(cam.matrixWorld, 1), P = cam.projectionMatrix, hh = Math.tan(cam.fov * PI / 360), hw = hh * W / H, mitte = V(0, .6, .8), hd = V(-.42, -.62, 1).normalize(), hu = V(0, 0, 1).cross(hd).normalize(), hv = hd.clone().cross(hu);
renderer.setRenderTarget(sum); renderer.setClearColor(0, 0); renderer.clear(); const gl = renderer.getContext(), fertig = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); let t0 = 0;
for (let i = 0; i < N; i++) {
  if (i === 8) {renderer.setRenderTarget(null); fertig(); t0 = performance.now();}
  const h2 = halton(i + 1, 2), h3 = halton(i + 1, 3), h5 = halton(i + 1, 5), h7 = halton(i + 1, 7), sz = Math.sqrt(1 - (i + .5) / N * .9), sr = Math.sqrt(1 - sz * sz), sa = 2 * PI * ((i * .61803399) % 1), rs = Math.sqrt(h2) * .14, ra = 2 * PI * h3;
  haupt.target.position.copy(mitte); haupt.position.copy(mitte).addScaledVector(hd.clone().addScaledVector(hu, Math.cos(ra) * rs).addScaledVector(hv, Math.sin(ra) * rs).normalize(), 28); kuppel.target.position.copy(mitte); kuppel.position.copy(mitte).add(V(Math.cos(sa) * sr, Math.sin(sa) * sr, sz).multiplyScalar(28)); renderer.shadowMap.needsUpdate = true; BODEN.U.saat.value = PODEST.U.saat.value = i * 1.37 + .5;
  cam.position.copy(pos); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); if (i < 2) {spiegel(BODEN); spiegel(PODEST);} else spiegel(i % 2 ? BODEN : PODEST);
  const la = 2 * PI * ((i * .75487766) % 1), lr = Math.sqrt((i + .5) / N) * KAM.blende, lx = Math.cos(la) * lr, ly = Math.sin(la) * lr; cam.position.copy(pos).addScaledVector(right, lx).addScaledVector(up, ly); cam.updateMatrixWorld(); P.elements[8] += -lx / (KAM.d * hw) + (h5 - .5) * 2 / W; P.elements[9] += -ly / (KAM.d * hh) + (h7 - .5) * 2 / H; cam.projectionMatrixInverse.copy(P).invert();
  renderer.setRenderTarget(rtA); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, cam); renderer.autoClear = false; renderer.setRenderTarget(sum); renderer.render(plus.s, oc); renderer.autoClear = true; if (i % 8 === 7) await new Promise(r => setTimeout(r));}
renderer.setRenderTarget(null); fertig(); console.log('INFO ms je Teilbild', ((performance.now() - t0) / Math.max(1, N - 8)).toFixed(1));

// ---------- Lichthof und Entwicklung ----------
const hell = blatt('varying vec2 vUv; uniform sampler2D t; void main(){ vec3 s = vec3(0.); vec2 e = vec2(1. / 1080., 1. / 1920.); for (int i = 0; i < 4; i++) { vec3 c = texture2D(t, vUv + e * (vec2(float(i / 2), float(i - 2 * (i / 2))) - .5)).rgb; float m = max(c.r, max(c.g, c.b)); s += c * smoothstep(.75, 2.0, m); } gl_FragColor = vec4(s / 4., 1.); }', {t: {value: sum.texture}});
const wisch = blatt('varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -8; i <= 8; i++) { float g = exp(-float(i * i) / 22.); s += texture2D(t, vUv + d * float(i)).rgb * g; w += g; } gl_FragColor = vec4(s / w, 1.); }', {t: {value: null}, d: {value: new THREE.Vector2()}}), HOF = []; let quelle = null;
for (let i = 0; i < 6; i++) {const w = Math.round(W / 2 ** (i + 1)), h = Math.round(H / 2 ** (i + 1)), neu = () => new THREE.WebGLRenderTarget(w, h, {type: THREE.HalfFloatType, depthBuffer: false}), a = neu(), b = neu(); if (!i) {quelle = neu(); renderer.setRenderTarget(quelle); renderer.render(hell.s, oc);} wisch.u.t.value = quelle.texture; wisch.u.d.value.set(1 / w, 0); renderer.setRenderTarget(a); renderer.render(wisch.s, oc); wisch.u.t.value = a.texture; wisch.u.d.value.set(0, 1 / h); renderer.setRenderTarget(b); renderer.render(wisch.s, oc); HOF.push(b); quelle = b;}
const ende = blatt(`varying vec2 vUv; uniform sampler2D t, b0, b1, b2, b3, b4, b5; uniform float hell; void main(){ vec3 c = texture2D(t, vUv).rgb; vec3 g = texture2D(b0, vUv).rgb * .16 + texture2D(b1, vUv).rgb * .13 + texture2D(b2, vUv).rgb * .11 + texture2D(b3, vUv).rgb * .10 + texture2D(b4, vUv).rgb * .09 + texture2D(b5, vUv).rgb * .07; c = (c + g * .80) * hell; vec2 p = vUv - .5; c *= 1. - .34 * smoothstep(.25, .95, length(p * vec2(1.05, 1.1)) * 1.25);
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, 1.08); c += vec3(.0015, .003, .008); gl_FragColor = vec4(max(c, 0.), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  float r = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor.rgb += (r - .5) / 190.; }`, {t: {value: sum.texture}, ...Object.fromEntries(HOF.map((s, i) => ['b' + i, {value: s.texture}])), hell: {value: +(Q.get('hell') || 1.1)}}); renderer.setRenderTarget(null); renderer.render(ende.s, oc);
window.ready = true;
