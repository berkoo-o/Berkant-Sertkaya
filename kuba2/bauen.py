# Macht aus der Bühne von „32 Fahnen“ (nato_fahnen2/src) die Nachtfassung für das Kuba-Video: kern.js (Himmel, Dunst, Licht) und wolken.js (Mondlicht, Blitze unter der Wolkendecke)
import re
def lies(p): return open('nato_fahnen2/src/'+p,encoding='utf-8').read()
def tausch(s,L):
    for a,b in L:
        assert a in s,a[:80]; s=s.replace(a,b)
    return s
k=tausch(lies('kern.js'),[
("return vec3(.345, .415, .510) + vec3(.20, .13, .07) * m + vec3(.76, .45, .16) * pow(m, 6.) + vec3(1.25, .82, .36) * pow(m, 48.);","return vec3(.020, .037, .078) + vec3(.012, .020, .040) * m + vec3(.050, .068, .110) * pow(m, 5.) + vec3(.16, .20, .28) * pow(m, 40.) + vec3(.060, .030, .016) * exp(-abs(d.z) * 6.);"),
("mix(vec3(.070, .150, .330), vec3(.045, .115, .310), hoch)","mix(vec3(.0065, .0150, .0420), vec3(.0050, .0130, .0400), hoch)"),
("c += vec3(.42, .21, .07) * pow(m, 9.) * gl; c += (vec3(3.4, 2.1, .9) * smoothstep(.99970, .99990, m) + vec3(1.5, .84, .30) * pow(m, 700.) + vec3(.95, .54, .20) * pow(m, 80.)) * gl;","c += vec3(.035, .050, .085) * pow(m, 9.) * gl; c += (vec3(5.5, 5.9, 6.4) * smoothstep(.99988, .99994, m) * (.7 + .5 * fb3(d.xz * 160.)) + vec3(.42, .50, .66) * pow(m, 1400.) + vec3(.10, .13, .19) * pow(m, 90.)) * gl; { vec3 sp = d * 210., si = floor(sp); float sh = hs(si.xy + si.z * 17.3); c += vec3(.45, .52, .70) * step(.9978, sh) * smoothstep(.22, .02, length(sp - si - .5)) * smoothstep(.03, .3, z) * (.4 + 1.8 * fract(sh * 911.)); }"),
("(vec3(.17, .135, .125) + vec3(1.0, .55, .22) * pow(m, 5.))","(vec3(.022, .030, .050) + vec3(.13, .16, .23) * pow(m, 5.))"),
("(vec3(1.32, .86, .50) + vec3(1.5, .90, .37) * pow(m, 5.) + vec3(3.2, 2.1, 1.0) * pow(m, 40.)) * gl, kalt = mix(vec3(.105, .140, .205), u, .16)","(vec3(.105, .135, .200) + vec3(.16, .20, .28) * pow(m, 5.) + vec3(.7, .82, 1.0) * pow(m, 40.)) * gl, kalt = mix(vec3(.010, .015, .030), u, .22)"),
("vec3(.10, .13, .17), .24","vec3(.010, .015, .028), .55"),("vec3(.045, .065, .070), .36","vec3(.006, .009, .016), .75"),
("licht('#ffbd78', 9.4, 4096), oben = licht('#bcd2f4', 1.75, 1024)","licht('#9fbcf2', 2.3, 4096), oben = licht('#4f6ea8', .55, 1024)"),
("new THREE.Color(0.20, 0.205, 0.22)","new THREE.Color(0.018, 0.020, 0.028)"),("new THREE.Color(20, 12.5, 6)","new THREE.Color(5, 6, 8)"),("scene.environmentIntensity = 0.92","scene.environmentIntensity = 1.5"),
("V(-0.60, 0.74, 0.262)","V(-0.60, 0.74, 0.42)")])
open('kuba2/src/kern.js','w',encoding='utf-8',newline='\n').write('// ERZEUGT von kuba2/bauen.py aus nato_fahnen2/src/kern.js (Nacht statt Morgen), nicht von Hand ändern\n'+k)
w=lies('wolken.js'); w=tausch(w,[("warm = vec3(1.62, 1.06, .62) * gl;","warm = vec3(.27, .34, .52) * gl;"),("mix(vec3(.30, .38, .54), dun, .22)","mix(vec3(.022, .034, .066), dun, .25)")])
n=w.count("(1. - e) * farbe(tau,"); assert n>=2,n
w=re.sub(r"\(1\. - e\) \* farbe\((tau, [^;]*?, d)\)", r"(1. - e) * (farbe(\1) + blitzL(p, d))", w); assert w.count("blitzL(p, d)")==n
i=w.index("const float ZU = 88."); w=w[:i]+"uniform vec4 uF[8]; uniform vec3 uFc; vec3 blitzL(vec3 p, float d){ float s = 0.; for (int i = 0; i < 8; i++) { if (uF[i].w <= 0.) continue; vec3 v = (p - uF[i].xyz) * vec3(1., 1., .55); s += uF[i].w / (1. + dot(v, v) / 90.); } return uFc * s; }\n"+w[i:]
w=tausch(w,[('const U = {','export const BLITZ = Array.from({length: 8}, () => new THREE.Vector4());\nconst U = {uF: {value: BLITZ}, uFc: {value: new THREE.Vector3(2.4, 1.05, .34)}, ')])
open('kuba2/src/wolken.js','w',encoding='utf-8',newline='\n').write('// ERZEUGT von kuba2/bauen.py aus nato_fahnen2/src/wolken.js (Mondlicht, bis zu acht Blitze in den Wolken), nicht von Hand ändern\n'+w)
f=open('kuba3d/src/feuer.js',encoding='utf-8').read(); f=tausch(f,[("import {THREE, V, PI, cl, ss, mix, zufall, RN, kam} from './buehne.js';","import {THREE, V, PI, cl, weich as ss, mi as mix, zufall, RAUSCH} from './kern.js'; export const kam = {position: V()}; const RN = RAUSCH + 'float hh(vec2 p){ return hs(p); } float n2(vec2 p){ return ns(p); }\\n';"),("(.15, .19, .26)","(.034, .044, .070)")])
open('kuba2/src/feuer.js','w',encoding='utf-8',newline='\n').write(f)
