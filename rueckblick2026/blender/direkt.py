# Direkte Übergänge von Monat zu Monat (Wunsch vom 01.01.2026: „einfach so von einem zum anderen, aber ein schöner Übergang“). Keine Hochhauswand, keine Zwischenwelt:
# Jede Datei ueNN.py beschreibt einen Übergang: AB = (Beginn, Ende) in Filmsekunden, AUFTRITTE = welche Szene wann mit welcher Kamera gerendert wird, misch(t, hol, w) = fertiges Bild zur Zeit t.
# Auftritt: dict(szene='m01b_berlin', von=15.85, bis=16.5, kam=lambda t, b: …, licht=lambda t: …, zeit=lambda t: …)
#   kam(t, b): b = Blick des fertigen Videos zur Zeit t; zurück kommt ein Blick. Ein Blick ist (Ort, Richtung, hoch, Linse, Blende, Schärfe) in Fachkoordinaten (x −.5 … .5, y 0 vorn … 1,2 hinten, z 0 … 1,25).
#   licht(t): Helligkeit 0 … 1 (Vorgabe wie im fertigen Video), zeit(t): Zeit der Miniatur (Vorgabe wie im fertigen Video: t − P.M[szene][1])
from film import *
import importlib
def basis(F, name, t):
    """Blick des fertigen Videos in Fachkoordinaten"""
    p, v, u, l, fs, fo = F.innen(name, t); return p - ort(P.M[name][0]), v, u, l, fs, fo
def blickauf(b, ort_=None, ziel=None, linse=None, blende=None, scharf=None, hoch=None):
    """neuer Blick aus einem alten: Ort, Zielpunkt, Linse … ersetzen (Fachkoordinaten); scharf = Punkt oder Abstand"""
    p = Vector(ort_) if ort_ is not None else b[0]; v = (Vector(ziel) - p).normalized() if ziel is not None else b[1]; f = b[5] if scharf is None else scharf if isinstance(scharf, (int, float)) else (Vector(scharf) - p).dot(v)
    return p, v, Vector(hoch) if hoch is not None else b[2], linse or b[3], blende or b[4], f
def mische(a, b, k):
    """zwischen zwei Blicken: Ort gerade, Richtung auf dem Bogen, Linse, Blende und Schärfe im Verhältnis"""
    g = lambda x, y: math.exp(lerp(math.log(max(x, 1e-4)), math.log(max(y, 1e-4)), k)); v = Quaternion_(a[1], b[1], k); return a[0].lerp(b[0], k), v, a[2].lerp(b[2], k).normalized(), g(a[3], b[3]), g(a[4], b[4]), g(a[5], b[5])
def Quaternion_(a, b, k): q = a.rotation_difference(b); return (Matrix.Rotation(q.angle * k, 3, q.axis) @ a).normalized() if q.angle > 1e-6 else a.copy()
def bildort(k, punkt):
    """wo ein Punkt des Fachs im Bild liegt: (x, y) in Bildbreiten von links oben (Bild = 1 × 1,7778) und Abstand"""
    d = Vector(punkt) - k[0]; r = k[1].cross(k[2]).normalized(); o = r.cross(k[1]); e = d.dot(k[1]); return .5 + d.dot(r) / e * k[3] / 36 * 16 / 9, (.5 - d.dot(o) / e * k[3] / 36) * 16 / 9, e
def richte(b, ort_, punkt, xy, linse, **q):
    """Blick vom Ort ort_ mit dieser Linse, bei dem der Punkt des Fachs genau an der Bildstelle xy liegt (für deckungsgleiche Übergänge)"""
    p = Vector(ort_); d = (Vector(punkt) - p).normalized(); k = blickauf(b, ort_=p, ziel=p + d, linse=linse, **q)
    for _ in range(40):
        x, y, _e = bildort(k, punkt); ex, ey = xy[0] - x, xy[1] - y
        if abs(ex) + abs(ey) < 1e-6: break
        r = k[1].cross(k[2]).normalized(); o = r.cross(k[1]); f = linse / 36 * 16 / 9; k = (k[0], (k[1] - r * (ex / f) + o * (ey / f)).normalized()) + tuple(k[2:])
    return k
def linse_fuer(groesse, abstand, breite):
    """Linse, bei der ein Gegenstand der Größe groesse im Abstand abstand genau breite Bildbreiten misst"""
    return breite * abstand / groesse * 36 * 9 / 16
def auftritt(ue, x):
    """Renderauftrag für run.py: d_<ue>_<x>.py enthält nur: from direkt import auftritt; build = auftritt('<ue>', '<x>')"""
    def build(w, h, spp):
        A = importlib.import_module(ue).AUFTRITTE[x]; name = A['szene']; nr = P.M[name][0]; o = ort(nr)
        s = reset(w, h, spp, P.FPS); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; world(None, 0., color='#000000'); cam = camera(43.5, 24.); cam.data.clip_start = .004; F = Film([name]); m = F.G[name]
        licht = A.get('licht') or (lambda t: hell(nr, t) * innenlicht(name, t)); zeit = A.get('zeit') or (lambda t: t - P.M[name][1]); kam = A.get('kam') or (lambda t, b: b); extra = A['bau'](m) if 'bau' in A else None   # bau(m) darf Kleinigkeiten an die Miniatur hängen und gibt eine Funktion stell(t) zurück
        def pose(t):
            m.licht(licht(t)); m.pose(zeit(t)); k = kam(t, basis(F, name, zeit(t) + P.M[name][1]))
            if extra: extra(t)
            stelle(cam, (k[0] + o,) + tuple(k[1:]))
        s.cycles.transparent_max_bounces = 16; pose(A['von']); return sammeln(pose, [m], [cam], [(cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')])
    return build
