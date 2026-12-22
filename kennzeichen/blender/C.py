# Stil C „Domino“: bunte Pop-Welt, Kennzeichen als Dominosteine, echte Physik (Einheit: 100 mm)
import sys; sys.path.insert(0, '.')
from kzlib import *; import plates
DUR = 6.4; SLOW = 1.0
BW, BH, BD = 3.4, 1.9, .42      # Stein: Breite, Höhe, Tiefe
def path(s):
    """S-Kurve; s = Bogenlänge → (x, y, Richtung)"""
    return P_X(s), P_Y(s), P_A(s)
_y = np.linspace(-40, 60, 6000); _q = np.where(_y < 10.47, _y, np.where(_y < 18, 10.47, _y - 7.53)); _g = np.gradient(1.6 * np.sin(_y * .150) * (1 / (1 + np.exp(-(_y - 1.5) * .9))), _y)
_g = gaussian_filter(np.interp(_q, _y, _g), 40); _x = np.concatenate([[0], np.cumsum((_g[1:] + _g[:-1]) / 2 * np.diff(_y))]); _x -= np.interp(0, _y, _x)      # flache S-Kurve; die letzten zwei Steine stehen auf gerader Strecke und damit parallel
_s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_x), np.diff(_y)))]); _s -= np.interp(0, _y, _s); _a = np.arctan2(np.gradient(_x), np.gradient(_y))
P_X = lambda s: float(np.interp(s, _s, _x)); P_Y = lambda s: float(np.interp(s, _s, _y)); P_A = lambda s: float(np.interp(s, _s, _a))
ORDER = [('dubai', '#ff4d2e'), ('japan', '#ffc21a'), ('zurich', '#3f6bff'), ('bear', '#ff6fb0'), ('bundeswehr', '#19b89c'), ('california', '#ffb000'), ('bund01', '#8a4dff'), ('newyork', '#ff4d2e')]
LASTGAP = 1.60
GAP = 1.95
def build(w, h, spp):
    s = reset(w, h, spp); r = np.random.RandomState(3)
    # Boden: endlose Fläche in Koralle/Türkis, Straße als Band
    ground = mat('ground', '#22b8b0', .62, coat=.1); road = mat('road', '#ff8a5c', .55, coat=.15); white = mat('white', '#fff6e6', .5, coat=.2); box('ground', (160, 160, .4), (0, 30, -.2), ground)
    def ribbon(name, half0, half1, z, m, a=-5.0, b=46, dash=None):
        S = np.arange(a, b, .25); v = []; f = []
        if dash:
            for q in np.arange(a, b, dash[0] + dash[1]):
                n0 = len(v); 
                for k in np.linspace(q, q + dash[0], 6): x, y, an = path(k); v += [(x + half0*math.cos(an), y - half0*math.sin(an), z), (x + half1*math.cos(an), y - half1*math.sin(an), z)]
                f += [(n0+2*i+1, n0+2*i, n0+2*i+2, n0+2*i+3)[::-1] for i in range(5)]
        else:
            for k in S: x, y, an = path(k); v += [(x + half0*math.cos(an), y - half0*math.sin(an), z), (x + half1*math.cos(an), y - half1*math.sin(an), z)]
            f = [(2*i+1, 2*i, 2*i+2, 2*i+3)[::-1] for i in range(len(S) - 1)]
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .02; return o
    ribbon('road', -2.55, 2.55, .012, road); ribbon('kl', -2.42, -2.28, .020, white); ribbon('kr', 2.28, 2.42, .020, white); ribbon('mid', -.07, .07, .020, white, dash=(1.1, 1.1))
    # Steine
    B = []; cols = {}
    for i, (nm, c) in enumerate(ORDER):
        last = i == len(ORDER) - 1; k = 1.0 if not last else 1.12
        im, mk = plates.ALL[nm](); wmm, hmm = im.width / PX, im.height / PX; m = cols.setdefault(c, mat('c' + c, c, .34, 0, coat=.4))
        b = box(f'B{i}', (BW * k, BD * (1 if not last else 1.9), BH * k), (0, 0, 0), m, .09, 5)
        f = (BW * k - .26) / wmm * 100; f = min(f, (BH * k - .26) / hmm * 100); q = 2; a = np.asarray(im.resize((im.width // q, im.height // q), Image.LANCZOS)) / 255.
        pm = bpy.data.materials.get('pl_' + nm) or plate_mat('pl_' + nm, a, rough=.46, coat=.12)
        if nm == 'japan' and not pm.get('glow'):    # Leuchtschild: grüne Zeichen glimmen
            pm['glow'] = 1; nt = pm.node_tree; bb = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img_to_blender(np.asarray(mk.resize((mk.width // q, mk.height // q))) / 255., 'jm', 'Non-Color'); mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 1.1; nt.links.new(ti.outputs[0], mm.inputs[0]); nt.links.new(mm.outputs[0], bb.inputs['Emission Strength']); bb.inputs['Emission Color'].default_value = srgb('#19d36b')
        p = sheet(f'P{i}', wmm, hmm, 9, mask_height(np.asarray(mk) / 255., 2.0, .8), [pm, bpy.data.materials.get('al') or mat('al', '#d5d9de', .25, 1.)], res=1.6, thick=1.6)
        p.scale = (f,) * 3; p.rotation_euler = (math.pi/2, 0, 0); p.location = (0, -BD * (1 if not last else 1.9) / 2 - .018 * f, 0); p.parent = b; B.append(b)
        x, y, an = path(i * GAP + (LASTGAP if last else 0)); b.location = (x, y, BH * k / 2 + .031); b.rotation_euler = (0, 0, -an)
    # Spielzeugauto (stößt den ersten Stein an)
    car = link(bpy.data.objects.new('car', None)); red = mat('carred', '#e01e2b', .22, 0, coat=1.); glass = mat('glass', '#16324a', .08, 0, coat=1.); tyre = mat('tyre', '#1a1b1f', .6); hub = mat('hub', '#f3efe6', .3, 0, coat=.5); lampm = mat('lampm', '#fff3c4', .3, emit=2.5)
    def cb(sz, lo, m, bv): o = box('car', sz, lo, m, bv, 6); o.parent = car; return o
    cb((1.5, 2.7, .52), (0, 0, .58), red, .17); cb((1.22, 1.35, .56), (0, -.12, 1.02), red, .2); cb((1.02, 1.42, .34), (0, -.12, 1.03), glass, .08); cb((1.27, .98, .32), (0, -.12, 1.03), glass, .08); cb((1.56, .16, .2), (0, 1.33, .44), hub, .07); cb((1.56, .16, .2), (0, -1.33, .44), hub, .07)
    WH = []
    for x in (-.72, .72):
        for y in (-.82, .84):
            t = cyl('tyre', .31, .26, (x, y, .32), tyre, rot=(0, math.pi/2, 0), bevel=.06); t.parent = car; t.rotation_mode = 'ZYX'; u = cyl('hub', .16, .28, (x, y, .32), hub, rot=(0, math.pi/2, 0), bevel=.03); u.parent = car; WH += [t]
    for x in (-.5, .5): q = cyl('li', .12, .06, (x, 1.36, .66), lampm, rot=(math.pi/2, 0, 0), bevel=.02); q.parent = car; q = cyl('rl', .10, .05, (x, -1.36, .66), mat('rl%f' % x, '#ff3030', .3, emit=1.2), rot=(math.pi/2, 0, 0), bevel=.02); q.parent = car
    # Umgebung: Bäume, Kegel, Hügel, Wolken
    greens = [mat(f'g{i}', c, .6, coat=.1) for i, c in enumerate(('#12806f', '#ffd54a', '#ff6f91', '#0f9d8a'))]; trunk = mat('trunk', '#7a4a2c', .6); cone = mat('cone', '#ff5a1f', .45, coat=.3)
    def sphere(rad, loc, m, sc=(1, 1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rad, location=loc, segments=40, ring_count=24); o = bpy.context.object; o.scale = sc; o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
    for i in range(46):
        q = r.uniform(-7, 34); sd = r.choice([-1, 1]); off = r.uniform(3.7, 12); x, y, an = path(q); x += sd * off * math.cos(an); y -= sd * off * math.sin(an); hgt = r.uniform(.8, 2.1); g = greens[r.randint(4)]
        cyl('trunk', .11, hgt, (x, y, hgt / 2), trunk, verts=20)
        if r.rand() < .55: sphere(r.uniform(.55, .95), (x, y, hgt + .5), g)
        else:
            bpy.ops.mesh.primitive_cone_add(radius1=r.uniform(.6, .85), depth=r.uniform(1.6, 2.4), location=(x, y, hgt + .9), vertices=48); o = bpy.context.object; o.data.materials.append(g); [setattr(p, 'use_smooth', len(p.vertices) < 5) for p in o.data.polygons]
    for i in range(12):
        q = -4 + i * 2.05; sd = 1 if i % 2 else -1; x, y, an = path(q); x += sd * 2.95 * math.cos(an); y -= sd * 2.95 * math.sin(an)
        bpy.ops.mesh.primitive_cone_add(radius1=.23, radius2=.05, depth=.72, location=(x, y, .42), vertices=40); o = bpy.context.object; o.data.materials.append(cone); [setattr(p, 'use_smooth', len(p.vertices) < 5) for p in o.data.polygons]
        box('cf', (.56, .56, .07), (x, y, .05), cone, .03); cyl('cs', .155, .13, (x, y, .47), white, verts=40)
    for i in range(16): a = r.uniform(-1.25, 1.25); d = r.uniform(34, 52); sphere(r.uniform(5, 10), (d * math.sin(a), 6 + d * math.cos(a), -2.2), greens[0] if i % 3 else greens[3], (1, 1, .62))
    for i in range(9):
        cx, cy, cz = r.uniform(-20, 20), r.uniform(30, 46), r.uniform(9, 17)
        for k in range(5): sphere(r.uniform(.9, 1.7), (cx + (k - 2) * 1.25, cy, cz + r.uniform(-.2, .5)), white, (1, .8, .8))
    # Physik
    cache = f'{D}/domino.npy'; HITS = .40; vcar = 7.5; x0, y0, a0 = path(0); yfront = y0 - BD / 2
    def car_y(t):   # rollt an, trifft bei HITS, bremst dahinter
        d = t - HITS; e = yfront - 1.42
        return e + (vcar * d if d < 0 else 1.5 * (1 - math.exp(-d * vcar / 1.5)))
    NF = round(DUR * 30) + 3
    if not os.path.exists(cache):
        bpy.ops.rigidbody.world_add(); rw = s.rigidbody_world; rw.substeps_per_frame = 24; rw.solver_iterations = 60; s.gravity = (0, 0, -34)     # 1 Einheit = 10 cm; etwas gebremst gegenüber 98 für ein lesbares Tempo
        rw.point_cache.frame_start = 0; rw.point_cache.frame_end = NF; col = bpy.data.collections.new('rb'); s.collection.children.link(col); rw.collection = col
        def rb(o, typ, shape, mass=1., fr=.55, kin=False): col.objects.link(o); q = o.rigid_body; q.type = typ; q.collision_shape = shape; q.mass = mass; q.friction = fr; q.restitution = .05; q.kinematic = kin; q.use_margin = True; q.collision_margin = .004; q.linear_damping = .04; q.angular_damping = .05; return q
        gb = box('gb', (80, 120, 1), (0, 30, .031 - .5), white); rb(gb, 'PASSIVE', 'BOX', fr=.9)
        for i, b in enumerate(B): rb(b, 'ACTIVE', 'BOX', 1.0 if i < len(B) - 1 else 9.0, .5 if i < len(B) - 1 else 1.0)
        push = box('push', (1.3, .3, .4), (x0, car_y(0) + 1.27, .75), red); rb(push, 'PASSIVE', 'BOX', kin=True)
        for f in range(0, NF + 1): push.location = (x0, car_y(f / 30) + 1.27, .75); push.keyframe_insert('location', frame=f)
        out = []
        for f in range(0, NF + 1): s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); out.append([sum((list(r_) for r_ in b.evaluated_get(dg).matrix_world), []) for b in B])
        np.save(cache, np.array(out)); bpy.ops.rigidbody.world_remove(); [bpy.data.objects.remove(o) for o in (gb, push)]
    SIM = np.load(cache); QS = [[Matrix(np.array(m).reshape(4, 4).tolist()) for m in fr] for fr in SIM]
    for i in range(len(B)):      # Quaternionen ohne Vorzeichensprung
        pass
    # Zeitpunkt, an dem jeder Stein kippt (> 12°)
    up = np.array([[abs(math.degrees(math.acos(max(-1, min(1, m[2][2]))))) for m in fr] for fr in QS]); fall = [int(np.argmax(up[:, i] > 12)) if (up[:, i] > 12).any() else None for i in range(len(B))]; print('kippt bei Bild', fall, 'letzter Neigung', round(up[-1, -1], 1), flush=True)
    # Strafzettel: orange Zettel segeln herab (nur vor und neben dem letzten Schild)
    ti = Image.new('RGB', (300, 460), (255, 152, 34)); d = ImageDraw.Draw(ti); d.rectangle([0, 0, 300, 86], fill=(24, 26, 32)); f1 = ImageFont.truetype(f'{D}/font_IT800.ttf', 40); d.text((150, 43), 'STRAFZETTEL', font=ImageFont.truetype(f'{D}/font_IT800.ttf', 38), fill=(255, 255, 255), anchor='mm'); d.text((150, 175), '$', font=ImageFont.truetype(f'{D}/font_IT800.ttf', 120), fill=(24, 26, 32), anchor='mm')
    for q in range(5): d.rectangle([34, 270 + q*34, 266 - (q % 3)*44, 282 + q*34], fill=(120, 62, 8))
    tm = bpy.data.materials.new('zettel'); nt, bb = nodes(tm); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img_to_blender(np.asarray(ti) / 255., 'zt'); nt.links.new(tx.outputs[0], bb.inputs['Base Color']); bb.inputs['Roughness'].default_value = .6
    # Zettel fallen nur hinter dem Schild (das Wort bleibt frei), halten Abstand voneinander und bleiben am Boden flach liegen
    ZT = []; end = len(B) - 1; lx, ly, la = path(end * GAP + LASTGAP); rz = np.random.RandomState(11); ca, sa = math.cos(la), math.sin(la); TG = np.arange(2.0, DUR + .2, .05)
    def zpos(z, t):
        o, sx, dp, t0, v, ph, om, am = z; a = t - t0; h = 7.9 - v * a; aa = min(max(a, -2), (7.9 - .05) / v); return sx + .25 * am * math.sin(om[0] * aa * 2 + ph[0]), dp + .4 * am * math.sin(om[1] * aa * 2 + ph[1]), max(h, .05), aa
    TR = []
    for i in range(46):
        n = 7; v = []; zw, zh = .46, .70; cu = rz.uniform(.05, .14) * rz.choice([-1, 1])
        for a in range(n):
            for b_ in range(2): v.append(((b_ - .5) * zw, (a/(n-1) - .5) * zh, cu * math.sin(a/(n-1) * math.pi)))
        fc = [(2*a, 2*a+1, 2*a+3, 2*a+2) for a in range(n-1)]; me = bpy.data.meshes.new('z'); me.from_pydata(v, [], fc); uv = me.uv_layers.new(name='UVMap')
        for l in me.loops: q = l.vertex_index; uv.data[l.index].uv = (q % 2, (q // 2)/(n-1))
        me.polygons.foreach_set('use_smooth', np.ones(n-1, bool)); me.materials.append(tm); o = link(bpy.data.objects.new('z', me)); best = None
        for k in range(160):
            z = (o, rz.uniform(-3.4, 3.4), rz.uniform(1.0, 3.6), 2.15 + 3.75 * (i + rz.rand()) / 46, rz.uniform(2.3, 3.4), rz.uniform(0, 6.28, 4), rz.uniform(.8, 1.7, 3), rz.uniform(.2, .5)); tr = np.array([zpos(z, t)[:3] for t in TG]); m = min([float(np.linalg.norm(tr - u, axis=1).min()) for u in TR] or [9])
            if best is None or m > best[0]: best = (m, z, tr)
            if m > .95: break
        ZT.append(best[1]); TR.append(best[2])
    print('Zettel, kleinster Abstand', round(min(float(np.linalg.norm(TR[a] - TR[b], axis=1).min()) for a in range(46) for b in range(a)), 2), flush=True)
    def tickets(t):
        for z in ZT:
            o, sx, dp, t0, v, ph, om, am = z; X, Y, h, aa = zpos(z, t); fl = cl((h - .05) / .9)
            o.location = (lx + X*ca + Y*sa, ly - X*sa + Y*ca, h); o.rotation_euler = ((.9 + .8 * math.sin(om[1] * aa * 2.2 + ph[2])) * fl, .7 * math.sin(om[2] * aa * 2 + ph[3]) * fl, ph[0] + aa * om[0] * .6)
    # Licht: harte Sonne, blauer Himmel
    world(None, .95, color='#7cc8ff'); su = bpy.data.lights.new('sun', 'SUN'); su.energy = 3.6; su.angle = math.radians(1.2); su.color = (1, .93, .80); so = link(bpy.data.objects.new('sun', su)); so.rotation_euler = (math.radians(48), math.radians(8), math.radians(-38))
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; s.view_settings.exposure = .08; area('fr', (0, -8, 7), (0, 4, 1), 6, 90, (1, .96, .92))
    cam = camera(29.5, .24); prev = [None] * len(B)
    fl = [f for f in fall if f is not None]; tw = [(f / 30, i * GAP) for i, f in enumerate(fall) if f is not None]
    def wave(t):   # Ort der Kippwelle entlang der Bahn, geglättet
        return float(np.interp(t, [a for a, _ in tw], [b_ for _, b_ in tw]))
    ts = np.linspace(-1, DUR + 1.5, 900); wv = gaussian_filter(np.array([wave(t) for t in ts]), 38, mode='nearest')
    def pose(t):
        f = cl(t * 30, 0, len(QS) - 1); i0 = int(f)
        for i, b in enumerate(B):
            m = QS[i0][i]; b.rotation_mode = 'QUATERNION'; q = m.to_quaternion()
            if prev[i] is not None and prev[i].dot(q) < 0: q.negate()
            prev[i] = q; b.location = m.translation; b.rotation_quaternion = q
        yc = car_y(t); car.location = (x0, yc, .02); car.rotation_euler = (0, 0, 0)
        for t_ in WH: t_.rotation_euler = (-(yc) / .31, math.pi/2, 0)
        tickets(t); q = float(np.interp(t, ts, wv)); end = len(B) - 1; k = s5(1.9, 4.3, t); w0 = 1 - ss(.1, 1.25, t); sc = q - 3.6 - .75 * ss(.7, 1.7, t); x, y, an = path(sc); xt, yt, at = path(q + 1.5)
        lx, ly, la = path(end * GAP + LASTGAP); FZ = Vector((*path((end - 1) * GAP - .3)[:2], .45))
        p0 = Vector((x * .8 - .2 * w0, y - 1.4 - .8 * w0 + .6 * ss(0, 1.2, t), 3.9)); xq, yq, _ = path(q + .1); xa = p0.x + (xq - p0.x) * (yt - p0.y) / max(1., yq - p0.y); t0 = Vector((lerp(xt * .92, xa, .8 * ss(.2, 1.1, t)) - .2 * w0, yt, .75 + .25 * w0)); d = Vector((-math.sin(-la), math.cos(-la), 0)); p1 = Vector((lx, ly, 0)) - d * lerp(6.85, 6.6, ss(3.6, DUR, t)) + Vector((0, 0, 3.1)); t1 = Vector((lx, ly, 2.0))
        look(cam, p0.lerp(p1, k), t0.lerp(t1, k), 0, Vector((xt, yt, .9)).lerp(FZ, ss(2.2, 2.9, t)).lerp(Vector((lx, ly, 1.1)) - d * .5, s5(4.32, 4.82, t)))   # Schärfe springt erst mit „das hier“ auf BLANK
    MOV = B + [car, cam]
    def keys(f):
        for o in MOV: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
        for o in WH + [z[0] for z in ZT]: o.keyframe_insert('rotation_euler', frame=f)
        for z in ZT: z[0].keyframe_insert('location', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
    pose.keys = keys; pose.env = dict(locals()); return pose
