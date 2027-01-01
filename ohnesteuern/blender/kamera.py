"""Kamerafahrt des ganzen Videos: eine einzige Fahrt ohne Schnitt. Links durch die Stadt nach hinten, rechts wieder nach vorn, am Schluss zurück in die Totale (Bild bei t = L = Bild bei t = 0).
    werte(t) → Ziel (x, y, z), Azimut, Höhe, Bildbreite am Ziel, Abstand        stelle(cam, t) setzt die Kamera
Zwischen den Stützstellen läuft eine weiche Kurve ohne Überschwingen (stückweise kubisch, Steigungen nach Fritsch-Carlson, rundum geschlossen). python kamera.py druckt Weg und Tempo."""
import math, bisect
import zeit as Z
from zeit import B, E, L
# (Zeit, Ziel x, y, z, Azimut, Höhe, Breite, Abstand)
def punkte():
    R = Z.KARTE; f0 = R['feuerwehr'].P[0][0]; s0 = R['schule'].P[0][0]; h0 = R['rathaus'].P[0][0]; p0 = R['polizei'].P[0][0]
    return [
        (0., 17.4, 1., 3.6, -26., 28.5, 53., 62.),                                  # Totale mit Theater, Rathaus und Staatskasse, gleitet schon auf das Theater zu
        (E('steuer') - .80, 3.2, -.4, 4.4, -23., 23., 24.6, 84.),                   # Schauseite schlägt auf
        (E('frage') - .95, 1.2, -2.2, 3.7, -22., 22., 21., 96.),                     # heiles Kassenhäuschen im Fenster
        (E('frage') + .10, 6.0, -15., 3.2, -26., 23.5, 28., 103.),
        (B('lohn') + 1.15, 10.85, -28.9, 2.55, -30., 20., 9.6, 110.),
        (E('lohn') - .05, 11.0, -29.0, 2.6, -30., 20., 8.9, 110.),
        (B('kasse') + .80, 17.6, -25.4, 4.9, -28.5, 21., 17.8, 110.),
        (E('kasse') - .05, 17.5, -25.3, 4.9, -28., 21., 18.4, 110.),
        (B('theater') + .50, 8.6, -11., 4.8, -25., 21.5, 30., 110.),
        (B('theater') + 1.60, .1, 3.0, 5.4, -22., 21., 22.6, 110.),
        (E('theater') + .20, -.2, 3.4, 5.2, -20., 22., 20.6, 110.),
        (f0 - .55, 1.8, 35., 5.6, -30., 23., 25.6, 110.),
        (E('feuer') + .45, 2.6, 35., 4.9, -31., 24., 23.4, 110.),
        (Z.RTW_LOS + .9, 8.2, 30.2, 2.6, -31., 26., 17., 110.),                     # ab hier dem Rettungswagen nach, siehe folge()
        (E('warum') - .10, 8.2, 40., 2.6, -31., 25.6, 14.5, 110.),
        (B('kassen') + 1.60, 8.4, 50., 2.8, -31., 25.3, 21., 110.),
        (B('klinik') - .2, 8.6, 60.5, 3.2, -31., 25., 17., 110.),
        (B('klinik') + 1.3, 1.6, 67., 7.4, -30., 23., 27., 110.),
        (E('klinik') - .30, .6, 66.8, 7.2, -30., 23., 26.4, 110.),
        (B('muell') + .75, -6.5, 54.5, -.6, -30., 25., 20., 110.),                  # dem Müllwagen nach
        (E('muell') - .3, 7.0, 56., 2.2, -30., 25.5, 19., 110.),
        (Z.STRASSE - .15, 14.6, 55.2, 2.0, -31., 27., 18.0, 110.),
        (E('strasse') - .45, 17.2, 55.0, 1.2, -32., 29.5, 15.4, 110.),
        (E('strasse') + .35, 25.5, 60., 3.4, -31., 26., 25., 110.),
        (s0 + .75, 36.0, 67.0, 5.3, -30., 23., 23.2, 110.),
        (E('schule') - 1.55, 36.3, 66.2, 4.3, -29., 22.5, 18.4, 110.),              # näher an die Klassenzimmer, beim Einsturz wieder zurück
        (E('schule') - .1, 36.3, 66.6, 4.8, -29., 23.5, 22.6, 110.),
        (p0 + 1.15, 35.6, 31., 5.4, -30., 23., 27.5, 110.),                         # Polizei (hinten) und Rathaus (vorn) in einem Bild: erst fällt der Mast, dann ohne Sprung nach vorn zum Uhrturm
        (E('polizei') + .20, 35.6, 27., 5.8, -30., 23., 27.5, 110.),
        (h0 + 1.40, 35.7, 5.0, 7.2, -30., 23., 26.0, 110.),
        (E('rathaus') + .85, 35.9, 2.8, 5.6, -29., 23.5, 23.4, 110.),
        (B('antwort') + .90, 27., -11.5, 5.6, -30., 22., 30., 110.),
        (B('antwort') + 2.2, 17.9, -25.6, 5.0, -30., 21., 17.8, 110.),
        (E('antwort') + .15, 17.9, -25.4, 4.8, -31., 21.5, 16.6, 105.),
        (B('welches') + 1.9, 18.6, 1., 4.2, -32., 30.5, 60., 66.),
        (L - .9, 18.0, 1.4, 3.9, -28.2, 29.4, 56.4, 63.)]
def _um(p): return (p[0], p[1], p[2], p[3], p[4], p[5], math.log(p[6]), math.log(p[7]))
P = [_um(p) for p in punkte()]; assert all(a[0] < b[0] for a, b in zip(P, P[1:])), [(round(a[0], 2), round(b[0], 2)) for a, b in zip(P, P[1:]) if a[0] >= b[0]]
def _rund(i): n = len(P); k, j = divmod(i, n); return (P[j][0] + k * L,) + P[j][1:]
def _steig(i, c):
    (a, *x), (b, *y), (d, *z) = _rund(i - 1), _rund(i), _rund(i + 1); h, g = b - a, d - b; u, v = (y[c] - x[c]) / h, (z[c] - y[c]) / g
    if u * v <= 0: return 0.
    w1, w2 = 2 * g + h, g + 2 * h; return (w1 + w2) / (w1 / u + w2 / v)
def _kurve(t, c, i):
    (a, *x), (b, *y) = _rund(i), _rund(i + 1); h = b - a; u = (t - a) / h; m, n = _steig(i, c) * h, _steig(i + 1, c) * h; return (2 * u ** 3 - 3 * u * u + 1) * x[c] + (u ** 3 - 2 * u * u + u) * m + (3 * u * u - 2 * u ** 3) * y[c] + (u ** 3 - u * u) * n
def ss(a, b, x): x = max(0., min(1., (x - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10)
def folge(t):
    """Anteil und Ort des Rettungswagens (verkehr.ort), solange die Kamera ihm folgt"""
    a, b = Z.RTW_LOS + .2, B('klinik') + .5; k = ss(a, a + 1.5, t) * (1 - ss(b - 1.3, b, t))
    if k <= 0: return 0., None
    try: import verkehr; p = verkehr.ort(t)[0]
    except Exception: return 0., None
    return k, p
def werte(t):
    t %= L; i = bisect.bisect_right([p[0] for p in P], t) - 1; v = [_kurve(t, c, i) for c in range(7)]; k, p = folge(t)
    if p is not None: v[0] += k * (p[0] - v[0]); v[1] += k * (p[1] + .8 - v[1]); v[2] += k * (2.2 - v[2])
    return (v[0], v[1], v[2]), v[3], v[4], math.exp(v[5]), math.exp(v[6])
def stelle(cam, t):
    from stadt import blick
    z, az, ho, w, d = werte(t); blick(cam, z, az, ho, w, d, blende=.05 * (110. / d) ** 5)          # Totale fast durchgehend scharf, Tele mit geringer Tiefenschärfe
if __name__ == '__main__':
    n = 0; alt = None
    for j in range(int(L * 4) + 1):
        t = j / 4; z, az, ho, w, d = werte(t); v = 0 if alt is None else math.dist(z, alt[0]) * 4 / w; alt = (z,); satz = next((k for k, (a, b) in Z.SATZ.items() if a <= t <= b), ''); print(f'{t:6.2f}  ({z[0]:6.1f} {z[1]:6.1f} {z[2]:4.1f})  az {az:5.1f}  hö {ho:4.1f}  breite {w:5.1f}  abst {d:5.1f}  tempo {v:4.2f} Bildbreiten/s  {satz}')
