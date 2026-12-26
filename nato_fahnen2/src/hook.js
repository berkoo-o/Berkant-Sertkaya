// Einstieg und Ende der Schleife: vier Jets im Überflug, Sog, deutsche Soldaten mit dem Schreiben am Mast, Posten an allen Masten, Fahrzeuge im Außenring. Alles Funktionen der Zeit.
// Teil A benutzt das von −1,5 bis 4 s, Teil C in seinem Schluss mit tt = t − L:
//   hookZeigen(t)   in ereignisse(t): wer zu sehen ist, Soldaten und Fahrzeuge in ihrer Grundstellung, Licht an den Masten
//   hookSetzen(tt)  in bewegt(tt): Jets, Gischt, Laub, Böe im Wasser, Schreiben in der Hand
//   hookKam(t)      Kamera von −1,5 bis 3,6 s
// Zum Mitbenutzen: JETS (nr 0 USA vorn, 1 Frankreich, 2 Deutschland, 3 Polen), DE_NR = 2, FORM (Plätze in der Raute, Deutschland ist der rechte Flügel aus Sicht des Piloten), RING (Truppe: Nummer = Nummer in PO, 0 bleibt leer),
//   DE1 (links am Mast auf dem Tritt, holt die Leine ein), DE2 (rechts am Mast, trägt das Schreiben und nimmt den Stoff), FZ (sechs leichte Panzer), ST (zwei Startfahrzeuge), FZORT, STORT, posten(i) = Platz der Figur an Mast i
import {THREE, V, PI, mi, weich, cl, ss, kurve, zeige, leih, gemeinsam, scene, kiste, stein, SAZ0} from './kern.js';
import {PO, ort, mastlicht} from './platz.js'; import {WARM, bodenboe} from './boden.js'; import {windstoss} from './fahnen.js';
import {jet, bahn, fluglage, formation, versetzt, platzbahn, ausscheren, blitztakt, kondens} from './jet.js'; import {soldat, truppe} from './soldat.js'; import {truppe as panzertruppe, startfahrzeug} from './panzer.js';
import {gischt, sog, lampen} from './gischt.js'; import {brief, stelleBrief} from './brief.js'; import {lage, glatt, mische, fahrt} from './kamera.js';
import {T} from './zeit_a.js';

// ---------- Jets ----------
const LD = ['USA', 'Frankreich', 'Deutschland', 'Polen']; export const DE_NR = 2, FORM = formation(4, 'raute').map((v, i) => [v, V(8.3, 9.6, -0.9), V(-8.3, 9.6, -0.9), v][i]);
export const JETS = LD.map(l => gemeinsam('jet' + l, () => jet({land: l}))), KOND = gemeinsam('kondensHook', () => kondens({faeden: 2, stufen: 110}));
// Weg der Spitze: flach aus dem Licht heran, über Masten und Kamera, dann steil in den freien Himmel und nach links hinten (aus Sicht der Betrachterin nach rechts)
export const JB = bahn([[-2.2, 11.6, 156, 46.5], [-1.2, 9.4, 93, 33.5], [-0.5, 7.7, 48.8, 24.0], [0, 6.3, 17.6, 18.0], [0.3, 5.5, -1.3, 16.0], [0.6, 4.9, -20.2, 16.2], [1.0, 2.4, -44, 21.5], [1.45, -6.0, -67, 31.5], [1.9, -20.5, -88.5, 42.5], [2.4, -37, -112, 54.5], [2.9, -53.5, -135.5, 66.5], [3.5, -73.3, -163.7, 80.9], [4.6, -109.6, -215.4, 107]]);
const PL = FORM.map(o => platzbahn(JB, o)); export const AUS = ausscheren(JB, FORM[DE_NR], T.jetBrichtAus[0], {seite: 1, hoch: 0.42, g: 8.2, anlauf: 0.16, tempo: 2});      // der deutsche Jet: bis „austritt“ genau auf seinem Platz, dann weg
export const jetlage = (i, t) => {const l = fluglage(JB, t); if (i !== DE_NR || t < T.jetBrichtAus[0] - 0.3) return versetzt(l, FORM[i], t, 0.14, i); const v = versetzt(l, FORM[i], t, 0.14, i), a = fluglage(AUS, t, {fenster: 0.10}), u = weich(T.jetBrichtAus[0] - 0.3, T.jetBrichtAus[0], t); return {...a, p: v.p.clone().lerp(a.p, u), q: v.q.clone().slerp(a.q, u)};};
const LJ = lampen(8), VW = V(); // Landescheinwerfer: Blendflecke zur Kamera hin
const jetsDa = t => t > -1.8 && t < 4;
function jetsSetzen(tt) {JETS.forEach((j, i) => {const l = jetlage(i, tt), de = i === DE_NR, raus = de ? weich(T.jetBrichtAus[0] - 0.05, T.jetBrichtAus[0] + 0.25, tt) : 0; j.stelle(l).licht(1, blitztakt(tt, i), 1 - weich(0.45, 0.6, tt)).brenner(mi(0.42 * weich(0.2, 0.7, tt) + 0.10, 1, raus), tt).ruder(raus * (0.5 - 0.5 * weich(T.jetBrichtAus[0] + 0.25, T.jetBrichtAus[0] + 0.6, tt)), 0.10 + 0.75 * raus, 0);
  j.wirbel(de ? Math.max(0.35 * weich(0.3, 0.8, tt) * (1 - weich(1.0, 1.6, tt)), raus) : 0.35 * weich(0.3, 0.8, tt) * (1 - weich(1.0, 1.6, tt)), de && raus > 0 ? AUS : PL[i], tt, {laenge: de && raus > 0 ? cl(62 * (tt - T.jetBrichtAus[0] - 0.10), 6, 52) : 30, wolke: de ? raus : 0.3});
  for (const s of [0, 1]) {const p = VW.set(s ? 1.75 : -1.75, -2.3, -0.05).applyQuaternion(l.q).add(l.p).clone(), z = POS(tt).pos.clone().sub(p).normalize(); LJ.setze(i * 2 + s, p, z, 1.25 * (1 - weich(0.18, 0.40, tt)) * (i ? 1 : 1 - weich(0.05, 0.25, tt)), {laenge: 0.2, winkel: 5, farbe: [1.6, 1.36, 1.0]});}}); LJ.fertig();}

// ---------- Sog: Wasser, Laub, Flaggen ----------
export const SPRITZ = gemeinsam('gischtHook', () => {const g = gischt({n: 2600, art: 'gischt', breite: [8, 3.5, 0.1], groesse: 1.9, dichte: 0.17, dauer: 1.2, hoch: 3.0, tropfen: 0.55}); g.g = g.netz; return g;}), LAUB = gemeinsam('laubHook', () => {const g = gischt({n: 300, art: 'laub', breite: [8, 4, 0.1]}); g.g = g.netz; return g;});
const mitte = t => {const p = JB(t); return V(p.x * 0.35 + 0.6, p.y + 4, p.z);}, SOG = s => {const y = JB(s).y - 5, p = JB(s); return {p: [p.x * 0.3 + 0.8, Math.max(y, -16 - 2 * Math.max(0, s - 0.5)), 0.1], v: [-1.5, y > -16 ? -13 : -7, 0], k: 1.0 * weich(26, 12, y) * (1 - weich(0.55, 1.25, s))};}, SOGL = sog(mitte, {hoehe: 26, kraft: 1.0, mit: 0.24});
windstoss(-0.42, 1.12, -78, {front: [5, 44, 63]});                       // der Sog läuft mit den Jets von hinten über den Ring
windstoss(T.schreibenLos - 0.05, 0.62, 165, {front: [3, -3, 30]});      // zweite Böe: reißt das Schreiben mit

// ---------- Posten an allen Masten, zwei Soldaten am deutschen Mast ----------
export const posten = i => {const p = PO[i]; return [p.x + 0.82, p.y + 0.20];};
export const RING = gemeinsam('ringtruppe', () => truppe(PO.map((p, i) => ({land: p.name, seed: i * 3 + 2, frau: i % 4 === 1, x: posten(i)[0], y: posten(i)[1], rz: 0})))); RING.zeige(0, false);
export const DE1 = gemeinsam('soldatDE1', () => soldat({land: 'Deutschland', seed: 12})), DE2 = gemeinsam('soldatDE2', () => soldat({land: 'Deutschland', seed: 3})), DE1ORT = [-0.50, 0.0, 0.24], DE2ORT = [0.68, 0.262, 0];
{const g = kiste(0.62, 0.80, 0.24, -0.745, 0, 0.12, 0.012), m = new THREE.Mesh(g, stein(0)); m.castShadow = m.receiveShadow = true; scene.add(m);}      // Tritt links am deutschen Sockel (immer da): darauf steht, wer die Leine zieht
export const ringSteht = (t, u = 0) => {for (let i = 1; i < PO.length; i++) RING.haltung(i, 'stillgestanden', u ? 'gruss' : null, u, Math.round(t * 12.5) / 12.5).ort(i, ...posten(i), 0);};

// ---------- Fahrzeuge im Außenring, Bug zum Betrachter ----------
const aussen = (i, d) => {const p = ort(i), n = 0.54 * p.x, l = Math.hypot(1, n); return [p.x + n / l * d, p.y - d / l];};
export const FZNR = [5, -5, 9, -9, 13, -13], FZORT = FZNR.map(i => aussen(i, 7.4)), STORT = [7, -7].map(i => aussen(i, 7.6));
export const FZ = gemeinsam('panzertruppe', () => panzertruppe({laender: ['Polen', 'USA', 'Niederlande', 'Norwegen', 'Italien', 'Griechenland'], tarne: ['wald', 'sand', 'oliv', 'gruen', 'sand', 'oliv']})), ST = [0, 1].map(k => gemeinsam('start' + k, () => startfahrzeug({land: k ? 'Dänemark' : 'Niederlande', tarn: k ? 'gruen' : 'oliv', saat: 3 + k, leicht: true})));
export const fahrzeuge = (richt = () => 0, licht = () => 0) => {FZORT.forEach(([x, y], k) => FZ.setze(k, {x, y, gier: 180, turm: 73 * richt(k), rohr: 13 * richt(k), licht: licht(k)})); STORT.forEach(([x, y], k) => ST[k].stelle(x, y, 180).block(richt(6 + k)).radar(400 * richt(6 + k)).licht(licht(6 + k)));};      // richt und licht: je Fahrzeug 0 … 1 (0 bis 5 Panzer, 6 und 7 Startfahrzeuge)

// ---------- das Schreiben in der Hand ----------
export const HAND2 = [0.10, -0.62, 1.30], BRIEF0 = V(DE2ORT[0] + 0.12, DE2ORT[1] - 0.94, 1.36), BRIEFQ0 = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)));      // Vorderseite nach rechts (+x), Schrift läuft nach hinten: lesbar für eine Kamera, die nach links blickt
export const halten = (t, los = 0) => DE2.haltung('stillgestanden', null, 0, t, {kopf: [6 * weich(3.0, 3.6, t), 0], armL: {ziel: [HAND2[0], HAND2[1] - 0.05 * los, HAND2[2] + 0.06 * los], d: [0.05, -1, 0.10], v: [0, 0.1, 1], griff: 1 - los, anteil: 1}});
export const briefHand = tt => {const w = weich(0.35, 0.6, tt) * (1 - weich(0.9, 2.2, tt)) + 0.5 * weich(3.3, 3.8, tt); stelleBrief(BRIEF0, BRIEFQ0, {biege: 0.10 * Math.sin(tt * 2.1) + 0.5 * w * Math.sin(tt * 9), wehe: 0.06 + 0.5 * w, t: tt});};

export function hookZeigen(t) {
  JETS.forEach(j => zeige(j, jetsDa(t))); if (zeige(KOND, t > T.jetBrichtAus[0] && t < 4)) KOND.setze(AUS, t, {laenge: 200, breite: 2.0, alter: 2.5, abstand: 6.33, start: 1, ab: T.jetBrichtAus[0] + 0.12, dichte: 0.55, schmal: 0.12, lage: {fenster: 0.10}});
  const da = t < 0.95 || t > 2.9; zeige(RING, da); ringSteht(t); zeige(DE1, da); zeige(DE2, da); DE1.g.position.set(-0.76, 0.02, 0.24); DE1.g.rotation.z = 0; DE1.haltung('stillgestanden', null, 0, t); DE2.g.position.set(...DE2ORT); DE2.g.rotation.z = 0; halten(t, weich(T.schreibenLos - 0.06, T.schreibenLos + 0.05, t)); zeige(brief, da);
  const hinten = t < 0.7 || t > 2.9; zeige(FZ, hinten); for (const s of ST) zeige(s, hinten); fahrzeuge();
  mastlicht(() => WARM.map(c => c * 0.28));}
export function hookSetzen(tt) {
  if (jetsDa(tt)) jetsSetzen(tt); if (tt > -0.9 && tt < 3.4) {SPRITZ.setze(tt, SOG); LAUB.setze(tt, SOGL);}
  const y = mitte(tt).y; if (tt > -0.6 && tt < 3) {bodenboe(0, 0.5, Math.max(-13, y), 9, 0.95 * weich(-0.6, -0.1, tt) * (1 - weich(0.9, 2.6, tt))); bodenboe(1, 0.8, -4, 7, 0.8 * weich(0.32, 0.5, tt) * (1 - weich(0.9, 2.8, tt)));}
  if (tt < T.schreibenLos) briefHand(tt);}

// ---------- Kamera: Blick unter den Flaggen hinauf, reißt mit den Jets herum, fällt auf das Schreiben ----------
const POS = fahrt([[-1.8, {pos: [3.1, -15.4, 1.2]}], [0, {pos: [2.7, -13.9, 1.1]}], [0.7, {pos: [1.3, -12.9, 1.12]}], [1.2, {pos: [1.2, -11.6, 1.2]}], [2.4, {pos: [2.5, -5.6, 1.35]}], [3.75, {pos: [2.10, -0.95, 1.44]}], [4.6, {pos: [1.9, -1.0, 1.44]}]], 0.22);
const BRK = glatt(kurve([[-1.5, 1500], [0, 1500], [0.55, 960], [0.95, 960], [1.6, 2100], [2.3, 3700], [2.8, 3800], [3.45, 1000], [4, 960]]), 0.12), PX = kurve([[0.4, 560], [1.4, 520], [2.35, 500], [2.8, 540]]), PY = kurve([[0.4, 860], [1.4, 920], [2.2, 960], [2.8, 960]]);
const ZENTRUM = t => {const l = fluglage(JB, t, {neigung: 0.4}), f = V(0, 9.5, -1).applyQuaternion(l.q).add(l.p), k = weich(2.3, 2.85, t); return k > 0 ? f.lerp(AUS(t), 0.50 * k) : f;};
const roh = t => {const l = lage({pos: POS(t).pos, ziel: ZENTRUM(t), br: BRK(t), bei: [PX(t), PY(t)]}); return [l.gier > 90 ? l.gier - 360 : l.gier, l.pit];}, GI = glatt(t => roh(t)[0], 0.24), PI_ = glatt(t => roh(t)[1], 0.20);
export function hookKam(t) {const pos = POS(t).pos, br = BRK(t), A = {pos, br, gier: mi(3.0, 1.4, weich(-1.5, 0, t)), pit: mi(17.0, 17.6, weich(-1.5, 0, t)), roll: -1.5}, u1 = ss(-0.06, 0.55, t), u2 = ss(2.86, 3.62, t), Z = lage({pos, ziel: BRIEF0, br, bei: [430, 1000]}), zg = Z.gier - 360;
  const g = mi(mi(A.gier, GI(t), u1), zg, u2), p = mi(mi(A.pit, PI_(t), u1), Z.pit, u2), D = Math.exp(mi(mi(Math.log(15.5), Math.log(ZENTRUM(t).distanceTo(pos)), weich(0.1, 0.5, t)), Math.log(1.42), weich(3.0, 3.5, t)));
  return {pos, br, gier: g, pit: p, roll: mi(-1.5, 0, weich(0, 0.4, t)) - 13 * Math.sin(PI * cl((t - 0.25) / 1.3)) - 7 * Math.sin(PI * cl((t - 2.5) / 1.3)), D, un: mi(mi(5, 1.2, weich(0.1, 0.6, t)) + 5 * weich(1.5, 2.2, t), 8, weich(3.0, 3.6, t)), weit: mi(20, 9, weich(2.9, 3.4, t)), c: [mi(1, 0.6, weich(2.9, 3.4, t)), mi(4, -0.6, weich(2.9, 3.4, t)), 0], nebel: 0.0048};}
