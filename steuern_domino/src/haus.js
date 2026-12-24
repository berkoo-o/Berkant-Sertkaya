// Baukasten: ein Haus aus Bauklötzen als reine Daten (läuft in Node für die Physik und im Browser fürs Bild). Maße in Metern, z nach oben, Zellkoordinaten.
//   const h = new Haus('theater');
//   k = h.stein('box', [b, t, h], [x, y, z], {farbe, mat, g, …})        ein Klotz = ein Körper der Physik; z ist die UNTERkante (bequem zum Stapeln), x/y die Mitte
//   h.deko(k, 'box', [b, t, h], [x, y, z], {…})                          Zierteil, fest mit Klotz k verbunden (Lage in Zellkoordinaten im heilen Zustand, z = Unterkante)
//   h.schild(k, {text | bild}, [breite, höhe], [x, y, z], {…})           beschriftete Fläche (z = Mitte), Blick nach −y, mit dreh drehbar
//   k = h.verbund([[form, maß, ort, opt], …], {g})                       mehrere Formen als EIN Körper (z. B. Fensterrahmen mit Scheibe, Giebel)
// Formen: box · zyl (Maß [Durchmesser, Durchmesser, Höhe], stehend) · kugel · kegel · prisma (Satteldach-Klotz, First längs x) · keil (steigt nach +y an) · bogen (Torbogen-Klotz, Öffnung nach unten, längs x) · halb (Halbzylinder, runde Seite oben, längs x)
// opt: farbe '#hex' · mat 'lack' | 'holz' | 'matt' | 'glas' | 'metall' | 'licht' · dreh [rx, ry, rz] (Bogenmaß, um die Mitte) · rund (Kantenradius in m, sonst .035) · g Gruppe · fest true (bewegt sich nie) · leicht (Dichte, sonst 1)
//      zug {v: [x, y, z], dauer: s} roter Stein wird herausgezogen (beschleunigt auf v, dann frei)
//      t0 (Sekunde, ab der der Klotz frei ist; sonst durch h.frei bestimmt) · v [x, y, z] und w [x, y, z] Anfangstempo beim Loslassen · reib (Reibung, .55) · prall (.12)
import * as THREE from 'three';
const Q = (r) => new THREE.Quaternion().setFromEuler(new THREE.Euler(r[0], r[1], r[2], 'XYZ'));
export const MAT = {lack: [0.42, 0, 0.35], holz: [0.55, 0, 1], matt: [0.85, 0, 0.25], glas: [0.08, 0.15, 0], metall: [0.34, 0.55, 0], licht: [0.6, 0, 0], stein: [0.8, 0, 0.6]};      // [Rauheit, Metall, Maserung]
export class Haus {
  constructor(name) {this.name = name; this.K = []; this.S = []; this.T = []; this.frei = () => 0; this.kipp = []; this.boden = [];}
  _sicht(k, form, s, p, o) {const b = this.K[k], q = Q(o.dreh || [0, 0, 0]), c = new THREE.Vector3(p[0], p[1], p[2] + s[2] / 2), bi = new THREE.Quaternion(...b.q).invert(); c.sub(new THREE.Vector3(...b.p)).applyQuaternion(bi); q.premultiply(bi);
    const m = MAT[o.mat || 'lack']; this.S.push({k, form, s, p: c.toArray(), q: q.toArray(), farbe: o.farbe || '#e9e2d3', m: [o.rauh ?? m[0], o.metall ?? m[1], o.maser ?? m[2]], glut: o.mat === 'licht' ? (o.glut ?? 1.6) : (o.glut || 0), glas: o.mat === 'glas', rund: o.rund ?? 0.035, o}); return this.S.length - 1;}
  _koerper(p, q, koll, o) {this.K.push({p, q, koll, g: o.g || '', fest: !!o.fest, t0: o.t0, v: o.v, w: o.w, zug: o.zug, leicht: o.leicht || 1, reib: o.reib ?? 0.55, prall: o.prall ?? 0.12}); return this.K.length - 1;}
  stein(form, s, p, o = {}) {const c = [p[0], p[1], p[2] + s[2] / 2], q = Q(o.dreh || [0, 0, 0]).toArray(); const k = this._koerper(c, q, [{form, s, p: [0, 0, 0], q: [0, 0, 0, 1]}], o); this._sicht(k, form, s, p, o); return k;}
  verbund(teile, o = {}) {let m = new THREE.Vector3(), vol = 0; for (const [f, s, p, a = {}] of teile) {if (a.luft) continue; const v = s[0] * s[1] * s[2]; m.addScaledVector(new THREE.Vector3(p[0], p[1], p[2] + s[2] / 2), v); vol += v;} m.divideScalar(vol);
    const koll = teile.filter(t => !(t[3] || {}).luft).map(([form, s, p, a = {}]) => ({form, s, p: [p[0] - m.x, p[1] - m.y, p[2] + s[2] / 2 - m.z], q: Q(a.dreh || [0, 0, 0]).toArray()}));      // luft: true = nur zum Ansehen, stößt nirgends an
    const k = this._koerper(m.toArray(), [0, 0, 0, 1], koll, o); for (const [f, s, p, a = {}] of teile) this._sicht(k, f, s, p, {...o, ...a}); return k;}
  deko(k, form, s, p, o = {}) {return this._sicht(k, form, s, p, o);}
  schild(k, was, s, p, o = {}) {const b = this.K[k], bi = new THREE.Quaternion(...b.q).invert(), q = Q(o.dreh || [0, 0, 0]).premultiply(bi), c = new THREE.Vector3(...p).sub(new THREE.Vector3(...b.p)).applyQuaternion(bi); this.T.push({k, was, s, p: c.toArray(), q: q.toArray(), o});}
  // Eine ganze Wand kippt als starre Fläche um ihre Fußkante und zerfällt beim Aufschlag: gruppe = Gruppenname(n), achse = Punkt auf der Drehachse, um = Drehachse (Einheitsvektor), t0 = Beginn, w0 = Anfangstempo (rad/s), bis = Winkel beim Aufschlag (rad)
  kippen(gruppe, achse, um, {t0 = 0, w0 = 0.35, bis = Math.PI / 2, hoehe = 8} = {}) {this.kipp.push({gruppe: [].concat(gruppe), achse, um, t0, w0, bis, hoehe});}
}
