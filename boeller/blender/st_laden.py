"""Station „Laden“: kleiner deutscher Feuerwerksladen, genau symmetrisch; zwei Stahlrollläden rauschen vor den vollen Schaufenstern herunter („2020/21“, „2021/22“).
Stellgrößen: links, rechts 0 … 1 (0 = im Kasten, 1 = auf der Bank), licht_links, licht_rechts 1 … 0 (Schaufenster), licht 1 … 0 (Leuchtschrift und Tür; dämpft alles),
wucht_links, wucht_rechts −1 … 1 (Klappern der Lamellen nach dem Aufschlag). Beispielablauf 4,3 s, Aufschläge genau bei 2,6 und 3,6 s."""
from st_laeden_teile import *
from g_teile import _map, _rau, _bump, _misch, _bereich
XA, XB = .59, 2.33                        # Fenster (|x|)
ZB, ZF0, ZF1, ZK1 = .655, .62, 2.30, 2.61 # Bank, Fenster unten, oben (= Unterkante Kasten), Kasten oben
PL, NL_, HE_ = .075, 24, .085             # Lamellenteilung, Anzahl, Höhe der Endleiste
YR, HUB = -.044, ZF1 - ZB                 # Ebene des Rollladens, Weg der Endleiste
def fall(t, auf, dauer=.80):
    """Wert 0 … 1: kurzer Ruck beim Lösen, freier Fall, Aufschlag genau bei auf, ein kurzes Nachfedern (gut 3 cm)"""
    a = t - (auf - dauer); r = .014 * s5(-.26, -.10, a)
    if a <= 0: return r
    if a < dauer: return .014 + .986 * (a / dauer) ** 2.15
    q = (t - auf) / .15; return 1 - .020 * 4 * q * (1 - q) if q < 1 else 1.
def klappern(t, auf, dauer=.80):
    """Wert −1 … 1: leichtes Rattern im Fall, kräftiger Schlag beim Aufsetzen, rasch gedämpft"""
    a = t - (auf - dauer); b = t - auf
    if a <= 0: return 0.
    return .22 * (a / dauer) ** 2 * math.sin(TAU * 13 * a) if b < 0 else math.exp(-b / .10) * math.cos(TAU * 11 * b) if b < .8 else 0.
_RW = .088; _ZW = 2.475; _YW = YR - _RW   # Wickel im Kasten
_W = np.linspace(0, TAU * 5.2, 700); _R = _RW - .0105 * _W / TAU; _S = np.concatenate([[0], np.cumsum((_R[1:] + _R[:-1]) / 2 * np.diff(_W))])
def bahn_(z):
    """Ort (y, z) und Kippwinkel einer Lamelle, z = Höhe entlang der Bahn; oberhalb von _ZW läuft sie auf den Wickel"""
    if z <= _ZW: return YR, z, 0.
    w = float(np.interp(z - _ZW, _S, _W)); r = _RW - .0105 * w / TAU; return _YW + r * math.cos(w), _ZW + r * math.sin(w), w

def stencil(txt, B, H, zm, breit, px=1000, seed=1):
    """Lack auf den Lamellen: R = Schablonenschrift (weiß, mit Stegen und feinem Sprühnebel), G = Schmutz und Laufspuren. B × H in m, zm = Mitte der Schrift über der Unterkante"""
    W, Hh = round(B * px), round(H * px); im = Image.new('L', (W, Hh), 0); d = ImageDraw.Draw(im); f = font(IT8, 1000); sp = -.012; lu = lambda c: .055 if c == '/' else 0.; w1 = sum(f.getlength(c) / 1000 + 2 * lu(c) for c in txt) + sp * (len(txt) - 1); g = breit * px / w1; f = font(IT8, round(g)); x = W / 2 - breit * px / 2; y = Hh - zm * px + g * .3635
    for c in txt:
        l = f.getlength(c) + 2 * lu(c) * g; x += lu(c) * g; d.text((x, y), c, font=f, fill=255, anchor='ls'); bb = d.textbbox((x, y), c, font=f, anchor='ls'); m = (bb[0] + bb[2]) / 2; st = g * .042
        if c in '02': d.rectangle([m - st / 2, y - g * .80, m + st / 2, y + g * .05], fill=0)
        if c == '1': d.rectangle([bb[0] - 4, y - g * .235 - st / 2, bb[2] + 4, y - g * .235 + st / 2], fill=0)
        x += l - lu(c) * g + sp * g
    A = np.asarray(im, np.float32) / 255; r = rng(seed); n = gaussian_filter(r.normal(size=(Hh // 4 + 1, W // 4 + 1)), 1.1); n /= n.std(); n = zoom(n, 4, order=1)[:Hh, :W]; M_ = gaussian_filter(A, 1.0); neb = gaussian_filter(A, 9) * .10; q = np.clip(M_ * (1 - .10 * np.clip(n - .9, 0, 1.2)) + neb * (1 - M_), 0, 1)
    v = gaussian_filter(r.normal(size=(Hh // 6 + 1, W // 6 + 1)), (26, .9)); v /= abs(v).max(); v = zoom(v, 6, order=1)[:Hh, :W]; v2 = gaussian_filter(r.normal(size=(Hh // 6 + 1, W // 6 + 1)), (9, 14)); v2 /= abs(v2).max(); v2 = zoom(v2, 6, order=1)[:Hh, :W]; G = np.clip(.45 + .17 * v + .30 * v2, 0, 1)
    k = (np.arange(Hh)[::-1] / px) % PL / PL; G = np.clip(G + .20 * (np.clip((.16 - k) / .16, 0, 1) ** 2)[:, None], 0, 1); return np.stack([q, G, 0 * q], 2)
def lamellen_mat(name, A):
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(A, name, 'Non-Color'); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; sc = N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0], sc.inputs[0]); c = _misch(nt, sc.outputs[1], '#7f8a93', '#4c545c'); L.new(_misch(nt, sc.outputs[0], c, '#ffffff'), b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = srgb('#fff4e4'); em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = .10; L.new(sc.outputs[0], em.inputs[0]); L.new(em.outputs[0], b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'
    me = N.new('ShaderNodeMapRange'); L.new(sc.outputs[0], me.inputs[0]); me.inputs[3].default_value, me.inputs[4].default_value = .42, .0; L.new(me.outputs[0], b.inputs['Metallic']); ro = N.new('ShaderNodeMath'); ro.operation = 'MULTIPLY_ADD'; ro.inputs[1].default_value = .20; ro.inputs[2].default_value = .27; L.new(sc.outputs[1], ro.inputs[0]); rr = N.new('ShaderNodeMath'); rr.operation = 'MAXIMUM'; L.new(ro.outputs[0], rr.inputs[0]); L.new(_bereich(nt, sc.outputs[0], .2, .8, 0, .52), rr.inputs[1]); L.new(rr.outputs[0], b.inputs['Roughness']); L.new(_bump(nt, _rau(nt, _map(nt, (3, 40, 40)), 6, 4, .3, .7), .10, .002), b.inputs['Normal']); return m
def lamelle_netz(name, k, x0, x1, m, ms, mp):
    """eine Lamelle: vorn gewölbt, oben der Falz mit Lichtschlitz; Ursprung in ihrer Mitte"""
    n = 9; z = np.linspace(0, 1, n); zb = PL * .885; P = [(-.0095 * math.sin(math.pi * (.06 + .88 * q)) ** .75 - .0012, q * zb) for q in z]; h0 = -PL / 2; V, F, UV, MI = [], [], [], []; Hh = PL * NL_; u = lambda x: (x - x0) / (x1 - x0)
    for y_, z_ in P: V += [(x0, y_, z_ + h0), (x1, y_, z_ + h0)]
    for i in range(n - 1): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)); v0, v1 = (k * PL + P[i][1]) / Hh, (k * PL + P[i + 1][1]) / Hh; UV.append([(0, v0), (1, v0), (1, v1), (0, v1)]); MI.append(0)
    def fl(y0, z0, y1, z1, mi): b = len(V); V.extend([(x0, y0, z0 + h0), (x1, y0, z0 + h0), (x1, y1, z1 + h0), (x0, y1, z1 + h0)]); F.append((b, b + 1, b + 2, b + 3)); UV.append([(0, 0)] * 4); MI.append(mi)
    yo = P[-1][0]; fl(yo, zb, .0015, zb, 1); fl(.0015, zb, .0015, PL * .925, 1); fl(.0014, PL * .925, .0014, PL * .975, 2); fl(.0015, PL * .975, .0015, PL * 1.0, 1); fl(.0015, PL, .0045, PL, 1); fl(.0045, PL, .0045, 0, 1); fl(.0045, 0, P[0][0], 0, 1)
    o = meshob(name, V, F, UV, MI, [m, ms, mp]); o.data.polygons.foreach_set('use_smooth', [i < n - 1 for i in range(len(F))]); return o

def strahlen(a, x, y, r, c, c2, n=24, w=1.6):
    for i in range(n): an = TAU * i / n; r0, r1 = r * .30, r * (1. if i % 2 == 0 else .70); a.line([(x + r0 * math.cos(an), y + r0 * math.sin(an)), (x + r1 * math.cos(an), y + r1 * math.sin(an))], c, w); a.ell(x + (r1 + w) * math.cos(an), y + (r1 + w) * math.sin(an), w * .9, w * .9, c2)
def packbilder():
    """frei erfundene, markenlose Packungen: (Bild vorn, Seitenfarbe, B, H, T)"""
    O = {}
    def neu(n, w, h, d, bg, fg, txt, zeile, st1, st2, band):
        a = Art(w, h, bg, 2); a.rect(0, h * .66, w, h * .34, band); strahlen(a, w / 2, h * .33, min(w * .42, h * .29), st1, st2, 24, h * .012); g = min(h * .19, fit(a, txt, w * .86, sp=0)); a.text(w / 2, h * .80 + g * .15, txt, g, fg, IT8, 'ms'); a.text(w / 2, h * .925, zeile, h * .062, fg, IT6, 'ms'); a.rect(w * .03, h * .03, w * .10, h * .10, '#ffffff', h * .01); a.text(w * .08, h * .105, 'F2', h * .065, '#1b1b1f', IT8, 'ms'); O[n] = (print_mat('pack_' + n, a, .34, .35), M('packs_' + n, bg, .4, coat=.3), w / 1000, h / 1000, d / 1000)
    neu('batt1', 330, 270, 220, '#1d3f9a', '#ffffff', 'BATTERIE', '36 SCHUSS', '#ffd34a', '#ff7a3c', '#122a6b'); neu('batt2', 330, 270, 220, '#6a1f8f', '#ffffff', 'BATTERIE', '49 SCHUSS', '#ff9de0', '#ffe27a', '#43105f'); neu('batt3', 330, 270, 220, '#0f7a63', '#ffffff', 'BATTERIE', '25 SCHUSS', '#d6ff7a', '#ffffff', '#07493c')
    neu('boell', 200, 150, 120, '#f6e7c4', '#ffffff', 'BÖLLER', '20 STÜCK', '#c4121b', '#d9a441', '#c4121b'); neu('knall', 200, 150, 120, '#f2b51d', '#ffffff', 'BÖLLER', '50 STÜCK', '#b3151c', '#ffffff', '#1c1d22'); neu('vulk', 170, 230, 120, '#ef6a1f', '#ffffff', 'VULKAN', 'GOLDREGEN', '#ffe27a', '#ffffff', '#8f1d12'); neu('rak', 300, 210, 120, '#12305e', '#ffffff', 'RAKETEN', 'SORTIMENT', '#7fd4ff', '#ffd34a', '#c4121b'); return O
def packungen(name, L_, PB):
    """L_: (x, y Vorderkante, z unten, Name, Drehung) → ein Netz"""
    V, F, UV, MI, MA = [], [], [], [], []; W0 = [(0, 0)] * 4
    for x, y, z, n, rz in L_:
        mv, ms, w, h, d = PB[n]
        for m in (mv, ms):
            if m not in MA: MA.append(m)
        f = .004; b = len(V); C, S_ = math.cos(rz), math.sin(rz)
        for (px, py, pz) in [(-w/2+f, 0, f), (w/2-f, 0, f), (w/2-f, 0, h-f), (-w/2+f, 0, h-f), (-w/2, f, 0), (w/2, f, 0), (w/2, f, h), (-w/2, f, h), (-w/2, d, 0), (w/2, d, 0), (w/2, d, h), (-w/2, d, h)]: V.append((x + px * C - py * S_, y + px * S_ + py * C, z + pz))
        for k, (fc, mi) in enumerate((((0, 1, 2, 3), 0), ((4, 5, 1, 0), 0), ((1, 5, 6, 2), 0), ((3, 2, 6, 7), 0), ((4, 0, 3, 7), 0), ((5, 9, 10, 6), 1), ((8, 4, 7, 11), 1), ((7, 6, 10, 11), 1), ((9, 8, 11, 10), 1))): F.append(tuple(b + i for i in fc)); e = f / w, f / h; q = [(e[0], e[1]), (1 - e[0], e[1]), (1 - e[0], 1 - e[1]), (e[0], 1 - e[1]), (0, 0), (1, 0), (1, 1), (0, 1)]; UV.append([q[i] if i < 8 else (.02, .02) for i in fc]); MI.append(MA.index((mv, ms)[mi]))
    return meshob(name, V, F, UV, MI, MA)
def rakete(b, p, d, f1, f2, L_=.95, r=.030, k=1.):
    """Rakete: Stab unten bei p, Richtung d; Hülse mit Banderolen, Spitze, kurze Schnur (nicht angezündet)"""
    p, d = Vector(p), Vector(d).normalized(); X0 = b.X; b.X = X0 @ Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); st = M('raketenstab', '#d9b987', .7); go = M('raketengold', '#e0b04a', .28, metal=.8); lh = L_ - .33 * k; b.box((.0095, .0095, lh + .20 * k), (0, r + .006, (lh + .20 * k) / 2), st)
    b.dreh([(0, lh), (r * .9, lh), (r, lh + .004), (r, lh + .235 * k), (0, lh + .235 * k)], (0, 0, 0), f1, 22); [b.dreh([(r + .0012, z0), (r + .0012, z1)], (0, 0, 0), m, 22) for z0, z1, m in ((lh + .022 * k, lh + .036 * k, go), (lh + .075 * k, lh + .150 * k, f2), (lh + .190 * k, lh + .204 * k, go))]; b.dreh([(r * 1.22, lh + .234 * k), (r * 1.18, lh + .240 * k), (r * .55, lh + .295 * k), (.002, lh + .335 * k), (0, lh + .335 * k)], (0, 0, 0), f2, 22); b.X = X0

class LadenDE(Station):
    masse = (5.15, 3.9, 4.80); ziel = (0, 0, 2.18); WERTE = {'links': 0., 'rechts': 0., 'licht_links': 1., 'licht_rechts': 1., 'licht': 1., 'wucht_links': 0., 'wucht_rechts': 0.}; dauer = 4.3
    def bau(s):
        B, HE, T_, W = 5.0, 3.62, 2.6, 38; pu = putz_lokal('laden_putz', '#dccfb4', '#cdbf9f', '#a5977b'); so = M('laden_sockel', '#54565b', .8, bump=.35, bscale=34); an = M('laden_anthrazit', '#2b2f35', .34, metal=.35, coat=.25); al = M('laden_alu', '#bcc3c8', .34, metal=.55, noise=.06, nscale=9); s.al, s.an_ = al, an; W0 = [(-XB, -XA), (XA, XB)]
        b = Bau('laden_mauer'); wand(b, B, HE, [(-XB, -XA, ZF0, ZF1), (-.45, .45, .10, 2.30), (XA, XB, ZF0, ZF1)], pu); [b.box((.24, T_ - .25, HE), (q * (B / 2 - .12), .245 + (T_ - .25) / 2, HE / 2), pu) for q in (-1, 1)]; b.box((B, .06, HE), (0, T_ + .031, HE / 2), pu)
        t = math.tan(math.radians(W)); zf = HE + T_ / 2 * t; [b.prisma([(.245, HE - .001), (T_, HE - .001), (T_ / 2, HE + (T_ / 2 - .245) * t)], q * (B / 2 - .24), q * B / 2, pu, 'x') for q in (-1, 1)]
        [b.box((B / 2 + .02 - .50, .10, .36), (q * (.50 + (B / 2 + .02 - .50) / 2), -.028, .18), so, .010) for q in (-1, 1)]; b.box((1.20, .44, .095), (0, -.30, .0476), M('laden_stufe', '#8b8c8e', .7, bump=.3, bscale=50), .012); s.an(b.fertig())
        s._dach(B, HE, T_, W, zf)
        # Fensterrahmen (Aluminium, dunkel), Glas, Fensterbänke
        b = Bau('laden_rahmen')
        for a, c in W0:
            q = .050
            for x_ in (a + q / 2, c - q / 2): b.box((q, .09, ZF1 - ZF0), (x_, .115, (ZF0 + ZF1) / 2), an, .005)
            for z_ in (ZF0 + q / 2, ZF1 - q / 2): b.box((c - a - 2 * q + .004, .086, q), ((a + c) / 2, .115, z_), an, .005)
            b.box((c - a + .16, .13, .034), ((a + c) / 2, -.050, ZB - .0175), al, .005); b.box((c - a + .16, .008, .06), ((a + c) / 2, -.112, ZB - .032), al, .003); s.an(scheibe(a + .04, c - .04, ZF0 + .04, ZF1 - .04, .1155))
        x0, x1, z0, z1 = -.45, .45, .10, 2.30; q = .055
        for x_ in (x0 + q / 2, x1 - q / 2): b.box((q, .10, z1 - z0), (x_, .115, (z0 + z1) / 2), an, .005)
        b.box((x1 - x0 - 2 * q + .004, .096, q), (0, .115, z1 - q / 2), an, .005); b.box((.90, .20, .024), (0, .10, .112), al, .004); tw, a0, a1 = .778, .132, z1 - q - .007
        for x_ in (-1, 1): b.box((.085, .055, a1 - a0), (x_ * (tw / 2 - .0425), .105, (a0 + a1) / 2), an, .005)
        for z_, h_ in ((a0 + .11, .22), (a1 - .045, .09)): b.box((tw - .17 + .004, .053, h_), (0, .105, z_), an, .005)
        b.zyl((-.300, .020, .95), (-.300, .020, 1.55), .014, al, 16); [b.zyl((-.300, .020, z_), (-.330, .080, z_), .009, al, 10) for z_ in (1.02, 1.48)]; [b.zyl((.392, .070, z_ - .055), (.392, .070, z_ + .055), .010, al, 12) for z_ in (.45, 1.95)]; b.box((.028, .010, .10), (-.349, .073, .86), al, .003)
        s.an(b.fertig()); s.an(scheibe(-.31, .31, a0 + .21, a1 - .08, .106)); s._innen(T_); s._waren(); s._rollladen(al, an); s._schrift(an)
    def _dach(s, B, HE, T_, W, zf):
        """Falzziegel als echte Wellen, Reihe über Reihe; Rinne und Fallrohre"""
        t = math.radians(W); ue = .34; L_ = (T_ / 2 + ue) / math.cos(t); n = 13; e = .06; zi = M('laden_ziegel', '#7a3b2c', .55, coat=.12, bump=.25, bscale=30); zi2 = M('laden_ziegel2', '#6a3225', .55, coat=.12, bump=.25, bscale=30); zk = M('laden_zink', '#9aa2a8', .36, metal=1., noise=.08, nscale=10); we = M('laden_traufe', '#e6e1d4', .5); b = Bau('laden_dach'); nx = 22; bw = (B + 2 * e) / nx; r = rng(5); pf = [(0., .006), (.10, .030), (.20, .034), (.32, .014), (.46, .004), (.72, .004), (.90, .008)]
        for q, y0 in ((1, -ue), (-1, T_ + ue)):
            X0 = b.X; b.X = Matrix.Translation((0, y0, HE - ue * math.tan(t))) @ Matrix.Rotation(q * t, 4, 'X')
            for j in range(n):
                v0, v1 = j * L_ / n, (j + 1.12) * L_ / n; v1 = min(v1, L_ + .01)
                for i in range(nx):
                    xs = -B / 2 - e + i * bw; h = r.uniform(-.0015, .0015); P = [(xs + u * bw, z_ + h) for u, z_ in pf] + [(xs + bw * .998, .006 + h)]; m = len(P); V = [(x, q * v0, z_ + .050) for x, z_ in P] + [(x, q * v1, z_ + .020) for x, z_ in P] + [(x, q * v0, z_ + .028) for x, z_ in P]; F = []
                    for k in range(m - 1): F += [(k, k + 1, m + k + 1, m + k), (2 * m + k, 2 * m + k + 1, k + 1, k)]
                    b.add(V, F if q > 0 else [f[::-1] for f in F], zi if r.random() < .7 else zi2, [True, False] * (m - 1))
            b.box((B + 2 * e - .03, L_ - .02, .05), (0, q * (L_ / 2 + .012), .0), we); b.X = X0
        for i in range(12): x0 = -B / 2 - e + i * (B + 2 * e) / 12; b.zyl((x0, T_ / 2, zf + .045), (x0 + (B + 2 * e) / 12 + (.02 if i < 11 else 0), T_ / 2, zf + .053), .085, zi, 18, .094)
        yr, zr = -ue - .062, HE - ue * math.tan(t) + .015; a = np.linspace(math.pi, TAU, 13); P = [(yr + .062 * math.cos(x), zr + .062 * math.sin(x)) for x in a] + [(yr + .056 * math.cos(x), zr + .056 * math.sin(x)) for x in a[::-1]]; b.prisma(P, -B / 2 - e, B / 2 + e, zk, 'x'); b.zug([(-B / 2 - e, yr - .060, zr + .002), (B / 2 + e, yr - .060, zr + .002)], .008, zk, 8)
        for q in (-1, 1): x_ = q * 2.435; b.zug([(x_, yr, zr - .05), (x_, yr, zr - .11), (x_, yr + .05, zr - .17), (x_, -.115, zr - .34), (x_, -.066, zr - .40), (x_, -.066, zr - .52), (x_, -.066, .42)], .035, zk, 16); [b.box((.092, .07, .022), (x_, -.034, z_), zk, .004) for z_ in (.8, 1.75, 2.72)]; b.prisma([(-ue + .02, HE - (ue - .02) * math.tan(t) - .03), (.0, HE - .03), (.0, HE - .10), (-ue + .02, HE - (ue - .02) * math.tan(t) - .06)], q * (B / 2 - .02) - .02, q * (B / 2 - .02) + .02, we, 'x')
        s.an(b.fertig())
    def _innen(s, T_):
        wa = M('laden_innen', '#dccaa6', .8); bo = M('laden_boden', '#a79f92', .5); re = M('laden_regal', '#e9e4d8', .45, coat=.2); rs = M('laden_schiene', '#c4121b', .4, coat=.3); b = Bau('laden_raum'); y0, yh = .245, 1.42
        for q in (-1, 1):
            xm, bw = q * (XA + XB) / 2, XB - XA + .06; b.box((bw + .10, .03, 2.0), (xm, yh + .015, 1.45), wa); b.box((bw + .10, yh - y0, .03), (xm, (y0 + yh) / 2, 2.375), wa); b.box((bw + .10, yh - y0, .05), (xm, (y0 + yh) / 2, ZF0 - .03), re)
            for x_ in (XA - .05, XB + .05): b.box((.028, yh - y0, 1.9), (q * x_, (y0 + yh) / 2, 1.45), wa)
            for z_ in (1.12, 1.56): b.box((bw - .02, .34, .026), (xm, yh - .18, z_), re, .003); b.box((bw - .02, .010, .040), (xm, yh - .356, z_), rs, .003)
        b.box((1.06, T_ - .35, .04), (0, (y0 + T_ - .1) / 2, .10), bo); b.box((1.06, .03, 2.6), (0, T_ - .12, 1.4), wa); b.box((1.06, T_ - .35, .03), (0, (y0 + T_ - .1) / 2, 2.52), wa)
        for z_ in (.55, .98, 1.41, 1.84): b.box((1.0, .34, .026), (0, T_ - .32, z_), re, .003); b.box((1.0, .010, .040), (0, T_ - .496, z_), rs, .003)
        s.an(b.fertig()); s.leuchten = {}; s.basis = []
        for k, q in (('links', -1), ('rechts', 1)):
            le, w_ = leuchte('laden_led_' + k, '#fff0d8', 6.); b = Bau('laden_led'); b.box((XB - XA - .20, .030, .016), (q * (XA + XB) / 2, .40, 2.345), le); s.an(b.fertig()).visible_shadow = False; xm = q * (XA + XB) / 2
            o, l = s.lampe('AREA', (xm, .27, 2.33), (xm, 1.20, 1.15), 34, (1., .90, .76), 1.45); l.size_y = .12; o.visible_camera = o.visible_glossy = False; o2, l2 = s.lampe('AREA', (xm, .55, 2.33), (xm, -.95, 0.), 46, (1., .86, .66), 1.45); l2.size_y = .14; l2.spread = 1.7; o2.visible_camera = o2.visible_glossy = False
            sp, w2 = leuchte('laden_spalt_' + k, '#ffdca8', 1.); s.leuchten[k] = ([(l, l.energy), (l2, l2.energy)], [(w_, 6.), (w2, 1.0)], sp); s.vals += [(l, 'energy'), (l2, 'energy'), (w_.inputs[1], 'default_value'), (w2.inputs[1], 'default_value')]
        o, l = s.lampe('AREA', (0, .9, 2.48), (0, 1.9, .9), 26, (1., .88, .70), .7); o.visible_camera = o.visible_glossy = False; s.tuerlicht = (l, l.energy); s.vals += [(l, 'energy')]
    def _waren(s):
        PB = packbilder(); L_ = []; r = rng(9); FA = [M('rak_' + n, c, .32, coat=.45) for n, c in (('rot', '#d0141f'), ('blau', '#1c55c4'), ('gelb', '#f6bb1c'), ('gruen', '#13935c'), ('lila', '#7a2ab0'), ('weiss', '#f4efe2'), ('tuerkis', '#12a3b8'))]; b = Bau('laden_waren')
        for q in (-1, 1):
            xm = (XA + XB) / 2; X = lambda x: q * (xm + x)
            # hinten zwei Regalböden voller Packungen, vorn Batterien und Böllerpackungen, in der Mitte der Raketenfächer
            for x_, n in ((-.67, 'boell'), (-.44, 'knall'), (.44, 'knall'), (.67, 'boell'), (-.21, 'boell'), (.0, 'knall'), (.21, 'boell')): L_ += [(X(x_), 1.09, 1.134 + .152 * j, n, r.uniform(-.03, .03)) for j in range(2)]
            for x_, n in ((-.60, 'rak'), (-.28, 'vulk'), (0., 'rak'), (.28, 'vulk'), (.60, 'rak')): L_ += [(X(x_), 1.09, 1.574 + (.212 * j if n == 'rak' else 0), n, r.uniform(-.02, .02)) for j in range(2 if n == 'rak' else 1)]
            for x_, n in ((-.655, 'batt1'), (.655, 'batt1'), (-.31, 'batt2'), (.31, 'batt2')): L_ += [(X(x_), .46 + (.04 if n == 'batt1' else .16), ZF0 - .004, n, r.uniform(-.03, .03))]
            for x_ in (-.655, .655): L_ += [(X(x_), .53, ZF0 + .268, 'batt3', r.uniform(-.05, .05))]
            for x_ in (-.31, .31): L_ += [(X(x_), .65, ZF0 + .268, 'vulk', r.uniform(-.05, .05))]
            # Eimer mit Raketen
            zi = ZF0 - .004; b.dreh([(0, .0), (.098, .0), (.100, .004), (.128, .262), (.136, .268), (.128, .272), (.120, .262), (.092, .012), (0, .012)], (X(0), .50, zi), M('eimer_rot', '#c4121b', .30, coat=.5), 40); b.dreh([(.1163, .150), (.1235, .215)], (X(0), .50, zi), M('eimer_band', '#f6e7c4', .4), 40)
            for i, w in enumerate((-36, -24, -12, 0, 12, 24, 36)):
                a = math.radians(w); j = abs(i - 3); yv = (.0, .030, -.030, .015)[j]; f1, f2 = ((FA[0], FA[5]), (FA[1], FA[2]), (FA[2], FA[0]), (FA[3], FA[5]))[j]; rakete(b, (X(.055 * math.sin(a) / .6), .50 + yv, zi + .02), (q * math.sin(a), (-.045, .03, -.06, .02)[j], math.cos(a)), f1, f2, 1.50 - .055 * j - .34 * (j == 3), .040, 1.15)
            # lose Böller vor den Batterien
            for x_ in (-.50, .50):
                for i in range(5): xx = X(x_) + (i - 2) * .046; b.zyl((xx, .345, ZF0 + .018), (xx, .345, ZF0 + .150), .0200, M('boeller_rot', '#c4121b', .42, coat=.3), 18); b.dreh([(.0204, .040), (.0204, .108)], (xx, .345, ZF0 + .018), M('boeller_etikett', '#f3e6c8', .55), 18); b.zug([(xx, .345, ZF0 + .149), (xx + .003, .344, ZF0 + .165), (xx + .009, .342, ZF0 + .178)], .0022, M('boeller_lunte', '#2f7d3b', .75), 6)
                b.box((.27, .075, .040), (X(x_), .345, ZF0 + .016), M('boeller_schale', '#1c1d22', .5), .006)
        for z_, n_ in ((.565, 'batt1'), (.995, 'rak'), (1.425, 'boell'), (1.855, 'vulk')): m = {'batt1': 3, 'rak': 3, 'boell': 4, 'vulk': 5}[n_]; w = PB[n_][2]; L_ += [((i - (m - 1) / 2) * (w + .012), 2.13, z_, n_, 0.) for i in range(m)]
        s.an(b.fertig()); s.an(packungen('packungen', L_, PB))
    def _rollladen(s, al, an):
        st = M('laden_kasten', '#939ca3', .38, metal=.30, coat=.25, noise=.07, nscale=7); sch = M('laden_schraube', '#c9ced2', .3, metal=1.); gu = M('laden_gummi', '#0d0e10', .8); nut = M('laden_falz', '#3b4046', .5, metal=.6); s.lam = {}; x0, x1 = XA - .034, XB + .034; Hh = PL * NL_; zm = (ZB + HE_ + ZF1) / 2 - (ZB + HE_); b = Bau('laden_kaesten')
        for k, q, txt in (('links', -1, '2020/21'), ('rechts', 1, '2021/22')):
            a, c = (x0, x1) if q > 0 else (-x1, -x0); mt = lamellen_mat('lamellen_' + k, stencil(txt, x1 - x0, Hh, zm, 1.60, seed=4 + q)); O = [s.an(lamelle_netz(f'lam_{k}{i}', i, a, c, mt, nut, s.leuchten[k][2])) for i in range(NL_)]; e = Bau('endleiste'); xm = (a + c) / 2; w = c - a
            e.box((w, .026, HE_ - .016), (xm, 0, HE_ / 2 + .008), al, .004); e.box((w - .09, .008, .012), (xm, -.0165, HE_ - .016), al, .003); e.box((w - .004, .020, .020), (xm, 0, .0102), gu, .004); e.dreh([(0, .0135), (.013, .013), (.015, .0)], (xm, -.013, HE_ / 2 + .008), sch, 20, (0, -1, 0)); e.box((.004, .003, .012), (xm, -.0272, HE_ / 2 + .008), gu)
            for d in (-.42, .42): e.box((.13, .010, .022), (xm + d, -.0175, HE_ / 2 + .004), an, .004)
            ends = s.an(e.fertig()); s.lam[k] = (O, ends); s.mov += O + [ends]
            # Kasten aus Blech (hohl, unten offen für den Behang), abgekantete Unterkante, Seitendeckel, Schrauben
            ka, kc = min(q * (XA - .075), q * (XB + .075)), max(q * (XA - .075), q * (XB + .075)); yv = -.232; PR = [(-.004, ZK1), (yv, ZK1), (yv, ZF1 + .075), (yv + .075, ZF1), (YR - .030, ZF1)]; IN = [(YR - .030, ZF1 + .006), (yv + .078, ZF1 + .006), (yv + .006, ZF1 + .078), (yv + .006, ZK1 - .006), (-.004, ZK1 - .006)]; b.prisma(PR + IN, ka + .010, kc - .010, st, 'x')
            for xd in (ka, kc - .012): b.prisma([(-.003, ZK1 + .006), (yv - .006, ZK1 + .006), (yv - .006, ZF1 + .072), (yv + .072, ZF1 - .005), (-.003, ZF1 - .005)], xd, xd + .012, an, 'x')
            for i in range(5): xs = lerp(ka + .08, kc - .08, i / 4); [b.dreh([(0, .004), (.006, .0035), (.0085, 0)], (xs, yv - .0002, z_), sch, 12, (0, -1, 0)) for z_ in (ZK1 - .030, ZF1 + .100)]
            b.box((kc - ka - .06, .003, .004), ((ka + kc) / 2, yv - .001, (ZK1 + ZF1 + .075) / 2 + .006), nut)
            # Führungsschienen: Außensteg, vordere und hintere Lippe
            for xs, d in ((XA - .062, 1), (XB + .062, -1)):
                h = ZF1 - .006 - ZB; z_ = ZB + h / 2; X = lambda x: q * x; b.box((.012, .070, h), (X(xs + d * .006), -.040, z_), st, .002); b.box((.056, .009, h), (X(xs + d * .028), -.0705, z_), st, .0025); b.box((.046, .009, h), (X(xs + d * .035), -.0080, z_), st, .002); b.box((.004, .008, h), (X(xs + d * .054), -.0622, z_), gu)
                [b.dreh([(0, .0035), (.005, .003), (.0075, 0)], (X(xs + d * .024), -.0750, zz), sch, 12, (0, -1, 0)) for zz in (ZB + .10, ZB + .58, ZB + 1.06, ZB + 1.54)]
        s.an(b.fertig())
    def _schrift(s, an):
        b = Bau('laden_schild'); b.box((4.62, .055, .44), (0, -.030, 2.935), an, .010); b.box((4.62, .066, .012), (0, -.034, 2.727), M('laden_schildkante', '#c4121b', .35, coat=.4), .003); mi, _ = leuchte('laden_lampenglut', '#ffd9a0', 4.); LP = [hofleuchte(b, q * (XA + XB) / 2, 3.235, M('laden_leuchte', '#17191c', .38, metal=.5, coat=.3), mi, .78, .085, .115) for q in (-1, 1)]; s.an(b.fertig())
        # Leuchtbuchstaben: rote Zargen, davor die weiße Acrylfläche
        z = M('laden_zarge', '#a80f17', .35, coat=.4); o = s.an(text3d('FEUERWERK', .345, z, .020, .003, IT8, space=1.16)); o.location = (0, -.082, 2.940); m = bpy.data.materials.new('laden_acryl'); nt, p = nodes(m); p.inputs['Base Color'].default_value = srgb('#f3ece0'); p.inputs['Roughness'].default_value = .35; p.inputs['Emission Color'].default_value = srgb('#ffe3b4'); p.inputs['Emission Strength'].default_value = 1.; m.cycles.emission_sampling = 'NONE'; f = s.an(text3d('FEUERWERK', .345, m, .003, .0, IT8, space=1.16)); f.data.offset = -.0045; f.location = (0, -.1085, 2.940); s.acryl = p.inputs['Emission Strength']; s.vals += [(s.acryl, 'default_value')]
        for p in LP: s.lampe('SPOT', p, (p[0] * 1.0, -.03, 1.15), 55, (1., .86, .66), .05, 1.9, .9)
    def stell(s, links, rechts, licht_links, licht_rechts, licht, wucht_links, wucht_rechts):
        for k, w, li, wu in (('links', links, licht_links * licht, wucht_links), ('rechts', rechts, licht_rechts * licht, wucht_rechts)):
            O, e = s.lam[k]; zu = ZF1 - HUB * w; e.location = (0, YR, zu)
            for i, o in enumerate(O): y, z, a = bahn_(zu + HE_ + (i + .5) * PL); q = .0035 * wu * math.sin(i * 1.15 + .5) if a == 0 else 0.; o.location = (0, y + q, z); o.rotation_euler = (a, 0, 0)
            LA, KN, _ = s.leuchten[k]
            for l, E in LA: l.energy = E * li
            for n, v in KN: n.inputs[1].default_value = v * li
        s.tuerlicht[0].energy = s.tuerlicht[1] * licht; s.acryl.default_value = 1.7 * licht
    def probe(s, t):
        aus = lambda a: 1 - s5(a, a + .16, t); return {'links': fall(t, 2.6), 'rechts': fall(t, 3.6), 'licht_links': aus(2.74), 'licht_rechts': aus(3.74), 'licht': 1 - s5(3.80, 4.05, t), 'wucht_links': klappern(t, 2.6), 'wucht_rechts': klappern(t, 3.6)}
