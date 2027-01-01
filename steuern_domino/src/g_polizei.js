// Polizeiwache: flacher Zweigeschosser mit blauem Band und Fensterband, Funkmast auf dem Dach, rechts die Garage mit Streifenwagen (beide bleiben heil).
// Fall: Der Dominostein trifft von links den roten Eckstein. Der rote Stein unter dem Mast springt heraus, der Mast kippt nach links vorn über die Dachkante.
// Zugleich gehen die roten Steine von links nach rechts, und die fünf Achsen des Hauses kippen nacheinander nach links wie Bücher, denen die Stütze fehlt.
import {Haus} from './haus.js'; import {ROT} from './plan.js';
export function bauen() {
  const h = new Haus('polizei'); h.dauer = 9; const C = '#f1e9da', C2 = '#e6dac4', W = '#f7f4ec', BL = '#3f6fa3', BD = '#2f5685', S = '#5d6b7a', A = '#3c444d', G = '#4e6a7c', GR = '#a3abb0', HO = '#d9b07c';
  const XL = -8.4, N = 5, B = 2.48, HI = 9.4, xb = i => XL + B * (i + 0.5), T = i => [0.1, 0.28, 0.48, 0.78, 0.94][i], L90 = [0, 0, -Math.PI / 2];      // Achsen (Bücher) 0 … 4 von links, T = Beginn des Kippens
  const Z1 = 0.9, Z2 = 3.3, Z3 = 4.3, Z4 = 6.3, Z5 = 6.7;      // Oberkanten: rote Reihe, Erdgeschoss, blaues Band, Obergeschoss, Dach
  const st = (i, form, s, p, o = {}) => h.stein(form, s, p, {g: 'b' + i, t0: T(i), ...o}), vb = (i, teile, o = {}) => h.verbund(teile, {g: 'b' + i, t0: T(i), ...o});
  const ton = (a, b) => (a + b) % 2 ? C : C2;
  // Fenster mit weißem Rahmen: vorn (Blick −y) oder links (Blick −x); p = Mitte unten auf der Wandfläche
  const fen = (k, [x, y, z], b, hh, seite, teil = 2) => {const q = (u, v, w, d, t, f, m) => seite ? h.deko(k, 'box', [t, w, d], [x - t / 2 + 0.02, y - u, z + v], {farbe: f, mat: m, rund: 0.015}) : h.deko(k, 'box', [w, t, d], [x + u, y - t / 2 + 0.02, z + v], {farbe: f, mat: m, rund: 0.015});
    q(0, 0, b, hh, 0.06, G, 'glas'); for (const s of [0, hh - 0.09]) q(0, s, b, 0.09, 0.11, W); for (let i = 0; i <= teil; i++) q(-b / 2 + 0.04 + (b - 0.08) * i / teil, 0, 0.08, hh, 0.1, W);};

  // Obergeschoss: je Achse EIN großer Klotz („Buch“) aus blauem Band, Fensterband, Decke, Querwand und Dach; er sackt und kippt am Stück
  const OG = Array.from({length: N}, () => []), og = (i, form, s, p, o = {}) => OG[i].push([form, s, p, o]), nach = [];

  // ---------- Vorderseite ----------
  for (let i = 0; i < N; i++) {const x = xb(i), rot = (b, dx, n) => h.stein('box', [b, 0.72, Z1], [x + dx, 0.24, 0], {farbe: ROT, g: 'rot', t0: 0.02 + 0.07 * (2 * i + n), zug: {v: [-1.2 + ((i * 2 + n) * 3 % 4) * 0.5, -6.4 - ((i * 2 + n) * 5 % 3) * 1.2, 2.8], dauer: 0.2}, w: [6, n ? 2 : -2, n ? 3 : -3]});
    if (i !== 2) {rot(B / 2, -B / 4, 0); rot(B / 2, B / 4, 1); const k = st(i, 'box', [B, 0.6, Z2 - Z1], [x, 0.3, Z1], {farbe: ton(i, 0)}); fen(k, [x, 0, Z1 + 0.5], 1.7, 1.45);}
    else {for (const s of [-1, 1]) {rot(0.52, s * 0.98, s > 0 ? 1 : 0); vb(i, [['box', [0.52, 0.6, Z2 - Z1], [x + s * 0.98, 0.3, Z1], {farbe: C}], ['box', [0.12, 0.5, 0.1], [x + s * 0.98, -0.2, 1.86], {farbe: A, mat: 'metall'}], ['zyl', [0.26, 0.26, 0.12], [x + s * 0.98, -0.42, 1.92], {farbe: A, mat: 'metall'}], ['kugel', [0.62, 0.62, 0.62], [x + s * 0.98, -0.42, 2.0], {farbe: '#3f7fd0', mat: 'licht', glut: 0.55}]]);}      // blaue Kugelleuchten
      const t = st(i, 'box', [1.43, 0.34, 2.6], [x, 0.33, 0], {farbe: A}); for (const s of [-1, 1]) {h.deko(t, 'box', [0.56, 0.08, 2.2], [x + s * 0.33, 0.15, 0.2], {farbe: G, mat: 'glas'}); h.deko(t, 'box', [0.05, 0.08, 0.7], [x + s * 0.1, 0.08, 0.9], {farbe: GR, mat: 'metall', rund: 0.015});}
      st(i, 'box', [1.43, 0.6, Z2 - 2.6], [x, 0.3, 2.6], {farbe: C2}); h.stein('box', [1.4, 0.9, 0.13], [x, -0.6, 0], {farbe: C2, mat: 'stein', fest: true});}
    og(i, 'box', [B, 0.6, Z3 - Z2], [x, 0.3, Z2], {farbe: BL}); og(i, 'box', [B, 0.6, Z4 - Z3], [x, 0.3, Z3], {farbe: ton(i, 1)}); nach.push(M => fen(M[i], [x, 0, Z3 + 0.36], B - 0.01, 1.3));}
  const sch = st(2, 'box', [5.6, 0.3, 1.3], [xb(2), -0.151, Z2 - 0.15], {farbe: BD, g: 'schild'}); h.K[sch].v = [-1.2, -2.6, 0.6]; h.K[sch].w = [-1.1, 0, 0]; h.schild(sch, {text: 'POLIZEI', farbe: '#ffffff', sperr: 0.14, gross: 0.86}, [5.2, 1.06], [xb(2), -0.31, Z2 + 0.5]);

  // ---------- Linke Seite: zwei rote Ecksteine, darüber Fenster ----------
  for (const [b, y, t0, v, w] of [[1.5, 2.5, 0, [0.6, -8.5, 1.6], [4, 0, 2]], [1.15, 1.175, 0, [-2.6, -7, 1.8], [5, -2, 0]], [1.4, 6.7, 0.05, [-3.6, -1, 1.4], [0, -4, 1]], [1.4, 8.1, 0.05, [-3.4, 1.5, 1.8], [0, -4, -1]]])
    h.stein('box', [0.6, b, 1.5], [XL + 0.3, y, 0], {farbe: ROT, g: 'rot', t0, zug: {v, dauer: 0.2}, w});      // der erste trägt den Treffer des Dominosteins (Mitte y = 2,5)
  st(0, 'box', [0.6, 2.75, 1.5], [XL + 0.3, 4.625, 0], {farbe: C});
  for (let j = 0; j < 4; j++) {const y = 0.6 + 2.05 * (j + 0.5), u = st(0, 'box', [0.6, 2.05, Z2 - 1.5], [XL + 0.3, y, 1.5], {farbe: ton(j, 1)}); fen(u, [XL, y, 1.62], 1.3, 1.3, true);
    og(0, 'box', [0.6, 2.05, Z3 - Z2], [XL + 0.3, y, Z2], {farbe: BL}); og(0, 'box', [0.6, 2.05, Z4 - Z3], [XL + 0.3, y, Z3], {farbe: ton(j, 0)}); nach.push(M => fen(M[0], [XL, y, Z3 + 0.36], 2.04, 1.3, true));}

  // ---------- Rückwand, Querwände, Decken, Dach ----------
  for (let i = 0; i < N; i++) {const x = xb(i), l = i ? x - B / 2 : XL + 0.6, r = i < N - 1 ? x + B / 2 : 3.5, w = i < N - 1 ? 0.4 : 0.5, xw = r - (i < N - 1 ? w / 2 : -w / 2);
    st(i, 'box', [B, 0.6, Z2], [x, HI - 0.3, 0], {farbe: ton(i, 1)}); og(i, 'box', [B, 0.6, Z3 - Z2], [x, HI - 0.3, Z2], {farbe: BL}); og(i, 'box', [B, 0.6, Z4 - Z3], [x, HI - 0.3, Z3], {farbe: ton(i, 0)});
    og(i, 'box', [r - l, 8.19, 0.3], [(l + r) / 2, 4.7, Z2], {farbe: HO, mat: 'holz'}); og(i, 'box', [w, 8.19, Z4 - Z2 - 0.3], [xw, 4.7, Z2 + 0.3], {farbe: '#efe3cf'}); for (const y of [2.65, 6.75]) st(i, 'box', [w, 4.09, Z2], [xw, y, 0], {farbe: y > 4 ? C2 : C});
    const dl = i ? x - B / 2 : XL - 0.28, dr = x + B / 2, dm = (dl + dr) / 2; og(i, 'box', [dr - dl, 10, Z5 - Z4], [dm, 4.7, Z4], {farbe: W});
    nach.push(M => {h.deko(M[i], 'box', [dr - dl - (i ? 0.02 : 0.32), 9.4, 0.06], [dm + (i ? 0 : 0.14), 4.7, Z5 - 0.02], {farbe: S, mat: 'matt'}); if (i > 1) return; const nq = Math.atan(0.55 / 1.5);      // Solarfelder
      for (const y of [2.2, 4.6, 7.0]) {h.deko(M[i], 'keil', [1.9, 1.5, 0.55], [x, y, Z5 + 0.03], {farbe: GR}); h.deko(M[i], 'box', [1.82, 1.5, 0.05], [x, y - 0.02, Z5 + 0.31], {farbe: '#2b3d5c', mat: 'glas', dreh: [nq, 0, 0], rund: 0.015}); h.deko(M[i], 'box', [0.04, 1.5, 0.06], [x, y - 0.02, Z5 + 0.31], {farbe: GR, dreh: [nq, 0, 0], rund: 0.01});}});}
  const MX = xb(3), MY = 1.75, F = Z5 + 0.04, H1 = F + 0.8; og(3, 'box', [1.4, 0.7, 0.8], [MX, MY + 0.35, F], {farbe: S});      // hinterer Fuß des Mastes
  const M = OG.map((t, i) => vb(i, t, {g: 'o' + i, leicht: 0.8})); nach.forEach(f => f(M));
  const kl = st(4, 'box', [1.5, 2.2, 1.0], [2.7, 6.9, F], {farbe: W}); for (const y of [6.4, 7.4]) h.deko(kl, 'zyl', [0.76, 0.76, 0.08], [2.7, y, F + 0.96], {farbe: S}); for (let j = 0; j < 4; j++) h.deko(kl, 'box', [0.04, 1.8, 0.08], [1.94, 6.9, F + 0.18 + j * 0.18], {farbe: GR, rund: 0.01});      // Lüftung

  // ---------- Funkmast: vorn auf dem roten Stein, hinten auf dem grauen; ohne den roten kippt er nach links vorn ----------
  h.stein('box', [1.4, 0.7, 0.8], [MX, MY - 0.35, F], {farbe: ROT, g: 'rot', t0: 0, zug: {v: [-1, -8, 1.5], dauer: 0.2}, w: [4, -2, 0]});
  const seg = 1.26, RX = -0.85, RY = -0.53; for (let i = 0; i < 6; i++) {const d = 0.92 - i * 0.075, z = H1 + i * seg, t = [['zyl', [d, d, seg], [MX, MY, z], {farbe: i % 2 ? GR : W, rund: 0.05}]]; for (const u of i ? [0.012, seg - 0.132] : [0, seg - 0.132]) t.push(['box', [d + 0.1, d + 0.1, 0.12], [MX, MY, z + u], {farbe: i % 2 ? '#8b949a' : '#e2ddd0'}]);      // eckige Flansche: so rollt kein Stück davon
    if (i === 3) t.push(['box', [0.12, 0.7, 0.12], [MX - 0.1, MY - 0.6, z + 0.6], {farbe: A}], ['zyl', [1.15, 1.15, 0.18], [MX - 0.1, MY - 0.95, z + 0.55], {farbe: W, dreh: [Math.PI / 2, 0, 0]}], ['kugel', [0.24, 0.24, 0.24], [MX - 0.1, MY - 1.1, z + 0.52], {farbe: BL}]);
    if (i === 4) for (const [ax, ay] of [[-1, 0], [0.5, -0.87], [0.5, 0.87]]) t.push(['box', [0.24, 0.16, 1.0], [MX + ax * 0.5, MY + ay * 0.5, z + 0.13], {farbe: BL, dreh: [0, 0, Math.atan2(ay, ax) + Math.PI / 2]}]);
    const k = h.verbund(t, {g: 'mast', reib: 0.8, prall: 0}); if (i === 5) {h.deko(k, 'zyl', [0.1, 0.1, 1.1], [MX, MY, z + seg], {farbe: A, mat: 'metall'}); h.deko(k, 'kugel', [0.3, 0.3, 0.3], [MX, MY, z + seg + 1.0], {farbe: '#e9b949', mat: 'licht', glut: 0.5});}}
  h.kippen('mast', [MX + RX * 0.5, MY + RY * 0.5, H1], [-RY, RX, 0], {t0: 0.08, w0: 1.0, bis: 1.5, hoehe: 5.6});

  // ---------- Einrichtung: Wachraum unten (fest), oben zwei Schreibtische ----------
  h.stein('box', [11.2, 8, 0.05], [-2.1, 4.7, 0], {farbe: '#b9c3c6', mat: 'matt', fest: true});
  const tisch = (x, y, z, o, i) => {const t = [['box', [1.5, 0.8, 0.08], [x, y, z + 0.68], {farbe: HO, mat: 'holz'}], ...[-0.68, 0.68].map(d => ['box', [0.08, 0.7, 0.68], [x + d, y, z], {farbe: W}]), ['box', [0.7, 0.08, 0.42], [x, y + 0.1, z + 0.84], {farbe: A}], ['box', [0.1, 0.1, 0.08], [x, y + 0.1, z + 0.76], {farbe: A}]]; return i == null ? h.verbund(t, o) : vb(i, t, o);};
  tisch(-6.9, 2.6, 0.05, {fest: true}); tisch(-4.7, 2.4, 0.05, {fest: true}); 

  // ---------- Garage (bleibt stehen) ----------
  const ga = h.verbund([['box', [4.36, 6.6, 2.9], [6.22, 3.7, 0], {farbe: C}]], {fest: true}); h.deko(ga, 'box', [4.5, 6.9, 0.34], [6.24, 3.7, 2.9], {farbe: W}); h.deko(ga, 'box', [4.2, 6.6, 0.05], [6.24, 3.7, 3.22], {farbe: S, mat: 'matt'});
  h.deko(ga, 'box', [3.5, 0.1, 2.42], [6.24, 0.38, 0], {farbe: BL}); for (let j = 0; j < 5; j++) h.deko(ga, 'box', [3.2, 0.12, 0.42], [6.24, 0.34, 0.03 + j * 0.45], {farbe: j === 3 ? G : '#dfe3e2', mat: j === 3 ? 'glas' : 'lack', rund: 0.03}); h.deko(ga, 'box', [0.5, 0.06, 0.06], [6.24, 0.26, 0.62], {farbe: A});

  // ---------- Streifenwagen (bleibt heil), Blick nach −y ----------
  const X = 6.2, Y = -2.6, wa = h.verbund([['box', [1.86, 4.4, 0.62], [X, Y, 0.36], {farbe: W, rund: 0.14}], ['box', [1.62, 2.3, 0.62], [X, Y + 0.45, 0.94], {farbe: G, mat: 'glas', rund: 0.16}], ['box', [1.5, 1.9, 0.12], [X, Y + 0.5, 1.5], {farbe: W, rund: 0.05}]], {fest: true}), D = (f, s, p, o) => h.deko(wa, f, s, p, o);
  D('box', [1.9, 4.2, 0.24], [X, Y, 0.56], {farbe: BL, rund: 0.08}); D('box', [1.88, 0.12, 0.2], [X, Y - 2.2, 0.36], {farbe: A}); D('box', [1.88, 0.12, 0.2], [X, Y + 2.2, 0.36], {farbe: A}); D('box', [0.9, 0.06, 0.16], [X, Y - 2.2, 0.62], {farbe: A});
  D('box', [1.2, 0.34, 0.1], [X, Y + 0.3, 1.62], {farbe: A}); for (const s of [-1, 1]) {D('box', [0.5, 0.32, 0.17], [X + s * 0.34, Y + 0.3, 1.66], {farbe: '#2f7fe0', mat: 'licht', glut: 1.1, rund: 0.06}); D('box', [0.36, 0.08, 0.17], [X + s * 0.68, Y - 2.19, 0.64], {farbe: '#fff2cf', mat: 'licht', glut: 0.9}); D('box', [0.2, 0.12, 0.16], [X + s * 0.98, Y - 0.62, 0.98], {farbe: W});
    D('box', [0.06, 0.1, 0.62], [X + s * 0.8, Y + 0.45, 0.94], {farbe: W}); for (const y of [-1.4, 1.4]) {D('zyl', [0.72, 0.72, 0.26], [X + s * 0.84, Y + y, 0.23], {farbe: '#2b3138', dreh: [0, Math.PI / 2, 0]}); D('zyl', [0.36, 0.36, 0.3], [X + s * 0.84, Y + y, 0.21], {farbe: GR, dreh: [0, Math.PI / 2, 0]});}}
  h.schild(wa, {text: 'POLIZEI', farbe: BD, sperr: 0.06, gross: 0.9}, [1.4, 0.42], [X, Y - 1.5, 0.985], {dreh: [-Math.PI / 2, 0, 0]}); h.schild(wa, {text: 'POLIZEI', farbe: '#ffffff', sperr: 0.08, gross: 0.95}, [1.5, 0.24], [X - 0.96, Y, 0.68], {dreh: L90});

  // ---------- Fall: Jede Achse kippt nach links (−x): das Erdgeschoss klappt um wie ein Parallelogramm, das Obergeschoss reitet darauf ----------
  const P = globalThis.PP || {a: 0.9, rb: 0.3, ro: 0.45, wo: 0.4, w0: 0.7, vo: 2, dreh: 0.8, bf: 0.75};
  h.frei = () => Infinity; h.dreh = P.dreh; h.luft = 0.08;
  h.K.forEach(k => {const [x, y, z] = k.p, i = +k.g[1]; if (/^b\d/.test(k.g)) {const quer = y > 1 && y < 8.5 && z < Z2, a = quer ? P.a : 0.5, b = y < 1 ? P.bf : y > 8.5 ? -P.bf : 0; k.w = [b, -a, 0]; k.v = [-a * z, -b * z, 0]; k.reib = P.rb;}
    if (/^o\d/.test(k.g)) {k.v = [-P.vo, 0, 0]; k.w = [0, i ? -P.wo : -P.w0, 0]; k.reib = P.ro;}});
  return h;}
