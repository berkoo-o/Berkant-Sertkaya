# Stil „Die Druckmaschine“: Nachthalle, eine Papierbahn fließt über Stahlwalzen von hinten oben nach vorn unten, je Monat eine Titelseite; die Kamera taucht in das gedruckte Foto.
# Maße: 1 Einheit = Breite der Bahn. Station F = senkrechtes Bahnstück in der Ebene y = 0, Bildmitte des Fotos bei z = 0, Kamera kommt von −y. Darunter der Plattenzylinder, der 2026 druckt.
from neu import *
from netzbau import *
import bmesh
L = 1.40; FW, FH, FX, FY = .5625, 1.0, .045, .340                          # Seitenhöhe; Foto: Breite, Höhe, Abstand von links und von oben
FXM = FX + FW / 2 - .5; FM = L - FY - FH / 2                               # Fotomitte: x auf der Bahn, Höhe über dem unteren Seitenrand
RC = L / math.pi; LINSE = 43.5; D0 = abstand(FH, LINSE) * .997             # Plattenzylinder: Umfang = zwei Seiten
MON = dict(zip(ZWOELF, MONATE)); MON |= {'berlin': 'Januar', 'zapf': 'Februar', 'kerzen': 'Juli', 'laden': 'Oktober'}
KOPF = {'januar': 'Maduro gefangen', 'berlin': 'Berlin ohne Licht', 'februar': 'Angriff auf den Iran', 'zapf': 'Tanken so teuer wie nie', 'maerz': 'Wal Timmy gestrandet', 'april': 'Vier Menschen am Mond', 'mai': 'Hantavirus an Bord', 'juni': 'Hitzerekord',
        'juli': 'Spanien ist Weltmeister', 'kerzen': 'Anschlag auf den CSD', 'august': 'Drohne am Flughafen', 'september': 'AfD gewinnt in Sachsen-Anhalt', 'oktober': 'Zehntausende auf der Straße', 'laden': 'Läden geplündert', 'november': 'Republikaner verlieren den Kongress', 'dezember': 'Luftschlag auf Kuba'}
SATZ = ['Am dritten Januar nehmen US-Soldaten Venezuelas Präsidenten Maduro gefangen.', 'Am selben Tag gehen in Berlin nach einem Brandanschlag für 45.000 Haushalte die Lichter aus.', 'Im Februar greifen die USA und Israel den Iran an, danach wird Tanken so teuer wie nie.', 'Im März strandet Wal Timmy in der Ostsee.',
        'Im April fliegen vier Menschen um den Mond, weiter weg von der Erde als je ein Mensch zuvor.', 'Im Mai bricht auf einem Kreuzfahrtschiff das Hantavirus aus.', 'Im Juni fällt der Hitzerekord.', 'Im Juli wird Spanien Weltmeister.', 'Im August liegt am Flughafen Leipzig eine Drohne mit Sprengstoff.',
        'Im September gewinnt die AfD in Sachsen-Anhalt.', 'Im Oktober gehen Zehntausende junge Menschen auf die Straße.', 'Im November verlieren Trumps Republikaner den Kongress.', 'Im Dezember bombardieren die USA Kuba.']
EIGEN = {'januar': 0, 'berlin': 1, 'februar': 2, 'zapf': 2, 'maerz': 3, 'april': 4, 'mai': 5, 'juni': 6, 'juli': 7, 'kerzen': 7, 'august': 8, 'september': 9, 'oktober': 10, 'laden': 10, 'november': 11, 'dezember': 12, 'leer': 3, 'titel': 0}
SZENEN = ['januar', 'berlin', 'februar', 'zapf', 'maerz', 'april', 'mai', 'juni', 'juli', 'kerzen', 'august', 'september', 'oktober', 'laden', 'november', 'dezember']
# Reihenfolge auf der Bahn, Platz k = Abschnitt k·L … (k+1)·L, größeres k = weiter oben am Zulauf
BAHN_A = {0: 'titel', **{i + 1: m for i, m in enumerate(ZWOELF)}, 13: 'leer', 14: 'januar'}; BAHN_B = {15 - i: m for i, m in enumerate(SZENEN)}
def auf_a(k): return BAHN_A.get(k) or ZWOELF[(k - 1 if k < 0 else k - 14) % 12]
def auf_b(k): return BAHN_B.get(k) or ZWOELF[(-k - 1) % 12]
# ---------- Seiten als Bild ----------
P1 = 1150                                                                  # Bildpunkte je Einheit
def _zeilen(f, text, b):
    Z, z = [], ''
    for w in text.split():
        q = (z + ' ' + w).strip()
        if f.getlength(q) <= b or not z: z = q
        else: Z.append(z); z = w
    return Z, z
def seitenbild(k):
    """eine Titelseite, Druckfarbe auf Weiß; das Fotofeld bleibt frei (kommt im Shader dazu)"""
    w, h = P1, round(L * P1); im = Image.new('RGB', (w, h), 'white'); d = ImageDraw.Draw(im); X = lambda v: round(v * P1); s = (17, 17, 19); rot = (190, 18, 28)
    if k == 'titel':
        f = font('font_IT800.ttf', X(.352)); b = d.textbbox((0, 0), '2026', font=f); d.text(((w - b[2] - b[0]) / 2, X(TY) - b[1]), '2026', font=f, fill=(6, 6, 7)); u = X(TY + .264 + .055); d.rectangle((X(.045), u, X(.955), u + X(.012)), fill=rot); spalten(d, X, .045, .955, TY + .264 + .10, L - .05, 0, 3); d.rectangle((X(.045), X(.05), X(.955), X(.053)), fill=s); return im
    f = font('font_IT800.ttf', X(.062)); b = d.textbbox((0, 0), '2026', font=f); m = (w - (b[2] - b[0])) / 2; d.text((m - b[0], X(.032) - b[1]), '2026', font=f, fill=s); y = X(.055)
    for q in (0, X(.010)): d.rectangle((X(.045), y - X(.006) + q, m - X(.03), y - X(.006) + q + 1), fill=s); d.rectangle((w - m + X(.03), y - X(.006) + q, X(.955), y - X(.006) + q + 1), fill=s)
    d.rectangle((X(.045), X(.0945), X(.955), X(.0985)), fill=rot)
    if k == 'leer':
        mo = Image.new('L', (w, h), 0); e = ImageDraw.Draw(mo); f = font('font_IT800.ttf', X(.158)); e.text((X(.04), X(.118) - f.getbbox('H')[1]), 'Oktember', font=f, fill=255); f = font('font_IT800.ttf', X(.062)); e.text((X(.045), X(.262)), 'Vermdonu eiroln gsata', font=f, fill=235)
        a = np.asarray(mo, float) / 255; rs = np.random.RandomState(5); H_, W_ = a.shape; yy, xx = np.mgrid[0:H_, 0:W_].astype(float); n1 = zoom(rs.rand(12, 9), (H_ / 12, W_ / 9), order=3)[:H_, :W_]; from scipy.ndimage import map_coordinates, uniform_filter1d
        a = map_coordinates(a, [yy + 60 * (n1 - .5) + 16 * np.sin(xx / 47.), xx - 70 * (n1 - .5)], order=1); a = .62 * uniform_filter1d(uniform_filter1d(a, 150, 1), 90, 1) + .38 * uniform_filter1d(gaussian_filter(a, 5), 60, 1); st = zoom(rs.rand(H_ // 5 + 1, 4), (5, W_ / 4), order=1)[:H_, :W_]; a = np.clip(a * (.75 + .6 * st) * 1.25, 0, 1)
        q = np.asarray(im, float); im = Image.fromarray((q * (1 - a[..., None]) + np.array((22, 22, 25)) * a[..., None]).astype(np.uint8)); d = ImageDraw.Draw(im)
    else:
        f = font('font_IT800.ttf', X(.158)); d.text((X(.045) - f.getbbox(MON[k])[0], X(.118) - f.getbbox('H')[1]), MON[k], font=f, fill=(10, 10, 12)); g = .072; f = font('font_IT600.ttf', X(g))
        while f.getlength(KOPF[k]) > X(.905): g -= .001; f = font('font_IT600.ttf', X(g))
        d.text((X(.045), X(.2925) - (f.getbbox('H')[1] + f.getbbox('H')[3]) / 2), KOPF[k], font=f, fill=s)
    d.rectangle((X(FX) - 2, X(FY) - 2, X(FX + FW) + 1, X(FY + FH) + 1), outline=(90, 90, 92), width=2); i = EIGEN[k]
    f = font('font_IT600.ttf', X(.0335)); y = FY - .006
    Z, r = _zeilen(f, SATZ[i], X(.955 - FX - FW - .032))
    for z in Z + [r]: d.text((X(FX + FW + .032), X(y)), z, font=f, fill=s); y += .0405
    d.rectangle((X(FX + FW + .032), X(y + .014), X(.955), X(y + .014) + 1), fill=s); spalten(d, X, FX + FW + .032, .955, y + .032, FY + FH, i + 1, 1); return im
def spalten(d, X, x0, x1, y0, y1, i, n):
    """Blocksatz aus den geprüften Sätzen"""
    f = font('font_Overpass.ttf', X(.0205), 400); lu = .026; b = (x1 - x0 - lu * (n - 1)) / n; txt = ' '.join(SATZ[(i + q) % 13] for q in range(13)); Z, r = _zeilen(f, txt, X(b)); Z = (Z + Z)[:]; j = 0
    for c in range(n):
        y = y0; x = x0 + c * (b + lu)
        if c: d.rectangle((X(x - lu / 2), X(y0), X(x - lu / 2) + 1, X(y1)), fill=(120, 120, 122))
        while y + .024 < y1:
            W_ = Z[j % len(Z)].split(); l = sum(f.getlength(q) for q in W_); g = (X(b) - l) / max(1, len(W_) - 1); px = X(x)
            for q in W_: d.text((px, X(y)), q, font=f, fill=(38, 38, 41)); px += f.getlength(q) + g
            y += .0272; j += 1
TY = .50                                                                   # Oberkante der großen 2026 auf dem Titelblatt
# ---------- Bahnverlauf (y, z, Radius, Art) in Laufrichtung ----------
NEIG = math.radians(13)
ECKEN = [(12.6, 13.6), (8.3, 12.4, .17, 'gummi'), (7.7, 8.9, .20, 'stahl'), (5.3, 8.1, .17, 'stahl'), (4.8, 5.6, .20, 'gummi'), (2.7, 4.9, .17, 'stahl'), (2.35, 3.15, .20, 'stahl'), (0., 2.42, .19, 'stahl'), (0., None, RC, 'platte'), (-2.75, None, .22, 'stahl'), (-3.05, -8.)]
ZC = -1.55                                                                 # Höhe der Achse des Plattenzylinders
def verlauf():
    """Punktliste der Bahnmitte, Walzen (Mitte, Radius, Art, Drehsinn) und Bogenlänge von F und der Druckstelle"""
    n = Vector((0, -math.cos(NEIG), -math.sin(NEIG))); u = Vector((0, math.sin(NEIG), -math.cos(NEIG))); q = Vector((0, -RC, ZC)) + u * RC; k = -q.y / n.y; e = q + n * k                                    # Schnittpunkt der beiden Tangenten am Plattenzylinder
    E = [list(x) for x in ECKEN]; E[8][1] = e.z; E[9][1] = e.z + (2.75) * -math.tan(NEIG); Q = [Vector((0, x[0], x[1])) for x in E]; P = [Q[0]]; W_ = []
    for i in range(1, len(Q) - 1):
        a, b, r, art = Q[i - 1], Q[i + 1], E[i][2], E[i][3]; d1, d2 = (Q[i] - a).normalized(), (b - Q[i]).normalized(); th = d1.angle(d2); l = r * math.tan(th / 2); p0 = Q[i] - d1 * l; c = (d2 - d1).normalized(); m = Q[i] + c * (r / math.cos(th / 2)); r0 = p0 - m; sg = 1 if (Vector((1, 0, 0)).cross(r0)).dot(d1) > 0 else -1; N = max(8, round(th / .06))
        la = (p0 - P[-1]).length
        for j in range(1, max(2, round(la / .12))): P.append(P[-1].lerp(p0, 1 / (max(2, round(la / .12)) - j + 1)))
        P += [m + Matrix.Rotation(sg * th * j / N, 3, 'X') @ r0 for j in range(N + 1)]; W_.append((m, r, art, sg))
    P.append(Q[-1]); A = np.array(P); B = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); iF = np.argmin(np.abs(A[:, 2]) + 9 * (np.abs(A[:, 1]) > 1e-6)); sF = B[iF] + A[iF, 2]
    iN = np.argmin(np.linalg.norm(A - np.array(q), axis=1)); return A, B, W_, sF, B[iN]
PFAD, BOG, WALZEN, SF, SN = verlauf()
# ---------- Fahrplan der Bahn ----------
def _plan():
    """S(t) für Strecke A: Geschwindigkeit aus Stützstellen, Spitze so gewählt, dass bei 5,45 s die leere Seite an F steht und bei 0 die 2026 frisch gedruckt ist"""
    from scipy.interpolate import PchipInterpolator
    t = np.linspace(0, 5.45, 1091); g = PchipInterpolator([0, .45, 1.3, 3.0, 4.15, 4.8, 5.45], [.55, .9, 0, 0, .30, .10, .10])(t); h = PchipInterpolator([0, .45, 1.5, 2.8, 4.15, 5.45], [0, 0, 1, 1, 0, 0])(t); I = lambda v: np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(t))])
    S1 = SF + 13 * L + FM; S0 = SN + SD + L - TY - .132; a, b = I(np.maximum(g, 0)), I(h); k = (S1 - S0 - a[-1]) / b[-1]; print('Bahn: Spitze', round(k, 2), 'Einheiten je s'); return t, S0 + a + k * b, S1
SD = .60                                                                   # so weit ist die Mitte der 2026 bei t = 0 hinter der Druckstelle
_PL = None
def s_a(t):
    global _PL
    if _PL is None: _PL = _plan()
    T_, S_, S1 = _PL
    if t <= 0: return float(S_[0] + t * .55)
    if t < 5.45: return float(np.interp(t, T_, S_))
    x = t - 5.45; rest = L - .10 * .25; return S1 + .10 * (min(x, .5) - min(x, .5) ** 2 / 1.) + rest * s5(5.42, 6.32, t)
def platz_b(k): return next(i for i, m in BAHN_B.items() if m == k)
def s_steht(k): return SF + platz_b(k) * L + FM
def wechsel(t, t0, t1, von, nach):
    """Baustein für alle zwölf Monatswechsel: Kamera löst sich aus Foto „von“, die Bahn zieht nach oben weiter, Kamera taucht in „nach“. Gibt (S, Kamera, Leben von, Leben nach) zurück"""
    u = cl((t - t0) / (t1 - t0)); a, b = s_steht(von), s_steht(nach); S = lerp(a, b, s5(.12, .80, u)); k = math.sin(math.pi * u) ** 2; k = 1 - (1 - k) ** 1.6; d = lerp(D0, 2.95, k); q = Vector((FXM, 0, 0)).lerp((0., 0, .13), k); o = q + Vector((.42 * k, -d, .10 * k))
    return S, (o, q, LINSE), 1 - ss(.05, .30, u), ss(.70, .95, u)
# ---------- Kamera Strecke A ----------
KA = [(0., (-.10, -2.28, -1.16)), (.7, (.05, -2.75, -.92)), (1.5, (.75, -5.6, .9)), (2.45, (1.25, -8.3, 3.1)), (3.25, (.85, -5.6, 1.5)), (4.0, (.36, -3.25, .42)), (4.75, (.22, -2.98, .26)), (5.5, (.16, -2.90, .22))]
KZ = [(0., (0, -.86, -1.94)), (.7, (0, -.82, -1.72)), (1.5, (.05, 0, -.2)), (2.45, (0, 1.6, 2.0)), (3.25, (0, .4, .7)), (4.0, (0, 0, .10)), (4.75, (0, 0, .05)), (5.5, (0, 0, .05))]
KL = [(0., (25.,)), (.7, (26.,)), (1.5, (31.,)), (2.45, (36.,)), (3.25, (39.,)), (4.0, (42.,)), (4.75, (43.5,)), (5.5, (43.5,))]
def kam_a(t):
    k = s5(5.45, 6.55, t); p, z, l = spline(KA, t), spline(KZ, t), spline(KL, t)[0]; return p.lerp((FXM, -D0, 0), k), z.lerp((FXM, 0, 0), k), lerp(l, LINSE, k)
# ---------- Stoffe ----------
def _foto(k):
    if k in BILD and os.path.exists(pfad(k)): return k
    da = [q for q in BILD if os.path.exists(pfad(q))]; return da[sorted(BILD).index(k) % len(da)] if k in BILD and da else None
def seitenstoff(k, leben):
    """Papier mit Druckfarbe; Foto gedruckt (Raster, flauer, vom Hallenlicht beschienen) oder leuchtend (leben = 1: reine Emission)"""
    def f(nt, b):
        N, K = nt.nodes, nt.links; uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'seite'; t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(np.asarray(seitenbild(k), float) / 255, 'd_' + k); t.extension = 'EXTEND'; K.new(uv.outputs[0], t.inputs[0]); col = t.outputs[0]
        tc = N.new('ShaderNodeMapping'); tc.inputs['Scale'].default_value = (1, L, 1); K.new(uv.outputs[0], tc.inputs[0]); pv = tc.outputs[0]; fas = _rau(nt, pv, 190., 6, .3, .7, .90, 1.03, 1.2); wolk = _rau(nt, pv, 9., 3, .3, .7, .95, 1.02); fk = k if k == 'leer' or k == 'titel' else _foto(k)
        glanz = None
        if k not in ('leer', 'titel') and fk:
            m = N.new('ShaderNodeMapping'); m.vector_type = 'POINT'; m.inputs['Scale'].default_value = (1 / FW, L / FH, 1); m.inputs['Location'].default_value = (-FX / FW, -(L - FY - FH) / FH, 0); K.new(uv.outputs[0], m.inputs[0]); s_ = N.new('ShaderNodeSeparateXYZ'); K.new(m.outputs[0], s_.inputs[0]); fac = None
            for q in (0, 1):
                a = N.new('ShaderNodeMath'); a.operation = 'COMPARE'; a.inputs[1].default_value = .5; a.inputs[2].default_value = .5; K.new(s_.outputs[q], a.inputs[0])
                if fac is None: fac = a.outputs[0]
                else: b_ = N.new('ShaderNodeMath'); b_.operation = 'MULTIPLY'; K.new(fac, b_.inputs[0]); K.new(a.outputs[0], b_.inputs[1]); fac = b_.outputs[0]
            g = N.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(pfad(fk), check_existing=True); g.extension = 'EXTEND'; K.new(m.outputs[0], g.inputs[0]); hsv = N.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = .82; hsv.inputs['Value'].default_value = 1.55; K.new(g.outputs[0], hsv.inputs['Color']); fc = _misch(nt, .055, hsv.outputs[0], '#efe6d6')
            r = N.new('ShaderNodeMapping'); r.inputs['Rotation'].default_value = (0, 0, math.radians(45)); r.inputs['Scale'].default_value = (150 * TAU / 2,) * 3; K.new(pv, r.inputs[0]); sp = N.new('ShaderNodeSeparateXYZ'); K.new(r.outputs[0], sp.inputs[0]); w_ = []
            for q in (0, 1): a = N.new('ShaderNodeMath'); a.operation = 'SINE'; K.new(sp.outputs[q], a.inputs[0]); w_.append(a.outputs[0])
            a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; K.new(w_[0], a.inputs[0]); K.new(w_[1], a.inputs[1]); fc = _mal(nt, fc, _bereich(nt, a.outputs[0], -.7, .7, .80, 1.20)); col = _misch(nt, fac, col, fc)
        c = _mal(nt, _mal(nt, _misch(nt, 1., col, col), fas), wolk); mu = N.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = (.86, .815, .73); K.new(c, mu.inputs[0]); K.new(mu.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .25
        bw = N.new('ShaderNodeRGBToBW'); K.new(t.outputs[0], bw.inputs[0]); hoch = _rau(nt, pv, 150., 6, .25, .75, 0., 1., 1.); K.new(_bump(nt, hoch, .22, .0016), b.inputs['Normal'])
        if k == 'titel':                                                   # nasse Farbe: glatt und spiegelnd, trocknet nicht
            K.new(_bereich(nt, bw.outputs[0], .05, .6, .13, .62), b.inputs['Roughness']); K.new(_bereich(nt, bw.outputs[0], .05, .6, .9, .22), b.inputs['Specular IOR Level']); K.new(_bereich(nt, bw.outputs[0], .05, .6, .8, 0.), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .05
        else: K.new(_bereich(nt, bw.outputs[0], .05, .6, .38, .62), b.inputs['Roughness'])
        if k not in ('leer', 'titel') and fk:
            e = N.new('ShaderNodeEmission'); et = N.new('ShaderNodeTexImage'); et.image = bildtextur(fk); et.extension = 'EXTEND'; K.new(m.outputs[0], et.inputs[0]); K.new(et.outputs[0], e.inputs[0]); v = N.new('ShaderNodeValue'); v.name = 'LEBEN'; v.outputs[0].default_value = 0.; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; K.new(v.outputs[0], a.inputs[0]); K.new(fac, a.inputs[1])
            x = N.new('ShaderNodeMixShader'); K.new(a.outputs[0], x.inputs[0]); K.new(b.outputs[0], x.inputs[1]); K.new(e.outputs[0], x.inputs[2]); o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); K.new(x.outputs[0], o.inputs[0]); leben[k] = v.outputs[0]
    mt = G_('n2_seite_' + k, f); mt.cycles.emission_sampling = 'NONE'; return mt
def stahl_poliert(nt, b):
    b.inputs['Metallic'].default_value = 1; b.inputs['Base Color'].default_value = srgb('#b9bfc6'); v = _map(nt, (3, 40, 40)); w = _map(nt, (140, 2, 2)); K = nt.links; a = nt.nodes.new('ShaderNodeMath'); a.operation = 'ADD'; K.new(_rau(nt, v, 1.4, 5, .3, .7, .10, .22), a.inputs[0]); K.new(_rau(nt, w, 1., 3, .3, .7, 0., .10), a.inputs[1]); K.new(a.outputs[0], b.inputs['Roughness'])
def gummi(nt, b): b.inputs['Base Color'].default_value = srgb('#1d1f22'); nt.links.new(_rau(nt, _map(nt, (1, 1, 1)), 14., 5, .3, .7, .30, .48), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5
def lack(c, r0=.30, r1=.52):
    def f(nt, b):
        v = _map(nt, (1, 1, 1)); fl = _rau(nt, v, 2.3, 7, .30, .72, .62, 1.10, .6); c_ = nt.nodes.new('ShaderNodeRGB'); c_.outputs[0].default_value = srgb(c); nt.links.new(_mal(nt, c_.outputs[0], fl), b.inputs['Base Color']); nt.links.new(_rau(nt, v, 11., 5, .3, .7, r0, r1), b.inputs['Roughness']); b.inputs['Metallic'].default_value = .25
    return f
# ---------- Bahn als Netz mit Geometrie-Knoten ----------
def pfadkurve():
    cu = bpy.data.curves.new('n2_pfad', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(PFAD) - 1); sp.points.foreach_set('co', np.concatenate([PFAD, np.ones((len(PFAD), 1))], 1).ravel()); o = link(bpy.data.objects.new('n2_pfad', cu)); return o
def knotenbaum(name, pf, leer):
    """legt jeden Netzpunkt (Bahnkoordinate w, Querlage x) auf den Pfad: Bogenlänge = S − w; S steht als x-Ort eines leeren Objekts"""
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, K = g.nodes, g.links; i, o = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT'; a.inputs[0].default_value = 'w'; s = N.new('GeometryNodeObjectInfo'); s.inputs[0].default_value = leer; p = N.new('GeometryNodeObjectInfo'); p.inputs[0].default_value = pf; x = N.new('ShaderNodeSeparateXYZ'); K.new(s.outputs['Location'], x.inputs[0]); m = N.new('ShaderNodeMath'); m.operation = 'SUBTRACT'; K.new(x.outputs[0], m.inputs[0]); K.new(a.outputs[0], m.inputs[1])
    c = N.new('GeometryNodeSampleCurve'); c.mode = 'LENGTH'; c.use_all_curves = True; K.new(p.outputs['Geometry'], c.inputs['Curves']); K.new(m.outputs[0], c.inputs['Length']); po = N.new('GeometryNodeInputPosition'); px = N.new('ShaderNodeSeparateXYZ'); K.new(po.outputs[0], px.inputs[0]); q = N.new('ShaderNodeSeparateXYZ'); K.new(c.outputs['Position'], q.inputs[0]); r = N.new('ShaderNodeCombineXYZ'); K.new(px.outputs[0], r.inputs[0]); K.new(q.outputs[1], r.inputs[1]); K.new(q.outputs[2], r.inputs[2])
    z = N.new('GeometryNodeSetPosition'); K.new(i.outputs[0], z.inputs['Geometry']); K.new(r.outputs[0], z.inputs['Position']); K.new(z.outputs[0], o.inputs[0]); return g
def bahn(name, plan, k0, k1, stoff, pf):
    """Bahn mit den Seiten plan(k) auf den Plätzen k0 … k1−1; gibt (Objekt, leeres Objekt für S) zurück"""
    nz, nx = 56, 2; me = bpy.data.meshes.new(name); V, F, U, I, W_ = [], [], [], [], []; art = []
    for k in range(k0, k1):
        n = plan(k); mi = art.index(n) if n in art else (art.append(n), len(art) - 1)[1]; b = len(V)
        for j in range(nz + 1):
            for i in range(nx + 1): V.append((i / nx - .5, 0, 0)); U.append((i / nx, j / nz)); W_.append((k + j / nz) * L)
        for j in range(nz):
            for i in range(nx): a = b + j * (nx + 1) + i; F.append((a, a + 1, a + nx + 2, a + nx + 1)); I.append(mi)
    me.from_pydata(V, [], F); [me.materials.append(stoff(n)) for n in art]; me.polygons.foreach_set('material_index', I); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); u = me.uv_layers.new(name='seite'); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); u.data.foreach_set('uv', np.array(U, np.float32)[li].ravel()); at = me.attributes.new('w', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.array(W_, np.float32)); me.update()
    o = link(bpy.data.objects.new(name, me)); e = empty(name + '_S'); md = o.modifiers.new('bahn', 'NODES'); md.node_group = knotenbaum(name, pf, e); return o, e
# ---------- Maschine ----------
def walze(r, art, st):
    """Walze um die x-Achse mit Zapfen, Stirnlöchern und Schmierring"""
    n = Netz('n2_walze_' + art); m = {'stahl': st['poliert'], 'gummi': st['gummi'], 'platte': st['platte']}[art]; ri = r - .004; n.dreh([(ri * .55, -.585), (ri - .012, -.585), (ri, -.573), (ri, .573), (ri - .012, .585), (ri * .55, .585)], (0, 0, 0), m, 96 if r > .3 else 56, (1, 0, 0))
    for s in (-1, 1):
        n.dreh([(ri * .55, 0), (ri * .55, -.02), (.055, -.02), (.055, .06), (0.001, .06)], (s * .585, 0, 0), st['dunkel'], 32, (s, 0, 0))
        for j in range(6): a = TAU * j / 6; n.zyl((s * .580, ri * .76 * math.cos(a), ri * .76 * math.sin(a)), (s * .592, ri * .76 * math.cos(a), ri * .76 * math.sin(a)), ri * .10, st['dunkel'], 12)
    return n.netz()
def druckform(st):
    """erhabene, spiegelverkehrte 2026 auf dem Plattenzylinder, nass von Farbe. Winkel so, dass sie auf dem Papier genau das Titelblatt trifft"""
    cu = bpy.data.curves.new('n2_zahl', 'FONT'); cu.body = '2026'; cu.font = bpy.data.fonts.load(f'{D}/font_IT800.ttf'); cu.size = 1; cu.extrude = .5; cu.resolution_u = 8; o = bpy.data.objects.new('n2_zahl', cu); link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); V = np.array([v.co for v in bm.verts]); lo, hi = V.min(0), V.max(0); g = .905 / (hi[0] - lo[0]); [setattr(v, 'co', Vector(((v.co.x - (lo[0] + hi[0]) / 2) * g, (v.co.y - (lo[1] + hi[1]) / 2) * g, v.co.z))) for v in bm.verts]; hh = (hi[1] - lo[1]) * g / 2
    for y in np.arange(-hh + .012, hh, .014): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0), plane_no=(0, 1, 0))
    return bm, me, hh
    PL = WALZEN[7]; u = math.atan2(-math.cos(NEIG), math.sin(NEIG)); n = Netz('n2_druckform'); X_ = []; bm.verts.index_update()
    for v in bm.verts: a = u + PL[3] * (SD - v.co.y) / RC; r = RC - .0025 if v.co.z > 0 else RC - .024; X_.append((v.co.x, r * math.cos(a), r * math.sin(a)))
    F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); n.add(X_, F, st['nass']); return n.netz()
def wange(n, P, st, x=.60, d=.13, aussen=True):
    """zwei Seitenwangen aus einem Vieleck (y, z) mit Gurt an der Kante und Schraubenreihe"""
    P = np.array(P, float); K = len(P)
    if sum(P[i][0] * P[(i + 1) % K][1] - P[(i + 1) % K][0] * P[i][1] for i in range(K)) < 0: P = P[::-1]
    for s in (-1, 1):
        a, b = sorted((s * x, s * (x + d))); n.prisma([tuple(p) for p in (P[::-1])], a, b, st['lack'], 'x')
        for i in range(K):
            p, q = P[i], P[(i + 1) % K]; l = np.linalg.norm(q - p); w = math.atan2(q[1] - p[1], q[0] - p[0]); m = (p + q) / 2; nn = np.array([math.sin(w), -math.cos(w)]); c = m + nn * .012
            n.box((d + .07, l + .024, .024), (s * (x + d / 2), c[0], c[1]), st['kante'], .006, (w, 0, 0))
            if l > .5:
                for j in range(int(l / .22)): z = p + (q - p) * (j + .5) / int(l / .22) - nn * .07; [n.zyl((s * (x + d - .004), z[0], z[1]), (s * (x + d + .014), z[0], z[1]), .016, st['schraube'], 6)]
def lager(n, m, r, st, x=.60, d=.13):
    """Lagergehäuse innen und außen"""
    R_ = min(max(r * .62, .11), .24)
    for s in (-1, 1):
        n.dreh([(R_, 0), (R_, .045), (R_ * .86, .06), (R_ * .5, .06), (R_ * .42, .085), (.001, .085)], (s * (x + d), m.y, m.z), st['guss'], 36, (s, 0, 0)); n.dreh([(R_ * .92, 0), (R_ * .92, .012), (.06, .012)], (s * x, m.y, m.z), st['guss'], 36, (-s, 0, 0))
        for j in range(8): a = TAU * (j + .5) / 8; n.zyl((s * (x + d + .05), m.y + R_ * .74 * math.cos(a), m.z + R_ * .74 * math.sin(a)), (s * (x + d + .074), m.y + R_ * .74 * math.cos(a), m.z + R_ * .74 * math.sin(a)), .013, st['schraube'], 6)
def buehne(n, x0, x1, y0, y1, z, st, gel=('x1', 'y0')):
    """Laufsteg mit Gitterrost, Rahmen und Geländer"""
    n.box((x1 - x0, .05, .09), ((x0 + x1) / 2, y0, z), st['lack'], .008); n.box((x1 - x0, .05, .09), ((x0 + x1) / 2, y1, z), st['lack'], .008); n.box((.05, y1 - y0, .09), (x0, (y0 + y1) / 2, z), st['lack'], .008); n.box((.05, y1 - y0, .09), (x1, (y0 + y1) / 2, z), st['lack'], .008)
    for y in np.arange(y0 + .07, y1 - .03, .075): n.box((x1 - x0 - .04, .008, .05), ((x0 + x1) / 2, y, z + .015), st['rost'])
    for q in gel:
        A, B = {'x1': ((x1, y0), (x1, y1)), 'x0': ((x0, y0), (x0, y1)), 'y0': ((x0, y0), (x1, y0)), 'y1': ((x0, y1), (x1, y1))}[q]; A, B = Vector((*A, z)), Vector((*B, z)); l = (B - A).length; k = max(1, round(l / .8))
        for j in range(k + 1): p = A.lerp(B, j / k); n.zyl(p, p + Vector((0, 0, .95)), .019, st['rohr'], 8)
        for h in (.5, .95): n.zyl(A + Vector((0, 0, h)), B + Vector((0, 0, h)), .021 if h > .9 else .014, st['rohr'], 10)
        n.box(((B - A).x + .01 or .01, (B - A).y + .01 or .01, .10), tuple((A + B) / 2 + Vector((0, 0, .09))), st['lack'])
def maschine(st):
    """alles Feste: Wangen je Turm, Lager, Traversen, Gegendruckzylinder-Lager, Leitungen, Schaltkästen, Bühnen"""
    n = Netz('n2_maschine'); u = -6.
    T = [[(-1.18, u), (1.05, u), (1.05, 2.05), (.72, 2.72), (.03, 2.72), (.03, -.80), (-.10, -.62), (-.80, -.62), (-1.18, -1.05)],                               # Druckturm mit Station F
         [(-3.15, u), (-2.42, u), (-2.42, -2.45), (-2.55, -2.30), (-2.95, -2.30), (-3.15, -2.45)], [(2.12, u), (3.55, u), (3.55, 4.75), (3.2, 5.25), (2.45, 5.25), (2.12, 4.9)],
         [(4.72, u), (6.2, u), (6.2, 8.0), (5.8, 8.5), (5.05, 8.5), (4.72, 8.1)], [(7.6, u), (9.2, u), (9.2, 12.3), (8.8, 12.9), (8.0, 12.9), (7.6, 12.5)]]
    for P in T: wange(n, P, st)
    for m, r, art, sg in WALZEN: lager(n, m, r, st)
    g = gegendruck(); lager(n, g, RC * .8, st)
    for y, z in ((.62, 1.5), (.62, .2), (.62, -1.2), (.85, -2.9), (2.95, 2.4), (2.95, .6), (5.45, 6.4), (5.45, 4.2), (8.4, 10.6), (8.4, 8.)): n.zyl((-.60, y, z), (.60, y, z), .055, st['rohr'], 16)
    for y, z, h in ((.95, 1.0, 1.1), (3.3, 3.2, 1.2), (5.9, 6.3, 1.4)): n.box((1.18, .04, h), (0, y, z), st['blech'], .01)              # Rückwände hinter der Bahn
    for s in (-1, 1):                                                       # Leitungen und Kästen außen
        x = s * .80
        for j in range(3): q = .30 + j * .09; n.zug([(x, q, -5.9), (x, q, .9 - .12 * j), (x, q + .06, 1.02 - .12 * j), (x, 1.2, 1.05 - .12 * j), (x, 2.2, 1.05 - .12 * j), (x, 2.3, 1.15 - .12 * j), (x, 2.3 + .09 * j, 4.2)], .021, st['rohr' if j else 'kupfer'], 8)
        n.box((.16, .34, .46), (s * .83, .78, -.25), st['kasten'], .012); n.box((.012, .30, .42), (s * .915, .78, -.25), st['lack'], .004); n.box((.18, .42, .62), (s * .84, 2.9, 3.6), st['kasten'], .012); n.box((.20, .5, .30), (s * .85, -.62, -2.75), st['kasten'], .015)
        n.zyl((s * .73, -.62, -2.35), (s * 1.12, -.62, -2.35), .15, st['guss'], 28); [n.dreh([(.152, 0), (.172, .004), (.172, .012), (.152, .016)], (s * (.80 + .035 * j), -.62, -2.35), st['guss'], 28, (s, 0, 0)) for j in range(8)]
        n.ring(.13, (s * .90, .28, 1.75), st['poliert'], .013, 32, 8, (1, 0, 0)); n.zyl((s * .73, .28, 1.75), (s * .91, .28, 1.75), .022, st['poliert'], 12); [n.zyl((s * .90, .28, 1.75), (s * .90, .28 + .13 * math.cos(a), 1.75 + .13 * math.sin(a)), .008, st['poliert'], 6) for a in (0.5, 2.6, 4.7)]
        for z in (-1.95, -1.80): n.box((.05, .10, .10), (s * .765, -1.02, z), st['guss'], .008)
    buehne(n, .92, 1.62, .1, 3.4, 1.55, st, ('x1', 'y0')); buehne(n, -1.62, -.92, .1, 3.4, 1.55, st, ('x0', 'y0')); buehne(n, .92, 1.62, 3.5, 6.0, 4.4, st, ('x1', 'y0')); buehne(n, -1.62, -.92, 3.5, 6.0, 4.4, st, ('x0', 'y0'))
    for s in (-1, 1):                                                       # Leitern
        for dx in (-.17, .17): n.zyl((s * 1.27 + dx, 3.44, -5), (s * 1.27 + dx, 3.44, 5.3), .018, st['rohr'], 8)
        for z in np.arange(-4.8, 5.2, .28): n.zyl((s * 1.27 - .17, 3.44, z), (s * 1.27 + .17, 3.44, z), .012, st['rohr'], 6)
        for y in (.2, 1.8, 3.3): n.box((.08, .08, 6.5), (s * 1.56, y, -1.72), st['lack'], .008)
    return n.netz()
def gegendruck(): m = WALZEN[7][0]; return m + Vector((0, math.sin(NEIG), -math.cos(NEIG))) * (2 * RC + .003)
def halle(st):
    """Boden, Rückwand mit hohen Fenstern, Seitenwände, Binder, Lampenreihen"""
    n = Netz('n2_halle'); z0 = -5.; n.box((60, 80, .1), (0, 18, z0 - .05), st['boden']); n.box((60, .3, 30), (0, 34, 8), st['wand']); [n.box((.3, 80, 30), (s * 13, 18, 8), st['wand']) for s in (-1, 1)]; n.box((60, 80, .3), (0, 18, 19.), st['wand'])
    for y in range(2, 34, 5):
        for s in (-1, 1): n.box((.5, .5, 24), (s * 10.5, y, 6.5), st['traeger'], .02)
        n.box((22, .25, .35), (0, y, 17.4), st['traeger']); n.box((22, .25, .25), (0, y, 15.6), st['traeger'])
        for j in range(-9, 9): n.zyl((j * 1.2, y, 15.6), ((j + (.5 if j % 2 else .5)) * 1.2, y, 17.4), .06, st['traeger'], 6); n.zyl(((j + .5) * 1.2, y, 17.4), ((j + 1) * 1.2, y, 15.6), .06, st['traeger'], 6)
    for x in (-8.4, -5.2, -2., 2., 5.2, 8.4):
        n.box((2.0, .05, 7.5), (x, 33.8, 9.), st['fenster']); [n.box((.08, .1, 7.5), (x + j * .5, 33.7, 9.), st['traeger']) for j in range(-2, 3)]; [n.box((2.1, .1, .08), (x, 33.7, 5.25 + j * 1.25), st['traeger']) for j in range(7)]
    for x in (-5.4, -2.2, 2.2, 5.4):
        for y in range(3, 33, 4): n.dreh([(.02, .5), (.10, .42), (.34, .08), (.36, 0)], (x, y, 12.2), st['lack'], 20); n.dreh([(.001, 0), (.27, 0)], (x, y, 12.24), st['lampe'], 20, (0, 0, -1)); n.zyl((x, y, 12.7), (x, y, 15.6), .012, st['rohr'], 5)
    o = n.fertig(); return o
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; world(None, .035, color='#3a527c'); cam = camera(LINSE, .5); LEB = {}
    st = {'poliert': G_('n2_poliert', stahl_poliert), 'gummi': G_('n2_gummi', gummi), 'platte': brushed('n2_platte', '#7f868d', .24, 0, .07, (1.5, 50, 50), .01), 'dunkel': mat('n2_dunkel', '#2b2f34', .38, .9), 'lack': G_('n2_lack', lack('#36424c')), 'kante': G_('n2_kante', lack('#27303a', .25, .42)), 'schraube': mat('n2_schraube', '#8d939a', .3, 1.), 'guss': G_('n2_guss', lack('#4b545c', .32, .5)), 'rohr': mat('n2_rohr', '#8b929a', .28, 1.),
          'kupfer': mat('n2_kupfer', '#a8663e', .32, 1.), 'blech': G_('n2_blech', lack('#20262d', .35, .55)), 'kasten': G_('n2_kasten', lack('#59636c', .35, .5)), 'rost': mat('n2_rost', '#4a5058', .45, .8), 'nass': mat('n2_nass', '#050506', .10, 0., 1.), 'boden': G_('n2_boden', lack('#1d2126', .16, .42)), 'wand': mat('n2_wand', '#1a222d', .9), 'traeger': mat('n2_traeger', '#1b222b', .7), 'fenster': leucht('n2_fenster', '#5f86c8', .22), 'lampe': leucht('n2_lampe', '#ffdba8', 14.)}
    for q in ('fenster', 'lampe'): st[q].cycles.emission_sampling = 'NONE'
    stoff = lambda k: seitenstoff(k, LEB); pf = pfadkurve(); pf.hide_render = True; WE = []; mm = maschine(st); W0 = {(r, a): walze(r, a, st) for _, r, a, _ in WALZEN}; gm = walze(RC, 'gummi', st); df = druckform(st)
    A, eA = bahn('n2_bahn_a', auf_a, -8, 33, stoff, pf); B, eB = bahn('n2_bahn_b', auf_b, -8, 33, stoff, pf); NB = []
    def turm(v, k, e):
        """eine ganze Maschine an der Stelle v; Drehwinkel aus der Bahnlage"""
        link(bpy.data.objects.new('n2_maschine', mm)).location = v
        for m, r, a, sg in WALZEN:
            o = link(bpy.data.objects.new('n2_walze', W0[r, a])); o.location = m + v; WE.append((o, sg / r, e))
            if a == 'platte': q = link(bpy.data.objects.new('n2_druckform', df)); q.location = m + v; WE.append((q, sg / r, e))
        o = link(bpy.data.objects.new('n2_gegendruck', gm)); o.location = gegendruck() + v; WE.append((o, -WALZEN[7][3] / RC, e))
    turm(Vector((0, 0, 0)), 0, 0)
    for i, (x, y, z) in enumerate(((-3.0, 3.6, .4), (3.1, 5.2, 1.0))): o, e = bahn(f'n2_bahn_n{i}', lambda k, i=i: (['titel'] + ZWOELF)[(k * (5 if i else 3) + 4 * i) % 13], -2, 33, stoff, pf); o.location = (x, y, z); NB.append(e); turm(Vector((x, y, z)), 1, 1 + i)
    halle(st); V = []
    def li(name, ort, ziel, g, watt, farbe, gy=None, spread=None, blank=True): a = area('n2_' + name, ort, ziel, g, watt, srgb(farbe)[:3], gy, spread); a.visible_camera = False; a.visible_glossy = blank; return a
    li('haupt', (1.9, -4.4, 3.4), (0, 0, .35), 1.1, 300., '#ffdfb4', None, math.radians(70)); li('kuehl', (-3.2, -2.6, 2.2), (0, 0, -.4), .5, 90., '#86aeff', 3.4)
    li('streif', (-1.5, -1.25, -1.25), (.1, -1.0, -1.98), .9, 26., '#ffe3bd', .10); li('zylinder', (.9, -2.2, .4), (0, -.5, -1.3), 1.3, 60., '#cfe0ff', .12); li('rand', (-2.4, 3.4, 5.8), (0, 0, .6), 2.4, 320., '#7fa6ff', .5)
    for i, (y, z, f) in enumerate(((2.4, 4.0, '#ffd9a6'), (4.9, 6.9, '#c9dcff'), (7.8, 10.6, '#ffd9a6'))): li(f'stufe{i}', (1.3 - 2.6 * (i % 2), y - 2.4, z + 2.3), (0, y, z), 1.0, 260. + 60 * i, f, None, math.radians(80))
    li('n0', (-2.2, 1.2, 4.6), (-3., 3.6, 1.6), .8, 220., '#ffcf96', None, math.radians(100)); li('n1', (2.3, 2.6, 6.2), (3.1, 5.2, 2.6), .8, 260., '#a9c6ff', None, math.radians(100)); li('tief', (0, 20, 11.5), (0, 24, -5), 9., 900., '#5f8bd6')
    def pose(t):
        b = t > 11.
        if b: S, (o, z, l), v0, v1 = wechsel(t, B0, B1, 'berlin', 'februar'); LB = {'berlin': v0, 'februar': v1}; fk = o + Vector((0, -o.y, 0))
        else: S = s_a(t); o, z, l = kam_a(t); LB = {'januar': ss(6.12, 6.50, t)}; q = s5(.9, 2.2, t); fk = Vector((0, -.95, -2.05)).lerp((0, 0, 0), q)
        for k, v in LEB.items(): v.default_value = LB.get(k, 0.)
        eA.location.x = 0 if b else S; eB.location.x = S if b else 0
        for i, e in enumerate(NB): e.location.x = SF + 9 * L + (S - SF) * (.8 + .1 * i) % (26 * L)
        SS = [S] + [e.location.x for e in NB]; S0 = s_a(0.)
        for q, f, e in WE: q.rotation_euler.x = f * (SS[e] - S0)
        blick(cam, o, z, (0, 0, 1), l); d = (z - o).normalized(); cam.data.dof.focus_distance = max(.3, (fk - o).dot(d)); near = 1 - s5(.6, 2.0, t) if not b else 0.; cam.data.dof.aperture_fstop = math.exp(lerp(math.log(1.1), math.log(.55), near)) if not b else 1.4
    def vor(t): b = t > 11.; A.hide_render = b; B.hide_render = not b
    pose(0); vor(0); sammeln(pose, [], [q for q, _, _ in WE] + [eA, eB, cam] + NB, [(v, 'default_value') for v in LEB.values()] + [(cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')]); pose.vor = vor; return pose
