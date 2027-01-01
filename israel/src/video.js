// „Israels neuer Ministerpräsident“ (Stand 11.12.2026), erzählt zu Toms Stimme (Take 2, voice/words.json).
// Look: Knesset als detailreiches Architekturmodell (knesset.js, Sand & Navy, Kontrast k=2) vor einem Himmel mit Verlauf (?sky=1 Abendrot, 2 Blaue Stunde, 3 heller Tag).
// Wunsch vom 11.12.2026: mehr Abwechslung, also Nahaufnahmen vom Rednerpult, eine Fahrt über die Sitzreihen, Wechsel zwischen Gesamt- und Detailansicht,
// animierte Balkendiagramme und kurze Zooms bei wichtigen Zahlen. Dazu große, minimalistische Datenvisualisierungen und schnelles journalistisches Erzählen.
// Schrift und Platzierung wie in den früheren Videos, kein Logo unten links, schlichte 2D-Outro. Rot nur für die 61-Linie (roter Faden) und die Outro.
// v = Stimm-Zeit (voice/words.json). ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render.
import {THREE, fitCam, V3, PI, boxPts, T} from './common.js';
import {buildKnesset} from './knesset.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, W = 1080, H = 1920, SKY = Q.get('sky') || '2';
const M = await buildKnesset({p: '1', k: '2', sky: SKY});
const {renderer, scene, cam, PAL, SKYDEF, drawSky, moveCars, seats, col, setSeat, seatsDone, hallC, BX, BZ0, BZ1, govTable, LECT, flag} = M;
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const sm = u => u * u * (3 - 2 * u), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, eo = u => 1 - Math.pow(1 - u, 3);
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const OUT0 = 84.6, END_V = 87.6;
cam.near = 0.02; cam.updateProjectionMatrix();

// ------------------------------------------------------------------ Kamera: Posen und Einstellungen (Schnitte zwischen Gesamt- und Detailansicht)
const tmpCam = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
function fitPose(pts, az, el, band, fov = 26) {tmpCam.fov = fov; tmpCam.updateProjectionMatrix(); fitCam(tmpCam, pts, az, el, band);
  const c = new THREE.Box3().setFromPoints(pts).getCenter(V3(0, 0, 0)), dir = V3(0, 0, -1).applyQuaternion(tmpCam.quaternion);
  return {p: tmpCam.position.clone(), t: tmpCam.position.clone().addScaledVector(dir, c.clone().sub(tmpCam.position).dot(dir)), fov};}
const orbit = (t, az, el, d, fov = 30) => {const A = az * PI / 180, E = el * PI / 180; return {p: V3(t.x + d * Math.cos(E) * Math.sin(A), t.y + d * Math.sin(E), t.z + d * Math.cos(E) * Math.cos(A)), t: t.clone(), fov};};
const mix = (a, b, u) => ({p: a.p.clone().lerp(b.p, u), t: a.t.clone().lerp(b.t, u), fov: lerp(a.fov, b.fov, u)});
const BLD = boxPts(-BX, BX, 0, 0.74, BZ0, BZ1 + 0.1), HALL = boxPts(-1.12, 1.12, 0, 0.2, -1.15, 0.3);
const LT = LECT.clone().add(V3(0, 0.06, 0)), GOV = V3(0, 0.1, -0.44);
const P = {
  hookA: fitPose(BLD, -22, 53, {x0: 90, x1: 990, y0: 660, y1: 1390}), hookB: fitPose(BLD, -14, 53, {x0: 0, x1: 1080, y0: 560, y1: 1440}),
  lecA: orbit(LT, 20, 13, 0.42), lecB: orbit(LT, 8, 10, 0.32),
  orbA: fitPose(BLD, -40, 55, {x0: 60, x1: 1020, y0: 600, y1: 1380}), orbB: fitPose(BLD, 8, 56, {x0: 60, x1: 1020, y0: 600, y1: 1380}),
  topA: fitPose(HALL, -10, 68, {x0: 50, x1: 1030, y0: 700, y1: 1400}), topB: fitPose(HALL, 6, 66, {x0: 30, x1: 1050, y0: 690, y1: 1400}),
  lecSA: orbit(LT, -40, 14, 0.38), lecSB: orbit(LT, -18, 11, 0.3),
  shoA: {p: V3(-0.03, 0.235, -0.99), t: V3(0.02, 0.06, -0.7), fov: 54}, shoB: {p: V3(-0.022, 0.228, -0.975), t: V3(0.025, 0.055, -0.7), fov: 52},   // hinter dem Redner über den Kopf in den Saal
  dealA: {p: V3(-1.75, 0.16, 2.0), t: V3(-0.452, 0.3, 1.064), fov: 48}, dealB: {p: V3(-1.68, 0.15, 1.97), t: V3(-0.409, 0.31, 0.998), fov: 46},   // Menora vorn, Parlament dahinter (Wunsch vom 11.12.2026)
  endA: fitPose(HALL, -10, 60, {x0: 40, x1: 1040, y0: 560, y1: 1380}), endB: fitPose(BLD, -20, 50, {x0: 130, x1: 950, y0: 560, y1: 1050})};
// [Start, Pose(v)]; ein Wechsel in dieser Liste ist ein harter Schnitt. Wunsch vom 11.12.2026: wenige, lange Einstellungen, keine Fahrt über die Sitzreihen, keine Zooms bei Zahlen
const SHOTS = [
  [-1, v => mix(P.hookA, P.hookB, sm(seg(v, 0, 5.7)))],                                    // Gesamtansicht, Fahrt heran
  [5.7, v => mix(P.lecA, P.lecB, sm(seg(v, 5.7, 14.4)))],                                   // Nahaufnahme Rednerpult
  [14.4, v => mix(P.orbA, P.orbB, sm(seg(v, 14.4, 32.88)))],                                // lange, ruhige Gesamtansicht (unter den Diagrammen)
  [32.88, v => mix(P.topA, P.topB, sm(seg(v, 32.88, 51.16)))],                              // Saal von oben: die Sitze erzählen die Mehrheit
  [51.16, v => mix(P.dealA, P.dealB, sm(seg(v, 51.16, 59.88)))],                            // draußen: Menora vorn, Parlament dahinter (Wunsch vom 11.12.2026: hier keine Sitze)
  [59.88, v => mix(P.lecSA, P.lecSB, sm(seg(v, 59.88, 69.0)))],                             // Rednerpult von der Seite
  [69.0, v => mix(P.shoA, P.shoB, sm(seg(v, 69.0, 78.24)))],                                // über die Schulter des Redners in den Saal
  [78.24, v => mix(P.endA, P.endB, eio(seg(v, 78.24, 82.2)))]];                             // zurück zum ganzen Modell
const CLOSE = Q.has('clip') ? [[51.16, 78.24]] : [[5.7, 14.4], [51.16, 78.24]];     // Tilt-Shift bei Nahaufnahmen (der Higgsfield-Clip 5,7–14,4 s hat seine eigene Unschärfe)
const PUNCH = [];   // Zooms bei Zahlen auf Wunsch weggelassen
const punch = v => PUNCH.reduce((s, tp) => {const x = v - tp; return s + (x < 0 ? 0 : x < 0.12 ? sm(x / 0.12) : Math.exp(-(x - 0.12) / 0.32));}, 0);
// nur zum Ausprobieren: ?pose=shoA&dp=x,y,z&dt=x,y,z&df=fov ersetzt eine Pose; ?clean=1 blendet Schrift, Diagramme und Unschärfe aus (Startbilder für Higgsfield)
if (Q.has('pose')) {const f = k => V3(...Q.get(k).split(',').map(Number)); P[Q.get('pose')] = {p: f('dp'), t: f('dt'), fov: +(Q.get('df') || 40)};}
function camAt(v) {let k = 0; while (k < SHOTS.length - 1 && v >= SHOTS[k + 1][0]) k++; const ps = SHOTS[k][1](v), b = Math.min(1, punch(v));
  cam.position.copy(ps.t).addScaledVector(ps.p.clone().sub(ps.t), 1 - 0.07 * b); cam.fov = ps.fov; cam.updateProjectionMatrix(); cam.lookAt(ps.t); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ Sitzfarben im Lauf der Geschichte
const BASE = col.map(c => new THREE.Color(c)), WHITE = new THREE.Color(PAL.free), DIM = new THREE.Color(0xcfcac2), GREY = new THREE.Color(0x8d93a3), RAAM = new THREE.Color(PAL.raam);
const COAL_N = 54, ABST = [101, 112], RAAM_I = [112, 120], UTJ_I = [47, 54], _cc = new THREE.Color();
function seatColors(v) {
  const reset = seg(v, 35.25, 35.6) * (1 - seg(v, 59.6, 59.88));   // ab „Für eine Mehrheit …“ erst einmal alle Sitze weiß, später wieder normal
  for (let i = 0; i < 120; i++) {_cc.copy(BASE[i]);
    if (reset > 0) {_cc.lerp(WHITE, reset);
      if (i < COAL_N) _cc.lerp(BASE[i], sm(seg(v, 39.72 + i / COAL_N * 1.9, 39.92 + i / COAL_N * 1.9)));
      if (i >= RAAM_I[0]) _cc.lerp(RAAM, sm(seg(v, 44.24 + (i - RAAM_I[0]) * 0.09, 44.5 + (i - RAAM_I[0]) * 0.09)));
      if (i >= ABST[0] && i < ABST[1]) _cc.lerp(GREY, sm(seg(v, 49.16 + (i - ABST[0]) * 0.05, 49.4 + (i - ABST[0]) * 0.05)) * (1 - seg(v, 50.8, 51.16)));}
    setSeat(i, _cc);}
  seatsDone();}

// Regierungstisch kippelt bei „stürzen“ (dreht sich um seine Unterkante, die tiefere Ecke bleibt auf dem Boden)

// ------------------------------------------------------------------ Texte im Bild
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), vizEl = $('viz'), vg = vizEl.getContext('2d'), dimEl = $('dim'), tsT = $('tsT'), tsB = $('tsB'), shadeT = $('shadeT');
$('shade').style.background = `linear-gradient(to bottom,rgba(${SKYDEF.top},.55) 0,rgba(${SKYDEF.top},0) 560px),linear-gradient(to top,rgba(8,12,24,.92) 0,rgba(8,12,24,.74) 330px,rgba(8,12,24,.32) 470px,rgba(8,12,24,0) 620px)`;
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const TITLES = [[-1, 2.9, 'Israels neuer<br>Regierungschef'], [5.7, 14.35, 'Gadi Eisenkot<small>Generalstabschef der Armee 2015 bis 2019</small>'],
  [14.4, 19.8, 'Dritter Ex-Armeechef<br>an der Spitze'], [19.84, 22.95, 'Gewählt am<br>10. Dezember<small>von der Knesset, dem Parlament Israels</small>'],
  [25.76, 28.88, 'Ende der<br>Ära Netanjahu'], [32.88, 35.35, 'Wie geht das<br>ohne Mehrheit?'],
  [43.0, 48.4, 'Ra\'am stimmt mit Ja<small>obwohl die arabische Partei nicht mitregiert</small>'],
  [51.16, 56.55, 'Umstrittener Deal<small>mit der ultraorthodoxen Partei<br>Vereinigtes Tora-Judentum</small>'], [56.6, 59.83, 'Ausnahmen vom<br>Wehrdienst<small>für Religionsstudenten</small>'],
  [59.88, 63.23, 'Früher scharf<br>kritisiert<small>hat Eisenkot genau so ein Gesetz</small>'], [69.0, 74.99, 'Seine Versprechen'],
  [75.04, 78.2, 'Netanjahu will<br>ihn stürzen<small>so schnell wie möglich</small>'], [78.24, OUT0, 'Was ist eure<br>Meinung?']];
const NUMS = [[2.96, 5.65, '54 von 120', 'Sitze hat seine Koalition. Für eine Mehrheit braucht man 61.'], [23.0, 25.72, '58 : 50', 'Stimmen bei der Wahl in der Knesset'],
  [28.93, 32.83, '19+ Jahre', 'hat Netanjahu Israel regiert, länger als jeder andere'], [35.4, 39.1, '61 von 120', 'Sitzen braucht man für eine Mehrheit'],
  [39.16, 42.96, '54 von 120', 'Sitze hat Eisenkots Koalition aus fünf Parteien'], [48.44, 51.1, '11', 'Abgeordnete haben sich enthalten'],
  [63.28, 68.95, 'COUNT', 'ultraorthodoxe Soldaten in zwei Jahren erwartet Eisenkot trotzdem']];
const SRCS = [[-1, 19.84, 'Quellen: Times of Israel, ABC News, CNN · Modell vereinfacht'], [19.84, 32.88, 'Quellen: Times of Israel, ZDFheute, dpa, Liste der Regierungschefs Israels · Modell vereinfacht'],
  [32.88, 51.16, 'Quellen: dpa, TRT World, JFeed, Al Jazeera · Sitzordnung vereinfacht'], [51.16, 69.0, 'Quellen: Times of Israel, Ynet · Stand 11.12.2026'],
  [69.0, OUT0, 'Quellen: Times of Israel, dpa · Stand 11.12.2026 · Modell vereinfacht']];
const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBS = (() => {const groups = ['Israel hat einen neuen Ministerpräsidenten,', 'und er hat nicht einmal eine eigene Mehrheit.', 'Er heißt Gadi Eisenkot', 'und war von 2015 bis 2019',
  'Chef der israelischen Armee.', 'Im Gazakrieg hat er seinen Sohn verloren.', 'Nach Jitzchak Rabin und Ehud Barak', 'ist er der dritte frühere Armeechef', 'an der Spitze des Landes.',
  'Am 10. Dezember hat ihn das Parlament,', 'die Knesset, mit 58 zu 50 Stimmen gewählt.', 'Damit endet die Ära Netanjahu,', 'der Israel insgesamt mehr als 19 Jahre regiert hat,',
  'länger als jeder andere.', 'Aber wie geht das ohne Mehrheit?', 'Für eine Mehrheit braucht man', '61 von 120 Sitzen.', 'Eisenkots Koalition aus fünf Parteien', 'hat nur 54.',
  'Geschafft hat er es,', 'weil die arabische Partei Ra\'am', 'mit Ja gestimmt hat,', 'obwohl sie nicht mitregiert,', 'und weil sich 11 Abgeordnete enthalten haben.',
  'Dazu kommt ein umstrittener Deal:', 'Die ultraorthodoxe Partei Vereinigtes Tora-Judentum', 'bekommt Ausnahmen vom Wehrdienst', 'für Religionsstudenten.',
  'Genau so ein Gesetz hatte Eisenkot', 'früher scharf kritisiert.', 'Er sagt, so kämen trotzdem', 'rund 10.000 ultraorthodoxe Soldaten', 'in zwei Jahren dazu.',
  'Versprochen hat er eine staatliche Untersuchung', 'zum 7. Oktober', 'und einen harten Kurs gegen den Iran.', 'Netanjahu will die Regierung', 'möglichst schnell stürzen.',
  'Was ist eure Meinung?', 'Kann eine Regierung ohne eigene Mehrheit lange halten?', 'Schreibt es in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
let lastT = '', lastN = '', lastS = '', lastR = '';
function texts(v) {
  const t = TITLES.find(x => v >= x[0] && v < x[1]); if ((t ? t[2] : '') !== lastT) {lastT = t ? t[2] : ''; titleEl.innerHTML = lastT;} titleEl.style.opacity = t ? fadeIn(v, t[0], t[1]) : 0;
  const n = NUMS.find(x => v >= x[0] && v < x[1]);
  if (n) {const big = n[2] === 'COUNT' ? Math.round(10000 * eo(seg(v, 63.4, 65.6))).toLocaleString('de-DE') : n[2], h = big + '<small>' + n[3] + '</small>'; if (h !== lastN) {lastN = h; numEl.innerHTML = h;}}
  numEl.style.opacity = n ? fadeIn(v, n[0], n[1]) : 0; numEl.style.transform = `scale(${1 + 0.09 * Math.min(1, punch(v))})`;
  const s = SUBS.find(x => v >= x[0] && v < x[1]); if ((s ? s[2] : '') !== lastS) {lastS = s ? s[2] : ''; subEl.textContent = lastS;} subEl.style.opacity = s && v < 79.55 ? 1 : 0;   // ab der Frage-Karte steht der Text in der Karte
  const r = SRCS.find(x => v >= x[0] && v < x[1]); if ((r ? r[2] : '') !== lastR) {lastR = r ? r[2] : ''; srcEl.textContent = lastR;} srcEl.style.opacity = v < OUT0 ? 1 : 0;
  dimEl.style.opacity = Math.max(fadeIn(v, 14.45, 19.84, 0.3), fadeIn(v, 23.0, 25.76, 0.3), fadeIn(v, 26.9, 32.88, 0.3));
  const close = CLOSE.some(([a, b]) => v >= a && v < b) ? 1 : 0; tsT.style.opacity = tsB.style.opacity = close;
  shadeT.style.opacity = v >= 51.16 && v < 78.24 ? 1 : 0;}   // helle Nahaufnahmen: oben etwas dunkler, damit Titel und Unterzeile lesbar bleiben (wechselt nur mit den Schnitten)

// ------------------------------------------------------------------ Große, minimalistische Datenvisualisierungen (2D)
const F8 = s => `800 ${s}px "Inter Tight"`, P6 = s => `600 ${s}px Poppins`, P5 = s => `500 ${s}px Poppins`;
const rr = (g, x, y, w, h, r, c) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, Math.max(0.1, h), r); g.fill();};
function viz(v) {const g = vg; g.clearRect(0, 0, W, H);
  // A: dritter früherer Armeechef an der Spitze (Rabin, Barak, Eisenkot)
  let a = fadeIn(v, 14.5, 19.84, 0.3); if (a > 0) {const R_ = [[14.6, 'Jitzchak Rabin', 'Armeechef 1964–1968 · Regierungschef ab 1974'], [15.68, 'Ehud Barak', 'Armeechef 1991–1995 · Regierungschef ab 1999'], [17.07, 'Gadi Eisenkot', 'Armeechef 2015–2019 · Regierungschef seit 2026']];
    R_.forEach(([t0, name, line], k) => {const u = eo(seg(v, t0, t0 + 0.45)); if (u <= 0) return; g.save(); g.globalAlpha = a * u; const y = 770 + k * 200, dx = (1 - u) * 60;
      g.beginPath(); g.arc(178 + dx, y, 58, 0, PI * 2); if (k === 2) {g.fillStyle = '#fff'; g.fill();} else {g.lineWidth = 5; g.strokeStyle = 'rgba(255,255,255,.9)'; g.stroke();}
      T(g, String(k + 1), 178 + dx, y + 4, F8(64), k === 2 ? '#141c33' : '#fff'); T(g, name, 272 + dx, y - 22, F8(58), '#fff', 'left'); T(g, line, 274 + dx, y + 36, P5(29), 'rgba(255,255,255,.82)', 'left'); g.restore();});}
  // B: Abstimmung in der Knesset, 58 Ja, 50 Nein, 11 Enthaltungen, 1 abwesend, dazu die rote Linie bei 61
  a = fadeIn(v, 23.0, 25.76, 0.3); if (a > 0) {const X0 = 330, S = 10.3, B_ = [[23.24, 'Ja', 58, '#ffffff', '#141c33'], [24.24, 'Nein', 50, '#9aa4ba', '#141c33'], [24.64, 'Enthaltung', 11, '#5b6680', '#fff'], [24.9, 'Abwesend', 1, '#46506a', '#fff']];
    g.save(); g.globalAlpha = a; B_.forEach(([t0, lab, n, c, ink], k) => {const y = 760 + k * 130, u = eo(seg(v, t0, t0 + 0.55)), w = n * S * u;
      T(g, lab, 300, y + 36, P6(36), 'rgba(255,255,255,.9)', 'right'); rr(g, X0, y, Math.max(8, w), 72, 12, c);
      if (u > 0.05) {const s = String(Math.round(n * u)); if (w > 140) T(g, s, X0 + w - 18, y + 40, F8(54), ink, 'right'); else T(g, s, X0 + Math.max(8, w) + 18, y + 40, F8(54), '#fff', 'left');}});
    const m = sm(seg(v, 23.7, 24.1)); if (m > 0) {const x = X0 + 61 * S; g.globalAlpha = a * m; g.fillStyle = '#E01E2B'; for (let y = 730; y < 1260; y += 22) g.fillRect(x - 2.5, y, 5, 13);
      T(g, 'Mehrheit 61', x, 706, P6(28), '#fff');} g.restore();}
  // C: Amtszeiten der Regierungschefs, Netanjahu in drei Abschnitten gegen Ben-Gurion
  a = fadeIn(v, 26.9, 32.88, 0.3); if (a > 0) {const X0 = 120, Y = 36, ROWS_ = [[820, 'Benjamin Netanjahu', [[26.96, 3.05, '1996–99'], [27.5, 12.2, '2009–21'], [28.6, 3.95, '2022–26']], 29.3, '19,2'],
      [1090, 'David Ben-Gurion', [[31.12, 5.7, '1948–54'], [31.5, 7.64, '1955–63']], 31.9, '13,3']];
    g.save(); g.globalAlpha = a; for (const [y, name, segs, tv, tot] of ROWS_) {const u0 = seg(v, segs[0][0] - 0.2, segs[0][0] + 0.1); if (u0 <= 0) continue; g.globalAlpha = a * u0;
      T(g, name, X0, y - 46, F8(52), '#fff', 'left'); let x = X0;
      for (const [t0, yrs, lab] of segs) {const u = eo(seg(v, t0, t0 + 0.5)), w = yrs * Y * u; if (u > 0) {rr(g, x, y, w, 84, 10, name.startsWith('Ben') ? '#9aa4ba' : '#ffffff'); if (u > 0.6) T(g, lab, x + yrs * Y / 2, y + 116, P5(25), 'rgba(255,255,255,.75)');} x += yrs * Y + 6;}
      const q = eo(seg(v, tv, tv + 0.4)); if (q > 0) {g.globalAlpha = a * q; T(g, tot, x + 16, y + 34, F8(64), '#fff', 'left'); T(g, 'Jahre', x + 18, y + 80, P6(28), 'rgba(255,255,255,.85)', 'left');}}
    g.restore();}
  // D/E: 120 Sitze als Balken, Koalition füllt sich bis 54, rote Linie bei 61, Ra'am und Enthaltungen am anderen Ende
  a = fadeIn(v, 35.5, 51.1, 0.3); if (a > 0) {g.save(); g.globalAlpha = a; rr(g, 52, 458, 976, 200, 26, 'rgba(10,14,28,.8)'); const X = i => 82 + i * 7.73;
    const n = Math.floor(COAL_N * seg(v, 39.72, 41.62) + 1e-6);
    for (let i = 0; i < 120; i++) {let c = 'rgba(255,255,255,.22)'; if (i < n) c = '#' + BASE[i].getHexString();
      if (i >= RAAM_I[0] && v > 44.24 + (i - RAAM_I[0]) * 0.09) c = '#' + RAAM.getHexString(); if (i >= ABST[0] && i < ABST[1] && v > 49.16 + (i - ABST[0]) * 0.05) c = '#8d93a3'; rr(g, X(i), 518, 5.6, 58, 2.8, c);}
    T(g, '120 Sitze in der Knesset', 82, 492, P6(26), 'rgba(255,255,255,.85)', 'left');
    const m = sm(seg(v, 36.6, 37.0)); if (m > 0) {const x = X(61) - 1.07; g.globalAlpha = a * m; rr(g, x - 2.5, 504, 5, 86, 2, '#E01E2B'); T(g, 'Mehrheit: 61', x, 622, P6(26), '#fff');}
    g.globalAlpha = a; if (n > 0) T(g, 'Koalition ' + n, X(0), 622, P6(26), '#fff', 'left');
    const ra = seg(v, 44.3, 44.6); if (ra > 0) {g.globalAlpha = a * ra; T(g, 'Ra\'am 8: Ja', X(120) - 2, 492, P6(26), '#fff', 'right');}
    const ab = seg(v, 49.2, 49.5); if (ab > 0) {g.globalAlpha = a * ab; T(g, '11 enthalten', X(120) - 2, 622, P6(26), '#fff', 'right');} g.restore();}
  // G: Versprechen als schlichte Karte
  a = fadeIn(v, 69.7, 74.99, 0.3); if (a > 0) {g.save(); g.globalAlpha = a; rr(g, 80, 470, 920, 290, 34, 'rgba(255,255,255,.95)');
    [[70.08, 'Staatliche Untersuchung', 'zum 7. Oktober'], [72.8, 'Harter Kurs', 'gegen den Iran']].forEach(([t0, l1, l2], k) => {const u = eo(seg(v, t0, t0 + 0.4)); if (u <= 0) return; g.globalAlpha = a * u; const y = 545 + k * 130;
      rr(g, 120, y - 30, 60, 60, 16, '#1b2647'); T(g, String(k + 1), 150, y + 3, F8(38), '#fff'); T(g, l1, 210, y - 8, F8(46), '#141826', 'left'); T(g, l2, 210, y + 36, P5(30), '#4a4f5e', 'left');});
    g.restore();}
  // H: Frage an die Zuschauer
  a = fadeIn(v, 79.6, OUT0 + 0.3, 0.3); if (a > 0) {g.save(); g.globalAlpha = a; const y0 = 1080 + (1 - eo(seg(v, 79.6, 80.1))) * 40; rr(g, 80, y0, 920, 280, 34, 'rgba(255,255,255,.95)');
    T(g, 'Kann eine Regierung ohne', 540, y0 + 70, F8(50), '#141826'); T(g, 'eigene Mehrheit lange halten?', 540, y0 + 130, F8(50), '#141826');
    const f = seg(v, 82.7, 83.1); g.globalAlpha = a * f; T(g, 'Schreibt es in die Kommentare', 540, y0 + 212, P6(32), '#4a4f5e'); g.restore();}}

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
// die 61-Fahne stört in der Einstellung über die Schulter (sie stünde direkt hinter dem Titel), dort ist sie ausgeblendet; die Einstellung beginnt und endet mit einem harten Schnitt
const flagVis = v => {const on = !(v >= 69.0 && v < 78.24); flag.forEach(o => o.visible = on);};
function setT(v) {drawSky(v + 3); moveCars(v); seatColors(v); flagVis(v); camAt(v); texts(v); viz(v); outro(v);}
if (Q.has('clean')) ['ov', 'viz', 'tsT', 'tsB', 'dim', 'shade', 'shadeT', 'end'].forEach(id => document.getElementById(id).style.display = 'none');
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.DBG = {renderer, scene, cam, THREE};   // für thumbs/modell_render.mjs
window.setT = setT; window.SHOTS = SHOTS.map(s => s[0]); window.PUNCH = PUNCH;
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
// ------------------------------------------------------------------ Higgsfield-Clips (Wunsch vom 11.12.2026: Redner als detaillierte, animierte Figur, zunächst nur beim Einstieg 5,7–14,4 s)
// Der Clip liegt als WebM (VP9, 1080×1920, ohne Ton) in clips/ und wird Bild für Bild gesucht und unter Schrift und Diagramme gezeichnet. Standard ist das 3D-Pult, ?clip=1 zeigt den Clip.
// Higgsfield-Clip am Pult nur noch mit ?clip=1 (Wunsch vom 11.12.2026: die 3D-Ansicht des Premierministers gefällt besser)
const CLIPS = Q.has('clip') ? [{a: 5.7, b: 14.4, src: './clips/pult_vorn.webm', off: 0.0}] : [];
const clipCv = $('clip'), clipG = clipCv.getContext('2d');
// als Blob laden: so lässt sich jedes Bild genau ansteuern, auch wenn der lokale Webserver keine Teilabrufe (Range) kann
for (const c of CLIPS) {const el = document.createElement('video'); el.muted = true; el.preload = 'auto'; el.playsInline = true; c.el = el;
  const r = await fetch(c.src); if (!r.ok) throw new Error('Clip fehlt: ' + c.src); el.src = URL.createObjectURL(new Blob([await r.arrayBuffer()], {type: 'video/webm'}));
  await new Promise((res, rej) => {el.addEventListener('loadeddata', res, {once: true}); el.addEventListener('error', () => rej(new Error('Clip fehlt: ' + c.src)), {once: true});});}
const clipAt = v => CLIPS.find(c => v >= c.a && v < c.b);
async function drawClip(v) {const c = clipAt(v); if (!c) {clipCv.style.display = 'none'; return;}
  const t = Math.min(c.el.duration - 0.02, c.off + (v - c.a));
  if (Math.abs(c.el.currentTime - t) > 1e-4 || c.el.readyState < 2) await new Promise(res => {c.el.addEventListener('seeked', res, {once: true}); c.el.currentTime = t;});
  clipG.drawImage(c.el, 0, 0, 1080, 1920); clipCv.style.display = 'block';}
window.renderFrame = async f => {const v = f / FPSQ - VO; setT(v); renderer.render(scene, cam); await drawClip(v);};
{const v0 = Q.has('t') ? +Q.get('t') : 0; setT(v0); renderer.render(scene, cam); await drawClip(v0);} window.ready = true;
