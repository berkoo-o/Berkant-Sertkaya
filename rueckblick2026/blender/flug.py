# Hilfen für den Flug durch das Jahr (ue01 = Einstieg, ue13 = Schluss). Ein einziger Vorwärtsflug: In jeder Szene fährt die Kamera echt auf ein „Tor“ zu (Sonne, Erde, Fenster, Lampe …);
# das Tor wird heller, wächst und öffnet den nächsten Monat, dessen Kamera im selben Flug weiterfährt. Alles, was im Modell vor dem Tor steht (Schiff, Pokal, Thermometer, Fensterrahmen), bleibt davor:
# Dazu rendert jede Szene einen zweiten, schnellen Auftritt „<x>_m“ (Maske): Rot = Tor sichtbar, Grün = Abstand vom Mittelpunkt des Tors in Fachmaß / RM. Größe und Rand des Tors entstehen erst in misch().
from ueb import *
RM = 1.25                                                          # größter Abstand in der Maske (Fachmaß)
# ---------- Kamera ----------
def bahn(P):
    """Wegpunkte [(t, Ort, Punkt des Fachs, Bildstelle (x, y))]: weiche Bahn durch alle Orte; an jedem Wegpunkt liegt der Punkt genau an der Bildstelle"""
    import numpy as np; from scipy.interpolate import CubicSpline
    T = [p[0] for p in P]; Z = {}
    def kam(t, b):
        from direkt import richte, Vector
        if 'o' not in Z: Z['o'] = CubicSpline(T, np.array([p[1] for p in P], float), bc_type='natural'); Z['v'] = CubicSpline(T, np.array([tuple(richte((Vector(p[1]), b[1], Vector((0, 0, 1)), 43.5, 24., .75), p[1], p[2], p[3], 43.5)[1]) for p in P], float), bc_type='natural')
        return Vector(Z['o'](t)), Vector(Z['v'](t)).normalized(), Vector((0, 0, 1)), 43.5, b[4], b[5]
    return kam
# ---------- Maske ----------
DUNST = ('dunst', '_hof', 'kegel', 'strahl', 'staub', 'regen', 'schein', 'feuer', 'konfetti', 'atem', 'turmhof', 'boothof', 'suchhof', 'sterne')
def maske(mitte, normale=(0, -1, 0), weg=('huelle', 'erde'), halb=1.6):
    """bau(m) für den Maskenauftritt: leuchtende Ebene durch mitte; alles andere ist schwarz. weg: Teile, die das Tor nicht verdecken dürfen (die Hülle schnitte es an den runden Ecken gerade ab, die Erde ist selbst das Tor)"""
    def bau(m):
        from direkt import bpy, Vector, link
        s = bpy.context.scene; s.cycles.max_bounces = 0; s.cycles.use_denoising = False; s.cycles.samples = max(16, s.cycles.samples); s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'
        for o in bpy.data.objects:
            if any(q in o.name for q in DUNST + tuple(weg)): o.hide_render = True
            elif o.type == 'LIGHT': o.hide_render = True
        mt = bpy.data.materials.new('flug_tor'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        tc = N('ShaderNodeTexCoord'); le = N('ShaderNodeVectorMath'); le.operation = 'LENGTH'; L(tc.outputs['Object'], le.inputs[0]); d = N('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = RM; d.use_clamp = True; L(le.outputs['Value'], d.inputs[0])
        c = N('ShaderNodeCombineXYZ'); c.inputs[0].default_value = 1.; L(d.outputs[0], c.inputs[1]); e = N('ShaderNodeEmission'); L(c.outputs[0], e.inputs[0]); L(e.outputs[0], N('ShaderNodeOutputMaterial').inputs[0])
        me = bpy.data.meshes.new('flug_tor'); q = halb; me.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mt); o = m.an(link(bpy.data.objects.new('flug_tor', me)))
        o.location = mitte; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(normale).to_track_quat('Z', 'Y'); o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False
        return lambda t: None
    return bau
def auftritte(x, szene, von, bis, kam, zeit, mitte=None, tor=None, licht=None, bau=None, **q):
    """Bildauftritt x und, wenn es ein Tor gibt, Maskenauftritt x_m (nur ab tor = Beginn der Öffnung)"""
    L = licht or (lambda t: 1.); A = {x: dict(szene=szene, von=von, bis=bis, kam=kam, zeit=zeit, licht=L)}
    if bau: A[x]['bau'] = bau
    if mitte: A[x + '_m'] = dict(szene=szene, von=tor, bis=bis, kam=kam, zeit=zeit, licht=lambda t: 0., bau=maske(mitte, **q))
    return A
# ---------- Öffnung ----------
def _ln(f): return np.float32([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in f])
def mitte_im_bild(K, x, y):
    """Bildstelle der Tormitte: Der Abstand in der Maske wächst vom Mittelpunkt aus gleichmäßig (d² ist ein Paraboloid); ausgeglichen über alles, was vom Tor zu sehen ist"""
    cov = K[..., 0]; m = (cov > .9) & (K[..., 1] < .72); n = int(m.sum())
    if n < 40: return None
    X, Y = x[m], y[m]; s = max(1, n // 4000); X, Y, D = X[::s], Y[::s], ((K[..., 1] / cov.clip(.02))[m][::s] * RM) ** 2
    a = np.linalg.lstsq(np.stack([X * X, Y * Y, X * Y, X, Y, np.ones_like(X)], 1).astype(float), D.astype(float), rcond=None)[0]; A = np.array([[2 * a[0], a[2]], [a[2], 2 * a[1]]])
    return tuple(np.linalg.solve(A, -a[3:5])) if abs(np.linalg.det(A)) > 1e-6 else None
def oeffne(a, b, K, k, farbe, r0=.02, r1=1.0, rand=.28, form=2.2, hof=.7, kern=.55, rest=.86, vorbei=1.5):
    """a = alte Szene, b = neue Szene, K = Maske, k = 0 … 1 Fortschritt. r0, r1 = Radius des Tors am Anfang und Ende (Fachmaß), rand = Breite des weichen Rands (Anteil des Radius), hof = Leuchten um das Tor,
    kern = bis zu diesem Anteil ist das Tor noch reines Licht, vorbei = so stark schießt die Kamera am Ende durch das Tor: Was davor steht, wächst aus dem Bild hinaus (kein Geisterbild), rest = ab hier löst sich der letzte Rand"""
    if k <= 0: return a
    w = a.shape[1]; x, y = netz(w); A, B = lin(a), lin(b); F = _ln(farbe); u = max(0., (k - .34) / .66); z = math.exp(vorbei * u * u); rate = 2 * vorbei * u / .66 * .11
    if z > 1.004:
        c = mitte_im_bild(K, x, y) or (.5, HB / 2); G = sog(zoom(np.dstack([A, K]), z, c), rate, c); A, K = np.clip(G[..., :3], 0, None), np.clip(G[..., 3:], 0, 1)
    cov = K[..., 0]; d = np.where(cov > .02, K[..., 1] / np.maximum(cov, .02), 1.) * RM
    r = r0 + (r1 - r0) * k ** form; f = rand * r + .004; q = np.clip((r + f - d) / (2 * f), 0, 1); q = q * q * (3 - 2 * q); M = cov * q
    um = weich(M, .018 + .03 * k); M = M + (1 - M) * np.clip(um * 1.6 - .75, 0, 1) * ss(.3, .7, k); M = M + (1 - M) * ss(rest, 1., k)                # Licht frisst nur dünne Kanten vor dem Tor an
    an = ss(0., .22, k); h = ss(kern * .25, kern, k); I = B * h + F * (1 - h) * 1.05 * an
    g = np.exp(-np.maximum(d - r, 0) / (.10 + .5 * r)) * cov; g = weich(g, .012 + .02 * k) * hof * an * (1 - ss(.55, .95, k))
    return sicht((A + F * g[..., None]) * (1 - M[..., None] * an) + I * M[..., None] * an)
