"""Die ganze Miniaturstadt: sechs Gebäude aus g_*.py an festen Plätzen, dazu Straßennetz, Gehwege, Rasen, Bäume, Nachbarhäuser.
Raster: Spalten im Abstand PX, Reihen im Abstand PY. Jede Zelle hat ihr eigenes Koordinatensystem (Vorderseite y = 0, Straße y −12,5 … −6, wie in den Einzelbildern) und hängt an einem leeren Objekt.
Die gespeicherten Einstürze (pc-out/ohnesteuern/lagen_*.npz, verkleinert in daten/, siehe vorrat.py) laufen unverändert weiter.
    S = Stadt()                     alles bauen (S = Stadt(('theater', 'schule')) nur einzelne Gebäude)
    S.stelle('theater', tau, cam)   Gebäude in die Lage tau Sekunden nach Beginn seines Einsturzes bringen (tau ≤ 0: heil); jedes Bild einzeln, auch rückwärts
    S.w('theater', (x, y, z))       Zellkoordinaten → Stadtkoordinaten"""
import sys, os, time, importlib, hashlib
from umfeld import *
import umfeld as U, vorrat
from vorrat import abdruck
HIER = os.path.dirname(os.path.abspath(__file__)); LAGER = os.path.join(HIER, '..', '..', 'pc-out', 'ohnesteuern')
PX, PY = 36., 32.
PLATZ = dict(theater=(0, 0), feuerwehr=(0, 1), krankenhaus=(0, 2), schule=(1, 2), polizei=(1, 1), rathaus=(1, 0))      # (Spalte, Reihe), Reihe 0 vorn; Reihenfolge = Weg der Kamera: links nach hinten, rechts wieder nach vorn
REIHEN = 3
XA, XB, YA, YB = -19.5, PX + 19.5, -36., 2 * PY + 40.       # Rand der Platte
KASSE = (18., -25.5)                                         # Mitte des Platzes der Staatskasse, genau in der Achse der Querstraße
LOCH = (14.7, 21.3, 2 * PY - 12.5, 2 * PY - 6.)       # Kreuzung hinten vor Krankenhaus und Schule: Hier bricht die Fahrbahn weg (strasse.py)
PLATZ_X, PLATZ_Y = (7.5, 28.5), (-33.5, -15.)               # gepflasterter Platz davor
QA, QB = 14.7, 21.3                                          # Fahrbahn der Querstraße
WA, WB = 13.2, 22.8                                          # Außenkanten ihrer Gehwege
SEG = ((XA, QA), (QB, XB))                                   # Gehwege links und rechts der Querstraße
def zelle(name): c, r = PLATZ[name]; return Vector((c * PX, r * PY, 0))

class StaubS(Staub):
    """wie Staub, setzt aber nur, was sich ändert (sonst prüft Blender in jedem Bild über tausend unsichtbare Flächen neu)"""
    def pose(s, f, cam):
        for o, f0, p, v, r, ro, dau in s.P:
            u = (f - f0) / s.fps; k = u / dau; aus = u < 0 or k >= 1
            if o.hide_render != aus: o.hide_render = aus
            if aus: continue
            q = 1 - math.exp(-1.9 * u); o.location = p + v * q + Vector((0, 0, .2 + 1.7 * q)); g = r * (.55 + 1.9 * q); o.scale = (g, g, g); o.color = (1, 1, 1, s.kraft * ss(0, .12, u) * (1 - ss(.25, 1, k))); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = cam.rotation_quaternion @ Euler((0, 0, ro + .25 * u)).to_quaternion()
class Stadt:
    def __init__(s, namen=tuple(PLATZ), nachbarn=True, gras=True, loch=False):
        s.loch = loch
        s.G, s.H, s.X, s.E, s.st, s.kr, s.obj, s.tau, s.leute = {}, {}, {}, {}, {}, {}, {}, {}, {}; t0 = time.time(); s.frei = []
        for g in namen: s._haus(g); print(g, len(s.H[g].teile), 'Stücke', round(time.time() - t0, 1), 's', flush=True)
        s._boden(nachbarn, gras); print('Stadt', len(bpy.data.objects), 'Objekte', round(time.time() - t0, 1), 's', flush=True)
    def w(s, g, p): return zelle(g) + Vector(p)
    # ---------- ein Gebäude samt Vorplatz ----------
    def _haus(s, g):
        vorher = set(bpy.data.objects); mod = 'g_' + g; G = importlib.import_module(mod); c, r = PLATZ[g]; lo, hi = (XA, WA) if c == 0 else (WB - PX, XB - PX)
        G.platte = lambda *a, **k: s._zelle(g, lo, hi, *a, **k); H = G.bauen(); X = None
        if g != 'krankenhaus':
            X = vorrat.haus(mod)
            if X is None: raise SystemExit(f'Einsturz von {g} fehlt: auf dem PC erst python rechnen.py {g}, dann python vorrat.py packen')
            for i in {'feuerwehr': (983,)}.get(g, ()):      # Klimagerät, das zehn Meter weit hinter die Rettungswache fliegt: verschwindet, sobald es hinter dem Haus unten ist
                k = int(np.argmax((X[:, i, 1] > 10.5) & (X[:, i, 2] < 3.))); X[k:, i, 2] = -80. if k else X[k:, i, 2]
            if g == 'rathaus':      # die Papierblätter enden in der Rechnung nach 4,8 s in der Luft: hier sinken sie weiter bis auf den Boden
                u = np.arange(len(X) - 239) / 50
                for i, o in enumerate(H.teile):
                    if o['g'] == 'frei' and X[239, i, 2] > .1: z = float(X[239, i, 2]); b = max(0., 2 * (z - 3.96) / 12.96); X[239:, i, 2] = np.maximum(.03, z - 1.1 * u - b / 2 * u * u); X[239:, i, 0] += .3 * np.sin(4 * u + i) * np.minimum(1, u)
            if g == 'theater':      # 60 eingeschobene Bilder: Die umgefallene Fassade kommt zur Ruhe, während der Saal noch steht (sonst hingen ihre Trümmer im Halt in der Luft)
                n = np.arange(len(X) + 60); m = len(X) - 1; fas = np.linalg.norm(X[100, :, :3] - X[0, :, :3], axis=1) > .05; X = np.where(fas[None, :, None], X[np.clip(np.maximum(np.minimum(n, 182), n - 60), 0, m)], X[np.clip(np.maximum(np.minimum(n, 122), n - 60), 0, m)])
            X[X[:, :, 2] < -2., :3] = (0., 6., -.95)      # ausgeblendete Stücke stecken unsichtbar in der Holzplatte statt darunter zu schweben
            bpy.context.view_layer.update(); ab = max(np.linalg.norm(np.array(o['heim'][:]) - X[0, i, :3]) for i, o in enumerate(H.teile)); assert X.shape[1] == len(H.teile) and ab < .05, f'{g}: Lagen passen nicht ({ab:.3f} m)'
        G.umfeld(); s.st[g] = StaubS(H, X, **getattr(G, 'STAUB', {})) if X is not None else None; s.kr[g] = Kruemel(H, X, **getattr(G, 'KRUEMEL', {})) if X is not None else None
        E = bpy.data.objects.new('zelle_' + g, None); link(E); E.location = zelle(g); neu = [o for o in bpy.data.objects if o not in vorher and o is not E]; s.leute[g] = [o for o in neu if o.name.startswith('mensch') and o.location.y > -12]
        for o in neu:
            if o.parent is None: o.parent = E
        for o in neu: o.name = f'{g[:4]}:{o.name}'       # sonst greifen Gebäude, die nach Namen suchen, in fremde Zellen
        s.G[g], s.H[g], s.X[g], s.E[g], s.obj[g], s.tau[g] = G, H, X, E, neu, None
    def _zelle(s, g_, lo, hi, vorplatz=None, frei=((-9.5, 9.5, -.5, 13.),), seed=1, nachbarn=True, autos=((-9.5, -7.6, 0, 1), (7.8, -7.6, 1, 1), (1.5, -10.9, 2, -1)), baeume=None, leute=((-6.5, -3.4, 'geht1', 1.4), (5.6, -4.4, 'steht', .4), (10.5, -13.9, 'geht2', -1.5), (-3.2, -14.1, 'geht1', 1.6)), radstaender=(9.4, -1.9)):
        """wie umfeld.platte(), aber nur das, was zu einer Zelle gehört (gleiche Lagen, damit die Trümmer weiter an denselben Hindernissen liegen bleiben)"""
        r = random.Random(seed); c, row = PLATZ[g_]; dx, dy = c * PX, row * PY
        if vorplatz:
            for x0, x1, y0, y1 in frei: flaeche(max(x0, lo), min(x1, hi), max(y0, -.02), y1, -.12, .002, vorplatz)
        s.frei += [(max(x0, lo) + dx, min(x1, hi) + dx, y0 + dy, y1 + dy) for x0, x1, y0, y1 in frei]
        n = Netz('borde'); we = farbe('#ece9e0', .7); q0, q1 = (lo, QA - 1.2) if c == 0 else (QB - PX + 1.2, hi)
        x = -33. + 4 * math.ceil((q0 + 33.) / 4)
        while x + 1.9 < q1: n.box((1.9, .12, .006), (x + .95, -9.25, -.057), we); x += 4.
        for x, y in ((-3.5, -8.), (12., -10.6)): n.dreh([(.36, 0), (.36, .012), (.31, .014), (0, .014)], (x, y, -.06), farbe('#3b3d3e', .5, .6), 28)
        for x in (-16., 6.):
            if lo < x < hi: n.box((.45, .3, .012), (x, -6.36, -.056), farbe('#2b2d2e', .5, .6)); [n.box((.03, .26, .006), (x - .18 + i * .06, -6.36, -.048), farbe('#55595b', .5, .6)) for i in range(7)]
        fest(n); la = s._laterne()
        for x in (-13.5, 13.5):
            if lo < x < hi - (.6 if c == 0 else 0): o = link(bpy.data.objects.new('laterne', la)); o.location = (x, -5.4, 0)
        for x in (0.2,): o = link(bpy.data.objects.new('laterne', la)); o.location = (x, -13.0, 0); o.rotation_euler = (0, 0, math.pi)
        if lo < -11.2 - 1: fest(bank_netz(), (-11.2, -1.1, 0), 0); fest(eimer_netz(), (-9.9, -1.1, 0))
        fest(bank_netz(), (4.5, -14.55, 0), 0); fest(eimer_netz(), (6.1, -14.5, 0))
        if radstaender:
            x, y = radstaender; n = Netz('buegel'); g = farbe('#8b9296', .35, .8)
            for i in range(4): xx = x + i * .9; n.zug([(xx, y - .4, 0), (xx, y - .4, .72), (xx, y - .3, .82), (xx, y + .3, .82), (xx, y + .4, .72), (xx, y + .4, 0)], .025, g, 8)
            fest(n)
            for i, c_ in ((0, '#2f6f8f'), (1, '#8c3a2f'), (3, '#4a5a4c')): fest(rad_netz(c_), (x + i * .9 + .09, y, 0), math.pi / 2 + r.uniform(-.06, .06))
        for x, y, i, d_ in autos: k, t = AUTOS[i % len(AUTOS)]; kopie(bpy.data.meshes.get(f'A{i}') or umbenannt(auto_netz(k, t, False), f'A{i}'), (x, y, -.06), math.pi / 2 * (1 if d_ > 0 else -1), name='auto')
        for i, (x, y, l, rz) in enumerate(leute): figuren.mensch(f'p{(i * 3 + seed) % 10}', l, (x, y, .0), rz)
        B = s._baeume(); vor = lambda x, y: lo + 1.2 < x < hi - 1.6 and (-5. < y < 12.5 or y < -15.)
        for x, y, i, s_ in (baeume if baeume is not None else ((-17.5, -3.2, 0, 1.), (17.5, -3.4, 1, 1.05), (-13.5, 6., 1, 1.), (14.2, 9., 0, .95), (-9.5, -17.4, 1, .75), (14.5, -17.3, 0, .72))):
            if vor(x, y): kopie(B[i], (x, y, -.03), r.random() * TAU, s_, name='baum')
    def _laterne(s):
        la = bpy.data.meshes.get('LATERNE')
        if not la: la = laterne_netz(); setort(la); la.name = 'LATERNE'; la.use_fake_user = True
        return la
    def _baeume(s):
        if not bpy.data.materials.get('laub1'): laubmat('laub1', '#4f7428', '#8fae48', .45); laubmat('laub2', '#5f7f2e', '#a5b455', .45); laubmat('laub3', '#3f6630', '#7c9c46', .40); laubmat('halm', '#5f8030', '#9db35a', .35)
        if not hasattr(s, 'B'): s.B = [baum_netz(11, 8.2, 6.2, 11000, .20, bpy.data.materials['laub1']), baum_netz(12, 6.8, 5.0, 9000, .18, bpy.data.materials['laub2']), baum_netz(13, 9.6, 5.6, 11000, .20, bpy.data.materials['laub3'], form='schlank')]
        return s.B
    # ---------- Boden, Straßennetz, Grün, Nachbarn ----------
    def _boden(s, nachbarn, gras):
        r = random.Random(4); bord = beton('#b5afa3', False); weg = platten('#beb8ac', '#857f74', .5, .5, .5, .85); hz = holz('#b98d5c', '#93683c', 0, .4, .25); asp = asphalt(); ras = rasen(); we = farbe('#ece9e0', .7)
        lx0, lx1, ly0, ly1 = LOCH
        if s.loch:      # Platte mit ausgespartem Schacht (Boden bei −1,75, Wände baut strasse.py)
            flaeche(XA - .6, XB + .6, YA - .6, YB + .6, -1.8, -1.75, hz); [flaeche(*q, -1.75, -.121, hz) for q in ((XA - .6, XB + .6, YA - .6, ly0), (XA - .6, XB + .6, ly1, YB + .6), (XA - .6, lx0, ly0, ly1), (lx1, XB + .6, ly0, ly1))]
        else: flaeche(XA - .6, XB + .6, YA - .6, YB + .6, -1.8, -.10, hz, .06); flaeche(lx0, lx1, ly0, ly1, -.12, -.06, asp)
        flaeche(QA, QB, -12.5, ly0, -.12, -.06, asp); flaeche(QA, QB, ly1, YB, -.12, -.06, asp); n = Netz('borde')
        def bx(x0, x1, y): x = x0; k = max(1, round((x1 - x0) / 1.)); d = (x1 - x0) / k; [n.box((d - .02, .16, .16), (x0 + (i + .5) * d, y, -.055), bord, .012) for i in range(k)]
        def by(x, y0, y1): k = max(1, round((y1 - y0) / 1.)); d = (y1 - y0) / k; [n.box((.16, d - .02, .16), (x, y0 + (i + .5) * d, -.055), bord, .012) for i in range(k)]
        ylaufs = []
        for k in range(REIHEN):
            y = k * PY; hin = (y + PY - 15.) if k < REIHEN - 1 else YB
            for a, b in SEG:
                flaeche(a, b, y - 12.5, y - 6., -.12, -.06, asp); flaeche(a, b, y - 6., y - .02, -.12, 0., weg); bx(a, b, y - 6.08)
                if k: flaeche(a, b, y - 15., y - 12.5, -.12, 0., weg); bx(a, b, y - 12.42)
            for a, b in ((XA, WA), (WB, XB)): flaeche(a, b, y - .02, hin, -.12, -.03, ras, .01)
            for a, b in ((WA, QA), (QB, WB)): flaeche(a, b, y - .02, hin, -.12, 0., weg)
            ylaufs.append((y - 6., y + PY - 12.5 if k < REIHEN - 1 else YB))
        # vorn: durchgehender Gehweg, Platz der Staatskasse, Rasen ringsum
        flaeche(XA, XB, -15., -12.5, -.12, 0., weg); bx(XA, XB, -12.42); (px0, px1), (py0, py1) = PLATZ_X, PLATZ_Y; flaeche(px0, px1, py0, py1, -.12, .002, platten('#cdbf9f', '#8f8267', .30, .30, .5, .85, .010, .2))
        for a, b, c, d in ((XA, px0, YA, -15.), (px1, XB, YA, -15.), (px0, px1, YA, py0)): flaeche(a, b, c, d, -.12, -.03, ras, .01)
        for a, b in ylaufs: by(QA + .08, a, b); by(QB - .08, a, b)
        # Mittelstriche der Querstraße, Haltelinien und Zebrastreifen an den Kreuzungen
        xm = (QA + QB) / 2
        for a, b in ylaufs:
            y = a + 4.2
            while y + 1.9 < b - 4.2: n.box((.12, 1.9, .006), (xm, y + .95, -.057), we); y += 4.
        for k in range(REIHEN):
            y = k * PY
            for q, ya in ((1, y - 5.2), (-1, y - 13.3)): (k or q > 0) and [n.box((.45, 2.4, .006), (QA + .75 + i * .85, ya + q * 1.2, -.0565), we) for i in range(7)]
            for xa in (QA - 1.9, QB + 1.9): [n.box((2.4, .45, .006), (xa, y - 11.8 + i * .85, -.0565), we) for i in range(7)]
        fest(n); la = s._laterne(); B = s._baeume()
        for k in range(REIHEN): o = link(bpy.data.objects.new('laterne', la)); o.location = (WA + .5, k * PY + 6.5, 0); o.rotation_euler = (0, 0, math.pi / 2); o = link(bpy.data.objects.new('laterne', la)); o.location = (WB - .5, k * PY + 12., 0); o.rotation_euler = (0, 0, -math.pi / 2)
        # Bäume auf dem Streifen zwischen den Reihen und am Rand
        W = [(-15.5, 15.6, 1, .72), (-6., 15.2, 0, .70), (4., 15.8, 1, .78), (25.5, 15.3, 2, .62), (32.5, 15.8, 1, .74), (41.5, 15.2, 0, .7), (51.5, 15.6, 1, .76)]
        for k in range(REIHEN - 1): [kopie(B[i], (x + r.uniform(-.8, .8), y + k * PY, -.03), r.random() * TAU, q, name='baum') for x, y, i, q in W if not (k == 1 and x < 13)]          # frei: Blick auf Müllwagen und Loch
        y = (REIHEN - 1) * PY
        for x, yy, i, q in ((-14., 15., 2, 1.), (-3., 17., 0, .9), (8., 15.5, 1, 1.), (27., 15., 0, 1.), (38., 17.5, 2, 1.), (50., 15., 1, 1.05), (-17., 27., 1, 1.1), (11., 30., 0, 1.1), (26., 31., 2, 1.), (52., 29., 0, 1.1)): kopie(B[i], (x, y + yy, -.03), r.random() * TAU, q, name='baum')
        if gras:
            import park; h_ = bpy.data.materials['halm']; Q = [buschel_netz(i, 14, .17, h_) for i in range(3)]; GR = [[], [], []]
            F = [(XA, px0, YA, -15., 6.), (px1, XB, YA, -15., 6.), (px0, px1, YA, py0, 6.)] + [(a, b, k * PY, k * PY + (17. if k < REIHEN - 1 else 26.), 5.) for k in range(REIHEN) for a, b in ((XA, WA), (WB, XB))]
            for a, b, c, d, dichte in F:
                for _ in range(int((b - a) * (d - c) * dichte)):
                    x, y_ = r.uniform(a + .1, b - .1), r.uniform(c + .06, d - .06)
                    if not any(q0 - .05 < x < q1 + .05 and q2 - .05 < y_ < q3 + .05 for q0, q1, q2, q3 in s.frei) and not park.belegt(x, y_): GR[r.randrange(3)].append((x, y_, -.03, r.random() * TAU, r.uniform(.7, 1.35)))
            [streuen(f'gras{i}', Q[i], GR[i]) for i in range(3)]
        if nachbarn:
            T1, T2 = ziegelton('#97573f'), ziegelton('#6a554c', .22)
            for i, a in enumerate(((-10., 22., 11., 9., 3, 4.2, klinker('#9c5a42', '#7d4433'), T2), (4., 21., 10.5, 9., 2, 4.4, putz('#e2d7c0'), T1), (30., 21., 11., 9., 3, 4., putz('#b9c3b2'), T2), (45., 22., 11., 9., 2, 4.4, putz('#c98f74'), T1))): nachbarhaus(a[0], a[1] + (REIHEN - 1) * PY, *a[2:], seed=i + 3, art=i % 2)
    # ---------- Bewegung ----------
    def giessen(s):
        """erst aufrufen, wenn alle Bausteine stehen: fasst die Stücke jedes Hauses zu wenigen Netzen zusammen (guss.py). Danach gibt es S.H[g].teile nicht mehr"""
        from guss import Guss
        s.guss = {g: Guss(s.H[g], s.E[g]) for g in s.G if s.X[g] is not None}; print('Guss (Stücke zusammengefasst, einzeln geblieben, Eckpunkte):', {g: q.zahl for g, q in s.guss.items()}, flush=True)
    def _lage(s, g, tau):
        if hasattr(s, 'guss'): s.guss[g].stelle(s.X[g], tau * 50)
        else: stellen(s.H[g], s.X[g], tau * 50)
    def pose(s, t, cam):
        """ganze Stadt zur Videozeit t (zeit.py): Einstürze samt Halt, Zeitlupe und Rückwärtslauf; Staub und Krümel laufen in Videozeit weiter, auch wenn der Einsturz gerade hält"""
        import zeit
        for g in s.G:
            if s.X[g] is None: continue
            k = zeit.KARTE[g]; tau = k(t); H = s.H[g]
            if s.tau[g] != tau:
                s.tau[g] = tau; s._lage(g, tau); G = s.G[g]; innenlicht(H, tau, getattr(G, 'LICHT_AUS', 1.) + 1.2 * (g == 'theater'), getattr(G, 'LICHT_DAUER', .4), getattr(G, 'LICHT_REST', 0.))
            if s.leute[g]: [setattr(o, 'hide_render', True) for o in s.leute[g]]; s.leute[g] = []          # vor Häusern, die einstürzen, steht niemand; die Leute in Bewegung baut verkehr.py
            K, D = s.kr[g], s.st[g]
            if not hasattr(K, 'geb'): K.geb = np.array([k.geburt(q) for q in K.t0]); K.alt = K.t0; D.geb = [k.geburt(q[1] / 50) for q in D.P]
            if k.rueckwaerts(t): K.t0 = K.alt; K.pose(tau * 50); D.pose(-1e3, cam)          # rückwärts: Krümel fliegen auf ihren Bahnen zurück, kein Staub
            else:
                K.t0 = K.geb; K.pose(t * 50); P = D.P; D.P = [(o, b * 50, *r_) for (o, _, *r_), b in zip(P, D.geb)]; D.pose(t * 50, cam); D.P = P
    def stelle(s, g, tau, cam):
        """tau = Sekunden nach Beginn des Einsturzes; ändert nur etwas, wenn sich tau geändert hat"""
        if s.X[g] is None or s.tau[g] == tau: return
        s.tau[g] = tau; f = max(0., tau) * 50; s._lage(g, max(0., tau)); s.st[g].pose(f if tau > 0 else -1e3, cam); s.kr[g].pose(f); G = s.G[g]
        innenlicht(s.H[g], tau, getattr(G, 'LICHT_AUS', 1.) + 1.2 * (g == 'theater'), getattr(G, 'LICHT_DAUER', .4), getattr(G, 'LICHT_REST', 0.)); [setattr(o, 'hide_render', tau > 0) for o in s.leute[g]]

def blick(cam, ziel, azimut=-30., hoehe=23., weite=24., abstand=110., fokus=None, blende=.05, roll=0.):
    """Kamera stellen: wie umfeld.kamera(), aber für jedes Bild neu (keine neue Kamera). kleiner Abstand = Weitwinkel mit starker Perspektive"""
    a, e = math.radians(azimut), math.radians(hoehe); z = Vector(ziel); p = z + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * abstand; lens = 36 * abstand / (weite * 16 / 9); cam.data.lens = lens; cam.data.dof.aperture_fstop = blende * lens / 92 * 110 / 110; look(cam, p, z, roll, fokus if fokus is not None else (z.x, z.y, z.z)); return p

if __name__ == '__main__':
    # python stadt.py <ordner> <breite> <strahlen> [gebäude,…|alle] <blick> …   blick = name:x,y,z,azimut,hoehe,weite,abstand[,tau]  (Stadtkoordinaten, tau für alle Gebäude)
    from zeig import Sperre
    out, w, spp = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); wer = tuple(PLATZ) if sys.argv[4] == 'alle' else tuple(sys.argv[4].split(',')); os.makedirs(out, exist_ok=True)
    with Sperre('bau', 2): S = reset(w, round(w * 16 / 9), spp, 50); c = S.cycles; c.denoising_prefilter = 'FAST'; c.transparent_max_bounces = 48; c.max_bounces = 7; c.adaptive_threshold = .03; c.sample_clamp_indirect = 4; ST = Stadt(wer); licht_und_himmel(); cam = kamera(blende=.05)
    with Sperre('gpu'):
        for v in sys.argv[5:]:
            n, a = v.split(':'); a = [float(q) for q in a.split(',')]; blick(cam, a[:3], *a[3:7], blende=.05 if a[6] > 60 else .4); [ST.stelle(g, a[7] if len(a) > 7 else 0., cam) for g in wer]; bpy.context.view_layer.update(); p = os.path.join(out, n + '.png'); print(p, round(render(p), 1), 's', flush=True)
