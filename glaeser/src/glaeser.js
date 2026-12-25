// Rätsel „Welches Glas ist zuerst voll?“ – Look Glas-Studio: helle Wand mit Lochplatte, sechs Gläser auf Regalbrettern, durchsichtige Glasrohre, ein Wasserhahn oben.
// Der rote Faden ist der rote Stopfen im unteren Rohr von Glas 2. Lösung: Glas 5 (Wasser nimmt immer das tiefste offene Rohr).
// Die Wasserstände kommen aus einer kleinen Simulation (sim), damit Steigen, Rohre und Strahlen physikalisch zusammenpassen.
// Alle Zeiten sind Stimm-Zeiten (voice/words.json, sobald die Stimme da ist); im Video beginnt die Stimme bei 0,15 s.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '500 170px Poppins', '600 40px "Inter Tight"', '800 96px "Inter Tight"'].map(f => document.fonts.load(f)));
const Q = new URLSearchParams(location.search), PR = +(Q.get('pr') || 1);
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B, REDS = '#E01E2B';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u), eo = u => 1 - Math.pow(1 - u, 3), ei = u => u * u * u, eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
let seed = 11; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const VO = 0.15, OUT0 = 28.3, END_V = 31.6;   // OUT0 kurz nach „Welche Zahl hattest du?“ (endet 27,95 s)
const WORDS = await fetch('voice/words.json').then(r => r.ok ? r.json() : {words: []}).then(j => j.words).catch(() => []);
const $ = id => document.getElementById(id);
const BG = '241,232,220';
document.body.className = 'light'; {const st = document.body.style; st.setProperty('--bg', `rgba(${BG},.8)`); st.setProperty('--bg8', `rgba(${BG},.55)`); st.setProperty('--bg3', `rgba(${BG},.22)`); st.setProperty('--bg4', `rgba(${BG},.3)`);
  $('sub').style.textShadow = `0 0 2px rgba(${BG},1),0 0 6px rgba(${BG},.95),0 0 14px rgba(${BG},.85),0 0 26px rgba(${BG},.6)`;}

const tex = (w, h, draw, rep) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);} return t;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const rb = (w, h, d, r = 0.01, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0003, Math.min(r, w / 2 - 0.0003, h / 2 - 0.0003, d / 2 - 0.0003)));
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...o});
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};

// ------------------------------------------------------------------ Renderer, Licht, Wand
const renderer = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(PR); renderer.setSize(W, H); renderer.toneMapping = THREE.NeutralToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55; scene.background = new THREE.Color(0xf1e8dc);
const cam = new THREE.PerspectiveCamera(22, W / H, 0.1, 40);
scene.add(new THREE.HemisphereLight(0xfffaf2, 0xd9c8b4, 1.15));
const key = new THREE.DirectionalLight(0xfff3e2, 2.4); key.position.set(-1.6, 2.6, 2.4); key.target.position.set(0, 0.6, -0.14); key.castShadow = true;
key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 6; key.shadow.blurSamples = 16; key.shadow.bias = -0.0003; key.shadow.normalBias = 0.01;
Object.assign(key.shadow.camera, {left: -1.1, right: 1.1, top: 1.1, bottom: -1.1, near: 0.5, far: 7}); scene.add(key, key.target);
const WALLZ = -0.15;
{const peg = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#efe2d1'; g.fillRect(0, 0, w, h); for (let i = 0; i < 30000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(90,60,30,0.04)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}
    for (let y = 32; y < h; y += 64) for (let x = 32; x < w; x += 64) {g.fillStyle = 'rgba(150,118,88,0.30)'; g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,0.35)'; g.beginPath(); g.arc(x + 1.2, y + 1.6, 5.2, PI * 0.1, PI * 0.9); g.fill();}}, [3.2, 3.2]);
  add(scene, new THREE.PlaneGeometry(4, 4), M(0xffffff, {map: peg, roughness: 0.92}), 0, 0.7, WALLZ, false);}
const S = scene;

// ------------------------------------------------------------------ Gläser, Regalbretter, Nummern
const GR = 0.085, GH = 0.25, GB = 0.022, GIN = GH - GB, RIN = GR - 0.0065;   // Außenradius, Höhe, Boden, Innenhöhe, Innenradius
const GL = [[0, 0.82], [-0.26, 0.45], [0.26, 0.45], [-0.5, 0.08], [0, 0.08], [0.5, 0.08]];   // Fuß der Gläser 1 bis 6 (x, y)
const glassM = new THREE.MeshPhysicalMaterial({color: 0xe4edf2, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.3, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 1.6, depthWrite: false, side: THREE.DoubleSide});
const rimM = new THREE.MeshPhysicalMaterial({color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.55, clearcoat: 1, depthWrite: false});
const waterM = new THREE.MeshPhysicalMaterial({color: 0x2f95e0, roughness: 0.12, transparent: true, opacity: 0.86, clearcoat: 0.6, envMapIntensity: 0.9, depthWrite: true});
const surfM = new THREE.MeshPhysicalMaterial({color: 0x86ccff, roughness: 0.06, transparent: true, opacity: 0.92, clearcoat: 1, envMapIntensity: 1.2});
const wood = M(0xdcb68b, {roughness: 0.6}), woodD = M(0xc49a6e, {roughness: 0.65});
const GLS = GL.map(([x, y], i) => {const G = new THREE.Group(); G.position.set(x, y, 0); S.add(G);
  const prof = [V3(0, 0, 0), V3(GR - 0.004, 0, 0), V3(GR, 0.004, 0), V3(GR, GH - 0.002, 0), V3(GR - 0.0032, GH, 0), V3(RIN, GH - 0.002, 0), V3(RIN, GB + 0.004, 0), V3(RIN - 0.004, GB, 0), V3(0, GB, 0)].map(p => new THREE.Vector2(p.x, p.y));
  const glass = add(G, new THREE.LatheGeometry(prof, 64), glassM, 0, 0, 0, false); glass.renderOrder = 3;
  const rim = add(G, new THREE.TorusGeometry(GR - 0.0016, 0.0018, 8, 64).rotateX(PI / 2), rimM, 0, GH - 0.0008, 0, false); rim.renderOrder = 4;
  const base = add(G, new THREE.CylinderGeometry(RIN - 0.002, RIN - 0.002, GB - 0.004, 48), new THREE.MeshPhysicalMaterial({color: 0xeaf4f8, roughness: 0.05, transparent: true, opacity: 0.45, clearcoat: 1, depthWrite: false}), 0, GB / 2, 0, false); base.renderOrder = 3;
  const water = add(G, new THREE.CylinderGeometry(RIN - 0.0008, RIN - 0.0008, 1, 48, 1, true).translate(0, 0.5, 0), waterM, 0, GB, 0, false); water.renderOrder = 1;
  const wbot = add(G, new THREE.CircleGeometry(RIN - 0.0008, 48).rotateX(PI / 2), waterM, 0, GB + 0.0004, 0, false); wbot.renderOrder = 1;
  const surf = add(G, new THREE.CircleGeometry(RIN - 0.0008, 48).rotateX(-PI / 2), surfM, 0, GB, 0, false); surf.renderOrder = 2;
  // Regalbrett mit Nummernschild vorn, Halterung zur Wand
  const sh = add(S, rb(0.25, 0.026, 0.26, 0.006), wood, x, y - 0.013, WALLZ + 0.13); const ap = add(S, rb(0.105, 0.085, 0.014, 0.008), M(0xfbf6ee, {roughness: 0.5}), x, y - 0.06, WALLZ + 0.262);
  const lab = tex(240, 170, (g, w, h) => T2(g, String(i + 1), w / 2, h / 2 + 6, '800 150px "Inter Tight"', '#23232b'));
  add(S, new THREE.PlaneGeometry(0.097, 0.069), new THREE.MeshStandardMaterial({map: lab, transparent: true, roughness: 0.6}), x, y - 0.06, WALLZ + 0.2695, false);
  add(S, rb(0.018, 0.06, 0.12, 0.004), woodD, x - 0.085, y - 0.056, WALLZ + 0.06); add(S, rb(0.018, 0.06, 0.12, 0.004), woodD, x + 0.085, y - 0.056, WALLZ + 0.06);
  return {G, x, y, water, wbot, surf, L: 0};});

// ------------------------------------------------------------------ Rohre: [von, nach, Höhe der Öffnung (Anteil der Innenhöhe), Seite, verstopft]
const PIPES = [[0, 1, 0.30, -1], [0, 2, 0.60, 1], [1, 3, 0.25, -1, true], [1, 4, 0.55, 1], [2, 4, 0.40, -1], [2, 5, 0.20, 1]];
const tubeM = new THREE.MeshPhysicalMaterial({color: 0xd3e0e8, roughness: 0.05, transparent: true, opacity: 0.42, clearcoat: 1, envMapIntensity: 1.5, depthWrite: false});
const gromM = M(0xf4f4f2, {roughness: 0.4}), plugM = M(RED, {roughness: 0.45, emissive: RED, emissiveIntensity: 0.12});
const TR = 0.0125, TRW = 0.0088, TSEG = 160, TRAD = 14;
const holeY = (g, h) => GLS[g].y + GB + h * GIN;
const P = PIPES.map(([a, b, h, side, blocked]) => {const A = GLS[a], B = GLS[b], y0 = holeY(a, h), x0 = A.x + side * (GR + 0.002);
  const ex = B.x + (B.x === 0 ? -side * 0.028 : -side * 0.012), ey = B.y + GH + 0.04;   // Ende über dem Zielglas
  const out = x0 + side * 0.045, r = 0.035;
  const path = new THREE.CurvePath();
  path.add(new THREE.LineCurve3(V3(x0, y0, 0), V3(out, y0, 0)));
  // Bogen: waagerecht hinaus, dann schräg zum Punkt über dem Zielglas, dann senkrecht hinunter
  const mx = ex, my = y0 - Math.abs(ex - out) * 0.35;
  path.add(new THREE.CubicBezierCurve3(V3(out, y0, 0), V3(out + side * 0.06, y0, 0), V3(mx, y0 - 0.02, 0), V3(mx, Math.min(my, y0 - 0.08), 0)));
  path.add(new THREE.LineCurve3(V3(mx, Math.min(my, y0 - 0.08), 0), V3(ex, ey, 0)));
  const geo = new THREE.TubeGeometry(path, TSEG, TR, TRAD, false), tube = add(S, geo, tubeM, 0, 0, 0, false); tube.renderOrder = 5;
  const wgeo = new THREE.TubeGeometry(path, TSEG, TRW, 10, false), w = add(S, wgeo, waterM, 0, 0, 0, false); w.renderOrder = 1; wgeo.setDrawRange(0, 0);
  // Dichtring an der Glaswand, beim verstopften Rohr ein roter Stopfen
  const gr = add(S, new THREE.CylinderGeometry(TR + 0.004, TR + 0.004, 0.012, 24).rotateZ(PI / 2), blocked ? plugM : gromM, x0 + side * 0.004, y0, 0);
  if (blocked) add(S, new THREE.CylinderGeometry(TR - 0.0005, TR + 0.002, 0.036, 24).rotateZ(PI / 2), plugM, x0 + side * 0.026, y0, 0);
  const len = path.getLength(), end = path.getPointAt(1);
  return {a, b, h, side, blocked, path, wgeo, len, end, tube};});

// ------------------------------------------------------------------ Wasserhahn über Glas 1
const TAPX = 0, TAPY = GLS[0].y + GH + 0.13;
const chrome = new THREE.MeshPhysicalMaterial({color: 0xdfe3e8, metalness: 1, roughness: 0.18, envMapIntensity: 1.3});
{add(S, new THREE.CylinderGeometry(0.03, 0.03, 0.02, 32).rotateX(PI / 2), chrome, TAPX, TAPY + 0.05, WALLZ + 0.01);
  add(S, new THREE.CylinderGeometry(0.014, 0.014, 0.15, 24).rotateX(PI / 2), chrome, TAPX, TAPY + 0.05, WALLZ + 0.085);
  const bend = new THREE.CurvePath(); bend.add(new THREE.QuadraticBezierCurve3(V3(TAPX, TAPY + 0.05, WALLZ + 0.16), V3(TAPX, TAPY + 0.05, 0), V3(TAPX, TAPY + 0.005, 0)));
  add(S, new THREE.TubeGeometry(bend, 24, 0.014, 20, false), chrome, 0, 0, 0); add(S, new THREE.CylinderGeometry(0.016, 0.0145, 0.02, 24), chrome, TAPX, TAPY + 0.003, 0);}
const HANDLE = new THREE.Group(); HANDLE.position.set(TAPX, TAPY + 0.075, WALLZ + 0.07); S.add(HANDLE);
add(HANDLE, new THREE.CylinderGeometry(0.008, 0.008, 0.03, 16), chrome, 0, 0, 0); add(HANDLE, rb(0.09, 0.012, 0.016, 0.006), chrome, 0.03, 0.016, 0);

// ------------------------------------------------------------------ Strahlen (fallendes Wasser)
const streamM = new THREE.MeshPhysicalMaterial({color: 0x5db0ec, roughness: 0.1, transparent: true, opacity: 0.85, clearcoat: 1});
const mkStream = r => {const m = add(S, new THREE.CylinderGeometry(r, r * 0.8, 1, 16, 1, true).translate(0, -0.5, 0), streamM, 0, 0, 0, false); m.renderOrder = 1; m.visible = false; return m;};

// ------------------------------------------------------------------ Simulation: Hahn auf, Wasser steigt, fließt immer durch die tiefste offene Öffnung
// Der Hahn öffnet bei „Eins“ und wird bei „Also steigt das Wasser“ weiter aufgedreht (Griff dreht sichtbar nach), damit Glas 5 bei „als erstes voll“ voll ist.
const QK = (Q.get('q') || '7.55,0.074,18.0,18.7,0.34').split(',').map(Number);
const T_ON = QK[0], Q1 = QK[1], TR0 = QK[2], TR1 = QK[3], Q2 = QK[4], GRAV = 9.81, SPEED = 0.55;   // Zufluss in Glas-Anteilen pro Sekunde, Fließgeschwindigkeit im Rohr in m/s
const QF = t => t < T_ON ? 0 : lerp(Q1, Q2, sm(seg(t, TR0, TR1)));
const DT = 1 / 240, NST = Math.ceil((END_V + 1) / DT);
const fallT = d => Math.sqrt(2 * Math.max(0, d) / GRAV);
const TAPFALL = fallT(TAPY - GLS[0].y - GB);
function simulate(tOff) {const lv = GLS.map(() => new Float32Array(NST)), pin = P.map(() => new Float32Array(NST)), L = GLS.map(() => 0);
  const tau = P.map(p => p.len / SPEED + fallT(p.end.y - GLS[p.b].y - GB - 0.06));
  for (let k = 0; k < NST; k++) {const t = k * DT, inflow = GLS.map(() => 0);
    if (t >= T_ON + TAPFALL && t < tOff + TAPFALL) inflow[0] += QF(t - TAPFALL);
    P.forEach((p, j) => {const kk = k - Math.round(tau[j] / DT); if (kk >= 0 && pin[j][kk]) inflow[p.b] += pin[j][kk];});
    GLS.forEach((g, i) => {if (!inflow[i]) return; const open = P.map((p, j) => [p, j]).filter(([p]) => p.a === i && !p.blocked && p.h <= L[i] + 1e-4).sort((x, y) => x[0].h - y[0].h);
      if (open.length) pin[open[0][1]][k] = inflow[i]; else L[i] = Math.min(1, L[i] + inflow[i] * DT);});
    GLS.forEach((g, i) => lv[i][k] = L[i]);}
  return {lv, pin, tau};}
let SIM = simulate(99); const ANS = 4;   // Glas 5
const tFull = (() => {for (let k = 0; k < NST; k++) if (SIM.lv[ANS][k] >= 1) return k * DT; return 99;})();
const T_OFF = (() => {let lo = T_ON, hi = tFull; for (let it = 0; it < 30; it++) {const m = (lo + hi) / 2, s = simulate(m), top = Math.max(...s.lv[ANS]); if (top > 0.965) hi = m; else lo = m;} return lo;})();
SIM = simulate(T_OFF);
const T_DONE = (() => {const a = SIM.lv[ANS]; for (let k = 0; k < NST; k++) if (a[k] >= a[NST - 1] - 1e-4) return k * DT; return 99;})();
const firstPin = j => {const a = SIM.pin[j]; for (let k = 0; k < NST; k++) if (a[k]) return k * DT; return 99;};
const firstLv = (i, l) => {const a = SIM.lv[i]; for (let k = 0; k < NST; k++) if (a[k] >= l) return k * DT; return 99;};
const EV = {rohr12: firstPin(0), stopfen: firstLv(1, P[2].h), rohr25: firstPin(3), an5: firstPin(3) + SIM.tau[3], hahnZu: T_OFF, voll5: T_DONE};
console.log('LOG', JSON.stringify(EV, (k, x) => typeof x === 'number' ? +x.toFixed(2) : x), 'Stände', SIM.lv.map(a => a[NST - 1].toFixed(2)).join(' '));
const kAt = v => clamp(Math.round(v / DT), 0, NST - 1);
const pinRange = j => {const a = SIM.pin[j]; let s = -1, e = -1; for (let k = 0; k < NST; k++) if (a[k]) {if (s < 0) s = k; e = k;} return s < 0 ? null : [s * DT, (e + 1) * DT];};
const PR_ = P.map((p, j) => pinRange(j));
const streams = P.map(() => mkStream(0.0068)), tapStream = mkStream(0.0085);
function waterAt(v) {
  GLS.forEach((g, i) => {const L = SIM.lv[i][kAt(v)], hh = Math.max(1e-4, L * GIN), wob = L > 0.002 ? 0.0012 * Math.sin(v * 9 + i) : 0;
    g.water.visible = g.wbot.visible = g.surf.visible = L > 0.002; g.water.scale.y = hh; g.surf.position.y = GB + hh + wob; g.surf.rotation.z = wob * 0.4;});
  // Wasser in den Rohren: Kopf läuft mit SPEED vor, Ende läuft nach, wenn nichts mehr nachkommt
  P.forEach((p, j) => {const r = PR_[j], idx = p.wgeo.index.count; if (!r) {p.wgeo.setDrawRange(0, 0); streams[j].visible = false; return;}
    const head = clamp((v - r[0]) * SPEED / p.len), tail = clamp((v - r[1]) * SPEED / p.len), per = 10 * 6;
    const s = Math.floor(tail * TSEG) * per, e = Math.ceil(head * TSEG) * per; p.wgeo.setDrawRange(s, Math.max(0, e - s));
    // Strahl vom Rohrende in das Zielglas
    const T0 = r[0] + p.len / SPEED, T1 = r[1] + p.len / SPEED, top = p.end.y - 0.004, B = GLS[p.b], surfY = B.y + GB + SIM.lv[p.b][kAt(v)] * GIN, d = top - surfY;
    if (v < T0 || v > T1 + fallT(d)) {streams[j].visible = false; return;}
    const yb = Math.max(surfY, top - 0.5 * GRAV * (v - T0) ** 2), yt = v > T1 ? Math.max(surfY, top - 0.5 * GRAV * (v - T1) ** 2) : top;
    const fl = SIM.pin[j][kAt(Math.min(v, T1) - p.len / SPEED)], th = clamp(Math.sqrt(fl / Q1), 0.6, 1.3);
    streams[j].visible = yt - yb > 0.002; streams[j].position.set(p.end.x, yt, 0); streams[j].scale.set(th, yt - yb, th);});
  {const top = TAPY - 0.008, surfY = GLS[0].y + GB + SIM.lv[0][kAt(v)] * GIN, T0 = T_ON, T1 = T_OFF;
    if (v < T0 || v > T1 + fallT(top - surfY)) tapStream.visible = false;
    else {const yb = Math.max(surfY, top - 0.5 * GRAV * (v - T0) ** 2), yt = v > T1 ? Math.max(surfY, top - 0.5 * GRAV * (v - T1) ** 2) : top; const th = clamp(Math.sqrt(QF(Math.min(v, T1)) / Q1), 0.6, 1.5); tapStream.visible = yt - yb > 0.002; tapStream.position.set(TAPX, yt, 0); tapStream.scale.set(th, yt - yb, th);}}
  HANDLE.rotation.y = -(0.8 * eio(seg(v, T_ON - 0.35, T_ON)) + 0.7 * eio(seg(v, TR0, TR1))) * (1 - eio(seg(v, T_OFF - 0.3, T_OFF)));}

// ------------------------------------------------------------------ Kamera [t, x, y, Abstand]
const CY = 0.596, CD = 6.75;   // ganzes Bild: alle Gläser, Hahn und Nummern im Bereich zwischen Titel und Untertitel
// nah an Glas 5 bei „Glas fünf ist als erstes voll“, zurück aufs ganze Regal bei „die Gläser drei, vier und sechs bleiben leer“
const KEYS = [[0, 0, CY, CD + 0.15], [5.2, 0, CY, CD], [T_ON + 0.5, 0, CY, CD], [21.4, 0, CY - 0.02, CD - 0.25], [22.8, 0, 0.115, 3.1], [23.9, 0, 0.115, 3.08], [25.1, 0, CY, CD], [END_V + 0.2, 0, CY, CD + 0.2]];
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const a = KEYS[i], b = KEYS[i + 1], u = eio(seg(v, a[0], b[0]));
  const x = lerp(a[1], b[1], u), y = lerp(a[2], b[2], u), d = lerp(a[3], b[3], u); cam.position.set(x, y + d * 0.12, d); cam.lookAt(x, y, 0);}

// ------------------------------------------------------------------ Texte im Bild
const wordsN = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBG = [['', 5], ['Schreib deine Zahl in die Kommentare.', 6], ['', 3], ['Wasser fließt immer durch', 4], ['das tiefste Rohr, das offen ist.', 6],
  ['Aus Glas 1 läuft es deshalb', 6], ['nach links in Glas 2.', 5], ['Dort ist das untere Rohr aber verstopft.', 7], ['Also steigt das Wasser,', 4], ['bis es das obere Rohr erreicht,', 6],
  ['und fließt in Glas 5.', 5], ['Glas 5 ist als erstes voll,', 6], ['und die Gläser 3, 4 und 6', 6], ['bleiben leer.', 3], ['', 4]];
const SUBS = []; if (wordsN.length) {let i = 0; SUBG.forEach(([s, n]) => {SUBS.push([wordsN[i].start - 0.05, wordsN[i + n - 1].end + 0.25, s]); i += n;});}
else SUBS.push([0, 4, 'Schreib deine Zahl in die Kommentare.']);
const TITLES = [[-1, 5.2, 'Welches Glas ist<br>zuerst voll?'], [26.6, OUT0, 'Welche Zahl<br>hattest du?']];
const CNT = 'Schreib deine Zahl in die Kommentare';   // Countdown auf „Drei“ (5,24), „Zwei“ (6,16), „Eins“ (7,04)
const NUMS = [[5.2, 6.12, '3', CNT], [6.12, 7.0, '2', CNT], [7.0, 7.9, '1', CNT], [24.9, 26.55, 'Glas 5', 'ist voll, 3, 4 und 6 bleiben leer']]   // erst im ganzen Bild, in der Nahaufnahme stünde die Zahl über Glas 2;
const SRC = 'Rätsel: function. · Wasser fließt durch die tiefste offene Öffnung · Modell vereinfacht';
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
let lastNum = '', lastTitle = '', lastSub = '';
$('src').textContent = SRC;
function overlays(v) {const ti = TITLES.find(q => v >= q[0] && v < q[1]); const tt = ti ? ti[2] : ''; if (tt !== lastTitle) {$('title').innerHTML = tt; lastTitle = tt;}
  $('title').style.opacity = ti ? (ti[0] < 0 ? 1 - seg(v, ti[1] - 0.22, ti[1]) : fadeIn(v, ti[0], ti[1])) : 0; $('title').style.transform = ti && ti[0] >= 0 ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2] + '<small>' + n[3] + '</small>'; if (html !== lastNum) {$('num').innerHTML = html; lastNum = html;} $('num').style.opacity = n[2].length === 1 ? 1 : fadeIn(v, n[0], n[1]); $('num').style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.3))) * 16}px)`;}
  else $('num').style.opacity = 0;
  const s = SUBS.find(q => v >= q[0] && v < q[1]); const st = s ? s[2] : ''; if (st !== lastSub) {$('sub').textContent = st; lastSub = st;}
  $('sub').style.opacity = s ? Math.min(1, (v - s[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0;
  $('src').style.opacity = 1 - seg(v, OUT0 - 0.1, OUT0 + 0.25); $('logo').style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);}
// Outro: das Bild wird dunkler, „function“ blendet Buchstabe für Buchstabe ein, der rote Punkt ploppt auf
const endG = $('end').getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010; endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LWID = endG.measureText('function').width, DW = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LWID + DW) / 2, DOTX = LX + LWID + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#3a2f28'); bg.addColorStop(0.55, '#271f1a'); bg.addColorStop(1, '#0d0a08');   // dunkles Warmbraun passend zur hellen Wand
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(14,10,8,${0.4 * f})`); g.addColorStop(1, 'rgba(14,10,8,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = REDS; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = REDS; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ das Bild zur Stimm-Zeit v
function setT(v) {camAt(v); waterAt(v); overlays(v); outro(v);}
window.setT = setT; window.SIMINFO = {T_ON, T_OFF, T_DONE, EV};
window.TOTAL = Math.round((END_V + VO) * 30);
const FPSQ = +(Q.get('fps') || 30);
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
const q0 = Q.get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * FPSQ));
window.ready = true;
