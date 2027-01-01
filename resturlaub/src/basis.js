// Grundlagen (eigene Fassung nach urlaub2027/src/basis.js): Farben, Kurven, Schrift auf der Fläche, WebGL-Ausgabe (Teilbilder in linearem Licht, Licht im Hintergrund, Körnung)
export const W = 1080, H = 1920, BG = [11, 16, 23], SLATE = [126, 143, 168], TIEF = [44, 55, 72], WARM = [246, 240, 229], RED = [224, 30, 43];
export const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
export const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, u01 = (a, b, x) => cl((x - a) / (b - a));
export const oC = x => 1 - (1 - cl(x)) ** 3, iC = x => cl(x) ** 3, sicht = (a0, a1, b0, b1, t) => ss(a0, a1, t) * (1 - ss(b0, b1, t));
function bez(x1, y1, x2, y2) {return x => {if (x <= 0) return 0; if (x >= 1) return 1; let a = 0, b = 1, m; for (let i = 0; i < 20; i++) {m = (a + b) / 2; if (3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3 < x) a = m; else b = m;} return 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3;};}
export const eIO = bez(.6, 0, .18, 1), eWeg = bez(.5, 0, .12, 1); // ruhiges Anfahren, langes Auslaufen
export const feder = (u, f = 2.2, d = 11) => {if (u <= 0) return 0; const w = 2 * Math.PI * f; return 1 - Math.exp(-d * u) * (Math.cos(w * u) + d / w * Math.sin(w * u));}; // 0 → 1 mit kleinem Überschwingen
export const stoss = (u, f = 3.2, d = 9) => u <= 0 ? 0 : Math.exp(-d * u) * Math.sin(2 * Math.PI * f * u);
export const zuf = (i, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};

// ---------- Zeichenfläche und Schrift ----------
const cv = document.createElement('canvas'); cv.width = W; cv.height = H; export const g = cv.getContext('2d');
export const fnt = (wt, px, ls = 0) => {g.font = `${wt} ${px}px "Inter Tight"`; g.letterSpacing = `${(ls * px).toFixed(3)}px`;};
export const rr = (x, y, w, h, r) => {g.beginPath(); g.roundRect(x, y, Math.max(w, .01), Math.max(h, .01), Math.max(0, Math.min(r, w / 2, h / 2)));};
export function txt(s, x, y, px, wt = 600, col = WARM, a = 1, wo = 'left', ls = 0) {if (a <= .004) return; fnt(wt, px, ls); g.textAlign = wo; g.textBaseline = 'alphabetic'; g.fillStyle = rgb(col, a); g.fillText(s, x, y);}
export function rolle(s, x, y, px, wt, col, kIn, kOut = 0, wo = 'left') {if (kIn <= 0 || kOut >= 1) return; const h = px * 1.15; g.save(); g.beginPath(); g.rect(wo === 'center' ? x - 500 : wo === 'right' ? x - 900 : x - 12, y - px * .86, 1000, px * 1.14); g.clip(); txt(s, x, y + (1 - eIO(kIn)) * h - eIO(kOut) * h, px, wt, col, 1, wo); g.restore();} // Zeile gleitet durch ein Fenster
export function glut(x, y, r, a, c = RED) {if (a <= .003 || r <= 0) return; const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, rgb(c, a)); q.addColorStop(.35, rgb(c, a * .42)); q.addColorStop(.7, rgb(c, a * .09)); q.addColorStop(1, rgb(c, 0)); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r);}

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
