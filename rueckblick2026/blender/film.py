# Der ganze Rückblick in Stil 1 „Nachtfassade“: eine einzige Kamerafahrt. Zeitplan in filmplan.py.
#   wand.py  = Fassade mit allen Fächern (Einstieg, Flüge von Fenster zu Fenster, Schluss)      i_<Miniatur>.py = Innenansicht eines Monats, ohne Fassade
# Beide benutzen dieselbe Kamera (Film.kamera), deshalb schließen die Bilder an den Nahtstellen lückenlos an.
from s1_fassade import *
from s1_fassade import _glanz
import filmplan as P

def ort(nr): return Vector((((nr - 1) % 3 - 1) * PX, 0, (3 - (nr - 1) // 3) * PZ))
def tief(t): return t if t < 40 else t - P.DUR
def anfahrt(tau):
    """1 = tiefe, nahe Startansicht, 0 = ganze Wand; Wert und Geschwindigkeit laufen über die Nahtstelle (tau = 0) weiter"""
    v = .60
    if tau >= 0: s = cl(tau / 1.45); return (1 - s) ** 2 * (1 + (2 - v * 1.45) * s)
    s = cl(1 + tau / 2.0); return 3 * s * s - 2 * s ** 3 + (s ** 3 - s * s) * (-v * 2.0)
def NEIGE(t): x = cl((t - 2.35) / 2.35) if t < 40 else 0.; return x ** 3 * (10 - 15 * x + 6 * x * x)
def ganz(t):
    """Ansicht der ganzen Wand (Ort, Ziel, hoch, Linse)"""
    tau = tief(t); a = tau - 1.5; k = anfahrt(tau)
    p = Vector((.66 - .26 * a, -9.75 + .06 * a, 4.05 + .060 * a)); z = Vector((.05 - .02 * a, 0, 3.42 + .008 * a))
    n = NEIGE(t); p = p.lerp(Vector((-.05 - .05 * a, -7.35, 1.75)), n); z = z.lerp(Vector((-.60, 0, .86)), n)      # „mindestens einen Monat hast du schon vergessen“: hinunter zum Oktober, der gerade ausgeht
    return p + Vector((.80, 3.48, -3.78)) * k, z + Vector((.12, 0, .375)) * k, Vector((0, 0, 1)), 33.5
def hell(nr, t):
    if t < 20 and nr != 10 or t < 6: return Z.hell(nr, t)
    if nr == 10 and t < P.OKT_AN: return 0.
    if nr == 10 and t < P.OKT_AN + .3: d = t - P.OKT_AN; return .75 if d < .05 else .35 if d < .10 else .9 if d < .22 else 1.
    d = t - P.AUS.get(nr, 1e9); return 1. if d < 0 else .22 if d < .05 else .55 if d < .09 else max(0., .25 * (1 - (d - .09) / .16))
def innenlicht(name, t):
    """Licht der Miniaturen beim Szenenwechsel im selben Monat: Stadion und Platz werden dunkler, die Kerzen kommen aus dem Dunkel"""
    if t >= P.SCHLUSS: return 1.                                          # Schlussansicht: alle Fächer wieder wie am Anfang
    if name == 'm02_februar': return 1 - .88 * ss(18.95, 19.60, t)
    if name == 'm07_juli': return 1 - .94 * ss(46.20, 46.95, t)
    if name == 'm07b_kerzen': return .10 + .90 * ss(46.75, 47.70, t)
    if name == 'm10_oktober': return 1 - .60 * ss(71.30, 72.10, t)
    if name == 'm10b_laden': return .55 + .45 * ss(71.85, 72.60, t)
    return 1.
FO = {'mrz': 3, 'apr': 4, 'aug': 8, 'sep': 9}; FOTO_IM_FENSTER = {FO[k]: k for k in P.FOTOS if k in FO}; FY, FB = .02, 1.0   # Fototafel in der Öffnung; sichtbare Höhe zu Beginn des Rückzugs

class Film:
    def __init__(s, namen):
        s.G = {}
        for n in namen: m = laden(MODULE.index(n) + 1); m.wurzel.location = ort(P.M[n][0]); s.G[n] = m
        bpy.context.view_layer.update()
    def innen(s, name, t):
        m = s.G[name]; q = t - P.M[name][1]; p, z, u, l = kam_welt(m, 'nah', q); v = (z - p).normalized(); fs, fo = 24., .75
        if hasattr(m, 'fokus'): fs = m.blende; fo = (m.wurzel.matrix_world @ Vector(m.fokus(q)) - p).dot(v)
        return p, v, u, l, fs, fo
    def foto(s, nr): d = FB / (36 / 43.5); return ort(nr) + Vector((0, FY - d, H / 2)), Vector((0, 1, 0)), Vector((0, 0, 1)), 43.5, 24., d
    def szene(s, nr, t): return P.ZWEITE[nr] if nr in P.AB and P.AB[nr] <= t < P.SCHLUSS else P.ERSTE[nr]
    def weit(s, t): p, z, u, l = ganz(t); v = (z - p).normalized(); k = cl(anfahrt(tief(t))) ** 1.5; f = Vector((0, .15, 2.9)).lerp(Vector((.5, YZ, ZZ + .5)), k).lerp(Vector((-.6, .10, .9)), NEIGE(t)); return p, v, u, l, .50, (f - p).dot(v)
    def kamera(s, t):
        """(Ort, Richtung, hoch, Linse, Blende, Schärfe, nah, von, nach): nah = 1 im Fach, 0 vor der Fassade"""
        for a, b, A, B in P.FLUEGE:
            if a <= t < b: break
        else:
            nr = next((q[3] for q in reversed(P.FLUEGE) if t >= q[1]), 0)
            return s.weit(t) + (0., 0, 0) if nr == 0 else s.innen(s.szene(nr, t), t) + (1., nr, nr)
        x = (t - a) / (b - a); g = lambda n: s.weit(t) if n == 0 else s.innen(s.szene(n, t), t)
        ka = s.foto(A) if A in FOTO_IM_FENSTER else g(A); kb = g(B); u = betak(x) if A == 0 else s5(0, 1, x)
        if A == 0 or B == 0:                                   # aus der Wandansicht ins Fach und am Ende zurück
            w, f = (ka, kb) if A == 0 else (kb, ka); o = ort(B or A); q = u if A == 0 else 1 - u; r = 1 - q
            v1, v2 = w[0].lerp(f[0], .36), Vector((o.x * .97 + f[0].x * .03, -2.5, o.z + .62)); p = w[0] * r ** 3 + v1 * (3 * r * r * q) + v2 * (3 * r * q * q) + f[0] * q ** 3
            v = w[1].lerp(f[1], ss(0, 1, q)).normalized(); l = lerp(w[3], f[3], q); nah = q; up = w[2].lerp(f[2], q).normalized()
            fs = math.exp(lerp(math.log(w[4]), math.log(f[4]), q)); fo = lerp(max(.4, (Vector((o.x, .2, o.z + .5)) - p).dot(v)) if q > .02 else w[5], f[5], ss(.6, 1, q)); fo = lerp(w[5], fo, ss(0, .35, q))
            return p, v, up, l, fs, fo, nah, A, B
        oa, ob = ort(A), ort(B); weg = (ob - oa).length; D_ = (2.05 + .50 * weg) / .75; r = 1 - u; Pa, Pb = Vector((oa.x, -D_, oa.z + .62)), Vector((ob.x, -D_, ob.z + .62))
        p = ka[0] * r ** 3 + Pa * (3 * r * r * u) + Pb * (3 * r * u * u) + kb[0] * u ** 3; w0, w1 = 1 - s5(0, .62, u), s5(.38, 1, u); mitte = Vector((.10 * (ob.x - oa.x) / max(weg, 1e-6), 1, .04 * (ob.z - oa.z) / max(weg, 1e-6))).normalized()
        v = (ka[1] * w0 + mitte * max(.02, 1 - w0 - w1) + kb[1] * w1).normalized(); up = (ka[2] * w0 + Vector((0, 0, 1)) * max(0., 1 - w0 - w1) + kb[2] * w1).normalized(); q = max(r, u); nah = 2 * q - 1
        l = lerp(ka[3], kb[3], u) - 7. * (4 * u * r) ** 1.5; vorn = (.12 - p.y) / max(.2, v.y); fs = math.exp(lerp(math.log(2.2), math.log(ka[4] if u < .5 else kb[4]), ss(0, 1, nah))); fo = lerp(vorn, ka[5] if u < .5 else kb[5], ss(.55, 1, nah))
        return p, v, up, l, fs, fo, nah, A, B
    def ecken(s, t):
        """Bildlage der Fototafel (Ecken links oben, rechts oben, rechts unten, links unten; 0 … 1 von links oben) für die Montage oder None"""
        p, v, up, l, _, _, _, A, B = s.kamera(t); nr = A if A in FOTO_IM_FENSTER and A != B else None
        if nr is None: return None
        x = v.cross(up).normalized(); y = x.cross(v); o = ort(nr); E = []
        for qx, qz in ((-W / 2, H), (W / 2, H), (W / 2, 0), (-W / 2, 0)): d = o + Vector((qx, FY, qz)) - p; e = d.dot(v); E.append((.5 + d.dot(x) / e * l / 36 * 16 / 9, .5 - d.dot(y) / e * l / 36))
        return E
def stelle(cam, k):
    p, v, up, l, fs, fo = k[:6]; blick(cam, p, p + v, up, l); cam.data.dof.aperture_fstop = fs; cam.data.dof.focus_distance = fo

def innen(name):
    """Innenansicht eines Monats; run.py ruft build(w, h, spp) auf"""
    def build(w, h, spp):
        s = reset(w, h, spp, P.FPS); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; world(None, 0., color='#000000'); cam = camera(43.5, 24.); F = Film([name]); m = F.G[name]; nr = P.M[name][0]
        F.szene = lambda n, t: name
        def pose(t):
            m.licht(hell(nr, t) * innenlicht(name, t)); m.pose(t - P.M[name][1]); stelle(cam, F.innen(name, t))
        s.cycles.transparent_max_bounces = 16; pose(P.M[name][1]); return sammeln(pose, [m], [cam], [(cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')])
    return build

def wand(w, h, spp, nur=None):
    """Fassade mit allen Fächern; nur = Liste der Miniaturen (für schnelle Proben)"""
    s = reset(w, h, spp, P.FPS); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; _, himmel = world(None, .20, color='#24386e'); cam = camera(43.5, .5); glanz = _glanz(); root = empty('s1'); F = Film(nur or list(P.M)); G = F.G
    fassade(root); nebenbau(root); TM, TW, tstell = terrasse(root); schneereste(root); eiszapfen(root); wm = leucht('s1_warn', '#ff3524', 6.); wm.cycles.emission_sampling = 'NONE'; wk = next(q for q in wm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; [cyl('s1_warnlampe', .016, .03, o_, wm, verts=12) for o_ in WARN]; zahl, zb = ziffern(root); KU = hintergrund(); FL, flock = flocken()
    vals = [(k, 'default_value') for k, _ in zahl] + [(wk, 'default_value'), (glanz, 'default_value'), (himmel.inputs[1], 'default_value')]; FE = []
    for nr in range(1, 13):
        o = ort(nr); a = area('s1_laibungslicht', (o.x, -.17, o.z + H + .055), (o.x, -.21, o.z), .95, 1., srgb(FARBE[nr])[:3], .03); a.visible_camera = False; FE.append((nr, a.data, 13.)); vals.append((a.data, 'energy'))
        if nr >= 10: a = area('s1_terrassenlicht', (o.x, YF - .16, .62), (o.x, YF - 1.0, ZT), .8, 1., srgb(FARBE[nr])[:3], .5); a.visible_camera = False; a.visible_glossy = False; FE.append((nr, a.data, 16.)); vals.append((a.data, 'energy'))
    zs = []
    for (k, cx) in zahl:
        a = area('s1_schein', (cx, YZ - .30, ZZ + .75), (cx, YZ - .52, ZZ - .4), .9, 1., srgb('#ffc98a')[:3], .5); a.visible_camera = False; b_ = area('s1_voute', (cx * 1.12, -.56, ZG - .02), (cx * 1.12, YF - .02, ZG - 2.2), 1.1, 1., srgb('#ffc07a')[:3], .04); b_.visible_camera = False; zs.append((k, a.data, b_.data)); vals += [(a.data, 'energy'), (b_.data, 'energy')]
    mond = area('s1_mond', (9.5, -8.5, 10.5), (0, -.3, 2.6), 2.4, 2400., srgb('#7ea2ff')[:3]); stra = area('s1_strasse', (-6.5, -5.5, -3.), (0, -.3, 1.6), 3.0, 160., srgb('#ff9a55')[:3]); f_ = area('s1_foyerlicht', (0, YF - .02, -.21), (0, YF - 1.1, ZT), 4.4, 14., srgb('#ffc07a')[:3], .10); f_.visible_camera = False; vals += [(mond.data, 'energy'), (stra.data, 'energy'), (f_.data, 'energy')]
    hm = bpy.data.materials.new('s1_loch'); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear(); nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); LO = {}   # Aussparung, in die die Montage das Foto setzt
    for nr in FOTO_IM_FENSTER:
        o = ort(nr); me = bpy.data.meshes.new('s1_loch'); me.from_pydata([(o.x + x, FY, o.z + z_) for x, z_ in ((-.5, 0), (.5, 0), (.5, H), (-.5, H))], [], [(0, 1, 2, 3)]); me.materials.append(hm); LO[nr] = link(bpy.data.objects.new('s1_loch', me))
    bpy.context.view_layer.update(); stand = {}
    def funke(i, t): d = tief(t) - .03 * i; return 1. if d < .05 else .12 if d < .10 else .85 if d < .15 else .30 if d < .20 + .05 * (i == 3) else 1.
    def zeit(n, t, A, B): return t - P.M[n][1] - (P.DUR if t >= P.SCHLUSS and P.M[n][0] not in (A, B) else 0.)
    def vor(t):
        """welche Miniatur in welchem Fach steht; wechselt nur, während die Kamera in einem anderen Fach steckt"""
        A = F.kamera(t)[7]; B = F.kamera(t)[8]
        for nr, o in LO.items(): an = A == nr and B != nr; (stand.get(o.name) == an) or (setattr(o, 'hide_render', not an), stand.__setitem__(o.name, an))
        for n, m in G.items():
            nr = P.M[n][0]; an = F.szene(nr, t) == n and not (nr in FOTO_IM_FENSTER and A == nr and B != nr)
            if stand.get(n) != an: m.zeigen(an); stand[n] = an
    def pose(t):
        k = F.kamera(t); nah, A, B = k[6:]; tz = t - P.DUR if t >= P.SCHLUSS else t; dr = ss(.55, 1., nah)
        for n, m in G.items(): m.licht(hell(P.M[n][0], t) * innenlicht(n, t)); m.pose(zeit(n, t, A, B))
        a, b = next(((a, b) for a, b, x, y in P.FLUEGE if a <= t < b), (0, 1)); hin = t > (a + b) / 2
        for nr, l, kr in FE: l.energy = kr * hell(nr, t) * (1 - ss(.45, .93, nah) if nr == (B if hin else A) else 1.)
        for i, (q, a_, b_) in enumerate(zs): e = funke(i, t); q.default_value = 2.3 * e * (1 - ss(.70, 1., nah)); a_.energy = 26. * e * (1 - dr); b_.energy = 30. * e * (1 - dr)   # beim Eintauchen aus, sonst springt die Farbe an der Nahtstelle
        mond.data.energy = 2400. * (1 - dr); stra.data.energy = 160. * (1 - dr); f_.data.energy = 14. * (1 - dr); p = k[0]; stelle(cam, k)
        for o, Y, y, mx, mz in KU: q = (y - p.y) / (Y - p.y); o.location = (p.x * (1 - q) + mx * q, y, p.z * (1 - q) + mz * q); o.scale = (q, 1, q)
        flock(tz, p); tstell(tz); wk.default_value = .6 + 16. * (.5 + .5 * math.sin(tz * TAU / 2.4)) ** 5; glanz.default_value = .32 * (1 - ss(.25, 1., nah)); himmel.inputs[1].default_value = .20 * (1 - dr)
    s.cycles.transparent_max_bounces = 16; pose(0); vor(0); sammeln(pose, G.values(), [cam] + FL + TM + [k[0] for k in KU], vals + TW + [(cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')]); pose.vor = vor; pose.film = F; return pose
