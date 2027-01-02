// Shader der Bühne (aus dem gewählten Stil 3, stiltests/fuehrerschein_3_motion_flaechen.js, erweitert um Kippen, Marker, Mulde, Motive, Formen, Ring und scharfe Zone).
// Einheiten: P = Bildpunkte (1080 x 1920), q = Punkte in der Fläche vor dem Kippen, u = Karteneinheiten (1600 x 1009). Alles wird linear gerechnet, Ausgabe vormultipliziert.
export const TEX = ['farbe', 'relief', 'holo', 'streifen', 'leer', 'wulst', 'rausch', 'bild', 'motiv', 'maske', 'unscharf'];
const GRUND = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D ${TEX.join(', ')};
uniform vec2 uMitte, uHalb, uVersatz, uGlanz, uBereich, uMarkH, uWelle, uTexel; uniform vec3 uKam, uFarbe, uFarbe2, uWarm; uniform vec4 uEcke, uStreif, uTon, uWarmOrt, uLoch, uClip, uClip2; uniform vec4 uMarken[3], uMarkF[3], uLupen[2];
uniform float uDreh, uKipp, uD, uBreiter, uS, uE, uRand, uZeit, uSigma, uStark, uMatt, uLicht, uTiefe, uMark, uBlitz, uSpot, uScan, uAlter, uDeck, uLod, uFarb, uHell, uLack, uKorn, uStrich, uRadius, uStich, uDunkel, uUnsch, uKante, uGrell;
float rr(vec2 p, vec2 b, vec4 e){ float r = p.x > 0. ? (p.y > 0. ? e.z : e.y) : (p.y > 0. ? e.w : e.x); vec2 q = abs(p) - b + r; return min(max(q.x, q.y), 0.) + length(max(q, 0.)) - r; }
float sn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return texture(rausch, (i + f + .5) / 256.).r; }
vec3 rad(float p){ return clamp(abs(fract(p + vec3(0., .667, .333)) * 6. - 3.) - 1., 0., 1.); }
`;
const KOPF = GRUND + `float flaechig(float sd){ return clamp(.5 - sd / max(length(vec2(dFdx(sd), dFdy(sd))), 1e-3), 0., 1.); }
vec2 ort(){ return vec2(gl_FragCoord.x, 1920. - gl_FragCoord.y) - uVersatz; }
float ausschnitt(vec2 P){ if (uClip.z <= 0.) return 1.; vec2 d = P - uClip.xy; float c = cos(uClip2.x), s = sin(uClip2.x); d = vec2(c * d.x + s * d.y, c * d.y - s * d.x); return clamp(.5 - rr(d, uClip.zw, vec4(uClip2.y)), 0., 1.); }
`;
export const VS = GRUND + `out vec2 q; void main(){ vec2 e = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; q = e * (uHalb + uRand); float w = 1. + q.x * sin(uKipp) / uD; vec2 p = vec2(q.x * cos(uKipp), q.y) / w; p.x += e.x * uBreiter;
 float c = cos(uDreh), s = sin(uDreh); vec2 P = uMitte + vec2(c * p.x - s * p.y, s * p.x + c * p.y) + uVersatz; gl_Position = vec4((P.x / 540. - 1.) * w, (1. - P.y / 960.) * w, 0., w); }`;

// Licht, das über alle Flächen gleich wandert
const LICHT = `
 float weg = dot(P - vec2(540., 960.), vec2(.80, .60)), l1 = weg - uGlanz.x, l2 = weg - uGlanz.y, band = exp(-l1 * l1 / 46000.) + exp(-l2 * l2 / 56000.), kante = exp(-pow((l1 - 180.) / 42., 2.)) + .8 * exp(-pow((l2 - 225.) / 56., 2.));`;
const PAPIER = `
 float lum = dot(c, vec3(.25, .62, .13)); c = max(mix(vec3(lum), c, 1.14), 0.) * vec3(1.035, 1.025, 1.005); c *= 1.15 - .11 * smoothstep(-700., 700., dot(P - vec2(480., 960.), vec2(.62, .78)));
 c = mix(c, lum * vec3(1.03, .97, .84), .34 * uAlter) * (1. - .10 * uAlter);
 float ph = hl.g * 1.25 + weg * .0019 - uLicht * 2.2 + u.x * .0006, schalt = smoothstep(.2, .9, .5 + .5 * sin(ph * 6.2832)), hs = hl.r * (1. - .55 * uAlter) * uFarb; vec3 hc = mix(vec3(.34, 1., .30), rad(ph * .55 + .32), .42); float an = clamp(band + .3 * kante, 0., 1.4);
 c = mix(c, c * vec3(.55, .90, .56), hs * (.10 + .42 * an)); c += hs * hc * (.035 + .36 * an * (.35 + .65 * schalt));`;
// geschnittene Kante, Entfärben, Zurücknehmen ins Blau
const SCHNITT = `
 vec2 nr = vec2(rr(q + vec2(1., 0.), uHalb, uEcke) - rr(q - vec2(1., 0.), uHalb, uEcke), rr(q + vec2(0., 1.), uHalb, uEcke) - rr(q - vec2(0., 1.), uHalb, uEcke)) * .5; c = mix(c, c * .42 + vec3(.64, .67, .68) * (.64 - .44 * dot(nr, vec2(.55, .83))), smoothstep(-uTiefe, -uTiefe * .25, sd) * .85);`;
const ENDE = `
 c = mix(vec3(dot(c, vec3(.25, .62, .13))) * vec3(.97, 1., 1.03), c, uFarb) * uHell; c = mix(c, c * vec3(.40, .52, .78) + vec3(.002, .010, .040), uMatt); o = vec4(c, 1.) * a * uDeck * ausschnitt(P); }`;
const MARKER = `
void marker(inout vec3 c, vec2 mq, vec2 mh, vec2 u, float zug, float staerke, float je, float nah){ float fl = .55 * (sn(vec2(u.y * .32, 7.)) - .5) + .35 * (sn(vec2(u.y * 1.1, 3.)) - .5), ms = rr(mq + vec2(mq.x > 0. ? fl : -fl, .25 * (sn(vec2(u.x * .2, 9.)) - .5)), mh, vec4(3.6)), b = .5 / je + .12, mk = (1. - smoothstep(-b, b, ms)) * staerke;
  if (zug < 1.) { float front = mix(-mh.x - 2., mh.x + 2., zug) + 5. * (sn(vec2(u.y * .16, 21.)) - .5) + 1.6 * (sn(vec2(u.y * .9, 33.)) - .5); mk *= 1. - smoothstep(-b - .6, b + .6, mq.x - front); }
  float dick = 1. + .07 * (sn(vec2(u.x * .05, u.y * 1.3)) - .5) + .09 * smoothstep(-2.2, -.3, ms) * nah; float ml = dot(c, vec3(.25, .62, .13)); vec3 gelb = mix(c * vec3(1.06, 1.10, .10), ml * vec3(1.50, 1.13, .085), .62) * dick; c = mix(c, gelb * (1. + .32 * uBlitz) + vec3(.10, .075, .0) * uBlitz, mk); }
`;
export const FS = {
// Grund: fünf große, geschwungene Bögen übereinander, jeder mit heller Oberkante, feinen Linien wie im Sicherheitsdruck und weichem Schatten auf dem Bogen dahinter
grund: KOPF + `out vec4 o;
void bogen(inout vec3 c, vec2 p0, float tiefe, float a, float b, float amp, float len, float ph, vec3 hell, vec3 dunkel, float lauf, float linien){
 vec2 p = (p0 - vec2(540., 960.)) / (1. + (uKam.z - 1.) * tiefe) + vec2(540., 960.) - uKam.xy * tiefe; float w = (p.x - 540.) / len + ph, y = a + b * (p.x - 540.) + amp * sin(w), st = b + amp / len * cos(w), d = (p.y - y) / sqrt(1. + st * st);
 if (d < 0.) {c *= 1. - .50 * exp(d / 34.) - .26 * exp(d / 120.); } float da = clamp(d + .5, 0., 1.); if (da <= 0.) return; vec3 f = mix(hell, dunkel, 1. - exp(-max(d, 0.) / lauf));
 float li = abs(fract(d / 15.) - .5) * 15., fa = exp(-pow(max(d, 0.) / (lauf * .62), 2.)); f *= 1. + linien * fa * (1. - smoothstep(.35, 1.5, li)); f += hell * .55 * exp(-max(d, 0.) / 2.2) + hell * .12 * exp(-max(d, 0.) / 14.); c = mix(c, f, da); }
void main(){ vec2 P = ort(), p = P; vec3 c = mix(vec3(.0050, .030, .175), vec3(.0085, .062, .345), smoothstep(-100., 900., p.y + .25 * p.x)); vec2 z = uWelle;
 bogen(c, p, .25, 700., -.62, 74., 300., .4 + z.x, vec3(.012, .125, .62), vec3(.0070, .052, .32), 330., .16);
 bogen(c, p, .45, 905., -.50, 88., 330., 2.1 - z.y, vec3(.022, .370, .92), vec3(.0095, .140, .62), 300., .15);
 bogen(c, p, .70, 1165., -.30, 62., 290., 4.0 + z.y, vec3(.015, .210, .76), vec3(.0070, .066, .38), 210., .16);
 bogen(c, p, .25, 1306., -.075, 20., 330., 1.1 - z.x, vec3(.0090, .085, .44), vec3(.0046, .033, .200), 130., .0);
 bogen(c, p, .9, 1752., -.13, 34., 300., 3.3 + z.x, vec3(.0085, .070, .38), vec3(.0040, .026, .160), 170., .14);
 c = mix(c, c * vec3(.34, .40, .52), uDunkel); if (uWarmOrt.w > 0.) { float d = length((P - uWarmOrt.xy) / uWarmOrt.z); c += uWarm * uWarmOrt.w * exp(-d * d * 1.6) * (.55 + 2.2 * c.b); }
 float korn = texture(rausch, p / 256.).r + texture(rausch, p.yx / 131.).g - 1.; c *= 1. + .020 * korn; o = vec4(c, 1.); }`,
// weicher Schatten oder Lichtschein einer abgerundeten Fläche (uTon.a = 0: nur Licht)
schatten: KOPF + `in vec2 q; out vec4 o; void main(){ float r = min(max(uEcke.x, uSigma * 1.3), min(uHalb.x, uHalb.y)), x = rr(q, uHalb, vec4(r)) / (uSigma * 1.41421), a = abs(x), e = 1. - 1. / pow(1. + a * (.278393 + a * (.230389 + a * (.000972 + a * .078108))), 4.); o = uTon * (uStark * (.5 - .5 * sign(x) * e) * ausschnitt(ort())); }`,
// weicher Schatten nach der Form eines Motivs: weit gestreute Proben, über die Teilbilder gemittelt
schattenbild: KOPF + `in vec2 q; out vec4 o; void main(){ float s = 0., lod = log2(max(uSigma * .62 * max(uTexel.x, uTexel.y), 1.)); for (int k = 0; k < 14; k++) { float f = (float(k) + uStich) / 14., r = sqrt(-2. * log(1. - f * .985)) * uSigma, w = (float(k) + uStich * 3.7) * 2.399963; vec2 uv = .5 + (q + r * vec2(cos(w), sin(w))) / (2. * uHalb); vec2 in01 = step(vec2(0.), uv) * step(uv, vec2(1.)); s += in01.x * in01.y * textureLod(motiv, uv, lod).a; } o = uTon * (uStark * s / 14. * ausschnitt(ort())); }`,
kern: KOPF + `in vec2 q; out vec4 o; void main(){ float a = flaechig(rr(q, uHalb, uEcke)); vec3 c = mix(vec3(.74, .77, .76), vec3(.33, .38, .44), smoothstep(-uHalb.y, uHalb.y, q.y) * .6 + .4 * smoothstep(-uHalb.x, uHalb.x, q.x)) * uFarbe; c = mix(c * uHell, c * uHell * vec3(.40, .52, .78), uMatt); o = vec4(c, 1.) * a * uDeck * ausschnitt(ort()); }`,
// ganze Karte
karte: KOPF + MARKER + `in vec2 q; out vec4 o;
void main(){ float sd = rr(q, uHalb, uEcke), a = flaechig(sd); vec2 P = ort(), u = vec2(800., 504.5) + q / uS, kx = vec2(1600., 1009.), uv = u / kx, dx = dFdx(uv) * uLod, dy = dFdy(uv) * uLod; if (a <= 0.) discard; vec3 c = textureGrad(farbe, uv, dx, dy).rgb; vec2 hl = textureGrad(holo, uv, dx, dy).rg;` + LICHT + PAPIER + `
 for (int i = 0; i < 3; i++) if (uMarkF[i].y > 0.) { float e = uMarkF[i].z; marker(c, (u - uMarken[i].xy) / e, uMarken[i].zw, u / e, uMarkF[i].x, uMarkF[i].y, uS * e, 0.); }
 vec2 e = vec2(1.2, 1.4); float h = texture(relief, (u + e) / kx).r - texture(relief, (u - e) / kx).r, dunkel = 1. - smoothstep(.02, .18, dot(c, vec3(.33))); c += max(h, 0.) * dunkel * vec3(.16, .15, .13);
 // Mulde: hier fehlt ein herausgelöstes Stück, man sieht den hellen Kern der Karte mit Schatten am oberen und linken Rand
 if (uLoch.z > 0.) { vec2 lq = u - uLoch.xy; float ls = rr(lq, uLoch.zw, vec4(3.6)), li = clamp(.5 - ls * uS, 0., 1.), tief = rr(lq - vec2(2.4, 3.6), uLoch.zw, vec4(3.6)); vec3 k = vec3(.30, .33, .35) * (1. + .12 * (sn(u * 1.7) - .5)); k *= 1. - .80 * smoothstep(-7., 1.5, tief); c = mix(c, k, li); c += vec3(.5) * smoothstep(1.6 / uS + .5, .0, abs(ls - .4)) * smoothstep(0., uLoch.w, lq.y) * .6; }
 c *= 1. - .20 * uSpot * smoothstep(60., 560., length((u - uMarken[0].xy) * vec2(.85, 1.)));
 float matt = mix(.25, 1., smoothstep(.02, .20, dot(c, vec3(.33)))); c = c * (1. - .05 * band) + vec3(.92, .96, 1.) * (.060 * band + .050 * kante) * matt * uLack;` + SCHNITT + ENDE,
// Kachel: herausgehobenes Stück mit Marker und fühlbarer Laserschrift, in Zeicheneinheiten (alle Kacheln sehen bei gleicher Größe gleich aus)
kachel: KOPF + MARKER + `in vec2 q; out vec4 o;
float kasten(vec2 r, vec2 m, vec2 b, float w){ vec2 d = abs(r - m) - b; return smoothstep(w, 0., d.x) * smoothstep(w, 0., d.y); }
void main(){ float sd = rr(q, uHalb, uEcke), a = flaechig(sd); vec2 P = ort(), u = uBereich + q / uS, uv = u * uE / vec2(1600., 1009.), sv = (u - uStreif.xy) / uStreif.zw, sx = dFdx(sv) * uLod * 1.1, sy = dFdy(sv) * uLod * 1.1; if (a <= 0.) discard; float nah = smoothstep(2., 6., uS);
 vec3 mitZ = textureGrad(streifen, sv, sx, sy).rgb, c = textureGrad(leer, sv, sx, sy).rgb; float deck = clamp(1.06 * (1. - dot(mitZ, vec3(.33)) / dot(c, vec3(.33))), 0., 1.); c = mix(c, textureLod(leer, sv, 5.2).rgb, .42 * nah); vec4 w = texture(wulst, sv); c *= 1. + nah * .07 * (texture(rausch, u * .0062).r + texture(rausch, u * .017).g + texture(rausch, u * .055).b - 1.5); vec2 hl = texture(holo, uv).rg;` + LICHT + PAPIER + `
 if (uMark > 0.) marker(c, u - uBereich, uMarkH, u, 1., uMark, uS, nah);
 vec2 e = vec2(1.1, 1.4) / uStreif.zw; float naheKante = smoothstep(.02, .6, w.a), sch = smoothstep(.05, .8, texture(wulst, sv - e).a); c *= 1. - (.34 * sch + .22 * naheKante) * (1. - deck);
 vec2 n = (w.rg * 2. - 1.) * 2.2, st = vec2(sn(u * .38 + 3.), sn(u * .38 + 51.)) - .5, fein = vec2(sn(u * 4.3 + 9.), sn(u * 4.3 + 77.)) - .5; n += (st * .34 + fein * .13) * nah; vec3 nn = normalize(vec3(n, 1.25)); vec2 r = 2. * nn.z * nn.xy + vec2(.0010, .0008) * (P - vec2(540., 960.)) + vec2(uLicht, .5 * uLicht);
 float korn = sn(u * 4.1 + 31.) + sn(u * 9.7 + 11.) - 1., dif = max(dot(nn, normalize(vec3(-.40, -.70, .60))), 0.); vec3 t = vec3(.0100, .0088, .0082) * (1. + .38 * korn * nah) + vec3(.066, .060, .055) * dif * dif * dif * mix(.7, 1., nah);
 float fleck = smoothstep(.50, .74, sn(vec2(u.x * .21 + u.y * .05, u.y * .21) + 17.)), glut = kasten(r, vec2(-.10, -.52), vec2(.62, .045), .17); t += vec3(1., .91, .79) * glut * mix(.05, .025 + .42 * fleck * (.6 + .8 * sn(u * 2.1 + 40.)), nah); c = mix(c, t, deck);
 c = c * (1. - .05 * band) + vec3(.92, .96, 1.) * (.060 * band + .050 * kante) * mix(.25, 1., 1. - deck) * uLack;
 if (uScan > -900.) { float d = dot(q / uHalb.y, vec2(.80, .42)) - uScan; c += vec3(1., .94, .80) * .30 * exp(-d * d / .07) * mix(1., .30, deck); }` + SCHNITT + ENDE,
// einfache Form: abgerundetes Rechteck oder Ellipse (Ecke = halbe Seite), gefüllt oder als Umriss (uStrich), mit Verlauf, Lack, Korn und heller Oberkante
form: KOPF + `in vec2 q; out vec4 o; void main(){ vec2 P = ort(); float sd = rr(q, uHalb, uEcke); if (uStrich > 0.) sd = abs(sd + uStrich * .5) - uStrich * .5; float a = flaechig(sd); if (a <= 0.) discard; vec3 c = mix(uFarbe, uFarbe2, smoothstep(-uHalb.y, uHalb.y, q.y));` + LICHT + `
 c *= 1. + uKorn * (sn(vec2(q.x * .035, q.y * 1.1)) + sn(q * .9) + .6 * sn(q * vec2(.011, .4) + 40.) - 1.3); c = c * (1. - .05 * band * uLack) + vec3(.90, .95, 1.) * (.060 * band + .050 * kante) * uLack;
 vec2 nr = vec2(rr(q + vec2(1., 0.), uHalb, uEcke) - rr(q - vec2(1., 0.), uHalb, uEcke), rr(q + vec2(0., 1.), uHalb, uEcke) - rr(q - vec2(0., 1.), uHalb, uEcke)) * .5; c += vec3(.80, .88, 1.) * uKante * smoothstep(-2.6, -.4, sd) * max(.15 - dot(nr, vec2(.45, .89)), 0.); c *= uHell; c = mix(c, c * vec3(.40, .52, .78) + vec3(.001, .005, .020), uMatt); o = vec4(c, 1.) * a * uDeck * ausschnitt(P); }`,
// Lichtring (nur Licht)
ring: KOPF + `in vec2 q; out vec4 o; void main(){ float d = length(q) - uRadius, i = exp(-pow(d / (d > 0. ? uSigma : uSigma * uStrich), 2.)); o = vec4(uFarbe * (i * uStark * ausschnitt(ort())), 0.); }`,
// gezeichnetes Motiv mit Durchsichtigkeit
motiv: KOPF + `in vec2 q; out vec4 o; void main(){ vec2 P = ort(), uv = .5 + q / (2. * uHalb), in01 = step(vec2(0.), uv) * step(uv, vec2(1.)); vec4 t = textureGrad(motiv, uv, dFdx(uv) * uLod, dFdy(uv) * uLod) * in01.x * in01.y; if (t.a <= 0. && dot(t.rgb, vec3(1.)) <= 0.) discard; vec3 c = t.rgb / max(t.a, 1e-4);` + LICHT + `
 c = c * (1. - .05 * band * uLack) + vec3(.90, .95, 1.) * (.060 * band + .050 * kante) * uLack; c = mix(vec3(dot(c, vec3(.25, .62, .13))), c, uFarb) * uHell; c = mix(c, c * vec3(.40, .52, .78) + vec3(.002, .010, .040), uMatt); o = vec4(c * t.a + t.rgb * uGrell, t.a) * uDeck * ausschnitt(P); }`,
// Motiv einmal umrechnen: gerade Alpha-Werte in vormultiplizierte, damit an den Rändern kein Saum entsteht
umrechnen: KOPF + `out vec4 o; void main(){ ivec2 g = textureSize(motiv, 0), p = ivec2(gl_FragCoord.xy); vec4 t = texelFetch(motiv, p, 0); o = vec4(t.rgb * t.a, t.a); }`,
// Unschärfe wie durch eine Linse: Scheibe aus 96 Proben in passender Auflösung
weich: KOPF + `out vec4 o; void main(){ vec2 uv = gl_FragCoord.xy / vec2(1080., 1920.); float lod = max(log2(uUnsch * .24), 0.); vec4 s = vec4(0.); for (int k = 0; k < 96; k++) { float r = sqrt((float(k) + .5) / 96.) * uUnsch, w = float(k) * 2.399963; s += textureLod(bild, uv + r * vec2(cos(w), sin(w)) / vec2(1080., 1920.), lod); } o = s / 96.; }`,
// scharfe Zone: überall unscharf, in der Maske scharf (durch ein Glas leicht vergrößert)
zone: KOPF + `out vec4 o; void main(){ vec2 P = vec2(gl_FragCoord.x, 1920. - gl_FragCoord.y), p = P; for (int i = 0; i < 2; i++) if (uLupen[i].w > 0. && length(P - uLupen[i].xy) < uLupen[i].z) p = uLupen[i].xy + (P - uLupen[i].xy) / uLupen[i].w; float m = texelFetch(maske, ivec2(gl_FragCoord.xy), 0).a; vec3 s = textureLod(bild, vec2(p.x / 1080., 1. - p.y / 1920.), 0.).rgb, w = texelFetch(unscharf, ivec2(gl_FragCoord.xy), 0).rgb; o = vec4(mix(w, s, m), 1.); }`,
ende: KOPF + `out vec4 o; void main(){ vec3 c = texelFetch(bild, ivec2(gl_FragCoord.xy), 0).rgb; c = mix(c, 1. - .28 * exp(-(c - .72) / .28), step(.72, c)); c = clamp(c, 0., 1.); c = mix(12.92 * c, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); vec2 p = gl_FragCoord.xy; c += (texture(rausch, (p + .5) / 256. + fract(uZeit * vec2(7.13, 3.71))).rgb - .5) * .012; o = vec4(c, 1.); }`,
summe: KOPF + `out vec4 o; void main(){ o = texelFetch(bild, ivec2(gl_FragCoord.xy), 0) * uStark; }`};
