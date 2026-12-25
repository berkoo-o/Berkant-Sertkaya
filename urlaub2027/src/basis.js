// Grundlagen: Farben, Kurven, Kalender, Kachel, Schrift auf der Fläche, WebGL-Ausgabe (Teilbilder in linearem Licht, Licht im Hintergrund, Körnung)
export const W = 1080, H = 1920, BG = [11, 16, 23], SLATE = [126, 143, 168], TIEF = [44, 55, 72], WARM = [246, 240, 229], RED = [224, 30, 43];
export const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
export const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, u01 = (a, b, x) => cl((x - a) / (b - a));
export const oC = x => 1 - (1 - cl(x)) ** 3, iC = x => cl(x) ** 3, sicht = (a0, a1, b0, b1, t) => ss(a0, a1, t) * (1 - ss(b0, b1, t));
function bez(x1, y1, x2, y2) {return x => {if (x <= 0) return 0; if (x >= 1) return 1; let a = 0, b = 1, m; for (let i = 0; i < 20; i++) {m = (a + b) / 2; if (3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3 < x) a = m; else b = m;} return 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3;};}
export const eIO = bez(.6, 0, .18, 1), eWeg = bez(.5, 0, .12, 1); // ruhiges Anfahren, langes Auslaufen
export const feder = (u, f = 2.2, d = 11) => {if (u <= 0) return 0; const w = 2 * Math.PI * f; return 1 - Math.exp(-d * u) * (Math.cos(w * u) + d / w * Math.sin(w * u));}; // 0 → 1 mit kleinem Überschwingen
export const stoss = (u, f = 3.2, d = 9) => u <= 0 ? 0 : Math.exp(-d * u) * Math.sin(2 * Math.PI * f * u);
export const zuf = (i, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};

// ---------- Kalender: jeder Tag vom 1.1.2027 bis 30.4.2028, aus dem Datum gerechnet ----------
export const MON = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'], WT = ['MO', 'DI', 'MI', 'DO', 'FR', 'SA', 'SO'];
const wtag = (y, m, t) => (new Date(Date.UTC(y, m, t)).getUTCDay() + 6) % 7, ostern = y => {const a = y % 19, b = y / 100 | 0, c = y % 100, d = b / 4 | 0, e = b % 4, f = (b + 8) / 25 | 0, g = (b - f + 1) / 3 | 0, h = (19 * a + b - d - g + 15) % 30, i = c / 4 | 0, k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = (a + 11 * h + 22 * l) / 451 | 0, n = h + l - 7 * m + 114; return Date.UTC(y, (n / 31 | 0) - 1, n % 31 + 1);};
const FEST = new Map(); for (const y of [2027, 2028]) {const o = ostern(y), T1 = 864e5, D = (m, t) => Date.UTC(y, m - 1, t); for (const [d, n] of [[D(1, 1), 'Neujahr'], [o - 2 * T1, 'Karfreitag'], [o + T1, 'Ostermontag'], [D(5, 1), 'Tag der Arbeit'], [o + 39 * T1, 'Himmelfahrt'], [o + 50 * T1, 'Pfingstmontag'], [D(10, 3), 'Dt. Einheit'], [D(12, 25), '1. Feiertag'], [D(12, 26), '2. Feiertag']]) FEST.set(d, n);}
export const TAGE = [], AM = {}; for (let i = 0; i < 486; i++) {const d = new Date(Date.UTC(2027, 0, 1 + i)), y = d.getUTCFullYear(), m = d.getUTCMonth(), t = d.getUTCDate(), g = {i, y, m, t, wt: wtag(y, m, t), zeile: (wtag(y, m, 1) + t - 1) / 7 | 0, fest: FEST.get(+d) || '', id: `${y}-${m + 1}-${t}`}; g.we = g.wt > 4; TAGE.push(g); AM[g.id] = g;}
export const wochenIm = (y, m) => ((wtag(y, m, 1) + new Date(Date.UTC(y, m + 1, 0)).getUTCDate() - 1) / 7 | 0) + 1;

// ---------- Zeichenfläche und Schrift ----------
const cv = document.createElement('canvas'); cv.width = W; cv.height = H; export const g = cv.getContext('2d');
export const fnt = (wt, px, ls = 0) => {g.font = `${wt} ${px}px "Inter Tight"`; g.letterSpacing = `${(ls * px).toFixed(3)}px`;};
export const rr = (x, y, w, h, r) => {g.beginPath(); g.roundRect(x, y, Math.max(w, .01), Math.max(h, .01), Math.max(0, Math.min(r, w / 2, h / 2)));};
export function txt(s, x, y, px, wt = 600, col = WARM, a = 1, wo = 'left', ls = 0) {if (a <= .004) return; fnt(wt, px, ls); g.textAlign = wo; g.textBaseline = 'alphabetic'; g.fillStyle = rgb(col, a); g.fillText(s, x, y);}
export function rolle(s, x, y, px, wt, col, kIn, kOut = 0, wo = 'left') {if (kIn <= 0 || kOut >= 1) return; const h = px * 1.15; g.save(); g.beginPath(); g.rect(wo === 'center' ? x - 500 : wo === 'right' ? x - 900 : x - 12, y - px * .86, 1000, px * 1.14); g.clip(); txt(s, x, y + (1 - eIO(kIn)) * h - eIO(kOut) * h, px, wt, col, 1, wo); g.restore();} // Zeile gleitet durch ein Fenster
export function glut(x, y, r, a, c = RED) {if (a <= .003 || r <= 0) return; const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, rgb(c, a)); q.addColorStop(.35, rgb(c, a * .42)); q.addColorStop(.7, rgb(c, a * .09)); q.addColorStop(1, rgb(c, 0)); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r);}

// ---------- Kachel = ein Tag: vom Punkt im Jahresraster bis zur großen Karte dasselbe Ding ----------
export const NULL = {x: 0, y: 0, w: 10, h: 10, r: 5, f: SLATE, fa: 0, ra: 0, rc: SLATE, da: 0, zc: WARM, za: 0, zp: 20, zy: 0, wa: 0, wp: 24, wc: null, na: 0, np: 20, nm: '', a: 1, rot: 0, k: 1, qy: 1, gl: 0, zahl: ''};
const ZAHLEN = ['x', 'y', 'w', 'h', 'r', 'fa', 'ra', 'da', 'za', 'zp', 'zy', 'wa', 'wp', 'na', 'np', 'a', 'rot', 'k', 'qy', 'gl'];
export function mixP(p, q, k) {if (k <= 0) return p; if (k >= 1) return q; const o = {...q}; for (const n of ZAHLEN) o[n] = mix(p[n], q[n], k); o.f = p.fa <= 0 ? q.f : q.fa <= 0 ? p.f : mixc(p.f, q.f, k); o.rc = p.ra <= 0 ? q.rc : q.ra <= 0 ? p.rc : mixc(p.rc, q.rc, k); o.zc = mixc(p.zc, q.zc, k); if (p.zahl !== q.zahl && p.za > .1 && q.za > .1) {o.alt = p.zahl; o.rk = k;} if (p.nm !== q.nm) {o.nm = k < .5 ? p.nm : q.nm; o.na = k < .5 ? p.na * (1 - 2 * k) : q.na * (2 * k - 1);} return o;}
export function schein(p) {if (p.gl > .003 && p.a > .01) glut(p.x, p.y, Math.max(p.w, p.h) * p.k * 1.3, p.gl * p.a * p.fa);}
export function kachel(p, wl = '') {
  if (p.a <= .004 || p.k <= .01) return; const {w, h, r} = p; g.save(); g.globalAlpha *= cl(p.a); g.translate(p.x, p.y); if (p.rot) g.rotate(p.rot); g.scale(p.k, p.k * Math.max(.02, p.qy));
  if (p.fa > .004) {g.fillStyle = rgb(p.f, cl(p.fa)); rr(-w / 2, -h / 2, w, h, r); g.fill(); if (w > 60) {const q = g.createLinearGradient(0, -h / 2, 0, h / 2); q.addColorStop(0, `rgba(255,255,255,${.26 * p.fa})`); q.addColorStop(.4, `rgba(255,255,255,${.04 * p.fa})`); q.addColorStop(1, 'rgba(255,255,255,0)'); g.strokeStyle = q; g.lineWidth = 2; rr(-w / 2 + 1, -h / 2 + 1, w - 2, h - 2, r - 1); g.stroke();}}
  if (p.ra > .004) {const lw = w > 60 ? 2.5 : 2, wi = w - lw, hi = h - lw, U = 2 * (wi + hi) - (8 - 2 * Math.PI) * r, n = Math.max(8, Math.round(U / 26)); g.lineWidth = lw; if (p.da < 1) {g.strokeStyle = rgb(p.rc, p.ra * (1 - p.da)); rr(-wi / 2, -hi / 2, wi, hi, r); g.stroke();} if (p.da > 0) {g.strokeStyle = rgb(p.rc, p.ra * p.da); g.setLineDash([U / n * .56, U / n * .44]); g.lineCap = 'round'; rr(-wi / 2, -hi / 2, wi, hi, r); g.stroke(); g.setLineDash([]); g.lineCap = 'butt';}}
  if (w > 24 && p.qy > .14) {
    if (p.za > .01) {const zi = (s, dy, a) => {if (!s || a <= .01) return; g.save(); g.translate(-p.zp * .012, p.zp * .363 + p.zy + dy); g.scale(p.zp / 100, p.zp / 100); txt(s, 0, 0, 100, 800, p.zc, a * p.za, 'center', -.03); g.restore();}; if (p.alt && p.rk < 1) {g.save(); rr(-w / 2, -h / 2, w, h, r); g.clip(); zi(p.alt, -p.rk * h * .7, 1 - p.rk); zi(p.zahl, (1 - p.rk) * h * .7, p.rk); g.restore();} else zi(p.zahl, 0, 1);}
    if (p.wa > .01 && wl) txt(wl, 0, -h / 2 + p.wp * 1.45, p.wp, 800, p.wc || p.zc, p.wa * .72, 'center', .02);
    if (p.na > .01 && p.nm) txt(p.nm, 0, h / 2 - p.np * .78, p.np, 600, p.zc, p.na * .9, 'center');
  }
  g.restore();
}

// ---------- Ausgabe ----------
const gl = document.getElementById('c').getContext('webgl2', {alpha: false, antialias: false, preserveDrawingBuffer: true}); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
const VS = `#version 300 es
in vec2 p; out vec2 v; void main(){v=p*.5+.5; gl_Position=vec4(p,0.,1.);}`;
function prog(fs) {const P = gl.createProgram(); for (const [a, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {const q = gl.createShader(a); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); gl.attachShader(P, q);} gl.bindAttribLocation(P, 0, 'p'); gl.linkProgram(P); return P;}
const PA = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform vec3 L; uniform float n;
void main(){vec2 q=vec2(v.x*1080.,(1.-v.y)*1920.); vec3 top=vec3(.071,.098,.140), un=vec3(.028,.040,.060); vec3 g=mix(top,un,smoothstep(0.,1.,q.y/1920.));
 float d=length((q-L.xy)*vec2(1.,.72))/760.; g+=vec3(.040,.054,.076)*L.z*exp(-d*d*1.6); vec2 z=v-.5; g*=1.-.30*smoothstep(.28,.75,length(z*vec2(.86,1.))); vec4 c=texture(b,v); vec3 r=g*(1.-c.a)+c.rgb; o=vec4(pow(max(r,0.),vec3(2.2))/n,1.);}`);
const PB = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform float s;
float h(vec3 p){p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z);}
void main(){vec3 c=pow(texture(b,v).rgb,vec3(1./2.2)); vec2 f=floor(gl_FragCoord.xy); float n=h(vec3(f,s))+h(vec3(f+17.,s+3.))-1.; c+=n*.0125*(1.-.55*dot(c,vec3(.33))); o=vec4(c,1.);}`);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function tex(int, ty) {const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, int, W, H, 0, gl.RGBA, ty, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t;}
const tB = tex(gl.RGBA8, gl.UNSIGNED_BYTE), tA = tex(gl.RGBA32F, gl.FLOAT), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tA, 0); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
const uL = gl.getUniformLocation(PA, 'L'), uN = gl.getUniformLocation(PA, 'n'), uS = gl.getUniformLocation(PB, 's'), OFFEN = .010;
export function ausgabe(t, n, male, licht, bildNr) {
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (let i = 0; i < n; i++) {const q = t + (n > 1 ? ((i + .5) / n - .5) * OFFEN : 0); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.filter = 'none'; g.setLineDash([]); g.clearRect(0, 0, W, H); male(q);
    gl.useProgram(PA); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(uN, n); gl.bindTexture(gl.TEXTURE_2D, tB); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, cv); gl.uniform3f(uL, ...licht(q)); gl.drawArrays(gl.TRIANGLES, 0, 3);}
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(PB); gl.uniform1f(uS, bildNr % 97 + 1); gl.bindTexture(gl.TEXTURE_2D, tA); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
}
