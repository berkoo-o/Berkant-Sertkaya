// Blitzersäule und Tempo-50-Schild für den Cockpit-Look (die beiden Hauptobjekte; Rot nur am Blitz und am Schildring).
// Moderne Säule wie in deutschen Städten: schlank, hellgrau mit abgerundeten Kanten, dunkle Fenster für Kamera und Blitz zur Fahrbahn hin.
// flash.set(v) mit v 0…1 steuert den roten Blitz (Linse, Glühen, Licht auf Straße und Säule).
import {signDraw} from './common.js';
export function buildBlitzer(ctx, o = {}) {
  const {THREE, scene, rbox, add, std, canvasTex, glowSprite, RED, PI} = ctx;
  // ---------------------------------------------------------------- Schild 50 am Mast
  const sign = new THREE.Group(); sign.position.set(4.1, 0.14, -14); sign.rotation.y = -0.12; scene.add(sign);
  add(sign, new THREE.CylinderGeometry(0.045, 0.05, 2.75, 14), std(0xa9adb5, {metalness: 0.6, roughness: 0.4}), 0, 1.375, -0.03);
  add(sign, new THREE.CylinderGeometry(0.085, 0.085, 0.06, 16), std(0x8d9198, {metalness: 0.5}), 0, 0.03, -0.03);
  for (const y of [2.32, 2.78]) add(sign, new THREE.BoxGeometry(0.12, 0.05, 0.05), std(0x8d9198, {metalness: 0.5}), 0, y, 0.0);    // Schellen
  const sT = canvasTex(512, 512, signDraw('#d42a32'));
  add(sign, new THREE.CylinderGeometry(0.4, 0.4, 0.02, 48).rotateX(PI / 2), std(0x9aa0a8, {metalness: 0.5, roughness: 0.5}), 0, 2.55, 0.035);
  add(sign, new THREE.CircleGeometry(0.4, 48), new THREE.MeshStandardMaterial({map: sT, roughness: 0.45, emissive: 0xffffff, emissiveMap: sT, emissiveIntensity: 0.18}), 0, 2.55, 0.047, false);
  // ---------------------------------------------------------------- Blitzersäule
  const P = new THREE.Group(); P.position.set(4.15, 0.14, -24); P.rotation.y = -0.32; scene.add(P);   // leicht zur Fahrbahn gedreht
  const body = std(0xc9ccd2, {roughness: 0.42, metalness: 0.25}), dark = std(0x23262d, {roughness: 0.35, metalness: 0.3}), glass = new THREE.MeshBasicMaterial({map: canvasTex(64, 128, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#2a3346'); gr.addColorStop(0.45, '#121722'); gr.addColorStop(0.55, '#1b2230'); gr.addColorStop(1, '#0b0d13'); g.fillStyle = gr; g.fillRect(0, 0, w, h);})});   // Glas ohne Spiegelung des Blitzes
  add(P, rbox(0.86, 0.14, 0.62, 0.04), std(0x8f939b, {roughness: 0.8}), 0, 0.07, 0);                    // Sockelplatte
  add(P, rbox(0.5, 3.2, 0.42, 0.11, 4), body, 0, 1.74, 0);                                              // Säule
  add(P, rbox(0.54, 0.1, 0.46, 0.04), dark, 0, 3.39, 0);                                                // Kappe
  add(P, rbox(0.54, 0.08, 0.46, 0.03), dark, 0, 0.42, 0);                                               // Fußband
  // Frontseite zur Straße (+z der Gruppe): oben Kamera, darunter Blitz, unten Sensorfeld; dunkle Glasfelder mit Rahmen
  const face = (y, h) => {add(P, rbox(0.4, h + 0.05, 0.03, 0.012), dark, 0, y, 0.212); return add(P, rbox(0.34, h, 0.02, 0.01), glass, 0, y, 0.226, false);};
  face(2.72, 0.42); face(2.02, 0.5); face(1.12, 0.36);
  add(P, new THREE.CylinderGeometry(0.075, 0.085, 0.05, 32).rotateX(PI / 2), std(0x2e333c, {metalness: 0.7, roughness: 0.25}), -0.06, 2.74, 0.245);   // Objektiv
  add(P, new THREE.CircleGeometry(0.052, 32), std(0x0a1a2a, {roughness: 0.05, metalness: 0.9}), -0.06, 2.74, 0.272, false);
  add(P, new THREE.CircleGeometry(0.012, 16), new THREE.MeshBasicMaterial({color: 0x88ffaa}), 0.11, 2.86, 0.238, false);  // Betriebs-LED grün
  // Blitzlinse: im Ruhezustand dunkelrot, beim Blitz grell
  const lensM = new THREE.MeshStandardMaterial({color: 0x3a0a0e, roughness: 0.15, emissive: RED, emissiveIntensity: 0});
  const lens = add(P, rbox(0.26, 0.3, 0.02, 0.03), lensM, 0, 2.02, 0.24, false);
  for (let i = 0; i < 5; i++) add(P, new THREE.BoxGeometry(0.24, 0.006, 0.006), std(0x1a1c22), 0, 1.9 + i * 0.06, 0.252, false);   // Fresnel-Riefen
  // Messstellen-Aufkleber seitlich (neutral, ohne Text) und Wartungsklappe
  add(P, rbox(0.012, 0.5, 0.26, 0.005), std(0xaab0b8, {roughness: 0.5}), -0.252, 1.3, 0);
  add(P, new THREE.BoxGeometry(0.005, 0.03, 0.05), dark, -0.26, 1.3, 0.09);
  // ---------------------------------------------------------------- Blitzlicht: Glühen, Licht auf Straße und Säule, roter Schimmer auf dem Asphalt
  const glow = glowSprite('255,30,45', 1.9, 1); glow.position.set(0, 2.02, 0.32); P.add(glow); glow.material.opacity = 0;
  const L = new THREE.PointLight(0xff2038, 0, 8, 2); L.position.set(-0.6, 1.5, 1.5); P.add(L);   // nah an der Säule, Reichweite 8 m: färbt Säule, Gehweg und Fahrbahn daneben, nicht die Fassaden rosa (vorher 32 m)
  const poolT = canvasTex(256, 256, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(255,40,55,0.55)'); gr.addColorStop(1, 'rgba(255,40,55,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.MeshBasicMaterial({map: poolT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0}));
  pool.rotation.x = -PI / 2; pool.position.set(3.4, 0.02, -23.2); pool.scale.set(0.5, 0.42, 1);   // kleiner roter Schein nur direkt vor der Säule scene.add(pool);
  const flash = {v: 0, set(v) {this.v = v; lensM.emissiveIntensity = 0.25 + v * 7; glow.material.opacity = v; glow.scale.setScalar(0.5 + v * 0.75); L.intensity = v * (o.light ?? 14); pool.material.opacity = v * 0.6;}};
  flash.set(o.flash ?? 0);
  return {sign, pillar: P, lens, flash, flashWorld: () => lens.getWorldPosition(new THREE.Vector3())};
}
