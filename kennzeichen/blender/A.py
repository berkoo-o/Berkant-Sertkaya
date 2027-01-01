# Stil A „Prägewerk“: eine Presse prägt das teuerste Kennzeichen der Welt
import sys; sys.path.insert(0, '.')
from kzlib import *; import plates
DUR = 6.4
def build(w, h, spp):
    s = reset(w, h, spp); random = np.random.RandomState(4)
    steel = brushed('steel', '#a3a8ae', .27); dark = brushed('dark', '#3a3e45', .36, amt=.06)
    chrome = mat('chrome', '#d8dce2', .08, 1.); enamel = mat('enamel', '#17342f', .33, 0., coat=.6, noise=.08, nscale=6, bump=.04, bscale=30)
    rubber = mat('rubber', '#0b0b0d', .38, 0., coat=.25, bump=.03, bscale=80); brass = mat('brass', '#c79a4b', .25, 1.); red = mat('red', '#e01e2b', .35, 0., coat=.5)
    # Tisch und Unterwerkzeug (Oberkante z = 0)
    box('table', (16, 7.4, .5), (0, .6, -1.05), dark, .06); box('die', (4.3, 2.3, .8), (0, 0, -.40), steel, .035)
    for y in (-1.0, 1.0):
        for x in (-1.95, 1.95): cyl('b', .07, .05, (x, y, .012), dark, verts=6, bevel=.008); cyl('w', .1, .02, (x, y, .005), chrome)
    for y in (-1.42, 1.42): box('rail', (16, .16, .22), (0, y, -.69), chrome, .02); box('railb', (16, .34, .12), (0, y, -.79), dark, .02)
    for i in range(9): 
        for y in (-1.42, 1.42): cyl('rb', .05, .04, (-7 + i*1.75, y, -.57), dark, verts=6, bevel=.005)
    # Säulen
    for x in (-1.55, 1.55): cyl('col', .17, 9, (x, 2.2, 3.4), chrome, verts=64); cyl('colf', .34, .22, (x, 2.2, -.70), dark, bevel=.03)
    # Pressenkopf
    H = bpy.data.objects.new('HEAD', None); link(H); parts = []
    parts.append(box('punch', (3.62, 1.82, .28), (0, 0, .14), steel, .03)); parts.append(box('hold', (4.0, 2.2, .22), (0, 0, .39), dark, .03))
    parts.append(box('head', (4.3, 3.7, 1.5), (0, .85, 1.26), enamel, .09, 6)); parts.append(box('stripe', (4.34, .05, .10), (0, -1.0, .72), red, .012))
    parts.append(cyl('piston', .55, 9, (0, .6, 6.4), chrome, verts=96)); parts.append(cyl('pf', .85, .3, (0, .6, 2.1), dark, bevel=.04))
    for x in (-1.55, 1.55): parts.append(cyl('sl', .36, 1.9, (x, 2.2, 1.3), dark, bevel=.04))
    for x in (-1.9, 1.9):
        for z in (.92, 1.72): parts.append(cyl('hb', .10, .10, (x, -1.03, z), chrome, rot=(math.pi/2, 0, 0), verts=6, bevel=.012))
    for p in parts: p.parent = H
    # Schild: glatt und geprägt
    im, mk = plates.dubai(); col = np.asarray(im)/255.; m = np.asarray(mk)/255.; white = np.ones_like(col) * np.array(hexrgb('#f5f4ef'))/255
    pm = plate_mat('front', white, rough=.30, coat=.4, ink_arr=m, sparkle=.03); al = mat('alu', '#cfd2d6', .28, 1.)
    # DUBAI-Schriftzug wird mitgeprägt; Blech 1,0 mm
    hm = mask_height(m, 1.7, .8); P = bpy.data.objects.new('PLATE', None); link(P)
    flat = sheet('flat', 340, 160, 10, None, [pm, al], res=8, thick=1.2); emb = sheet('emb', 340, 160, 10, hm, [pm, al], res=.62, thick=1.2)
    for o in (flat, emb): o.parent = P
    # Farbwalze auf Schienen
    R = bpy.data.objects.new('ROLL', None); link(R); rr = .42; dr = cyl('drum', rr, 1.86, (0, 0, 0), rubber, rot=(math.pi/2, 0, 0), verts=128, bevel=.02); dr.parent = R
    ax = cyl('axle', .09, 2.9, (0, 0, 0), chrome, rot=(math.pi/2, 0, 0)); ax.parent = R
    for y in (-1.22, 1.22):
        c = box('cheek', (.40, .12, 1.42), (0, y, -.18), enamel, .04); c.parent = R; q = cyl('cap', .17, .06, (0, y + math.copysign(.08, y), 0), chrome, rot=(math.pi/2, 0, 0), bevel=.012); q.parent = R
        f = box('foot', (.9, .30, .16), (0, y + math.copysign(.18, y), -.90), dark, .03); f.parent = R
    b = box('bridge', (.40, 2.56, .14), (0, 0, .60), enamel, .04); b.parent = R; lab = box('lab', (.42, .7, .05), (0, 0, .67), red, .015); lab.parent = R
    # Markierung an der Walze, damit man die Drehung sieht
    # Hintergrund: dunkle Halle mit weiteren Maschinen und Lampen, unscharf
    wall = mat('wall', '#1b2127', .7); box('wall', (60, .3, 30), (0, 20, 8), wall); box('floor', (60, 30, .2), (0, 10, -4.2), mat('fl', '#15181c', .25, 0, noise=.1, nscale=.6))
    for x, y, hh in ((-6.2, 11, 5.2), (5.6, 12.5, 6.0), (-1.4, 16, 5.6), (10, 15, 6.6), (-11, 16, 6.2)):
        box('m', (2.6, 2.2, hh), (x, y, -4.1 + hh/2), enamel, .08); box('mh', (3.1, 2.6, 1.5), (x, y, -4.1 + hh + 1.4), enamel, .1)
        for k in (-1, 1): cyl('mc', .16, 2.4, (x + k*1.1, y, -4.1 + hh + .5), chrome, verts=32)
        box('ml', (1.5, .05, .14), (x, y - 1.33, -4.1 + hh + 1.2), mat('mle%d' % len(bpy.data.materials), '#ff9a4d', .5, emit=16), .01)
    for i in range(7):   # Hallenleuchten
        for y in (9, 14, 19): box('lamp', (.16, 2.4, .08), (-12 + i*4, y, 7.6 + .3*(i % 2)), mat('lm%d' % len(bpy.data.materials), '#ffd2a1' if (i + y) % 3 else '#bfe0ff', .5, emit=11), .02)
    for i in range(26):
        c = ['#ffb45e', '#ff8a4a', '#ffcf94', '#7fc8ff'][random.randint(4)]
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(.05, .10), location=(random.uniform(-10, 10), random.uniform(9, 19), random.uniform(-2.5, 6.5)), segments=16, ring_count=8); bpy.context.object.data.materials.append(mat('em%d' % i, c, .5, emit=random.uniform(30, 80)))
    # Licht
    nt, bg = world('workshop', .16, rot=1.2)
    ky = area('key', (4.7, 1.6, .75), (.0, -.1, 0), .28, 300, (1, .86, .70), size_y=2.2)      # streift flach über die Prägung
    so = area('soft', (-1.0, -5.4, 5.0), (0, 0, .4), 2.6, 95, (1, .95, .88), size_y=1.6); area('rim', (-4.6, 3.6, 2.4), (0, .4, .6), .6, 260, (.62, .80, 1), size_y=3.4)
    area('fill', (3.8, -5.2, 1.0), (0, 0, .5), 2.2, 30, (.75, .86, 1)); area('hall', (0, 9, 9), (0, 14, -3), 14, 500, (1, .80, .60), size_y=5)
    sw = area('sweep', (-3, -3.2, 1.6), (0, 0, .3), .30, 0, (1, .97, .92), size_y=2.6)
    cam = camera(35, .30)
    HIT, UP0, UP1, R0, R1 = .15, .22, .74, .46, 3.10; X0, X1 = -3.9, 4.3; ink = pm.node_tree.nodes['INK']; top = .012 + .017
    def pose(t):
        hz = 1.05 * (1 - (cl(t / HIT)) ** 2) if t < HIT else 2.9 * s5(UP0, UP1, t) + 3.4 * s5(2.2, 3.9, t)
        H.location.z = top - .004 + hz
        flat.hide_render = t >= HIT; emb.hide_render = t < HIT
        k = lerp(X0, X1, 1 - (1 - cl((t - R0) / (R1 - R0))) ** 1.5); R.location = (k, 0, top + rr + .001); dr.rotation_euler = (math.pi/2, (k - X0)/rr, 0); vis = R0 - .3 < t < R1 + .3
        for c in R.children: c.hide_render = not vis
        # Farbe endet genau an der Berührungslinie der Walze
        u = k / 3.4 + .5; ink.inputs['From Min'].default_value = u - .002; ink.inputs['From Max'].default_value = u + .002
        # Schild hebt ab und dreht sich zur Kamera
        g = s5(2.45, 3.75, t); fl = .035 * math.sin((t - 3.5) * 1.5) * ss(3.5, 4.4, t)
        P.location = (0, -1.55 * g, .012 + 1.35 * ss(2.45, 3.65, t) + fl); P.rotation_euler = (math.radians(78) * g + .02 * fl, 0, 0)
        # Kamera: tief und nah am Schild, dann Fahrt zur Mitte
        shake = (math.exp(-(t - HIT) * 9) * math.sin((t - HIT) * 70) * .028) if t > HIT else 0
        pos = spline([(0, (1.70, -4.9, 2.05)), (.8, (1.30, -4.75, 2.45)), (1.9, (.35, -4.7, 2.95)), (2.75, (0, -7.0, 3.0)), (3.95, (0, -8.6, 1.95)), (DUR, (0, -8.78, 1.88))], t)
        tgt = spline([(0, (.05, 0, .60)), (.8, (.05, 0, .32)), (1.9, (.02, 0, .24)), (2.75, (0, -.5, .85)), (3.95, (0, -1.55, 1.95)), (DUR, (0, -1.55, 1.93))], t)
        foc = spline([(0, (.4, -.8, .05)), (1.9, (.1, -.35, .02)), (2.75, (0, -.9, .6)), (3.95, (0, -1.60, 1.4)), (DUR, (0, -1.60, 1.4))], t)
        look(cam, pos + Vector((0, 0, shake)), tgt + Vector((0, 0, shake * .6)), 0, foc)
        rel = ss(.15, .35, t) * (1 - ss(1.3, 2.0, t)); ky.data.energy = 300 + 190 * rel; so.data.energy = lerp(62, 108, ss(1.9, 3.7, t)) * (1 - .55 * rel); sk = ss(4.1, 5.5, t); sw.data.energy = 52 * ss(4.0, 4.4, t) * (1 - ss(5.5, 6.0, t)); sw.location = (lerp(-3.6, 3.6, sk), -4.6, 2.6); sw.rotation_euler = (Vector((lerp(-1.6, 1.6, sk), -1.55, 1.4)) - Vector(sw.location)).to_track_quat('-Z', 'Y').to_euler()
    MOV = [H, R, dr, P, cam, sw]; pose.keys = lambda f: ([o.keyframe_insert('location', frame=f) for o in MOV], [o.keyframe_insert('rotation_quaternion' if o is cam else 'rotation_euler', frame=f) for o in MOV], cam.data.dof.keyframe_insert('focus_distance', frame=f), sw.data.keyframe_insert('energy', frame=f), so.data.keyframe_insert('energy', frame=f), ky.data.keyframe_insert('energy', frame=f), [ink.inputs[k].keyframe_insert('default_value', frame=f) for k in ('From Min', 'From Max')], [o.keyframe_insert('hide_render', frame=f) for o in [flat, emb] + list(R.children)])
    return pose
