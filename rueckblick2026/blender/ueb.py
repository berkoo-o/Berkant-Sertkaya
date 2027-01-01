# Werkzeuge zum Mischen der Übergänge. Bilder: float32, RGB, 0 … 1, so wie sie am Ende aussehen (nach der Bildkurve); Koordinaten in Bildbreiten (x 0 … 1, y 0 … 1,7778)
import numpy as np, cv2, math
import filmplan as P, fotolage as L
HB = 16 / 9
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, x): x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x)
def s5(a, b, x): x = cl((x - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10)
def lerp(a, b, k): return a + (b - a) * k
def anlauf(x, n=3): x = cl(x); return x ** n                                   # aus der Ruhe immer schneller (Ausgang der alten Szene); Ende der Fahrt = 1
def auslauf(x, n=3): x = cl(x); return 1 - (1 - x) ** n                        # schnell hinein und weich zur Ruhe (Eingang der neuen Szene)
def netz(w): h = round(w * HB); y, x = np.mgrid[0:h, 0:w].astype(np.float32); return (x + .5) / w, (y + .5) / w
def zoom(b, s, von=(.5, HB / 2), nach=None, dreh=0., rand=cv2.BORDER_REFLECT_101):
    """Bild um den Faktor s vergrößern; der Punkt „von“ landet auf „nach“ (Vorgabe: bleibt liegen); dreh in Grad"""
    h, w = b.shape[:2]; n = nach or von; c, q = math.cos(math.radians(dreh)) / s, math.sin(math.radians(dreh)) / s
    M = np.array([[c, q, (von[0] - c * n[0] - q * n[1]) * w], [-q, c, (von[1] + q * n[0] - c * n[1]) * w]], np.float64); M[:, 2] += M[:, :2] @ [.5, .5] - .5
    if s < .8: f = s; k = cv2.resize(b, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); M = M * f; M[:, 2] += (f - 1) * 0.; return cv2.warpAffine(k, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=rand)
    return cv2.warpAffine(b, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=rand)
def sog(b, staerke, mitte=(.5, HB / 2), n=12):
    """Zoom-Unschärfe: staerke = Größenänderung während der Belichtung (0,1 = 10 %)"""
    if staerke < .003: return b
    return sum(zoom(b, 1 + staerke * ((i + .5) / n - .5), mitte) for i in range(n)) / n
def zug(b, dx, dy, n=14):
    """Bewegungsunschärfe entlang (dx, dy) in Bildbreiten"""
    h, w = b.shape[:2]
    if math.hypot(dx, dy) * w < .7: return b
    return sum(cv2.warpAffine(b, np.float32([[1, 0, dx * w * ((i + .5) / n - .5)], [0, 1, dy * w * ((i + .5) / n - .5)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) for i in range(n)) / n
def weich(b, r):
    """Unschärfe mit Radius r in Bildbreiten"""
    r = r * b.shape[1]; return b if r < .4 else cv2.GaussianBlur(b, (0, 0), r)
def lin(b): b = np.clip(b, 0, 1); return np.where(b <= .04045, b / 12.92, ((b + .055) / 1.055) ** 2.4).astype(np.float32)
def sicht(b): b = np.clip(b, 0, 1); return np.where(b <= .0031308, b * 12.92, 1.055 * b ** (1 / 2.4) - .055).astype(np.float32)
def blende(a, b, k):
    """Überblendung in Lichtwerten (wirkt wie Licht, nicht wie Milch); k = Zahl oder Maske (h, w)"""
    k = np.asarray(k, np.float32); k = k[..., None] if k.ndim == 2 else k; return sicht(lin(a) * (1 - k) + lin(b) * k)
def schein(b, staerke, radius=.05, ab=.75, farbe=(1, 1, 1)):
    """Überstrahlen heller Stellen"""
    if staerke <= 0: return b
    l = lin(b); h = l * np.clip((l.max(2, keepdims=True) - ab) / (1 - ab), 0, 1); g = weich(h, radius) + .5 * weich(h, radius * 3); return sicht(l + g * staerke * np.float32(farbe))
def kreis(w, mitte, r, rand=.01):
    """weiche Kreismaske 1 innen, 0 außen"""
    x, y = netz(w); d = np.sqrt((x - mitte[0]) ** 2 + (y - mitte[1]) ** 2); return np.clip((r + rand - d) / max(2 * rand, 1e-4), 0, 1) ** 1. 
def foto(name, t, w): return np.clip(L.bild(name, t, w)[..., ::-1] * .98 / 255., 0, 1).astype(np.float32).copy()
