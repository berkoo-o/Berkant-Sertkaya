// Vier Wow-Stiltests für „Dein Gutschein läuft ab“ (Wunsch des Nutzers 04.12.2026: „die Animationen müssen Leute sagen wooow“), jeweils mit kurzem Bewegungstest.
// wow.html?s=1  Dominokette: 1.096 Steine (ein Stein pro Tag) in einer Spirale, die Welle läuft durch die Jahre, der letzte rote Stein stößt den Gutschein um
//         ?s=2  Glas und Neon: schwebender Glas-Gutschein, gläserne Jahresplatten auf spiegelndem Boden, ein roter Laser läuft bis 31.12.2029
//         ?s=3  Sanduhr: riesige Sanduhr mit goldenem Sand, Jahresmarken auf dem Glas, die rote Marke 31.12.2029, der Gutschein lehnt davor
//         ?s=4  Kalender-Wirbel: Hunderte Kalenderblätter wirbeln um den Gutschein, das rote Blatt „31 Dez 2029“ fliegt nach vorn
// &t=<s> Standbild-Zeit, &pr=0.5 halbe Auflösung für schnelle Bewegungstests. window.renderFrame(f) zeigt die Zeit T0 + f/30 (für kit/preview.mjs).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
await Promise.all(['800 90px "Inter Tight"', '600 40px Poppins', '500 40px Poppins'].map(f => document.fonts.load(f)));
const Q = new URLSearchParams(location.search), SN = +(Q.get('s') || 1), PR = +(Q.get('pr') || 1);
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, eo = u => 1 - Math.pow(1 - u, 3);
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const add = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3));
const grad = (stops) => tex(16, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const voucherTex = (paper = '#fbf8f1', ink = '#2b2b38', acc = '#5b4a9a', sub = '#8d867c') => tex(1024, 640, (g, w, h) => {g.fillStyle = paper; g.beginPath(); g.roundRect(0, 0, w, h, 40); g.fill();
  g.strokeStyle = acc; g.lineWidth = 12; g.setLineDash([30, 20]); g.beginPath(); g.roundRect(34, 34, w - 68, h - 68, 26); g.stroke(); g.setLineDash([]);
  T2(g, 'GUTSCHEIN', w / 2, 160, '800 112px "Inter Tight"', acc); T2(g, '50 €', w / 2, 340, '800 210px "Inter Tight"', ink); T2(g, 'Weihnachten 2026', w / 2, 515, '600 56px Poppins', sub);});

// ------------------------------------------------------------------ renderer, composer
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(PR); renderer.setSize(W, H); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); const pmrem = new THREE.PMREMGenerator(renderer); scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 100);
const comp = new EffectComposer(renderer); comp.setPixelRatio(PR); comp.setSize(W, H); comp.addPass(new RenderPass(scene, cam));
let bokeh = null; const useBokeh = o => {if (Q.get('nob')) {bokeh = {uniforms: {focus: {}, aperture: {}}}; return;} bokeh = new BokehPass(scene, cam, {focus: 4, aperture: 0.002, maxblur: 0.006, ...o}); comp.addPass(bokeh);};
const bloom = new UnrealBloomPass(new THREE.Vector2(W * PR, H * PR), 0.5, 0.6, 0.85);
// tiny, extremely bright glints (light on smooth glass) would bloom into squares: clamp what goes into the bloom
bloom.materialHighPassFilter.fragmentShader = bloom.materialHighPassFilter.fragmentShader.replace('gl_FragColor = mix( outputColor, texel, alpha );', 'gl_FragColor = min( mix( outputColor, texel, alpha ), vec4( 2.5 ) );'); bloom.materialHighPassFilter.needsUpdate = true;
const finish = () => {comp.addPass(bloom); comp.addPass(new OutputPass());};
const spot = (c, i, pos, tgt, ang = 0.5, pen = 0.6, mapSize = 2048) => {const l = new THREE.SpotLight(c, i, 0, ang, pen, 2); l.position.set(...pos); l.target.position.set(...tgt); l.castShadow = true;
  l.shadow.mapSize.set(mapSize, mapSize); l.shadow.bias = -0.0002; l.shadow.radius = 4; scene.add(l, l.target); return l;};
const setText = (num, small, sub) => {document.getElementById('num').innerHTML = num + '<small>' + small + '</small>'; document.getElementById('sub').textContent = sub;};
const DOT = tex(64, 64, (g, w, h) => {const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.4, 'rgba(255,255,255,0.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);});
const studioEnv = (warm = 0xffffff, bg = 0x030305) => {const s = new THREE.Scene(); s.background = new THREE.Color(bg);
  const m = new THREE.MeshBasicMaterial({color: new THREE.Color(warm).multiplyScalar(5), side: THREE.DoubleSide});
  for (const [x, z, ry] of [[-3, 0.6, PI / 2], [3, -0.4, -PI / 2]]) {const p = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 4), m); p.position.set(x, 1, z); p.rotation.y = ry; s.add(p);}
  const top = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 1.2), new THREE.MeshBasicMaterial({color: new THREE.Color(warm).multiplyScalar(1.5), side: THREE.DoubleSide})); top.position.set(0, 3.5, 0); top.rotation.x = PI / 2; s.add(top);
  return pmrem.fromScene(s, 0.02).texture;};
let setT = () => {}, T0 = 0, DUR = 4, STILL = 0;

// ================================================================== 1: Dominokette
if (SN === 1) {
  setText('1.096 Tage', 'so lange gilt ein Gutschein von Weihnachten 2026', 'gilt er bis zum 31. Dezember 2029.');
  scene.background = grad([[0, '#10121c'], [0.6, '#0a0b12'], [1, '#06070b']]); scene.fog = new THREE.Fog(0x08090e, 9, 20); scene.environmentIntensity = 0.16;
  const floor = add(scene, new THREE.PlaneGeometry(40, 40), new THREE.MeshPhysicalMaterial({color: 0x1d2030, roughness: 0.38, clearcoat: 0.6, clearcoatRoughness: 0.25}), 0, 0, 0); floor.rotation.x = -PI / 2;
  scene.add(new THREE.HemisphereLight(0x9fb0ff, 0x1a140e, 0.12));
  const key = spot(0xffe6c8, 140, [0.8, 6.5, 1.8], [0, 0, -0.2], 0.42, 0.75, 4096); key.shadow.camera.near = 3; key.shadow.camera.far = 10;
  const rim = new THREE.DirectionalLight(0x8aa4ff, 0.55); rim.position.set(-3, 2, -4); scene.add(rim);
  // the path: an Archimedean spiral from the gift outwards, one stone every 4 cm
  const SP = 0.04, TH = 0.014, HH = 0.1, WW = 0.052, B = 0.165 / (2 * PI), R0 = 0.5;
  const NW = 7, N = NW + 365 + 366 + 365;   // 25.–31.12.2026 (zählen noch nicht), dann 2027, 2028 (Schaltjahr), 2029 = 1.096 Steine
  const P = th => V3((R0 + B * th) * Math.cos(th), 0, (R0 + B * th) * Math.sin(th));
  const PT = []; {let th = 0, prev = P(0), acc = 0; PT.push(th); while (PT.length < N) {th += 0.0004; const p = P(th); acc += p.distanceTo(prev); prev = p; if (acc >= SP) {PT.push(th); acc -= SP;}}}
  const POS = PT.map(P), TAN = PT.map(th => {const r = R0 + B * th; return V3(B * Math.cos(th) - r * Math.sin(th), 0, B * Math.sin(th) + r * Math.cos(th)).normalize();});
  const YAW = TAN.map(t => Math.atan2(t.x, t.z));
  const geo = rbox(WW, HH, TH, 0.005); geo.translate(0, HH / 2, -TH / 2);   // Drehpunkt an der vorderen unteren Kante, kippt nach +z
  const DOM = new THREE.InstancedMesh(geo, new THREE.MeshPhysicalMaterial({roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1}), N); DOM.castShadow = DOM.receiveShadow = true; scene.add(DOM);
  const YC = [0x8d93a3, 0x2fb3a3, 0x8a6cf0, 0xf0ae2e]; const col = new THREE.Color();
  for (let i = 0; i < N; i++) {const y = i < NW ? 0 : i < NW + 365 ? 1 : i < NW + 731 ? 2 : 3; col.setHex(i === N - 1 ? RED : YC[y]); col.offsetHSL(0, 0, (R() - 0.5) * 0.05); DOM.setColorAt(i, col);}
  [[NW, '2027', '#2fb3a3'], [NW + 365, '2028', '#8a6cf0'], [NW + 731, '2029', '#f0ae2e']].forEach(([i, s, c]) => {const p = POS[i], out = V3(p.x, 0, p.z).normalize();
    const F = new THREE.Group(); F.position.copy(p).addScaledVector(out, 0.085); scene.add(F); F.rotation.y = Math.atan2(out.x, out.z) - PI / 2;
    add(F, new THREE.CylinderGeometry(0.004, 0.004, 0.27, 8), new THREE.MeshStandardMaterial({color: 0xdddddd, metalness: 0.6, roughness: 0.3}), 0, 0.135, 0);
    add(F, new THREE.PlaneGeometry(0.15, 0.075), new THREE.MeshStandardMaterial({map: tex(300, 150, (g, w, h) => {g.fillStyle = c; g.fillRect(0, 0, w, h); T2(g, s, w / 2, h / 2 + 4, '800 92px "Inter Tight"', '#ffffff');}), side: THREE.DoubleSide, roughness: 0.6}), 0.075, 0.23, 0);});
  {const G = new THREE.Group(); scene.add(G); add(G, rbox(0.3, 0.24, 0.3, 0.02), new THREE.MeshPhysicalMaterial({color: 0x5eb8ff, roughness: 0.3, clearcoat: 0.6}), 0, 0.12, 0);
    const rib = new THREE.MeshPhysicalMaterial({color: 0xf6f0e6, roughness: 0.3, sheen: 1}); add(G, rbox(0.05, 0.245, 0.305, 0.006), rib, 0, 0.12, 0); add(G, rbox(0.305, 0.245, 0.05, 0.006), rib, 0, 0.12, 0);
    for (const s of [-1, 1]) {const b = add(G, new THREE.TorusGeometry(0.045, 0.016, 10, 24), rib, s * 0.045, 0.275, 0); b.rotation.set(0, s * 0.6, s * 0.5);}}
  // der Gutschein steht am Ende der Spirale, der rote Stein kippt gegen ihn
  const LP = POS[N - 1], LT = TAN[N - 1], OUT = V3(LP.x, 0, LP.z).normalize(), VT = 0.012, VH = 0.34, VW = 0.53, VD = 0.03;
  const VG = new THREE.Group(); VG.position.copy(LP).addScaledVector(LT, VD + VT); VG.rotation.y = YAW[N - 1]; scene.add(VG);
  const VR = new THREE.Group(); VG.add(VR); {const g = rbox(VW, VH, VT, 0.01); g.translate(0, VH / 2, -VT / 2);
    const vt = voucherTex(); add(VR, g, [0, 1, 2, 3, 4, 5].map(k => new THREE.MeshPhysicalMaterial(k === 5 ? {map: vt, roughness: 0.6} : {color: 0xfbf8f1, roughness: 0.6})));}
  const vl = new THREE.PointLight(0xffe2c0, 1.4, 2.2, 2); vl.position.copy(LP).addScaledVector(LT, -0.35).addScaledVector(OUT, 0.25); vl.position.y = 0.55; scene.add(vl);
  // Fallen: jeder Stein hat einen freien Fallwinkel und darf nie weiter kippen, als der Stein davor zulässt (kein Stein steckt im anderen)
  const AF = Math.acos(TH / SP) - 0.06, D = 0.2, T_START = 0.25, T_END = 5.0, DT = (T_END - T_START) / N;
  const lim = (b, sF, tF) => {const a = (sF * Math.cos(b) - tF) / HH; return a >= 1 ? 9 : b + Math.asin(Math.max(-1, a));};
  const A = new Float32Array(N), M4 = new THREE.Matrix4(), qY = new THREE.Quaternion(), qX = new THREE.Quaternion(), UP = V3(0, 1, 0), XA = V3(1, 0, 0), ONE = V3(1, 1, 1);
  const tV = T_START + (N - 1) * DT + 0.5 * D;
  // Kamera: von oben (ganze Spirale) hinunter bis knapp hinter den Gutschein, Kugelkoordinaten um ein wanderndes Ziel
  const az0 = Math.atan2(OUT.x, OUT.z) + 0.25, dir1 = LT.clone().multiplyScalar(-0.75).addScaledVector(OUT, 0.65).normalize();
  let az1 = Math.atan2(dir1.x, dir1.z); while (az1 - az0 > PI) az1 -= 2 * PI; while (az1 - az0 < -PI) az1 += 2 * PI;
  const TG0 = V3(0, 0, 0).addScaledVector(OUT, 0.15), TG1 = LP.clone().addScaledVector(LT, 0.24).add(V3(0, 0.06, 0));
  cam.fov = 34; cam.updateProjectionMatrix();
  setT = t => {
    const vb = PI / 2 * Math.pow(clamp((t - tV) / 0.5), 2); VR.rotation.x = vb;
    for (let i = N - 1; i >= 0; i--) {const u = clamp((t - T_START - i * DT) / D); let a = AF * u * u;
      if (i === N - 1) a = Math.min(Math.max(a, 0), lim(vb, VD + VT, VT), Math.acos(0.016 / HH)); else a = Math.min(a, lim(A[i + 1], SP, TH)); A[i] = Math.max(0, a);
      qY.setFromAxisAngle(UP, YAW[i]); qX.setFromAxisAngle(XA, A[i]); M4.compose(POS[i], qY.multiply(qX), ONE); DOM.setMatrixAt(i, M4);}
    DOM.instanceMatrix.needsUpdate = true;
    const u = eio(seg(t, 0.1, 4.3)), dist = 7.5 * Math.pow(1.9 / 7.5, u), el = lerp(0.95, 0.42, u), az = lerp(az0, az1, u), tg = TG0.clone().lerp(TG1, u);
    cam.position.set(tg.x + dist * Math.cos(el) * Math.sin(az), tg.y + dist * Math.sin(el), tg.z + dist * Math.cos(el) * Math.cos(az)); cam.lookAt(tg);
    bokeh.uniforms.focus.value = dist; bokeh.uniforms.aperture.value = 0.012 / dist;
  };
  useBokeh({aperture: 0.002, maxblur: 0.007}); bloom.strength = 0.2; bloom.threshold = 0.95; T0 = 0; DUR = 6.2; STILL = 4.7;
}

// ================================================================== 2: Glas und Neon
if (SN === 2) {
  setText('31.12.2029', 'letzter Tag für einen Gutschein von Weihnachten 2026', 'gilt er bis zum 31. Dezember 2029.');
  scene.background = grad([[0, '#0b0920'], [0.55, '#060517'], [1, '#020208']]); scene.fog = new THREE.FogExp2(0x05040f, 0.07); scene.environment = studioEnv(0xd8d0ff); scene.environmentIntensity = 0.5;
  const refl = new Reflector(new THREE.PlaneGeometry(40, 40), {clipBias: 0.003, textureWidth: 1080 * PR, textureHeight: 1920 * PR, color: 0x6a6a80}); refl.rotation.x = -PI / 2; scene.add(refl);
  const gridT = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#060610'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(140,120,255,0.22)'; g.lineWidth = 2; for (let k = 0; k <= 16; k++) {g.beginPath(); g.moveTo(k * 64, 0); g.lineTo(k * 64, h); g.moveTo(0, k * 64); g.lineTo(w, k * 64); g.stroke();}});
  gridT.wrapS = gridT.wrapT = THREE.RepeatWrapping; gridT.repeat.set(20, 20);
  const dim = add(scene, new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({map: gridT, transparent: true, opacity: 0.78}), 0, 0.002, 0); dim.rotation.x = -PI / 2; dim.receiveShadow = false;
  scene.add(new THREE.HemisphereLight(0x8f86ff, 0x05040a, 0.15));
  // schwebende Glasstufen, die nach hinten ansteigen: vorn der Gutschein, dann 2027, 2028, 2029
  const XS = [-0.1, 0.1, -0.1, 0.1], YS = [0.4, 0.73, 1.06, 1.39], ZS = [0.6, -0.2, -1.0, -1.8];
  const YC = [0x2fe0c8, 0xa070ff, 0xffbf3a], YT = ['2027', '2028', '2029'];
  const glassM = () => new THREE.MeshPhysicalMaterial({color: 0xdfe6ff, transmission: 1, roughness: 0.12, thickness: 0.05, ior: 1.5, iridescence: 0.6, iridescenceIOR: 1.35, specularIntensity: 0.6});
  const txtM = (s, col, px = 190) => new THREE.MeshBasicMaterial({map: tex(640, 220, (g, w, h) => T2(g, s, w / 2, h / 2 + 6, `800 ${px}px "Inter Tight"`, '#ffffff')), color: col, transparent: true, toneMapped: false, depthWrite: false});
  const SL = YT.map((s, j) => {const k = j + 1, G = new THREE.Group(); G.position.set(XS[k], YS[k], ZS[k]); G.rotation.y = -0.06; scene.add(G); const c = new THREE.Color(YC[j]);
    add(G, rbox(0.66, 0.4, 0.05, 0.02), glassM(), 0, 0, 0).castShadow = false;
    const txt = add(G, new THREE.PlaneGeometry(0.58, 0.2), txtM(s, c.clone().multiplyScalar(1.2)), 0, 0.04, 0.029); txt.castShadow = false;
    const em = new THREE.MeshBasicMaterial({color: c.clone(), toneMapped: false});
    for (const [w, h, x, y] of [[0.66, 0.007, 0, -0.2], [0.66, 0.007, 0, 0.2], [0.007, 0.4, -0.33, 0], [0.007, 0.4, 0.33, 0]]) add(G, new THREE.BoxGeometry(w, h, 0.007), em, x, y, 0.029).castShadow = false;
    const pl = new THREE.PointLight(YC[j], 0.3, 1.4, 2); pl.position.set(0, 0, 0.3); G.add(pl);
    return {G, txt, em, pl, c};});
  // am Ende wird aus „2029“ das rote Datum
  const END = SL[2], endTxt = add(END.G, new THREE.PlaneGeometry(0.62, 0.2), txtM('31.12.2029', new THREE.Color(0xff4a55).multiplyScalar(1.4), 112), 0, 0.04, 0.03); endTxt.material.opacity = 0; endTxt.castShadow = false;
  // der rote Lichtstrahl springt von Stufe zu Stufe (unterhalb der Schrift)
  const laserM = new THREE.MeshBasicMaterial({color: new THREE.Color(RED).multiplyScalar(2.2), toneMapped: false});
  const PTS = XS.map((x, k) => V3(x, YS[k] - 0.13, ZS[k]));
  const LS = PTS.slice(0, 3).map((p, k) => {const q = PTS[k + 1], m = add(scene, new THREE.CylinderGeometry(0.007, 0.007, 1, 10).rotateX(PI / 2).translate(0, 0, 0.5), laserM, p.x, p.y, p.z);
    m.lookAt(q); m.castShadow = false; m.userData.len = p.distanceTo(q); return m;});
  const VC = new THREE.Group(); scene.add(VC); VC.position.set(XS[0], YS[0], ZS[0]);
  add(VC, rbox(0.62, 0.39, 0.03, 0.035), new THREE.MeshPhysicalMaterial({color: 0xffffff, transmission: 1, roughness: 0.32, thickness: 0.04, ior: 1.45, iridescence: 1, iridescenceIOR: 1.3, iridescenceThicknessRange: [200, 600], specularIntensity: 0.6}), 0, 0, 0).castShadow = false;
  add(VC, new THREE.PlaneGeometry(0.58, 0.363), new THREE.MeshBasicMaterial({map: tex(1024, 640, (g, w, h) => {g.strokeStyle = 'rgba(255,255,255,0.75)'; g.lineWidth = 8; g.setLineDash([26, 18]); g.beginPath(); g.roundRect(30, 30, w - 60, h - 60, 30); g.stroke();
    T2(g, 'GUTSCHEIN', w / 2, 170, '800 110px "Inter Tight"', '#ffffff'); T2(g, '50 €', w / 2, 350, '800 210px "Inter Tight"', '#ffffff'); T2(g, 'Weihnachten 2026', w / 2, 520, '600 56px Poppins', '#d8d4ff');}), transparent: true, toneMapped: false, depthWrite: false}), 0, 0, 0.017).castShadow = false;
  const vl = new THREE.PointLight(0xb9a8ff, 0.8, 1.6, 2); vl.position.set(0, 0.1, 0.4); VC.add(vl);
  {const n = 500, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) {p[i * 3] = (R() - 0.5) * 4; p[i * 3 + 1] = R() * 2.4; p[i * 3 + 2] = -R() * 5 - 0.2;}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    scene.add(new THREE.Points(g, new THREE.PointsMaterial({map: DOT, color: 0xb8a8ff, size: 0.01, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false})));}
  cam.fov = 32; cam.updateProjectionMatrix();
  setT = t => {
    LS.forEach((m, k) => {const u = eio(seg(t, 0.5 + k * 0.75, 1.2 + k * 0.75)); m.scale.z = Math.max(1e-3, u * m.userData.len); m.visible = u > 0.003;});
    SL.forEach((s, j) => {const th = 1.2 + j * 0.75, hit = sm(seg(t, th - 0.05, th + 0.2)), pu = Math.exp(-Math.pow((t - th - 0.05) / 0.14, 2)); s.pl.intensity = 0.2 + 1.2 * hit + 2.5 * pu; s.txt.material.opacity = 0.3 + 0.7 * hit; s.em.color.copy(s.c).multiplyScalar(0.45 + 0.9 * hit + 1.6 * pu); s.G.scale.setScalar(1 + 0.04 * pu);});
    const r = sm(seg(t, 3.0, 3.3)), fl = t > 3.0 && t < 3.45 ? (Math.sin(t * 95) > -0.3 ? 1 : 0.3) : 1;
    END.txt.material.opacity *= 1 - r; endTxt.material.opacity = r * fl; END.em.color.lerp(new THREE.Color(RED).multiplyScalar(1.5), r); END.pl.color.setHex(YC[2]).lerp(new THREE.Color(RED), r); END.pl.intensity += r;
    VC.rotation.set(Math.sin(t * 0.9) * 0.03, 0.12 + Math.sin(t * 0.5) * 0.05, Math.sin(t * 0.7) * 0.02); VC.position.y = YS[0] + Math.sin(t * 1.3) * 0.012;
    SL.forEach((s, j) => {s.G.position.y = YS[j + 1] + Math.sin(t * 1.1 + j) * 0.01;});
    {const u = eio(seg(t, 0.0, 3.4)); cam.position.set(lerp(0.12, 0.22, u), lerp(0.66, 1.02, u), lerp(2.7, 4.95, u)); cam.lookAt(lerp(-0.08, 0, u), lerp(0.55, 0.8, u), lerp(0.0, -0.6, u));}
  };
  bloom.strength = 0.55; bloom.radius = 0.45; bloom.threshold = 0.75; T0 = 0; DUR = 4.2; STILL = 3.9;
}

// ================================================================== 3: Sanduhr
if (SN === 3) {
  setText('3 Jahre', 'gilt ein Gutschein ohne Ablaufdatum', 'Ein Gutschein ohne Datum gilt drei Jahre.');
  scene.background = grad([[0, '#17100d'], [0.6, '#0d0908'], [1, '#060505']]); scene.fog = new THREE.Fog(0x0a0706, 8, 16); scene.environment = studioEnv(0xffe2c0, 0x1c1610); scene.environmentIntensity = 0.5;
  const woodT = tex(2048, 2048, (g, w, h) => {g.fillStyle = '#2a1a10'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1000; i++) {const y = R() * h, a = 0.04 + R() * 0.09; g.strokeStyle = R() < 0.5 ? `rgba(10,5,2,${a})` : `rgba(110,72,40,${a})`; g.lineWidth = 1 + R() * 4;
    g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.004 + i) * 10); g.stroke();}}); woodT.wrapS = woodT.wrapT = THREE.RepeatWrapping; woodT.repeat.set(3, 3);
  const floor = add(scene, new THREE.PlaneGeometry(30, 30), new THREE.MeshPhysicalMaterial({map: woodT, roughness: 0.5, clearcoat: 0.4, clearcoatRoughness: 0.35}), 0, 0, 0); floor.rotation.x = -PI / 2;
  scene.add(new THREE.HemisphereLight(0xffd9b0, 0x100806, 0.1));
  spot(0xffd2a0, 60, [-2.4, 4.6, 3.0], [0, 0.8, 0], 0.4, 0.75, 4096);
  spot(0xffc27a, 70, [1.8, 3.8, -2.8], [0, 0.9, 0], 0.4, 0.6, 2048);
  const fill = new THREE.PointLight(0x7a8cff, 0.6, 7, 2); fill.position.set(2.8, 1.4, 2.4); scene.add(fill);
  const Y0 = 0.12, YN = 0.98, Y1 = 1.84, NECK = 0.035, RM = 0.44;
  const rOut = y => {const u = y <= YN ? (y - Y0) / (YN - Y0) : (Y1 - y) / (Y1 - YN); return NECK + (RM - NECK) * Math.pow(Math.sin(PI * Math.min(1, 0.14 + 0.86 * u)), 0.72);};
  const prof = []; for (let k = 0; k <= 120; k++) {const y = Y0 + (Y1 - Y0) * k / 120; prof.push(new THREE.Vector2(rOut(y), y));}
  const HG = new THREE.Group(); scene.add(HG);
  add(HG, new THREE.LatheGeometry(prof, 96), new THREE.MeshPhysicalMaterial({color: 0xffffff, transmission: 1, roughness: 0.06, thickness: 0.02, ior: 1.5, side: THREE.DoubleSide, specularIntensity: 0.6}), 0, 0, 0).castShadow = false;
  const wood = new THREE.MeshPhysicalMaterial({color: 0x4a2a16, roughness: 0.45, clearcoat: 0.6, map: woodT}), brass = new THREE.MeshStandardMaterial({color: 0xd8a84a, metalness: 1, roughness: 0.25});
  for (const y of [0.06, Y1 + 0.06]) {add(HG, new THREE.CylinderGeometry(0.56, 0.58, 0.12, 64), wood, 0, y, 0); add(HG, new THREE.TorusGeometry(0.565, 0.012, 8, 64).rotateX(PI / 2), brass, 0, y + (y > 1 ? -0.06 : 0.06), 0);}
  for (let k = 0; k < 3; k++) {const a = k * 2 * PI / 3 - PI / 2; add(HG, new THREE.CylinderGeometry(0.022, 0.022, Y1 - 0.06, 20), brass, Math.cos(a) * 0.5, Y1 / 2 + 0.03, Math.sin(a) * 0.5);}
  const sandM = new THREE.MeshPhysicalMaterial({color: 0xe8b558, roughness: 0.85, sheen: 1, sheenColor: new THREE.Color(0xffe0a0), emissive: 0x3a2508, emissiveIntensity: 0.3});
  const rIn = y => Math.max(0.001, rOut(y) - 0.012);
  let TOP = null, BOT = null;
  const topGeo = h => {const p = [new THREE.Vector2(0.001, YN + 0.01)]; for (let k = 1; k <= 40; k++) {const y = YN + 0.01 + (h - YN - 0.01) * k / 40; p.push(new THREE.Vector2(rIn(y), y));} p.push(new THREE.Vector2(0.001, h - 0.06)); return new THREE.LatheGeometry(p, 72);};
  const botGeo = h => {const p = [new THREE.Vector2(0.001, Y0 + 0.012)]; for (let k = 0; k <= 40; k++) {const y = Y0 + 0.012 + (h - Y0 - 0.012) * k / 40; p.push(new THREE.Vector2(rIn(y), y));} p.push(new THREE.Vector2(0.001, h + 0.1)); return new THREE.LatheGeometry(p, 72);};
  const STREAM = add(HG, new THREE.CylinderGeometry(0.006, 0.006, 1, 10).translate(0, -0.5, 0), new THREE.MeshPhysicalMaterial({color: 0xf0c060, emissive: 0x6a4410, emissiveIntensity: 0.6, roughness: 0.6}), 0, YN, 0);
  const GR = []; for (let i = 0; i < 40; i++) {const m = add(HG, new THREE.SphereGeometry(0.004, 6, 4), STREAM.material, 0, 0, 0); m.castShadow = false; GR.push({m, o: R(), a: R() * 6.28});}
  // Marken auf dem unteren Glas: Füllstand Ende 2027, Ende 2028 und am 31.12.2029 (rot)
  const MK = [[0.38, '2027', '#e9d9c0', 0xe9d9c0], [0.54, '2028', '#e9d9c0', 0xe9d9c0], [0.68, '31.12.2029', '#ff4a55', RED]].map(([y, s, c, hx]) => {
    const m = new THREE.MeshBasicMaterial({color: new THREE.Color(hx).multiplyScalar(0.8), toneMapped: false});
    const ring = add(HG, new THREE.TorusGeometry(rOut(y) + 0.004, 0.003, 6, 96).rotateX(PI / 2), m, 0, y, 0); ring.castShadow = false;
    const x0 = rOut(y) + 0.02, lb = add(HG, new THREE.PlaneGeometry(0.44, 0.075), new THREE.MeshBasicMaterial({map: tex(440, 75, (g, w, h) => {g.fillStyle = c; g.fillRect(0, h / 2 - 2, 40, 4); T2(g, s, 52, h / 2 + 2, '800 50px "Inter Tight"', c, 'left');}), transparent: true, toneMapped: false}), x0 + 0.22, y, 0.02);
    lb.castShadow = false; return {y, m, hx, lb};});
  const TAG = new THREE.Group(); TAG.position.set(-0.433, 1.38, 0.25); scene.add(TAG);
  const str = add(TAG, new THREE.CylinderGeometry(0.0025, 0.0025, 0.2, 6).translate(0, -0.1, 0), new THREE.MeshStandardMaterial({color: 0xe9dcc4, roughness: 0.9}), 0, 0, 0); str.rotation.z = -0.5;
  add(TAG, new THREE.TorusGeometry(0.028, 0.004, 6, 20), str.material, 0, 0, 0).rotation.y = PI / 2;
  const CARD = new THREE.Group(); CARD.position.set(-0.095, -0.17, 0.02); TAG.add(CARD);
  const vg = new THREE.PlaneGeometry(0.42, 0.264, 20, 4); {const p = vg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.pow(p.getX(i) / 0.21, 2) * 0.006); vg.computeVertexNormals();} vg.translate(-0.17, -0.11, 0);
  add(CARD, vg, new THREE.MeshPhysicalMaterial({map: voucherTex('#f6efe0', '#2b2b38', '#8a5a2a'), roughness: 0.8, side: THREE.DoubleSide, sheen: 0.4}), 0, 0, 0);
  const DUST = (() => {const n = 500, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) {p[i * 3] = (R() - 0.5) * 3; p[i * 3 + 1] = R() * 2.6; p[i * 3 + 2] = (R() - 0.5) * 2 - 0.8;}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const pts = new THREE.Points(g, new THREE.PointsMaterial({map: DOT, color: 0xffd8a0, size: 0.012, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false})); scene.add(pts); return pts;})();
  cam.fov = 30; cam.updateProjectionMatrix();
  setT = t => {
    const f = clamp(0.3 + t * 0.19, 0, 1), hT = lerp(Y1 - 0.24, YN + 0.06, f), hB = lerp(Y0 + 0.02, 0.68, Math.pow(f, 0.85));
    if (TOP) {HG.remove(TOP); TOP.geometry.dispose();} if (BOT) {HG.remove(BOT); BOT.geometry.dispose();}
    TOP = add(HG, topGeo(hT), sandM); BOT = add(HG, botGeo(hB), sandM);
    const len = YN - (hB + 0.1); STREAM.scale.y = Math.max(0.01, len); STREAM.visible = f < 1;
    GR.forEach(g => {const u = (g.o + t * 1.6) % 1; g.m.visible = f < 1; g.m.position.set(Math.cos(g.a + t) * 0.012 * u, YN - u * len, Math.sin(g.a + t) * 0.012 * u);});
    MK.forEach(k => {const on = sm(seg(hB, k.y - 0.03, k.y)); k.m.color.setHex(k.hx).multiplyScalar(k.hx === RED ? 0.8 + 2.2 * on : 0.5 + 0.6 * on);});
    CARD.rotation.set(0.05, 0.35 + Math.sin(t * 0.8) * 0.06, 0.12 + Math.sin(t * 1.1) * 0.02);
    DUST.rotation.y = t * 0.05; DUST.position.y = Math.sin(t * 0.4) * 0.03;
    {const u = eio(seg(t, 0.15, 3.2)); cam.position.set(lerp(0.12, 0.08, u), lerp(0.95, 1.05, u), 2.8 * Math.pow(6.3 / 2.8, u)); cam.lookAt(lerp(0, -0.02, u), lerp(0.95, 0.93, u), 0);}
    bokeh.uniforms.focus.value = cam.position.distanceTo(V3(0, 0.9, 0));
  };
  useBokeh({aperture: 0.0012, maxblur: 0.005}); bloom.strength = 0.3; bloom.threshold = 0.85; bloom.radius = 0.5; T0 = 0; DUR = 4.2; STILL = 3.8;
}

// ================================================================== 4: Kalender-Wirbel
if (SN === 4) {
  setText('31.12.2029', 'letzter Tag für einen Gutschein von Weihnachten 2026', 'gilt er bis zum 31. Dezember 2029.');
  scene.background = grad([[0, '#0b1820'], [0.6, '#070f15'], [1, '#04070a']]); scene.fog = new THREE.Fog(0x061016, 7, 14); scene.environmentIntensity = 0.15;
  const floor = add(scene, new THREE.PlaneGeometry(30, 30), new THREE.MeshPhysicalMaterial({color: 0x10181e, roughness: 0.35, clearcoat: 0.6}), 0, 0, 0); floor.rotation.x = -PI / 2;
  scene.add(new THREE.HemisphereLight(0x9fd8ff, 0x080a0c, 0.12));
  spot(0xfff0dc, 75, [0.5, 6.0, 1.8], [0, 0.8, -0.4], 0.42, 0.6, 4096);
  const rim = spot(0x6fc8ff, 40, [-2.4, 2.4, -2.6], [0, 0.8, 0], 0.6, 0.6, 1024); rim.castShadow = false;
  add(scene, new THREE.CylinderGeometry(0.34, 0.38, 0.5, 64), new THREE.MeshPhysicalMaterial({color: 0x1d2a33, roughness: 0.3, clearcoat: 1}), 0, 0.25, 0.35);
  add(scene, new THREE.TorusGeometry(0.345, 0.006, 8, 80).rotateX(PI / 2), new THREE.MeshBasicMaterial({color: new THREE.Color(0x7fd0ff).multiplyScalar(0.9), toneMapped: false}), 0, 0.5, 0.35).castShadow = false;
  const VC = new THREE.Group(); scene.add(VC); VC.position.set(0, 0.74, 0.35);
  add(VC, rbox(0.5, 0.31, 0.012, 0.01), [0, 1, 2, 3, 4, 5].map(k => new THREE.MeshPhysicalMaterial(k === 4 ? {map: voucherTex(), roughness: 0.55, sheen: 0.5} : {color: 0xfbf8f1, roughness: 0.6})), 0, 0, 0);
  const MON = ['JAN', 'FEB', 'MÄR', 'APR', 'MAI', 'JUN', 'JUL', 'AUG', 'SEP', 'OKT', 'NOV', 'DEZ'], YCOL = ['#2fb3a3', '#8a6cf0', '#f0ae2e'];
  const atlas = tex(2048, 2048, (g, w, h) => {for (let k = 0; k < 64; k++) {const x = (k % 8) * 256, y = Math.floor(k / 8) * 256, yr = k % 3;
    g.fillStyle = '#f6f1e6'; g.fillRect(x + 4, y + 4, 248, 248); g.fillStyle = YCOL[yr]; g.fillRect(x + 4, y + 4, 248, 62);
    T2(g, MON[(k * 5) % 12] + ' ' + (2027 + yr), x + 128, y + 36, '800 34px "Inter Tight"', '#ffffff'); T2(g, String(1 + (k * 7) % 28), x + 128, y + 160, '800 118px "Inter Tight"', '#2b2b38');}});
  const N = 560, pg = new THREE.PlaneGeometry(0.12, 0.12, 6, 1); {const p = pg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.pow(p.getX(i) / 0.06, 2) * 0.009);} pg.computeVertexNormals();
  const off = new Float32Array(N * 2); for (let i = 0; i < N; i++) {const k = Math.floor(R() * 64); off[i * 2] = (k % 8) / 8; off[i * 2 + 1] = 1 - (Math.floor(k / 8) + 1) / 8;}
  pg.setAttribute('uvOff', new THREE.InstancedBufferAttribute(off, 2));
  const pm = new THREE.MeshStandardMaterial({map: atlas, roughness: 0.75, side: THREE.DoubleSide});
  pm.onBeforeCompile = sh => {sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uvOff;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = vMapUv * 0.125 + uvOff;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nif (!gl_FrontFacing) diffuseColor.rgb = vec3(0.88, 0.85, 0.79);');};
  const PG = new THREE.InstancedMesh(pg, pm, N); PG.castShadow = true; scene.add(PG);
  // Trichter wie ein Wirbelsturm: oben weiter, innen schneller
  const PP = Array.from({length: N}, () => ({h: R(), a: R() * PI * 2, j: (R() - 0.5) * 0.25, w: 0.8 + R() * 0.5, sp: R() * 6.28, fl: 0.8 + R() * 1.6, rx: R() * 6.28}));
  const LAST = new THREE.Group(); scene.add(LAST);
  add(LAST, new THREE.PlaneGeometry(0.3, 0.3), new THREE.MeshStandardMaterial({map: tex(512, 512, (g, w, h) => {g.fillStyle = '#f6f1e6'; g.fillRect(0, 0, w, h); g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, 120);
    T2(g, 'DEZ 2029', w / 2, 64, '800 72px "Inter Tight"', '#ffffff'); T2(g, '31', w / 2, 320, '800 250px "Inter Tight"', '#2b2b38');}), roughness: 0.7, side: THREE.DoubleSide}), 0, 0, 0);
  const M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), ONE = V3(1, 1, 1), pos = V3(0, 0, 0);
  cam.fov = 34; cam.updateProjectionMatrix();
  setT = t => {
    PP.forEach((p, i) => {const hh = (p.h + t * 0.07 * p.w) % 1, y = 0.1 + hh * 1.75, r = 0.55 + 0.42 * hh + p.j, a = p.a + t * p.w * 1.5 / r;
      pos.set(Math.cos(a) * r, y + Math.sin(t * 1.3 + p.sp) * 0.04, Math.sin(a) * r - 1.05);
      e.set(p.rx + t * p.fl, -a, Math.sin(t * p.fl * 2 + p.sp) * 0.7); q.setFromEuler(e); M4.compose(pos, q, ONE); PG.setMatrixAt(i, M4);});
    PG.instanceMatrix.needsUpdate = true;
    const u = eio(seg(t, 1.0, 3.2)), sp = (1 - u) * 6;
    LAST.position.set(lerp(-0.9, 0.1, u) + Math.sin(sp) * 0.15 * (1 - u), lerp(1.9, 1.13, u), lerp(-1.2, 0.5, u));
    LAST.rotation.set(lerp(2.6, -0.12, u) + sp * 0.3, lerp(-2.4, 0.1, u), lerp(1.4, 0.0, u));
    VC.rotation.y = 0.15 + Math.sin(t * 0.6) * 0.1; VC.position.y = 0.74 + Math.sin(t * 1.1) * 0.015;
    cam.position.set(0.45 - t * 0.04, 1.2 + t * 0.02, 4.6 - t * 0.1); cam.lookAt(0.0, 0.98, -0.3);
    bokeh.uniforms.focus.value = cam.position.distanceTo(V3(0, 0.9, 0.4));
  };
  useBokeh({aperture: 0.0025, maxblur: 0.007}); bloom.strength = 0.25; bloom.threshold = 0.9; T0 = 0; DUR = 4.2; STILL = 3.8;
}

finish();
window.TOTAL = Math.round(DUR * 30);
window.renderFrame = f => {setT(T0 + f / 30); comp.render();};
const qt = Q.get('t'); setT(qt != null ? +qt : STILL); comp.render();
window.ready = true;
