// „Abschiebungen“, Station E (Sammelflug): detailliertes Verkehrsflugzeug der A320-Familie, prozedural gebaut (1 Einheit ≈ 5 m).
// Rumpf als parametrische Fläche (Bug mit Radom und Cockpitfenstern, hochgezogener Heckkonus), Bemalung je Texel berechnet
// (weiß, hellgrauer Bauch, blaue Zierlinie, die ins blaue Leitwerk schwingt, Fenster mit Rahmen, Türen, Frachttüren; keine Airline, kein Kennzeichen).
// Gepfeilter Flügel mit V-Stellung, Sharklets, Klappen-/Spoiler-/Querruderlinien, Klappenschienen, Triebwerke (Einlauflippe, Fan, Spinner,
// Kern, Düse, Pylon), Höhen- und Seitenleitwerk, Fahrwerk, Lichter, Antennen. Mit cut = true: Oberschale (ROOF) abnehmbar, darunter
// eine saubere Schnittkante mit Wandstärke, Teppich, Sitze, Küchen, Toiletten, Cockpit. Dazu Fluggasttreppe, Bundespolizei-Fahrzeuge.
// Wiederholteile sind je Material zu einer Geometrie zusammengefasst (wenige Zeichenaufrufe).
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

const PI = Math.PI, TAU = 2 * PI;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mix = (a, b, k) => a + (b - a) * k;
const sst = (a, b, x) => {const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t);};
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.5, metalness: 0, ...o});
const glowM = (c, i = 1.5) => new THREE.MeshStandardMaterial({color: c, emissive: new THREE.Color(c), emissiveIntensity: i, roughness: 0.3});
const rgb = h => {const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255];};
const _q = new THREE.Quaternion(), _e = new THREE.Euler();
const T = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(V3(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz)), typeof s === 'number' ? V3(s, s, s) : s);
const rbox = (w, h, d, r = 0.004, seg = 2) => new RoundedBoxGeometry(w, h, d, seg, Math.max(0.0004, Math.min(r, w / 2 - 0.0004, h / 2 - 0.0004, d / 2 - 0.0004)));
const cyl = (r0, r1, h, n = 16, open = false) => new THREE.CylinderGeometry(r0, r1, h, n, 1, open);
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};

// ---------- Sammler: viele Teile je Material zu einer Geometrie ----------
function Batch() {const m = new Map();
  const norm = g => {g = g.index ? g.toNonIndexed() : g.clone(); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
    if (!g.attributes.normal) g.computeVertexNormals(); if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); g.clearGroups(); return g;};
  return {put(mat, geo, mtx) {const g = norm(geo); if (mtx) g.applyMatrix4(mtx); if (!m.has(mat)) m.set(mat, []); m.get(mat).push(g); return g;},
    flush(par, cast = true, recv = true) {const out = []; for (const [mat, list] of m) {const me = new THREE.Mesh(mergeGeometries(list), mat); me.castShadow = cast; me.receiveShadow = recv; par.add(me); out.push(me);} m.clear(); return out;}};}
// Geometrie an x spiegeln (Wicklung umdrehen, damit die Außenseite außen bleibt)
function mirrorX(geo) {const g = (geo.index ? geo.toNonIndexed() : geo.clone()); g.applyMatrix4(new THREE.Matrix4().makeScale(-1, 1, 1));
  for (const k of Object.keys(g.attributes)) {const a = g.attributes[k], s = a.itemSize; for (let i = 0; i < a.count; i += 3) for (let c = 0; c < s; c++) {const t = a.array[(i + 1) * s + c]; a.array[(i + 1) * s + c] = a.array[(i + 2) * s + c]; a.array[(i + 2) * s + c] = t;}}
  return g;}
// Fläche aus Ringen (rows[i][j] = V3); inside(i, j) liefert einen Punkt innen, danach wird die Wicklung ausgerichtet
function loftGeo(rows, uvs, inside, closeJ = false) {const n = rows.length, m = rows[0].length, pos = [], uv = [], idx = [];
  rows.forEach((r, i) => r.forEach((p, j) => {pos.push(p.x, p.y, p.z); uv.push(uvs ? uvs[i][j][0] : j / (m - 1), uvs ? uvs[i][j][1] : i / (n - 1));}));
  const J = closeJ ? m : m - 1;
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < J; j++) {const j2 = (j + 1) % m, a = i * m + j, b = (i + 1) * m + j, c = i * m + j2, d = (i + 1) * m + j2; idx.push(a, c, b, c, d, b);}
  if (inside) {const i0 = Math.floor((n - 1) / 2), j0 = Math.floor(m / 4), A = rows[i0][j0], B = rows[i0 + 1][j0], Cc = rows[i0][j0 + 1], nn = Cc.clone().sub(A).cross(B.clone().sub(A));
    if (nn.dot(A.clone().sub(inside(i0, j0))) < 0) for (let k = 0; k < idx.length; k += 3) {const t = idx[k + 1]; idx[k + 1] = idx[k + 2]; idx[k + 2] = t;}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeVertexNormals(); return g;}
// Leinwand-Textur aus einer Funktion je Texel (f(px, py, out) schreibt r, g, b in 0..255)
function pixTex(w, h, f, srgb = true) {const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), im = g.createImageData(w, h), d = im.data, o = [0, 0, 0];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {f(x + 0.5, y + 0.5, o); const k = (y * w + x) * 4; d[k] = o[0]; d[k + 1] = o[1]; d[k + 2] = o[2]; d[k + 3] = 255;}
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.userData.ctx = g; return t;}
// Abstandsfunktionen für saubere Kanten (Werte < 0 innen)
const sdRound = (px, py, hw, hh, r) => {const qx = Math.abs(px) - hw + r, qy = Math.abs(py) - hh + r; return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r;};
const cov = (d, px) => clamp(0.5 - d / px);
const blend = (o, c, a) => {if (a <= 0) return; o[0] += (c[0] - o[0]) * a; o[1] += (c[1] - o[1]) * a; o[2] += (c[2] - o[2]) * a;};
// Tragflächenprofil (NACA-ähnlich): halbe Dicke für Dicke 1, Wölbung
const naca = s => 5 * (0.2969 * Math.sqrt(Math.max(0, s)) - 0.126 * s - 0.3516 * s * s + 0.2843 * s ** 3 - 0.1015 * s ** 4);
const camber = s => (s < 0.4 ? (0.8 * s - s * s) / 0.16 : (0.2 + 0.8 * s - s * s) / 0.36) * 0.4;

// monotone kubische Interpolation (Fritsch-Carlson); am Anfang Sekantensteigung (runde Bugspitze), am Ende waagerecht
function monoFit(xs, ys) {const n = xs.length, dl = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (xs[i + 1] - xs[i - 1]) / ((2 * xs[i + 1] - xs[i] - xs[i - 1]) / dl[i - 1] + (xs[i + 1] + xs[i] - 2 * xs[i - 1]) / dl[i]);
  m[0] = dl[0];
  return x => {if (x <= xs[0]) return ys[0]; if (x >= xs[n - 1]) return ys[n - 1]; let i = 0; while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], u = (x - xs[i]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];};}

// ---------- Farben ----------
const SHARED = {};   // Texturen werden zwischen mehreren Flugzeugen geteilt (gleiche Bemalung)
const C = {white: '#f4f4f1', belly: '#dcdddf', blue: '#3d5a86', blueL: '#93acd0', glass: '#1c2631', frame: '#9ea5ae', line: '#b9bec5', dark: '#16181c', wing: '#d9dbde', wingLine: '#a7adb6', wingLE: '#c3c7cd'};

// =====================================================================================================================
// Flugzeug: Rumpf entlang z, Bug bei +z, Boden y = 0, Rumpfachse y = FY. cut = true: Oberschale in roof, Innenraum in cabin.
// =====================================================================================================================
export function makeAirliner(opt) {
  const {PL, PR: R, FY, cut = false, body, roof = body, cabin = null, lowDetail = false, regText = ''} = opt;
  const LN = 0.9, LT = 1.75, ZN = PL / 2, ZT = -PL / 2, YT = -0.078, YE = 0.2, RE = 0.042, WT = 0.026;   // Bug-, Heckkonuslänge, Bugspitze, APU-Auslass, Wandstärke
  const CFLR = -0.17;                    // Kabinenboden relativ zur Achse
  const BX = Batch(), BR = Batch(), BC = Batch();   // außen, Dach, Kabine
  const RM = [];                         // Materialien der Dachteile (werden gemeinsam ausgeblendet)
  const roofMat = (c, o = {}) => {const m = std(c, {...o, transparent: !!cut, opacity: 1}); if (cut) RM.push(m); return m;};

  // ---------- Rumpfquerschnitt: Breite w, Ober- und Unterkante, Mitte yc (relativ zur Achse) ----------
  // Bugkontur nach A320-Seitenriss (Werte in Rumpfradien über dem Abstand d von der Spitze), glatt interpoliert über sqrt(d) (runde Spitze)
  const ND = [0, 0.03, 0.1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.6, 2.0, 2.25], NDM = 2.25;
  const NS = ND.map(d => Math.sqrt(d / NDM));
  const NTOP = monoFit(NS, [-0.25, -0.08, 0.06, 0.25, 0.45, 0.585, 0.725, 0.85, 0.94, 0.988, 1.0]);
  const NBOT = monoFit(NS, [-0.25, -0.40, -0.51, -0.67, -0.82, -0.905, -0.955, -0.982, -0.997, -1.0, -1.0]);
  const NWID = monoFit(NS, [0, 0.18, 0.32, 0.51, 0.71, 0.83, 0.905, 0.95, 0.985, 0.998, 1.0]);
  const PMEMO = new Map();
  function prof(z) {if (z > ZN) {const m = PMEMO.get(z); if (m) return m; if (PMEMO.size > 40000) PMEMO.clear(); const r = prof0(z); PMEMO.set(z, r); return r;} return prof0(z);}
  function prof0(z) {
    if (z > ZN) {const s = Math.sqrt(clamp((ZN + LN - z) / LN));
      const top = R * NTOP(s), bot = R * NBOT(s), w = R * Math.max(0, NWID(s));
      return {w, top, bot, yc: (top + bot) / 2};}
    if (z < ZT) {const u = Math.min(1, (ZT - z) / LT);
      const top = R - (R - (YE + RE)) * Math.pow(u, 2.0);
      const bot = -R + (R + YE - RE) * Math.pow(u, 1.32);
      const w = R - (R - RE) * Math.pow(u, 1.75);
      return {w, top, bot, yc: (top + bot) / 2};}
    return {w: R, top: R, bot: -R, yc: 0};}
  // Punkt auf dem Rumpf: ph = 0 oben, PI/2 links (+x), PI unten, 3PI/2 rechts; ins = nach innen versetzt (Innenwand)
  function fusPt(z, ph, ins = 0, out = V3()) {const p = prof(z), w = Math.max(0, p.w - ins), c = Math.cos(ph), h = c >= 0 ? Math.max(0, p.top - ins - p.yc) : Math.max(0, p.yc - p.bot - ins);
    return out.set(w * Math.sin(ph), FY + p.yc + h * c, z);}
  // Winkel (linke Seite), bei dem der Querschnitt die Höhe y (relativ zur Achse) erreicht
  function phAtY(z, y, ins = 0) {const p = prof(z), top = p.top - ins, bot = p.bot + ins; if (y >= top) return 0; if (y <= bot) return PI;
    return y >= p.yc ? Math.acos(clamp((y - p.yc) / (top - p.yc), -1, 1)) : Math.acos(clamp((y - p.yc) / (p.yc - bot), -1, 1));}
  const xAtY = (z, y, ins = 0) => {const ph = phAtY(z, y, ins); return fusPt(z, ph, ins).x;};
  // Fläche aus Stationen zs (aufsteigend) und Winkelbereich je Station
  const _A = V3(), _B = V3(), _C = V3(), _D = V3(), _P = V3();
  function fuseGeo(zs, rng, nph, ins, uvf, inward = false) {const pos = [], nor = [], uv = [], idx = [], zmax = ZN + LN * 0.998, e = 2e-4;
    for (const z of zs) {const [a, b] = rng(z);
      for (let j = 0; j <= nph; j++) {const ph = a + (b - a) * j / nph; fusPt(z, ph, ins, _P); pos.push(_P.x, _P.y, _P.z);
        const zz = Math.min(z, zmax); fusPt(zz + e, ph, ins, _A); fusPt(zz - e, ph, ins, _B); fusPt(zz, ph + e, ins, _C); fusPt(zz, ph - e, ins, _D);
        const n = _A.sub(_B).cross(_C.sub(_D)).normalize(); if (inward) n.negate(); nor.push(n.x || 0, n.y || 0, n.z || 1); const [u, v] = uvf(z, ph); uv.push(u, v);}}
    const W = nph + 1;
    for (let i = 0; i < zs.length - 1; i++) for (let j = 0; j < nph; j++) {const a = i * W + j, b = a + W, c = a + 1, d = b + 1; if (!inward) idx.push(a, b, c, c, b, d); else idx.push(a, c, b, c, d, b);}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return g;}
  const range = (a, b, n, pw = 1) => Array.from({length: n + 1}, (_, k) => a + (b - a) * (pw === 1 ? k / n : 1 - Math.pow(1 - k / n, pw)));

  // ---------- Lage der Türen, Fenster, Notausstiege ----------
  const ZB = ZN + LN * 0.745;   // vordere Druckwand an der Radomfuge: bis hier ist die Oberschale abnehmbar
  const DOOR1 = ZN - 0.3, DOOR4 = ZT + 0.4, DHW = 0.081, EXITS = [0.13, 0.005];
  const WIN = []; for (let z = DOOR1 - 0.19; z > DOOR4 + 0.15; z -= 0.107) {if (EXITS.some(e => Math.abs(z - e) < 0.085)) continue; WIN.push(z);} EXITS.forEach(e => WIN.push(e));
  WIN.sort((a, b) => a - b);
  const WINT = new Float32Array(2048); for (let i = 0; i < 2048; i++) {const z = ZT + (i + 0.5) / 2048 * (ZN - ZT); let b = 1e9; for (const w of WIN) if (Math.abs(z - w) < Math.abs(z - b)) b = w; WINT[i] = b;}
  const WINAT = z => {const i = Math.floor((z - ZT) / (ZN - ZT) * 2048); const a = WINT[Math.max(0, Math.min(2047, i))], c = WINT[Math.max(0, Math.min(2047, i + 1))]; return Math.abs(z - a) < Math.abs(z - c) ? a : c;};
  const WS = 0.06, WHH = 0.034, WHW = 0.0235;              // Fenstermitte (Bogen über dem Äquator), halbe Höhe, halbe Breite

  // ---------- Bemalung des Rumpfs (je Texel) ----------
  const cheatY = z => z > ZT + 0.15 ? -0.062 : mix(-0.062, 0.385, sst(ZT + 0.15, ZT - 0.4, z));
  const cheatH = z => z > ZT + 0.15 ? 0.011 : mix(0.011, 0.02, sst(ZT + 0.15, ZT - 0.4, z));
  const COL = {white: rgb(C.white), belly: rgb(C.belly), blue: rgb(C.blue), blueL: rgb(C.blueL), glass: rgb(C.glass), frame: rgb(C.frame), line: rgb(C.line), dark: rgb(C.dark),
    radome: rgb('#ecebe7'), glassHi: rgb('#3a4a5c'), inner: rgb('#2a2e35'), sill: rgb('#8f949b')};
  // Cockpitfenster als Vierecke in (Winkel von oben in Grad, Bug-Anteil u) – linke Seite, rechts gespiegelt
  // Cockpitfenster (linke Seite, in Rumpfradien): Frontscheibe in der Vorderansicht (x, y), Seitenfenster in der Seitenansicht (Abstand d von der Spitze, y)
  const CKF = [[[0.04, 0.52], [0.04, 0.765], [0.49, 0.675], [0.6, 0.415]]];
  const CKS = [[[1.04, 0.395], [1.3, 0.685], [1.57, 0.7], [1.57, 0.375]], [[1.645, 0.372], [1.645, 0.7], [1.82, 0.69], [1.97, 0.365]]];
  const inQuad = (q, x, y) => {let d = -1e9; for (let i = 0; i < 4; i++) {const [ax, ay] = q[i], [bx, by] = q[(i + 1) % 4], ex = bx - ax, ey = by - ay, l = Math.hypot(ex, ey); d = Math.max(d, ((x - ax) * ey - (y - ay) * ex) / l);} return d;};
  // Vierecke einheitlich ausrichten (positiver Abstand außen)
  const ccw = q => {let a = 0; for (let i = 0; i < 4; i++) {const [x0, y0] = q[i], [x1, y1] = q[(i + 1) % 4]; a += x0 * y1 - x1 * y0;} return a < 0 ? q.slice().reverse() : q;};
  const CKFQ = CKF.map(ccw), CKSQ = CKS.map(ccw);
  const DEBUG = opt.debugGrid;
  function paintFus(z, ph, pz, ps, o) {   // pz, ps: Texelgröße entlang z und entlang des Umfangs (Einheiten)
    fusPt(z, ph, 0, _P); const y = _P.y - FY, side = _P.x >= 0 ? 1 : -1, phs = side > 0 ? ph : TAU - ph;   // phs: 0 oben .. PI unten
    const p = prof(z), py = ps * Math.max(0.15, Math.abs(Math.sin(phs)));   // Texelgröße in y (grob)
    o[0] = COL.white[0]; o[1] = COL.white[1]; o[2] = COL.white[2]; let rough = 0.3;
    const u = z > ZN ? (z - ZN) / LN : 0;
    if (z > ZN) {const rs = 0.66 + 0.09 * Math.cos(phs); if (u > rs) blend(o, COL.radome, 1);   // Radom etwas wärmer, mit Fuge
      blend(o, COL.line, cov(Math.abs(u - rs) * LN - 0.0012, pz) * 0.9);}
    // grauer Bauch
    blend(o, COL.belly, cov((y + 0.245), py));
    blend(o, COL.line, 0.35 * cov(Math.abs(y + 0.245) - 0.0008, py));
    // blaue Zierlinie: läuft unter den Fenstern, beginnt spitz hinter dem Cockpit und schwingt am Heck ins Seitenleitwerk
    {const yl = cheatY(z), hh = cheatH(z) * (z > ZN ? sst(0.45, 0.18, u) : 1); if (hh > 0.0005) blend(o, COL.blue, cov(Math.abs(y - yl) - hh, py));}
    // Kabinenfenster und Türen (zylindrischer Teil)
    if (z <= ZN + 0.001 && z >= ZT - 0.001) {const s = R * (PI / 2 - phs);   // Bogen über dem Äquator
      const wz = WINAT(z), d = Math.abs(s - WS) > 0.06 ? 1 : sdRound(z - wz, s - WS, WHW, WHH, 0.017);
      blend(o, COL.frame, cov(d - 0.0045, pz)); blend(o, COL.glass, cov(d, pz)); blend(o, COL.glassHi, cov(d, pz) * 0.35 * sst(-0.02, 0.03, (s - WS) - (z - wz) * 0.5));
      if (d < 0.003) rough = 0.08;
      // Türen L1/R1, L4/R4 (L1 offen: dunkle Öffnung mit Schwelle)
      for (const dz of [DOOR1, DOOR4]) {if (Math.abs(z - dz) > 0.12) continue; const dd = sdRound(z - dz, s - 0.016, DHW, 0.192, 0.024), open = side > 0 && dz === DOOR1 && cut !== 'closed';
        if (open) {blend(o, COL.inner, cov(dd, pz)); blend(o, COL.dark, cov(dd + 0.012, pz) * 0.7); blend(o, COL.sill, cov(Math.max(dd, s + 0.165), pz)); continue;}
        blend(o, COL.line, cov(Math.abs(dd) - 0.0018, pz));
        const dw = sdRound(z - dz, s - WS - 0.005, 0.017, 0.024, 0.012); blend(o, COL.frame, cov(dw - 0.004, pz)); blend(o, COL.glass, cov(dw, pz)); if (dw < 0) rough = 0.08;
        blend(o, COL.line, cov(sdRound(z - dz - side * 0.045, s + 0.02, 0.012, 0.004, 0.003), pz));}
      // Notausstiege über dem Flügel
      if (Math.abs(z - 0.07) < 0.2) for (const ez of EXITS) blend(o, COL.line, cov(Math.abs(sdRound(z - ez, s - 0.02, 0.048, 0.1, 0.02)) - 0.0016, pz));
      // Frachttüren (rechts) und kleine Klappen (links)
      if (side < 0) {for (const [cz, hw] of [[1.62, 0.18], [-1.22, 0.18], [-2.15, 0.075]]) blend(o, COL.line, cov(Math.abs(sdRound(z - cz, s + 0.245, hw, hw > 0.1 ? 0.11 : 0.07, 0.02)) - 0.0016, pz));}
      else {for (const [cz, sy, hw, hh] of [[2.25, -0.3, 0.04, 0.03], [-0.95, -0.33, 0.035, 0.025], [1.2, -0.35, 0.05, 0.03]]) blend(o, COL.line, cov(Math.abs(sdRound(z - cz, s - sy, hw, hh, 0.006)) - 0.0013, pz));}
      // feine Rumpfnähte
      for (const zz of [ZN - 0.01, ZT + 0.01, 1.05, -1.15]) blend(o, COL.line, 0.35 * cov(Math.abs(z - zz) - 0.0006, pz));}
    // Cockpitfenster mit schwarzem Rahmen
    if (z > ZN) {const dR = (ZN + LN - z) / R, yR = y / R, xR = Math.abs(_P.x) / R; let best = 1e9;
      for (const q of CKFQ) best = Math.min(best, inQuad(q, xR, yR));
      for (const q of CKSQ) best = Math.min(best, inQuad(q, dR, yR));
      if (best < 0.05) {blend(o, COL.dark, cov(best - 0.03, 0.005)); blend(o, COL.glass, cov(best, 0.005)); blend(o, COL.glassHi, cov(best, 0.005) * 0.35 * sst(0.45, 0.8, yR)); if (best < 0.002) rough = 0.06;}
      // Abdeckung der Wischer unter der Frontscheibe, statische Öffnungen, Sonden-Sockel
      blend(o, COL.line, 0.6 * cov(sdRound(xR - 0.26, yR - 0.43, 0.05, 0.006, 0.004), 0.004));
      for (const [dd, yy] of [[1.75, 0.02], [1.9, -0.05]]) blend(o, COL.line, 0.45 * cov(Math.abs(Math.hypot(dR - dd, yR - yy) - 0.014) - 0.003, 0.004));
      if (DEBUG) {const ad = phs * 180 / PI, g1 = Math.abs(((ad + 5) % 10) - 5), g2 = Math.abs(((u * 100 + 2.5) % 5) - 2.5); if (g1 < 0.25) o[0] = 255, o[1] = o[2] = 0; if (g2 < 0.12) o[2] = 255, o[0] = o[1] = 0;}}
    return rough;}

  // ---------- Texturen des Rumpfs (Zylinder, Bug, Heck) ----------
  const TXC = [4096, 2048], TXN = [1024, 2048], TXT = [512, 1024];
  const _o = [0, 0, 0];
  const mkFusTex = (z0, z1, [w, h]) => {const pz = (z1 - z0) / w;
    const map = pixTex(w, h, (x, y, o) => {const z = z0 + x * pz, ph = y / h * TAU, ps = Math.max(0.02, prof(z).w) * TAU / h; paintFus(z, ph, pz, ps, o);});
    const rmap = pixTex(w / 2, h / 2, (x, y, o) => {const z = z0 + x * 2 * pz, ph = y / (h / 2) * TAU, ps = Math.max(0.02, prof(z).w) * TAU / (h / 2); const r = paintFus(z, ph, pz * 2, ps, _o); o[0] = o[1] = o[2] = Math.round(clamp(r) * 255);}, false);
    return {map, rmap};};
  const FT = SHARED.fus || (SHARED.fus = {TC: mkFusTex(ZT, ZN, TXC), TN: mkFusTex(ZN, ZN + LN, TXN), TTl: mkFusTex(ZT - LT, ZT, TXT)}), {TC, TN, TTl} = FT;
  if (regText && !FT.reg && (FT.reg = 1)) {const g = TC.map.userData.ctx, [w, h] = TXC, kz = w / (ZN - ZT), ks = h / (TAU * R), zc = ZT + 0.17, sTop = 0.16;
    g.font = `600 ${Math.round(0.036 * ks)}px "Inter Tight", sans-serif`; g.fillStyle = C.blue; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const side of [1, -1]) {const ph = side > 0 ? PI / 2 - sTop / R : TAU - (PI / 2 - sTop / R), px = (zc - ZT) * kz, py = ph / TAU * h;
      g.setTransform(side > 0 ? -kz / ks : kz / ks, 0, 0, side > 0 ? 1 : -1, px, py); g.fillText(regText, 0, 0);}
    g.setTransform(1, 0, 0, 1, 0, 0); TC.map.needsUpdate = true;}
  const uvC = (z, ph) => [(z - ZT) / (ZN - ZT), 1 - ph / TAU], uvN = (z, ph) => [(z - ZN) / LN, 1 - ph / TAU], uvT = (z, ph) => [(z - (ZT - LT)) / LT, 1 - ph / TAU];
  const MCYL = std('#ffffff', {map: TC.map, roughnessMap: TC.rmap, roughness: 1}), MNOSE = std('#ffffff', {map: TN.map, roughnessMap: TN.rmap, roughness: 1}), MTAIL = std('#ffffff', {map: TTl.map, roughnessMap: TTl.rmap, roughness: 1});
  const RCYL = cut ? roofMat('#ffffff', {map: TC.map, roughnessMap: TC.rmap, roughness: 1}) : MCYL, RNOSE = cut ? roofMat('#ffffff', {map: TN.map, roughnessMap: TN.rmap, roughness: 1}) : MNOSE;
  const NPH = lowDetail ? 40 : 72;
  {const zc = range(ZT, ZN, 12), zn = range(ZN, ZN + LN, lowDetail ? 26 : 48, 1.7), zt = range(ZT - LT, ZT, lowDetail ? 16 : 30);
    const lowR = z => {const a = phAtY(z, 0); return [a, TAU - a];}, upR = z => {const a = phAtY(z, 0); return [-a, a];};
    BX.put(MCYL, fuseGeo(zc, lowR, NPH, 0, uvC)); BR.put(RCYL, fuseGeo(zc, upR, NPH, 0, uvC));
    if (cut) {const zn1 = range(ZN, ZB, lowDetail ? 16 : 30), zn2 = range(ZB, ZN + LN, lowDetail ? 16 : 30, 1.7);
      BX.put(MNOSE, fuseGeo([...zn1, ...zn2.slice(1)], lowR, NPH, 0, uvN)); BR.put(RNOSE, fuseGeo(zn1, upR, NPH, 0, uvN)); BX.put(MNOSE, fuseGeo(zn2, upR, NPH, 0, uvN));}   // gleiche Stationen unten und oben: keine Lücke an der Naht
    else {BX.put(MNOSE, fuseGeo(zn, lowR, NPH, 0, uvN)); BX.put(MNOSE, fuseGeo(zn, upR, NPH, 0, uvN));}
    BX.put(MTAIL, fuseGeo(zt, () => [0, TAU], 2 * NPH, 0, uvT));}
  // APU-Auslass am Heckkonus
  {const z = ZT - LT, m = std('#3b3e44', {roughness: 0.4, metalness: 0.6});
    BX.put(m, cyl(RE * 0.92, RE * 0.92, 0.03, 20, true), T(0, FY + YE, z + 0.005, PI / 2, 0, 0)); BX.put(std('#121315', {roughness: 0.9}), new THREE.CircleGeometry(RE * 0.9, 20), T(0, FY + YE, z + 0.018, 0, PI, 0));}

  // ---------- Tragflächen, Höhen- und Seitenleitwerk als Profil-Loft ----------
  // Station: {le: Vorderkante, c: Sehne, t: Dicke, dir: Sehnenrichtung (nach hinten), up: Profilnormale}
  const NA = lowDetail ? 14 : 26;
  const LOOP = []; for (let k = 0; k <= NA; k++) LOOP.push([0.5 * (1 + Math.cos(k / NA * PI)), 1]); for (let k = 1; k <= NA; k++) LOOP.push([0.5 * (1 - Math.cos(k / NA * PI)), -1]);
  const secPt = (st, s, side, cam = 0.018) => st.le.clone().addScaledVector(st.dir, s * st.c).addScaledVector(st.up, st.c * (cam * camber(s) + side * st.t * naca(s)));
  function liftGeo(sts, cam) {const rows = sts.map(st => LOOP.map(([s, side]) => secPt(st, s, side, cam)));
    const L = [0]; for (let i = 1; i < sts.length; i++) L.push(L[i - 1] + sts[i].le.distanceTo(sts[i - 1].le));
    const uvs = rows.map((r, i) => r.map((_, j) => [j / (LOOP.length - 1), L[i] / L[L.length - 1]]));
    // innen: Punkt auf der Profilsehne
    return {geo: loftGeo(rows, uvs, (i, j) => secPt(sts[i], LOOP[j][0], 0, 0)), L};}
  const stn = (x, y, z, c, t, up = V3(0, 1, 0), dir = V3(0, 0, -1)) => ({le: V3(x, y, z), c, t, up: up.clone().normalize(), dir: dir.clone().normalize()});
  // Flügel (links, +x): Wurzel im Rumpf, Knick an der Hinterkante, Spitze, dann Sharklet nach oben
  const WSW = 0.51, WDH = 0.09, WY0 = FY - 0.3, WZ0 = 0.80, WC0 = 1.5, WX0 = 0.2;
  const wLE = x => V3(x, WY0 + (x - WX0) * WDH, WZ0 - (x - WX0) * WSW);
  const WK = 1.3, WTIP = 3.45, wTE = x => x <= WK ? WZ0 - WC0 : mix(WZ0 - WC0, -1.1575, (x - WK) / (WTIP - WK));
  const wChord = x => wLE(x).z - wTE(x);
  const WST = [];
  for (const x of [WX0, 0.75, WK, 1.9, 2.6, WTIP]) {const t = x <= WK ? mix(0.128, 0.115, (x - WX0) / (WK - WX0)) : mix(0.115, 0.1, (x - WK) / (WTIP - WK)); const le = wLE(x); WST.push(stn(le.x, le.y, le.z, wChord(x), t));}
  {const rb = 0.1, a0 = Math.atan(WDH), A = 1.36, T0 = wLE(WTIP), Cc = V3(T0.x - rb * Math.sin(a0), T0.y + rb * Math.cos(a0), 0); let zle = T0.z, chord = 0.3, last = null;
    for (let k = 1; k <= 7; k++) {const a = a0 + A * k / 7, p = V3(Cc.x + rb * Math.sin(a), Cc.y - rb * Math.cos(a), 0); zle = T0.z - 0.7 * rb * A * k / 7; chord = mix(0.3, 0.26, k / 7);
      WST.push(stn(p.x, p.y, zle, chord, mix(0.1, 0.09, k / 7), V3(-Math.sin(a), Math.cos(a), 0))); last = {p, a};}
    const d = V3(Math.cos(last.a), Math.sin(last.a), 0), up = V3(-Math.sin(last.a), Math.cos(last.a), 0);
    for (const [f, c, t] of [[0.5, 0.18, 0.085], [1, 0.1, 0.08]]) {const p = last.p.clone().addScaledVector(d, 0.4 * f); WST.push(stn(p.x, p.y, zle - 1.15 * 0.4 * f, c, t, up));}
    const e = WST[WST.length - 1], tip = stn(e.le.x + d.x * 0.006, e.le.y + d.y * 0.006, e.le.z - 0.01, 0.08, 0.012, up); WST.push(tip);}
  const WING = liftGeo(WST, 0.018), WSPAN = WING.L[WING.L.length - 1], WSHARK = WING.L[5];
  // Bemalung der Fläche: Spaltlinien von Vorflügeln, Spoilern, Klappen, Querruder; Sharklet blau
  const sOfU = u => {const j = u * (LOOP.length - 1), k = Math.floor(clamp(j, 0, LOOP.length - 2)), f = j - k; return [mix(LOOP[k][0], LOOP[k + 1][0], f), j <= NA ? 1 : -1];};
  const WCOL = {base: rgb(C.wing), line: rgb(C.wingLine), le: rgb(C.wingLE), blue: rgb(C.blue), white: rgb(C.white), walk: rgb('#c9ccd1')};
  const stAt = (L, sts, sig) => {let i = 0; while (i < L.length - 2 && L[i + 1] < sig) i++; const f = clamp((sig - L[i]) / (L[i + 1] - L[i])); return {c: mix(sts[i].c, sts[i + 1].c, f), x: mix(sts[i].le.x, sts[i + 1].le.x, f)};};
  const WTW = 2048, WTH = 1024;
  const wingTex = SHARED.wing || (SHARED.wing = pixTex(WTW, WTH, (px, py, o) => {const W_ = WTW, u = px / W_, v = 1 - py / WTH, sig = v * WSPAN, [s, side] = sOfU(u), st = stAt(WING.L, WST, sig), c = st.c, x = st.x;
    o[0] = WCOL.base[0]; o[1] = WCOL.base[1]; o[2] = WCOL.base[2];
    const ps = c * 2 * PI / W_ * 0.5 + 0.0008, pspan = WSPAN / WTH;   // Texelgröße entlang Sehne und Spannweite
    if (sig > WSHARK + 0.02) {blend(o, WCOL.blue, 1); blend(o, WCOL.white, cov(Math.abs((s - 0.12) * c) - 0.004, ps) * (side > 0 ? 0 : 1)); return;}
    blend(o, WCOL.blue, sst(WSHARK - 0.01, WSHARK + 0.02, sig));
    if (s < 0.04) blend(o, WCOL.le, 1);
    const ln = (d, w = 0.0016) => blend(o, WCOL.line, cov(Math.abs(d) - w, Math.max(ps, 0.0012)));
    const lns = (d, w = 0.0016) => blend(o, WCOL.line, cov(Math.abs(d) - w, Math.max(pspan, 0.0012)));
    const inS = (a, b) => x > a && x < b;
    if (side > 0) {
      if (inS(0.36, WTIP - 0.05)) ln((s - 0.14) * c);                                      // Vorflügel
      for (const xb of [1.0, 1.55, 2.05, 2.55, 3.0]) if (s < 0.14) lns(x - xb);
      if (inS(0.62, 2.3)) {ln((s - 0.6) * c); for (let k = 0; k <= 5; k++) if (s > 0.6 && s < 0.78) lns(x - mix(0.62, 2.3, k / 5));}   // Spoiler
      if (inS(0.36, 2.32)) ln((s - 0.78) * c);                                              // Klappen
      if (inS(2.36, 3.2)) ln((s - 0.76) * c);                                               // Querruder
      for (const xb of [0.36, WK, 2.32, 2.36, 3.2]) if (s > 0.76) lns(x - xb);
      if (inS(0.4, 0.95) && s > 0.2 && s < 0.55) blend(o, WCOL.walk, 0.6 * cov(Math.abs(x - 0.68) - 0.26, pspan) * cov(Math.abs((s - 0.37) * c) - 0.12 * c, ps) * 0.0);   // (Laufweg weggelassen)
    } else {if (inS(0.36, 2.32)) ln((s - 0.8) * c); if (inS(2.36, 3.2)) ln((s - 0.78) * c); for (const xb of [0.36, WK, 2.32, 3.2]) if (s > 0.78) lns(x - xb);}
  }));
  wingTex.wrapS = wingTex.wrapT = THREE.ClampToEdgeWrapping;
  const MWING = std('#ffffff', {map: wingTex, roughness: 0.42});
  BX.put(MWING, WING.geo); BX.put(MWING, mirrorX(WING.geo));
  // Punkt auf der Flügelunterseite/-oberseite an Spannweitenposition x (nur gerader Teil)
  const wingY = (x, s, side) => {const i = WST.findIndex((st, k) => k < 5 && WST[k + 1].le.x >= x), a = WST[Math.max(0, i)], b = WST[Math.max(0, i) + 1], f = clamp((x - a.le.x) / (b.le.x - a.le.x));
    const st = {le: a.le.clone().lerp(b.le, f), c: mix(a.c, b.c, f), t: mix(a.t, b.t, f), up: V3(0, 1, 0), dir: V3(0, 0, -1)}; return secPt(st, s, side);};

  // Höhenleitwerk
  const HST = [stn(0.05, FY + 0.12, -3.85, 0.72, 0.1), stn(0.7, FY + 0.12 + 0.65 * 0.105, -3.85 - 0.65 * 0.625, 0.49, 0.095), stn(1.28, FY + 0.12 + 1.23 * 0.105, -3.85 - 1.23 * 0.625, 0.26, 0.09)];
  {const e = HST[2]; HST.push(stn(e.le.x + 0.006, e.le.y + 0.0006, e.le.z - 0.008, 0.24, 0.012));}
  const HS = liftGeo(HST, 0);
  const hsTex = SHARED.hs || (SHARED.hs = pixTex(1024, 512, (px, py, o) => {const u = px / 1024, v = 1 - py / 512, [s, side] = sOfU(u), sig = v * HS.L[HS.L.length - 1], st = stAt(HS.L, HST, sig), c = st.c;
    o[0] = WCOL.base[0]; o[1] = WCOL.base[1]; o[2] = WCOL.base[2]; if (s < 0.035) blend(o, WCOL.le, 1);
    blend(o, WCOL.line, cov(Math.abs((s - 0.72) * c) - 0.0015, 0.0015)); blend(o, WCOL.line, cov(Math.abs(st.x - 0.68) - 0.0015, 0.003) * (s > 0.72 ? 1 : 0));}));
  hsTex.wrapS = hsTex.wrapT = THREE.ClampToEdgeWrapping;
  const MHS = std('#ffffff', {map: hsTex, roughness: 0.42}); BX.put(MHS, HS.geo); BX.put(MHS, mirrorX(HS.geo));
  // Seitenleitwerk (Profilnormale = x), blau mit hellblauem und weißem Schwung
  const FH = 1.18, FST = [stn(0, FY + 0.33, -3.32, 1.18, 0.11, V3(1, 0, 0), V3(0, -0.085, -1)), stn(0, FY + 0.33 + FH * 0.5, -3.32 - FH * 0.5 * 0.727, 0.79, 0.105, V3(1, 0, 0)),
    stn(0, FY + 0.33 + FH, -3.32 - FH * 0.727, 0.4, 0.1, V3(1, 0, 0))];
  {const e = FST[2]; FST.push(stn(0, e.le.y + 0.008, e.le.z - 0.01, 0.37, 0.012, V3(1, 0, 0)));}
  const FIN = liftGeo(FST, 0);
  const finTex = SHARED.fin || (SHARED.fin = pixTex(1024, 1024, (px, py, o) => {const u = px / 1024, v = 1 - py / 1024, [s, side] = sOfU(u), sig = v * FIN.L[FIN.L.length - 1], st = stAt(FIN.L, FST, sig), c = st.c;
    const h = Math.min(FH + 0.01, sig * FH / FIN.L[2]), zle = -3.32 - h * 0.727, z = zle - s * c, pk = 0.0025;
    o[0] = WCOL.blue[0]; o[1] = WCOL.blue[1]; o[2] = WCOL.blue[2];
    // Schwung: Kurve von vorn unten nach hinten oben
    const q = clamp((-3.2 - z) / 1.45), f = 0.1 + 1.02 * q ** 1.7, sl = Math.cos(Math.atan(1.7 * 1.02 * q ** 0.7 / 1.45));
    const d1 = (h - f) * sl, d2 = (h - (f - 0.16)) * sl;
    blend(o, WCOL.blueL ?? rgb(C.blueL), cov(Math.abs(d1) - 0.05, pk)); blend(o, WCOL.white, cov(Math.abs(d2) - 0.022, pk));
    blend(o, rgb('#2f4a72'), cov(Math.abs((s - 0.69) * c) - 0.0017, 0.0016));   // Ruderlinie
    for (const hh of [0.42, 0.8]) if (s > 0.69) blend(o, rgb('#2f4a72'), cov(Math.abs(h - hh) - 0.0015, 0.0016));}));
  WCOL.blueL = rgb(C.blueL);
  finTex.wrapS = finTex.wrapT = THREE.ClampToEdgeWrapping;
  BX.put(std('#ffffff', {map: finTex, roughness: 0.38}), FIN.geo);
  // ---------- Bauchverkleidung (Flügel-Rumpf-Übergang) und Klappenschienen-Verkleidungen ----------
  const MWHITE = std(C.white, {roughness: 0.32}), MBELLY = std(C.belly, {roughness: 0.38});
  {const prof2 = []; for (let k = 0; k <= 24; k++) {const t = k / 24, r = Math.pow(Math.sin(PI * t), 0.55) * (t < 0.5 ? 1 : 1); prof2.push(new THREE.Vector2(Math.max(1e-4, r), mix(-1.2, 1.15, t)));}
    const g = new THREE.LatheGeometry(prof2, 48); g.rotateX(PI / 2); g.scale(0.385, 0.128, 1); BX.put(MBELLY, g, T(0, FY - 0.3, -0.02));}
  const MFTF = std(C.wing, {roughness: 0.42});
  {const pr = []; for (let k = 0; k <= 20; k++) {const t = k / 20; pr.push(new THREE.Vector2(Math.max(1e-4, Math.pow(Math.sin(PI * Math.pow(t, 1.6)), 0.6) * Math.min(1, 0.25 + 1.6 * t) ), mix(0, 1, t)));}
    const can = new THREE.LatheGeometry(pr, 16); can.rotateX(PI / 2); can.translate(0, 0, -1); can.scale(0.022, 0.05, 1);   // Spitze hinten (z = -1), rundes Vorderende (z = 0)
    for (const x of [0.78, 1.5, 2.08]) {const c = wChord(x), le = wLE(x), z0 = le.z - 0.5 * c, yb = wingY(x, 0.6, -1).y, len = 0.5 * c + 0.24;
      for (const sx of [1, -1]) BX.put(MFTF, can, T(sx * x, yb + 0.006, z0, 0, 0, 0, V3(1, 1, len)));}}

  // ---------- Triebwerke (LEAP-ähnlich): Gondel mit Metall-Lippe, Fan mit 18 Schaufeln, Spinner mit Spirale, Kern, Düse, Konus, Pylon ----------
  const EX = 1.15, EY = 0.33, EZ = 1.12;   // Mitte seitlich, Höhe, Vorderkante des Einlaufs
  const lathe = (pts, n = 48) => {const g = new THREE.LatheGeometry(pts.map(([r, a]) => new THREE.Vector2(r, a)), n); g.rotateX(PI / 2); return g;};   // Achse entlang z
  const MNAC = std(C.white, {roughness: 0.3, side: THREE.DoubleSide}), MLIP = std('#c9cdd3', {roughness: 0.22, metalness: 0.85, side: THREE.DoubleSide});
  const MDUCT = std('#2d3036', {roughness: 0.6, side: THREE.DoubleSide}), MFAN = std('#5a5f67', {roughness: 0.32, metalness: 0.75, side: THREE.DoubleSide});
  const MCORE = std('#a9adb3', {roughness: 0.3, metalness: 0.7, side: THREE.DoubleSide}), MHOT = std('#4a4d53', {roughness: 0.45, metalness: 0.6, side: THREE.DoubleSide});
  const spinTex = (() => {const c = document.createElement('canvas'); c.width = 256; c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#2b2e33'; g.fillRect(0, 0, 256, 256);
    g.strokeStyle = '#f2f2ee'; g.lineWidth = 14; g.beginPath(); for (let k = 0; k <= 64; k++) {const v = k / 64, x = (v * 0.75 * 256) % 256, y = 256 - v * 256; if (k && x < ((k - 1) / 64 * 0.75 * 256) % 256) g.moveTo(x, y); else if (k) g.lineTo(x, y); else g.moveTo(x, y);} g.stroke();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;})();
  const MSPIN = std('#ffffff', {map: spinTex, roughness: 0.3, metalness: 0.5});
  const NAC = [[0.211, -0.015], [0.216, -0.06], [0.219, -0.16], [0.216, -0.32], [0.205, -0.5], [0.192, -0.65], [0.184, -0.70]];   // Außenhaut (r, a), a = 0 an der Lippe, negativ nach hinten
  const LIP = [[0.181, -0.03], [0.186, -0.006], [0.196, 0.003], [0.206, 0.0], [0.211, -0.015]];
  const INL = [[0.170, -0.15], [0.174, -0.09], [0.181, -0.03]];
  const BYP = [[0.165, -0.42], [0.172, -0.6], [0.177, -0.69], [0.184, -0.70]];
  const eng1 = [], fanG = [];
  eng1.push([MNAC, lathe(NAC)], [MLIP, lathe(LIP)], [MDUCT, lathe(INL)], [MDUCT, lathe(BYP)]);
  // Kern: Verkleidung, Düse, Konus
  eng1.push([MCORE, lathe([[0.112, -0.42], [0.125, -0.5], [0.122, -0.62], [0.108, -0.76], [0.094, -0.84]])], [MDUCT, lathe([[0.094, -0.84], [0.089, -0.83], [0.085, -0.78]])],
    [MHOT, lathe([[0.072, -0.78], [0.07, -0.84], [0.055, -0.9], [0.03, -0.95], [0.002, -0.975]], 32)]);
  // Fan-Scheibe dahinter (dunkel), Schaufeln, Spinner
  eng1.push([MDUCT, (() => {const g = new THREE.CircleGeometry(0.172, 40); g.translate(0, 0, -0.175); return g;})()]);
  {const n = lowDetail ? 12 : 18, r0 = 0.05, r1 = 0.169, parts = [];
    for (let k = 0; k < n; k++) {const g = new THREE.PlaneGeometry(0.052, r1 - r0, 3, 6), ps = g.attributes.position;
      for (let i = 0; i < ps.count; i++) {const cx = ps.getX(i), ry = ps.getY(i) + (r0 + r1) / 2, f = (ry - r0) / (r1 - r0), ang = mix(1.05, 0.5, f), cw = cx * mix(0.8, 1.05, f);
        ps.setXYZ(i, cw * Math.cos(ang), ry, -0.15 + cw * Math.sin(ang));}
      g.computeVertexNormals(); g.rotateZ(k / n * TAU); parts.push(g);}
    fanG.push(mergeGeometries(parts));}
  eng1.push([MFAN, fanG[0]]);
  eng1.push([MSPIN, lathe([[0.058, -0.16], [0.055, -0.12], [0.045, -0.085], [0.028, -0.062], [0.01, -0.05], [0.0005, -0.048]], 32)]);
  // Nähte der Gondel (Einlauf/Fan-Haube, Schubumkehr)
  const MSEAM = std('#aeb3ba', {roughness: 0.5});
  for (const [r, a] of [[0.2175, -0.12], [0.2125, -0.36], [0.2135, -0.33]]) eng1.push([MSEAM, (() => {const g = new THREE.TorusGeometry(r + 0.0006, 0.0011, 4, 64); g.translate(0, 0, a); return g;})()]);
  // Pylon: Seitenprofil (z, y) extrudiert, gerundet; oben im Flügel verborgen
  const pylonGeo = x => {const lo = wingY(x, 0.45, -1).y, sh = new THREE.Shape(), zr = EZ;
    const P = [[zr - 0.13, EY + 0.17], [zr - 0.36, EY + 0.213], [zr - 0.66, EY + 0.205], [zr - 0.86, EY + 0.17], [zr - 1.08, EY + 0.17], [zr - 1.26, lo - 0.004], [zr - 1.32, lo + 0.03], [zr - 0.9, lo + 0.035], [zr - 0.7, lo + 0.04], [zr - 0.55, EY + 0.26], [zr - 0.24, EY + 0.245], [zr - 0.1, EY + 0.205]];
    sh.moveTo(P[0][0], P[0][1]); for (let k = 1; k < P.length; k++) sh.lineTo(P[k][0], P[k][1]); sh.closePath();
    const g = new THREE.ExtrudeGeometry(sh, {depth: 0.03, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.01, bevelSegments: 3, curveSegments: 4}); g.translate(0, 0, -0.015);
    g.rotateY(-PI / 2); return g;};   // Extrusionsrichtung → x
  for (const sx of [1, -1]) {const m = T(sx * EX, EY, EZ);
    for (const [mat, g] of eng1) BX.put(mat, g, m);
    const pg = pylonGeo(EX); BX.put(MNAC, sx > 0 ? pg : mirrorX(pg), T(sx * EX, 0, 0));}

  // ---------- Fahrwerk: Bugfahrwerk mit Zwillingsrädern, Hauptfahrwerk unter den Flügeln, Klappen, Streben ----------
  const MSTRUT = std('#d6d8dc', {roughness: 0.35, metalness: 0.3}), MCHROME = std('#dfe3e8', {roughness: 0.12, metalness: 1.0}), MTYRE = std('#1d1e21', {roughness: 0.85});
  const MHUB = std('#b9bdc3', {roughness: 0.3, metalness: 0.7}), MHUBD = std('#55585e', {roughness: 0.45, metalness: 0.5}), MBAY = std('#2a2c31', {roughness: 0.8});
  const tyre = (r, w) => {const p = []; const ri = r * 0.62; for (let k = 0; k <= 12; k++) {const a = -PI / 2 + k / 12 * PI; p.push(new THREE.Vector2(r - 0.25 * w + 0.25 * w * Math.cos(a), 0.5 * w * Math.sin(a)));}
    p.unshift(new THREE.Vector2(ri, -0.45 * w)); p.push(new THREE.Vector2(ri, 0.45 * w)); const g = new THREE.LatheGeometry(p, 40); g.rotateZ(PI / 2); return g;};   // Achse entlang x
  const wheel = (x, y, z, r, w, out) => {BX.put(MTYRE, tyre(r, w), T(x, y, z));
    BX.put(MHUB, cyl(r * 0.63, r * 0.63, w * 0.86, 28), T(x, y, z, 0, 0, PI / 2));
    BX.put(MHUBD, cyl(r * 0.3, r * 0.3, w * 0.9, 18), T(x + out * 0.002, y, z, 0, 0, PI / 2));
    BX.put(MHUB, cyl(r * 0.16, r * 0.2, 0.012, 16), T(x + out * (w * 0.45 + 0.004), y, z, 0, 0, out * PI / 2));};
  const rod = (mat, a, b, r) => {const d = b.clone().sub(a), L = d.length(), g = cyl(r, r, L, 10); g.translate(0, L / 2, 0); const q = new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), d.normalize());
    BX.put(mat, g, new THREE.Matrix4().compose(a, q, V3(1, 1, 1)));};
  // Hauptfahrwerk
  const MGX = 0.76, MGZ = -0.3, MWR = 0.115, MWW = 0.072;
  for (const sx of [1, -1]) {const x = sx * MGX, top = wingY(MGX, 0.62, -1).y + 0.02;
    rod(MSTRUT, V3(x, top, MGZ), V3(x, 0.2, MGZ), 0.019); rod(MCHROME, V3(x, 0.21, MGZ), V3(x, MWR + 0.01, MGZ), 0.0135);
    rod(MSTRUT, V3(x - sx * 0.1, MWR, MGZ), V3(x + sx * 0.1, MWR, MGZ), 0.009);
    for (const o of [-1, 1]) wheel(x + o * 0.082, MWR, MGZ, MWR, MWW, o);
    // Drehmomentstütze vorn, Seitenstrebe zum Rumpf, Federbeinklappe außen
    rod(MSTRUT, V3(x, 0.205, MGZ + 0.012), V3(x, 0.165, MGZ + 0.045), 0.005); rod(MSTRUT, V3(x, 0.165, MGZ + 0.045), V3(x, 0.13, MGZ + 0.012), 0.005);
    rod(MSTRUT, V3(x, 0.34, MGZ - 0.01), V3(sx * 0.33, FY - 0.36, MGZ - 0.01), 0.008);
    BX.put(MWHITE, rbox(0.005, 0.17, 0.085, 0.003), T(x + sx * 0.026, 0.34, MGZ - 0.004, 0, 0, sx * 0.02));}
  // Bugfahrwerk
  const NGZ = ZN - 0.13, NWR = 0.074, NWW = 0.045;
  {const top = FY - R + 0.03, bot = NWR + 0.01, rk = 0.06;
    rod(MSTRUT, V3(0, top, NGZ - rk * 0.2), V3(0, 0.2, NGZ + rk * 0.5), 0.014); rod(MCHROME, V3(0, 0.21, NGZ + rk * 0.55), V3(0, bot, NGZ + rk), 0.0105);
    rod(MSTRUT, V3(-0.07, NWR, NGZ + rk), V3(0.07, NWR, NGZ + rk), 0.007);
    for (const o of [-1, 1]) wheel(o * 0.046, NWR, NGZ + rk, NWR, NWW, o);
    rod(MSTRUT, V3(0, 0.27, NGZ + rk * 0.65), V3(0, top + 0.01, NGZ - 0.22), 0.007);                          // Knickstrebe nach hinten
    rod(MSTRUT, V3(0, 0.18, NGZ + rk * 0.75), V3(0, 0.15, NGZ + rk + 0.03), 0.004); rod(MSTRUT, V3(0, 0.15, NGZ + rk + 0.03), V3(0, 0.115, NGZ + rk + 0.005), 0.004);
    // Rollscheinwerfer am Bein
    BX.put(MHUB, rbox(0.03, 0.016, 0.014, 0.004), T(0, 0.3, NGZ + rk * 0.42 + 0.018)); BX.put(std('#eef3f8', {roughness: 0.05, metalness: 0.3}), rbox(0.026, 0.012, 0.004, 0.002), T(0, 0.3, NGZ + rk * 0.42 + 0.026));
    // offener Schacht und seitliche Klappen
    BX.put(MBAY, rbox(0.092, 0.006, 0.5, 0.003), T(0, FY - R - 0.0005, NGZ - 0.1));
    for (const sx of [1, -1]) {const yb = FY - Math.sqrt(R * R - 0.05 * 0.05) + 0.004; BX.put(MWHITE, rbox(0.004, 0.075, 0.4, 0.002), T(sx * 0.05, yb - 0.0375, NGZ - 0.12, 0, 0, sx * 0.04));}}
  // Schacht des Hauptfahrwerks unter der Bauchverkleidung
  BX.put(MBAY, rbox(0.4, 0.006, 0.26, 0.003), T(0, FY - 0.418, MGZ + 0.02));

  // ---------- Lichter, Antennen, Sonden, Scheibenwischer ----------
  const lamp = (mat, x, y, z, r = 0.011) => BX.put(mat, new THREE.SphereGeometry(r, 14, 10), T(x, y, z, 0, 0, 0, V3(1, 0.8, 1.4)));
  {const tipL = WST[5].le;
    lamp(glowM('#ff2b2b', 2.2), tipL.x + 0.005, tipL.y + 0.01, tipL.z - 0.02); lamp(glowM('#28e05a', 2.2), -tipL.x - 0.005, tipL.y + 0.01, tipL.z - 0.02);
    const W_ = glowM('#ffffff', 2.0); for (const sx of [1, -1]) lamp(W_, sx * (WST[5].le.x + 0.01), WST[5].le.y + 0.012, WST[5].le.z - WST[5].c + 0.03, 0.009);
    lamp(W_, 0, FY + YE + 0.04, ZT - LT + 0.03, 0.008);
    lamp(glowM('#ff2020', 2.4), 0, FY - R - 0.003, 1.35, 0.012);}
  {const MANT = std('#e9e9e6', {roughness: 0.4}), blade = (h, l) => {const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(-l, 0); s.lineTo(-l * 0.75, h); s.lineTo(-l * 0.45, h); s.closePath();
      const g = new THREE.ExtrudeGeometry(s, {depth: 0.004, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 1}); g.translate(0, 0, -0.002); g.rotateY(-PI / 2); return g;};
    // unten am Rumpf (bleiben beim Aufschneiden)
    BX.put(MANT, blade(-0.045, 0.06), T(0, FY - R + 0.004, -1.6)); BX.put(MANT, blade(-0.03, 0.04), T(0, FY - R + 0.004, 2.45)); BX.put(MANT, blade(-0.03, 0.04), T(0.03, FY - R + 0.006, 2.25));
    // oben (gehören zum Dach)
    const RANT = cut ? roofMat('#e9e9e6', {roughness: 0.4}) : MANT;
    BR.put(RANT, blade(0.05, 0.07), T(0, FY + R - 0.004, 1.9)); BR.put(RANT, blade(0.04, 0.06), T(0, FY + R - 0.004, -1.4));
    for (const z of [2.3, 0.6]) BR.put(RANT, new THREE.SphereGeometry(0.018, 16, 8, 0, TAU, 0, PI / 2), T(0, FY + R - 0.003, z, 0, 0, 0, V3(1, 0.35, 1.5)));
    BR.put(cut ? roofMat('#ff2020', {emissive: new THREE.Color('#ff2020'), emissiveIntensity: 2.2, roughness: 0.3}) : glowM('#ff2020', 2.2), new THREE.SphereGeometry(0.012, 14, 8, 0, TAU, 0, PI / 2), T(0, FY + R - 0.002, -0.35, 0, 0, 0, V3(1, 0.9, 1.4)));}
  // Pitotsonden und Anstellwinkelgeber am Bug (beide Seiten), Wischer auf der Frontscheibe
  const noseZ = (x, y) => {let a = ZN, b = ZN + LN; for (let k = 0; k < 40; k++) {const m = (a + b) / 2, p = prof(m), h = y >= p.yc ? p.top - p.yc : p.yc - p.bot, q = (x / Math.max(1e-4, p.w)) ** 2 + ((y - p.yc) / Math.max(1e-4, h)) ** 2; if (q <= 1) a = m; else b = m;} return a;};
  {const MPROBE = std('#c5c9ce', {roughness: 0.25, metalness: 0.9}), MWIPE = std('#1b1c20', {roughness: 0.5});
    for (const sx of [1, -1]) for (const [yy, dz] of [[-0.03, 0], [-0.075, 0.06]]) {const z = ZN + LN - 1.6 * R + dz, ph = phAtY(z, yy), p = fusPt(z, ph);
      rod(MPROBE, V3(sx * (p.x - 0.002), p.y, z), V3(sx * (p.x + 0.018), p.y, z), 0.0025); rod(MPROBE, V3(sx * (p.x + 0.016), p.y, z - 0.002), V3(sx * (p.x + 0.016), p.y, z + 0.03), 0.002);}
    for (const sx of [1, -1]) {const p = fusPt(ZN + LN - 1.75 * R, phAtY(ZN + LN - 1.75 * R, 0.12)); BX.put(MPROBE, rbox(0.003, 0.012, 0.022, 0.001), T(sx * (p.x + 0.004), p.y, p.z + 0.01));}
    // Wischer: liegen an der Unterkante der Frontscheiben (Vorderansicht x, y in Radien)
    if (!cut || true) for (const sx of [1, -1]) for (const [x0, y0, x1, y1] of [[0.09, 0.545, 0.31, 0.505], [0.33, 0.5, 0.52, 0.46]]) {
      const a = V3(sx * x0 * R, 0, 0), b = V3(sx * x1 * R, 0, 0); a.y = FY + y0 * R; b.y = FY + y1 * R; a.z = noseZ(x0 * R, y0 * R) + 0.004; b.z = noseZ(x1 * R, y1 * R) + 0.004;
      rod(cut ? MWIPE : MWIPE, a, b, 0.0022);}}
  // offene vordere Tür links: Türblatt vor der Öffnung, Haltearm
  if (opt.doorLeaf !== false) {const sh = new THREE.Shape(), r0 = R + 0.045, r1 = r0 + 0.012, a0 = Math.asin(-0.172 / R), a1 = Math.asin(0.2 / R);
    sh.absarc(0, 0, r1, a0, a1, false); sh.absarc(0, 0, r0, a1, a0, true);
    const g = new THREE.ExtrudeGeometry(sh, {depth: 2 * DHW - 0.004, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 1, curveSegments: 16});
    BX.put(MWHITE, g, T(-0.012, FY, DOOR1 + DHW + 0.05)); BX.put(MHUB, rbox(0.05, 0.012, 0.012, 0.004), T(R + 0.018, FY + 0.04, DOOR1 + DHW + 0.03));
    BX.put(std('#2a2e35', {roughness: 0.7}), rbox(0.004, 0.36, 2 * DHW - 0.01, 0.002), T(R + 0.05 + 0.0005 - 0.012 + 0.0, FY + 0.014, DOOR1 + DHW + 0.05 + DHW, 0, 0, 0, V3(0.01, 1, 1)));}

  // ---------- Schnitt: Kabine unter der abgenommenen Oberschale ----------
  const ZR = ZT + 0.03;       // hintere Druckwand
  const MSEC = std('#7c838d', {roughness: 0.75}), MLIN = std('#e9eaec', {roughness: 0.75}), MLIN2 = std('#d9dbdf', {roughness: 0.75});
  const secTop = (pts, y = FY) => {const sh = new THREE.Shape(pts.map(([x, z]) => new THREE.Vector2(x, -z))); const g = new THREE.ShapeGeometry(sh); g.rotateX(-PI / 2); g.translate(0, y, 0); return g;};
  const xo = z => xAtY(z, 0, 0), xi = z => xAtY(z, 0, WT), xf = z => xAtY(z, CFLR, WT);
  const zsAll = (a, b, n) => range(a, b, n);
  if (cut && cabin) {
    // Wandschnitt links und rechts (links mit Lücke an der offenen Tür L1)
    const dA = DOOR1 - DHW, dB = DOOR1 + DHW;
    const strip = (a, b, sx) => {const zs = zsAll(a, b, Math.max(4, Math.ceil((b - a) / 0.05))); return secTop([...zs.map(z => [sx * xo(z), z]), ...zs.slice().reverse().map(z => [sx * xi(z), z])]);};
    for (const [a, b] of [[ZT, dA], [dB, ZB]]) BC.put(MSEC, strip(a, b, 1));
    BC.put(MSEC, strip(ZT, ZB, -1));
    // vorn: Druckwand am Radom (Schnitt waagerecht und senkrecht, das Radom bleibt ganz)
    BC.put(MSEC, secTop([[-xi(ZB), ZB - 0.02], [xi(ZB), ZB - 0.02], [xi(ZB), ZB], [-xi(ZB), ZB]]));
    {const p = prof(ZB), n = 40, pts = []; for (let k = 0; k <= n; k++) {const ph = -phAtY(ZB, 0) + 2 * phAtY(ZB, 0) * k / n, q = fusPt(ZB, ph); pts.push(new THREE.Vector2(q.x, q.y - FY));}
      const g = new THREE.ShapeGeometry(new THREE.Shape(pts)); g.rotateY(PI); g.translate(0, FY, ZB - 0.0005); BC.put(MSEC, g); void p;
      const sh = new THREE.Shape(); sh.moveTo(xf(ZB - 0.02), CFLR); sh.lineTo(-xf(ZB - 0.02), CFLR); sh.lineTo(-xi(ZB - 0.02), 0); sh.lineTo(xi(ZB - 0.02), 0); sh.closePath();
      const g2 = new THREE.ShapeGeometry(sh); g2.rotateY(PI); g2.translate(0, FY, ZB - 0.02); BC.put(MLIN2, g2);}
    BC.put(MSEC, secTop([[-xi(ZT), ZT], [xi(ZT), ZT], [xi(ZR), ZR], [-xi(ZR), ZR]]));
    // Druckwand hinten: unten Kabinenseite, oben Abschluss des Heckkonus (beide als Schnittfläche)
    {const sh = new THREE.Shape(); sh.moveTo(-xf(ZR), CFLR); sh.lineTo(xf(ZR), CFLR); sh.lineTo(xi(ZR), 0); sh.lineTo(-xi(ZR), 0); sh.closePath();
      const g = new THREE.ShapeGeometry(sh); g.translate(0, FY, ZR); BC.put(MLIN2, g);
      const s2 = new THREE.Shape(); s2.moveTo(R, 0); s2.absarc(0, 0, R, 0, PI, false); s2.closePath(); const g2 = new THREE.ShapeGeometry(s2, 24); g2.translate(0, FY, ZT + 0.0005); BC.put(MSEC, g2);}
    // Innenverkleidung vom Boden bis zur Schnittebene
    const inner = (a, b, sx) => {const zs = zsAll(a, b, Math.max(3, Math.ceil((b - a) / 0.04)));
      return fuseGeo(zs, z => {const p0 = phAtY(z, 0, WT), p1 = phAtY(z, CFLR, WT); return sx > 0 ? [p0, p1] : [TAU - p1, TAU - p0];}, 10, WT, (z, ph) => [z, ph], true);};
    for (const [a, b] of [[ZR, dA], [dB, ZB]]) BC.put(MLIN, inner(a, b, 1)); BC.put(MLIN, inner(ZR, ZB, -1));
    // Türlaibung der offenen Tür
    for (const z of [dA, dB]) {const sh = new THREE.Shape([V3(xAtY(z, CFLR, WT), CFLR), V3(xAtY(z, CFLR, 0), CFLR), V3(xo(z), 0), V3(xi(z), 0)].map(p => new THREE.Vector2(p.x, p.y)));
      const g = new THREE.ShapeGeometry(sh); if (z === dA) g.rotateY(PI); g.translate(0, FY, z); BC.put(MLIN2, z === dA ? g : g);}
    // Boden mit Teppich und Gang, an der Tür bis zur Schwelle
    {const zs = zsAll(ZR, ZB, 120), w = z => (z > dA && z < dB) ? xAtY(z, CFLR, 0.004) : xf(z);
      const carpet = (() => {const c = document.createElement('canvas'); c.width = 256; c.height = 2048; const g = c.getContext('2d'); g.fillStyle = '#aeb5c1'; g.fillRect(0, 0, 256, 2048);
        for (let i = 0; i < 26000; i++) {g.fillStyle = Math.random() < 0.5 ? 'rgba(255,255,255,0.10)' : 'rgba(30,40,60,0.10)'; g.fillRect(Math.random() * 256, Math.random() * 2048, 1.5, 1.5);}
        g.fillStyle = '#8f98a8'; g.fillRect(128 - 22, 0, 44, 2048); g.fillStyle = '#e8ebef'; g.fillRect(128 - 24, 0, 2, 2048); g.fillRect(128 + 22, 0, 2, 2048);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;})();
      const g = secTop([...zs.map(z => [w(z), z]), ...zs.slice().reverse().map(z => [-w(z), z])], FY + CFLR + 0.0006);
      const ps = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < ps.count; i++) uv.setXY(i, 0.5 + ps.getX(i) / 0.9, (ps.getZ(i) - ZR) / (ZB - ZR));
      cabin.add(Object.assign(new THREE.Mesh(g, std('#ffffff', {map: carpet, roughness: 0.95})), {receiveShadow: true}));}
    // Einbauten bis zur Schnittebene: Körper in Verkleidungsfarbe, Oberseite als Schnittfläche
    const H0 = FY + CFLR, HC = FY;
    // Einbau zwischen x0 und x1; reicht er bis an die Wand, folgt seine Außenseite der Innenverkleidung (sonst stäke die untere Ecke in der Wand)
    const block = (x0, x1, z0, z1, top = HC, mat = MLIN) => {const w = x1 - x0, d = z1 - z0, h = top - H0, zm = (z0 + z1) / 2;
      const wp = yr => Math.min(xAtY(z0, yr, WT), xAtY(z1, yr, WT)) - 0.002, xFl = wp(CFLR), toR = x1 > xFl - 0.03, toL = x0 < -xFl + 0.03, yt = top - 0.001 - FY;
      if (!toR && !toL) BC.put(mat, rbox(w, h - 0.001, d, 0.003), T((x0 + x1) / 2, H0 + (h - 0.001) / 2, zm));
      else {const n = 8, pts = [];
        pts.push(toL ? [-wp(CFLR), CFLR] : [x0, CFLR]);
        if (toR) for (let k = 0; k <= n; k++) {const yr = CFLR + (yt - CFLR) * k / n; pts.push([wp(yr), yr]);} else pts.push([x1, CFLR], [x1, yt]);
        if (toL) for (let k = n; k >= 0; k--) {const yr = CFLR + (yt - CFLR) * k / n; pts.push([-wp(yr), yr]);} else pts.push([x0, yt]);
        const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y))), {depth: d, bevelEnabled: false, curveSegments: 1});
        g.translate(0, FY, z0); BC.put(mat, g);}
      if (top >= HC - 1e-6) {const xr = toR ? wp(0) : x1, xl = toL ? -wp(0) : x0; BC.put(MSEC, secTop([[xl, z0], [xr, z0], [xr, z1], [xl, z1]], HC));}};
    const wallX = (z, y = CFLR + 0.09) => xAtY(z, y, WT) - 0.004;
    // Trennwand vor Reihe 1 mit Gang, Cockpitwand mit Tür
    const ZP = ZN - 0.62 + 0.14;
    for (const sx of [1, -1]) {block(sx > 0 ? 0.06 : -wallX(ZP), sx > 0 ? wallX(ZP) : -0.06, ZP - 0.006, ZP + 0.006);
      block(sx > 0 ? 0.052 : -wallX(ZN + 0.03, 0), sx > 0 ? wallX(ZN + 0.03, 0) : -0.052, ZN + 0.02, ZN + 0.034);}
    // vorn links Toilette (Wände geschnitten, innen WC und Waschtisch), vorn rechts Küche
    const lav = (x0, x1, z0, z1, doorSide) => {const t = 0.008; block(x0, x1, z0, z0 + t); block(x0, x1, z1 - t, z1);
      const xa = Math.min(x0, x1), xb = Math.max(x0, x1), inner = doorSide > 0 ? xa : xb;   // Seite zum Gang mit Tür
      block(inner - (doorSide > 0 ? 0 : t), inner + (doorSide > 0 ? t : 0), z0, z0 + (z1 - z0) * 0.3);
      const cz = (z0 + z1) / 2, cx = (xa + xb) / 2 + (doorSide > 0 ? 0.02 : -0.02);
      BC.put(std('#f6f6f4', {roughness: 0.3}), new THREE.SphereGeometry(0.03, 16, 10), T(cx, H0 + 0.045, cz + 0.02, 0, 0, 0, V3(0.8, 0.85, 1)));
      BC.put(MLIN2, rbox(0.045, 0.09, 0.05, 0.004), T(cx, H0 + 0.045, cz - 0.045));
      BC.put(std('#cfd3d8', {roughness: 0.3, metalness: 0.4}), rbox(0.06, 0.012, 0.05, 0.004), T(cx + (doorSide > 0 ? 0.01 : -0.01), H0 + 0.11, z1 - 0.035));};
    const galley = (x0, x1, z0, z1, back) => {const xa = Math.min(x0, x1), xb = Math.max(x0, x1);
      block(xa, xb, back > 0 ? z1 - 0.012 : z0, back > 0 ? z1 : z0 + 0.012);   // Rückwand geschnitten
      block(xa, xb, z0 + (back > 0 ? 0 : 0.012), z1 - (back > 0 ? 0.012 : 0), H0 + 0.15, std('#cfd2d7', {roughness: 0.35, metalness: 0.3}));   // Arbeitsfläche
      const n = Math.max(1, Math.floor((xb - xa) / 0.065)); for (let k = 0; k < n; k++) BC.put(std('#b6bcc4', {roughness: 0.3, metalness: 0.5}), rbox(0.05, 0.004, (z1 - z0) * 0.6, 0.0015), T(xa + (k + 0.5) * (xb - xa) / n, H0 + 0.152, (z0 + z1) / 2));};
    lav(0.075, wallX(ZN - 0.1), ZN - 0.19, ZN + 0.018, 1);
    galley(-wallX(ZN - 0.1), -0.075, ZN - 0.19, ZN + 0.018, 1);
    // hinten zwei Toiletten, Heckküche quer
    const ZL0 = ZT + 0.55, ZL1 = ZT + 0.78;
    lav(0.06, wallX(ZL0), ZL0, ZL1, 1); lav(-wallX(ZL0), -0.06, ZL0, ZL1, -1);
    galley(-wallX(ZT + 0.2), wallX(ZT + 0.2), ZT + 0.04, ZT + 0.27, -1);
    // Cockpit: zwei Sitze, Mittelkonsole, Instrumentenbrett mit Blendschutz
    {const MCK = std('#3a3d44', {roughness: 0.55}), MCK2 = std('#26282d', {roughness: 0.5}), MSCR = std('#0f1a2a', {roughness: 0.15, emissive: new THREE.Color('#1d3352'), emissiveIntensity: 0.6});
      const zs = ZN + 0.21;
      for (const sx of [1, -1]) {const x = sx * 0.088; BC.put(MCK, rbox(0.075, 0.03, 0.07, 0.01), T(x, H0 + 0.085, zs)); BC.put(MCK, rbox(0.075, 0.12, 0.022, 0.012), T(x, H0 + 0.16, zs - 0.045, -0.12, 0, 0));
        BC.put(MCK2, rbox(0.04, 0.05, 0.04, 0.008), T(x, H0 + 0.04, zs)); BC.put(MCK, rbox(0.012, 0.012, 0.06, 0.004), T(x + sx * 0.042, H0 + 0.115, zs + 0.005));}
      BC.put(MCK2, rbox(0.06, 0.11, 0.17, 0.008), T(0, H0 + 0.055, zs + 0.1)); BC.put(std('#5b6069', {roughness: 0.4}), rbox(0.05, 0.004, 0.15, 0.002), T(0, H0 + 0.112, zs + 0.1));
      const zp = ZN + 0.43, xw = xAtY(zp, -0.02, WT) - 0.01, xw2 = xAtY(ZB - 0.03, -0.02, WT) - 0.01;
      BC.put(MCK2, rbox(2 * xw, 0.15, 0.05, 0.01), T(0, H0 + 0.075, zp)); BC.put(MCK, rbox(2 * xw - 0.02, 0.012, 0.075, 0.006), T(0, H0 + 0.158, zp - 0.005));
      BC.put(MLIN2, rbox(2 * Math.min(xw, xw2), 0.12, ZB - 0.02 - zp - 0.025, 0.006), T(0, H0 + 0.06, (zp + 0.025 + ZB - 0.02) / 2));
      for (const x of [-0.16, -0.08, 0.0, 0.08, 0.16]) if (Math.abs(x) < xw - 0.03) BC.put(MSCR, new THREE.PlaneGeometry(0.055, 0.045), T(x, H0 + 0.115, zp - 0.031, 0, PI, 0));}
  }

  const api = {prof, fusPt, phAtY, xAtY, ZN, ZT, LN, LT, R, FY, CFLR, WT, DOOR1, DOOR4, DHW, BX, BR, BC, RM, roofMat, YE, RE,
    flush() {const a = BX.flush(body); const b = BR.flush(roof, !cut, true); const c = cabin ? BC.flush(cabin) : []; return [...a, ...b, ...c];}};
  return api;
}

// =====================================================================================================================
// Station E: Flugzeug am Vorfeld (Bug zum Terminal), aufschneidbare Kabine, Treppe, Fahrzeuge, Menschen
// =====================================================================================================================
export function buildStationE(o) {
  const {scene, makeHuman, bake, BMAT, POLICE, PEX, PL, PR, FY, NOSEZ, PEZ} = o;
  const PLANE = grp(scene, PEX, -0.18, PEZ), ROOF = grp(PLANE), CABIN = grp(PLANE);
  const A = makeAirliner({PL, PR, FY, cut: true, body: PLANE, roof: ROOF, cabin: CABIN, debugGrid: o.debugGrid});
  const {BX, BC, DOOR1} = A;
  const CFL = FY - 0.17, SEATX = [-0.275, -0.185, -0.095, 0.095, 0.185, 0.275], ROW0 = PL / 2 - 0.62, RP = 0.152;

  // ---------- Sitze: Dreierbank als Geometrie je Material, 60-mal instanziert ----------
  {const parts = {fab: [], cov: [], shell: [], arm: [], leg: []}, P = (k, g, m) => {const gg = (g.index ? g.toNonIndexed() : g); gg.applyMatrix4(m); for (const a of Object.keys(gg.attributes)) if (!['position', 'normal'].includes(a)) gg.deleteAttribute(a); parts[k].push(gg);};
    for (const cx of [-0.09, 0, 0.09]) {
      P('fab', rbox(0.082, 0.024, 0.084, 0.009), T(cx, 0.083, 0.004)); P('fab', rbox(0.08, 0.126, 0.024, 0.01), T(cx, 0.153, -0.048, -0.16));
      P('cov', rbox(0.07, 0.036, 0.005, 0.002), T(cx, 0.196, -0.0405, -0.16)); P('cov', rbox(0.07, 0.005, 0.027, 0.002), T(cx, 0.2175, -0.055, -0.16));
      P('shell', rbox(0.084, 0.13, 0.008, 0.004), T(cx, 0.15, -0.066, -0.16)); P('shell', rbox(0.06, 0.04, 0.003, 0.0012), T(cx, 0.15, -0.0705, -0.16));}
    for (const ax of [-0.135, -0.045, 0.045, 0.135]) {P('arm', rbox(0.011, 0.012, 0.074, 0.004), T(ax, 0.124, -0.002)); P('arm', rbox(0.007, 0.03, 0.014, 0.003), T(ax, 0.103, -0.03));}
    for (const lx of [-0.07, 0.07]) {P('leg', rbox(0.008, 0.07, 0.008, 0.002), T(lx, 0.035, 0.03)); P('leg', rbox(0.008, 0.07, 0.008, 0.002), T(lx, 0.035, -0.035)); P('leg', rbox(0.008, 0.006, 0.08, 0.002), T(lx, 0.004, 0));}
    P('leg', cyl(0.004, 0.004, 0.26, 8), T(0, 0.068, 0.0, 0, 0, PI / 2));
    const mats = {fab: std('#8792a8', {roughness: 0.85}), cov: std('#f3f4f6', {roughness: 0.8}), shell: std('#c9ccd2', {roughness: 0.45}), arm: std('#4a4e56', {roughness: 0.5}), leg: std('#9ea3aa', {roughness: 0.35, metalness: 0.6})};
    const M4 = new THREE.Matrix4();
    for (const k of Object.keys(parts)) {const im = new THREE.InstancedMesh(mergeGeometries(parts[k]), mats[k], 60); let n = 0;
      for (let r = 0; r < 30; r++) for (const sx of [-1, 1]) {M4.makeTranslation(sx * 0.185, CFL, ROW0 - r * RP); im.setMatrixAt(n++, M4);}
      im.castShadow = true; im.receiveShadow = true; CABIN.add(im);}}
  // ---------- 33 Abgeschobene, je zwischen zwei Polizisten, dazu 9 weitere Polizisten ----------
  const SEATED = (() => {const dep = [], pol = []; let row = 0, side = 0;
    for (let i = 0; i < 33; i++) {const base = side ? 3 : 0; pol.push([row, base]); dep.push([row, base + 1]); pol.push([row, base + 2]); side ^= 1; if (!side) row++;}
    const rest = []; for (let r = row; rest.length < 9; r++) for (let s = (r === row ? 3 * side : 0); s < 6 && rest.length < 9; s++) rest.push([r, s]);
    return {dep, pol: pol.concat(rest)};})();
  const VAR = (arr, specs) => {const groups = specs.map(o => ({o, list: []})); arr.forEach((p, i) => groups[i % specs.length].list.push(p)); return groups;};
  const DEPV = VAR(SEATED.dep, [{seed: 801, top: '#d2c3a6', pants: '#5a5f66'}, {seed: 802, top: '#8a6a4a', pants: '#2a2f3a'}, {seed: 803, top: '#9aa58a', pants: '#3b3631'}, {seed: 804, top: '#b46a4a', pants: '#24364f', hairStyle: 'long'}, {seed: 805, top: '#e5e0d6', pants: '#4a4038'}, {seed: 806, top: '#6d8fa8', pants: '#2a2f3a', hairStyle: 'bun'}]);
  const POLV = VAR(SEATED.pol, [{seed: 821, ...POLICE}, {seed: 822, ...POLICE, hairStyle: 'bun'}, {seed: 823, ...POLICE, hair: '#a8a29a'}]);
  {const M4 = new THREE.Matrix4();
    for (const g of [...DEPV, ...POLV]) {const geo = bake(makeHuman({...g.o, lod: 0.55, pose: 'sit'})), m = new THREE.InstancedMesh(geo, BMAT, g.list.length);
      g.list.forEach(([r, s], i) => {M4.makeTranslation(SEATX[s], CFL, ROW0 - r * RP - 0.012); m.setMatrixAt(i, M4);}); m.castShadow = true; m.receiveShadow = true; CABIN.add(m);}}
  const DEP_C = (() => {let x = 0, z = 0; SEATED.dep.forEach(([r, s]) => {x += SEATX[s]; z += ROW0 - r * RP;}); return V3(PEX + x / 33, -0.18 + CFL + 0.2, PEZ + z / 33);})();

  // ---------- Fluggasttreppe (Treppenwagen): Fahrerhaus unter der Plattform, Treppe mit Handläufen ----------
  {const Z = DOOR1, top = CFL, MBODY = std('#f1f0ec', {roughness: 0.4}), MCH = std('#2f3237', {roughness: 0.6}), MST = std('#d3d6da', {roughness: 0.35, metalness: 0.55}),
      MTR = std('#5a5e65', {roughness: 0.8}), MGL = std('#1d2630', {roughness: 0.1, metalness: 0.2}), MRUB = std('#1b1c1f', {roughness: 0.9}), MTY = std('#1d1e21', {roughness: 0.85}), MHB = std('#b9bdc3', {roughness: 0.3, metalness: 0.7});
    const put = (m, g, x, y, z, rx = 0, ry = 0, rz = 0) => BX.put(m, g, T(x, y, Z + z, rx, ry, rz));
    const bar = (m, a, b, r) => {const d = b.clone().sub(a), L = d.length(), g = cyl(r, r, L, 8); g.translate(0, L / 2, 0); BX.put(m, g, new THREE.Matrix4().compose(a.clone().add(V3(0, 0, Z)), new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), d.normalize()), V3(1, 1, 1)));};
    // Fahrgestell, Räder, Aufbau, Fahrerhaus (Front zum Flugzeug, unter der Plattform)
    const tx = (w, h, f) => {const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
    const cabSide = tx(256, 256, (g, w, h) => {g.fillStyle = '#f1f0ec'; g.fillRect(0, 0, w, h); g.fillStyle = '#1d2630'; g.beginPath(); g.moveTo(18, 22); g.lineTo(150, 22); g.lineTo(150, 120); g.lineTo(18, 120); g.closePath(); g.fill();
      g.beginPath(); g.roundRect(168, 22, 70, 98, 8); g.fill(); g.strokeStyle = 'rgba(40,44,52,0.55)'; g.lineWidth = 3; g.strokeRect(10, 14, 150, 218); g.fillStyle = '#2a2d33'; g.fillRect(122, 140, 26, 7);
      g.fillStyle = '#9aa0a8'; g.fillRect(0, 214, w, 42); g.fillStyle = '#f0a020'; g.fillRect(4, 222, 22, 12); g.fillRect(w - 26, 222, 22, 12);});
    const cabFront = tx(256, 256, (g, w, h) => {g.fillStyle = '#f1f0ec'; g.fillRect(0, 0, w, h); g.fillStyle = '#1d2630'; g.beginPath(); g.roundRect(14, 16, 228, 112, 10); g.fill();
      g.fillStyle = '#2a2d33'; g.fillRect(70, 160, 116, 40); g.fillStyle = '#eef3f8'; g.fillRect(18, 164, 40, 24); g.fillRect(w - 58, 164, 40, 24); g.fillStyle = '#9aa0a8'; g.fillRect(0, 214, w, 42);});
    const MCS = std('#ffffff', {map: cabSide, roughness: 0.38}), MCF = std('#ffffff', {map: cabFront, roughness: 0.38});
    const cab = new THREE.Mesh(rbox(0.3, 0.29, 0.34, 0.035, 3), [MBODY, MCF, MBODY, MCH, MCS, MCS]); cab.position.set(0.64, 0.275, Z); cab.castShadow = cab.receiveShadow = true; PLANE.add(cab);
    put(MCH, rbox(1.26, 0.035, 0.26, 0.008), 1.1, 0.112, 0);
    put(MBODY, rbox(0.95, 0.05, 0.3, 0.012), 1.26, 0.155, 0); put(std('#9aa0a8', {roughness: 0.5}), rbox(0.95, 0.012, 0.302, 0.004), 1.26, 0.137, 0);
    put(MRUB, rbox(0.02, 0.03, 0.3, 0.006), 0.48, 0.13, 0);
    for (const x of [0.66, 1.55]) for (const z of [-0.155, 0.155]) {put(MTY, cyl(0.062, 0.062, 0.05, 24), x, 0.062, z, PI / 2); put(MHB, cyl(0.036, 0.036, 0.052, 16), x, 0.062, z, PI / 2);}
    put(glowM('#ffb020', 1.2), new THREE.SphereGeometry(0.014, 12, 8, 0, TAU, 0, PI / 2), 0.7, 0.42, 0.12);
    // Plattform an der Tür, Gummipuffer, Stütze
    const px0 = 0.405, px1 = 0.68, pw = 0.11;
    put(MST, rbox(px1 - px0, 0.022, 2 * pw, 0.004), (px0 + px1) / 2, top - 0.011, 0); put(MTR, rbox(px1 - px0 - 0.01, 0.003, 2 * pw - 0.01, 0.001), (px0 + px1) / 2, top + 0.001, 0);
    put(MRUB, rbox(0.012, 0.03, 2 * pw, 0.005), px0 + 0.002, top - 0.012, 0);
    for (const z of [-0.08, 0.08]) {bar(MST, V3(0.84, 0.18, z), V3(0.7, top - 0.022, z), 0.011); bar(MCH, V3(0.84, 0.18, z), V3(0.84, 0.36, z), 0.016);}
    bar(MST, V3(0.84, 0.36, -0.08), V3(0.84, 0.36, 0.08), 0.008);
    // Treppe: 12 Stufen, Wangen, unterste Stufe am Heck
    const n = 12, xb = 1.64, yb = 0.205, run = (xb - px1) / n, rise = (top - yb) / n;
    for (let k = 1; k <= n; k++) {const x = px1 + (k - 0.5) * run, y = top - k * rise; put(MTR, rbox(run + 0.004, 0.008, 2 * pw - 0.014, 0.002), x, y, 0); put(MST, rbox(0.004, rise, 2 * pw - 0.014, 0.001), px1 + (k - 1) * run + 0.002, y + rise / 2, 0);}
    put(MTR, rbox(0.07, 0.008, 2 * pw - 0.014, 0.002), xb + 0.075, 0.11, 0); for (const z of [-pw + 0.004, pw - 0.004]) bar(MST, V3(xb + 0.05, 0.11, z), V3(xb + 0.05, 0.2, z), 0.005);
    const ang = Math.atan2(top - yb, xb - px1), Ls = Math.hypot(xb - px1, top - yb);
    for (const z of [-pw, pw]) {put(MBODY, rbox(Ls + 0.04, 0.06, 0.012, 0.004), (px1 + xb) / 2, (top + yb) / 2 - 0.022, z, 0, 0, -ang);
      // Handlauf: Pfosten und zwei Holme entlang der Treppe, um die Plattform herum
      const H = 0.17, posts = [];
      for (let k = 0; k <= 4; k++) {const f = k / 4, x = px1 + (xb - px1) * f, y = top - (top - yb) * f + 0.012; posts.push(V3(x, y, z)); bar(MST, V3(x, y - 0.01, z), V3(x, y + H, z), 0.0045);}
      bar(MST, posts[0].clone().add(V3(0, H, 0)), posts[4].clone().add(V3(0, H, 0)), 0.005); bar(MST, posts[0].clone().add(V3(0, H * 0.5, 0)), posts[4].clone().add(V3(0, H * 0.5, 0)), 0.0035);
      bar(MST, V3(px0 + 0.03, top, z), V3(px0 + 0.03, top + H, z), 0.0045); bar(MST, V3(px0 + 0.03, top + H, z), V3(px1, top + H + 0.012, z), 0.005); bar(MST, V3(px0 + 0.03, top + H * 0.5, z), V3(px1, top + H * 0.5 + 0.012, z), 0.0035);}}

  // ---------- Bundespolizei-Fahrzeuge (Kleinbusse, silber-blau, Blaulichtbalken) ----------
  const VAN = (() => {const L = 0.98, Wd = 0.385, ctxTex = (w, h, f) => {const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
    const SIL = '#d9dce0', BLU = '#1f4a8f', GLS = '#1b2430';
    const side = front => ctxTex(1024, 380, (g, w, h) => {g.fillStyle = SIL; g.fillRect(0, 0, w, h);
      const X = x => front > 0 ? x : w - x;   // Front rechts (Seite +z) oder links (Seite -z)
      // Fenster
      g.fillStyle = GLS; const win = (a, b, y0, y1) => {const x0 = Math.min(X(a), X(b)), x1 = Math.max(X(a), X(b)); g.beginPath(); g.roundRect(x0, y0, x1 - x0, y1 - y0, 14); g.fill();};
      {const x0 = X(842), x1 = X(978), xa = X(948); g.beginPath(); g.moveTo(x0, 30); g.lineTo(xa, 30); g.lineTo(x1, 140); g.lineTo(x0, 140); g.closePath(); g.fill();}
      win(560, 820, 30, 140); win(40, 538, 30, 140);
      // blaues Band unten, weiße Linie, Schriftzug
      g.fillStyle = BLU; g.fillRect(0, 228, w, 110); g.fillStyle = '#f4f6f8'; g.fillRect(0, 222, w, 5);
      g.fillStyle = BLU; g.font = '700 58px "Inter Tight", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('BUNDESPOLIZEI', w / 2 - front * 30, 188);
      g.fillStyle = '#ffffff'; g.font = '700 50px "Inter Tight", sans-serif'; g.fillText('POLIZEI', X(250), 284);
      // Türfugen, Griffe, Radläufe
      g.strokeStyle = 'rgba(40,45,55,0.55)'; g.lineWidth = 3; for (const x of [832, 550]) {g.beginPath(); g.moveTo(X(x), 18); g.lineTo(X(x), h - 40); g.stroke();} g.beginPath(); g.moveTo(X(550), 150); g.lineTo(X(30), 150); g.stroke();
      g.fillStyle = '#2a2d33'; for (const x of [790, 540]) g.fillRect(X(x) - 18, 205, 36, 8);
      g.fillStyle = '#15161a'; for (const x of [170, 830]) {g.beginPath(); g.arc(X(x), h + 10, 92, PI, TAU); g.fill();}});
    const MS = [std('#ffffff', {map: ctxTex(256, 256, (g, w, h) => {g.fillStyle = SIL; g.fillRect(0, 0, w, h); g.fillStyle = GLS; g.beginPath(); g.roundRect(18, 8, 220, 120, 12); g.fill(); g.fillStyle = BLU; g.fillRect(0, 170, w, 70);})}), // vorn (Windschutzscheibe)
      std('#ffffff', {map: ctxTex(256, 256, (g, w, h) => {g.fillStyle = SIL; g.fillRect(0, 0, w, h); g.fillStyle = GLS; g.beginPath(); g.roundRect(30, 16, 196, 100, 10); g.fill(); g.fillStyle = BLU; g.fillRect(0, 160, w, 70); g.fillStyle = '#7a1c22'; g.fillRect(8, 120, 20, 46); g.fillRect(w - 28, 120, 20, 46);})}),   // hinten
      std(SIL, {roughness: 0.35, metalness: 0.4}), std('#2a2c30'), std('#ffffff', {map: side(1), roughness: 0.35}), std('#ffffff', {map: side(-1), roughness: 0.35})];
    const hoodF = std('#ffffff', {map: ctxTex(512, 128, (g, w, h) => {g.fillStyle = SIL; g.fillRect(0, 0, w, h); g.fillStyle = '#25282e'; g.fillRect(150, 30, 212, 50); g.fillStyle = '#eef2f6'; g.fillRect(40, 30, 90, 36); g.fillRect(w - 130, 30, 90, 36);
      g.fillStyle = BLU; g.fillRect(0, 96, w, 32);})});
    const hoodT = std('#ffffff', {map: ctxTex(512, 256, (g, w, h) => {g.fillStyle = SIL; g.fillRect(0, 0, w, h); g.save(); g.translate(w / 2, h / 2); g.rotate(-PI / 2); g.fillStyle = BLU; g.font = '700 64px "Inter Tight", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.restore();})});
    return {L, Wd, MS, hoodF, hoodT, SIL, BLU};})();
  const van = (x, z, ry) => {const g = grp(PLANE, x, 0, z); g.rotation.y = ry; const L = VAN.L, Wd = VAN.Wd;
    const body = new THREE.Mesh(rbox(L - 0.13, 0.33, Wd, 0.045, 3), VAN.MS); body.position.set(-0.065, 0.065 + 0.165, 0); g.add(body);
    const hood = new THREE.Mesh(rbox(0.16, 0.15, Wd - 0.01, 0.04, 3), [VAN.hoodF, VAN.MS[1], std(VAN.SIL, {roughness: 0.35, metalness: 0.4}), VAN.MS[3], VAN.MS[2], VAN.MS[2]]); hood.position.set(L / 2 - 0.1, 0.065 + 0.075, 0); g.add(hood);
    const MTY = std('#1d1e21', {roughness: 0.85}), MHB = std('#b9bdc3', {roughness: 0.3, metalness: 0.7});
    for (const wx of [-0.31, 0.32]) for (const wz of [-0.16, 0.16]) {const t = new THREE.Mesh(cyl(0.066, 0.066, 0.055, 24), MTY); t.rotation.x = PI / 2; t.position.set(wx, 0.066, wz); g.add(t);
      const h = new THREE.Mesh(cyl(0.04, 0.04, 0.057, 16), MHB); h.rotation.x = PI / 2; h.position.set(wx, 0.066, wz); g.add(h);}
    // Blaulichtbalken, Spiegel
    const lb = new THREE.Mesh(rbox(0.07, 0.016, 0.3, 0.006), std('#2b2d33')); lb.position.set(0.22, 0.4, 0); g.add(lb);
    for (const zz of [-0.09, 0.09]) {const l = new THREE.Mesh(rbox(0.06, 0.022, 0.1, 0.008), glowM('#2f6bff', 1.1)); l.material.transparent = false; l.position.set(0.22, 0.418, zz); g.add(l);}
    const lc = new THREE.Mesh(rbox(0.05, 0.02, 0.06, 0.006), std('#eef2f6', {roughness: 0.2})); lc.position.set(0.22, 0.417, 0); g.add(lc);
    for (const zz of [-1, 1]) {const m = new THREE.Mesh(rbox(0.02, 0.04, 0.035, 0.006), std('#2a2d33')); m.position.set(0.3, 0.3, zz * (Wd / 2 + 0.02)); g.add(m);}
    g.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = true;}}); return g;};
  van(2.36, DOOR1 - 0.05, -PI / 2); van(2.36, DOOR1 - 1.2, -PI / 2);

  // ---------- Polizisten an der Treppe, Bremsklötze, Leitkegel ----------
  const standing = (x, z, ry, seed, extra = {}) => {const m = new THREE.Mesh(bake(makeHuman({seed, ...POLICE, pose: 'stand', ...extra})), BMAT); m.position.set(x, 0, z); m.rotation.y = ry; m.castShadow = true; m.receiveShadow = true; PLANE.add(m); return m;};
  standing(1.88, DOOR1 - 0.17, -PI / 2 + 0.25, 531); standing(1.93, DOOR1 + 0.2, -PI / 2 - 0.3, 532); standing(2.0, DOOR1 - 0.62, -PI / 2 + 0.6, 533, {hairStyle: 'bun'});
  {const m = standing(0.56, DOOR1 + 0.04, PI / 2 + 0.2, 534); m.position.y = CFL;}
  {const MCHK = std('#e0b437', {roughness: 0.6}), MCON = std('#ef7d2d', {roughness: 0.55}), MREF = std('#f4f4f2', {roughness: 0.4});
    const chock = (x, z) => BX.put(MCHK, rbox(0.03, 0.028, 0.032, 0.006), T(x, 0.014, z));
    const ng = A.ZN - 0.13 + 0.06; for (const sx of [-1, 1]) {chock(sx * 0.046, ng + 0.1); chock(sx * 0.046, ng - 0.1);}
    for (const sx of [-1, 1]) for (const o of [-1, 1]) {chock(sx * (0.76 + o * 0.082), -0.3 + 0.14); chock(sx * (0.76 + o * 0.082), -0.3 - 0.14);}
    const cone = (x, z) => {BX.put(MCON, cyl(0.006, 0.032, 0.12, 20), T(x, 0.068, z)); BX.put(MREF, cyl(0.016, 0.022, 0.03, 20), T(x, 0.075, z)); BX.put(MCON, rbox(0.075, 0.008, 0.075, 0.003), T(x, 0.004, z));};
    for (const sx of [-1, 1]) {cone(sx * 1.15, 1.42); cone(sx * 3.78, -1.05);} cone(0, -5.0);}

  A.flush();
  ROOF.traverse(m => {if (m.isMesh) m.castShadow = false;});
  const ROOFMATS = A.RM, ROOFM = ROOFMATS[0], ROOFDARK = ROOFMATS[1] || ROOFMATS[0];
  return {PLANE, ROOF, CABIN, ROOFM, ROOFDARK, ROOFMATS, CFL, SEATX, ROW0, RP, SEATED, DEP_C, A};
}
