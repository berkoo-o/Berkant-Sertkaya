// Zeichen-Looks (Stil 5 Tusche, Stil 7 Kreide): Lambert-Material mit Schraffur im Bildraum und Kantenlinien aus Normalen und Tiefe.
import {THREE, W, H} from './common.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
// mode 0: dunkle Tusche auf hellem Papier (Schraffur, wo es dunkel ist); mode 1: helle Kreide auf dunkler Tafel (Schraffur, wo Licht ist)
export function hatchMat(o) {
  const m = new THREE.MeshLambertMaterial({color: 0xffffff});
  m.onBeforeCompile = sh => {
    sh.uniforms.uBase = {value: new THREE.Color(o.base)}; sh.uniforms.uInk = {value: new THREE.Color(o.ink)}; sh.uniforms.uMode = {value: o.mode ?? 0};
    sh.uniforms.uGap = {value: o.gap ?? 7}; sh.uniforms.uLo = {value: o.lo ?? [0.74, 0.5, 0.3]};
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      uniform vec3 uBase, uInk; uniform float uMode, uGap; uniform vec3 uLo;
      float hh(vec2 p){return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);}
      float ln(float v, float w){float f = abs(fract(v) - 0.5) * 2.0; return 1.0 - smoothstep(w * 0.55, w, f);}`)
      .replace('#include <opaque_fragment>', `
      float lum = dot(outgoingLight, vec3(0.299, 0.587, 0.114)) * 2.6;
      if (uMode > 0.5) lum = 1.0 - lum;
      vec2 fc = gl_FragCoord.xy;
      float a = 0.0;
      a = max(a, step(lum, uLo.x) * ln((fc.x + fc.y) / uGap, 0.22));
      a = max(a, step(lum, uLo.y) * ln((fc.x - fc.y) / uGap, 0.22));
      a = max(a, step(lum, uLo.z) * ln(fc.y / (uGap * 0.7), 0.3));
      if (uMode > 0.5) a *= 0.55 + 0.45 * step(0.35, hh(floor(fc / 3.0)));
      outgoingLight = mix(uBase, uInk, a);
      #include <opaque_fragment>`);};
  m.customProgramCacheKey = () => 'hatch' + (o.mode ?? 0) + o.base + o.ink + (o.gap ?? 7);
  return m;}
// Kantenlinien: Normalen und Tiefe in eigenes Ziel rendern, dann im Nachbearbeitungsschritt vergleichen
export function edgeSetup(renderer, scene, cam, o = {}) {
  const depth = new THREE.DepthTexture(W, H); depth.type = THREE.UnsignedIntType;
  const rt = new THREE.WebGLRenderTarget(W, H, {depthTexture: depth}); const nm = new THREE.MeshNormalMaterial();
  const pass = new ShaderPass({uniforms: {tDiffuse: {value: null}, tN: {value: rt.texture}, tD: {value: depth}, res: {value: new THREE.Vector2(W, H)},
      ink: {value: new THREE.Color(o.ink ?? 0x1f1d22)}, near: {value: cam.near}, far: {value: cam.far}, jit: {value: o.jitter ?? 0}, wid: {value: o.width ?? 1.4}},
    vertexShader: 'varying vec2 vUv; void main(){vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);}',
    fragmentShader: `uniform sampler2D tDiffuse, tN, tD; uniform vec2 res; uniform vec3 ink; uniform float near, far, jit, wid; varying vec2 vUv;
      float lin(float d){float z = d * 2.0 - 1.0; return (2.0 * near * far) / (far + near - z * (far - near));}
      float hh(vec2 p){return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);}
      void main(){vec4 c = texture2D(tDiffuse, vUv); vec2 px = wid / res;
        vec3 n0 = texture2D(tN, vUv).rgb; float d0 = lin(texture2D(tD, vUv).r); float e = 0.0;
        vec2 off[4]; off[0] = vec2(px.x, 0.0); off[1] = vec2(-px.x, 0.0); off[2] = vec2(0.0, px.y); off[3] = vec2(0.0, -px.y);
        for (int i = 0; i < 4; i++) {vec3 n = texture2D(tN, vUv + off[i]).rgb; float d = lin(texture2D(tD, vUv + off[i]).r);
          e = max(e, length(n - n0) * (${(o.ns ?? 1.3).toFixed(2)})); e = max(e, abs(d - d0) / d0 * (${(o.ds ?? 30).toFixed(1)}));}
        e = smoothstep(0.32, 0.75, e);
        if (jit > 0.0) e *= 0.35 + 0.65 * step(jit, hh(floor(gl_FragCoord.xy / 2.0)));
        gl_FragColor = vec4(mix(c.rgb, ink, e), c.a);}`});
  const prep = () => {const hidden = []; scene.traverse(x => {if (x.visible && (x.userData.noEdge || x.isSprite || x.isPoints)) {x.visible = false; hidden.push(x);}});
    const bg = scene.background; scene.background = null; scene.overrideMaterial = nm; renderer.setRenderTarget(rt); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, cam);
    renderer.setRenderTarget(null); scene.overrideMaterial = null; scene.background = bg; hidden.forEach(x => x.visible = true);};
  return {pass, prep};}
