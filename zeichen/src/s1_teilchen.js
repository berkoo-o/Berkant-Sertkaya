// Weiche Teilchen, immer zur Kamera gedreht: Gischt, Dampf, Funken. const w = new Wolke(n, {farbe: [r, g, b], plus (addierend), hart: 0…1, ro}); w.setze(i, x, y, z, halbmesser, deckkraft, streckung in z); w.fertig(); w.o = Mesh
import * as THREE from 'three';
export class Wolke {
  constructor(n, {farbe = [1, 1, 1], plus = false, hart = 0, ro = 4, nebel = true} = {}) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); this.a.setUsage(THREE.DynamicDrawUsage); this.b.setUsage(THREE.DynamicDrawUsage); g.setAttribute('ort', this.a); g.setAttribute('mehr', this.b); g.instanceCount = n;
    this.o = new THREE.Mesh(g, new THREE.ShaderMaterial({uniforms: {farbe: {value: new THREE.Color(...farbe)}, hart: {value: hart}}, transparent: true, depthWrite: false, blending: plus ? THREE.AdditiveBlending : THREE.NormalBlending, vertexShader: `attribute vec4 ort; attribute vec2 mehr; varying vec2 q; varying float d; void main(){ q = position.xy; d = mehr.x; vec4 p = modelViewMatrix * vec4(ort.xyz, 1.); float s = length(modelMatrix[0].xyz); p.xy += position.xy * ort.w * s * vec2(1., 1. + mehr.y); gl_Position = projectionMatrix * p; if (ort.w <= 0. || mehr.x <= 0.) gl_Position = vec4(2., 2., 2., 1.); }`,
      fragmentShader: `uniform vec3 farbe; uniform float hart; varying vec2 q; varying float d; void main(){ float r = dot(q, q); if (r > 1.) discard; float a = mix(pow(1. - r, 2.) , smoothstep(1., .35, r), hart) * d; gl_FragColor = vec4(farbe, min(a, 1.)); }`})); this.o.frustumCulled = false; this.o.renderOrder = ro;}
  setze(i, x, y, z, r, a, st = 0) {this.a.setXYZW(i, x, y, z, r); this.b.setXY(i, a, st);}
  fertig() {this.a.needsUpdate = true; this.b.needsUpdate = true;}
}
