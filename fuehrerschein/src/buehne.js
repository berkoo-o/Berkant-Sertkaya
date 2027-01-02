// Die Bühne: Ausgabe über WebGL, Ansicht, Grund, Schatten, Formen, Motive, Licht, scharfe Zone. Karten und Kacheln kommen aus karten.js, Anleitung in BAUEN.md, Abschnitt „Bühne benutzen“.
// Gezeichnet wird in der Reihenfolge der Aufrufe, das Letzte liegt oben. Alle Lagen sind Bildpunkte (1080 x 1920), x und y immer die Mitte, r im Bogenmaß im Uhrzeigersinn, luft = Abstand zum Untergrund in Bildpunkten (macht den Schatten).
// Jedes Bild besteht aus n Teilbildern (Kantenglättung, Unschärfe, Bewegungsunschärfe). Die Zeichenaufrufe werden erst gesammelt und dann ausgeführt.
import {VS, FS, TEX} from './shader.js';
export const BREITE = 1080, HOEHE = 1920, MX = 540, MY = 985, TIEF = [.002, .010, .050, 1];
const leinwand = document.getElementById('gl'); export const g = leinwand.getContext('webgl2', {preserveDrawingBuffer: true, antialias: false, alpha: false, powerPreference: 'high-performance'});
if (!g) throw new Error('kein WebGL2'); g.getExtension('EXT_color_buffer_float'); g.getExtension('OES_texture_float_linear'); const an = g.getExtension('EXT_texture_filter_anisotropic');
const lin = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
export const farbe = f => {if (typeof f !== 'string') return f; const n = parseInt(f.slice(1), 16); return [lin((n >> 16) / 255), lin((n >> 8 & 255) / 255), lin((n & 255) / 255)];};   // '#F2C21B' → linear

// ---------- Programme ----------
const prog = f => {const p = g.createProgram(); for (const [a, s] of [[g.VERTEX_SHADER, VS], [g.FRAGMENT_SHADER, f]]) {const x = g.createShader(a); g.shaderSource(x, s); g.compileShader(x); if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(x)); g.attachShader(p, x);} g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p));
  const u = []; g.useProgram(p); for (let i = 0; i < g.getProgramParameter(p, g.ACTIVE_UNIFORMS); i++) {const a = g.getActiveUniform(p, i), n = a.name.replace('[0]', ''), l = g.getUniformLocation(p, a.name); if (a.type === g.SAMPLER_2D) g.uniform1i(l, TEX.indexOf(n)); else u.push([n, l, {[g.FLOAT]: 'uniform1f', [g.FLOAT_VEC2]: 'uniform2fv', [g.FLOAT_VEC3]: 'uniform3fv', [g.FLOAT_VEC4]: 'uniform4fv'}[a.type]]);} return {p, u};};
const PR = {}; for (const k in FS) PR[k] = prog(FS[k]);
const N4 = [0, 0, 0, 0], N12 = new Array(12).fill(0), VOR = {uMitte: [540, 960], uHalb: [540, 960], uVersatz: [0, 0], uRand: 4, uDreh: 0, uKipp: 0, uD: 2600, uBreiter: 0, uEcke: N4, uGlanz: [-9e3, -9e3], uLicht: 0, uClip: N4, uClip2: N4, uDeck: 1, uLod: .55, uFarb: 1, uHell: 1, uMatt: 0, uAlter: 0, uSpot: 0, uBlitz: 0, uScan: -999, uMark: 0, uTiefe: 1.6, uLack: 1, uKorn: 0, uKante: 0, uGrell: 0, uStrich: 0, uE: 1, uLoch: N4, uMarken: N12, uMarkF: N12, uLupen: new Array(8).fill(0), uWarm: [0, 0, 0], uWarmOrt: N4, uDunkel: 0, uWelle: [0, 0], uKam: [0, 0, 1], uFarbe: [1, 1, 1], uStark: 1, uStich: 0, uZeit: 0, uTexel: [1, 1]};
export const male = (name, o = {}) => {const {p, u} = PR[name]; g.useProgram(p); for (const [n, l, art] of u) {const v = o[n] ?? VOR[n]; if (v === undefined) throw new Error(`${name}: ${n} fehlt`); g[art](l, v);} g.drawArrays(g.TRIANGLE_STRIP, 0, 4);};

// ---------- Texturen (immer auf einer eigenen Einheit anlegen, damit keine Bindung verloren geht) ----------
const LADE = 15;
export const textur = (q, {srgb = false, b = 0, h = 0, wdh = false, art = ''} = {}) => {const t = g.createTexture(); g.activeTexture(g.TEXTURE0 + LADE); g.bindTexture(g.TEXTURE_2D, t); const [f, e] = art === 'R' ? [g.R8, g.RED] : art === 'RG' ? [g.RG8, g.RG] : [srgb ? g.SRGB8_ALPHA8 : g.RGBA8, g.RGBA]; g.pixelStorei(g.UNPACK_ALIGNMENT, 1);
  b ? g.texImage2D(g.TEXTURE_2D, 0, f, b, h, 0, e, g.UNSIGNED_BYTE, q) : g.texImage2D(g.TEXTURE_2D, 0, f, e, g.UNSIGNED_BYTE, q); g.generateMipmap(g.TEXTURE_2D); filter(wdh ? g.REPEAT : g.CLAMP_TO_EDGE); return t;};
const filter = r => {g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, r); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, r); if (an) g.texParameterf(g.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8);};
export const nimm = (n, t) => {g.activeTexture(g.TEXTURE0 + TEX.indexOf(n)); g.bindTexture(g.TEXTURE_2D, t);};
const ziel = (stufen = 1, f = g.RGBA16F) => {const t = g.createTexture(), r = g.createFramebuffer(); g.activeTexture(g.TEXTURE0 + LADE); g.bindTexture(g.TEXTURE_2D, t); g.texStorage2D(g.TEXTURE_2D, stufen, f, BREITE, HOEHE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, stufen > 1 ? g.LINEAR_MIPMAP_LINEAR : g.NEAREST); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, stufen > 1 ? g.LINEAR : g.NEAREST); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE);
  g.bindFramebuffer(g.FRAMEBUFFER, r); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); return {t, r};};
const TEIL = ziel(), SUMME = [ziel(8), ziel(8)]; let UNSCH = null, MASKE = null;
g.bindVertexArray(g.createVertexArray());
nimm('rausch', textur((() => {let s = 7; const R = () => {s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296;}, o = new Uint8Array(262144); for (let i = 0; i < o.length; i++) o[i] = 256 * R(); return o;})(), {b: 256, h: 256, wdh: true}));

// ---------- Motive: gezeichnete Bilder mit Durchsichtigkeit ----------
// motiv(quelle)   quelle = Canvas oder ein Teil aus requisiten.js ({bild, w, h, anker}) → {b, h, anker}. Maße in Bildpunkten bei Größe 1
// zeichnung(b, h, male, skala)   eigene Zeichnung, die sich ändern darf: z.neu(schluessel, …werte) ruft male(g2d, …werte) nur dann auf, wenn der Schlüssel neu ist
const wandle = (q, alt) => {const c = q.bild || q, b = c.width, h = c.height, roh = g.createTexture(); g.activeTexture(g.TEXTURE0 + TEX.indexOf('motiv')); g.bindTexture(g.TEXTURE_2D, roh); g.texImage2D(g.TEXTURE_2D, 0, g.SRGB8_ALPHA8, g.RGBA, g.UNSIGNED_BYTE, c); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.NEAREST); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.NEAREST);
  const t = alt || g.createTexture(), r = g.createFramebuffer(); g.activeTexture(g.TEXTURE0 + LADE); g.bindTexture(g.TEXTURE_2D, t); if (!alt) g.texStorage2D(g.TEXTURE_2D, Math.floor(Math.log2(Math.max(b, h))) + 1, g.SRGB8_ALPHA8, b, h); g.bindFramebuffer(g.FRAMEBUFFER, r); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); g.viewport(0, 0, b, h); g.disable(g.BLEND); male('umrechnen'); g.bindFramebuffer(g.FRAMEBUFFER, null); g.deleteFramebuffer(r); g.deleteTexture(roh);
  g.activeTexture(g.TEXTURE0 + LADE); g.bindTexture(g.TEXTURE_2D, t); g.generateMipmap(g.TEXTURE_2D); filter(g.CLAMP_TO_EDGE); return {t, px: b, py: h};};
export const motiv = (q, skala = 2) => {const w = wandle(q); return {...w, b: q.w || w.px / (q.skala || skala), h: q.w ? q.h : w.py / (q.skala || skala), anker: q.anker || {}};};
export function zeichnung(b, h, fn, skala = 2) {const c = new OffscreenCanvas(Math.ceil(b * skala), Math.ceil(h * skala)), z = {b, h, anker: {}, t: null}; let alt; z.neu = (k, ...werte) => {if (k === alt) return z; alt = k; const d = c.getContext('2d'); d.setTransform(1, 0, 0, 1, 0, 0); d.clearRect(0, 0, c.width, c.height); d.scale(skala, skala); fn(d, ...werte); Object.assign(z, wandle(c, z.t)); return z;}; return z;}
// große Schrift als Motiv: schrift('25 €', {px: 300}) → b, h passend, Mitte = Mitte der Großbuchstaben
export function schrift(text, {px = 200, gewicht = 800, farbe: f = '#ffffff', familie = '"Inter Tight"', eng = -.02} = {}) {const k = new OffscreenCanvas(8, 8).getContext('2d'), setz = d => {d.font = `${gewicht} ${px}px ${familie}`; d.letterSpacing = `${eng * px}px`; d.textBaseline = 'alphabetic'; d.textAlign = 'center'; d.fillStyle = f;}; setz(k); const m = k.measureText(text), b = m.width + px * .3, h = px * 1.3, z = zeichnung(b, h, d => {setz(d); d.fillText(text, b / 2 + eng * px / 2, h / 2 + px * .364);}); return z.neu(1);}

// ---------- Sammeln ----------
let liste = null, V = null, LI = {glanz: [-9e3, -9e3], licht: 0}, J = null, n = 1;
export const sage = f => liste.at(-1).push(f);   // eigener Zeichenbefehl, läuft später je Teilbild
export const J_ = () => J;   // {ab: [x, y] Versatz des Teilbilds, linse: [x, y] in der Einheitsscheibe, i}
export const versatz = (unsch = 0) => [J.ab[0] + J.linse[0] * unsch, J.ab[1] + J.linse[1] * unsch];
export const ansicht = v => {V = {x: MX, y: MY, z: 1, r: 0, sx: 0, sy: 0, ...v};};   // x, y = dieser Punkt liegt mitten im Bild (540, 985) · z = Vergrößerung · r = Drehung · sx, sy = Stoß in Bildpunkten
export const sicht = () => V;
export const mitAnsicht = (v, f) => {const a = V; ansicht(v); f(); V = a;};   // f zeichnet mit einer anderen Ansicht, mitAnsicht({}, …) = fest am Bild
export const licht = o => {LI = {...LI, ...o};}; export const lichtstand = () => ({uGlanz: LI.glanz, uLicht: LI.licht});
export const zuBild = (x, y, v = V) => {const c = Math.cos(v.r) * v.z, s = Math.sin(v.r) * v.z, dx = x - v.x, dy = y - v.y; return [MX + c * dx - s * dy + v.sx, MY + s * dx + c * dy + v.sy];};   // Punkt der Szene → Punkt im Bild (zum Beispiel für die Lage eines Geräuschs)
const aus = c => {if (!c) return {}; const [x, y] = zuBild(c.x, c.y); return {uClip: [x, y, c.b / 2 * V.z, c.h / 2 * V.z], uClip2: [(c.r || 0) + V.r, (c.ecke || 0) * V.z, 0, 0]};}; export const zuschnitt = aus;

// ---------- Zeichnen ----------
export function grund({welle = [0, 0], dunkel = 0, warm = null, gx = 0, gy = 0} = {}) {   // gx, gy schieben den Grund zusätzlich, warm = {x, y, weite, farbe, kraft}: Lichtschein auf dem Grund
  const v = V, weich = x => 170 * Math.tanh(x / 170), kam = [weich(-(v.x - MX) * .16 + gx) + v.sx * .4, weich(-(v.y - MY) * .16 + gy) + v.sy * .4, 1 + .10 * Math.log(v.z)], w = warm && warm.kraft > 0 ? {uWarm: farbe(warm.farbe || [1, .62, .10]), uWarmOrt: [...zuBild(warm.x, warm.y), (warm.weite || 700) * v.z, warm.kraft]} : {};
  sage(() => {g.disable(g.BLEND); male('grund', {uKam: kam, uWelle: welle, uDunkel: dunkel, ...w}); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);});}
const LAGEN = [[.10, .16, .30], [.55, .62, .38], [1.2, 1.5, .28]];   // dicht am Gegenstand, mittel, weit
export const schattenwurf = (o, halb, ecke, luft, stark, clip = {}) => {   // läuft in einem Zeichenbefehl; o in Bildpunkten nach der Ansicht
  if (luft < .05 || stark < .004) return; for (const [m, s, k] of LAGEN) {const si = luft * s + 1.4; male('schatten', {uMitte: [o.x + luft * m * .55, o.y + luft * m + 1], uHalb: halb, uRand: si * 3.2, uDreh: o.r, uEcke: [ecke, ecke, ecke, ecke], uSigma: si, uTon: TIEF, uStark: k * stark, uVersatz: versatz(o.unsch || 0), ...clip});}};
export const lage = o => {const [x, y] = zuBild(o.x, o.y); return {x, y, r: (o.r || 0) + V.r, z: V.z, unsch: o.unsch || 0};};

// Form: abgerundetes Rechteck. {x, y, b, h, ecke, r, kipp, farbe, farbe2 (Verlauf nach unten), deck, luft, schatten: 0…1, umriss: Strichbreite, lack: 0…1, korn, kante: helle Oberkante, dick: Materialstärke, unsch, hell, matt, zuschnitt}
export function form(o) {
  const p = lage(o), z = V.z, hb = [o.b / 2 * z, o.h / 2 * z], e = Math.min((o.ecke || 0) * z, hb[0], hb[1]), E = [e, e, e, e], deck = o.deck ?? 1, c = aus(o.zuschnitt), f = farbe(o.farbe || '#ffffff'), f2 = farbe(o.farbe2 || o.farbe || '#ffffff'), k = o.kipp || 0, li = lichtstand(), dick = (o.dick || 0) * z; if (deck <= .002) return;
  sage(() => {const v = versatz(p.unsch); if (o.luft) schattenwurf(p, [hb[0] * Math.max(.02, Math.abs(Math.cos(k))), hb[1]], e, o.luft * z, (o.schatten ?? 1) * deck, c); if (dick > .05) male('kern', {uMitte: [p.x + dick * .3, p.y + dick], uHalb: hb, uRand: 2, uDreh: p.r, uKipp: k, uEcke: E, uFarbe: f2.map(x => x * .55), uDeck: deck, uVersatz: v, ...c});
    male('form', {uMitte: [p.x, p.y], uHalb: hb, uRand: 2, uDreh: p.r, uKipp: k, uEcke: E, uFarbe: f, uFarbe2: f2, uDeck: deck, uStrich: (o.umriss || 0) * z, uLack: o.lack || 0, uKorn: o.korn || 0, uKante: o.kante || 0, uHell: o.hell ?? 1, uMatt: o.matt || 0, uVersatz: v, ...li, ...c});});}
export const kreis = o => form({...o, b: 2 * o.radius, h: 2 * o.radius, ecke: o.radius});   // {x, y, radius, …wie form}
export const linie = ({x1, y1, x2, y2, breit = 4, ...o}) => form({...o, x: (x1 + x2) / 2, y: (y1 + y2) / 2, b: Math.hypot(x2 - x1, y2 - y1), h: breit, ecke: o.ecke ?? breit / 2, r: Math.atan2(y2 - y1, x2 - x1)});
// Licht auf dem Untergrund, läuft in einem Zeichenbefehl: ein Teil legt sich darüber, der größere hellt nur auf, was schon hell ist. Schwarzes bleibt dadurch schwarz und wird nicht braun
export const leuchten = (o, ton, kraft, darueber = .14) => {male('schatten', {...o, uTon: ton, uStark: kraft * darueber}); g.blendFunc(g.DST_COLOR, g.ONE); male('schatten', {...o, uTon: [ton[0], ton[1], ton[2], 0], uStark: kraft * (1 - darueber) * 1.9}); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);};
// Lichtschein um eine Fläche (liegt dahinter): {x, y, b, h, ecke, r, weite, farbe, kraft, deckend: 0 = nur Licht, darueber: 0…1 wie viel davon auch auf Dunklem leuchtet (1 = Funken, Lampen)}
export function schein(o) {if (!(o.kraft > .002)) return; const p = lage(o), z = V.z, w = (o.weite || 60) * z, hb = [o.b / 2 * z, o.h / 2 * z], f = farbe(o.farbe || [1, .68, .10]), c = aus(o.zuschnitt), e = Math.max((o.ecke || 0) * z, w * .8);
  sage(() => leuchten({uMitte: [p.x, p.y], uHalb: hb, uRand: w * 3.2, uDreh: p.r, uEcke: [e, e, e, e], uSigma: w, uVersatz: versatz(p.unsch), ...c}, [...f, o.deckend ?? .6], o.kraft, o.darueber));}
// Saum: dunkelblauer, weicher Verlauf oben und unten (fest am Bild), damit Titel und Untertitel auch über einer stark vergrößerten Karte lesbar sind. video.js ruft ihn mit dem Wert saum aus ansicht(t) auf
export function saum(k) {if (!(k > .002)) return; sage(() => {for (const [y, h] of [[110, 830], [1745, 620]]) male('schatten', {uMitte: [540, y], uHalb: [900, h / 2], uRand: 330, uSigma: 62, uEcke: N4, uTon: [.0032, .020, .115, 1], uStark: .93 * k, uVersatz: [0, 0]});});}
// Lichtring: {x, y, radius, breit, innen: Breite nach innen als Vielfaches, farbe, kraft}
export function ring(o) {if (!(o.kraft > .002)) return; const p = lage(o), z = V.z, R = o.radius * z, b = (o.breit || 20) * z, f = farbe(o.farbe || [1, .72, .2]); sage(() => male('ring', {uMitte: [p.x, p.y], uHalb: [R, R], uRand: b * 3, uRadius: R, uSigma: b, uStrich: o.innen || 1, uFarbe: f, uStark: o.kraft, uVersatz: versatz(p.unsch)}));}
// Motiv: {x, y, b oder h oder groesse: 1, sx, sy, r, kipp, anker: Name oder [x, y] in Motivmaßen (dieser Punkt liegt auf x, y und ist Drehpunkt), deck, luft, schatten, unsch, farb: 0 = grau, hell, matt, lack, grell: eigenes Leuchten, addieren: 1 = nur Licht dazuzählen (Scheinwerfer, Reflexe), zuschnitt}
export function bild(M, o) {
  const k = o.b ? o.b / M.b : o.h ? o.h / M.h : o.groesse ?? 1, kx = k * (o.sx ?? 1), ky = k * (o.sy ?? 1), a = typeof o.anker === 'string' ? M.anker[o.anker] : o.anker, r = o.r || 0, deck = o.deck ?? 1; if (deck <= .002 || !M.t) return; if (typeof o.anker === 'string' && !a) throw new Error(`Anker ${o.anker} fehlt`);
  let {x, y} = o; if (a) {const dx = (M.b / 2 - a[0]) * kx, dy = (M.h / 2 - a[1]) * ky; x += dx * Math.cos(r) - dy * Math.sin(r); y += dx * Math.sin(r) + dy * Math.cos(r);}
  const p = lage({...o, x, y}), z = V.z, hb = [Math.abs(M.b * kx) / 2 * z, Math.abs(M.h * ky) / 2 * z], c = aus(o.zuschnitt), li = lichtstand(), luft = (o.luft || 0) * z, st = (o.schatten ?? 1) * deck, kipp = o.kipp || 0, T = M.t, tx = [M.px / (2 * hb[0]), M.py / (2 * hb[1])], hs = [hb[0] * Math.max(.03, Math.abs(Math.cos(kipp))), hb[1]];
  sage(() => {nimm('motiv', T); if (luft > .05 && st > .004) for (const [m, s, kr] of LAGEN) {const si = luft * s + 1.4; male('schattenbild', {uMitte: [p.x + luft * m * .55, p.y + luft * m + 1], uHalb: hs, uRand: si * 3, uDreh: p.r, uSigma: si, uTexel: tx, uTon: TIEF, uStark: kr * st, uStich: (J.i * .618034) % 1, uVersatz: versatz(p.unsch), ...c});}
    if (o.addieren) g.blendFunc(g.ONE, g.ONE); male('motiv', {uMitte: [p.x, p.y], uHalb: hb, uRand: 1, uDreh: p.r, uKipp: kipp, uLod: .55 * Math.max(1, p.unsch * .5), uDeck: deck, uFarb: o.farb ?? 1, uHell: o.hell ?? 1, uMatt: o.matt || 0, uLack: o.lack || 0, uGrell: o.grell || 0, uVersatz: versatz(p.unsch), ...li, ...c}); if (o.addieren) g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);});}
// Schwarzer Balken wie in einer Akte (Szene 1 und 6): matter, schwarzer Streifen mit Dicke und Lichtkante. {x, y, b, h, r, luft, unsch, matt, deck}
export const balken = o => form({ecke: 5, luft: 4, farbe: [.0090, .0095, .0125], farbe2: [.0048, .0052, .0072], kante: .17, korn: .30, lack: .30, dick: 2.2, ...o});

// Scharfe Zone: Alles bisher Gezeichnete wird unscharf (Radius unsch in Bildpunkten), nur innerhalb der Maske bleibt es scharf. Was danach gezeichnet wird, liegt scharf darüber.
// {unsch, zone: () => {… zeichnet die Maske mit form, kreis oder bild, nur die Deckung zählt …}, lupen: [{x, y, radius, z}] höchstens 2, im Glas z-fach vergrößert}
export function schaerfe({unsch = 20, zone = null, lupen = []}) {
  let m = []; if (zone) {const alt = liste; liste = [[]]; zone(); m = liste[0]; liste = alt;} const lu = lupen.flatMap(l => [...zuBild(l.x, l.y), l.radius * V.z, l.z || 1]).concat(new Array(8).fill(0)).slice(0, 8); const neu = []; neu.davor = {unsch: unsch * V.z, maske: m, lupen: lu}; liste.push(neu);}

// ---------- Ausgabe ----------
const halton = (i, b) => {let f = 1, r = 0; while (i > 0) {f /= b; r += f * (i % b); i = Math.floor(i / b);} return r;};
const auf = z => {g.bindFramebuffer(g.FRAMEBUFFER, z && z.r); g.viewport(0, 0, BREITE, HOEHE);};
export function ausgabe(t, teile, offen, film, korn) {   // film(t) sammelt die Zeichenaufrufe für einen Zeitpunkt, offen = Belichtungszeit
  n = teile; const P = []; for (let i = 0; i < n; i++) {liste = [[]]; film(t + ((i + .5) / n - .5) * offen); P.push(liste);} liste = null;
  const Jn = P.map((_, i) => {const k = (i * 7) % n, r = Math.sqrt((k + .5) / n), w = k * 2.399963; return {i, ab: [halton(i + 1, 2) * 1.1 - .55, halton(i + 1, 3) * 1.1 - .55], linse: [r * Math.cos(w), r * Math.sin(w)]};}), stufen = Math.max(...P.map(p => p.length)); let S = SUMME[0];
  for (let ph = 0; ph < stufen; ph++) {
    const vorher = S; S = SUMME[ph % 2]; let zone = false; if (ph) {   // Unschärfe aus der fertigen Summe der Schicht darunter
      const u = P.reduce((a, p) => a + (p[ph]?.davor.unsch || 0), 0) / n; zone = u > .4; if (zone) {UNSCH ||= ziel(); MASKE ||= ziel(1, g.RGBA8); nimm('bild', vorher.t); g.generateMipmap(g.TEXTURE_2D); auf(UNSCH); g.disable(g.BLEND); male('weich', {uUnsch: u});}}
    auf(S); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT);
    for (let i = 0; i < n; i++) {
      J = Jn[i]; const teil = P[i][ph] || [];
      if (ph) {if (zone) {auf(MASKE); g.clear(g.COLOR_BUFFER_BIT); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); for (const f of teil.davor?.maske || []) f();} auf(TEIL); g.disable(g.BLEND); nimm('bild', vorher.t); if (zone) {nimm('unscharf', UNSCH.t); nimm('maske', MASKE.t); male('zone', {uLupen: teil.davor?.lupen || VOR.uLupen});} else male('summe', {uStark: 1});}
      else {auf(TEIL); g.clear(g.COLOR_BUFFER_BIT);}
      g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); for (const f of teil) f();
      auf(S); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE); nimm('bild', TEIL.t); male('summe', {uStark: 1 / n});}}
  auf(null); g.disable(g.BLEND); nimm('bild', S.t); male('ende', {uZeit: korn}); g.finish();}
