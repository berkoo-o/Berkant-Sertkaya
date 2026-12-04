// Gutschein: drei helle Stiltests (04.12.2026, Rückmeldung des Nutzers zu den dunklen Tests: „wirkt billig“, „mach selber paar Styl“).
// Vorbild sind die Looks, die gut ankamen (Inflation: Knolling, Steuergeld und Autokosten: helle Morgen-Miniatur): hell, klar, viele echte Alltagsdinge.
// hell.html?s=1  Knolling: Geschenktisch von oben auf Mint-Papier, harte Sonnenschatten
//          ?s=2  Puppenhaus: Wohnzimmer an Weihnachten als aufgeschnittenes Modell, Morgensonne durchs Fenster
//          ?s=3  Winter-Schaufenster: Geschenkeladen in einer verschneiten Einkaufsstraße als Miniatur
// &pr=<pixel ratio> (Standbilder 1,5, Tests 0,75)
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 96px "Inter Tight"', '900 96px "Inter Tight"'].map(f => document.fonts.load(f)));
const Q = new URLSearchParams(location.search), SN = +(Q.get('s') || 1), PR = +(Q.get('pr') || 1);
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B, REDS = '#E01E2B';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u;
let seed = 5; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, rep) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);} return t;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const rb = (w, h, d, r = 0.01, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0003, Math.min(r, w / 2 - 0.0003, h / 2 - 0.0003, d / 2 - 0.0003)));
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...o});
const add = (par, geo, m, x = 0, y = 0, z = 0, sh = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const grain = (base, n, a, rep) => tex(1024, 1024, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < n; i++) {g.fillStyle = R() < 0.5 ? `rgba(255,255,255,${a})` : `rgba(60,40,10,${a})`; g.fillRect(R() * w, R() * h, 1 + R() * 2.5, 1 + R() * 2.5);}}, rep);
const NZ = (() => {const t = tex(512, 512, g => {g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 30000; i++) {const v = R() < 0.5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},0.3)`; g.fillRect(R() * 512, R() * 512, 1 + R() * 2, 1 + R() * 2);}}, [1, 1]); t.colorSpace = THREE.NoColorSpace; return t;})();
const DOT = tex(64, 64, (g) => {const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.5, 'rgba(255,255,255,0.7)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64);});

// ------------------------------------------------------------------ renderer and overlay
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(PR); renderer.setSize(W, H); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 200);
const comp = new EffectComposer(renderer); comp.setPixelRatio(PR); comp.setSize(W, H);
const overlay = (bg, title, sub) => {document.body.className = 'light'; const st = document.body.style;
  st.setProperty('--bg', `rgba(${bg},.8)`); st.setProperty('--bg8', `rgba(${bg},.55)`); st.setProperty('--bg3', `rgba(${bg},.22)`); st.setProperty('--bg4', `rgba(${bg},.3)`);
  document.getElementById('title').textContent = title; const s = document.getElementById('sub'); s.textContent = sub;
  s.style.textShadow = `0 0 2px rgba(${bg},1),0 0 6px rgba(${bg},.95),0 0 14px rgba(${bg},.85),0 0 26px rgba(${bg},.6)`;
  document.getElementById('src').textContent = 'Quelle: §§ 195, 199 BGB, Verbraucherzentrale · Modell vereinfacht';};
const voucherTex = (w = 1400, h = 700) => tex(w, h, (g) => {g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#1f6f6a'; g.fillRect(0, 0, w * 0.3, h); g.fillStyle = 'rgba(255,255,255,0.12)'; for (let i = 0; i < 14; i++) {g.beginPath(); g.arc(w * 0.15, h * 0.5, 30 + i * 34, 0, 7); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.13)'; g.stroke();}
  // a little gift icon on the coloured stub
  g.fillStyle = '#f3e6c9'; g.fillRect(w * 0.15 - 70, h * 0.5 - 40, 140, 110); g.fillRect(w * 0.15 - 82, h * 0.5 - 72, 164, 40); g.fillStyle = '#1f6f6a'; g.fillRect(w * 0.15 - 9, h * 0.5 - 72, 18, 142);
  g.strokeStyle = '#f3e6c9'; g.lineWidth = 14; g.beginPath(); g.ellipse(w * 0.15 - 34, h * 0.5 - 92, 34, 20, 0.3, 0, 7); g.stroke(); g.beginPath(); g.ellipse(w * 0.15 + 34, h * 0.5 - 92, 34, 20, -0.3, 0, 7); g.stroke();
  g.setLineDash([16, 14]); g.strokeStyle = '#b9b2a3'; g.lineWidth = 5; g.beginPath(); g.moveTo(w * 0.3 + 2, 30); g.lineTo(w * 0.3 + 2, h - 30); g.stroke(); g.setLineDash([]);
  T2(g, 'GUTSCHEIN', w * 0.65, h * 0.24, '800 110px "Inter Tight"', '#1f6f6a'); T2(g, '50 €', w * 0.65, h * 0.52, '900 230px "Inter Tight"', '#24242c');
  T2(g, 'Frohe Weihnachten 2026', w * 0.65, h * 0.78, '500 50px Poppins', '#6d675c'); T2(g, 'Nr. 2026-1224-0815', w * 0.65, h * 0.9, '500 30px Poppins', '#a39c8f');});

// ================================================================== 1: Knolling auf Mint-Papier
if (SN === 1) {
  overlay('199,232,216', 'Dein Gutschein läuft ab', 'Ein Gutschein ohne Datum gilt drei Jahre.');
  renderer.toneMapping = THREE.NeutralToneMapping; scene.environmentIntensity = 0.3; scene.background = new THREE.Color(0xb7e0cf);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb7e0cf, 1.25));
  const sun = new THREE.DirectionalLight(0xfff4e0, 3.1); sun.position.set(-1.5, 3.2, -1.1); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 1.5; sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.004;
  Object.assign(sun.shadow.camera, {left: -0.5, right: 0.5, top: 0.5, bottom: -0.5, near: 1, far: 7}); scene.add(sun);
  add(scene, new THREE.PlaneGeometry(4, 4).rotateX(-PI / 2), M(0xffffff, {map: grain('#b7e0cf', 40000, 0.05, [3, 3]), roughness: 0.95}), 0, 0, 0, false);
  const S = scene;
  // tear-off calendar: Heiligabend 2026
  {const G = grp(S, -0.15, 0, -0.112); add(G, rb(0.112, 0.024, 0.112, 0.002), [M(0xf4f1e9), M(0xf4f1e9), M(0xffffff, {map: tex(800, 800, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
      g.fillStyle = '#2b7a72'; g.fillRect(0, 0, w, 236); T2(g, 'DEZEMBER', w / 2, 118, '800 88px "Inter Tight"', '#ffffff'); T2(g, '2026', w / 2, 188, '600 52px "Inter Tight"', '#d6efe9');
      T2(g, '24', w / 2, 470, '900 330px "Inter Tight"', '#24242c'); T2(g, 'Donnerstag · Heiligabend', w / 2, 700, '500 46px Poppins', '#6d675c');}), roughness: 0.85}), M(0xf4f1e9), M(0xf4f1e9), M(0xf4f1e9)], 0, 0.012, 0);
    add(G, new THREE.BoxGeometry(0.114, 0.005, 0.007), M(0x2a2a30, {roughness: 0.4, metalness: 0.5}), 0, 0.026, -0.0525);}
  // gift box with ribbon and bow
  {const G = grp(S, 0.012, 0, -0.112); const pap = M(0xffffff, {map: tex(512, 512, (g, w, h) => {g.fillStyle = '#26456f'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,0.85)';
      for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {const cx = x * 64 + (y % 2) * 32 + 16, cy = y * 64 + 24; g.beginPath(); for (let k = 0; k < 10; k++) {const r = k % 2 ? 4 : 10, a = k * PI / 5 - PI / 2; g.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);} g.fill();}}), roughness: 0.6});
    add(G, rb(0.124, 0.07, 0.124, 0.004), pap, 0, 0.035, 0); const rib = M(0xf1e3c2, {roughness: 0.35, metalness: 0.15});
    add(G, new THREE.BoxGeometry(0.02, 0.0718, 0.1255), rib, 0, 0.0352, 0); add(G, new THREE.BoxGeometry(0.1255, 0.0718, 0.02), rib, 0, 0.0352, 0);
    // bow seen from above: two teardrop loops with a shaded inner fold, a knot and two tails with a V cut
    const tear = (L, Wd) => {const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(L * 0.25, Wd * 0.75, L * 0.85, Wd, L, 0); sh.bezierCurveTo(L * 0.85, -Wd, L * 0.25, -Wd * 0.75, 0, 0); return sh;};
    for (const a of [0.55, 0.55 + PI]) {const b = add(G, new THREE.ExtrudeGeometry(tear(0.046, 0.026), {depth: 0.006, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.003, bevelSegments: 4, curveSegments: 24}), rib, 0, 0.074, 0);
      b.rotation.set(-PI / 2, 0, a); const f = add(G, new THREE.ExtrudeGeometry(tear(0.026, 0.012), {depth: 0.001, bevelEnabled: false, curveSegments: 20}), M(0xcdb88d, {roughness: 0.6}), Math.cos(a) * 0.014, 0.0845, -Math.sin(a) * 0.014, false); f.rotation.set(-PI / 2, 0, a);}
    add(G, new THREE.SphereGeometry(0.011, 20, 14), rib, 0, 0.081, 0).scale.set(1, 0.7, 1.15);
    for (const a of [-0.95, -2.2]) {const sh = new THREE.Shape(); sh.moveTo(0, -0.006); sh.lineTo(0.05, -0.008); sh.lineTo(0.044, 0); sh.lineTo(0.05, 0.008); sh.lineTo(0, 0.006); sh.closePath();
      const t = add(G, new THREE.ExtrudeGeometry(sh, {depth: 0.0015, bevelEnabled: false}), rib, 0, 0.0718, 0); t.rotation.set(-PI / 2, 0, a);}
    }
  // tape roll
  {const prof = [[0.026, 0], [0.037, 0], [0.037, 0.019], [0.026, 0.019]].map(p => new THREE.Vector2(...p)); add(S, new THREE.LatheGeometry([...prof, prof[0]], 64), M(0xe9e2cf, {roughness: 0.25, transparent: true, opacity: 0.92}), 0.157, 0, -0.13);
    const core = [[0.022, 0], [0.026, 0], [0.026, 0.0195], [0.022, 0.0195]].map(p => new THREE.Vector2(...p)); add(S, new THREE.LatheGeometry([...core, core[0]], 64), M(0xb08a5a, {roughness: 0.9}), 0.157, 0, -0.13);}
  // envelope with the voucher pulled half out
  {const G = grp(S, -0.075, 0, 0.042); add(G, new THREE.BoxGeometry(0.23, 0.004, 0.118), M(0xffffff, {map: tex(920, 472, (g, w, h) => {g.fillStyle = '#d2ad7c'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 9000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.06)' : 'rgba(80,50,20,0.07)'; g.fillRect(R() * w, R() * h, 2, 1 + R() * 3);}
      g.strokeStyle = 'rgba(90,60,30,0.35)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(w / 2, h * 0.55); g.lineTo(w, 0); g.stroke();}), roughness: 0.9}), 0, 0.002, 0);
    const v = add(G, new THREE.BoxGeometry(0.2, 0.0016, 0.1), [M(0xfbf8f0), M(0xfbf8f0), M(0xffffff, {map: voucherTex(), roughness: 0.55}), M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0)], 0.012, 0.0052, -0.048); v.rotation.y = 0.0;}
  // scissors
  {const G = grp(S, 0.168, 0, 0.035); const steel = M(0xd6dbe1, {roughness: 0.22, metalness: 1}), grip = M(0x2c2f36, {roughness: 0.5});
    for (const s of [-1, 1]) {const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(s * 0.011, -0.004); sh.lineTo(s * 0.004, -0.1); sh.lineTo(0, -0.104); sh.closePath();
      const b = add(G, new THREE.ExtrudeGeometry(sh, {depth: 0.0018, bevelEnabled: false}), steel, 0, s > 0 ? 0.0036 : 0.0018, 0); b.rotation.x = PI / 2;
      const r = add(G, new THREE.TorusGeometry(0.018, 0.0055, 12, 32), grip, s * 0.017, 0.006, 0.036); r.rotation.x = PI / 2; r.scale.set(0.8, 1.15, 1);
      add(G, new THREE.BoxGeometry(0.007, 0.006, 0.02), grip, s * 0.009, 0.005, 0.012).rotation.y = s * 0.45;}
    add(G, new THREE.CylinderGeometry(0.0035, 0.0035, 0.008, 16), steel, 0, 0.004, 0);}
  // red pen: the red thread (it will circle the date)
  {const G = grp(S, -0.125, 0, 0.162); G.rotation.y = 0; const body = M(RED, {roughness: 0.35});
    add(G, new THREE.CylinderGeometry(0.0085, 0.0085, 0.11, 32).rotateZ(PI / 2), body, 0, 0.0085, 0); add(G, new THREE.CylinderGeometry(0.0092, 0.0092, 0.045, 32).rotateZ(PI / 2), M(0xb5141f, {roughness: 0.3}), -0.07, 0.0092, 0);
    add(G, new THREE.BoxGeometry(0.03, 0.002, 0.004), M(0xb5141f), -0.075, 0.0186, 0); add(G, new THREE.CylinderGeometry(0.0086, 0.0086, 0.026, 32).rotateZ(PI / 2), M(0xf2f2f2, {roughness: 0.5}), 0.025, 0.0086, 0);
    add(G, new THREE.ConeGeometry(0.0085, 0.014, 32).rotateZ(-PI / 2), M(0x2a2a30), 0.062, 0.0085, 0);}
  // star cookies with icing
  {const star = (ro, ri) => {const s = new THREE.Shape(); for (let k = 0; k < 10; k++) {const r = k % 2 ? ri : ro, a = k * PI / 5 - PI / 2; k ? s.lineTo(Math.cos(a) * r, Math.sin(a) * r) : s.moveTo(Math.cos(a) * r, Math.sin(a) * r);} s.closePath(); return s;};
    [[0.012, 0.16, 0.2], [0.066, 0.168, -0.3], [0.04, 0.122, 0.9]].forEach(([x, z, r]) => {const G = grp(S, x, 0, z, r);
      const c = add(G, new THREE.ExtrudeGeometry(star(0.024, 0.012), {depth: 0.006, bevelEnabled: true, bevelThickness: 0.0025, bevelSize: 0.002, bevelSegments: 3}), M(0xd49a58, {roughness: 0.85, bumpMap: NZ, bumpScale: 0.6}), 0, 0.0025, 0); c.rotation.x = -PI / 2;
      const i = add(G, new THREE.ExtrudeGeometry(star(0.02, 0.0095), {depth: 0.0012, bevelEnabled: true, bevelThickness: 0.0008, bevelSize: 0.0008, bevelSegments: 2}), M(0xfbf6ee, {roughness: 0.6}), 0, 0.0108, 0); i.rotation.x = -PI / 2;});}
  // ribbon spool
  {add(S, new THREE.CylinderGeometry(0.036, 0.036, 0.018, 48), M(0x6fa58f, {roughness: 0.4, sheen: 1}), 0.165, 0.009, 0.155); add(S, new THREE.CylinderGeometry(0.04, 0.04, 0.003, 48), M(0xf4efe3, {roughness: 0.8}), 0.165, 0.0195, 0.155);
    add(S, new THREE.CylinderGeometry(0.012, 0.012, 0.0035, 32), M(0xb7e0cf), 0.165, 0.0215, 0.155, false);
    add(S, new THREE.BoxGeometry(0.06, 0.0008, 0.012), M(0x6fa58f, {roughness: 0.4}), 0.13, 0.0004, 0.2);}
  // fir sprigs at two corners (needles as one instanced mesh)
  {const NE = new THREE.InstancedMesh(new THREE.BoxGeometry(0.0016, 0.0012, 0.016), M(0x2f6a46, {roughness: 0.7}), 1400); NE.castShadow = true; let n = 0; const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    const sprig = (x0, z0, ang, len) => {const dx = Math.cos(ang), dz = Math.sin(ang); add(S, new THREE.CylinderGeometry(0.0016, 0.0022, len, 8).rotateZ(PI / 2), M(0x6b4a2b), x0 + dx * len / 2, 0.003, z0 + dz * len / 2).rotation.y = -ang;
      for (let i = 0; i < 230 && n < 1400; i++) {const u = i / 230, s = (i % 2 ? 1 : -1), a = ang + s * (0.9 + R() * 0.4), x = x0 + dx * u * len, z = z0 + dz * u * len, r = 0.008 * (1 - u * 0.4);
        e.set(0, -a + PI / 2, 0); q.setFromEuler(e); m4.compose(V3(x + Math.cos(a) * r, 0.004 + R() * 0.003, z + Math.sin(a) * r), q, V3(1, 1, 1 - u * 0.35)); NE.setMatrixAt(n++, m4);}};
    sprig(-0.245, -0.205, 0.55, 0.15); sprig(-0.235, -0.16, 0.15, 0.11); sprig(0.25, 0.235, PI + 0.5, 0.15); sprig(0.25, 0.19, PI + 0.1, 0.1); NE.count = n; S.add(NE);}
  cam.fov = 22; cam.updateProjectionMatrix(); cam.up.set(0, 0, -1); cam.position.set(0, 2.2, 0.018); cam.lookAt(0, 0, 0.018);
  comp.addPass(new RenderPass(scene, cam));
}

// ================================================================== shared: people (build as in the Steuergeld city)
const SKIN = [0xf1c8a6, 0xd8a47f, 0x9c6b4e];
const P = {hip: 0.95, thigh: 0.44, shin: 0.44, foot: 0.07, torso: 0.6, sw: 0.4, hw: 0.1, limb: 0.06, upper: 0.32, fore: 0.29, head: 0.12, neck: 0.07, depth: 0.22};
function human(par, x, y, z, ry, o) {const G = grp(par, x, y, z, ry), HP = grp(G, 0, P.hip, 0);
  const skin = M(o.skin ?? SKIN[0], {roughness: 0.6}), shirt = M(o.shirt, {roughness: 0.85}), pants = M(o.pants, {roughness: 0.85}), shoe = M(o.shoes ?? 0x2a2a2e, {roughness: 0.6}), hair = M(o.hair ?? 0x3b2a20, {roughness: 0.75});
  const legs = [-1, 1].map(s => {const L = grp(HP, s * P.hw, 0, 0); add(L, new THREE.CapsuleGeometry(P.limb * 1.15, P.thigh, 6, 12), pants, 0, -P.thigh / 2, 0);
    const K = grp(L, 0, -P.thigh, 0); add(K, new THREE.CapsuleGeometry(P.limb, P.shin, 6, 12), pants, 0, -P.shin / 2, 0);
    const F = grp(K, 0, -P.shin, 0); add(F, rb(P.limb * 2.3, P.foot, P.limb * 3.9, P.foot * 0.45), shoe, 0, -P.foot / 2, P.limb * 0.8); return {L, K, F};});
  add(HP, new THREE.SphereGeometry(P.sw * 0.42, 16, 12), pants, 0, 0.01, 0).scale.set(1, 0.55, P.depth / (P.sw * 0.84));
  const TJ = grp(HP, 0, 0, 0);
  {const prof = [[0, 0.78], [0.1, 0.82], [0.35, 0.78], [0.6, 0.86], [0.82, 0.92], [0.93, 0.8], [0.985, 0.48], [1, 0.05]].map(([y, r]) => new THREE.Vector2(r * P.sw / 2, y * P.torso));
    add(TJ, new THREE.LatheGeometry(prof, 24), shirt, 0, 0, 0).scale.z = P.depth / (P.sw * 0.92);
    if (o.coat) add(TJ, new THREE.LatheGeometry(prof.map(v => new THREE.Vector2(v.x * 1.07, v.y * 1.0)).concat([new THREE.Vector2(0.21, -0.32), new THREE.Vector2(0.0, -0.32)]).sort((a, b) => a.y - b.y), 24), M(o.coat, {roughness: 0.85}), 0, 0.01, 0).scale.z = P.depth / (P.sw * 0.86);}
  add(TJ, new THREE.CylinderGeometry(P.head * 0.32, P.head * 0.36, P.neck + 0.05, 12), skin, 0, P.torso + P.neck / 2 - 0.01, 0);
  if (o.scarf) add(TJ, new THREE.TorusGeometry(P.head * 0.42, 0.035, 10, 20).rotateX(PI / 2), M(o.scarf, {roughness: 0.9}), 0, P.torso + 0.02, 0);
  const HJ = grp(TJ, 0, P.torso + P.neck + P.head * 0.92, 0), h = P.head;
  add(HJ, new THREE.SphereGeometry(h, 24, 18), skin).scale.set(1, 1.06, 0.97);
  for (const s of [-1, 1]) add(HJ, new THREE.SphereGeometry(h * 0.1, 10, 8), M(0x2a2228, {roughness: 0.3}), s * h * 0.34, h * 0.03, h * 0.9, false).scale.set(1, 1.15, 0.6);
  add(HJ, new THREE.SphereGeometry(h * 1.05, 24, 14, 0, PI * 2, 0, PI * 0.5), hair, 0, h * 0.04, -h * 0.06).rotation.x = -0.3;
  if (o.hat) {add(HJ, new THREE.SphereGeometry(h * 1.1, 20, 12, 0, PI * 2, 0, PI * 0.5), M(o.hat, {roughness: 0.95}), 0, h * 0.12, 0); add(HJ, new THREE.SphereGeometry(h * 0.3, 12, 10), M(0xf4efe6, {roughness: 1}), 0, h * 1.2, 0);}
  const arms = [-1, 1].map(s => {const S = grp(TJ, s * (P.sw / 2 - P.limb * 0.2), P.torso - P.limb * 1.7, 0); add(S, new THREE.SphereGeometry(P.limb * 1.1, 12, 10), o.coat ? M(o.coat) : shirt);
    add(S, new THREE.CapsuleGeometry(P.limb * 0.98, P.upper, 6, 12), o.coat ? M(o.coat) : shirt, 0, -P.upper / 2, 0); const E = grp(S, 0, -P.upper, 0);
    add(E, new THREE.CapsuleGeometry(P.limb * 0.86, P.fore, 6, 12), o.coat ? M(o.coat) : shirt, 0, -P.fore / 2, 0);
    const Hd = grp(E, 0, -P.fore, 0); add(Hd, new THREE.SphereGeometry(P.limb * 1.08, 12, 10), skin, 0, -P.limb * 0.4, 0).scale.set(0.9, 1.1, 0.75);
    S.rotation.z = s * 0.08; return {S, E, Hd};});
  return {G, HP, TJ, HJ, legs, arms};}
const giftBox = (par, x, z, w, h, d, col, ribC, ry = 0) => {const G = grp(par, x, 0, z, ry); add(G, rb(w, h, d, Math.min(w, d) * 0.04), M(col, {roughness: 0.55}), 0, h / 2, 0);
  const rib = M(ribC, {roughness: 0.35, metalness: 0.1}), rw = Math.min(w, d) * 0.14; add(G, new THREE.BoxGeometry(rw, h * 1.004, d * 1.01), rib, 0, h / 2, 0); add(G, new THREE.BoxGeometry(w * 1.01, h * 1.004, rw), rib, 0, h / 2, 0);
  for (const a of [0.7, 0.7 + PI]) {const b = add(G, new THREE.TorusGeometry(rw * 0.95, rw * 0.3, 10, 24), rib, Math.cos(a) * rw * 0.8, h + rw * 0.35, Math.sin(a) * rw * 0.8); b.rotation.set(PI / 2 - 0.5, 0, a); b.scale.set(1, 0.6, 1.3);}
  return G;};

// ================================================================== 2: Puppenhaus-Wohnzimmer
if (SN === 2) {
  overlay('242,236,226', 'Dein Gutschein läuft ab', 'Ein Gutschein ohne Datum gilt drei Jahre.');
  scene.background = tex(16, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#f3eee6'); gr.addColorStop(1, '#e3dbcf'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  scene.environmentIntensity = 0.45; renderer.toneMappingExposure = 1.0;
  scene.add(new THREE.HemisphereLight(0xfff3e4, 0xb9a98f, 0.9));
  const sun = new THREE.DirectionalLight(0xffe6c4, 3.2); sun.position.set(-3.8, 7.5, 5.0); sun.target.position.set(0.0, 0, -0.3); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 3; sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02;
  Object.assign(sun.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20}); scene.add(sun, sun.target);
  {const wl = new THREE.PointLight(0xfff0d8, 1.6, 3.2, 2); wl.position.set(1.0, 1.6, -1.2); scene.add(wl);}
  const fill = new THREE.DirectionalLight(0xeaf0ff, 0.6); fill.position.set(6, 4, 3); fill.castShadow = false; fill.shadow.mapSize.set(2048, 2048); fill.shadow.radius = 8; Object.assign(fill.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20}); scene.add(fill);
  const RX0 = -2.1, RX1 = 2.1, RZ0 = -1.7, RZ1 = 1.6, WH = 2.6, WT = 0.14;
  const ROOM = grp(scene, 0, 0, 0);
  // the model's base and floor boards
  add(ROOM, rb(RX1 - RX0 + 0.5, 0.3, RZ1 - RZ0 + 0.4, 0.06), M(0xf3efe7, {roughness: 0.8}), 0.2 - 0.25 + 0.05 + (RX0 + RX1) / 2 - 0.0, -0.15, (RZ0 + RZ1) / 2 + 0.05);
  const woodT = tex(1024, 1024, (g, w, h) => {const n = 8; for (let i = 0; i < n; i++) {const c = 150 + R() * 30; g.fillStyle = `rgb(${c + 40},${c},${c - 50})`; g.fillRect(0, i * h / n, w, h / n);
      for (let k = 0; k < 120; k++) {g.strokeStyle = `rgba(90,55,25,${0.05 + R() * 0.08})`; g.lineWidth = 1 + R() * 2; const y = i * h / n + R() * h / n; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (R() - 0.5) * 8, w * 0.6, y + (R() - 0.5) * 8, w, y); g.stroke();}
      g.fillStyle = 'rgba(60,35,15,0.5)'; g.fillRect(0, i * h / n, w, 3); g.fillRect(((i * 0.37) % 1) * w, i * h / n, 3, h / n);}}, [2, 3]);
  add(ROOM, new THREE.BoxGeometry(RX1 - RX0, 0.04, RZ1 - RZ0), M(0xffffff, {map: woodT, roughness: 0.5}), (RX0 + RX1) / 2, 0.02, (RZ0 + RZ1) / 2);
  // walls (back wall with a window opening, left wall), the cut edges show the wall thickness
  const wallT = tex(512, 512, (g, w, h) => {g.fillStyle = '#e9e1d3'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(150,130,100,0.13)'; g.lineWidth = 10; for (let x = 0; x < w; x += 64) {g.beginPath(); g.moveTo(x + 20, 0); g.lineTo(x + 20, h); g.stroke();}}, [6, 3]);
  const wallM = M(0xffffff, {map: wallT, roughness: 0.92}), cutM = M(0xf7f4ee, {roughness: 0.9}), skirt = M(0xf7f4ee, {roughness: 0.5});
  const WX0 = 0.45, WX1 = 1.55, WY0 = 0.95, WY1 = 2.15;
  const wpart = (x0, x1, y0, y1) => add(ROOM, new THREE.BoxGeometry(x1 - x0, y1 - y0, WT), [cutM, cutM, cutM, cutM, wallM, cutM], (x0 + x1) / 2, 0.04 + (y0 + y1) / 2, RZ0 - WT / 2);
  wpart(RX0 - WT, WX0, 0, WH); wpart(WX1, RX1, 0, WH); wpart(WX0, WX1, 0, WY0); wpart(WX0, WX1, WY1, WH);
  add(ROOM, new THREE.BoxGeometry(WT, WH, RZ1 - RZ0 + WT), [wallM, cutM, cutM, cutM, cutM, cutM], RX0 - WT / 2, 0.04 + WH / 2, (RZ0 + RZ1) / 2 - WT / 2);
  add(ROOM, new THREE.BoxGeometry(RX1 - RX0, 0.1, 0.02), skirt, (RX0 + RX1) / 2, 0.09, RZ0 + 0.01); add(ROOM, new THREE.BoxGeometry(0.02, 0.1, RZ1 - RZ0), skirt, RX0 + 0.01, 0.09, (RZ0 + RZ1) / 2);
  // window: frame, cross, sill, thin glass, and the snowy garden outside
  {const fr = M(0xfbfaf7, {roughness: 0.4}); const fz = RZ0 - WT / 2;
    for (const [w, h, x, y] of [[WX1 - WX0, 0.07, (WX0 + WX1) / 2, WY0 + 0.035], [WX1 - WX0, 0.07, (WX0 + WX1) / 2, WY1 - 0.035], [0.07, WY1 - WY0, WX0 + 0.035, (WY0 + WY1) / 2], [0.07, WY1 - WY0, WX1 - 0.035, (WY0 + WY1) / 2], [0.045, WY1 - WY0, (WX0 + WX1) / 2, (WY0 + WY1) / 2], [WX1 - WX0, 0.045, (WX0 + WX1) / 2, WY0 + (WY1 - WY0) * 0.62]])
      add(ROOM, new THREE.BoxGeometry(w, h, 0.08), fr, x, 0.04 + y, fz);
    add(ROOM, rb(WX1 - WX0 + 0.16, 0.04, 0.22, 0.01), fr, (WX0 + WX1) / 2, 0.04 + WY0 - 0.02, RZ0 + 0.06);
    add(ROOM, new THREE.PlaneGeometry(WX1 - WX0, WY1 - WY0), new THREE.MeshPhysicalMaterial({color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.12, envMapIntensity: 0.6}), (WX0 + WX1) / 2, 0.04 + (WY0 + WY1) / 2, fz, false);
    // outside: sky, snow, fir trees
    const OUT = grp(scene, 0, 0, 0);
    add(OUT, new THREE.PlaneGeometry(9, 5), new THREE.MeshBasicMaterial({map: tex(16, 256, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9cc3e6'); gr.addColorStop(0.7, '#dfeaf3'); gr.addColorStop(1, '#f4f1ea'); g.fillStyle = gr; g.fillRect(0, 0, w, h);}), toneMapped: false}), 1.0, 2.0, -5.2, false);
    add(OUT, new THREE.PlaneGeometry(9, 4).rotateX(-PI / 2), M(0xf7f9fc, {roughness: 0.9}), 1.0, 0.3, -3.6, false);
    for (const [x, z, s] of [[0.2, -3.4, 1.0], [1.3, -4.1, 1.3], [2.1, -3.2, 0.8], [-0.4, -4.4, 1.2], [2.8, -4.6, 1.4]]) {const T = grp(OUT, x, 0.3, z); for (let k = 0; k < 3; k++) {add(T, new THREE.ConeGeometry(0.5 * s * (1 - k * 0.25), 0.8 * s, 14), M(0x3d6b4f, {roughness: 0.9}), 0, (0.5 + k * 0.45) * s, 0, false); add(T, new THREE.ConeGeometry(0.5 * s * (1 - k * 0.25) * 0.8, 0.3 * s, 14), M(0xf4f7fb, {roughness: 0.8}), 0, (0.78 + k * 0.45) * s, 0, false);}}}
  // rug
  add(ROOM, new THREE.CylinderGeometry(1.05, 1.05, 0.012, 64), M(0xffffff, {map: tex(1024, 1024, (g, w, h) => {const c = w / 2; [['#c96f4a', 1], ['#f1e6d2', 0.9], ['#d99b63', 0.62], ['#f1e6d2', 0.55], ['#2f6a64', 0.22], ['#f1e6d2', 0.17]].forEach(([col, r]) => {g.fillStyle = col; g.beginPath(); g.arc(c, c, c * r, 0, 7); g.fill();});
    g.strokeStyle = 'rgba(120,70,40,0.4)'; g.setLineDash([8, 10]); g.lineWidth = 6; g.beginPath(); g.arc(c, c, c * 0.76, 0, 7); g.stroke();}), roughness: 1}), -0.35, 0.046, 0.15);
  // sofa against the back wall
  {const G = grp(ROOM, -1.05, 0.04, -1.2); const fab = M(0x3e6e72, {roughness: 0.95, bumpMap: NZ, bumpScale: 0.4});
    add(G, rb(2.0, 0.3, 0.88, 0.06), fab, 0, 0.27, 0); add(G, rb(2.0, 0.55, 0.22, 0.08), fab, 0, 0.62, -0.33); for (const s of [-1, 1]) add(G, rb(0.2, 0.55, 0.88, 0.07), fab, s * 0.9, 0.42, 0);
    for (const s of [-1, 1]) add(G, rb(0.8, 0.14, 0.66, 0.06), fab, s * 0.4, 0.48, 0.08);
    for (const [x, c, r] of [[-0.62, 0xd9a441, 0.25], [0.6, 0xefe6d6, -0.2]]) {const p = add(G, rb(0.42, 0.4, 0.13, 0.08), M(c, {roughness: 0.95}), x, 0.72, -0.16); p.rotation.set(-0.25, r, 0);}
    for (const x of [-0.92, 0.92]) for (const z of [-0.36, 0.36]) add(G, new THREE.CylinderGeometry(0.025, 0.018, 0.12, 10), M(0x6b4a2b, {roughness: 0.5}), x, 0.06, z);}
  // coffee table with the voucher, a mug and a candle
  const TB = grp(ROOM, -0.45, 0.04, 0.05);
  {const oak = M(0xffffff, {map: woodT, roughness: 0.45}); add(TB, rb(1.15, 0.05, 0.62, 0.02), oak, 0, 0.42, 0);
    for (const x of [-0.5, 0.5]) for (const z of [-0.24, 0.24]) add(TB, new THREE.CylinderGeometry(0.025, 0.02, 0.4, 10), M(0x5e4128, {roughness: 0.5}), x, 0.2, z);
    const v = add(TB, new THREE.BoxGeometry(0.3, 0.003, 0.15), [M(0xfbf8f0), M(0xfbf8f0), M(0xffffff, {map: voucherTex(), roughness: 0.5}), M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0)], 0.12, 0.447, 0.08); v.rotation.y = -0.25;
    add(TB, new THREE.BoxGeometry(0.32, 0.004, 0.17), M(0xd2ad7c, {roughness: 0.9}), 0.1, 0.446, -0.02).rotation.y = 0.15;
    add(TB, new THREE.CylinderGeometry(0.05, 0.045, 0.11, 24), M(0xf4efe6, {roughness: 0.3}), -0.32, 0.5, -0.05); add(TB, new THREE.TorusGeometry(0.03, 0.009, 8, 16), M(0xf4efe6, {roughness: 0.3}), -0.37, 0.5, -0.05).rotation.y = PI / 2;
    add(TB, new THREE.CylinderGeometry(0.04, 0.04, 0.09, 20), M(0xf6f0e2, {roughness: 0.7}), -0.12, 0.49, -0.16); add(TB, new THREE.SphereGeometry(0.012, 10, 8), new THREE.MeshBasicMaterial({color: 0xffc070, toneMapped: false}), -0.12, 0.555, -0.16, false).scale.y = 1.8;
    const cl = new THREE.PointLight(0xffb060, 0.25, 1.5, 2); cl.position.set(-0.12, 0.6, -0.16); TB.add(cl);}
  // Christmas tree with warm lights and gifts underneath (no red: red only for the red thread)
  {const G = grp(ROOM, 1.4, 0.04, -0.75); add(G, new THREE.CylinderGeometry(0.22, 0.18, 0.26, 20), M(0xe9e0d0, {roughness: 0.8}), 0, 0.13, 0); add(G, new THREE.CylinderGeometry(0.05, 0.06, 0.3, 10), M(0x6b4a2b), 0, 0.35, 0);
    const nd = M(0x2f5f45, {roughness: 0.9, bumpMap: NZ, bumpScale: 1.5, flatShading: true});
    for (let k = 0; k < 5; k++) add(G, new THREE.ConeGeometry(0.62 - k * 0.11, 0.62, 18, 3), nd, 0, 0.62 + k * 0.33, 0);
    add(G, new THREE.OctahedronGeometry(0.08), M(0xe2b54a, {roughness: 0.25, metalness: 0.8, emissive: 0x7a5410, emissiveIntensity: 0.4}), 0, 2.27, 0);
    const bulbM = new THREE.MeshBasicMaterial({color: new THREE.Color(0xffd08a).multiplyScalar(1.6), toneMapped: false});
    for (let i = 0; i < 70; i++) {const u = i / 70, y = 0.5 + u * 1.65, r = (0.62 - (y - 0.5) / 1.65 * 0.55) * 0.92, a = i * 2.4; add(G, new THREE.SphereGeometry(0.015, 8, 6), bulbM, Math.cos(a) * r, y, Math.sin(a) * r, false);}
    const orn = [0xe2b54a, 0xf2ead8, 0x6fa58f, 0x2f4f7a]; for (let i = 0; i < 26; i++) {const u = R(), y = 0.55 + u * 1.5, r = (0.62 - (y - 0.5) / 1.65 * 0.55) * 0.97, a = R() * PI * 2; add(G, new THREE.SphereGeometry(0.038, 16, 12), M(orn[i % 4], {roughness: 0.2, metalness: 0.6}), Math.cos(a) * r, y - 0.05, Math.sin(a) * r);}
    const tl = new THREE.PointLight(0xffc27a, 1.2, 3, 2); tl.position.set(0.3, 1.2, 0.5); G.add(tl);
    giftBox(ROOM, 0.95, -0.35, 0.36, 0.26, 0.3, 0x2f6a64, 0xf1e3c2, 0.3); giftBox(ROOM, 1.35, -0.2, 0.28, 0.2, 0.28, 0xe2b54a, 0xf6f0e2, -0.2); giftBox(ROOM, 1.75, -0.35, 0.3, 0.34, 0.26, 0xf1e8d6, 0x2f6a64, 0.5); giftBox(ROOM, 1.2, 0.12, 0.22, 0.15, 0.2, 0x2f4f7a, 0xe2b54a, 0.9);}
  // shelf with books, floor lamp, wall calendar, picture, plant
  {const G = grp(ROOM, RX0 + 0.2, 0.04, 0.45, 0); const wd = M(0xf3efe7, {roughness: 0.6}); add(G, new THREE.BoxGeometry(0.34, 1.7, 0.03), wd, 0, 0.85, -0.6); add(G, new THREE.BoxGeometry(0.34, 1.7, 0.03), wd, 0, 0.85, 0.6);
    for (let k = 0; k < 5; k++) add(G, new THREE.BoxGeometry(0.34, 0.03, 1.2), wd, 0, 0.02 + k * 0.42, 0);
    const bc = [0x2f4f7a, 0xd9a441, 0x3e6e72, 0xefe6d6, 0x8a6a4a, 0x6fa58f, 0x2c2f36]; for (let k = 0; k < 4; k++) {let z = -0.56; while (z < 0.5) {const w = 0.035 + R() * 0.03, h = 0.24 + R() * 0.1; if (R() < 0.12) {z += 0.06; continue;} add(G, new THREE.BoxGeometry(0.22, h, w), M(bc[Math.floor(R() * 7)], {roughness: 0.8}), 0.02, 0.035 + k * 0.42 + h / 2, z + w / 2); z += w + 0.004;}}}
  {const G = grp(ROOM, -1.85, 0.04, -0.45); add(G, new THREE.CylinderGeometry(0.15, 0.17, 0.03, 24), M(0x2c2f36, {roughness: 0.4, metalness: 0.6}), 0, 0.015, 0); add(G, new THREE.CylinderGeometry(0.015, 0.015, 1.55, 10), M(0x2c2f36, {metalness: 0.6, roughness: 0.4}), 0, 0.79, 0);
    add(G, new THREE.CylinderGeometry(0.16, 0.24, 0.26, 32, 1, true), M(0xf6eedd, {roughness: 0.9, side: THREE.DoubleSide, emissive: 0xffd9a0, emissiveIntensity: 0.6}), 0, 1.62, 0, false);
    const ll = new THREE.PointLight(0xffd2a0, 0.8, 3, 2); ll.position.set(0, 1.55, 0); G.add(ll);}
  const CAL = grp(ROOM, 0.02, 0.04 + 1.62, RZ0 + 0.012);
  add(CAL, new THREE.BoxGeometry(0.44, 0.6, 0.012), [M(0xf4f1e9), M(0xf4f1e9), M(0xf4f1e9), M(0xf4f1e9), M(0xffffff, {map: tex(440, 600, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#2b7a72'; g.fillRect(0, 0, w, 210); T2(g, 'DEZEMBER', w / 2, 80, '800 64px "Inter Tight"', '#fff'); T2(g, '2026', w / 2, 150, '600 46px "Inter Tight"', '#d6efe9');
    for (let d = 0; d < 31; d++) {const c = (d + 1) % 7, r = Math.floor((d + 1) / 7); T2(g, String(d + 1), 40 + c * 60, 260 + r * 66, d === 23 ? '800 30px "Inter Tight"' : '500 28px Poppins', d === 23 ? '#2b7a72' : '#555');}}), roughness: 0.85}), M(0xf4f1e9)], 0, 0, 0);
  add(CAL, new THREE.CylinderGeometry(0.008, 0.008, 0.2, 8).rotateZ(PI / 2), M(0x2c2f36, {metalness: 0.7, roughness: 0.3}), 0, 0.31, 0.01);
  {const F = grp(ROOM, -1.05, 0.04 + 1.65, RZ0 + 0.02); add(F, new THREE.BoxGeometry(0.9, 0.6, 0.035), M(0x2c2f36, {roughness: 0.5}), 0, 0, 0);
    add(F, new THREE.PlaneGeometry(0.8, 0.5), M(0xffffff, {map: tex(800, 500, (g, w, h) => {g.fillStyle = '#efe7d8'; g.fillRect(0, 0, w, h); g.fillStyle = '#d9a441'; g.beginPath(); g.arc(w * 0.68, h * 0.38, 60, 0, 7); g.fill();
      g.fillStyle = '#3e6e72'; g.beginPath(); g.moveTo(0, h); g.lineTo(w * 0.3, h * 0.45); g.lineTo(w * 0.55, h * 0.8); g.lineTo(w * 0.75, h * 0.55); g.lineTo(w, h); g.fill();}), roughness: 0.7}), 0, 0, 0.019);}
  {const G = grp(ROOM, -1.8, 0.04, 1.2); add(G, new THREE.CylinderGeometry(0.17, 0.13, 0.34, 20), M(0xd8cbb6, {roughness: 0.7}), 0, 0.17, 0); for (let i = 0; i < 14; i++) {const a = i * 2.4, l = add(G, new THREE.SphereGeometry(0.16, 10, 8), M(0x4f7d4a, {roughness: 0.8}), Math.cos(a) * 0.12, 0.5 + R() * 0.35, Math.sin(a) * 0.12); l.scale.set(0.45, 1.3, 0.2); l.rotation.set(R() - 0.5, a, Math.cos(a) * 0.5);}}
  // a person on the sofa with the voucher
  {const p = human(ROOM, -1.45, 0.04 + 0.5 - P.hip, -1.08, 0, {shirt: 0xd9a441, pants: 0x2f4f7a, hair: 0x5a3a24, skin: SKIN[0]});
    for (const L of p.legs) {L.L.rotation.x = -PI / 2 + 0.08; L.K.rotation.x = PI / 2 - 0.08;}
    for (const A of p.arms) {A.S.rotation.x = -0.55; A.E.rotation.x = -1.05;} p.HJ.rotation.x = 0.28; p.TJ.rotation.x = -0.06;}
  {const c = add(ROOM, new THREE.BoxGeometry(0.21, 0.1, 0.004), [M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0), M(0xffffff, {map: voucherTex(), roughness: 0.5}), M(0xfbf8f0)], -1.45, 0.04 + 1.0, -0.62); c.rotation.x = -0.55;}
  // camera: three-quarter view from the front right, as in a dollhouse
  cam.fov = 30; cam.updateProjectionMatrix(); cam.position.set(4.9, 4.5, 9.0); cam.lookAt(0.05, 0.95, -0.1);
  comp.addPass(new RenderPass(scene, cam));
}

// ================================================================== 3: Winter-Schaufenster
if (SN === 3) {
  overlay('226,232,239', 'Dein Gutschein läuft ab', 'Ein Gutschein ohne Datum gilt drei Jahre.');
  scene.background = new THREE.Color(0xdfe5ec); scene.fog = new THREE.Fog(0xdfe5ec, 40, 80); scene.environmentIntensity = 0.5; renderer.toneMappingExposure = 1.0;
  scene.add(new THREE.HemisphereLight(0xeef3fb, 0xa8b0bc, 0.75));
  const sun = new THREE.DirectionalLight(0xffd2a0, 3.4); sun.position.set(-9, 8, 7); sun.target.position.set(0, 0, 0); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 4; sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.03;
  Object.assign(sun.shadow.camera, {left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40}); scene.add(sun, sun.target);
  const snowM = M(0xf7f9fc, {roughness: 0.8, bumpMap: NZ, bumpScale: 0.5});
  // sidewalk, curb, street with slush
  const paverT = tex(512, 512, (g, w, h) => {g.fillStyle = '#c9c6c0'; g.fillRect(0, 0, w, h); const n = 8, s = w / n; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {g.fillStyle = `rgba(${R() < 0.5 ? 255 : 0},${R() < 0.5 ? 255 : 0},${R() < 0.5 ? 255 : 0},0.04)`; g.fillRect(x * s, y * s, s, s);}
    g.strokeStyle = 'rgba(90,85,80,0.35)'; g.lineWidth = 3; for (let i = 0; i <= n; i++) {g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, h); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke();}
    for (let i = 0; i < 260; i++) {g.fillStyle = `rgba(250,252,255,${0.4 + R() * 0.5})`; g.beginPath(); g.arc(R() * w, R() * h, 3 + R() * 14, 0, 7); g.fill();}}, [8, 2.5]);
  add(scene, new THREE.BoxGeometry(24, 0.15, 4.2), [M(0xb9b6b0), M(0xb9b6b0), M(0xffffff, {map: paverT, roughness: 0.75}), M(0xb9b6b0), M(0xb9b6b0), M(0xb9b6b0)], 0, 0.075, 2.1);
  add(scene, new THREE.BoxGeometry(24, 0.17, 0.22), M(0xd2d0cc, {roughness: 0.7}), 0, 0.085, 4.3);
  add(scene, new THREE.PlaneGeometry(24, 8).rotateX(-PI / 2), M(0x5d6068, {roughness: 0.35, bumpMap: NZ, bumpScale: 0.4}), 0, 0.0, 8.3, false);
  add(scene, rb(24, 0.12, 0.5, 0.05), snowM, 0, 0.06, 4.75);
  // the building: cream plaster, shop on the ground floor, two windows above; neighbours left and right
  const plaster = (c) => M(0xffffff, {map: grain(c, 25000, 0.05, [3, 3]), roughness: 0.95});
  const FW = 7.0, GF = 3.8, UF = 3.2, FD = 0.4;
  const B = grp(scene, 0, 0, 0);
  const wall = (x0, x1, y0, y1, m, z = 0) => add(B, new THREE.BoxGeometry(x1 - x0, y1 - y0, FD), m, (x0 + x1) / 2, (y0 + y1) / 2, z - FD / 2);
  const pm = plaster('#dcb46e');
  const SX0 = -3.0, SX1 = 0.9, SY0 = 0.55, SY1 = 3.0, DX0 = 1.6, DX1 = 2.8, DY1 = 2.75;   // shop window, door
  wall(-FW / 2, SX0, 0, GF, pm); wall(SX1, DX0, 0, GF, pm); wall(DX1, FW / 2, 0, GF, pm); wall(SX0, SX1, 0, SY0, plaster('#b89458')); wall(SX0, SX1, SY1, GF, pm); wall(DX0, DX1, DY1, GF, pm);
  wall(-FW / 2, FW / 2, GF, GF + UF, pm); add(B, rb(FW + 0.3, 0.3, FD + 0.3, 0.04), M(0xf7f2e8), 0, GF + UF + 0.15, -FD / 2 + 0.1);
  {const sh = new THREE.Shape(); sh.moveTo(-FW / 2 - 0.3, 0); sh.lineTo(FW / 2 + 0.3, 0); sh.lineTo(0, 2.6); sh.closePath(); const rg = new THREE.ExtrudeGeometry(sh, {depth: 4.2, bevelEnabled: false}); rg.translate(0, GF + UF + 0.3, -4.4);
    add(B, rg, M(0x4a4f58, {roughness: 0.7})); const sg = new THREE.ExtrudeGeometry(sh, {depth: 4.3, bevelEnabled: false}); sg.scale(1.0, 0.94, 1); sg.translate(0, GF + UF + 0.42, -4.42); add(B, sg, snowM);
    add(B, new THREE.BoxGeometry(0.5, 1.6, 0.5), M(0x9a6a4a, {roughness: 0.9}), 2.0, GF + UF + 2.2, -2.2); add(B, rb(0.62, 0.12, 0.62, 0.04), snowM, 2.0, GF + UF + 3.05, -2.2);}
  add(B, rb(FW + 0.1, 0.16, 0.18, 0.03), M(0xf7f2e8), 0, GF, 0.06); add(B, rb(FW + 0.1, 0.07, 0.24, 0.03), snowM, 0, GF + 0.1, 0.08);
  // shop sign on the fascia between window top and the cornice
  add(B, rb(3.6, 0.5, 0.08, 0.02), M(0x1f6f6a, {roughness: 0.5}), (SX0 + SX1) / 2, (SY1 + GF) / 2 - 0.02, 0.04);
  add(B, new THREE.PlaneGeometry(3.4, 0.4), M(0xffffff, {map: tex(1360, 160, (g, w, h) => {g.clearRect(0, 0, w, h); T2(g, 'GESCHENKE  &  PAPETERIE', w / 2, h / 2 + 4, '800 92px "Inter Tight"', '#f6efe0');}), transparent: true, roughness: 0.5}), (SX0 + SX1) / 2, (SY1 + GF) / 2 - 0.02, 0.082, false);
  // shop window: frame, glass, warm interior with shelves, gifts and a big voucher poster
  const fr = M(0x24343a, {roughness: 0.4, metalness: 0.3});
  for (const [w, h, x, y] of [[SX1 - SX0 + 0.12, 0.1, (SX0 + SX1) / 2, SY0], [SX1 - SX0 + 0.12, 0.1, (SX0 + SX1) / 2, SY1], [0.1, SY1 - SY0, SX0, (SY0 + SY1) / 2], [0.1, SY1 - SY0, SX1, (SY0 + SY1) / 2], [0.07, SY1 - SY0, (SX0 + SX1) / 2, (SY0 + SY1) / 2]]) add(B, new THREE.BoxGeometry(w, h, 0.12), fr, x, y, -0.06);
  add(B, rb(SX1 - SX0 + 0.3, 0.07, 0.3, 0.02), snowM, (SX0 + SX1) / 2, SY0 + 0.06, 0.08);
  add(B, new THREE.PlaneGeometry(SX1 - SX0, SY1 - SY0), new THREE.MeshPhysicalMaterial({color: 0xffffff, roughness: 0.04, transparent: true, opacity: 0.1, envMapIntensity: 1.0}), (SX0 + SX1) / 2, (SY0 + SY1) / 2, -0.07, false);
  const IN = grp(B, 0, 0, -0.1), inM = M(0xe6cfaa, {roughness: 0.9});
  add(IN, new THREE.BoxGeometry(SX1 - SX0, SY1 - SY0, 0.02), inM, (SX0 + SX1) / 2, (SY0 + SY1) / 2, -1.6); add(IN, new THREE.BoxGeometry(SX1 - SX0, 0.02, 1.6), M(0xc9a57a, {roughness: 0.7}), (SX0 + SX1) / 2, SY0 + 0.05, -0.8);
  add(IN, new THREE.BoxGeometry(0.02, SY1 - SY0, 1.6), inM, SX0 + 0.06, (SY0 + SY1) / 2, -0.8); add(IN, new THREE.BoxGeometry(SX1 - SX0, 0.02, 1.6), inM, (SX0 + SX1) / 2, SY1 - 0.06, -0.8);
  const shopL = new THREE.PointLight(0xffd7a0, 2.6, 5, 2); shopL.position.set((SX0 + SX1) / 2, SY1 - 0.35, -0.7); IN.add(shopL);
  const shopL2 = new THREE.PointLight(0xffe2b8, 1.2, 4, 2); shopL2.position.set((SX0 + SX1) / 2, SY0 + 0.8, -0.25); IN.add(shopL2);
  for (const [x, y] of [[-2.3, 1.35], [-0.2, 1.35]]) {add(IN, new THREE.BoxGeometry(1.3, 0.04, 0.45), M(0xfaf6ee, {roughness: 0.5}), x, y, -1.3);}
  giftBox(IN, -2.55, -1.3, 0.3, 0.24, 0.26, 0x2f6a64, 0xf1e3c2, 0.2).position.y = 1.37; giftBox(IN, -2.05, -1.3, 0.24, 0.32, 0.22, 0xd9a441, 0xf6f0e2, -0.2).position.y = 1.37;
  giftBox(IN, 0.15, -1.3, 0.3, 0.2, 0.26, 0x2f4f7a, 0xe2b54a, 0.4).position.y = 1.37; giftBox(IN, -0.45, -1.3, 0.2, 0.26, 0.2, 0xf1e8d6, 0x2f6a64, 0).position.y = 1.37;
  giftBox(IN, -2.4, -0.45, 0.5, 0.38, 0.42, 0xd9a441, 0x2f6a64, 0.3).position.y = SY0 + 0.06; giftBox(IN, -1.85, -0.35, 0.34, 0.26, 0.3, 0xf1e8d6, 0x2f4f7a, -0.4).position.y = SY0 + 0.06;
  giftBox(IN, 0.35, -0.45, 0.42, 0.3, 0.36, 0x2f6a64, 0xe2b54a, -0.25).position.y = SY0 + 0.06;
  {const ST = grp(IN, -1.05, SY0 + 0.06, -0.55); add(ST, new THREE.BoxGeometry(0.05, 1.05, 0.05), M(0x5e4128), 0, 0.52, -0.1); const p = add(ST, new THREE.BoxGeometry(0.95, 0.62, 0.03), [M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0), M(0xffffff, {map: tex(950, 620, (g, w, h) => {g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h);
      T2(g, 'Gutscheine', w / 2, 92, '800 96px "Inter Tight"', '#1f6f6a'); T2(g, 'das perfekte Geschenk', w / 2, 172, '500 44px Poppins', '#6d675c');
      g.save(); g.translate(w / 2, 400); g.rotate(-0.06); g.drawImage(voucherTex(1400, 700).image, -300, -150, 600, 300); g.restore();}), roughness: 0.6}), M(0xfbf8f0)], 0, 1.0, -0.05); p.rotation.x = -0.08;}
  // door with glass, handle and a wreath
  for (const [w, h, x, y] of [[DX1 - DX0 + 0.1, 0.1, (DX0 + DX1) / 2, DY1], [0.1, DY1, DX0, DY1 / 2], [0.1, DY1, DX1, DY1 / 2]]) add(B, new THREE.BoxGeometry(w, h, 0.12), fr, x, y, -0.06);
  add(B, new THREE.BoxGeometry(DX1 - DX0 - 0.1, DY1 - 0.1, 0.06), M(0x24343a, {roughness: 0.4}), (DX0 + DX1) / 2, DY1 / 2, -0.22);
  add(B, new THREE.PlaneGeometry(DX1 - DX0 - 0.4, DY1 - 0.9), M(0xf6d9a8, {emissive: 0xffd49a, emissiveIntensity: 0.7, roughness: 0.2}), (DX0 + DX1) / 2, DY1 / 2 + 0.25, -0.185, false);
  add(B, new THREE.CylinderGeometry(0.02, 0.02, 0.35, 10), M(0xd8c08a, {metalness: 1, roughness: 0.3}), DX0 + 0.22, 1.1, -0.15);
  add(B, new THREE.TorusGeometry(0.24, 0.07, 10, 28), M(0x2f5f45, {roughness: 0.9, bumpMap: NZ, bumpScale: 2}), (DX0 + DX1) / 2, 2.0, -0.12);
  add(B, rb(DX1 - DX0 + 0.5, 0.15, 0.6, 0.03), M(0xb9b6b0, {roughness: 0.7}), (DX0 + DX1) / 2, 0.225, 0.3);
  // fairy lights along the window top and two small potted firs by the door
  const bulb = new THREE.MeshBasicMaterial({color: new THREE.Color(0xffd08a).multiplyScalar(1.5), toneMapped: false});
  for (let i = 0; i <= 40; i++) {const u = i / 40, x = lerp(SX0 - 0.1, DX1 + 0.1, u), y = SY1 + 0.14 - Math.abs(Math.sin(u * PI * 5)) * 0.12; add(B, new THREE.SphereGeometry(0.025, 8, 6), bulb, x, y, 0.12, false);}
  for (const x of [DX0 - 0.35, DX1 + 0.35]) {const G = grp(B, x, 0.15, 0.35); add(G, new THREE.CylinderGeometry(0.2, 0.16, 0.38, 16), M(0x3a3d44, {roughness: 0.5}), 0, 0.19, 0);
    for (let k = 0; k < 3; k++) add(G, new THREE.ConeGeometry(0.34 - k * 0.08, 0.5, 14), M(0x2f5f45, {roughness: 0.9, flatShading: true}), 0, 0.6 + k * 0.28, 0); add(G, new THREE.ConeGeometry(0.16, 0.18, 14), snowM, 0, 1.25, 0);
    for (let i = 0; i < 16; i++) {const y = 0.5 + R() * 0.75, r = (0.34 - (y - 0.4) * 0.3) * 0.95, a = R() * 6.28; add(G, new THREE.SphereGeometry(0.018, 6, 5), bulb, Math.cos(a) * r, y, Math.sin(a) * r, false);}}
  // upper floor windows with curtains and snowy sills
  for (const x of [-2.0, 0.0, 2.0]) {const G = grp(B, x, GF + 0.6, 0); add(G, new THREE.BoxGeometry(1.1, 1.7, 0.04), M(0x5d7183, {roughness: 0.08, metalness: 0.5}), 0, 0.85, 0.02);
    for (const [w, h, xx, y] of [[1.2, 0.08, 0, 0], [1.2, 0.08, 0, 1.7], [0.08, 1.7, -0.56, 0.85], [0.08, 1.7, 0.56, 0.85], [0.05, 1.7, 0, 0.85]]) add(G, new THREE.BoxGeometry(w, h, 0.08), M(0xfbfaf7, {roughness: 0.4}), xx, y, 0.06);
    for (const s of [-1, 1]) add(G, new THREE.BoxGeometry(0.26, 1.5, 0.02), M(0xf3e9d8, {roughness: 1}), s * 0.39, 0.88, 0.05);
    add(G, rb(1.35, 0.06, 0.26, 0.02), M(0xf7f2e8), 0, -0.04, 0.0); add(G, rb(1.3, 0.08, 0.24, 0.03), snowM, 0, 0.03, 0.02);}
  // neighbours
  {const L = grp(scene, -FW / 2 - 3.0, 0, -0.3); add(L, new THREE.BoxGeometry(6, 8.2, 0.4), plaster('#b9c6c2'), 0, 4.1, -0.2); add(L, rb(6.2, 0.14, 0.7, 0.04), snowM, 0, 8.25, -0.1);
    for (const y of [1.0, 4.6]) for (const x of [1.2, 2.6]) {add(L, new THREE.BoxGeometry(1.0, 1.6, 0.1), M(0x6c7f8f, {roughness: 0.1, metalness: 0.5}), x, y + 0.8, 0.02); add(L, rb(1.2, 0.08, 0.24, 0.02), snowM, x, y - 0.02, 0.1);}
    const Rr = grp(scene, FW / 2 + 3.0, 0, -0.2); add(Rr, new THREE.BoxGeometry(6, 9.0, 0.4), plaster('#d9b99a'), 0, 4.5, -0.2); add(Rr, rb(6.2, 0.14, 0.7, 0.04), snowM, 0, 9.05, -0.1);
    for (const y of [1.0, 4.8]) for (const x of [-2.6, -1.2]) {add(Rr, new THREE.BoxGeometry(1.0, 1.6, 0.1), M(0x6c7f8f, {roughness: 0.1, metalness: 0.5}), x, y + 0.8, 0.02); add(Rr, rb(1.2, 0.08, 0.24, 0.02), snowM, x, y - 0.02, 0.1);}}
  // street lamp, bench, people
  {const G = grp(scene, -3.9, 0.15, 3.7); const dm = M(0x2c3238, {roughness: 0.5, metalness: 0.5}); add(G, new THREE.CylinderGeometry(0.06, 0.09, 4.6, 12), dm, 0, 2.3, 0);
    add(G, new THREE.CylinderGeometry(0.22, 0.12, 0.45, 6), M(0xfff1d0, {emissive: 0xffd9a0, emissiveIntensity: 0.6, roughness: 0.3}), 0, 4.75, 0); add(G, new THREE.ConeGeometry(0.3, 0.22, 6), dm, 0, 5.08, 0); add(G, new THREE.ConeGeometry(0.26, 0.12, 6), snowM, 0, 5.2, 0);}
  {const p = human(scene, -1.6, 0.15, 1.3, PI + 0.25, {shirt: 0x2f4f7a, coat: 0x2f4f7a, pants: 0x2c2f36, hair: 0x5a3a24, scarf: 0xd9a441, hat: 0xd9a441});
    p.arms[0].S.rotation.x = -0.25; p.arms[1].S.rotation.x = 0.15;}
  {const p = human(scene, 2.6, 0.15, 2.4, -PI / 2 - 0.15, {shirt: 0x6b4a3a, coat: 0x8a6a4a, pants: 0x3a3d44, hair: 0x2a2228, scarf: 0x3e6e72});
    p.legs[0].L.rotation.x = 0.35; p.legs[1].L.rotation.x = -0.35; p.legs[1].K.rotation.x = 0.3; p.arms[0].S.rotation.x = -0.3; p.arms[1].S.rotation.x = 0.3;
    const bag = add(p.arms[1].Hd, rb(0.32, 0.36, 0.12, 0.01), M(0x1f6f6a, {roughness: 0.6}), 0, -0.26, 0); add(p.arms[1].Hd, new THREE.TorusGeometry(0.07, 0.008, 6, 16, PI), M(0x1f6f6a), 0, -0.06, 0);}
  // falling snow
  {const n = 900, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) {p[i * 3] = (R() - 0.5) * 12; p[i * 3 + 1] = R() * 9; p[i * 3 + 2] = R() * 8 - 0.5;}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); scene.add(new THREE.Points(g, new THREE.PointsMaterial({map: DOT, color: 0xffffff, size: 0.045, transparent: true, opacity: 0.9, depthWrite: false})));}
  cam.fov = 26; cam.updateProjectionMatrix(); cam.position.set(12.2, 12.0, 24.6); cam.lookAt(-0.3, 4.1, 0.8);
  comp.addPass(new RenderPass(scene, cam));
  const bk = new BokehPass(scene, cam, {focus: cam.position.distanceTo(V3(-0.8, 2.6, 0.5)), aperture: 0.0006, maxblur: 0.004}); comp.addPass(bk);
}

comp.addPass(new OutputPass());
comp.render();
window.TOTAL = 1; window.renderFrame = () => comp.render();
window.ready = true;
