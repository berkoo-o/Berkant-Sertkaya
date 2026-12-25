// Station 2: Bahnübergang. Andreaskreuz mit rotem Blitz, Halbschranken, Läutewerk, Oberleitung, Folienballon mit Lichtbogen, durchrauschender Zug. Sätze blitz und volt (12,71 bis 21,29 s).
// Teile: s2_gleis.js (Gleise, Einschnitt, Oberleitung), s2_dinge.js (Kreuz, Schranke, Ballon, Lichtbogen, Gischt), s2_zug.js (Zug)
import * as THREE from 'three';
import {PI, V, L, mit, gruppe, kiste, zyl, rohr, zug, vorn, add, zw, rnd, saat, ton, haus, laubbaum, nadelbaum, leitpfosten, ROT} from './bau.js';
import {wort, ss, s5, cl} from './zeit.js';
import {G1, YC, FD, viele, lage, bahngrund, aussparen, gummibelag, gleise, oberleitung, fahrdrahtY} from './s2_gleis.js';
import {kreuz, schranke, laeutewerk, schalthaus, signal, ballonBauen, schnurBauen, boegen, hofBauen, gischtBauen, pulsBauen} from './s2_dinge.js';
import {zugBauen, LANG} from './s2_zug.js';
const T = {rot: wort('Bahnübergang'), zu: [wort('Bahnübergang') - .05, wort('dieser') + .12], blitz: wort('Blitz'), leit: wort('Oberleitung'), puls: wort('fünfzehntausend'), bogen: wort('überspringen') + .03, bogenD: .56, zug: 20.55, v: 56, auf: 21.34};
const zugX = t => -5.4 + T.v * (t - T.zug), h1 = n => {n = Math.sin(n * 127.1 + 11.7) * 43758.5453; return n - Math.floor(n);};
// Weiche Bahn durch Stützen [t, x, y, z] ohne Überschwingen
function bahn(W) {const S = W.map((q, i) => [1, 2, 3].map(c => {if (!i || i + 1 === W.length) return 0; const u = (q[c] - W[i - 1][c]) / (q[0] - W[i - 1][0]), v = (W[i + 1][c] - q[c]) / (W[i + 1][0] - q[0]); return u * v <= 0 ? 0 : 2 * u * v / (u + v);})); S[0] = [1, 2, 3].map(c => (W[1][c] - W[0][c]) / (W[1][0] - W[0][0]));
  return t => {if (t <= W[0][0]) return V(...W[0].slice(1)); if (t >= W.at(-1)[0]) return V(...W.at(-1).slice(1)); const i = W.findIndex(q => q[0] > t) - 1, a = W[i], b = W[i + 1], h = b[0] - a[0], u = (t - a[0]) / h; return V(...[0, 1, 2].map(c => (2 * u ** 3 - 3 * u * u + 1) * a[c + 1] + (u ** 3 - 2 * u * u + u) * h * S[i][c] + (3 * u * u - 2 * u ** 3) * b[c + 1] + (u ** 3 - u * u) * h * S[i + 1][c]));};}

function umgebung(o) {
  o.kr = kreuz(4.9, 0, 0, true); o.kl = kreuz(-4.9, .1, 0, false); o.fr = kreuz(-4.9, 2 * YC, PI, false); o.fl = kreuz(4.9, 2 * YC, PI, false); o.b1 = schranke(5.0, 1.62, 0, 4.45); o.b2 = schranke(-5.0, 2 * YC - 1.62, PI, 4.45); o.kl1 = laeutewerk(6.35, 1.1); o.kl2 = laeutewerk(-6.35, 2 * YC - 1.1);
  schalthaus(8.3, 18.0, -.10); signal(-7.6, 15.3, 1.0);
  // altes Bahnwärterhaus mit Gartenzaun
  haus({x: -6.6, y: 22.2, rot: PI / 2 - .02, w: 5.6, t: 5.2, h: 3.2, fh: 2.3, col: '#a8614c', dach: '#59535e', laden: '#4d7a70', an: 1, n: 3}); for (let i = 0; i < 9; i++) kiste('putz', '#d9dcdc', [.07, .02, .78], [-7.0 + i * .22, 17.55, .40], .01, [0, 0, 0], 1); for (const z of [.22, .62]) kiste('putz', '#c5c9ca', [2.1, .03, .05], [-6.1, 17.57, z], .008);
  // Bake vor dem Übergang (ein Streifen = 80 m), Leitpfosten, Weidezaun, Strohballen, Bäume, Büsche
  for (const s of [-1, 1]) mit(L([s * 4.75, -11.2, 0]), () => {for (const q of [-.10, .10]) zyl('metall', '#8b949e', .02, .02, 1.3, [q, .03, .6], [0, 0, 0], 10); mit(L([0, 0, 1.0]), () => {kiste('leucht', '#f6f8fa', [.30, .02, 1.0], [0, 0, 0], .01); zug('leucht', ROT, [[-.15, -.12], [.15, .05], [.15, .19], [-.15, .02]].map(p => [s * p[0], p[1]]), .006, vorn([0, -.0115, 0]), 0, 1);});});
  for (const y of [-15.5, -5.6, 24]) for (const s of [-1, 1]) leitpfosten(s * 4.45, y, 1, false, 0);
  const Z = []; for (let y = -17; y < 1.5; y += 2.3) for (const s of [-1, 1]) Z.push([s * (7.4 + .15 * Math.sin(y)), y]); for (const [x, y] of Z) zyl('putz', '#6d5c4c', .05, .042, 1.2, [x, y, .55], [zw(-.05, .05), zw(-.05, .05), 0], 8); for (const s of [-1, 1]) for (const z of [.45, .78, 1.08]) rohr('metall', '#aab2ba', Z.filter(q => q[0] * s > 0).map(([x, y]) => [x, y, z]), .006, 40, 5);
  for (const [x, y, r] of [[10.4, 23.4, .3], [11.9, 24.2, 1.4], [-11.2, -6.8, .8], [-12.3, -8.4, .1]]) {zyl('putz', '#cbb07a', .72, .72, 1.25, [x, y, .70], [0, PI / 2, r], 32); for (const q of [-.63, .63]) zyl('putz', '#e0c890', .66, .66, .03, [x + q * Math.cos(r), y + q * Math.sin(r), .70], [0, PI / 2, r], 24);}
  laubbaum(-11.6, 1.2, 1.5, '#47683f'); laubbaum(10.9, -3.4, 1.65, '#4d6b3a'); nadelbaum(11.6, 17.1, 1.5, '#35604c'); laubbaum(-12.4, 17.4, 1.45, '#54703d'); nadelbaum(-10.2, -13.2, 1.5, '#2f5646'); laubbaum(9.8, -13.5, 1.4, '#47683f');
  for (let i = 0; i < 26; i++) {const s = rnd() < .5 ? -1 : 1, y = zw(-17, 2.4), x = s * zw(5.6, 12); if (Math.hypot(Math.abs(x) - 6.35, y - 1.1) < .8) continue; for (let j = 0; j < 6; j++) add('laub', new THREE.IcosahedronGeometry(zw(.07, .15), 1), ton(['#3d6a42', '#4d7440', '#35593f'][i % 3], zw(.7, 1.25)), L([x + zw(-.20, .20), y + zw(-.18, .18), zw(.05, .24)], [zw(0, 3), zw(0, 3), 0], [1, 1, .8]));}}
function grasBueschel() {saat(13); const H = [], F = []; for (let i = 0; i < 1500; i++) {const s = rnd() < .5 ? -1 : 1, x = s * (4.0 + Math.pow(rnd(), 1.6) * 5.5), a = rnd() < .62, y = a ? zw(-17, 2.9) : zw(15.7, 25), k = zw(.6, 1.35), h = zw(.7, 1.3); H.push(lage([x, y, -.02], [0, 0, rnd() * 6], [k, k, k * zw(.7, 1.3)])); F.push(new THREE.Color(h * zw(.85, 1.25), h, h * .9));}
  return viele(() => {for (let i = 0; i < 6; i++) {const a = i * 1.05, b = .10 + .05 * (i % 3), z = .20 + .07 * (i % 2), n = new THREE.BufferGeometry(), c = Math.cos(a), s = Math.sin(a), A = [c * .03 - s * .012, s * .03 + c * .012, 0], C = [c * .03 + s * .012, s * .03 - c * .012, 0], S = [c * b, s * b, z]; n.setAttribute('position', new THREE.Float32BufferAttribute([...A, ...C, ...S, ...C, ...A, ...S], 3)); n.setAttribute('normal', new THREE.Float32BufferAttribute(Array.from({length: 6}, () => [c * .3, s * .3, .9]).flat(), 3)); add('laub', n, '#4b7a3c');}}, H, false, F);}

export function bauen(D) {
  const o = {}, w = D.w, altBoden = aussparen(w.boden, D.y0); saat(3); const g = gruppe(() => umgebung(o)); const gras = grasBueschel(); g.add(gras);
  const tief = new THREE.Group(); tief.add(bahngrund(D.y0), gleise(), gummibelag(w.boden, altBoden)); g.add(tief); w.ohneSpiegel.push(tief); g.add(oberleitung());
  // bewegliche Teile
  const zz = zugBauen(w.U, T.v * .0105 / 8); zz.position.y = G1; g.add(zz); const gi = gischtBauen(T.v); g.add(gi); const ba = ballonBauen(), sch = schnurBauen(), bg = new THREE.Group(); sch.position.z = -.36; bg.add(ba.g, sch); g.add(bg);
  const bo = boegen(), hof = hofBauen([.55, .85, 2.0], 2.6), rothof = hofBauen([1.5, .03, .02], 1.7); g.add(bo, hof, rothof); rothof.position.set(4.9, .10, 2.90); const puls = pulsBauen(x => [x, fahrdrahtY(x), FD]); g.add(puls);
  const FN = 80, funken = new THREE.InstancedMesh(new THREE.BoxGeometry(.0062, .0062, 1), new THREE.MeshBasicMaterial({color: '#fff'}), FN); funken.frustumCulled = false; g.add(funken); funken.setColorAt(0, new THREE.Color());
  saat(31); const blatt = viele(() => kiste('laub', '#a8793a', [.085, .055, .004], [0, 0, 0], .002, [0, 0, 0], 1), Array.from({length: 60}, () => lage()), false, Array.from({length: 60}, () => {const h = zw(.6, 1.4); return new THREE.Color(h, h * zw(.6, 1.1), h * .6);})), BL = Array.from({length: 60}, () => [zw(-4.2, 4.4), zw(3.2, 5.3), zw(.25, 1.7), zw(1.5, 5), rnd(), rnd() * 6]); blatt.children[0].frustumCulled = false; g.add(blatt);
  // Lampen: rotes Licht am Zeichen, Lichtbogen, Zugfenster, Schalthaus, Zugscheinwerfer
  const lR = D.lampe({p: [4.9, -.70, 1.85], c: '#ff3420', I: 2.4, d: 6}), lA = D.lampe({p: [.9, 6.7, 5.0], c: '#a9c9ff', I: 700, d: 48, an: 0}), lZ = D.lampe({p: [1.8, 3.0, 1.5], c: '#ffd096', I: 15, d: 15, an: 0}); D.lampe({p: [7.7, 17.2, 2.05], c: '#ffc07a', I: 9, d: 8}); const lS = D.lampe({p: [0, G1, 1.3], z: [12, G1, 0], c: '#fff1d6', I: 420, w: .30, pen: .9, an: 0});
  // Ballon: am Lichtbogen steht er rund 60 cm vor dem Fahrdraht, danach sinkt er schlaff auf die Straße vor der Schranke
  const ZP = V(.62, 6.42, 4.50), ort = bahn([[16.2, -6.0, 4.2, 3.0], [17.4, -2.9, 4.95, 3.68], [18.5, -.72, 5.85, 4.18], [T.bogen, ZP.x, ZP.y, ZP.z], [T.bogen + .30, ZP.x - .03, ZP.y - .05, ZP.z - .05], [20.25, .02, 5.6, 3.65], [20.65, -.20, 4.75, 2.35], [21.0, .55, 4.25, 1.15], [21.3, 1.35, 3.95, .20], [21.4, 1.50, 3.9, .055], [21.9, 1.62, 3.87, .05]]), SPITZE = V(.05, .08, .40);
  const Q = new THREE.Quaternion(), M = new THREE.Matrix4(), EU = new THREE.Euler(), Zp = V(0, 0, 1), WP = V(.98, fahrdrahtY(.98), FD - .008), CF = new THREE.Color(), FA = Array.from({length: FN}, (_, i) => {const a = h1(i) * 2 * PI, s = .4 + 2.6 * h1(i + 50) ** 1.5; return {t0: T.bogen + .04 + .46 * h1(i + 200), amBallon: h1(i + 77) > .6, v: V(Math.cos(a) * s, Math.sin(a) * s * .8 - .2, .2 + 2.0 * h1(i + 90)), d: .45 + .75 * h1(i + 140)};});

  function stelle(t) {
    // Beim Blick hinauf zur Oberleitung (15,6 bis 19,3 s) ist kein Boden im Bild: Schotter, Schwellen, Belag und Gras ausblenden
    const boden = t < 15.6 || t > 19.3; gras.visible = blatt.visible = boden; tief.children.forEach(k => k.visible = boden);
    // Schranken, Lichtzeichen, Läutewerk
    const x = zugX(t), zu = s5(T.zu[0], T.zu[1], t), auf = s5(T.auf, T.auf + .50, t), nachf = t > T.zu[1] ? Math.exp(-(t - T.zu[1]) * 5) * Math.sin((t - T.zu[1]) * 24) * .012 : 0, da = ss(-14, 2, x) * (1 - ss(LANG - 2, LANG + 22, x)), wind = da * (.010 * Math.sin(t * 57) + .006 * Math.sin(t * 91 + 1)), a0 = 1.46 * (1 - zu + auf) + nachf + wind * .7; o.b1.rotation.set(0, a0, wind); o.b2.rotation.set(0, a0, -wind);
    const an = t > T.auf - .12 ? 0 : 1, r = ss(T.rot, T.rot + .06, t) * an, ge = (1 - ss(T.rot - .02, T.rot + .05, t)) * an; for (const k of [o.kr, o.kl, o.fr, o.fl]) {k.rot.glut(.02 + .98 * r); k.gelb.glut(.02 + .98 * ge);} lR.an = r + .5 * ge; lR.farbe.set(r > .5 ? '#ff3420' : '#ffb84a');
    const la = (t < T.auf ? 1 : Math.exp(-(t - T.auf) * 8)) * Math.sin(t * 2 * PI * 4.6); o.kl1.rotation.y = la * .42; o.kl2.rotation.y = -la * .42;
    // Blitz im Kreuz: strahlt genau auf dem Wort auf und bleibt hell
    const b = t - T.blitz, f = b < 0 ? 0 : 1 - Math.exp(-b * 26), nb = b > 0 ? Math.exp(-b * 5.5) : 0; o.kr.blitz.glut(.24 + .70 * f + .55 * f * nb); o.kr.blitz.scale.setScalar(1 + .16 * f * nb * (1 + .3 * Math.cos(b * 26))); rothof.material.uniforms.gr.value = .95 + .30 * f * nb; rothof.material.uniforms.k.value = .22 * f + .75 * f * nb; rothof.visible = f > 0;
    // Strom im Fahrdraht: erste Welle auf „Oberleitung“, danach glüht der Draht; große Welle auf „fünfzehntausend“ mit Lichtschein auf Regen und Hängern
    const p1 = t - T.leit, p2 = t - T.puls, pu = puls.material.uniforms, wx = p2 > -.12 ? 4.7 - 8.5 * p2 : 7.4 - 9 * p1; puls.visible = p1 > 0 && t < T.bogen + T.bogenD + .3; pu.zeit.value = p2; pu.v1.value = 7.4 - 9 * p1; pu.v2.value = p2 > -.12 ? 4.7 - 8.5 * p2 : 99; pu.welle.value = .50 * ss(.4, 1, p1) + .40 * ss(.3, .7, p2); pu.st.value = 1 - ss(T.bogen + .1, T.bogen + T.bogenD + .3, t);
    const ws = p2 > -.12 ? ss(-.12, .02, p2) * (1 - ss(.45, .95, p2)) : .45 * ss(0, .1, p1) * (1 - ss(.45, .9, p1)), wo = [wx + .10, fahrdrahtY(wx + .10), FD];
    // Ballon
    const bp = ort(t), nach = cl((t - T.bogen) / 1.2), wa = (1 - .8 * ss(T.bogen - .25, T.bogen, t)) * (1 - ss(20.8, 21.2, t)), liegt = ss(21.05, 21.4, t); bp.z += .05 * Math.sin(t * 2.3) * wa; bp.x += .04 * Math.sin(t * 1.7) * wa; bg.position.copy(bp); bg.visible = t > 16.1 && t < 24;
    ba.g.rotation.set((-.10 + .10 * Math.sin(t * 1.9) + nach * Math.sin(t * 3.6 + .9)) * (1 - liegt) - (PI / 2 - .03) * liegt, .16 * Math.sin(t * 1.3) * (1 - liegt) + nach * (1 - liegt) * .7 * Math.sin(t * 2.9) + .5 * liegt, (-.25 + .35 * Math.sin(t * .9 + .6) + nach * 1.4) * (1 - liegt));   // liegt = 1: Sternfläche flach auf der Straße
    ba.haut.scale.y = 1 - .72 * ss(T.bogen + .12, T.bogen + .9, t); sch.position.set(0, 0, -.36).applyEuler(ba.g.rotation); const frei = cl((bp.z + sch.position.z - .03) / 1.36); sch.rotation.set(.12 * Math.sin(t * 2.1) * frei - Math.acos(frei) * ss(1, .96, frei), .16 + .14 * Math.sin(t * 1.6), 0);
    // Lichtbogen mit Hof und Licht auf der ganzen Umgebung
    const l = t - T.bogen, brennt = l >= 0 && l < T.bogenD, st = Math.floor(t * 25 + .25), fl = brennt ? (.88 + .10 * Math.sin(l * 43) + .45 * Math.exp(-l * 14)) * (1 - .45 * ss(.22, .27, l) * (1 - ss(.27, .33, l))) * (1 - .65 * ss(T.bogenD - .12, T.bogenD, l)) : 0; bo.visible = brennt; hof.visible = brennt; if (l < 0) {lA.an = .006 * ws; lA.p[0] = wo[0]; lA.p[1] = wo[1] - .55; lA.p[2] = wo[2] - .10; if (ws > .01) {hof.visible = true; hof.position.set(...wo); hof.material.uniforms.gr.value = .8 + .5 * ws; hof.material.uniforms.k.value = .50 * ws;}} else {lA.an = fl; lA.p[0] = .9; lA.p[1] = 6.7; lA.p[2] = 5.0;}
    if (brennt) {const d = V(0, 0, .405).applyEuler(ba.g.rotation).add(bp).sub(WP); bo.position.copy(WP); bo.scale.set(.62, .62, d.length()); const n = st % 10; bo.children.forEach((c, i) => {c.visible = i === n;}); hof.position.copy(WP).addScaledVector(d, .45); bo.quaternion.setFromUnitVectors(Zp, d.normalize()); hof.material.uniforms.gr.value = 1.5 + .5 * fl; hof.material.uniforms.k.value = .9 * fl;}
    const gl = l >= T.bogenD ? Math.exp(-(l - T.bogenD) * 9) : 0; if (gl > .02) {hof.visible = true; hof.position.copy(WP); hof.material.uniforms.gr.value = .35; hof.material.uniforms.k.value = 1.6 * gl;}
    funken.visible = l > 0 && l < 1.9; if (funken.visible) {FA.forEach((q, i) => {const a = t - q.t0; if (a <= 0 || a > q.d) {funken.setMatrixAt(i, M.makeScale(0, 0, 0)); return;} const e = Math.exp(-1.6 * a), k = (1 - e) / 1.6, s = q.amBallon ? ZP.clone().add(SPITZE) : WP.clone(), v = V(q.v.x * e, q.v.y * e, q.v.z * e - 8.8 * a); s.add(V(q.v.x * k, q.v.y * k, q.v.z * k - 4.4 * a * a)); s.z = Math.max(.02, s.z); const len = Math.min(.24, .025 + v.length() * .030); Q.setFromUnitVectors(Zp, v.normalize()); funken.setMatrixAt(i, M.compose(s, Q, V(1, 1, len))); const h = 1 - a / q.d; funken.setColorAt(i, CF.setRGB(9.5 * h + .4, (q.amBallon ? 8 : 5.2) * h * h + .1, (q.amBallon ? 9 : 1.8) * h * h * h));}); funken.instanceMatrix.needsUpdate = true; funken.instanceColor.needsUpdate = true;}
    // Zug, Gischt, Licht, wirbelnde Blätter
    zz.visible = x > -78 && x - LANG < 78; zz.position.x = x; gi.visible = x > -20 && x < 140; const vor = ss(-6, 3, x) * (1 - ss(LANG - 4, LANG + 5, x)); gi.material.uniforms.xz.value = x; gi.material.uniforms.licht.value = vor; lZ.an = vor * (.78 + .22 * Math.sin(x * 4.13)); lS.p[0] = x + .1; lS.z[0] = x + 14; lS.an = ss(-75, -45, x) * (1 - ss(12, 34, x));
    BL.forEach((q, i) => {const a = Math.max(0, t - (T.zug + (q[0] + 5.4) / T.v + .03)), k = 1 - Math.exp(-2.2 * a), z = .022 + (a > 0 ? q[2] * Math.max(0, Math.sin(Math.min(PI, a * (2.2 + q[4])))) * 1.1 : 0), fl = ss(.022, .10, z); M.compose(V(q[0] + q[3] * k, q[1] - .9 * k * q[4] - .2 * k, z), Q.setFromEuler(EU.set(fl * a * (7 + 6 * q[4]), fl * a * 9 * q[4], q[5] + a * 3 * q[4])), V(1, 1, 1)); blatt.children[0].setMatrixAt(i, M);}); blatt.children[0].instanceMatrix.needsUpdate = true;}

  g.userData.pruef = {b1: o.b1, b2: o.b2, zug: zz, ballon: bg};
  return {g, stelle, von: -18, bis: 27, baumfrei: [[-12.5, 12.5, -18, 26], [-22, 22, -1.5, 20], [-32, 32, -5, 23.5], [-64, 64, -11, 29.5]],
    strasse(c) {c.fillStyle = '#f00'; c.fillRect(-4.55, 3.4, 9.1, 11.7); c.fillRect(-3.85, -13.5, 7.7, 16.9); c.fillStyle = '#ff0'; for (const x of [-3.55, 3.55]) c.fillRect(x - .065, -14, .13, 18.6); c.fillRect(-.065, -13.5, .13, 18.1); c.fillRect(.12, -1.55, 3.36, .5); c.fillRect(-.065, 13.9, .13, 6); c.fillRect(-3.48, 2 * YC + 1.05, 3.36, .5); c.fillStyle = '#00f'; for (const y of [[-.55, 3.3], [15.6, 3.4]]) {c.fillRect(4.0, y[0], 2.1, y[1]); c.fillRect(-6.1, y[0], 2.1, y[1]);} c.fillRect(6.6, 16.0, 2.4, 2.4);},
    kamera: [
      [12.60, 1.9, -1.0, 2.7, -6, 7, 8.4, 13, .02, {dx: 1.6, dz: -.4, E: 2.4, abend: .35}],
      [13.45, 2.9, .2, 2.85, -9, 4, 6.0, 10, .02, {dx: -.5, dz: -.9, E: 2.2, abend: .45}],
      [14.12, 4.6, 0, 2.88, -11, -2, 2.6, 5.6, .014, {dx: -1.8, dz: -1.5, E: 1.5, kegel: .22, abend: .7}],
      [14.36, 4.74, 0, 2.95, -11.5, -3, 2.04, 5.0, .011, {E: .95, kegel: .28}],
      [14.92, 4.83, .1, 2.98, -12, -4, 1.92, 4.8, .009, {E: .85, kegel: .30}],
      [15.45, 5.2, 6.4, 5.10, -12, -15, 2.7, 8.2, .012, {E: 2.0, kegel: .24, dx: -1.5}],
      [16.35, 4.6, 6.9, 5.28, -18, -16, 2.4, 7.8, .018, {E: 2.2, kegel: .26, dx: -.2}],
      [17.6, 3.0, 6.9, 5.27, -21, -15, 2.25, 7.8, .02, {E: 2.2, kegel: .24}],
      [T.bogen - .1, .86, 6.9, 4.78, -25, -13, 2.75, 8.0, .02],
      [T.bogen + .12, .84, 6.9, 4.77, -25, -12.8, 2.85, 8.05, .02],
      [T.bogen + .50, .9, 6.7, 4.02, -19, -5, 5.0, 9.2, .02],
      [20.65, 1.5, 6.2, 2.8, -9, 1, 6.0, 10, .02, {E: 1.6, abend: .4}],
      [21.52, 1.8, 6.5, 2.2, -6, 6, 7.6, 12, .02, {E: 2.6, abend: .4}]],
    ereignisse: [{t: 12.4, bis: T.auf, art: 'läutewerk', x: .5, staerke: .5}, {t: T.zu[0], bis: T.zu[1], art: 'schranke senkt', x: .3, staerke: .5}, {t: T.blitz, art: 'aufleuchten', x: 0, staerke: 1}, {t: T.leit, bis: T.puls, art: 'brummen', x: 0, staerke: .35}, {t: T.puls, bis: T.bogen, art: 'brummen Stromstoß', x: .1, staerke: .7}, {t: T.bogen, bis: T.bogen + T.bogenD, art: 'lichtbogen', x: 0, staerke: 1}, {t: T.bogen + T.bogenD, bis: 20.7, art: 'funken', x: 0, staerke: .4}, {t: 20.2, bis: 21.8, art: 'zug', x: 0, staerke: 1}, {t: T.auf, bis: T.auf + .55, art: 'schranke öffnet', x: .3, staerke: .4}]};
}
