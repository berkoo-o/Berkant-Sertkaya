// Handwerkszeug: Kurven, Zeichenhilfen, Personen-Symbole und die WebGL-Stufe (Bewegungsunschärfe in linearem Licht, Hintergrund, Körnung)
export const W = 1080, H = 1920, BG = [13, 19, 28], IVORY = [247, 240, 226], SLATE = [126, 143, 168], TINTE = [17, 25, 37];
export const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`, mixc = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
export const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, u01 = (a, b, x) => cl((x - a) / (b - a));
export function bez(x1, y1, x2, y2) {const T = new Float64Array(1025); for (let j = 0; j <= 1024; j++) {const x = j / 1024; let a = 0, b = 1, m = 0; for (let i = 0; i < 26; i++) {m = (a + b) / 2; const v = 3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3; if (v < x) a = m; else b = m;} T[j] = 3 * m * (1 - m) ** 2 * y1 + 3 * m * m * (1 - m) * y2 + m ** 3;} T[0] = 0; T[1024] = 1; return x => {if (x <= 0) return 0; if (x >= 1) return 1; const q = x * 1024, i = q | 0; return T[i] + (T[i + 1] - T[i]) * (q - i);};}
export const eSchub = bez(.34, 0, .22, 1), eIO = bez(.6, 0, .2, 1), eWeg = bez(.5, 0, .16, 1), eFlug = bez(.5, 0, .35, 1), eAus = x => 1 - (1 - cl(x)) ** 3;
export const stoss = (u, f = 6, d = 11) => u <= 0 ? 0 : Math.exp(-d * u) * Math.sin(2 * Math.PI * f * u);
export const zuf = (i, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};
export const mach = (w = W, h = H) => {const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high'; return q;}, g = mach();
export const fnt = (c, wt, px, ls = 0) => {c.font = `${wt} ${px}px "Inter Tight"`; c.letterSpacing = `${(ls * px).toFixed(3)}px`;};
export const rr = (c, x, y, w, h, r) => {c.beginPath(); c.roundRect(x, y, Math.max(w, .01), Math.max(h, .01), Array.isArray(r) ? r : Math.max(0, Math.min(r, w / 2, h / 2)));};
export const text = (c, s, x, y, wt, px, f, al = 'left', ls = 0) => {fnt(c, wt, px, ls); c.textAlign = al; c.textBaseline = 'alphabetic'; c.fillStyle = f; c.fillText(s, x, y);};
const MESS = {}; export const breite = (s, wt, px, ls = 0) => {const k = `${s}|${wt}|${px}|${ls}`; if (MESS[k] === undefined) {g.save(); fnt(g, wt, px, ls); MESS[k] = g.measureText(s).width; g.restore();} return MESS[k];};
export function trog(c, x, y, w, h, r) {c.fillStyle = 'rgba(4,8,14,.55)'; rr(c, x, y, w, h, r); c.fill(); c.strokeStyle = 'rgba(150,170,200,.20)'; c.lineWidth = 1.5; rr(c, x + .75, y + .75, w - 1.5, h - 1.5, r - .75); c.stroke();}
export function helle(c, x, y, w, h, r) {c.save(); c.shadowColor = 'rgba(0,3,8,.55)'; c.shadowBlur = 18; c.shadowOffsetY = 5; const q = c.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, '#fffaf0'); q.addColorStop(1, '#ddd5c6'); c.fillStyle = q; rr(c, x, y, w, h, r); c.fill(); c.restore();}


// WebGL: Teilbilder in linearem Licht mitteln, Hintergrund, Randabdunklung, Körnung
const gl = document.getElementById('c').getContext('webgl2', {alpha: false, antialias: false, preserveDrawingBuffer: true}); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
const VS = `#version 300 es
in vec2 p; out vec2 v; void main(){v=p*.5+.5; gl_Position=vec4(p,0.,1.);}`;
function prog(fs) {const Q = gl.createProgram(); for (const [a, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {const q = gl.createShader(a); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); gl.attachShader(Q, q);} gl.bindAttribLocation(Q, 0, 'p'); gl.linkProgram(Q); return Q;}
const PA = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform vec3 L; uniform float n;
void main(){vec2 q=vec2(v.x*1080.,(1.-v.y)*1920.); vec3 g=mix(vec3(.066,.094,.140),vec3(.030,.038,.054),smoothstep(0.,1.,q.y/1920.));
 float d=length((q-L.xy)*vec2(1.,.8))/700.; g+=vec3(.050,.066,.092)*L.z*exp(-d*d*1.5); float e=length((q-vec2(420.,1180.))*vec2(.8,1.))/560.; g+=vec3(.030,.040,.058)*exp(-e*e*1.7);
 vec2 z=v-.5; g*=1.-.34*smoothstep(.28,.75,length(z*vec2(.86,1.))); vec4 c=texture(b,v); vec3 r=g*(1.-c.a)+c.rgb; o=vec4(pow(max(r,0.),vec3(2.2))/n,1.);}`);
const PB = prog(`#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D b; uniform float s;
float h(vec3 p){p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z);}
void main(){vec3 c=pow(texture(b,v).rgb,vec3(1./2.2)); vec2 f=floor(gl_FragCoord.xy); float n=h(vec3(f,s))+h(vec3(f+17.,s+3.))-1.; c+=n*.0125*(1.-.55*dot(c,vec3(.33))); o=vec4(c,1.);}`);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function tex(int, ty) {const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, int, W, H, 0, gl.RGBA, ty, null); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t;}
const tB = tex(gl.RGBA8, gl.UNSIGNED_BYTE), tA = tex(gl.RGBA32F, gl.FLOAT), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tA, 0);
gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
const uL = gl.getUniformLocation(PA, 'L'), uN = gl.getUniformLocation(PA, 'n'), uS = gl.getUniformLocation(PB, 's');
export function belichte(n, zeichne, korn) { // zeichne(i) malt auf g und gibt [x, y, Stärke] des Lichts zurück
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (let i = 0; i < n; i++) {
    const L = zeichne(i); gl.useProgram(PA); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(uN, n);
    gl.bindTexture(gl.TEXTURE_2D, tB); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, g.canvas); gl.uniform3f(uL, ...L); gl.drawArrays(gl.TRIANGLES, 0, 3);}
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(PB); gl.uniform1f(uS, korn); gl.bindTexture(gl.TEXTURE_2D, tA); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();}
