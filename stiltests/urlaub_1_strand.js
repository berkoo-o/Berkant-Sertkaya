// Stiltest Urlaub 1 „Der Kalender-Strand“: neun Sonnenschirme = neun bundesweite Feiertage 2027. Eine Welle holt die vier, die aufs Wochenende fallen, fünf stehen auf trockenem Sand.
// Wasser, Sand und Schaum in urlaub_1_strand_wasser.js, Schirme und Liegen in urlaub_1_strand_dinge.js. window.setT(t) zeigt 0 bis 4 s, jedes Bild nur aus t.
import * as THREE from 'three';
import {Belichter, Kamera} from '../steuern_popup/src/szene.js';
import {textebene} from '../schrift/schrift.js';
import {U, zeit, boden, kamm, eta, muster, sandKarten, sandMaterial, wasserMaterial, FELD} from './urlaub_1_strand_wasser.js';
import {Netz, M, zufall, dingMaterial, schirmGeo, stoffMaterial, dachBild, liegeGeo, handtuch, buch, tasche, hut, sandalen, muschel, tang, MAST} from './urlaub_1_strand_dinge.js';
const PA = new URLSearchParams(location.search), PI = Math.PI, V = (...a) => new THREE.Vector3(...a), za = (k, v) => +(PA.get(k) || v);
await Promise.all(['800 40px "Inter Tight"', '600 40px "Inter Tight"'].map(f => document.fonts.load(f, 'ÄÖÜMRZ')));
const B = za('breit', 1080), Hh = Math.round(B * 16 / 9), cv = document.getElementById('gl'); cv.width = B; cv.height = Hh;
const renderer = new THREE.WebGLRenderer({canvas: cv, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); renderer.setPixelRatio(1); renderer.setSize(B, Hh, false);
const scene = new THREE.Scene(), fest = new THREE.Group(), R = zufall(11); scene.add(fest);

// ---------- Kalender: unten Januar bis Ostern, in der Mitte Mai, am Wasser Oktober und Dezember (letzte Zahl 1 = fällt aufs Wochenende) ----------
const TAGE = [['1. JAN.', 'FREITAG', -3.5, -3.86], ['26. MÄRZ', 'FREITAG', 0.04, -3.70], ['29. MÄRZ', 'MONTAG', 3.5, -3.84], ['1. MAI', 'SAMSTAG', -3.52, 0.12, 1], ['6. MAI', 'DONNERSTAG', 0.02, -0.08], ['17. MAI', 'MONTAG', 3.54, 0.04], ['3. OKT.', 'SONNTAG', -3.42, 3.72, 1], ['25. DEZ.', 'SAMSTAG', 0.08, 3.86, 1], ['26. DEZ.', 'SONNTAG', 3.48, 3.70, 1]];
const LX = 0.62, LY = -0.42; // Lage der beiden Liegen neben dem Mast

// ---------- Spuren im Sand (114 Bildpunkte je Meter) ----------
const KW = 2048, KH = 2730, km = KW / FELD[2], kx = x => (x - FELD[0]) * km, ky = y => KH - (y - FELD[1]) * km;
const leinwand = () => {const c = document.createElement('canvas'); c.width = KW; c.height = KH; const g = c.getContext('2d'); g.fillStyle = 'rgb(128,128,128)'; g.fillRect(0, 0, KW, KH); return [c, g];}, [ca, ga] = leinwand(), [cb, gb] = leinwand();
const fuss = s => {const c = document.createElement('canvas'); c.width = c.height = 72; const g = c.getContext('2d'); g.translate(36, 36); g.scale(s, 1);
  const T = [[0, 11, 5.2, 6.2], [1.4, 1, 3.6, 8], [-0.6, -8.5, 6.4, 6.6], [-4.6, -17.4, 2.6, 3], [-0.6, -18.2, 1.9, 2.3], [2.4, -17, 1.7, 2.1], [4.9, -15.2, 1.6, 1.9], [6.9, -12.8, 1.5, 1.7]];
  for (const [bl, f, p] of [[2.4, 'rgba(205,205,205,.55)', 3], [0.9, 'rgba(30,30,30,.80)', 0]]) {g.filter = `blur(${bl}px)`; g.fillStyle = f; for (const [x, y, a, b] of T) {g.beginPath(); g.ellipse(x, y, a + p, b + p, 0, 0, 7); g.fill();}} return c;}, FU = [fuss(1), fuss(-1)];
const delle = (g, x, y, r, a) => {const q = g.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, `rgba(40,40,40,${a})`); q.addColorStop(0.55, `rgba(70,70,70,${a * 0.7})`); q.addColorStop(0.75, `rgba(200,200,200,${a * 0.6})`); q.addColorStop(1, 'rgba(160,160,160,0)'); g.save(); g.translate(kx(x), ky(y)); g.rotate(R() * 6); g.scale(r * km * (0.6 + R() * 0.5), r * km); g.fillStyle = q; g.beginPath(); g.arc(0, 0, 1, 0, 7); g.fill(); g.restore();};
for (let i = 0; i < 3400; i++) delle(ga, -9 + R() * 18, -13 + R() * 17.4, 0.08 + R() * 0.13, 0.10 + R() * 0.26);
const gang = (P, a = 0.95) => {const c = new THREE.CatmullRomCurve3(P.map(p => V(p[0], p[1], 0))), n = Math.round(c.getLength() / 0.62); for (let i = 0; i < n; i++) {const p = c.getPointAt(i / n), q = c.getTangentAt(i / n), w = Math.atan2(q.x, q.y), s = i % 2 ? 1 : -1; ga.save(); ga.globalAlpha = a * (0.75 + R() * 0.25); ga.translate(kx(p.x + s * 0.085 * Math.cos(w) + (R() - 0.5) * 0.03), ky(p.y - s * 0.085 * Math.sin(w))); ga.rotate(w + s * 0.10 + (R() - 0.5) * 0.12); ga.scale(0.9, 0.9); ga.drawImage(FU[i % 2], -36, -36); ga.restore();}};
[[[-1.9, -13], [-1.6, -8], [-2.0, -4], [-1.5, -1], [-1.8, 1.4], [-1.2, 4.4]], [[-1.4, 3.2], [-2.1, -0.5], [-1.5, -5], [-2.2, -9], [-1.7, -13]], [[2.1, -13], [1.6, -8.2], [2.0, -4], [1.6, -0.6], [2.1, 4.6]], [[1.5, 2.6], [2.0, -2], [1.6, -6], [2.3, -13]], [[-9, -1.8], [-5, -2.1], [-2.4, -1.8], [1.4, -2.2], [5, -1.7], [9, -2.2]], [[9, -5.9], [4.4, -6.2], [0, -5.8], [-4, -6.3], [-9, -5.9]], [[-5.6, -13], [-5.5, -6], [-5.7, 0], [-5.4, 4.2]], [[5.6, -13], [5.4, -5], [5.8, 1], [5.5, 4.4]], [[-3, -13], [-0.6, -9.2], [3.2, -8.4], [9, -9.2]], [[0.8, -13], [0.2, -10], [-3.6, -8], [-9, -7.6]], [[4, -13], [3.4, -10.4], [6, -7.4], [9, -7]]].forEach((p, i) => gang(p, i % 2 ? 0.82 : 0.96));
for (const [, , x, y, weg] of TAGE) {if (!weg) continue;
  gb.filter = 'blur(2.6px)'; const st = (px, py, w, h, c) => {gb.fillStyle = c; gb.fillRect(kx(px - w / 2), ky(py + h / 2), w * km, h * km);};
  for (const s of [-1, 1]) {const lx = x + s * LX, ly = y + LY; for (const q of [-1, 1]) {st(lx + q * 0.40, ly, 0.05, 1.95, 'rgba(196,196,196,.75)'); st(lx + q * 0.33, ly, 0.085, 1.95, 'rgba(26,26,26,.95)'); st(lx, ly + q * 1.0, 0.74, 0.05, 'rgba(196,196,196,.7)'); st(lx, ly + q * 0.93, 0.70, 0.085, 'rgba(26,26,26,.95)');} for (let i = 1; i < 7; i++) st(lx, ly - 0.93 + i * 0.27, 0.56, 0.05, 'rgba(84,84,84,.38)');}
  const lo = (r, F) => {const q = gb.createRadialGradient(kx(x), ky(y), 0, kx(x), ky(y), r * km); for (const [p, c] of F) q.addColorStop(p, c); gb.fillStyle = q; gb.beginPath(); gb.arc(kx(x), ky(y), r * km, 0, 7); gb.fill();}; gb.filter = 'none';
  lo(0.46, [[0, 'rgba(235,235,235,1)'], [0.55, 'rgba(225,225,225,.95)'], [1, 'rgba(150,150,150,0)']]); lo(0.27, [[0, 'rgba(0,0,0,1)'], [0.62, 'rgba(8,8,8,1)'], [1, 'rgba(120,120,120,0)']]);}
{const karte = c => {const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; return t;}, ta = karte(ca), tb = karte(cb); muster(renderer); sandKarten(renderer, ta, tb); ta.dispose(); tb.dispose(); ca.width = cb.width = 1;}

// ---------- Sand und Wasser ----------
{const g = new THREE.PlaneGeometry(40, 56, 40, 320), p = g.attributes.position; for (let i = 0; i < p.count; i++) {const y = p.getY(i) + 12; p.setXYZ(i, p.getX(i), y, boden(y));} g.computeVertexNormals(); const m = new THREE.Mesh(g, sandMaterial(TAGE.filter(d => d[4]).map(d => [d[2], d[3]]))); m.receiveShadow = true; m.frustumCulled = false; fest.add(m);}
const wg = new THREE.PlaneGeometry(20, 26, 300, 400); wg.translate(0, 11, 0); const wasser = new THREE.Mesh(wg, wasserMaterial()); wasser.frustumCulled = false; wasser.receiveShadow = true; scene.add(wasser);

// ---------- Schirme und Liegen ----------
const DM = dingMaterial(), SG = schirmGeo(), LG = liegeGeo(), welt = new Netz(), schatten = m => {m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m;};
const SCH = TAGE.map(([tag, wt, x, y], i) => {const o = new THREE.Group(); o.add(schatten(new THREE.Mesh(SG.dach, stoffMaterial(dachBild(tag, wt)))), schatten(new THREE.Mesh(SG.rest, DM))); o.matrixAutoUpdate = false; o.matrix.copy(M(x, y, boden(y), 0.012 * Math.sin(i * 7), 0.014 * Math.sin(i * 5 + 1), (R() - 0.5) * 0.10)); fest.add(o); return o;});
const LIEG = [], leg = (x, y, w = 0, f = '#dfd3bd') => {LIEG.push({x, y, w, f}); return LIEG.length - 1;}, AUF = [];
const TUCH = [['#e9e2d4', '#a8323a'], ['#d9d2c4', '#5b7c8c'], ['#8ea3a8', '#e6dfd0'], ['#e4d9c3', '#b98d4c'], ['#c9d0cc', '#40586a'], ['#e9e2d4', '#7a8b6a']];
TAGE.forEach(([, , x, y, weg], i) => {
  const ly = y < -3 ? 0.62 : LY, a = leg(x - LX, y + ly, (R() - 0.5) * 0.06), b = leg(x + LX, y + ly, (R() - 0.5) * 0.06); if (weg) {LIEG[a].weg = LIEG[b].weg = i; AUF.push([a, handtuch(...TUCH[i % 6])]); return;}
  const auf = (k, n, m = M()) => {const l = LIEG[k]; welt.netz(n, M(l.x, l.y, boden(l.y), 0, 0, l.w).multiply(m));}, c = i % 2 ? b : a;
  auf(i % 2 ? a : b, handtuch(...TUCH[i % 6])); auf(c, buch(['#24516b', '#c8a24a', '#7c2f35', '#2f5a4c', '#d8d2c4'][i % 5]), M(0.10, 0.18, 0.395, 0, 0, 0.5 + i)); auf(c, hut(), M(-0.03, 0.62, 0.395, 0, 0, i));
  const bx = x + (i % 2 ? -0.02 : 0.02), by = y + (y < -3 ? 0.04 : -1.0), sx = x + (i % 2 ? 1.22 : -1.22), sy = y - 1.05 - (i % 3) * 0.1; welt.netz(tasche(), M(bx, by, boden(by), 0, 0, 0.3 - i * 0.2)); if (y > -3) welt.netz(sandalen(['#6b4226', '#2f3b46', '#8c2a31'][i % 3]), M(sx, sy, boden(sy), 0, 0, 0.5 - i * 0.4));});
// leere, helle Liegen: die normalen Tage
for (const [x, y, w] of [[-1.74, -3.05, 0.04], [1.78, -2.95, -0.05], [1.80, -0.35, 0.03], [-5.2, -3.1, 0.05], [5.24, -3.1, -0.04], [5.26, -0.4, 0.04], [-4.35, -8.1, 0.05], [-3.3, -8.0, -0.02], [-0.55, -8.2, 0.03], [0.5, -8.05, -0.04], [3.3, -8.1, 0.02], [4.35, -8.0, -0.05]]) leg(x, y, w, '#e0d6c4');
const LR = schatten(new THREE.InstancedMesh(LG.rahmen, DM, LIEG.length)), LP = schatten(new THREE.InstancedMesh(LG.polster, DM, LIEG.length)); fest.add(LR, LP);
LIEG.forEach((l, i) => {const m = M(l.x, l.y, boden(l.y), 0, 0, l.w); LR.setMatrixAt(i, m); LP.setMatrixAt(i, m); LR.setColorAt(i, new THREE.Color('#fff')); LP.setColorAt(i, new THREE.Color(l.f));});
const TU = AUF.map(([k, n]) => {const m = schatten(new THREE.Mesh(n.geo(), DM)); m.matrixAutoUpdate = false; fest.add(m); return [k, m];});
// Muscheln, Tang, Steinchen am Spülsaum und verstreut
{const S = ['#efe4d4', '#e2c9b4', '#d8b49c', '#f5efe6', '#b99a86'].map(muschel);
  for (let i = 0; i < 210; i++) {const n = i < 120, x = -7 + R() * 14, y = n ? 4.3 + (R() - 0.5) * 0.9 + 0.2 * Math.sin(x) : -11 + R() * 15, s = 0.012 + R() ** 3 * 0.030; welt.netz(S[i % 5], M(x, y, boden(y) - 0.002, (R() - 0.5) * 0.6, (R() - 0.5) * 0.6, R() * 6, s));}
  for (let i = 0; i < 70; i++) {const x = -7 + R() * 14, y = (i < 50 ? 4.2 + (R() - 0.5) * 0.5 : -10 + R() * 13) + 0.2 * Math.sin(x); welt.netz(tang(R, i % 3 ? '#4a3a22' : '#5d5a2c'), M(x, y, boden(y)));}}
fest.add(schatten(new THREE.Mesh(welt.geo(), DM)));

// ---------- Was die Welle mitnimmt ----------
// je Schirm: Trefferzeit, Ziel des Fußpunkts, weiteres Treiben je Sekunde, Kippwinkel, Fallrichtung (0 = zum Betrachter), Drehung um den Mast
const WEG = {3: {an: 0.40, z: [-3.05, 3.05], v: [0.02, 0.12], a: 0.98, f: -0.10, s: 0.24}, 6: {an: -0.06, z: [-3.62, 6.0], v: [-0.02, 0.24], a: 0.99, f: 0.14, s: -0.28}, 7: {an: 0.06, z: [0.10, 5.75], v: [0.05, 0.22], a: 0.96, f: 0.10, s: 0.04}, 8: {an: 0.0, z: [3.55, 6.70], v: [0.05, 0.16], a: 0.98, f: 0.12, s: -0.02}};
// je Liege: Schirm, Seite, Ziel, Drehung, Verspätung, Dauer (unter 1 s: erst schnell zur Seite, dann mit dem Sog hinaus)
const TREIB = [[3, -1, [-5.05, 2.15], 0.55, 0.10], [3, 1, [-1.36, 2.08], -0.74, 0.30], [6, -1, [-5.35, 4.75], 0.35, 0.05], [6, 1, [-1.68, 4.10], 0.62, -0.42, 0.86], [7, -1, [-1.55, 6.35], 1.9, -0.24, 1.25], [7, 1, [1.85, 3.30], -0.62, 0.25], [8, -1, [1.85, 6.10], -1.0, 0.10], [8, 1, [5.05, 3.45], -0.35, 0.10]].map(([i, s, z, dw, an, dauer = 1.65]) => ({i, z, dw, an, dauer, k: LIEG.findIndex(l => l.weg === i && (s < 0 ? l.x < TAGE[i][2] : l.x > TAGE[i][2]))}));
const weich = q => q <= 0 ? 0 : 1 - Math.exp(-((q / 0.46) ** 1.7)), zug = (q, d = 1.65) => {q = Math.min(1, Math.max(0, q / d)); return q * q * (3 - 2 * q);}, glocke = (q, m, b) => Math.exp(-(((q - m) / b) ** 2));
function schwimme(t) {
  for (const i of [3, 6, 7, 8]) {const w = WEG[i], [, , x, y] = TAGE[i], q = t - w.an, k = weich(q), z = zug(q), n = Math.max(0, q - 0.6), nn = n * n / (1 + n), bx = x + (w.z[0] - x) * z + w.v[0] * nn, by = y + (w.z[1] - y) * z + w.v[1] * nn - 0.45 * glocke(q, 0.45, 0.28) * k;
    const a = w.a * k + k * 0.05 * Math.sin(t * 3.1 + i * 2), h = Math.max(boden(by), eta(bx, by) - 0.07), bz = boden(by) + (h - boden(by)) * k + 0.03 * k * Math.sin(t * 3.7 + i), f = w.f * k + 0.06 * k * Math.sin(t * 1.9 + i), s = w.s * k + 0.05 * k * Math.sin(t * 2.3 + i * 3);
    SCH[i].matrix.copy(M(bx, by, bz).multiply(M(0, 0, 0, 0, 0, f)).multiply(M(0, 0, 0, a, 0, 0)).multiply(M(0, 0, 0, 0, 0, s))); SCH[i].matrixWorldNeedsUpdate = true; SCH[i].children[0].material.userData.nass.value = k;}
  TREIB.forEach(({i, z: [zx, zy], dw, an, dauer, k}, j) => {const l = LIEG[k], q = t - WEG[i].an - an * 0.5, u = weich(q), z = zug(q, dauer), n = Math.max(0, q - 0.6), x = l.x + (zx - l.x) * z + 0.05 * n, y = l.y + (zy - l.y) * (dauer < 1 ? zug(q + an * 0.5) : z) + 0.16 * n * n / (1 + n) - 0.30 * glocke(q, 0.45, 0.3) * u, b = boden(y), h = Math.max(b, eta(x, y) - 0.17), fl = Math.min(1, (h - b) / 0.08);
    const m = M(x, y, b + (h - b) * u, u * fl * (0.07 * Math.sin(t * 2.7 + j * 2) + 0.05), u * fl * 0.10 * Math.sin(t * 2.2 + j), l.w + dw * z + 0.05 * u * Math.sin(t * 1.4 + j)); LR.setMatrixAt(k, m); LP.setMatrixAt(k, m); for (const [r, tu] of TU) if (r === k) {tu.matrix.copy(m); tu.matrixWorldNeedsUpdate = true;}});
  LR.instanceMatrix.needsUpdate = LP.instanceMatrix.needsUpdate = true;}

// ---------- Gischt: Tropfen vom Wellenkamm, ballistisch, nur aus t ----------
const NT = 1500, TR = [...Array(NT)].map(() => ({b: -0.5 + R() * 2.6, l: 0.28 + R() * 0.45, x: -6.8 + R() * 13.6, d: (R() - 0.7) * 0.9, vx: (R() - 0.5) * 1.6, vy: -0.4 - R() * 2.6, vz: 0.9 + R() * 2.2, s: 0.005 + R() ** 3 * 0.013}));
for (const p of TR) {zeit(p.b); p.st = Math.min(1, U.uH.value * 1.3); p.y = kamm(p.x) + p.d; p.z = eta(p.x, p.y);}
const gischt = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({color: '#f4f8fa', roughness: 0.4, emissive: '#dfeef5', emissiveIntensity: 0.25}), NT); gischt.frustumCulled = false; fest.add(gischt);
const TM = new THREE.Matrix4();
function spruehe(t) {TR.forEach((p, i) => {const q = t - p.b, s = q > 0 && q < p.l ? p.s * (1 - 0.4 * q / p.l) : 0; TM.makeScale(s, s, s).setPosition(p.x + p.vx * q, p.y + p.vy * p.st * q, p.z + p.vz * p.st * q - 4.9 * q * q); gischt.setMatrixAt(i, TM);}); gischt.instanceMatrix.needsUpdate = true;}

// ---------- Belichtung: erst alles Feste mit Tiefenbild, dann das Wasser, das hindurchsieht und bricht ----------
const halton = (i, b) => {let f = 1, r = 0; while (i > 0) {f /= b; r += f * (i % b); i = Math.floor(i / b);} return r;}, BVS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
class Strand extends Belichter {
  constructor(r, s, o) {super(r, s, o); this.a.dispose(); this.sum.dispose(); const T = new THREE.DepthTexture(B, Hh, THREE.UnsignedIntType); this.a = new THREE.WebGLRenderTarget(B, Hh, {type: THREE.HalfFloatType, depthTexture: T}); this.b = new THREE.WebGLRenderTarget(B, Hh, {type: THREE.HalfFloatType}); this.sum = new THREE.WebGLRenderTarget(B, Hh, {type: THREE.FloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter});
    this.addM.uniforms.t.value = this.b.texture; this.endM.uniforms.t.value = this.sum.texture; U.tBild.value = this.a.texture; U.tTiefe.value = T; U.uRes.value.set(B, Hh); this.kopie = new THREE.Scene(); this.kopie.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({uniforms: {t: {value: this.a.texture}}, vertexShader: BVS, fragmentShader: 'varying vec2 vUv; uniform sampler2D t; void main(){ gl_FragColor = texture2D(t, vUv); }', depthTest: false, depthWrite: false})));
    this.sonnenrichtung.set(-0.62, 0.24, 0.80).normalize(); U.uSo.value.copy(this.sonnenrichtung); this.sonne.color.set('#fff0d8'); this.sonne.intensity = za('key', 4.9); this.himmel.color.set('#dce8f3'); this.himmel.intensity = za('fill', 1.25); this.hemi.color.set('#dbe6f0'); this.hemi.groundColor.set('#d9c4a2'); this.hemi.intensity = za('hemi', 0.45); this.sonne.shadow.mapSize.set(3072, 3072); this.himmel.shadow.mapSize.set(1024, 1024); for (const l of [this.sonne, this.himmel]) {l.shadow.normalBias = 0.012; l.shadow.bias = -0.0004;}
    const env = new THREE.Scene(); env.add(new THREE.Mesh(new THREE.SphereGeometry(20, 48, 24), new THREE.ShaderMaterial({side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec3 p; void main(){ vec3 d = normalize(p); vec3 c = mix(vec3(.62, .78, .92), vec3(.16, .38, .78), smoothstep(.0, .75, d.z)); float w = sin(d.x * 7. + 1.) * sin(d.y * 6. + d.x * 3.) * .5 + .5; c = mix(c, vec3(1.35, 1.35, 1.32), smoothstep(.62, .9, w) * .55 * smoothstep(.1, .4, d.z)); c += vec3(1., .86, .66) * 2.6 * pow(max(dot(d, normalize(vec3(-.62, .24, .80))), 0.), 24.); if (d.z < 0.) c = vec3(.55, .46, .34); gl_FragColor = vec4(c, 1.); }`}))); s.environment = new THREE.PMREMGenerator(r).fromScene(env, 0.01).texture; s.environmentIntensity = za('env', 0.42);
    this.endM.fragmentShader = this.endM.fragmentShader.replace('.30 * smoothstep', '.16 * smoothstep').replace('c, 1.10)', `c, ${za('satt', 1.10).toFixed(2)})`);}
  bild(t, setT, K, dt = 0.016) {const r = this.r, n = this.n, cam = K.cam, sd = this.sonnenrichtung, u = V(0, 0, 1).cross(sd).normalize(), v = sd.clone().cross(u), P = cam.projectionMatrix, right = V(), up = V(), pos = V(), je = Math.ceil(n / this.zeiten); r.shadowMap.autoUpdate = false; r.autoClear = false; r.setRenderTarget(this.sum); r.setClearColor(0, 0); r.clear(); this.addM.uniforms.k.value = 1 / n; this.sc = V(0, 0.4, 0);
    for (let i = 0; i < n; i++) {
      if (i % je === 0) {setT(this.zeiten > 1 ? t + dt * ((Math.floor(i / je) + 0.5) / this.zeiten - 0.5) : t); cam.updateMatrixWorld(); right.setFromMatrixColumn(cam.matrixWorld, 0); up.setFromMatrixColumn(cam.matrixWorld, 1); pos.copy(cam.position); U.uNF.value.set(cam.near, cam.far);}
      const h2 = halton(i + 1, 2), h3 = halton(i + 1, 3), h5 = halton(i + 1, 5), h7 = halton(i + 1, 7), a = 2 * PI * h3, rs = Math.sqrt(h2) * 0.022; this._richte(this.sonne, sd.clone().addScaledVector(u, Math.cos(a) * rs).addScaledVector(v, Math.sin(a) * rs).normalize(), K, 11.5);
      const sz = Math.sqrt(1 - (i + 0.5) / n * 0.93), sr = Math.sqrt(1 - sz * sz), sa = 2 * PI * ((i * 0.61803399) % 1); this._richte(this.himmel, V(Math.cos(sa) * sr, Math.sin(sa) * sr, sz), K, 11.5);
      const la = 2 * PI * ((i * 0.75487766) % 1), lr = Math.sqrt((i + 0.5) / n) * K.blende, lx = Math.cos(la) * lr, ly = Math.sin(la) * lr; cam.position.copy(pos).addScaledVector(right, lx).addScaledVector(up, ly); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const f = K.d, hh = Math.tan(cam.fov * PI / 360), hw = hh * B / Hh; P.elements[8] += -lx / (f * hw) + (h5 - 0.5) * 2 / B; P.elements[9] += -ly / (f * hh) + (h7 - 0.5) * 2 / Hh; cam.projectionMatrixInverse.copy(P).invert();
      wasser.visible = false; fest.visible = true; r.shadowMap.needsUpdate = true; r.setRenderTarget(this.a); r.setClearColor(0, 1); r.clear(); r.render(this.scene, cam); this.dreiecke = r.info.render.triangles;
      fest.visible = false; wasser.visible = true; r.setRenderTarget(this.b); r.clear(); r.render(this.kopie, this.oc); r.render(this.scene, cam); r.setRenderTarget(this.sum); r.render(this.addS, this.oc);}
    cam.position.copy(pos); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); r.setRenderTarget(null); r.clear(); r.render(this.endS, this.oc);}
}
const BE = new Strand(renderer, scene, {n: za('n', 96), zeiten: za('n', 96) >= 24 ? 4 : 1}), KA = new Kamera(), kv = PA.get('k') ? PA.get('k').split(',').map(Number) : null; BE.endM.uniforms.hell.value = za('hell', 1.0);
function szene(t) {zeit(t); schwimme(t); spruehe(t); const s = Math.min(1, Math.max(0, t / 4)); KA.stelle(kv ? [kv.slice(0, 3), ...kv.slice(3)] : [[0, 1.27 - 0.1 * s, 0], -2.2 + 2.6 * s, 60.4 - 0.8 * s, 12.95 - 0.6 * s, 40, 0.10]);}
if (PA.has('ohne')) document.getElementById('ov').style.display = 'none';
const setOv = textebene({TITEL: [['t', -1, 99, 'Feiertage 2027<b class="h">4 sind schon weg</b>']], SUB: [[-1, 99, '2027 klaut dir der Kalender | vier Feiertage.']], QUELLEN: [[-1, 'Mo-Fr-Woche, bundesweite Feiertage · Modell vereinfacht']]});
const px = new Uint8Array(4), gl = renderer.getContext();
window.setT = t => {const a = performance.now(); BE.bild(t, szene, KA); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); setOv(t); return window.dauer = (performance.now() - a) / 1000;};
const T0 = za('t', 1.95), n0 = BE.n; BE.n = 1; window.setT(T0); BE.n = n0; window.setT(T0); console.log('INFO Bild in', window.dauer.toFixed(2), 's, Dreiecke', Math.round(BE.dreiecke / 1000) + 'k'); window.ready = true;
