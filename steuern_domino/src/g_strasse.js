// Straßenkreuzung, die wegbricht: neun saubere Asphaltplatten auf roten Steinen über einem Schacht. Mitte des Lochs = (0, 0), Stadt (18, 54,75).
// Fall: Der letzte Dominostein trifft die hintere Kante, die roten Steine purzeln weg, die Platten kippen Reihe für Reihe von hinten nach vorn in den Schacht.
import {Haus} from './haus.js'; import {ROT} from './plan.js';
export function bauen() {
  const h = new Haus('strasse'); h.dauer = 5; h.dreh = 0.9; h.tief = -2.6; const T = -2.6, OK = -0.06, DICK = 0.4, UK = OK - DICK, AS = '#6d7580', WEISS = '#f4f1ea';
  // Schacht: Boden und vier Wände aus sauberen Schichten (1,5 cm vor der Lochkante, damit nichts mit der Fahrbahn flimmert), oben die dunkle Tragschicht
  h.stein('box', [7.6, 7.5, 0.3], [0, 0, T - 0.3], {farbe: '#cdb596', mat: 'stein', fest: true});
  const S = [[0.72, '#c89a78', '#c0926f'], [0.7, '#d9b07c', '#d2a771'], [0.7, '#e6dac4', '#decfb5'], [0.4, '#565f6a', '#565f6a']], IX = 3.285, IY = 3.235, W = 0.5; let z = T;
  S.forEach(([hh, f, g], l) => {const o = {fest: true, mat: 'stein', reib: 0.15}, n = l % 2 ? 3 : 4;
    for (const s of [-1, 1]) for (let i = 0; i < n; i++) {const b = 2 * (IX + W) / n, t = 2 * IY / n; h.stein('box', [b, W, hh], [-IX - W + (i + 0.5) * b, s * (IY + W / 2), z], {...o, farbe: i % 2 ? f : g}); h.stein('box', [W, t, hh], [s * (IX + W / 2), -IY + (i + 0.5) * t, z], {...o, farbe: i % 2 ? g : f});} z += hh;});
  for (const s of [-1, 1]) {h.boden.push([[8, 30, 0.3], [s * 7.8, 0, OK - 0.3]], [[8, 8, 0.3], [0, s * 7.75, OK - 0.3]]);}      // Fahrbahn ringsum nur für die Physik
  // rote Steine auf jedem Kreuzungspunkt, am Rand an der Schachtwand
  const RX = [-2.92, -1.09, 1.09, 2.92], RY = [2.87, 1.075, -1.075, -2.87], HR = (UK - T) / 2;
  const ZIEH = [[0.5, -4.4], [-0.5, -4.4], [4.2, 0.8], [-4.2, 0.6]];      // Richtung je Reihe, so gewählt, dass sich die Steine nicht gegenseitig festklemmen
  RY.forEach((y, r) => RX.forEach((x, i) => {const t0 = r * 0.04 + (i % 2) * 0.02; let [vx, vy] = ZIEH[r]; if (x * vx > 4 && Math.abs(x) > 2) vx *= -0.7; for (const l of [0, 1]) {const k = h.stein('box', [0.56, 0.56, HR], [x, y, T + l * HR], {farbe: ROT, g: 'rot', rund: 0.05, t0, reib: 0.22,
    zug: {v: l ? [vx * 0.12, vy * 0.15, -1.2] : [vx, vy, 0], dauer: l ? 0.08 : 0.2}, w: l ? [-vy * 0.8, vx * 0.8, 1] : [-vy * 1.6, vx * 1.6, 0]}); h.K[k].koll[0].s = [0.52, 0.52, l ? HR - 0.08 : HR];}}));
  // Platten: die Mittellinien beider Straßen laufen darüber, in der Mitte ein Kanaldeckel (Zebrastreifen liegen im Umfeld außerhalb des Lochs)
  [2.15, 0, -2.15].forEach((y, r) => [-2.18, 0, 2.18].forEach((x, i) => {const w = [0.9, 1.2, 1.5][r], k = h.stein('box', [2.165, 2.135, DICK], [x, y, UK], {farbe: AS, mat: 'matt', g: 'platte', rund: 0.05, t0: 0.08 + r * 0.24 + i * 0.05, w: [w, 0, 0], v: [0, 0, -w * 1.07], reib: 0.4}); h.K[k].koll[0].s = [2.09, 2.05, 0.37];
    if (r !== 1 && i === 1) h.deko(k, 'box', [0.2, 1.4, 0.04], [x, y, OK - 0.012], {farbe: WEISS, rund: 0.01}); if (r === 1 && i !== 1) h.deko(k, 'box', [1.4, 0.2, 0.04], [x, y, OK - 0.012], {farbe: WEISS, rund: 0.01});
    if (r === 1 && i === 1) {h.deko(k, 'zyl', [1.0, 1.0, 0.04], [x, y, OK - 0.018], {farbe: '#4d555f', mat: 'metall', rauh: 0.6}); h.deko(k, 'zyl', [0.72, 0.72, 0.04], [x, y, OK - 0.005], {farbe: '#5d6673', mat: 'metall', rauh: 0.6});}}));      // Kanaldeckel in der Mitte
  h.frei = k => k.t0 ?? Infinity; return h;}
