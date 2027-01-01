# Texturen für Szene H (Schulhof und Krankenhaus): Kreidebild, Schulfenster, Uhr, Schilder, Bettnummern. Werden einmal erzeugt und liegen dann in h_tex/.
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter
D = os.path.dirname(os.path.abspath(__file__)); TX = f'{D}/h_tex'; TAU = 2 * math.pi
os.makedirs(TX, exist_ok=True)
def hexf(c): c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def holen(name, fn, neu=False):
    """Pfad der Textur; erzeugt sie beim ersten Mal"""
    p = f'{TX}/{name}'
    if neu or not os.path.exists(p): r = fn(); (r if isinstance(r, Image.Image) else Image.fromarray(np.clip(np.asarray(r) * 255 + .5, 0, 255).astype(np.uint8))).save(p)
    return p

# ---------- Kreide: Farbe (RGB) und Auftrag (Graustufen); die Körnung macht erst der Asphalt-Shader ----------
MX, MY, HALB = 0., 4.6, 4.2            # Mitte des Kreidebilds auf dem Hof, halbe Kantenlänge in m
KF = dict(rosa='#ff6f9c', gelb='#ffd23c', blau='#4fb4f0', mint='#5fd693', orange='#ff9440', lila='#b48bf0', weiss='#fbf8f0')
class Kreide:
    def __init__(s, px=4096, seed=4):
        s.px = px; s.k = px / (2 * HALB); R = np.random.default_rng(seed); s.R = R; s.rgb = np.ones((px, px, 3), np.float32) * hexf(KF['weiss']).astype(np.float32); s.d = np.zeros((px, px), np.float32)
        no = lambda sg: (lambda n: (n - n.mean()) / n.std())(gaussian_filter(R.normal(size=(px // 2, px // 2)).astype(np.float32), sg, mode='wrap')).repeat(2, 0).repeat(2, 1); s.n1, s.n2 = no(7), no(1.1)
    def p(s, P): return [((x - MX + HALB) * s.k, (MY + HALB - y) * s.k) for x, y in P]
    def wackel(s, P, amp=.006, schritt=.007):
        """Linie dicht abtasten und leicht verwackeln"""
        Q = [];
        for a, b in zip(P[:-1], P[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / schritt)); Q += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        Q.append(P[-1]); Q = np.array(Q); n = len(Q); w = s.R.normal(size=(n, 2)); w = gaussian_filter(w, (min(22, max(1, n / 8)), 0)); w = w / (w.std() + 1e-6) * amp; return Q + w
    def auf(s, mask, farbe, druck, box, streif=.24):
        x0, y0, x1, y1 = box; sl = (slice(y0, y1), slice(x0, x1)); m = mask; c = hexf(KF.get(farbe, farbe)).astype(np.float32); d = m * np.clip(druck + streif * .5 * s.n1[sl] + .10 * s.n2[sl], 0, 1); a = np.clip(m * 1.4, 0, 1)[..., None]
        s.rgb[sl] = s.rgb[sl] * (1 - a) + c * a; s.d[sl] = np.maximum(d, s.d[sl] * (1 - m * .75))
    def strich(s, P, breite, farbe='weiss', druck=.86, amp=.006, glatt=1.6, zu=False):
        Q = s.wackel(list(P) + ([P[0]] if zu else []), amp); q = s.p(Q); r = breite * s.k / 2; xs, ys = [a for a, _ in q], [b for _, b in q]; pad = int(r + 8); x0, y0 = max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad); x1, y1 = min(s.px, int(max(xs)) + pad), min(s.px, int(max(ys)) + pad)
        if x1 <= x0 or y1 <= y0: return
        im = Image.new('L', (x1 - x0, y1 - y0), 0); dr = ImageDraw.Draw(im); q = [(a - x0, b - y0) for a, b in q]; rr = r * (1 + .10 * gaussian_filter(s.R.normal(size=len(q)), 12) * 5); [dr.ellipse((a - c, b - c, a + c, b + c), fill=255) for (a, b), c in zip(q, rr)]; dr.line(q, fill=255, width=max(1, int(2 * r * .96))); s.auf(gaussian_filter(np.asarray(im, np.float32) / 255, glatt), farbe, druck, (x0, y0, x1, y1))
    def fuell(s, poly, farbe, winkel=35., druck=.60, ab=.021, br=.027, rand=.012):
        """Fläche mit hin und her gezogener Kreide füllen"""
        q = s.p(poly); xs, ys = [a for a, _ in q], [b for _, b in q]; pad = 12; x0, y0 = max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad); x1, y1 = min(s.px, int(max(xs)) + pad), min(s.px, int(max(ys)) + pad); w, h = x1 - x0, y1 - y0
        pm = Image.new('L', (w, h), 0); ImageDraw.Draw(pm).polygon([(a - x0, b - y0) for a, b in q], fill=255); pm = gaussian_filter(np.asarray(pm, np.float32) / 255, rand * s.k); wob = gaussian_filter(s.R.normal(size=(h, w)).astype(np.float32), 5); wob /= wob.std() + 1e-6; pm = np.clip((pm - .62 - .10 * wob) * 5, 0, 1)
        im = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(im); a = math.radians(winkel); L = math.hypot(w, h); n = int(L / (ab * s.k)) + 2; ca, sa = math.cos(a), math.sin(a)
        for i in range(n):
            o = (i - n / 2) * ab * s.k * (1 + s.R.normal() * .05); j = s.R.normal(size=2) * .10 * ab * s.k * 6; p0 = (w / 2 - sa * o - ca * L * .6, h / 2 + ca * o - sa * L * .6 + j[0]); p1 = (w / 2 - sa * o + ca * L * .6, h / 2 + ca * o + sa * L * .6 + j[1]); dr.line([p0, p1], fill=int(255 * s.R.uniform(.62, 1.)), width=max(1, int(br * s.k * s.R.uniform(.75, 1.1))))
        m = gaussian_filter(np.asarray(im, np.float32) / 255, 1.8); s.auf(pm * (.42 + .58 * m), farbe, druck, (x0, y0, x1, y1), .30)
def bogen(cx, cy, r, a0, a1, n=24, ry=None): ry = ry or r; return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
ZIFF = {     # Handschrift-Ziffern als Striche, Höhe 1, Mitte im Ursprung
 '1': [[(-.20, .24), (.04, .50), (.04, -.50)]],
 '2': [bogen(0, .22, .26, 165, -35, 16) + [(-.27, -.50), (.29, -.48)]],
 '3': [bogen(-.02, .245, .245, 140, -85, 16) + bogen(-.02, -.225, .275, 85, -145, 18)],
 '4': [[(.06, .50), (-.28, -.14), (.30, -.12)], [(.12, .14), (.10, -.50)]],
 '5': [[(.24, .48), (-.18, .48), (-.21, .06)] + bogen(-.01, -.18, .29, 125, -140, 20, .31)],
 '6': [[(.18, .50), (-.02, .32), (-.20, .02), (-.26, -.22)] + bogen(0, -.22, .26, 180, 540, 26, .27)],
 '7': [[(-.26, .46), (.27, .47), (.02, -.02), (-.07, -.50)], [(-.13, .02), (.20, .04)]],
 '8': [bogen(0, .255, .20, 270, -90, 24, .23) + bogen(0, -.235, .255, 90, 450, 26, .255)],
 '9': [bogen(-.01, .22, .245, 0, 360, 24, .26) + [(.235, .10), (.20, -.20), (.06, -.50)]],
 '0': [bogen(0, 0, .235, 90, 450, 28, .47)]}
def ziffer(K, t, cx, cy, h, br=.052, farbe='weiss'):
    w = {'10': .58}.get(t, 0.) * h; xs = [cx] if len(t) == 1 else [cx - w / 2 + .02, cx + w / 2 - .02]
    for ch, x in zip(t, xs): [K.strich([(x + a * h, cy + b * h) for a, b in S], br, farbe, .97, .003) for S in ZIFF[ch]]
def rund_rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
FELD = .56
def kreidebild():
    """Himmel und Hölle mit den Feldern 1 bis 10 in einem großen bunten Kreidekreis"""
    K = Kreide(); f = FELD; y = MY - 4.02 * f; R0, R1 = 2.82, 3.18; fk = ['rosa', 'orange', 'gelb', 'mint', 'blau', 'lila'] * 2
    for i in range(12):        # großer Kreis aus zwölf farbigen Abschnitten
        a0, a1 = 90 + 30 * i - 15, 90 + 30 * i + 15; po = bogen(MX, MY, R1 - .015, a0, a1, 14) + bogen(MX, MY, R0 + .015, a1, a0, 14); K.fuell(po, fk[i], -(a0 + 15) + 25, .74); K.strich([(MX + (R0 - .01) * math.cos(math.radians(a0)), MY + (R0 - .01) * math.sin(math.radians(a0))), (MX + (R1 + .01) * math.cos(math.radians(a0)), MY + (R1 + .01) * math.sin(math.radians(a0)))], .030, 'weiss', .9)
    for r in (R0, R1): K.strich(bogen(MX, MY, r, 0, 360, 150)[:-1], .042, 'weiss', .95, .009, zu=True)
    Z = [('1', 0, 'rosa'), ('2', 0, 'gelb'), ('3', 0, 'blau'), ('45', 1, 'mint'), ('6', 0, 'orange'), ('78', 1, 'lila'), ('9', 0, 'rosa'), ('10', 2, 'gelb')]; L = []
    for t, art, c in Z:
        if art == 0: q = rund_rect(-f / 2, y, f / 2, y + f); K.fuell(q, c, 38 + 9 * (len(L) % 3), .72); L.append((q, t, 0, y + f / 2))
        elif art == 1:
            for j, ch in enumerate(t): q = rund_rect((j - 1) * f, y, j * f, y + f); K.fuell(q, (c, {'mint': 'blau', 'lila': 'mint'}[c])[j], 40 if j else -40, .72); L.append((q, ch, (j - .5) * f, y + f / 2))
        else: q = [(-f, y)] + [(f * math.cos(a), y + 1.12 * f * math.sin(a)) for a in np.linspace(math.pi, 0, 26)][1:-1] + [(f, y)]; K.fuell(q, c, 32, .74); L.append((q, t, 0, y + .50 * f))
        y += f
    for q, t, cx, cy in L: K.strich(q, .036, 'weiss', .97, .005, zu=True)
    for q, t, cx, cy in L: ziffer(K, t, MX + cx, cy, .36)
    ys = MY - 4.02 * f; K.strich(bogen(0, ys - .05, .34, 200, 340, 14, .22), .03, 'weiss', .85)          # kleiner Startbogen
    def blume(x, y_, r, c, c2): [K.fuell(bogen(x + r * .62 * math.cos(a), y_ + r * .62 * math.sin(a), r * .31, 0, 360, 18), c, 20 + 57 * i, .74) for i, a in enumerate(np.arange(6) * TAU / 6)]; [K.strich(bogen(x + r * .62 * math.cos(a), y_ + r * .62 * math.sin(a), r * .31, 0, 360, 24)[:-1], .02, 'weiss', .9, .003, zu=True) for a in np.arange(6) * TAU / 6]; K.fuell(bogen(x, y_, r * .30, 0, 360, 18), c2, 10, .85)
    def herz(x, y_, r, c): P = [(x + r * .062 * 16 * math.sin(a) ** 3, y_ + r * .062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, TAU, 40)[:-1]]; K.fuell(P, c, 35, .76); K.strich(P, .026, 'weiss', .9, .004, zu=True)
    def stern(x, y_, r, c, dr=0.): P = [(x + r * (1 if i % 2 == 0 else .45) * math.cos(math.pi / 2 + dr + i * math.pi / 5), y_ + r * (1 if i % 2 == 0 else .45) * math.sin(math.pi / 2 + dr + i * math.pi / 5)) for i in range(10)]; K.fuell(P, c, 30, .76); K.strich(P, .024, 'weiss', .9, .004, zu=True)
    blume(3.55, 8.05, .46, 'rosa', 'gelb'); stern(-3.6, 8.1, .46, 'gelb', .1); herz(-3.55, 1.12, .42, 'rosa'); blume(3.55, 1.12, .44, 'lila', 'orange')
    [stern(q * 1.62, MY + e * 1.35, .17, c, .2 * q) for q, e, c in ((-1, 1, 'blau'), (1, 1, 'orange'), (-1, -1, 'orange'), (1, -1, 'blau'))]
    Image.fromarray((np.clip(K.rgb, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{TX}/kreide_c.png'); Image.fromarray((np.clip(gaussian_filter(K.d, .6), 0, 1) * 255 + .5).astype(np.uint8)).save(f'{TX}/kreide_d.png')
def kreide_pfade():
    if not (os.path.exists(f'{TX}/kreide_c.png') and os.path.exists(f'{TX}/kreide_d.png')): kreidebild()
    return f'{TX}/kreide_c.png', f'{TX}/kreide_d.png'

# ---------- Schulfenster: zwölf verschiedene Scheiben mit Blick ins Klassenzimmer ----------
def fenster_atlas(w=300, h=440, n=12):
    R = np.random.default_rng(21); A = Image.new('RGB', (w * 6, h * 2)); vor = ['#d9c79a', '#c9b98f', '#8fb1bd', '#d2a45a']
    for i in range(n):
        S = 2; W, H = w * S, h * S; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); hell = R.uniform(.8, 1.15)
        for y in range(H): u = y / H; c = np.array([.115, .135, .145]) * hell * (1.35 - .75 * u); d.line([(0, y), (W, y)], fill=tuple(int(255 * v) for v in np.clip(c, 0, 1)))
        # Decke mit Leuchtenreihe, Rückwand, Tafel oder Plakate
        d.polygon([(0, 0), (W, 0), (W * .86, H * .22), (W * .14, H * .22)], fill=(58, 62, 60)); d.rectangle((W * .14, H * .22, W * .86, H * .80), fill=(46, 50, 47)); an = R.random() < .6
        for q in (.30, .62): d.polygon([(W * q, H * .02), (W * (q + .07), H * .02), (W * (q * .72 + .185), H * .18), (W * (q * .72 + .145), H * .18)], fill=(255, 238, 196) if an else (92, 94, 90))
        if i % 3 == 0: d.rectangle((W * .24, H * .36, W * .76, H * .56), fill=(28, 58, 46)); d.line([(W * .30, H * .42), (W * .52, H * .41)], fill=(150, 170, 160), width=4); d.line([(W * .30, H * .47), (W * .62, H * .465)], fill=(150, 170, 160), width=4)
        elif i % 3 == 1:
            for k in range(5): x = W * (.18 + .13 * k); y = H * R.uniform(.33, .40); d.rectangle((x, y, x + W * .10, y + H * .10), fill=tuple(int(60 + v * 70) for v in hexf(list(KF.values())[int(R.integers(6))])))
        # Fensterbank mit Pflanzen, gebastelte Bilder an der Scheibe
        if i % 2 == 0:
            for k in range(int(R.integers(1, 3))):
                x = W * R.uniform(.15, .85); d.polygon([(x - 26, H * .93), (x + 26, H * .93), (x + 20, H), (x - 20, H)], fill=(150, 84, 52)); [d.ellipse((x + math.cos(a) * r - 15, H * .885 - abs(math.sin(a)) * r - 22, x + math.cos(a) * r + 15, H * .885 - abs(math.sin(a)) * r + 14), fill=(52, 96 + int(R.integers(40)), 48)) for a in np.linspace(0, math.pi, 9) for r in (18, 46)]
        if i in (4, 9):
            for k in range(3):
                x, y = W * (.22 + .28 * k), H * R.uniform(.50, .78); c = tuple(int(255 * v) for v in hexf(list(KF.values())[int(R.integers(6))])); art = int(R.integers(3))
                if art == 0: [d.ellipse((x + 24 * math.cos(a) - 17, y + 24 * math.sin(a) - 17, x + 24 * math.cos(a) + 17, y + 24 * math.sin(a) + 17), fill=c) for a in np.arange(6) * TAU / 6]; d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 236, 150))
                elif art == 1: [d.ellipse((x + q * 30 - 27, y + e * 18 - 22, x + q * 30 + 27, y + e * 18 + 22), fill=c) for q in (-1, 1) for e in (-1, 1)]; d.line([(x, y - 34), (x, y + 34)], fill=(40, 36, 34), width=9)
                else: d.polygon([(x + 46 * (1 if j % 2 == 0 else .45) * math.sin(j * math.pi / 5), y - 46 * (1 if j % 2 == 0 else .45) * math.cos(j * math.pi / 5)) for j in range(10)], fill=c)
        # Vorhang an einer Seite, bei einigen ein halb herabgelassenes Rollo
        v = hexf(vor[int(R.integers(4))]) * 255
        if i % 4 in (0, 1, 3):
            q = i % 2; b = R.uniform(.16, .26); 
            for x in range(int(W * b)): f = .62 + .30 * math.sin(x / W * 95 + i) * .5 + .15; xx = x if q else W - 1 - x; d.line([(xx, 0), (xx, H)], fill=tuple(int(min(255, k * f)) for k in v))
        if i in (2, 5, 9): hh = H * (.30, .46, .22)[(2, 5, 9).index(i)]; d.rectangle((0, 0, W, hh), fill=(214, 204, 178)); [d.line([(0, y), (W, y)], fill=(186, 176, 150), width=2) for y in range(0, int(hh), 22)]; d.rectangle((0, hh - 8, W, hh), fill=(150, 142, 122))
        A.paste(im.resize((w, h), Image.LANCZOS), (i % 6 * w, i // 6 * h))
    return A
# ---------- Foyer hinter der Eingangstür ----------
def foyer(w=1170, h=786):
    S = 2; W, H = w * S, h * S; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); R = np.random.default_rng(5); X0, X1, Y0, Y1 = W * .27, W * .73, H * .20, H * .70
    def verlauf(poly, c0, c1, y0, y1):
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255); a = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1)[:, None, None]; g = (np.array(hexf(c0)) * (1 - a) + np.array(hexf(c1)) * a) * 255; im.paste(Image.fromarray(np.broadcast_to(g, (H, W, 3)).astype(np.uint8)), (0, 0), m)
    verlauf([(0, 0), (W, 0), (X1, Y0), (X0, Y0)], '#6d6350', '#a08f6e', 0, Y0); verlauf([(0, H), (W, H), (X1, Y1), (X0, Y1)], '#8a7350', '#4a3d2c', Y1, H); verlauf([(0, 0), (X0, Y0), (X0, Y1), (0, H)], '#7e6d4e', '#54462f', 0, H); verlauf([(W, 0), (X1, Y0), (X1, Y1), (W, H)], '#7e6d4e', '#54462f', 0, H); verlauf([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], '#b39c6e', '#8a744c', Y0, Y1); d = ImageDraw.Draw(im)
    for u in (.16, .42, .70, .93):       # Fliesenfugen und Deckenleuchten in der Flucht
        y = Y1 + (H - Y1) * u ** 1.6; k = (y - Y1) / (H - Y1); d.line([(X0 * (1 - k), y), (X1 + (W - X1) * k, y)], fill=(62, 51, 36), width=4)
    for i in range(1, 8): xa = X0 + (X1 - X0) * i / 8; xb = W * i / 8; d.line([(xa, Y1), (xb, H)], fill=(62, 51, 36), width=4)
    for u, r in ((.18, 46), (.52, 74), (.92, 120)):
        y = Y0 * (1 - u); [d.ellipse((W / 2 + q * (.10 + .16 * u) * W - r, y - r * .30, W / 2 + q * (.10 + .16 * u) * W + r, y + r * .30), fill=(255, 238, 204)) for q in (-1, 1)]
    # Rückwand: Pinnwand mit Kinderbildern in der Mitte, zwei Türen
    d.rectangle((W * .395, H * .315, W * .605, H * .50), fill=(150, 112, 70), outline=(92, 64, 38), width=8); k = 0
    for j in range(2):
        for i in range(5): x, y = W * (.408 + .039 * i), H * (.332 + .080 * j); c = hexf(list(KF.values())[k % 6]); k += 1; d.rectangle((x, y, x + W * .030, y + H * .062), fill=(236, 232, 220)); d.ellipse((x + W * .006, y + H * .012, x + W * .024, y + H * .048), fill=tuple(int(40 + 190 * v) for v in c))
    for q in (.305, .640): d.rectangle((W * q, H * .36, W * (q + .058), Y1), fill=(92, 120, 118), outline=(60, 74, 72), width=7); d.rectangle((W * (q + .012), H * .40, W * (q + .046), H * .50), fill=(226, 214, 180))
    # Garderoben an den Seitenwänden
    for s_ in (0, 1):
        for i in range(6): u = .10 + .14 * i; x = X0 * u if s_ == 0 else W - X0 * u; yt = Y0 * u; yb = H - (H - Y1) * u; hy = yt + (yb - yt) * .42; b = 30 * (1.35 - u); c = hexf(['#3f7fb8', '#d8a23a', '#4e9a74', '#8a62a8', '#d0703a', '#48a0a0'][(i + 3 * s_) % 6]); d.rounded_rectangle((x - b, hy, x + b, hy + (yb - yt) * .22), radius=int(b * .5), fill=tuple(int(210 * v) for v in c))
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255; return Image.fromarray((np.clip(gaussian_filter(a, (1.2, 1.2, 0)), 0, 1) * 255).astype(np.uint8))
# ---------- Uhr (9:40) ----------
def uhr(px=1024, std=9, mi=40):
    S = 2; W = px * S; im = Image.new('RGB', (W, W), '#f3efe4'); d = ImageDraw.Draw(im); c = W / 2; P = lambda a, r: (c + r * c * math.sin(math.radians(a)), c - r * c * math.cos(math.radians(a)))
    for i in range(60):
        a = i * 6; gross = i % 5 == 0; b = .034 if gross else .011; r0, r1 = (.70, .93) if gross else (.86, .93); q = lambda r, s_: (P(a, r)[0] + s_ * b * c * math.cos(math.radians(a)), P(a, r)[1] + s_ * b * c * math.sin(math.radians(a))); d.polygon([q(r0, -1), q(r1, -1), q(r1, 1), q(r0, 1)], fill='#17191b')
    def zeiger(a, L, b0, b1, hin): q = lambda r, s_, b: (P(a, r)[0] + s_ * b * c * math.cos(math.radians(a)), P(a, r)[1] + s_ * b * c * math.sin(math.radians(a))); d.polygon([q(-hin, -1, b0), q(L, -1, b1), q(L, 1, b1), q(-hin, 1, b0)], fill='#17191b')
    zeiger((std % 12) * 30 + mi * .5, .53, .060, .044, .15); zeiger(mi * 6, .82, .046, .030, .17); d.ellipse((c - .075 * c, c - .075 * c, c + .075 * c, c + .075 * c), fill='#17191b'); return im.resize((px, px), Image.LANCZOS)
# ---------- Schild „Station 3“ und Bettnummern ----------
def schild(text='Station 3', b=1.24, h=.324, ppm=900, grund='#1f6a55', schrift='#f7f7f1'):
    S = 2; W, H = int(b * ppm * S), int(h * ppm * S); im = Image.new('RGB', (W, H), grund); d = ImageDraw.Draw(im); r = int(.018 * ppm * S); d.rounded_rectangle((r, r, W - r, H - r), radius=int(.03 * ppm * S), outline=schrift, width=int(.007 * ppm * S)); f = ImageFont.truetype(f'{D}/font_Overpass.ttf', int(.215 * ppm * S))
    try: f.set_variation_by_axes([700])
    except Exception: pass
    bb = d.textbbox((0, 0), text, font=f); d.text(((W - bb[2] + bb[0]) / 2 - bb[0], (H - bb[3] + bb[1]) / 2 - bb[1]), text, font=f, fill=schrift); return im.resize((W // S, H // S), Image.LANCZOS)
def nummern(n0=97, n=48, w=200, h=120):
    A = Image.new('RGB', (w * 8, h * 6), '#f4f2ea'); d = ImageDraw.Draw(A); f = ImageFont.truetype(f'{D}/font_Overpass.ttf', 84)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    for i in range(n): x, y = i % 8 * w, i // 8 * h; d.rounded_rectangle((x + 6, y + 6, x + w - 7, y + h - 7), radius=14, outline='#1c3f36', width=5); bb = d.textbbox((0, 0), str(n0 + i), font=f); d.text((x + w / 2 - (bb[2] + bb[0]) / 2, y + h / 2 - (bb[3] + bb[1]) / 2), str(n0 + i), font=f, fill='#1c3f36')
    return A
if __name__ == '__main__':
    import time, sys; t = time.time(); kreidebild(); print('Kreide', round(time.time() - t, 1), 's')
    holen('fenster.png', fenster_atlas, True); holen('foyer.png', foyer, True); holen('uhr.png', uhr, True); holen('schild.png', schild, True); holen('nummern.png', nummern, True)
    c = np.asarray(Image.open(f'{TX}/kreide_c.png'), float) / 255; d = np.asarray(Image.open(f'{TX}/kreide_d.png'), float)[..., None] / 255; Image.fromarray(((c * d + .20 * (1 - d)) * 255).astype(np.uint8)).resize((1400, 1400), Image.LANCZOS).save(f'{D}/h_tmp/kreide_vorschau.jpg', quality=90)
