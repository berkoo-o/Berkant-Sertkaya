// Stiltest Neuwahl 2: Plenarsaal als Architekturmodell aus Eiche, Ahorn und Messing. x rechts, y nach hinten, z oben, Saalradius rund 11.
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {Belichter, Kamera, bildTextur} from '../steuern_popup/src/szene.js';
const Q = new URLSearchParams(location.search), N = +(Q.get('n') || 32), PI = Math.PI, G = PI / 180;
if (Q.has('ohne')) document.body.classList.add('ohne');
await Promise.all(['800 60px "Inter Tight"', '600 60px "Inter Tight"', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f, 'Wäre 0123→')));
const V = (...a) => new THREE.Vector3(...a), scene = new THREE.Scene(), eins = V(1, 1, 1);
let saat = 7; const zz = (a = 0, b = 1) => {saat = (saat * 16807) % 2147483647; return a + (b - a) * saat / 2147483647;};
const ss = (a, b, x) => {x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x);};

// ---------- Holz: Maserung aus der Weltlage; achse 0/1/2 = Faser längs x/y/z, 3 = Faser läuft im Bogen um die Saalmitte ----------
const GL = `float hs(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float ns(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hs(i), hs(i + vec3(1,0,0)), f.x), mix(hs(i + vec3(0,1,0)), hs(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs(i + vec3(0,0,1)), hs(i + vec3(1,0,1)), f.x), mix(hs(i + vec3(0,1,1)), hs(i + vec3(1,1,1)), f.x), f.y), f.z); }`;
let mnr = 0;
function holz(hell, dunkel, {achse = 0, mass = 1, bohle = [0, 0], poren = 1, rauh = 0.5, lack = 0.25, ton = 0.12} = {}) {
  const m = new THREE.MeshPhysicalMaterial({color: '#fff', roughness: rauh, clearcoat: lack, clearcoatRoughness: 0.35}), a = new THREE.Color(hell), b = new THREE.Color(dunkel), id = mnr++, f = x => Number(x).toFixed(4), v3 = c => `vec3(${f(c.r)},${f(c.g)},${f(c.b)})`;
  m.onBeforeCompile = s => {
    s.vertexShader = 'varying vec3 vWe; varying float vI;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 w0 = vec4(transformed, 1.); vI = 0.;
      #ifdef USE_INSTANCING
        w0 = instanceMatrix * w0; vI = fract(float(gl_InstanceID) * .618034 + .13);
      #endif
      vWe = (modelMatrix * w0).xyz; }`);
    const lage = ['w.xyz', 'w.yxz', 'w.zxy', 'vec3(atan(w.x, w.y) * 7., length(w.xy), w.z)'][achse];
    s.fragmentShader = `varying vec3 vWe; varying float vI;\n${GL}\nfloat hMas;\n` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      { vec3 w = vWe; vec3 p = ${lage} * ${f(mass)}; float nr = vI * 9.; float fuge = 0.;
        ${bohle[1] ? `float br = ${f(bohle[1])}, ln = ${f(bohle[0])}; float j = floor(p.y / br); float q = p.x / ln + hs(vec3(j, 3., 1.)) * 7.; float k = floor(q); nr += hs(vec3(j, k, 5.)) * 9. + j * .37; vec2 e = vec2(abs(fract(q) - .5) * ln, abs(fract(p.y / br) - .5) * br); fuge = max(smoothstep(ln * .5 - .022, ln * .5 - .008, e.x), smoothstep(br * .5 - .022, br * .5 - .008, e.y));` : ''}
        p += vec3(nr * 5.3, nr * 2.1, nr * 3.7); float wa = ns(p * vec3(.35, 1.1, 1.1)) * 1.6;
        float ring = .5 + .5 * sin((p.y * 5.5 + p.z * 3.1 + wa * 5.) * 1.9); float fas = ns(p * vec3(.7, 13., 13.)) * .6 + ns(p * vec3(1.6, 31., 31.)) * .4;
        float por = smoothstep(.60, .86, ns(p * vec3(2.1, 38., 38.))) * ${f(poren)}; hMas = clamp(ring * .42 + fas * .62 - .08, 0., 1.);
        vec3 c = mix(${v3(a)}, ${v3(b)}, hMas); c *= 1. - por * .20; c *= 1. + (fract(nr * 1.37) - .5) * ${f(ton * 2)}; c *= 1. - fuge * .42; diffuseColor.rgb *= c; }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor + (hMas - .5) * .18, .05, 1.);');};
  m.customProgramCacheKey = () => 'holz' + id; return m;}
const M = {
  eiche: holz('#d6b48a', '#a68059', {achse: 0, bohle: [7, 1.15], rauh: 0.48}), eicheB: holz('#d6b388', '#a9825a', {achse: 3, bohle: [3.1, 0], rauh: 0.5}),
  stufe: holz('#e2c8a2', '#bd9a70', {achse: 3, bohle: [4.4, 0.5], rauh: 0.5, ton: 0.10}), boden: holz('#efe2c9', '#dac5a2', {achse: 0, bohle: [3.2, 0.42], rauh: 0.42, lack: 0.4, poren: .5, ton: .07}),
  ahorn: holz('#f4e9d6', '#dfcbac', {achse: 2, poren: .35, rauh: 0.5, ton: .06}), ahornX: holz('#f4e9d6', '#dfcbac', {achse: 0, poren: .35, rauh: 0.48}), ahornB: holz('#f1e5cf', '#d9c4a1', {achse: 3, poren: .35, rauh: 0.48}),
  nuss: holz('#85634a', '#503828', {achse: 0, rauh: 0.42, lack: .4}), nussB: holz('#886650', '#543c2b', {achse: 3, rauh: 0.42, lack: .4}), nussZ: holz('#80655a', '#4f3b32', {achse: 2, rauh: 0.42, lack: .4}),
  messing: new THREE.MeshPhysicalMaterial({color: '#dfb97a', metalness: 1, roughness: 0.25}), messingM: new THREE.MeshPhysicalMaterial({color: '#d9b46f', metalness: 1, roughness: 0.4}),
  lack: new THREE.MeshPhysicalMaterial({color: '#fff', roughness: 0.46, clearcoat: 0.35, clearcoatRoughness: 0.38}), dunkel: new THREE.MeshStandardMaterial({color: '#1d140d', roughness: 1}),
  papier: new THREE.MeshStandardMaterial({color: '#fbf8f0', roughness: 0.9}), glas: new THREE.MeshPhysicalMaterial({color: '#d3e8ee', transparent: true, opacity: 0.32, roughness: 0.05, vertexColors: true, metalness: 0, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 4}),
  laub: new THREE.MeshStandardMaterial({color: '#fff', roughness: 0.75}), licht: new THREE.MeshStandardMaterial({color: '#fff3d6', emissive: '#ffd890', emissiveIntensity: 1.1, roughness: .5})};
const add = (g, m, {wirft = true, nimmt = true} = {}) => {const o = new THREE.Mesh(g, m); o.castShadow = wirft; o.receiveShadow = nimmt; scene.add(o); return o;};
const viele = (g, m, L, F, o = {}) => {const I = new THREE.InstancedMesh(g, m, L.length); L.forEach((l, i) => {I.setMatrixAt(i, l); if (F) I.setColorAt(i, new THREE.Color(F[i]));}); I.castShadow = o.wirft ?? true; I.receiveShadow = true; I.frustumCulled = false; scene.add(I); return I;};
const lage = (x, y, z, rz = 0, s = 1, rx = 0, ry = 0) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'ZYX')), Array.isArray(s) ? V(...s) : V(s, s, s));
const pol = (r, a, z, s = 1, rx = 0, ry = 0) => lage(r * Math.cos(a), r * Math.sin(a), z, a - PI / 2, s, rx, ry);      // lokales +y zeigt nach außen
const box = (w, d, h, r = 0.03) => new RoundedBoxGeometry(w, d, h, 2, Math.min(r, w / 2.2, d / 2.2, h / 2.2)), dreh = (P, n = 20) => {const g = new THREE.LatheGeometry(P.map(p => new THREE.Vector2(...p)), n); g.rotateX(PI / 2); return g;};
const zyl = (r, h, n = 20, r2 = r) => {const g = new THREE.CylinderGeometry(r2, r, h, n); g.rotateX(PI / 2); return g;}, kugel = (r, n = 20) => new THREE.SphereGeometry(r, n, Math.round(n * .7));
const bogen = (r, a0, a1, n) => Array.from({length: n + 1}, (_, i) => {const a = a0 + (a1 - a0) * i / n; return new THREE.Vector2(r * Math.cos(a), r * Math.sin(a));});
function sektor(r0, r1, a0, a1, z0, z1, {fase = 0.02, loch = [], lr = 0.105, n} = {}) {n ??= Math.max(6, Math.ceil(Math.abs(a1 - a0) / G / 1.5)); const s = new THREE.Shape([...bogen(r1 - fase, a0, a1, n), ...bogen(r0 + fase, a1, a0, n)]); loch.forEach(([x, y]) => s.holes.push(new THREE.Path(Array.from({length: 18}, (_, i) => new THREE.Vector2(x + (lr + fase) * Math.cos(-i * 20 * G), y + (lr + fase) * Math.sin(-i * 20 * G))))));
  const g = new THREE.ExtrudeGeometry(s, {depth: z1 - z0 - 2 * fase, bevelEnabled: fase > 0, bevelThickness: fase, bevelSize: fase, bevelSegments: 2, steps: 1}); g.translate(0, 0, z0 + fase); return g;}
const rohr = (P, r, m, o) => add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, false, 'centripetal'), P.length * 3, r, 8), m, o), ringrohr = (R, z, a0, a1, r, m, o) => rohr(bogen(R, a0, a1, 60).map(p => V(p.x, p.y, z)), r, m, o);

// ---------- Saal ----------
const FARBE = {linke: '#b8558a', spd: '#c5434a', gruene: '#5f9561', union: '#474e57', afd: '#569fc0', ssw: '#34497c'};
const PART = [['linke', 64], ['spd', 120], ['gruene', 86], ['union', 208], ['afd', 152]], RAUS = {union: 62, spd: 21};      // Grüne 85 + 1 SSW-Stuhl in der letzten Reihe des Blocks
const NR = 12, R0 = 4.45, DR = 0.5, RR = i => R0 + i * DR, ZR = i => 0.16 + i * 0.235, GANG = 0.44, A0 = -5 * G, A1 = 185 * G;
const SR = Array.from({length: NR}, (_, i) => RR(i)).reduce((a, b) => a + b), SCHRITT = ((A1 - A0) * SR - NR * GANG * PART.length) / 630;
const sitze = [], gaenge = []; let wA = A1;
for (const [name, zahl] of PART) {const al = (zahl * SCHRITT + NR * GANG) / SR, a1 = wA, a0 = wA - al; wA = a0; gaenge.push(a0);
  const soll = Array.from({length: NR}, (_, i) => (al * RR(i) - GANG) / SCHRITT), ist = soll.map(Math.floor); let rest = zahl - ist.reduce((a, b) => a + b); soll.map((s, i) => [s - ist[i], i]).sort((a, b) => b[0] - a[0]).slice(0, rest).forEach(([, i]) => ist[i]++);
  for (let i = 0; i < NR; i++) {const g = GANG / 2 / RR(i), n = ist[i]; for (let k = 0; k < n; k++) {const u = (k + .5) / n; sitze.push({name, i, u, a: a1 - g - (al - 2 * g) * u, al, lift: 0});}}}
{const h = sitze.filter(s => s.name === 'gruene' && s.i === NR - 1); h[h.length >> 1].name = 'ssw';}
for (const [p, n] of Object.entries(RAUS)) sitze.filter(s => s.name === p).sort((a, b) => (b.i - 1.9 * Math.abs(b.u - .5) ** 3) - (a.i - 1.9 * Math.abs(a.u - .5) ** 3)).slice(0, n).forEach(s => {s.raus = true;});
const zaehl = {}; sitze.forEach(s => {zaehl[s.name] = (zaehl[s.name] || 0) + 1; if (s.raus) zaehl[s.name + '_raus'] = (zaehl[s.name + '_raus'] || 0) + 1;}); console.log(JSON.stringify({summe: sitze.length, ...zaehl}));

// Podeststufen mit echten Bohrungen
for (let i = 0; i < NR; i++) {const loch = sitze.filter(s => s.raus && s.i === i).map(s => [RR(i) * Math.cos(s.a), RR(i) * Math.sin(s.a)]);
  add(sektor(RR(i) - DR / 2, RR(i) + DR / 2 + (i === NR - 1 ? .55 : .03), A0, A1, 0, ZR(i), {loch, n: 130}), M.stufe);
  add(sektor(RR(i) - DR / 2 - .018, RR(i) - DR / 2 + .03, A0 + .001, A1 - .001, ZR(i) - .06, ZR(i) + .008, {fase: .006, n: 130}), M.messingM);}
{const L = sitze.filter(s => s.raus), P = s => [RR(s.i) * Math.cos(s.a), RR(s.i) * Math.sin(s.a)]; viele(new THREE.CircleGeometry(.13, 18), M.dunkel, L.map(s => lage(...P(s), ZR(s.i) - .26)), null, {wirft: false}); const c = new THREE.CylinderGeometry(.1, .1, .27, 20, 1, true); c.rotateX(PI / 2); const md = M.dunkel.clone(); md.side = THREE.DoubleSide; viele(c, md, L.map(s => lage(...P(s), ZR(s.i) - .15)), null, {wirft: false});
  const t = new THREE.TorusGeometry(.142, .03, 8, 28); viele(t, M.messing, L.map(s => lage(...P(s), ZR(s.i) + .006, 0, [1, 1, .9])));}

// Sitzstift: gedrechselter Zapfen (Ahorn), Messingkragen, runde Sitzfläche und gebogene Lehne in Parteifarbe
const gZapfen = dreh([[0, -.36], [.06, -.36], [.085, -.33], [.085, .02], [.06, .05], [.055, .11], [.1, .15], [0, .15]], 16), gKragen = dreh([[.08, .0], [.115, .004], [.115, .03], [.08, .04]], 16);
const gSitz = (() => {const s = dreh([[0, .13], [.12, .13], [.155, .15], [.165, .185], [.15, .215], [.11, .225], [0, .215]], 22), P = [], I = [], n = 20, b = 104 * G, pr = [[.158, 0], [.2, 0], [.203, .5], [.2, .93], [.18, 1], [.16, .93], [.155, .5]];
  for (let k = 0; k <= n; k++) {const f = -b + 2 * b * k / n, h = .13 + .40 * Math.pow(Math.max(0, Math.cos(f * .82)), .75) + .02; pr.forEach(([r, u]) => {const z = .15 + (h - .13) * u, lehn = 1 + .16 * u * Math.cos(f); P.push(Math.sin(f) * r, Math.cos(f) * r * lehn, z);});}
  const m = pr.length; for (let k = 0; k < n; k++) for (let j = 0; j < m; j++) {const a = k * m + j, c = k * m + (j + 1) % m; I.push(a, c, a + m, c, c + m, a + m);} for (const k of [0, n]) for (let j = 1; j < m - 1; j++) k ? I.push(k * m, k * m + j, k * m + j + 1) : I.push(0, j + 1, j);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const a = s.toNonIndexed(), c = g.toNonIndexed(); a.deleteAttribute('uv'); return mergeGeometries([a, c]);})();
gSitz.scale(.94, .94, 1);
// Welle: Höhe hängt am Winkel und an der Reihe, die Stifte ziehen dabei leicht zur Saalmitte
const hub = s => {const d = NR - 1 - s.i, v = s.name === 'spd' ? s.u * .95 - .47 : s.u * 1.35 - .93; return 1.5 + (s.name === 'spd' ? 1.15 : 1.55) * (.5 + .5 * Math.cos(2 * PI * v + d * .12)) + (2 - d) * .40;};
const mitte = p => {const L = sitze.filter(s => s.raus && s.name === p); return L.reduce((a, s) => a + s.a, 0) / L.length;}, MI = {union: mitte('union'), spd: mitte('spd')}, FAECHER = 1.17;      // die Welle fächert sich leicht auf, damit sich kein Stift berührt
const LS = sitze.map(s => {const r = RR(s.i); if (!s.raus) return pol(r, s.a, ZR(s.i), 1, 0, 0); const h = Math.max(.3, hub(s)), st = (hub({...s, u: s.u + .02}) - hub({...s, u: s.u - .02})) / .04; s.h = h; return pol(r - h * .08 - h * h * .045, MI[s.name] + (s.a - MI[s.name]) * FAECHER, ZR(s.i) + h, 1.03, .10 + zz(-.05, .05), Math.max(-.4, Math.min(.4, st * .04)) + zz(-.05, .05));});
{const P = LS.map(m => V().setFromMatrixPosition(m)); let k = 9; for (let i = 0; i < P.length; i++) for (let j = 0; j < i; j++) k = Math.min(k, P[i].distanceTo(P[j]) - (sitze[i].raus && sitze[j].raus ? .394 : .382)); console.log('kleinster Abstand zwischen Stühlen', k.toFixed(3));}
viele(gSitz, M.lack, LS, sitze.map(s => FARBE[s.name])); viele(gZapfen, M.ahorn, LS); viele(gKragen, M.messing, LS);

// Rückwand: Lamellen, Türen in den Gängen, Uhr, Tribüne mit gedrechselten Besuchern
const ZW = ZR(NR - 1), RW = 10.78, ZT = 5.95; add(sektor(RW, RW + .32, A0 - .012, A1 + .012, 0, ZT, {n: 140}), M.eicheB);
const tuer = [...gaenge.slice(0, 4)], L1 = [], L2 = []; for (let k = 0, n = 196; k <= n; k++) {const a = A0 + .02 + (A1 - A0 - .04) * k / n; if (tuer.some(t => Math.abs(t - a) < .075)) continue; L1.push(pol(RW - .05, a, (ZW + ZT) / 2));}
viele(box(.085, .13, ZT - ZW - .06, .02), M.ahorn, L1);
for (const t of tuer) {const R = RW - .05; scene.add(...[[1.36, .16, 2.05, 0, M.nussZ, 0], [.54, .2, 1.82, -.29, M.eicheB, 0], [.54, .2, 1.82, .29, M.eicheB, 0]].map(([w, d, h, x, m]) => {const o = new THREE.Mesh(box(w, d, h, .03), m); o.applyMatrix4(pol(R, t, ZW + h / 2).multiply(lage(x, 0, 0))); o.castShadow = o.receiveShadow = true; return o;}));
  viele(zyl(.022, .5, 10), M.messing, [-.07, .07].map(x => pol(R, t, ZW + .92).multiply(lage(x, -.15, 0)))); viele(box(.34, .03, .5, .02), M.messingM, [-.29, .29].map(x => pol(R, t, ZW + 1.35).multiply(lage(x, -.105, 0))));}
add(sektor(RW - .55, RW + .95, A0 - .02, A1 + .02, ZT, ZT + .22, {n: 140}), M.ahornB); add(sektor(RW - .57, RW - .5, A0 - .02, A1 + .02, ZT + .03, ZT + .19, {fase: .01, n: 140}), M.messingM);
{const n = 47, rr = RW - .45, z = ZT + .22; viele(zyl(.022, .62, 8), M.messing, Array.from({length: n + 1}, (_, k) => pol(rr, A0 + (A1 - A0) * k / n, z + .31))); ringrohr(rr, z + .62, A0, A1, .034, M.messing); ringrohr(rr, z + .33, A0, A1, .015, M.messing);}
const gFig = dreh([[0, 0], [.13, 0], [.15, .03], [.135, .1], [.085, .36], [.06, .44], [.09, .47], [.05, .5], [.09, .54], [.115, .62], [.1, .70], [.05, .755], [0, .765]], 18), HOLZ = ['#ffffff', '#e6c79c', '#c79b6c', '#f6ead6', '#a87b55', '#ddb98c'];
{const L = [], F = []; for (let k = 0; k < 74; k++) {if (zz() < .16) continue; const a = A0 + .05 + (A1 - A0 - .1) * k / 73 + zz(-.008, .008); L.push(pol(RW + .1 + (k % 2) * .42, a, ZT + .22 + (k % 2) * .16, zz(.86, 1.02), 0, 0)); F.push(HOLZ[Math.floor(zz(0, 6))]);} viele(gFig, M.ahorn, L, F); add(sektor(RW + .32, RW + .9, A0, A1, ZT + .2, ZT + .38, {n: 140}), M.eicheB);}

{const L = []; for (const t of tuer) for (let i = 1; i < NR; i++) L.push(pol(RR(i) - DR / 2 - .11, t, ZR(i - 1) + .058)); viele(box(.34, .22, .115, .015), M.ahorn, L);}
// Glaskuppel (aufgeschnitten): Messingrippen, Scheiben, Laternenring
const RK = RW + .8, ZK = ZT + .22, HK = 7.1, KP = (a, e) => V(RK * Math.cos(e) * Math.cos(a), RK * Math.cos(e) * Math.sin(a), ZK + HK * Math.sin(e)), EO = 86 * G, NM = 20, NE = 8;
for (let k = 0; k <= NM; k++) {const a = A0 + (A1 - A0) * k / NM, rand = k === 0 || k === NM; rohr(Array.from({length: 15}, (_, i) => KP(a, EO * i / 14)), rand ? .13 : .05, rand ? M.messing : M.messing);}
for (let j = 0; j <= NE; j++) {const e = EO * j / NE; rohr(bogen(RK * Math.cos(e), A0, A1, 60).map(p => V(p.x, p.y, ZK + HK * Math.sin(e))), j === 0 || j === NE ? .1 : .032, M.messing);}
{const P = [], C = []; for (let k = 0; k < NM; k++) for (let j = 0; j < NE; j++) {const hsP = zz(), a = A0 + (A1 - A0) * k / NM, b = A0 + (A1 - A0) * (k + 1) / NM, e = EO * j / NE, f = EO * (j + 1) / NE, q = [KP(a, e), KP(b, e), KP(b, f), KP(a, f)], m = q.reduce((s, p) => s.add(p), V()).multiplyScalar(.25), nn = V().subVectors(q[1], q[0]).cross(V().subVectors(q[3], q[0])).normalize(), kip = V(zz(-1, 1), zz(-1, 1), zz(-1, 1)).multiplyScalar(.02); q.forEach(p => {const d = V().subVectors(p, m); p.copy(m).addScaledVector(d, .965).addScaledVector(nn, d.dot(kip));}); for (const i of [0, 1, 2, 0, 2, 3]) {const h = .72 + .5 * hsP; P.push(q[i].x, q[i].y, q[i].z); C.push(h * .94, h, h * 1.03);}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeVertexNormals(); add(g, M.glas, {wirft: false, nimmt: false});
  const e = EO, r = RK * Math.cos(e), z = ZK + HK * Math.sin(e); add(sektor(r - .22, r + .1, 0, 2 * PI - .001, z - .04, z + .14, {n: 60}), M.messingM); viele(zyl(.03, .5, 8), M.messing, Array.from({length: 8}, (_, k) => pol(r - .08, k * 45 * G, z + .36))); add(dreh([[r + .12, 0], [r + .12, .06], [r * .7, .24], [r * .3, .36], [.08, .42], [.06, .62], [.12, .70], [.08, .79], [0, .82]], 40), M.messing).position.z = z + .6;}
// Schnittpfeiler vorn links und rechts
for (const a of [A0 - .035, A1 + .035]) {const o = add(box(.4, 1.36, ZK, .05), M.nussZ); o.applyMatrix4(pol(RW + .2, a, ZK / 2)); const k = add(box(.54, 1.5, .18, .04), M.messingM); k.applyMatrix4(pol(RW + .2, a, ZK + .02)); const f = add(box(.5, 1.46, .2, .04), M.messingM); f.applyMatrix4(pol(RW + .2, a, .12));}

// ---------- Grundplatte, Boden, Vorderbereich ----------
const YV = -5.9, YH = 12.6, XB = 12.0, HB = 2.1, platte = (rand, z0, z1, m, r = 1.1) => {const x = XB + rand, y0 = YV - rand, y1 = YH + rand, s = new THREE.Shape(); s.moveTo(-x + r, y0); s.lineTo(x - r, y0); s.absarc(x - r, y0 + r, r, -PI / 2, 0); s.lineTo(x, y1 - r); s.absarc(x - r, y1 - r, r, 0, PI / 2); s.lineTo(-x + r, y1); s.absarc(-x + r, y1 - r, r, PI / 2, PI); s.lineTo(-x, y0 + r); s.absarc(-x + r, y0 + r, r, PI, PI * 1.5); const g = new THREE.ExtrudeGeometry(s, {depth: z1 - z0 - .1, bevelThickness: .05, bevelSize: .05, bevelSegments: 3, curveSegments: 14}); g.translate(0, 0, z0 + .05); return add(g, m);};
platte(0, -.75, -.02, M.eiche); platte(-.12, -.86, -.72, M.messing); platte(.05, -HB + .2, -.84, M.nuss); platte(-.5, -HB, -HB + .22, M.dunkel);
{const g = new THREE.ExtrudeGeometry(new THREE.Shape(bogen(RW + .2, -31.5 * G, 211.5 * G, 160)), {depth: .05, bevelEnabled: false}); g.translate(0, 0, -.02); add(g, M.boden);}
// Schnittflächen der Stufen als senkrechte Ahornbretter
viele(box(.475, .05, 1, .008), M.ahorn, [A0, A1].flatMap(a => Array.from({length: NR}, (_, i) => pol(RR(i), a, ZR(i) / 2 + .01, [1, 1, ZR(i) - .05]).multiply(lage(0, 0, 0, PI / 2)))));
for (const [a, b] of [[-29.5 * G, A0 - .11], [A1 + .11, 209.5 * G]]) {add(sektor(RW, RW + .32, a, b, 0, .5, {}), M.ahornB); add(sektor(RW - .03, RW + .35, a, b, .5, .58, {fase: .012}), M.nussB);}
ringrohr(4.05, .035, -40 * G, 220 * G, .03, M.messing); ringrohr(2.2, .035, 0, 2 * PI, .02, M.messing);

// ---------- Präsidium, Rednerpult, Stenografentisch, Bänke (alles Naturholz, neutral) ----------
const lege = (g, m, x, y, z, rz = 0, rx = 0, o) => {const e = add(g, m, o); e.position.set(x, y, z); e.rotation.set(rx, 0, rz); return e;};
[[8.2, 3.5, .2], [7.5, 3.0, .38], [6.8, 2.5, .56]].forEach(([w, d, h], i) => lege(box(w, d, h, .04), [M.nuss, M.eiche, M.stufe][i], 0, -3.05 + i * .02, h / 2 + .02));
{const T = (r0, r1, z0, z1, m, w = 27) => {const g = sektor(r0, r1, (90 - w) * G, (90 + w) * G, z0, z1, {n: 40, fase: .015}); g.translate(0, -8.05, 0); return add(g, m);}; T(6.02, 6.14, .58, 1.2, M.nussB); T(5.72, 6.2, 1.18, 1.26, M.ahornB, 28); T(6.13, 6.16, .78, .82, M.messing, 27.01); T(6.13, 6.16, 1.0, 1.04, M.messing, 27.01);}
const NAT = [], NATZ = [], stuhlN = (x, y, z, rz, s = 1.25) => NAT.push(lage(x, y, z, rz, s));
[-2, -1, 0, 1, 2].forEach(k => {const a = k * 9.6 * G, r = 5.35; stuhlN(r * Math.sin(a), -8.05 + r * Math.cos(a), .58, PI - a, k ? 1.45 : 1.75);});
const mikro = [], mkopf = [], mappe = [], glasL = [], zettel = []; const setzMik = (x, y, z, rz = 0, h = .34) => {mikro.push(lage(x, y, z + h / 2, rz, [1, 1, h], .22)); mkopf.push(lage(x + Math.sin(rz) * h * .11, y - Math.cos(rz) * h * .11, z + h * .98, rz));};
[-2, -1, 0, 1, 2].forEach(k => {const a = k * 9.6 * G, p = (r, da) => [r * Math.sin(a + da), -8.05 + r * Math.cos(a + da)]; setzMik(...p(6.08, .02), 1.26, 0, .32); mappe.push(lage(...p(5.93, -.012), 1.275, -a + zz(-.1, .1))); zettel.push(lage(...p(5.9, .045), 1.268, -a + zz(-.3, .3))); glasL.push(lage(...p(6.05, -.055), 1.26));});
// Rednerpult
{const s = new THREE.Shape([[-.55, 0], [.55, 0], [.42, 1.0], [-.42, 1.0]].map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(s, {depth: .5, bevelSize: .03, bevelThickness: .03, bevelSegments: 2}); g.rotateX(PI / 2); g.translate(0, .25, 0); lege(g, M.nussZ, 0, .15, .05); lege(box(1.3, .82, .07, .03), M.ahornX, 0, .12, 1.14, 0, .2); lege(box(1.7, 1.25, .1, .03), M.eiche, 0, .05, .07); lege(box(.36, .48, .015, .005), M.papier, .03, .06, 1.2, .06, .2); lege(box(.62, .03, .62, .01), M.ahornX, 0, -.40, .58); setzMik(-.2, .42, 1.2, 0, .5); setzMik(.2, .42, 1.2, 0, .5); glasL.push(lage(.5, .15, 1.18));}
// Stenografentisch
lege(box(2.3, .8, .06, .03), M.ahornX, 0, 2.35, .52); lege(box(2.0, .55, .46, .03), M.nuss, 0, 2.35, .27); [-.55, .55].forEach(x => {stuhlN(x, 1.65, .05, PI, 1.2); zettel.push(lage(x, 2.3, .555, zz(-.2, .2), 1.2)); mappe.push(lage(x + .33, 2.4, .565, zz(-.3, .3)));}); glasL.push(lage(0, 2.45, .55));
// Bänke links und rechts, spiegelgleich
for (const sp of [1, -1]) for (const [r, z, n] of [[6.35, .03, 6], [7.95, .22, 6]]) {const w = (a) => sp > 0 ? a : PI - a, a0 = -13 * G, a1 = (r < 7 ? -41 : -36) * G; const [u, v] = [w(a0), w(a1)].sort((x, y) => x - y); if (z > .1) add(sektor(r - .55, r + 1.25, u - .03, v + .03, .02, z, {n: 40}), M.stufe);
  add(sektor(r - .3, r - .2, u, v, z, z + .5, {n: 40, fase: .01}), M.nussB); add(sektor(r - .34, r + .06, u - .006, v + .006, z + .49, z + .56, {n: 40, fase: .012}), M.ahornB);
  for (let k = 0; k < n; k++) {const a = w(a0 + (a1 - a0) * (k + .5) / n); NAT.push(pol(r + .42, a, z, 1.2)); if (k % 2 === 0) {const p = pol(r - .15, a, z + .575); mappe.push(p);} else zettel.push(pol(r - .14, a + .01, z + .566)); if (k % 3 === 1) {const q = pol(r - .22, a + .035, z + .56); glasL.push(q);} const x = (r - .26) * Math.cos(a - .02), y = (r - .26) * Math.sin(a - .02); setzMik(x, y, z + .56, a - PI / 2, .26);}}
// Pultbögen vor der ersten Reihe, je Block gleich gebaut
{let a1 = A1; for (const a0 of gaenge) {const g = .28 / 4; add(sektor(3.86, 3.93, a0 + g, a1 - g, .03, .36, {n: 40, fase: .01}), M.nussB); add(sektor(3.8, 4.08, a0 + g - .01, a1 - g + .01, .355, .41, {n: 40, fase: .012}), M.ahornB); const n = Math.max(2, Math.round((a1 - a0) / .17)); for (let k = 0; k < n; k++) {const a = a0 + g + (a1 - a0 - 2 * g) * (k + .5) / n; zettel.push(pol(3.95, a, .418, .8)); setzMik(3.86 * Math.cos(a + .05), 3.86 * Math.sin(a + .05), .41, a - PI / 2, .22);} a1 = a0;}}
viele(gSitz, M.ahorn, NAT, NAT.map(() => '#e3c39c')); viele(gZapfen, M.messingM, NAT); viele(zyl(.012, 1, 6), M.messing, mikro); viele(kugel(.032, 10), M.dunkel, mkopf); viele(box(.24, .32, .03, .008), M.nuss, mappe); viele(box(.2, .28, .008, .003), M.papier, zettel); viele(zyl(.035, .12, 12, .042), new THREE.MeshPhysicalMaterial({color: '#e4f1f4', transparent: true, opacity: .5, roughness: .05}), glasL.map(m => m.clone().multiply(lage(0, 0, .06))), null, {wirft: false});

// Figuren im Saal (Naturholz) und Kübel am Rand
{const P = [[-3.4, .9, .1], [3.55, 1.0, .1], [9.3, -3.35, .05], [9.75, -2.9, .05], [-9.2, -3.9, .05], [9.7, -1.9, .05], [-9.75, -2.0, .05], [-9.5, -2.55, .05]]; viele(gFig, M.ahorn, P.map(([x, y, z]) => lage(x, y, z, 0, 1.28)), P.map((_, i) => HOLZ[i % 6]));}
// Holzbäume und Laternen an den Ecken
const gBaum = dreh([[0, 0], [.07, 0], [.06, .5], [.52, .55], [.55, .62], [.36, .92], [.42, .95], [.44, 1.02], [.27, 1.32], [.32, 1.35], [.33, 1.41], [.15, 1.8], [.05, 2.02], [0, 2.05]], 26), gKug = (() => {const a = dreh([[0, 0], [.08, 0], [.055, .12], [.05, .75], [0, .75]], 14), b = kugel(.52, 26); b.translate(0, 0, 1.15); return mergeGeometries([a, b]);})();
{const B = [[-11.1, -4.85, 1.0], [-11.3, -2.5, .85], [11.15, -4.6, .92], [-11.4, 11.4, 1.3], [11.4, 11.4, 1.3]], K = [[-10.2, -5.3, .74], [11.35, -2.5, .9], [10.3, -5.2, .85]]; viele(gBaum, M.eiche, B.map(([x, y, s]) => lage(x, y, -.02, x, s)), B.map((_, i) => ['#ffffff', '#f3dcb8'][i % 2])); viele(gKug, M.ahorn, K.map(([x, y, s]) => lage(x, y, -.02, x, s)));
  viele(zyl(.26, .05, 24), M.nussB, [...B, ...K].map(([x, y]) => lage(x, y, .0)));}

// ---------- Messingschild ----------
{const s = new THREE.Shape([[0, 0], [0, -2.0], [-2.8, -2.0], [-2.8, -1.72]].map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(s, {depth: 13.4, bevelSize: .05, bevelThickness: .05, bevelSegments: 3}); g.applyMatrix4(new THREE.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0))); g.translate(-6.7, YV - .02, -.1); add(g, M.nuss);
  const w = Math.atan2(1.72, 2.8), L = Math.hypot(1.72, 2.8), gr = new THREE.Group(); gr.position.set(0, YV - .02 - 1.4, -.1 - .86); gr.rotation.x = w; scene.add(gr); const bw = 12.4, bh = L - .42, p = new THREE.Mesh(box(bw, bh, .1, .04), M.messingM); p.position.z = .1; p.castShadow = p.receiveShadow = true; gr.add(p);
  const tx = bildTextur(bw, bh, (c, W, H, k) => {c.clearRect(0, 0, W, H); const gl = c.createLinearGradient(0, 0, W, H * 1.6); [[0, .0], [.16, .30], [.27, .05], [.5, .0], [.68, .22], [.80, .34], [.9, .06], [1, 0]].forEach(([o, a]) => gl.addColorStop(o, `rgba(255,246,222,${a})`)); c.fillStyle = gl; c.fillRect(0, 0, W, H); for (let i = 0; i < 260; i++) {c.fillStyle = `rgba(${i % 2 ? '255,240,205' : '90,60,20'},${zz(.01, .05)})`; c.fillRect(0, zz(0, H), W, zz(.5, 2.5));} const F = '#2b1d0c'; c.strokeStyle = F; c.lineWidth = .035 * k; c.strokeRect(.2 * k, .2 * k, W - .4 * k, H - .4 * k); c.fillStyle = F; c.textBaseline = 'alphabetic'; c.textAlign = 'center';
    c.font = `800 ${1.78 * k}px "Inter Tight"`; c.letterSpacing = `${-.03 * k}px`; const y = H * .5 + .64 * k, x0 = W * .625; c.fillText('328', x0 - 2.42 * k, y); c.fillText('245', x0 + 2.42 * k, y); c.lineWidth = .24 * k; c.lineCap = c.lineJoin = 'round'; c.beginPath(); const ym = H * .5; c.moveTo(x0 - .62 * k, ym); c.lineTo(x0 + .62 * k, ym); c.moveTo(x0 + .2 * k, ym - .42 * k); c.lineTo(x0 + .62 * k, ym); c.lineTo(x0 + .2 * k, ym + .42 * k); c.stroke();
    c.textAlign = 'left'; c.font = `800 ${.78 * k}px "Inter Tight"`; c.letterSpacing = `${.01 * k}px`; c.fillText('Union', .82 * k, H * .5 - .12 * k); c.fillText('+ SPD', .82 * k, H * .5 + .78 * k);}, 160);
  const t = new THREE.Mesh(new THREE.PlaneGeometry(bw, bh), new THREE.MeshStandardMaterial({map: tx, transparent: true, roughness: .7, polygonOffset: true, polygonOffsetFactor: -3})); t.position.z = .156; t.receiveShadow = true; gr.add(t);
  for (const x of [-1, 1]) for (const y of [-1, 1]) {const sc = new THREE.Mesh(kugel(.1, 16), M.messing); sc.scale.z = .5; sc.position.set(x * (bw / 2 - .42), y * (bh / 2 - .42), .16); sc.castShadow = true; gr.add(sc);}}

// ---------- Studio: Tisch, Plan, Werkzeug ----------
const ZB = -HB; {const s = new THREE.Shape(), pr = []; for (let i = 0; i <= 24; i++) {const a = i / 24 * PI / 2; pr.push([30 + 12 * Math.sin(a), ZB + 12 - 12 * Math.cos(a)]);} pr.unshift([-70, ZB]); pr.push([42, 80]); const P = [], I = []; pr.forEach(([y, z]) => P.push(-90, y, z, 90, y, z)); for (let i = 0; i < pr.length - 1; i++) I.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); add(g, new THREE.MeshStandardMaterial({color: '#c3cccb', roughness: .85, side: THREE.DoubleSide}), {wirft: false});}
{const w = 30, h = 21, tx = bildTextur(w, h, (c, W, H, k) => {c.fillStyle = '#4b7482'; c.fillRect(0, 0, W, H); c.strokeStyle = 'rgba(255,255,255,.13)'; c.lineWidth = .02 * k; for (let x = 0; x < w; x += .75) {c.beginPath(); c.moveTo(x * k, 0); c.lineTo(x * k, H); c.stroke();} for (let y = 0; y < h; y += .75) {c.beginPath(); c.moveTo(0, y * k); c.lineTo(W, y * k); c.stroke();}
    c.strokeStyle = 'rgba(255,255,255,.72)'; c.lineWidth = .05 * k; c.strokeRect(.7 * k, .7 * k, W - 1.4 * k, H - 1.4 * k); const cx = 9.2 * k, cy = 17.2 * k; for (let i = 0; i < 12; i++) {c.lineWidth = .035 * k; c.beginPath(); c.arc(cx, cy, (2.4 + i * .36) * k, PI, 2 * PI); c.stroke();} c.lineWidth = .09 * k; c.beginPath(); c.arc(cx, cy, 7.0 * k, PI, 2 * PI); c.closePath(); c.stroke(); c.lineWidth = .03 * k; for (let i = 0; i <= 12; i++) {const a = PI + i * PI / 12; c.beginPath(); c.moveTo(cx + 2.1 * k * Math.cos(a), cy + 2.1 * k * Math.sin(a)); c.lineTo(cx + 7.4 * k * Math.cos(a), cy + 7.4 * k * Math.sin(a)); c.stroke();}
    const x2 = 22 * k, y2 = 17.2 * k; c.lineWidth = .07 * k; c.beginPath(); c.ellipse(x2, y2 - 2.5 * k, 5 * k, 4.4 * k, 0, PI, 2 * PI); c.stroke(); c.strokeRect(x2 - 5 * k, y2 - 2.5 * k, 10 * k, 2.5 * k); c.lineWidth = .03 * k; for (let i = 1; i < 8; i++) {c.beginPath(); c.ellipse(x2, y2 - 2.5 * k, 5 * Math.abs(Math.cos(i * PI / 8)) * k, 4.4 * k, 0, i < 4 ? 1.5 * PI : PI, i < 4 ? 2 * PI : 1.5 * PI); c.stroke();} for (let i = 0; i < 20; i++) {c.beginPath(); c.moveTo(x2 + (-5 + i * .5) * k, y2 - 2.5 * k); c.lineTo(x2 + (-5 + i * .5) * k, y2); c.stroke();}}, 68);
  const m = new THREE.MeshStandardMaterial({map: tx, roughness: .92}), p = lege(new THREE.PlaneGeometry(w, h), m, 1.2, -12.6, ZB + .03, .045, 0, {wirft: false}); p.receiveShadow = true;}
const stift = (x, y, rz, F, l = 8.5) => {const g = new THREE.Group(); const a = new THREE.CylinderGeometry(.24, .24, l, 6); const k = new THREE.Mesh(a, new THREE.MeshPhysicalMaterial({color: F, roughness: .4, clearcoat: .4})), s = new THREE.Mesh(new THREE.CylinderGeometry(.24, .07, .8, 6), M.ahornX), t = new THREE.Mesh(new THREE.CylinderGeometry(.07, .01, .22, 8), M.dunkel), b = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, .5, 16), M.messing); s.position.y = -l / 2 - .4; t.position.y = -l / 2 - .9; b.position.y = l / 2 + .2; g.add(k, s, t, b); g.children.forEach(o => {o.castShadow = o.receiveShadow = true;}); g.position.set(x, y, ZB + .27); g.rotation.z = rz; scene.add(g);};
stift(-8.6, -13.6, -1.15, '#2f4b52'); stift(9.6, -17.6, 1.9, '#e8e0cf', 7);
{lege(box(6.2, 2.3, .75, .08), M.nuss, 7.5, -12.9, ZB + .41, -.13); const L = [-1.9, 0, 1.9].map((d, i) => lage(7.5 + d * Math.cos(.13), -12.9 - d * Math.sin(.13), ZB + .78, -.13 + [.3, -.05, -.4][i], 3.1)); viele(gSitz, M.ahorn, L); viele(gZapfen, M.messingM, L);}
// Stiftebecher und Planrollen hinten
{const x = -14.6, y = 17; lege(zyl(1.5, 3.6, 40), M.nussZ, x, y, ZB + 1.8); [[.3, .2, '#2f4b52', .1], [-.5, .3, '#d9c08a', -.14], [.1, -.5, '#e8e0cf', .05], [.7, -.2, '#6e7f78', .16]].forEach(([a, b, F, k]) => {const o = lege(zyl(.2, 6.4, 6), new THREE.MeshStandardMaterial({color: F, roughness: .5}), x + a, y + b, ZB + 4.2); o.rotation.set(-k * .5, k, 0);});
  [[14.5, 17.5, ZB + 1.0, 1.0], [15.4, 19.4, ZB + 1.0, 1.0], [14.9, 18.5, ZB + 2.6, .9]].forEach(([a, b, z, r]) => {const o = lege(zyl(r, 12, 32), M.papier, a, b, z); o.rotation.set(0, PI / 2, .35);});}

// ---------- Belichten ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true}); renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
const bel = new Belichter(renderer, scene, {n: N, zeiten: 1}), kam = new Kamera(); for (const l of [bel.sonne, bel.himmel]) {l.shadow.mapSize.set(N > 40 ? 4096 : 2048, N > 40 ? 4096 : 2048); l.shadow.normalBias = .02;}
const K = (Q.get('cam') || '').split(',').map(Number); kam.stelle(K.length > 5 ? [K.slice(0, 3), ...K.slice(3)] : [[0, 2, 1.75], 0, 37, 26.6, 62, .36]);
bel.sonne.intensity = 3.0; bel.himmel.intensity = 2.1; bel.bild(0, () => {}, kam); const g2 = renderer.getContext(), px = new Uint8Array(4); g2.readPixels(0, 0, 1, 1, g2.RGBA, g2.UNSIGNED_BYTE, px); window.ready = true;
