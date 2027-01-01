"""Station Sehtafel: Leuchtkasten mit durchlaufendem Zahlenband (Ziffernhöhe = Wert: 775 → 0,62 m), Lupe am Messing-Gelenkarm, Füllung in Rot.
Bandkoordinate s in Metern, nach unten positiv, 0 = Mitte des Fensters bei lauf = 0."""
from st_tafel_teile import *
ZC, WB, HB, WF, HF = 1.55, 2.00, 2.30, 1.84, 2.14       # Kastenmitte (Höhe), Kasten außen, Fenster
YV, YH, YB = -.15, .15, -.085                            # Kasten vorn und hinten, Bandebene
BB, RO, ZR = 1.76, .08 * 6 / TAU, .97                    # Bandbreite, Rollenradius (6 Zähne je .08 m), Rollenachsen ± um die Mitte
HUB, S0, S1 = 2.46, -1.16, 3.64                          # Weg des Bandes, Anfang und Ende des Drucks
MASS = .62 / 775                                         # Meter je Verletztem
ZAHLEN = [('500', 500, -.24, 'sonst rund', .125, .062), ('79', 79, .64, '2020/21', .0225, .0125), ('193', 193, 1.36, '2021/22', .092, .044), ('775', 775, 2.80, '2025/26', .125, .066)]    # Text, Wert, Grundlinie s, Jahr, Schriftgröße, Abstand
RL, V_ = .385, 4.8                                       # Linsenradius, Vergrößerung
LZ, LY = .600, -.36                                      # Linsenmitte: s auf dem Band, Ebene vor dem Kasten
PARK, YAW0 = (1.25, -.62), 72.                           # Ruhelage der Linse neben dem Kasten
HX, HY, LG, WR = 1.085, -.25, .42, .435                   # Drehachse des Arms, Gliedlänge, Abstand Linsenmitte–Gelenk

def bandbild(px, x0, x1, s0, s1, papier=True):
    """Ausschnitt des Bandes; Rückgabe Farbe (H×W×3)"""
    W, H = round((x1 - x0) * px), round((s1 - s0) * px); im = Image.new('RGB', (W, H), hexrgb('#ffe3b6')); d = ImageDraw.Draw(im); X = lambda x: (x - x0) * px; Y = lambda s: (s - s0) * px; tinte, grau = hexrgb('#0d0d0f'), hexrgb('#2c2b2a')
    r_ = lambda a, b, c, e, f, rad=0: d.rounded_rectangle([X(a), Y(b), X(c), Y(e)], rad * px, fill=f) if rad else d.rectangle([X(a), Y(b), X(c), Y(e)], fill=f)
    # Lochung an beiden Rändern
    for k in range(math.floor(s0 / .08) - 1, math.ceil(s1 / .08) + 1):
        s = .04 + .08 * k
        for q in (-1, 1): r_(q * .852 - .013, s - .018, q * .852 + .013, s + .018, hexrgb('#2a2622'), .006)
    # Messlatte: ein Strich je 50, ein langer je 100
    r_(.7965, s0, .7990, s1, grau)
    for k in range(math.floor(s0 / .04) - 1, math.ceil(s1 / .04) + 1): s = .04 * k; r_(.758 if k % 2 == 0 else .776, s - .0014, .797, s + .0014, grau)
    for t, w, g, jahr, gr, ab in ZAHLEN:
        h = w * MASS; f = pil_font('font_IT800.ttf', 1000); b = f.getbbox('7', anchor='ls'); f = pil_font('font_IT800.ttf', h * px / (-b[1] / 1000)); adv = [f.getlength(c) for c in t]; sp = -.010 * f.size; x = X(0) - (sum(adv) + sp * (len(t) - 1)) / 2
        bb = [f.getbbox(t[0], anchor='ls')[0], f.getbbox(t[-1], anchor='ls')[2] - adv[-1]]; x -= (bb[0] + bb[1]) / 2       # optisch genau mittig
        for c, a in zip(t, adv): d.text((x, Y(g)), c, font=f, fill=tinte, anchor='ls'); x += a + sp
        d.text((X(0), Y(g - h - ab)), jahr, font=pil_font('font_IT800.ttf', gr * px * .92), fill=grau, anchor='ms'); r_(.801, g - h, .8185, g, tinte)
    A = np.asarray(im, np.float32) / 255
    if papier:
        r = np.random.default_rng(5); n = zoom(gaussian_filter(r.normal(size=(H // 4 + 2, W // 4 + 2)).astype(np.float32), (1.0, 2.6)), 4, order=1)[:H, :W]; n /= n.std(); n2 = zoom(gaussian_filter(r.normal(size=(H // 24 + 3, W // 24 + 3)).astype(np.float32), 2.2), 24, order=1)[:H, :W]; n2 /= n2.std(); A = np.clip(A * (1 + .010 * n + .012 * n2)[..., None], 0, 1)
    return A

class Sehtafel(Station):
    masse = (2.76, 1.20, 2.70); ziel = (0, 0, 1.40)
    WERTE = {'lauf': 0., 'linse': 0., 'fuell': 0., 'licht': 1.}
    dauer = 15.2
    BLICK = {'ganz': ((0, 0, 1.40), 8.2), 'linse': ((0, -.36, ZC - LZ), 3.6), 'zahl': ((0, -.1, ZC), 6.4)}      # Vorschläge für die Kamera: Blickpunkt, Abstand
    def bau(s):
        alu, dunkel, stahl, ms, mg = metall('tafel_alu', '#c6cacd', .40, 'x', .045), M('tafel_schwarz', '#0e0f11', .6), metall('tafel_stahl', '#9ea3a8', .26, 'z'), messing(), messing('messing_matt', '#d0a555', .36)
        alu_z = metall('tafel_alu_z', '#c6cacd', .40, 'z', .045); gummi = M('tafel_gummi', '#141416', .8)
        # ---------- Kasten ----------
        b = Bau('tafel_kasten'); c = (0, 0, ZC); e = (WB - WF) / 2; f = .010
        rundkoerper(b, WB, HB, .085, [(e, YV + .055), (e, YV + .006), (e - .002, YV + .002), (e - .006, YV), (f, YV), (f * .35, YV + f * .3), (0, YV + f), (0, YH - f), (f * .35, YH - f * .3), (f, YH), (.03, YH)], alu, c, n=10, m2=alu_z)
        rundkoerper(b, WB - .06, HB - .06, .055, [(0, YH - .001), (0, YH - .012)], alu, c, deckel=(True, False)); rundkoerper(b, WF + .012, HF + .012, .03, [(0, YV + .050), (0, YH - .02)], dunkel, c, deckel=(False, True))
        rundkoerper(b, WB + .004, HB + .004, .087, [(0, -.004), (0, .004)], dunkel, c, n=10)                                # Schattenfuge zwischen Rahmen und Rückteil
        for x in (-1, 1):
            for z in (-1, 1): schraube(b, (x * (WB / 2 - e / 2), YV, ZC + z * (HB / 2 - e / 2)), .0135, stahl, dunkel, w=.5 + x * .7 + z * 1.1)
            schraube(b, (x * (WB / 2 - e / 2), YV, ZC), .0105, stahl, dunkel, w=1.2 * x)
        for x in np.linspace(-.55, .55, 23): b.box((.026, .10, .003), (x, 0, ZC + HB / 2 + .0005), dunkel, .001)             # Lüftungsschlitze oben
        # ---------- Fuß ----------
        b.box((.150, .110, .30), (0, .02, .245), alu_z, .012); b.box((.26, .20, .022), (0, .02, ZC - HB / 2 - .010), alu, .006); b.box((.24, .19, .016), (0, .02, .050), alu, .005)
        platte(b, 1.02, .56, .030, .06, alu, (0, .02, .012), .006); [b.zyl((x, y, 0), (x, y, .013), .030, gummi, 24) for x in (-.43, .43) for y in (-.18, .22)]
        for x in (-.09, .09):
            for y in (-.05, .09): b.dreh([(.010, 0), (.010, .005), (.007, .007), (0, .007)], (x, y, .058), stahl, 20)
        s.an(glaetten(b.fertig(), 32))
        # ---------- Band ----------
        yc = YB + RO; R = [(YB, -ZR + 2 * ZR * i / 24) for i in range(25)]; bogen = math.radians(150); L = [(yc - RO * math.cos(a), -ZR - RO * math.sin(a), -ZR - RO * a) for a in np.linspace(bogen, 0, 23)[:-1]] + [(y, s_, s_) for y, s_ in R] + [(yc - RO * math.cos(a), ZR + RO * math.sin(a), ZR + RO * a) for a in np.linspace(0, bogen, 23)[1:]]
        V = [(x, y, ZC - z) for y, z, _ in L for x in (-BB / 2, BB / 2)]; F = [(2 * j + 2, 2 * j + 3, 2 * j + 1, 2 * j) for j in range(len(L) - 1)]; UV = [[(0, L[j + 1][2]), (1, L[j + 1][2]), (1, L[j][2]), (0, L[j][2])] for j in range(len(L) - 1)]
        px = 700 if os.environ.get('SCHNELL') else 1400; s.im = img_to_blender(bandbild(px, -BB / 2, BB / 2, S0, S1), 'zahlenband'); s.im79 = img_to_blender(bandbild(6000, -.16, .16, LZ - .16, LZ + .16, False), 'band79'); s.band = s.an(meshob('zahlenband', V, F, UV, [0] * len(F), [s.bandmat()], True)); s.band.visible_shadow = False
        # ---------- Rollen mit Zähnen ----------
        s.rollen = []
        for q, z in ((1, ZC + ZR), (-1, ZC - ZR)):
            b = Bau('rolle'); b.zyl((-.905, 0, 0), (.905, 0, 0), RO - .004, dunkel, 48); [b.zyl((x0, 0, 0), (x1, 0, 0), RO + .0045, stahl, 48) for x0, x1 in ((-.9075, -.884), (.884, .9075))]
            for x in (-.852, .852):
                for k in range(6): a = k * TAU / 6; X0 = b.X; b.X = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(-a, 4, 'X'); b.add(*pyramide(.007, .011, .0035, .006, -RO + .002, -RO - .0085), stahl); b.X = X0
            o = s.an(b.fertig((0, yc, z))); s.rollen.append((o, q))
        # ---------- Lichtschein nach vorn (die leuchtende Fläche selbst streut nicht, deshalb kein Rauschen) ----------
        o, s.strahl = s.lampe('AREA', (0, YV - .02, ZC), (0, -5, ZC - .3), 1., (1., .86, .66), 1.6); s.strahl.size_y = 1.9; s.strahl.size = 1.6; o.visible_glossy = o.visible_camera = False; s.watt = 26 * s.licht * s.gross ** 2
        s.arm(ms, mg, stahl, dunkel)
        s.mov = [o for o, _ in s.rollen] + [s.lupe, s.glied1, s.glied2]; s.vals = [(x, 'default_value') for x in s.regler] + [(s.strahl, 'energy')]
    def bandfarbe(s, k, x, sb, schatten=True):
        """gemeinsame Rechnung: Farbe des Bandes am Ort (x, sb), sb = Bandkoordinate; Rückgabe Farbe und Leuchtkraft"""
        u = k.m('MULTIPLY_ADD', x, 1 / BB, .5); v = k.m('SUBTRACT', 1., k.m('DIVIDE', k.m('SUBTRACT', sb, S0), S1 - S0)); return k.bild(s.im, u, v)
    def bandmat(s):
        m = bpy.data.materials.new('zahlenband'); nt, b = nodes(m); k = K(nt); L = nt.links; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; q = k.xyz(uv.outputs[0]); P = k.xyz(k.koord('Object')); s.r_lauf = k.wert('lauf'); s.r_fuell = k.wert('fuell'); s.r_licht = k.wert('licht', 1.); s.r_lx = k.wert('linse_x', 3.); s.regler = [s.r_lauf, s.r_fuell, s.r_licht, s.r_lx]
        x = P[0]; sb = k.m('ADD', q[1], s.r_lauf); c = s.bandfarbe(k, x, sb)
        # Rot steigt in der 775 von unten auf; Tinte = dunkle Stellen im Bereich der 775
        g, h = ZAHLEN[3][2], 775 * MASS; hoch = k.m('DIVIDE', k.m('SUBTRACT', g, sb), h); tinte = k.glatt(k.xyz(c)[0], .55, .20); in_ = k.m('MULTIPLY', k.m('LESS_THAN', k.m('ABSOLUTE', x), .752), k.m('MULTIPLY', k.m('GREATER_THAN', hoch, -.06), k.m('LESS_THAN', hoch, 1.06))); t = k.m('MULTIPLY', tinte, in_); an = k.glatt(s.r_fuell, 0., .012); d = k.m('SUBTRACT', k.m('MULTIPLY_ADD', s.r_fuell, 1.02, -.012), hoch); rot = k.m('MULTIPLY', k.m('MULTIPLY', t, an), k.glatt(d, -.004, .004)); kante = k.m('MULTIPLY', k.m('MULTIPLY', t, an), k.m('MULTIPLY', k.glatt(k.m('ABSOLUTE', d), .030, 0.), k.glatt(d, -.012, 0.)))
        # Lichtkasten: zum Rand etwas dunkler, auf den Rollen rasch dunkel; weicher Schatten der Lupe
        rx = k.glatt(k.m('ABSOLUTE', x), .60, .90, 1., .80); rz = k.glatt(k.m('ABSOLUTE', q[1]), .72, 1.10, 1., .26); lx = k.m('SUBTRACT', x, s.r_lx); lz = k.m('SUBTRACT', q[1], LZ + .035); r = k.m('SQRT', k.m('ADD', k.m('MULTIPLY', lx, lx), k.m('MULTIPLY', lz, lz))); sch = k.glatt(r, RL - .02, RL + .15, .52, 1.); hell = k.m('MULTIPLY', k.m('MULTIPLY', k.m('MULTIPLY', rx, rz), sch), s.r_licht)
        lp = nt.nodes.new('ShaderNodeLightPath'); hell = k.m('MULTIPLY', hell, k.m('SUBTRACT', 1., lp.outputs['Is Diffuse Ray']))
        # Rot leuchtet kräftig, die Kante etwas heller
        far = k.mix(rot, k.v('SCALE', c, 1.75), (.56, .004, .022, 1)); far = k.mix(k.m('MULTIPLY', kante, .85), far, (1.8, .13, .13, 1)); L.new(far, b.inputs['Emission Color']); L.new(hell, b.inputs['Emission Strength']); L.new(k.v('SCALE', k.mix(rot, c, '#c01822'), .42), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .2; m.cycles.emission_sampling = 'NONE'; return m
    def linsenmat(s):
        """Glas der Lupe: zeigt das Band darunter V_-fach vergrößert (eigene scharfe Textur rund um die 79), am Rand leicht verzerrt; außerhalb des Bandes durchsichtig"""
        m = bpy.data.materials.new('lupenglas'); nt, b = nodes(m); k = K(nt); L = nt.links; P = k.xyz(k.koord('Object')); s.g_lauf = k.wert('lauf'); s.g_licht = k.wert('licht', 1.); s.g_x = k.wert('linse_x', 3.); s.regler += [s.g_lauf, s.g_licht, s.g_x]
        r = k.m('DIVIDE', k.m('SQRT', k.m('ADD', k.m('MULTIPLY', P[0], P[0]), k.m('MULTIPLY', P[2], P[2]))), RL); r4 = k.m('POWER', r, 5.); z_ = k.m('MULTIPLY', k.m('MULTIPLY_ADD', r4, .42, 1.), 1 / V_); x = k.m('MULTIPLY_ADD', P[0], z_, s.g_x); sw = k.m('SUBTRACT', LZ, k.m('MULTIPLY', P[2], z_)); sb = k.m('ADD', sw, s.g_lauf)
        grob = s.bandfarbe(k, x, sb); u = k.m('MULTIPLY_ADD', x, 1 / .32, .5); v = k.m('SUBTRACT', 1., k.m('DIVIDE', k.m('SUBTRACT', sb, LZ - .16), .32)); fein = k.bild(s.im79, u, v); nah = k.m('MULTIPLY', k.m('LESS_THAN', k.m('ABSOLUTE', k.m('SUBTRACT', u, .5)), .495), k.m('LESS_THAN', k.m('ABSOLUTE', k.m('SUBTRACT', v, .5)), .495)); c = k.mix(nah, grob, fein)
        rand = k.glatt(r, .72, 1.0, 1., .34); saum = k.glatt(r, .90, 1.0); c = k.mix(k.m('MULTIPLY', saum, .45), c, (.42, .62, .95, 1)); innen = k.glatt(k.m('ABSOLUTE', x), BB / 2 - .001, BB / 2 + .001, 1., 0.)
        # Glasglanz: ein weiches Fensterlicht spiegelt sich in der Wölbung und wandert beim Schwenken mit
        kas = lambda a, m0, w, f=.018: k.m('MULTIPLY', k.glatt(a, m0 - w - f, m0 - w), k.glatt(a, m0 + w + f, m0 + w)); T_ = k.N.new('ShaderNodeVectorTransform'); T_.vector_type = 'NORMAL'; T_.convert_from = 'WORLD'; T_.convert_to = 'OBJECT'; L.new(k.geo('Normal'), T_.inputs[0]); I = k.xyz(T_.outputs[0]); nx, nz = k.m('MULTIPLY_ADD', s.g_x, .30, I[0]), I[2]; gl = k.m('ADD', k.m('MULTIPLY', kas(nx, -.118, .020, .008), kas(nz, .078, .040, .008)), k.m('MULTIPLY', k.m('MULTIPLY', kas(nx, .120, .012, .008), kas(nz, -.115, .018, .010)), .5))
        far = k.v('ADD', k.v('SCALE', c, k.m('MULTIPLY', k.m('MULTIPLY', rand, 1.95), s.g_licht)), k.v('SCALE', k.farbe('#dfeaff'), k.m('MULTIPLY', gl, .75))); L.new(far, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; b.inputs['Base Color'].default_value = (.004, .005, .006, 1); b.inputs['Roughness'].default_value = .03; b.inputs['IOR'].default_value = 1.5
        gz = k.N.new('ShaderNodeBsdfGlass'); gz.inputs['Roughness'].default_value = 0.; gz.inputs['IOR'].default_value = 1.03; ad = k.N.new('ShaderNodeEmission'); L.new(k.v('SCALE', k.farbe('#dfeaff'), k.m('MULTIPLY', gl, .45)), ad.inputs[0]); a2 = k.N.new('ShaderNodeAddShader'); L.new(gz.outputs[0], a2.inputs[0]); L.new(ad.outputs[0], a2.inputs[1])
        mx = k.N.new('ShaderNodeMixShader'); L.new(innen, mx.inputs[0]); L.new(a2.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
    def arm(s, ms, mg, stahl, dunkel):
        zl = ZC - LZ
        # Stange an der rechten Kastenseite mit zwei Haltern
        b = Bau('armstange'); b.zyl((HX, HY, zl - .30), (HX, HY, zl + .30), .0135, ms, 28); [b.dreh([(0, 0), (.0135, 0), (.019, .004), (.021, .014), (.017, .026), (.008, .032), (0, .033)], (HX, HY, zl + q * .30), ms, 28, (0, 0, q)) for q in (-1, 1)]
        for q in (-1, 1):
            z = zl + q * .235; b.box((.016, .115, .062), (WB / 2 + .008, -.055, z), ms, .005); b.zug([(WB / 2 + .012, -.055, z), (WB / 2 + .040, -.075, z), (HX - .020, HY + .075, z), (HX, HY + .012, z)], .0115, ms, 16); b.zyl((HX, HY, z - .024), (HX, HY, z + .024), .0225, mg, 32)
            for y in (-.018, -.092): schraube(b, (WB / 2 + .016, y, z), .0085, stahl, dunkel, (1, 0, 0))
        s.an(glaetten(b.fertig(), 32))
        def glied(name, L_, z0):
            """Armglied entlang +X vom Ursprung, mit Gelenkhülsen; z0 = Versatz"""
            b = Bau(name); b.zug([(.030, 0, z0), (L_ * .5, 0, z0), (L_ - .030, 0, z0)], [.0115, .0135, .0115], ms, 20); return b
        b = glied('armglied1', LG, -.024); b.dreh([(.0145, -.036), (.0285, -.036), (.0305, -.033), (.0305, .033), (.0285, .036), (.0145, .036)], (0, 0, 0), mg, 40); b.dreh([(0, -.0325), (.027, -.0325), (.029, -.030), (.029, -.0175), (.027, -.0155), (0, -.0155)], (LG, 0, 0), mg, 40); b.zyl((.024, 0, -.024), (.040, 0, -.024), .0142, mg, 24)
        b.zug([(0, -.030, 0), (0, -.052, 0)], .0055, stahl, 14); b.dreh([(0, 0), (.015, 0), (.0165, .002), (.0165, .010), (.015, .012), (0, .012)], (0, -.050, 0), mg, 24, (0, -1, 0)); s.glied1 = s.an(glaetten(b.fertig((HX, HY, zl)), 32))
        b = glied('armglied2', LG, 0); b.dreh([(0, -.0135), (.027, -.0135), (.029, -.011), (.029, .0145), (.027, .017), (0, .017)], (0, 0, 0), mg, 40); b.dreh([(0, .017), (.0085, .017), (.0085, .024), (.0185, .024), (.020, .026), (.020, .036), (.0185, .038), (0, .038)], (0, 0, 0), ms, 32); b.dreh([(0, -.017), (.015, -.017), (.0165, -.015), (.0165, .015), (.015, .017), (0, .017)], (LG, 0, 0), mg, 32); s.glied2 = s.an(glaetten(b.fertig((HX, HY, zl)), 32))
        # Lupe: Ring, Glas, Gabel; Ursprung = Linsenmitte
        s.lupe = s.an(empty('lupe', (0, LY, zl))); b = Bau('lupenring'); a = (0, -1, 0); P = [(RL - .012, -.010), (RL - .012, .013), (RL - .008, .018), (RL - .002, .019), (RL + .004, .022), (RL + .016, .022), (RL + .023, .016), (RL + .024, .006), (RL + .021, .003), (RL + .021, -.003), (RL + .024, -.006), (RL + .024, -.016), (RL + .017, -.021), (RL + .003, -.021), (RL - .004, -.018), (RL - .012, -.010)]; b.dreh(P, (0, 0, 0), ms, 144, a)
        for z in (-1, 1): b.box((.050, .015, .008), (WR - .010, 0, z * .023), mg, .0025); b.zyl((WR, 0, z * .019), (WR, 0, z * .0275), .0155, mg, 32)
        b.zyl((WR, 0, -.031), (WR, 0, .031), .006, stahl, 18); b.box((.012, .032, .064), (RL + .026, 0, 0), mg, .003); [schraube(b, (RL + .010) * np.array((math.cos(w), 0, math.sin(w))) + (0, -.0220, 0), .0062, stahl, dunkel, w=w * 2) for w in np.radians((45, 135, 225, 315))]
        parent(glaetten(b.fertig(), 30), s.lupe); b = Bau('lupenglas'); n = 28; b.dreh([(RL - .010, .002)] + [((RL - .010) * math.cos(q), .002 + .030 * math.sin(q) ** 1.) for q in np.linspace(0, math.pi / 2, n)[1:]][:-1] + [(.0005, .032)], (0, 0, 0), s.linsenmat(), 128, a); g = parent(b.fertig(), s.lupe); g.visible_shadow = False
        for v in g.data.vertices: r = math.hypot(v.co.x, v.co.z); v.co.y = -(.002 + .030 * (1 - (r / (RL - .010)) ** 2))       # gleichmäßig gewölbt
        g.data.update()
    def lupe_lage(s, k):
        """Linsenmitte (x, y) und Drehung aus linse"""
        x = lerp(PARK[0], 0., k); return x, lerp(PARK[1], LY, k) - .26 * math.sin(math.pi * cl(k)) , math.radians(YAW0) * (1 - k)
    def stell(s, lauf, linse, fuell, licht):
        w = lauf * HUB; s.r_lauf.default_value = s.g_lauf.default_value = w; s.r_fuell.default_value = fuell; s.r_licht.default_value = s.g_licht.default_value = licht; s.strahl.energy = s.watt * licht
        for o, q in s.rollen: o.rotation_euler = (-(w - q * ZR - .04) / RO, 0, 0)
        x, y, a = s.lupe_lage(linse); s.lupe.location = (x, y, ZC - LZ); s.lupe.rotation_euler = (0, 0, a); s.r_lx.default_value = x if abs(x) < 2 else 3.; s.g_x.default_value = x
        wx, wy = x + WR * math.cos(a), y + WR * math.sin(a); dx, dy = wx - HX, wy - HY; d = min(math.hypot(dx, dy), 2 * LG - 1e-6); g = math.atan2(dy, dx); h = math.acos(d / (2 * LG)); g = g if g >= 0 else g + TAU      # Ellbogen immer auf derselben Seite
        a1 = g + h; s.glied1.rotation_euler = (0, 0, a1); s.glied2.location = (HX + LG * math.cos(a1), HY + LG * math.sin(a1), ZC - LZ); s.glied2.rotation_euler = (0, 0, g - h)
    def probe(s, t):
        L_ = [(6.90, 0., 0.), (7.72, .52, .34), (8.62, 1., 0.)]; lauf = 0. if t <= L_[0][0] else 1.
        for (t0, a, v0), (t1, b, v1) in zip(L_, L_[1:]):
            if t0 < t <= t1: h = t1 - t0; u = (t - t0) / h; c, d = b - a - v0 * h, (v1 - v0) * h; lauf = a + v0 * h * u + (10 * c - 4 * d) * u ** 3 + (-15 * c + 7 * d) * u ** 4 + (6 * c - 3 * d) * u ** 5       # stetige Geschwindigkeit und Beschleunigung
        return {'lauf': lauf + nachfedern(t, 8.60, .0035), 'linse': s5(.75, 1.95, t) * (1 - s5(6.75, 7.95, t)) + (nachfedern(t, 1.90, .008) if t < 6 else 0.), 'fuell': .54 * s5(10.4, 12.0, t), 'licht': 1.}

def pyramide(bx, bz, tx, tz, y0, y1):
    """Zahn: Stumpf von y0 nach y1 (nach −Y)"""
    V = [(-bx, y0, -bz), (bx, y0, -bz), (bx, y0, bz), (-bx, y0, bz), (-tx, y1, -tz), (tx, y1, -tz), (tx, y1, tz), (-tx, y1, tz)]; return V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
