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
def st(k, d, az, el, dx=-.012, dz=.212): x, y = plan.STATION[k]; return orb((x + dx, y, OBEN[k] + dz), d, az, el)
VX, VY, VZ = plan.VORSCHAU
FAHRT = [   # (Beginn, Ende, Lage am Beginn, Lage am Ende)
    (-.60, .06, orb((-.70, .52, 0), 8.30, 0, 52), orb((-.70, .52, 0), 8.20, 0, 51.5)),                                                  # Karte von oben, alles bündig
    (2.45, 4.30, orb((-.74, .30, .1), 8.05, -3, 42), orb((-.74, .30, .1), 7.85, 0, 41.5)),                                             # Totale: alle fünf Blöcke
    (6.10, 9.90, orb((VX + .02, VY + .20, .53), 4.45, 5, 30), orb((VX + .02, VY + .17, .50), 3.80, -3, 29)),                          # die zwei neutralen Säulen, dahinter die Länder
    (11.90, 13.90, orb((-.74, .14, .1), 7.95, -2, 42), orb((-.73, .16, .1), 7.80, 1, 42)),                                            # „als Rangliste“: noch einmal alle fünf
    (15.95, 23.00, st('SH', 1.84, 6, 25), st('SH', 1.72, -4, 24)),
    (24.35, 31.20, st('NW', 1.84, -6, 25), st('NW', 1.72, 4, 24)),
    (32.85, 41.10, st('SL', 1.84, 6, 25), st('SL', 1.72, -4, 24)),
    (42.70, 48.50, st('NI', 1.88, -6, 25, -.012), st('NI', 1.76, 4, 24, -.012)),
    (50.45, 60.45, st('HB', 1.86, 6, 25), st('HB', 1.74, -4, 24)),                                                       
    (63.40, 67.00, orb((1.12, .55, .16), 3.45, -7, 36), orb((1.12, .55, .16), 3.25, 0, 35)),                                          # Bundesrat
    (69.30, 72.30, orb((1.12, .375, .15), 2.28, 0, 35), orb((1.12, .375, .15), 2.16, 4, 34)),                                           # die Prämie
    (74.60, 76.40, orb((-.74, .12, .1), 7.95, 3, 42), orb((-.73, .14, .1), 8.05, 2, 43)),                                             # Schlussfrage: alle fünf
    (L - .60, L + .06, None, None)]
HUB = {4.30: 0, 9.90: 0, 13.90: .05, 23.00: .42, 31.20: .40, 41.10: .35, 48.50: .10, 60.45: .30, 67.00: .0, 72.30: .3}                 # zusätzlicher Bogen nach oben während der Flüge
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
    world(color='#e6edf3', strength=.60); nt = bpy.context.scene.world.node_tree; aus = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); b0 = next(n for n in nt.nodes if n.type == 'BACKGROUND'); b1 = nt.nodes.new('ShaderNodeBackground'); b1.inputs[0].default_value = srgb('#dfebf3'); lp = nt.nodes.new('ShaderNodeLightPath'); mi = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mi.inputs[0]); nt.links.new(b0.outputs[0], mi.inputs[1]); nt.links.new(b1.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], aus.inputs[0])          # der Himmel über dem Horizont hell, das Licht bleibt gleich
    r = Vector((-.62, -.42, .66)).normalized(); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 3.7; l.angle = math.radians(2.6); l.color = (1., .94, .86); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = r.to_track_quat('Z', 'Y').to_euler()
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
    for n, (x, y, k) in plan.WZ.items():
        if k: nah(x, y, WZR[n] * plan.WZG[n], (k,))
    nah(*plan.RATM[:2], .0, ()); [nah(plan.RATM[0], plan.RATM[1] + .28, .80, ('BE', 'BB', 'ST', 'SN', 'MV'))]
    for m in TEILE:
        for k, x, y, r in getattr(m, 'PLATZ', ()): nah(x, y, r, (k,))
def hol(n): return importlib.import_module(n) if os.path.exists(f'{D}/{n}.py') and n not in os.environ.get('OHNE', '').split(',') else None
TEILE = []
def build(w, h, spp):
    s = reset(w, h, spp); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; licht(); mov, vals, F = [], [], []
    TEILE[:] = [m for m in map(hol, os.environ.get('TEILE', 'schilder,balken,leitfaden,rat').split(',')) if m]; freihalten(); KH.karte(float(os.environ.get('DETAIL', 1))); mov += list(KH.GR.values())
    import wz_ein; F.append(wz_ein.stellen(mov, vals)); km, kf = kruemel(); mov += km; F.append(kf)
    for m in TEILE:
        R_ = m.bauen(); mov += list(R_.mov); vals += list(R_.vals); F.append(R_.setze)
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('rat_duese_')]          # keine Ringe: die Kugeln springen einfach aus dem Land
    cam = camera(50, 1.); cam.rotation_mode = 'QUATERNION'; mov.append(cam); vals += [(cam.data, 'lens'), (cam.data.dof, 'focus_distance')]
    def pose(t):
        t = t % L
        for k, g in KH.GR.items(): g.location.z = block(k, t)
        [f(t) for f in F]; c = kamera(t); z = beben(t); cam.data.lens = c[6]; look(cam, tuple(c[:3] + (0, 0, z)), tuple(c[3:6] + (0, 0, z * .4))); cam.data.dof.focus_distance = (Vector(c[:3]) - Vector(c[3:6])).length; cam.data.dof.aperture_fstop = 2.0
    pose.mov, pose.vals, pose.cam, pose.netz = mov, vals, cam, pose; return pose

def bildpunkt(c, p):
    c = np.array(c); f = c[3:6] - c[:3]; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.array(p) - c[:3]; z = d @ f; k = c[6] / 36 * 1920 / z; return 540 + (d @ r) * k, 960 - (d @ u) * k
def ausschnitt():
    """rechnet ohne zu rendern, wo Wappen, rechte Seite und Länder im Bild liegen (Pixel in 1080 × 1920): links, rechts, oben, unten"""
    import balken as B_; kasten = lambda x, y, z0, h, b_: [(x + a * b_, y + c_ * .03, z) for a in (-1, 1) for c_ in (-1, 1) for z in (z0, z0 + h)]; auss = lambda P: (lambda B: tuple(int(v) for v in (B[:, 0].min(), B[:, 0].max(), B[:, 1].min(), B[:, 1].max())))(np.array(P))
    for k, T in zip(REIHE, ((15.95, 20, 23), (24.35, 28, 31.2), (32.85, 37, 41), (42.45, 45, 48.5), (50.45, 55, 60.45))):
        for t in T:
            c = kamera(t); x, y, z = plan.SAEULEN[k]; b_, A = B_.masse(k); Z = {'Wappen': kasten(*plan.WAPPEN[k], .37, .105)}; [Z.__setitem__(pa, kasten(x + xo, y, z, we * plan.KS, b_ / 2)) for (pa, we), xo in zip(plan.UMFRAGE[k], B_.xort(k))]; [Z.__setitem__(w, kasten(x_, y_, OBEN[k], {'leuchtturm': .30, 'dom': .36, 'foerderturm': .24, 'muehle': .32, 'musikanten': .24}[w] * plan.WZG[w], WZR[w] * plan.WZG[w])) for w, (x_, y_, l_) in plan.WZ.items() if l_ == k]
            print(k, t, {n: auss([bildpunkt(c, p) for p in P]) for n, P in Z.items()})
    for t in (0, 1.0, 2.45, 4.3, 11.9, 13.9, 74.6, 76.4):
        c = kamera(t); print('ALLE', t, {k: auss([bildpunkt(c, (*p, OBEN[k])) for r in ringe(k) for p in r[0][::4]]) for k in REIHE})
    for t in (6.1, 9.9): c = kamera(t); print('Vorschau', t, auss([bildpunkt(c, p) for i in (0, 1) for p in kasten(VX + (i - .5) * plan.SA * B_.VG * 1.04, VY, VZ, .26 * B_.VG, plan.SB * B_.VG / 2)]))
    v = [np.linalg.norm(kamera(t + .02)[:3] - kamera(t)[:3]) * 50 for t in np.arange(0, L - .02, .02)]; print('Naht', np.abs(kamera(0) - kamera(L)).max(), 'schnellste Fahrt', round(max(v), 2), 'bei', round(np.argmax(v) * .02, 2), 'tiefste Kamera', round(min(kamera(t)[2] for t in np.arange(0, L, .02)), 2))
NAMEN = {'SH': (-.06, 1.80), 'NW': (-1.10, -.12), 'SL': (-1.32, -1.24), 'NI': (.02, .55), 'HB': (-.67, 1.07)}      # Mitte des Ländernamens auf dem Block
def namen(f0=130, f1=250, bis=4.86):
    """Bildorte der Ländernamen für die Textebene: superwahljahr/namen.json (nach jeder Änderung an FAHRT neu schreiben)"""
    json.dump(dict(f0=f0, bis=bis, ort={k: [[round(float(v), 2) for v in bildpunkt(kamera(f / 50), (*NAMEN[k], OBEN[k]))] for f in range(f0, f1 + 1)] for k in REIHE}), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'namen.json'), 'w'))
def kugelbahn():
    """Bildorte der roten Kugel auf jedem Flug, zum Prüfen"""
    import leitfaden as F
    for a, z, t0, t1, h, s_ in F.LEG:
        P = F.bahn(a, z, h, s_); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; S /= S[-1]; aus = []
        for t in np.linspace(t0, t1, 9): x = (t - t0) / (t1 - t0); k = x ** 3 * (x * (6 * x - 15) + 10); p = [np.interp(k, S, P[:, j]) for j in range(3)]; aus.append(tuple(int(v) for v in bildpunkt(kamera(t), p)))
        print(f'{t0:.2f}–{t1:.2f}', aus)
