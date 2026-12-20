// „Was wäre, wenn die Grünen allein regieren?“ – gemeinsamer Rahmen des Videos (1080 × 1920, Bild für Bild mit Playwright gerendert).
// Der Rahmen hat selbst keine 3D-Szene. Er lädt das Szenenmodul land.js (das ganze Video läuft im Modellland, Entscheidung vom 20.12.2026)
// und legt darüber Verläufe, Titel, große Zahl, Untertitel, „+ Folgen“-Knopf, Quellenzeile und die schlichte 2D-Outro.
// Abgeschalteter Rest: Mit ?v=a wechselt der Rahmen wie zuerst geplant zwischen land.js und desk.js (Blende über Papierweiß an jedem Schnitt);
// desk.js gibt es nicht, dort läuft dann der Platzhalter. Geprüft und benutzt wird nur noch die Standardvariante b.
//
// Schnittstelle des Szenenmoduls (gruene/src/land.js):
//   export async function create({renderer, W, H, variant})   // variant 'b' (Standard) | 'a'
//   → { render(t) }   t = Sekunden Sprechzeit (läuft von −VO bis zum Ende der Outro); setzt den ganzen Zustand nur aus t und rendert selbst auf den Bildschirm.
// Fehlt ein Modul oder scheitert es beim Laden, springt stub.js ein (Meldung per console.warn).
//
// Adresse: ?v=b (Standard) | a · ?t=<s> Standbild (Videozeit) · ?fps=30|60 · ?stub erzwingt die Platzhalter · ?end=<s> anderes Ende.
// Vertrag fürs Rendern: window.TOTAL, window.renderFrame(f) (hängt nur von f ab), window.ready; für Prüfungen window.SEG, window.SUBS, window.HEAD, window.TL.
import * as THREE from 'three';
import * as STUB from './stub.js';

// ============================== ZEITTAFEL ==============================
// Alle Zeiten in Sekunden SPRECHZEIT (wie in voice/words.json). Videozeit = Sprechzeit + VO.
const END = Infinity;   // „bis zum Ende“: läuft bis kurz in die Outro hinein
const TL = {
  VO: 0.15,        // Vorlauf vor dem ersten Wort
  hold: 0.5,       // Stand nach dem letzten Wort (93,92 s)
  outro: 3.0,      // Länge der Outro
  fade: 0.16,      // Blende über Papierweiß: so lange hin und so lange zurück, Scheitel am Schnitt
  // Segmente je Variante: [Beginn, Modul]. Standard ist b (land durchgehend, helle Farbwelt, keine Blenden); a ist der abgeschaltete Rest.
  seg: {
    b: [[0, 'land']],
    a: [[0, 'land'], [10.45, 'desk'], [26.40, 'land'], [38.50, 'desk'], [89.85, 'land']],
  },
  // Kopfzeile oben links: [von, bis, Art, Text, kleine Erklärzeile]. Titel und Zahl sind nie gleichzeitig zu sehen.
  // Stößt ein Eintrag genau an den nächsten (bis = von), wird ohne Lücke übergeben. <i>…</i> setzt ein Wort in der Zahl klein.
  head: [
    [0,    10.3, 'title', 'Was wäre, wenn die Grünen allein regieren?'],
    [14.4, 16.3, 'num',   '15&nbsp;%', 'in Umfragen, Dezember 2026'],
    [16.3, 20.7, 'num',   '110 <i>von</i> 630', 'Sitze wären das im Bundestag'],
    [20.7, 25.2, 'num',   '316', 'Sitze für die Kanzlermehrheit'],
    [25.2, 26.4, 'num',   '60+ <i>Jahre</i>', 'ohne Alleinregierung im Bund'],
    [26.5, 38.4, 'title', 'Was die Grünen wollen', 'laut Wahlprogramm 2025'],
    [38.6, 51.4, 'title', 'Ginge sofort', 'einfache Mehrheit im Bundestag'],
    [55.2, 62.9, 'title', 'Trotzdem blockiert'],
    [62.9, 65.6, 'num',   '2/3', 'in Bundestag und Bundesrat'],
    [70.0, 74.4, 'num',   '7 <i>Länder</i>', 'mit grüner Regierungsbeteiligung'],
    [74.4, 76.7, 'num',   '31 <i>von</i> 69', 'Stimmen im Bundesrat'],
    [77.3, 79.3, 'title', '<span class="nb">Verbrenner-Aus:</span> Sache der EU'],
    [80.6, 89.8, 'title', '<span class="nb">Baden-Württemberg</span>', 'seit 2011 grüner Ministerpräsident, nie allein'],
    [92.6, END,  'title', 'Welche Änderung hätte für dich die größten Folgen?'],   // erst nach der gesprochenen Frage, sonst stünde sie doppelt (Titel und Untertitel)
  ],
  // „+ Folgen“-Knopf: sichtbar von–bis, bei tap angetippt (Plus wird zum Haken); y = Oberkante im Bild
  cta: {from: 52.0, tap: 54.2, to: 55.2, y: 1180},   // vor dem Schnitt cut_1 (55,25) ganz ausgeblendet
  src: 'Quellen: Regierungsprogramm B90/Grüne 2025 · Grundgesetz · Umfragen Dez. 2026 (DAWUM) · Modell vereinfacht',
  // Untertitel: [Text, Zahl der gesprochenen Wörter]. Die Zeiten kommen aus voice/words.json, Zahlen stehen als Ziffern.
  subGap: 0.45,    // folgt der nächste Block höchstens so lange nach dem Ausklang (0,25 s), bleibt der alte stehen: kein Blinken
  subs: [
    ['Stell dir vor, ab morgen gilt', 6], ['Tempo 130 auf jeder Autobahn,', 5], ['weil die Grünen allein regieren.', 5],
    ['Was könnten sie noch sofort ändern,', 6], ['und was nicht einmal dann?', 5],
    ['Davon sind sie weit entfernt.', 5], ['In Umfragen stehen die Grünen', 5], ['bei rund 15 Prozent,', 4], ['das wären etwa 110 von 630 Sitzen.', 7],
    ['Für die Kanzlermehrheit braucht es aber 316.', 7], ['Allein regiert hat im Bund zuletzt die Union,', 8], ['vor mehr als 60 Jahren.', 5],
    ['Nehmen wir trotzdem an, es klappt.', 6], ['Laut Wahlprogramm wollen die Grünen', 5], ['ein Tempolimit, 15 Euro Mindestlohn,', 5],
    ['den Kohleausstieg schon 2030', 4], ['und das Deutschlandticket wieder für 49 Euro.', 7],
    ['Einiges ginge mit eigener Mehrheit sofort.', 6], ['Den Mindestlohn und das Enddatum für die Kohle', 8], ['regeln einfache Bundesgesetze.', 3],
    ['Beim Tempolimit sagen die Grünen,', 5], ['ein Gesetz reiche aus.', 4], ['Ob der Bundesrat zustimmen müsste,', 5], ['ist umstritten.', 2],
    ['Wenn du solche Erklärungen öfter sehen willst,', 7], ['folg uns.', 2],
    ['Anderes wäre trotzdem blockiert.', 4], ['Für eine Reform der Schuldenbremse', 5], ['und das Wahlalter 16', 4], ['müsste das Grundgesetz geändert werden,', 5],
    ['mit zwei Dritteln in Bundestag und Bundesrat.', 7], ['Einer Vermögensteuer müssten die Länder zustimmen.', 6],
    ['Dort regieren die Grünen zwar in 7 Ländern mit,', 9], ['aber überall mit Partnern,', 4], ['und zusammen haben diese Länder', 5], ['31 von 69 Stimmen.', 4],
    ['Und über das Verbrenner-Aus entscheidet die EU.', 7],
    ['Im Kleinen zeigt das Baden-Württemberg.', 5], ['Dort stellen die Grünen seit 2011', 6], ['den Ministerpräsidenten,', 2], ['seit Mai ist es Cem Özdemir.', 6],
    ['Allein regiert haben sie aber auch dort nie.', 8],
    ['Welche Änderung hätte für dich die größten Folgen?', 8], ['Schreib es in die Kommentare.', 5],
  ],
};
// =======================================================================

const W = 1080, H = 1920, PI = Math.PI, RED = '#E01E2B', VO = TL.VO;
const Q = new URLSearchParams(location.search);
const VAR = Q.get('v') === 'a' ? 'a' : 'b';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3), sm = u => u * u * (3 - 2 * u);
const backC = (x, c = 1.2) => x <= 0 ? 0 : x >= 1 ? 1 : 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
const $ = id => document.getElementById(id);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Wortzeiten (Tags wie „[curious]“, „[short“, „pause]“ zählen nicht) ----------
const WORDS = (await (await fetch('./gruene/voice/words.json')).json()).words.filter(w => w.type === 'word' && !/^\[/.test(w.text) && !/\]$/.test(w.text));
const LAST = WORDS[WORDS.length - 1].end;                       // 93,92 s
const OUT0 = LAST + VO + TL.hold, END_V = +(Q.get('end') || (OUT0 + TL.outro));   // Videozeit

// ---------- Segmente ----------
const SEG = TL.seg[VAR].map(([t0, name], i, all) => ({name, t0, t1: i < all.length - 1 ? all[i + 1][0] : END_V - VO, v0: i ? +(t0 + VO).toFixed(4) : 0, v1: i < all.length - 1 ? +(all[i + 1][0] + VO).toFixed(4) : END_V}));
const segAt = v => {let s = SEG[0]; for (const q of SEG) if (v >= q.v0 - 1e-9) s = q; return s;};
const CUTS = SEG.slice(1).map(s => ({v: s.v0, to: s.name}));
// Blende über Papierweiß: Deckkraft 0 … 1, Scheitel genau am Schnitt
function fadeAt(v) {let fade = 0; for (const c of CUTS) {const d = Math.abs(v - c.v) / TL.fade; if (d < 1) fade = sm(1 - d);} return fade;}

// ---------- Renderer (einer, die Module bekommen ihn übergeben) ----------
const renderer = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, preserveDrawingBuffer: true, alpha: new URLSearchParams(location.search).has('thumb')});   // ?thumb: durchsichtiger Hintergrund für thumbs/modell_render.mjs
renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping;
// Jedes Modul darf den Renderer in create() einstellen (Belichtung, Schatten, Hintergrund). Der Rahmen merkt sich den Stand je Modul
// und stellt ihn vor jedem render(t) wieder her, damit sich die beiden Module nicht gegenseitig verstellen.
const RKEYS = ['toneMapping', 'toneMappingExposure', 'outputColorSpace', 'autoClear', 'autoClearColor', 'autoClearDepth', 'autoClearStencil', 'sortObjects', 'localClippingEnabled'];
const snap = () => ({k: RKEYS.map(k => renderer[k]), sh: [renderer.shadowMap.enabled, renderer.shadowMap.type, renderer.shadowMap.autoUpdate], cc: renderer.getClearColor(new THREE.Color()), ca: renderer.getClearAlpha()});
const restore = s => {RKEYS.forEach((k, i) => {renderer[k] = s.k[i];}); [renderer.shadowMap.enabled, renderer.shadowMap.type, renderer.shadowMap.autoUpdate] = s.sh; renderer.setClearColor(s.cc, s.ca); renderer.setRenderTarget(null);};
const BASE = snap();

// ---------- Szenenmodule laden, bei Fehlern Platzhalter ----------
async function load(name) {
  restore(BASE);
  if (!Q.has('stub')) try {
    const m = await import(`./${name}.js`);
    if (typeof m.create !== 'function') throw new Error(`${name}.js exportiert kein create()`);
    const o = await m.create({renderer, W, H, variant: VAR});
    if (!o || typeof o.render !== 'function') throw new Error(`${name}.js: create() liefert kein render(t)`);
    return {name, mod: o, stub: false, rs: snap()};
  } catch (e) {console.warn(`[Rahmen] ${name}.js fehlt oder ist beim Laden gescheitert, es läuft der Platzhalter stub.js:`, e && (e.stack || e.message || e));}
  restore(BASE);
  return {name, mod: await STUB.create({renderer, W, H, variant: VAR, name}), stub: true, rs: snap()};
}
const MODS = {};
for (const name of [...new Set(SEG.map(s => s.name))]) MODS[name] = await load(name);   // nur die Module, die die Variante braucht (Standard: nur land.js), nacheinander
SEG.forEach(s => {s.stub = MODS[s.name].stub;});

// ---------- Kopfzeile: Titel oder große Zahl ----------
const HEAD = TL.head.map(([a, b, kind, txt, small]) => ({a: a <= 0 ? -1 : a + VO, b: b === END ? OUT0 + 0.3 : b + VO, kind, html: txt + (small ? `<small>${small}</small>` : '')}));
HEAD.forEach((h, i) => {const p = HEAD[i - 1], n = HEAD[i + 1]; h.jA = !!p && Math.abs(p.b - h.a) < 0.01; h.jB = !!n && Math.abs(n.a - h.b) < 0.01;
  if (p && h.a < p.b - 1e-6) console.error('[Rahmen] Kopfzeilen überschneiden sich:', p.html, '/', h.html);});

// ---------- Untertitel aus den Wortzeiten ----------
const SUBS = (() => {let i = 0;
  const out = TL.subs.map(([txt, n]) => {const a = WORDS[Math.min(WORDS.length - 1, i)].start + VO, b = WORDS[Math.min(WORDS.length, i + n) - 1].end + VO; i += n; return [a - 0.05, b + 0.25, txt];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < TL.subGap ? all[k + 1][0] : s[1], s[2]] : s);
  if (i !== WORDS.length) console.error('[Rahmen] Untertitel: Wortzahl passt nicht', i, WORDS.length); return out;})();

// ---------- Outro: Bild auf etwa 72 % abdunkeln, „function“ Buchstabe für Buchstabe von unten, roter Punkt ploppt auf ----------
const endG = $('end').getContext('2d', {willReadFrequently: true}), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DOT = endG.measureText('.'), DW_ = DOT.width;
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; for (let i = 0; i < 8; i++) LETX.push(LX + endG.measureText('function'.slice(0, i)).width);
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45));
  endG.globalAlpha = 0.72 * f; endG.fillStyle = '#16171f'; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;   // gleichmäßig auf etwa 72 %, ohne dunklen Fleck hinter dem Logo
  const land = seg(u, 1.28, 1.62), dp = backC(land, 1.9), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = RED; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = RED; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ---------- Overlays ----------
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), ctaEl = $('cta'), fadeEl = $('fade'), ovEl = $('ov');
srcEl.textContent = TL.src;
const subHtml = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\S+-\S+/g, m => `<span class="nb">${m}</span>`);   // kein Umbruch am Bindestrich
const CTA = {a: TL.cta.from + VO, tap: TL.cta.tap + VO, b: TL.cta.to + VO};
function overlays(v) {
  const land = segAt(v).name === 'land', fade = fadeAt(v);
  document.body.classList.toggle('light', land);            // helle Verläufe und Farbwelt: schaltet genau am Schnitt um (dort deckt die Papierfläche das Bild)
  fadeEl.style.opacity = fade.toFixed(4);
  ovEl.classList.toggle('ink', land || fade > 0.5);          // dunkle Schrift auch auf der Schreibtisch-Seite, solange die Papierfläche überwiegt: bleibt über der Blende lesbar
  // Kopfzeile
  const hh = HEAD.find(q => v >= q.a && v < q.b);
  for (const [el, kd] of [[numEl, 'num'], [titleEl, 'title']]) {
    if (hh && hh.kind === kd) {if (el.dataset.h !== hh.html) {el.innerHTML = hh.html; el.dataset.h = hh.html;}
      const i_ = eo(seg(v, hh.a, hh.a + (hh.jA ? 0.28 : 0.35))), o_ = eio(seg(v, hh.b - (hh.jB ? 0.18 : 0.3), hh.b));
      el.style.opacity = (i_ * (1 - o_)).toFixed(4); el.style.transform = `translateY(${(12 * (1 - i_) - 12 * o_).toFixed(2)}px)`;}
    else el.style.opacity = 0;}
  // „+ Folgen“-Knopf
  {const a = eo(seg(v, CTA.a, CTA.a + 0.35)) * (1 - eio(seg(v, CTA.b - 0.3, CTA.b))), tap = seg(v, CTA.tap - 0.05, CTA.tap + 0.12), pop = backC(seg(v, CTA.a, CTA.a + 0.45), 1.6) - 0.08 * Math.sin(PI * tap);
    ctaEl.classList.toggle('done', v >= CTA.tap + 0.04);
    ctaEl.style.visibility = a > 0.002 ? 'visible' : 'hidden'; ctaEl.style.opacity = a.toFixed(4);
    ctaEl.style.transform = `translate(${((W - ctaEl.offsetWidth) / 2).toFixed(1)}px, ${(TL.cta.y - 16 * (1 - a)).toFixed(1)}px) scale(${(0.85 + 0.15 * pop).toFixed(4)})`;}
  // Untertitel: Blöcke, die aneinanderstoßen, wechseln ohne Blende
  const si = SUBS.findIndex(q => v >= q[0] && v < q[1]), sb = SUBS[si], st = sb ? sb[2] : '';
  const jA = sb && si > 0 && sb[0] - SUBS[si - 1][1] < 0.001, jB = sb && si < SUBS.length - 1 && SUBS[si + 1][0] - sb[1] < 0.001;
  if (subEl.dataset.s !== st) {subEl.innerHTML = subHtml(st); subEl.dataset.s = st;}
  subEl.style.opacity = sb ? ((jA ? 1 : seg(v, sb[0], sb[0] + 0.15)) * (jB ? 1 : 1 - seg(v, sb[1] - 0.12, sb[1]))).toFixed(4) : 0;
  // Quellenzeile
  srcEl.style.opacity = (seg(v, 0.6, 1.0) * (1 - seg(v, OUT0 - 0.3, OUT0))).toFixed(4);
  outro(v);
}

// ---------- setT(v): v = Videozeit ----------
function setT(v) {
  const s = segAt(v), M = MODS[s.name];
  restore(M.rs);
  M.mod.render(v - VO);
  overlays(v);
  return s;
}

// ---------- Render-Vertrag ----------
const FPSQ = +(Q.get('fps') || 30);
window.TOTAL = Math.round(END_V * FPSQ);
window.SEG = SEG; window.SUBS = SUBS; window.HEAD = HEAD; window.TL = TL; window.CUTS = CUTS; window.setT = setT;
window.DBG = {renderer, THREE, MODS, WORDS, OUT0, END_V, VO, VAR, fadeAt, segAt};
window.renderFrame = f => {setT(f / FPSQ);};
setT(Q.has('t') ? +Q.get('t') : 1.6);
window.ready = true;
