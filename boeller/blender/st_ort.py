"""Österreichische Ortstafel „Musterdorf“ mit Böller-Verbotsschild, darunter am selben Pfostenpaar der Aushang „Kundmachung“; ein großer Holzstempel druckt „AUSNAHME“ in das leere Feld.
Stellgrößen: stempel 0 (außerhalb des Bildes, unsichtbar klein) → 1 (Gummiplatte liegt auf) → 2 (wieder draußen); gleichmäßig über die Zeit laufen lassen (0 → 1 in 1,5 s, 1 → 2 in 0,8 s), alle Schwünge stecken in der Bahn.
druck 0/1 = Abdruck, nur umschalten, solange stempel zwischen 0,99 und 1,08 liegt; stoss = Nachfedern des ganzen Schilds (−1 … 1, 1 = 0,55° nach hinten). OrtsschildAT(schnee=False) lässt die Schneemützen weg."""
from st_basis import *
from g_teile import _map, _rau, _bump, _mal, _misch, _bereich
import os
XP, YP, RP = .50, .050, .038                                   # Pfosten
TB, TH, TZ = 1.50, .56, 2.46                                   # Ortstafel: Breite, Höhe, Mitte
RD, RZ = .72, 1.765                                             # rundes Schild
AB, AH, AZ = 1.44, 1.24, .745                                  # Aushang (Außenmaß Rahmen)
RQ = .052; PB, PH_ = AB - 2 * RQ, AH - 2 * RQ; YF = -.030      # Rahmenbreite, Papiermaß, Papierebene
FZ, FB_, FH = .500, 1.23, .56                                  # Feld: Mitte über dem Boden, Breite, Höhe
DB, DH, DW = 1.12, .355, math.radians(7)                       # Abdruck: Breite, Höhe, Schräge
def _pil(b, h, px, bg): im = Image.new('RGB', (round(b * px), round(h * px)), hexrgb(bg)); return im, ImageDraw.Draw(im), px
def _t(d, x, y, t, g, c, f='font_IT800.ttf', sp=0.):
    """Text mittig bei x, Grundlinie y; sp = Laufweite in Anteilen der Schriftgröße"""
    f = ImageFont.truetype(f'{D}/{f}', round(g)); B = [f.getlength(t[:i + 1]) - f.getlength(t[i]) + i * sp * g for i in range(len(t))]; w = B[-1] + f.getlength(t[-1]); [d.text((x - w / 2 + b, y), z, font=f, fill=c, anchor='ls') for b, z in zip(B, t)]; return w
def _korn(im, st=.012, gross=40, seed=5):
    A = np.asarray(im, np.float32) / 255; r = np.random.default_rng(seed); n = gaussian_filter(r.normal(size=A.shape[:2]), .8); n /= n.std(); k = zoom(r.normal(size=(A.shape[0] // gross + 2, A.shape[1] // gross + 2)), gross, order=3)[:A.shape[0], :A.shape[1]]; return np.clip(A * (1 + st * n + st * 1.4 * k)[..., None], 0, 1)
def tafel_bild(px=2000):
    im, d, p = _pil(TB, TH, px, '#eceeed'); W, H = im.size; d.rounded_rectangle([.012 * p, .012 * p, W - .012 * p, H - .012 * p], .045 * p, fill=hexrgb('#0d4a9c')); d.rounded_rectangle([.055 * p, .055 * p, W - .055 * p, H - .055 * p], .022 * p, fill=hexrgb('#eceeed'))
    _t(d, W / 2, H / 2 + .085 * p, 'Musterdorf', .245 * p, hexrgb('#0c0d0f'), 'font_IT600.ttf', .012); return _korn(im, .006)
def verbot_bild(px=2400):
    q = 2; im, d, p = _pil(RD, RD, px * q // 2, '#eceeed'); W = im.size[0]; c = W / 2; e = lambda r, f: d.ellipse([c - r * p, c - r * p, c + r * p, c + r * p], fill=hexrgb(f)); R = RD / 2; e(R - .008, '#c3121a'); e(R - .082, '#eceeed')
    # Böller als Piktogramm: Hülse schräg, zwei Bänder, geschwungene Zündschnur (nicht angezündet)
    a = math.radians(38); u = np.array([math.sin(a), -math.cos(a)]); v = np.array([math.cos(a), math.sin(a)]); P = lambda s_, w: tuple(np.array([c - .010 * p, c + .012 * p]) + (u * s_ + v * w) * p); K = hexrgb('#0c0d0f'); g = lambda s0, s1, w, f: d.polygon([P(s0, -w), P(s1, -w), P(s1, w), P(s0, w)], fill=f)
    g(-.190, .140, .059, K); g(-.156, -.137, .060, hexrgb('#eceeed')); g(.087, .106, .060, hexrgb('#eceeed')); t = np.linspace(0, 1, 60); S = [P(.135 + .098 * k, .036 * math.sin(k * 4.4)) for k in t]
    d.line(S, fill=K, width=round(.020 * p), joint='curve'); [d.ellipse([x - 0.010 * p, y - 0.010 * p, x + 0.010 * p, y + 0.010 * p], fill=K) for x, y in (S[0], S[-1])]
    b = math.radians(45); w = .021 * p; L = (R - .078) * p; dx, dy = math.cos(b), math.sin(b); d.polygon([(c - dx * L - dy * w, c - dy * L + dx * w), (c - dx * L + dy * w, c - dy * L - dx * w), (c + dx * L + dy * w, c + dy * L - dx * w), (c + dx * L - dy * w, c + dy * L + dx * w)], fill=hexrgb('#c3121a'))
    return _korn(im, .006, seed=6)
def aushang_bild(px=1500):
    im, d, p = _pil(PB, PH_, px, '#efe9da'); W, H = im.size; K = hexrgb('#17181a'); _t(d, W / 2, .196 * p, 'Kundmachung', .186 * p, K, sp=-.016); d.rectangle([.053 * p, .250 * p, W - .053 * p, .257 * p], fill=hexrgb('#4a4c50')); _t(d, W / 2, .384 * p, 'Silvester, 31. Dezember', .110 * p, K, 'font_IT600.ttf')
    zf = (AZ + PH_ / 2 - FZ) * p; d.rounded_rectangle([W / 2 - FB_ / 2 * p, zf - FH / 2 * p, W / 2 + FB_ / 2 * p, zf + FH / 2 * p], .010 * p, fill=hexrgb('#f6f2e7'), outline=hexrgb('#55575b'), width=round(.0055 * p)); return _korn(im, .010, 60, 7)
def druck_bild(px=1700):
    """Stempelfarbe: Farbe und Deckkraft; ungleichmäßig satt, ausgefranste Ränder, Farbe zum Rand hin etwas dichter, einige Fehlstellen"""
    im = Image.new('L', (round(DB * px), round(DH * px)), 0); d = ImageDraw.Draw(im); W, H = im.size; p = px; d.rounded_rectangle([.012 * p, .012 * p, W - .012 * p, H - .012 * p], .035 * p, fill=255); d.rounded_rectangle([.030 * p, .030 * p, W - .030 * p, H - .030 * p], .020 * p, fill=0); g = .2 * p
    f = lambda g: ImageFont.truetype(f'{D}/font_IT800.ttf', round(g)); g *= (W - .125 * p) / (f(g).getlength('AUSNAHME') + 7 * .012 * g); bb = f(g).getbbox('AUSNAHME', anchor='ls'); hz = 1.30; tx = Image.new('L', (W, H), 0); _t(ImageDraw.Draw(tx), W / 2, H / 2 + (-bb[1] - bb[3]) / 2, 'AUSNAHME', g, 255, sp=.012); tx = tx.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1 / hz, H / 2 * (1 - 1 / hz)), Image.BICUBIC); im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(tx)))
    r = np.random.default_rng(12); m = np.asarray(im, np.float32) / 255; no = lambda s_: (lambda n: n / n.std())(gaussian_filter(r.normal(size=m.shape), s_)); fein, mittel, grob = no(1.3), no(6.), no(70.); k = gaussian_filter(m, 2.0) + .05 * fein + .035 * mittel; a = np.clip((k - .42) / .18, 0, 1); rand = np.clip(gaussian_filter(m, 1.) - gaussian_filter(m, 7.), 0, 1)
    satt = np.clip(.95 + .03 * mittel + .05 * grob + .15 * rand, .72, 1); loch = np.clip((no(2.6) + .35 * grob - 2.5) / .5, 0, 1); a = a * satt * (1 - .8 * loch); c = np.array(hexrgb('#0a7a34'), np.float32) / 255; return np.clip(c[None, None] * (1 - .25 * rand)[..., None], 0, 1), a
def blech(name, P, y0, y1, m, mk):
    """Schild aus dem Umriss P (x, z um die Mitte): bedruckte Vorderseite bei y0, umlaufende Kante mit Fase, Rückseite bei y1"""
    P = np.array(P); n = len(P); mi, ma = P.min(0), P.max(0); f = .004; Q = P * (1 - 2 * f / (ma - mi)); V = [(x, y0, z) for x, z in Q] + [(x, y0 + f, z) for x, z in P] + [(x, y1, z) for x, z in P]; uv = [tuple((q - mi) / (ma - mi)) for q in Q]; F = [tuple(range(n))]; U = [uv]; I = [0]
    for i in range(n):
        j = (i + 1) % n
        for a in (0, n): F.append((a + i, a + n + i, a + n + j, a + j)); U.append([(0, 0)] * 4); I.append(1)
    F.append(tuple(range(3 * n - 1, 2 * n - 1, -1))); U.append([(0, 0)] * n); I.append(1); return meshob(name, V, F, U, I, [m, mk])
def holz_mat(name='stempelholz', c1='#b77a43', c2='#8a5227', achse=1):
    sc = [26., 26., 26.]; sc[achse] = 1.6
    def f(nt, b):
        L = nt.links; o = _map(nt, tuple(sc)); g = _rau(nt, o, 1., 5, .30, .70, verz=.8); fe = _rau(nt, _map(nt, tuple(6 * q for q in sc)), 1., 3, .3, .7); L.new(_mal(nt, _misch(nt, g, c1, c2), _bereich(nt, fe, 0, 1, .86, 1.08)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .36; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .16; L.new(_bump(nt, fe, .12, .002), b.inputs['Normal'])
    return G_(name, f)
def schneekappe(name, B, T_, h, m, seed=1, nx=90, nk=12):
    """weiche Schneemütze auf einer Kante: Mitte bei x = 0, Auflage auf z = 0, hängt vorn und hinten etwas über"""
    r = np.random.default_rng(seed); x = np.linspace(-1, 1, nx); n = gaussian_filter(r.normal(size=nx), 5.); n /= abs(n).max(); n2 = gaussian_filter(r.normal(size=(nx, nk + 1)), (2.2, 1.6)); n2 /= abs(n2).max(); e = np.sqrt(np.clip(1 - abs(x) ** 7, 0, 1)); H = h * e * (1 + .28 * n); w = T_ / 2 * (1 + .10 * n) * (.35 + .65 * e); V = []
    for i in range(nx):
        for k in range(nk + 1): a = math.pi * k / nk; c, s_ = math.cos(a), math.sin(a); V.append((x[i] * B / 2 + .002 * n2[i, k], -w[i] * np.sign(c) * abs(c) ** .75, (H[i] * s_ ** .8 if s_ > 1e-6 else 0) * (1 + .10 * n2[i, k]) - (.016 + .010 * n[i]) * e[i] * (1 - s_) ** 2))
    K = nk + 1; F = [(i * K + k, (i + 1) * K + k, (i + 1) * K + k + 1, i * K + k + 1) for i in range(nx - 1) for k in range(nk)]; F += [(i * K, i * K + nk, (i + 1) * K + nk, (i + 1) * K) for i in range(nx - 1)]; return meshob(name, V, F, [[(0, 0)] * 4] * len(F), [0] * len(F), [m], True)
def schnee_stoff():
    def f(nt, b): b.inputs['Base Color'].default_value = (.82, .87, .95, 1); b.inputs['Roughness'].default_value = .6; b.inputs['Subsurface Weight'].default_value = .3; b.inputs['Subsurface Radius'].default_value = (.02, .025, .03); nt.links.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 90, 4, .3, .7), .25, .004), b.inputs['Normal'])
    return G_('ort_schnee', f)

class OrtsschildAT(Station):
    masse = (1.75, 1.3, 2.80); ziel = (0, 0, 1.40); abstand = 7.0; WERTE = {'stempel': 0., 'druck': 0., 'stoss': 0.}; dauer = 5.6
    def __init__(s, *a, schnee=os.environ.get('SCHNEE', '1') == '1', **k): s.schnee = schnee; super().__init__(*a, **k)
    def bau(s):
        zk = G_('ort_zink', lambda nt, b: (nt.links.new(_misch(nt, _rau(nt, _map(nt, (1, 1, .5)), 34, 4, .35, .65), '#8f969b', '#a9afb3'), b.inputs['Base Color']), b.inputs['Metallic'].__setattr__('default_value', .75), b.inputs['Roughness'].__setattr__('default_value', .46))); dk = M('ort_fuge', '#1c1e21', .8); sr = M('ort_schraube', '#b9bdc1', .3, metal=1.)
        k = s.kipp = s.an(empty('ort_kipp')); an = lambda o: parent(o, k); b = Bau('ort_traeger')
        for q in (-1, 1):
            x = q * XP; b.zyl((x, YP, .0), (x, YP, TZ + TH / 2 - .03), RP, zk, 28); b.dreh([(RP, 0), (RP + .004, .003), (RP + .004, .02), (RP * .6, .034), (0, .038)], (x, YP, TZ + TH / 2 - .034), M('ort_kappe', '#26282b', .5), 28)
            b.dreh([(.10, 0), (.10, .012), (.093, .018), (RP + .012, .020), (RP + .010, .075), (RP, .080)], (x, YP, 0), zk, 32)
            for i in range(4): a = math.pi / 4 + i * math.pi / 2; b.dreh([(.0, .036), (.010, .036), (.012, .032), (.012, .018)], (x + .078 * math.cos(a), YP + .078 * math.sin(a), 0), sr, 6)
            for z in (TZ + .15, TZ - .15, AZ + .42, AZ - .42): b.dreh([(RP, -.022), (RP + .006, -.020), (RP + .006, .020), (RP, .022)], (x, YP, z), zk, 28); b.box((.05, .030, .044), (x, YP - RP - .010, z), zk, .004)
        for z in (RZ + .17, RZ - .17): b.box((2 * XP + .10, .024, .040), (0, YP - RP - .013, z), zk, .004)
        # Schrauben auf den Schildern (Sechskant mit Scheibe)
        def schraube(x, z, y, r=.011): b.dreh([(r * 1.7, 0), (r * 1.7, .002), (r * 1.55, .003)], (x, y, z), sr, 20, (0, -1, 0)); b.dreh([(r, .002), (r, .008), (r * .82, .0105), (0, .0105)], (x, y, z), sr, 6, (0, -1, 0), False)
        y1 = YP - RP - .026; [schraube(q * XP, TZ + p * .182, y1 - .026) for q in (-1, 1) for p in (-1, 1)]; [schraube(0, RZ + p * .312, y1 - .024, .009) for p in (-1, 1)]
        # Rahmen des Aushangs mit Gehrung, Rückwand
        rm = G_('ort_rahmen', lambda nt, b_: (b_.inputs['Base Color'].__setattr__('default_value', srgb('#3a4047')), b_.inputs['Metallic'].__setattr__('default_value', .8), nt.links.new(_rau(nt, _map(nt, (1, 1, 1)), 9, 4, .3, .7, .34, .5), b_.inputs['Roughness'])))
        b.box((AB - .02, .012, AH - .02), (0, YF + .016, AZ), M('ort_rueck', '#6d7276', .6, metal=.5)); prof = [(0, .024), (0, -.022), (.006, -.028), (RQ - .012, -.028), (RQ - .004, -.020), (RQ - .002, -.004), (RQ - .002, .024)]       # (nach innen, y)
        for i in range(4):
            a = i * math.pi / 2; X, Y = (AB / 2, AH / 2) if i % 2 == 0 else (AH / 2, AB / 2); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); V = []
            for q in (-1, 1):
                for u, y in prof: p = R @ np.array([q * (X - u - .0006), -(Y - u)]); V.append((p[0], YF + y, AZ + p[1]))
            n = len(prof); b.add(V, [(j, n + j, n + j + 1, j + 1) for j in range(n - 1)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], rm)
        for qx in (-1, 1):
            for qz in (-1, 1): b.dreh([(.0095, 0), (.0095, .002), (.006, .0045), (0, .005)], (qx * (AB / 2 - RQ / 2), YF - .028, AZ + qz * (AH / 2 - RQ / 2)), sr, 20, (0, -1, 0))
        an(b.fertig()); kant = M('ort_kante', '#c9cdd0', .4, metal=.6)
        an(blech('ortstafel', rrect_poly(TB, TH, .055), y1 - .026, y1, print_mat('ort_tafel', tafel_bild(), .32, .25), kant)).location = (0, 0, TZ)
        an(blech('verbotsschild', [(RD / 2 * math.cos(i * TAU / 96), RD / 2 * math.sin(i * TAU / 96)) for i in range(96)], y1 - .024, y1 + .001, print_mat('ort_verbot', verbot_bild(), .32, .25), kant)).location = (0, 0, RZ)
        pm = print_mat('ort_papier', aushang_bild(), .78, 0., .10, 0., 7); an(uvflaeche('kundmachung', [(-PB / 2, YF, AZ - PH_ / 2), (PB / 2, YF, AZ - PH_ / 2), (PB / 2, YF, AZ + PH_ / 2), (-PB / 2, YF, AZ + PH_ / 2)], pm))
        # Abdruck: eigene Fläche 0,8 mm vor dem Papier
        C, A = druck_bild(); m = bpy.data.materials.new('ort_abdruck'); nt, bs = nodes(m); L = nt.links; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(C, 'ort_druck_c'); t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = img_to_blender(np.repeat(A[..., None], 3, 2), 'ort_druck_a', 'Non-Color')
        for q in (t, t2): q.interpolation = 'Cubic'; q.extension = 'EXTEND'
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(t2.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], bs.inputs['Alpha']); L.new(t.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .5; bs.inputs['Specular IOR Level'].default_value = .3; s.farbe = mu.inputs[1]
        ca, sa = math.cos(DW), math.sin(DW); E = lambda x, z, y: (x * ca - z * sa, y, FZ + x * sa + z * ca); o = an(uvflaeche('abdruck', [E(-DB / 2, -DH / 2, YF - .0008), E(DB / 2, -DH / 2, YF - .0008), E(DB / 2, DH / 2, YF - .0008), E(-DB / 2, DH / 2, YF - .0008)], m)); o.visible_shadow = False
        # Holzstempel: Ursprung = Mitte der Gummifläche, Griff nach −Y
        st = s.stp = an(empty('stempel')); st.rotation_mode = 'QUATERNION'; ho, hg = holz_mat('stempelblock', achse=0), holz_mat('stempelgriff', '#a8642f', '#6f3c1a', 1); ms = M('ort_messing', '#b8924c', .28, metal=1.); g = Bau('stempelholz'); bB, bH = DB + .050, DH + .050
        g.box((bB, .030, bH), (0, -.041, 0), ho, .006); g.box((bB - .03, .055, bH - .03), (0, -.083, 0), ho, .016)
        g.dreh([(.098, .108), (.100, .114), (.100, .122), (.092, .128)], (0, 0, 0), ms, 56, (0, -1, 0))
        pr = [(.088, .122), (.086, .135), (.070, .152), (.054, .180), (.050, .215), (.058, .262), (.076, .315), (.096, .365), (.107, .410), (.106, .452), (.092, .490), (.066, .514), (.034, .526), (0, .529)]; z = np.linspace(0, len(pr) - 1, 64); from scipy.interpolate import CubicSpline as CS; q = CS(np.arange(len(pr)), np.array(pr))(z); g.dreh([(max(0, a), c) for a, c in q], (0, 0, 0), hg, 56, (0, -1, 0))
        for zz, rr in ((.171, .0592), (.300, .0710)): g.dreh([(rr - .002, zz - .006), (rr + .003, zz - .003), (rr + .003, zz + .003), (rr + .001, zz + .006)], (0, 0, 0), ms, 56, (0, -1, 0))
        [g.dreh([(.010, .1105), (.010, .1125), (.006, .1145), (0, .115)], (qx * (bB / 2 - .06), 0, 0), ms, 20, (0, -1, 0)) for qx in (-1, 1)]
        parent(g.fertig(), st); s.gummi = parent(empty('gummi'), st); s.gummi.location = (0, -.026, 0); gm = M('ort_gummi', '#8e3b32', .75); g = Bau('gummi'); g.box((DB + .024, .012, DH + .024), (0, .006, 0), gm, .002); g.box((DB + .004, .0135, DH + .004), (0, .0188, 0), M('ort_gummi2', '#7d3029', .7), .002); parent(g.fertig(), s.gummi)
        nt2 = bpy.data.materials.new('ort_relief'); n3, b3 = nodes(nt2); t3 = n3.nodes.new('ShaderNodeTexImage'); t3.image = t2.image; n3.links.new(_misch(n3, t3.outputs[0], '#7d3029', '#0e4a26'), b3.inputs['Base Color']); b3.inputs['Roughness'].default_value = .3
        parent(uvflaeche('stempelbild', [(DB / 2, .0259, -DH / 2), (-DB / 2, .0259, -DH / 2), (-DB / 2, .0259, DH / 2), (DB / 2, .0259, DH / 2)], nt2, ((1, 0), (0, 0), (0, 1), (1, 1))), s.gummi)
        s.mov = [k, st, s.gummi]
        if s.schnee:
            sn = schnee_stoff(); o = an(schneekappe('schnee_tafel', TB - .05, .075, .070, sn, 4)); o.location = (0, y1 - .013, TZ + TH / 2 - .001); o = an(schneekappe('schnee_aushang', AB - .06, .070, .030, sn, 9)); o.location = (0, YF - .002, AZ + AH / 2 - .001)
        s.vals = [(s.farbe, 'default_value')]
    def bahn(s, u):
        """Lage der Gummifläche zum Feld: (x, Abstand, z), Neigung um X, Neigung um Z, Druck 0 … 1"""
        W = [(0., (1.95, 2.10, 1.75)), (.62, (.10, .60, .17)), (.80, (.050, .80, .16)), (1., (0, 0, 0))]
        if u < .62: k = u / .62; e = 1 - (1 - k) ** 2.4; e = e * (1 - (1 - k) ** 5) ** .5; a, c = np.array(W[0][1]), np.array(W[1][1]); p = a + (c - a) * np.array([e, e ** .85, e ** 1.25])
        elif u < .80: k = s5(.62, .80, u); p = np.array(W[1][1]) * (1 - k) + np.array(W[2][1]) * k
        elif u < 1.: k = (u - .80) / .20; p = np.array(W[2][1]) * (1 - k ** 2.3)
        elif u < 1.10: p = np.zeros(3)
        else: k = (u - 1.10) / .90; e = k ** 2.0; p = np.array([1.95 * k ** 2.6, 2.10 * e + .32 * k * (1 - k), 1.75 * k ** 2.3])
        dr = ss(.992, 1.03, u) * (1 - ss(1.04, 1.10, u)); n = min(1., p[1] / 1.0); return p, -.52 * n, .62 * n, dr
    def stell(s, stempel, druck, stoss):
        s.kipp.rotation_euler = (-math.radians(.55) * stoss, 0, 0); p, rx, rz, dr = s.bahn(stempel); q = .006 * dr; st = s.stp; st.location = (p[0], YF - .0012 - .0004 - p[1] + q, FZ + p[2])
        st.rotation_quaternion = (Euler((rx, 0, rz)).to_quaternion() @ Euler((0, -DW, 0)).to_quaternion()); g = max(.0005, ss(0, .05, stempel) * (1 - ss(1.95, 2., stempel))); st.scale = (g,) * 3; s.gummi.scale = (1, (.0260 - q) / .0260, 1); s.farbe.default_value = druck
    def probe(s, t):
        u = cl((t - 3.3) / 1.5) + cl((t - 4.8) / .8); k = t - 4.8; return {'stempel': u, 'druck': 1. if t >= 4.80 else 0., 'stoss': 0. if k <= 0 else math.sin(k * TAU * 3.6) * math.exp(-k * 6.) * 1.15}
