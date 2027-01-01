# Bilder fuer Szene D: 24 selbst gezeichnete Archivbilder auf 35-mm-Film (d_film.png), Nummernschilder der Faesser (d_zahlen.png, d_schild.png)
# Aufruf: venv/bin/python d_bilder.py [bogen]      – einmal rechnen, die PNG-Dateien laedt D.py
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from scipy.ndimage import gaussian_filter
FS = '/usr/share/fonts/truetype/'; SERIF, SERIFB, SERIFI = FS + 'crosextra/Caladea-Regular.ttf', FS + 'crosextra/Caladea-Bold.ttf', FS + 'crosextra/Caladea-Italic.ttf'; FREE = FS + 'freefont/FreeSerif.ttf'; MONO = FS + 'liberation/LiberationMono-Regular.ttf'
K = 52; W, H = 18 * K, 24 * K; TAU = 2 * math.pi
PMM = 26; N_BILD = 24; TEIL = 19.0                       # Pixel je mm auf dem Film, Zahl der Bilder, Bildabstand in mm (vier Loecher)
_f = {}
def F(p, s): s = round(s * K); return _f.setdefault((p, s), ImageFont.truetype(p, s))
def frak(t): return _uml(t, _frak)
def _frak(t, fett=True): A, a = (0x1D56C, 0x1D586) if fett else (0x1D504, 0x1D51E); S = {'C': 0x212D, 'H': 0x210C, 'I': 0x2111, 'R': 0x211C, 'Z': 0x2128}; return ''.join(chr(A + ord(c) - 65) if 'A' <= c <= 'Z' and (fett or c not in S) else chr(S[c]) if c in S and not fett else chr(a + ord(c) - 97) if 'a' <= c <= 'z' else c for c in t)
UML = {'\ue000': '', }
def _uml(t, um):
    """ä, ö, ü in Schriften ohne Umlaute: Platzhalter merken, Punkte zeichnet Blatt.te"""
    r = ''
    for c in t:
        if c in 'äöüÄÖÜ': b = um({'ä': 'a', 'ö': 'o', 'ü': 'u', 'Ä': 'A', 'Ö': 'O', 'Ü': 'U'}[c]); k = chr(0xE000 + ord(b) % 0x1000); UML[k] = b; c.isupper() and GROSS.add(k); r += k
        else: r += um(c)
    return r
GROSS = set()
def hand(t): return _uml(t, _hand)
def _hand(t): return ''.join(chr(0x1D4D0 + ord(c) - 65) if 'A' <= c <= 'Z' else chr(0x1D4EA + ord(c) - 97) if 'a' <= c <= 'z' else c for c in t)
TXT = 'Wir Schultheiss und Rat der Stadt tun kund allen denen die diesen Brief ansehen oder hören lesen dass wir mit wohlbedachtem Mut und mit gutem Rat verliehen haben und verleihen mit diesem Brief den ehrbaren Leuten unserer Stadt das Recht einen freien Markt zu halten an jedem Samstag und an allen Tagen die dazu gesetzt sind auch soll ein jeder der mit Ware kommt sicher sein auf dem Weg und in der Stadt und wer das bricht der gebe Busse nach Recht und altem Herkommen des zu Urkund haben wir unser Siegel an diesen Brief gehängt der gegeben ist am Tag nach Sankt Michael '.split()
class Blatt:
    """Zeichenflaeche 18 x 24 mm, Ursprung oben links, Tinte dunkel auf hellem Papier"""
    def __init__(s, seed, papier=214): s.R = np.random.default_rng(seed); s.im = Image.new('L', (W, H), papier); s.d = ImageDraw.Draw(s.im); s.p = papier
    def _(s, P): return [(x * K, y * K) for x, y in P]
    def li(s, P, w=.05, c=40): s.d.line(s._(P), fill=c, width=max(1, round(w * K)), joint='curve')
    def po(s, P, c=40, o=None, w=.04): s.d.polygon(s._(P), fill=c, outline=o, width=max(1, round(w * K)))
    def re(s, x, y, b, h, c=40, w=0): s.d.rectangle([x * K, y * K, (x + b) * K, (y + h) * K], fill=None if w else c, outline=c if w else None, width=max(1, round(w * K)) if w else 0)
    def kr(s, x, y, r, c=40, w=0, ry=None, a=None):
        b = [(x - r) * K, (y - (ry or r)) * K, (x + r) * K, (y + (ry or r)) * K]; ww = max(1, round(w * K))
        if a: s.d.arc(b, a[0], a[1], fill=c, width=ww)
        else: s.d.ellipse(b, outline=c, width=ww) if w else s.d.ellipse(b, fill=c)
    def te(s, x, y, t, g, c=40, f=SERIF, a='ls'):
        if not any(q in UML for q in t): s.d.text((x * K, y * K), t, font=F(f, g), fill=c, anchor=a); return
        r = ''.join(UML.get(q, q) for q in t); x0 = x - (s.br(t, g, f) if a[0] == 'r' else s.br(t, g, f) / 2 if a[0] == 'm' else 0); s.d.text((x0 * K, y * K), r, font=F(f, g), fill=c, anchor='ls')
        for i, q in enumerate(t):
            if q in UML: m = x0 + (F(f, g).getlength(r[:i]) + F(f, g).getlength(r[i]) / 2) / K; h = y - g * (.86 if q in GROSS else .62); [s.kr(m + d * g * .105, h, g * .052, c) for d in (-1, 1)]
    def br(s, t, g, f=SERIF): return F(f, g).getlength(''.join(UML.get(q, q) for q in t)) / K
    def zeilen(s, x, y, b, n, g=.72, ab=1.02, f=FREE, um=frak, c=45, off=0, block=True, letzte=.6):
        """n Zeilen fortlaufender Text im Blocksatz"""
        i = off
        for z in range(n):
            zb = b if z < n - 1 or letzte >= 1 else b * letzte; wo = []; l = 0
            while True:
                w_ = um(TXT[i % len(TXT)]); lw = s.br(w_ + ' ', g, f)
                if l + lw > zb + g * .3 and wo: break
                wo.append(w_); l += lw; i += 1
            lu = [s.br(w_, g, f) for w_ in wo]; fr = (zb - sum(lu)) / max(1, len(wo) - 1) if block and len(wo) > 1 and z < n - 1 else g * .28; xx = x
            for w_, q in zip(wo, lu): s.te(xx, y + z * ab, w_, g, c, f); xx += q + fr
        return i
    def woerter(s, x, y, b, n, g=.34, ab=.46, c=70, letzte=.6):
        """winziger Fliesstext: Woerter als kleine Buchstabenstriche"""
        for z in range(n):
            xx = x; e = x + (b if z < n - 1 else b * letzte)
            while xx < e - .3:
                l = min(s.R.uniform(.35, 1.5), e - xx); q = xx
                while q < xx + l - .05: h = g * (.62 if s.R.random() < .72 else 1.); s.li([(q, y + z * ab), (q + g * .04, y + z * ab - h)], .055, c); q += g * s.R.uniform(.20, .34)
                xx += l + g * .55
    def kritzel(s, x, y, b, g=.5, c=55, w=.045, seed=None):
        """Handschriftzeile als zusammenhaengende Schlaufen"""
        xx = x
        while xx < x + b - .5:
            l = min(s.R.uniform(.7, 2.3), x + b - xx); n = int(l / .05); a = np.linspace(0, l, n); f = s.R.uniform(9, 13); h = gaussian_filter(s.R.uniform(.35, 1.25, n), 3); s.li([(xx + q + g * .22 * math.cos(q * f), y - g * .35 - g * .42 * k * math.sin(q * f)) for q, k in zip(a, h)], w, c); xx += l + g * .55
    def schraff(s, P, ab=.16, wk=45, c=90, w=.028):
        """Schraffur in einem Vieleck"""
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(s._(P), fill=255); q = Image.new('L', (W, H), 255); d = ImageDraw.Draw(q); a = math.radians(wk); L = 34; n = int(60 / ab)
        for i in range(-n // 2, n // 2): cx, cy = 9 - math.sin(a) * i * ab, 12 + math.cos(a) * i * ab; d.line([((cx - L * math.cos(a)) * K, (cy - L * math.sin(a)) * K), ((cx + L * math.cos(a)) * K, (cy + L * math.sin(a)) * K)], fill=c, width=max(1, round(w * K)))
        s.im.paste(ImageChops.darker(s.im, q), mask=m); s.d = ImageDraw.Draw(s.im)
    def rosette(s, x, y, r, c=60, n=8):
        for q, w in ((1, .10), (.86, .05), (.52, .06)): s.kr(x, y, r * q, c, w)
        for i in range(n): a = TAU * i / n; s.po([(x + r * .16 * math.cos(a + 1.57), y + r * .16 * math.sin(a + 1.57)), (x + r * .80 * math.cos(a), y + r * .80 * math.sin(a)), (x + r * .16 * math.cos(a - 1.57), y + r * .16 * math.sin(a - 1.57))], None, c, .045); s.kr(x + r * .69 * math.cos(a + TAU / n / 2), y + r * .69 * math.sin(a + TAU / n / 2), r * .07, c)
        s.kr(x, y, r * .20, c, .06); s.kr(x, y, r * .08, c)

# ---------- die 24 Bilder ----------
def urkunde(b):
    b.te(2.0, 4.9, frak('W'), 4.6, 35, FREE); i = b.zeilen(6.6, 3.0, 9.4, 3, .80, 1.12, off=1, letzte=1); b.zeilen(2.0, 6.5, 14.0, 9, .80, 1.12, off=i); [b.li([(2, y), (16, y)], .02, 175) for y in np.arange(3.1, 15.8, 1.12)]
    b.li([(7.6, 16.3), (8.4, 18.6)], .5, 120); b.li([(10.4, 16.3), (9.6, 18.6)], .5, 135); b.kr(9, 19.9, 2.55, 92); b.kr(9, 19.9, 2.2, 116); b.rosette(9, 19.9, 1.9, 60, 7); b.li([(0, 8.2), (18, 8.2)], .09, 186); b.li([(9, 0), (9, 16)], .07, 190)
def haus(b, x, y, w, h, g, c=45, hell=196, wk=60, f=True):
    b.po([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], hell, c); b.po([(x - .08, y - h), (x + w / 2, y - h - g), (x + w + .08, y - h)], hell - 25, c); b.schraff([(x + w * .55, y), (x + w, y), (x + w, y - h), (x + w / 2, y - h - g)], .13, wk, 95)
    if f: [b.re(x + w * (.16 + .30 * i), y - h + .28 + .52 * j, w * .15, .28, c) for i in range(3) for j in range(int((h - .3) / .52))]
def turm(b, x, y, w, h, sp, c=40, hell=205):
    b.po([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)], hell, c); b.schraff([(x + w * .05, y), (x + w / 2, y), (x + w / 2, y - h), (x + w * .05, y - h)], .12, 70, 85); b.po([(x - w * .62, y - h), (x, y - h - sp), (x + w * .62, y - h)], 120, c); b.li([(x, y - h - sp), (x, y - h - sp - .7)], .05, c); b.li([(x - .2, y - h - sp - .45), (x + .2, y - h - sp - .45)], .05, c)
    for j in range(max(1, int(h / 1.3))): b.po([(x - w * .13, y - h + .95 + j * 1.25), (x + w * .13, y - h + .95 + j * 1.25), (x + w * .13, y - h + .5 + j * 1.25), (x, y - h + .3 + j * 1.25), (x - w * .13, y - h + .5 + j * 1.25)], c)
def stadt(b):
    b.re(1.2, 1.4, 15.6, 16.2, 50, .09); b.re(1.45, 1.65, 15.1, 15.7, 50, .03)
    for i in range(46): y = 1.95 + i * .13; a = 1.6 + b.R.uniform(0, 5) * (i > 6); b.li([(a, y), (min(16.4, a + b.R.uniform(3, 14)), y)], .018, 150)
    for cx, cy, r in ((4.6, 4.7, .9), (5.7, 4.4, 1.1), (6.9, 4.8, .8), (12.8, 3.9, .8), (13.8, 3.7, 1.0)): b.kr(cx, cy, r, 206); b.kr(cx, cy, r, 95, .035, None, (180, 350))
    b.po([(1.5, 11.2)] + [(1.5 + i * .5, 9.0 + .9 * math.sin(i * .35) + .3 * math.sin(i * 1.3)) for i in range(31)] + [(16.5, 11.2)], 176, 110)
    for x, w, h, g in ((1.7, 1.3, 1.4, 1.0), (2.7, 1.2, 2.0, 1.0), (5.6, 1.4, 2.2, 1.1), (6.8, 1.2, 1.6, .9), (9.9, 1.3, 2.1, 1.0), (11.0, 1.3, 1.5, 1.0), (13.4, 1.3, 1.9, 1.1), (15.0, 1.3, 1.4, .9)): haus(b, x, 12.2, w, h, g)
    turm(b, 4.55, 12.2, 1.25, 4.3, 2.3); turm(b, 8.55, 12.2, 1.0, 5.4, 2.9); turm(b, 9.55, 12.2, 1.0, 5.4, 2.9); turm(b, 12.85, 12.2, .9, 3.4, 1.9)
    for x, w, h, g in ((3.2, 1.5, 1.2, .8), (6.0, 1.7, 1.3, .8), (7.4, 1.3, 1.0, .7), (10.2, 1.6, 1.2, .8), (13.6, 1.6, 1.2, .8)): haus(b, x, 13.0, w, h, g, wk=40)
    b.re(1.5, 13.0, 15.0, .95, 188); b.li([(1.5, 13.0), (16.5, 13.0)], .05, 45); [b.re(1.6 + i * .5, 12.75, .27, .27, 60) for i in range(30)]; [(b.re(x, 11.9, .9, 2.1, 200), b.re(x, 11.9, .9, 2.1, 45, .05), b.po([(x - .1, 11.9), (x + .45, 11.0), (x + 1.0, 11.9)], 110, 40)) for x in (1.9, 7.9, 9.2, 15.0)]
    for i in range(26): y = 14.05 + i * .12; b.li([(1.5 + b.R.uniform(0, 2), y), (16.4 - b.R.uniform(0, 2), y)], .02 + .02 * (i % 3 == 0), 105)
    b.po([(8.0, 17.3), (10.0, 17.3), (9.6, 13.9), (8.8, 13.9)], 205, 45); [b.kr(8.3 + 0 * i, 15 + .7 * i, .0, 45) for i in range(1)]; b.kr(4.2, 15.6, .9, 60, .0, .16); b.li([(4.2, 15.5), (4.2, 14.2)], .05, 45); b.po([(4.25, 14.25), (5.0, 15.2), (4.25, 15.2)], 200, 50)
    b.te(9, 19.35, frak('Ansicht der Stadt'), 1.25, 35, FREE, 'ms'); b.zeilen(1.6, 20.5, 14.8, 4, .62, .88)
def feld(seed, s=26, n=(240, 180)): r = np.random.default_rng(seed); a = gaussian_filter(r.normal(size=n), s, mode='wrap'); return (a - a.mean()) / a.std()
def hoehenlinien(b, Z, wert, x0, y0, bw, bh, c=90, w=.03):
    n, m = Z.shape; S = Z > wert
    for j in range(n - 1):
        for i in range(m - 1):
            if S[j, i] != S[j, i + 1] or S[j, i] != S[j + 1, i]: x, y = x0 + i / m * bw, y0 + j / n * bh; b.d.rectangle([x * K, y * K, (x + w) * K, (y + w) * K], fill=c)
def karte(b):
    b.re(1.0, 1.0, 16, 22, 45, .10); b.re(1.45, 1.45, 15.1, 21.1, 45, .035)
    for i in range(16): b.re(1.0 + i, 1.0, .5, .45, 55); b.re(1.5 + i if i < 15 else 16, 22.55, .5, .45, 55)
    Z = feld(5, 24, (420, 300)); See = Z < -.75; a = np.array(b.im); yy, xx = np.mgrid[0:H, 0:W]; u = np.clip(((yy / K - 1.5) / 21 * 420).astype(int), 0, 419); v = np.clip(((xx / K - 1.5) / 15 * 300).astype(int), 0, 299); drin = (xx > 1.5 * K) & (xx < 16.5 * K) & (yy > 1.5 * K) & (yy < 22.5 * K); st = (yy // 7) % 2 == 0; a[See[u, v] & drin] = 178; a[See[u, v] & drin & st] = 132; b.im = Image.fromarray(a); b.d = ImageDraw.Draw(b.im); hoehenlinien(b, Z, -.75, 1.5, 1.5, 15, 21, 35, .05)
    for q in (.9, 1.25, 1.6, 1.95): hoehenlinien(b, Z, q, 1.5, 1.5, 15, 21, 120, .03)
    for i in range(150):       # Berge als kleine Strichhuegel
        j, k = b.R.integers(20, 400), b.R.integers(12, 288)
        if Z[j, k] > 1.0: x, y = 1.5 + k / 300 * 15, 1.5 + j / 420 * 21; b.li([(x - .28, y), (x, y - .42), (x + .30, y)], .04, 60); b.schraff([(x, y - .42), (x + .30, y), (x + .06, y)], .07, 60, 80)
    for s_ in range(3):        # Fluesse
        x, y = b.R.uniform(4, 14), b.R.uniform(3, 8); P = []
        for i in range(60): P.append((x, y)); x += .20 * math.sin(i * .35 + s_ * 2) + b.R.uniform(-.10, .10); y += .22
        P = [p for p in P if 1.6 < p[0] < 16.4 and p[1] < 22.3 and Z[min(419, int((p[1] - 1.5) / 21 * 420)), min(299, int((p[0] - 1.5) / 15 * 300))] > -.8]; len(P) > 3 and b.li(P, .085, 70)
    O_ = [(13.8, 19.6)]
    for n_ in ('Neustadt', 'Altenberg', 'Waldkirch', 'Seefeld', 'Steinach', 'Rosenau', 'Lindau', 'Hochdorf', 'Marktal'):
        for _ in range(200):
            j, k = b.R.integers(40, 390), b.R.integers(25, 220)
            x, y = 1.5 + k / 300 * 15, 1.5 + j / 420 * 21
            if -.5 < Z[j, k] < .9 and all(abs(x - p) > 4.2 or abs(y - q) > 1.3 for p, q in O_) and math.hypot(x - 13.8, y - 19.6) > 2.6: O_.append((x, y)); b.kr(x, y, .16, 200); b.kr(x, y, .16, 35, .06); b.te(x + .28, y + .2, n_, .62, 35, SERIFI); break
    x, y = 13.8, 19.6; b.kr(x, y, 1.75, 208); b.kr(x, y, 1.6, 45, .05); b.kr(x, y, 1.1, 45, .03)
    for i in range(16): a_ = TAU * i / 16; r = (1.55, .75, 1.05, .75)[i % 4]; q = TAU / 32; b.po([(x, y), (x + .35 * math.cos(a_ - q * 2), y + .35 * math.sin(a_ - q * 2)), (x + r * math.cos(a_), y + r * math.sin(a_))], 50, 45); b.po([(x, y), (x + .35 * math.cos(a_ + q * 2), y + .35 * math.sin(a_ + q * 2)), (x + r * math.cos(a_), y + r * math.sin(a_))], 205, 45, .025)
def kirche(b):
    c = 40; b.te(9, 2.4, 'Grundriss', 1.0, c, SERIFI, 'ms'); X = lambda x: 9 + x; w = .42
    for q in (-1, 1): b.li([(X(q * 3.0), 20.4), (X(q * 3.0), 12.2), (X(q * 5.4), 12.2), (X(q * 5.4), 8.8), (X(q * 3.0), 8.8), (X(q * 3.0), 6.6)], w, c); [b.re(X(q * 3.0) + (.2 if q > 0 else -.62), y, .42, .5, c) for y in (13.2, 14.8, 16.4, 18.0, 19.6)]; [b.kr(X(q * 1.45), y, .24, c) for y in (7.3, 13.2, 14.8, 16.4, 18.0)]; [b.re(X(q * 1.45) - .32, y - .32, .64, .64, c) for y in (9.0, 12.0)]; b.re(X(q * 2.9) - .9, 19.4, 1.8, 1.7, c); b.re(X(q * 2.9) - .42, 19.85, .84, .8, b.p)
    b.kr(9, 6.6, 3.0, c, w, None, (180, 360)); b.kr(9, 6.6, 1.45, 110, .05, None, (180, 360)); [b.po([(9 + 3.05 * math.cos(a), 6.6 + 3.05 * math.sin(a)), (9 + 3.75 * math.cos(a - .10), 6.6 + 3.75 * math.sin(a - .10)), (9 + 3.75 * math.cos(a + .10), 6.6 + 3.75 * math.sin(a + .10))], c) for a in np.linspace(math.pi * 1.08, math.pi * 1.92, 6)]; b.li([(7.1, 20.4), (6.0, 20.4)], w, c); b.li([(10.9, 20.4), (12.0, 20.4)], w, c)
    ys = [7.3, 9.0, 12.0, 13.2, 14.8, 16.4, 18.0]; [(b.li([(7.55, y), (10.45, y2)], .03, 130), b.li([(10.45, y), (7.55, y2)], .03, 130)) for y, y2 in zip(ys, ys[1:])]; [(b.li([(x0, y), (x1, y2)], .025, 150), b.li([(x1, y), (x0, y2)], .025, 150)) for y, y2 in zip(ys[3:], ys[4:]) for x0, x1 in ((6.0, 7.55), (10.45, 12.0))]
    b.li([(2.2, 6.6), (2.2, 20.4)], .035, 70); [b.li([(1.9, y), (2.5, y)], .035, 70) for y in (6.6, 8.8, 12.2, 20.4)]; b.li([(5.6, 21.9), (12.4, 21.9)], .035, 70); [b.li([(x, 21.6), (x, 22.2)], .035, 70) for x in (5.6, 9, 12.4)]; [b.re(6.0 + i, 22.7, 1, .22, c if i % 2 else 200) for i in range(6)]; b.re(6.0, 22.7, 6, .22, c, .03)
def fassade(b):
    c = 42; y = 20.6; b.li([(1.4, y), (16.6, y)], .10, c)
    for x in (5.0, 13.0):
        b.re(x - 1.75, 9.0, 3.5, y - 9.0, 200); b.re(x - 1.75, 9.0, 3.5, y - 9.0, c, .07); b.po([(x - 1.9, 9.0), (x, 1.6), (x + 1.9, 9.0)], 178, c, .07); [b.li([(x - 1.9 + 1.9 * (9 - q) / 7.4, q), (x + 1.9 - 1.9 * (9 - q) / 7.4, q)], .03, 90) for q in np.arange(2.8, 9, .55)]; b.schraff([(x + .9, 9.0), (x + 1.75, 9.0), (x + 1.75, y), (x + .9, y)], .13, 70, 100); b.li([(x, 1.6), (x, .9)], .06, c); b.li([(x - .28, 1.15), (x + .28, 1.15)], .06, c)
        for q in (12.6, 16.4): b.li([(x - 1.75, q), (x + 1.75, q)], .06, c)
        for q, h in ((12.0, 2.2), (15.8, 2.4)): [(b.po([(x + k * .75 - .34, q), (x + k * .75 + .34, q), (x + k * .75 + .34, q - h * .65), (x + k * .75, q - h), (x + k * .75 - .34, q - h * .65)], 70, c), b.li([(x + k * .75, q), (x + k * .75, q - h * .8)], .04, 190)) for k in (-1, 1)]
    b.re(6.75, 10.4, 4.5, y - 10.4, 208); b.re(6.75, 10.4, 4.5, y - 10.4, c, .07); b.po([(6.6, 10.4), (9, 7.2), (11.4, 10.4)], 190, c, .07); b.kr(9, 13.2, 1.75, c, .10); b.kr(9, 13.2, 1.5, c, .04)
    for i in range(12): a = TAU * i / 12; b.li([(9 + .35 * math.cos(a), 13.2 + .35 * math.sin(a)), (9 + 1.5 * math.cos(a), 13.2 + 1.5 * math.sin(a))], .05, c); b.kr(9 + 1.12 * math.cos(a + TAU / 24), 13.2 + 1.12 * math.sin(a + TAU / 24), .24, c, .05)
    b.kr(9, 13.2, .35, c, .07)
    for x, w, h in ((9, 1.35, 4.2), (5, .95, 3.0), (13, .95, 3.0)): [b.po([(x - w * q, y), (x + w * q, y), (x + w * q, y - h * .55 * q), (x + w * .55 * q, y - h * .85 * q), (x, y - h * q), (x - w * .55 * q, y - h * .85 * q), (x - w * q, y - h * .55 * q)], k, c, .05) for q, k in ((1, 200), (.84, 175), (.68, 90))]
    b.te(9, 22.4, 'Westfassade', .95, c, SERIFI, 'ms')
def noten(b):
    b.te(9, 2.5, 'Choral', 1.35, 35, SERIFI, 'ms')
    for s_ in range(6):
        y = 4.0 + s_ * 3.25; [b.li([(1.2, y + .26 * i), (16.8, y + .26 * i)], .032, 70) for i in range(5)]; b.te(1.35, y + 1.22, '\U0001D11E', 2.0, 35, FREE); [b.li([(x, y), (x, y + 1.04)], .05, 50) for x in (6.6, 11.6, 16.8)]; x = 3.4; st = 4; alt = None
        while x < 16.3:
            st = int(np.clip(st + b.R.integers(-2, 3), 0, 8)); yy = y + 1.04 - st * .13; l = b.R.random(); b.d.ellipse([(x - .19) * K, (yy - .14) * K, (x + .19) * K, (yy + .14) * K], fill=35 if l < .8 else None, outline=35, width=3); up = st < 4; sx = x + (.17 if up else -.17); ey = yy + (-.92 if up else .92); b.li([(sx, yy), (sx, ey)], .045, 35)
            if l < .35 and alt and alt[2] == up: b.po([(alt[0], alt[1]), (sx, ey), (sx, ey + (.13 if up else -.13)), (alt[0], alt[1] + (.13 if up else -.13))], 35); alt = None
            else: alt = (sx, ey, up)
            x += b.R.choice([.62, .62, .85, 1.15]); x += .35 if any(abs(x - q) < .25 for q in (6.6, 11.6)) else 0
        b.zeilen(3.2, y + 2.05, 13.2, 1, .52, .6, um=lambda t: t, f=SERIF, off=s_ * 9, letzte=1)
def brief(b):
    T = 'Lieber Vater,|wir sind nach langer Reise|gut angekommen und haben|ein kleines Haus am Fluss|gefunden. Die Kinder gehen|schon in die neue Schule|und fragen jeden Tag nach|dir. Im Garten blühen die|Bäume. Schreib uns bald|und grüße alle von Herzen.'.split('|'); b.te(16.2, 3.4, hand('im Mai'), .95, 60, FREE, 'rs')
    for i, z in enumerate(T): b.te(1.7 if i == 0 else 2.0 + .08 * math.sin(i * 2), 5.9 + i * 1.40 + (.25 if i else 0), hand(z), 1.02, 52, FREE)
    b.te(8.6, 21.3, hand('Deine Anna'), 1.35, 45, FREE); b.li([(8.6 + .11 * i, 21.85 + .22 * math.sin(i * .33) * (1 - i / 60)) for i in range(60)], .06, 55); b.li([(0, 12), (18, 12)], .10, 188); b.li([(9, 0), (9, 24)], .08, 190); b.kr(4.3, 2.6, 1.35, 105, .07); b.kr(4.3, 2.6, .85, 105, .04); b.te(4.3, 2.85, '17.5.', .62, 100, SERIFB, 'ms'); [b.li([(5.8 + .1 * i, 1.9 + q * .42 + .12 * math.sin(i * .55)) for i in range(34)], .05, 115) for q in range(4)]
def zeitung(b):
    b.te(9, 3.2, frak('Tageblatt'), 2.7, 30, FREE, 'ms'); b.li([(1, 3.8), (17, 3.8)], .09, 35); b.te(1.1, 4.45, 'Nr. 214', .5, 50, SERIF); b.te(16.9, 4.45, 'Morgenausgabe', .5, 50, SERIF, 'rs'); b.li([(1, 4.7), (17, 4.7)], .04, 35); b.te(9, 6.2, 'Neue Brücke eröffnet', 1.35, 30, SERIFB, 'ms'); b.te(9, 7.1, 'Tausende feiern am Flussufer', .68, 45, SERIFI, 'ms')
    for i in range(3): x = 1.0 + i * 5.45; b.woerter(x, 8.1, 5.1, 9 if i == 1 else 21, .26, .36, letzte=1); i and b.li([(x - .18, 7.6), (x - .18, 23)], .025, 110)
    b.re(6.45, 11.5, 5.1, 4.1, 150); b.po([(6.45, 14.6), (8.2, 13.7), (11.55, 14.3), (11.55, 15.6), (6.45, 15.6)], 95); b.kr(9, 15.2, 1.9, 60, .16, None, (180, 360)); b.li([(6.45, 13.35), (11.55, 13.35)], .20, 60); [b.li([(x, 13.35), (x, 15.2 - math.sqrt(max(0, 1.9 ** 2 - (x - 9) ** 2)))], .05, 60) for x in np.arange(7.2, 11, .32)]; b.re(6.45, 11.5, 5.1, 4.1, 40, .04); b.woerter(6.45, 16.2, 5.1, 19, .26, .36); b.te(1.0, 16.7, 'Aus der Stadt', .8, 35, SERIFB); b.woerter(1.0, 17.4, 5.1, 16, .26, .36); b.te(11.9, 16.7, 'Wetter', .8, 35, SERIFB); b.woerter(11.9, 17.4, 5.1, 16, .26, .36)
def tabelle(b):
    b.te(9, 2.3, hand('Kassenbuch'), 1.35, 45, FREE, 'ms'); X = [1.0, 3.0, 10.4, 12.6, 14.8, 17.0]; [b.li([(x, 3.0), (x, 23)], .045, 80) for x in X]; b.li([(12.75, 3.0), (12.75, 23)], .03, 120); [b.li([(1, 3.0 + i * .95), (17, 3.0 + i * .95)], .025 if i > 1 else .06, 130 if i > 1 else 70) for i in range(22)]
    [b.te(x + .15, 3.72, t, .55, 60, SERIFI) for x, t in zip(X, ('Tag', 'Gegenstand', 'Blatt', 'Gulden', 'Kreuzer'))]; W_ = 'Holz für das Dach|Zwei Fass Wein|Dem Schmied|Kerzen und Öl|Lohn der Maurer|Korn vom Markt|Ein neues Seil|Für den Boten|Tuch und Leder|Dem Glaser|Steine vom Bruch|Papier und Tinte|Hafer für Pferde|Dem Zimmermann|Eisen und Nägel|Kalk und Sand|Dem Müllermeister|Wachs zum Siegeln|Für Brot'.split('|')
    for i, t in enumerate(W_): y = 5.62 + i * .95; b.te(1.35, y, str(3 + i), .72, 55, SERIFI); b.te(3.2, y, hand(t), .70, 55, FREE); b.te(11.2, y, str(int(b.R.integers(2, 90))), .66, 60, SERIFI); b.te(14.5, y, str(int(b.R.integers(1, 240))), .72, 50, SERIFI, 'rs'); b.te(16.6, y, str(int(b.R.integers(1, 60))), .72, 50, SERIFI, 'rs')
def pflanze(b):
    b.re(.9, .9, 16.2, 22.2, 90, .05); P = [(9 + .7 * math.sin(i * .10), 20.3 - i * .30) for i in range(47)]; b.li(P, .17, 55); b.li([(x + .05, y) for x, y in P], .04, 170)
    def blatt(x, y, a, l, w):
        c, s_ = math.cos(a), math.sin(a); Q = lambda u, v: (x + c * u - s_ * v, y + s_ * u + c * v); n = 22; o = [Q(l * i / n, w * math.sin(math.pi * (i / n) ** .8)) for i in range(n + 1)]; u = [Q(l * i / n, -w * math.sin(math.pi * (i / n) ** .8)) for i in range(n + 1)]; b.po(o + u[::-1], 172, 48, .06); b.schraff([Q(0, 0)] + o[2:] , .13, math.degrees(a) + 60, 120); b.li([Q(0, 0), Q(l, 0)], .06, 48); [(b.li([Q(l * k, 0), Q(l * (k + .16), w * .72 * math.sin(math.pi * k))], .03, 60), b.li([Q(l * k, 0), Q(l * (k + .16), -w * .72 * math.sin(math.pi * k))], .03, 60)) for k in np.arange(.12, .82, .12)]
    for i, (k, a, l) in enumerate(((6, -.35, 5.0), (9, math.pi + .35, 5.2), (15, -.55, 4.8), (19, math.pi + .55, 4.9), (25, -.75, 4.0), (29, math.pi + .75, 4.0), (34, -.9, 2.8), (37, math.pi + .9, 2.7))): blatt(*P[k], a, l, l * .20)
    x, y = P[-1]
    for q, n, c in ((3.0, 13, 200), (2.2, 11, 185)):
        for i in range(n): a = TAU * i / n + q; u = [(x + q * k * math.cos(a + d), y + q * k * math.sin(a + d)) for k, d in ((.25, -.10), (.65, -.21), (.95, -.10), (1.0, 0), (.95, .10), (.65, .21), (.25, .10))]; b.po(u, c, 60, .05); b.li([(x + q * .3 * math.cos(a), y + q * .3 * math.sin(a)), (x + q * .85 * math.cos(a), y + q * .85 * math.sin(a))], .03, 110)
    b.kr(x, y, .85, 95); [b.kr(x + .75 * math.sqrt(i / 60) * math.cos(i * 2.4), y + .75 * math.sqrt(i / 60) * math.sin(i * 2.4), .07, 45) for i in range(60)]; [b.li([(P[0][0] + (i - 3) * .05, 20.3), (P[0][0] + (i - 3) * .42 + .2 * math.sin(i), 20.9 + .4 * (i % 3)), (P[0][0] + (i - 3) * .62, 21.6 + .3 * (i % 2))], .05, 70) for i in range(7)]; b.te(15.9, 22.4, 'Tab. XII', .75, 45, SERIFI, 'rs'); b.te(2.0, 22.4, 'Helianthus', .85, 45, SERIFI)
def himmel(b):
    b.d.rectangle([0, 0, W, H], fill=b.p); x, y = 9, 11.6; b.kr(x, y, 7.7, 40, .09); b.kr(x, y, 7.2, 40, .04); b.kr(x, y, 7.15, 62)
    for r in (2.3, 4.7): b.kr(x, y, r, 165, .03)
    for i in range(12): a = TAU * i / 12; b.li([(x + .3 * math.cos(a), y + .3 * math.sin(a)), (x + 7.15 * math.cos(a), y + 7.15 * math.sin(a))], .022, 140)
    for i in range(72): a = TAU * i / 72; b.li([(x + 7.2 * math.cos(a), y + 7.2 * math.sin(a)), (x + (7.7 if i % 6 == 0 else 7.45) * math.cos(a), y + (7.7 if i % 6 == 0 else 7.45) * math.sin(a))], .04, 45)
    b.kr(x + 1.0, y - .6, 4.6, 190, .035); [b.kr(x + 7.0 * math.sqrt(b.R.random()) * math.cos(a), y + 7.0 * math.sqrt(b.R.random()) * math.sin(a), .03 + .05 * b.R.random() ** 3, 225) for a in b.R.uniform(0, TAU, 210)]
    for q in range(9):         # Sternbilder
        a, r = TAU * q / 9 + .3, 4.6 + 1.2 * (q % 2); p = np.array([x + r * math.cos(a), y + r * math.sin(a)]); P = [tuple(p)]
        for i in range(5): p = p + b.R.uniform(-.85, .85, 2); P.append(tuple(p))
        P = [q_ for q_ in P if (q_[0] - x) ** 2 + (q_[1] - y) ** 2 < 46]; b.li(P, .035, 185)
        for q_ in P: s_ = .17; [b.po([(q_[0] + s_ * math.cos(k), q_[1] + s_ * math.sin(k)), (q_[0] + s_ * .28 * math.cos(k + .4), q_[1] + s_ * .28 * math.sin(k + .4)), (q_[0] + s_ * .28 * math.cos(k - .4), q_[1] + s_ * .28 * math.sin(k - .4))], 235) for k in np.arange(0, TAU, TAU / 5)]; b.kr(*q_, .07, 235)
    b.te(9, 2.6, 'Himmelskarte', 1.15, 40, SERIFI, 'ms'); b.kr(3.0, 21.4, .8, 45, .05); [b.li([(3 + .9 * math.cos(a), 21.4 + .9 * math.sin(a)), (3 + 1.35 * math.cos(a), 21.4 + 1.35 * math.sin(a))], .06, 45) for a in np.arange(0, TAU, TAU / 12)]; b.kr(15, 21.4, .95, 45); b.kr(15.42, 21.2, .85, b.p); b.woerter(5.2, 21.0, 7.6, 3, .3, .5)
def bruecke(b):
    c = 45; [b.li([(x, 0), (x, 24)], .015, 192) for x in np.arange(1, 18, 1)]; [b.li([(0, y), (18, y)], .015, 192) for y in np.arange(1, 24, 1)]; y = 11.2; b.po([(1, y - 3.6), (17, y - 3.6), (17, y - 2.9), (1, y - 2.9)], 188, c, .06); [b.li([(1 + i * .5, y - 3.6), (1 + i * .5, y - 4.1)], .04, c) for i in range(33)]; b.li([(1, y - 4.1), (17, y - 4.1)], .07, c)
    for x in (4.2, 9, 13.8): P = [(x + 2.05 * math.cos(a), y - 2.05 * math.sin(a) * .95) for a in np.linspace(0, math.pi, 30)]; Q_ = [(x + 2.40 * math.cos(a), y - 2.45 * math.sin(a) * .98) for a in np.linspace(0, math.pi, 30)]; b.po(Q_ + P[::-1], 180, c, .05); [b.li([(x + 2.05 * math.cos(a), y - 1.95 * math.sin(a)), (x + 2.40 * math.cos(a), y - 2.40 * math.sin(a))], .035, c) for a in np.linspace(.1, math.pi - .1, 17)]
    for x in (1.2, 6.6, 11.4, 16.3): b.re(x - .38, y, .76, 2.4, 188); b.re(x - .38, y, .76, 2.4, c, .06); b.schraff([(x - .38, y), (x + .38, y), (x + .38, y + 2.4), (x - .38, y + 2.4)], .16, 45, 110)
    [b.li([(1 + .3 * (i % 2), y + 1.5 + i * .17), (17 - .4 * (i % 3), y + 1.5 + i * .17)], .022, 130) for i in range(6)]; b.li([(4.2, y + 3.1), (9, y + 3.1)], .035, 70); [(b.li([(x, y + 2.8), (x, y + 3.4)], .035, 70), b.li([(x, y), (x, y + 3.1)], .02, 130)) for x in (4.2, 9)]; b.te(6.6, y + 2.98, '12,40', .55, 60, SERIF, 'ms'); b.te(9, 3.2, 'Steinerne Brücke', 1.15, c, SERIFI, 'ms'); b.te(9, 4.3, 'Ansicht und Schnitt', .62, 70, SERIF, 'ms')
    b.re(3.0, 16.4, 3.4, 4.4, c, .07); b.po([(3.0, 18.2), (3.7, 17.3), (5.7, 17.3), (6.4, 18.2), (6.4, 16.4), (3.0, 16.4)], 170, c, .06); b.schraff([(3.0, 18.2), (3.7, 17.3), (5.7, 17.3), (6.4, 18.2), (6.4, 20.8), (3.0, 20.8)], .17, 45, 105); b.kr(12, 18.6, 2.1, c, .07); b.kr(12, 18.6, 1.4, c, .05); b.li([(9.4, 18.6), (14.6, 18.6)], .025, 90); b.li([(12, 16.0), (12, 21.2)], .025, 90); [b.kr(12 + 1.75 * math.cos(a), 18.6 + 1.75 * math.sin(a), .13, c, .05) for a in np.arange(0, TAU, TAU / 8)]; b.woerter(3.0, 21.9, 12, 2, .3, .5)
def titelblatt(b):
    b.re(1.2, 1.2, 15.6, 21.6, 45, .10); b.re(1.6, 1.6, 14.8, 20.8, 45, .03)
    for y, t, g, f in ((4.0, 'Chronik', 2.5, 0), (5.6, 'der Stadt', 1.1, 0), (6.9, 'und ihrer Bürger', .95, 0), (8.0, 'von den Anfängen bis auf unsere Tage', .62, 1)): b.te(9, y, frak(t) if not f else t, g, 35, FREE if not f else SERIFI, 'ms')
    b.rosette(9, 13.2, 2.9, 55, 12); [b.kr(9 + q * 4.6, 13.2, .5, 60, .05) for q in (-1, 1)]; [b.li([(9 + q * (3.1 + i * .06), 13.2 + .45 * math.sin(i * .22)) for i in range(60)], .06, 60) for q in (-1, 1)]; b.li([(6, 18.0), (12, 18.0)], .06, 45); b.te(9, 19.2, 'Erster Band', .95, 40, SERIF, 'ms'); b.te(9, 21.2, 'MDCCCXLVII', .95, 40, SERIF, 'ms')
def festung(b):
    c = 42; x, y, n = 9, 11.2, 6; b.te(9, 2.4, 'Plan der Festung', 1.05, c, SERIFI, 'ms')
    def stern(r, k, d): P = []; [P.extend([(x + r * q * math.cos(TAU * i / n + a - 1.571), y + r * q * math.sin(TAU * i / n + a - 1.571)) for q, a in ((k, -.36), (1.13, -.20), (1.42, 0), (1.13, .20), (k, .36))]) for i in range(n)]; return P
    b.po(stern(5.4, .86, 0), 182, c, .06); b.schraff(stern(5.4, .86, 0), .15, 30, 125); b.po(stern(4.55, .86, 0), 206, c, .10); b.po(stern(4.2, .86, 0), 212, c, .04); b.kr(x, y, 1.15, 200); b.kr(x, y, 1.15, c, .06)
    for i in range(n): a = TAU * i / n - 1.571 + TAU / 12; [b.po([(x + r * math.cos(a + d), y + r * math.sin(a + d)) for r, d in ((r0, -.38), (r0, .38), (r0 + .72, .30), (r0 + .72, -.30))], 120, c, .05) for r0 in (1.55, 2.6)]; b.li([(x + 1.15 * math.cos(a + .52), y + 1.15 * math.sin(a + .52)), (x + 5.4 * math.cos(a + .52), y + 5.4 * math.sin(a + .52))], .05, 110)
    b.re(x - .35, y - .6, .7, 1.2, 60); b.po([(x - .5, y - .6), (x, y - 1.05), (x + .5, y - .6)], 60); b.woerter(2, 20.6, 14, 4, .32, .56); [b.te(x + 6.1 * math.cos(TAU * i / n - 1.571 + .52), y + 6.1 * math.sin(TAU * i / n - 1.571 + .52) + .25, 'ABCDEF'[i], .75, c, SERIFB, 'ms') for i in range(n)]
def fachwerk(b):
    c = 52; y0 = 20.2; b.li([(1, y0), (17, y0)], .10, 45); X0, X1 = 3.4, 14.6; b.re(X0, 9.8, X1 - X0, y0 - 9.8, 214); w = .30
    b.po([(X0 - .5, 9.8), (9, 3.0), (X1 + .5, 9.8)], 212, c, .24); [b.li([(X0, y), (X1, y)], w, c) for y in (9.8, 13.3, 16.8, y0 - .15)]; xs = np.linspace(X0 + .15, X1 - .15, 6); [b.li([(x, 9.8), (x, y0)], w, c) for x in xs]; b.li([(5.7, 7.4), (12.3, 7.4)], w, c); b.li([(7.4, 5.3), (10.6, 5.3)], w * .9, c); [b.li([(x, 9.8), (x, y)], w, c) for x, y in ((6.6, 6.0), (9, 3.4), (11.4, 6.0))]
    for y in (9.8, 13.3, 16.8):
        for i, (a, e) in enumerate(zip(xs, xs[1:])):
            if (i + round(y)) % 2 == 0 and not (y > 16 and i == 2): b.re(a + .42, y + .65, e - a - .84, 1.9, 80); b.re(a + .42, y + .65, e - a - .84, 1.9, c, .08); b.li([((a + e) / 2, y + .65), ((a + e) / 2, y + 2.55)], .07, 200); b.li([(a + .42, y + 1.5), (e - .42, y + 1.5)], .07, 200)
            elif not (y > 16 and i == 2): b.li([(a, y + 3.4), (e, y)] if i % 2 else [(a, y), (e, y + 3.4)], w * .85, c)
    b.re(xs[2] + .2, 17.2, xs[3] - xs[2] - .4, 3.0, 88); b.kr((xs[2] + xs[3]) / 2 + .5, 18.8, .09, 210); b.po([(11.9, 6.0), (11.9, 4.0), (12.9, 4.0), (12.9, 7.2)], 150, c, .06); b.te(9, 22.2, 'Haus am Markt', 1.0, 42, SERIFI, 'ms')
def schiff(b):
    c = 45; [b.li([(1.2 + b.R.uniform(0, 3), 2 + i * .17), (16.8 - b.R.uniform(0, 5), 2 + i * .17)], .018, 158) for i in range(60)]
    b.po([(3.4, 15.6), (4.3, 18.3), (13.2, 18.3), (14.9, 14.2), (13.0, 14.8), (12.8, 15.8), (6.0, 15.8), (5.6, 14.6), (3.2, 14.3)], 120, c, .07); [b.li([(3.8 + i * .12, 16.2 + i * .42), (14.0 - i * .12, 16.2 + i * .42)], .04, 60) for i in range(5)]; [b.re(5.6 + i * .95, 16.45, .34, .34, 45) for i in range(8)]; b.li([(14.6, 14.4), (17.0, 12.6)], .11, c)
    for x, h, w in ((5.6, 9.2, 2.3), (9.2, 11.2, 3.0), (12.6, 8.8, 2.2)):
        b.li([(x, 15.6), (x, 15.6 - h - .8)], .13, c); y = 14.9; b.po([(x, 15.6 - h - .8), (x + 1.2, 15.6 - h - .55), (x, 15.6 - h - .3)], 95)
        for k in range(3): hh = h * .30; ww = w * (1 - .20 * k); P = [(x - ww / 2, y - hh), (x + ww / 2, y - hh)] + [(x + ww / 2 + .32 * math.sin(math.pi * q) + .12 * q, y - hh + (hh - .15) * q) for q in np.linspace(0, 1, 8)] + [(x - ww / 2 + .32 * math.sin(math.pi * q) - .12 * q, y - hh + (hh - .15) * q) for q in np.linspace(1, 0, 8)]; b.po(P, 212, c, .06); b.schraff([(x + ww * .1, y - hh), (x + ww / 2 + .3, y - hh), (x + ww / 2 + .3, y - .15), (x + ww * .2, y - .15)], .13, 80, 120); b.li([(x - ww / 2 - .2, y - hh), (x + ww / 2 + .2, y - hh)], .08, c); y -= hh + .06
        [b.li([(x, 15.6 - h), (x + q, 15.4)], .025, 75) for q in (-1.7, -1.3, 1.3, 1.7)]
    for i in range(30): y = 18.2 + i * .125; b.li([(1.2 + .16 * k, y + .10 * math.sin(k * .9 + i * 1.7)) for k in range(98)], .028, 60 + 4 * i)
    b.te(9, 23.1, 'Handelsschiff', .85, 42, SERIFI, 'ms')
def burg(b):
    [b.li([(1.2, 1.6 + i * .15), (16.8 - b.R.uniform(0, 8) * (i % 2), 1.6 + i * .15)], .016, 165) for i in range(50)]; P = [(1.2, 19), (1.2, 13.5), (3.5, 12.6), (5.2, 10.6), (6.2, 9.4), (12.6, 9.2), (13.4, 11.2), (15.2, 13.0), (16.8, 13.8), (16.8, 19)]; b.po(P, 186, 60, .05); b.schraff([(9.5, 9.3), (12.6, 9.2), (13.4, 11.2), (15.2, 13.0), (16.8, 13.8), (16.8, 19), (11, 19)], .14, 62, 90); b.schraff([(1.2, 19), (1.2, 13.5), (3.5, 12.6), (5.2, 10.6), (7.2, 15), (6, 19)], .24, 120, 125)
    haus(b, 7.4, 9.4, 3.2, 2.2, 1.3); [turm(b, x, 9.5, w, h, s_) for x, w, h, s_ in ((6.7, 1.1, 3.4, 1.6), (11.8, 1.3, 2.9, 1.7))]; b.re(9.0, 4.4, 1.5, 5.0, 200); b.re(9.0, 4.4, 1.5, 5.0, 45, .06); [b.re(8.9 + i * .44, 3.95, .27, .5, 60) for i in range(4)]; b.schraff([(9.9, 4.4), (10.5, 4.4), (10.5, 9.4), (9.9, 9.4)], .11, 80, 80)
    for i in range(34): x, y = 1.6 + 14.8 * b.R.random(), 15.3 + 3.4 * b.R.random(); r = .32 + .10 * (y - 15); [b.kr(x + r * .6 * math.cos(a), y - r * .7 + r * .5 * math.sin(a), r * .62, 150 - 12 * k, 0) for k, a in enumerate((2.4, .7, 4.5))]; b.kr(x, y - r * .7, r * 1.05, 75, .03, None, (300, 130)); b.li([(x, y), (x, y + .3)], .06, 60)
    b.li([(3 + i * .35, 19 - .10 * i + .5 * math.sin(i * .5)) for i in range(18)], .22, 210); b.te(9, 20.8, frak('Burg ob dem Tal'), 1.05, 40, FREE, 'ms'); b.zeilen(2, 21.9, 14, 2, .56, .8)
def kartei(b):
    b.d.rectangle([0, 0, W, H], fill=205); [b.li([(1.2, y), (16.8, y)], .025, 150) for y in np.arange(5.2, 21.5, 1.05)]; b.li([(1.2, 4.2), (16.8, 4.2)], .06, 90); T = [('Bauamt', ''), ('Akte', '1147 / 3'), ('Gegenstand', 'Rathaus'), ('Baujahr', '1562'), ('Pläne', '14 Blatt'), ('Fotos', '22'), ('Zustand', 'gut'), ('', ''), ('Bemerkung', ''), ('', 'Dach 1890 erneuert'), ('', 'Turmuhr erhalten'), ('', 'Keller zwei Geschosse'), ('', ''), ('Verfilmt', 'ja'), ('Standort', 'Magazin 4')]
    b.te(1.5, 3.6, 'KARTEIKARTE', 1.35, 45, MONO); [(b.te(1.4, 6.0 + i * 1.05, a, .72, 60, MONO), b.te(7.6, 6.0 + i * 1.05, e, .72, 45, MONO)) for i, (a, e) in enumerate(T)]; b.kr(13.6, 18.2, 2.0, 100, .10); b.kr(13.6, 18.2, 1.5, 100, .04); b.te(13.6, 18.0, 'ARCHIV', .72, 95, SERIFB, 'ms'); b.te(13.6, 18.9, 'geprüft', .55, 95, SERIFI, 'ms'); b.kr(9, 22.6, .42, 40)
def uhr(b):
    c = 42; x, y = 9, 10.4; [b.kr(x, y, r, c, w) for r, w in ((7.2, .12), (6.8, .04), (5.5, .06), (5.3, .03), (3.2, .06))]
    for i, t in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = TAU * i / 12 - 1.571; b.te(x + 6.12 * math.cos(a), y + 6.12 * math.sin(a), t, 1.05, c, SERIFB, 'mm')
    [b.li([(x + 6.8 * math.cos(a), y + 6.8 * math.sin(a)), (x + 7.2 * math.cos(a), y + 7.2 * math.sin(a))], .05, c) for a in np.arange(0, TAU, TAU / 60)]
    for zx, zy, r, n in ((9, 10.4, 2.4, 30), (6.9, 8.3, 1.35, 18), (11.6, 12.2, 1.6, 22)):
        P = []; [P.extend([(zx + r * q * math.cos(TAU * (i + d) / n), zy + r * q * math.sin(TAU * (i + d) / n)) for q, d in ((.88, 0), (.90, .22), (1.02, .32), (1.02, .60), (.90, .72))]) for i in range(n)]; b.po(P, 186, c, .05); b.kr(zx, zy, r * .72, c, .04); [b.li([(zx, zy), (zx + r * .72 * math.cos(a), zy + r * .72 * math.sin(a))], .10, c) for a in np.arange(0, TAU, TAU / 6)]; b.kr(zx, zy, r * .2, c)
    b.li([(x, y), (x + 4.9 * math.cos(-.6), y + 4.9 * math.sin(-.6))], .16, 30); b.li([(x, y), (x + 3.6 * math.cos(-2.3), y + 3.6 * math.sin(-2.3))], .22, 30); b.kr(x, y, .32, 30); b.te(9, 19.9, 'Das große Uhrwerk', 1.05, c, SERIFI, 'ms'); b.woerter(2, 21.0, 14, 4, .32, .54)
def stammbaum(b):
    c = 55; b.po([(8.3, 22.4), (8.6, 14), (8.4, 6), (9.6, 6), (9.4, 14), (9.7, 22.4)], 150, c, .05); b.schraff([(9, 22.4), (9, 6), (9.6, 6), (9.4, 14), (9.7, 22.4)], .13, 80, 85); b.te(9, 2.4, frak('Stammtafel'), 1.35, 38, FREE, 'ms'); N = ['Johann', 'Maria', 'Konrad', 'Elsbeth', 'Heinrich', 'Agnes', 'Peter', 'Klara', 'Ulrich', 'Anna', 'Georg', 'Sofie', 'Martin', 'Greta']; i = 0
    for y, xs in ((19.4, (4.6, 13.4)), (15.6, (3.4, 14.6)), (11.8, (2.7, 5.9, 12.1, 15.3)), (8.0, (2.7, 5.9, 12.1, 15.3)), (4.6, (5.4, 12.6))):
        for x in xs: b.li([(9 + (x - 9) * u, y + 1.3 * (1 - u) ** 2 + .2 * math.sin(u * 5)) for u in np.linspace(0, 1, 14)], .13, c); [b.po([(lx, ly), (lx + .35, ly - .22), (lx + .7, ly), (lx + .35, ly + .22)], 128, 70, .03) for lx, ly in ((9 + (x - 9) * .30, y + .55),)]
        for x in xs: b.kr(x, y, 1.42, 212, 0, .82); b.kr(x, y, 1.42, 45, .06, .82); b.kr(x, y, 1.28, 45, .025, .70); b.te(x, y + .18, N[i % 14], .68, 38, SERIFI, 'ms'); b.te(x, y + .56, str(1480 + 23 * (13 - i) % 400), .36, 60, SERIF, 'ms'); i += 1
def muehle(b):
    c = 45; [b.li([(x, 0), (x, 24)], .012, 195) for x in np.arange(1.5, 18, 1.5)]; [b.li([(0, y), (18, y)], .012, 195) for y in np.arange(1.5, 24, 1.5)]; b.po([(5.6, 19.8), (7.0, 9.6), (11.0, 9.6), (12.4, 19.8)], 196, c, .08); [b.li([(7.0 - 1.4 * (y - 9.6) / 10.2, y), (11.0 + 1.4 * (y - 9.6) / 10.2, y)], .035, 90) for y in np.arange(10.4, 19.8, .7)]; b.schraff([(9.8, 9.6), (11.0, 9.6), (12.4, 19.8), (10.6, 19.8)], .15, 75, 100); b.po([(6.6, 9.6), (7.4, 7.0), (10.4, 6.6), (11.4, 9.6)], 150, c, .08); b.re(8.2, 17.2, 1.6, 2.6, 70); [b.re(x, y, .7, .9, 70) for x, y in ((8.6, 14.2), (8.6, 11.4))]; b.li([(1, 19.8), (17, 19.8)], .10, c); x, y = 8.8, 8.3
    for k in range(4):
        a = .5 + k * math.pi / 2; e, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); p = np.array([x, y]); b.li([tuple(p), tuple(p + e * 7.0)], .15, c); [b.li([tuple(p + e * r), tuple(p + e * r + n * 1.25)], .045, c) for r in np.arange(1.4, 7.05, .4)]; [b.li([tuple(p + e * 1.4 + n * q), tuple(p + e * 7.0 + n * q)], .05, c) for q in (.42, .84, 1.25)]
    b.kr(x, y, .35, c); b.te(9, 21.6, 'Windmühle', 1.1, c, SERIFI, 'ms'); b.te(9, 22.7, 'Maßstab 1 : 100', .55, 70, SERIF, 'ms')
def handschrift(b):
    c = 40; b.re(2.0, 2.2, 4.4, 4.4, 78); b.re(2.0, 2.2, 4.4, 4.4, c, .08); b.te(4.2, 5.9, frak('D'), 4.4, 216, FREE, 'ms'); i = b.zeilen(6.9, 3.1, 3.0 + 6.0, 4, .86, 1.15, off=20, letzte=1); b.zeilen(3.2, 7.8, 5.6, 13, .72, 1.08, off=i, letzte=1); b.zeilen(10.0, 7.8, 5.9, 13, .72, 1.08, off=i + 30, letzte=1); P = [(1.35 + .35 * math.sin(k * .22), 2 + k * .2) for k in range(100)]; b.li(P, .09, 70)
    for k in range(4, 98, 7): x, y = P[k]; q = 1 if k % 2 else -1; b.po([(x, y), (x + q * .55, y - .42), (x + q * 1.0, y - .1), (x + q * .5, y + .22)], 118, 60, .03); b.kr(x - q * .4, y + .2, .20, 95)
    b.li([(1.4 + .15 * k, 22.4 + .28 * math.sin(k * .35)) for k in range(100)], .08, 70); [(b.kr(2.5 + k * 1.9, 22.4, .34, 205), b.kr(2.5 + k * 1.9, 22.4, .34, 60, .05), [b.kr(2.5 + k * 1.9 + .34 * math.cos(a), 22.4 + .34 * math.sin(a), .13, 100) for a in np.arange(0, TAU, TAU / 6)]) for k in range(8)]
def siegel(b):
    b.te(9, 2.5, 'Siegeltafel', 1.15, 40, SERIFI, 'ms')
    for i in range(6): x, y = 5.0 + 8.0 * (i % 2), 6.3 + 6.0 * (i // 2); b.kr(x + .12, y + .14, 2.55, 150); b.kr(x, y, 2.5, 176 - 8 * i); b.rosette(x, y, 2.2, 55, (6, 8, 5, 12, 7, 9)[i]); b.te(x, y + 3.25, f'Fig. {i + 1}', .6, 50, SERIFI, 'ms')
def stadtplan(b):
    from scipy.spatial import Voronoi
    x, y, R_ = 9, 11.8, 7.2; b.kr(x, y, 7.9, 160); b.kr(x, y, 7.9, 45, .06); b.kr(x, y, 7.25, 214); b.kr(x, y, 7.25, 40, .16); p = b.R.uniform(-9, 9, (170, 2)); m = p + (x, y); v = Voronoi(m)
    for i, r in enumerate(v.point_region):
        g = v.regions[r]; c = m[i]; d = math.hypot(c[0] - x, c[1] - y)
        if -1 in g or not g or d > 6.5 or d < 1.1: continue
        q = [tuple(c + (v.vertices[k] - c) * .80) for k in g]
        if max(math.hypot(a - x, e - y) for a, e in q) > 7.05: continue
        b.po(q, 128 + int(b.R.integers(-14, 24)), 45, .05); b.schraff(q, .13, 30 + 40 * (i % 3), 95)
    [(b.kr(x + 7.25 * math.cos(a), y + 7.25 * math.sin(a), .42, 90), b.kr(x + 7.25 * math.cos(a), y + 7.25 * math.sin(a), .42, 35, .06)) for a in np.arange(0, TAU, TAU / 12)]; b.re(x - .35, y - .8, .7, 1.6, 45); b.re(x - .75, y - .35, 1.5, .55, 45); b.te(9, 2.5, 'Stadtplan', 1.15, 40, SERIFI, 'ms'); b.woerter(2, 21.4, 14, 3, .32, .56)
BILDER = [urkunde, stadt, noten, karte, fassade, brief, uhr, handschrift, bruecke, pflanze, zeitung, festung, schiff, tabelle, himmel, titelblatt, burg, kirche, siegel, kartei, muehle, stadtplan, fachwerk, stammbaum]
def aufnahme(i):
    """gezeichnetes Blatt als Archivaufnahme: leicht schraeg auf dunklem Tisch, Papierton, Randschatten, feines Korn; Ergebnis Feld 0–1 in 18 x 24 mm bei PMM"""
    b = Blatt(100 + i, 214 - 4 * (i % 4)); BILDER[i](b); R_ = np.random.default_rng(i); a = np.asarray(b.im, float) / 255; no = lambda s: (lambda n: (n - n.mean()) / n.std())(gaussian_filter(R_.normal(size=(H // 8, W // 8)), s)); g = np.asarray(Image.fromarray((no(9) * .5 + no(2.5) * .22).astype(np.float32)).resize((W, H), Image.BICUBIC)); yy, xx = np.mgrid[0:H, 0:W]; ra = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / K; a = a * (1 + .030 * g) * (1 - .20 * np.exp(-ra / .55)); f = .925; im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).resize((round(W * f), round(H * f)), Image.LANCZOS); m = Image.new('L', im.size, 255); q = R_.uniform(-.7, .7); T = Image.new('L', (W, H), 34); s_ = Image.new('L', (W, H), 0); o = ((W - im.width) // 2, round((H - im.height) * .36)); s_.paste(255, (o[0] + 8, o[1] + 12, o[0] + im.width + 8, o[1] + im.height + 12)); T = Image.composite(Image.new('L', (W, H), 14), T, s_.filter(ImageFilter.GaussianBlur(9)).point(lambda v: v * .8)); T.paste(im.rotate(q, Image.BICUBIC, expand=False), o, m.rotate(q, Image.BICUBIC))
    d = ImageDraw.Draw(T); y = H - 1.05 * K; [d.rectangle([(1.1 + j * .8) * K, y, (1.9 + j * .8) * K, y + .42 * K], fill=30 + 24 * j) for j in range(9)]; d.text((16.9 * K, y + .5 * K), str(417 + i), font=F(MONO, .82), fill=205, anchor='rs')
    a = np.asarray(T.resize((18 * PMM, 24 * PMM), Image.LANCZOS), float) / 255; a = gaussian_filter(a, .45); return np.clip(a + .012 * gaussian_filter(R_.normal(size=a.shape), .7), 0, 1)
def film():
    """35-mm-Streifen waagerecht: Zeile 0 = obere Kante; RGBA, Alpha = Lochung"""
    B_, H_ = round(TEIL * PMM) * N_BILD, 35 * PMM; T = round(TEIL * PMM); A = np.full((H_, B_), .035); R_ = np.random.default_rng(5); A += .010 * gaussian_filter(R_.normal(size=A.shape), (1, 40)) * 6
    for i in range(N_BILD): a = aufnahme(i); x = i * T + (T - a.shape[1]) // 2; y = round(5.5 * PMM); m = np.ones_like(a); rr = round(.5 * PMM); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; q = np.hypot(np.maximum(0, np.maximum(rr - xx, xx - (a.shape[1] - 1 - rr))), np.maximum(0, np.maximum(rr - yy, yy - (a.shape[0] - 1 - rr)))); m = np.clip(rr - q + .5, 0, 1); A[y:y + a.shape[0], x:x + a.shape[1]] = A[y:y + a.shape[0], x:x + a.shape[1]] * (1 - m) + a * m; print(i, BILDER[i].__name__, round(float(a.mean()), 2))
    im = Image.fromarray(np.clip(A * 255, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); kl = ImageFont.truetype('font_BarlowCondensed-SemiBold.ttf', round(1.62 * PMM))
    for i in range(N_BILD):
        x = i * T; n = 417 + i; d.text((x + T * .5, 1.02 * PMM), str(n), font=kl, fill=178, anchor='mm'); d.text((x + T * .5, 34.0 * PMM), 'SICHERHEITSFILM' if i % 2 == 0 else f'{n}A', font=kl, fill=150, anchor='mm'); d.polygon([(x + T * .68, .62 * PMM), (x + T * .68, 1.46 * PMM), (x + T * .72, 1.04 * PMM)], fill=165)
    s = 4; lo = Image.new('L', (T * s, H_ * s), 255); d = ImageDraw.Draw(lo); p = TEIL / 4        # Lochung: 1,98 x 2,8 mm, Ecken 0,5 mm
    for k in range(4):
        for yo in (2.01, 35 - 2.01 - 2.8): x = (p * (k + .5) - .99) * PMM * s; d.rounded_rectangle([x, yo * PMM * s, x + 1.98 * PMM * s, (yo + 2.8) * PMM * s], .5 * PMM * s, fill=0)
    al = np.tile(np.asarray(lo.resize((T, H_), Image.LANCZOS)), (1, N_BILD)); a = np.asarray(im); ring = np.clip(gaussian_filter(255. - al, 2.2) / 255 * 2, 0, 1) * (al / 255.); a = np.clip(a + 46 * ring, 0, 255).astype(np.uint8); Image.fromarray(np.dstack([a, a, a, al])).save('d_film.png', optimize=True); print('d_film.png', im.size)
def schild(n, w, h, gross, klein=None, bg='#e9e6dc'):
    """Emailleschild mit schwarzer Nummer"""
    s = 3; im = Image.new('RGB', (w * s, h * s), bg); d = ImageDraw.Draw(im); f = ImageFont.truetype('font_BarlowCondensed-SemiBold.ttf', round(gross * h * s)); d.text((w * s / 2, h * s * (.575 if klein else .5)), str(n), font=f, fill='#121315', anchor='mm'); r = round(.055 * h * s); d.rounded_rectangle([r, r, w * s - r, h * s - r], .10 * h * s, outline='#121315', width=round(.022 * h * s))
    if klein: g = ImageFont.truetype('font_BarlowCondensed-SemiBold.ttf', round(.115 * h * s)); d.text((w * s / 2, h * s * .185), klein, font=g, fill='#121315', anchor='mm')
    return im.resize((w, h), Image.LANCZOS)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'bogen':
        c = 8; B = [Image.fromarray((aufnahme(i) * 255).astype(np.uint8)).resize((234, 312), Image.LANCZOS) for i in range(N_BILD)]; S = Image.new('L', (c * 240, 3 * 318)); [S.paste(b, (i % c * 240, i // c * 318)) for i, b in enumerate(B)]; S.save('d_bogen_film.jpg', quality=90)
    else:
        film(); schild(2165, 1120, 560, .68, 'SICHERUNGSVERFILMUNG').save('d_schild.png'); G = Image.new('RGB', (20 * 160, 20 * 80)); [G.paste(schild(1745 + i, 160, 80, .88), (i % 20 * 160, i // 20 * 80)) for i in range(400)]; G.save('d_zahlen.png')
