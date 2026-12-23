# Bausteine für die Stiltests „Symbole auf Verpackungen“: Symbole als Flächen (2D und 3D), Etiketten, Packungen. 1 Einheit = 10 cm.
from kzlib import *
import bmesh
R = '#E01E2B'
OP, IT8, IT6, P5, P6, BC, PAC = 'font_Overpass.ttf', 'font_IT800.ttf', 'font_IT600.ttf', 'font_Pop500.ttf', 'font_Pop600.ttf', 'font_BarlowCondensed-SemiBold.ttf', 'font_Pacifico-Regular.ttf'
TAU = 2 * math.pi

# ---------- Symbole als Polygone, Höhe rund 1, Mitte im Ursprung ----------
def arc(cx, cy, r, a0, a1, n=40, ry=None): ry = ry or r; return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def stroke(P, w):
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); return P + N * w / 2, P - N * w / 2, T[-1]
def sym_dreieck():
    """drei Pfeile im Dreieck, abgerundete Ecken"""
    out = []; Rr = .56; c = [Vector((Rr * math.cos(math.radians(a)), Rr * math.sin(math.radians(a)))) for a in (90, 210, 330)]
    for k in range(3):
        a, b, d = c[k - 1], c[k], c[(k + 1) % 3]; m0 = a.lerp(b, .56); m1 = b.lerp(d, .40); u, v = (a - b).normalized(), (d - b).normalized(); r = .20; P = [tuple(m0)]
        p, q = b + u * r, b + v * r
        P += [tuple(m0.lerp(p, i / 8)) for i in range(1, 8)] + [tuple((1-s)**2 * p + 2*s*(1-s) * b + s*s * q) for s in np.linspace(0, 1, 16)] + [tuple(q.lerp(m1, i / 8)) for i in range(1, 9)]
        A, B, t = stroke(P, .085); e = np.array(m1); n = np.array([-t[1], t[0]])
        out.append([tuple(x) for x in A] + [tuple(e + n * .115), tuple(e + t * .17), tuple(e - n * .115)] + [tuple(x) for x in B[::-1]])
    return out
def sym_punkt():
    """Kreis aus zwei ineinandergreifenden Pfeilen (vereinfacht)"""
    z = [(0, .5), (0, .37), (.29, .185), (0, 0), (-.29, -.185), (0, -.37), (0, -.5)]; g = .022
    L = [(x - g, y) for x, y in z][::-1] ; A = arc(0, 0, .5, 92.6, 267.4, 60); Rr = arc(0, 0, .5, -87.4, 87.4, 60)
    return [A + L[1:-1]], [Rr + [(x + g, y) for x, y in z][1:-1]]
def sym_glas():
    g = [(-.40, .48), (-.03, .48)] + [(-.03 - .02 * s, .48 - .34 * s) for s in np.linspace(0, 1, 6)] + arc(-.215, .12, .165, 0, -78, 12, .20) + [(-.18, -.36), (-.07, -.43), (-.07, -.48), (-.36, -.48), (-.36, -.43), (-.25, -.36)] + arc(-.215, .12, .165, -102, -180, 12, .20)
    f = [(.10, .48), (.145, .48), (.145, .20), (.178, .20), (.178, .48), (.222, .48), (.222, .20), (.255, .20), (.255, .48), (.30, .48), (.30, .14)] + arc(.20, .13, .10, 0, -65, 8, .13) + [(.235, -.05), (.245, -.46)] + arc(.20, -.455, .045, 0, -180, 8) + [(.165, -.05)] + arc(.20, .13, .10, -115, -180, 8, .13)
    return [g, f]
def sym_oval(w=.78, h=.5, t=.055): return [arc(0, 0, w, 0, 360, 90, h)[:-1], arc(0, 0, w - t, 0, 360, 90, h - t)[:-1][::-1]]

def shape3d(name, loops, m, size=1., extr=.05, bev=.012):
    """Polygone (Umriss und Löcher) als Körper, liegt in XZ, Vorderseite nach −Y"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = extr; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.offset = -bev; cu.materials.append(m)
    for L in loops:
        L = [p for i, p in enumerate(L) if math.hypot(p[0] - L[i - 1][0], p[1] - L[i - 1][1]) > .012]        # fast doppelte Punkte ergeben Spitzen in der Fase
        sp = cu.splines.new('POLY'); sp.points.add(len(L) - 1); sp.points.foreach_set('co', [c for x, y in L for c in (x * size, y * size, 0, 1)]); sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.rotation_euler = (math.pi / 2, 0, 0); return o
def text3d(body, size, m, extr=.05, bev=.012, file=IT8, align='CENTER', space=1.):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(f'{D}/{file}', check_existing=True); cu.size = size; cu.extrude = extr; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.offset = -bev; cu.align_x = align; cu.align_y = 'CENTER'; cu.space_character = space; cu.materials.append(m)
    o = link(bpy.data.objects.new('t', cu)); o.rotation_euler = (math.pi / 2, 0, 0); return o
def parent(o, p): o.parent = p; return o
def empty(name, loc=(0, 0, 0)): o = link(bpy.data.objects.new(name, None)); o.location = loc; return o
def symbol(kind, m, size=1., extr=.06, bev=.015, m2=None):
    """fertiges 3D-Symbol als Leerobjekt mit Teilen"""
    e = empty('sym_' + kind)
    if kind == 'e': parent(text3d('℮', size * 1.55, m, extr, bev, OP), e)
    if kind == 'dreieck': parent(shape3d('d', sym_dreieck(), m, size, extr, bev), e); o = parent(text3d('1', size * .52, m, extr, bev, IT8), e); o.location = (0, 0, -.02 * size)
    if kind == 'punkt': a, b = sym_punkt(); parent(shape3d('p1', a, m, size, extr, bev), e); parent(shape3d('p2', b, m2 or m, size, extr, bev), e)
    if kind == 'glas': parent(shape3d('g', sym_glas(), m, size, extr, bev), e)
    if kind == 'oval':
        parent(shape3d('o', sym_oval(), m, size, extr, bev), e)
        for tx, z, s in (('DE', .25, .25), ('BY 12345', -.005, .285), ('EG', -.26, .25)): o = parent(text3d(tx, size * s, m, extr, bev * .4, IT8), e); o.data.offset = 0; o.location = (0, 0, z * size)
    return e

# ---------- Etiketten (PIL) ----------
class Art:
    """Zeichenfläche in doppelter Auflösung; Maße in mm, Ursprung oben links"""
    def __init__(s, w, h, bg, px=9): s.k = px * 2; s.w, s.h, s.px = w, h, px; s.im = Image.new('RGB', (round(w * s.k), round(h * s.k)), hexrgb(bg)); s.d = ImageDraw.Draw(s.im)
    def rect(s, x, y, w, h, c, r=0): s.d.rounded_rectangle([x * s.k, y * s.k, (x + w) * s.k, (y + h) * s.k], r * s.k, fill=hexrgb(c))
    def ell(s, x, y, rx, ry, c, wd=0):
        b = [(x - rx) * s.k, (y - ry) * s.k, (x + rx) * s.k, (y + ry) * s.k]; s.d.ellipse(b, outline=hexrgb(c), width=round(wd * s.k)) if wd else s.d.ellipse(b, fill=hexrgb(c))
    def poly(s, P, c): s.d.polygon([(x * s.k, y * s.k) for x, y in P], fill=hexrgb(c))
    def line(s, P, c, wd): s.d.line([(x * s.k, y * s.k) for x, y in P], fill=hexrgb(c), width=round(wd * s.k), joint='curve')
    def text(s, x, y, t, size, c, file=IT8, a='la', rot=0):
        f = ImageFont.truetype(f'{D}/{file}', round(size * s.k))
        if not rot: s.d.text((x * s.k, y * s.k), t, font=f, fill=hexrgb(c), anchor=a); return f.getlength(t) / s.k
        l = Image.new('L', s.im.size); ImageDraw.Draw(l).text((x * s.k, y * s.k), t, font=f, fill=255, anchor=a); l = l.rotate(rot, center=(x * s.k, y * s.k), resample=Image.BICUBIC); s.im.paste(hexrgb(c), mask=l); s.d = ImageDraw.Draw(s.im)
    def sym(s, kind, x, y, size, c, c2=None):
        P = lambda L: s.poly([(x + a * size, y - b * size) for a, b in L], c)
        if kind == 'e': s.text(x, y + size * .5, '℮', size * 1.45, c, OP, 'ms')
        if kind == 'dreieck': [P(L) for L in sym_dreieck()]; s.text(x, y + size * .16, '1', size * .46, c, IT8, 'ms'); s.text(x, y + size * .62, 'PET', size * .26, c, IT8, 'ms')
        if kind == 'punkt': a, b = sym_punkt(); P(a[0]); s.poly([(x + p * size, y - q * size) for p, q in b[0]], c2 or c)
        if kind == 'glas': [P(L) for L in sym_glas()]
        if kind == 'oval':
            s.ell(x, y, size * .78, size * .5, c, size * .035)
            for tx, z, q in (('DE', .20, .19), ('BY 12345', -.07, .23), ('EG', -.35, .19)): s.text(x, y - z * size, tx, q * size, c, IT8, 'ms')
    def bars(s, x, y, w, h, seed=3, bg='#ffffff'):
        s.rect(x - 2, y - 2, w + 4, h + 6, bg); r = np.random.RandomState(seed); q = 0.
        while q < w - .9: b = r.choice([.35, .35, .7, 1.05]); s.rect(x + q, y, b, h, '#111111'); q += b + r.choice([.35, .5, .8])
        s.text(x + w / 2, y + h + 3.3, '4 001234 567890', 2.9, '#111111', P5, 'ms')
    def lines(s, x, y, w, n, c, size=1., gap=2.1, seed=1):
        r = np.random.RandomState(seed)
        for i in range(n): s.rect(x, y + i * gap, w * (r.uniform(.86, 1) if i < n - 1 else .55), size * .75, c)
    def arr(s): return np.asarray(s.im.resize((round(s.w * s.px), round(s.h * s.px)), Image.LANCZOS), np.float32) / 255

def print_mat(name, art, rough=.38, coat=.25, bump=.0, emit=0., bscale=9):
    m = bpy.data.materials.new(name); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(art if isinstance(art, np.ndarray) else art.arr(), name); t.interpolation = 'Cubic'; t.extension = 'EXTEND'
    nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if emit: nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    if bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 3; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def glas_mat(name, color='#ffffff', rough=.03, trans=1., ior=1.45, glut=0.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); b.inputs['Base Color'].default_value = srgb(color); b.inputs['Roughness'].default_value = rough; b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior
    if glut: b.inputs['Emission Color'].default_value = srgb(color); b.inputs['Emission Strength'].default_value = glut
    return m
def emis(name, col, st=1.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); b.inputs['Base Color'].default_value = (.01, .01, .012, 1); b.inputs['Emission Color'].default_value = srgb(col); b.inputs['Emission Strength'].default_value = st; return m, b

# ---------- Körper ----------
def meshob(name, V, F, UV, MI, mats, smooth=False, bevel=0.):
    """UV je Fläche als Liste von Eckwerten"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(m) for m in mats]; uv = me.uv_layers.new(name='UVMap'); i = 0
    for p, u, k in zip(me.polygons, UV, MI):
        p.material_index = k; p.use_smooth = smooth or bool(bevel)
        for q in u: uv.data[i].uv = q; i += 1
    o = link(bpy.data.objects.new(name, me))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'ANGLE'; b.harden_normals = True
    return o
Q = [(0, 0), (1, 0), (1, 1), (0, 1)]
def pack(name, w, h, d, front, back=None, side=None, top=None, bevel=.03):
    """Schachtel, Unterkante auf z=0, Vorderseite −Y"""
    x, y = w / 2, d / 2; V = [(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)]; F = [(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
    side = side or front; return meshob(name, V, F, [Q] * 6, range(6), [front, back or side, side, side, top or side, top or side], bevel=bevel)
def carton(name, w, h, d, front, back, side, roof, m_cap, bevel=.02, g=.62):
    """Milchkarton mit Giebel (h = Höhe bis zum Giebelansatz, g = Giebelhöhe); Vorder- und Rückseite laufen schräg zum Falz"""
    x, y = w / 2, d / 2; f = .20; e = .035
    V = [(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h),(-x,-e,h+g),(x,-e,h+g),(x,e,h+g),(-x,e,h+g),(-x,-e,h+g+f),(x,-e,h+g+f),(x,e,h+g+f),(-x,e,h+g+f),(x*.55,0,h+g*.55),(-x*.55,0,h+g*.55)]
    F = [(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7),(4,5,9,8),(6,7,11,10),(8,9,13,12),(10,11,15,14),(12,13,14,15),(9,10,14,13),(11,8,12,15),(5,6,16),(6,10,16),(10,9,16),(9,5,16),(7,4,17),(4,8,17),(8,11,17),(11,7,17),(3,2,1,0)]
    T = [(0, 0), (1, 0), (.5, 1)]; o = meshob(name, V, F, [Q] * 11 + [T] * 8 + [Q], [0, 1, 2, 2] + [3] * 7 + [3] * 8 + [2], [front, back, side, roof], bevel=bevel)
    n = Vector((0, -g, y - e)).normalized(); c = Vector((x * .30, -(y + e) / 2, h + g / 2)); q = n.to_track_quat('Z', 'Y').to_euler() if False else Vector((0, -g, y)).to_track_quat('Z', 'Y').to_euler()
    a = cyl(name + '_ring', .17, .05, c + Vector((0, -g, y)).normalized() * .03, m_cap, q, bevel=.01); b = cyl(name + '_cap', .145, .16, c + Vector((0, -g, y)).normalized() * .12, m_cap, q, bevel=.02); parent(a, o); parent(b, o); return o
def lathe(name, prof, mats, seg=72, mi=None):
    """Drehkörper aus [(r, z), …]; mi: Materialnummer je Ring"""
    V, F, UV, MI = [], [], [], []; n = len(prof); zs = [p[1] for p in prof]; z0, z1 = min(zs), max(zs)
    for r, z in prof: V += [(r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), z) for i in range(seg)]
    for k in range(n - 1):
        for i in range(seg):
            j = (i + 1) % seg; F.append((k*seg+i, k*seg+j, (k+1)*seg+j, (k+1)*seg+i)); u0, u1 = i / seg, (i + 1) / seg; UV.append([(u0, k/(n-1)), (u1, k/(n-1)), (u1, (k+1)/(n-1)), (u0, (k+1)/(n-1))]); MI.append(mi[k] if mi else 0)
    return meshob(name, V, F, UV, MI, mats, smooth=True)
def tubus(name, L, r, front, m_cap, m_end=None, achse=False):
    """Zahnpastatube, liegt längs X (Kappe bei −X), Falz bei +X, Bildseite nach oben (+Z), Unterkante z≈0"""
    n, k = 64, 40; V, F, UV = [], [], []
    for j in range(k + 1):
        s = j / k; q = ss(.0, 1., s); rx = r * lerp(1., 1.36, q); rz = r * lerp(1., .035, q ** 1.15); x = -L / 2 + L * s
        V += [(x, rx * math.cos(TAU * i / n), rz * math.sin(TAU * i / n) + (r if achse else max(rz, .02))) for i in range(n)]
    for j in range(k):
        for i in range(n):
            a = (i + 1) % n; F.append((j*n+i, (j+1)*n+i, (j+1)*n+a, j*n+a)); u = lambda i_: .98 if achse and i < n // 2 else 1 - ((i_ / n) * 2 if i_ / n <= .5 else 2 - (i_ / n) * 2); UV.append([(j / k, u(i)), ((j+1) / k, u(i)), ((j+1) / k, u(i + 1)), (j / k, u(i + 1))])
    o = meshob(name, V, F, [[(a, 1 - b) for a, b in q] for q in UV], [0] * len(F), [front], smooth=True); o.data.materials[0] = front
    e = box(name + '_falz', (.10, r * 2.72, .035), (L / 2 + .04, 0, r if achse else .03), m_end or front, .008); parent(e, o)
    s1 = cyl(name + '_hals', r * .98, .10, (-L / 2 - .03, 0, r), m_cap, (0, math.pi / 2, 0), bevel=.03); c = cyl(name + '_kappe', r * .72, .42, (-L / 2 - .27, 0, r), m_cap, (0, math.pi / 2, 0), bevel=.04); parent(s1, o); parent(c, o); return o

# ---------- Packungsbilder ----------
def art_nudeln(w=95, h=165):
    a = Art(w, h, '#f4b51e'); a.rect(0, 0, w, 60, '#17325c'); a.text(w / 2, 34, 'Nudeln', 21, '#ffffff', PAC, 'mm'); a.text(w / 2, 52.5, 'AUS HARTWEIZEN', 4.6, '#f4b51e', IT8, 'mm')
    a.rect(13, 68, w - 26, 60, '#fff3d0', 12); r = np.random.RandomState(4)
    for i in range(34):   # Penne als schräge Röhren
        x, y, q = r.uniform(20, w - 20), r.uniform(75, 121), r.uniform(0, math.pi); dx, dy = math.cos(q) * 5.6, math.sin(q) * 5.6; a.line([(x - dx, y - dy), (x + dx, y + dy)], '#c98a17', 5.4); a.line([(x - dx, y - dy), (x + dx, y + dy)], '#f3c14b', 4.4); a.line([(x - dx * .8, y - dy * .8 - .8), (x + dx * .8, y + dy * .8 - .8)], '#fbe08d', .9); a.ell(x + dx, y + dy, 1.5, 1.5, '#a86d10')
    a.text(13, 150, '500 g', 14, '#17325c', IT8, 'ls'); a.sym('e', 66, 143.5, 9.6, '#17325c'); return a
def art_flaeche(w, h, bg, fg, seed=1):
    a = Art(w, h, bg, 6); a.text(w / 2, 12, 'ZUTATEN', 4, fg, IT8, 'mm'); a.lines(6, 18, w - 12, 9, fg, 1.1, 2.6, seed); a.bars(w / 2 - 14, h - 34, 28, 18, seed); a.sym('punkt', w / 2, h - 52, 13, '#0b7a3b', '#6fbf44'); return a
def art_milch(w=74, h=165, back=False):
    a = Art(w, h, '#f6f8fb'); a.poly([(0, 96), (w * .3, 84), (w * .62, 98), (w, 82), (w, h), (0, h)], '#2f7fd0'); a.poly([(0, 118), (w * .4, 104), (w, 122), (w, h), (0, h)], '#1c5dab')
    if not back:
        a.text(w / 2, 34, 'Milch', 25, '#1c5dab', PAC, 'mm'); a.text(w / 2, 55, 'FRISCH VOM HOF', 4.6, '#2f7fd0', IT8, 'mm'); a.text(9, 152, '1 Liter', 11, '#ffffff', IT8, 'ls')
        for x, y, rx, ry in ((18, 74, 8, 5), (54, 70, 11, 6), (36, 80, 6, 3.6)): a.ell(x, y, rx, ry, '#20242c')
    else: a.text(w / 2, 20, 'ZUTATEN', 5, '#1c5dab', IT8, 'mm'); a.lines(10, 28, w - 20, 10, '#7d92ad', 1.2, 2.9)
    a.rect(w - 41, 108, 36, 25, '#ffffff', 3) if not back else a.rect(w / 2 - 25, 66, 50, 35, '#ffffff', 4); a.sym('oval', w - 23, 120.5, 20.5, '#1b2230') if not back else a.sym('oval', w / 2, 83.5, 29, '#1b2230')
    if back: a.bars(w / 2 - 15, 122, 30, 20, 5)
    return a
def art_kaese(w=150, h=110):
    a = Art(w, h, '#e9402f', 7); a.rect(0, 0, w, h, '#ffd23f'); a.rect(0, h - 34, w, 34, '#c8332a'); r = np.random.RandomState(8)
    for i in range(15): x, y, q = r.uniform(4, w - 4), r.uniform(4, h - 40), r.uniform(2.4, 7.5); a.ell(x, y, q, q * .92, '#e8ab1c'); a.ell(x + q * .12, y + q * .16, q * .86, q * .76, '#f4bf2c')
    a.rect(w / 2 - 48, 16, 96, 36, '#c8332a', 18); a.text(w / 2, 33, 'Käse', 24, '#ffffff', PAC, 'mm'); a.text(9, h - 12, 'IN SCHEIBEN', 7, '#ffffff', IT8, 'ls'); a.rect(w - 42, h - 30, 37, 26, '#ffffff', 3); a.sym('oval', w - 23.5, h - 17, 21, '#1b2230'); return a
def art_tube(w=150, h=60, c='#1aa08c', strich='#141414'):
    a = Art(w, h, '#ffffff', 8); a.poly([(0, 0), (54, 0), (34, h), (0, h)], c); a.poly([(58, 0), (63, 0), (43, h), (38, h)], c); a.text(98, h / 2 - 3, 'Zahnpasta', 15.5, c, IT8, 'mm'); a.text(98, h / 2 + 9.5, 'MINZE', 5.4, '#7a8a90', IT8, 'mm')
    a.rect(w - 9, h / 2 - 9, 7, 18, strich); return a

# ---------- Zweite Fassung (22.12.2026, Wunsch: andere Gestaltung bei Milch und Nudeln, hochwertigeres Symbol) ----------
def track(a, x, y, t, size, c, sp=-.035, file=IT8, anchor='ls'):
    """Text mit eigener Laufweite (sp in Geviert); anchor 'ls' links, 'ms' mittig"""
    f = ImageFont.truetype(f'{D}/{file}', round(size * a.k)); adv = [(f.getlength(t[:i + 1]) - f.getlength(t[:i])) / a.k + sp * size for i in range(len(t))]; w = sum(adv) - sp * size; x0 = x - w / 2 if anchor[0] == 'm' else x - w if anchor[0] == 'r' else x
    for ch, d in zip(t, adv): a.d.text((x0 * a.k, y * a.k), ch, font=f, fill=hexrgb(c), anchor='ls'); x0 += d
    return w
def fit(a, t, w, file=IT8, sp=-.035):
    f = ImageFont.truetype(f'{D}/{file}', 1000); return w / (f.getlength(t) / 1000 + sp * (len(t) - 1))
NAVY, SENF, CREME = '#14264a', '#f0a81c', '#fbf3e2'
FEN = (0, 78, 71, 62, 9)      # Sichtfenster: Mitte x, Mitte von oben, Breite, Höhe, Radius (mm)
def art_nudeln2(w=95, h=165):
    a = Art(w, h, SENF); m = 11; W = w - 2 * m; s = fit(a, 'NUDELN', W); track(a, m - .6, 15 + s * .727, 'NUDELN', s, NAVY); y = 15 + s * .727
    a.rect(m, y + 4.2, W, .55, NAVY); track(a, m, y + 10.6, 'Penne Rigate', 5.2, NAVY, -.01, IT6); track(a, w - m, y + 10.6, 'Hartweizen', 5.2, NAVY, -.01, IT6, 'rs')
    a.rect(m, 124, W, .55, NAVY); s2 = 17.5; b = track(a, m - .4, 146, '500 g', s2, NAVY); a.sym('e', w - m - 6.2, 139.6, 13.2, NAVY); track(a, m, 153.6, 'Nettofüllmenge', 3.9, NAVY, 0, IT6); return a
def art_milch2(w=74, h=138, back=False):
    a = Art(w, h, '#fbfcfd'); m = 8; W = w - 2 * m; bl = '#1546a0'; a.ell(w * .5, h + 8, w * .92, 72, '#cfe2f7'); a.ell(w * .5, h + 22, w * .92, 72, '#5b9be3'); a.ell(w * .5, h + 38, w * .92, 72, bl)
    s = fit(a, 'MILCH', W); y = 12 + s * .727; track(a, m - .5, y, 'MILCH', s, bl); a.rect(m, y + 4, W, .5, bl); track(a, m, y + 10, 'Vollmilch', 5, bl, -.01, IT6); track(a, w - m, y + 10, 'Frisch', 5, bl, -.01, IT6, 'rs')
    track(a, m - .3, h - 9, '1 Liter', 10.5, '#ffffff'); a.rect(w - m - 27, h - 27, 27, 19, '#ffffff', 2.6); a.sym('oval', w - m - 13.5, h - 17.5, 15.2, '#1b2230'); return a
def art_seite2(w, h, bg, fg, seed=1):
    a = Art(w, h, bg, 6); track(a, 6, 13, 'Zutaten', 5, fg, -.01, IT8); a.lines(6, 18, w - 12, 9, fg, 1., 2.6, seed); a.bars(w / 2 - 14, h - 34, 28, 18, seed); a.sym('punkt', w / 2, h - 50, 13, '#0b7a3b', '#6fbf44'); return a
def penne(name, m, L=.42, r=.072):
    """Penne: gerilltes Röhrchen mit schrägen Enden"""
    n, k = 40, 5; V, F = [], []; R = lambda i: r * (1 + .055 * math.cos(TAU * i / n * 10))
    for q, rr in ((0, R), (1, lambda i: r * .68)):
        for j in range(k):
            for i in range(n): a = TAU * i / n; x = rr(i) * math.cos(a); V.append((x, rr(i) * math.sin(a), (j / (k - 1) - .5) * L + x * .85))
    for q in (0, 1):
        for j in range(k - 1):
            for i in range(n): b = q * n * k + j * n; c = (i + 1) % n; f = (b + i, b + c, b + n + c, b + n + i); F.append(f if q == 0 else f[::-1])
    for j in (0, k - 1):
        for i in range(n): c = (i + 1) % n; o, p = j * n, n * k + j * n; f = (o + i, p + i, p + c, o + c); F.append(f if j == 0 else f[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; return me
def nudelpack2(W=1.9, H=3.3, T=.84, seed=5):
    """Faltschachtel mit ausgestanztem Fenster, Folie und echten Penne dahinter"""
    art = print_mat('nud2', art_nudeln2(), .42, .12); innen = mat('nud_in', '#5a3f16', .8); sd = print_mat('nud2s', art_seite2(42, 165, SENF, NAVY, 2), .42, .12); dk = mat('nud2t', SENF, .42, coat=.12)
    o = pack('nudeln', W, H, T, innen, back=sd, side=sd, top=dk, bevel=.012); d = .30; e = .022
    for v in o.data.vertices:
        if v.co.y < 0: v.co.y = -T / 2 + d            # Kern zurückgesetzt, davor Rahmen und Vorderwand
    for x in (-1, 1): parent(box('ns', (e, d, H), (x * (W / 2 - e / 2), -T / 2 + d / 2 + .004, H / 2), dk), o)
    for z in (e / 2, H - e / 2): parent(box('nz', (W, d, e), (0, -T / 2 + d / 2 + .004, z), dk), o)
    cx, cy, fw, fh, r = FEN; hole = [(x / 50 + cx / 50, y / 50 + H - cy / 50) for x, y in rrect_poly(fw, fh, r, 10)]; bm = bmesh.new(); ring = []
    for L in ([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], hole): vs = [bm.verts.new((x, -T / 2, z)) for x, z in L]; ring += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=ring); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        if f.normal.y > 0: f.normal_flip()
        for l in f.loops: l[uv].uv = (l.vert.co.x / W + .5, l.vert.co.z / H)
    me = bpy.data.meshes.new('front'); bm.to_mesh(me); bm.free(); me.materials.append(art); fr = parent(link(bpy.data.objects.new('front', me)), o); so = fr.modifiers.new('s', 'SOLIDIFY'); so.thickness = .024; so.offset = -1
    film = parent(box('film', (fw / 50 + .1, .004, fh / 50 + .1), (cx / 50, -T / 2 + .035, H - cy / 50), glas_mat('film', '#ffffff', .05, 1., 1.15)), o); film.visible_shadow = False
    rn = np.random.RandomState(seed); PM = [penne(f'pn{i}', mat(f'pn{i}', c, .5, bump=.10, bscale=40)) for i, c in enumerate(('#e9b04a', '#efbd5e', '#dfa23c'))]; FU = parent(empty('fuell', (0, 0, H - cy / 50 - fh / 100 - .12)), o); nudelpack2.fuell = FU; x0, x1, z0, z1 = -(W / 2 - .30), W / 2 - .30, H - cy / 50 - fh / 100 - .12, H - cy / 50 + fh / 100 + .12
    for ly, y in enumerate((-T / 2 + .235, -T / 2 + .135)):
        for i in range(8):
            for j in range(9):
                p = parent(link(bpy.data.objects.new('p', PM[rn.randint(3)])), FU); p.location = (x0 + (x1 - x0) * (i + .5 + rn.uniform(-.35, .35)) / 8, y + rn.uniform(-.02, .02), (z1 - z0) * (j + .5 + rn.uniform(-.35, .35)) / 9); p.rotation_euler = (rn.uniform(-.12, .12), rn.uniform(0, TAU), rn.uniform(-.12, .12))
    return o
def symbol_edel(kind, m_front, m_seite, size=1., extr=.10, bev=.012):
    """Symbol als Netz: Vorderseite, Fase und Flanken mit eigenem Material (wie ein gefertigtes Schild)"""
    q = symbol(kind, m_front, size, extr, bev); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = empty('edel_' + kind)
    for c in list(q.children):
        me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); me.materials.clear(); [me.materials.append(m) for m in (m_front, m_seite)]
        for p in me.polygons: p.material_index = 0 if p.normal.z > .35 else 1; p.use_smooth = False
        n = parent(link(bpy.data.objects.new('teil', me)), out); n.location = c.location.copy(); n.rotation_euler = c.rotation_euler.copy(); bpy.data.objects.remove(c)
    bpy.data.objects.remove(q); return out
