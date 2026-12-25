// Stiltest Männer 1 „Die HiFi-Anlage“: Verstärker aus den späten Siebzigern, zwei Drehregler (Alter, Geschlecht), fünf hinterleuchtete Bandanzeigen.
// Maße: 1 Einheit = 100 Bildpunkte in der Ebene der Aluminiumfront (y = 0), x nach rechts, z nach oben, Kamera bei −y. X() und Z() rechnen Bildpunkte um.
// Jedes Bild ist das Mittel aus n Teilbildern (Lampe, Raumlicht, Linse, Zeit und Bürstung leicht versetzt) und hängt nur von t ab.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {textebene} from '../schrift/schrift.js';
const Q = new URLSearchParams(location.search), W = +(Q.get('b') || 1080), H = Math.round(W * 16 / 9), N = +(Q.get('n') || 96), PI = Math.PI, za = (k, d) => Q.has(k) ? +Q.get(k) : d, f3 = x => x.toFixed(4);
if (Q.has('ohne')) document.body.classList.add('ohne');
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), X = p => (p - 540) / 100, Z = p => (960 - p) / 100, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, lin = c => new THREE.Color(c), halton = (i, b) => {let f = 1, r = 0; while (i > 0) {f /= b; r += f * (i % b); i = Math.floor(i / b);} return r;};
let saat = 11; const rnd = () => (saat = (saat * 16807) % 2147483647) / 2147483647, zw = (a, b) => a + (b - a) * rnd();
await Promise.all([600, 700, 800].map(g => document.fonts.load(`${g} 40px "Inter Tight"`, 'ÄÜäü %<–')));

// ---------- Zahlen (amtliche repräsentative Wahlstatistik, Zweitstimmen; maenner45/zahlen.md) ----------
const NAMEN = ['UNION', 'AfD', 'SPD', 'GRÜNE', 'LINKE'], FARBE = ['#24282e', '#1a5c9e', '#9a191d', '#357a35', '#7a2768'];
const ALLE = [28.52, 20.80, 16.41, 11.61, 8.77], ZIEL = [34.05, 23.40, 17.49, 9.20, 4.75];
// Stimmen, die noch zählen, als Anteil an allen Stimmen: nur Männer, dann ab 25, ab 35, ab 45
const REST = [[14.10, 12.28, 7.27, 5.20, 3.56], [13.56, 11.41, 6.89, 4.82, 2.96], [12.49, 9.80, 6.26, 3.91, 2.08], [10.74, 7.38, 5.51, 2.90, 1.50]];
const GRUPPEN = [['MÄNNER', 'UNTER 45', 17.3], ['MÄNNER', 'AB 45', 31.5], ['FRAUEN', 'AB 45', 34.1], ['FRAUEN', 'UNTER 45', 17.1]];
const TROMMEL = [['29 %', '–', '34 %'], ['21 %', '–', '23 %'], ['16 %', '–', '17 %'], ['12 %', '–', '9 %'], ['9 %', '–', '<5 %']];

// ---------- Ablauf ----------
const T = {g: .27, a: [1.24, 1.68, 2.12], neu: 2.84, ende: 6};
const traege = (t, d) => {if (t <= 0) return 0; const u = t / d; return 1 - Math.exp(-4.2 * u) * (Math.cos(4.4 * u) + 4.2 / 4.4 * Math.sin(4.4 * u));};   // Zeiger mit Masse: läuft an, schwingt 5 % über, steht
const rast = (t, klick, d) => {const a = klick - d; if (t <= a) return 0; if (t < klick) return .46 * ((t - a) / d) ** 1.7; const s = (t - klick) / .085; return 1 - .54 * Math.exp(-1.5 * s) * Math.cos(1.75 * s);};   // schwerer Rastschalter: Druck, Kante, Einrasten
const rollt = (t, a, d) => {const u = cl((t - a) / d); return u * u * u * (u * (6 * u - 15) + 10);};
function stand(t) {
  const s = {W: [], trommel: [], hell: [], lampe: [], gW: 0, aW: 0};
  s.gW = -50 + 50 * rast(t, T.g, .23); s.aW = -125 + 50 * T.a.reduce((x, k) => x + rast(t, k, .34), 0);
  for (let i = 0; i < 5; i++) {const S = [ALLE[i], ...REST.map(r => r[i]), ZIEL[i]], k = [T.g - .05, ...T.a, T.neu + i * .05], d = [.82, .46, .46, .56, .74]; s.W[i] = S[0] + k.reduce((x, tk, j) => x + (S[j + 1] - S[j]) * traege(t - tk, d[j]), 0);
    s.trommel[i] = rollt(t, T.g + .02 + i * .03, .55) + rollt(t, T.neu + .10 + i * .05, .65); s.hell[i] = 1;}
  s.hell[4] = 1 - .74 * sm(T.neu + .85, T.neu + 1.25, t);   // unter der 5-Prozent-Linie geht das Skalenlicht zurück
  const aus = (t, k) => t < k ? 1 : Math.exp(-(t - k) / .10), auf = [1, .80, .44, 0]; s.lampe = [1 + T.a.reduce((x, k, j) => x + (auf[j + 1] - auf[j]) * (1 - aus(t, k)), 0), 1, aus(t, T.g), aus(t, T.g)];
  s.rG = [cl(1 - Math.abs(s.gW + 50) / 14), cl(1 - Math.abs(s.gW) / 14), 0]; s.rA = [0, 1, 2, 3, 4, 5].map(i => cl(1 - Math.abs(s.aW + 125 - 50 * i) / 14)); return s;}

// ---------- Bausteine ----------
const scene = new THREE.Scene(), U = {saat: {value: 0}};
const GL = `uniform float saat; float h1(vec2 p){ p = floor(p * 64. + .5) / 64.; p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
 float n2(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
 float fb(vec2 p){ return n2(p) * .5 + n2(p * 2.03 + 7.1) * .25 + n2(p * 4.1 + 3.3) * .125 + n2(p * 8.3 + 1.7) * .0625; }
 vec2 zuf(){ vec2 g = floor(gl_FragCoord.xy); vec2 r = fract(vec2(.7548776, .5698402) * saat + vec2(h1(mod(g, 61.) + .5), h1(mod(g.yx, 59.) + 9.5))); return r - .5; }
 float rb(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }\n`;
function patch(m, key, {kopf = '', farbe = '', rau = '', met = '', normale = '', glut = '', uni = {}} = {}) {m.onBeforeCompile = s => {Object.assign(s.uniforms, U, uni);
  s.vertexShader = 'varying vec3 vW, vO; varying vec2 vU;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vO = position; vU = uv; vW = (modelMatrix * vec4(position, 1.)).xyz;');
  s.fragmentShader = 'varying vec3 vW, vO; varying vec2 vU;\n' + GL + kopf + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n' + farbe).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + rau).replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + met).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + normale).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + glut);};
  m.customProgramCacheKey = () => key; return m;}
const std = o => new THREE.MeshStandardMaterial(o), setz = (g, m, x = 0, y = 0, z = 0, s = true) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = s; o.receiveShadow = true; scene.add(o); return o;};
const kiste = (x0, y0, x1, y1, tv, th, r, m) => setz(new RoundedBoxGeometry(X(x1) - X(x0), th - tv, Z(y0) - Z(y1), 3, r), m, (X(x0) + X(x1)) / 2, (tv + th) / 2, (Z(y0) + Z(y1)) / 2);    // Quader aus Bildpunkten, tv/th = vorn/hinten
const tafel = (x0, y0, x1, y1, y, m, s = false) => {const g = new THREE.PlaneGeometry(X(x1) - X(x0), Z(y0) - Z(y1)); g.rotateX(PI / 2); return setz(g, m, (X(x0) + X(x1)) / 2, y, (Z(y0) + Z(y1)) / 2, s);};   // Fläche zur Kamera
function druck(x0, y0, x1, y1, k, malen) {const c = document.createElement('canvas'); c.width = Math.round((x1 - x0) * k); c.height = Math.round((y1 - y0) * k); const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.setTransform(k, 0, 0, k, -x0 * k, -y0 * k); g.fillStyle = '#fff'; g.strokeStyle = '#fff'; malen(g); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; t.minFilter = THREE.LinearMipmapLinearFilter; return t;}
const wort = (g, s, x, y, px, gew = 700, wo = 'center', sperr = .03) => {g.font = `${gew} ${px}px "Inter Tight"`; g.letterSpacing = `${sperr * px}px`; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; const b = g.measureText(s).width - sperr * px, h = g.measureText('H').actualBoundingBoxAscent; g.fillText(s, wo === 'center' ? x - b / 2 : wo === 'rechts' ? x - b : x, y + h / 2);};

// ---------- Maße (Bildpunkte) ----------
const PL = [72, 500, 1008, 1382], GLAS = [90, 522, 990, 992], MX = i => 540 + (i - 2) * 177, MB = 164, SK = [614, 942], TR = [536, 604], NY = 967, Z0 = 932, ZP = 7.65, STR = [90, 1006, 990, 1062], KN = {a: [288, 1226], g: [764, 1226]}, KR = .86, BX = 23, BB = .88;
const zv = w => Z(Z0 - w * ZP);

// ---------- Metall, Holz, Lack ----------
const BUERSTE = 'float bu = n2(vec2(vW.x * 1.7, vW.z * 95.)) * .5 + n2(vec2(vW.x * .6 + 9., vW.z * 210.)) * .5; float br = .5 + .5 * sin(vW.x * .9 + .6 + .25 * vW.z);\n';
const TD = druck(...PL, 2, g => {const [ax, ay] = KN.a, [gx, gy] = KN.g;
  ['18', '25', '35', '45', '60', '70'].forEach((s, i) => {const w = (-125 + 50 * i) * PI / 180; wort(g, s, ax + Math.sin(w) * 146, ay - Math.cos(w) * 138, 37, 800, 'center', 0);});
  wort(g, 'ALLE', gx - 99, gy - 76, 33, 800, 'rechts'); wort(g, 'MÄNNER', gx, gy - 138, 33, 800); wort(g, 'FRAUEN', gx + 99, gy - 76, 33, 800, 'links');
  wort(g, 'ALTER', ax, 1351, 32, 800, 'center', .08); wort(g, 'GESCHLECHT', gx, 1351, 32, 800, 'center', .08);
  wort(g, 'AB', 526, 1144, 30, 800); wort(g, 'UNTER', 526, 1312, 30, 800);
  g.lineWidth = 2.5; for (const [cx, cy, a, b, n] of [[ax, ay, -125, 125, 25], [gx, gy, -50, 50, 10]]) for (let i = 0; i <= n; i++) {const w = (a + (b - a) * i / n) * PI / 180; if (i % 5 === 0) continue; g.beginPath(); g.moveTo(cx + Math.sin(w) * 101, cy - Math.cos(w) * 101); g.lineTo(cx + Math.sin(w) * 111, cy - Math.cos(w) * 111); g.stroke();}
});
const frontM = patch(std({color: '#eae8e3', metalness: .42, roughness: .40, envMapIntensity: 1.0}), 'front', {uni: {td: {value: TD}}, kopf: 'uniform sampler2D td;\n',
  farbe: BUERSTE + `vec2 pu = vec2((vW.x - (${f3(X(PL[0]))})) / ${f3((PL[2] - PL[0]) / 100)}, (vW.z - (${f3(Z(PL[3]))})) / ${f3((PL[3] - PL[1]) / 100)}); float tinte = texture2D(td, pu).r, unter = texture2D(td, pu + vec2(-.0006, .0011)).r;
    float staub = smoothstep(.55, .9, fb(vW.xz * 3.1 + 4.)) * .05; vec2 lk = (vW.xz - vec2(-2.6, .2)) / vec2(6.4, 5.4); diffuseColor.rgb *= (.80 + .30 * bu) * (.80 + .26 * br) * mix(.52, 1.28, exp(-dot(lk, lk) * 1.1)); diffuseColor.rgb += staub; diffuseColor.rgb += .10 * max(unter - tinte, 0.); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.018, .016, .015), tinte);`,
  rau: 'roughnessFactor = mix(clamp(roughnessFactor + (bu - .5) * .30, .08, 1.), .55, tinte);', met: 'metalnessFactor *= 1. - tinte;', normale: 'normal = normalize(normal + (viewMatrix * vec4(0., 0., 1., 0.)).xyz * ((bu - .5) * .10 + zuf().y * .34));'});
const alu = (f, ra, key, met = .85) => patch(std({color: f, metalness: met, roughness: ra, envMapIntensity: 1.2}), 'alu' + key, {farbe: BUERSTE + 'diffuseColor.rgb *= .84 + .28 * bu;', rau: 'roughnessFactor = clamp(roughnessFactor + (bu - .5) * .2, .06, 1.);'});
const holz = (achse, f1, f2, ra, key, extra = '') => patch(std({color: '#fff', metalness: 0, roughness: ra, envMapIntensity: .8}), 'holz' + key, {kopf: 'uniform vec3 f1, f2;\n', uni: {f1: {value: lin(f1)}, f2: {value: lin(f2)}},
  farbe: `vec3 hq = vW.${achse}; float wel = fb(vec2(hq.x * .16, hq.y * 1.1 + hq.z * .9) + 3.) , ring = .5 + .5 * sin((hq.y * 5.5 + hq.z * 3. + wel * 17.)); float fas = n2(vec2(hq.x * 2.2, (hq.y + hq.z * .7) * 46.)) * .6 + n2(vec2(hq.x * 5., (hq.y + hq.z * .7) * 110.)) * .4; float por = smoothstep(.72, .95, n2(vec2(hq.x * 3.4 + 5., (hq.y + hq.z * .7) * 78.)));
    diffuseColor.rgb = mix(f1, f2, clamp(ring * .55 + (fas - .5) * .7 + wel * .35, 0., 1.)) * (1. - .45 * por);` + extra, rau: 'roughnessFactor = clamp(roughnessFactor + (fas - .5) * .2 + por * .2, .1, 1.);'});
const nussX = holz('xzy', '#2a150a', '#7a4522', .38, 'x', 'diffuseColor.rgb += smoothstep(.45, .8, fb(vW.xy * 4.)) * .02;'), nussZ = holz('zxy', '#2a150a', '#74411f', .38, 'z'), brett = holz('xyz', '#1c0e07', '#4a2913', .34, 'b', 'float vo = max(-.1 - vW.y, 0.); totalEmissiveRadiance += vec3(1., .80, .55) * .075 * smoothstep(5.4, 4.2, abs(vW.x)) * exp(-vo * .75) * step(vW.y, -.1) * (.6 + .8 * fas);');
const lack = std({color: '#0a0908', roughness: .45}), schwarz = std({color: '#060505', roughness: .8}), gummi = std({color: '#0c0b0a', roughness: .9}), chrom = std({color: '#e6dccb', metalness: 1, roughness: .22, envMapIntensity: 1.3}), chromD = std({color: '#6d655a', metalness: 1, roughness: .3});

// ---------- Gehäuse ----------
const RR = (x0, y0, x1, y1, r, S = THREE.Shape) => {const s = new S(), a = X(x0), b = X(x1), c = Z(y1), d = Z(y0); s.moveTo(a + r, c); s.lineTo(b - r, c); s.quadraticCurveTo(b, c, b, c + r); s.lineTo(b, d - r); s.quadraticCurveTo(b, d, b - r, d); s.lineTo(a + r, d); s.quadraticCurveTo(a, d, a, d - r); s.lineTo(a, c + r); s.quadraticCurveTo(a, c, a + r, c); return s;};
const stanze = (s, vorn, tief, fase, m) => {const g = new THREE.ExtrudeGeometry(s, {depth: tief, bevelEnabled: true, bevelThickness: fase, bevelSize: fase, bevelOffset: -fase, bevelSegments: 2, curveSegments: 8}); g.rotateX(PI / 2); g.translate(0, vorn + tief, 0); return setz(g, m);};
const rahmen = (x0, y0, x1, y1, r, br, vorn, tief, m) => {const s = RR(x0 - br, y0 - br, x1 + br, y1 + br, r + br / 100); s.holes.push(RR(x0, y0, x1, y1, r, THREE.Path)); return stanze(s, vorn, tief, .012, m);};
{const s = RR(...PL, .04); s.holes.push(RR(...GLAS, .10, THREE.Path), RR(...STR, .06, THREE.Path)); stanze(s, .02, .55, .02, frontM);}
setz(new THREE.BoxGeometry(9.4, .3, 8.8), schwarz, 0, 2.1, Z(942)); kiste(34, 480, 1046, 501, -.16, 2.0, .05, nussX); for (let i = 0; i < 34; i++) setz(new THREE.BoxGeometry(.13, 1.05, .012), schwarz, (i - 16.5) * .235, 1.02, Z(480) + .002, false); kiste(34, 499, 73, 1392, -.16, 2.0, .05, nussZ); kiste(1007, 499, 1046, 1392, -.16, 2.0, .05, nussZ);
for (const x of [110, 970]) {const f = new THREE.CylinderGeometry(.34, .30, .2, 40); setz(f, gummi, X(x), .55, Z(1400));}
const schraube = (px, py, r, y = 0) => {const k = new THREE.CylinderGeometry(r * .86, r, .05, 36); setz(k, chrom, X(px), y - .025, Z(py)); const s = new THREE.BoxGeometry(r * 1.7, .012, r * .26), o = setz(s, schwarz, X(px), y - .0465, Z(py), false); o.rotation.y = zw(0, PI);};
for (const [x, y] of [[98, 1358], [982, 1358], [98, 1088], [982, 1088]]) schraube(x, y, .105);

// ---------- Glasfeld: Rahmen, schwarze Blende mit Ausschnitten, Skalen, Bänder, Zählrollen ----------
rahmen(...GLAS, .10, 7, -.07, .10, chrom); rahmen(...STR, .06, 5, -.05, .08, chrom);
const LOCH = NAMEN.flatMap((_, i) => [[MX(i) - 78, TR[0], MX(i) + 78, TR[1]], [MX(i) - MB / 2, SK[0], MX(i) + MB / 2, SK[1]]]);
const TN = druck(...GLAS, 2, g => {NAMEN.forEach((s, i) => wort(g, s, MX(i), NY, 37, 800, 'center', .02));});
{const s = RR(...GLAS, .10); LOCH.forEach(l => s.holes.push(RR(...l, .05, THREE.Path))); const g = new THREE.ShapeGeometry(s, 8); g.rotateX(PI / 2);
  setz(g, patch(std({color: '#0b0a09', roughness: .5}), 'blende', {uni: {td: {value: TN}}, kopf: 'uniform sampler2D td;\n', farbe: `float nam = texture2D(td, vec2((vW.x - (${f3(X(GLAS[0]))})) / ${f3((GLAS[2] - GLAS[0]) / 100)}, (vW.z - (${f3(Z(GLAS[3]))})) / ${f3((GLAS[3] - GLAS[1]) / 100)})).r;`, glut: 'totalEmissiveRadiance += vec3(1., .88, .70) * nam * .82;'}), 0, .05, 0, false);}
LOCH.forEach((l, i) => {rahmen(...l, .05, 2.5, .03, .04, chromD); const [a, b, c, d] = l, t = i % 2 ? .28 : .30; for (const [x0, y0, x1, y1] of [[a - 3, b, a, d], [c, b, c + 3, d], [a, b - 3, c, b], [a, d, c, d + 3]]) setz(new THREE.BoxGeometry(X(x1) - X(x0), t, Z(y0) - Z(y1)), lack, (X(x0) + X(x1)) / 2, .06 + t / 2, (Z(y0) + Z(y1)) / 2, false);});
// Skala: cremefarbenes Blatt, von oben durch zwei Birnchen hinterleuchtet; Rot = 5-Prozent-Marke
const BL = MX(0) - MB / 2, SH = (SK[1] - SK[0]) / 100, TS = druck(BL, SK[0], BL + MB, SK[1], 4, g => {const R = '#ff0000', G = '#00ff00'; g.fillStyle = R; for (let w = 0; w <= 40; w++) {const l = w % 10 === 0 ? 20 : w % 5 === 0 ? 14 : 8; g.fillRect(BL + 53 - l, Z0 - w * ZP - (w % 10 ? .9 : 1.6), l, w % 10 ? 1.8 : 3.2);} g.fillRect(BL + 52, Z0 - 40 * ZP - 1.6, 2, 40 * ZP + 3.2);
  for (const w of [0, 10, 20, 30, 40]) wort(g, `${w}`, BL + 29, Z0 - w * ZP + (w === 40 ? 4 : w === 0 ? -1 : 0), 21, 700, 'rechts', 0); g.fillStyle = G; wort(g, '5', BL + 29, Z0 - 5 * ZP - 13, 21, 800, 'rechts', 0); g.fillRect(BL, Z0 - 5 * ZP - 1.6, MB, 3.2);});
const LICHT = 'float birne(vec2 q){ vec2 a = (q - vec2(.24, 1.02)) * vec2(1.5, 1.), b = (q - vec2(.78, 1.02)) * vec2(1.5, 1.); return .34 + .66 * (exp(-dot(a, a) * 1.5) + exp(-dot(b, b) * 1.5)); }\n';
const BAND = [], WAG = [], TROM = [], uH = NAMEN.map(() => ({value: 1})), uW = NAMEN.map(() => ({value: 0}));
NAMEN.forEach((_, i) => {const x0 = MX(i) - MB / 2, x1 = MX(i) + MB / 2, bx = MX(i) + BX, uni = {hell: uH[i], wert: uW[i]};
  tafel(x0, SK[0], x1, SK[1], .28, patch(std({color: '#171310', roughness: .85}), 'skala', {uni: {td: {value: TS}, ...uni}, kopf: 'uniform sampler2D td; uniform float hell, wert;\n' + LICHT,
    glut: `{ vec3 ti = texture2D(td, vU).rgb; float l = birne(vU) * hell; vec2 rd = min(vU, 1. - vU) * vec2(${f3(MB / 100)}, ${f3(SH)}); l *= .55 + .45 * smoothstep(0., .22, min(rd.x, rd.y)); l *= .95 + .08 * n2(vU * vec2(60., 120.)); vec3 c = mix(vec3(1., .47, .12), vec3(1., .81, .47), clamp(l * 1.2 - .20, 0., 1.));
      float sx = (vU.x - .5) * ${f3(MB / 100)} - ${f3(BX / 100)}, sz = vU.y * ${f3(SH)} - ${f3((SK[1] - Z0) / 100)}; float d = rb(vec2(sx - .045, sz + .05 - wert * .5), vec2(.50, wert * .5 + .05), .02); l *= 1. - .50 * (1. - smoothstep(-.02, .16, d));
      vec3 e = c * l * .92; e = mix(e, vec3(.045, .025, .012) * (.4 + l), ti.r); e = mix(e, vec3(.80, .045, .03) * (.45 + .75 * l), ti.g); totalEmissiveRadiance += e; }`}));
  const f = patch(std({color: FARBE[i], roughness: .42}), 'band', {uni: {...uni, fa: {value: lin(FARBE[i])}}, kopf: 'uniform float hell, wert; uniform vec3 fa;\n' + LICHT, glut: `{ vec2 q = vec2(.6, (vW.z - (${f3(Z(SK[1]))})) / ${f3(SH)}); float l = birne(q) * hell; float k = abs(vO.x) / .5; float pz = (vW.z - (${f3(zv(0))})) / ${f3(ZP / 100)}, la = fract(pz), fu = smoothstep(.0, .16, la) * smoothstep(1., .84, la), ze = step(.5, abs(mod(pz + .5, 10.) - .5)); diffuseColor.rgb *= .55 + .45 * fu; totalEmissiveRadiance += (fa * .86 + .008) * (.35 + .75 * l) * (.62 + .38 * (1. - k * k)) * (.42 + .58 * fu) * vec3(1., .93, .82); }`});
  BAND.push(setz(new THREE.BoxGeometry(1, .05, 1), f, X(bx), .245, 0)); const g = new THREE.Group(); g.position.set(X(bx), .178, 0); scene.add(g); WAG.push(g);
  const w = new THREE.Mesh(new RoundedBoxGeometry(1.04, .08, .085, 3, .02), chrom), n = new THREE.Mesh(new THREE.BoxGeometry(.24, .03, .034), std({color: '#17110c', roughness: .5})); n.position.set(-.61, .062, .0425); for (const m of [w, n]) {m.castShadow = m.receiveShadow = true; g.add(m);}});
// Zählrollen: alter Wert, Strich, neuer Wert
const RO = .74, SL = 6, TA = (() => {const c = document.createElement('canvas'), bw = 312, sh = 155; c.width = bw * 5; c.height = sh * SL; const g = c.getContext('2d'); g.fillStyle = '#0a0908'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = '#fff6e6'; TROMMEL.forEach((L, i) => L.forEach((s, k) => {const y = (SL / 2 + k) % SL * sh; for (const o of [0, SL * sh]) wort(g, s, (i + .5) * bw, y + o, 124, 800, 'center', -.02);}));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;})();
NAMEN.forEach((_, i) => {const P = [], UV = [], I = [], n = 72; for (let k = 0; k <= n; k++) {const a = k / n * 2 * PI - PI; for (const s of [0, 1]) {P.push((s - .5) * 1.56, -RO * Math.cos(a), RO * Math.sin(a)); UV.push((i + s) / 5, a / (2 * PI) + .5);} if (k < n) {const q = 2 * k; I.push(q, q + 1, q + 3, q, q + 3, q + 2);}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setIndex(I); g.computeVertexNormals();
  TROM.push(setz(g, patch(std({map: TA, roughness: .6, side: THREE.DoubleSide}), 'rolle', {glut: `{ float s = abs(vW.z - (${f3((Z(TR[0]) + Z(TR[1])) / 2)})) / .34; if (s > 1.1) discard; totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .97, .90) * 1.15 * (1. - .75 * smoothstep(.55, 1.05, s)); }`}), X(MX(i)), .12 + RO, (Z(TR[0]) + Z(TR[1])) / 2, false));});
// Glasscheibe: schwache Spiegelung eines Fensters, etwas Staub
const glasM = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U, vertexShader: 'varying vec3 w; void main(){ w = (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }',
  fragmentShader: 'varying vec3 w;\n' + GL + `void main(){ vec3 r = reflect(normalize(w - cameraPosition), vec3(0., -1., 0.)); vec2 q = w.xz + r.xz / max(-r.y, .1) * 30.; q.x += q.y * .16; vec2 f = q - vec2(-5.6, 3.2); float d = rb(f, vec2(3.6, 5.2), .1); float fl = 1. - smoothstep(-.5, .7, d); fl *= smoothstep(.10, .5, abs(f.x)) * .5 + .5; float l = exp(-dot(q - vec2(9., 7.), q - vec2(9., 7.)) * .05);
    float st = pow(n2(w.xz * 34.), 14.) * .22 + pow(n2(w.xz * 71. + 3.), 18.) * .20; gl_FragColor = vec4(vec3(.55, .68, .85) * fl * .045 + vec3(1., .72, .42) * l * .05 + vec3(1., .92, .8) * st * .16, 1.); }`});
tafel(...GLAS, .0, glasM).renderOrder = 5; tafel(...STR, .0, glasM).renderOrder = 5;

// ---------- Leuchtstreifen: wer zählt (Breite = Anteil an allen Wählern) ----------
const SEG = []; {let x = STR[0] + 4; const ges = GRUPPEN.reduce((a, g) => a + g[2], 0), br = STR[2] - STR[0] - 8; GRUPPEN.forEach(g => {const b = br * g[2] / ges; SEG.push([x + 2, x + b - 2]); x += b;});}
const TL = druck(...STR, 3, g => GRUPPEN.forEach(([a, b, p], i) => {const [x0, x1] = SEG[i], m = (x0 + x1) / 2, y = (STR[1] + STR[3]) / 2; if (p > 25) wort(g, `${a} ${b}`, m, y, 33, 800, 'center', .02); else {wort(g, a, m, y - 11.5, 21, 800, 'center', .02); wort(g, b, m, y + 12.5, 21, 800, 'center', .02);}})), uL = {value: [1, 1, 1, 1]};
tafel(...STR, .16, patch(std({color: '#080706', roughness: .7}), 'streifen', {uni: {td: {value: TL}, la: uL}, kopf: 'uniform sampler2D td; uniform float la[4];\n', glut: `{ float ti = texture2D(td, vU).r; float px = vU.x * ${f3(STR[2] - STR[0])} + ${f3(STR[0])}; vec3 e = vec3(0.); ` + SEG.map(([a, b], i) => `if (px > ${f3(a)} && px < ${f3(b)}) { float q = (px - ${f3(a)}) / ${f3(b - a)}, l = la[${i}]; float r = min(min(q, 1. - q) * ${f3(b - a)}, min(vU.y, 1. - vU.y) * 56.); float he = (.62 + .38 * exp(-pow(abs(q - .5) * 2.2, 2.))) * (.70 + .30 * smoothstep(0., 9., r)); vec3 an = mix(vec3(1., .82, .52) * he, vec3(.05, .025, .01), ti), au = mix(vec3(.030, .024, .018), vec3(.20, .165, .12), ti); e = mix(au, an, l); }`).join(' ') + ' totalEmissiveRadiance += e; }'}));

// ---------- Drehknöpfe ----------
const deckM = patch(std({color: '#dcd5c8', metalness: .92, roughness: .30, envMapIntensity: 1.2}), 'deckel', {farbe: 'vec2 ro = vO.xz; float rr = length(ro); float ri = n2(vec2(rr * 150., 1.)) * .6 + n2(vec2(rr * 330., 7.)) * .4; vec2 rn = vDr / max(rr, 1e-3); float s1 = pow(abs(dot(rn, normalize(vec2(-.50, .86)))), 7.), s2 = pow(abs(dot(rn, normalize(vec2(.93, .36)))), 16.), wi = atan(rn.y, rn.x); diffuseColor.rgb *= (.82 + .30 * ri) * (.60 + .95 * s1 + .34 * s2 + .10 * n2(vec2(wi * 26., 3.)));', normale: 'normal = normalize(normal + normalize(vRad) * ((ri - .5) * .08 + zuf().y * .22));', kopf: 'varying vec3 vRad; varying vec2 vDr;\n'});
{const alt = deckM.onBeforeCompile; deckM.onBeforeCompile = s => {alt(s); s.vertexShader = 'varying vec3 vRad; varying vec2 vDr;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vDr = (modelMatrix * vec4(position.x, 0., position.z, 0.)).xz; vRad = normalMatrix * vec3(position.x, 0., position.z) + vec3(1e-5);');};}
const mantelM = std({color: '#c9c1b3', roughness: .34, metalness: .9, envMapIntensity: 1.1}), dunkelM = std({color: '#15130f', roughness: .4, metalness: .3}), rotM = std({color: '#e2231a', roughness: .35, emissive: '#c4140c', emissiveIntensity: .35});
function dreh(profil, m, zaehne = 0, tief = 0) {const n = zaehne ? zaehne * 6 : 160, P = [], I = []; for (let k = 0; k < profil.length - 1; k++) {const o = P.length / 3; for (const j of [k, k + 1]) for (let i = 0; i <= n; i++) {const a = i / n * 2 * PI, z = zaehne && profil[j][2] ? [0, .12, 1, 1, 1, .12][i % 6] : 1, r = profil[j][0] - tief * (1 - z); P.push(Math.cos(a) * r, profil[j][1], Math.sin(a) * r);} for (let i = 0; i < n; i++) {const a = o + i, b = o + n + 1 + i; I.push(a, a + 1, b + 1, a, b + 1, b);}}
  let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); g.setIndex(I); if (zaehne) g = g.toNonIndexed(); g.computeVertexNormals(); return new THREE.Mesh(g, m);}
function knopf([px, py], r, h = .62) {const g = new THREE.Group(), teile = [dreh([[r, 0], [r, -.07], [r * .96, -.10], [r * .87, -.10]], dunkelM), dreh([[r * .90, -.10, 1], [r * .90, -h + .05, 1], [r * .85, -h, 1]], mantelM, 84, .032), dreh([[r * .85, -h], [r * .82, -h - .015], [r * .80, -h - .015]], chrom), dreh([[r * .80, -h - .012], [.001, -h - .012]], deckM)];
  const s = new THREE.Mesh(new THREE.BoxGeometry(.085, .03, r * .46), rotM); s.position.set(0, -h - .012, r * .56); const s2 = new THREE.Mesh(new THREE.BoxGeometry(.085, h - .10, .05), rotM); s2.position.set(0, -(h + .08) / 2, r * .875); teile.push(s, s2); teile.forEach(t => {t.castShadow = t.receiveShadow = true; g.add(t);}); g.position.set(X(px), 0, Z(py)); scene.add(g); return g;}
const KA_ = knopf(KN.a, KR), KG_ = knopf(KN.g, KR);
const lampe = (cx, cy, w) => {const a = w * PI / 180, m = std({color: '#2a1206', roughness: .3, emissive: '#ff7414', emissiveIntensity: 0}), g = new THREE.SphereGeometry(.062, 20, 12); g.scale(1, .55, 1); const x = X(cx) + Math.sin(a) * 1.06, z = Z(cy) + Math.cos(a) * 1.06; setz(g, m, x, 0, z, false); const r = new THREE.TorusGeometry(.068, .014, 8, 28); r.rotateX(PI / 2); setz(r, chrom, x, -.004, z, false); return m;};
const LA = [0, 1, 2, 3, 4, 5].map(i => lampe(...KN.a, -125 + 50 * i)), LG = [-50, 0, 50].map(w => lampe(...KN.g, w));
// Kippschalter „ab / unter“
{const x = X(526), z = Z(1226); setz(new THREE.CylinderGeometry(.24, .26, .06, 6), chrom, x, -.03, z); setz(new THREE.CylinderGeometry(.155, .175, .16, 32), mantelM, x, -.12, z); const h = new THREE.Group(), s = new THREE.Mesh(new THREE.CylinderGeometry(.055, .095, .62, 28), chrom), b = new THREE.Mesh(new THREE.SphereGeometry(.098, 28, 16), chrom); s.position.y = -.31; b.position.y = -.62; for (const q of [s, b]) {q.castShadow = q.receiveShadow = true; h.add(q);} h.position.set(x, -.14, z); h.rotation.x = -.62; scene.add(h);}

// ---------- Umgebung: Kommode, Zimmer ----------
const BZ = Z(1410); setz(new RoundedBoxGeometry(60, 40, .5, 3, .06), brett, 0, 8.4, BZ - .25); setz(new THREE.BoxGeometry(60, .4, 14), holz('xzy', '#1c0e07', '#4a2913', .4, 'f'), 0, -11.1, BZ - 7.6);
{const c = document.createElement('canvas'), b = 1024, h = 512; c.width = b; c.height = h; const g = c.getContext('2d'), q = document.createElement('canvas'); q.width = b; q.height = h; const z = q.getContext('2d'), re = (f, x, y, w, k) => {z.fillStyle = f; z.fillRect(x, y, w, k);}; re('#0d0907', 0, 0, b, h);
  const LX = 800, r = z.createRadialGradient(LX, 130, 8, LX, 130, 430); r.addColorStop(0, '#8c5228'); r.addColorStop(.30, '#4c2a14'); r.addColorStop(1, 'rgba(13,9,7,0)'); z.fillStyle = r; z.fillRect(0, 0, b, h);
  re('#1d3a5c', 70, 0, 170, 420); re('#2f5a83', 70, 0, 170, 130); re('#0b0908', 148, 0, 14, 420); re('#0b0908', 70, 196, 170, 12); re('#100b08', 58, 0, 14, 440); re('#100b08', 238, 0, 14, 440);                        // Fenster in der blauen Stunde
  const PF = ['#6a2f1e', '#35504d', '#7a6638', '#303a58', '#8a7654', '#5c2a26', '#3b4a32', '#94835f', '#4a3322', '#62574e']; for (const y of [-20, 130, 280]) {re('#2c180c', 300, y + 118, 380, 12); let x = 306; while (x < 670) {const w = zw(6, 17), hh = zw(74, 106); if (rnd() > .08) {z.globalAlpha = .35 + .5 * (x - 300) / 380; re(PF[Math.floor(rnd() * PF.length)], x, y + 118 - hh, w, hh);} x += w + 1;} z.globalAlpha = 1;}
  z.fillStyle = '#ffd392'; z.beginPath(); z.moveTo(LX - 42, 62); z.lineTo(LX + 42, 62); z.lineTo(LX + 74, 168); z.lineTo(LX - 74, 168); z.fill(); re('#8a5526', LX - 5, 168, 10, 330);
  for (const [x, y, s, f] of [[455, 250, 5, '#ffb35a'], [640, 118, 5, '#ff9a4a'], [930, 330, 7, '#ffa04a'], [985, 90, 5, '#ffc27a']]) {z.fillStyle = f; z.beginPath(); z.arc(x, y, s, 0, 7); z.fill();}
  g.filter = 'blur(10px)'; g.drawImage(q, -14, -14, b + 28, h + 28); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(28, 14), new THREE.MeshBasicMaterial({map: t, color: new THREE.Color(1, 1, 1).multiplyScalar(za('raum', 1.5))})), w = 10 * PI / 180; m.rotation.x = PI / 2; const gr = new THREE.Group(); gr.add(m); m.position.set(0, 35.5, 3.1); gr.rotation.z = w; scene.add(gr);}

// ---------- Licht ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.toneMapping = THREE.NeutralToneMapping;
const licht = (c, k, gr, dir, streu, w = 8.5) => {const l = new THREE.DirectionalLight(c, k); l.castShadow = true; l.shadow.mapSize.set(gr, gr); l.shadow.bias = -.0004; l.shadow.normalBias = .012; Object.assign(l.shadow.camera, {left: -w, right: w, top: w, bottom: -w, near: 1, far: 70}); l.userData = {dir: V(...dir).normalize(), streu}; scene.add(l, l.target); return l;};
const key = licht('#fff0dc', za('key', 4.0), 2048, [-.62, -1.0, .80], .085), raum = licht('#c8d4e6', za('fill', .60), 1024, [0, -1, 0], 0), hemi = new THREE.HemisphereLight('#c9b79e', '#4a2f1c', .22); hemi.position.set(0, 0, 1); scene.add(hemi);
{const l = new THREE.DirectionalLight('#6f93c8', za('kante', 1.5)); l.position.set(-9, 7, 8); scene.add(l);}
{const env = new THREE.Scene(), ka = (b, h, k, p, c = '#fff') => {const m = new THREE.Mesh(new THREE.PlaneGeometry(b, h), new THREE.MeshBasicMaterial({color: lin(c).multiplyScalar(k), side: THREE.DoubleSide})); m.up.set(0, 0, 1); m.position.set(...p); m.lookAt(0, 0, 0); env.add(m);}; env.background = new THREE.Color(.060, .046, .036);
  ka(9, 7, 4.2, [-7, -8, 8], '#ffdcae'); ka(3, 10, 2.0, [10, -7, 2], '#a9bfdc'); ka(16, 5, .55, [0, -12, 0], '#ffe2bf'); ka(14, 14, .30, [0, 12, 0], '#c9a27a'); ka(30, 30, .10, [0, 0, -9], '#8a5a34'); ka(5, 1.0, 6, [2, -7, 11], '#fff0da');
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(env, .02).texture; scene.environmentIntensity = za('env', 1);}

// ---------- Kamera ----------
const cam = new THREE.PerspectiveCamera(20, W / H, 12, 110); cam.up.set(0, 0, 1);
function kamera(t) {const u = sm(-.5, 6.4, t), az = (za('az', 11.5) - 2.6 * u) * PI / 180, ho = (za('ho', 16.5) - .8 * u) * PI / 180, w = za('w', 11.85) - .25 * u, d = za('d', 40), z = V(za('zx', 0), 0, za('zz', .17)); cam.position.set(Math.sin(az) * Math.cos(ho), -Math.cos(az) * Math.cos(ho), Math.sin(ho)).multiplyScalar(d).add(z); cam.lookAt(z.x, z.y, cam.position.z); const da = d * Math.cos(ho), hh = w * H / W / 2 / da; cam.fov = 2 * Math.atan(hh) * 180 / PI; cam.updateProjectionMatrix(); cam.projectionMatrix.elements[9] = -Math.tan(ho) / hh; cam.updateMatrixWorld(); return da;}   // Shift-Objektiv: Senkrechte bleiben senkrecht, die Skalen überall gleich lang

// ---------- Szene zur Zeit t ----------
function stelle(t) {const s = stand(t); for (let i = 0; i < 5; i++) {const h = s.W[i] * ZP / 100, b = BAND[i]; b.scale.set(BB, 1, h); b.position.z = zv(0) + h / 2; WAG[i].position.z = zv(s.W[i]) - .0425; TROM[i].rotation.x = -s.trommel[i] * 2 * PI / SL; uH[i].value = s.hell[i]; uW[i].value = h;}
  KA_.rotation.y = s.aW * PI / 180; KG_.rotation.y = s.gW * PI / 180; LA.forEach((m, i) => m.emissiveIntensity = .95 * s.rA[i]); LG.forEach((m, i) => m.emissiveIntensity = .95 * s.rG[i]); uL.value = s.lampe; return kamera(t);}

// ---------- Belichtung ----------
const rtA = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType}), sum = new THREE.WebGLRenderTarget(W, H, {type: THREE.FloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter});
const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), blatt = (fs, u, o = {}) => {const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false, ...o}))); return {s, u};};
const plus = blatt('varying vec2 vUv; uniform sampler2D t; uniform float k; void main(){ gl_FragColor = vec4(min(max(texture2D(t, vUv).rgb, 0.), vec3(6.)) * k, 1.); }', {t: {value: rtA.texture}, k: {value: 1}}, {blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor});
const hellP = blatt('varying vec2 vUv; uniform sampler2D t; void main(){ vec3 s = vec3(0.); vec2 e = vec2(1. / 1080., 1. / 1920.); for (int i = 0; i < 4; i++) { vec3 c = texture2D(t, vUv + e * (vec2(float(i / 2), float(i - 2 * (i / 2))) - .5)).rgb; float m = max(c.r, max(c.g, c.b)); s += c * smoothstep(.45, 1.2, m); } gl_FragColor = vec4(s / 4., 1.); }', {t: {value: sum.texture}});
const wisch = blatt('varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -8; i <= 8; i++) { float g = exp(-float(i * i) / 22.); s += texture2D(t, vUv + d * float(i)).rgb * g; w += g; } gl_FragColor = vec4(s / w, 1.); }', {t: {value: null}, d: {value: new THREE.Vector2()}}), HOF = [0, 1, 2, 3, 4].map(i => {const w = Math.round(540 / 2 ** i), h = Math.round(960 / 2 ** i), n = () => new THREE.WebGLRenderTarget(w, h, {type: THREE.HalfFloatType, depthBuffer: false}); return {w, h, a: n(), b: n(), q: i ? null : n()};});
const ende = blatt(`varying vec2 vUv; uniform sampler2D t, b0, b1, b2, b3, b4; uniform float hell; void main(){ vec3 c = texture2D(t, vUv).rgb; vec3 g = texture2D(b0, vUv).rgb * .05 + texture2D(b1, vUv).rgb * .05 + texture2D(b2, vUv).rgb * .06 + texture2D(b3, vUv).rgb * .07 + texture2D(b4, vUv).rgb * .08; c = (c + g) * hell; vec2 p = vUv - vec2(.5, .5); c *= 1. - .42 * smoothstep(.25, .95, length(p * vec2(1.05, 1.15)) * 1.25);
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, 1.04); gl_FragColor = vec4(max(c, 0.), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  float r = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor.rgb += (r - .5) / 200.; }`, {t: {value: sum.texture}, ...Object.fromEntries(HOF.map((s, i) => ['b' + i, {value: s.b.texture}])), hell: {value: za('hell', 1.0)}});
const mitte = V(0, 0, -.3), BLENDE = za('blende', .23), richte = (l, dir, m) => {l.target.position.copy(m); l.position.copy(m).addScaledVector(dir, 32); l.shadow.camera.up.set(0, 0, 1);};
function bild(t, n = N, dt = 0) {
  renderer.setRenderTarget(sum); renderer.setClearColor(0, 0); renderer.clear(); plus.u.k.value = 1 / n;
  for (let i = 0; i < n; i++) {const h2 = halton(i + 1, 2), h3 = halton(i + 1, 3), h5 = halton(i + 1, 5), h7 = halton(i + 1, 7), d = stelle(t + dt * (((i * .7548776) % 1) - .5)); U.saat.value = i + 1;
    const {dir, streu} = key.userData, w = 2 * PI * h3, r = Math.sqrt(h2) * streu * 1.4, a = V(0, 0, 1).cross(dir).normalize(), b = dir.clone().cross(a); richte(key, dir.clone().addScaledVector(a, Math.cos(w) * r).addScaledVector(b, Math.sin(w) * r).normalize(), mitte);
    const sz = Math.sqrt(1 - (i + .5) / n * .94), sr = Math.sqrt(1 - sz * sz), sa = 2 * PI * ((i * .61803399) % 1); richte(raum, V(Math.cos(sa) * sr, -sz, Math.sin(sa) * sr + .22).normalize(), mitte); renderer.shadowMap.needsUpdate = true;
    const pos = cam.position.clone(), re = V().setFromMatrixColumn(cam.matrixWorld, 0), up = V().setFromMatrixColumn(cam.matrixWorld, 1), P = cam.projectionMatrix, hh = Math.tan(cam.fov * PI / 360), hw = hh * W / H, la = 2 * PI * ((i * .61803399 + .3) % 1), lr = Math.sqrt((i + .5) / n) * BLENDE, lx = Math.cos(la) * lr, ly = Math.sin(la) * lr;
    cam.position.copy(pos).addScaledVector(re, lx).addScaledVector(up, ly); cam.updateMatrixWorld(); P.elements[8] += -lx / (d * hw) + (h5 - .5) * 2 / W; P.elements[9] += -ly / (d * hh) + (h7 - .5) * 2 / H; cam.projectionMatrixInverse.copy(P).invert();
    renderer.setRenderTarget(rtA); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, cam); renderer.autoClear = false; renderer.setRenderTarget(sum); renderer.render(plus.s, oc); renderer.autoClear = true;}
  renderer.setRenderTarget(HOF[0].q); renderer.render(hellP.s, oc); let q = HOF[0].q; for (const s of HOF) {wisch.u.t.value = q.texture; wisch.u.d.value.set(1 / s.w, 0); renderer.setRenderTarget(s.a); renderer.render(wisch.s, oc); wisch.u.t.value = s.a.texture; wisch.u.d.value.set(0, 1 / s.h); renderer.setRenderTarget(s.b); renderer.render(wisch.s, oc); q = s.b;}
  renderer.setRenderTarget(null); renderer.render(ende.s, oc);}

// ---------- Textebene ----------
const setOv = textebene({TITEL: [['t', -1, 99, 'Wenn nur Männer<br>ab 45 wählen']], SUB: [[-.2, 3.0, 'Was wäre, wenn nur Männer|ab 45 gewählt hätten?'], [3.06, 99, 'Die Union käme auf 34 Prozent,|die AfD auf 23.']], QUELLEN: [[0, 'Bundeswahlleiterin, Wahlstatistik 2025 · eigene Rechnung']]});
const gl = renderer.getContext(), warte = () => {renderer.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); return performance.now();};
window.setT = (t, n = N, dt = 0) => {setOv(t); const a = performance.now(); bild(t, n, dt); return warte() - a;};
window.stand = stand; window.masse = {X, Z, zv, MX, ENDE: T.ende};
bild(za('t', 5), 1); warte(); console.log('INFO Bild', window.setT(za('t', 5)).toFixed(0), 'ms, n =', N, 'Dreiecke', renderer.info.render.triangles); window.ready = true;
