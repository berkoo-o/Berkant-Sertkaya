// Straßendetails für den Cockpit-Look (blaue Stunde im Dezember, Wunsch vom 09.12.2026: „etwas heller, nicht so dunkel, mit ganz vielen Details“).
// LED-Laternen mit Lichterketten und Sternen, Straßenbäume mit Baumscheiben, Haltestelle, Litfaßsäule, Ampeln, blaue Schilder, Möbel,
// Weihnachtsbaum und Glühweinstand an der ersten Kreuzung, Fußgänger, ein Radfahrer, Gegenverkehr und Autos in den Querstraßen.
// buildStreet(ctx) gibt die beweglichen Dinge zurück: {cars, people, cyclists, occ}. Jedes Element hat obj (Group) und path {a, b, len} sowie set(d)
// (stellt das Objekt d Meter weit auf seinen Weg), Läufer zusätzlich walk(phase). In der Vorschau steht alles still.
// Leistung: alles Statische ist je Material zusammengefasst, Leuchten sind emissive Flächen plus Glühpunkte (ein Points-Objekt) und Boden-Decals, keine echten Lichter.
// Rot kommt nirgends vor (reserviert für den Blitz). Frei gehalten: Blitzersäule, Schild 50, Gegenverkehr bei z -46, Sichtlinie zur Säule, rechte Spur.
export function buildStreet(ctx, o = {}) {
  const {THREE, BGU, scene, R, ROAD, CROSS, KEEP, inCross, PI, canvasTex, std} = ctx;
  const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a, b) => a + (b - a) * R(), pick = a => a[Math.floor(R() * a.length)];
  const Y = 0.14, root = new THREE.Group(); root.name = 'strasse'; scene.add(root);

  // ================================================================ Bausteine: Geometrie je Material sammeln, Rahmen mit Position und Drehung
  const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = V(), _s = V(), _c = new THREE.Color(), UP = V(0, 1, 0), I4 = new THREE.Matrix4();
  const M4 = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(_v.set(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz)), Array.isArray(s) ? _s.set(...s) : _s.set(s, s, s));
  const sink = () => new Map();
  const SKIP = o.skip, skipP = (x, y, z) => SKIP && z < SKIP[0] && z > SKIP[1] && (Math.abs(x) > 3.4 || y > 5.2);   // Tunnel (o.skip = [z oben, z unten]): dort steht nichts auf den Gehwegen
  function put(sk, mat, geo, m, col) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); g.applyMatrix4(m);
    if (SKIP && sk === ST) {g.computeBoundingBox(); const c = g.boundingBox.getCenter(V()); if (skipP(c.x, c.y, c.z)) return;}
    const keep = col == null && mat.vertexColors && g.attributes.color; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', keep ? 'color' : ''].includes(k)) g.deleteAttribute(k);
    const n = g.attributes.position.count; if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    if (mat.vertexColors && !keep) {_c.set(col ?? 0xffffff); const a = new Float32Array(n * 3); for (let i = 0; i < n * 3; i += 3) {a[i] = _c.r; a[i + 1] = _c.g; a[i + 2] = _c.b;} g.setAttribute('color', new THREE.BufferAttribute(a, 3));}
    g.clearGroups(); (sk.get(mat) || sk.set(mat, []).get(mat)).push(g);
  }
  const frame = (sk, m) => ({sk, m,
    f: (x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) => frame(sk, m.clone().multiply(M4(x, y, z, rx, ry, rz))),
    p(mat, geo, x = 0, y = 0, z = 0, col, rx = 0, ry = 0, rz = 0, s = 1) {put(sk, mat, geo, m.clone().multiply(M4(x, y, z, rx, ry, rz, s)), col); return this;},
    rod(mat, a, b, r0, r1 = r0, col, seg = 6) {const d = b.clone().sub(a), L = d.length(); if (L < 1e-4) return this;
      put(sk, mat, new THREE.CylinderGeometry(r1, r0, L, seg, 1, true).translate(0, L / 2, 0), m.clone().multiply(new THREE.Matrix4().compose(a, _q.setFromUnitVectors(UP, d.normalize()), _s.set(1, 1, 1))), col); return this;},
    pt: (x, y, z) => V(x, y, z).applyMatrix4(m)});
  const at = (sk, x, y, z, ry = 0) => frame(sk, M4(x, y, z, 0, ry, 0));
  function build(sk, parent, shadow = true) {for (const [mat, list] of sk) {const me = new THREE.Mesh(BGU.mergeGeometries(list), mat);
    me.castShadow = shadow && !mat.userData.nc; me.receiveShadow = !mat.userData.nr; parent.add(me);} sk.clear(); return parent;}
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), rb = (w, h, d, r = 0.02, s = 1) => ctx.rbox(w, h, d, r, s);
  const cyl = (rt, rbt, h, s = 12, open = false) => new THREE.CylinderGeometry(rt, rbt, h, s, 1, open);
  const sph = (r, a = 10, b = 8, ...x) => new THREE.SphereGeometry(r, a, b, ...x), cap = (r, l, s = 8) => new THREE.CapsuleGeometry(r, l, 3, s);
  const tor = (r, t, a = 6, b = 16, arc = PI * 2) => new THREE.TorusGeometry(r, t, a, b, arc), oct = r => new THREE.OctahedronGeometry(r);
  const ico = (r, jit = 0.18) => {const g = new THREE.IcosahedronGeometry(r, 1), p = g.attributes.position, mp = new Map();   // Laubkrone: unregelmäßig, mit Facetten
    for (let i = 0; i < p.count; i++) {const k = p.getX(i).toFixed(3) + p.getY(i).toFixed(3) + p.getZ(i).toFixed(3); if (!mp.has(k)) mp.set(k, 1 + (R() - 0.5) * jit); const f = mp.get(k); p.setXYZ(i, p.getX(i) * f, p.getY(i) * f, p.getZ(i) * f);}
    g.computeVertexNormals(); return g;};
  const starShape = (r1, r2) => {const sh = new THREE.Shape(); for (let i = 0; i <= 10; i++) {const a = PI / 2 + i * PI / 5, r = i % 2 ? r2 : r1; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(0, r1);} return sh;};
  const starGeo = (r1, d = 0.04, hole = true) => {const sh = starShape(r1, r1 * 0.45); if (hole) sh.holes.push(new THREE.Path(starShape(r1 * 0.74, r1 * 0.3).getPoints()));
    return new THREE.ExtrudeGeometry(sh, {depth: d, bevelEnabled: false}).translate(0, 0, -d / 2);};

  // ================================================================ Freiflächen-Buchhaltung: meldet Überschneidungen, Freihaltezonen, Sichtlinie und Häuserzone
  const occ = [];
  function claim(x0, x1, z0, z1, what, h = 2) {
    [x0, x1] = [Math.min(x0, x1), Math.max(x0, x1)]; [z0, z1] = [Math.min(z0, z1), Math.max(z0, z1)];
    for (const q of occ) if (x0 < q.x1 && x1 > q.x0 && z0 < q.z1 && z1 > q.z0) console.warn('Kollision:', what, '<->', q.what, x0.toFixed(2), z0.toFixed(2));
    for (const k of KEEP) {const cx = Math.max(x0, Math.min(k.x, x1)), cz = Math.max(z0, Math.min(k.z, z1)); if (Math.hypot(cx - k.x, cz - k.z) < k.r) console.warn('Freihaltezone:', what, '<->', k.what);}
    if (h > 0.5 && x1 > 3.5 && x0 < 6.5 && z0 < -4 && z1 > -30) console.warn('Sichtlinie Blitzer:', what);
    if (x1 > 0.05 && x0 < 3.5 && z1 > -70 && z0 < 5) console.warn('rechte Spur:', what);
    if ((x0 < -7.5 || x1 > 7.5) && !inCross(z0, -0.01) && !inCross(z1, -0.01)) console.warn('Häuserzone:', what);
    const q = {x0, x1, z0, z1, what}; occ.push(q); return q;}
  const claimR = (x, z, r, what, h) => claim(x - r, x + r, z - r, z + r, what, h);
  for (const [x0, x1, z0, z1, what] of o.reserve ?? []) claim(x0, x1, z0, z1, what, 0);   // Flächen, die fahrt.js später belegt (Lieferwagen, Polizei)

  // ================================================================ Materialien (wenige, mit Vertex-Farben)
  const mk = (p, nc, nr) => {const m = new THREE.MeshStandardMaterial(p); m.userData.nc = !!nc; m.userData.nr = !!nr; return m;};
  const VC = mk({vertexColors: true, roughness: 0.86}), LACK = mk({vertexColors: true, roughness: 0.36, metalness: 0.3}), CHROM = mk({vertexColors: true, roughness: 0.24, metalness: 0.85});
  const GLAS = mk({color: 0xd8e8f2, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.2, depthWrite: false}, true, true);
  const SCHEIBE = mk({color: 0x1b2330, roughness: 0.07, metalness: 0.55});
  const WARM = mk({color: 0xfff0d2, emissive: 0xffc77e, emissiveIntensity: 2.0}, true, true), LED = mk({color: 0xffffff, emissive: 0xfff1de, emissiveIntensity: 3.0}, true, true);
  const INNEN = mk({color: 0xffe2b0, emissive: 0xffbe72, emissiveIntensity: 1.25}, true, true), GRUEN = mk({color: 0xc8ffe4, emissive: 0x1fff86, emissiveIntensity: 3.2}, true, true);
  const CURB = std(0xc9c9cf, {roughness: 0.7}), LINE = std(0xf2f2ec, {roughness: 0.55});
  const pave = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#9a9aa0'; g.fillRect(0, 0, w, h); const s = 64; for (let y = 0; y < h; y += s / 2) for (let x = 0; x < w; x += s) {const v = 150 + R() * 22; g.fillStyle = `rgb(${v},${v},${v + 3})`; g.fillRect(x + ((y / (s / 2)) % 2 ? s / 2 : 0) + 1, y + 1, s - 2, s / 2 - 2);}
    for (let i = 0; i < 3000; i++) {g.fillStyle = 'rgba(0,0,0,0.06)'; g.fillRect(R() * w, R() * h, 2, 2);}}, {rep: [1, 1]});
  const PFL = mk({map: pave, roughness: 0.9});

  // ================================================================ Textur-Atlas: alle Schilder, Plakate und Bodendeckel in einer Textur
  const AW = 2048, acv = document.createElement('canvas'); acv.width = acv.height = AW; const AG = acv.getContext('2d');
  const AT = new THREE.CanvasTexture(acv); AT.colorSpace = THREE.SRGBColorSpace; AT.anisotropy = 8;
  let ax = 0, ay = 0, ah = 0;
  function reg(w, h, draw) {if (ax + w > AW) {ax = 0; ay += ah + 12; ah = 0;} const x = ax, y = ay; ax += w + 12; ah = Math.max(ah, h);
    AG.save(); AG.translate(x, y); AG.beginPath(); AG.rect(0, 0, w, h); AG.clip(); draw(AG, w, h); AG.restore();
    return {u0: (x + 0.5) / AW, u1: (x + w - 0.5) / AW, v0: 1 - (y + h - 0.5) / AW, v1: 1 - (y + 0.5) / AW};}
  const remap = (geo, r) => {const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, r.u0 + uv.getX(i) * (r.u1 - r.u0), r.v0 + uv.getY(i) * (r.v1 - r.v0)); return geo;};
  const card = (r, w, h) => remap(new THREE.PlaneGeometry(w, h), r), disc = (r, rad) => remap(new THREE.CircleGeometry(rad, 40), r);
  const TX = (g, s, x, y, px, col, {w = 800, fam = '"Inter Tight"', max = 1e4, al = 'center'} = {}) => {do g.font = `${w} ${px}px ${fam}`; while (g.measureText(s).width > max && (px -= 1) > 6);
    g.fillStyle = col; g.textAlign = al; g.textBaseline = 'middle'; g.fillText(s, x, y);};
  const RR = (g, x, y, w, h, r, col) => {g.fillStyle = col; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill();};
  const LN = (g, pts, lw, col) => {g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke();};
  const STAR = (g, cx, cy, r1, r2, col) => {g.fillStyle = col; g.beginPath(); for (let i = 0; i < 10; i++) {const a = -PI / 2 + i * PI / 5, r = i % 2 ? r2 : r1; g.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);} g.closePath(); g.fill();};
  const BLUE = '#1f5fae', WH = '#f4f4f2', INK = '#17181c';
  const street = name => (g, w, h) => {RR(g, 0, 0, w, h, 10, WH); g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.roundRect(9, 9, w - 18, h - 18, 6); g.stroke(); TX(g, name, w / 2, h / 2 + 2, 60, INK, {w: 600, max: w - 60});};
  const grate = round => (g, w, h) => {const c = w / 2; g.fillStyle = '#3d3f44'; if (round) {g.beginPath(); g.arc(c, c, c - 2, 0, 7); g.fill();} else g.fillRect(0, 0, w, h);
    g.strokeStyle = '#202125'; g.lineWidth = 6; for (let a = 0; a < 40; a++) {const t = a / 40 * PI * 2; g.beginPath(); g.moveTo(c + Math.cos(t) * 50, c + Math.sin(t) * 50); g.lineTo(c + Math.cos(t) * (c - 14), c + Math.sin(t) * (c - 14)); g.stroke();}
    g.strokeStyle = '#55575d'; g.lineWidth = 5; for (const r of [48, 80, c - 10]) {g.beginPath(); g.arc(c, c, r, 0, 7); g.stroke();} if (!round) {g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);}
    g.fillStyle = '#2b2520'; g.beginPath(); g.arc(c, c, 44, 0, 7); g.fill();};
  const A = {
    z350: reg(256, 256, (g, w, h) => {RR(g, 2, 2, w - 4, h - 4, 24, WH); RR(g, 12, 12, w - 24, h - 24, 16, BLUE); g.fillStyle = WH; g.beginPath(); g.moveTo(w / 2, 32); g.lineTo(w - 30, h - 40); g.lineTo(30, h - 40); g.closePath(); g.fill();
      g.fillStyle = INK; for (let i = 0; i < 6; i++) g.fillRect(64 + i * 22, h - 68, 12, 16); g.beginPath(); g.arc(134, 88, 12, 0, 7); g.fill();
      LN(g, [[131, 106], [123, 142]], 13, INK); LN(g, [[123, 142], [106, 174]], 10, INK); LN(g, [[123, 142], [144, 172]], 10, INK); LN(g, [[129, 114], [108, 130]], 8, INK); LN(g, [[129, 114], [150, 128]], 8, INK);}),
    p: reg(256, 256, (g, w, h) => {RR(g, 2, 2, w - 4, h - 4, 24, WH); RR(g, 12, 12, w - 24, h - 24, 16, BLUE); TX(g, 'P', w / 2, h / 2 + 8, 200, WH);}),
    pz: reg(256, 96, (g, w, h) => {RR(g, 0, 0, w, h, 8, WH); g.strokeStyle = INK; g.lineWidth = 4; g.strokeRect(9, 9, w - 18, h - 18); TX(g, 'Mo–Sa 8–20 h', w / 2, h / 2 + 2, 40, INK, {w: 600, max: w - 44});}),
    einbahn: reg(512, 144, (g, w, h) => {RR(g, 2, 2, w - 4, h - 4, 14, WH); RR(g, 10, 10, w - 20, h - 20, 9, BLUE); g.fillStyle = WH; g.beginPath(); g.moveTo(30, 46); g.lineTo(392, 46); g.lineTo(392, 24);
      g.lineTo(488, h / 2); g.lineTo(392, h - 24); g.lineTo(392, h - 46); g.lineTo(30, h - 46); g.closePath(); g.fill(); TX(g, 'Einbahnstraße', 210, h / 2 + 1, 40, INK, {w: 600, max: 336});}),
    lin: reg(512, 112, street('Lindenstraße')), gar: reg(512, 112, street('Gartenstraße')),
    hz: reg(256, 256, (g, w, h) => {g.fillStyle = '#f5c400'; g.beginPath(); g.arc(w / 2, h / 2, 127, 0, 7); g.fill(); g.strokeStyle = '#1a7a45'; g.lineWidth = 15; g.beginPath(); g.arc(w / 2, h / 2, 104, 0, 7); g.stroke(); TX(g, 'H', w / 2, h / 2 + 6, 150, '#1a7a45');}),
    hname: reg(320, 72, (g, w, h) => {RR(g, 0, 0, w, h, 6, WH); TX(g, 'Lindenstraße', w / 2, h / 2 + 1, 40, INK, {w: 600, max: w - 24});}),
    linien: reg(256, 72, (g, w, h) => {RR(g, 0, 0, w, h, 6, WH); ['12', '34', 'N5'].forEach((s, i) => {RR(g, 14 + i * 80, 10, 68, 52, 6, '#1a7a45'); TX(g, s, 48 + i * 80, 37, 34, WH);});}),
    fahrplan: reg(192, 256, (g, w, h) => {g.fillStyle = '#f7f7f3'; g.fillRect(0, 0, w, h); g.fillStyle = '#1a7a45'; g.fillRect(0, 0, w, 34); TX(g, 'Fahrplan', w / 2, 18, 20, '#fff', {w: 600, fam: 'Poppins'});
      g.fillStyle = '#9aa0a8'; for (let r = 0; r < 14; r++) for (let c = 0; c < 3; c++) g.fillRect(12 + c * 60, 50 + r * 14, 28 + R() * 20, 5);}),
    werbung: reg(384, 640, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#13234b'); gr.addColorStop(1, '#2a4580'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 80; i++) {const x = R() * w, y = R() * h * 0.55, r = 2 + R() * 10, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, 'rgba(255,214,150,0.8)'); q.addColorStop(1, 'rgba(255,214,150,0)'); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r);}
      STAR(g, w / 2, 150, 72, 30, '#f2c86b'); TX(g, 'Weihnachts-', w / 2, 300, 62, '#fff4dc', {max: w - 44}); TX(g, 'markt', w / 2, 364, 62, '#fff4dc', {max: w - 44});
      TX(g, 'ab 27.11.', w / 2, 456, 76, '#f2c86b', {max: w - 44}); TX(g, 'Marktplatz · täglich 11–21 Uhr', w / 2, 560, 22, '#dfe6f5', {w: 500, fam: 'Poppins', max: w - 40});}),
    litfass: reg(1024, 512, (g, w, h) => {g.fillStyle = '#2d4a3d'; g.fillRect(0, 0, w, h);
      const P = [['#1f3a66', 'Jazz', 'im Hafen', '#f2c86b', 'Fr 12.12.'], ['#f0c63c', 'Floh-', 'markt', '#1d2433', 'So 14.12.'], ['#5d4a7e', 'Theater', 'Die lange Nacht', '#f4e9ff', 'ab 5.12.'],
        ['#2f7f86', 'Eisbahn', 'am Markt', '#ffffff', 'ab 1.12.'], ['#e9e2d0', 'Lesung', 'Stadtbibliothek', '#2b3a55', 'Do 11.12.'], ['#3f6b4a', 'Chor-', 'konzert', '#f6f1df', 'Sa 20.12.']], pw = w / P.length;
      P.forEach(([bg, a, b, ink, d], i) => {const x = i * pw + 8, y = 30, ww = pw - 16, hh = h - 60; g.fillStyle = bg; g.fillRect(x, y, ww, hh); g.globalAlpha = 0.28; g.fillStyle = ink;
        if (i % 2) STAR(g, x + ww / 2, y + hh * 0.3, ww * 0.34, ww * 0.15, ink); else {g.beginPath(); g.arc(x + ww / 2, y + hh * 0.3, ww * 0.3, 0, 7); g.fill();} g.globalAlpha = 1;
        TX(g, a, x + ww / 2, y + hh * 0.6, 44, ink, {max: ww - 18}); TX(g, b, x + ww / 2, y + hh * 0.72, 26, ink, {w: 600, max: ww - 18}); TX(g, d, x + ww / 2, y + hh * 0.88, 20, ink, {w: 500, fam: 'Poppins', max: ww - 18});});}),
    gluehwein: reg(512, 128, (g, w, h) => {RR(g, 0, 0, w, h, 14, '#4b3121'); RR(g, 8, 8, w - 16, h - 16, 10, '#6a4630'); TX(g, 'Glühwein', w / 2, h / 2 + 4, 76, '#fff0cf', {max: w - 130});
      STAR(g, 44, h / 2, 22, 9, '#ffd27a'); STAR(g, w - 44, h / 2, 22, 9, '#ffd27a');}),
    display: reg(512, 96, (g, w, h) => {g.fillStyle = '#0b0c0f'; g.fillRect(0, 0, w, h); TX(g, '12', 60, h / 2 + 2, 62, '#ffd890'); TX(g, 'Marktplatz', 300, h / 2 + 2, 56, '#ffd890', {w: 600, max: 360});}),
    kz: reg(256, 56, (g, w, h) => {RR(g, 0, 0, w, h, 6, '#f2f2ee'); g.strokeStyle = '#222'; g.lineWidth = 3; g.strokeRect(3, 3, w - 6, h - 6); g.fillStyle = '#2a49a8'; g.fillRect(4, 4, 26, h - 8); TX(g, 'F·UN 925', 146, h / 2 + 2, 36, INK, {w: 600, max: 200});}),
    taster: reg(64, 96, (g, w, h) => {RR(g, 0, 0, w, h, 8, '#f2c22e'); RR(g, 10, 12, w - 20, 22, 4, '#2a2a2a'); g.fillStyle = '#f2f2f2'; g.beginPath(); g.arc(w / 2, 64, 12, 0, 7); g.fill();}),
    kanal: reg(192, 192, (g, w, h) => {const c = w / 2; g.fillStyle = '#62646a'; g.beginPath(); g.arc(c, c, 94, 0, 7); g.fill(); g.fillStyle = '#3c3e43'; g.beginPath(); g.arc(c, c, 84, 0, 7); g.fill();
      g.strokeStyle = '#4e5056'; g.lineWidth = 6; for (let i = -66; i <= 66; i += 15) {const d = Math.sqrt(78 * 78 - i * i); g.beginPath(); g.moveTo(c + i, c - d); g.lineTo(c + i, c + d); g.stroke();}
      g.strokeStyle = '#2b2c30'; g.lineWidth = 4; g.beginPath(); g.arc(c, c, 40, 0, 7); g.stroke();}),
    gully: reg(192, 96, (g, w, h) => {g.fillStyle = '#4a4c52'; g.fillRect(0, 0, w, h); g.fillStyle = '#141518'; for (let i = 0; i < 9; i++) g.fillRect(14 + i * 19, 14, 10, h - 28);}),
    rost: reg(256, 256, grate(false)), rostR: reg(256, 256, grate(true)),
  };
  const ATL = mk({map: AT, roughness: 0.5}), ATLL = mk({map: AT, emissive: 0xffffff, emissiveMap: AT, emissiveIntensity: 0.85, roughness: 0.35}, true);
  const DEC = mk({map: AT, roughness: 0.6, metalness: 0.35, alphaTest: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2}, true);
  const decal = (r, w, d, x, y, z, ry = 0) => put(ST, DEC, remap(new THREE.PlaneGeometry(w, d), r).rotateX(-PI / 2), M4(x, y, z, 0, ry, 0));

  // ================================================================ Glühpunkte (ein Points-Objekt, Größe in Metern, mit Nebel) und Lichtflecken am Boden
  const gT = canvasTex(128, 128, (g, w, h) => {const q = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    for (let i = 0; i <= 10; i++) {const r = i / 10; q.addColorStop(r, `rgba(255,255,255,${(Math.exp(-r * r * 9) * 0.8 + Math.exp(-r * r * 60) * 0.2 - Math.exp(-9) * (1 - r)).toFixed(4)})`);} g.fillStyle = q; g.fillRect(0, 0, w, h);}, {data: true});
  const fog = scene.fog || {near: 60, far: 230};
  const glowM = new THREE.ShaderMaterial({uniforms: {map: {value: gT}, scale: {value: 1321}, fn: {value: fog.near}, ff: {value: fog.far}}, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute float size; attribute vec3 tint; uniform float scale, fn, ff; varying vec3 vT;\nvoid main(){vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; float d = -mv.z;\n float ps = size * scale / max(d, 0.1), k = 1.0; if (ps < 3.0) {k = ps * ps / 9.0; ps = 3.0;}\n gl_PointSize = min(ps, 1000.0); vT = tint * k * (1.0 - 0.85 * smoothstep(fn, ff, d));}',
    fragmentShader: 'uniform sampler2D map; varying vec3 vT;\nvoid main(){gl_FragColor = vec4(vT * texture2D(map, gl_PointCoord).r, 1.0);}'});
  const GW = [1, 0.66, 0.32], GL = [1, 0.84, 0.62], GH = [0.85, 0.9, 1], GG = [0.12, 0.9, 0.45];   // Farben: Lämpchen, Laterne, Scheinwerfer, Ampelgrün
  function glowPts(list) {const n = list.length, p = new Float32Array(n * 3), s = new Float32Array(n), t = new Float32Array(n * 3);
    list.forEach((q, i) => {p.set([q[0], q[1], q[2]], i * 3); s[i] = q[3]; t.set(q[4], i * 3);});
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('size', new THREE.BufferAttribute(s, 1)); g.setAttribute('tint', new THREE.BufferAttribute(t, 3));
    const P = new THREE.Points(g, glowM); P.frustumCulled = false; P.onBeforeRender = (r, sc, cam) => {glowM.uniforms.scale.value = 960 / Math.tan(cam.fov * PI / 360);}; return P;}
  const GLOWS = [], glow = (p, size, tint, k = 1) => {if (!skipP(p.x, p.y, p.z)) GLOWS.push([p.x, p.y, p.z, size, tint.map(v => v * k)]);};
  const pT = canvasTex(128, 128, (g, w, h) => {const q = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); q.addColorStop(0, '#fff'); q.addColorStop(0.45, 'rgba(255,255,255,0.5)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, w, h);}, {data: true});
  const POOL = new THREE.MeshBasicMaterial({map: pT, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4});
  POOL.onBeforeCompile = s => {s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', '#ifdef USE_FOG\n gl_FragColor.rgb *= 1.0 - smoothstep(fogNear, fogFar, vFogDepth);\n#endif');};
  POOL.userData.nc = POOL.userData.nr = true;
  function pool(cx, cz, rx, rz, x0, x1, y, col, k) {x0 = Math.max(x0, cx - rx); x1 = Math.min(x1, cx + rx); if (x1 <= x0) return;
    const g = new THREE.PlaneGeometry(x1 - x0, 2 * rz).rotateX(-PI / 2).translate((x0 + x1) / 2, y, cz), p = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - cx) / (2 * rx) + 0.5, -(p.getZ(i) - cz) / (2 * rz) + 0.5);
    put(ST, POOL, g, I4, new THREE.Color(col).multiplyScalar(k));}
  // Lichtfleck auf Fahrbahn und Gehweg (getrennt, damit nichts über der Bordsteinkante schwebt)
  const pools = (cx, cz, rx, rz, col, k) => {pool(cx, cz, rx, rz, -ROAD.half, ROAD.half, 0.02, col, k); for (const s of [-1, 1]) {const [a, b] = s < 0 ? [-ROAD.walk, -ROAD.curb - 0.12] : [ROAD.curb + 0.12, ROAD.walk]; pool(cx, cz, rx, rz, a, b, Y + 0.01, col, k);}};

  const ST = sink();                                                       // alles Statische
  const AN = 0x3a3e46, DK = 0x24262b, STEEL = 0xa9aeb6, WOOD = 0x9b6a43, WOODD = 0x6c4a30, CONC = 0xb9b6ae, GRAN = 0x9d9ea4;

  // ================================================================ Querstraßen: Gehwege, Bordsteine, Haltelinie
  const planarUV = g => {const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) {const ny = Math.abs(n.getY(i)), nx = Math.abs(n.getX(i)); const [u, v] = ny > 0.5 ? [p.getX(i), -p.getZ(i)] : nx > 0.5 ? [p.getZ(i), p.getY(i)] : [p.getX(i), p.getY(i)]; uv.setXY(i, u / 1.475, v / 3);} return g;};
  const XW = 40 - ROAD.curb;
  for (const [a, b] of CROSS) for (const s of [-1, 1]) for (const [z0, z1, zc] of [[b - 2.6, b, b - 2.6], [a, a + 2.6, a + 2.6]]) {
    const xc = s * (ROAD.curb + XW / 2);
    put(ST, PFL, planarUV(box(XW, 0.14, z1 - z0).translate(xc, 0.07, (z0 + z1) / 2)), I4);
    put(ST, CURB, rb(XW, 0.16, 0.24, 0.04).translate(xc, 0.08, zc), I4); put(ST, CURB, rb(0.24, 0.16, z1 - z0, 0.04).translate(s * ROAD.curb, 0.08, (z0 + z1) / 2), I4);}
  put(ST, LINE, new THREE.PlaneGeometry(0.4, 3.2).rotateX(-PI / 2).translate(-4.4, 0.012, CROSS[0][1] - 4.3), I4);       // Haltelinie in der Querstraße (Einbahnstraße nach +x)

  // ================================================================ Laternen mit Lichterketten quer über die Straße und Sternen
  const ZL = [-34, -51, -76, -100, -122, -146, -170, -194, -218, -242];
  function laterne(x, z, stern) {const s = Math.sign(x), f = at(ST, x, Y, z, s > 0 ? PI : 0); claimR(x, z, 0.16, 'Laterne', 8);   // lokal +x zeigt zur Fahrbahn
    f.p(LACK, cyl(0.13, 0.15, 0.5, 14), 0, 0.25, 0, AN).p(LACK, cyl(0.058, 0.085, 7.4, 12), 0, 4.2, 0, AN).p(LACK, sph(0.07, 10, 6), 0, 7.9, 0, AN)
      .p(LACK, box(0.012, 0.3, 0.09), 0.083, 1.0, 0, 0x4a4e57).p(VC, cyl(0.088, 0.088, 0.1, 12), 0, 2.6, 0, 0xd9d9d4)            // Wartungsklappe, heller Ring
      .p(LACK, box(1.02, 0.055, 0.06), 0.5, 7.78, 0, AN, 0, 0, 0.07).p(LACK, rb(0.82, 0.09, 0.32, 0.035, 1), 1.18, 7.84, 0, AN, 0, 0, 0.05)
      .p(LED, box(0.64, 0.012, 0.22), 1.18, 7.79, 0, 0, 0, 0, 0.05);
    glow(f.pt(1.18, 7.73, 0), 0.55, GL, 0.26); pools(x - s * 1.1, z, 4.3, 6.2, 0xffb873, 0.34);
    if (stern) {const sx = x - s * 0.54; at(ST, sx, Y + 4.9, z).p(WARM, starGeo(0.42, 0.04), 0, 0, 0).p(LACK, box(0.14, 0.03, 0.03), s * 0.48, 0, 0, AN); 
      for (let i = 0; i < 5; i++) {const a = PI / 2 + i * PI * 0.4; glow(V(sx + Math.cos(a) * 0.4, Y + 4.9 + Math.sin(a) * 0.4, z + 0.03), 0.3, GW, 0.45);}}}
  function kette(z, motiv) {const xa = -4.24, xb = 4.24, y0 = Y + 7.2, sag = 0.34, pts = [], n = 30;
    for (let i = 0; i <= n; i++) {const t = i / n; pts.push(V(xa + (xb - xa) * t, y0 - sag * 4 * t * (1 - t), z));}
    put(ST, VC, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n * 2, 0.008, 3), I4, DK);
    const bulb = p => {put(ST, WARM, oct(0.032), M4(p.x, p.y - 0.03, p.z)); glow(V(p.x, p.y - 0.03, p.z), 0.22, GW, 0.42);};
    pts.slice(1, -1).filter((_, k) => k % 2 === 1).forEach(bulb);   // Fassung 3: nur jedes zweite Lämpchen
    const cy = y0 - sag - 0.02;
    if (motiv === 'stern') {const r1 = 0.62, r2 = 0.27, sp = starShape(r1, r2).getSpacedPoints(30);   // Stern aus Lämpchen auf einem goldenen Rahmen
      put(ST, CHROM, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(sp.map(p => V(p.x, p.y + cy, z)), true, 'catmullrom', 0.01), 60, 0.012, 3, true), I4, 0xd8b45f);
      sp.forEach(p => bulb(V(p.x, p.y + cy + 0.03, z)));}
    else for (let x = -2.4; x <= 2.41; x += 0.6) {const t = (x - xa) / (xb - xa), yt = y0 - sag * 4 * t * (1 - t), L = 0.25 + 0.45 * (1 - Math.abs(x) / 2.6);   // Eisregen-Strähnen
      put(ST, VC, cyl(0.005, 0.005, L, 3).translate(x, yt - L / 2, z), I4, DK); for (let y = yt - 0.14; y > yt - L; y -= 0.14) bulb(V(x, y + 0.03, z));}}
  ZL.forEach((z, i) => {laterne(-4.3, z, i % 2 === 0); laterne(4.3, z, i % 2 === 1); if (i % 2 === 0) kette(z, 'stern');});   // Fassung 3: nur jede zweite Lichterkette (Wunsch: weniger Lichter)

  // ================================================================ Straßenbäume: kahle Linden mit Lichterketten oder immergrüne Kronen, Baumscheiben mit Gitter
  function baum(x, z, art, eckig = true) {claimR(x, z, 0.62, 'Baum', 8); const f = at(ST, x, Y, z, rnd(0, 6));
    if (eckig) {for (const [dx, dz, w, d] of [[0, 0.6, 1.24, 0.08], [0, -0.6, 1.24, 0.08], [0.6, 0, 0.08, 1.12], [-0.6, 0, 0.08, 1.12]]) put(ST, VC, box(w, 0.06, d), M4(x + dx, Y + 0.03, z + dz), GRAN); decal(A.rost, 1.12, 1.12, x, Y + 0.012, z);}
    else {put(ST, VC, tor(0.6, 0.035, 4, 32).rotateX(PI / 2), M4(x, Y + 0.02, z), GRAN); decal(A.rostR, 1.2, 1.2, x, Y + 0.012, z);}
    const bark = pick([0x4a3d33, 0x55473b, 0x5d5044]);
    if (art === 'kahl') {const bulbs = [];
      const ast = (p, d, L, r, lv) => {const e = p.clone().addScaledVector(d, L); f.rod(VC, p, e, r, r * 0.68, bark, lv < 2 ? 7 : 4);
        if (lv >= 3) for (let i = 0; i < 2; i++) if (R() < 0.7) bulbs.push(p.clone().lerp(e, 0.3 + R() * 0.7));
        if (lv < 4) {const k = lv === 0 ? 4 : R() < 0.5 ? 2 : 3; for (let i = 0; i < k; i++) {const a = (i / k) * PI * 2 + rnd(-0.5, 0.5), tilt = lv === 0 ? rnd(0.55, 0.8) : rnd(0.3, 0.6);
          const nd = d.clone().applyAxisAngle(V(Math.cos(a), 0, Math.sin(a)), tilt); nd.y = Math.max(nd.y, 0.25); nd.normalize(); ast(e, nd, lv === 0 ? 1.55 : L * rnd(0.6, 0.74), r * 0.62, lv + 1);}}};
      ast(V(0, 0, 0), V(0, 1, 0), 2.7, 0.14, 0);
      for (const b of bulbs) {const w = b.clone().applyMatrix4(f.m); if (Math.abs(w.x) > 7.2) continue; put(ST, WARM, oct(0.026), M4(w.x, w.y, w.z)); glow(w, 0.17, GW, 0.5);}}
    else {f.rod(VC, V(0, 0, 0), V(0, 2.6, 0), 0.13, 0.1, bark, 8); const g = pick([0x3c5f3f, 0x33553a, 0x456b47]);
      for (let i = 0; i < 8; i++) {const a = i * 2.4, r = i ? rnd(0.45, 0.85) : 0; f.p(VC, ico(rnd(0.7, 1.0)), Math.cos(a) * r, i ? rnd(3.0, 4.6) : 3.9, Math.sin(a) * r, i % 3 ? g : 0x2f4f35);}}}
  [[-4.55, -21, 'kahl', 1], [4.55, -45, 'kahl', 0], [-4.55, -88, 'kahl', 0], [4.55, -88, 'grün', 1], [-4.55, -112, 'grün', 1], [4.55, -112, 'kahl', 0],
    [-4.55, -158, 'kahl', 1], [4.55, -158, 'grün', 0], [-4.55, -182, 'grün', 0], [4.55, -182, 'kahl', 1], [-4.55, -206, 'kahl', 1], [4.55, -206, 'kahl', 0], [-4.55, -230, 'grün', 1], [4.55, -230, 'grün', 1]]
    .forEach(([x, z, a, e]) => baum(x, z, a, !!e));

  // ================================================================ Möbel und Kleinkram
  function bank(x, z, ry) {const f = at(ST, x, Y, z, ry); claim(x - 0.3, x + 0.3, z - 0.95, z + 0.95, 'Bank', 0.9);   // Sitzrichtung lokal +x, Länge entlang z
    for (const dz of [-0.75, 0.75]) f.p(LACK, box(0.5, 0.06, 0.06), 0, 0.42, dz, AN).p(LACK, box(0.06, 0.42, 0.06), 0.18, 0.21, dz, AN).p(LACK, box(0.06, 0.82, 0.06), -0.22, 0.41, dz, AN).p(LACK, box(0.42, 0.04, 0.06), 0, 0.66, dz, AN);
    for (let i = 0; i < 4; i++) f.p(VC, box(0.1, 0.035, 1.82), -0.17 + i * 0.115, 0.465, 0, i % 2 ? WOOD : 0xa8774c);
    for (let i = 0; i < 3; i++) f.p(VC, box(0.03, 0.09, 1.82), -0.245, 0.6 + i * 0.12, 0, i % 2 ? WOOD : 0xa8774c, 0, 0, 0.12);}
  const eimer = (x, z) => {claimR(x, z, 0.25, 'Mülleimer', 0.9); at(ST, x, Y, z).p(LACK, cyl(0.22, 0.2, 0.84, 16), 0, 0.42, 0, AN).p(CHROM, cyl(0.235, 0.235, 0.06, 16), 0, 0.87, 0, STEEL)
    .p(VC, box(0.22, 0.09, 0.02), 0, 0.74, 0.215, 0x15161a).p(CHROM, cyl(0.1, 0.1, 0.03, 12), 0, 0.915, 0, 0x8d9299);};
  const poller = (x, z) => {claimR(x, z, 0.08, 'Poller', 0.85); at(ST, x, Y, z).p(LACK, cyl(0.075, 0.075, 0.78, 12), 0, 0.39, 0, AN).p(VC, cyl(0.077, 0.077, 0.06, 12), 0, 0.64, 0, 0xeeeeea).p(LACK, sph(0.075, 12, 6, 0, PI * 2, 0, PI / 2), 0, 0.78, 0, AN);};
  function kuebel(x, z, w, art, low = false) {const h = low ? 0.3 : 0.42, f = at(ST, x, Y, z); claim(x - 0.26, x + 0.26, z - w / 2, z + w / 2, 'Pflanzkübel', low ? 0.48 : 1.3);
    f.p(VC, rb(0.5, h, w, 0.03, 1), 0, h / 2, 0, art === 'holz' ? WOODD : CONC).p(VC, box(0.44, 0.02, w - 0.06), 0, h - 0.005, 0, 0x3b3128);
    const n = Math.round(w / 0.36); for (let i = 0; i < n; i++) {const r = low ? 0.1 : rnd(0.16, 0.21); f.p(VC, ico(r, 0.25), rnd(-0.05, 0.05), h + r * 0.55, -w / 2 + (i + 0.5) * w / n, pick([0x3f6b45, 0x35603d, 0x4a7650]));}}
  function tannchen(x, z) {const f = at(ST, x, Y, z); claimR(x, z, 0.36, 'Tännchen im Kübel', 1.6); f.p(VC, cyl(0.26, 0.21, 0.42, 14), 0, 0.21, 0, 0x5f6369).p(VC, cyl(0.03, 0.03, 0.2, 6), 0, 0.5, 0, 0x4a3b2e);
    for (let i = 0; i < 4; i++) f.p(VC, new THREE.ConeGeometry(0.42 - i * 0.09, 0.5, 9), 0, 0.72 + i * 0.26, 0, 0x2d5236, 0, i);
    for (let i = 0; i < 16; i++) {const t = i / 16, y = 0.6 + t * 1.0, r = (0.42 - t * 0.36) * 0.95, a = i * 2.3; const p = f.pt(Math.cos(a) * r, y, Math.sin(a) * r); put(ST, WARM, oct(0.02), M4(p.x, p.y, p.z)); glow(p, 0.12, GW, 0.45);}}
  function hydrant(x, z) {claimR(x, z, 0.16, 'Hydrant', 0.8); at(ST, x, Y, z, PI / 2).p(LACK, cyl(0.13, 0.13, 0.06, 14), 0, 0.03, 0, 0x8d9299).p(LACK, cyl(0.1, 0.11, 0.6, 14), 0, 0.36, 0, 0xb2b6bd)
    .p(LACK, cyl(0.125, 0.105, 0.08, 14), 0, 0.68, 0, 0xe2b323).p(LACK, sph(0.08, 12, 6, 0, PI * 2, 0, PI / 2), 0, 0.72, 0, 0xe2b323)
    .p(LACK, cyl(0.045, 0.045, 0.3, 10), 0, 0.46, 0, 0xb2b6bd, 0, 0, PI / 2).p(LACK, cyl(0.055, 0.055, 0.04, 10), 0.16, 0.46, 0, 0xe2b323, 0, 0, PI / 2).p(LACK, cyl(0.055, 0.055, 0.04, 10), -0.16, 0.46, 0, 0xe2b323, 0, 0, PI / 2);}
  function briefkasten(x, z, ry) {claimR(x, z, 0.3, 'Briefkasten', 1.2); at(ST, x, Y, z, ry).p(LACK, box(0.1, 0.56, 0.1), 0, 0.28, 0, 0x8d9299).p(LACK, rb(0.36, 0.6, 0.48, 0.06, 1), 0, 0.86, 0, 0xf2c200)
    .p(VC, box(0.02, 0.03, 0.3), 0.182, 1.02, 0, 0x1a1b1e).p(VC, box(0.01, 0.12, 0.2), 0.182, 0.78, 0, 0xf4f4f0);}
  function buegel(f, x, z) {f.p(CHROM, cyl(0.024, 0.024, 0.62, 8), x - 0.34, 0.31, z, STEEL).p(CHROM, cyl(0.024, 0.024, 0.62, 8), x + 0.34, 0.31, z, STEEL).p(CHROM, tor(0.34, 0.024, 6, 14, PI), x, 0.62, z, STEEL);}
  // Fahrrad (lokal entlang +z, Räder auf y = 0)
  function rad(f, col) {const W = 0.34, rr = (a, b, r = 0.022) => f.rod(LACK, V(...a), V(...b), r, r, col);
    for (const z of [-0.52, 0.52]) f.p(VC, tor(W, 0.022, 6, 22), 0, W, z, 0x1d1e21, 0, PI / 2).p(CHROM, tor(0.06, 0.012, 4, 10), 0, W, z, STEEL, 0, PI / 2).p(CHROM, cyl(0.004, 0.004, 0.6, 3), 0, W, z, STEEL, 0.6).p(CHROM, cyl(0.004, 0.004, 0.6, 3), 0, W, z, STEEL, -0.6);
    rr([0, 0.92, -0.13], [0, 0.9, 0.36]); rr([0, 0.3, 0.02], [0, 0.78, 0.42], 0.026); rr([0, 0.3, 0.02], [0, 0.95, -0.15]); rr([0, 0.3, 0.02], [0, W, -0.52], 0.016); rr([0, 0.92, -0.13], [0, W, -0.52], 0.016);
    rr([0, 0.95, 0.4], [0, W, 0.52], 0.018); rr([0, 0.9, 0.38], [0, 1.02, 0.36], 0.02);
    f.p(VC, cyl(0.016, 0.016, 0.56, 6), 0, 1.03, 0.34, 0x1d1e21, 0, 0, PI / 2).p(VC, rb(0.13, 0.05, 0.26, 0.02, 1), 0, 1.0, -0.16, 0x1d1e21).p(VC, cyl(0.06, 0.06, 0.03, 10), 0.03, 0.3, 0.02, 0x2a2b2f, 0, 0, PI / 2)
      .p(VC, tor(W + 0.02, 0.02, 4, 16, PI * 0.5), 0, W, -0.52, 0x2a2b2f, 0, PI / 2, PI * 0.25).p(VC, cyl(0.035, 0.035, 0.05, 8), 0, 0.86, 0.47, 0xe8e8e2, PI / 2);}
  function scooter(x, z, ry, col) {const f = at(ST, x, Y, z, ry); claim(x - 0.2, x + 0.2, z - 0.5, z + 0.5, 'E-Scooter', 1.2);
    f.p(LACK, rb(0.16, 0.06, 0.86, 0.02, 1), 0, 0.12, 0, col).p(VC, box(0.13, 0.01, 0.6), 0, 0.155, -0.04, 0x1d1e21).p(VC, cyl(0.1, 0.1, 0.05, 14), 0, 0.1, 0.46, 0x1d1e21, 0, 0, PI / 2).p(VC, cyl(0.1, 0.1, 0.05, 14), 0, 0.1, -0.46, 0x1d1e21, 0, 0, PI / 2)
      .rod(LACK, V(0, 0.1, 0.46), V(0, 1.08, 0.3), 0.022, 0.022, col).p(VC, cyl(0.014, 0.014, 0.48, 6), 0, 1.08, 0.3, 0x1d1e21, 0, 0, PI / 2).rod(VC, V(0.05, 0.1, -0.1), V(0.2, 0.0, -0.18), 0.008, 0.008, 0x1d1e21);}
  function schildmast(x, z, ry, plates, top = 2.9) {claimR(x, z, 0.08, 'Schild', 3); const f = at(ST, x, Y, z, ry); f.p(CHROM, cyl(0.035, 0.035, top, 8), 0, top / 2, 0, STEEL);   // Schilder blicken nach lokal +z
    for (const q of plates) {const g = q.round ? disc(q.r, q.w / 2) : card(q.r, q.w, q.h); f.p(ATL, g, 0, q.y, 0.052).p(LACK, q.round ? cyl(q.w / 2, q.w / 2, 0.02, 32) : box(q.w, q.h, 0.02), 0, q.y, 0.04, 0x9aa0a8, q.round ? PI / 2 : 0)
      .p(CHROM, box(0.1, 0.04, 0.04), 0, q.y + (q.h ?? q.w) * 0.28, 0.02, 0x8d9299).p(CHROM, box(0.1, 0.04, 0.04), 0, q.y - (q.h ?? q.w) * 0.28, 0.02, 0x8d9299);}}
  // Ampel: Kopf mit Kontrastblende, drei Kammern; lit = 'gruen' leuchtet (für uns), sonst alles dunkel. Fußgängerkopf zweikammerig, dunkel.
  function ampel(x, z, heads, extra = {}) {const f = at(ST, x, Y, z); claimR(x, z, 0.1, 'Ampelmast', 4.5); f.p(LACK, cyl(0.06, 0.075, 4.2, 12), 0, 2.1, 0, AN).p(LACK, cyl(0.12, 0.13, 0.25, 12), 0, 0.125, 0, AN);
    for (const hd of heads) {const k = f.f(0, hd.y, 0, hd.ry).f(0, 0, 0.18), fg = hd.fg, n = fg ? 2 : 3, hh = fg ? 0.62 : 0.92;
      k.p(LACK, box(0.06, 0.06, 0.16), 0, 0, -0.1, AN).p(LACK, rb(0.3, hh, 0.2, 0.04, 1), 0, 0, 0, AN);
      if (!fg) k.p(VC, box(0.54, hh + 0.2, 0.015), 0, 0, -0.105, 0xeeeeea).p(VC, box(0.48, hh + 0.14, 0.02), 0, 0, -0.1, 0x15161a);
      for (let i = 0; i < n; i++) {const y = (n === 3 ? 0.29 : 0.15) * (1 - i * (n === 3 ? 1 : 2)), on = hd.lit && i === n - 1;
        k.p(on ? GRUEN : VC, cyl(0.1, 0.1, 0.02, 16), 0, y, 0.1, [0x2c2626, 0x2e2b22, 0x1f2a25][n === 3 ? i : i + 1], PI / 2).p(LACK, box(0.27, 0.018, 0.16), 0, y + 0.13, 0.17, AN, -0.15);
        if (on) glow(k.pt(0, y, 0.16), 0.55, GG, 0.6);}}
    if (extra.taster) f.f(0, 1.05, 0, extra.taster).p(LACK, rb(0.13, 0.22, 0.09, 0.02, 1), 0, 0, 0.1, 0xf2c22e).p(ATL, card(A.taster, 0.11, 0.18), 0, 0, 0.147);
    if (extra.name) for (const ry of [0, PI]) f.f(0, 4.0, 0, (extra.nameRy ?? 0) + ry).p(ATL, card(extra.name, 0.9, 0.2), 0, 0, 0.1).p(LACK, box(0.92, 0.22, 0.02), 0, 0, 0.08, 0x9aa0a8).p(LACK, box(0.04, 0.04, 0.1), 0, 0, 0.04, 0x9aa0a8);}
  const kanal = (x, z) => decal(A.kanal, 0.64, 0.64, x, 0.012, z, rnd(0, 3)), gully = (s, z) => decal(A.gully, 0.3, 0.55, s * 3.18, 0.014, z);

  // ---------------------------------------------------------------- Fahrbahn: Kanaldeckel und Gullys
  [[1.7, -15], [-1.6, -27], [1.5, -43], [-1.8, -64], [1.6, -92], [-1.7, -118], [1.6, -150], [-1.6, -176], [1.7, -204]].forEach(([x, z]) => kanal(x, z));
  for (let z = -9; z > -255; z -= 19) for (const s of [-1, 1]) if (!inCross(z, 3)) gully(s, z + s * 3);

  // ---------------------------------------------------------------- linker Gehweg bis zur ersten Kreuzung
  hydrant(-3.92, -16.5); tannchen(-6.15, -17.5); eimer(-6.2, -22.6); bank(-6.08, -25.2, 0);
  {const f = at(ST, 0, Y, 0); for (const [i, z] of [-28, -29.1, -30.2].entries()) {buegel(f, -5.75, z); claim(-6.45, -4.75, z - 0.12, z + 0.12, 'Fahrradbügel', 1.1);}
    [[-28.25, 0x2f7f86], [-29.35, 0xd0a23a], [-30.45, 0x2c3e66]].forEach(([z, c], i) => rad(at(ST, -5.6 + i * 0.05, Y, z, PI / 2 + (i - 1) * 0.04), c));}
  // Haltestelle: gläsernes Wartehäuschen (offen zur Fahrbahn), Werbevitrine nach +z, Bank, Fahrplan; Haltestellenschild an der Bordsteinkante
  {const x0 = -6.4, x1 = -5.0, zA = -36.1, zB = -40.3, f = at(ST, 0, Y, 0), L = zA - zB; claim(x0, x1, zB, zA, 'Wartehäuschen', 2.6);
    for (const [x, z] of [[x0 + 0.04, zA], [x0 + 0.04, zB], [x1 - 0.04, zA], [x1 - 0.04, zB], [x0 + 0.04, (zA + zB) / 2]]) f.p(LACK, box(0.07, 2.42, 0.07), x, 1.21, z, AN);
    f.p(LACK, rb(1.72, 0.1, L + 0.3, 0.03, 1), (x0 + x1) / 2, 2.47, (zA + zB) / 2, AN).p(INNEN, box(1.3, 0.01, L - 0.4), (x0 + x1) / 2, 2.415, (zA + zB) / 2);
    f.p(GLAS, box(0.02, 2.2, L - 0.08), x0 + 0.04, 1.2, (zA + zB) / 2).p(GLAS, box(x1 - x0 - 0.1, 2.2, 0.02), (x0 + x1) / 2, 1.2, zB);
    for (const y of [1.0, 1.55]) f.p(VC, box(0.025, 0.05, L - 0.1), x0 + 0.04, y, (zA + zB) / 2, 0xc8ccd2);                       // Markierungsstreifen auf dem Glas
    f.p(LACK, rb(1.3, 1.9, 0.12, 0.03, 1), (x0 + x1) / 2 - 0.02, 1.2, zA, AN).p(ATLL, card(A.werbung, 1.12, 1.76), (x0 + x1) / 2 - 0.02, 1.2, zA + 0.061)
      .p(ATLL, card(A.werbung, 1.12, 1.76), (x0 + x1) / 2 - 0.02, 1.2, zA - 0.061, undefined, 0, PI);
    
    for (let i = 0; i < 3; i++) f.p(VC, box(0.11, 0.035, 1.9), x0 + 0.18 + i * 0.12, 0.47, (zA + zB) / 2 - 0.4, WOOD);
    for (const dz of [-1.2, 0.4]) f.p(LACK, box(0.36, 0.45, 0.05), x0 + 0.29, 0.225, (zA + zB) / 2 + dz, AN);
    f.p(VC, box(0.04, 0.6, 0.45), x0 + 0.07, 1.45, zB + 0.5, 0xeeeeea).p(ATL, card(A.fahrplan, 0.4, 0.54), x0 + 0.095, 1.45, zB + 0.5, undefined, 0, PI / 2);
    pool((x0 + x1) / 2 + 0.3, zA + 0.6, 1.5, 1.2, -6.5, -3.7, Y + 0.012, 0x9fb4e6, 0.22);
    schildmast(-3.92, -35.3, 0, [{r: A.hz, w: 0.46, y: 2.62, round: true}, {r: A.hname, w: 0.56, h: 0.13, y: 2.29}, {r: A.linien, w: 0.46, h: 0.13, y: 2.13}], 2.85);
    at(ST, -3.92, Y, -35.3).p(VC, rb(0.4, 0.55, 0.07, 0.02, 1), 0, 1.45, 0.07, 0xe8e8e4).p(ATL, card(A.fahrplan, 0.34, 0.46), 0, 1.45, 0.107);
    for (let z = -35.6; z > -42.6; z -= 0.7) put(ST, LINE, new THREE.PlaneGeometry(0.12, 0.85).rotateX(-PI / 2).rotateY(((z * 10) | 0) % 2 ? 0.6 : -0.6).translate(-2.86, 0.013, z), I4);}   // Zickzacklinie
  scooter(-6.1, -42.6, 0.15, 0x4fb3a0); briefkasten(-6.22, -44.8, 0); eimer(-4.0, -33.0);
  // Litfaßsäule mit Plakaten
  {const x = -5.5, z = -48.0, f = at(ST, x, Y, z, -0.5); claimR(x, z, 0.72, 'Litfaßsäule', 3.2);
    f.p(LACK, cyl(0.68, 0.72, 0.28, 32), 0, 0.14, 0, 0x2c4a3c).p(ATL, remap(cyl(0.6, 0.6, 2.4, 40, true), A.litfass), 0, 1.48, 0).p(LACK, cyl(0.7, 0.64, 0.14, 32), 0, 2.75, 0, 0x2c4a3c)
      .p(LACK, sph(0.64, 32, 10, 0, PI * 2, 0, PI / 2), 0, 2.82, 0, 0x2c4a3c, 0, 0, 0, [1, 0.5, 1]).p(LACK, sph(0.07, 10, 8), 0, 3.18, 0, 0xc9a85a).p(LACK, cyl(0.03, 0.04, 0.1, 8), 0, 3.1, 0, 0x2c4a3c);}
  kuebel(-6.18, -54.0, 1.3, 'holz'); poller(-3.85, -53.4); poller(-3.85, -57.7);
  ampel(-3.95, -56.6, [{y: 2.75, ry: 0, lit: true}, {y: 2.75, ry: -PI / 2}, {y: 2.25, ry: PI / 2, fg: true}], {taster: PI / 2});
  // ---------------------------------------------------------------- rechter Gehweg bis zur ersten Kreuzung (bis z -30 nur Flaches unter 0,5 m)
  kuebel(6.18, -8.5, 2.4, 'beton', true); kuebel(6.18, -16.5, 2.4, 'beton', true); kuebel(6.18, -27, 1.6, 'beton', true);   // Beton statt Holz: direkt neben der Säule nichts Rotbraunes
  tannchen(6.12, -33.0); eimer(4.0, -40.0); kuebel(6.18, -43, 1.3, 'beton', true);
  ampel(3.95, -53.6, [{y: 2.75, ry: 0, lit: true}, {y: 2.25, ry: -PI / 2, fg: true}], {taster: -PI / 2, name: A.lin});
  schildmast(3.95, -56.95, 0, [{r: A.z350, w: 0.6, h: 0.6, y: 2.3}]);
  schildmast(3.95, -59.9, 0, [{r: A.einbahn, w: 1.0, h: 0.28, y: 2.25}]);
  schildmast(-3.95, -59.9, 0, [{r: A.einbahn, w: 1.0, h: 0.28, y: 2.25}]);
  poller(3.85, -58.6);
  // ---------------------------------------------------------------- erste Kreuzung, gegenüber: Weihnachtsbaum links, Glühweinstand rechts
  ampel(-3.95, -70.8, [{y: 2.75, ry: PI}, {y: 2.25, ry: PI / 2, fg: true}]);
  {const x = -5.35, z = -73.0, hT = 8.6, f = at(ST, x, Y, z, 0.3); claimR(x, z, 1.62, 'Weihnachtsbaum', 9);
    f.p(VC, cyl(1.45, 1.5, 0.2, 28), 0, 0.1, 0, 0x7a5a3e);
    for (let i = 0; i < 30; i++) {const a = i / 30 * PI * 2; f.p(VC, box(0.07, 0.48, 0.03), Math.cos(a) * 1.56, 0.24, Math.sin(a) * 1.56, 0xe8e2d6, 0, -a + PI / 2);}
    f.p(VC, tor(1.56, 0.025, 4, 48).rotateX(PI / 2), 0, 0.4, 0, 0xe8e2d6).p(VC, cyl(0.16, 0.22, 1.4, 10), 0, 0.9, 0, 0x4d3a2a);
    const L = [[1.0, 1.45, 1.7], [2.05, 1.3, 1.6], [3.0, 1.12, 1.5], [3.9, 0.94, 1.4], [4.75, 0.76, 1.3], [5.55, 0.58, 1.2], [6.3, 0.42, 1.1], [7.0, 0.27, 1.0]];
    L.forEach(([y, r, h], i) => {f.p(VC, new THREE.ConeGeometry(r, h, 14), 0, y + h / 2, 0, [0x24452f, 0x2a5236, 0x214029][i % 3], 0, i * 0.7);
      const n = Math.round(r * 24); for (let j = 0; j < n; j++) {const a = j / n * PI * 2 + i, yy = y + 0.14 + (j % 3) * 0.17, rr = r * (1 - (yy - y) / h) + 0.04, p = f.pt(Math.cos(a) * rr, yy, Math.sin(a) * rr);
        put(ST, WARM, oct(0.022), M4(p.x, p.y, p.z)); glow(p, 0.15, GW, 0.5);}
      for (let j = 0; j < Math.round(r * 8); j++) {const a = j * 2.1 + i, yy = y + 0.2 + (j % 2) * 0.25, rr = r * (1 - 0.3 / h) + 0.03; f.p(CHROM, sph(0.075, 8, 6), Math.cos(a) * rr, yy, Math.sin(a) * rr, pick([0xd9b15a, 0xcfd3da, 0x3f6fb8, 0xe8d2a0]));}});
    f.p(WARM, starGeo(0.46, 0.08, false), 0, 8.34, 0, undefined, 0, -0.3); glow(f.pt(0, 8.34, 0.05), 1.3, GW, 0.55);
    pool(x, z, 3.2, 3.2, -ROAD.walk, -ROAD.curb - 0.12, Y + 0.012, 0xffb35c, 0.3);}
  {const cx = 5.55, cz = -72.05, W = 2.6, D = 1.7, H = 2.3, f = at(ST, cx, Y, cz); claim(cx - W / 2 - 0.25, cx + W / 2 + 0.25, cz - D / 2 - 0.3, cz + D / 2 + 0.45, 'Glühweinstand', 3.2);
    f.p(VC, box(W + 0.1, 0.12, D + 0.1), 0, 0.06, 0, WOODD).p(VC, box(W, H, 0.08), 0, 0.12 + H / 2, -D / 2 + 0.04, 0x7b5638);
    for (const s of [-1, 1]) f.p(VC, box(0.08, H, D), s * (W / 2 - 0.04), 0.12 + H / 2, 0, 0x7b5638);
    for (let i = 0; i < 13; i++) f.p(VC, box(0.035, 1.0, 0.02), -W / 2 + 0.1 + i * 0.2, 0.62, D / 2 + 0.005, 0x5e4029);
    f.p(VC, box(W, 1.0, 0.08), 0, 0.62, D / 2 - 0.04, 0x7b5638).p(VC, box(W + 0.12, 0.05, 0.4), 0, 1.15, D / 2 + 0.1, 0x6b4a30).p(VC, box(W, 0.26, 0.08), 0, 0.12 + H - 0.13, D / 2 - 0.04, 0x7b5638);
    f.p(INNEN, new THREE.PlaneGeometry(W - 0.2, 1.05), 0, 1.72, -D / 2 + 0.085).p(VC, box(W - 0.2, 0.03, 0.22), 0, 1.55, -D / 2 + 0.2, WOODD);
    for (let i = 0; i < 9; i++) f.p(VC, cyl(0.035, 0.035, 0.1, 8), -1.0 + i * 0.25, 1.62, -D / 2 + 0.2, pick([0xf4efe4, 0x3f6fb8, 0x2f6f5a]));
    for (let i = 0; i < 6; i++) f.p(VC, cyl(0.04, 0.035, 0.1, 10), -0.9 + i * 0.35, 1.225, D / 2 + 0.12, pick([0xf4efe4, 0xe8d2a0, 0x3f6fb8]));
    const th = 0.45, Ls = 1.33, yr = 0.12 + H + 0.6;
    for (const s of [-1, 1]) f.p(VC, box(W + 0.5, 0.08, Ls), 0, yr - Ls / 2 * Math.sin(th), s * Ls / 2 * Math.cos(th), 0x434951, s * th);
    const gb = new THREE.Shape(); gb.moveTo(-W / 2, 0); gb.lineTo(W / 2, 0); gb.lineTo(0, 0.58); gb.closePath();
    f.p(VC, new THREE.ExtrudeGeometry(gb, {depth: 0.08, bevelEnabled: false}), 0, 0.12 + H, D / 2 - 0.1, 0x6c4a30).p(VC, new THREE.ExtrudeGeometry(gb, {depth: 0.08, bevelEnabled: false}), 0, 0.12 + H, -D / 2 + 0.02, 0x6c4a30);
    f.p(ATLL, card(A.gluehwein, 1.5, 0.38), 0, yr + 0.3, 0.035).p(VC, box(1.58, 0.44, 0.05), 0, yr + 0.3, 0, 0x4b3121).p(VC, box(0.05, 0.3, 0.05), -0.55, yr + 0.02, 0, 0x4b3121).p(VC, box(0.05, 0.3, 0.05), 0.55, yr + 0.02, 0, 0x4b3121);
    for (let i = 0; i <= 24; i++) {const t = i / 24, p = f.pt(-W / 2 - 0.15 + t * (W + 0.3), yr - 1.2 * Math.tan(th) - 0.08 - 0.12 * Math.sin(t * PI * 4) ** 2, 1.2); put(ST, VC, ico(0.07, 0.3), M4(p.x, p.y + 0.04, p.z), 0x2e5537);
      if (i % 2 === 0) {put(ST, WARM, oct(0.03), M4(p.x, p.y - 0.03, p.z + 0.02)); glow(V(p.x, p.y - 0.03, p.z + 0.02), 0.22, GW, 0.6);}}
    for (const dx of [-0.7, 0.7]) {const p = f.pt(dx, 2.05, D / 2 - 0.3); put(ST, WARM, starGeo(0.12, 0.02, false), M4(p.x, p.y, p.z)); glow(p, 0.4, GW, 0.35);}
    glow(f.pt(0, 1.7, -0.2), 1.8, GW, 0.14); pool(cx, cz + 1.8, 2.4, 1.6, 3.7, 6.5, Y + 0.012, 0xffb35c, 0.32);
    at(ST, cx - 0.1, Y, cz + 2.95).p(LACK, cyl(0.25, 0.28, 0.03, 16), 0, 0.015, 0, AN).p(LACK, cyl(0.035, 0.035, 1.05, 8), 0, 0.53, 0, AN).p(VC, cyl(0.36, 0.36, 0.04, 20), 0, 1.07, 0, WOODD)
      .p(VC, cyl(0.04, 0.035, 0.1, 10), 0.12, 1.14, 0.05, 0xf4efe4).p(VC, cyl(0.04, 0.035, 0.1, 10), -0.14, 1.14, -0.04, 0x3f6fb8);
    claimR(cx - 0.1, cz + 2.95, 0.36, 'Stehtisch', 1.1);}
  // ---------------------------------------------------------------- hinter der ersten Kreuzung und weiter
  bank(-6.08, -92, 0); eimer(-6.2, -94.4); kuebel(-6.18, -82, 1.4, 'beton'); tannchen(-6.12, -104); briefkasten(6.22, -80.5, PI); bank(6.08, -95, PI); eimer(6.2, -97.4);
  {const f = at(ST, 0, Y, 0); for (const z of [-104, -105.1, -106.2]) {buegel(f, 5.75, z); claim(4.75, 6.45, z - 0.12, z + 0.12, 'Fahrradbügel', 1.1);}
    [[-104.25, 0xe9e9e4], [-105.35, 0x7f9c86]].forEach(([z, c]) => rad(at(ST, 5.65, Y, z, -PI / 2), c));}
  scooter(6.2, -84.5, -0.12, 0x4fb3a0); kuebel(6.18, -114.5, 1.3, 'holz'); schildmast(-3.95, -96, 0, [{r: A.p, w: 0.5, h: 0.5, y: 2.35}, {r: A.pz, w: 0.5, h: 0.19, y: 1.98}]);
  poller(-3.85, -124.5); poller(3.85, -124.5);
  ampel(3.95, -123.6, [{y: 2.75, ry: 0, lit: true}, {y: 2.25, ry: -PI / 2, fg: true}], {taster: -PI / 2, name: A.gar});
  ampel(-3.95, -126.6, [{y: 2.75, ry: 0, lit: true}, {y: 2.75, ry: -PI / 2}, {y: 2.25, ry: PI / 2, fg: true}]);
  ampel(-3.95, -140.8, [{y: 2.75, ry: PI}, {y: 2.75, ry: PI / 2}]); ampel(3.95, -140.8, [{y: 2.75, ry: PI}, {y: 2.75, ry: -PI / 2}]);
  schildmast(3.95, -126.95, 0, [{r: A.z350, w: 0.6, h: 0.6, y: 2.3}]);
  for (const z of [-165, -189, -213, -237]) {bank(-6.08, z, 0); eimer(-6.2, z - 2.4); kuebel(6.18, z - 6, 1.4, pick(['holz', 'beton'])); tannchen(6.12, z + 6);}

  // ================================================================ Menschen (stilisiert, Winterkleidung; Läufer haben bewegliche Beine)
  const SKIN = [0xf0c8a8, 0xe2b08c, 0xc98f66, 0x9a6444, 0x6e452f, 0xf3d2b8];
  function person(sp) {
    const k = sp.h / 1.75, G = new THREE.Group(), BS = sink(), B = frame(BS, new THREE.Matrix4()), legs = [], arms = [];
    const {skin = pick(SKIN), hair = 0x3a2a20, jacke, hose = 0x2e3a4c, schuh = 0x26272b} = sp, sit = sp.pose === 'sit';
    const hy = sit ? 0.53 : 0.9 * k, sy = hy + 0.56 * k, hd = sy + 0.21 * k;                               // Hüfte, Schulter, Kopfmitte
    const limb = (x, y, list) => {if (!sp.walk) return B.f(x, y, 0); const g = new THREE.Group(); g.position.set(x, y, 0); G.add(g); list.push(g); const sk = sink(), fr = frame(sk, new THREE.Matrix4()); fr.done = () => build(sk, g); return fr;};
    for (const sx of [-1, 1]) {const lf = limb(sx * 0.095 * k, hy, legs);
      if (!sit) {const L = hy - 0.075 * k; lf.p(VC, cyl(0.078 * k, 0.056 * k, L, 8), 0, -L / 2, 0, hose).p(VC, rb(0.105 * k, 0.085 * k, 0.27 * k, 0.03, 1), 0, -L - 0.032 * k, 0.05 * k, schuh);}
      else {const T = 0.42 * k; lf.p(VC, cyl(0.078 * k, 0.066 * k, T, 8), 0, 0, T / 2, hose, PI / 2).p(VC, sph(0.066 * k, 8, 6), 0, 0, T, hose).p(VC, cyl(0.062 * k, 0.052 * k, hy - 0.08, 8), 0, -(hy - 0.08) / 2, T, hose)
        .p(VC, rb(0.105 * k, 0.085 * k, 0.27 * k, 0.03, 1), 0, -hy + 0.045, T + 0.05 * k, schuh);}
      lf.done?.();}
    const hem = sp.lang ? hy - 0.42 * k : hy - 0.1 * k, th = sy - hem;
    B.p(VC, cyl(0.165 * k, 0.165 * k, 0.17 * k, 12), 0, hy, 0, sp.lang ? jacke : hose, 0, 0, 0, [1, 1, 0.68]).p(VC, cyl(0.19 * k, sp.lang ? 0.235 * k : 0.18 * k, th, 12), 0, hem + th / 2, 0, jacke, 0, 0, 0, [1, 1, 0.64])
      .p(VC, cap(0.085 * k, 0.27 * k), 0, sy - 0.03 * k, 0, jacke, 0, 0, PI / 2, [1, 1, 0.8]).p(VC, cyl(0.048 * k, 0.052 * k, 0.12 * k, 8), 0, sy + 0.06 * k, 0, skin);
    if (!sp.lang) B.p(VC, box(0.02 * k, th * 0.85, 0.01), 0, hem + th * 0.48, 0.117 * k, new THREE.Color(jacke).multiplyScalar(0.7));                // Reißverschluss
    if (sp.schal) B.p(VC, tor(0.07 * k, 0.042 * k, 6, 14), 0, sy + 0.035 * k, 0, sp.schal, PI / 2, 0, 0, [1, 0.85, 1]).p(VC, rb(0.085 * k, 0.26 * k, 0.03 * k, 0.01, 1), 0.05 * k, sy - 0.12 * k, 0.12 * k, sp.schal, -0.08);
    B.p(VC, sph(0.104 * k, 14, 12), 0, hd, 0, skin, 0, 0, 0, [0.92, 1.08, 0.98]).p(VC, sph(0.018 * k, 6, 5), 0, hd - 0.015 * k, 0.1 * k, skin);
    for (const ex of [-1, 1]) B.p(VC, sph(0.012 * k, 6, 4), ex * 0.036 * k, hd + 0.012 * k, 0.094 * k, 0x1c1c22).p(VC, sph(0.022 * k, 6, 5), ex * 0.094 * k, hd, 0, skin, 0, 0, 0, [0.5, 1, 1]);
    if (sp.muetze) B.p(VC, sph(0.113 * k, 14, 8, 0, PI * 2, 0, PI * 0.37), 0, hd + 0.004 * k, 0, sp.muetze).p(VC, cyl(0.106 * k, 0.108 * k, 0.05 * k, 14), 0, hd + 0.045 * k, 0, sp.muetze2 ?? sp.muetze)
      .p(VC, sph(0.036 * k, 8, 6), 0, hd + 0.125 * k, 0, sp.bommel ?? 0xf0ece2);
    B.p(VC, sph(0.11 * k, 14, 8, 0, PI * 2, 0, PI * 0.56), 0, hd + 0.008 * k, -0.008 * k, hair, -0.35, 0, 0, [0.95, 1.06, 1.03]);
    if (sp.langhaar) B.p(VC, rb(0.19 * k, 0.26 * k, 0.07 * k, 0.03, 1), 0, hd - 0.12 * k, -0.075 * k, hair);
    const pose = sp.arms ?? [[0, 0.1], [0, 0.1]], hands = [];
    for (const [i, sx] of [[0, -1], [1, 1]]) {const [rx, rz] = pose[i], swing = sp.walk && sp.swing, ax = sx * 0.235 * k, ay = sy - 0.04 * k;
      let af; if (swing) {af = limb(ax, ay, arms); arms.at(-1).rotation.set(rx, 0, sx * rz);} else af = B.f(ax, ay, 0, 0, rx, sx * rz);
      af.p(VC, cyl(0.062 * k, 0.05 * k, 0.54 * k, 8), 0, -0.27 * k, 0, jacke).p(VC, sph(0.046 * k, 8, 6), 0, -0.575 * k, 0, sp.handschuh ?? skin); af.done?.();
      hands.push(swing ? null : af.pt(0, -0.575 * k, 0));}
    const it = sp.item, hR = hands[1], hL = hands[0];
    if (sp.weste) {B.p(VC, cyl(0.2 * k, sp.lang ? 0.24 * k : 0.19 * k, th * 0.8, 12), 0, hem + th * 0.5, 0, sp.weste, 0, 0, 0, [1, 1, 0.68]);   // Warnweste mit zwei silbernen Streifen
      for (const f of [0.3, 0.62]) B.p(VC, cyl(0.203 * k, 0.203 * k, 0.035 * k, 12), 0, hem + th * f, 0, 0xd5d9de, 0, 0, 0, [1, 1, 0.69]);}
    if (sp.schirm) B.p(VC, cyl(0.108 * k, 0.104 * k, 0.07 * k, 14), 0, hd + 0.07 * k, 0, sp.schirm).p(VC, cyl(0.126 * k, 0.124 * k, 0.03 * k, 16), 0, hd + 0.12 * k, 0.01 * k, sp.schirm)
      .p(VC, cyl(0.109 * k, 0.109 * k, 0.022 * k, 14), 0, hd + 0.05 * k, 0, 0xe9ebee).p(VC, rb(0.17 * k, 0.014 * k, 0.08 * k, 0.006, 1), 0, hd + 0.04 * k, 0.11 * k, 0x15161a, -0.25);   // Schirmmütze
    if (it === 'kelle') {const top = hR.clone().add(V(0, 0.2, 0.03)); B.rod(VC, hR.clone().add(V(0, -0.04, 0)), top, 0.012, 0.012, 0xf2f2ee, 6)   // Anhaltekelle: weißer Griff, rote Scheibe mit weißem Rand
      .p(VC, cyl(0.1, 0.1, 0.012, 24), top.x, top.y + 0.08, top.z, 0xb3262f, PI / 2).p(VC, tor(0.096, 0.01, 4, 24), top.x, top.y + 0.08, top.z + 0.004, 0xf4f4f0)
      .p(VC, box(0.12, 0.026, 0.004), top.x, top.y + 0.08, top.z + 0.008, 0xf4f4f0);}
    if (it === 'paket') {const p = hL.clone().lerp(hR, 0.5); B.p(VC, rb(0.42, 0.3, 0.32, 0.02, 1), p.x, p.y + 0.1, p.z + 0.1, 0xb98a55).p(VC, box(0.425, 0.05, 0.325), p.x, p.y + 0.1, p.z + 0.1, 0xd9c39a);}   // Paket mit Klebeband
    if (it === 'tueten') hands.forEach((h, i) => {const c = [0xc9a57a, 0xeeeae2][i]; B.p(VC, rb(0.13 * k, 0.32 * k, 0.28 * k, 0.01, 1), h.x + (i ? 0.03 : -0.03), h.y - 0.22 * k, h.z, c).p(VC, tor(0.055 * k, 0.008 * k, 4, 10), h.x, h.y - 0.05 * k, h.z, c, 0, PI / 2);});
    if (it === 'handy' || it === 'foto') {const p = it === 'foto' ? hL.clone().lerp(hR, 0.5) : hR; B.p(VC, rb(0.075, 0.15, 0.012, 0.006, 1), p.x, p.y + 0.06, p.z + 0.02, 0x15161a, it === 'foto' ? 0 : -0.5);}
    if (it === 'becher') B.p(VC, cyl(0.04, 0.035, 0.1, 10), hR.x, hR.y + 0.04, hR.z + 0.03, 0xf4efe4);
    if (it === 'rucksack') B.p(VC, rb(0.3 * k, 0.4 * k, 0.15 * k, 0.05, 1), 0, sy - 0.25 * k, -0.19 * k, sp.tasche ?? 0x3d4a5c);
    if (it === 'tasche') B.p(VC, rb(0.09 * k, 0.26 * k, 0.32 * k, 0.03, 1), -0.27 * k, hy + 0.06 * k, 0, sp.tasche ?? 0x6b4e36).rod(VC, V(-0.27 * k, hy + 0.18 * k, 0), V(0.16 * k, sy, 0.04 * k), 0.012, 0.012, sp.tasche ?? 0x6b4e36, 4);
    if (it === 'hund') {const hs = sp.hundSeite ?? 1, d = B.f(hs * 0.38 * k, 0, 1.0), c = sp.hund ?? 0xb98d5c;
      d.p(VC, cap(0.1, 0.34, 8), 0, 0.36, 0, c, PI / 2).p(VC, sph(0.085, 10, 8), 0, 0.52, 0.3, c).p(VC, rb(0.07, 0.06, 0.11, 0.02, 1), 0, 0.49, 0.39, c).p(VC, sph(0.018, 6, 4), 0, 0.5, 0.45, 0x1a1a1a)
        .p(VC, box(0.04, 0.08, 0.03), -0.055, 0.58, 0.27, 0x6e4f33, 0, 0, 0.4).p(VC, box(0.04, 0.08, 0.03), 0.055, 0.58, 0.27, 0x6e4f33, 0, 0, -0.4).p(VC, tor(0.062, 0.014, 4, 12), 0, 0.47, 0.24, 0x2f7f86, 1.1);
      for (const [lx, lz] of [[-0.06, 0.16], [0.06, 0.16], [-0.06, -0.16], [0.06, -0.16]]) d.p(VC, cyl(0.03, 0.025, 0.3, 6), lx, 0.15, lz, c);
      d.p(VC, cyl(0.02, 0.012, 0.22, 6), 0, 0.46, -0.3, c, -0.7); B.rod(VC, hs > 0 ? hR : hL, B.pt(hs * 0.38 * k, 0.47, 1.24), 0.006, 0.006, 0x2f7f86, 3);}
    if (it === 'wagen') {const w = B.f(0, 0, 0.74), c = sp.wagen ?? 0x6f8f86;
      for (const [x, z, r] of [[-0.25, -0.12, 0.14], [0.25, -0.12, 0.14], [-0.25, 0.56, 0.11], [0.25, 0.56, 0.11]]) w.p(VC, tor(r - 0.015, 0.02, 4, 16), x, r, z, 0x1d1e21, 0, PI / 2).p(CHROM, cyl(0.03, 0.03, 0.04, 8), x, r, z, STEEL, 0, 0, PI / 2);
      for (const s of [-1, 1]) w.rod(CHROM, V(s * 0.25, 0.14, -0.12), V(s * 0.2, 0.52, 0.22), 0.014, 0.014, STEEL).rod(CHROM, V(s * 0.25, 0.11, 0.56), V(s * 0.2, 0.52, 0.22), 0.014, 0.014, STEEL).rod(CHROM, V(s * 0.2, 0.52, 0.22), V(s * 0.21, 1.0, -0.32), 0.014, 0.014, STEEL);
      w.p(VC, cyl(0.022, 0.022, 0.5, 8), 0, 1.0, -0.32, 0x1d1e21, 0, 0, PI / 2).p(VC, rb(0.42, 0.28, 0.72, 0.1, 1), 0, 0.66, 0.22, c).p(VC, sph(0.25, 14, 8, PI, PI, 0, PI / 2), 0, 0.78, 0.02, new THREE.Color(c).multiplyScalar(0.75), 0, 0, 0, [0.85, 0.95, 1.1]);}
    if (sp.staticM) {for (const [mat, list] of BS) for (const g of list) put(ST, mat, g, sp.staticM); BS.clear();}   // Stehende kommen in die statische Geometrie
    else build(BS, G);
    return {G, legs, arms, h: sp.h};
  }
  const people = [], standing = [];
  function mensch(sp, x, z, yaw, walk) {const stat = !walk && !sp.dyn && o.mergeStanding !== false, P = person({...sp, walk: !!walk, staticM: stat ? M4(x, sp.y ?? Y, z, 0, yaw, 0) : null});
    P.G.position.set(x, sp.y ?? Y, z); P.G.rotation.y = yaw; if (!stat) root.add(P.G);
    const fx = Math.sin(yaw), fz = Math.cos(yaw), reach = sp.item === 'hund' ? 1.35 : sp.item === 'wagen' ? 1.5 : 0.3;
    if (!sp.noclaim) claim(x - 0.28 + Math.min(0, fx * reach), x + 0.28 + Math.max(0, fx * reach), z - 0.28 + Math.min(0, fz * reach), z + 0.28 + Math.max(0, fz * reach), 'Person ' + (sp.name || ''), sp.h);
    const e = {obj: stat ? null : P.G, kind: walk ? 'geht' : 'steht', name: sp.name, pos: V(x, sp.y ?? Y, z)};
    if (walk) {let d = 0; const free = dd => {const px = x + fx * (dd + reach), pz = z + fz * (dd + reach);   // freier Weg geradeaus (Gehweg, keine Hindernisse)
        if (inCross(pz, 0.3) || Math.abs(px) < 3.8 || Math.abs(px) > 6.4 || pz > 4 || pz < -258) return false;
        return !occ.some(q => q.what !== 'Person ' + (sp.name || '') && px > q.x0 - 0.3 && px < q.x1 + 0.3 && pz > q.z0 - 0.3 && pz < q.z1 + 0.3);};
      while (d < 40 && free(d + 0.25)) d += 0.25;
      e.path = {a: V(x, P.G.position.y, z), b: V(x + fx * d, P.G.position.y, z + fz * d), len: d}; e.speed = sp.speed ?? 1.25; e.u0 = 0;
      e.set = dd => {const t = Math.max(0, Math.min(dd, d)); P.G.position.set(x + fx * t, P.G.position.y, z + fz * t); e.walk(t / 0.72 * PI);};
      e.walk = ph => {const s = Math.sin(ph); P.legs[0].rotation.x = s * 0.42; P.legs[1].rotation.x = -s * 0.42; if (P.arms.length) {P.arms[0].rotation.x = -s * 0.32; P.arms[1].rotation.x = s * 0.32;}};
      e.walk(walk);}
    (stat ? standing : people).push(e); return e;}
  const J = {navy: 0x2e3d5c, oliv: 0x56663f, camel: 0xb08a5a, grau: 0x6f7680, petrol: 0x2f6f6d, senf: 0xc9a13a, creme: 0xe6dfd0, tanne: 0x34513f, braun: 0x5a4636, schiefer: 0x46506a, hellblau: 0x8ea2bd, pflaume: 0x6e5a78};
  mensch({name: 'Tüten', h: 1.68, jacke: J.camel, lang: true, hose: 0x2a2a2e, langhaar: true, hair: 0x6b4a33, schal: 0xe3d7c2, item: 'tueten', arms: [[0.05, 0.16], [0.05, 0.16]]}, -5.45, -19.2, 0, 1.2);
  mensch({name: 'Hund', h: 1.82, jacke: J.oliv, hose: 0x3d5577, muetze: 0x2f4f6f, schal: 0x8fb3c9, item: 'hund', hundSeite: -1, arms: [[-0.45, 0.05], [0, 0.1]]}, -5.32, -22.0, PI, 0.4);
  mensch({name: 'sitzt', h: 1.7, jacke: J.petrol, hose: 0x2b3442, pose: 'sit', langhaar: true, hair: 0x2a211c, item: 'handy', arms: [[-0.35, 0.12], [-1.05, -0.2]], y: Y, noclaim: true}, -5.9, -38.4, PI / 2);
  mensch({name: 'wartet', h: 1.76, jacke: J.grau, hose: 0x2a2a2e, muetze: 0xd8cfbf, schal: 0x5b6b8c, item: 'rucksack', tasche: 0x46506a}, -4.55, -39.2, PI * 0.92);
  mensch({name: 'Wagen', h: 1.7, jacke: J.creme, lang: true, hose: 0x3d5577, hair: 0xc9a66b, langhaar: true, item: 'wagen', arms: [[-0.8, -0.05], [-0.8, -0.05]]}, -5.4, -50.4, PI, 0.9);
  mensch({name: 'Zebra1', h: 1.78, jacke: J.navy, hose: 0x5b5f66, hair: 0x1a1a1e, item: 'tasche', tasche: 0x6b4e36}, -4.3, -55.3, PI / 2);
  mensch({name: 'Zebra2', h: 1.64, jacke: J.senf, hose: 0x2b3442, muetze: 0x3a5a4a, bommel: 0xe8e2d6, schal: 0x3a5a4a}, -4.85, -56.45, PI / 2 - 0.25);
  mensch({name: 'Zebra3', h: 1.8, jacke: J.schiefer, lang: true, hose: 0x2a2a2e, hair: 0x9a9a9a, item: 'handy', arms: [[0, 0.1], [-1.05, -0.2]]}, 4.3, -55.7, -PI / 2);
  mensch({name: 'Gespräch1', h: 1.74, jacke: J.tanne, hose: 0x8b7a62, hair: 0x4a3426, schal: 0xe3b26a, item: 'becher', arms: [[0, 0.1], [-0.95, -0.1]]}, 5.5, -48.9, -2.2);
  mensch({name: 'Gespräch2', h: 1.66, jacke: J.pflaume, lang: true, hose: 0x2a2a2e, langhaar: true, hair: 0x2a211c, muetze: 0xe6dfd0, item: 'tasche', tasche: 0x2a2b30}, 6.0, -49.9, 0.75);
  mensch({name: 'Glühwein1', h: 1.8, jacke: J.braun, hose: 0x3d5577, muetze: 0x8a8f99, item: 'becher', arms: [[0, 0.1], [-0.9, -0.15]], noclaim: true}, 4.85, -69.0, PI * 0.62);
  mensch({name: 'Glühwein2', h: 1.68, jacke: J.hellblau, lang: true, hose: 0x2a2a2e, langhaar: true, hair: 0x8a6a44, schal: 0xf0ece2, item: 'becher', arms: [[0, 0.1], [-0.9, -0.15]], noclaim: true}, 6.15, -68.65, -PI * 0.55);
  mensch({name: 'Foto', h: 1.75, jacke: J.senf, hose: 0x2b3442, hair: 0x2a211c, item: 'foto', arms: [[-1.35, -0.32], [-1.35, -0.32]]}, -3.95, -68.9, PI + 0.45);
  mensch({name: 'Kind', h: 1.12, jacke: J.petrol, hose: 0x3d5577, muetze: 0xc9a13a, bommel: 0xf4efe4}, -4.8, -69.55, PI + 0.7);
  mensch({name: 'rechts weit', h: 1.77, jacke: J.navy, hose: 0x2a2a2e, hair: 0x3a2a20, item: 'rucksack', tasche: 0x56663f, swing: true}, 5.55, -86.5, PI, 2.1);
  mensch({name: 'links weit', h: 1.7, jacke: J.creme, lang: true, hose: 0x2a2a2e, muetze: 0x2f4f6f, swing: true}, -5.4, -100.5, 0, 0.3);
  mensch({name: 'links Mitte', h: 1.84, jacke: J.grau, hose: 0x3d5577, hair: 0x1a1a1e, schal: 0xc9a13a, swing: true}, -5.45, -81.5, 0, 1.4);

  // ================================================================ Radfahrer in der Querstraße (fährt nach +x, weg von der Kreuzung)
  const cyclists = [];
  {const G = new THREE.Group(), sk = sink(), f = frame(sk, new THREE.Matrix4()), x = 6.6, z = CROSS[0][1] - 3.5; rad(f, 0x2f6f8f);
    const jk = 0xd0a23a, hs = 0x2b3442, P = (a, b, c) => V(a, b, c);
    const hip = P(0, 1.06, -0.12), sh = P(0, 1.5, 0.14), dirT = sh.clone().sub(hip); const T = f.f(0, hip.y, hip.z, 0, Math.atan2(dirT.z, dirT.y));
    T.p(VC, cyl(0.17, 0.16, dirT.length(), 12), 0, dirT.length() / 2, 0, jk, 0, 0, 0, [1, 1, 0.66]).p(VC, cap(0.075, 0.26), 0, dirT.length() - 0.02, 0, jk, 0, 0, PI / 2, [1, 1, 0.8]);
    f.p(VC, sph(0.1, 12, 10), 0, 1.72, 0.27, 0xe2b08c, 0, 0, 0, [0.92, 1.08, 0.98]).p(VC, sph(0.118, 12, 8, 0, PI * 2, 0, PI * 0.5), 0, 1.74, 0.25, 0x2f7f86, -0.3).p(VC, cyl(0.05, 0.05, 0.1, 8), 0, 1.6, 0.22, 0xe2b08c);
    for (const s of [-1, 1]) {const S = P(s * 0.21, 1.46, 0.16), Gp = P(s * 0.26, 1.03, 0.34), Hp = P(s * 0.1, 1.04, -0.1), pd = s > 0 ? P(0.1, 0.48, 0.12) : P(-0.1, 0.16, -0.06), K = s > 0 ? P(0.12, 0.86, 0.26) : P(-0.12, 0.62, 0.14);
      f.rod(VC, S, Gp, 0.055, 0.045, jk, 8).p(VC, sph(0.045, 8, 6), Gp.x, Gp.y, Gp.z, 0x2a2b30).rod(VC, Hp, K, 0.075, 0.062, hs, 8).rod(VC, K, pd, 0.058, 0.05, hs, 8).p(VC, sph(0.062, 8, 6), K.x, K.y, K.z, hs)
        .p(VC, rb(0.1, 0.08, 0.25, 0.03, 1), pd.x, pd.y - 0.02, pd.z + 0.05, 0x26272b);}
    build(sk, G); G.position.set(x, Y - 0.14, z); G.rotation.y = PI / 2; root.add(G); claim(x - 0.9, x + 0.9, z - 0.35, z + 0.35, 'Radfahrer', 1.8);
    const gp = glowPts([[0, 0.86, 0.5, 0.35, GH.map(v => v * 0.6)]]); G.add(gp);
    const e = {obj: G, kind: 'rad', path: {a: V(x, 0, z), b: V(34, 0, z), len: 34 - x}, speed: 4.5}; e.set = d => G.position.x = x + Math.min(d, e.path.len); cyclists.push(e);}

  // ================================================================ Autos: abgerundete moderne Formen; Gegenverkehr mit Scheinwerfern, Autos in den Querstraßen
  const prof = (pts, w) => {const s = new THREE.Shape(); pts.forEach(([a, b], i) => i ? s.lineTo(a, b) : s.moveTo(a, b)); s.closePath();
    return new THREE.ExtrudeGeometry(s, {depth: w, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2}).translate(0, 0, -w / 2).rotateY(-PI / 2);};   // Profil (z nach vorn, y hoch) quer extrudiert
  function auto(sk, f, t, col) {const dk = 0x1e2024, chrome = 0xb9bec6, VC = LACK, CHROM = LACK, ATL = LACK;
    let L, W, Hh, hl = [];
    if (t === 'bus') {L = 12; W = 2.55; f.p(LACK, rb(W, 2.75, L, 0.22, 2), 0, 1.72, 0, col).p(SCHEIBE, rb(W + 0.02, 1.1, L - 1.6, 0.08, 1), 0, 2.15, -0.5).p(SCHEIBE, rb(W - 0.2, 1.75, 0.08, 0.05, 1), 0, 1.95, L / 2 - 0.02)
      .p(LACK, box(W + 0.03, 0.2, L - 0.6), 0, 1.05, 0, 0x2f8f8a).p(LACK, rb(1.6, 0.3, 3.2, 0.06, 1), 0, 3.2, -1.5, 0xdfe2e6).p(ATLL, card(A.display, 1.7, 0.3), 0, 2.93, L / 2 + 0.03)
        .p(VC, rb(W - 0.1, 0.3, 0.06, 0.04, 1), 0, 0.5, L / 2 + 0.01, dk);
      for (const z of [3.6, -3.4]) for (const s of [-1, 1]) f.p(VC, cyl(0.5, 0.5, 0.3, 18), s * (W / 2 - 0.14), 0.5, z, dk, 0, 0, PI / 2).p(CHROM, cyl(0.3, 0.3, 0.31, 12), s * (W / 2 - 0.14), 0.5, z, chrome, 0, 0, PI / 2);
      for (const s of [-1, 1]) {f.rod(LACK, V(s * (W / 2 - 0.1), 2.6, L / 2 - 0.1), V(s * (W / 2 + 0.25), 2.5, L / 2 + 0.35), 0.025, 0.025, dk).p(VC, rb(0.08, 0.32, 0.16, 0.03, 1), s * (W / 2 + 0.25), 2.3, L / 2 + 0.38, dk); hl.push([s * 0.92, 0.72, L / 2 + 0.02]);}}
    else if (t === 'van') {L = 5.5; W = 2.0; f.p(LACK, rb(W, 2.0, 3.9, 0.12, 2), 0, 1.36, -0.75, col).p(LACK, rb(W, 0.75, 1.6, 0.2, 2), 0, 0.73, 1.95, col)
      .p(SCHEIBE, prof([[1.15, 1.1], [2.5, 1.1], [1.4, 2.2], [1.15, 2.2]], W - 0.16), 0, 0, 0).p(SCHEIBE, box(W + 0.01, 0.55, 0.7), 0, 1.75, 0.7)
      .p(VC, rb(W - 0.3, 0.16, 0.05, 0.03, 1), 0, 0.68, L / 2 - 0.02, dk).p(VC, rb(W + 0.04, 0.22, 0.12, 0.05, 1), 0, 0.42, L / 2 - 0.05, 0x3a3c41);
      for (const z of [1.85, -1.95]) for (const s of [-1, 1]) f.p(VC, cyl(0.36, 0.36, 0.25, 16), s * (W / 2 - 0.12), 0.36, z, dk, 0, 0, PI / 2).p(CHROM, cyl(0.22, 0.22, 0.26, 12), s * (W / 2 - 0.12), 0.36, z, chrome, 0, 0, PI / 2);
      for (const s of [-1, 1]) {f.p(VC, rb(0.12, 0.2, 0.1, 0.03, 1), s * (W / 2 + 0.08), 1.6, 1.0, dk); hl.push([s * 0.68, 0.9, L / 2 + 0.01]);}}
    else {L = t === 'suv' ? 4.6 : 4.35; W = 1.85; Hh = t === 'suv' ? 0.14 : 0;
      const fz = L / 2 - 0.05; f.p(LACK, prof([[-fz, 0.29], [fz, 0.29], [fz, 0.72], [fz - 0.3, 0.83 + Hh], [L * 0.2, 0.86 + Hh], [-fz + 0.08, 0.9 + Hh], [-fz, 0.64]], W - 0.1), 0, 0, 0, col)
        .p(SCHEIBE, prof([[L * 0.2, 0.84 + Hh], [-L * 0.36, 0.86 + Hh], [-L * 0.32, 1.32 + Hh], [-L * 0.08, 1.4 + Hh]], W - 0.3), 0, 0, 0)
        .p(LACK, rb(W - 0.26, 0.06, L * 0.36, 0.03, 1), 0, 1.47 + Hh, -L * 0.2, col);
      for (const z of [L * 0.32, -L * 0.31]) for (const s of [-1, 1]) f.p(VC, cyl(0.34, 0.34, 0.24, 16), s * (W / 2 - 0.1), 0.34, z, dk, 0, 0, PI / 2).p(CHROM, cyl(0.21, 0.21, 0.25, 12), s * (W / 2 - 0.1), 0.34, z, chrome, 0, 0, PI / 2);
      f.p(VC, rb(W * 0.46, 0.12, 0.06, 0.03, 1), 0, 0.57, L / 2 + 0.01, dk).p(VC, rb(W * 0.7, 0.08, 0.06, 0.03, 1), 0, 0.33, L / 2 + 0.01, dk).p(VC, rb(W, 0.1, L * 0.5, 0.04, 1), 0, 0.3, 0, 0x2a2c30)
        .p(VC, rb(0.38, 0.07, 0.04, 0.02, 1), 0.55, 0.56, -L / 2 - 0.005, 0x34363b).p(VC, rb(0.38, 0.07, 0.04, 0.02, 1), -0.55, 0.56, -L / 2 - 0.005, 0x34363b);
      for (const s of [-1, 1]) {f.p(LACK, rb(0.16, 0.09, 0.08, 0.03, 1), s * (W / 2 + 0.06), 1.0 + Hh, L * 0.18, col); hl.push([s * W * 0.33, 0.65, L / 2 + 0.005]);}
      f.p(LACK, box(0.52, 0.11, 0.02), 0, 0.42, L / 2 + 0.045, 0xf2f2ee).p(LACK, box(0.52, 0.11, 0.02), 0, 0.42, -L / 2 - 0.045, 0xf2f2ee);}
    for (const [x, y, z] of hl) f.p(LED, rb(t === 'bus' ? 0.4 : 0.36, 0.07, 0.04, 0.02, 1), x, y, z);
    return {L, W, hl};}
  const cars = [];
  function verkehr(t, col, x, z, yaw, glowK, b, name) {const G = new THREE.Group(), stat = b === null, sk = stat ? ST : sink(), a = auto(sk, stat ? at(ST, x, 0, z, yaw) : frame(sk, new THREE.Matrix4()), t, col);
    if (!stat) {build(sk, G); G.position.set(x, 0, z); G.rotation.y = yaw; root.add(G);}
    const fx = Math.sin(yaw), fz = Math.cos(yaw), hx = Math.abs(fx) * a.L / 2 + Math.abs(fz) * a.W / 2, hz = Math.abs(fz) * a.L / 2 + Math.abs(fx) * a.W / 2; claim(x - hx, x + hx, z - hz, z + hz, name, 2);
    const gl = a.hl.map(([hx2, hy, hz2]) => [hx2, hy, hz2 + 0.1, (t === 'bus' ? 0.6 : 0.5) * (glowK < 0.6 ? 0.6 : 1), GH.map(v => v * glowK * 0.5)]);
    if (stat) gl.forEach(q => glow(V(q[0], q[1], q[2]).applyMatrix4(M4(x, 0, z, 0, yaw, 0)), q[3], q[4])); else if (glowK) G.add(glowPts(gl));
    if (stat) return;
    const e = {obj: G, kind: t, name, path: {a: V(x, 0, z), b: b ?? V(x, 0, z), len: b ? b.distanceTo(V(x, 0, z)) : 0}, speed: t === 'bus' ? 9 : 12};
    e.set = d => {const p = e.path.a.clone().lerp(e.path.b, e.path.len ? Math.min(d / e.path.len, 1) : 0); G.position.copy(p);}; cars.push(e); return e;}
  verkehr('suv', 0xe9eaec, -1.75, -79, 0, 0.9, V(-1.75, 0, 8), 'Gegenverkehr 1');
  verkehr('bus', 0xf1f1ee, -1.8, -106, 0, 0.9, V(-1.8, 0, 12), 'Bus');
  verkehr('van', 0xd9dcdf, -1.75, -152, 0, 0.8, V(-1.75, 0, 8), 'Transporter');
  verkehr('auto', 0x2c3e66, -1.75, -184, 0, 0.8, V(-1.75, 0, 8), 'Gegenverkehr 2');
  verkehr('auto', 0x9fb0c0, -7.0, CROSS[0][1] - 4.3, PI / 2, 0.45, V(40, 0, CROSS[0][1] - 4.3), 'wartet Querstraße 1');
  verkehr('suv', 0x3e5a48, 7.0, CROSS[1][0] + 4.3, -PI / 2, 0.45, null, 'wartet Querstraße 2 rechts');
  verkehr('auto', 0xe6e2d8, -7.0, CROSS[1][1] - 3.7, PI / 2, 0.45, null, 'wartet Querstraße 2 links');
  {const f = at(ST, 9.4, 0, CROSS[0][0] + 3.6, PI / 2); auto(ST, f, 'auto', 0xc8ccd2); claim(7.2, 11.6, CROSS[0][0] + 2.7, CROSS[0][0] + 4.5, 'parkt Querstraße 1');}   // geparkt

  // ================================================================ zusammenfassen
  build(ST, root); root.add(glowPts(GLOWS));
  AT.needsUpdate = true;
  return {root, cars, people, standing, cyclists, occ, mensch, verkehr, J, auto, glowPts, GH};
}
