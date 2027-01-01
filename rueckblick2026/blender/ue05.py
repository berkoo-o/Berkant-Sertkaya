# April → Mai: Die Kamera fällt auf die Erde zu, genau auf die dunkelblaue Meeresbucht zwischen den Wolken im Originalfoto der Artemis-2-Mission. Die Wolken bekommen beim Näherkommen echte, feine Ränder (Fotohelligkeit plus Rauschen
# mit festem Startwert), liegen höher als das Meer, ziehen deshalb schneller auseinander und geben im Blau das Kreuzfahrtschiff von oben frei. Der Fall fängt sich in einem Bogen um das Schiff bis in die Kamera des Mai.
from ueb import *
AB = (33.35, 34.50); S0, S1 = 33.60, 34.14         # Mai ab S0, Foto und Wolken bis S1
Q = np.array([.012, .600, .110]); LINSE = 43.5; FL = LINSE / 36 * HB      # Drehpunkt des Bogens: Mitte des Schiffs
ZIEL = np.array([2857., 1254.]); F0 = 3840 / (36 / 43.5)                                   # Mitte der Bucht im Foto (Fotopunkte)
# ---------- Kamera im Mai: Fall von oben, dann im Bogen in die Kamera des fertigen Videos
def _b_m(t): t = t - 33.74; return np.array([.300 - .012 * t, -.420 + .028 * t, .245 - .001 * t]), np.array([.010 - .002 * t, .80, .205])      # m05_mai „nah“
def _achsen(a, n): v = np.array([math.cos(a) * math.cos(n), math.sin(a) * math.cos(n), math.sin(n)]); r = np.array([math.sin(a), -math.cos(a), 0.]); return v, r, np.cross(r, v)
def _werte(p, z):
    v = z - p; a, n = math.atan2(v[1], v[0]), math.atan2(v[2], math.hypot(v[0], v[1])); v, r, o = _achsen(a, n); d = Q - p; e = d @ v; return np.array([math.log(e), a, n, .5 + d @ r / e * FL, HB / 2 - d @ o / e * FL])
def _gang(a, b, t): return .5 * (ss(a, b, t) + s5(a, b, t))
O_ = np.array([math.log(1.06), math.radians(97.), math.radians(-66.), .5, .90])            # Blick von oben auf das Schiff
def K(t): w = _werte(*_b_m(t)); w = O_ + (w - O_) * _gang(33.82, 34.50, t); v, r, o = _achsen(w[1], w[2]); return Q - (v + r * (w[3] - .5) / FL - o * (w[4] - HB / 2) / FL) * math.exp(w[0]), v
def _kam(t, b):
    from direkt import Vector
    p, v = K(t); return Vector(p), Vector(v), Vector((0, 0, 1)), LINSE, b[4], lerp(float((Q - p) @ v), b[5], ss(34.2, 34.5, t))
AUFTRITTE = {'b': dict(szene='m05_mai', von=S0, bis=AB[1], kam=_kam)}
# ---------- Fall: Maßstab des Meers (ZS) und der höher liegenden Wolken (ZC), beide 1 = Foto im fertigen Video
Z1 = 16.                                                                                    # bei ZS = Z1 steht das gerenderte Meer in voller Größe
def _G(x, a, b): u = cl((x - a) / (b - a)); return (b - a) * (u ** 3 - u ** 4 / 2) + max(0., x - b)            # Fläche unter ss(a, b)
def _lzs(t): return math.log(Z1) * (_G(t, 33.35, 33.62) - _G(t, 33.84, 34.12)) / .495
def _lzc(t): return _lzs(t) + 4.0 * _G(t, 33.58, 33.95)
def _rate(f, t): return (f(t + .002) - f(t - .002)) / .004
def _ort(t):
    """Bildstelle, auf die gefallen wird: wandert von ihrer Lage im Foto in die Mitte"""
    x0, y0, s = L.lage('apr', AB[0]); a = ((ZIEL[0] - x0) * s, (ZIEL[1] - y0) * s); k = s5(33.35, 33.86, t); return lerp(a[0], O_[3], k), lerp(a[1], O_[4], k), s
BLENDE = .010                                                                               # Belichtung in s (halbe Bilddauer bei 50 Bildern/s)
_t = {}
def _tafeln():
    """Ausschnitt des Fotos um die Bucht, Meer ohne Wolken, kachelbares Rauschen (fester Startwert)"""
    if _t: return _t
    im = np.clip(L.lade('apr')[..., ::-1].astype(np.float32) * .98 / 255, 0, 1); x0, y0 = 2560, 940; c = im[y0:y0 + 640, x0:x0 + 640].copy(); g = cv2.GaussianBlur(c, (0, 0), .9); m = (g[..., 0] > .46) | (g[..., 2] < .30); m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)); k = cv2.getGaussianKernel(0 or 91, 15).astype(np.float32); f = (1 - m).astype(np.float32); d = cv2.sepFilter2D(f, -1, k, k); se = cv2.sepFilter2D(c * f[..., None], -1, k, k) / np.maximum(d, 1e-4)[..., None]
    R = np.random.default_rng(26); N = []
    for i in range(3): n = R.normal(size=(512, 512)).astype(np.float32); n = np.fft.ifft2(np.fft.fft2(n) * np.exp(-2 * (math.pi * 1.6) ** 2 * (np.fft.fftfreq(512)[:, None] ** 2 + np.fft.fftfreq(512)[None] ** 2))).real.astype(np.float32); N.append(n / n.std())
    _t.update(c=c, g=g, se=se, x0=x0, y0=y0, N=N); return _t
def _rau(x, y, lam, i):
    """Rauschen mit der Wellenlänge lam (Fotopunkte), Streuung 1"""
    n = _tafeln()['N'][i % 3]; f = 4. / lam; return cv2.remap(n, np.mod(x * f + 37.7 * i, 512).astype(np.float32), np.mod(y * f + 91.3 * i, 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def _stufen(x, y, s, L0, n, h=.56):
    """Rauschen in Stufen (Wellenlängen L0, L0/2 …); nur, was im Bild breiter als ein paar Bildpunkte ist"""
    o = np.zeros_like(x); a = 1.
    for i in range(n):
        lam = L0 / 2 ** i; g = ss(.005, .014, lam * s)
        if g <= 0: break
        o += a * g * _rau(x, y, lam, i); a *= h
    return o
def _wolken(t, w):
    """(Farbe, Deckung) der Foto- und Wolkenschicht; 0 dort, wo das Meer der Bucht frei liegt"""
    q = _tafeln(); bx, by, s0 = _ort(t); s = s0 * math.exp(_lzc(t)); u, v = netz(w); px, py = (u - bx) / s + ZIEL[0], (v - by) / s + ZIEL[1]; z = math.log(s / s0); k = ss(math.log(2.2), math.log(5.), z)
    im = L.lade('apr'); h = round(w * HB); f = 1 / (s * w)
    x_, y_, c_ = (px - .5).astype(np.float32), (py - .5).astype(np.float32), None
    if f > 1.3: r = 1. / f; M = np.array([[s * w, 0, (bx - ZIEL[0] * s) * w - .5], [0, s * w, (by - ZIEL[1] * s) * w - .5]]); kl = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA); e = im.shape[1] / kl.shape[1]; c_ = cv2.remap(kl, ((px) / e - .5).astype(np.float32), (py / e - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    else: c_ = cv2.remap(im, x_, y_, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    fo = np.clip(c_[..., ::-1].astype(np.float32) * .98 / 255, 0, 1)
    if k <= 0: return fo, np.ones(fo.shape[:2], np.float32), fo
    lx, ly = x_ - q['x0'], y_ - q['y0']; g = cv2.remap(q['g'], lx, ly, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); se = cv2.remap(q['se'], lx, ly, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wx, wy = _stufen(px + 300, py, s, 7., 4), _stufen(px, py + 500, s, 7., 4); qx, qy = px + .8 * wx, py + .8 * wy; n = _stufen(qx, qy, s, 9., 8, .60); n2 = _stufen(qx - .28, qy + .22, s, 9., 8, .60)
    c0 = g[..., 0]; rd = .10 + .14 * (1 - k); D = np.clip((c0 + .105 * n - (.56 - rd)) / (2 * rd), 0, 1); D = D * D * (3 - 2 * D); re = np.clip((n - n2) * .16 + .035 * n, -.30, .22)
    wf = np.maximum(g, .62 * np.float32([.80, .88, .97]) + .38 * g); wf = np.clip(wf * (1 + re[..., None]) - .03, 0, 1); syn = se * (1 - D[..., None]) + wf * D[..., None]; d = np.hypot(px - ZIEL[0], py - ZIEL[1]); weg = np.clip((d - 42) / 26, 0, 1); weg = weg * weg * (3 - 2 * weg)
    syn = syn * (1 - weg[..., None]) + (fo * (1 + .6 * re[..., None] * np.clip(c0 * 2 - .5, 0, 1)[..., None])) * weg[..., None]; al = np.maximum(D, weg); return np.clip(fo * (1 - k) + syn * k, 0, 1), al * k + (1 - k), se
def misch(t, hol, w):
    if t < AB[0] + .03: return hol('foto:apr', t)
    if t >= S1: return hol('b', t)
    f, a, se = _wolken(t, w); bx, by, s0 = _ort(t); rs, rc = _rate(_lzs, t) * BLENDE, _rate(_lzc, t) * BLENDE
    if t < S0: return sicht(sog(lin(f), rc, (bx, by)))
    # Das gerenderte Meer liegt als kleines Bild in der Bucht und wächst mit. Solange es das Bild noch nicht füllt, läuft es über seinen Rand hinaus gespiegelt und unscharf weiter, damit nie eine Kante zu sehen ist
    zs = math.exp(_lzs(t)) / Z1; m = lin(hol('b', t)); x, y = netz(w)
    if zs < .999:
        m = weich(m, .40 * (1 / zs - 1) / w) if zs < .85 else m; u, v = (x - bx) / zs + .5, (y - by) / zs + HB / 2; d = np.maximum(np.abs(u - .5) / .5, np.abs(v - HB / 2) / (HB / 2)); H_ = m.shape[0]
        hole = lambda q: cv2.remap(q, (u * w - .5).astype(np.float32), (v * w - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        g = np.clip((d - .90) / .18, 0, 1); g = (g * g * (3 - 2 * g))[..., None]; a0 = lerp(.45, 1.25, ss(.42, .82, zs)); al0 = 1 - np.clip((d - a0) / .55, 0, 1); al0 = al0 * al0 * (3 - 2 * al0); M = np.dstack([hole(m) * (1 - g) + hole(weich(m, .05)) * g, al0])
    else: M = np.dstack([m, np.ones(m.shape[:2], np.float32)])
    dunst = 1 - s5(33.66, 34.16, t); luft = np.float32([.118, .195, .366]) * (1 - ss(33.8, 34.1, t)) + np.float32([.30, .38, .36]) * ss(33.8, 34.1, t); al = np.clip(M[..., 3:], 0, 1) * ss(33.60, 33.78, t); mm = M[..., :3] * (1 - .80 * dunst) + luft * .80 * dunst; unten = lin(se) * (1 - al) + mm * al
    sch = weich(np.roll(a, (round(.05 * w), -round(.035 * w)), (0, 1)), .02); unten = unten * (1 - .30 * sch[..., None]); wf = lin(f) * (1 - .35 * ss(33.80, 34.10, t) * np.float32([1.05, .95, .95])); o = np.dstack([wf * a[..., None], a]); o = sog(o, rc, (bx, by)); unten = sog(unten, rs, (bx, by)); return sicht(o[..., :3] + unten * (1 - o[..., 3:]))
