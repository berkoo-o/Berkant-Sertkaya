"""Leben in der Stadt und die wichtigste Fahrt des Videos: Rettungswagen, fahrende Autos, gehende Leute, Radfahrer.
    ort(t) → ((x, y, z), (rx, ry))   Mitte und Blickrichtung des Rettungswagens zur Videozeit t, auch ohne gebaute Szene (für kamera.py)
    Teil(S)                          baut alles; pose(t, cam) stellt jedes Bild allein aus der Videozeit
Rettungswagen: steht bis zeit.RTW_LOS vor der Rettungswache (gleiche Lage wie g_feuerwehr.RTW, die Physik kennt ihn dort als Hindernis), rollt an den Trümmern vorbei über den Gehweg auf die Straße, die Querstraße hinauf
und parkt vor der Notaufnahme. Der Weg ist gegen alle liegenden Stücke gerechnet (Abstand 0,2 m). Die Modelle in den Zellen feuerwehr und krankenhaus bleiben ausgeblendet.
Alles andere ist aus Akten gebaut: Akt = Weg + Tempo + Zeitspanne. Ein Akt beginnt und endet nur, wenn die Kamera nicht hinschaut (pruefen() rechnet das nach). Eine Naht läuft über das Videoende:
ab zeit._r0 rückwärts bis kurz vor den Anfangsort, in den letzten 0,55 bis 1 s wieder vorwärts, bei t = L genau Ort und Tempo von t = 0."""
from umfeld import *
import zeit as Z
from stadt import PY, QA, QB, XA as RAND0, XB as RAND1, YB as HINTEN
B_, E_, L_ = Z.B, Z.E, Z.L
R0, UM, AN = Z._r0, .35, .55                                     # Rückwärtslauf: Beginn, Dauer des Umkehrens, Dauer des Anfahrens vor dem Videoende (Fahrzeuge brauchen länger, siehe an=)
TOT = Z.B('antwort') + 2.6                                       # Umsetzen für den Rückwärtslauf: Die Kamera steht dicht vor der Staatskasse

# ====================================================================== Wege
def ss_(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def strasse(x, y):
    """liegt der Punkt auf einer Fahrbahn?"""
    x, y = np.asarray(x, float), np.asarray(y, float); r = ((y + 12.5) % PY < 6.5) & (y > -12.5) & (y < 2 * PY - 5.9); return ((x > QA) & (x < QB) & (y > -12.5)) | (r & (x < 80))
def _glatt(v, sig, h):
    """Gaußglättung, an den Enden gerade fortgesetzt (die Enden bleiben liegen)"""
    n = max(1, int(3 * sig / h)); k = np.exp(-.5 * (np.arange(-n, n + 1) * h / sig) ** 2); k /= k.sum(); a = 2 * v[0] - v[n:0:-1] if len(v) > n else np.full(n, v[0]); b = 2 * v[-1] - v[-2:-n - 2:-1] if len(v) > n else np.full(n, v[-1]); return np.convolve(np.concatenate([a, v, b]), k, 'valid')
class Weg:
    """Streckenzug mit runden Ecken; ab(s) → x, y, z, Richtung, Krümmung (s = Meter auf dem Weg, davor und dahinter gerade weiter)"""
    def __init__(s, P, rund=.35, h=.04):
        P = np.array(P, float); d = np.hypot(*np.diff(P, axis=0).T); u = np.concatenate([[0], np.cumsum(d)]); t = np.arange(0, u[-1] + h, h); x, y = (_glatt(np.interp(t, u, P[:, i]), rund, h) for i in (0, 1)); s._fertig(x, y, h)
    def _fertig(s, x, y, h, hoch=None):
        w = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); s.s = w; s.x, s.y = x, y; a = np.unwrap(np.arctan2(np.gradient(y, w), np.gradient(x, w))); s.a = a; s.k = _glatt(np.gradient(a, w), .25, h); s.z = _glatt(np.where(strasse(x, y), -.06, 0.), .10, h) if hoch is None else hoch
        s.lang = w[-1]
    def ab(s, q):
        e = min(max(q, 0.), s.lang); f = lambda v: float(np.interp(e, s.s, v)); a = f(s.a); r = q - e; return f(s.x) + r * math.cos(a), f(s.y) + r * math.sin(a), f(s.z), a, (f(s.k) if r == 0 else 0.)
class Lauf:
    """Weg über der Zeit aus Tempo-Stützen [(t, v), …], dazwischen weich; s(erste Zeit) = 0"""
    def __init__(s, K):
        s.K = K; s.S = [0.]
        for (a, v), (b, w) in zip(K, K[1:]): s.S.append(s.S[-1] + (b - a) * (v + w) / 2)
    def __call__(s, t):
        K = s.K
        if t <= K[0][0]: return (t - K[0][0]) * K[0][1], K[0][1]
        for (a, v), (b, w), q in zip(K, K[1:], s.S):
            if t < b: u = (t - a) / (b - a); return q + (b - a) * (v * u + (w - v) * (u ** 3 - u ** 4 / 2)), v + (w - v) * ss_(u)
        return s.S[-1] + (t - K[-1][0]) * K[-1][1], K[-1][1]
def naht(t, d, v0, v1, an=AN):
    """Weg im Rückwärtslauf (t von vor R0 bis L): kommt mit v1 bei d an, kehrt um, läuft zurück bis kurz vor 0 und ist bei L mit Tempo v0 genau bei 0. Rückgabe (s, v)"""
    if t < R0: return d + v1 * (t - R0), v1
    if t < R0 + UM: x = t - R0; return d + v1 * (x - x * x / 2 / UM), v1 * (1 - x / UM)
    re = L_ - an
    if t >= re: x = t - re; return -v0 * an / 2 + v0 * x * x / 2 / an, v0 * x / an
    a, b = d + v1 * UM / 2, -v0 * an / 2; T = re - R0 - UM; u = (t - R0 - UM) / T; return a + (b - a) * ss_(u), (b - a) * 6 * u * (1 - u) / T
class Akt:
    def __init__(s, P, tempo, von, bis, s0=0., rund=.35, **k): s.weg = P if isinstance(P, Weg) else Weg(P, rund); s.lauf = Lauf(tempo); s.von, s.bis, s.s0, s.k = von, bis, s0, k
    def an(s, t): return s.von <= t < s.bis
    def s_v(s, t): q, v = s.lauf(t); return s.s0 + q, v
class Naht(Akt):
    """über das Videoende: ab von (kurz vor dem Rückwärtslauf) bis L und weiter von 0 bis bis; tempo beginnt bei t = 0; d = Meter, die im Rückwärtslauf zurückgelegt werden"""
    def __init__(s, P, tempo, bis, d, von=TOT, v1=None, s0=0., rund=.35, an=AN, **k): super().__init__(P, tempo, von, bis, s0, rund, **k); s.d = d; s.anf = an; s.v0 = tempo[0][1]; s.v1 = s.v0 if v1 is None else v1
    def an(s, t): return t >= s.von or t < s.bis
    def s_v(s, t):
        if t < s.von: q, v = s.lauf(t)
        else: q, v = naht(t, s.d, s.v0, s.v1, s.anf)
        return s.s0 + q, v
class Rolle:
    """eine Figur oder ein Fahrzeug mit ihren Akten"""
    def __init__(s, art, name, akte, **k): s.art, s.name, s.akte, s.k = art, name, akte, k
    def akt(s, t): return next((a for a in s.akte if a.an(t)), None)
    def lage(s, t):
        """None = nicht zu sehen, sonst (x, y, z, Richtung, s, v, Krümmung, Akt)"""
        t %= L_; a = s.akt(t)
        if a is None: return None
        q, v = a.s_v(t); x, y, z, w, k = a.weg.ab(q); return x, y, z, w, q, v, k, a

# ====================================================================== Fahrt des Rettungswagens
VORN, HECK = 2.22, 1.72                                          # Achsen vor und hinter der Mitte
RAD_R = .36
FW, KH = (9.45, PY - 2.35), (6.75, 59.06)                        # Mitte des Wagens am Anfang und am Ziel
A0 = -.16                                                        # Drehung am Anfang (wie g_feuerwehr.RTW)
def _fahrweg(h=.01):
    """Spur der Hinterachse aus Krümmungsstützen (Länge, Krümmung am Ende): Linksbogen um die Gehwegecke, Spurwechsel nach rechts, weiter Linksbogen in die Vorfahrt, sanft auslaufend"""
    w0 = A0 - math.pi / 2; P = (FW[0] - HECK * math.cos(w0), FW[1] - HECK * math.sin(w0)); k1, k2, ke = 1 / 4.62, .187218, .0233; w3 = ke * 5.3
    T = [(.8, k1), ((math.pi / 2 - w0) / k1 - 1.5, k1), (2.2, 0.), (1., 0.), (1.6, -.0165), (3.4, -.0165), (1.6, 0.), (1.6, .0165), (3.4, .0165), (1.6, 0.), (6.919, 0.), (1.8, k2), ((math.pi / 2 - w3 - k2 * .9 - (k2 + ke) * .8) / k2, k2), (1.6, ke), (5., ke), (.6, 0.)]
    k = [0.]
    for l, b in T: n = max(1, round(l / h)); k += list(k[-1] + (b - k[-1]) * np.arange(1, n + 1) / n)
    k = np.array(k); I = lambda v: np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * h)]); w = w0 + I(k); x, y = P[0] + I(np.cos(w)), P[1] + I(np.sin(w)); u = np.arange(len(k)) * h; q = np.clip((u - u[-1] + 9.) / 9., 0, 1); q = q * q * (3 - 2 * q); x += q * (KH[0] + HECK - x[-1]); y += q * (KH[1] - y[-1]); W = Weg.__new__(Weg); W.s, W.x, W.y, W.a, W.k, W.z, W.lang = u, x, y, w, k, np.zeros(len(k)), u[-1]; return W
FAHRT = _fahrweg()
LOS, DA = Z.RTW_LOS + .15, B_('klinik') + .75                    # Räder rollen, Wagen steht
def _fahrplan(a_an=3.2, a_br=3.2, v_max=12.5, dt=.01):
    """s über der Zeit: so schnell, wie Bögen, Anfahren und Bremsen es erlauben, Querbeschleunigung so gewählt, dass die Fahrt genau DA − LOS dauert; danach zeitlich geglättet"""
    s, k = FAHRT.s, np.abs(FAHRT.k); T = DA - LOS - .5; h = s[1] - s[0]
    def fahrt(q):
        v2 = np.minimum((v_max * math.sqrt(min(q, 1.6) / 1.6)) ** 2, q / np.maximum(k, 1e-4)); v2[0] = v2[-1] = .02
        for i in range(1, len(v2)): v2[i] = min(v2[i], v2[i - 1] + 2 * a_an * h)
        for i in range(len(v2) - 2, -1, -1): v2[i] = min(v2[i], v2[i + 1] + 2 * a_br * h)
        v = np.sqrt(v2); return np.concatenate([[0], np.cumsum(2 * h / (v[1:] + v[:-1]))])
    a, b = .3, 14.
    for _ in range(22): m = (a + b) / 2; (a, b) = (m, b) if fahrt(m)[-1] > T else (a, m)
    t = fahrt(b); g = np.arange(0, DA - LOS + dt, dt); q = np.interp(g - .25, t * T / t[-1], s); n = 24; w = np.exp(-.5 * (np.arange(-n, n + 1) / 9.) ** 2); w /= w.sum(); return g, np.convolve(np.concatenate([np.full(n, q[0]), q, np.full(n, q[-1])]), w, 'valid'), b
_G, _S, QUER = _fahrplan()
S_ZUR = 22.5                                                      # so weit vorn auf dem Fahrweg steht er zu Beginn des Rückwärtslaufs (hinten auf der Querstraße, außerhalb des Bildes dorthin gesetzt)
_z = Z.KARTE['feuerwehr'].z; RTW_DA = min(R0 + UM + 2.75, _z[0] + .80 * (_z[1] - _z[0]))      # wieder an der Rettungswache, solange die Trümmer noch zurückfliegen (ihre Bahnen kreuzen den Weg nicht, nachgerechnet)
def fahrt(t):
    """(Meter der Hinterachse auf dem Fahrweg, Tempo) zur Videozeit t"""
    t %= L_
    if t >= TOT:
        a = R0 - .1; u = (t - a) / (RTW_DA - a); return (S_ZUR, 0.) if u <= 0 else (0., 0.) if u >= 1 else (S_ZUR * (1 - ss_(u)), -S_ZUR * 6 * u * (1 - u) / (RTW_DA - a))
    q = t - LOS; s = float(np.interp(q, _G, _S)); return s, float(np.interp(q + .02, _G, _S) - np.interp(q - .02, _G, _S)) / .04
def ort(t):
    """Mitte und Blickrichtung des Rettungswagens; auch ohne gebaute Szene"""
    x, y, _, a, _ = FAHRT.ab(fahrt(t)[0]); c, s = math.cos(a), math.sin(a); return (x + HECK * c, y + HECK * s, -.06 if strasse(x, y) else 0.), (c, s)
def blaulicht_an(t):
    """0 … 1: weich an ab RTW_LOS, aus nach dem Krankenhaussatz; im Rückwärtslauf noch einmal, solange er rollt"""
    t %= L_; return ss_((t - Z.RTW_LOS) / .5) * (1 - ss_((t - E_('klinik') - .6) / 1.2)) if t < TOT else ss_((t - R0 + 1.) / .5) * (1 - ss_((t - RTW_DA) / .6))

# ---------- Bodenhöhe unter den Rädern ----------
def _hoehe(x, y):
    """Fahrbahn −0,06, Gehweg 0, dazwischen die Kante"""
    return np.where(strasse(x, y), -.06, 0.)
def _radhoehen():
    """Höhe jedes Rades über dem Fahrweg: der Reifen rollt weich über die Kante"""
    c, s = np.cos(FAHRT.a), np.sin(FAHRT.a); R = {}
    for ax, l, b in (('v', VORN + HECK, .86), ('h', 0., .955)):
        for q in (-1, 1): R[ax, q] = _glatt(_hoehe(FAHRT.x + l * c - q * b * s, FAHRT.y + l * s + q * b * c), .16, .01)
    return R                                                     # q = +1: links in Fahrtrichtung
RADZ = _radhoehen()
def _federung(dt=.01):
    """Wanken, Nicken und Hub des Aufbaus über der Fahrzeit als gedämpfte Schwinger, einmal aufsummiert (Weg, Bögen, Bordsteine)"""
    g = np.arange(0, DA - LOS + 3., dt); s = np.interp(g, _G, _S); v = np.gradient(s, dt); a = np.gradient(v, dt); k = np.interp(s, FAHRT.s, FAHRT.k); r = {q: np.interp(s, FAHRT.s, RADZ[q]) for q in RADZ}; mi = sum(r.values()) / 4
    ziel = (.0100 * v * v * k + (r['v', 1] + r['h', 1] - r['v', -1] - r['h', -1]) / 2 / 1.82, .0052 * a + (r['v', 1] + r['v', -1] - r['h', 1] - r['h', -1]) / 2 / 3.94, mi); out = []
    for z, om, ze in zip(ziel, (TAU * 1.0, TAU * 1.25, TAU * 1.5), (.30, .30, .42)):
        x, w, N = z[0], 0., []
        for q in z: w += (om * om * (q - x) - 2 * ze * om * w) * dt; x += w * dt; N.append(x)
        out.append(np.array(N))
    return g, out
_FG, _FED = _federung()

# ====================================================================== Rettungswagen: Modell (Schnauze nach −y, Räder auf z = 0)
WEI = lambda: farbe('#f3f2ec', .25, 0, 1., .03)
GEL = lambda: farbe('#e8c71c', .32, 0, 1., .03)
BLA = lambda: farbe('#24507e', .35, 0, .8, .03)
SWA = lambda: farbe('#1b1d1f', .6)
SCHEIBE = lambda: farbe('#10171c', .06, 0, 1.)
ALU = lambda: farbe('#c2c6c8', .34, .8)
GRAU = lambda: farbe('#55595c', .6)
MILCH = lambda: farbe('#c9d3d6', .25, 0, .6)
def lampe(name, c, grund=None, st=.1):
    """Leuchtfläche mit eigenem Material, deren Stärke sich in pose() ändert"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); b.inputs['Base Color'].default_value = srgb(grund or c); b.inputs['Roughness'].default_value = .18; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Emission Color'].default_value = srgb(c); b.inputs['Emission Strength'].default_value = st; return m, b.inputs['Emission Strength']
def seitendruck(vorn_rechts, px=300):
    """Aufdruck einer Kofferseite: y −0,98 … 3,06, z 0,86 … 2,70; vorn_rechts = die Schnauze liegt im Bild rechts (Seite −x)"""
    a0, a1, z0, z1 = -.98, 3.06, .86, 2.70; W, H = round((a1 - a0) * px), round((z1 - z0) * px); im = Image.new('RGB', (W, H), '#f3f2ec'); d = ImageDraw.Draw(im); X = (lambda y: (a1 - y) * px) if vorn_rechts else (lambda y: (y - a0) * px); Y = lambda z: (z1 - z) * px; f = lambda n: ImageFont.truetype(f'{D}/font_IT800.ttf', n)
    def feld(ya, yb, za, zb, c): p, q = sorted((X(ya), X(yb))); d.rectangle((round(p), round(Y(zb)), round(q), round(Y(za))), fill=c)
    feld(a0, a1, 1.10, 1.58, '#e8c71c'); feld(a0, a1, 1.58, 1.61, '#24507e'); n = 26; w = (a1 - a0) / n
    for i in range(n):
        for j in (0, 1): feld(a0 + i * w, a0 + (i + 1) * w, .86 + j * .12, .98 + j * .12, '#24507e' if (i + j) % 2 else '#e8c71c')
    g = 40
    while d.textlength('RETTUNGSDIENST', font=f(g)) < (a1 - a0) * px * .80: g += 3
    d.text((X((a0 + a1) / 2 + .02), Y(1.335)), 'RETTUNGSDIENST', font=f(g), fill='#1b3f66', anchor='mm'); d.text((X(2.47), Y(2.12)), '112', font=f(round(.60 * px)), fill='#24507e', anchor='mm')
    c, s_ = X(1.02), px * .62; L = [(-.62, 0), (-.34, 0), (-.26, -.16), (-.18, 0), (-.10, 0), (-.05, .13), (.04, -.52), (.14, .44), (.21, 0), (.32, 0), (.40, -.13), (.47, 0), (.66, 0)]; d.line([(c + u * s_, Y(2.12) + v * s_) for u, v in L], fill='#24507e', width=round(px * .032), joint='curve'); return im
def heckdruck(px=300):
    """Heckklappen: Warnstreifen, Zeile RETTUNG, weiß oben"""
    B, H = 2.0, 2.06; W, K = round(B * px), round(H * px); y0 = K - round(.62 * px); y, x = np.mgrid[:K, :W]; q = ((np.abs(x - W / 2) - (y - y0) * .85) // (.19 * px)).astype(int) % 2; A = np.where(q[..., None] == 1, np.array(hexrgb('#24507e')), np.array(hexrgb('#e8c71c'))).astype(np.uint8); im = Image.fromarray(A); d = ImageDraw.Draw(im)       # Warnstreifen laufen von der Mitte nach außen unten
    d.rectangle((0, 0, W, y0 - 1), fill='#f3f2ec'); d.rectangle((0, y0 - round(.30 * px), W, y0 - 1), fill='#e8c71c'); d.rectangle((0, y0 - round(.33 * px), W, y0 - round(.30 * px)), fill='#24507e'); f = lambda n: ImageFont.truetype(f'{D}/font_IT800.ttf', n)
    g = round(.20 * px)
    while d.textlength('RETTUNGS', font=f(g)) > .66 * px: g -= 1          # zwischen Griffstange und Leuchten
    for x, t in ((W / 2 - .49 * px, 'RETTUNGS'), (W / 2 + .49 * px, 'DIENST')): d.text((x, y0 - .15 * px), t, font=f(g), fill='#1b3f66', anchor='mm')
    return im
def netz_aus(o):
    """Objekt mit ausgewerteten Modifikatoren als festes Netz"""
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return me
def ausschneiden(me, ax, r=.45):
    """Radkästen aus einem Körper schneiden; Schnittflächen dunkel"""
    o = link(bpy.data.objects.new('k', me)); weg = []; dk = farbe('#141618', .85)
    for y in ax:
        for q in (-1, 1): n = Netz('aus'); n.zyl((q * (1.09 - .46), y, .39), (q * 1.4, y, .39), r, dk, 40); n.box((.77, 2 * r, .5), (q * 1.015, y, .14), dk); c = link(bpy.data.objects.new('aus', n.netz())); weg.append(c)
    for c in weg: m = o.modifiers.new('b', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.use_self = True; m.material_mode = 'TRANSFER'
    me2 = netz_aus(o); [bpy.data.objects.remove(c) for c in weg]; return me2
def rtw_aufbau(M):
    """Rumpf ohne Räder; M = Leuchtmaterialien (bl, br: Blaulicht links/rechts, front, brems, blink)"""
    import g_feuerwehr as GF
    fase, profil, rund = GF.fase, GF.profil, GF.rund; O = []; wei, ge, bl, sw, gl, alu, gr, mg = WEI(), GEL(), BLA(), SWA(), SCHEIBE(), ALU(), GRAU(), MILCH()
    n = Netz('kabine'); fase(n, profil([(-3.06, .40), (-3.16, .52), (-3.15, .98), (-2.98, 1.13), (-2.34, 1.29), (-1.66, 2.10), (-1.40, 2.24), (-1.0, 2.26), (-1.0, .40)], -.99, .99), wei, .05, 3); O.append(ausschneiden(n.netz(), (-VORN,)))
    n = Netz('koffer'); fase(n, bm_quader((-1.09, -1.04, .46), (1.09, 3.12, 2.78)), wei, .07, 3); O.append(ausschneiden(n.netz(), (HECK,)))
    n = Netz('rtw'); fase(n, profil([(-1.02, 2.20), (-1.72, 2.20), (-1.60, 2.46), (-1.22, 2.74), (-1.02, 2.76)], -.98, .98), wei, .05, 3); n.box((1.10, 5.9, .2), (0, 0, .42), sw); n.box((1.9, 1.9, .10), (0, -.1, .46), sw)
    # Windschutzscheibe mit Rahmen, Wischern und Spiegelung der Haube
    d = Vector((0, .68, .81)).normalized(); f = Vector((0, -d.z, d.y)); q0, q1 = Vector((0, -2.34, 1.29)), Vector((0, -1.66, 2.10)); V = lambda x, s, t: Vector((x, 0, 0)) + q0.lerp(q1, s) + f * t; n.flach([V(-.92, .02, .006), V(.92, .02, .006), V(.84, .97, .006), V(-.84, .97, .006)], sw); n.flach([V(-.87, .06, .010), V(.87, .06, .010), V(.79, .92, .010), V(-.79, .92, .010)], gl)
    for x_ in (-.45, .25): n.zyl(V(x_, .08, .02), V(x_ + .30, .5, .02), .008, sw, 6); n.zyl(V(x_ + .16, .16, .018), V(x_ + .42, .62, .018), .006, sw, 6)
    n.box((1.5, .010, .012), (0, -2.995, 1.128), gr, 0, (.23, 0, 0)); [n.box((.010, .62, .010), (q * .80, -2.66, 1.214), gr, 0, (.245, 0, 0)) for q in (-1, 1)]       # Fugen der Motorhaube
    for q in (-1, 1):
        xa = q * .992; P = lambda L, m, t: n.flach([(xa + q * t, a, b) for a, b in L], m); P([(-2.20, 1.36), (-1.16, 1.36), (-1.16, 2.06), (-1.62, 2.06)], sw, .001); P([(-2.10, 1.40), (-1.21, 1.40), (-1.21, 2.01), (-1.60, 2.01)], gl, .004)
        n.box((.006, .012, 1.46), (xa, -1.10, 1.24), sw); n.box((.006, .012, .42), (xa, -2.22, 1.12), sw); n.box((.006, 1.12, .012), (xa, -1.66, .52), sw); n.box((.022, .17, .034), (xa + q * .012, -1.30, 1.20), sw, .008); n.zyl((xa, -1.44, 1.20), (xa + q * .008, -1.44, 1.20), .018, alu, 12)
        rund(n, (.20, .10, .30), (q * 1.12, -2.16, 1.46), sw, .035); n.box((.012, .004, .24), (q * 1.02, -2.107, 1.46), sw); n.flach([(q * 1.03, -2.108, 1.33), (q * 1.20, -2.108, 1.33), (q * 1.20, -2.108, 1.59), (q * 1.03, -2.108, 1.59)], farbe('#9fb0ba', .03, 1.)); n.zyl((q * .98, -2.12, 1.40), (q * 1.06, -2.15, 1.42), .022, sw, 10); n.box((.02, .05, .05), (q * 1.222, -2.17, 1.46), M['blink'], .008)
        n.box((.008, .62, .34), (xa, -1.42, .98), ge); n.box((.008, .40, .24), (xa, -2.86, .92), ge); n.box((.008, .62, .04), (xa, -1.42, 1.17), bl)
        xb = q * 1.0935
        # Kofferseite: Fenster mit dunklem Rand, Schiebetür rechts, Staufachklappen, Griffe, Rammleiste, Trittstufe
        n.box((.010, .60, .44), (xb, -.42, 2.10), sw, .004); n.box((.014, .53, .37), (xb, -.42, 2.10), mg, .004); [n.box((.004, .010, 1.82), (xb, yy, 1.70), gr) for yy in (-.84, .20)]; n.box((.004, 1.05, .010), (xb, -.32, 2.61), gr); n.box((.03, .06, .24), (xb, .11, 1.86), sw, .010); n.box((.03, .07, 1.10), (xb + q * .004, .26, 2.655), alu, .008, (math.pi / 2, 0, 0)) if q > 0 else None
        n.box((.03, .54, .07), (xb, .36, .54), gr, .012); n.box((.03, 1.02, .07), (xb, 2.62, .54), gr, .012); n.box((.16, .86, .035), (q * 1.02, -.42, .44), alu, .008); [n.box((.05, .05, .022), (q * 1.095, yy, 2.69), M['br' if q < 0 else 'bl'], .008) for yy in (.45, 2.75)]
        n.box((.012, .07, .035), (xb, 2.98, .68), licht('#ffa53a', .6), .004); n.box((.012, .07, .035), (xa, -2.55 + .02, .98), licht('#ffa53a', .6), .004)
        for yy, x_, st in ((-VORN, .995, 1), (HECK, 1.0945, 1)): n.zug([(q * x_, yy + .462 * math.cos(a), .39 + .462 * math.sin(a)) for a in np.linspace(-.05, math.pi + .05, 25)], .016, gr, 8)
        # Front: Scheinwerfer mit Rand, Tagfahrlicht, Nebellampe, Frontblitzer
        rund(n, (.36, .10, .22), (q * .74, -3.12, .86), sw, .035); n.box((.17, .02, .13), (q * .80, -3.175, .86), M['front'], .012); n.box((.09, .02, .13), (q * .655, -3.175, .86), licht('#fff3dc', .5), .012); n.box((.09, .02, .05), (q * .885, -3.172, .765), M['blink'], .008); n.dreh([(0, .0), (.05, .0), (.056, .014)], (q * .72, -3.176, .47), licht('#fff3dc', .5), 16, (0, -1, 0)); n.box((.12, .03, .05), (q * .30, -3.168, .945), M['bl' if q > 0 else 'br'], .010)
        # Heck: Leuchtenstapel, Eckblaulichter, Türscharniere, Griffstange
        for z_, m, h_ in ((1.02, M['brems'], .22), (1.26, M['blink'], .16), (1.43, licht('#f7f3ea', .3), .10)): n.box((.11, .03, h_), (q * .97, 3.125, z_), m, .012)
        n.box((.13, .02, .60), (q * .97, 3.118, 1.22), sw, .010); n.box((.13, .018, .60), (q * .97, 3.116, 1.22), sw); [n.zyl((q * 1.02, 3.13, z_), (q * 1.02, 3.13, z_ + .12), .018, alu, 10) for z_ in (.70, 1.72, 2.48)]; n.box((.52, .010, .56), (q * .46, 3.124, 2.14), sw, .004); n.box((.46, .012, .50), (q * .46, 3.126, 2.14), mg, .004); n.zug([(q * .09, 3.12, 1.15), (q * .09, 3.165, 1.18), (q * .09, 3.165, 1.62), (q * .09, 3.12, 1.65)], .012, sw, 8); kuppel(n, q * .90, 2.93, 2.77, M['bl' if q > 0 else 'br'], .085, .13); kuppel(n, q * .78, -1.36, 2.655, M['bl' if q > 0 else 'br'], .10, .15); n.box((.50, .15, .095), (q * .27, -1.36, 2.70), M['bl' if q > 0 else 'br'], .03)
    n.box((1.78, .20, .03), (0, -1.36, 2.648), sw, .01); n.box((.05, .16, .10), (0, -1.36, 2.70), farbe('#e6e7e4', .4), .01); n.box((.006, .010, 2.0), (0, 3.124, 1.66), sw); n.box((2.0, .30, .06), (0, 3.02, .40), gr, .012); n.box((1.7, .16, .05), (0, 3.05, .46), alu, .010); n.box((.50, .012, .11), (0, 3.128, .74), farbe('#f7f6f1', .4), .004)
    rund(n, (1.96, .16, .26), (0, -3.10, .50), gr, .04); rund(n, (.94, .04, .24), (0, -3.145, .85), sw, .02); [n.box((.86, .02, .014), (0, -3.17, .765 + i * .042), alu) for i in range(5)]; n.box((.50, .015, .11), (0, -3.185, .50), farbe('#f7f6f1', .4), .004); n.box((1.5, .014, .13), (0, -3.150, 1.045), ge)
    # Dach: Klimagerät, Entlüfter, Reling, Antenne, Dachluke
    n.box((.90, .82, .10), (-.12, .55, 2.83), farbe('#e4e6e4', .4), .035); [n.box((.70, .02, .012), (-.12, .30 + i * .10, 2.884), gr) for i in range(6)]; n.dreh([(.0, 0), (.16, 0), (.17, .05), (.12, .09), (0, .10)], (.45, 1.9, 2.78), farbe('#e4e6e4', .4), 24); n.box((.62, .62, .035), (-.32, 2.05, 2.79), mg, .015); n.zyl((.62, -.55, 2.78), (.70, -.42, 2.93), .006, sw, 6); [n.zug([(q * .96, -.80, 2.77), (q * .96, -.70, 2.815), (q * .96, 2.55, 2.815), (q * .96, 2.65, 2.77)], .013, alu, 8) for q in (-1, 1)]
    O.append(n.netz()); T = []
    for me in O: setort(me); T.append(link(bpy.data.objects.new('teil', me)))
    o = zusammen(T, 'rtw_rumpf'); s1 = GF.seitenfeld(Matrix(), '-x', -1.0925, -.98, 3.06, .86, 2.70, bildmat('rtw_druck_r', seitendruck(True), .28, .8)); s2 = GF.seitenfeld(Matrix(), '+x', 1.0925, -.98, 3.06, .86, 2.70, bildmat('rtw_druck_l', seitendruck(False), .28, .8)); h = GF.feldnetz([Vector(p) for p in ((1.0, 3.1215, .62), (-1.0, 3.1215, .62), (-1.0, 3.1215, 2.68), (1.0, 3.1215, 2.68))], bildmat('rtw_druck_h', heckdruck(), .28, .8)); return o, [setort(m) for m in (s1, s2, h)]
def kuppel(n, x, y, z, m, r=.10, h=.17): n.zyl((x, y, z), (x, y, z + .035), r * 1.12, farbe('#1d2023', .4), 20); n.dreh([(r, 0), (r, h * .6), (r * .86, h * .88), (r * .45, h), (0, h)], (x, y, z + .035), m, 20)
def kind(me, eltern, lage_=(0, 0, 0), rz=0., name='verkehr'): o = link(bpy.data.objects.new(name, me)); o.parent = eltern; o.location = lage_; o.rotation_euler = (0, 0, rz); return o
def leer(name, eltern=None, lage_=(0, 0, 0)): o = link(bpy.data.objects.new(name, None)); o.parent = eltern; o.location = lage_; return o
class Rettungswagen:
    def __init__(s):
        import g_feuerwehr as GF
        M, s.L = {}, {}
        for k, c, g, st in (('bl', '#2b62ff', '#1c3f9c', .2), ('br', '#2b62ff', '#1c3f9c', .2), ('front', '#fff1d6', '#f4efe2', .6), ('brems', '#ff2a16', '#7a1410', .2), ('blink', '#ffa030', '#c9701a', .15)): M[k], s.L[k] = lampe('rtw_' + k, c, g, st)
        s.E = leer('rtw'); s.F = leer('rtw_feder', s.E, (0, 0, .62)); rumpf, bild = rtw_aufbau(M); rumpf.parent = s.F; rumpf.location = (0, 0, -.62); rumpf.name = 'rtw_rumpf'; [kind(b, s.F, (0, 0, -.62), name='rtw_druck') for b in bild]; s.R = []
        for q in (-1, 1):
            n = Netz('rad'); n.X = lage((0, 0, -RAD_R)); GF.rad(n, 0, 0, RAD_R, .24, q); me = setort(n.netz())
            for y, x in ((-VORN, .86), (HECK, .955)): a = leer('rtw_achse', s.E, (q * x, y, RAD_R)); r = kind(me, a, name='rtw_rad'); s.R.append((a, r, 'v' if y < 0 else 'h', -q))      # Schnauze −y: +x liegt links
        s.P = []
        for q, y, z in ((1, -1.36, 3.15), (-1, -1.36, 3.15), (1, 2.93, 3.15), (-1, 2.93, 3.15)):
            l = bpy.data.lights.new('blaulicht', 'POINT'); l.color = (.10, .26, 1.); l.shadow_soft_size = .25; l.energy = 0.; o = link(bpy.data.objects.new('blaulicht', l)); o.parent = s.F; o.location = (q * .85, y, z - .62); o.visible_camera = False; o.visible_glossy = False; s.P.append((l, 'bl' if (q > 0) == (y < 0) else 'br'))
    def pose(s, t):
        q, v = fahrt(t); x, y, _, a, k = FAHRT.ab(q); c, si = math.cos(a), math.sin(a); s.E.location = (x + HECK * c, y + HECK * si, 0.); s.E.rotation_euler = (0, 0, a + math.pi / 2); h = {i: float(np.interp(q, FAHRT.s, z)) for i, z in RADZ.items()}
        tt = t % L_ - LOS
        if 0 <= tt and t % L_ < TOT: wank, nick, hub = (float(np.interp(tt, _FG, F)) for F in _FED)
        else: wank = max(-.03, min(.03, .006 * v * v * k)) + (h['v', 1] + h['h', 1] - h['v', -1] - h['h', -1]) / 2 / 1.82; nick = (h['v', 1] + h['v', -1] - h['h', 1] - h['h', -1]) / 2 / 3.94; hub = sum(h.values()) / 4
        s.F.location.z = .62 + hub; s.F.rotation_euler = (-nick, -wank, 0.); lenk = math.atan((VORN + HECK) * s.lenkung(t, q)); s.lenk = lenk
        for A, r, ax, seite in s.R: A.location.z = RAD_R + h[ax, seite]; A.rotation_euler = (0, 0, lenk if ax == 'v' else 0.); r.rotation_euler = (q / RAD_R, 0, 0)      # vorwärts (−y): Drehung um +x
        an = blaulicht_an(t); f = 2 * TAU * (t % L_ - Z.RTW_LOS) * .85; p = {'bl': (.5 + .5 * math.sin(f)) ** 1.6, 'br': (.5 - .5 * math.sin(f)) ** 1.6}; roll = ss_(abs(v) / .3)
        for i in ('bl', 'br'): s.L[i].default_value = .2 + an * (1.2 + 11. * p[i])
        for l, i in s.P: l.energy = an * (4. + 85. * p[i])
        br = max(0., -(fahrt(t + .06)[1] - fahrt(t - .06)[1]) / .12) if v > .2 else 0.; s.L['brems'].default_value = .25 + 2.6 * ss_((br - .5) / 1.2) + .9 * an * (1 - roll); s.L['front'].default_value = .6 + 2.6 * an
    def lenkung(s, t, q):
        """Krümmung für die Vorderräder: schon im Stand ein wenig eingeschlagen, am Ziel geradegestellt"""
        k = FAHRT.ab(min(q + .55, FAHRT.lang))[4]; t %= L_; return k * (ss_((t - Z.RTW_LOS + .15) / .75) if t < TOT else 1.) * (1 - ss_((t - RTW_DA + .3) / .6) if t >= TOT else 1.)

class Wolke:
    """Staub an der Rettungswache: Schwaden, die beim Anfahren über den Wagen ziehen, und kleine Fahnen hinter den Hinterrädern (nur vorwärts)"""
    def __init__(s, seed=8):
        r = random.Random(seed); me = bpy.data.meshes.new('schwade'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(staub_mat()); s.P = []
        for i in range(34): s._neu(me, Z.RTW_LOS - 1.5 + 2.1 * i / 34 + r.uniform(-.1, .1), Vector((r.uniform(5.2, 9.6), PY + r.uniform(-5.6, -.8), r.uniform(.2, 1.3))), Vector((r.uniform(.5, 1.9), r.uniform(-1.1, .2), r.uniform(.1, .5))), r.uniform(.75, 1.5), r.uniform(1.7, 2.9), .40, r)
        for i in range(26):
            t = LOS + .15 + 1.9 * i / 26; x, y, _, a, _ = FAHRT.ab(fahrt(t)[0]); q = 1 if i % 2 else -1; s._neu(me, t, Vector((x - q * .95 * math.sin(a) - .3 * math.cos(a), y + q * .95 * math.cos(a) - .3 * math.sin(a), .12)), Vector((-.7 * math.cos(a) + r.uniform(-.3, .3), -.7 * math.sin(a) + r.uniform(-.3, .3), .12)), r.uniform(.26, .42), r.uniform(.8, 1.3), .26, r)
    def _neu(s, me, *a): o = link(bpy.data.objects.new('schwade', me)); o.visible_shadow = False; o.hide_render = True; r = a[-1]; s.P.append((o, *a[:-1], r.random() * TAU))
    def pose(s, t, cam):
        t %= L_
        for o, t0, p, v, gr, dau, kraft, ro in s.P:
            u = t - t0; k = u / dau; aus = u <= 0 or k >= 1
            if o.hide_render != aus: o.hide_render = aus
            if aus: continue
            q = 1 - math.exp(-1.3 * u); o.location = p + v * q; g = gr * (.5 + 1.2 * q); o.scale = (g, g, g); o.color = (1, 1, 1, kraft * ss_(u / .35) * (1 - ss_((k - .3) / .7))); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = cam.rotation_quaternion @ Euler((0, 0, ro + .2 * u)).to_quaternion()

# ====================================================================== Autos
def auto_teile(c, typ):
    """wie krlib.auto_netz, aber mit eigenen Rädern: (Rumpf, Rad, [(x, y) der vier Räder], Radhalbmesser)"""
    e = krlib_auto(c, typ, False); bpy.context.view_layer.update(); cut_ = [o for o in e.children if o.get('weg')]; k = next(o for o in e.children if o.name.startswith('karosse')); me = bpy.data.meshes.new_from_object(k.evaluated_get(bpy.context.evaluated_depsgraph_get())); k.modifiers.clear(); k.data = me; [bpy.data.objects.remove(o) for o in cut_]
    L, B, *_ = AUTO[typ]; rr = .335 if typ != 'suv' else .37; P = [(q * (B / 2 - .125), y) for y in (-L / 2 + .92, L / 2 - .95) for q in (-1, 1)]; R_ = [o for o in e.children if o.name.split('.')[0] in ('rad', 'felge', 'sp')]; eins = [o for o in R_ if abs(o.location.x - P[0][0]) < .02 and abs(o.location.y - P[0][1]) < .02]
    for o in R_:
        if o not in eins: bpy.data.objects.remove(o)
        else: o.parent = None; o.location = o.location - Vector((P[0][0], P[0][1], rr))
    r = netz(eins, 'autorad'); return setort(netz([e], f'wagen_{typ}')), setort(r), P, rr
import krlib; krlib_auto = krlib.auto
class Auto:
    N = {}
    def __init__(s, rolle):
        c, typ = rolle.k['farbe'], rolle.k['typ']; s.r = rolle; rumpf, rad, P, s.rr = Auto.N.setdefault((c, typ), None) or auto_teile(c, typ); Auto.N[c, typ] = (rumpf, rad, P, s.rr); s.E = leer('auto_' + rolle.name); s.F = leer('feder', s.E, (0, 0, .5)); s.k = kind(rumpf, s.F, (0, 0, -.5)); s.wb = P[2][1] - P[0][1]; s.R = []; L, B, *_ = AUTO[typ]; hv, he = AUTO[typ][3], AUTO[typ][7]
        for x, y in P: a = leer('achse', s.E, (x, y, s.rr)); s.R.append((a, kind(rad, a), y < 0))
        s.M, s.L = {}, {}
        for i, f, g in (('br', '#ff2a16', '#6a120e'), ('bk', '#ffa030', '#b8701e')): s.M[i], s.L[i] = lampe(f'auto_{rolle.name}_{i}', f, g)
        n = Netz('lampen'); n.box((.30, .03, .05), (0, L / 2 - .02, he + .02), s.M['br'], .01)
        for q in (-1, 1): n.box((.34, .03, .055), (q * (B / 2 - .30), L / 2 + .002, he - .115), s.M['br'], .012, (0, 0, q * .20))
        s.br = kind(setort(n.netz()), s.F, (0, 0, -.5)); n = Netz('blinker'); [n.box(g, p, s.M['bk'], .01) for q in (1 if rolle.k.get('blink', 'r') == 'l' else -1,) for g, p in (((.10, .05, .05), (q * (B / 2 - .13), -L / 2 + .24, hv - .14)), ((.03, .10, .035), (q * (B / 2 - .01), -L / 2 + 1.42, hv + .02)), ((.10, .04, .06), (q * (B / 2 - .12), L / 2 - .05, he - .22)))]; s.bk = kind(setort(n.netz()), s.F, (0, 0, -.5)); s.alle = [s.k, s.br, s.bk] + [r for _, r, _ in s.R]; s.da = None
    def pose(s, t):
        p = s.r.lage(t); da = p is not None
        if da != s.da: s.da = da; [setattr(o, 'hide_render', not da) for o in s.alle]
        if not da: return
        x, y, z, a, q, v, k, A = p; s.E.location = (x, y, -.06); s.E.rotation_euler = (0, 0, a + math.pi / 2); v1, v0 = (A.s_v(u)[1] if A.an(u % L_) else v for u in (t % L_ + .05, t % L_ - .05)); b = (v1 - v0) / .1; b = max(-5., min(5., b)); s.F.rotation_euler = (-.0042 * b, -.0035 * v * abs(v) * k, 0); l = math.atan(s.wb * k)
        for e, r, vo in s.R: e.rotation_euler = (0, 0, l if vo else 0.); r.rotation_euler = (q / s.rr, 0, 0)
        s.L['br'].default_value = .15 + 1.6 * ss_((-b - .4) / 1.) * (v >= 0) + (.9 if A.k.get('bremst') and abs(v) < .1 else 0.); w = A.k.get('blink'); u = t % L_; s.L['bk'].default_value = .12 + (3.4 * ss_((math.sin(TAU * 1.45 * (u - w[0])) + .25) / .5) if w and w[0] < u < w[1] else 0.)

# ====================================================================== Leute
class Geher:
    """Figur mit Gehzyklus, die auch weich stehen bleibt (Lage steht) und sich nach links umsehen kann (d0 … d7)"""
    SCHRITT = 1.43
    def __init__(s, rolle):
        s.r = rolle; w = rolle.k['wer']; s.schau = any('schau' in a.k for a in rolle.akte) and w[0] == 'p'; s.lagen = [f'g{i}' for i in range(8)] + ([f'd{i}' for i in range(8)] if s.schau else ['steht']); s.o, _, s.K = figuren.bewegt(w, s.lagen, s=rolle.k.get('s', 1.)); s.o.name = 'geher_' + rolle.name; s.l = s.SCHRITT * rolle.k.get('s', 1.) * (.77 if w[0] == 'k' else 1.); s.da = None; s.ph = rolle.k.get('ph', 0.)
    def pose(s, t):
        p = s.r.lage(t); da = p is not None
        if da != s.da: s.da = da; s.o.hide_render = not da
        if not da: return
        x, y, z, a, q, v, k, A = p; s.o.location = (x, y, z + .004); s.o.rotation_euler = (0, 0, a + math.pi / 2); u = (q / s.l * 8 + s.ph) % 8; i = int(u) % 8; f = u - int(u); geh = ss_(abs(v) / .55); W = [0.] * len(s.lagen); W[i] += (1 - f) * geh; W[(i + 1) % 8] += f * geh
        if s.schau: w = A.k.get('schau'); g = 7 * float(np.interp(t % L_, [c[0] for c in w], [c[1] for c in w])) if w else 0.; j = min(6, int(g)); h = g - j; W[8 + j] += (1 - h) * (1 - geh); W[9 + j] += h * (1 - geh)
        else: W[8] += 1 - geh
        for (key, _), w_ in zip(s.K, W[1:]): key.value = w_
class Radfahrer:
    """Fahrrad mit drehenden Rädern und Kurbel; die Figur sitzt darauf, beugt sich vor und tritt (Arme und Beine per Zwei-Gelenk-Rechnung auf Lenker und Pedale)"""
    KY, KZ, KR = .12, .33, .165; SITZ = (.215, 1.005); GRIFF = (-.315, 1.045)
    def __init__(s, rolle):
        s.r = rolle; c = rolle.k['farbe']; s.E = leer('rad_' + rolle.name); n = Netz('rahmen'); f = farbe(c, .3, .2, .6); sw = farbe('#17191b', .7); m = farbe('#c4c8ca', .25, 1.); T = ((0, .52, .35), (0, .12, .33), (0, .235, .84), (0, .222, .76), (0, -.36, .82), (0, -.385, .74), (0, -.52, .35), (0, -.345, .97))
        [n.zyl(T[a], T[b], r, f, 10) for a, b, r in ((1, 2, .018), (3, 4, .018), (1, 5, .021), (6, 7, .016))]; [n.zyl((q * .045, .52, .35), (q * .02, T[b][1], T[b][2]), .010, f, 8) for q in (-1, 1) for b in (1, 3)]; n.box((.15, .26, .05), (0, .245, .895), sw, .022); n.zug([(-.27, -.27, .99), (-.24, -.33, 1.0), (-.06, -.37, .99), (.06, -.37, .99), (.24, -.33, 1.0), (.27, -.27, .99)], .012, m, 8); [n.zyl((q * .275, -.262, .99), (q * .235, -.335, 1.0), .017, sw, 8) for q in (-1, 1)]
        for y in (-.52, .52): n.zug([(0, y + .355 * math.cos(a), .35 + .355 * math.sin(a)) for a in np.linspace(.25 if y > 0 else 1.0, 2.6 if y > 0 else 2.9, 16)], .012, farbe(c, .35, .2), 6)
        n.box((.05, .05, .06), (0, -.43, .90), farbe('#e6e3d8', .3), .012); n.box((.16, .34, .02), (0, .56, .76), sw, .006); [n.zyl((q * .06, .52, .37), (q * .06, .60, .75), .007, sw, 6) for q in (-1, 1)]; n.box((.05, .03, .04), (0, .735, .75), farbe('#8a201a', .4), .008); s.ra = kind(setort(n.netz()), s.E)
        n = Netz('laufrad'); n.ring(.335, (0, 0, 0), sw, .017, 40, 8); n.ring(.310, (0, 0, 0), m, .010, 40, 6); n.zyl((-.04, 0, 0), (.04, 0, 0), .022, m, 12); [n.zyl((.03 * (-1) ** i, 0, 0), (0, .31 * math.cos(a), .31 * math.sin(a)), .0022, m, 4) for i, a in enumerate(np.arange(18) * TAU / 18)]; me = setort(n.netz()); s.raeder = [kind(me, s.E, (0, y, .35)) for y in (-.52, .52)]
        n = Netz('kurbel'); n.zyl((.035, 0, 0), (.045, 0, 0), .095, m, 24); [n.box((.018, .025, s.KR + .02), (q * .075, 0, q * s.KR / 2), m, .004) for q in (-1, 1)]; n.zyl((-.08, 0, 0), (.08, 0, 0), .016, m, 10); s.kurbel = kind(setort(n.netz()), s.E, (0, s.KY, s.KZ)); n = Netz('pedal'); n.box((.085, .07, .020), (0, 0, 0), sw, .005); me = setort(n.netz()); s.ped = [kind(me, s.E) for _ in (0, 1)]
        w = rolle.k['wer']; q = figuren._netz(w, 'steht').copy(); s.S = figuren.punkte(w, 'steht'); s.mensch = kind(q, s.E, name='radler'); s.me = q; s.helm = kind(s._helm(rolle.k.get('helm', '#e9e7df')), s.E); s.alle = [s.ra, *s.raeder, s.kurbel, *s.ped, s.mensch, s.helm]; s.da = None; s._gelenke()
    def _helm(s, c):
        n = Netz('helm'); m = farbe(c, .35, 0, .7); K = 7; pr = [(.118 * math.cos(a), .125 * math.sin(a)) for a in np.linspace(-.05, math.pi / 2, K)]; n.dreh([(r, z) for r, z in pr], (0, 0, 0), m, 28); n.dreh([(.119, -.008), (.126, .004), (.119, .016)], (0, 0, 0), farbe('#24282b', .6), 28); [n.zug([(x, .115 * math.cos(a), .128 * math.sin(a) + .003) for a in np.linspace(.5, math.pi - .5, 9)], .007, farbe('#24282b', .6), 6) for x in (-.045, 0, .045)]; me = n.netz(); me.transform(Matrix.Diagonal((1., 1.28, 1.08, 1.))); return setort(me)
    def _gelenke(s):
        S = s.S; x, z = np.abs(S[:, 0]), S[:, 2]; ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1)); s.arm = s._arme(S); s.links = S[:, 0] > 0; b = ~s.arm
        s.HZ, s.NZ, s.FZ = .90, .485, .085; s.wbein = np.where(b, ramp(z, .99, .82), 0.); s.wknie = np.where(b, ramp(z, .56, .41), 0.); s.wfuss = np.where(b, ramp(z, .13, .07), 0.); s.wrumpf = np.where(b, ramp(z, .84, 1.06), 1.); s.wkopf = np.where(b, ramp(z, 1.44, 1.54), 0.); s.SZ, s.EZ = 1.40, 1.115; s.wober = np.where(s.arm, ramp(z, 1.44, 1.33), 0.); s.wunter = np.where(s.arm, ramp(z, 1.17, 1.06), 0.)
    def _arme(s, S):
        """Ärmel und Hände sind eigene Teile des Netzes: zusammenhängende Teile, die ganz außen liegen"""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        F = figuren._daten(s.r.k['wer'])[0]; e = np.concatenate([F[:, :2], F[:, 1:]]); n = len(S); k, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False); a = np.zeros(n, bool)
        for i in range(k):
            m = l == i
            if np.abs(S[m, 0]).min() > .12 and .66 < S[m, 2].mean() < 1.46: a |= m
        return a
    @staticmethod
    def _dreh(P, w, a, y0, z0):
        """Punkte um die x-Achse durch (y0, z0) drehen, Winkel a mal Gewicht w; positiv = nach vorn (−y) kippen für Punkte oberhalb"""
        c, si = np.cos(a * w), np.sin(a * w); y, z = P[:, 1] - y0, P[:, 2] - z0; P[:, 1] = y0 + y * c - z * si; P[:, 2] = z0 + y * si + z * c
    @staticmethod
    def _zwei(p, q, a, b):
        """Zwei-Gelenk: Abstand p → q mit Gliedern a, b; Rückgabe (Winkel der Strecke gegen unten, Winkel am ersten Gelenk, Beugung)"""
        dy, dz = q[0] - p[0], q[1] - p[1]; d = min(math.hypot(dy, dz), a + b - .004); w = math.atan2(-dy, -dz); g = math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d)))); k = math.pi - math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b)))); return w, g, k
    def figur(s, ph):
        P = s.S.astype(float).copy(); (hy, hz), neig = s.SITZ, .60
        for q in (0, 1):
            m = s.links if q == 0 else ~s.links; g = ph + math.pi * q; pe = (s.KY - s.KR * math.sin(g), s.KZ + s.KR * math.cos(g)); kn = (pe[0] + .10, pe[1] + .105); w, a, k = s._zwei((hy, hz - .02), kn, s.HZ - s.NZ, s.NZ - s.FZ); M = m.astype(float)
            fuss = (w + a) - k + .22; s._dreh(P, s.wfuss * M, fuss, 0, s.FZ); s._dreh(P, s.wknie * M, k, 0, s.NZ); s._dreh(P, s.wbein * M, -(w + a), 0, s.HZ)
        sch = (hy - math.sin(neig) * (s.SZ - s.HZ), hz + math.cos(neig) * (s.SZ - s.HZ)); w, a, k = s._zwei(sch, s.GRIFF, s.SZ - s.EZ, s.EZ - .80); A = s.arm.astype(float)
        s._dreh(P, s.wunter * A, -k, 0, s.EZ); s._dreh(P, s.wober * A, -(w - a) - neig, 0, s.SZ); s._dreh(P, s.wkopf, -neig * .80, 0, 1.48); s._dreh(P, s.wrumpf, neig, 0, s.HZ); P[:, 1] += hy; P[:, 2] += hz - s.HZ; P[s.arm, 0] *= 1.08; return P, neig
    def pose(s, t):
        p = s.r.lage(t); da = p is not None
        if da != s.da: s.da = da; [setattr(o, 'hide_render', not da) for o in s.alle]
        if not da: return
        x, y, z, a, q, v, k, A = p; s.E.location = (x, y, z); s.E.rotation_euler = (0, 0, a + math.pi / 2); s.E.rotation_euler[1] = max(-.3, min(.3, .075 * v * abs(v) * k)); [setattr(r, 'rotation_euler', (q / .352, 0, 0)) for r in s.raeder]; ph = q / 2.35 * 1.35 + .6; s.kurbel.rotation_euler = (ph, 0, 0)
        for i, o in enumerate(s.ped): g = ph + math.pi * i; o.location = ((.125, -.125)[i], s.KY - s.KR * math.sin(g), s.KZ + s.KR * math.cos(g))
        P, neig = s.figur(ph); s.me.vertices.foreach_set('co', P.astype(np.float32).ravel()); s.me.update(); hz = 1.622 - 1.48; ky = s.SITZ[0] - math.sin(neig) * (1.48 - s.HZ); kz = s.SITZ[1] + math.cos(neig) * (1.48 - s.HZ); w = neig * .20; s.helm.location = (0, ky - math.sin(w) * hz, kz + math.cos(w) * hz); s.helm.rotation_euler = (w + .06, 0, 0)

# ====================================================================== Besetzung: wer wann wo geht und fährt (Stadtkoordinaten)
_fw, _ra, _st = Z.KARTE['feuerwehr'].P[0][0], Z.KARTE['rathaus'].P[0][0], Z.STRASSE
AUF = E_('frage') + 1.05                                          # Ende der ersten Akte: Die Kamera ist bei der Lohnabrechnung
KA = E_('kasse') + 1.0                                            # die Kamera verlässt die Staatskasse
def _besetzung():
    g = lambda *v: [(0., v[0])] + [(a, b) for a, b in v[1:]]; H = Z.RTW_LOS; K = B_('klinik'); R = []
    P = lambda name, wer, akte, **k: R.append(Rolle('geher', name, akte, wer=wer, **k)); A = lambda name, c, typ, akte, **k: R.append(Rolle('auto', name, akte, farbe=c, typ=typ, **k)); F = lambda name, wer, c, akte, **k: R.append(Rolle('rad', name, akte, wer=wer, farbe=c, **k))
    vb = _fw - 7.4                                                # Vorbeiflug vom Theater zur Feuerwache
    # ---------- Fußgänger ----------
    P('a', 'p0', [Naht([(14.1, 19.2), (13.75, 20.1), (13.75, 26.4), (14.2, 27.6), (14.2, 40)], g(1.35), AUF, 1.4, v1=0.), Akt([(14.2, 15.2), (14.2, 26)], [(vb, 1.05)], vb, _fw - 1.2), Akt([(14.2, 78.), (14.2, 62.), (13.95, 60.9)], [(_st - 9., 1.35), (_st + .1, 1.35), (_st + .9, 0.)], _st - 9., E_('strasse') + .9)])
    P('b', 'p3', [Naht([(13.05, 20.6), (13.3, 18.6), (13.35, 6.)], g(1.05), AUF - .4, 2.5, v1=0.), Akt([(13.4, 27.2), (13.4, 12.)], [(vb, 1.2)], vb, _fw - 1.0)])
    P('c', 'p1', [Naht([(13.55, 17.1), (22.6, 17.1), (24., 17.4), (40., 17.4)], g(1.2), AUF, 1., v1=0.), Akt([(28., 49.95), (13.4, 49.95), (6., 49.95)], [(H - 1.4, 1.1), (H + 1.8, 1.1), (H + 2.7, 0.), (K - 2.0, 0.), (K - 1.3, 1.25)], H - 1.4, K + 5.5)])
    P('d', 'k1', [Naht([(13.55, 16.5), (22.6, 16.5), (24., 16.8), (40., 16.8)], g(1.2), AUF, 1., s0=.1, v1=0.), Akt([(28., 49.35), (13.4, 49.35), (6., 49.35)], [(H - 1.4, 1.1), (H + 1.8, 1.1), (H + 2.7, 0.), (K - 1.95, 0.), (K - 1.25, 1.25)], H - 1.4, K + 5.5)], ph=3.)
    P('e', 'p4', [Naht([(23.6, 18.2), (13.7, 18.2), (2., 18.2)], g(1.3), AUF, 1.5, v1=0.), Akt([(21.85, 42.3), (21.85, 60)], [(AUF + 1., 0.), (H + 1.0, 0.), (H + 1.6, 1.2), (H + 2.9, 1.2), (H + 3.7, 0.), (H + 7.4, 0.), (H + 8.2, 1.2)], AUF + 1., K + .2, schau=[(H + 3.4, 0.), (H + 4.4, .8), (H + 5.4, .8), (H + 6.8, 0.)])])
    P('f', 'p5', [Naht([(21.75, 14.8), (21.75, 18.6), (22.9, 19.9), (22.9, 26.4), (21.9, 28.), (21.9, 40.)], g(1.4), AUF, 1.6, v1=0.), Akt([(48., -5.45), (18., -5.45)], [(AUF + .5, 1.3)], AUF + .5, KA + .6)])
    P('g', 'p6', [Naht([(21.85, 51.), (21.85, 45.4), (21.75, 44.6), (21.75, 30.)], g(1.3), AUF, 5.)])
    P('h', 'p7', [Naht([(14.2, 43.6), (14.2, 60)], g(1.25), AUF, 5.), Akt([(-2.3, 49.9), (-2.3, 58.2), (-1.7, 58.9), (1.2, 58.9), (1.85, 59.5)], [(K - 3., 0.), (K - 2.0, 0.), (K - 1.3, 1.25), (K + 7.4, 1.25), (K + 8.2, 0.)], K - 3., _st)])
    P('i', 'p8', [Naht([(11.2, -13.9), (60., -13.9)], g(1.12), KA, 5.2), Akt([(-15., 50.5), (20., 50.5)], [(K - 2.8, 1.25), (K + 5.5, 1.25), (K + 6.5, 0.)], K - 2.8, _st + .6)])
    P('j', 'p2', [Naht([(11.1, -14.52), (60., -14.52)], g(1.12), KA, 5.2), Akt([(-15., 49.88), (20., 49.88)], [(K - 2.8, 1.25), (K + 5.55, 1.25), (K + 6.6, 0.)], K - 2.8, _st + .6)], ph=1.7)
    P('k', 'p9', [Naht([(25.4, -13.15), (12., -13.15), (-20., -13.2)], g(1.), KA, 5., von=E_('schule') - 1., v1=0.), Akt([(-12.7, 58.35), (-5.4, 58.35), (-4.8, 58.85), (-1.5, 58.85), (-.75, 58.2), (-.75, 40.)], [(K - 3., 1.25), (K + 6.4, 1.25), (K + 7.2, 0.), (B_('muell') + 4.9, 0.), (B_('muell') + 5.6, 1.3)], K - 3., _st + 1.)])
    P('l', 'p0', [Naht([(28.5, 18.05), (5., 18.05)], g(1.2), AUF, 3.5, v1=0.)], ph=5.)
    P('m', 'p7', [Naht([(47.5, 18.2), (70., 18.2)], g(1.15), AUF, 3., von=E_('schule') - 1., v1=0.)], ph=2.)
    P('n', 'k3', [Naht([(47.4, 18.8), (70., 18.8)], g(1.15), AUF, 3., von=E_('schule') - 1., v1=0.)], ph=6.)
    P('o', 'p5', [Naht([(-14., 50.3), (20., 50.3)], g(1.3), AUF, 5.), Akt([(13.6, 50.16), (-20., 50.16)], [(K + 1.6, 1.3)], K + 1.6, _st + 1.)], ph=4.)
    P('q', 'p4', [Naht([(2.2, 58.85), (-4.8, 58.85), (-5.4, 58.35), (-12.6, 58.35), (-20., 57.9)], g(1.25), AUF, 5.)], ph=1.)
    # ---------- Autos ----------
    A('A', '#d5d9db', 'kombi', [Naht([(19.25, 11.1), (19.2, 26.), (19.5, 34.), (19.5, 110.)], [(0., 5.2), (3., 8.)], AUF, 2.9, v1=0., rund=2., an=1.), Akt([(19.55, 18.), (19.55, 100.)], [(_fw - 2.6, 6.), (_fw + 1.5, 7.), (_fw + 3.2, 6.)], _fw - 2.6, H + 1.2, rund=2.)])
    A('B', '#31536b', 'limo', [Naht([(16.45, 44.2), (16.45, 10.)], [(0., 6.4), (1.5, 6.4), (5.1, 0.)], AUF, 2., v1=0., rund=2., an=1., bremst=True), Akt([(16.35, 84.8), (16.35, 56.), (15.68, 49.), (15.68, 20.)], [(H - .8, 9.), (H + 2.6, 8.), (H + 5.3, 0.)], H - .8, K + .6, rund=2.2, bremst=True, blink=(H + 2.6, K - .4))])
    A('C', '#cfa648', 'klein', [Naht([(17.7, 21.2), (70., 21.2)], [(0., 4.2), (.9, 5.2), (1.7, 5.2), (4.15, 0.)], AUF - .6, .6, v1=0., rund=1.6, an=.85, bremst=True), Akt([(16.35, 98.), (16.35, 40.)], [(_st - 4.4, 7.5), (_st - 1.7, 7.5), (_st + 1.15, 0.)], _st - 4.4, E_('strasse') + 1.0, rund=2., bremst=True, blink=(_st + 1.2, _st + 9.))])
    A('D', '#5f7a5a', 'suv', [Naht([(18.2, -10.9), (30.6, -10.9), (34.2, -8.7), (40.2, -8.7), (44., -10.9), (75., -10.9)], [(0., 1.3), (3.4, 6.5)], AUF, 1., von=E_('schule') - 1., v1=0., rund=1.6)])
    A('G', '#ece8dc', 'bus', [Akt([(53., -7.62), (10., -7.62)], [(E_('lohn') - 1.4, 6.2), (B_('kasse') + .3, 6.2), (KA + .3, 0.)], E_('lohn') - 1.4, vb + 1.6, rund=2., bremst=True)])
    # ---------- Radfahrer ----------
    F('R', 'p6', '#2f7f8f', [Naht([(20.82, 13.), (20.82, 60)], g(4.2), AUF, 4.8, v1=0., an=.85), Akt([(16.0, 78.), (16.0, 61.), (13.4, 57.0), (-20., 57.0)], [(K - .4, 4.4), (K + 2.6, 4.4), (K + 3.6, 4.)], K - .4, B_('muell') + 4.8, rund=1.3)], helm='#ece9df')
    F('Q', 'p1', '#8a6f3a', [Naht([(15.14, 49.), (15.14, 5.)], [(0., 4.), (3.8, 4.), (5.6, 1.6)], AUF - .7, 3., v1=0., an=.85)], helm='#3f6f86')
    return _kanten(R)
def im_bild(t, p, rand=.4):
    """liegt der Punkt (Stadtkoordinaten) zur Videozeit t im Bild? Rand in Metern am Ziel"""
    import kamera
    z, az, ho, w, d = kamera.werte(t); a, e = math.radians(az), math.radians(ho); v = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); r = np.array((math.cos(a), math.sin(a), 0.)); o = np.cross(v, r); q = np.array(p, float) - z; f = d / max(d - q @ v, 1e-3); return abs(q @ r) * f < w / 2 + rand * f and -w * 8 / 9 - rand * f < q @ o * f < w * 8 / 9 + rand * f
def _kanten(R):
    """Anfang und Ende jedes Aktes auf den nächsten Augenblick schieben, in dem die Figur nicht im Bild ist (die Kamera kann sich noch ändern)"""
    try: import kamera; kamera.werte(0.)
    except Exception: return R
    for r in R:
        m = dict(geher=.6, rad=1.2, auto=2.9)[r.art]
        for i, a in enumerate(r.akte):
            da = lambda t: im_bild(t, (*a.weg.ab(a.s_v(t)[0])[:2], .8), m); N = isinstance(a, Naht)
            weit = lambda t: 300 if abs(a.s_v(t)[1]) < .02 else 40          # wer steht, darf auch lange vorher oder nachher schon da sein
            if N:
                alt = max([x.bis for x in r.akte if x is not a] + [E_('strasse') + 1.]); u = sorted((alt + .1 * j for j in range(int((R0 - .3 - alt) / .1))), key=lambda t: abs(t - a.von)); a.von = next((t for t in u if not im_bild(t, (*a.weg.ab(a.s0 + naht(t, a.d, a.v0, a.v1, a.anf)[0])[:2], .8), m)), a.von)
            else:
                vor = max([0.] + [x.bis for x in r.akte if x is not a and x.bis <= a.von + .01]); a.von = next((a.von - .1 * j for j in range(weit(a.von)) if a.von - .1 * j > vor and not da(a.von - .1 * j)), a.von)
            nach = min([x.von for x in r.akte if x is not a and x.von >= a.bis - .01] + [E_('polizei')]); a.bis = next((a.bis + .1 * j for j in range(weit(a.bis)) if a.bis + .1 * j < nach and not da(a.bis + .1 * j)), a.bis)
    return R
ROLLEN = _besetzung()

# ====================================================================== Baustein
def auffahrt(P, z=(-.058, .028, .004)):
    """Asphaltkeil über eine Bordsteinkante: P = (x0, x1, y Kante, Richtung zur Fahrbahn ±1) entlang x oder ('y', y0, y1, x Kante, Richtung)"""
    n = Netz('auffahrt'); m = asphalt('#56595c'); quer = P[0] == 'y'; a, b, k, r = P[1:] if quer else P; Q = [(k + r * .62, z[0] - .01), (k + r * .60, z[0]), (k + r * .19, z[1]), (k - r * .03, z[1]), (k - r * .16, z[2] + .004), (k - r * .16, -.05), (k + r * .19, -.05)]
    Q = Q if (r > 0) != quer else Q[::-1]; n.prisma(Q, a, b, m, 'y' if quer else 'x'); o = fest(n); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o
class Teil:
    def __init__(s, S):
        s.weg = []; s._ausblenden(S); s.R = Rettungswagen(); s.W = Wolke(); s.T = [dict(auto=Auto, geher=Geher, rad=Radfahrer)[r.art](r) for r in ROLLEN]
        # abgesenkte Bordsteine: Ausfahrt der Rettungswache, Einfahrt zur Notaufnahme um die Ecke herum
        auffahrt((9.9, 14.62, PY - 6.08, -1)); auffahrt((10.6, 14.62, 57.92, -1)); auffahrt(('y', 58.02, 60.3, 14.78, 1)); n = Netz('zufahrt'); n.box((2.62, 2.42, .012), (13.32, 59.26, .002), asphalt('#56595c')); ge = farbe('#f3c11b', .7); [n.box((.5, .12, .006), (12.35 + i * .85, 60.38, .0095), ge) for i in range(3)]; fest(n)
    def _ausblenden(s, S):
        """Die Rettungswagen der Zellen (hier fährt meiner), das parkende Auto auf seinem Weg, alle mitten im Schritt erstarrten Figuren auf Straßen und Wegen und die Leute vor den Häusern, die sonst im Rückwärtslauf aufblitzen"""
        nah = lambda o, x, y: o.parent is not None and o.parent.name.startswith('zelle_') and abs(o.location.x - x) + abs(o.location.y - y) < .02
        for o in S.obj.get('feuerwehr', ()):
            if nah(o, 9.45, -2.35) or (':auto' in o.name and nah(o, 12.9, -7.7)): s.weg.append(o)
        for o in S.obj.get('krankenhaus', ()):
            if nah(o, 6.75, -4.76): s.weg.append(o)
        s.weg += [o for o in bpy.data.objects if o.name.startswith('baum') and o.parent is None and 13.5 < o.location.y < 17 and 9. < o.location.x < 13.]          # stünde beim Abbiegen genau vor dem Rettungswagen
        for g, O in S.obj.items():
            for o in O:
                if o.type != 'MESH' or not (':mensch' in o.name or ':kh_person' in o.name): continue
                p = o.matrix_basis.translation; d = o.data.name
                if p.y < -.3 and p.z < .3 and any(q in d for q in ('_geht', '_g1', '_g5')):
                    if 'sani' in d: s._sani(S, o)
                    s.weg.append(o)
            if g != 'krankenhaus': s.weg += list(S.leute.get(g, ()))
        s.weg = list(dict.fromkeys(s.weg))
    def _sani(s, S, o):
        """der Sanitäter an der Trage steht, statt im Schritt zu erstarren"""
        G = S.G.get('krankenhaus')
        if G is None: return
        vor = set(bpy.data.objects); G.person(None, 'p3', 'steht2', None, 0, 'sani', o.matrix_basis.copy()); q = next(x for x in bpy.data.objects if x not in vor); q.parent = o.parent; q.name = 'kran:sani'
    def pose(s, t, cam):
        for o in s.weg: o.hide_render = True
        s.R.pose(t); s.W.pose(t, cam); [x.pose(t) for x in s.T]
def pruefen():
    """Beginnt oder endet ein Akt im Bild? Rückgabe [(Name, Zeit, Ort)]; leer = alles außerhalb des Bildes"""
    out = []
    for r in ROLLEN:
        for a in r.akte:
            for t in (a.von, a.bis - .001):
                p = r.lage(t)
                if p and im_bild(t, (p[0], p[1], .8), .3): out.append((r.name, round(t, 2), round(p[0], 1), round(p[1], 1)))
    return out + [('RTW', TOT, *ort(u)[0]) for u in (TOT - .001, TOT) if im_bild(TOT, ort(u)[0], 3.)]
if __name__ == '__main__':
    print('Fahrt', round(LOS, 2), '…', round(DA, 2), 'Länge', round(FAHRT.lang, 1), 'm; schnellstens', round(float(np.gradient(_S, .01).max()), 1), 'm/s; quer', round(QUER, 2), 'm/s²'); print('im Bild gewechselt:', pruefen()); [print(round(t, 1), [round(q, 2) for q in ort(t)[0]], [round(q, 2) for q in ort(t)[1]], round(fahrt(t)[1], 1)) for t in np.arange(LOS, DA + .5, .5)]
