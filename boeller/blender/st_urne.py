"""Station Wahlurne: Schweizer Abstimmung. Weiße Urne mit Metalldeckel, Schlitz und Schloss auf einem Holztisch, dahinter eine Tischfahne; der Stimmzettel gleitet mit zettel 0 → 1 in den Schlitz.
Nahaufnahme: Blickpunkt und Abstand stehen in ziel und abstand, der Tisch reicht bis zum Boden."""
from st_tafel_teile import *
from g_teile import _map, _rau, _bump, _mal, _misch
from SB import holz
HT = .74                                         # Tischhöhe
BU, TU, HU, NEIG = .36, .27, .36, 11.            # Urne: Breite, Tiefe, Höhe hinten; Deckel nach vorn geneigt
HM = HU - TU / 2 * math.tan(math.radians(NEIG))  # Deckelhöhe in der Mitte (Schlitz)
BZ, HZ, SB_, SD = .200, .262, .226, .0125        # Zettel, Schlitz (Breite, Tiefe)
YF, ZFU, FQ = .235, .505, .255                   # Fahne: Tiefe hinter der Mitte, Unterkante über dem Tisch, Kantenlänge

def zettelbild(px=14000):
    """Vorderseite: Überschrift und Piktogramm eines durchgestrichenen Böllers"""
    W, H = round(BZ * px), round(HZ * px); im = Image.new('RGB', (W, H), hexrgb('#f8f5ec')); mm = px / 1000; tinte, rot = hexrgb('#17181b'), hexrgb('#c4121e'); d = ImageDraw.Draw(im); cx = W / 2
    d.text((cx, 34 * mm), 'STIMMZETTEL', font=pil_font('font_IT800.ttf', 25.0 * mm), fill=tinte, anchor='ms'); d.rectangle([16 * mm, 43 * mm, W - 16 * mm, 44.4 * mm], fill=tinte)
    # Böller: schräger Zylinder mit Banderolen und Lunte
    k = Image.new('RGBA', (W, W), (0, 0, 0, 0)); e = ImageDraw.Draw(k); c = W / 2; b, h = 18.5 * mm, 42 * mm; t = tinte + (255,); w_ = hexrgb('#f8f5ec') + (255,)
    o_ = 3 * mm; e.rounded_rectangle([c - b, c - h + o_, c + b, c + h + o_], 2.6 * mm, fill=t); [e.rectangle([c - b, c + o_ + q * (h - 8.6 * mm) - 1.5 * mm, c + b, c + o_ + q * (h - 8.6 * mm) + 1.5 * mm], fill=w_) for q in (-1, 1)]
    P = [(c + (11 * math.sin(s_ * 3.4) * s_) * mm, c - h + o_ + (1 - 27 * s_) * mm) for s_ in np.linspace(0, 1, 90)]; [e.ellipse([x - 2.7 * mm, y - 2.7 * mm, x + 2.7 * mm, y + 2.7 * mm], fill=t) for x, y in P]
    k = k.rotate(-38, resample=Image.BICUBIC, center=(c, c)); my = 150 * mm; im.paste(k, (0, round(my - c)), k); R_, s_ = 83 * mm, 12.5 * mm; o = Image.new('L', (W, H), 0); e = ImageDraw.Draw(o); e.ellipse([cx - R_, my - R_, cx + R_, my + R_], fill=255); e.ellipse([cx - R_ + s_, my - R_ + s_, cx + R_ - s_, my + R_ - s_], fill=0); a = math.radians(45); r_ = R_ - s_ / 2
    # heller Saum trennt den Strich vom schwarzen Böller
    q = (r_ * math.cos(a), r_ * math.sin(a)); d.line([(cx - q[0] * .86, my - q[1] * .86), (cx + q[0] * .86, my + q[1] * .86)], fill=hexrgb('#f8f5ec'), width=round(s_ * 1.34)); e.line([(cx - q[0], my - q[1]), (cx + q[0], my + q[1])], fill=255, width=round(s_)); im.paste(rot, mask=o); im = im.resize((W // 2, H // 2), Image.LANCZOS); W, H = im.size
    r = np.random.default_rng(2); n = gaussian_filter(r.normal(size=(H // 3 + 1, W // 3 + 1)), 1.6); n = np.kron(n / n.std(), np.ones((3, 3)))[:H, :W]; return np.clip(np.asarray(im, np.float32) / 255 * (1 + .012 * n[..., None]), 0, 1)
def frontbild(px=12000):
    W, H = round(.30 * px), round(.155 * px); mm = px / 1000; im = Image.new('RGB', (W, H), hexrgb('#1a1c1f')); ma = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); dm = ImageDraw.Draw(ma); cx = W / 2; q = 37 * mm; y0 = 15 * mm; dm.rounded_rectangle([cx - q, y0, cx + q, y0 + 2 * q], 5 * mm, fill=255); d.rectangle([cx - q - 9, y0 - 9, cx + q + 9, y0 + 2 * q + 9], fill=hexrgb('#c8141f')); d.rounded_rectangle([cx - q, y0, cx + q, y0 + 2 * q], 5 * mm, fill=hexrgb('#c8141f')); w_ = 2 * q; a, l = w_ * 6 / 32, w_ * 20 / 32; c = y0 + q
    d.rectangle([cx - a / 2, c - l / 2, cx + a / 2, c + l / 2], fill=(255, 255, 255)); d.rectangle([cx - l / 2, c - a / 2, cx + l / 2, c + a / 2], fill=(255, 255, 255)); f = pil_font('font_IT800.ttf', 36.5 * mm); dm.text((cx, 135 * mm), 'ABSTIMMUNG', font=f, fill=255, anchor='ms'); im, ma = (q_.resize((W // 2, H // 2), Image.LANCZOS) for q_ in (im, ma)); return np.asarray(im, np.float32) / 255, np.asarray(ma, np.float32) / 255
def fahnenbild(n=640):
    im = Image.new('RGB', (n, n), hexrgb('#b90f1b')); d = ImageDraw.Draw(im); a, l = n * 6 / 32, n * 20 / 32; c = n / 2; d.rectangle([c - a / 2, c - l / 2, c + a / 2, c + l / 2], fill=(250, 250, 250)); d.rectangle([c - l / 2, c - a / 2, c + l / 2, c + a / 2], fill=(250, 250, 250)); return np.asarray(im, np.float32) / 255

class Wahlurne(Station):
    masse = (.96, .60, HT + .80); ziel = (0, 0, HT + .345); abstand = 1.86
    WERTE = {'zettel': 0.}; dauer = 3.
    def bau(s):
        s.tisch(); s.urne(); s.fahne()
        # Zettel als feines Netz; die Punkte setzt stell()
        nx, nz = 24, 40; u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); s.u, s.v = u.ravel(), v.ravel(); F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
        m = print_mat('stimmzettel', zettelbild(), .62, 0.); nt, b = nodes(m); t = b.inputs['Base Color'].links[0].from_socket; k = K(nt); hin = nt.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing']; nt.links.new(k.mix(hin, t, '#f3f0e6'), b.inputs['Base Color']); nt.links.new(k.v('SCALE', k.mix(hin, t, '#f3f0e6'), .16), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; m.cycles.emission_sampling = 'NONE'        # Papier lässt etwas Licht durch
        s.zettel = s.an(meshob('stimmzettel', np.zeros((len(s.u), 3)), F, [[(s.u[i], s.v[i]) for i in f] for f in F], [0] * len(F), [m], True)); s.mov = []; s.vals = []
    def tisch(s):
        h = holz('tisch_holz', '#b98a55', '#8a5f35', (2.2, 26, 26), .38, .25, .0006); hz = holz('tisch_bein', '#b08250', '#83582f', (26, 26, 2.2), .42, .2, .0006); B, T = .94, .58; b = Bau('tisch'); n = 5; t = T / n
        for i in range(n): platte(b, B, t - .0012, .030, .004, h, (0, -T / 2 + (i + .5) * t, HT - .030), .0022, 3, 2)
        b.box((B - .10, .022, .075), (0, -T / 2 + .055, HT - .0685), h, .002); b.box((B - .10, .022, .075), (0, T / 2 - .055, HT - .0685), h, .002); [b.box((.022, T - .13, .075), (x * (B / 2 - .055), 0, HT - .0685), hz, .002) for x in (-1, 1)]
        for x in (-1, 1):
            for y in (-1, 1): b.box((.055, .055, HT - .0305), (x * (B / 2 - .045), y * (T / 2 - .045), (HT - .0305) / 2), hz, .004)
        s.an(glaetten(b.fertig(), 35))
    def urne(s):
        weiss, alu, dunkel, stahl = lack('urne_weiss', '#e9eaea', .42, 0., .04), metall('urne_alu', '#c9cdd0', .33, 'x', .05), M('urne_dunkel', '#08090a', .7), metall('urne_stahl', '#aeb3b7', .24, 'x', .05); b = Bau('urne'); z = HT; tn = math.tan(math.radians(NEIG)); hv = lambda y: z + HU + (y - TU / 2) * tn - .022      # Oberkante des Korpus unter dem Deckel
        platte(b, BU - .016, TU - .016, .010, .012, dunkel, (0, 0, z + .0005), .001)                                              # Schattenfuge am Boden
        prof = [(.004, .010), (.0012, .0112), (0, .014)]; R_, n = .016, 6; N_ = 4 * (n + 1); V = []
        for e, h in prof: P = rr(BU - 2 * e, TU - 2 * e, R_ - e, n); V.append(np.stack([P[:, 0], P[:, 1], np.full(N_, z + h)], 1))
        P = rr(BU, TU, R_, n); V.append(np.stack([P[:, 0], P[:, 1], hv(P[:, 1])], 1)); J = len(V); b.add(np.concatenate(V), [(j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i) for j in range(J - 1) for i in range(N_)] + [tuple(range(N_))[::-1]], weiss, True)
        # Deckel: geneigte Aluplatte mit echtem Schlitz, in eigener Lage gebaut (Ursprung = Schlitzmitte auf der Deckelfläche)
        s.zs = z + HU - TU / 2 * tn; X0 = b.X; b.X = Matrix.Translation((0, 0, s.zs)) @ Matrix.Rotation(math.radians(NEIG), 4, 'X'); L = TU / math.cos(math.radians(NEIG)); W_, L_, d = BU + .012, L + .012, .022; a = .0035
        o = lambda e, h: np.array([(x, y, h) for x, y in rr(W_ - 2 * e, L_ - 2 * e, .021 - e, 8)]); i_ = lambda e, h: np.array([(x, y, h) for x, y in rr(SB_ + 2 * e, SD + 2 * e, SD / 2 + e, 8)]); ringe = [i_(0, -d), o(.0, -d), o(0, -a), o(a * .3, -a * .3), o(a, 0), i_(.0165, 0), i_(.0160, .0022), i_(.0145, .0030), i_(.0035, .0030), i_(.0010, .0022), i_(0, 0), i_(0, -d)]; N_ = len(ringe[0]); F = [(j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i) for j in range(len(ringe) - 1) for i in range(N_)]; V = np.concatenate(ringe)
        b.add(V, [f for f in F if not 5 * N_ <= f[0] < 9 * N_], alu, True); b.add(V, [f for f in F if 5 * N_ <= f[0] < 9 * N_], stahl, True)
        [schraube(b, (x * (W_ / 2 - .020), y * (L_ / 2 - .020), 0), .0058, stahl, dunkel, (0, 0, 1), .4 + x + 2 * y) for x in (-1, 1) for y in (-1, 1)]; b.X = X0
        # Lasche mit Vorhängeschloss vorn in der Mitte
        yv = -TU / 2; zl = hv(yv) - .012; b.box((.034, .0030, .056), (0, yv - .0035, zl - .008), stahl, .001); b.box((.040, .008, .014), (0, yv - .0045, zl + .018), stahl, .002); ms = messing(); zo = zl - .024; [b.zyl((x, yv - .001, zo + .004), (x, yv - .0075, zo + .004), .0045, stahl, 16) for x in (0,)]
        b.zug([(-.0105, yv - .0125, zo - .026), (-.0105, yv - .0125, zo - .008)] + [(-.0105 * math.cos(q), yv - .0125, zo - .008 + .0115 * math.sin(q)) for q in np.linspace(0, math.pi, 14)[1:-1]] + [(.0105, yv - .0125, zo - .008), (.0105, yv - .0125, zo - .026)], .0026, stahl, 12); b.box((.038, .0150, .030), (0, yv - .0125, zo - .036), ms, .0030); b.dreh([(.0052, 0), (.0052, .0006), (.0040, .0010), (0, .0010)], (0, yv - .0200, zo - .036), stahl, 24, (0, -1, 0)); b.box((.0014, .0006, .0050), (0, yv - .0212, zo - .036), dunkel)
        # Griffe seitlich
        for x in (-1, 1): X = x * BU / 2; b.zug([(X, -.045, z + .215), (X + x * .020, -.045, z + .215), (X + x * .026, -.039, z + .215), (X + x * .026, .039, z + .215), (X + x * .020, .045, z + .215), (X, .045, z + .215)], .0048, stahl, 14); [b.dreh([(.011, 0), (.011, .002), (.0095, .003), (0, .003)], (X, y, z + .215), stahl, 20, (x, 0, 0)) for y in (-.045, .045)]
        s.an(glaetten(b.fertig(), 32)); A, ma = frontbild(); m = print_mat('urne_druck', A, .42, 0.); nt, b_ = nodes(m); q_ = nt.nodes.new('ShaderNodeTexImage'); q_.image = img_to_blender(ma, 'urne_maske', 'Non-Color'); q_.extension = 'EXTEND'; nt.links.new(q_.outputs[0], b_.inputs['Alpha']); y = yv - .0006; zu = z + .030; s.an(uvflaeche('urne_druck', [(-.15, y, zu), (.15, y, zu), (.15, y, zu + .155), (-.15, y, zu + .155)], m))
    def fahne(s):
        chrom = metall('fahne_chrom', '#d4d7da', .16, 'x', .03); b = Bau('fahnenmast'); y, z = YF, HT; b.dreh([(0, .0005), (.050, .0005), (.052, .002), (.052, .008), (.048, .011), (.014, .014), (.0085, .020), (.0062, .030), (.0045, .034), (.0045, ZFU + FQ + .030), (0, ZFU + FQ + .030)], (0, y, z), chrom, 48); b.dreh([(0, -.004), (.006, -.002), (.0095, .006), (.006, .015), (0, .018)], (0, y, z + ZFU + FQ + .030), messing(), 28)
        zb = z + ZFU + FQ + .006; b.zyl((-FQ / 2 - .010, y - .012, zb), (FQ / 2 + .010, y - .012, zb), .0032, chrom, 18); [b.dreh([(0, -.001), (.0048, 0), (.0058, .004), (.0040, .008), (0, .009)], (x * (FQ / 2 + .010), y - .012, zb), messing(), 20, (x, 0, 0)) for x in (-1, 1)]; b.box((.012, .018, .010), (0, y - .006, zb), chrom, .002); s.an(glaetten(b.fertig(), 35))
        n = 48; V, F, UV = [], [], []
        for j in range(n + 1):
            for i in range(n + 1): u, v = i / n, j / n; f = v ** .7; V.append(((u - .5) * FQ * (1 - .035 * f), y - .012 - .0042 + (.0085 * math.sin(u * 13.2 + .5) + .0035 * math.sin(u * 23 + v * 3)) * f - .004 * f, zb - .001 - v * FQ * (1 - .012 * abs(u - .5)) ))
        for j in range(n):
            for i in range(n): F.append((j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1)); UV.append([(i / n, 1 - j / n), (i / n, 1 - (j + 1) / n), ((i + 1) / n, 1 - (j + 1) / n), ((i + 1) / n, 1 - j / n)])
        m = print_mat('fahne_ch', fahnenbild(), .7, 0., .10, 0., 900); nt, b_ = nodes(m); b_.inputs['Sheen Weight'].default_value = .3; s.an(meshob('fahne', V, F, UV, [0] * len(F), [m], True))
    def stell(s, zettel):
        """0 … 0,6 schwebt heran und richtet sich aus, 0,6 … 1 gleitet senkrecht durch den Schlitz bis ganz in die Urne"""
        k = cl(zettel); a = ss(0, .6, k); g = cl((k - .6) / .4); u0 = s.zs + lerp(.40, .030, a) - g * (HZ + .030 + .030); x0 = .030 * math.sin(2.4 * (1 - a)) * (1 - a); y0 = -.11 * (1 - a) ** 1.5; kipp = math.radians(-15) * (1 - a) ** 1.3; roll = math.radians(7) * (1 - a) * math.cos(3. * a)
        x, h = (s.u - .5) * BZ, s.v * HZ; frei = np.clip((h - (s.zs + .012 - u0)) / .13, 0, 1); frei = frei * frei * (3 - 2 * frei); ph = 5.2 * k
        w = (.0070 * np.sin(h * 21 - ph * 2.1 + x * 5) + .0042 * np.sin(x * 26 + ph) * (.4 + h / HZ)) * frei * (1 - .55 * a) + .010 * (1 - a) * (x / .1) ** 2          # Wellen; am Schlitz und darunter ganz glatt
        X, Y, Z = x, w, h + 0.; c, s_ = math.cos(kipp), math.sin(kipp); Y, Z = Y * c - Z * s_, Y * s_ + Z * c; c, s_ = math.cos(roll), math.sin(roll); zm = HZ / 2; X, Z = X * c - (Z - zm) * s_, X * s_ + (Z - zm) * c + zm
        s.zettel.data.vertices.foreach_set('co', np.stack([X + x0, Y + y0, Z + u0], 1).astype(np.float32).ravel()); s.zettel.data.update(); s.zettel.data.update_tag()
    def probe(s, t): return {'zettel': .6 * s5(-.35, 1.95, t) + .4 * s5(2.18, 2.74, t)}
