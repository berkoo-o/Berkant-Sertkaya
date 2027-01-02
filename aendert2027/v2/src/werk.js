// Werkzeug der Bühne: Zeichenfläche, GSAP-Kurven als Schlüsselbilder, Münzen und Scheiben als vorgezeichnete Bilder, Ausgabe über WebGL (Teilbilder in linearem Licht, farbiges Licht, Körnung)
import gsap from 'gsap'; import {CustomEase} from 'gsap/CustomEase'; gsap.registerPlugin(CustomEase);
CustomEase.create('ruhig', 'M0,0 C0.6,0 0.18,1 1,1'); CustomEase.create('weg', 'M0,0 C0.5,0 0.12,1 1,1'); CustomEase.create('ruck', 'M0,0 C0.08,0.72 0.2,1 1,1');
export const W = 1080, H = 1920, BG = [11, 16, 23], WARM = [246, 240, 229], SLATE = [126, 143, 168], TIEF = [30, 41, 62], KANTE = [62, 80, 112], RED = [224, 30, 43], GREEN = [47, 179, 95], GOLD = [240, 190, 88], BRAUN = [104, 92, 74];
export const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, u01 = (a, b, x) => cl((x - a) / (b - a));
const EC = new Map(); export const ease = n => {let f = EC.get(n); if (!f) EC.set(n, f = gsap.parseEase(n)); return f;};
/** Schlüsselbilder: K(t, [[zeit, wert], [zeit, wert, 'gsap-kurve'], …]), vor dem ersten und nach dem letzten bleibt der Wert stehen */
export function K(t, k) {if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t < k[i][0]) {const [a, v] = k[i - 1], [b, w, e = 'power2.inOut'] = k[i], u = ease(e)((t - a) / (b - a)); return v + (w - v) * u;} return k.at(-1)[1];}
export const G = (t, a, b, e = 'power2.inOut') => t <= a ? 0 : t >= b ? 1 : ease(e)((t - a) / (b - a));                       // 0 → 1 zwischen a und b
export const nach = (u, f = 3, d = 7) => u <= 0 ? 0 : Math.exp(-d * u) * Math.sin(2 * Math.PI * f * u);                     // Nachschwingen, beginnt bei 0
export const aus = (u, f = 3, d = 7) => u <= 0 ? 1 : Math.exp(-d * u) * Math.cos(2 * Math.PI * f * u);                      // Ausschwingen, beginnt bei 1
export const zuf = (i, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};

const neu = (w, h) => {const c = document.createElement('canvas'); c.width = w; c.height = h; return c;};
const haupt = neu(W, H); export let g = haupt.getContext('2d'); const HG = g;
/** zeichnet f auf eine eigene Fläche und merkt sie sich */
const BILD = new Map(); export function bild(name, w, h, f) {let c = BILD.get(name); if (!c) {c = neu(w, h); const alt = g; g = c.getContext('2d'); f(); g = alt; BILD.set(name, c);} return c;}
export const fnt = (wt, px, ls = 0) => {g.font = `${wt} ${px}px "Inter Tight"`; g.letterSpacing = `${(ls * px).toFixed(3)}px`;};
export const rr = (x, y, w, h, r) => {g.beginPath(); g.roundRect(x, y, Math.max(w, .01), Math.max(h, .01), typeof r === 'object' ? r : Math.max(0, Math.min(r, w / 2, h / 2)));};
export function txt(s, x, y, px, wt = 600, col = WARM, a = 1, wo = 'left', ls = 0) {if (a <= .004) return; fnt(wt, px, ls); g.textAlign = wo; g.textBaseline = 'alphabetic'; g.fillStyle = rgb(col, a); g.fillText(s, x, y);}
export const breite = (s, px, wt = 800, ls = -.02) => {fnt(wt, px, ls); return g.measureText(s).width;};
export const um = (x, y, k, f, rot = 0, ky = k) => {if (Math.abs(k) <= .002 || Math.abs(ky) <= .002) return; g.save(); g.translate(x, y); if (rot) g.rotate(rot); g.scale(k, ky); f(); g.restore();};
export const mit = (a, f) => {if (a <= .004) return; g.save(); g.globalAlpha *= cl(a); f(); g.restore();};
export const clip = (x, y, w, h, f) => {g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); f(); g.restore();};
export function glut(x, y, r, a, c) {if (a <= .003 || r <= 0) return; const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, rgb(c, a)); q.addColorStop(.35, rgb(c, a * .42)); q.addColorStop(.7, rgb(c, a * .09)); q.addColorStop(1, rgb(c, 0)); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r);}
export function platte(x, y, w, h, r, f, a = 1, glanz = .22) {if (a <= .003) return; g.fillStyle = typeof f === 'string' || f instanceof CanvasGradient ? f : rgb(f, a); rr(x, y, w, h, r); g.fill(); if (glanz > 0 && w > 30) {const q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, `rgba(255,255,255,${glanz * a})`); q.addColorStop(.35, `rgba(255,255,255,${.03 * a})`); q.addColorStop(1, `rgba(0,0,0,${.14 * a})`); g.strokeStyle = q; g.lineWidth = 2.5; rr(x + 1.25, y + 1.25, w - 2.5, h - 2.5, typeof r === 'object' ? r : r - 1); g.stroke();}}
/** weicher Schatten als vorgezeichnetes Bild */
export function schatten(x, y, w, h, a = .5) {if (a <= .01) return; const c = bild('schatten', 256, 256, () => {const q = g.createRadialGradient(128, 128, 10, 128, 128, 126); q.addColorStop(0, 'rgba(0,0,0,1)'); q.addColorStop(.45, 'rgba(0,0,0,.55)'); q.addColorStop(.75, 'rgba(0,0,0,.14)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256);}); g.save(); g.globalAlpha *= a; g.drawImage(c, x - w / 2, y - h / 2, w, h); g.restore();}

// ---------- Zeichen ----------
export const IC = Object.fromEntries(Object.entries({
  apo: 'M24 8h16v16h16v16H40v16H24V40H8V24h16z', zug: 'M18 7h28a8 8 0 0 1 8 8v24a8 8 0 0 1-8 8H18a8 8 0 0 1-8-8V15a8 8 0 0 1 8-8zM18 16v13h28V16zM20 36a3.600 3.600 0 1 0 .1 0zM44 36a3.600 3.600 0 1 0 .1 0zM18 50h7l-4 7h-7zM39 50h7l4 7h-7z', brief: 'M8 15h48L32 34zM8 21l24 19 24-19v28H8z', strom: 'M37 5 13 37h15l-3 22 25-33H34z',
  bett: 'M6 14h6v22h46v14h-6v-7H12v7H6zM16 24h10a5 5 0 0 1 5 5v3H16zM35 24h15a8 8 0 0 1 8 8H35z', sprit: 'M12 8h24a4 4 0 0 1 4 4v20h3a6 6 0 0 1 6 6v8a2.500 2.500 0 0 0 5 0V27l-7-7 3.500-3.500 7 7A6 6 0 0 1 59 27v19a7.500 7.500 0 0 1-15 0v-8a1 1 0 0 0-1-1h-3v19H8V12a4 4 0 0 1 4-4zM14 14v14h20V14z', lohn: 'M32 6a26 26 0 1 0 .1 0zM32 12a20 20 0 1 1-.1 0zM29 17h6v14l10 6-3 5-13-8z'}).map(([k, d]) => [k, new Path2D(d)]));
export function zeichen(k, x, y, s, col, a = 1) {if (a <= .004) return; g.save(); g.translate(x - s / 2, y - s / 2); g.scale(s / 64, s / 64); g.fillStyle = rgb(col, a); g.fill(IC[k], 'evenodd'); g.restore();}

// ---------- Münze: von vorn (kipp 0) bis fast von der Kante (kipp 1), mit Dicke und Riffelrand ----------
const F = {gold: [[255, 226, 148], [243, 194, 92], [188, 128, 38], [126, 80, 16]], rot: [[255, 104, 108], [226, 34, 46], [146, 10, 24], [255, 240, 232]], gruen: [[120, 228, 160], [46, 178, 94], [12, 96, 50], [240, 250, 240]], creme: [[255, 254, 250], [247, 242, 232], [196, 186, 166], [150, 136, 110]], silber: [[240, 244, 250], [184, 196, 214], [104, 118, 142], [60, 72, 94]]};
const S = 520; // Kantenlänge des Münzbilds
export function scheibe(farbe, inhalt = '', glatt = false) {
  return bild(`m|${farbe}|${inhalt}|${glatt}`, S, S, () => {const [h, m, d, sch] = F[farbe], c = S / 2, r = c - 6; let q = g.createLinearGradient(c - r * .7, c - r, c + r * .5, c + r); q.addColorStop(0, rgb(h)); q.addColorStop(.5, rgb(m)); q.addColorStop(1, rgb(d)); g.fillStyle = q; g.beginPath(); g.arc(c, c, r, 0, 7); g.fill();
    const ri = glatt ? r * .93 : r * .86; q = g.createLinearGradient(c - ri * .6, c - ri, c + ri * .6, c + ri); q.addColorStop(0, rgb(mixc(m, d, glatt ? .06 : .32))); q.addColorStop(.5, rgb(m)); q.addColorStop(1, rgb(mixc(m, h, .7))); g.fillStyle = q; g.beginPath(); g.arc(c, c, ri, 0, 7); g.fill();
    g.strokeStyle = rgb(h, .55); g.lineWidth = 3; g.beginPath(); g.arc(c, c, r - 2, Math.PI * .95, Math.PI * 1.75); g.stroke(); g.strokeStyle = rgb(d, .55); g.lineWidth = 2.5; g.beginPath(); g.arc(c, c, ri, 0, 7); g.stroke();
    if (!glatt) {g.save(); g.beginPath(); g.arc(c, c, ri, 0, 7); g.clip(); q = g.createLinearGradient(0, 0, S, S); q.addColorStop(.28, rgb(h, 0)); q.addColorStop(.40, rgb(h, .42)); q.addColorStop(.47, rgb(h, .10)); q.addColorStop(.52, rgb(h, .28)); q.addColorStop(.62, rgb(h, 0)); g.fillStyle = q; g.fillRect(0, 0, S, S); g.restore();}
    if (!inhalt) return; const zeig = (dx, col, a) => {if (IC[inhalt]) zeichen(inhalt, c + dx, c + dx, r * 1.02, col, a); else {const px = r * (inhalt.length > 3 ? .58 : inhalt.length > 2 ? .74 : inhalt.length > 1 ? .9 : 1.2); txt(inhalt, c + dx, c + px * .355 + dx, px, 800, col, a, 'center', -.03);}}; zeig(3, farbe === 'gold' ? F.gold[0] : [0, 0, 0], farbe === 'gold' ? .7 : .22); zeig(0, sch, 1);});
}
/** x, y = Mitte der Deckfläche · o: kipp 0…1, dick (Pixel bei voller Kippung), f, f2 und mk (Farbwechsel), inhalt, inhalt2, a, dreh */
export function muenze(x, y, r, o = {}) {
  const {kipp = 0, dick = 0, f = 'gold', f2 = f, mk = 0, inhalt = '€', inhalt2 = inhalt, a = 1, dreh = 0} = o; if (a <= .004 || r <= .5) return; const th = kipp * 1.405, c = Math.cos(th), s = Math.sin(th), d = dick * s, ry = Math.max(r * c, .5);
  g.save(); g.globalAlpha *= cl(a); g.translate(x, y); if (dreh && !kipp) g.rotate(dreh);
  if (d > .5) for (const [fa, al] of mk > 0 && f2 !== f ? [[f, 1], [f2, mk]] : [[f, 1]]) {const [h, m, dk] = F[fa], q = g.createLinearGradient(-r, 0, r, 0); q.addColorStop(0, rgb(mixc(dk, BG, .35), al)); q.addColorStop(.16, rgb(dk, al)); q.addColorStop(.36, rgb(h, al)); q.addColorStop(.52, rgb(m, al)); q.addColorStop(.82, rgb(dk, al)); q.addColorStop(1, rgb(mixc(dk, BG, .5), al));
    g.fillStyle = q; g.beginPath(); g.moveTo(-r, 0); g.lineTo(-r, d); g.ellipse(0, d, r, ry, 0, Math.PI, 0, true); g.lineTo(r, 0); g.ellipse(0, 0, r, ry, 0, 0, Math.PI, false); g.closePath(); g.fill();
    if (r > 50) {g.strokeStyle = rgb(mixc(dk, BG, .3), .5 * al); g.lineWidth = 2.2; g.beginPath(); for (let i = 1; i < 34; i++) {const w = Math.PI * i / 34, px = -r * Math.cos(w), py = ry * Math.sin(w); g.moveTo(px, py + d * .12); g.lineTo(px, py + d * .88);} g.stroke(); g.strokeStyle = rgb(h, .35 * al); g.lineWidth = 2; g.beginPath(); g.ellipse(0, d * .12, r, ry, 0, 0, Math.PI); g.stroke(); g.strokeStyle = rgb(BG, .45 * al); g.lineWidth = 3; g.beginPath(); g.ellipse(0, d - 1, r, ry, 0, 0, Math.PI); g.stroke();}}
  g.scale(1, ry / r); g.drawImage(scheibe(f, inhalt), -r, -r, 2 * r, 2 * r); if (mk > 0 && (f2 !== f || inhalt2 !== inhalt)) {g.globalAlpha *= cl(mk); g.drawImage(scheibe(f2, inhalt2), -r, -r, 2 * r, 2 * r);}
  g.restore();
}
/** Zahl, deren veränderte Stellen nach oben durchrollen */
export function rollzahl(a, b, k, x, y, px, col, wo = 'left', wt = 800, col2 = col) {
  fnt(wt, px, -.02); const br = s => g.measureText(s).width, n = Math.max(a.length, b.length); a = a.padStart(n); b = b.padStart(n); const wk = ease('ruhig')(cl(k)), ba = mix(br(a), br(b), wk); let xa = wo === 'right' ? x - ba : wo === 'center' ? x - ba / 2 : x;
  for (let i = 0; i < n; i++) {const wi = mix(br(a[i]), br(b[i]), wk); if (a[i] === b[i]) txt(b[i], xa, y, px, wt, mixc(col, col2, wk), 1, 'left', -.02); else {const e = ease('ruhig')(cl(k * (1 + .05 * (n - 1)) - (n - 1 - i) * .05)); g.save(); g.beginPath(); g.rect(xa - 20, y - px * .86, wi + 40, px * 1.1); g.clip(); txt(a[i], xa, y - e * px * 1.1, px, wt, col, 1, 'left', -.02); txt(b[i], xa, y + (1 - e) * px * 1.1, px, wt, col2, 1, 'left', -.02); g.restore();} xa += wi;}}
/** Zählwerk: Ziffern drehen wie bei einem Zähler, wert ist gebrochen */
export function zaehlwerk(wert, stellen, x, y, w, h, col = WARM) {for (let i = 0; i < stellen; i++) {const p = 10 ** (stellen - 1 - i), v = wert / p; let z = Math.floor(v) % 10, rest = i === stellen - 1 ? v % 1 : cl((v % 1 - (1 - 1 / p)) * p); const X = x + i * (w + 8); g.fillStyle = 'rgb(7,10,15)'; rr(X, y, w, h, 12); g.fill(); clip(X, y + 4, w, h - 8, () => {for (const d of [0, 1]) txt(String((z + d) % 10), X + w / 2, y + h * .5 + h * .255 + (d - rest) * h * .92, h * .72, 800, col, 1, 'center');}); const q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, 'rgba(0,0,0,.65)'); q.addColorStop(.3, 'rgba(0,0,0,0)'); q.addColorStop(.7, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(0,0,0,.65)'); g.fillStyle = q; rr(X, y, w, h, 12); g.fill();}}
/** Linie durch Punkte */
export const zug = P => {g.beginPath(); g.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) g.lineTo(P[i][0], P[i][1]);};
/** gerade Linie (k 0) rollt sich zum Kreis (k 1): Berührpunkt oben bei x0, y0; halbe Länge wächst von R·π auf la */
export function rolle(k, x0, y0, R, la = 1100, n = 96) {const kr = k / R, h = mix(la, Math.PI * R, ease('power2.out')(k)), P = []; for (let i = 0; i <= n; i++) {const s = -h + 2 * h * i / n, a = s * kr; P.push(Math.abs(kr) < 1e-6 ? [x0 + s, y0] : [x0 + Math.sin(a) / kr, y0 + (1 - Math.cos(a)) / kr]);} return P;}

// ---------- Ausgabe ----------
const gl = document.getElementById('c').getContext('webgl2', {alpha: false, antialias: false, preserveDrawingBuffer: true}); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
const VS = `#version 300 es
in vec2 p; out vec2 v; void main(){v=p*.5+.5; gl_Position=vec4(p,0.,1.);}`;
function prog(fs) {const P = gl.createProgram(); for (const [a, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {const q = gl.createShader(a); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); gl.attachShader(P, q);} gl.bindAttribLocation(P, 0, 'p'); gl.linkProgram(P); return P;}
const PA = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform vec3 L,C; uniform float n,O;
void main(){vec2 q=vec2(v.x*1080.,(1.-v.y)*1920.); vec3 g=mix(vec3(.066,.090,.130),vec3(.026,.037,.056),smoothstep(0.,1.,q.y/1920.));
 float d=length((q-L.xy)*vec2(1.,.80))/700.; g+=C*L.z*exp(-d*d*1.9); vec2 z=v-.5; g*=1.-.30*smoothstep(.28,.75,length(z*vec2(.86,1.)));
 vec4 c=texture(b,v); float m=smoothstep(536.,584.,q.y)*(1.-smoothstep(1352.,1392.,q.y)); m=mix(m,1.,O); c*=m; vec3 r=g*(1.-c.a)+c.rgb; o=vec4(pow(max(r,0.),vec3(2.2))/n,1.);}`);
const PB = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform float s;
float h(vec3 p){p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z);}
void main(){vec3 c=pow(texture(b,v).rgb,vec3(1./2.2)); vec2 f=floor(gl_FragCoord.xy); float n=h(vec3(f,s))+h(vec3(f+17.,s+3.))-1.; c+=n*.0125*(1.-.55*dot(c,vec3(.33))); o=vec4(c,1.);}`);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function tex(int, ty) {const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, int, W, H, 0, gl.RGBA, ty, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t;}
const tB = tex(gl.RGBA8, gl.UNSIGNED_BYTE), tA = tex(gl.RGBA32F, gl.FLOAT), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tA, 0); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
const uL = gl.getUniformLocation(PA, 'L'), uC = gl.getUniformLocation(PA, 'C'), uN = gl.getUniformLocation(PA, 'n'), uO = gl.getUniformLocation(PA, 'O'), uS = gl.getUniformLocation(PB, 's'), OFFEN = .0105;
/** male(t) zeichnet ein Teilbild, licht(t) → [x, y, Stärke, r, g, b] */
export function ausgabe(t, n, male, licht, bildNr) {
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); g = HG;
  for (let i = 0; i < n; i++) {const q = t + (n > 1 ? ((i + .5) / n - .5) * OFFEN : 0); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H); male(q);
    gl.useProgram(PA); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(uN, n); gl.bindTexture(gl.TEXTURE_2D, tB); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, haupt); const l = licht(q); gl.uniform3f(uL, l[0], l[1], l[2]); gl.uniform3f(uC, l[3], l[4], l[5]); gl.uniform1f(uO, l[6] || 0); gl.drawArrays(gl.TRIANGLES, 0, 3);}
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(PB); gl.uniform1f(uS, bildNr % 97 + 1); gl.bindTexture(gl.TEXTURE_2D, tA); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
}
