// Zierteile für die Bauklotz-Häuser. Alles ist reine Optik (h.deko) und fällt mit seinem Klotz mit.
//   const F = flaeche(h, k, 'v', [x, y, z])      Wandfläche des Klotzes k: 'v' vorn (−y), 'h' hinten, 'l' links (−x), 'r' rechts; [x, y, z] = Punkt auf der Oberfläche, u läuft von außen gesehen nach rechts, v nach oben, n nach außen
//   F.box(u, v, breite, höhe, tiefe, opt, n0 = 0)   Kästchen, u = Mitte, v = Unterkante, steht um tiefe vor (n0 = Abstand der Rückseite von der Wand)      F.rund(u, v, durchmesser, tiefe, opt, n0)   Scheibe, v = Mitte      F.schild(u, v, b, h, was, n, opt)   v = Mitte
//   fenster(F, u, v, b, h, {sprossen: [2, 3], licht, kasten, laden, bogen, rahmen, glas, vorhang})      tuer(F, u, v, b, h, {farbe, fluegel, oberlicht})      gesims(F, u, v, b, {farbe, stufen})      zahnschnitt(F, u, v, b, {farbe})
//   quader(F, u, v, höhe, {farbe})  Eckquader · fugen(F, u, v, b, h, {reihen, spalten})  Fugenlinien · regenrohr(F, u, v, h) · lampe(F, u, v) · gitter, plakat
//   schindeln(h, k, {x, l, von: [y, z], bis: [y, z], reihen, farbe, farbe2})  Schindelreihen auf einer Dachschräge (First längs x), von Traufe bis First
//   Dinge auf dem Vorplatz (eigene kleine Körper): kuebel, laterne, bank, poller, rad, saeule (Litfaßsäule), fahne, baeumchen (h, x, y, z, opt)
const zufall = i => {const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x);};
export function flaeche(h, k, seite, ort) {
  const [[ux, uy], [nx, ny]] = {v: [[1, 0], [0, -1]], h: [[-1, 0], [0, 1]], l: [[0, -1], [-1, 0]], r: [[0, 1], [1, 0]]}[seite], quer = seite === 'l' || seite === 'r', P = (u, v, n) => [ort[0] + ux * u + nx * n, ort[1] + uy * u + ny * n, ort[2] + v];
  return {h, k, seite, ort, P,
    box: (u, v, b, hh, t, o = {}, n0 = 0) => h.deko(k, 'box', quer ? [t, b, hh] : [b, t, hh], P(u, v, n0 + t / 2), {rund: Math.min(0.02, b / 5, hh / 5, t / 3), ...o}),
    rund: (u, v, d, t, o = {}, n0 = 0) => h.deko(k, 'zyl', [d, d, t], P(u, v - t / 2, n0 + t / 2), {rund: Math.min(0.03, t / 3), dreh: quer ? [0, Math.PI / 2, 0] : [Math.PI / 2, 0, 0], ...o}),
    kugel: (u, v, d, n, o = {}) => h.deko(k, 'kugel', [d, d, d], P(u, v - d / 2, n), o),
    stab: (u, v, d, hh, n, o = {}) => h.deko(k, 'zyl', [d, d, hh], P(u, v, n), {rund: Math.min(0.02, d / 4), ...o}),
    schild: (u, v, b, hh, was, n = 0.03, o = {}) => h.schild(k, was, [b, hh], P(u, v, n), {dreh: [0, 0, {v: 0, h: Math.PI, l: -Math.PI / 2, r: Math.PI / 2}[seite]], ...o})};
}
let ZN = 0;
export function fenster(F, u, v, b, hh, {sprossen = [2, 2], licht = false, kasten = false, laden = null, bogen = false, rahmen = '#fbf7ee', glas = '#4e6a7c', vorhang = null, bank = true, sturz = true, laibung = '#d9cdb6'} = {}) {
  const n = ZN++, r = Math.min(0.1, b * 0.09), T = 0.07, G = licht ? {farbe: '#ffd58a', mat: 'licht', glut: 0.55} : {farbe: glas, mat: 'glas'};
  F.box(u, v, b, hh, 0.03, {...G, rund: 0.005});
  if (vorhang) for (const s of [-1, 1]) F.box(u + s * (b / 2 - r - b * 0.11), v + r, b * 0.2, hh - 2 * r, 0.012, {farbe: vorhang, mat: 'matt', rund: 0.004}, 0.03);
  for (const s of [-1, 1]) F.box(u + s * (b / 2 - r / 2), v, r, hh, T, {farbe: rahmen}); F.box(u, v, b, r, T, {farbe: rahmen}); F.box(u, v + hh - r, b, r, T, {farbe: rahmen});
  for (let i = 1; i < sprossen[0]; i++) F.box(u - b / 2 + b * i / sprossen[0], v + r / 2, r * 0.55, hh - r, T - 0.015, {farbe: rahmen}); for (let i = 1; i < sprossen[1]; i++) F.box(u, v + hh * i / sprossen[1] - r * 0.25, b - r, r * 0.5, T - 0.02, {farbe: rahmen});
  for (const s of [-1, 1]) F.box(u + s * (b / 2 + 0.05), v - 0.02, 0.1, hh + 0.04, 0.045, {farbe: laibung});
  if (sturz) {F.box(u, v + hh, b + 0.28, 0.13, 0.11, {farbe: rahmen}); F.box(u, v + hh + 0.13, b + 0.38, 0.05, 0.16, {farbe: rahmen});}
  if (bogen) F.rund(u, v + hh, b, 0.05, G); if (bank) F.box(u, v - 0.1, b + 0.3, 0.1, 0.17, {farbe: rahmen});
  if (kasten) {F.box(u, v - 0.04, b * 0.92, 0.17, 0.2, {farbe: '#a9784e', mat: 'holz'}, 0.08); const m = Math.max(4, Math.round(b / 0.17)); for (let i = 0; i < m; i++) {const x = u - b * 0.42 + b * 0.84 * (i + 0.5) / m, z = zufall(n * 31 + i); F.kugel(x, v + 0.17 + z * 0.05, 0.17 + z * 0.06, 0.18, {farbe: ['#6f9f5b', '#86b36b'][i % 2], mat: 'matt'}); F.kugel(x + 0.03, v + 0.25 + z * 0.05, 0.09, 0.22, {farbe: ['#f2c14e', '#f7f3ea', '#e59bb4', '#b48ad0'][(n + i) % 4], mat: 'matt'});}}
  if (laden) for (const s of [-1, 1]) {const x = u + s * (b / 2 + 0.1 + b * 0.24); F.box(x, v, b * 0.46, hh, 0.06, {farbe: laden}); for (let i = 0; i < Math.round(hh / 0.16); i++) F.box(x, v + 0.07 + i * 0.16, b * 0.34, 0.07, 0.085, {farbe: laden, rund: 0.01});}
}
export function tuer(F, u, v, b, hh, {farbe = '#7a5a3a', fluegel = 2, oberlicht = true, rahmen = '#fbf7ee', griff = '#d9b45a', glas = false} = {}) {
  const w = b / fluegel, o = oberlicht ? hh * 0.2 : 0, H = hh - o; F.box(u, v, b + 0.3, hh + 0.15, 0.05, {farbe: rahmen}); if (oberlicht) F.box(u, v + H + 0.04, b, o - 0.06, 0.07, {farbe: '#ffd58a', mat: 'licht', glut: 0.5});
  for (let i = 0; i < fluegel; i++) {const x = u - b / 2 + w * (i + 0.5); F.box(x, v, w - 0.03, H - 0.02, 0.1, {farbe, mat: 'holz'});
    if (glas) F.box(x, v + H * 0.35, w * 0.62, H * 0.52, 0.11, {farbe: '#4e6a7c', mat: 'glas'}); else for (const [a, c] of [[0.08, 0.34], [0.47, 0.44]]) {F.box(x, v + H * a, w * 0.66, H * c, 0.12, {farbe, mat: 'holz', rund: 0.02}); F.box(x, v + H * (a + 0.05), w * 0.46, H * (c - 0.1), 0.135, {farbe, mat: 'holz', rund: 0.02});}
    F.stab(x + (i % 2 ? -1 : 1) * w * 0.38, v + H * 0.42, 0.05, 0.3, 0.16, {farbe: griff, mat: 'metall'});}
  F.box(u, v + hh + 0.15, b + 0.5, 0.1, 0.22, {farbe: rahmen});
}
export function gesims(F, u, v, b, {farbe = '#fbf7ee', stufen = 3, t = 0.08, h: hh = 0.09} = {}) {for (let i = 0; i < stufen; i++) F.box(u, v + i * hh, b + i * t * 0.8, hh + 0.004, t * (i + 1), {farbe});}
export function zahnschnitt(F, u, v, b, {farbe = '#fbf7ee', w = 0.16, h: hh = 0.17, t = 0.12} = {}) {const n = Math.floor(b / (w * 1.9)); for (let i = 0; i < n; i++) F.box(u - b / 2 + b * (i + 0.5) / n, v, w, hh, t, {farbe});}
export function quader(F, u, v, hoehe, {farbe = '#dfd1b6', b = 0.55, h: hh = 0.36} = {}) {const n = Math.floor(hoehe / hh); for (let i = 0; i < n; i++) F.box(u, v + i * hh + 0.02, i % 2 ? b : b * 0.68, hh - 0.04, 0.05, {farbe});}
export function fugen(F, u, v, b, hh, {reihen = 4, spalten = 5, farbe = '#cdbfa5'} = {}) {
  for (let i = 1; i < reihen; i++) F.box(u, v + hh * i / reihen, b, 0.022, 0.008, {farbe, rund: 0.002});
  for (let r = 0; r < reihen; r++) for (let i = 1; i <= spalten; i++) {const x = (i - (r % 2 ? 0.5 : 0)) / spalten; if (x > 0.02 && x < 0.98) F.box(u - b / 2 + b * x, v + hh * r / reihen, 0.022, hh / reihen, 0.008, {farbe, rund: 0.002});}}
export function regenrohr(F, u, v, hh, {farbe = '#8fa09a'} = {}) {F.stab(u, v, 0.13, hh, 0.12, {farbe, mat: 'metall', rauh: 0.5}); for (let z = 0.4; z < hh; z += 1.3) F.stab(u, v + z, 0.18, 0.07, 0.12, {farbe, mat: 'metall', rauh: 0.5});}
export function lampe(F, u, v, {farbe = '#3c444d'} = {}) {F.box(u, v - 0.1, 0.12, 0.3, 0.06, {farbe}); F.box(u, v + 0.08, 0.05, 0.05, 0.26, {farbe}); F.stab(u, v - 0.22, 0.2, 0.28, 0.26, {farbe: '#ffe2a8', mat: 'licht', glut: 0.9}); F.stab(u, v + 0.06, 0.26, 0.05, 0.26, {farbe});}
export function gitter(F, u, v, b, hh, {farbe = '#5d6b7a', n = 6} = {}) {F.box(u, v, b, hh, 0.03, {farbe: '#3c444d'}); for (let i = 0; i < n; i++) F.box(u, v + hh * (i + 0.2) / n, b, hh / n * 0.55, 0.06, {farbe});}
export function plakat(F, u, v, b, hh, was, {rahmen = '#5d4630'} = {}) {F.box(u, v, b + 0.14, hh + 0.14, 0.05, {farbe: rahmen, mat: 'holz'}); F.schild(u, v + 0.07 + hh / 2, b, hh, was, 0.056);}
export function schindeln(h, k, {x, l, von, bis, reihen = 9, farbe = '#5d6b7a', farbe2 = '#6b7988', dicke = 0.07, stueck = 0.62}) {
  const dy = bis[0] - von[0], dz = bis[1] - von[1], s = Math.hypot(dy, dz), a = Math.atan2(dz, Math.abs(dy)), vz = Math.sign(dy), n = [-vz * Math.sin(a), Math.cos(a)], m = Math.round(l / stueck);
  for (let r = 0; r < reihen; r++) {const t = (r + 0.5) / reihen, y = von[0] + dy * t + n[0] * dicke * 0.6, z = von[1] + dz * t + n[1] * dicke * 0.6;
    for (let i = 0; i < m; i++) {const q = zufall(r * 57 + i * 13), xx = x - l / 2 + l * (i + (r % 2 ? 0.75 : 0.5)) / m; if (xx + l / m / 2 > x + l / 2 + 0.2) continue; h.deko(k, 'box', [l / m - 0.03, s / reihen * 1.12, dicke], [xx, y, z - dicke / 2], {farbe: q > 0.6 ? farbe2 : farbe, dreh: [vz * (a - 0.05), 0, 0], rund: 0.015, maser: 0.8});}}
}
// ---------- Dinge auf dem Vorplatz ----------
export function kuebel(h, x, y, z, {farbe = '#c89a78', d = 0.8, hoch = 0.6, kugel = 0.95} = {}) {
  const k = h.stein('zyl', [d, d, hoch], [x, y, z], {farbe, rund: 0.05, fest: true}); h.deko(k, 'zyl', [d * 1.12, d * 1.12, 0.1], [x, y, z + hoch], {farbe});
  for (let i = 0; i < 40; i++) {const a = i * 2.39996, e = -0.5 + 1.95 * ((i + 0.5) / 40), r = kugel * 0.4, q = 0.3 + 0.1 * zufall(i); h.deko(k, 'kugel', [q, q, q], [x + Math.cos(a) * Math.cos(e) * r, y + Math.sin(a) * Math.cos(e) * r, z + hoch + kugel * 0.45 + Math.sin(e) * r - q / 2], {farbe: ['#7faf6a', '#92bf7b', '#6f9f5b'][i % 3], mat: 'matt'});} return k;}
export function laterne(h, x, y, z, {farbe = '#3c444d', hoch = 3.6} = {}) {
  const k = h.stein('zyl', [0.42, 0.42, 0.3], [x, y, z], {farbe, fest: true}); h.deko(k, 'zyl', [0.13, 0.13, hoch - 0.3], [x, y, z + 0.3], {farbe}); h.deko(k, 'zyl', [0.46, 0.46, 0.08], [x, y, z + hoch], {farbe});
  for (const v of [0.3, 0.9, hoch - 0.5]) h.deko(k, 'zyl', [0.24, 0.24, 0.1], [x, y, z + v], {farbe}); h.deko(k, 'kugel', [0.5, 0.5, 0.5], [x, y, z + hoch + 0.06], {farbe: '#ffe6b0', mat: 'licht', glut: 0.8}); h.deko(k, 'kegel', [0.5, 0.5, 0.26], [x, y, z + hoch + 0.5], {farbe}); return k;}
export function bank(h, x, y, z, {dreh = 0, farbe = '#b98654'} = {}) {const c = Math.cos(dreh), s = Math.sin(dreh), P = (a, b) => [x + c * a - s * b, y + s * a + c * b], D = {dreh: [0, 0, dreh]}, H = {farbe, mat: 'holz', ...D}, M = {farbe: '#3c444d', ...D};
  const k = h.stein('box', [1.7, 0.42, 0.07], [x, y, z + 0.42], {...H, fest: true}); for (const v of [-0.65, 0.65]) {h.deko(k, 'box', [0.1, 0.4, 0.42], [...P(v, 0), z], M); h.deko(k, 'box', [0.07, 0.06, 0.62], [...P(v, 0.25), z + 0.42], M);}
  for (let i = 0; i < 3; i++) h.deko(k, 'box', [1.7, 0.05, 0.11], [...P(0, 0.22), z + 0.56 + i * 0.15], H); return k;}
export function poller(h, x, y, z, {farbe = '#3c444d', kopf = '#d9b45a'} = {}) {const k = h.stein('zyl', [0.24, 0.24, 0.8], [x, y, z], {farbe, fest: true, rund: 0.05}); h.deko(k, 'kugel', [0.24, 0.24, 0.24], [x, y, z + 0.74], {farbe: kopf, mat: 'metall'}); h.deko(k, 'zyl', [0.28, 0.28, 0.08], [x, y, z + 0.55], {farbe: '#f4f1ea'}); return k;}
// Fahrrad: laengs = 'x' oder 'y'
export function rad(h, x, y, z, {laengs = 'x', farbe = '#3f6fa3'} = {}) {const q = laengs === 'y', P = a => q ? [x, y + a] : [x + a, y], S = (a, b, c) => q ? [b, a, c] : [a, b, c], R = w => q ? [w, 0, 0] : [0, -w, 0], sw = '#2f353c';
  const k = h.stein('box', S(0.62, 0.05, 0.05), [...P(0.08), z + 0.66], {farbe, fest: true, rund: 0.02}); for (const a of [-0.52, 0.52]) {for (let i = 0; i < 16; i++) {const w = i / 16 * 2 * Math.PI; h.deko(k, 'box', S(0.05, 0.05, 0.135), [...P(a + Math.cos(w) * 0.31), z + 0.34 + Math.sin(w) * 0.31 - 0.0675], {farbe: sw, dreh: R(w), rund: 0.02});} for (let i = 0; i < 4; i++) h.deko(k, 'box', S(0.6, 0.012, 0.012), [...P(a), z + 0.334], {farbe: '#c9d2d0', dreh: R(i * Math.PI / 4), rund: 0.004});}
  for (const [a, l, w, zz] of [[-0.24, 0.42, 0.25, 0.5], [0.44, 0.5, 0.3, 0.55], [-0.36, 0.46, 1.95, 0.42], [0.12, 0.55, 0.72, 0.48]]) h.deko(k, 'box', S(l, 0.045, 0.045), [...P(a), z + zz], {farbe, dreh: R(w < 0.5 ? Math.PI / 2 + w : w), rund: 0.018});
  h.deko(k, 'box', S(0.28, 0.14, 0.06), [...P(-0.3), z + 0.86], {farbe: '#5d4630'}); h.deko(k, 'box', S(0.06, 0.5, 0.05), [...P(0.36), z + 0.9], {farbe: sw}); return k;}
export function saeule(h, x, y, z, bilder, {farbe = '#e6dac4', dach = '#79ad9b'} = {}) {
  const k = h.stein('zyl', [1.3, 1.3, 2.6], [x, y, z], {farbe, fest: true}); h.deko(k, 'zyl', [1.5, 1.5, 0.2], [x, y, z + 2.6], {farbe: dach}); h.deko(k, 'zyl', [1.44, 1.44, 0.22], [x, y, z], {farbe: '#cdbfa5'}); h.deko(k, 'kegel', [1.2, 1.2, 0.5], [x, y, z + 2.8], {farbe: dach}); h.deko(k, 'kugel', [0.2, 0.2, 0.2], [x, y, z + 3.24], {farbe: '#d9b45a', mat: 'metall'});
  bilder.forEach((b, i) => {const a = -Math.PI / 2 - 0.45 + (i - (bilder.length - 1) / 2) * 0.98, n = [Math.cos(a), Math.sin(a)]; h.deko(k, 'box', [0.78, 0.12, 1.5], [x + n[0] * 0.63, y + n[1] * 0.63, z + 0.62], {farbe: '#fbf7ee', dreh: [0, 0, a + Math.PI / 2], rund: 0.01}); h.schild(k, b, [0.7, 1.4], [x + n[0] * 0.7, y + n[1] * 0.7, z + 1.37], {dreh: [0, 0, a + Math.PI / 2]});}); return k;}
export function fahne(h, x, y, z, farben, {hoch = 7} = {}) {const k = h.stein('zyl', [0.36, 0.36, 0.25], [x, y, z], {farbe: '#cdbfa5', fest: true}); h.deko(k, 'zyl', [0.12, 0.12, hoch], [x, y, z + 0.25], {farbe: '#eef0ee', mat: 'metall', rauh: 0.5}); h.deko(k, 'kugel', [0.24, 0.24, 0.24], [x, y, z + hoch + 0.2], {farbe: '#d9b45a', mat: 'metall'});
  farben.forEach((f, i) => {for (let j = 0; j < 7; j++) h.deko(k, 'box', [0.34, 0.05, 0.55], [x + 0.22 + j * 0.3, y + Math.sin(j * 1.1) * 0.1, z + hoch - 0.1 - (i + 1) * 0.55], {farbe: f, mat: 'matt', dreh: [0, 0, Math.cos(j * 1.1) * 0.33], rund: 0.012});}); return k;}
export function baeumchen(h, x, y, z, {hoch = 2.6} = {}) {const d = hoch * 0.55, k = h.stein('zyl', [0.2, 0.2, hoch * 0.6], [x, y, z], {farbe: '#a9784e', mat: 'holz', fest: true});
  for (let i = 0; i < 48; i++) {const a = i * 2.39996, e = -0.9 + 2.4 * ((i + 0.5) / 48), r = d * 0.4, q = d * (0.36 + 0.14 * zufall(i)); h.deko(k, 'kugel', [q, q, q], [x + Math.cos(a) * Math.cos(e) * r, y + Math.sin(a) * Math.cos(e) * r, z + hoch * 0.42 + d / 2 + Math.sin(e) * r - q / 2], {farbe: ['#7faf6a', '#92bf7b', '#6f9f5b'][i % 3], mat: 'matt'});} return k;}
