# Bausteine für Szene H: Schulhof (Asphalt mit Kreide, Schule, Bäume, Bänke), sauberer Bodenschnitt, unterirdisches Krankenhaus.
# Maße in m. Hofoberfläche z = 0, Schnittebene y = 0, Hof und Saal liegen dahinter (y > 0). Alles Feste liegt in Weltkoordinaten.
from bahn_teile import *
from wege import *
from figuren import *
import h_texturen as HT
ZD, ZF, SB, SL, TAKT = -1.0, -4.5, 2.90, 55.0, 2.2      # Unterkante Decke, Boden des Saals, halbe Saalbreite, Saallänge, Bettenabstand
WAND = .40                                               # Dicke der Saalwände
YS, SBR = 24.0, 12.5                                     # Schulfassade (y), halbe Breite der Schule

# ---------- Knotenhelfer ----------
class Kn:
    def __init__(s, name): s.mat = bpy.data.materials.new(name); s.nt, s.b = nodes(s.mat); s.N, s.L = s.nt.nodes, s.nt.links; s._tc = None
    def setz(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.L.new(v, sock)
        elif v is not None: sock.default_value = v
    @property
    def obj(s):
        if s._tc is None: s._tc = s.N.new('ShaderNodeTexCoord')
        return s._tc.outputs['Object']
    def m(s, op, a, b=None, c=None, clamp=False):
        n = s.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; [s.setz(n.inputs[i], v) for i, v in enumerate((a, b, c)) if v is not None]; return n.outputs[0]
    def strecke(s, sc, vec=None, ort=(0, 0, 0), rot=(0, 0, 0)): n = s.N.new('ShaderNodeMapping'); n.inputs['Scale'].default_value = sc; n.inputs['Location'].default_value = ort; n.inputs['Rotation'].default_value = rot; s.L.new(vec or s.obj, n.inputs[0]); return n.outputs[0]
    def rausch(s, sc, det=2., rough=.5, vec=None, verz=0.): n = s.N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = verz; s.L.new(vec or s.obj, n.inputs['Vector']); return n.outputs[0]
    def voro(s, sc, vec=None, art='F1', zufall=1.): n = s.N.new('ShaderNodeTexVoronoi'); n.feature = art; n.inputs['Scale'].default_value = sc; n.inputs['Randomness'].default_value = zufall; s.L.new(vec or s.obj, n.inputs['Vector']); return n.outputs['Distance'], (n.outputs['Color'] if art != 'DISTANCE_TO_EDGE' else None)
    def stufe(s, x, a, b, y0=0., y1=1., weich=True): n = s.N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP' if weich else 'LINEAR'; s.setz(n.inputs['Value'], x); [s.setz(n.inputs[k], v) for k, v in (('From Min', a), ('From Max', b), ('To Min', y0), ('To Max', y1))]; return n.outputs[0]
    def farbe(s, f, a, b, art='MIX'):
        n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = art; s.setz(n.inputs[0], f)
        for i, v in ((6, a), (7, b)): s.setz(n.inputs[i], srgb(v) if isinstance(v, str) else v)
        return n.outputs[2]
    def mal(s, col, f): n = s.N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; s.setz(n.inputs[0], srgb(col)[:3] if isinstance(col, str) else col); s.setz(n.inputs['Scale'], f); return n.outputs[0]
    def xyz(s, vec=None): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(vec or s.obj, n.inputs[0]); return n.outputs
    def bump(s, h, st, di, nor=None): n = s.N.new('ShaderNodeBump'); s.setz(n.inputs['Strength'], st); n.inputs['Distance'].default_value = di; s.L.new(h, n.inputs['Height']); nor and s.L.new(nor, n.inputs['Normal']); return n.outputs[0]
    def bild(s, pfad, vec, ext='CLIP', nc=False, ip='Linear'):
        n = s.N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(pfad, check_existing=True); n.extension = ext; n.interpolation = ip
        if nc: n.image.colorspace_settings.name = 'Non-Color'
        s.L.new(vec, n.inputs[0]); return n.outputs[0]
    def fern(s, a, b): n = s.N.new('ShaderNodeCameraData'); return s.stufe(n.outputs['View Distance'], a, b, 1., 0.)          # 1 nah, 0 fern: feine Körnung blendet aus, damit in der Ferne nichts flimmert
    def fertig(s, col=None, rough=None, nor=None, **k):
        col is not None and s.setz(s.b.inputs['Base Color'], srgb(col) if isinstance(col, str) else col); rough is not None and s.setz(s.b.inputs['Roughness'], rough); nor is not None and s.L.new(nor, s.b.inputs['Normal'])
        for a, v in k.items(): s.setz(s.b.inputs[a.replace('_', ' ')], v)
        return s.mat

# ---------- Asphalt mit Kreide ----------
def asphalt_mat():
    k = Kn('h_asphalt'); nah = k.fern(3.5, 13.); vd, vc = k.voro(120.); korn = k.xyz(vc)[0]; fein = k.rausch(420., 2.); h = k.m('ADD', k.m('MULTIPLY', k.stufe(vd, .10, .62), .62), k.m('MULTIPLY', fein, .38))
    gross = k.rausch(.42, 5., .55); fleck = k.rausch(2.3, 4., .6, k.strecke((1, 1, 1), ort=(7, 3, 0))); a = k.m('MULTIPLY_ADD', k.m('SUBTRACT', gross, .5), .15, .150); a = k.m('MULTIPLY_ADD', k.m('SUBTRACT', fleck, .5), .055, a); a = k.m('ADD', a, k.m('MULTIPLY', k.m('SUBTRACT', korn, .42), k.m('MULTIPLY', nah, .15)))
    # Arbeitsnähte der Asphaltbahnen
    x, y, _ = k.xyz(); naht = k.m('MINIMUM', *[k.m('ABSOLUTE', k.m('SUBTRACT', x, v)) for v in (-6.2, 6.2)]); a = k.m('MULTIPLY', a, k.stufe(naht, .010, .026, .62, 1.))
    col = k.N.new('ShaderNodeCombineColor'); k.L.new(k.m('MULTIPLY', a, 1.13), col.inputs[0]); k.L.new(k.m('MULTIPLY', a, 1.02), col.inputs[1]); k.L.new(k.m('MULTIPLY', a, .89), col.inputs[2]); col = col.outputs[0]
    pc, pd = HT.kreide_pfade(); s_ = 1 / (2 * HT.HALB); uv = k.strecke((s_, s_, 0), ort=(.5 - HT.MX * s_, .5 - HT.MY * s_, 0)); kc = k.bild(pc, uv, 'EXTEND'); kd = k.bild(pd, uv, 'CLIP', True); d = k.xyz(kd)[0]
    koern = k.m('MULTIPLY_ADD', k.m('SUBTRACT', h, .5), k.m('MULTIPLY_ADD', nah, 1.15, .25), .5); deck = k.stufe(k.m('SUBTRACT', k.m('MULTIPLY', d, 1.55), koern), -.02, .42); col = k.farbe(k.m('MULTIPLY', deck, .96), col, k.mal(kc, .92))
    st = k.m('MULTIPLY', nah, .85); return k.fertig(col, k.m('MULTIPLY_ADD', deck, .08, .86), k.bump(h, st, .0032, k.bump(k.rausch(9., 3.), .12, .02)), Specular_IOR_Level=.35)

# ---------- Himmel am Vormittag ----------
def himmel_tag(el=29., rot=-131., st=.30, sonne=1.):
    """klarer Vormittagshimmel mit weichen Schönwetterwolken; Sonne schräg hinter der Kamera (rot in Grad gegen +Y, negativ = links)"""
    s = bpy.context.scene; w = bpy.data.worlds.new('h_tag'); s.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); k = N.new('ShaderNodeTexSky'); k.sky_type = 'MULTIPLE_SCATTERING'; k.sun_elevation = math.radians(el); k.sun_rotation = math.radians(rot); k.sun_disc = False; k.air_density = 1.; k.aerosol_density = .6
    def M_(op, a, b=None, c=None, cl_=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = cl_
        for i, v in enumerate((a, b, c)):
            if isinstance(v, bpy.types.NodeSocket): L.new(v, n.inputs[i])
            elif v is not None: n.inputs[i].default_value = v
        return n.outputs[0]
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); x, y, z = sp.outputs; q = M_('ADD', M_('MAXIMUM', z, 0.), .16); c = N.new('ShaderNodeCombineXYZ'); L.new(M_('DIVIDE', x, q), c.inputs[0]); L.new(M_('DIVIDE', y, q), c.inputs[1])
    mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (1.7, .35, 0); mp.inputs['Scale'].default_value = (.85, 1.05, 1); L.new(c.outputs[0], mp.inputs[0]); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.15; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .52; no.inputs['Distortion'].default_value = .25; L.new(mp.outputs[0], no.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = .485; mr.inputs['From Max'].default_value = .72; L.new(no.outputs[0], mr.inputs[0]); f = M_('MULTIPLY', mr.outputs[0], M_('MULTIPLY', M_('MULTIPLY', z, 9., cl_=True), .72)); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(f, mx.inputs[0]); L.new(k.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (3.3, 3.35, 3.5, 1)
    bo = N.new('ShaderNodeMix'); bo.data_type = 'RGBA'; L.new(M_('MULTIPLY_ADD', z, 40., 1., True), bo.inputs[0]); bo.inputs[6].default_value = (.42, .41, .40, 1); L.new(mx.outputs[2], bo.inputs[7]); lp = N.new('ShaderNodeLightPath'); km = N.new('ShaderNodeMix'); km.data_type = 'RGBA'; km.blend_type = 'MULTIPLY'; L.new(M_('MULTIPLY', lp.outputs['Is Camera Ray'], M_('SUBTRACT', 1., M_('MULTIPLY', f, .75))), km.inputs[0]); L.new(bo.outputs[2], km.inputs[6]); km.inputs[7].default_value = (.40, .58, .86, 1); hz = N.new('ShaderNodeMapRange'); hz.interpolation_type = 'SMOOTHSTEP'; hz.inputs['From Min'].default_value = .10; hz.inputs['From Max'].default_value = .52; L.new(z, hz.inputs[0]); gz = N.new('ShaderNodeMix'); gz.data_type = 'RGBA'; L.new(hz.outputs[0], gz.inputs[0]); gz.inputs[6].default_value = (.40, .58, .86, 1); gz.inputs[7].default_value = (.135, .275, .585, 1); L.new(gz.outputs[2], km.inputs[7]); L.new(km.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = st
    su = Vector((math.sin(math.radians(rot)) * math.cos(math.radians(el)), math.cos(math.radians(rot)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 7.8 * sonne; l.angle = math.radians(.75); l.color = (1., .89, .72); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = su.to_track_quat('Z', 'Y').to_euler(); return su, o

# ---------- Rohre, weiche Kästen ----------
def zug(P, r, m, n=10, ecke=.0, k=5, zu=False, name='zug'):
    """Rundrohr entlang eines Linienzugs, Ecken mit Radius ecke"""
    P = [Vector(p) for p in P]; Q = []
    for i, p in enumerate(P):
        if ecke and 0 < i < len(P) - 1:
            a, b = (P[i - 1] - p), (P[i + 1] - p); e = min(ecke, a.length * .49, b.length * .49); a, b = p + a.normalized() * e, p + b.normalized() * e; Q += [(1 - t) ** 2 * a + 2 * t * (1 - t) * p + t * t * b for t in [j / k for j in range(k + 1)]]
        else: Q.append(p)
    R_ = []; u = None
    for i, p in enumerate(Q):
        d = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); u = (Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))) if u is None else u; u = (u - d * u.dot(d)).normalized(); v = d.cross(u); R_.append([tuple(p + r * (math.cos(TAU * j / n) * u + math.sin(TAU * j / n) * v)) for j in range(n)])
    return loft(name, R_, m)
def quader(L, m, name='quader'):
    """viele Quader (x0, x1, y0, y1, z0, z1) als ein Netz ohne Fase"""
    V, F = [], []
    for a, b, c, d, e, f in L:
        n = len(V); V += [(a, c, e), (b, c, e), (b, d, e), (a, d, e), (a, c, f), (b, c, f), (b, d, f), (a, d, f)]; F += [tuple(n + i for i in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); me.update(); return link(bpy.data.objects.new(name, me))
def tafeln(name, Q, m, uv=True):
    """Vierecke [(vier Ecken, vier UV)] als ein Netz"""
    V, F, U = [], [], []
    for e, u in Q: n = len(V); V += list(e); F.append((n, n + 1, n + 2, n + 3)); U.append(u)
    return meshob(name, V, F, U, [0] * len(F), [m])
def stehend(x0, x1, z0, z1, y): return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]

# ---------- Hof ----------
def hof():
    """Asphaltfläche hinter der Schnittkante und ein Stück davor, das nur während des Falls da ist (danach außerhalb des Bilds weggefahren)"""
    m = asphalt_mat(); a = flaeche('hof', -45, 45, 0, 62, 0, m); b = flaeche('hof_vorn', -14, 14, -9, 0, 0, m); return a, b

# ---------- Schnitt durch den Boden ----------
def betonschnitt_mat():
    """gesägter Beton: graue Matrix mit Kieseln"""
    k = Kn('h_betonschnitt'); d, c = k.voro(17., k.strecke((1, 1, 1.25))); r = k.xyz(c)[0]; g = k.xyz(c)[1]; d2, c2 = k.voro(46.); r2 = k.xyz(c2)[0]; st = k.m('MULTIPLY', k.stufe(d, k.m('MULTIPLY_ADD', g, .22, .16), k.m('MULTIPLY_ADD', g, .22, .22), 1., 0.), k.stufe(r, .30, .36)); s2 = k.m('MULTIPLY', k.stufe(d2, .24, .30, 1., 0.), k.stufe(r2, .52, .56))
    ra = k.N.new('ShaderNodeValToRGB'); k.L.new(r, ra.inputs[0]); e = ra.color_ramp.elements; e[0].position = .3; e[0].color = srgb('#8a8278'); e[1].position = 1.; e[1].color = srgb('#c9c2b4'); [setattr(e.new(p), 'color', srgb(f)) for p, f in ((.5, '#a59682'), (.65, '#7e7c79'), (.82, '#b7a48c'))]
    gr = k.farbe(k.rausch(1.7, 5.), '#a9a69e', '#bcb8ae'); gr = k.farbe(k.m('MULTIPLY', k.m('SUBTRACT', k.rausch(170., 2.), .4), .35, clamp=True), gr, '#8c8982'); col = k.farbe(s2, gr, k.farbe(r2, '#8f8779', '#c6bfb1')); col = k.farbe(st, col, ra.outputs[0]); return k.fertig(col, .74, k.bump(k.m('ADD', st, k.m('MULTIPLY', k.rausch(90., 3.), .5)), .18, .004))
def schnitt():
    """Schnittfläche bei y = 0: Asphalt, Schotter, Abdichtung, dicke bewehrte Decke, Saalwände, Bodenplatte, Erdreich"""
    X = 9.0; bw = SB + WAND; be = betonschnitt_mat(); O = []
    k = Kn('h_asphaltschnitt'); d, c = k.voro(62.); r = k.xyz(c)[0]; col = k.farbe(k.m('MULTIPLY', k.stufe(d, .30, .40, 1., 0.), k.stufe(r, .35, .45)), '#1d1e20', k.farbe(r, '#4a4a4b', '#9a958c')); am = k.fertig(col, .7, k.bump(d, .25, .004))
    k = Kn('h_split'); d, c = k.voro(26., k.strecke((1, 1, 1.3))); r = k.xyz(c)[0]; am2 = k.fertig(k.farbe(k.stufe(d, .34, .42, 1., 0.), '#232325', k.farbe(r, '#5c5b5a', '#aaa296')), .7, k.bump(d, .35, .006))
    fuge = M('h_bitumen', '#0e0e10', .5); putz = M('h_estrich', '#b9b3a6', .85, bump=.2, bscale=60)
    sand = Kn('h_sand'); q = sand.rausch(38., 4.); sand = sand.fertig(sand.farbe(q, '#4d4338', '#7b6d5b'), .95, sand.bump(q, .5, .01))
    k = Kn('h_erde'); g = k.rausch(1.1, 6., .6, k.strecke((1, 1, 2.6))); d, c = k.voro(9.); r = k.xyz(c)[0]; e_ = k.farbe(k.stufe(g, .35, .68), '#3b2a1d', '#6e4d30'); e_ = k.farbe(k.m('MULTIPLY', k.stufe(d, .20, .26, 1., 0.), k.stufe(r, .72, .75)), e_, k.farbe(k.xyz(c)[1], '#8b7a66', '#5e5751')); er = k.fertig(e_, .96, k.bump(k.m('ADD', k.rausch(14., 6., .65), k.m('MULTIPLY', d, .3)), .9, .05))
    Q = lambda n, m, L, y=0.: O.append(tafeln(n, [(stehend(a, b, c, d, y), [(0, 0), (1, 0), (1, 1), (0, 1)]) for a, b, c, d in L], m))
    Q('s_asphalt', am, [(-X, X, -.040, 0.)]); Q('s_split', am2, [(-X, X, -.105, -.040)]); Q('s_sand', sand, [(-X, X, -.345, -.105)], .030); Q('s_bitumen', fuge, [(-bw - .02, bw + .02, -.362, -.345), (-bw - .02, -bw, ZF - .42, -.362), (bw, bw + .02, ZF - .42, -.362)]); Q('s_beton', be, [(-bw, bw, ZD, -.362), (-bw, -SB, ZF - .42, ZD), (SB, bw, ZF - .42, ZD), (-SB, SB, ZF - .42, ZF - .075)]); Q('s_estrich', putz, [(-SB, SB, ZF - .075, ZF - .007)]); Q('s_lino', M('h_linokante', '#49645a', .4), [(-SB, SB, ZF - .007, ZF)])
    Q('s_erde', er, [(-X, -bw - .02, -11, -.345), (bw + .02, X, -11, -.345), (-bw - .02, bw + .02, -11, ZF - .60)]); Q('s_kies', sand, [(-bw - .02, bw + .02, ZF - .60, ZF - .42)], .03)
    [Q('s_kante', sand, [], .0) for _ in ()]; quader([(-X, X, .0, .03, -.106, -.104)], fuge, 's_lippe')
    # Schottersteine: echte Steine, dicht gepackt
    R_ = np.random.default_rng(6); K = []
    for i, c in enumerate(('#9b958a', '#7d7a76', '#b8ad9b', '#6a6866', '#a3917b', '#8a8c8e')):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); o = bpy.context.object; me = o.data; P = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
        for _ in range(7): n = R_.normal(size=3); n /= np.linalg.norm(n); h = R_.uniform(.52, .82); t = P @ n; P -= np.maximum(t - h, 0)[:, None] * n          # ebene Bruchflächen
        P *= R_.uniform(.8, 1.15, 3); me.vertices.foreach_set('co', P.ravel()); me.materials.append(mat(f'h_schotter{i}', c, .8, bump=.25, bscale=9)); bpy.data.objects.remove(o); K.append(me)
    def pack(x0, x1, z0, z1, n, s0, s1, seed):
        R2 = np.random.default_rng(seed); G = {}; L = [[] for _ in K]; P = []
        for _ in range(n * 9):
            s_ = R2.uniform(s0, s1); x, z = R2.uniform(x0, x1), R2.uniform(z0 + s_ * .8, z1 - s_ * .8); ix, iz = int(x / .12), int(z / .12); nb = [q for a in (-1, 0, 1) for b in (-1, 0, 1) for q in G.get((ix + a, iz + b), ())]
            if any((x - a) ** 2 + (z - b) ** 2 < ((s_ + c) * .80) ** 2 for a, b, c in nb): continue
            G.setdefault((ix, iz), []).append((x, z, s_)); P.append((x, z, s_))
            if len(P) >= n: break
        for i, (x, z, s_) in enumerate(P): L[i % len(K)].append((x, .030 - s_ * .10, z, R2.random() * TAU, s_))
        [streuen(f'schotter{seed}_{i}', me, l) for i, (me, l) in enumerate(zip(K, L)) if l]
    pack(-4.6, 4.6, -.345, -.105, 1500, .016, .042, 1); pack(-4.6, 4.6, ZF - .60, ZF - .42, 900, .018, .045, 2)
    # Bewehrung: angeschnittene Stahlstäbe
    st = mat('h_stahl', '#6f6761', .42, metal=1., noise=.12, nscale=60); V, F = [], []
    def stab(x, z, r=.0095):
        n = len(V); V.extend([(x + r * math.cos(TAU * i / 12), -.003, z + r * math.sin(TAU * i / 12)) for i in range(12)] + [(x + r * math.cos(TAU * i / 12), .004, z + r * math.sin(TAU * i / 12)) for i in range(12)]); F.append(tuple(n + i for i in range(12))); F.extend([(n + i, n + 12 + i, n + 12 + (i + 1) % 12, n + (i + 1) % 12) for i in range(12)])
    for i in range(int(2 * bw / .15)): x = -bw + .10 + .15 * i; stab(x, -.425); stab(x, ZD + .06, .0125); stab(x, ZF - .36, .0105); stab(x, ZF - .13)
    for q in (-1, 1): [stab(q * (SB + a), ZD - .15 - .2 * i) for a in (.055, WAND - .055) for i in range(17)]
    me = bpy.data.meshes.new('bewehrung'); me.from_pydata(V, [], F); me.materials.append(st); me.update(); link(bpy.data.objects.new('bewehrung', me)); return O

# ---------- Krankenhaus ----------
def lino_mat():
    k = Kn('h_lino'); x, y, _ = k.xyz(); ax = k.m('ABSOLUTE', x); g = k.rausch(5.5, 7., .62, k.strecke((1.5, .55, 1)), 1.1); f = k.rausch(60., 2.); t = k.m('ADD', k.m('MULTIPLY', g, .75), k.m('MULTIPLY', f, .25)); gang = k.farbe(t, '#8f9c8b', '#b4bba8'); seite = k.farbe(t, '#63796d', '#82968a'); col = k.farbe(k.stufe(ax, .803, .807), gang, seite); band = k.m('MULTIPLY', k.stufe(ax, .803, .806), k.stufe(ax, .872, .875, 1., 0.)); col = k.farbe(band, col, '#2f4a40')
    fu = k.m('MULTIPLY', k.stufe(k.m('ABSOLUTE', k.m('SUBTRACT', k.m('PINGPONG', y, 4.4), 4.4)), .0, .004, 1., 0.), .4); col = k.farbe(fu, col, '#33463e'); return k.fertig(col, k.m('MULTIPLY_ADD', k.rausch(1.6, 4.), .10, .09), k.bump(k.rausch(3.2, 2.), .035, .02), Specular_IOR_Level=.62, Coat_Weight=.35, Coat_Roughness=.06)
def bett_netz():
    """weißes Stahlrohrbett mit Matratze, Kissen, gefalteter Wolldecke; Kopf bei x = 0 an der Wand, Fuß bei x = 1,97; dazu Nachttisch, Vorhangschiene, Vorhang, Leselampe"""
    e = empty('bett'); P = lambda o: parent(o, e); w = M('h_emaille', '#f2f1ea', .22, coat=.6, coat_rough=.08); ch = M('h_chrom', '#d9dde0', .16, metal=1.); la = M('h_laken', '#f6f4ee', .85, sheen=.35, bump=.10, bscale=14); gum = M('h_gummi', '#3b3e3f', .6); mi = M('h_mint', '#a8d0bd', .30, coat=.35)
    k = Kn('h_decke'); x, y, _ = k.xyz(); co = k.rausch(240., 2.); wo = k.farbe(co, '#2f5b60', '#477a7d'); st = k.m('MINIMUM', *[k.m('ABSOLUTE', k.m('SUBTRACT', k.m('ABSOLUTE', y), v)) for v in (.225, .275)]); wo = k.farbe(k.stufe(st, .012, .015, 1., 0.), wo, '#efe6d0'); wm = k.fertig(wo, .95, k.bump(co, .35, .004), Sheen_Weight=.5); wm.name = 'h_decke'
    for x0, h, r in ((0., 1.06, .0165), (1.965, .80, .0165)):
        P(zug([(x0, -.42, .09), (x0, -.42, h), (x0, .42, h), (x0, .42, .09)], r, w, 12, .15, 7)); P(zug([(x0, -.42, .43), (x0, .42, .43)], .011, w, 8)); [P(zug([(x0, yy, .43), (x0, yy, h)], .0075, w, 8)) for yy in (-.28, -.14, 0, .14, .28)]
        for q in (-1, 1): P(cyl('rolle', .045, .028, (x0, q * .42, .045), gum, (math.pi / 2, 0, 0), 20, .006)); P(box('gabel', (.03, .044, .05), (x0, q * .42, .085), ch, .006, 2))
    [P(box('holm', (1.93, .028, .065), (.982, q * .41, .425), w, .008, 2)) for q in (-1, 1)]
    P(box('matratze', (1.88, .86, .15), (.985, 0, .53), la, .055, 5)); ki = P(box('kissen', (.40, .64, .13), (.27, 0, .655), la, .062, 6)); ki.rotation_euler = (0, -.10, 0)
    for i in range(4): P(box('decke', (.50 - .008 * i, .74 - .012 * i, .036), (1.54 + .004 * (i % 2), .003 * (-1) ** i, .624 + .0345 * i), wm, .0175, 4))
    P(box('handtuch', (.24, .30, .022), (1.54, 0, .755), la, .0105, 3)); P(box('handtuch', (.235, .295, .020), (1.541, 0, .774), la, .0095, 3))
    # Nachttisch
    nx, ny = .25, .74; P(box('nt', (.40, .42, .62), (nx, ny, .47), w, .016, 3)); P(box('ntp', (.43, .45, .026), (nx, ny, .795), mi, .010, 3)); P(box('lade', (.012, .37, .15), (nx + .200, ny, .685), w, .006, 2)); P(box('tuer', (.012, .37, .40), (nx + .200, ny, .385), w, .006, 2)); [P(cyl('knopf', .013, .03, (nx + .222, ny, z), ch, (0, math.pi / 2, 0), 14, .004)) for z in (.685, .53)]; [P(cyl('fuss', .012, .17, (nx + a * .17, ny + b * .18, .085), ch, verts=10)) for a in (-1, 1) for b in (-1, 1)]
    # Vorhangschiene mit Aufhängung und gerafftem Vorhang an der Wandseite
    zs = 2.28; P(zug([(-.03, -.66, zs), (1.99, -.66, zs)], .011, ch, 8)); P(cyl('abh', .0065, -ZF + ZD - zs, (1.99, -.66, (zs + ZD - ZF) / 2), ch, verts=8)); P(box('eck', (.034, .034, .034), (1.99, -.66, zs), ch, .008, 2))
    vo = M('h_vorhang', '#cfe3d6', .85, sheen=.4); V, F = [], []; nx_, nz = 60, 8
    for j in range(nz + 1):
        v = j / nz; z = zs - .03 - v * 1.86
        for i in range(nx_ + 1): u = i / nx_; V.append((.02 + .36 * u * (1 + .10 * v), -.66 + (.040 + .018 * v) * math.sin(u * TAU * 6.5 + .5 * v) + .010 * math.sin(u * 31), z))
    F = [(j * (nx_ + 1) + i, j * (nx_ + 1) + i + 1, (j + 1) * (nx_ + 1) + i + 1, (j + 1) * (nx_ + 1) + i) for j in range(nz) for i in range(nx_)]; me = bpy.data.meshes.new('vorhang'); me.from_pydata(V, [], F); me.materials.append(vo); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); P(link(bpy.data.objects.new('vorhang', me)))
    P(box('lampe_w', (.05, .10, .10), (-.005, .30, 1.52), w, .02, 3)); P(zug([(.0, .30, 1.52), (.14, .30, 1.62), (.20, .30, 1.60)], .008, ch, 8, .05)); sch = P(lathe('schirm', [(.018, .06), (.045, .045), (.078, -.02), (.080, -.03), (.074, -.02), (.04, .035)], [w], 24)); sch.location = (.215, .30, 1.57); sch.rotation_euler = (0, .35, 0)
    me = netz([e], 'h_bett'); return me
def saal():
    """langer Krankensaal unter dem Hof; gibt die Lampen zurück: [(y, Leuchtmaterial-Knoten, Flächenlampe)]"""
    O0 = set(bpy.data.objects); w = Kn('h_wand_o'); q = w.rausch(1.2, 5.); wo = w.fertig(w.farbe(q, '#e9e6da', '#f1efe6'), .72, w.bump(w.rausch(28., 4.), .10, .006)); w = Kn('h_wand_u'); q = w.rausch(1.1, 4.); wu = w.fertig(w.farbe(q, '#93c4ac', '#a4cfb9'), .20, w.bump(w.rausch(9., 3.), .05, .012), Coat_Weight=.35, Coat_Roughness=.08); de = M('h_saaldecke', '#eeece4', .85, bump=.08, bscale=30); str_ = M('h_strich', '#2c5a49', .35, coat=.4); so = M('h_sockel', '#31493f', .4)
    zs = ZF + 1.42; bo = flaeche('saalboden', -SB, SB, .005, SL, ZF, lino_mat()); flaeche('saaldecke', -SB, SB, 0, SL, ZD, de)
    for s_ in (-1, 1):
        x = s_ * SB; W = lambda n, a, b, m, dx=0.: tafeln(n, [([(x - s_ * dx, 0, a), (x - s_ * dx, SL, a), (x - s_ * dx, SL, b), (x - s_ * dx, 0, b)], [(0, 0), (1, 0), (1, 1), (0, 1)])], m); W('wand_u', ZF, zs, wu); W('wand_o', zs, ZD, wo); quader([(min(x, x - s_ * .006), max(x, x - s_ * .006), .0, SL, zs - .016, zs + .016)], str_); quader([(min(x, x - s_ * .014), max(x, x - s_ * .014), .0, SL, ZF, ZF + .10)], so)
        for dx, dz, r, m in ((.13, .13, .058, M('h_rohr_w', '#e6e5dc', .35, coat=.3)), (.29, .10, .034, M('h_rohr_m', '#7fae9a', .35, coat=.3)), (.38, .09, .022, M('h_chrom', '#d9dde0', .16, metal=1.))): zug([(x - s_ * dx, .0, ZD - dz), (x - s_ * dx, SL, ZD - dz)], r, m, 14)
        quader([(min(x - s_ * .02, x - s_ * .44), max(x - s_ * .02, x - s_ * .44), y, y + .05, ZD - .028, ZD) for y in np.arange(1.0 + TAKT / 2, SL, TAKT)] + [(min(x - s_ * .185, x - s_ * .225), max(x - s_ * .185, x - s_ * .225), y, y + .05, ZD - .20, ZD) for y in np.arange(1.0 + TAKT / 2, SL, TAKT)], M('h_schelle', '#b9bcb8', .4, metal=.6))
    # Stirnwand mit Doppeltür
    hw = tafeln('stirn', [(stehend(-SB, SB, ZF, zs, SL), [(0, 0)] * 4)], wu); tafeln('stirn', [(stehend(-SB, SB, zs, ZD, SL), [(0, 0)] * 4)], wo); tw = M('h_tuer', '#dfe3da', .3, coat=.4); [box('tuer', (.86, .05, 2.2), (q * .44, SL - .03, ZF + 1.1), tw, .008, 2) for q in (-1, 1)]; quader([(-.98, -.88, SL - .07, SL, ZF, ZF + 2.32), (.88, .98, SL - .07, SL, ZF, ZF + 2.32), (-.98, .98, SL - .07, SL, ZF + 2.22, ZF + 2.32)], M('h_zarge', '#5f8c79', .35)); [box('stoss', (.80, .01, .26), (q * .44, SL - .06, ZF + .16), M('h_chrom', '#d9dde0', .16, metal=1.), 0) for q in (-1, 1)]
    # Betten
    bn = bett_netz(); nb = int((SL - 1.4) / TAKT); BE = []
    for i in range(nb):
        for s_ in (-1, 1): o = kopie(bn, (s_ * (SB - .035), 1.0 + TAKT * i, ZF)); o.scale = (-s_, 1, 1); BE.append(o)
    pf = HT.holen('nummern.png', HT.nummern); k = Kn('h_nummer'); uv = k.N.new('ShaderNodeUVMap').outputs[0]; nm = k.fertig(k.bild(pf, uv, 'EXTEND'), .25, Coat_Weight=.5); Q = []
    for i in range(min(nb, 24)):
        for s_ in (-1, 1): n = 2 * i + (0 if s_ < 0 else 1); u, v = (n % 8) / 8, 1 - (n // 8 + 1) / 6; y = 1.0 + TAKT * i; x = s_ * (SB - .012); a, b = (y - .11, y + .11) if s_ < 0 else (y + .11, y - .11); Q.append(([(x, a, ZF + 1.72), (x, b, ZF + 1.72), (x, b, ZF + 1.852), (x, a, ZF + 1.852)], [(u, v), (u + 1 / 8, v), (u + 1 / 8, v + 1 / 6), (u, v + 1 / 6)]))
    tafeln('nummern', Q, nm)
    ch = M('h_chrom', '#d9dde0', .16, metal=1.); [zug([(q * (SB - .035 - 1.99), 1.0 - .66, ZF + 2.28), (q * (SB - .035 - 1.99), SL, ZF + 2.28)], .011, ch, 10) for q in (-1, 1)]       # beginnt genau am Eckstück der ersten Querschiene
    # Kugelleuchten aus Opalglas in zwei Reihen, je Paar ein eigenes Leuchtmaterial und eine unsichtbare Flächenlampe
    LA = []; zl, rl, xl = -1.60, .155, 1.22; kg = lathe('kugel', [(rl * math.sin(a), -rl * math.cos(a)) for a in np.linspace(0, math.pi * .90, 22)], [M('h_emaille')], 36); gl = kg.data; bpy.data.objects.remove(kg); e = empty('pendel'); [parent(o, e) for o in (cyl('stab', .008, -zl + ZD - rl * .9, (0, 0, (zl + rl * .9 + ZD) / 2 - zl), ch, verts=10), cyl('dose', .055, .030, (0, 0, ZD - .015 - zl), ch, verts=24, bevel=.008), lathe('fassung', [(.0, rl + .055), (.036, rl + .052), (.052, rl + .020), (.060, rl * .84), (.050, rl * .82)], [ch], 28))]; pn = netz([e], 'h_pendel')
    for i in range(nb):
        y = 1.0 + TAKT * i; m, b = emis(f'h_l{i}', '#ffedcc', 0.); b.inputs['Base Color'].default_value = srgb('#e6e3d8'); b.inputs['Roughness'].default_value = .22; m.cycles.emission_sampling = 'NONE'
        for q in (-1, 1): g = kopie(gl, (q * xl, y, zl)); g.material_slots[0].link = 'OBJECT'; g.material_slots[0].material = m; g.visible_shadow = False; g.visible_diffuse = False; kopie(pn, (q * xl, y, zl)).visible_shadow = False
        l = bpy.data.lights.new(f'h_a{i}', 'AREA'); l.shape = 'RECTANGLE'; l.size = 2.75; l.size_y = .32; l.color = (1., .90, .74); l.energy = 0.; a = link(bpy.data.objects.new(f'h_a{i}', l)); a.location = (0, y, zl - rl - .02); a.visible_camera = False; a.visible_glossy = False; LA.append((y, b.inputs['Emission Strength'], l))
    # Schild „Station 3“ über dem Mittelgang
    k = Kn('h_schild'); uv = k.N.new('ShaderNodeUVMap').outputs[0]; sm = k.fertig(k.bild(HT.holen('schild.png', HT.schild), uv, 'EXTEND'), .32, Coat_Weight=.5); sy, sz, b, h = .46, ZD - .355, 1.24, .324; tafeln('schild', [(stehend(-b / 2, b / 2, sz - h / 2, sz + h / 2, sy - .0165), [(0, 0), (1, 0), (1, 1), (0, 1)])], sm); box('schildk', (b + .02, .03, h + .02), (0, sy, sz), M('h_emaille', '#f2f1ea', .22, coat=.6, coat_rough=.08), .008, 2); [cyl('stange', .008, ZD - sz - h / 2, (q * .50, sy, (ZD + sz + h / 2) / 2), ch, verts=10) for q in (-1, 1)]; [cyl('rosette', .030, .012, (q * .50, sy, ZD - .006), ch, verts=20, bevel=.004) for q in (-1, 1)]
    return LA, bo, [o for o in bpy.data.objects if o not in O0]
def luke(y, z):
    """runder Deckel im Boden des Mittelgangs: Edelstahlrahmen, Auflagering, gusseiserner Deckel"""
    dk, sk = deckel(); dk.location = (0, y, z); fr = brushed('h_rahmen', '#b9bcbc', .30, bump=.01); be = bpy.data.materials.get('ringbeton') or mat('ringbeton', '#8f8a82', .8, bump=.5, bscale=14); a = lathe('luke_rahmen', [(.4655, -.125), (.4655, .001), (.4685, .004), (.553, .004), (.560, .001), (.560, -.02)], [fr], 96); a.location = (0, y, z); b = lathe('luke_sitz', [(.468, -.1245), (.425, -.1245), (.418, -.132), (.418, -.30)], [be], 96); b.location = (0, y, z); return dk, sk

# ---------- Schule (1960er Jahre) ----------
def schule():
    O = []; y0 = YS; P = O.append; pu = Kn('h_putz'); q = pu.rausch(.5, 5.); x, y, z = pu.xyz(); sm = pu.stufe(z, .4, 1.6, .86, 1.); pz = pu.fertig(pu.mal(pu.farbe(q, '#d6c8a8', '#e2d6ba'), sm), .88, pu.bump(pu.rausch(42., 4.), .22, .008)); pan = M('h_paneel', '#6f9fb3', .45, coat=.15); ra = M('h_rahmen_w', '#efece2', .35, coat=.3); soc = M('h_sockelstein', '#77726a', .85, bump=.35, bscale=26); att = M('h_attika', '#4a4f52', .45, metal=.4); zi = M('h_zink', '#8f979b', .42, metal=1.); ant = M('h_anthrazit', '#2a2e33', .4, coat=.2); bet = M('h_sichtbeton', '#c4beb1', .8, bump=.18, bscale=12)
    k = Kn('h_naturstein'); br = k.N.new('ShaderNodeTexBrick'); br.offset = .5; br.inputs['Scale'].default_value = 1.; br.inputs['Mortar Size'].default_value = .009; br.inputs['Brick Width'].default_value = 1.04; br.inputs['Row Height'].default_value = .52; [setattr(br.inputs[a], 'default_value', srgb(c)) for a, c in (('Color1', '#b9a88a'), ('Color2', '#cdbd9f'), ('Mortar', '#7d705b'))]; vv = k.N.new('ShaderNodeCombineXYZ'); xx = k.xyz(); k.L.new(k.m('ADD', xx[0], .52), vv.inputs[0]); k.L.new(xx[2], vv.inputs[1]); k.L.new(vv.outputs[0], br.inputs['Vector']); ns = k.fertig(k.farbe(k.m('MULTIPLY', k.rausch(3., 5.), .35), br.outputs[0], '#a8946f'), .8, k.bump(br.outputs[1], .5, .01, k.bump(k.rausch(24., 4.), .15, .01)))
    ST, z00, sh = 3, .45, 3.25; zo = z00 + ST * sh; cb = 2.6                                     # Geschosse, Sockelhöhe, Geschosshöhe, Traufe, halbe Breite des Mittelbaus
    k = Kn('h_scheibe'); uv = k.N.new('ShaderNodeUVMap').outputs[0]; bi = k.bild(HT.holen('fenster.png', HT.fenster_atlas), uv, 'EXTEND'); sch = k.fertig(k.mal(bi, .85), .05, Coat_Weight=1., Coat_Roughness=.02, Specular_IOR_Level=.6); k.setz(k.b.inputs['Emission Color'], bi); k.b.inputs['Emission Strength'].default_value = .10
    R_ = np.random.default_rng(14); GL = []; RA = []; PA = []; x0, x1, n = cb + .42, SBR - .42, 8; b = (x1 - x0) / n
    P(quader([(q * cb if q > 0 else -SBR, SBR if q > 0 else -cb, y0 + .12, y0 + 9, z00, zo) for q in (-1, 1)], pz)); W = []          # Baukörper, davor die Wandstreifen
    for s_ in (-1, 1):
        X = lambda a, c: (min(s_ * a, s_ * c), max(s_ * a, s_ * c)); W += [X(cb, x0 - .02) + (y0, y0 + .14, z00, zo), X(x1 + .02, SBR) + (y0, y0 + .14, z00, zo)]
        for g in range(ST):
            zf = z00 + g * sh; a, c = zf + .98, zf + 2.70; W += [X(x0 - .02, x1 + .02) + (y0, y0 + .14, c, zf + sh), X(x0 - .02, x1 + .02) + (y0, y0 + .14, zf, zf + .14)]; PA += [X(x0 + b * i + .012, x0 + b * (i + 1) - .012) + (y0 + .022, y0 + .14, zf + .16, a - .05) for i in range(n)]; RA += [X(x0 - .02, x1 + .02) + (y0 - .07, y0 + .1, a - .05, a), X(x0 - .02, x1 + .02) + (y0 + .015, y0 + .1, c - .055, c), X(x0 - .02, x1 + .02) + (y0 + .02, y0 + .1, a, a + .05), X(x0 - .02, x1 + .02) + (y0 + .02, y0 + .1, c - .52, c - .47)]
            for i in range(n + 1): xm = x0 + b * i; RA.append(X(xm - .032, xm + .032) + (y0 + .010, y0 + .1, a, c))
            for i in range(n):
                xa, xb = X(x0 + b * i + .03, x0 + b * (i + 1) - .03); t = int(R_.integers(12)); u, v = (t % 6) / 6, .5 if t < 6 else 0.; kipp = .10 if R_.random() < .22 else 0.; GL.append((stehend(xa, xb, a + .05, c - .52, y0 + .075), [(u + .002, v + .004), (u + 1 / 6 - .002, v + .004), (u + 1 / 6 - .002, v + .36), (u + .002, v + .36)])); o_ = stehend(xa, xb, c - .47, c - .055, y0 + .075); o_[2] = (xb, y0 + .075 - kipp * 0, c - .055); GL.append((o_, [(u + .002, v + .37), (u + 1 / 6 - .002, v + .37), (u + 1 / 6 - .002, v + .496), (u + .002, v + .496)]))
    P(quader(W, pz)); P(quader(PA, pan)); P(quader(RA, ra)); P(tafeln('scheiben', GL, sch)); P(quader([(-SBR - .04, -3.3, y0 - .06, y0 + 9, 0, z00), (3.3, SBR + .04, y0 - .06, y0 + 9, 0, z00)], soc))
    P(box('attika', (2 * SBR + .7, 9.6, .30), (0, y0 + 4.45, zo + .15), att, .03, 2)); P(box('dachrand', (2 * SBR + .74, 9.64, .05), (0, y0 + 4.45, zo + .315), zi, .012, 2))
    for s_ in (-1, 1):
        for xr in (cb + .18, SBR - .18): P(cyl('fallrohr', .052, zo - .1, (s_ * xr, y0 - .085, (zo - .1) / 2 + .1), zi, verts=16)); P(quader([(s_ * xr - .07, s_ * xr + .07, y0 - .15, y0, z, z + .03) for z in (1.6, 4.4, 7.2, 9.6)], zi))
        P(box('kamin', (1.1, 1.0, .9), (s_ * 7.6, y0 + 5, zo + .75), bet, .04)); P(cyl('luefter', .20, .7, (s_ * 4.6, y0 + 3.6, zo + .65), zi, verts=24, bevel=.03))
    # Mittelbau mit Treppenhausfenster, Uhr, Vordach, Tür
    yv = y0 - .55; ho = 11.15; tb, th = 1.95, 2.62; P(quader([(-cb, -tb, yv, y0 + 6, 0, ho), (tb, cb, yv, y0 + 6, 0, ho), (-tb, tb, yv, y0 + 6, z00 + th, 4.62), (-tb, tb, yv, y0 + 6, 6.20, ho), (-cb, cb, yv + .3, y0 + 6, 0, z00)], ns)); P(box('abdeck', (2 * cb + .12, 6.7, .07), (0, y0 + 2.7, ho + .035), zi, .015, 2))
    GL2 = []; RA2 = [];
    for i in range(5): a = -tb + i * 2 * tb / 5; t = (0, 3, 6, 3, 8)[i]; u, v = (t % 6) / 6, .5 if t < 6 else 0.; GL2.append((stehend(a + .03, a + 2 * tb / 5 - .03, 4.66, 6.16, yv + .12), [(u + .002, v + .004), (u + 1 / 6 - .002, v + .004), (u + 1 / 6 - .002, v + .496), (u + .002, v + .496)]))
    RA2 += [(-tb + i * 2 * tb / 5 - .035, -tb + i * 2 * tb / 5 + .035, yv + .04, yv + .16, 4.62, 6.20) for i in range(6)] + [(-tb, tb, yv + .04, yv + .16, 4.62, 4.68), (-tb, tb, yv + .04, yv + .16, 6.14, 6.20), (-tb - .05, tb + .05, yv - .06, yv + .10, 4.56, 4.62)]; P(tafeln('tscheiben', GL2, sch)); P(quader(RA2, ra))
    ur = M('h_uhrrand', '#23272b', .35, coat=.5); k = Kn('h_uhr'); uv = k.N.new('ShaderNodeUVMap').outputs[0]; ub = k.bild(HT.holen('uhr.png', HT.uhr), uv, 'EXTEND'); um = k.fertig(ub, .4, Coat_Weight=.3); ru, zu = 1.06, 8.62; n = 64; me = bpy.data.meshes.new('uhr'); me.from_pydata([(ru * .97 * math.cos(TAU * i / n), 0, ru * .97 * math.sin(TAU * i / n)) for i in range(n)], [], [tuple(range(n))]); me.materials.append(um); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', (.5 + .5 * math.cos(TAU * i / n), .5 + .5 * math.sin(TAU * i / n))) for i in range(n)]; me.update(); u_ = link(bpy.data.objects.new('uhr', me)); u_.location = (0, yv - .11, zu); r_ = lathe('uhrring', [(ru * .965, -.115), (ru * .965, -.150), (ru, -.165), (ru + .045, -.140), (ru + .045, 0)], [ur], 72); r_.rotation_euler = (-math.pi / 2, 0, 0); r_.location = (0, yv, zu); r_.scale = (1, 1, -1); O += [u_, r_]
    vd = 3.28; yk = yv - 2.75; P(box('vordach', (6.3, 2.95, .22), (0, yv - 1.32, vd + .11), bet, .02, 2)); P(box('vordachkante', (6.36, 3.01, .06), (0, yv - 1.32, vd + .245), zi, .01, 2)); [P(cyl('stuetze', .065, vd, (q * 2.78, yk + .22, vd / 2), ra, verts=28)) for q in (-1, 1)]
    t3 = text3d('SCHULE', .80, ant, .035, .006, IT8, space=1.16); t3.location = (0, yk + .28, vd + .275 + .291); O.append(t3)
    P(quader([(-3.3, 3.3, yv - 2.60, yv + .3, 0, .45)], bet)); P(quader([(-3.3, 3.3, yv - 2.60 - .34 * (i + 1), yv - 2.60 - .34 * i, 0, .45 - .15 * (i + 1)) for i in range(2)], bet)); P(quader([(-3.3, 3.3, yv - 2.60 - .34 * i + (-.004), yv - 2.60 - .34 * i + .05, .45 - .15 * i - .001, .45 - .15 * i + .003) for i in range(3)], ant))
    for s_ in (-1, 1): ys = yv - 2.60; P(zug([(s_ * 2.55, ys - .74, .0), (s_ * 2.55, ys - .74, .92), (s_ * 2.55, ys + .10, 1.37), (s_ * 2.55, ys + .75, 1.37), (s_ * 2.55, ys + .75, .45)], .022, zi, 12, .08))
    k = Kn('h_foyer'); uv = k.N.new('ShaderNodeUVMap').outputs[0]; bi = k.bild(HT.holen('foyer.png', HT.foyer), uv, 'EXTEND'); fm = k.fertig(k.mal(bi, .55), .05, Coat_Weight=1., Coat_Roughness=.02); k.setz(k.b.inputs['Emission Color'], bi); k.b.inputs['Emission Strength'].default_value = .42; P(tafeln('foyer', [(stehend(-tb, tb, z00, z00 + th, yv + .205), [(0, 0), (1, 0), (1, 1), (0, 1)])], fm))
    al = M('h_alu', '#b8bcbd', .35, metal=1.); TU = [(-tb, -tb + .06), (-1.02, -.95), (-.035, .035), (.95, 1.02), (tb - .06, tb)]; P(quader([(a, c, yv + .16, yv + .25, z00, z00 + th) for a, c in TU] + [(-tb, tb, yv + .16, yv + .25, z00 + th - .07, z00 + th), (-tb, tb, yv + .16, yv + .25, z00 + 2.10, z00 + 2.17), (-tb, tb, yv + .17, yv + .24, z00, z00 + .12)], al)); [P(cyl('griff', .018, .62, (q * .13, yv + .10, z00 + 1.08), al, verts=12)) for q in (-1, 1)]
    # Pflanzkübel mit Buchs links und rechts der Treppe
    for s_ in (-1, 1): t = lathe('kuebel', [(.0, .0), (.36, .0), (.46, .62), (.48, .66), (.48, .72), (.43, .72), (.42, .64), (.0, .62)], [bet], 40); t.location = (s_ * 3.86, yv - 2.55, 0); O.append(t)
    return O

# ---------- Grün ----------
def laubbaum(seed, H, R, z0, n=13000, bl=.105, laub=None, rinde=None):
    """Laubbaum mit verzweigten Ästen und vielen kleinen, geknickten Blättern in Büscheln; Krone als Ellipsoid ab z0"""
    R_ = np.random.default_rng(seed); laub = laub or bpy.data.materials.get('h_laub') or laubmat('h_laub', '#3f6a1d', '#86a83a', .42); rinde = rinde or M('h_rinde', '#5a4a3a', .9, bump=.7, bscale=9); V, F, I = [], [], []
    def ast(P, r0, r1, k=7):
        n0 = len(V); P = [np.array(p, float) for p in P]; m = len(P)
        for i, p in enumerate(P):
            d = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); r = r0 + (r1 - r0) * i / (m - 1); V.extend([tuple(p + r * (math.cos(TAU * j / k) * u + math.sin(TAU * j / k) * v)) for j in range(k)])
        for i in range(m - 1): F.extend([(n0 + i * k + j, n0 + i * k + (j + 1) % k, n0 + (i + 1) * k + (j + 1) % k, n0 + (i + 1) * k + j) for j in range(k)]); I.extend([1] * k)
    zc, hz = (z0 + H) / 2, (H - z0) / 2; bieg = R_.normal(size=2) * .05 * H * .2; st = lambda u: np.array([bieg[0] * u * u, bieg[1] * u * u, u * (z0 + hz * 1.2)]); ast([st(u) + (0, 0, -.1 if u == 0 else 0) for u in np.linspace(0, 1, 7)], H * .021 + .02, H * .008, 9); ast([(0, 0, -.1), (0, 0, .25)], H * .030 + .03, H * .021 + .02, 9)
    C = []; na = 9
    for i in range(na):
        a = TAU * i / na * 1.62 + R_.random() * .5; u = .50 + .46 * i / na; b = st(u); el = R_.uniform(.15, .75); L = R * R_.uniform(.55, .82); d = np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el) * hz / R]); e = b + d * L; mi = (b + e) / 2 + R_.normal(size=3) * .06 * L - np.array([0, 0, .05 * L]); ast([b, mi, e], H * .0085, H * .0032, 6)
        for j in range(5): q = R_.normal(size=3); q /= np.linalg.norm(q); q[2] = abs(q[2]) * .7; s_ = b + (e - b) * R_.uniform(.45, 1.); z_ = s_ + q * R * R_.uniform(.25, .48); ast([s_, (s_ + z_) / 2 + R_.normal(size=3) * .04, z_], H * .0032, H * .0012, 5); C.append(z_)
    while len(C) < 95:         # Büschel auf der Kronenschale
        q = R_.normal(size=3); q /= np.linalg.norm(q); r = R_.uniform(.62, .97) * (1 + .13 * math.sin(3.1 * q[0] + seed) * math.cos(2.7 * q[1] - seed)); C.append(np.array([q[0] * R * r, q[1] * R * r, zc + q[2] * hz * r]))
    C = np.array(C); ci = R_.integers(len(C), size=n); rb = R * R_.uniform(.17, .30, len(C)); d = R_.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = C[ci] + d * (rb[ci] * R_.random(n) ** .42)[:, None] * (1, 1, .78); P[:, 2] = np.maximum(P[:, 2], z0 - .15 * hz)
    N_ = d * .8 + R_.normal(size=(n, 3)) * .7 + (0, 0, .55); N_ /= np.linalg.norm(N_, axis=1)[:, None]; T = np.cross(N_, R_.normal(size=(n, 3))); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(N_, T); s_ = (bl * R_.uniform(.7, 1.3, n))[:, None]; n0 = len(V); knick = N_ * s_ * .22
    Q = np.stack([P - T * s_, P - B * s_ * .52 + knick, P + T * s_ * 1.05, P + B * s_ * .52 + knick], 1).reshape(-1, 3); V = np.concatenate([np.array(V), Q]); FF = [tuple(f) for f in F] + [(n0 + 4 * i, n0 + 4 * i + 1, n0 + 4 * i + 2, n0 + 4 * i + 3) for i in range(n)]
    me = bpy.data.meshes.new(f'h_baum{seed}'); me.from_pydata(V.tolist(), [], FF); me.materials.append(laub); me.materials.append(rinde); me.polygons.foreach_set('material_index', I + [0] * n); me.update(); return me
def busch_netz(seed, r=.5, n=1500, bl=.055):
    """dichter kleiner Strauch (Kugel) aus Blättern"""
    R_ = np.random.default_rng(seed); laub = bpy.data.materials.get('h_laub_b') or laubmat('h_laub_b', '#2d5218', '#5f8a2c', .35); d = R_.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = d * r * (R_.random(n) ** .30)[:, None] * (1 + .10 * np.sin(d @ R_.normal(size=(3, 1)) * 5)); P[:, 2] = np.maximum(P[:, 2], -r * .82); N_ = d + R_.normal(size=(n, 3)) * .55; N_ /= np.linalg.norm(N_, axis=1)[:, None]; T = np.cross(N_, R_.normal(size=(n, 3))); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(N_, T); s_ = (bl * R_.uniform(.7, 1.3, n))[:, None]
    Q = np.stack([P - T * s_, P - B * s_ * .55, P + T * s_, P + B * s_ * .55], 1).reshape(-1, 3); me = bpy.data.meshes.new(f'h_busch{seed}'); me.from_pydata(Q.tolist(), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]); me.materials.append(laub); me.update(); return me
def blatt_netz(seed=1):
    """ein gefallenes Blatt, leicht gewölbt"""
    m = bpy.data.materials.get('h_laub_f') or laubmat('h_laub_f', '#b9862a', '#8f9a34', .2); P = [(0, -.5), (.24, -.18), (.30, .08), (.16, .36), (0, .55), (-.16, .36), (-.30, .08), (-.24, -.18)]; V = [(x, y, .10 * abs(x) + .10 * y * y * (1 if seed % 2 else 1.8)) for x, y in P] + [(0, 0, 0)]; me = bpy.data.meshes.new(f'h_blatt{seed}'); me.from_pydata(V, [], [(i, (i + 1) % 8, 8) for i in range(8)]); me.materials.append(m); me.update(); return me

# ---------- Bank, Schulranzen, Papierkorb ----------
def bank_netz(L=2.0):
    """Holzlattenbank mit Stahlgestell; Sitz zeigt nach −Y"""
    e = empty('bank'); P = lambda o: parent(o, e); k = Kn('h_holz'); g = k.rausch(6., 6., .6, k.strecke((.9, 9., 9.)), .6); oi = k.N.new('ShaderNodeObjectInfo'); isl = k.N.new('ShaderNodeNewGeometry').outputs['Random Per Island']; col = k.mal(k.farbe(g, '#8a5a30', '#c08a50'), k.m('MULTIPLY_ADD', isl, .30, .85)); h = k.fertig(col, .55, k.bump(g, .25, .004), Coat_Weight=.15); s_ = M('h_gestell', '#2f3a38', .45, coat=.2)
    for i in range(5): P(box('latte', (L, .078, .034), (0, -.20 + .098 * i, .455), h, .008, 2))
    for i in range(3): P(box('lehne', (L, .030, .092), (0, .262 + .035 * i, .60 + .125 * i), h, .008, 2, rot=(-.26, 0, 0)))
    for q in (-1, 1):
        x = q * (L / 2 - .30); P(zug([(x, -.22, .0), (x, -.22, .43), (x, .23, .43), (x, .36, .90)], .021, s_, 10, .05)); P(zug([(x, .23, .43), (x, .30, .0)], .021, s_, 10)); [P(cyl('platte', .055, .012, (x, yy, .006), s_, verts=20, bevel=.003)) for yy in (-.22, .30)]
    return netz([e], 'h_bank')
def ranzen_netz(f1, f2):
    """Schulranzen: gerundeter Kasten mit Klappe, Verschluss, Reflektoren, Trägern; steht auf z = 0, Klappe nach −Y"""
    e = empty('ranzen'); P = lambda o: parent(o, e); a = M('h_rz' + f1, f1, .6, bump=.08, bscale=60); b = M('h_rz' + f2, f2, .55, bump=.08, bscale=60); dk = M('h_rzd', '#22262b', .6); re = M('h_rzr', '#e8ecec', .25, coat=.5)
    P(box('korpus', (.30, .19, .37), (0, 0, .195), a, .045, 5)); P(box('klappe', (.306, .05, .27), (0, -.082, .235), b, .024, 4)); P(box('oben', (.306, .196, .05), (0, 0, .362), b, .024, 4)); P(box('fach', (.22, .05, .11), (0, -.105, .085), a, .022, 4)); [P(box('refl', (.045, .008, .12), (q * .108, -.1085, .245), re, .003, 2)) for q in (-1, 1)]; P(box('schloss', (.05, .012, .035), (0, -.111, .165), re, .005, 2)); P(zug([(-.04, .02, .384), (-.035, .02, .425), (.035, .02, .425), (.04, .02, .384)], .009, dk, 8, .02)); [P(zug([(q * .085, .085, .355), (q * .10, .165, .27), (q * .10, .150, .12), (q * .09, .09, .045)], .016, dk, 8, .06)) for q in (-1, 1)]
    return netz([e], 'h_ranzen')
def korb_netz():
    e = empty('korb'); P = lambda o: parent(o, e); g = M('h_korb', '#40584d', .45, coat=.3); P(lathe('k', [(.17, .22), (.20, .78), (.215, .80), (.215, .83), (.195, .83), (.19, .80), (.16, .24), (.0, .23)], [g], 32)); P(cyl('pf', .028, .9, (0, .235, .45), M('h_gestell', '#2f3a38', .45, coat=.2), verts=14)); return netz([e], 'h_korb')
def tischtennis_netz():
    """steinerne Tischtennisplatte, wie sie auf fast jedem Schulhof steht; Länge entlang x"""
    e = empty('tt'); P = lambda o: parent(o, e); be = M('h_ttbeton', '#b7b2a6', .8, bump=.2, bscale=14); gr = M('h_ttgruen', '#2f6b58', .55, coat=.15); w = M('h_ttlinie', '#eceae0', .6); st = M('h_gestell', '#2f3a38', .45, coat=.2)
    P(box('platte', (2.74, 1.525, .075), (0, 0, .7225), be, .012, 3)); P(box('belag', (2.70, 1.485, .006), (0, 0, .7615), gr, .002, 1)); P(quader([(-1.35, 1.35, -.7425, -.7225, .7645, .7652), (-1.35, 1.35, .7225, .7425, .7645, .7652), (-1.35, -1.33, -.7425, .7425, .7645, .7652), (1.33, 1.35, -.7425, .7425, .7645, .7652), (-1.35, 1.35, -.004, .004, .7645, .7652)], w)); [P(box('fuss', (.22, 1.05, .685), (q * .80, 0, .3425), be, .02, 3)) for q in (-1, 1)]
    P(box('netzblech', (.012, 1.66, .125), (0, 0, .838), st, .004, 2)); P(box('netzkante', (.018, 1.67, .014), (0, 0, .904), w, .004, 2)); return netz([e], 'h_tischtennis')
def kreidestuecke():
    """Schachtel mit Straßenkreide und ein paar benutzte Stücke neben dem Hüpfspiel"""
    R_ = np.random.default_rng(12); F_ = ['#ff8fb2', '#ffdf6b', '#7cc6f2', '#86dfae', '#ffb06b', '#c3a4f2', '#faf7ee']; km = [mat(f'h_kreide{i}', c, .95, bump=.15, bscale=80) for i, c in enumerate(F_)]
    for i, (x, y) in enumerate(((.98, 5.66), (1.16, 5.52), (.90, 5.38), (1.08, 5.20), (-1.02, 3.74), (-1.20, 3.92), (.80, 4.98))): L = R_.uniform(.045, .085); cyl('kreide', .0125, L, (x, y, .0125), km[i % 7], (math.pi / 2, 0, R_.random() * TAU), 20, .003)
    e = empty('schachtel'); P = lambda o: parent(o, e); k = M('h_karton', '#3f79b5', .7); P(box('boden', (.20, .12, .004), (0, 0, .002), k, 0)); [P(box('w', (.20, .003, .05), (0, q * .0585, .025), k, 0)) for q in (-1, 1)]; [P(box('w', (.003, .12, .05), (q * .0985, 0, .025), k, 0)) for q in (-1, 1)]; [P(cyl('kr', .012, .09, (-.080 + .0265 * i, (-1) ** i * .004, .052), km[(i * 3) % 7], verts=18, bevel=.003)) for i in range(7)]; P(box('label', (.12, .0015, .032), (0, -.0607, .025), M('h_label', '#f3d24a', .6), 0)); e.location = (1.22, 5.95, 0); e.rotation_euler = (0, 0, .35)
