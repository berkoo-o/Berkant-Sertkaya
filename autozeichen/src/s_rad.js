// Station Vorderrad links (Sätze ms, reicht, alpine, dot): Fahrt vom Heck an der linken Seite entlang, M+S im Streiflicht, Pulverschnee, Licht aus, Alpine-Symbol, DOT-Nummer mit 1024.
// Gruppe rollt mit dem Auto (amAuto), alle Maße und Kamerastützen in Automaßen. Rollwinkel aus rollen.js, das Rad selbst aus rad.js. Der Scheinwerfer (w.lichtort) ist Weltmaß und läuft mit dem Auto mit.
import * as THREE from 'three'; import {rad} from './rad.js'; import {B, E, im, cl, ss, s5} from './zeit.js'; import {rollgrad, wagenY, ZUG} from './rollen.js'; import {EIS, LICHT} from './fahrt.js';
const PI = Math.PI, G = PI / 180, NABE = [-.765, 1.29, .318], X = -.868, Y = 1.29;
const T = {m: im('ms', 'M'), schnee: im('ms', 'Schnee'), punkt: im('ms', 'Punkt'), reicht: im('reicht', 'reicht'), okt: im('reicht', 'Oktober'), nicht: im('reicht', 'nicht'), berg: im('alpine', 'Berg'), flocke: im('alpine', 'Schneeflocke'), dot: im('dot', 'D-O-T-Nummer'), steht: im('dot', 'steht'), alter: im('dot', 'Alter'), zehn: im('dot', 'Zehn'), vier: im('dot', 'vierundzwanzig'), woche: im('dot', 'zehnte'), jahr: im('dot', 'zweitausendvierundzwanzig')};
// weicher Schlag: steigt auf dem Wort in 0,16 s an und klingt in 0,6 s wieder ab · rampe = bleibt oben
const schlag = (t0, t, rauf = .16, halten = .10, ab = .60) => s5(t0 - .03, t0 + rauf, t) * (1 - s5(t0 + rauf + halten, t0 + rauf + halten + ab, t)), rampe = (t0, t, d = .22) => s5(t0 - .03, t0 + d, t), kerbe = (x, m, b) => Math.exp(-(((x - m) / b) ** 2));
const heckLicht = await import('./s_heck.js').then(m => m.lichtort, () => null), RADLICHT = [-2.35, -2.10, 1.05];

// ---------- Kamera ----------
// Die ersten vier Stützen gehören zu den letzten zwei von s_heck.js: eine gleichmäßige Fahrt am Auto entlang (nur zusammen ändern)
const A = E('balken'), MS = [X, Y];
export const kamera = [
  [A + .80, -.66, -1.20, .70, -48, 9, 2.0, 3.2, .008, {E: 3.0, kegel: .40}],
  [A + 1.25, -.84, .15, .63, -64, 8.6, 1.95, 3.2, .008, {E: 3.3, kegel: .42}],
  [A + 1.70, X, 1.05, .575, -74, 7.2, .95, 1.8, .0068, {E: 3.4, kegel: .37}],
  [T.m + .16, ...MS, .5605, -78, 6.2, .362, 1.04, .0060, {E: 3.5, kegel: .34}],
  [T.schnee, ...MS, .5610, -79, 6.6, .356, 1.03, .0060, {E: 3.5, kegel: .34}],
  [T.punkt, ...MS, .5620, -76, 6.4, .347, 1.01, .0060, {E: 3.5, kegel: .34}],
  [T.nicht - .06, ...MS, .5650, -67.5, 6.0, .298, .93, .0058, {E: 3.5, kegel: .34}],
  [T.nicht + .34, ...MS, .5650, -67.2, 6.0, .295, .925, .0058, {E: 1.7, kegel: .33, blau: .86}],
  [T.berg - .10, ...MS, .5585, -74.5, 5.6, .258, .90, .0055, {E: 3.6, kegel: .33}],
  [E('alpine') + .10, ...MS, .5585, -76.5, 5.6, .250, .88, .0055, {E: 3.6, kegel: .33}],
  // auf „DOT-Nummer“ steht die ganze Nummer samt Feld 1024 im sichtbaren Bereich und unter der Folgen-Blase, erst danach geht es an das Feld heran
  [T.dot + .06, X, Y, .5930, -79, 6.2, .352, 1.04, .0062, {E: 3.5, kegel: .35}],
  [T.steht + .02, X, Y, .5925, -79.5, 6.2, .348, 1.03, .0062, {E: 3.5, kegel: .35}],
  [T.alter + .12, X, Y - .001, .5840, -79.5, 6.0, .286, .95, .0058, {E: 3.5, kegel: .34}],
  [T.zehn + .16, X, Y - .004, .5680, -80, 5.2, .212, .84, .0050, {E: 3.6, kegel: .34}],
  [E('dot') - .80, X, Y - .004, .5685, -78, 5.6, .200, .82, .0050, {E: 3.6, kegel: .34}]];

export function bauen({w}) {
  const g = new THREE.Group(), W = rad({links: true}), nabe = new THREE.Group(); nabe.position.set(...NABE); nabe.add(W.g); g.add(nabe); const pulver = rieseln(); g.add(pulver.g);
  function stelle(t) {
    const u = t >= LICHT.um ? 0 : t, a = rollgrad(t); W.dreh.rotation.x = -a * G;
    // Pulverschnee
    W.schnee(.34); W.oben(cl((u - T.schnee - .06) / 1.62)); pulver.stelle(u);
    // M+S: glimmt ruhig, leuchtet auf „M“ auf; das Ende verteilt sich über den Satz: auf „reicht“ zuckt es wie eine müde Lampe, auf „Oktober“ fällt es auf halbe Kraft, auf „nicht“ geht es aus
    const aus = s5(T.nicht, T.nicht + .30, u), k_ = u - T.reicht, muede = k_ > 0 && k_ < .34 ? 1 - .88 * Math.max(kerbe(k_, .055, .045), .8 * kerbe(k_, .20, .05)) : 1, halb = 1 - .81 * s5(T.okt, T.okt + .26, u); W.glanz('ms', (.46 + .20 * rampe(T.m, u) + .72 * schlag(T.m, u) + .22 * s5(T.punkt, B('reicht'), u)) * muede * halb * (1 - aus));
    // Alpine-Symbol: dunkel, bis es auf „Berg“ oben steht; auf „Schneeflocke“ glitzert die Flocke
    const be = rampe(T.berg, u, .26), nach = 1 - .75 * s5(ZUG.nummer[0] + .1, ZUG.nummer[1], u), fl = schlag(T.flocke, u, .18, .55, .60); W.glanz('berg', (.22 * ss(ZUG.berg[0], ZUG.berg[1], u) + 1.10 * be + .65 * schlag(T.berg, u)) * nach); W.glanz('flocke', (.22 * ss(ZUG.berg[0], ZUG.berg[1], u) + 1.10 * be + .30 * schlag(T.berg, u) + 1.0 * fl) * nach); W.glitzern(fl, u);
    // DOT-Nummer und ovales Feld
    const da = s5(E('alpine') + .3, T.dot, u), z1 = rampe(T.zehn, u), v1 = rampe(T.vier, u), wo = rampe(T.woche, u), ja = rampe(T.jahr, u), wort = s5(T.zehn - .5, T.zehn, u); W.glanz('dot', .85 * da * (1 - .62 * wort)); W.glanz('oval', .62 * da);
    W.glanz('zehn', da * (.60 - .10 * z1) + 1.0 * z1 * (1 - .78 * v1 + .78 * wo) + .75 * (schlag(T.zehn, u) + schlag(T.woche, u))); W.glanz('vierundzwanzig', da * (.60 - .22 * z1) + 1.12 * v1 * (1 - .78 * wo + .78 * ja) + .75 * (schlag(T.vier, u) + schlag(T.jahr, u)));
    // unser Scheinwerfer: gleitet vom Heck zum Rad, streicht nach „Punkt“ einmal ruhig über Flanke und Felge und ist vor „Oktober“ zurück, zum Schluss geht er an die Kamera zurück
    w.spiegeln = !(t > T.m && t < E('dot') - .82);
    if (t > E('balken') + .13 && t < EIS.um) {const k = s5(E('balken') + .13, T.m - .4, t), y = wagenY(t), wisch = s5(T.punkt - .05, B('reicht') + .16, t) * (1 - s5(B('reicht') + .18, T.okt + .12, t)), l = (heckLicht ? heckLicht(t) : [-.50, -2.80, 1.14]).map((q, i) => q + (RADLICHT[i] + [-.25, 1.9, .35][i] * wisch - q) * k); w.lichtort = [l[0], l[1] + y, l[2], 1 - s5(E('dot') - .82, EIS.voll - .42, t)];}
  }
  const rolle = (z, k) => ({station: 'rad', t: z[0] + .25, bis: z[1] - .15, art: 'rollt', staerke: k}), ziffer = (t, k = 1) => ({station: 'rad', t, art: 'ziffer', staerke: k});
  const ereignisse = [{station: 'rad', t: T.m, art: 'lichtakzent', staerke: .7}, {station: 'rad', t: T.schnee, bis: T.schnee + 1.6, art: 'schnee', staerke: 1}, {station: 'rad', t: T.reicht, bis: T.reicht + .34, art: 'ms_flackert', staerke: .5}, {station: 'rad', t: T.okt, art: 'ms_halb', staerke: .5}, {station: 'rad', t: T.nicht, art: 'ms_aus', staerke: 1}, rolle(ZUG.berg, 1), {station: 'rad', t: T.berg, art: 'berg', staerke: 1}, rolle(ZUG.nummer, .8), rolle(ZUG.dot, .9), ziffer(T.zehn), ziffer(T.vier), ziffer(T.woche, .7)];
  return {g, stelle, kamera, ereignisse, amAuto: true, W};
}

// Pulverschnee: wird von außen links ins Radhaus geweht und legt sich auf Lauffläche und Schulter; ein kleiner Teil zieht neben der Schrift an der Flanke vorbei. Jedes Korn hat eine feste Bahn (vom Landepunkt rückwärts gerechnet), das Bild hängt nur von t ab.
function rieseln() {
  let sd = 4711; const z = () => (sd = sd * 16807 % 2147483647) / 2147483647, g = new THREE.Group(), N = 1500, R = .318, OBEN = .378, KO = [];
  for (let i = 0; i < N; i++) {const q = (z() + z() + z()) / 3, th = (q - .5) * 2 * 47 * G, vorbei = Math.abs(th) > 21 * G && z() < .20, x = vorbei ? -.876 - .024 * z() : -.772 - .094 * Math.pow(z(), .62), t1 = T.schnee + .10 + 1.70 * Math.pow(z(), 1.25), r = .00036 + .0011 * Math.pow(z(), 3), v = .13 + .15 * z(), y = NABE[1] + Math.sin(th) * R, unten = vorbei ? NABE[2] + Math.cos(th) * R - .10 : NABE[2] + Math.cos(th) * R + .002; KO.push({x, y, unten, vorbei, t1, r, v, d: (NABE[2] + Math.cos(th) * OBEN - unten) / v, wx: vorbei ? .02 : .10 + .12 * z(), wy: .10 + .16 * z(), f: 5 + 6 * z(), a: z() * 6, b: z() * 6});}
  const m = new THREE.MeshStandardMaterial({color: '#eef3fb', roughness: .85, metalness: 0, envMapIntensity: .8, emissive: '#aebbd0', emissiveIntensity: .10}), o = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), m, N); o.frustumCulled = false; o.castShadow = false; o.receiveShadow = true; g.add(o);
  // aufgewirbelter Staub: weiche Schwaden, die mit dem Wind über den Reifen ziehen
  const c = document.createElement('canvas'); c.width = c.height = 64; const k = c.getContext('2d'), v = k.createRadialGradient(32, 32, 0, 32, 32, 32); v.addColorStop(0, 'rgba(255,255,255,1)'); v.addColorStop(.3, 'rgba(255,255,255,.55)'); v.addColorStop(.65, 'rgba(255,255,255,.14)'); v.addColorStop(1, 'rgba(255,255,255,0)'); k.fillStyle = v; k.fillRect(0, 0, 64, 64); const tx = new THREE.CanvasTexture(c), ST = Array.from({length: 90}, () => {const s = new THREE.Sprite(new THREE.SpriteMaterial({map: tx, color: '#c3cfe4', transparent: true, depthWrite: false, opacity: 0})), th = (z() - .5) * 2 * 38 * G; g.add(s); return {s, th, x: -.80 - .09 * z(), t0: T.schnee - .12 + 1.55 * Math.pow(z(), 1.1), b: .055 + .060 * z(), h: .020 + .035 * z(), d: .75 + .55 * z(), w: .035 + .05 * z(), k: .6 + .4 * z()};});
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), e = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3();
  return {g, stelle(t) {g.visible = t > T.schnee - .75 && t < T.schnee + 3.0; if (!g.visible) return;
    KO.forEach((p, i) => {const u = p.t1 - t, da = p.d - u; let s = 0; if (da > 0) s = ss(0, .10, da) * (u > 0 ? (p.vorbei ? ss(0, .12, u) : 1) : p.vorbei ? 0 : 1 - ss(.02, .30, -u)); const f = Math.max(0, u); P.set(p.x - p.wx * f, p.y + p.wy * f + .0022 * Math.sin(p.f * f + p.a) * Math.min(1, f * 8), p.unten + p.v * f); Q.setFromEuler(e.set(p.a + f * 5, p.b + f * 4, 0)); S.setScalar(s > 0 ? p.r * s : 1e-9); M.compose(P, Q, S); o.setMatrixAt(i, M);}); o.instanceMatrix.needsUpdate = true;
    for (const p of ST) {const u = (t - p.t0) / p.d, q = cl(u), op = u > 0 && u < 1 ? ss(0, .30, q) * (1 - ss(.35, 1, q)) : 0; p.s.visible = op > 0; if (op > 0) {p.s.material.opacity = .11 * op * p.k; p.s.position.set(p.x + .03 * (q - .5), NABE[1] + Math.sin(p.th) * .34 + p.w * (.6 - q), NABE[2] + Math.cos(p.th) * (R + p.h * (1.35 - .75 * q))); p.s.scale.setScalar(p.b * (.8 + .9 * q));}}}};
}
