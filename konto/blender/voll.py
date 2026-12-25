# Ganzes Video „Dein Konto nach dem Tod“ im Tresorgang (Smaragdgrün): eine einzige Kamerafahrt, nahtloser Loop.
# Zeit t in Sekunden (2618 Bilder bei 50 Bildern/s). Der Gang wiederholt sich nach P Reihen; am Ende fährt die Kamera durch die Tresortür in einen gleichen Gang = erstes Bild.
import sys, json; sys.path.insert(0, '.')
from kzlib import *; from C import PAL
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
N = 2618; T = N / 50; W2 = 1.22; FB, FH = .62, .44; NZ = 6; Z1 = .30; HT = Z1 + NZ * FH; P = 57; LP = P * FB; V = 33; NY = P + V; R0 = -3
FLACH = 2.86; WEIT = 1.92                                   # Türwinkel: fast flach an der Wand / halb offen neben einem Pfeiler
Y = lambda iy: (iy + .5) * FB; ZZ = lambda iz: Z1 + (iz + .5) * FH
# ---- Fächer der Geschichte: Name → (Seite, Reihe, Höhe, Beginn, Winkel, Angel fern) ----
ST = {'konto': (1, 7, 2, 1.17, FLACH, 1), 'haus': (-1, 10, 3, 3.10, FLACH, 1), 'tv': (-1, 11, 2, 4.05, WEIT, 1), 'bank': (1, 13, 2, 5.75, FLACH, 1), 'karte': (1, 16, 2, 8.95, FLACH, 0), 'handy': (1, 17, 2, 9.15, WEIT, 1), 'amt': (-1, 19, 2, 12.3, FLACH, 1),
      'erben': (1, 22, 2, 15.45, FLACH, 1), 'partner': (1, 25, 2, 17.95, FLACH, 1), 'foto': (-1, 34, 3, 24.45, FLACH, 1), 'vertrag': (-1, 35, 2, 26.45, WEIT, 1), 'schulden': (-1, 37, 2, 28.20, FLACH, 1), 'uhr': (-1, 40, 2, 29.75, FLACH, 1), 'gold': (-1, 49, 2, 42.05, FLACH, 1)}
QU = [(-1, 42, 4), (-1, 44, 4), (-1, 43, 4), (-1, 42, 0), (-1, 44, 0), (-1, 43, 0)]; QT = [32.75, 33.10, 33.45, 33.75, 34.0, 34.25]      # Fächer ohne Erben
NI = [(-1, iy, iz) for iy in (42, 43, 44) for iz in (1, 2, 3)]                                # Nische des Landes
WI = (27, 28, 29); TESTA = lambda iy, iz: (iy + 2 * iz) % 3 == 1       # Wand „zwei von drei“: in jeder Reihe zwei leere Fächer und eines mit Testament
WE = {(-1, iy, iz): (21.78 + .13 * (iy - 27) + .055 * abs(iz - 3), (1.80, 1.66, 1.80)[iy - 27], 1 if iy == 29 else 0) for iy in WI for iz in range(NZ)}
NG = {(-1, 48, 2): (44.70, WEIT, 0), (-1, 48, 3): (44.95, WEIT, 0), (-1, 50, 1): (45.15, WEIT, 1), (-1, 50, 3): (45.35, WEIT, 1), (-1, 48, 1): (45.55, WEIT, 0), (-1, 49, 4): (45.75, FLACH, 1), (-1, 49, 0): (45.95, FLACH, 0)}      # Nachbarn des vergessenen Goldes
# ---- Kamera: (t, x, y, z, Zielpunkt, Blende) ----
F_ = lambda x, y, z, d=4.: (x, y + d, z)
def K_(name, t, d, w, dz=.03, fs=1.1, tz=.01, dy=0.):
    """Kamera d Meter vor einem Fach, w Grad seitlich versetzt (positiv = noch davor), dz höher als die Fachmitte"""
    sd, iy, iz = ST[name][:3]; w = math.radians(w); yy, z = Y(iy) + dy, ZZ(iz); return (t, sd * (W2 - d * math.cos(w)), yy - d * math.sin(w), z + dz, (sd * (W2 + .06), yy, z + tz), fs)
KEY = [(0.00, 0, 1.35, 1.52, F_(0, 1.35, 1.52), 1.6), (.55, 0, 2.30, 1.52, F_(0, 2.42, 1.52, 3.4), 1.6), K_('konto', 1.20, 1.34, 40, .08), K_('konto', 2.72, 1.00, 22, .06),
       (3.36, .10, 5.15, 1.62, (-.95, 6.35, 1.78), 1.4), K_('haus', 4.05, 1.26, 18), K_('haus', 4.38, 1.20, 9), K_('tv', 5.00, 1.16, 18, .05), K_('tv', 5.35, 1.11, 9, .05),
       K_('bank', 6.65, 1.20, 20, .05), K_('bank', 7.60, 1.13, 8, .045), K_('bank', 8.75, 1.04, -1, .04), K_('karte', 9.80, 1.50, 10, .05, 1.2, dy=.31), K_('karte', 10.60, 1.44, 6, .045, 1.2, dy=.31), K_('karte', 11.40, 1.38, 2, .04, 1.2, dy=.31),
       K_('amt', 12.65, 1.55, 32, .14), K_('amt', 13.75, 1.16, 16, .17), K_('amt', 15.00, .99, 3, .18, tz=-.02),
       (16.45, -.74, 13.86, 1.60, (1.22, 13.94, 1.43), 1.0), (17.40, -.76, 13.93, 1.60, (1.22, 13.93, 1.43), 1.0), (18.70, -.72, 15.52, 1.58, (1.22, 15.58, 1.42), 1.0), (20.72, -.64, 15.60, 1.57, (1.22, 15.60, 1.42), 1.0),
       (22.05, .90, 17.45, 1.55, (-1.22, 17.60, 1.55), 1.6), (23.40, .84, 17.74, 1.54, (-1.22, 17.70, 1.54), 1.6), K_('foto', 25.05, 1.30, 24), K_('foto', 26.35, 1.12, 8),
       K_('vertrag', 27.05, 1.18, 17, .05), K_('vertrag', 27.80, 1.10, 6, .05), K_('schulden', 28.65, 1.80, 20, .12, 1.3), K_('schulden', 29.45, 1.74, 8, .10, 1.3),
       K_('uhr', 30.45, 1.02, 20, .05), K_('uhr', 32.05, .84, 3, .04), (33.35, .88, 26.78, 1.51, (-1.22, 26.94, 1.53), 1.3), (34.9, .92, 26.97, 1.50, (-1.22, 26.97, 1.50), 1.3), (36.3, .90, 26.97, 1.49, (-1.22, 26.97, 1.48), 1.3), (40.55, .14, 26.97, 1.34, (-1.22, 26.97, 1.20), 1.2),
       (41.45, .44, 28.40, 1.48, (-1.10, 29.90, 1.46), 1.4), K_('gold', 42.60, 1.34, 32, .10), K_('gold', 44.35, 1.02, 22, .13, .9), K_('gold', 46.35, 1.95, 5, .06, 1.2), K_('gold', 48.25, 2.02, -6, .06, 1.2),
       (49.55, 0, 31.55, 1.52, F_(0, 31.55, 1.52, 3.7), 1.6), (50.75, 0, 33.05, 1.52, F_(0, 33.05, 1.52, 3.4), 1.6)]
def fahrt():
    """Lage der Kamera als glatte, periodische Kurven: PCHIP (kein Überschwingen), danach weichgezeichnet"""
    A = []
    for (t, x, y, z, g, fs) in KEY: dx, dy, dz = g[0] - x, g[1] - y, g[2] - z; h = math.hypot(dx, dy); A.append((t, x, y, z, math.atan2(dx, dy), math.atan2(dz, h), math.hypot(h, dz), fs))
    A = np.array(A); B = [A + 0 for _ in range(3)]
    for i, q in enumerate((-1, 0, 1)): B[i][:, 0] += q * T; B[i][:, 2] += q * LP
    A = np.concatenate(B); ts = np.arange(-2 * 240, int((T + 2) * 240)) / 240; C_ = [PchipInterpolator(A[:, 0], A[:, i])(ts) for i in range(1, 8)]
    return ts, [gaussian_filter1d(c, 240 * (.20 if i < 5 else .16)) for i, c in enumerate(C_)]
_ts, _c = fahrt()
def kam(t): return [float(np.interp(t, _ts, c)) for c in _c]
def tex(name, im): return img_to_blender(np.asarray(im.convert('RGB'), np.float32) / 255, name)
def build(w, h, spp):
    TU, RA, IN, HE, B1, B2, ME, LI = PAL[os.environ.get('FARBE', 'smaragd')]; F8, F5, F6 = 'font_IT800.ttf', 'font_Pop500.ttf', 'font_Pop600.ttf'
    s = reset(w, h, spp); s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transparent_max_bounces = 10; r = np.random.RandomState(11)
    farb = [mat(f'f{i}', c, .34, coat=.5, coat_rough=.12) for i, c in enumerate(TU)]; rahm = mat('rahm', RA, .5, coat=.2); messing = mat('messing', ME, .24, 1.); innen = mat('innen', IN, .7); creme = mat('creme', HE, .45, coat=.25); staub = mat('staub', '#cbbfa9', .95); gold = mat('gold', '#f4b52e', .30, 1.); dun = mat('dun', '#161d1a', .5); stahl = brushed('stahl', '#b4bdb6', .30); rot = mat('rot', '#d2232f', .5); weiss = mat('weiss', '#f7f4ec', .6); holz = mat('holz', '#7a4a2a', .45, coat=.4)
    VT = []; mov, vals, upd = [], [], []                  # bewegte Objekte, Zahlen, Funktionen je Bild
    def ob(name, me, loc=(0, 0, 0), rot=(0, 0, 0), par=None): o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot; o.parent = par; return o
    def leer(loc=(0, 0, 0), rz=0., par=None): return ob('leer', None, loc, (0, 0, rz), par)
    def imat(name, im, rough=.5, emit=0., coat=0.):
        m = bpy.data.materials.new(name); nt, b = nodes(m); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = tex(name, im); t_.extension = 'EXTEND'; nt.links.new(t_.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
        if emit: nt.links.new(t_.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
        return m
    def blatt(name, bw, bh, m, bend=0., n=8, back=None):
        """Fläche mit Bild in der Ebene y–z, Vorderseite −x (zur Gangmitte), wahlweise gewölbt; aus Sicht der Kamera richtig herum (lokales y = links)"""
        v = [(bend * (1 - (2 * i / n - 1) ** 2), bw / 2 - bw * i / n, z) for i in range(n + 1) for z in (-bh / 2, bh / 2)]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]); me.materials.append(m); uv = me.uv_layers.new(name='UVMap')
        for i in range(n):
            for k, q in enumerate(((i, 0), (i+1, 0), (i+1, 1), (i, 1))): uv.data[4*i+k].uv = (q[0] / n, q[1])
        me.polygons.foreach_set('use_smooth', np.ones(n, bool)); return me
    def mesh_aus(obs, m0=None):
        """mehrere Objekte samt Modifikatoren zu einem Netz zusammenfassen"""
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); V_, F, MI, MS, SM = [], [], [], [], []
        for o in obs:
            e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); M = o.matrix_world; k0 = len(V_); V_ += [tuple(M @ v.co) for v in me.vertices]
            for p in me.polygons:
                mt = (me.materials[p.material_index] if me.materials else m0) or m0
                if mt not in MS: MS.append(mt)
                F.append([k0 + i for i in p.vertices]); MI.append(MS.index(mt)); SM.append(p.use_smooth)
        for o in obs: bpy.data.objects.remove(o)
        me = bpy.data.meshes.new('netz'); me.from_pydata(V_, [], F); [me.materials.append(m_) for m_ in MS]; me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', SM); return me
    def schrift(txt, size, loc, m, par=None, f=F8, ex=.001, rot=(math.pi/2, 0, -math.pi/2)):
        cu = bpy.data.curves.new('n', 'FONT'); cu.body = txt; cu.font = bpy.data.fonts.load(f'{D}/{f}', check_existing=True); cu.size = size; cu.extrude = ex; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.materials.append(m); return ob('txt', cu, loc, rot, par)
    # ---- Boden, Gewölbe, Sockel (durchgehend) ----
    YA, YE = R0 * FB, NY * FB + .9; YM, YL = (YA + YE) / 2, YE - YA
    S = 1024; y, x = np.mgrid[0:S, 0:S]; ch = ((x // (S//2) + y // (S//2)) % 2)[..., None]; ader = gaussian_filter(r.randn(S, S), 22, mode='wrap'); ader = np.exp(-np.abs(ader / ader.std()) * 9)[..., None]
    g = np.where(ch, np.array(B1), np.array(B2)) * (1 - .22 * ader * ch) + .10 * ader * (1 - ch); fuge = ((x % (S//2) < 3) | (y % (S//2) < 3))[..., None]; g = np.where(fuge, .45 * g, g)
    fm = bpy.data.materials.new('boden'); nt, b = nodes(fm); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img_to_blender(np.clip(g, 0, 1), 'schach'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3 / (2 * W2), 43 / LP, 1); mp.inputs['Location'].default_value = (.25, 0, 0); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0]); nt.links.new(ti.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .03
    me = bpy.data.meshes.new('bo'); me.from_pydata([(-W2, YA, 0), (W2, YA, 0), (W2, YE, 0), (-W2, YE, 0)], [], [(0, 1, 2, 3)]); me.materials.append(fm); ob('bo', me)
    n = 28; v = []
    for q in range(n + 1): a = math.pi * q / n; v += [(-W2 * math.cos(a), YA, HT + .16 + .86 * math.sin(a)), (-W2 * math.cos(a), YE, HT + .16 + .86 * math.sin(a))]
    me = bpy.data.meshes.new('ge'); me.from_pydata(v, [], [(2*q, 2*q+1, 2*q+3, 2*q+2) for q in range(n)]); me.materials.append(creme); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); ob('ge', me)
    [box('so', (.10, YL, Z1 - .06), (q * (W2 - .01), YM, (Z1 - .06) / 2), creme, .01) for q in (-1, 1)]; [box('le', (.13, YL, .035), (q * (W2 - .01), YM, Z1 - .035), messing, .008) for q in (-1, 1)]; [box('ges', (.16, YL, .10), (q * (W2 - .02), YM, HT + .10), creme, .015) for q in (-1, 1)]
    # ---- Bögen, Lampen, Pfeiler; je Bogen ein eigenes Licht (die ersten elf lassen sich ausschalten) ----
    ga = [(-W2 * math.cos(a), HT + .16 + .86 * math.sin(a)) for a in np.linspace(0, math.pi, 25)]
    def bogen():
        cu = bpy.data.curves.new('bg', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .035; sp = cu.splines.new('POLY'); sp.points.add(len(ga) - 1); [setattr(p, 'co', (gx, 0, gz - .02, 1)) for p, (gx, gz) in zip(sp.points, ga)]; cu.materials.append(messing); o = ob('bg', cu)
        return mesh_aus([o, cyl('stab', .012, .34, (0, 0, HT + .85), messing)])
    bpy.context.view_layer.update(); BG = bogen(); bpy.ops.mesh.primitive_uv_sphere_add(radius=.12, segments=32, ring_count=16); ku = bpy.context.object; ku.data.polygons.foreach_set('use_smooth', np.ones(len(ku.data.polygons), bool)); KU = ku.data; bpy.data.objects.remove(ku); PF = mesh_aus([box('pf', (.10, .12, HT + .16), (0, 0, (HT + .16) / 2), creme, .015)])
    def lichtmat(i): m = bpy.data.materials.new(f'licht{i}'); _, b_ = nodes(m); b_.inputs['Emission Color'].default_value = srgb('#fff1df'); b_.inputs['Emission Strength'].default_value = 6; b_.inputs['Base Color'].default_value = srgb('#fff6ea'); return m, b_.inputs['Emission Strength']
    LM, _ = lichtmat(99); LAMP = []; wand33 = []
    for q in range(R0, NY + 1, 3):
        yy = q * FB; [ob('pf', PF, (q2 * (W2 - .03), yy, 0)) for q2 in (-1, 1)]
        if q in (0, P, NY): continue                        # hier steht eine Tresortür
        me = KU.copy(); k = q // 3; dim = 0 < q <= 33; m, em = lichtmat(q) if dim else (LM, None); me.materials.append(m); o1 = ob('bg', BG, (0, yy, 0)); o2 = ob('ku', me, (0, yy, HT + .60)); L = area('decke', (0, yy, HT + .42), (0, yy, 0), 1.7, 37, LI, size_y=1.8); U = area('unten', (0, yy, .02), (0, yy, 3), 2.0, 4.6, (1, .96, .90), size_y=1.8)
        for o in (L, U): o.visible_camera = False; o.visible_glossy = False
        if dim: LAMP.append((k, em, L.data, U.data)); vals.extend([(em, 'default_value'), (L.data, 'energy'), (U.data, 'energy')])
        if q == 33: wand33 = [(o, o.location.copy()) for o in (o1, o2, L, U)]
    # ---- Schließfächer ----
    def tuer_mesh(m, nr):
        o = [box('t', (.035, FB - .035, FH - .035), (0, 0, 0), m, .010), box('t2', (.012, FB - .15, FH - .15), (-.020, 0, 0), m, .006), box('sch', (.010, .15, .062), (-.030, 0, .085), messing, .004), cyl('ro', .036, .02, (-.030, 0, -.05), messing, rot=(0, math.pi/2, 0), bevel=.005), cyl('lo', .010, .012, (-.042, 0, -.045), dun, rot=(0, math.pi/2, 0), verts=24), box('lo2', (.010, .008, .026), (-.041, 0, -.062), dun), schrift(str(nr), .052, (-.0365, 0, .085), dun)]
        bpy.context.view_layer.update(); return mesh_aus(o, m)
    for i, n_ in enumerate((114, 207, 318, 421, 532, 609, 713, 86, 945, 152, 268, 377, 491, 580, 834)): VT.append(tuer_mesh(farb[i % 5], n_))
    var = r.randint(0, 15, (2, P + 8, NZ)); KST = {}
    def kasten_mesh(m):
        T_ = .60; return mesh_aus([box('k', (T_, FB - .03, .012), (T_/2, 0, -FH/2 + .015), m), box('k', (T_, FB - .03, .012), (T_/2, 0, FH/2 - .015), m), box('k', (T_, .012, FH - .03), (T_/2, FB/2 - .015, 0), m), box('k', (T_, .012, FH - .03), (T_/2, -FB/2 + .015, 0), m), box('k', (.012, FB, FH), (T_, 0, 0), m)])
    KA = kasten_mesh(innen); RS = mesh_aus([box('st', (.05, .0342, FH), (0, 0, 0), rahm)]); RQ = mesh_aus([box('qu', (.046, FB, .0342), (0, 0, 0), rahm)])
    offen = {q[:3]: q[3:] for q in ST.values()}; offen.update({q: (t_, WEIT if q[1] != 43 else FLACH if q[2] == 9 else WEIT, 1) for q, t_ in zip(QU, QT)}); offen.update(WE); offen.update(NG); TS = []
    for sd in (-1, 1):
        for iy in range(R0, NY + 1):
            for iz in range(NZ):
                if (sd, iy, iz) in NI: continue
                me = VT[var[(sd + 1) // 2, iy % P, iz]]; c = Vector((sd * W2, Y(iy), ZZ(iz))); rz = 0 if sd > 0 else math.pi
                if (sd, iy, iz) in offen:
                    t0, wi, fern = offen[(sd, iy, iz)]; hy = (FB / 2 - .02) * (1 if fern else -1); e = leer(c + Vector((0, hy, 0)), rz); ob('fa', me, (0, -hy * (1 if sd > 0 else -1), 0), par=e); ob('ka', KA, c, (0, 0, rz)); TS.append((e, rz, (-1 if fern else 1) * wi * sd, t0, wi)); mov.append(e)
                else: ob('fa', me, c, (0, 0, rz))
                if not ((sd, iy - 1, iz) in NI): ob('st', RS, (sd * W2, iy * FB, ZZ(iz)))
            for iz in range(NZ + 1):
                if sd < 0 and iy in (42, 43, 44) and iz in (2, 3): continue
                ob('qu', RQ, (sd * W2, Y(iy), Z1 + iz * FH))
    ob('st', RS, (-W2, 42 * FB, ZZ(1))); [ob('st', RS, (-W2, q * FB, ZZ(iz))) for q in (42, 45) for iz in (1, 2, 3)]
    # ---- Tresortüren am Gangende: Wand mit rundem Loch, zwei halbe Flügel ----
    RT, ZT = 1.0, 1.52
    def wand_mesh():
        n = 96; a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = []
        for yy in (-.06, .06):
            v += [(RT * math.cos(q), yy, ZT + RT * math.sin(q)) for q in a]
            for q in a: c_, s_ = math.cos(q), math.sin(q); k = min((W2 + .1) / max(abs(c_), 1e-6), (2.75 if s_ > 0 else ZT) / max(abs(s_), 1e-6)); v.append((c_ * k, yy, ZT + s_ * k))
        f = []
        for i in range(n): j = (i + 1) % n; f += [(i, j, n + j, n + i), (2*n + j, 2*n + i, 3*n + i, 3*n + j), (j, i, 2*n + i, 2*n + j)]
        me = bpy.data.meshes.new('wand'); me.from_pydata(v, [], f); me.materials.append(creme); o = ob('w', me); bpy.ops.mesh.primitive_torus_add(major_radius=RT + .07, minor_radius=.055, major_segments=96, minor_segments=16, rotation=(math.pi/2, 0, 0), location=(0, -.06, ZT)); to = bpy.context.object; to.data.materials.append(messing); to.data.polygons.foreach_set('use_smooth', np.ones(len(to.data.polygons), bool))
        obs = [o, to] + [cyl('niet', .026, .03, (1.17 * math.cos(q), -.07, ZT + 1.17 * math.sin(q)), messing, rot=(math.pi/2, 0, 0), verts=20, bevel=.006) for q in np.linspace(0, 2*math.pi, 24, endpoint=False) if abs(1.17 * math.cos(q)) < 1.13]
        bpy.context.view_layer.update(); return mesh_aus(obs, creme)
    def halb(rad, y0, y1, m, sg, ri=0., n=48):
        a = np.linspace(-math.pi/2, math.pi/2, n + 1); v = []; q = []
        for yy in (y0, y1): v += [(sg * (rad * math.cos(k) + .0), yy, rad * math.sin(k)) for k in a] + [(sg * ri * math.cos(k), yy, ri * math.sin(k)) for k in a]
        m1 = n + 1
        for i in range(n): q += [(i, i+1, m1+i+1, m1+i), (2*m1+i+1, 2*m1+i, 3*m1+i, 3*m1+i+1), (i+1, i, 2*m1+i, 2*m1+i+1), (m1+i, m1+i+1, 3*m1+i+1, 3*m1+i)]
        q += [(0, m1, 3*m1, 2*m1), (m1-1, 2*m1+m1-1, 3*m1+m1-1, 2*m1-1)]; q = [k for k in q]
        me = bpy.data.meshes.new('halb'); me.from_pydata(v, [], q); me.materials.append(m); me.validate(); return ob('hb', me)
    def fluegel(sg):
        """halber Flügel, Ursprung an der Angel; sg = −1 links, +1 rechts"""
        o = [halb(RT - .012, 0, .13, stahl, sg), halb(RT - .05, -.02, 0, farb[0], sg, RT - .20), halb(RT - .22, -.03, 0, stahl, sg, RT - .27), halb(RT - .44, -.035, 0, farb[1], sg)]
        o += [cyl('bo', .030, .05, (sg * (RT - .125) * math.cos(k), -.03, (RT - .125) * math.sin(k)), messing, rot=(math.pi/2, 0, 0), verts=24, bevel=.006) for k in np.linspace(-1.42, 1.42, 9)]
        o += [cyl('ri', .022, .30, (sg * .70 * math.cos(k) * .98, -.03, .70 * math.sin(k) * .98), messing, rot=(0, math.pi/2 - k * sg, 0), verts=24, bevel=.004) for k in (-.9, -.3, .3, .9)]
        for q in o: q.location.x -= sg * (RT + .0)
        bpy.context.view_layer.update(); return mesh_aus(o, stahl)
    def rad():
        bpy.ops.mesh.primitive_torus_add(major_radius=.155, minor_radius=.016, major_segments=48, minor_segments=12, rotation=(math.pi/2, 0, 0)); to = bpy.context.object; to.data.materials.append(messing); to.data.polygons.foreach_set('use_smooth', np.ones(len(to.data.polygons), bool)); o = [to, cyl('na', .042, .06, (0, 0, 0), messing, rot=(math.pi/2, 0, 0), bevel=.008)] + [cyl('sp', .010, .31, (0, 0, 0), messing, rot=(0, k, 0), verts=20) for k in (0, math.pi/3, 2*math.pi/3)]
        bpy.context.view_layer.update(); return mesh_aus(o, messing)
    WM = wand_mesh(); FL = {sg: fluegel(sg) for sg in (-1, 1)}; RM = rad()
    def tresortuer(yy, auf=None):
        g = [ob('wand', WM, (0, yy, 0))]
        for sg in (-1, 1):
            e = leer((sg * RT, yy, ZT)); ob('fl', FL[sg], par=e); w_ = ob('rad', RM, (-sg * (RT - .27), -.10, 0), par=e); g += [e]
            if auf == 'offen': e.rotation_euler = (0, 0, -sg * 1.54); w_.rotation_euler = (0, 4.5 * sg, 0)
            if auf == 'spiel':
                mov.extend([e, w_])
                def f(t, e=e, w_=w_, sg=sg): e.rotation_euler = (0, 0, -sg * 1.54 * s5(49.75, 51.35, t)); w_.rotation_euler = (0, 4.5 * sg * s5(48.75, 49.75, t), 0)
                upd.append(f)
        return g
    tresortuer(0, 'offen'); D1 = tresortuer(33 * FB); tresortuer(LP, 'spiel'); tresortuer(NY * FB)
    # Tür bei Reihe 33 verschwindet, während die Kamera dicht vor dem Bankfach steht; Bogen, Lampe und Figuren erscheinen dann
    mov.extend(D1 + [o for o, _ in wand33]); d1 = [(o, o.location.copy()) for o in D1]; HID = Vector((0, 0, -60)); WX = 7.6
    upd.append(lambda t: [setattr(o, 'location', l if t < WX else l + HID) for o, l in d1] + [setattr(o, 'location', l if t >= WX else l + HID) for o, l in wand33])
    # ---- Münzen ----
    S = 256; im = Image.new('L', (S, S), 0); d_ = ImageDraw.Draw(im); d_.ellipse([7, 7, S-7, S-7], fill=255); d_.ellipse([28, 28, S-28, S-28], fill=0); d_.text((S/2 - 3, S/2 - 3), '€', font=font(F8, 160), fill=255, anchor='mm'); hm = gaussian_filter(np.asarray(im, np.float32) / 255, 1.6)
    fs = sheet('mz', 100, 100, 49.9, hm * 2.2, [gold, gold], res=1.6, thick=.4); fs.location = (0, 0, 7.05); f2 = ob('mz2', fs.data, (0, 0, -7.05), (math.pi, 0, 0)); ko = cyl('mk', .985 * 50, 14, (0, 0, 0), gold, verts=48, bevel=2.5); bpy.context.view_layer.update(); MZ = mesh_aus([ko, fs, f2], gold); RM_, TH = .058, .0163
    def muenze(loc, rot): o = ob('m', MZ, loc, rot); o.scale = (RM_ / 50,) * 3; return o
    def haufen(n, xr, yr, hfun, seed=3):
        """Haufen als Höhenkarte: jede Münze legt sich auf die Fläche unter ihr → [(x, y, z, Drehmatrix)] in Fachkoordinaten (z ab Boden)"""
        r = np.random.RandomState(seed); G = .006; x0, y0 = xr[0] - .07, yr[0] - .07; nx, ny = int((xr[1] - xr[0] + .14) / G), int((yr[1] - yr[0] + .14) / G); H_ = np.zeros((nx, ny)); gx, gy = np.meshgrid(np.arange(nx) * G + x0, np.arange(ny) * G + y0, indexing='ij'); out = []
        for q in range(n):
            xx, yy = r.uniform(*xr), r.uniform(*yr); mk = (gx - xx) ** 2 + (gy - yy) ** 2 < RM_ ** 2; A = np.stack([gx[mk] - xx, gy[mk] - yy, np.ones(mk.sum())], 1); ab = np.linalg.lstsq(A, H_[mk], rcond=None)[0]; k_ = min(1, .75 / max(math.hypot(ab[0], ab[1]), 1e-6)); a_, b_ = ab[0] * k_, ab[1] * k_; z0 = np.percentile(H_[mk] - a_ * A[:, 0] - b_ * A[:, 1], 88)
            if z0 > hfun(xx, yy): continue
            H_[mk] = np.maximum(H_[mk], z0 + a_ * A[:, 0] + b_ * A[:, 1] + TH); n_ = Vector((-a_, -b_, 1)).normalized(); out.append((Vector((xx, yy, z0)) + n_ * TH / 2, n_.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(r.uniform(0, 6.28), 3, 'Z')))
        return out
    FLOOR = -FH / 2 + .021
    def st(name): sd, iy, iz = ST[name][:3]; e = leer((sd * W2, Y(iy), ZZ(iz)), 0 if sd > 0 else math.pi); e['sd'] = sd; return e
    def MW(e): return Matrix.Translation(e.location) @ Matrix.Rotation(e.rotation_euler[2], 4, 'Z')
    def flug(t0, d, p0, q0, n0, p1, q1, n1, seed, h0=.12, h1=.28, vor=None):
        """Münze fliegt vom Punkt p0 (Drehung q0) auf einer Bézierkurve nach p1; vor t0 liegt sie bei p0 oder ist versteckt"""
        o = muenze(p0, (0, 0, 0)); o.rotation_mode = 'QUATERNION'; mov.append(o); rr = np.random.RandomState(seed); ax = Vector(rr.randn(3)).normalized(); om = rr.uniform(7, 15); c1 = p0 + n0 + Vector((0, 0, h0)); c2 = p1 + n1 + Vector((0, 0, h1))
        def f(t):
            if t <= t0: o.location = p0 if vor != 'weg' else p0 + HID; o.rotation_quaternion = q0; return
            u = cl((t - t0) / d); u = lerp(u, ss(0, 1, u), .55); a = 1 - u; o.location = p0 * a**3 + c1 * (3*a*a*u) + c2 * (3*a*u*u) + p1 * u**3; o.rotation_quaternion = Quaternion_(ax, om * a ** 1.4 * ss(0, .12, u)) @ q0.slerp(q1, ss(.1, 1, u))
        upd.append(f); return o
    from mathutils import Quaternion as Quaternion_
    def lampe(e, t0, en, farbe=(1, .88, .72), pos=(.22, 0, FH/2 - .03), aus=None, fkt=None):
        L = bpy.data.lights.new('fl', 'AREA'); L.shape = 'RECTANGLE'; L.size = .30; L.size_y = .45; L.color = farbe; o = ob('fl', L, pos, par=e); o.visible_camera = False; vals.append((L, 'energy')); upd.append(lambda t: setattr(L, 'energy', en * ss(t0 + .02, t0 + .30, t) * (fkt(t) if fkt else 1))); return L
    schm = mat('schildm', '#e9b956', .38, .35, emit=.42)
    def schild(e, txt, br=.40): box_ = ob('sld', mesh_aus([box('s', (.012, br, .066), (0, 0, 0), schm, .004)]), (.035, 0, FH/2 - .058), par=e); schrift(txt, .046, (.0275, 0, FH/2 - .059), dun, e)
    I = lambda e, m_, loc=(0, 0, 0), rot=(0, 0, 0): ob('i', m_, loc, rot, e)
    def Bx(sz, loc, m, bev=.004, rot=(0, 0, 0)): return box('b', sz, loc, m, bev, rot=rot)
    def fest(e, obs, loc=(0, 0, 0), rot=(0, 0, 0)): bpy.context.view_layer.update(); return I(e, mesh_aus(obs), loc, rot)
    n_in = lambda e: Vector((-e['sd'], 0, 0))                # Richtung vom Fach in den Gang
    # ==== 1 KONTO: Gold im Dunkeln, Münzen springen heraus ====
    e1 = st('konto'); M1 = MW(e1); H1 = haufen(420, (.075, .47), (-.222, .222), lambda x, y: .19 * max(0, 1 - ((y - .0) / .26) ** 2) * min(1, .25 + x / .26), 11)
    for p_, R_ in H1: o = muenze(M1 @ (p_ + Vector((0, 0, FLOOR))), (M1.to_3x3() @ R_).to_euler())
    e2, e3 = st('haus'), st('tv'); M2, M3 = MW(e2), MW(e3); H2 = haufen(40, (.075, .15), (-.21, .21), lambda x, y: .05, 5); H3 = haufen(40, (.075, .15), (-.21, .21), lambda x, y: .05, 6); top = sorted(H1, key=lambda q: -q[0].z + .5 * q[0].x)[:30]; qr = lambda M, R: (M.to_3x3() @ R).to_quaternion(); hoch = Vector((0, 0, FLOOR))
    for i in range(11): p_, R_ = top[i]; q_, R2 = H2[i]; flug(2.55 + .085 * i, 1.02, M1 @ (p_ + hoch + Vector((0, 0, .012))), qr(M1, R_), Vector((-.62, .06 * math.sin(i * 2), 0)), M2 @ (q_ + hoch), qr(M2, R2), Vector((.60, -.05, 0)), i, -.10, .05)
    for i in range(9): p_, R_ = top[11 + i]; q_, R2 = H3[i]; flug(3.78 + .085 * i, .98, M1 @ (p_ + hoch + Vector((0, 0, .012))), qr(M1, R_), Vector((-.62, .10, 0)), M3 @ (q_ + hoch), qr(M3, R2), Vector((.60, -.12, 0)), 40 + i, .30, .22)
    for i in range(7):                                      # Fontäne beim Aufspringen: fallen in den Gang, eine fliegt dicht an der Kamera vorbei
        p_, R_ = top[20 + i]; rr = np.random.RandomState(70 + i); zi = [Vector((-.10, 3.05, 1.50)), Vector((.35, 4.35, .012)), Vector((.05, 4.9, .012)), Vector((.55, 5.05, .012)), Vector((.2, 5.4, .012)), Vector((.62, 4.0, .012)), Vector((-.35, 4.7, .012))][i]
        flug(1.20 + .05 * i, 1.0 + .06 * i if i else 1.25, M1 @ (p_ + hoch + Vector((0, 0, .015))), qr(M1, R_), Vector((-.55, .0, 0)), zi, Euler((rr.uniform(0, 6) if not i else 0, 0, rr.uniform(0, 6))).to_quaternion(), Vector((.25, .1, 0)), 70 + i, .25, .55 if i else .10)
    puls = lambda t: .55 + .75 * sum(math.exp(-((t - q) / .10) ** 2) for q in (1.36, 1.56, 2.20, 2.40)) + .30 * ss(1.2, 1.7, t)
    schild(e1, 'KONTO', .26); lampe(e1, 1.17, 5.0, (1, .74, .32), fkt=puls); gl = bpy.data.lights.new('gl', 'POINT'); gl.color = (1, .66, .22); gl.shadow_soft_size = .10; go = ob('gl', gl, (-.30, 0, .02), par=e1); go.visible_glossy = False; go.visible_camera = False; vals.append((gl, 'energy')); upd.append(lambda t: setattr(gl, 'energy', 16 * ss(1.19, 1.42, t) * puls(t) * (1 - .75 * ss(2.7, 3.5, t))))
    # ==== 2 MIETE und STREAMING ====
    d_h = bpy.data.meshes.new('dach'); d_h.from_pydata([(-.12, -.165, 0), (-.12, .165, 0), (-.12, 0, .115), (.13, -.165, 0), (.13, .165, 0), (.13, 0, .115)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]); d_h.materials.append(farb[3]); fen = mat('fen', '#ffd98a', .4, emit=2.2)
    fest(e2, [box('h', (.22, .28, .15), (.30, 0, FLOOR + .075), creme, .004), Bx((.045, .045, .10), (.33, -.085, FLOOR + .215), rot, .002), Bx((.012, .052, .085), (.188, 0, FLOOR + .045), holz)] + [Bx((.008, .056, .048), (.188, q, FLOOR + .088), fen, .001) for q in (-.085, .085)] + [Bx((.012, .070, .010), (.186, q, FLOOR + .060), weiss, .001) for q in (-.085, .085)]); I(e2, d_h, (.30, 0, FLOOR + .15)); lampe(e2, 3.10, 3.4); schild(e2, 'MIETE', .26)
    im = Image.new('RGB', (640, 380)); a_ = np.linspace(0, 1, 640)[None, :, None]; b_ = np.linspace(0, 1, 380)[:, None, None]; g = (np.array((255, 94, 98)) * (1 - a_) + np.array((116, 61, 196)) * a_) * (1 - .35 * b_); im = Image.fromarray(np.uint8(np.broadcast_to(g, (380, 640, 3)))); d_ = ImageDraw.Draw(im); d_.ellipse([240, 90, 400, 250], fill=(255, 255, 255)); d_.polygon([(295, 128), (295, 212), (362, 170)], fill=(190, 60, 130)); d_.rounded_rectangle([60, 315, 580, 327], 6, fill=(255, 210, 220)); d_.rounded_rectangle([60, 315, 300, 327], 6, fill=(255, 255, 255)); d_.ellipse([288, 309, 312, 333], fill=(255, 255, 255))
    fest(e3, [Bx((.022, .46, .275), (.262, 0, FLOOR + .185), dun, .006), Bx((.03, .10, .05), (.27, 0, FLOOR + .03), dun), Bx((.10, .22, .012), (.27, 0, FLOOR + .007), dun)]); I(e3, blatt('tvb', .44, .255, imat('tv', im, .3, 1.5)), (.2495, 0, FLOOR + .185)); lampe(e3, 4.05, 2.2); schild(e3, 'STREAMING', .32)
    # ==== 3 BANK: Tempel, Trauerbrief ====
    e4 = st('bank'); z0 = FLOOR
    def tempel(b_, t_, h_, ns, m=creme):
        o = [Bx((t_ + .08 - .03*q, b_ + .08 - .03*q, .014), (0, 0, .007 + .014*q), m, .002) for q in range(3)]; o += [cyl('sl', .020 * b_ / .40, h_, (-t_/2 + .02, (q - (ns - 1) / 2) * (b_ - .05) / (ns - 1), .042 + h_/2), m, verts=28) for q in range(ns)]; o += [Bx((t_ - .07, b_ - .02, h_), (.035, 0, .042 + h_/2), m, .002), Bx((t_ + .02, b_ + .02, .030), (0, 0, .057 + h_), m, .003), Bx((.004, .075 * b_ / .4, h_ * .72), (-t_/2 + .068, 0, .042 + h_ * .36), dun, .001)]
        me = bpy.data.meshes.new('gi'); hb, gh = b_/2 + .02, .26 * b_; xa, xb = -t_/2 - .01, t_/2 + .01; me.from_pydata([(xa, -hb, 0), (xa, hb, 0), (xa, 0, gh), (xb, -hb, 0), (xb, hb, 0), (xb, 0, gh)], [], [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)]); me.materials.append(m); o.append(ob('gi', me, (0, 0, .072 + h_))); return o, .072 + h_, gh
    o, zg, gh = tempel(.40, .17, .155, 5); cyl_e = cyl('eu', .030, .010, (-.098, 0, zg + gh * .36), gold, rot=(0, math.pi/2, 0), bevel=.002); fest(e4, o + [cyl_e], (.34, 0, z0)); lampe(e4, 5.75, 3.6); schild(e4, 'BANK', .22)
    im = Image.new('RGB', (660, 450), (250, 247, 240)); d_ = ImageDraw.Draw(im); d_.rectangle([0, 0, 659, 449], outline=(20, 20, 26), width=26); d_.line([(26, 26), (330, 235), (634, 26)], fill=(196, 190, 178), width=5); BRV = imat('brief', im, .7)
    im2 = Image.new('RGB', (660, 450), (250, 247, 240)); d_ = ImageDraw.Draw(im2); d_.rectangle([0, 0, 659, 449], outline=(20, 20, 26), width=26); d_.text((70, 200), 'An das Finanzamt', font=font(F6, 46), fill=(40, 40, 50)); d_.text((70, 265), 'Meldung der Bank', font=font(F5, 38), fill=(90, 90, 100)); d_.rectangle([500, 70, 590, 180], fill=(210, 60, 60)); BRV2 = imat('brief2', im2, .7)
    def brief(m): e = leer(); e.rotation_mode = 'QUATERNION'; ob('br', mesh_aus([box('b', (.006, .235, .16), (.0035, 0, 0), weiss, .002)]), par=e); ob('brv', blatt('bv', .233, .158, m), (-.0004, 0, 0), par=e); mov.append(e); return e
    def bahn(o, keys, spin):
        """Brief: Punkte (t, Ort) als weiche Kurve; Drehung als Schlüssel (t, Euler)"""
        q = [(t, Euler(a).to_quaternion()) for t, a in spin]
        def f(t):
            o.location = spline(keys, t) if t > keys[0][0] else Vector(keys[0][1]) + HID
            i = max([k for k in range(len(q)) if q[k][0] <= t] or [0]); o.rotation_quaternion = q[-1][1] if i == len(q) - 1 else q[i][1].slerp(q[i+1][1], ss(q[i][0], q[i+1][0], t))
        upd.append(f)
    b1 = brief(BRV); bz = Vector((W2 + .115, Y(13) - .02, ZZ(2) + FLOOR + .078)); bahn(b1, [(7.25, (-.75, 7.35, 1.16)), (7.75, (.35, 7.75, 1.38)), (8.25, (.80, 8.15, 1.42)), (8.72, tuple(bz))], [(7.25, (.5, -.5, -.9)), (7.8, (-.18, .25, -.30)), (8.3, (.10, -.22, .12)), (8.72, (0, .20, 0))])
    # ==== 4 KARTE und HANDY: Gitter rasseln herunter ====
    e5, e6 = st('karte'), st('handy'); im = Image.new('RGB', (860, 540)); g = np.array((250, 242, 222)) * (1 - .16 * np.linspace(0, 1, 860)[None, :, None]) - 10 * np.linspace(0, 1, 540)[:, None, None]; im = Image.fromarray(np.uint8(np.clip(np.broadcast_to(g, (540, 860, 3)), 0, 255))); d_ = ImageDraw.Draw(im); d_.rounded_rectangle([70, 190, 190, 280], 14, fill=(232, 186, 88)); [d_.line([(70, 190 + 30*q), (190, 190 + 30*q)], fill=(170, 126, 44), width=3) for q in (1, 2)]; d_.line([(130, 190), (130, 280)], fill=(170, 126, 44), width=3); d_.text((66, 70), 'GIROKARTE', font=font(F8, 54), fill=(16, 84, 62)); d_.text((66, 340), '5412  0318  7730  0042', font=font(F6, 50), fill=(30, 58, 48)); d_.text((66, 430), 'GÜLTIG BIS 12/28', font=font(F5, 32), fill=(96, 118, 106)); d_.ellipse([690, 60, 790, 160], fill=(22, 112, 82)); d_.ellipse([640, 60, 740, 160], outline=(212, 164, 62), width=9)
    def runde(bw, bh, t_, rr_, m): 
        pts = rrect_poly(bw, bh, rr_, 8); n = len(pts); me = bpy.data.meshes.new('rk'); me.from_pydata([(0, p[0], p[1]) for p in pts] + [(t_, p[0], p[1]) for p in pts], [], [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i+1) % n, (i+1) % n + n, i + n) for i in range(n)]); me.materials.append(m); uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for li in p.loop_indices: c_ = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (.5 - c_.y / bw, .5 + c_.z / bh)
        return me
    ka = leer((.20, 0, FLOOR + .155), par=e5); ka.rotation_euler = (0, .16, 0); ob('karte', runde(.40, .252, .007, .018, imat('karte', im, .35, coat=.5)), par=ka); fest(e5, [Bx((.07, .30, .03), (.215, 0, FLOOR + .016), holz, .006)]); lampe(e5, 8.95, 3.8); 
    def bank_app(zu):
        im = Image.new('RGB', (440, 860), (246, 248, 244)); d_ = ImageDraw.Draw(im); d_.rectangle([0, 0, 440, 330], fill=(20, 112, 82)); d_.text((40, 90), 'Mein Konto', font=font(F6, 40), fill=(214, 244, 230)); d_.text((40, 160), '12.480 €', font=font(F8, 82), fill=(255, 255, 255))
        for q, (a, b_) in enumerate((('Miete', '−850 €'), ('Streaming', '−12,99 €'), ('Strom', '−74 €'), ('Handy', '−19,99 €'))): yy = 380 + 112 * q; d_.ellipse([36, yy, 96, yy + 60], fill=((236, 128, 92), (150, 96, 210), (240, 190, 70), (90, 180, 150))[q]); d_.text((116, yy + 10), a, font=font(F6, 32), fill=(40, 44, 60)); d_.text((408, yy + 10), b_, font=font(F6, 32), fill=(40, 44, 60), anchor='ra')
        if zu: im = Image.blend(im.convert('L').convert('RGB'), Image.new('RGB', im.size, (18, 28, 24)), .72); d_ = ImageDraw.Draw(im); d_.rounded_rectangle([150, 330, 290, 440], 18, fill=(230, 48, 58)); d_.arc([172, 240, 268, 400], 180, 360, fill=(230, 48, 58), width=22); d_.text((220, 520), 'Gesperrt', font=font(F8, 72), fill=(255, 255, 255), anchor='mm')
        return im
    ph = leer((.215, 0, FLOOR + .20), par=e6); ph.rotation_euler = (0, .13, 0); ob('hy', runde(.205, .385, .014, .028, dun), par=ph); ob('h1', runde(.190, .370, .001, .022, imat('app1', bank_app(0), .25, .9)), (-.0014, 0, 0), par=ph); zu = ob('h2', runde(.190, .370, .001, .022, imat('app2', bank_app(1), .25, .9)), (-.0030, 0, 0), par=ph); mov.append(zu); upd.append(lambda t: setattr(zu, 'location', (-.0030 if t > 10.86 else .006, 0, 0))); lampe(e6, 9.15, 3.0)
    GI = mesh_aus([cyl('gs', .0085, FH - .05, (0, (q - 3.5) * .070, -(FH - .05) / 2), messing, verts=20) for q in range(8)] + [Bx((.012, FB - .08, .018), (0, 0, -k), messing, .004) for k in (.012, (FH - .05) / 2, FH - .062)])
    def gitter(e, t0):
        o = ob('git', GI, (.035, 0, FH/2 - .022), par=e); mov.append(o)
        def f(t): u = t - t0; k = 0. if u < 0 else (u / .15) ** 2 if u < .15 else 1 - .10 * math.sin(math.pi * cl((u - .15) / .13)) * (u < .28) - .03 * math.sin(math.pi * cl((u - .28) / .09)) * (u < .37); o.scale = (1, 1, max(k, .02))
        upd.append(f)
    gitter(e5, 10.02); gitter(e6, 10.72); b_sch = lambda e, t0: None
    # ==== 5 FINANZAMT: Brief landet, Stempel ====
    e7 = st('amt'); M7 = MW(e7); fest(e7, [Bx((.20, .060, .27), (.44, -.24 + .068*q, FLOOR + .137), (farb[3], rot, creme, farb[1])[q], .004) for q in range(4)] + [Bx((.004, .040, .09), (.337, -.24 + .068*q, FLOOR + .16), weiss, .001) for q in range(4)] + [cyl('rl', .010, .006, (.337, -.24 + .068*q, FLOOR + .06), dun, rot=(0, math.pi/2, 0), verts=20) for q in range(4)] + [Bx((.24, .30, .010), (.185, .02, FLOOR + .006), holz, .003)] + [Bx((.13, .22, .035), (.44, .155, FLOOR + .018), dun, .006)]); lampe(e7, 12.3, 4.2); schild(e7, 'FINANZAMT', .34)
    b2 = brief(BRV2); zl = FLOOR + .016; ziel = M7 @ Vector((.185, .02, zl)); bahn(b2, [(11.72, (.95, 9.7, 1.62)), (12.45, (.15, 10.75, 1.66)), (13.15, (-.52, 11.62, 1.60)), (13.75, (-1.12, 12.03, 1.38)), (14.05, tuple(ziel))], [(11.72, (.3, .6, 2.2)), (12.5, (-.25, .75, 2.75)), (13.2, (.12, 1.05, 3.0)), (14.05, (0, math.pi/2, math.pi))])
    stm = leer(par=e7); mov.append(stm); fest(stm, [Bx((.095, .190, .022), (0, 0, .011), dun, .004), cyl('sg', .016, .085, (0, 0, .062), holz, verts=32, bevel=.004), cyl('sk', .028, .030, (0, 0, .110), holz, verts=32, bevel=.012)])
    def f(t):
        k = s5(14.02, 14.45, t); z = lerp(.0365, .165, s5(13.88, 14.22, t)); z = lerp(z, .0245, cl((t - 14.60) / .10) ** 2) if t > 14.60 else z; z = lerp(z, .185, s5(14.75, 14.97, t)); w = s5(14.80, 15.08, t); stm.location = (lerp(.44, .185, k) + .20 * w, lerp(.155, .02, k) + .10 * w, FLOOR + z); stm.rotation_euler = (0, .18 * math.sin(math.pi * k) * (t < 14.5), 0)
    upd.append(f); im = Image.new('RGB', (600, 300), (250, 247, 240)); d_ = ImageDraw.Draw(im); d_.rounded_rectangle([14, 14, 586, 286], 26, outline=(206, 36, 46), width=16); d_.text((300, 118), 'EINGANG', font=font(F8, 112), fill=(206, 36, 46), anchor='mm'); d_.text((300, 222), 'FINANZAMT', font=font(F6, 58), fill=(206, 36, 46), anchor='mm'); ab = ob('abdr', blatt('ab', .186, .093, imat('abdruck', im, .7)), par=e7); ab.rotation_euler = (0, math.pi/2, 0); mov.append(ab); upd.append(lambda t: setattr(ab, 'location', (.185, .02, zl + (.0012 if t > 14.70 else -.03))))
    # ==== 6 ERBEN und PARTNER: lebensgroße, gesichtslose Figuren von hinten ====
    FJ = json.load(open(f'{D}/fig.json'))
    def figur(d, x, y_, rz, sc=1., kopf=None):
        n = len(d['pos'][0]) // 3; Q = [np.array(p).reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1] for p in d['pos']]; F = np.array(d['idx']).reshape(-1, 3); me = bpy.data.meshes.new('fig'); me.from_pydata(Q[0].tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.array(d['col']).reshape(-1, 3); ca.data.foreach_set('color', np.concatenate([c, np.ones((n, 1))], 1).astype(np.float32).ravel()); m = bpy.data.materials.get('fig') or bpy.data.materials.new('fig')
        if not m.use_nodes or not m.node_tree.nodes.get('VC'): nt, b = nodes(m); a = nt.nodes.new('ShaderNodeVertexColor'); a.name = 'VC'; a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; b.inputs['Sheen Weight'].default_value = .25
        me.materials.append(m); o = ob('fig', me); o.scale = (5 * sc,) * 3; o.shape_key_add(name='Basis'); k = o.shape_key_add(name='k'); k.slider_min = -2; k.data.foreach_set('co', Q[1].ravel()); mov.append(o); L0 = Vector((x, y_, 0)); vals.append((k, 'value'))
        def f(t): o.location = L0 if WX < t < 40 else L0 + HID; k.value = kopf(t); o.rotation_euler = (0, .006 * math.sin(t * 1.7 + x * 9), rz + .012 * math.sin(t * .9 + y_))
        upd.append(f); return o
    e8 = st('erben'); M8 = MW(e8); figur(FJ['sohn'], .53, 13.95 + .40, math.pi/2 - .10, 1.0, lambda t: -.15 + .25 * s5(16.4, 17.2, t)); figur(FJ['tochter'], .53, 13.95 - .49, math.pi/2 + .10, .95, lambda t: .1 - .3 * s5(16.0, 16.9, t))
    H8 = haufen(300, (.075, .42), (-.222, .222), lambda x, y: .15 * max(0, 1 - (y / .26) ** 2) * min(1, .25 + x / .22), 21); nfix = int(len(H8) * .62)
    for i, (p_, R_) in enumerate(H8):
        if i < nfix: muenze(M8 @ (p_ + hoch), (M8.to_3x3() @ R_).to_euler())
        else: k = i - nfix; rr = np.random.RandomState(300 + i); flug(15.35 + 1.55 * k / (len(H8) - nfix), .85, Vector((-.10 + rr.uniform(-.15, .15), 13.92 + rr.uniform(-.10, .10), 2.22 + rr.uniform(-.08, .08))), Quaternion_(Vector(rr.randn(3)).normalized(), 2.), Vector((.12, 0, 0)), M8 @ (p_ + hoch), qr(M8, R_), Vector((-.62, -.05, 0)), 300 + i, .12, .30, 'weg')
    lampe(e8, 15.45, 6.0, (1, .78, .40)); e9 = st('partner'); figur(FJ['partner'], .58, 15.81 - .42, math.pi/2 - .22, .97, lambda t: .15 - 1.15 * s5(20.2, 21.0, t)); lampe(e9, 17.95, 5.0, (.80, .88, 1), fkt=lambda t: 1 - .45 * s5(20.3, 21.0, t))
    # ==== 7 FOTO, VERTRAG, SCHULDEN ====
    e10, e11, e12 = st('foto'), st('vertrag'), st('schulden'); im = Image.new('RGB', (560, 760), (252, 252, 254)); d_ = ImageDraw.Draw(im); d_.ellipse([40, 44, 170, 174], fill=(228, 120, 150)); d_.ellipse([49, 53, 161, 165], fill=(214, 220, 232)); d_.ellipse([82, 74, 128, 120], fill=(140, 150, 172)); d_.pieslice([62, 122, 148, 208], 180, 360, fill=(140, 150, 172)); d_.rectangle([49, 166, 161, 215], fill=(252, 252, 254)); d_.text((200, 60), 'dein_profil', font=font(F8, 52), fill=(28, 30, 42)); d_.text((200, 124), '318 Beiträge', font=font(F5, 32), fill=(110, 116, 134)); rr = np.random.RandomState(8); sky = [((255, 178, 120), (214, 92, 128)), ((130, 196, 240), (242, 224, 180)), ((110, 180, 150), (232, 238, 190)), ((92, 110, 190), (240, 160, 150)), ((250, 214, 140), (236, 140, 90)), ((160, 210, 220), (90, 140, 170)), ((230, 170, 200), (120, 100, 180)), ((200, 230, 170), (90, 160, 120)), ((250, 190, 170), (180, 90, 110))]
    for q, (c0, c1) in enumerate(sky):
        x0, y0 = 40 + 163 * (q % 3), 230 + 172 * (q // 3); gg = np.linspace(0, 1, 160)[:, None, None]; t_ = Image.fromarray(np.uint8(np.broadcast_to(np.array(c0) * (1 - gg) + np.array(c1) * gg, (160, 153, 3)))); dd = ImageDraw.Draw(t_); 
        if q % 3 == 0: dd.polygon([(0, 160), (50, 70), (92, 128), (120, 92), (153, 160)], fill=tuple(int(v * .55) for v in c1))
        elif q % 3 == 1: dd.ellipse([90, 24, 126, 60], fill=(255, 250, 230)); dd.rectangle([0, 112, 153, 160], fill=tuple(int(v * .7) for v in c1))
        else: dd.ellipse([52, 40, 102, 90], fill=tuple(int(v * .5) for v in c1)); dd.pieslice([28, 92, 126, 190], 180, 360, fill=tuple(int(v * .5) for v in c1))
        im.paste(t_, (x0, y0))
    fo = leer((.215, .055, FLOOR + .19), par=e10); fo.rotation_euler = (0, .12, 0); ob('fh', runde(.275, .372, .012, .020, dun), par=fo); ob('fb', runde(.262, .358, .001, .014, imat('profil', im, .35, .55)), (-.0014, 0, 0), par=fo)
    hz = leer(par=e10); mov.append(hz); a = np.linspace(0, 2*math.pi, 60, endpoint=False); hp_ = [(.0036 * (13*math.cos(q) - 5*math.cos(2*q) - 2*math.cos(3*q) - math.cos(4*q)), .0036 * 16*math.sin(q) ** 3) for q in a]; me = bpy.data.meshes.new('herz'); me.from_pydata([(-.012, y_, z_) for z_, y_ in hp_] + [(.012, y_, z_) for z_, y_ in hp_], [], [tuple(range(60))[::-1], tuple(range(60, 120))] + [(i, (i+1) % 60, (i+1) % 60 + 60, i + 60) for i in range(60)]); me.materials.append(mat('herz', '#ec2f4b', .3, coat=.6)); ho = ob('herz', me, par=hz); bv = ho.modifiers.new('b', 'BEVEL'); bv.width = .006; bv.segments = 3; bv.limit_method = 'ANGLE'
    def f(t): u = t - 25.78; k = 0 if u < 0 else 1 - math.exp(-u * 7) * math.cos(u * 15); k *= 1 + .10 * math.exp(-((t - 26.55) / .09) ** 2); hz.scale = (max(k, .001),) * 3; hz.location = (.10, -.165, FLOOR + .12 + .012 * math.sin(t * 2.2)); hz.rotation_euler = (0, 0, .18 * math.sin(t * 1.6))
    upd.append(f); lampe(e10, 24.45, 3.6)
    im = Image.new('RGB', (620, 860), (252, 250, 244)); d_ = ImageDraw.Draw(im); d_.text((60, 60), 'Handyvertrag', font=font(F8, 74), fill=(16, 84, 62)); d_.text((60, 160), 'Laufzeit 24 Monate', font=font(F6, 40), fill=(60, 64, 80)); [d_.rounded_rectangle([60, 250 + 44*q, 560 - (q * 67) % 150, 264 + 44*q], 7, fill=(196, 198, 208)) for q in range(9)]; d_.line([(60, 770), (330, 770)], fill=(60, 64, 80), width=4); xs = np.linspace(80, 310, 60); d_.line([(x_, 735 + 24 * math.sin(x_ * .09) * math.exp(-((x_ - 170) / 90) ** 2) - 8 * math.sin(x_ * .21)) for x_ in xs], fill=(30, 60, 170), width=7)
    ve = leer((.26, .075, FLOOR + .195), par=e11); ve.rotation_euler = (0, .12, -.05); ob('vb', blatt('ver', .265, .372, imat('vertrag', im, .7), .006), par=ve); ob('vr', mesh_aus([box('b', (.008, .285, .385), (.012, 0, 0), holz, .003)]), par=ve); im = Image.new('RGB', (440, 860), (20, 42, 34)); d_ = ImageDraw.Draw(im); d_.text((220, 250), '19:30', font=font(F8, 130), fill=(255, 255, 255), anchor='mm'); d_.text((220, 350), 'Dienstag, 22. Dezember', font=font(F5, 30), fill=(200, 208, 230), anchor='mm'); d_.rounded_rectangle([28, 470, 412, 610], 26, fill=(58, 92, 78)); d_.text((56, 492), 'Mobilfunk', font=font(F6, 34), fill=(255, 255, 255)); d_.text((56, 545), 'Rechnung: 19,99 €', font=font(F5, 32), fill=(220, 226, 240))
    ph = leer((.16, -.165, FLOOR + .15), par=e11); ph.rotation_euler = (0, .16, .16); ob('hy', runde(.150, .285, .012, .022, dun), par=ph); ob('hb', runde(.139, .274, .001, .017, imat('sperr', im, .25, .8)), (-.0014, 0, 0), par=ph); lampe(e11, 26.45, 3.6)
    def rech(k):
        im = Image.new('RGB', (480, 660), ((236, 60, 62), (250, 246, 238), (250, 246, 238))[k]); d_ = ImageDraw.Draw(im); c0 = (255, 255, 255) if k == 0 else (206, 30, 42); d_.text((240, 110), ('MAHNUNG', 'RECHNUNG', 'KREDIT')[k], font=font(F8, (84, 78, 92)[k]), fill=c0, anchor='mm'); d_.text((240, 300), ('−2.400 €', '−318 €', '−8.900 €')[k], font=font(F8, 92), fill=c0, anchor='mm'); [d_.rounded_rectangle([60, 420 + 46*q, 420 - 50 * (q % 3), 434 + 46*q], 7, fill=(255, 190, 190) if k == 0 else (200, 198, 194)) for q in range(5)]; m = imat(f'rech{k}', im, .7); nt = m.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); ti = next(q for q in nt.nodes if q.type == 'TEX_IMAGE'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ge = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(ge.outputs['Backfacing'], mx.inputs[0]); nt.links.new(ti.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = srgb(('#d8383a', '#f3eee2', '#f3eee2')[k]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); return m
    RB = [blatt(f'rb{k}{j}', .21, .29, rech(k), (.022, -.018)[j]) for j in (0, 1) for k in range(3)] if 0 else None; RMt = [rech(k) for k in range(3)]; RB = [blatt(f'rb{k}{j}', .21, .29, RMt[k], (.022, -.018)[j]) for k in range(3) for j in (0, 1)]; M12 = MW(e12)
    for q in range(9): I(e12, RB[(2 * q) % 6], (.10 + .012 * q, r.uniform(-.13, .13), FLOOR + .155 + r.uniform(0, .03)), (r.uniform(-.25, .25), .12 + r.uniform(-.08, .08), r.uniform(-.2, .2)))
    for q in range(46):                                     # Papierlawine: heraus, flattern, auf den Boden
        rr = np.random.RandomState(500 + q); o = ob('rf', RB[rr.randint(6)] if q % 3 else RB[q % 2]); o.rotation_mode = 'QUATERNION'; mov.append(o); t0 = 28.36 + .030 * q; p0 = M12 @ Vector((.12, rr.uniform(-.12, .12), rr.uniform(-.06, .06))); vx, vy, vz = rr.uniform(1.0, 1.75), rr.uniform(-.75, .75), rr.uniform(.35, 1.25); q0 = Euler((rr.uniform(-.4, .4), .1, math.pi + rr.uniform(-.3, .3))).to_quaternion(); zf = .008 + .0025 * q; qf = Euler((0, math.pi/2 + rr.uniform(-.04, .04), rr.uniform(0, 6.28))).to_quaternion(); ax = Vector(rr.randn(3)).normalized(); om = rr.uniform(3, 7); ph_ = rr.uniform(0, 6)
        td = .55 + rr.uniform(.75, 1.15)                    # Dauer bis zum Boden
        def f(t, o=o, t0=t0, p0=p0, vx=vx, vy=vy, vz=vz, q0=q0, qf=qf, ax=ax, om=om, ph_=ph_, td=td, zf=zf):
            u = t - t0
            if u <= 0: o.location = p0 + Vector((-.25, 0, 0)); o.rotation_quaternion = q0; return
            k = cl(u / td); dr = (1 - math.exp(-2.2 * min(u, td))) / 2.2; aus = 1 - ss(.55, 1, k); x = p0.x + vx * dr * 1.0 + .07 * math.sin(u * 6 + ph_) * aus * ss(.1, .5, u); yy = p0.y + vy * dr * ss(0, .25, u) + .06 * math.sin(u * 5 + 2 * ph_) * aus * ss(.1, .5, u); z = p0.z + vz * dr * (1 - k) - (p0.z - zf) * k ** 1.7; o.location = (min(x, .95), yy, max(z, zf)); o.rotation_quaternion = Quaternion_(ax, om * max(0, u - .18) * (1 - k) ** 1.2) @ q0.slerp(qf, ss(.35, 1, k))
        upd.append(f)
    lampe(e12, 28.20, 5.0, (1, .80, .74))
    # ==== 8 SANDUHR ====
    e13 = st('uhr'); glas = bpy.data.materials.new('glas'); nt = glas; glas.use_nodes = True; nt = glas.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gy_ = nt.nodes.new('ShaderNodeBsdfGlossy'); gy_.inputs['Roughness'].default_value = .04; tr.inputs[0].default_value = (.90, .95, 1, 1); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .05; mr.inputs['To Max'].default_value = .75; nt.links.new(lw.outputs['Facing'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gy_.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
    def dreh(prof, m, n=48):
        v = [(q * math.cos(a), q * math.sin(a), z) for q, z in prof for a in np.linspace(0, 2*math.pi, n, endpoint=False)]; me = bpy.data.meshes.new('dreh'); me.from_pydata(v, [], [(j*n + i, j*n + (i+1) % n, (j+1)*n + (i+1) % n, (j+1)*n + i) for j in range(len(prof) - 1) for i in range(n)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); return me
    ra = lambda z: .009 + .078 * (1 - math.cos(math.pi * min(1, abs(z) / .125))) / 2 * (1 if abs(z) < .125 else 1); Zs = np.linspace(-.148, .148, 41); u0 = leer((.27, 0, FLOOR + .185), par=e13); ob('gl', dreh([(ra(z), z) for z in Zs], glas), par=u0); fest(u0, [cyl('pl', .115, .020, (0, 0, q * .160), holz, bevel=.006) for q in (-1, 1)] + [cyl('pr', .110, .006, (0, 0, q * .147), messing, bevel=.002) for q in (-1, 1)] + [cyl('st', .0075, .30, (.098 * math.cos(a), .098 * math.sin(a), 0), messing, verts=20) for a in (.6, .6 + 2*math.pi/3, .6 + 4*math.pi/3)])
    sand = mat('sand', '#f0b84a', .85, bump=.3, bscale=900); so = ob('so', dreh([(1e-4, 1.0)] + [(1, 1.0)] + [(ra(z * .125) / ra(.125), z) for z in np.linspace(1, .02, 14)], sand), par=u0); su = ob('su', dreh([(1e-4, 1)] + [(k, 1 - k ** 1.1) for k in np.linspace(.08, 1, 14)] + [(1, -.25)], sand), par=u0); stz = ob('stz', dreh([(.0032, .02), (.0028, -.13)], sand, 12), par=u0); mov.extend([so, su])
    def f(t):
        k = cl((t - 29.6) / 3.6); zo = .105 - .055 * k; so.scale = (ra(zo) * .955, ra(zo) * .955, zo); hu = .035 + .040 * k; su.scale = (ra(.140) * .955 * min(1, .80 + .3 * k), ra(.140) * .955 * min(1, .80 + .3 * k), hu); su.location = (0, 0, -.143 + hu * .25)
    upd.append(f); lampe(e13, 29.75, 5.0, (1, .90, .74))
    # ==== 9 NISCHE DES LANDES: große Flügeltür, Gebäude mit Fahne, Münzen aus Fächern ohne Erben ====
    yn = Y(43); zu_, zo_ = Z1 + FH, Z1 + 4 * FH; bn, hn = 3 * FB, 3 * FH; en = leer((-W2, yn, (zu_ + zo_) / 2), math.pi); en['sd'] = -1; Mn = MW(en); FN = -hn/2 + .021
    I(en, mesh_aus([box('k', (.90, bn - .03, .012), (.45, 0, -hn/2 + .015), innen), box('k', (.90, bn - .03, .012), (.45, 0, hn/2 - .015), innen), box('k', (.90, .012, hn), (.45, bn/2 - .015, 0), innen), box('k', (.90, .012, hn), (.45, -bn/2 + .015, 0), innen), box('k', (.012, bn, hn), (.90, 0, 0), farb[4])]))
    o, zg, gh = tempel(1.05, .30, .46, 7); o += [cyl('mast', .009, .44, (0, 0, zg + gh + .20), messing, verts=20), cyl('wap', .058, .014, (-.165, 0, zg + gh * .36), gold, rot=(0, math.pi/2, 0), bevel=.003)]; fest(en, o, (.60, 0, FN)); 
    fa = [(i / 16, j / 6) for i in range(17) for j in range(7)]; me = bpy.data.meshes.new('fahne'); me.from_pydata([(0, -.24 * u_, .16 * v_) for u_, v_ in fa], [], [(7*i + j, 7*i + 7 + j, 7*i + 8 + j, 7*i + 1 + j) for i in range(16) for j in range(6)]); schw, gelb = mat('schw', '#17171a', .7), mat('gelb', '#ffcf1a', .6); me.materials.append(schw); me.materials.append(gelb); me.polygons.foreach_set('material_index', [0 if j >= 3 else 1 for i in range(16) for j in range(6)]); me.polygons.foreach_set('use_smooth', np.ones(96, bool)); fo_ = ob('fahne', me, (.60, 0, FN + zg + gh + .155), par=en); fo_.scale = (1.6,) * 3; [fest(en, [Bx((.006, .20, .36), (.86, q, .30), schw, .002), Bx((.006, .20, .36), (.86, q, -.06), gelb, .002), cyl('bs', .010, .26, (.85, q, .485), messing, rot=(math.pi/2, 0, 0), verts=20)]) for q in (-.70, .70)]; fo_.shape_key_add(name='B'); K2 = []
    for ph_ in (0, math.pi/2): k = fo_.shape_key_add(name='w'); k.slider_min = -1; k.data.foreach_set('co', np.array([(.030 * u_ * math.sin(5.2 * u_ + ph_), -.24 * u_, .16 * v_ - .02 * u_) for u_, v_ in fa], np.float32).ravel()); K2.append(k); vals.append((k, 'value'))
    upd.append(lambda t: [setattr(K2[0], 'value', math.cos(4.2 * t)), setattr(K2[1], 'value', -math.sin(4.2 * t))]); ob('sld', mesh_aus([box('s', (.014, .80, .085), (0, 0, 0), schm, .005)]), (.06, 0, hn/2 - .075), par=en); schrift('LAND BADEN-WÜRTTEMBERG', .056, (.0515, 0, hn/2 - .076), dun, en)
    FT = {}
    for sg in (-1, 1):
        b_ = bn/2 - .02; o = [box('t', (.045, b_, hn - .035), (0, -sg * b_/2, 0), farb[0], .012), box('t2', (.014, b_ - .16, hn - .19), (-.027, -sg * b_/2, 0), farb[1], .008), cyl('ro', .055, .03, (-.045, -sg * (b_ - .13), -.02), messing, rot=(0, math.pi/2, 0), bevel=.006)] + [cyl('an', .016, .16, (-.03, -sg * .012, q), messing, verts=20, bevel=.004) for q in (-.42, .42)]; bpy.context.view_layer.update(); e = leer((0, sg * (bn/2 - .02), 0), par=en); ob('ft', mesh_aus(o, farb[0]), par=e); mov.append(e)
        def f(t, e=e, sg=sg): u = max(0, t - 34.62); a = 1.90 * (1 - math.exp(-u * 3.4) * (math.cos(u * 3.6) + .94 * math.sin(u * 3.6))) if u > 0 else 0; e.rotation_euler = (0, 0, -sg * a)
        upd.append(f); FT[sg] = e
    for q in (-.5, .5): lampe(en, 34.62, 7.5, (1, .93, .82), pos=(.24, q, hn/2 - .10))
    HN = haufen(520, (.10, .34), (-.80, .80), lambda x, y: .17 * max(0, 1 - (y / .84) ** 2) * min(1, .30 + (x - .06) / .16), 31); print('Münzen Land', len(HN)); qe = []
    for (sd, iy, iz), t_ in zip(QU, QT):
        e = leer((sd * W2, Y(iy), ZZ(iz)), math.pi); e['sd'] = -1; qe.append((e, MW(e), haufen(110, (.075, .40), (-.215, .215), lambda x, y: .10 * max(0, 1 - (y / .26) ** 2) * min(1, .25 + x / .22), 40 + iy + iz))); lampe(e, t_, 3.6, (1, .78, .42)); vmax = 26
    zahl = 0; quel = [[(M, p_, R_) for p_, R_ in sorted(H, key=lambda q: -q[0].z)] for _, M, H in qe]; nl = len(HN)
    for i, (p_, R_) in enumerate(HN):
        t_ = 35.15 + 4.75 * i / nl; qi = i % 6; pool = quel[qi]; k = i // 6
        if k < len(pool) - 8: M, a_, Ra = pool[k]; p0, q0, vor = M @ (a_ + hoch), qr(M, Ra), None
        else: M = quel[qi][0][0]; p0, q0, vor = M @ Vector((.28, .15 * math.sin(i * 1.7), FLOOR + .10)), Quaternion_((1, 0, 0), i * .7), 'weg'
        ob_ = quel[qi][0][0]; oben = qi < 3; flug(t_, .86 if oben else .98, p0, q0, Vector((1.0, 0, 0)), Mn @ (p_ + Vector((0, 0, FN))), qr(Mn, R_), Vector((.80, 0, 0)), 900 + i, .10 if oben else .34, .34, vor)
    for q in range(6):
        nutz = len([i for i in range(nl) if i % 6 == q]); [muenze(M @ (a_ + hoch), (M.to_3x3() @ Ra).to_euler()) for M, a_, Ra in quel[q][max(0, min(nutz, len(quel[q]) - 8)):]]
    # ==== 10 VERGESSENES GOLD: Staub, Spinnweben ====
    e14 = st('gold'); M14 = MW(e14)
    for p_, R_ in haufen(460, (.075, .47), (-.222, .222), lambda x, y: .20 * max(0, 1 - ((y + .02) / .25) ** 2) * min(1, .25 + x / .26), 11): muenze(M14 @ (p_ + hoch), (M14.to_3x3() @ R_).to_euler())
    lampe(e14, 42.05, 2.2, (1, .80, .45)); g2 = bpy.data.lights.new('g2', 'POINT'); g2.color = (1, .70, .28); g2.shadow_soft_size = .10; o = ob('g2', g2, (-.32, 0, .02), par=e14); o.visible_glossy = False; o.visible_camera = False; vals.append((g2, 'energy')); upd.append(lambda t: setattr(g2, 'energy', 8.5 * ss(42.15, 42.8, t) * (1 + .05 * math.sin(t * 5))))
    netz = mat('netz', '#d9dde6', .8); cu = bpy.data.curves.new('sp', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0007; cu.materials.append(netz)
    for (oy, oz, sy) in ((FB/2 - .025, FH/2 - .022, -1), (-FB/2 + .025, FH/2 - .022, 1)):
        an = np.linspace(0, math.pi/2, 6); ln = [.20, .165, .15, .155, .17, .21] if sy < 0 else [.12, .10, .09, .10, .11, .13]; pt = lambda a, l: (.03 + .02 * l, oy + sy * l * math.cos(a), oz - l * math.sin(a), 1)
        for a, l in zip(an, ln): sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (.03, oy, oz, 1); sp.points[1].co = pt(a, l)
        for k in (.25, .42, .58, .74, .90):
            sp = cu.splines.new('POLY'); P_ = []
            for i in range(5): P_ += [pt(lerp(an[i], an[i+1], u_), k * lerp(ln[i], ln[i+1], u_) * (1 - .10 * math.sin(math.pi * u_))) for u_ in (0, .25, .5, .75)]
            P_.append(pt(an[5], k * ln[5])); sp.points.add(len(P_) - 1); [setattr(p, 'co', c) for p, c in zip(sp.points, P_)]
    ob('spinne', cu, par=e14); ssm = mat('staubk', '#fff2d8', .9, emit=.5); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); kk = bpy.context.object; SK = kk.data; SK.materials.append(ssm); bpy.data.objects.remove(kk)
    for q in range(70):                                     # schwebender Staub vor dem Fach
        rr = np.random.RandomState(700 + q); o = ob('sk', SK); o.scale = (rr.uniform(.0009, .0022),) * 3; p0 = Vector((-W2 + rr.uniform(-.1, .95), Y(49) + rr.uniform(-.55, .55), 1.40 + rr.uniform(-.30, .42))); mov.append(o); a1, a2, a3 = rr.uniform(0, 6, 3)
        def f(t, o=o, p0=p0, a1=a1, a2=a2, a3=a3): o.location = p0 + Vector((.05 * math.sin(.7 * t + a1), .06 * math.sin(.5 * t + a2), .05 * math.sin(.6 * t + a3) - .03 * (t - 45))) if 41 < t < 50 else p0 + HID
        upd.append(f)
    for q, ((sd, iy, iz), (t_, _, _)) in enumerate(NG.items()):
        e = leer((sd * W2, Y(iy), ZZ(iz)), math.pi); e['sd'] = sd; M = MW(e)
        for p_, R_ in haufen(150, (.075, .40), (-.215, .215), lambda x, y: .125 * max(0, 1 - (y / .26) ** 2) * min(1, .25 + x / .22), 60 + q): muenze(M @ (p_ + hoch), (M.to_3x3() @ R_).to_euler())
        ob('spinne', cu, par=e); aus_ = 46.75 + .22 * q; lampe(e, t_, 4.2, (1, .76, .38), fkt=lambda t, aus_=aus_: 1 - .97 * ss(aus_, aus_ + .30, t))
    im = Image.new('RGB', (520, 700), (252, 248, 236)); d_ = ImageDraw.Draw(im); d_.text((260, 110), 'Testament', font=font(F8, 86), fill=(24, 66, 50), anchor='mm'); d_.line([(90, 175), (430, 175)], fill=(200, 160, 70), width=6); [d_.rounded_rectangle([70, 235 + 50*q, 450 - (q * 71) % 130, 249 + 50*q], 7, fill=(190, 190, 186)) for q in range(6)]; d_.line([(90 + 2.6 * q, 610 + 20 * math.sin(q * .22) * math.exp(-((q - 40) / 30) ** 2) - 6 * math.sin(q * .5)) for q in range(80)], fill=(30, 60, 170), width=6); TE = blatt('testa', .235, .316, imat('testament', im, .7, .12), .006)
    for (sd, iy, iz), (t_, _, _) in WE.items():
        e = leer((sd * W2, Y(iy), ZZ(iz)), math.pi); e['sd'] = sd
        if TESTA(iy, iz): v_ = leer((.17, 0, FLOOR + .168), par=e); v_.rotation_euler = (0, .10, 0); ob('tb', TE, par=v_)
        lampe(e, t_, 4.6 if TESTA(iy, iz) else 1.1, (1, .88, .66) if TESTA(iy, iz) else (.60, .76, 1))
    # ---- Raumlicht, Kamera ----
    wn, bgn = world(None, .30, color='#f4f5ea'); vals.append((bgn.inputs[1], 'default_value')); cam = camera(23, 1.6)
    AUS = {k: .05 + .97 * ((11 - k) / 10) ** .92 for k in range(1, 12)}; AN = lambda k: 2.72 + .055 * k       # Lampen erlöschen von hinten nach vorn, gehen später wieder an
    def pose(t):
        for (e, rz, wi, t0, _) in TS:
            u = max(0., t - t0); a = wi * (1 - math.exp(-u * 4.6) * (math.cos(u * 5.2) + .885 * math.sin(u * 5.2))) if u > 0 else 0.; e.rotation_euler = (0, 0, rz + (a if abs(a) < 2.96 else math.copysign(2.96, a)))
        for (k, em, L, U) in LAMP:
            i = 1. if t < 0 or t >= T - .5 else 1 - ss(AUS[k] - .03, AUS[k] + .03, t) + ss(AN(k), AN(k) + .22, t) * (1 + .25 * math.exp(-((t - AN(k) - .2) / .06) ** 2)); i = max(i, .085 * (1 - ss(1.22, 1.45, t))) if k in (2, 3) and t > 0 else i; em.default_value = 6 * i + .02; L.energy = 37 * i; U.energy = 4.6 * i
        dun_ = ss(.10, 1.05, t) * (1 - ss(2.75, 3.35, t)) if t >= 0 else 0.; bgn.inputs[1].default_value = .30 - .235 * dun_
        for f in upd: f(t)
        x, y_, z, yaw, pit, fo_d, fs_ = kam(t); d_ = Vector((math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit))); p_ = Vector((x, y_, z)); look(cam, p_, p_ + d_ * 3, 0., p_ + d_ * fo_d); cam.data.dof.aperture_fstop = fs_
    pose.mov = mov + [cam]; pose.vals = vals + [(cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')]; pose.cam = cam; return pose
