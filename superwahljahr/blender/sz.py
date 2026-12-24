# „Superwahljahr 2027: Wohnst du in einem dieser fünf Länder?“ – die ganze Szene: helle Karte, fünf Blöcke, Wappen, Kalender, Säulen, roter Faden, Bundesrat, eine durchgehende Kamerafahrt
# FPS=50 python run.py sz still 432 12 <ordner> t1 t2 …   |   FPS=50 python run.py sz anim 1080 32 <ordner> 0 3927
import sys, os, json, importlib; sys.dont_write_bytecode = True; import plan
import karte_hell as KH; from karte_hell import *
from plan import L, STOSS, SINK, REIHE, AN, LAND, WERT, WEG, HUBH, OBEN, FARBE
w01 = lambda a, b, x: cl((x - a) / (b - a))
def se(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
AUS = (0, 0, -9)

# ===================================================================== Blöcke
AUF = .13                                                           # Dauer des Schusses nach oben
def block(k, t):
    """Höhe des Blocks unter seiner Endlage (0 = ausgefahren, −HUBH = bündig mit der Karte)"""
    h = HUBH[k]; s = STOSS[k]
    if t < s - AUF: return -h
    if t < s: x = (t - s + AUF) / AUF; return -h * (1 - x ** 1.7)
    if t < s + 1.2: q = t - s; return h * .34 * math.sin(TAU * 2.9 * q) * math.exp(-q / .16)          # federt kurz nach
    if t > SINK[k]: return -h * se(w01(SINK[k], SINK[k] + .55, t))
    return 0.
def beben(t):
    """kleiner Ruck der Kamera bei jedem Anschlag"""
    a = 0.
    for k, s in STOSS.items(): q = t - s; a += (.022 if k != 'HB' else .007) * math.sin(TAU * 7.5 * q) * math.exp(-q / .085) * (q > 0)
    return a

# ===================================================================== Kamera
def orb(z, d, az, el, lens=50.):
    """Kameralage aus Ziel, Abstand, Seitenwinkel (0 = von Süden, plus = von Osten) und Höhenwinkel"""
    a, e = math.radians(az), math.radians(el); z = np.array(z, float); p = z + d * np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); return np.r_[p, z, lens]
FAHRT = [   # (Beginn, Ende, Lage am Beginn, Lage am Ende)
    (-.60, .06, orb((-.62, .62, 0), 7.95, 0, 52), orb((-.62, .62, 0), 7.85, 0, 51.5)),                                                  # Karte von oben, alles bündig
    (2.45, 4.60, orb((-.72, .70, .1), 7.25, -4, 38), orb((-.72, .70, .1), 7.05, 0, 37)),                                              # Totale: alle fünf Blöcke
    (6.30, 10.10, orb((-.62, .66, .1), 6.55, 4, 35), orb((-.62, .68, .1), 6.25, 7, 34)),
    (11.30, 13.60, orb((-.62, .78, .1), 6.55, 4, 37), orb((-.60, .84, .1), 6.30, 1, 37)),
    (15.75, 23.00, orb((-.10, 1.90, .45), 2.28, 9, 27), orb((-.10, 1.90, .45), 2.08, -4, 26)),                                        # Schleswig-Holstein
    (24.75, 31.20, orb((-.90, .10, .45), 2.42, -9, 28), orb((-.90, .10, .45), 2.20, 5, 27)),                                          # Nordrhein-Westfalen
    (33.10, 41.00, orb((-1.31, -1.12, .43), 2.40, 9, 27), orb((-1.31, -1.12, .43), 2.18, -5, 26)),                                    # Saarland
    (42.75, 48.55, orb((-.24, .74, .45), 2.42, -9, 28), orb((-.24, .74, .45), 2.20, 4, 27)),                                          # Niedersachsen
    (50.75, 60.30, orb((-.56, 1.20, .53), 2.42, 9, 28), orb((-.54, 1.20, .53), 1.98, -4, 26)),                                        # Bremen
    (63.40, 67.40, orb((1.12, .86, .22), 3.45, -7, 34), orb((1.12, .86, .22), 3.15, 0, 33)),                                          # Bundesrat
    (69.30, 72.30, orb((1.12, .56, .20), 1.95, 0, 32), orb((1.12, .56, .20), 1.85, 4, 31)),                                           # die Prämie
    (74.60, 76.40, orb((-.72, .70, .1), 7.05, 5, 38), orb((-.70, .69, .1), 7.20, 3, 40)),                                             # Schlussfrage: alle fünf
    (L - .60, L + .06, None, None)]
HUB = {4.60: 0, 13.60: .1, 23.00: .35, 31.20: .35, 41.00: .45, 48.55: .12, 60.30: .30, 67.40: .0, 72.30: .3}                          # zusätzlicher Bogen nach oben während der Flüge
def kamera(t):
    t = t % L if t < 0 or t > L else t; n = len(FAHRT); lage = lambda i: FAHRT[i][2:] if FAHRT[i][2] is not None else FAHRT[0][2:]
    for i, (a, b_, *_) in enumerate(FAHRT):
        if a <= t <= b_: p, q = lage(i); return p + (q - p) * (t - a) / (b_ - a)
    for i in range(n - 1):
        b_, a2 = FAHRT[i][1], FAHRT[i + 1][0]
        if b_ < t < a2:
            (p, q), (x1, y1) = lage(i), lage(i + 1); D_ = a2 - b_; u = (t - b_) / D_; v0 = (q - p) / (b_ - FAHRT[i][0]) * D_; v1 = (y1 - x1) / (FAHRT[i + 1][1] - a2) * D_; d = x1 - q          # Polynom 5. Grades: Ort und Tempo stimmen an beiden Enden, Beschleunigung null
            r = q + v0 * u + (10 * d - 6 * v0 - 4 * v1) * u ** 3 + (-15 * d + 8 * v0 + 7 * v1) * u ** 4 + (6 * d - 3 * v0 - 3 * v1) * u ** 5; r[2] += HUB.get(b_, 0) * (math.sin(math.pi * u) ** 2) ** 1.5; return r

# ===================================================================== Licht, Krümel
def licht():
    world(color='#e6edf3', strength=.60); r = Vector((-.62, -.42, .66)).normalized(); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 3.7; l.angle = math.radians(2.6); l.color = (1., .94, .86); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = r.to_track_quat('Z', 'Y').to_euler()
def kruemel():
    """helle Brocken, die beim Ausfahren am Rand der Blöcke hochspritzen; sie fallen auf die Karte und versinken beim Aufprall in der Fuge am Blockrand"""
    R_ = np.random.default_rng(12); me = []
    for i in range(3):
        b = Bau(f'krume{i}'); b.box((1., .8, .62), (0, 0, 0), M('kh_krume', '#f3ecdf', .85, bump=.4, bscale=30), .12); n = b.netz(); co = np.empty(len(n.vertices) * 3); n.vertices.foreach_get('co', co); n.vertices.foreach_set('co', co + R_.normal(size=len(co)) * .035); me.append(n)
    A = []
    for k in STOSS:
        P = np.array(max((p[0] for p in ringe(k)), key=len)); Z = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); S_ = np.r_[0, np.cumsum(Z)]; c = P.mean(0)
        for i in range(44 if k != 'HB' else 16):
            s_ = R_.uniform(0, S_[-1] - 1e-6); j = np.searchsorted(S_, s_, 'right') - 1; q = P[j] + (P[(j + 1) % len(P)] - P[j]) * (s_ - S_[j]) / Z[j]; a = q - c; a = a / np.linalg.norm(a); v = np.r_[a * R_.uniform(.10, .55) + R_.normal(size=2) * .12, R_.uniform(1.0, 2.9)]; A.append((link(bpy.data.objects.new('krume', me[i % 3])), k, np.r_[q + a * .008, .06], v, R_.uniform(.007, .020) * (1 if k != 'HB' else .6), R_.uniform(-13, 13, 3), R_.uniform(0, .035)))
    def setze(t):
        for o, k, p, v, g, w, d in A:
            q = t - STOSS[k] + .06 - d; T_ = 2 * v[2] / 8.6
            if 0 < q < T_ + .16: y = min(q, T_); o.location = (p[0] + v[0] * y, p[1] + v[1] * y, max(p[2] + v[2] * y - 4.3 * y * y, .052) - (max(0, q - T_) / .16) * .03); o.rotation_euler = tuple(w * y); o.scale = (g * min(1, q / .03),) * 3
            else: o.location = AUS; o.scale = (1e-4,) * 3
    return [a[0] for a in A], setze

# ===================================================================== Aufbau
WZR = {'leuchtturm': .10, 'holstentor': .10, 'dom': .15, 'foerderturm': .12, 'muehle': .10, 'musikanten': .085}
def freihalten():
    F = KH.FREI; nah = lambda x, y, r, z: [F[k].append((x, y, r)) for k in F if k in z]
    for k in REIHE:
        z = (k, 'NI') if k == 'HB' else (k, 'RP', 'SL') if k == 'SL' else (k,); n = len(plan.UMFRAGE[k])
        for (x, y, _), r in ((plan.WAPPEN[k], .075), (plan.KALENDER[k], .13), (plan.NADEL[k], .035)): nah(x, y, r, z)
        x, y, _ = plan.SAEULEN[k]; [nah(x + (i - (n - 1) / 2) * plan.SA, y, .085, z) for i in range(n)]
    for n, (x, y, k) in plan.WZ.items():
        if k: nah(x, y, WZR[n] * plan.WZG[n], (k,))
    nah(*plan.RATM[:2], .0, ()); [nah(plan.RATM[0], plan.RATM[1] + .28, .80, ('BE', 'BB', 'ST', 'SN', 'MV'))]
    for m in TEILE:
        for k, x, y, r in getattr(m, 'PLATZ', ()): nah(x, y, r, (k,))
def hol(n): return importlib.import_module(n) if os.path.exists(f'{D}/{n}.py') and n not in os.environ.get('OHNE', '').split(',') else None
TEILE = []
def build(w, h, spp):
    s = reset(w, h, spp); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; licht(); mov, vals, F = [], [], []
    TEILE[:] = [m for m in map(hol, os.environ.get('TEILE', 'wappen,saeulen,faden,rat').split(',')) if m]; freihalten(); KH.karte(float(os.environ.get('DETAIL', 1))); mov += list(KH.GR.values())
    import wz_ein; F.append(wz_ein.stellen(mov, vals)); km, kf = kruemel(); mov += km; F.append(kf)
    for m in TEILE: R_ = m.bauen(); mov += list(R_.mov); vals += list(R_.vals); F.append(R_.setze)
    cam = camera(50, 1.); cam.rotation_mode = 'QUATERNION'; mov.append(cam); vals += [(cam.data, 'lens'), (cam.data.dof, 'focus_distance')]
    def pose(t):
        t = t % L
        for k, g in KH.GR.items(): g.location.z = block(k, t)
        [f(t) for f in F]; c = kamera(t); z = beben(t); cam.data.lens = c[6]; look(cam, tuple(c[:3] + (0, 0, z)), tuple(c[3:6] + (0, 0, z * .4))); cam.data.dof.focus_distance = (Vector(c[:3]) - Vector(c[3:6])).length; cam.data.dof.aperture_fstop = 1.6
    pose.mov, pose.vals, pose.cam, pose.netz = mov, vals, cam, pose; return pose

def bildpunkt(c, p):
    c = np.array(c); f = c[3:6] - c[:3]; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.array(p) - c[:3]; z = d @ f; k = c[6] / 36 * 1920 / z; return 540 + (d @ r) * k, 960 - (d @ u) * k
def ausschnitt():
    """rechnet ohne zu rendern, wo Wappen, Kalender, Säulen und Wahrzeichen im Bild liegen (Pixel in 1080 × 1920)"""
    HO = {'leuchtturm': .30, 'holstentor': .17, 'dom': .36, 'foerderturm': .24, 'muehle': .32, 'musikanten': .24}; kasten = lambda x, y, z0, h, b_: [(x + a * b_, y + c_ * .03, z) for a in (-1, 1) for c_ in (-1, 1) for z in (z0, z0 + h)]
    for k, T in (('SH', (15.75, 19, 23)), ('NW', (24.75, 28, 31.2)), ('SL', (33.1, 37, 41)), ('NI', (42.75, 45, 48.5)), ('HB', (50.75, 55, 60.3)), ('ALLE', (0, 2.45, 4.6, 6.3, 10.1, 12.4, 13.6, 74.6, 76.4))):
        for t in T:
            c = kamera(t); Z = {}
            for q in (REIHE if k == 'ALLE' else (k,)):
                Z['W' + q] = kasten(*plan.WAPPEN[q], .44, .12)
                if k != 'ALLE': n = len(plan.UMFRAGE[q]); Z['Kal'] = kasten(*plan.KALENDER[q], .21, .11); Z['Säulen'] = kasten(*plan.SAEULEN[q], max(v for _, v in plan.UMFRAGE[q]) * plan.KS, (n - 1) / 2 * plan.SA + plan.SB / 2); Z.update({w: kasten(x, y, OBEN[q], HO[w] * plan.WZG[w], WZR[w] * plan.WZG[w]) for w, (x, y, l_) in plan.WZ.items() if l_ == q})
            print(k, t, {n: tuple(int(v) for v in (B[:, 0].min(), B[:, 0].max(), B[:, 1].min(), B[:, 1].max())) for n, B in ((n, np.array([bildpunkt(c, p) for p in P])) for n, P in Z.items())})
    v = [np.linalg.norm(kamera(t + .02)[:3] - kamera(t)[:3]) * 50 for t in np.arange(0, L - .02, .02)]; print('Naht', np.abs(kamera(0) - kamera(L)).max(), 'schnellste Fahrt', round(max(v), 2), 'bei', round(np.argmax(v) * .02, 2), 'tiefste Kamera', round(min(kamera(t)[2] for t in np.arange(0, L, .02)), 2))
if os.environ.get('SZ_TEST') == 'kasten':          # Platzhalter für Wappen, Kalender, Säulen, damit man die Aufteilung sieht
    _b = build
    def build(w, h, spp):
        P = _b(w, h, spp); m = M('platz', '#ffffff', .4)
        for k in REIHE:
            b = Bau('p'); x, y, z = plan.WAPPEN[k]; b.box((.24, .02, .29), (x, y, z + .295), M('p' + k, FARBE[k], .3), .004); b.box((.012, .012, .15), (x, y, z + .075), m); x, y, z = plan.KALENDER[k]; b.box((.22, .08, .21), (x, y, z + .105), m, .004); x, y, z = plan.SAEULEN[k]; n = len(plan.UMFRAGE[k])
            for i, (pa, v) in enumerate(plan.UMFRAGE[k]): b.box((plan.SB, plan.SB, v * plan.KS), (x + (i - (n - 1) / 2) * plan.SA, y, z + v * plan.KS / 2), M('q' + pa, plan.PARTEI[pa], .3), .003)
            b.fertig().parent = KH.GR[k]
        return P
