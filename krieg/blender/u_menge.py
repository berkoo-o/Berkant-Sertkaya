# Menschen, Gepäck, Toilettenkabine und Tore für Szene U
from u_teile import *
from u_weg import YL, KY, KT
import json
LEDER = {'braun': '#6b4327', 'gruen': '#33493c', 'blau': '#2a3f5e', 'wein': '#6a2531', 'sand': '#b0966c', 'grau': '#565b61', 'rost': '#9c5227', 'schwarz': '#25272a'}
def koffer_netz(farbe, b=.62, t=.24, h=.43):
    """Reisekoffer, steht hochkant auf z = 0, breite Seite nach −Y, Griff oben"""
    c = LEDER[farbe]; le = M('u_leder_' + farbe, c, .48, coat=.25, noise=.14, nscale=9, bump=.12, bscale=60); ka = M('u_kante_' + farbe, '#%02x%02x%02x' % tuple(round(v * .55) for v in hexrgb(c)), .5); me_ = M('u_beschlag', '#c9b98c', .28, metal=1.); e = empty('koffer'); P = lambda o: parent(o, e)
    P(box('k', (b, t, h - .03), (0, 0, (h - .03) / 2 + .012), le, .035, 3)); P(box('naht', (b + .008, .016, h - .024), (0, 0, (h - .03) / 2 + .012), ka, .036, 3)); [P(box('ecke', (.07, t + .008, .07), (qx * (b / 2 - .031), 0, z), ka, .032, 3)) for qx in (-1, 1) for z in (.044, h - .049)]
    [P(box('gurt', (.032, t + .010, h - .020), (qx * b * .26, 0, (h - .03) / 2 + .012), ka, .034, 3)) for qx in (-1, 1)]; [P(box('schloss', (.045, .020, .030), (qx * b * .17, -.012, h - .012), me_, .005, 2)) for qx in (-1, 1)]
    z = h - .018; P(rohrzug('griff', [(-.075, 0, z - .005), (-.072, 0, z + .022), (-.045, 0, z + .034), (.045, 0, z + .034), (.072, 0, z + .022), (.075, 0, z - .005)], .010, ka, 8)); return netz([e], 'koffer_' + farbe)
def tasche_netz(farbe, b=.52, t=.26, h=.27):
    """weiche Reisetasche mit zwei Henkeln"""
    c = LEDER[farbe]; st = M('u_stoff_' + farbe, c, .85, sheen=.3, bump=.25, bscale=45); ka = M('u_kante_' + farbe, '#%02x%02x%02x' % tuple(round(v * .55) for v in hexrgb(c)), .5); e = empty('tasche'); P = lambda o: parent(o, e); R_ = []
    for x, f in ((-b / 2, .82), (-b / 2 + .012, .93), (-b / 4, 1.0), (0, .97), (b / 4, 1.0), (b / 2 - .012, .93), (b / 2, .82)): R_.append([(x, y, h / 2 + (z - 0) * f) for y, _, z in [(p[0], 0, p[2]) for p in sring(0, t * f, h, 0, 0, 3.2, 28, .98)]])
    P(loft('t', R_, st)); [P(box('band', (.035, t * 1.01, h * 1.004), (q * b * .22, 0, h / 2), ka, .085, 4)) for q in (-1, 1)]; [P(rohrzug('henkel', [(-b * .22, q * .05, h * .97), (-b * .20, q * .055, h + .06), (-b * .10, q * .05, h + .115), (b * .10, q * .05, h + .115), (b * .20, q * .055, h + .06), (b * .22, q * .05, h * .97)], .009, ka, 8)) for q in (-1, 1)]; return netz([e], 'tasche_' + farbe)
def rucksack_netz(farbe):
    c = LEDER[farbe]; st = M('u_stoff_' + farbe, c, .85, sheen=.3, bump=.25, bscale=45); ka = M('u_kante_' + farbe, '#%02x%02x%02x' % tuple(round(v * .55) for v in hexrgb(c)), .5); e = empty('ruck'); P = lambda o: parent(o, e); P(loft('r', [[(x, y, z) for x, y in rrect_poly(.31 * f, .20 * f, .07 * f, 5)] for z, f in ((.0, .86), (.02, .97), (.15, 1.02), (.30, .98), (.40, .86), (.45, .62), (.465, .36))], st)); P(box('fach', (.22, .07, .17), (0, -.105, .14), st, .028, 4)); P(box('klappe', (.27, .19, .05), (0, -.012, .405), ka, .024, 4)); P(rohrzug('schlaufe', [(-.03, .03, .45), (-.03, .03, .50), (.03, .03, .50), (.03, .03, .45)], .007, ka, 8)); return netz([e], 'ruck_' + farbe)

# ---------- lebendige Figuren: wenige Netze mit Formschlüsseln, viele Kopien ----------
class Leben:
    """Netze mit Kopfdrehung und Gewichtsverlagerung; alle Kopien eines Netzes bewegen sich gemeinsam"""
    def __init__(s, seed=5): s.N, s.R = {}, np.random.default_rng(seed)
    def netz(s, wer, lage, nr=0):
        k = (wer, lage, nr)
        if k in s.N: return s.N[k][0]
        me = _netz_kopie(wer, lage); o = bpy.data.objects.new('u_form', me); p = punkte(wer, lage); o.shape_key_add(name='Basis'); kopf = punkte(wer, 'steht2') - punkte(wer, 'steht'); z = p[:, 2] / p[:, 2].max(); a = np.clip(z / .60, 0, 1); weg = np.zeros_like(p); weg[:, 0] = .034 * a * a * (3 - 2 * a) - .018 * np.clip((z - .60) / .40, 0, 1) ** 1.5
        if lage == 'sitzt': q = np.clip((p[:, 2] - .55) / .75, 0, 1); weg[:, 0] = .030 * q * q * (3 - 2 * q); weg[:, 1] = -.030 * q * q
        K = []
        for n, d in (('kopf', kopf), ('gewicht', weg)): sk = o.shape_key_add(name=n); sk.data.foreach_set('co', (p + d).ravel()); sk.slider_min = -1.; sk.value = 0.; K.append(sk)
        s.N[k] = (me, K, s.R.uniform(0, TAU, 4), s.R.uniform(.85, 1.2, 4), o); return me
    def pose(s, t):
        for me, K, f, g, _ in s.N.values(): K[0].value = cl(.75 * math.sin(.95 * g[0] * t + f[0]) + .45 * math.sin(1.9 * g[1] * t + f[1]), -.9, 1.); K[1].value = cl(.8 * math.sin(1.15 * g[2] * t + f[2]) + .3 * math.sin(2.3 * g[3] * t + f[3]), -1., 1.)
    def werte(s): return [(k, 'value') for v in s.N.values() for k in v[1]]
def _netz_kopie(wer, lage):
    from figuren import _netz; return _netz(wer, lage).copy()
def menge(L):
    """Menge, Schlange und Gepäck nach u_menge.json (u_setzen.py: ohne Überschneidungen). Liefert alle Objekte"""
    J = json.load(open(f'{D}/u_menge.json')); assert abs(J['YL'] - YL) < .02, 'Fahrt geändert: u_setzen.py neu laufen lassen'; O = []; kf = [koffer_netz(c) for c in ('braun', 'gruen', 'blau', 'wein', 'sand', 'grau')] + [koffer_netz('rost', .66, .28, .43), koffer_netz('schwarz', .58, .22, .43)]; ta = [tasche_netz(c) for c in ('blau', 'braun', 'gruen', 'wein')] + [rucksack_netz(c) for c in ('rost', 'grau', 'blau')]
    for o in J['dinge']:
        p = (o['x'], o['y'], 0)
        if o['art'] == 'k': O.append(kopie(kf[o['nr']], p, o['rz'], 1., 'gepaeck'))
        elif o['art'] == 't': O.append(kopie(ta[o['nr']], p, o['rz'], 1., 'gepaeck'))
        else:
            O.append(kopie(L.netz(o['wer'], o['lage'], 1 if o.get('reihe') and o['wer'][0] == 'p' and o['lage'] == 'steht' else 0), p, o['rz'], o['s'], 'mensch'))
            if o['sitz'] >= 0: O.append(kopie(kf[o['sitz']], (p[0] - .02 * math.sin(o['rz']), p[1] + .02 * math.cos(o['rz']), 0), o['rz'], 1., 'sitz'))
    return O
def handy_an(o):
    """Handy in der rechten Hand der Lage „handy“: schmales Gerät, Schirm zum Gesicht; hängt an der Figur. Liefert (Objekt, Leuchtwert)"""
    ge = M('u_handy', '#15171a', .25, coat=1.); sm = leucht('u_handyschirm', '#dfeaff', 3.); sb = sm.node_tree.nodes['Principled BSDF']; e = empty('handy'); n = Vector((-.25, .70, .64)).normalized(); u = (Vector((0, 0, 1)) - n * n.z).normalized(); r = u.cross(n); P = rrect_poly(.073, .152, .011, 5); k = parent(loft('gehaeuse', [[(x * f, y * f, z) for x, y in P] for z, f in ((-.0040, .95), (-.0030, 1.), (.0030, 1.), (.0040, .95))], ge), e)
    f = parent(meshob('schirm', [(x * .92, y * .955, .0043) for x, y in P], [tuple(range(len(P)))], [[(0, 0)] * len(P)], [0], [sm]), e); li = parent(box('linse', (.020, .020, .002), (.018, .055, -.0048), ge, .006, 3), e); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = Matrix((r, u, n)).transposed().to_quaternion(); e.location = Vector((.131, -.408, 1.245)) + u * .052 + n * .012; e.parent = o; return e, sb.inputs['Emission Strength']

# ---------- Kabine ----------
def klo_netz():
    """weißes Standklosett mit Sitz, hochgeklapptem Deckel und Spülkasten; Vorderseite nach −Y, Rückseite bei y = 0"""
    ke = M('u_keramik', '#f6f5f1', .09, coat=1.); si = M('u_klositz', '#fbfaf7', .22, coat=.4); ch = M('u_edel', '#c8ccd0', .22, metal=1.); wa = M('u_wasser', '#7fa3ad', .03, coat=1.); e = empty('klo'); P = lambda o: parent(o, e)
    def ov(b, l, z, yc, n=48, k=2.25, v=1.): return [(b / 2 * math.copysign(abs(math.cos(TAU * i / n)) ** (2 / k), math.cos(TAU * i / n)), yc + l / 2 * (v if math.sin(TAU * i / n) < 0 else 1.) * math.copysign(abs(math.sin(TAU * i / n)) ** (2 / k), math.sin(TAU * i / n)), z) for i in range(n)]
    P(loft('fuss', [ov(.25, .42, 0, -.30, k=3.), ov(.24, .41, .03, -.30, k=3.), ov(.20, .36, .12, -.30, k=2.6), ov(.21, .38, .20, -.31), ov(.30, .47, .30, -.345), ov(.355, .53, .365, -.37), ov(.365, .54, .392, -.375), ov(.352, .525, .402, -.375), ov(.27, .41, .402, -.385), ov(.255, .39, .392, -.385), ov(.22, .33, .30, -.37), ov(.13, .19, .20, -.33), ov(.10, .14, .17, -.31)], ke, sub=1)); P(loft('wasser', [ov(.205, .30, .272, -.365), ov(.01, .01, .272, -.365)], wa, cap=False))
    P(loft('sitz', [ov(.372, .455, .408, -.415), ov(.380, .463, .416, -.415), ov(.374, .457, .428, -.415), ov(.345, .425, .434, -.415), ov(.250, .315, .432, -.42), ov(.232, .295, .422, -.42), ov(.236, .30, .408, -.42), ov(.372, .455, .408, -.415)], si, cap=False)); d = P(loft('deckel', [ov(.372, .455, .0, 0), ov(.380, .463, .010, 0), ov(.370, .453, .022, 0), ov(.30, .37, .026, 0), ov(.02, .03, .026, 0)], si)); d.rotation_euler = (math.radians(98), 0, 0); d.location = (0, -.175, .645)
    P(box('kasten', (.40, .165, .36), (0, -.085, .60), ke, .030, 4)); P(box('kastendeckel', (.425, .185, .035), (0, -.088, .795), ke, .014, 3)); P(cyl('taste', .024, .02, (0, -.088, .818), ch, verts=32, bevel=.005)); P(box('hals', (.22, .12, .10), (0, -.13, .40), ke, .03, 3)); return netz([e], 'klo')
def vorhang(xa, xb, z0, z1, falten, amp, m, name='vorhang', nz=26, seed=1):
    """schwerer Stoffvorhang mit Falten, oben gerafft, unten etwas weiter"""
    R_ = np.random.default_rng(seed); n = falten * 14 + 1; ph = R_.uniform(-.35, .35, falten + 2); V, F = [], []
    for k in range(nz):
        v = k / (nz - 1); z = z1 + (z0 - z1) * v
        for i in range(n): u = i / (n - 1); a = TAU * falten * u; f = np.interp(u * falten, np.arange(falten + 2), ph); w = amp * (.55 + .45 * v); V.append((xa + (xb - xa) * u + .012 * math.sin(a * 2 + f) * v, w * math.sin(a + f * v) + .010 * math.sin(a * .5 + 3 * v), z + .004 * math.sin(a)))
    for k in range(nz - 1): F += [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for i in range(n - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); me.update(); o = link(bpy.data.objects.new(name, me)); o.modifiers.new('d', 'SOLIDIFY').thickness = .006; return o
def stoff_mat(name, c, durch=.35):
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = .85; b.inputs['Sheen Weight'].default_value = .35; t = N.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = srgb(c); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = durch; o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def fliesenbild(b, h, k, c1, c2, zband, px=260, seed=2):
    nx, nz = round(b / k), round(h / k); R_ = np.random.default_rng(seed); A = np.zeros((nz, nx, 3)); A[:] = np.array(hexrgb(c1)) / 255; A[nz - round(zband / k):] = np.array(hexrgb(c2)) / 255; A *= 1 + R_.normal(size=(nz, nx, 1)) * .035; q = round(k * px); A = np.repeat(np.repeat(A, q, 0), q, 1); f = np.ones(A.shape[:2]); g = max(2, round(.004 * px)); 
    for i in range(g): f[i::q] = .70; f[:, i::q] = .70
    return np.clip(A * f[..., None], 0, 1)
def kabine(y0, w=1.40, t=1.20, h=2.18):
    """einzelne Toilettenkabine, Vorderkante bei y0, Mitte x = 0. Liefert (Objekte, Lampe, Leuchtwert)"""
    bl = M('u_kabinenblech', '#c9d2c6', .36, coat=.3); ra = M('u_kabinenrahmen', '#8f9a92', .35, metal=.7); al = M('u_edel', '#c8ccd0', .22, metal=1.); O = []; A_ = O.append; d = .035; yb = y0 + t
    [A_(box('seite', (d, t, h - .12), (q * (w / 2 - d / 2), y0 + t / 2, (h - .12) / 2 + .12), bl, .008, 2)) for q in (-1, 1)]; [A_(box('pfosten', (.055, .055, h + .04), (q * (w / 2 - .02), y, (h + .04) / 2), ra, .008, 3)) for q in (-1, 1) for y in (y0, yb)]; A_(box('dach', (w + .06, t + .08, .05), (0, y0 + t / 2, h + .045), bl, .012, 3)); A_(box('blende', (w - .06, .04, .20), (0, y0 + .005, h - .08), bl, .008, 2))
    fm = bild_mat('u_kabinenfliese', fliesenbild(w - .06, h - .02, .10, '#efe3c8', '#c4622b', 1.30), .15, .6); A_(tafelflaeche('rueck', w - .06, h - .02, fm, (0, yb - .035, (h - .02) / 2 + .01))); A_(box('rueckwand', (w, .03, h), (0, yb - .012, h / 2), bl, .004, 2))
    k = kopie(klo_netz(), (0, yb - .045, 0)); A_(k); vm = stoff_mat('u_vorhang', '#d9a441', .38); st = A_(stab((-w / 2 + .03, y0 + .075, h - .215), (w / 2 - .03, y0 + .075, h - .215), .012, al, 12))
    for q in (-1, 1):
        v = vorhang(-(w / 2 - .045), -.31, .10, h - .235, 5, .036, vm, seed=4); v.location = (0, y0 + .075, 0); A_(v)
        if q > 0: v.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); v.data.flip_normals()          # rechts genau gespiegelt
        for i in range(6): r = lathe('ring', [(.014, -.003), (.019, 0), (.014, .003), (.014, -.003)], [al], 16); r.rotation_euler = (0, math.pi / 2, 0); r.location = (q * (w / 2 - .06 - .064 * i), y0 + .075, h - .218); A_(r)
    sm = schild_mat('WC', .46, .19, 'u_wc', 500); A_(box('wcrueck', (.48, .02, .21), (0, y0 - .026, h - .08), al, .006, 2)); A_(tafelflaeche('wc', .46, .19, sm, (0, y0 - .0375, h - .08)))
    lm, lb = emis('u_kabinenlampe', '#ffd9a0', 9.); bpy.ops.mesh.primitive_uv_sphere_add(radius=.085, segments=40, ring_count=20, location=(0, yb - .135, 1.62)); o = bpy.context.object; o.data.materials.append(lm); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.visible_shadow = False; A_(o); A_(cyl('lampenfuss', .045, .06, (0, yb - .055, 1.62), al, (math.pi / 2, 0, 0), 32, .008))
    rm = M('u_papier', '#fbfaf6', .9); [A_(cyl('rolle', .052, .098, (x, yb - .135, .862), rm, verts=40, bevel=.006)) for x in (.115,)]; A_(cyl('rollenkern', .020, .100, (.115, yb - .135, .8625), M('u_pappe', '#8d6a45', .9), verts=20))
    l = bpy.data.lights.new('kabinenlicht', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .70, .60; l.color = (1., .70, .40); l.energy = 26.; lo = link(bpy.data.objects.new('kabinenlicht', l)); lo.location = (0, y0 + t * .52, h - .02); lo.visible_camera = False; A_(lo); return O, l, lb.inputs['Emission Strength']

# ---------- Stahltore ----------
def tore():
    """glatte schwere Stahltore vor beiden Tunnelmündern und der Treppe"""
    st = mat('u_tor', '#a9b8b3', .38, noise=.08, nscale=1.2, coat=.25); ra = M('u_torrahmen', '#6d7a76', .45, metal=.3); al = M('u_edel', '#c8ccd0', .22, metal=1.); T0, T1, TH = 3.3, 6.55, 2.95; O = []; A_ = O.append
    for q in (-1, 1):
        xm = q * (T0 + T1) / 2; b = T1 - T0; A_(box('tor', (b + .10, .26, TH - GB), (xm, Y1 - .16, (TH + GB) / 2), st, .03, 3)); [A_(box('torrand', (.12, .34, TH - GB + .10), (xm + d * (b / 2 + .05), Y1 - .16, (TH + GB) / 2), ra, .02, 2)) for d in (-1, 1)]; A_(box('torsturz', (b + .34, .34, .16), (xm, Y1 - .16, TH + .06), ra, .02, 2)); A_(box('stoss', (.03, .02, TH - GB - .1), (xm, Y1 - .295, (TH + GB) / 2), ra)); [A_(box('riegel', (.62, .07, .11), (xm, Y1 - .325, z), al, .02, 3)) for z in (.1, 1.9)]
    A_(box('treppentor', (3.5, .22, 2.78), (0, Y1 - .13, 1.39), st, .03, 3)); A_(box('treppenrahmen', (3.74, .28, .14), (0, Y1 - .13, 2.84), ra, .02, 2)); [A_(box('treppenrand', (.12, .28, 2.80), (q * 1.80, Y1 - .13, 1.40), ra, .02, 2)) for q in (-1, 1)]; A_(box('stoss', (.03, .02, 2.7), (0, Y1 - .245, 1.38), ra)); return O

# ---------- Deckel im Bahnsteig ----------
def deckelrahmen(x, y):
    """Edelstahlrahmen bündig im Terrazzo und Sitz des Deckels"""
    ed = M('u_rahmenstahl', '#8d9398', .34, metal=1., noise=.08, nscale=6); o = lathe('rahmen', [(.42, -.030), (.466, -.030), (.466, -.004), (.472, .002), (.545, .002), (.556, -.004), (.556, -.05)], [ed], 96); o.location = (x, y, 0); [setattr(p, 'use_smooth', False) for p in o.data.polygons]; return o
def deckel_bewegung(dk, sk, dp, t, z0, z1):
    """Schraube dreht sich heraus, Platte hebt sich und gleitet zur Seite (z0 … z1); aus autobahn.py"""
    d = z1 - z0; u = s5(z0 - .55, z0 + .10, t); sk.rotation_euler = (0, 0, -u * 4.2); h_ = s5(z0, z0 + .42 * d, t); w_ = s5(z0 + .25 * d, z1, t); dk.location = (dp[0] + 1.20 * w_, dp[1] + .10 * w_, dp[2] + .30 * h_ * (1 - .62 * s5(z0 + .62 * d, z1 + .05, t)) + .02 * h_); dk.rotation_euler = (.10 * h_ * (1 - w_), .16 * math.sin(math.pi * w_), .5 * w_)
