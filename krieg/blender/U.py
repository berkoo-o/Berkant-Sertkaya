# Szene U: Berliner U-Bahnhof, der ein Atombunker ist (17,96 … 27,96 s). Eine Fahrt den Mittelbahnsteig entlang.
from u_teile import *
from u_menge import *
from u_weg import *
AUS, WECHSEL, WEG1, AN_, UM = 21.46, 21.62, 21.90, 21.95, 24.72      # Licht aus, Umbau im Dunkeln, erste Anzeige erlischt, Röhren springen an, zweite Anzeige rollt um
WARM, KALT = (1., .87, .70, 1), (.68, .88, 1., 1)
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 6; wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (0, 0, 0, 1)
    LE = leuchten(); halle([(0, YL)]); tl = stirnwand(); P = lambda o, e: parent(o, e)
    ag, mg, dg = empty('alltag'), empty('menge'), empty('anzeige1'); lm, _, l1 = led_mat('u_led1', 2.1, .4, ('zug',)); [P(o, dg) for o in anzeige(D1Y, lm, None)]; lm2, rolle, l2 = led_mat('u_led2', 2.1, .4); anzeige(D2Y, lm2, None, D2Z)
    an_ = Ankunft(0, 0, ZD, A, H1); ab = Abstieg(0, YL, 0, TD, E, HD, VD); cam = camera(LIN, BL); lampe, lamp = kopflampe(cam, s); deckelrahmen(0, YL); dk, sk = deckel(); L = Leben()
    # Alltag: p0 mit dem Handy, wenige Wartende; der Zug kommt von vorn auf dem linken Gleis (Rechtsverkehr)
    p0 = P(kopie(L.netz('p0', 'handy'), (.50, 5.9, 0), -.50, 1.02, 'p0'), ag); _, hs = handy_an(p0); [P(kopie(L.netz(a, b, c), (x, y, 0), rz, g, 'wartet'), ag) for a, b, c, x, y, rz, g in (('p3', 'sitzt', 0, 2.70, 10.35, -math.pi / 2, 1.), ('p5', 'steht', 0, -.50, 18.2, .5, 1.), ('p7', 'arme', 0, -1.15, 14.6, .7, .98), ('k2', 'steht', 0, -.72, 14.75, .25, 1.))]
    P(kopie(koffer_netz('blau'), (-.12, 18.35, 0), .35, 1., 'koffer'), ag); go, schritt, gw = geher('p9', (-1.62, 12.4, 0), .04, 1.); P(go, ag)
    zm, zl = zug_netz(2); zug = P(kopie(zm, (-GX, 30, SO), 0, 1, 'zug'), ag)
    # Bunker: Menge, Schlange, Kabine, Tore
    ME = menge(L); q0 = next(o for o in ME if o.data.name.startswith('p0')); handy_an(q0); K_, kl, kg = kabine(KY, t=KT); [P(o, mg) for o in ME + tore() + K_]
    for o in bpy.data.objects:
        if o.type == 'MESH': o.cycles.use_deform_motion = False
    du = hallendunst(150., aus=('u_roehre', 'schein', 'glanz', 'u_led', 'u_handyschirm')); FT = tab([(18.7, 2.4), (19.3, 5.6), (20.3, 4.4), (21.4, 3.05), (22.2, 5.), (24.0, 6.), (24.7, 3.5), (25.2, 2.8), (25.8, 6.), (26.6, 4.), (27.0, 2.9), (27.3, 2.4)], .05); BT = tab([(18.70, BL), (19.4, 2.0), (20.6, 1.6), (21.4, 1.5), (22.2, 1.8), (24.2, 1.8), (24.8, 1.2), (25.3, 1.2), (25.9, 2.0), (26.7, 1.6), (27.3, BL)], .04)
    def pose(t):
        hoehe = an_.z(t) if t < an_.te else ab.z(t) if t > TD else an(ZT, t); y = an(Y, t); fest = t < an_.ta or t > 27.41; blick(cam, (0, y, hoehe), -90 if fest else an(WT, t)); an_.deckel(t); cam.data.lens = LIN if fest else an(LT, t); cam.data.dof.focus_distance = 2.4 if fest else an(FT, t); cam.data.dof.aperture_fstop = BL if fest else an(BT, t)
        lamp(an_.lampe(t) if t < 23 else ab.lampe(t)); tag = t < WECHSEL; a = 1 - ss(AUS - .02, AUS + .05, t); mittel = 0
        for ym, sw, co, st in LE:
            if tag: k = 1.32 * a
            else: t0 = AN_ + .55 * cl((ym - 4) / 40); q = ss(t0, t0 + .05, t); k = 1.45 * q * (1 + .22 * math.exp(-max(0, t - t0 - .05) / .10))
            sw.default_value = k; co.default_value = WARM if tag else KALT; mittel += k / len(LE)
        du.default_value = tuple((.055, .046, .036)[i] * mittel if tag else (.034, .046, .056)[i] * mittel for i in range(3)) + (1,)
        glimm = lerp(1, .30, ss(AUS - .02, AUS + .05, t)); l1.default_value = 1.6 * glimm * (1 - ss(WEG1 - .04, WEG1, t)); l2.default_value = 1.6 * lerp(glimm, 1, ss(22.2, 22.4, t)); rolle.default_value = s5(UM, UM + .26, t); tl.default_value = 16. * (a if tag else 0); hs.default_value = 3. * (a if tag else ss(AN_, AN_ + .1, t))
        ag.location = (0, 0, 0 if tag else -300); mg.location = (0, 0, -300 if tag else 0); dg.location = (0, 0, 0 if t < WEG1 + .02 else -300); u = cl((21.30 - t) / 2.40, 0, 2); zug.location = (-GX, 16.4 + 19.5 * u ** 2.0, SO); [setattr(b, 'default_value', v * a) for b, v in zl]
        L.pose(t); weg = 1.25 * (t - 19.); go.location = (-1.62 + .04 * weg, 12.4 - weg, 0); schritt(weg); k = 0 if tag else ss(22.35, 22.5, t); kl.energy = 26. * k; kg.default_value = 9. * k; deckel_bewegung(dk, sk, (0, YL, .0), t, 26.30, 27.02); s.view_settings.exposure = .0
    pose.mov = [cam, an_.d, ag, mg, dg, zug, go, dk, sk]; pose.vals = [(lampe, 'energy'), (cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop'), (kl, 'energy')] + [(q, 'default_value') for q in [du, l1, l2, rolle, kg, hs, tl] + [b for b, _ in zl] + [q for x in LE for q in (x[1], x[2])]] + L.werte() + gw; pose.cam = cam; return pose
