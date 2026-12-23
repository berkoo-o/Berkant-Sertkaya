# F: Stollentor im Schwarzwald, Lichter aus, Filmstreifen (49,96 … 65,46 s). Eine Fahrt: rückwärts aus dem Stollen, hinter die Wartenden, dicht hinter p0, in das mittlere Filmbild
import hashlib
from f_teile import *
from f_teile import _daten, _mat, _netz, _r3
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as Ro, Slerp
import zeiten as Z, json
A, E = Z.F_AN, Z.F_AUS
OHNE = os.environ.get('F_OHNE', '').split(',')                                       # zum schnellen Prüfen: wald, stollen, leute, kraut weglassen
NL = 15; LY = [34.6 - 2.4 * i for i in range(NL)]                                    # Lampen: i = 0 tief im Berg … 14 am Tor
T_AN = [50.00 + .90 * i / 14 for i in range(NL)]                                     # Lampe i springt an
T_AUS = [54.34 + .04 * i for i in range(8)] + [54.90 + .30 * i for i in range(6)] + [57.68]                         # Lampe i geht aus; die letzte flackert ab 57,30
ZU0, ZU1 = 58.30, 60.47                                                              # Torflügel schwingen zu
P0 = (0., -8.5)                                                                      # Hauptfigur (Blick zum Tor)
HUB0, HUB1 = 61.16, 62.80                                                            # Arm mit dem Film hebt sich
BILDER = ['f_bilder/bahnhof.png', 'f_bilder/sperre.png', 'f_bilder/mitte.png', 'f_bilder/schule.png', 'f_bilder/geld.png']      # von oben nach unten; das mittlere ersetzt später der Schnitt
# ---------- Film ----------
MZ = -(FO + 2.5 * FBH + 2 * FLU); GRIFF = (-.014, -.010)                             # Mitte des mittleren Bilds unter der Oberkante; Griffpunkt im Streifen
ARM = Armkette(); _eins = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def _dreh_von(a, b):
    """kürzeste Drehung von Richtung a nach b"""
    v = np.cross(a, b); X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + X + X @ X / (1 + a @ b)
def arm_lage(u):
    """Oberarm und Unterarm (Drehung, Verschiebung) und Handgelenk in Figurenkoordinaten; am Ende steht der Unterarm steiler nach vorn, damit der Film frei neben dem Kopf hängt"""
    (Ra, ta), _, S, El, _ = ARM(u); k = float(glatt(2., 7., u)); Rb = ARM.rua(max(0., min(7., u))).as_matrix(); hoch = np.array([0, 0, .034 * k]); q = _dreh_von(_eins(El - S), _eins(_eins(El - S) * (1 - .8 * k) + _eins((.165, -.100, .232)) * .8 * k)); Ra = q @ Ra; ta = S + hoch - Ra @ ARM.S0; El = Ra @ ARM.E0 + ta
    a = _eins(Rb @ (ARM.H0 - ARM.E0)); Rb = _dreh_von(a, _eins(a * (1 - k) + _eins((-.070, -.33, .935)) * k)) @ Rb; tb = El - Rb @ ARM.E0; return (Ra, ta), (Rb, tb), Rb @ ARM.H0 + tb
_h1 = _eins([-W_REL[0], 0, -W_REL[2]]); _RA = np.stack([_h1, [0, 1, 0], np.cross(_h1, [0, 1, 0])], 1); _hand = lambda f, n: np.stack([_eins(f), _eins(n), np.cross(_eins(f), _eins(n))], 1) @ _RA.T
_RR = rot3(0, 0, math.pi); _rb = lambda u: _RR @ arm_lage(u)[1][0]
_HK = Slerp([0, 1], Ro.from_matrix([_rb(0.).T @ _hand((.10, 0, -.995), (0, -1, 0)), _rb(7.).T]))      # Hand gegen den Unterarm: in Ruhe und gehoben
def hand_dreh(u):
    """Drehung der Hand (Welt, ohne Wiegen): sitzt fest am Unterarm, das Handgelenk gleicht nur den kleinen Unterschied zwischen Ruhe und gehobener Hand aus"""
    u = max(0., min(7., u)); return _rb(u) @ _HK(float(glatt(0., 5., u))).as_matrix()
def u_arm(t): return 7 * s5(HUB0, HUB1, t)
def zucken(t):
    """kaum merkliches Zusammenzucken beim Zufallen des Tors (0 … 1)"""
    return s5(60.62, 60.72, t) * math.exp(-max(0., t - 60.72) / .30)
def p0_welt(t):
    """Drehung und Ort von p0: leichtes Wiegen im Stand, das vor dem Heben des Arms ganz ausläuft"""
    a = 1 - s5(60.7, 61.8, t); S = rot3(math.radians(.20) * math.sin(.85 * t + .4) * a - math.radians(.5) * zucken(t) * a, math.radians(.26) * math.sin(.63 * t + 1.9) * a, math.radians(1.1) * math.sin(.41 * t + .7) * a); return S, S @ rot3(0, 0, math.pi), np.array([P0[0], P0[1], 0.])
def griff(t):
    """Griffpunkt (Welt), Drehung der Hand, Drehung des Films um die Senkrechte (er zeigt der Kamera immer die Vorderseite)"""
    u = u_arm(t); S, R0, T0 = p0_welt(t); R_ = S @ hand_dreh(u); return R0 @ arm_lage(u)[2] + T0 - R_ @ W_REL, R_, math.atan2(S[1, 0], S[0, 0])
def griff_x(t):
    """seitliche Lage des Griffpunkts im Streifen: in Ruhe rechts der Mitte (der Film hängt frei neben dem Bein), gehoben links"""
    return lerp(-GRIFF[0], GRIFF[0], float(glatt(.15, 1.5, u_arm(t))))
def _schwung():
    """gedämpftes Pendel, angetrieben von der Bewegung des Griffpunkts (einmal vorab gerechnet, nur aus der Zeit abgelesen); blendet bis 63,5 auf genau null aus"""
    dt = .004; T = np.arange(HUB0 - .1, 63.6, dt); G = np.array([griff(t)[0] for t in T]); a = np.gradient(np.gradient(G, dt, axis=0), dt, axis=0); W = np.zeros((len(T), 4)); w = np.zeros(4); l = .29
    for i in range(1, len(T)): ax = np.array([-w[0] * 9.81 / l - 3.4 * w[2] - a[i, 0] / l, -w[1] * 9.81 / l - 3.4 * w[3] - a[i, 1] / l]); w[2:] += ax * dt; w[:2] += w[2:] * dt; W[i] = w
    return T, np.arctan(W[:, 0]) * .45, np.arctan(W[:, 1]) * .45
_PT, _PX, _PY = _schwung()
def pendel(t):
    """Neigung des Films zur Seite und nach vorn (Bogenmaß)"""
    k = 1 - s5(62.35, 63.45, t); r = 1 - s5(HUB0 - .5, HUB0 + .1, t); return float(np.interp(t, _PT, _PX, 0, 0)) * k + math.radians(1.1) * math.sin(4.6 * t) * math.sin(.9 * t + 1.) * r, float(np.interp(t, _PT, _PY, 0, 0)) * k + math.radians(.8) * math.sin(4.1 * t + 2.) * r
def biegung(t):
    """Biegung des Streifens (1 = locker gebogen, 0 = ganz gerade)"""
    return 1 - s5(61.75, 62.75, t)
def film_dreh(t):
    """Drehung des Streifens (Welt)"""
    _, _, psi = griff(t); a, b = pendel(t); return rot3(b, -a, 0) @ rot3(0, 0, psi)
def film_punkt(t, x, z):
    """Weltpunkt des Streifens: x quer (Mitte 0), z unter der Oberkante (negativ)"""
    return griff(t)[0] + film_dreh(t) @ np.array([x - griff_x(t), biegung(t) * float(film_biegung(z)), z - GRIFF[1]])
FILM = film_punkt(E, 0., MZ)                                                         # Mitte des mittleren Bilds am Ende
# ---------- Kamera ----------
_y = CubicSpline([49.90, 50.45, 51.00, 51.50, 52.00, 52.70], [20.2, 11.2, .3, -7.1, -11.45, -13.0], bc_type=((1, -13.), (1, 0.)))
LENS_A, LENS_B, LENS_C = 30., 36., 40.; D1 = FBH * LENS_C / 36.
_K = [(52.70, 0, -13.00, 1.90, 6.0, 0), (56.5, 0, -12.50, 1.88, 6.0, 0), (59.5, 0, -11.95, 1.84, 5.9, 0), (60.45, 0, -11.50, 1.78, 5.6, 0), (61.15, 0, -10.70, 1.60, 5.2, 0), (61.75, -.02, -10.12, 1.34, 11.0, .5), (62.35, -.08, -9.80, 1.07, 23.0, 1.7), (63.00, -.135, -9.60, .97, 28.2, 2.4)]
_sp = CubicSpline([k[0] for k in _K], [k[1:] for k in _K], bc_type=((1, (0, 0, 0, 0, 0)), (1, (-.02, .22, 0., .8, .2))))
def kamera(t):
    """Ort, Neigung, Gier, Brennweite, Blende, Schärfe"""
    if t < 52.70:
        y = float(_y(max(t, 49.9))) if t >= 49.9 else 20.2 - 13. * (t - 49.9); s_ = lambda a, b: s5(0, 1, cl((a - y) / (a - b))); p = np.array([0., y, 1.70 + .97 * s_(2.6, -5.2) - .77 * s_(-9.0, -13.0)]); w = -7.5 * s_(1.5, -5.) + 13.5 * s_(-6.8, -13.0); g = 0.
    else: q = _sp(min(t, 63.0)) if t <= 63. else _sp(63.) + _sp(63., 1) * (t - 63.); p, w, g = np.array(q[:3]), float(q[3]), float(q[4])
    L = lerp(LENS_A, LENS_B, s5(51.0, 52.8, t)); L = lerp(L, LENS_C, s5(60.4, 62.6, t)); k = s5(62.90, 65.40, t)
    if t > 62.9:      # Anflug: Abstand schrumpft im gleichen Verhältnis, Blickrichtung wird genau waagerecht
        v = FILM - p; d0 = np.linalg.norm(v); e0, a0 = math.degrees(math.asin(v[2] / d0)), math.degrees(math.atan2(-v[0], v[1])); f = 1 - s5(63.25, 65.25, t); d = d0 ** (1 - k) * D1 ** k; e, a = math.radians(e0 * f), math.radians(a0 * f); p = FILM - d * np.array([-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); z = s5(62.9, 64.5, t); w, g = lerp(w, math.degrees(e), z), lerp(g, math.degrees(a), z)
    fs = 2.8; fo = lerp(9., 7.5, s5(51.2, 52.7, t)); fo = lerp(fo, 3.2, s5(60.4, 61.3, t)); df = float(np.linalg.norm(FILM - p)); fo = lerp(fo, df, s5(61.5, 62.4, t)); fs = lerp(fs, 2.0, s5(60.6, 62.2, t)); fs = lerp(fs, 8., s5(63.6, 65.0, t)); e = t - ZU1
    if 0 < e < .9: a = math.exp(-e / .13) * (1 - math.exp(-e / .012)); w += .085 * a * math.sin(e * 52.); p = p + np.array([0, 0, .004 * a * math.sin(e * 61. + 1.)])
    return p, w, g, L, fs, fo
def _basis(w, g): a, b = math.radians(w), math.radians(g); f = np.array([-math.sin(b) * math.cos(a), math.cos(b) * math.cos(a), math.sin(a)]); u = np.array([math.sin(b) * math.sin(a), -math.cos(b) * math.sin(a), math.cos(a)]); return f, np.cross(f, u), u
def bildpunkt(t, X):
    """Pixel (1080 × 1920) eines Weltpunkts"""
    p, w, g, L, _, _ = kamera(t); f, r, u = _basis(w, g); v = np.asarray(X) - p; k = 1920 * L / 36 / (v @ f); return 540 + (v @ r) * k, 960 - (v @ u) * k
def ecken(t):
    """die vier Ecken des mittleren Bildfelds in Pixeln (1080 × 1920): oben links, oben rechts, unten rechts, unten links"""
    return [tuple(float(q) for q in bildpunkt(t, film_punkt(t, x * FBB / 2, MZ + z * FBH / 2))) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
# ---------- Licht und Bewegung ----------
_FL = [(57.28, 1.), (57.33, .25), (57.37, .9), (57.42, .85), (57.45, .12), (57.50, .10), (57.53, .75), (57.58, .60), (57.61, .08), (57.64, .05), (57.66, .45), (57.72, 0.)]
def flacker(t): return float(np.interp(t, [p[0] for p in _FL], [p[1] for p in _FL]))
def an(i, t):
    """Helligkeit der Lampe i: springt an mit kurzem Überschwingen, verlischt in 0,12 s; die letzte flackert"""
    e = t - T_AN[i]
    if e <= 0: return 0.
    return (1 + .28 * math.exp(-e / .05)) * s5(0, .045, e) * (flacker(t) if i == 14 else 1.) * (1 - s5(T_AUS[i] - .03, T_AUS[i] + .09, t))
def tor(t):
    """Öffnungswinkel der Flügel in Grad: langsam anrollen, schwer ins Schloss, winziger Nachschlag"""
    k = cl((t - ZU0) / (ZU1 - ZU0)); s_ = k * k * (3 - 2 * k) * .72 + .28 * k ** 2.6; e = t - ZU1; return max(0., 100. * (1 - s_)) if e < 0 else .5 * math.exp(-e / .06) * abs(math.sin(e * 46.))
LEUTE = [('p1', 'steht', -1.02, -7.70, 9, 1.0), ('p7', 'steht2', 1.02, -7.70, -8, 1.02), ('p3', 'steht', -1.60, -6.45, 14, .98), ('p8', 'steht', 1.60, -6.45, -15, 1.03), ('p5', 'steht2', -1.18, -4.75, 10, 1.01), ('p2', 'steht', 1.18, -4.75, -11, .98), ('k0', 'steht', -.72, -5.05, 6, 1.), ('k3', 'steht2', .74, -5.05, -5, 1.)]
BLICKE = [(1, 51.9, 53.3, .85), (6, 52.4, 53.9, .9), (7, 54.9, 56.3, -.8), (2, 55.4, 57.0, -.75), (0, 57.9, 59.1, -.8), (4, 58.6, 60.0, .7), (5, 60.9, 62.2, .8), (3, 61.0, 62.4, .7), (6, 61.2, 63.0, -1.)]      # wer sich wann kurz zur Seite wendet: Nummer in LEUTE, von, bis, wie weit
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 24; vs = s.view_settings; BEL = .05; vs.exposure = BEL
    os.makedirs(f'{D}/f_netze', exist_ok=True); bim = []
    for i, f in enumerate(BILDER):      # Filmbilder so umrechnen, dass sie nach AgX wieder genau wie das Vorbild aussehen
        q = f"{D}/f_netze/bild{i}_{hashlib.md5(open(f'{D}/{f}', 'rb').read()).hexdigest()[:10]}.npz"; from PIL import Image
        if not os.path.exists(q): X, e1, e2 = agx_umkehren(np.asarray(Image.open(f'{D}/{f}').convert('RGB').resize((270, 480), Image.LANCZOS)).astype(float) / 255, s); print('Filmbild', f, 'Abweichung Mittel/99 %', round(e1, 4), round(e2, 4), flush=True); sichern(q, X=X.astype(np.float16))
        X = np.load(q)['X'].astype(np.float32); im = bpy.data.images.new(f'filmbild{i}', 270, 480, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.concatenate([X[::-1], np.ones((480, 270, 1), np.float32)], 2).ravel()); im.pack(); bim.append(im)
    su = himmel_f(); mov, vals = [], []; R_ = np.random.default_rng(8)
    # Portal, Tor, Tafel
    st = stein_mat('bogenstein', ('#8c867c', '#9d968a', '#8f8277', '#a9a295', '#7f7a72'), .5); wa = stein_mat('mauerstein', ('#5d5a55', '#76716a', '#6b5d52', '#827c72', '#504e4b'), .75); mo = mat('moertel', '#4a463f', .95, bump=.5, bscale=20); de = stein_mat('deckstein', ('#77736b', '#8b867b'), 1.0); po, ma_ = portal(st, wa, mo, de); tafel(); efeu((po, ma_), laubmat('efeu', '#1c3214', '#41602a', .15))
    gr = tor_mat(); me = mat('torband', '#1b2422', .45, metal=.4, noise=.1); torrahmen(gr, me); TL, TRe = [link(bpy.data.objects.new('tor', torfluegel(gr, me, q))) for q in (-1, 1)]; TL.location = (-TX, TY, 0); TRe.location = (TX, TY, 0); mov += [TL, TRe]
    # Stollen
    fe, be, nb = fels_mat(), betonf_mat('rippenbeton'), nassboden_mat(); gs = mat('stollengruen', '#1f4038', .42, coat=.25, noise=.08, nscale=6); es, nu = edelstahl_mat(), nummern_mat(); gewoelbe(.45, 36.4, fe); flaeche('sohle', -HBR - .7, HBR + .7, .12, 36.4, 0., nb)
    B = Bau(); a = np.linspace(0, math.pi, 41); r1 = [(RO + .03, 0.)] + [((RO + .03) * math.cos(q), ZC + (RO + .03) * math.sin(q)) for q in a] + [(-RO - .03, 0.)]; r2 = [(x * 1.7, z * 1.35) for x, z in r1]; n = len(r1); B.add([(x, .46, z) for x, z in r1 + r2], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], be, False); B.add([(-3, 36.3, -1), (3, 36.3, -1), (3, 36.3, 5), (-3, 36.3, 5)], [(0, 1, 2, 3)], be, False); B.objekt('blende')
    lam = lampe_netz(gs); LA = []; LI = []
    if 'stollen' not in OHNE:
        ri = rippe_netz(be); [kopie(ri, (0, 2.2 + 2.4 * i, 0)) for i in range(15)]; leitungen(.55, 36.2, gs); re, fa = regal_netz(gs), fass_netz(es, nu)
        for i in range(12):
            y = 20.4 + 1.32 * i
            for q in (1, -1):
                kopie(re, (0, y, 0), 0 if q > 0 else math.pi)
                for z in (.16, 1.24):
                    for d in (-.33, .33): f = kopie(fa, (q * (.97 + .30), y + d, z), (math.pi / 2 * -q) + R_.normal() * .06); f.pass_index = int(R_.integers(400))
    for i, y in enumerate(LY):
        o = kopie(lam, (0, y, 3.42)); LA.append(o); li = bpy.data.lights.new(f'lampe{i}', 'AREA'); li.shape = 'DISK' if y < 19 else 'RECTANGLE'; li.size = .40 if y < 19 else .5; li.size_y = 1.9; li.color = (1., .76, .50); li.energy = 0; k = link(bpy.data.objects.new(f'lampe{i}', li)); k.location = (0, y, 3.43); k.visible_camera = False; LI.append(li); vals += [(li, 'energy'), (o, 'color')]
    cS = bpy.data.collections.new('stollenziel'); [cS.objects.link(o) for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in ('gewoelbe', 'sohle', 'blende', 'leitungen', 'k')]      # die hinteren 14 Lampen beleuchten nur den Stollen: draußen genügen vorderste Lampe und Torlicht, sonst flimmern Torflügel und Leute
    for i in range(NL - 1): bpy.data.objects[f'lampe{i}'].light_linking.receiver_collection = cS
    va, vb, vh = stollendunst([fe, be, nb, gs, es, nu] + (leitungen.mats + [bpy.data.materials['regalkopf']] if 'stollen' not in OHNE else [])); hb = himmelsblende(); vals += [(q, 'default_value') for q in (va, vb, vh, hb)]
    hl = area('torlicht', (0, .9, 2.35), (0, -6.5, .9), 2.2, 0., (1., .69, .40), 2.0); hl.visible_camera = False; hl.visible_glossy = False; vals.append((hl.data, 'energy'))
    cT = bpy.data.collections.new('ohnetor'); [cT.objects.link(o) for o in (TL, TRe)]
    for q in cT.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    hl.light_linking.receiver_collection = cT; h2 = area('torlicht2', (0, .9, 2.35), (0, -6.5, .9), 2.2, 0., (1., .69, .40), 2.0); h2.visible_camera = h2.visible_glossy = False; licht_nur(h2, (TL, TRe), 'torziel'); vals.append((h2.data, 'energy'))
    h3 = area('torglanz', (0, .72, 2.35), (0, -6.68, .9), 2.2, 0., (1., .69, .40), 2.0); h3.visible_camera = h3.visible_diffuse = False; licht_nur(h3, (TL, TRe), 'torglanzziel'); vals.append((h3.data, 'energy')); bpy.data.objects[f'lampe{NL - 1}'].light_linking.receiver_collection = cT      # großes, weiches Glanzlicht statt der kleinen vorderen Lampe: deren Spiegelung im Lack flimmert      # die Flügel stehen dicht am Licht und bekommen deshalb weniger davon
    # Gelände und Pflanzen
    bm = boden_mat(); gitter('vorn', np.arange(-9, 9.01, .06), np.arange(-15, .19, .06), bm); hm = hang_mat(); gitter('hang', np.arange(-9, 9.01, .12), np.arange(-.18, 8.05, .12), hm, lambda x, y: (np.abs(x) < 4.4) & (y < .28)); gitter('hinten', np.arange(-60, 60.1, 1.), np.arange(8, 90, 1.), hm); vorplatz(vorplatz_mat()); B = Bau(); kasten(B, (3.52, .20, .05), (0, .10, -.018), me, .006, 2); [kasten(B, (.05, .012, .004), (x, .10, .0085), me, .001, 1) for x in np.arange(-1.70, 1.71, .10)]; B.objekt('schwelle'); B = Bau(); [kasten(B, (7.4, .22, .62), (q * 5.62, .17, -.21), mo, .004, 1) for q in (-1, 1)]; B.objekt('sockel'); bank((-3.05, -.62, .0), 0.)
    if 'wald' not in OHNE:
        nadel = laubmat('nadel', '#1c2f18', '#3c5426', .22); rin = M('fichte_r', '#3d2f26', .92, bump=.8, bscale=7); fi = [fichte_netz(i, H, R, 4, zw=8, je=6, mats=(nadel, rin)) for i, H, R in ((1, 19., 2.8), (2, 22., 3.1), (3, 16., 2.5))]; ff = [fichte_netz(i, H, R, 2, quirl=.55, je=7, zw=6, breit=2., mats=(nadel, rin)) for i, H, R in ((4, 19., 3.1), (5, 17., 2.9), (6, 21., 3.2))]
        for i, (x, y) in enumerate(((5.6, 2.8), (5.6, 8.), (7.2, 5.), (9., 3.), (6.6, 14.), (8.4, 19.), (10.5, 11.))):
            for q in (-1, 1): xx, yy = q * (x + .3 * math.sin(i * 3 + q)), y + .6 * math.cos(i * 5 + q); kopie(fi[(i + (q > 0)) % 3], (xx, yy, float(hoehe(xx, yy)) - .2), i * 1.7 + q)
        for i in range(150):      # Wald am Hang: in der Mitte junge Bäume, nach außen immer höher (V-förmiger Durchblick zum Himmel)
            x = R_.uniform(-26, 26); y = R_.uniform(13, 46); z = float(hoehe(x, y)); az = abs(x) / (y + 13.); el = math.radians(17.5 + 62. * max(0., az - .04) + 2.2 * R_.normal()); zi = 1.9 + math.tan(el) * math.hypot(x, y + 13.); g = (zi - z) / 19.
            if .10 < g: kopie(ff[i % 3], (x, y, z - .15), R_.random() * 6, min(g, 1.1))
    if 'kraut' not in OHNE:
        fr = [farn_netz(i, m=laubmat(f'farn{i}', '#3f6420', '#7d9a3a', .4)) for i in (1, 2, 3)]
        for i in range(110):
            q = 1 if i % 2 else -1; y = R_.uniform(-12, -.6); x = q * (float(lerp(2.0, 4.05, glatt(-5.2, -2.6, y))) + R_.random() ** 1.5 * 3.4); kopie(fr[i % 3], (x, y, float(hoehe(x, y)) - .03), R_.random() * 6, R_.uniform(.6, 1.2))
        gm = laubmat('gras', '#3a5220', '#8a9a48', .35); gn = [gras_netz(i, m=gm) for i in (1, 2, 3)]; PG = [[], [], []]
        for i in range(900):      # Gras am Wegrand, auf den Böschungen und oben hinter der Mauer
            if i % 3: q = 1 if i % 2 else -1; y = R_.uniform(-13, -.3); x = q * (float(lerp(1.62, 3.9, glatt(-5.2, -2.6, y))) + abs(R_.normal()) * .8)
            else: x, y = R_.uniform(-8, 8), R_.uniform(.7, 5.)
            PG[i % 3].append((x, y, float(hoehe(x, y)) - .01, R_.random() * 6, R_.uniform(.7, 1.7)))
        [streuen(f'gras{i}s', gn[i], PG[i]) for i in range(3)]
        for i in range(60): x, y = R_.uniform(-7, 7), R_.uniform(.9, 6.); kopie(fr[i % 3], (x, y, float(hoehe(x, y)) - .03), R_.random() * 6, R_.uniform(.6, 1.3))
        for i, x in enumerate(np.linspace(-2.25, 2.25, 11)):      # Farn und langes Gras hinter der Mauerkrone, gegen den goldenen Himmel
            x += R_.normal() * .10; y = .56 + .08 * R_.random(); z = float(hoehe(x, y))
            if i % 2: kopie(fr[i % 3], (x, y, z + .04), R_.random() * 6, R_.uniform(.62, .85))
            for _ in range(3): kopie(gn[i % 3], (x + R_.normal() * .16, y - .02, z), R_.random() * 6, R_.uniform(2.0, 3.0))
    # Menschen
    figur_mat(); LE = []
    if 'leute' not in OHNE:
        SENFJ = [((.685, .096, .069), '#c08a2c'), ((.549, .075, .055), '#ab7a26')]
        for wer, lage, x, y, rz, sc in LEUTE: o, K = belebt(wer, lage, (x, y, max(float(hoehe(x, y)), .0 if y > -2.6 else -9.) + .004), math.pi - math.radians(rz), sc, SENFJ if wer == 'k0' else ()); LE.append((o, o.rotation_euler.z, K)); mov.append(o); vals += [(k, 'value') for k in K.values()]
        parent(link(bpy.data.objects.new('ruck', rucksack())), LE[4][0]); parent(link(bpy.data.objects.new('ruck2', rucksack('#2d6b74', '#1f4b52', .74))), LE[7][0]); ko = link(bpy.data.objects.new('koffer', koffer())); ko.location = (1.62, -4.95, float(hoehe(1.62, -4.95)) + .012); ko.rotation_euler.z = -.25
    P_ = punkte('p0', 'f0'); ma = np.ones(len(P_), bool); ma[ARM.ALLE[0]:ARM.ALLE[1]] = False; ma[4012:4948] = ma[591:1096] = False; me0, ix = teilnetz('p0', 'f0', ma, 'p0_rumpf'); einkleiden(me0, 'p0', ix); p0 = link(bpy.data.objects.new('p0', me0)); p0.shape_key_add(name='Basis'); KS = []
    for i in range(1, 8): k = p0.shape_key_add(name=f'f{i}'); k.data.foreach_set('co', punkte('p0', f'f{i}')[ix].astype(np.float32).ravel()); k.value = 0; KS.append(k); vals.append((k, 'value'))
    p0.location = (P0[0], P0[1], 0.); p0.rotation_mode = 'QUATERNION'; mov.append(p0); jm = jacke_p0(); me0.materials[0] = jm; hr, HK = haar_p0(); hr.location = p0.location; hr.rotation_mode = 'QUATERNION'; mov.append(hr); vals += [(k, 'value') for k in HK]; TE = []
    for nm, (i, j) in (('oberarm', ARM.OA), ('unterarm', ARM.UA)): ma = np.zeros(len(P_), bool); ma[i:j] = True; mm, ix = teilnetz('p0', 'f0', ma, 'p0_' + nm); einkleiden(mm, 'p0', ix); mm.materials[0] = jm; o = link(bpy.data.objects.new('p0_' + nm, mm)); o.rotation_mode = 'QUATERNION'; TE.append(o); mov.append(o)
    ha = link(bpy.data.objects.new('p0_hand', hand_netz())); ha.rotation_mode = 'QUATERNION'; mov.append(ha)
    # Film
    fm = film_basis_mat(); mb = [filmbild_mat(f'bild{i}', im) for i, im in enumerate(bim)]; ri_ = bpy.data.materials.new('randschrift'); kn = Kn(ri_); ti = kn.N.new('ShaderNodeTexImage'); ti.image = img_to_blender(randnummern(), 'randnummern', 'Non-Color'); kn.setz(farbe=(.016, .012, .010), rauh=.24, glut=kn.misch(1., ti.outputs[0], (1., .46, .08), 'MULTIPLY'), glutst=.0); RS = kn.b.inputs['Emission Strength']; tr_, mx_ = kn.N.new('ShaderNodeBsdfTransparent'), kn.N.new('ShaderNodeMixShader'); kn.L.new(ti.outputs[0], mx_.inputs[0]); kn.L.new(tr_.outputs[0], mx_.inputs[1]); kn.L.new(kn.b.outputs[0], mx_.inputs[2]); kn.L.new(mx_.outputs[0], next(n for n in kn.N if n.type == 'OUTPUT_MATERIAL').inputs[0])      # nur die Buchstaben, kein Kasten
    film = link(bpy.data.objects.new('film', film_netz(fm, [q[0] for q in mb], ri_))); film.rotation_mode = 'QUATERNION'; film.visible_diffuse = False; mov.append(film); film.shape_key_add(name='Basis'); FB = film.shape_key_add(name='biegung'); co = np.zeros(len(film.data.vertices) * 3, np.float32); film.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); co[:, 1] += film_biegung(co[:, 2]); FB.data.foreach_set('co', co.ravel()); vals.append((FB, 'value')); vals += [(q[1], 'default_value') for q in mb] + [(RS, 'default_value')]
    SW, SK = staubschleier(); vals += [(q, 'default_value') for q in SW]
    for c, dk, fl, _, _ in SK: mov.append(c); vals += [(dk, 'default_value'), (fl, 'default_value')]
    # Licht von oben: goldener Saum auf Köpfen und Schultern
    Mn = lambda *n: [o for o in bpy.data.objects if o.name.split('.')[0] in n]; leu = Mn('mensch', 'p0', 'p0_oberarm', 'p0_unterarm', 'p0_hand', 'p0_haar', 'film', 'ruck', 'ruck2', 'koffer')
    sa = area('saum', (0, 20., 12.4), (0, -7., 1.5), 7., 44000., (1., .55, .23), 2.5); p0t = Mn('p0', 'p0_oberarm', 'p0_unterarm'); licht_nur(sa, [o for o in leu if o not in p0t], 'saumziel'); schatten_nur(sa, leu, 'saumschatten'); vals.append((sa.data, 'energy')); sp = area('saum_p0', (0, 20., 12.4), (0, -7., 1.5), 7., 44000., (1., .55, .23), 2.5); licht_nur(sp, p0t, 'saumziel_p0'); schatten_nur(sp, leu, 'saumschatten_p0'); vals.append((sp.data, 'energy')); we_ = area('weglicht', (0, 8.6, 14.6), (0, -7., 1.4), 5.5, 9000., (1., .56, .24), 2.5); licht_nur(we_, Mn('vorn', 'vorplatz', 'bank', 'gras0s', 'gras1s', 'gras2s'), 'wegziel'); area('fuell', (0, -19, 9), (0, -2, 2), 12., 640., (.56, .70, 1.), 7.)
    dunst_f(su, 150., 18., (.20, .24, .32), (1.10, .58, .24), [m.name for m in (fe, be, nb, gs, es, nu, fm, ri_)] + ['himmelsblende', 'kabelschwarz', 'kabelgrau', 'zink', 'staub', 'regalkopf'] + [f'staubwolke{i}' for i in range(5)] + ['lampe_innen', 'lampe_glas', 'lampe_dunkel'] + [q[0].name for q in mb])
    for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'      # der Dunst leuchtet nur fürs Auge: sonst hält Cycles Wald, Mauer und Boden für Lampen, und die echten Lampen flimmern
    cam = camera(LENS_A, 2.8); mov.append(cam); vals += [(cam.data, 'lens'), (cam.data.dof, 'aperture_fstop'), (cam.data.dof, 'focus_distance'), (vs, 'exposure')]
    def pose(t):
        s.cycles.denoising_prefilter = os.environ.get('F_VORFILTER', 'ACCURATE')      # mit 'FAST' (run.py) körnt die starke Unschärfe hinter dem Film sichtbar
        p, wi, gi, L, fs, fo = kamera(t); blick(cam, p, wi, gi); cam.data.lens = L; cam.data.dof.aperture_fstop = fs; cam.data.dof.focus_distance = fo
        for i in range(NL): v = an(i, t); LI[i].energy = 120. * v; LA[i].color = (v, 0, 0, 1)
        va.default_value = 60. if t < T_AN[0] else (np.interp(t, T_AN, LY) if t < T_AN[-1] else -5. + (LY[-1] + 5) * (1 - s5(T_AN[-1], T_AN[-1] + .15, t))); vb.default_value = float(np.interp(t, T_AUS, LY)) if t > T_AUS[0] else 60. - (60. - LY[0]) * s5(T_AUS[0] - .1, T_AUS[0], t); vh.default_value = 1. if t < 57.28 else flacker(t); hb.default_value = 1 - s5(50.80, 51.10, t); hl.data.energy = 500. * (.45 * an(14, t) + .25 * an(13, t) + .18 * an(12, t) + .12 * an(11, t)); h2.data.energy = .41 * hl.data.energy; h3.data.energy = .024 * hl.data.energy
        sa.data.energy = 44000. * (1 - .74 * s5(60.75, 61.55, t)); sp.data.energy = 44000. * (1 - s5(60.75, 61.55, t)); wt = math.radians(tor(t)); TL.rotation_euler.z = -wt; TRe.rotation_euler.z = wt; vs.exposure = lerp(-10., BEL, s5(49.96, 50.02, t))
        zu = zucken(t); _, R0, T0 = p0_welt(t); W0 = Matrix(np.block([[R0, T0[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]).tolist()); p0.rotation_quaternion = hr.rotation_quaternion = W0.to_quaternion()
        for j, (o, rz, K) in enumerate(LE):
            ph = j * 2.1; o.rotation_euler = (math.radians(.22) * math.sin(t * .9 + ph), math.radians(.25) * math.sin(t * .7 + ph * 1.7), rz + math.radians(1.2) * math.sin(t * .45 + ph * .6)); K['beuge'].value = -.42 * zu + .30 * math.sin(t * 1.25 + ph); bl = sum(w * s5(a, a + .55, t) * (1 - s5(b, b + .7, t)) for jj, a, b, w in BLICKE if jj == j); K['dreh'].value = cl(bl + .16 * math.sin(t * .62 + ph * 1.3), -1, 1); K['nick'].value = -.40 * zu + .16 * math.sin(t * .8 + ph * 2.2) - .35 * s5(61.6, 62.6, t)
        staub_stellen(SW, SK, t - ZU1)
        u = u_arm(t); i = min(6, int(u)); q = u - i
        for k in range(7): KS[k].value = HK[k].value = (1 - q if k + 1 == i else 0.) + (q if k == i else 0.)
        (Ra, ta), (Rb, tb), _ = arm_lage(u)
        for o, R_l, tl in ((TE[0], Ra, ta), (TE[1], Rb, tb)): Mx = W0 @ Matrix(np.block([[R_l, tl[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]).tolist()); o.location = Mx.to_translation(); o.rotation_quaternion = Mx.to_quaternion()
        G, Rh, _ = griff(t); ha.location = G; ha.rotation_quaternion = Matrix(Rh.tolist()).to_quaternion(); Rf = film_dreh(t); film.rotation_quaternion = Matrix(Rf.tolist()).to_quaternion(); film.location = G + Rf @ np.array([-griff_x(t), 0, -GRIFF[1]]); FB.value = biegung(t)
        li = .13 + .87 * s5(61.50, 62.35, t)
        for q in mb: q[1].default_value = li
        RS.default_value = .55 * li
    pose.mov, pose.vals, pose.cam = mov, vals, cam; pose(A); print('Dreiecke', sum(sum(len(p.vertices) - 2 for p in m.polygons) for m in bpy.data.meshes), flush=True); return pose
