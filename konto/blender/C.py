# Stil C „Tresorgang“: symmetrischer Gang aus Schließfächern; die Kamera gleitet hindurch, Fächer öffnen sich, eines leuchtet golden (Loop-fähig)
from kzlib import *
DUR = 6.4; W2 = 1.22; FB, FH = .62, .44; NZ = 6; Z1 = .30; NY = 44; Y0 = -4.0        # halbe Gangbreite, Fachbreite, -höhe
# Farbwelten: Türen (5), Rahmen, Fachinneres, helle Flächen, Boden hell/dunkel (Anteile), Metall, Licht oben
FARBE = os.environ.get('FARBE', 'nachtblau'); PAL = {
    'rosa': (('#e8817f', '#ec9486', '#e2757c', '#f0ab95', '#d9697a'), '#a9525c', '#6d2f39', '#fbe9da', (.97, .90, .84), (.56, .13, .19), '#d8a648', (1, .95, .90)),
    'nachtblau': (('#23458f', '#2b52a3', '#1d3b7e', '#3762b4', '#19326d'), '#12224c', '#0d1738', '#f3ead9', (.95, .91, .83), (.06, .11, .27), '#e0ab45', (1, .95, .88)),
    'smaragd': (('#1f7a5c', '#2a8d6b', '#186a50', '#3b9f7b', '#145a46'), '#0d3d30', '#0a2a22', '#f4ecd8', (.95, .92, .82), (.04, .23, .17), '#e0ab45', (1, .95, .87)),
    'graphit': (('#3b3f47', '#454a53', '#31353c', '#525862', '#2a2d33'), '#17191d', '#121316', '#e9e7e2', (.92, .91, .88), (.075, .08, .09), '#e3b04a', (1, .96, .90))}
def build(w, h, spp):
    TU, RA, IN, HE, B1, B2, ME, LI = PAL[FARBE]
    s = reset(w, h, spp); s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; r = np.random.RandomState(11); s.view_settings.look = 'AgX - Medium High Contrast'
    farb = [mat(f'f{i}', c, .34, coat=.5, coat_rough=.12) for i, c in enumerate(TU)]; rahm = mat('rahm', RA, .5, coat=.2); messing = mat('messing', ME, .24, 1.); innen = mat('innen', IN, .7); creme = mat('creme', HE, .45, coat=.25); staub = mat('staub', '#d8c8b6', .95); gold = mat('gold', '#f4b52e', .30, 1.); dun = mat('dun', '#2a1c22', .5)
    # ---- Boden: Schachbrett aus Marmor, Decke gewölbt mit Lichtbändern ----
    S = 1024; g = np.zeros((S, S, 3)); y, x = np.mgrid[0:S, 0:S]; ch = ((x // (S//2) + y // (S//2)) % 2)[..., None]; ader = gaussian_filter(r.randn(S, S), 22, mode='wrap'); ader = np.exp(-np.abs(ader / ader.std()) * 9)[..., None]
    g = np.where(ch, np.array(B1), np.array(B2)) * (1 - .22 * ader * ch) + .10 * ader * (1 - ch); fuge = ((x % (S//2) < 3) | (y % (S//2) < 3))[..., None]; g = np.where(fuge, .45 * g, g)
    fm = bpy.data.materials.new('boden'); nt, b = nodes(fm); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img_to_blender(np.clip(g, 0, 1), 'schach'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); k = 1 / (2 * W2 / 3); mp.inputs['Scale'].default_value = (k / 1., k / 1., 1); mp.inputs['Location'].default_value = (.25, 0, 0); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0]); nt.links.new(ti.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .03
    YE = Y0 + NY * FB; me = bpy.data.meshes.new('bo'); me.from_pydata([(-W2, Y0, 0), (W2, Y0, 0), (W2, YE, 0), (-W2, YE, 0)], [], [(0, 1, 2, 3)]); me.materials.append(fm); link(bpy.data.objects.new('bo', me))
    HT = Z1 + NZ * FH; n = 28; v = []; 
    for q in range(n + 1): a = math.pi * q / n; v += [(-W2 * math.cos(a), Y0, HT + .16 + .86 * math.sin(a)), (-W2 * math.cos(a), YE, HT + .16 + .86 * math.sin(a))]
    me = bpy.data.meshes.new('ge'); me.from_pydata(v, [], [(2*q, 2*q+1, 2*q+3, 2*q+2) for q in range(n)]); me.materials.append(creme); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); link(bpy.data.objects.new('ge', me))
    lm = bpy.data.materials.new('licht'); _, lb = nodes(lm); lb.inputs['Emission Color'].default_value = srgb('#fff1df'); lb.inputs['Emission Strength'].default_value = 6
    ga = [(-W2 * math.cos(a), HT + .16 + .86 * math.sin(a)) for a in np.linspace(0, math.pi, 25)]
    for q in range(0, NY, 3):      # Gurtbögen aus Messing mit Lichtkugel
        yy = Y0 + q * FB; cu = bpy.data.curves.new('bg', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .035; sp = cu.splines.new('POLY'); sp.points.add(len(ga) - 1); [setattr(p, 'co', (gx, yy, gz - .02, 1)) for p, (gx, gz) in zip(sp.points, ga)]; cu.materials.append(messing); link(bpy.data.objects.new('bg', cu))
        cyl('stab', .012, .34, (0, yy, HT + .85), messing); bpy.ops.mesh.primitive_uv_sphere_add(radius=.12, segments=32, ring_count=16, location=(0, yy, HT + .60)); o = bpy.context.object; o.data.materials.append(lm); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
        [box('pf', (.10, .12, HT + .16), (q2 * (W2 - .03), yy, (HT + .16) / 2), creme, .015) for q2 in (-1, 1)]
    [box('so', (.10, YE - Y0, Z1 - .06), (q * (W2 - .01), (Y0 + YE) / 2, (Z1 - .06) / 2), creme, .01) for q in (-1, 1)]; [box('le', (.13, YE - Y0, .035), (q * (W2 - .01), (Y0 + YE) / 2, Z1 - .035), messing, .008) for q in (-1, 1)]; [box('ge', (.16, YE - Y0, .10), (q * (W2 - .02), (Y0 + YE) / 2, HT + .10), creme, .015) for q in (-1, 1)]
    # ---- Schließfächer: eine Tür als Vorlage, viele Kopien; Nummernschilder aus Messing ----
    def tuer_mesh(m, nr):
        obs = [box('t', (.035, FB - .035, FH - .035), (0, 0, 0), m, .010), box('t2', (.012, FB - .15, FH - .15), (-.020, 0, 0), m, .006), box('sch', (.010, .15, .062), (-.030, 0, .085), messing, .004), cyl('ro', .036, .02, (-.030, 0, -.05), messing, rot=(0, math.pi/2, 0), bevel=.005), cyl('lo', .010, .012, (-.042, 0, -.045), dun, rot=(0, math.pi/2, 0), verts=24), box('lo2', (.010, .008, .026), (-.041, 0, -.062), dun)]
        cu = bpy.data.curves.new('n', 'FONT'); cu.body = str(nr); cu.font = bpy.data.fonts.load(f'{D}/font_IT800.ttf', check_existing=True); cu.size = .052; cu.extrude = .001; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.materials.append(dun); o = link(bpy.data.objects.new('n', cu)); o.location = (-.0365, 0, .085); o.rotation_euler = (math.pi/2, 0, -math.pi/2); obs.append(o)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); V, F, MI, MS = [], [], [], []
        for o in obs:
            e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); M = o.matrix_world; k0 = len(V); V += [tuple(M @ v.co) for v in me.vertices]
            for p in me.polygons:
                mt = me.materials[p.material_index] if me.materials else m; mt = mt or m
                if mt not in MS: MS.append(mt)
                F.append([k0 + i for i in p.vertices]); MI.append(MS.index(mt))
            bpy.data.objects.remove(o)
        me = bpy.data.meshes.new('tuer'); me.from_pydata(V, [], F); [me.materials.append(m_) for m_ in MS]; me.polygons.foreach_set('material_index', MI); return me
    VT = [tuer_mesh(farb[i % 5], n_) for i, n_ in enumerate((114, 207, 318, 421, 532, 609, 713, 86, 945, 152))]
    OFF = {}      # (Seite, Reihe y, Reihe z) → Beginn des Öffnens, Inhalt
    def fach(sd, iy, iz): return Vector((sd * W2, Y0 + (iy + .5) * FB, Z1 + (iz + .5) * FH))
    CY = lambda t: lerp(-1.5, 8.0, 1 - (1 - cl(t / 4.6)) ** 1.8) + .10 * t; INH = ('uhr', 'haus', 'brief')
    for q in range(13):
        t0 = .12 + .21 * q; sd = -1 if q % 2 else 1; iz = (3, 2, 4, 3, 1, 4, 2, 3, 4, 1, 3, 2, 3)[q]; iy = round((CY(t0) + 4.1 - Y0) / FB - .5); iy -= (iy % 3 == 2)
        if (sd, iy, iz) not in OFF and not (sd > 0 and iy > 21): OFF[(sd, iy, iz)] = (t0, INH[q % 3])
    GO = (1, 25, 2); OFF[GO] = (2.95, 'gold'); ts = []
    for sd in (-1, 1):
        for iy in range(NY):
            yy = Y0 + (iy + .5) * FB; box('st', (.05, .0342, NZ * FH), (sd * W2, yy + FB / 2, Z1 + NZ * FH / 2), rahm)
            for iz in range(NZ):
                c = fach(sd, iy, iz); d = link(bpy.data.objects.new('fa', VT[r.randint(10)]))
                if (sd, iy, iz) in OFF:
                    e = link(bpy.data.objects.new('sc', None)); e.location = c + Vector((0, FB / 2 - .02, 0)); e.rotation_euler = (0, 0, 0 if sd > 0 else math.pi); d.parent = e; d.location = (0, -FB / 2 + .02 if sd > 0 else FB / 2 - .02, 0); ts.append((e, sd, OFF[(sd, iy, iz)][0]))
                else: d.location = c; d.rotation_euler = (0, 0, 0 if sd > 0 else math.pi)
        for iz in range(NZ + 1): box('qu', (.046, YE - Y0, .0342), (sd * W2, (Y0 + YE) / 2, Z1 + iz * FH), rahm)
    # ---- Inhalte ----
    def kasten(c, sd, m):
        T = .60; X = c.x + sd * T / 2; box('k', (T, FB - .03, .012), (X, c.y, c.z - FH/2 + .015), m); box('k', (T, FB - .03, .012), (X, c.y, c.z + FH/2 - .015), m); [box('k', (T, .012, FH - .03), (X, c.y + q * (FB/2 - .015), c.z), m) for q in (-1, 1)]; box('k', (.012, FB, FH), (c.x + sd * T, c.y, c.z), m)
    S = 256; im = Image.new('L', (S, S), 0); d_ = ImageDraw.Draw(im); d_.ellipse([7, 7, S-7, S-7], fill=255); d_.ellipse([28, 28, S-28, S-28], fill=0); d_.text((S/2 - 3, S/2 - 3), '€', font=font('font_IT800.ttf', 160), fill=255, anchor='mm'); hm = gaussian_filter(np.asarray(im, np.float32) / 255, 1.6)
    fs = sheet('mz', 100, 100, 49.9, hm * 2.2, [gold, gold], res=1.6, thick=.4); ko = cyl('mk', .985 * 50, 14, (0, 0, 0), gold, verts=48, bevel=2.5); dg = bpy.context.evaluated_depsgraph_get(); km = bpy.data.meshes.new_from_object(ko.evaluated_get(dg)); fmsh = fs.data; bpy.data.objects.remove(ko); bpy.data.objects.remove(fs)
    def muenze(loc, rot, R=.058):
        e = link(bpy.data.objects.new('m', km)); e.location = loc; e.rotation_euler = rot; e.scale = (R / 50,) * 3; f = link(bpy.data.objects.new('mf', fmsh)); f.parent = e; f.location = (0, 0, 7.05); return e
    licht = []
    for (sd, iy, iz), (t0, wh) in OFF.items():
        c = fach(sd, iy, iz); kasten(c, sd, innen); fz = c.z - FH/2 + .021; xb = c.x + sd * .20
        if wh == 'gold':
            G = .006; nx, ny = 86, 94; H_ = np.zeros((nx, ny)); gx, gy = np.meshgrid(np.arange(nx) * G + .015, np.arange(ny) * G - .279, indexing='ij'); R_, TH = .058, .0163      # Haufen: jede Münze legt sich auf die Fläche unter ihr
            for q in range(420):
                xx = r.uniform(.075, .47); yy = r.uniform(-.215, .222); mk = (gx - xx) ** 2 + (gy - yy) ** 2 < R_ ** 2; A = np.stack([gx[mk] - xx, gy[mk] - yy, np.ones(mk.sum())], 1); ab = np.linalg.lstsq(A, H_[mk], rcond=None)[0]; tl = math.hypot(ab[0], ab[1]); k_ = min(1, .75 / max(tl, 1e-6)); a_, b_ = ab[0] * k_, ab[1] * k_
                z0 = np.percentile(H_[mk] - a_ * A[:, 0] - b_ * A[:, 1], 88)
                if z0 > .19 * max(0, 1 - ((yy - .03) / .25) ** 2) * min(1, .25 + xx / .26): continue      # Kegel: vorn und an den Seiten flach, hinten hoch
                H_[mk] = np.maximum(H_[mk], z0 + a_ * A[:, 0] + b_ * A[:, 1] + TH); n_ = Vector((-a_ * sd, -b_, 1)).normalized(); e_ = n_.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(r.uniform(0, 6.28), 3, 'Z'); muenze(Vector((c.x + sd * xx, c.y + yy, fz + z0)) + n_ * TH / 2, e_.to_euler())
            for q in range(7): muenze((c.x + sd * .06, c.y - .19, fz + .009 + q * .0165), (0, 0, r.uniform(0, 6)))
        elif wh == 'haus':
            box('hw', (.20, .24, .16), (xb, c.y, fz + .08), creme, .006); me = bpy.data.meshes.new('d'); me.from_pydata([(-.12, -.15, 0), (-.12, .15, 0), (-.12, 0, .12), (.12, -.15, 0), (.12, .15, 0), (.12, 0, .12)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]); me.materials.append(farb[4]); link(bpy.data.objects.new('d', me)).location = (xb, c.y, fz + .16); [box('f', (.01, .05, .06), (xb - sd * .102, c.y + q, fz + .09), messing) for q in (-.06, .06)]
        elif wh == 'uhr':
            cyl('u', .12, .05, (xb, c.y, fz + .15), messing, rot=(0, math.pi/2, 0), bevel=.012); cyl('u2', .10, .01, (xb - sd * .028, c.y, fz + .15), creme, rot=(0, math.pi/2, 0)); box('z', (.006, .010, .075), (xb - sd * .036, c.y, fz + .18), dun); box('z', (.006, .055, .010), (xb - sd * .036, c.y + .024, fz + .15), dun); [box('uf', (.05, .03, .04), (xb, c.y + q, fz + .02), messing, .005) for q in (-.07, .07)]
        else:
            for q in range(7): box('br', (.17, .26, .012), (xb + r.uniform(-.01, .01), c.y + r.uniform(-.015, .015), fz + .012 + q * .016), staub if q % 2 else creme, .003, rot=(0, 0, r.uniform(-.12, .12)))
            box('bd', (.175, .022, .125), (xb, c.y, fz + .06), farb[4], .003)
        L = bpy.data.lights.new('fl', 'AREA'); L.shape = 'RECTANGLE'; L.size = .30; L.size_y = .45; L.color = (1, .80, .45) if wh == 'gold' else (1, .88, .72); lo = link(bpy.data.objects.new('fl', L)); lo.location = (c.x + sd * .22, c.y, c.z + FH/2 - .03); licht.append((L, t0, 1.3 if wh == 'gold' else 2.6))
    GC = fach(*GO); gl = bpy.data.lights.new('gl', 'POINT'); gl.color = (1, .70, .28); gl.shadow_soft_size = .10; go = link(bpy.data.objects.new('gl', gl)); go.location = GC + Vector((-.32, 0, .02)); go.visible_glossy = False
    # ---- Stirnwand weit hinten: runde Tresortür ----
    box('ew', (2 * W2, .1, 5), (0, YE, 2), creme); world(None, .30, color='#fff0ea')
    for q in range(4): o = area('decke', (0, Y0 + 3.5 + q * 6.6, HT + .42), (0, Y0 + 3.5 + q * 6.6, 0), 1.7, 105 if FARBE == 'rosa' else 130, LI, size_y=6.4); o.visible_camera = False; o.visible_glossy = False
    for q in range(3): o = area('unten', (0, Y0 + 3 + q * 7, .02), (0, Y0 + 3 + q * 7, 3), 2.0, 18, (1, .90, .86), size_y=6.8); o.visible_camera = False; o.visible_glossy = False
    cam = camera(23, 1.6)
    def pose(t):
        for (e, sd, t0) in ts:
            u = max(0., t - t0); a = 1.92 * (1 - math.exp(-u * 4.2) * (math.cos(u * 5.0) + .84 * math.sin(u * 5.0))) if u > 0 else 0.; e.rotation_euler = (0, 0, (0 if sd > 0 else math.pi) + (-a if sd < 0 else a) * -1 * 1)
        for (L, t0, en) in licht: L.energy = en * ss(t0 + .02, t0 + .30, t)
        gl.energy = 8.5 * ss(3.10, 3.7, t) * (1 + .06 * math.sin(t * 5))
        a = s5(2.85, 5.5, t); y_ = CY(t); P0 = Vector((0, y_, 1.52)); T0 = P0 + Vector((0, 4, .02)); P1 = GC + Vector((-1.16 + .24 * ss(4.0, 7.4, t), -.52 + .05 * t, .19)); T1 = GC + Vector((.05, .02, .03))
        P = P0.lerp(P1, a); dr = (T0 - P0).normalized().lerp((T1 - P1).normalized(), a); f = lerp(4.2, (T1 - P1).length - .02, s5(2.8, 4.6, t)); look(cam, P, P + dr * 3, .05 * math.sin(math.pi * a), P + dr * f); cam.data.dof.aperture_fstop = lerp(1.6, 1.0, a)
    pose.mov = [e for e, _, _ in ts] + [cam]; pose.vals = [(L, 'energy') for L, _, _ in licht] + [(gl, 'energy'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')]
    pose.cam = cam; return pose
