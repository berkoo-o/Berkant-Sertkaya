// Stil 3 „Pixel-Art“: Supermarkt wie in einem alten Videospiel (eigene Grafik). Roter Faden: der rote, verlorene Teil der Lebensleiste „KAUFKRAFT“ und rote Schadenszahlen.
import {R, overlay, done, REDS} from './common.js';
await overlay('dark', '20,18,40');
const gl = document.getElementById('gl'); gl.style.display = 'none';
const out = document.getElementById('c2'); out.style.display = 'block';
const LW = 135, LH = 240, SC = 8;
const c = document.createElement('canvas'); c.width = LW; c.height = LH; const g = c.getContext('2d');
const px = (x, y, w, h, col) => {g.fillStyle = col; g.fillRect(Math.round(x), Math.round(y), w, h);};
const PAL = {k: '#1b1b2a', s: '#f2c29b', h: '#5a3a22', t: '#2bb3a3', T: '#1f8a7e', p: '#2c3e78', b: '#222230', w: '#ffffff'};
const sprite = (rows, x, y, pal = PAL) => rows.forEach((r, j) => [...r].forEach((ch, i) => {if (ch !== '.') px(x + i, y + j, 1, 1, pal[ch]);}));
// Pixelschrift (eigene Glyphen)
const GL = {'0': ['111', '101', '101', '101', '111'], '1': ['01', '11', '01', '01', '01'], '2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '111', '001', '111'], '4': ['101', '101', '111', '001', '001'],
  '5': ['111', '100', '111', '001', '111'], '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '001', '010', '010'], '8': ['111', '101', '111', '101', '111'], '9': ['111', '101', '111', '001', '111'],
  '-': ['000', '000', '111', '000', '000'], '%': ['101', '001', '010', '100', '101'], '€': ['0111', '1000', '1110', '1000', '0111'], ' ': ['0', '0', '0', '0', '0'], ',': ['0', '0', '0', '1', '1'],
  K: ['101', '101', '110', '101', '101'], A: ['010', '101', '111', '101', '101'], U: ['101', '101', '101', '101', '111'], F: ['111', '100', '110', '100', '100'], R: ['110', '101', '110', '101', '101'],
  T: ['111', '010', '010', '010', '010'], J: ['001', '001', '001', '101', '111'], H: ['101', '101', '111', '101', '101'], M: ['10001', '11011', '10101', '10001', '10001'], E: ['111', '100', '110', '100', '111']};
function text(s, x, y, col, shadow = PAL.k, sc = 1, ring = false) {let cx = x; for (const ch of s) {const gl = GL[ch]; gl.forEach((r, j) => [...r].forEach((b, i) => {if (b === '1' && shadow) {if (ring) for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1], [-1, 1], [1, -1], [-1, -1]]) px(cx + i * sc + dx, y + j * sc + dy, sc, sc, shadow); else px(cx + i * sc + sc, y + j * sc + sc, sc, sc, shadow);}}));
    gl.forEach((r, j) => [...r].forEach((b, i) => {if (b === '1') px(cx + i * sc, y + j * sc, sc, sc, col);})); cx += (gl[0].length + 1) * sc;} return cx;}
const tw = (s, sc = 1) => [...s].reduce((a, ch) => a + (GL[ch][0].length + 1) * sc, 0) - sc;

// Wand und Boden
px(0, 0, LW, 152, '#efe6cf'); for (let x = 0; x < LW; x += 6) px(x, 0, 1, 152, '#e6dcc2');
px(0, 150, LW, 2, '#b9ae95');
for (let y = 152; y < LH; y += 8) for (let x = 0; x < LW; x += 8) px(x, y, 8, 8, ((x + y) / 8) % 2 ? '#d9d3c3' : '#c9c2b0');
// Regale mit Waren
px(3, 66, 129, 86, '#4b5a7a'); px(5, 68, 125, 82, '#3a4763');
const cols = ['#e74c8b', '#f2c230', '#41b36a', '#2f7fe0', '#f08a2b', '#8c5bd6', '#22a6b3', '#f5f0e6', '#9bd14a', '#ffffff'];
for (const by of [90, 110, 130, 150]) {px(4, by - 1, 127, 3, '#8892a8'); px(4, by - 1, 127, 1, '#aab3c6');
  let x = 7; while (x < 126) {const w = 4 + Math.floor(R() * 4), h = 8 + Math.floor(R() * 8), col = cols[Math.floor(R() * cols.length)];
    if (x + w > 128) break; px(x, by - 1 - h, w, h, col); px(x, by - 1 - h, w, 1, 'rgba(255,255,255,0.45)'); px(x + w - 1, by - 1 - h, 1, h, 'rgba(0,0,0,0.25)'); x += w + 1;}
  for (let tx = 12; tx < 124; tx += 22) {px(tx, by + 2, 8, 5, '#ffffff'); px(tx + 1, by + 4, 6, 1, '#8892a8');}}
// Schatten
const shade = (x, y, w) => {px(x + 2, y, w - 4, 1, 'rgba(0,0,0,0.25)'); px(x, y + 1, w, 2, 'rgba(0,0,0,0.25)'); px(x + 2, y + 3, w - 4, 1, 'rgba(0,0,0,0.25)');};
shade(24, 166, 20); shade(46, 166, 34);
// Figur, die den Wagen schiebt
sprite(['.....hhhhh......', '....hhhhhhh.....', '....hhssssh.....', '....hsssksss....', '....hssssss.....', '.....sssss......', '......ss........', '....tttttt......', '...tttttttt.....',
  '...ttTttttsss...', '...ttTtttt.ss...', '...ttTtttt......', '...ttTtttt......', '....tttttt......', '....pppppp......', '....pppppp......', '....ppp.ppp.....', '....ppp..ppp....',
  '....ppp..ppp....', '...ppp....ppp...', '...ppp....ppp...', '..bbbb....bbbb..'], 26, 147);
// Einkaufswagen
const cx = 40, cy = 150; const wire = '#9aa3b5', wd = '#6c7488';
px(cx, cy - 4, 6, 1, wd); px(cx + 5, cy - 4, 1, 4, wd);
px(cx + 6, cy - 10, 30, 1, wire);
for (let i = 0; i <= 12; i++) {const x0 = cx + 6 + i * 2.5; px(x0 + i * 0.12, cy - 10, 1, 11 - Math.floor(i / 6), wire);}
for (let j = 0; j < 4; j++) px(cx + 7, cy - 7 + j * 3, 29 - j, 1, wire);
px(cx + 7, cy + 1, 28, 1, wd); px(cx + 9, cy + 2, 1, 9, wd); px(cx + 32, cy + 2, 1, 9, wd); px(cx + 9, cy + 10, 24, 1, wd);
for (const wx of [cx + 8, cx + 31]) {px(wx, cy + 12, 3, 3, PAL.k); px(wx + 1, cy + 13, 1, 1, '#777');}
// Waren im Wagen
px(cx + 9, cy - 19, 6, 10, '#f5f7fb'); px(cx + 9, cy - 13, 6, 4, '#2f7fe0'); px(cx + 10, cy - 21, 4, 2, '#2f7fe0');
px(cx + 16, cy - 15, 10, 6, '#b8773a'); px(cx + 17, cy - 16, 8, 1, '#c98a48'); px(cx + 18, cy - 14, 1, 2, '#e9c98f'); px(cx + 21, cy - 14, 1, 2, '#e9c98f');
px(cx + 27, cy - 22, 4, 13, '#e6cf3a'); px(cx + 28, cy - 24, 2, 2, '#2f6b2a'); px(cx + 27, cy - 18, 4, 3, '#fff6d8');
px(cx + 32, cy - 16, 4, 7, '#f59a23');
// Münzen fliegen aus dem Wagen: gelbe bleiben, rote gehen verloren
function coin(x, y, red) {const o = red ? '#7a0d14' : '#8a6512', f = red ? REDS : '#f2c230', h = red ? '#ff8a8f' : '#fff1a8';
  sprite(['..ooo..', '.offfo.', 'ofhfffo', 'offfffo', 'offfffo', '.offfo.', '..ooo..'], x, y, {o, f, h});}
coin(68, 112, false); coin(80, 103, true); coin(92, 108, true); coin(100, 120, true);
for (const [x, y] of [[76, 114], [88, 100], [98, 112]]) {px(x, y, 1, 1, '#fff'); px(x - 1, y + 1, 3, 1, 'rgba(255,255,255,0.6)');}
// Schadenszahl
text('-18 €', 95, 95, REDS, '#ffffff', 2, true);
// HUD: Lebensleiste KAUFKRAFT
const hx = 8, hy = 72;
px(hx - 2, hy - 2, 123, 19, 'rgba(20,18,40,0.88)'); px(hx - 2, hy - 2, 123, 1, '#ffffff'); px(hx - 2, hy + 16, 123, 1, '#ffffff'); px(hx - 2, hy - 2, 1, 19, '#ffffff'); px(hx + 120, hy - 2, 1, 19, '#ffffff');
text('KAUFKRAFT', hx + 1, hy + 1, '#ffffff', null);
const yr = 'JAHR 2036'; text(yr, hx + 118 - tw(yr), hy + 1, '#f2c230', null);
const bw = 115, bx = hx + 1, by2 = hy + 9; px(bx - 1, by2 - 1, bw + 2, 6, '#ffffff'); px(bx, by2, bw, 4, '#1b1b2a');
const gw = Math.round(bw * 0.82); px(bx, by2, gw, 4, '#3ccf62'); px(bx, by2, gw, 1, '#9cf0b2');
for (let x = bx + gw; x < bx + bw; x++) px(x, by2, 1, 4, (x % 3) ? REDS : '#7a0d14');
// Hochskalieren ohne Glättung
const o = out.getContext('2d'); o.imageSmoothingEnabled = false; o.drawImage(c, 0, 0, LW * SC, LH * SC);
done();
