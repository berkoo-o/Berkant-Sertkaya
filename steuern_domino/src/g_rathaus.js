// Rathaus: zwei Flügel mit Arkaden, Treppengiebeln und Gauben, davor der Uhrturm auf einem roten Fuß.
// Fall: Der rote Turmfuß fliegt nach vorn heraus, der Turm sackt Klotz für Klotz nach unten (tac, tac, tac) und kippt nach vorn um. Die Uhr springt ab und rollt wie ein Rad nach links über den Vorplatz.
// Zurück bleiben die Flügel mit einer Lücke in der Mitte: Blick ins Treppenhaus, das Dachstück darüber sackt hinein.
import {Haus} from './haus.js'; import {ROT} from './plan.js';
const PI = Math.PI;
const R = {fv: [5, -7, 2.6], fw: [-2, 0, -2], t0: 0.28, dt: 0.15, vy: [-2.8, -3.2, -4, -4.6, -5], wx: [0, 0, 0.1, 0.1, 0.1], ut: 0.42, uv: [-2.8, -2.2, 0.6], uw: [0, -2.2, 0], dach: 1.9, ...JSON.parse(globalThis.process?.env?.RP || '{}')};
export function bauen() {
  const h = new Haus('rathaus'); h.dauer = 9;
  const S1 = '#e6cda2', S2 = '#dfc393', C = '#f1e9da', C2 = '#e6dac4', D = '#5d6b7a', DD = '#4f5c6a', A = '#3c444d', K = '#79ad9b', G = '#e9b949', GL = '#4e6a7c', H = '#d9b07c', P = '#8a5583', SA = '#9db89a', L = '#7faf6a';
  const fest = {fest: true}, glas = {farbe: GL, mat: 'glas', rund: 0.02};
  // ---------- Höhen: Sockel, Arkaden, zwei Geschosse, Dach ----------
  const Z = 0.44, ZB = 1.84, Z1 = 3.16, Z2 = 4.71, ZT = 6.26, ZD = 6.56, HD = 2.5, XI = 1.66, AX = 1.863, xa = i => XI + AX * (i + 0.5);
  // Treppe rundum und Sockel des Turms (bleiben liegen)
  h.stein('box', [18.0, 11.4, 0.22], [0, 4.2, 0], {farbe: C2, mat: 'stein', fest: true}); h.stein('box', [17.2, 10.6, 0.22], [0, 4.35, 0.22], {farbe: C, mat: 'stein', fest: true}); h.stein('box', [4.2, 0.6, 0.22], [0, -1.6, 0.004], {farbe: C2, mat: 'stein', fest: true}); h.stein('box', [3.7, 0.4, Z - 0.004], [0, -1.05, 0], {farbe: C, mat: 'stein', fest: true});
  // Fenster als Zierteil: Rahmen, Glas, Sprosse, Bank; seite = Außenwand links/rechts
  const fenster = (k, x, y, z, b, t, o = {}) => {h.deko(k, 'box', [b + 0.22, 0.08, t + 0.2], [x, y - 0.03, z - 0.08], {farbe: C}); h.deko(k, 'box', [b, 0.08, t], [x, y - 0.06, z + 0.02], glas); h.deko(k, 'box', [0.07, 0.06, t], [x, y - 0.09, z + 0.02], {farbe: C, rund: 0.015}); h.deko(k, 'box', [b, 0.06, 0.07], [x, y - 0.09, z + t * 0.62], {farbe: C, rund: 0.015});
    h.deko(k, 'box', [b + 0.4, 0.26, 0.12], [x, y - 0.12, z - 0.16], {farbe: C}); if (o.sturz) h.deko(k, 'box', [b + 0.4, 0.2, 0.14], [x, y - 0.1, z + t + 0.12], {farbe: C}); if (o.blumen) {h.deko(k, 'box', [b + 0.1, 0.22, 0.2], [x, y - 0.18, z - 0.04], {farbe: L, rund: 0.08}); for (const d of [-0.28, 0.02, 0.3]) h.deko(k, 'kugel', [0.13, 0.13, 0.13], [x + d, y - 0.24, z + 0.1], {farbe: G});}};
  const fensterS = (k, s, y, z, b, t) => {const x = s * 8.2, q = d => x + s * d; h.deko(k, 'box', [0.08, b + 0.22, t + 0.2], [q(0.03), y, z - 0.08], {farbe: C}); h.deko(k, 'box', [0.08, b, t], [q(0.06), y, z + 0.02], glas); h.deko(k, 'box', [0.06, 0.07, t], [q(0.09), y, z + 0.02], {farbe: C, rund: 0.015}); h.deko(k, 'box', [0.06, b, 0.07], [q(0.09), y, z + t * 0.62], {farbe: C, rund: 0.015}); h.deko(k, 'box', [0.26, b + 0.4, 0.12], [q(0.12), y, z - 0.16], {farbe: C});};
  // ---------- Flügel (bleiben stehen) ----------
  for (const s of [-1, 1]) {
    // Arkaden: Pfeiler, Bögen, dahinter Laubengang mit Türen
    for (const [x, b] of [[XI + 0.168, 0.335], [XI + AX, 0.67], [XI + 2 * AX, 0.67], [XI + 3 * AX - 0.168, 0.335]]) {const k = h.stein('box', [b, 0.55, ZB - Z], [s * x, 0.275, Z], {farbe: S2, fest: true}); h.deko(k, 'box', [b + 0.02, 0.67, 0.16], [s * x, 0.275, Z + 0.001], {farbe: C}); h.deko(k, 'box', [b + 0.02, 0.67, 0.12], [s * x, 0.275, ZB - 0.14], {farbe: C});}
    for (let i = 0; i < 3; i++) h.stein('bogen', [AX - 0.01, 0.55, 1.1], [s * xa(i), 0.275, ZB], {farbe: i % 2 ? S2 : S1, fest: true});
    const w = h.stein('box', [5.94, 0.4, 2.5], [s * 4.63, 2.1, Z], {farbe: C2, fest: true}); for (let i = 0; i < 3; i++) {h.deko(w, 'box', [1.0, 0.12, 1.9], [s * xa(i), 1.88, Z], {farbe: H, mat: 'holz'}); h.deko(w, 'box', [0.74, 0.12, 0.7], [s * xa(i), 1.85, Z + 1.0], glas);}
    // Kern hinter den Fassaden, Gesimse, Geschosse
    h.stein('box', [5.94, 7.9, ZT - 2.94], [s * 4.63, 4.92, 2.94], {farbe: C2, fest: true}); h.stein('box', [5.55, 0.42, ZT - 2.94], [s * 4.44, 0.76, 2.94], {farbe: C2, fest: true});
    h.stein('box', [3 * AX, 0.67, 0.22], [s * (XI + 1.5 * AX), 0.215, 2.94], {farbe: C, fest: true});
    for (let i = 0; i < 3; i++) for (const [e, z] of [Z1, Z2].entries()) {const k = h.stein('box', [AX - 0.01, 0.55, 1.55], [s * xa(i), 0.275, z], {farbe: (i + e) % 2 ? S1 : S2, fest: true}); fenster(k, s * xa(i), 0, z + (e ? 0.3 : 0.32), 0.82, e ? 0.95 : 1.0, {sturz: !e, blumen: !e});}
    // Seitenwand mit Fenstern
    for (let j = 0; j < 4; j++) {const y = 0.96 + 2.01 * (j + 0.5); for (const [e, z, t] of [[0, Z, 2.5], [1, Z1, 1.55], [2, Z2, 1.55]]) {const k = h.stein('box', [0.6, 2.0, t], [s * 7.9, y, z], {farbe: (j + e) % 2 ? S1 : S2, fest: true}); fensterS(k, s, y, z + (e ? 0.32 : 0.75), 0.82, e ? 0.95 : 1.1);}}
    h.stein('box', [0.72, 8.04, 0.22], [s * 7.96, 4.98, 2.94], {farbe: C, fest: true});
    h.stein('box', [6.84, 9.5, 0.3], [s * (XI + 3.42), 4.5, ZT], {farbe: C, fest: true});
    // Satteldach mit First, Gauben und Treppengiebel
    const d = h.stein('prisma', [6.24, 9.4, HD], [s * (XI + 3.12), 4.5, ZD], {farbe: D, fest: true, rund: 0.05}); h.deko(d, 'box', [6.24, 0.34, 0.16], [s * (XI + 3.12), 4.5, ZD + HD - 0.11], {farbe: DD});
    for (const x of [3.35, 5.75]) {h.deko(d, 'box', [0.95, 2.0, 0.9], [s * x, 1.8, 7.05], {farbe: C}); h.deko(d, 'box', [0.62, 0.1, 0.6], [s * x, 0.79, 7.2], glas); h.deko(d, 'box', [0.06, 0.08, 0.6], [s * x, 0.75, 7.2], {farbe: C, rund: 0.015}); h.deko(d, 'prisma', [2.6, 1.3, 0.5], [s * x, 1.98, 7.95], {farbe: DD, dreh: [0, 0, PI / 2]});}
    for (let j = 0; j < 5; j++) {const b = 9.7 - j * 1.9, k = h.stein('box', [0.5, b, 0.55], [s * 8.13, 4.5, ZD + j * 0.55], {farbe: j % 2 ? S2 : S1, fest: true}); for (const u of [-1, 1]) h.deko(k, 'box', [0.62, j < 4 ? 1.03 : 1.1, 0.1], [s * 8.13, 4.5 + u * (b / 2 - (j < 4 ? 0.455 : 0.5)), ZD + j * 0.55 + 0.5], {farbe: C}); if (j === 1) h.deko(k, 'zyl', [1.1, 1.1, 0.1], [s * 8.4, 4.5, ZD + 0.95], {farbe: C, dreh: [0, PI / 2, 0]}), h.deko(k, 'zyl', [0.82, 0.82, 0.1], [s * 8.43, 4.5, ZD + 0.95], {...glas, dreh: [0, PI / 2, 0]});}
    // Eckpfeiler auf rotem Eckstein: rutscht senkrecht eine Etage tiefer
    h.stein('box', [0.94, 0.94, ZB - Z], [s * 7.73, 0.47, Z], {farbe: ROT, g: 'rot2', zug: {v: [s * 6.5, -1.6, 0], dauer: 0.2}, w: [0, s * 3, 0], reib: 0.8});
    for (const [e, z, t] of [[0, ZB, Z1 - ZB], [1, Z1, 1.55], [2, Z2, 1.55]]) {const k = h.stein('box', [0.94, 0.94, t], [s * 7.73, 0.47, z], {farbe: e % 2 ? C2 : C, g: 'ecke', zug: {v: [0, 0, -6], dauer: 0.4}}); if (!e) h.deko(k, 'box', [1.08, 1.0, 0.22], [s * 7.79, 0.41, 2.94], {farbe: C});}
  }
  // ---------- Treppenhaus in der Mitte (Blick durch die Lücke) ----------
  for (const s of [-1, 1]) {const k = h.stein('box', [0.34, 8.0, ZT - Z], [s * 1.84, 4.56, Z], {farbe: SA, fest: true}); for (const [i, y] of [2.3, 3.9, 5.5].entries()) {h.deko(k, 'box', [0.08, 1.0, 1.3], [s * 1.66, y, 3.3], {farbe: G}); h.deko(k, 'box', [0.08, 0.76, 1.06], [s * 1.63, y, 3.42], {farbe: ['#3f6fa3', P, '#79ad9b'][i]}); h.deko(k, 'kugel', [0.06, 0.34, 0.4], [s * 1.6, y, 3.9], {farbe: C}); h.deko(k, 'halb', [0.05, 0.6, 0.34], [s * 1.6, y, 3.46], {farbe: A, rund: 0.01});}}
  const rw = h.stein('box', [16.2, 0.4, ZT - Z], [0, 8.8, Z], {farbe: S1, fest: true}); h.deko(rw, 'box', [1.9, 0.1, 2.3], [0, 8.58, 3.5], {farbe: C}); h.deko(rw, 'box', [1.6, 0.1, 2.0], [0, 8.55, 3.65], glas);
  for (let i = 0; i < 9; i++) {const t = 0.28 * (i + 1), k = h.stein('box', [2.5, 0.36, t], [0, 3.2 + i * 0.36, Z], {farbe: H, mat: 'holz', fest: true}); h.deko(k, 'box', [1.3, 0.38, 0.05], [0, 3.19 + i * 0.36, Z + t - 0.02], {farbe: P}); h.deko(k, 'box', [1.3, 0.05, t], [0, 3.02 + i * 0.36, Z], {farbe: P});}
  h.stein('box', [3.3, 2.3, 2.52], [0, 7.42, Z], {farbe: H, mat: 'holz', fest: true});
  // Dachstück über der Mitte: zwei Platten, die später hineinsacken
  const a = Math.atan2(HD, 4.7), platte = (y0, y1, s) => {const m = (y0 + y1) / 2, z = ZD + HD * (1 - Math.abs(4.5 - m) / 4.7); return h.stein('box', [3.26, (y1 - y0) / Math.cos(a), 0.3], [0, m + s * 0.15 * Math.sin(a), z - 0.15 * Math.cos(a) - 0.15], {farbe: D, g: 'dach', dreh: [s * a, 0, 0], leicht: 0.5});};
  platte(1.25, 4.34, 1); platte(4.66, 9.1, -1);
  // ---------- Uhrturm ----------
  const Y = -0.5, turm = (o = {}) => ({g: 'turm', prall: 0.02, ...o}), N = (k, n) => {h.K[k].name = n; return k;};
  N(h.stein('box', [3.0, 2.14, 2.0], [0, -1.13, Z], {farbe: ROT, g: 'rot', rund: 0.06, zug: {v: R.fv, dauer: 0.26}, w: R.fw, reib: 0.9}), 'Fuss');
  const T = [], block = (z, t, farbe, n) => {const k = N(h.stein('box', [3.0, 3.0, t], [0, Y, z], turm({farbe, rund: 0.05})), n); h.deko(k, 'box', [3.13, 3.13, 0.2], [0, Y, z + t - 0.24], {farbe: C}); T.push(k); return k;};
  const t1 = block(2.44, 2.1, S1, 'T1'), t2 = block(4.54, 2.1, S2, 'T2'), t3 = block(6.64, 3.0, S1, 'T3');
  for (const x of [-0.78, 0, 0.78]) {h.deko(t1, 'box', [0.62, 0.08, 1.4], [x, -2.02, 2.66], {farbe: C}); h.deko(t1, 'box', [0.44, 0.08, 1.22], [x, -2.05, 2.74], glas);} for (const y of [-1.1, 0.1]) {h.deko(t1, 'box', [0.08, 0.62, 1.4], [-1.52, y, 2.66], {farbe: C}); h.deko(t1, 'box', [0.08, 0.44, 1.22], [-1.55, y, 2.74], glas);}
  h.deko(t2, 'box', [4.9, 0.22, 1.06], [0, -2.12, 4.98], {farbe: A, rund: 0.06}); h.schild(t2, {text: 'RATHAUS', farbe: '#f6d98a', sperr: 0.05, gross: 0.92}, [4.7, 0.9], [0, -2.236, 5.5]);
  for (const s of [-1, 1]) h.deko(t3, 'box', [0.08, 0.9, 1.7], [s * 1.52, Y, 7.1], {farbe: C}), h.deko(t3, 'box', [0.08, 0.66, 1.5], [s * 1.55, Y, 7.2], glas);
  // Glockengeschoss: Boden, vier Pfeiler, Bögen; darin die Glocke
  const zg = 9.64, t4 = N(h.verbund([['box', [3.14, 3.14, 0.3], [0, Y, zg], {farbe: C}], ...[-1, 1].flatMap(x => [-1, 1].map(y => ['box', [0.56, 0.56, 0.8], [x * 1.22, Y + y * 1.22, zg + 0.3], {farbe: S2}])), ...[-1, 1].map(y => ['bogen', [3.0, 0.56, 1.3], [0, Y + y * 1.22, zg + 1.1], {farbe: S1}]), ...[-1, 1].map(x => ['bogen', [2.94, 0.54, 1.28], [x * 1.2, Y, zg + 1.1], {farbe: S1, dreh: [0, 0, PI / 2], luft: true}])], turm()), 'Glockenst.'); T.push(t4);
  h.deko(t4, 'box', [0.18, 2.6, 0.18], [0, Y, zg + 1.95], {farbe: H, mat: 'holz'});
  const gl = N(h.verbund([['zyl', [1.16, 1.16, 0.16], [0, Y, zg + 0.62]], ['zyl', [0.92, 0.92, 0.5], [0, Y, zg + 0.76]], ['kugel', [0.92, 0.92, 0.92], [0, Y, zg + 0.85]]], turm({farbe: G, g: 'glocke', mat: 'metall', rauh: 0.35, metall: 0.45, maser: 0, reib: 0.9})), 'Glocke');
  // Kupferhelm mit goldener Kugel
  const zh = zg + 2.4, hm = N(h.verbund([['box', [3.3, 3.3, 0.22], [0, Y, zh], {farbe: C}], ['pyramide', [3.1, 3.1, 2.9], [0, Y, zh + 0.22]], ['kugel', [0.5, 0.5, 0.5], [0, Y, zh + 2.95], {farbe: G, metall: 0.45, rauh: 0.35, maser: 0}]], turm({farbe: K, leicht: 0.6})), 'Helm'); T.push(hm);
  // Turmuhr: eigener runder Klotz, fünf vor zwölf; Zifferblatt auf beiden Seiten
  const zu = 8.08, yu = -2.2, u = N(h.stein('zyl', [2.6, 2.6, 0.4], [0, yu, zu - 0.2], {farbe: G, dreh: [PI / 2, 0, 0], g: 'uhr', rund: 0.06, reib: 0.7, prall: 0.05}), 'Uhr');
  const blatt = zeiger => (g, w) => {const r = w / 2; g.translate(r, r); g.fillStyle = '#fbf7ee'; g.beginPath(); g.arc(0, 0, r * 0.99, 0, 7); g.fill(); g.strokeStyle = A; g.lineWidth = r * 0.035; g.beginPath(); g.arc(0, 0, r * 0.93, 0, 7); g.stroke(); g.fillStyle = A;
    for (let i = 0; i < 12; i++) {g.save(); g.rotate(i * PI / 6); const gr = i % 3 === 0; g.fillRect(-r * (gr ? 0.05 : 0.03), -r * 0.86, r * (gr ? 0.1 : 0.06), r * (gr ? 0.24 : 0.15)); g.restore();}
    if (zeiger) for (const [w, l, b] of [[-PI / 6, 0.74, 0.08], [-0.044, 0.5, 0.11]]) {g.save(); g.rotate(w); g.fillRect(-r * b / 2, -r * l, r * b, r * (l + 0.12)); g.restore();}};
  h.schild(u, {malen: blatt(false)}, [2.24, 2.24], [0, yu - 0.206, zu]); h.schild(u, {malen: blatt(true)}, [2.24, 2.24], [0, yu + 0.206, zu], {dreh: [0, 0, PI]});
  for (const [w, l, b, y] of [[-PI / 6, 0.84, 0.1, 0.245], [-0.044, 0.58, 0.14, 0.225]]) h.deko(u, 'box', [b, 0.045, l + 0.14], [Math.sin(w) * (l / 2 - 0.07), yu - y, zu + Math.cos(w) * (l / 2 - 0.07) - (l + 0.14) / 2], {farbe: A, dreh: [0, w, 0], rund: 0.015}); h.deko(u, 'zyl', [0.22, 0.22, 0.1], [0, yu - 0.25, zu - 0.05], {farbe: A, dreh: [PI / 2, 0, 0]});
  // ---------- Ablauf ----------
  T.forEach((k, i) => {h.K[k].t0 = R.t0 + i * R.dt; h.K[k].zug = {v: [0, R.vy[i], -8], dauer: 0.4}; h.K[k].w = [R.wx[i], 0, 0];}); Object.assign(h.K[gl], {t0: h.K[t4].t0, zug: h.K[t4].zug});
  Object.assign(h.K[u], {t0: R.ut, v: R.uv, w: R.uw});
  h.frei = k => k.g === 'rot' ? 0 : k.g === 'rot2' ? 0.06 : k.g === 'ecke' ? 0.28 : k.g === 'dach' ? R.dach : Infinity; return h;}
