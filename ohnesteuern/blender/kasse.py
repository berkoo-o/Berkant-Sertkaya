"""Staatskasse: rundes Schatzhaus auf dem Platz bei stadt.KASSE. Stufen, Bossensockel mit Tresortür, zwölf Säulen vor einem Glaszylinder voller Münzen, Gebälk mit Schrift, Glaskuppel mit Kupferrippen.
Hinten mündet die rote Hauptleitung (Ventil, Schelle, Schauglas mit laufenden Münzen, Manometer) und taucht bei y −15,6 in den Boden, wo leitungen.py weitermacht.
Alles in Ortskoordinaten: Ursprung = KASSE auf Höhe des Platzes, +y zur Stadt; Azimut a (Grad) = Richtung (sin a, −cos a), Kamera bei −30.
Bewegung: Die Münzen sind echte Physik (kasse_muenzen.mjs, einmal vorab gerechnet, liegt in pc-out/ohnesteuern). tau_speicher(t) und tau_rohr(t) ordnen jeder Videozeit eine Sekunde der Rechnung zu;
im Rückwärtslauf zurück bis 0, deshalb hängt jedes Bild nur von t ab. Sichtbar gemacht werden nur Münzen am Glas und an der Oberfläche."""
from umfeld import *
import stadt, zeit, json
from scipy.interpolate import PchipInterpolator
from mathutils import Quaternion
HIER = os.path.dirname(os.path.abspath(__file__)); LAGER = os.path.join(HIER, '..', '..', 'pc-out', 'ohnesteuern')
M_ = json.load(open(os.path.join(HIER, 'kasse_masse.json'), encoding='utf-8')); RM, DM, SP, RO = M_['radius'], M_['dicke'], M_['speicher'], M_['rohr']
KX, KY = stadt.KASSE
A0 = -30.                                                    # Hauptachse: Tresortür und erster Schriftzug zeigen zur Kamera
Z1, Z2, Z3, Z4 = .45, 2.22, 6.10, 7.30                       # Oberkante Stufen, Sockel, Säulen, Gebälk
RG, RS = 2.70, 3.05                                          # Glas, Säulenkreis
V0, V1 = 2.40, 6.02                                          # Füllstand 0 und 100 % an der Skala
STEIN = lambda: beton('#eadfc9', False)
SOCKEL = lambda: beton('#d6c6a6', False)
STUFE = lambda: beton('#d9d0be', False)
GOLD = lambda: farbe('#c79c3f', .28, .9)
STAHL = lambda: farbe('#a9afb3', .30, .95)
EISEN = lambda: farbe('#4b5257', .42, .8)
DUNKEL = lambda: farbe('#17191b', .85)
SCHRIFT = lambda: farbe('#2b2622', .38, .35)
def ri(a, r=1.): a = math.radians(a); return r * math.sin(a), -r * math.cos(a)

# ====================================================================== Oberflächen
def patina(c='#7fb09c', d='#5a8d7e'):
    """altes Kupfer: helle Patina mit dunklen Läufern und braunen Stellen"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); g = N.new('ShaderNodeNewGeometry'); k = _misch(nt, _rau(nt, o, .9, 5, .3, .7), c, d); k = _misch(nt, _rau(nt, ort(nt, (3., 3., .5)), 1., 6, .50, .78, 0, .7), k, '#a9c9b6'); k = _misch(nt, _rau(nt, o, 1.8, 6, .60, .78, 0, .7), k, '#5d5340'); k = _mal(nt, k, _bereich(nt, g.outputs['Random Per Island'], 0, 1, .90, 1.08)); L.new(k, b.inputs['Base Color'])
        b.inputs['Metallic'].default_value = .15; b.inputs['Roughness'].default_value = .56; L.new(_bump(nt, _rau(nt, o, 4, 4, .3, .7), .25, .02), b.inputs['Normal'])
    return G_(f'patina{c}', f)
def rotlack(c='#c30b17'):
    """glänzend rot lackiertes Rohr: das Rot der Steuern"""
    def f(nt, b):
        L = nt.links; o = ort(nt); L.new(_misch(nt, _rau(nt, o, 1.1, 4, .3, .7), c, dunkler(c, .88)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .24; b.inputs['Coat Weight'].default_value = .9; b.inputs['Coat Roughness'].default_value = .05; L.new(_bump(nt, _rau(nt, o, 14, 3, .3, .7), .05, .01), b.inputs['Normal'])
    return G_(f'rotlack{c}', f)
def muenzgold(i):
    """drei leicht verschiedene Goldtöne; Riffelung am Rand aus dem Winkel"""
    c = ('#ffd467', '#fbc650', '#ffdf88')[i]
    def f(nt, b):
        L = nt.links; o = ort(nt); s = xyz(nt, o); w = rech(nt, 'ARCTAN2', s[1], s[0]); rf = rech(nt, 'SINE', rech(nt, 'MULTIPLY', w, 72.)); r = rech(nt, 'SQRT', rech(nt, 'ADD', rech(nt, 'MULTIPLY', s[0], s[0]), rech(nt, 'MULTIPLY', s[1], s[1])))
        rand = _bereich(nt, r, RM * .985, RM * .995); L.new(_misch(nt, _rau(nt, o, 9, 3, .3, .7, 0, .5), c, dunkler(c, .84)), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .84; L.new(_rau(nt, o, 16, 3, .3, .7, .24, .38), b.inputs['Roughness']); L.new(_bump(nt, rech(nt, 'MULTIPLY', rf, rand), .6, .006), b.inputs['Normal'])
    return G_(f'muenzgold{i}', f)
def rundpflaster(c, fuge, R0, k, hoch, dick=.014, streu=.2, versatz=.5):
    """Pflaster in Kreisen um den Ursprung: k Steine auf dem Umfang, Reihen `hoch` m tief"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); s = xyz(nt, o); w = rech(nt, 'ARCTAN2', s[1], s[0]); r = rech(nt, 'SQRT', rech(nt, 'ADD', rech(nt, 'MULTIPLY', s[0], s[0]), rech(nt, 'MULTIPLY', s[1], s[1]))); co = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'MULTIPLY', w, R0), co.inputs[0]); L.new(r, co.inputs[1])
        q = _stein(nt, co.outputs[0], versatz, Scale=1., Brick_Width=TAU * R0 / k, Row_Height=hoch, Mortar_Size=dick, Mortar_Smooth=.2, Color1=c, Color2=dunkler(c, 1 - streu), Mortar=fuge); L.new(_mal(nt, _mal(nt, q.outputs['Color'], _rau(nt, o, .5, 5, .3, .7, .84, 1.08)), _rau(nt, o, 9, 4, .3, .7, .93, 1.05)), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .82; L.new(_bump(nt, _rau(nt, o, 40, 4, .3, .7), .15, .004, _bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .7, .01)), b.inputs['Normal'])
    return G_(f'rundpflaster{c}{R0}{k}{hoch}', f)

# ====================================================================== Bauhilfen
def ringst(n, P, a0, a1, m, seg=4, enden=True):
    """Ringstück: Querschnitt P = [(r, z), …] gegen den Uhrzeigersinn, von Winkel a0 bis a1 (Grad, Azimut). Rundum weich, Querschnitt scharfkantig"""
    w = np.radians(np.linspace(a0, a1, seg + 1) - 90.); K = len(P)
    for i in range(K):
        (r0, z0), (r1, z1) = P[i], P[(i + 1) % K]; V = [(r * math.cos(x), r * math.sin(x), z) for r, z in ((r0, z0), (r1, z1)) for x in w]; k = seg + 1; n.add(V, [(j, j + 1, k + j + 1, k + j) for j in range(seg)], m, True)
    if enden:
        for x, d in ((w[0], 1), (w[-1], -1)): n.add([(r * math.cos(x), r * math.sin(x), z) for r, z in P], [tuple(range(K))[::d]], m)
def fase(r0, r1, z0, z1, f=.012): return [(r0, z0), (r1 - f, z0), (r1, z0 + f), (r1, z1 - f), (r1 - f, z1), (r0, z1)]
def ringreihe(n, P, k, m, fuge=.10, versatz=0., aus=None, seg=4):
    """Ring aus k Werkstücken mit echten Fugen (fuge in Grad); aus(a0, a1) = True lässt ein Stück weg"""
    d = 360. / k
    for i in range(k):
        a = (i + versatz) * d
        if aus is None or not aus(a, a + d): ringst(n, P, a + fuge / 2, a + d - fuge / 2, m, seg)
def F(n, eltern=None, p=None, name='kasse'):
    """Netz fest auf den Platz stellen (Ortskoordinaten); eltern = Leerobjekt, dessen Ursprung bei p liegt"""
    me = n.netz() if isinstance(n, Netz) else n; setort(me); o = link(bpy.data.objects.new(name, me)); o.location = (KX, KY, 0) if eltern is None else tuple(-v for v in p); o.parent = eltern; return o
def sechskant(n, p, achse, m, r=.03, h=.025): p = np.array(p, float); a = np.array(achse, float); a /= np.linalg.norm(a); n.zyl(p, p + a * h, r, m, 6)
def stern(k, r0, r1, a0=math.pi / 2): return [((r1 if i % 2 else r0) * math.cos(a0 + i * math.pi / k), (r1 if i % 2 else r0) * math.sin(a0 + i * math.pi / k)) for i in range(2 * k)]
def muenze_netz(i):
    n = Netz('muenze'); m = muenzgold(i); r, d = RM, DM / 2; pr = [(r, d * .62), (r * .972, d), (r * .865, d), (r * .84, d * .66), (r * .64, d * .66), (r * .625, d * .86), (r * .575, d * .86), (r * .56, d * .66)]
    n.dreh([(q, -z) for q, z in pr[::-1]] + pr, (0, 0, 0), m, 32, glatt=False); k = 32
    for s in (-1, 1):
        w = np.arange(k) / k * TAU; n.add(np.stack([.56 * r * np.cos(w), .56 * r * np.sin(w), np.full(k, s * d * .66)], 1), [tuple(range(k))[::s]], m); n.prisma(stern(5, r * .46, r * .20), s * d * .5, s * d * .9, m, 'z')
    me = n.netz(); setort(me); me.use_fake_user = True; return me
class Schwarm:
    """viele gleiche Münzen als Instanzen auf kleinen Dreiecken. setze(P, Q) mit Orten und Drehungen (x, y, z, w); drei Goldtöne, fest nach der Nummer der Münze"""
    def __init__(s, name, netze, eltern=None, ort=(KX, KY, 0)):
        s.T = []
        for i, me in enumerate(netze):
            pm = bpy.data.meshes.new(f'{name}{i}'); o = link(bpy.data.objects.new(f'{name}{i}', pm)); o.instance_type = 'FACES'; o.show_instancer_for_render = False; o.show_instancer_for_viewport = False; o.location = ort; o.parent = eltern; k = link(bpy.data.objects.new(f'{name}{i}_m', me)); k.parent = o; s.T.append((pm, o))
    def setze(s, nr, P, Q):
        E = np.array([(math.cos(a), math.sin(a), 0) for a in (0, TAU / 3, 2 * TAU / 3)]) * .05; v, w = Q[:, None, :3], Q[:, None, 3:]; c = np.cross(v, E[None]); V = E[None] + 2 * (w * c + np.cross(v, c)) + P[:, None]
        for i, (pm, o) in enumerate(s.T):
            X = V[nr % len(s.T) == i].reshape(-1, 3).astype(np.float32); k = len(X) // 3
            if len(pm.vertices) != len(X):
                pm.clear_geometry(); pm.vertices.add(len(X)); pm.loops.add(len(X)); pm.polygons.add(k)
                if k: pm.loops.foreach_set('vertex_index', np.arange(len(X), dtype=np.int32)); pm.polygons.foreach_set('loop_start', np.arange(k, dtype=np.int32) * 3)
            if k: pm.vertices.foreach_set('co', X.ravel())
            pm.update(calc_edges=True); o.hide_render = k == 0
def bogenschrift(n, text, a, r, z, h, m, tief=.06, datei='font_IT800.ttf', luft=.12):
    """erhabene Buchstaben auf einem Zylinder, mittig um den Azimut a"""
    fo = bpy.data.fonts.load(f'{D}/{datei}', check_existing=True); O = []; x = 0.
    for ch in text:
        c = bpy.data.curves.new('b', 'FONT'); c.body = ch; c.font = fo; c.size = h / .73; c.extrude = tief / 2; c.bevel_depth = .006; c.bevel_resolution = 1; c.offset = -.006; c.resolution_u = 6; q = link(bpy.data.objects.new('b', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
        v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); l0, l1 = v[:, 0].min(), v[:, 0].max(); O.append((v, [tuple(p.vertices) for p in me.polygons], x - l0)); x += l1 - l0 + h * luft; bpy.data.meshes.remove(me)
    w = x - h * luft
    for v, f, dx in O: b = math.radians(a - 90) + (v[:, 0] + dx - w / 2) / r; R = r + tief / 2 + .004 + v[:, 2]; n.add(np.stack([R * np.cos(b), R * np.sin(b), z - h / 2 + v[:, 1]], 1), f, m)
    return math.degrees(w / r)

# ====================================================================== das Schatzhaus
def gebaeude():
    st, so, stu, gd = STEIN(), SOCKEL(), STUFE(), GOLD(); n = Netz('stufen')
    for i, (r, q) in enumerate(((4.30, 30), (3.98, 28), (3.66, 26))): z = .15 * i; ringreihe(n, [(r - .5, z), (r - .03, z), (r - .03, z + .10), (r - .008, z + .108), (r, z + .12), (r, z + .138), (r - .012, z + .15), (r - .5, z + .15)], q, stu, .07, .5 * (i % 2))
    F(n); n = Netz('sockel'); n.dreh([(3.24, 0), (3.24, Z2 - .02), (2.70, Z2 - .02), (SP['loch'] + .01, SP['z1'] - .10)], (0, 0, 0), so, 72)
    def portal(a, b): m = ((a + b) / 2 - A0 + 180) % 360 - 180; return abs(m) < 17.5
    def rohr(a, b): m = ((a + b) / 2 - 180 + 180) % 360 - 180; return abs(m) < 7.
    ringreihe(n, [(3.2, .45), (3.54, .45), (3.54, .56), (3.50, .575), (3.47, .61), (3.40, .64), (3.2, .64)], 24, so, .08, 0, lambda a, b: portal(a, b))
    for i in range(4): z = .64 + i * .335; ringreihe(n, fase(3.2, 3.37, z + .006, z + .329, .022), 24, so, .22, .5 * (i % 2), portal, 5)
    ringreihe(n, [(2.72, 1.98), (3.38, 1.98), (3.40, 2.03), (3.46, 2.06), (3.52, 2.10), (3.54, 2.11), (3.54, 2.19), (3.51, Z2), (2.72, Z2)], 24, st, .06, .25); F(n)
    # Säulen: attische Basis, kannelierter Schaft, Blattkapitell
    n = Netz('saeulen'); fl = 16; K_ = fl * 6; w = np.arange(K_) / K_ * TAU; kan = 1 - .075 * np.maximum(0, np.sin((np.arange(K_) % 6) / 6 * math.pi)) ** .8; za, zb = Z2 + .27, Z3 - .42
    for i in range(12):
        a = 15 + 30 * i; x, y = ri(a, RS); c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); n.X = lage((x, y, 0), (0, 0, math.radians(a))); n.box((.42, .42, .09), (0, 0, Z2 + .046), st, .008); n.dreh([(0, .09), (.20, .09), (.215, .12), (.215, .14), (.195, .165), (.17, .175), (.17, .19), (.185, .205), (.185, .225), (.165, .245), (.150, .27), (0, .27)], (0, 0, Z2), st, 28)
        R = lambda z: .148 * (1 - .15 * ((z - za) / (zb - za)) ** 1.7); H_ = np.linspace(za, zb, 5); V = np.concatenate([np.stack([R(z) * kan * np.cos(w), R(z) * kan * np.sin(w), np.full(K_, z)], 1) for z in H_]); n.add(V, [(j * K_ + e, j * K_ + (e + 1) % K_, (j + 1) * K_ + (e + 1) % K_, (j + 1) * K_ + e) for j in range(4) for e in range(K_)], st, True)
        n.dreh([(.126, 0), (.146, .012), (.146, .032), (.126, .045), (.128, .10), (.142, .20), (.175, .275), (.19, .30), (0, .30)], (0, 0, zb), st, 24)
        for j in range(8):      # Blätter
            b = j * TAU / 8 + TAU / 16; e = np.array((math.cos(b), math.sin(b), 0)); q = np.array((-math.sin(b), math.cos(b), 0)); n.add([e * rr + q * u + (0, 0, zb + zz) for rr, zz, bb in ((.130, .05, .045), (.150, .14, .055), (.185, .215, .040), (.205, .205, .012)) for u in (-bb, bb)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(3)], st, True)
        for sx in (-1, 1): [n.zyl((sx * .165, sy * .165 - .022, zb + .275), (sx * .165, sy * .165 + .022, zb + .275), .052, st, 14) for sy in (-1, 1)]
        n.dreh([(.158, .052), (.164, .046), (.164, .036), (.158, .030)], (0, 0, zb - .02), gd, 24); n.box((.44, .44, .085), (0, 0, Z3 - .076), st, .012); n.box((.40, .40, .034), (0, 0, Z3 - .017), st, .004)
    F(n)
    # Gebälk: Architrav mit drei Bändern, Fries, Zahnschnitt, Kranzgesims
    n = Netz('gebaelk'); ringreihe(n, [(2.76, 6.10), (3.20, 6.10), (3.20, 6.155), (3.225, 6.16), (3.225, 6.215), (3.25, 6.22), (3.25, 6.265), (3.29, 6.28), (3.29, 6.31), (2.76, 6.31)], 12, st, .06, .5, None, 8)
    n.dreh([(3.215, 6.31), (3.215, 7.0)], (0, 0, 0), st, 144); n.dreh([(2.76, 7.0), (2.76, 6.31)], (0, 0, 0), st, 96); ringreihe(n, [(3.0, 6.985), (3.26, 6.985), (3.29, 7.02), (3.29, 7.04), (3.0, 7.04)], 12, st, .04, .5, None, 8)
    for i in range(96): a = i * 3.75; n.box((.115, .15, .085), (0, 0, 0), st, .004) if False else ringst(n, [(3.2, 7.04), (3.39, 7.04), (3.39, 7.12), (3.2, 7.12)], a, a + 2.25, st, 1)
    ringreihe(n, [(2.76, 7.12), (3.42, 7.12), (3.45, 7.15), (3.62, 7.155), (3.62, 7.235), (3.65, 7.25), (3.69, 7.29), (3.69, 7.315), (3.60, 7.32), (2.76, 7.32)], 24, st, .05, 0, None, 5); F(n)
    n = Netz('schrift'); br = [bogenschrift(n, 'STAATSKASSE', a, 3.215, 6.650, .50, SCHRIFT(), .07, luft=.10) for a in (A0, A0 + 120, A0 + 240)][0]; print('Schriftzug', round(br), 'Grad breit'); F(n); n = Netz('rosetten')
    for a in (A0 + 60, A0 + 180, A0 - 60):
        e = ri(a, 3.215); p = (e[0], e[1], 6.65); q = (e[0], e[1], 0); n.dreh([(.0, .05), (.035, .045), (.05, .03), (.15, .02), (.165, .035), (.19, .035), (.205, .0)][::-1], p, gd, 28, q); u = np.array(ri(a + 90)); r3 = np.array((e[0], e[1], 0)) / 3.215
        P = [np.array(p) + np.append(u, 0) * x_ + np.array((0, 0, y_)) for x_, y_ in stern(8, .15, .06)]; n.add([v + r3 * d for d in (.015, .055) for v in P], [tuple(range(16)), tuple(range(16, 32))[::-1]] + [(j, 16 + j, 16 + (j + 1) % 16, (j + 1) % 16) for j in range(16)], gd)
        for sg in (-1, 1):          # Lorbeerzweig links und rechts
            for j in range(4): b = math.radians(a - 90) + sg * (.235 + .055 * j) / 3.215 * 1.25; c = np.array((3.23 * math.cos(b), 3.23 * math.sin(b), 6.65 + .03 * math.sin(j * 1.2))); t = np.array((-math.sin(b), math.cos(b), 0)) * sg; [n.add([c, c + t * .05 + (0, 0, s_ * .045), c + t * .12 + (0, 0, s_ * .065), c + t * .07 + (0, 0, s_ * .015)], [(0, 1, 2, 3)], gd) for s_ in (-1, 1)]
    F(n)
    # Kupferkranz mit Stehfalzen, Glaskuppel mit Rippen, Laterne, Schaumünze
    ku = patina(); n = Netz('kranz'); k = 36
    for i in range(k): ringst(n, [(2.80, 7.50), (3.66, 7.325), (3.70, 7.325), (3.70, 7.345), (2.80, 7.525)], i * 10. + .02, (i + 1) * 10. - .02, ku, 3); x0, x1 = ri(i * 10., 3.69), ri(i * 10., 2.82); n.zug([(*x0, 7.362), (*x1, 7.545)], .017, ku, 6)
    n.dreh([(2.72, 7.40), (2.90, 7.40), (2.90, 7.60), (2.86, 7.64), (2.66, 7.64), (2.66, 7.40)], (0, 0, 0), ku, 96); kup = lambda f: (2.70 * math.cos(math.radians(f)), 7.62 + 1.55 * math.sin(math.radians(f)))
    for i in range(12): e = ri(15 + 30 * i); n.zug([(e[0] * r, e[1] * r, z) for r, z in (kup(f) for f in np.linspace(0, 77, 12))], .042, ku, 8)
    for i in range(12): e = ri(30 * i); n.zug([(e[0] * r, e[1] * r, z) for r, z in (kup(f) for f in np.linspace(0, 50, 8))], .020, ku, 6)
    for f, d in ((25, .026), (50, .030)): r, z = kup(f); n.ring(r, (0, 0, z), ku, d, 96, 8, (0, 0, 1))
    n.dreh([(.50, 9.08), (.68, 9.10), (.70, 9.13), (.70, 9.17), (.62, 9.20), (.46, 9.21), (.44, 9.24), (.44, 9.27), (.0, 9.27)], (0, 0, 0), ku, 40); n.dreh([(.0, 9.50), (.40, 9.50), (.46, 9.52), (.50, 9.55), (.50, 9.58), (.40, 9.64), (.24, 9.70), (.13, 9.78), (.10, 9.84), (0, 9.84)], (0, 0, 0), ku, 40)
    [n.zyl((*ri(22.5 + 45 * i, .36), 9.27), (*ri(22.5 + 45 * i, .36), 9.51), .036, ku, 10) for i in range(8)]; n.dreh([(0, 9.28), (.20, 9.28), (.20, 9.50)], (0, 0, 0), licht('#ffdf9e', 3.), 20); F(n)
    n = Netz('schaumuenze'); n.dreh([(.0, 9.82), (.09, 9.83), (.05, 9.88), (.085, 9.94), (.085, 9.97), (.05, 10.02), (0, 10.03)], (0, 0, 0), gd, 20); e = np.array((*ri(A0), 0)); c = (0, 0, 10.32); pr = [(.34, .025), (.325, .042), (.285, .042), (.275, .026), (0, .026)]; n.dreh([(r, -z) for r, z in pr[::-1]] + pr, c, gd, 48, e); u = np.array((*ri(A0 + 90), 0))
    for s_ in (-1, 1): P = [np.array(c) + u * x + np.array((0, 0, y)) for x, y in stern(5, .20, .085)]; n.add([v + e * s_ * d for d in (.02, .045) for v in P], [tuple(range(10)), tuple(range(10, 20))[::-1]] + [(j, 10 + j, 10 + (j + 1) % 10, (j + 1) % 10) for j in range(10)], gd)
    F(n)
    # Glas: Zylinder und Kuppel, Messingringe, Boden als stählerner Trichter
    n = Netz('glas'); g = glas((.945, .97, .965), .85, .012, .035); n.dreh([(RG, 2.24), (RG, 7.42)], (0, 0, 0), g, 96); n.dreh([kup(f) for f in np.linspace(0, 77, 14)], (0, 0, 0), g, 96); F(n)
    n = Netz('messing'); n.dreh([(2.715, Z2 + .0), (2.775, Z2), (2.775, Z2 + .10), (2.755, Z2 + .125), (2.715, Z2 + .125)], (0, 0, 0), gd, 96); n.dreh([(2.715, 6.02), (2.755, 6.02), (2.775, 6.045), (2.775, 6.10), (2.715, 6.10)], (0, 0, 0), gd, 96)
    for i in range(12): x, y = ri(15 + 30 * i, 2.728); n.box((.05, .03, 3.70), (x, y, 4.18), gd, .006, (0, 0, math.radians(15 + 30 * i))); [sechskant(n, (*ri(30 * i + d, 2.775), Z2 + .055), (*ri(30 * i + d), 0), EISEN(), .018, .014) for d in (-10, 0, 10)]
    F(n); n = Netz('boden'); sg = SP['loch']; z = lambda r: SP['z1'] + (SP['z0'] - SP['z1']) * (r - sg) / (SP['r'] - sg); bl = farbe('#8e979c', .34, .85)
    for i in range(16): ringst(n, [(sg, z(sg) - .06), (2.72, z(2.72) - .06), (2.72, z(2.72) - .008), (sg, z(sg) - .008)], i * 22.5 + .12, i * 22.5 + 22.38, bl, 6); [sechskant(n, (*ri(i * 22.5 + 1.6, r), z(r) - .010), (0, 0, 1), EISEN(), .022, .010) for r in (1.5, 1.9, 2.3)]
    n.dreh([(sg - .06, z(sg) - .10), (sg + .03, z(sg) - .10), (sg + .06, z(sg) - .012), (sg + .05, z(sg) - .002), (sg - .02, z(sg) - .002), (sg - .06, z(sg) - .03), (sg - .06, z(sg) - .10)], (0, 0, 0), gd, 72); n.dreh([(sg - .05, z(sg) - .05), (sg - .05, z(sg) - 1.25), (0, z(sg) - 1.3)], (0, 0, 0), DUNKEL(), 48); F(n)
    skala(); tresor()
def skala():
    """Füllstandsskala auf dem Glas im Feld der Hauptachse"""
    n = Netz('skala'); w = farbe('#fbfaf5', .45); r = RG + .012
    def strich(a0, a1, z, d): ringst(n, [(r - .004, z - d / 2), (r + .004, z - d / 2), (r + .004, z + d / 2), (r - .004, z + d / 2)], a0, a1, w, 3)
    for i in range(21): z = V0 + (V1 - V0) * i / 20; g = i % 5 == 0; strich(A0 - 10.2, A0 - (4.4 if g else 6.6 if i % 5 else 5.), z, .026 if g else .014)
    strich(A0 - 10.5, A0 - 10.1, (V0 + V1) / 2, V1 - V0)
    for p in (0, 25, 50, 75, 100): z = V0 + (V1 - V0) * p / 100; bogenschrift(n, str(p), A0 - .4 + (.6 if p == 100 else 0), r - .004, min(z, V1 - .06) if p == 100 else max(z, V0 + .07) if p == 0 else z, .17, w, .006, 'font_IT600.ttf', .10)
    F(n)
def tresor():
    """Portal mit runder Tresortür in der Hauptachse"""
    st, so, sh, ei, gd = STEIN(), SOCKEL(), STAHL(), EISEN(), GOLD(); n = Netz('portal'); n.X = lage((0, 0, 0), (0, 0, math.radians(A0))); zc, yv = 1.225, -3.62
    n.box((2.10, .62, .19), (0, yv + .31, .545), so, .012); n.box((2.02, .60, 1.36), (0, yv + .32, 1.315), so, .015); n.box((2.18, .70, .10), (0, yv + .33, 2.045), st, .015); n.box((2.26, .76, .085), (0, yv + .33, 2.138), st, .015); [n.box((.28, .09, 1.30), (q * .87, yv + .0, 1.32), st, .012) for q in (-1, 1)]; [n.box((.34, .13, .11), (q * .87, yv, .52), st, .012) for q in (-1, 1)]; [n.box((.34, .13, .08), (q * .87, yv, 1.95), st, .012) for q in (-1, 1)]
    ax = (0, -1, 0); n.dreh([(.0, .0), (.70, .0), (.70, .05), (.68, .07), (.595, .07), (.585, .055), (.585, .02), (0, .02)], (0, yv, zc), ei, 64, ax)
    n.dreh([(.565, .0), (.565, .085), (.55, .10), (.47, .10), (.46, .088), (.40, .088), (.39, .115), (.25, .125), (.24, .15), (.12, .16), (0, .16)], (0, yv, zc), sh, 64, ax)
    for i in range(16): a = TAU * (i + .5) / 16; sechskant(n, (.638 * math.cos(a), yv - .07, zc + .638 * math.sin(a)), ax, sh, .028, .022)
    for i in range(8): a = TAU * i / 8; c, s_ = math.cos(a), math.sin(a); n.zyl((.30 * c, yv - .125, zc + .30 * s_), (.54 * c, yv - .125, zc + .54 * s_), .034, gd, 14); n.box((.10, .05, .10), (.425 * c, yv - .112, zc + .425 * s_), ei, .008, (0, -a, 0))
    n.zyl((0, yv - .15, zc), (0, yv - .27, zc), .05, gd, 18); n.dreh([(0, .27), (.075, .27), (.085, .29), (.075, .32), (0, .33)], (0, yv, zc), gd, 24, ax)          # Drehkreuz
    for i in range(5): a = TAU * i / 5 + .3; c, s_ = math.cos(a), math.sin(a); n.zyl((0, yv - .295, zc), (.27 * c, yv - .295, zc + .27 * s_), .020, sh, 10); n.dreh([(0, -.035), (.026, -.026), (.036, 0), (.026, .026), (0, .035)], (.285 * c, yv - .295, zc + .285 * s_), gd, 14)
    [n.zyl((.735, yv - .06, zc + q - .10), (.735, yv - .06, zc + q + .10), .045, sh, 16) or n.box((.17, .04, .15), (.655, yv - .085, zc + q), sh, .01) for q in (-.30, .30)]; F(n)

# ====================================================================== die rote Hauptleitung
ZR, RR, YS, YE, BO = RO['z'], RO['r'], RO['yb'], RO['ye'], RO['bogen']; G2 = RO['spalt'] / 2
def flansch(n, y, m, r=.48, d=.07, k=10, sg=0):
    """Flansch in der Rohrachse, Vorderkante bei y; sg = Seite der Schraubenköpfe (0 = beide)"""
    f = .012; n.dreh([(RR - .03, 0), (r - f, 0), (r, f), (r, d - f), (r - f, d), (RR - .03, d)], (0, y, ZR), m, 48, (0, 1, 0)); st = STAHL()
    for i in range(k):
        a = TAU * (i + .5) / k; p = ((r - .062) * math.cos(a), 0, ZR + (r - .062) * math.sin(a))
        for s_ in ((-1, 1) if sg == 0 else (sg,)): sechskant(n, (p[0], y + (d if s_ > 0 else 0), p[2]), (0, s_, 0), st, .034, .030)
def rohrstueck(n, y0, y1, m, innen=.30):
    n.dreh([(innen, 0), (RR, 0), (RR, y1 - y0), (innen, y1 - y0)], (0, y0, ZR), m, 48, (0, 1, 0)); n.dreh([(innen, y1 - y0), (innen, 0)], (0, y0, ZR), farbe('#3a1012', .7), 40, (0, 1, 0))
def sattel(n, y, b):
    st, ei = SOCKEL(), STAHL(); n.box((.92, b, .14), (0, y, .072), st, .015); n.box((.72, b - .14, .60), (0, y, .44), st, .02); [n.box((.16, b - .16, .30), (q * .30, y, .84), st, .015) for q in (-1, 1)]
    P = [((RR + .012) * math.cos(a), y, ZR + (RR + .012) * math.sin(a)) for a in np.linspace(-.35, math.pi + .35, 28)]
    for i in range(27): a, c = np.array(P[i]), np.array(P[i + 1]); u = (a - (0, y, ZR)) / (RR + .012); v = (c - (0, y, ZR)) / (RR + .012); n.add([a + (0, -.05, 0), a + (0, .05, 0), c + (0, .05, 0), c + (0, -.05, 0), a + u * .016 + (0, -.05, 0), a + u * .016 + (0, .05, 0), c + v * .016 + (0, .05, 0), c + v * .016 + (0, -.05, 0)], [(4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5)], ei)
    for q in (-1, 1): n.box((.13, .14, .03), (q * .425, y, .995), ei, .006); sechskant(n, (q * .43, y, 1.01), (0, 0, 1), ei, .032, .03)
def zifferblatt():
    W = 512; im = Image.new('RGB', (W, W), '#fbf9f2'); d = ImageDraw.Draw(im); c = W / 2; f = ImageFont.truetype(f'{D}/font_IT800.ttf', 50); f2 = ImageFont.truetype(f'{D}/font_IT600.ttf', 34); d.ellipse((8, 8, W - 8, W - 8), outline='#1d1f21', width=6)
    for i in range(41): a = math.radians(225 - 270 * i / 40); g = i % 10 == 0; r0, r1 = (178 if g else 196), 222; d.line((c + r0 * math.cos(a), c - r0 * math.sin(a), c + r1 * math.cos(a), c - r1 * math.sin(a)), fill='#1d1f21', width=11 if g else 5)
    for i in range(5): a = math.radians(225 - 270 * i / 4); d.text((c + 140 * math.cos(a), c - 140 * math.sin(a)), str(i * 25), font=f, fill='#1d1f21', anchor='mm')
    d.text((c, 322), 'ZUFLUSS', font=f2, fill='#1d1f21', anchor='mm'); return im
class Leitung:
    def __init__(s):
        r, st, ei = rotlack(), STAHL(), EISEN(); n = Netz('rohr_haus')       # Stück am Haus: Wandplatte, Schieber, Flansch vor der Schelle
        n.box((1.62, .34, 1.52), (0, 3.36, 1.21), SOCKEL(), .02); n.box((1.34, .06, 1.34), (0, 3.55, ZR), ei, .012); [sechskant(n, (q * .57, 3.58, ZR + w * .57), (0, 1, 0), st, .042, .035) for q in (-1, 1) for w in (-1, 0, 1)]; flansch(n, 3.58, r, .52, .08, 12, 1); rohrstueck(n, 3.60, 4.62, r); flansch(n, 4.55, r); flansch(n, 4.63, r)
        n.dreh([(RR, 0), (.40, .05), (.47, .14), (.47, .34), (.40, .43), (RR, .48)], (0, 4.70, ZR), r, 48, (0, 1, 0)); n.dreh([(.24, .40), (.24, .60), (.30, .62), (.30, .70), (.20, .72), (.15, .80), (.13, .98), (.09, 1.0), (.0, 1.0)], (0, 4.94, ZR), r, 28); [sechskant(n, (.265 * math.cos(a), 4.94 + .265 * math.sin(a), ZR + .70), (0, 0, 1), st, .022, .02) for a in np.arange(8) * TAU / 8]
        n.zyl((0, 4.94, ZR + 1.0), (0, 4.94, ZR + 1.20), .028, st, 12); hz = ZR + 1.14; n.ring(.36, (0, 4.94, hz), ei, .032, 40, 10, (0, 0, 1)); n.dreh([(0, -.05), (.07, -.05), (.07, .05), (0, .05)], (0, 4.94, hz), ei, 18); [n.zug([(0, 4.94, hz + .02), (.18 * math.cos(a), 4.94 + .18 * math.sin(a), hz + .035), (.36 * math.cos(a), 4.94 + .36 * math.sin(a), hz)], .020, ei, 8) for a in np.arange(5) * TAU / 5]
        flansch(n, 5.18, r); flansch(n, 5.26, r); rohrstueck(n, 5.30, YS - G2, r); flansch(n, YS - G2 - .07, r, sg=-1); n.ring(RR + .006, (0, 6.05, ZR), r, .016, 40, 6, (0, 1, 0)); [sattel(n, y, b) for y, b in RO['sockel']]; F(n)
        # Stück zum Boden: ruckt beim Bruch hoch, dreht sich um den Fußpunkt
        s.dreh = bpy.data.objects.new('rohr_gelenk', None); link(s.dreh); s.dreh.location = (KX, KY + YE, 0); p = (0, YE, 0); n = Netz('rohr_boden'); y0 = YS + G2; flansch(n, y0, r, sg=1); rohrstueck(n, y0 + .02, 8.14, r); flansch(n, 8.12, r, .455, .06, 8, -1); flansch(n, 8.86, r, .455, .06, 8, 1); rohrstueck(n, 8.90, YE - BO + .01, r)
        for i in range(4): a = TAU * (i + .5) / 4 + .0; n.zyl((.405 * math.cos(a), 8.16, ZR + .405 * math.sin(a)), (.405 * math.cos(a), 8.88, ZR + .405 * math.sin(a)), .018, st, 8)
        n.zug([(0, YE - BO + BO * math.sin(a), ZR - BO + BO * math.cos(a)) for a in np.linspace(0, math.pi / 2, 16)] + [(0, YE, z) for z in (.4, .2, -.12)], RR, r, 48, kappe=False); n.ring(RR + .006, (0, YE - BO + .005, ZR), r, .016, 40, 6, (0, 1, 0)); n.ring(RR + .006, (0, YE, ZR - BO), r, .016, 40, 6, (0, 0, 1)); F(n, s.dreh, p)
        n = Netz('schauglas'); n.dreh([(.325, 0), (.325, .72)], (0, 8.15, ZR), glas((.95, .97, .965), .9, .01, .04), 48, (0, 1, 0)); F(n, s.dreh, p)
        n = Netz('fuss'); n.dreh([(.40, .0), (.64, .0), (.64, .05), (.62, .07), (.46, .08), (.44, .15), (.40, .17), (.375, .17), (.375, .0)], (0, YE, 0), ei, 48); [sechskant(n, (.55 * math.cos(a), YE + .55 * math.sin(a), .072), (0, 0, 1), st, .036, .03) for a in np.arange(10) * TAU / 10]; F(n)
        # Manometer auf dem Bogen
        s.druck = bpy.data.objects.new('manometer', None); link(s.druck); s.druck.parent = s.dreh; mz = 2.30; s.druck.location = (0, -.42, mz); s.druck.rotation_euler = (math.radians(-16), 0, math.radians(-34)); g = GOLD(); n = Netz('stutzen'); n.zyl((0, YE - .42, ZR + RR - .10), (0, YE - .42, 1.72), .055, g, 16); sechskant(n, (0, YE - .42, 1.60), (0, 0, 1), g, .095, .09); n.zyl((0, YE - .42, 1.70), (0, YE - .42, mz - .40), .035, g, 12); F(n, s.dreh, p)
        n = Netz('uhr'); a = (0, -1, 0); n.dreh([(0, -.10), (.36, -.10), (.42, -.06), (.44, .0), (.44, .055), (.425, .075), (.40, .075), (.395, .03), (0, .03)], (0, 0, 0), g, 56, a); o = F(n, s.druck, (0, 0, 0)); me = bpy.data.meshes.new('blatt'); k = 48; me.from_pydata([(.395 * math.cos(TAU * i / k), -.034, .395 * math.sin(TAU * i / k)) for i in range(k)], [], [tuple(range(k))]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', (.5 + .5 * math.cos(TAU * l.vertex_index / k), .5 + .5 * math.sin(TAU * l.vertex_index / k))) for l in me.loops]; me.materials.append(bildmat('zufluss', zifferblatt(), .5, .1)); F(me, s.druck, (0, 0, 0))
        n = Netz('zeiger'); z_ = farbe('#b3121b', .4); n.prisma([(-.022, -.09), (.022, -.09), (.012, .30), (0, .335), (-.012, .30)], -.052, -.044, z_, 'y'); n.dreh([(0, .040), (.045, .040), (.045, .062), (0, .066)], (0, 0, 0), ei, 18, a); s.zeiger = F(n, s.druck, (0, 0, 0)); n = Netz('deckglas'); n.dreh([(.40, .072), (0, .072)], (0, 0, 0), glas((.97, .98, .975), .8, .01, .02), 40, a); F(n, s.druck, (0, 0, 0))
        # Schelle: zwei Halbschalen und sechs Schrauben, bewegt von der Physik
        s.los = []; n0 = STAHL()
        for q in (-1, 1):
            n = Netz('schelle'); m_ = 40; W = np.linspace(-math.pi / 2 + .06, math.pi / 2 - .06, m_); P = [(.492, -.23), (.492, .23), (.550, .23), (.550, .205), (.535, .195), (.535, -.195), (.550, -.205), (.550, -.23)]; K = len(P); R = lambda r_, y: [(q * r_ * math.cos(a), y, r_ * math.sin(a)) for a in W]
            for i in range(K): n.add(R(*P[i]) + R(*P[(i + 1) % K]), [(j, j + 1, m_ + j + 1, m_ + j)[::q] for j in range(m_ - 1)], n0, True)
            [n.add([R(*p_)[e_] for p_ in P], [tuple(range(K))[::q * d_]], n0) for e_, d_ in ((0, -1), (-1, 1))]; [n.box((.045, .44, .19), (q * .062, 0, w * .625), n0, .008) for w in (-1, 1)]; [n.box((.012, .05, .30), (q * .548, y, 0), ei, .003) for y in (-.12, .12)]; s.los.append(F(n))
        for i in range(6): n = Netz('schraube'); n.zyl((0, -.10, 0), (0, .10, 0), .022, st, 10); n.zyl((0, .075, 0), (0, .112, 0), .042, st, 6); n.zyl((0, -.105, 0), (0, -.07, 0), .042, st, 6); s.los.append(F(n))
        for o in s.los: o.rotation_mode = 'QUATERNION'
        # Schild
        x, y, b, a = RO['schild']; n = Netz('schild'); n.X = lage((x, y, 0), (0, 0, math.radians(a))); [n.zyl((q * (b / 2 - .12), .045, 0), (q * (b / 2 - .12), .045, 1.42), .028, ei, 12) or n.dreh([(0, 0), (.075, 0), (.075, .02), (.03, .035)], (q * (b / 2 - .12), .045, 0), ei, 16) for q in (-1, 1)]; n.box((b, .03, .46), (0, 0, 1.16), farbe('#f6f3ea', .35, 0, .4), .008); F(n); W_, H_ = 900, 276; im = Image.new('RGB', (W_, H_), '#f8f5ec'); d = ImageDraw.Draw(im); d.rounded_rectangle((12, 12, W_ - 13, H_ - 13), 26, outline='#b8101b', width=14); d.text((W_ / 2, H_ / 2 + 2), 'STEUERN', font=ImageFont.truetype(f'{D}/font_IT800.ttf', 168), fill='#b8101b', anchor='mm'); me = Flaeche('x', 0, -1).feld(-b / 2 + .012, b / 2 - .012, .942, 1.378, .018, bildmat('schild_steuern', im, .4, .2)); n_ = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', n_); n_ = n_.reshape(-1, 3) @ np.array(n.X)[:3, :3].T + np.array(n.X)[:3, 3]; me.vertices.foreach_set('co', n_.astype(np.float32).ravel()); me.update(); F(me)

# ====================================================================== der Platz
def buchs(x, y, s=1.):
    n = Netz('kuebel'); st = STEIN(); n.dreh([(0, 0), (.30 * s, 0), (.31 * s, .05), (.25 * s, .08), (.25 * s, .12), (.33 * s, .20 * s), (.37 * s, .46 * s), (.41 * s, .49 * s), (.41 * s, .55 * s), (.34 * s, .55 * s), (0, .50 * s)], (x, y, 0), st, 28); [n.dreh([(0, -.02), (.028, -.012), (.028, .012), (0, .02)], (x + .36 * s * math.cos(a), y + .36 * s * math.sin(a), .36 * s), st, 8) for a in np.arange(12) * TAU / 12]; F(n)
    r = np.random.default_rng(int(abs(x * 97 + y * 31))); k = 3000; a = r.normal(size=(k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; P = a * (.46 * s) * (1 + .06 * r.normal(size=(k, 1))) + (x, y, .94 * s); m = bpy.data.materials.get('heckenlaub') or laubmat('heckenlaub', '#3f5c26', '#6d8a3c', .30); u = np.cross(a, r.normal(size=(k, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(a, u) + a * .5; g = .035 + .03 * r.random((k, 1))
    me = bpy.data.meshes.new('buchs'); me.from_pydata(np.stack([P + u * g, P + v * g, P - u * g, P - v * g], 1).reshape(-1, 3).tolist(), [], np.arange(k * 4).reshape(-1, 4).tolist()); me.materials.append(m); me.update(); o = link(bpy.data.objects.new('buchs', me)); o.location = (KX, KY, 0); n = Netz('kern'); n.dreh([(0, -.42 * s), (.30 * s, -.30 * s), (.42 * s, 0), (.30 * s, .30 * s), (0, .42 * s)], (x, y, .94 * s), farbe('#2f4022', .95), 16); F(n)
def kandelaber(n, x, y, h=3.3):
    """Straßenlaterne mit gusseisernem Mast und Glasgehäuse"""
    g = farbe('#2f3a35', .4, .6); p = (x, y, 0); n.dreh([(0, 0), (.21, 0), (.21, .07), (.17, .10), (.15, .22), (.10, .30), (.115, .36), (.085, .46), (.06, .60), (.045, h - .95), (.075, h - .92), (.075, h - .88), (.04, h - .84), (.035, h - .72), (.09, h - .66), (0, h - .64)], p, g, 20); n.zug([(x - .26, y, h - 1.02), (x, y, h - 1.0), (x + .26, y, h - 1.02)], .018, g, 8)
    n.dreh([(0, h - .63), (.10, h - .63), (.18, h - .18), (0, h - .18)], p, licht('#ffe3b0', 3.), 6, glatt=False); [n.zyl((x + .11 * math.cos(a), y + .11 * math.sin(a), h - .64), (x + .195 * math.cos(a), y + .195 * math.sin(a), h - .16), .013, g, 6) for a in np.arange(6) * TAU / 6]; n.dreh([(0, h - .18), (.24, h - .18), (.23, h - .14), (.12, h - .02), (.06, h + .01), (.06, h + .07), (.02, h + .10), (0, h + .20)], p, g, 12, glatt=False)
def platz(S):
    dk = rundpflaster('#7d7566', '#575043', 4.6, 132, .155, .010, .22); he = rundpflaster('#d8c8a4', '#978a70', 5.8, 128, .205, .010, .16); mi = rundpflaster('#b9a582', '#83775f', 5.8, 128, .205, .010, .18); n = Netz('ornament'); f = lambda r0, r1, a0, a1, m, z=.006, k=6: ringst(n, [(r0, .0), (r1, .0), (r1, z), (r0, z)], a0, a1, m, k)
    f(4.10, 4.72, 0, 360, dk, .006, 144); f(7.12, 7.62, 0, 360, dk, .006, 180)
    for i in range(24): f(4.72, 7.12, i * 15. - 7.5, i * 15. + 7.5, he if i % 2 else mi, .006, 12)
    for i in range(12):              # Strahlenstern
        a = 15 + 30 * i; P = [(*ri(a - 4.2, 4.74), .0), (*ri(a, 7.08), 0), (*ri(a + 4.2, 4.74), 0)]; n.prisma([(x, y) for x, y, _ in P], .004, .0085, dk, 'z')
    d2 = platten('#7d7566', '#575043', .16, .16, .5, .85, .010, .2); x0, x1, y0, y1 = stadt.PLATZ_X[0] - KX, stadt.PLATZ_X[1] - KX, stadt.PLATZ_Y[0] - KY, stadt.PLATZ_Y[1] - KY
    for a, b, c, e in ((x0 + .25, x1 - .25, y0 + .25, y0 + .57), (x0 + .25, x1 - .25, y1 - .57, y1 - .25), (x0 + .25, x0 + .57, y0 + .57, y1 - .57), (x1 - .57, x1 - .25, y0 + .57, y1 - .57)): n.box((b - a, e - c, .008), ((a + b) / 2, (c + e) / 2, .002), d2)
    F(n)
    for a in (A0 - 20, A0 + 20, 72, 108): buchs(*ri(a, 5.05), 1.)
    n = Netz('laternen'); [kandelaber(n, x, y) for x, y in ((9.4, -6.9), (9.6, 1.2), *RO['laternen'])]; F(n)
    fest(bank_netz(2.), (KX + 8.7, KY - 3.0, 0), -math.pi / 2); fest(bank_netz(2.), (KX + 8.7, KY + 4.0, 0), -math.pi / 2); fest(eimer_netz(), (KX + 8.9, KY - 1.2, 0), -math.pi / 2); fest(bank_netz(2.), (KX + 2.2, KY - 7.15, 0), math.pi); fest(bank_netz(2.), (KX + 5.4, KY - 7.15, 0), math.pi); fest(eimer_netz(), (KX + 3.8, KY - 7.2, 0), math.pi)
    # Poller mit Ketten um die Stufen, offen am Portal und an der Leitung
    n = Netz('ketten'); ei, gd = EISEN(), GOLD(); W = [a for a in range(0, 360, 20)]; wo = {}
    for a in W:
        d0, d1 = (a - A0 + 180) % 360 - 180, (a - 180 + 180) % 360 - 180
        if abs(d0) < 22 or abs(d1) < 15: continue
        x, y = ri(a, 4.42); wo[a] = 1; n.dreh([(0, 0), (.075, 0), (.075, .03), (.035, .06), (.028, .62), (.04, .64), (.04, .67), (.0, .67)], (x, y, 0), ei, 14); n.dreh([(0, .66), (.045, .69), (.055, .725), (.045, .76), (0, .78)], (x, y, 0), gd, 14)
    for a in wo:
        if (a + 20) % 360 in wo:
            N_ = 15
            for j in range(N_): u = (j + .5) / N_; x, y = ri(a + 20 * u, 4.42); du = math.radians(20) * 4.42 / N_; z = .60 - .17 * 4 * u * (1 - u); nei = math.atan2(-.17 * 4 * (1 - 2 * u) / N_, du); n.X = lage((x, y, z), (0, 0, math.radians(a + 20 * u))) @ lage((0, 0, 0), (0, -nei, 0)) @ lage((0, 0, 0), (math.pi / 2 * (j % 2), 0, 0)); n.zug([(-.056, -.020, 0), (-.030, -.030, 0), (.030, -.030, 0), (.056, -.020, 0), (.056, .020, 0), (.030, .030, 0), (-.030, .030, 0), (-.056, .020, 0)], .0095, ei, 6, True)
            n.X = Matrix()
    F(n)
    if 'rathaus' in S.H:             # Baumscheibe um den Baum, den die Zelle des Rathauses auf den Platz stellt
        n = Netz('baumscheibe'); x, y = 26.5 - KX, -17.4 - KY; [n.dreh([(r, .0), (r, .012), (r + .05, .012), (r + .05, 0)], (x, y, 0), ei, 40) for r in (.35, .47, .59, .71)]; n.dreh([(.76, 0), (.76, .03), (.86, .03), (.86, 0)], (x, y, 0), STEIN(), 40); [n.box((.46, .035, .013), (x + .54 * math.cos(a), y + .54 * math.sin(a), .006), ei, 0, (0, 0, a)) for a in np.arange(12) * TAU / 12]; F(n)
    zu = lambda x, y, tx, ty: math.atan2(tx - x, -(ty - y)); lt = ((3.1, -5.9, 'schaut', 'p4', 0, 0), (7.1, -4.6, 'arme', 'p7', 7.9, -4.2), (7.9, -4.2, 'steht2', 'p2', 7.1, -4.6)); [figuren.mensch(w, l, (KX + x, KY + y, .006), zu(x, y, tx, ty)) for x, y, l, w, tx, ty in lt]; figuren.mensch('p8', 'sitzt', (KX + 5.05, KY - 7.10, .02), math.pi)

# ====================================================================== Physik lesen, Zeitplan, Bewegung
def lade(name):
    f = os.path.join(LAGER, name)
    if not os.path.exists(f): raise SystemExit(f'{name} fehlt: erst node kasse_muenzen.mjs {name[6:-4]}')
    b = open(f, 'rb').read(); k, n = np.frombuffer(b, np.int32, 2); fps = float(np.frombuffer(b, np.float32, 1, 8)[0]); return np.frombuffer(b, np.int16, offset=16).reshape(k, n, 7), fps
def kreisel(X, fps, letzte, t0):
    """Die letzten Münzen: springen hochkant, drehen sich auf der Kante und trudeln wie eine Euler-Scheibe aus (Neigung sinkt, der Auflagepunkt läuft immer schneller um). Schreibt ihre Lagen ab t0 in eine Kopie der Rechnung"""
    X = X.copy(); r = random.Random(4); f0 = int(math.ceil(t0 * fps)); n = len(X); nei = math.atan2(SP['z0'] - SP['z1'], SP['r'] - SP['loch']); dt = 1 / 240
    for i, j in enumerate(letzte):
        A = X[f0, j]; p = A[:3] / 2048.; q0 = Quaternion((A[6], A[3], A[4], A[5])).normalized(); a = math.atan2(p[1], p[0]); k = min(2.32, max(1.75, math.hypot(p[0], p[1]))); fl = lambda x: SP['z1'] + (SP['z0'] - SP['z1']) * (x - SP['loch']) / (SP['r'] - SP['loch']); N_ = Vector((-math.sin(nei) * math.cos(a), -math.sin(nei) * math.sin(a), math.cos(nei))); B_ = Vector((0, 0, 1)).rotation_difference(N_)
        ruhe = Vector((k * math.cos(a), k * math.sin(a), fl(k))); st = i * .055 + r.uniform(0, .05); hop, D_ = .40, r.uniform(1.55, 2.05); sg = r.choice((-1, 1)); am = math.radians(r.uniform(70, 80)); fi = r.random() * TAU; psi = 0.; h0 = (p[2] - ruhe.z); Z_, t = {}, 0.
        while f0 + t * fps < n + 1:          # φ = Lage des Auflagepunkts, α = Neigung, ψ = Drehung um die eigene Achse
            x = t - st; u = min(1., max(0., (x - hop) / D_)); al = 0. if x <= 0 else am * ss_(x / hop) if x < hop else am * max(0., 1 - u) ** .62 * (1 - .06 * math.sin(math.pi * u)); W = 0. if x <= 0 or u >= 1 else 13. * ss_(x / hop) if x < hop else min(44., 13. * (math.sin(am) / max(.02, math.sin(al))) ** .55); Z_[round(t * 240)] = (fi, al, psi, x); fi += sg * W * dt; psi -= sg * W * math.cos(al) * dt; t += dt
        lau = lambda fi, al, psi: B_ @ Quaternion((0, 0, 1), fi) @ Quaternion((1, 0, 0), al) @ Quaternion((0, 0, 1), psi); aus = lau(*[Z_[0][c] for c in range(3)]).inverted() @ q0
        for f in range(f0, n):
            fi, al, psi, x = Z_[round((f - f0) / fps * 240)]; c = ruhe + N_ * (RM * math.sin(al) + DM / 2 * math.cos(al) + .004 + (.17 * 4 * (x / hop) * (1 - x / hop) if 0 < x < hop else 0)); m = min(1., (f - f0) / fps / .10); c = Vector(p.tolist()).lerp(c, m); q = lau(fi, al, psi) @ aus; q = -q if q.w < 0 else q; X[f, j] = [round(v * 2048) for v in c] + [round(v * 32767) for v in (q.x, q.y, q.z, q.w)]
    return X
def ss_(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
KNALL = zeit.ROT_AUS                                         # die Schelle springt genau ab, wenn das Rot erlischt
ZUR = zeit._zur(0)                                           # Rückwärtslauf, zugleich mit dem ersten Gebäude
LEER = zeit.E('antwort') - .2
class Teil:
    def __init__(s, S):
        gebaeude(); s.L = Leitung(); platz(S); s.X, s.fps = lade('kasse_speicher.bin'); s.Y, s.fps2 = lade('kasse_rohr.bin'); J = json.load(open(os.path.join(LAGER, 'kasse_speicher.json'))); s.leer = J['leer']; s.X = kreisel(s.X, s.fps, J['letzte'], J['stoss']); s.ende = (len(s.X) - 1) / s.fps; s.ende2 = (len(s.Y) - 1) / s.fps2
        Mz = [muenze_netz(i) for i in range(3)]; s.S1 = Schwarm('speicher', Mz); s.S2 = Schwarm('spritzer', Mz); s.S3 = Schwarm('zufluss', Mz, s.L.dreh, (0, -YE, 0)); s.alt = {}; s._stand(); s._plan(); s._zeiger_skala()
        r = np.random.default_rng(5); k = 10; s.sch_d = .171; s.sch_n = k; w = np.arange(k) / k * TAU; s.sch = [(np.array((.045 * math.cos(3 * a + 1), 0, .045 * math.sin(2 * a))), Euler((math.pi / 2 + .42 * math.sin(a), .42 * math.cos(a + .6), 2 * a)).to_quaternion()) for a in w]
    # ---------- Füllstand der Rechnung ----------
    def _stand(s):
        da = s.X[:, :, 2] > -32768; s.rest = da.sum(1) / da.shape[1]; H = []
        g = np.arange(18) * .3 - 2.55; innen = np.hypot(*np.meshgrid(g, g, indexing='ij')) < 2.6
        for k in range(len(s.X)):       # Höhe der Münzen am Glas, gegen Ende die mittlere Höhe des Rests
            P = s.X[k][da[k]][:, :3] / 2048.; r = np.hypot(P[:, 0], P[:, 1]); q = P[r > SP['r'] - .55, 2]; T = np.full((18, 18), V0 - .12); np.maximum.at(T, tuple(np.clip(((P[:, c] + 2.7) / .3).astype(int), 0, 17) for c in (0, 1)), P[:, 2]); H.append(max(np.percentile(q, 97) if len(q) > 25 else V0, T[innen].mean()))
        H = np.minimum.accumulate(gaussian_filter(np.array(H), 6)); s.hoehe = np.clip((H - V0) / (V1 - V0), 0, 1)
    def _plan(s):
        """Stand am Glas (0 … 1 der Skala), der zur Videozeit t erreicht sein soll → Sekunde der Rechnung, weich verbunden; in ruhigen Strecken rutschen die Münzen schubweise nach"""
        B, E = zeit.B, zeit.E; f = np.arange(len(s.hoehe)) / s.fps; H = s.hoehe + np.linspace(1e-6, 0, len(f)); tief = lambda y: float(np.interp(-y, -H, f)); t0 = tief(.985)
        P = [(KNALL + .25, 0.), (E('steuer'), .30 * t0), (B('kasse') - .10, t0), (E('kasse') + .4, tief(.50)), (B('antwort') + .05, tief(.32)), (B('antwort') + .42 * (LEER - B('antwort')), tief(.22)), (LEER, s.leer)]; s.P = [p[0] for p in P]; s.kurve = PchipInterpolator(s.P, [p[1] for p in P]); s.schub = ((s.P[1], s.P[2]), (s.P[3], s.P[4])); print('Speicher', [(round(a, 2), round(b, 2)) for a, b in P], 'leer', round(s.leer, 2), 'Ende', round(s.ende, 2))
    def tau_speicher(s, t):
        def vor(t):
            if t <= s.P[0]: return 0.
            if t >= LEER: return min(s.ende, s.leer + (t - LEER))
            for a, b in s.schub:
                if a < t < b: k = max(1, round((b - a) / 2.2)); u = (t - a) / (b - a) * k; i = int(u); v = u - i; t = a + (b - a) * (i + .30 * v + .70 * ss_((v - .32) / .36)) / k; break
            return float(s.kurve(t))
        a, b = ZUR; return vor(t) if t <= a else 0. if t >= b else vor(a) * (1 - ss_((t - a) / (b - a)))
    def tau_rohr(s, t):
        v = lambda t: min(s.ende2, max(0., t - KNALL)); a, b = ZUR; return v(t) if t <= a else 0. if t >= b else v(a) * (1 - ss_((t - a) / (b - a)))
    def fuellstand(s, t): return float(np.interp(s.tau_speicher(t) * s.fps, np.arange(len(s.hoehe)), s.hoehe))
    @staticmethod
    def lagen(X, f):
        """Orte und Drehungen zum (gebrochenen) Bild f, dazu: ist da"""
        k = min(int(f), len(X) - 2); u = f - k; A, B = X[k].astype(np.float32), X[k + 1].astype(np.float32); da = A[:, 2] > -32768; B = np.where((B[:, 2] > -32768)[:, None], B, A); P = (A[:, :3] * (1 - u) + B[:, :3] * u) / 2048; a, b = A[:, 3:], B[:, 3:]; b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b); Q = a * (1 - u) + b * u; return P, Q / np.linalg.norm(Q, axis=1, keepdims=True), da
    @staticmethod
    def sichtbar(P, da):
        """nur Münzen am Glas und nahe der Oberfläche"""
        r = np.hypot(P[:, 0], P[:, 1]); g = .30; i, j = (np.clip(((P[:, c] + 3.) / g).astype(int), 0, 20) for c in (0, 1)); T = np.full((21, 21), -9.); np.maximum.at(T, (i[da], j[da]), P[da, 2]); U = np.where(T < -8, 9., T); Q = np.pad(U, 1, constant_values=9.); U = np.min([Q[1 + a:22 + a, 1 + b:22 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0); return da & ((r > SP['r'] - .62) | (P[:, 2] > U[i, j] - .62))
    def _zeiger_skala(s):
        """kleiner roter Zeiger an einer Messingschiene vor dem Glas, folgt dem Münzstand"""
        n = Netz('schiene'); n.zyl((*ri(A0 - 11.6, RG + .06), Z2 + .12), (*ri(A0 - 11.6, RG + .06), 6.06), .014, GOLD(), 10); F(n); n = Netz('zeiger'); a = math.radians(A0 - 11.6 - 90); r = RG + .06; m = farbe('#b3121b', .35, 0, .5); p = lambda x, z, d: ((r + d) * math.cos(a + x / r), (r + d) * math.sin(a + x / r), z); P = [(-.07, .075), (-.07, -.075), (.05, -.075), (.17, 0), (.05, .075)]; n.add([p(x, z, d) for d in (-.028, .028) for x, z in P], [tuple(range(5)), tuple(range(5, 10))[::-1]] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)], m); s.marke = F(n)
    # ---------- Zufluss im Schauglas ----------
    def fluss(s, t):
        """zurückgelegter Weg der Münzen im Rohr (m); steht zwischen KNALL und Ende des Rückwärtslaufs, über den ganzen Loop genau ein Vielfaches der Münzfolge"""
        v = 1.7; aus, an = .30, zeit.L - ZUR[1]; hin = lambda t: v * (t if t < KNALL else KNALL + (lambda x: x - x * x / (2 * aus))(min(aus, t - KNALL)))
        if t <= ZUR[1]: return hin(t)
        h = hin(ZUR[1]); ra = min(.9, an * .8); w = lambda x: v * (x * x / (2 * ra) if x < ra else x - ra / 2); G = s.sch_d * s.sch_n; D_ = h + w(an); k = math.ceil(D_ / G) * G - D_; x = t - ZUR[1]; return h + w(x) + k * ss_(x / (ra * 1.2))
    def pose(s, t, cam):
        t = t % zeit.L if t >= zeit.L else t; a = s.alt; T = s.tau_speicher(t)
        if a.get('T') != T: a['T'] = T; P, Q, da = s.lagen(s.X, T * s.fps); m = s.sichtbar(P, da); s.S1.setze(np.nonzero(m)[0], P[m], Q[m]); s.marke.location = (KX, KY, V0 + (V1 - V0) * float(np.interp(T * s.fps, np.arange(len(s.hoehe)), s.hoehe)))
        R = s.tau_rohr(t)
        if a.get('R') != R:
            a['R'] = R; P, Q, da = s.lagen(s.Y, R * s.fps2)
            for o, p, q in zip(s.L.los, P, Q): o.location = Vector((KX, KY, 0)) + Vector(p.tolist()); o.rotation_quaternion = (q[3], q[0], q[1], q[2])
            m = da.copy(); m[:8] = False; m &= R > 0; s.S2.setze(np.nonzero(m)[0], P[m], Q[m]); e = math.radians(1.05); s.L.dreh.rotation_euler = (-e * (1 - math.exp(-7.5 * R) * math.cos(26 * R)), 0, 0)
            druck = .74 * math.exp(-5.2 * R) * (1 + .30 * math.sin(20 * R) * math.exp(-3 * R)) if R < 2. else 0.; s.L.zeiger.rotation_euler = (0, math.radians(-135 + 270 * max(0., druck)), 0)
        W = s.fluss(t)
        if a.get('W') != W: a['W'] = W; n = s.sch_n; d = s.sch_d; k = 8; y = np.array([7.98 + ((i * d - W) % (n * d)) for i in range(n)]); ix = np.array([i for i in range(n) if y[i] < 9.30]); s.S3.setze(ix, np.array([(s.sch[i][0][0], y[i], ZR + s.sch[i][0][2]) for i in ix]), np.array([(q.x, q.y, q.z, q.w) for q in (s.sch[i][1] for i in ix)]))
