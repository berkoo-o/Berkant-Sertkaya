// Strahlenverfolgung der Szene im Fragment-Shader: bis zu fünf Karten (Aufdruck, Laserschrift, Hologramm, Klarlack), Wassertropfen mit echter Brechung, Bugwellen, schwarzer Lack der Haube, Taschenlampe, Blaulicht, Linse mit Unschärfe.
// Raum: Karte 0 (die fünfte, neueste) liegt in z = 0 (Oberseite), 1 Einheit = 1000 Karteneinheiten. Karte k liegt k Kartenstärken höher und um DY weiter oben; die Haube steigt dahinter so an, dass jede Karte mit der Hinterkante aufliegt. Nichts steckt ineinander.
import {HM, HMH} from './fuehrerschein_2_kontrolle_wasser.js';
export const D = .0142, DY = .487, NK = 5;
export const VS = `out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
export const FS = `precision highp float; precision highp sampler2D; precision highp int;
in vec2 vUv; out vec4 aus;
uniform sampler2D tF, tFl, tR, tRl, tHo, tA, tB, tH, tMA, tMB, tEW, tES, tFa, tC, tMC, tG;
uniform vec3 C, X, Y, Z, F0, NF, T, TA, LX, LY, tc, blauE, blauD, amb, gF; uniform vec2 J, mitte, lippe; uniform float spill, S, A, rho, hell, rT, dunst, fwd, neig, holoK, kante; uniform vec4 RB, RL; uniform int I, nK;
uniform vec4 Kp[${NK}], Kq[${NK}], Kw[${NK}], Gz[${NK}]; uniform vec2 Kx[${NK}];   // Kp Lage und wie weit sich die letzte Ziffer schon vom Aufdruck gelöst hat, Kq Drehung (cos, sin) und Spiegelung der Tropfen, Kw Fahrtrichtung, Stärke und Muster der Bugwelle, Kx woher die Karte kam, Gz Leuchtziffern
const float PI = 3.14159265, D = ${D}, SL = ${(D / DY).toFixed(6)}, KN = .5045, HM = ${HM.toFixed(4)}, HMH = ${HMH.toFixed(4)}, R2 = 1.15, RE = .059; const vec2 KG = vec2(1.6, 1.009);
uvec3 pcg(uvec3 v){ v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v; }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); uvec3 a = uvec3(ivec3(ivec2(i) + 4096, 7)); vec4 h = vec4(pcg(a).x, pcg(a + uvec3(1, 0, 0)).x, pcg(a + uvec3(0, 1, 0)).x, pcg(a + uvec3(1, 1, 0)).x) / 4294967295.; return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y); }
float fbm(vec2 p){ return n2(p) * .5 + n2(p * 2.1 + 7.) * .28 + n2(p * 4.3 + 3.) * .15 + n2(p * 9.1) * .07; }
float sdK(vec2 p){ vec2 q = abs(p) - KG * .5 + RE; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - RE; }
vec2 dL(vec2 d, int k){ vec2 c = Kq[k].xy; return vec2(c.x * d.x + c.y * d.y, c.x * d.y - c.y * d.x); }   // Welt → Karte
vec2 dW(vec2 d, int k){ vec2 c = Kq[k].xy; return vec2(c.x * d.x - c.y * d.y, c.x * d.y + c.y * d.x); }   // Karte → Welt
vec2 zuL(vec2 p, int k){ return dL(p - Kp[k].xy, k); }
// Abstand zu der Fläche, über die Karte k schon gewischt ist (Karte samt Spur, aus der sie kam): dort stehen keine Tropfen mehr
float feg(vec2 w, int k){ vec2 q = zuL(w, k); if (Kx[k].x > 0.) q.x = min(q.x, 0.); else if (Kx[k].x < 0.) q.x = max(q.x, 0.); if (Kx[k].y > 0.) q.y = min(q.y, 0.); return sdK(q); }
// Bugwelle: das Wasser, das Karte k vor sich herschiebt; steht sie still, zerfällt der Wulst in Perlen
float bug(vec2 w, int k){ float B = Kw[k].z; if (B < .01) return 0.; vec2 q = zuL(w, k); float s = sdK(q); if (s < -.003 || s > .075) return 0.; vec2 e = vec2(.002, 0.), n = normalize(vec2(sdK(q + e) - s, sdK(q + e.yx) - s) + 1e-7); float f = max(dot(n, Kw[k].xy), 0.); if (f < .02) return 0.;
  float u = dot(q, vec2(-Kw[k].y, Kw[k].x)), r = n2(vec2(u * 46. + Kw[k].w, Kw[k].w * 3.)) * .6 + n2(vec2(u * 117., Kw[k].w * 7. + s * 30.)) * .4, b = .0062 + .017 * B, z = (s - b * .8) / b; return .0195 * min(1., B * 1.7) * f * f * exp(-z * z * 1.6) * mix(smoothstep(.40, .70, r) * 1.1, .25 + 1.25 * r, smoothstep(.10, .7, B)); }
// Licht unter der Bugwelle: hell auf der Seite, die der Lampe abgewandt ist, dahinter ein Schatten (wie bei den Tropfen)
float bugL(vec2 w, int ab, vec2 l){ float m = 1.; for (int k = ab; k < nK; k++) if (Kw[k].z > .01) {float h = bug(w, k), a = bug(w + l * .007, k); m *= h > .0008 ? clamp(.82 + 150. * (a - h), .35, 2.1) : 1. - .6 * clamp(a * 160., 0., 1.);} return m; }
bool inB(vec2 p, float r){ vec2 u = abs((p - RB.xy) / RB.zw - .5); return max(u.x, u.y) < .5 - r; }
float hoehe(int k, vec2 p){ vec2 u = p / KG + .5; if (min(u.x, u.y) < 0. || max(u.x, u.y) > 1.) return 0.; float h;
  if (k == 0) h = inB(p, .004) ? textureLod(tB, (p - RB.xy) / RB.zw, 0.).r : textureLod(tA, u, 0.).r; else h = textureLod(tC, p * Kq[k].zw / KG + .5, 0.).r;
  if (k + 1 < nK) {vec2 w = dW(p, k) + Kp[k].xy; h *= smoothstep(.001, .009, feg(w, k + 1)); h = max(h, bug(w, k + 1));} return h; }
vec3 nWasser(int k, vec2 p){ float e = k > 0 ? 1.1e-3 : inB(p, .004) ? RB.z / 3072. * 1.5 : 1.6 / 4096. * 1.2; return normalize(vec3(hoehe(k, p - vec2(e, 0.)) - hoehe(k, p + vec2(e, 0.)), hoehe(k, p - vec2(0., e)) - hoehe(k, p + vec2(0., e)), 2. * e)); }
const float HG = 5.2; float hoeheH(vec2 p){ float h = textureLod(tH, p / HG + .5, 0.).r; for (int k = 1; k < nK; k++) {h *= smoothstep(.002, .014, feg(p, k)); h = max(h, bug(p, k) * 1.5);} return h; }
vec2 eq(vec3 d){ float a = d.x * sin(fwd) + d.y * cos(fwd), q = d.x * cos(fwd) - d.y * sin(fwd), c = cos(neig), s = sin(neig); vec3 e = vec3(q, a * c - d.z * s, a * s + d.z * c); return vec2(fract(atan(e.x, e.y) / (2. * PI) + .5), asin(clamp(e.z, -1., 1.)) / PI + .5); }   // die Haube ist um neig zum Betrachter geneigt
vec3 envW(vec3 d, float lod){ return textureLod(tEW, eq(d), lod > 0. ? lod + 1. : 0.).rgb; }
vec3 envS(vec3 d, float lod){ return min(textureLod(tES, eq(d), lod).rgb * 2.2, vec3(60.)); }
float fres(float c, float f0){ return f0 + (1. - f0) * pow(1. - clamp(c, 0., 1.), 5.); }
// Lichtkegel der Taschenlampe: heller Kern, weicher Hof, schwacher Außenring, Rand etwas wärmer (wie bei einer LED-Lampe)
vec3 kegel(vec3 p){ vec3 v = p - T; float z = dot(v, TA); if (z < 0.) return vec3(0.); float r = length(v - TA * z) / z / rho; float k = 1. / (1. + pow(r / 1.02, 6.)), hof = .14 * exp(-r * r / 4.2), weit = spill * (1. - smoothstep(4.6, 6.2, r)) + .016 * exp(-pow((r - 5.2) / .35, 2.)); vec3 f = mix(vec3(1., .985, .955), vec3(1., .80, .56), smoothstep(.75, 1.35, r) * .6); f = mix(f, vec3(.93, .96, 1.), smoothstep(1.6, 4., r)); return tc * f * (k * .9 + hof + weit); }
vec3 lampe(vec3 p, vec3 d){ float n = dot(d, TA); if (n > -.05) return vec3(0.); float t = dot(T - p, TA) / n; if (t < 0.) return vec3(0.); float r = length(p + d * t - T) / rT; if (r > 1.) return vec3(0.); return tc * hell * (r < .32 ? 1. : .16 + .14 * sin(r * 34.)) * clamp(length(kegel(p)) * 2., .05, 1.); }
float schatten(vec3 w, int ab, vec2 q){ float a = 2. * PI * q.x, r = .30 * sqrt(q.y); vec3 l = T + (LX * cos(a) + LY * sin(a)) * r - w; for (int j = ab; j < nK; j++) for (int m = 0; m < 3; m++) {float t = (Kp[j].z - D * (1. - .48 * float(m)) - w.z) / l.z; if (t > 2e-5 && sdK(zuL(w.xy + l.xy * t, j)) < 0.) return 0.;} return 1.; }
vec3 glimm(vec3 w, vec3 n){ vec3 E = vec3(0.); for (int k = 0; k < nK; k++) if (Gz[k].w > 0.) {vec3 l = Gz[k].xyz - w; float h = Gz[k].z - Kp[k].z, r2 = dot(l, l); E += gF * Gz[k].w * max(dot(n, l) / sqrt(r2), 0.) * h * h / r2;} return E; }
float glanz(vec3 n, vec3 v, vec3 l, float a){ vec3 h = normalize(v + l); float nh = max(dot(n, h), 0.), nl = max(dot(n, l), 0.), a2 = a * a, d = nh * nh * (a2 - 1.) + 1.; return a2 / (PI * d * d) * nl / (4. * mix(1., 1.6, a)); }
vec3 farbrad(float p){ return clamp(abs(fract(p + vec3(0., .667, .333)) * 6. - 3.) - 1., 0., 1.); }
bool inL(vec2 p){ vec2 u = abs((p - RL.xy) / RL.zw - .5); return max(u.x, u.y) < .498; }
vec2 zelle(int k){ return vec2(float((k - 1) % 2), 1. - float((k - 1) / 2)); }
vec3 druck(int k, vec2 p, vec2 a, vec2 b){ p = clamp(p, -KG * .5 + .002, KG * .5 - .002); if (k > 0) return textureGrad(tFa, (p / KG + .5 + zelle(k)) * .5, a / KG * .5, b / KG * .5).rgb; return inL(p) ? textureGrad(tFl, (p - RL.xy) / RL.zw, a / RL.zw, b / RL.zw).rgb : textureGrad(tF, p / KG + .5, a / KG, b / KG).rgb; }
float rel(vec2 p, float l){ return inL(p) ? textureLod(tRl, (p - RL.xy) / RL.zw, l).r : textureLod(tR, p / KG + .5, l).r; }
float weichM(float m){ return m < 1. ? m : 1. + (m - 1.) * .62 / (1. + (m - 1.) * .10); }
float buendel(int k, vec2 p){ if (k > 0) return weichM(textureLod(tMC, (clamp(p * Kq[k].zw / KG + .5, .004, .996) + zelle(k)) * .5, 0.).r); float a = textureLod(tMA, p / KG + .5, 0.).r; if (inB(p, .01)) {vec2 u = abs((p - RB.xy) / RB.zw - .5); a = mix(textureLod(tMB, (p - RB.xy) / RB.zw, 0.).r, a, smoothstep(.44, .485, max(u.x, u.y)));} return weichM(a); }
vec3 holo(vec2 p, vec3 v, vec3 l){ vec2 h = textureLod(tHo, p / KG + .5, .5).rg; if (h.r < .02) return vec3(0.); vec3 q = normalize(v + l); float ph = h.g * 1.3 + q.x * 5.2 + q.y * 6.4 + p.x * .9 + p.y * .6, s = smoothstep(.25, .95, .5 + .5 * sin(ph * 5.03)); return h.r * (.05 + .95 * s) * mix(vec3(.22, 1., .30), farbrad(ph * .55 + .3), .42) * holoK; }
// Farbe der Kartenoberfläche: p, a, b auf der Karte, n und v in der Welt
vec3 karteF(int k, vec2 p, vec2 a, vec2 b, vec3 n, vec3 v, vec2 q){ vec3 w = vec3(dW(p, k) + Kp[k].xy, Kp[k].z), alb = druck(k, p, a, b); if (Kp[k].w > 0.) {vec2 z = abs(p - vec2(.0886, -.0525)); float m = Kp[k].w * (1. - smoothstep(.0172, .0184, z.x)) * (1. - smoothstep(.024, .028, z.y)); if (m > 0.) alb = mix(alb, druck(k, p + vec2(.0385, .0), a, b), m);} alb = max(mix(vec3(dot(alb, vec3(.2126, .7152, .0722))), alb, 1.28), 0.); vec3 l = normalize(T - w), kg = kegel(w) * schatten(w, k + 1, q); float m = buendel(k, p) * (k + 1 < nK ? bugL(w.xy, k + 1, normalize(l.xy)) : 1.);
  vec3 R = alb * (kg * (m * max(dot(n, l), 0.) * 1.18 + .045) + amb * (.6 + .4 * n.z) + blauE * max(dot(n, blauD), 0.) * 2.2 + glimm(w, n)) + holo(p, v, l) * kg * m;
  if (k == 0 && kante > 0.) {vec2 z = (p - vec2(.0886, -.0525)) / .0512; if (max(abs(z.x), abs(z.y)) < 1.) {vec3 s = textureLod(tG, vec2((z.x * .5 + .5) / 5., z.y * .5 + .5), 0.).rgb; float au = 1. - s.r, ring = pow(smoothstep(.04, .80, s.g), 1.4) * au; R *= 1. - .35 * kante * s.b * au; R = mix(R, vec3(1.75, .53, .025), ring * .95 * kante) + vec3(.30, .095, .006) * kante * (s.b * au + .10 * s.r);}}   // ruhige Bernsteinkante um die gesuchte Ziffer, im Aufdruck selbst, damit der Tropfen sie mitbricht
  return R; }
void main(){
  vec2 pix = gl_FragCoord.xy; uvec3 r0 = pcg(uvec3(uvec2(pix), 77u)); vec2 h0 = vec2(r0.xy) / 4294967295.; vec2 q = fract(h0 + float(I) * vec2(.7548776662, .5698402910)); float q3 = fract(float(r0.z) / 4294967295. + float(I) * .6180339887), q4 = fract(h0.x * 7.13 + float(I) * .8191725134); vec2 q5 = fract(h0.yx * 3.17 + float(I) * vec2(.5698402910, .7548776662));
  vec2 s = (pix + J - mitte) / S; vec3 d0 = normalize(Z + X * s.x + Y * s.y); float nz = dot(d0, NF), tf = dot(F0 - C, NF) / (abs(nz) < 1e-4 ? 1e-4 : nz); if (tf <= 0. || tf > 9.) tf = 9.;
  float lr = sqrt(q.x) * A, la = 2. * PI * q.y; vec3 o = C + (X * cos(la) + Y * sin(la)) * lr, d = normalize(C + d0 * tf - o);
  vec3 L = vec3(0.); float tEnde = 6.; float fuss = 1. / S; bool fertig = false;
  if (d.z < 0.) for (int k = nK - 1; k >= 0 && !fertig; k--) {   // von der obersten Karte nach unten
    vec3 ol = vec3(zuL(o.xy, k), o.z - Kp[k].z), dl = vec3(dL(d.xy, k), d.z); float t1 = -ol.z / dl.z, t2 = (-D - ol.z) / dl.z; vec3 p = ol + dl * t1; vec2 pa = ol.xy + dl.xy * max(t1 - HM / -dl.z, 0.); float s1 = sdK(p.xy), s2 = sdK(pa), s3 = sdK(ol.xy + dl.xy * t2); if (min(min(s1, s2), s3) > 0.) continue;
    vec2 fl = dl.xy / max(length(dl.xy), 1e-4); vec2 ga = vec2(-fl.y, fl.x) * t1 * fuss * .7, gb = fl * t1 * fuss / max(-dl.z, .08) * .7;
    if (min(s1, s2) < 0.) {   // Wasser auf der Karte
      float ta = max((HM - ol.z) / dl.z, 0.), dt = (t1 - ta) / 30., t = ta + dt * q3; bool tr = false; for (int i = 0; i < 30; i++) {vec3 x = ol + dl * t; if (x.z < hoehe(k, x.xy)) {tr = true; break;} t += dt;}
      if (tr && t < t1) {float a = t - dt, b = t; for (int i = 0; i < 6; i++) {float m = (a + b) * .5; vec3 x = ol + dl * m; if (x.z < hoehe(k, x.xy)) b = m; else a = m;}
        vec3 x = ol + dl * b; if (x.z > 4e-5) {vec3 n = nWasser(k, x.xy); if (dot(n, dl) > -.02) n = normalize(n - dl * (dot(n, dl) + .02)); float cr = -dot(n, dl), f = fres(cr, .0204); vec3 r = reflect(dl, n), w = refract(dl, n, .7502); vec2 qb = x.xy + w.xy * (x.z / max(-w.z, .1)); vec3 v2 = -normalize(vec3(w.xy * 1.33, w.z)), rw = vec3(dW(r.xy, k), r.z), xw = o + d * b;
          vec3 sp = r.z > 0. ? envS(rw, 1.5 + clamp(log2(1. + .5 * A * abs(b - tf) / (tf * b) * S), 0., 4.5)) + lampe(xw, rw) * schatten(xw, k + 1, q5) : karteF(k, x.xy + r.xy * (x.z / max(-r.z, .05)), ga, gb, vec3(0., 0., 1.), -rw, q5) * .9;
          L = (1. - f) * mix(.34, .97, smoothstep(.02, .80, cr)) * karteF(k, qb, ga, gb, vec3(0., 0., 1.), vec3(dW(v2.xy, k), v2.z), q5) + f * sp; tEnde = b; fertig = true;}}
    }
    if (!fertig && s1 < 0.) {   // trockene Karte
      vec2 e = vec2(.00022, 0.); vec2 g = vec2(0.); if (k == 0) {float lo = inL(p.xy) ? 0. : 1.; lo = max(lo, log2(max(length(gb), 1e-6) / .00025)); g = vec2(rel(p.xy + e, lo) - rel(p.xy - e, lo), rel(p.xy + e.yx, lo) - rel(p.xy - e.yx, lo)) / (2. * e.x) * .00085; vec2 z = abs(p.xy - vec2(.0886, -.0525)); g *= 1. - Kp[0].w * step(z.x, .018) * step(z.y, .028);}
      float rand = smoothstep(-.0022, 0., s1); vec2 gs = normalize(vec2(sdK(p.xy + e) - s1, sdK(p.xy + e.yx) - s1) + 1e-7); vec3 n = normalize(vec3(dW(-g + gs * rand * 1.1, k), 1.)), v = -d, pw = o + d * t1;
      float fing = smoothstep(.42, .7, fbm(p.xy * 3.1 + 4. + float(k) * 3.7)); vec3 nk = normalize(n + vec3((n2(p.xy * 2600.) - .5) * .006 + (n2(p.xy * 46.) - .5) * .005, (n2(p.xy * 2600. + 31.) - .5) * .006 + (n2(p.xy * 46. + 9.) - .5) * .005, 0.));
      float f = fres(dot(nk, v), .042); L = (1. - f) * karteF(k, p.xy, ga, gb, normalize(mix(vec3(0., 0., 1.), n, .6)), v, q5);
      vec3 rr = reflect(d0, nk); rr.z = abs(rr.z); vec3 l = normalize(T - pw); L += f * envW(rr, 4.6 + 1. * fing) * (1. - .25 * fing); L += kegel(pw) * schatten(pw, k + 1, q5) * buendel(k, p.xy) * (glanz(n, v, l, .085) * .09 + glanz(n, v, l, .30 + .1 * fing) * .045);
      if (k + 1 < nK) L *= 1. - .30 * exp(-max(sdK(zuL(pw.xy, k + 1)), 0.) * 110.);   // Kontaktschatten unter der Karte darüber
      tEnde = t1; fertig = true;
    } else if (!fertig) {   // Kante der Karte
      float a = t1, b = t2; bool tr = false; for (int i = 1; i <= 10; i++) {float m = mix(t1, t2, float(i) / 10.); if (sdK(ol.xy + dl.xy * m) < 0.) {b = m; tr = true; break;} a = m;}
      if (tr) {for (int i = 0; i < 5; i++) {float m = (a + b) * .5; if (sdK(ol.xy + dl.xy * m) < 0.) b = m; else a = m;} vec3 x = ol + dl * b, xw = o + d * b; vec2 e = vec2(1e-3, 0.); float sd = sdK(x.xy); vec3 n = vec3(dW(normalize(vec2(sdK(x.xy + e) - sd, sdK(x.xy + e.yx) - sd) + 1e-7), k), 0.), l = normalize(T - xw);
        vec3 kf = vec3(.80, .82, .78) * (.60 + .40 * smoothstep(-D, -D * .3, x.z)); L = kf * (kegel(xw) * (max(dot(n, l), 0.) * schatten(xw, k + 1, q5) + .20) + amb * .5 + blauE * max(dot(n, blauD), 0.) * 2. + glimm(xw, n)) + fres(-dot(n, d), .04) * envW(reflect(d, n), 3.); tEnde = b; fertig = true;}}
  }
  float S0 = 4.5 + .62 * sqrt(q5.x) * cos(6.2831853 * q5.y);   // Vorderkante der Haube liegt weit außerhalb der Schärfe
  if (!fertig) {   // Haube: eben unter der ersten Karte, dahinter steigt sie ganz leicht an, hinter der Vorderkante fällt sie weg
    float ta = d.z < 0. ? (-D - o.z) / d.z : -1., nb = d.z - SL * d.y, tb = nb < 0. ? (-D + SL * (o.y - KN) - o.z) / nb : -1., t = ta > 0. && (tb < 0. || ta < tb) ? ta : tb, so = dot(o.xy, lippe), ld = dot(d.xy, lippe);
    if (t < 0. || so + ld * t > S0) {float a2 = ld * ld / (2. * R2), b2 = nb + (so - S0) * ld / R2, c2 = o.z + D - SL * (o.y - KN) + (so - S0) * (so - S0) / (2. * R2), ds = b2 * b2 - 4. * a2 * c2; t = ds > 0. && b2 < 0. ? 2. * c2 / (-b2 + sqrt(ds)) : -1.; if (so + ld * t < S0) t = -1.;}
    if (t > 0. && t < 40.) {vec3 p = o + d * t; float sl = max(dot(p.xy, lippe) - S0, 0.); vec3 n = normalize(vec3(p.xy / 60. + lippe * sl / R2 - vec2(0., SL * smoothstep(.2, .9, p.y)), 1.)); tEnde = t; float cn = max(-dot(n, d), .02), d1 = 9.; for (int k = 0; k < nK; k++) d1 = min(d1, sdK(zuL(p.xy, k)));
      vec3 l = normalize(T - p); float frei = d1 < 0. ? 0. : schatten(p, 0, q5), ab = HMH / cn; bool nass = false; vec3 nn = n;
      if (length(p.xy) < 7. && d1 > -.02) {float dt = ab / 26., tt = t - ab + dt * q3; for (int i = 0; i < 26; i++) {vec3 x = o + d * tt; float z = (t - tt) * cn; if (z < hoeheH(x.xy)) {nass = true; break;} tt += dt;} if (nass && tt < t) {float a3 = tt - dt, b3 = tt; for (int i = 0; i < 5; i++) {float m = (a3 + b3) * .5; vec3 x = o + d * m; if ((t - m) * cn < hoeheH(x.xy)) b3 = m; else a3 = m;} vec2 u = (o + d * b3).xy; float e = HG / 4096. * 1.3; nn = normalize(vec3(hoeheH(u - vec2(e, 0.)) - hoeheH(u + vec2(e, 0.)), hoeheH(u - vec2(0., e)) - hoeheH(u + vec2(0., e)), 2. * e)); p = o + d * b3; if (hoeheH(u) < 6e-5) nass = false;} else nass = false;}
      vec3 tl = kegel(p) * frei * bugL(p.xy, 1, normalize(l.xy)), gl = glimm(p, n); float fk = n2(p.xy * 900.) * n2(p.xy * 1700. + 5.); vec3 lack = vec3(.016, .021, .034) + vec3(.10, .12, .17) * smoothstep(.45, .85, fk);
      if (nass) {if (dot(nn, d) > -.02) nn = normalize(nn - d * (dot(nn, d) + .02)); float f = fres(-dot(nn, d), .0204); vec3 r = reflect(d, nn), w = refract(d, nn, .7502); vec3 tief = reflect(w, n); tief = refract(tief, -normalize(vec3(-nn.xy, nn.z)), 1.333); if (dot(tief, tief) < .1) tief = reflect(w, n);
        vec3 sp = r.z > 0. ? envS(r, 1. + clamp(log2(1. + .5 * A * abs(t - tf) / (tf * t) * S), 0., 4.5)) + lampe(p, r) * frei : vec3(.004); L = f * sp + (1. - f) * (lack * (tl * 2.6 + amb + gl) + .014 * envS(normalize(vec3(tief.xy, abs(tief.z))), 3.5) + (.5 * blauE + 1.1 * amb + .16 * tl) * pow(max(dot(normalize(nn.xy + 1e-5), -normalize(lippe + .35 * blauD.yx)), 0.), 2.) * smoothstep(.25, .95, length(nn.xy)) * .62 + .08 * tl * pow(max(dot(normalize(w.xy + 1e-5), -normalize(l.xy + 1e-5)), 0.) * length(nn.xy), 2.)); }
      else {vec3 nk = normalize(n + vec3(n2(p.xy * 31.) - .5, n2(p.xy * 31. + 17.) - .5, 0.) * .0035); float f = fres(-dot(nk, d), .045); vec3 r = reflect(d0, nk); r.z = abs(r.z); vec3 sp = envW(r, 2.5);
        vec3 rk = reflect(d, n); if (d1 < .09) for (int j = 0; j < nK; j++) {float z0 = Kp[j].z - D, tz = (z0 + D * .5 - p.z) / rk.z; if (tz > 0. && sdK(zuL(p.xy + rk.xy * tz, j)) < 0. && sdK(zuL(p.xy, j)) > 0.) {sp = vec3(.75, .78, .74) * (kegel(p) * .35 + amb + blauE * .15); break;}}
        L = f * sp + lack * (tl * max(l.z, 0.) + amb + blauE * .25 * blauD.z + gl) + tl * glanz(n, -d, l, .16) * .03; }
      if (d1 < 0.) L *= .25; L *= 1. - .6 * exp(-max(d1, 0.) * 42.); fertig = true;
    } else {L = envW(d0, 0.); tEnde = 7.;}
  }
  {float ts = min(tEnde, 5.) * q4; vec3 x = o + d * ts; L += (kegel(x) * dunst + blauE * dunst * .5) * min(tEnde, 5.);}   // Sprühregen im Lichtkegel
  float coc = A * abs(tEnde - tf) / (tf * max(tEnde, .05)) * S; aus = vec4(min(max(L, vec3(0.)), vec3(mix(30., 1.1, smoothstep(1.5, 9., coc)))), 1.); if (any(isnan(aus))) aus = vec4(0., 0., 0., 1.);
}`;
export const END = `precision highp float; precision highp sampler2D; in vec2 vUv; out vec4 aus; uniform sampler2D tS, b0, b1, b2, b3, b4; uniform float ex, bloom; uniform vec2 korn;
vec3 film(vec3 x){ x = mat3(.93, .045, .025, .05, .90, .05, .02, .075, .905) * x; return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main(){ vec2 c = vUv - .5; vec3 L = vec3(textureLod(tS, vUv + c * .0008, 0.).r, textureLod(tS, vUv, 0.).g, textureLod(tS, vUv - c * .0008, 0.).b);
  vec3 g = texture(b0, vUv).rgb * .30 + texture(b1, vUv).rgb * .26 + texture(b2, vUv).rgb * .20 + texture(b3, vUv).rgb * .14 + texture(b4, vUv).rgb * .10; L = mix(L, g, bloom) ;
  L *= ex * (1. - .42 * smoothstep(.28, 1.02, length(c * vec2(1.0, 1.12)) * 1.35)); L = film(L * .86); L = mix(vec3(dot(L, vec3(.2126, .7152, .0722))), L, 1.27); L = pow(clamp(L, 0., 1.), vec3(1. / 2.2));
  float k = h(gl_FragCoord.xy + korn) + h(gl_FragCoord.xy * 1.3 + korn.yx + 51.) - 1.; L += k * .017 * (1. - .6 * dot(L, vec3(.333))); aus = vec4(L, 1.); }`;
export const AB = `precision highp float; in vec2 vUv; out vec4 aus; uniform sampler2D t; uniform vec2 p; void main(){ vec3 s = texture(t, vUv).rgb * 4.; s += texture(t, vUv + p * vec2(-1., -1.)).rgb + texture(t, vUv + p * vec2(1., -1.)).rgb + texture(t, vUv + p * vec2(-1., 1.)).rgb + texture(t, vUv + p).rgb; aus = vec4(s / 8., 1.); }`;
export const AUF = `precision highp float; in vec2 vUv; out vec4 aus; uniform sampler2D t; uniform vec2 p; void main(){ vec3 s = vec3(0.); for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) {float w = exp(-float(i * i + j * j) * .35); s += texture(t, vUv + p * vec2(i, j)).rgb * w; } float n = 0.; for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) n += exp(-float(i * i + j * j) * .35); aus = vec4(s / n, 1.); }`;
// Leuchtziffern: R = Ziffer, G = enger Schein, B = weiter Schein; dunkler Grund dahinter, damit die Ziffer über dem Aufdruck klar bleibt
export const ZVS = `in vec2 ecke; uniform vec2 m, ex, ey; uniform float zahl; out vec2 u; void main(){ vec2 p = m + ex * ecke.x + ey * ecke.y; gl_Position = vec4(p / vec2(540., 960.) - 1., 0., 1.); u = vec2((ecke.x * .5 + .5 + zahl) / 5., ecke.y * .5 + .5); }`;
export const ZFS = `precision highp float; in vec2 u; out vec4 aus; uniform sampler2D tG; uniform vec3 kern, schein; uniform float g, dunkel, hof; void main(){ vec3 s = texture(tG, u).rgb; float a = clamp(max(s.r, dunkel * mix(max(smoothstep(.02, .36, s.g), .88 * smoothstep(.20, .66, s.b)), smoothstep(.02, .55, s.b), hof)), 0., 1.), g1 = min(g, 1.); aus = vec4(kern * vec3(1., pow(g1, .5), g1) * s.r * g + schein * (s.g * mix(1., .8, hof) + s.b * mix(.26, .45, hof)) * (1. - s.r) * g, a * min(g * 1.5, 1.)); }`;
// fliegende Tröpfchen: kleine Linsen mit dunklem Rand und Glanzpunkt, Regen: helle Fäden
export const SVS = `in vec4 iA, iC; in vec2 iD; out vec2 q; out vec4 c; out vec2 dd; out float lg; void main(){ c = iC; dd = iD; vec2 a = iA.xy, b = iA.zw, d = b - a; float l = length(d); d = l > 1e-3 ? d / l : vec2(0., 1.); float w = iC.w, e = iD.x > .5 ? w : 0.; lg = l / max(w, .01); q = vec2(position.x, position.y * (l + 2. * e) / w - e / w); vec2 p = a + d * (position.y * (l + 2. * e) - e) + vec2(-d.y, d.x) * position.x * w; gl_Position = vec4(p / vec2(540., 960.) - 1., 0., 1.); }`;
export const SFS = `precision highp float; in vec2 q; in vec4 c; in vec2 dd; in float lg; out vec4 aus; void main(){ if (dd.x < .5) {aus = vec4(c.rgb * exp(-q.x * q.x * 3.2) * sin(3.1416 * clamp(q.y / lg, 0., 1.)), 0.); return;}
  vec2 p = vec2(q.x, q.y - clamp(q.y, 0., lg)); float r = length(p), m = 1. - smoothstep(.86, 1., r), rim = smoothstep(.45, .95, r); vec2 s = vec2(q.x + .38, (q.y - lg * .5) / (1. + lg * .35) - .30); float gl = exp(-dot(s, s) * 16.); aus = vec4(c.rgb * (gl * 1.5 + .16 * rim * smoothstep(-.2, .8, -s.y)) * m, m * (.10 + .55 * rim) * dd.y); }`;
