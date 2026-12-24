"""Superwahljahr, Baustein „roter Faden mit Stecknadeln“: gezwirnter Wollfaden von Land zu Land (plan.REIHE) und zum Bundesrat.
Aufruf:  R = faden.bauen() (nach karte(), die Buchsen hängen an GR);  R.setze(t) je Bild;  pose.mov += R.mov;  das Fadennetz ändert sich je Bild: im Film nach frame_set R.netz(t) (oder R.setze(t)) aufrufen.
Rechnung: Jeder Punkt des Garns hat eine feste Bogenlänge s ab dem Start, daran hängen Drehung, Fasern und Farbe – beim Wachsen rutscht nichts. Ruhelage = C(s); l(t) = ausgegebene Länge.
Hinter der Berührstelle c liegt das Garn in Ruhe, davor fliegt es: zwischen zwei Nadeln im Bogen, an der Nadel als gestrecktes Ende (Evolvente), das sich herumwickelt."""
import sys; sys.dont_write_bytecode = True
import plan; from plan import OBEN, WEG, LAND, L
from st_tafel_teile import *
from g_teile import Bau, G_, _map, _rau, _bump, _mal, _misch, _bereich
TAU = 2 * math.pi

# ===================================================================== Orte: Vorschlag für plan.NADEL (die Punkte des Plans lagen teils neben den Blöcken oder der Faden lief durch Wappen und Säulen)
NADEL = {'SH': (-.02, 1.60, .264), 'NW': (-.50, .262, .264), 'SL': (-1.28, -.925, .264), 'NI': (.185, .64, .264), 'HB': (-.51, 1.18, .384)}
FUEHR = (.155, .77, .264)                                           # kleine Führungsnadel mit Messingkopf: lenkt SH → NW östlich um Säulen und Wappen von Niedersachsen herum
RATN = (plan.RATM[0], plan.RATM[1] + .112 / .58 * plan.RATG, plan.RATM[2])      # Nadel im Bundesrat: Mitte, zwischen Schild und Rednerpult
PLATZ = [(k, x, y, .045) for k, (x, y, z) in NADEL.items()] + [('NI', *FUEHR[:2], .035)]      # (Land, x, y, r) frei von Bäumen, Häusern, Hügeln
RF, RN, RA = .0080, .0036, .0122                                    # Radius des Fadens, der Nadel, der Wicklung (Fadenmitte um die Nadelachse)
KUGEL, KLEIN_ = .028, .0135                                         # Radius der roten Kugel, des Messingkopfs der Führungsnadel
STEIG = .0182                                                       # Höhe je Windung
FREI_, FREI0, UEB = .055, .020, .070                                # gestrecktes freies Ende beim Wickeln, beim Anlegen, Übergangsweg; in Ruhe steht das Ende FREI_ + UEB / 2 = 9 cm über (in Karteneinheiten .09)
# je Halt: Name, x, y, Boden, Höhe der ersten Windung über dem Boden, Mindestdrehung (Umläufe), Kugelradius
HALT = [('SH', *NADEL['SH'], .222, 1.9, KUGEL), ('FN', *FUEHR, .172, .75, KLEIN_), ('NW', *NADEL['NW'], .222, 1.75, KUGEL), ('SL', *NADEL['SL'], .222, 1.75, KUGEL), ('NI', *NADEL['NI'], .222, 1.75, KUGEL), ('HB', *NADEL['HB'], .222, 1.75, KUGEL), ('RA', *RATN, .33, 1.75, KUGEL)]
DS = .0034                                                          # Abstand der Garnringe
GANG = .043                                                         # eine volle Drehung des Zwirns

# ===================================================================== Zeiten
AN0 = (12.52, 13.80)                                                # der Faden kommt aus dem Ring, klettert an der SH-Nadel hoch und wickelt sich fest
LEG = [(WEG['SH'] - .25, LAND['NW'] - .12, 0, 2), (WEG['NW'] - .25, LAND['SL'] - .12, 2, 3), (WEG['SL'] - .25, LAND['NI'] - .12, 3, 4), (WEG['NI'] - .25, LAND['HB'] - .12, 4, 5), (plan.WOANDERS + .3, plan.RAT + .5, 5, 6)]      # Beginn, Ende (die Spitze ist spätestens LAND − .35 an der Nadel, danach rollt das Wickeln aus), Halt von, bis
ZUR = (plan.FRAGE + .6, plan.SINK['HB'] - .75)                      # Rückzug
HOCH = {0: .17, 1: .15, 2: .30, 3: .34, 4: .30, 5: .30}             # Bogenhöhe der fliegenden Spitze je Stück (Halt i → i + 1)
SEIT_ = {0: .05, 1: -.05, 2: .10, 3: .12, 4: -.05, 5: .10}           # seitlicher Schwung (plus = links der Flugrichtung)

def weich(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def flugzeit(x): x = cl(x); return x ** 3 * (20 + x * (-45 + x * (36 - 10 * x)))             # zügig los, lang ausrollend (Tempo ~ x²(1 − x)³)
_x = np.linspace(0, 1, 4001); _v = weich(0, .22, _x) * (1 - weich(.70, 1., _x)); _q = np.r_[0, np.cumsum((_v[1:] + _v[:-1]) / 2)]; _q /= _q[-1]
def rueckzeit(x): return float(np.interp(x, _x, _q))
def gl(A, s_, ds=DS): return gaussian_filter1(A, s_ / ds)
def gaussian_filter1(A, s_):
    from scipy.ndimage import gaussian_filter1d; return gaussian_filter1d(A, s_, axis=0, mode='nearest')

# ===================================================================== Ruhelage
class Bahn:
    """C (n, 3) Ruhelage, S Bogenlänge, s1[i] / s2[i] = Beginn / Ende der Wicklung am Halt i"""
    def __init__(b):
        H = HALT; n = len(H); P = np.array([h[1:3] for h in H]); d = P[1:] - P[:-1]; th = np.arctan2(d[:, 1], d[:, 0]); V = []; b.s1, b.s2 = [0.] * n, [0.] * n; laenge = lambda: sum(np.linalg.norm(np.diff(np.vstack(V), axis=0), axis=1)) if V else 0.
        rund = lambda i, ph, r, z: np.stack([P[i, 0] + r * np.cos(ph), P[i, 1] + r * np.sin(ph), z], 1); b.z0 = [h[3] + h[4] for h in H]; b.zo = []
        # SH: aus dem Ring am Fuß senkrecht heraus, in einer Schraube die Nadel hinauf, dann die Wicklung
        ph1 = th[0] - math.pi / 2; w = np.linspace(0, 1, 1500); auf = (ph1 + math.radians(118.)) % TAU; dre = TAU * 2.0; phc = ph1 - dre - auf; b.ring = (P[0, 0] + .0285 * math.cos(phc), P[0, 1] + .0285 * math.sin(phc)); hz = H[0][4] + .045; b.boden = H[0][3]
        f = w ** 2.3; k0 = STEIG * auf / TAU * 2.3; z = H[0][3] - .045 + (hz - k0) * (1 - (1 - w) ** 1.9) + STEIG * auf / TAU * f; z = z - z[-1] + b.z0[0]; r = RA + (.0285 - RA) * (1 - weich(.10, .42, w)); V.append(rund(0, phc + auf * f, r, z)); b.s1[0] = laenge(); w = np.linspace(0, 1, 900)[1:]; V.append(rund(0, ph1 - dre + dre * w, np.full(len(w), RA), b.z0[0] + STEIG * dre / TAU * w)); b.s2[0] = laenge(); b.zo.append(b.z0[0] + STEIG * dre / TAU)
        for i in range(1, n):
            a, e = V[-1][-1], np.array((*(P[i] + RA * np.array((math.cos(th[i - 1] - math.pi / 2), math.sin(th[i - 1] - math.pi / 2)))), b.z0[i])); D_ = np.linalg.norm(e[:2] - a[:2]); u = np.linspace(0, 1, 700)[1:]; q = a + (e - a) * u[:, None]; q[:, 2] -= 4 * DURCH * D_ * u * (1 - u); V.append(q); b.s1[i] = laenge()
            g = H[i][5] * TAU; to = th[i] if i < n - 1 else th[i - 1] + 2.2; dr = (to - th[i - 1]) % TAU
            while dr < g: dr += TAU
            w = np.linspace(0, 1, 900)[1:]; p0 = th[i - 1] - math.pi / 2; V.append(rund(i, p0 + dr * w, np.full(len(w), RA), b.z0[i] + STEIG * dr / TAU * w)); b.s2[i] = laenge(); b.zo.append(b.z0[i] + STEIG * dr / TAU)
        T = V[-1][-1] - V[-1][-2]; T /= np.linalg.norm(T); V.append(V[-1][-1] + T * np.linspace(0, FREI_ + UEB, 120)[1:, None])
        Q = np.vstack(V); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; b.n = round(s_[-1] / DS); b.S = np.arange(b.n) * DS; b.C = np.stack([np.interp(b.S, s_, Q[:, j]) for j in range(3)], 1)
        z = b.C[:, 2]; b.C[:, 2] = gl(z, .0065)                      # Höhe: sanfte Übergänge zwischen Durchhang und Schraube
        b.T = np.gradient(b.C, DS, axis=0); b.T /= np.linalg.norm(b.T, axis=1)[:, None]; b.ablauf()
        # Bezugsrichtung für die Drehung des Zwirns: an der Kletterstelle nach außen, sonst nach oben
        ra = b.C - np.array((*P[0], 0)); ra[:, 2] = 0; ra /= np.linalg.norm(ra, axis=1)[:, None]; w = weich(b.s1[0] - .03, b.s1[0] + .06, b.S)[:, None]; b.A = ra * (1 - w) + np.array((0, 0, 1.)) * w
        # Anteil jedes Garnpunkts an der Bewegung der Nadel i (1 an der Wicklung, zu den Nachbarn hin auslaufend); Lage im Stück für das Nachschwingen
        b.G = np.zeros((n, b.n)); b.U = np.zeros((n, b.n))
        for i in range(n):
            v = b.s2[i - 1] if i else b.s1[0] - .12; b.G[i] = np.clip((b.S - v) / (b.s1[i] - v), 0, 1)
            if i < n - 1: b.G[i] *= 1 - np.clip((b.S - b.s2[i]) / (b.s1[i + 1] - b.s2[i]), 0, 1); b.U[i] = np.sin(math.pi * np.clip((b.S - b.s2[i]) / (b.s1[i + 1] - b.s2[i]), 0, 1))
        b.quer = [np.array((-math.sin(a), math.cos(a), 0)) for a in th]; b.richt = [np.array((math.cos(a), math.sin(a), 0)) for a in th]
        # ---- Zeiten der Nadeln: Einschlag, wenn die Spitze ankommt; heraus, wenn der Faden abgewickelt ist
        b.ein = [plan.RANGLISTE] + [b._wann(lambda t: b.l(t) >= b.s1[i] - .02, [q for q in LEG if q[2] < i <= q[3]][0][:2]) - .02 for i in range(1, n)]; b.an = [AN0[1] - .35] + [b._wann(lambda t: b.lc(t)[1] > b.s1[i] + 1e-6, [q for q in LEG if q[2] < i <= q[3]][0][:2]) for i in range(1, n)]
        b.aus = [b._wann(lambda t: b.l(t) <= b.s1[i] - (.05 if i else b.s1[0] - .004), ZUR) + .02 for i in range(n)]
    def ablauf(b):
        """Weg der Spitze q → (ausgegebene Länge l, Berührstelle c): Vorschub im Flug, Drehung beim Wickeln, weiche Übergänge, überall gleiche Spitzengeschwindigkeit"""
        h = 4e-4; l = c = 0.; LQ, CQ, b.q2 = [0.], [0.], []; tipp = b.C + b.T * FREI_; ra = 1 / np.maximum(np.linalg.norm(np.gradient(tipp, DS, axis=0), axis=1), .15); ra = np.minimum(gl(ra, .012), 1.) * .72; rate = lambda c: float(np.interp(c, b.S, ra)) * FREI_ / max(l - c, .02); ss_ = lambda x: x * x * (3 - 2 * x)
        def schritt(x):                                             # x = 0 Vorschub, 1 Wickeln
            nonlocal l, c; g = x * rate(c); c += g * h; l += (1 - x) * h + g * h; LQ.append(l); CQ.append(c)
        N = round(UEB / h)
        for i in range(len(HALT)):
            st = b.s1[i] if i else 0.
            while l < st + FREI0: schritt(0.)
            c = st                                                  # jetzt liegt der Faden an der Nadel an
            for j in range(N): schritt(ss_((j + .5) / N))
            rest, u = 0., l - c
            for j in range(N): x = ss_(1 - (j + .5) / N); rest += x * float(np.interp(b.s2[i], b.S, ra)) * FREI_ / u * h; u += (1 - x) * h
            while c < b.s2[i] - rest: schritt(1.)
            c0, l0, k0 = c, l, len(LQ)
            for j in range(N): schritt(1 - ss_((j + .5) / N))
            f = (b.s2[i] - c0) / (c - c0); alt = CQ[k0:]; CQ[k0:] = [c0 + (q - c0) * f for q in alt]; LQ[k0:] = [q + u - v for q, u, v in zip(LQ[k0:], CQ[k0:], alt)]; c, l = b.s2[i], LQ[-1]; b.q2.append((len(LQ) - 1) * h)
        b.LQ, b.CQ, b.hq = np.array(LQ), np.array(CQ), h; b.lr = [float(np.interp(q, np.arange(len(LQ)) * h, LQ)) for q in b.q2]          # lr[i] = Länge in Ruhe nach dem Halt i
    def _wann(b, f, ab):
        x, y = ab
        for _ in range(40): m = (x + y) / 2; x, y = (x, m) if f(m) else (m, y)
        return y
    def weg(b, t):
        """Weg der Spitze zur Zeit t"""
        if t <= AN0[0] or t >= ZUR[1]: return 0.
        if t >= ZUR[0]: return b.q2[-1] * (1 - rueckzeit((t - ZUR[0]) / (ZUR[1] - ZUR[0])))
        r = b.q2[0] * flugzeit((t - AN0[0]) / (AN0[1] - AN0[0]))
        for t0, t1, i, j in LEG:
            if t > t0: r = b.q2[i] + (b.q2[j] - b.q2[i]) * flugzeit((t - t0) / (t1 - t0))
        return r
    def lc(b, t):
        """(ausgegebene Länge, Berührstelle) zur Zeit t"""
        x = min(b.weg(t) / b.hq, len(b.LQ) - 1.0001); i = int(x); f = x - i; return float(b.LQ[i] * (1 - f) + b.LQ[i + 1] * f), float(b.CQ[i] * (1 - f) + b.CQ[i + 1] * f) if b.CQ[i + 1] - b.CQ[i] < .01 else float(b.CQ[i])
    def l(b, t): return b.lc(t)[0]
    def ruhe(b, s_):
        x = np.clip(s_ / DS, 0, b.n - 1.001); i = int(x); f = x - i; T = b.T[i] * (1 - f) + b.T[i + 1] * f; return b.C[i] * (1 - f) + b.C[i + 1] * f, T / np.linalg.norm(T), b.A[i] * (1 - f) + b.A[i + 1] * f
    def zittern(b, i, t):
        """Ausschlag der Nadel i (Neigung in rad entlang der Flugrichtung und quer) nach dem Einschlag"""
        x = t - b.ein[i]
        if x <= 0 or x > 1.5: return np.zeros(3)
        a = .055 * math.sin(TAU * 8.5 * x) * math.exp(-7.5 * x) * (1 - math.exp(-x / .012)); return a * (b.richt[max(i - 1, 0)] + .45 * b.quer[max(i - 1, 0)])
    def linie(b, t):
        """Mittellinie zur Zeit t: Punkte (n, 3), Länge l, Bezugsrichtungen"""
        l, c = b.lc(t); X = b.C.copy(); A = b.A; n = len(HALT); zur = t > ZUR[0]; i = max([k for k in range(n - 1) if c >= b.s2[k] - 1e-7], default=-1); C1, T1, A1 = b.ruhe(c); m = b.S > c; sq = b.S[m]; x = sq - c; e_ = FREI_ + UEB / 2; gerade = C1 + T1 * x[:, None]; gerade[:, 2] -= .012 * np.minimum(x / e_, 1.) ** 2 * weich(b.s1[0], b.s1[0] + .02, c)
        if i >= 0 and c <= b.s2[i] + 1e-7:                          # Flug vom Halt i zum Halt i + 1
            e = b.s1[i + 1]; v0 = b.s2[i]; q = max(0., (l - b.lr[i]) / (e + FREI0 - b.lr[i])); Y = X[m]; nach = sq > e; C2, T2, _ = b.ruhe(e); Y[nach] = C2 + T2 * (sq[nach] - e)[:, None]; Y[nach, 2] -= .012 * ((sq[nach] - e) / e_) ** 2; w = float(weich(0, .30, q)); Y = gerade + (Y - gerade) * w; v = np.clip((sq - v0) / (l - v0), 0, 1); k = .035 / (l - v0); g_ = (1 - (1 - v) ** 1.7) * (v / (v + k)) * (1 + k)
            w = math.sin(math.pi * min(q, 1.) ** .85) ** 2 * (1.25 - .5 * q); st = .42 if zur else 1.; Y[:, 2] += HOCH[i] * st * w * g_; Y += b.quer[i] * (SEIT_[i] * st * w * v ** 1.6)[:, None]; X[m] = Y
        else: X[m] = gerade; A = A.copy(); A[m] = A1               # Wickeln: gestrecktes Ende ab der Berührstelle c
        for i in range(n):                                          # Zittern der Nadeln und Nachschwingen der Fadenstücke
            z = b.zittern(i, t)
            if z.any(): X += b.G[i][:, None] * z * HALT[i][4]
            if i < n - 1 and not zur:
                x = t - b.an[i + 1]
                if 0 < x < 2.5: a = .020 * math.sin(TAU * 3.4 * x) * math.exp(-3.4 * x) * (1 - math.exp(-(x / .10) ** 2)); X[:, 2] -= a * b.U[i]; X += b.quer[i] * (.55 * a * b.U[i])[:, None]
        k = min(int(l / DS), b.n - 2); f = l / DS - k; ti = X[k] * (1 - f) + X[k + 1] * f; X[k + 1:] = ti; return X, l, A, k
DURCH = .038                                                        # Durchhang je Länge

# ===================================================================== Garn: feste Lage aller Netzpunkte im Querschnitt
def garn(b, seed=5):
    """→ i (Ring), a, b, c (Lage quer, quer, längs), R (Ruhekoordinate für die Textur), Flächen, h (1 = Härchen)"""
    m = 9; r = .00405; ro = .00425; dr = TAU * b.S / GANG; ph = np.arange(m) / m * TAU; I, A, B, U, F = [], [], [], [], []; o = 0; neig = math.sqrt(1 + (TAU * ro / GANG) ** 2); n = b.n
    for k in range(3):
        w = dr + k * TAU / 3; cx, cy = np.cos(w), np.sin(w); x = r * np.cos(ph); y = r * np.sin(ph) * neig; a = (cx * ro)[:, None] + cx[:, None] * x - cy[:, None] * y; q = (cy * ro)[:, None] + cy[:, None] * x + cx[:, None] * y; A.append(a.ravel()); B.append(q.ravel()); I.append(np.repeat(np.arange(n), m)); f = ph[None] + b.S[:, None] * 55 + k * 2.1; U.append(np.stack([np.repeat(b.S, m) * 1. + k * 3.7, (np.cos(f) * r).ravel(), (np.sin(f) * r).ravel()], 1))
        j, i = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); F.append(np.stack([j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i], -1).reshape(-1, 4) + o); o += n * m
    nr = o; Q = np.random.default_rng(seed); z = round(b.S[-1] * 1500); s0 = Q.uniform(0, b.S[-1] - .03, z); w = Q.uniform(0, TAU, z); le = Q.uniform(.006, .017, z); ab = Q.uniform(.0012, .0052, z) * Q.choice([1, 1, 1.7], z); dw = Q.normal(size=z) * .8; br = Q.uniform(.00016, .00030, z); K_ = 5         # Härchen: gebogene, an beiden Enden spitze Streifen
    for j in range(K_):
        q = j / (K_ - 1); rr_ = .0066 + ab * q ** 1.5; ww = w + dw * q; brk = br * (1 - q ** 2 * .75)
        for v in (-1, 1): s_ = s0 + le * q; i = np.clip(np.round(s_ / DS).astype(int), 0, n - 1); I.append(i); A.append(rr_ * np.cos(ww) - v * brk * np.sin(ww)); B.append(rr_ * np.sin(ww) + v * brk * np.cos(ww)); U.append(np.stack([s0 + 50, w * .001, np.full(z, q * .002)], 1))
    for j in range(K_ - 1): e = np.arange(z); F.append(np.stack([nr + 2 * j * z + e, nr + (2 * j + 1) * z + e, nr + (2 * j + 3) * z + e, nr + (2 * j + 2) * z + e], 1))
    I = np.concatenate(I); lg = np.zeros(len(I)); lg[nr:] = np.concatenate([np.repeat((s0 + le * (j / (K_ - 1)))[None], 2, 0).ravel() for j in range(K_)]) - I[nr:] * DS; h = np.zeros(len(I)); h[nr:] = 1; return I, np.concatenate(A), np.concatenate(B), lg, np.concatenate(U), np.concatenate(F), h, nr

def wolle():
    """rote Wolle: feine Fasern längs der Stränge, leichte Farbwolken, weicher Flaum; alles in Ruhekoordinaten des Garns"""
    def f(nt, b):
        L_ = nt.links; N = nt.nodes; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'ruhe'; h = N.new('ShaderNodeAttribute'); h.attribute_name = 'haar'
        def ma(sc): m = N.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = sc; L_.new(a.outputs['Vector'], m.inputs[0]); return m.outputs[0]
        fa = _rau(nt, ma((60, 1500, 1500)), 1., 3, .30, .70); wo = _rau(nt, ma((9, 60, 60)), 1., 3, .3, .7); c = _misch(nt, fa, '#c4111f', '#ea2a35'); c = _misch(nt, _bereich(nt, wo, 0, 1, 0, .35), c, '#d3131f'); L_.new(_misch(nt, h.outputs['Fac'], c, '#f04a50'), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .82; b.inputs['Sheen Weight'].default_value = .35; b.inputs['Sheen Roughness'].default_value = .45; b.inputs['Sheen Tint'].default_value = srgb('#ff8a86'); b.inputs['Specular IOR Level'].default_value = .25; L_.new(_bump(nt, fa, .55, .0009), b.inputs['Normal'])
    return G_('fa_wolle', f)
def kugelrot():
    def f(nt, b): b.inputs['Base Color'].default_value = srgb('#d3101f'); b.inputs['Roughness'].default_value = .16; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .015; b.inputs['Coat IOR'].default_value = 1.6; b.inputs['Subsurface Weight'].default_value = .18; b.inputs['Subsurface Radius'].default_value = (1., .10, .06); b.inputs['Subsurface Scale'].default_value = .010
    return G_('fa_glas', f)
def fms(): return messing('fa_messing', '#e2b766', .20)
def dunkel(): return G_('fa_dunkel', lambda nt, b: (setattr(b.inputs['Base Color'], 'default_value', srgb('#17120d')), setattr(b.inputs['Roughness'], 'default_value', .85)))

# ===================================================================== Nadel, Buchse, Hülse
def nadel_netz(name, zk, r, m, tief=.050, d=RN):
    """Fußpunkt (Boden) = 0; Spitze tief im Boden, Kugelmitte bei zk"""
    b = Bau(name); g = fms(); b.dreh([(0, -tief), (d * .55, -tief + .012), (d, -tief + .030), (d, zk - r * .5)], (0, 0, 0), g, 20); q = zk - r
    if m is None: m = g; b.dreh([(d, q - .004), (d * 1.75, q - .003), (d * 1.75, q + .0015)], (0, 0, 0), g, 24)
    else: b.dreh([(d, q - .0052), (d * 1.55, q - .0048), (d * 1.9, q - .0030), (d * 2.35, q - .0012), (d * 2.6, q + .0010), (d * 2.6, q + .0030), (d * 2.2, q + .0040)], (0, 0, 0), g, 28)          # Kragen unter der Kugel
    n = 28; b.dreh([(r * math.sin(math.pi * i / n), zk - r * math.cos(math.pi * i / n)) for i in range(n + 1)], (0, 0, 0), m, 48); return b.fertig()
def buchse(b, x, y, z, ri, ra):
    """eingelassener Messingring mit dunklem Loch, flach auf dem Block"""
    g = fms(); h = .0026; b.dreh([(ra + .0012, z - .004), (ra + .0012, z + h * .35), (ra, z + h * .85), (ra - .0014, z + h), (ri + .0012, z + h), (ri, z + h * .7), (ri, z + .0004)], (x, y, 0), g, 40); b.dreh([(ri + .0002, z + .0006), (0, z + .0006)], (x, y, 0), dunkel(), 40)
def huelse():
    """Aglet: Messinghülse am Fadenende, Achse z = Fadenrichtung, 0 = Spitze des Garns; davor die rote Abbindung"""
    b = Bau('faden_huelse'); g = fms(); R = .0096; b.dreh([(.0070, -.0205), (R * .98, -.0205), (R * 1.12, -.0198), (R * 1.16, -.0186), (R * 1.12, -.0174), (R, -.0166), (R, -.0085), (R * 1.07, -.0078), (R * 1.07, -.0064), (R, -.0057), (R, .0012), (R * .96, .0030), (R * .80, .0048), (R * .50, .0060), (0, .0066)], (0, 0, 0), g, 32)
    for i in range(4): b.ring(.0083, (0, 0, -.0222 - i * .0021), wolle(), .00125, 28, 8, (0, 0, 1))
    return b.fertig()

# ===================================================================== Bauteil
class Faden:
    PARK = 12.                                                      # Warteplatz hoch über der Karte
    def __init__(s):
        s.b = b = Bahn(); s.mov, s.vals, s.nadel = [], [], []; GR = getattr(sys.modules.get('karte_hell'), 'GR', {})
        for i, (k, x, y, z, h, _, r) in enumerate(HALT): o = nadel_netz('nadel_' + k, b.zo[i] - z + RF + .0095 + r, r, kugelrot() if k != 'FN' else None, d=RN if k != 'FN' else RN * .85); o.rotation_mode = 'QUATERNION'; s.nadel.append(o); s.mov.append(o)
        for k in ('SH', 'NW', 'SL', 'NI', 'HB'):
            B = Bau('buchse_' + k); x, y, z = NADEL[k]; buchse(B, x, y, z + .0012, RN + .0010, .0115)
            if k == 'SH': buchse(B, *b.ring, z + .0012, .0118, .0165)
            if k == 'NI': buchse(B, *FUEHR[:2], z + .0012, RN + .0008, .0090)
            o = B.fertig()
            if k in GR: o.parent = GR[k]
        s.i, s.a, s.q, s.lg, U, F, h, s.nr = garn(b); me = bpy.data.meshes.new('faden'); n = len(s.i); me.vertices.add(n); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.materials.append(wolle())
        for nm, art, w in (('ruhe', 'FLOAT_VECTOR', U), ('haar', 'FLOAT', h), ('velocity', 'FLOAT_VECTOR', np.zeros((n, 3)))): at = me.attributes.new(nm, art, 'POINT'); at.data.foreach_set('vector' if art == 'FLOAT_VECTOR' else 'value', np.asarray(w, np.float32).ravel())
        me.update(calc_edges=True); s.me = me; s.o = link(bpy.data.objects.new('faden', me)); s.hu = huelse(); s.hu.rotation_mode = 'QUATERNION'; s.mov.append(s.hu); s.weg = None; s.setze(0.)
    # ---- Nadeln
    def nadel_z(s, i, t):
        """Höhe der Nadel über ihrer Endlage"""
        b = s.b; x = b.ein[i] - t
        if x > 0: return min(s.PARK, 2.6 * x + 15. * x * x)
        x = t - b.aus[i]; return min(s.PARK, 15. * max(0., x - .0) ** 2.2) if x > 0 else 0.
    def nadeln(s, t):
        for i, o in enumerate(s.nadel):
            k, x, y, z = HALT[i][:4]; o.location = (x, y, z + s.nadel_z(i, t)); w = s.b.zittern(i, t); a = float(np.linalg.norm(w)); o.rotation_quaternion = Quaternion((-w[1], w[0], 0), a) if a > 1e-7 else Quaternion()
    # ---- Faden
    def rahmen(s, X, A, k):
        T = np.empty_like(X); T[1:-1] = X[2:] - X[:-2]; T[0] = X[1] - X[0]; T[-1] = T[-2]; j = max(k - 1, 0); T[j:] = X[j] - X[max(j - 2, 0)] if j > 1 else (0, 0, 1); T /= np.sqrt(np.einsum('ij,ij->i', T, T))[:, None] + 1e-12; N = A - T * np.einsum('ij,ij->i', A, T)[:, None]; N /= np.sqrt(np.einsum('ij,ij->i', N, N))[:, None] + 1e-12; return T, N, np.cross(T, N)
    def netz(s, t):
        b = s.b; me = s.me; n = len(s.i)
        if b.l(t) <= .0005:                                          # nichts zu sehen: alles tief unter der Karte
            if not s.weg: P = np.zeros((n, 3), np.float32); P[:, 2] = -9; s.schreib(P, np.zeros((n, 3), np.float32)); s.weg = True
            s.tip = None; return
        s.weg = False; X, l, A, k = b.linie(t); T, N, B = s.rahmen(X, A, k); d = .005; v = (b.linie(t + d)[0] - b.linie(t - d)[0]) / (2 * d) if AN0[0] + d < t < ZUR[1] - d - .02 else np.zeros_like(X); v = v * bpy.context.scene.render.fps / plan.FPS          # Tempo für die Bewegungsunschärfe (Cycles teilt durch die Bildrate der Szene)
        g = np.clip((l + .001 - b.S) / .004, 0, 1); i = s.i; gh = np.clip((l - .034 - b.S) / .02, 0, 1); G = g[i]; G[s.nr:] = gh[i[s.nr:]]; a, q, c = (s.a * G)[:, None], (s.q * G)[:, None], (s.lg * G)[:, None]; P = X[i]; P += N[i] * a; P += B[i] * q; P[s.nr:] += T[i[s.nr:]] * c[s.nr:]; s.schreib(P.astype(np.float32), v[i].astype(np.float32)); s.tip = None
    def schreib(s, P, V): s.me.attributes['position'].data.foreach_set('vector', P.ravel()); s.me.attributes['velocity'].data.foreach_set('vector', V.ravel()); s.me.update()
    def spitze(s, t):
        b = s.b; l = b.l(t)
        if l <= .0005: s.hu.location = (0, 0, -9); s.hu.rotation_quaternion = Quaternion(); return
        X, l, A, k = b.linie(t); p = X[k + 1]; j = max(k - round(.020 / DS), 0); T = Vector(p - X[j]) if k > 1 else Vector((0, 0, 1)); T.normalize(); a = Vector(A[min(k, len(A) - 1)]); N = (a - T * a.dot(T)).normalized(); s.hu.location = p; s.hu.rotation_quaternion = Matrix((N, T.cross(N), T)).transposed().to_quaternion()
    def setze(s, t): s.nadeln(t); s.spitze(t); s.netz(t)
from mathutils import Quaternion
def bauen(): return Faden()
