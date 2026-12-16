// Moderne Häuserzeilen für den Cockpit-Look (Blitzer, Stil 6, blaue Stunde). Wunsch des Nutzers: „nicht so viereckig, sondern schon modern … nicht so einfach hingeklatscht“.
// buildHouses(ctx, o) bebaut beide Straßenseiten von z -6 bis -258: runde Eckhäuser an den Kreuzungen, Häuser an den Querstraßen, Türme am Ende der Straßenflucht.
// Jedes Haus ist ein Stapel waagerechter Scheiben (Grundriss mit runden Ecken, extrudiert). Details sitzen in Fassaden-Rahmen: lokal läuft u entlang der Fassade
// in Leserichtung, y nach oben, w zur Straße (w = 0 ist die Fassadenlinie). Lokale Hauskoordinaten: a = Abstand von der Straßenachse, v = Lage entlang der Straße.
// Zum Schluss wird alles je Material zu einem Mesh zusammengefasst (keine eigenen Lichter, Leuchten nur emissiv).
// Optionen: seed, lit (Anteil heller Fenster), xmas (Lichterketten, Sterne, Schwibbögen), skyline (Türme und Fortsetzung im Dunst), shadows.
export function buildHouses(ctx, opt = {}) {
  const {THREE, BGU, scene, canvasTex, rbox, PI} = ctx;
  const O = {seed: 3, lit: 0.35, xmas: true, skyline: true, shadows: true, ...opt};
  let sd = 1 + O.seed * 7919;
  const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd(), ri = (a, b) => Math.floor(rr(a, b + 0.999));
  const pick = a => a[Math.floor(rnd() * a.length)], ch = p => rnd() < p, clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  // ================================================================ Texturen
  const noise = (g, w, h, n, a, s = 2) => {for (let i = 0; i < n; i++) {const v = rnd() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${a * rnd()})`; g.fillRect(rnd() * w, rnd() * h, s, s);}};
  const glow = (g, x, y, r, c, a) => {const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${c},${a})`); gr.addColorStop(1, `rgba(${c},0)`); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);};
  const REP = {rep: [1, 1]};
  const grain = canvasTex(256, 256, (g, w, h) => {g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); noise(g, w, h, 9000, 0.08);}, REP);
  const concT = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 50; i++) glow(g, rnd() * w, rnd() * h, 20 + rnd() * 60, '120,120,120', 0.08);
    noise(g, w, h, 6000, 0.08); g.fillStyle = 'rgba(70,70,70,0.35)'; g.fillRect(0, 0, w, 2); g.fillRect(0, h / 2, w, 2); g.fillRect(0, 0, 2, h);
    for (let y = 64; y < h; y += 128) for (let x = 64; x < w; x += 128) {g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill();}}, REP);
  const brick = (cols, mortar) => canvasTex(512, 512, (g, w, h) => {g.fillStyle = mortar; g.fillRect(0, 0, w, h); const rh = h / 12, cw = w / 4;
    for (let r = 0; r < 12; r++) for (let c = -1; c < 4; c++) {g.fillStyle = pick(cols); g.fillRect(c * cw + (r % 2) * cw / 2 + 3, r * rh + 3, cw - 6, rh - 6);} noise(g, w, h, 5000, 0.12);}, REP);
  const brickS = brick(['#cbb89c', '#c2ad90', '#d4c3a8', '#b9a385', '#c7b394'], '#ddd8cf'), brickA = brick(['#55545a', '#4b4a4f', '#5f5d62', '#47464b', '#68666a'], '#8d8c8c');
  const woodT = canvasTex(512, 512, (g, w, h) => {for (let i = 0; i < 16; i++) {const v = rnd(); g.fillStyle = `rgb(${150 + v * 26},${143 + v * 24},${132 + v * 22})`; g.fillRect(i * 32, 0, 32, h);   // vergrautes Holz (neutral, damit nur der Blitz rot wirkt)
    for (let k = 0; k < 14; k++) {g.fillStyle = `rgba(72,66,60,${0.05 + rnd() * 0.08})`; g.fillRect(i * 32 + rnd() * 30, 0, 1 + rnd() * 2, h);} g.fillStyle = 'rgba(34,32,30,0.55)'; g.fillRect(i * 32, 0, 3, h);}}, REP);
  const seamT = canvasTex(256, 256, (g, w, h) => {g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4; i++) {g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(i * 64, 0, 3, h); g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(i * 64 + 3, 0, 2, h);} noise(g, w, h, 2000, 0.05);}, REP);
  const blT = canvasTex(64, 256, (g, w, h) => {g.fillStyle = '#5d6168'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 21.33) {g.fillStyle = '#e4e6e8'; g.fillRect(0, y, w, 15); g.fillStyle = '#a9adb2'; g.fillRect(0, y + 12, w, 3);}}, REP);
  // Helle Fenster: 8 Motive × 4 Lichtfarben (Zellen 128 × 256)
  const star = (g, x, y, r) => {glow(g, x, y, r * 2.4, '255,240,200', 0.85); g.fillStyle = '#fffaf0'; g.beginPath(); for (let j = 0; j < 16; j++) {const a = j * PI / 8, q = j % 2 ? r * 0.38 : r * (j % 4 ? 0.78 : 1); g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q);} g.fill();};
  const LIT = canvasTex(1024, 1024, g => {for (let i = 0; i < 32; i++) {const W = 128, H = 256, k = i >> 2, dark = a => `rgba(70,42,22,${a})`;
    g.save(); g.translate((i % 8) * W, (i >> 3) * H); g.beginPath(); g.rect(0, 0, W, H); g.clip(); g.fillStyle = ['#ffcf8e', '#ffc37a', '#ffdcaa', '#f6ead8'][i % 4]; g.fillRect(0, 0, W, H);
    let gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, 'rgba(255,252,240,0.35)'); gr.addColorStop(0.5, 'rgba(255,240,220,0)'); gr.addColorStop(1, 'rgba(90,50,20,0.5)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    g.fillStyle = dark(0.16); g.fillRect(0, H * 0.62, W, 3);
    if (k === 0) {g.fillStyle = dark(0.75); g.beginPath(); g.moveTo(W * 0.38, H * 0.32); g.lineTo(W * 0.62, H * 0.32); g.lineTo(W * 0.7, H * 0.42); g.lineTo(W * 0.3, H * 0.42); g.fill(); g.fillRect(W * 0.495, 0, 2, H * 0.32); glow(g, W * 0.5, H * 0.45, 40, '255,248,225', 0.9); g.fillStyle = dark(0.35); g.fillRect(W * 0.1, H * 0.66, W * 0.55, H * 0.2);}
    if (k === 1) {g.fillStyle = dark(0.45); g.fillRect(W * 0.52, H * 0.26, W * 0.42, H * 0.52); for (let y = H * 0.3; y < H * 0.76; y += 22) for (let x = W * 0.55; x < W * 0.92; x += 6) {g.fillStyle = pick(['#7c8ea0', '#a58a68', '#8f9c7a', '#c9b48e', '#6d6177']); g.fillRect(x, y, 5, 16);}}
    if (k === 2 || k === 6) for (const s of [0, 1]) {const x = s ? W * 0.74 : 0; gr = g.createLinearGradient(x, 0, x + W * 0.26, 0); for (let j = 0; j <= 6; j++) gr.addColorStop(j / 6, j % 2 ? 'rgba(255,248,236,0.85)' : 'rgba(238,218,188,0.75)'); g.fillStyle = gr; g.fillRect(x, 0, W * 0.26, H);}
    if (k === 3) {g.fillStyle = '#7a5a40'; g.fillRect(W * 0.15, H * 0.74, W * 0.7, H * 0.05); for (let j = 0; j < 10; j++) {g.fillStyle = `rgba(${40 + rnd() * 20},${62 + rnd() * 25},38,0.92)`; g.beginPath(); g.ellipse(W * (0.2 + rnd() * 0.6), H * (0.6 + rnd() * 0.13), 9 + rnd() * 12, 5 + rnd() * 6, rnd() * 3, 0, 7); g.fill();}}
    if (k === 4) star(g, W * 0.5, H * 0.38, 24);
    if (k === 5) {g.strokeStyle = '#3a2a1e'; g.lineWidth = 6; g.beginPath(); g.ellipse(W / 2, H * 0.74, W * 0.38, H * 0.13, 0, PI, 2 * PI); g.stroke(); g.fillStyle = '#3a2a1e'; g.fillRect(W * 0.1, H * 0.735, W * 0.8, 6);
      for (let j = 0; j < 5; j++) {const a = PI + PI * (j + 0.5) / 5, x = W / 2 + Math.cos(a) * W * 0.38, y = H * 0.74 + Math.sin(a) * H * 0.13; g.fillStyle = '#fff6e0'; g.fillRect(x - 2, y - 12, 4, 10); glow(g, x, y - 15, 10, '255,220,150', 0.95);}}
    if (k === 6) for (let j = 0; j <= 10; j++) {const t = j / 10, x = W * (0.05 + 0.9 * t), y = H * 0.3 + Math.sin(t * PI) * 14; glow(g, x, y, 9, '255,225,160', 1); g.fillStyle = '#fffbe8'; g.fillRect(x - 1.5, y - 1.5, 3, 3);}
    if (k === 7) for (let y = 0; y < H * 0.46; y += 8) {g.fillStyle = 'rgba(150,145,140,0.96)'; g.fillRect(0, y, W, 6);}
    g.restore();}});
  const KW = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 7, 7];                                   // Gewichtung der Motive (4 Stern, 5 Schwibbogen, 6 Lichterkette)
  const litUV = (w, h) => {let k = pick(KW); if (!O.xmas && k >= 4 && k <= 6) k = 2; const i = k * 4 + (ch(0.2) ? 3 : Math.floor(rnd() * 3)), x = (i % 8) * 128, y = (i >> 3) * 256, a = w / h;
    let x0 = 2, x1 = 126, y0 = 2, y1 = 254; if (a > 0.5) {const f = 0.5 / a; y0 = 128 - 126 * f; y1 = 128 + 126 * f;} else {const f = a / 0.5; x0 = 64 - 62 * f; x1 = 64 + 62 * f;}
    return [(x + x0) / 1024, 1 - (y + y1) / 1024, (x + x1) / 1024, 1 - (y + y0) / 1024];};

  // ================================================================ Läden: Name, Symbol am Ausleger, warmes Licht, zwei Schildstile
  const SHOPS = [['Bäckerei', 'brezel', 1, [0, 5]], ['Café', 'cup', 1, [1, 4]], ['Apotheke', 'apo', 0, [6, 6]], ['Friseur', 'scissors', 0, [3, 4]], ['Blumen', 'flower', 1, [1, 2]], ['Bücher', 'book', 1, [0, 2]],
    ['Optik', 'glasses', 0, [4, 3]], ['Kiosk', 'paper', 0, [2, 0]], ['Feinkost', 'olive', 1, [5, 0]], ['Eis', 'cone', 0, [2, 1]], ['Fahrräder', 'bike', 0, [3, 0]], ['Weinhandlung', 'wine', 1, [0, 5]]];
  const STY = [{bg: '#2c2e34', fg: '#f6ecd8', w: 600, up: 1}, {bg: '#7b9282', fg: '#ffffff', w: 600}, {bg: '#efe7d5', fg: '#2c2e34', w: 600, box: 1}, {bg: '#33465c', fg: '#ffffff', w: 500, up: 1},
    {bg: null, fg: '#fbf3e4', w: 600}, {bg: '#94724f', fg: '#fff9ee', w: 600}, {bg: '#f6f6f2', fg: '#1b8a4e', w: 700, box: 1}];
  const signAtlas = em => canvasTex(2048, 1920, g => {if (em) {g.fillStyle = '#000'; g.fillRect(0, 0, 2048, 1920);}
    SHOPS.forEach(([name, , , sv], t) => sv.forEach((si, v) => {const st = STY[si], x = v * 1024, y = t * 160, txt = st.up ? name.toUpperCase() : name;
      if (st.bg) {g.fillStyle = em ? (st.box ? '#6a6a6a' : '#000') : st.bg; g.beginPath(); g.roundRect(x + 2, y + 2, 1020, 156, 12); g.fill();}
      g.letterSpacing = st.up ? '10px' : '0px'; g.font = `${st.w} 100px Poppins`; const fs = Math.min(104, 100 * 800 / g.measureText(txt).width);
      g.font = `${st.w} ${fs}px Poppins`; g.fillStyle = em ? (st.box ? '#000' : '#fff') : st.fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, x + 512, y + 84);}));});
  const SG = signAtlas(false), SGE = signAtlas(true);
  const ICO = {
    brezel: ['#2c2e34', '#dba660', g => {g.lineWidth = 20; g.beginPath(); g.moveTo(0, -18); g.bezierCurveTo(-35, -80, -110, -50, -88, 12); g.bezierCurveTo(-70, 70, 70, 70, 88, 12); g.bezierCurveTo(110, -50, 35, -80, 0, -18); g.stroke();
      g.beginPath(); g.moveTo(-48, 50); g.quadraticCurveTo(-5, 10, 22, -28); g.moveTo(48, 50); g.quadraticCurveTo(5, 10, -22, -28); g.stroke();}],
    cup: ['#7b9282', '#ffffff', g => {g.beginPath(); g.moveTo(-50, -26); g.lineTo(50, -26); g.lineTo(40, 40); g.quadraticCurveTo(0, 55, -40, 40); g.closePath(); g.fill(); g.lineWidth = 12; g.beginPath(); g.arc(56, 4, 20, -1.3, 1.3); g.stroke();
      g.beginPath(); g.ellipse(0, 60, 72, 11, 0, 0, 7); g.fill(); g.lineWidth = 7; for (const x of [-22, 2, 26]) {g.beginPath(); g.moveTo(x, -40); g.bezierCurveTo(x - 14, -55, x + 14, -68, x, -84); g.stroke();}}],
    apo: ['#f6f6f2', '#1b8a4e', g => {g.font = '700 150px Poppins'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('A', 0, 12);}],
    scissors: ['#33465c', '#ffffff', g => {g.lineWidth = 12; for (const x of [-30, 30]) {g.beginPath(); g.arc(x, 52, 22, 0, 7); g.stroke();} g.lineWidth = 14; g.beginPath(); g.moveTo(-18, 32); g.lineTo(38, -78); g.moveTo(18, 32); g.lineTo(-38, -78); g.stroke();}],
    flower: ['#efe7d5', '#5c7f55', g => {g.lineWidth = 9; g.beginPath(); g.moveTo(0, 85); g.lineTo(0, -10); g.stroke(); g.beginPath(); g.ellipse(-26, 45, 26, 10, -0.6, 0, 7); g.ellipse(26, 30, 26, 10, 0.6, 0, 7); g.fill();
      g.fillStyle = '#e2a3b6'; g.beginPath(); g.moveTo(-34, -60); g.lineTo(-18, -38); g.lineTo(0, -66); g.lineTo(18, -38); g.lineTo(34, -60); g.quadraticCurveTo(40, -8, 0, -4); g.quadraticCurveTo(-40, -8, -34, -60); g.fill();}],
    book: ['#2c2e34', '#f6ecd8', g => {g.beginPath(); g.moveTo(0, -40); g.quadraticCurveTo(-40, -62, -86, -48); g.lineTo(-86, 46); g.quadraticCurveTo(-40, 32, 0, 54); g.quadraticCurveTo(40, 32, 86, 46); g.lineTo(86, -48); g.quadraticCurveTo(40, -62, 0, -40); g.fill();
      g.strokeStyle = '#2c2e34'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, -40); g.lineTo(0, 54); g.stroke();}],
    glasses: ['#f6f6f2', '#2c2e34', g => {g.lineWidth = 12; for (const x of [-44, 44]) {g.beginPath(); g.arc(x, 8, 32, 0, 7); g.stroke();} g.beginPath(); g.arc(0, 8, 14, PI * 1.15, PI * 1.85); g.stroke(); g.beginPath(); g.moveTo(-76, 4); g.lineTo(-96, -16); g.moveTo(76, 4); g.lineTo(96, -16); g.stroke();}],
    paper: ['#33465c', '#ffffff', g => {g.font = '600 54px Poppins'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = '4px'; g.fillText('KIOSK', 4, 6); g.letterSpacing = '0px';}],
    olive: ['#5f6f52', '#f3ead2', g => {g.lineWidth = 7; g.beginPath(); g.moveTo(-80, 60); g.quadraticCurveTo(0, 20, 80, -60); g.stroke(); for (let j = 0; j < 5; j++) {const x = -60 + j * 32, y = 48 - j * 26; g.beginPath(); g.ellipse(x, y - 16, 22, 8, -0.9, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + 12, y + 10, 22, 8, 0.3, 0, 7); g.fill();}
      g.fillStyle = '#a7b46a'; g.beginPath(); g.ellipse(10, 40, 15, 20, 0.4, 0, 7); g.fill();}],
    cone: ['#efe7d5', '#c99a62', g => {g.beginPath(); g.moveTo(-38, -6); g.lineTo(38, -6); g.lineTo(0, 92); g.closePath(); g.fill(); for (const [x, y, c] of [[-22, -26, '#9fd3bf'], [22, -26, '#efb8c6'], [0, -58, '#f6eccb']]) {g.fillStyle = c; g.beginPath(); g.arc(x, y, 30, 0, 7); g.fill();}}],
    bike: ['#2c2e34', '#ffffff', g => {g.lineWidth = 9; for (const x of [-52, 52]) {g.beginPath(); g.arc(x, 30, 36, 0, 7); g.stroke();} g.beginPath(); g.moveTo(-52, 30); g.lineTo(-12, -30); g.lineTo(40, -30); g.lineTo(52, 30); g.moveTo(-12, -30); g.lineTo(4, 30); g.lineTo(40, -30); g.moveTo(-22, -46); g.lineTo(0, -46); g.moveTo(40, -30); g.lineTo(34, -52); g.stroke();}],
    wine: ['#3f3b46', '#f3e6d3', g => {g.lineWidth = 8; g.beginPath(); g.moveTo(-40, -70); g.quadraticCurveTo(-44, 10, 0, 14); g.quadraticCurveTo(44, 10, 40, -70); g.stroke(); g.beginPath(); g.moveTo(0, 14); g.lineTo(0, 70); g.moveTo(-30, 72); g.lineTo(30, 72); g.stroke();
      g.globalAlpha = 0.6; g.beginPath(); g.moveTo(-40, -30); g.quadraticCurveTo(-40, 8, 0, 10); g.quadraticCurveTo(40, 8, 40, -30); g.fill(); g.globalAlpha = 1;}]};
  const ICT = canvasTex(1024, 768, g => SHOPS.forEach(([, ic], t) => {const [bg, ink, f] = ICO[ic]; g.save(); g.translate((t % 4) * 256 + 128, (t >> 2) * 256 + 128);
    g.fillStyle = bg; g.beginPath(); g.arc(0, 0, 127, 0, 7); g.fill(); g.strokeStyle = ink; g.lineWidth = 7; g.beginPath(); g.arc(0, 0, 112, 0, 7); g.stroke();
    g.fillStyle = ink; g.lineCap = 'round'; g.lineJoin = 'round'; f(g); g.restore();}));
  // Rückwände der Läden (Zellen 512 × 240, entsprechen 6 m × 2,8 m)
  const SI = [{wall: '#e9d7b9', sh: '#8a6343', it: 'loaf', c: ['#c58a4a', '#b07438', '#d9a463', '#9c6633']}, {wall: '#a9b7a0', sh: '#6e5440', it: 'cup', c: ['#f4efe6', '#e9e1d2', '#d8cbb5'], board: 1},
    {wall: '#f4f5f2', sh: '#dfe3e0', it: 'box', c: ['#ffffff', '#cfe6d8', '#bcd3e8', '#f2f2f2', '#9cc8ae']}, {wall: '#d9d4cc', sh: '#3b3d44', it: 'mirror'},
    {wall: '#cfd8c4', sh: '#6c7f5a', it: 'leaf', c: ['#5f8550', '#7aa063', '#e9b9c6', '#f4ecd2', '#f0d18a']}, {wall: '#e6dccb', sh: '#7a5a40', it: 'book', c: ['#5b6b7c', '#8a9a7b', '#c4a77a', '#6e5d73', '#d8cfbf', '#9aa9b8']},
    {wall: '#f2f2ef', sh: '#d6d6d2', it: 'specs', c: ['#2c2e34', '#7c6650', '#5a6c80']}, {wall: '#e8e8e4', sh: '#b9bcc0', it: 'mag', c: ['#6d8fb5', '#e3c06a', '#9ab58a', '#d99aa8', '#f2f2f2', '#8c8fa8']},
    {wall: '#e4d6bd', sh: '#6b4f38', it: 'jar', c: ['#a1883c', '#6f7d3f', '#c9a46a', '#8b6f4e', '#d8c08a']}, {wall: '#d7ece3', sh: '#f4f1ea', it: 'cup', c: ['#f2c9d3', '#bfe3d2', '#f7eac0'], board: 1},
    {wall: '#d5d9de', sh: '#4a4d55', it: 'bike'}, {wall: '#5a4a3e', sh: '#2e241d', it: 'bottle', c: ['#2f4a35', '#3b4f2e', '#6b4b2a', '#2a3a2e']}];
  const SHOPT = canvasTex(2048, 720, g => SI.forEach((s, t) => {const W = 512, H = 240; g.save(); g.translate((t % 4) * W, (t >> 2) * H); g.beginPath(); g.rect(0, 0, W, H); g.clip();
    g.fillStyle = s.wall; g.fillRect(0, 0, W, H); const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, 'rgba(255,250,240,0.35)'); gr.addColorStop(1, 'rgba(40,25,10,0.28)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    if (s.it === 'mirror') for (let x = 30; x < W; x += 120) {g.fillStyle = '#3b3d44'; g.fillRect(x - 4, 46, 78, 128); g.fillStyle = '#c9d5de'; g.fillRect(x, 50, 70, 120); g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(x + 8, 56, 14, 108);}
    else if (s.it === 'bike') {g.strokeStyle = '#2c2e34'; g.lineWidth = 5; for (let x = 70; x < W; x += 130) {for (const dx of [-32, 32]) {g.beginPath(); g.arc(x + dx, 110, 28, 0, 7); g.stroke();} g.beginPath(); g.moveTo(x - 32, 110); g.lineTo(x - 6, 84); g.lineTo(x + 32, 110); g.moveTo(x - 6, 84); g.lineTo(x + 24, 84); g.stroke();}}
    else for (const y of [72, 128, 184]) {g.fillStyle = s.sh; g.fillRect(0, y, W, 7);
      for (let x = 4; x < W - 10;) {const c = pick(s.c), it = s.it; let w = 14; g.fillStyle = c;
        if (it === 'loaf') {w = 40; g.beginPath(); g.ellipse(x + 18, y - 11, 18, 11, 0, 0, 7); g.fill();}
        else if (it === 'book') {w = 7 + rnd() * 6; const h = 30 + rnd() * 16; g.fillRect(x, y - h, w - 1, h);}
        else if (it === 'box') {w = 16; const h = 18 + rnd() * 12; g.fillRect(x, y - h, w - 3, h);}
        else if (it === 'jar') {w = 22; g.fillRect(x, y - 26, 18, 26); g.fillStyle = '#d9d0c0'; g.fillRect(x, y - 30, 18, 5);}
        else if (it === 'bottle') {w = 12; g.fillRect(x, y - 30, 9, 30); g.fillRect(x + 3, y - 40, 3, 10);}
        else if (it === 'mag') {w = 26; g.fillRect(x, y - 36, 23, 36);}
        else if (it === 'specs') {w = 40; g.strokeStyle = c; g.lineWidth = 3; for (const dx of [10, 26]) {g.beginPath(); g.arc(x + dx, y - 16, 7, 0, 7); g.stroke();}}
        else if (it === 'leaf') {w = 24; g.beginPath(); g.arc(x + 12, y - 14, 13, 0, 7); g.fill();}
        else {w = 22; g.fillRect(x, y - 16, 16, 16);}
        x += w + (rnd() < 0.08 ? 20 : 2);}}
    if (s.board) {g.fillStyle = '#2a2b2e'; g.fillRect(190, 14, 130, 52); g.fillStyle = 'rgba(255,255,255,0.75)'; for (let j = 0; j < 4; j++) g.fillRect(202, 24 + j * 10, 60 + rnd() * 40, 3);}
    for (let x = 40; x < W; x += 110) glow(g, x, 6, 60, '255,248,230', 0.8);
    g.restore();}));
  const NUM = canvasTex(1024, 768, g => {for (let i = 0; i < 64; i++) {const x = (i % 8) * 128, y = (i >> 3) * 96; g.fillStyle = '#2b2d33'; g.fillRect(x, y, 128, 96); g.strokeStyle = '#e8e2d4'; g.lineWidth = 3; g.strokeRect(x + 8, y + 8, 112, 80);
    g.font = '600 54px Poppins'; g.fillStyle = '#f4efe4'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(i + 1), x + 64, y + 51);}});
  const shopUV = (t, f0, f1) => {const x = (t % 4) * 512, y = (t >> 2) * 240; return [(x + 512 * f0) / 2048, 1 - (y + 240) / 720, (x + 512 * f1) / 2048, 1 - y / 720];};
  const icoUV = t => {const x = (t % 4) * 256, y = (t >> 2) * 256; return [x / 1024, 1 - (y + 256) / 768, (x + 256) / 1024, 1 - y / 768];};
  const numUV = n => {const i = (n - 1) % 64, x = (i % 8) * 128, y = (i >> 3) * 96; return [x / 1024, 1 - (y + 96) / 768, (x + 128) / 1024, 1 - y / 768];};

  // ================================================================ Materialien (je Schlüssel ein Mesh am Ende); uv > 0 = Weltkoordinaten-UV in Metern
  const MS = {}, mat = (k, p, sh = true, uv = 0) => {MS[k] = {m: new THREE.MeshStandardMaterial({roughness: 0.85, ...p}), sh, uv};};
  const dec = {polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4};                          // Flächen kurz vor einer Wand: kein Flimmern
  const E = (c, i, x = {}) => ({color: 0x000000, emissive: c, emissiveIntensity: i, roughness: 0.9, ...x});
  [['plW', 0xf3f0ea], ['plC', 0xece2cb], ['plG', 0xd6d6d2], ['plS', 0xdcc9a8], ['plSage', 0xb8c6ac], ['plBlue', 0xafbac7]].forEach(([k, c]) => mat(k, {color: c, map: grain, envMapIntensity: 2.1}, true, 3));
  mat('conc', {color: 0xd3d1cc, map: concT, envMapIntensity: 2.1}, true, 2.4); mat('brickS', {map: brickS, envMapIntensity: 1.5}, true, 1); mat('brickA', {map: brickA, envMapIntensity: 1.5}, true, 1); mat('wood', {map: woodT, roughness: 0.75}, true, 2);
  mat('metA', {color: 0x5a5d65, map: seamT, roughness: 0.55, metalness: 0.45}, true, 2); mat('stD', {color: 0x616469, map: grain, roughness: 0.6}, true, 2); mat('stL', {color: 0xd2cab9, map: grain, roughness: 0.7}, true, 2);
  mat('frA', {color: 0x35383f, roughness: 0.5, metalness: 0.5}); mat('frW', {color: 0xefefeb, roughness: 0.5}); mat('frB', {color: 0x80705c, roughness: 0.45, metalness: 0.6}); mat('frL', {color: 0xbcbfc4, roughness: 0.4, metalness: 0.6});
  mat('gl1', {color: 0x1b2433, roughness: 0.36, metalness: 0.2, envMapIntensity: 2.4, ...dec}, false); mat('gl2', {color: 0x262d3a, roughness: 0.38, metalness: 0.3, envMapIntensity: 2.2, ...dec}, false);
  mat('rail', {color: 0xdde9f0, roughness: 0.32, metalness: 0.1, transparent: true, opacity: 0.34, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 1.6}, false);
  mat('frost', {color: 0xe2e8ec, roughness: 0.4, transparent: true, opacity: 0.82, side: THREE.DoubleSide}, false);
  mat('sgl', {color: 0xb6c6d4, roughness: 0.26, transparent: true, opacity: 0.14, depthWrite: false, envMapIntensity: 2.5}, false);
  mat('lit', {}, false); MS.lit.m = new THREE.MeshLambertMaterial({color: 0x101214, emissive: 0xffffff, emissiveMap: LIT, emissiveIntensity: 1.05, ...dec});   // ohne Glanz: kein Sonnenreflex mit Bloom
  mat('bl', {color: 0xc4c8cc, map: blT, roughness: 0.55, metalness: 0.3, ...dec}, false);
  mat('sbk', E(0xffffff, 0.95, {emissiveMap: SHOPT, ...dec}), false); mat('siw', E(0xf1d6b0, 0.6, dec), false); mat('sin', E(0xe6ecf0, 0.62, dec), false);
  mat('sce', E(0xfff0d8, 0.95), false); mat('scn', E(0xf6f9ff, 1.0), false); mat('sfl', E(0x8d6c4f, 0.5), false);
  mat('fur', E(0xa07a55, 0.6), false); mat('furW', E(0xe9e5dc, 0.62), false); mat('furD', E(0x45484f, 0.5), false); mat('lgl', E(0xffdcae, 0.8, dec), false);
  mat('lamp', {color: 0xfff6e2, emissive: 0xfff0d2, emissiveIntensity: 2.6}, false); mat('bulb', {color: 0xffe7b8, emissive: 0xffd89c, emissiveIntensity: 2.2}, false);   // Fassung 3: ruhiger (vorher 5, funkelte mit dem Bloom)
  mat('sign', {map: SG, emissive: 0xfff2dc, emissiveMap: SGE, emissiveIntensity: 1.3, roughness: 0.5, alphaTest: 0.5, ...dec}, false); mat('sgb', {color: 0x2f3238, roughness: 0.5, metalness: 0.4}, false);
  mat('ico', {map: ICT, emissive: 0xffffff, emissiveMap: ICT, emissiveIntensity: 0.6, roughness: 0.5, ...dec}, false); mat('num', {map: NUM, emissive: 0xffffff, emissiveMap: NUM, emissiveIntensity: 0.7, ...dec}, false);
  mat('mail', {color: 0xc2c6cb, roughness: 0.35, metalness: 0.6}, false); mat('blk', {color: 0x1c1d21, roughness: 0.6}, false);
  mat('pl1', {color: 0x46623f, flatShading: true}); mat('pl2', {color: 0x64824e, flatShading: true}); mat('con', {color: 0x304a35, flatShading: true}); mat('trk', {color: 0x5d4b3c});
  mat('flA', E(0xe7b3c2, 0.7), false); mat('flB', E(0xf3e7c4, 0.7), false); mat('flG', E(0x5f8a50, 0.45), false);
  mat('rg', {color: 0x7a8c5c, map: grain}, false, 2); mat('pv', {color: 0x1f2b3e, roughness: 0.18, metalness: 0.6}, false); mat('tec', {color: 0xaaacaf, roughness: 0.6, metalness: 0.3});

  // ================================================================ Geometrie-Helfer
  const BK = {}, put = (k, g) => (BK[k] || (BK[k] = [])).push(g);
  const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
  const frame = (x, z, nx, nz) => ({M: new THREE.Matrix4().makeBasis(V3(nz, 0, -nx), V3(0, 1, 0), V3(nx, 0, nz)).setPosition(x, 0, z)});   // u = y × n
  const sub = (F, u, w, nu, nw) => ({M: F.M.clone().multiply(frame(u, w, nu, nw).M)});
  const geoAt = (k, F, g, u, y, w) => {g.translate(u, y, w); g.applyMatrix4(F.M); put(k, g);};
  const bx = (k, F, u0, u1, y0, y1, w0, w1, r = 0) => {if (u1 - u0 < 0.005 || y1 - y0 < 0.005 || w1 - w0 < 0.005) return;
    geoAt(k, F, r ? rbox(u1 - u0, y1 - y0, w1 - w0, r) : new THREE.BoxGeometry(u1 - u0, y1 - y0, w1 - w0), (u0 + u1) / 2, (y0 + y1) / 2, (w0 + w1) / 2);};
  const setUV = (g, q) => {const a = g.attributes.uv; for (let i = 0; i < a.count; i++) a.setXY(i, q[0] + a.getX(i) * (q[2] - q[0]), q[1] + a.getY(i) * (q[3] - q[1]));};
  const pl = (k, F, u0, u1, y0, y1, w, q) => {if (u1 - u0 < 0.01) return; const g = new THREE.PlaneGeometry(u1 - u0, y1 - y0); if (q) setUV(g, q); geoAt(k, F, g, (u0 + u1) / 2, (y0 + y1) / 2, w);};
  const plU = (k, F, u, d, w0, w1, y0, y1, q) => {const g = new THREE.PlaneGeometry(w1 - w0, y1 - y0); if (q) setUV(g, q); g.rotateY(d * PI / 2); geoAt(k, F, g, u, (y0 + y1) / 2, (w0 + w1) / 2);};   // Normale ±u
  const plY = (k, F, u0, u1, w0, w1, y, d) => {const g = new THREE.PlaneGeometry(u1 - u0, w1 - w0); g.rotateX(-d * PI / 2); geoAt(k, F, g, (u0 + u1) / 2, y, (w0 + w1) / 2);};  // Normale ±y
  const W2 = (b, a, v) => [b.o[0] + a * b.dA[0] + v * b.dB[0], b.o[1] + a * b.dA[1] + v * b.dB[1]];
  const kOf = r => Math.max(2, Math.min(16, Math.round(r * 3.2)));
  // Grundriss als Polygon (lokal a/v): Straßenlinie xl, Rückseite xb, Enden zn/zf, Ecken [Straße-nah, Straße-fern, hinten-fern, hinten-nah]
  function fpoly(xl, xb, zn, zf, R, K) {const P = [], c = (x, z, r, k, sx, sz, a0) => {if (r < 0.03) return P.push([x, z]); for (let i = 0; i <= k; i++) {const a = a0 + PI / 2 * i / k; P.push([x + sx * r + r * Math.cos(a), z + sz * r + r * Math.sin(a)]);}};
    c(xl, zn, R[0], K[0], 1, -1, PI / 2); c(xl, zf, R[1], K[1], 1, 1, PI); c(xb, zf, R[2], K[2], -1, 1, 1.5 * PI); c(xb, zn, R[3], K[3], -1, -1, 0); return P;}
  // Scheibe von y0 bis y1: Fassadenlinie xs, versetzt um oS an Straße und Querstraße, um oF an freien Enden (an Brandwänden nie nach außen)
  function slice(k, b, y0, y1, xs, oS = 0, oF = oS, R = b.r) {if (y1 - y0 < 0.005) return;
    const e = t => t === 'cross' ? oS : t === 'party' ? Math.min(oF, 0) : oF, ro = (r, o) => r < 0.03 ? 0 : Math.max(0.02, r + o);
    const P = fpoly(xs - oS, b.xb + (b.solo ? oF : 0), b.zn + e(b.endN), b.zf - e(b.endF), [ro(R[0], oS), ro(R[1], oS), ro(R[2], oF), ro(R[3], oF)], R.map(kOf));
    let g = new THREE.ExtrudeGeometry(new THREE.Shape(P.map(([a, v]) => {const [x, z] = W2(b, a, v); return new THREE.Vector2(x, -z);})), {depth: y1 - y0, bevelEnabled: false, curveSegments: 1});
    g.rotateX(-PI / 2); g.translate(0, y0, 0); if (R.some(r => r > 0.5)) g = BGU.toCreasedNormals(g, 0.6); put(k, g);}
  // Fassaden-Rahmen: Straßenseite, Stirnseite (nah/fern), Sehnen einer runden Ecke
  function fMain(b, xs, rn = b.r[0], rf = b.r[1]) {const N = [-b.dA[0], -b.dA[1]], pos = N[1] * b.dB[0] - N[0] * b.dB[1] > 0, v0 = pos ? b.zf + rf : b.zn - rn, [x, z] = W2(b, xs, v0);
    return {...frame(x, z, N[0], N[1]), L: b.zn - b.zf - rn - rf, uOf: v => pos ? v - v0 : v0 - v};}
  function fEnd(b, near, xs, r, rb = 0) {const N = near ? b.dB : [-b.dB[0], -b.dB[1]], pos = N[1] * b.dA[0] - N[0] * b.dA[1] > 0, a0 = pos ? xs + r : b.xb - rb, [x, z] = W2(b, a0, near ? b.zn : b.zf);
    return {...frame(x, z, N[0], N[1]), L: b.xb - rb - xs - r, uOf: a => pos ? a - a0 : a0 - a};}
  function fChords(b, near, xs, r, w) {const ca = xs + r, cv = near ? b.zn - r : b.zf + r, rho = r + w, k = kOf(r), a0 = near ? PI / 2 : PI, C = W2(b, ca, cv), out = [];
    for (let i = 0; i < k; i++) {const p = [i, i + 1].map(j => {const a = a0 + PI / 2 * j / k; return W2(b, ca + rho * Math.cos(a), cv + rho * Math.sin(a));});
      const m = [(p[0][0] + p[1][0]) / 2 - C[0], (p[0][1] + p[1][1]) / 2 - C[1]], l = Math.hypot(m[0], m[1]), N = [m[0] / l, m[1] / l];
      const d = (p[1][0] - p[0][0]) * N[1] - (p[1][1] - p[0][1]) * N[0], q = d > 0 ? p[0] : p[1]; out.push({...frame(q[0], q[1], N[0], N[1]), L: Math.abs(d), j: d > 0 ? i : k - 1 - i, k});}
    return out;}
  const segs = (b, xs) => {const S = [{...fMain(b, xs), kind: 'main'}];
    if (b.endN !== 'party') S.push({...fEnd(b, true, xs, b.r[0], b.r[3]), kind: b.endN}); if (b.endF !== 'party') S.push({...fEnd(b, false, xs, b.r[1], b.r[2]), kind: b.endF}); return S;};
  const chords = (b, xs, w) => [0, 1].filter(i => b.r[i] > 0.4).flatMap(i => fChords(b, i === 0, xs, b.r[i], w));

  // ================================================================ Fassadenbausteine
  let LP = O.lit;                                                                                     // Anteil heller Fenster im aktuellen Haus
  function fill(F, u0, u1, y0, y1, w, gk) {if (u1 - u0 < 0.1) return; const r = rnd();               // Fensterfüllung: warmes Licht, Spiegelglas oder Raffstore
    if (r < LP) return pl('lit', F, u0, u1, y0, y1, w, litUV(u1 - u0, y1 - y0));
    if (gk) pl(gk, F, u0, u1, y0, y1, w);
    if (r > 0.86) {const h = (y1 - y0) * rr(0.3, 0.95); pl('bl', F, u0, u1, y1 - h, y1, w + 0.012, [0, 0, 1, h]);}}
  function cells(F, y0, y1, w, p, mk = 'frA') {if (F.L < 0.3) return; const n = Math.max(1, Math.round(F.L / p)), q = F.L / n;   // Fensterband mit Pfosten
    for (let j = 0; j <= n; j++) {const u = clamp(j * q, 0.035, F.L - 0.035); bx(mk, F, u - 0.035, u + 0.035, y0, y1, w, w + 0.07);}
    for (let j = 0; j < n; j++) fill(F, j * q + 0.035, (j + 1) * q - 0.035, y0, y1, w + 0.014, null);}
  const chordCells = (b, xs, y0, y1, w) => {for (const C of chords(b, xs, w)) {bx('frA', C, -0.03, 0.03, y0, y1, 0, 0.07); fill(C, 0.03, C.L - 0.03, y0, y1, 0.014, null);}};
  function win(F, u0, u1, y0, y1, fd, fk, gk, o = {}) {const t = o.t ?? 0.07;                         // Fenster mit vorstehendem Rahmen (Laibung), Füllung 2,5 cm vor der Wand
    bx(fk, F, u0, u1, y0, y0 + t, 0, fd); bx(fk, F, u0, u1, y1 - t, y1, 0, fd); bx(fk, F, u0, u0 + t, y0 + t, y1 - t, 0, fd); bx(fk, F, u1 - t, u1, y0 + t, y1 - t, 0, fd);
    fill(F, u0 + t, u1 - t, y0 + t, y1 - t, 0.025, gk);
    if (u1 - u0 > 1.9) {const m = (u0 + u1) / 2; bx(fk, F, m - 0.03, m + 0.03, y0 + t, y1 - t, 0.025, 0.08);}
    if (o.rail) {pl('rail', F, u0 + t, u1 - t, y0 + t, y0 + 1.0, fd - 0.04); bx('frA', F, u0 + t, u1 - t, y0 + 1.0, y0 + 1.04, fd - 0.06, fd - 0.02);}}
  let nBulbs = 0;
  function bulbs(F, u0, u1, y, w) {if (nBulbs++ % 2) return; const n = Math.max(1, Math.round((u1 - u0) / 1.6)), q = (u1 - u0) / n;   // Lichterkette, zwischen den Haltern durchhängend (Fassung 3: nur jede zweite)
    for (let s = 0; s < n; s++) for (let j = 0; j < 7; j++) {const t = j / 7; geoAt('bulb', F, new THREE.OctahedronGeometry(0.028, 0), u0 + (s + t) * q, y - Math.sin(t * PI) * 0.12, w);}}
  const railRun = (F, u0, u1, y, w, lights) => {pl('rail', F, u0, u1, y, y + 1.0, w); bx('frA', F, u0, u1, y + 1.0, y + 1.05, w - 0.025, w + 0.025); if (lights) bulbs(F, u0, u1, y + 0.97, w + 0.05);};
  function plant(F, u, y, w, s = 1) {bx('frA', F, u - 0.22 * s, u + 0.22 * s, y, y + 0.42 * s, w - 0.2 * s, w + 0.2 * s); const g = new THREE.IcosahedronGeometry(0.34 * s, 1); g.scale(1, 1.2, 1); geoAt(pick(['pl1', 'pl2']), F, g, u, y + 0.72 * s, w);}
  const grid = (b, S, i, y, ex = []) => {const {ww, p, tall, stag, fd} = b.win, L = S.L, n = Math.floor((L - 0.8) / p); if (n < 1) return;   // Lochfenster einer Etage
    const off = (L - n * p) / 2 + (stag ? ((i % 2) - 0.5) * p * 0.3 : 0);
    for (let j = 0; j < n; j++) {const u = off + (j + 0.5) * p, u0 = u - ww / 2, u1 = u + ww / 2; if (u0 < 0.35 || u1 > L - 0.35 || ex.some(([a, c]) => u1 > a - 0.25 && u0 < c + 0.25)) continue;
      win(S, u0, u1, y + (tall ? 0.14 : 0.85), y + 2.6, fd, b.frM, b.glM, {rail: tall && fd >= 0.15});}};

  // ================================================================ Erdgeschoss: Pfeiler, Läden mit Innenraum, Hauseingang
  function gfRow(b, F, kind) {const L = F.L, pw = 0.42, door = kind === 'main' && L > 8.5, nS = kind === 'main' && L > 15.5 ? 2 : 1, dw = 1.75;
    const parts = Array(nS).fill('shop'); if (door) parts.splice(b.doorEnd ? parts.length : 0, 0, 'door');
    const sw = (L - pw * (parts.length + 1) - (door ? dw : 0)) / nS; let u = 0, si = 0;
    for (const p of parts) {bx(b.gfM, F, u, u + pw, 0.3, 3.1, -1.9, 0); u += pw;
      if (p === 'door') {entry(b, F, u, u + dw); u += dw;} else {shop(b, F, u, u + sw, kind === 'main' ? b.shops[si++] : b.shopX, kind); u += sw;}}
    bx(b.gfM, F, u, L, 0.3, 3.1, -1.9, 0);}
  function shop(b, F, u0, u1, t, kind) {const warm = SHOPS[t][2], wg = -0.3, wb = -1.86, y0 = 0.3, y1 = 3.1;
    pl('sbk', F, u0, u1, y0, y1, wb, shopUV(t, 0, Math.min(1, (u1 - u0) / 6)));
    if (!b.lod) {plY(warm ? 'sce' : 'scn', F, u0, u1, wb, wg, y1 - 0.02, -1); bx('sfl', F, u0, u1, y0, y0 + 0.03, wb, wg);
      plU(warm ? 'siw' : 'sin', F, u0 + 0.015, 1, wb, wg, y0, y1); plU(warm ? 'siw' : 'sin', F, u1 - 0.015, -1, wb, wg, y0, y1); furnish(F, u0, u1, t);}
    pl('sgl', F, u0, u1, y0, y1, wg);
    const n = Math.max(1, Math.round((u1 - u0) / 1.7)); for (let j = 0; j <= n; j++) {const u = u0 + (u1 - u0) * j / n; bx('frA', F, Math.max(u0, u - 0.03), Math.min(u1, u + 0.03), y0, y1, wg - 0.04, wg + 0.04);}
    bx('frA', F, u0, u1, y1 - 0.06, y1, wg - 0.04, wg + 0.04); bx('frA', F, u0, u1, y0, y0 + 0.07, wg - 0.04, wg + 0.04);
    const du = u0 + (u1 - u0) / n * 0.86; bx('frL', F, du - 0.02, du + 0.02, 0.95, 1.9, wg + 0.04, wg + 0.08);                 // Türgriff der Ladentür
    sign(b, F, u0, u1, t); if (kind === 'main' && !b.lod && b.maxOut > 0.5 && ch(0.75)) {const u = [u1 + 0.21, u0 - 0.21].find(x => !bladeHidden(F, x, b)); if (u !== undefined) blade(b, F, u, t);}}
  // Schrift nicht hinter Säule oder Schild 50: aus der Startpose (z = 0) und vom Ende der Fahrt (z = -14) aus gesehen (Prüfung 09.12.2026).
  // Ein verdeckter Ausleger wandert ans andere Ende des Ladens (oder entfällt), ein verdecktes Ladenschild entfällt. Verbraucht keine Zufallszahlen.
  const OCC = [[0, 4.15, -24, 0.32, 0.14, 3.6], [0, 4.1, -14, 0.44, 0.14, 3.1], [-14, 4.15, -24, 0.32, 0.14, 3.6]];   // [Kamera-z, x, z, Halbbreite, y unten, y oben]
  const hidden = (F, ua, wa, ub, wb, y, rY) => {const P = [V3(ua, y, wa).applyMatrix4(F.M), V3(ub, y, wb).applyMatrix4(F.M)];
    return OCC.some(([cz, ox, oz, r, y0, y1]) => {const d = cz - oz, A = P.map(p => [(p.x - 1.38) / (cz - p.z), (p.y - 1.22) / (cz - p.z), cz - p.z]);
      if (d < 0.5 || A.some(a => a[2] < d)) return false; const lo = Math.min(A[0][0], A[1][0]), hi = Math.max(A[0][0], A[1][0]), e = (A[0][1] + A[1][1]) / 2, er = rY / Math.min(A[0][2], A[1][2]);
      return hi > (ox - 1.38 - r) / d && lo < (ox - 1.38 + r) / d && e + er > (y0 - 1.22) / d && e - er < (y1 - 1.22) / d;});};
  const bladeHidden = (F, u, b) => {const wm = Math.min(0.58, b.xg - 6.92); return hidden(F, u, 0, u, wm, 3.38, 0.3);};
  function sign(b, F, u0, u1, t) {const v = (t + b.id) % 2, st = STY[SHOPS[t][3][v]], yc = (3.1 + b.gfH) / 2 + 0.02, sw = Math.min(u1 - u0 - 0.3, 4.3, (b.gfH - 3.1 - 0.24) * 6.4), sh = sw / 6.4, um = (u0 + u1) / 2;
    if (hidden(F, um - sw / 2, 0.06, um + sw / 2, 0.06, yc, sh / 2 + 0.03)) return;
    if (st.bg) bx('sgb', F, um - sw / 2 - 0.03, um + sw / 2 + 0.03, yc - sh / 2 - 0.03, yc + sh / 2 + 0.03, 0, 0.045);
    const c = t * 2 + v; pl('sign', F, um - sw / 2, um + sw / 2, yc - sh / 2, yc + sh / 2, st.bg ? 0.06 : 0.035, [(v * 1024 + 2) / 2048, 1 - (t * 160 + 158) / 1920, (v * 1024 + 1022) / 2048, 1 - (t * 160 + 2) / 1920]);}
  function blade(b, F, u, t) {const wm = Math.min(0.58, b.xg - 6.92), rad = 0.25, wc = wm - rad - 0.02, yc = 3.38;                  // Ausleger quer zur Fassade (ab 3,1 m Höhe)
    bx('frA', F, u - 0.06, u + 0.06, yc + 0.18, yc + 0.4, 0, 0.03); bx('frA', F, u - 0.018, u + 0.018, yc + 0.27, yc + 0.31, 0.03, wm); bx('frA', F, u - 0.012, u + 0.012, yc + rad - 0.01, yc + 0.27, wc - 0.01, wc + 0.01);
    const e = new THREE.CylinderGeometry(rad, rad, 0.05, 32); e.rotateZ(PI / 2); geoAt('frB', F, e, u, yc, wc);
    for (const d of [1, -1]) {const g = new THREE.CircleGeometry(rad * 0.94, 32); setUV(g, icoUV(t)); g.rotateY(d * PI / 2); geoAt('ico', F, g, u + d * 0.027, yc, wc);}}
  function entry(b, F, u0, u1) {const wn = -1.2, um = (u0 + u1) / 2;                                                                // Nische mit Tür, Briefkästen, Klingel, Vordach, Hausnummer
    bx(b.gfM, F, u0, u1, 0.3, 3.1, -1.9, wn); bx(b.gfM, F, u0, u1, 2.55, 3.1, wn, 0);
    bx(b.doorM, F, u0 + 0.12, u0 + 1.12, 0.3, 2.42, wn, wn + 0.05); pl('lgl', F, u0 + 0.47, u0 + 0.77, 0.7, 2.2, wn + 0.056); bx('frL', F, u0 + 0.95, u0 + 0.99, 0.9, 1.5, wn + 0.05, wn + 0.09);
    pl('lgl', F, u0 + 1.24, u1 - 0.12, 0.4, 2.42, wn + 0.015); bx('frA', F, u0 + 1.12, u0 + 1.24, 0.3, 2.42, wn, wn + 0.06); bx('frA', F, u1 - 0.12, u1, 0.3, 2.42, wn, wn + 0.06);
    plY('lamp', F, um - 0.12, um + 0.12, wn / 2 - 0.12, wn / 2 + 0.12, 2.545, -1);
    bx('mail', F, u0, u0 + 0.1, 0.95, 1.5, wn + 0.12, wn + 0.62); for (let r = 0; r < 3; r++) for (let c = 0; c < 2; c++) bx('blk', F, u0 + 0.1, u0 + 0.108, 1.38 - r * 0.15, 1.395 - r * 0.15, wn + 0.17 + c * 0.24, wn + 0.33 + c * 0.24);
    bx('mail', F, u1 - 0.04, u1, 1.15, 1.55, wn + 0.12, wn + 0.3); for (let r = 0; r < 4; r++) bx('lamp', F, u1 - 0.05, u1 - 0.04, 1.47 - r * 0.08, 1.49 - r * 0.08, wn + 0.2, wn + 0.22);
    const cw = Math.min(0.58, b.xg - 6.92, b.maxOut); bx(b.canM, F, u0 - 0.2, u1 + 0.2, 2.62, 2.72, 0, cw, 0.03); for (const d of [-0.45, 0.45]) plY('lamp', F, um + d - 0.06, um + d + 0.06, cw / 2 - 0.06, cw / 2 + 0.06, 2.615, -1);
    bx('frA', F, u1 - 0.025, u1, 1.92, 2.15, -0.52, -0.22); plU('num', F, u1 - 0.03, -1, -0.51, -0.23, 1.93, 2.14, numUV(b.no));}   // Hausnummer innen an der Nische
  function furnish(F, u0, u1, t) {const W = u1 - u0, n = Math.max(1, Math.round(W / 1.5));                                                // angedeutete Einrichtung
    for (let j = 0; j < n; j++) {const u = u0 + (j + 0.5) * W / n; bx('frA', F, u - 0.006, u + 0.006, 2.58, 3.08, -1.06, -1.04); geoAt('lamp', F, new THREE.SphereGeometry(0.11, 12, 8), u, 2.48, -1.05);}
    const cyl = (k, u, y, w, r, h) => geoAt(k, F, new THREE.CylinderGeometry(r, r, h, 12), u, y + h / 2, w);
    const spots = n2 => Array.from({length: n2}, (_, j) => u0 + (j + 0.5) * W / n2);
    if ([0, 2, 6, 8, 9, 11].includes(t)) {bx('furW', F, u0 + 0.35, u1 - 0.35, 0.33, 1.15, -1.5, -1.0); bx('lgl', F, u0 + 0.4, u1 - 0.4, 1.15, 1.42, -1.45, -1.05);
      for (let u = u0 + 0.55; u < u1 - 0.55; u += 0.34) geoAt(t === 9 ? pick(['flA', 'flB', 'flG']) : t === 11 ? 'furD' : 'fur', F, rbox(0.22, 0.11, 0.15, 0.04), u, 1.2, -1.25);}
    if (t === 1) for (const u of spots(Math.max(1, Math.round(W / 1.6)))) {cyl('furW', u, 0.72, -0.85, 0.3, 0.04); cyl('furD', u, 0.33, -0.85, 0.03, 0.39); bx('fur', F, u - 0.5, u - 0.2, 0.33, 0.8, -1.05, -0.65); bx('fur', F, u + 0.2, u + 0.5, 0.33, 0.8, -1.05, -0.65);}
    if (t === 3) for (const u of spots(Math.max(1, Math.round(W / 1.3)))) {bx('furD', F, u - 0.25, u + 0.25, 0.33, 0.85, -1.3, -0.8); bx('furD', F, u - 0.25, u + 0.25, 0.85, 1.35, -1.3, -1.2);}
    if (t === 4 || t === 5 || t === 7) for (const u of spots(Math.max(1, Math.round(W / 0.8)))) {if (t === 4) {cyl('furD', u, 0.33, -0.62, 0.15, 0.35); const g = new THREE.IcosahedronGeometry(0.22, 1); g.scale(1, 1.3, 1); geoAt(pick(['flA', 'flB', 'flG']), F, g, u, 0.9, -0.62);}
      else {bx('fur', F, u - 0.3, u + 0.3, 0.33, 0.8, -0.85, -0.5); for (let k = 0; k < 3; k++) bx(pick(['flB', 'furW', 'furD']), F, u - 0.25 + k * 0.17, u - 0.12 + k * 0.17, 0.8, 0.86 + rnd() * 0.12, -0.78, -0.57);}}
    if (t === 10) for (const u of spots(Math.max(1, Math.round(W / 1.5)))) {for (const d of [-0.36, 0.36]) geoAt('furD', F, new THREE.TorusGeometry(0.32, 0.025, 6, 20), u + d, 0.65, -0.7); bx('furD', F, u - 0.36, u + 0.36, 0.84, 0.87, -0.71, -0.69); bx('furD', F, u - 0.05, u + 0.05, 0.65, 1.1, -0.71, -0.69);}}
  function roundShop(b, near) {const r = b.rG[near ? 0 : 1];                                                                                // runde Ladenfront an der Ecke
    for (const c of fChords(b, near, b.xg, r, -0.3)) {pl('sbk', c, 0.02, c.L - 0.02, 0.3, 3.1, 0, shopUV(b.shopX, c.j / c.k, (c.j + 1) / c.k)); pl('sgl', c, 0, c.L, 0.3, 3.1, 0.03); bx('frA', c, -0.03, 0.03, 0.3, 3.1, -0.02, 0.06);}}

  // ================================================================ Obergeschosse
  function erkers(b) {const F = fMain(b, b.xf), ed = Math.min(0.62, b.xf - 6.93), n = F.L > 13 ? 2 : 1, ew = rr(2.6, 3.1), out = [], y0 = b.gfH + 0.25, y1 = b.gfH + (b.nUp - 1) * b.fh - 0.15;
    for (let j = 0; j < n; j++) {const um = F.L * (n === 1 ? 0.5 : 0.27 + 0.46 * j), u0 = um - ew / 2, u1 = um + ew / 2; out.push([u0, u1]); bx(b.erkM, F, u0, u1, y0, y1, 0, ed, 0.05);
      const Ff = sub(F, 0, ed, 0, 1), Fa = sub(F, u0, 0, -1, 0), Fb = sub(F, u1, 0, 1, 0);
      for (let i = 0; i < b.nUp - 1; i++) {const y = b.gfH + i * b.fh; win(Ff, u0 + 0.3, u1 - 0.3, y + 0.7, y + 2.55, 0.06, b.frM, b.glM);
        win(Fa, 0.1, ed - 0.08, y + 0.7, y + 2.55, 0.04, b.frM, b.glM, {t: 0.05}); win(Fb, -ed + 0.08, -0.1, y + 0.7, y + 2.55, 0.04, b.frM, b.glM, {t: 0.05});}}
    return out;}
  function balconies(b, F, y, i) {const bd = b.bd, L = F.L, sp = [];
    if (b.balc === 0) sp.push([0.3, L - 0.3]); else {const n = Math.max(2, Math.round(L / 5.5)), q = L / n; for (let j = 0; j < n; j++) if (b.balc === 1 || (i + j) % 2 === 0) sp.push([j * q + 0.35, (j + 1) * q - 0.35]);}
    for (const [a, c] of sp) {bx(b.slabM, F, a, c, y, y + 0.2, 0, bd, 0.05); railRun(F, a + 0.05, c - 0.05, y + 0.2, bd - 0.06, O.xmas && ch(0.22));
      for (const [u, d] of [[a + 0.05, 1], [c - 0.05, -1]]) plU('rail', F, u, d, 0.02, bd - 0.07, y + 0.2, y + 1.0);
      if (ch(0.55)) plant(F, rr(a + 0.4, c - 0.4), y + 0.2, bd * 0.55);}}
  function fins(b) {const fd = Math.min(0.32, b.xf - 6.93), y0 = b.gfH, y1 = b.yTop + 0.55;
    for (const S of segs(b, b.xf)) {const d = S.kind === 'main' ? fd : 0.25, n = Math.max(1, Math.round(S.L / b.finSp)); for (let j = 0; j <= n; j++) {const u = clamp(j * S.L / n, 0.04, S.L - 0.04); bx(b.finM, S, u - 0.035, u + 0.035, y0, y1, 0, d);}}
    for (const C of chords(b, b.xf, 0)) bx(b.finM, C, -0.035, 0.035, y0, y1, 0, 0.25);}
  function sideWins(b, near, yMin) {const F = fEnd(b, near, b.xf, b.r[near ? 0 : 1]);                                                // Fenster in freiliegenden Brandwänden
    for (let i = 0; i < b.nUp; i++) {const y = b.gfH + i * b.fh; if (y + 0.85 < yMin) continue; for (const a of [b.xf + 1.7, b.xf + 4.6]) if (a + 1.2 < b.xb) {const u = F.uOf(a); win(F, u - 0.6, u + 0.6, y + 0.85, y + 2.55, 0.12, b.frM, b.glM);}}}
  function staffel(b, y) {const st = rr(1.7, 2.3), ins = e => e === 'cross' ? st : e === 'party' ? 0.8 : st * 0.6, h = 2.9;               // zurückgesetztes Dachgeschoss mit Terrasse
    const s2 = {...b, xf: b.xf + st, zn: b.zn - ins(b.endN), zf: b.zf + ins(b.endF), endN: 'free', endF: 'free', r: b.r.map((r, i) => i < 2 && r > 0.4 ? Math.max(0, r - st) : 0)};
    slice('wood', b, y, y + 0.04, b.xf, -0.15, -0.15);
    slice(b.glM, s2, y, y + h, s2.xf); for (const S of segs(s2, s2.xf)) cells(S, y + 0.04, y + h, 0, 1.6); chordCells(s2, s2.xf, y + 0.04, y + h, 0);
    slice(b.capM, s2, y + h, y + h + 0.28, s2.xf, 0.45, 0.45);
    const lights = O.xmas && ch(0.4);
    for (const S of segs(b, b.xf)) railRun(S, 0.1, S.L - 0.1, y + 0.04, -0.14, lights && S.kind === 'main');
    for (const C of chords(b, b.xf, -0.14)) railRun(C, 0, C.L, y + 0.04, 0, false);
    const F = fMain(b, b.xf); for (let u = 1.2; u < F.L - 1; u += rr(2.4, 3.6)) plant(F, u, y + 0.04, -st / 2 - 0.1, rr(0.9, 1.25));
    return {s2, y: y + h + 0.28};}
  function roof(b, y, xs) {const F = fMain(b, xs), D = b.xb - xs, um = F.L * rr(0.3, 0.7);                                               // Technik, Antenne, Lüfter, Photovoltaik, Gründach
    if (F.L < 3 || D < 4) return;
    slice('rg', b, y, y + 0.05, xs, -0.4, -0.4);
    bx('tec', F, um - 1.2, um + 1.2, y, y + 1.3, -D + 0.8, -D + 2.6, 0.08);
    if (ch(0.6)) {geoAt('frL', F, new THREE.CylinderGeometry(0.025, 0.035, 3.4, 6), um + 0.7, y + 3.0, -D + 1.7); bx('frL', F, um + 0.3, um + 1.1, y + 4.2, y + 4.23, -D + 1.69, -D + 1.71);}
    for (let j = 0; j < 2; j++) geoAt('frL', F, new THREE.CylinderGeometry(0.14, 0.14, 0.7, 10), rr(0.8, F.L - 0.8), y + 0.35, -rr(1.5, Math.max(1.6, D - 3.2)));
    if (ch(0.5) && D > 7) for (let u = 1.4; u < F.L - 1.4; u += 2.0) for (const w of [-3.0, -4.6]) {const g = new THREE.BoxGeometry(1.8, 0.04, 1.0); g.rotateX(-0.42); geoAt('pv', F, g, u, y + 0.45, w);}}

  // ================================================================ ein Haus
  function house(b) {const {gfH, fh, nUp} = b, yTop = gfH + nUp * fh, T = b.typ, xf = b.xf, rG = b.rG || [0, 0, 0, 0];
    LP = O.lit * b.litF; b.yTop = yTop;
    // Erdgeschoss: Sockel, Kern (bei Läden 1,9 m zurück), Blende für die Schilder
    if (b.gf === 'shop') {slice(b.gfM, b, 0.12, 0.3, b.xg, 0, 0, rG); slice(b.gfM, b, 0.3, 3.1, b.xg, -1.9, 0, rG); slice(b.gfM, b, 3.1, gfH, b.xg, 0, 0, rG);
      gfRow(b, fMain(b, b.xg, rG[0], rG[1]), 'main');
      for (const near of [true, false]) if ((near ? b.endN : b.endF) === 'cross') {gfRow(b, fEnd(b, near, b.xg, rG[near ? 0 : 1]), 'cross'); if (rG[near ? 0 : 1] > 0.4) roundShop(b, near);}}
    else {slice(b.wallM, b, 0.12, gfH, xf); if (!b.plain) for (const S of segs(b, xf)) {bx(b.glM, S, 0.3, S.L - 0.3, 0.4, gfH - 0.5, 0, 0.03); cells(S, 0.45, gfH - 0.55, 0.035, 1.8);}}
    if (b.plain) {for (let i = 0; i < nUp; i++) {const y = gfH + i * fh; slice(b.wallM, b, y, y + 1, xf); slice(b.glM, b, y + 1, y + fh, xf, -0.2, -0.2);} slice(b.wallM, b, yTop, yTop + 0.6, xf); return;}
    // Obergeschosse je Haustyp
    if (T === 'T1' || T === 'T4') {
      for (let i = 0; i < nUp; i++) {const y = gfH + i * fh, yb = y + b.bh, y1 = y + fh;
        slice(b.wallM, b, y, yb, xf); slice('frA', b, yb, yb + 0.05, xf, -0.13, -0.13); slice(b.glM, b, yb + 0.05, y1, xf, -0.24, -0.24);
        for (const S of segs(b, xf)) cells(S, yb + 0.05, y1, -0.24, b.pitch); chordCells(b, xf, yb + 0.05, y1, -0.24);}
      slice(b.wallM, b, yTop, yTop + 0.55, xf); if (T === 'T4') fins(b);
    } else if (T === 'T1b') {
      for (let i = 0; i < nUp; i++) {const y = gfH + i * fh, y1 = y + fh, lights = O.xmas && ch(0.3);
        slice(b.slabM, b, y, y + 0.22, xf, b.bd, b.bd); slice(b.wallM, b, y + 0.22, y1, xf);
        for (const S of segs(b, xf)) {grid(b, S, i, y + 0.08); railRun(S, 0, S.L, y + 0.22, b.bd - 0.05, lights && S.kind === 'main');
          if (S.kind === 'main') for (const e of ['N', 'F']) if (b['end' + e] === 'party') plU('frost', S, clamp(S.uOf(e === 'N' ? b.zn : b.zf), 0.03, S.L - 0.03), S.uOf(e === 'N' ? b.zn : b.zf) > S.L / 2 ? -1 : 1, 0.03, b.bd - 0.08, y + 0.22, y + 2.0);
          if (S.kind === 'cross') {const ub = S.uOf(b.xb); plU('rail', S, clamp(ub, 0.03, S.L - 0.03), ub > S.L / 2 ? -1 : 1, 0.03, b.bd - 0.08, y + 0.22, y + 1.2);}}
        for (const C of chords(b, xf, 0)) {fill(C, 0.05, C.L - 0.05, y + 0.36, y + 2.66, 0.025, b.glM); bx('frA', C, -0.03, 0.03, y + 0.22, y + 2.72, 0, 0.06);}
        for (const C of chords(b, xf, b.bd - 0.05)) railRun(C, 0, C.L, y + 0.22, 0, false);}
      slice(b.slabM, b, yTop, yTop + 0.55, xf);
    } else {                                                                                                      // T2 Lochfassade, T3 Balkone, T5 Erker
      slice(b.wallM, b, gfH, yTop + 0.55, xf);
      if (b.ledge) for (let i = 1; i < nUp; i++) slice(b.ledgeM, b, gfH + i * fh - 0.05, gfH + i * fh + 0.05, xf, 0.04, -0.01);
      const ex = T === 'T5' ? erkers(b) : [];
      for (let i = 0; i < nUp; i++) {const y = gfH + i * fh; for (const S of segs(b, xf)) grid(b, S, i, y, S.kind === 'main' && i < nUp - 1 ? ex : []); if (T === 'T3') balconies(b, fMain(b, xf), y, i);}
      for (const near of [true, false]) {const nb = near ? b.nbN : b.nbF; if ((near ? b.endN : b.endF) === 'party' && nb) sideWins(b, near, nb.gfH + nb.nUp * nb.fh + 0.6);}
    }
    slice(b.capM, b, yTop + 0.55, yTop + 0.6, xf, 0.04, 0.04);                                                     // Abdeckung der Attika
    if (b.staffel) {const s = staffel(b, yTop + 0.6); roof(s.s2, s.y, s.s2.xf);} else roof(b, yTop + 0.6, xf);}

  // ================================================================ Baulücke mit Mauer, Tor, Hecke und Bäumen im Hof
  function tree(x, z, h, cr, conifer) {const tk = new THREE.CylinderGeometry(0.1, 0.16, h * 0.5, 7); tk.translate(x, 0.12 + h * 0.25, z); put('trk', tk);
    if (conifer) {const hc = h * 0.85, y0 = 0.12 + h * 0.15, c = new THREE.ConeGeometry(cr, hc, 10); c.translate(x, y0 + hc / 2, z); put('con', c);
      if (O.xmas) for (let j = 0; j < 46; j++) {const t = j / 46, a = t * PI * 9, q = cr * (1 - t) + 0.04, g = new THREE.OctahedronGeometry(0.035, 0); g.translate(x + Math.cos(a) * q, y0 + t * hc * 0.95, z + Math.sin(a) * q); put('bulb', g);}}
    else for (let j = 0; j < 3; j++) {const g = new THREE.IcosahedronGeometry(cr * (j ? 0.68 : 1), 1); g.scale(1, 1.12, 1); g.translate(x + (j ? (j - 1.5) * cr * 0.7 : 0), 0.12 + h * (j ? 0.78 : 0.62), z + (j ? rr(-0.3, 0.3) * cr : 0)); put(pick(['pl1', 'pl2']), g);}}
  const SK = O.skip, gaps = {}, inSkip = (zn, zf) => SK && zf < SK[0] && zn > SK[1];   // Tunnel-Lücke (Rathaus über der Straße): dort keine Häuser
  function gap(s, z0, z1) {if (inSkip(Math.max(z0, z1), Math.min(z0, z1))) return;const b = {o: [0, 0], dA: [s, 0], dB: [0, 1], zn: z0, zf: z1, r: [0, 0, 0, 0]}, F = fMain(b, 7.5), L = F.L, g0 = L / 2 - 0.6, g1 = L / 2 + 0.6;
    for (const [a, c] of [[0, g0], [g1, L]]) {bx('conc', F, a, c, 0.12, 0.62, -0.22, 0); bx('pl1', F, a + 0.1, c - 0.1, 0.12, 1.25, -0.95, -0.3, 0.2);}
    for (let u = g0 + 0.08; u < g1 - 0.04; u += 0.11) bx('frA', F, u - 0.012, u + 0.012, 0.2, 1.26, -0.12, -0.096);
    bx('frA', F, g0, g1, 1.26, 1.32, -0.13, -0.09); bx('frA', F, g0, g1, 0.15, 0.2, -0.13, -0.09); bx('stL', F, g0, g1, 0.12, 0.145, -9, -0.22);
    const cr = Math.min(2.0, (z0 - z1) / 2 - 0.35), zc = (z0 + z1) / 2, xmasTree = O.xmas && !gap.done && z0 < -20; if (xmasTree) gap.done = true;
    tree(s * rr(12, 14), zc, rr(6.5, 8.5), cr, xmasTree); tree(s * rr(17, 20), zc + rr(-0.5, 0.5), rr(7, 9.5), cr, false);}

  // ================================================================ Bebauung der Hauptstraße
  const WM = {T1: ['plW', 'plC', 'conc', 'plG'], T1b: ['plW', 'plC', 'plSage', 'conc'], T2: ['brickS', 'brickS', 'plC', 'plSage', 'plBlue', 'plS', 'brickA'], T3: ['plW', 'plC', 'plG', 'plS', 'wood'], T4: ['metA', 'plG', 'plBlue', 'conc'], T5: ['plC', 'plS', 'plSage', 'brickS', 'plW']};
  const no = {1: 1, '-1': 2}, prefShop = {1: [0, 1, 2, 9], '-1': [4, 5, 6, 3]}, recent = {1: [], '-1': []};
  const nextShop = s => {let t = prefShop[s].shift(); while (t === undefined || recent[s].includes(t)) {t = Math.floor(rnd() * 12); if (!recent[s].includes(t)) break;} recent[s].push(t); if (recent[s].length > 5) recent[s].shift(); return t;};
  let id = 0, lastTyp = '';
  function newHouse(s, zn, zf, endN, endF, x = {}) {const corner = endN === 'cross' || endF === 'cross';
    let typ = x.typ || (corner ? (ch(0.5) ? 'T1' : 'T1b') : pick(['T1', 'T2', 'T2', 'T3', 'T3', 'T4', 'T5', 'T5'])); if (!corner && !x.typ && typ === lastTyp) typ = pick(['T2', 'T3', 'T5']); lastTyp = typ;
    const b = {id: id++, o: [0, 0], dA: [s, 0], dB: [0, 1], s, zn, zf, endN, endF, typ, gf: 'shop', gfH: pick([4.1, 4.2, 4.35]), fh: 3.2, xg: 7.5, xf: 7.5, xb: 7.5 + rr(11.5, 14), litF: rr(0.6, 1.4),
      lod: zn < -150, maxOut: 0.6, r: [0, 0, 0, 0], nUp: x.nUp || (corner ? ri(4, 5) : pick([2, 3, 3, 4, 4, 4, 5, 5])), doorEnd: ch(0.5), no: no[s]};
    no[s] += 2; b.wallM = pick(WM[typ]); b.glM = pick(['gl1', 'gl2']); b.frM = pick(['frA', 'frA', 'frB', 'frW', 'frL']); b.gfM = pick(['stL', 'stL', 'stD', 'metA', typ === 'T2' || typ === 'T5' ? b.wallM : 'stL']); b.capM = pick(['frL', 'frA']);
    b.slabM = pick(['plW', 'conc']); b.finM = b.wallM === 'metA' ? pick(['wood', 'frW']) : pick(['wood', 'frW', 'frB']); b.erkM = pick(['wood', 'metA', 'frB', 'plW']); b.doorM = pick(['wood', 'frA', 'frB']); b.canM = pick(['frA', 'frW']);
    b.ledgeM = b.wallM.startsWith('brick') ? 'conc' : 'frW'; b.ledge = typ === 'T2' && ch(0.5); b.staffel = typ !== 'T4' && ch(corner ? 0.6 : 0.5);
    b.shops = [nextShop(s), nextShop(s)]; b.shopX = pick([1, 9, 11, 8, 6]);
    if (typ === 'T1' || typ === 'T4') {b.bh = rr(0.85, 1.05); b.pitch = rr(1.25, 1.6); b.finSp = rr(0.55, 0.8); if (typ === 'T4') b.xf = 7.5 + rr(0, 0.2);
      if (!corner) for (const i of [0, 1]) if (ch(0.55)) b.r[i] = pick([0.6, 0.9, 1.2]);}
    if (typ === 'T2') {b.win = {ww: rr(1.1, 1.5), p: rr(2.2, 3.0), tall: ch(0.5), stag: ch(0.35), fd: pick([0.08, 0.15, 0.22])}; b.xf = 7.5 + (ch(0.3) ? 0.25 : 0);}
    if (typ === 'T3') {b.win = {ww: rr(1.0, 1.25), p: rr(2.0, 2.6), tall: true, stag: false, fd: 0.06}; b.xf = 7.5 + rr(0.6, 0.9); b.bd = b.xf - 6.93; b.balc = ri(0, 2);}
    if (typ === 'T5') {b.win = {ww: rr(1.2, 1.4), p: rr(2.4, 2.8), tall: ch(0.4), stag: false, fd: 0.1}; b.xf = 7.5 + rr(0.1, 0.25); b.nUp = Math.max(3, b.nUp);}
    if (typ === 'T1b') {b.win = {ww: 1.15, p: rr(2.1, 2.5), tall: true, stag: false, fd: 0.06}; b.bd = rr(1.3, 1.6); b.xf = b.xg = 6.93 + b.bd;
      if (endN === 'cross') b.zn -= b.bd; if (endF === 'cross') b.zf += b.bd;}
    if (corner) {const r = rr(3.8, 4.8); if (endN === 'cross') b.r[0] = r; if (endF === 'cross') b.r[1] = r; b.rG = [...b.r]; b.xb = 7.5 + rr(14.5, 16);}
    return Object.assign(b, x);}
  // Blöcke zwischen den Kreuzungen (1 m Abstand zur Querstraße, dazu 0,3 m für Vorsprünge)
  const BLOCKS = [[-6, -56.7, 'free', 'cross'], [-71.3, -126.7, 'cross', 'cross'], [-141.3, -258, 'cross', 'free']], all = [];
  for (const s of [1, -1]) for (const [za, zb, eN, eF] of BLOCKS) {
    const cN = eN === 'cross' ? rr(15.5, 17.5) : 0, cF = eF === 'cross' ? rr(15.5, 17.5) : 0, mids = []; let rest = za - zb - cN - cF;
    while (rest > 0.1) {if (mids.length && mids[mids.length - 1] > 0 && rest > 22 && ch(0.16)) {const g = rr(4.2, 5.5); mids.push(-g); rest -= g; continue;}
      const w = rest < 19 ? rest : rr(9.5, Math.min(16.5, rest - 9.5)); mids.push(w); rest -= w;}
    const seq = [...(cN ? [cN] : []), ...mids, ...(cF ? [cF] : [])], hs = []; let z = za;
    seq.forEach((w, i) => {if (w < 0) {gap(s, z, z + w); z += w; return;}
      hs.push(newHouse(s, z, z - w, i === 0 ? eN : seq[i - 1] < 0 ? 'free' : 'party', i === seq.length - 1 ? eF : seq[i + 1] < 0 ? 'free' : 'party')); z -= w;});
    hs.forEach((h, i) => {if (h.endN === 'party') h.nbN = hs[i - 1]; if (h.endF === 'party') h.nbF = hs[i + 1];}); all.push(...hs);}
  // Häuser an den Querstraßen (Fassade nach +z, von der Kamera aus frontal zu sehen), hinter den Eckhäusern bis |x| = 44
  for (const zc of [-71.3, -141.3]) for (const s of [1, -1]) {const c = all.find(h => h.s === s && h.endN === 'cross' && Math.abs(h.zn - zc) < 3); if (!c) continue;
    const x0 = c.xb, typ = pick(['T1', 'T2']), b = newHouse(1, s > 0 ? 44 : -x0, s > 0 ? x0 : -44, s > 0 ? 'free' : 'party', s > 0 ? 'party' : 'free', {typ, maxOut: 0.25, xb: 7.5 + rr(10, 12), lod: zc < -100});
    Object.assign(b, {o: [0, zc + 7.5], dA: [0, -1], dB: [1, 0], s: 0}); if (typ === 'T2') b.win.fd = Math.min(b.win.fd, 0.15); b.xf = 7.5; all.push(b);}
  // Skyline: Türme und Fortsetzung der Straßenflucht im Dunst (nur dort ist über der Straße Himmel zu sehen)
  if (O.skyline) {
    for (const s of [1, -1]) for (let z = -262; z > -340;) {const w = rr(12, 20); all.push(newHouse(s, z, z - w, 'free', 'free', {typ: 'T1', gf: 'none', plain: true, nUp: ri(4, 7), solo: true, xb: 7.5 + rr(12, 16)})); z -= w + rr(0, 4);}
    for (const [s, a0, z0, w, d, n] of [[1, 12, -300, 20, 18, 17], [-1, 13, -335, 22, 20, 23], [1, 30, -360, 22, 22, 26], [-1, 34, -290, 18, 18, 14]]) {
      const r = Math.min(w, d) * 0.28, b = newHouse(s, z0, z0 - w, 'free', 'free', {typ: 'T1', gf: 'none', nUp: n, fh: 3.4, xf: a0, xg: a0, xb: a0 + d, solo: true, staffel: false, lod: true, litF: 0.8});
      b.r = [r, r, r, r]; b.bh = 1.1; b.pitch = 1.8; all.push(b);}}
  if (SK) for (let i = all.length - 1; i >= 0; i--) {const h = all[i]; if (Math.abs(h.s) !== 1 || !inSkip(h.zn, h.zf)) continue;
    const g = gaps[h.s] ||= [h.zn, h.zf]; g[0] = Math.max(g[0], h.zn); g[1] = Math.min(g[1], h.zf); all.splice(i, 1);}
  all.forEach(house);

  // ================================================================ je Material zusammenfassen
  const keep = ['position', 'normal', 'uv'];
  const prep = g => {if (g.index) g = g.toNonIndexed(); for (const a of Object.keys(g.attributes)) if (!keep.includes(a)) g.deleteAttribute(a);
    if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); g.clearGroups(); return g;};
  const wuv = (g, s) => {const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) {const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)), x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      if (ay > ax && ay > az) uv.setXY(i, x / s, z / s); else if (ax > az) uv.setXY(i, z / s, y / s); else uv.setXY(i, x / s, y / s);}};
  const group = new THREE.Group(); group.name = 'houses'; let tris = 0;
  for (const k in BK) {const D = MS[k]; if (!D) throw new Error('Material fehlt: ' + k); const gs = BK[k].map(prep); if (D.uv) gs.forEach(g => wuv(g, D.uv));
    const g = BGU.mergeGeometries(gs); tris += g.attributes.position.count / 3; const m = new THREE.Mesh(g, D.m); m.castShadow = O.shadows && D.sh; m.receiveShadow = !D.m.transparent; m.name = 'houses_' + k; group.add(m);}
  scene.add(group);
  return {group, houses: all, gaps, meshes: group.children.length, tris: Math.round(tris)};
}
