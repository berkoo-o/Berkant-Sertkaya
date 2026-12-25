// „Urlaub 2027“ als Kalender-App: alle Stationen in einer durchgehenden Oberfläche. renderFrame(f) hängt nur von der Bildnummer ab.
import * as B from './basis.js'; import {T, L} from './zeit.js'; import * as G from './lagen.js'; import {setOv} from './ov.js';
const {g, W, H, BG, SLATE, TIEF, WARM, RED, rgb, mixc, cl, mix, ss, u01, oC, iC, eIO, eWeg, feder, stoss, sicht, txt, rolle, rr, glut, kachel, NULL, TAGE, AM, MON, WT} = B, DUNKEL = mixc(SLATE, BG, .55);
const tmp = document.createElement('canvas').getContext('2d'); tmp.canvas.width = W; tmp.canvas.height = H;
const flaeche = (x, y, w, h, r, f, a) => {if (a > .004) {g.fillStyle = rgb(f, a); rr(x, y, w, h, r); g.fill();}}, rand = (x, y, w, h, r, f, a, lw = 2) => {if (a > .004) {g.strokeStyle = rgb(f, a); g.lineWidth = lw; rr(x, y, w, h, r); g.stroke();}}, mit = (a, fn, dy = 0) => {if (a <= .004) return; g.save(); g.globalAlpha *= a; if (dy) g.translate(0, dy); fn(); g.restore();};
const haken = (x, y, s, k, f, lw) => {if (k <= 0) return; const p = [[-.42, .02], [-.12, .32], [.44, -.30]].map(([a, b]) => [x + a * s, y + b * s]), l1 = Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]), l2 = Math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1]); g.strokeStyle = rgb(f); g.lineWidth = lw; g.lineCap = g.lineJoin = 'round'; g.setLineDash([(l1 + l2) * k, 999]); g.beginPath(); g.moveTo(...p[0]); g.lineTo(...p[1]); g.lineTo(...p[2]); g.stroke(); g.setLineDash([]); g.lineCap = 'butt'; g.lineJoin = 'miter';};

// ---------- Jahresansichten: Monatsnamen, Linien, Wochenendbänder ----------
function monate(m0, a, hell) {
  if (a <= .004) return; const [oy, by, py] = m0 ? G.ELF : [G.Y0, G.BY, G.PY]; for (let b = 0; b < 12; b++) {const m = (m0 + b) % 12, y = 2027 + ((m0 + b) / 12 | 0), x = G.X0 + (b % 3) * G.BX, y0 = oy + (b / 3 | 0) * by, n = B.wochenIm(y, m), k = hell ? hell(b) : .74;
    flaeche(x + 5 * G.PX, y0 + G.ROW0 - 17, 2 * G.PX, (n - 1) * py + 34, 8, WARM, .05 * a); g.strokeStyle = rgb(SLATE, .30 * a); g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y0 + 27); g.lineTo(x + G.BW, y0 + 27); g.stroke();
    txt(MON[m] + (m0 && (b === 0 || m === 0) ? ` ${y}` : ''), x, y0 + 17, 25, 800, WARM, k * a);}
}
function welt(t) { // Rahmen der Ansichten, liegt unter den Tagen
  const E = T.wochen, aJ = Math.max(1 - ss(E, E + .35, t), ss(T.jahr + .1, T.jahr + .8, t)); monate(0, aJ);
  const u = u01(T.klaut, T.klaut + .3, t), aL = u * (1 - ss(E, E + .3, t)); if (aL > 0 && t < 10) for (const d of G.HELD) {const q = G.jahr(d); kachel({...q, fa: 0, za: 0, gl: 0, ra: .95 * aL, rc: WARM, da: 1, k: mix(1.5, 1, oC(u)), w: 48, h: 42, r: 12});}
  const aW = sicht(E + .30, E + .75, T.elf - .05, T.elf + .3, t); if (aW > 0) { // drei Wochen
    const l = cl(feder(t - T.we + .06, 1.8, 8), 0, 1.15); for (const i of [5, 6]) {const s = i === 5 ? Math.max(ss(T.lock[0] - .3, T.lock[0], t), 0) : ss(T.lock[1] - .3, T.lock[1], t), h = .035 + .035 * s + .10 * l, q = g.createLinearGradient(0, 640, 0, 1262); q.addColorStop(0, rgb(WARM, h * aW)); q.addColorStop(1, rgb(WARM, h * .35 * aW)); g.fillStyle = q; rr(G.WX(i) - 55, 642, 110, 620, 32); g.fill();}
    WT.forEach((s, i) => txt(s, G.WX(i), 622, i > 4 ? mix(36, 46, l) : 36, 800, i > 4 ? mixc(SLATE, WARM, .5 + .5 * cl(l)) : SLATE, aW, 'center')); ['April und Mai', 'September und Oktober', 'Dezember'].forEach((s, i) => txt(s, 85, G.WY[i] - 77, 27, 800, mixc(SLATE, WARM, .45), aW * oC(u01(E + .4 + i * .08, E + .8 + i * .08, t))));}
  const aE = sicht(T.elf + .35, T.elf + .9, T.zehn - .45, T.zehn - .05, t); monate(4, aE, b => {const y = 2027 + ((4 + b) / 12 | 0), m = (4 + b) % 12, d = AM[`${y}-${m + 1}-1`]; return b === 0 ? .95 : mix(.42, .95, ss(0, .3, t - G.tag2zeit(d.i)));});
  const kf = oC(u01(T.mehr + .10, T.mehr + .45, t)) * (1 - ss(T.meldung - .05, T.meldung + .25, t)); if (kf > 0) {const p = G.elf(G.KF, t); g.strokeStyle = rgb(WARM, .5 * kf); g.lineWidth = 2; g.beginPath(); g.moveTo(p.x, p.y + 34); g.lineTo(p.x, p.y + 34 + 28 * kf); g.stroke(); txt('Karfreitag, 14. April 2028', 884, p.y + 96, 32, 800, WARM, kf, 'right');}
}
// ---------- Meldungen ----------
function karte(x, y, w, h, r, a = 1) {if (a <= .004) return; g.save(); g.globalAlpha *= a; g.shadowColor = 'rgba(2,5,10,.55)'; g.shadowBlur = 60; g.shadowOffsetY = 24; g.fillStyle = rgb(WARM); rr(x, y - h / 2, w, h, r); g.fill(); g.restore();}
const marke = (x, y, s, o) => kachel({...NULL, x, y, w: s, h: s, r: s * .25, f: RED, fa: 1, za: 1, zp: s * .62, zc: WARM, ...o});
const K = G.KARTE, TX = 282;
function meldung1(t) { // „4 Feiertage entfernt“
  if (t < T.an[0] || t > G.ab(3)) return; const n = T.an.filter(a => t >= a).length, zu = eIO(u01(T.zu, T.zu + .42, t)), auf = cl(feder(t - T.an[1], 1.7, 9), 0, 1.03), w = mix(mix(184, K.w, auf), 184, zu), a = ss(T.an[1] - .02, T.an[1] + .08, t) * (1 - ss(T.zu + .22, T.zu + .42, t)), dx = 11 * stoss(t - T.undo - .06, 5.5, 7);
  if (a > 0) {g.save(); g.translate(dx, 0); karte(K.x, K.y, w, K.h, 52, a); g.save(); rr(K.x, K.y - K.h / 2, w, K.h, 52); g.clip(); g.globalAlpha *= a * (1 - ss(T.zu, T.zu + .18, t)); const k = u01(T.undo + .02, T.undo + .36, t); rolle('Feiertage entfernt', TX, K.y - 4, 66, 800, BG, u01(T.an[1] + .08, T.an[1] + .46, t)); rolle('Rückgängig machen', TX, K.y + 52, 37, 600, DUNKEL, u01(T.an[1] + .14, T.an[1] + .52, t), k); rolle('Rückgängig nicht möglich', TX, K.y + 52, 37, 600, RED, k); g.restore(); g.restore();}
  const lt = T.an[n - 1], fort = T.lock.filter((l, i) => t >= G.ab(i)).length, letzte = fort ? G.ab(fort - 1) : 0, z = 4 - fort, m = eIO(u01(T.zu + .10, T.zu + .72, t));
  marke(mix(G.MARKE[0], G.PARK[0], m) + dx, mix(G.MARKE[1], G.PARK[1], m), mix(136, 104, m), {zahl: t > T.zu + .10 ? `${G.HELD[Math.min(fort, 3)].t}` : `${n}`, alt: t > T.zu + .10 ? (fort ? null : '4') : `${G.HELD[n - 1].t}`, rk: t > T.zu + .10 ? eIO(u01(T.zu + .10, T.zu + .30, t)) : eIO(u01(lt + .02, lt + .30, t)), k: 1 + .12 * stoss(t - lt, 3, 9), gl: .30 * (1 - a)});
}
function meldung2(t) { // sie kommt zurück, wird angetippt und teilt sich in zehn Urlaubstage
  const a0 = T.meldung + .35, ein = eWeg(u01(a0, a0 + .7, t)), a = ss(a0, a0 + .35, t) * (t < T.zehn ? 1 : 0); if (a <= 0) return; const dy = (1 - ein) * 90, k = u01(T.zurueck, T.zurueck + .45, t), k2 = u01(T.mofr - .2, T.mofr + .25, t), druck = .02 * Math.sin(Math.PI * u01(T.zurueck - .1, T.zurueck + .18, t));
  const glatt = ss(T.zehn - .28, T.zehn - .02, t); g.save(); g.translate(484, K.y + dy); g.scale(1 - druck, 1 - druck); g.translate(-484, -K.y); karte(K.x, K.y, K.w, K.h, mix(52, 14, glatt), a); g.globalAlpha *= a * (1 - ss(T.zehn - .16, T.zehn - .02, t));
  rolle('Feiertage entfernt', TX, K.y - 4, 66, 800, BG, 1, k); rolle('Urlaubstage', TX, K.y - 4, 66, 800, BG, k); rolle('Rückgängig nicht möglich', TX, K.y + 52, 37, 600, RED, 1, k); rolle('holen sie zurück …', TX, K.y + 52, 37, 600, DUNKEL, k, k2); rolle('Woche: Montag bis Freitag', TX, K.y + 52, 37, 600, DUNKEL, k2);
  const b = ss(T.zurueck + .1, T.zurueck + .3, t); flaeche(TX, K.y + 71, 560, 6, 3, BG, .10 * b); flaeche(TX, K.y + 71, 560 * eIO(u01(T.zurueck + .2, T.mofr - .1, t)), 6, 3, RED, b); marke(G.MARKE[0], K.y, 136, {f: mixc(RED, BG, ss(0, .5, k)), zahl: '10', alt: '4', rk: eIO(k), zp: mix(84, 72, k)}); g.restore();
}
function meldung3(t) { // „Urlaub genehmigt“
  const a = sicht(T.genehmigt, T.genehmigt + .35, T.weg, T.weg + .4, t); if (a <= 0) return; const dy = (1 - eWeg(u01(T.genehmigt, T.genehmigt + .7, t))) * 90 - 80 * iC(u01(T.weg, T.weg + .4, t)), h = u01(T.haken - .05, T.haken + .35, t);
  mit(a, () => {karte(K.x, K.y, K.w, K.h, 52); marke(G.MARKE[0], K.y, 136, {f: mixc(TIEF, RED, ss(0, .4, h)), za: 0, k: 1 + .08 * stoss(t - T.haken, 2.6, 8)}); haken(G.MARKE[0], K.y, 84, eIO(h), WARM, 13); if (h <= 0) for (let i = 0; i < 3; i++) {g.fillStyle = rgb(WARM, .35 + .6 * Math.max(0, Math.sin(6 * t - i * .9))); g.beginPath(); g.arc(G.MARKE[0] - 26 + i * 26, K.y, 7, 0, 7); g.fill();}
    rolle('Urlaub eingereicht', TX, K.y - 4, 66, 800, BG, 1, u01(T.haken - .1, T.haken + .3, t)); rolle('Urlaub genehmigt', TX, K.y - 4, 66, 800, BG, u01(T.haken - .1, T.haken + .3, t)); txt('10 Urlaubstage, 22 Tage frei', TX, K.y + 52, 37, 600, DUNKEL);}, dy);
}
// ---------- Beiwerk der übrigen Ansichten ----------
function zaehler(t, a, dy, links, rechts, nR) {mit(a, () => {[[84, links, 'Urlaubstage', 1], [494, rechts, 'freie Tage', cl(rechts)]].forEach(([x, z, s, h], i) => {flaeche(x, 1068, 390, 196, 36, WARM, i ? .05 + .05 * h : .05); rand(x + 1, 1069, 388, 194, 35, i ? RED : SLATE, i ? .75 * (z >= nR ? 1 : .35) : .3, 2.5); txt(i && !z ? '?' : `${z}`, x + 34, 1178, 118, 800, WARM, i && !z ? .5 : 1, 'left', -.03); txt(s, x + 36, 1232, 34, 600, mixc(SLATE, WARM, .5));});}, dy);}
function rahmen(t, t0, a) {const k = eIO(u01(t0, t0 + 1.15, t)); if (k <= 0 || a <= 0) return; const x = 71, y = 616, w = 826, h = 416, r = 46, U = 2 * (w + h) - (8 - 2 * Math.PI) * r; g.save(); g.globalAlpha *= a; g.strokeStyle = rgb(RED); g.lineWidth = 6; g.lineCap = 'round'; g.setLineDash([U * k, U]); rr(x, y, w, h, r); g.stroke(); g.setLineDash([]); g.restore();}
function ansichten(t) {
  const aB = sicht(T.zwanzig + .45, T.zwanzig + .9, T.ostern - .05, T.ostern + .3, t); mit(aB, () => {txt('Rund um Ostern', 84, 598, 38, 800); txt('Himmelfahrt bis Pfingsten', 84, 922, 38, 800); [[WARM, 'Urlaub', 84], [RED, 'Feiertag', 318], [TIEF, 'Wochenende', 578]].forEach(([f, s, x]) => {flaeche(x, 1226, 34, 34, 10, f, 1); txt(s, x + 48, 1254, 33, 600, mixc(SLATE, WARM, .6));});});
  const aO = sicht(T.ostern + .5, T.ostern + 1, T.mai - .1, T.mai + .25, t), nO = T.o.filter(q => t > q + .2).length, fO = Math.floor(10 * u01(T.oRahmen, T.oRahmen + 1.0, t) + 1e-6); zaehler(t, aO, 0, nO, fO, 10); rahmen(t, T.oRahmen, aO);
  const aM = sicht(T.mai + .5, T.mai + 1, T.plan - .1, T.plan + .25, t), nM = T.m.filter(q => t > q + .2).length, fM = Math.floor(12 * u01(T.mRahmen, T.mRahmen + 1.15, t) + 1e-6); zaehler(t, aM, 0, nM, fM, 12); rahmen(t, T.mRahmen, aM);
  const aP = sicht(T.plan + .78, T.plan + 1.15, T.insel - .05, T.insel + .3, t); mit(aP, () => {txt('30. März bis 2. April', 84, 598, 44, 800); txt('7. Mai und 10. bis 14. Mai', 84, 922, 44, 800); const k = u01(T.ein + .02, T.ein + .45, t), d = .03 * Math.sin(Math.PI * u01(T.ein - .12, T.ein + .16, t)); g.save(); g.translate(484, 1266); g.scale(1 - d, 1 - d); flaeche(-400, -52, 800, 104, 52, mixc(RED, WARM, ss(0, .5, k)), 1); rolle('Urlaub einreichen', 0, 16, 48, 800, WARM, 1, k, 'center'); rolle('Eingereicht', 26, 16, 48, 800, BG, k, 0, 'center'); haken(-150, 0, 46, eIO(u01(T.ein + .3, T.ein + .7, t)), BG, 8); g.restore();});
  const aI = sicht(T.insel + .35, T.insel + .85, T.frage - .05, T.frage + .3, t); if (aI > 0) { // zwei Länder
    const f0 = 1 - ss(T.uns - .35, T.uns + .1, t), f1 = ss(T.uns - .35, T.uns + .1, t) + (1 - ss(46.55, 46.95, t)); mit(aI * mix(.55, 1, cl(f0)), () => {flaeche(84, 594, 800, 326, 46, WARM, .045); rand(85, 595, 798, 324, 45, SLATE, .3); txt('Großbritannien', 122, 662, 42, 800); txt('Dezember 2027', 846, 660, 28, 600, SLATE, 1, 'right'); for (let i = 0; i < 5; i++) {const d = AM[`2027-12-${25 + i}`], p = G.insel(d, t); kachel(p, WT[d.wt]);} for (const i of [1, 0]) {const p = G.ersatz(i, t); p.k += .05 * Math.sin(Math.PI * u01(48.3 + i * .12, 48.75 + i * .12, t)); B.schein(p); kachel(p, WT[p.wl]);}});
    BERLIN = mix(.55, 1, cl(f1)); mit(aI * BERLIN, () => {flaeche(84, 954, 800, 326, 46, WARM, .045); rand(85, 955, 798, 324, 45, SLATE, .3); txt('Deutschland', 122, 1022, 42, 800); txt('Dezember 2027', 846, 1020, 28, 600, SLATE, 1, 'right');});} else BERLIN = 1;
  const aF = sicht(T.frage + .20, T.frage + .65, T.genehmigt - .25, T.genehmigt + .05, t); mit(aF, () => [['Nachholen', 'Ersatztag am Montag', 610, T.ja], ['So lassen', 'alles bleibt, wie es ist', 846, T.nein]].forEach(([s, u, y, z], i) => {
    const h = sicht(z - .35, z, z + .85, z + 1.25, t), e = oC(u01(T.frage + .2 + i * .12, T.frage + .8 + i * .12, t)); g.save(); g.translate(0, (1 - e) * 50); flaeche(84, y, 800, 206, 48, WARM, .055 + .06 * h); rand(86, y + 2, 796, 202, 46, mixc(SLATE, WARM, h), .35 + .6 * h, 2 + 2 * h);
    const mx = 166, my = y + 103, p = (x, wd, o) => kachel({...NULL, x, y: my, w: 84, h: 100, r: 22, f: RED, fa: 1, za: 1, zp: 34, zc: WARM, zahl: wd, ...o}); if (i) {p(mx, 'SA', {}); p(mx + 100, 'MO', {fa: 0, ra: .4, zc: SLATE});} else {p(mx, 'SA', {fa: 0, ra: .4, da: 1, zc: SLATE}); p(mx + 100, 'MO', {});}
    txt(s, 348, y + 100, 60, 800); txt(u, 350, y + 152, 34, 600, mixc(SLATE, WARM, .5)); g.restore();})); mit(aF * ss(T.ja + .55, T.ja + .95, t), () => txt('Stimm in den Kommentaren ab', 84, 1142, 48, 800, WARM));
}
let BERLIN = 1;
// ---------- die Hand: ein heller Berührungspunkt ----------
const jp = i => {const q = G.jahr(G.HELD[i]); return [q.x, q.y];}, op = j => [G.reihe((j + 4) % 5, 5, 148), [722, 926][(j + 4) / 5 | 0] + 30], mp = j => {const n = [1, 4, 5, 6, 7, 8][j]; return [G.reihe(n % 6, 6, 121), [722, 926][n / 6 | 0] + 30];};
const HAND = [ // [Zeit, x, y, tippt]
  [[-1.1, 780, 1290, 0], [T.tipp[0], ...jp(0), 1], [T.tipp[1], ...jp(1), 1], [T.tipp[2], ...jp(2), 1], [T.tipp[3], ...jp(3), 1], [T.tipp[3] + .6, 780, 1360, 0]],
  [[T.undo - .7, 760, 1200, 0], [T.undo, 770, 996, 1], [T.undo + .65, 640, 1150, 0]],
  [[T.zurueck - .8, 760, 1220, 0], [T.zurueck, 780, 996, 1], [T.zurueck + .7, 660, 1180, 0]],
  [[T.o[0] - .8, 700, 1250, 0], ...T.o.map((t, j) => [t, ...op(j), 1]), [T.o[3] + .55, 560, 1046, 0]],
  [[T.m[0] - .8, 560, 1250, 0], [T.m[0], ...mp(0), 1], [T.m[1], ...mp(1), 1], [T.m[2] + .0, ...mp(2), 0], [T.m[5], ...mp(5), 0], [T.m[5] + .55, 560, 1046, 0]],
  [[T.ein - .9, 780, 1100, 0], [T.ein, 770, 1272, 1], [T.ein + .7, 830, 1350, 0]],
  [[T.ja - .72, 800, 1240, 0], [T.ja, 740, 730, 0], [T.ja + .75, 740, 730, 0], [T.nein, 740, 966, 0], [T.nein + .8, 740, 966, 0], [T.nein + 1.5, 800, 1240, 0]]];
function hand(t0) {for (const W0 of HAND) {const t = W0 === HAND[0] && t0 > L / 2 ? t0 - L : t0, n = W0.length, a = ss(W0[0][0], W0[0][0] + .35, t) * (1 - ss(W0[n - 1][0] - .35, W0[n - 1][0], t)); if (a <= 0) continue; let i = 0; while (i < n - 2 && t > W0[i + 1][0]) i++; const p = W0[i], q = W0[i + 1], e = eIO(u01(p[0] + (p[3] ? .05 : 0), q[0] - .02, t)), x = mix(p[1], q[1], e), y = mix(p[2], q[2], e), dr = Math.max(0, ...W0.filter(r => r[3]).map(r => Math.exp(-(((t - r[0]) / .055) ** 2))));
  for (const r of W0) if (r[3]) {const u = u01(r[0], r[0] + .5, t); if (u > 0 && u < 1) {g.strokeStyle = rgb(WARM, .6 * (1 - u) ** 1.5); g.lineWidth = mix(5, 1, u); g.beginPath(); g.arc(r[1], r[2], 30 + 58 * oC(u), 0, 7); g.stroke();}}
  g.strokeStyle = rgb(BG, a * .45); g.lineWidth = 9; g.beginPath(); g.arc(x, y, mix(36, 27, dr) + 2, 0, 7); g.stroke(); g.fillStyle = rgb(WARM, a * mix(.34, .52, dr)); g.beginPath(); g.arc(x, y, mix(36, 27, dr), 0, 7); g.fill(); g.strokeStyle = rgb(WARM, a * .75); g.lineWidth = 2.5; g.stroke();}}
// ---------- ein Zeitpunkt ----------
const VORN = d => G.HELD.includes(d);
function male(t) {
  t = ((t % L) + L) % L; welt(t); const dezember = t > T.insel && t < T.jahr, P = []; for (const d of TAGE) {const p = G.pose(d, t); if (p) P.push([p, d]);}
  const F = P.filter(([p, d]) => VORN(d) && (t > T.jahr || t < T.lock[G.HELD.indexOf(d)])), R = P.filter(q => !F.includes(q)); g.save(); if (dezember) {ansichten(t); g.globalAlpha *= BERLIN;} for (const [p] of R) B.schein(p); for (const [p, d] of R) if (p.w <= 24) kachel(p); for (const [p, d] of R) if (p.w > 24) kachel(p, WT[d.wt]); g.restore();
  const tief = Math.max(ss(T.an[0] - .1, T.an[1] + .3, t) * (1 - ss(T.zu + .05, T.zu + .5, t)), sicht(T.meldung + .15, T.meldung + .75, T.zehn - .45, T.zehn - .05, t), sicht(T.jahr, T.jahr + .5, T.weg + .02, T.weg + .55, t)); if (tief > .02) {tmp.clearRect(0, 0, W, H); tmp.filter = `blur(${(7 * tief).toFixed(2)}px)`; tmp.drawImage(g.canvas, 0, 0); tmp.filter = 'none'; g.clearRect(0, 0, W, H); g.save(); g.globalAlpha = 1 - .55 * tief; g.drawImage(tmp.canvas, 0, 0); g.restore();}
  if (!dezember) ansichten(t); meldung1(t); meldung2(t); meldung3(t);
  for (const [p] of F) B.schein(p); for (const [p, d] of F) {kachel(p, WT[d.wt]); const i = G.HELD.indexOf(d), s = ss(0, .12, t - T.tipp[i]) * (1 - ss(T.klaut, T.klaut + .12, t)); if (s > 0) {g.save(); g.translate(p.x, p.y); g.scale(p.k, p.k); rand(-30, -27, 60, 54, 17, WARM, s, 2); g.restore();}} hand(t);
}
const licht = () => [484, 930, .85], Q = new URLSearchParams(location.search), N = +(Q.get('n') || 8), FPS = +(Q.get('fps') || 50);
window.setT = (t, n = N) => {t = ((t % L) + L) % L; B.ausgabe(t, n, male, licht, Math.round(t * 50)); setOv(t);}; window.TOTAL = Math.round(L * FPS); window.renderFrame = f => window.setT(f * L / window.TOTAL); window.T = T; window.LAENGE = L;
const FS = await Promise.all([600, 800].map(q => document.fonts.load(`${q} 48px "Inter Tight"`, 'Aäöüß„123'))); if (FS.some(q => !q.length)) throw new Error('Schrift fehlt'); setT(+(Q.get('t') || 0)); window.ready = true;
if (Q.has('spiel')) {const a = performance.now(), f = () => {setT((performance.now() - a) / 1000 + +(Q.get('t') || 0), 1); requestAnimationFrame(f);}; f();}
