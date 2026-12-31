# Lage der Originalfotos im Bild: foto(name, t) → (Bild, x0, y0, s): Fotopunkt (px, py) liegt im Bild (Breite 1) bei ((px − x0) · s, (py − y0) · s).
# Jede Fahrt ist gerade und weich (Anlauf nur dort, wo das Foto ruht); über das Bild hinaus (im Fenster beim Rückzug) reicht der Ausschnitt je 39 % zur Seite und 12,5 % nach oben und unten.
import os, numpy as np, cv2
import filmplan as P
D = os.path.dirname(os.path.abspath(__file__)); HB = 16 / 9; _c = {}
def lade(name):
    if name not in _c: _c[name] = cv2.imread(f'{D}/fotos/{name}.jpg', cv2.IMREAD_COLOR)
    return _c[name]
# name: (Datei, [(t, Mitte x, Mitte y, Ausschnitthöhe)] in Fotopunkten bei Breite 3840, Rand)
WEG = {
    'jan': [(8.55, 1385, 1200, 2360), (11.10, 1010, 1370, 1520)],
    'mrz': [(26.30, 1900, 1110, 1500), (29.10, 2120, 1125, 1560)],
    'aug': [(54.20, 2090, 1560, 1500), (58.70, 1985, 2250, 3300)],
    'sep': [(62.40, 1900, 1000, 1500), (66.40, 1900, 1000, 1400)]}
def lage(name, t):
    """(x0, y0, s) für Bildbreite 1; s = Bildbreiten je Fotopunkt"""
    im = lade(name); k = im.shape[1] / 3840
    if name == 'apr':
        import zeiten as Z
        q = t - (P.M['m04_april'][1] - Z.APRIL0)                                   # Zeit des Stiltests: dort deckt sich das Modell mit dem Foto
        x0, m, oben = Z.foto(q); x0, y0, s = x0, -oben / m, m / 1080
        u = np.clip((t - 31.0) / (33.45 - 31.0), 0, 1); u = u * u * (3 - 2 * u); z = 1 + .32 * u;   # danach langsam auf die Erde zu, bis das Foto auch das ganze Fenster füllt
        cx, cy = x0 + .5 / s, y0 + .5 * HB / s; zx, zy = 2420, 1040; cx, cy = cx + (zx - cx) * u, cy + (zy - cy) * u; s *= z; x0, y0 = cx - .5 / s, cy - .5 * HB / s
    else:
        a, b = WEG[name]; u = (t - a[0]) / (b[0] - a[0]); cx, cy = a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u; h = a[3] * (b[3] / a[3]) ** u; s = HB / h; x0, y0 = cx - .5 / s, cy - .5 * h
    return x0 * k, y0 * k, s / k
def bild(name, t, w):
    """Foto bildfüllend in Breite w (BGR, float)"""
    im = lade(name); x0, y0, s = lage(name, t); h = round(w * HB); f = 1 / (s * w); q = im
    if f > 1.6: r = 1.25 / f; q = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA); x0, y0, f = x0 * r, y0 * r, f * r
    M = np.array([[f, 0, x0 + .5 * f - .5], [0, f, y0 + .5 * f - .5]]); return cv2.warpAffine(q, M, (w, h), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
def im_fenster(name, t, ecken, w):
    """Foto in der Fensteröffnung: ecken = Bildlage der Tafel (1 breit, 1,25 hoch; zu Beginn des Rückzugs füllt ihr mittleres Stück von 0,5625 × 1 das Bild)"""
    im = lade(name); x0, y0, s = lage(name, t); h = round(w * HB); b = 1 / .5625; E = np.array(ecken, np.float64) * [w, w]
    q = np.array([[.5 - b / 2, HB * (.5 - .625)], [.5 + b / 2, HB * (.5 - .625)], [.5 + b / 2, HB * (.5 + .625)], [.5 - b / 2, HB * (.5 + .625)]]) / s + [x0, y0]
    br = np.linalg.norm(E[1] - E[0]); fp = np.linalg.norm(q[1] - q[0]) / max(br, 1.)
    if fp > 1.6: r = 1.25 / fp; im = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA); q = q * r
    H = cv2.getPerspectiveTransform((q - .5).astype(np.float32), (E - .5).astype(np.float32)); return cv2.warpPerspective(im, H, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
