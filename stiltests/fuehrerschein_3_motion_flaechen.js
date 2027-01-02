// Shader für Stil 3 „2D-Motion“: lauter Flächen in der Bildebene, aber mit echtem Licht gerechnet (weiche Schatten, Klarlack, Hologramm, fühlbare Laserschrift, Textmarker).
// Einheiten: P = Bildpixel (1080 x 1920), q = Pixel in der Fläche, u = Karteneinheiten (1600 x 1009). Ausgabe linear, vormultipliziert.
export const TEX = ['farbe', 'relief', 'holo', 'streifen', 'leer', 'wulst', 'rausch'];
const KOPF = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D ${TEX.join(', ')}; uniform vec2 uMitte, uHalb, uBereich, uVersatz, uGlanz, uMarke; uniform vec3 uKam; uniform vec4 uEcke, uStreif, uTon, uWarm;
uniform float uDreh, uS, uRand, uZeit, uSigma, uStark, uMatt, uArt, uLicht, uTiefe, uMark, uBlitz, uSpot, uScan, uAlter, uDeck, uDimm;
float rr(vec2 p, vec2 b, vec4 e){ float r = p.x > 0. ? (p.y > 0. ? e.z : e.y) : (p.y > 0. ? e.w : e.x); vec2 q = abs(p) - b + r; return min(max(q.x, q.y), 0.) + length(max(q, 0.)) - r; }
float sn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return texture(rausch, (i + f + .5) / 256.).r; }
vec3 rad(float p){ return clamp(abs(fract(p + vec3(0., .667, .333)) * 6. - 3.) - 1., 0., 1.); }
`;
export const VS = KOPF + `out vec2 q; out vec2 P; void main(){ vec2 e = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; q = e * (uHalb + uRand); float c = cos(uDreh), s = sin(uDreh); P = uMitte + vec2(c * q.x - s * q.y, s * q.x + c * q.y); vec2 d = P + uVersatz; gl_Position = vec4(d.x / 540. - 1., 1. - d.y / 960., 0., 1.); }`;
export const FS = {
// Grund: fünf große, geschwungene Bögen übereinander, jeder mit heller Oberkante, feinen Linien wie im Sicherheitsdruck und weichem Schatten auf dem Bogen dahinter. Hinter der Schrift liegen nur ruhige, dunkle Flächen.
grund: KOPF + `in vec2 P; out vec4 o;
void bogen(inout vec3 c, vec2 p0, float tiefe, float a, float b, float amp, float len, float ph, vec3 hell, vec3 dunkel, float lauf, float linien){
 vec2 p = (p0 - vec2(540., 960.)) / (1. + (uKam.z - 1.) * tiefe) + vec2(540., 960.) - uKam.xy * tiefe; float w = (p.x - 540.) / len + ph, y = a + b * (p.x - 540.) + amp * sin(w), st = b + amp / len * cos(w), d = (p.y - y) / sqrt(1. + st * st);
 if (d < 0.) {c *= 1. - .50 * exp(d / 34.) - .26 * exp(d / 120.); } float da = clamp(d + .5, 0., 1.); if (da <= 0.) return; vec3 f = mix(hell, dunkel, 1. - exp(-max(d, 0.) / lauf));
 float li = abs(fract(d / 15.) - .5) * 15., fa = exp(-pow(max(d, 0.) / (lauf * .62), 2.)); f *= 1. + linien * fa * (1. - smoothstep(.35, 1.5, li)); f += hell * .55 * exp(-max(d, 0.) / 2.2) + hell * .12 * exp(-max(d, 0.) / 14.); c = mix(c, f, da); }
void main(){ vec2 p = P; vec3 c = mix(vec3(.0050, .030, .175), vec3(.0085, .062, .345), smoothstep(-100., 900., p.y + .25 * p.x));
 float z = uZeit * .05;
 bogen(c, p, .25, 700., -.62, 74., 300., .4 + z, vec3(.012, .125, .62), vec3(.0070, .052, .32), 330., .16);
 bogen(c, p, .45, 905., -.50, 88., 330., 2.1 - z, vec3(.022, .370, .92), vec3(.0095, .140, .62), 300., .15);
 bogen(c, p, .70, 1165., -.30, 62., 290., 4.0 + z, vec3(.015, .210, .76), vec3(.0070, .066, .38), 210., .16);
 bogen(c, p, .25, 1306., -.075, 20., 330., 1.1 - z, vec3(.0090, .085, .44), vec3(.0046, .033, .200), 130., .0);
 bogen(c, p, .9, 1752., -.13, 34., 300., 3.3 + z, vec3(.0085, .070, .38), vec3(.0040, .026, .160), 170., .14);
 c += uWarm.rgb * uWarm.a; float korn = texture(rausch, p / 256.).r + texture(rausch, p.yx / 131.).g - 1.; c *= 1. + .020 * korn; o = vec4(c, 1.); }`,
// weicher Schatten oder Lichtschein (uTon.a = 0: nur Licht)
schatten: KOPF + `in vec2 q; out vec4 o; void main(){ float r = min(max(uEcke.x, uSigma * 1.3), min(uHalb.x, uHalb.y)), x = rr(q, uHalb, vec4(r)) / (uSigma * 1.41421), a = abs(x), e = 1. - 1. / pow(1. + a * (.278393 + a * (.230389 + a * (.000972 + a * .078108))), 4.); o = uTon * (uStark * (.5 - .5 * sign(x) * e)); }`,
linie: KOPF + `in vec2 q; out vec4 o; void main(){ o = vec4(uTon.rgb, 1.) * (clamp(.5 - rr(q, uHalb, uEcke), 0., 1.) * uStark); }`,
kern: KOPF + `in vec2 q; out vec4 o; void main(){ float a = clamp(.5 - rr(q, uHalb, uEcke), 0., 1.); vec3 c = mix(vec3(.74, .77, .76), vec3(.33, .38, .44), smoothstep(-uHalb.y, uHalb.y, q.y) * .6 + .4 * smoothstep(-uHalb.x, uHalb.x, q.x)); c *= 1. - .55 * uMatt; o = vec4(c, 1.) * a * uDeck; }`,
flaeche: KOPF + `in vec2 q; in vec2 P; out vec4 o;
float kasten(vec2 r, vec2 m, vec2 b, float w){ vec2 d = abs(r - m) - b; return smoothstep(w, 0., d.x) * smoothstep(w, 0., d.y); }
void main(){ float sd = rr(q, uHalb, uEcke), a = clamp(.5 - sd, 0., 1.); if (a <= 0.) discard; vec2 u = uBereich + q / uS, kx = vec2(1600., 1009.), uv = u / kx, dx = dFdx(uv) * .55, dy = dFdy(uv) * .55; vec3 c; vec2 hl = texture(holo, uv).rg; float deck = 0., nah = smoothstep(2., 6., uS); vec2 sv = (u - uStreif.xy) / uStreif.zw; vec4 w = vec4(.5, .5, 0., 0.);
 if (uArt > .5) { vec2 sx = dFdx(sv) * .6, sy = dFdy(sv) * .6; vec3 mitZ = textureGrad(streifen, sv, sx, sy).rgb; c = textureGrad(leer, sv, sx, sy).rgb; deck = clamp(1.06 * (1. - dot(mitZ, vec3(.33)) / dot(c, vec3(.33))), 0., 1.); c = mix(c, textureLod(leer, sv, 5.2).rgb, .42 * nah); w = texture(wulst, sv); c *= 1. + nah * .07 * (texture(rausch, u * .0062).r + texture(rausch, u * .017).g + texture(rausch, u * .055).b - 1.5); }
 else { c = textureGrad(farbe, uv, dx, dy).rgb;
  // die ersten zehn Stellen der Nummer treten nacheinander zurück: 65 % der Tinte weg, Untergrund und Unterschrift bleiben
  if (uDimm > 0. && sv.x > 0. && sv.x < 1. && sv.y > 0. && sv.y < 1.) { float n = floor((u.x - 503.) / 36.72), d = n < 0. || n > 9.5 ? 0. : smoothstep(n * .07, n * .07 + .32, uDimm); vec2 sx = dFdx(u) * .6 / uStreif.zw, sy = dFdy(u) * .6 / uStreif.zw; c += max(textureGrad(leer, sv, sx, sy).rgb - textureGrad(streifen, sv, sx, sy).rgb, 0.) * .65 * d; } }
 // Licht: weich von links oben, dazu wandernder Glanz im Klarlack
 float weg = dot(P - vec2(540., 960.), vec2(.80, .60)), l1 = weg - uGlanz.x, l2 = weg - uGlanz.y, band = exp(-l1 * l1 / 46000.) + exp(-l2 * l2 / 56000.), kante = exp(-pow((l1 - 180.) / 42., 2.)) + .8 * exp(-pow((l2 - 225.) / 56., 2.));
 float lum = dot(c, vec3(.25, .62, .13)); c = max(mix(vec3(lum), c, 1.14), 0.) * vec3(1.035, 1.025, 1.005); c *= 1.15 - .11 * smoothstep(-700., 700., dot(P - vec2(480., 960.), vec2(.62, .78)));
 c = mix(c, lum * vec3(1.03, .97, .84), .34 * uAlter) * (1. - .10 * uAlter);
 // Hologramm: nur ein Hauch, blüht im wandernden Glanz auf
 float ph = hl.g * 1.25 + weg * .0019 - uLicht * 2.2 + u.x * .0006, schalt = smoothstep(.2, .9, .5 + .5 * sin(ph * 6.2832)), hs = hl.r * (1. - .55 * uAlter); vec3 hc = mix(vec3(.34, 1., .30), rad(ph * .55 + .32), .42); float an = clamp(band + .3 * kante, 0., 1.4);
 c = mix(c, c * vec3(.55, .90, .56), hs * (.10 + .42 * an)); c += hs * hc * (.035 + .36 * an * (.35 + .65 * schalt));
 // Textmarker unter der Ziffer: liegt auf dem Papier, die Linien scheinen durch
 if (uMark > 0.) { vec2 mq = u - uMarke; float fl = .55 * (sn(vec2(u.y * .32, 7.)) - .5) + .35 * (sn(vec2(u.y * 1.1, 3.)) - .5), ms = rr(mq + vec2(mq.x > 0. ? fl : -fl, .25 * (sn(vec2(u.x * .2, 9.)) - .5)), vec2(19.1, 27.9), vec4(3.6)), b = .5 / uS + .12, mk = (1. - smoothstep(-b, b, ms)) * uMark;
  float zug = 1. + .07 * (sn(vec2(u.x * .05, u.y * 1.3)) - .5) + .09 * smoothstep(-2.2, -.3, ms) * nah; float ml = dot(c, vec3(.25, .62, .13)); vec3 gelb = mix(c * vec3(1.06, 1.10, .10), ml * vec3(1.50, 1.13, .085), .62) * zug; c = mix(c, gelb * (1. + .32 * uBlitz) + vec3(.10, .075, .0) * uBlitz, mk); }
 // Laserschrift
 if (uArt > .5) { vec2 e = vec2(1.1, 1.4) / uStreif.zw; float naheKante = smoothstep(.02, .6, texture(wulst, sv).a), sch = smoothstep(.05, .8, texture(wulst, sv - e).a); c *= 1. - (.34 * sch + .22 * naheKante) * (1. - deck);
  vec2 n = (w.rg * 2. - 1.) * 2.2, st = vec2(sn(u * .38 + 3.), sn(u * .38 + 51.)) - .5, fein = vec2(sn(u * 4.3 + 9.), sn(u * 4.3 + 77.)) - .5; n += (st * .34 + fein * .13) * nah; vec3 nn = normalize(vec3(n, 1.25)); vec2 r = 2. * nn.z * nn.xy + vec2(.0010, .0008) * (P - vec2(540., 960.)) + vec2(uLicht, .5 * uLicht);
  // matter, schwarzbrauner Wulst wie gebrannt; auf der oberen Flanke sitzen nur wenige kurze, warme Glanzpunkte
  float korn = sn(u * 4.1 + 31.) + sn(u * 9.7 + 11.) - 1., dif = max(dot(nn, normalize(vec3(-.40, -.70, .60))), 0.); vec3 t = vec3(.0100, .0088, .0082) * (1. + .38 * korn * nah) + vec3(.066, .060, .055) * dif * dif * dif * mix(.7, 1., nah);
  float fleck = smoothstep(.50, .74, sn(vec2(u.x * .21 + u.y * .05, u.y * .21) + 17.)), glut = kasten(r, vec2(-.10, -.52), vec2(.62, .045), .17); t += vec3(1., .91, .79) * glut * mix(.05, .025 + .42 * fleck * (.6 + .8 * sn(u * 2.1 + 40.)), nah); c = mix(c, t, deck); }
 else { vec2 e = vec2(1.2, 1.4); float h = texture(relief, (u + e) / kx).r - texture(relief, (u - e) / kx).r, dunkel = 1. - smoothstep(.02, .18, dot(c, vec3(.33))); c += max(h, 0.) * dunkel * vec3(.16, .15, .13); }
 // Blick auf die Ziffer: der Rest der Karte tritt einen Schritt zurück
 if (uArt < .5) c *= 1. - .20 * uSpot * smoothstep(60., 560., length((u - uMarke) * vec2(.85, 1.)));
 // Klarlack
 float matt = mix(.25, 1., uArt > .5 ? 1. - deck : smoothstep(.02, .20, dot(c, vec3(.33)))); c = c * (1. - .05 * band) + vec3(.92, .96, 1.) * (.060 * band + .050 * kante) * matt;
 // breiter, weicher Schimmer schräg über die große Ziffer
 if (uScan > -900.) { float d = dot(q / uHalb.x, vec2(.80, .42)) - uScan; c += vec3(1., .94, .80) * .26 * exp(-d * d / .11) * mix(1., .30, deck); }
 // geschnittene Kante
 vec2 nr = vec2(rr(q + vec2(1., 0.), uHalb, uEcke) - rr(q - vec2(1., 0.), uHalb, uEcke), rr(q + vec2(0., 1.), uHalb, uEcke) - rr(q - vec2(0., 1.), uHalb, uEcke)) * .5; c = mix(c, c * .42 + vec3(.64, .67, .68) * (.64 - .44 * dot(nr, vec2(.55, .83))), smoothstep(-uTiefe, -uTiefe * .25, sd) * .85);
 // zurückgenommen: kühler und dunkler, als läge die Karte tiefer im Blau
 c = mix(c, c * vec3(.40, .52, .78) + vec3(.002, .010, .040), uMatt); c += uWarm.rgb * uWarm.a * .6 * (1. - uArt); o = vec4(c, 1.) * a * uDeck; }`,
ende: KOPF + `uniform sampler2D bild; out vec4 o; void main(){ vec3 c = texelFetch(bild, ivec2(gl_FragCoord.xy), 0).rgb; c = mix(c, 1. - .28 * exp(-(c - .72) / .28), step(.72, c)); c = clamp(c, 0., 1.); c = mix(12.92 * c, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); vec2 p = gl_FragCoord.xy; c += (texture(rausch, (p + .5) / 256. + fract(uZeit * vec2(7.13, 3.71))).rgb - .5) * .012; o = vec4(c, 1.); }`,
summe: KOPF + `uniform sampler2D bild; out vec4 o; void main(){ o = texelFetch(bild, ivec2(gl_FragCoord.xy), 0) * uStark; }`};
