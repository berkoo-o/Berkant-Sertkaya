// Lichtbild des Musters: gemaltes, gesichtsloses Porträt in Grau (keine echte Person), danach wie lasergraviert gerastert.
export function rng(s) {return () => {s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296;};}
export function portrait(W = 1128, H = 1440) {
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d'), R = rng(11), s = W / 376; g.scale(s, s);   // gemalt auf 376 x 480
  const weich = (b, f) => {g.save(); g.filter = `blur(${b * s}px)`; f(); g.restore();};
  const oval = (x, y, a, b, f, r = 0) => {g.fillStyle = f; g.beginPath(); g.ellipse(x, y, a, b, r, 0, 7); g.fill();};
  const hell = g.createRadialGradient(188, 200, 40, 188, 220, 330); hell.addColorStop(0, '#e9e9e6'); hell.addColorStop(1, '#c9c9c5'); g.fillStyle = hell; g.fillRect(0, 0, 376, 480);
  const straehne = (x0, y0, x1, y1, x2, y2, x3, y3, w, f) => {g.strokeStyle = f; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.bezierCurveTo(x1, y1, x2, y2, x3, y3); g.stroke();};
  g.lineCap = 'round';
  // Haar hinten
  weich(1.2, () => {g.fillStyle = '#2b2a29'; g.beginPath(); g.moveTo(188, 42); g.bezierCurveTo(96, 40, 78, 128, 74, 210); g.bezierCurveTo(70, 290, 58, 330, 66, 392); g.lineTo(312, 392); g.bezierCurveTo(318, 330, 306, 290, 302, 210); g.bezierCurveTo(298, 128, 280, 40, 188, 42); g.fill();});
  // Hals und Schultern
  weich(1, () => {const n = g.createLinearGradient(140, 0, 240, 0); n.addColorStop(0, '#8d8a87'); n.addColorStop(.45, '#b9b6b2'); n.addColorStop(1, '#6f6c69'); g.fillStyle = n; g.beginPath(); g.moveTo(150, 280); g.lineTo(148, 372); g.quadraticCurveTo(190, 420, 232, 372); g.lineTo(228, 280); g.fill();});
  weich(7, () => oval(190, 316, 50, 26, 'rgba(50,48,46,.75)'));
  weich(.8, () => {const j = g.createLinearGradient(0, 350, 0, 480); j.addColorStop(0, '#4a4a4c'); j.addColorStop(1, '#2a2a2c'); g.fillStyle = j; g.beginPath(); g.moveTo(0, 480); g.bezierCurveTo(4, 420, 60, 394, 142, 366); g.lineTo(190, 470); g.lineTo(236, 366); g.bezierCurveTo(318, 394, 372, 420, 376, 480); g.fill();
    g.fillStyle = '#dcdcda'; g.beginPath(); g.moveTo(144, 362); g.lineTo(128, 388); g.lineTo(186, 470); g.lineTo(190, 480); g.lineTo(196, 470); g.lineTo(252, 388); g.lineTo(234, 362); g.lineTo(190, 420); g.fill();
    g.fillStyle = '#3c3c3e'; g.beginPath(); g.moveTo(126, 372); g.lineTo(104, 416); g.lineTo(140, 424); g.lineTo(178, 480); g.lineTo(190, 480); g.lineTo(128, 388); g.fill(); g.beginPath(); g.moveTo(252, 372); g.lineTo(276, 416); g.lineTo(240, 424); g.lineTo(202, 480); g.lineTo(190, 480); g.lineTo(252, 388); g.fill();});
  // Gesicht: nur Form und Licht, keine Augen, kein Mund
  const kopf = () => {g.beginPath(); g.moveTo(188, 92); g.bezierCurveTo(128, 92, 112, 150, 116, 206); g.bezierCurveTo(118, 262, 150, 322, 189, 324); g.bezierCurveTo(228, 322, 260, 262, 262, 206); g.bezierCurveTo(266, 150, 248, 92, 188, 92);};
  weich(1.1, () => {const f = g.createRadialGradient(168, 190, 16, 190, 210, 128); f.addColorStop(0, '#e3e0dc'); f.addColorStop(.55, '#c6c2be'); f.addColorStop(1, '#85817d'); g.fillStyle = f; kopf(); g.fill();});
  g.save(); kopf(); g.clip();
  weich(13, () => {oval(150, 196, 24, 11, 'rgba(70,66,63,.5)'); oval(226, 196, 24, 11, 'rgba(70,66,63,.55)'); oval(188, 272, 30, 7, 'rgba(80,75,72,.42)'); oval(250, 240, 26, 70, 'rgba(60,57,54,.5)'); oval(188, 104, 90, 26, 'rgba(50,48,46,.6)'); oval(190, 320, 44, 14, 'rgba(70,66,63,.45)');});
  weich(9, () => {oval(182, 226, 7, 30, 'rgba(255,255,255,.32)'); oval(150, 236, 18, 12, 'rgba(255,255,255,.3)'); oval(206, 250, 9, 5, 'rgba(70,66,63,.4)');});
  g.restore();
  // Haar vorn: viele einzelne Strähnen mit Glanz
  const ton = (l, a = .8) => {const v = Math.round(l); return `rgba(${v},${v - 1},${v - 3},${a})`;};
  for (let i = 0; i < 1500; i++) {const li = R() < .47, t = R(), u = R(), sx = li ? -1 : 1, x0 = 176 + (R() - .5) * 16, y0 = 46 + R() * 16;   // Scheitel leicht links
    const weit = 62 + 54 * t, xe = 188 + sx * (weit + 10 * R()), ye = 300 + 96 * u, kx = 188 + sx * (weit * .82 + 16), glanz = Math.exp(-((t - .55) ** 2) / .03);
    straehne(x0, y0, x0 + sx * (34 + 40 * t), y0 - 6 + 20 * (1 - t), kx + sx * 10, 128 + 30 * R(), 188 + sx * (weit + 4), 210 + 20 * R(), .5 + .9 * R(), ton(34 + 30 * R() + 70 * glanz * R(), .55));
    straehne(188 + sx * (weit + 4), 205 + 20 * R(), 188 + sx * (weit + 12), 250, xe + sx * 8, 300, xe - sx * 10 * R(), ye, .5 + .9 * R(), ton(30 + 34 * R() + 46 * glanz * R(), .55));}
  for (let i = 0; i < 520; i++) {const t = R(), sx = R() < .42 ? -1 : 1, x0 = 172 + R() * 10, xe = 188 + sx * (52 + 30 * t);   // Pony, seitlich gelegt
    straehne(x0, 52 + R() * 14, x0 + sx * 26, 76, xe - sx * 10, 104, xe + sx * 9, 196 + 40 * R(), .5 + .8 * R(), ton(36 + 54 * R() * R(), .55));}
  for (let i = 0; i < 60; i++) {const sx = R() < .5 ? -1 : 1, x = 188 + sx * (112 + 10 * R()); straehne(x, 190, x + sx * 6, 250, x + sx * (4 + 10 * R()), 320, x + sx * 12 * R(), 380 + 12 * R(), .35, ton(70, .35));}
  // wie graviert: Grauwerte, Kontrast, feine Zeilen
  const d = g.getImageData(0, 0, W, H), a = d.data; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {const i = (y * W + x) * 4; let v = (.3 * a[i] + .59 * a[i + 1] + .11 * a[i + 2]) / 255; v = Math.min(1, Math.max(0, (v - .5) * 1.12 + .5)); v += (R() - .5) * .05 + .022 * Math.sin(y / s * 5.2);
    a[i] = a[i + 1] = a[i + 2] = Math.max(0, Math.min(255, v * 255)); a[i + 3] = 255;} g.putImageData(d, 0, 0); return c;
}
