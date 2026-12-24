"""Das Leitungsnetz im Boden: zeigt jederzeit, wer von wem lebt. Rot = Steuern (von der Staatskasse zu Theater, Rathaus, Feuerwehr, Polizei, Schule), hell = Beiträge und Gebühren (von den Wohnhäusern
zu Krankenhaus, Rettungswache und Mülltonnen). Jede Leitung ist eine flache Edelstahlrinne mit begehbarer Glasplatte, darunter ein leuchtendes Rohr. Die Tiefe unter dem Glas rechnet das Material aus dem Blickwinkel,
der Boden bleibt unversehrt. Die Rinne folgt der wirklichen Höhe von Fahrbahn, Bordstein, Pflaster und Rasen (Strahlen von oben auf alles Flache) und steigt am Bordstein sanft an.
    PLAN(farbe) → Strecken und Knoten mit Weglänge ab Quelle (u, in m) und Verzögerung der Welle (w, in s)
    strassenstueck() → Quader für das Stück im Loch (strasse.py bricht es mit der Fahrbahn), Stoff hängt dort am Attribut 'ort'
    aus_am(name) → Videozeit, zu der das Rot am Ende der Strecke erlischt; zurueck_am(name) → zu der es wiederkommt        (name = theater, rathaus, feuerwehr, polizei, schule)
Alles Bewegte sind wenige Zahlen im Material (Value-Knoten), die pose(t) setzt; bei t = L steht jede auf dem Wert von t = 0."""
from umfeld import *
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from stadt import LOCH
import functools, zeit
B, G = .45, .374                    # Breite der Rinne, Breite der Glasscheibe
HO, HG = .008, .0035                # Oberkante Rahmen und Glas über dem Boden
RB, RK, RE = .85, .43, .50          # Radien: Bogen, Knoten, Hausanschluss
FELD = 1.5                          # Länge einer Glasscheibe
TIEF, ROHR = .052, .074             # Achse des Leuchtrohrs unter dem Glas, sein Halbmesser
RX, LX = 16.3, 14.2                 # Achsen der beiden Hauptleitungen in der Querstraße (rot in der Fahrbahn, hell im linken Gehweg)
MUELL = (2.95, 50.2)                # Ende des Abzweigs zu den Mülltonnen am Straßenrand (strasse.py stellt sie bei x 2,55 und 3,35, y 50,98 auf)
# ---------- Zeiten ----------
W_ROT, W_HELL = 1.40, 1.00          # so lange läuft die Welle bis zum hintersten Ende
_Q = zeit.L - zeit._r0              # Länge des Rückwärtslaufs; alles darin schrumpft mit, wenn die echte Stimme kürzer ist
AN_ROT = zeit._r0 + min(1.15, .15 * _Q); W_AN = min(3., .6 * (_Q - .9))        # Rückkehr des Rots von hinten nach vorn: Beginn, Dauer
AN_HELL = zeit.B('kassen') + .10
AB_HELL = zeit._r0 + min(1.5, .2 * _Q); D_AB = min(1.8, .4 * _Q)        # hell wird wieder schwach
assert AN_ROT + W_AN + .85 < zeit.L and AB_HELL + D_AB < zeit.L, 'Rückwärtslauf zu kurz: Die Leitungen wären bei t = L nicht wie bei t = 0'
LANG_R, LANG_H = 4.6, 4.0           # Abstand der Lichtpulse in m
N_ROT = round(2.0 * zeit.L)         # Pulse je Umlauf, ganze Zahl: Das Bild bei t = L ist das Bild bei t = 0
F_LEISE, F_LAUT = .55, 2.2          # Pulse je Sekunde im hellen Netz, vor und nach „Krankenkassen“

# ====================================================================== Plan
def _laenge(P): return bahn(P)[2][-1]
def bahn(P, ds=.05):
    """Linienzug mit runden Ecken → Punkte, Richtungen, Weg, Bogenkennung"""
    P = [np.array(p, float) for p in P]; X, T, K = [], [], []; a = P[0]
    def gerade(a, b): d = np.linalg.norm(b - a); n = max(1, math.ceil(d / ds)); e = (b - a) / max(d, 1e-9); [(X.append(a + e * d * i / n), T.append(e), K.append(0)) for i in range(n + 1)] if d > 1e-6 else None
    for i in range(1, len(P) - 1):
        e, f = P[i] - P[i - 1], P[i + 1] - P[i]; le, lf = np.linalg.norm(e), np.linalg.norm(f); e, f = e / le, f / lf; r = min(RB, le * (.5 if i > 1 else .94), lf * (.5 if i < len(P) - 2 else .94)); p = P[i] - e * r; gerade(a, p); m = p + f * r; n = 14
        for j in range(n + 1): w = math.pi / 2 * j / n; X.append(m - f * r * math.cos(w) + e * r * math.sin(w)); T.append(e * math.cos(w) + f * math.sin(w)); K.append(1)
        a = P[i] + f * r
    gerade(a, P[-1]); X, T, K = np.array(X), np.array(T), np.array(K); d = np.r_[1., np.linalg.norm(np.diff(X, axis=0), axis=1)]; ok = d > 1e-6; X, T, K = X[ok], T[ok], K[ok]; return X, T, np.r_[0., np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))], K
@functools.lru_cache(None)
def PLAN(art):
    """dict(str = {name: (Punkte, u am Anfang, Rand vorn, Rand hinten)}, kno = [(x, y, u, r)], welle = u → Sekunden)"""
    S, K = {}, []; k = RK - .05; e = RE - .05
    if art == 'rot':
        y0, y1 = -9.675, 32 - 9.675; S['quelle'] = ([(18, -15.1), (18, -13.75), (RX, -13.75), (RX, y0)], 0., 0., k); a = _laenge(S['quelle'][0]); b = a + y1 - y0; K += [(RX, y0, a, RK), (RX, y1, b, RK)]
        S.update(theater=([(RX, y0), (2.55, y0), (2.55, -2.62)], a, k, e), rathaus=([(RX, y0), (36., y0), (36., -3.12)], a, k, e), stamm1=([(RX, y0), (RX, y1)], a, k, k), feuerwehr=([(RX, y1), (-4.5, y1), (-4.5, 31.25)], b, k, e), polizei=([(RX, y1), (34.6, y1), (34.6, 28.98)], b, k, e),
                 stamm2=([(RX, y1), (RX, LOCH[2])], b, k, 0.), schule=([(RX, LOCH[3]), (RX, 62.2), (35.3, 62.2)], b + LOCH[3] - y1, 0., e))
        ende = {n: S[n][1] + _laenge(S[n][0]) for n in ('theater', 'rathaus', 'feuerwehr', 'polizei', 'schule')}; K += [(*S[n][0][-1], u, RE) for n, u in ende.items()]; D_ = max(ende.values()); p = math.log(.25 / W_ROT) / math.log(ende['theater'] / D_); welle = lambda u: W_ROT * (np.clip(u, 0, None) / D_) ** p
        return dict(str=S, kno=K, welle=welle, ende=ende)
    y, yk, ym = 82.1, 59.25, MUELL[1]; u0 = 40.; x1, x2, x3, x4 = -8.725, 5.21, 31.275, 46.275; um = u0 + LX - x2; un = um + y - yk; uq = um + y - ym        # x1 … x4 = Haustüren der Wohnhäuser
    S.update(sammel=([(x2, y), (LX, y)], u0, k, k), stamm1=([(LX, y), (LX, yk)], um, k, k), stamm2=([(LX, yk), (LX, ym)], un, k, k), rtw=([(LX, ym), (LX, 31.35), (7.07, 31.35)], uq, k, e), klinik=([(LX, yk), (1.5, yk)], un, k, .37), muell=([(LX, ym), MUELL], uq, k, .31),
             garten=([(x2, y), (-16.4, y), (-16.4, yk), (-8.72, yk), (-8.72, 62.85)], u0, k, .35))
    for n, x, yh, uz in (('haus1', x1, 85.45, u0 + x2 - x1), ('haus2', x2, 84.45, u0)): S[n] = ([(x, yh), (x, y)], uz - (yh - y), e, k)
    l = _laenge([(x4, 85.45), (x4, y), (LX, y)]); S['rechts'] = ([(x4, 85.45), (x4, y), (LX, y)], um - l, e, k); S['haus3'] = ([(x3, 84.45), (x3, y)], um - (x3 - LX) - (84.45 - y), e, k)
    K += [(LX, y, um, RK), (LX, yk, un, RK), (LX, ym, uq, RK), (x2, y, u0, RK), (x1, y, u0 + x2 - x1, RK), (x3, y, um - (x3 - LX), RK)]; K += [(*S[n][0][0], S[n][1], RE - .08) for n in ('haus1', 'haus2', 'rechts', 'haus3')]; ende = {n: S[n][1] + _laenge(S[n][0]) for n in ('rtw', 'klinik', 'muell', 'garten')}; K += [(*S[n][0][-1], u, dict(muell=.36, garten=.40, klinik=.42).get(n, RE)) for n, u in ende.items()]
    a, b = min(s[1] for s in S.values()), max(ende.values()); return dict(str=S, kno=K, welle=lambda u: W_HELL * np.clip((u - a) / (b - a), 0, 1), ende=ende)
def aus_am(name): p = PLAN('rot'); return zeit.ROT_AUS + float(p['welle'](p['ende'][name]))
def zurueck_am(name): p = PLAN('rot'); return AN_ROT + (1 - float(p['welle'](p['ende'][name])) / W_ROT) * W_AN

# ====================================================================== Stoffe
def _v(nt, op, *a, sc=None):
    n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = op
    for i, v in enumerate(a):
        if isinstance(v, tuple): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    if sc is not None:
        if isinstance(sc, (int, float)): n.inputs['Scale'].default_value = sc
        else: nt.links.new(sc, n.inputs['Scale'])
    return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH') else n.outputs['Vector']
def _wert(nt, name, v=0.): n = nt.nodes.new('ShaderNodeValue'); n.name = n.label = name; n.outputs[0].default_value = v; return n.outputs[0]
def _kurve(nt, x, P, a, b):
    """glatte Kurve durch P = [(x, y), …] über a … b; außerhalb gelten die Randwerte. y darf bis 2 gehen"""
    c = nt.nodes.new('ShaderNodeFloatCurve'); m = c.mapping; m.use_clip = False; q = m.curves[0]; Q = [((p - a) / (b - a), y / 2) for p, y in P]
    while len(q.points) < len(Q): q.points.new(.5, .5)
    for p, (u, y) in zip(q.points, Q): p.location = (u, y); p.handle_type = 'AUTO_CLAMPED'
    m.update(); r = rech(nt, 'MULTIPLY_ADD', x, 1 / (b - a), -a / (b - a)); r = rech(nt, 'MINIMUM', rech(nt, 'MAXIMUM', r, 0.), 1.); nt.links.new(r, c.inputs['Value']); return rech(nt, 'MULTIPLY', c.outputs[0], 2.)
def _netzwerte(nt):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'lk'; s = xyz(nt, a.outputs['Vector']); t = nt.nodes.new('ShaderNodeAttribute'); t.attribute_name = 'lt'; z = nt.nodes.new('ShaderNodeAttribute'); z.attribute_name = 'lz'; return s[0], s[1], s[2], z.outputs['Fac'], t.outputs['Vector']
def _ortwerte(nt):
    """dieselben Werte für das Stück im Loch: aus der heilen Lage gerechnet (Leitung läuft in +y bei x = RX)"""
    p = PLAN('rot'); u0 = p['str']['stamm2'][1] + _laenge(p['str']['stamm2'][0]); w0, w1 = (float(p['welle'](u)) for u in (u0, u0 + LOCH[3] - LOCH[2])); s = xyz(nt, ort(nt)); y = rech(nt, 'SUBTRACT', s[1], LOCH[2]); c = nt.nodes.new('ShaderNodeCombineXYZ'); c.inputs[1].default_value = 1.
    return rech(nt, 'ADD', y, u0), rech(nt, 'SUBTRACT', RX, s[0]), rech(nt, 'MULTIPLY_ADD', y, (w1 - w0) / (LOCH[3] - LOCH[2]), w0), rech(nt, 'FRACT', rech(nt, 'MULTIPLY', rech(nt, 'FLOOR', rech(nt, 'DIVIDE', y, (LOCH[3] - LOCH[2]) / 4)), .618)), c.outputs[0]
def _pegel(nt, art, w, z):
    """wie hell das Netz hier gerade ist (1 = fließt kräftig)"""
    if art == 'rot':
        aus = rech(nt, 'SUBTRACT', rech(nt, 'SUBTRACT', _wert(nt, 'aus', -9.), w), rech(nt, 'MULTIPLY', z, .12)); an = rech(nt, 'SUBTRACT', rech(nt, 'SUBTRACT', _wert(nt, 'an', -9.), rech(nt, 'MULTIPLY', rech(nt, 'SUBTRACT', W_ROT, w), W_AN / W_ROT)), rech(nt, 'MULTIPLY', z, .10))
        g = _kurve(nt, aus, ((-.10, 1.), (-.02, 1.), (.02, 1.55), (.07, .18), (.11, .16), (.16, 1.10), (.22, .10), (.28, .08), (.33, .62), (.40, .05), (.50, .16), (.66, .0), (.80, .0)), -.10, .80); h = _kurve(nt, an, ((-.05, 0.), (.0, 0.), (.10, 1.75), (.22, 1.45), (.60, 1.), (.75, 1.)), -.05, .75)
        return rech(nt, 'ADD', g, h)
    an = rech(nt, 'SUBTRACT', rech(nt, 'SUBTRACT', _wert(nt, 'an', -9.), w), rech(nt, 'MULTIPLY', z, .05)); ab = _wert(nt, 'ab', 0.); h = _kurve(nt, an, ((-.05, .0), (.0, 0.), (.14, 1.65), (.34, 1.30), (.75, 1.), (.85, 1.)), -.05, .85); return rech(nt, 'MULTIPLY_ADD', rech(nt, 'MULTIPLY', h, rech(nt, 'SUBTRACT', 1., ab)), 1 - RUHE, RUHE)
RUHE = .10                                      # Glimmen des hellen Netzes, solange es noch nicht dran ist
FARB = dict(rot=dict(tief='#ff0a10', heiss='#ff4a26', aus='#2a0508', rohr='#520c11', st=(.58, 1.50), lang=LANG_R, halo='#ff1512', hs=.46, rand=.55),
            hell=dict(tief='#86e6d2', heiss='#fff0cc', aus='#16332f', rohr='#8fb2a8', st=(.80, 1.85), lang=LANG_H, halo='#a2efdc', hs=.40, rand=.30))
def _puls(nt, art, u):
    """Lichtpaket mit weicher Spitze und Schweif, läuft in Richtung wachsender Weglänge"""
    x = rech(nt, 'FRACT', rech(nt, 'SUBTRACT', _wert(nt, 'puls'), rech(nt, 'DIVIDE', u, FARB[art]['lang']))); return rech(nt, 'MULTIPLY', _bereich(nt, x, 0., .07), rech(nt, 'EXPONENT', rech(nt, 'MULTIPLY', x, -4.4)))
def glasstoff(art, quelle=_netzwerte):
    """dickes Glas über dem Schacht: Der Sehstrahl wird gebrochen und läuft bis zum Leuchtrohr weiter, dadurch sitzt das Licht sichtbar in der Tiefe"""
    c = FARB[art]; name = f'leitung_{art}{"" if quelle is _netzwerte else "_strasse"}'
    def f(nt, b):
        N, L = nt.nodes, nt.links; u, v, w, z, T = quelle(nt); ge = N.new('ShaderNodeNewGeometry'); n = ge.outputs['Normal']; r = _v(nt, 'REFRACT', _v(nt, 'SCALE', ge.outputs['Incoming'], sc=-1.), n, sc=1 / 1.45); tief = rech(nt, 'MAXIMUM', rech(nt, 'MULTIPLY', _v(nt, 'DOT_PRODUCT', r, n), -1.), .2)
        ku = rech(nt, 'DIVIDE', _v(nt, 'DOT_PRODUCT', r, T), tief); kv = rech(nt, 'DIVIDE', _v(nt, 'DOT_PRODUCT', r, _v(nt, 'CROSS_PRODUCT', n, T)), tief); ab = rech(nt, 'DIVIDE', rech(nt, 'ABSOLUTE', rech(nt, 'MULTIPLY_ADD', kv, TIEF, v)), rech(nt, 'SQRT', rech(nt, 'MULTIPLY_ADD', kv, kv, 1.))); uu = rech(nt, 'MULTIPLY_ADD', ku, TIEF, u)
        rohr = _bereich(nt, ab, ROHR + .006, ROHR - .012); kern = rech(nt, 'SUBTRACT', 1., rech(nt, 'POWER', rech(nt, 'MINIMUM', rech(nt, 'DIVIDE', ab, ROHR), 1.), 2.)); schein = rech(nt, 'EXPONENT', rech(nt, 'MULTIPLY', rech(nt, 'POWER', rech(nt, 'DIVIDE', ab, .135), 2.), -1.))
        form = rech(nt, 'ADD', rech(nt, 'MULTIPLY', schein, c['rand']), rech(nt, 'MULTIPLY', rohr, rech(nt, 'MULTIPLY_ADD', kern, .55, .40))); p = _puls(nt, art, uu); st = rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY_ADD', p, c['st'][1], c['st'][0]), _pegel(nt, art, w, z)); hell = rech(nt, 'MULTIPLY', st, form)
        L.new(_misch(nt, _bereich(nt, hell, .35, 1.9), c['tief'], c['heiss']), b.inputs['Emission Color']); L.new(rech(nt, 'MULTIPLY', hell, 1.75), b.inputs['Emission Strength'])
        # ausgeschaltet: rauchiges Glas mit dem Rohr als hellerem Streifen; feine Rutschnoppen und etwas Straßenstaub
        co = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'FRACT', rech(nt, 'DIVIDE', u, .052)), co.inputs[0]); L.new(rech(nt, 'FRACT', rech(nt, 'DIVIDE', rech(nt, 'ADD', v, 5.), .052)), co.inputs[1]); nop = _bereich(nt, _v(nt, 'LENGTH', _v(nt, 'SUBTRACT', co.outputs[0], (.5, .5, 0))), .26, .18); o = ort(nt); staub = _rau(nt, o, 2.3, 5, .45, .75, 0, .10)
        k = _misch(nt, rech(nt, 'MULTIPLY', rohr, rech(nt, 'MULTIPLY_ADD', kern, .6, .4)), c['aus'], c['rohr']); k = _misch(nt, rech(nt, 'ADD', staub, rech(nt, 'MULTIPLY', nop, .05)), k, '#a59c90'); L.new(k, b.inputs['Base Color']); L.new(rech(nt, 'MULTIPLY_ADD', nop, .22, .07), b.inputs['Roughness']); b.inputs['IOR'].default_value = 1.5
    m = G_(name, f); m.cycles.emission_sampling = 'FRONT' if quelle is _netzwerte else 'NONE'; return m
def scheinstoff(art):
    """Lichtschein auf dem Boden neben der Rinne: nur zusätzliches Licht, sonst durchsichtig"""
    n = f'schein_{art}'; m = bpy.data.materials.get(n)
    if m: return m
    c = FARB[art]; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); u, v, w, z, T = _netzwerte(nt); p = _puls(nt, art, u); f = rech(nt, 'POWER', rech(nt, 'MAXIMUM', rech(nt, 'SUBTRACT', 1., v), 0.), 2.4)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(c['halo']); L.new(rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY_ADD', p, 1.3, .45), _pegel(nt, art, w, z)), rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', f, c['hs']), xyz(nt, T)[0])), e.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
STAHL = lambda: farbe('#a3aaae', .34, .85)
DUNKEL = lambda: farbe('#565d61', .4, .8)

# ====================================================================== Boden abtasten
class Boden:
    """Höhe aller flachen Dinge (unter 5,5 cm) an einer Stelle"""
    def __init__(s):
        bpy.context.view_layer.update(); V, F, n = [], [], 0
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.hide_render or not o.data.polygons or 'gras' in o.name or 'mensch' in o.name: continue
            X = np.array(o.matrix_world); q = np.array(o.bound_box) @ X[:3, :3].T + X[:3, 3]
            if q[:, 2].max() > .055 or q[:, 2].min() < -.6 or q[:, 2].max() < -.07: continue
            me = o.data; v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ X[:3, :3].T + X[:3, 3]; me.calc_loop_triangles(); f = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); V.append(v); F.append(f.reshape(-1, 3) + n); n += len(v)
        s.b = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())
    def __call__(s, x, y): q = s.b.ray_cast(Vector((x, y, .056)), Vector((0, 0, -1)), .3)[0]; return q.z if q else -.06
def _huelle(S, h, steil=.16, weich=.16):
    """Linie dicht über h, nirgends steiler als `steil` und ohne Knick: sanfte Rampen vor und hinter jeder Bordsteinkante. Gemittelt wird erst, nachdem h um dieselbe Weite verbreitert ist, deshalb bleibt sie überall über dem Boden"""
    A = np.abs(S[:, None] - S[None]); z = np.max(h[None] - steil * np.maximum(0, A - weich), axis=1); G_ = np.maximum(0, 1 - A / weich); return (G_ @ z) / G_.sum(1)
def _stationen(S, z, K, fest_):
    """so wenige Querschnitte wie möglich: Ecken der Höhenlinie, Bogenpunkte, Fugen"""
    M = {0, len(S) - 1} | set(np.nonzero(K)[0].tolist()) | set(fest_)
    def teile(a, b):
        if b - a < 2: return
        g = z[a] + (z[b] - z[a]) * (S[a:b + 1] - S[a]) / (S[b] - S[a]); i = int(np.argmax(np.abs(z[a:b + 1] - g)))
        if abs(z[a + i] - g[i]) > .0006: M.add(a + i); teile(a, a + i); teile(a + i, b)
    q = sorted(M); [teile(a, b) for a, b in zip(q, q[1:])]; return sorted(M)

# ====================================================================== Bau
class _Glas:
    """Flächen mit den Werten lk = (Weg, quer, Verzögerung), lt = Richtung, lz = Zufall je Scheibe"""
    def __init__(s): s.V, s.F, s.K, s.T, s.Z, s.n = [], [], [], [], [], 0
    def gitter(s, P, K, T, z, m, k):
        """m Reihen mit je k Punkten"""
        s.V += list(P); s.K += list(K); s.T += list(T); s.Z += [z] * len(P); s.F += [(s.n + i * k + j, s.n + i * k + j + 1, s.n + (i + 1) * k + j + 1, s.n + (i + 1) * k + j) for i in range(m - 1) for j in range(k - 1)]; s.n += len(P)
    def fertig(s, name, stoff):
        me = bpy.data.meshes.new(name); V = np.array(s.V, np.float32); F = np.array(s.F); q = V[F]; hoch = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2] + np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 0])[:, 2]; F[hoch < 0] = F[hoch < 0][:, ::-1]; me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(stoff)
        for n, D_, t in (('lk', s.K, 'FLOAT_VECTOR'), ('lt', s.T, 'FLOAT_VECTOR'), ('lz', s.Z, 'FLOAT')): a = me.attributes.new(n, t, 'POINT'); a.data.foreach_set('vector' if t != 'FLOAT' else 'value', np.array(D_, np.float32).ravel())
        setort(me); me.update(); o = link(bpy.data.objects.new(name, me)); return o
def _hell(z): """wie stark der Boden den Schein zurückwirft: Asphalt 1, Pflaster heller, Rasen dazwischen"""; return 1. if z < -.045 else 1.35 if z < -.015 else 2.3
SV = .55                                        # Breite des Lichtscheins neben der Rinne
class Teil:
    def __init__(s, S):
        s.boden = Boden(); s.O = []; s.orte = []; s.alt = {}
        for art in ('rot', 'hell'): s._netz(art)
        if not getattr(S, 'loch', False): s._loch()
        s._gras(); [m.update_tag() for m in s.stoffe()]; print('Leitungen', len(s.O), 'Objekte,', {a: round(sum(_laenge(q[0]) for q in PLAN(a)['str'].values())) for a in ('rot', 'hell')}, 'm; Rot aus am', {n: round(aus_am(n) - zeit.ROT_AUS, 2) for n in PLAN('rot')['ende']}, flush=True)
    def stoffe(s): return [m for m in (bpy.data.materials.get(n) for n in ('leitung_rot', 'leitung_rot_strasse', 'schein_rot', 'leitung_hell', 'schein_hell')) if m]
    def _netz(s, art):
        p = PLAN(art); r = random.Random(7 if art == 'rot' else 8); n = Netz('rinne'); gl, sc = _Glas(), _Glas(); st, dk = STAHL(), DUNKEL()
        for name, (P, u0, v, h) in p['str'].items(): s._strecke(n, gl, sc, P, u0, v, h, p['welle'], r, st, dk)
        for x, y, u, ra in p['kno']: s._knoten(n, gl, sc, x, y, u, ra, float(p['welle'](u)), r, st, dk)
        a = fest(n); a.name = 'leitung_rinne_' + art; b = gl.fertig('leitung_glas_' + art, glasstoff(art)); c = sc.fertig('leitung_schein_' + art, scheinstoff(art)); c.visible_shadow = False; c.visible_glossy = False; c.visible_diffuse = False; s.O += [a, b, c]; setattr(s, 'schein_' + art, c)
    def _strecke(s, n, gl, sc, P, u0, vorn, hinten, welle, r, st, dk):
        X, T, S, K = bahn(P); Q = np.stack([-T[:, 1], T[:, 0]], 1); L_ = S[-1]; h = np.max([[s.boden(*(x + q * d)) for x, q in zip(X, Q)] for d in (-.21, 0., .21)], axis=0); z = _huelle(S, h); a, b = vorn, L_ - hinten; k = max(1, round((b - a) / FELD)); fu = [a + (b - a) * i / k for i in range(k + 1)]; ix = [int(np.argmin(np.abs(S - f))) for f in fu]; M = [i for i in _stationen(S, z, K, ix) if ix[0] <= i <= ix[-1]]
        s.orte += [tuple(x) for x in X[::4]]; I = np.array(M); C = np.c_[X[I], z[I]]; q = np.c_[Q[I], np.zeros(len(I))]; auf = np.array((0, 0, 1.)); m = len(I)
        for sg in (-1, 1):      # Rahmen: außen hinab in den Boden, oben gefast, innen bis unter das Glas
            pr = [(B / 2, -.060), (B / 2, HO - .004), (B / 2 - .005, HO), (G / 2 + .003, HO), (G / 2, HO - .003), (G / 2, -.004)]; kk = len(pr); V = np.stack([C + q * (sg * v) + auf * d for v, d in pr], 1).reshape(-1, 3); F = [(i * kk + j, i * kk + j + 1, (i + 1) * kk + j + 1, (i + 1) * kk + j)[::sg] for i in range(m - 1) for j in range(kk - 1)]; n.add(V, F, st)
        # Glas je Feld ein eigenes Stück, Lichtschein durchgehend je Feld
        for i, (a_, b_) in enumerate(zip(ix, ix[1:])):
            J = [j for j in M if a_ <= j <= b_]; zz = r.random(); PV, KV, TV, PS, KS, TS = [], [], [], {-1: [], 1: []}, {-1: [], 1: []}, {-1: [], 1: []}
            for j in J:
                u = u0 + S[j]; w = float(welle(u)); t = (T[j][0], T[j][1], 0.)
                for v in (-G / 2 + .001, 0., G / 2 - .001): PV.append((*(X[j] + Q[j] * v), z[j] + HG)); KV.append((u, v, w)); TV.append(t)
                for sg in (-1, 1):
                    for v in (0., .30, .62, 1.): p = X[j] + Q[j] * sg * (B / 2 + v * SV); PS[sg].append((*p, max(s.boden(*p), z[j] - .02 if v < .1 else -9) + .0028)); KS[sg].append((u, v, w)); TS[sg].append((_hell(PS[sg][-1][2]), 0, 0))
            gl.gitter(PV, KV, TV, zz, len(J), 3); [sc.gitter(PS[sg], KS[sg], TS[sg], zz, len(J), 4) for sg in (-1, 1)]
        # Stege zwischen den Scheiben, je vier Senkkopfschrauben
        for i, j in enumerate(ix):
            w = math.atan2(T[j][1], T[j][0]); X0 = lage((*X[j], z[j]), (0, 0, w)) if 0 < i < len(ix) - 1 else None
            if X0 is None: continue
            j2, j1 = min(j + 2, len(S) - 1), max(j - 2, 0); nk = -math.atan2(z[j2] - z[j1], S[j2] - S[j1]); X0 = lage((*X[j], z[j]), (0, 0, w)) @ lage(rot=(0, nk, 0)); n.X = X0; n.box((.030, G - .001, .012), (0, 0, HO - .0065), st, .0015)
            for a_ in (-.055, .055):
                for sg in (-1, 1): n.dreh([(.0125, HO + .0003), (.0105, HO + .0022), (0, HO + .0022)], (a_, sg * (B + G) / 4, 0), dk, 8, glatt=False)
            n.X = Matrix()
    def _knoten(s, n, gl, sc, x, y, u, ra, w, r, st, dk):
        """runder Verteiler oder Hausanschluss: Edelstahlring mit acht Schrauben, darunter läuft das Licht im Kreis um einen Deckel"""
        R_ = [(ra * q * math.cos(a), ra * q * math.sin(a)) for q in (.3, .7, 1.) for a in np.arange(16) * TAU / 16]; h = max(s.boden(x + a, y + b) for a, b in R_); ri = ra - .062; k = 40; zz = r.random(); s.orte.append((x, y)); s.orte += [(x + a, y + b) for a, b in R_]; o = .0035
        n.dreh([(ra, -.060), (ra, HO + o - .004), (ra - .005, HO + o), (ri + .004, HO + o), (ri, HO + o - .004), (ri, -.002)], (x, y, h), st, k, glatt=False); n.dreh([(.088, HG + .0005), (.088, HO + .001), (.082, HO + .0035), (0, HO + .0035)], (x, y, h), st, 28, glatt=False); n.dreh([(.030, HO + .0036), (.027, HO + .0065), (0, HO + .0065)], (x, y, h), dk, 6, glatt=False)
        for a in np.arange(8) * TAU / 8 + TAU / 16: n.dreh([(.0135, HO + o + .0003), (.0115, HO + o + .0022), (0, HO + o + .0022)], (x + (ra - .031) * math.cos(a), y + (ra - .031) * math.sin(a), h), dk, 8, glatt=False)
        rm = (ri + .088) / 2 + .01; A = np.arange(k + 1) / k * TAU; RR = np.linspace(.080, ri - .001, 4); P, K, T = [], [], []
        for a in A:
            c, q = math.cos(a), math.sin(a)
            for rr in RR: P.append((x + rr * c, y + rr * q, h + HG + o * .4)); K.append((u, (rr - rm) * (G / 2) / ((ri - .088) / 2), w)); T.append((q, -c, 0.))
        gl.gitter(P, K, T, zz, k + 1, 4); P, K, T = [], [], []
        for a in A:
            c, q = math.cos(a), math.sin(a)
            for v in (0., .3, .62, 1.): rr = ra + v * SV * .8; P.append((x + rr * c, y + rr * q, max(s.boden(x + rr * c, y + rr * q), h - .02 if v < .1 else -9) + .0034)); K.append((u, v, w)); T.append((_hell(P[-1][2]), 0, 0))
        sc.gitter(P, K, T, zz, k + 1, 4)
    def _loch(s):
        """ohne strasse.py liegt das Stück über der Kreuzung hinten einfach fest da"""
        for a, b, m in strassenstueck(): n = Netz('leitung_loch'); n.box([q - p for p, q in zip(a, b)], [(p + q) / 2 for p, q in zip(a, b)], m); o = fest(n); o.name = 'leitung_loch'; s.O.append(o)
    def _gras(s):
        """Grasbüschel, die durch das Glas wachsen würden, fallen weg"""
        B_ = cKDTree(np.array(s.orte))
        for o in bpy.data.objects:
            if o.instance_type != 'FACES' or not o.name.startswith('gras'): continue
            me = o.data; v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3, 3); d, _ = B_.query(v.mean(1)[:, :2]); g = v[d > .40]
            if len(g) < len(v): m = me.materials[:]; me.clear_geometry(); me.from_pydata(g.reshape(-1, 3).tolist(), [], np.arange(len(g) * 3).reshape(-1, 3).tolist()); me.update()
    # ---------- Bewegung ----------
    def pose(s, t, cam=None):
        L_ = zeit.L; W = dict(rot=dict(puls=(N_ROT * t / L_) % 1., aus=max(-1., min(9., t - zeit.ROT_AUS)), an=max(-1., min(9., t - AN_ROT))), hell=dict(puls=hellphase(t), an=max(-1., min(9., t - AN_HELL)), ab=s5(AB_HELL, AB_HELL + D_AB, t)))
        dunkel = zeit.ROT_AUS + W_ROT + 1. < t < AN_ROT - .1
        if dunkel: W['rot']['puls'] = 0.
        if s.schein_rot.hide_render != dunkel: s.schein_rot.hide_render = dunkel
        for m in s.stoffe():
            for k, v in W['rot' if 'rot' in m.name else 'hell'].items():
                q = m.node_tree.nodes[k].outputs[0]
                if s.alt.get((m.name, k)) != v: q.default_value = v; s.alt[m.name, k] = v
_HA, _HB = zeit.B('kassen') - .1, AB_HELL       # im hellen Netz laufen die Pulse von _HA bis _HB schneller
def _rampe(t, a, d): x = max(0., min(1., (t - a) / d)); return d * (x ** 3 - x ** 4 / 2) + max(0., t - a - d)       # Integral einer weichen Stufe von 0 auf 1
def hellphase(t):
    """Phase der hellen Pulse (0 … 1): Tempo steigt weich, fällt am Schluss weich zurück; über das ganze Video genau eine ganze Zahl von Pulsen"""
    f = lambda q: _rampe(q, _HA, 1.) - _rampe(q, _HB, D_AB); v = F_LAUT - F_LEISE; L_ = zeit.L; n = round(F_LEISE * L_ + v * f(L_)); a = (n - v * f(L_)) / L_; return (a * t + v * f(t)) % 1.
def strassenstueck():
    """Leitung im Loch als Quader (untere Ecke, obere Ecke, Stoff): zwei Rahmen, vier Scheiben, drei Stege"""
    x0, x1, y0, y1 = LOCH; z = -.06; st = STAHL(); g = glasstoff('rot', _ortwerte); n = 4; d = (y1 - y0) / n; o = [((RX + q * (B + G) / 4 - (B - G) / 4, y0, z), (RX + q * (B + G) / 4 + (B - G) / 4, y1, z + HO), st) for q in (-1, 1)]
    return o + [((RX - G / 2 + .001, y0, z), (RX + G / 2 - .001, y1, z + HG), g)] + [((RX - G / 2 + .001, y0 + i * d - .015, z), (RX + G / 2 - .001, y0 + i * d + .015, z + HO - .0008), st) for i in range(1, n)]
