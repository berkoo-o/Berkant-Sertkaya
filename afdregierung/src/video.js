// „Was wäre, wenn die AfD regiert?“ – gemeinsamer Rahmen des Videos (1080 × 1920, Bild für Bild mit Playwright gerendert).
// Der Rahmen hat selbst keine 3D-Szene. Er lädt zwei Szenenmodule und legt darüber Verläufe, Titel, große Zahl, Untertitel,
// „+ Folgen“-Knopf, Quellenzeile und die schlichte 2D-Outro:
//   einstieg.js  0–7,2 s    dunkles Sitz-Mosaik „Die AfD.“ (Einstieg A vom 20.12.2026)
//   land.js      ab 6,7 s   Modellland bei Nacht im Stil des Grünen-Videos; es setzt die Kamerafahrt des Einstiegs maßstäblich fort
// 6,7–7,2 s (Videozeit) Überblendung: Einstieg und Modellland werden beide gerendert, der Einstieg liegt als Bild darüber und blendet aus.
// Verläufe und Schriftfarbe gehen in derselben Zeit von dunkel nach hell über.
//
// Schnittstelle der Szenenmodule: export async function create({renderer, W, H, …}) → {render(t), …}; t = Sekunden Sprechzeit.
// Adresse: ?t=<s> Standbild (Videozeit) · ?fps=30|60 · ?end=<s> anderes Ende · ?ss=1 halbe Rechenlast im Modellland (Vorschau).
// Vertrag fürs Rendern: window.TOTAL, window.renderFrame(f) (hängt nur von f ab), window.ready; für Prüfungen window.SEG, window.SUBS, window.HEAD, window.TL.
import * as THREE from 'three';

// ============================== ZEITTAFEL ==============================
// Alle Zeiten in Sekunden SPRECHZEIT (wie in voice/words_neu_take1_ohnefolgen.json; der Folgen-Satz ist seit dem 20.12.2026 herausgeschnitten). Videozeit = Sprechzeit + VO.
const END = Infinity;   // „bis zum Ende“: läuft bis kurz in die Outro hinein
const TL = {
  VO: 0.15,        // Vorlauf vor dem ersten Wort
  hold: 0.5,       // Stand nach dem letzten Wort (90,64 s)
  outro: 3.0,      // Länge der Outro
  mix: [6.55, 7.05],   // Überblendung Einstieg → Modellland
  seg: [[0, 'einstieg'], [6.55, 'land']],
  // Kopfzeile oben links: [von, bis, Art, Text, kleine Erklärzeile]. Titel und Zahl sind nie gleichzeitig zu sehen.
  head: [
    [0,    10.4, 'num',   'Die AfD.', '<span class="q">Was wäre, wenn sie regiert?</span>'],   // ab Bild 0 Aussage und Frage zusammen, kein Wechsel und keine Lücke (Prüfung 20.12.2026)
    [10.6, 12.88, 'num',  '28&nbsp;%', 'in Umfragen, Dezember 2026'],
    [12.88, 17.1, 'num',  '200 <i>von</i> 630', 'Sitze wären das im Bundestag'],
    [17.1, 22.3, 'num',   '316', 'Stimmen braucht die Kanzlerwahl'],
    [24.15, 35.9, 'title', 'Was die AfD will', 'laut Wahlprogramm 2025'],
    [38.5, 43.5, 'title', 'Ginge sofort', 'als Bundesregierung, ohne den Bundesrat'],
    [43.8, 49.6, 'title', 'Russland-Sanktionen', 'verlängern nur alle 27 EU-Staaten zusammen'],
    [49.8, 53.44, 'title', 'Vieles wäre blockiert'],
    [53.44, 56.34, 'num',   '2/3', 'in Bundestag und Bundesrat'],
    [56.34, 58.24, 'title', 'Menschenwürde', 'unabänderlich, Artikel 79 Grundgesetz'],
    [58.34, 62.24, 'num',   '4 <i>von</i> 69', 'Stimmen im Bundesrat'],
    [62.34, 65.44, 'title', 'Sache der Länder', 'Abschiebungen und Rundfunkbeitrag'],
    [65.64, 68.24, 'title', 'Atomkraft', 'der Rückbau ist längst genehmigt'],
    [68.34, 73.8, 'title', '<span class="nb">Sachsen-Anhalt</span>', 'seit Dezember <span class="nb">AfD-Ministerpräsident</span>, ohne eigene Mehrheit'],
    [73.9, 76.5, 'num',   '39 <i>von</i> 83', 'Sitze im Landtag, Mehrheit ab 42'],
    [76.6, 80.6, 'title', 'Stelle für Remigration', 'kann die Landesregierung selbst schaffen'],
    [81.3, 83.55, 'num',   '43 <i>von</i> 83', 'Stimmen von AfD und BSW für die Kündigung'],
    [83.62, END, 'title', 'Welche Änderung hätte für dich die größten Folgen?'],   // steht mit der gesprochenen Frage; ihr Untertitel ist dafür aus
  ],
  // „Folgen“-Blase rechts über dem Profilbild von TikTok (Wunsch 20.12.2026: kein gesprochener Folgen-Aufruf mehr, nur diese Animation).
  // sichtbar von–bis, bei tap wird das Plus zum Haken; y = Oberkante der Blase, tipX = Bildmitte der rechten Knopfleiste
  cta: {from: 54.4, tap: 55.7, to: 57.0, y: 742, right: 26, tipX: 1004},   // während des ruhigen Halts am Grundgesetz (rechts oben frei)
  src: 'Quellen: AfD-Wahlprogramm 2025 · Grundgesetz · Bundesrat · Landtag Sachsen-Anhalt · Umfragen Dez. 2026 · Modell vereinfacht',
  // Untertitel: [Text, Zahl der gesprochenen Wörter]. Die Zeiten kommen aus den Wortzeiten, Zahlen stehen als Ziffern.
  subGap: 0.45,
  subs: [
    ['Die AfD.', 2, 'aus'], ['Was wäre, wenn sie regiert?', 5, 'aus'], ['Was könnte sie sofort ändern, und was wäre blockiert?', 9],   // die ersten beiden stehen oben als Kopfzeile
    ['Erst einmal bräuchte sie eine Mehrheit.', 6], ['In Umfragen liegt sie bei rund 28 Prozent,', 8], ['das wären etwa 200 von 630 Sitzen.', 7],
    ['Kanzler wird aber nur, wer 316 Stimmen bekommt,', 8], ['und alle anderen Fraktionen', 4], ['lehnen eine Zusammenarbeit ab.', 4],
    ['Nehmen wir trotzdem an, es klappt.', 6], ['Laut ihrem Wahlprogramm will die AfD', 6], ['Asylanträge nur noch außerhalb Deutschlands prüfen lassen,', 7],
    ['zurück zur Atomkraft,', 3], ['die Sanktionen gegen Russland aufheben', 5], ['und die EU durch einen Bund', 6], ['europäischer Nationen ersetzen.', 3],
    ['Manches davon ginge sofort.', 4], ['Waffenlieferungen an die Ukraine', 4], ['muss die Bundesregierung genehmigen,', 4], ['sie könnte sie also stoppen.', 5],
    ['Und die Russland-Sanktionen müssen', 4], ['alle EU-Staaten gemeinsam verlängern.', 4], ['Ein Nein aus Berlin,', 4], ['und sie laufen aus.', 4],
    ['Vieles andere wäre blockiert.', 4], ['Das Grundgesetz lässt sich nur', 5], ['mit zwei Dritteln in Bundestag und Bundesrat ändern,', 8], ['die Menschenwürde gar nicht.', 4],
    ['Im Bundesrat hätte die AfD heute', 6], ['nur 4 von 69 Stimmen.', 5], ['Abschiebungen und Rundfunkbeitrag', 3], ['sind Sache der Länder.', 4],
    ['Und die Atomkraftwerke werden längst abgebaut.', 6], ['Im Kleinen zeigt das Sachsen-Anhalt.', 5],
    ['Dort regiert seit Dezember', 4], ['der erste AfD-Ministerpräsident,', 3], ['Ulrich Siegmund, ohne eigene Mehrheit.', 5],
    ['Eine Stelle für Remigration', 4], ['kann er selbst schaffen,', 4], ['für die Kündigung der Rundfunkverträge', 5], ['brauchte er aber die Stimmen des BSW.', 7],
    ['Welche Änderung hätte für dich die größten Folgen?', 8, 'aus'], ['Schreib es in die Kommentare.', 5],
  ],
};
// =======================================================================

const W = 1080, H = 1920, PI = Math.PI, RED = '#E01E2B', VO = TL.VO;
const Q = new URLSearchParams(location.search);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eo = x => 1 - Math.pow(1 - x, 3), sm = u => u * u * (3 - 2 * u);
const backC = (x, c = 1.2) => x <= 0 ? 0 : x >= 1 ? 1 : 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
const $ = id => document.getElementById(id);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Wortzeiten (Tags wie „[curious]“ zählen nicht) ----------
const WORDS = (await (await fetch('./afdregierung/voice/words_neu_take1_ohnefolgen.json')).json()).words.filter(w => w.type === 'word' && !/^\[/.test(w.text) && !/\]$/.test(w.text));
const LAST = WORDS[WORDS.length - 1].end;                       // 90,64 s
const OUT0 = LAST + VO + TL.hold, END_V = +(Q.get('end') || (OUT0 + TL.outro));   // Videozeit

// ---------- Segmente ----------
const SEG = TL.seg.map(([t0, name], i, all) => ({name, t0, t1: i < all.length - 1 ? all[i + 1][0] : END_V - VO, v0: i ? +(t0 + VO).toFixed(4) : 0, v1: i < all.length - 1 ? +(all[i + 1][0] + VO).toFixed(4) : END_V}));
const segAt = v => {let s = SEG[0]; for (const q of SEG) if (v >= q.v0 - 1e-9) s = q; return s;};
const LIGHT = new URLSearchParams(location.search).get('look') === 'hell';   // helle Schrift nur beim verworfenen hellen Modellland
const mixAt = t => sm(seg(t, TL.mix[0], TL.mix[1]));   // 0 = Einstieg, 1 = Modellland (Sprechzeit)

// ---------- Renderer (einer, die Module bekommen ihn übergeben) ----------
const renderer = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, preserveDrawingBuffer: true, alpha: Q.has('thumb')});
renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping;
const RKEYS = ['toneMapping', 'toneMappingExposure', 'outputColorSpace', 'autoClear', 'autoClearColor', 'autoClearDepth', 'autoClearStencil', 'sortObjects', 'localClippingEnabled'];
const snap = () => ({k: RKEYS.map(k => renderer[k]), sh: [renderer.shadowMap.enabled, renderer.shadowMap.type, renderer.shadowMap.autoUpdate], cc: renderer.getClearColor(new THREE.Color()), ca: renderer.getClearAlpha()});
const restore = s => {RKEYS.forEach((k, i) => {renderer[k] = s.k[i];}); [renderer.shadowMap.enabled, renderer.shadowMap.type, renderer.shadowMap.autoUpdate] = s.sh; renderer.setClearColor(s.cc, s.ca); renderer.setRenderTarget(null);};
const BASE = snap();

// ---------- Szenenmodule laden: erst der Einstieg, dann das Modellland mit dessen Kamerafahrt ----------
async function load(name, extra = {}) {restore(BASE); const m = await import(`./${name}.js`); const o = await m.create({renderer, W, H, ...extra}); return {name, m, mod: o, rs: snap()};}
const MODS = {};
MODS.einstieg = await load('einstieg');
MODS.land = await load('land', {hook: {keys: MODS.einstieg.mod.KEYS, R0: MODS.einstieg.m.MATCH.R0, outer: MODS.einstieg.m.MATCH.outer}});

// ---------- Kopfzeile: Titel oder große Zahl ----------
const HEAD = TL.head.map(([a, b, kind, txt, small]) => ({a: a <= 0 ? -1 : a + VO, b: b === END ? OUT0 + 0.3 : b + VO, kind, html: txt + (small ? `<small>${small}</small>` : '')}));
HEAD.forEach((h, i) => {const p = HEAD[i - 1], n = HEAD[i + 1]; h.jA = !!p && Math.abs(p.b - h.a) < 0.01; h.jB = !!n && Math.abs(n.a - h.b) < 0.01;
  if (p && h.a < p.b - 1e-6) console.error('[Rahmen] Kopfzeilen überschneiden sich:', p.html, '/', h.html);});

// ---------- Untertitel aus den Wortzeiten ----------
const SUBS = (() => {let i = 0;
  const out = TL.subs.map(([txt, n, aus]) => {const a = WORDS[Math.min(WORDS.length - 1, i)].start + VO, b = WORDS[Math.min(WORDS.length, i + n) - 1].end + VO; i += n; return [a - 0.05, b + 0.25, txt, aus];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < TL.subGap ? all[k + 1][0] : s[1], s[2], s[3]] : s).filter(s => !s[3]).map(s => s.slice(0, 3));
  if (i !== WORDS.length) console.error('[Rahmen] Untertitel: Wortzahl passt nicht', i, WORDS.length); return out;})();

// ---------- Outro: Bild auf etwa 72 % abdunkeln, „function“ Buchstabe für Buchstabe von unten, roter Punkt ploppt auf ----------
const endG = $('end').getContext('2d', {willReadFrequently: true}), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DOT = endG.measureText('.'), DW_ = DOT.width;
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; for (let i = 0; i < 8; i++) LETX.push(LX + endG.measureText('function'.slice(0, i)).width);
const NOISE = document.createElement('canvas'); NOISE.width = W; NOISE.height = H;
{const g = NOISE.getContext('2d'), d = g.createImageData(W, H); let sd = 12345; const rnd = () => (sd = (sd * 1103515245 + 12345) % 2147483648) / 2147483648;   // fester Zufall: jedes Bild gleich
  for (let i = 0; i < d.data.length; i += 4) {const v = rnd() < 0.5 ? 0 : 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255;} g.putImageData(d, 0, 0);}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45));
  endG.globalAlpha = 0.6 * f; endG.fillStyle = '#16171f'; endG.fillRect(0, 0, W, H);   // Nachtmodell: 0,6 statt 0,72, sonst ist die ohnehin dunkle Szene kaum noch zu sehen (Prüfung 21.12.2026)
  {const r = endG.createRadialGradient(W / 2, LOGO_Y - 60, 60, W / 2, LOGO_Y - 60, 560); r.addColorStop(0, 'rgba(14,15,22,0.4)'); r.addColorStop(1, 'rgba(14,15,22,0)'); endG.globalAlpha = f; endG.fillStyle = r; endG.fillRect(0, 0, W, H);}   // ruhiger Grund hinter dem Logo
  endG.globalAlpha = 0.025 * f; endG.drawImage(NOISE, 0, 0); endG.globalAlpha = 1;   // feines Rauschen gegen Farbstufen
  const land = seg(u, 1.28, 1.62), dp = backC(land, 1.9), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = RED; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = RED; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ---------- Overlays ----------
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), ctaEl = $('cta'), plusEl = $('cta').querySelector('.plus'), ovEl = $('ov'), shD = $('shade'), shL = $('shadeL');
srcEl.textContent = TL.src;
const subHtml = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\S+-\S+/g, m => `<span class="nb">${m}</span>`);   // kein Umbruch am Bindestrich
const CTA = {a: TL.cta.from + VO, tap: TL.cta.tap + VO, b: TL.cta.to + VO};
const mixC = (a, b, L) => a.map((x, i) => Math.round(x + (b[i] - x) * L));
function overlays(v) {
  // Farbwelt: dunkel im Einstieg, hell im Modellland; Verläufe, Schrift und Schatten gehen während der Überblendung stetig über
  const L = LIGHT ? mixAt(v - VO) : 0, f4 = x => x.toFixed(4);   // dunkles Studio: Schrift und Verläufe bleiben das ganze Video über dunkel
  document.body.classList.toggle('light', L > 0.5);
  shD.style.opacity = f4(1 - L); shL.style.opacity = f4(L);
  ovEl.style.color = `rgb(${mixC([255, 255, 255], [27, 27, 34], L).join(',')})`;
  const tsh = `0 3px 22px rgba(0,0,0,${f4(0.5 * (1 - L))}),0 0 26px rgba(250,246,238,${f4(0.95 * L)}),0 0 10px rgba(250,246,238,${f4(0.9 * L)})`;
  titleEl.style.textShadow = numEl.style.textShadow = tsh;
  subEl.style.textShadow = `0 2px 14px rgba(0,0,0,${f4(0.9 * (1 - L))}),0 0 3px rgba(0,0,0,${f4(0.6 * (1 - L))}),0 0 30px rgba(255,255,255,${f4(0.95 * L)}),0 0 16px rgba(255,255,255,${f4(0.95 * L)}),0 0 5px rgba(255,255,255,${f4(0.95 * L)})`;
  srcEl.style.color = `rgba(${mixC([255, 255, 255], [27, 27, 34], L).join(',')},${(0.7 - 0.04 * L).toFixed(3)})`;
  // Kopfzeile
  const hh = HEAD.find(q => v >= q.a && v < q.b);
  for (const [el, kd] of [[numEl, 'num'], [titleEl, 'title']]) {
    if (hh && hh.kind === kd) {if (el.dataset.h !== hh.html) {el.innerHTML = hh.html; el.dataset.h = hh.html;}
      const i_ = hh.a < 0 ? 1 : eo(seg(v, hh.a, hh.a + (hh.jA ? 0.28 : 0.35))), o_ = eio(seg(v, hh.b - (hh.jB ? 0.18 : 0.3), hh.b));
      el.style.opacity = (i_ * (1 - o_)).toFixed(4); el.style.transform = `translateY(${(12 * (1 - i_) - 12 * o_).toFixed(2)}px)`;}
    else el.style.opacity = 0;}
  // „Folgen“-Blase rechts über dem Profilbild: ploppt aus der Spitze heraus auf, nickt zweimal sanft zum Profilbild, Plus wird zum Haken, blendet aus
  {const a = eo(seg(v, CTA.a, CTA.a + 0.3)) * (1 - eio(seg(v, CTA.b - 0.32, CTA.b))), tap = seg(v, CTA.tap - 0.06, CTA.tap + 0.14);
    const pop = backC(seg(v, CTA.a, CTA.a + 0.5), 1.7) - 0.07 * Math.sin(PI * tap), u = seg(v, CTA.a + 0.55, CTA.a + 1.55), nod = Math.sin(PI * 2 * u) ** 2 * (1 - u * 0.35);
    {const dn = sm(seg(v, CTA.tap - 0.03, CTA.tap + 0.17)), mx = (a, b) => Math.round(a + (b - a) * dn); ctaEl.style.setProperty('--ok', dn.toFixed(3)); plusEl.style.background = `rgb(${mx(224, 44)},${mx(30, 46)},${mx(43, 53)})`;}   // Plus wird in 0,2 s zum Haken (kein Umspringen in einem Bild)
    ctaEl.style.visibility = a > 0.002 ? 'visible' : 'hidden'; ctaEl.style.opacity = a.toFixed(4);
    const w = ctaEl.offsetWidth, h = ctaEl.offsetHeight, x = W - TL.cta.right - w;
    ctaEl.style.transformOrigin = `${(TL.cta.tipX - x).toFixed(1)}px ${(h + 15).toFixed(1)}px`;
    ctaEl.style.setProperty('--tip', `${(W - TL.cta.right - TL.cta.tipX - 13).toFixed(1)}px`);
    ctaEl.style.transform = `translate(${x.toFixed(1)}px, ${(TL.cta.y + 7 * nod - 10 * eio(seg(v, CTA.b - 0.32, CTA.b))).toFixed(2)}px) scale(${(0.6 + 0.4 * pop).toFixed(4)})`;}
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
const mixEl = $('mix'), mixG = mixEl.getContext('2d');
function draw(name, t) {const M = MODS[name]; restore(M.rs); M.mod.render(t);}
function setT(v) {
  const t = v - VO, L = mixAt(t);
  if (L > 0 && L < 1) {draw('einstieg', t); mixG.clearRect(0, 0, W, H); mixG.drawImage($('gl'), 0, 0); draw('land', t); mixEl.style.opacity = (1 - L).toFixed(4); mixEl.style.visibility = 'visible';}
  else {draw(L >= 1 ? 'land' : 'einstieg', t); mixEl.style.visibility = 'hidden';}
  overlays(v);
  return segAt(v);
}

// ---------- Render-Vertrag ----------
const FPSQ = +(Q.get('fps') || 30);
window.TOTAL = Math.round(END_V * FPSQ);
window.SEG = SEG; window.SUBS = SUBS; window.HEAD = HEAD; window.TL = TL; window.setT = setT;
window.DBG = {renderer, THREE, MODS, WORDS, OUT0, END_V, VO, mixAt, segAt};
window.renderFrame = f => {setT(f / FPSQ);};
setT(Q.has('t') ? +Q.get('t') : 1.6);
window.ready = true;
