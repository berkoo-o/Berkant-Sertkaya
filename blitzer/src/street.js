// Dieselbe Blitzer-Straße für die Stiltests 1–4. Der Stil liefert nur die Bausteine (K.box, K.cyl, K.ball, K.prism, K.plate, K.tree, K.coin, K.flash, K.base)
// und die Farben (K.C). Aufbau: Straße von links nach rechts, hinten Gehweg mit Blitzersäule, Häusern, Rathaus und Münzhaufen, vorne Gehweg und Wiese.
// Das rote Auto fährt nach links auf die Säule zu und wird gerade geblitzt; der rote Blitz ist der rote Faden.
import {winDraw, signDraw, clockDraw, T} from './common.js';
const PI = Math.PI;

export function buildStreet(K) {
  const {root: S, G, box, cyl, ball, prism, plate, C} = K;
  K.base(4.5, 3.0);
  // ---------------------------------------------------------------- Boden: Wiese hinten, Gehweg, Straße, Gehweg, Wiese vorne
  box(S, 4.3, 0.03, 0.78, C.grass, 0, 0, -1.03, {r: 0.012});
  box(S, 4.3, 0.045, 0.32, C.walk, 0, 0, -0.46, {r: 0.012});
  box(S, 4.3, 0.02, 0.6, C.road, 0, 0, 0, {r: 0.006, flat: 1});
  box(S, 4.3, 0.045, 0.26, C.walk, 0, 0, 0.43, {r: 0.012});
  box(S, 4.3, 0.03, 0.82, C.grass, 0, 0, 0.97, {r: 0.012});
  for (let x = -1.95; x < 2.1; x += 0.34) if (Math.abs(x + 1.45) > 0.3) box(S, 0.17, 0.006, 0.026, C.line, x, 0.02, 0, {r: 0.002, flat: 1});
  for (let i = 0; i < 6; i++) box(S, 0.26, 0.006, 0.05, C.line, -1.45, 0.02, -0.25 + i * 0.1, {r: 0.002, flat: 1});        // Zebrastreifen

  // ---------------------------------------------------------------- Blitzersäule auf dem hinteren Gehweg (Fenster zeigen nach rechts, zum Auto)
  const BX = -0.62, BZ = -0.46, B0 = 0.045;
  box(S, 0.17, 0.82, 0.17, C.pillar, BX, B0, BZ, {r: 0.02});
  box(S, 0.19, 0.035, 0.19, C.dark, BX, B0 + 0.82, BZ, {r: 0.012});
  box(S, 0.175, 0.05, 0.175, C.dark, BX, B0 + 0.08, BZ, {r: 0.008, flat: 1});
  box(S, 0.014, 0.12, 0.11, C.dark, BX + 0.088, B0 + 0.56, BZ, {r: 0.004, flat: 1});          // Kamerafenster
  box(S, 0.014, 0.09, 0.11, C.dark, BX + 0.088, B0 + 0.38, BZ, {r: 0.004, flat: 1});          // Blitzfenster
  K.flash(S, BX + 0.1, B0 + 0.425, BZ);

  // ---------------------------------------------------------------- Autos
  function car(x, z, ry, col, o = {}) {const g = G(S, x, 0.02, z, ry);
    box(g, 0.5, 0.1, 0.24, col, 0, 0.035, 0, {r: 0.04, flat: 1});
    box(g, 0.27, 0.08, 0.2, C.glass, -0.03, 0.13, 0, {r: 0.02, flat: 1, glass: 1});
    box(g, 0.29, 0.03, 0.22, col, -0.03, 0.205, 0, {r: 0.014});
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.05, 0.04, C.tire, sx * 0.16, 0.05, sz * 0.105, {axis: 'z'});
    for (const sz of [-1, 1]) {box(g, 0.012, 0.025, 0.045, C.light, 0.25, 0.085, sz * 0.08, {r: 0.006, flat: 1}); box(g, 0.012, 0.022, 0.04, C.tail, -0.25, 0.09, sz * 0.08, {r: 0.006, flat: 1});}
    if (o.driver) {ball(g, 0.032, C.skin, 0.0, 0.17, -0.04);}
    return g;}
  car(0.08, -0.15, PI, C.carA, {driver: 1});          // fährt nach links, auf die Säule zu
  car(1.45, 0.15, 0, C.carB);                          // fährt nach rechts weg
  car(-1.95, 0.15, 0, C.carC);

  // ---------------------------------------------------------------- Schild „50“ vor der Säule (zum Betrachter gedreht)
  cyl(S, 0.012, 0.5, C.pole, 1.92, 0.045, -0.5);
  plate(S, 0.2, 0.2, signDraw(C.ring), 1.92, 0.5, -0.488, {ry: 0.55, round: 1, px: 512});

  // ---------------------------------------------------------------- Häuser hinten links
  const houses = [[-1.88, 0.46, 0.5, C.house[0], C.roof[0], 2], [-1.3, 0.5, 0.66, C.house[1], C.roof[1], 3], [-0.98, 0.34, 0.42, C.house[2], C.roof[0], 2]];
  for (const [x, w, h, col, rc, rows] of houses) {const z = -1.06, d = 0.42;
    box(S, w, h, d, col, x, 0.03, z, {r: 0.02});
    prism(S, w + 0.04, 0.2, d + 0.04, rc, x, 0.03 + h, z);
    plate(S, w - 0.06, h - 0.1, winDraw(K.hex(col), C.win, Math.round(w / 0.16), rows, C.winFrame), x, 0.03 + h / 2 + 0.02, z + d / 2 + 0.004, {px: 600});}
  // ---------------------------------------------------------------- Rathaus hinten rechts mit Uhrturm, davor der Münzhaufen
  {const x = 0.98, z = -1.06, w = 1.06, d = 0.44, h = 0.48;
    box(S, w, h, d, C.rathaus, x, 0.03, z, {r: 0.02});
    box(S, w + 0.05, 0.035, d + 0.05, C.rathausTrim, x, 0.03 + h, z, {r: 0.01});
    box(S, 0.26, 0.36, 0.26, C.rathaus, x, 0.03 + h + 0.035, z - 0.02, {r: 0.015});
    prism(S, 0.3, 0.16, 0.3, C.rathausRoof, x, 0.03 + h + 0.395, z - 0.02, {pyramid: 1});
    plate(S, 0.16, 0.16, clockDraw(), x, 0.03 + h + 0.24, z - 0.02 + 0.134, {round: 1, px: 300});
    // Fenster links und rechts, in der Mitte Säulen, Treppe und Giebelband mit Schrift (ohne Fenster dahinter)
    for (const sx of [-1, 1]) plate(S, 0.34, 0.36, winDraw(K.hex(C.rathaus), C.win, 2, 2, C.winFrame), x + sx * 0.33, 0.03 + 0.25, z + d / 2 + 0.004, {px: 500});
    box(S, 0.3, 0.06, 0.06, C.rathausTrim, x, 0.03 + 0.36, z + d / 2 + 0.03, {r: 0.008});
    plate(S, 0.27, 0.045, (g, w2, h2) => {g.fillStyle = K.hex(C.rathausTrim); g.fillRect(0, 0, w2, h2); T(g, 'RATHAUS', w2 / 2, h2 * 0.55, `800 ${Math.round(h2 * 0.72)}px "Inter Tight"`, C.ink);}, x, 0.03 + 0.39, z + d / 2 + 0.061, {px: 700});
    for (const cx of [-0.11, -0.037, 0.037, 0.11]) cyl(S, 0.016, 0.3, C.rathausTrim, x + cx, 0.06, z + d / 2 + 0.03);
    box(S, 0.36, 0.03, 0.1, C.rathausTrim, x, 0.03, z + d / 2 + 0.04, {r: 0.006});
    box(S, 0.12, 0.2, 0.01, C.door, x, 0.06, z + d / 2 + 0.006, {r: 0.004, flat: 1});}
  // Münzhaufen zwischen Säule und Rathaus (die Einnahmen)
  {const cx = 0.12, cz = -0.86; const stacks = [[-0.14, -0.02, 7], [0, -0.06, 11], [0.14, 0.0, 8], [0.06, 0.1, 5], [-0.08, 0.11, 4], [0.2, 0.13, 3]];
    for (const [dx, dz, n] of stacks) for (let i = 0; i < n; i++) K.coin(S, cx + dx + (R1() - 0.5) * 0.006, 0.03 + i * K.coinH, cz + dz + (R1() - 0.5) * 0.006);
    for (const [dx, dz, a] of [[-0.24, 0.16, 0.5], [0.3, -0.06, 1.1], [-0.2, -0.14, 2.2]]) K.coin(S, cx + dx, 0.03, cz + dz, {lie: a});}

  // ---------------------------------------------------------------- Bäume, Büsche, Laterne, Passantin
  K.tree(S, -0.33, -1.0, 1.0); K.tree(S, -2.02, -0.72, 0.85); K.tree(S, 1.98, -0.85, 0.95); K.tree(S, -1.9, 1.05, 0.9); K.tree(S, 1.92, 1.0, 1.0);
  for (const [x, z, s] of [[-0.18, -0.68, 0.07], [0.44, -0.7, 0.06], [-1.6, 0.85, 0.08], [-1.0, 1.15, 0.07], [0.3, 1.0, 0.07], [1.3, 1.15, 0.08], [0.95, 0.82, 0.06]]) ball(S, s, C.bush, x, 0.03 + s * 0.6, z, {squash: 0.75});
  {const x = -0.15, z = 0.46; cyl(S, 0.035, 0.12, C.pants, x, 0.045, z); cyl(S, 0.045, 0.13, C.shirt, x, 0.16, z); ball(S, 0.04, C.skin, x, 0.33, z); ball(S, 0.042, C.hair, x, 0.345, z - 0.006, {squash: 0.7});}
  // Fahrradständer mit Fahrrad am vorderen Gehweg
  {const x = 1.05, z = 0.44; for (const sx of [-1, 1]) cyl(S, 0.05, 0.01, C.tire, x + sx * 0.08, 0.1, z, {axis: 'z', ring: 1});
    box(S, 0.17, 0.012, 0.012, C.bike, x, 0.13, z, {r: 0.004, flat: 1}); box(S, 0.012, 0.07, 0.012, C.bike, x - 0.05, 0.1, z, {r: 0.004, flat: 1}); box(S, 0.04, 0.012, 0.03, C.dark, x - 0.05, 0.172, z, {r: 0.005, flat: 1});}

}
let s1 = 7; const R1 = () => (s1 = (s1 * 16807) % 2147483647) / 2147483647;
