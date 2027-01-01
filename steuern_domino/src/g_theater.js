// Stadttheater: Säulenfront mit Giebel auf roten Steinen, dahinter der Saal mit Sitzreihen, Kronleuchter und Bühne.
// Fall: Die roten Steine unter den Säulen fliegen heraus, die Front kippt nach vorn. Später gehen die roten Ecksteine des Saals, die Wände klappen auf und das Dach fällt flach hinein.
import {Haus} from './haus.js'; import {ROT} from './plan.js'; import * as D from './detail.js';
const C = '#f1e9da', C2 = '#e6dac4', W = '#fbf7ee', K = '#79ad9b', K2 = '#8bbcab', K3 = '#6a9d8c', P = '#6d3f66', P2 = '#7d4b75', HO = '#d9b07c', G = '#d9b45a', DK = '#3c444d', Z = 0.66, YF = -1.35, PI = Math.PI;
const LAMPE = {farbe: '#ffe6b0', mat: 'licht', glut: 0.8}, GOLD = {farbe: G, mat: 'metall'}, EURO = {text: '€', farbe: '#fff6ea', gross: 0.95};
export function bauen() {
  const h = new Haus('theater'); h.dauer = 9.6;
  // ---------- Stufen, Boden, Kandelaber ----------
  [[17.2, 0.22, -3.3], [16.4, 0.44, -2.8], [15.6, 0.66, -2.3]].forEach(([b, z, y], i) => {const k = h.stein('box', [b, 10.6 - y, 0.22], [0, (10.6 + y) / 2, z - 0.22], {farbe: i % 2 ? C2 : C, mat: 'stein', fest: true}), F = D.flaeche(h, k, 'v', [0, y, z - 0.22]);
    F.box(0, 0.16, b, 0.055, 0.03, {farbe: W}); for (let j = 1; j < 12; j++) F.box(-b / 2 + b * j / 12, 0.01, 0.02, 0.15, 0.006, {farbe: '#cbbda3', rund: 0.002});});
  const bo = h.stein('box', [15.2, 12.6, 0.02], [0, 4.15, Z - 0.012], {farbe: '#dcc8a4', mat: 'holz', fest: true, rund: 0.004}); for (let i = 0; i < 24; i++) h.deko(bo, 'box', [0.02, 9.0, 0.006], [-7.4 + i * 0.64, 5.8, Z + 0.006], {farbe: '#b99a68', rund: 0.002});
  for (const s of [-1, 1]) {const x = s * 8.16, y = -2.55, k = h.stein('box', [0.9, 0.9, 1.0], [x, y, 0.44], {farbe: C2, fest: true}); h.deko(k, 'box', [1.04, 1.04, 0.12], [x, y, 1.42], {farbe: W}); h.deko(k, 'zyl', [0.16, 0.16, 1.4], [x, y, 1.5], {farbe: DK});
    for (const [a, b, c] of [[0, 0, 0.45], [-0.36, 0, 0], [0.36, 0, 0], [0, -0.36, 0], [0, 0.36, 0]]) {h.deko(k, 'kugel', [0.32, 0.32, 0.32], [x + a, y + b, 2.6 + c], LAMPE); if (a || b) h.deko(k, 'box', [Math.abs(a) + 0.05, Math.abs(b) + 0.05, 0.05], [x + a / 2, y + b / 2, 2.52], {farbe: DK});}}
  // ---------- Front: rote Steine, Säulen mit Kanneluren, Gebälk mit Zahnschnitt, Giebel ----------
  for (let i = 0; i < 6; i++) {const x = -6.5 + i * 2.6, q = h.stein('box', [1.15, 1.15, 0.9], [x, YF, Z], {farbe: ROT, g: 'rot', zug: {v: [x * 0.12, -9 - (i % 2) * 2, 1.2], dauer: 0.2}, w: [6, 0, 2 * Math.sign(x)]});
    for (const [s, dx, dy] of [['v', 0, -0.575], ['l', -0.575, 0], ['r', 0.575, 0], ['h', 0, 0.575]]) D.flaeche(h, q, s, [x + dx, YF + dy, Z]).schild(0, 0.45, 0.62, 0.62, EURO, 0.012);
    const s = h.stein('zyl', [0.8, 0.8, 4.1], [x, YF, Z + 0.9], {farbe: C, g: 'front', rund: 0.05}); for (const [z, d, t] of [[0, 1.12, 0.14], [0.14, 1.0, 0.1], [0.24, 0.92, 0.07], [3.5, 0.9, 0.07], [3.62, 0.96, 0.08], [3.72, 1.06, 0.12]]) h.deko(s, 'zyl', [d, d, t], [x, YF, Z + 0.9 + z], {farbe: z < 1 ? C2 : W});
    h.deko(s, 'box', [1.2, 1.2, 0.24], [x, YF, Z + 4.76], {farbe: W}); for (const a of [-1, 1]) for (const b of [-1, 1]) h.deko(s, 'zyl', [0.3, 0.3, 0.2], [x + a * 0.47, YF + b * 0.52, Z + 4.56], {farbe: W, dreh: [PI / 2, 0, 0]});
    for (let j = 0; j < 18; j++) {const w = j / 18 * 2 * PI; h.deko(s, 'box', [0.045, 0.075, 3.1], [x + Math.cos(w) * 0.4, YF + Math.sin(w) * 0.4, Z + 1.24], {farbe: W, dreh: [0, 0, w - PI / 2], rund: 0.018});}}
  const b = h.stein('box', [15.6, 1.5, 1.15], [0, YF, Z + 5], {farbe: C, g: 'front'}), Fb = D.flaeche(h, b, 'v', [0, YF - 0.75, Z + 5]); Fb.box(0, 0.02, 15.6, 0.16, 0.05, {farbe: W}); Fb.box(0, 0.2, 15.6, 0.06, 0.03, {farbe: W});
  Fb.schild(0, 0.6, 11.6, 0.72, {text: 'STADTTHEATER', farbe: '#8a6a2c', sperr: 0.16, gross: 0.8}, 0.03); D.zahnschnitt(Fb, 0, 0.94, 15.5, {farbe: W});
  for (const s of [-1, 1]) {Fb.rund(s * 6.6, 0.58, 0.5, 0.06, GOLD); Fb.rund(s * 6.6, 0.58, 0.3, 0.09, {farbe: W}); const Fs = D.flaeche(h, b, s < 0 ? 'l' : 'r', [s * 7.8, YF, Z + 5]); Fs.box(0, 0.02, 1.5, 0.16, 0.05, {farbe: W}); D.zahnschnitt(Fs, 0, 0.94, 1.4, {farbe: W});}
  const g = h.stein('box', [15.9, 1.8, 0.28], [0, YF, Z + 6.15], {farbe: W, g: 'front'}); D.gesims(D.flaeche(h, g, 'v', [0, YF - 0.9, Z + 6.17]), 0, 0, 15.9, {farbe: W, t: 0.06, h: 0.08});
  const d = h.verbund([['prisma', [1.5, 15.2, 2.7], [0, YF, Z + 6.43], {dreh: [0, 0, PI / 2]}]], {farbe: C, g: 'front'}), a = Math.atan2(2.7, 7.6), l = Math.hypot(2.7, 7.6);
  for (const s of [-1, 1]) {for (const [e, t, bb, f] of [[0.09, 0.2, 2.0, W], [0.25, 0.12, 2.2, K]]) h.deko(d, 'box', [l + 0.2, bb, t], [s * (3.8 + Math.sin(a) * e), YF, Z + 6.43 + 1.35 + Math.cos(a) * e - t / 2], {farbe: f, dreh: [0, s * a, 0]});
    for (let j = 1; j < 19; j++) {const u = j / 20; h.deko(d, 'box', [0.16, 0.12, 0.15], [s * 7.6 * (1 - u), YF - 0.8, Z + 6.43 + 2.7 * u - 0.24], {farbe: W, dreh: [0, s * a, 0]});}
    h.deko(d, 'box', [0.6, 0.7, 0.4], [s * 7.2, YF, Z + 6.6], {farbe: W}); h.deko(d, 'kugel', [0.5, 0.5, 0.5], [s * 7.2, YF, Z + 6.98], GOLD);}
  const Fg = D.flaeche(h, d, 'v', [0, YF - 0.75, Z + 6.43]); Fg.rund(0, 1.05, 1.62, 0.1, GOLD); Fg.rund(0, 1.05, 1.42, 0.13, {farbe: K3}); Fg.schild(0, 1.05, 1.2, 1.2, {malen: masken}, 0.136);
  for (const s of [-1, 1]) for (let j = 0; j < 11; j++) for (const q of [-1, 1]) {const u = 1.1 + j * 0.3; Fg.box(s * u, 0.42 + 0.05 * j * (1 - j / 14) + q * 0.09 - 0.05, 0.26, 0.1, 0.06, {farbe: K, dreh: [0, s * (0.1 + q * -0.55), 0], rund: 0.028});}      // Lorbeerzweige
  h.deko(d, 'box', [0.8, 0.8, 0.5], [0, YF, Z + 9.1], {farbe: W}); h.deko(d, 'kegel', [0.5, 0.5, 0.9], [0, YF, Z + 9.6], GOLD); h.deko(d, 'kugel', [0.42, 0.42, 0.42], [0, YF, Z + 10.35], GOLD);
  // ---------- Saal: Wände aus großen Klötzen mit Fenstern, rote Ecksteine ----------
  for (const s of [-1, 1]) {const aus = s < 0 ? 'l' : 'r', ein = s < 0 ? 'r' : 'l';
    for (const [y, v] of [[1.3, -3], [8.9, 2]]) {const q = h.stein('box', [0.95, 0.95, 1.45], [s * 7.0, y, Z], {farbe: ROT, g: 'rot2', zug: {v: [s * 9, v, 0.8], dauer: 0.2}}); D.flaeche(h, q, aus, [s * 7.475, y, Z]).schild(0, 0.72, 0.8, 0.8, EURO, 0.012); if (y < 2) D.flaeche(h, q, 'v', [s * 7, y - 0.475, Z]).schild(0, 0.72, 0.8, 0.8, EURO, 0.012);}
    for (let r = 0; r < 4; r++) {const z = Z + r * 1.45;
      if (r) for (const y of [1.3, 8.9]) {const k = h.stein('box', [0.95, 0.95, 1.45], [s * 7.0, y, z], {farbe: C2, g: 'saal'}), F = [D.flaeche(h, k, aus, [s * 7.475, y, z])]; if (y < 2) F.push(D.flaeche(h, k, 'v', [s * 7, y - 0.475, z])); for (const f of F) {f.box(0, 0.08, 0.7, 1.28, 0.05, {farbe: W}); f.box(0, 0.2, 0.44, 1.04, 0.075, {farbe: C2});}}
      for (let j = 0; j < 3; j++) {const y = 2.9 + j * 2.21, k = h.stein('box', [0.7, 2.2, 1.45], [s * 7.0, y, z], {farbe: (r + j) % 2 ? C : '#efe3cf', g: 'saal'}), F = D.flaeche(h, k, aus, [s * 7.35, y, z]), I = D.flaeche(h, k, ein, [s * 6.65, y, z]);
        if (r === 0) {F.box(0, 0, 2.2, 0.4, 0.09, {farbe: '#cdbfa5'}); F.box(0, 0.4, 2.2, 0.08, 0.13, {farbe: W}); if (j === 1) D.plakat(F, 0, 0.52, 0.9, 0.76, {malen: plakat(0)}); else D.fugen(F, 0, 0.5, 2.18, 0.94, {reihen: 3, spalten: 3});}
        if (r === 1 || r === 2) D.fenster(F, 0, r === 1 ? 0.24 : 0.16, 1.05, 1.0, {sprossen: [2, 2], licht: (r + j) % 3 === 0, kasten: r === 1, vorhang: P2});
        if (r === 3) {D.zahnschnitt(F, 0, 0.86, 2.2, {farbe: W}); D.gesims(F, 0, 1.06, 2.2, {farbe: W, stufen: 4, t: 0.07}); F.rund(0, 0.44, 0.62, 0.05, {farbe: W}); F.rund(0, 0.44, 0.46, 0.07, {farbe: '#4e6a7c', mat: 'glas'});}
        I.box(0, 0.02, 2.2, 0.06, 0.03, {farbe: G}); if (r < 2) {I.box(0, 0.12, 1.9, 1.2, 0.03, {farbe: P2, mat: 'matt'}); I.box(0, 0.24, 1.6, 0.96, 0.045, {farbe: P, mat: 'matt'}); if (r === 1) D.lampe(I, 0, 0.7, {farbe: G});}
        if (r === 2) {I.box(0, 0.1, 2.0, 0.55, 0.55, {farbe: W}); I.box(0, 0.62, 2.06, 0.08, 0.62, {farbe: G}); for (const u of [-0.6, 0, 0.6]) I.rund(u, 0.38, 0.28, 0.03, GOLD, 0.55);}}}}
  for (let r = 0; r < 4; r++) for (let j = 0; j < 5; j++) h.stein('box', [2.58, 0.7, 1.45], [-5.2 + j * 2.6, 9.0, Z + r * 1.45], {farbe: (r + j) % 2 ? C : C2, g: 'saal'});
  // Dach: Kupferbahnen mit Stehfalzen, Oberlichter, Lüfter
  for (let j = 0; j < 4; j++) {const y = 1.9 + j * 2.37, z = Z + 6.14, k = h.stein('box', [15.2, 2.35, 0.34], [0, y, Z + 5.8], {farbe: K, g: 'dach', leicht: 0.6});
    for (let i = 0; i < 26; i++) h.deko(k, 'box', [0.06, 2.35, 0.09], [-7.4 + i * 0.592, y, z - 0.01], {farbe: i % 2 ? K2 : K3, rund: 0.015}); for (let i = 0; i < 13; i++) h.deko(k, 'box', [0.52, 2.3, 0.02], [-7.1 + i * 1.184, y, z - 0.005], {farbe: i % 3 ? K2 : K3, rund: 0.004}); for (const s of [-1, 1]) h.deko(k, 'box', [0.24, 2.35, 0.2], [s * 7.68, y, Z + 5.86], {farbe: K3});
    if (j === 0 || j === 2) for (const x of [-4.4, 0, 4.4]) {h.deko(k, 'box', [1.5, 1.1, 0.3], [x, y, z], {farbe: W}); h.deko(k, 'box', [1.3, 0.9, 0.06], [x, y, z + 0.28], {farbe: '#4e6a7c', mat: 'glas'}); h.deko(k, 'box', [0.06, 0.94, 0.09], [x, y, z + 0.28], {farbe: W}); h.deko(k, 'box', [1.34, 0.06, 0.1], [x, y, z + 0.28], {farbe: W});}
    if (j === 1) for (const x of [-2.4, 2.4, 5.8]) {h.deko(k, 'zyl', [0.5, 0.5, 0.6], [x, y, z], {farbe: '#c9d2d0', mat: 'metall', rauh: 0.5}); h.deko(k, 'zyl', [0.74, 0.74, 0.12], [x, y, z + 0.6], {farbe: '#c9d2d0', mat: 'metall', rauh: 0.5});}}
  // ---------- Bühne: Dielen, Kulisse, Vorhangfalten, Rampenlichter ----------
  const bu = h.stein('box', [12.4, 2.6, 0.7], [0, 7.2, Z], {farbe: HO, mat: 'holz', fest: true}), Fv = D.flaeche(h, bu, 'v', [0, 5.9, Z]); for (let i = 0; i < 20; i++) h.deko(bu, 'box', [0.025, 2.6, 0.012], [-6 + i * 0.632, 7.2, Z + 0.695], {farbe: '#a87f4c', rund: 0.003}); Fv.box(0, 0.56, 12.4, 0.12, 0.08, {farbe: G});
  for (let i = 0; i < 9; i++) {Fv.box(-5.6 + i * 1.4, 0.08, 1.2, 0.42, 0.04, {farbe: '#c4965c', mat: 'holz'}); h.deko(bu, 'kugel', [0.3, 0.2, 0.26], [-5.2 + i * 1.3, 6.05, Z + 0.62], {...LAMPE, glut: 0.9});}
  const ku = h.stein('box', [9.6, 0.14, 4.4], [0, 8.4, Z + 0.7], {farbe: '#31506b', fest: true}); D.flaeche(h, ku, 'v', [0, 8.33, Z + 0.7]).schild(0, 2.2, 9.5, 4.3, {malen: kulisse}, 0.012); for (const [x, f, s] of [[-2.7, '#4f7f5c', 1.5], [-1.7, '#5f9168', 1.15], [2.9, '#4f7f5c', 1.35]]) h.deko(bu, 'kegel', [s, s * 0.3, s * 1.7], [x, 7.9, Z + 0.7], {farbe: f, mat: 'matt'});
  for (const s of [-1, 1]) {const k = h.stein('box', [2.2, 0.2, 3.9], [s * 5.0, 6.5, Z + 0.7], {farbe: P, g: 'vorhang'}); for (let i = 0; i < 8; i++) h.deko(k, 'zyl', [0.34, 0.34, 3.86], [s * 5.0 - 0.98 + i * 0.28, 6.42, Z + 0.72], {farbe: i % 2 ? P : P2, mat: 'matt'}); h.deko(k, 'box', [2.3, 0.44, 0.12], [s * 5.0, 6.46, Z + 1.9], {farbe: G});}
  const q = h.stein('box', [12.4, 0.3, 0.9], [0, 6.5, Z + 4.6], {farbe: P, g: 'vorhang'}); for (let i = 0; i < 22; i++) h.deko(q, 'zyl', [0.6, 0.6, i % 2 ? 0.86 : 0.98], [-5.9 + i * 0.562, 6.46, Z + (i % 2 ? 4.55 : 4.46)], {farbe: i % 2 ? P : P2, mat: 'matt'}); h.deko(q, 'box', [12.4, 0.7, 0.1], [0, 6.44, Z + 5.42], {farbe: G});
  // ---------- Sitzreihen, Mittelgang ----------
  const gang = h.stein('box', [1.1, 5.0, 0.03], [0, 3.35, Z], {farbe: P, mat: 'matt', fest: true, rund: 0.01}); for (const s of [-1, 1]) h.deko(gang, 'box', [0.06, 5.0, 0.035], [s * 0.48, 3.35, Z], {farbe: G, rund: 0.01});
  for (let r = 0; r < 4; r++) for (let i = 0; i < 8; i++) {const s = i < 4 ? -1 : 1, x = s * (1.15 + (i % 4) * 1.12), y = 1.6 + r * 1.12, k = h.stein('box', [0.86, 0.66, 0.2], [x, y, Z + 0.3], {farbe: '#94608c', fest: true, rund: 0.07});
    h.deko(k, 'box', [0.86, 0.18, 0.9], [x, y - 0.32, Z + 0.32], {farbe: '#8a5583', rund: 0.07}); h.deko(k, 'box', [0.6, 0.05, 0.56], [x, y - 0.42, Z + 0.52], {farbe: '#a06c98', rund: 0.02}); h.deko(k, 'box', [0.5, 0.4, 0.3], [x, y, Z], {farbe: DK}); for (const e of [-1, 1]) h.deko(k, 'box', [0.1, 0.6, 0.1], [x + e * 0.47, y, Z + 0.62], {farbe: HO, mat: 'holz'});}
  // ---------- Kronleuchter ----------
  const kl = h.stein('zyl', [2.3, 2.3, 0.1], [0, 3.6, Z + 4.2], {...GOLD, g: 'leuchter'}); h.deko(kl, 'zyl', [0.07, 0.07, 1.4], [0, 3.6, Z + 4.35], GOLD); h.deko(kl, 'zyl', [1.3, 1.3, 0.1], [0, 3.6, Z + 4.7], GOLD);
  for (let i = 0; i < 20; i++) {const o = i < 12, r = o ? 1.12 : 0.62, w = (o ? i / 12 : (i - 12) / 8) * 2 * PI; h.deko(kl, 'kugel', [0.24, 0.24, 0.3], [Math.cos(w) * r, 3.6 + Math.sin(w) * r, Z + (o ? 4.28 : 4.78)], {farbe: '#ffe9bd', mat: 'licht', glut: 1.2});}
  // ---------- Vorplatz ----------
  D.saeule(h, -10.6, -2.6, 0, [{malen: plakat(1)}, {malen: plakat(2)}]); for (const s of [-1, 1]) D.kuebel(h, s * 9.8, -0.6, 0); D.rad(h, -10.4, 2.4, 0, {laengs: 'y'}); D.rad(h, -10.4, 4.4, 0, {laengs: 'y', farbe: '#e9b949'}); D.bank(h, -10.9, 7, 0, {dreh: -PI / 2});
  h.frei = k => k.fest ? Infinity : k.g === 'rot' ? 0 : k.g === 'front' ? 0.16 : k.g === 'rot2' ? 3.5 : k.g === 'saal' || k.g === 'dach' ? 3.66 : k.g === 'leuchter' ? 3.6 : k.g === 'vorhang' ? 3.9 : Infinity;
  h.K.forEach(k => {if (k.g === 'front') {k.w = [0.42, 0, 0]; k.v = [0, -0.42 * (k.p[2] - 1.5), 0];} if (k.g === 'saal') {const s = Math.sign(k.p[0]), n = 0.62; if (Math.abs(k.p[0]) > 6) {k.v = [s * n * (k.p[2] - 0.6), 0, 0]; k.w = [0, s * n, 0];} else {k.v = [0, n * (k.p[2] - 0.6), 0]; k.w = [-n, 0, 0];}}});
  return h;
}
// ---------- gemalte Flächen (nur im Browser aufgerufen) ----------
function masken(g, w, h) {
  const m = (x, y, r, froh, f) => {g.save(); g.translate(x, y); g.rotate(froh ? -0.16 : 0.18); g.fillStyle = f; g.beginPath(); g.moveTo(-r, -r * 0.8); g.quadraticCurveTo(0, -r * 1.25, r, -r * 0.8); g.quadraticCurveTo(r * 1.05, r * 0.7, 0, r * 1.25); g.quadraticCurveTo(-r * 1.05, r * 0.7, -r, -r * 0.8); g.fill();
    g.strokeStyle = '#4b6f62'; g.lineWidth = r * 0.17; g.lineCap = 'round'; for (const s of [-1, 1]) {g.beginPath(); g.arc(s * r * 0.42, -r * 0.2, r * 0.2, froh ? PI : 0, froh ? 2 * PI : PI); g.stroke();} g.beginPath(); if (froh) g.arc(0, r * 0.2, r * 0.45, 0.15 * PI, 0.85 * PI); else g.arc(0, r * 0.85, r * 0.45, 1.15 * PI, 1.85 * PI); g.stroke(); g.restore();};
  m(w * 0.66, h * 0.56, w * 0.21, false, '#e9dcc0'); m(w * 0.36, h * 0.44, w * 0.22, true, '#fffaf0');}
function kulisse(g, w, h) {
  const v = g.createLinearGradient(0, 0, 0, h); v.addColorStop(0, '#1f3b57'); v.addColorStop(0.7, '#6f8fae'); v.addColorStop(1, '#f0cfa0'); g.fillStyle = v; g.fillRect(0, 0, w, h); g.fillStyle = '#fff3cf'; g.beginPath(); g.arc(w * 0.68, h * 0.3, h * 0.13, 0, 7); g.fill();
  g.fillStyle = 'rgba(255,255,255,.8)'; for (let i = 0; i < 40; i++) {g.beginPath(); g.arc((i * 0.6180339 % 1) * w, (i * 0.3819 % 1) * h * 0.5, 2 + i % 3, 0, 7); g.fill();}
  for (const [y, f, k] of [[0.62, '#4d6f8c', 3], [0.76, '#3c5f73', 4.4], [0.88, '#35594f', 6]]) {g.fillStyle = f; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= 60; x++) g.lineTo(w * x / 60, h * (y - 0.09 * Math.abs(Math.sin(x / 60 * k * 3.1 + y * 9)) - 0.03 * Math.sin(x * 0.7))); g.lineTo(w, h); g.fill();}}
const plakat = n => (g, w, h) => {const [f, t1, t2, a] = [['#e9b949', 'FAUST', 'Heute 19:30', '#5b3a52'], ['#6d3f66', 'HAMLET', 'Premiere', '#f6e6c8'], ['#3f6fa3', 'OPER', 'Samstag 20 Uhr', '#fff6ea']][n]; g.fillStyle = f; g.fillRect(0, 0, w, h); g.fillStyle = a; g.beginPath(); g.arc(w / 2, h * 0.34, w * 0.27, 0, 7); g.fill();
  g.textAlign = 'center'; g.font = `800 ${w * 0.23}px "Inter Tight"`; g.fillText(t1, w / 2, h * 0.76); g.font = `600 ${w * 0.1}px Poppins`; g.fillText(t2, w / 2, h * 0.88);};
