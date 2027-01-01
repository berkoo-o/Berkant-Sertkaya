// Gedruckte Atlaskarte (Stiltests 6 und 9): zeichnet Deutschland mit Schummerung, Wäldern, Flüssen, Seen, allen Autobahnen, Nummernschildern und Städten
// in ein Canvas. toPx(x, z) rechnet Weltkoordinaten (Karte im Maßstab k, verschoben um off) in Pixel um, s = Pixel pro Welteinheit.
import {THREE, R, ll, ROUTES, RIVERS, CITIES, smoothLine, shieldDraw, T} from './common.js';
import {ROUTES2, RIVERS2, LAKES, MORE_CITIES, heightLL, xzToLL, hillshade} from './map.js';

export function drawAtlas(g, o) {const {outline, k, off = [0, 0], toPx, s, rect} = o, P = (x, z) => toPx(x * k + off[0], z * k + off[1]);
  const LL = (lo, la) => {const [x, z] = ll(lo, la); return P(x, z);};
  const path = pts => {g.beginPath(); pts.forEach(([x, z], i) => {const [a, b] = P(x, z); i ? g.lineTo(a, b) : g.moveTo(a, b);}); g.closePath();};
  // Nachbarländer grau, Deutschland hell
  g.fillStyle = '#e7e1d3'; g.fillRect(0, 0, g.canvas.width, g.canvas.height);
  for (let i = 0; i < 900; i++) {g.fillStyle = `rgba(120,110,90,${0.02 + R() * 0.03})`; g.fillRect(R() * g.canvas.width, R() * g.canvas.height, 2, 2);}
  path(outline); g.fillStyle = '#fbf8ee'; g.fill();
  // Schummerung (Licht von Nordwesten) und Wälder
  {const [x0, x1, z0, z1] = rect, hs = hillshade(outline.map(([x, z]) => [x * k + off[0], z * k + off[1]]), x0, x1, z0, z1, o.hsPx ?? 520, (x, z) => {const [lo, la] = xzToLL((x - off[0]) / k, (z - off[1]) / k); return heightLL(lo, la);}, {ex: 5, str: o.shade ?? 0.55});
    const [a, b] = toPx(x0, z0), [c, d] = toPx(x1, z1); g.save(); g.globalAlpha = 0.85; g.drawImage(hs, a, b, c - a, d - b); g.restore();}
  g.save(); path(outline); g.clip();
  for (let i = 0; i < 260; i++) {const lo = 6 + R() * 9, la = 47.3 + R() * 7.6, h = heightLL(lo, la); if (R() > 0.25 + h * 2) continue; const [a, b] = LL(lo, la), r = (0.02 + R() * 0.05) * s * k;
    g.fillStyle = 'rgba(150,190,120,.22)'; g.beginPath(); g.ellipse(a, b, r, r * (0.6 + R() * 0.5), R() * 3, 0, 7); g.fill();}
  g.restore();
  // Gitter mit Feldbezeichnungen
  if (o.grid) {g.strokeStyle = 'rgba(70,110,170,.22)'; g.lineWidth = Math.max(1, s * 0.004); for (let lo = 6; lo <= 15; lo++) {const [a] = LL(lo, 51); g.beginPath(); g.moveTo(a, 0); g.lineTo(a, g.canvas.height); g.stroke();}
    for (let la = 47; la <= 55; la++) {const [, b] = LL(10, la); g.beginPath(); g.moveTo(0, b); g.lineTo(g.canvas.width, b); g.stroke();}}
  // Grenze
  path(outline); g.lineJoin = 'round'; g.strokeStyle = 'rgba(160,120,170,.35)'; g.lineWidth = s * 0.03 * k; g.stroke(); g.strokeStyle = '#8a6f9a'; g.lineWidth = s * 0.006 * k; g.setLineDash([s * 0.03 * k, s * 0.014 * k]); g.stroke(); g.setLineDash([]);
  // Flüsse und Seen
  const line = (r, w, col, n = 240) => {const p = smoothLine(r, 1, n); g.beginPath(); p.forEach(([x, z], i) => {const [a, b] = P(x, z); i ? g.lineTo(a, b) : g.moveTo(a, b);}); g.lineWidth = w; g.strokeStyle = col; g.lineCap = g.lineJoin = 'round'; g.stroke();};
  for (const r of [...Object.values(RIVERS), ...Object.values(RIVERS2)]) line(r, s * 0.009 * k, '#7fb2d6');
  for (const [lo, la, rx, rz, a] of LAKES) {const [x, y] = LL(lo, la); g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = '#9cc6e4'; g.beginPath(); g.ellipse(0, 0, rx * 0.4014 * s * k, rz * 0.64 * s * k, 0, 0, 7); g.fill(); g.restore();}
  // Städte als Flächen
  for (const [n, [lo, la]] of Object.entries(CITIES)) {const [a, b] = LL(lo, la), r = (['Berlin', 'Hamburg', 'München'].includes(n) ? 0.06 : 0.035) * s * k; g.fillStyle = '#f2d3a0'; g.beginPath(); g.arc(a, b, r, 0, 7); g.fill();}
  // Autobahnen: zweistellige schmal, Hauptstrecken breit (dunkle Kontur, gelb-orange Füllung)
  for (const r of Object.values(ROUTES2)) line(r, s * 0.016 * k, '#7a6036', 180); for (const r of Object.values(ROUTES2)) line(r, s * 0.01 * k, '#f6c35a', 180);
  for (const r of Object.values(ROUTES)) line(r, s * 0.024 * k, '#6e5228'); for (const r of Object.values(ROUTES)) line(r, s * 0.016 * k, '#f5a623');
  // Nummernschilder
  const sh = (n, lo, la, size = 1) => {const [a, b] = LL(lo, la), h = s * 0.05 * k * size * (o.shield ?? 1), w = h * (String(n).length > 1 ? 1.75 : 1.4), c = document.createElement('canvas'); c.width = Math.max(8, Math.round(w * 2)); c.height = Math.max(6, Math.round(h * 2));
    shieldDraw(n)(c.getContext('2d'), c.width, c.height); g.drawImage(c, a - w / 2, b - h / 2, w, h);};
  const mid = (r, u) => {const p = smoothLine(r, 1, 100)[Math.round(u * 99)]; return xzToLL(p[0], p[1]);};
  for (const [n, u] of Object.entries({10: 0.62, 11: 0.5, 12: 0.5, 13: 0.5, 14: 0.35, 20: 0.4, 23: 0.5, 24: 0.5, 27: 0.5, 28: 0.5, 29: 0.55, 30: 0.4, 31: 0.45, 33: 0.5, 38: 0.55, 39: 0.5, 44: 0.6, 45: 0.45, 61: 0.62, 66: 0.75, 70: 0.5, 71: 0.45, 72: 0.4, 73: 0.4, 81: 0.6, 92: 0.5, 93: 0.35, 94: 0.6, 95: 0.5, 96: 0.5}))
    sh(n, ...mid(ROUTES2[n], u), 0.85);
  for (const [n, [lo, la]] of Object.entries({1: [8.4, 52.7], 2: [11.0, 52.2], 3: [12.7, 48.8], 4: [12.2, 50.88], 5: [8.1, 48.5], 6: [10.6, 49.3], 7: [9.8, 52.75], 8: [11.2, 48.25], 9: [11.9, 50.6]})) sh(n, lo, la, 1.05);
  for (const [lo, la] of o.extra7 ?? []) sh(7, lo, la, 1.05);
  // Städte: Punkt und Name mit Freistellung
  const name = (n, lo, la, big) => {const [a, b] = LL(lo, la); g.fillStyle = '#2b2b38'; g.beginPath(); g.arc(a, b, s * (big ? 0.011 : 0.007) * k, 0, 7); g.fill();
    const fs = s * (big ? 0.042 : 0.032) * k * (o.lab ?? 1), left = ['Kassel', 'Frankfurt', 'Stuttgart', 'Augsburg', 'Mainz', 'Freiburg', 'Trier', 'Aachen', 'Saarbrücken', 'Göttingen'].includes(n), X = a + (left ? -1 : 1) * s * 0.024 * k, Y = (o.below ?? []).includes(n) ? b + fs * 0.62 : b - fs * 0.55;
    g.font = `${big ? 600 : 500} ${fs}px Poppins`; g.textAlign = left ? 'right' : 'left'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = fs * 0.28; g.strokeStyle = 'rgba(251,248,238,.95)'; g.strokeText(n, X, Y); g.fillStyle = '#2b2b38'; g.fillText(n, X, Y);};
  for (const [n, [lo, la]] of Object.entries(MORE_CITIES)) if (o.small !== false) name(n, lo, la, false); else {const [a, b] = LL(lo, la); g.fillStyle = '#2b2b38'; g.beginPath(); g.arc(a, b, s * 0.006 * k, 0, 7); g.fill();}
  for (const [n, [lo, la]] of Object.entries(CITIES)) name(n, lo, la, true);
}
