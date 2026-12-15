// Gemeinsames für die Dexit-Stiltests A–C (15.12.2026): die 27 EU-Staaten in Protokoll-Reihenfolge, vereinfachte Flaggen, Stern, gestrichelte Umrisse, Easing.
import {THREE, canvasTex, PI} from './common.js';
export const EU = ['BE', 'BG', 'CZ', 'DK', 'DE', 'EE', 'IE', 'GR', 'ES', 'FR', 'HR', 'IT', 'CY', 'LV', 'LT', 'LU', 'HU', 'MT', 'NL', 'AT', 'PL', 'PT', 'RO', 'SI', 'SK', 'FI', 'SE'];
export const cl = x => Math.min(1, Math.max(0, x)), sm = x => x * x * (3 - 2 * x), seg = (x, a, b) => cl((x - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
export const back = (x, c = 1.5) => {const t = x - 1; return 1 + (c + 1) * t * t * t + c * t * t;};
const C = {r: '#cf2433', w: '#ffffff', b: '#1d4ba0', y: '#f7c600', g: '#1c8a4b', k: '#17171b'};
const col = c => C[c] || c;
const hs = (g, w, h, cols, wt) => {const tot = (wt || cols.map(() => 1)).reduce((a, b) => a + b, 0); let y = 0; cols.forEach((c, i) => {const hh = h * (wt ? wt[i] : 1) / tot; g.fillStyle = col(c); g.fillRect(0, Math.floor(y), w, Math.ceil(hh) + 1); y += hh;});};
const vs = (g, w, h, cols, wt) => {const tot = (wt || cols.map(() => 1)).reduce((a, b) => a + b, 0); let x = 0; cols.forEach((c, i) => {const ww = w * (wt ? wt[i] : 1) / tot; g.fillStyle = col(c); g.fillRect(Math.floor(x), 0, Math.ceil(ww) + 1, h); x += ww;});};
const cross = (g, w, h, bg, fg) => {g.fillStyle = col(bg); g.fillRect(0, 0, w, h); g.fillStyle = col(fg); g.fillRect(w * 0.28, 0, w * 0.13, h); g.fillRect(0, h * 0.4, w, h * 0.2);};
// Wappenschild (vereinfacht), damit man Slowakei, Slowenien und Kroatien nicht mit anderen Trikoloren verwechselt
const shield = (g, x, y, s, fill, draw) => {g.save(); g.translate(x, y); g.beginPath(); g.moveTo(-s * 0.5, -s * 0.6); g.lineTo(s * 0.5, -s * 0.6); g.lineTo(s * 0.5, s * 0.05); g.quadraticCurveTo(s * 0.5, s * 0.5, 0, s * 0.7); g.quadraticCurveTo(-s * 0.5, s * 0.5, -s * 0.5, s * 0.05); g.closePath();
  g.fillStyle = fill; g.fill(); g.lineWidth = s * 0.1; g.strokeStyle = '#fff'; g.stroke(); g.clip(); draw && draw(g, s); g.restore();};
const FLAG = {
  BE: (g, w, h) => vs(g, w, h, ['k', '#fdda24', '#ef3340']),
  BG: (g, w, h) => hs(g, w, h, ['w', '#00966e', '#d62612']),
  CZ: (g, w, h) => {hs(g, w, h, ['w', '#d7141a']); g.fillStyle = '#11457e'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w * 0.5, h / 2); g.lineTo(0, h); g.closePath(); g.fill();},
  DK: (g, w, h) => cross(g, w, h, '#c8102e', 'w'),
  DE: (g, w, h) => hs(g, w, h, ['k', '#dd0000', '#ffce00']),
  EE: (g, w, h) => hs(g, w, h, ['#0072ce', 'k', 'w']),
  IE: (g, w, h) => vs(g, w, h, ['#169b62', 'w', '#ff883e']),
  GR: (g, w, h) => {for (let i = 0; i < 9; i++) {g.fillStyle = i % 2 ? '#fff' : '#0d5eaf'; g.fillRect(0, Math.floor(i * h / 9), w, Math.ceil(h / 9) + 1);} const c = h * 5 / 9; g.fillStyle = '#0d5eaf'; g.fillRect(0, 0, c, c); g.fillStyle = '#fff'; g.fillRect(c * 0.4, 0, c * 0.2, c); g.fillRect(0, c * 0.4, c, c * 0.2);},
  ES: (g, w, h) => {hs(g, w, h, ['#aa151b', '#f1bf00', '#aa151b'], [1, 2, 1]); shield(g, w * 0.3, h * 0.49, h * 0.24, '#aa151b', (g, s) => {g.fillStyle = '#f1bf00'; g.fillRect(-s, -s * 0.15, 2 * s, s * 0.3);});},
  FR: (g, w, h) => vs(g, w, h, ['#0055a4', 'w', '#ef4135']),
  HR: (g, w, h) => {hs(g, w, h, ['#e8112d', 'w', '#171796']); shield(g, w / 2, h * 0.47, h * 0.42, '#fff', (g, s) => {const q = s / 4; g.fillStyle = '#e8112d'; for (let i = -2; i < 3; i++) for (let k = -3; k < 4; k++) if ((i + k) % 2 === 0) g.fillRect(i * q - q / 2, k * q - q / 2, q, q);});},
  IT: (g, w, h) => vs(g, w, h, ['#009246', 'w', '#ce2b37']),
  CY: (g, w, h) => {g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#d57800'; g.beginPath(); g.moveTo(w * 0.27, h * 0.44); g.bezierCurveTo(w * 0.4, h * 0.3, w * 0.55, h * 0.36, w * 0.76, h * 0.24); g.bezierCurveTo(w * 0.66, h * 0.4, w * 0.62, h * 0.5, w * 0.5, h * 0.55); g.bezierCurveTo(w * 0.4, h * 0.56, w * 0.3, h * 0.54, w * 0.27, h * 0.44); g.fill();
    g.strokeStyle = '#4e7b3a'; g.lineWidth = h * 0.045; g.lineCap = 'round'; g.beginPath(); g.arc(w * 0.5, h * 0.42, h * 0.36, PI * 0.2, PI * 0.47); g.stroke(); g.beginPath(); g.arc(w * 0.5, h * 0.42, h * 0.36, PI * 0.53, PI * 0.8); g.stroke();},
  LV: (g, w, h) => hs(g, w, h, ['#9d2235', 'w', '#9d2235'], [2, 1, 2]),
  LT: (g, w, h) => hs(g, w, h, ['#fdb913', '#006a44', '#c1272d']),
  LU: (g, w, h) => hs(g, w, h, ['#ed2939', 'w', '#00a1de']),
  HU: (g, w, h) => hs(g, w, h, ['#ce2939', 'w', '#477050']),
  MT: (g, w, h) => {vs(g, w, h, ['w', '#cf142b']); g.fillStyle = '#9ea2a8'; g.fillRect(w * 0.1, h * 0.1, w * 0.045, h * 0.2); g.fillRect(w * 0.055, h * 0.165, w * 0.135, h * 0.07);},
  NL: (g, w, h) => hs(g, w, h, ['#ae1c28', 'w', '#21468b']),
  AT: (g, w, h) => hs(g, w, h, ['#ed2939', 'w', '#ed2939']),
  PL: (g, w, h) => hs(g, w, h, ['w', '#dc143c']),
  PT: (g, w, h) => {vs(g, w, h, ['#046a38', '#da291c'], [2, 3]); g.fillStyle = '#ffe900'; g.beginPath(); g.arc(w * 0.4, h / 2, h * 0.24, 0, PI * 2); g.fill(); shield(g, w * 0.4, h * 0.49, h * 0.22, '#da291c', (g, s) => {g.fillStyle = '#fff'; g.fillRect(-s * 0.2, -s * 0.3, s * 0.4, s * 0.6);});},
  RO: (g, w, h) => vs(g, w, h, ['#002b7f', '#fcd116', '#ce1126']),
  SI: (g, w, h) => {hs(g, w, h, ['w', '#0057b8', '#ed1c24']); shield(g, w * 0.26, h * 0.34, h * 0.3, '#0057b8', (g, s) => {g.fillStyle = '#fff'; g.beginPath(); g.moveTo(-s * 0.5, s * 0.35); g.lineTo(-s * 0.2, -s * 0.05); g.lineTo(0, -s * 0.3); g.lineTo(s * 0.2, -s * 0.05); g.lineTo(s * 0.5, s * 0.35); g.closePath(); g.fill();});},
  SK: (g, w, h) => {hs(g, w, h, ['w', '#0b4ea2', '#ee1c25']); shield(g, w * 0.3, h * 0.48, h * 0.46, '#ee1c25', (g, s) => {g.fillStyle = '#0b4ea2'; g.beginPath(); g.arc(0, s * 0.7, s * 0.42, 0, PI * 2); g.fill(); g.fillStyle = '#fff'; g.fillRect(-s * 0.06, -s * 0.42, s * 0.12, s * 0.8); g.fillRect(-s * 0.2, -s * 0.28, s * 0.4, s * 0.1); g.fillRect(-s * 0.28, -s * 0.08, s * 0.56, s * 0.1);});},
  FI: (g, w, h) => cross(g, w, h, 'w', '#003580'),
  SE: (g, w, h) => cross(g, w, h, '#006aa7', '#fecc00'),
};
// Flagge als Textur; pad > 0 gibt einen weißen Papierrand (für das Pop-up-Buch)
export const flagTex = (code, pad = 0, line = 8) => canvasTex(360, 240, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, w, h); g.save(); g.beginPath(); g.rect(pad, pad, w - 2 * pad, h - 2 * pad); g.clip(); g.translate(pad, pad); FLAG[code](g, w - 2 * pad, h - 2 * pad); g.restore();
  g.strokeStyle = 'rgba(40,40,52,.5)'; g.lineWidth = line; g.strokeRect(pad + line / 2, pad + line / 2, w - 2 * pad - line, h - 2 * pad - line);});
// Fünfzackiger Stern in der XY-Ebene, Spitze nach +y, in +z ausgezogen
export function starShape(R = 1, r = 0.382) {const s = new THREE.Shape(); for (let i = 0; i < 10; i++) {const a = PI / 2 + i * PI / 5, rr = i % 2 ? R * r : R, x = Math.cos(a) * rr, y = Math.sin(a) * rr; i ? s.lineTo(x, y) : s.moveTo(x, y);} s.closePath(); return s;}
export const starGeo = (R, depth, bevel = 0.003) => new THREE.ExtrudeGeometry(starShape(R), {depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel, bevelSegments: 2});
// Gestrichelter Umriss entlang einer Punktfolge (THREE.Vector3): kleine Quader, in Zeichenrichtung sortiert, mit show(u) nach und nach einblendbar
export function dashPath(pts, dash, gap, thick, mat, closed = true) {
  const P = closed ? [...pts, pts[0]] : pts, L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + P[i].distanceTo(P[i - 1]));
  const tot = L[L.length - 1], n = Math.max(1, Math.round(tot / (dash + gap))), step = tot / n, d = step * dash / (dash + gap), grp = new THREE.Group();
  const at = s => {s = Math.min(tot, Math.max(0, s)); let i = 1; while (i < L.length - 1 && L[i] < s) i++; return P[i - 1].clone().lerp(P[i], (s - L[i - 1]) / Math.max(1e-9, L[i] - L[i - 1]));};
  for (let k = 0; k < n; k++) {const a = at(k * step + (step - d) / 2), b = at(k * step + (step + d) / 2), m = new THREE.Mesh(new THREE.BoxGeometry(a.distanceTo(b), thick, thick), mat);
    m.position.copy(a).lerp(b, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), b.clone().sub(a).normalize()); grp.add(m);}
  grp.show = u => grp.children.forEach((m, k) => {m.visible = u * n > k + 0.5;}); return grp;}
// Abgerundetes Rechteck als Punktfolge in 2D (für dashPath)
export function rrect2(w, h, r, n = 6) {const o = []; for (const [cx, cy, a0] of [[w / 2 - r, h / 2 - r, 0], [-w / 2 + r, h / 2 - r, PI / 2], [-w / 2 + r, -h / 2 + r, PI], [w / 2 - r, -h / 2 + r, PI * 1.5]]) for (let i = 0; i <= n; i++) {const a = a0 + i / n * PI / 2; o.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]);} return o;}
// Papierkörnung auf eine Canvas-Fläche streuen
export const grain = (g, w, h, n = 5000, a = 0.05) => {let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < n; i++) {g.fillStyle = r() > 0.5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a})`; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2);}};
// Ablauf eines Stiltests: dur Sekunden bei 30 Bildern pro Sekunde, ?t=<s> liefert ein Standbild
export function run(dur, frame) {const TQ = new URLSearchParams(location.search).get('t'); window.TOTAL = Math.round(dur * 30); window.renderFrame = f => frame(f / 30); frame(TQ != null ? +TQ : dur - 0.01); window.ready = true;}
