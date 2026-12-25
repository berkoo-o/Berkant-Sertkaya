// Wo liegt jeder Tag in welcher Ansicht? Jede Lage gibt für einen Tag eine Pose zurück (oder null = nicht zu sehen). Zwischen den Lagen wandern die Tage selbst, dadurch gibt es keine Schnitte.
import {NULL, SLATE, TIEF, WARM, RED, BG, AM, mix, mixc, mixP, cl, ss, u01, oC, eIO, eWeg, feder, stoss} from './basis.js'; import {T, L} from './zeit.js';
const HELL = mixc(SLATE, WARM, .18), reihe = (j, n, w) => 84 + w / 2 + j * (800 - w) / (n - 1), P = (d, o) => ({...NULL, zahl: `${d.t}`, ...o});
export const HELD = ['2027-5-1', '2027-10-3', '2027-12-25', '2027-12-26'].map(k => AM[k]), URLAUB = ['2027-3-30', '2027-3-31', '2027-4-1', '2027-4-2', '2027-5-7', '2027-5-10', '2027-5-11', '2027-5-12', '2027-5-13', '2027-5-14'].map(k => AM[k]);
const A0 = AM['2027-3-26'].i, B0 = AM['2027-5-6'].i, inA = d => d.i >= A0 && d.i < A0 + 10, inB = d => d.i >= B0 && d.i < B0 + 12, nrU = d => URLAUB.indexOf(d);

// ---- Jahresraster: zwölf Monate zu drei Spalten ----
export const X0 = 84, Y0 = 572, BW = 250, BX = 275, BY = 200, PX = BW / 7, PY = 26, ROW0 = 46;
const raster = (d, m0, oy = Y0, by = BY, py = PY) => {const b = (d.y - 2027) * 12 + d.m - m0; return b < 0 || b > 11 ? null : {x: X0 + (b % 3) * BX + PX * (d.wt + .5), y: oy + (b / 3 | 0) * by + ROW0 + d.zeile * py};};
const ROT = {f: RED, fa: 1, zc: WARM, za: 1};
export {reihe}; export const ELF = [592, 195, 25];
export function jahr(d) {const q = raster(d, 0); if (!q) return null; if (d.fest) return P(d, {...q, x: q.x + (d.id === '2027-12-25' ? -15 : d.id === '2027-12-26' ? 3 : 0), w: 52, h: 46, r: 13, ...ROT, zp: 30, gl: .40}); return P(d, {...q, f: HELL, w: d.we ? 10 : 11, h: d.we ? 10 : 11, r: d.we ? 5 : 5.5, fa: d.we ? .30 : .90});}

// ---- drei echte Kalenderwochen untereinander ----
export const WX = i => reihe(i, 7, 102), WY = [752, 966, 1180], WO = ['2027-4-26', '2027-9-27', '2027-12-20'].map(k => AM[k].i);
export function wochen(d, t) {
  const z = WO.findIndex(a => d.i >= a && d.i < a + 7); if (z < 0) return null; const q = {x: WX(d.wt), y: WY[z], w: 102, h: 124, r: 25, zp: 52, za: 1}, n = HELD.indexOf(d);
  if (n >= 0) return P(d, {...q, ...ROT, gl: .26, k: 1 + .10 * stoss(t - T.lock[n], 2.6, 8) + .05 * stoss(t - T.we - n * .06, 2.4, 7)});
  return P(d, d.we ? {...q, f: WARM, fa: .05, zc: WARM, za: .5} : {...q, ra: .26, za: .8, zc: SLATE});
}

// ---- Pfingsten 2027 bis Karfreitag 2028: das Licht läuft Tag für Tag durch elf leere Monate ----
export const PF = AM['2027-5-17'], KF = AM['2028-4-14'], tag2zeit = i => mix(T.lauf[0], T.lauf[1], (i - PF.i) / (KF.i - PF.i));
export function elf(d, t) {
  const q = raster(d, 4, ...ELF); if (!q) return null; if (d === PF) return P(d, {...q, w: 52, h: 46, r: 13, ...ROT, zp: 30, gl: .4, k: 1 + .5 * Math.exp(-(((t - T.lauf[0] + .2) / .22) ** 2))});
  const u = t - tag2zeit(d.i), in_ = d.i > PF.i && d.i < KF.i, hell = in_ ? ss(0, .3, u) : 0, front = in_ ? Math.exp(-((u / .09) ** 2)) : 0;
  if (d === KF) {const k = feder(t - T.mehr + .08, 1.9, 9), p = P(d, {...q, f: SLATE, fa: .3}), e = P(d, {...q, w: 58, h: 52, r: 14, ...ROT, zp: 32, gl: .5}); return k <= 0 ? p : {...mixP(p, e, cl(k)), k: Math.max(1, k)};}
  if (d.fest) return P(d, {...q, w: 12, h: 12, r: 6, f: RED, fa: in_ ? mix(.35, .6, hell) : .35});
  const s = 10 + (d.we ? 2 : 6) * front + (d.we ? 0 : 1.6) * hell; return P(d, {...q, w: s, h: s, r: s / 2, f: mixc(SLATE, WARM, (d.we ? .3 : .8) * hell), fa: d.we ? mix(.18, .30, hell) : in_ ? mix(.42, .95, hell) : .18});
}

// ---- Urlaubskacheln ----
const art = d => nrU(d) >= 0 ? {f: WARM, fa: 1, zc: BG, za: 1} : d.fest ? {...ROT, gl: .14} : {f: TIEF, fa: 1, zc: WARM, za: .92};
const PLATZ = [3, 0, 1, 2, 3, 4, 5, 0, 1, 2], NR = d => PLATZ[nrU(d)] + (nrU(d) < 4 ? 0 : 4); // so stehen die Tage schon in ihrer späteren Spalte
export function zehn(d) {const j = nrU(d); return j < 0 ? null : P(d, {x: reihe(PLATZ[j], 6, 121), y: j < 4 ? 862 : 1006, w: 121, h: 128, r: 29, f: WARM, fa: 1, zc: BG, za: 1, zp: 62, zahl: `${NR(d) + 1}`});}
export function bloecke(d) {const a = inA(d), j = a ? d.i - A0 : inB(d) ? d.i - B0 : -1; if (j < 0) return null; const n = a ? 5 : 6; return P(d, {x: reihe(j % n, 6, 121), y: (a ? [676, 800] : [1000, 1124])[j / n | 0], w: 121, h: 112, r: 27, ...art(d), zp: 50, zy: 11, wa: 1, wp: 21});}
const klapp = (leer, voll, t, tf) => {const u = u01(tf - .04, tf + .42, t), q = u < .5 ? leer : voll; return u <= 0 ? leer : u >= 1 ? {...voll, k: 1 + .05 * stoss(t - tf - .42, 2.4, 9)} : {...q, qy: Math.abs(Math.cos(Math.PI * eIO(u))) || .02};}; // Karte dreht sich einmal um
function gross(d, t, nr, n, breit, TF, an, rahmen, namen) {
  const u = nrU(d), q = {x: reihe(nr % n, n, breit), y: [722, 926][nr / n | 0], w: breit, h: 186, r: 34, zp: n === 5 ? 80 : 70, zy: 4, wa: 1, wp: n === 5 ? 29 : 27, np: n === 5 ? 22 : 24}, puls = .07 * Math.sin(Math.PI * u01(rahmen + nr * .075, rahmen + nr * .075 + .34, t));
  if (u < 0) return P(d, {...q, ...art(d), nm: namen[d.id] || '', na: namen[d.id] ? 1 : 0, k: 1 + puls});
  const j = TF.length === 4 ? u : u - 4, da = Math.exp(-(((t - an - .35) / .3) ** 2)), leer = P(d, {...q, ra: .5 + .5 * da, rc: mixc(SLATE, WARM, .35 + .65 * da), da: 1, za: .85, zc: mixc(SLATE, WARM, .3 + .7 * da)}), voll = P(d, {...q, f: WARM, fa: 1, zc: BG, za: 1, nm: 'Urlaub', na: 1, k: 1 + puls}); const r = klapp(leer, voll, t, TF[j]); return {...r, k: r.k + (t > TF[j] + .5 ? puls : 0)};
}
export const osternG = (d, t) => inA(d) ? gross(d, t, d.i - A0, 5, 148, T.o, T.vier, T.oRahmen, {'2027-3-26': 'Karfreitag', '2027-3-29': 'Ostermontag'}) : null;
export const maiG = (d, t) => inB(d) ? gross(d, t, d.i - B0, 6, 121, T.m, 35.2, T.mRahmen, {'2027-5-6': 'Feiertag', '2027-5-17': 'Feiertag'}) : null;
export function plan(d, t) {const p = bloecke(d); if (!p) return null; const u = nrU(d) >= 0, k = u ? .06 * Math.sin(Math.PI * u01(T.ein + .05, T.ein + .5, t)) : 0; return {...p, a: u ? 1 : .42, gl: 0, k: 1 + k};}

// ---- Weihnachten 2027 in zwei Ländern ----
const X1 = AM['2027-12-25'].i; export const DY = [1158, 798];
export function dez(d, t, land = 0) {const j = d.i - X1; if (j < 0 || j > 4) return null; const q = {x: 104 + 152 * (j + .5), y: DY[land], w: 140, h: 190, r: 32, zp: 74, zy: 4, wa: 1, wp: 28, np: 26};
  if (j < 2) return P(d, {...q, ...ROT, gl: .14, nm: 'Feiertag', na: 1}); const an = !land && j < 4 ? ss(T.anspruch - .1, T.anspruch + .3, t) : 0; return P(d, {...q, x: q.x + (an ? 5 * stoss(t - T.anspruch, 4, 7) : 0), ra: .34, rc: SLATE, za: .85, zc: mixc(SLATE, WARM, .4), nm: 'Arbeitstag', na: an});}
export function insel(d, t) {const j = d.i - X1, p = dez(d, t, 1); if (!p) return null; return j < 2 ? P(d, {...p, f: TIEF, fa: ss(T.nachholen, T.nachholen + .3, t), gl: 0, nm: ''}) : p;} // Untergrund: was liegen bleibt, wenn die Feiertage weiterwandern
export function ersatz(i, t) {const a = AM[`2027-12-${25 + i}`], z = AM[`2027-12-${27 + i}`], p = dez(a, t, 1), t0 = T.nachholen + (1 - i) * .42, k = eIO(u01(t0, t0 + .95, t)), q = {...p, x: dez(z, t, 1).x, zahl: `${27 + i}`, nm: 'Ersatztag'}, m = mixP(p, q, k), h = Math.sin(Math.PI * k); return {...m, y: m.y - 14 * h, k: 1 + .05 * h + .05 * stoss(t - t0 - .95, 2.4, 8), wl: k < .5 ? a.wt : z.wt};}

// ---- Ablauf: ab t wandern die Tage in d Sekunden in die neue Lage, st = Versatz je Tag ----
export const KARTE = {x: 84, y: 954, w: 800, h: 184}; // die Meldung
const weg = () => null, scheibe = d => {const j = NR(d); const o = j < 4, b = o ? 200 : 800 / 6; return P(d, {x: 84 + b * ((o ? j : j - 4) + .5), y: KARTE.y + (o ? -46 : 46), w: b + 1, h: 93, r: 14, f: WARM, fa: 1, zc: BG, za: 0, zp: 40, zahl: `${j + 1}`});};
export const FOLGE = [
  {t: -9, d: .01, lage: jahr},
  {t: T.wochen, d: .72, lage: wochen, st: d => d.m < 6 ? 0 : d.m < 10 ? .03 : .06, weg: p => ({...p, a: 0, k: .3})},
  {t: T.elf, d: .85, lage: elf, st: d => .014 * d.zeile + .008 * d.wt},
  {t: T.zehn - .45, d: .40, lage: weg, weg: p => ({...p, a: 0})},
  {t: T.zehn, d: .95, lage: zehn, von: scheibe, eck: 1},
  {t: T.zwanzig - .25, d: 1.15, lage: bloecke, eck: 1, st: d => nrU(d) >= 0 ? 0 : .62 + .025 * (inA(d) ? d.i - A0 : d.i - B0)},
  {t: T.ostern, d: .85, lage: osternG, st: d => inA(d) ? (d.i - A0 < 5 ? .14 : 0) + .012 * (4 - (d.i - A0) % 5) : 0, weg: p => ({...p, a: 0, y: p.y + 70})},
  {t: T.mai, d: .85, lage: maiG, st: d => inB(d) ? .10 + .02 * (d.i - B0) : 0, von: (d, q) => ({...q, a: 0, y: q.y + 120}), weg: p => ({...p, a: 0, y: p.y - 120})},
  {t: T.plan, d: .85, lage: plan, st: d => inA(d) ? .28 + .015 * (d.i - A0) : d.i - B0 < 6 ? .16 : 0, von: (d, q) => ({...q, a: 0, y: q.y - 90})},
  {t: T.insel, d: .80, lage: dez, st: d => d.m === 11 ? .30 : 0, von: (d, q) => ({...q, a: 0, y: q.y + 40}), weg: p => ({...p, a: 0, k: .9})},
  {t: T.frage, d: .55, lage: weg, weg: p => ({...p, a: 0, y: p.y + 40})},
  {t: T.jahr, d: .75, lage: jahr, st: d => .035 * d.m + .012 * d.zeile, von: (d, q) => ({...q, a: 0, y: q.y + 16, k: .6})}];

// ---- die vier geklauten Tage: antippen, herausreißen, in die Meldung, später einzeln in ihre Woche ----
export const MARKE = [176, 954], PARK = [140, 1318], HANG = [[500, 640], [250, 1130], [620, 1180], [840, 1010]], LOS = .86, ab = i => T.lock[i] - (i ? LOS : .64); // Abflug: der 1. Mai startet erst, wenn die Meldung sich geschlossen hat
export function heldPose(i, t) { // null = steckt gerade in der Meldung
  const d = HELD[i], G = jahr(d); if (t >= ab(i)) {const u = eIO(u01(ab(i), T.lock[i], t)), z = wochen(d, t), pk = i ? 1 : eIO(u01(T.zu + .10, T.zu + .72, t)), gr = mix(136, 104, pk), s = P(d, {x: mix(MARKE[0], PARK[0], pk), y: mix(MARKE[1], PARK[1], pk), w: gr, h: gr, r: gr * .25, ...ROT, zp: gr * .62, gl: .30}), m = mixP(s, z, u), b = Math.sin(Math.PI * u), a0 = ab(i); if (i === 3) return {...m, x: mix(s.x, z.x, eIO(u01(a0, a0 + .66, t))), y: mix(s.y, z.y, eIO(u01(a0 + .38, a0 + .86, t))), k: m.k + .06 * b}; return {...m, x: m.x - 60 * b, k: m.k + .10 * b};}
  if (t >= T.an[i]) return null; const kl = T.klaut + i * .05, u = t - T.tipp[i], an = cl(feder(u, 2.4, 10), 0, 1.2), druck = -.16 * ss(-.12, -.01, u) * (1 - ss(0, .08, u)); let ei = 0, k = 1 + .46 * an + druck, x = G.x + (i === 2 ? -14 : i === 3 ? 12 : 0) * cl(an), y = G.y, rot = 0;
  if (t > kl - .16) k -= .28 * ss(kl - .16, kl - .02, t) * (1 - ss(kl - .02, kl + .1, t)); // kurz Anlauf nehmen
  if (t > kl) {const b = u01(kl, T.an[i], t), e = eIO(b); ei = e; const [hx, hy] = HANG[i], m = 1 - e, qx = 2 * hx - (x + MARKE[0]) / 2, qy = 2 * hy - (y + MARKE[1]) / 2; x = m * m * x + 2 * m * e * qx + e * e * MARKE[0]; y = m * m * y + 2 * m * e * qy + e * e * MARKE[1]; k = mix(k, 2.7, oC(b * 1.6)); rot = (i % 2 ? -1 : 1) * .13 * Math.sin(Math.PI * b);}
  return {...G, w: mix(G.w, 50.4, ei), h: mix(G.h, 50.4, ei), r: mix(G.r, 12.6, ei), zp: mix(G.zp, 31.2, ei), x, y, k, rot, gl: .4 * (1 - ei ** 3)};
}
export function pose(d, t) {
  const h = HELD.indexOf(d); if (h >= 0 && t < T.lock[h]) return heldPose(h, t); let i = FOLGE.length - 1; while (i > 0 && t < FOLGE[i].t) i--; const e = FOLGE[i], q = e.lage(d, t), k = i ? eIO(cl((t - e.t - (e.st ? e.st(d) : 0)) / e.d)) : 1; if (k >= 1) return q;
  const p = FOLGE[i - 1].lage(d, t), M = (p, q) => {const o = mixP(p, q, k); if (e.eck && k > 0) {const l = cl((t - e.t - (e.st ? e.st(d) : 0)) / e.d); o.y = mix(p.y, q.y, eIO(cl(l * 1.9))); o.x = mix(p.x, q.x, eIO(cl(l * 1.6 - .6)));} return o;}; if (!p && !q) return null; if (!p) return k <= 0 && !e.von ? null : M(e.von ? e.von(d, q) : {...q, a: 0, k: .75}, q); if (!q) {const r = mixP(p, (e.weg || (p => ({...p, a: 0, k: .8})))(p), k); return {...r, a: p.a * (1 - ss(0, .7, k))};} return M(p, q);
}
