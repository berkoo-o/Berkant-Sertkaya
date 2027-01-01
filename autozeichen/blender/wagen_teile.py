# Zweiter Teil von wagen.py (wird dort eingelesen): Linien, Blechteile, Leuchten, Anbauteile, Innenraum, Ausgabe.
# ==================== Kabinenkarte wie in eis.js: u = Umfang t (0,5 Front, .75 Seite) in Metern, v = f ====================
def hochz(c, n): return np.sign(c) * np.abs(c) ** (2 / n)
_a = -PI / 2 + 2 * PI * np.arange(6001) / 6000; _q = st(.88 * hochz(np.cos(_a), 5.4), 2.06 * hochz(np.sin(_a), 5.4)); _s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))]); UM = _s[-1]
def TH(t): return np.interp(t, _s / UM, _a)                       # rechte Seite: t 0 … .5
def ob(a, f):                                                    # Punkt der rechten Kabinenhaut (Winkel a −90 … 90°, Höhe f)
    a, f = np.broadcast_arrays(np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(f, float))); c = np.maximum(np.cos(a), 0) ** (2 / N_); s = hochz(np.sin(a), N_); y = np.where(s > 0, -.62 + s * (kV(f) + .62), -.62 - s * (kH(f) + .62)); return st(c * (kB(f) + .02 * np.sin(PI * np.minimum(f, 1))), y, zu_z(y, f))
class KabKarte:
    def heben(s, F, uv): uv = np.asarray(uv, float).reshape(-1, 2); return ob(TH(uv[:, 0] / UM), uv[:, 1] / .46)
    def inv(s, P):
        f = zu_f(P[:, 1], P[:, 2]); A = kB(f) + .02 * np.sin(PI * np.minimum(f, 1)); B = np.where(P[:, 1] > -.62, kV(f) + .62, -.62 - kH(f)); a = np.arctan2(np.sign(P[:, 1] + .62) * (np.abs(P[:, 1] + .62) / B) ** (N_ / 2), (np.abs(P[:, 0]) / A) ** (N_ / 2)); return st(np.interp(a, _a, _s), f * .46)
KK = KabKarte()
kH_alt = lin([[0, -1.985], [.5, -1.86], [1, -1.60]])
def t_seite(y):                                                  # wie seite() in eis.js, auf rechts gespiegelt
    a, b = .06, .44
    for _ in range(30):
        m = (a + b) / 2; w = float(TH(m)); s = float(hochz(np.sin(w), N_)); q = -.62 + s * (.50 + .62) if s > 0 else -.62 - s * (-1.86 + .62)
        if q < y: a = m
        else: b = m
    return (a + b) / 2
FENSTER = [[-.10, .58, .10, .86, 0, .012], [-.93, -.20, .10, .86, 0, 0], [-1.50, -1.03, .20, .84, -.008, 0]]
def kk(t, f): return [t * UM, f * .46]
FP = [[kk(t_seite(y0), f0), kk(t_seite(y0) - s0, f1), kk(t_seite(y1) - s1, f1), kk(t_seite(y1), f0)] for y0, y1, f0, f1, s0, s1 in FENSTER]   # Scheiben im Kartenmaß

# ==================== Linien (rechte Seite, 3D auf der Haut) ====================
s3 = lambda P: KS.heben(haut, P); z3 = lambda P: KZ.heben(haut, P); r3 = lambda P: KR.heben(haut, P); h3 = lambda P: KH.heben(haut, P); v3 = lambda P: KV.heben(haut, P); auf = lambda K, P: K.heben(haut, K.inv(np.asarray(P, float)))
kab = lambda P: ob(np.radians(A_(P, float)[:, 0]), A_(P, float)[:, 1])
def rad_bogen(yw, a0, a1, n=60, r=RA): w = np.radians(np.linspace(a0, a1, n)); return s3(st(yw + np.cos(w) * r, R + np.sin(w) * r))
ZS = .256
DV = bogen([(.838, ZS), (.846, .40), (.862, .58), (.872, .72), (.866, .81), (.850, .865)]); TV = s3(DV)               # vordere Türfuge, dann über die Schulter bis zur Scheibe
DLO_U = lambda t0, t1, n=60: KK.heben(None, st(np.linspace(t0, t1, n) * UM, np.full(n, .058 * .46)))
t72, tB, tC = [float(np.interp(math.atan2(1, 1), _a, _s)) / UM] * 3
def t_bei(y, f=.058):
    a, b = .02, .48
    for _ in range(30):
        m = (a + b) / 2
        if ob(TH(m), f)[0, 1] < y: a = m
        else: b = m
    return (a + b) / 2
t72, tB, tC = t_bei(.70), t_bei(-.15, .5), t_bei(-1.045)
TV = np.vstack([TV, auf(KF, bogen([TV[-1], TV[-1] * .45 + DLO_U(t72, t72, 1)[0] * .55 + [.012, .012, .010], DLO_U(t72, t72, 1)[0]], 10))[1:]])
yB = float(DLO_U(tB, tB, 1)[0, 1]); TB = s3(bogen([(yB - .045, ZS), (yB - .042, .45), (yB - .032, .68), (yB - .012, .85), (yB - .002, .925)])); TB = np.vstack([TB, DLO_U(tB, tB, 1)])
TC = s3(bogen([(-.800, ZS), (-.838, .37), (-.905, .50), (-.985, .635), (-1.040, .77), (-1.050, .87), (-1.047, .93)])); TC = np.vstack([TC, DLO_U(tC, tC, 1)])
q0, q1, q2 = FP; tv, th = q0[3][0] / UM, q2[0][0] / UM
D_VORN = KK.heben(None, bogen([(q0[3][0] + .040, .058 * .46), (mi(q0[3][0], q0[2][0], .5) + .036, .48 * .46), (q0[2][0] + .016, .915 * .46)])); D_HINT = KK.heben(None, bogen([(q2[1][0] - .012, .915 * .46), (mi(q2[1][0], q2[0][0], .5) - .040, .52 * .46), (q2[0][0] - .075, .058 * .46 + .030), (q2[0][0] - .062, .058 * .46)])); D_OBEN = KK.heben(None, st(np.linspace(q0[2][0] + .016, q2[1][0] - .012, 80), np.full(80, .915 * .46)))
tV, tH = (q0[3][0] + .040) / UM, (q2[0][0] - .062) / UM
W_KANTE = auf(KF, kab(bogen([(68.5, .015), (64, .30), (57.5, .60), (50, .86), (44.5, .98)])))                       # Kante der Frontscheibe
FUSS = auf(KF, bogen([D_VORN[0], (D_VORN[0] + W_KANTE[0]) / 2 + [.004, .006, -.004], W_KANTE[0]]))
RINNE = z3(bogen([W_KANTE[-1][:2], (.546, -.25), (.552, -.7), (.546, -1.15), (.530, -1.50)]))                          # Dachrinne
H_KANTE = auf(KF, kab(bogen([(-52, 1.0), (-55, .92), (-57.5, .6), (-58.5, .3), (-59, .145)])))                          # Fuge neben der Heckscheibe
KLAPPE = r3(bogen([(.600, 1.004), (.606, .975), (.607, .93), (.605, .85), (.598, .74), (.588, .655)]))
HAUBE = z3(bogen([(.700, .860), (.722, 1.0), (.729, 1.2), (.722, 1.45), (.702, 1.66), (.655, 1.825)]))
HAUBE_H = z3(bogen([(0, 1.058), (.30, 1.046), (.50, 1.012), (.62, .950), (.700, .860)])); HAUBE_V = z3(bogen([(.655, 1.825), (.55, 1.895), (.30, 1.972), (0, 1.995)]))
# Rückleuchte und Scheinwerfer im Umlauf (u, z)
uK = float(KH.inv(r3([(.605, .90)]))[0, 0])
L_OBEN = bogen([(uK, .957), (.78, .957), (.95, .953), (1.10, .940), (1.225, .922)]); L_SPITZ = A_([(1.236, .913)]); L_UNTEN = bogen([(1.225, .904), (1.10, .880), (1.02, .842), (.955, .800), (.86, .781), (.74, .792), (.68, .826), (uK, .868)])
S_OBEN = bogen([(.34, .667), (.60, .686), (.85, .712), (1.02, .738), (1.135, .758)]); S_SPITZ = A_([(1.147, .757)]); S_UNTEN = bogen([(1.135, .748), (1.02, .702), (.90, .660), (.74, .634), (.55, .628), (.34, .643)])
def bei(L, u): i = int(np.argmin(np.abs(L[:, 0] - u))); return i
SA, SB = bei(S_OBEN, .90), bei(S_UNTEN, 1.02); LB = bei(L_UNTEN, 1.02)
def ueber(K, P): u = K.inv(np.vstack(P)); return K.heben(haut, bogen(list(u), 14))
VF = ueber(KV, [v3(S_UNTEN[SB:SB + 1]), s3([(1.640, .640), (1.612, .580), (YV + RA * math.cos(math.radians(36)), R + RA * math.sin(math.radians(36)))])]); HF = ueber(KH, [h3(L_UNTEN[LB:LB + 1]), s3([(-1.640, .770), (-1.612, .640), (YH - RA * math.cos(math.radians(36)), R + RA * math.sin(math.radians(36)))])])
ECK = ueber(KV, [HAUBE[-1:], (HAUBE[-1:] + v3(S_OBEN[SA:SA + 1])) / 2, v3(S_OBEN[SA:SA + 1])])                             # von der Haubenecke zum Scheinwerfer
sicke = lambda y0, y1: [(KF.inv(s3(st(np.linspace(y0, y1, 40), SICKE(np.linspace(y0, y1, 40))))), (-.040, -.027, -.016, -.007, -.0025, .0025, .007, .016, .027, .040))]
licht = lambda y0, y1: [(KF.inv(s3(st(np.linspace(y0, y1, 30), UNTEN(np.linspace(y0, y1, 30)) + d))), (-.036, -.024, -.014, -.006, 0., .006, .014, .024, .036)) for d in (.0,)]
def schulter(y0, y1):                                            # Reihen entlang der Schulter unter den Scheiben, damit der Lichtverlauf glatt bleibt
    a, b = sorted((t_bei(max(y0, -1.58)), t_bei(min(y1, .70)))); L = KF.inv(DLO_U(a, b, 60)); return [(L, tuple(-.007 - .0095 * k for k in range(8)))]
radkante = lambda yw, a0, a1: [(KF.inv(rad_bogen(yw, a0, a1, 50, RA + d)), (-.005, 0., .005)) for d in (.008,)] + [(KF.inv(rad_bogen(yw, a0, a1, 50, RA + d)), (0.,)) for d in (.020, .027, .034, .041, .052, .068, .088)]
P_ = lambda *L: np.vstack(L)

# ==================== Blech ====================
def blech():
    B = dict(beide=True)
    # Kotflügel vorn
    schnitt('lack', haut, KF, P_(TV, DLO_U(t72, tV, 24), FUSS, z3([(.660, .905)]), HAUBE, ECK[1:], v3(S_OBEN[SA + 1:]), v3(S_SPITZ), v3(S_UNTEN[:SB + 1]), VF, rad_bogen(YV, 36, 189.8), s3([(.928, ZS)])), linien=sicke(.86, 1.72) + radkante(YV, 40, 186), tief=.020, **B)
    griff = lambda y0, y1: ecken([(y0, .752), (y1, .744), (y1, .780), (y0, .788)], .0165)
    for a, b, g, y0, y1 in ((TV, TB, griff(.060, .265), -.02, .84), (TB, TC, griff(-.975, -.770), -1.03, .0)):
        t0, t1 = (t72, tB) if a is TV else (tB, tC); G = s3(g); schnitt('lack', haut, KF, P_(a, DLO_U(t0, t1), b[::-1], s3(dicht([(b[0, 1], ZS), (a[0, 1], ZS)], .03))), [G], linien=sicke(y0, y1) + schulter(y0, y1) + licht(max(y0, -.90), min(y1, .86)), **B)
        schnitt('lack', haut, KF, G, h=.008, spalt=.0026, rand=.004, fase=.003, **B); schnitt('dunkel', haut, KF, G, h=.03, spalt=-.004, tief=0, off=-.012, **B)
    # Seitenteil hinten mit C-Säule, Dachrahmen und A-Säule in einem Stück
    schnitt('lack', haut, KF, P_(TC, DLO_U(tC, tH, 30), D_HINT[::-1], D_OBEN[::-1], D_VORN[::-1], FUSS, W_KANTE, RINNE, z3([(.530, -1.535)]), H_KANTE, KLAPPE[:12], h3(L_OBEN), h3(L_SPITZ), h3(L_UNTEN[:LB + 1]), HF, rad_bogen(YH, 144, -9.8), s3([(-.905, ZS)])), linien=sicke(-1.62, -1.06) + schulter(-1.56, -1.07) + [(KF.inv(h3(st(np.linspace(uK + .02, 1.13, 40), np.linspace(.973, .960, 40)))), (-.021, -.014, -.007, 0., .007, .014, .021))] + radkante(YH, -6, 140), h=.013, tief=.018, **B)
    # Schweller
    sch = [(-.899, ZS), (.921, ZS), (.930, .235), (.900, .168), (-.880, .168), (-.908, .235)]; schnitt('schwarz_glanz', haut, KS, ecken(sch, .012), h=.025, tief=.02, **B)
    # Haube, Dach
    hh = P_(HAUBE_H, HAUBE[1:], HAUBE_V[1:]); ganz = P_(hh, (hh * [-1, 1, 1])[::-1][1:-1]); yy = np.linspace(1.04, 1.93, 40); xc = mi(.47, .36, ss(1.0, 1.95, yy)); schnitt('lack', haut, KZ, ganz, h=.018, linien=[(st(s * xc, yy), (-.014, -.005, .005, .014)) for s in (-1, 1)], tief=.02)
    wo = P_(W_KANTE[-1:], auf(KZ, bogen([W_KANTE[-1], (.40, .028, 1.40), (.2, .052, 1.40), (0, .058, 1.41)]))[1:]); dv = P_(RINNE, z3(bogen([(.530, -1.500), (.3, -1.512), (0, -1.516)]))[1:]); r = P_(wo[::-1], dv[1:]); schnitt('lack', haut, KZ, P_(r, (r * [-1, 1, 1])[::-1][1:-1]), h=.022, spalt=.003)
    # Frontscheibe, Wasserkasten
    un = kab(np.array([(a, .022) for a in np.linspace(68.5, 90, 24)])); f = P_(un[::-1], W_KANTE, wo[1:]); F = P_(f, (f * [-1, 1, 1])[::-1][1:-1]); schnitt('glas_vorn', kabine, KZ, F, h=.03, spalt=.004, tief=.006); 
    c = P_(HAUBE_H, z3([(.660, .905)]), W_KANTE[:1], un); schnitt('schwarz', haut, KZ, P_(c, (c * [-1, 1, 1])[::-1][1:-1])if False else c, h=.02, off=-.006, **B)
    # Fensterband: schwarze Rahmen mit Fuge in der B-Säule, darin die Scheiben bündig auf oben()
    R3 = [ecken(q, .020) for q in FP]; mB = t_bei(-.15, .5) * UM; ob_, un_ = .915 * .46, .058 * .46; dl = lambda P: KK.inv(P)
    vorn = P_([(mB, ob_)], [(mB, un_)], dl(DLO_U(tB, tV, 40))[1:], dl(D_VORN)[1:], [(u, ob_) for u in np.linspace(q0[2][0], mB, 20)[1:-1]]); hint = P_([(mB, un_)], [(mB, ob_)], [(u, ob_) for u in np.linspace(mB, q2[1][0], 30)[1:-1]], dl(D_HINT), dl(DLO_U(tH, tB, 40))[1:-1])
    schnitt('schwarz_glanz', glas, KK, vorn, [R3[0]], h=.02, off=-.0008, spalt=.0015, **B); schnitt('schwarz_glanz', glas, KK, hint, R3[1:], h=.02, off=-.0008, spalt=.0015, **B)
    for q in R3: schnitt('glas', glas, KK, q, h=.022, spalt=.0032, fase=.0012, tief=.005, off=0., **B); schnitt('gummi', glas, KK, ein_ring(q, -.004), [ein_ring(q, .007)], h=.02, spalt=0, off=-.0035, tief=.02, **B)
    # Zierleiste am Fensterfuß (gebürstetes Metall) und Dichtlippe
    L = DLO_U(t_bei(-1.62), tV - .004, 120); n = norm(glas, L); rohr('metall', L + n * .0015, np.concatenate([np.linspace(.0015, .0052, 6), np.full(108, .0052), np.linspace(.0052, .0015, 6)]), 8, True, (.55, 1.0)); rohr('gummi', L + n * .001 + [0, 0, .0085], .0036, 6, True)
def ein_ring(q, d):                                              # Umriss im Kartenmaß um d nach innen (Schwerpunkt-treu, für schmale Dichtungen)
    q = sauber(np.asarray(q, float)); q = q if flaeche2(q) > 0 else q[::-1]; t = np.roll(q, -1, 0) - q; t /= np.linalg.norm(t, axis=1, keepdims=True); n1 = st(-t[:, 1], t[:, 0]); n0 = np.roll(n1, 1, 0); s = n0 + n1; s /= np.maximum((s * s).sum(1, keepdims=True), .5) / 2; return q + s * d

# ==================== Heck ====================
NEIG, MITTE = -.10, A_([0, -2.062, .752])
def schild(u, h, v): c, s = math.cos(NEIG), math.sin(NEIG); return MITTE + A_([u, h * c - v * s, h * s + v * c])       # Kennzeichenebene: u quer, h nach vorn, v hoch
def gross(P): P = np.asarray(P, float); return P_(P, (P * ([-1, 1, 1] if P.shape[1] == 3 else [-1, 1]))[::-1])
BAND = bogen([(0, .9445), (.30, .9445), (.42, .947), (.52, .953), (.594, .957)]); BANDU = bogen([(.594, .869), (.54, .878), (.47, .900), (.39, .9115), (.30, .9135), (0, .9135)])
def heck_():
    # Klappe mit Mulde für das Kennzeichen und Ausschnitt für das Lichtband
    kl = KLAPPE; zk = kl[:, 2]; ob_k = r3(st(np.linspace(0, .600, 24), 1.004 + 0 * np.arange(24))); un_k = r3(bogen([(.560, .6265), (.40, .6245), (0, .6235)])); e = r3(ecken([(.595, .72), (.586, .6265), (.45, .6245)], [0, .030, 0])); mul = ecken([(-.418, .652), (.418, .652), (.418, .8935), (-.418, .8935)], .030)
    BA = P_(BAND, [(.6065, .9575)]); BU = P_([(.6060, .8685)], BANDU); lb = P_(BA, BU, (BU * [-1, 1])[::-1][1:], (BA * [-1, 1])[::-1][:-1]); bo, bu_ = r3(BA), r3(BU); kn = [(st(np.linspace(-.59, .59, 60), .9695 + 0 * np.arange(60)), (-.003, .002, .007, .012, .018))]
    o = P_(ob_k, kl[(zk < 1.002) & (zk > .9585)], bo[::-1]); schnitt('lack', haut, KR, P_(o, (o * [-1, 1, 1])[::-1][1:-1]), h=.012, linien=kn, fase=.0022, tief=.026, rand=.007)
    r = P_(bu_[::-1], kl[(zk < .867) & (zk > .725)], e[1:-1], un_k); schnitt('lack', haut, KR, P_(r, (r * [-1, 1, 1])[::-1][1:-1]), [mul], h=.014, fase=.0026, tief=.030, rand=.007)
    m = ecken([(-.424, -.112), (.424, -.112), (.424, .147), (-.424, .147)], .036); c = A_([schild(u, .0125, v) for u, v in m]); N = np.tile(schild(0, -1, 0) - MITTE, (len(c) + 1, 1)); lege('lack', P_(c.mean(0)[None], c), N, A_([(0, 1 + i, 1 + (i + 1) % len(c)) for i in range(len(c))]), False)
    # Leuchten: Gehäuse, Lichtleisten, Scheibe
    La = P_(L_OBEN, L_SPITZ, L_UNTEN); zeilen = lambda A, B, u: [(st(u, mi(np.interp(u, A[:, 0], A[:, 1]), np.interp(u, B[:, 0], B[:, 1]), k)), (0.,)) for k in (.07, .18, .34, .5, .66, .82, .93)]
    lbz = zeilen(gross(BA)[::-1] if False else P_((BA * [-1, 1])[::-1], BA), P_(BU * [-1, 1], BU[::-1]), np.linspace(-.603, .603, 90)); schnitt('lens_rot', haut, KH, La, h=.012, tief=.010, beide=True, linien=zeilen(L_OBEN, L_UNTEN[::-1], np.linspace(uK + .003, 1.20, 40))); schnitt('lampe', haut, KH, La, h=.03, spalt=.001, off=-.036, tief=0, beide=True); schnitt('lens_rot', haut, KR, lb, h=.014, spalt=.0015, tief=.010, linien=lbz); schnitt('lampe', haut, KR, lb, h=.03, off=-.030, spalt=.0005, tief=0)
    wand('lampe', KH, La, -.004, -.036, True); wand('lampe', KR, lb, -.004, -.030, False)
    lr = ('led_rueck_r', 'led_rueck_l'); o = .010
    for K, L, d, kw in ((KR, BAND, -.0155, {}), (KH, L_OBEN, -.0155, {})):   # durchgehende Linie
        a = L + [0, d + .0035]; b = L + [0, d - .0035]
        if K is KH: a = P_(a[:-3]); b = P_(b[:-3])
        else: a, b = a[:-1], b[:-1]
        schnitt(lr, haut, K, P_(a, b[::-1]), h=.01, spalt=0, off=-o, tief=.010, fase=.001, rand=.012, beide=True)
    u = bogen([(uK + .012, .882), (.69, .843), (.745, .809), (.86, .799), (.945, .816), (1.005, .855), (1.08, .893), (1.17, .908)]); t = np.gradient(u, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = st(-t[:, 1], t[:, 0]); schnitt(lr, haut, KH, P_(u + n * .0034, (u - n * .0034)[::-1]), h=.01, spalt=0, off=-o, tief=.010, fase=.001, rand=.010, beide=True)
    for i, uu in enumerate(np.linspace(.735, .945, 8)): z0 = .826 if i > 0 else .838; schnitt(('led_brems_r', 'led_brems_l'), haut, KH, ecken([(uu - .0085, z0), (uu + .0045, z0), (uu + .0085, .900), (uu - .0045, .900)], .002), h=.02, spalt=0, off=-.018 - .001 * (i % 2), tief=.012, fase=.0015, rand=.02, beide=True)
    schnitt(('led_blink_r', 'led_blink_l'), haut, KH, bandn(bogen([(.715, .9185), (.86, .917), (1.0, .912)]), .0050), h=.02, spalt=0, off=-.016, tief=.012, fase=.0012, rand=.015, beide=True)
    # Stoßfänger, Einsatz, Diffusor
    ens = [(0, .372), (.56, .372), (.605, .362), (.690, .215), (.703, .172)]; bu = P_(h3(st(np.linspace(0, .52, 16), .6195 + 0 * np.arange(16))), h3(KH.inv(r3(ecken([(.45, .6200), (.590, .6225), (.599, .72)], [0, .032, 0])))[1:-1]), auf(KH, KLAPPE[::-1][5:22] + [.0, 0, 0]), h3(L_UNTEN[::-1][:len(L_UNTEN) - LB]), HF[1:], rad_bogen(YH, 144, 190, 24), s3([(-1.632, .205), (-1.648, .182)]), h3([(1.0, .174), (.80, .172)]), h3(dicht(ens, .03)[::-1])); lo = []
    for s in (-1, 1):
        for x in (.235, .660): lo.append(st(s * (x + .0125 * np.cos(np.linspace(0, 2 * PI, 25)[:-1])), .492 + .0125 * np.sin(np.linspace(0, 2 * PI, 25)[:-1])))
    kante = [(st(np.linspace(-1.02, 1.02, 70), .428 + 0 * np.arange(70)), (-.010, 0, .010)), (st(np.linspace(-1.04, 1.04, 130), .598 + 0 * np.arange(130)), (-.060, -.046, -.035, -.026, -.019, -.013, -.007, -.001, .005, .011, .018, .027, .038))]; schnitt('lack', haut, KH, P_(bu, (bu * [-1, 1, 1])[::-1][1:-1]), lo, h=.017, tief=.022, fase=.0022, rand=.007, linien=kante)
    for q in lo: schnitt('lack', haut, KH, q, h=.005, spalt=.0014, fase=.0012, rand=.0033, tief=.01)
    aus = KH.inv(KR.heben(haut, ein_ring(ROHR, -.0012))); E = A_(ens); boden = h3(st(np.linspace(.690, 0, 24), .172 + 0 * np.arange(24))); ei = P_(h3(dicht(E, .03)), boden); schnitt('schwarz_glanz', haut, KH, P_(ei, (ei * [-1, 1, 1])[::-1][1:-1]), [aus, aus * [-1, 1]], h=.02, off=-.004, fase=.003, tief=.03)
    for x in (-.27, -.09, .09, .27): finne(x)
    for s in (1, -1): endrohr(s)
    schnitt('reflektor', haut, KH, ecken([(.735, .412), (.925, .412), (.932, .430), (.742, .430)], .006), h=.02, off=.0014, tief=.006, rand=.006, beide=True); schnitt('dunkel', haut, KH, ecken([(.727, .406), (.931, .406), (.940, .436), (.734, .436)], .008), h=.03, off=.0004, tief=.004, rand=.01, beide=True)
    # Heckscheibe mit schwarzem Rand und Heizfäden
    un_g = kab([(a, .150) for a in np.linspace(-59, -90, 24)]); ob_g = kab([(a, .93) for a in np.linspace(-90, -55, 24)]); hk = kab(bogen([(-55, .93), (-57.5, .6), (-58.5, .3), (-59, .150)])); g = P_(un_g, ob_g[1:], hk[1:-1]); G = P_(un_g, (un_g * [-1, 1, 1])[::-1][1:], (hk * [-1, 1, 1])[::-1][1:], (ob_g * [-1, 1, 1])[::-1][1:], ob_g[1:], hk[1:-1]); G2 = KR.inv(G)
    i_ = ecken([(-.500, 1.070), (.500, 1.070), (.452, 1.300), (-.452, 1.300)], .035); schnitt('schwarz_glanz', kabine, KR, G2, [i_], h=.02, spalt=.0035, tief=.008); schnitt('glas_heck', kabine, KR, i_, h=.03, spalt=-.0005, off=-.0003, tief=0)
    for z in np.linspace(1.088, 1.282, 11): P = KR.heben(kabine, st(np.linspace(-1, 1, 24) * mi(.492, .452, (z - 1.07) / .23), z + 0 * np.arange(24))); rohr('heizdraht', P + norm(kabine, P) * -.0016, .00055, 4)
    wischer(); spoiler()
def bandn(u, d): t = np.gradient(u, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = st(-t[:, 1], t[:, 0]); return P_(u + n * d, (u - n * d)[::-1])
def wand(mat, K, umr, o0, o1, beide):                              # Schacht: senkrechte Wand entlang eines Umrisses zwischen zwei Tiefen
    q = sauber(np.asarray(umr, float)); P = K.heben(haut, q); n = norm(haut, P); gitter(mat, np.stack([P + n * o0, P + n * o1]), beide, (False, True))
def finne(x):                                                    # schmale Finne, nur nach hinten, endet über der Unterkante
    z = np.linspace(.186, .330, 16); P = KR.heben(haut, st(np.full(16, x), z)); a = P + [0, .008, 0]; k = np.sin(np.linspace(.0, 1, 16) * PI) ** .45 * .020; b = P - st(0 * k, k, 0 * k)
    for s in (-1, 1): gitter('schwarz_glanz', np.stack([a + [s * .0055, 0, 0], b + [s * .0036, 0, 0]]), um=s < 0)
    gitter('schwarz_glanz', np.stack([b + [.0036, 0, 0], b + [.0018, -.0012, 0], b + [-.0018, -.0012, 0], b + [-.0036, 0, 0]]))
ROHR = ecken([(.394, .240), (.536, .240), (.543, .288), (.401, .288)], .020)
def endrohr(s):                                                  # Blende folgt der Fläche des Einsatzes und steht nur 5 mm vor
    o = ROHR; m = o.mean(0); y0 = KR.heben(haut, o)[:, 1]
    def ring(d, vor): return st(s * (m[0] + (o[:, 0] - m[0]) * (1 - d / .071)), y0 - vor if vor > -.05 else 0 * y0 - 1.90, m[1] + (o[:, 1] - m[1]) * (1 - d / .024))
    V = [ring(d, v) for d, v in ((0, -1), (0, .0025), (.0006, .0042), (.0022, .0052), (.0040, .0044), (.0048, .0020), (.0055, -.045))]; gitter('chrom', V, zu=(False, True), um=s < 0); gitter('dunkel', [ring(.0056, -.044), ring(.0235, -.044)], zu=(False, True), um=s < 0)
def wischer():
    g = lambda x, z, d: (lambda P: P + norm(kabine, P) * d)(KR.heben(kabine, A_([(x, z)])))[0]; p = g(.03, 1.040, 0); n = norm(kabine, p[None])[0]
    drehk('schwarz', [(.0215, -.004), (.0215, .012), (.0195, .0150), (.0155, .0165), (0, .0170)], p, n, 32); drehk('schwarz_glanz', [(.0085, .0168), (.0078, .0190), (0, .0194)], p, n, 24)
    P = [g(.03 + .30 * k, 1.040 + .040 * k ** .8, d) for k, d in zip(np.linspace(0, 1, 16), np.interp(np.linspace(0, 1, 16), [0, .15, .5, 1], [.013, .018, .020, .019]))]; rohr('schwarz', bogen(P, 3), np.linspace(.0105, .0055, 46), 10, flach=(1.0, .62))
    q = np.linspace(.115, .455, 28); B = [g(x, 1.040 + .040 * ((max(x, .03) - .03) / .30) ** .8 if False else 1.0535 + .078 * (x - .115), 0) for x in q]; B = A_(B); nn = norm(kabine, B); k = np.sin(np.linspace(.03, .97, 28) * PI) ** .35
    rohr('schwarz', B + nn * .0125, .0052 * k, 8, flach=(.8, 1)); rohr('gummi', B + nn * .0045, .0040 * k, 6, flach=(1.5, .5)); c = g(.33, 1.0705, .0165); kiste('schwarz', (.034, .012, .016), c, .004, (.35, 0, .0))
def spoiler():
    X = np.sin(np.linspace(-1, 1, 65) * PI / 2) * .560; V = []
    for x in X:
        a = abs(x) / .560; ye = -1.768 + .035 * a ** 2 + .075 * a ** 9; y = np.array([-1.505, -1.54, -1.59, -1.64, -1.69, -1.73]); y = -1.505 + (y + 1.505) / (-.225) * (ye + .018 + 1.505) * -1 if False else np.linspace(-1.506, ye + .010, 9); z = dach_z(x, y) + .0065 * ss(-1.60, -1.76, y); zz = z[-1]; d = mi(.020, .015, a)
        oben = list(zip(y, z)); hinten = [(ye + .003, zz - .0020), (ye, zz - .0065), (ye + .0015, zz - d * .75), (ye + .006, zz - d)]; f = .945 - .02 * a; yg = float(KR.heben(kabine, A_([(x * .97, 1.352 - .03 * a ** 2)]))[0, 1]); zg = 1.352 - .03 * a ** 2; unten = [(mi(ye, yg, .45), mi(zz - d, zg, .30)), (yg - .012, zg + .010), (yg + .010, zg)]
        V.append([(x, *q) for q in oben + hinten + unten + [(-1.52, z[0] - .035), (-1.506, z[0] - .012)]])
    V = A_(V); gitter('lack', V, zu=(False, True)); 
    for e, u in ((0, False), (-1, True)): c = V[e]; m = c.mean(0); gitter('lack', [c, np.tile(m, (len(c), 1))], zu=(False, True), um=u)
    # dritte Bremsleuchte unter der Abrisskante, Finnen an den Seiten der Scheibe
    P = A_([(x, -1.768 + .035 * (abs(x) / .560) ** 2 + .0004, float(dach_z(x, -1.758)) - .0065) for x in np.linspace(-.17, .17, 24)]); kist = [(-.0012, .0032), (-.0022, 0), (-.0012, -.0042), (.004, -.0042), (.004, .0032)]; gitter('dunkel', [[p + [0, a * 1.0, b * 1.5] for a, b in kist] for p in P], zu=(False, True)); gitter('led_brems3', [[p + [0, a - .0010, b * .85] for a, b in kist] for p in P[1:-1]], zu=(False, True))
    f = np.linspace(.30, .955, 22); L = auf(KF, kab(st(np.interp(f, [.15, .6, .92, 1], [-60.5, -59, -56.5, -54]), f))); h = .050 * ss(.28, .95, f); n = norm(kabine, L); aussen = L + [.004, 0, 0]; r = aussen + st(-.10 * h, -h, .10 * h)
    gitter('schwarz_glanz', [L + n * -.004 + [.010, .012, 0], aussen + [.004, 0, .001], r + [.0015, .001, 0], r + [-.0015, .001, 0], L + n * -.004 + [-.006, 0, 0]], True)

# ==================== Front ====================
def front_():
    So = P_(S_OBEN, S_SPITZ, S_UNTEN); vo = P_(HAUBE_V[::-1], ECK[1:], v3(S_OBEN[:SA][::-1]), v3(S_UNTEN[SB:][::-1])if False else v3(S_UNTEN[::-1][:len(S_UNTEN) - SB]), VF[1:], rad_bogen(YV, 36, -10, 24), s3([(1.651, .215)]), v3([(.950, .185), (.930, .175)]), v3(st(np.linspace(.9, 0, 20), .172 + 0 * np.arange(20))))
    sl = [(-.30, .652), (.30, .652), (.30, .674), (-.30, .674)]; gr = [(-.50, .285), (.50, .285), (.585, .468), (-.585, .468)]; lu = [(.765, .300), (.885, .325), (.905, .520), (.835, .520)]; H = [ecken(sl, .009), ecken(gr, .035), ecken(lu, .022), ecken(lu, .022) * [-1, 1]]
    lo = [st(s * (x + .0125 * np.cos(np.linspace(0, 2 * PI, 25)[:-1])), .535 + .0125 * np.sin(np.linspace(0, 2 * PI, 25)[:-1])) for s in (-1, 1) for x in (.44, .70)]; schnitt('lack', haut, KV, P_(vo, (vo * [-1, 1, 1])[::-1][1:-1]), H + lo, h=.02, tief=.024, fase=.0022)
    for q in lo: schnitt('lack', haut, KV, q, h=.005, spalt=.0014, fase=.0012, rand=.0033, tief=.01)
    for q in H: schnitt('dunkel', haut, KV, q, h=.05, spalt=-.006, off=-.040, tief=0); schnitt('schwarz_glanz', haut, KV, q, [ein_ring(q, .010 if len(q) and abs(q[:, 1]).max() < .6 else .004)], h=.03, spalt=.002, off=-.005, tief=.03)
    for i, z in enumerate(np.linspace(.312, .445, 6)): b = np.interp(z, [.285, .468], [.488, .572]); schnitt('schwarz_glanz', haut, KV, bandn(st(np.linspace(-b, b, 40), z + 0 * np.arange(40)), .0055), h=.02, spalt=0, off=-.012, tief=.02, rand=.02)
    for z in (.36, .42, .47): schnitt('schwarz_glanz', haut, KV, bandn(st(np.linspace(np.interp(z, [.3, .52], [.765, .835]), np.interp(z, [.325, .52], [.885, .905]), 8), z + 0 * np.arange(8)), .006), h=.02, spalt=0, off=-.012, tief=.02, rand=.02, beide=True)
    # Scheinwerfer: Gehäuse, zwei Projektoren, Tagfahrlicht-Winkel, Blinker, klare Scheibe
    schnitt('lens_klar', haut, KV, So, h=.012, tief=.008, beide=True); schnitt('lampe', haut, KV, So, h=.03, spalt=.001, off=-.042, tief=0, beide=True); wand('lampe', KV, So, -.004, -.042, True); L = P_(bogen([(1.115, .7475), (1.02, .7225), (.85, .6975), (.60, .6735), (.375, .6570)])); schnitt(('led_stand_r', 'led_stand_l'), haut, KV, bandn(L, .0042), h=.02, spalt=0, off=-.010, tief=.012, fase=.001, rand=.012, beide=True)
    schnitt(('led_blink_r', 'led_blink_l'), haut, KV, bandn(bogen([(.985, .6985), (.90, .6735), (.76, .6470), (.62, .6385)]), .0032), h=.02, spalt=0, off=-.012, tief=.010, fase=.001, rand=.012, beide=True)
    for u, z in ((.545, .6535), (.665, .6605), (.785, .6700)): P = KV.heben(haut, A_([(u, z)])); n = norm(haut, P)[0]; n = n * [.55, 1, 0]; n /= np.linalg.norm(n); p = P[0] - n * .030; drehk('metall', [(.0165, -.010), (.0172, .008), (.0160, .010), (.0145, .006)], p, n, 28, True); drehk(('led_schein_r', 'led_schein_l'), [(.0145, .004), (.0125, .0095), (.0075, .0125), (0, .0135)], p, n, 28, True)

# ==================== Anbauteile, Innenraum, Unterseite, Schnee ====================
def anbau():
    # Außenspiegel: Schale in Wagenfarbe, unten schwarz, Blinkerstreifen, Glas, Fuß auf der Türschulter
    n = 40; W = np.linspace(0, 2 * PI, n, endpoint=False); u = np.linspace(0, 1, 26); V = []
    for q in u:
        s = (1 - np.abs(2 * q - .98).clip(0, 1) ** 3.4) ** (1 / 2.6); s = max(s, .02); c, si = np.cos(W), np.sin(W); y = hochz(c, 2.6) * np.where(c > 0, .074, .040) * s; z = hochz(si, 2.8) * mi(.060, .050, q) * s; V.append(st(.850 + .205 * q, .742 + y - .035 * q ** 1.5, .985 + z + .012 * q))
    V = A_(V); tr = np.sin(W) > -.42; idx = [i for i in np.roll(np.arange(n), 8) if tr[i]]; jdx = [i for i in np.roll(np.arange(n), 8 + 0) if not tr[i]]; a = int(np.where(~tr)[0][0]); b = int(np.where(~tr)[0][-1]); rot_ = [(b + 1 + i) % n for i in range(n - (b - a + 1))]; sw = [(a - 1 + i) % n for i in range(b - a + 3)]
    gitter('lack', V[:, rot_], True, um=True); gitter('schwarz_glanz', V[:, sw], True, um=True); bl = V[7:25, int(n * .985) % n] + [0, .0012, 0]; rohr(('led_blink_r', 'led_blink_l'), bl, .0036, 6, True, (.5, 1.1))
    q = np.linspace(28, 158, 26); u2 = np.linspace(.06, .93, 24); sn = []
    for a_ in u2:
        k = a_ * 25; i0 = min(int(k), 24); A = mi(V[i0], V[i0 + 1], k - i0); ang = np.degrees(W); P = np.stack([np.interp(q, ang, A[:, c]) for c in range(3)], 1); d = np.sqrt(np.clip(np.minimum((q - 28 - 9 * rausch(a_ * 5, 1.)) / 34, (158 + 7 * rausch(a_ * 6, 4.) - q) / 26), 0, 1)) * math.sqrt(min(1, max(0, (a_ - .06) / .14), max(0, (.93 - a_) / .14))); sn.append(P + st(0 * d, 0 * d, 1 + 0 * d) * (-.0015 + .0115 * d * (1 + .25 * rausch(a_ * 9, q / 14)))[:, None])
    gitter('schnee', sn, True, um=True)
    gl = ecken([(.873, .940), (1.030, .955), (1.032, 1.036), (.876, 1.032)], .028); cc = gl.mean(0); yy = .6985 - .06 * (gl[:, 0] - .95); lege('spiegel', P_([[*[cc[0]], .6985, cc[1]]], st(gl[:, 0], yy, gl[:, 1])), np.tile([-.06, -1, 0.], (len(gl) + 1, 1)), A_([(0, 1 + i, 1 + (i + 1) % len(gl)) for i in range(len(gl))]), True)
    rohr('schwarz_glanz', bogen([(.768, .735, .905), (.800, .738, .922), (.850, .742, .940), (.905, .742, .950)], 6), np.linspace(.024, .020, 19), 14, True, (1.35, .55))
    # Haifischflosse
    V = []; w = np.linspace(0, 2 * PI, 33)[:-1]                       # geschlossene Ringe von unten nach oben: flache Nase, steile, leicht hohle Rückkante
    for q in np.linspace(0, 1, 15) ** .85:
        a = -1.292 - .118 * q ** 1.25; e = -1.452 + .020 * math.sin(q * PI * .8) * (1 - .4 * q); m, l = (a + e) / 2, (a - e) / 2; b = .0205 * (1 - q ** 2.2) ** .55 + .0022
        y = m + l * np.cos(w); f = (1 + np.cos(w)) / 2; x = b * np.sin(w) * (1 - .55 * f ** 1.5); V.append(st(x, y, np.array([float(dach_z(0., v)) for v in y]) * (1 - q) + float(dach_z(0., -1.40)) * q - .004 + .056 * q))
    V.append(np.tile(V[-1].mean(0) + [0, 0, .0012], (32, 1))); V = A_(V)
    gitter('schwarz_glanz', V, zu=(False, True), um=(np.cross(V[4][1] - V[4][0], V[5][0] - V[4][0]) @ (V[4][0] - V[4].mean(0))) < 0)
    # Wischer vorn
    for x0, l in ((-.52, .60), (.06, .52)): q = np.linspace(0, 1, 20); P = KZ.heben(kabine, st(x0 + l * q, .925 - .018 * q + .030 * np.sin(q * PI) - .10 * np.maximum(np.abs(x0 + l * q) - .35, 0))); nn = norm(kabine, P); rohr('gummi', P + nn * .008, .0055, 6); rohr('schwarz', (P + nn * .018)[4:14], .0060, 6)
def radhaus(yw):
    w = np.radians(np.linspace(-14, 194, 73)); r = .371; X = np.linspace(.560, .872, 14); gitter('dunkel', [st(x + 0 * w, yw + np.cos(w) * (r + .012 * (i % 2 == 1) * (0 < i < 13)), R + np.sin(w) * (r + .012 * (i % 2 == 1) * (0 < i < 13))) for i, x in enumerate(X)], True); gitter('dunkel', [st(.560 + 0 * w, yw + np.cos(w) * r, R + np.sin(w) * r), st(.560 + 0 * w, yw + np.cos(w) * .02, R + np.sin(w) * .02)], True)
def innenraum():
    B = dict(beide=True)
    # dunkle Haut hinter den Fugen
    v = lambda y, z: KF.inv(s3([(y, z)]))[0]; hint = P_([v(-1.50, .30)], [v(-1.50, .92)], KF.inv(DLO_U(t_bei(-1.5), t_bei(.72), 40) - [0, 0, .012]), [v(.86, .86)], KF.inv(z3([(.70, .90), (.70, 1.55)])), [v(1.55, .45)], KF.inv(rad_bogen(YV, 25, 189, 40, RA + .004)), KF.inv(s3([(.90, .175), (-.88, .175)])), KF.inv(rad_bogen(YH, -9, 155, 40, RA + .004)))
    schnitt('dunkel', haut, KF, hint, h=.045, spalt=0, off=-.0165, tief=0, rand=.03, **B); w = A_([(-1.18, .16), (1.18, .16), (1.18, .60), (1.12, .965), (-1.12, .965), (-1.18, .60)]); w2 = A_([(-1.10, .16), (1.10, .16), (1.16, .58), (1.20, .70), (0.9, .735), (-.9, .735), (-1.20, .70), (-1.16, .58)])
    schnitt('dunkel', haut, KH, w, h=.05, spalt=0, off=-.052, tief=0, rand=.04); schnitt('dunkel', haut, KV, w2, h=.05, spalt=0, off=-.056, tief=0, rand=.04); schnitt('dunkel', haut, KZ, [(-.74, .90), (.74, .90), (.72, 1.70), (.60, 1.90), (-.60, 1.90), (-.72, 1.70)], h=.05, spalt=0, off=-.024, tief=0, rand=.04)
    schnitt('innen', haut, KZ, [(-.57, .02), (.57, .02), (.58, -1.52), (-.58, -1.52)], h=.05, spalt=0, off=-.024, tief=0, rand=.05); schnitt('innen', haut, KR, [(-.62, .99), (.62, .99), (.62, 1.03), (-.62, 1.03)], h=.03, spalt=0, off=-.02, tief=0, rand=.05)
    # A- und C-Säule von innen
    for L0, L1 in ((D_VORN, W_KANTE), (D_HINT, None)): m = min(len(L0), len(W_KANTE)) if L1 is not None else len(L0); a = L0[np.linspace(0, len(L0) - 1, 20).astype(int)]; b = L1[np.linspace(0, len(L1) - 1, 20).astype(int)] if L1 is not None else kab(st(np.linspace(-56, -59, 20), np.linspace(.93, .10, 20))); gitter('innen', [a * [.975, 1, .995], b * [.965, 1, .99]], True)
    # Boden, Wände, Armaturenbrett, Sitze, Lenkrad, Hutablage
    kiste('innen', (1.42, 2.7, .05), (0, -.45, .30), .01); kiste('innen', (1.30, .46, .30), (0, .60, .80), .07, k=2); kiste('innen', (.40, .20, .10), (-.36, .50, .945), .04, k=2); kiste('innen', (1.40, .62, .03), (0, -1.66, .925), .01)
    for s in (-1, 1): kiste('innen', (.05, 2.3, .56), (s * .745, -.45, .63), .02)
    for x in (-.36, .36): kiste('sitz', (.48, .50, .16), (x, -.05, .50), .06, (.12, 0, 0), k=2); kiste('sitz', (.46, .13, .62), (x, -.36, .86), .055, (.24, 0, 0), k=2); [kiste('sitz', (.09, .16, .50), (x + s * .205, -.325, .84), .04, (.24, 0, 0), k=3) for s in (-1, 1)]; kiste('sitz', (.27, .10, .17), (x, -.475, 1.215), .045, (.16, 0, 0), k=2); [rohr('metall', [(x + d, -.445, 1.08), (x + d, -.468, 1.17)], .006, 6) for d in (-.06, .06)]
    kiste('sitz', (1.28, .48, .18), (0, -.98, .50), .06, (.12, 0, 0), k=2); kiste('sitz', (1.26, .13, .54), (0, -1.28, .80), .055, (.30, 0, 0), k=2); [kiste('sitz', (.25, .09, .14), (x, -1.375, 1.095), .04, (.2, 0, 0), k=2) for x in (-.40, .40)]
    a = np.linspace(0, 2 * PI, 41); M, p = matrix((-.36, .372, .772 + .13), (math.radians(-24), 0, 0)); rohr('sitz', st(np.cos(a) * .180, 0 * a, np.sin(a) * .180) @ M.T + p, .014, 8); kiste('sitz', (.30, .03, .07), p, .012, (math.radians(-24), 0, 0)); kiste('innen', (.21, .035, .065), (0, .10, 1.262), .015, k=3)
    # Unterseite
    kiste('dunkel', (1.10, 3.70, .05), (0, 0, .185), .02); kiste('dunkel', (1.66, 1.70, .05), (0, .01, .188), .02); [radhaus(y) for y in (YV, YH)]; kiste('dunkel', (.46, .30, .16), (0, -1.80, .24), .05, k=3)
def rausch(x, y, s=0.):
    o = 0; g = .5
    for i in range(5): o = o + g * np.sin(x * (2.1 + i * 3.3) + i * 1.7 + s + np.sin(y * (1.8 + i * 2.5) + i + s)) * np.cos(y * (2.6 + i * 3.1) + i * 2.2 - s); g *= .56
    return o
def schnee():
    def decke(K, uv, dicke, h, F=haut, beide=False):              # dicke(u, v) in m; < 0 = kein Schnee
        X = np.arange(uv[0], uv[1] + h / 2, h * FEIN); Y = np.arange(uv[2], uv[3] + h / 2, h * FEIN); gx, gy = np.meshgrid(X, Y); g = st(gx.ravel(), gy.ravel()); d = dicke(g[:, 0], g[:, 1]); P = K.heben(F, g); n = norm(F, P); d = np.where((P[:, 2] < .72) | (n[:, 2] < .25), -1., d); e = np.where(d > 0, .0035 * (1 - np.exp(-np.maximum(d, 0) / .0035)) + np.maximum(d, 0), np.maximum(d, -.004) * 1.) ; V = P + (n * .35 + A_([0, 0, .65])) * e[:, None]
        m = len(X); q = np.arange(len(g)).reshape(len(Y), m); a, b, c, f = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); I = np.vstack([st(a, b, c), st(a, c, f)]).astype(int); I = I[(d[I] > -.0035).any(1) & (d[I] > -.5).all(1)]; w = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); u = w[:, 2] < 0; I[u] = I[u][:, ::-1]; w[u] *= -1; N = np.zeros_like(V); [np.add.at(N, I[:, k], w) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15); be = np.unique(I); nr = np.full(len(V), -1); nr[be] = np.arange(len(be)); lege('schnee', V[be], N[be], nr[I], beide)
    def dach(x, y): r = np.minimum(.470 - np.abs(x) + .045 * rausch(y * 2.2, 1.3) + .012 * rausch(y * 9, 2), np.minimum(-.110 - y - .10 * x * x + .045 * rausch(x * 3, 4.) + .012 * rausch(x * 11, 1), y + 1.235 + .03 * rausch(x * 4, 7.))); q = np.clip(r / .075, -1, 1); return np.where(r > 0, (.014 + .013 * (1 + .8 * rausch(x * 1.6, y * 1.4, 2.))) * np.sqrt(np.maximum(1 - (1 - np.maximum(q, 0)) ** 2, 0)) + .0012 * rausch(x * 19, y * 19), r * .3)
    decke(KZ, (-.58, .58, -1.53, .02), dach, .013)
    def leiste(x, y): m = -1.700 + .035 * (np.abs(x) / .5) ** 2; r = .030 + .012 * rausch(x * 5, 3.) - np.abs(y - m); r = np.minimum(r, .50 - np.abs(x)); return np.where(r > 0, .011 * np.sqrt(np.clip(r / .03, 0, 1)), r * .3)
    decke(KZ, (-.56, .56, -1.745, -1.63), leiste, .009, lambda x, y, z: z - dach_z(x, y) - .0065 * ss(-1.60, -1.76, y))
    def haube(x, y): r = np.minimum(.055 * rausch(x * 2.2, y * 2.0, 5.) + .16 * ss(1.55, .98, y) - .06 + .02 * rausch(x * 9, y * 9), np.minimum(.60 - np.abs(x), 1.72 - y)); r = np.minimum(r, y - (1.075 - .13 * np.maximum(np.abs(x) - .3, 0))); return np.where(r > 0, .011 * np.sqrt(np.clip(r / .05, 0, 1)) + .0010 * rausch(x * 21, y * 21), r * .25)
    decke(KZ, (-.62, .62, 1.05, 1.75), haube, .014)
    def heckkante(x, y): r = .017 + .007 * rausch(x * 6, 9.) - np.abs(y + 2.022 - .06 * np.maximum((np.abs(x) - .3) / .47, 0) ** 2.4); r = np.minimum(r, .56 - np.abs(x)); return np.where(r > 0, .010 * np.sqrt(np.clip(r / .02, 0, 1)) * (1 + .4 * rausch(x * 13, y * 30)), r * .3)
    decke(KZ, (-.58, .58, -2.050, -1.93), heckkante, .006)

# ==================== Ausgabe ====================
FARBE = {'lack': (.36, .008, .014), 'glas': (.02, .03, .045), 'glas_heck': (.02, .03, .045), 'glas_vorn': (.02, .03, .045), 'schwarz_glanz': (.012, .013, .016), 'schwarz': (.03, .032, .036), 'gummi': (.015, .015, .016), 'dunkel': (.008, .009, .011), 'innen': (.03, .03, .034), 'sitz': (.05, .05, .055), 'metall': (.6, .62, .65), 'chrom': (.75, .76, .78), 'spiegel': (.5, .55, .62), 'lampe': (.05, .008, .01), 'lens_rot': (.30, .005, .01), 'lens_klar': (.35, .38, .42), 'schnee': (.85, .89, .95), 'heizdraht': (.35, .12, .05), 'reflektor': (.5, .01, .01)}
def ausgeben():
    ges = {}; bpy.ops.wm.read_factory_settings(use_empty=True)
    for m, L in TEILE.items():
        V, N, I = [], [], []; o = 0
        for v, n, i in L: V.append(v); N.append(n); I.append(i + o); o += len(v)
        V, N, I = np.vstack(V), np.vstack(N), np.vstack(I); s = np.round(np.hstack([V * 2e4, N * 60])).astype(np.int64); _, e, inv = np.unique(s, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); V, N, I = V[e], N[e], inv[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
        me = bpy.data.meshes.new(m); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(I) * 3); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(0, len(I) * 3, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); me.update(); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); me.normals_split_custom_set_from_vertices(N.astype(np.float32).tolist())
        ma = bpy.data.materials.new(m); ma.use_nodes = True; b = next(q for q in ma.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = FARBE.get(m, FARBE.get(m.rsplit('_', 1)[0], (.9, .1, .05) if m.startswith('led') else (.5, .5, .5))); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = {'lack': .22, 'schwarz_glanz': .12, 'glas': .05, 'glas_heck': .05, 'glas_vorn': .05, 'metall': .3, 'chrom': .1, 'lens_rot': .06, 'lens_klar': .06}.get(m, .6); b.inputs['Metallic'].default_value = 1. if m in ('metall', 'chrom') else 0.
        if m == 'lack': b.inputs['Coat Weight'].default_value = 1.
        if m.startswith('lens'): b.inputs['Alpha'].default_value = .45 if m == 'lens_rot' else .25
        if m.startswith('led'): b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 2.
        me.materials.append(ma); ob_ = bpy.data.objects.new(m, me); bpy.context.scene.collection.objects.link(ob_); ges[m] = len(I)
    print('Dreiecke', sum(ges.values()), ges); open(os.path.join(OPT.get('bild', HIER), 'zahl.txt'), 'w').write(f'{sum(ges.values())} {ges}') if 'bild' in OPT else None
def bilder(ordner):
    S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in type(S.render).bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'; grau = OPT.get('grau'); S.render.resolution_x, S.render.resolution_y = 1100, 640; S.view_settings.view_transform = 'AgX'
    W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; bg = next(n for n in W.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.10, .12, .16, 1); bg.inputs[1].default_value = 1.
    def fl(p, z, b, h, e, c=(1, 1, 1)):
        l = bpy.data.lights.new('f', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = b, h, e, c; o = bpy.data.objects.new('f', l); o.location = p; o.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
    fl((0, 0, 5), (0, 0, 0), 2.2, 6, 380); fl((-5, -2, 2.4), (0, 0, .6), 5, 1.2, 260, (.8, .9, 1)); fl((5, -3, 2.2), (0, 0, .6), 4, 1.0, 220, (1, .92, .8)); fl((-2, -6, 1.6), (0, -1, .7), 4, .7, 150); fl((-2, 6, 2.), (0, 1, .7), 4, .8, 150)
    bpy.ops.mesh.primitive_plane_add(size=40); m = bpy.data.materials.new('b'); m.use_nodes = True; next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.35, .37, .42, 1); bpy.context.object.data.materials.append(m)
    for x in (-SPUR_, SPUR_):
        for y in (YV, YH): bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=.205, location=(x, y, R), rotation=(0, PI / 2, 0), vertices=64); bpy.context.object.data.materials.append(bpy.data.materials['gummi']); bpy.ops.mesh.primitive_cylinder_add(radius=.21, depth=.21, location=(x, y, R), rotation=(0, PI / 2, 0), vertices=48); bpy.context.object.data.materials.append(bpy.data.materials['metall'])
    if grau:
        g = bpy.data.materials.new('g'); g.use_nodes = True; b = next(q for q in g.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.4, .41, .43, 1); b.inputs['Roughness'].default_value = .28
        o = bpy.data.objects['lack']; o.data.materials[0] = g
    B = {'flosse': ((-.75, -2.35, 1.75), (0, -1.38, 1.47), 22), 'heck': ((-3.3, -4.6, 1.55), (0, -.75, .68), 42), 'rechts': ((3.2, -4.9, 1.2), (0, -.8, .66), 42), 'seite': ((-7.5, 0, .95), (0, 0, .70), 52), 'front': ((-3.4, 4.9, 1.35), (0, .7, .62), 42), 'rad': ((-2.3, 1.05, .95), (-.6, 1.05, .62), 34), 'heckn': ((-1.35, -4.0, 1.12), (0, -1.9, .78), 62), 'oben': ((-3.2, -5.2, 3.6), (0, -.2, .6), 42), 'gerade': ((0, -6.5, .95), (0, 0, .72), 62)}
    for k in OPT.get('blick', 'heck,seite').split(','):
        p, z, f = B[k]; c = bpy.data.cameras.new(k); c.lens = f; o = bpy.data.objects.new(k, c); o.location = p; o.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); S.camera = o; S.render.filepath = os.path.join(ordner, k + ('_grau' if grau else '') + '.png'); bpy.ops.render.render(write_still=True)
SPUR_ = .765
for f_ in (blech, heck_, front_, anbau, innenraum, schnee):
    try: t_ = time.time(); f_(); print(f_.__name__, round(time.time() - t_, 1), 's')
    except Exception:
        import traceback; traceback.print_exc()
ausgeben()
if 'ohneglb' not in ARG: os.makedirs(AUS, exist_ok=True); bpy.ops.export_scene.gltf(filepath=os.path.join(AUS, 'wagen.glb'), export_format='GLB', export_yup=False, export_texcoords=False, export_normals=True, export_tangents=False, export_materials='PLACEHOLDER' if False else 'EXPORT', export_animations=False); print('wagen.glb', round(os.path.getsize(os.path.join(AUS, 'wagen.glb')) / 1e6, 2), 'MB')
if 'bild' in OPT: bilder(OPT['bild'])
print('fertig', round(time.time() - T0, 1), 's')
