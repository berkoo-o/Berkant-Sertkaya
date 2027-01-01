// Stil 4: Werbespot. Die Messingglocke des Präsidiums als Produkt auf einem glänzenden Podest vor einer petrolfarbenen Hohlkehle,
// Studiolicht mit Streiflichtern und Spiegelung. Am Griff hängt ein rotes Preisschild „2.000 €“ (roter Faden).
// Die große Zahl steht unten über dem Untertitel, oben eine kleine Zeile wie in einer Anzeige.
import {THREE, setup, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, fitCam, glowSprite} from './common.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, env: 0.9, key: 3.0, hemi: 0.35, sky: 0xbfe6e6, ground: 0x0c3a3e, shadowR: 8, keyCol: 0xfff1de});
key.position.set(-3, 6, 4); key.target.position.set(0, 0.6, 0); Object.assign(key.shadow.camera, {left: -3, right: 3, top: 3, bottom: -3, near: 1, far: 20});
const BG = 0x0f5a60, mat = (c, r = 0.5, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w * 0.5, h * 0.46, 50, w * 0.5, h * 0.5, h * 0.75);
  gr.addColorStop(0, '#2a8a8f'); gr.addColorStop(0.45, '#13636a'); gr.addColorStop(1, '#06292d'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});

// ---------- Hohlkehle und Podest ----------
{const geo = new THREE.PlaneGeometry(20, 12, 1, 48), p = geo.attributes.position;
 for (let i = 0; i < p.count; i++) {const v = (p.getY(i) + 6) / 12, d = v * 12; // 0..12 entlang der Kehle
   const rK = 2.2; let y, z; if (d < 6) {y = 0; z = 6 - d;} else if (d < 6 + rK * PI / 2) {const a = (d - 6) / rK; y = rK - Math.cos(a) * rK; z = -Math.sin(a) * rK;} else {y = rK + (d - 6 - rK * PI / 2); z = -rK;}
   p.setXYZ(i, p.getX(i), y, z - 2.0);}
 geo.computeVertexNormals(); const cyc = new THREE.Mesh(geo, mat(BG, 0.85)); cyc.receiveShadow = true; scene.add(cyc);}
const gloss = new THREE.MeshPhysicalMaterial({color: 0x0d4e53, roughness: 0.12, metalness: 0.0, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 1.4});
add(new THREE.CylinderGeometry(1.35, 1.38, 0.32, 96), gloss, 0, 0.16, 0);
add(new THREE.CylinderGeometry(1.05, 1.05, 0.12, 96), new THREE.MeshPhysicalMaterial({color: 0xe9e3d6, roughness: 0.25, clearcoat: 0.8, clearcoatRoughness: 0.1}), 0, 0.38, 0);
add(new THREE.TorusGeometry(1.05, 0.012, 8, 128), mat(0xd6b46a, 0.25, {metalness: 1}), 0, 0.44, 0).rotation.x = PI / 2;

// ---------- Glocke: Lathe-Profil mit Lippe, Taille, Schulter und Krone, dunkler Holzgriff ----------
const brass = new THREE.MeshPhysicalMaterial({color: 0xd2a650, roughness: 0.18, metalness: 1, envMapIntensity: 1.6, clearcoat: 0.3, side: THREE.DoubleSide});
const bell = new THREE.Group(); bell.position.set(0, 0.44, 0); bell.rotation.set(0, 0.4, 0.06); scene.add(bell);
{const P = [[0.6, 0.0], [0.64, 0.02], [0.62, 0.06], [0.56, 0.1], [0.48, 0.16], [0.42, 0.26], [0.38, 0.4], [0.36, 0.55], [0.35, 0.68], [0.33, 0.78], [0.28, 0.86], [0.2, 0.91], [0.1, 0.935], [0.0, 0.94]];
 const pts = new THREE.SplineCurve(P.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(80);
 const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 96), brass); b.castShadow = true; bell.add(b);
 // Zierrillen
 for (const [y, r] of [[0.08, 0.565], [0.12, 0.525], [0.74, 0.345]]) add(new THREE.TorusGeometry(r, 0.008, 10, 96), brass, 0, y, 0, bell).rotation.x = PI / 2;
 add(new THREE.CylinderGeometry(0.07, 0.09, 0.08, 32), brass, 0, 0.98, 0, bell);
 const walnut = mat(0x3a2414, 0.3, {envMapIntensity: 1.2});
 const hp = [[0.06, 0], [0.075, 0.08], [0.06, 0.2], [0.065, 0.38], [0.1, 0.5], [0.11, 0.58], [0.09, 0.66], [0.0, 0.69]];
 const h = new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(hp.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(40), 48), walnut); h.position.y = 1.02; h.castShadow = true; bell.add(h);
 // Klöppel innen
 add(new THREE.CylinderGeometry(0.012, 0.012, 0.55, 12), brass, 0, 0.55, 0, bell); add(new THREE.SphereGeometry(0.06, 24, 16), brass, 0, 0.27, 0, bell);}

// ---------- Rotes Preisschild an einer Schnur ----------
const tagG = new THREE.Group(); scene.add(tagG);
{const s = new THREE.Shape(), w = 0.8, h = 0.44, c = 0.13; s.moveTo(-w / 2 + c, h / 2); s.lineTo(w / 2, h / 2); s.lineTo(w / 2, -h / 2); s.lineTo(-w / 2 + c, -h / 2); s.lineTo(-w / 2, 0); s.closePath();
 const hole = new THREE.Path(); hole.absarc(-w / 2 + 0.09, 0, 0.026, 0, PI * 2, true); s.holes.push(hole);
 const geo = new THREE.ExtrudeGeometry(s, {depth: 0.008, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 1}); geo.translate(0, 0, -0.004);
 const uv = geo.attributes.uv, pos = geo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) + w / 2) / w, (pos.getY(i) + h / 2) / h);
 const t = canvasTex(1024, 560, (g, W, H) => {g.fillStyle = '#d61f2a'; g.fillRect(0, 0, W, H); g.strokeStyle = 'rgba(255,255,255,0.55)'; g.setLineDash([14, 10]); g.lineWidth = 5; g.strokeRect(150, 34, W - 186, H - 68);
   T(g, '2.000 €', W * 0.58, H * 0.47, '800 220px "Inter Tight"', '#ffffff'); T(g, 'ORDNUNGSGELD', W * 0.58, H * 0.8, '600 56px "Inter Tight"', 'rgba(255,255,255,0.9)');});
 const tag = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({map: t, roughness: 0.55, color: 0xffffff})); tag.castShadow = true; tagG.add(tag);
 tagG.position.set(0.98, 0.78, 0.55); tagG.rotation.set(-0.05, -0.3, -0.42);}
// Schnur vom Griff zum Loch im Schild
{const a = V3(0.07, 1.48, 0.06), tagHole = V3(-0.4 + 0.09, 0, 0).applyEuler(tagG.rotation).add(tagG.position);
 const mid = a.clone().lerp(tagHole, 0.5).add(V3(0.06, -0.08, 0.05));
 add(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, tagHole), 40, 0.006, 6), mat(0xf2ead8, 0.8), 0, 0, 0);}

// ---------- Studiolicht: Softbox links, Streiflicht rechts, Gegenlicht ----------
const soft = new THREE.SpotLight(0xffffff, 40, 14, 0.5, 0.9, 1.4); soft.position.set(-3.5, 4.5, 3.5); soft.target.position.set(0, 0.9, 0); soft.castShadow = true; soft.shadow.mapSize.set(2048, 2048); soft.shadow.radius = 10; scene.add(soft, soft.target);
const strip = new THREE.SpotLight(0xbff7ff, 35, 12, 0.35, 0.8, 1.4); strip.position.set(3.2, 2.2, -1.2); strip.target.position.set(0, 1.0, 0); scene.add(strip, strip.target);
const back = new THREE.SpotLight(0xffe0b0, 30, 12, 0.45, 0.9, 1.4); back.position.set(0, 3.5, -3.2); back.target.position.set(0, 1.1, 0); scene.add(back, back.target);
// weicher Lichtfleck auf der Hohlkehle hinter dem Produkt
{const s = glowSprite('120,220,220', 6.5, 0.35); s.position.set(0, 2.2, -3.6); scene.add(s);}
// ein paar schwebende Funkelpunkte wie im Spot
for (let i = 0; i < 9; i++) {const s = glowSprite('255,236,200', 0.08 + R() * 0.08, 0.9); s.position.set((R() - 0.5) * 2.6, 0.6 + R() * 1.8, -0.5 + R() * 1.0); scene.add(s);}

// ---------- Kamera: leicht von unten, Produkt mittig ----------
cam.fov = 24; cam.updateProjectionMatrix();
fitCam(cam, [V3(-1.4, 0, 1.4), V3(1.4, 0, 1.4), V3(-0.7, 1.55, 0), V3(1.35, 1.0, 0.6), V3(1.3, 0.45, 0.6)], 6, 9, {x0: 100, x1: 980, y0: 470, y1: 1180});
await overlay('', '6,41,45', {layout: 'lay-bottom', kick: 'NEU IM BUNDESTAG · SEIT NOVEMBER 2025'});
document.getElementById('num').innerHTML = '2.000 €<small>Ordnungsgeld nach drei Ordnungsrufen</small>';
document.getElementById('shade').style.background = 'linear-gradient(to bottom,rgba(6,41,45,.6) 0,rgba(6,41,45,0) 330px),linear-gradient(to top,rgba(6,41,45,.96) 0,rgba(6,41,45,.85) 520px,rgba(6,41,45,.5) 720px,rgba(6,41,45,0) 860px)';
document.getElementById('kick').style.cssText += ';left:0;text-align:center;top:205px;font-size:28px;letter-spacing:7px;color:#bfe9e6;opacity:1';
document.getElementById('num').style.cssText += ';left:0;right:0;text-align:center;bottom:600px';
document.querySelector('#num small').style.cssText = 'margin:12px auto 0';
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1080, 1920, {samples: 4, type: THREE.HalfFloatType}));
comp.addPass(new RenderPass(scene, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(540, 960), 0.35, 0.5, 0.88)); comp.addPass(new OutputPass()); comp.render(); window.ready = true;
window.PROJ = (x, y, z) => {const q = V3(x, y, z).project(cam); return [(q.x + 1) / 2 * 1080, (1 - q.y) / 2 * 1920];};
