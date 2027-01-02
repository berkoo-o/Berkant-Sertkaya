// Das ändert sich 2027, Fassung 2: eine einzige Einstellung. Münzturm und Greifer → Tablette → Krankenbett → Zug → Jahresring → Brief → Minus und Plus → Greifer gibt zurück → Zifferblatt → Zählerscheibe → Tankglas → sechs Münzen → Münzturm
import {g, W, H, WARM, SLATE, TIEF, KANTE, RED, GREEN, GOLD, BG, BRAUN, rgb, mixc, cl, mix, ss, K, G, nach, aus, zuf, ease, bild, rr, txt, um, mit, clip, glut, platte, schatten, zeichen, muenze, rollzahl, zaehlwerk, zug, rolle, ausgabe} from './werk.js';
import {setOv} from './ov.js'; import {L} from '../../src/zeit.js';
const PI = Math.PI, grad = d => d * PI / 180, flug = (t, a, b, hoch) => {const u = cl((t - a) / (b - a)); return -hoch * 4 * u * (1 - u);};

// ================= Greifer „2027“ =================
function greifer(gx, y, offen, gruen = 0, a = 1, mitArm = 1) { // gx = Mitte der Münze, die er hält
  if (gx < -330) return; const f = mixc(RED, GREEN, gruen), hell = mixc(f, [255, 255, 255], .28), dk = mixc(f, BG, .45), x0 = gx - 530, h = mix(25, 62, offen); g.save(); g.globalAlpha *= a; g.translate(0, y);
  if (mitArm > 0) {let q = g.createLinearGradient(0, -30, 0, 30); q.addColorStop(0, rgb([150, 164, 188])); q.addColorStop(.4, rgb([92, 106, 132])); q.addColorStop(1, rgb([40, 50, 70])); g.fillStyle = q; g.fillRect(-60 - 1200 * (1 - mitArm), -27, x0 + 90, 54);}
  for (const s of [-1, 1]) {const q = g.createLinearGradient(0, s * h - 24, 0, s * h + 24); q.addColorStop(0, rgb([206, 216, 232])); q.addColorStop(.5, rgb([138, 152, 178])); q.addColorStop(1, rgb([70, 82, 106])); g.fillStyle = q; g.beginPath(); const X = gx - 250, yA = s * 44, yB = s * h; g.moveTo(X, yA - 17); g.lineTo(X + 62, yA - 17); g.lineTo(X + 96, yB - 15); g.lineTo(X + 178, yB - 15); g.quadraticCurveTo(X + 194, yB, X + 178, yB + 15); g.lineTo(X + 88, yB + 15); g.lineTo(X + 54, yA + 17); g.lineTo(X, yA + 17); g.closePath(); g.fill(); g.fillStyle = rgb(f); rr(X + 122, yB - 15, 58, 30, 12); g.fill();}
  const q = g.createLinearGradient(0, -84, 0, 84); q.addColorStop(0, rgb(hell)); q.addColorStop(.16, rgb(f)); q.addColorStop(.75, rgb(mixc(f, dk, .35))); q.addColorStop(1, rgb(dk)); platte(x0, -84, 300, 168, 36, q, 1, .5); txt('2027', x0 + 150, 37, 106, 800, [255, 255, 255], 1, 'center', -.03); g.restore();
}

// ================= 1 · Münzturm (t um die Nahtstelle: −0,62 … 4,1) =================
const TX = 700, MR = 160, MD = 84, HB = 83, BODEN = 1236, R3 = [.545, 1.636, 2.727], SL = [[172, 768], [312, 768], [452, 768]];
const turmY = i => BODEN - HB * (i + 1);
const gx1 = t => K(t, [[-.52, -420], [0, 330, 'power1.in'], [.257, TX, 'power1.out'], [.42, TX], [.54, TX - 12, 'power1.inOut'], [.80, 372, 'ruck'], [1.02, 300, 'power1.inOut'], [1.12, 300], [1.46, TX, 'power2.inOut'], [1.53, TX], [1.63, TX - 12, 'power1.inOut'], [1.89, 372, 'ruck'], [2.10, 300, 'power1.inOut'], [2.20, 300], [2.53, TX, 'power2.inOut'], [2.60, TX], [2.722, TX - 18, 'power1.inOut'], [2.99, 372, 'ruck'], [3.3, 250, 'power1.inOut']]);
const offen1 = t => K(t, [[.34, 1], [.42, 0, 'power2.in'], [.80, 0], [.90, 1, 'power2.out'], [1.44, 1], [1.52, 0, 'power2.in'], [1.89, 0], [1.99, 1, 'power2.out'], [2.51, 1], [2.59, 0, 'power2.in'], [2.99, 0], [3.09, 1, 'power2.out']]);
const slotr = a => {for (const [x, y] of SL) mit(a, () => {g.strokeStyle = rgb(SLATE, .55); g.lineWidth = 4; g.setLineDash([13, 11.4]); g.beginPath(); g.arc(x, y, 56, 0, 7); g.stroke(); g.setLineDash([]);});};
function turm(t) {
  const cam = K(t, [[3.24, 0], [4.02, 900, 'ruhig']]); if (cam >= 899) return; g.save(); g.translate(0, cam);
  slotr(ss(-.5, -.15, t)); schatten(TX, BODEN + 22, 460, 110, .75);
  const gx = gx1(t), n = R3.filter(r => t >= r).length;
  for (let j = 0; j < 6; j++) {
    if (j < 3 && t >= R3[j] + .24) continue; let x = TX, y = turmY(j), dr = 0;
    for (let k = 0; k < Math.min(j, 3); k++) {const u = t - R3[k] - .055 - .012 * (j - k); if (u > 0) {y += HB * cl((u / .165) ** 2); const v = u - .165; if (v > 0) {y -= 11 * (j - k) ** .5 * Math.abs(nach(v, 3.4, 11)); x += (k === 2 ? 9 : 6) * Math.sin((j - k) * .5) * nach(v, 2.6, k === 2 ? 3.6 : 5.5) * 1.5;}}}
    for (let k = 0; k < 3; k++) {const s = K(t, [[R3[k] - .13, 0], [R3[k], 1, 'power1.in'], [R3[k] + .05, 0, 'power1.out']]); if (j >= k && s) x -= s * ((j === k ? 12 : 5 + (j - k) * (k === 2 ? 4.4 : 2.6)));}
    if (j < 3 && t >= R3[j]) {x = gx; y = turmY(0);} else if (j < 3 && j === n && t > R3[j] - .12) x = gx;
    muenze(x, y, MR, {kipp: 1, dick: MD});
  }
  greifer(gx, BODEN - 16, offen1(t));
  for (let k = 0; k < 3; k++) {const a = R3[k] + .24, b = a + .36; if (t < a || (k === 0 && t >= 3.2)) continue; const u = cl((t - a) / (b - a)), e = ease('power1.inOut')(u), l = t - b, q = l > 0 ? nach(l, 3.2, 8) : 0; muenze(mix(372, SL[k][0], e), mix(turmY(0), SL[k][1], ease('power2.out')(u)) + 8 * q, mix(MR, 58, ease('power2.out')(u)) * (1 + .1 * q), {kipp: 1 - ease('power2.out')(cl(u * 1.25)), dick: MD, f2: 'rot', mk: ss(.1, .6, u), inhalt2: String(k + 1)});}
  g.restore();
}

// ================= 2 · Apotheke: anderthalb Tabletten, danach Krankenbett =================
const TR = 180;
function halb(x, y, r, seite, f = RED) {g.save(); g.translate(x, y); g.beginPath(); g.arc(0, 0, r, seite < 0 ? PI / 2 : -PI / 2, seite < 0 ? PI * 1.5 : PI / 2); g.closePath(); const q = g.createLinearGradient(-r, -r, r, r); q.addColorStop(0, rgb(mixc(f, [255, 255, 255], .34))); q.addColorStop(.45, rgb(f)); q.addColorStop(1, rgb(mixc(f, BG, .4))); g.fillStyle = q; g.fill(); g.strokeStyle = rgb([255, 255, 255], .22); g.lineWidth = 4; g.beginPath(); g.arc(0, 0, r - 15, seite < 0 ? PI * .56 : -PI * .44, seite < 0 ? PI * 1.44 : PI * .44); g.stroke(); g.restore();}
function glanz(x, y, r, p) {if (p <= 0 || p >= 1) return; g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); g.translate(x + mix(-1.7, 1.7, p) * r, y); g.rotate(.5); const q = g.createLinearGradient(-r * .3, 0, r * .3, 0); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(.5, 'rgba(255,255,255,.5)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(-r * .3, -r * 2, r * .6, r * 4); g.restore();}
function apotheke(t) {
  const sprung = G(t, 3.2, 3.92, 'power2.inOut'), lande = t - 3.92, mitte = K(t, [[8.95, 0], [9.75, 85, 'ruhig']]);
  const x = K(t, [[5.44, 540], [6.3, 310, 'ruhig']]) + mitte, cx = mix(SL[0][0], x, sprung), cy = mix(SL[0][1], 940, sprung) + flug(t, 3.2, 3.92, 120) - 10 * nach(lande, 2.6, 7), heb = G(t, 10.16, 10.42, 'power2.out') * (1 - G(t, 10.62, 10.9));
  const rot = G(t, 5.62, 6.38, 'ruhig'), stoss = nach(t - 8.74, 3, 7);
  if (rot > 0) { // zweite, rote Tablette: kommt hinter der ersten hervor, bricht, die linke Hälfte bleibt
    const X = mix(x, 700 + mitte, rot), bruch = t - 8.18, wack = PI * (1 - rot) * -1 + PI * G(t, 6.3, 7.92, 'power1.inOut'), sp = cl(bruch / .12) * 26; {const br = ss(8.2, 8.6, t); schatten(X - 88 * br + 52 * heb, 1142, mix(330, 190, br), 60, .5 * rot * (1 - ss(10.95, 11.3, t)));}
    if (bruch < 0) {const bieg = ss(7.6, 8.18, t) * .05; um(X, 940, 1, () => {g.save(); g.rotate(-bieg); halb(0, 0, TR, -1); g.restore(); g.save(); g.rotate(bieg); halb(0, 0, TR, 1); g.restore(); g.strokeStyle = rgb([110, 6, 16], .8); g.lineWidth = 5 + 5 * ss(7.6, 8.18, t); g.beginPath(); g.moveTo(0, -TR + 14); g.lineTo(0, TR - 14); g.stroke();}, Math.abs(wack % PI) < .002 ? 0 : wack);}
    else {
      if (bruch < 1.1) {const u = bruch; um(X + 20 + 130 * u + TR * Math.sin(1.7 * u), 940 - 190 * u + 1150 * u * u + TR * (1 - Math.cos(1.7 * u)), 1, () => halb(0, 0, TR, 1), 1.7 * u); for (let i = 0; i < 7; i++) {const v = 120 + 260 * zuf(i, 4); g.fillStyle = rgb(mixc(RED, WARM, .3 * zuf(i, 9))); g.beginPath(); g.arc(X + 8 + (zuf(i) - .35) * v * u * 1.6, 800 + 42 * i - v * u + 1300 * u * u, 5 + 7 * zuf(i, 3), 0, 7); g.fill();}}
      const dock = K(t, [[8.18, 0], [8.34, 20, 'power2.out'], [8.5, 20], [8.72, 0, 'power2.in']]) + 52 * heb, weg = G(t, 11.0, 11.5, 'power2.inOut'); if (weg < 1) mit(1 - .35 * heb, () => um(X + dock - 200 * weg, mix(940, 896, weg), 1 - .25 * weg, () => {halb(0, 0, TR, -1); txt('+2,50', -86, 19, 51, 800, [255, 255, 255], ss(8.62, 8.8, t) * (1 - ss(11, 11.15, t)), 'center', -.02);}, -.05 * nach(t - 8.72, 3, 8), (1 - .7 * weg)));
    }
  }
  const bett = G(t, 10.98, 11.66, 'ruhig');
  if (bett <= 0) { // ganze Tablette
    const r = mix(58, TR, sprung) * (1 + .035 * heb), dreh = G(t, 4.92, 5.5, 'power2.inOut'), c = Math.cos(dreh * PI), br = Math.max(Math.abs(c), .02); schatten(cx, 1142, 330 * r / TR, 60, .5 * sprung); const mk = ss(.25, .75, sprung);
    um(cx - 9 * stoss, cy, br, () => muenze(0, 0, r, {f: sprung < 1 ? 'rot' : 'creme', f2: 'creme', mk: sprung < 1 ? mk : 0, inhalt: sprung < 1 ? '1' : c > 0 ? 'apo' : '5 €', inhalt2: 'apo', glatt: true}), 0, 1); glanz(cx, cy, r * .98, (t - 6.55) / .9); glanz(cx, cy, r * .98, (t - 9.7) / .8);
  } else krankenbett(t, bett, x - TR);
}
function krankenbett(t, k, x0) { // Decke: 36 px je Euro, 360 px = 10 €, 180 px rot = 5 €
  const z = G(t, 13.98, 14.86, 'ruhig'), X = mix(x0, 240, k), Y = mix(760, 830, k), hh = mix(360, 132, k), atmen = 3 * Math.sin((t - 11.7) * 3.4) * k * (1 - z), lang = [0, 1, 2, 3, 4].reduce((s, i) => s + 36 * G(t, 12.12 + i * .1, 12.21 + i * .1, 'power3.out'), 0), statt = G(t, 13.24, 13.5, 'power2.out') * (1 - G(t, 13.78, 13.95));
  const gest = G(t, 11.35, 11.9, 'ruhig'), fuss = X + 360 + lang, ab = G(t, 14.0, 14.62, 'power2.in') * 1000, dz = (1 - z);
  schatten(mix(X + 250, 360, z), 1078, mix(640, 620, z), 70, .55 * gest);
  if (gest > 0) mit(1, () => { // Gestell, Kopfteil, Kissen, Kopf
    const gx = X - 78, gb = (fuss + 26 - gx) * gest; mit(1 - ss(.15, .6, z), () => platte(gx, 966, gb, 24, 10, mixc(SLATE, TIEF, .2), 1, .3)); mit(dz, () => {platte(gx - 6, 966 - 196 * gest, 20, 220 * gest, 10, SLATE, 1, .3); platte(fuss + 12, 966 - 130 * gest, 18, 154 * gest, 9, SLATE, 1, .3); platte(gx + 22, 846 + 30 * (1 - gest), 120, 108, 30, [214, 222, 234], ss(.2, .8, gest), .5);});
    for (const px of [X - 40, mix(fuss - 14, X + 300, z)]) mit(ss(.3, .9, gest) * (1 - ss(.1, .5, z)), () => {g.fillStyle = rgb(mixc(SLATE, TIEF, .3)); g.fillRect(px - 5, 988, 10, 26); g.fillStyle = rgb([28, 36, 52]); g.beginPath(); g.arc(px, 1032, 26, 0, 7); g.fill(); g.strokeStyle = rgb(SLATE); g.lineWidth = 6; g.stroke();});});
  const kopf = ss(.35, 1, gest); if (kopf > 0) {g.fillStyle = rgb(mixc([226, 190, 164], [168, 186, 214], z)); g.beginPath(); g.arc(mix(X - 6, 355, z), mix(852, 868, z) + atmen * .5, mix(46, 17, z) * kopf, 0, 7); g.fill();}
  // Decke → Waggon
  if (ab < 1000 && lang > 1) {platte(X + 360 + ab, Y - atmen + 2, lang, hh + atmen - 2, 0, RED, 1 - .3 * statt, .25); for (let i = 1; i < 5; i++) if (i * 36 < lang) {g.fillStyle = 'rgba(90,0,12,.35)'; g.fillRect(X + 360 + ab + lang - i * 36 - 1.5, Y, 3, hh);} txt('+5 €', X + 360 + ab + lang / 2, Y + 88, 66, 800, [255, 255, 255], ss(140, 175, lang) * (1 - .3 * statt), 'center', -.02);}
  if (z <= 0) {const q = g.createLinearGradient(0, Y, 0, Y + hh); q.addColorStop(0, rgb([255, 254, 250])); q.addColorStop(1, rgb([222, 214, 198])); platte(X, Y - atmen, 360, hh + atmen, mix(TR, 16, k), q, 1, .4); for (let i = 1; i < 10; i++) {g.fillStyle = rgb([150, 138, 116], .32 * ss(.7, 1, k)); g.fillRect(X + i * 36 - 1.5, Y + 6, 3, hh - 12);} for (let i = 0; i < 10; i++) {const u = ss(13.28 + i * .045, 13.36 + i * .045, t) * (1 - ss(13.5 + i * .045, 13.75 + i * .045, t)); if (u > 0) {g.fillStyle = `rgba(240,190,88,${.55 * u})`; g.fillRect(X + i * 36 + 2, Y, 32, hh);}} txt('10 €', X + 180, Y + 90, 72, 800, [62, 58, 52], ss(.75, 1, k), 'center', -.02); txt('5 €', X + 180, Y + hh / 2 + 34, 96, 800, [150, 136, 110], 1 - ss(0, .3, k), 'center', -.03);}
  else if (z < 1) wagen(mix(X, 110, z), mix(Y, 780, z), mix(360, 490, z), mix(hh, 224, z), mixc([244, 238, 226], [44, 92, 160], ss(0, .7, z)), ss(.35, .9, z), fahrt(t), ss(.5, 1, z), '', ss(.1, .5, z), mix(16, 30, z));
  if (z > 0 && z < .3) mit(1 - ss(0, .25, z), () => {for (let i = 1; i < 10; i++) {g.fillStyle = rgb([150, 138, 116], .32); g.fillRect(X + i * 36 - 1.5, Y + 6, 3, hh - 12);} txt('10 €', X + 180, Y + 90, 72, 800, [62, 58, 52], 1, 'center', -.02);});
}

// ================= 3 · Zug und Jahresring =================
const fahrt = t => K(t, [[14.05, 0], [14.95, 198, 'power1.in'], [18.9, 198 + 3.95 * 440, 'none'], [19.5, 198 + 3.95 * 440 + 132, 'power1.out']]);
function wagen(x, y, w, h, f, fenster, s, led, rotText = '', rad = 1, ecke = 30) {
  const q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, rgb(mixc(f, [255, 255, 255], .26))); q.addColorStop(.2, rgb(f)); q.addColorStop(1, rgb(mixc(f, BG, .42))); if (rad > 0) mit(rad, () => {for (const px of [x + w * .2, x + w * .8]) {g.fillStyle = rgb([20, 27, 40]); rr(px - 52, y + h - 8, 104, 36, 10); g.fill(); for (const d of [-27, 27]) {g.fillStyle = rgb([60, 72, 96]); g.beginPath(); g.arc(px + d, y + h + 34, 23, 0, 7); g.fill(); g.strokeStyle = rgb([150, 164, 190]); g.lineWidth = 4; g.stroke(); g.lineWidth = 3; g.beginPath(); for (let i = 0; i < 2; i++) {const a = s / 23 + i * PI / 2; g.moveTo(px + d - 17 * Math.cos(a), y + h + 34 - 17 * Math.sin(a)); g.lineTo(px + d + 17 * Math.cos(a), y + h + 34 + 17 * Math.sin(a));} g.stroke();}}});
  platte(x, y, w, h, ecke, q, 1, .45); if (fenster > 0 && w > 300) mit(fenster, () => {const n = 5, b = (w - 60 - 14 * (n - 1)) / n; for (let i = 0; i < n; i++) {const X = x + 30 + i * (b + 14), Y = y + 46; g.fillStyle = rgb([255, 226, 160], .95); rr(X, Y, b, 70, 10); g.fill(); const p = ((s * .55 + i * 130) % 620) / 620; clip(X, Y, b, 70, () => {g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); const sx = X + b * (1.5 - 2.4 * p); g.moveTo(sx, Y); g.lineTo(sx + 26, Y); g.lineTo(sx - 4, Y + 70); g.lineTo(sx - 30, Y + 70); g.fill(); {g.fillStyle = rgb(i === 2 ? [168, 186, 214] : [58, 66, 88]); g.beginPath(); g.arc(X + b / 2, Y + 42, 17, 0, 7); g.fill(); rr(X + b / 2 - 25, Y + 60, 50, 30, 14); g.fill();}});}});
  if (led) {g.fillStyle = `rgba(8,10,14,${+led})`; rr(x + 30, y + 130, w - 60, 72, 12); g.fill(); clip(x + 36, y + 130, w - 72, 72, () => {const p = G(t3, 15.95, 16.85, 'power2.out'); txt('Deutschlandticket', x + 30 + mix(w, 22, p), y + 180, 47, 700, [255, 196, 84], 1, 'left', 0);});}
  if (rotText) txt(rotText, x + w / 2, y + 130, 66, 800, [255, 255, 255], 1, 'center', -.03);
}
let t3 = 0;
const MON = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D'], RX = 470, RY = 960, RR = 235;
function bahn(t) {
  t3 = t; const s = fahrt(t), rk = K(t, [[18.95, 0], [19.66, 1, 'power2.inOut']]), da = ss(14.05, 14.7, t), zurueck = G(t, 18.72, 19.28, 'power2.in') * 1100, ruck = t - 17.56, gz = G(t, 21.82, 22.62, 'ruhig');
  mit(da * (1 - ss(18.9, 19.4, t)), () => {g.fillStyle = rgb([24, 34, 52]); for (let i = 0; i < 9; i++) {const x = ((i * 210 - s * .22) % 1890 + 1890) % 1890 - 300, h = 60 + 120 * zuf(i, 2); g.fillRect(x, 1040 - h, 150, h + 26); g.fillStyle = 'rgba(255,214,140,.20)'; for (let k = 0; k < 4; k++) if (zuf(i * 7 + k) > .45) g.fillRect(x + 22 + 30 * k, 1040 - h + 26, 14, 18); g.fillStyle = rgb([24, 34, 52]);} g.fillStyle = rgb([54, 68, 94]); for (let i = 0; i < 4; i++) {const x = ((i * 560 - s) % 2240 + 2240) % 2240 - 400; g.fillRect(x, 640, 10, 424); g.fillRect(x - 70, 668, 76, 7);} g.strokeStyle = rgb([54, 68, 94], .8); g.lineWidth = 3; g.beginPath(); g.moveTo(-10, 674); g.lineTo(1090, 674); g.stroke();});
  if (t < 21.9 && da > 0) { // Schiene, rollt sich zum Jahresring ein
    const x0 = mix(740, RX, ease('power2.inOut')(cl((t - 18.95) / .7))), y0 = mix(1064, RY - RR, rk), P = rolle(rk, x0, y0, RR, 1100); mit(da, () => {zug(P); g.strokeStyle = rgb(mixc([120, 136, 164], [52, 66, 92], rk)); g.lineWidth = mix(9, 30, rk); g.lineCap = 'butt'; g.stroke(); if (rk < .5) {g.fillStyle = rgb([40, 52, 74], 1 - rk * 2); for (let i = 0; i < 16; i++) {const x = ((i * 80 - s) % 1280 + 1280) % 1280 - 100; g.fillRect(x, y0 + 8, 40, 12);}}});
  }
  if (t > 14.86 && zurueck < 1100) {const fed = 2.5 * Math.sin(t * 6.1), st = -14 * (ruck > 0 ? nach(ruck, 2.4, 5) : 0); schatten(355 - zurueck, 1086, 620, 50, .5); wagen(110 - zurueck + st, 780 + fed, 490, 224, [44, 92, 160], 1, s, true); g.fillStyle = rgb([92, 106, 132]); g.fillRect(598 - zurueck + st, 956 + fed, 30 * (1 - ss(18.72, 18.82, t)), 14);}
  if (t > 16.9) { // roter Waggon: kuppelt an, fährt danach einmal durchs Jahr
    const an = mix(1400, 626, G(t, 16.95, 17.56, 'power2.out')) + 9 * (ruck > 0 ? nach(ruck, 2.4, 5) : 0), k = ease('power2.inOut')(cl((t - 18.95) / .7)), lauf = G(t, 19.66, 21.34, 'sine.inOut'), w = lauf * 2 * PI, sk = mix(1, .36, k), rad = RR + 15 + 48 * .74;
    if (t < 21.9) for (let i = 0; i < 12; i++) {const u = cl(lauf * 12 - i); if (u <= 0) continue; g.strokeStyle = rgb(mixc(RED, [255, 90, 96], .5 * (1 - ss(0, .9, lauf * 12 - i - .2)))); g.lineWidth = 30; g.beginPath(); g.arc(RX, RY, RR, -PI / 2 + grad(30 * i + 1.6), -PI / 2 + grad(30 * i + 1.6 + 26.8 * u)); g.stroke();}
    if (rk > .9 && t < 22.1) {const a = ss(.9, 1, rk) * (1 - ss(21.8, 22.0, t)); for (let i = 0; i < 12; i++) {const q = grad(30 * i + 15), on = cl(lauf * 12 - i - .3); txt(MON[i], RX + (RR - 48) * Math.sin(q), RY - (RR - 48) * Math.cos(q) + 12, 34, 700, mixc([110, 126, 152], WARM, on), a, 'center');} const z = Math.max(1, Math.ceil(lauf * 12 - .15)); txt(`${z} ×`, RX, RY - 4, 92, 800, WARM, a, 'center', -.02); txt('3,80 €', RX, RY + 70, 62, 800, [255, 120, 122], a, 'center', -.02);}
    const weg = ss(21.26, 21.42, t); if (weg < 1) {const cx = mix(an + 117, RX + (rad) * Math.sin(w), k), cy = mix(914, RY - rad * Math.cos(w), k); um(cx, cy, sk * (1 - weg), () => wagen(-117, -112, 234, 196, RED, 0, s + lauf * 2600, false, '+3,80'), w * k);}
  }
}

// ================= 4 · Brief und Briefkasten =================
const BW = 560, BH = 370, KY = 1150;
function marke(x, y, s, f, text, rot = 0, a = 1) {mit(a, () => um(x, y, s, () => {g.fillStyle = 'rgb(252,250,245)'; g.beginPath(); g.rect(-54, -64, 108, 128); g.fill(); g.fillStyle = rgb(f); g.fillRect(-45, -55, 90, 110); for (let i = 0; i < 9; i++) for (const yy of [-64, 64]) {g.fillStyle = 'rgb(232,225,210)'; g.beginPath(); g.arc(-48 + 12 * i, yy, 3.6, 0, 7); g.fill();} for (let i = 0; i < 10; i++) for (const xx of [-54, 54]) {g.beginPath(); g.arc(xx, -56 + 12.4 * i, 3.6, 0, 7); g.fill();} txt(text, 0, 14, text.length > 2 ? 46 : 54, 800, [255, 255, 255], 1, 'center', -.03); txt('Cent', 0, 42, 23, 700, [255, 255, 255], .85, 'center');}, rot));}
function post(t) {
  const auf = G(t, 21.84, 22.62, 'ruhig'), kasten = mix(460, 0, G(t, 22.35, 23.1, 'ruhig')) + G(t, 27.62, 28.3, 'power2.in') * 520, deckel = K(t, [[26.72, 0], [26.95, 1, 'power2.out'], [27.44, 1], [27.56, 0, 'power2.in']]), klapp = 4 * nach(t - 24.55, 9, 12) + 5 * nach(t - 27.56, 7, 10);
  const y = K(t, [[22.7, 790], [23.9, 790], [24.02, 774, 'power1.out'], [24.545, KY - 24 - BH / 2, 'power2.in'], [24.78, 812, 'power2.out'], [25.2, 826, 'sine.inOut'], [26.7, 826], [26.86, 806, 'power1.out'], [27.42, 1420, 'power2.in']]) + 5 * Math.sin((t - 22.7) * 2.7) * ss(22.7, 23, t) * (1 - ss(23.7, 23.95, t)) + 12 * nach(t - 25.62, 3.4, 8) + 4 * Math.sin((t - 25.2) * 2.4) * ss(25.9, 26.1, t) * (1 - ss(26.5, 26.7, t)), kip = -.045 * nach(t - 24.55, 1.8, 3.6);
  // Kasten hinten: offener Deckel
  if (kasten < 455) {g.save(); g.translate(0, kasten + klapp); if (deckel > 0) platte(130, KY - 24 - 110 * deckel, 680, 24 + 110 * deckel, 12, mixc([74, 92, 124], [36, 48, 70], deckel), 1, .4); g.fillStyle = 'rgb(5,8,13)'; g.fillRect(140, KY - 22, 660, 26); g.restore();}
  if (auf > 0 && t < 27.5) {
    g.save(); g.beginPath(); g.rect(0, 0, W, kasten < 40 ? KY - 2 : H); g.clip(); const w = mix(20, BW, auf), h = mix(20, BH, auf); g.translate(RX, mix(RY, y, auf)); g.rotate(kip); if (t < 26.7) schatten(0, h / 2 + 46, w * 1.05, 70, .5 * auf);
    const q = g.createLinearGradient(0, -h / 2, 0, h / 2); q.addColorStop(0, rgb([254, 251, 244])); q.addColorStop(1, rgb([226, 217, 199])); platte(-w / 2, -h / 2, w, h, mix(w / 2, 14, ss(.3, 1, auf)), q, 1, .5); const d = ss(.7, 1, auf);
    if (d > 0) {g.fillStyle = rgb([176, 166, 146], .75 * d); for (const [yy, ww] of [[46, 250], [84, 210], [122, 150]]) {rr(-232, yy, ww * ss(22.4 + yy / 600, 22.75 + yy / 600, t), 13, 6); g.fill();} const hebt = G(t, 26.38, 26.62, 'power2.out') * (1 - G(t, 26.72, 26.9)); marke(204, -98 - 10 * hebt, G(t, 22.42, 22.82, 'back.out(1.5)') * (1 + .08 * hebt), [86, 104, 136], '95', -.06 * hebt); const m = G(t, 25.36, 25.62, 'power3.in'); if (m > 0) marke(84 - 60 * (1 - m), -98 - 150 * (1 - m), mix(2.5, 1, m), RED, '+20', .22 * (1 - m), ss(0, .35, m));}
    g.restore();
    // Jahresring wird Poststempel
    const z = G(t, 21.86, 22.62, 'ruhig'), lx = -190, ly = -96, sx = mix(RX, RX + lx * Math.cos(kip) - ly * Math.sin(kip), z), sy = mix(RY, y + lx * Math.sin(kip) + ly * Math.cos(kip), z), r = mix(RR, 56, z); if (t >= 21.9) {g.save(); g.beginPath(); g.rect(0, 0, W, kasten < 40 ? KY - 2 : H); g.clip(); g.strokeStyle = rgb(mixc(RED, [196, 44, 56], z)); g.lineWidth = mix(30, 7, z); g.beginPath(); g.arc(sx, sy, r, 0, 7); g.stroke(); mit(ss(.7, 1, z), () => {g.lineWidth = 3; g.beginPath(); g.arc(sx, sy, 43, 0, 7); g.stroke(); um(sx, sy, 1, () => txt('2027', 0, 10, 29, 800, [196, 44, 56], 1, 'center'), -.14);}); g.restore();}
  }
  if (kasten < 515) { // Kasten vorn
    g.save(); g.translate(0, kasten + klapp); const q = g.createLinearGradient(0, KY, 0, KY + 260); q.addColorStop(0, rgb([78, 98, 134])); q.addColorStop(.1, rgb([56, 72, 102])); q.addColorStop(1, rgb([26, 36, 54])); platte(100, KY, 740, 420, 26, q, 1, .5); g.fillStyle = rgb([20, 28, 43]); rr(200, KY + 62, 540, 86, 16); g.fill(); txt('Briefe', 470, KY + 124, 54, 700, [176, 192, 218], 1, 'center'); if (deckel <= 0) platte(130, KY - 24, 680, 24, 10, [96, 116, 150], 1, .6); g.restore();
  }
}

// ================= 5 · Minus wird Plus, der Greifer gibt zurück =================
const C1 = [[508, 1150], [716, 1150]];
function wende(t) {
  const m = G(t, 27.66, 28.2, 'ruhig'), auf = ss(27.5, 27.64, t), p = t < 28.364 ? 0 : G(t, 28.364, 28.72, 'back.out(1.7)'), gr = ss(28.37, 28.56, t), um2 = G(t, 29.05, 29.6, 'ruhig'), puls = 1 + .05 * nach(t - 28.72, 2.6, 6) - .05 * ss(28.14, 28.36, t) * (1 - ss(28.364, 28.42, t));
  if (auf <= 0) return; const f = mixc(mixc(RED, GREEN, gr), [255, 250, 235], .75 * Math.sin(PI * gr)), cx = mix(470, 540, m), cy = mix(KY + 1, 940, m);
  if (um2 < 1) { // Balken: Briefschlitz → Minus → Plus → Körper des Greifers
    glut(cx, cy, 420, .34 * m * (1 - um2), f); const w = mix(mix(660, 300, m), 300, um2) * puls, h = mix(mix(9, 64, m), 168, um2), X = mix(cx, 280, um2), Y = mix(cy, 860, um2), v = 300 * p * (1 - G(t, 29.05, 29.32, 'power2.in')), q = g.createLinearGradient(0, Y - h / 2, 0, Y + h / 2); q.addColorStop(0, rgb(mixc(f, [255, 255, 255], .3))); q.addColorStop(.25, rgb(f)); q.addColorStop(1, rgb(mixc(f, BG, .25)));
    mit(auf, () => {if (v > h) {g.fillStyle = rgb(f); rr(X - 32 * puls, Y - v / 2, 64 * puls, v, 20); g.fill();} g.fillStyle = q; rr(X - w / 2, Y - h / 2, w, h, mix(mix(4, 20, m), 36, um2)); g.fill(); if (v > h) {g.fillStyle = rgb(f); g.fillRect(X - 32 * puls, Y - h / 2 + 16, 64 * puls, h - 32);}}); txt('2027', X, Y + 37, 106, 800, [255, 255, 255], ss(.6, 1, um2), 'center', -.03);
    if (um2 > .5) mit(ss(.5, 1, um2), () => clip(X + w / 2, Y - 100, 220 * ss(.5, 1, um2), 200, () => greifer(660, Y, 0, 1, 1, 0)));
  } else {
    const raus = G(t, 30.98, 31.5, 'power2.in') * 800, offen = K(t, [[29.66, 0], [29.9, 1, 'back.out(2)'], [30.24, 1], [30.42, .5, 'power2.inOut'], [30.64, 1, 'back.out(2)']]), zuck = -14 * nach(t - 29.94, 3, 9) - 14 * nach(t - 30.62, 3, 9);
    for (let i = 0; i < 2; i++) {const a = [29.94, 30.56][i], u = cl((t - a) / .42), v = t - a - .42, hin = i ? G(t, 30.98, 31.52, 'ruhig') : 0; if (t < a || (i && hin >= 1)) continue; const [zx, zy] = C1[i], weg = i ? 0 : G(t, 30.94, 31.5, 'power2.in'), x = mix(600, zx, ease('power1.out')(u)), y = mix(860, zy, u * u) - 90 * Math.sin(PI * u) * (1 - u) - 34 * Math.abs(Math.sin(v * 9)) * Math.exp(-v * 7) * (v > 0 ? 1 : 0), r = 104 * mix(.35, 1, ease('power2.out')(u));
      if (i === 0) {if (weg >= 1) continue; const q = x - 760 * weg; schatten(q, 1262, 210, 46, .6 * u); muenze(q, y, r, {dreh: -.3 * (1 - u) - 760 * weg / 104});}
      else {schatten(x, 1262, 210, 46, .6 * u * (1 - hin)); uhr(t, mix(x, 540, hin), mix(y, 940, hin) + flug(t, 30.98, 31.52, 40), mix(r, 250, hin), hin);}}
    greifer(660 - raus + zuck, 860, offen, 1, 1, ss(29.6, 29.9, t));
  }
}

// ================= 6 · Zifferblatt: eine Stunde wird zu Geld =================
function blatt(t, r) {
  const k = r / 250, W0 = 342.7, w = t < 32.66 ? W0 * G(t, 31.66, 32.5, 'power1.inOut') - 2.5 * nach(t - 32.5, 7, 9) : mix(W0, 360, G(t, 32.72, 32.98, 'power2.in')) + 2 * nach(t - 32.98, 4, 8) * 0, neu = t > 32.72, raus = K(t, [[33.06, 0], [33.3, 1, 'back.out(1.6)'], [34.08, 1], [34.28, 0, 'power2.in']]);
  g.save(); g.scale(k, k); let q = g.createLinearGradient(-170, -250, 170, 250); q.addColorStop(0, rgb([255, 226, 148])); q.addColorStop(.5, rgb([243, 194, 92])); q.addColorStop(1, rgb([150, 100, 26])); g.fillStyle = q; g.beginPath(); g.arc(0, 0, 250, 0, 7); g.fill(); g.fillStyle = rgb([22, 31, 47]); g.beginPath(); g.arc(0, 0, 226, 0, 7); g.fill();
  const sek = (a, b, f, dx = 0, dy = 0) => {if (b - a < .1) return; g.fillStyle = f; g.beginPath(); g.moveTo(dx, dy); g.arc(dx, dy, 224, -PI / 2 + grad(a), -PI / 2 + grad(b)); g.closePath(); g.fill();}; q = g.createRadialGradient(-70, -90, 20, 0, 0, 240); q.addColorStop(0, rgb([255, 222, 140])); q.addColorStop(.6, rgb([240, 190, 88])); q.addColorStop(1, rgb([206, 148, 52])); sek(0, Math.min(w, W0), q); if (neu && w > W0) {const m = grad((W0 + 360) / 2); sek(W0, w, rgb(mixc(GREEN, [150, 240, 180], .5 * (1 - ss(32.98, 33.4, t)))), 26 * raus * Math.sin(m), -26 * raus * Math.cos(m));}
  for (let i = 0; i < 12; i++) {g.save(); g.rotate(grad(30 * i)); g.fillStyle = rgb(mixc(WARM, [92, 62, 14], cl((w - 30 * i + 4) / 8)), .9); rr(-4.5, -214, 9, i % 3 ? 24 : 40, 4); g.fill(); g.restore();}
  g.save(); g.rotate(grad(w)); g.fillStyle = 'rgb(252,250,245)'; rr(-7, -196, 14, 214, 7); g.fill(); g.restore(); g.fillStyle = rgb([252, 250, 245]); g.beginPath(); g.arc(0, 0, 20, 0, 7); g.fill();
  const a = ss(32.0, 32.2, t) * (1 - ss(34.2, 34.35, t)); txt('1 Stunde', 0, 118, 56, 800, [92, 62, 14], a, 'center', -.01); g.restore();
}
function uhr(t, x, y, r, hin) { // Münze dreht sich um, auf der Rückseite liegt das Zifferblatt
  const c = Math.cos(PI * G(t, 30.98, 31.5, 'power1.inOut')), b = Math.max(Math.abs(c), .02); if (c > 0) um(x, y, b, () => muenze(0, 0, r), 0, 1); else um(x, y, b, () => blatt(t, r), 0, 1);}
function lohn(t) {
  const u = t - 32.98, k = 1 + .03 * nach(u, 3, 7), kipp = G(t, 34.3, 34.98, 'ruhig'); schatten(540, 1232, 420, 70, .55 * (1 - kipp));
  if (kipp <= 0) {if (u > 0) glut(540, 940, 420, .22 * Math.exp(-u * 1.3), GREEN); um(540, 940, k, () => blatt(t, 250)); const a = ss(33.0, 33.12, t) * (1 - ss(34.14, 34.28, t)); txt('+0,70 €', 420 - 14 * (1 - ss(33.0, 33.3, t)), 690, 62, 800, [104, 224, 150], a, 'right', -.02);}
}

// ================= 7 · Strom: Zählerscheibe auf dem Steuerstapel =================
const SX = 360, SR = 200, SB = 1262, GH = 390; // 200 px = 1 Cent: 410 px = 2,05 Cent, 20 px = 0,1 Cent; sieben Münzen füllen genau die Lücke
const stapelX = t => K(t, [[41.95, 0], [42.72, 110, 'ruhig']]), gold7 = t => [0, 1, 2, 3, 4, 5, 6].reduce((s, i) => s + GH / 7 * G(t, 38.46 + i * .105, 38.56 + i * .105, 'power2.out'), 0);
function stromPos(t) {const rauf = G(t, 34.3, 35.0, 'ruhig'), sturz = t < 35.62 ? 0 : G(t, 35.62, 35.95, 'power2.in'), h = mix(410, 20, sturz) * rauf, gs = gold7(t), hop = 16 * Math.abs(nach(t - 35.95, 3, 7)) * (sturz >= 1 ? 1 : 0) + 7 * Math.abs(nach(t - 39.2, 3.4, 8)); return {rauf, sturz, h, gs, top: SB - h - gs - hop - 10 * G(t, 35.42, 35.6, 'power2.out') * (1 - sturz), hop};}
function strom(t) {
  const {rauf, sturz, h, gs, top, hop} = stromPos(t), kipp = G(t, 34.3, 34.98, 'ruhig'), x = mix(540, SX, rauf) + stapelX(t), y = mix(940, top, rauf), r = mix(250, SR, kipp), schmelz = G(t, 41.95, 42.72, 'power1.inOut');
  const halt = K(t, [[40.5, 0], [40.86, 1, 'power3.out'], [41.34, 1], [41.5, 0, 'back.out(2)']]), zit = 2.5 * Math.sin(t * 60) * ss(40.9, 41, t) * (1 - ss(41.3, 41.38, t)), x1 = x + zit;
  if (t < 42.7) schatten(x, SB + 26, 560, 110, .7 * rauf);
  if (t > 35.9 && t < 38.6) mit(ss(35.9, 36.1, t) * (1 - ss(38.35, 38.55, t)), () => {g.strokeStyle = rgb([255, 120, 122], .55); g.lineWidth = 3; g.setLineDash([12, 12]); const c = Math.cos(1.405) * SR; g.beginPath(); g.moveTo(SX - SR, SB - 20); g.lineTo(SX - SR, SB - 410); g.ellipse(SX, SB - 410, SR, c, 0, PI, 3 * PI); g.moveTo(SX + SR, SB - 410); g.lineTo(SX + SR, SB - 20); g.stroke(); g.setLineDash([]);});
  // von unten nach oben: Goldmünzen (kommen durch den Boden), roter Rest, Scheibe
  if (gs > 0) {g.save(); g.beginPath(); g.rect(0, 0, W, SB); g.ellipse(x1, SB, SR, mix(33, 14, G(t, 41.95, 42.25)), 0, 0, PI); g.clip(); for (let i = 7; i >= 0; i--) {const yy = SB - gs + i * GH / 7; if (yy < SB + 40) {const hp = t > 41.45 ? -26 * Math.sin(PI * cl((t - 41.45 - (6 - i) * .035) / .34)) * (7 - i) / 7 : 0; muenze(x1, yy - hop + hp, SR, {kipp: 1, dick: GH / 7 + .6, inhalt: '10 €'}); const gl = ss(39.5 + (6 - i) * .1, 39.58 + (6 - i) * .1, t) * (1 - ss(39.66 + (6 - i) * .1, 39.95 + (6 - i) * .1, t)); if (gl > 0 && i < 7) {g.fillStyle = `rgba(255,246,214,${.5 * gl})`; g.beginPath(); g.ellipse(x1, yy, SR, 33, 0, PI, 0, true); g.lineTo(x1 + SR, yy + GH / 7); g.ellipse(x1, yy + GH / 7, SR, 33, 0, 0, PI); g.closePath(); g.fill();}}} g.restore();}
  const hopT = t > 41.45 ? -34 * Math.sin(PI * cl((t - 41.45) / .4)) : 0, yS = y + hopT;
  if (sturz >= 1 || h > 24) {if (h > 1 && t < 42.3) mit(1 - ss(42.0, 42.25, t), () => {muenze(x1, mix(y, SB - h - gs - hop, rauf) + hopT, r, {kipp, dick: h, f: 'rot', inhalt: ''}); if (sturz === 0 && rauf > .2) {g.strokeStyle = 'rgba(80,0,10,.45)'; g.lineWidth = 2; const c = Math.cos(1.405 * kipp) * r; for (let i = 1; i < 20; i++) {g.beginPath(); g.ellipse(x1, y + i * h / 20.5, r, c, 0, 0, PI); g.stroke();}}});} else muenze(x1, y, r, {kipp, dick: h, f: 'rot', inhalt: ''});
  if (kipp < 1) {um(x, y, 1, () => blatt(t, r), 0, Math.max(Math.cos(1.405 * kipp), .02)); mit(ss(.5, .95, kipp), () => muenze(x, y - 10, r, {kipp, dick: 10, f: 'silber', inhalt: ''}));} else {
    const p = tankrabatt(t); if (p < .2) {muenze(x1, yS - 10, SR, {kipp: 1, dick: 10, f: 'silber', inhalt: ''}); const w = dreh(t), s = Math.sin(w), c = Math.cos(w); for (const [dw, al] of [[0, 1]]) {const px = x1 + SR * .9 * c, py = yS - 10 + 33 * .9 * s; g.fillStyle = rgb(mixc(GREEN, [20, 90, 50], s < 0 ? .35 : 0), al); g.beginPath(); g.ellipse(px, py, 26 * Math.max(.25, Math.abs(s)) + 5, 7, 0, 0, 7); g.fill();}}}
  // Maß rechts
  if (t > 34.95 && t < 38.6) {const a = ss(34.95, 35.2, t) * (1 - ss(38.3, 38.5, t)), k = G(t, 35.62, 36.0, 'power2.in'), yt = mix(SB - 410, SB - 20, k), ym = (yt + SB) / 2; mit(a, () => {g.strokeStyle = rgb([255, 130, 132], .9); g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(594, yt); g.lineTo(612, yt); g.lineTo(612, SB); g.lineTo(594, SB); g.stroke(); g.lineCap = 'butt';}); mit(a, () => rollzahl('2,05', '0,1', G(t, 35.66, 36.05, 'none'), 640, mix(ym + 24, SB - 2, k), 84, WARM)); }
  if (t > 34.95 && t < 38.6) {const k = G(t, 35.62, 36.0, 'power2.in'), a = ss(34.95, 35.2, t); txt('Cent je kWh', 642, mix(SB - 205 + 72, SB + 44, k), 36, 600, [176, 190, 214], a * (1 - ss(38.3, 38.5, t)) * (1 - ss(35.6, 35.68, t) * (1 - ss(36.02, 36.2, t))));}
  // Zählwerk
  const z = ss(37.0, 37.35, t) * (1 - ss(40.2, 40.45, t)); if (z > 0) mit(z, () => {const dy = 20 * (1 - ease('power2.out')(z)); platte(604, 838 + dy, 276, 118, 22, [34, 45, 66], 1, .4); zaehlwerk(3000 * G(t, 37.28, 38.5, 'power2.inOut'), 4, 618, 850 + dy, 54, 94); txt('kWh im Jahr', 742, 1002 + dy, 36, 600, [176, 190, 214], 1, 'center');});
  const s7 = G(t, 39.14, 39.44, 'back.out(1.6)') ; const a7 = 1 - ss(41.84, 42.0, t); if (s7 > 0 && a7 > 0) mit(a7, () => um(770, 1090, s7, () => {txt('7 × 10 €', 0, 0, 68, 800, [255, 214, 128], 1, 'center', -.02);}));
  // Anbieter hält die Münzen fest und gibt sie frei, danach werden die Klammern zum Tankglas
  if (t > 40.4 && t < 41.95) klammer(x, SB, halt, 0, t);
}
const dreh = t => 2.0 + K(t, [[35.0, 0], [37.1, 2.6, 'none'], [38.5, 2.6 + 24, 'power1.inOut'], [39.6, 2.6 + 24 + 2.6, 'power2.out'], [42.2, 2.6 + 24 + 5, 'none']]);
function klammer(x, unten, halt, k, t) {const a = ss(40.42, 40.6, t), d = mix(mix(58, 10, halt), 20, k); mit(a, () => {for (const s of [-1, 1]) {const X = x + s * (SR + d); g.strokeStyle = rgb(mixc([150, 170, 204], [120, 226, 164], ss(41.38, 41.5, t) * (1 - ss(41.7, 41.95, t)))); g.lineWidth = 14; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(X - s * 34, 830); g.lineTo(X, 830); g.lineTo(X, 1280); g.lineTo(X - s * 34, 1280); g.stroke(); g.lineCap = 'butt';} const q = ss(40.66, 40.86, t) * (1 - ss(41.75, 41.95, t)); txt('Dein Anbieter', x, 756, 50, 700, mixc(WARM, [120, 226, 164], ss(41.38, 41.5, t)), q, 'center');});}

// ================= 8 · Tankglas mit Deckel =================
const GX0 = 250, GX1 = 690, GR = 704, GB = 1290, MX = 470;
const tankrabatt = t => G(t, 42.3, 43.0, 'ruhig');
const pegel = t => K(t, [[42.06, GB - 6], [42.72, 880, 'power1.inOut'], [43.2, 905, 'sine.inOut'], [43.72, 1030, 'power2.out'], [45.06, 1030], [45.5, 896, 'back.out(2.2)'], [45.96, 900, 'sine.inOut'], [47.42, 742, 'power1.in'], [47.62, 742], [47.86, 800, 'power2.out'], [48.5, 786, 'sine.inOut'], [49.04, 712, 'power2.in'], [49.5, 820, 'power2.out'], [50.16, 712, 'power2.in'], [50.72, 850, 'power2.out'], [51.34, 1010, 'sine.inOut'], [51.92, 820, 'sine.inOut'], [52.5, 930, 'sine.inOut']]);
const welle = t => 5 + 12 * nachA(t, 42.72) + 16 * nachA(t, 43.72) + 24 * nachA(t, 45.2) + 9 * ss(46.2, 47.4, t) * (1 - ss(47.55, 47.7, t)) + 18 * nachA(t, 47.62) + 12 * nachA(t, 49.06) + 12 * nachA(t, 50.18) + 5 * ss(50.9, 51.4, t), nachA = (t, a) => t < a ? 0 : Math.exp(-(t - a) * 2.4);
function tanken(t) {
  const ende = G(t, 52.5, 53.0, 'power2.in'), glas = G(t, 41.95, 42.72, 'ruhig'), lv = pegel(t), A = welle(t), wy = (x, t) => lv + A * (Math.sin(x * .0143 + t * 6.2) * .7 + Math.sin(x * .0071 - t * 4.1) * .5), yy = ende * 760, P = [];
  const lade = G(t, 46.82, 47.3, 'power2.out'), dk = K(t, [[46.8, 470], [47.3, 584, 'power2.out'], [47.44, 576, 'power1.out'], [47.6, GR - 62, 'power3.in']]) - 5 * Math.abs(nach(t - 47.6, 4, 9)) - 7 * nach(t - 49.05, 4, 9) * (t > 49.05 ? 1 : 0) - 6 * nach(t - 50.17, 4, 9) - 260 * G(t, 52.46, 52.86, 'power2.in');
  if (t < 53.02) schatten(MX, GB + 30 + yy, 600, 90, .6 * glas * (1 - ende));
  // Flüssigkeit
  const kugel = G(t, 52.5, 52.96, 'power2.inOut');
  if (kugel <= 0 && t > 42.06) {const A0 = gl0(glas), A1 = gl1(glas); for (let x = A0 + 8; x <= A1 - 8; x += 8) P.push([x, Math.max(wy(x, t), t > 47.6 && t < 52.5 ? GR + 3 : 0)]); g.beginPath(); g.moveTo(A0 + 8, GB - 8); for (const p of P) g.lineTo(...p); g.lineTo(A1 - 8, GB - 8); g.closePath(); g.save(); g.clip(); const q = g.createLinearGradient(0, lv, 0, GB); q.addColorStop(0, rgb([255, 210, 110])); q.addColorStop(.25, rgb([240, 184, 78])); q.addColorStop(1, rgb([176, 112, 30])); g.fillStyle = q; g.fillRect(A0, 600, A1 - A0, 800);
    for (let i = 0; i < 16; i++) {const v = 60 + 70 * zuf(i), h = GB - lv, p = ((t * v + 900 * zuf(i, 5)) % Math.max(h, 50)); g.fillStyle = 'rgba(255,240,200,.35)'; g.beginPath(); g.arc(GX0 + 40 + 360 * zuf(i, 8) + 8 * Math.sin(t * 3 + i), GB - p, 3 + 5 * zuf(i, 2), 0, 7); g.fill();}
    txt('Spritpreis', MX, lv + 92 + 2 * Math.sin(t * 3), 64, 800, [92, 56, 8], ss(42.9, 43.2, t) * (1 - ss(52.28, 52.46, t)), 'center', -.02); g.restore(); if (lv < GB - 14) {zug(P); g.strokeStyle = 'rgba(255,244,214,.9)'; g.lineWidth = 5; g.stroke();}}
  // Glas
  mit(1, () => {const a0 = gl0(glas), a1 = gl1(glas), o = mix(830, GR, glas) + yy, b = mix(1280, GB, glas) + yy, sch = mix(0, (a1 - a0) / 2, G(t, 41.95, 42.2)); g.strokeStyle = rgb([176, 198, 230], .95); g.lineWidth = 12; g.lineCap = 'round'; g.lineJoin = 'round'; for (const s of [0, 1]) {const X = s ? a1 : a0, r = s ? -1 : 1; g.beginPath(); g.moveTo(X + r * 34 * (1 - glas), o); g.lineTo(X, o); g.lineTo(X, b - 30); g.quadraticCurveTo(X, b, X + r * 30, b); g.lineTo(X + r * Math.max(34, sch), b); g.stroke();} g.lineCap = 'butt'; g.fillStyle = `rgba(255,255,255,${.16 * glas})`; rr(a0 + 24, o + 40, 16, 420, 8); g.fill();});
  // Schlauch und Zapfpistole
  const sl = G(t, 42.66, 43.34, 'power2.inOut'); if (sl > 0 && yy < 750) {g.save(); g.translate(0, yy); const S = [[696, 1236], [760, 1250], [826, 1210], [826, 1100], [826, 1000], [792, 960], [792, 900]], B = []; for (let i = 0; i <= 40; i++) {const u = i / 40 * (S.length - 1), k = Math.min(Math.floor(u), S.length - 2), f = u - k, p = j => S[cl(j, 0, S.length - 1)], cr = d => .5 * (2 * p(k)[d] + (p(k + 1)[d] - p(k - 1)[d]) * f + (2 * p(k - 1)[d] - 5 * p(k)[d] + 4 * p(k + 1)[d] - p(k + 2)[d]) * f * f + (3 * p(k)[d] - p(k - 1)[d] - 3 * p(k + 1)[d] + p(k + 2)[d]) * f ** 3); B.push([cr(0), cr(1)]);} const n = Math.max(2, Math.ceil(41 * sl)); zug(B.slice(0, n)); g.strokeStyle = rgb([56, 70, 98]); g.lineWidth = 22; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.strokeStyle = rgb([112, 130, 164], .8); g.lineWidth = 6; g.stroke(); g.lineCap = 'butt'; um(792, 872, G(t, 43.1, 43.45, 'back.out(1.6)'), () => {g.fillStyle = rgb([206, 218, 236]); g.beginPath(); g.moveTo(-22, 34); g.lineTo(-22, -34); g.lineTo(-10, -58); g.lineTo(28, -58); g.lineTo(62, -24); g.lineTo(56, -14); g.lineTo(22, -34); g.lineTo(22, 34); g.closePath(); g.fill(); g.fillStyle = rgb(RED); rr(-22, -20, 44, 30, 6); g.fill();}); g.restore();}
  // Tankrabatt: aus der Zählerscheibe wird die Platte, die den Preis unten hält
  const p = tankrabatt(t); if (p > 0 && t < 46.1) {const u = t - 45.06, x = SX + stapelX(t) + (u > 0 ? -K(u, [[.12, 0], [.62, 330, 'power1.inOut']]) : 0), y = u > 0 ? K(u, [[0, lv0], [.3, 622, 'power2.out'], [.46, 630, 'sine.inOut'], [1.0, 1560, 'power2.in']]) : mix(stromPos(t).top - 10, wy(MX, t) - 34, ss(0, .6, p)), w = mix(2 * SR, 330, p), h = mix(66, 78, p); um(x, y, 1, () => {const f = mixc([184, 196, 214], GREEN, ss(.15, .8, p)), q = g.createLinearGradient(0, -h / 2, 0, h / 2); q.addColorStop(0, rgb(mixc(f, [255, 255, 255], .35))); q.addColorStop(.3, rgb(f)); q.addColorStop(1, rgb(mixc(f, BG, .3))); const el = ss(0, .35, p); mit(ss(0, .12, p), () => platte(-w / 2, -h / 2, w, h, el < 1 ? {x: mix(w / 2, 20, el), y: mix(h / 2, 20, el)} : 20, q, 1, .5)); txt('Tankrabatt', 0, 19, 54, 800, [255, 255, 255], ss(.6, 1, p), 'center', -.01);}, u > .2 ? -1.45 * ease('power1.inOut')(cl((u - .2) / .6)) : .02 * Math.sin(t * 4));}
  // Deckel
  if (lade > 0 && t < 52.9) {const q = g.createLinearGradient(0, dk, 0, dk + 62); q.addColorStop(0, rgb([255, 96, 102])); q.addColorStop(.3, rgb(RED)); q.addColorStop(1, rgb([128, 10, 22])); platte(MX - 46, dk - 30, 92, 36, 14, [168, 20, 34], 1, .4); platte(GX0 - 34, dk, GX1 - GX0 + 68, 62, 18, q, 1, .6); txt('Höchstpreis', MX, dk + 46, 48, 800, [255, 255, 255], 1, 'center', -.01);}
  // Spielraum unter dem Deckel
  const pf = ss(50.9, 51.2, t) * (1 - ss(52.35, 52.5, t)); if (pf > 0) mit(pf, () => {const y = lv; g.strokeStyle = rgb([255, 214, 128]); g.lineWidth = 9; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(200, y - 62); g.lineTo(200, y + 62); for (const s of [-1, 1]) {g.moveTo(200 - 24, y + s * 38); g.lineTo(200, y + s * 64); g.lineTo(200 + 24, y + s * 38);} g.stroke(); g.lineCap = 'butt';});
}
const lv0 = 996, gl0 = k => mix(102, GX0, k), gl1 = k => mix(618, GX1, k);

// ================= 9 · Sechs Münzen, die Frage, zurück zum Turm =================
const M6 = [['apo', 'rot', 'Apotheke'], ['zug', 'rot', 'Ticket'], ['brief', 'rot', 'Brief'], ['lohn', 'gruen', 'Lohn'], ['strom', 'gruen', 'Strom'], ['sprit', 'gold', 'Tanken']], P6 = [[220, 760], [490, 760], [760, 760], [220, 1080], [490, 1080], [760, 1080]];
function frage(t) {
  const kug = G(t, 52.5, 52.96, 'power2.inOut'), auf = G(t, 52.98, 53.3, 'power2.in');
  if (t < 53.3) {const y0 = pegel(52.5), w = mix(GX1 - GX0 - 16, 300, kug), h = mix(GB - 8 - y0, 300, kug), cy = mix((y0 + GB - 8) / 2, 930, kug), q = g.createLinearGradient(0, cy - h / 2, 0, cy + h / 2); q.addColorStop(0, rgb([255, 210, 110])); q.addColorStop(.3, rgb([240, 184, 78])); q.addColorStop(1, rgb([176, 112, 30])); const s = 1 + .05 * Math.sin((t - 52.9) * 30) * ss(52.9, 52.98, t) - auf; if (s > .02) {g.fillStyle = q; rr(mix(MX, 490, kug) - w * s / 2, cy - h * s / 2, w * s, h * s, mix(20, 150, kug)); g.fill();}}
  for (let i = 5; i >= 0; i--) { // untere Reihe zuerst in den Turmfuß, die obere kommt danach von oben
    const a = 52.98 + i * .045, u = G(t, a, a + .5, 'back.out(1.25)'); if (t < a) continue; const s0 = 55.06 + (5 - i) * .10, v = cl((t - s0) / .5), e = ease('power2.inOut')(v), l = t - s0 - .5, hell = Math.max(...[0, 1].map(r => {const m = 53.52 + (i + r * 6) * .175; return ss(m - .07, m + .05, t) * (1 - ss(m + .12, m + .34, t));})) * (t < 54.7 ? 1 : 0), [ic, f, name] = M6[i], [px, py] = P6[i];
    const x = mix(mix(490, px, u), TX, e), y = mix(mix(930, py, u) - 12 * hell, turmY(5 - i), v ** 1.6) - 120 * Math.sin(PI * v) * (1 - v) - (l > 0 ? 9 * Math.abs(nach(l, 4, 12)) : 0), r = mix(mix(50, 104, cl(u)) * (1 + .13 * hell), MR, e), kp = ease('power2.inOut')(cl(v * 1.15));
    if (v <= 0) schatten(x, y + r + 10, 190, 40, .4 * cl(u)); if (i === 5) schatten(TX, BODEN + 22, 460, 110, .75 * ss(55.32, 55.56, t)); if (hell > 0) glut(x, y, 210, .3 * hell, f === 'rot' ? RED : f === 'gruen' ? GREEN : GOLD);
    muenze(x, y, r, {kipp: kp, dick: MD, f: f, f2: 'gold', mk: ss(.2, .8, v), inhalt: ic, inhalt2: '€'}); txt(name, px, py + 158, 40, 700, WARM, ss(a + .2, a + .42, t) * (1 - ss(54.94, 55.08, t)), 'center');
  }
}

// ================= Ablauf =================
// Einstiege zur Auswahl (ein1.js bis ein3.js): malen bis 4,1 s alles selbst, danach übernimmt apotheke()
let EV = null; export const einstieg = e => {EV = e;};
function male(t) {
  if (EV && t < 4.1) return EV.male(t);
  if (t > L - .62 || t < 4.1) turm(t > 20 ? t - L : t);
  if (t >= 14.04 && t < 22.2) bahn(t);
  if (t >= 3.2 && t < 14.87) apotheke(t);
  if (t >= 21.84 && t < 28.4) post(t);
  if (t >= 27.5 && t < 31.52) wende(t);
  if (t >= 31.52 && t < 34.3) lohn(t);
  if (t >= 34.3 && t < 42.75) strom(t);
  if (t >= 41.95 && t < 53.02) tanken(t);
  if (t >= 52.5 && t <= L - .62) frage(t);
}
const NEUTRAL = [.045, .070, .125], LR = [.15, .030, .045], LG = [.018, .125, .070], LGO = [.140, .092, .034];
function licht(t) {t = Math.max(t, 0); if (EV?.licht && t < 4.4) {const a = EV.licht(t), b = lichtFilm(t), k = ss(3.9, 4.4, t); return [0, 1, 2, 3, 4, 5, 6].map(i => mix(a[i] ?? 0, b[i] ?? 0, k));} return lichtFilm(t);}
function lichtFilm(t) {
  const s = [[0, LR], [3.3, LR], [4.3, NEUTRAL], [8.1, NEUTRAL], [8.6, LR], [10.6, LR], [11.5, NEUTRAL], [12.1, NEUTRAL], [12.6, LR], [13.9, LR], [14.9, NEUTRAL], [17.5, NEUTRAL], [17.9, LR], [21.8, LR], [22.7, NEUTRAL], [25.5, NEUTRAL], [25.8, LR], [28.34, LR], [28.6, LG], [34.2, LG], [35.0, LR], [35.6, LR], [36.3, LG], [38.5, LG], [39.3, LGO], [47.5, LGO], [47.7, LR], [49, LGO], [54.8, LGO], [56.1, LR], [99, LR]]; let i = s.findIndex(q => q[0] > t) - 1; const k = ss(s[i][0], s[i + 1][0], t), c = mixc(s[i][1], s[i + 1][1], k);
  return [K(t, [[0, 620], [3.3, 620], [4, 500], [34, 540], [35, 400], [42, 470], [55, 490], [56.2, 620]]), 930 + 20 * Math.sin(t * 2 * PI / L * 3), .92 + .06 * Math.sin(t * 2 * PI / L * 11), ...c];
}
export function zeichne(t, n, bildNr) {ausgabe(t, n, male, licht, bildNr); setOv(t);}
/** freigestelltes Motiv fürs Thumbnail: Der Greifer zieht die unterste Münze, drei sind gezählt */
export const motiv = (k = 2) => bild('motiv', 1010 * k, 720 * k, () => {g.scale(k, k); g.translate(70, -620); const X = TX + 60, gx = X - 176;
  muenze(gx, turmY(0), MR, {kipp: 1, dick: MD}); for (let j = 1; j < 6; j++) muenze(X + [0, 3, -2, 2, -1, 1][j], turmY(j), MR, {kipp: 1, dick: MD}); greifer(gx, BODEN - 16, 0, 0, 1, 0);
  for (let i = 0; i < 3; i++) muenze(62 + i * 172, 790, 76, {f: 'rot', inhalt: String(i + 1)});}).toDataURL('image/png');
