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

// Personen-Symbole: Einheiten 1/4 Pixel, Füße bei y 0, Kopf bei etwa −222
function figur(c, typ) {
  const poly = (p, r = 2.5) => {c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.lineJoin = 'round'; c.lineWidth = r * 2; c.fill(); c.stroke();}, sp = (p, r) => {poly(p, r); poly(p.map(([x, y]) => [-x, y]), r);};
  const el = (x, y, a, b, w = 0) => {c.beginPath(); c.ellipse(x, y, a, b, w, 0, 7); c.fill();}, zug = (p, w) => {c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.lineJoin = c.lineCap = 'round'; c.lineWidth = w; c.stroke();};
  const weg = f => {c.globalCompositeOperation = 'destination-out'; f(); c.globalCompositeOperation = 'source-over';}, arm = (p, w, hand = 5) => {zug(p, w); const [x, y] = p.at(-1); el(x, y + 5, hand, hand + 1.5);}, bs = f => [-1, 1].forEach(f);
  c.fillStyle = c.strokeStyle = '#000';
  if (typ === 'm1') { // 18–24: T-Shirt, Rucksack, volles Haar
    poly([[-27, -168], [27, -168], [29, -122], [-29, -122]], 4); weg(() => poly([[-20, -172], [20, -172], [21, -112], [-21, -112]], 4));
    el(0, -196, 13, 16); el(1, -204, 14.5, 12.5); poly([[-12, -205], [-7, -216], [5, -219], [13, -213], [14, -204]], 2); poly([[-5, -184], [5, -184], [6, -168], [-6, -168]], 1);
    sp([[0, -170], [12, -170], [22, -164], [19, -140], [18, -98], [0, -98]]); bs(q => arm([[q * 24, -160], [q * 28, -128], [q * 27, -98]], 9.5, 4.5)); weg(() => bs(q => {zug([[q * 19, -146], [q * 21, -104]], 3); zug([[q * 11, -170], [q * 12, -132]], 3); zug([[q * 21, -138], [q * 34, -136]], 3);}));
    sp([[2, -98], [18, -98], [17, -50], [16, -6], [6, -6], [6, -50]], 1.5); sp([[5, -5], [16, -5], [20, -1], [5, -1]], 1.5); weg(() => zug([[-20, -99], [20, -99]], 2.6));
  } else if (typ === 'm2') { // 25–44: Hemd, Umhängetasche
    el(0, -203, 13.5, 17); el(0, -209, 14.8, 12); poly([[-6, -190], [6, -190], [7, -174], [-7, -174]], 1);
    sp([[0, -177], [12, -177], [27, -170], [25, -140], [22, -98], [0, -98]]); bs(q => arm([[q * 29, -165], [q * 33, -128], [q * 32, -94]], 11.5)); weg(() => {bs(q => zug([[q * 23.5, -150], [q * 25.5, -102]], 3)); zug([[15, -178], [-20, -112]], 4); poly([[-5, -179], [5, -179], [0, -166]], .5);});
    sp([[1.5, -98], [22, -98], [20, -50], [18, -6], [6, -6], [5, -50]], 1.5); sp([[5, -5], [18, -5], [23, -1], [5, -1]], 1.5); weg(() => {zug([[-24, -98], [24, -98]], 2.6); poly([[-45, -122], [-14, -122], [-14, -84], [-45, -84]], 5);}); poly([[-42, -118], [-18, -118], [-18, -89], [-42, -89]], 2.5); weg(() => zug([[-42, -107], [-18, -107]], 2.4));
  } else if (typ === 'm3') { // 45–69: Sakko, Krawatte
    el(0, -203, 14, 17.5); poly([[-7, -190], [7, -190], [8, -174], [-8, -174]], 1);
    sp([[0, -178], [12, -178], [28, -171], [28, -140], [27, -90], [0, -90]]); bs(q => arm([[q * 30.5, -164], [q * 35, -126], [q * 34, -92]], 12, 5));
    weg(() => {poly([[-9, -182], [9, -182], [0, -140]], .8); bs(q => {zug([[q * 24.5, -148], [q * 28, -94]], 3.2); zug([[q * 9.5, -178], [q * 13, -162], [q * 3, -141]], 2.2);}); zug([[0, -140], [0, -90]], 2.6);}); poly([[-2.6, -177], [2.6, -177], [3.2, -154], [0, -147], [-3.2, -154]], .6);
    sp([[1.5, -92], [24, -92], [21, -50], [19, -6], [6, -6], [5, -50]], 1.5); sp([[5, -5], [19, -5], [25, -1], [5, -1]], 1.5); weg(() => zug([[-31, -89], [31, -89]], 2.6));
  } else if (typ === 'm4') { // ab 70: Schirmmütze, Mantel, Gehstock
    el(3, -188, 13.5, 16); weg(() => poly([[-16, -193], [26, -191], [26, -189], [-16, -190]], .5)); poly([[-13, -194], [-13, -203], [-2, -210], [12, -207], [18, -199], [28, -195], [24, -193]], 2); poly([[-6, -176], [7, -176], [8, -162], [-8, -162]], 1);
    poly([[-10, -166], [13, -166], [29, -157], [30, -120], [31, -66], [-29, -66], [-29, -120], [-28, -156]]); arm([[-31, -150], [-35, -118], [-32, -90]], 12); arm([[32, -150], [40, -122], [44, -96]], 12);
    weg(() => {zug([[-24, -136], [-27, -72]], 3.2); zug([[26, -136], [30, -100], [30, -68]], 3.2); poly([[-6, -168], [9, -168], [2, -146]], .8); zug([[2, -146], [2, -66]], 2.6);});
    poly([[-22, -64], [-3, -64], [-5, -6], [-18, -6]], 1.5); poly([[5, -64], [24, -64], [21, -6], [8, -6]], 1.5); poly([[-23, -5], [-5, -5], [-5, -1], [-25, -1]], 1.5); poly([[8, -5], [22, -5], [28, -1], [8, -1]], 1.5); weg(() => zug([[-32, -64], [33, -64]], 2.6)); zug([[37, -98], [50, -98], [52, -2]], 5);
  } else if (typ === 'w1') { // 18–24: Pferdeschwanz, schmale Hose
    poly([[6, -206], [20, -205], [27, -192], [24, -168], [17, -160], [17, -184]], 2); weg(() => el(0, -193, 14.5, 17.5)); el(0, -193, 12.5, 15.5); el(0, -199, 13.5, 11); poly([[-4, -180], [4, -180], [5, -164], [-5, -164]], 1);
    sp([[0, -167], [9, -167], [20, -161], [15, -132], [19, -104], [0, -104]], 2.5); bs(q => arm([[q * 23, -156], [q * 25, -128], [q * 27, -100]], 8.5, 4)); weg(() => bs(q => zug([[q * 18.5, -146], [q * 17, -132], [q * 21, -108]], 3)));
    sp([[1.5, -104], [19.5, -104], [15, -50], [13, -6], [5, -6], [5, -50]], 1.5); sp([[4, -5], [13, -5], [17, -1], [4, -1]], 1.5); weg(() => zug([[-21, -105], [21, -105]], 2.6));
  } else if (typ === 'w2') { // 25–44: langes Haar, Kleid
    el(0, -199, 16.5, 16); poly([[-14, -200], [14, -200], [18, -170], [10, -164], [-10, -164], [-18, -170]], 3); weg(() => poly([[-7, -183], [7, -183], [8, -160], [-8, -160]], 1.5)); el(0, -194, 11.5, 14.5); poly([[-4, -182], [4, -182], [5, -165], [-5, -165]], 1);
    weg(() => bs(q => zug([[q * 6, -163], [q * 25, -157]], 3))); sp([[0, -166], [9, -164], [21, -158], [14, -130], [29, -74], [0, -74]], 2.5); bs(q => arm([[q * 24, -153], [q * 29, -126], [q * 33, -100]], 8.5, 4)); weg(() => {bs(q => zug([[q * 19, -146], [q * 18, -131], [q * 27, -98]], 3)); zug([[-16, -130], [16, -130]], 2.6);});
    sp([[5, -74], [15, -74], [13, -40], [12, -6], [6, -6], [5, -40]], 1.2); sp([[5, -5], [12, -5], [15, -1], [5, -1]], 1.5); weg(() => zug([[-33, -72.5], [33, -72.5]], 2.6));
  } else if (typ === 'w3') { // 45–69: Bob, Blazer, Handtasche
    el(0, -199, 17.5, 16); poly([[-14, -198], [14, -198], [14, -186], [11, -181], [-11, -181], [-14, -186]], 3.5); weg(() => zug([[-11, -178], [11, -178]], 3)); poly([[-4.5, -180], [4.5, -180], [6, -165], [-6, -165]], 1);
    sp([[0, -168], [10, -168], [24, -161], [19, -132], [26, -84], [0, -84]], 2.5); bs(q => arm([[q * 27, -156], [q * 31, -126], [q * 32, -98]], 10, 4.5)); weg(() => {bs(q => zug([[q * 22, -146], [q * 21.5, -130], [q * 27, -96]], 3)); poly([[-7, -171], [7, -171], [0, -140]], .8); zug([[0, -140], [0, -84]], 2.6);});
    poly([[-23, -84], [23, -84], [21, -50], [-21, -50]], 2); sp([[4, -48], [16, -48], [13, -6], [6, -6]], 1.2); sp([[5, -5], [13, -5], [17, -1], [5, -1]], 1.5); weg(() => {zug([[-29, -83], [29, -83]], 2.6); zug([[-26, -47], [26, -47]], 2);}); zug([[31, -100], [31, -82]], 2.5); weg(() => poly([[19, -84], [45, -84], [45, -54], [19, -54]], 4)); poly([[23, -80], [42, -80], [44, -59], [21, -59]], 2.5);
  } else { // w4, ab 70: Dutt, langer Mantel, Gehstock
    el(-9, -203, 7.5, 7); weg(() => el(1, -186, 14.5, 16)); el(1, -186, 13, 14.5); poly([[-5, -174], [6, -174], [7, -158], [-7, -158]], 1);
    poly([[-9, -161], [12, -161], [25, -154], [24, -122], [31, -48], [-29, -48], [-22, -122], [-24, -153]], 2.5); arm([[-26, -148], [-29, -118], [-26, -94]], 10, 4.5); arm([[27, -148], [35, -120], [39, -94]], 10, 4.5);
    weg(() => {zug([[-20, -136], [-22.5, -96]], 3); zug([[21, -136], [26, -98]], 3); poly([[-6, -164], [9, -164], [1.5, -144]], .8); zug([[1.5, -144], [1.5, -48]], 2.6);}); poly([[-15, -46], [-4, -46], [-5, -6], [-13, -6]], 1.2); poly([[6, -46], [17, -46], [15, -6], [7, -6]], 1.2); poly([[-15, -5], [-4, -5], [-4, -1], [-18, -1]], 1.5); poly([[7, -5], [16, -5], [20, -1], [7, -1]], 1.5); weg(() => zug([[-33, -46], [34, -46]], 2.6)); zug([[32, -96], [45, -96], [47, -2]], 5);
  }
}
export const SK = .75, SW = 96, SH = 186, SPR = {}; // Vorlagen in dreifacher Größe
export function sprite(typ, farbe, name) {const k = `${typ}|${name}`; if (SPR[k]) return SPR[k]; const c = mach(SW, SH); c.translate(SW / 2, SH - 8); c.scale(SK, SK); figur(c, typ); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-in'; const q = c.createLinearGradient(0, 8, 0, SH); q.addColorStop(0, rgb(farbe[0])); q.addColorStop(1, rgb(farbe[1])); c.fillStyle = q; c.fillRect(0, 0, SW, SH); return SPR[k] = c.canvas;}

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
