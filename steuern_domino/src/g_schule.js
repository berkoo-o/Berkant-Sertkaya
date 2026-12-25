// Grundschule: zwei Geschosse aus honigfarbenen Klötzen, Schieferdach, Uhrgiebel mit Schild „SCHULE“, dahinter vier Klassenzimmer wie in einer Puppenstube.
// Fall 1 (0 … 1,7 s): Die rote Sockelreihe fliegt heraus, die Vorderwand klappt als Ganzes auf den Gehweg und gibt den Blick in die Klassen frei. Der Uhrgiebel gehört zum Dach und bleibt oben.
// Fall 2 (ab 2,05 s): Die rote Mittelsäule wird herausgezogen, die Decken knicken in der Mitte ein, der Uhrgiebel sinkt hinein und die Seiten klappen wie ein Kartenhaus darüber zusammen.
import {Haus} from './haus.js'; import {ROT} from './plan.js';
const HON = '#e0b679', HON2 = '#e8c48d', C = '#f1e9da', C2 = '#e6dac4', HOLZ = '#d9b07c', SCH = '#52606e', SCH2 = '#5a6877', ANT = '#3c444d', GLAS = '#4e6a7c', BLAU = '#3f6fa3', GELB = '#e9b949', SALB = '#9db89a', PFL = '#8a5583', LAUB = '#7faf6a', TAFEL = '#2f5a47', KREIDE = '#f4f3ec';
const F0 = 0.5, LH = 3.25, D = 0.25, F1 = F0 + LH + D, ZD = F1 + LH, OBEN = ZD + D, YW = 3.3, PI = Math.PI;      // Fußböden, lichte Höhe, Deckendicke, Unterkante der oberen Decke, Dachfuß, Tafelwand
// Kreidebilder (malen läuft nur im Browser)
const kreide = zeilen => (g, w, h) => {g.fillStyle = KREIDE; g.textAlign = 'center'; g.textBaseline = 'middle'; const n = zeilen.length, fs = h * (n > 1 ? 0.44 : 0.62); zeilen.forEach((z, i) => {g.font = `600 ${fs}px "Inter Tight"`; g.letterSpacing = `${fs * 0.05}px`; g.fillText(z, w / 2, h * (i + 0.5) / n + fs * 0.04, w * 0.94);});};
const haeuschen = (g, w, h) => {const u = h / 10; g.strokeStyle = KREIDE; g.lineWidth = u * 0.42; g.lineJoin = g.lineCap = 'round'; g.beginPath(); g.moveTo(7 * u, 9 * u); g.lineTo(7 * u, 4.6 * u); g.lineTo(10.4 * u, 1.4 * u); g.lineTo(13.8 * u, 4.6 * u); g.lineTo(13.8 * u, 9 * u); g.closePath(); g.moveTo(7 * u, 4.6 * u); g.lineTo(13.8 * u, 4.6 * u); g.moveTo(9.4 * u, 9 * u); g.lineTo(9.4 * u, 6.4 * u); g.lineTo(11.4 * u, 6.4 * u); g.lineTo(11.4 * u, 9 * u); g.stroke();
  g.strokeStyle = '#f0cf6a'; const sx = 20 * u, sy = 4 * u; g.beginPath(); g.arc(sx, sy, 1.5 * u, 0, 7); for (let i = 0; i < 8; i++) {const a = i * PI / 4; g.moveTo(sx + Math.cos(a) * 2.3 * u, sy + Math.sin(a) * 2.3 * u); g.lineTo(sx + Math.cos(a) * 3.2 * u, sy + Math.sin(a) * 3.2 * u);} g.stroke();};
const zifferblatt = (g, w) => {const r = w / 2; g.translate(r, r); g.strokeStyle = g.fillStyle = ANT; g.lineCap = 'round'; for (let i = 0; i < 12; i++) {g.lineWidth = w * (i % 3 ? 0.022 : 0.045); g.beginPath(); g.moveTo(0, -r * 0.88); g.lineTo(0, -r * (i % 3 ? 0.78 : 0.7)); g.stroke(); g.rotate(PI / 6);}
  for (const [a, l, b] of [[8, 0.42, 0.075], [12, 0.66, 0.05]]) {g.save(); g.rotate(a * PI / 6); g.lineWidth = w * b; g.beginPath(); g.moveTo(0, r * 0.1); g.lineTo(0, -r * l); g.stroke(); g.restore();} g.beginPath(); g.arc(0, 0, r * 0.08, 0, 7); g.fill();};

export function bauen() {
  const h = new Haus('schule'); h.dauer = 9;
  // Fenster durch die ganze Wand (von innen und außen gleich): Scheibe, Rahmen, Sprossen. laengs 'x' = Vorderwand, 'y' = Seitenwand; d = Wandstärke
  const fenster = (k, laengs, x, y, z, b, hh, d, sprossen = 1) => {const t = (l, dick, hz, dl, dz, farbe, mat) => h.deko(k, 'box', laengs === 'x' ? [l, dick, hz] : [dick, l, hz], laengs === 'x' ? [x + dl, y, z + dz] : [x, y + dl, z + dz], {farbe, mat});
    t(b, d + 0.05, hh, 0, 0, GLAS, 'glas'); for (const s of [-1, 1]) t(0.13, d + 0.15, hh + 0.13, s * b / 2, -0.065, C); t(b + 0.13, d + 0.15, 0.13, 0, hh - 0.065, C); t(b + 0.36, d + 0.26, 0.13, 0, -0.13, C);
    for (let i = 1; i <= sprossen; i++) t(0.09, d + 0.11, hh, -b / 2 + i * b / (sprossen + 1), 0, C); t(b, d + 0.11, 0.09, 0, hh * 0.64, C);};

  // ---------- Fundament und rote Sockelreihe (Welle von der Mitte nach außen) ----------
  h.stein('box', [17.1, 9.25, F0], [0, 5.125, 0], {farbe: C2, mat: 'stein', fest: true}); h.stein('box', [15.96, 2.8, 0.02], [0, 1.9, F0], {farbe: HOLZ, mat: 'holz', fest: true, rund: 0.005});
  const zieh = (x, i) => ({farbe: ROT, g: 'rot', t0: Math.abs(i) * 0.03, reib: 0.9, zug: {v: [x * 0.12, -8 - (Math.abs(i) % 2) * 0.7, 4.5], dauer: 0.12}, w: [5, 0, -Math.sign(x) * 1.5]});
  h.stein('box', [1.2, 0.5, 1.38], [0, 0.25, 0], {...zieh(0, 0), w: [4, 0, 1]});
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) {const x = s * (1.92 + 0.825 + i * 1.65); h.stein('box', [1.64, 0.5, 0.78], [x, 0.25, 0], zieh(x, s * (i + 1)));}

  // ---------- Vorderwand: vier hohe Fenstertafeln und das Portal; kippt um die Fußkante ----------
  const YV = 0.3, TV = 0.4, Z1 = 0.8, Z2 = 3.86, Z3 = ZD - 0.02, bunt = [GELB, BLAU, LAUB, PFL];
  for (const s of [-1, 1]) for (let i = 0; i < 2; i++) {const x = s * (2.3 + 1.525 + i * 3.05), k = h.verbund([['box', [3.04, TV, Z2 - Z1], [x, YV, Z1], {farbe: i ? HON : HON2}], ['box', [3.04, TV, Z3 - Z2], [x, YV, Z2], {farbe: i ? HON2 : HON}]], {g: s < 0 ? 'vl' : 'vr', prall: 0});      // je Seite zwei hohe Tafeln
    for (const [e, z] of [Z1, Z2].entries()) {fenster(k, 'x', x, YV, z + 1.0, 2.1, 1.72, TV, 2); h.deko(k, 'box', [2.1, TV + 0.08, 0.5], [x, YV, z + 0.28], {farbe: bunt[(e * 2 + i + (s > 0 ? 1 : 0)) % 4]});}
    h.deko(k, 'box', [3.04, 0.56, 0.2], [x, YV - 0.02, Z2 - 0.06], {farbe: C}); h.deko(k, 'box', [3.04, 0.6, 0.2], [x, YV - 0.05, Z3 + 0.01], {farbe: C});}
  const po = h.verbund([['box', [4.58, TV, Z2 - 2.52], [0, YV, 2.51]], ['box', [4.58, TV, Z3 - Z2], [0, YV, Z2]], ...[-1, 1].map(s => ['box', [0.4, TV, 1.71], [s * 2.09, YV, 0.8]]), ['box', [1.2, TV, 1.11], [0, YV, 1.4]], ...[-1, 1].map(s => ['box', [1.27, 0.3, 2.45], [s * 1.245, YV, 0.06], {farbe: BLAU}])], {farbe: C, g: 'vm', prall: 0});
  for (const s of [-1, 1]) {h.deko(po, 'box', [0.74, 0.36, 1.0], [s * 1.245, YV, 1.25], {farbe: GLAS, mat: 'glas'}); h.deko(po, 'box', [0.74, 0.34, 0.5], [s * 1.245, YV, 0.4], {farbe: '#4f80b4'}); h.deko(po, 'kugel', [0.14, 0.14, 0.14], [s * 0.76, YV - 0.2, 1.05], {farbe: GELB});}
  h.deko(po, 'box', [4.7, 0.95, 0.18], [0, YV - 0.12, 2.62], {farbe: GELB}); for (const x of [-1.42, 0, 1.42]) fenster(po, 'x', x, YV, Z2 + 0.85, 1.0, 1.95, TV, 0);
  h.deko(po, 'box', [4.58, 0.56, 0.2], [0, YV - 0.02, Z2 - 0.06], {farbe: C2}); h.deko(po, 'box', [4.58, 0.6, 0.2], [0, YV - 0.05, Z3 + 0.01], {farbe: C2});
  // Alle Teile kippen gemeinsam; losgelassen wird jedes, sobald es auf den liegenden Dominosteinen (links und Mitte) oder auf dem Boden (rechts) ankommt
  for (const [g, bis] of [['vm', 1.12], ['vl', 1.35], ['vr', 1.5]]) h.kippen(g, [0, 0.1, 0], [1, 0, 0], {t0: 0.16, w0: 1.0, bis, hoehe: 16});

  // ---------- Decken, Wände, rote Mittelsäule ----------
  for (const s of [-1, 1]) {
    for (const [z, g] of [[F1 - D, 'decke1'], [ZD, 'decke2']]) {const k = h.stein('box', [8.37, 9.1, D], [s * 4.215, 5.05, z], {farbe: HOLZ, mat: 'holz', g, reib: 0.12}); h.deko(k, 'box', [8.37, 0.06, D - 0.05], [s * 4.215, 0.49, z + 0.025], {farbe: C});}
    for (let e = 0; e < 2; e++) {const z = e ? F1 : F0;
      for (let j = 0; j < 3; j++) {const y = 0.5 + 1.515 + j * 3.03, k = h.stein('box', [0.4, 3.02, LH], [s * 8.2, y, z], {farbe: (e + j) % 2 ? HON2 : HON, g: 'seite', reib: 0.1}); fenster(k, 'y', s * 8.2, y, z + 0.95, 1.8, 1.6, 0.4);}
      for (let j = 0; j < 2; j++) h.stein('box', [3.98, 0.4, LH - 0.05], [s * (2.0 + j * 4.0), 9.4, z], {farbe: (e + j) % 2 ? HON : HON2, g: 'hinten', reib: 0.05});}}
  h.stein('box', [0.9, 0.9, LH], [0, 0.98, F0], {farbe: ROT, g: 'saeule', zug: {v: [0.4, -8, 0.4], dauer: 0.2}, w: [1.5, 0, 0.5]}); h.stein('box', [0.9, 0.9, LH], [0, 0.98, F1], {farbe: ROT, g: 'saeule', zug: {v: [-0.4, -8, 1.0], dauer: 0.2}, w: [2.5, 0, -0.5]});

  // ---------- Klassenzimmer ----------
  const klasse = (s, F, wand, stuhl, was) => {const g = 'moebel', X = x => s * x;
    const w = h.stein('box', [7.94, 0.25, LH - 0.04], [X(3.99), YW + 0.125, F], {farbe: wand, g: 'tafelwand', reib: 0.05}), tx = X(s < 0 ? 4.45 : 4.1);
    h.deko(w, 'box', [3.7, 0.1, 1.4], [tx, YW - 0.03, F + 0.72], {farbe: HOLZ, mat: 'holz'}); h.deko(w, 'box', [3.5, 0.1, 1.2], [tx, YW - 0.05, F + 0.82], {farbe: TAFEL, mat: 'matt'}); h.deko(w, 'box', [3.7, 0.2, 0.07], [tx, YW - 0.1, F + 0.7], {farbe: HOLZ, mat: 'holz'});
    h.schild(w, {malen: was}, [3.3, 1.1], [tx, YW - 0.105, F + 1.42], {rauh: 0.9}); h.deko(w, 'box', [0.3, 0.1, 0.06], [tx + 0.9, YW - 0.13, F + 0.77], {farbe: '#fff'}); h.deko(w, 'box', [0.24, 0.1, 0.1], [tx - 1.2, YW - 0.13, F + 0.77], {farbe: GELB});
    for (const [dx, dz, c] of [[2.35, 1.25, GELB], [2.35, 0.75, BLAU]]) h.deko(w, 'box', [0.46, 0.05, 0.42], [tx - s * dx, YW - 0.015, F + dz], {farbe: c});      // Kinderbilder neben der Tafel
    for (const [ty, sy] of [[1.52, 0.93], [2.62, 2.06]]) for (const tx of [2.15, 4.25, 6.35]) {const x = X(tx), a = (ty > 2 ? 1 : -1);
        const t = h.verbund([['box', [1.4, 0.6, 0.08], [x, ty, F + 0.62], {farbe: '#efd2a0', mat: 'holz'}], ['box', [0.09, 0.5, 0.62], [x - 0.58, ty, F]], ['box', [0.09, 0.5, 0.62], [x + 0.58, ty, F]]], {farbe: C, g, leicht: 0.6});
        h.deko(t, 'box', [0.32, 0.24, 0.04], [x - 0.22 * a, ty - 0.04, F + 0.7], {farbe: [BLAU, GELB, LAUB][(Math.round(tx) + (ty > 2 ? 1 : 0)) % 3], dreh: [0, 0, 0.2 * a]});
        h.verbund([['box', [0.6, 0.44, 0.08], [x, sy, F + 0.36]], ['box', [0.6, 0.08, 0.5], [x, sy - 0.18, F + 0.44]], ['box', [0.07, 0.4, 0.36], [x - 0.24, sy, F], {farbe: C}], ['box', [0.07, 0.4, 0.36], [x + 0.24, sy, F], {farbe: C}]], {farbe: stuhl, g, leicht: 0.6});}
    // Bücherregal mit Globus
    const rx = X(s < 0 ? 1.15 : 7.2), r = h.stein('box', [1.1, 0.28, 1.15], [rx, YW - 0.16, F], {farbe: C2, g, leicht: 0.6}); for (const z of [0.1, 0.62]) {h.deko(r, 'box', [0.96, 0.06, 0.44], [rx, YW - 0.29, F + z], {farbe: '#8a6f52'}); [BLAU, GELB, LAUB, PFL, SALB, GELB].forEach((c, i) => h.deko(r, 'box', [0.12, 0.08, 0.3 + (i * 7 % 3) * 0.05], [rx - 0.36 + i * 0.14, YW - 0.31, F + z], {farbe: c}));}
    h.deko(r, 'zyl', [0.26, 0.26, 0.07], [rx, YW - 0.16, F + 1.15], {farbe: HOLZ, mat: 'holz'}); h.deko(r, 'kugel', [0.5, 0.5, 0.5], [rx, YW - 0.16, F + 1.22], {farbe: BLAU}); for (const [dx, dz, b] of [[-0.08, 0.2, 0.3], [0.1, 0.06, 0.26]]) h.deko(r, 'kugel', [b, b, b], [rx + dx, YW - 0.29, F + 1.22 + dz], {farbe: LAUB});};
  klasse(-1, F0, '#cfdcc3', GELB, kreide(['1 + 1 = 2'])); klasse(1, F0, '#e4cfdf', BLAU, haeuschen); klasse(-1, F1, '#f3dfa8', BLAU, kreide(['A B C'])); klasse(1, F1, '#c2d5e6', GELB, kreide(['3 + 4 = 7']));
  for (const F of [F0, F1]) h.stein('box', [0.24, 1.84, LH - 0.04], [0, 1.46 + 0.92, F], {farbe: C, g: 'trennwand', leicht: 0.6, reib: 0.05});

  // ---------- Dach: vier Schieferklötze, in der Mitte der Uhrgiebel mit Schild ----------
  const YD = 4.95, TD = 10.3, HD = 2.1, NEI = Math.atan(HD / (TD / 2));
  for (const s of [-1, 1]) for (let i = 0; i < 2; i++) {const x = s * (2.34 + 1.6 + i * 3.21), kam = s < 0 && i === 1, k = h.verbund([['prisma', [3.2, TD, HD], [x, YD, OBEN]], ...(kam ? [['box', [0.8, 0.8, 1.6], [x, YD + 1.6, OBEN + 1.3], {farbe: HON, rund: 0.035}]] : [])], {farbe: i ? SCH2 : SCH, g: 'dach', leicht: 0.45});
    if (kam) h.deko(k, 'box', [0.96, 0.96, 0.16], [x, YD + 1.6, OBEN + 2.84], {farbe: C}); h.deko(k, 'halb', [3.2, 0.34, 0.17], [x, YD, OBEN + HD - 0.09], {farbe: ANT});
    h.deko(k, 'box', [3.2, 0.12, 0.2], [x, YD - TD / 2 + 0.02, OBEN - 0.02], {farbe: ANT});
    const yf = 2.35, zf = OBEN + HD * (yf - (YD - TD / 2)) / (TD / 2); h.deko(k, 'box', [1.25, 1.35, 0.14], [x, yf, zf - 0.05], {farbe: C, dreh: [NEI, 0, 0]}); h.deko(k, 'box', [1.0, 1.1, 0.16], [x, yf, zf - 0.04], {farbe: GLAS, mat: 'glas', dreh: [NEI, 0, 0]});}
  const HG = 1.45, GG = 2.45, g1 = h.verbund([['box', [4.6, 4.9, HG], [0, 2.45, OBEN]], ['prisma', [0.5, 4.6, GG - 0.18], [0, 0.25, OBEN + HG], {dreh: [0, 0, PI / 2]}], ['prisma', [4.75, 5.1, GG], [0, 2.56, OBEN + HG], {farbe: SCH, dreh: [0, 0, PI / 2]}]], {farbe: C, g: 'giebel', leicht: 0.6});
  h.stein('keil', [4.62, TD / 2 - 0.1, HD], [0, YD + TD / 4 + 0.05, OBEN], {farbe: SCH2, g: 'giebel', leicht: 0.45, dreh: [0, 0, PI]});      // Rückseite des Dachs hinter dem Giebel
  h.deko(g1, 'box', [4.72, 0.14, 0.16], [0, -0.02, OBEN + HG - 0.1], {farbe: GELB}); h.schild(g1, {text: 'SCHULE', farbe: '#7a5a2f', sperr: 0.1, gross: 0.95}, [4.3, 1.0], [0, -0.012, OBEN + 0.68]);
  h.deko(g1, 'zyl', [1.62, 1.62, 0.14], [0, -0.02, OBEN + HG + 0.86 - 0.07], {farbe: ANT, dreh: [PI / 2, 0, 0]}); h.deko(g1, 'zyl', [1.42, 1.42, 0.18], [0, -0.02, OBEN + HG + 0.86 - 0.09], {farbe: '#fffaf0', dreh: [PI / 2, 0, 0]}); h.schild(g1, {malen: zifferblatt}, [1.4, 1.4], [0, -0.125, OBEN + HG + 0.86], {dichte: 260});

  // ---------- Ablauf ----------
  const LOS = 2.05; h.frei = k => ({rot: 0, saeule: LOS, trennwand: LOS + 0.1, tafelwand: LOS + 0.06, hinten: LOS + 0.06, decke1: LOS + 0.24, decke2: LOS + 0.24, giebel: LOS + 0.24, dach: LOS + 0.24, moebel: LOS + 0.24, seite: LOS + 0.9}[k.g] ?? Infinity);
  // Anfangsschwung: Platte dreht um ihre Fußkante (w um die Kante, v der Mitte passend dazu)
  h.K.forEach(k => {const s = Math.sign(k.p[0]), r = LH / 2; if (k.g === 'tafelwand') {k.w = [-2, 0, 0]; k.v = [0, 2 * r, 0];} if (k.g === 'trennwand') {const u = k.p[2] < F1 ? 1 : -1; k.w = [0, u * 2.4, 0]; k.v = [u * 2.4 * r, 0, 0];} if (k.g === 'hinten') {k.w = [2, 0, 0]; k.v = [0, -2 * r, 0];} if (k.g === 'seite') {k.w = [0, -s * 0.7, 0]; k.v = [-s * 0.7 * r, 0, 0];}}); return h;}
