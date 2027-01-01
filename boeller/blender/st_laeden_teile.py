"""Gemeinsame Teile der beiden Läden (st_nl.py, st_laden.py): Mauerwerk um die Ecke, billiges Schaufensterglas, Holz, Hofleuchten, regelbare Lampen, Tafeln mit runden Ecken."""
from st_basis import *
from g_teile import _map, _rau, _bump, _mal, _misch, _z, _bereich

def eigen(name, f):
    """Material nur einmal je Sitzung"""
    m = bpy.data.materials.get(name); return m if m else f(name)
def backstein(name, c1, c2, fuge='#8f877b', lang=.22, hoch=.0625):
    """Läuferverband, läuft um die Hausecke herum (Koordinate x + y); einzelne Steine dunkler gebrannt, unten leicht verschmutzt"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0]); ad = N.new('ShaderNodeMath'); L.new(sx.outputs[0], ad.inputs[0]); L.new(sx.outputs[1], ad.inputs[1]); co = N.new('ShaderNodeCombineXYZ'); L.new(ad.outputs[0], co.inputs[0]); L.new(sx.outputs[2], co.inputs[1])
        q = N.new('ShaderNodeTexBrick'); q.offset = .5; q.inputs['Scale'].default_value = 1.; q.inputs['Brick Width'].default_value = lang; q.inputs['Row Height'].default_value = hoch; q.inputs['Mortar Size'].default_value = .0055; q.inputs['Mortar Smooth'].default_value = .25; q.inputs['Bias'].default_value = -.15; q.inputs['Color1'].default_value = srgb(c1); q.inputs['Color2'].default_value = srgb(c2); q.inputs['Mortar'].default_value = srgb(fuge); L.new(co.outputs[0], q.inputs['Vector'])
        c = _mal(nt, q.outputs['Color'], _rau(nt, _map(nt, (1, 1, 1)), 1.1, 4, .3, .7, .80, 1.12)); c = _mal(nt, c, _rau(nt, _map(nt, (4.6, 4.6, 16)), 1., 2, .30, .70, .78, 1.16)); c = _mal(nt, c, _bereich(nt, sx.outputs[2], .1, .9, .74, 1.)); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .80
        iv = N.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.; L.new(q.outputs['Fac'], iv.inputs[1]); L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 70, 3, .3, .7), .25, .004, _bump(nt, iv.outputs[0], .7, .010)), b.inputs['Normal'])
    return G_(name, f)
def holz_(name, hell, dunkel, achse=0, rough=.45, coat=.12):
    """Holz mit Maserung entlang einer Achse (0 = x, 1 = y, 2 = z)"""
    def f(nt, b):
        L = nt.links; sc = [15, 15, 15]; sc[achse] = 1.1; n = _rau(nt, _map(nt, tuple(sc)), 1.5, 7, .32, .68, 0, 1, .6); g = _rau(nt, _map(nt, tuple(v * 5 for v in sc)), 1.4, 3, .3, .7, .90, 1.06); L.new(_mal(nt, _misch(nt, n, dunkel, hell), g), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .2; L.new(_bump(nt, n, .12, .004), b.inputs['Normal'])
    return G_(name, f)
def schauglas(name='schauglas', st=.75, rough=.015):
    """Fensterglas ohne Brechung: durchsichtig, spiegelt nach Fresnel (st = Anteil), lässt Licht und Schatten ungehindert durch"""
    def f(n_):
        m = bpy.data.materials.new(n_); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.955, .975, .97, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rough; fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = st; L.new(fr.outputs[0], k.inputs[0]); lp = N.new('ShaderNodeLightPath'); c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; L.new(k.outputs[0], c.inputs[0]); L.new(lp.outputs['Is Camera Ray'], c.inputs[1]); mx = N.new('ShaderNodeMixShader'); L.new(c.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
    return eigen(name, f)
def scheibe(x0, x1, z0, z1, y, m=None): o = uvflaeche('glas', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m or schauglas()); o.visible_shadow = False; return o
def leuchte(name, col, st, basis='#d8d4ca'):
    """Leuchtfläche für Kamera und Spiegelung; Rückgabe (Material, Wertknoten); Stärke = Knoten.inputs[1]"""
    return nurkamera(name, col, st)
def tafel(name, w, h, r, y, m, hinten=False, n=10):
    """bedruckte Fläche mit runden Ecken um den Ursprung in XZ; hinten=True: nach +Y lesbar"""
    P = rrect_poly(w, h, r, n); V = [(x if not hinten else -x, y, z) for x, z in P]; UV = [(x / w + .5, z / h + .5) for x, z in P]; return meshob(name, V, [tuple(range(len(P)))], [UV], [0], [m])
def hofleuchte(b, x, z, m, mi, aus=.46, hoch=.20, r=.115):
    """Schwanenhalsleuchte an der Wand (y = 0); Rückgabe Mitte der Lampenöffnung"""
    b.dreh([(0, .0), (.05, .0), (.05, .014), (.030, .024), (0, .026)], (x, -.001, z), m, 24, (0, -1, 0)); P = [(x, -.02, z)] + [(x, -.02 - aus * .5 * (1 - math.cos(a)) , z + hoch * math.sin(a)) for a in np.linspace(.25, math.pi * .93, 14)]; b.zug(P, .011, m, 10); p = Vector(P[-1]); ax = Vector((0, -.10, -1)).normalized()
    b.dreh([(.0, -.015), (.024, -.015), (.026, .03), (.05, .045), (r * .92, .095), (r, .118), (r + .004, .118)], p, m, 36, ax); b.dreh([(r, .1175), (r * .90, .093), (.046, .048), (0, .040)], p, mi, 36, ax); return p + ax * .085
def kamera_lokal(s, cam):
    """Kameraort in Stationsmetern (für Funken, die sich zur Kamera drehen); braucht keine Aktualisierung der Szene"""
    def welt(o): return (welt(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis
    return np.array(welt(s.wurzel).inverted() @ welt(cam).translation)
def putz_lokal(name, c, c2, fuss):
    """Kratzputz in Stationsmetern (unabhängig von Ort und Maßstab der Station), unten Spritzwasserrand"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0]); k = _misch(nt, _rau(nt, _map(nt, (1.4, 1.4, .22)), 1.1, 5, .38, .72), c, c2); L.new(_misch(nt, _bereich(nt, sx.outputs[2], .85, .25, 0, .6), k, fuss), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .86; o = _map(nt, (1, 1, 1)); L.new(_bump(nt, _rau(nt, o, 95, 4, .3, .7), .5, .005, _bump(nt, _rau(nt, o, 14, 3, .3, .7), .25, .010)), b.inputs['Normal'])
    return G_(name, f)
