// Einstürze vorab mit Rapier rechnen: node steuern_domino/rechnen.mjs <haus> [sekunden]  → daten/<haus>.bin (Lagen aller bewegten Klötze, 50 Bilder/s) und daten/<haus>.json (Kopf, Aufschläge E/W für den Ton)
process.removeAllListeners("warning"); import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath, pathToFileURL} from 'node:url'; import * as THREE from 'three'; import RAPIER from '@dimforge/rapier3d-compat'; import {stoss} from './src/formen.js'; import {endlage, DI, BR, HO} from './src/domino.js'; import {PLATZ} from './src/plan.js';
const D = path.dirname(fileURLToPath(import.meta.url)), [, , name, dauerA] = process.argv, FPS = 50, SUB = 4;
const {bauen} = await import(pathToFileURL(`${D}/src/g_${name}.js`).href); const h = bauen(), DAUER = +(dauerA || h.dauer || 8), NB = Math.round(DAUER * FPS) + 1; const t00 = Date.now();
await RAPIER.init(); const W = new RAPIER.World({x: 0, y: 0, z: -9.81 * (h.schwer || 1)}); W.timestep = 1 / (FPS * SUB); W.integrationParameters.numSolverIterations = 8;
const fest = (b, t, hh, x, y, z) => W.createCollider(RAPIER.ColliderDesc.cuboid(b / 2, t / 2, hh / 2).setTranslation(x, y, z).setFriction(0.7).setRestitution(0.1));
fest(200, 200, 2, 0, 0, -1 + (h.tief || 0));                                                      // Boden, Oberkante z = 0
for (const [s, p] of h.boden) fest(...s, p[0], p[1], p[2] + s[2] / 2);          // Hindernisse, die nicht zum Haus gehören (Autos, Bäume …)
if (PLATZ[name]) {const [cx, cy] = PLATZ[name]; for (const {p, q} of endlage(s => Math.abs(s.x - cx) < 16 && s.y - cy > -14 && s.y - cy < 14)) W.createCollider(RAPIER.ColliderDesc.cuboid(DI / 2, BR / 2, HO / 2).setTranslation(p.x - cx, p.y - cy, p.z).setRotation(q).setFriction(0.6));}      // liegende Dominosteine
const V3 = a => ({x: a[0], y: a[1], z: a[2]}), Q4 = a => ({x: a[0], y: a[1], z: a[2], w: a[3]});
const K = h.K.map((k, i) => {const b = W.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(...k.p).setRotation(Q4(k.q)).setLinearDamping(h.luft ?? 0.05).setAngularDamping(h.dreh ?? 0.25).setCcdEnabled(true));
  for (const c of k.koll) for (const s of stoss(c.form, c.s)) {const d = s.art === 'quader' ? RAPIER.ColliderDesc.cuboid(...s.h) : s.art === 'zylinder' ? RAPIER.ColliderDesc.cylinder(s.h, s.r) : s.art === 'kugel' ? RAPIER.ColliderDesc.ball(s.r) : RAPIER.ColliderDesc.convexHull(new Float32Array(s.P.flat()));
    const q = new THREE.Quaternion(...c.q), p = new THREE.Vector3(...(s.p || [0, 0, 0])).applyQuaternion(q).add(new THREE.Vector3(...c.p)); if (s.art === 'zylinder') q.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2));      // Zylinder steht in Rapier längs y
    d.setTranslation(p.x, p.y, p.z).setRotation({x: q.x, y: q.y, z: q.z, w: q.w}).setDensity(k.leicht).setFriction(k.reib).setRestitution(k.prall); W.createCollider(d, b);}
  return {b, k, t0: k.fest ? Infinity : k.t0 ?? h.frei(k, i), los: false};});
// kippende Wände: Pendelgleichung einer Platte um ihre Fußkante, bis zum Aufschlag starr, dann frei mit dem Tempo des Augenblicks
const KI = h.kipp.map(c => {const T = [0], w = [c.w0]; const dt = W.timestep, th = [0]; while (th[th.length - 1] < c.bis) {const a = th[th.length - 1], om = w[w.length - 1] + 1.5 * 9.81 * (h.schwer || 1) / c.hoehe * Math.sin(a) * dt; w.push(om); th.push(a + om * dt);} const S = new Set(); h.K.forEach((k, i) => c.gruppe.includes(k.g) && S.add(i)); return {...c, th, w, S, t1: c.t0 + (th.length - 1) * dt, achse: new THREE.Vector3(...c.achse), um: new THREE.Vector3(...c.um).normalize()};});
for (const c of KI) for (const i of c.S) K[i].t0 = Infinity;
const X = new Float32Array(NB * K.length * 7), schreib = f => K.forEach(({b}, i) => {const p = b.translation(), q = b.rotation(); X.set([p.x, p.y, p.z, q.x, q.y, q.z, q.w], (f * K.length + i) * 7);}); schreib(0);
const E = [0], WW = [0]; let alt = K.map(() => 0);
for (let f = 1; f < NB; f++) {for (let s = 0; s < SUB; s++) {const t = (f - 1 + s / SUB) / FPS;
    for (const c of K) if (!c.los && t >= c.t0) {const z = c.k.zug;      // zug: der Stein wird erst mit fester Kraft herausgezogen (nichts hält ihn auf) und fliegt dann frei weiter
      if (z && t < c.t0 + z.dauer) {const u = t - c.t0 + W.timestep, s = u * u / (2 * z.dauer); if (!c.kin) {c.kin = true; c.b.setBodyType(RAPIER.RigidBodyType.KinematicPositionBased, true);} c.b.setNextKinematicTranslation({x: c.k.p[0] + z.v[0] * s, y: c.k.p[1] + z.v[1] * s, z: c.k.p[2] + z.v[2] * s}); continue;}
      c.los = true; if (z) c.k.v = z.v; c.b.setBodyType(RAPIER.RigidBodyType.Dynamic, true); if (c.k.v) c.b.setLinvel(V3(c.k.v), true); if (c.k.w) c.b.setAngvel(V3(c.k.w), true);}
    for (const c of KI) {if (t < c.t0 || c.fertig) continue; const n = Math.min(c.th.length - 1, Math.round((t - c.t0) / W.timestep) + 1), q = new THREE.Quaternion().setFromAxisAngle(c.um, c.th[n]), ende = n >= c.th.length - 1; c.fertig = ende;
      for (const i of c.S) {const {b, k} = K[i], r = new THREE.Vector3(...k.p).sub(c.achse).applyQuaternion(q), p = r.clone().add(c.achse), o = q.clone().multiply(new THREE.Quaternion(...k.q));
        if (!K[i].kin) {K[i].kin = true; b.setBodyType(RAPIER.RigidBodyType.KinematicPositionBased, true);} b.setNextKinematicTranslation(p); b.setNextKinematicRotation(o);
        if (ende) {b.setBodyType(RAPIER.RigidBodyType.Dynamic, true); b.setTranslation(p, true); b.setRotation(o, true); const om = c.um.clone().multiplyScalar(c.w[n]); b.setLinvel(om.clone().cross(r), true); b.setAngvel(om, true); K[i].los = true;}}}
    W.step();}
  schreib(f); let e = 0, w = 0; K.forEach(({b}, i) => {const v = b.linvel(), a = Math.hypot(v.x, v.y, v.z), d = alt[i] - a; if (d > 1) e += d * d; if (a > 0.3) w += a; alt[i] = a;}); E.push(+e.toFixed(1)); WW.push(+w.toFixed(1));}
// nur bewegte Klötze speichern
const bew = K.map((_, i) => i).filter(i => {for (let f = 1; f < NB; f++) {const a = i * 7, b = (f * K.length + i) * 7; if (Math.abs(X[a] - X[b]) + Math.abs(X[a + 1] - X[b + 1]) + Math.abs(X[a + 2] - X[b + 2]) > 0.004 || Math.abs(X[a + 3] - X[b + 3]) + Math.abs(X[a + 4] - X[b + 4]) + Math.abs(X[a + 5] - X[b + 5]) > 0.004) return true;} return false;});
const O = new Int16Array(NB * bew.length * 7); let raus = 0; for (let f = 0; f < NB; f++) bew.forEach((i, j) => {const a = (f * K.length + i) * 7, o = (f * bew.length + j) * 7; for (let c = 0; c < 7; c++) O[o + c] = Math.max(-32767, Math.min(32767, Math.round(X[a + c] * (c < 3 ? 800 : 32767))));});
bew.forEach(i => {const a = ((NB - 1) * K.length + i) * 7; if (Math.abs(X[a]) > 13 || X[a + 1] < -11 || X[a + 1] > 16 || X[a + 2] < -0.5 + (h.tief || 0)) raus++;});
fs.writeFileSync(`${D}/daten/${name}.bin`, Buffer.from(O.buffer)); fs.writeFileSync(`${D}/daten/${name}.json`, JSON.stringify({haus: name, bilder: NB, fps: FPS, klotz: K.length, bew, E, W: WW}));
const top = E.map((e, i) => [e, i / FPS]).sort((a, b) => b[0] - a[0]).filter((q, i, A) => !A.slice(0, i).some(r => Math.abs(r[1] - q[1]) < 0.15)).slice(0, 6).map(([e, t]) => `${t.toFixed(2)}s:${e | 0}`).join(' ');
console.log(`${name}: ${K.length} Klötze, ${bew.length} bewegt, ${raus} weit draußen, Rest-Tempo am Ende ${WW[NB - 1]}, stärkste Aufschläge ${top}, ${(O.byteLength / 1e6).toFixed(1)} MB, ${((Date.now() - t00) / 1000).toFixed(1)} s`);
