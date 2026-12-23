# Szene D: Stollen mit den Stahlfaessern (40,80 … 49,96 s). Sturz aus dem Rohr, Lampen gehen in die Tiefe an, Fass 2165 oeffnet sich,
# Mikrofilm laeuft an der Linse vorbei, die Kamera sinkt ins Fass, der Deckel schiebt sich zu, Schwarz.
from d_teile import *
import zeiten as Z
A, E = Z.D_AN, Z.D_AUS
YF, ZF, ZH = 6.0, .200, 1.425                      # Fassachse, Fassboden (auf dem Wagen), Hoehe der gehobenen Rolle
ZR = ZF + .8925                                    # Fassrand
N_L = 18; YL = [3. * (i + 1) for i in range(N_L)]                              # Lampen; zwei weitere haengen hinter der Kamera (nur in Spiegelungen)
T0 = 41.46; TL = [T0 + (43.42 - T0) * (1 - (1 - i / (N_L - 1)) ** 1.9) for i in range(N_L)]      # Lampen gehen von vorn nach hinten an, die ersten schon beim Blick auf den Boden
def zuend(dt): return 0. if dt <= 0 else ss(0, .045, dt) * (1 + .30 * math.exp(-dt / .07))
# ---- Film: Geschwindigkeit -> Weg ----
VT = [(44.80, 0), (44.95, 1.9), (45.15, 3.0), (45.35, 2.7), (45.62, .75), (45.86, .078), (46.70, .054), (46.92, 0), (47.02, -.5), (47.18, -6.4), (47.32, -7.0), (47.44, -1.5), (47.50, 0)]
_t = np.arange(44.7, 47.7, .0025); _v = np.array([kurve(VT, x) for x in _t]); _k = -_v[_v > 0].sum() / _v[_v < 0].sum(); _v = np.where(_v < 0, _v * _k, _v); _s = np.r_[0, np.cumsum((_v[1:] + _v[:-1]) / 2 * .0025)]
def film_s(t): return float(np.interp(t, _t, _s))
def film_v(t): return float(np.interp(t, _t, _v))

def build(w=1080, h=1920, spp=16):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 4; wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (0, 0, 0, 1)
    an = Ankunft(0, 0, 3.95, A, 1.38); mov, vals = [an.d], []
    # ---- Raum ----
    bm_ = m_beton(); gewoelbe(-9, 60, m_fels()); rp = rippe_netz(bm_); [kopie(rp, (0, -4.5 + 3 * i, 0), name='rippe') for i in range(-1, 22)]; endwand(60, bm_); technik(-9, 60)
    lathe('kragen', [(RR + .015, 3.955), (RR + .015, 3.735), (RR + .030, 3.72), (.80, 3.72), (.83, 3.75), (.83, 3.99)], [bm_], 96)
    bo, tr = m_boden(); flaeche('boden', -2.3, 2.3, -9, 60, 0, bo); schienen(-9, 60); vals += [(q, 'default_value') for q in tr]
    # ---- Regale mit den Faessern ----
    st = m_stahl(r=.27, an=.6, band=1.); nr = m_nummer(); f1, f2 = fass_netz(st, nr), fass_netz(st, nr, 28, False); rg, rw = regal_netz(gruen()), regal_netz(gruen(), fein=False); n = 0; R_ = np.random.default_rng(2)
    for q in (1, -1):
        for i in range(-4, 48): o = kopie(rg if -4 < -2.64 + 1.32 * i < 12 else rw, (0, -2.64 + 1.32 * i, 0), name='regal'); o.scale = (q, 1, 1)
        for i in range(-8, 94):
            y = -2.64 + .33 + .66 * i
            for z in (.16, 1.24): o = kopie(f1 if -2.7 < y < 10 else f2, (q * 1.27, y, z), -q * (math.pi / 2 - .75) + R_.uniform(-.05, .05), name='fass'); o.pass_index = n % 400; n += 1
    # ---- Licht ----
    la = lampe_netz(); L_ = []
    for y in YL + [-3., -6.]: o = kopie(la, (0, y, 3.30), name='lampe'); o1, l = flaechenlicht('licht', (0, y, 3.302), (0, y, 0), .46, .46, (1., .885, .735), form='DISK'); L_.append((o, l)); vals += [(o, 'color'), (l, 'energy')]
    F_ = []; ohne = bpy.data.collections.new('ohne_lampen')                  # das Deckenlicht trifft die Lampenschirme nicht, sie bleiben dunkel bis zum Einschalten
    for o, _l in L_: ohne.objects.link(o)
    for c in ohne.collection_objects: c.light_linking.link_state = 'EXCLUDE'
    for y in YL: o1, l = flaechenlicht('decke', (0, y, 2.80), (0, y, 4), 1.3, 1.5, (.70, .84, 1.)); o1.visible_glossy = False; F_.append(l); vals.append((l, 'energy')); o1.light_linking.receiver_collection = ohne
    # Faesser im Regal und Lueftungsrohre: statt der kleinen Lampen je ein langes, weiches Lichtband (nahtlos aneinander) -> ruhiger Glanz ohne Flimmern
    nur, nicht = bpy.data.collections.new('nur_faesser'), bpy.data.collections.new('ohne_faesser'); B_ = []
    for o in [o for o in bpy.data.objects if o.name.split('.')[0] in ('fass', 'rohr')]: nur.objects.link(o); nicht.objects.link(o)
    for c in nicht.collection_objects: c.light_linking.link_state = 'EXCLUDE'
    for o1 in [o for o in bpy.data.objects if o.name.split('.')[0] == 'licht']: o1.light_linking.receiver_collection = nicht
    for y in YL + [-3., -6., 0.]: o1, l = flaechenlicht('band', (0, y, 3.24), (0, y, 0), .40, 3.0, (1., .885, .735)); o1.light_linking.receiver_collection = nur; B_.append(l); vals.append((l, 'energy'))
    so, sl = flaechenlicht('schachtlicht', (0, 0, 3.80), (0, 0, 0), .84, .84, (.70, .86, 1.), form='DISK', spread=1.5); so.visible_glossy = False; vals.append((sl, 'energy'))
    H_ = []
    for q in (-1, 1): o1, l = flaechenlicht('hauptlicht', (q * .62, 3.55, 2.55), (q * .10, YF, .70), .26, 1.1, (1., .90, .76), spread=1.0); H_.append(l); vals.append((l, 'energy'))
    hm_, hs = [], []                                                             # weicher Lichthof um die Lampen (feuchte Luft)
    for i, y in enumerate(YL[:12]): m, ml = schein_mat(f'hof{i}', '#ffdcae', 0., 2.4); o = karte('hof', m); hm_.append(o); hs.append(ml.inputs[1]); mov.append(o); vals.append((ml.inputs[1], 'default_value'))
    # ---- Fass 2165 auf dem Wagen ----
    si = m_stahl('stahl_innen', '#5e6368', .34, .7); g, d = gruen(), M('dunkelstahl', '#6d757b', .30, metal=1.); hf = hauptfass(m_stahl('stahl_haupt', '#d2d7dc', .25), m_stahl('stahl_wand', '#3b3f43', .26, 0.)); hf.location = (0, YF, ZF); wa = wagen(g, d); wa.location = (0, YF, 0)
    arm = kopie(schwenkarm(g, d), (YP * math.cos(WP), YF + YP * math.sin(WP), 0), name='arm'); de = kopie(deckel_netz(m_stahl('stahl_deckel', '#cdd2d7', .30), si), (0, -YP, ZF), WP, name='deckel2165'); de.parent = arm; sp = parent(kopie(spindel_netz(d), name='spindel'), de); ri = parent(kopie(spannring(m_stahl('ringstahl', '#c3c9ce', .28, .6)), name='spannring'), de); hm, hp = hebel_netz(d); he = parent(kopie(hm, name='hebel'), ri); he.location = hp; mov += [arm, de, sp, ri, he]
    # ---- Rollen und Film ----
    rm = filmrolle(); ro = kopie(rm, (0, YF, 1.), name='rolle'); stp = empty('stapel', (0, YF, 0)); [parent(kopie(rm, (0, 0, -.060 * i), .7 * i, name='rolle_u'), stp) for i in range(3)]; sg = kopie(netz([cyl('stange', .0125, 1., (0, 0, .5), M('chrom_d', '#cfd4d8', .16, metal=1.), verts=32), cyl('teller', .060, .008, (0, 0, .996), d, verts=48)], 'stange'), (0, YF, ZF + .02), name='stange'); fi, kb, fw = filmstreifen(); mov += [ro, stp, sg, fi]; vals += [(k, 'value') for k in kb] + [(q, 'default_value') for q in fw.values()]
    front, hell = dunst_stollen(aus=('film', 'lampe_innen', 'lampe_glas', 'rohrbeton', 'rohrfuge', 'steigeisen', 'rohrkabel', 'schwarz') + tuple(f'hof{i}' for i in range(12))); vals += [(front, 'default_value'), (hell, 'default_value')]
    for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'              # Dunst und Lampenglas leuchten nur fuers Auge; das Licht kommt allein aus den Flaechenlampen (ruhiges Bild)
    # ---- Kamera ----
    cam = camera(LIN, BL); cam.data.clip_end = 200; lampe, lamp = kopflampe(cam, s); vals += [(cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop'), (lampe, 'energy'), (s.view_settings, 'exposure')]; mov.append(cam); ta = an.ta
    KY = Fahrt([(41.62, 0), (42.10, .14), (42.60, .80), (43.20, 2.30), (43.80, 3.50), (44.35, 4.38), (44.90, 4.90), (45.42, 5.445), (46.95, 5.470), (47.45, 5.36), (47.95, 5.545), (48.35, 5.92), (48.62, 6.0), (E, 6.0)])
    KZ = Fahrt([(42.0, 1.38), (42.60, 1.38), (43.20, 1.36), (43.80, 1.34), (44.35, 1.60), (44.80, 1.64), (45.42, 1.432), (46.95, 1.424), (47.45, 1.585), (47.80, 1.620), (48.12, 1.450), (48.35, 1.20), (48.60, .86), (48.80, .655), (49.0, .535), (49.2, .512), (E, .490)])
    KP = Fahrt([(41.50, -90), (41.74, -70), (42.02, -31), (42.34, -6), (42.62, -2.5), (43.20, -4), (43.80, -11), (44.35, -21), (44.90, -15), (45.42, -9.8), (46.95, -9.5), (47.45, -30), (47.80, -31.5), (48.12, -20), (48.42, 15), (48.70, 57), (48.93, 81), (49.14, 90), (E, 90)], .06)
    KL = Fahrt([(41.56, LIN), (42.10, 25), (42.60, 24.5), (43.20, 25.5), (43.80, 31), (44.35, 33), (44.90, 32), (46.95, 32), (47.45, 30), (47.95, 27), (48.35, 24), (48.72, 21.6), (49.0, 21), (E, 21)])
    KF = Fahrt([(41.50, 2.4), (42.10, 4.0), (42.60, 5.2), (43.20, 3.6), (43.80, 2.15), (44.35, 1.55), (44.90, 1.05), (45.38, .110), (45.52, .092), (46.95, .080), (47.45, .72), (47.95, .75), (48.35, 1.2), (48.72, 1.3), (E, 1.3)], .04)
    KB = Fahrt([(41.50, BL), (42.60, 5.6), (43.80, 4.0), (44.90, 4.5), (45.42, 11), (46.95, 11), (47.45, 5.6), (48.72, 4.0), (E, 4.0)])
    def pose(t):
        # Belichtung (Auge gewoehnt sich an das Dunkel, im Fass heller, am Ende Schwarz), Sturz und Kamera
        mk = ss(45.05, 45.70, t) * (1 - ss(46.90, 47.45, t))                 # Makro: Blende passt sich dem leuchtenden Film an, der Stollen wird dunkler, der Film bleibt gleich hell
        s.view_settings.exposure = .85 * ss(41.36, 41.55, t) - .60 * ss(41.70, 42.35, t) + .55 * ss(48.45, 49.0, t) - .85 * mk - 11 * s5(49.76, 49.86, t)
        an.deckel(t); lamp(an.lampe(t)); z = an.z(t) if t < an.te else KZ(t); p, y = KP(t), KY(t); blick(cam, (0, y, z), p); cam.data.lens = KL(t); cam.data.dof.focus_distance = KF(t); cam.data.dof.aperture_fstop = KB(t)
        for q, t0 in zip(tr, (41.62, 42.35)): q.default_value = t - t0
        # Licht: Notlicht, dann eine Lampe nach der anderen
        not_ = ss(41.0, 41.3, t); k = [zuend(t - q) for q in TL]; k += [.75 * not_ + .25 * k[0]] * 2; k[0] = max(k[0], .34 * not_); k[1] = max(k[1], .05 * not_); aus = 1 - s5(49.70, 49.86, t)
        for (o, l), b_, q in zip(L_, B_, k): o.color = (q * aus, 0, 0, 1); l.energy = 98 * q * aus; b_.energy = 80 * q * aus
        B_[-1].energy = 80 * max(.55 * not_, .8 * k[0]) * aus                    # Fassreihen unter dem Schacht: schon im Sturz zu erkennen
        for i, l in enumerate(F_): l.energy = (7 + 13 * k[i] + (26 * ss(12.5, 5., YL[i]) * ss(41.0, 41.3, t) * (1 - ss(41.95, 42.35, t)))) * aus
        for o, q, y, i in zip(hm_, hs, YL, k): zur_kamera(o, (0, y, 3.27), cam, .62); q.default_value = .16 * i * aus
        for l in H_: l.energy = 10.5 * ss(42.9, 43.6, t) * (1 - ss(48.2, 48.6, t))
        sl.energy = 24 * ss(41.15, 41.40, t) * (1 - .8 * ss(T0, T0 + .8, t)); front.default_value = float(np.interp(t, [T0 - .1] + TL + [44.], [-3.] + YL + [70.])); hell.default_value = (.35 + .65 * ss(T0, T0 + .5, t)) * aus
        # Deckel: Hebel, Ring, Heben, Schwenken und zurueck
        auf = s5(43.50, 43.82, t) * (1 - s5(48.56, 48.78, t)); he.rotation_euler[2] = -2.45 * auf; weit = 1 + .036 * s5(43.76, 43.96, t) * (1 - s5(49.80, 49.90, t)); ri.scale = (weit, weit, 1); hub = s5(43.94, 44.24, t) * (1 - s5(49.56, 49.86, t)); sw = s5(44.14, 44.72, t) * (1 - s5(48.84, 49.62, t)); de.location[2] = ZF + .135 * hub; sp.rotation_euler[2] = 9.4 * hub; arm.rotation_euler[2] = -WP - 2.42 * sw
        # Rolle, Stapel, Film
        zr = ZF + .800 + (ZH - ZF - .800) * s5(44.50, 45.05, t) - (ZH - ZF - .240) * s5(47.36, 48.02, t); L = film_s(t); ro.location[2] = zr; ro.rotation_euler[2] = -L / RW - .25 * (t - 44.5) * (1 - ss(44.8, 45., t)); sg.scale = (1, 1, zr - .030 - ZF - .02); stp.location[2] = ZF + .738 - .56 * s5(45.7, 46.8, t); fi.location = (0, YF, zr)
        fw['ende'].default_value = L if L > .002 else -1.; fw['wisch'].default_value = abs(film_v(t)) * 5.5; fw['hell'].default_value = 1.08 * 2 ** (.85 * mk); am = ss(44.9, 45.2, t); kb[0].value = am * math.sin(t * 6.1); kb[1].value = am * math.cos(t * 6.1)
    pose.mov, pose.vals, pose.cam = mov, vals, cam; return pose
