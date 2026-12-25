# Texturen der Szene G (einmal rechnen, liegen danach fertig in g_tex/): python g_tex.py [name …]
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
D = os.path.dirname(os.path.abspath(__file__)); Z = f'{D}/g_tex'; TAU = 2 * math.pi
IT8, IT6, P5, P6, BC, OV = [f'{D}/font_{n}.ttf' for n in ('IT800', 'IT600', 'Pop500', 'Pop600', 'BarlowCondensed-SemiBold', 'Overpass')]
def norm(n): return (n - n.mean()) / (n.std() + 1e-9)
def rau(shape, s, seed, a=1.): return a * norm(gaussian_filter(np.random.default_rng(seed).normal(size=shape), s, mode='wrap'))
def oktav(shape, s, seed, n=4):
    o = np.zeros(shape)
    for i in range(n): o += rau(shape, tuple(max(.6, q / 2 ** i) for q in (s if hasattr(s, '__len__') else (s, s))), seed + i) * .55 ** i
    return norm(o)
def weg(name, a, grau=False):
    a = np.clip(a, 0, 1); im = Image.fromarray((a * 255 + np.random.default_rng(1).random(a.shape) * .8).clip(0, 255).astype(np.uint8), 'L' if grau else 'RGB'); im.save(f'{Z}/{name}.png'); print(name, im.size)
def hexf(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
def glatt(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

def pflaster(n=2048, L=4.0, reihen=26):
    """Reihenpflaster aus Naturstein: unregelmäßige Steine, runde Köpfe, dunkle Fugen; Kachel 4 x 4 m"""
    R_ = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n] / n * L; x = (x + rau((n, n), 26, 1, .0042) + rau((n, n), 8, 2, .0016)) % L; y = (y + rau((n, n), 26, 3, .0042) + rau((n, n), 8, 4, .0016)) % L
    h = L / reihen; r = np.minimum((y / h).astype(int), reihen - 1); fy = y / h - r; H = np.zeros((n, n)); ID = np.zeros((n, n), int); k = 0
    for j in range(reihen):
        m = r == j; w = R_.uniform(.125, .225, 40); c = np.cumsum(w); q = int(np.searchsorted(c, L)); w = w[:q + 1]; w *= L / w.sum(); c = np.concatenate([[0], np.cumsum(w)]); xm = (x[m] + R_.random() * L) % L; i = np.clip(np.searchsorted(c, xm, 'right') - 1, 0, len(w) - 1)
        dx = np.minimum(xm - c[i], c[i + 1] - xm); dy = np.minimum(fy[m], 1 - fy[m]) * h; e = .034; ax, ay = np.clip(1 - dx / e, 0, 1), np.clip(1 - dy / e, 0, 1); rr = np.sqrt(ax ** 2 + ay ** 2); H[m] = 1 - np.clip(rr, 0, 1.25) ** 2.4; ID[m] = k + i; k += len(w)
    ton = R_.normal(size=k); art = R_.random(k); H = np.clip(H, -.6, 1); fuge = 1 - glatt(H, -.12, .30); korn = rau((n, n), .9, 5, .5) + rau((n, n), 3.2, 6, .5); hoch = R_.normal(size=k)
    F = np.stack([np.where(art[ID] < .16, a, np.where(art[ID] > .86, b, c)) for a, b, c in zip(hexf('#7d756c'), hexf('#5b6065'), hexf('#74777a'))], 2); F = F * (1 + .13 * ton[ID] + .055 * korn + .05 * rau((n, n), 14, 7))[..., None]
    F = F * (1 - fuge[..., None]) + hexf('#2c2a24') * fuge[..., None] * (1 + .25 * korn[..., None]); moos = np.clip(rau((n, n), 60, 8) * .5 + .1, 0, 1)[..., None] * fuge[..., None]; F = F * (1 - .6 * moos) + hexf('#3c4526') * .6 * moos
    weg('pflaster_c', F); weg('pflaster_h', np.clip(.52 + .36 * np.clip(H, -.6, 1) * (1 + .0 * korn) + .035 * hoch[ID] * (1 - fuge) + .012 * korn, 0, 1), True)

def schiefer(n=(1400, 1680), L=(2.0, 2.4), reihen=14):
    """Schieferdeckung: überlappende Platten mit leicht runder Unterkante; Kachel 2,4 m breit, 2,0 m hoch"""
    R_ = np.random.default_rng(9); hh, ww = n; y, x = np.mgrid[0:hh, 0:ww].astype(float); y = (hh - 1 - y) / hh * L[0]; x = x / ww * L[1]; h = L[0] / reihen; nx = 12; b = L[1] / nx; H = np.zeros(n); ID = np.zeros(n, int); tiefste = np.full(n, 9.)
    for lage in (1, 0):       # Platte der eigenen Reihe oder (unterhalb der runden Kante) die der Reihe darunter
        r = np.floor(y / h).astype(int); r = r - lage * 0; xx = x + (r % 2) * b / 2; c = np.floor(xx / b).astype(int); u = xx / b - c; v = y / h - r; rund = .20 * (np.abs(u - .5) * 2) ** 3.2; dr = v - rund * 1.0
        r2 = np.where(dr < 0, r - 1, r); xx = x + (r2 % 2) * b / 2; c = np.floor(xx / b).astype(int); u = xx / b - c; v = y / h - r2; ID = (r2 % reihen) * nx + (c % nx); H = .95 - .55 * np.clip(v / 1.2, 0, 1); k1 = np.abs(v - .20 * (np.abs(u - .5) * 2) ** 3.2); kante = np.exp(-(k1 / .035) ** 2); fuge = np.exp(-(np.minimum(u, 1 - u) / .018) ** 2) * (v > .12)
    ton = R_.normal(size=reihen * nx); ro = R_.random(reihen * nx); korn = oktav(n, (3, 12), 3); F = hexf('#5a626b') * (1 + .15 * ton[ID] + .07 * korn)[..., None]; w = (ro[ID] > .88)[..., None]; F = F * (1 - w) + F * np.array([1.14, 1.0, .88]) * w; F = F * (1 - .45 * fuge - .30 * np.exp(-(np.clip(v - .20 * (np.abs(u - .5) * 2) ** 3.2, 0, 9) / .06)) * 0)[..., None]
    F = F * (1 + .16 * kante)[..., None]; weg('schiefer_c', F); weg('schiefer_h', np.clip(H - .35 * fuge + .02 * korn + .03 * ton[ID], 0, 1), True)

def beton(n=(1024, 2048), L=(2.5, 5.0), name='beton', hell=.66):
    """Sichtbeton mit Schalungsplatten, Ankerlöchern, Brettstruktur, Wolken; Kachel 5 x 2,5 m"""
    hh, ww = n; y, x = np.mgrid[0:hh, 0:ww].astype(float); y = (hh - 1 - y) / hh * L[0]; x = x / ww * L[1]; A = np.full(n, hell); A += .022 * oktav(n, 90, 11) + .014 * oktav(n, 18, 21) + .010 * rau(n, 1.1, 5) + .016 * oktav(n, (140, 14), 31)
    pl = (x / 1.25).astype(int); A += np.random.default_rng(5).normal(size=8)[pl] * .020; dx = np.abs((x + .625) % 1.25 - .625); f = np.exp(-(dx / .007) ** 2); H = .70 + .018 * oktav(n, 60, 41) + .012 * rau(n, 1.5, 6) - .34 * f + .10 * np.exp(-((dx - .016) / .008) ** 2); A = A * (1 - .30 * f) * (1 - .05 * np.exp(-(dx / .05) ** 2))
    for cx in (.3125, .9375):
        for cz in (.55, 1.95): dd = np.hypot((x % 1.25) - cx, y - cz); k = 1 - glatt(dd, .016, .024); A = A * (1 - .50 * k); H = H - .55 * k; A = A * (1 - .10 * np.exp(-((dd - .03) / .02) ** 2)); lauf = np.exp(-(((x % 1.25) - cx) / .012) ** 2) * (y < cz) * np.exp(-(cz - y) / .35); A = A * (1 - .05 * lauf)
    po = rau(n, 1.6, 77); p = np.clip((po - 3.0) * 1.2, 0, 1); A = A * (1 - .35 * p); H = H - .30 * p
    F = np.stack([A * 1.01, A, A * .972], 2); weg(name + '_c', F); weg(name + '_h', H, True)

def boden(n=(2048, 1024), L=(8., 4.)):
    """beschichteter Bunkerboden: graugrün, leicht fleckig, Fahrspuren des Rollwagens in der Mitte, Kratzer; Kachel 4 x 8 m"""
    hh, ww = n; y, x = np.mgrid[0:hh, 0:ww].astype(float); y = y / hh * L[0]; x = x / ww * L[1] - L[1] / 2; A = 1 + .035 * oktav(n, 120, 1) + .020 * oktav(n, 16, 7) + .012 * rau(n, 1., 3); R_ = np.random.default_rng(3)
    for q in (-.31, .31): A -= .045 * np.exp(-((np.abs(x) - .31 + rau(n, (60, 6), 5, .006)) / .035) ** 2) / 1
    im = Image.new('L', (ww * 2, hh * 2), 0); d = ImageDraw.Draw(im)
    for i in range(46): a = R_.normal(0, .25) + math.pi / 2; l = R_.uniform(60, 700); p, q = R_.random() * ww * 2, R_.random() * hh * 2; d.line([(p, q), (p + l * math.cos(a), q + l * math.sin(a))], fill=int(R_.uniform(60, 190)), width=int(R_.integers(1, 4)))
    k = np.asarray(im.resize((ww, hh), Image.LANCZOS), float) / 255; F = hexf('#7f877f') * (A + .16 * k)[..., None]; weg('boden_c', F); weg('boden_r', np.clip(.5 + .10 * oktav(n, 40, 13) + .06 * oktav(n, 7, 17) + .25 * k, 0, 1), True)

def putz(n=1024, L=2.0):
    """feiner Kratzputz, Kachel 2 x 2 m"""
    a = rau((n, n), 1.3, 1); b = rau((n, n), 2.8, 2); weg('putz_h', .5 + .11 * a + .10 * b + .05 * oktav((n, n), 60, 3), True)

def pappe(shape, seed, ton='#a9794a'):
    a = 1 + .030 * oktav(shape, 40, seed) + .018 * rau(shape, (.8, 5), seed + 9) + .012 * rau(shape, 1., seed + 3); w = np.sin(np.arange(shape[1]) / 3.1) * .008; return hexf(ton)[None, None] * (a + w)[..., None]
def schrift(d, xy, t, f, s, c, anchor='la'): d.text(xy, t, font=ImageFont.truetype(f, s), fill=c, anchor=anchor)
def karton(cols=6, rows=5, w=340, h=272):
    """30 Kartonfronten (0,42 x 0,335 m) mit Klebestreifen und Etikett samt Nummer"""
    R_ = np.random.default_rng(12); toene = ['#a67c52', '#9e744b', '#ad865b', '#966d47', '#a47b55']; A = np.zeros((rows * h, cols * w, 3)); HH = np.full((rows * h, cols * w), .5)
    for i in range(rows * cols):
        P = pappe((h * 2, w * 2), i * 7 + 1, toene[i % 5]) * R_.uniform(.93, 1.06); im = Image.fromarray((np.clip(P, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA'); W, H = w * 2, h * 2
        d.rectangle((W / 2 - 34, 0, W / 2 + 34, 120 + R_.integers(-10, 14)), fill=(132, 88, 46, 150)); d.line((W / 2 - 34, 0, W / 2 - 34, 118), fill=(225, 190, 140, 70), width=2)
        lx, ly = 52 + R_.integers(-10, 12), 210 + R_.integers(-12, 14); lw, lh = 330, 188; d.rectangle((lx + 4, ly + 5, lx + lw + 4, ly + lh + 5), fill=(60, 36, 16, 70)); d.rectangle((lx, ly, lx + lw, ly + lh), fill=(236, 233, 222, 255)); nr = int(R_.integers(120, 18354)); s = f'{nr:05d}'; s = s[:2] + ' ' + s[2:]
        schrift(d, (lx + 18, ly + 14), 'KARTON NR.', BC, 34, (60, 60, 64, 255)); schrift(d, (lx + 16, ly + 50), s, IT8, 80, (24, 25, 30, 255)); d.line((lx + 16, ly + 146, lx + lw - 16, ly + 146), fill=(90, 90, 96, 255), width=3); schrift(d, (lx + 18, ly + 152), ('100 DM', '50 DM', '20 DM', '10 DM')[int(R_.integers(0, 4))], BC, 32, (150, 40, 36, 255)); schrift(d, (lx + lw - 18, ly + 152), 'Ersatz', BC, 32, (60, 60, 64, 255), 'ra')
        if i % 3 == 0:           # Stempel
            st = Image.new('RGBA', (260, 110), (0, 0, 0, 0)); e = ImageDraw.Draw(st); e.rounded_rectangle((6, 6, 254, 104), 14, outline=(150, 34, 30, 150), width=7); schrift(e, (130, 56), 'GEPRÜFT', BC, 62, (150, 34, 30, 150), 'mm'); st = st.rotate(R_.uniform(-9, 9), expand=True, resample=Image.BICUBIC); im.paste(st, (W - 300, 250), st)
        else:                    # Pfeile „oben“
            for q in (0, 1): x0 = W - 210 + q * 84; d.polygon([(x0, 262), (x0 + 30, 220), (x0 + 60, 262), (x0 + 40, 262), (x0 + 40, 330), (x0 + 20, 330), (x0 + 20, 262)], fill=(58, 34, 18, 190))
            d.rectangle((W - 214, 342, W - 62, 350), fill=(58, 34, 18, 190))
        a = np.asarray(im.resize((w, h), Image.LANCZOS), float)[..., :3] / 255; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); a = a * (1 - .22 * np.exp(-e / 3.5))[..., None]; r, c = divmod(i, cols); A[r * h:(r + 1) * h, c * w:(c + 1) * w] = a
    weg('karton_c', A)

def guilloche(d, W, H, k):
    """feine Linienmuster (frei gestaltet)"""
    X = np.linspace(0, W, 700)
    for j in range(34): u = j / 33; y = H * (.06 + .88 * u) + H * .030 * np.sin(X / W * TAU * 5 + u * 9) + H * .018 * np.sin(X / W * TAU * 13 - u * 17); d.line(list(zip(X, y)), fill=(10, 78, 86, 150), width=k)
    for j in range(22): u = j / 21; y = H * (.10 + .80 * u) + H * .055 * np.sin(X / W * TAU * 3 - u * 7 + 1.); d.line(list(zip(X, y)), fill=(112, 62, 26, 130), width=k)
def rosette(d, cx, cy, R0, k, c1, c2):
    T = np.linspace(0, TAU, 2600)
    for j, (a, b, m, c) in enumerate(((.74, .24, 12, c1), (.74, .24, 12, c1), (.56, .20, 9, c2), (.56, .20, 9, c2), (.36, .14, 16, c1), (.20, .08, 7, c2))):
        for q in range(5): r = R0 * (a + b * np.sin(m * T + q * TAU / 5 / 1. + j * 1.6)); d.line(list(zip(cx + r * np.cos(T), cy + r * np.sin(T))), fill=c, width=k)
    for r in (1.0, 1.035, .985): d.ellipse((cx - R0 * r, cy - R0 * r, cx + R0 * r, cy + R0 * r), outline=c1, width=k + 1)
def schein(W=2560, H=1280):
    """frei gestalteter Schein „100“ (kein Nachbau): blaugrün und braun, Linienmuster, Rosette, Zahl"""
    y, x = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]; g = np.exp(-((x - .5) / .34) ** 2)[..., None]; g = g * (.55 + .45 * np.exp(-((y - .5) / .42) ** 2)[..., None]); F = hexf('#86b3ab') * (1 - g) + hexf('#d9b987') * g; F = F * (1 + .012 * rau((H, W), 2, 3))[..., None]; im = Image.fromarray((np.clip(F, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); guilloche(d, W, H, 4); im = Image.alpha_composite(im, lay)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.ellipse((W * .775 - H * .325, H * .145, W * .775 + H * .325, H * .795), fill=(222, 206, 172, 150)); rosette(d, W * .775, H * .47, H * .325, 4, (10, 78, 86, 245), (122, 66, 26, 240)); d.ellipse((W * .775 - H * .155, H * .315, W * .775 + H * .155, H * .625), fill=(239, 231, 210, 235), outline=(20, 96, 104, 255), width=6); im = Image.alpha_composite(im, lay); d = ImageDraw.Draw(im)
    dk, br = (13, 74, 84, 255), (112, 64, 30, 255); schrift(d, (W * .775, H * .472), '100', IT8, int(H * .160), br, 'mm')
    m = 46; d.rounded_rectangle((m, m, W - m, H - m), 26, outline=dk, width=10); d.rounded_rectangle((m + 24, m + 24, W - m - 24, H - m - 24), 16, outline=br, width=4)
    schrift(d, (W * .058, H * .118), '100', IT8, int(H * .40), dk, 'la'); schrift(d, (W * .062, H * .575), 'DEUTSCHE MARK', IT8, int(H * .088), dk, 'la'); schrift(d, (W * .064, H * .705), 'HUNDERT', IT6, int(H * .072), br, 'la'); schrift(d, (W * .064, H * .820), 'E 0183546 K', BC, int(H * .075), (150, 34, 30, 255), 'la'); schrift(d, (W * .940, H * .905), '100', IT8, int(H * .095), dk, 'rs')
    im.convert('RGB').resize((1280, 640), Image.LANCZOS).save(f'{Z}/schein_c.png'); print('schein')
    b = Image.new('RGB', (512, 256), (232, 222, 198)); d = ImageDraw.Draw(b); d.rectangle((0, 0, 512, 22), fill=(134, 82, 42)); d.rectangle((0, 234, 512, 256), fill=(134, 82, 42)); schrift(d, (256, 96), '100 × 100', IT8, 82, (60, 44, 30), 'mm'); schrift(d, (256, 178), 'DEUTSCHE MARK', IT6, 44, (60, 44, 30), 'mm'); b.save(f'{Z}/banderole_c.png')
    n = np.random.default_rng(3); s = np.repeat(.80 + .10 * n.normal(size=(256, 1)), 128, 1) + .02 * n.normal(size=(256, 128)); weg('stapel_c', np.clip(s, .45, 1)[..., None] * hexf('#e4e3d2'))

def fenster(W=1500, H=1050):
    """Blick in ein warmes Wohnzimmer hinter Gardinen (dreiteiliges Fenster), leicht unscharf"""
    y, x = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]; g = np.exp(-(((x - .5) / .30) ** 2 + ((y - .30) / .34) ** 2)); F = hexf('#7a4a22') * .55 + g[..., None] * (hexf('#ffd58e') * .85); im = Image.fromarray((np.clip(F, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle((W * .10, H * .30, W * .19, H * .86), fill=(70, 40, 20, 230)); [d.rectangle((W * .105, H * (.33 + .10 * i), W * .185, H * (.335 + .10 * i)), fill=(150, 96, 50, 255)) for i in range(6)]; R_ = np.random.default_rng(2)
    for i in range(5):
        q = W * .108
        while q < W * .180: b = R_.uniform(8, 17); d.rectangle((q, H * (.428 + .10 * i) - R_.uniform(50, 78), q + b, H * (.428 + .10 * i)), fill=tuple(int(v) for v in R_.uniform(60, 190, 3)) + (255,)); q += b + 2
    d.rectangle((W * .74, H * .34, W * .90, H * .52), fill=(90, 54, 30, 255)); d.rectangle((W * .75, H * .355, W * .89, H * .505), fill=(196, 150, 92, 255)); d.ellipse((W * .455, H * .165, W * .545, H * .255), fill=(255, 238, 196, 255)); d.line((W * .5, 0, W * .5, H * .17), fill=(70, 42, 24, 255), width=5); d.rounded_rectangle((W * .28, H * .70, W * .70, H * .98), 40, fill=(96, 52, 34, 255)); d.rounded_rectangle((W * .30, H * .62, W * .68, H * .80), 34, fill=(112, 62, 40, 255))
    F = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), float) / 255; f = .5 + .5 * np.sin(x * TAU * 34 + 1.6 * np.sin(x * TAU * 3.3) + .5 * np.sin(y * 2.2)); net = .42 + .20 * f; net = net * (y < .985); F = F * (1 - net[..., None] * .62) + net[..., None] * .62 * hexf('#ffe9c2') * (.55 + .62 * g[..., None]) * (.72 + .28 * f[..., None])
    for q in (0, 1):
        u = x if q == 0 else 1 - x; br = .135 + .020 * np.sin(y * 3.0); m = 1 - glatt(u, br - .004, br + .004); fa = .5 + .5 * np.sin(u * TAU * 46 + .9 * np.sin(u * 60)); col = hexf('#c98a35') * (.34 + .62 * fa[..., None]) * (.62 + .45 * g[..., None] + .15); F = F * (1 - m[..., None]) + col * m[..., None]
    m = y < .05; F[m] = hexf('#8a5a2a') * .8; weg('fenster_c', F)
    # kleines Fenster (dunkel, weiße Scheibengardine)
    y, x = np.mgrid[0:700, 0:500] / np.array([700, 500])[:, None, None]; f = .5 + .5 * np.sin(x * TAU * 17 + 1.2 * np.sin(x * 14)); F = hexf('#20283a')[None, None] * np.ones((700, 500, 1)); c = (y > .02) * (np.abs(x - .5) > .5 * np.clip(.10 + .5 * glatt(y, .0, .85) * 0 + .16 * np.sin(y * 1.6), 0, 1)); F = np.where(c[..., None], hexf('#8f95a8') * (.42 + .42 * f[..., None]), F); weg('fenster2_c', F)

def schild(W=512, H=512):
    im = Image.new('RGB', (W, H), '#1d3f7a'); d = ImageDraw.Draw(im); d.rounded_rectangle((16, 16, W - 16, H - 16), 40, outline='#eef1f4', width=16); schrift(d, (W / 2, H / 2 + 6), '14', IT8, 300, '#f2f4f6', 'mm'); im.save(f'{Z}/hausnr_c.png')
    A = Image.new('RGB', (1024, 512), '#ffffff'); d = ImageDraw.Draw(A)
    for i in range(8): q, r = i % 4 * 256, i // 4 * 256; d.rectangle((q, r, q + 255, r + 255), fill='#e9ebe6'); d.rounded_rectangle((q + 12, r + 12, q + 243, r + 243), 18, outline='#23272b', width=9); schrift(d, (q + 128, r + 134), str(i + 1), IT8, 180, '#23272b', 'mm')
    A.save(f'{Z}/feld_c.png'); print('schilder')
def etikett(W=760, H=430):
    im = Image.new('RGB', (W, H), (238, 235, 224)); d = ImageDraw.Draw(im); d.rectangle((8, 8, W - 9, H - 9), outline=(60, 60, 64), width=5); schrift(d, (36, 28), 'KARTON NR.', BC, 74, (60, 60, 64), 'la'); schrift(d, (32, 100), '18 354', IT8, 196, (24, 25, 30), 'la'); d.line((32, 324, W - 32, 324), fill=(90, 90, 96), width=6); schrift(d, (36, 336), '100 DM', BC, 68, (150, 40, 36), 'la'); schrift(d, (W - 36, 336), 'Ersatz', BC, 68, (60, 60, 64), 'ra'); im.save(f'{Z}/etikett_c.png'); print('etikett')
if __name__ == '__main__':
    A = dict(pflaster=pflaster, schiefer=schiefer, beton=beton, boden=boden, putz=putz, karton=karton, schein=schein, fenster=fenster, schild=schild, etikett=etikett); [A[k]() for k in (sys.argv[1:] or A)]
