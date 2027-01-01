// Fahnenstoff vorab rechnen (XPBD, Winddruck je Stoffstück, mitwandernde Böen): node nato_fahnen2/stoff.mjs [Wind] [nurEH] → stoff.bin (Int16, 1/8000 m, bezogen auf die obere Ecke am Mast)
import fs from 'node:fs';
import {L, HF, NX, NY, FPS, OBEN, ARM, EIN, HIS, RUNDE, hochEin, hochHis, armEin, armHis} from './src/tuch.js';
const n = (NX + 1) * (NY + 1), dx = L / NX, dz = HF / NY, SUB = 14, dt = 1 / FPS / SUB, RHO = 1.2;
const h3 = (x, y, z) => {let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 2147483647 ^ 1274126177); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296 * 2 - 1;};
const s = t => t * t * t * (t * (t * 6 - 15) + 10), mi = (a, b, t) => a + (b - a) * t;
const ns = (x, y, z) => {const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), u = s(x - X), v = s(y - Y), w = s(z - Z), q = (a, b, c) => h3(X + a, Y + b, Z + c); return mi(mi(mi(q(0, 0, 0), q(1, 0, 0), u), mi(q(0, 1, 0), q(1, 1, 0), u), v), mi(mi(q(0, 0, 1), q(1, 0, 1), u), mi(q(0, 1, 1), q(1, 1, 1), u), v), w);};
// Bündel im Arm: Der Stoff liegt in Falten, Zeile für Zeile wandert er hinein, sobald die Flagge tief genug hängt
const w3 = (a, b, x) => {x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x);}, FALTE = Array.from({length: n}, (_, k) => {const i = k % (NX + 1), j = Math.floor(k / (NX + 1)); return [0.225 * Math.sin(i * Math.PI / 12.5 + 0.4 * Math.sin(j * 0.3)) + 0.05 * ns(i * 0.31, j * 0.27, 5), (i / NX - 0.5) * 0.19 + (j / NY - 0.5) * 0.15 + 0.045 * ns(i * 0.4, j * 0.36, 11), 0.100 * Math.sin(j * Math.PI / 5.6 + i * 0.07) - 0.05 * Math.cos(i * Math.PI / 22) + 0.05 * ns(i * 0.29, j * 0.33, 17)];});
function rechne(seed, dauer, wind, dreh, fahrt) { // fahrt = {hoch(s), arm(s), vor}
  const P = new Float64Array(n * 3), Q = new Float64Array(n * 3), U = new Float64Array(n * 3), I = (i, j) => j * (NX + 1) + i, C = [], cs = Math.cos(dreh), sn = -Math.sin(dreh);
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) {const k = I(i, j) * 3; P[k] = i * dx * cs * 0.96; P[k + 1] = i * dx * sn + 0.12 * Math.sin(i * 0.25 + seed) * i / NX; P[k + 2] = -j * dz;}
  const add = (a, b, r, c) => C.push([a, b, r, c]);
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) {const a = I(i, j); if (i < NX) add(a, I(i + 1, j), dx, 2e-6); if (j < NY) add(a, I(i, j + 1), dz, 2e-6); if (i < NX && j < NY) {const d = Math.hypot(dx, dz); add(a, I(i + 1, j + 1), d, 4e-5); add(I(i + 1, j), I(i, j + 1), d, 4e-5);} if (i < NX - 1) add(a, I(i + 2, j), 2 * dx, 2.5e-3); if (j < NY - 1) add(a, I(i, j + 2), 2 * dz, 2.5e-3); if (i < NX - 4) add(a, I(i + 5, j), 5 * dx, 6e-3); if (j < NY - 4) add(a, I(i, j + 5), 5 * dz, 6e-3);}
  // Einfärben der Reihenfolge: vorwärts und rückwärts im Wechsel, damit nichts zur Seite zieht
  const CA = Int32Array.from(C.map(c => c[0] * 3)), CB = Int32Array.from(C.map(c => c[1] * 3)), CR = Float64Array.from(C.map(c => c[2])), CC = Float64Array.from(C.map(c => c[3])), nc = C.length;
  const fl = 0.19, tr = 0.34, area = dx * dz, m = tr * area, im = 1 / m, g = 9.81 * fl / tr, OUT = [], ein = 5, alle = Math.round((ein + dauer) * FPS), Ws = 0.62;
  const W3 = new Float64Array(n * 3); const hoch = fahrt?.hoch; let zAlt = fahrt ? hoch(-9) : 0, vorlauf = fahrt ? Math.round(fahrt.vor * FPS) : 15;
  for (let f = 0; f <= alle; f++) {
    for (let q = 0; q < SUB; q++) {const t = (f + q / SUB) / FPS - ein, zt = fahrt ? hoch(t) : 0, vz = (zt - zAlt) / dt; zAlt = zt;      // gerechnet wird im mitfahrenden Bezug: Fahrt nach unten = Luft von unten, Beschleunigung als Trägheit
      const G = 1 + 0.16 * ns(t * 0.55, seed * 7.1, 3.3), Wx = wind * G;
      for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) {const v = I(i, j), k = v * 3; if (i === 0) continue;
        const l = I(i - 1, j) * 3, r = I(Math.min(NX, i + 1), j) * 3, o = I(i, Math.max(0, j - 1)) * 3, u = I(i, Math.min(NY, j + 1)) * 3;
        const ax = P[r] - P[l], ay = P[r + 1] - P[l + 1], az = P[r + 2] - P[l + 2], bx = P[u] - P[o], by = P[u + 1] - P[o + 1], bz = P[u + 2] - P[o + 2];
        let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
        if (q % 5 === 0) {const x = P[k] * cs + P[k + 1] * sn, z = P[k + 2] + zt * 0.5, tw = t + 40 + seed * 11, a1 = ns((x - wind * 0.72 * tw) * Ws * 1.15, z * Ws * 0.8 + seed * 3, tw * 0.45), a2 = ns((x - wind * 0.8 * tw) * Ws * 2.6, z * Ws * 1.7 + 9, tw * 0.8 + seed), a3 = ns((x - wind * 0.72 * tw) * Ws, z * Ws + 31, tw * 0.5);
        W3[k] = Wx + 0.7 * a3; W3[k + 1] = 3.3 * a1 + 0.35 * a2; W3[k + 2] = 0.8 * a3;} const wx = W3[k], wy = W3[k + 1], wz = W3[k + 2] - vz, rx = wx * cs - wy * sn - U[k], ry = wx * sn + wy * cs - U[k + 1], rz = wz - U[k + 2];
        const dn = nx * rx + ny * ry + nz * rz, w = Math.hypot(rx, ry, rz), p = 0.5 * RHO * 1.25 * dn * w * area, tg = 0.5 * RHO * 0.035 * w * area; const rand = (j === 0 || j === NY ? 0.5 : 1) * (i === NX ? 0.5 : 1);
        U[k] += dt * im * rand * (nx * p + (rx - dn * nx) * tg) / rand; U[k + 1] += dt * im * (ny * p + (ry - dn * ny) * tg); U[k + 2] += dt * (im * (nz * p + (rz - dn * nz) * tg) - g);
        const da = 1 - 0.35 * dt; U[k] *= da; U[k + 1] *= da; U[k + 2] *= da;}
      Q.set(P); for (let k = 0; k < n * 3; k++) P[k] += U[k] * dt;
      for (let j = 0; j <= NY; j++) {const k = I(0, j) * 3; P[k] = 0.02 * Math.sin(Math.PI * j / NY); P[k + 1] = 0; P[k + 2] = -j * dz * 0.985;}
      if (fahrt) {const bu = fahrt.arm(t), bx = ARM.x - 0.114, bz = ARM.z - zt; for (let j = 0; j <= NY; j++) {const w = Math.max(bu, w3(1.62, 1.12, zt - j * dz)); if (w < 1e-4) continue; for (let i = 0; i <= NX; i++) {const k = I(i, j) * 3, f = FALTE[I(i, j)], c = i ? 0.085 * w * w : w; P[k] += (bx + f[0] - P[k]) * c; P[k + 1] += (ARM.y + f[1] - P[k + 1]) * c; P[k + 2] += (bz + f[2] - P[k + 2]) * c;}}}
      const vor = q % 2, it = dt * dt;
      for (let c = 0; c < nc; c++) {const e = vor ? c : nc - 1 - c, a = CA[e], b = CB[e], wa = a % ((NX + 1) * 3) === 0 ? 0 : im, wb = b % ((NX + 1) * 3) === 0 ? 0 : im, sw = wa + wb; if (!sw) continue; const X = P[b] - P[a], Y = P[b + 1] - P[a + 1], Z = P[b + 2] - P[a + 2], d = Math.hypot(X, Y, Z), lang = d >= CR[e], k = (CC[e] > 1e-3 ? CC[e] : lang ? CC[e] : 3e-4) / it; if (CC[e] > 1e-3 && lang) continue; const la = (d - CR[e]) / d / (sw + k); P[a] += X * la * wa; P[a + 1] += Y * la * wa; P[a + 2] += Z * la * wa; P[b] -= X * la * wb; P[b + 1] -= Y * la * wb; P[b + 2] -= Z * la * wb;}
      if (fahrt) for (let v = 0; v < n; v++) if (v % (NX + 1) && P[v * 3 + 2] + zt < 0.42) P[v * 3 + 2] = 0.42 - zt;
      for (let k = 0; k < n * 3; k++) U[k] = (P[k] - Q[k]) / dt;
      if (fahrt) {const bu = fahrt.arm(t); for (let j = 0; j <= NY; j++) {const w = Math.max(bu, w3(1.62, 1.12, zt - j * dz)), d = 1 - 0.30 * w; for (let k = I(0, j) * 3, e = k + (NX + 1) * 3; k < e; k++) U[k] = Math.max(-26, Math.min(26, U[k] * d));}}}
    if (f >= ein * FPS - vorlauf) {const G = P.slice(); for (let d = 0; d < 2; d++) {const E = G.slice(); for (let j = 0; j <= NY; j++) for (let i = 1; i <= NX; i++) {const k = I(i, j) * 3, l = I(i - 1, j) * 3, r = I(Math.min(NX, i + 1), j) * 3, o = I(i, Math.max(0, j - 1)) * 3, u = I(i, Math.min(NY, j + 1)) * 3; for (let c = 0; c < 3; c++) {const x = i < NX ? (E[l + c] + E[r + c]) / 2 : E[k + c], z = j && j < NY ? (E[o + c] + E[u + c]) / 2 : E[k + c]; G[k + c] = E[k + c] * 0.4 + x * 0.3 + z * 0.3;}}} OUT.push(Int16Array.from(G, v => Math.max(-32767, Math.min(32767, Math.round(v * 8000)))));}}
  let xm = 0, zm = 0, ym = 0; for (const o of OUT) {xm = Math.max(xm, o[(NX) * 3] / 8000); for (let k = 0; k < n * 3; k += 3) {zm = Math.min(zm, o[k + 2] / 8000); ym = Math.max(ym, Math.abs(o[k + 1]) / 8000);}} console.log('Fassung', seed, 'Bilder', OUT.length, 'weiteste Ecke x', xm.toFixed(2), 'tiefster Punkt', zm.toFixed(2), 'Ausschlag', ym.toFixed(2)); return OUT;}
// Stück E und H: Einholen und Hissen Hand über Hand, danach drei Fassungen wehender Stoff, aus denen die Seite nahtlose Runden macht. „nurEH“ rechnet nur E und H neu und übernimmt den Rest
const t0 = Date.now(), W = +(process.argv[2] || 5.7), nurEH = process.argv.includes('nurEH'), ZIEL = new URL('./stoff.bin', import.meta.url), alt = nurEH ? fs.readFileSync(ZIEL) : null;
const E = rechne(1, EIN.dauer + EIN.nach, W, 0.16, {hoch: hochEin, arm: armEin, vor: EIN.vor}), H = rechne(5, HIS.dauer + HIS.nach, W, 0.16, {hoch: hochHis, arm: armHis, vor: HIS.vor});
const rest = nurEH ? [alt.subarray(alt.length - 3 * RUNDE * n * 6)] : [2, 3, 4].map(k => rechne(k, 12, W * (0.95 + 0.05 * (k % 3)), 0.16, null).slice(0, RUNDE)).flat().map(a => Buffer.from(a.buffer));
fs.writeFileSync(ZIEL, Buffer.concat([...[...E, ...H].map(a => Buffer.from(a.buffer)), ...rest])); console.log('Bilder E', E.length, 'H', H.length, (Date.now() - t0) / 1000, 's');
