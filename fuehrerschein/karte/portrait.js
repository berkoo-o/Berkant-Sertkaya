// Lichtbild des Musters: gemaltes, gesichtsloses Porträt in Grau (keine echte Person), danach wie lasergraviert gerastert.
export function rng(s) {return () => {s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296;};}
// person 1 = Erika (lange Haare), 2 = zweite Musterperson mit kurzen Haaren
export function portrait(W = 1128, H = 1440, person = 1) {
  if (person === 2) return portrait2(W, H);
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d'), R = rng(11), s = W / 376; g.scale(s, s);   // gemalt auf 376 x 480
  const weich = (b, f) => {g.save(); g.filter = `blur(${b * s}px)`; f(); g.restore();};
  const oval = (x, y, a, b, f, r = 0) => {g.fillStyle = f; g.beginPath(); g.ellipse(x, y, a, b, r, 0, 7); g.fill();};
  const hell = g.createRadialGradient(188, 200, 40, 188, 220, 330); hell.addColorStop(0, '#e9e9e6'); hell.addColorStop(1, '#c9c9c5'); g.fillStyle = hell; g.fillRect(0, 0, 376, 480);
  g.lineCap = 'round';
  const ton = (l, a = .8) => {const v = Math.round(l); return `rgba(${v},${v - 1},${v - 3},${a})`;};
  // Haar hinter dem Hals: dunkler als vorn, unten ungleichmäßig
  weich(1.4, () => {g.fillStyle = '#4b4845'; g.beginPath(); g.moveTo(96, 190); g.bezierCurveTo(100, 110, 130, 74, 176, 70); g.bezierCurveTo(232, 72, 268, 110, 280, 190); g.bezierCurveTo(292, 260, 300, 320, 290, 366); g.lineTo(272, 380); g.lineTo(258, 370); g.lineTo(244, 384); g.lineTo(134, 384); g.lineTo(120, 370); g.lineTo(104, 380); g.lineTo(86, 364); g.bezierCurveTo(78, 320, 84, 260, 96, 190); g.fill();});
  // Hals und Schultern
  weich(1, () => {const n = g.createLinearGradient(140, 0, 240, 0); n.addColorStop(0, '#8d8a87'); n.addColorStop(.45, '#b9b6b2'); n.addColorStop(1, '#6f6c69'); g.fillStyle = n; g.beginPath(); g.moveTo(150, 280); g.lineTo(148, 372); g.quadraticCurveTo(190, 420, 232, 372); g.lineTo(228, 280); g.fill();});
  weich(7, () => oval(190, 318, 50, 24, 'rgba(50,48,46,.62)'));
  weich(.8, () => {const n = g.createLinearGradient(0, 336, 0, 384); n.addColorStop(0, 'rgba(178,175,171,0)'); n.addColorStop(1, 'rgba(180,177,173,1)'); g.fillStyle = n; g.beginPath(); g.moveTo(149, 330); g.bezierCurveTo(148, 366, 122, 378, 92, 386); g.lineTo(120, 470); g.lineTo(262, 470); g.lineTo(288, 386); g.bezierCurveTo(258, 378, 232, 366, 231, 330); g.fill();});
  weich(6, () => {g.strokeStyle = 'rgba(70,66,62,.40)'; g.lineWidth = 5; for (const v of [-1, 1]) {g.beginPath(); g.moveTo(190 + v * 10, 412); g.quadraticCurveTo(190 + v * 40, 402, 190 + v * 78, 398); g.stroke();}});   // Schlüsselbein
  weich(.8, () => {g.fillStyle = '#d3d3d0'; g.beginPath(); g.moveTo(104, 388); g.bezierCurveTo(128, 448, 252, 448, 276, 388); g.lineTo(290, 480); g.lineTo(90, 480); g.fill(); g.strokeStyle = 'rgba(120,120,118,.7)'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(106, 393); g.bezierCurveTo(130, 453, 250, 453, 274, 393); g.stroke();
    const j = g.createLinearGradient(0, 350, 0, 480); j.addColorStop(0, '#404144'); j.addColorStop(1, '#252629'); g.fillStyle = j; for (const v of [-1, 1]) {const X = x => 190 + v * x; g.beginPath(); g.moveTo(X(190), 480); g.bezierCurveTo(X(184), 420, X(146), 392, X(104), 374); g.lineTo(X(70), 360); g.bezierCurveTo(X(70), 414, X(54), 452, X(30), 480); g.fill();}});
  weich(1, () => {for (const v of [-1, 1]) {const X = x => 190 + v * x; g.fillStyle = v < 0 ? '#56575b' : '#4a4b4f'; g.beginPath(); g.moveTo(X(72), 366); g.lineTo(X(98), 380); g.lineTo(X(106), 426); g.lineTo(X(86), 430); g.lineTo(X(46), 480); g.lineTo(X(28), 480); g.bezierCurveTo(X(52), 452, X(70), 414, X(72), 366); g.fill();}});   // Revers
  // Gesicht: nur Form und Licht, keine Augen, kein Mund
  const kopf = () => {g.beginPath(); g.moveTo(188, 92); g.bezierCurveTo(128, 92, 112, 150, 116, 206); g.bezierCurveTo(118, 262, 150, 322, 189, 324); g.bezierCurveTo(228, 322, 260, 262, 262, 206); g.bezierCurveTo(266, 150, 248, 92, 188, 92);};
  weich(1.1, () => {const f = g.createRadialGradient(168, 190, 16, 190, 210, 128); f.addColorStop(0, '#e3e0dc'); f.addColorStop(.55, '#c6c2be'); f.addColorStop(1, '#85817d'); g.fillStyle = f; kopf(); g.fill();});
  g.save(); kopf(); g.clip();
  weich(13, () => {oval(150, 196, 24, 11, 'rgba(70,66,63,.5)'); oval(226, 196, 24, 11, 'rgba(70,66,63,.55)'); oval(188, 272, 30, 7, 'rgba(80,75,72,.42)'); oval(250, 240, 26, 70, 'rgba(60,57,54,.5)'); oval(188, 100, 84, 16, 'rgba(70,66,63,.5)'); oval(190, 320, 44, 14, 'rgba(70,66,63,.45)');});
  weich(9, () => {oval(182, 226, 7, 30, 'rgba(255,255,255,.32)'); oval(150, 236, 18, 12, 'rgba(255,255,255,.3)'); oval(206, 250, 9, 5, 'rgba(70,66,63,.4)');});
  g.restore();
  // Haar vorn: Seitenscheitel, schulterlang und leicht gewellt. Jede Strähne läuft vom Scheitel zwischen einer inneren (am Gesicht) und einer äußeren Linie (Umriss) hinab; Bündel mit eigenem Grauton geben ihm Tiefe
  const HAAR = [[[[171, 90], [150, 97], [127, 122], [115, 166], [112, 216], [119, 268], [124, 318], [110, 366]], [[177, 41], [136, 45], [95, 86], [79, 150], [75, 218], [66, 284], [58, 338], [72, 384]]], [[[171, 90], [202, 91], [238, 110], [259, 152], [265, 210], [259, 266], [254, 318], [268, 366]], [[177, 41], [222, 43], [274, 80], [298, 146], [304, 218], [313, 284], [321, 338], [306, 384]]]];
  const punkt = (P, u) => {const n = P.length - 1, q = Math.min(n - 1e-6, Math.max(0, u * n)), i = Math.floor(q), t = q - i, [a, b, c, e] = [P[Math.max(0, i - 1)], P[i], P[i + 1], P[Math.min(n, i + 2)]]; return [0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t * t * t));};
  const lage = (sd, t, u, ph = 0) => {const [a, b] = HAAR[sd], [x0, y0] = punkt(a, u), [x1, y1] = punkt(b, u), w = Math.max(0, u - .50) * 15 * Math.sin(u * 15 + ph + t * 1.6); return [x0 + (x1 - x0) * t + w, y0 + (y1 - y0) * t];};
  for (const sd of [0, 1]) weich(1.2, () => {g.fillStyle = sd ? '#5c5854' : '#66625d'; g.beginPath(); for (let i = 0; i <= 40; i++) g[i ? 'lineTo' : 'moveTo'](...lage(sd, 1, i / 40 * .96)); for (let i = 40; i >= 0; i--) g.lineTo(...lage(sd, 0, i / 40 * .96)); g.fill();});
  const BUND = [0, 1].map(() => {let x = 0; const o = Array.from({length: 17}, () => {const b = .35 + 1.3 * R() ** 1.6, q = {a: x, b, v: R(), ph: (R() - .5) * 1.7, l: .89 + .13 * R()}; x += b; return q;}); return o.map(q => ({...q, a: q.a / x, b: q.b / x}));});
  for (let i = 0; i < 3400; i++) {const sd = R() < .48 ? 0 : 1, t = Math.min(1, Math.max(0, R() * 1.06 - .03)), B = BUND[sd].findLast(q => q.a <= t), mitte = Math.abs((t - B.a) / B.b - .5) * 2, d = (R() - .5) * .11, ende = B.l - .05 * R() * R() - .05 * mitte * R(), ab = R() < .72 ? 0 : .5 * R();
    const l = 74 + 34 * B.v - 20 * mitte ** 3 + 34 * (R() - .5) + (sd ? -6 : 8) - 16 * Math.max(0, 1 - t * 5), gl = (64 + 40 * R()) * (.35 + .65 * B.v) * (1 - .3 * mitte), v = g.createLinearGradient(0, 48, 0, 380), st = [[0, .05], [.13, .55], [.22, 1], [.34, .35], [.50, 0], [.66, .18], [.76, .50], [.88, .10], [1, 0]]; for (const [p, k] of st) v.addColorStop(p, ton(l + gl * k, .62));
    g.strokeStyle = v; g.lineWidth = .5 + .95 * R(); g.beginPath(); for (let j = 0; j <= 26; j++) g[j ? 'lineTo' : 'moveTo'](...lage(sd, t + d * j / 26, ab + (ende - ab) * j / 26, B.ph * .6)); g.stroke();}
  for (let i = 0; i < 46; i++) {const sd = R() < .5 ? 0 : 1, B = (R() - .5) * .8, t = R() < .6 ? 1.02 + .05 * R() : -.03 - .05 * R(); g.strokeStyle = ton(96 + 40 * R(), .45); g.lineWidth = .4; g.beginPath(); for (let j = 0; j <= 20; j++) g[j ? 'lineTo' : 'moveTo'](...lage(sd, t, .28 + .70 * j / 20, B)); g.stroke();}   // einzelne lose Haare
  weich(.7, () => {g.strokeStyle = 'rgba(184,179,174,.62)'; g.lineWidth = 1.3; g.beginPath(); g.moveTo(177, 43); g.quadraticCurveTo(173, 66, 171, 89); g.stroke();});   // Scheitel
  weich(5, () => {g.strokeStyle = 'rgba(40,37,35,.30)'; g.lineWidth = 9; for (const sd of [0, 1]) {g.beginPath(); for (let j = 0; j <= 20; j++) g[j ? 'lineTo' : 'moveTo'](...lage(sd, .02, .16 + .66 * j / 20)); g.stroke();}});   // Schatten der Haare am Gesicht
  // wie graviert: Grauwerte, Kontrast, feine Zeilen
  const d = g.getImageData(0, 0, W, H), a = d.data; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {const i = (y * W + x) * 4; let v = (.3 * a[i] + .59 * a[i + 1] + .11 * a[i + 2]) / 255; v = Math.min(1, Math.max(0, (v - .5) * 1.12 + .5)); v += (R() - .5) * .05 + .022 * Math.sin(y / s * 5.2);
    a[i] = a[i + 1] = a[i + 2] = Math.max(0, Math.min(255, v * 255)); a[i + 3] = 255;} g.putImageData(d, 0, 0); return c;
}
// Zweite Person: kurze Haare, kräftigerer Kiefer, Pullover über hellem Shirt. Gleicher Strich, gleiches Licht, gleiche Gravur; ebenfalls ohne Gesicht und frei erfunden.
function portrait2(W, H) {
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d'), R = rng(29), s = W / 376; g.scale(s, s); g.lineCap = 'round';
  const weich = (b, f) => {g.save(); g.filter = `blur(${b * s}px)`; f(); g.restore();}, oval = (x, y, a, b, f, r = 0) => {g.fillStyle = f; g.beginPath(); g.ellipse(x, y, a, b, r, 0, 7); g.fill();}, ton = (l, a = .8) => {const v = Math.round(l); return `rgba(${v},${v - 1},${v - 3},${a})`;};
  const strich = (x0, y0, x1, y1, x2, y2, w, f) => {g.strokeStyle = f; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(x1, y1, x2, y2); g.stroke();};
  const hell = g.createRadialGradient(188, 200, 40, 188, 220, 330); hell.addColorStop(0, '#e9e9e6'); hell.addColorStop(1, '#c9c9c5'); g.fillStyle = hell; g.fillRect(0, 0, 376, 480);
  // Hals
  const hals = () => {g.beginPath(); g.moveTo(138, 270); g.bezierCurveTo(140, 320, 138, 346, 120, 372); g.quadraticCurveTo(188, 430, 258, 372); g.bezierCurveTo(240, 346, 238, 320, 240, 270); g.closePath();};
  weich(1, () => {const n = g.createLinearGradient(132, 0, 250, 0); n.addColorStop(0, '#85827f'); n.addColorStop(.42, '#bcb9b5'); n.addColorStop(1, '#686562'); g.fillStyle = n; hals(); g.fill();});
  g.save(); hals(); g.clip(); weich(8, () => {oval(194, 318, 60, 27, 'rgba(46,44,42,.74)'); oval(238, 340, 14, 48, 'rgba(46,44,42,.42)');}); g.restore();
  // Shirt und Pullover mit Bündchen und ruhigen Falten
  weich(.8, () => {g.fillStyle = '#d6d6d3'; g.beginPath(); g.moveTo(118, 366); g.quadraticCurveTo(188, 438, 260, 366); g.lineTo(268, 392); g.quadraticCurveTo(188, 462, 110, 392); g.fill();
    const j = g.createLinearGradient(40, 350, 330, 480); j.addColorStop(0, '#77787b'); j.addColorStop(.45, '#606164'); j.addColorStop(1, '#3c3d40'); g.fillStyle = j; g.beginPath(); g.moveTo(0, 480); g.bezierCurveTo(2, 430, 30, 404, 76, 390); g.quadraticCurveTo(100, 382, 112, 373); g.quadraticCurveTo(188, 452, 266, 373); g.quadraticCurveTo(280, 384, 304, 391); g.bezierCurveTo(350, 406, 374, 430, 376, 480); g.fill();});
  weich(.7, () => {g.strokeStyle = '#47484b'; g.lineWidth = 15; g.lineCap = 'butt'; g.beginPath(); g.moveTo(106, 376); g.quadraticCurveTo(188, 463, 272, 376); g.stroke(); g.lineWidth = 1; for (const q of [0, 1]) {g.strokeStyle = q ? 'rgba(150,150,154,.55)' : 'rgba(20,20,22,.5)'; g.beginPath(); for (let i = q; i < 74; i += 2) {const t = i / 73, x = (1 - t) ** 2 * 106 + 2 * t * (1 - t) * 188 + t * t * 272, y = (1 - t) ** 2 * 376 + 2 * t * (1 - t) * 463 + t * t * 376, a = Math.atan2((1 - t) * 87 - t * 87, (1 - t) * 82 + t * 84) + Math.PI / 2; g.moveTo(x - 7 * Math.cos(a), y - 7 * Math.sin(a)); g.lineTo(x + 7 * Math.cos(a), y + 7 * Math.sin(a));} g.stroke();} g.lineCap = 'round';});
  weich(5, () => {for (const [a, b, x, y, d, e, f] of [[70, 404, 84, 440, 78, 482, 'rgba(25,25,27,.55)'], [92, 400, 104, 440, 100, 482, 'rgba(170,170,174,.28)'], [300, 404, 288, 440, 296, 482, 'rgba(18,18,20,.6)'], [150, 446, 156, 462, 152, 482, 'rgba(25,25,27,.35)'], [226, 448, 222, 464, 228, 482, 'rgba(18,18,20,.4)']]) strich(a, b, x, y, d, e, 7, f);});
  // Ohren
  weich(1, () => {for (const [x, l] of [[111, '#b3afab'], [265, '#85817d']]) {oval(x, 214, 11, 27, l, x < 188 ? -.10 : .10);} }); weich(2.2, () => {oval(113, 216, 5, 17, 'rgba(60,57,54,.55)'); oval(263, 216, 5, 17, 'rgba(48,46,44,.65)');});
  // Kopf: nur Form und Licht, keine Augen, kein Mund
  const kopf = () => {g.beginPath(); g.moveTo(188, 84); g.bezierCurveTo(126, 84, 111, 142, 113, 202); g.bezierCurveTo(114, 250, 124, 284, 148, 308); g.bezierCurveTo(162, 322, 176, 327, 189, 327); g.bezierCurveTo(202, 327, 216, 322, 230, 308); g.bezierCurveTo(253, 284, 262, 250, 263, 202); g.bezierCurveTo(265, 142, 250, 84, 188, 84);};
  weich(1.1, () => {const f = g.createRadialGradient(164, 186, 16, 190, 212, 136); f.addColorStop(0, '#dedbd7'); f.addColorStop(.55, '#c1bdb9'); f.addColorStop(1, '#7e7a76'); g.fillStyle = f; kopf(); g.fill();});
  g.save(); kopf(); g.clip();
  weich(13, () => {oval(148, 190, 27, 11, 'rgba(66,62,59,.52)'); oval(228, 190, 27, 11, 'rgba(66,62,59,.58)'); oval(188, 272, 34, 8, 'rgba(76,71,68,.45)'); oval(254, 240, 26, 76, 'rgba(56,53,50,.55)'); oval(188, 112, 90, 20, 'rgba(50,48,46,.55)'); oval(190, 324, 50, 13, 'rgba(66,62,59,.5)'); oval(132, 282, 16, 34, 'rgba(70,66,63,.35)', -.4);});
  weich(9, () => {oval(182, 222, 8, 34, 'rgba(255,255,255,.30)'); oval(148, 236, 18, 13, 'rgba(255,255,255,.26)'); oval(186, 142, 40, 12, 'rgba(255,255,255,.18)'); oval(208, 250, 10, 5, 'rgba(66,62,59,.42)'); oval(189, 306, 16, 7, 'rgba(255,255,255,.14)');});
  weich(6, () => {g.strokeStyle = 'rgba(58,55,52,.20)'; g.lineWidth = 24; g.beginPath(); g.ellipse(188, 222, 66, 92, 0, .32, Math.PI - .32); g.stroke();});   // Hauch von Bartschatten, gibt dem Kiefer Form
  g.restore();
  // Haar: kurzer, seitlich gelegter Schnitt; an den Seiten ganz kurz
  weich(1.3, () => {g.fillStyle = '#34312f'; g.beginPath(); g.moveTo(110, 200); g.bezierCurveTo(100, 150, 102, 92, 146, 66); g.bezierCurveTo(178, 48, 224, 50, 248, 74); g.bezierCurveTo(276, 100, 277, 152, 267, 200); g.bezierCurveTo(262, 188, 259, 172, 256, 156); g.bezierCurveTo(252, 138, 244, 127, 232, 122); g.bezierCurveTo(206, 132, 172, 134, 146, 120); g.bezierCurveTo(130, 130, 122, 150, 119, 170); g.bezierCurveTo(117, 184, 114, 194, 110, 200); g.fill();});
  for (let i = 0; i < 900; i++) {const li = R() < .5, sx = li ? -1 : 1, t = R(), y = 104 + 92 * t, x = 188 + sx * (72 + 7.5 * Math.sin(Math.PI * Math.min(1, t * .9 + .1)) + (1 - t) * 3 - R() * 15 * (1 - .55 * t)); strich(x, y, x + sx * .8, y + 4, x + sx * .6 + (R() - .5) * 1.5, y + 7 + 4 * R(), .45 + .6 * R(), ton(34 + 44 * R() * R() + (li ? 16 : 0), .5 * Math.min(1, (1.02 - t) * 2.6)));}   // Seiten, nach unten ausgeblendet
  // Oberkopf: jede Strähne folgt der Kopfform vom Scheitel links nach rechts, zwischen Haaransatz (u = 0) und Umriss (u = 1)
  const kopfhaut = (t, u) => {const a = Math.PI * (1 + t), c = Math.cos(a), q = Math.sin(a); return [188 + (66 + 16 * u) * Math.sign(c) * Math.abs(c) ** .82, 166 - 14 * u - (42 + 52 * u) * Math.abs(q) ** .86];};
  for (let i = 0; i < 3000; i++) {const u = R() ** .85 * 1.015, t = .02 + .93 * R(), l = Math.min(.97 - t, .07 + .15 * R()), d = (R() - .35) * .10, [x0, y0] = kopfhaut(t, u), [x1, y1] = kopfhaut(t + l * .5, Math.min(1.02, u + d * .5 + .025)), [x2, y2] = kopfhaut(t + l, Math.min(1.02, u + d)), gl = Math.exp(-((u - .60) ** 2) / .03) * (Math.exp(-((t - .30) ** 2) / .02) + .55 * Math.exp(-((t - .70) ** 2) / .012));
    strich(x0, y0, x1, y1, x2, y2, .5 + .9 * R(), ton(30 + 24 * R() + 92 * gl * R(), .55));}
  for (let i = 0; i < 340; i++) {const t = .10 + .80 * R(), [x, y] = kopfhaut(t, -.06 + .14 * R()), v = (t - .35) * 9; strich(x, y, x + v * .4 + 1, y - 5, x + v + 3, y - 10 - 5 * R(), .4 + .5 * R(), ton(40 + 24 * R(), .5));}   // weicher Haaransatz
  // wie graviert
  const d = g.getImageData(0, 0, W, H), a = d.data; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {const i = (y * W + x) * 4; let v = (.3 * a[i] + .59 * a[i + 1] + .11 * a[i + 2]) / 255; v = Math.min(1, Math.max(0, (v - .5) * 1.12 + .5)); v += (R() - .5) * .05 + .022 * Math.sin(y / s * 5.2);
    a[i] = a[i + 1] = a[i + 2] = Math.max(0, Math.min(255, v * 255)); a[i + 3] = 255;} g.putImageData(d, 0, 0); return c;
}
