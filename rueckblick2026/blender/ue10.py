# September → Oktober: Ein Stimmzettel gleitet in den Schlitz der Wahlurne, die Kamera taucht hinterher. Im Schlitz liegt schon der dunkle Platz im Oktober: Er öffnet sich wie ein Tor über das ganze Bild („Und der Oktober?“).
# Der Zettel schwebt der Kamera voraus in die Menge und legt sich dort auf eine Latte: Bei 66,55 gehen die Lichter an, aus dem Stimmzettel ist ein Plakat geworden.
# Alles echt gerendert: a = Wahlraum (Schlitz schwarz), am = Maske (weiß, wo man in den Schlitz schaut, mit Schärfe und Bewegungsunschärfe), b = Platz. Bild = a + Maske × b (in Lichtwerten).
from ueb import *
AB = (65.05, 66.60)
T0, T1 = 65.25, 65.80          # ab T0 sieht man im Schlitz den Oktober, bei T1 ist die Kamera hindurch
AN = P.OKT_AN                  # Lichter auf dem Platz an
MT, UX, UY, DO, ZH_ = 57.92, -.178, .56, .503, .122; C = (UX, UY, DO + .0010)   # Mitte des Schlitzes (Ebene der Maske)
def zeit_a(t): return t - MT + .24 * ss(65.05, 65.62, t)        # der Zettel sinkt zügig vor der Kamera in den Schlitz
def _blick_b9(t):
    """Kamera des fertigen Videos im Wahlraum (wie fahrt() in m09_september.py), ohne Miniatur berechnet"""
    from direkt import Vector
    q = t - MT; k = .5 + .5 * math.tanh((q - 1.6) / 2.6); p = Vector((lerp(-.055, .050, k), lerp(-1.18, -1.09, k), lerp(.70, .670, k))); return p, (Vector((.014, .58, .505)) - p).normalized(), Vector((0, 0, 1)), 43.5, 24., .75
ENDE, RATE0 = .0085, .26       # Abstand zur Schlitzebene bei T1, Dauer des Anfahrens
def _abstand(t, d0):
    """Abstand zum Schlitz: aus der Ruhe anfahren, dann wächst der Schlitz in jedem Bild um denselben Faktor"""
    x, g = t - AB[0], T1 - AB[0]; w = lambda q: q * q / (2 * RATE0) if q < RATE0 else q - RATE0 / 2; return d0 * (ENDE / d0) ** (w(x) / w(g))
def _kam_a(t, b=None):
    from direkt import blickauf, Vector, Quaternion_
    b = _blick_b9(t); c = Vector(C); w = c - b[0]; d = _abstand(t, w.length); s = s5(AB[0], AB[0] + .56, t); th = math.radians(64); a = Vector((0, math.cos(th), -math.sin(th)))
    r = Quaternion_(w.normalized(), a, s); v = Quaternion_(b[1], r, ss(AB[0], AB[0] + .42, t)); hoch = Vector((0, 0, 1)); return c - r * d, v, hoch, 43.5, lerp(24., 11., ss(65.15, 65.5, t)), lerp(b[5], d, ss(AB[0], 65.35, t))
def _blick_b(t, b):
    from direkt import blickauf, mische
    k = 1 - auslauf((t - T0) / (AB[1] - T0), 2.3); return mische(b, blickauf(b, ort_=(-.075, -1.30, .63), ziel=(.0, .60, .50)), k)
def _bau_a(maske):
    def bau(m):
        import bpy
        from rb import link
        k = bpy.data.materials.new('ue10_dahinter'); k.use_nodes = True; nt = k.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 1, 1, 1) if maske else (0, 0, 0, 1); L.new(em.outputs[0], o.inputs[0]); k.cycles.emission_sampling = 'NONE'
        w, d = .1035, .0074; me = bpy.data.meshes.new('ue10_dahinter'); me.from_pydata([(UX - w, UY - d, C[2]), (UX + w, UY - d, C[2]), (UX + w, UY + d, C[2]), (UX - w, UY + d, C[2])], [], [(0, 1, 2, 3)]); me.materials.append(k); q = m.an(link(bpy.data.objects.new('ue10_dahinter', me)))
        q.visible_diffuse = q.visible_glossy = q.visible_transmission = q.visible_shadow = q.visible_volume_scatter = False
        if maske: v = bpy.context.scene.view_settings; v.view_transform = 'Raw'; v.look = 'None'
        return lambda t: None
    return bau
NACHT = lambda t: lerp(.30, .50, ss(65.6, 66.5, t))      # Abendhimmel über dem dunklen Platz
def _bau_b(m):
    """vor 66,55 leuchtet nur der Himmel; dazu der Stimmzettel, der zum Plakat wird"""
    import bpy
    from rb import link, Matrix, Vector
    import filmplan as P_
    himmel, grund = m._glut[0]; lampen = [q for q in m._lampen]; glut = m._glut[1:]
    def stell(t):
        if t >= AN: return
        for l, w in lampen: l.energy = 0.
        for g, w in glut: g.default_value = 0.
        himmel.default_value = grund * NACHT(t)
    return stell
AUFTRITTE = {'a': dict(szene='m09_september', von=AB[0], bis=T1, kam=_kam_a, zeit=zeit_a, bau=_bau_a(False), licht=lambda t: 1 - .80 * ss(65.38, 65.74, t)),
             'am': dict(szene='m09_september', von=T0, bis=T1, kam=_kam_a, zeit=zeit_a, bau=_bau_a(True), licht=lambda t: 0.),
             'b': dict(szene='m10_oktober', von=T0, bis=AB[1], kam=_blick_b, bau=_bau_b, licht=lambda t: 1. if t < AN else .75)}
def misch(t, hol, w):
    if t < T0: return hol('a', t)
    if t >= T1: return hol('b', t)
    return sicht(lin(hol('a', t)) + lin(hol('b', t)) * hol('am', t).max(2)[..., None])
