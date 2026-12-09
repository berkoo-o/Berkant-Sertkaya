// „Blitzer“ (09.12.2026, v2 „mehr Action“): Fahrt im Cockpit-Look zur blauen Stunde, erzählt zu Toms Stimme (voice/words.json, Take 1).
// Hook: die Säule blitzt rot, das Blitzerfoto springt ins Bild. HUD-Karte mit 4.756 festen Blitzern, dann Messstativ und Blitzer-Anhänger.
// Überholen eines Lieferwagens mit Warnblinker (Blinker im HUD, Gegenverkehr knapp danach). Bußgelder an der zweiten Säule: nach jedem Blitz fliegt ein Bußgeldbescheid ins Auto.
// Blitzer-App: Polizeikontrolle mit Kelle, das Handy zeigt 75 € und 1 Punkt. „Allgemeiner Haushalt“: Durchfahrt unter dem Rathaus, Frage A/B, schlichtes 2D-Outro.
// Rot nur am Blitz, an den Ringen der Tempo-50-Schilder und an den Blitzer-Punkten der Karte.
// Parameter: ?t=<Sekunde> zeigt ein Standbild, &fps= für den Render (preview.mjs nutzt window.TOTAL und window.renderFrame).
import {base, THREE, PI} from './c_base.js';
import {buildBlitzer} from './c_blitzer.js';
import {buildHouses} from './c_houses.js';
import {buildStreet} from './c_street.js';
import {buildCockpit} from './c_cockpit.js';
import {buildTunnel} from './c_tunnel.js';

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
const TSK = [-158.9, -174];   // Rathaus über der Straße (Durchfahrt): Bereich ohne Häuser
const HS = buildHouses(ctx, {skip: TSK});
const S = buildStreet(ctx, {skip: [TSK[0] + 1.6, TSK[1] - 0.6], reserve: [[3.45, 6.35, -155.6, -150.4, 'Polizeiauto'], [3.55, 4.35, -48.2, -47.0, 'Paketbote']]});
const TU = buildTunnel(ctx, {za: TSK[0], zb: TSK[1], gaps: HS.gaps});
const C = buildCockpit(ctx);
const BL = buildBlitzer(ctx, {flash: 0});

// ------------------------------------------------------------------ Fahrt: Geschwindigkeit (m/s) über der Stimm-Zeit, daraus die Position der Kamera (Fahrersitz) auf der Straße
const SPK = [[0, 3.0], [2.6, 3.0], [4.6, 1.4], [10.4, 1.4], [13.0, 2.8], [29.8, 2.8], [33.5, 3.3], [39.6, 3.3], [44.0, 3.0], [52.0, 3.0], [55.2, 0], [58.6, 0], [61.6, 2.6], [69.5, 2.6], [73.5, 1.0], [END_V + 2, 0.6]];   // Halt bei der Polizei 55,2–58,6 s
const speedAt = v => {if (v <= SPK[0][0]) return SPK[0][1]; for (let i = 0; i < SPK.length - 1; i++) {const [a, sa] = SPK[i], [b, sb] = SPK[i + 1]; if (v <= b) return lerp(sa, sb, sm(seg(v, a, b)));} return SPK[SPK.length - 1][1];};
const DT = 0.01, ZT = []; {let z = 4; for (let i = 0; i <= (END_V + 1.5) / DT; i++) {ZT.push(z); z -= speedAt(i * DT) * DT;}}
const camZ = v => {if (v <= 0) return ZT[0] - SPK[0][1] * v; const f = Math.min(v, END_V + 1.4) / DT, i = Math.floor(f); return lerp(ZT[i], ZT[i + 1], f - i);};
const tAtZ = z => {for (let i = 0; i < ZT.length; i++) if (ZT[i] <= z) return i * DT; return END_V;};
// Spur: Überholen des Lieferwagens (17,0–19,8 nach links, 23,4–26,2 zurück), vor der Polizei etwas nach rechts (51,0–54,2) und zurück (59,6–61,8)
const LANE = v => -2.75 * (sm(seg(v, 17.0, 19.8)) - sm(seg(v, 23.4, 26.2))) + 0.32 * (sm(seg(v, 51.0, 54.2)) - sm(seg(v, 59.6, 61.8)));
function camAt(v) {const z = camZ(v), x = 1.38 + LANE(v), y = 1.22 + 0.004 * Math.sin(v * 7.3) + 0.003 * Math.sin(v * 11.7 + 1);
  const dl = (LANE(v + 0.05) - LANE(v - 0.05)) / 0.1, yaw = 0.42 * dl / Math.max(speedAt(v), 0.6);   // Blick dreht etwa zu 40 % in die Fahrtrichtung
  cam.position.set(x, y, z); cam.lookAt(x - 0.28 + 30 * yaw, 0.95 + 0.002 * Math.sin(v * 5.1), z - 30); cam.updateMatrixWorld();}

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

const FLASH = [['p1', 2.62], ['tri', 10.5], ['trl', 11.5], ['p1', 12.95], ['tri', 13.05], ['trl', 13.15], ['p2', 34.42], ['p2', 36.52], ['p2', 39.58]];
const flashV = u => u < 0 ? 0 : u < 0.04 ? u / 0.04 : Math.exp(-(u - 0.04) / 0.12);

// ------------------------------------------------------------------ Verkehr, Fußgänger, Radfahrer
// Gegenverkehr: jedes Auto fährt mit eigener Geschwindigkeit und begegnet der Kamera zu einer festen Zeit; zwei Kopien verlängern den Verkehr bis etwa 44 s
const CARS = []; {const byName = Object.fromEntries(S.cars.map(e => [e.name, e]));
  const plan = [['Gegenverkehr 1', 6.0, 12], ['Transporter', 16.2, 11], ['Bus', 27.6, 8.5], ['Gegenverkehr 2', 31.0, 12]];   // beim Überholen (17–26 s) ist die Gegenspur frei
  for (const [n, tp, sp] of plan) {const e = byName[n]; if (e) CARS.push({obj: e.obj, x: e.path.a.x, sp, zs: camZ(tp) - sp * tp, name: n});}
  for (const [n, tp, sp] of [['Gegenverkehr 1', 37.5, 10], ['Gegenverkehr 2', 44.0, 9]]) {const e = byName[n]; if (!e) continue; const o = e.obj.clone(true); scene.add(o); CARS.push({obj: o, x: e.path.a.x, sp, zs: camZ(tp) - sp * tp, name: n + ' (Kopie)'});}
  for (const e of S.cars) if (!plan.some(p => p[0] === e.name)) e.set(0);}   // Querverkehr wartet bei Rot
const WALK = S.people.map(e => {const L = Math.floor(e.path.len / 0.72) * 0.72, sp = 1.0, zEnd = e.path.b.z, tEnd = Math.max(tAtZ(Math.max(zEnd, e.path.a.z) + 9), L / sp + 0.5);
  return {e, L, sp, t0: tEnd - L / sp};});
const CYC = S.cyclists.map(e => ({e, t0: tAtZ(e.path.a.z + 35)}));
function moversAt(v) {for (const c of CARS) c.obj.position.set(c.x, 0, c.zs + c.sp * v);
  for (const w of WALK) w.e.set(clamp((v - w.t0) * w.sp, 0, w.L));
  for (const c of CYC) c.e.set(Math.max(0, (v - c.t0) * 4.5));}

// ------------------------------------------------------------------ Lieferwagen mit Warnblinker (wird überholt) und Paketbote auf dem Gehweg
const VAN = S.verkehr('van', 0xeef0f2, 1.75, -45.7, PI, 0, undefined, 'Lieferwagen');
const HZ = []; {const G = VAN.obj, dk = std(0x2a2c31, {roughness: 0.6});
  add(G, new THREE.BoxGeometry(0.02, 1.55, 0.02), dk, 0, 1.25, -2.712, false);                                  // Fuge zwischen den Hecktüren
  for (const sx of [-0.45, 0.45]) {add(G, rbox(0.62, 0.42, 0.02, 0.05), glassM, sx, 1.85, -2.712, false); add(G, rbox(0.16, 0.035, 0.03, 0.01), MG, sx * 0.25, 1.25, -2.725);}
  for (const sx of [-0.78, 0.78]) {const m = new THREE.MeshStandardMaterial({color: 0x6a3d0c, roughness: 0.25, emissive: 0xffa024, emissiveIntensity: 0.05}); add(G, rbox(0.13, 0.28, 0.03, 0.02), m, sx, 1.0, -2.715, false);
    const g = glowSprite('255,165,45', 1.0, 1); g.position.set(sx, 1.0, -2.82); g.material.opacity = 0; G.add(g); HZ.push({m, g});}}
S.mensch({name: 'Paketbote', h: 1.8, jacke: 0x6a5238, hose: 0x2b2f36, muetze: 0x3a3f48, item: 'paket', arms: [[-0.95, 0.1], [-0.95, -0.1]], dyn: true, noclaim: true}, 3.95, -47.6, PI / 2, false);
// Polizeiauto (silber mit blauen Streifen, Blaulicht) halb auf dem Gehweg vor dem Rathaus, Polizist mit Kelle auf der Fahrbahn
const POL = S.verkehr('suv', 0xe4e7ec, 4.9, -153, -0.22, 0.9, undefined, 'Polizeiauto'); POL.obj.position.y = 0.14;
const BLU = []; {const G = POL.obj, blue = std(0x1d3c8c, {roughness: 0.45, metalness: 0.2});
  for (const s of [-1, 1]) add(G, new THREE.BoxGeometry(0.012, 0.1, 3.0), blue, s * 0.935, 0.76, -0.1, false);
  add(G, new THREE.BoxGeometry(1.48, 0.012, 0.32), blue, 0, 0.995, 1.55, false);                                // blaues Band über der Haube
  add(G, rbox(1.2, 0.08, 0.3, 0.03), std(0x2a2d33), 0, 1.69, -0.62);
  for (const s of [-1, 1]) {const m = new THREE.MeshStandardMaterial({color: 0x182a66, roughness: 0.2, emissive: 0x3d7bff, emissiveIntensity: 0.1}); add(G, rbox(0.44, 0.13, 0.26, 0.05), m, s * 0.34, 1.79, -0.62, false);
    const g = glowSprite('70,130,255', 1.6, 1); g.position.set(s * 0.34, 1.82, -0.62); g.material.opacity = 0; G.add(g); BLU.push({m, g});}
  BLU.L = new THREE.PointLight(0x4f86ff, 0, 12, 1.6); BLU.L.position.set(0, 2.4, 0.6); G.add(BLU.L);}
const COP = S.mensch({name: 'Polizist', h: 1.84, jacke: 0x24365a, hose: 0x1c2333, weste: 0xd5e04a, schirm: 0x1e2a44, item: 'kelle', arms: [[0.04, 0.12], [-2.35, 0.06]], y: 0, dyn: true, noclaim: true}, 2.6, -148.6, 0, 0.001);
const COPP = [[2.6, -148.6], [0.3, -146.1], [0.3, -143.6]], COP_T0 = 55.3, COP_SP = 1.3;
function copAt(v) {const d = Math.max(0, (v - COP_T0) * COP_SP), [A, B_, C_] = COPP, l1 = Math.hypot(B_[0] - A[0], B_[1] - A[1]), l2 = C_[1] - B_[1], y1 = Math.atan2(B_[0] - A[0], B_[1] - A[1]);
  let x, z; if (d < l1) {x = lerp(A[0], B_[0], d / l1); z = lerp(A[1], B_[1], d / l1);} else {const e = Math.min(d - l1, l2); x = B_[0]; z = B_[1] + e;}
  const yaw = y1 * sm(seg(d, 0, 0.5)) * (1 - sm(seg(d, l1 - 0.4, l1 + 0.4)));
  COP.obj.position.set(x, 0, z); COP.obj.rotation.y = yaw; COP.walk(Math.min(d, l1 + l2) / 0.72 * PI);}

// ------------------------------------------------------------------ Bußgeldbescheide: nach jedem Blitz der zweiten Säule fliegt ein Umschlag von rechts ins Auto, schwebt kurz lesbar und rutscht auf den Beifahrersitz
const camRoot = C.group.parent, lerp3 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
function letterTex(amount, extra) {return canvasTex(880, 440, (g, w, h) => {g.fillStyle = '#f6f3ec'; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(120,110,95,0.35)'; g.lineWidth = 3; g.strokeRect(2, 2, w - 4, h - 4);
  g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = '#6b6f78'; g.font = '600 26px Poppins'; g.fillText('Stadt · Bußgeldstelle', 44, 62);
  g.strokeStyle = '#5d6b88'; g.lineWidth = 3; g.strokeRect(w - 214, 30, 170, 84); g.fillStyle = '#5d6b88'; g.font = '600 21px Poppins'; g.textAlign = 'center'; g.fillText('Entgelt', w - 129, 66); g.fillText('bezahlt', w - 129, 94);
  g.fillStyle = '#fdfdfb'; g.strokeStyle = '#d6d1c6'; g.lineWidth = 3; g.beginPath(); g.roundRect(44, 132, w - 88, 272, 14); g.fill(); g.stroke();
  g.textAlign = 'left'; g.fillStyle = '#1d1f26'; g.font = '800 46px "Inter Tight"'; g.fillText('Bußgeldbescheid', 76, 198);
  g.font = '800 128px "Inter Tight"'; g.fillText(amount, 72, 352); if (extra) {const aw = g.measureText(amount).width; g.font = '600 44px Poppins'; g.fillStyle = '#3a3d46'; g.fillText(extra, 72 + aw + 30, 346);}});}
const LETTERS = [[34.55, 35.75, '30 €', ''], [36.65, 38.0, '50 €', ''], [39.72, 41.6, '115 €', '+ 1 Punkt']].map(([t0, t1, a, x]) => {const tx = letterTex(a, x); tx.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.11), new THREE.MeshBasicMaterial({map: tx, color: 0xc9c7c2, fog: false}));
  m.visible = false; m.renderOrder = 30; m.frustumCulled = false; camRoot.add(m); return {m, t0, t1};});
const LP = {s: [0.40, 0.07, -0.52], h: [0.07, 0.03, -0.58], e: [0.44, -0.13, -0.40]};
function lettersAt(v) {for (const L of LETTERS) {const vis = v > L.t0 && v < L.t1 + 0.42; L.m.visible = vis; if (!vis) continue;
  const a = eo(seg(v, L.t0, L.t0 + 0.42)), b = seg(v, L.t1, L.t1 + 0.42), bb = b * b, p = b > 0 ? lerp3(LP.h, LP.e, bb) : lerp3(LP.s, LP.h, a), fl = 0.004 * Math.sin((v - L.t0) * 3.1);
  L.m.position.set(p[0], p[1] + fl, p[2]);
  L.m.rotation.set(b > 0 ? -0.35 * bb : 0.02 * Math.sin((v - L.t0) * 2.3), b > 0 ? lerp(-0.08, -0.55, bb) : lerp(-0.62, -0.08, a), b > 0 ? lerp(-0.04, 0.42, bb) : lerp(0.5, -0.04, a));}}

// ------------------------------------------------------------------ Blitzerfoto: einmal beim Laden aus Sicht der ersten Säule gerendert (Auto von außen, Fahrer hinter der Scheibe), schwarz-weiß mit Datenleiste
await document.fonts.load('600 26px "Inter Tight"'); await document.fonts.load('800 46px "Inter Tight"'); await document.fonts.load('600 26px Poppins');
const FOTO = (() => {const v0 = 2.62, PW = 760, PH = 570, SS = 2; camAt(v0); moversAt(v0); const cz = cam.position.z, cx = cam.position.x;
  const car = S.verkehr('auto', 0x56616f, cx + 0.4, cz - 0.45, PI, 0, undefined, 'Foto-Auto');
  car.obj.traverse(o => {if (o.isMesh && o.material.color && o.material.color.getHex() === 0x1b2330) {o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.3; o.material.depthWrite = false;}});
  const drv = S.mensch({name: 'Fahrer', h: 1.78, jacke: 0x3c4656, hose: 0x2b3442, pose: 'sit', y: -0.05, arms: [[-1.05, 0.16], [-1.05, -0.16]], dyn: true, noclaim: true}, cx, cz + 0.12, PI, false);
  const pc = new THREE.PerspectiveCamera(9.0, PW / PH, 0.5, 900); pc.position.copy(BL.flashWorld()).add(V3(-0.1, -0.06, 0.25)); pc.lookAt(cx + 0.35, 0.82, cz - 1.5); pc.updateMatrixWorld();
  const fl = new THREE.PointLight(0xffffff, 28, 60, 1.1); fl.position.copy(pc.position); scene.add(fl); C.group.visible = false;
  const rt = new THREE.WebGLRenderTarget(PW * SS, PH * SS), px = new Uint8Array(PW * SS * PH * SS * 4);
  B.renderer.setRenderTarget(rt); B.renderer.render(scene, pc); B.renderer.readRenderTargetPixels(rt, 0, 0, PW * SS, PH * SS, px); B.renderer.setRenderTarget(null); rt.dispose();
  scene.remove(fl); C.group.visible = true; car.obj.visible = false; drv.obj.visible = false;
  // schwarz-weiß, Belichtung, Kontrast, Vignette, Korn; Zeilen kommen von unten nach oben
  const big = document.createElement('canvas'); big.width = PW * SS; big.height = PH * SS; const bg = big.getContext('2d'), id = bg.createImageData(PW * SS, PH * SS);
  let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let y = 0; y < PH * SS; y++) for (let x = 0; x < PW * SS; x++) {const i = ((PH * SS - 1 - y) * PW * SS + x) * 4, o = (y * PW * SS + x) * 4;
    const L = (0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2]) / 255, t = 1 - Math.exp(-L * 2.6);
    let g = Math.pow(t, 1 / 2.2); g = sm(clamp((g - 0.06) / 0.94)); const dx = x / (PW * SS) - 0.5, dy = y / (PH * SS) - 0.5; g *= 1 - 0.55 * Math.pow(dx * dx + dy * dy, 1.1) * 2.2;
    const c = clamp(g + (rnd() - 0.5) * 0.06) * 255; id.data[o] = c; id.data[o + 1] = c; id.data[o + 2] = c; id.data[o + 3] = 255;}
  bg.putImageData(id, 0, 0);
  const B0 = 16, cv = document.createElement('canvas'); cv.width = PW + 2 * B0; cv.height = PH + 2 * B0 + 56; const g = cv.getContext('2d');
  g.fillStyle = '#f4f2ec'; g.fillRect(0, 0, cv.width, cv.height); g.imageSmoothingQuality = 'high'; g.drawImage(big, B0, B0, PW, PH);
  g.fillStyle = 'rgba(8,8,10,0.86)'; g.fillRect(B0, B0, PW, 46); g.fillStyle = '#f2f2f2'; g.font = '600 26px "Inter Tight"'; g.textBaseline = 'middle'; g.textAlign = 'left';
  g.fillText('09.12.2026   17:42:08', B0 + 18, B0 + 24); g.textAlign = 'right'; g.fillText('63 km/h   zul. 50 km/h', B0 + PW - 18, B0 + 24);
  g.fillStyle = '#5a5d66'; g.font = '600 26px Poppins'; g.textAlign = 'left'; g.fillText('Messfoto · Innerorts', B0 + 4, PH + 2 * B0 + 26);
  return cv;})();
const fotoEl = document.getElementById('foto'), fotoG = fotoEl.getContext('2d');
function fotoAt(v) {fotoG.clearRect(0, 0, W, H); const a = seg(v, 2.78, 3.25), b = sm(seg(v, 4.85, 5.2)); if (a <= 0 || b >= 1) return;
  const s = lerp(0.55, 1, back(a)), r = lerp(-0.16, -0.05, eo(a)) + 0.2 * b, x = 540 + 900 * b * b, y = 800 - 40 * b;
  fotoG.save(); fotoG.globalAlpha = Math.min(1, a * 3); fotoG.translate(x, y); fotoG.rotate(r); fotoG.scale(s, s); fotoG.shadowColor = 'rgba(0,0,0,0.45)'; fotoG.shadowBlur = 40; fotoG.shadowOffsetY = 14;
  fotoG.drawImage(FOTO, -FOTO.width / 2, -FOTO.height / 2); fotoG.restore();}

// ------------------------------------------------------------------ HUD-Karte: Umriss Deutschlands, 4.756 rote Punkte für die festen Blitzer (vereinfacht verteilt)
const mapEl = document.getElementById('map'), mapG = mapEl.getContext('2d');
const DE = [[7.0, 53.3], [7.2, 53.62], [8.0, 53.72], [8.5, 53.56], [8.9, 53.9], [8.6, 54.3], [8.9, 54.6], [8.6, 54.9], [9.4, 54.83], [9.95, 54.78], [10.1, 54.48], [10.8, 54.32], [11.15, 54.42], [10.9, 53.98],
  [11.5, 54.05], [12.1, 54.18], [12.5, 54.45], [13.1, 54.35], [13.4, 54.66], [13.72, 54.55], [13.6, 54.16], [14.2, 53.95], [14.4, 53.3], [14.15, 52.85], [14.6, 52.6], [14.75, 52.1], [14.6, 51.8], [15.0, 51.3],
  [14.8, 50.85], [14.3, 50.9], [13.5, 50.65], [12.9, 50.35], [12.2, 50.3], [12.1, 50.1], [12.5, 49.7], [12.9, 49.35], [13.4, 48.95], [13.8, 48.75], [13.45, 48.55], [13.0, 48.25], [12.8, 47.95], [13.05, 47.65],
  [12.95, 47.48], [12.5, 47.65], [11.6, 47.5], [11.1, 47.4], [10.5, 47.55], [10.2, 47.3], [9.7, 47.55], [9.0, 47.7], [8.6, 47.65], [8.2, 47.6], [7.6, 47.58], [7.55, 48.0], [7.8, 48.6], [8.2, 48.97],
  [7.45, 49.15], [6.85, 49.2], [6.35, 49.47], [6.5, 49.8], [6.15, 50.2], [6.4, 50.35], [6.0, 50.75], [6.05, 51.05], [5.95, 51.25], [6.2, 51.5], [5.9, 51.85], [6.6, 51.9], [6.8, 52.1], [7.05, 52.35], [6.7, 52.5],
  [7.05, 52.65], [7.2, 53.0]].map(([lo, la]) => [300 + (lo - 5.8) * 82 * 0.629, 500 + (55.1 - la) * 82]);
const inDE = (x, y) => {let c = false; for (let i = 0, j = DE.length - 1; i < DE.length; j = i++) {const [xi, yi] = DE[i], [xj, yj] = DE[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c;} return c;};
const CITIES = [[13.4, 52.5], [10.0, 53.55], [11.58, 48.14], [6.96, 50.94], [8.68, 50.11], [9.18, 48.78], [7.2, 51.48], [12.37, 51.34], [13.74, 51.05], [9.73, 52.37], [11.08, 49.45], [8.8, 53.08], [6.78, 51.23], [8.47, 49.49]];
const DOTS = []; {let sd = 5; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647, gs = () => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(2 * PI * r());
  while (DOTS.length < 4756) {let x, y; if (r() < 0.62) {x = 300 + r() * 480; y = 500 + r() * 650;} else {const [lo, la] = CITIES[Math.floor(r() * CITIES.length)]; x = 300 + (lo - 5.8 + gs() * 0.32) * 82 * 0.629; y = 500 + (55.1 - la + gs() * 0.22) * 82;}
    if (inDE(x, y)) DOTS.push([x, y, 6.9 + 2.5 * Math.pow(r(), 0.8)]);}}
function mapAt(v) {const a = Math.min(sm(seg(v, 6.55, 6.95)), 1 - sm(seg(v, 9.95, 10.35))); mapEl.style.opacity = a; if (a <= 0) return; mapG.clearRect(0, 0, W, H);
  const dr = sm(seg(v, 6.55, 7.3)); mapG.save(); mapG.lineJoin = 'round'; mapG.shadowColor = 'rgba(80,205,255,0.9)'; mapG.shadowBlur = 18; mapG.strokeStyle = '#bff1ff'; mapG.lineWidth = 4;
  mapG.fillStyle = 'rgba(30,60,90,0.28)'; mapG.beginPath(); const n = Math.max(2, Math.round(DE.length * dr)); DE.slice(0, n).forEach(([x, y], i) => i ? mapG.lineTo(x, y) : mapG.moveTo(x, y)); if (dr >= 1) {mapG.closePath(); mapG.fill();} mapG.stroke(); mapG.restore();
  mapG.fillStyle = '#ff3b47'; for (const [x, y, t] of DOTS) {const u = seg(v, t, t + 0.2); if (u <= 0) continue; mapG.globalAlpha = u; mapG.beginPath(); mapG.arc(x, y, 1.9 + 1.6 * (1 - u), 0, 2 * PI); mapG.fill();} mapG.globalAlpha = 1;}
const BLINK = [['L', 16.5, 19.8], ['R', 22.9, 26.2], ['R', 50.6, 54.2], ['L', 59.2, 61.8]];
const blinkAt = v => {for (const [k, a, b] of BLINK) if (v >= a && v < b) return ((v - a) * 1.5) % 1 < 0.5 ? k : ''; return '';};
const pulse = (p, c, w) => Math.max(0, 1 - Math.abs(p - c) / w);
function lightsAt(v) {const hz = sm(clamp(Math.sin(v * 2 * PI * 1.35) * 3 + 0.5)); for (const h of HZ) {h.m.emissiveIntensity = 0.05 + hz * 4; h.g.material.opacity = hz * 0.9;}
  const p = (v * 1.6) % 1, l = Math.max(pulse(p, 0.05, 0.07), pulse(p, 0.21, 0.07)), r = Math.max(pulse(p, 0.55, 0.07), pulse(p, 0.71, 0.07));
  [l, r].forEach((k, i) => {BLU[i].m.emissiveIntensity = 0.1 + k * 6; BLU[i].g.material.opacity = k; BLU[i].g.scale.setScalar(0.9 + k * 0.9);}); BLU.L.intensity = (l + r) * 10;
  const z = camZ(v), tk = sm(clamp((TSK[0] + 2 - z) / 5)) * (1 - sm(clamp((TSK[1] + 3 - z) / 5))); B.hemi.intensity = 1.35 * (1 - 0.6 * tk); B.dusk.intensity = 1.1 * (1 - 0.85 * tk);}

// ------------------------------------------------------------------ HUD und Handy
const HSP = [[0, 63], [2.7, 63], [4.6, 48], [31.2, 48], [34.0, 60], [35.7, 60], [36.4, 65], [38.9, 65], [39.5, 74], [45.4, 74], [47.0, 48], [51.0, 48], [55.0, 0], [58.7, 0], [61.6, 40], [69.5, 40], [73.5, 20], [END_V + 1, 16]];
const hudSpeed = v => {for (let i = 0; i < HSP.length - 1; i++) {const [a, sa] = HSP[i], [b, sb] = HSP[i + 1]; if (v <= b) return Math.round(lerp(sa, sb, sm(seg(v, a, b))));} return HSP[HSP.length - 1][1];};
let lastHud = '';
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
  lightsAt(v); copAt(v); lettersAt(v); fotoAt(v); mapAt(v);
  const sp = hudSpeed(v), bk = blinkAt(v), hk = sp + bk; if (hk !== lastHud) {C.hud.set(sp, 50, bk); lastHud = hk;} phoneAt(v);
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
// Kollisionsprüfung: unser Auto gegen Lieferwagen, Polizeiauto, Polizist und Gegenverkehr; Fußgänger gegen Geräte und Fahrzeuge am Rand; Autos, die außerhalb der Straße sichtbar wären; Texte, die aus dem Bild ragen
window.CHECK = (step = 0.1) => {const out = {hits: [], walkers: [], cars: [], text: [], info: {P2Z, camEnd: camZ(END_V).toFixed(1), gaps: HS.gaps, tunnel: [TSK[0], TSK[1], tAtZ(TSK[0]).toFixed(2), tAtZ(TSK[1]).toFixed(2)]}};
  const BOX = [['Stativ', 4.2, 5.4, -31.1, -29.9], ['Anhänger', 4.1, 5.5, -39.4, -35.9], ['Säule 2', 4.1, 5.1, P2Z - 0.4, P2Z + 0.4], ['Schild 2', 3.9, 4.3, P2Z + 12.4, P2Z + 12.8],
    ['Lieferwagen', 0.75, 2.75, -48.45, -42.95], ['Polizeiauto', 3.48, 6.32, -155.3, -150.7], ['Paketbote', 3.6, 4.3, -48.0, -47.2]];
  for (let v = -0.15; v <= END_V; v += step) {setT(v); const cz = camZ(v), mx = cam.position.x + 0.4, me = [mx - 0.95, mx + 0.95, cz - 2.45, cz + 2.05];
    const hit = (nm, b) => {if (me[0] < b[1] && me[1] > b[0] && me[2] < b[3] && me[3] > b[2]) out.hits.push([v.toFixed(2), nm]);};
    for (const [nm, x0, x1, z0, z1] of BOX.slice(4)) hit(nm, [x0, x1, z0, z1]); const cp = COP.obj.position; hit('Polizist', [cp.x - 0.3, cp.x + 0.3, cp.z - 0.3, cp.z + 0.3]);
    for (const c of CARS) {const L = c.name.startsWith('Bus') ? 12 : c.name.startsWith('Transporter') ? 5.5 : 4.6, z = c.obj.position.z; hit(c.name, [c.x - 1.3, c.x + 1.3, z - L / 2, z + L / 2]);
      if (z < -255 && cz - z < 175) out.cars.push([v.toFixed(2), c.name, z.toFixed(1), (cz - z).toFixed(1)]);}
    for (const w of WALK) {const p = w.e.obj?.position; if (!p) continue; for (const [nm, x0, x1, z0, z1] of BOX) if (p.x > x0 - 0.35 && p.x < x1 + 0.35 && p.z > z0 - 0.35 && p.z < z1 + 0.35) out.walkers.push([v.toFixed(2), w.e.name, nm]);}
    for (const el of [titleEl, numEl, subEl, srcEl]) {if (+el.style.opacity < 0.05) continue; const r = el.getBoundingClientRect(); if (r.right > W - 40 || r.left < 40) out.text.push([v.toFixed(2), el.id, Math.round(r.left), Math.round(r.right)]);}}
  return out;};
setT(+(Q.get('t') ?? 2.7));
B.render();
