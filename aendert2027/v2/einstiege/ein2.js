// Einstieg 2 „Die 2027 verschluckt dein Geld“: lackierte Ziffern (je Bildpunkt berechnete Körper), die 0 ist ein Schlund, drei Scheine (gewölbtes Netz in WebGL) rollen sich hinein; danach kippen 2, 2 und 7 weg und die 0 wird zur Tablette
import {g, W, H, WARM, SLATE, RED, BG, rgb, mixc, cl, mix, ss, K, G, nach, aus, zuf, ease, bild, rr, txt, um, mit, clip, glut, schatten, muenze} from './werk.js';
const PI = Math.PI, P = 1400, VX = 540, VY = 545, TIEFE = 190, BASIS = 1050, HOCH = 428, OBEN = BASIS - HOCH, PAD = 84, SK = 1.25, HX = 433, HY = BASIS - HOCH / 2;
const R3 = [.5455, 1.6364, 2.7273], X2A = 70, B2 = 206, B7 = 200, LU = 11, NB = 292; // Treffer, linke Kante der ersten 2, Breiten, Lücke, Ruhebreite der 0
const X0 = X2A + B2 + LU, X2B = X0 + NB + LU, X7 = X2B + B2 + LU;
const lin = c => c.map(v => (v / 255) ** 2.2), ROT = lin([226, 26, 40]), CREME = lin([248, 243, 233]);

// ---------- Abstandsfeld und Körper ----------
const INF = 1e20; let F_, V_, Z_;
function edt1(a, o, st, n) {V_[0] = 0; Z_[0] = -INF; Z_[1] = INF; F_[0] = a[o]; for (let q = 1, k = 0, s = 0; q < n; q++) {F_[q] = a[o + q * st]; const q2 = q * q; do {const r = V_[k]; s = (F_[q] - F_[r] + q2 - r * r) / (q - r) / 2;} while (s <= Z_[k] && --k > -1); k++; V_[k] = q; Z_[k] = s; Z_[k + 1] = INF;} for (let q = 0, k = 0; q < n; q++) {while (Z_[k + 1] < q) k++; const r = V_[k], d = q - r; a[o + q * st] = F_[r] + d * d;}}
function feld(A, w, h) {
  const n = w * h, o = new Float64Array(n), i = new Float64Array(n), m = Math.max(w, h) + 2; F_ = new Float64Array(m); V_ = new Uint16Array(m); Z_ = new Float64Array(m);
  for (let j = 0; j < n; j++) {const a = A[j * 4 + 3] / 255; if (a >= 1) {o[j] = 0; i[j] = INF;} else if (a <= 0) {o[j] = INF; i[j] = 0;} else {const d = .5 - a; o[j] = d > 0 ? d * d : 0; i[j] = d < 0 ? d * d : 0;}}
  for (const a of [o, i]) {for (let x = 0; x < w; x++) edt1(a, x, w, h); for (let y = 0; y < h; y++) edt1(a, y * w, 1, w);}
  const s = new Float32Array(n), r = new Float32Array(n); for (let j = 0; j < n; j++) s[j] = Math.sqrt(o[j]) - Math.sqrt(i[j]);
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {const j = y * w + x; r[j] = (s[j] * 4 + (s[j - 1] + s[j + 1] + s[j - w] + s[j + w]) * 2 + s[j - w - 1] + s[j - w + 1] + s[j + w - 1] + s[j + w + 1]) / 16;} for (let x = 0; x < w; x++) r[x] = s[x], r[n - w + x] = s[n - w + x]; for (let y = 0; y < h; y++) r[y * w] = s[y * w], r[y * w + w - 1] = s[y * w + w - 1]; return r;
}
function weich(S, w, h, R) {let a = Float32Array.from(S), b = new Float32Array(a.length); const k = 1 / (2 * R + 1); for (let n = 0; n < 3; n++) {
  for (let y = 0; y < h; y++) {let o = y * w, q = a[o] * (R + 1); for (let x = 0; x < R; x++) q += a[o + x]; for (let x = 0; x < w; x++) {q += a[o + Math.min(x + R, w - 1)]; b[o + x] = q * k; q -= a[o + Math.max(x - R, 0)];}}
  for (let x = 0; x < w; x++) {let q = b[x] * (R + 1); for (let y = 0; y < R; y++) q += b[x + y * w]; for (let y = 0; y < h; y++) {q += b[x + Math.min(y + R, h - 1) * w]; a[x + y * w] = q * k; q -= b[x + Math.max(y - R, 0) * w];}}} return a;}
const LI = (() => {const v = [-.38, -.74, .56], l = Math.hypot(...v); return v.map(q => q / l);})(), st = (a, b, x) => {x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x);};
const AUS = [0, 0, 0];
/** Lack: n Normale, X Y Ort auf der Bühne, z Tiefe hinter der Vorderkante, mt Tablettenanteil */
function lack(nx, ny, nz, X, Y, z, fa) {
  let vx = VX - X, vy = VY - Y, vz = P + z; const l = Math.hypot(vx, vy, vz); vx /= l; vy /= l; vz /= l; const nv = Math.max(nx * vx + ny * vy + nz * vz, 0), rx = 2 * nv * nx - vx, ry = 2 * nv * ny - vy, rz = 2 * nv * nz - vz;
  const dif = Math.max(0, nx * LI[0] + ny * LI[1] + nz * LI[2]), hoch = cl((BASIS - Y) / HOCH), fr = .10 + .90 * (1 - nv) ** 3, rl = Math.max(0, rx * LI[0] + ry * LI[1] + rz * LI[2]);
  const kasten = st(.18, .72, -ry), band = nz > .9 ? st(0, 1, 1 - Math.abs((X - 540) * .0042 + (Y - 850) * .0021 + .62) * 1.9) * .5 + st(0, 1, 1 - Math.abs((X - 540) * .0042 + (Y - 850) * .0021 - 1.05) * 2.4) * .34 : 0, links = st(.5, .8, -rx) * .35, rechts = st(.45, .95, rx) * .30;
  const grund = .15 + 1.28 * dif * (.60 + .40 * hoch), t = Math.exp(-z / 120), gl = (kasten * (.30 + .9 * fr) + .9 * rl ** 34 + links * fr * 1.6) * (z > 0 ? .55 : 1) + band * .10;
  for (let i = 0; i < 3; i++) AUS[i] = (fa[i] * grund * (1 + band * .55) + gl * [1, .86, .82][i] * .62 + rechts * [.04, .065, .13][i]) * (z > 0 ? .12 + .88 * t : 1);
}
const neu = (w, h) => {const c = document.createElement('canvas'); c.width = w; c.height = h; return c;}, g8 = v => 255 * (v <= 0 ? 0 : v >= 1 ? 1 : v ** (1 / 2.2)), ton = v => v / (1 + .22 * v) * 1.1;
/** pfad(c) zeichnet die Form weiß; w × h Umriss, wx wy linke obere Ecke auf der Bühne; loch: Mittellinie des Rings → eigener Schlund */
function koerper(w, h, wx, wy, pfad, {tiefe = TIEFE, farbe = ROT, loch = null, fas = 15, sk = SK} = {}) {
  const bw = Math.ceil((w + 2 * PAD) * sk), bh = Math.ceil((h + 2 * PAD) * sk), m = neu(bw, bh), c = m.getContext('2d', {willReadFrequently: true}); c.scale(sk, sk); c.translate(PAD, PAD); c.fillStyle = '#fff'; pfad(c, sk);
  const S = feld(c.getImageData(0, 0, bw, bh).data, bw, bh), a = neu(bw, bh), ca = a.getContext('2d'), ia = ca.createImageData(bw, bh), A = ia.data, b = loch ? neu(bw, bh) : null, cb = b?.getContext('2d'), ib = cb?.createImageData(bw, bh), B = ib?.data, cx = VX - wx, cy = VY - wy;
  const S2 = weich(S, bw, bh, Math.round(1.6 * sk)), probe = F => (x, y) => {x = (x + PAD) * sk - .5; y = (y + PAD) * sk - .5; x = x < 0 ? 0 : x > bw - 1.01 ? bw - 1.01 : x; y = y < 0 ? 0 : y > bh - 1.01 ? bh - 1.01 : y; const i = x | 0, j = y | 0, u = x - i, v = y - j, o = j * bw + i; return ((F[o] * (1 - u) + F[o + 1] * u) * (1 - v) + (F[o + bw] * (1 - u) + F[o + bw + 1] * u) * v) / sk;}, s = probe(S), s2 = probe(S2);
  let gx = 0, gy = 0; const grad = (x, y) => {gx = s2(x + 1.6, y) - s2(x - 1.6, y); gy = s2(x, y + 1.6) - s2(x, y - 1.6); const l = Math.hypot(gx, gy) || 1; gx /= l; gy /= l;};
  for (let j = 0; j < bh; j++) for (let i = 0; i < bw; i++) {
    const o = j * bw + i, x = (i + .5) / sk - PAD, y = (j + .5) / sk - PAD, d0 = S[o] / sk, a0 = cl(.5 - d0 * sk), lat = Math.max(Math.hypot(x - cx, y - cy) / P, 1e-4), innen = loch && loch(x, y); let r = 0, gg = 0, bb = 0, al = 0;
    if (a0 > 0) {const t = cl(-d0 / fas); if (t < 1) {grad(x, y); const k = Math.sqrt(1 - t * t); lack(gx * k, gy * k, t, wx + x, wy + y, 0, farbe);} else lack(0, 0, 1, wx + x, wy + y, 0, farbe); r = g8(ton(AUS[0])); gg = g8(ton(AUS[1])); bb = g8(ton(AUS[2])); al = a0;}
    if (a0 < 1 && !innen && tiefe > 1) {let z = .5, mi = 9, zm = 0, hit = 0, pz = 0, pd = 0; while (z < tiefe) {const q = 1 + z / P, d = s(cx + (x - cx) * q, cy + (y - cy) * q); if (d < mi) mi = d, zm = z; if (d < .02) {hit = 1; if (pd > .02) zm = pz + (z - pz) * (pd - .02) / (pd - d); break;} pz = z; pd = d; if (d > lat * (tiefe - z) + 1.5) break; z += Math.max(d, .25) / lat;} const a1 = hit ? 1 : cl(.5 - mi * sk);
      if (a1 > 0) {const q = 1 + zm / P, X = cx + (x - cx) * q, Y = cy + (y - cy) * q; grad(X, Y); lack(gx, gy, 0, wx + X, wy + Y, Math.max(zm, .01), farbe); const k = (1 - al) * a1, n = al + k; r = (r * al + g8(ton(AUS[0])) * k) / n; gg = (gg * al + g8(ton(AUS[1])) * k) / n; bb = (bb * al + g8(ton(AUS[2])) * k) / n; al = n;}}
    const p = o * 4; A[p] = r; A[p + 1] = gg; A[p + 2] = bb; A[p + 3] = al * 255;
    if (innen && d0 > -3) {let z = 0, q = 1; for (let n = 0; n < 60 && z < 2600; n++) {q = 1 + z / P; const d = s(cx + (x - cx) * q, cy + (y - cy) * q); if (d < .05) break; z += Math.max(d, .3) / lat;} const X = cx + (x - cx) * q, Y = cy + (y - cy) * q; grad(X, Y); lack(gx, gy, 0, wx + X, wy + Y, z * .55 + .01, farbe); const k = Math.exp(-z / 420); B[p] = g8(AUS[0] * k + .0022); B[p + 1] = g8(AUS[1] * k * .8 + .0008); B[p + 2] = g8(AUS[2] * k * .8 + .0014); B[p + 3] = 255;}
  }
  ca.putImageData(ia, 0, 0); cb?.putImageData(ib, 0, 0);
  const halb = c => {if (!c || sk <= SK) return c; const k = neu(Math.round(bw * SK / sk), Math.round(bh * SK / sk)), q = k.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(c, 0, 0, k.width, k.height); return k;};
  const sp = neu(Math.ceil(w + 2 * PAD), 190), cs = sp.getContext('2d'); cs.save(); cs.translate(0, h + PAD); cs.scale(1, -1); for (const q of [b, a]) if (q) cs.drawImage(q, 0, 0, w + 2 * PAD, h + 2 * PAD); cs.restore(); cs.globalCompositeOperation = 'destination-in'; const v = cs.createLinearGradient(0, 0, 0, 170); v.addColorStop(0, 'rgba(0,0,0,.34)'); v.addColorStop(.35, 'rgba(0,0,0,.13)'); v.addColorStop(1, 'rgba(0,0,0,0)'); cs.fillStyle = v; cs.fillRect(0, 0, sp.width, 190);
  return {a: halb(a), b: halb(b), sp, w, h};
}
/** Ziffer aus Inter Tight 800, schmal gesetzt, Strichstärken ausgeglichen */
function ziffer(z, w) {return (c, sk) => {
  const T = neu(c.canvas.width, c.canvas.height), q = T.getContext('2d'); q.scale(sk, sk); q.translate(PAD, PAD); q.font = '800 500px "Inter Tight"'; q.fillStyle = '#fff'; const m = q.measureText(z), gw = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, gh = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent, dx = 4.5, dy = 8, kx = (w - 2 * dx) / gw, ky = (HOCH + 2 * dy) / gh;
  for (let i = -6; i <= 6; i++) {q.save(); q.translate(dx + i / 6 * dx, -dy); q.scale(kx, ky); q.fillText(z, m.actualBoundingBoxLeft, m.actualBoundingBoxAscent); q.restore();}
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); const n = Math.round(dy * sk); c.drawImage(T, 0, 0); c.globalCompositeOperation = 'destination-in'; for (let s = -n; s <= n; s++) if (s) c.drawImage(T, 0, s); c.restore();
};}
const oval = (c, x, y, a, b, n) => {for (let i = 0; i <= 160; i++) {const w = i / 160 * 2 * PI, u = Math.cos(w), v = Math.sin(w), X = x + a * Math.sign(u) * Math.abs(u) ** (2 / n), Y = y + b * Math.sign(v) * Math.abs(v) ** (2 / n); i ? c.lineTo(X, Y) : c.moveTo(X, Y);} c.closePath();};
const KO = new Map(), hol = (k, f) => {let v = KO.get(k); if (!v) KO.set(k, v = f()); return v;};
const ZI = {a: () => hol('a', () => koerper(B2, HOCH, X2A, OBEN, ziffer('2', B2), {sk: 2 * SK})), b: () => hol('b', () => koerper(B2, HOCH, X2B, OBEN, ziffer('2', B2), {sk: 2 * SK})), c: () => hol('c', () => koerper(B7, HOCH, X7, OBEN, ziffer('7', B7), {sk: 2 * SK}))};
/** 0: f = {x, y Mitte, w, h, sv, sh, n, m (0 rot … 1 creme), tief} */
function null0(f) {const q = (v, s) => Math.round(v / s) * s, w = q(f.w, 2), h = q(f.h, 2), sv = q(f.sv, 1), sh = q(f.sh, 1), n = q(f.n, .05), m = q(f.m, .05), ti = q(f.tief, .05), X = f.m || f.tief < 1 ? q(f.x, 8) : HX, Y = f.tief < 1 ? q(f.y, 8) : BASIS - h / 2;
  return hol(`0|${w}|${h}|${sv}|${sh}|${n.toFixed(2)}|${m.toFixed(2)}|${ti.toFixed(2)}|${X}|${Y}`, () => koerper(w, h, X - w / 2, Y - h / 2, c => {c.beginPath(); oval(c, w / 2, h / 2, w / 2, h / 2, n); oval(c, w / 2, h / 2, w / 2 - sv, h / 2 - sh, n); c.fill('evenodd');}, {tiefe: TIEFE * ti, farbe: mixc(ROT, CREME, m), fas: Math.min(15, sv * .42), loch: (x, y) => Math.abs((x - w / 2) / (w / 2 - sv / 2)) ** n + Math.abs((y - h / 2) / (h / 2 - sh / 2)) ** n < 1}));}

// ---------- Geldschein ----------
const SW = 620, SH = 1180; // Hochformat: unten ist das Ende beim Zuschauer
const SCH = [{z: '50', h: [232, 238, 222], m: [158, 190, 160], d: [26, 78, 60], s: [204, 150, 84]}, {z: '20', h: [232, 238, 222], m: [158, 190, 160], d: [26, 78, 60], s: [204, 150, 84]}, {z: '50', h: [232, 238, 222], m: [158, 190, 160], d: [26, 78, 60], s: [204, 150, 84]}];
const schein = i => bild('ein2s' + SCH[i].z, SW, SH, () => {const {z, h, m, d, s} = SCH[i]; let q = g.createLinearGradient(0, 0, SW, SH); q.addColorStop(0, rgb(mixc(h, m, .75))); q.addColorStop(.35, rgb(mixc(h, m, .25))); q.addColorStop(.62, rgb(mixc(h, m, .45))); q.addColorStop(1, rgb(mixc(h, m, .9))); g.fillStyle = q; g.fillRect(0, 0, SW, SH);
  g.save(); g.beginPath(); g.rect(26, 26, SW - 52, SH - 52); g.clip(); g.lineWidth = 1.5; // Guillochen
  for (let k = 0; k < 46; k++) {g.strokeStyle = rgb(d, .20); g.beginPath(); for (let y = 0; y <= SH; y += 10) {const x = -40 + k * 15.5 + 34 * Math.sin(y * .0105 + k * .22) + 12 * Math.sin(y * .031 - k * .35); y ? g.lineTo(x, y) : g.moveTo(x, y);} g.stroke();}
  const ros = (x, y, R, n, a, c) => {g.fillStyle = rgb(mixc(h, m, .2), .8); g.beginPath(); g.arc(x, y, R * 1.02, 0, 7); g.fill(); g.strokeStyle = rgb(c, a); g.lineWidth = 1.7; for (let k = 0; k < 10; k++) {g.beginPath(); for (let w = 0; w <= 360; w += 1) {const u = w * PI / 180, r = R * (.70 + .28 * Math.cos(n * u + k * PI / 5) * (.55 + .45 * Math.cos(k * PI / 5))); w ? g.lineTo(x + r * Math.cos(u), y + r * Math.sin(u)) : g.moveTo(x + r * Math.cos(u), y + r * Math.sin(u));} g.stroke();}};
  ros(SW / 2, 400, 212, 18, .5, d); ros(SW / 2, 400, 104, 12, .75, d); g.fillStyle = rgb(mixc(h, m, .1)); g.beginPath(); g.arc(SW / 2, 400, 44, 0, 7); g.fill(); g.strokeStyle = rgb(d, .8); g.lineWidth = 3; g.stroke(); g.restore();
  q = g.createLinearGradient(0, 640, SW, 800); [[0, [214, 222, 224]], [.2, [250, 252, 250]], [.38, [186, 206, 214]], [.55, [252, 246, 226]], [.72, [206, 196, 214]], [.88, [248, 250, 250]], [1, [190, 204, 206]]].forEach(([k, c]) => q.addColorStop(k, rgb(c))); g.fillStyle = q; g.fillRect(0, 676, SW, 62); g.fillStyle = rgb(d, .5); g.fillRect(0, 674, SW, 2.5); g.fillRect(0, 737, SW, 2.5); // Silberstreifen
  for (let k = 0; k < 9; k++) txt(z, 46 + k * 68, 718, 30, 800, d, .30);
  g.strokeStyle = rgb(d, .75); g.lineWidth = 4; rr(24, 24, SW - 48, SH - 48, 20); g.stroke(); g.strokeStyle = rgb(d, .4); g.lineWidth = 2; rr(35, 35, SW - 70, SH - 70, 14); g.stroke();
  txt(z, SW / 2, 1066, 372, 800, d, 1, 'center', -.05); txt(z, 66, 142, 104, 800, d, .95, 'left', -.03); txt(z, SW - 66, 142, 104, 800, d, .95, 'right', -.03);
  g.fillStyle = rgb(s, .9); rr(66, 1100, 130, 14, 7); g.fill(); g.fillStyle = rgb(d, .55); rr(210, 1100, 62, 14, 7); g.fill();
});
const BP = [[600, 1345, 700], [470, 985, 260], [0, 0, -10]], KU = new Map();
/** Bahn eines Scheins: s = Weg bis zur Lochebene (negativ davor, positiv im Schlund) */
function bahn(k) {return hol('bahn' + k, () => {const A = [[[640, 1345, 690], [520, 1000, 250]], [[372, 1345, 690], [375, 1000, 250]], [[560, 1345, 690], [480, 1000, 250]]][k], E = [HX, HY + 4, 0], Q = []; let L = 0, v = null; for (let i = 0; i <= 200; i++) {const u = 1 - i / 200, p = [0, 1, 2].map(j => (1 - u) ** 2 * A[0][j] + 2 * u * (1 - u) * A[1][j] + u * u * E[j]); if (v) L += Math.hypot(p[0] - v[0], p[1] - v[1], p[2] - v[2]); Q.push([-L, ...p]); v = p;} const a = Q[199], b = Q[200], l = Math.hypot(b[1] - a[1], b[2] - a[2], b[3] - a[3]); return {Q, e: [1, 2, 3].map(j => (b[j] - a[j]) / l)};});}
function ort(k, s) {if (s >= 0) return [HX, HY + 4, -s]; const {Q, e} = bahn(k), L = -Q[200][0]; if (-s >= L) return [1, 2, 3].map((j, i) => Q[200][j] + e[i] * (-s - L)); let a = 0, b = 200; while (b - a > 1) {const m = (a + b) >> 1; if (-Q[m][0] <= -s) a = m; else b = m;} const u = (s - Q[a][0]) / (Q[b][0] - Q[a][0]); return [1, 2, 3].map(j => mix(Q[a][j], Q[b][j], u));}
let GL = null;
function glStart() {const c = neu(W, H), q = c.getContext('webgl2', {alpha: true, antialias: true, premultipliedAlpha: true, depth: true}); const P_ = q.createProgram(); for (const [a, s] of [[q.VERTEX_SHADER, `#version 300 es
layout(location=0) in vec4 p; layout(location=1) in vec3 n; layout(location=2) in vec3 u; out vec3 N; out vec3 U; void main(){gl_Position=p; N=n; U=u;}`], [q.FRAGMENT_SHADER, `#version 300 es
precision highp float; in vec3 N; in vec3 U; out vec4 o; uniform sampler2D b; uniform float seite, blitz;
void main(){ float z=U.z; if(seite*z<0.) discard; vec3 n=normalize(N); float vorn=step(0.,n.z+.0001); vec3 c=pow(texture(b,U.xy,smoothstep(380.,660.,z)*2.6).rgb,vec3(2.2)); if(vorn<.5){n=-n; c=mix(c,vec3(.42,.5,.40),.72)*.55;}
 vec3 l=normalize(vec3(-.38,-.80,.46)); float d=max(0.,dot(n,l)), e=max(0.,-n.y); vec3 r=reflect(vec3(0.,0.,-1.),n); float gl=pow(max(0.,dot(r,normalize(vec3(-.3,-.86,.42)))),14.);
 c*=.20+1.02*d; c+=vec3(1.,.97,.9)*gl*.20; vec2 k=min(U.xy,1.-U.xy)*vec2(310.,590.); float ra=1.-smoothstep(.6,2.6,min(k.x,k.y)); c+=ra*.34*(.4+d);
 float nah=smoothstep(70.,0.,abs(z))*step(0.,z); c*=mix(1.,.72,nah); c+=vec3(.16,.012,.016)*smoothstep(230.,10.,z)*step(0.,z)*(1.-n.z*.5);
 if(z<0.) c*=exp(z/120.)*.72; c+=vec3(1.,.72,.42)*blitz*step(z,30.)*exp(z/260.)*.5;
 float ys=1920.-gl_FragCoord.y; c*=mix(1.,.075,smoothstep(1296.,1392.,ys)); float al=1.-smoothstep(1400.,1700.,ys); o=vec4(pow(clamp(c,0.,1.),vec3(1./2.2))*al,al);}`]]) {const h = q.createShader(a); q.shaderSource(h, s); q.compileShader(h); if (!q.getShaderParameter(h, q.COMPILE_STATUS)) throw new Error(q.getShaderInfoLog(h)); q.attachShader(P_, h);} q.linkProgram(P_); q.useProgram(P_); q.enable(q.DEPTH_TEST);
  const NL = 72, NQ = 22, I = []; for (let i = 0; i < NL; i++) for (let j = 0; j < NQ; j++) {const a = i * (NQ + 1) + j, b = a + NQ + 1; I.push(a, b, a + 1, a + 1, b, b + 1);} const vb = q.createBuffer(); q.bindBuffer(q.ARRAY_BUFFER, vb); for (const [l, n, o] of [[0, 4, 0], [1, 3, 16], [2, 3, 28]]) {q.enableVertexAttribArray(l); q.vertexAttribPointer(l, n, q.FLOAT, false, 40, o);} q.bindBuffer(q.ELEMENT_ARRAY_BUFFER, q.createBuffer()); q.bufferData(q.ELEMENT_ARRAY_BUFFER, new Uint16Array(I), q.STATIC_DRAW); q.viewport(0, 0, W, H); q.clearColor(0, 0, 0, 0);
  const tx = [0, 1, 2].map(i => hol('tx' + SCH[i].z, () => {const t = q.createTexture(); q.bindTexture(q.TEXTURE_2D, t); q.texImage2D(q.TEXTURE_2D, 0, q.RGBA, q.RGBA, q.UNSIGNED_BYTE, schein(i)); q.generateMipmap(q.TEXTURE_2D); q.texParameteri(q.TEXTURE_2D, q.TEXTURE_MIN_FILTER, q.LINEAR_MIPMAP_LINEAR); q.texParameteri(q.TEXTURE_2D, q.TEXTURE_WRAP_S, q.CLAMP_TO_EDGE); q.texParameteri(q.TEXTURE_2D, q.TEXTURE_WRAP_T, q.CLAMP_TO_EDGE); const x = q.getExtension('EXT_texture_filter_anisotropic'); if (x) q.texParameterf(q.TEXTURE_2D, x.TEXTURE_MAX_ANISOTROPY_EXT, 8); return t;}));
  return {c, q, tx, NL, NQ, n: I.length, us: q.getUniformLocation(P_, 'seite'), ub: q.getUniformLocation(P_, 'blitz')};}
const LANG = 640, HALB = 178, SCHLUCK = 165;
/** Weg des Scheinendes vor dem Treffer, τ = Sekunden bis zum Treffer */
const rest = (τ, D0 = 690) => {if (τ <= 0) return -1400 * -τ * 1.6; const T = .5455, u = 1 - τ / T; return τ < T ? D0 * (1 - (.34 * u + .66 * u ** 2.5)) : D0 + D0 / T * .34 * (τ - T) + 3400 * Math.max(0, τ - T - .03) ** 2;};
const mess = {};
function netz(k, t) {const {q, NL, NQ} = GL, τ = R3[k] - t, ende = SCHLUCK - rest(τ, k ? 690 : 652), D_ = new Float32Array((NL + 1) * (NQ + 1) * 10), Pu = new Float32Array((NL + 1) * (NQ + 1) * 3); let zmin = 1e9, zmax = -1e9;
  for (let i = 0; i <= NL; i++) {const sl = LANG * (1 - i / NL), s = ende + sl, c = ort(k, s), a = ort(k, s - 6), b = ort(k, s + 6), T = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], lT = Math.hypot(...T); T[0] /= lT; T[1] /= lT; T[2] /= lT; let B = [1 - T[0] * T[0], -T[0] * T[1], -T[0] * T[2]]; const lB = Math.hypot(...B); B = B.map(v => v / lB); let N = [T[1] * B[2] - T[2] * B[1], T[2] * B[0] - T[0] * B[2], T[0] * B[1] - T[1] * B[0]];
    const frei = ss(-90, -430, s), dreh = [-.06 + .13 * Math.sin(s * .0042 + t * 5.2 + 1.9), .10 + .20 * Math.sin(s * .0042 + t * 5.2 + 2), -.10 - .18 * Math.sin(s * .0042 + t * 5.2 + 4)][k] * ss(-120, -520, s), co = Math.cos(dreh), si = Math.sin(dreh), B_ = B.map((v, j) => v * co + N[j] * si), N_ = N.map((v, j) => v * co - B[j] * si), ka = .16 + 2.72 * ss(-610, -25, s) ** 1.7, wel = 24 * frei * Math.sin(s * .0125 - t * 15 + k) + 9 * frei * Math.sin(s * .029 + t * 21), rr_ = HALB / ka, mi = Math.sin(ka) / ka;
    for (let j = 0; j <= NQ; j++) {const f = (j / NQ * 2 - 1) * ka, x = rr_ * Math.sin(f), n = rr_ * (Math.cos(f) - mi) + wel * (1 + .25 * (j / NQ - .5)), o = (i * (NQ + 1) + j) * 3; for (let m = 0; m < 3; m++) Pu[o + m] = c[m] + B_[m] * x + N_[m] * n; const z = Pu[o + 2]; if (z < zmin) zmin = z; if (z > zmax) zmax = z;}}
  const V = (i, j) => (i * (NQ + 1) + j) * 3; for (let i = 0; i <= NL; i++) for (let j = 0; j <= NQ; j++) {const o = V(i, j), a = V(Math.max(i - 1, 0), j), b = V(Math.min(i + 1, NL), j), c = V(i, Math.max(j - 1, 0)), d = V(i, Math.min(j + 1, NQ)), u0 = Pu[a] - Pu[b], u1 = Pu[a + 1] - Pu[b + 1], u2 = Pu[a + 2] - Pu[b + 2], v0 = Pu[d] - Pu[c], v1 = Pu[d + 1] - Pu[c + 1], v2 = Pu[d + 2] - Pu[c + 2], x = Pu[o], y = Pu[o + 1], z = Math.min(Pu[o + 2], P - 60), w = (P - z) / P, X = VX + (x - VX) / w, Y = VY + (y - VY) / w, e = (i * (NQ + 1) + j) * 10; let nx = u1 * v2 - u2 * v1, ny = u2 * v0 - u0 * v2, nz = u0 * v1 - u1 * v0; 
    D_[e] = (X / 540 - 1) * w; D_[e + 1] = (1 - Y / 960) * w; D_[e + 2] = -z / 2000 * w; D_[e + 3] = w; D_[e + 4] = nx; D_[e + 5] = ny; D_[e + 6] = nz; D_[e + 7] = j / NQ; D_[e + 8] = i / NL; D_[e + 9] = z;}
  q.bufferData(q.ARRAY_BUFFER, D_, q.DYNAMIC_DRAW); q.bindTexture(q.TEXTURE_2D, GL.tx[k]); return [zmin, zmax, ende];}
function maleNetz(seite, blitz) {const {c, q, n, us, ub} = GL; q.uniform1f(us, seite); q.uniform1f(ub, blitz); q.clear(q.COLOR_BUFFER_BIT | q.DEPTH_BUFFER_BIT); q.drawElements(q.TRIANGLES, n, q.UNSIGNED_SHORT, 0); g.drawImage(c, 0, 0);}

const fleck = () => bild('ein2f', 64, 64, () => {const q = g.createRadialGradient(32, 32, 0, 32, 32, 31); q.addColorStop(0, 'rgba(255,226,200,1)'); q.addColorStop(.3, 'rgba(255,210,180,.5)'); q.addColorStop(1, 'rgba(255,190,160,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64);});
function staub(t, a) {if (a <= .01) return; g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 30; i++) {const dau = 1.5 + 1.3 * zuf(i, 2), u = (zuf(i, 1) + (t + 3) / dau) % 1, e = 1 - u ** 2.4, w = PI * (.02 + .96 * zuf(i, 4)) + .5 * (1 - e), R = 300 + 420 * zuf(i, 6), nah = zuf(i, 8), gr = mix(5, nah > .82 ? 34 : 13, nah) * (.35 + .65 * e), x = HX + 20 + R * 1.05 * Math.cos(w) * e, y = HY + R * .86 * Math.sin(w) * e; g.globalAlpha = a * (nah > .82 ? .16 : .5) * ss(0, .16, u) * (1 - ss(.86, .98, u)) * (1 - ss(1330, 1400, y)); g.drawImage(fleck(), x - gr / 2, y - gr / 2, gr, gr);} g.restore();}

// ---------- Ablauf ----------
export async function laden() {await Promise.all([600, 700, 800].map(w => document.fonts.load(`${w} 48px "Inter Tight"`, '2027'))); GL = glStart(); ZI.a(); ZI.b(); ZI.c();}
const KIPP = 3.0, MA = 3.16, MB = 3.92; // Ziffern kippen, Verwandlung von … bis
const auf = t => Math.max(K(t, [[-.45, 0], [.12, 1, 'sine.inOut'], [R3[0] - .03, 1], [R3[0] + .06, 0, 'power2.in']]), ...[1, 2].map(k => K(t, [[R3[k] - .62, 0], [R3[k] - .16, 1, 'sine.inOut'], [R3[k] - .03, 1], [R3[k] + .06, 0, 'power2.in']])));
const feder = t => R3.reduce((s, r) => {const u = t - r - .02; return s + (u > 0 ? .95 * Math.exp(-6.4 * u) * Math.sin(2 * PI * 2.9 * u) : 0);}, 0), blitzen = t => R3.reduce((s, r) => s + (t < r - .03 ? 0 : t < r ? (t - r + .03) / .03 : Math.exp(-(t - r) / .085)), 0);
const schluck = t => R3.reduce((s, r) => s + K(t, [[r - .035, 0], [r + .035, 1, 'power2.out'], [r + .30, 0, 'power2.inOut']]), 0); // Lippen zu, Backen voll
const satt = t => R3.reduce((s, r) => s + G(t, r, r + .16, 'power2.out'), 0);
function form(t) {const o = auf(t), f = feder(t) + .5 * nach(t - KIPP + .06, 2.6, 7), n = satt(t), p = G(t, MA, MB, 'power2.inOut'), l = schluck(t), w = NB - 8 + 5 * n + 52 * o + 60 * f + 14 * l, h = HOCH + 10 * o - 58 * f - 10 * l, lande = t - MB, q = ease('sine.inOut')(cl((t - MA) / (MB - MA)));
  const A = {x: HX, w, h, sv: 72 - 7 * o + 2 * n + 34 * l, sh: 68 - 5 * o + 2 * n + 30 * l, n: 2.55 - .2 * o}, y0 = BASIS - h / 2; return {x: mix(A.x, 540, p), y: mix(y0, 940, p) - 54 * 4 * q * (1 - q) - 10 * nach(lande, 2.6, 7), w: mix(A.w, 360, p), h: mix(A.h, 360, p), sv: mix(A.sv, 13, p), sh: mix(A.sh, 13, p), n: mix(A.n, 2, p), m: ss(.40, .76, p), tief: 1 - ss(.08, .74, p), p};}
const stelle = (k, x, y) => g.drawImage(k.a, x - PAD, y - PAD, k.w + 2 * PAD, k.h + 2 * PAD);
function steht(k, x, dx, rot, seite, a = 1) { // kippt über die äußere untere Ecke; seite −1 links, 1 rechts
  const px = seite < 0 ? x : x + k.w; if (a < 1 && a <= 0) return; g.save(); g.translate(px + dx, BASIS); g.rotate(rot); g.translate(-px, -BASIS); stelle(k, x, OBEN); g.restore();}
export const licht = t => {const k = ss(3.25, 3.95, t), c = mixc([.15, .03, .045], [.045, .07, .125], k), b = blitzen(t); return [mix(600, 500, k), 930, .95 + .16 * b * (1 - k), ...c, 1];};
export function male(t) {
  const f = form(t), b = blitzen(t), dl = (f.w - NB) / 2, kamera = (1 + .045 * ss(-.4, 2.9, t)) * 1, kz = mix(kamera, 1, G(t, 3.0, 3.85, 'power2.inOut')), st = R3.reduce((s, r) => s + nach(t - r, 4.2, 11), 0) * (1 - f.p);
  const sto = (v, h) => R3.reduce((s, r) => {const u = t - r + .015 - v; return s + (u > 0 ? Math.exp(-5.2 * u) * Math.abs(Math.sin(2 * PI * 2.05 * u)) * h * 1.35 : 0);}, 0);
  const wl = G(t, KIPP, KIPP + .47, 'power2.in'), wm = G(t, KIPP + .07, KIPP + .56, 'power2.in'), wr = G(t, KIPP, KIPP + .46, 'power2.in'), da = 1 - ss(KIPP + .1, KIPP + .5, t);
  g.save(); g.translate(540, 850); g.scale(kz, kz); g.translate(-540, -850 + 10 * st);
  // Boden: Schatten und Spiegelung
  const boden = (k, x, dx, a) => {if (a <= .01) return; schatten(x + k.w / 2 + dx, BASIS + 9, k.w * 1.34, 46, .85 * a); mit(a, () => g.drawImage(k.sp, x - PAD + dx, BASIS + 1));};
  const za = ZI.a(), zb = ZI.b(), zc = ZI.c(), xl = -dl * 1 - sto(0, 13), xr = dl + sto(0, 12), xs = dl + sto(.03, 15); boden(za, X2A, xl, da); boden(zb, X2B, xr, da); boden(zc, X7, xs, da);
  const n0 = null0(f), sb = 1 - ss(0, .35, f.p); if (sb > .01) {schatten(f.x, BASIS + 9, f.w * 1.3, 46, .85 * sb); mit(sb, () => g.drawImage(n0.sp, f.x - f.w / 2 - PAD, BASIS + 1));} schatten(mix(HX, 540, f.p), 1142, 330, 60, .5 * ss(.55, 1, f.p));
  // Ziffern
  if (wl < 1) steht(za, X2A, xl - 90 * wl, -sto(0, .058) - 1.62 * wl, -1); if (wr < 1) steht(zc, X7, xs + 260 * wr, sto(.03, .056) + 1.55 * wr, 1); if (wm < 1) steht(zb, X2B, xr + 560 * wm, sto(0, .046) + 1.5 * wm, 1);
  // Schlund
  const kx = f.w / n0.w, ky = f.h / n0.h, x0 = f.x - f.w / 2, y0 = f.y - f.h / 2, da_ = [0, 1, 2].filter(k => t < R3[k] + .13 && t > R3[k] - 1.12);
  const im = c => g.drawImage(c, x0 - PAD * kx, y0 - PAD * ky, (n0.w + 2 * PAD) * kx, (n0.h + 2 * PAD) * ky), la = f.w / 2 - f.sv + 1.5, lb = f.h / 2 - f.sh + 1.5;
  im(n0.b); g.save(); g.beginPath(); oval(g, f.x, f.y, la, lb, f.n); g.clip();
  if (f.p < .5) {g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; for (let i = 0; i < 46; i++) {const u = (zuf(i, 3) + t * (.9 + .5 * zuf(i, 5))) % 1, z = 20 + 1500 * u ** 1.6, z2 = z * 1.35 + 90 + 260 * u, w = zuf(i, 7) * 2 * PI + t * 1.6 + u * 1.5, e = Math.sin(u * PI) * .22 * (1 - f.p * 2); const pu = (zz, ww) => {const q = P / (P + zz); return [VX + (f.x + la * .93 * Math.cos(ww) - VX) * q, VY + (f.y + lb * .93 * Math.sin(ww) - VY) * q];}, [x1, y1] = pu(z, w), [x2, y2] = pu(z2, w + .12); g.strokeStyle = rgb(mixc([255, 92, 84], [255, 214, 170], zuf(i, 9)), e); g.lineWidth = 2.4 * P / (P + z); g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();} g.restore();}
  if (b > .01) {g.save(); g.globalCompositeOperation = 'lighter'; glut(f.x + 20, f.y - 8, 190, .95 * cl(b), [255, 176, 110]); glut(f.x + 20, f.y - 8, 80, .8 * cl(b), [255, 244, 220]); g.restore();}
  for (const k of da_) if (netz(k, t)[0] < 0) maleNetz(-1, cl(b));
  for (let i = 0; i < 3; i++) {const u = t - R3[i] - .07, a = ss(0, .14, u) * (1 - ss(i < 2 ? .28 : .24, i < 2 ? .42 : .38, u)); if (a <= .01) continue; const s = mix(.45, 1, ease('back.out(1.6)')(cl(u / .3))) * (1 - .3 * ss(.26, .42, u)), px = 176; g.save(); g.globalCompositeOperation = 'lighter'; glut(f.x + 2, f.y, 150, .42 * a, [255, 120, 70]); g.restore(); um(f.x + 2, f.y, s, () => {txt(String(i + 1), 0, px * .355, px, 800, [255, 240, 218], a, 'center');});}
  const te = ss(MA - .06, MA + .34, t); if (te > 0) {const s = Math.max(la, lb) / 166 * mix(.72, 1, G(t, MA - .06, MA + .5, 'power2.out')); um(f.x, f.y, s, () => muenze(0, 0, 180, {f: 'creme', inhalt: 'apo', glatt: true})); g.fillStyle = rgb([22, 4, 8], .96 * (1 - te)); g.fillRect(f.x - 260, f.y - 260, 520, 520); const sch = 1 - ss(.25, .8, f.p); if (sch > .01) {g.save(); g.shadowColor = `rgba(0,0,0,${.7 * sch})`; g.shadowBlur = 34; g.shadowOffsetY = 10; g.strokeStyle = '#000'; g.lineWidth = 8; g.beginPath(); oval(g, f.x, f.y, la + 7, lb + 7, f.n); g.stroke(); g.restore();}}
  g.restore();
  const ri = 1 - ss(.93, 1, f.p); if (ri > 0) mit(ri, () => im(n0.a));
  if (f.p >= .9) mit(ss(.9, .96, f.p), () => um(f.x, f.y, f.w / 360, () => muenze(0, 0, 180, {f: 'creme', inhalt: 'apo', glatt: true}), 0, f.h / 360));
  if (b > .02 && f.p < .1) {g.save(); g.globalCompositeOperation = 'lighter'; glut(f.x + 8, f.y, 300, .26 * cl(b), [255, 130, 84]); g.restore();}
  staub(t, 1 - ss(2.75, 3.1, t));
  // Schein vor der Ebene
  for (const k of da_) if (netz(k, t)[1] > 0) {schatten(mix(HX, ort(k, -200)[0], .6), 1046, 330, 150, .5 * ss(R3[k] - .05, R3[k] - .3, t) * ss(R3[k] - .95, R3[k] - .6, t)); maleNetz(1, cl(b));}
  g.restore();
}
