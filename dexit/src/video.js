// „Was wäre, wenn Deutschland aus der EU austritt?“ (Stand 12.12.2026), erzählt zu Toms Stimme (Take 1, voice/words.json), Musik „Fragment“.
// Look Stil 1b (world.js): Europa über das ganze Bild, EU blau, Deutschland hebt sich heraus und wird gold, der rote Umriss ist der rote Faden.
// Leitbild „function. – Wissen visuell erklärt“: hochwertige 3D-Welt, große minimalistische Datenvisualisierungen, schnelles journalistisches Erzählen.
// Wünsche aus dem Israel-Video: wenige, lange Einstellungen, keine Fahrt über Sitzreihen, keine Zooms bei Zahlen. Kein Logo unten links, schlichte 2D-Outro.
// v = Stimm-Zeit (voice/words.json). ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render.
import {fit, lightRig, V3, PI, clamp, seg, eio, eo, sm, lerp} from '../../kit/knete_kit.js';
import {THREE, scene, cam, renderer, focus, key, hemi, C, P, DE, DEG, GI, HE, SEA_Y, gcx, gcz, setGermany, LIFTED, REICH, BRU, FLAGTOP, BORDER, XING, VEH, setBorder, thinRim,
  ARCS, setArcs, NEGO, STACK, COINS, CR, CH} from './world.js';
import {T} from './common.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, W = 1080, H = 1920;
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const OUT0 = 91.3, END_V = 94.3;
cam.near = 0.02; cam.updateProjectionMatrix();
lightRig(0, 0, 3.2); key.intensity = 2.3; hemi.intensity = 0.8; scene.environmentIntensity = 0.35; focus.intensity = 1.4;

// ------------------------------------------------------------------ Zeitplan der Geschichte (Stimm-Zeit)
const LIFT0 = -0.15, LIFT1 = 4.6,   // Deutschland hebt sich ab dem ersten Bild und ist nach etwa 0,8 s gold (Viral-Analyse 14.12.2026)
  DOWN0 = 27.5, DOWN1 = 29.05, S = {s2: 11.24, s3: 22.92, s4: 29.18, s5: 45.62, s6: 65.5, s7: 81.8};
const GU = v => seg(v, LIFT0, LIFT1), GD = v => seg(v, DOWN0, DOWN1);

// ------------------------------------------------------------------ Kamera: Posen und Einstellungen (ein Wechsel in SHOTS ist ein harter Schnitt)
const dirOf = (az, el) => {const A = az * PI / 180, E = el * PI / 180; return V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));};
function pose(pts, az, el, band) {const [tx, ty, tz, d] = fit(pts, az, el, band), t = V3(tx, ty, tz); return {t, p: t.clone().addScaledVector(dirOf(az, el), d), fov: 26};}
const push = (a, k) => ({t: a.t.clone(), p: a.t.clone().lerp(a.p, k), fov: a.fov});
const mix = (a, b, u) => ({p: a.p.clone().lerp(b.p, u), t: a.t.clone().lerp(b.t, u), fov: lerp(a.fov, b.fov, u)});
const llPts = (lo0, lo1, la0, la1, y = 0.05) => [[lo0, la0], [lo1, la0], [lo0, la1], [lo1, la1]].map(([lo, la]) => {const [x, z] = P(lo, la); return V3(x, y, z);});
// Deutschland in der Lage „herausgehoben“ (u = 1)
setGermany(1); DEG.updateMatrixWorld(true);
const liftPts = []; for (let i = 0; i < DE.main.length; i += 6) {const [x, z] = DE.main[i]; for (const y of [0, HE]) liftPts.push(DEG.localToWorld(V3(x - gcx, y, z - gcz)));}
const [bx_, bz_] = P(13.4, 52.52), berPts = [[-0.3, -0.2], [0.2, -0.2], [-0.3, 0.24], [0.2, 0.24]].map(([dx, dz]) => DEG.localToWorld(V3(bx_ + dx - gcx, HE, bz_ + dz - gcz)));
setGermany(0); DEG.updateMatrixWorld(true);
const dePts = []; for (let i = 0; i < DE.main.length; i += 6) {const [x, z] = DE.main[i]; dePts.push(V3(x, HE, z));}
const {x: XB, z: ZK} = XING;
const PO = {
  s1a: pose([...llPts(2.5, 20, 45.6, 55.4), V3(gcx, 0.62, gcz - 0.3 - 0.72)], -6, 48, {y0: 560, y1: 1380, x0: 30, x1: 1050}),
  s2a: pose([...liftPts, ...dePts.map(p => p.clone().setY(0))], -12, 21, {x0: 40, x1: 1040, y0: 900, y1: 1390}),
  s2b: pose([...liftPts, FLAGTOP, BRU, ...dePts.map(p => p.clone().setY(0))], -24, 24, {x0: 30, x1: 1050, y0: 820, y1: 1390}),
  s4a: pose([V3(XB - 0.17, HE, ZK - 0.12), V3(XB + 0.17, HE, ZK - 0.12), V3(XB - 0.17, HE, ZK + 0.06), V3(XB + 0.17, HE, ZK + 0.06)], -5, 47, {x0: 0, x1: 1080, y0: 560, y1: 1400}),
  s4b: pose([V3(XB - 0.15, HE, ZK - 0.11), V3(XB + 0.15, HE, ZK - 0.11), V3(XB - 0.15, HE, ZK + 0.055), V3(XB + 0.15, HE, ZK + 0.055)], 3, 44, {x0: 0, x1: 1080, y0: 560, y1: 1400}),
  s5a: pose(llPts(-8, 23, 39, 56.5, 0.05), -5, 52, {y0: 560, y1: 1380, x0: 20, x1: 1060}),
  s6a: pose([STACK.eu.clone().add(V3(-0.12, 0, 0.06)), STACK.de.clone().add(V3(0.14, 0, 0.06)), STACK.de.clone().add(V3(-0.2, 0.34, -0.12)), FLAGTOP], -8, 38, {x0: 40, x1: 1040, y0: 760, y1: 1380}),
  s7a: pose(llPts(1.5, 21, 44.6, 56.0), -6, 50, {y0: 600, y1: 1340, x0: 40, x1: 1040})};
PO.s1b = push(PO.s1a, 0.9); PO.s2c = push(PO.s2b, 0.95); PO.s5b = pose(llPts(-8, 23, 39, 56.5, 0.05), 1, 54, {y0: 580, y1: 1370, x0: 30, x1: 1050}); PO.s6b = push(PO.s6a, 0.93); PO.s7b = push(PO.s7a, 1.06);
if (Q.has('pose')) {const f = k => V3(...Q.get(k).split(',').map(Number)); PO[Q.get('pose')] = {p: f('dp'), t: f('dt'), fov: +(Q.get('df') || 26)};}
const SHOTS = [
  [-1, v => mix(PO.s1a, PO.s1b, sm(seg(v, -0.15, S.s2)))],             // Europa, Deutschland hebt sich heraus
  [S.s2, v => v < 23.6 ? mix(PO.s2a, PO.s2b, sm(seg(v, S.s2, 23.6))) : mix(PO.s2b, PO.s2c, sm(seg(v, 23.6, S.s4)))],   // tief von Süden: das schwebende Deutschland über seiner Lücke, dann Brüssel dazu, verhandeln, zurück an den Platz
  [S.s4, v => mix(PO.s4a, PO.s4b, sm(seg(v, S.s4, S.s5)))],            // Grenzübergang Kehl–Straßburg
  [S.s5, v => mix(PO.s5a, PO.s5b, sm(seg(v, S.s5, S.s6)))],            // Exporte, dann die Studie
  [S.s6, v => mix(PO.s6a, PO.s6b, sm(seg(v, S.s6, S.s7)))],            // Nettobeitrag: Münzen nach Brüssel
  [S.s7, v => mix(PO.s7a, PO.s7b, sm(seg(v, S.s7, END_V)))]];          // Schluss: ganz Europa, Deutschland gold
const shotAt = v => {let k = 0; while (k < SHOTS.length - 1 && v >= SHOTS[k + 1][0]) k++; return k;};
const SHADOW = [[0, 0, 3.2], [gcx - 0.3, gcz - 0.15, 1.6], [XB, ZK, 0.45], [0, 0.5, 3.2], [STACK.de.x - 0.2, STACK.de.z, 0.8], [0, 0, 3.2]];
let lastShot = -1;
function camAt(v) {const k = shotAt(v), ps = SHOTS[k][1](v);
  cam.position.copy(ps.p); cam.fov = ps.fov; cam.updateProjectionMatrix(); cam.lookAt(ps.t); cam.updateMatrixWorld();
  if (k !== lastShot) {lastShot = k; const [cx, cz, e] = SHADOW[k]; key.position.set(cx - 1.6, 8.5, cz + 1.2); key.target.position.set(cx, 0, cz); key.target.updateMatrixWorld();
    Object.assign(key.shadow.camera, {left: -e, right: e, top: e, bottom: -e, near: 1, far: 30}); key.shadow.camera.updateProjectionMatrix();}
  focus.position.set(ps.t.x + 0.4, 3.2, ps.t.z + 1.6); focus.target.position.set(ps.t.x, ps.t.y, ps.t.z); focus.target.updateMatrixWorld();}

// ------------------------------------------------------------------ Verhandlungen Berlin–Brüssel: Bogen und zwei Dokumente, die darauf hin und her gleiten
const _m = new THREE.Matrix4(), _x = V3(0, 0, 0), _y = V3(0, 0, 0), _z = V3(0, 0, 0);
function rideOn(o, u, s) {const p = NEGO.curve.getPointAt(u), t = NEGO.curve.getTangentAt(u); _y.set(0, 1, 0).addScaledVector(t, -t.y).normalize(); _x.crossVectors(_y, t).normalize();
  _m.makeBasis(_x, _y, t); o.quaternion.setFromRotationMatrix(_m); o.position.copy(p).addScaledVector(_y, 0.0135); o.scale.setScalar(s); o.visible = s > 0.001;}
function nego(v) {const on = v >= S.s3 && v < DOWN0 + 0.12; NEGO.m.visible = on;
  const grow = eio(seg(v, 23.1, 23.95)), gone = eio(seg(v, 27.05, 27.5)), N = NEGO.N, a = Math.floor(N * gone / 6) * 6, b = Math.floor(N * grow / 6) * 6;
  NEGO.geo.setDrawRange(a, Math.max(0, b - a)); if (b - a <= 0) NEGO.m.visible = false;
  const trip = (d, t0, t1, fwd) => {const u = seg(v, t0, t1); if (!on || v < t0 - 0.2 || v > t1 + 0.2) {d.visible = false; return;}
    const s = Math.min(sm(seg(v, t0 - 0.2, t0)), 1 - sm(seg(v, t1, t1 + 0.2))), w = eio(u); rideOn(d, fwd ? lerp(0.04, 0.96, w) : lerp(0.96, 0.04, w), s);};
  if (v < 25.65) trip(NEGO.docs[0], 24.35, 25.45, true); else trip(NEGO.docs[0], 25.85, 26.85, false);
  trip(NEGO.docs[1], 24.95, 26.1, false);}

// ------------------------------------------------------------------ Münzen: 14 fliegen nach Brüssel, 4 kommen zurück (Nettobeitrag)
const T_OUT = 66.1, DT_OUT = 0.25, T_BACK = 70.55, DT_BACK = 0.3, FLY = 0.8, HOP = 0.24;
const lvl = (base, k) => base.clone().add(V3(0, CH / 2 + k * CH + 0.0002, 0));
function coinAt(i, v) {const n0 = COINS.n0, out = COINS.out; if (i < n0 - out) return {p: lvl(STACK.de, i)};
  const k = n0 - 1 - i, t0 = T_OUT + k * DT_OUT, j = out - 1 - k, back_ = j < COINS.back, t1 = back_ ? T_BACK + j * DT_BACK : 1e9;
  if (v < t0) return {p: lvl(STACK.de, i)};
  if (v < t0 + FLY) return {fly: [lvl(STACK.de, i), lvl(STACK.eu, k), seg(v, t0, t0 + FLY)]};
  if (v < t1) return {p: lvl(STACK.eu, k)};
  if (v < t1 + FLY) return {fly: [lvl(STACK.eu, k), lvl(STACK.de, n0 - out + j), seg(v, t1, t1 + FLY)]};
  return {p: lvl(STACK.de, n0 - out + j)};}
function coins(v) {const on = v >= S.s6; COINS.list.forEach((m, i) => {m.visible = on; if (!on) return; const c = coinAt(i, v);
  if (c.p) {m.position.copy(c.p); m.rotation.set(0, 0, 0); return;}
  const [a, b, u] = c.fly, w = eio(u); m.position.copy(a).lerp(b, w); m.position.y += 4 * HOP * w * (1 - w) + (b.y - a.y) * 0;
  m.rotation.set(2 * PI * eio(seg(u, 0.22, 0.78)), Math.atan2(b.x - a.x, b.z - a.z), 0);});}

// ------------------------------------------------------------------ Texte im Bild
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), vizEl = $('viz'), vg = vizEl.getContext('2d'), dimEl = $('dim'), tsT = $('tsT'), tsB = $('tsB');
$('shade').style.background = 'linear-gradient(to bottom,rgba(14,22,44,.78) 0,rgba(14,22,44,.55) 330px,rgba(14,22,44,.18) 520px,rgba(14,22,44,0) 640px),linear-gradient(to top,rgba(14,22,44,.86) 0,rgba(14,22,44,.62) 330px,rgba(14,22,44,.25) 480px,rgba(14,22,44,0) 600px)';
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const TITLES = [[-1, 6.5, 'Deutschland raus<br>aus der EU?'],
  [S.s2, 14.6, 'Erst eine Hürde<br>in Deutschland<small>nach Ansicht vieler Juristen</small>'], [19.0, S.s3, 'Artikel 23<br>Grundgesetz<small>„Verwirklichung eines vereinten Europas“</small>'],
  [27.45, S.s4, 'Und das würdest<br>du merken'],
  [S.s4, 31.7, 'Wieder<br>Zollkontrollen'], [31.75, 35.15, 'Waren könnten<br>teurer werden<small>zum Beispiel aus Frankreich oder Italien</small>'],
  [35.2, 41.85, 'Roaming<small>wäre nicht mehr garantiert kostenlos</small>'], [41.9, S.s5, 'Arbeiten<br>in Spanien<small>bräuchte womöglich eine Genehmigung</small>'],
  [S.s5, 48.4, 'Am härtesten:<br>die Wirtschaft'], [51.92, 56.55, 'Studie des<br>IW Köln<small>Institut der deutschen Wirtschaft, 2024</small>'],
  [S.s6, 71.78, 'Der Nettobeitrag<small>was Deutschland mehr einzahlt,<br>als zurückkommt</small>'], [78.85, S.s7, 'Ein Vielfaches<small>Schaden und Ersparnis über fünf Jahre</small>'],
  [S.s7, 84.9, 'Möglich,<br>aber teuer'], [84.95, OUT0, 'Was meinst du?']];
const NUMS = [[6.6, S.s2, 'Artikel 50', 'EU-Vertrag: Jedes Mitglied darf austreten'], [14.65, 18.95, '2/3', 'Mehrheit in Bundestag und Bundesrat'],
  [S.s3, 27.4, '2 Jahre', 'Zeit für die Austrittsverhandlungen'], [48.45, 51.85, 'rund 50 %', 'der deutschen Exporte gehen<br>in andere EU-Länder'],
  [56.6, 59.2, '−5,6 %', 'Wirtschaftsleistung nach fünf Jahren'], [59.25, 63.6, '690 Mrd. €', 'weniger Wirtschaftsleistung,<br>in fünf Jahren zusammengerechnet'],
  [63.65, S.s6, '2,5 Mio.', 'Jobs weniger'], [71.82, 76.1, '13,1 Mrd. €', 'Nettobeitrag Deutschlands 2024'], [76.14, 78.8, '157 €', 'pro Kopf'] ];
const SRCS = [[-1, S.s2, 'Quelle: Art. 50 EU-Vertrag · Modell vereinfacht'], [S.s2, S.s4, 'Quellen: Art. 23 und 79 GG, Art. 50 EUV, LTO, Uni Erfurt · Modell vereinfacht'],
  [S.s4, S.s5, 'Quellen: EU-Roamingverordnung, ITPro, GSMArena · Modell vereinfacht'], [S.s5, S.s6, 'Quellen: Destatis, IW Köln (IW-Trends 2/2024) · Verlauf vereinfacht'],
  [S.s6, S.s7, 'Quellen: bpb, IW Köln · Stand 12.12.2026 · Modell vereinfacht'], [S.s7, OUT0, 'Quellen: IW Köln, bpb, Destatis · Stand 12.12.2026 · Modell vereinfacht']];
const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBS = (() => {const groups = ['Was wäre, wenn Deutschland', 'aus der EU austritt?', 'Spielen wir das einmal durch.', 'Erlaubt wäre es,', 'denn Artikel 50 des EU-Vertrags',
  'gibt jedem Mitgliedsland das Recht zu gehen.', 'In Deutschland bräuchte es', 'nach Ansicht vieler Juristen aber zuerst', 'eine Zweidrittelmehrheit', 'in Bundestag und Bundesrat,',
  'denn das Grundgesetz nennt in Artikel 23', 'ein vereintes Europa als Ziel.', 'Danach hätten Berlin und Brüssel', 'zwei Jahre Zeit,', 'um alles neu zu verhandeln.',
  'Und das würdest du merken.', 'An der Grenze könnten wieder', 'Zollkontrollen kommen,', 'und Waren aus Frankreich oder Italien', 'könnten teurer werden.',
  'Kostenloses Roaming wäre nicht mehr garantiert,', 'denn nach dem Brexit haben', 'britische Anbieter dafür wieder Gebühren verlangt.', 'Und wer in Spanien arbeiten will,',
  'bräuchte womöglich eine Genehmigung.', 'Am härtesten träfe es die Wirtschaft,', 'denn etwa die Hälfte der deutschen Exporte', 'geht in andere EU-Länder.',
  'Das Institut der deutschen Wirtschaft schätzt,', 'dass die Wirtschaftsleistung nach fünf Jahren', 'um 5,6 Prozent niedriger läge.', 'Zusammengerechnet wären das',
  'rund 690 Milliarden Euro', 'und etwa zweieinhalb Millionen Jobs.', 'Sparen würde Deutschland dafür den Nettobeitrag,', 'also das, was es mehr', 'an die EU zahlt, als zurückkommt.',
  '2024 waren das 13,1 Milliarden Euro,', 'etwa 157 Euro pro Kopf.', 'Der geschätzte Schaden', 'wäre ein Vielfaches davon.', 'Möglich wäre ein Austritt also,', 'aber teuer.',
  'Was meinst du:', 'Stünde Deutschland ohne die EU', 'besser oder schlechter da?', 'Schreib es in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
const Q_CARD = 85.9;
let lastT = '', lastN = '', lastS = '', lastR = '';
function texts(v) {
  const t = TITLES.find(x => v >= x[0] && v < x[1]); if ((t ? t[2] : '') !== lastT) {lastT = t ? t[2] : ''; titleEl.innerHTML = lastT;} titleEl.style.opacity = t ? fadeIn(v, t[0], t[1]) : 0;
  const n = NUMS.find(x => v >= x[0] && v < x[1]); if (n) {const big = n[2] === '690 Mrd. €' ? Math.round(690 * eo(seg(v, 59.25, 60.4))) + ' Mrd. €' : n[2], h = big + '<small>' + n[3] + '</small>'; if (h !== lastN) {lastN = h; numEl.innerHTML = h;}} numEl.style.opacity = n ? fadeIn(v, n[0], n[1]) : 0;
  const s = SUBS.find(x => v >= x[0] && v < x[1]); if ((s ? s[2] : '') !== lastS) {lastS = s ? s[2] : ''; subEl.textContent = lastS;} subEl.style.opacity = s && v < Q_CARD ? 1 : 0;   // ab der Frage-Karte steht der Text in der Karte
  const r = SRCS.find(x => v >= x[0] && v < x[1]); if ((r ? r[2] : '') !== lastR) {lastR = r ? r[2] : ''; srcEl.textContent = lastR;} srcEl.style.opacity = v < OUT0 ? 1 : 0;
  dimEl.style.opacity = Math.max(seg(v, 51.9, 52.25) * (v < S.s6 ? 1 : 0), seg(v, 78.85, 79.15) * (v < S.s7 ? 1 : 0));   // bleibt bis zum harten Schnitt
  tsT.style.opacity = tsB.style.opacity = v >= S.s4 && v < S.s5 ? 1 : 0;}

// ------------------------------------------------------------------ Große, minimalistische Datenvisualisierungen (2D)
const F8 = s => `800 ${s}px "Inter Tight"`, P6 = s => `600 ${s}px Poppins`, P5 = s => `500 ${s}px Poppins`;
const rr = (g, x, y, w, h, r, c) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, Math.max(0.1, h), r); g.fill();};
const INK = '#141826', GREY = '#4a4f5e', NAVY = '#2f3c66', GOLD = '#e9b53f', CARD = 'rgba(255,255,255,.95)';
const card = (g, a, y0, h, t0) => {const dy = (1 - eo(seg(g._v, t0, t0 + 0.4))) * 30; g.globalAlpha = a; rr(g, 80, y0 + dy, 920, h, 34, CARD); return dy;};
function viz(v) {const g = vg; g._v = v; g.clearRect(0, 0, W, H);
  // A: Zweidrittelmehrheit in Bundestag (420 von 630) und Bundesrat (46 von 69)
  let a = fadeIn(v, 14.72, 18.95, 0.3); if (a > 0) {g.save(); const dy = card(g, a, 520, 330, 14.72);
    [[14.95, 'Bundestag', '420 von 630 Abgeordneten'], [16.6, 'Bundesrat', '46 von 69 Stimmen']].forEach(([t0, lab, line], k) => {const u = eio(seg(v, t0, t0 + 0.9)), y = 590 + dy + k * 135, X0 = 130, BW = 820;
      g.globalAlpha = a * sm(seg(v, t0 - 0.25, t0 + 0.1)); T(g, lab, X0, y, F8(44), INK, 'left'); T(g, line, X0 + BW, y + 2, P5(28), GREY, 'right');
      rr(g, X0, y + 34, BW, 34, 17, 'rgba(47,60,102,.14)'); rr(g, X0, y + 34, Math.max(34, BW * 2 / 3 * u), 34, 17, NAVY);
      const m = sm(seg(v, t0 + 0.7, t0 + 1.0)); if (m > 0) {g.globalAlpha = a * m; rr(g, X0 + BW * 2 / 3 - 2, y + 24, 4, 54, 2, INK); T(g, '2/3', X0 + BW * 2 / 3 + 14, y + 51, F8(28), INK, 'left');}});
    g.restore();}
  // B: Roaming heute in der EU ohne Aufpreis, nach dem Brexit verlangen britische Anbieter wieder Gebühren
  a = fadeIn(v, 35.3, 41.85, 0.3); if (a > 0) {g.save(); const dy = card(g, a, 520, lerp(190, 320, eio(seg(v, 37.95, 38.35))), 35.3);   // die Karte wächst erst mit der zweiten Zeile
    [[35.4, '0 €', 'Roaming-Aufpreis in der EU', 'seit 2017 für alle Mitgliedsländer'], [38.25, 'rund 2 £', 'pro Tag in der EU', 'britische Anbieter nach dem Brexit']].forEach(([t0, big, l1, l2], k) => {
      const u = eo(seg(v, t0, t0 + 0.4)); if (u <= 0) return; g.globalAlpha = a * u; const y = 610 + dy + k * 130 + (1 - u) * 16;
      T(g, big, 130, y + 8, F8(80), k ? NAVY : INK, 'left'); T(g, l1, 490, y - 18, F8(34), INK, 'left'); T(g, l2, 490, y + 28, P5(26), GREY, 'left');});
    g.globalAlpha = a * sm(seg(v, 38.0, 38.3)); rr(g, 130, 676 + dy, 820, 3, 1.5, 'rgba(20,24,38,.12)'); g.restore();}
  // C: Antrag auf Arbeitserlaubnis mit Stempel „in Prüfung“ bei „Genehmigung“
  a = fadeIn(v, 41.95, S.s5, 0.3); if (a > 0) {g.save(); const dy = card(g, a, 520, 325, 41.95);
    T(g, 'Antrag auf Arbeitserlaubnis', 130, 590 + dy, F8(44), INK, 'left'); T(g, 'Spanien · Ministerium für Arbeit', 130, 640 + dy, P5(28), GREY, 'left');
    rr(g, 130, 682 + dy, 104, 124, 14, 'rgba(47,60,102,.14)'); g.fillStyle = 'rgba(47,60,102,.35)'; g.beginPath(); g.arc(182, 726 + dy, 22, 0, PI * 2); g.fill(); rr(g, 148, 758 + dy, 68, 34, 17, 'rgba(47,60,102,.35)');
    [[280, 0.9], [280, 0.7], [280, 0.8], [280, 0.5]].forEach(([x, f], k) => rr(g, x, 690 + dy + k * 32, 620 * f, 14, 7, 'rgba(20,24,38,.12)'));
    const st = seg(v, 44.78, 44.96); if (st > 0) {g.save(); g.globalAlpha = a * Math.min(1, st * 1.6) * 0.92; g.translate(690, 744 + dy); g.rotate(-0.12); const k = 1 + 0.35 * (1 - eo(st)); g.scale(k, k);
      g.lineWidth = 7; g.strokeStyle = NAVY; g.beginPath(); g.roundRect(-190, -52, 380, 104, 16); g.stroke(); T(g, 'IN PRÜFUNG', 0, 4, F8(54), NAVY); g.restore();}
    g.restore();}
  // D: Studie des IW Köln: Wirtschaftsleistung mit EU und nach einem Austritt, Lücke −5,6 % nach fünf Jahren, Fläche dazwischen = 690 Mrd. € zusammengerechnet
  a = fadeIn(v, 52.0, S.s6 - 0.12, 0.35) * (v < S.s6 ? 1 : 0); if (a > 0) {g.save(); g.globalAlpha = a;
    const X0 = 150, X1 = 850, Y0 = 1250, vy = q => Y0 - (q - 98) * 62, xt = t => X0 + (X1 - X0) * t / 5;
    const base = t => 100 + 1.2 * t, dex = t => base(t) * (1 - 0.056 * Math.pow(t / 5, 0.85));
    rr(g, X0, Y0 + 24, X1 - X0, 3, 1.5, 'rgba(255,255,255,.55)');
    for (let t = 0; t <= 5; t++) {rr(g, xt(t) - 1.5, Y0 + 16, 3, 18, 1.5, 'rgba(255,255,255,.55)');} T(g, 'heute', X0, Y0 + 62, P5(26), 'rgba(255,255,255,.85)'); T(g, 'nach 5 Jahren', X1, Y0 + 62, P5(26), 'rgba(255,255,255,.85)');
    const draw = eio(seg(v, 52.3, 55.9)), area_ = eio(seg(v, 59.3, 60.9));
    if (area_ > 0) {g.fillStyle = 'rgba(233,181,63,.62)'; g.beginPath(); const tE = 5 * area_; for (let k = 0; k <= 60; k++) {const t = tE * k / 60; g.lineTo(xt(t), vy(base(t)));} for (let k = 60; k >= 0; k--) {const t = tE * k / 60; g.lineTo(xt(t), vy(dex(t)));} g.closePath(); g.fill();}
    const line = (f, col, w) => {g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); const tE = 5 * draw; for (let k = 0; k <= 80; k++) {const t = tE * k / 80; if (k) g.lineTo(xt(t), vy(f(t))); else g.moveTo(xt(t), vy(f(t)));} g.stroke();};
    if (draw > 0) {line(base, '#ffffff', 14); line(dex, GOLD, 14);
      const lab = sm(seg(v, 55.5, 55.9)); g.globalAlpha = a * lab; T(g, 'mit EU', X1 + 20, vy(base(5)) - 4, F8(34), '#fff', 'left'); T(g, 'Austritt', X1 + 20, vy(dex(5)) + 6, F8(34), GOLD, 'left');}
    const gap = sm(seg(v, 56.65, 57.0)); if (gap > 0) {g.globalAlpha = a * gap; const yA = vy(base(5)) + 14, yB = vy(dex(5)) - 14; rr(g, X1 - 2, yA, 4, yB - yA, 2, '#fff');
      rr(g, X1 - 14, yA - 2, 28, 4, 2, '#fff'); rr(g, X1 - 14, yB - 2, 28, 4, 2, '#fff'); T(g, '−5,6 %', X1 - 28, (yA + yB) / 2, F8(40), '#fff', 'right');}
    const ar = sm(seg(v, 60.6, 61.0)) * (1 - sm(seg(v, 63.4, 63.65))); if (ar > 0) {g.globalAlpha = a * ar; T(g, '690 Mrd. €', xt(3.55), (vy(base(3.4)) + vy(dex(3.4))) / 2 + 2, F8(30), INK);}
    g.restore();}
  // E: Ersparnis (5 × 13,1 Mrd. €) gegen geschätzten Schaden (690 Mrd. €)
  a = fadeIn(v, 78.9, S.s7 - 0.12, 0.3) * (v < S.s7 ? 1 : 0); if (a > 0) {g.save(); const X0 = 120, BW = 840, rows = [[79.05, 'Ersparnis', '5 × 13,1 Mrd. € Nettobeitrag', 65.5, '65,5 Mrd. €', 'rgba(255,255,255,.9)'], [79.55, 'Geschätzter Schaden', 'IW Köln, fünf Jahre zusammengerechnet', 690, '690 Mrd. €', GOLD]];
    rows.forEach(([t0, lab, line, val, txt, col], k) => {const u = eo(seg(v, t0, t0 + 0.8)), y = 800 + k * 230; g.globalAlpha = a * sm(seg(v, t0 - 0.2, t0 + 0.1));
      T(g, lab, X0, y, F8(50), '#fff', 'left'); T(g, line, X0, y + 46, P5(27), 'rgba(255,255,255,.82)', 'left'); rr(g, X0, y + 80, Math.max(10, BW * val / 690 * u), 104, 10, col);
      if (u > 0.3) {const w = Math.max(10, BW * val / 690 * u); T(g, txt, w > 380 ? X0 + w - 22 : X0 + w + 20, y + 134, F8(54), w > 380 ? INK : '#fff', w > 380 ? 'right' : 'left');}});
    const f = back(seg(v, 80.55, 80.9)); if (f > 0) {g.globalAlpha = a * Math.min(1, f); g.translate(X0, 1330); g.scale(0.85 + 0.15 * Math.min(1, f), 0.85 + 0.15 * Math.min(1, f)); T(g, 'gut 10-mal', 0, 0, F8(110), GOLD, 'left'); T(g, 'so viel Schaden wie Ersparnis', 4, 84, F8(40), '#fff', 'left');} g.restore();}
  // F: Frage an die Zuschauer
  a = fadeIn(v, Q_CARD, OUT0 + 0.3, 0.3); if (a > 0) {g.save(); g.globalAlpha = a; const y0 = 930 + (1 - eo(seg(v, Q_CARD, Q_CARD + 0.5))) * 40; rr(g, 80, y0, 920, 190, 34, CARD);
    T(g, 'Stünde Deutschland ohne die EU', 540, y0 + 66, F8(48), INK); T(g, 'besser oder schlechter da?', 540, y0 + 126, F8(48), INK);
    // zwei große Antwort-Kacheln: ein Wort reicht als Kommentar
    [[87.68, 80, 'BESSER', NAVY, '#ffffff'], [88.4, 560, 'SCHLECHTER', GOLD, INK]].forEach(([t0, x, txt, bg, fg]) => {const q = back(seg(v, t0, t0 + 0.4)); if (q <= 0) return;
      g.save(); g.globalAlpha = a * Math.min(1, q * 1.5); g.translate(x + 220, y0 + 330); g.scale(0.8 + 0.2 * q, 0.8 + 0.2 * q); rr(g, -220, -95, 440, 190, 30, bg); T(g, txt, 0, 4, F8(txt.length > 7 ? 58 : 68), fg); g.restore();});
    g.globalAlpha = a * seg(v, 89.45, 89.85); rr(g, 250, y0 + 478, 580, 84, 42, 'rgba(20,24,38,.82)'); T(g, 'Schreib es in die Kommentare', 540, y0 + 522, P6(34), '#ffffff'); g.restore();}
  // G: 2 Jahre Verhandlungen als Kalender, 24 Monate füllen sich nacheinander
  a = fadeIn(v, S.s3 + 0.1, 27.4, 0.25); if (a > 0) {g.save(); const n = 24 * seg(v, 23.2, 27.1);
    for (let k = 0; k < 24; k++) {const x = 68 + (k % 12) * 44, y = 452 + Math.floor(k / 12) * 44, f = clamp(n - k); g.globalAlpha = a;
      rr(g, x, y, 36, 36, 8, 'rgba(20,24,38,.55)'); if (f > 0) {g.globalAlpha = a * f; rr(g, x + 3, y + 3, 30, 30, 6, '#ffffff');}}
    g.globalAlpha = a; T(g, (q => q + (q === 1 ? ' Monat' : ' Monate'))(Math.max(1, Math.min(24, Math.ceil(n - 0.0001)))), 68 + 12 * 44 + 14, 490, F8(34), '#ffffff', 'left'); g.restore();}}

// ------------------------------------------------------------------ Outro (2D): Bild auf etwa 72 % abdunkeln, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; for (let k = 0; k < 8; k++) LETX.push(LX + endG.measureText('function'.slice(0, k)).width);
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ Zustand zur Stimm-Zeit v
const GERM = v => setGermany(GU(v), GD(v), [0.0, 0.2], q => 1 - Math.pow(1 - q, 2.2));   // im Hook hebt es sich sofort sichtbar
function setT(v) {GERM(v); nego(v);
  BORDER.visible = v >= S.s4 && v < S.s5; thinRim(BORDER.visible); GERM(v); setBorder(v);
  setArcs(v, 49.9, v >= S.s5 && v < S.s6); coins(v);
  camAt(v); texts(v); viz(v); outro(v);}
if (Q.has('clean')) ['ov', 'viz', 'tsT', 'tsB', 'dim', 'shade', 'shadeT', 'end'].forEach(id => document.getElementById(id).style.display = 'none');
// Prüfung der Fahrzeugabstände (keine Überlappung in der Schlange)
{let worst = 1; for (let v = S.s4; v < S.s5; v += 0.02) for (const lane of [1, -1]) {const L = VEH.filter(c => c.dir === lane); for (let k = 1; k < L.length; k++) {const gap = lane * (L[k - 1].x(v) - L[k].x(v)) - (L[k - 1].len + L[k].len) / 2; worst = Math.min(worst, gap);}}
  window.VEHGAP = worst; if (worst < 0.002) console.error('Fahrzeuge zu dicht', worst);}
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT; window.SHOTS = SHOTS.map(s => s[0]);
window.DBG = {renderer, scene, cam, THREE};
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
window.renderFrame = f => {const v = f / FPSQ - VO; setT(v); renderer.render(scene, cam);};
{const v0 = Q.has('t') ? +Q.get('t') : 0; setT(v0); renderer.render(scene, cam);} window.ready = true;
