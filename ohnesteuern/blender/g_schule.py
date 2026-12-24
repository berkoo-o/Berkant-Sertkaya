"""Grundschule: zwei Geschosse Klinker über einem Sockel, helles Gesims, Satteldach mit Uhrgiebel, Klassenzimmer mit Tischen, Tafeln und Regalen.
Einsturz: Die Schule knickt in der Mitte ein wie ein Lineal, die Klassenzimmer liegen offen, der rechte Flügel bleibt zuletzt stehen."""
from umfeld import *
X0, X1, Y0, Y1 = -8.4, 8.4, 0., 9.6; ZS, GH = .55, 3.35; D_ = .36; ZD = ZS + 2 * GH
KL = lambda: klinker('#b0634a', '#8f4a36', '#c6b9a4'); HELL = lambda: beton('#d9d0bd', False)
def bauen():
    H = Haus(3); kl, hell = KL(), HELL(); rahm = farbe('#f4f1e8', .4, 0, .2); par = platten('#c59a64', '#8d6a3f', .9, .11, .37, .35, .004, .22); r = random.Random(4); putzi = farbe('#efe7d2', .85); F = {}
    # Sockel und Eingangstreppe
    H.quader((X0 - .06, Y0 - .06, 0), (X1 + .06, Y1 + .06, ZS), beton('#a9a294'), bruchbeton(), 46, None, 'decke')
    for i in range(3): H.quader((-1.7 - .0, -.30 * (3 - i) - .06, 0), (1.7, -.30 * (2 - i) - .06, ZS * (i + 1) / 3 - .0), hell, bruchbeton(), 3, None, 'decke')
    for g in range(2):
        z0 = ZS + g * GH; z1 = z0 + GH - .24; f = lambda a, b, n: [dict(o, rollo=r.choice((0, 0, 0, .3, .45)), stoff=r.choice(('#e9e2d2', '#d8b45a', '#b9cdbd'))) for o in reihe(a, b, n, 1.42, z0 + .85, z0 + 2.62, nx=3, nz=2, kaempfer=.70, rahmen=rahm, bankmat=hell, gewaende=hell)]
        V = f(X0 + .5, -1.9, 3) + ([of(-1.15, 1.15, z0, z0 + 2.75, 'tuer', 2, blatt=farbe('#2f5b57', .35, 0, .5), glasanteil=.62, oberlicht=.42, rahmen=rahm)] if g == 0 else [of(-1.05, 1.05, z0 + .55, z0 + 2.62, nx=3, nz=2, kaempfer=.7, rahmen=rahm, bankmat=hell, gewaende=hell)]) + f(1.9, X1 - .5, 3)
        F[g] = H.geschoss(X0, X1, Y0, Y1, z0, z1, kl, V, f(X0 + .5, X1 - .5, 7), f(Y0 + .7, Y1 - .7, 2), f(Y0 + .7, Y1 - .7, 2), innen=putzi)
        H.decke(X0, X1, Y0, Y1, z1, z1 + .24, par, rand=hell)
        for q in (-2.0, 2.0): H.trennwand('y', Y0 + D_, Y1 - D_, q, z0, z1, putzi, (6.4,))
        H.trennwand('x', X0 + D_, -2.07, 6.0, z0, z1, putzi, (-3.,)); H.trennwand('x', 2.07, X1 - D_, 6.0, z0, z1, putzi, (3.,))
        # Klassenzimmer links und rechts: Tische in Reihen, Tafel, Regale, Lampen
        for sg in (-1, 1):
            for i in range(3):
                for j in range(2):
                    x, y = sg * (3.5 + i * 1.65), 1.35 + j * 1.75; tisch(H, x, y, z0, 1.2, .5, .68, holz('#d8b27a', '#b98d55')); [stuhl(H, x + q * .3, y + .52, z0, 0, r.choice(('#3f7f9f', '#d06a3a', '#6f9f4a', '#e0b23c'))) for q in (-1, 1)]
            regal(H, sg * 4.2, 5.72, z0, 1.6, .32, 1.5, 0., seed=g * 3 + sg + 5, voll=.8); regal(H, sg * 6.6, 5.72, z0, 1.6, .32, 1.1, 0., seed=g * 3 + sg + 9, voll=.7)
            n = Netz('tafel'); n.box((.05, 2.6, 1.2), (sg * 7.98, 3.2, z0 + 1.55), farbe('#2f5a48', .6), .01); n.box((.03, 2.72, 1.32), (sg * 8.005, 3.2, z0 + 1.55), holz('#c9a06b', '#a87c48', 1), .01); n.box((.10, 2.6, .03), (sg * 7.93, 3.2, z0 + .93), holz('#c9a06b', '#a87c48', 1)); H.teil(n, 'moebel', 30)
            for x in (3.6, 6.4): deckenleuchte(H, sg * x, 3., z1, 1.3)
            H.lampe(sg * 5., 3.2, z1 - .12, 4.6, 3.4, 55)
        # Flur mit Garderobe
        n = Netz('garderobe'); n.box((.04, 3.2, .16), (-1.88, 3., z0 + 1.35), holz('#c9a06b', '#a87c48', 1), .01)
        for i, c in enumerate(('#c8503c', '#3f7f9f', '#e0b23c', '#6f9f4a', '#8a5a9a', '#d98a4a')): n.box((.16, .28, .55), (-1.78, 1.7 + i * .5, z0 + 1.05), farbe(c, .9), .05)
        H.teil(n, 'moebel', 12); H.lampe(0, 3., z1 - .12, 2.4, 4., 40)
    # Gesimse, Lisenen, Schrift, Uhrgiebel
    H.gesims(F[0][0], X0 - .06, X1 + .06, ZS + GH - .30, hell); H.gesims(F[1][0], X0 - .10, X1 + .10, ZD - .30, hell, ((.04, .07), (.10, .10), (.17, .09))); H.gesims(F[1][1], X0 - .10, X1 + .10, ZD - .30, hell, ((.04, .07), (.10, .10), (.17, .09)))
    n = Netz('schriftband'); F[0][0].kiste(n, -2.75, 2.75, .115, .16, ZS + GH - .33, ZS + GH + .27, hell, .012); H.teil(n, 'gesims', 90); H.buchstaben(F[0][0], 'GRUNDSCHULE', 0, ZS + GH - .03, .40, farbe('#2b3a3c', .35, .3), .05, t=.162)
    H.satteldach(X0, X1, Y0, Y1, ZD, 3.5, .5, ziegelton('#9a5640'), kl)
    # Zwerchgiebel in der Mitte mit Uhr
    H.wand('x', -2.1, 2.1, Y0 + D_ / 2, ZD, ZD + 1.5, kl, [], D_, -1, innen=putzi, gruppe='giebel'); H.konvex(bm_konvex([(x, y, z) for y in (Y0 + .001, Y0 + D_) for x, z in ((-2.1, ZD + 1.5), (2.1, ZD + 1.5), (0, ZD + 3.15))]), kl, None, 5, None, 'giebel'); n = Netz('uhr'); G = Flaeche('x', Y0, -1); zu = ZD + 1.55
    n.zyl((0, -.01, zu), (0, -.07, zu), .74, hell, 48); n.zyl((0, -.07, zu), (0, -.085, zu), .66, farbe('#fbf8ef', .4), 48); sw = farbe('#23272a', .4)
    for i in range(12): a = i * TAU / 12; n.box((.035 if i % 3 else .06, .012, .10 if i % 3 else .15), (.55 * math.sin(a), -.09, zu + .55 * math.cos(a)), sw, 0, (0, a, 0))
    for a, l, b in ((TAU * 7.95 / 12, .36, .055), (TAU * 57 / 60, .52, .038)): n.box((b, .014, l), (l * .42 * math.sin(a), -.10, zu + l * .42 * math.cos(a)), sw, 0, (0, a, 0))
    n.zyl((0, -.09, zu), (0, -.115, zu), .05, farbe('#e01e2b', .4), 16); H.teil(n, 'uhr', 60)
    for sg in (-1, 1): V = Vector((-sg * 2.1, 0, 1.65)).normalized(); L_ = math.hypot(2.1, 1.65); H.ziegelfeld(Vector((sg * 2.1, Y0 - .28, ZD + 1.62)) - V * .25, (0, 1, 0), V, 2.2, L_ + .25, ziegelton('#9a5640'))
    # Fahne, Lampen am Eingang
    n = Netz('lampen'); [n.zyl((x, -.20, ZS + 2.35), (x, -.20, ZS + 2.65), .09, licht('#ffe2b0', 3.), 16) for x in (-1.5, 1.5)]; [n.box((.05, .22, .04), (x, -.11, ZS + 2.68), farbe('#2b3033', .4, .6)) for x in (-1.5, 1.5)]; H.teil(n, 'lampe', 6)
    return H
def umfeld():
    platte(platten('#c7bfae', '#90897b', .4, .4, .5, .85), ((X0 - 1.2, X1 + 5.2, -.5, Y1 + 1.5),), 1, radstaender=(9.7, 2.4))
    # Schulhof: Hüpfkästchen, Tischtennisplatte, Klettergerüst
    n = Netz('hof'); we = farbe('#f2ecdc', .8); [n.box((.6, .6, .004), (11.6 + (q * .32 if i % 2 else 0), -4.8 + i * .64, .003), farbe(c, .8)) for i, (q, c) in enumerate(((0, '#e2c25a'), (-1, '#7fb0c4'), (0, '#d98a6a'), (-1, '#93b26a'), (0, '#e2c25a')))]; fest(n)
    hecke(X0 - 5.4, X0 - 4.6, 0.6, 9., 1.0, 3)
def vorn(o): return o['heim'][1] < Y0 + .4 and ZS < o['heim'][2] < ZD - .02 and o['g'] not in ('ziegel', 'first', 'rinne', 'sparren', 'moebel', 'decke', 'leuchte')
def start(o, c):
    """Erst klappt die Vorderwand nach vorn weg und gibt die Klassenzimmer frei, dann knickt das Haus in der Mitte ein; der rechte Giebel bleibt am längsten stehen"""
    if vorn(o): return .06
    if c.x > 6.0 and o['g'] in TRAGEND and c.z < ZD: return 2.9 + .1 * c.z
    return 1.85 + abs(c.x + .8) * .11 + max(0, c.z - ZS) * .02
PHYSIK = dict(bilder=230, kleber=.6, halt=1.3, schwach=1.2, trenn=lambda a, b: vorn(a) != vorn(b), hilfe=lambda add: [schieber(add, (X0 + .5, Y0 + D_ + .01, ZS + .3), (X1 - .5, Y0 + D_ + .06, ZD - .3), (0, -.75, 0), .10, .34)])
LICHT_AUS = 1.9
KAMERA = dict(ziel=(0.2, 3.2, 5.1), azimut=-30, hoehe=23, weite=22.5)
STAUB = dict(anzahl=240, gr=1.15, kraft=.30)
