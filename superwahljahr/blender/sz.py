# „Superwahljahr 2027: Welcher Chefsessel wackelt?“ – die ganze Szene: Karte, fünf Sessel, Säge, Säulen, Wahrzeichen, Bundesrat, eine durchgehende Kamerafahrt
# FPS=50 python run.py sz still 432 12 <ordner> t1 t2 …   |   FPS=50 python run.py sz anim 1080 32 <ordner> 0 3491
import sys, os, json; sys.dont_write_bytecode = True; import plan
from karte_teile import *
from karte_teile import _bump, _map, _rau
from plan import L, ZUG, KRACH, STOSS, SITZE, SAEULEN, UMFRAGE, WERT, FARBE, PARTEI, KS, SB, PR, PH, SG, REIHE, SAEGE, ZF, ZT, ZB, ZTISCH
AUS = Vector((0, 0, -9))                                            # Ablage für Unsichtbares, weit unter dem Tisch
oben = lambda k: (ZB if k == 'HB' else ZT)
w01 = lambda a, b, x: cl((x - a) / (b - a))
def se(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
frq = lambda f: round(f * L) / L                                    # Schwingungen, die an der Nahtstelle aufgehen

# ===================================================================== Sessel
def leder_farbe(name, a, b_, c, tief):
    """dasselbe Leder in einer anderen Farbe (grauer Partnersessel)"""
    m = bpy.data.materials['ni_leder'].copy(); m.name = name; F = {'#5c0b0e': a, '#7d1417': b_, '#a83a2c': c, '#1c0305': tief}
    for n in m.node_tree.nodes:
        for i in n.inputs:
            if i.type == 'RGBA':
                for q, z in F.items():
                    if sum(abs(x - y) for x, y in zip(i.default_value, srgb(q))) < 1e-4: i.default_value = srgb(z); break
    return m
def sockel(name, x, y, z0, z1, farbe, r=PR):
    """runder Sockel in Landesfarbe mit Messingring und heller Holzauflage"""
    b = Bau(name); m = M('sw_sockel_' + farbe, farbe, .40, coat=.4); b.dreh([(r, z0), (r, z1 - .003), (r - .0015, z1 - .0012), (r - .003, z1)], (x, y, 0), m, 96); b.dreh([(r - .003, z1), (r - .0095, z1)], (x, y, 0), ms(), 96); b.dreh([(r - .0095, z1), (r - .0100, z1 - .0008), (.0, z1 - .0008)], (x, y, 0), birke('sw_auflage', 'x', '#c79a63', '#a87a45', lage_=.004, sc=.5), 96); return b.fertig()
def wackel(o, x, y, z, kipp, neig, dreh=0.):
    """Sessel kippelt um kipp (links/rechts) und neig (vor/zurück), Radiant; er wird so angehoben, dass kein Bein in den Boden sinkt"""
    R_ = Euler((neig, kipp, 0)).to_matrix().to_4x4(); h = min((R_ @ Vector((bx + q * .0415, by + p * .0415, 0))).z for bx, by in BEINE for q in (-1, 1) for p in (-1, 1)); o.location = (x, y, z - h * SG); o.rotation_euler = (Matrix.Rotation(dreh, 4, 'Z') @ R_).to_euler(); o.scale = (SG,) * 3
STAERKE = {'SH': .0, 'NW': .55, 'SL': 1.25, 'NI': 2.6, 'HB': 3.6}      # Grad
FRQ = {'SH': frq(1.2), 'NW': frq(1.15), 'SL': frq(1.35), 'NI': frq(1.6), 'HB': frq(1.75)}; PHASE = {'SH': 0, 'NW': 1.1, 'SL': 2.3, 'NI': 4.0, 'HB': 5.2}
def kippeln(k, t):
    """Wackelwinkel eines Sessels (kipp, neig) in Radiant: überall etwas, bei der eigenen Station und in den Totalen deutlich"""
    a = STAERKE[k]; an, ab = plan.AN[k], {'SH': 19.6, 'NW': 27.8, 'SL': 37.6, 'NI': 45.3, 'HB': 55.6}[k]; tot = max(ss(1.6, 2.6, t) * (1 - ss(11.6, 12.6, t)), ss(64.6, 65.6, t)); nah = ss(an + .2, an + 1.2, t) * (1 - ss(ab, ab + .8, t)); z = plan.WERT[k][1]; puls = math.exp(-max(0, t - z) / .9) * ss(z - .02, z + .10, t) * (t > z - .1)
    g = a * (max(.45 * nah, tot * (1.0 + .5 * ss(65.6, 66.2, t))) + (.9 if k != 'SH' else 0) * puls); g += {'SH': .0, 'NW': .7, 'SL': .8}.get(k, 0) * puls
    if k == 'SL': g = max(g, 2.2 * ss(plan.ALLEIN, plan.ALLEIN + .5, t) * (1 - ss(plan.PARTNER + .9, plan.PARTNER + 1.3, t)))
    w = TAU * FRQ[k] * t + PHASE[k]; g = math.radians(g); return g * math.sin(w), .45 * g * math.sin(w * 1. + 1.2)

# ===================================================================== Säulen
def saeule(name, wert, farbe):
    """Säule aus einzelnen Plättchen: ein Plättchen = ein Prozent, jedes zehnte mit Messingfuge"""
    b = Bau(name); m, kern = M('sw_saeule_' + farbe, farbe, .30, coat=.7), M('sw_kern_' + farbe, farbe, .8)
    b.box((SB * .93, SB * .93, wert * KS - .003), (0, 0, wert * KS / 2 - .002), kern)
    for i in range(wert): b.box((SB, SB, KS * .86), (0, 0, (i + .5) * KS), m, .0016)
    for i in range(10, wert, 10): b.box((SB * .975, SB * .975, KS * .16), (0, 0, i * KS), ms())
    return b.fertig()
def hub(t, a, d=1.05):
    """Aufwärtsfahrt mit kleinem Überschwinger"""
    x = w01(a, a + d, t); return 0. if x <= 0 else 1. if x >= 1 else 1 - (1 - x) ** 3 * math.cos(x * 4.2)
SENK = {'SH': 20.7, 'NW': 28.9, 'SL': 38.6, 'NI': 46.3, 'HB': 57.6}   # danach fahren die Säulen wieder ein, damit sie späteren Ansichten nicht im Weg stehen
def wachstum(k, i, t):
    a = WERT[k][0] + (.0, .22)[i]
    if k == 'HB': a = WERT[k][0] + (.0, .10)[i]
    return hub(t, a, 1.15 if k != 'HB' else (1.1, 1.75)[i]) * (1 - se(w01(SENK[k], SENK[k] + 1.2, t)))
XS = SB / 2 + .0135; RAT_AUF, RAT_AB = (55.5, 57.2), (65.1, 66.5)

# ===================================================================== Bremer Sessel: Säge, Bruch, Kippen
TAUSCH = 16.                                                        # ab hier (Bremen ist nicht im Bild) steht der Bremer Sessel wieder auf vier Beinen
def tau(t): return t if t < TAUSCH else t - L                           # Zeit relativ zur Nahtstelle: die Säge läuft von −17,5 s bis zum Bruch bei 0,62 s
def kippwinkel(t, end):
    """Winkel nach dem Bruch: freier Fall bis zum ersten Aufschlag, dann kleiner werdende Sprünge, danach leises Nachwippen"""
    if t < KRACH or t > TAUSCH: return 0.
    if t < STOSS[0]: return end * ((t - KRACH) / (STOSS[0] - KRACH)) ** 2
    for a, b_, h in zip(STOSS, STOSS[1:], (8.5, 3.6, 1.6)):
        if t < b_: x = (t - a) / (b_ - a); return end - h * 4 * x * (1 - x)
    x = ((t - STOSS[-1]) / .84) % 1; return end - 2.0 * 4 * x * (1 - x) * (1 - ss(12., 14., t))

# ===================================================================== Kamera
def orb(z, d, az, el, lens=50., dz=0.):
    """Kameralage aus Ziel, Abstand, Seitenwinkel (0 = von Süden, plus = von Osten) und Höhenwinkel"""
    a, e = math.radians(az), math.radians(el); z = np.array(z, float); p = z + d * np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); return np.r_[p, z + (0, 0, dz), lens]
FAHRT = [   # (Beginn, Ende, Lage am Beginn, Lage am Ende)
    (-1.2, 1.12, orb((-.576, 1.200, .440), 1.00, -11, 13.5), orb((-.594, 1.206, .445), .94, -8, 12.0)),                                              # Einstieg: Bein und Säge, dann kippt der Sessel
    (3.25, 8.4, orb((-.905, .36, .10), 5.70, -3, 35.5), orb((-.915, .38, .10), 5.45, 1, 34)),                                                       # Totale: alle fünf Sessel
    (8.9, 11.20, orb((-.920, .39, .10), 5.38, 1.5, 33.4), orb((-.935, .40, .10), 5.24, 3, 32.4)),
    (13.20, 19.75, orb((-.185, 1.950, .390), 2.20, 31, 19.0), orb((-.180, 1.950, .390), 2.02, 21, 17.5)),                                          # Schleswig-Holstein (von Südosten, an Niedersachsen vorbei)
    (21.05, 27.95, orb((-1.045, .235, .395), 2.78, 9, 19.0), orb((-1.030, .240, .395), 2.55, -4, 17.5)),                                            # Nordrhein-Westfalen
    (29.30, 35.05, orb((-1.580, -1.120, .390), 2.88, -8, 18.5), orb((-1.570, -1.120, .390), 2.68, 3, 17.5)),                                       # Saarland
    (36.35, 37.75, orb((-1.145, -1.130, .385), 2.84, 5, 17.5), orb((-1.140, -1.130, .385), 2.74, 8, 17.5)),                                        # Saarland: der zweite Sessel kommt dazu
    (39.20, 45.35, orb((-.120, .735, .400), 2.38, -7, 18.5), orb((-.120, .740, .400), 2.18, 5, 17.0)),                                             # Niedersachsen
    (47.10, 51.60, orb((-.890, 1.250, .480), 2.42, 17, 18.5), orb((-.895, 1.250, .480), 2.24, 12, 17.5)),                                           # Bremen (zwischen den Sesseln von NRW und Niedersachsen hindurch)
    (52.70, 55.35, orb((-.895, 1.245, .465), 2.15, 13, 17.0), orb((-.895, 1.245, .460), 2.04, 17, 16.5)),
    (57.30, 60.30, np.r_[-.35, 1.42, 1.80, -.35, 3.70, -.02, 26.], np.r_[-.35, 1.56, 1.70, -.35, 3.70, -.01, 26.]),                                     # Bundesrat
    (62.20, 65.00, np.r_[-.35, 2.18, .93, -.35, 3.18, .10, 29.], np.r_[-.35, 2.24, .90, -.35, 3.18, .10, 29.]),                                     # die Prämie
    (66.80, 68.05, orb((-.905, .38, .10), 5.45, -3, 34.5), orb((-.905, .38, .10), 5.35, -1.5, 34)),                                                  # Schlussfrage
]
FAHRT.append((L - 1.2 + 1.12, L + 9, *FAHRT[0][2:])); FAHRT[-1] = (L - .05, L + 1.12, None, None)
def _einstieg(t): a, b_, p, q = FAHRT[0]; return p + (q - p) * (t - a) / (b_ - a), (q - p) / (b_ - a)
HUB = {8.4: .0, 11.20: .0, 19.75: .30, 27.95: .25, 35.05: .0, 37.75: .35, 45.35: .12, 51.60: .0, 55.35: .25, 60.30: .0, 65.00: .5, 68.05: .0, 1.12: .0}     # zusätzlicher Bogen nach oben während der Flüge
def kamera(t):
    t = t % L if t < 0 or t > L else t; n = len(FAHRT)
    for i, (a, b_, p, q) in enumerate(FAHRT):
        if i == n - 1:
            if t >= a: return _einstieg(t - L)[0]
            break
        if a <= t <= b_: return p + (q - p) * (t - a) / (b_ - a)
    for i in range(n - 1):
        b_, a2 = FAHRT[i][1], FAHRT[i + 1][0]
        if b_ < t < a2:
            _, _, p, q = FAHRT[i]; v0 = (q - p) / (FAHRT[i][1] - FAHRT[i][0]); x0 = q
            if i + 1 == n - 1: x1, v1 = _einstieg(a2 - L)
            else: x1 = FAHRT[i + 1][2]; v1 = (FAHRT[i + 1][3] - x1) / (FAHRT[i + 1][1] - a2)
            D_ = a2 - b_; u = (t - b_) / D_; v0, v1 = v0 * D_, v1 * D_; d = x1 - x0         # Polynom 5. Grades: Ort und Tempo stimmen an beiden Enden, Beschleunigung null
            r = x0 + v0 * u + (10 * d - 6 * v0 - 4 * v1) * u ** 3 + (-15 * d + 8 * v0 + 7 * v1) * u ** 4 + (6 * d - 3 * v0 - 3 * v1) * u ** 5; r[2] += HUB.get(b_, 0) * (math.sin(math.pi * u) ** 2) ** 1.5; return r

# ===================================================================== Aufbau
def raum():
    """heller Atelierraum: große Tischplatte, die im Halbrund weich in die Wand übergeht (der Horizont bleibt aus jeder Richtung waagerecht)"""
    m = M('sw_tisch', '#567a89', .75, bump=.03, bscale=30); R0 = 8.; P = [(0., 0.), (3., 0.), (R0, 0.)] + [(R0 + 3. * math.sin(a), 3. * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 28)[1:]] + [(R0 + 3., 14.)]; A = np.radians(np.linspace(-98, 98, 85)); b = Bau('raum'); n = len(P)
    b.add([(r * math.sin(a), .8 + r * math.cos(a), ZTISCH - .0005 + z) for a in A for r, z in P], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(A) - 1) for j in range(n - 1)], m, True); b.box((30, 12, .02), (0, -7., ZTISCH - .0115), m); b.fertig().visible_shadow = False
def licht():
    world(color='#cfd6df', strength=.42); r = Vector((.72, -.42, .56)).normalized(); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 4.0; l.angle = math.radians(1.8); l.color = (1., .88, .72); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = r.to_track_quat('Z', 'Y').to_euler(); area('fenster', (4.8, .6, 3.2), (-.5, .8, .1), 4.2, 300, (.90, .95, 1.), 2.8); area('wandlicht', (0, 4.5, 6.), (0, 8.8, 2.), 6., 420, (.95, .97, 1.), 3.)

def build(w, h, spp):
    reset(w, h, spp); licht(); raum(); karte(); mov, vals, setzer = [], [], []
    # ---- Sessel
    led, hol = sessel_leder(), sessel_holz(); E = {}
    for k in REIHE:
        x, y = SITZE[k]; z1 = oben(k) + PH; sockel('sockel_' + k, x, y, (.0 if k == 'SL' else oben(k) - .01), z1, FARBE[k])
        if k != 'HB': E[k] = sessel(led, hol, 'sessel_' + k); mov.append(E[k])
    grau = led.copy(); grau.materials.clear(); grau.materials.append(leder_farbe('sw_leder_grau', '#3c4147', '#565d64', '#8d959b', '#101214')); partner = sessel(grau, hol, 'partner'); hp = ZT + PH; ps = sockel('sockel_partner', 0, 0, ZF + .0008, hp, '#8b9299'); mov += [partner, ps]
    # ---- Bremen
    hw = empty('bremen_ort', (*SITZE['HB'], ZB + PH)); hw.scale = (SG,) * 3; e, st, sg, spl, P1, ax = kippsessel(led); [parent(o, hw) for o in (e, st, sg, spl)]; mov += [e, st, sg, spl]; fx, fy = BEINE[1]; B_ = Vector((fx, fy, 0)); aus = Vector((fx, fy, 0)) - P1; aus = (aus - ax * aus.dot(ax)).normalized(); r_ = rprofil(ZS)
    rim = [Vector((fx + r_ * math.cos(a), fy + r_ * math.sin(a), ZS)) for a in np.arange(12) / 12 * TAU]; KP = lambda g, s_=1: Matrix.Translation(P1) @ Matrix.Rotation(s_ * math.radians(g), 4, ax) @ Matrix.Translation(-P1); sgn = 1 if (KP(5) @ rim[0]).z < ZS else -1
    END = max(g for g in np.arange(10, 30, .1) if min((KP(g, sgn) @ q).z for q in rim) > .012)
    lie = B_ + aus * .165 + Vector((0, 0, -PH / SG + .046)); R_ = np.random.default_rng(8); fh = holz_frisch()
    sp = Bau('span'); sp.box((.045, .010, .006), (0, 0, 0), fh, .001); sm = sp.netz(); ko = Bau('korn'); ko.box((.0062, .0050, .0040), (0, 0, 0), M('sw_spaene', '#e6c48c', .9)); km = ko.netz(); SP = []
    for i in range(30):
        o = parent(link(bpy.data.objects.new(f'span{i}', sm)), hw); a = R_.uniform(0, TAU); v = Vector((aus.x * R_.uniform(.1, 1.5) + R_.normal() * .8, aus.y * R_.uniform(.1, 1.5) + R_.normal() * .8, R_.uniform(.7, 2.4))); SP.append((o, v, R_.uniform(-14, 14, 3), R_.uniform(.35, 1.25), R_.uniform(0, TAU))); mov.append(o)
    KO = []
    for i in range(90): o = parent(link(bpy.data.objects.new(f'korn{i}', km)), hw); KO.append((o, R_.uniform(0, ZUG), R_.normal(size=2) * (.022, .012), R_.uniform(-.08, .08, 2), R_.uniform(.5, 1.4), R_.uniform(0, 6, 3))); mov.append(o)
    hb = Bau('haufen'); hf = M('sw_mehl', '#e2bf86', .95, bump=.8, bscale=300); nn, mm = 40, 12; V = [(j / mm * (1 + .14 * math.sin(3 * a + 1) + .08 * math.sin(7 * a)) * math.cos(a), j / mm * (1 + .14 * math.sin(3 * a + 1) + .08 * math.sin(7 * a)) * math.sin(a) * .7, (1 - (j / mm) ** 1.4) * (.20 + .03 * math.sin(5 * a + j))) for j in range(mm + 1) for a in np.arange(nn) / nn * TAU]; hb.add(V, [(j * nn + i, j * nn + (i + 1) % nn, (j + 1) * nn + (i + 1) % nn, (j + 1) * nn + i) for j in range(mm) for i in range(nn)], hf, True); hau = parent(hb.fertig(), hw); mov.append(hau)
    def bremen(t):
        x = tau(t); saegt = SAEGE - L <= x < KRACH; g = kippwinkel(t, END); kp, ng = kippeln('HB', t)
        if t < 2.7: kp = ng = 0.
        if KRACH <= t < TAUSCH: K_ = KP(g, sgn)
        else:
            z = math.radians(.35) * ss(SAEGE, SAEGE + .5, t) * math.sin(TAU * x / ZUG); q = (1 - ss(68.2, 69.2, t)) * (1 - .8 * ss(SAEGE - .2, SAEGE + .4, t) * (1 - ss(55.6, 56.2, t))); R2 = Euler((ng * q, kp * q + z, 0)).to_matrix().to_4x4(); h_ = min((R2 @ Vector((bx + a * .0415, by + b * .0415, 0))).z for bx, by in BEINE for a in (-1, 1) for b in (-1, 1)); K_ = Matrix.Translation((0, 0, -h_)) @ R2
        if t < KRACH: z = math.radians(.35) * math.sin(TAU * x / ZUG); R2 = Euler((0, z, 0)).to_matrix().to_4x4(); h_ = min((R2 @ Vector((bx + a * .0415, by, 0))).z for bx, by in BEINE for a in (-1, 1)); K_ = Matrix.Translation((0, 0, -h_)) @ R2
        for o in (e, spl): o.matrix_basis = K_
        spl.scale = (1, 1, 1) if KRACH <= t < TAUSCH else (1e-4,) * 3
        if KRACH <= t < TAUSCH:          # der Stumpf kippt nach außen weg und bleibt neben dem Sockel liegen
            u = se(w01(KRACH, KRACH + .34, t)); fall = w01(KRACH, KRACH + .30, t) ** 2; rot = Matrix.Rotation(math.radians(90) * fall, 4, aus); mitte = Vector((0, 0, ZS / 2)); ort = (B_ + mitte).lerp(lie, u) + Vector((0, 0, .05 * math.sin(math.pi * u))); st.matrix_basis = Matrix.Translation(ort) @ rot @ Matrix.Translation(-mitte)
        else: st.matrix_basis = K_ @ Matrix.Translation(B_)
        # Säge: liegt waagerecht im Schnitt, Zähne nach hinten, Griff rechts; nach dem Bruch wird sie nach rechts vorn herausgezogen
        tiefe = -r_ + 2 * r_ * (.10 + .86 * w01(SAEGE - L, KRACH, x)); hin = .165 * math.cos(TAU * x / ZUG); weg = 0.
        if t < TAUSCH and t >= KRACH: hin = .165 * math.cos(TAU * KRACH / ZUG); weg = 2.6 * (w01(KRACH, 1.45, t)) ** 2
        if t > TAUSCH and x < SAEGE - L: weg = 2.6 * (1 - se(w01(SAEGE - 1.0, SAEGE - .05, t))); hin = .165 * math.cos(TAU * (SAEGE - L) / ZUG); tiefe -= .25 * weg / 2.6
        if saegt or (t < 1.5) or (SAEGE - 1.0 < t): S_ = Vector((fx + .26 + hin + weg * .95, fy + tiefe - .0725 - weg * .75, ZS + weg * .30)); sg.matrix_basis = Matrix.Translation(S_) @ Matrix.Rotation(-math.radians(5 + 10 * min(1, weg)), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        else: sg.matrix_basis = Matrix.Translation(AUS)
        # Späne beim Bruch
        for o, v, w, s_, a in SP:
            if KRACH - .02 <= t < TAUSCH:
                q = t - KRACH; bo = -PH / SG + .004; T_ = (v.z + math.sqrt(v.z ** 2 + 2 * 9.0 * (ZS - bo))) / 9.0; y_ = min(max(q, 0), T_); p = B_ + Vector((v.x * y_ * .55, v.y * y_ * .55, ZS + v.z * y_ - 4.5 * y_ * y_)); rad = math.hypot(p.x, p.y); z_ = 0. if rad < PR / SG else bo; p.z = max(p.z, z_ + .004); o.location = p; f_ = y_ / T_; o.rotation_euler = (w[0] * y_ * (1 - f_ ** 3) if f_ < 1 else 0, w[1] * y_ * (1 - f_ ** 3) if f_ < 1 else 0, a + w[2] * y_); o.scale = (s_, 1, 1) if q >= 0 else (1e-4,) * 3
            else: o.location = AUS; o.scale = (1e-4,) * 3
        # Sägemehl
        for o, ph, d_, v, s_, r0 in KO:
            y_ = (x - ph) % ZUG; geb = x - y_; an = SAEGE - L < geb < KRACH and y_ < .40
            if an: z_ = max(.003, ZS - .006 - 4.5 * (y_ * .62) ** 2 * 1.6); q = min(y_, .36); o.location = (fx + d_[0] + v[0] * q, fy + tiefe * .4 - .01 + d_[1] + v[1] * q - .03 * q, z_); o.rotation_euler = tuple(r0 + 9 * q); o.scale = (s_,) * 3
            else: o.location = AUS; o.scale = (1e-4,) * 3
        q = w01(SAEGE - L + .3, 0, x) ** .5 if (t > TAUSCH or t < KRACH) else 1.; hau.location = (fx + .004, fy - .035, .0005); hau.scale = (max(1e-4, .085 * q),) * 3
    # ---- Säulen
    SL_, FUSS = {}, []
    for k in REIHE:
        x, y = SAEULEN[k]; z0 = {'SL': .022}.get(k, ZT) + (.0016 + .006 if k != 'SL' else 0); b = Bau('fuss_' + k); m = birke('sw_fuss', 'x', '#efe3cb', '#dccbab', lage_=.004); b.box((2 * XS + SB + .034, SB + .034, .020), (x, y, z0 + .002), m, .003); fu = b.fertig(); mov.append(fu); z1 = z0 + .012; FUSS.append((k, fu))
        for i, (pa, we) in enumerate(UMFRAGE[k]): o = saeule(f'saeule_{k}{i}', we, PARTEI[pa]); SL_[k, i] = (o, x + (-XS, XS)[i], y, z1, we); mov.append(o)
    def saeulen(t):
        for k, o in FUSS: a = WERT[k][0]; o.location = (0, 0, -.034 * (1 - se(w01(a - .45, a + .05, t)) * (1 - se(w01(SENK[k] + .8, SENK[k] + 1.5, t)))))          # die Platte kommt erst mit den Säulen aus dem Boden
        for (k, i), (o, x, y, z, we) in SL_.items(): o.location = (x, y, z - (we * KS + .001) * (1 - wachstum(k, i, t)) - .06 * (1 - se(w01(WERT[k][0] - .30, WERT[k][0], t)) * (1 - se(w01(SENK[k] + .8, SENK[k] + 1.4, t)))))
    # ---- Wahrzeichen und Bundesrat (eigene Module)
    if os.path.exists(f'{D}/wz.py') and not os.environ.get('OHNE_WZ'): import wz_ein; setzer.append(wz_ein.stellen(mov, vals))
    if os.path.exists(f'{D}/rat.py') and not os.environ.get('OHNE_RAT'):
        import rat; rat.NEUTRAL = '#8f9ba3'; vor = set(bpy.data.objects); ra = rat.bauen(); hub_ = empty('rat_ort'); [parent(o, hub_) for o in bpy.data.objects if o not in vor and o is not hub_ and o.parent is None]; mov += ra.mov + [hub_]; vals += ra.vals; setzer.append(ra.setze)
        setzer.append(lambda t: setattr(hub_, 'location', (0, 0, -.95 * (1 - se(w01(*RAT_AUF, t)) * (1 - se(w01(*RAT_AB, t)))))))          # das Podest fährt erst zu seiner Szene aus dem Tisch und danach wieder hinein
    cam = camera(50, 1.); cam.rotation_mode = 'QUATERNION'; mov.append(cam); vals += [(cam.data, 'lens'), (cam.data.dof, 'focus_distance')]
    def pose(t):
        t = t % L
        for k, o in E.items(): x, y = SITZE[k]; wackel(o, x, y, oben(k) + PH, *kippeln(k, t))
        q = se(w01(plan.PARTNER - .15, plan.PARTNER + 1.0, t)); an = plan.PARTNER - .4 < t < 40.; px, py = plan.PARTNERORT; ort = (px + 1.25 * (1 - q), py, hp) if an else tuple(AUS); wackel(partner, *ort, 0, math.radians(1.3) * math.sin(math.pi * w01(plan.PARTNER + .75, plan.PARTNER + 1.25, t))); ps.location = (ort[0], ort[1], 0 if an else -9)
        bremen(t); saeulen(t); [f(t) for f in setzer]
        c = kamera(t); cam.data.lens = c[6]; look(cam, tuple(c[:3]), tuple(c[3:6])); d = (Vector(c[:3]) - Vector(c[3:6])).length; cam.data.dof.aperture_fstop = 1.4; pose.punkt = {k: [(SL_[k, i][1], SL_[k, i][2], SL_[k, i][0].location.z + SL_[k, i][4] * KS, wachstum(k, i, t)) for i in (0, 1)] for k in REIHE}
        cam.data.dof.focus_distance = d
    pose.mov, pose.vals, pose.cam = mov, vals, cam; return pose

def bildpunkt(c, p):
    c = np.array(c); f = c[3:6] - c[:3]; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.array(p) - c[:3]; z = d @ f; k = c[6] / 36 * 1920 / z; return 540 + (d @ r) * k, 960 - (d @ u) * k
def positionen(ziel):
    """schreibt pos.json für die Textebene: Oberkanten der beiden Säulen im Bild, Sichtbarkeit und Höhe je Bild"""
    P = {'fps': plan.FPS}; ENDE = {k: [b_ for a, b_, *_ in FAHRT if b_ > WERT[k][1]][0] for k in REIHE}; ENDE['SL'] = plan.ALLEIN - .35
    for k in REIHE:
        f0, f1 = int((WERT[k][0] - .1) * plan.FPS), int((ENDE[k] + .7) * plan.FPS); x, y = SAEULEN[k]; z0 = {'SL': .022}.get(k, ZT) + (.0076 if k != 'SL' else 0) + .012; Z = []
        for f in range(f0, f1):
            t = f / plan.FPS; c = kamera(t); h = [wachstum(k, i, t) for i in (0, 1)]; q = [bildpunkt(c, (x + (-XS, XS)[i], y, z0 + UMFRAGE[k][i][1] * KS * h[i])) for i in (0, 1)]; Z.append([round(float(v), 2) for v in (*q[0], *q[1])] + [round(float(1 - ss(ENDE[k] - .05, ENDE[k] + .35, t)), 3), round(float(h[0]), 4), round(float(h[1]), 4)])
        P[k] = {'f0': f0, 'p': Z}
    json.dump(P, open(ziel, 'w'), separators=(',', ':'))
def ausschnitt():
    """rechnet ohne zu rendern, wo Sessel, Säulen und Wahrzeichen im Bild liegen (Pixel in 1080 × 1920)"""
    G = {'SH': ('leuchtturm', 'holstentor'), 'NW': ('dom',), 'SL': ('foerderturm',), 'NI': ('muehle',), 'HB': ('musikanten',)}
    px = bildpunkt
    def kasten(x, y, z0, h, b_): return [(x + a * b_, y + c * b_, z) for a in (-1, 1) for c in (-1, 1) for z in (z0, z0 + h)]
    for k, T in (('SH', (13.1, 16, 19.7)), ('NW', (21.1, 24, 27.9)), ('SL', (29.4, 32, 35)), ('PA', (36.4, 37.7)), ('NI', (39.3, 42, 45.3)), ('HB', (47.2, 51.5, 52.8, 55.3)), ('ALLE', (3.3, 8.4, 11.7, 66.4, 68))):
        for t in T:
            c = kamera(t); Z = {}
            if k == 'ALLE': Z = {q: kasten(*SITZE[q], oben(q), .40, .13) for q in REIHE}
            elif k == 'PA': Z = {'sessel': kasten(*SITZE['SL'], ZT, .40, .15), 'partner': kasten(*plan.PARTNERORT, ZT, .40, .15)}
            else:
                Z['sessel'] = kasten(*SITZE[k], oben(k), .40, .13); x, y = SAEULEN[k]; h = max(w for _, w in UMFRAGE[k]) * KS; Z['saeulen'] = [(x + a * (XS + SB / 2), y + c_ * SB / 2, (.02 if k == 'SL' else ZT) + z) for a in (-1, 1) for c_ in (-1, 1) for z in (0, h)]
                for w in G[k]: Z[w] = kasten(*plan.WZ[w][:2], oben(k), .3 if w != 'holstentor' else .17, .06)
            B = {n: np.array([px(c, p) for p in P]) for n, P in Z.items()}; A_ = np.concatenate([v for n, v in B.items()]); H_ = np.concatenate([v for n, v in B.items() if n in ('sessel', 'saeulen', 'partner') or k == 'ALLE']); print(k, t, 'Haupt x %4.0f…%4.0f Mitte %4.0f  y %4.0f…%4.0f' % (H_[:, 0].min(), H_[:, 0].max(), (H_[:, 0].min() + H_[:, 0].max()) / 2, H_[:, 1].min(), H_[:, 1].max()), {n: tuple(int(q) for q in (v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max())) for n, v in B.items() if n not in ('sessel', 'saeulen')})
    # Abstand der Kamera zu allen Sesseln während der Flüge
    m = min((math.dist(kamera(t)[:3], (x, y, oben(q) + .2)), round(t, 2), q) for t in np.arange(0, L, .04) for q, (x, y) in SITZE.items() if not (q == 'HB' and (t < 1.6 or t > 68.9))); print('kleinster Kameraabstand zu einer Sesselmitte', m); v = [np.linalg.norm(kamera(t + .02)[:3] - kamera(t)[:3]) * 50 for t in np.arange(0, L - .02, .02)]; print('Naht', np.abs(kamera(0) - kamera(L)).max(), 'schnellste Fahrt', round(max(v), 2), 'bei', round(np.argmax(v) * .02, 2))

if os.environ.get('SZ_TEST') == 'oben':          # Aufsicht auf jedes Land (t = 0 SH, 1 NW, 2 SL, 3 NI, 4 HB, 5 Mühle), um Überstände und Berührungen zu sehen
    _b = build
    def build(w, h, spp):
        P = _b(w, h, spp); Z = [(-.25, 1.92, 1.0), (-1.1, .15, 1.0), (-1.45, -1.13, 1.25), (-.2, .72, .9), (-.75, 1.26, .8), (-.42, .86, .5)]
        def pose(t): P(19. if t < 1 else 27. if t < 2 else 37.4 if t < 3 else 44. if t < 4 else 53.5); x, y, b_ = Z[int(t)]; P.cam.data.type = 'ORTHO'; P.cam.data.ortho_scale = b_ * 16 / 9; P.cam.data.dof.use_dof = False; look(P.cam, (x, y - .001, 5.), (x, y, 0))
        pose.mov, pose.vals = P.mov, P.vals; return pose
