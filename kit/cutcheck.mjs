// Prüft für jede Station (window.DBG.G der Seite), wann sie im Bild ist und ob sie in ruhigen Phasen am Bildrand angeschnitten wird, dazu die größte Änderung der Kamera-Drehgeschwindigkeit.  node kit/cutcheck.mjs <seite> [schritt in s]
import {chromium} from 'playwright';
const [,, page = 'dexit/video3.html', step = '0.1'] = process.argv;
const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
const p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8780/' + page); await p.waitForFunction('window.ready===true', null, {timeout: 240000});
const res = await p.evaluate(step => {
  const {THREE, cam, G, poseAt} = window.DBG, {END_V, MV} = window.ANCH, out = {rows: [], MV, END_V, cam: []};
  const v3 = new THREE.Vector3(), m4 = new THREE.Matrix4();
  const shown = o => {for (let q = o; q; q = q.parent) if (!q.visible) return false; return true;};
  const bbox = g => {let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, n = 0; g.updateWorldMatrix(true, true);
    g.traverse(o => {if (!o.isMesh || !shown(o)) return; const geo = o.geometry; if (!geo.boundingBox) geo.computeBoundingBox(); const bb = geo.boundingBox;
      const mats = []; if (o.isInstancedMesh) {const c = Math.min(o.count, 700); for (let i = 0; i < c; i += Math.max(1, Math.floor(c / 60))) {o.getMatrixAt(i, m4); mats.push(m4.clone().premultiply(o.matrixWorld));} if (c > 0) {o.getMatrixAt(c - 1, m4); mats.push(m4.clone().premultiply(o.matrixWorld));}} else mats.push(o.matrixWorld);
      for (const M of mats) for (let k = 0; k < 8; k++) {v3.set(k & 1 ? bb.max.x : bb.min.x, k & 2 ? bb.max.y : bb.min.y, k & 4 ? bb.max.z : bb.min.z).applyMatrix4(M); const sc = Math.hypot(M.elements[0], M.elements[1], M.elements[2]); if (sc < 0.02) continue; v3.project(cam);
        const px = (v3.x + 1) / 2 * 1080, py = (1 - v3.y) / 2 * 1920; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py); n++;}});
    return n ? [Math.round(x0), Math.round(x1), Math.round(y0), Math.round(y1)] : null;};
  for (let v = 0; v <= END_V; v += +step) {window.setT(v); const r = {v: +v.toFixed(2)}; for (const k in G) r[k] = bbox(G[k]); out.rows.push(r); const ps = poseAt(v); out.cam.push([+v.toFixed(2), ps.az, ps.el, ps.d, ps.t.x, ps.t.y, ps.t.z]);}
  return out;}, step);
await b.close();
const {rows, MV, END_V, cam} = res, fl = Object.entries(MV).filter(([k]) => k !== 'hook').map(([k, v]) => v), inFlight = v => fl.some(([a, b]) => v > a - 0.01 && v < b + 0.01);
const YT = 520, YB = 1330;   // sichtbares Fenster zwischen den Verläufen (ungefähr)
const state = (bb) => {if (!bb) return '-'; const [x0, x1, y0, y1] = bb; if (x1 < 0 || x0 > 1080 || y1 < YT || y0 > YB + 60) return 'o'; if (x0 < -2 || x1 > 1082) return 'X'; if (y1 > YB + 2) return 'B'; return 'I';};
const keys = Object.keys(rows[0]).filter(k => k !== 'v');
for (const k of keys) {let line = '', segs = [], cur = null; for (const r of rows) {const st = state(r[k]), hold = !inFlight(r.v), tag = st === 'X' && hold ? 'CUT' : st === 'B' && hold ? 'LOW' : null;
    if (tag) {if (cur && cur.tag === tag && r.v - cur.b < 0.15) cur.b = r.v; else segs.push(cur = {tag, a: r.v, b: r.v, bb: r[k]});} else cur = null;}
  const vis = []; let c2 = null; for (const r of rows) {const st = state(r[k]); if (st === 'I' || st === 'X' || st === 'B') {if (c2 && r.v - c2[1] < 0.15) c2[1] = r.v; else vis.push(c2 = [r.v, r.v]);}}
  console.log(k.padEnd(8), 'im Bild:', vis.map(([a, b]) => `${a}-${b}`).join(' '), segs.length ? '\n   !! ' + segs.map(s => `${s.tag} ${s.a}-${s.b} [${s.bb}]`).join('  ') : '');}
// Kamera: größte Sprünge von Bild zu Bild
let mx = [0, 0, 0]; for (let i = 2; i < cam.length; i++) {const d1 = cam[i].slice(1).map((x, j) => x - cam[i - 1][j + 1]), d0 = cam[i - 1].slice(1).map((x, j) => x - cam[i - 2][j + 1]); const acc = Math.abs(d1[0] - d0[0]); if (acc > mx[0]) mx = [acc, cam[i][0], d1[0]];}
console.log('größte Änderung der Drehgeschwindigkeit (Grad je Schritt²):', mx[0].toFixed(3), 'bei', mx[1], 'Flüge:', JSON.stringify(Object.fromEntries(Object.entries(MV).map(([k, v]) => [k, v.map(x => +x.toFixed(2))]))));
