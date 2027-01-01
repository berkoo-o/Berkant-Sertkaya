// „Was wäre, wenn Deutschland aus der EU austritt?“, Fassung 2 (15.12.2026, Wunsch „Verbessere einfach alles“), erzählt zu Toms neuer Stimme (Take 1, voice/words.json), Musik „Fragment“.
// Neu gegenüber Fassung 1 (94,3 s): Die Pointe steht als Versprechen im Hook (13 Mrd. € gespart, gut 10-mal so viel verloren), das Recht ist auf einen Satz gekürzt,
// der Alltag kommt direkt danach, das Video ist etwa 76 s lang. Die Karte hat Flüsse, Städte, Autobahnen, Wahrzeichen und Gebirge (detail.js), die Kamera ist näher, die Karten-Texte sind größer.
// Look Stil 1b (world.js): Europa über das ganze Bild, EU blau, Deutschland hebt sich heraus und wird gold, der rote Umriss ist der rote Faden.
// Wünsche aus dem Israel-Video: wenige, lange Einstellungen, keine Zooms bei Zahlen. Kein Logo unten links, schlichte 2D-Outro.
// v = Stimm-Zeit (voice/words.json). Alle Zeiten hängen an Wörtern der Stimme (A.…), nicht an festen Sekunden. ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render.
import {fit, lightRig, V3, PI, clamp, seg, eio, eo, sm, lerp} from '../../kit/knete_kit.js';
import {THREE, scene, cam, renderer, focus, key, hemi, P, DE, DEG, HE, gcx, gcz, setGermany, BRU, FLAGTOP, BORDER, XING, VEH, setBorder, setBorderTime, thinRim, setArcs, STACK, COINS, CH} from './world.js';
import {DET, spin} from './detail.js';
import {T} from './common.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, W = 1080, H = 1920;
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
cam.near = 0.02; cam.updateProjectionMatrix();
lightRig(0, 0, 3.2); key.intensity = 2.3; hemi.intensity = 0.8; scene.environmentIntensity = 0.35; focus.intensity = 1.4;

// ------------------------------------------------------------------ Zeitplan der Geschichte: Anker an den Wörtern der Stimme
const word = (txt, k = 0) => {const L = W_.filter(w => w.text === txt); if (!L[k]) {console.error('Wort fehlt in der Stimme:', txt, k); return {start: 0, end: 0};} return L[k];};
const ts = (txt, k = 0) => word(txt, k).start, te = (txt, k = 0) => word(txt, k).end;
const A = {es: ts('Es'), und1: ts('und', 0), hier: ts('Hier'), erlaubt: ts('Erlaubt'), inD: ts('in', 0), zweiE: te('Zweidrittelmehrheit.'), an: ts('An'), zoll: ts('Zollkontrollen'), waren: ts('und', 1),
  roam: ts('Kostenloses'), nicht: ts('nicht'), wer: ts('und', 2), geneh: ts('Genehmigung.'), am: ts('Am'), denn: ts('denn'), inst: ts('Das', 1), um: ts('um'), zus: ts('Zusammengerechnet'), n690E: te('690'),
  jobs: ts('und', 3), sparen: ts('Sparen'), n2024: ts('2024'), n131: ts('13,1'), als: ts('als'), etwa157: ts('etwa', 1), ueber: ts('Über'), der: ts('Der'), gut2: ts('gut', 1), was2: ts('Was', 1),
  stuende: ts('Stünde'), besser: ts('besser'), schlechter: ts('schlechter'), schreib: ts('Schreib'), end: W_[W_.length - 1].end};
const OUT0 = A.end + 0.4, END_V = OUT0 + 3.0;
const LIFT0 = -0.15, LIFT1 = 4.6,   // Deutschland hebt sich ab dem ersten Bild und ist nach etwa 0,8 s gold
  DOWN0 = A.zweiE + 0.1, DOWN1 = A.an - 0.08,   // bei „Das würdest du merken“ setzt es sich wieder an seinen Platz
  S = {s2: A.erlaubt - 0.12, s4: A.an - 0.02, s5: A.am - 0.1, s6: A.sparen - 0.08, s7: A.was2 - 0.15};
const GU = v => seg(v, LIFT0, LIFT1), GD = v => seg(v, DOWN0, DOWN1);
setBorderTime(A.zoll - 0.3);

// ------------------------------------------------------------------ Kamera: Posen und Einstellungen (ein Wechsel in SHOTS ist ein harter Schnitt)
const dirOf = (az, el) => {const Az = az * PI / 180, E = el * PI / 180; return V3(Math.cos(E) * Math.sin(Az), Math.sin(E), Math.cos(E) * Math.cos(Az));};
function pose(pts, az, el, band) {const [tx, ty, tz, d] = fit(pts, az, el, band), t = V3(tx, ty, tz); return {t, p: t.clone().addScaledVector(dirOf(az, el), d), fov: 26};}
const push = (a, k) => ({t: a.t.clone(), p: a.t.clone().lerp(a.p, k), fov: a.fov});
const mix = (a, b, u) => ({p: a.p.clone().lerp(b.p, u), t: a.t.clone().lerp(b.t, u), fov: lerp(a.fov, b.fov, u)});
const llPts = (lo0, lo1, la0, la1, y = 0.05) => [[lo0, la0], [lo1, la0], [lo0, la1], [lo1, la1]].map(([lo, la]) => {const [x, z] = P(lo, la); return V3(x, y, z);});
// Deutschland in der Lage „herausgehoben“ (u = 1)
setGermany(1); DEG.updateMatrixWorld(true);
const liftPts = []; for (let i = 0; i < DE.main.length; i += 6) {const [x, z] = DE.main[i]; for (const y of [0, HE]) liftPts.push(DEG.localToWorld(V3(x - gcx, y, z - gcz)));}
setGermany(0); DEG.updateMatrixWorld(true);
const dePts = []; for (let i = 0; i < DE.main.length; i += 6) {const [x, z] = DE.main[i]; dePts.push(V3(x, HE, z));}
const {x: XB, z: ZK} = XING;
const PO = {
  s1a: pose([...liftPts, ...dePts], -6, 48, {y0: 520, y1: 1420, x0: 60, x1: 1020}),
  s2a: pose([...liftPts, ...dePts.map(p => p.clone().setY(0))], -10, 21, {x0: 30, x1: 1050, y0: 810, y1: 1420}),
  s2b: pose([...liftPts, ...dePts.map(p => p.clone().setY(0))], -22, 24, {x0: 30, x1: 1050, y0: 800, y1: 1420}),
  s4a: pose([V3(XB - 0.17, HE, ZK - 0.12), V3(XB + 0.17, HE, ZK - 0.12), V3(XB - 0.17, HE, ZK + 0.06), V3(XB + 0.17, HE, ZK + 0.06)], -5, 47, {x0: 0, x1: 1080, y0: 625, y1: 1465}),
  s4b: pose([V3(XB - 0.15, HE, ZK - 0.11), V3(XB + 0.15, HE, ZK - 0.11), V3(XB - 0.15, HE, ZK + 0.055), V3(XB + 0.15, HE, ZK + 0.055)], 3, 44, {x0: 0, x1: 1080, y0: 625, y1: 1465}),
  s5a: pose(llPts(-7, 22.5, 39.5, 56.3, 0.05), -5, 52, {y0: 560, y1: 1380, x0: 20, x1: 1060}),
  s6a: pose([STACK.eu.clone().add(V3(-0.12, 0, 0.06)), STACK.de.clone().add(V3(0.14, 0, 0.06)), STACK.de.clone().add(V3(-0.2, 0.34, -0.12)), FLAGTOP], -8, 38, {x0: 40, x1: 1040, y0: 760, y1: 1380}),
  s7a: pose(dePts, -5, 52, {x0: 150, x1: 930, y0: 400, y1: 900})};
PO.s1b = push(PO.s1a, 0.93); PO.s5b = pose(llPts(-7, 22.5, 39.5, 56.3, 0.05), 1, 54, {y0: 580, y1: 1370, x0: 30, x1: 1050}); PO.s6b = push(PO.s6a, 0.93); PO.s7b = push(PO.s7a, 1.07);
if (Q.has('pose')) {const f = k => V3(...Q.get(k).split(',').map(Number)); PO[Q.get('pose')] = {p: f('dp'), t: f('dt'), fov: +(Q.get('df') || 26)};}
const SHOTS = [
  [-1, v => mix(PO.s1a, PO.s1b, sm(seg(v, -0.15, S.s2)))],             // Hook: Europa, Deutschland hebt sich heraus und wird gold, dazu das Versprechen in zwei Zahlen
  [S.s2, v => mix(PO.s2a, PO.s2b, sm(seg(v, S.s2, S.s4)))],            // tief von Süden: das schwebende Deutschland über seiner Lücke (Artikel 50, Zweidrittelmehrheit), dann zurück an den Platz
  [S.s4, v => mix(PO.s4a, PO.s4b, sm(seg(v, S.s4, S.s5)))],            // Grenzübergang Kehl–Straßburg: Zoll, Waren, Roaming, Arbeiten
  [S.s5, v => mix(PO.s5a, PO.s5b, sm(seg(v, S.s5, S.s6)))],            // Exporte, dann die Studie und die Jobs
  [S.s6, v => mix(PO.s6a, PO.s6b, sm(seg(v, S.s6, S.s7)))],            // Nettobeitrag: Münzen nach Brüssel, dann die Rechnung
  [S.s7, v => mix(PO.s7a, PO.s7b, sm(seg(v, S.s7, END_V)))]];          // Schluss: das goldene Deutschland groß, darunter die Frage
const shotAt = v => {let k = 0; while (k < SHOTS.length - 1 && v >= SHOTS[k + 1][0]) k++; return k;};
const SHADOW = [[0, 0, 3.2], [gcx - 0.3, gcz - 0.15, 1.6], [XB, ZK, 0.45], [0, 0.5, 3.2], [STACK.de.x - 0.2, STACK.de.z, 0.8], [gcx, gcz, 1.8]];
let lastShot = -1;
function camAt(v) {const k = shotAt(v), ps = SHOTS[k][1](v);
  cam.position.copy(ps.p); cam.fov = ps.fov; cam.updateProjectionMatrix(); cam.lookAt(ps.t); cam.updateMatrixWorld();
  if (k !== lastShot) {lastShot = k; const [cx, cz, e] = SHADOW[k]; key.position.set(cx - 1.6, 8.5, cz + 1.2); key.target.position.set(cx, 0, cz); key.target.updateMatrixWorld();
    Object.assign(key.shadow.camera, {left: -e, right: e, top: e, bottom: -e, near: 1, far: 30}); key.shadow.camera.updateProjectionMatrix();}
  focus.position.set(ps.t.x + 0.4, 3.2, ps.t.z + 1.6); focus.target.position.set(ps.t.x, ps.t.y, ps.t.z); focus.target.updateMatrixWorld();}

// ------------------------------------------------------------------ Münzen: 12 fliegen nach Brüssel, 3 kommen zurück (Nettobeitrag)
const T_OUT = A.n2024 + 0.05, DT_OUT = 0.25, T_BACK = A.als - 0.1, DT_BACK = 0.3, FLY = 0.8, HOP = 0.24;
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
  const [a, b, u] = c.fly, w = eio(u); m.position.copy(a).lerp(b, w); m.position.y += 4 * HOP * w * (1 - w);
  m.rotation.set(2 * PI * eio(seg(u, 0.22, 0.78)), Math.atan2(b.x - a.x, b.z - a.z), 0);});}

// ------------------------------------------------------------------ Texte im Bild
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), vizEl = $('viz'), vg = vizEl.getContext('2d'), dimEl = $('dim'), tsT = $('tsT'), tsB = $('tsB');
$('shade').style.background = 'linear-gradient(to bottom,rgba(14,22,44,.72) 0,rgba(14,22,44,.5) 320px,rgba(14,22,44,.14) 500px,rgba(14,22,44,0) 610px),linear-gradient(to top,rgba(14,22,44,.84) 0,rgba(14,22,44,.56) 320px,rgba(14,22,44,.2) 460px,rgba(14,22,44,0) 570px)';
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const GOLDC = '#f2c64e', Q_CARD = A.stuende - 0.07, N690 = A.zus + 0.65;
const TITLES = [[-1, A.es - 0.15, 'Deutschland raus<br>aus der EU?'], [A.hier - 0.05, S.s2, 'Hier ist<br>die Rechnung'],
  [DOWN0 + 0.05, S.s4, 'Das würdest<br>du merken'],
  [S.s4, A.waren - 0.05, 'Wieder<br>Zollkontrollen'], [A.waren, A.roam - 0.05, 'Waren könnten<br>teurer werden'],
  [A.roam, A.wer - 0.05, 'Roaming<small>wäre nicht mehr garantiert kostenlos</small>'], [A.wer, S.s5, 'Arbeiten<br>in Spanien<small>bräuchte womöglich eine Genehmigung</small>'],
  [S.s5, A.denn + 0.15, 'Am härtesten:<br>die Wirtschaft'], [A.inst, A.um + 0.05, 'Studie des<br>IW Köln<small>Institut der deutschen Wirtschaft, 2024</small>'],
  [S.s6, A.n131 - 0.1, 'Der Nettobeitrag<small>was Deutschland mehr einzahlt,<br>als zurückkommt</small>'], [A.ueber, S.s7, 'Die Rechnung<small>Ersparnis und geschätzter Schaden<br>über fünf Jahre</small>'],
  [S.s7, Q_CARD, 'Was meinst du?']];
const NUMS = [[A.es - 0.1, A.und1 - 0.03, '13 Mrd. €', 'würde Deutschland im Jahr sparen'], [A.und1, A.hier - 0.1, `<span style="color:${GOLDC}">gut 10-mal</span>`, 'so viel würde es verlieren,<br>laut einer Studie'],
  [S.s2, A.inD - 0.05, 'Artikel 50', 'EU-Vertrag: Jedes Mitglied<br>darf austreten'], [A.inD, DOWN0, '2/3', 'Mehrheit in Bundestag und Bundesrat,<br>nach Ansicht vieler Juristen'],
  [A.denn + 0.2, A.inst - 0.05, 'rund 50 %', 'der deutschen Exporte gehen<br>in andere EU-Länder'],
  [A.um + 0.1, N690 - 0.05, '−5,6 %', 'Wirtschaftsleistung nach fünf Jahren'], [N690, A.jobs - 0.03, '690 Mrd. €', 'weniger Wirtschaftsleistung,<br>in fünf Jahren zusammengerechnet'],
  [A.jobs, S.s6, '2,5 Mio.', 'Jobs weniger, schätzt die Studie'], [A.n131 - 0.05, A.etwa157 - 0.03, '13,1 Mrd. €', 'Nettobeitrag Deutschlands 2024'], [A.etwa157, A.ueber - 0.03, '157 €', 'pro Kopf im Jahr']];
const SRCS = [[-1, S.s2, 'Quellen: IW Köln (IW-Trends 2/2024), bpb · Modell vereinfacht'], [S.s2, S.s4, 'Quellen: Art. 50 EUV, Art. 23 und 79 GG, LTO, Uni Erfurt · Modell vereinfacht'],
  [S.s4, S.s5, 'Quelle: EU-Roamingverordnung · Modell vereinfacht'], [S.s5, S.s6, 'Quellen: Destatis, IW Köln (IW-Trends 2/2024) · Verlauf vereinfacht'],
  [S.s6, S.s7, 'Quellen: bpb, IW Köln · Stand 15.12.2026 · Modell vereinfacht'], [S.s7, OUT0, 'Quellen: IW Köln, bpb, Destatis · Stand 15.12.2026 · Modell vereinfacht']];
const SUBS = (() => {const groups = ['Was wäre, wenn Deutschland', 'aus der EU austritt?', 'Es würde 13 Milliarden Euro', 'im Jahr sparen', 'und laut einer Studie', 'gut zehnmal so viel verlieren.', 'Hier ist die Rechnung.',
  'Erlaubt wäre das nach Artikel 50', 'des EU-Vertrags,', 'in Deutschland bräuchte es dafür', 'aber wohl eine Zweidrittelmehrheit.', 'Das würdest du merken:', 'An der Grenze könnten wieder', 'Zollkontrollen kommen,',
  'und viele Waren', 'könnten teurer werden.', 'Kostenloses Roaming wäre', 'nicht mehr garantiert,', 'und wer in Spanien arbeiten will,', 'bräuchte womöglich eine Genehmigung.',
  'Am härtesten träfe es die Wirtschaft,', 'denn rund die Hälfte', 'der deutschen Exporte', 'geht in andere EU-Länder.', 'Das Institut der deutschen Wirtschaft', 'schätzt, dass die Wirtschaftsleistung', 'nach fünf Jahren',
  'um 5,6 Prozent niedriger läge.', 'Zusammengerechnet wären das', 'rund 690 Milliarden Euro', 'und etwa zweieinhalb Millionen Jobs.', 'Sparen würde Deutschland', 'seinen Nettobeitrag:',
  '2024 zahlte es 13,1 Milliarden Euro', 'mehr an die EU, als zurückkam,', 'etwa 157 Euro pro Kopf.', 'Über fünf Jahre sind das', 'rund 65 Milliarden.', 'Der geschätzte Schaden', 'wäre gut zehnmal so groß.',
  'Was meinst du:', 'Stünde Deutschland ohne die EU', 'besser oder schlechter da?', 'Schreib es in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
const SUB_HIDE = new Set(['Hier ist die Rechnung.', 'Das würdest du merken:', 'Was meinst du:']);   // dieselben Worte stehen dort schon groß als Titel, deshalb kein Untertitel
let lastT = '', lastN = '', lastS = '', lastR = '';
function texts(v) {
  const t = TITLES.find(x => v >= x[0] && v < x[1]); if ((t ? t[2] : '') !== lastT) {lastT = t ? t[2] : ''; titleEl.innerHTML = lastT;} titleEl.style.opacity = t ? fadeIn(v, t[0], t[1]) : 0;
  const n = NUMS.find(x => v >= x[0] && v < x[1]); if (n) {const big = n[2] === '690 Mrd. €' ? Math.round(690 * eo(seg(v, N690, A.n690E - 0.2))) + ' Mrd. €' : n[2], h = big + '<small>' + n[3] + '</small>'; if (h !== lastN) {lastN = h; numEl.innerHTML = h;}} numEl.style.opacity = n ? fadeIn(v, n[0], n[1]) : 0;
  const s = SUBS.find(x => v >= x[0] && v < x[1]); if ((s ? s[2] : '') !== lastS) {lastS = s ? s[2] : ''; subEl.textContent = lastS;} subEl.style.opacity = s && v < Q_CARD && !SUB_HIDE.has(s[2]) ? 1 : 0;   // ab der Frage-Karte steht der Text in der Karte
  const r = SRCS.find(x => v >= x[0] && v < x[1]); if ((r ? r[2] : '') !== lastR) {lastR = r ? r[2] : ''; srcEl.textContent = lastR;} srcEl.style.opacity = v < OUT0 ? 1 : 0;
  dimEl.style.opacity = Math.max(seg(v, A.inst + 0.02, A.inst + 0.35) * (v < S.s6 ? 1 : 0), seg(v, A.ueber, A.ueber + 0.3) * (v < S.s7 ? 1 : 0));   // bleibt bis zum harten Schnitt
  tsT.style.opacity = tsB.style.opacity = v >= S.s4 && v < S.s5 ? 1 : 0;}

// ------------------------------------------------------------------ Große, minimalistische Datenvisualisierungen (2D); Texte seit Fassung 2 deutlich größer (Handy)
const F8 = s => `800 ${s}px "Inter Tight"`, P6 = s => `600 ${s}px Poppins`, P5 = s => `500 ${s}px Poppins`;
const rr = (g, x, y, w, h, r, c) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, Math.max(0.1, h), r); g.fill();};
const INK = '#141826', GREY = '#4a4f5e', NAVY = '#2f3c66', GOLD = '#e9b53f', CARD = 'rgba(255,255,255,.95)';
const CARD_UP = -52;   // Karten der Grenz-Szene: Abstand zum „ZOLL“-Schild
const card = (g, a, y0, h, t0) => {const dy = (1 - eo(seg(g._v, t0, t0 + 0.4))) * 30; g.globalAlpha = a; rr(g, 80, y0 + dy, 920, h, 34, CARD); return dy;};
function viz(v) {const g = vg; g._v = v; g.clearRect(0, 0, W, H);
  // A: Zweidrittelmehrheit in Bundestag (420 von 630) und Bundesrat (46 von 69)
  let a = fadeIn(v, A.inD + 0.1, DOWN0, 0.3); if (a > 0) {g.save(); const dy = card(g, a, 492, 268, A.inD + 0.1);
    [[A.inD + 0.3, 'Bundestag', '420 von 630'], [A.inD + 1.15, 'Bundesrat', '46 von 69']].forEach(([t0, lab, line], k) => {const u = eio(seg(v, t0, t0 + 0.8)), y = 546 + dy + k * 116, X0 = 124, BW = 832;
      g.globalAlpha = a * sm(seg(v, t0 - 0.25, t0 + 0.1)); T(g, lab, X0, y, F8(50), INK, 'left'); T(g, line, X0 + BW, y + 2, P6(36), GREY, 'right');
      rr(g, X0, y + 36, BW, 34, 17, 'rgba(47,60,102,.14)'); rr(g, X0, y + 36, Math.max(34, BW * 2 / 3 * u), 34, 17, NAVY);
      const m = sm(seg(v, t0 + 0.6, t0 + 0.9)); if (m > 0) {g.globalAlpha = a * m; rr(g, X0 + BW * 2 / 3 - 2.5, y + 28, 5, 50, 2.5, INK); T(g, '2/3', X0 + BW * 2 / 3 + 16, y + 54, F8(32), INK, 'left');}});
    g.restore();}
  // B: Roaming heute in der EU ohne Aufpreis; ohne EU wäre das nicht mehr garantiert
  a = fadeIn(v, A.roam + 0.05, A.wer - 0.05, 0.3); if (a > 0) {g.save(); g.translate(0, CARD_UP); const two = eio(seg(v, A.nicht - 0.15, A.nicht + 0.25)), dy = card(g, a, 530, lerp(206, 352, two), A.roam + 0.05);   // die Karte wächst erst mit der zweiten Zeile
    const u = eo(seg(v, A.roam + 0.15, A.roam + 0.55)); g.globalAlpha = a * u; const y = 634 + dy + (1 - u) * 16;
    T(g, '0 €', 130, y + 6, F8(124), INK, 'left'); T(g, 'Roaming-Aufpreis', 430, y - 24, F8(50), INK, 'left'); T(g, 'in der EU seit 2017', 430, y + 34, P5(36), GREY, 'left');
    const q = back(seg(v, A.nicht, A.nicht + 0.4)); if (q > 0) {g.globalAlpha = a * Math.min(1, q * 1.5); g.translate(540, 800 + dy); g.scale(0.9 + 0.1 * q, 0.9 + 0.1 * q); rr(g, -410, -52, 820, 104, 26, NAVY); T(g, 'Ohne EU: nicht mehr garantiert', 0, 4, F8(48), '#ffffff');}
    g.restore();}
  // C: Antrag auf Arbeitserlaubnis mit Stempel „in Prüfung“ bei „Genehmigung“
  a = fadeIn(v, A.wer + 0.05, S.s5, 0.3) * (v < S.s5 ? 1 : 0); if (a > 0) {g.save(); g.translate(0, CARD_UP); const dy = card(g, a, 530, 352, A.wer + 0.05);
    T(g, 'Antrag auf Arbeitserlaubnis', 130, 606 + dy, F8(56), INK, 'left'); T(g, 'Spanien · Ministerium für Arbeit', 130, 664 + dy, P5(36), GREY, 'left');
    rr(g, 130, 712 + dy, 112, 134, 14, 'rgba(47,60,102,.14)'); g.fillStyle = 'rgba(47,60,102,.35)'; g.beginPath(); g.arc(186, 760 + dy, 24, 0, PI * 2); g.fill(); rr(g, 150, 794 + dy, 72, 38, 19, 'rgba(47,60,102,.35)');
    [0.9, 0.7, 0.8, 0.5].forEach((f, k) => rr(g, 290, 722 + dy + k * 34, 610 * f, 16, 8, 'rgba(20,24,38,.12)'));
    const st = seg(v, A.geneh + 0.1, A.geneh + 0.28); if (st > 0) {g.save(); g.globalAlpha = a * Math.min(1, st * 1.6) * 0.94; g.translate(680, 778 + dy); g.rotate(-0.12); const k = 1 + 0.35 * (1 - eo(st)); g.scale(k, k);
      g.lineWidth = 8; g.strokeStyle = NAVY; g.beginPath(); g.roundRect(-218, -60, 436, 120, 18); g.stroke(); T(g, 'IN PRÜFUNG', 0, 5, F8(64), NAVY); g.restore();}
    g.restore();}
  // D: Studie des IW Köln: Wirtschaftsleistung mit EU und nach einem Austritt, Lücke −5,6 % nach fünf Jahren, Fläche dazwischen = 690 Mrd. € zusammengerechnet
  a = fadeIn(v, A.inst + 0.1, A.jobs + 0.1, 0.3); if (a > 0) {g.save(); g.globalAlpha = a;
    const X0 = 130, X1 = 830, Y0 = 1260, vy = q => Y0 - (q - 98) * 64, xt = t => X0 + (X1 - X0) * t / 5;
    const base = t => 100 + 1.2 * t, dex = t => base(t) * (1 - 0.056 * Math.pow(t / 5, 0.85));
    rr(g, X0, Y0 + 24, X1 - X0, 4, 2, 'rgba(255,255,255,.6)');
    for (let t = 0; t <= 5; t++) {rr(g, xt(t) - 2, Y0 + 14, 4, 22, 2, 'rgba(255,255,255,.6)');} T(g, 'heute', X0, Y0 + 72, P6(34), 'rgba(255,255,255,.9)'); T(g, 'nach 5 Jahren', X1, Y0 + 72, P6(34), 'rgba(255,255,255,.9)');
    const draw = eio(seg(v, A.inst + 0.4, A.um - 0.3)), area_ = eio(seg(v, N690 + 0.05, A.n690E));
    if (area_ > 0) {g.fillStyle = 'rgba(233,181,63,.62)'; g.beginPath(); const tE = 5 * area_; for (let k = 0; k <= 60; k++) {const t = tE * k / 60; g.lineTo(xt(t), vy(base(t)));} for (let k = 60; k >= 0; k--) {const t = tE * k / 60; g.lineTo(xt(t), vy(dex(t)));} g.closePath(); g.fill();}
    const line = (f, col, w) => {g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); const tE = 5 * draw; for (let k = 0; k <= 80; k++) {const t = tE * k / 80; if (k) g.lineTo(xt(t), vy(f(t))); else g.moveTo(xt(t), vy(f(t)));} g.stroke();};
    if (draw > 0) {line(base, '#ffffff', 16); line(dex, GOLD, 16);
      const lab = sm(seg(v, A.um - 0.7, A.um - 0.3)); g.globalAlpha = a * lab; T(g, 'mit EU', X1 + 22, vy(base(5)) - 6, F8(46), '#fff', 'left'); T(g, 'Austritt', X1 + 22, vy(dex(5)) + 8, F8(46), GOLD, 'left');}
    const gap = sm(seg(v, A.um + 0.2, A.um + 0.55)); if (gap > 0) {g.globalAlpha = a * gap; const yA = vy(base(5)) + 16, yB = vy(dex(5)) - 16; rr(g, X1 - 2.5, yA, 5, yB - yA, 2.5, '#fff');
      rr(g, X1 - 16, yA - 2.5, 32, 5, 2.5, '#fff'); rr(g, X1 - 16, yB - 2.5, 32, 5, 2.5, '#fff'); T(g, '−5,6 %', X1 - 30, (yA + yB) / 2, F8(56), '#fff', 'right');}
    const ar = sm(seg(v, A.n690E - 0.35, A.n690E + 0.05)); if (ar > 0) {g.globalAlpha = a * ar; T(g, '690 Mrd. €', xt(3.35), (vy(base(3.4)) + vy(dex(3.4))) / 2 + 4, F8(42), INK);}
    g.restore();}
  // D2: 2,5 Millionen Jobs als 25 Figuren (jede steht für 100.000 Jobs), sie färben sich nacheinander gold
  a = fadeIn(v, A.jobs + 0.1, S.s6, 0.3) * (v < S.s6 ? 1 : 0); if (a > 0) {g.save(); const n = 25 * eo(seg(v, A.jobs + 0.35, A.jobs + 1.75));
    for (let k = 0; k < 25; k++) {const cx = 230 + (k % 5) * 155, cy = 720 + Math.floor(k / 5) * 118, f = clamp(n - k), pop = 0.9 + 0.1 * back(f), col = f > 0 ? GOLD : 'rgba(255,255,255,.3)';
      g.save(); g.globalAlpha = a * (f > 0 ? 1 : 0.9); g.translate(cx, cy); g.scale(pop, pop); g.fillStyle = col; g.beginPath(); g.arc(0, -30, 19, 0, PI * 2); g.fill(); rr(g, -31, -5, 62, 62, 24, col); g.restore();}
    g.globalAlpha = a; T(g, '1 Figur = 100.000 Jobs', 540, 1332, P6(36), 'rgba(255,255,255,.92)'); g.restore();}
  // E: Ersparnis (5 × 13,1 Mrd. €) gegen geschätzten Schaden (690 Mrd. €)
  a = fadeIn(v, A.ueber + 0.05, S.s7, 0.3) * (v < S.s7 ? 1 : 0); if (a > 0) {g.save(); const X0 = 120, BW = 840, rows = [[A.ueber + 0.3, 'Ersparnis', '5 × 13,1 Mrd. € Nettobeitrag', 65.5, '65,5 Mrd. €', 'rgba(255,255,255,.9)'], [A.der + 0.1, 'Geschätzter Schaden', 'IW Köln, fünf Jahre zusammengerechnet', 690, '690 Mrd. €', GOLD]];
    rows.forEach(([t0, lab, line, val, txt, col], k) => {const u = eo(seg(v, t0, t0 + 0.8)), y = 660 + k * 256; g.globalAlpha = a * sm(seg(v, t0 - 0.2, t0 + 0.1));
      T(g, lab, X0, y, F8(56), '#fff', 'left'); T(g, line, X0, y + 52, P5(33), 'rgba(255,255,255,.86)', 'left'); rr(g, X0, y + 90, Math.max(10, BW * val / 690 * u), 104, 10, col);
      const w = Math.max(10, BW * val / 690 * u), al = g.globalAlpha;   // langer Balken: Zahl von Anfang an innen am rechten Ende (springt nicht um); kurzer Balken: Zahl rechts daneben
      if (val > 300) {g.globalAlpha = al * sm(seg(w, 330, 430)); T(g, txt, X0 + w - 24, y + 145, F8(60), INK, 'right');} else if (u > 0.3) T(g, txt, X0 + w + 22, y + 145, F8(60), '#fff', 'left');
      g.globalAlpha = al;});
    const f = back(seg(v, A.gut2, A.gut2 + 0.35)); if (f > 0) {g.globalAlpha = a * Math.min(1, f); g.translate(X0, 1232); g.scale(0.85 + 0.15 * Math.min(1, f), 0.85 + 0.15 * Math.min(1, f)); T(g, 'gut 10-mal', 0, 0, F8(116), GOLD, 'left'); T(g, 'so viel Schaden wie Ersparnis', 4, 88, F8(44), '#fff', 'left');} g.restore();}
  // F: Frage an die Zuschauer, zwei große Antwort-Kacheln: ein Wort reicht als Kommentar
  a = fadeIn(v, Q_CARD, OUT0 + 0.3, 0.3); if (a > 0) {g.save(); g.globalAlpha = a; const y0 = 930 + (1 - eo(seg(v, Q_CARD, Q_CARD + 0.5))) * 40; rr(g, 80, y0, 920, 190, 34, CARD);
    T(g, 'Stünde Deutschland ohne die EU', 540, y0 + 66, F8(50), INK); T(g, 'besser oder schlechter da?', 540, y0 + 126, F8(50), INK);
    [[A.besser, 80, 'BESSER', NAVY, '#ffffff'], [A.schlechter, 560, 'SCHLECHTER', GOLD, INK]].forEach(([t0, x, txt, bg, fg]) => {const q = back(seg(v, t0, t0 + 0.4)); if (q <= 0) return;
      g.save(); g.globalAlpha = a * Math.min(1, q * 1.5); g.translate(x + 220, y0 + 330); g.scale(0.8 + 0.2 * q, 0.8 + 0.2 * q); rr(g, -220, -95, 440, 190, 30, bg); T(g, txt, 0, 4, F8(txt.length > 7 ? 60 : 70), fg); g.restore();});
    g.globalAlpha = a * seg(v, A.schreib + 0.05, A.schreib + 0.45); rr(g, 240, y0 + 478, 600, 88, 44, 'rgba(20,24,38,.82)'); T(g, 'Schreib es in die Kommentare', 540, y0 + 524, P6(36), '#ffffff'); g.restore();}}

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
function setT(v) {GERM(v);
  BORDER.visible = v >= S.s4 && v < S.s5; thinRim(BORDER.visible); GERM(v); setBorder(v);
  for (const d of DET) d.visible = !BORDER.visible; spin(v);   // in der Nahaufnahme steht das feinere Modell des Grenzübergangs
  setArcs(v, A.denn + 0.25, v >= S.s5 && v < S.s6); coins(v);
  camAt(v); texts(v); viz(v); outro(v);}
if (Q.has('clean')) ['ov', 'viz', 'tsT', 'tsB', 'dim', 'shade', 'shadeT', 'end'].forEach(id => document.getElementById(id).style.display = 'none');
// Prüfung der Fahrzeugabstände (keine Überlappung in der Schlange)
{let worst = 1; for (let v = S.s4; v < S.s5; v += 0.02) for (const lane of [1, -1]) {const L = VEH.filter(c => c.dir === lane); for (let k = 1; k < L.length; k++) {const gap = lane * (L[k - 1].x(v) - L[k].x(v)) - (L[k - 1].len + L[k].len) / 2; worst = Math.min(worst, gap);}}
  window.VEHGAP = worst; if (worst < 0.002) console.error('Fahrzeuge zu dicht', worst);}
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT; window.SHOTS = SHOTS.map(s => s[0]); window.ANCH = {A, S, DOWN0, DOWN1, OUT0, END_V, Q_CARD};
window.DBG = {renderer, scene, cam, THREE};
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
window.renderFrame = f => {const v = f / FPSQ - VO; setT(v); renderer.render(scene, cam);};
{const v0 = Q.has('t') ? +Q.get('t') : 0; setT(v0); renderer.render(scene, cam);} window.ready = true;
