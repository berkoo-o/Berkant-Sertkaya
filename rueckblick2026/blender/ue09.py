# August → September: Die Kamera dreht im Originalfoto der Sonnenfinsternis um und fliegt auf die schwarze Scheibe zu. Der Lichtkranz wächst und zieht an allen Seiten am Bild vorbei, in der Scheibe liegt erst Dunkelheit,
# dann der Wahlraum; mit dem Ende der Finsternis kehrt das Sonnenlicht durch seine Fenster zurück.
# Der Kranz ist im Foto nur 34 Punkte groß. Deshalb löst ihn beim Näherkommen ein nach dem Foto gerechneter ab: Umriss (RAND), Farbverlauf und heller Ring stammen aus Messungen am Foto, dazu kommen feine Strahlen.
from ueb import *
AB = (57.45, 58.60); DA = 57.72                                                # ab DA ist der Wahlraum (noch fast dunkel) in der Scheibe zu sehen
FX, FY, FR = 2104., 1561.5, 34.                                                # Mitte und Radius der Scheibe im Foto (Fotopunkte)
DURCH = 58.13                                                                  # hier hat der Rand der Scheibe das Bild verlassen
def _fest(x0, y0, x1, y1, m0, m1, x):                                          # Kurve mit vorgegebenen Steigungen (Hermite)
    h = x1 - x0; u = (x - x0) / h; return y0 * (1 + 2 * u) * (1 - u) ** 2 + m0 * h * u * (1 - u) ** 2 + y1 * u * u * (3 - 2 * u) + m1 * h * u * u * (u - 1)
def _lage(t):
    """Mitte der Scheibe im Bild und ihr Radius (Bildbreiten); am Anfang genau die Fahrt des fertigen Videos"""
    x0, y0, s = L.lage('aug', t); cx, cy, r = (FX + .5 - x0) * s, (FY + .5 - y0) * s, FR * s
    if t <= AB[0]: return cx, cy, r
    V = 6.6; T1 = 57.80; a = T1 - AB[0]; x = t - AB[0]                         # Wachstum (Logarithmus): erst langsam gegen die alte Fahrt, dann gleichmäßig schnell
    def w(x): u = cl(x / a); return V * a * (u ** 2.6 / 2.6 if u < 1 else 1 / 2.6) + V * max(0., x - a)
    L0 = math.log(1.06 / (FR * L.lage('aug', DURCH)[2])); g = w(x) * L0 / w(DURCH - AB[0]); q = s5(AB[0], DURCH - .06, t); return lerp(cx, .5, q), lerp(cy, HB / 2, q), r * math.exp(g)

# ---------- Wahlraum ----------
def _kam(t, b):
    from direkt import blickauf
    u = cl((AB[1] - t) / (AB[1] - DA)); return blickauf(b, ort_=b[0] - b[1] * (2.1 * u ** 4))      # fliegt mit und läuft in die Fahrt des fertigen Videos aus
def _himmel(t): return .035 + .05 * ss(57.80, 58.02, t) + .915 * ss(58.0, 58.50, t)
def _sonne(t): return ss(58.03, 58.52, t) ** 1.3
def _bau(m):
    import bpy
    S = m._lampen[0]; o = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data == S[0]); p0 = o.location.copy(); m.mov.append(o)
    def stell(t): S[0].energy = S[1] * _sonne(t); z = 1 - s5(57.98, 58.60, t); o.location = (p0[0], p0[1] - .010 * z, p0[2] - .030 * z)      # die Sonnenflecken gleiten an ihren Platz
    return stell
AUFTRITTE = {'b': dict(szene='m09_september', von=DA, bis=AB[1], kam=_kam, licht=_himmel, bau=_bau)}

# ---------- Lichtkranz ----------
RAND = [2.04, 2.08, 2.04, 2.08, 2.10, 2.08, 2.12, 2.06, 1.86, 1.72, 1.72, 1.70, 1.74, 1.92, 2.20, 2.32, 2.16, 2.16, 2.12, 2.14, 2.22, 2.30, 2.26, 2.12, 2.04, 2.00, 1.98, 1.94, 1.94, 1.94, 1.94, 1.92, 1.96, 2.02, 2.12, 2.06]   # Ausdehnung je 10 Grad (0 = rechts, im Uhrzeigersinn), in Scheibenradien
NW, NR, RM = 4096, 900, 3.4; _C = {}
def _ring(a, breite):
    """Rauschen auf dem Kreis glätten (Gauß, in Winkelschritten)"""
    f = np.fft.rfftfreq(NW) * NW; return np.fft.irfft(np.fft.rfft(a, axis=-1) * np.exp(-.5 * (2 * np.pi * f / NW * breite) ** 2), NW, axis=-1)
def _kranz():
    """zwei Farbtafeln in Winkel × Abstand (Lichtwerte): wie im Foto und aus der Nähe"""
    if _C: return _C
    G = np.random.default_rng(12); e = np.interp(np.arange(NW) / NW * 36, np.arange(37), RAND + RAND[:1]); e = _ring(e, NW / 60); rho = 1 + (RM - 1) * (np.arange(NR) / (NR - 1)) ** 1.5; r = rho[:, None]
    q = (r - 1) / (e[None] - 1); K = np.float32([[0, 1, 1, .98], [.20, 1, 1, .97], [.38, .985, .97, .88], [.52, .95, .87, .66], [.68, .84, .69, .44], [.84, .66, .48, .32], [1., .46, .33, .22], [1.18, .24, .13, .08], [1.4, 0, 0, 0], [9, 0, 0, 0]])
    foto_ = np.stack([np.interp(q, K[:, 0], K[:, 1 + c]) for c in range(3)], -1)
    def strahl(breite, drift):                                                # Strahlen: auf dem Kreis verrauscht, nach außen breiter und leicht gebogen
        z = _ring(G.normal(0, 1, NW), breite); z /= z.std(); i = (np.arange(NW)[None] + NW / (2 * np.pi) * drift * (r - 1) * np.sin(2 * np.arange(NW) / NW * 2 * np.pi + .6)[None]); i0 = np.floor(i).astype(int); f = i - i0; return z[i0 % NW] * (1 - f) + z[(i0 + 1) % NW] * f
    s = .50 * strahl(70, .16) + .34 * strahl(26, .20) + .22 * strahl(10, .22); g = np.clip(1 + .46 * s * np.clip((r - 1) / .25, 0, 1), .15, 2.6); weit = .40 * (e[None] - 1) * np.clip(1 + .30 * s, .5, 1.8)
    i = 1.15 * np.exp(-(r - 1) / .055) + .62 * g * np.exp(-((r - 1) / weit) ** 1.05); far = np.stack([np.interp((r - 1)[:, 0], [0, .12, .45, 1., 2.4], v) for v in ((1, 1, 1, .95, .8), (.965, .90, .72, .52, .38), (.88, .71, .42, .22, .13))], -1)[:, None]
    nah = i[..., None] * far
    for w, b_, h in ((183., 5.0, .060), (171., 2.4, .032), (62., 3.2, .040), (318., 2.0, .028)):              # Protuberanzen: kleine rote Bögen am Rand (die große links ist auch im Foto)
        d = (np.arange(NW) / NW * 360 - w + 180) % 360 - 180; p = np.exp(-(d / b_) ** 4)[None] * np.clip(1 - (r - 1) / h, 0, 1) ** .7; nah += (p * 1.3)[..., None] * np.float32([1., .16, .14])
    nah += (np.exp(-((r - 1) / .006) ** 2) * .9)[..., None] * np.float32([1., .34, .30])
    _C['foto'] = np.pad(lin(foto_), ((0, 0), (0, 1), (0, 0)), mode='wrap').astype(np.float32); _C['nah'] = np.pad(nah, ((0, 0), (0, 1), (0, 0)), mode='wrap').astype(np.float32); return _C
def _himmelbild():
    """Himmel des Fotos ohne Kranz und ohne Korn (für das Hineinfahren)"""
    if 'himmel' not in _C:
        im = L.lade('aug'); k = .125; z = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32); y, x = np.mgrid[0:z.shape[0], 0:z.shape[1]]; m = (np.hypot(x - FX * k, y - FY * k) > FR * k * 2.9).astype(np.float32); m *= (z.max(2) < 95) & (z[..., 2] < z[..., 0] + 14)
        n = cv2.GaussianBlur(m, (0, 0), 9.) + 1e-4; _C['himmel'] = cv2.GaussianBlur(z * m[..., None], (0, 0), 9.) / n[..., None]
    return _C['himmel']
def _warp(im, x0, y0, s, w, k=1.):
    """Fotoausschnitt: Fotopunkt (x0, y0) liegt links oben, s = Bildbreiten je Fotopunkt; im ist um k verkleinert"""
    h = round(w * HB); f = 1 / (s * w) * k; x0, y0 = x0 * k, y0 * k
    if f > 1.6: r = 1.25 / f; im = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA); x0, y0, f = x0 * r, y0 * r, f * r
    M = np.array([[f, 0, x0 + .5 * f - .5], [0, f, y0 + .5 * f - .5]]); return np.clip(cv2.warpAffine(im, M, (w, h), flags=cv2.WARP_INVERSE_MAP | (cv2.INTER_CUBIC if im.dtype == np.uint8 else cv2.INTER_LINEAR), borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)[..., ::-1] * .98 / 255., 0, 1)
def _aussen(t, w, netz_):
    """Foto und Kranz zur Zeit t in Lichtwerten, dazu die Maske der Scheibe"""
    cx, cy, R = _lage(t); s = R / FR; x0, y0 = FX + .5 - cx / s, FY + .5 - cy / s; n = ss(.055, .105, R); x, y = netz_; dx, dy = x - cx, y - cy; d = np.hypot(dx, dy) / R
    a = _warp(L.lade('aug'), x0, y0, s, w) if n < 1 else None
    if n <= 0: return lin(a), np.zeros_like(d), R
    C = _kranz(); i = np.clip((np.clip(d, 1, RM) - 1) / (RM - 1), 0, 1) ** (1 / 1.5) * (NR - 1); th = (np.arctan2(dy, dx) / (2 * np.pi)) % 1. * NW; nah = ss(.07, .30, R)
    k = cv2.remap(C['foto'], th.astype(np.float32), i.astype(np.float32), cv2.INTER_LINEAR); 
    if nah > 0: k = k * (1 - nah) + cv2.remap(C['nah'], th.astype(np.float32), i.astype(np.float32), cv2.INTER_LINEAR) * nah
    h = lin(_warp(_himmelbild(), x0, y0, s, w, .125)); k = k * np.clip((RM - d) / .5, 0, 1)[..., None]; k = 1 - (1 - h) * (1 - np.clip(k, 0, 1)); rand = max(.010, 1.3 / (R * w)); m = np.clip((1 + rand - d) / (2 * rand), 0, 1); m = m * m * (3 - 2 * m)
    k = k * (1 - m[..., None]) + h * m[..., None]
    return (k if n >= 1 else lin(a) * (1 - n) + k * n), m * n, R
def misch(t, hol, w):
    if t <= AB[0] + 1e-6: return foto('aug', t, w)
    if t >= DURCH + .06: return hol('b', t)
    nz = netz(w); R = _lage(t)[2]; n = 1 if R < .034 else 7; A, M = 0., 0.                                                     # Bewegungsunschärfe: Verschluss wie in Blender (halbe Bildzeit bei 50 Bildern/s)
    for j in range(n): a, m, _ = _aussen(t + ((j + .5) / n - .5) * .010 if n > 1 else t, w, nz); m = m[..., None] * (ss(.045, .12, R) if t >= DA else 0.); A = A + a * (1 - m); M = M + m
    return sicht(A / n + (M / n * lin(hol('b', t)) if np.max(M) > 0 else 0.))
