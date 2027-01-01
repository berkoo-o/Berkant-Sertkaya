# Stil B „Museum“: Schatten eines Eisbären auf Seide, der Vorhang fällt, dahinter steht ein Kennzeichen (Einheit: Meter)
import sys, json; sys.path.insert(0, '.')
from kzlib import *; import plates
DUR = 5.9; REL = 2.28
def figure(name, d, scale=1.0):
    n = len(d['pos'][0]) // 3; P = [np.array(p).reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1] for p in d['pos']]; F = np.array(d['idx']).reshape(-1, 3)
    me = bpy.data.meshes.new(name); me.from_pydata(P[0].tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.array(d['col']).reshape(-1, 3); c = np.concatenate([c, np.ones((n, 1))], 1); ca.data.foreach_set('color', c.astype(np.float32).ravel())
    o = link(bpy.data.objects.new(name, me)); m = bpy.data.materials.get('fig') or bpy.data.materials.new('fig')
    if not m.use_nodes or not m.node_tree.nodes.get('VC'):
        nt, b = nodes(m); a = nt.nodes.new('ShaderNodeVertexColor'); a.name = 'VC'; a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; b.inputs['Sheen Weight'].default_value = .25
    me.materials.append(m); o.shape_key_add(name='Basis'); K = []
    for i, p in enumerate(P[1:]):
        k = o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', p.ravel()); k.value = 0; K.append(k)
    return o, K
def herringbone():
    """Fischgrätparkett, je Pixel berechnet: Stab 4:1, eigene Tönung, Maserung längs, dunkle Fuge"""
    S, W, n = 1536, 64, 4; r = np.random.RandomState(2); y, x = np.mgrid[0:S, 0:S]; a, b = x // W, y // W; d = (a - b) % (2 * n); hor = d < n; P = S // W
    ida = np.where(hor, a - d, a) % P; idb = np.where(hor, b, b - (2 * n - 1 - d)) % P
    lx = np.where(hor, d * W + x % W, x % W); ly = np.where(hor, y % W, (2 * n - 1 - d) * W + y % W); al, ac = np.where(hor, lx, ly), np.where(hor, ly, lx)
    tone = r.uniform(.72, 1.14, (P, P, 2)); warm = r.uniform(.94, 1.05, (P, P, 2)); h = hor.astype(int); k = tone[ida, idb, h]; w = warm[ida, idb, h]
    g = r.randn(S, S); gh = gaussian_filter(g, (1.0, 30), mode='wrap'); gv = gaussian_filter(g, (30, 1.0), mode='wrap'); gr = np.where(hor, gh / gh.std(), gv / gv.std())
    edge = np.minimum(np.minimum(ac, W - 1 - ac), np.minimum(al, n * W - 1 - al)); f = np.clip((edge + .4) / 2.2, .25, 1)
    c = np.array([.50, .315, .175])[None, None] * (k * f * (1 + .07 * gr))[:, :, None]; c[:, :, 1] *= w; c[:, :, 2] *= w * w; return np.clip(c, 0, 1) ** (1 / 1.35)
def solid_shape(name, poly, w_m, thick, mats, w_mm=310):
    """Bärenform als dicke Platte mit Fase; Bildkoordinaten aus der Lage. Steht in XZ, Vorderseite −Y"""
    k = w_m / w_mm; cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; sp = cu.splines.new('POLY'); sp.points.add(len(poly) - 1)
    for p, (x, y) in zip(sp.points, poly): p.co = (x * k, -y * k, 0, 1)
    sp.use_cyclic_u = True; cu.extrude = thick / 2; cu.bevel_depth = .006; cu.bevel_resolution = 3; cu.offset = -.006
    o = link(bpy.data.objects.new(name, cu)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    ob = link(bpy.data.objects.new(name, me)); me.materials.clear(); [me.materials.append(m) for m in mats]
    for p in me.polygons: p.material_index = 0 if p.normal.z > .9 else 1; p.use_smooth = False
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (v.x / w_m + .5, v.y / (w_m * 160 / 310) + .5)
    ob.rotation_euler = (math.pi / 2, 0, 0); return ob
def framed(name, fn, x, y, z, rotz, w_m, gold):
    im, mk = fn(); im2 = im.resize((im.width // 3, im.height // 3), Image.LANCZOS); a = np.asarray(im2) / 255.; w, h = im.width / PX, im.height / PX; k = w_m / w
    hm = mask_height(np.asarray(mk) / 255., 2.0, .9); al = mat(name + 'a', '#cfd2d6', .3, 1.); o = sheet(name, w, h, 9, hm, [plate_mat(name, a, rough=.3, coat=.3), al], res=2.2, thick=1.2)
    E = link(bpy.data.objects.new(name + 'E', None)); E.location = (x, y, z); E.rotation_euler = (0, 0, rotz)
    o.scale = (k * 100,) * 3; o.rotation_euler = (math.pi/2, 0, 0); o.location = (0, -.045, 0); o.parent = E; H = h * k; m = .16; t = .07
    for s, l in (((w_m + 2*m + 2*t, .07, t), (0, -.035, H/2 + m + t/2)), ((w_m + 2*m + 2*t, .07, t), (0, -.035, -H/2 - m - t/2)), ((t, .07, H + 2*m), (w_m/2 + m + t/2, -.035, 0)), ((t, .07, H + 2*m), (-w_m/2 - m - t/2, -.035, 0))): b = box(name + 'f', s, l, gold, .012); b.parent = E
    b = box(name + 'b', (w_m + 2*m, .02, H + 2*m), (0, -.01, 0), bpy.data.materials['passe'], 0); b.parent = E
    b = cyl(name + 'l', .022, .5, (0, -.26, H/2 + m + t + .16), gold, rot=(0, math.pi/2, 0), bevel=.004); b.parent = E; b = cyl(name + 'r', .009, .26, (0, -.13, H/2 + m + t + .16), gold, rot=(math.pi/2, 0, 0)); b.parent = E
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = .5; l.size_y = .05; l.energy = 14; l.color = (1, .86, .68); lo = link(bpy.data.objects.new(name + 'L', l)); lo.parent = E; lo.location = (0, -.27, H/2 + m + t + .13); lo.rotation_euler = (math.radians(24), 0, 0); lo.visible_camera = False
def build(w, h, spp):
    s = reset(w, h, spp); s.cycles.max_bounces = 7; s.cycles.diffuse_bounces = 4; F = json.load(open(f'{D}/fig.json'))
    wallm = mat('wall', '#1d4a49', .82, bump=.04, bscale=90); cream = mat('cream', '#e9e2d3', .5, bump=.01); mat('passe', '#efe9dc', .8); brass = mat('brass', '#c99a4a', .22, 1.); gold = mat('gold', '#b98a3c', .32, 1., noise=.08, nscale=9)
    stone = mat('stone', '#e5dfd3', .32, 0, coat=.25, noise=.08, nscale=2.2); dark = mat('dk', '#22262a', .5)
    fm = bpy.data.materials.new('floor'); nt, b = nodes(fm); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(herringbone(), 'hb'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.42, .42, .42); mp.inputs['Rotation'].default_value[2] = math.pi/4
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .24; b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .12
    XW, YB, ZH = 3.9, 4.6, 7.4
    box('floor', (14, 26, .2), (0, -4, -.1), fm); box('back', (2*XW, .2, ZH + 2), (0, YB + .1, ZH/2 + 1), wallm)
    for sx in (-1, 1): box('side', (.2, 26, ZH + 2), (sx * (XW + .1), -4, ZH/2 + 1), wallm)
    # Sockelleiste, Lambris, Leisten, Gesims
    def run(z, hh, dd, m, bev=.008):
        box('r', (2*XW, dd, hh), (0, YB - dd/2, z), m, bev)
        for sx in (-1, 1): box('r', (dd, 26, hh), (sx * (XW - dd/2), -4, z), m, bev)
    run(.5, 1.0, .05, cream); run(.09, .18, .09, cream); run(1.03, .07, .11, cream, .02); run(5.55, .16, .16, cream, .03); run(5.75, .22, .34, cream, .05); run(5.93, .14, .52, cream, .04)
    for x in np.arange(-3.2, 3.3, 1.28): box('pn', (1.05, .03, .62), (x, YB - .06, .54), cream, .012)
    # Gewölbte Decke mit Oberlicht
    lm = mat('sky', '#5d93cf', .5, emit=.5); lmb = next(n for n in lm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    for sx in (-1, 1): box('ceil', (2.0, 26, .2), (sx * (XW - .7), -4, 6.75), cream); box('cv', (1.5, 26, .12), (sx * (XW - .5), -4, 6.35), cream, rot=(0, sx * math.radians(38), 0))
    box('skyl', (2*XW - 3.2, 26, .05), (0, -4, 7.35), lm)
    for y in np.arange(-14, 5, 1.05): box('bar', (2*XW - 3.2, .07, .16), (0, y, 7.2), cream, .01)
    for x in (-1.5, -.5, .5, 1.5): box('bar', (.06, 26, .13), (x, -4, 7.2), cream, .01)
    for sx in (-1, 1): box('beam', (.16, 26, .55), (sx * (XW - 1.62), -4, 7.0), cream, .02)
    # Bilderrahmen an der Rückwand und den Seiten
    framed('p7', plates.dubai, -2.1, YB, 3.72, 0, 1.35, gold); framed('bl', plates.newyork, 2.1, YB, 3.72, 0, 1.35, gold)
    for sx, fn in ((-1, plates.bund01), (1, plates.zurich)): framed(f's{sx}', fn, sx * XW, 1.6, 2.6, -sx * math.pi/2, 1.5, gold)
    for sx, fn in ((-1, plates.japan), (1, plates.california)): framed(f't{sx}', fn, sx * XW, -1.4, 2.6, -sx * math.pi/2, 1.5, gold)
    # Podest und Bär
    box('pl0', (4.0, 1.5, .16), (0, .1, .08), stone, .02); box('pl', (3.7, 1.2, .62), (0, .1, .47), stone, .02); box('pl2', (3.86, 1.36, .07), (0, .1, .815), stone, .02)
    im, mk, poly = plates.bear(); a = np.asarray(im) / 255.; bm = plate_mat('bear', a, rough=.27, coat=.45); nt2 = bm.node_tree; bb = next(n for n in nt2.nodes if n.type == 'BSDF_PRINCIPLED')
    ti = nt2.nodes.new('ShaderNodeTexImage'); hh = mask_height(np.asarray(mk) / 255., 1, .9); ti.image = img_to_blender(hh, 'bh', 'Non-Color'); bp = nt2.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = .022; nt2.links.new(ti.outputs[0], bp.inputs['Height']); nt2.links.new(bp.outputs[0], bb.inputs['Normal'])
    WB = 3.35; HB = WB * 160 / 310; ZB = .85 + .10 + HB * 75.5 / 160; bear = solid_shape('bear', poly, WB, .045, [bm, mat('al', '#d5d9de', .25, 1.)]); bear.location = (0, .1, ZB)
    for x in (-88, 28*2): 
        q = cyl('rod', .028, .16, (x * WB / 310 * 1.0, .1, .90), brass, bevel=.004)
    # Vorhangstange
    ZS = 3.62; YC = -.62; ST = link(bpy.data.objects.new('zug', None)); n0 = set(bpy.data.objects); cyl('stange', .026, 4.5, (0, YC, ZS), brass, rot=(0, math.pi/2, 0))
    for sx in (-1, 1): cyl('seil', .008, 3.6, (sx * 2.0, YC, ZS + 1.8), brass, verts=12); bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=(sx * 2.28, YC, ZS), segments=24, ring_count=12); bpy.context.object.data.materials.append(brass)
    for o in set(bpy.data.objects) - n0: o.parent = ST       # Stange wird nach dem Fall an den Seilen aus dem Bild gezogen
    # Seide
    CW, CH, nx, ny = 4.2, 3.28, 130, 100; r = np.random.RandomState(1); X = np.linspace(-CW/2, CW/2, nx); Z = np.linspace(0, -CH, ny); co = np.zeros((ny, nx, 3))
    fold = lambda x: .050 * np.sin(x * 10.5 + .7 * np.sin(x * 2.3)) + .018 * np.sin(x * 23 + 1.3)
    co[:, :, 0] = X; co[:, :, 1] = YC + fold(X); co[:, :, 2] = (ZS - .02) + Z[:, None]; n = nx * ny; idx = np.arange(n).reshape(ny, nx)
    me = bpy.data.meshes.new('seide'); me.from_pydata(co.reshape(-1, 3).tolist(), [], np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4).tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); silk = link(bpy.data.objects.new('seide', me))
    sm = bpy.data.materials.new('seide'); nt3 = sm.node_tree if sm.use_nodes else (setattr(sm, 'use_nodes', True) or sm.node_tree); nt3.nodes.clear(); o3 = nt3.nodes.new('ShaderNodeOutputMaterial'); mx = nt3.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .62
    pr = nt3.nodes.new('ShaderNodeBsdfPrincipled'); pr.inputs['Base Color'].default_value = srgb('#b3121d'); pr.inputs['Roughness'].default_value = .66; pr.inputs['Specular IOR Level'].default_value = .28; pr.inputs['Sheen Weight'].default_value = .5; tr = nt3.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = srgb('#f0392f'); nt3.links.new(pr.outputs[0], mx.inputs[1]); nt3.links.new(tr.outputs[0], mx.inputs[2]); nt3.links.new(mx.outputs[0], o3.inputs[0]); me.materials.append(sm)
    vg = silk.vertex_groups.new(name='pin'); vg.add(idx[0].tolist(), 1, 'REPLACE'); PRE = 24     # Vorlauf in Bildern, damit der Stoff ruhig hängt
    silk.shape_key_add(name='Basis'); frames = []; fr = round(REL * 30) + PRE; T_FALL = math.sqrt(2 * (ZS - .10) / 9.81)
    jit = gaussian_filter(r.randn(nx), 6); jit = jit / np.abs(jit).max(); jz = gaussian_filter(r.randn(nx), 9); jz = jz / np.abs(jz).max()
    for i in range(1, 9):    # obere Kante fällt frei, in der Mitte etwas früher
        u = i / 8; c2 = co.copy(); c2[0, :, 2] = (ZS - .02) - (ZS - .10) * np.clip(u * u + .16 * jz * u * (1 - u) * 4 * .5, 0, 1); c2[0, :, 1] -= (.10 * u + .28 * u * u) + .10 * jit * u; c2[0, :, 0] *= 1 - .10 * u * u; k = silk.shape_key_add(name=f'f{i}'); k.data.foreach_set('co', c2.ravel()); frames.append(k)
    for i, k in enumerate(frames):
        tc_ = fr + (i + 1) / 8 * T_FALL * 30; dt = T_FALL * 30 / 8
        for f, v in ((tc_ - dt, 0), (tc_, 1), (tc_ + dt, 0 if i < 7 else 1)): k.value = v; k.keyframe_insert('value', frame=f)
    for act in [silk.data.shape_keys.animation_data.action]:
        for fc in ([c for l in act.layers for st in l.strips for b_ in st.channelbags for c in b_.fcurves]):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    cm = silk.modifiers.new('cloth', 'CLOTH'); cs = cm.settings; cs.quality = 8; cs.mass = .12; cs.air_damping = 1.2; cs.tension_stiffness = cs.compression_stiffness = 12; cs.shear_stiffness = 4; cs.bending_stiffness = .12; cs.vertex_group_mass = 'pin'; cs.pin_stiffness = 1
    cm.collision_settings.use_self_collision = True; cm.collision_settings.self_distance_min = .008; cm.collision_settings.distance_min = .010; cm.collision_settings.collision_quality = 4
    for nme in ('floor', 'pl0', 'pl', 'pl2'):
        bpy.data.objects[nme].modifiers.new('col', 'COLLISION'); bpy.data.objects[nme].collision.thickness_outer = .01; bpy.data.objects[nme].collision.cloth_friction = 12
    cache = f'{D}/silk.npy'; NF = round(DUR * 30) + 3
    if not os.path.exists(cache):
        cm.point_cache.frame_start = 1; cm.point_cache.frame_end = PRE + NF + 2; s.frame_start = 1; s.frame_end = PRE + NF + 2; out = []; t0 = time.time()
        for f in range(1, PRE + NF + 1):
            s.frame_set(f); e = silk.evaluated_get(bpy.context.evaluated_depsgraph_get()); v = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', v); out.append(v)
        np.save(cache, np.array(out)); print('Stoff', round(time.time() - t0, 1), 's', flush=True)
    SIM = np.load(cache)[PRE - 1:]    # Bild 0 = nach dem Vorlauf
    silk.modifiers.remove(cm); silk.shape_key_clear(); bas = silk.shape_key_add(name='Basis')
    me.vertices.foreach_set('co', SIM[0]); bas.data.foreach_set('co', SIM[0]); SK = []
    f0 = round(REL * 30) - 2
    for f in range(1, len(SIM)):     # jedes Bild ein Shape-Key, linear überblendet (für die Bewegungsunschärfe)
        k = silk.shape_key_add(name=f's{f}'); k.data.foreach_set('co', SIM[f]); k.value = 0
        for ff, v in ((f - 1, 0), (f, 1), (f + 1, 0)): k.value = v; k.keyframe_insert('value', frame=ff)
    for act in [silk.data.shape_keys.animation_data.action]:
        for fc in ([c for l in act.layers for st in l.strips for b_ in st.channelbags for c in b_.fcurves]):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    sub = silk.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 1
    # Besucher
    fa, ka = figure('fa', F['a']); fa.scale = (5,) * 3; fa.location = (-1.55, -3.4, 0); fa.rotation_euler = (0, 0, math.pi - .22); fb, kb = figure('fb', F['b']); fb.location = (1.36, -2.9, 0); fb.rotation_euler = (0, 0, math.pi + .24); fb.scale = (5.2,) * 3
    fw, kw = figure('fw', F['w']); fw.scale = (4.9,) * 3; fw.hide_render = True   # liefe hinter dem Schild durch und verwirrte
    # Licht
    world('hall', .10, rot=.6); area('sky1', (0, -2, 6.9), (0, -2, 0), 3.4, 330, (.80, .90, 1), size_y=10)
    bl = area('back', (0, 3.9, 1.85), (0, -.6, 1.95), .16, 900, (1, .90, .74)); bl.visible_camera = False; bl.visible_glossy = False
    ky = area('key', (-2.4, -4.6, 5.6), (0, 0, 1.8), .9, 0, (1, .95, .87)); ky2 = area('key2', (3.0, -3.2, 5.2), (0, 0, 1.8), .5, 0, (.82, .92, 1)); sky = bpy.data.objects['sky1']
    cam = camera(35, .17)
    def pose(t):
        a_ = s5(REL + .02, REL + .75, t); bl.location = (.60 * math.sin(t * 1.5 - .5), 3.9, 1.72 + .09 * math.sin(t * 5.2)); bl.data.energy = lerp(430, 60, a_); ky.data.energy = 300 * a_; ky2.data.energy = 110 * a_; sky.data.energy = lerp(28, 85, a_); lmb.default_value = lerp(.35, .75, a_)
        lo = ss(REL - .05, REL + .8, t); ka[0].value = .25 + .75 * lo; kb[0].value = .1 + .9 * ss(REL + .1, REL + 1.0, t); fa.rotation_euler[2] = math.pi - .22 + .05 * math.sin(t * .9); fb.rotation_euler[2] = math.pi + .24 - .05 * math.sin(t * .8 + 1)
        # Spaziergängerin hinten: geht ruhig von links nach rechts vor der Rückwand
        v = 1.05; xw = -3.3 + v * t; fw.location = (xw, 3.2, 0); fw.rotation_euler = (0, 0, math.pi/2); ph = (xw / 1.32) % 1 * 16; i = int(ph); u = ph - i
        for j, k in enumerate(kw): k.value = (1 - u) if j + 1 == i else u if j + 1 == i + 1 else 0
        pos = spline([(0, (-.62, -9.75, 1.55)), (REL, (-.36, -8.7, 1.60)), (4.3, (-.10, -7.15, 1.62)), (DUR, (0, -6.6, 1.64))], t); tgt = spline([(0, (0, 0, 2.62)), (REL, (0, 0, 2.55)), (4.3, (0, 0, 2.36)), (DUR, (0, 0, 2.34))], t)
        ST.location = (0, 0, 3.0 * s5(REL + .10, REL + 1.75, t)); look(cam, pos, tgt, 0, (0, .05, 1.8))
    MOV = [bl, fa, fb, fw, ST, cam]
    def keys(f):
        for o in MOV: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion' if o is cam else 'rotation_euler', frame=f)
        for l in (bl, ky, ky2, sky): l.data.keyframe_insert('energy', frame=f)
        lmb.keyframe_insert('default_value', frame=f)
        for k in ka + kb + kw: k.keyframe_insert('value', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
    pose.keys = keys; return pose
