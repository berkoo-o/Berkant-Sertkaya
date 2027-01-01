# Mai → Juni: Die Bucht trocknet aus. Die Kamera gleitet über das kleine Boot; von ihm aus laufen Risse über das Wasser, das Wasser zieht sich in jeder Masche zur Mitte zurück, darunter kommen die Schollen hoch,
# und wo das Schlauchboot fuhr, liegt das Ruderboot. Eine einzige Kamera für beide Szenen: Sie wird im Maßstab und in der Richtung des Boots beschrieben (Bootslängen, Blick gegen den Bug), deshalb decken sich
# Boot, Wasserfläche und Flussbett in jedem Bild. Am Anfang ist sie genau die Kamera des Mai, am Ende genau die des Juni. Die Risse folgen den echten Schollen aus m06_juni.schollen().
from ueb import *
AB = (37.95, 39.10); S0, S1 = 38.26, 38.76         # Juni ab S0, Mai bis S1
# ---------- Boote: Ort, Kurs (Bug), Länge in den beiden Fächern
_START, _KURS, _WEG = (.150, .055), 1.9388692, None
def _boot_m(t): q = math.tanh((t - 33.74 - .8) / 7.5); w = .5 + .5 * q; return np.array([_START[0] + w * _D[0], _START[1] + w * _D[1], .070])
_q0 = .5 + .5 * math.tanh((37.95 - 33.74 - .8) / 7.5); _D = ((.014964044 - _START[0]) / _q0, (.405153632 - _START[1]) / _q0)   # gemessen an m05_bootsfahrt
LM, LJ = .1070, .336; AJ, KJ = np.array([-.262, .575, .111]), math.pi / 2 - .62
# ---------- Kamera im Maß des Boots: (Ort in Bootslängen, Blickwinkel gegen den Bug, Neigung, Linse)
def _b_m(t): t = t - 33.74; return np.array([.300 - .012 * t, -.420 + .028 * t, .245 - .001 * t]), np.array([.010 - .002 * t, .80, .205])      # m05_mai „nah“
def _b_j(t): u = t - 38.32; return np.array([.030 + .004 * u, -.80 + .034 * u, .615 + .003 * u]), np.array([.052 + .003 * u, .5, .560 + .005 * u])   # m06_juni „nah“
def _rz(a, v): c, s = math.cos(a), math.sin(a); return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]])
def _achsen(a, n): v = np.array([math.cos(a) * math.cos(n), math.sin(a) * math.cos(n), math.sin(n)]); r = np.array([math.sin(a), -math.cos(a), 0.]); return v, r, np.cross(r, v)
LINSE = 43.5; FL = LINSE / 36 * HB
def _werte(p, z, A, kurs, L):
    """Kamera → (ln Tiefe des Boots, Blickwinkel gegen den Bug, Neigung, Bildstelle x, y des Boots)"""
    v = z - p; a, n = math.atan2(v[1], v[0]), math.atan2(v[2], math.hypot(v[0], v[1])); v, r, o = _achsen(a, n); d = (A - p) / L; e = d @ v; return np.array([math.log(e), a - kurs, n, .5 + d @ r / e * FL, HB / 2 - d @ o / e * FL])
def _blick(w): v, r, o = _achsen(w[1], w[2]); return -(v + r * (w[3] - .5) / FL - o * (w[4] - HB / 2) / FL) * math.exp(w[0]), w[1], w[2]
def _gang(a, b, t): return .5 * (ss(a, b, t) + s5(a, b, t))
O_ = np.array([math.log(2.75), math.radians(29.), math.radians(-50.), .40, .93])      # Blick über dem Boot, während das Wasser geht
def K(t):
    a = _werte(*_b_m(t), _boot_m(t), _KURS, LM); b = _werte(*_b_j(t), AJ, KJ, LJ); k = _gang(37.95, 38.47, t); k = np.array([k, _gang(37.95, 38.42, t), k, k, k]); q = a + (O_ - a) * k; return _blick(q + (b - q) * _gang(38.44, 39.10, t))
def _welt(k, A, kurs, L): a = k[1] + kurs; return A + _rz(kurs, k[0]) * L, np.array([math.cos(a) * math.cos(k[2]), math.sin(a) * math.cos(k[2]), math.sin(k[2])])
def _kam(A, kurs, L, t, b):
    from direkt import Vector
    k = K(t); A = A(t) if callable(A) else A; p, v = _welt(k, A, kurs, L); w = ss(AB[0], AB[0] + .2, t) * (1 - ss(AB[1] - .2, AB[1], t)); return Vector(p), Vector(v), Vector((0, 0, 1)), 43.5, b[4], lerp(b[5], float(np.linalg.norm(p - A)), w)
AUFTRITTE = {'a': dict(szene='m05_mai', von=AB[0], bis=S1, kam=lambda t, b: _kam(_boot_m, _KURS, LM, t, b)), 'b': dict(szene='m06_juni', von=S0, bis=AB[1], kam=lambda t, b: _kam(AJ, KJ, LJ, t, b))}
# ---------- Schollen: dieselben Mittelpunkte, Verformungen und Fugen wie in m06_juni.schollen(), dazu der Zeitpunkt, zu dem der Riss ankommt
_t = {}
def _feld(seed, n=64): from scipy.ndimage import gaussian_filter as g; f = g(np.random.default_rng(seed).normal(size=(n, n)), 1.1, mode='wrap'); return f / f.std()
def _rausch(f, x, y, sc): from scipy.ndimage import map_coordinates as mc; return mc(f, [y.ravel() * sc % 64, x.ravel() * sc % 64], order=1, mode='grid-wrap').reshape(x.shape)
def _sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def _tafeln():
    if _t: return _t
    from scipy.spatial import cKDTree
    R = np.random.default_rng(5); P = []; y = -.10
    while y < 1.26: g = .088 - .012 * y; P += [(x + g * .36 * R.normal() * .75, y + g * .36 * R.normal() * .75) for x in np.arange(-.62 + (len(P) % 2) * g / 2, .64, g)]; y += g * .88
    P = np.array(P); F = [_feld(q) for q in (1, 2, 3, 4)]; z = np.random.default_rng(61).random(len(P)); _t.update(P=P, kd=cKDTree(P), F=F, zuf=z, T=_ankunft(_weit(P[:, 0], P[:, 1])) + .05 * (z - .5)); return _t
def _bett(x, y, F): return .105 + .012 * _sm(.55, 1.15, y) + .005 * _rausch(F[0], x, y, 5.) * _sm(0, .15, y) + .010 * np.exp(-((x - .085) / .10) ** 2 - ((y - .50) / .07) ** 2)
def _weit(x, y):
    """Abstand vom Boot in Bootslängen (Fachkoordinaten des Juni)"""
    c, q = math.cos(KJ), math.sin(KJ); dx, dy = x - AJ[0], y - AJ[1]; l, b = (c * dx + q * dy) / LJ, (-q * dx + c * dy) / LJ; return np.maximum(np.hypot(np.maximum(np.abs(l) - .40, 0), b) - .17, 0)
def _laengs(x, y): c, q = math.cos(KJ), math.sin(KJ); dx, dy = x - AJ[0], y - AJ[1]; return (c * dx + q * dy) / LJ, (-q * dx + c * dy) / LJ     # Lage längs und quer zum Boot in Bootslängen
TS = 38.23                                                                                  # der erste Riss am Boot
def _ankunft(d): return TS + .215 * (np.minimum(d, 5.) / 1.5) ** .72
def _ufer(x, y, F): return -.075 + .30 * _sm(.80, 1.16, y + .045 * _rausch(F[1], x, y, 3.)) * (.62 + .38 * _sm(-.25, .45, x)) + .17 * _sm(.34, .52, np.abs(x) + .02 * _rausch(F[2], x, y, 7.)) * _sm(.30, .75, y)      # Höhe der Böschung über dem Bett
def _boden(t, w):
    """für jeden Bildpunkt: Ort auf dem Flussbett (Fachkoordinaten), Masche, Abstand zur Fuge, halbe Fugenbreite"""
    q = _tafeln(); n = min(w, 540); u, v_ = netz(n); k = K(t); p, _v = _welt(k, AJ, KJ, LJ); v, r, o = _achsen(k[1] + KJ, k[2]); d = v + r * ((u - .5) / FL)[..., None] - o * ((v_ - HB / 2) / FL)[..., None]; dz = np.minimum(d[..., 2], -.012); z = np.full(u.shape, .113)
    for _ in range(3): e = (z - p[2]) / dz; x, y = np.clip(p[0] + d[..., 0] * e, -3, 3), np.clip(p[1] + d[..., 1] * e, -3, 4); z = _bett(x, y, q['F']) + .008
    eh = (.111 + .24 * LJ - p[2]) / dz; kopf = _laengs(p[0] + d[..., 0] * eh, p[1] + d[..., 1] * eh); fuss = _laengs(x, y); x0, y0 = x, y
    for _ in range(2): x0, y0 = x - .0070 * _rausch(q['F'][0], x0, y0, 26.) - .0022 * _rausch(q['F'][2], x0, y0, 110.), y - .0070 * _rausch(q['F'][1], x0, y0, 26.) - .0022 * _rausch(q['F'][3], x0, y0, 110.)
    a, i = q['kd'].query(np.stack([x0.ravel(), y0.ravel()], 1), 4, workers=2); P = q['P']; c = P[i]; e = np.stack([(a[:, j] ** 2 - a[:, 0] ** 2) / 2 / np.maximum(np.linalg.norm(c[:, j] - c[:, 0], axis=1), 1e-6) for j in (1, 2, 3)], 1); j = e.argmin(1); m = np.arange(len(j)); lo, hi = np.minimum(i[:, 0], i[m, j + 1]), np.maximum(i[:, 0], i[m, j + 1]); paar = np.mod(np.sin(lo * 12.9898 + hi * 78.233) * 43758.5453, 1.)
    return x, y, i[:, 0].reshape(u.shape), e[m, j].reshape(u.shape).astype(np.float32), (.0016 + .0060 * paar ** 1.6).reshape(u.shape).astype(np.float32), _sm(.010, .055, _ufer(x, y, q['F'])), fuss, kopf
def misch(t, hol, w):
    if t < TS - .06: return hol('a', t)
    if t >= S1: return hol('b', t)
    q = _tafeln(); a = lin(hol('a', t)); x, y, i, e, fuge, fern, (l, b_), (lk, bk) = _boden(t, w); T = q['T'][i]; weit = _weit(x, y); nah = ss_(5., 2.6, weit); ran = _rausch(q['F'][3], x, y, 60.) * nah; ra2 = _rausch(q['F'][2], x, y, 90.) * nah
    ank = _ankunft(weit) + .03 * ran; breit = fuge * 1.15 * np.clip((t - ank + .055) / .10, 0, 1); riss = np.clip((breit - e) / .0016 + .5, 0, 1) * (breit > 1e-5) * (1 - fern)      # Riss: läuft stetig nach außen
    masche = T + .045 + .10 * np.clip(e / .042, 0, 1.3) + .012 * ra2                                                        # Wasser in der Masche: zieht sich vom Rand zur Mitte zurück
    hang = np.minimum(_ankunft(weit), 38.48) + .03 + .022 * _rausch(q['F'][1], x, y, 9.) * nah + .012 * ra2                       # Ufer hinten: kein Maschennetz, das Wasser läuft ab
    boot = np.maximum(ss_(.10, .0, _weit(x, y)), ss_(.07, .0, np.maximum(np.abs(lk + .02) - .46, 0) + np.maximum(np.abs(bk) - .11, 0))); zug_ = 38.285 + .10 * np.clip((np.where(np.abs(bk) < .16, np.maximum(l, lk), l) + .5), 0, 1)
    zeit = (masche * (1 - fern) + hang * fern) * (1 - boot) + zug_ * boot; br = .022 * (1 - boot) + .060 * boot + .03 * fern * (1 - boot); frei = np.clip((t - zeit) / br + .5, 0, 1); trocken = ss_(0., .20, t - zeit)
    gr = lambda m: cv2.resize(m.astype(np.float32), (w, a.shape[0]), interpolation=cv2.INTER_LINEAR) if m.shape[1] != w else m.astype(np.float32)
    riss, frei, trocken = gr(riss * (1 - boot)), gr(frei), gr(1 - (1 - trocken) * nah); g = ss(38.20, 38.60, t); a = a * (1 + g * np.float32([1.3, .25, -.45])) * (1 - .86 * riss[..., None])
    if t < S0: return sicht(a)
    nass = np.float32([.20, .20, .21]); b = lin(hol('b', t)) * (nass + (1 - nass) * trocken[..., None]); return sicht(a * (1 - frei[..., None]) + b * frei[..., None])
def ss_(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
