// Reichstagsgebäude als detailliertes Architekturmodell in Variante 2 (Higgsfield-Vorlage ref/higgsfield_2.png, gewählt am 11.12.2026):
// Fassade in Sand (statt Terrakotta, damit Rot nur für den roten Faden bleibt), dunkelblauer Sockel mit Platz aus hellem Stein,
// türkisfarbene Glaskuppel mit Rippen, Spiegelkegel und zwei Rampen, aufgeschnittener Plenarsaal mit Fraktionsblöcken, Adler, Präsidium,
// Regierungs- und Bundesratsbank, Tribünen auf zwei Ebenen, viele kleine Figuren. Eine rote Nadel markiert den Platz mit dem Ordnungsgeld.
// buildReichstag(scene) liefert Bezugspunkte (Nadel, Saal, Kuppel) für Kamera und Animation.
import {THREE, canvasTex, T, V3, PI, R, RED, rbox} from './common.js';

export const PARTIES = [['AfD', 152, 0x3d8fe0], ['CDU/CSU', 208, 0x34373f], ['SPD', 120, 0xee6f5a], ['Grüne', 85, 0x4cb648], ['Linke', 64, 0xcf3a9b]];
const mat = (c, r = 0.75, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const add = (p, g, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};

// ---------- Texturen ----------
const SAND = '#dcbb8e', SAND_D = '#c49e6e', SAND_L = '#eed9b4', GLASS = '#24414e';
function facadeDraw(bays, o = {}) {return (g, w, h) => {const bw = w / bays, gl = o.glow ?? 0.12;
  g.fillStyle = SAND; g.fillRect(0, 0, w, h);
  // Sockel mit Rustika
  const pb = h * 0.24; g.fillStyle = SAND_D; g.fillRect(0, h - pb, w, pb);
  g.strokeStyle = 'rgba(120,90,55,0.35)'; g.lineWidth = Math.max(1, h * 0.004);
  for (let k = 1; k < 4; k++) {const y = h - pb + pb * k / 4; g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();}
  // Gesimsbänder
  for (const f of [0.24, 0.62]) {g.fillStyle = SAND_L; g.fillRect(0, h * (1 - f) - h * 0.025, w, h * 0.022); g.fillStyle = 'rgba(110,80,50,0.35)'; g.fillRect(0, h * (1 - f) - h * 0.003, w, h * 0.006);}
  g.fillStyle = '#c9a77d'; g.fillRect(0, 0, w, h * 0.06); for (let x = 0; x < w; x += h * 0.03) {g.fillStyle = SAND_L; g.fillRect(x, h * 0.06, h * 0.015, h * 0.018);}
  for (let i = 0; i < bays; i++) {const cx = (i + 0.5) * bw;
    // Pilaster zwischen den Fenstern
    g.fillStyle = SAND_L; g.fillRect(i * bw - bw * 0.06, h * 0.08, bw * 0.12, h * 0.68); g.fillStyle = 'rgba(120,90,55,0.25)'; g.fillRect(i * bw + bw * 0.06, h * 0.08, bw * 0.015, h * 0.68);
    const win = (x0, y0, ww, hh, arch) => {const warm = R() < gl; g.fillStyle = SAND_L; g.beginPath();
      if (arch) {g.moveTo(x0 - ww * 0.12, y0 + hh); g.lineTo(x0 - ww * 0.12, y0 + ww * 0.62); g.arc(x0 + ww / 2, y0 + ww * 0.62, ww * 0.62, PI, 0); g.lineTo(x0 + ww * 1.12, y0 + hh);} else g.rect(x0 - ww * 0.12, y0 - ww * 0.12, ww * 1.24, hh + ww * 0.24);
      g.fill(); g.fillStyle = warm ? '#f4d394' : GLASS; g.beginPath(); if (arch) {g.moveTo(x0, y0 + hh); g.lineTo(x0, y0 + ww / 2); g.arc(x0 + ww / 2, y0 + ww / 2, ww / 2, PI, 0); g.lineTo(x0 + ww, y0 + hh);} else g.rect(x0, y0, ww, hh); g.fill();
      if (!warm) {g.fillStyle = 'rgba(150,210,220,0.22)'; g.fillRect(x0 + ww * 0.08, y0 + hh * 0.1, ww * 0.18, hh * 0.8);}
      g.strokeStyle = 'rgba(240,228,205,0.85)'; g.lineWidth = Math.max(1, ww * 0.06); g.beginPath(); g.moveTo(x0 + ww / 2, y0 + (arch ? ww * 0.2 : 0)); g.lineTo(x0 + ww / 2, y0 + hh); g.moveTo(x0, y0 + hh * 0.55); g.lineTo(x0 + ww, y0 + hh * 0.55); g.stroke();};
    if (!o.noGround) win(cx - bw * 0.15, h * 0.8, bw * 0.3, h * 0.12, false);
    win(cx - bw * 0.21, h * 0.42, bw * 0.42, h * 0.3, true);
    win(cx - bw * 0.17, h * 0.13, bw * 0.34, h * 0.16, false);
    if (i % 2 === 0) {g.fillStyle = SAND_L; g.beginPath(); g.moveTo(cx - bw * 0.27, h * 0.115); g.lineTo(cx, h * 0.085); g.lineTo(cx + bw * 0.27, h * 0.115); g.fill();}}};}
const texCache = new Map();
function facade(len, hgt, o = {}) {const bays = Math.max(1, Math.round(len / (o.bay ?? 0.24))), k = `${bays}|${hgt}|${o.noGround}|${o.glow}`;
  if (!texCache.has(k)) texCache.set(k, mat(0xffffff, 0.8, {map: canvasTex(Math.min(4096, Math.round(bays * 220)), Math.round(hgt / len * Math.min(4096, bays * 220)), facadeDraw(bays, o))}));
  return texCache.get(k);}
const interiorDraw = (g, w, h) => {g.fillStyle = '#efe6d6'; g.fillRect(0, 0, w, h); const n = Math.round(w / 90);
  for (let i = 0; i < n; i++) {g.fillStyle = 'rgba(70,110,125,0.55)'; g.fillRect(i * w / n + 12, h * 0.1, w / n - 24, h * 0.8); g.fillStyle = 'rgba(255,233,190,0.35)'; g.fillRect(i * w / n + 12, h * 0.1, w / n - 24, h * 0.15);}};
function eagleDraw(g, w, h) {g.fillStyle = '#aeb6c2'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(0,0,0,0.05)'; for (let i = 0; i < 8; i++) g.fillRect(i * w / 8, 0, 2, h);
  const cx = w / 2, s = h / 100, ink = '#ffffff'; g.fillStyle = ink; g.strokeStyle = 'rgba(120,130,145,0.9)'; g.lineWidth = s * 0.5;
  const shape = f => {g.beginPath(); f(); g.fill(); g.stroke();};
  for (const d of [-1, 1]) {// Flügel: Bug, dann fünf Schwungfedern
    shape(() => {g.moveTo(cx + d * 8 * s, 32 * s); g.quadraticCurveTo(cx + d * 22 * s, 14 * s, cx + d * 40 * s, 16 * s); g.lineTo(cx + d * 41 * s, 24 * s); g.quadraticCurveTo(cx + d * 24 * s, 26 * s, cx + d * 12 * s, 46 * s); g.closePath();});
    for (let k = 0; k < 5; k++) {const x0 = cx + d * (14 + k * 5.4) * s, y0 = (26 + k * 1.2) * s, len = (34 - k * 4.5) * s;
      shape(() => {g.moveTo(x0 - d * 2.2 * s, y0); g.lineTo(x0 + d * 2.6 * s, y0 - s); g.lineTo(x0 + d * (2.2 + k * 0.4) * s, y0 + len - 2 * s); g.quadraticCurveTo(x0, y0 + len + 2 * s, x0 - d * 1.6 * s, y0 + len - 4 * s); g.closePath();});}}
  shape(() => g.ellipse(cx, 48 * s, 11 * s, 19 * s, 0, 0, PI * 2));
  for (let k = -2; k <= 2; k++) shape(() => {g.moveTo(cx + k * 3.2 * s - 2.4 * s, 64 * s); g.lineTo(cx + k * 5.2 * s - 2.6 * s, 84 * s); g.lineTo(cx + k * 5.2 * s + 2.6 * s, 84 * s); g.lineTo(cx + k * 3.2 * s + 2.4 * s, 64 * s); g.closePath();});
  shape(() => g.ellipse(cx, 24 * s, 6.5 * s, 7.5 * s, 0, 0, PI * 2));
  shape(() => {g.moveTo(cx - 5 * s, 22 * s); g.lineTo(cx - 12 * s, 26 * s); g.lineTo(cx - 6 * s, 28 * s); g.closePath();});
  for (const d of [-1, 1]) shape(() => {g.moveTo(cx + d * 4 * s, 64 * s); g.lineTo(cx + d * 9 * s, 74 * s); g.lineTo(cx + d * 13 * s, 76 * s); g.lineTo(cx + d * 6 * s, 66 * s); g.closePath();});}
const stoneDraw = (g, w, h) => {g.fillStyle = '#ddcfbd'; g.fillRect(0, 0, w, h); const n = 16;
  for (let i = 0; i < n; i++) for (let k = 0; k < n; k++) {g.fillStyle = `rgba(${200 + R() * 30},${185 + R() * 25},${170 + R() * 25},0.35)`; g.fillRect(i * w / n + 1, k * h / n + 1, w / n - 2, h / n - 2);}
  g.strokeStyle = 'rgba(150,130,115,0.35)'; g.lineWidth = 2; for (let i = 0; i <= n; i++) {g.beginPath(); g.moveTo(i * w / n, 0); g.lineTo(i * w / n, h); g.moveTo(0, i * h / n); g.lineTo(w, i * h / n); g.stroke();}};

// ---------- Bögen um das Rednerpult ----------
function arcBand(cz, ez, r0, r1, a0, a1, y, seg = 64) {const pos = [], idx = [];
  for (let i = 0; i <= seg; i++) {const a = a0 + (a1 - a0) * i / seg; for (const r of [r0, r1]) pos.push(Math.sin(a) * r, y, cz + Math.cos(a) * r * ez);}
  for (let i = 0; i < seg; i++) {const k = i * 2; idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  if (g.attributes.normal.getY(0) < 0) {g.setIndex(idx.map((v, i) => i % 3 === 1 ? idx[i + 1] : i % 3 === 2 ? idx[i - 1] : v)); g.computeVertexNormals();} return g;}
function arcWall(cz, ez, r, a0, a1, y0, y1, seg = 64) {const pos = [], idx = [];
  for (let i = 0; i <= seg; i++) {const a = a0 + (a1 - a0) * i / seg; for (const y of [y0, y1]) pos.push(Math.sin(a) * r, y, cz + Math.cos(a) * r * ez);}
  for (let i = 0; i < seg; i++) {const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;}

export function buildReichstag(scene) {
  const root = new THREE.Group(); scene.add(root);
  const S0 = mat(0xdcbb8e, 0.8), S1 = mat(0xeed9b4, 0.75), S2 = mat(0xc49e6e, 0.85), SLATE = mat(0x6d7b8e, 0.6), STEEL = mat(0xdfe6ea, 0.35, {metalness: 0.5});
  const BX = 2.3, BZ = 2.0, WD = 0.42, WH = 0.8, TS = 0.72, TH = 1.16;

  // ---------- Sockel und Platz ----------
  const PX0 = -3.05, PX1 = 3.05, PZ0 = -2.45, PZ1 = 3.4, navy = mat(0x1b2a4b, 0.45, {envMapIntensity: 1.1});
  add(root, rbox(PX1 - PX0, 0.16, PZ1 - PZ0, 0.025), navy, 0, -0.08, (PZ0 + PZ1) / 2);
  add(root, new THREE.BoxGeometry(PX1 - PX0 - 0.06, 0.012, PZ1 - PZ0 - 0.06), mat(0xffffff, 0.55, {map: canvasTex(1024, 1024, stoneDraw, {rep: [5, 4.5]})}), 0, 0.006, (PZ0 + PZ1) / 2);
  // Rasen an den Seiten und Bäume
  const lawn = mat(0x7fb55a, 0.95);
  for (const s of [-1, 1]) {add(root, rbox(0.55, 0.02, 4.1, 0.008), lawn, s * 2.72, 0.016, 0); add(root, rbox(1.35, 0.02, 0.6, 0.008), lawn, s * 2.2, 0.016, 3.02);}
  const trees = [], tree = (x, z, sc = 1) => {trees.push([x, z]);add(root, new THREE.CylinderGeometry(0.012 * sc, 0.017 * sc, 0.2 * sc, 8), mat(0x7a5a3f), x, 0.1 * sc + 0.02, z);
    const c = add(root, new THREE.IcosahedronGeometry(0.11 * sc, 2), mat(new THREE.Color().setHSL(0.27 + R() * 0.05, 0.45, 0.36 + R() * 0.08), 0.9), x, 0.27 * sc + 0.02, z); c.scale.y = 1.15;};
  for (let i = 0; i < 8; i++) {tree(-2.72, -1.92 + i * 0.55, 0.95 + R() * 0.15); tree(2.72, -1.92 + i * 0.55, 0.95 + R() * 0.15);}
  for (let i = 0; i < 4; i++) {tree(-2.72 + i * 0.32, 3.1, 0.8); tree(2.72 - i * 0.32, 3.1, 0.8);}
  // Laternen am Platz
  const lamps = [-1.32, -1.05, 1.05, 1.32].map(x => [x, 3.28]);
  for (const [x, z] of lamps) {add(root, new THREE.CylinderGeometry(0.006, 0.008, 0.2, 8), mat(0x2b3140, 0.4, {metalness: 0.5}), x, 0.1, z);
    add(root, new THREE.SphereGeometry(0.018, 12, 8), mat(0xfff1cf, 0.3, {emissive: 0xffe2a8, emissiveIntensity: 0.6}), x, 0.21, z);}

  // ---------- Flügel mit Fassaden, Gesims, Balustrade und Dach ----------
  const balTex = canvasTex(512, 64, (g, w, h) => {g.fillStyle = '#eed9b4'; g.fillRect(0, 0, w, h * 0.22); g.fillRect(0, h * 0.82, w, h * 0.18);
    for (let x = 6; x < w; x += 16) {g.beginPath(); g.ellipse(x, h * 0.52, 4.5, h * 0.3, 0, 0, PI * 2); g.fill();}}, {rep: [1, 1]});
  const balMat = len => {const t = balTex.clone(); t.needsUpdate = true; t.wrapS = THREE.RepeatWrapping; t.repeat.set(len / 0.5, 1); return new THREE.MeshStandardMaterial({map: t, alphaTest: 0.5, transparent: false, roughness: 0.8, side: THREE.DoubleSide});};
  const intMat = mat(0xffffff, 0.8, {map: canvasTex(1024, 256, interiorDraw)});
  function wing(x0, x1, z0, z1, outer, flat = false) {const w = x1 - x0, d = z1 - z0, long = w > d;
    const fm = facade(long ? w : d, WH), mats = [S0, S0, S1, S0, S0, S0];
    const face = {'+x': 0, '-x': 1, '+z': 4, '-z': 5}; mats[face[outer]] = fm; const inner = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[outer]; mats[face[inner]] = intMat;
    add(root, new THREE.BoxGeometry(w, WH, d), mats, (x0 + x1) / 2, WH / 2, (z0 + z1) / 2);
    add(root, new THREE.BoxGeometry(w + 0.05, 0.045, d + 0.05), S1, (x0 + x1) / 2, WH + 0.0225, (z0 + z1) / 2);
    add(root, new THREE.BoxGeometry(w + 0.03, 0.03, d + 0.03), S2, (x0 + x1) / 2, WH * 0.62, (z0 + z1) / 2).scale.set(1, 1, 1);
    // Balustrade an der Außenkante
    const bl = long ? w : d, b = new THREE.Mesh(new THREE.PlaneGeometry(bl, 0.07), balMat(bl));
    if (outer === '+z') b.position.set((x0 + x1) / 2, WH + 0.08, z1 + 0.015); if (outer === '-z') {b.position.set((x0 + x1) / 2, WH + 0.08, z0 - 0.015);}
    if (outer === '-x') {b.position.set(x0 - 0.015, WH + 0.08, (z0 + z1) / 2); b.rotation.y = PI / 2;} if (outer === '+x') {b.position.set(x1 + 0.015, WH + 0.08, (z0 + z1) / 2); b.rotation.y = PI / 2;}
    b.castShadow = true; root.add(b);
    // flaches Walmdach (Schiefer), Querschnitt als Trapez
    if (flat) return;
    const s = new THREE.Shape(), bw = (long ? d : w) - 0.08; s.moveTo(-bw / 2, 0); s.lineTo(bw / 2, 0); s.lineTo(bw * 0.12, 0.13); s.lineTo(-bw * 0.12, 0.13); s.closePath();
    const rg = new THREE.ExtrudeGeometry(s, {depth: (long ? w : d) - 0.04, bevelEnabled: false}); rg.translate(0, 0, -((long ? w : d) - 0.04) / 2);
    const roof = add(root, rg, SLATE, (x0 + x1) / 2, WH + 0.045, (z0 + z1) / 2); if (long) roof.rotation.y = PI / 2;}
  wing(-BX + TS, BX - TS, BZ - WD, BZ, '+z', true); wing(-BX + TS, BX - TS, -BZ, -BZ + WD, '-z', true);
  wing(-BX, -BX + WD, -BZ + TS, BZ - TS, '-x'); wing(BX - WD, BX, -BZ + TS, BZ - TS, '+x');

  // ---------- Ecktürme ----------
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {const x = sx * (BX - TS / 2), z = sz * (BZ - TS / 2), fm = facade(TS, TH, {bay: 0.3});
    add(root, new THREE.BoxGeometry(TS, TH, TS), [fm, fm, S1, S0, fm, fm], x, TH / 2, z);
    add(root, new THREE.BoxGeometry(TS + 0.06, 0.05, TS + 0.06), S1, x, TH + 0.025, z);
    add(root, new THREE.BoxGeometry(TS - 0.1, 0.1, TS - 0.1), S0, x, TH + 0.1, z);
    add(root, new THREE.BoxGeometry(TS - 0.06, 0.025, TS - 0.06), S1, x, TH + 0.16, z);
    const pr = new THREE.ConeGeometry((TS - 0.16) / Math.SQRT2, 0.16, 4); pr.rotateY(PI / 4); add(root, pr, SLATE, x, TH + 0.25, z);
    for (const ax of [-1, 1]) for (const az of [-1, 1]) {const tx = x + ax * (TS / 2 - 0.05), tz = z + az * (TS / 2 - 0.05);
      add(root, new THREE.BoxGeometry(0.08, 0.16, 0.08), S1, tx, TH + 0.13, tz); add(root, new THREE.SphereGeometry(0.045, 16, 10, 0, PI * 2, 0, PI / 2), S2, tx, TH + 0.21, tz);
      add(root, new THREE.ConeGeometry(0.012, 0.06, 8), S2, tx, TH + 0.27, tz);}}
  // ---------- Westportal ----------
  const PW = 1.7, PZf = BZ + 0.42;
  add(root, new THREE.BoxGeometry(PW + 0.2, 0.14, 0.5), S2, 0, 0.07, BZ + 0.2);
  for (let i = 0; i < 8; i++) add(root, new THREE.BoxGeometry(PW - 0.1, 0.0175, 0.075), S1, 0, 0.00875 + i * 0.0175, PZf + 0.56 - i * 0.07);
  for (const s of [-1, 1]) add(root, new THREE.BoxGeometry(0.12, 0.16, 0.62), S2, s * (PW / 2 - 0.01), 0.08, PZf + 0.28);
  {const door = canvasTex(1024, 512, (g, w, h) => {g.fillStyle = SAND; g.fillRect(0, 0, w, h); for (let i = 0; i < 5; i++) {const x = 60 + i * 190; g.fillStyle = SAND_L; g.fillRect(x - 10, 60, 150, h - 60);
     g.fillStyle = i === 2 ? '#f3d495' : '#2b4855'; g.fillRect(x, 80, 130, h - 80); g.strokeStyle = 'rgba(230,220,200,0.8)'; g.lineWidth = 5; g.strokeRect(x, 80, 130, h - 80); g.beginPath(); g.moveTo(x + 65, 80); g.lineTo(x + 65, h); g.stroke();}});
   const dw = new THREE.Mesh(new THREE.PlaneGeometry(PW - 0.1, 0.62), mat(0xffffff, 0.7, {map: door})); dw.position.set(0, 0.14 + 0.31, BZ + 0.012); root.add(dw);}
  const colX = i => -PW / 2 + 0.12 + i * (PW - 0.24) / 5;
  for (let i = 0; i < 6; i++) {const x = colX(i), z = PZf - 0.06;
    add(root, new THREE.CylinderGeometry(0.05, 0.056, 0.6, 24), S1, x, 0.14 + 0.32, z);
    add(root, new THREE.BoxGeometry(0.13, 0.03, 0.13), S1, x, 0.155, z);
    add(root, new THREE.CylinderGeometry(0.07, 0.05, 0.05, 24), S1, x, 0.78, z); add(root, new THREE.BoxGeometry(0.15, 0.02, 0.15), S1, x, 0.81, z);}
  {const ins = canvasTex(2048, 160, (g, w, h) => {g.fillStyle = '#ecdabb'; g.fillRect(0, 0, w, h); T(g, 'DEM DEUTSCHEN VOLKE', w / 2, h / 2 + 4, '600 96px "Inter Tight"', '#5a4a36');});
   add(root, new THREE.BoxGeometry(PW + 0.12, 0.13, 0.5), [S1, S1, S1, S1, mat(0xffffff, 0.8, {map: ins}), S1], 0, 0.885, BZ + 0.2);
   const s = new THREE.Shape(), pw = PW + 0.16; s.moveTo(-pw / 2, 0); s.lineTo(pw / 2, 0); s.lineTo(0, 0.3); s.closePath();
   const pg = new THREE.ExtrudeGeometry(s, {depth: 0.5, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.012, bevelSegments: 1}); pg.translate(0, 0, -0.25);
   add(root, pg, S1, 0, 0.95, BZ + 0.2);
   const relief = canvasTex(1024, 220, (g, w, h) => {g.fillStyle = '#e0c9a3'; g.beginPath(); g.moveTo(40, h - 10); g.lineTo(w - 40, h - 10); g.lineTo(w / 2, 20); g.closePath(); g.fill();
     for (let i = 0; i < 9; i++) {const x = 230 + i * 70, hh = 70 + (4 - Math.abs(i - 4)) * 22; g.fillStyle = 'rgba(255,245,225,0.9)'; g.beginPath(); g.ellipse(x, h - 18 - hh / 2, 14, hh / 2, 0, 0, PI * 2); g.fill(); g.beginPath(); g.arc(x, h - 22 - hh, 10, 0, PI * 2); g.fill();}});
   const rs = new THREE.Shape(); rs.moveTo(-pw / 2 + 0.05, 0.02); rs.lineTo(pw / 2 - 0.05, 0.02); rs.lineTo(0, 0.26); rs.closePath();
   const rgeo = new THREE.ShapeGeometry(rs), uv = rgeo.attributes.uv, pp = rgeo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (pp.getX(i) + pw / 2) / pw, pp.getY(i) / 0.3);
   const rm = new THREE.Mesh(rgeo, mat(0xffffff, 0.8, {map: relief})); rm.position.set(0, 0.95, BZ + 0.2 + 0.262); root.add(rm);
   for (const x of [-pw / 2, 0, pw / 2]) add(root, new THREE.CapsuleGeometry(0.025, 0.06, 4, 10), S1, x, x ? 1.0 : 1.29, BZ + 0.2);}

  // ---------- Plenarsaal ----------
  const HX = BX - WD, HZ0 = -BZ + WD, HZ1 = BZ - WD, EZ0 = -0.3, HF = 0.25;
  add(root, new THREE.BoxGeometry(2 * HX, HF, HZ1 - EZ0), mat(0xdcdfe4, 0.9), 0, HF / 2, (EZ0 + HZ1) / 2);
  // Adlerwand, seitliche Rückwände und flaches Dach dahinter (darauf steht die Kuppel)
  add(root, new THREE.BoxGeometry(1.5, WH - HF, 0.04), [S1, S1, S1, S1, mat(0xffffff, 0.85, {map: canvasTex(1024, 376, eagleDraw)}), S1], 0, (WH + HF) / 2, EZ0 - 0.02);
  for (const sx of [-1, 1]) add(root, new THREE.BoxGeometry(HX - 0.75, WH - HF, 0.04), [S1, S1, S1, S1, intMat, S1], sx * (HX + 0.75) / 2, (WH + HF) / 2, EZ0 - 0.02);
  // Dach 6 mm hinter der Wandfront, sonst liegen beide Vorderflächen genau aufeinander und flackern
  // und 4 mm höher als die Gesimse der Flügel, damit die Oberseiten nicht bündig aufeinanderliegen
  add(root, new THREE.BoxGeometry(2 * HX, 0.079, EZ0 - 0.006 - HZ0), mat(0x76849a, 0.65), 0, WH + 0.0095, (HZ0 + EZ0 - 0.006) / 2);
  // Dachaufbauten: Oberlichter und Lüftungskästen
  for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) {add(root, rbox(0.34, 0.03, 0.14, 0.006), mat(0x3f8f95, 0.12, {metalness: 0.2}), sx * (1.32 + 0), WH + 0.06, HZ0 + 0.18 + k * 0.3);}
  add(root, rbox(1.0, 0.1, 0.26, 0.01), mat(0xbfc6d0, 0.7), 0, HF + 0.05, EZ0 + 0.22);
  add(root, rbox(0.8, 0.07, 0.1, 0.01), mat(0x3e4554, 0.5), 0, HF + 0.135, EZ0 + 0.3);
  add(root, rbox(0.22, 0.1, 0.1, 0.012), mat(0x3e4554, 0.5), 0, HF + 0.07, EZ0 + 0.52); // Rednerpult
  add(root, rbox(0.5, 0.05, 0.12, 0.01), mat(0x8e97a5, 0.6), 0, HF + 0.045, EZ0 + 0.66); // Stenografentisch
  const bell = new THREE.Group(); bell.position.set(0.3, HF + 0.17 + 0.0505, EZ0 + 0.3); root.add(bell);
  {const brass = mat(0xd7a64a, 0.28, {metalness: 0.85}), wood = mat(0x5a3b26, 0.5), pr = [];
   for (let i = 0; i <= 16; i++) {const u = i / 16; pr.push(new THREE.Vector2(0.006 + 0.024 * Math.pow(u, 1.6) + (u > 0.92 ? 0.003 : 0), -0.012 - 0.038 * u));}
   add(bell, new THREE.LatheGeometry(pr, 32), brass, 0, 0, 0).material.side = THREE.DoubleSide;
   add(bell, new THREE.CylinderGeometry(0.004, 0.005, 0.022, 10), brass, 0, -0.001, 0); add(bell, new THREE.CapsuleGeometry(0.0065, 0.018, 4, 10), wood, 0, 0.018, 0);}
  for (const s of [-1, 1]) {const g = new THREE.Group(); g.position.set(s * 0.95, HF, EZ0 + 0.28); g.rotation.y = -s * 0.32; root.add(g);
    add(g, rbox(0.62, 0.07, 0.13, 0.01), mat(0x3e4554, 0.5), 0, 0.055, 0.06); add(g, rbox(0.66, 0.05, 0.16, 0.01), mat(0xbfc6d0, 0.7), 0, 0.025, 0);}
  // Sitzreihen in Fraktionsblöcken mit Gängen
  const CZ = EZ0 + 0.55, EZ = 0.74, A0 = -PI * 0.48, A1 = PI * 0.48, GAP = 0.055, TOT = PARTIES.reduce((a, p) => a + p[1], 0);
  const span = A1 - A0 - GAP * (PARTIES.length - 1), wedges = []; {let a = A0; for (const p of PARTIES) {const da = span * p[1] / TOT; wedges.push([a, a + da, p[2], p[0]]); a += da + GAP;}}
  const seats = [], ROWS = 7, stepM = mat(0xe3e7ed, 0.9), riser = mat(0xc6ccd6, 0.9), desk = mat(0x4a5262, 0.45);
  riser.side = THREE.DoubleSide; desk.side = THREE.DoubleSide;
  const RAD = r => 0.56 + r * 0.105, RY = r => HF + 0.002 + r * 0.028; // 2 mm über dem Saalboden, sonst flackert die unterste Stufe
  for (let r = 0; r < ROWS; r++) {const rad = RAD(r), y = RY(r);
    add(root, arcBand(CZ, EZ, rad - 0.0525, rad + 0.0525, A0 - 0.02, A1 + 0.02, y, 96), stepM);
    add(root, arcWall(CZ, EZ, rad + 0.0525, A0 - 0.02, A1 + 0.02, r < ROWS - 1 ? y : HF, r < ROWS - 1 ? y + 0.028 : y, 96), riser);
    for (const [a0, a1, col, name] of wedges) {
      add(root, arcBand(CZ, EZ, rad - 0.056, rad - 0.036, a0, a1, y + 0.058, 32), desk); add(root, arcWall(CZ, EZ, rad - 0.056, a0, a1, y - 0.028, y + 0.058, 32), desk);
      const n = Math.max(1, Math.floor((a1 - a0) * rad / 0.07));
      for (let i = 0; i < n; i++) {const a = a0 + (a1 - a0) * (i + 0.5) / n; seats.push({a, rad, y, col, name, r});}}}
  const seatGeo = rbox(0.056, 0.028, 0.048, 0.009), backGeo = rbox(0.056, 0.062, 0.014, 0.005);
  const imS = new THREE.InstancedMesh(seatGeo, mat(0xffffff, 0.55), seats.length), imB = new THREE.InstancedMesh(backGeo, mat(0xffffff, 0.55), seats.length);
  const M = new THREE.Matrix4(), Qt = new THREE.Quaternion(), ONE = V3(1, 1, 1), C = new THREE.Color(), Y = V3(0, 1, 0);
  const lin = seats.filter(s => s.name === 'Linke' && s.r === 4), hot = lin[Math.floor(lin.length * 0.6)];
  const seatPos = s => V3(Math.sin(s.a) * s.rad, s.y, CZ + Math.cos(s.a) * s.rad * EZ);
  seats.forEach((s, i) => {const p = seatPos(s); Qt.setFromAxisAngle(Y, s.a); M.compose(V3(p.x, p.y + 0.018, p.z), Qt, ONE); imS.setMatrixAt(i, M);
    const b = V3(0, 0.047, 0.027).applyQuaternion(Qt); M.compose(p.clone().add(b), Qt, ONE); imB.setMatrixAt(i, M);
    C.set(s === hot ? RED : s.col); imS.setColorAt(i, C); imB.setColorAt(i, C);});
  imS.castShadow = imS.receiveShadow = imB.castShadow = imB.receiveShadow = true; root.add(imS, imB);
  // Abgeordnete auf etwa der Hälfte der Plätze (sitzend, ohne Gesicht)
  const people = [];
  seats.forEach(s => {if (s === hot || R() > 0.5) return; const p = seatPos(s), back = V3(Math.sin(s.a), 0, Math.cos(s.a) * EZ).normalize(); people.push({p: p.clone().addScaledVector(back, 0.006), y: s.y + 0.03, sit: true});});
  // Präsidium, Rednerin, Regierungsbank
  for (const x of [-0.2, 0, 0.2]) people.push({p: V3(x, 0, EZ0 + 0.2), y: HF + 0.1, sit: true});
  people.push({p: V3(0, 0, EZ0 + 0.45), y: HF, sit: false});
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) {const u = (i - 2) * 0.12; people.push({p: V3(s * 0.95 + Math.cos(s * 0.32) * u, 0, EZ0 + 0.28 - 0.04 + Math.sin(s * 0.32) * u), y: HF + 0.04, sit: true});}

  // ---------- Tribünen auf zwei Ebenen an den Seiten und hinten ----------
  const gal = mat(0xf2e9da, 0.8), glassRail = new THREE.MeshPhysicalMaterial({color: 0xcfe6ea, roughness: 0.05, transparent: true, opacity: 0.35, depthWrite: false});
  const tier = (x0, x1, z0, z1, y, face) => {add(root, new THREE.BoxGeometry(x1 - x0, 0.03, z1 - z0), gal, (x0 + x1) / 2, y, (z0 + z1) / 2);
    const rw = new THREE.Mesh(face === 'x' ? new THREE.BoxGeometry(0.006, 0.07, z1 - z0) : new THREE.BoxGeometry(x1 - x0, 0.07, 0.006), glassRail);
    const rx = face === 'x' ? (x0 < 0 ? x1 : x0) : (x0 + x1) / 2, rz = face === 'x' ? (z0 + z1) / 2 : z1; rw.position.set(rx, y + 0.05, rz); root.add(rw);
    const n = Math.floor((face === 'x' ? z1 - z0 : x1 - x0) / 0.05);
    for (let row = 0; row < 2; row++) for (let i = 0; i < n; i++) {const u = (i + 0.5) / n; if (R() > 0.55) continue;
      const x = face === 'x' ? (x0 < 0 ? x1 - 0.06 - row * 0.07 : x0 + 0.06 + row * 0.07) : x0 + (x1 - x0) * u, z = face === 'x' ? z0 + (z1 - z0) * u : z1 - 0.06 - row * 0.07;
      people.push({p: V3(x, 0, z), y: y + 0.015 + row * 0.02, sit: true});}};
  for (const s of [-1, 1]) {const xi = s * HX, xo = s * (HX - 0.26), xo2 = s * (HX - 0.2);
    tier(Math.min(xi, xo), Math.max(xi, xo), EZ0 + 0.02, HZ1 - 0.25, HF + 0.24, 'x'); tier(Math.min(xi, xo2), Math.max(xi, xo2), EZ0 + 0.02, HZ1 - 0.25, HF + 0.44, 'x');}
  for (const s of [-1, 1]) {const xa = s * 0.78, xb = s * (HX - 0.27); tier(Math.min(xa, xb), Math.max(xa, xb), EZ0, EZ0 + 0.24, HF + 0.24, 'z'); tier(Math.min(xa, xb), Math.max(xa, xb), EZ0, EZ0 + 0.2, HF + 0.44, 'z');}

  // ---------- Glaskuppel: Ringbalken, Glas, Rippen, Ringe, Spiegelkegel, zwei Rampen, Aussichtsplattform ----------
  const DY = WH + 0.045, DZ = -1.14, DR = 0.86, DH = 0.92;
  const prof = []; for (let i = 0; i <= 32; i++) {const u = i / 32; prof.push(new THREE.Vector2(DR * Math.sqrt(Math.max(0, 1 - u * u * 0.9)) * (1 - 0.05 * u), u * DH));}
  const dome = new THREE.Group(); dome.position.set(0, DY, DZ); root.add(dome);
  const glass = new THREE.Mesh(new THREE.LatheGeometry(prof, 96), new THREE.MeshPhysicalMaterial({color: 0x23a99c, roughness: 0.06, metalness: 0, transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 0.55}));
  glass.renderOrder = 2; dome.add(glass);
  const rib = (u, a) => {const p = prof[Math.round(u * 32)]; return V3(Math.cos(a) * p.x, p.y, Math.sin(a) * p.x);};
  for (let k = 0; k < 24; k++) {const a = k / 24 * PI * 2, pts = []; for (let i = 0; i <= 32; i++) pts.push(rib(i / 32, a)); add(dome, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, 0.0065, 6), STEEL);}
  for (let i = 3; i < 32; i += 3) {const p = prof[i]; add(dome, new THREE.TorusGeometry(p.x, 0.005, 6, 128), STEEL, 0, p.y, 0).rotation.x = PI / 2;}
  add(dome, new THREE.TorusGeometry(DR + 0.03, 0.03, 10, 128), S1, 0, 0, 0).rotation.x = PI / 2;
  add(dome, new THREE.TorusGeometry(prof[32].x + 0.02, 0.018, 8, 64), STEEL, 0, DH, 0).rotation.x = PI / 2;
  // Spiegelkegel
  {const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.045, 0.62, 24, 6, false), new THREE.MeshStandardMaterial({color: 0xb9c8d2, metalness: 1, roughness: 0.14, flatShading: true, side: THREE.DoubleSide, envMapIntensity: 1.4}));
   cone.position.y = 0.36; cone.castShadow = true; dome.add(cone);}
  // zwei Rampen als Spiralbänder mit Glasbrüstung
  const ramp = mat(0xf2f4f6, 0.5), rampPeople = [];
  for (const off of [0, PI]) {const pos = [], idx = [], N = 220, rail = [];
    for (let i = 0; i <= N; i++) {const u = 0.04 + i / N * 0.82, a = off + u * PI * 4, p = prof[Math.round(u * 32)], ro = p.x - 0.02, ri = ro - 0.075, y = u * DH;
      pos.push(Math.cos(a) * ri, y, Math.sin(a) * ri, Math.cos(a) * ro, y, Math.sin(a) * ro); rail.push(V3(Math.cos(a) * ri, y + 0.03, Math.sin(a) * ri));
      if (i % 22 === 11) rampPeople.push(V3(Math.cos(a) * (ri + 0.035), y, Math.sin(a) * (ri + 0.035)));}
    for (let i = 0; i < N; i++) {const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, ramp); m.material.side = THREE.DoubleSide; m.castShadow = true; dome.add(m);
    add(dome, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rail), 300, 0.004, 5), STEEL);}
  // Aussichtsplattform oben

  // ---------- Figuren: Abgeordnete, Besucher, Kuppel, Platz ----------
  const free = (x, z) => !(Math.abs(x) < PW / 2 + 0.12 && z < 3.05) && trees.every(([a, b]) => Math.hypot(a - x, b - z) > 0.13) && lamps.every(([a, b]) => Math.hypot(a - x, b - z) > 0.05);
  const plaza = []; for (let i = 0; i < 70; i++) {let x, z; do {x = (R() - 0.5) * 5.6; z = 2.22 + R() * 1.1;} while (!free(x, z)); plaza.push({p: V3(x, 0, z), y: 0.012, sit: false});}
  for (let i = 0; i < 12; i++) plaza.push({p: V3((i % 2 ? 1 : -1) * 2.38, 0, -1.9 + R() * 3.8), y: 0.012, sit: false});
  const all = [...people, ...plaza, ...rampPeople.map(p => ({p: p.clone().add(V3(0, DY, DZ)), y: p.y + DY, sit: false}))];
  const suits = [0x2b3240, 0x3e4b63, 0x5a5f6b, 0x8a7a68, 0x6c3b45, 0x2f5f6f, 0xd7d2c8, 0x4a6b8a], skins = [0xe8c6a6, 0xd6a982, 0xb07c58, 0x7a5238, 0xf1d6be];
  const bodyS = new THREE.CapsuleGeometry(0.011, 0.02, 3, 8), bodyT = new THREE.CapsuleGeometry(0.011, 0.045, 3, 8), head = new THREE.SphereGeometry(0.0095, 10, 8);
  const sitters = all.filter(a => a.sit), standers = all.filter(a => !a.sit);
  const inst = (list, geo, hOff, bodyY) => {const ib = new THREE.InstancedMesh(geo, mat(0xffffff, 0.7), list.length), ih = new THREE.InstancedMesh(head, mat(0xffffff, 0.6), list.length);
    list.forEach((a, i) => {M.makeTranslation(a.p.x, a.y + bodyY, a.p.z); ib.setMatrixAt(i, M); M.makeTranslation(a.p.x, a.y + hOff, a.p.z); ih.setMatrixAt(i, M);
      C.set(suits[Math.floor(R() * suits.length)]); ib.setColorAt(i, C); C.set(skins[Math.floor(R() * skins.length)]); ih.setColorAt(i, C);});
    ib.castShadow = ih.castShadow = true; root.add(ib, ih);};
  inst(sitters, bodyS, 0.05, 0.024); inst(standers, bodyT, 0.083, 0.035);

  // ---------- Rote Nadel über dem Platz mit dem Ordnungsgeld ----------
  const hp = seatPos(hot), pin = new THREE.Group(); pin.position.copy(hp); root.add(pin);
  add(pin, new THREE.CylinderGeometry(0.0045, 0.0045, 0.36, 8), mat(0xd8dde3, 0.25, {metalness: 0.8}), 0, 0.2, 0);
  const pinHead = add(pin, new THREE.SphereGeometry(0.045, 32, 20), new THREE.MeshStandardMaterial({color: RED, roughness: 0.3, emissive: RED, emissiveIntensity: 0.2}), 0, 0.39, 0);
  root.traverse(o => {if (o.isMesh && !o.material.transparent) {o.castShadow = true; o.receiveShadow = true;}});
  glass.castShadow = false;
  return {root, pin, bell, seats, imS, imB, hotIdx: seats.indexOf(hot), EZ0, HF, CZ, lectern: V3(0, HF, EZ0 + 0.52), steno: V3(0, HF + 0.07, EZ0 + 0.66), pinTop: hp.clone().add(V3(0, 0.39, 0)), hotSeat: hp, hall: {cx: 0, cz: CZ, x: HX, z0: EZ0, z1: HZ1}, dome: {y: DY, z: DZ, r: DR, h: DH, g: dome}, bounds: {x0: PX0, x1: PX1, z0: PZ0, z1: PZ1}, BX, BZ, eagleZ: EZ0};
}
