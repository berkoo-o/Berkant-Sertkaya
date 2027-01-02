# Oktober → November: Die Kamera schwenkt im Bogen vor den heruntergelassenen Rollladen, bis seine Lamellen das Bild füllen. Er fährt hoch, seine Endleiste zieht nach oben aus dem Bild, dahinter steht das Kapitol im Abendblau.
# Alles echt gerendert: Auftritt a = Straße mit Rollladen (hinter den Lamellen wird es schwarz), am = Maske (weiß, wo man hinter den Rollladen schaut, mit Schärfe und Bewegungsunschärfe), b = Kapitol. Bild = a + Maske × b (in Lichtwerten).
from ueb import *
AB = (74.25, 75.40)
TF0, TF1 = 74.52, 74.62        # hinter den Löchern und Fugen der Lamellen wird aus dem Ladenlicht das Kapitol
AUF0, AUF1 = 74.60, 75.26      # Rollladen fährt hoch
T1 = 75.26                     # ab hier nur noch Kapitol (Rollladen ist oben aus dem Bild)
S_, W_ = .075, math.radians(57.5); ZF = lambda x, y, z: (-.5 + S_ * (x * math.cos(W_) - y * math.sin(W_)), .06 + S_ * (x * math.sin(W_) + y * math.cos(W_)), S_ * z)   # Häuserzeile (m) → Fach
def _weg(x):
    """aus der Ruhe anfahren, am Ende weich auslaufen; 0 … 1"""
    x = cl(x); return x ** 2.2 * (1 + 2.2 * (1 - x))
def _kam_a(t, b):
    from direkt import blickauf, Vector, mische
    k = _weg((t - AB[0]) / (74.90 - AB[0])); P0, P1, P2 = b[0], Vector(ZF(9.2, -5.9, 1.46)), Vector(ZF(10.16, -2.95 + .9 * max(0., t - 74.70), 1.36)); p = P0 * (1 - k) ** 2 + P1 * (2 * k * (1 - k)) + P2 * k * k
    z0 = b[0] + b[1] * (6.15 / math.cos(math.radians(57.)) * S_); z = z0.lerp(Vector(ZF(10.19, .09, 1.36)), ss(0, 1, k)); return blickauf(b, ort_=p, ziel=z, scharf=lerp(b[5], (Vector(ZF(10.19, .09, 1.36)) - p).length, ss(0, .8, k)))
def _kam_b(t, b):
    from direkt import blickauf, mische, Vector
    k = 1 - auslauf((t - 74.74) / (AB[1] - 74.74), 2.); return mische(b, blickauf(b, ort_=(-.06, -1.80, .57), ziel=(0, .75, .455)), k)
def auf(t):
    """Öffnung des Rollladens 0 … 1: läuft an, dann gleichmäßig"""
    u = cl((t - AUF0) / (AUF1 - AUF0)); a = .36; return (u * u / (2 * a) if u < a else u - a / 2) / (1 - a / 2)
def _bau_a(maske):
    def bau(m):
        import bpy
        from rb import link
        zelle = dict(zip(m.bewegung.__code__.co_freevars, [c.cell_contents for c in m.bewegung.__closure__])); rollen = zelle['rollen']     # Lamellen und Endleiste des Ladens; rollen(t): 1,55 offen … 1,95 zu
        k = bpy.data.materials.new('ue11_dahinter'); k.use_nodes = True; nt = k.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); mx = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 1, 1, 1) if maske else (0, 0, 0, 1); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); k.cycles.emission_sampling = 'NONE'; m.vals.append((mx.inputs[0], 'default_value'))
        me = bpy.data.meshes.new('ue11_dahinter'); me.from_pydata([ZF(x, .122, z) for x, z in ((8.735, .0), (11.665, .0), (11.665, 2.748), (8.735, 2.748))], [], [(0, 1, 2, 3)]); me.materials.append(k); q = m.an(link(bpy.data.objects.new('ue11_dahinter', me)))
        q.visible_diffuse = q.visible_glossy = q.visible_transmission = q.visible_shadow = q.visible_volume_scatter = False
        if maske: v = bpy.context.scene.view_settings; v.view_transform = 'Raw'; v.look = 'None'
        def stell(t):
            mx.inputs[0].default_value = ss(TF0, TF1, t); h = 1 - auf(t); lo, hi = 1.55, 1.95
            if t < AUF0: rollen(2.3); return
            for _ in range(40):                                        # Fallzeit suchen, bei der die Unterkante in Höhe h hängt
                u = (lo + hi) / 2; x = (u - 1.55) / .40; f = 1 - (x * x / .76 if x < .38 else x - .19) / .81
                if f > 1 - h: lo = u
                else: hi = u
            rollen((lo + hi) / 2)
        return stell
    return bau
def _bau_b(m):
    """Platz vor dem Becken nach vorn verlängern: die Kamera kommt von weiter hinten, ohne dass die Vorderkante des Fachs zu sehen ist"""
    import bpy
    from rb import link, Vector
    bo = next(o for o in bpy.data.objects if o.name.startswith('boden')); me = bpy.data.meshes.new('ue11_vorplatz'); me.from_pydata([(-.9, -1.2, 0), (.9, -1.2, 0), (.9, 0, 0), (-.9, 0, 0)], [], [(0, 1, 2, 3)]); me.materials.append(bo.data.materials[0]); m.an(link(bpy.data.objects.new('ue11_vorplatz', me)))
    la = next(o for o in bpy.data.objects if o.type == 'LIGHT' and (o.location - Vector((.47, 1.02, .62))).length < 1e-3); l2 = link(la.copy()); l2.data = la.data.copy(); l2.parent = la.parent; l2.visible_glossy = False; l2.visible_camera = False; m.vals.append((l2.data, 'energy')); w = next(q[1] for q in m._lampen if q[0] == la.data)   # Streiflicht von hinten rechts: sein Spiegelfleck auf dem nassen Platz kommt erst zum Schluss dazu
    def stell(t): g = ss(75.06, 75.38, t); la.data.energy = w * m.hell * g; l2.data.energy = w * m.hell * (1 - g)
    return stell
AUFTRITTE = {'a': dict(szene='m10b_laden', von=AB[0], bis=T1, kam=_kam_a, bau=_bau_a(False)), 'am': dict(szene='m10b_laden', von=TF0, bis=T1, kam=_kam_a, bau=_bau_a(True), licht=lambda t: 0.), 'b': dict(szene='m11_november', von=TF0, bis=AB[1], kam=_kam_b, bau=_bau_b)}
def misch(t, hol, w):
    if t < TF0: return hol('a', t)
    if t >= T1: return hol('b', t)
    m = hol('am', t).max(2); schatten = 1 - .55 * np.clip(weich(1 - m, .05), 0, 1) ** 1.2                # unter der Endleiste etwas dunkler, wie in einer Öffnung
    return sicht(lin(hol('a', t)) + lin(hol('b', t)) * (m * schatten)[..., None])
