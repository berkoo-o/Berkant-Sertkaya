# Lack des Kampfjets: zwei Bilder für den Atlas aus jet.py (4096 Pixel = 19,8 m).
#   jet_lack.png (4096): Rot = Abstand zur nächsten Fuge (0 = in der Fuge, 255 = ab 9 Pixel), Grün = Nieten, Beschriftung, Trittlinien, Blau = Schmutz und Laufspuren
#   jet_ton.png  (2048): Rot = Helligkeit je Blech (128 = neutral), Grün = oben dunkler Lack, Blau = Radom, Blendschutz, Kappen
import math, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label, zoom
from scipy.signal import lfilter
import jet as J
PX, SK = J.PX, J.SK
D = None; NIET = []; rng = np.random.default_rng(11)
def strecke(p, q, hw):
    """kürzeste Entfernung zur Strecke p–q (Pixel) in einem Fenster eintragen"""
    x0, x1 = sorted((p[0], q[0])); y0, y1 = sorted((p[1], q[1])); a, b, c, d = max(0, int(y0 - 12)), min(PX, int(y1 + 13)), max(0, int(x0 - 12)), min(PX, int(x1 + 13))
    if a >= b or c >= d: return
    Y, X = np.mgrid[a:b, c:d].astype(np.float32); X += .5; Y += .5; dx, dy = q[0] - p[0], q[1] - p[1]; L = dx * dx + dy * dy; t = np.clip(((X - p[0]) * dx + (Y - p[1]) * dy) / L, 0, 1) if L > 0 else 0; e = np.hypot(X - p[0] - t * dx, Y - p[1] - t * dy) - hw; W = D[a:b, c:d]; np.minimum(W, e, out=W)
def linie(reg, P, hw=.0022, niet=0., zu=False):
    """P = [(y, quer), …] in Metern; niet = Abstand der Nieten zur Fuge in m (0 = keine)"""
    P = list(P) + ([P[0]] if zu else []); Q = [J.atlas(reg, y, b) for y, b in P]
    for p, q in zip(Q, Q[1:]):
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) // 260)); W = [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n + 1)]
        for a, b in zip(W, W[1:]): strecke(a, b, hw * SK)
        if niet:
            L = math.hypot(q[0] - p[0], q[1] - p[1]); k = int(L / (.048 * SK)); nx, ny = -(q[1] - p[1]) / max(L, 1e-6), (q[0] - p[0]) / max(L, 1e-6)
            for i in range(k):
                t = (i + .5) / k
                for s in ((-1, 1) if niet > 0 else (1,)): NIET.append((p[0] + (q[0] - p[0]) * t + nx * s * abs(niet) * SK, p[1] + (q[1] - p[1]) * t + ny * s * abs(niet) * SK, .85))
def klappe(reg, y0, y1, b0, b1, r=.04, hw=.0032, niet=True, schloss=0):
    """Wartungsklappe mit runden Ecken; schloss = Zahl der Verschlüsse an der Längsseite"""
    r = min(r, (y1 - y0) / 2, abs(b1 - b0) / 2); P = []
    for cy, cb, a0 in ((y1 - r, b1 - r, 0), (y0 + r, b1 - r, 90), (y0 + r, b0 + r, 180), (y1 - r, b0 + r, 270)): P += [(cy + r * math.cos(math.radians(a0 + 90 * i / 4)), cb + r * math.sin(math.radians(a0 + 90 * i / 4))) for i in range(5)]
    linie(reg, P, hw, 0, True)
    if niet:
        i = .013; Q = [(y0 + i, b0 + i), (y1 - i, b0 + i), (y1 - i, b1 - i), (y0 + i, b1 - i), (y0 + i, b0 + i)]
        for (a, b), (c, d) in zip(Q, Q[1:]):
            n = max(2, round(math.hypot(c - a, d - b) / .05))
            for k in range(n): u, v = J.atlas(reg, a + (c - a) * k / n, b + (d - b) * k / n); NIET.append((u, v, 1.))
    for k in range(schloss): y = y0 + (y1 - y0) * (k + .5) / schloss; linie(reg, [(y - .03, b0 + .035), (y + .03, b0 + .035)], .006); linie(reg, [(y - .03, b1 - .035), (y + .03, b1 - .035)], .006)
def oval(reg, y, b, ry, rb, n=22): linie(reg, [(y + ry * math.cos(i * J.TAU / n), b + rb * math.sin(i * J.TAU / n)) for i in range(n)], .0030, 0, True); [NIET.append((*J.atlas(reg, y + (ry - .014) * math.cos(i * J.TAU / 20), b + (rb - .014) * math.sin(i * J.TAU / 20)), 1.)) for i in range(20)]
def lamellen(reg, y0, y1, b0, b1, n, hw=.006):
    for i in range(n): y = y0 + (y1 - y0) * (i + .5) / n; linie(reg, [(y, b0), (y, b1)], hw)
    klappe(reg, y0 - .03, y1 + .03, b0 - .03, b1 + .03, .02)
def glatt(n, seed, fein=PX):
    r = np.random.default_rng(seed); a = zoom(r.random((n + 3, n + 3)).astype(np.float32), fein / n, order=1)[:fein, :fein]; return a
def malen():
    global D; D = np.full((PX, PX), 60, np.float32); FL, HOL, FIN = J.FL, J.HOL, J.FIN; w = lambda T, x, c: (T['vk'](x) + c * (T['hk'](x) - T['vk'](x)), x)
    # ---------- Spanten: laufen durch alle Ansichten ----------
    for y in (-7.62, -6.98, -3.2, -2.3, -1.2, -.1, 1.0, 2.1, 3.2, 4.3, 5.4, 6.4, 7.2):
        n = .016; linie('S', [(y, -.98), (y, 1.15)], .0022, n); b = 1.02 if y < -4.6 else 1.9
        linie('B', [(y, 0 if y > -6.2 or y < -7 else .33), (y, b)], .0022, n)
        if y > -3.3 or y < -7: linie('T', [(y, 0), (y, b if y > -1.3 or y < -7 else .9)], .0022, n)
    for r in 'TBS': linie(r, [(-8.42, -.98 if r == 'S' else 0), (-8.42, 1.1)], .0042, .02)
    # ---------- Oberseite Rumpf ----------
    linie('T', [(-3.2, .47), (-1.2, .47), (2.1, .44), (4.3, .36), (6.4, .22)], .0022, .016); linie('T', [(-1.2, .98), (2.1, 1.0), (4.3, .92), (7.2, .78)], .0022, .016); linie('T', [(-1.2, 1.55), (3.2, 1.55), (5.4, 1.42)], .0022, .016); linie('T', [(-8.42, .16), (-7.05, .27)], .0022); linie('T', [(-1.0, 1.88), (4.9, 1.88)], .0034, .018)
    klappe('T', 0.10, 1.55, -.3, .27, .05, .0045, True); lamellen('T', -2.75, -2.45, .14, .36, 7); lamellen('T', 2.35, 2.75, .56, .86, 8); klappe('T', -2.2, -1.5, .52, .80, schloss=3); klappe('T', -.95, -.25, .54, .92, schloss=3); klappe('T', 1.15, 1.95, 1.08, 1.45, schloss=3); klappe('T', .05, .85, 1.08, 1.46, schloss=2); klappe('T', 3.35, 4.15, .50, .84, schloss=3); klappe('T', 3.4, 4.2, 1.05, 1.40, schloss=3); klappe('T', 4.45, 5.25, .48, .80, schloss=3); klappe('T', 5.55, 6.25, .35, .95, .06, schloss=3); klappe('T', 6.5, 7.1, .30, 1.05, .06, schloss=2); lamellen('T', 4.6, 4.9, 1.05, 1.25, 6); klappe('T', -1.95, -1.55, .10, .30)
    # Wurzelvorflügel
    linie('T', [(-4.2, .80), (-2.6, 1.22), (-1.2, 1.70)], .0022, .014); linie('B', [(-4.2, .80), (-2.6, 1.22), (-1.2, 1.70)], .0022, .014); linie('T', [(-3.3, .60), (-3.3, 1.1)]); linie('T', [(-2.3, .9), (-2.3, 1.42)], .0022, .014); klappe('T', -2.05, -1.45, .98, 1.35, schloss=2)
    # ---------- Unterseite Rumpf ----------
    linie('B', [(-6.98, 0), (-4.18, 0)], .0045); klappe('B', -6.0, -4.22, -.3, .32, .05, .0050, True); [linie('B', [(y - .06, .30), (y + .06, .30)], .008) for y in (-5.75, -5.1, -4.45)]; linie('B', [(-8.42, .18), (-6.98, .27)]); klappe('B', -7.45, -7.1, -.2, .17); klappe('B', -4.05, -3.35, .06, .50, schloss=3); klappe('B', -3.05, -2.45, .06, .56, schloss=3); klappe('B', -2.15, -1.35, .08, .60, .06, schloss=3)
    linie('B', [(-1.2, .30), (7.2, .22)], .0026, .018); linie('B', [(-1.2, .92), (3.2, .80)], .0026, .018); linie('B', [(-2.9, 1.5), (.3, 1.45)], .0022, .016)
    klappe('B', .42, 2.02, 1.02, 1.84, .05, .0052, True); linie('B', [(.42, 1.44), (2.02, 1.44)], .0045); [linie('B', [(y - .07, x), (y + .07, x)], .008) for y in (.7, 1.2, 1.75) for x in (1.04, 1.82)]
    for y0, y1 in ((3.32, 4.2), (4.42, 5.3), (5.52, 6.32), (6.5, 7.12)): klappe('B', y0, y1, .30, 1.28, .06, .0040, True, 4)
    klappe('B', -.95, -.25, 1.06, 1.38, schloss=2); klappe('B', -.95, -.25, 1.52, 1.84, schloss=2); klappe('B', -1.05, -.2, .38, .84, schloss=3); klappe('B', .1, .9, .36, .82, schloss=3); klappe('B', 1.1, 2.0, .34, .78, schloss=3); klappe('B', 2.25, 3.05, .40, .74, schloss=3); klappe('B', 2.3, 3.0, .95, 1.55, .06, schloss=3); lamellen('B', -.05, .25, .08, .22, 6); lamellen('B', 3.0, 3.12, 1.05, 1.45, 2, .010); lamellen('B', -2.75, -2.45, 1.34, 1.70, 6); [linie('B', [(y, .10), (y + .10, .10)], .012) for y in (1.35, 2.6, 4.8)]; [oval('B', y, .12, .07, .07) for y in (.75, 3.75, 5.9)]
    # ---------- Seiten ----------
    linie('S', [(-8.42, -.12), (-3.2, -.10)], .0022, .016); linie('S', [(-8.42, .16), (-6.98, .27)], .0022); linie('S', [(-3.05, -.24), (7.2, -.06)], .0022, .016); linie('S', [(-3.4, .24), (-1.2, .24)], .0022, .014); klappe('S', -7.52, -7.06, -.45, -.18, schloss=2); klappe('S', -6.88, -5.95, -.56, -.17, .05, schloss=4); klappe('S', -5.85, -4.95, -.56, -.17, .05, schloss=4); klappe('S', -4.85, -3.95, -.56, -.17, .05, schloss=4); klappe('S', -6.75, -6.2, -.05, .20, .04, schloss=2); klappe('S', -5.35, -5.0, -.03, .22); klappe('S', -4.4, -3.6, -.03, .24, .05, schloss=3)
    klappe('S', -2.15, -1.35, -.58, -.32, schloss=3); klappe('S', -2.15, -1.45, -.14, .16, schloss=3); klappe('S', -1.0, -.25, -.62, -.34, schloss=3); klappe('S', .15, .9, -.60, -.30, .04, schloss=3); klappe('S', 1.2, 2.0, -.50, -.22, schloss=3); klappe('S', 2.3, 3.1, -.52, -.18, .05, schloss=3); klappe('S', 3.4, 4.2, -.46, -.14, .05, schloss=3); klappe('S', 4.5, 5.3, -.42, -.14, .05, schloss=3); klappe('S', 5.6, 6.3, -.42, -.12, .05, schloss=3); lamellen('S', 6.55, 6.85, -.30, -.12, 5); klappe('S', -2.9, -2.4, -.62, -.34)
    # ---------- Flügel ----------
    for r in 'TB':
        linie(r, [w(FL, x, .13) for x in (1.95, 6.2)], .0036, 0); linie(r, [w(FL, x, .20) for x in (2.0, 6.2)], .0022, .014); linie(r, [w(FL, x, .38) for x in (2.0, 6.2)], .0022, .014); linie(r, [w(FL, x, .57) for x in (2.0, 6.2)], .0022, .014); linie(r, [w(FL, x, .70) for x in (2.0, 6.2)], .0022, -.014); linie(r, [w(FL, x, .757) for x in (1.95, 6.24)], .0020, -.016); linie(r, [(2.95, 6.215), (5.4, 6.215)], .003, .014)
        for x, a, b in ((2.55, .20, .70), (3.05, .0, .13), (3.3, .20, .757), (3.83, .57, 1.), (4.05, .13, .57), (4.45, .0, .13), (4.8, .20, .757), (5.45, .20, .57), (5.7, .57, 1.), (5.6, .0, .13), (2.09, .57, 1.)): linie(r, [w(FL, x, a), w(FL, x, b)], .0022, .013 if b < 1 else 0)
    for x, c in ((2.28, .29), (2.92, .29), (3.65, .29), (4.42, .29), (5.12, .29), (2.28, .475), (2.92, .475), (3.65, .475), (4.42, .475), (5.12, .475), (2.92, .635), (4.42, .635)): oval('B', *w(FL, x, c), .15 if x < 5 else .11, .085)
    for x, c in ((2.28, .47), (3.65, .47), (5.12, .47)): y = w(FL, x, c)[0]; klappe('T', y - .20, y + .20, x - .11, x + .11, schloss=1)
    for x in (2.62, 3.42, 4.35, 5.25): y = w(FL, x, .765)[0]; klappe('B', y - .70, y - .12, x - .10, x + .10, .03); klappe('T', y - .28, y - .08, x - .07, x + .07, .02)
    klappe('T', *[w(FL, 5.9, .62)[0] + d for d in (-.12, .12)], 5.82, 6.02)
    # ---------- Höhenleitwerk ----------
    for r in 'TB':
        for c in (.10, .36, .72): linie(r, [w(HOL, x, c) for x in (1.75, 4.24)], .0024, .014)
        for x, a, b in ((2.25, .10, .72), (2.9, .10, .72), (3.5, .10, .72), (3.95, 0, 1)): linie(r, [w(HOL, x, a), w(HOL, x, b)], .0022, .013)
        klappe(r, 7.45, 8.0, 1.84, 2.14, .06, schloss=2)
    # ---------- Seitenleitwerk (quer = Höhe + 0,32) ----------
    f = lambda h, c: (FIN['vk'](h) + c * (FIN['hk'](h) - FIN['vk'](h)), h + .32)
    for r in ('FO', 'FI'):
        for c in (.09, .34): linie(r, [f(0, c), f(2.62, c)], .0026, .014)
        linie(r, [f(0, .56), f(2.62, .56)], .0022, .014); linie(r, [f(0, .682), f(2.62, .682)], .002, -.016)
        for h, a, b in ((.36, .09, .68), (.88, .09, .68), (1.42, .09, .68), (1.95, .09, .68), (2.42, 0, 1.)): linie(r, [f(h, a), f(h, b)], .0024, .013)
        klappe(r, 6.1, 6.6, .50, .72); klappe(r, 7.0, 7.45, .95, 1.17, schloss=1)
    # ---------- Tank und Pylon ----------
    for y in (-.4, .7, 2.7, 4.0): linie('TA', [(y, -.02), (y, .90)], .0040, .016)
    linie('TA', [(-.9, .42), (4.6, .42)], .0022, .012); klappe('TA', 1.0, 1.25, .02, .16); klappe('TA', 1.9, 2.3, .55, .76); klappe('PY', .6, 1.3, -.16, .02, schloss=1); klappe('PY', 1.6, 2.3, -.16, .02, schloss=1); linie('PY', [(.2, -.20), (3.2, -.20)], .0024, .012); linie('PY', [(2.55, -.35), (2.65, .35)], .0024)
    # ---------- Nieten, Beschriftung, Trittlinien ----------
    G = np.zeros((PX, PX), np.float32); N = np.array(NIET); N = N[(N[:, 0] > 4) & (N[:, 0] < PX - 5) & (N[:, 1] > 4) & (N[:, 1] < PX - 5)]; ix, iy = np.floor(N[:, 0]).astype(int), np.floor(N[:, 1]).astype(int)
    for dy in range(-2, 3):
        for dx in range(-2, 3): d2 = (ix + dx + .5 - N[:, 0]) ** 2 + (iy + dy + .5 - N[:, 1]) ** 2; np.maximum.at(G, (iy + dy, ix + dx), (N[:, 2] * np.exp(-d2 / (2 * .72 ** 2))).astype(np.float32))
    def schild(reg, y, b, zeilen, h=.022, br=.22, st=.75):      # Wartungshinweise: Zeilen aus kurzen Strichen, bewusst nicht lesbar
        for z in range(zeilen):
            x = 0.
            while x < br * (1 if z < zeilen - 1 else .6): l = rng.uniform(.012, .045); u, v = J.atlas(reg, y + x, b - z * h * 1.7); a, c = int(u), int(v); G[c:c + max(2, int(h * SK * .75)), a:a + max(2, int(l * SK))] = np.maximum(G[c:c + max(2, int(h * SK * .75)), a:a + max(2, int(l * SK))], st * rng.uniform(.7, 1)); x += l + .012
    for reg, y, b in (('S', -6.6, .16), ('S', -5.7, -.08), ('S', -4.3, -.20), ('S', -1.95, -.10), ('S', -.85, -.30), ('S', 1.35, -.18), ('S', 2.5, -.12), ('S', 3.6, -.10), ('S', 4.7, -.08), ('S', 5.75, -.20), ('T', -1.95, .46), ('T', 1.35, .62), ('T', 3.6, .95), ('T', .3, 1.5), ('B', -5.6, .42), ('B', .6, .90), ('B', 3.6, 1.36), ('B', 4.7, 1.36), ('B', -3.9, .58), ('B', 2.5, .88), ('FO', 6.25, .46), ('TA', .3, .3), ('TA', 2.2, .5), ('PY', .8, .1), ('B', 3.1, 2.75), ('B', 3.4, 4.6), ('T', 3.0, 3.6), ('T', 3.6, 4.9)): schild(reg, y, b, int(rng.integers(2, 4)))
    def gestrichelt(reg, P, hw=.010, an=.16, aus=.07, st=.55):
        for (a, b), (c, d) in zip(P, P[1:]):
            L = math.hypot(c - a, d - b); s = 0.
            while s < L:
                e = min(L, s + an)
                for q in np.arange(s, e, .5 / SK): u, v = J.atlas(reg, a + (c - a) * q / L, b + (d - b) * q / L); r = max(1, round(hw * SK)); G[int(v) - r // 2:int(v) - r // 2 + r, int(u):int(u) + 1] = st
                s = e + aus
    gestrichelt('T', [(.2, 2.35), w(FL, 2.35, .66), w(FL, 3.7, .66)]); gestrichelt('T', [(-2.2, .56), (4.2, .56)])
    # ---------- Schmutz: Ränder der Fugen und Fahnen nach hinten ----------
    L = np.clip(1.3 - D / 1.6, 0, 1); q = np.repeat(rng.random((PX, 1)).astype(np.float32), 1, 1) ** 3; q2 = np.repeat(rng.random((PX // 3 + 1, 1)).astype(np.float32), 3, 0)[:PX] ** 2; flecke = glatt(26, 3) * .6 + glatt(110, 4) * .4; M = L * (q * .8 + q2 * .7) * np.clip((flecke - .36) * 2.8, 0, 1)
    S1 = lfilter([1.], [1., -math.exp(-1 / 95.)], M, axis=1).astype(np.float32) * .055; S2 = lfilter([1.], [1., -math.exp(-1 / 28.)], G * (flecke > .5), axis=1).astype(np.float32) * .035; B1 = gaussian_filter(L, 4.5) * .75 + gaussian_filter(L, 14) * .7; S1 = gaussian_filter(S1, (.8, 2)); BL = np.clip(B1 * np.clip((flecke - .28) * 2.2, 0, 1.) + S1 + S2, 0, 1)
    z, _, y0 = J.REG['B']; u = np.arange(PX) / SK + y0; oel = np.exp(-((u - 5.6) / 1.9) ** 2) * .45; Z = slice(z, z + int(1.5 * SK)); fl2 = np.repeat(np.repeat(rng.random((PX // 5 + 1, 24)).astype(np.float32), 5, 0)[:PX], PX // 24 + 1, 1)[:, :PX]; fl2 = gaussian_filter(fl2, (2.2, 90)); BL[Z] = np.clip(BL[Z] + oel[None] * np.clip((fl2[Z] - .42) * 4, 0, 1) * .6, 0, 1)
    Image.fromarray(np.stack([np.clip(D / 9, 0, 1) * 255, np.clip(G, 0, 1) * 255, BL * 255], 2).astype(np.uint8)).save(os.path.join(J.AUS, 'jet_lack.png'), compress_level=9)
    # ---------- Farbton ----------
    H = PX // 2; Dh = np.minimum(np.minimum(D[::2, ::2], D[1::2, ::2]), np.minimum(D[::2, 1::2], D[1::2, 1::2])); lb, n = label(Dh > 1.2); ton = rng.normal(0, 1, n + 1).astype(np.float32); gr = np.bincount(lb.ravel()); ton[gr > 60000] *= .3; ton[0] = 0; T = np.clip(ton, -1.7, 1.7)[lb]; T = gaussian_filter(T, .8) * .30; wo = glatt(7, 21, H) * .5 + glatt(19, 22, H) * .3 + glatt(60, 23, H) * .2; T += (wo - .5) * 1.1 + (glatt(500, 24, H) - .5) * .10
    v, u = np.mgrid[0:H, 0:H].astype(np.float32) * 2; y = lambda r: u / SK + J.REG[r][2]; b = lambda r: (v - J.REG[r][0]) / SK + J.REG[r][1]; zeile = lambda a, e: slice(a // 2, e // 2); K = np.zeros((H, H), np.float32); R = np.zeros((H, H), np.float32); w1 = (glatt(12, 31, H) - .5) * 1.0; ss = lambda a, e, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (e - a), 0, 1))
    t = zeile(0, 1366); K[t] = 1; bT, yT = b('T')[t], y('T')[t]; K[t] *= 1 - .75 * ss(.35, .55, np.abs(bT - 4.2 - .5 * np.sin(yT * 1.1)) * 0 + ss(3.9, 4.5, bT + w1[t] * .8)) * ss(3.6, 4.4, bT + w1[t] * .8) * 0
    t = zeile(2732, 3200); K[t] = ss(-.02, .30, b('S')[t] + w1[t] * .30 + .10 * np.clip(-(y('S')[t] + 5) / 4, 0, 1)); t = zeile(3200, 4096); K[t] = .55; tq = (y('TA')[t] > -1.2) & (b('TA')[t] < .95) & (y('TA')[t] < 5.2); K[t] = np.where(tq, ss(.42, .30, b('TA')[t]) if False else .15, K[t])
    for r, a, e in (('T', 0, 1366), ('B', 1366, 2732), ('S', 2732, 3200)): t = zeile(a, e); R[t] = np.maximum(R[t], 1 - ss(-8.425, -8.415, y(r)[t]))
    t = zeile(0, 1366); bl = (b('T')[t] < .10 + .15 * np.clip((y('T')[t] + 8.42) / 1.5, 0, 1)) & (y('T')[t] > -8.42) & (y('T')[t] < -6.4); R[t] = np.maximum(R[t], gaussian_filter(bl.astype(np.float32), .7) * 1.0); t = zeile(3200, 4096)
    for r in ('FO', 'FI'): m = (b(r)[t] > 2.74) & (y(r)[t] > 4.7) & (y(r)[t] < 8.95); R[t] = np.maximum(R[t], gaussian_filter(m.astype(np.float32), .6) * .55)
    Image.fromarray(np.stack([np.clip(.5 + T * .28, 0, 1) * 255, K * 255, np.clip(R, 0, 1) * 255], 2).astype(np.uint8)).save(os.path.join(J.AUS, 'jet_ton.png'), compress_level=9); print('Lack fertig, Nieten', len(N), 'Bleche', n, round(J.time.time() - J.t0, 1), 's')
if __name__ == '__main__': malen()
