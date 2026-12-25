// Stil 5 „Pixel-Arcade“: die Straße von oben wie ein altes Rennspiel, in 270 × 480 Pixeln gezeichnet und vierfach vergrößert (scharfe Pixel, leichte Bildschirmzeilen).
// Das blaue Auto wird am Straßenrand geblitzt (roter Blitz mit Pixelstrahlen), eine Münzspur fliegt zum Rathaus. Anzeige „TEMPO 63“ und das Schild „50“.
import {overlay} from './ov.js';
await overlay('');
const cv = document.getElementById('gl'); cv.width = 270; cv.height = 480; Object.assign(cv.style, {width: '1080px', height: '1920px', imageRendering: 'pixelated'});
const g = cv.getContext('2d'); g.imageSmoothingEnabled = false;
let seed = 5; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const px = (x, y, c) => {g.fillStyle = c; g.fillRect(x | 0, y | 0, 1, 1);}, rect = (x, y, w, h, c) => {g.fillStyle = c; g.fillRect(x | 0, y | 0, w | 0, h | 0);};
const disc = (cx, cy, r, c) => {for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) if (x * x + y * y <= r * r + r * 0.6) px(cx + x, cy + y, c);};
// kleine Pixelschrift 3 × 5
const F = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111', '4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001010010010',
  '8': '111101111101111', '9': '111101111001111', 'A': '010101111101101', 'E': '111100110100111', 'H': '101101111101101', 'K': '101101110101101', 'M': '101111111101101', 'O': '111101101101111',
  'P': '111101111100100', 'R': '110101110101101', 'S': '111100111001111', 'T': '111010010010010', 'U': '101101101101111', 'L': '100100100100111', 'I': '111010010010111', '/': '001001010100100', ' ': '000000000000000', '€': '011100110100011'};
function txt(s, x, y, c, k = 1) {for (const ch of s) {const b = F[ch] || F[' ']; for (let i = 0; i < 15; i++) if (b[i] === '1') rect(x + (i % 3) * k, y + Math.floor(i / 3) * k, k, k, c); x += 4 * k;}}

// ---------------------------------------------------------------- Wiese, Gehwege, Straße (fährt von unten nach oben)
for (let y = 0; y < 480; y++) for (let x = 0; x < 270; x++) px(x, y, ((x >> 2) + (y >> 2)) % 2 ? '#3f9e47' : '#47a84e');
for (let i = 0; i < 900; i++) px(R() * 270, R() * 480, R() < 0.5 ? '#5bbd5a' : '#358a3e');
const RX0 = 92, RX1 = 178;
rect(RX0 - 10, 0, 10, 480, '#b9bcc4'); rect(RX1, 0, 10, 480, '#b9bcc4');
for (let y = 0; y < 480; y += 6) {rect(RX0 - 10, y, 10, 1, '#a3a7b0'); rect(RX1, y, 10, 1, '#a3a7b0');}
rect(RX0, 0, RX1 - RX0, 480, '#4a4e58'); for (let i = 0; i < 1500; i++) px(RX0 + R() * (RX1 - RX0), R() * 480, R() < 0.5 ? '#52565f' : '#43474f');
rect(RX0 + 2, 0, 1, 480, '#e8e8e0'); rect(RX1 - 3, 0, 1, 480, '#e8e8e0');
for (let y = -4; y < 480; y += 22) rect(134, y, 2, 11, '#f2f2ea');
for (let i = 0; i < 6; i++) rect(RX0 + 6 + i * 13, 112, 8, 16, '#f2f2ea');                    // Zebrastreifen

// ---------------------------------------------------------------- links: Häuser und Bäume, rechts: Rathaus, Bäume, Säule
function house(x, y, w, h, roof, ridge) {rect(x + 2, y + 2, w, h, 'rgba(0,0,0,0.25)'); rect(x, y, w, h, roof); rect(x, y + (h >> 1), w, 1, ridge); for (let k = 2; k < w - 1; k += 4) px(x + k, y + 2, ridge);}
house(10, 150, 46, 34, '#c9634a', '#9e4a37'); house(16, 196, 40, 40, '#7a6ac9', '#5a4b9e'); house(8, 250, 48, 30, '#d9a441', '#a87a2a'); house(14, 292, 42, 38, '#5b8ec9', '#41699a');
function tree(x, y, r) {disc(x + 2, y + 2, r, 'rgba(0,0,0,0.25)'); disc(x, y, r, '#2f7a3a'); disc(x - 1, y - 1, r - 2, '#3f9a48'); px(x - 2, y - 3, '#7fd07a'); px(x - 3, y - 2, '#7fd07a');}
for (const [x, y, r] of [[70, 160, 6], [72, 210, 5], [68, 300, 7], [24, 344, 6], [60, 350, 5], [210, 330, 6], [250, 300, 5], [205, 160, 5], [252, 350, 7]]) tree(x, y, r);
// Rathaus von oben: Flachdach, Uhrturm mit grünem Dach, Schrift
rect(201, 189, 62, 52, 'rgba(0,0,0,0.25)'); rect(198, 186, 62, 52, '#efe7d6'); rect(198, 186, 62, 2, '#ffffff'); rect(198, 236, 62, 2, '#cfc6b4');
rect(220, 200, 18, 18, '#3f8a6a'); rect(222, 202, 14, 14, '#4fa77f'); rect(228, 208, 2, 2, '#2f6a50');
txt('RATHAUS', 201, 226, '#6a5f50');
// Münzhaufen vor dem Rathaus und Münzspur vom Auto dorthin
const coin = (x, y) => {disc(x, y, 3, '#b8860b'); disc(x, y - 1, 3, '#f4c430'); px(x - 1, y - 2, '#fff2a0'); px(x, y - 1, '#d9a31a');};
for (const [x, y] of [[214, 250], [222, 252], [230, 249], [218, 256], [226, 258], [234, 255], [222, 262], [242, 252]]) coin(x, y);
for (const [x, y] of [[166, 266], [176, 258], [186, 252], [196, 250], [205, 251]]) coin(x, y);
// Blitzersäule rechts am Straßenrand (von oben: graues Quadrat), roter Blitz mit Strahlen zum Auto
const BX = 181, BY = 292;
for (let r = 22; r > 0; r -= 2) {const a = 0.04 + (22 - r) * 0.02; g.fillStyle = `rgba(255,40,50,${a})`; g.beginPath(); g.arc(BX - 2, BY, r, 0, 7); g.fill();}
rect(BX, BY - 5, 8, 10, '#d9dbe2'); rect(BX, BY - 5, 8, 2, '#f4f5f7'); rect(BX + 1, BY - 1, 2, 3, '#1f2128');
for (const [dx, dy] of [[-1, 0], [-1, -1], [-1, 1], [-2, -1], [-2, 1], [0, -1], [0, 1]]) for (let k = 3; k < 12; k++) if (k % 2) px(BX - 1 + dx * k, BY + dy * k * 0.7, k < 6 ? '#ffd0d0' : '#E01E2B');
rect(BX - 2, BY - 1, 2, 3, '#E01E2B');
// Autos: blaues wird geblitzt (rechte Spur, nach oben), gelbes kommt entgegen, grünes weiter vorne
function car(x, y, c, dark, up = true) {rect(x + 2, y + 2, 18, 30, 'rgba(0,0,0,0.3)'); rect(x, y, 18, 30, c); rect(x + 1, y + 1, 16, 28, c);
  const wy = up ? y + 6 : y + 17; rect(x + 3, wy, 12, 6, '#9fd3f0'); rect(x + 3, up ? y + 21 : y + 4, 12, 4, '#7fb3d0'); rect(x + 3, wy + (up ? 7 : -8), 12, 7, dark);
  for (const sx of [-1, 18]) for (const sy of [5, 22]) rect(x + sx, y + sy, 1, 5, '#1d1d22');
  if (up) {px(x + 2, y, '#fff7b0'); px(x + 15, y, '#fff7b0'); px(x + 2, y + 29, '#ff9a3c'); px(x + 15, y + 29, '#ff9a3c');} else {px(x + 2, y + 29, '#fff7b0'); px(x + 15, y + 29, '#fff7b0');}}
car(145, 280, '#3f7fe0', '#2f5fb0'); for (const x of [148, 154, 160]) rect(x, 314, 1, 6 + (x % 4), '#dfe6f0');
car(104, 196, '#f2c230', '#c99a1a', false); car(147, 150, '#3fbf86', '#2f9668');
// Schild „50“ links am Rand (von vorne gezeichnet, wie im Spiel)
rect(78, 242, 2, 16, '#8a8f98'); disc(79, 236, 8, '#ffffff'); for (let a = 0; a < 6.3; a += 0.05) {px(79 + Math.cos(a) * 7, 236 + Math.sin(a) * 7, '#d9534f'); px(79 + Math.cos(a) * 6.4, 236 + Math.sin(a) * 6.4, '#d9534f');}
txt('50', 74, 234, '#1d1d22');
// Anzeige wie im Spiel: Tempo
{const y = 124; rect(10, y, 62, 24, '#14141c'); rect(11, y + 1, 60, 22, '#22222e'); txt('TEMPO', 15, y + 5, '#9fd3f0'); txt('63', 15, y + 13, '#ffffff', 2); txt('KM/H', 33, y + 18, '#9fd3f0');
  rect(198, y, 62, 24, '#14141c'); rect(199, y + 1, 60, 22, '#22222e'); txt('LIMIT', 203, y + 5, '#9fd3f0'); txt('50', 203, y + 13, '#ffffff', 2);}
// Bildschirmzeilen
for (let y = 0; y < 480; y += 2) rect(0, y, 270, 1, 'rgba(0,0,0,0.07)');
window.ready = true;
