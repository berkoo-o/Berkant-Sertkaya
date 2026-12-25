# Umfrage-Säulen (wachsen einfach aus dem Land), roter Pfeil für den Abstand, graue „?“-Säule (Saarland), Kopf-an-Kopf-Rennen und Zählwerk 1945 … 2026 (Bremen), zwei neutrale „?“-Säulen für die Spannung am Anfang. Bausteine aus saeulen.py. bauen() → R (setze, mov, vals)
import sys, types; sys.dont_write_bytecode = True; import plan, saeulen as SLM
from saeulen import *
from plan import L, KS, REIHE, UMFRAGE, PARTEI, WERT, WEG, ALLEIN, HINTEN, SAEULEN, ZTAB, VORSCHAU
from schilder import feder as fe_
masse = lambda k: (plan.SB3, plan.SA3) if len(UMFRAGE[k]) == 3 else (plan.SB, plan.SA)
def xort(k): B, A = masse(k); n = len(UMFRAGE[k]); return [(i - (n - 1) / 2) * A for i in range(n)]
PLATZ = [(k, SAEULEN[k][0] + x, SAEULEN[k][1], .085) for k in REIHE for x in xort(k)] + [(k, VORSCHAU[0] + q, VORSCHAU[1], .20) for k in ('HE', 'TH', 'NI') for q in (-.16, .16)]
PH2 = .235                                                          # Höhe der „?“-Säule im Saarland
VG = 2.1                                                            # Größe der Vorschau-Säulen
def feder(u, a=7.6, b_=6.6, T=1.):
    u = u / T
    if u <= 0: return 0.
    return 1 - math.exp(-a * u) * (math.cos(b_ * u) + a / b_ * math.sin(b_ * u)) * (1 - ss(.95, 1.35, u))
RENN = (WERT['HB'][0], WERT['HB'][0] + 1.74); RUCK = WERT['HB'][1] + .12
def weg_(k, i, t): return s5(WEG[k] - .12 + .05 * i, WEG[k] + .32 + .05 * i, t)
def stand(k, i, t):
    """Höhe der Oberkante über dem Boden (negativ = verborgen)"""
    we = UMFRAGE[k][i][1]; H = we * KS; w = weg_(k, i, t)
    if k == 'SL' and i == 1: w = max(w, s5(ALLEIN - .10, ALLEIN + .30, t) * (t < WEG['SL'] + 2.))
    if k != 'HB': return -.03 + (H + .03) * feder(t - WERT[k][0] + .10 - .14 * i) * (1 - w)
    g = 20 * ss(*RENN, t) + (feder(t - RUCK, T=.34) if i else 0.); return (-.03 * (1 - s5(RENN[0] - .16, RENN[0] + .06, t)) + g * KS) * (1 - w) - .03 * w
def saeule_(name, H, farbe, B, zahl=None, partei=None, frage=None, fc='#fbf9f4', tief=.03):
    """schlichte Säule, Oberkante H: Lack, helle Deckplatte, große Schrift nur vorn"""
    b = Bau(name); m = satin('ba_lack_' + farbe, farbe, .34, .45, .03); F_, T = .0024, .0080; a = np.linspace(0, math.pi / 2, 4); fa = lambda q: [(F_ * (1 - math.cos(w)), q - F_ + F_ * math.sin(w)) for w in a]; r = .0090 * B / .1
    rundkoerper(b, B, B, r, [(0, -tief)] + fa(H - T - .0022), m, (0, 0, 0), 'xy', (True, True)); rundkoerper(b, B - .006, B - .006, r * .7, [(0, H - T - .003), (0, H - T + .001)], ms(), (0, 0, 0), 'xy'); f1 = [(e, z) for e, z in fa(H)]; rundkoerper(b, B, B, r, [(e, 2 * H - T - z) for e, z in f1[::-1]] + f1, deck(), (0, 0, 0), 'xy', (True, True)); v = -B / 2 - .0006; g = B / .115
    if zahl: txt(b, zahl, .0640 * g, (0, v, H - .0480 * g), weiss(), .102 * g, .0018); txt(b, partei, .0400 * g, (0, v, H - .0980 * g), weiss(), .102 * g, .0018)
    if frage: txt(b, '?', .132 * g, (0, v, H - .086 * g), satin('sl_frage_' + fc, fc, .4, .2, 0.), .1 * g, .0022)
    return fertig_(b)
def pfeil(k, G, B):
    """roter Maßpfeil von der niedrigeren Säule bis auf die Höhe der höheren; Nullpunkt = Oberkante der niedrigeren"""
    b = Bau('pfeil_' + k); r = rot(); h = min(.016, G * .34); d = .0030; b.box((B * .80, .0090, .0042), (0, 0, .0021), r, .0008); b.box((B * .80, .0090, .0042), (0, 0, G - .0021), r, .0008); b.zyl((0, 0, .004 + h * .8), (0, 0, G - .004 - h * .8), d, r, 16)
    b.dreh([(0, .0044), (h * .56, .0044 + h), (0, .0044 + h)], (0, 0, 0), r, 24); b.dreh([(0, G - .0044), (h * .56, G - .0044 - h), (0, G - .0044 - h)], (0, 0, 0), r, 24); return fertig_(b)
def strich(G, B):
    """Bremen: nur ein Punkt – eine rote Linie auf Höhe der CDU-Säule über der SPD-Säule"""
    b = Bau('strich_HB'); b.box((B * 1.04, .0100, .0034), (0, 0, G - .0017), rot(), .0008); return fertig_(b)
def pf(k, t):
    a = RUCK + .22 if k == 'HB' else WERT[k][1] - .10; z = WEG[k] - .30 if k != 'SL' else ALLEIN - .34; return fe_(t - a) * (1 - s5(z, z + .20, t)) if t < z + .3 else 0.
def zw_(t): return -(ZH + .03) + (ZH + .03) * feder(t - ZTAB[0], T=.8) * (1 - s5(ZTAB[1], ZTAB[1] + .34, t))
LAUF = (55.30, 56.50)
def jahr(t): return 1945. if t < LAUF[0] or t > 58.5 else 1945 + 81 * s5(*LAUF, t)
def vorschau(i, t):
    """Oberkante der neutralen Säulen: beide wachsen, bei HINTEN fällt die linke hinter die rechte zurück"""
    a = feder(t - 5.55 - .16 * i) * (1 - s5(10.35 + .07 * i, 10.95 + .07 * i, t)); f = feder(t - HINTEN + .05, T=.75); return -.02 + a * (.02 + ((.245 - .035 * f) if i == 0 else (.200 + .030 * f)))
def bauen():
    R = types.SimpleNamespace(mov=[], vals=[], teile={}); S, PF, LO = {}, {}, {}
    for k in REIHE:
        x, y, z = SAEULEN[k]; B, A = masse(k); U = UMFRAGE[k]; X = xort(k); tief = min(.03 + .02, .2)
        for i, (pa, we) in enumerate(U): o = saeule_(f'saeule_{k}{i}', we * KS, PARTEI[pa], B, f'{we} %', pa); S[k, i] = (o, x + X[i], y, z, we * KS); R.mov.append(o)
        d = abs(U[0][1] - U[1][1]); p = pfeil(k, d * KS, B) if k != 'HB' else strich(KS, B); lo = min(range(2), key=lambda i: U[i][1]); LO[k] = U[lo][1] * KS; p.location = (0, 0, LO[k]); p.parent = S[k, lo][0]; PF[k] = p; R.mov.append(p)
    pa = saeule_('partner', PH2, '#8e949a', plan.SB, frage=True); vs = [saeule_(f'vorschau{i}', .26, ('#7f868d', '#e9e4d8')[i], plan.SB, frage=True, fc=('#fbf9f4', '#3a3e45')[i]) for i in (0, 1)]; R.mov += [pa, *vs]
    for o in vs: o.scale = (VG,) * 3
    xh, yh, zh = SAEULEN['HB']; alt = SLM.txt; SLM.txt = lambda b, s_, *a, **q: alt(b, 'SPD regiert' if s_.startswith('SPD regiert') else s_, *a, **q); zw, zg, RO = zaehlwerk(xh, yh, zh, None); SLM.txt = alt; R.mov += [zw, *RO]
    R.teile = dict(saeulen={q: v[0] for q, v in S.items()}, pfeile=PF, partner=pa, vorschau=vs, zaehlwerk=zw, rollen=RO)
    def setze(t):
        t = t % L
        for (k, i), (o, x, y, z, H) in S.items(): h = stand(k, i, t); o.location = (x, y, z + h - H) if h > -.0299 else (x, y, -9.)
        for k, p in PF.items(): q = pf(k, t); p.scale = (1, 1, max(q, .001)); p.location.z = LO[k] if q > .004 else -9.
        x, y, z = SAEULEN['SL']; X = xort('SL'); q = feder(t - ALLEIN - .22) * (1 - weg_('SL', 1, t)); pa.location = (x + X[1] - (plan.SA - plan.SB - .003) * s5(ALLEIN + 1.05, ALLEIN + 1.50, t) * (t < WEG['SL'] + 2.), y, z - (PH2 + .03) * (1 - q)) if q > .001 else (x, y, -9.)
        for i, o in enumerate(vs): h = vorschau(i, t); o.location = (VORSCHAU[0] + (i - .5) * plan.SA * VG * 1.04, VORSCHAU[1], VORSCHAU[2] + (h - .26) * VG) if h > -.0199 else (0, 0, -9.)
        h = zw_(t); zw.location = (xh, yh, zh + h) if h > -(ZH + .029) else (xh, yh, -9.)
        for o, v in zip(RO, rollen(jahr(t))): o.rotation_euler = (math.radians(36 * v + 4.5), 0, 0)
    R.setze = setze; setze(0.); return R
