// Die Karte als 3D-Körper (three.js): Maße wie echt, 1 Einheit = 1 Karteneinheit / 1000, also 1,600 x 1,009 x 0,0142. Sie liegt in der xy-Ebene, Vorderseite nach +z, Rückseite nach -z.
//   const k = await karte3d({skala: 4, daten, lupe: [{seite:'vorn', x, y, w, h, skala: 16}]});  scene.add(k.g);  k.holo.value = 0…1 (Stärke);  k.ort(x, y, seite) → Vector3 auf der Oberfläche (Karteneinheiten, im Raum der Gruppe k.g)
// lupe: Ausschnitte in höherer Auflösung für Nahaufnahmen (liegen 0,0001 über der Karte). Das Hologramm schimmert mit Blickwinkel und Licht.
import * as THREE from 'three'; import {laden, karte, B, H, ECKE} from './karte.js';
export const DICKE = .0142;
const tex = (c, srgb, an = 16) => {const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = an; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;};
export function stoff(opt, holoU, bump = 1.4) {   // Kunststoffkarte: seidenmatt mit Klarlack, Schrift als Relief, Hologramm im Shader
  const f = tex(karte({...opt, ebene: 'farbe'}), true), r = tex(karte({...opt, ebene: 'relief', skala: Math.min(opt.skala, 8)}), false), h = tex(karte({...opt, ebene: 'holo', skala: Math.min(opt.skala, 6)}), false);
  const m = new THREE.MeshPhysicalMaterial({map: f, bumpMap: r, bumpScale: bump, roughness: .42, metalness: 0, clearcoat: .55, clearcoatRoughness: .22, sheen: 0});
  m.onBeforeCompile = s => {s.uniforms.uHolo = {value: h}; s.uniforms.uStark = holoU;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D uHolo; uniform float uStark; vec3 farbrad(float p){return clamp(abs(fract(p+vec3(0.,.667,.333))*6.-3.)-1.,0.,1.);}`)
      .replace('#include <opaque_fragment>', `{vec2 hl=texture2D(uHolo,vMapUv).rg; vec3 vv=normalize(vViewPosition); float nv=dot(vv,normal); float ph=hl.g*1.3+(vv.x*2.6+vv.y*3.4)+vMapUv.x*.9-vMapUv.y*.5;
 float schalt=smoothstep(.15,.85,.5+.5*sin(ph*6.2832*.8)); vec3 hc=mix(vec3(.25,1.,.35),farbrad(ph*.55+.3),.55); float licht=clamp(dot(outgoingLight,vec3(.333))*1.25,0.,1.4);
 outgoingLight+=hl.r*uStark*(.14+.86*schalt)*hc*licht*(.55+.9*pow(1.-clamp(nv,0.,1.),1.2));}
#include <opaque_fragment>`);};
  m.customProgramCacheKey = () => 'karte-holo'; return m;
}
const flaeche = (x, y, w, h, rund, hinten) => {   // ebenes Stück mit UV 0…1 über seinen Ausschnitt, auf Wunsch mit runden Ecken
  const s = new THREE.Shape(), X = x / 1000 - .8, Y = .5045 - (y + h) / 1000, W = w / 1000, G = h / 1000, r = rund ? ECKE / 1000 : 0;
  s.moveTo(X + r, Y); s.lineTo(X + W - r, Y); if (r) s.absarc(X + W - r, Y + r, r, -Math.PI / 2, 0); s.lineTo(X + W, Y + G - r); if (r) s.absarc(X + W - r, Y + G - r, r, 0, Math.PI / 2); s.lineTo(X + r, Y + G); if (r) s.absarc(X + r, Y + G - r, r, Math.PI / 2, Math.PI); s.lineTo(X, Y + r); if (r) s.absarc(X + r, Y + r, r, Math.PI, 1.5 * Math.PI);
  const g = new THREE.ShapeGeometry(s, 24), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, (p.getX(i) - X) / W, (p.getY(i) - Y) / G); return [g, s];};
export async function karte3d({skala = 4, daten = {}, lupe = [], holo = .55, hinten = true, bump = 1.4} = {}) {
  await laden(); const g = new THREE.Group(), U = {value: holo}, [fv, form] = flaeche(0, 0, B, H, true);
  const rand = new THREE.ExtrudeGeometry(form, {depth: DICKE - .004, bevelEnabled: true, bevelThickness: .002, bevelSize: .002, bevelOffset: -.002, bevelSegments: 3, curveSegments: 24}); rand.translate(0, 0, -DICKE / 2 + .002);
  const kern = new THREE.Mesh(rand, new THREE.MeshPhysicalMaterial({color: '#e9ece6', roughness: .4, clearcoat: .4, clearcoatRoughness: .3})); kern.castShadow = kern.receiveShadow = true; g.add(kern);
  const seiten = {}; for (const s of hinten ? ['vorn', 'hinten'] : ['vorn']) {const m = new THREE.Mesh(fv, stoff({seite: s, skala, daten}, U, bump)); m.position.z = DICKE / 2 + .00015; m.receiveShadow = true; const d = new THREE.Group(); d.add(m); if (s === 'hinten') d.rotation.y = Math.PI; g.add(d); seiten[s] = {gruppe: d, flaeche: m};}
  for (const l of lupe) {const [q] = flaeche(l.x, l.y, l.w, l.h, false), m = new THREE.Mesh(q, stoff({seite: l.seite || 'vorn', skala: l.skala || 14, x: l.x, y: l.y, w: l.w, h: l.h, daten}, U, bump)); m.position.z = DICKE / 2 + .0003; m.receiveShadow = true; seiten[l.seite || 'vorn'].gruppe.add(m);}
  const ort = (x, y, s = 'vorn') => {const v = new THREE.Vector3(x / 1000 - .8, .5045 - y / 1000, DICKE / 2); if (s === 'hinten') {v.x *= -1; v.z *= -1;} return v;};
  return {g, holo: U, ort, seiten, kern};
}
