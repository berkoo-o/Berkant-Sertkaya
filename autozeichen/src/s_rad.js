// Station Vorderrad links (Sätze ms, reicht, alpine, dot): Fahrt vom Heck an der linken Seite entlang, M+S im Streiflicht, Pulverschnee, Licht aus, Alpine-Symbol, DOT-Nummer mit 1024.
// Gruppe rollt mit dem Auto (amAuto), alle Maße und Kamerastützen in Automaßen. Rollwinkel aus rollen.js, das Rad selbst aus rad.js. Der Scheinwerfer (w.lichtort) ist Weltmaß und läuft mit dem Auto mit.
import * as THREE from 'three'; import {rad} from './rad.js'; import {B, E, im, cl, ss, s5} from './zeit.js'; import {rollgrad, wagenY, ZUG} from './rollen.js'; import {EIS, LICHT} from './fahrt.js';
const PI = Math.PI, G = PI / 180, NABE = [-.765, 1.29, .318], X = -.868, Y = 1.29;
const T = {m: im('ms', 'M'), schnee: im('ms', 'Schnee'), nicht: im('reicht', 'nicht'), berg: im('alpine', 'Berg'), flocke: im('alpine', 'Schneeflocke'), dot: im('dot', 'D-O-T-Nummer'), alter: im('dot', 'Alter'), zehn: im('dot', 'Zehn'), vier: im('dot', 'vierundzwanzig'), woche: im('dot', 'Woche'), jahr: im('dot', 'zweitausendvierundzwanzig')};
// weicher Schlag: steigt auf dem Wort in 0,16 s an und klingt in 0,6 s wieder ab · rampe = bleibt oben
const schlag = (t0, t, rauf = .16, halten = .10, ab = .60) => s5(t0 - .03, t0 + rauf, t) * (1 - s5(t0 + rauf + halten, t0 + rauf + halten + ab, t)), rampe = (t0, t, d = .22) => s5(t0 - .03, t0 + d, t);
const heckLicht = await import('./s_heck.js').then(m => m.lichtort, () => null), RADLICHT = [-2.35, -2.10, 1.05];

export function bauen({w}) {
  const g = new THREE.Group(), W = rad({links: true}), nabe = new THREE.Group(); nabe.position.set(...NABE); nabe.add(W.g); g.add(nabe); const pulver = rieseln(); g.add(pulver.g);
  function stelle(t) {
    const u = t >= LICHT.um ? 0 : t, a = rollgrad(t); W.dreh.rotation.x = -a * G;
    // Pulverschnee
    W.schnee(.34); W.oben(s5(T.schnee + .02, T.schnee + 1.75, u)); pulver.stelle(u);
    // M+S: glimmt ruhig, leuchtet auf „M“ auf, verliert auf „nicht“ sein Licht
    const aus = s5(T.nicht, T.nicht + .30, u); W.glanz('ms', (.46 + .20 * rampe(T.m, u) + .72 * schlag(T.m, u)) * (1 - aus));
    // Alpine-Symbol: dunkel, bis es auf „Berg“ oben steht; auf „Schneeflocke“ glitzert die Flocke
    const be = rampe(T.berg, u, .26), nach = 1 - .75 * s5(ZUG.nummer[0] + .1, ZUG.nummer[1], u), fl = schlag(T.flocke, u, .18, .55, .60); W.glanz('berg', (.22 * ss(ZUG.berg[0], ZUG.berg[1], u) + 1.10 * be + .65 * schlag(T.berg, u)) * nach); W.glanz('flocke', (.22 * ss(ZUG.berg[0], ZUG.berg[1], u) + 1.10 * be + .30 * schlag(T.berg, u) + 1.0 * fl) * nach); W.glitzern(fl, u);
    // DOT-Nummer und ovales Feld
    const da = s5(E('alpine') + .3, T.dot, u), z1 = rampe(T.zehn, u), v1 = rampe(T.vier, u), wo = rampe(T.woche, u), ja = rampe(T.jahr, u), wort = s5(T.zehn - .5, T.zehn, u); W.glanz('dot', .85 * da * (1 - .62 * wort)); W.glanz('oval', .62 * da);
    W.glanz('zehn', da * (.60 - .10 * z1) + 1.0 * z1 * (1 - .78 * v1 + .78 * wo) + .75 * (schlag(T.zehn, u) + schlag(T.woche, u))); W.glanz('vierundzwanzig', da * (.60 - .22 * z1) + 1.12 * v1 * (1 - .78 * wo + .78 * ja) + .75 * (schlag(T.vier, u) + schlag(T.jahr, u)));
    // unser Scheinwerfer: gleitet vom Heck zum Rad, streicht auf „reicht“ einmal über die Flanke, zum Schluss geht er an die Kamera zurück
    w.spiegeln = !(t > T.m && t < E('dot') - .92);
    if (t > E('balken') + .13 && t < EIS.um) {const k = s5(E('balken') + .13, T.m - .4, t), y = wagenY(t), wisch = s5(B('reicht') - .1, B('reicht') + 1.0, t) * (1 - s5(B('reicht') + 1.1, T.nicht + .1, t)), l = (heckLicht ? heckLicht(t) : [-.50, -2.80, 1.14]).map((q, i) => q + (RADLICHT[i] + [-.25, 1.9, .35][i] * wisch - q) * k); w.lichtort = [l[0], l[1] + y, l[2], 1 - s5(E('dot') - .92, EIS.voll - .42, t)];}
  }
  const kamera = [
    [E('balken') + .68, -.62, -1.80, .72, -38, 9, .98, 1.55, .006, {E: 3.0, kegel: .40}],
    [E('balken') + 1.06, -.84, -.40, .64, -62, 9, 1.26, 2.02, .008, {E: 3.3, kegel: .42}],
    [im('ms', 'Reifen') + .02, X, 1.10, .572, -75, 7.2, .62, 1.38, .007, {E: 3.4, kegel: .36}],
    [T.m - .05, X, Y, .5605, -78, 6.2, .348, 1.02, .0060, {E: 3.5, kegel: .34}],
    [T.schnee, X, Y, .5610, -79, 6.6, .338, 1.00, .0060, {E: 3.5, kegel: .34}],
    [T.nicht - .06, X, Y, .5615, -68, 6.0, .322, .97, .0060, {E: 3.5, kegel: .34}],
    [T.nicht + .34, X, Y, .5615, -67.8, 6.0, .321, .968, .0060, {E: 1.7, kegel: .33, blau: .86}],
    [T.berg - .10, X, Y, .5585, -74.5, 5.6, .258, .90, .0055, {E: 3.6, kegel: .33}],
    [E('alpine') + .10, X, Y, .5585, -76.5, 5.6, .250, .88, .0055, {E: 3.6, kegel: .33}],
    [T.dot + .20, X, Y, .5900, -78, 6.4, .310, .98, .0060, {E: 3.5, kegel: .34}],
    [T.alter + .06, X, Y - .001, .5840, -79, 6.0, .296, .96, .0058, {E: 3.5, kegel: .34}],
    [T.zehn + .16, X, Y - .004, .5680, -80, 5.2, .212, .84, .0050, {E: 3.6, kegel: .34}],
    [E('dot') - .90, X, Y - .004, .5685, -78, 5.6, .200, .82, .0050, {E: 3.6, kegel: .34}]];
  const rolle = (z, k) => ({station: 'rad', t: z[0] + .25, bis: z[1] - .15, art: 'rollt', staerke: k}), ziffer = (t, k = 1) => ({station: 'rad', t, art: 'ziffer', staerke: k});
  const ereignisse = [{station: 'rad', t: T.m, art: 'lichtakzent', staerke: .7}, {station: 'rad', t: T.schnee, bis: T.schnee + 1.6, art: 'schnee', staerke: 1}, {station: 'rad', t: T.nicht, art: 'ms_aus', staerke: 1}, rolle(ZUG.berg, 1), {station: 'rad', t: T.berg, art: 'berg', staerke: 1}, rolle(ZUG.nummer, .8), rolle(ZUG.dot, .9), ziffer(T.zehn), ziffer(T.vier), ziffer(T.woche, .7)];
  return {g, stelle, kamera, ereignisse, amAuto: true, W};
}

// Pulverschnee: rieselt vom Rand des Radhauses auf Lauffläche und Schulter; neben der Schrift fällt ein kleiner Teil an der Flanke vorbei. Jedes Korn hat eine feste Bahn, das Bild hängt nur von t ab.
function rieseln() {
  let sd = 4711; const z = () => (sd = sd * 16807 % 2147483647) / 2147483647, g = new THREE.Group(), N = 3400, R = .318, OBEN = .402, KO = [];
  for (let i = 0; i < N; i++) {const q = (z() + z() + z()) / 3, th = (q - .5) * 2 * 47 * G, vorbei = Math.abs(th) > 21 * G && z() < .22, x = vorbei ? -.874 - .022 * z() : -.772 - .094 * Math.pow(z(), .62), t0 = T.schnee - .10 + 1.75 * Math.pow(z(), 1.35), r = .00038 + .0014 * Math.pow(z(), 3.2), y = NABE[1] + Math.sin(th) * OBEN, zo = NABE[2] + Math.cos(th) * OBEN, dy = y - NABE[1], unter = vorbei ? 0 : NABE[2] + Math.sqrt(Math.max(.001, R * R - dy * dy)) + .002; KO.push({x, y, zo, unter, t0, r, v: .10 + .25 * z(), g: 3.0 + 3.6 * z(), dx: (z() - .5) * .05 * (vorbei ? .4 : 1), dy: (z() - .5) * .07, a: z() * 6, b: z() * 6});}
  const m = new THREE.MeshStandardMaterial({color: '#eef3fb', roughness: .85, metalness: 0, envMapIntensity: .8, emissive: '#aebbd0', emissiveIntensity: .10}), o = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), m, N); o.frustumCulled = false; o.castShadow = false; o.receiveShadow = true; g.add(o);
  // feiner Staub in der Luft
  const c = document.createElement('canvas'); c.width = c.height = 64; const k = c.getContext('2d'), v = k.createRadialGradient(32, 32, 0, 32, 32, 32); v.addColorStop(0, 'rgba(255,255,255,1)'); v.addColorStop(.45, 'rgba(255,255,255,.38)'); v.addColorStop(1, 'rgba(255,255,255,0)'); k.fillStyle = v; k.fillRect(0, 0, 64, 64); const tx = new THREE.CanvasTexture(c), ST = Array.from({length: 34}, () => {const s = new THREE.Sprite(new THREE.SpriteMaterial({map: tx, color: '#b9c6dc', transparent: true, depthWrite: false, opacity: 0})), th = (z() - .5) * 2 * 40 * G; g.add(s); return {s, th, x: -.79 - .07 * z(), t0: T.schnee + 1.5 * z(), b: .018 + .030 * z(), d: .9 + .7 * z(), dy: (z() - .5) * .05};});
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), e = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3();
  return {g, stelle(t) {g.visible = t > T.schnee - .15 && t < T.schnee + 3.0; if (!g.visible) return;
    KO.forEach((p, i) => {const u = t - p.t0; let s = 0, h = 0; if (u > 0) {h = p.zo - p.v * u - .5 * p.g * u * u; s = ss(0, .03, u); if (h < p.unter) {const f = Math.sqrt(Math.max(0, p.v * p.v + 2 * p.g * (p.zo - p.unter))), nach = u - (f - p.v) / p.g; s = p.unter ? 1 - ss(.02, .30, nach) : 0; h = p.unter;} if (!p.unter && h < .02) s = 0;} P.set(p.x + p.dx * Math.min(u, .3), p.y + p.dy * Math.min(u, .3), h); Q.setFromEuler(e.set(p.a + u * 7, p.b + u * 5, 0)); S.setScalar(s > 0 ? p.r * s : 1e-9); M.compose(P, Q, S); o.setMatrixAt(i, M);}); o.instanceMatrix.needsUpdate = true;
    for (const p of ST) {const u = (t - p.t0) / p.d, q = cl(u), op = u > 0 && u < 1 ? ss(0, .18, q) * (1 - ss(.35, 1, q)) : 0; p.s.visible = op > 0; if (op > 0) {p.s.material.opacity = .085 * op; p.s.position.set(p.x, NABE[1] + Math.sin(p.th) * .36 + p.dy * q, NABE[2] + Math.cos(p.th) * (.385 - .055 * q)); p.s.scale.setScalar(p.b * (1 + 1.4 * q));}}}};
}
