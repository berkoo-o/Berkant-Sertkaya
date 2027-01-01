// Bausteine der App: Flächen, Zeichen, Tageskachel, Aufteilen einer cremefarbenen Fläche in fünf Tage
import * as B from './basis.js';
const {g, BG, SLATE, TIEF, WARM, RED, rgb, mixc, cl, mix, ss, u01, fnt, rr} = B;
export const FL = [29, 39, 54], FL2 = [42, 54, 73], DUNKEL = mixc(SLATE, BG, .60), GRAU = mixc(SLATE, WARM, .38), TINTE = [17, 23, 32];
export const R = (x, y, w, h, r) => ({x, y, w, h, r}), mixR = (a, b, k) => R(mix(a.x, b.x, k), mix(a.y, b.y, k), mix(a.w, b.w, k), mix(a.h, b.h, k), mix(a.r, b.r, k));
export const pfad = q => rr(q.x, q.y, q.w, q.h, q.r);
export const flaeche = (q, f, a = 1) => {if (a > .004) {g.fillStyle = rgb(f, a); pfad(q); g.fill();}};
export const rand = (q, f, a, lw = 2, strich = null) => {if (a <= .004) return; g.strokeStyle = rgb(f, a); g.lineWidth = lw; if (strich) {g.setLineDash(strich); g.lineCap = 'round';} rr(q.x + lw / 2, q.y + lw / 2, q.w - lw, q.h - lw, q.r - lw / 2); g.stroke(); g.setLineDash([]); g.lineCap = 'butt';};
export function karte(q, f, a = 1, sch = 1) { // Fläche mit weichem Schatten und heller Oberkante
  if (a <= .004) return; g.save(); g.globalAlpha *= a; if (sch > 0) {g.shadowColor = `rgba(2,5,10,${.55 * sch})`; g.shadowBlur = 54; g.shadowOffsetY = 22;} g.fillStyle = rgb(f); pfad(q); g.fill(); g.shadowColor = 'transparent';
  const v = g.createLinearGradient(0, q.y, 0, q.y + Math.min(q.h, 160)); v.addColorStop(0, 'rgba(255,255,255,.16)'); v.addColorStop(.5, 'rgba(255,255,255,.04)'); v.addColorStop(1, 'rgba(255,255,255,0)'); g.strokeStyle = v; g.lineWidth = 2; rr(q.x + 1, q.y + 1, q.w - 2, q.h - 2, q.r - 1); g.stroke(); g.restore();}
export const mit = (a, fn, dy = 0) => {if (a <= .004) return; g.save(); g.globalAlpha *= a; if (dy) g.translate(0, dy); fn(); g.restore();};
export const linie = (x1, y1, x2, y2, f, a, lw = 2) => {if (a <= .004) return; g.strokeStyle = rgb(f, a); g.lineWidth = lw; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();};
export function txtS(s, x, y, px, wt = 600, col = WARM, a = 1, wo = 'left', ls = 0) {if (a <= .004) return; g.save(); g.translate(x, y); g.scale(px / 100, px / 100); B.txt(s, 0, 0, 100, wt, col, a, wo, ls); g.restore();} // für Schrift, die ihre Größe ändert
const BR = new Map(); export const breite = (s, px, wt) => {const k = `${wt}|${px}|${s}`; if (!BR.has(k)) {fnt(wt, px); BR.set(k, g.measureText(s).width);} return BR.get(k);};

// ---------- Zeichen ----------
export const haken = (x, y, s, k, f, lw, a = 1) => {if (k <= 0 || a <= .004) return; const p = [[-.42, .02], [-.12, .32], [.44, -.30]].map(([a, b]) => [x + a * s, y + b * s]), l1 = Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]), l2 = Math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1]), n = (l1 + l2) * cl(k);
  g.strokeStyle = rgb(f, a); g.lineWidth = lw; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(...p[0]); if (n < l1) g.lineTo(mix(p[0][0], p[1][0], n / l1), mix(p[0][1], p[1][1], n / l1)); else {g.lineTo(...p[1]); g.lineTo(mix(p[1][0], p[2][0], (n - l1) / l2), mix(p[1][1], p[2][1], (n - l1) / l2));} g.stroke(); g.lineCap = 'butt'; g.lineJoin = 'miter';};
export function sonne(x, y, s, a, f, dreh) { // ein freier Tag
  if (a <= .004) return; g.save(); g.translate(x, y); g.rotate(dreh); g.fillStyle = g.strokeStyle = rgb(f, a); g.beginPath(); g.arc(0, 0, s * .215, 0, 7); g.fill(); g.lineWidth = s * .088; g.lineCap = 'round'; g.beginPath(); for (let i = 0; i < 8; i++) {const c = Math.cos(i * Math.PI / 4), n = Math.sin(i * Math.PI / 4); g.moveTo(c * s * .345, n * s * .345); g.lineTo(c * s * .475, n * s * .475);} g.stroke(); g.restore();}
export function korb(x, y, s, f, a, auf = 0) { // Papierkorb, auf = Deckel 0 … 1
  if (a <= .004) return; g.save(); g.translate(x, y); g.scale(s / 100, s / 100); g.strokeStyle = rgb(f, a); g.lineWidth = 8.5; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(-32, -22); g.lineTo(-27, 38); g.quadraticCurveTo(-26, 46, -18, 46); g.lineTo(18, 46); g.quadraticCurveTo(26, 46, 27, 38); g.lineTo(32, -22); g.moveTo(-11, -4); g.lineTo(-9, 28); g.moveTo(11, -4); g.lineTo(9, 28); g.stroke();
  g.translate(40, -24); g.rotate(auf * .42); g.translate(-40, 24); g.beginPath(); g.moveTo(-42, -24); g.lineTo(42, -24); g.moveTo(-15, -26); g.lineTo(-12, -38); g.lineTo(12, -38); g.lineTo(15, -26); g.stroke(); g.restore();}
export function umschlag(x, y, w, h, f, a, lw, strich = null) {if (a <= .004) return; g.save(); g.strokeStyle = rgb(f, a); g.lineWidth = lw; g.lineJoin = g.lineCap = 'round'; if (strich) g.setLineDash(strich); rr(x - w / 2, y - h / 2, w, h, h * .16); g.stroke(); g.beginPath(); g.moveTo(x - w * .43, y - h * .36); g.lineTo(x, y + h * .08); g.lineTo(x + w * .43, y - h * .36); g.stroke(); g.restore();}
export function lupe(x, y, s, f, a, lw) {g.strokeStyle = rgb(f, a); g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.arc(x - s * .10, y - s * .10, s * .32, 0, 7); g.moveTo(x + s * .15, y + s * .15); g.lineTo(x + s * .42, y + s * .42); g.stroke(); g.lineCap = 'butt';}
export function winkel(x, y, s, richt, f, a, lw) {g.strokeStyle = rgb(f, a); g.lineWidth = lw; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(x - richt * s * .25, y - s * .5); g.lineTo(x + richt * s * .25, y); g.lineTo(x - richt * s * .25, y + s * .5); g.stroke(); g.lineCap = 'butt'; g.lineJoin = 'miter';}

// ---------- Tageskachel: cremefarben mit Sonne = offen, dunkel mit Haken = genommen (n = 0 … 1), blass = Extratag ----------
export function tag(q, t, {a = 1, n = 0, sym = 1, hk = 0, sch = .5, blass = 0, ecken = null} = {}) {
  if (a <= .004) return; const f = blass ? mixc(FL, WARM, .13) : mixc(WARM, FL2, n); g.save(); g.globalAlpha *= a; if (sch > 0 && n < 1) {g.shadowColor = `rgba(2,5,10,${.5 * sch * (1 - n)})`; g.shadowBlur = 18; g.shadowOffsetY = 7;}
  g.fillStyle = rgb(f); g.beginPath(); g.roundRect(q.x, q.y, q.w, q.h, ecken || q.r); g.fill(); g.shadowColor = 'transparent'; const x = q.x + q.w / 2, y = q.y + q.h / 2, s = Math.min(q.w, q.h);
  if (blass) rand(q, WARM, .30, 2, [9, 8]); else if (n > .01) rand(q, SLATE, .28 * n, 2);
  if (sym > 0) sonne(x, y, s * .74, sym * (1 - ss(0, .5, n)) * (blass ? .42 : 1), blass ? WARM : mixc(TINTE, TIEF, .55), 2 * Math.PI * t / 48); haken(x, y, s * .52, hk, GRAU, s * .085); g.restore();}
export function teilen(von, ziel, k, t, sym) { // eine cremefarbene Fläche wird zu fünf Kacheln (k 0 → 1)
  for (let i = 0; i < 5; i++) {const w = von.w / 5, a = R(von.x + i * w, von.y, w, von.h, 0), q = mixR(a, ziel[i], k), l = i === 0 ? von.r : 0, r = i === 4 ? von.r : 0, z = ziel[i].r, kk = ss(0, .55, k); if (k < .02 && i < 4) q.w += .6; tag(q, t, {sym, sch: .5 * ss(.3, 1, k), ecken: [mix(l, z, kk), mix(r, z, kk), mix(r, z, kk), mix(l, z, kk)]});}}

// ---------- Fahrt mit weichem Anfahren (a) und Auslaufen (b), dazwischen gleichmäßig: 0 → 1 in D Sekunden ----------
export function fahrt(x, D, a, b) {const F = u => u ** 3 - u ** 4 / 2, S = D - a / 2 - b / 2; if (x <= 0) return 0; if (x >= D) return 1; return (x < a ? a * F(x / a) : x < D - b ? x - a / 2 : S - b * F((D - x) / b)) / S;}
