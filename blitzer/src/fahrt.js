// „Blitzer“ (09.12.2026): Fahrt im Cockpit-Look zur blauen Stunde, erzählt zu Toms Stimme (voice/words.json, Take 1).
// Ablauf: Hook (das Handy warnt, die Säule blitzt rot), 4.756 feste Blitzer, dazu Messstativ und Blitzer-Anhänger, die nacheinander blitzen.
// „Für die Städte lohnt sich das“: Münzen steigen aus den Geräten auf und fliegen als Strom die Straße hinunter (Hamburg, Berlin, dichter beim Bielefelder Berg).
// Bußgelder an der zweiten Säule hinter dem zweiten Tempo-50-Schild: das HUD zeigt 60, 65 und 74 km/h, jede Stufe blitzt und wirft mehr Münzen aus (3, 5, 12).
// Blitzer-App: das Handy zeigt 75 € und 1 Punkt. Allgemeiner Haushalt, Frage A/B, schlichtes 2D-Outro. Rot nur am Blitz und an den Ringen der Tempo-50-Schilder.
// Parameter: ?t=<Sekunde> zeigt ein Standbild, &fps= für den Render (preview.mjs nutzt window.TOTAL und window.renderFrame).
import {base, THREE, PI} from './c_base.js';
import {buildBlitzer} from './c_blitzer.js';
import {buildHouses} from './c_houses.js';
import {buildStreet} from './c_street.js';
import {buildCockpit} from './c_cockpit.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, W = 1080, H = 1920;
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const sm = u => u * u * (3 - 2 * u), eo = u => 1 - Math.pow(1 - u, 3);
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * R();
const OUT0 = 75.3, END_V = 78.3;

// ------------------------------------------------------------------ Szene
const B = await base(); const {scene, cam, ctx} = B, {std, add, rbox, canvasTex, glowSprite} = ctx;
buildHouses(ctx);
const S = buildStreet(ctx);
const C = buildCockpit(ctx);
const BL = buildBlitzer(ctx, {flash: 0});

// ------------------------------------------------------------------ Fahrt: Geschwindigkeit (m/s) über der Stimm-Zeit, daraus die Position der Kamera (Fahrersitz) auf der Straße
const SPK = [[0, 3.0], [2.6, 3.0], [4.6, 1.4], [10.4, 1.4], [13.0, 2.8], [29.8, 2.8], [33.5, 3.3], [39.6, 3.3], [46.8, 2.6], [64, 2.6], [72, 1.0], [END_V + 2, 0.6]];
const speedAt = v => {if (v <= SPK[0][0]) return SPK[0][1]; for (let i = 0; i < SPK.length - 1; i++) {const [a, sa] = SPK[i], [b, sb] = SPK[i + 1]; if (v <= b) return lerp(sa, sb, sm(seg(v, a, b)));} return SPK[SPK.length - 1][1];};
const DT = 0.01, ZT = []; {let z = 4; for (let i = 0; i <= (END_V + 1.5) / DT; i++) {ZT.push(z); z -= speedAt(i * DT) * DT;}}
const camZ = v => {if (v <= 0) return ZT[0] - SPK[0][1] * v; const f = Math.min(v, END_V + 1.4) / DT, i = Math.floor(f); return lerp(ZT[i], ZT[i + 1], f - i);};
const tAtZ = z => {for (let i = 0; i < ZT.length; i++) if (ZT[i] <= z) return i * DT; return END_V;};
function camAt(v) {const z = camZ(v), y = 1.22 + 0.004 * Math.sin(v * 7.3) + 0.003 * Math.sin(v * 11.7 + 1);
  cam.position.set(1.38, y, z); cam.lookAt(1.1, 0.95 + 0.002 * Math.sin(v * 5.1), z - 30); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ weitere Blitzer: zweite Säule (Bußgelder), zweites Tempo-50-Schild, Messstativ, Blitzer-Anhänger
const P2Z = Math.round((camZ(39.6) - 15) * 10) / 10;   // beim dritten Blitz 15 m vor der Kamera
function clonePillar(x, z, ry) {const P = BL.pillar.clone(true); P.position.set(x, 0.14, z); P.rotation.y = ry; scene.add(P); let lensM, glow, L, lens;
  P.traverse(o => {if (o.isMesh && o.material === BL.lens.material) {o.material = o.material.clone(); lensM = o.material; lens = o;} if (o.isSprite) {o.material = o.material.clone(); glow = o;} if (o.isPointLight) L = o;});
  return {P, lens, set(v) {lensM.emissiveIntensity = 0.25 + v * 7; glow.material.opacity = v; glow.scale.setScalar(0.5 + v * 0.75); L.intensity = v * 14;}};}
const P2 = clonePillar(4.6, P2Z, -0.3); P2.set(0);
{const s2 = BL.sign.clone(true); s2.position.set(4.1, 0.14, P2Z + 12.6); scene.add(s2);}
const MD = std(0x2b2f36, {roughness: 0.42, metalness: 0.3}), MG = std(0x8d929b, {metalness: 0.6, roughness: 0.35}), MB = std(0x15171b, {roughness: 0.55}), MW = std(0xd9dce2, {roughness: 0.5});
const glassM = new THREE.MeshStandardMaterial({color: 0x10151f, roughness: 0.08, metalness: 0.6});
const winM = new THREE.MeshBasicMaterial({map: canvasTex(64, 64, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#4a5a78'); gr.addColorStop(0.45, '#1a2232'); gr.addColorStop(0.6, '#2a3448'); gr.addColorStop(1, '#0e121a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);})});
const rod = (par, a, b, r, m) => {const d = b.clone().sub(a), o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 10), m); o.position.copy(a).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); o.castShadow = true; par.add(o); return o;};
function redLens(par, w, h, x, y, z) {const m = new THREE.MeshStandardMaterial({color: 0x2a0d10, roughness: 0.15, emissive: 0xE01E2B, emissiveIntensity: 0.06}); add(par, rbox(w, h, 0.02, 0.02), m, x, y, z, false);
  const g = glowSprite('255,30,45', 1.6, 1); g.position.set(x, y, z + 0.08); g.material.opacity = 0; par.add(g);
  return {m, g, set(v) {m.emissiveIntensity = 0.06 + v * 7; g.material.opacity = v; g.scale.setScalar(0.4 + v * 0.65);}};}
// Messstativ: drei Beine, Kamerakopf mit Objektiv, darüber das Blitzgerät, Kabel zum Koffer
const TRI = (() => {const G = new THREE.Group(); G.position.set(4.8, 0.14, -30.5); G.rotation.y = -0.4; scene.add(G); const head = V3(0, 1.12, 0);
  for (let i = 0; i < 3; i++) {const a = i * 2 * PI / 3 + PI / 2, ft = V3(Math.cos(a) * 0.46, 0.02, Math.sin(a) * 0.46); rod(G, ft, head, 0.02, MG); add(G, new THREE.CylinderGeometry(0.035, 0.04, 0.03, 10), MB, ft.x, 0.015, ft.z);}
  add(G, new THREE.CylinderGeometry(0.03, 0.03, 0.34, 10), MG, 0, 1.25, 0); add(G, rbox(0.2, 0.06, 0.2, 0.02), MB, 0, 1.44, 0);
  add(G, rbox(0.46, 0.3, 0.36, 0.05), MD, 0, 1.62, 0);                                                        // Kamerakopf
  add(G, new THREE.CylinderGeometry(0.075, 0.085, 0.09, 24).rotateX(PI / 2), MB, -0.09, 1.62, 0.21);          // Objektiv
  add(G, new THREE.CircleGeometry(0.055, 24), glassM, -0.09, 1.62, 0.257, false);
  add(G, rbox(0.12, 0.08, 0.02, 0.01), glassM, 0.12, 1.65, 0.185, false);                                      // Messfenster
  add(G, rbox(0.5, 0.03, 0.4, 0.015), MD, 0, 1.79, -0.02);                                                     // Schirm
  add(G, rbox(0.32, 0.22, 0.2, 0.04), MD, 0.02, 1.93, 0);                                                      // Blitzgerät
  const L = redLens(G, 0.24, 0.14, 0.02, 1.93, 0.105);
  add(G, rbox(0.5, 0.36, 0.2, 0.04), MB, -0.15, 0.32, -0.6); add(G, rbox(0.16, 0.03, 0.06, 0.01), MG, -0.15, 0.52, -0.6);   // Koffer mit Griff
  const cab = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V3(0.05, 1.5, -0.17), V3(0.04, 0.9, -0.22), V3(-0.05, 0.05, -0.35), V3(-0.12, 0.03, -0.5)]), 20, 0.012, 6), MB); G.add(cab);
  return {G, L, lensWorld: () => L.g.getWorldPosition(V3(0, 0, 0))};})();
// Blitzer-Anhänger: dunkler, gepanzerter Kasten auf zwei Rädern, Kamerafenster und Blitz zur Fahrtrichtung, Deichsel mit Stützrad
const TRL = (() => {const G = new THREE.Group(); G.position.set(4.8, 0.14, -37.2); G.rotation.y = -0.08; scene.add(G);
  const body = std(0x30353d, {roughness: 0.5, metalness: 0.25}), cap = std(0x434a54, {roughness: 0.45, metalness: 0.3});
  add(G, rbox(1.2, 1.28, 2.3, 0.12, 3), body, 0, 1.06, 0); add(G, rbox(1.26, 0.09, 2.36, 0.04), cap, 0, 1.73, 0);
  add(G, rbox(1.02, 0.1, 2.0, 0.03), MB, 0, 0.36, 0);
  for (const s of [-1, 1]) {add(G, new THREE.CylinderGeometry(0.3, 0.3, 0.19, 24).rotateZ(PI / 2), MB, s * 0.69, 0.3, 0); add(G, new THREE.CylinderGeometry(0.16, 0.16, 0.2, 16).rotateZ(PI / 2), MG, s * 0.7, 0.3, 0);
    add(G, rbox(0.25, 0.05, 0.82, 0.02), body, s * 0.69, 0.66, 0); add(G, rbox(0.012, 0.06, 1.7, 0.005), MW, s * 0.605, 0.55, 0.05, false);       // Kotflügel, Reflexstreifen
    for (const z of [-0.95, 0.95]) {add(G, new THREE.BoxGeometry(0.05, 0.38, 0.05), MG, s * 0.48, 0.2, z); add(G, new THREE.BoxGeometry(0.14, 0.02, 0.14), MB, s * 0.48, 0.01, z);}}   // Stützen
  rod(G, V3(-0.45, 0.45, -1.15), V3(0, 0.42, -2.05), 0.035, MD); rod(G, V3(0.45, 0.45, -1.15), V3(0, 0.42, -2.05), 0.035, MD);           // Deichsel
  add(G, rbox(0.12, 0.1, 0.18, 0.03), MB, 0, 0.42, -2.1); add(G, new THREE.CylinderGeometry(0.03, 0.03, 0.36, 8), MG, 0, 0.22, -1.8); add(G, new THREE.CylinderGeometry(0.07, 0.07, 0.05, 12).rotateZ(PI / 2), MB, 0, 0.06, -1.8);
  // Front (+z, zum Verkehr): zwei Kamerafenster, darunter der Blitz; seitlich zur Fahrbahn ein Fenster
  add(G, rbox(1.0, 0.92, 0.03, 0.05), std(0x6c727c, {roughness: 0.4, metalness: 0.4}), 0, 1.15, 1.152);
  for (const x of [-0.24, 0.24]) {add(G, rbox(0.36, 0.26, 0.02, 0.03), MB, x, 1.4, 1.166, false); add(G, rbox(0.32, 0.22, 0.02, 0.03), winM, x, 1.4, 1.172, false);
    add(G, new THREE.TorusGeometry(0.055, 0.012, 8, 24), MG, x - 0.06, 1.4, 1.186, false); add(G, new THREE.CircleGeometry(0.05, 20), glassM, x - 0.06, 1.4, 1.184, false);}
  const L = redLens(G, 0.5, 0.2, 0, 1.0, 1.17);
  add(G, rbox(0.02, 0.26, 0.5, 0.02), glassM, -0.605, 1.35, 0.6, false);
  return {G, L, lensWorld: () => L.g.getWorldPosition(V3(0, 0, 0))};})();

// ------------------------------------------------------------------ Münzen (Gold mit €), Ausstoß aus den Geräten und Strom die Straße hinunter
const coinT = canvasTex(256, 256, (g, w, h) => {const r = g.createRadialGradient(w * 0.4, h * 0.38, 10, w / 2, h / 2, w / 2); r.addColorStop(0, '#ffe6a0'); r.addColorStop(0.6, '#e9b445'); r.addColorStop(1, '#b9812a');
  g.fillStyle = r; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(120,78,18,0.55)'; g.lineWidth = 9; g.beginPath(); g.arc(w / 2, h / 2, w * 0.4, 0, 7); g.stroke();
  g.font = '800 150px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(120,78,18,0.6)'; g.fillText('€', w / 2 + 3, h / 2 + 10); g.fillStyle = '#fff1c4'; g.fillText('€', w / 2 - 2, h / 2 + 5);});
const coinG = new THREE.CylinderGeometry(0.3, 0.3, 0.06, 36).rotateX(PI / 2);
const coinSide = std(0xd9a531, {metalness: 0.8, roughness: 0.32, emissive: 0x7a5410, emissiveIntensity: 0.4});
const coinFace = new THREE.MeshStandardMaterial({map: coinT, metalness: 0.7, roughness: 0.3, emissive: 0xffffff, emissiveMap: coinT, emissiveIntensity: 0.32});
const COINS = Array.from({length: 150}, () => {const m = new THREE.Mesh(coinG, [coinSide, coinFace, coinFace]); m.visible = false; scene.add(m); return m;});
const SRC = {p1: () => BL.flashWorld(), p2: () => P2.lens.getWorldPosition(V3(0, 0, 0)), tri: TRI.lensWorld, trl: TRL.lensWorld};
const FLASH = [['p1', 2.62], ['tri', 10.5], ['trl', 11.5], ['p1', 12.95], ['tri', 13.05], ['trl', 13.15], ['p2', 34.42], ['p2', 36.52], ['p2', 39.58]];
const BURST = [['p1', 2.66, 4], ['p1', 12.99, 5], ['tri', 13.09, 4], ['trl', 13.19, 6], ['p2', 34.46, 3], ['p2', 36.56, 5], ['p2', 39.62, 12]];
const BC = []; for (const [src, t, n] of BURST) for (let k = 0; k < n; k++) BC.push({src, t: t + k * 0.075, o: V3(rr(-0.12, 0.12), rr(-0.05, 0.1), rr(0, 0.1)), vx: rr(-0.55, 0.05), vz: rr(-0.7, -0.25), vy: rr(2.4, 3.4), ay: rr(1.9, 2.6), sp: rr(5, 8), ph: rr(0, 6)});
const STREAM = []; for (const [a, b, rate] of [[12.95, 22.15, 3], [22.2, 29.6, 6.5], [60.6, 67.0, 3]]) for (let t = a; t < b; t += 1 / rate) STREAM.push({t: t + rr(0, 0.6 / rate), x: rr(-1.8, 3.0), y: rr(8.7, 11.0), vz: rr(14, 18), sp: rr(3, 6), ph: rr(0, 6), bob: rr(0, 6)});
const flashV = u => u < 0 ? 0 : u < 0.04 ? u / 0.04 : Math.exp(-(u - 0.04) / 0.12);
const srcPos = {};
function coinsAt(v) {let i = 0; for (const k in SRC) srcPos[k] = SRC[k]();
  const out = [];
  for (const c of BC) {const a = v - c.t; if (a < 0 || a > 4) continue; const O = srcPos[c.src];
    out.push([O.x + c.o.x + c.vx * a, O.y + c.o.y + c.vy * a + 0.5 * c.ay * a * a, O.z + c.o.z + c.vz * a, c.ph + c.sp * a, 'b-' + c.src, a]);}
  const cz = camZ(v);
  for (const c of STREAM) {const a = v - c.t; if (a < 0) continue; const z = camZ(c.t) + 3 - c.vz * a; if (z < cz - 150) continue;
    out.push([c.x + 0.3 * Math.sin(a * 1.3 + c.bob), c.y + 0.25 * Math.sin(a * 2 + c.bob), z, c.ph + c.sp * a, 'stream', a]);}
  for (const m of COINS) m.visible = false;
  for (const [x, y, z, rot, what] of out) {const m = COINS[i++]; if (!m) break; m.visible = true; m.position.set(x, y, z); m.rotation.set(0.15 * Math.sin(rot * 0.7), rot, 0); m.scale.setScalar(what === 'stream' ? 1.6 : 1.25);}
  return out;}

// ------------------------------------------------------------------ Verkehr, Fußgänger, Radfahrer
// Gegenverkehr: jedes Auto fährt mit eigener Geschwindigkeit und begegnet der Kamera zu einer festen Zeit; zwei Kopien verlängern den Verkehr bis etwa 44 s
const CARS = []; {const byName = Object.fromEntries(S.cars.map(e => [e.name, e]));
  const plan = [['Gegenverkehr 1', 6.0, 12], ['Transporter', 19.0, 11], ['Bus', 24.5, 8.5], ['Gegenverkehr 2', 31.0, 12]];
  for (const [n, tp, sp] of plan) {const e = byName[n]; if (e) CARS.push({obj: e.obj, x: e.path.a.x, sp, zs: camZ(tp) - sp * tp, name: n});}
  for (const [n, tp, sp] of [['Gegenverkehr 1', 37.5, 10], ['Gegenverkehr 2', 44.0, 9]]) {const e = byName[n]; if (!e) continue; const o = e.obj.clone(true); scene.add(o); CARS.push({obj: o, x: e.path.a.x, sp, zs: camZ(tp) - sp * tp, name: n + ' (Kopie)'});}
  for (const e of S.cars) if (!plan.some(p => p[0] === e.name)) e.set(0);}   // Querverkehr wartet bei Rot
const WALK = S.people.map(e => {const L = Math.floor(e.path.len / 0.72) * 0.72, sp = 1.0, zEnd = e.path.b.z, tEnd = Math.max(tAtZ(Math.max(zEnd, e.path.a.z) + 9), L / sp + 0.5);
  return {e, L, sp, t0: tEnd - L / sp};});
const CYC = S.cyclists.map(e => ({e, t0: tAtZ(e.path.a.z + 35)}));
function moversAt(v) {for (const c of CARS) c.obj.position.set(c.x, 0, c.zs + c.sp * v);
  for (const w of WALK) w.e.set(clamp((v - w.t0) * w.sp, 0, w.L));
  for (const c of CYC) c.e.set(Math.max(0, (v - c.t0) * 4.5));}

// ------------------------------------------------------------------ HUD und Handy
const HSP = [[0, 63], [2.7, 63], [4.6, 48], [31.2, 48], [34.0, 60], [35.7, 60], [36.4, 65], [38.9, 65], [39.5, 74], [45.4, 74], [47.0, 48], [64, 48], [72, 22], [END_V + 1, 16]];
const hudSpeed = v => {for (let i = 0; i < HSP.length - 1; i++) {const [a, sa] = HSP[i], [b, sb] = HSP[i + 1]; if (v <= b) return Math.round(lerp(sa, sb, sm(seg(v, a, b))));} return HSP[HSP.length - 1][1];};
let lastHud = -1;
const dist10 = d => d < 15 ? '10 m' : Math.round(d / 10) * 10 + ' m';
function phoneAt(v) {const sp = hudSpeed(v), cz = camZ(v);
  if (v < 0.45) return C.phone.set('off');
  if (v < 7.0) return C.phone.set('warn', {speed: sp, dist: dist10(cz - (-24))});
  if (v < 30.5) return C.phone.set('lock');
  if (v < 40.2) return C.phone.set('warn', {speed: sp, dist: dist10(cz - P2Z)});
  if (v < 46.4) return C.phone.set('lock');
  if (v < 49.95) return C.phone.set('warn', {speed: sp, dist: '300 m'});
  if (v < 60.5) return C.phone.set('fine');
  return C.phone.set('lock');}

// ------------------------------------------------------------------ Texte
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), logoEl = $('logo'), abEl = $('ab'), abA = $('abA'), abB = $('abB'), abF = $('abF');
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const cnt = (v, a, b, to) => (to * sm(seg(v, a, b))).toFixed(1).replace('.', ',');
const TITLES = [[-1, 5.15, 'Teurer als<br>der Blitzer?<small>Deine Blitzer-App im Auto</small>'], [5.2, 6.85, 'Blitzer in<br>Deutschland'],
  [12.7, 14.25, 'Einnahmen<br>der Städte'], [14.3, 16.55, 'Hamburg<small>Einnahmen 2025</small>'],
  [22.2, 27.05, 'Ein einziger<br>Blitzer<small>Bielefelder Berg, A2</small>'],
  [29.8, 34.2, v => 'Und was kostet<br>es dich?' + (v > 31.2 ? '<small>Bußgeld innerorts</small>' : '')],
  [46.4, 49.9, 'Blitzer-App<br>am Steuer'],
  [60.5, 67.05, v => 'Allgemeiner<br>Haushalt<small>' + (v < 64.0 ? 'Dorthin fließen die Bußgelder' : 'nicht fest für mehr Verkehrssicherheit vorgesehen') + '</small>'],
  [67.1, OUT0, 'Abzocke oder<br>Sicherheit?']];
const NUMS = [[6.85, 12.65, () => '4.756', v => 'fest installierte Blitzer in Deutschland' + (v > 10.4 ? ', dazu 937 mobile Geräte' : '') + (v > 11.4 ? ' und 479 Anhänger' : '')],
  [16.55, 19.6, v => cnt(v, 16.6, 17.7, 41.8) + ' Mio. €', () => 'Blitzer-Einnahmen in Hamburg 2025, Platz 1 der Umfrage'],
  [19.6, 22.15, v => cnt(v, 19.7, 20.8, 37.9) + ' Mio. €', () => 'Blitzer-Einnahmen in Berlin 2025'],
  [27.05, 29.7, v => Math.round(67 * sm(seg(v, 27.1, 28.3))) + ' Mio. €', () => 'mehr als das hat er seit 2008 eingebracht'],
  [34.25, 36.45, () => '30 €', () => 'bis 10 km/h zu schnell'], [36.45, 39.5, () => '50 €', () => '11 bis 15 km/h zu schnell'],
  [39.5, 42.9, () => '115 €', () => 'und 1 Punkt in Flensburg, ab 21 km/h zu schnell'], [42.9, 46.3, () => '−3 km/h', () => 'Toleranz wird vorher abgezogen'],
  [49.9, 55.95, () => '75 €', v => v < 52.6 ? 'und 1 Punkt, wenn du während der Fahrt eine Blitzer-App nutzt' : 'und 1 Punkt, auch wenn die App beim Beifahrer läuft und dich warnt'],
  [55.95, 60.45, () => '75 € > 50 €', () => 'Die App ist teurer als das Foto bis 15 km/h zu schnell']];
const SRCS = [[-1, 14.25, 'Quelle: autozeitung.de, Stand April 2025 · Modell vereinfacht'], [14.25, 22.15, 'Quelle: Umfrage des Deutschen Anwaltvereins (Juli 2026), 63 von 126 Städten · Modell vereinfacht'],
  [22.15, 29.75, 'Quelle: Stadt Bielefeld (dpa, Januar 2019) · Modell vereinfacht'], [29.75, 46.35, 'Quelle: Bußgeldkatalog, ADAC · Modell vereinfacht'],
  [46.35, 60.45, 'Quelle: OLG Karlsruhe, 07.02.2023, Az. 2 ORbs 35 Ss 9/23 · Modell vereinfacht'], [60.45, OUT0, 'Quelle: kommunal.de · Modell vereinfacht']];
const SUBS = (() => {const groups = ['Deine Blitzer-App kann dich mehr kosten als der Blitzer selbst.', 'Dazu gleich mehr.', 'In Deutschland stehen inzwischen fast 4.800 fest installierte Blitzer,',
  'dazu kommen mobile Geräte und Blitzer-Anhänger.', 'Für die Städte lohnt sich das.', 'Hamburg hat 2025 damit 41,8 Millionen Euro eingenommen,', 'Berlin 37,9 Millionen.',
  'Ein einziger Blitzer am Bielefelder Berg auf der A2', 'hat seit 2008 sogar mehr als 67 Millionen Euro eingebracht.', 'Und was kostet es dich?',
  'Innerorts zahlst du bis zehn Kilometer pro Stunde zu schnell 30 Euro,', 'bis fünfzehn sind es 50 Euro,', 'und ab 21 zu viel werden 115 Euro', 'und ein Punkt in Flensburg fällig.',
  'Vorher werden drei Kilometer pro Stunde Toleranz abgezogen.', 'Jetzt zur App.', 'Wer während der Fahrt eine Blitzer-App nutzt,', 'zahlt 75 Euro und bekommt einen Punkt,',
  'auch wenn die App auf dem Handy des Beifahrers läuft', 'und dich warnt.', 'Bis fünfzehn Kilometer pro Stunde zu schnell', 'ist die App also teurer als das Foto.',
  'Das Geld aus den Bußgeldern fließt übrigens in den allgemeinen Haushalt', 'und ist nicht fest für mehr Verkehrssicherheit vorgesehen.', 'Und was meinst du?',
  'Sind Blitzer Abzocke, oder machen sie unsere Straßen sicherer?', 'Schreib A für Abzocke oder B für Sicherheit.'];
  const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']')); let i = 0;
  const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); return out;})();
let lastTitle = '', lastNum = '', lastSub = '', lastSrc = '';
// Outro (2D): das Bild wird auf etwa 72 % abgedunkelt, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ Zustand zur Stimm-Zeit v
function setT(v) {camAt(v); moversAt(v);
  // Blitze
  const fl = {p1: 0, p2: 0, tri: 0, trl: 0}; for (const [k, t] of FLASH) fl[k] = Math.max(fl[k], flashV(v - t));
  BL.flash.set(fl.p1); P2.set(fl.p2); TRI.L.set(fl.tri); TRL.L.set(fl.trl);
  coinsAt(v);
  const sp = hudSpeed(v); if (sp !== lastHud) {C.hud.set(sp, 50); lastHud = sp;} phoneAt(v);
  // Texte
  const ti = TITLES.find(q => v >= q[0] && v < q[1]); const th = ti ? (typeof ti[2] === 'function' ? ti[2](v) : ti[2]) : ''; if (th !== lastTitle) {titleEl.innerHTML = th; lastTitle = th;}
  titleEl.style.opacity = ti ? fadeIn(v, ti[0], ti[1]) : 0; titleEl.style.transform = ti ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2](v) + '<small>' + n[3](v) + '</small>'; if (html !== lastNum) {numEl.innerHTML = html; lastNum = html;} numEl.style.opacity = fadeIn(v, n[0], n[1], 0.2); numEl.style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else numEl.style.opacity = 0;
  const sb = SUBS.find(q => v >= q[0] && v < q[1]); const st_ = sb ? sb[2] : ''; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? Math.min(1, (v - sb[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0; subEl.style.transform = sb ? `translateY(${(1 - eo(seg(v, sb[0], sb[0] + 0.3))) * 8}px)` : 'none';
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]); const rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? fadeIn(v, r_[0], r_[1]) : 0;
  logoEl.style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);
  abEl.style.opacity = fadeIn(v, 67.5, OUT0 + 0.3, 0.3); abEl.style.transform = `translateY(${(1 - eo(seg(v, 67.5, 67.9))) * 24}px)`;
  const hl = (el, t) => {const a = sm(seg(v, t, t + 0.25)); el.style.background = `rgba(42,53,82,${0.12 * a})`; el.style.transform = `scale(${1 + 0.03 * a * (1 - seg(v, t + 0.25, t + 0.6))})`;};
  hl(abA, 72.05); hl(abB, 73.65); abF.style.opacity = sm(seg(v, 72.05, 72.4));
  outro(v);}

// ------------------------------------------------------------------ Render-Vertrag und Prüfung
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT;
window.renderFrame = f => {setT(f / FPSQ - VO); B.composer.render();};
// Kollisionsprüfung: Münzen gegen Laternen, Lichterketten, Sterne, Bäume und Fassaden; Fußgänger gegen die neuen Geräte; Autos, die außerhalb der Straße sichtbar wären; Texte, die aus dem Bild ragen
window.CHECK = (step = 0.1) => {const out = {coins: [], walkers: [], cars: [], text: [], info: {P2Z, camEnd: camZ(END_V).toFixed(1)}};
  const ZL = [-34, -51, -76, -100, -122, -146, -170, -194, -218, -242], TREES = [[-4.55, -21], [4.55, -45], [-4.55, -88], [4.55, -88], [-4.55, -112], [4.55, -112], [-4.55, -158], [4.55, -158], [-4.55, -182], [4.55, -182], [-4.55, -206], [4.55, -206]];
  const BOX = [['Stativ', 4.2, 5.4, -31.1, -29.9], ['Anhänger', 4.1, 5.5, -39.4, -35.9], ['Säule 2', 4.1, 5.1, P2Z - 0.4, P2Z + 0.4], ['Schild 2', 3.9, 4.3, P2Z + 12.4, P2Z + 12.8]];
  for (let v = -0.15; v <= END_V; v += step) {setT(v); const cz = camZ(v);
    for (const [x, y, z, , what, age] of coinsAt(v)) {const tag = (s, d) => out.coins.push([v.toFixed(2), what, s, x.toFixed(2), y.toFixed(2), z.toFixed(2), d]);
      if (Math.abs(x) > 6.9) tag('Fassade', '');
      for (const zl of ZL) {if (Math.abs(z - zl) < 0.45 && Math.abs(x) < 4.45 && y > 6.1 && y < 7.8) tag('Lichterkette', zl);
        if (Math.abs(z - zl) < 0.45 && Math.abs(Math.abs(x) - 3.7) < 0.8 && y > 4.3 && y < 5.5) tag('Stern?', zl);
        if (Math.abs(z - zl) < 0.5 && Math.abs(x) > 2.6 && Math.abs(x) < 4.5 && y > 7.5 && y < 8.2) tag('Laternenkopf', zl);}
      for (const [tx, tz] of TREES) if (Math.hypot(x - tx, z - tz) < 2.6 && y < 7.6 && age > 0.25) tag('Baum', tx + '/' + tz);}
    for (const w of WALK) {const p = w.e.obj?.position; if (!p) continue; for (const [nm, x0, x1, z0, z1] of BOX) if (p.x > x0 - 0.35 && p.x < x1 + 0.35 && p.z > z0 - 0.35 && p.z < z1 + 0.35) out.walkers.push([v.toFixed(2), w.e.name, nm]);}
    for (const c of CARS) {const z = c.obj.position.z; if (z < -255 && cz - z < 175) out.cars.push([v.toFixed(2), c.name, z.toFixed(1), (cz - z).toFixed(1)]);
      if (Math.abs(z - cz) < 6 && c.x > -0.5) out.cars.push([v.toFixed(2), c.name, 'Spur']);}
    for (const el of [titleEl, numEl, subEl, srcEl]) {if (+el.style.opacity < 0.05) continue; const r = el.getBoundingClientRect(); if (r.right > W - 40 || r.left < 40) out.text.push([v.toFixed(2), el.id, Math.round(r.left), Math.round(r.right)]);}}
  return out;};
setT(+(Q.get('t') ?? 2.7));
B.render();
