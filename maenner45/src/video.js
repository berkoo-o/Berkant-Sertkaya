// „Was wäre, wenn nur Männer ab 45 gewählt hätten?“: 100 gezeichnete Wähler, zwei Regler, sieben Balken, eine Schere. Jedes Bild entsteht nur aus t (setT / renderFrame).
import {W, H, BG, IVORY, SLATE, TINTE, rgb, mixc, cl, mix, ss, u01, eSchub, eIO, eWeg, eFlug, eAus, stoss, zuf, g, rr, text, breite, trog, helle, sprite, SW, SH, belichte} from './basis.js';
import {L, T} from './zeit.js'; import {P, E, STUFEN, STIMME, wort} from './daten.js'; import {setOv} from './ov.js';
const arg = new URLSearchParams(location.search), WEISS = [255, 255, 255], HELL = [[255, 250, 240], [206, 200, 190]], MATT = [[62, 77, 99], [44, 56, 74]], SONST = [[112, 124, 142], [84, 94, 110]];
const TON = i => i > 6 ? SONST : [mixc(P[i].h, WEISS, i ? .16 : .72), i ? P[i].h : mixc(P[i].h, WEISS, .34)];

// ---------- Aufstellungen: B groß (Hook, zwei von drei), S klein mit Balken, Q vier Felder, M Männer ab 45 ----------
const b = .34, X0 = 84, TY = 540, TH = 60, FY = 612, R = 17; // b = Anteil der Wähler unter 45
const PIT = (912 - 16) / 18, SP = (750 - 16) / 26;
const FELD = {B: [84, 912, 752, 84 + 8 + 6 * PIT], S: [246, 750, 290, 246 + 8 + 9 * SP], Q: [84, 912, 752, 396], M: [84, 846, 236, 84]}; // x, Breite, Höhe, Schnitt bei 45
const PLAN = [['B', -9, -8], ['S', ...T.klein], ['Q', ...T.gross], ['M', ...T.detail], ['B', ...T.zurueck], ['Q', ...T.frage], ['B', ...T.anfang]];
const lage = (t, v = 0) => {let i = 0; while (i < PLAN.length - 1 && t >= PLAN[i + 1][1]) i++; const [n, a, e] = PLAN[i], o = i ? PLAN[i - 1][0] : n; return [o, n, eIO(u01(a + v * .22, e - (1 - v) * .10, t))];};
const gew = (t, n) => {const [o, m, k] = lage(t); return (o === n ? 1 - k : 0) + (m === n ? k : 0);};
const feldmass = t => {const [o, n, k] = lage(t); return FELD[o].map((v, i) => mix(v, FELD[n][i], k));};
const uX = (u, F) => u < b ? mix(F[0], F[3], u / b) : mix(F[3], F[0] + F[1], (u - b) / (1 - b));
const B1 = b + 12 / 32 * (1 - b), B2 = b + 22 / 32 * (1 - b);
const WAHL = [ // Auswahl: Beginn, Ende, Alter von, bis, Geschlecht von, bis (0 Frauen … 1 Männer)
  [-9, -8, 0, 1, 0, 1], [...T.frauen, 0, 1, .5, 1], [...T.jung, b, 1, .5, 1], [...T.unter45, 0, b, .5, 1], [...T.zuFrauen, 0, b, 0, .5], [...T.ab45, b, 1, 0, .5], [T.gross[0], T.gross[0] + .9, 0, 1, 0, 1],
  [...T.nurwir, b, 1, .5, 1], [...T.stufe1, b, B1, .5, 1], [...T.stufe3, B2, 1, .5, 1], [...T.zweidrittel, b, 1, 0, 1], [T.frage[0], T.frage[0] + .9, 0, 1, 0, 1]];
function auswahl(t, feder = 0) {
  let i = 0; while (i < WAHL.length - 1 && t >= WAHL[i + 1][0]) i++;
  const w = WAHL[i], o = WAHL[Math.max(0, i - 1)], k = eSchub(u01(w[0], w[1], t));
  return [2, 3, 4, 5].map(j => mix(o[j], w[j], k) + (feder && o[j] !== w[j] ? feder * Math.sign(w[j] - o[j]) * stoss(t - w[1] + .05, 4, 12) : 0));
}

// ---------- 100 Wähler ----------
const LEUTE = [];
for (const m of [0, 1]) for (const alt of [0, 1]) {
  const gr = (m ? 'm' : 'w') + (alt ? 2 : 1), n = alt ? (m ? 32 : 34) : 17;
  for (let i = 0; i < n; i++) {
    const r = zuf(LEUTE.length), s = 1 + (zuf(LEUTE.length, 2) - .5) * .045, c3 = i / 3 | 0, z3 = alt && !m && i === 33 ? 1 : i % 3, q = i >> 1, z2 = i % 2;
    const x45 = FELD.B[3], sx = FELD.S[3], spt = alt ? (996 - 8 - sx) / (n / 2) : SP;
    const typ = `${m ? 'm' : 'w'}${alt ? (i / n > .667 ? 4 : 3) : i < 3 ? 1 : 2}`, qx = alt ? 402 : 84, qb = alt ? 594 : 306, qp = (qb - 26) / Math.ceil(n / 2), qy = m ? 967 : 556;
    const reihe = [...Array(n).keys()].filter(j => (alt && !m && j === 33 ? 1 : j % 3) === z3).length, bb = alt ? 996 - 8 - x45 : x45 - 92, cr = alt && !m && i === 33 ? 11 : c3;
    const pos = {
      B: [(alt ? x45 : 92) + (cr + .5) * bb / reihe, FY + 6 + (m ? 376 : 0) + z3 * 124 + 118, 2.02],
      S: [(alt ? sx : 254) + (q + .5) * spt, FY + 73 + (m ? 145 : 0) + z2 * 66, 1.13],
      Q: [qx + 13 + (q + .5) * qp, qy + 306 + z2 * 77, 1.26]};
    pos.M = m && alt ? [84 + (q + .5) * 846 / 16, FY + 113 + z2 * 110, 1.72] : pos.Q;
    LEUTE.push({m, alt, gr, i, r, s, typ, pos, u: alt ? b + (1 - b) * (i + .5) / n : b * (i + .5) / n, v: (m ? .5 : 0) + .5 * (z3 + .5) / 3, st: STIMME[gr][i], da: m && alt ? 1 : 0});
  }
}
for (const l of LEUTE) { // Schaltzeiten: wann liegt die Figur im hellen Bereich?
  l.ev = [[-9, 1]]; let an = 1;
  for (let t = 0; t < L; t += .01) {const [a, e, o, u] = auswahl(t), k = l.u > a - .002 && l.u < e + .002 && l.v > o - .002 && l.v < u + .002 ? 1 : 0; if (k !== an) {l.ev.push([t, k]); an = k;}}
}
const licht = (l, t) => {let i = l.ev.length - 1; while (i && l.ev[i][0] > t) i--; const [z, an] = l.ev[i]; return i ? [an, t - z] : [1, 9];};

// Farben der Figuren: n neutral, v eigene Stimme, s stärkste Partei der Gruppe
const FUEHRT = {w1: 4, w2: 0, m1: 1, m2: 0}, FLUG = []; // FLUG: Stimmen fliegen in die Balken [Figur, Partei, los]
const FARBE = LEUTE.map(l => {
  const f = [[-9, 'v'], [2.46 + .26 * l.u, 'n']], z = l.r, i = l.st, flug = (t, d) => {const lo = t + d * z; f.push([lo, 'v']); if (i < 7) FLUG.push([l, i, lo]);};
  if (l.gr === 'm2') {const los = [T.drei[0], T.drei[1], T.drei[2], T.drei[3], ...T.unter, T.drei[1]]; flug(los[i] - .50, .20); f.push([T.leer, 'n']);}
  if (l.gr === 'm1') {flug(T.afd - .52, .26); f.push([T.zuFrauen[0], 'n']);}
  if (l.gr === 'w1') {flug(T.linke - .44, .22); f.push([T.ab45[0], 'n']);}
  if (l.gr === 'w2') {flug(T.union - .40, .22); f.push([T.gross[0], 'n']);}
  const k = ['w1', 'w2', 'm1', 'm2'].indexOf(l.gr);
  f.push([T.sieger[k] + .22 * l.u, 's'], [T.nurwir[0] + .1, 'n']);
  if (l.gr === 'm2') f.push([T.teilen + .5 * (l.u - b), 'v']);
  f.push([T.zurueck[0], 'n'], [T.alleSieger + .3 * l.u, 's'], [T.anfang[0] - .1, 'v']);
  return f;
});
const tonvon = (l, a) => a === 'n' ? [HELL, 'hell'] : a === 'v' ? [TON(l.st), 'p' + l.st] : [TON(FUEHRT[l.gr]), 'p' + FUEHRT[l.gr]];
function ort(l, t) {
  const [o, n, k] = lage(t, .85 * l.u + .15 * l.r), A = l.pos[o], N = l.pos[n];
  return [mix(A[0], N[0], k), mix(A[1], N[1], k), mix(A[2], N[2], k), (o === 'M' ? l.da : 1) * (1 - k) + (n === 'M' ? l.da : 1) * k];
}
function male1(c, l, farbe, name, a, x, y, s, dreh = 0) {
  if (a <= .004) return; const q = s * l.s / 3; c.save(); c.globalAlpha *= a; c.translate(x, y); if (dreh) c.rotate(dreh); c.scale(l.r > .5 ? -q : q, q);
  c.drawImage(sprite(l.typ, farbe, name), -SW / 2, -SH + 8); c.restore();
}

function feld(t) {
  const c = g, F = feldmass(t), [fx, fw, fh] = F, [a0, a1, g0, g1] = auswahl(t, .006), wQ = gew(t, 'Q'), wM = gew(t, 'M');
  const kx = uX(cl(a0), F), kr = uX(cl(a1), F), ky = FY + fh * cl(mix(g0, 0, wM)), kb = FY + fh * cl(g1);
  if (wQ < .99) {
    c.save(); c.globalAlpha *= 1 - ss(0, .6, wQ); trog(c, fx, FY, fw, fh, R);
    let rast = 0; for (const w of WAHL) rast = Math.max(rast, Math.exp(-((t - w[1] + .02) ** 2) / .007));
    const x = kx, y = ky, w = kr - kx, h = kb - ky, q = c.createLinearGradient(0, y, 0, y + h);
    q.addColorStop(0, rgb(IVORY, .15 + .07 * rast)); q.addColorStop(1, rgb(IVORY, .07 + .05 * rast)); c.fillStyle = q; rr(c, x, y, w, h, R); c.fill();
    c.strokeStyle = rgb(IVORY, .5 + .4 * rast); c.lineWidth = 2.5; rr(c, x + 1.25, y + 1.25, w - 2.5, h - 2.5, R - 1); c.stroke();
    // Lichtkante läuft mit der Bewegung
    const p = auswahl(t + .01), m = auswahl(t - .01), d = p.map((v, i) => (v - m[i]) / .02); c.save(); rr(c, fx, FY, fw, fh, R); c.clip();
    for (const [i, xk] of [[0, kx], [1, kr]]) {
      const s = ss(.03, .4, Math.abs(d[i])); if (s < .01) continue; const z = c.createLinearGradient(xk - 80, 0, xk + 80, 0);
      z.addColorStop(0, rgb(IVORY, 0)); z.addColorStop(.5, rgb(IVORY, .5 * s)); z.addColorStop(1, rgb(IVORY, 0)); c.fillStyle = z; c.fillRect(xk - 80, ky, 160, kb - ky);
    }
    for (const [i, yk] of [[2, ky], [3, kb]]) {
      const s = ss(.03, .35, Math.abs(d[i])) * (1 - wM); if (s < .01) continue; const z = c.createLinearGradient(0, yk - 90, 0, yk + 70);
      z.addColorStop(0, rgb(IVORY, 0)); z.addColorStop(.55, rgb(IVORY, .46 * s)); z.addColorStop(1, rgb(IVORY, 0)); c.fillStyle = z; c.fillRect(kx, yk - 90, kr - kx, 160);
    }
    c.restore(); c.restore();
  }
  felder(t);
  LEUTE.forEach((l, n) => {
    const [x, y, s, da] = ort(l, t); if (da < .004) return;
    const [an, u] = licht(l, t), gr = s / 2.02, f = FARBE[n]; let i = f.length - 1; while (i && f[i][0] > t) i--;
    const k = i ? cl((t - f[i][0]) / .28) : 1, neu = tonvon(l, f[i][1]), alt = i ? tonvon(l, f[i - 1][1]) : neu;
    c.save(); c.globalAlpha *= da;
    const hell = (a, dy, w) => {if (k < 1) male1(c, l, ...alt, a, x, y + dy, s, w); male1(c, l, ...neu, a * k, x, y + dy, s, w);};
    if (an) {
      const q = eAus(u / .34); if (q < 1) male1(c, l, MATT, 'matt', 1 - q, x, y, s);
      hell(q, (t > T.welle - .3 && t < T.welle + 1.3 ? -13 * Math.exp(-(((t - T.welle - .75 * (l.u - b)) / .10) ** 2)) : 0) + (1 - q) * 12 * gr + (f[i][1] === 'v' ? -6 * Math.exp(-(((t - f[i][0] - .05) / .08) ** 2)) : 0), 0);
    } else { // helle Gestalt fällt heraus, der Umriss bleibt matt stehen
      male1(c, l, MATT, 'matt', cl(u / .2), x, y, s); const q = cl(u / .55); if (q < 1) hell((1 - q) ** 1.5, 74 * q * q * gr, (l.r - .5) * .5 * q * q);
    }
    c.restore();
  });
}

// ---------- Vier Felder: Frauen/Männer, unter/ab 45 ----------
const FELDER = [['w1', 84, 306, 556, 'Frauen unter 45'], ['w2', 402, 594, 556, 'Frauen ab 45'], ['m1', 84, 306, 967, 'Männer unter 45'], ['m2', 402, 594, 967, 'Männer ab 45']];
function felder(t) {
  const c = g, wQ = gew(t, 'Q'); if (wQ < .01) return; const raus = t > T.nurwir[0] && t < T.detail[1], zweite = t > 50, sicht = ss(.35, 1, wQ);
  FELDER.forEach(([k, x, w, y, name], i) => {
    const t0 = zweite ? T.alleSieger + .10 * i : T.sieger[i], e = eAus((t - t0) / .45), p = P[FUEHRT[k]], silber = !FUEHRT[k], fl = silber ? mixc(p.h, WEISS, .42) : p.h, schrift = ss(.8, 1, wQ), aus = raus && k !== 'm2' ? 1 - ss(T.nurwir[0], T.nurwir[0] + .5, t) : 1, blitz = Math.exp(-(((t - t0 - .12) / .16) ** 2));
    c.save(); c.globalAlpha *= sicht * aus; trog(c, x, y, w, 399, R);
    const q = c.createLinearGradient(0, y, 0, y + 399); q.addColorStop(0, rgb(fl, (silber ? .50 : .46) * e + .26 * blitz)); q.addColorStop(1, rgb(fl, (silber ? .17 : .12) * e)); c.fillStyle = q; rr(c, x, y, w, 399, R); c.fill();
    c.strokeStyle = rgb(mixc(SLATE, mixc(p.h, WEISS, silber ? .7 : .25), e), .4 + .55 * e); c.lineWidth = 2.5; rr(c, x + 1.25, y + 1.25, w - 2.5, 396.5, R - 1); c.stroke();
    c.globalAlpha *= schrift; text(c, name, x + 22, y + 48, 600, 33, rgb(IVORY, .95));
    c.save(); c.beginPath(); c.rect(x, y + 60, w, 180); c.clip(); const z = wort(E[k][FUEHRT[k]]), by = y + 143 + (1 - e) * 60; c.globalAlpha *= e;
    text(c, z, x + 20, by, 800, 88, rgb(IVORY), 'left', -.03); text(c, '%', x + 20 + breite(z, 800, 88, -.03) + 8, by, 800, 48, rgb(IVORY)); text(c, p.n, x + 22, y + 194 + (1 - e) * 60, 800, 44, rgb(mixc(p.h, WEISS, silber ? .85 : .55))); c.restore();
    c.restore();
  });
}

// ---------- Regler ----------
const AXA = [[18, 0], [25, .34 * 1.7 / 8.8], [35, .34 * 5 / 8.8], [45, b]];
const alterBei = u => {for (let i = 1; i < 4; i++) if (u <= AXA[i][1] || i === 3) {const [a, x] = AXA[i - 1], [e, y] = AXA[i]; return mix(a, e, cl((u - x) / (y - x)));}};
function regler(t) {
  const c = g, F = feldmass(t), [fx, fw, fh, x45] = F, [a0, a1, g0, g1] = auswahl(t, .006), wQ = gew(t, 'Q'), wM = gew(t, 'M'), wS = gew(t, 'S');
  const kx = uX(cl(a0), F), kr = uX(cl(a1), F), lauf = t < 9 || t > T.zurueck[0] + .1, wx = Math.min(45, Math.round(alterBei(cl(a0, 0, b)))), sicht = 1 - ss(0, .45, wQ);
  if (sicht > .004) {
    c.save(); c.globalAlpha *= sicht; trog(c, fx, TY, fw, TH, R); helle(c, kx, TY, kr - kx, TH, R); const zahl = `${LEUTE.filter(l => licht(l, t)[0]).length} von 100`;
    const worte = innen => {
      const f = innen ? rgb(TINTE) : rgb(SLATE, .85), o = c.globalAlpha;
      if (wM < 1) {
        c.globalAlpha = o * (1 - ss(0, .5, wM)); const gr = innen ? 800 : 600;
        if (lauf) {
          if (!innen) text(c, 'unter 45', (fx + x45) / 2, TY + 43, 600, 36, f, 'center');
          else {text(c, `ab ${wx}`, kx + 38, TY + 43.5, 800, 38, f, 'left', -.01); text(c, zahl, kr - 22, TY + 43.5, 600, 36, rgb(TINTE, .72 * ss(345, 400, kr - kx)), 'right');}
        } else {
          text(c, 'unter 45', (fx + x45) / 2, TY + 43, gr, 36, f, 'center'); text(c, 'ab 45', x45 + 38, TY + 43.5, gr, 38, f, 'left', -.01);
          const da = ss(b - .012, b - .001, a0) * ss(fx + fw - 12, fx + fw - 1, kr); if (innen && da > 0) text(c, zahl, fx + fw - 22, TY + 43.5, 600, 36, rgb(TINTE, .72 * da), 'right');
        }
      }
      if (wM > 0) {
        const k = t < 50 ? ss(T.teilen + .06, T.teilen + .26, t) : 1, vor = t < 50 ? 1 - ss(T.teilen - .10, T.teilen + .06, t) : 0; c.globalAlpha = o * ss(.5, 1, wM);
        if (vor > 0 && innen) {const h = c.globalAlpha; c.globalAlpha = h * vor; text(c, 'ab 45', fx + 38, TY + 43.5, 800, 38, f, 'left', -.01); text(c, zahl, fx + fw - 22, TY + 43.5, 600, 36, rgb(TINTE, .72), 'right'); c.globalAlpha = h;}
        c.globalAlpha *= k; [['45 bis 59', 3], ['60 bis 69', 8.5], ['ab 70', 13.5]].forEach(([s, q]) => text(c, s, fx + fw * q / 16, TY + 43, innen ? 800 : 600, 36, f, 'center'));
        c.fillStyle = innen ? rgb(TINTE, .3) : rgb(SLATE, .35); for (const q of [6, 11]) c.fillRect(fx + fw * q / 16 - 1, TY + 14, 2, TH - 28);
      }
      c.globalAlpha = o;
    };
    c.save(); c.beginPath(); c.rect(fx, TY, kx - fx, TH); c.rect(kr, TY, fx + fw - kr, TH); c.clip(); worte(false); c.restore();
    c.save(); rr(c, kx, TY, kr - kx, TH, R); c.clip(); worte(true); if (lauf) {c.fillStyle = rgb(TINTE, .38); for (const q of [14, 21]) {rr(c, kx + q, TY + 17, 3, TH - 34, 1.5); c.fill();}} c.restore(); c.restore();
  }
  if (wS > .01) { // Geschlecht: gleiche Bauart, senkrecht neben den Reihen
    c.save(); c.globalAlpha *= ss(.45, 1, wS); const bx0 = mix(24, 84, eAus(wS)), y0 = FY + fh * cl(g0), y1 = FY + fh * cl(g1);
    text(c, 'Alter', bx0, TY + 43, 600, 36, rgb(mixc(SLATE, IVORY, .45))); trog(c, bx0, FY, 150, fh, R); helle(c, bx0, y0, 150, y1 - y0, R);
    const worte = (f, wt) => {text(c, 'Frauen', bx0 + 75, FY + fh * .25 + 13, wt, 36, f, 'center'); text(c, 'Männer', bx0 + 75, FY + fh * .75 + 13, wt, 36, f, 'center');};
    c.save(); c.beginPath(); c.rect(bx0, FY, 150, y0 - FY); c.rect(bx0, y1, 150, FY + fh - y1); c.clip(); worte(rgb(SLATE, .85), 600); c.restore();
    c.save(); rr(c, bx0, y0, 150, y1 - y0, R); c.clip(); worte(rgb(TINTE), 800); c.restore(); c.restore();
  }
}

// ---------- Balken ----------
const S = 8.7, BASIS = 1304, BW = 92, BP = 115, BX = i => X0 + i * BP, DAU = 1.0, BE = 866;
const REIHE = P.map((p, i) => [ // Bewegungen je Partei: Beginn, Dauer, Ziel
  [i < 4 ? T.drei[i] : T.unter[i - 4], i < 4 ? .92 : .72, E.m2[i]], [T.leer + .03 * i, .55, 0], [T.afd + (i === 1 ? 0 : .10 + .03 * i), DAU, E.m1[i]],
  [T.zuFrauen[0] + .03 * i, .55, 0], [T.linke + .04 * i, DAU, E.w1[i]], [T.ab45[0] + .03 * i, .50, 0], [T.union + .03 * i, DAU, E.w2[i]], [T.gross[0] + .02 * i - .06, .5, 0]]);
function stand(i, t) {
  const r = REIHE[i]; let j = r.length - 1; while (j >= 0 && r[j][0] > t) j--; if (j < 0) return [0, 0, 0, 0];
  const v0 = j ? r[j - 1][2] : 0, u = u01(r[j][0], r[j][0] + r[j][1], t); return [mix(v0, r[j][2], eIO(u)), v0, r[j][2], u];
}
const VORN = [[T.drei[0] + .5, T.drei[1] - .1, 0], [T.afd + .3, T.zuFrauen[0], 1], [T.linke + .5, T.ab45[0], 4], [T.union + .4, T.gross[0], 0]];
const vorn = t => {for (const [a, e, i] of VORN) if (t > a && t < e) return [i, ss(a, a + .4, t) * (1 - ss(e - .3, e, t))]; return [0, 0];};
const marke = (i, t) => i > 4 ? 0 : eAus((t - REIHE[i][0][0] - .5) / .4) * (1 - ss(T.leer, T.leer + .3, t)); // Marke „alle Wähler zusammen“, nur in der ersten Gruppe und nur, wo man den Unterschied sieht
function balken(t) {
  if (t < T.klein[0] || t > T.gross[1]) return;
  const c = g, da = ss(T.klein[0], T.klein[0] + .5, t) * (1 - ss(T.gross[0] + .08, T.gross[0] + .42, t)), [vi, vk] = vorn(t); c.save(); c.globalAlpha *= da;
  P.forEach((p, i) => {
    const [v] = stand(i, t), x = BX(i), h = v * S, y = BASIS - h, a = E.alle[i] * S, zk = i === vi ? 0 : .42 * vk, mk = marke(i, t); if (h < .5) return;
    if (h < a - .5 && mk > 0) {c.fillStyle = rgb(p.h, .16 * mk); c.fillRect(x, BASIS - a, BW, a - h + 6);} // Abstand zum echten Ergebnis
    c.save(); c.shadowColor = 'rgba(0,3,9,.6)'; c.shadowBlur = 30; c.shadowOffsetX = 8; c.shadowOffsetY = 6;
    const q = c.createLinearGradient(0, BASIS - 34 * S, 0, BASIS), f = mixc(p.h, BG, zk), d = mixc(p.d, BG, zk); q.addColorStop(0, rgb(mixc(f, WEISS, .06))); q.addColorStop(1, rgb(d)); c.fillStyle = q; rr(c, x, y, BW, h, [6, 6, 0, 0]); c.fill(); c.restore();
    c.save(); rr(c, x, y, BW, h, [6, 6, 0, 0]); c.clip(); const z = c.createRadialGradient(x, y, 0, x, y, 260);
    z.addColorStop(0, rgb(WEISS, .20 + .14 * (i === vi ? vk : 0))); z.addColorStop(.5, 'rgba(255,255,255,.05)'); z.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = z; c.fillRect(x, y, BW, h);
    c.fillStyle = rgb(mixc(f, WEISS, .55), .95); c.fillRect(x, y, BW, 3); c.fillStyle = rgb(mixc(f, WEISS, .4), .42); c.fillRect(x, y, 1.5, h); c.restore();
  });
  const ax = eWeg(u01(T.einwurf[1] - .34, T.einwurf[1] + .5, t)), xm = 475; const sh = mix(13, 2.5, eAus(ax * 2.2)), sx = mix(xm - 140, X0, ax), sw = mix(280, BE - X0, ax), off = 1 - ss(0, .5, ax); // Schlitz der Urne wird zur Grundlinie
  c.fillStyle = off > .01 ? rgb(mixc(mixc(SLATE, IVORY, .3), [3, 6, 11], off), mix(.8, .98, off)) : rgb(mixc(SLATE, IVORY, .3), .8); rr(c, sx, BASIS - (sh - 2.5) * .5, sw, sh, sh / 2); c.fill(); if (off > .01) {c.strokeStyle = rgb(IVORY, .62 * off); c.lineWidth = 2; rr(c, sx - 1, BASIS - (sh - 2.5) * .5 - 1, sw + 2, sh + 2, sh / 2 + 1); c.stroke();}
  const y5 = BASIS - 5 * S, l5 = ss(T.unter[0] - .3, T.unter[0] + .2, t), hv = ss(T.fuenf[0], T.fuenf[0] + .25, t) * (1 - ss(T.fuenf[1], T.fuenf[1] + .5, t));
  if (l5 > 0) {
    c.save(); c.shadowColor = 'rgba(0,3,9,.7)'; c.shadowBlur = 5; c.strokeStyle = rgb(IVORY, l5 * (.8 + .2 * hv)); c.lineWidth = 2.5 + 2 * hv; c.setLineDash([11, 8]);
    c.beginPath(); c.moveTo(X0, y5); c.lineTo(mix(X0, BE + 12, eWeg(u01(T.unter[0] - .3, T.unter[0] + .6, t))), y5); c.stroke(); c.restore(); text(c, '5 %', BE + 22, y5 + 10, 600, 30, rgb(IVORY, l5 * .95));
  }
  P.forEach((p, i) => {
    const k = marke(i, t); if (k <= 0) return; const y = BASIS - E.alle[i] * S, w = (BW + 14) * k;
    c.save(); c.shadowColor = 'rgba(0,3,9,.75)'; c.shadowBlur = 7; c.shadowOffsetY = 2; c.fillStyle = rgb(IVORY, k); rr(c, BX(i) + BW / 2 - w / 2, y - 2, w, 4, 2); c.fill(); c.restore();
  });
  stimmen(t);
  P.forEach((p, i) => { // Zahl und Name
    const [v, v0, v1, u] = stand(i, t), cx = BX(i) + BW / 2, by = BASIS - Math.max(v, E.alle[i] * marke(i, t)) * S - 17, k = eIO(cl((u - .26) / .5)), zk = i === vi ? 0 : .4 * vk, f = rgb(IVORY, 1 - zk), na = ss(T.klein[1] - .3, T.klein[1] + .2, t);
    const zahl = (s, dy, a = 1) => {const px = s.includes(',') ? 45 : 56, w1 = breite(s, 800, px, -.03), w2 = breite('%', 800, 27), x = cx - (w1 + 4 + w2) / 2; c.save(); c.globalAlpha *= a; text(c, s, x, by + dy, 800, px, f, 'left', -.03); text(c, '%', x + w1 + 4, by + dy, 800, 27, f); c.restore();}; // unter 5 Prozent mit Nachkommastelle, deshalb kleiner
    c.save(); c.beginPath(); c.rect(cx - 60, by - 47, 120, 54); c.clip(); if (k < 1 && v0) zahl(wort(v0), -k * 60, v1 ? 1 : 1 - cl(u * 3)); if (k > 0 && v1) zahl(wort(v1), (1 - k) * 60); c.restore();
    text(c, p.n, cx, BASIS + 44, i === vi && vk > .5 ? 800 : 600, 34, rgb(IVORY, .94 * na * (1 - zk)), 'center');
  });
  const lt = 'alle Wähler zusammen', lw = breite(lt, 600, 34), le = ss(T.drei[0] + .7, T.drei[0] + 1.1, t) * (1 - ss(T.leer, T.leer + .3, t)); // Legende der Vergleichslinie
  if (le > 0) {text(c, lt, BE, 956, 600, 34, rgb(IVORY, .85 * le), 'right'); c.fillStyle = rgb(IVORY, le); rr(c, BE - lw - 62, 942, 46, 4, 2); c.fill();}
  const fr = ss(T.unter45[0] - .5, T.unter45[0] - .1, t) * (1 - ss(T.afd - .30, T.afd - .02, t)); // offene Frage: Wer lag vorn?
  if (fr > 0) {const p = 1 + .035 * Math.sin((t - T.unter45[0]) * 4.2); c.save(); c.globalAlpha *= fr; c.translate(475, 1132); c.scale(p, p); text(c, '?', 0, 92, 800, 260, rgb(IVORY, .55), 'center'); c.restore();}
  c.restore();
}
function stimmen(t) {
  const c = g;
  for (const [l, i, los] of FLUG) {
    const u = (t - los - .05) / .74; if (u <= 0 || u >= 1.16) continue;
    const [x0, yf, s] = ort(l, t), y0 = yf - 32 * s, x3 = BX(i) + BW / 2 + (l.r - .5) * BW * .6, y3 = BASIS - stand(i, t)[0] * S + 6, h = Math.max(60, (y3 - y0) * .45);
    const pkt = k => {const m = 1 - k; return [m ** 3 * x0 + 3 * m * m * k * x0 + 3 * m * k * k * x3 + k ** 3 * x3, m ** 3 * y0 + 3 * m * m * k * (y0 + h) + 3 * m * k * k * (y3 - h) + k ** 3 * y3];};
    const kopf = eFlug(Math.min(u, 1)), sw = eFlug(cl(u - .2)), col = mixc(P[i].h, WEISS, .3), al = ss(0, .08, u) * (1 - ss(1, 1.14, u)); c.lineCap = 'round';
    for (let j = 0; j < 12; j++) {const a = pkt(mix(sw, kopf, j / 12)), e = pkt(mix(sw, kopf, (j + 1) / 12)); c.strokeStyle = rgb(col, al * .62 * ((j + 1) / 12) ** 1.5); c.lineWidth = 1.5 + 8 * j / 12; c.beginPath(); c.moveTo(...a); c.lineTo(...e); c.stroke();}
    if (u < 1) {const [x, y] = pkt(kopf); c.fillStyle = rgb(col, al); c.beginPath(); c.arc(x, y, 5, 0, 7); c.fill();}
  }
}

// ---------- Stimmzettel ----------
const WER = LEUTE.find(l => l.gr === 'm2' && l.i === 13);
function zettel(t) {
  const [a, e] = T.zettel, [f, h] = T.einwurf; if (t < a || t > h) return;
  const c = g, k = eIO(u01(a, e, t)), x0 = WER.pos.B[0], y0 = WER.pos.B[1] - 60, q = u01(f, h, t), w = q * q * (3 - 2 * q), fall = q ** 2.2;
  const x = mix(mix(x0, 540, k), 475, w), y = mix(mix(y0, 962, k), BASIS + 150, fall), s = mix(mix(.04, 1, k), .34, eWeg(cl(q * 1.25))), d = mix(mix(-.35, -.022, k), 0, w) + .004 * Math.sin(t * 1.1) * k;
  const PW = 640, PH = 790, l = -PW / 2, o = -PH / 2;
  c.save(); if (q > .4) {c.beginPath(); c.rect(0, 0, W, BASIS); c.clip();} c.globalAlpha = cl((t - a) / .12); c.translate(x, y); c.rotate(d); c.scale(s, s);
  c.shadowColor = 'rgba(0,2,8,.7)'; c.shadowBlur = 60 * s; c.shadowOffsetY = 22 * s; const z = c.createLinearGradient(l, o, -l, -o); z.addColorStop(0, '#faf8f3'); z.addColorStop(1, '#e4e0d6'); c.fillStyle = z; rr(c, l, o, PW, PH, 5); c.fill(); c.shadowColor = 'transparent';
  const ink = '#20242b', grau = 'rgba(32,36,43,.20)', m = eWeg(u01(...T.marke, t)), n = eWeg(u01(...T.datum, t));
  c.fillStyle = 'rgba(224,30,43,.17)'; c.fillRect(l + 34, o + 32, 572 * m, 96); c.fillStyle = '#E01E2B'; c.fillRect(l + 34, o + 128, 572 * m, 6); // Unterscheidungsaufdruck
  text(c, 'D.', l + 46, o + 74, 800, 34, ink); text(c, 'männlich, divers oder ohne Angabe,', l + 92, o + 72, 600, 29, ink); text(c, 'geboren 1966 bis 1980', l + 92, o + 112, 800, 32, ink);
  text(c, 'Stimmzettel', l + 40, o + 214, 800, 62, ink, 'left', -.01); c.fillStyle = 'rgba(224,30,43,.15)'; c.fillRect(l + 34, o + 266, 340 * n, 40);
  text(c, 'für die Wahl zum Deutschen Bundestag', l + 41, o + 256, 600, 28, ink); text(c, 'am 23. Februar 2025', l + 41, o + 296, 800, 32, ink);
  for (const [sp, farbe, kopfz] of [[0, '#20242b', 'Erststimme'], [1, '#1d4f8c', 'Zweitstimme']]) {
    const sx = l + 40 + sp * 290; text(c, kopfz, sx, o + 356, 800, 29, farbe); c.fillStyle = farbe; c.fillRect(sx, o + 368, 270, 3);
    for (let r = 0; r < 7; r++) {
      const ry = o + 402 + r * 52; c.fillStyle = grau; rr(c, sx, ry - 10, 26, 18, 4); c.fill(); rr(c, sx + 40, ry - 13, 96 + 60 * zuf(r, sp + 5), 11, 5); c.fill(); rr(c, sx + 40, ry + 4, 70 + 50 * zuf(r, sp + 9), 8, 4); c.fill();
      c.strokeStyle = farbe; c.lineWidth = 3; c.beginPath(); c.arc(sx + 246, ry, 16, 0, 7); c.stroke();
    }
  }
  const kr = (cx, r, t0) => {
    const p = u01(t0, t0 + .16, t), v = u01(t0 + .24, t0 + .40, t), ry = o + 402 + r * 52; c.strokeStyle = '#2b3f8f'; c.lineCap = 'round'; c.lineWidth = 5.5;
    if (p > 0) {c.beginPath(); c.moveTo(cx - 15, ry - 14); c.lineTo(cx - 15 + 30 * p, ry - 14 + 29 * p); c.stroke();}
    if (v > 0) {c.beginPath(); c.moveTo(cx + 16, ry - 16); c.lineTo(cx + 16 - 32 * v, ry - 16 + 31 * v); c.stroke();}
  };
  kr(l + 286, 4, T.kreuz - .6); kr(l + 576, 2, T.kreuz); text(c, 'Muster', l + 40, o + 772, 600, 22, 'rgba(32,36,43,.6)'); c.restore();
}
const dunst = t => 1 - .84 * ss(T.zettel[0] + .15, T.zettel[1], t) * (1 - ss(T.einwurf[0] - .1, T.einwurf[1], t)); // alles andere tritt hinter den Zettel zurück

// ---------- Schere: Männer ab 45 nach Altersstufen ----------
const SX = [243, 533, 752], SB = 1328, SS = 9.2, sy = v => SB - v * SS, SAEULE = {Union: 170, AfD: 316}, SW2 = 122; // erst zwei Säulen nebeneinander, daraus werden zwei Punkte, daraus zwei Linien
function schere(t) {
  if (t < T.stufe1[0] - .3 || t > T.zurueck[0] + .5) return;
  const c = g, da = ss(T.stufe1[0] - .2, T.stufe1[0] + .4, t) * (1 - ss(T.zurueck[0] - .10, T.zurueck[0] + .25, t)); c.save(); c.globalAlpha *= da;
  const F = feldmass(t), [a0, a1] = auswahl(t), kx = uX(cl(a0), F), kr = uX(cl(a1), F), y0 = FY + F[2] + 12, z = c.createLinearGradient(0, y0, 0, SB);
  z.addColorStop(0, rgb(IVORY, .10)); z.addColorStop(1, rgb(IVORY, .02)); c.fillStyle = z; c.fillRect(kx, y0, kr - kx, SB - y0); // Lichtspalt unter der gewählten Altersstufe
  c.fillStyle = rgb(IVORY, .7); c.fillRect(84, SB, 846, 2.5);
  const zu = eIO(u01(T.schere[0] - .12, T.schere[0] + .42, t)), lauf = eWeg(u01(T.schere[0] + .22, T.schere[1], t)) * 2, neben = ss(T.schere[0] + .2, T.schere[0] + .7, t);
  // „beide bei rund dreißig“: gestrichelte Linie läuft aus den Säulen in die offene Spalte „ab 70“
  const dl = eWeg(u01(T.dreissig, T.dreissig + .8, t)), da30 = 1 - ss(T.schere[0], T.schere[0] + .35, t);
  if (dl > 0 && da30 > 0) {
    c.save(); c.globalAlpha *= da30; c.strokeStyle = rgb(IVORY, .8); c.lineWidth = 3; c.setLineDash([4, 12]); c.lineCap = 'round'; c.beginPath(); c.moveTo(400, sy(30)); c.lineTo(mix(400, 735, dl), sy(30)); c.stroke(); c.setLineDash([]);
    const f = eAus((t - T.dreissig - .62) / .35); if (f > 0) {c.globalAlpha *= f; text(c, '?', 800, sy(30) + 50 + (1 - f) * 20, 800, 140, rgb(IVORY), 'center');} c.restore();
  }
  for (const [n, dick, a] of [['SPD', 5, .62 * neben], ['Grüne', 5, .62 * neben], ['Union', 11, 1], ['AfD', 11, 1]]) {
    const p = P.find(q => q.n === n), v = STUFEN[n], haupt = dick > 6, col = mixc(p.h, WEISS, n === 'Union' ? .42 : .12), pop = haupt ? eIO(u01(...(n === 'AfD' ? [T.punkte[0] - .30, T.punkte[0] + .55] : [T.punkte[1] - .30, T.punkte[1] + .55]), t)) : 1; if (a <= 0 || pop <= 0) continue;
    if (haupt && zu < 1) { // Säule, die am Ende zum Punkt zusammenläuft
      const h = v[0] * SS * pop, xm = mix(SAEULE[n], SX[0], zu), w = mix(SW2, 26, zu), oben = SB - h, unten = mix(SB, oben + 26, zu), r = mix(6, 13, zu), q = c.createLinearGradient(0, sy(34), 0, SB);
      c.save(); c.shadowColor = 'rgba(0,3,9,.6)'; c.shadowBlur = 30 * (1 - zu); q.addColorStop(0, rgb(mixc(p.h, WEISS, mix(.06, n === 'Union' ? .42 : .12, zu)))); q.addColorStop(1, rgb(mixc(p.d, col, zu))); c.fillStyle = q; rr(c, xm - w / 2, oben - 13 * zu, w, unten - oben, [r, r, r * zu, r * zu]); c.fill(); c.shadowColor = 'transparent';
      c.globalAlpha *= 1 - ss(0, .3, zu); c.fillStyle = rgb(mixc(p.h, WEISS, .55), .95); c.fillRect(xm - w / 2, oben, w, 3); if (pop > .3) text(c, n, xm, SB - 20, 800, 34, rgb(IVORY, ss(.3, .7, pop)), 'center');
      const s = wort(v[0]), k = ss(.35, .85, pop), w1 = breite(s, 800, 76, -.03), wp = breite('%', 800, 38), x = xm - (w1 + 5 + wp) / 2; c.globalAlpha *= k; text(c, s, x, oben - 20, 800, 76, rgb(IVORY), 'left', -.03); text(c, '%', x + w1 + 5, oben - 20, 800, 38, rgb(IVORY)); c.restore();
    }
    const pts = [[SX[0], sy(v[0])]]; for (let i = 1; i < 3; i++) {const k = cl(lauf - i + 1); if (k > 0) pts.push([mix(SX[i - 1], SX[i], k), mix(sy(v[i - 1]), sy(v[i]), k)]);}
    c.save(); c.globalAlpha *= a; c.lineCap = c.lineJoin = 'round'; if (haupt) {c.shadowColor = rgb(p.h, .7); c.shadowBlur = 26;}
    c.strokeStyle = rgb(col); c.lineWidth = dick; c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); if (pts.length > 1) c.stroke(); c.shadowColor = 'transparent';
    for (let i = 0; i < 3; i++) {
      const k = i ? cl((lauf - i + .04) * (i === 2 ? 25 : 9)) : haupt ? ss(.75, 1, zu) : 1; if (k <= 0) continue; const r = (haupt ? 14 : 8) * k;
      c.fillStyle = rgb(col); c.beginPath(); c.arc(SX[i], sy(v[i]), r, 0, 7); c.fill(); c.fillStyle = rgb(BG); c.beginPath(); c.arc(SX[i], sy(v[i]), r * .46, 0, 7); c.fill();
    }
    c.restore();
    if (haupt) schild(t, n, p, v, ss(.55, 1, zu)); else {const k = ss(1.8, 2, lauf); if (k > 0) text(c, `${n} ${wort(v[2])} %`, SX[2] + 26, sy(v[2]) + (n === 'SPD' ? 6 : 24), 600, 32, rgb(mixc(p.h, WEISS, .45), k));}
  }
  c.restore();
}
function schild(t, n, p, v, da) { // links Name und Zahl am Anfang der Linie (Union oben, AfD unten, wie die Linien laufen), rechts die Zahl am Ende
  const c = g, r = n === 'AfD' ? -1 : 1, ende = eAus((t - T.enden[n === 'Union' ? 0 : 1]) / .36), fs = rgb(IVORY), fn = rgb(mixc(p.h, WEISS, .5));
  if (da > 0) {const s = wort(v[0]), nb = breite(n, 800, 34), w1 = breite(s, 800, 58, -.03), y = r > 0 ? sy(30) - 34 : sy(30) + 78; c.save(); c.globalAlpha *= da; text(c, n, 104, y, 800, 34, fn); text(c, s, 104 + nb + 13, y, 800, 58, fs, 'left', -.03); text(c, '%', 104 + nb + 13 + w1 + 5, y, 800, 30, fs); c.restore();}
  if (ende > 0) {const s = wort(v[2]), x = SX[2] + 26 - (1 - ende) * 18, y = sy(v[2]) + (r < 0 ? 36 : 29), w1 = breite(s, 800, 80, -.03); c.save(); c.globalAlpha *= ende; text(c, s, x, y, 800, 80, fs, 'left', -.03); text(c, '%', x + w1 + 5, y, 800, 40, fs); text(c, n, x, y - 70, 800, 38, fn); c.restore();}
}

function male(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H); const d = dunst(t); g.save(); g.globalAlpha = d; feld(t); g.globalAlpha = d; regler(t); g.restore(); balken(t); schere(t); zettel(t);
  const [a0, a1, g0, g1] = auswahl(t), F = feldmass(t); return [uX((a0 + a1) / 2, F), FY + F[2] * (g0 + g1) / 2, .9];
}
const OFFEN = .010, N = +(arg.get('n') || 12), FPS = +(arg.get('fps') || 50), um = t => ((t % L) + L) % L; // Belichtungszeit 180° bei 50 Bildern/s
window.setT = (t, n = N) => {t = um(t); belichte(n, i => male(um(t + (n > 1 ? ((i + .5) / n - .5) * OFFEN : 0))), Math.round(t * 50) % 97 + 1); setOv(t);};
window.TOTAL = Math.round(L * FPS); window.renderFrame = f => window.setT(f * L / window.TOTAL); window.T = T; window.LAENGE = L;
const FS = await Promise.all([600, 800].map(q => document.fonts.load(`${q} 48px "Inter Tight"`, 'Aäöüß„123'))); if (FS.some(q => !q.length)) throw new Error('Schrift fehlt');
setT(+(arg.get('t') || 0)); window.ready = true;
if (arg.has('spiel')) {const a = performance.now(), f = () => {setT((performance.now() - a) / 1000 + +(arg.get('t') || 0), 1); requestAnimationFrame(f);}; f();}
