// Feuerwache: Halle mit drei Toren und zurückgesetztem Obergeschoss, links vorn der hohe Schlauchturm auf einem einzigen roten Stein. Rechts daneben die Rettungswache auf türkisen Steinen (bleibt stehen).
// Fall: Der rote Turmfuß fliegt nach links heraus, der Turm kippt über die Dachkante wie ein Baum nach rechts und legt sich auf das Vordach. Beim Aufschlag springen die roten Steine unter den Torpfeilern heraus,
// der Balken mit dem Schild fällt nach vorn, das Dach klappt vorn herunter und das Obergeschoss purzelt hinterher. Das Löschfahrzeug bleibt heil.
import {Haus} from './haus.js'; import {ROT, TUERKIS} from './plan.js';
const C = '#f1e9da', C2 = '#e6dac4', H = '#d9b07c', T = '#c89a78', SF = '#5d6b7a', AN = '#3c444d', KU = '#79ad9b', GE = '#e9b949', GL = '#4e6a7c', METALL = '#b9c0c6', BLAU = '#2f7fd6';
const X0 = -5.55, X1 = 4.55, FELD = (X1 - X0) / 3, G = 4.3, D = 0.3, OG = 2.4, YO = 3.0, YH = 8.6;      // Halle: links, rechts, Torfeld, Oberkante Erdgeschoss, Deckendicke, Höhe und Vorderkante Obergeschoss, Rückseite
const P = globalThis.PAR || {BV: -4.4, BW: -2.2, DV: -2, DT: 0.24, OT: 0.02};
const SCHWER = 1.25;      // Spielzeug fällt etwas flotter als ein echtes Haus
const pendel = ({t0, w0, bis, hoehe}) => {let t = t0, a = 0, w = w0; const dt = 1 / 200; while (a < bis) {w += 1.5 * 9.81 * SCHWER / hoehe * Math.sin(a) * dt; a += w * dt; t += dt;} return t;};      // gleiche Rechnung wie in rechnen.mjs: Sekunde des Aufschlags
export function bauen() {
  const h = new Haus('feuerwehr'); h.dauer = 9; h.dreh = 0.6; h.schwer = SCHWER; h.boden.push([[2.4, 5.8, 2.6], [9.45, -2.35, 0]]);      // Hindernis: parkender Rettungswagen
  turm(h); halle(h); loeschfahrzeug(h, (X1 - FELD / 2 - 0.17), -0.9); rettungswache(h);
  const kipp = {t0: 0.08, w0: 0.7, bis: 1.53, hoehe: 11.5}, auf = pendel(kipp); h.kippen('turm', [X0 - 0.05, 0, G + D], [0, 1, 0], kipp);
  h.frei = k => k.g === 'fuss' ? 0 : k.g === 'rot' ? auf - 0.14 : k.g === 'front' ? auf - 0.02 : k.g === 'pfeiler' ? auf + 0.02 : k.g === 'decke' ? auf + P.DT : k.g === 'oben' ? auf + P.DT + P.OT : k.g === 'seite' ? auf + 0.06 : Infinity;
  return h;}

function turm(h) {const x = -7.0, y = 1.4, B = 2.8;      // Grundriss x −8,4 … −5,6, y 0 … 2,8
  h.stein('box', [2.7, 2.7, 1.7], [x, y - 0.05, 0], {farbe: ROT, g: 'fuss', rund: 0.06, zug: {v: [-5.4, -0.6, 0], dauer: 0.22}});
  for (let i = 0; i < 4; i++) {const z = 1.7 + i * 2.25, dach = i === 3 ? [['box', [B, B, 0.22], [x, y, 10.7], {farbe: C2}], ['pyramide', [2.7, 2.7, 2.1], [x, y, 10.92], {farbe: KU}]] : [], k = h.verbund([['box', [2.5, 2.5, 2.0], [x, y, z], {farbe: i % 2 ? H : T, mat: 'holz', rund: 0.05}], ['box', [B, B, 0.25], [x, y, z + 2.0], {farbe: C}], ...dach], {g: 'turm', leicht: 0.4, reib: 0.7});
    if (i < 3) for (const [b, t, dx, dy] of [[0.5, 0.1, 0, -1.25], [0.1, 0.5, -1.25, 0]]) {h.deko(k, 'box', [b, t, 1.2], [x + dx, y + dy, z + 0.42], {farbe: GL, mat: 'glas'}); h.deko(k, 'box', [b + (b > t ? 0.26 : 0.1), t + (b > t ? 0.1 : 0.26), 0.12], [x + dx, y + dy, z + 0.3], {farbe: C});}
    else for (const [b, t, dx, dy] of [[1.7, 0.1, 0, -1.25], [0.1, 1.7, -1.25, 0]]) for (let l = 0; l < 4; l++) h.deko(k, 'box', [b, t, 0.2], [x + dx, y + dy, z + 0.4 + l * 0.34], {farbe: AN});}      // oben Lüftungsschlitze, dort trocknen die Schläuche
  // die Dachpyramide gehört zum obersten Klotz, so rollt sie nicht weg
  h.deko(h.K.length - 1, 'kugel', [0.34, 0.34, 0.34], [x, y, 12.9], {farbe: GE, mat: 'metall'});}

function halle(h) {const xp = [0, 1, 2, 3].map(i => X0 + 0.34 + i * (X1 - X0 - 0.68) / 3), yp = 0.35, lichte = xp[1] - xp[0] - 0.68;
  // Vorderseite: vier Pfeiler auf roten Steinen, der Balken mit dem Schild, zwei geschlossene Tore
  xp.forEach((x, i) => {h.stein('box', [0.68, 0.7, 1.2], [x, yp, 0], {farbe: ROT, g: 'rot', zug: {v: [i === 0 ? 0.6 : i === 3 ? -0.6 : 0, -6 - (i % 2), 0], dauer: 0.16}, w: [4, 0, 0]}); h.stein('box', [0.68, 0.7, 2.0], [x, yp, 1.2], {farbe: C, g: 'pfeiler', zug: {v: [i === 3 ? -0.7 : 0, -3.2, 0], dauer: 0.16}, w: [1.4, 0, 0]});});
  const b = h.stein('box', [X1 - X0, 0.7, 1.1], [(X0 + X1) / 2, yp, 3.2], {farbe: AN, g: 'front', zug: {v: [0, P.BV, 0], dauer: 0.18}, w: [P.BW, 0, 0]}); h.schild(b, {text: 'FEUERWEHR', farbe: '#f6efe2', sperr: 0.14, gross: 0.86}, [8.6, 0.92], [(X0 + X1) / 2, yp - 0.36, 3.75]);
  for (let i = 0; i < 2; i++) {const x = (xp[i] + xp[i + 1]) / 2; for (let l = 0; l < 4; l++) {const k = h.stein('box', [lichte - 0.02, 0.2, 0.8], [x, yp, l * 0.8], {farbe: l % 2 ? '#66758a' : SF, g: 'front', rund: 0.03, zug: {v: [0, -2.2 - l * 0.7, 0], dauer: 0.16}, w: [0.9, 0, 0]});
      if (l === 2) for (let j = -1; j <= 1; j++) h.deko(k, 'box', [0.6, 0.06, 0.44], [x + j * 0.76, yp - 0.1, 1.78], {farbe: '#dfe9ee', mat: 'glas'}); if (l === 1) h.schild(k, {text: String(i + 1), farbe: '#f6efe2', gross: 0.95}, [0.7, 0.62], [x, yp - 0.105, 1.2]);}}
  // Seitenwände im Erdgeschoss (rechts bleiben sie stehen und schirmen die Rettungswache ab; die oberste Reihe fehlt dort, damit die Decke fallen kann, das sieht von vorn links niemand) und die Rückwand
  for (const s of [-1, 1]) {const x = s < 0 ? X0 + 0.3 : X1 - 0.3; for (let l = 0; l < (s < 0 ? 3 : 2); l++) for (let j = s < 0 ? 1 : 0; j < 3; j++) {const y = 0.7 + 2.45 * (j + 0.5), hh = s < 0 ? G / 3 : 1.5, k = h.stein('box', [0.6, 2.45, hh], [x, y, l * hh], {farbe: (l + j) % 2 ? C : C2, g: 'seite', fest: s > 0, zug: {v: [-1.7 - l * 0.7, 0, 0], dauer: 0.24}, w: [0, -0.6, 0]});
      if (s < 0 && l === 1) {h.deko(k, 'box', [0.1, 1.3, 1.0], [x - 0.3, y, l * hh + 0.22], {farbe: GL, mat: 'glas'}); h.deko(k, 'box', [0.2, 1.6, 0.12], [x - 0.3, y, l * hh + 0.1], {farbe: C});}}}
  for (let l = 0; l < 3; l++) for (let j = 0; j < 4; j++) h.stein('box', [(X1 - X0) / 4, YH + 0.3 - 8.05, G / 3], [X0 + (j + 0.5) * (X1 - X0) / 4, (YH + 0.3 + 8.05) / 2, l * G / 3], {farbe: (l + j) % 2 ? C2 : C, fest: true});
  // Decke: je Torfeld eine große Platte vom Balken bis zur Rückwand; vorn ist sie das Vordach
  for (let i = 0; i < 3; i++) h.stein('box', [FELD, YH + 0.45, D], [X0 + (i + 0.5) * FELD, (YH + 0.45) / 2 - 0.15, G], {farbe: i % 2 ? '#8b98a4' : '#95a1ac', g: 'decke', leicht: 0.6, v: [0, 0, P.DV], w: [0.45, 0, 0], reib: 0.6});
  // Obergeschoss: ein Kranz großer Klötze mit Fenstern, darauf drei Dachplatten
  const Z = G + D, fb = (X1 - X0) / 6; for (let i = 0; i < 6; i++) {const x = X0 + (i + 0.5) * fb, k = h.stein('box', [fb, 0.6, OG], [x, YO + 0.3, Z], {farbe: i % 2 ? H : '#e0bb8b', mat: 'holz', g: 'oben', v: [-0.3, -1.6, -1.5], w: [0.9, 0, 0]}); fenster(h, k, x, YO, Z + 0.62, 1.0, 1.2);
    h.stein('box', [fb, 0.6, OG], [x, YH - 0.3, Z], {farbe: i % 2 ? '#e0bb8b' : H, mat: 'holz', g: 'oben', v: [-0.3, -1, -1], w: [0.5, 0, 0]});}
  const tl = (YH - YO - 1.2) / 2; for (const s of [-1, 1]) for (let j = 0; j < 2; j++) {const x = s < 0 ? X0 + 0.3 : X1 - 0.3, y = YO + 0.6 + (j + 0.5) * tl, k = h.stein('box', [0.6, tl, OG], [x, y, Z], {farbe: j ? H : '#e0bb8b', mat: 'holz', g: 'oben', v: [s < 0 ? -1 : -1.4, -0.6, -1.2], w: [0, s < 0 ? -0.4 : -0.5, 0]});
    if (s < 0) {h.deko(k, 'box', [0.1, 1.2, 1.2], [x - 0.3, y, Z + 0.62], {farbe: GL, mat: 'glas'}); h.deko(k, 'box', [0.22, 1.5, 0.12], [x - 0.3, y, Z + 0.5], {farbe: C});}}
  for (let i = 0; i < 3; i++) {const k = h.stein('box', [FELD + (i === 1 ? 0 : 0.15), YH - YO + 0.3, 0.3], [X0 + (i + 0.5) * FELD + (i - 1) * 0.075, (YO + YH) / 2, Z + OG], {farbe: i % 2 ? '#6b7988' : SF, g: 'oben', leicht: 0.5, v: [0, -0.8, -0.8]}); if (i === 1) {h.deko(k, 'zyl', [0.16, 0.16, 0.9], [-0.5, 5.6, Z + OG + 0.3], {farbe: METALL, mat: 'metall'}); h.deko(k, 'zyl', [1.1, 1.1, 0.16], [-0.5, 5.6, Z + OG + 1.1], {farbe: GE}); h.deko(k, 'kugel', [0.6, 0.6, 0.5], [-0.5, 5.6, Z + OG + 1.1], {farbe: GE});}}      // Sirene auf dem Dach
  // Innen: Spinde mit gelben Helmen an der Rückwand
  for (let i = 0; i < 6; i++) {const x = -4.6 + i * 0.92, k = h.stein('box', [0.86, 0.6, 1.9], [x, 7.74, 0], {farbe: i % 2 ? '#3f6fa3' : '#4a7bb0', fest: true}); h.deko(k, 'kugel', [0.6, 0.6, 0.5], [x, 7.74, 1.78], {farbe: GE});}}
const fenster = (h, k, x, y, z, b, hh) => {h.deko(k, 'box', [b, 0.1, hh], [x, y, z], {farbe: GL, mat: 'glas'}); h.deko(k, 'box', [b + 0.3, 0.22, 0.12], [x, y, z - 0.12], {farbe: C}); h.deko(k, 'box', [0.07, 0.14, hh], [x, y, z], {farbe: C});};

// Löschfahrzeug aus Klötzen, Blick nach −y; x = Mitte, y = Stoßstange vorn. Steht fest und bleibt heil.
function loeschfahrzeug(h, x, y) {const f = {fest: true, g: 'auto'}, B = 2.1, k = h.stein('box', [B - 0.2, 5.6, 0.4], [x, y + 2.9, 0.42], {...f, farbe: AN}), d = (s, p, o, form = 'box') => h.deko(k, form, s, [x + p[0], y + p[1], p[2]], o);
  h.stein('box', [B, 1.75, 1.0], [x, y + 1.0, 0.62], {...f, farbe: ROT, rund: 0.08}); h.stein('box', [B - 0.1, 1.6, 0.86], [x, y + 1.05, 1.62], {...f, farbe: ROT, rund: 0.12});      // Fahrerhaus
  h.stein('box', [B + 0.02, 3.75, 1.9], [x, y + 3.85, 0.62], {...f, farbe: ROT, rund: 0.06});      // Aufbau
  d([1.72, 0.1, 0.62], [0, 0.26, 1.72], {farbe: GL, mat: 'glas'}); d([B - 0.06, 0.95, 0.56], [0, 1.0, 1.74], {farbe: GL, mat: 'glas'});
  d([B + 0.06, 0.28, 0.34], [0, 0.12, 0.36], {farbe: '#f4f1ea'}); d([1.0, 0.1, 0.34], [0, 0.12, 0.86], {farbe: AN}); for (const s of [-1, 1]) {d([0.32, 0.1, 0.26], [s * 0.78, 0.12, 0.9], {farbe: '#fff4d6', mat: 'licht', glut: 0.9}); d([0.42, 0.36, 0.2], [s * 0.62, 0.8, 2.48], {farbe: BLAU, mat: 'licht', glut: 0.5, rund: 0.08}); d([0.12, 0.3, 0.42], [s * 1.16, 0.3, 1.72], {farbe: AN});}
  d([B + 0.08, 5.4, 0.16], [0, 3.0, 1.2], {farbe: '#f4f1ea'});      // heller Streifen rundum
  for (const yy of [1.05, 3.1, 4.65]) for (const s of [-1, 1]) {d([0.92, 0.92, 0.3], [s * 0.93, yy, 0.31], {farbe: '#2d3238', dreh: [0, Math.PI / 2, 0]}, 'zyl'); d([0.44, 0.44, 0.34], [s * 0.93, yy, 0.29], {farbe: METALL, mat: 'metall', dreh: [0, Math.PI / 2, 0]}, 'zyl');}
  for (let i = 0; i < 3; i++) for (const s of [-1, 1]) d([0.06, 1.0, 0.92], [s * 1.06, 2.65 + i * 1.18, 1.44], {farbe: METALL, mat: 'metall'});      // Rollläden
  for (const s of [-1, 1]) h.stein('box', [0.09, 3.9, 0.12], [x + s * 0.36, y + 3.6, 2.66], {...f, farbe: '#e8e4da'}); for (let i = 0; i < 9; i++) d([0.72, 0.07, 0.07], [0, 1.85 + i * 0.44, 2.69], {farbe: '#e8e4da'}); for (const yy of [2.4, 5.0]) d([0.9, 0.14, 0.16], [0, yy, 2.51], {farbe: AN});}      // Leiter

// Rettungswache: bezahlt von den Krankenkassen, steht auf türkisen Steinen und bleibt heil
function rettungswache(h) {const x0 = 6.2, x1 = 11.2, y0 = 0.8, y1 = 8, xm = (x0 + x1) / 2, f = {fest: true, g: 'rw'}, tx = 9.45, tb = 2.7;
  for (let i = 0; i < 5; i++) h.stein('box', [1, y1 - y0, 0.6], [x0 + i + 0.5, (y0 + y1) / 2, 0], {...f, farbe: TUERKIS, rund: 0.05});
  const y = y0 + 0.1, w = h.stein('box', [x1 - x0 - 0.2, y1 - y0 - 0.2, 3.3], [xm, (y0 + y1) / 2, 0.6], {...f, farbe: C}), d = h.stein('box', [x1 - x0 + 0.1, y1 - y0 + 0.1, 0.3], [xm, (y0 + y1) / 2, 3.9], {...f, farbe: C2});
  h.deko(d, 'box', [x1 - x0 - 0.5, y1 - y0 - 0.5, 0.1], [xm, (y0 + y1) / 2, 4.16], {farbe: '#b9c3c4'});
  for (let l = 0; l < 4; l++) {h.deko(w, 'box', [tb, 0.12, 0.6], [tx, y, 0.6 + l * 0.61], {farbe: l % 2 ? '#dfe5e6' : '#eef1f0', rund: 0.03}); if (l === 2) for (let j = -1; j <= 1; j++) h.deko(w, 'box', [0.6, 0.16, 0.34], [tx + j * 0.8, y, 1.95], {farbe: GL, mat: 'glas'});}
  h.deko(w, 'box', [0.9, 0.12, 1.95], [7.15, y, 0.6], {farbe: H, mat: 'holz'}); h.deko(w, 'box', [0.5, 0.16, 0.8], [7.15, y, 1.5], {farbe: GL, mat: 'glas'}); for (const yy of [2.6, 4.6, 6.6]) h.deko(w, 'box', [0.12, 1.1, 1.0], [x0 + 0.1, yy, 1.7], {farbe: GL, mat: 'glas'});
  const s = h.stein('box', [4.7, 0.2, 0.7], [xm, y - 0.05, 3.15], {...f, farbe: TUERKIS}); h.schild(s, {text: 'RETTUNGSWACHE', farbe: '#ffffff', sperr: 0.08, gross: 0.8}, [4.5, 0.62], [xm, y - 0.155, 3.5]);}
