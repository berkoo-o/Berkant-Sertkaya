// Teil C, 43,2 bis 63,27 s: Schranke hinaus, 31-mal Ja, freier Flug, Begleiter drehen ab, die Wahl, Rücklauf. t läuft hier von 42 bis 64,47 (nach 63,27 = Anfang der Schleife, da spielt schon Teil A)
import {THREE, V, PI, mi, weich, ss, cl, zeige, leih, gemeinsam, std, kiste, scene, kurve, mergeGeometries, stein, grund} from './kern.js';
import {fahrt, mische, glatt, lage} from './kamera.js'; import {L, G} from './zeit.js'; import {T} from './zeit_c.js'; export {T};
import {BC, PZ, PANZER_BC, SCHRANKE} from './uebergabe.js'; import {LINKS, RECHTS} from './flaggen.js';
import {panzer, fahrlage, schranke, balkenlage} from './panzer.js'; import {soldat, truppe} from './soldat.js'; import {brief, stelleBrief} from './brief.js';
import {fluglage, versetzt, ausscheren, kondens, blitztakt, bahn as flugbahn} from './jet.js'; import {meer, bank} from './wolken.js'; import {gischt, schweb} from './gischt.js';
import {haufen, haufenSetzen} from './haufen.js'; import {UB} from './boden.js'; import {zug} from './tuch.js';
import {hookKam, hookZeigen, hookSetzen, JETS, DE1, DE2, DE1ORT, FORM, DE_NR, HAND2, BRIEF0, BRIEFQ0, RING, FZ, ST} from './hook.js';
const GR = PI / 180, in_ = (t, a, b) => t >= a && t < b, S1 = T.wischer_panzer, S2 = T.schnitt_himmel, S3 = T.schnitt_dagegen, S4 = T.schnitt_platz;
const anlauf = (x, a, j) => x <= 0 ? 0 : x < j ? a * x * x * x / (6 * j) : a * (j * j / 6 + j * (x - j) / 2 + (x - j) * (x - j) / 2);      // Weg bei Beschleunigung a, die in j Sekunden aufgebaut wird

// ==================== 15 und 16: die Schranke ====================
const pz = gemeinsam('panzerDE', () => panzer(PZ)), tor = leih(schranke()), posten = leih(soldat({land: 'USA', seed: 11}));
// Fahrwege der Mitte: hinaus (Bug nach −y) und zurück (Bug nach +y); am Schnitt S1 fährt der Panzer in beiden Bildern gleich schnell und steht gleich weit neben der Kamera
const V0 = 11.0, RAUS0 = T.panzer_faehrt_hinaus[0], A15 = V0 / (S1 - RAUS0 - 0.175), weg15 = t => anlauf(t - RAUS0, A15, 0.35), Y15 = t => PANZER_BC.y - weg15(t);
const HALT = -24.3, XP = -1.25, [B0, B1] = T.panzer_bremst_vor_balken, weg16 = t => {const d = B1 - B0, u = cl((t - B0) / d), x = t < B0 ? V0 * (t - B0) : V0 * d * (u - u * u / 2); return x + anlauf(t - T.panzer_rollt_an, 2.6, 0.4);}, Y16 = t => HALT - V0 * (B1 - B0) / 2 + weg16(t);
const ZEHN = schrift16(), NEBEN = 2.72, VORN = 0.3;      // Abstand der Kamera von der Panzermitte am Schnitt: quer und längs (in Fahrtrichtung)
function schrift16() { // Leuchttafel am Balken: „n von 31“
  const c = document.createElement('canvas'); c.width = 1320; c.height = 372; const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; let alt = -1;
  const G1 = new THREE.Group(), b = 3.30, h = 0.93, kasten = new THREE.Mesh(kiste(b + 0.10, 0.07, h + 0.10, 0, 0, 0, 0.02), std({color: '#23262a', roughness: 0.5, metalness: 0.4})), bild = new THREE.Mesh(new THREE.PlaneGeometry(b, h), new THREE.MeshBasicMaterial({map: t, color: new THREE.Color(1.5, 1.5, 1.5), fog: true})); kasten.castShadow = true; bild.rotation.x = PI / 2; bild.position.y = -0.042; G1.add(kasten, bild);
  for (const x of [-1.2, 1.2]) {const s = new THREE.Mesh(kiste(0.05, 0.03, 0.22, x, 0, h / 2 + 0.12, 0), std({color: '#8c9196', metalness: 0.8, roughness: 0.4})); s.castShadow = true; G1.add(s);}
  return {g: G1, setze(n) {if (n === alt) return; alt = n; const voll = n >= 31; g.fillStyle = voll ? '#0b2413' : '#0c0f12'; g.fillRect(0, 0, c.width, c.height); g.textBaseline = 'alphabetic'; g.fillStyle = voll ? '#5dff8c' : '#ffffff'; g.font = '800 330px "Inter Tight"'; g.textAlign = 'right'; g.fillText(String(n), 520, 304); g.font = '700 218px "Inter Tight"'; g.textAlign = 'left'; g.fillStyle = voll ? '#5dff8c' : '#c9d3dc'; g.fillText('von 31', 590, 304); t.needsUpdate = true;}};}
ZEHN.g.position.set(3.75, -0.13, -0.72); tor.balkenGruppe.add(ZEHN.g);
// 31 Soldatinnen und Soldaten aus allen Ländern außer Deutschland auf Stufen: 7, 6, 6, 6, 6
const NAMEN = [...LINKS, ...RECHTS], STUFE = 0.78, TIEFE = 0.85, X0 = 0.15, Y0 = -13.7, reihe = [7, 6, 6, 6, 6], ABST = 0.92, LISTE = []; {const N = NAMEN.filter(n => n !== 'Luxemburg'), misch = N.map((n, i) => N[(i * 7 + 3) % 30]); let k = 0; reihe.forEach((m, r) => {for (let i = 0; i < m; i++) {const letzter = r === 0 && i === 3; LISTE.push({land: letzter ? 'Luxemburg' : misch[k++], seed: LISTE.length * 3 + 5, frau: LISTE.length % 4 === 1, x: X0 + (i - (m - 1) / 2) * ABST + (r === 2 ? 0.30 : r === 4 ? -0.1 : 0), y: Y0 + r * TIEFE, z: r * STUFE, rz: 0, r, i, letzter});}});}
const LETZT = LISTE.findIndex(p => p.letzter), FOLGE = LISTE.map((p, i) => i).filter(i => i !== LETZT).sort((a, b) => LISTE[b].r - LISTE[a].r || (LISTE[a].r % 2 ? LISTE[a].i - LISTE[b].i : LISTE[b].i - LISTE[a].i)), ZEITH = []; FOLGE.forEach((i, k) => {ZEITH[i] = T.haende_heben[k];}); ZEITH[LETZT] = T.letzte_hand;
const chor = leih(truppe(LISTE)), stufen = leih({g: new THREE.Group()}); scene.add(stufen.g); {const g = [1, 2, 3, 4].map(r => kiste(7.4, 5.2 - r * TIEFE, STUFE, X0, Y0 - 0.45 + r * TIEFE + (5.2 - r * TIEFE) / 2, (r - 0.5) * STUFE, 0.02)), m = new THREE.Mesh(mergeGeometries(g), stein()); m.castShadow = m.receiveShadow = true; stufen.g.add(m);}
const DH = 0.34, gehoben = (i, t) => weich(ZEITH[i] - DH + 0.10, ZEITH[i] + 0.10, t);      // Hand ist kurz nach dem Schlag ganz oben
const spritzR = gischt({n: 700, art: 'gischt', breite: [0.5, 1.6, 0.1], hoch: 1.5, groesse: 0.9, dauer: 1.1}), spritzL = gischt({n: 700, art: 'gischt', breite: [0.5, 1.6, 0.1], hoch: 1.5, groesse: 0.9, dauer: 1.1}), schlag = gischt({n: 500, art: 'gischt', breite: [3.4, 0.3, 0.05], hoch: 1.6, groesse: 0.5, dauer: 0.9});

const KX15 = PANZER_BC.x - NEBEN, KY15 = Y15(S1) - VORN, KX16 = XP + NEBEN, KY16 = Y16(S1) + VORN;
const raus = fahrt([[43.4, {pos: [KX15 + 0.15, KY15 + 0.6, 1.9], gier: 11, pit: 1, br: 1000, D: 5, un: 4, weit: 13, c: [-0.5, -13, 0]}], [44.35, {pos: [KX15 + 0.10, KY15 + 0.25, 1.35], gier: 9, pit: 3}], [44.92, {pos: [KX15 + 0.02, KY15 + 0.04, 1.05], gier: 0, pit: 6, D: 4, hell: 1}], [45.36, {pos: [KX15, KY15, 0.98], gier: -86, pit: 1, D: 1.2, un: 3, hell: 1.05}], [45.60, {hell: 1.3}], [45.9, {pos: [KX15, KY15, 0.98], gier: -88, pit: 0, D: 1.0}]], 0.13);
const hinaus = t => mische(BC(t), raus(t), ss(43.65, 44.50, t));
const zurueck = fahrt([[45.0, {pos: [KX16, KY16, 0.98], gier: 92, pit: 0, br: 1000, D: 1.0, un: 3, weit: 13, c: [0, -17, 0], az: -115, el: 20}], [45.46, {hell: 0.88}], [45.62, {pos: [KX16, KY16, 0.98], gier: 88, pit: 1, D: 1.2, un: 3}], [45.84, {hell: 1}], [46.08, {pos: [KX16 + 0.3, KY16 + 0.5, 1.4], gier: 12, pit: 4, D: 12, un: 4}], [46.95, {pos: [2.05, -24.9, 2.9], gier: 10.5, pit: -1.6, br: 1090, hell: 1, D: 11, un: 5}], [48.10, {pos: [1.38, -24.1, 2.82], gier: 7.4, pit: -1.8, br: 1190, D: 9.5}], [48.74, {pos: [1.12, -23.55, 2.74], gier: 5.2, pit: -3.0, br: 1300, D: 9}], [49.10, {pos: [1.10, -23.4, 2.95], gier: 5.2, pit: 0, br: 1230}], [49.55, {pos: [1.3, -21.5, 13], gier: 3, pit: 38, br: 1100, D: 30, un: 3, hell: 1}], [49.62, {az: -115}], [49.86, {az: -10}], [49.95, {pos: [1, -14, 46], gier: 0, pit: 52, br: 1100, hell: 1.2}]], 0.16);

// ==================== 17 bis 20: über den Wolken ====================
const VJ = 120, ZJ = 236, je = {de: JETS[DE_NR], a: JETS[1], b: JETS[3], c: JETS[0]};      // dieselben vier Jets wie im Einstieg: Frankreich links, Polen hinten, USA vorn
const streif = leih(kondens({stufen: 180})); streif.g.material.uniforms.uNa.value = 9;
// Streifen und Wirbelfäden vor dem Wolkenmeer: Die Wolken werden nach der Tiefe eingesetzt, deshalb schreiben die Fäden hier Tiefe und sind je Teilbild entweder da oder nicht (gestaffelte Schwelle, das Mittel ist weich)
for (const m of [streif.g.material, ...Object.values(je).map(j => j.faden.material)]) {m.transparent = false; m.depthWrite = true; m.uniforms.saat = UB.saat; m.fragmentShader = m.fragmentShader.replace('uniform float uK,', 'uniform float saat, uK,').replace(/#include <fog_fragment>\s*}\s*$/, '#include <fog_fragment>\n if (gl_FragColor.a < fract(hs(gl_FragCoord.xy * 1.37) + saat * .61803399)) discard; gl_FragColor.a = 1.; }');}
// Flugzeit: läuft bis 60,2 wie die Uhr, danach mit 3,4-fachem Tempo rückwärts
const RU0 = 60.20, RU1 = 60.42, RK = 3.4, tau = t => {if (t <= RU0) return t; const w = RU1 - RU0, x = cl((t - RU0) / w), W = w * (x * x * x - x * x * x * x / 2); return t - (1 + RK) * (W + Math.max(0, t - RU1));};
const ref = t => V(VJ * (t - 50), 0, ZJ + 1.2 * Math.sin((t - 50) * 0.9));      // Bezugspunkt fliegt nach +x (Gier −90)
// Dafür: geradeaus mit ganzer Rolle, dann eine weite Kurve nach links hinauf, der Streifen läuft quer durchs Bild
const frei = (() => {const P = []; let x = 0, y = 0, z = ZJ, g = 0, st = 0; const h = 0.01; for (let t = 48.5; t < 55; t += h) {const u = t - T.freie_kurve[0]; g += h * 0.92 * weich(0, 0.75, u); st = 0.34 * weich(0.1, 1.0, u); if (Math.round((t - 48.5) / h) % 20 === 0) P.push([t, VJ * (48.5 - 50) + x, y, z]); x += h * VJ * Math.cos(g) * Math.cos(st); y += h * VJ * Math.sin(g) * Math.cos(st); z += h * VJ * Math.sin(st);} return flugbahn(P);})();
const rolle = t => 360 * ss(T.rolle_ganz[0], T.rolle_ganz[1], t);
// Dagegen: drei Begleiter, jeder mit eigenem Platz (Jet-Achsen: +x links, +y hinten) und eigenem Abdrehen
const gerade = t => ref(t), PLATZ = [V(9.6, 12.0, -2.9), V(-10.2, 9.8, -0.8), V(-12.5, -14.0, 1.6)], WEGE = [ausscheren(gerade, PLATZ[0], T.begleiter_drehen_ab[0], {seite: -1, hoch: 0.25, g: 6.0}), ausscheren(gerade, PLATZ[1], T.begleiter_drehen_ab[1], {seite: 1, hoch: 0.45, g: 6.0}), ausscheren(gerade, PLATZ[2], T.begleiter_drehen_ab[2], {seite: 1, hoch: 0.6, g: 8.0})];
// Wahl: die drei ziehen links vorbei und halten die Formation mit der Lücke; die Lücke ist der Platz rechts hinten
const RAUTE = [FORM[1], FORM[3], FORM[0]], LUECKE = FORM[DE_NR], [F0, F1] = T.formation_zieht_vorbei, FV = kurve([[F0 - 1, -160], [F0, -75], [F0 + 0.42, -4], [F1 + 0.1, 42], [58.6, 48], [60.22, 50], [60.46, 43], [60.86, 6], [61.10, -40], [61.3, -80]]);
const fuehrer = t => V(FV(t), 15.4, 6.5);      // Lage des Führungsjets gegenüber dem Bezugspunkt; im Rücklauf kommen alle rückwärts auf die Kamera zu
const quer = kurve([[57.0, 0], [57.45, 0], [58.0, 5.2], [58.25, 5.2], [58.95, -5.2], [59.15, -5.2], [59.8, 0], [60.2, 0]]), kipp = glatt(kurve([[57.25, 0], [57.62, -30], [57.95, -26], [58.12, -10], [58.5, 30], [58.85, 26], [59.1, 8], [59.5, -4], [59.9, 0], [60.4, 0]]), 0.12), zurueckU = t => ss(...T.jet_zurueck_in_die_luecke, t);
// Kamera: für „Dafür“ und „Dagegen“ derselbe Weg um den Jet, s = Sekunden seit dem Schnitt
const KO = kurve3([[-0.3, 44, 9, 7], [0.0, 37, 8, 6], [0.5, 24, 6, 2.8], [1.0, 18, 6.4, 2.5], [1.55, 6, 10.8, 3.2], [2.1, -10, 11.4, 5.4], [2.8, -26, 9, 8.2], [3.55, -34, 4, 8.6]]), KZ = kurve3([[-0.3, 0, 0, 0], [0.5, 1.0, 0, 0.5], [1.0, 1.5, 0, 0.5], [1.55, 1.0, 0, 0.3], [2.1, 1.5, 0, 0.6], [2.8, 10, 0, 1.6], [3.55, 24, 0, 1.4]]);
function kurve3(P, b = 0.16) {const K = [1, 2, 3].map(i => glatt(kurve(P.map(p => [p[0], p[i]])), b)); return t => V(K[0](t), K[1](t), K[2](t));}
const HIMMEL = {br: 1150, nebel: 0.00085, weit: 26, un: 2.5, az: 92, el: 13};
const flug = (t, s) => {const r = ref(t), p = KO(s).add(r), z = KZ(s).add(r); return {...HIMMEL, pos: p, ziel: z, D: p.distanceTo(r), c: r, hell: mi(0.80, 1, weich(-0.05, 0.40, s)), roll: -7 * ss(0.85, 1.55, s) * (1 - ss(1.75, 2.75, s))};};
const dafuer = t => {const s = t - S2, k = flug(t, s), j = frei(t), u = ss(1.9, 3.1, s), d = j.clone().sub(ref(t)); k.pos.add(V(d.x * 0.45, d.y * 0.16, d.z * 0.3).multiplyScalar(u)); k.ziel = k.ziel.clone().lerp(j.clone().lerp(ref(t).add(V(10, 0, -4)), 0.10), u); const u2 = ss(2.0, 3.5, s); k.pos.x -= 56 * u2; k.br = mi(1150, 1500, u2); k.az = mi(HIMMEL.az, AZE, weich(S3 - 0.15, S3, t)); k.D = k.pos.distanceTo(j); k.c = j; return k;};      // im Wolkengrau wandert die Sonne dorthin, wo sie nach dem Schnitt steht, dann springt der Ton nicht
let AZE = HIMMEL.az; const wahl = t => {const s = t - S3, r = ref(tau(t)), u = ss(3.0, 4.1, s), k = flug(t, s), p = KO(s).lerp(V(-37, 0.35 * quer(t), 8.4), u).add(r), z = KZ(s).lerp(V(40, 0, -6.0), u).add(r); return {...HIMMEL, pos: p, ziel: z, D: 37, c: r.clone(), weit: 40, hell: k.hell, roll: k.roll + 0.16 * kipp(t) * (1 - zurueckU(t))};};
const sturz = t => {const k = lage(wahl(t)), u = weich(T.sturz_durch_wolken[0], 61.2, t), f = u * u; return {...k, pos: k.pos.clone().add(V(0, 0, -150 * f)), pit: mi(k.pit, -58, weich(60.8, 61.1, t)), un: 2, c: k.c};};

// „Drinbleiben“ und „Rausgehen“: zwei gleich große Wörter in der Schrift der Textebene
const WORT = [['Drinbleiben', -1, 290], ['Rausgehen', 1, 790]].map(([text, p, x]) => {const e = document.createElement('div'), pf = `<svg viewBox="0 0 60 56" style="width:54px;height:50px;vertical-align:-3px;margin:0 ${p < 0 ? 14 : 0}px 0 ${p < 0 ? 0 : 14}px;${p < 0 ? 'transform:scaleX(-1)' : ''}"><path d="M4 28H54M33 7L54 28L33 49" fill="none" stroke="#fff" stroke-width="10"/></svg>`;
  e.innerHTML = p < 0 ? pf + text : text + pf; e.style.cssText = `position:absolute;left:${x}px;top:1232px;transform:translateX(-50%);font:800 68px/76px 'Inter Tight',sans-serif;letter-spacing:-.008em;color:#fff;white-space:nowrap;opacity:0;filter:drop-shadow(0 1px 1.5px rgba(5,10,24,.45)) drop-shadow(0 3px 16px rgba(5,10,24,.62))`; (document.getElementById('ov') || document.body).appendChild(e); return e;}); grund(() => {for (const e of WORT) e.style.opacity = 0;});

// ==================== 20: der Platz im Rücklauf ====================
// Hook-Zeit: bis 62,48 läuft der Einstieg mit 2,85-fachem Tempo rückwärts (die Jets fliegen mit dem Heck voran davon), kehrt um und ist ab 62,72 genau t − L
const HK = 2.85, H0 = 62.48, H1 = 62.72, hz = t => {if (t >= H1) return t - L; const W = H1 - H0, x = cl((t - H0) / W), F = x * x * x - x * x * x * x / 2; return H1 - L - W * (-HK * (1 - x) + (1 + HK) * (0.5 - F)) + HK * Math.max(0, H0 - t);};
const HO = G.flaggeHoch, oben_ = t => 1 - (0.55 * weich(...HO, t) + 0.45 * ss(...HO, t));      // wie weit die Flagge noch unten ist (1 … 0), dieselbe Kurve wie in fahnen.js
const heim = fahrt([[60.9, {pos: [3.4, -13, 44], gier: 6, pit: -66, br: 1050, D: 30, un: 2, weit: 20, c: [0, -2, 0]}], [61.14, {pos: [3.3, -12.4, 33], gier: 6, pit: -62, hell: 1.35}], [61.34, {hell: 1}], [61.48, {pos: [3.2, -6.0, 4.0], gier: 25, pit: -14, D: 6.5}], [61.78, {pos: [2.95, -4.75, 1.55], gier: 28, pit: 3.5, D: 4.9, un: 5}], [62.05, {pos: [2.9, -5.0, 1.45], gier: 25, pit: 11, D: 5.2}], [62.6, {pos: [2.9, -9.0, 1.3], gier: 12, pit: 17, D: 9}]], 0.16);
{const e = lage(dafuer(S3)).gier, a = lage(wahl(S3)).gier; AZE = e + HIMMEL.az - a; while (AZE < HIMMEL.az) AZE += 360;}
const WOLKE = {start17: dafuer(S2).pos, start18: wahl(S3).pos, platz: heim(S4).pos.add(V(0, 0, -1))};      // Wolkenbänke genau dort, wo die Kamera beim Schnitt ist
const platz = t => mische(heim(t), hookKam(t - L), ss(62.02, 62.58, t));

// ==================== Schnittstelle ====================
export const kam = t => t < 43.65 ? BC(t) : t < S1 ? hinaus(t) : t < 49.58 ? zurueck(t) : t < S2 ? {...zurueck(t), spiegel: false} : t < S3 ? dafuer(t) : t < 60.8 ? wahl(t) : t < S4 ? sturz(t) : platz(t);

let haufenDa = false;
export function ereignisse(t) { // einmal je Bild; alles, was hier nicht gesetzt wird, ist aus
  haufenDa = false; if (t >= L || t < 42.74) return;      // nach der Naht gehört alles Teil A
  if (t < S1) {zeige(pz); zeige(haufen); zeige(tor); if (zeige(posten, t > 43.2)) posten.g.position.set(-2.85, -14.75, 0); posten.g.rotation.z = 14 * GR; zeige(brief, t > 43.42); ZEHN.g.visible = false; tor.lampen(() => 0); tor.hauslicht(0.6); schweb(0.7);}
  else if (t < S2) {zeige(pz); zeige(tor); ZEHN.g.visible = true; zeige(chor); zeige(stufen); const n = T.lampen_gruen.filter(x => x <= t).length + (t >= T.letzte_lampe ? 1 : 0); ZEHN.setze(n); tor.lampen(i => i < 30 ? 0.95 * weich(T.lampen_gruen[i] - 0.04, T.lampen_gruen[i] + 0.06, t) : 1.4 * weich(T.letzte_lampe - 0.03, T.letzte_lampe + 0.05, t)); tor.hauslicht(0.6); schweb(0.5);
    for (let i = 0; i < 31; i++) chor.haltung(i, 'stillgestanden', 'hand_hoch', gehoben(i, t), t, i === LETZT ? {kopf: [22 * Math.sin((t - 48.12) * 9) * weich(48.15, 48.25, t) * (1 - weich(48.52, 48.66, t)), 0]} : {kopf: [blickZu(i) * weich(48.12, 48.42, t), 0]});
    const k = weich(49.30, 49.62, t); meer(0); if (k > 0) {const p = zurueck(t).pos, u = weich(49.60, 49.74, t); bank(0, [mi(2, p.x, u), mi(-8, p.y, u), mi(47, p.z + 3, u)], [62, 62, mi(22, 30, u)], k);}}
  else if (t < S4) {zeige(je.de); meer(1); if (t < 52) bank(0, WOLKE.start17, [36, 46, 26], 1); else if (t < S3) bank(0, dafuer(t).pos, [60, 60, 34], weich(T.wolke_vor_dagegen[0], T.wolke_vor_dagegen[0] + 0.20, t)); else if (t < 55.5) bank(0, WOLKE.start18, [36, 46, 26], 1);
    if (zeige(streif, t < S3)) streif.setze(frei, t, {laenge: 420, breite: 4.2, alter: 4, start: 10, dichte: 1.7, schmal: 0.34, ab: 51.45}); else for (const k of ['a', 'b', 'c']) zeige(je[k]);
    WORT.forEach((e, i) => {const a = weich(T.worte_erscheinen[i], T.worte_erscheinen[i] + 0.20, t); e.style.opacity = a * (1 - weich(60.16, 60.30, t)); e.style.marginTop = `${(14 * (1 - a)).toFixed(2)}px`;});}
  else {const h = hz(t); hookZeigen(h); for (const o of [RING, DE1, DE2, brief, FZ, ...ST]) zeige(o); if (h > 1.4) for (const j of JETS) zeige(j, false) || j.aus(); const k = 1 - weich(61.22, 61.42, t); if (k > 0) bank(0, WOLKE.platz, [60, 60, 12], k); meer(0);}
}
const blickZu = i => {const p = LISTE[i], z = LISTE[LETZT]; return cl(-Math.atan2(p.x - z.x, 2.2 + p.y - z.y) / GR * -1, -50, 50) * -1;};
const HEIMWEG = kurve3([[0, -1.6, -3.9, 2.5], [0.42, 0.10, -2.75, 2.12], [0.80, 0.72, -1.25, 1.62], [1, ...BRIEF0.toArray()]], 0);
const Q1 = new THREE.Quaternion(), E1 = new THREE.Euler(), P1 = V();
const BRIEFWEG = kurve3([[43.36, 2.2, -11.0, 3.9], [43.55, 0.7, -11.3, 3.35], [43.75, -0.7, -11.5, 2.95], [43.90, -1.45, -12.2, 2.62], [44.05, -1.95, -13.6, 2.35], [44.20, -2.25, -14.95, 2.1], [44.30, -2.4, -15.2, 1.95], [44.6, -2.4, -15.2, 1.95]], 0.05);
export function bewegt(tt) { // für jedes Teilbild: Lage von allem, was sich bewegt
  if (tt >= L || tt < 42.72) return;
  if (tt < S1) {
    if (!haufenDa) {try {haufenSetzen(Math.min(tt, 44.7));} catch (e) {} haufenDa = tt > 44.7;}
    pz.stelle(PANZER_BC.x, Y15(tt), PANZER_BC.gier).lage(fahrlage(weg15, tt, {nick: 0.75})).turm(0).rohr(3).licht(0.9, 0.5, 0.7);
    tor.stelle(...SCHRANKE); const b = balkenlage(tt, [{t0: T.balken_schwingt_auf[0], t1: T.balken_schwingt_auf[1], auf: true}]); tor.balken(b.u, b.wippen);
    const g = T.posten_greift_brief, hebt = weich(43.75, g, tt), senkt = weich(g + 0.15, 44.95, tt), ziel = [mi(0.42, 0.30, senkt), mi(-0.40, -0.44, senkt), mi(1.80, 1.36, senkt)]; posten.haltung('wache', 'stillgestanden', hebt, tt, {kopf: [mi(20, 8, senkt), mi(14, -4, senkt)], armL: {ziel, d: [0.15, -0.55, 0.85], v: [-1, -0.2, 0.2], anteil: hebt, griff: weich(g - 0.06, g + 0.03, tt)}});
    if (tt > 43.42) {const h = posten.griff('L'), u = weich(g - 0.10, g + 0.02, tt), fl = BRIEFWEG(tt), x = 1 - weich(43.5, g, tt), p = fl.lerp(h.p.clone().add(V(0.20, -0.02, 0.13)), u); stelleBrief(p, [PI / 2 + 0.5 * x * Math.sin(tt * 9) - 0.12, 0.7 * x * Math.sin(tt * 7 + 1), -0.10 + 0.5 * x], {biege: 0.25 * x, wehe: 0.75 * x + 0.12 * (1 - senkt), t: tt});}
    const q = s => t0 => {const v = Math.max(0, (Y15(t0 - 0.02) - Y15(t0 + 0.02)) / 0.04); return {p: [PANZER_BC.x + s * 1.42, Y15(t0) + 2.6, 0.1], v: [s * 0.6, 0.9 + v * 0.05, 0.8], k: cl(v / 8) * 0.8};}; spritzL.setze(tt, q(-1)); spritzR.setze(tt, q(1));
  } else if (tt < S2) {
    pz.stelle(XP, Y16(tt), 0).lage(fahrlage(weg16, tt, {nick: 0.6})).turm(0).rohr(9).licht(1, 0.7, 0.9);
    tor.stelle(...SCHRANKE); const b = balkenlage(tt, [{t0: T.balken_faellt[0], t1: T.balken_faellt[1], auf: false}, {t0: T.balken_geht_auf[0], t1: T.balken_geht_auf[1], auf: true}], 1); tor.balken(b.u, b.wippen);
    const q = s => t0 => {const v = Math.max(0, (weg16(t0 + 0.02) - weg16(t0 - 0.02)) / 0.04), br = in_(t0, B0, B1) ? 1 : 0; return {p: [XP + s * 1.42, Y16(t0) + 1.2, 0.1], v: [s * 0.8, v * 0.25, 0.9], k: cl(v / 8) * (0.6 + 0.4 * br)};}; spritzL.setze(tt, q(-1)); spritzR.setze(tt, q(1)); schlag.setze(tt, s => ({p: [0, SCHRANKE[1], 0.9], v: [0, -0.6, 0.5], k: in_(s, T.balken_schlaegt_auf, T.balken_schlaegt_auf + 0.07) ? 1 : 0}));
  } else if (tt < S4) {
    const f = tau(tt); let l;
    if (tt < S3) {l = versetzt(fluglage(frei, tt, {rolle: rolle(tt)}), V(0, 0, 0), tt, 0.10, 0); const n = l.last; je.de.stelle(l).licht(1, blitztakt(tt)).brenner(0.9 * weich(T.freie_kurve[0] - 0.05, T.freie_kurve[0] + 0.25, tt), tt).ruder(weich(50.9, 51.05, tt) * (1 - weich(51.75, 51.95, tt)), cl((n - 1) / 8), 0).wirbel(weich(1.8, 5.5, n), frei, tt, {wolke: 0.55}).blick(-30 * weich(50.2, 50.5, tt) * (1 - weich(50.8, 51.0, tt)), 0);}
    else {
      const u = zurueckU(tt), F = fuehrer(tt), hin = F.clone().add(V(-LUECKE.y, LUECKE.x, LUECKE.z)), q = V(0, quer(tt), 0).lerp(hin, u), g = s => ref(s).add(q); l = versetzt(fluglage(g, f, {rolle: kipp(tt) - 26 * Math.sin(PI * u)}), V(0, 0, 0), tt, 0.10, 0); je.de.stelle(l).licht(1, blitztakt(tt)).brenner(0).wirbel(0).ruder(0, 0.05, 0).blick(tt < 57 ? 30 * weich(55.0, 55.3, tt) * (1 - weich(56.2, 56.5, tt)) : 0, 0);
      ['a', 'b', 'c'].forEach((k, i) => {if (tt < F0) {const w = WEGE[i], ll = versetzt(fluglage(w, tt), V(0, 0, 0), tt, 0.12, i + 1), n = ll.last; je[k].stelle(ll).licht(1, blitztakt(tt, i + 1)).brenner(0.8 * weich(T.begleiter_drehen_ab[i], T.begleiter_drehen_ab[i] + 0.3, tt), tt).wirbel(weich(1.8, 5.5, n), w, tt).ruder(0, cl((n - 1) / 8), 0);}
        else {const g2 = s => ref(s).add(F).add(V(0, 0, 0)), ll = versetzt(fluglage(g2, f), RAUTE[i], tt, 0.14, i + 1); je[k].stelle(ll).licht(1, blitztakt(tt, i + 1)).brenner(0.5 * (1 - weich(57.0, 57.5, tt)), tt).ruder().wirbel(0);}});}
  } else {
    hookSetzen(hz(tt)); const u = oben_(tt), st = weich(62.42, 62.72, tt); // die zwei am Mast: hissen, dann zurück in die Grundstellung des Einstiegs
    DE1.g.position.set(mi(DE1ORT[0], -0.76, st), mi(DE1ORT[1], 0.02, st), 0.24); DE1.g.rotation.z = mi(90, 0, st) * GR; DE1.haltung(['leine_holen', 3 * zug(u)], 'stillgestanden', st, hz(tt), {leine: [0, -0.60]});
    const f = weich(...T.brief_fliegt_zurueck, tt), los = 1 - weich(61.0, 61.35, tt); if (tt < 62.3) DE2.haltung('stillgestanden', ['stoff_nehmen', 1], los, hz(tt), {armL: {ziel: HAND2, d: [0.05, -1, 0.10], v: [0, 0.1, 1], griff: weich(T.brief_in_der_hand - 0.05, T.brief_in_der_hand + 0.03, tt), anteil: weich(61.2, 61.6, tt)}});
    if (tt < T.brief_in_der_hand + 0.02) {const x = 1 - f; P1.copy(HEIMWEG(f)); Q1.setFromEuler(E1.set(PI / 2 - 0.3 + 0.7 * Math.sin(tt * 13), 0.6 * Math.sin(tt * 9), 0.5)); stelleBrief(P1, Q1.slerp(BRIEFQ0, weich(0.35, 1, f)), {biege: 0.3 * x, wehe: 0.9 * x + 0.06, t: -tt});}
  }
}
export function weg() {} // läuft in jedem Bild, in dem dieser Teil nicht zu sehen ist; nötig nur für Eigenes, das nicht über zeige() angemeldet ist
