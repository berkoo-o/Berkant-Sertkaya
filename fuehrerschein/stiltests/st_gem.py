# Gemeinsames für die sechs Stiltests (01.01.2027). 1 Einheit = 10 cm, Vorderseite nach −Y.
from krlib import *
from sylib import *
MONO = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'
def rng(s): return np.random.RandomState(s)
def mtext(a, x, y, t, size, c, file=MONO, anc='la'): f = ImageFont.truetype(file, round(size * a.k)); a.d.text((x * a.k, y * a.k), t, font=f, fill=hexrgb(c), anchor=anc); return f.getlength(t) / a.k
def boden(m, z=0, r=60): me = bpy.data.meshes.new('boden'); me.from_pydata([(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); return link(bpy.data.objects.new('boden', me))
def band(name, P, w, m, L=None):
    """Papierband entlang der Punkte P [(y, z)], Breite w, Bild: oben = Anfang"""
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; d /= d[-1]; V, F, UV = [], [], []; nx = 10
    for (y, z) in P: V += [(w * (i / nx - .5), y, z + .006 * (2 * i / nx - 1) ** 2) for i in range(nx + 1)]
    for j in range(len(P) - 1):
        for i in range(nx): a = j * (nx + 1) + i; F.append((a, a + nx + 1, a + nx + 2, a + 1)); UV.append([(i / nx, 1 - d[j]), (i / nx, 1 - d[j + 1]), ((i + 1) / nx, 1 - d[j + 1]), ((i + 1) / nx, 1 - d[j])])
    o = meshob(name, V, F, UV, [0] * len(F), [m], smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004; return o
def aussen(o): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def medikament():
    a = Art(64, 100, '#f4f6f7'); a.rect(0, 0, 64, 30, '#1f5d73'); a.rect(0, 30, 64, 2.4, '#8fc0c8'); a.text(6, 11, 'REZEPT', 10.5, '#ffffff'); a.text(6, 42, '20 Tabletten', 6.2, '#1f5d73', IT6); a.lines(6, 56, 40, 4, '#b9c6cb', 2., 4.4); a.rect(6, 82, 20, 10, '#dfe7ea', 2); a.ell(44, 84, 9, 9, '#8fc0c8'); a.rect(35, 83.4, 18, 1.2, '#ffffff')
    s = Art(24, 100, '#eef2f3'); s.rect(0, 0, 24, 30, '#1f5d73'); s.rect(0, 30, 24, 2.4, '#8fc0c8'); s.lines(4, 44, 16, 8, '#b9c6cb', 1.5, 4.6)
    f, g = print_mat('med_f', a, .42, .2), print_mat('med_s', s, .42, .2); return pack('med', .64, 1.0, .24, f, f, g, M('med_w', '#f0f3f4', .45), .012)
def brief(wert='115'):
    a = Art(162, 114, '#efe9dc'); a.rect(132, 9, 21, 26, '#ffffff'); a.rect(133.6, 10.6, 17.8, 22.8, '#a83238'); a.text(142.5, 24, wert, 9.5, '#ffffff', IT8, 'ms'); a.text(142.5, 30.5, 'CENT', 3.8, '#ffffff', IT6, 'ms'); [a.line([(96 + 4 * 0, 13 + i * 3.4), (128, 13 + i * 3.4)], '#5b5d66', .5) for i in range(5)]; a.ell(108, 20, 11, 11, '#5b5d66', .7); a.lines(74, 62, 54, 4, '#6b665c', 2.2, 8.)
    f = print_mat('brief_f', a, .8, 0, .12, bscale=30); return pack('brief', 1.62, 1.14, .035, f, M('brief_r', '#e6dfd0', .85), M('brief_r', '#e6dfd0', .85), M('brief_r', '#e6dfd0', .85), .006)
def fahrkarte():
    a = Art(85.6, 54, '#10263f'); a.rect(0, 0, 85.6, 54, '#10263f'); a.text(6, 9, 'DEUTSCHLAND', 6.8, '#ffffff'); a.text(6, 17.5, 'TICKET', 6.8, '#9fc3e6'); a.text(6, 47, '66,80 €', 11.5, '#ffffff', IT8, 'ls'); a.rect(58, 25, 21, 21, '#ffffff', 1.5); r = rng(3); [a.rect(60 + i * 1.7, 27 + j * 1.7, 1.7, 1.7, '#10263f') for i in range(10) for j in range(10) if r.rand() < .5]
    f = print_mat('fk_f', a, .3, .5); return pack('ticket', .856, .54, .012, f, f, M('fk_s', '#dfe3e8', .4), M('fk_s', '#dfe3e8', .4), .004)
def gluehbirne():
    """LED-Birne, steht auf dem Sockel"""
    e = empty('birne'); g = bpy.data.materials.new('kolben'); nt, b = nodes(g); b.inputs['Base Color'].default_value = srgb('#fff4dc'); b.inputs['Emission Color'].default_value = srgb('#ffd79a'); b.inputs['Emission Strength'].default_value = 3.2; b.inputs['Roughness'].default_value = .25
    P = [(0, 1.14)] + [(.30 * math.sin(a), .84 + .30 * math.cos(a)) for a in np.linspace(.12, 2.1, 22)] + [(.20, .60), (.165, .50)]; parent(lathe('kolben', P, [g]), e); parent(lathe('kragen', [(.165, .50), (.16, .36), (.135, .28)], [M('weiss_k', '#e9e9e6', .35, coat=.4)]), e)
    mt = M('gewinde', '#b9b4a8', .25, metal=1.); parent(lathe('gewinde', [(.135, .28)] + [(.128 + .012 * math.cos(i * 1.256), .28 - i * .0066) for i in range(34)] + [(.07, .03), (.05, .0), (0, 0)], [mt]), e); return e
def muenze(r=.1285, d=.0235):
    """Zwei-Farben-Münze ohne echtes Bild: nur Ring, Kern und die Zahl 2"""
    go = M('mz_gold', '#c9a04a', .27, metal=1.); si = M('mz_silber', '#c4c6c8', .24, metal=1.); e = empty('mz'); parent(lathe('rand', [(.66 * r, d), (.70 * r, d), (.94 * r, d), (.96 * r, d * 1.08), (r * .99, d * 1.08), (r, d), (r, 0), (.66 * r, 0)], [si], 64), e); parent(lathe('kern', [(0, d * .96), (.655 * r, d * .96), (.66 * r, d), (.66 * r, 0), (0, 0)], [go], 64), e); me = netz([e], 'muenze'); me.set_sharp_from_angle(angle=.5); return me
def karte_art(px=24, rot=True):
    """Frei erfundene Musterkarte im Maß 85,6 × 54 mm, bewusst kein Nachbau der echten Gestaltung"""
    a = Art(85.6, 54, '#ecd6d6', px)
    for i in range(46):                                         # feine Wellenlinien
        a.line([(x, 1.2 * i + 1.7 * math.sin(x * .11 + i * .35) + .7 * math.sin(x * .31 - i * .2)) for x in np.linspace(0, 85.6, 120)], '#dfbfc2' if i % 2 else '#d9c6d6', .16)
    a.rect(0, 0, 85.6, 8.6, '#b9546a'); a.text(4, 5.9, 'FÜHRERSCHEIN', 4.4, '#ffffff', IT8, 'ls'); a.text(81.6, 5.8, 'MUSTER', 3.5, '#ffffff', IT6, 'rs')
    a.rect(4, 12.5, 22, 28.5, '#d8c9cf', .8); a.ell(15, 23.2, 5.2, 6.6, '#a79aa6'); a.d.pieslice([5.5 * a.k, 31 * a.k, 24.5 * a.k, 56 * a.k], 180, 360, fill=hexrgb('#a79aa6')); a.rect(4, 41, 22, 6, '#ecd6d6')
    t = lambda x, y, n, s, g=3.1, c='#1d1a22': (a.text(x, y, n, 2.2, '#8f4a5c', IT6, 'ls'), mtext(a, x + 5.2, y, s, g, c, MONO, 'ls'))
    t(30, 15.5, '1.', 'MUSTERMANN'); t(30, 20, '2.', 'ALEX'); t(30, 24.5, '3.', '01.01.90'); t(30, 29, '4a.', '19.01.24'); t(56, 29, '4b.', '18.01.39'); t(30, 33.5, '4c.', 'MUSTERSTADT')
    a.text(30, 40.3, '5.', 2.6, '#8f4a5c', IT6, 'ls'); w = mtext(a, 35.2, 40.4, 'B072RRE2I5', 4.9, '#1d1a22', MONO, 'ls'); mtext(a, 35.2 + w, 40.4, '5', 4.9, '#E01E2B' if rot else '#1d1a22', MONO, 'ls'); t(30, 48.6, '9.', 'AM / B / L', 3.6); a.x5 = 35.2 + w * 1.05; return a
def karte(px=24, hoehe=.0, rot=True):
    a = karte_art(px, rot); m = print_mat('karte', a, .26, .6); nt, b = nodes(m); L = nt.links; N = nt.nodes          # schillernde Schicht in Wellenstreifen
    b.inputs['Coat Roughness'].default_value = .08; lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = .9; wv.inputs['Distortion'].default_value = 3; wv.inputs['Detail'].default_value = 1; L.new(tc.outputs['Object'], wv.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .9; L.new(lw.outputs[1], ad.inputs[0]); L.new(wv.outputs[0], ad.inputs[2]); hs = N.new('ShaderNodeCombineColor'); hs.mode = 'HSV'; hs.inputs[1].default_value = .30; hs.inputs[2].default_value = 1.; L.new(ad.outputs[0], hs.inputs[0])
    if 'Coat Tint' in b.inputs: L.new(hs.outputs[0], b.inputs['Coat Tint'])
    L.new(hs.outputs[0], b.inputs['Specular Tint']); o = sheet('karte', 85.6, 54, 3.2, None, [m, M('karte_rand', '#efe6e8', .35, coat=.3)], .5, .8); return o, a
def punkte(n, seed, X, Y, Z, R_, farben):
    r = rng(seed)
    for i in range(n):
        f, st = farben[i % len(farben)]; bpy.ops.mesh.primitive_uv_sphere_add(radius=r.uniform(*R_), location=(r.uniform(*X), r.uniform(*Y), r.uniform(*Z)), segments=16, ring_count=8); bpy.context.object.data.materials.append(leucht('pk' + f, f, st))
