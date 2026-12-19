// Fallblattanzeiger („Split-Flap-Tafel“) für das Video „Abschiebungen“ (19.12.2026).
// Jede Zeichenstelle besteht aus zwei festen Halbkarten (oben, unten) und einer Klappe, die um die Mittelachse nach vorn fällt,
// genau wie bei den alten Abflugtafeln: Die Klappe zeigt vorn die obere Hälfte des alten Zeichens und hinten die untere Hälfte
// des neuen. Alle Stellen einer Tafel teilen sich vier InstancedMeshes und eine Zeichen-Textur (weiß und rot), damit es schnell bleibt.
// makeBoard(o) → {group, setT(t), W, H, rowY(r), cellX(c)}; Zeitachse deterministisch (gleiche Zeit = gleiches Bild).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

const PI = Math.PI;
export const CHARS = ' ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ0123456789:.-/%';
const NCH = CHARS.length, AC = 8, AR1 = Math.ceil(NCH / AC), AR = AR1 * 2, PXW = 112, PXH = 164;
export const CW = 0.062, CH = 0.094, GX = 0.0072, ROWP = 0.126, COLGAP = 0.05;
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const rr = (g, x, y, w, h, r) => {g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();};

// Zeichen-Textur: Block 0 = helle Schrift, Block 1 = rote Schrift; jede Zelle zwei Karten mit Scharnierspalt
function atlas(o) {
  const c = document.createElement('canvas'); c.width = AC * PXW; c.height = AR * PXH; const g = c.getContext('2d');
  g.fillStyle = o.gap; g.fillRect(0, 0, c.width, c.height);
  g.font = '700 126px "Inter Tight"'; const capH = g.measureText('H').actualBoundingBoxAscent;
  for (let b = 0; b < 2; b++) for (let i = 0; i < NCH; i++) {
    const x0 = (i % AC) * PXW, y0 = (Math.floor(i / AC) + b * AR1) * PXH, m = PXH / 2;
    for (const [ya, yb, top] of [[y0 + 3, y0 + m - 1.5, true], [y0 + m + 1.5, y0 + PXH - 3, false]]) {
      const gr = g.createLinearGradient(0, ya, 0, yb);
      gr.addColorStop(0, top ? o.flapHi : o.flap); gr.addColorStop(1, top ? o.flap : o.flapLo);
      g.fillStyle = gr; rr(g, x0 + 3, ya, PXW - 6, yb - ya, 8); g.fill();}
    g.save(); g.beginPath(); g.rect(x0 + 3, y0 + 3, PXW - 6, PXH - 6); g.clip();
    g.fillStyle = b ? o.red : o.ink; g.translate(x0 + PXW / 2, y0 + m + capH / 2); g.scale(0.8, 1); g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillText(CHARS[i], 0, 0); g.restore();
    g.fillStyle = o.gap; g.fillRect(x0, y0 + m - 1.5, PXW, 3);                 // Scharnierspalt quer durch das Zeichen
    g.fillStyle = o.pin; for (const px of [x0 + 5, x0 + PXW - 5]) {g.beginPath(); g.arc(px, y0 + m, 2.6, 0, 2 * PI); g.fill();}}
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; t.generateMipmaps = true; return t;}

// Material mit Zeichenwahl pro Instanz (Attribut aG = Spalte, Zeile in der Textur); half 0 = obere, 1 = untere Hälfte
function flapMat(map, half, o) {
  const m = new THREE.MeshStandardMaterial({map, emissiveMap: map, emissive: new THREE.Color(o.glow || '#000000'), emissiveIntensity: o.glowI ?? 1, roughness: o.rough ?? 0.42, metalness: 0});
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aG;').replace('#include <uv_vertex>',
      `#include <uv_vertex>\n{vec2 fu = vec2((aG.x + uv.x) / ${AC}.0, 1.0 - (aG.y + ${half ? '0.5' : '0.0'} + (1.0 - uv.y) * 0.5) / ${AR}.0);\n#ifdef USE_MAP\nvMapUv = fu;\n#endif\n#ifdef USE_EMISSIVEMAP\nvEmissiveMapUv = fu;\n#endif\n}`);};
  m.customProgramCacheKey = () => 'flap' + half + (o.glow || '');
  return m;}

// Zeichencode: Index in CHARS, +NCH für rote Schrift
const code = (ch, red) => {const i = Math.max(0, CHARS.indexOf(ch)); return i + (red ? NCH : 0);};
const cellUV = c => {const red = c >= NCH, i = red ? c - NCH : c; return [i % AC, Math.floor(i / AC) + (red ? AR1 : 0)];};

// Folge der Zeichen, durch die eine Stelle rollt (wie beim echten Anzeiger in Alphabet-Reihenfolge, auf 7–13 Klappen gekürzt)
function seqOf(a, aRed, b, bRed, R) {
  const ia = CHARS.indexOf(a), ib = CHARS.indexOf(b);
  if (ia === ib && aRed === bRed) return [code(a, aRed)];
  let dist = (ib - ia + NCH) % NCH; if (!dist) dist = 1;
  const n = Math.min(dist, 7 + Math.floor(R() * 7)), s = [code(a, aRed)];
  for (let j = n - 1; j >= 1; j--) s.push(code(CHARS[(ib - j + NCH) % NCH], false));
  s.push(code(b, bRed)); return s;}

// o: {rows: [{time, dest, fail}], look: {...}, t0, stagger, dt, frameMat, railMat, backMat, header: true}
export function makeBoard(o) {
  const L = o.look, R = rng(o.seed || 5);
  const group = new THREE.Group();
  const COLS = [5, 9, 11], startW = 'GEPLANT', okW = o.okWord || 'ABGEFLOGEN', failW = o.failWord || 'GESCHEITERT';
  // Spaltenlage
  const xs = []; let cur = 0;
  COLS.forEach((n, gi) => {for (let k = 0; k < n; k++) {xs.push({x: cur + CW / 2, gi}); cur += CW + GX;} cur += COLGAP - GX;});
  const innerW = cur - COLGAP + GX, ledW = 0.07, padX = 0.07, padTop = 0.27, padBot = 0.07;
  const W = innerW + ledW + 2 * padX, rowsN = o.rows.length, innerH = rowsN * ROWP - (ROWP - CH);
  const H = innerH + padTop + padBot;
  const x0 = -W / 2 + padX, yTop = H / 2 - padTop - CH / 2;
  const cellX = c => x0 + xs[c].x, rowY = r => yTop - r * ROWP;

  // ---------- Gehäuse ----------
  const fr = new THREE.Mesh(new RoundedBoxGeometry(W, H, 0.09, 3, 0.022), o.frameMat); fr.position.z = -0.052; fr.castShadow = true; fr.receiveShadow = true; group.add(fr);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.05, H - 0.05), o.backMat); back.position.z = -0.0065; back.receiveShadow = true; group.add(back);
  // Blende vorn (vier Leisten), steht 2,4 cm vor den Klappen
  const bz = 0.012, bd = 0.034, bt = 0.032;
  for (const [w, h, x, y] of [[W, bt, 0, H / 2 - bt / 2], [W, bt, 0, -H / 2 + bt / 2], [bt, H, -W / 2 + bt / 2, 0], [bt, H, W / 2 - bt / 2, 0]]) {
    const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, bd, 2, 0.008), o.frameMat); m.position.set(x, y, bz - bd / 2 + 0.006); m.castShadow = true; m.receiveShadow = true; group.add(m);}
  // Schienen zwischen den Zeilen und Trennstege zwischen den Spaltengruppen
  for (let r = 0; r <= rowsN; r++) {const y = rowY(r) + ROWP / 2 + (r === 0 ? 0.004 : 0);
    const m = new THREE.Mesh(new THREE.BoxGeometry(innerW + ledW + 0.03, 0.011, 0.014), o.railMat); m.position.set(x0 + (innerW + ledW) / 2 - 0.0, y, 0.0005); m.receiveShadow = true; group.add(m);}
  // Kopfzeile: Flugzeug-Symbol, „ABFLUG“, Spaltenköpfe (eine Canvas-Fläche)
  const hw = W - 0.1, hh = padTop - 0.02, hpx = 2400, hpy = Math.round(hpx * hh / hw);
  const hc = document.createElement('canvas'); hc.width = hpx; hc.height = hpy; const hg = hc.getContext('2d');
  const sx = hpx / hw, X = x => (x + hw / 2) * sx;
  hg.fillStyle = L.headBg; hg.fillRect(0, 0, hpx, hpy);
  // Flugzeug (abhebend), schlicht als Piktogramm
  const pcx = X(x0 + 0.05), pcy = hpy * 0.36, ps = hpy * 0.0042;
  hg.save(); hg.translate(pcx, pcy); hg.rotate(-0.42); hg.scale(ps, ps); hg.fillStyle = L.headInk; hg.beginPath();
  hg.moveTo(-60, -6); hg.lineTo(46, -6); hg.quadraticCurveTo(66, 0, 46, 6); hg.lineTo(-60, 6); hg.closePath(); hg.fill();      // Rumpf
  hg.beginPath(); hg.moveTo(-6, -4); hg.lineTo(-30, -52); hg.lineTo(-16, -52); hg.lineTo(22, -4); hg.closePath(); hg.fill();      // Flügel
  hg.beginPath(); hg.moveTo(-6, 4); hg.lineTo(-30, 52); hg.lineTo(-16, 52); hg.lineTo(22, 4); hg.closePath(); hg.fill();
  hg.beginPath(); hg.moveTo(-52, -4); hg.lineTo(-64, -26); hg.lineTo(-56, -26); hg.lineTo(-40, -4); hg.closePath(); hg.fill();   // Leitwerk
  hg.beginPath(); hg.moveTo(-52, 4); hg.lineTo(-64, 26); hg.lineTo(-56, 26); hg.lineTo(-40, 4); hg.closePath(); hg.fill(); hg.restore();
  hg.fillStyle = L.headInk; hg.font = `800 ${Math.round(hpy * 0.4)}px "Inter Tight"`; hg.textBaseline = 'alphabetic'; hg.letterSpacing = '6px';
  hg.fillText(o.headWord || 'ABFLUG', X(x0 + 0.12), hpy * 0.47);
  hg.fillStyle = L.headSub; hg.font = `600 ${Math.round(hpy * 0.15)}px Poppins`; hg.letterSpacing = '5px';
  const gx = [0, COLS[0], COLS[0] + COLS[1]];
  ['ZEIT', 'ZIEL', 'STATUS'].forEach((s, k) => hg.fillText(s, X(cellX(gx[k]) - CW / 2), hpy * 0.82));
  const hm = new THREE.Mesh(new THREE.PlaneGeometry(hw, hh), new THREE.MeshStandardMaterial({map: (() => {const t = new THREE.CanvasTexture(hc); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;})(), roughness: 0.6, emissive: new THREE.Color(L.headGlow || '#000'), emissiveIntensity: 1}));
  hm.material.emissiveMap = hm.material.map; hm.position.set(0, H / 2 - 0.035 - hh / 2 + 0.01, -0.004); hm.receiveShadow = true; group.add(hm);

  // ---------- Klappen ----------
  const map = atlas(L);
  const matTop = flapMat(map, 0, L), matBot = flapMat(map, 1, L);
  const half = new THREE.PlaneGeometry(CW, CH / 2);
  const gTop = half.clone().translate(0, CH / 4, 0), gBot = half.clone().translate(0, -CH / 4, 0);
  const gFF = half.clone().translate(0, CH / 4, 0.0007), gFB = half.clone().rotateX(PI).translate(0, CH / 4, -0.0007);
  // Zellen: Zeilen der Tafel plus Uhr oben rechts. Zustände o.states = [{t, lines: [[text, rot]]}], rot = Zeichenkette mit 'r' an roten Stellen;
  // ohne states (Stiltests): GEPLANT → GESCHEITERT (rot) oder ABGEFLOGEN
  const cells = [];
  const pad = (s, n) => (s + ' '.repeat(n)).slice(0, n);
  const states = o.states || [{t: -99, lines: o.rows.map(row => [pad(row.time, 5) + pad(row.dest, 9) + startW, ''])},
    {t: o.t0, lines: o.rows.map(row => [pad(row.time, 5) + pad(row.dest, 9) + (row.fail ? failW : okW), row.fail ? ' '.repeat(14) + 'r'.repeat(11) : ''])}];
  const at = (st, r) => {const ln = st.lines[r] || ['', '']; return [pad(ln[0], 25), pad(ln[1] || '', 25)];};
  for (let r = 0; r < rowsN; r++) for (let c = 0; c < 25; c++) {
    const [t0txt, t0red] = at(states[0], r); const cell = {x: cellX(c), y: rowY(r), r, c, init: code(t0txt[c], t0red[c] === 'r' && t0txt[c] !== ' '), tr: []};
    for (let k = 1; k < states.length; k++) {const [a, ar] = at(states[k - 1], r), [b, br] = at(states[k], r), S = states[k];
      const seq = seqOf(a[c], ar[c] === 'r' && a[c] !== ' ', b[c], br[c] === 'r' && b[c] !== ' ', R);
      const t0 = S.t + r * (S.stagger ?? o.stagger) + (c - (S.c0 ?? 14)) * (S.cs ?? 0.014) + R() * 0.035;
      if (seq.length > 1) cell.tr.push({t0, seq, dt: (S.dt ?? o.dt) * (0.9 + R() * 0.2)}); else R();}
    cells.push(cell);}
  if (o.clock) {const [a, b, tc] = o.clock; const cx0 = W / 2 - padX - ledW - 5 * (CW + GX) + CW / 2 + 0.06, cy = H / 2 - 0.035 - (padTop - 0.02) * 0.42;
    for (let c = 0; c < 5; c++) {const seq = seqOf(a[c], false, b[c], false, R).slice(-2); cells.push({x: cx0 + c * (CW + GX), y: cy, r: -1, c, init: seq[0], tr: seq.length > 1 ? [{t0: tc + c * 0.02, seq, dt: 0.075}] : []});}}
  const N = cells.length;
  const mk = (geo, mat) => {const m = new THREE.InstancedMesh(geo, mat, N); m.castShadow = false; m.receiveShadow = true; m.frustumCulled = false;
    geo.setAttribute('aG', new THREE.InstancedBufferAttribute(new Float32Array(N * 2), 2)); group.add(m); return m;};
  const mT = mk(gTop.clone(), matTop), mB = mk(gBot.clone(), matBot), mF = mk(gFF.clone(), matTop), mK = mk(gFB.clone(), matBot);
  const M = new THREE.Matrix4(), Z = new THREE.Matrix4().makeScale(0, 0, 0);
  cells.forEach((c, i) => {M.makeTranslation(c.x, c.y, 0); mT.setMatrixAt(i, M); mB.setMatrixAt(i, M);});
  const setG = (m, i, c) => {const [u, v] = cellUV(c); const a = m.geometry.attributes.aG; a.setXY(i, u, v);};

  // Leuchte am Zeilenende: rot, solange die Zeile ruhig eine rote Anzeige zeigt
  const leds = Array.from({length: rowsN}, (_, r) => {const m = new THREE.MeshStandardMaterial({color: '#1a1a1d', emissive: new THREE.Color(L.ledCol || L.red), emissiveIntensity: 0, roughness: 0.3});
    const d = new THREE.Mesh(new THREE.CylinderGeometry(0.013, 0.013, 0.008, 24), m); d.rotation.x = PI / 2; d.position.set(x0 + innerW + ledW / 2 + 0.004, rowY(r), 0.004); group.add(d);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.0145, 0.0025, 8, 24), o.railMat); ring.position.copy(d.position); group.add(ring);
    return {m, d, r, on: 0};});
  const isRed = g => g >= NCH;
  function setT(t) {
    const rowRed = new Array(rowsN).fill(false), rowFlip = new Array(rowsN).fill(false), rowEnd = new Array(rowsN).fill(-99);
    cells.forEach((c, i) => {let tr = null; for (const q of c.tr) if (q.t0 <= t) tr = q;
      let stat = c.init, flip = false;
      if (tr) {const n = tr.seq.length - 1, k = (t - tr.t0) / tr.dt;
        if (k >= n) stat = tr.seq[n];
        else {flip = true; const j = Math.floor(k), f = k - j, old = tr.seq[j], nw = tr.seq[j + 1];
          setG(mT, i, nw); setG(mB, i, old); setG(mF, i, old); setG(mK, i, nw);
          M.makeRotationX(PI * Math.pow(f, 1.6)); M.setPosition(c.x, c.y, 0.0016); mF.setMatrixAt(i, M); mK.setMatrixAt(i, M);}
        if (c.r >= 0 && c.c >= 14) rowEnd[c.r] = Math.max(rowEnd[c.r], tr.t0 + n * tr.dt);}
      if (!flip) {setG(mT, i, stat); setG(mB, i, stat); mF.setMatrixAt(i, Z); mK.setMatrixAt(i, Z);}
      if (c.r >= 0 && c.c >= 14) {if (flip) rowFlip[c.r] = true; else if (isRed(stat)) rowRed[c.r] = true;}});
    for (const m of [mT, mB, mF, mK]) {m.geometry.attributes.aG.needsUpdate = true; m.instanceMatrix.needsUpdate = true;}
    for (const l of leds) {const on = rowRed[l.r] && !rowFlip[l.r] ? Math.min(1, Math.max(0, (t - rowEnd[l.r]) / 0.12)) : 0; l.on = on;
      l.m.emissiveIntensity = on * (L.ledI ?? 2.2); l.m.color.set(on > 0.5 ? (L.ledBase || L.red) : '#1a1a1d');}}
  // Zeitpunkt, an dem die letzte Klappe liegt
  const tDone = Math.max(...cells.flatMap(c => c.tr.map(q => q.t0 + (q.seq.length - 1) * q.dt)));
  // Zeitpunkte, an denen Klappen fallen (für den Ton)
  const events = () => cells.flatMap(c => c.tr.flatMap(q => q.seq.slice(1).map((_, j) => +(q.t0 + (j + 1) * q.dt).toFixed(4)))).sort((a, b) => a - b);
  return {group, setT, W, H, rowY, cellX, tDone, leds, events};}
