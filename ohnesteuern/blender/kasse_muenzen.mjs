// Münzphysik der Staatskasse (Rapier, einmal vorab): node kasse_muenzen.mjs speicher | rohr
//   speicher = Glaszylinder füllen, zur Ruhe kommen lassen, Boden öffnen, leerlaufen lassen      → pc-out/ohnesteuern/kasse_speicher.bin
//   rohr     = Schelle springt vom Rohr ab, Münzen schießen heraus und bleiben auf dem Platz liegen → pc-out/ohnesteuern/kasse_rohr.bin
// Koordinaten wie in kasse.py (Ursprung = Mitte der Staatskasse auf Höhe des Platzes, x rechts, y zur Stadt, z oben). kasse.py liest beide Dateien.
import RAPIER from '@dimforge/rapier3d-compat'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
const HIER = path.dirname(fileURLToPath(import.meta.url)), LAGER = path.join(HIER, '..', '..', 'pc-out', 'ohnesteuern')
const M = JSON.parse(fs.readFileSync(path.join(HIER, 'kasse_masse.json'), 'utf8'))
await RAPIER.init()
let saat = 7; const zufall = () => { saat = (saat + 0x6D2B79F5) | 0; let t = Math.imul(saat ^ saat >>> 15, 1 | saat); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 }, zw = (a, b) => a + (b - a) * zufall()
const quat = (ax, ay, az, w) => { const l = Math.hypot(ax, ay, az) || 1, s = Math.sin(w / 2) / l; return { x: ax * s, y: ay * s, z: az * s, w: Math.cos(w / 2) } }
const mal = (a, b) => ({ w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z, x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w })
const Z = quat(1, 0, 0, Math.PI / 2)                                   // Rapier-Zylinder stehen in y, unsere Münzen liegen in z
const zufallsdrehung = () => { let q; do q = { x: zw(-1, 1), y: zw(-1, 1), z: zw(-1, 1), w: zw(-1, 1) }; while (Math.hypot(q.x, q.y, q.z, q.w) > 1 || Math.hypot(q.x, q.y, q.z, q.w) < .1); const l = Math.hypot(q.x, q.y, q.z, q.w); return { x: q.x / l, y: q.y / l, z: q.z / l, w: q.w / l } }
function welt(dt) { const w = new RAPIER.World({ x: 0, y: 0, z: -9.81 }); w.timestep = dt; return w }
function muenze(w, p, q, reib = .28, prall = .12) {
  const b = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(...p).setRotation(q).setLinearDamping(.12).setAngularDamping(.25))
  w.createCollider(RAPIER.ColliderDesc.cylinder(M.dicke / 2, M.radius).setRotation(Z).setFriction(reib).setRestitution(prall).setDensity(8), b); return b
}
class Schreiber {                                                      // je Bild und Körper 7 × int16: Ort (1/2048 m), Drehung (1/32767)
  constructor(n) { this.n = n; this.F = [] }
  bild(B, weg) { const a = new Int16Array(this.n * 7); B.forEach((b, i) => { const o = i * 7; if (weg && weg[i]) { a[o + 2] = -32768; a[o + 6] = 32767; return } const p = b.translation(), q = b.rotation(), s = q.w < 0 ? -1 : 1; a[o] = Math.round(p.x * 2048); a[o + 1] = Math.round(p.y * 2048); a[o + 2] = Math.round(p.z * 2048); a[o + 3] = Math.round(q.x * s * 32767); a[o + 4] = Math.round(q.y * s * 32767); a[o + 5] = Math.round(q.z * s * 32767); a[o + 6] = Math.round(q.w * s * 32767) }); this.F.push(Buffer.from(a.buffer)) }
  fertig(name, fps) { const kopf = Buffer.alloc(16); kopf.writeInt32LE(this.F.length, 0); kopf.writeInt32LE(this.n, 4); kopf.writeFloatLE(fps, 8); fs.writeFileSync(path.join(LAGER, name), Buffer.concat([kopf, ...this.F])); console.log(name, this.F.length, 'Bilder', this.n, 'Körper', (this.F.length * this.n * 14 / 1e6).toFixed(1), 'MB') }
}

function speicher(anzahl) {
  const dt = 1 / 120, w = welt(dt), S = M.speicher, fest = d => w.createCollider(d.setFriction(.16).setRestitution(.1)); let q
  const n = 48; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, r = S.r + .3; fest(RAPIER.ColliderDesc.cuboid(.3, S.r * Math.tan(Math.PI / n) + .03, 30).setTranslation(r * Math.cos(a), r * Math.sin(a), 28).setRotation(quat(0, 0, 1, a))) }
  const k = 32; for (let i = 0; i < k; i++) {                          // Trichterboden aus dicken Keilen
    const P = []; for (const j of [i, i + 1]) { const a = j / k * 2 * Math.PI; for (const [r, z] of [[S.loch, S.z1], [S.r + .25, S.z0 + .25 * (S.z0 - S.z1) / (S.r - S.loch)], [S.loch, S.z1 - .5], [S.r + .25, S.z1 - .5]]) P.push(r * Math.cos(a), r * Math.sin(a), z) }
    fest(RAPIER.ColliderDesc.convexHull(new Float32Array(P)))
  }
  const pf = fest(RAPIER.ColliderDesc.cylinder(.25, S.loch + .05).setRotation(Z).setTranslation(0, 0, S.z1 - .25)), B = []
  const d = 2 * M.radius * 1.02; let z = S.z0 + .4; const kegel = Math.round(anzahl * .045)
  while (B.length < anzahl - kegel) { for (let x = -S.r; x < S.r; x += d) for (let y = -S.r; y < S.r; y += d) { const xx = x + zw(0, .02), yy = y + zw(0, .02); if (Math.hypot(xx, yy) < S.r - M.radius - .02 && B.length < anzahl - kegel) B.push(muenze(w, [xx, yy, z], zufallsdrehung())) } z += d }
  z += 1; for (let i = 0; i < kegel; i++) { const a = i * 2.4; B.push(muenze(w, [.55 * Math.sqrt(i % 5 / 5) * Math.cos(a) * 1.3, .55 * Math.sqrt(i % 5 / 5) * Math.sin(a) * 1.3, z + Math.floor(i / 5) * d * 1.1], zufallsdrehung())) }
  let t0 = Date.now(); const hoch = () => { const h = B.map(b => b.translation().z).sort((a, b) => a - b); return [h[Math.floor(h.length * .5)], h[Math.floor(h.length * .98)], h[h.length - 1]].map(v => v.toFixed(2)) }
  const voll = path.join(LAGER, `kasse_voll_${anzahl}_${M.radius}.json`)       // gefüllter Zustand, damit man am Leeren feilen kann
  if (fs.existsSync(voll)) JSON.parse(fs.readFileSync(voll)).forEach((v, i) => { B[i].setTranslation({ x: v[0], y: v[1], z: v[2] }, false); B[i].setRotation({ x: v[3], y: v[4], z: v[5], w: v[6] }, false) })
  else {
    for (let i = 0; i < 1100; i++) { w.step(); if (i % 120 == 119) { const v = B.reduce((s, b) => s + Math.hypot(b.linvel().x, b.linvel().y, b.linvel().z), 0) / B.length; console.log('Füllen', ((i + 1) * dt).toFixed(1), 's', hoch(), 'v', v.toFixed(3), ((Date.now() - t0) / 120).toFixed(0), 'ms je Schritt'); t0 = Date.now(); if (i > 500 && v < .006) break } }
    fs.writeFileSync(voll, JSON.stringify(B.map(b => { const p = b.translation(), q = b.rotation(); return [p.x, p.y, p.z, q.x, q.y, q.z, q.w] })))
  }
  // Boden auf: Die Münzen laufen durch das Loch in der Mitte ab. Eine sanfte Kraft nach innen räumt am Schluss den Rand; acht Münzen bleiben davon ausgenommen und trudeln am Boden aus
  const aus = new Schreiber(B.length), weg = new Uint8Array(B.length); aus.bild(B, weg); w.removeCollider(pf, true); B.forEach(b => b.collider(0).setFriction(.10)); let rest = B.length, letzte = null, stoss = 0, ende = 0
  for (let i = 1; i < 120 * 40; i++) {
    const t = i * dt; w.step(); if (i % 120 == 0) { console.log('Leeren', t.toFixed(1), 's', 'übrig', rest, ((Date.now() - t0) / 120).toFixed(0), 'ms'); t0 = Date.now() }
    let da = 0; B.forEach((b, j) => { if (weg[j]) return; const p = b.translation(); if (p.z < S.z1 - .9 || (rest > S.tief && Math.hypot(p.x, p.y, p.z - S.z1 - .1) < S.schlund)) {       // tief im Haufen verschwinden die Münzen schon vor dem Loch, sonst verkeilen sie sich zu einer Kuppel
      weg[j] = 1; b.setTranslation({ x: 40 + j, y: 0, z: -50 }, false); b.setEnabled(false); return } da++ }); rest = da
    if (i % 6 == 0 && rest > 150) B.forEach((b, j) => { if (weg[j]) return; const p = b.translation(), dz = p.z - S.z1, l = Math.hypot(p.x, p.y, dz); if (l < S.ruettel) { const v = b.linvel(); b.setLinvel({ x: v.x - p.x / l * .35 + zw(-.4, .4), y: v.y - p.y / l * .35 + zw(-.4, .4), z: v.z - .45 + zw(-.3, .3) }, true) } })
    if (rest < S.kraft) {                                            // Rand räumen
      if (!letzte && rest < 340) {                                     // sechs Münzen am Rand bleiben zurück …
        const W = B.map((b, j) => { const p = b.translation(); return [j, Math.hypot(p.x, p.y), Math.atan2(p.y, p.x), p.z] }).filter(v => !weg[v[0]] && v[1] > S.loch + .5).sort((a, b) => b[1] - a[1]), wahl = []; for (const v of W) if (wahl.length < S.letzte && wahl.every(u => Math.abs(((u[2] - v[2] + 9.4248) % 6.2832) - 3.1416) > .55)) wahl.push(v)
        letzte = new Set(wahl.map(v => v[0])); console.log('zurück bleiben', letzte.size, 'bei', t.toFixed(2))
      }
      if (letzte && !stoss && rest < 48) { stoss = t; B.forEach((b, j) => { if (letzte.has(j)) { b.setBodyType(RAPIER.RigidBodyType.Fixed, true); b.collider(0).setCollisionGroups(2 << 16 | 2) } else if (!weg[j]) b.collider(0).setFriction(.02) }); console.log('Kreisel ab', t.toFixed(2)) }        // … und kreiseln am Schluss aus: Das rechnet kasse.py (kreisel), hier bleiben sie einfach liegen
      if (letzte) B.forEach((b, j) => { if (weg[j]) return; const p = b.translation(), r = Math.hypot(p.x, p.y) || 1, v = b.linvel(); if (letzte.has(j)) { if (r > S.loch - .1) { const k = (1.35 + 14 * Math.max(-.3, Math.min(.5, 2.15 - r))) * dt; b.setLinvel({ x: v.x + p.x / r * k, y: v.y + p.y / r * k, z: v.z }, true) } return }
        if (stoss && r > .9) { const vr = Math.max(-(v.x * p.x + v.y * p.y) / r, Math.min(3.4, .5 + (t - stoss) * 7)); b.setLinvel({ x: -p.x / r * vr, y: -p.y / r * vr, z: v.z }, true) } })
      const st = Math.min(1, (S.kraft - rest) / S.kraft * 1.6) * S.sog
      B.forEach((b, j) => { if (weg[j] || (letzte && letzte.has(j))) return; const p = b.translation(), r = Math.hypot(p.x, p.y) || 1, v = b.linvel(); if (r > .3) b.setLinvel({ x: v.x - p.x / r * st * dt, y: v.y - p.y / r * st * dt, z: v.z }, true) })
    }
    if (i % (120 / M.fps) == 0) aus.bild(B, weg)
    if (stoss && !ende && B.every((b, j) => weg[j] || (b.translation().z < S.z1 - .15) || letzte.has(j))) { ende = t; console.log('leer bis auf die letzten bei', t.toFixed(2)) }
    if (ende && t > ende + 3.4 || stoss && t > stoss + 6) break
  }
  aus.fertig('kasse_speicher.bin', M.fps); fs.writeFileSync(path.join(LAGER, 'kasse_speicher.json'), JSON.stringify({ leer: ende, stoss, letzte: [...letzte] }))
}
// ---------- Rohrbruch: Schelle ab, Münzen heraus ----------
function rohr() {
  saat = 21; const dt = 1 / 200, w = welt(dt), S = M.rohr, C = [], fest = (d, r = .5) => w.createCollider(d.setFriction(r).setRestitution(.3))
  const ALLES = 0xffff, BODEN = 1, ROHR = 2, FREI = 4, NEU = 8, gr = (ich, mit) => (ich << 16) | mit
  fest(RAPIER.ColliderDesc.cuboid(30, 30, .5).setTranslation(0, 0, -.492), .55).setCollisionGroups(gr(BODEN, ALLES))
  const zyl = (r, z0, z1, x = 0, y = 0) => fest(RAPIER.ColliderDesc.cylinder((z1 - z0) / 2, r).setRotation(Z).setTranslation(x, y, (z0 + z1) / 2)).setCollisionGroups(gr(BODEN, ALLES))
  for (const [r, z] of [[4.30, .15], [3.98, .30], [3.66, .45], [3.52, 2.2]]) zyl(r, 0, z)
  for (const [x, y] of S.laternen) zyl(.2, 0, 3, x, y)
  zyl(.62, 0, .14, 0, S.ye); zyl(S.r, 0, S.z, 0, S.ye)
  const kiste = (hx, hy, hz, x, y, z, a = 0) => fest(RAPIER.ColliderDesc.cuboid(hx, hy, hz).setTranslation(x, y, z).setRotation(quat(0, 0, 1, a))).setCollisionGroups(gr(BODEN, ALLES))
  for (const [y, b] of S.sockel) kiste(.36, b / 2, .42, 0, y, .42)
  { const [x, y, b, a] = S.schild; kiste(b / 2, .06, .72, x, y, .72, a * Math.PI / 180) }
  const L = (y0, y1, r) => fest(RAPIER.ColliderDesc.cylinder((y1 - y0) / 2, r).setTranslation(0, (y0 + y1) / 2, S.z)).setCollisionGroups(gr(ROHR, FREI)), g = S.spalt / 2
  L(S.yw, S.yb - g, S.r); L(S.yb + g, S.ye, S.r); L(S.yb - g - .07, S.yb - g, .48); L(S.yb + g, S.yb + g + .07, .48)
  const B = []
  // zwei Halbschalen der Schelle (Körper mit Ursprung in der Rohrachse), sechs Schrauben
  for (const q of [-1, 1]) {
    const b = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, S.yb, S.z).setLinearDamping(.1).setAngularDamping(.9))
    for (let i = 0; i < 6; i++) { const a = (-75 + i * 30) / 180 * Math.PI, r = .525; w.createCollider(RAPIER.ColliderDesc.cuboid(.03, .23, .14).setTranslation(q * r * Math.cos(a), 0, r * Math.sin(a)).setRotation(quat(0, 1, 0, q > 0 ? -a : a)).setDensity(7).setFriction(.45).setRestitution(.22).setCollisionGroups(gr(NEU, BODEN)), b) }
    for (const v of [-1, 1]) w.createCollider(RAPIER.ColliderDesc.cuboid(.035, .23, .10).setTranslation(q * .05, 0, v * .62).setDensity(7).setFriction(.45).setRestitution(.22).setCollisionGroups(gr(NEU, BODEN)), b)
    b.setLinvel(q < 0 ? { x: -3.6, y: -.5, z: 5.2 } : { x: 2.4, y: .5, z: 2.6 }, true); b.setAngvel(q < 0 ? { x: 2.2, y: -5.5, z: 1.6 } : { x: -1.2, y: 3.6, z: -1. }, true); B.push({ b, t: 0 })
  }
  for (let i = 0; i < 6; i++) { const oben = i < 4, b = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, S.yb + (i % 2 ? .13 : -.13), S.z + (oben ? .62 : -.62)).setRotation(quat(0, 0, 1, Math.PI / 2)).setLinearDamping(.1).setAngularDamping(1.2)); w.createCollider(RAPIER.ColliderDesc.cuboid(.035, .09, .035).setDensity(7).setFriction(.5).setRestitution(.3).setCollisionGroups(gr(NEU, BODEN)), b); b.setLinvel({ x: zw(-2.6, 1.6), y: zw(-1.5, 1.5), z: oben ? zw(3, 5.5) : .5 }, true); b.setAngvel({ x: zw(-15, 15), y: zw(-15, 15), z: zw(-9, 9) }, true); B.push({ b, t: 0 }) }
  // Münzen: stehen quer im Rohr und schießen durch den Spalt, erst kräftig, dann immer matter
  const n = S.anzahl
  for (let i = 0; i < n; i++) {
    const u = i / n, t = .03 + 1.55 * Math.pow(u, 1.45), kraft = 1 - .62 * u, w0 = zw(-82, 40) * (1 - .15 * u) / 180 * Math.PI, v = kraft * zw(4.6, 7.4)      // Winkel zur Senkrechten, negativ = links
    const b = muenze(w, [Math.sin(w0) * .12, S.yb + zw(-.05, .05), S.z + Math.cos(w0) * .12], mal(quat(1, 0, 0, Math.PI / 2 + zw(-.12, .12)), quat(0, 0, 1, zw(0, 6))), .42, .34); b.collider(0).setCollisionGroups(gr(NEU, BODEN)); b.setEnabled(false)
    B.push({ b, t, v: { x: Math.sin(w0) * v, y: zw(-.55, 1.35), z: Math.cos(w0) * v + .4 }, w: { x: zw(-5, 5), y: zw(-9, 9), z: zw(-5, 5) } })
  }
  const aus = new Schreiber(B.length), weg = new Uint8Array(B.length); B.forEach((k, i) => weg[i] = k.t > 0 ? 1 : 0); aus.bild(B.map(k => k.b), weg)
  for (let i = 1; i <= S.dauer / dt; i++) {
    const t = i * dt; B.forEach((k, j) => {
      if (k.t > 0 && weg[j] && t >= k.t) { weg[j] = 0; k.b.setEnabled(true); k.b.setLinvel(k.v, true); k.b.setAngvel(k.w, true) }
      if (!k.scharf && t > k.t + (k.v ? .22 : .20)) { k.scharf = 1; for (let c = 0; c < k.b.numColliders(); c++) k.b.collider(c).setCollisionGroups(gr(FREI, BODEN | ROHR | FREI)) }
      if (k.v && t > k.t + .9) {                                          // rollende Münzen bremsen, neigen sich und trudeln aus
        const p = k.b.translation(), v = k.b.linvel(), w_ = k.b.angvel(), e = t - k.t - .9, r = k.b.rotation(), nx = 2 * (r.x * r.z + r.w * r.y), ny = 2 * (r.y * r.z - r.w * r.x), nz = 1 - 2 * (r.x * r.x + r.y * r.y)
        if (p.z < .3 && Math.abs(nz) < .6) { const l = Math.hypot(nx, ny) || 1, s = (Math.abs(nz) > .12 ? Math.sign(nz) : j % 2 ? 1 : -1) * (12 + 26 * Math.max(0, 1 - Math.hypot(v.x, v.y) / 3)) * dt; k.b.setAngvel({ x: w_.x + ny / l * s, y: w_.y - nx / l * s, z: w_.z * (1 - 1.2 * dt) }, true) }
        k.b.setLinearDamping(.12 + Math.min(1.3, e * .9))
      }
      if (t > S.dauer - 1.1) { const q = 1 + (t - S.dauer + 1.1) * 9; k.b.setLinearDamping(1.2 * q); k.b.setAngularDamping(1.5 * q) }        // läuft weich zur Ruhe aus
    }); w.step(); if (i % Math.round(1 / S.fps / dt) == 0) aus.bild(B.map(k => k.b), weg)
  }
  const P = B.map(k => k.b.translation()), V = B.map(k => { const v = k.b.linvel(); return Math.hypot(v.x, v.y, v.z) }); console.log('am weitesten: x', Math.min(...P.map(p => p.x)).toFixed(1), Math.max(...P.map(p => p.x)).toFixed(1), 'y', Math.min(...P.map(p => p.y)).toFixed(1), Math.max(...P.map(p => p.y)).toFixed(1), 'z', Math.min(...P.map(p => p.z)).toFixed(3), Math.max(...P.map(p => p.z)).toFixed(2), 'Tempo am Ende', Math.max(...V).toFixed(3))
  P.forEach((p, i) => { if (p.x < -9.5 || p.x > 9 || p.y < 1 || p.y > 10.3 || p.z > .6 || p.z < 0 || (p.z > .12 && i > 7)) console.log('  auffällig', i, p.x.toFixed(2), p.y.toFixed(2), p.z.toFixed(2)) })
  aus.fertig('kasse_rohr.bin', S.fps)
}
const [, , was, x] = process.argv
if (was == 'speicher') speicher(M.speicher.anzahl)
if (was == 'rohr') rohr()
