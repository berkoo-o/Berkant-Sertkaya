"""Umfeld für ein einzelnes Gebäude: Holzplatte, Straße, Gehwege, Rasen mit echten Halmen, Bäume, Laternen, Autos, Fußgänger, Nachbarhäuser, Licht und Kamera.
Das Gebäude steht mit der Vorderseite bei y = 0 und reicht nach +y. Gehweg y −6 … 0, Straße y −12,5 … −6, Gehweg gegenüber −15 … −12,5."""
from stk import *
import figuren
PX0, PX1, PY0, PY1 = -34., 34., -19.5, 46.
def zusammen(objs, name='netz'):
    """viele feste Objekte in ein Netz (mit Attribut 'ort'); schneller Aufbau, wenig Objekte"""
    bpy.context.view_layer.update(); V, O, LV, LS, LT, MI, SM, ms = [], [], [], [], [], [], [], []; nv = nl = 0
    for o in objs:
        me = o.data; n = len(me.vertices); v = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', v); X = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ X[:3, :3].T + X[:3, 3]); a = me.attributes.get('ort'); w = np.zeros(n * 3, np.float32)
        if a: a.data.foreach_get('vector', w)
        O.append(w.reshape(-1, 3)); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); p = len(me.polygons); ls = np.zeros(p, np.int32); me.polygons.foreach_get('loop_start', ls); mi = np.zeros(p, np.int32); me.polygons.foreach_get('material_index', mi); sm = np.zeros(p, bool); me.polygons.foreach_get('use_smooth', sm); ix = []
        for m in me.materials:
            if m not in ms: ms.append(m)
            ix.append(ms.index(m))
        LV.append(lv + nv); LS.append(ls + nl); MI.append(np.array(ix or [0])[np.clip(mi, 0, max(0, len(ix) - 1))]); SM.append(sm); nv += n; nl += len(lv)
    me = bpy.data.meshes.new(name); me.vertices.add(nv); me.vertices.foreach_set('co', np.concatenate(V).astype(np.float32).ravel()); me.loops.add(nl); me.loops.foreach_set('vertex_index', np.concatenate(LV)); P = np.concatenate(LS); me.polygons.add(len(P)); me.polygons.foreach_set('loop_start', P); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', np.concatenate(MI)); me.polygons.foreach_set('use_smooth', np.concatenate(SM)); a = me.attributes.new('ort', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate(O).astype(np.float32).ravel()); me.update(calc_edges=True); me.validate(); alt = [o.data for o in objs]
    for o in objs: bpy.data.objects.remove(o)
    for d in set(alt):
        if d.users == 0: bpy.data.meshes.remove(d)
    return link(bpy.data.objects.new(name, me))
def fest(n, loc=(0, 0, 0), rz=0.):
    """festes Netz()-Teil in die Szene stellen"""
    me = n.netz() if isinstance(n, Netz) else n; setort(me); o = link(bpy.data.objects.new('fest', me)); o.location = loc; o.rotation_euler = (0, 0, rz); return o
def flaeche(x0, x1, y0, y1, z0, z1, m, b=0.): n = Netz('flaeche'); n.box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, b); return fest(n)

# ---------- Straßenmöbel als Netze (Ursprung am Boden) ----------
def laterne_netz(h=5.2):
    n = Netz('laterne'); g = farbe('#3d4448', .4, .7); n.dreh([(.11, 0), (.11, .5), (.07, .6), (.055, h - .4), (.05, h)], (0, 0, 0), g, 16); n.zug([(0, 0, h - .05), (0, -.25, h + .18), (0, -.75, h + .28), (0, -1.25, h + .26)], .04, g, 10); n.box((.26, .72, .07), (0, -1.45, h + .25), g, .025); n.box((.18, .56, .012), (0, -1.45, h + .208), farbe('#f5efdc', .3)); return n.netz()
def bank_netz(b=1.8):
    n = Netz('bank'); h = holz('#a8763f', '#7a5228', 0); g = farbe('#3f4549', .45, .6); [n.box((b, .085, .035), (0, -.18 + i * .11, .45), h, .008) for i in range(4)]; [n.box((b, .03, .085), (0, .245 + i * .015, .60 + i * .12), h, .008) for i in range(3)]
    for q in (-1, 1): n.box((.05, .45, .04), (q * b * .4, 0, .415), g, .008); n.box((.05, .05, .42), (q * b * .4, -.16, .21), g, .008); n.box((.05, .05, .86), (q * b * .4, .21, .45), g, .008, (-.08, 0, 0))
    return n.netz()
def eimer_netz(): n = Netz('eimer'); g = farbe('#4a5a4c', .5, .3); n.dreh([(.0, .12), (.20, .12), (.22, .75), (.235, .76), (.235, .79), (.20, .79), (.19, .30), (0, .30)], (0, 0, 0), g, 20); n.zyl((0, .26, 0), (0, .26, .95), .03, farbe('#6c7376', .4, .7), 10); return n.netz()
def tonne_netz(c='#3a4046', deckel=None):
    n = Netz('tonne'); g = farbe(c, .5); d = farbe(deckel or c, .5); n.box((.56, .60, .86), (0, 0, .52), g, .05); n.box((.60, .70, .06), (0, -.02, .98), d, .025); [n.zyl((q * .22, .32, .10), (q * .30, .32, .10), .10, farbe('#1c1e20', .8), 14) for q in (-1, 1)]; n.zyl((-.24, .36, .94), (.24, .36, .94), .018, g, 8); return n.netz()
def rad_netz(c='#2f6f8f'):
    """Fahrrad, Länge entlang x"""
    n = Netz('rad'); f = farbe(c, .3, .2, .6); s = farbe('#17191b', .7); m = farbe('#c4c8ca', .25, 1.); [n.ring(.33, (x, 0, .35), s, .018, 28, 6, (0, 1, 0)) for x in (-.52, .52)]; [n.zyl((x, 0, .35), (x + .33 * math.cos(a), 0, .35 + .33 * math.sin(a)), .003, m, 4) for x in (-.52, .52) for a in np.arange(0, TAU, TAU / 12)]
    [n.zyl(p, q, .016, f, 8) for p, q in (((-.52, 0, .35), (-.12, 0, .32)), ((-.12, 0, .32), (-.22, 0, .82)), ((-.52, 0, .35), (-.21, 0, .74)), ((-.21, 0, .74), (.36, 0, .80)), ((-.12, 0, .32), (.38, 0, .72)), ((.52, 0, .35), (.35, 0, .95)))]; n.box((.24, .13, .05), (-.23, 0, .87), s, .02); n.zug([(.30, -.27, .98), (.36, -.12, 1.0), (.36, .12, 1.0), (.30, .27, .98)], .013, m, 8); n.zyl((-.12, -.09, .32), (-.12, .09, .32), .07, m, 14); return n.netz()
def hecke(x0, x1, y0, y1, h, seed=1):
    r = np.random.default_rng(seed); A = (x1 - x0) * (y1 - y0) + 2 * h * ((x1 - x0) + (y1 - y0)); k = int(A * 210); V, F = [], []; n = Netz('kern'); n.box((x1 - x0 - .12, y1 - y0 - .12, h - .08), ((x0 + x1) / 2, (y0 + y1) / 2, h / 2 - .04), farbe('#2f4022', .95)); fest(n); m = bpy.data.materials.get('heckenlaub') or laubmat('heckenlaub', '#3f5c26', '#6d8a3c', .30)
    P = np.stack([r.uniform(x0, x1, k), r.uniform(y0, y1, k), r.uniform(0, h, k)], 1); s = r.integers(0, 5, k); P[s == 0, 2] = h; P[s == 1, 0] = x0; P[s == 2, 0] = x1; P[s == 3, 1] = y0; P[s == 4, 1] = y1; P += r.normal(size=(k, 3)) * .035; a = r.normal(size=(k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(size=(k, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; g = (.05 + .05 * r.random(k))[:, None]
    V = np.stack([P + a * g, P + b * g * .55, P - a * g, P - b * g * .55], 1).reshape(-1, 3); me = bpy.data.meshes.new('hecke'); me.from_pydata(V.tolist(), [], (np.arange(k * 4).reshape(-1, 4)).tolist()); me.materials.append(m); me.update(); return link(bpy.data.objects.new('hecke', me))
def nachbarhaus(x, y, bx, by, stock, dachh, farbton, ton, seed=1, art=0, rz=0.):
    """Wohnhaus im Hintergrund, unzerbrochen und als ein Netz"""
    H = Haus(seed); r = random.Random(seed); m = farbton; h = 2.9; zs = .5; stein = beton('#c3bcae', False); w = farbe('#f3f1ea', .4, 0, .2); nx = max(3, round(bx / 2.5)); ny = max(2, round(by / 3.)); k = dict(dicht=0.); H.fein = 0
    H.quader((-bx / 2 - .04, -.04, 0), (bx / 2 + .04, by + .04, zs), stein)
    for g in range(stock):
        z0 = zs + g * h; z1 = z0 + h; f = lambda a, b, n, t=None: [dict(o, rollo=r.choice((0, 0, .25, .5, 0)), gewaende=stein if art == 1 else None) for o in reihe(a, b, n, 1.05, z0 + .85, z0 + 2.25, nx=2, rahmen=w)]
        V = f(-bx / 2 + .4, bx / 2 - .4, nx)
        if g == 0: V[nx // 2] = of(V[nx // 2]['u0'] - .05, V[nx // 2]['u1'] + .05, z0, z0 + 2.35, 'tuer', 1, blatt=farbe(r.choice(('#5a3d2b', '#2f4a45', '#7a3430')), .4, 0, .3), glasanteil=.3, oberlicht=.25)
        H.geschoss(-bx / 2, bx / 2, 0, by, z0, z1, m, V, f(-bx / 2 + .4, bx / 2 - .4, nx), f(.6, by - .6, ny), f(.6, by - .6, ny), **k); H.quader((-bx / 2 + .36, .36, z1 - .2), (bx / 2 - .36, by - .36, z1), stein)
        n = Netz('innen'); n.box((bx - .8, .02, h), (0, by / 2, z0 + h / 2), farbe('#cfc4ae', .9)); H.teil(n)
    z = zs + stock * h; H.satteldach(-bx / 2, bx / 2, 0, by, z, dachh, .4, ton, m); schornstein(H, bx * .22, by * .62, z + dachh * .55, z + dachh + .9, .55, .55); o = zusammen(H.teile + H.kinder, 'nachbar'); o.location = (x, y, 0); o.rotation_euler = (0, 0, rz); return o

# ---------- alles zusammen ----------
AUTOS = (('#d9dcdf', 'kombi'), ('#7f1d1d', 'klein'), ('#2d4a63', 'limo'), ('#3b3f42', 'suv'), ('#c8a13a', 'klein'), ('#e9e7e1', 'bus'))
def platte(vorplatz=None, frei=((-9.5, 9.5, -.5, 13.),), seed=1, nachbarn=True, autos=((-9.5, -7.6, 0, 1), (7.8, -7.6, 1, 1), (1.5, -10.9, 2, -1)), baeume=None, leute=((-6.5, -3.4, 'geht1', 1.4), (5.6, -4.4, 'steht', .4), (10.5, -13.9, 'geht2', -1.5), (-3.2, -14.1, 'geht1', 1.6)), radstaender=(9.4, -1.9)):
    """Platte mit Straße und Nachbarschaft. frei = Rechtecke (x0, x1, y0, y1), die das Gebäude und sein Hof belegen (kein Gras, kein Baum); vorplatz = Material vor dem Haus.
    autos = (x, y, Nr. in AUTOS, Fahrtrichtung ±1), leute = (x, y, Lage, Drehung)"""
    r = random.Random(seed); bord = beton('#b5afa3', False); weg = platten('#beb8ac', '#857f74', .5, .5, .5, .85); hz = holz('#b98d5c', '#93683c', 0, .4, .25)
    flaeche(PX0 - .5, PX1 + .5, PY0 - .5, PY1 + .5, -1.6, -.10, hz, .06); flaeche(PX0, PX1, -.02, PY1, -.12, -.03, rasen(), .01); flaeche(PX0, PX1, PY0, -15., -.12, -.03, rasen(), .01)
    flaeche(PX0, PX1, -6., -.02, -.12, .0, weg); flaeche(PX0, PX1, -15., -12.5, -.12, .0, weg); flaeche(PX0, PX1, -12.5, -6., -.12, -.06, asphalt())
    if vorplatz: [flaeche(x0, x1, max(y0, -.02), y1, -.12, .002, vorplatz) for x0, x1, y0, y1 in frei]
    n = Netz('borde')
    for y in (-6.08, -12.42):
        x = PX0
        while x < PX1 - .05: n.box((.98, .16, .16), (x + .5, y, -.055), bord, .012); x += 1.
    x = PX0 + 1.; we = farbe('#ece9e0', .7)
    while x < PX1 - 2: n.box((1.9, .12, .006), (x + .95, -9.25, -.057), we); x += 4.
    for x, y in ((-3.5, -8.), (12., -10.6)): n.dreh([(.36, 0), (.36, .012), (.31, .014), (0, .014)], (x, y, -.06), farbe('#3b3d3e', .5, .6), 28)
    for x in (-16., 6., 21.): n.box((.45, .3, .012), (x, -6.36, -.056), farbe('#2b2d2e', .5, .6)); [n.box((.03, .26, .006), (x - .18 + i * .06, -6.36, -.048), farbe('#55595b', .5, .6)) for i in range(7)]
    fest(n); la = laterne_netz(); setort(la)
    for x in (-13.5, 13.5): o = link(bpy.data.objects.new('laterne', la)); o.location = (x, -5.4, 0)
    for x in (-21., 0.2, 21.): o = link(bpy.data.objects.new('laterne', la)); o.location = (x, -13.0, 0); o.rotation_euler = (0, 0, math.pi)
    fest(bank_netz(), (-11.2, -1.1, 0), math.pi * 0); fest(bank_netz(), (4.5, -14.55, 0), 0); fest(eimer_netz(), (-9.9, -1.1, 0)); fest(eimer_netz(), (6.1, -14.5, 0))
    if radstaender:
        x, y = radstaender; n = Netz('buegel'); g = farbe('#8b9296', .35, .8)
        for i in range(4): xx = x + i * .9; n.zug([(xx, y - .4, 0), (xx, y - .4, .72), (xx, y - .3, .82), (xx, y + .3, .82), (xx, y + .4, .72), (xx, y + .4, 0)], .025, g, 8)
        fest(n)
        for i, c in ((0, '#2f6f8f'), (1, '#8c3a2f'), (3, '#4a5a4c')): fest(rad_netz(c), (x + i * .9 + .09, y, 0), math.pi / 2 + r.uniform(-.06, .06))
    for x, y, i, d_ in autos: c, t = AUTOS[i % len(AUTOS)]; kopie(bpy.data.meshes.get(f'A{i}') or umbenannt(auto_netz(c, t, False), f'A{i}'), (x, y, -.06), math.pi / 2 * (1 if d_ > 0 else -1))
    for i, (x, y, l, rz) in enumerate(leute): figuren.mensch(f'p{(i * 3 + seed) % 10}', l, (x, y, .0), rz)
    # Bäume und Gras
    if not bpy.data.materials.get('laub1'): laubmat('laub1', '#4f7428', '#8fae48', .45); laubmat('laub2', '#5f7f2e', '#a5b455', .45); laubmat('laub3', '#3f6630', '#7c9c46', .40); laubmat('halm', '#5f8030', '#9db35a', .35)
    B = [baum_netz(11, 8.2, 6.2, 11000, .20, bpy.data.materials['laub1']), baum_netz(12, 6.8, 5.0, 9000, .18, bpy.data.materials['laub2']), baum_netz(13, 9.6, 5.6, 11000, .20, bpy.data.materials['laub3'], form='schlank')]
    baeume = baeume if baeume is not None else ((-17.5, -3.2, 0, 1.), (17.5, -3.4, 1, 1.05), (-13.5, 6., 1, 1.), (14.2, 9., 0, .95), (-15., 16., 2, 1.), (16., 18., 2, 1.05), (-7., 19.5, 0, .9), (4., 21., 1, 1.1), (-24., -17.3, 1, .9), (-9.5, -17.4, 1, .75), (14.5, -17.3, 0, .72), (27., -17., 1, .9), (0., 33., 0, 1.1), (-12., 38., 2, 1.1), (13., 36., 1, 1.2), (24., 30., 0, 1.))
    for x, y, i, s_ in baeume: kopie(B[i], (x, y, -.03), r.random() * TAU, s_);
    h_ = bpy.data.materials['halm']; Q = [buschel_netz(i, 14, .17, h_) for i in range(3)]; G = [[], [], []]; belegt = list(frei) + [(-19.5, 19.5, 24., 32.)] * 0
    for y0, y1, dichte in ((PY0, -15.02, 9.), (.0, 17., 7.), (17., PY1, 3.)):
        for _ in range(int((PX1 - PX0) * (y1 - y0) * dichte)):
            x, y = r.uniform(PX0 + .1, PX1 - .1), r.uniform(y0 + .06, y1 - .06)
            if any(a - .05 < x < b + .05 and c - .05 < y < d_ + .05 for a, b, c, d_ in belegt): continue
            G[r.randrange(3)].append((x, y, -.03, r.random() * TAU, r.uniform(.7, 1.35)))
    [streuen(f'gras{i}', Q[i], G[i]) for i in range(3)]
    if nachbarn:
        T1, T2 = ziegelton('#97573f'), ziegelton('#6a554c', .22)
        for i, a in enumerate(((-22.5, 1.5, 10.5, 9., 2, 4.0, putz('#d9b98a'), T1), (23., 1., 11., 9., 3, 3.6, putz('#b9c3b2'), T2), (-20., 23., 11., 9., 3, 4.2, klinker('#9c5a42', '#7d4433'), T2), (-3., 25., 12., 9., 2, 4.6, putz('#e2d7c0'), T1), (14., 24., 10., 9., 3, 4., putz('#c98f74'), T1), (28.5, 17., 9., 9., 2, 4., putz('#cfd3cf'), T2))): nachbarhaus(*a, seed=i + 3, art=i % 2)
def umbenannt(me, n): me.name = n; return me
def licht_und_himmel(hoehe=42., richtung=-33., sonne=4.9, fuell=.68):
    """warme Morgensonne von vorn links, weicher heller Hintergrund, Spiegelungen aus einem Himmelsbild"""
    nt, bg = world('park', fuell, 2.4); N, L = nt.nodes, nt.links; hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .38; q = bg.inputs[0].links[0].from_socket; L.new(q, hs.inputs['Color']); mi_ = N.new('ShaderNodeVectorMath'); mi_.operation = 'MINIMUM'; mi_.inputs[1].default_value = (1.6, 1.6, 1.6); L.new(hs.outputs[0], mi_.inputs[0]); L.new(mi_.outputs[0], bg.inputs[0]); lp = N.new('ShaderNodeLightPath'); b2 = N.new('ShaderNodeBackground'); b2.inputs[1].default_value = 1.55; tc = N.new('ShaderNodeTexCoord'); s = xyz(nt, tc.outputs['Window']); L.new(_misch(nt, _bereich(nt, s[1], .55, 1.), '#f3eee4', '#cfdfe8'), b2.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(bg.outputs[0], mx.inputs[1]); L.new(b2.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], next(n for n in N if n.type == 'OUTPUT_WORLD').inputs[0])
    l = bpy.data.lights.new('sonne', 'SUN'); l.energy = sonne; l.angle = math.radians(1.1); l.color = (1., .87, .70); o = link(bpy.data.objects.new('sonne', l)); a, e = math.radians(richtung), math.radians(hoehe); o.rotation_euler = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); return o
def innenlicht(H, t, aus=1., dauer=.4, rest=0.):
    """Innenlampen im Einsturz: zweimal kurz flackern, dann ab `aus` über `dauer` Sekunden weich verlöschen; rest = Anteil, der glimmt. Nur von t abhängig."""
    f = 1 - .55 * math.exp(-((t - aus + .18) / .03) ** 2) - .4 * math.exp(-((t - aus + .06) / .025) ** 2); q = max(0., min(1., (t - aus) / dauer)); f *= 1 + (rest - 1) * q * q * (3 - 2 * q)
    for l in H.lampen:
        if 'w0' not in l: l['w0'] = l.data.energy
        l.data.energy = l['w0'] * f
def kamera(ziel=(0, 4., 4.6), azimut=-28., hoehe=24., weite=24., abstand=110., fokus=None, blende=.05):
    """Teleobjektiv schräg von oben. azimut = Grad von der Straßenachse (negativ: von links), weite = sichtbare Bildbreite in m am Ziel"""
    a, e = math.radians(azimut), math.radians(hoehe); z = Vector(ziel); p = z + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * abstand; lens = 36 * abstand / (weite * 16 / 9); c = camera(lens, blende * lens / 92); c.data.clip_end = 600; look(c, p, z, 0., fokus if fokus is not None else (z.x, 0., z.z)); return c
__all__ = [n for n in globals() if not n.startswith('__')]
