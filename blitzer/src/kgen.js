// Baukasten-Fabrik für die Stile 2–4: gleiche Schnittstelle wie in s1.js (K.box, K.cyl …), nur Materialien und Extras sind je Stil anders.
import {THREE, PI, rbox, canvasTex, prismGeo, pyramidGeo, hexStr, glowSprite} from './common.js';
export function makeK(scene, st) {
  const root = new THREE.Group(); scene.add(root);
  const add = (p, geo, m, x, y, z) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; p.add(o); st.onMesh?.(o); return o;};
  const K = {root, C: st.C, hex: hexStr, coinH: st.coinH ?? 0.02, add,
    G: (p, x, y, z, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; p.add(g); return g;},
    box: (p, w, h, d, col, x, y0, z, o = {}) => {const m = add(p, st.boxGeo ? st.boxGeo(w, h, d, o) : rbox(w, h, d, (o.r ?? 0.02) * (st.round ?? 1)), o.glass ? st.glass(col) : st.mat(col, {w, h, d}), x, y0 + h / 2, z); st.afterBox?.(K, p, m, w, h, d, col, x, y0, z, o); return m;},
    cyl: (p, r, h, col, x, y0, z, o = {}) => {if (o.ring) return add(p, new THREE.TorusGeometry(r, 0.009, 8, 24), st.mat(col, {}), x, y0, z);
      const m = add(p, new THREE.CylinderGeometry(r, r, h, 24), st.mat(col, {}), x, o.axis ? y0 : y0 + h / 2, z); if (o.axis === 'z') m.rotation.x = PI / 2; st.afterCyl?.(K, p, m, r, h, col, o); return m;},
    ball: (p, r, col, x, y, z, o = {}) => {const m = add(p, st.ballGeo ? st.ballGeo(r) : new THREE.IcosahedronGeometry(r, 3), st.mat(col, {ball: 1}), x, y, z); if (o.squash) m.scale.y = o.squash; return m;},
    prism: (p, w, h, d, col, x, y0, z, o = {}) => add(p, o.pyramid ? pyramidGeo(w, h) : prismGeo(w, h, d), st.mat(col, {roof: 1}), x, y0, z),
    plate: (p, w, h, draw, x, y, z, o = {}) => {const px = o.px || 512, t = canvasTex(px, Math.round(px * h / w), draw);
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), st.plateMat ? st.plateMat(t) : new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.8}));
      m.position.set(x, y, z); if (o.ry) m.rotation.y = o.ry; m.receiveShadow = true; p.add(m); return m;},
    base: (w, d) => st.base(K, w, d),
    tree: (p, x, z, s) => st.tree(K, p, x, z, s),
    coin: (p, x, y, z, o = {}) => st.coin(K, p, x, y, z, o),
    flash: (p, x, y, z) => st.flash(K, p, x, y, z)};
  return K;}
export {glowSprite};
