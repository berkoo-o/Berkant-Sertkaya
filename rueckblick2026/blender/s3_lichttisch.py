# Stil 3 „Lichttisch“: Leuchttisch einer Bildredaktion um Mitternacht. Zwölf übergroße Diarahmen auf glühendem Milchglas, jedes Fenster ein echter Schacht mit einer Miniatur.
# Tischfläche z = 0, Tischoberkante +y, Kamera von +z. 1 Einheit = rund 5,4 cm (Rahmen wie Mittelformat-Dias 7 × 8,5 cm). Fach liegt auf dem Rücken: Fach-x → x, Fach-z → y, Fach-y → −z.
# Eigene Aufrufe: python s3_lichttisch.py bilder → s3_bilder.jpg (Motive für Filmstreifen und Kontaktbogen)   |   bahn → Bewegungsprüfung   |   lage <t> … → Bildlage der wichtigsten Punkte
from rb import *
from netzbau import _rau, _bump, _mal, _misch, _bereich
from stoffe import rech, xyz
import zeiten as Z, random
PX, PY = 1.39, 1.64                                  # Rastermaß
RB, RO, RU = .15, .11, .21                           # Rand der Diarahmen: seitlich, oben, unten
MB, MH = W + 2 * RB, H + RO + RU                     # Rahmen außen
Z0, Z1 = .012, .064                                  # Unter- und Oberseite der Rahmen über dem Glas
GX, GU, GO, ME = 2.92, -3.62, 5.02, .27              # Glasfläche (halbe Breite, unten, oben), Breite des Metallrahmens
TISCH = -.46                                         # Schreibtischplatte
YZ, KAP = 4.00, 1.12                                 # Jahreszahl: Mitte und Höhe
DREH = [.42, -.31, .18, -.24, .36, -.52, .27, .55, -.38, .47, -.20, -.44]      # Drehung der Rahmen in Grad
SCHUB = [(.006, .004), (-.008, .006), (.010, -.004), (-.004, -.008), (.007, .009), (.012, -.006), (.009, -.003), (-.010, .007), (.004, -.009), (-.007, .003), (.008, .008), (-.006, -.005)]
def dia_ort(nr):
    """Mitte des Fensters"""
    i = nr - 1; return (i % 3 - 1) * PX + SCHUB[i][0], (1.5 - i // 3) * PY + (RU - RO) / 2 + SCHUB[i][1]

# ---------- Shader-Helfer ----------
def _skal(nt, v, sc, loc=(0, 0, 0), rot=(0, 0, 0)): m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = sc; m.inputs['Location'].default_value = loc; m.inputs['Rotation'].default_value = rot; nt.links.new(v, m.inputs[0]); return m.outputs[0]
def _bild(nt, im, v=None, rand='EXTEND', art='Cubic'):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.extension = rand; t.interpolation = art
    if v is not None: nt.links.new(v, t.inputs[0])
    return t.outputs
def _kanal(nt, c): s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(c, s.inputs[0]); return s.outputs
def _obj(nt): return nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
def _uv(nt): return nt.nodes.new('ShaderNodeTexCoord').outputs['UV']
def _feld(rng, ny, nx, sy, sx):
    fy, fx = np.fft.fftfreq(ny)[:, None], np.fft.rfftfreq(nx)[None]; a = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((ny, nx))) * np.exp(-2 * math.pi ** 2 * ((fy * sy) ** 2 + (fx * sx) ** 2)), (ny, nx)); return (a / a.std()).astype(np.float32)
def flaeche(name, x0, x1, y0, y1, z, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    me = bpy.data.meshes.new(name); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for q in uv for c in q]); me.materials.append(m); return link(bpy.data.objects.new(name, me))

# ---------- Milchglas mit zwölf schaltbaren Leuchtfeldern und einer Röhre hinter der Jahreszahl ----------
def _stufe(x, a, b): return 1 / (1 + np.exp(-(x - a) / b))
def glas_bilder():
    """Masken der 13 Leuchtfelder (Summe überall 1) und das ruhende Bild der Fläche: Röhren, Randabfall, Staub, Fasern, Wischspuren"""
    nx, ny = 150, 220; x = np.linspace(-GX, GX, nx)[None]; y = np.linspace(GO, GU, ny)[:, None]; b = .085
    sp = [1 - _stufe(x, -PX / 2, b), _stufe(x, -PX / 2, b) * (1 - _stufe(x, PX / 2, b)), _stufe(x, PX / 2, b)]; g = [2 * PY + .02, PY, 0., -PY]; u = [_stufe(y, q, b) for q in g]
    ze = [u[1] * (1 - u[0]), u[2] * (1 - u[1]), u[3] * (1 - u[2]), 1 - u[3]]; F = [np.broadcast_to(ze[r] * sp[c], (ny, nx)) for r in range(4) for c in range(3)] + [np.broadcast_to(u[0], (ny, nx))]; ims = []
    for i in range(0, 15, 3): q = F[i:i + 3]; q += [np.zeros((ny, nx))] * (3 - len(q)); ims.append(img_to_blender(np.stack(q, -1), f's3_feld{i // 3}', 'Non-Color'))
    rng = np.random.default_rng(5); k = 190; nx, ny = int(2 * GX * k), int((GO - GU) * k); x = np.linspace(-GX, GX, nx)[None]; y = np.linspace(GO, GU, ny)[:, None]
    rand = np.minimum(np.minimum(x + GX, GX - x), np.minimum(y - GU, GO - y)); a = 1 - .40 * np.exp(-rand / .14) - .42 * np.exp(-rand / .9); a = a * (1 + .085 * np.cos(TAU * (y - .82) / .82)) * (1 - .25 * (x / GX) ** 2)
    v = np.clip((y + 3.) / 4.6, 0, 1); a = a * (.17 + .83 * v * v * (3 - 2 * v))                       # nach unten schwächer: dort stehen im Video die Untertitel
    a = a * (1 + .012 * _feld(rng, ny, nx, 60, 60) + .010 * _feld(rng, ny, nx, 9, 40)); im = Image.new('L', (nx, ny), 0); d = ImageDraw.Draw(im); R_ = random.Random(8)
    for _ in range(420): q, p, r = R_.uniform(0, nx), R_.uniform(0, ny), R_.choice((.5, .7, .8, 1.1)); d.ellipse((q - r, p - r, q + r, p + r), fill=R_.randint(40, 170))
    for _ in range(46):
        q, p, w_ = R_.uniform(0, nx), R_.uniform(0, ny), R_.uniform(0, TAU); P = []
        for _ in range(R_.randint(8, 22)): P.append((q, p)); w_ += R_.uniform(-.5, .5); q += 2.4 * math.cos(w_); p += 2.4 * math.sin(w_)
        d.line(P, fill=R_.randint(60, 150), width=1)
    a = a * (1 - gaussian_filter(np.asarray(im, np.float32) / 255, .55) * .8) + rng.uniform(-.5, .5, (ny, nx)) / 255; return ims, img_to_blender(np.clip(a, 0, 1), 's3_flaeche', 'Non-Color')
def milchglas(E0=1.55):
    """Glasplatte mit Aussparungen unter den Dias. Gibt (Material, [13 Regler]) zurück"""
    ims, ruhe = glas_bilder(); m = bpy.data.materials.new('s3_glas'); nt, b = nodes(m); L, N = nt.links, nt.nodes; uv = _uv(nt); K = []; s = None
    for i, im in enumerate(ims):
        c = _kanal(nt, _bild(nt, im, uv, art='Linear')[0])
        for j in range(3 if i < 4 else 1): q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = 1.; q.inputs[2].default_value = 0.; L.new(c[j], q.inputs[0]); (L.new(s, q.inputs[2]) if s else None); s = q.outputs[0]; K.append(q.inputs[1])
    ge = N.new('ShaderNodeNewGeometry'); f = rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', s, _bild(nt, ruhe, uv, art='Linear')[0]), rech(nt, 'MULTIPLY_ADD', ge.outputs['Backfacing'], -E0, E0)); L.new(f, b.inputs['Emission Strength'])
    L.new(_misch(nt, _bereich(nt, s, .15, .9), '#ffdcc4', '#eaf2ff'), b.inputs['Emission Color']); b.inputs['Base Color'].default_value = srgb('#34373a'); L.new(_rau(nt, _obj(nt), 2.2, 5, .3, .7, .16, .34), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5
    lu = .025; xs, ys, loch = {-GX, GX}, {GU, GO}, []
    for nr in range(1, 13): x, y = dia_ort(nr); q = (x - .5 - lu, x + .5 + lu, y - H / 2 - lu, y + H / 2 + lu); loch.append(q); xs |= {q[0], q[1]}; ys |= {q[2], q[3]}
    xs, ys = sorted(xs), sorted(ys); V = [(x, y, 0.) for y in ys for x in xs]; n = len(xs); F = []
    for j in range(len(ys) - 1):                                                                       # Zeilenweise zu möglichst langen Streifen zusammenfassen (wenige Leuchtflächen)
        i = 0
        while i < n - 1:
            frei = lambda i: not any(a < (xs[i] + xs[i + 1]) / 2 < b_ and c < (ys[j] + ys[j + 1]) / 2 < d for a, b_, c, d in loch); k = i
            while k < n - 1 and frei(k): k += 1
            if k > i: F.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i)); i = k
            else: i += 1
    me = bpy.data.meshes.new('s3_glas'); me.from_pydata(V, [], F); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); P = np.array(V); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.stack([(P[li, 0] + GX) / (2 * GX), (P[li, 1] - GU) / (GO - GU)], 1).astype(np.float32).ravel()); me.materials.append(m); me.update(); link(bpy.data.objects.new('s3_glas', me)); return m, K

# ---------- Diarahmen ----------
def stempel(nr):
    """Aufdruck eines Rahmens: R = Stempel mit dem Monatsnamen, G = feiner Vordruck, B = Schmutz und Abrieb"""
    k = 900 if nr == 4 else 520; nx, ny = round(MB * k), round(MH * k); rng = np.random.default_rng(40 + nr); R_ = random.Random(nr); im = Image.new('L', (nx * 2, ny * 2), 0); d = ImageDraw.Draw(im); K = 2 * k
    f = ImageFont.truetype(f'{D}/{BC}', round(.166 * K)); tx = MONATE[nr - 1].upper(); sp = .020 * K; b = sum(d.textlength(c, font=f) for c in tx) + sp * (len(tx) - 1); x, y = nx - b / 2 + R_.uniform(-.012, .012) * K, (MH - RU * .5 + .0575) * K
    for c in tx: d.text((x, y), c, font=f, fill=255, anchor='ls'); x += d.textlength(c, font=f) + sp
    im = im.rotate(R_.uniform(-.8, .8), Image.BICUBIC, center=(nx, y)).resize((nx, ny), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; ko = k / 520; w_ = gaussian_filter(a, 1.1 * ko); innen = gaussian_filter(a, 4. * ko)
    a = np.clip((w_ + .035 * _feld(rng, ny, nx, 1.6 * ko, 1.6 * ko) - .38) / .16, 0, 1) * np.clip(1.04 - .12 * innen + .06 * _feld(rng, ny, nx, 5 * ko, 7 * ko) - .07 * np.clip(_feld(rng, ny, nx, 40 * ko, 60 * ko), 0, 3), 0, 1)        # satter Rand, magere Mitte wie bei einem Gummistempel
    im = Image.new('L', (nx * 2, ny * 2), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(f'{D}/{BC}', round(.060 * K)); yo = .068 * K; d.text((.17 * K, yo), f'{nr:02d}', font=f, fill=255, anchor='ls'); d.text(((MB - .17) * K, yo), '2026', font=f, fill=255, anchor='rs')
    d.polygon([(.232 * K, yo), (.232 * K, yo - .040 * K), (.262 * K, yo - .020 * K)], fill=255); [d.line((q * K, (MH - .030) * K, q * K, (MH - .012) * K), fill=150, width=round(.003 * K)) for q in np.linspace(.17, MB - .17, 2)]
    g = np.asarray(im.resize((nx, ny), Image.LANCZOS), np.float32) / 255; y_, x_ = np.mgrid[0:ny, 0:nx] / k; ra = np.minimum(np.minimum(x_, MB - x_), np.minimum(y_, MH - y_)); s = .40 * np.exp(-ra / .012) * (.6 + .4 * _feld(rng, ny, nx, 12 * ko, 12 * ko).clip(-1, 1.5)) + .16 * np.clip(_feld(rng, ny, nx, 55 * ko, 55 * ko) - .5, 0, 2)
    da = Image.new('L', (nx, ny), 0); dd = ImageDraw.Draw(da)
    for _ in range(9): q, p, w1, l = R_.uniform(0, nx), R_.uniform(0, ny), R_.uniform(0, TAU), R_.uniform(.03, .16) * k; dd.line((q, p, q + l * math.cos(w1), p + l * math.sin(w1)), fill=R_.randint(40, 120), width=1)
    for _ in range(26): q, p, r = R_.uniform(0, nx), R_.uniform(0, ny), R_.uniform(.0012, .0035) * k; dd.ellipse((q - r, p - r, q + r, p + r), fill=R_.randint(60, 190))
    s = np.clip(s + np.asarray(da, np.float32) / 255 * .55, 0, 1); return img_to_blender(np.stack([a, g, s], -1), f's3_druck{nr}', 'Non-Color')
def karton(nr):
    """Karton des Rahmens; leuchtet von unten ganz leicht durch (Regler zurück)"""
    m = bpy.data.materials.new(f's3_karton{nr}'); nt, b = nodes(m); L = nt.links; R_ = random.Random(nr * 7); o = _obj(nt); co = _skal(nt, o, (1 / MB, 1 / MH, 1), (.5, .5, 0)); c = _kanal(nt, _bild(nt, stempel(nr), co)[0]); v = _skal(nt, o, (1, 1, 1), (nr * 3.1, nr * 1.7, 0))
    p = _misch(nt, _rau(nt, v, 1.6, 4, .3, .7), ('#f4f3f0', '#f1f1ef', '#f5f2eb', '#eeefee')[nr % 4], ('#e6e3dc', '#e4e3de', '#e8e2d6', '#e0e0de')[nr % 4]); p = _mal(nt, p, _rau(nt, _skal(nt, v, (80, 110, 80)), 1., 4, .3, .7, .96, 1.03)); p = _misch(nt, rech(nt, 'MULTIPLY', c[2], .80), p, '#77716a'); p = _misch(nt, rech(nt, 'MULTIPLY', c[1], .80), p, '#4c4a4c'); p = _misch(nt, rech(nt, 'MULTIPLY', c[0], .94), p, '#10131f'); L.new(p, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .74; b.inputs['Specular IOR Level'].default_value = .30; b.inputs['Sheen Weight'].default_value = .08; fa = _rau(nt, _skal(nt, v, (95, 130, 95)), 1., 5, .25, .75); L.new(_bump(nt, rech(nt, 'MULTIPLY_ADD', c[2], -.7, fa), .26, .0022, _bump(nt, _rau(nt, v, 6., 4, .3, .7), .16, .010)), b.inputs['Normal'])
    L.new(_mal(nt, _misch(nt, rech(nt, 'MAXIMUM', c[0], rech(nt, 'MULTIPLY', c[1], .7)), '#fff0de', '#0a0908'), _rau(nt, v, 3.1, 4, .25, .75, .7, 1.25)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .05; m.cycles.emission_sampling = 'NONE'; return m, b.inputs['Emission Strength']
def rahmen_netz():
    """Rahmen mit runden Ecken, geprägter Linie um das Fenster, gefaster Fensterkante und dünner schwarzer Metallmaske. Ursprung = Mitte des Rahmens, zwei Materialplätze"""
    fy = (RU - RO) / 2; R1 = lambda e, r, z: [(x, y, z) for x, y in rrect_poly(MB - 2 * e, MH - 2 * e, r, 6)]; R2 = lambda e, r, z: [(x, y + fy, z) for x, y in rrect_poly(W + 2 * e, H + 2 * e, r, 6)]; z = Z1
    S = [R1(.004, .056, Z0), R1(0, .060, Z0 + .004), R1(0, .060, z - .009), R1(.0025, .058, z - .003), R1(.009, .052, z), R1(.030, .035, z), R1(.0325, .033, z - .0035), R1(.0365, .030, z - .0035), R1(.039, .028, z),
         R2(.064, .075, z), R2(.060, .072, z - .006), R2(.052, .066, z - .009), R2(.044, .060, z - .006), R2(.040, .056, z), R2(.026, .048, z), R2(.018, .040, z - .004), R2(.0145, .037, z - .012), R2(.0145, .037, Z0 + .012), ]
    n = len(S[0]); V = [p for s in S for p in s]; F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(S) - 1) for i in range(n)]; I_ = [0] * len(F); a = len(V)
    for s in (R2(.05, .06, Z0 + .012), R2(0., .024, Z0 + .012), R2(0., .024, Z0 + .002)): V += s
    F += [(a + k * n + i, a + k * n + (i + 1) % n, a + (k + 1) * n + (i + 1) % n, a + (k + 1) * n + i) for k in range(2) for i in range(n)]; I_ += [1] * (2 * n); return V, F, I_
def dias():
    V, F, I_ = rahmen_netz(); mas = M('s3_maske', '#0b0b0d', .35, .6, noise=.1, nscale=9); K = []
    for nr in range(1, 13):
        m, k = karton(nr); me = bpy.data.meshes.new('s3_dia'); me.from_pydata(V, [], F); me.materials.append(m); me.materials.append(mas); me.polygons.foreach_set('material_index', I_); me.update(); o = link(bpy.data.objects.new('s3_dia', me)); a = math.radians(DREH[nr - 1]); x, y = dia_ort(nr); f = Vector((0, (RU - RO) / 2, 0)); o.rotation_euler = (0, 0, a); o.location = Vector((x, y, 0)) - Matrix.Rotation(a, 3, 'Z') @ f; K.append(k)
    return K
def faecher():
    """Miniaturen als Schächte unter den Rahmen"""
    G = []
    for nr in range(1, 13):
        m = laden(nr); a = math.radians(DREH[nr - 1]); x, y = dia_ort(nr); q = Euler((-math.pi / 2, 0, a)); m.wurzel.rotation_euler = q; m.wurzel.location = Vector((x, y, Z0 - .001)) - q.to_matrix() @ Vector((0, 0, H / 2)); G.append(m)
    bpy.context.view_layer.update(); return G

# ---------- Metall, Jahreszahl ----------
def alu(name, farbe='#a2a7ad', rau=.30, achse=0, dunkel=1.):
    """gebürstetes Aluminium mit Fingerspuren und einzelnen Kratzern"""
    def f(nt, b):
        L = nt.links; o = _obj(nt); b.inputs['Metallic'].default_value = 1.; sc = (1.1, 95, 95) if achse == 0 else (95, 1.1, 95); s = _rau(nt, _skal(nt, o, sc), 1.5, 6, .25, .75); fl = _rau(nt, o, 1.7, 5, .35, .7); L.new(_misch(nt, fl, farbe, '#858a90'), b.inputs['Base Color'])
        kr = _rau(nt, _skal(nt, o, (3, 210, 3) if achse == 0 else (210, 3, 3), rot=(0, 0, .5)), 1., 2, .74, .80); L.new(rech(nt, 'ADD', rech(nt, 'MULTIPLY_ADD', s, .16, rau - .08), rech(nt, 'MULTIPLY', fl, .09)), b.inputs['Roughness']); L.new(_bump(nt, rech(nt, 'SUBTRACT', s, rech(nt, 'MULTIPLY', kr, .8)), .22, .0024), b.inputs['Normal'])
    return G_(name, f)
def letternmetall():
    """schwarz brünierte Oberseite, blank geriebene Fasen"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = _obj(nt); ge = N.new('ShaderNodeNewGeometry'); nz = rech(nt, 'ABSOLUTE', xyz(nt, ge.outputs['Normal'])[2]); fa = rech(nt, 'MULTIPLY', _bereich(nt, nz, .06, .22), _bereich(nt, nz, .985, .93)); s = _rau(nt, _skal(nt, o, (1.2, 60, 60)), 1.4, 6, .25, .75); fl = _rau(nt, o, 2.4, 5, .35, .7); kr = _rau(nt, _skal(nt, o, (150, 2.2, 2), rot=(0, 0, .7)), 1., 2, .75, .82); g = rech(nt, 'MULTIPLY', fa, _rau(nt, o, 5., 5, .22, .6, .35, 1.))
        L.new(_misch(nt, rech(nt, 'MAXIMUM', g, rech(nt, 'MULTIPLY', kr, .35)), _misch(nt, fl, '#1d1f23', '#2c2f35'), '#c9ced4'), b.inputs['Base Color']); L.new(rech(nt, 'MULTIPLY_ADD', g, .15, .82), b.inputs['Metallic']); L.new(rech(nt, 'ADD', rech(nt, 'MULTIPLY_ADD', s, .12, .22), rech(nt, 'MULTIPLY', fl, .12)), b.inputs['Roughness']); L.new(_bump(nt, rech(nt, 'SUBTRACT', s, kr), .20, .003), b.inputs['Normal']); b.inputs['Coat Weight'].default_value = .30; b.inputs['Coat Roughness'].default_value = .16
    return G_('s3_lettern', f)
def jahreszahl():
    o = text3d('2026', KAP / .728, letternmetall(), .125, .026, IT8, space=1.02); o.name = 's3_2026'; o.rotation_euler = (0, 0, 0); o.data.bevel_resolution = 4; o.data.resolution_u = 24; o.location = (0, YZ, .155); return o
def tischrahmen():
    """Metallrahmen mit Gehrung, Gummifuge, Schrauben, eingeätzter Skala, Schalter und Kontrolllicht"""
    mw, ms = alu('s3_alu_w'), alu('s3_alu_s', achse=1); a, b, c, d = -GX, GX, GU, GO; P = [(a, c), (b, c), (b, d), (a, d)]; A = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; pr = [(0., -.02), (0., .030), (.007, .037), (ME - .016, .037), (ME, .021), (ME, TISCH + .02)]
    for k in range(4):
        n = Netz('s3_tisch'); q = (k + 1) % 4; m = ms if k % 2 else mw; V = [(P[i][0] + A[i][0] * e, P[i][1] + A[i][1] * e, z) for i in (k, q) for e, z in pr]; u = len(pr); n.add(V, [(j, j + 1, u + j + 1, u + j) for j in range(u - 1)], m)
        n.fertig()
    n = Netz('s3_fuge'); gu = M('s3_gummi', '#08090a', .7); [n.zug([(P[k][0] - A[k][0] * .006, P[k][1] - A[k][1] * .006, .002), (P[(k + 1) % 4][0] - A[(k + 1) % 4][0] * .006, P[(k + 1) % 4][1] - A[(k + 1) % 4][1] * .006, .002)], .010, gu, 8) for k in range(4)]
    sch = alu('s3_schraube', '#a4a9ae', .24); sw = M('s3_schwarz', '#0a0a0b', .5)
    for x in (-GX - ME / 2, GX + ME / 2):
        for y in (GU - ME / 2, GU + 2.6, GO - 2.6, GO + ME / 2): n.dreh([(0, .046), (.030, .046), (.040, .043), (.043, .036)], (x, y, 0), sch, 28); n.box((.062, .010, .004), (x, y, .0455), sw, 0, (0, 0, x * 3 + y))
    at = M('s3_aetz', '#17181a', .6)
    for i in range(0, 87):                                                                               # Skala am linken und unteren Rand (Zentimeter und halbe)
        y = GU + .1 + i * .0962; l = .085 if i % 10 == 0 else .060 if i % 2 == 0 else .036
        if y < GO - .1 and all(abs(y - s_) > .07 or l < .05 for s_ in (GU + 2.6, GO - 2.6)): n.box((l, .0060, .0012), (-GX - .012 - l / 2, y, .0373), at)
    n.box((.30, .13, .012), (GX - .5, GU - ME / 2, .040), sw, .004); n.box((.13, .095, .03), (GX - .56, GU - ME / 2, .052), M('s3_wippe', '#1b1c1f', .35), .008, (0, .16, 0)); n.dreh([(.018, .0), (.016, .008), (0, .012)], (GX - .41, GU - ME / 2, .044), emis('s3_led', '#ff7a1e', 3.)[0], 16); n.fertig()

# ---------- Gegenstände auf dem Glas ----------
FB, FP = .650, .0882                                  # Breite des Kleinbildfilms, Abstand der Perforation (1 cm = 0,186)
def film_bild(nrn, name, saat=1):
    """Farbumkehrfilm als Durchlichtbild (Hochformat): fast schwarzer Rand, runde Perforation, Bildnummern"""
    at = Image.open(f'{D}/s3_bilder.jpg'); k = 440; n = len(nrn); L_ = n * .7072 + .10; nx, ny = round(FB * k), round(L_ * k); im = Image.new('RGB', (nx * 2, ny * 2), (13, 10, 9)); d = ImageDraw.Draw(im); K = 2 * k
    for i, q in enumerate(nrn):
        b, h = round(.446 * K), round(.669 * K); c, r = q % 6, q // 6; im.paste(at.crop((c * 300, r * 450, c * 300 + 300, r * 450 + 450)).resize((b, h), Image.LANCZOS), (nx - b // 2, round((.05 + .7072 * i + .019) * K)))
    f = ImageFont.truetype(f'{D}/{BC}', round(.036 * K))
    for i in range(int(L_ / FP) + 1):
        for x in (.037, FB - .037): y = (i + .5) * FP; d.rounded_rectangle(((x - .0184) * K, (y - .026) * K, (x + .0184) * K, (y + .026) * K), round(.009 * K), fill=(255, 255, 255))
    rot = Image.new('RGB', (ny * 2, round(.040 * K)), (13, 10, 9)); dr = ImageDraw.Draw(rot)
    for i in range(n): dr.text(((.05 + .7072 * (i + .30)) * K, .034 * K), f'{saat + i}', font=f, fill=(226, 150, 52), anchor='ls'); dr.text(((.05 + .7072 * (i + .80)) * K, .034 * K), f'{saat + i}A', font=f, fill=(226, 150, 52), anchor='ls')
    im.paste(rot.rotate(-90, expand=True), (round(.0615 * K), 0)); a = np.asarray(im.resize((nx, ny), Image.LANCZOS), np.float32) / 255; return img_to_blender(a, name), L_
def film(nrn, name, ort, dreh, saat, rolle=.0):
    im, L_ = film_bild(nrn, name, saat); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); g = N.new('ShaderNodeBsdfGlossy'); mx = N.new('ShaderNodeMixShader'); fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; L.new(_bild(nt, im, _uv(nt))[0], t.inputs[0]); g.inputs['Roughness'].default_value = .12; g.inputs['Color'].default_value = (1, 1, 1, 1); L.new(_bump(nt, _rau(nt, _obj(nt), 3., 2, .3, .7), .25, .02), g.inputs['Normal']); L.new(rech(nt, 'MULTIPLY', fr.outputs[0], .8), mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    ny, nx = 40, 6; V, F, U = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1): u, v = i / nx, j / ny; y = (v - .5) * L_; e = max(0., abs(v - .5) - .30) / .20; V.append(((u - .5) * FB, y, .0045 + .010 * (2 * u - 1) ** 2 + rolle * e * e)); U.append((u, v))
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U)[li].astype(np.float32).ravel()); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); q = link(bpy.data.objects.new(name, me)); q.location = (*ort, 0); q.rotation_euler = (0, 0, math.radians(dreh)); return q
def fadenzaehler(ort, dreh):
    """zusammenklappbare Stofflupe: Bodenplatte mit quadratischem Ausschnitt und Skala, Rückwand mit Scharnieren, Linsenplatte"""
    e = empty('s3_lupe', (*ort, .020)); e.rotation_euler = (0, 0, math.radians(dreh)); ms = G_('s3_lupe_metall', lambda nt, b: (b.inputs['Metallic'].__setattr__('default_value', 1.), nt.links.new(_misch(nt, _rau(nt, _obj(nt), 3., 5, .35, .7), '#c3c7cc', '#8f8a80'), b.inputs['Base Color']), nt.links.new(_rau(nt, _obj(nt), 6., 5, .3, .7, .14, .30), b.inputs['Roughness'])))
    sw = M('s3_lupe_schwarz', '#101113', .38, .5); b, t, h, d = .62, .60, .56, .024; n = Netz('s3_lupe')
    def platte(z, loch):                                                                                # Platte mit Loch als Ring zwischen zwei Linien gleicher Punktzahl
        A = rrect_poly(b, t, .035, 8); k = len(A); I_ = loch(A); V, F = [], []
        for P, e_, zz in ((I_, 1., z), (A, .985, z), (A, 1., z + .004), (A, 1., z + d - .004), (A, .985, z + d), (I_, 1., z + d), (I_, 1., z)): V += [(x * e_, y * e_, zz) for x, y in P]
        F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(6) for i in range(k)]; n.add(V, F, ms, [False] * k + [True] * (3 * k) + [False] * (2 * k))
    r = .205; platte(0, lambda A: [(x * .36 / b, y * .36 / t) for x, y in rrect_poly(b, t, .02, 8)]); platte(h, lambda A: [(r * math.cos(math.atan2(y, x)), r * math.sin(math.atan2(y, x))) for x, y in A])
    n.box((b - .05, d, h - .02), (0, t / 2 + .004, h / 2 + .012), ms, .006); [n.zyl((x - .07, t / 2 + .006, z), (x + .07, t / 2 + .006, z), .022, ms, 18) for x in (-.18, .18) for z in (.012, h + .012)]
    n.dreh([(r + .002, h + d), (r + .030, h + d), (r + .034, h + d + .016), (r + .022, h + d + .032), (r + .004, h + d + .032), (r - .004, h + d + .020), (r - .004, h - .012), (r + .012, h - .012), (r + .012, h)], (0, 0, 0), sw, 64)
    for i in range(-7, 8): l = .034 if i % 5 == 0 else .020; n.box((.0045, l, .001), (i * .0235, -.18 - l / 2, d + .0005), sw); n.box((l, .0045, .001), (-.18 - l / 2, i * .0235, d + .0005), sw)
    o = n.fertig(); o.parent = e; g = Netz('s3_linse'); rl = r - .003; R_ = .62; s = R_ - math.sqrt(R_ * R_ - rl * rl); P = [(rl * i / 14, h + .012 + (math.sqrt(R_ * R_ - (rl * i / 14) ** 2) - R_ + s) * 1.) for i in range(15)]; Q_ = [(q, 2 * (h + .012) - z) for q, z in P][::-1]
    gl = glas_mat('s3_linse', '#f6fbff', .0, 1., 1.52); g.dreh(P[::1] + Q_[1:], (0, 0, 0), gl, 56); o = g.fertig(); o.parent = e; return e
def fettstift(ort, dreh, farbe='#8c1518', L_=1.9):
    """roter Fettstift mit gewickelter Papierhülle, Faden und angeschnittener Mine; liegt auf dem Glas"""
    n = Netz('s3_stift'); r = .083; pa = mat('s3_huelle', farbe, .42, coat=.25, noise=.08, nscale=8, bump=.05, bscale=30); mi = mat('s3_mine', '#a5161a', .45, coat=.15, bump=.2, bscale=26); ho = M('s3_papier', '#cdbb9a', .8); si = M('s3_faden', '#e8e2d2', .8); q = lambda x: (x, 0, 0)
    n.dreh([(0, -L_ / 2), (r * .97, -L_ / 2), (r, -L_ / 2 + .006), (r, L_ / 2 - .34)], (0, 0, r + .004), pa, 36, (1, 0, 0)); n.dreh([(r * 1.03, -L_ / 2 + .10), (r * 1.03, -L_ / 2 + .22)], (0, 0, r + .004), M('s3_banderole', '#d9b45a', .3, .8), 36, (1, 0, 0))
    for k in range(5): x = L_ / 2 - .34 + k * .022; n.dreh([(r * (1.00 - .07 * k), x), (r * (.985 - .07 * k), x + .024)], (0, 0, r + .004), ho if k % 2 else pa, 36, (1, 0, 0))
    n.dreh([(r * .66, L_ / 2 - .24), (r * .66, L_ / 2 - .10), (r * .56, L_ / 2 - .045), (r * .30, L_ / 2 - .008), (0, L_ / 2)], (0, 0, r + .004), mi, 32, (1, 0, 0))
    P = [(L_ / 2 - .26, r * .6, r * 1.9), (L_ / 2 - .16, r * 1.5, r * 1.4), (L_ / 2 - .02, r * 2.2, .012), (L_ / 2 + .10, r * 1.7, .006), (L_ / 2 + .17, r * 2.6, .006)]; n.zug([tuple(spline([(i, p) for i, p in enumerate(P)], t)) for t in np.linspace(0, 4, 26)], .0055, si, 6)
    for i in range(3): n.box((.36, .0016, .012 if i else .03), (-.1, -r * .985, r + .004 + .01 * (i - 1)), si)
    o = n.fertig(); o.location = (*ort, 0); o.rotation_euler = (0, 0, math.radians(dreh)); return o
def pinzette(ort, dreh, L_=2.05):
    """Pinzette auf der Seite liegend: hinten verschweißt, federnde Schenkel mit Griffrillen, schlanke Spitzen"""
    ms = M('s3_pinzette', '#c2c6ca', .24, 1., noise=.06, nscale=4); n = Netz('s3_pinzette'); mitte = lambda t: .020 + .150 * ss(.10, .55, t) * (1 - .80 * ss(.55, 1.02, t)); dick = lambda t: lerp(.021, .024, ss(0, .3, t)) * (1 - .62 * ss(.72, 1., t)); hoch = lambda t: lerp(.115, .150, ss(.05, .4, t)) * (1 - .70 * ss(.60, 1., t))
    for s in (-1, 1):
        V, F = [], []; N_ = 44
        for i in range(N_ + 1):
            t = i / N_; x = -L_ / 2 + L_ * t; y, d, h = s * mitte(t), dick(t), hoch(t); fa = .006 * (1 - .6 * t); V += [(x, y - d + fa, .008), (x, y + d - fa, .008), (x, y + d, .008 + fa), (x, y + d, .008 + h - fa), (x, y + d - fa, .008 + h), (x, y - d + fa, .008 + h), (x, y - d, .008 + h - fa), (x, y - d, .008 + fa)]
        F = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(N_) for j in range(8)] + [tuple(range(8)), tuple(N_ * 8 + j for j in range(8))]; n.add(V, F, ms)
        for i in range(13): t = .47 + i * .020; n.box((.014, .012, hoch(t) * .8), (-L_ / 2 + L_ * t, s * (mitte(t) + dick(t) + .004), .008 + hoch(t) / 2), ms, .003)
    n.box((.26, .070, .105), (-L_ / 2 + .10, 0, .060), ms, .010); o = n.fertig(); o.location = (*ort, 0); o.rotation_euler = (0, 0, math.radians(dreh)); return o

# ---------- Schreibtisch ----------
def kontaktbogen_bild():
    """Kontaktbogen in Schwarzweiß: Filmstreifen auf Fotopapier, zwei Bilder mit rotem Fettstift angehakt"""
    at = Image.open(f'{D}/s3_bilder.jpg').convert('L'); b, h = 1000, 1240; im = Image.new('RGB', (b, h), (226, 222, 212)); d = ImageDraw.Draw(im); d.rectangle((38, 38, b - 38, h - 38), fill=(14, 14, 15)); R_ = random.Random(2); f = ImageFont.truetype(f'{D}/{BC}', 15)
    for z in range(6):
        x0 = 62 + R_.randint(-5, 5); y0 = 58 + z * 190
        for i in range(26): d.rounded_rectangle((x0 + 6 + i * 33.5, y0 + 6, x0 + 23 + i * 33.5, y0 + 18), 3, fill=(205, 203, 198)); d.rounded_rectangle((x0 + 6 + i * 33.5, y0 + 160, x0 + 23 + i * 33.5, y0 + 172), 3, fill=(205, 203, 198))
        for i in range(8): q = (z * 5 + i * 3) % 11; g = at.crop((q % 6 * 300, q // 6 * 450, q % 6 * 300 + 300, q // 6 * 450 + 450)).resize((89, 134), Image.LANCZOS); im.paste(Image.merge('RGB', (g, g, g)), (x0 + 6 + i * 108, y0 + 22)); d.text((x0 + 30 + i * 108, y0 + 20), f'{z * 8 + i + 1}', font=f, fill=(200, 198, 190), anchor='ls')
    im = im.resize((b * 2, h * 2), Image.LANCZOS); d = ImageDraw.Draw(im)
    for x, y in ((62 + 6 + 2 * 108, 58 + 22 + 4 * 190), (62 + 6 + 5 * 108, 58 + 22 + 5 * 190)):
        x, y = 2 * x, 2 * y; P = [(-14, -8), (90, -16), (196, -10), (200, 130), (192, 280), (90, 276), (-10, 284), (-16, 140), (-10, -22)]; d.line([(x + a + R_.randint(-3, 3), y + c + R_.randint(-3, 3)) for a, c in P], fill=(196, 26, 30), width=13, joint='curve')
    return im.resize((b, h), Image.LANCZOS)
def schreibtisch():
    """dunkle Platte mit Ausschnitt für den Leuchttisch, dazu Kontaktbogen, Filmdosen, Diakasten, Stahllineal, Kabel, Notizzettel"""
    def f(nt, b):
        L = nt.links; o = _obj(nt); s = _rau(nt, _skal(nt, o, (.8, 26, 26)), 1.2, 7, .3, .7, verz=.4); fl = _rau(nt, o, .9, 5, .35, .7); k = _misch(nt, s, '#0c0a09', '#241b15'); L.new(_mal(nt, k, _rau(nt, o, .5, 3, .3, .7, .75, 1.15)), b.inputs['Base Color']); L.new(rech(nt, 'MULTIPLY_ADD', fl, .20, .26), b.inputs['Roughness']); L.new(_bump(nt, s, .18, .006), b.inputs['Normal']); b.inputs['Coat Weight'].default_value = .2; b.inputs['Coat Roughness'].default_value = .25
    ho = G_('s3_platte', f); a, b, c, d = -GX - ME + .02, GX + ME - .02, GU - ME + .02, GO + ME - .02; g = 16.; n = Netz('s3_platte')
    for x0, x1, y0, y1 in ((-g, g, d, g), (-g, g, -g, c), (-g, a, c, d), (b, g, c, d)): n.flach([(x0, y0, TISCH), (x1, y0, TISCH), (x1, y1, TISCH), (x0, y1, TISCH)], ho)
    n.fertig(); T_ = TISCH
    m = bpy.data.materials.new('s3_bogen'); nt, bs = nodes(m); nt.links.new(_bild(nt, img_to_blender(np.asarray(kontaktbogen_bild(), np.float32) / 255, 's3_bogen'), _uv(nt))[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .30; bs.inputs['Coat Weight'].default_value = .3; bs.inputs['Coat Roughness'].default_value = .15
    N_ = 22; V = [((i / N_ - .5) * 3.72, (j / N_ - .5) * 4.62, .006 + .16 * max(0., (i / N_ - .75) * (.35 - j / N_) * 4) + .018 * math.sin(i * .35) ** 2) for j in range(N_ + 1) for i in range(N_ + 1)]; F = [(j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i) for j in range(N_) for i in range(N_)]
    me = bpy.data.meshes.new('s3_bogen'); me.from_pydata(V, [], F); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([(i / N_, j / N_) for j in range(N_ + 1) for i in range(N_ + 1)])[li].astype(np.float32).ravel()); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update()
    for x, y, r in ((1.9, 7.75, -7.), (-2.9, -6.45, 9.)): o = link(bpy.data.objects.new('s3_bogen', me)); o.location = (x, y, T_); o.rotation_euler = (0, 0, math.radians(r))
    n = Netz('s3_dose'); al = alu('s3_dosenalu', '#b2b7bc', .26); sw = M('s3_dosenschwarz', '#111214', .4, coat=.2)
    def dose(x, y, m_, md, h=.95, r=.295):
        n.dreh([(r * .94, 0), (r, .02), (r, h * .80)], (x, y, T_), m_, 48); n.dreh([(r * 1.05, h * .78), (r * 1.06, h * .80)] + [(r * 1.06, h * .985), (r * 1.02, h), (r * .80, h), (r * .78, h * .985), (0, h * .985)], (x, y, T_), md, 48)
        for i in range(40): a_ = TAU * i / 40; n.box((.012, .018, h * .15), (x + r * 1.062 * math.cos(a_), y + r * 1.062 * math.sin(a_), T_ + h * .885), md, .003, (0, 0, a_))
    dose(-1.55, 6.05, al, al); dose(-2.28, 6.30, sw, M('s3_deckel', '#8f949a', .35, .9)); dose(-1.82, 6.78, al, al); dose(2.75, -4.62, al, al); dose(2.15, -5.02, sw, sw)
    li_ = alu('s3_lineal', '#9aa0a6', .22); n.X = lage((-3.2, 6.0, T_ + .012), (0, 0, 1.22)); n.box((5.6, .48, .018), (0, 0, 0), li_, .004); [n.box((.007, .16 if i % 10 == 0 else .11 if i % 5 == 0 else .07, .001), (-2.7 + i * .0372, .24 - (.08 if i % 10 == 0 else .055 if i % 5 == 0 else .035), .0095), M('s3_strich', '#1a1b1d', .6)) for i in range(146)]; n.X = Matrix()
    n.fertig()
    # Diakasten am unteren Rand: schwarze Schale, darin dicht stehende Rahmen
    n = Netz('s3_kasten'); X = lage((.55, -4.95, T_), (0, 0, .10)); n.X = X; ks = M('s3_kunststoff', '#121315', .45, noise=.1, nscale=8); b_, t_, h_ = 2.5, 1.5, .80; n.box((b_, t_, .04), (0, 0, .02), ks); [n.box((b_, .05, h_), (0, s * t_ / 2, h_ / 2), ks, .012) for s in (-1, 1)]; [n.box((.05, t_, h_), (s * b_ / 2, 0, h_ / 2), ks, .012) for s in (-1, 1)]; R_ = random.Random(6); KA = [M(f's3_rk{i}', q, .7) for i, q in enumerate(('#cfc9bc', '#bdb8ac', '#d6cfbe', '#a9a59b'))]
    x = -b_ / 2 + .09
    while x < b_ / 2 - .22: n.box((.040, 1.32, 1.12), (x, R_.uniform(-.02, .02), .62 + R_.uniform(-.015, .03)), KA[R_.randrange(4)], .006, (0, .10 + R_.uniform(-.03, .05), 0)); x += R_.choice((.050, .052, .056, .058, .12))
    n.fertig(); k = Netz('s3_kabel'); P = [(GX + ME - .04, GU + 1.2, TISCH + .10), (3.55, -2.4, TISCH + .05), (4.0, -3.4, TISCH + .05), (3.5, -4.6, TISCH + .05), (4.1, -6.2, TISCH + .05), (6., -7., TISCH + .05)]; k.zug([tuple(spline([(i, p) for i, p in enumerate(P)], t)) for t in np.linspace(0, 5, 60)], .040, sw, 12); k.fertig()

# ---------- Kamera ----------
FL, REIF, FT = 43.5, 1.80, 1.1
P0, T0, R0 = Vector((-2.55, 4.75, 7.7)), Vector((.02, 2.55, 0)), -7.5
P1, T1, R1 = Vector((-1.25, 4.40, 13.65)), Vector((.0, .74, 0)), -.7
def wand(t):
    """Blick auf den Tisch: beginnt nah und verdreht über Jahreszahl und Januar, zieht in einem Bogen auf; danach ruhiges Kreisen mit leichter Annäherung. (Ort, Ziel, Drehung in Grad)"""
    q = 1 - (1 - cl(t / REIF)) ** 3; b = math.sin(math.pi * q); return P0.lerp(P1, q) + Vector((-.30 * b + .300 * t, .30 * b - .02 * t, -.090 * t)), T0.lerp(T1, q) + Vector((.006 * t, -.006 * t, 0)), lerp(R0, R1, q) + .30 * t
def fahrt(t, april):
    """(Ort, Ziel, hoch, Linse, Fokusabstand, Blende)"""
    p, z, r = wand(t); q = 1 - (1 - cl(t / REIF)) ** 3; fo, bl = (z - p).length, lerp(.11, .30, q); u = Vector((math.sin(math.radians(r)), math.cos(math.radians(r)), 0)); k = s5(*Z.FLUG, t); l = FL
    if k > 0:
        P, Q_, U, l1 = kam_welt(april, 'nah', t - Z.APRIL0)
        if k >= 1: return P, Q_, U, l1, (Q_ - P).length, 3.2
        zr = Q_.z - .35; da, db = p.z - zr, P.z - zr; d = da ** (1 - k) * db ** k; f = (da - d) / (da - db); fs = 1 - (1 - f) ** 1.55     # Höhe fällt je Bild um denselben Anteil, seitlich ist die Kamera früher über dem Dia: senkrechter Sturz
        n = Vector((lerp(p.x, P.x, fs), lerp(p.y, P.y, fs), lerp(p.z, P.z, f))); z = z.lerp(Q_, fs); u = u.lerp(U, s5(0, 1, cl(fs))).normalized(); fo = lerp(n.z, (z - n).length, f); p = n; l = lerp(FL, l1, k); bl = math.exp(lerp(math.log(bl), math.log(3.2), k))
    return p, z, u, l, fo, bl

def schein():
    """leichtes Überstrahlen der hellen Glasfläche im Objektiv (Nachbearbeitung in Blender); gibt den Stärkeregler zurück"""
    s = bpy.context.scene; s.render.compositor_device = 'CPU'; nt = bpy.data.node_groups.new('s3_schein', 'CompositorNodeTree'); s.compositing_node_group = nt; nt.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare'); o = nt.nodes.new('NodeGroupOutput'); I = {i.name: i for i in g.inputs}
    I['Type'].default_value = 'Bloom'; I['Quality'].default_value = 'High'; I['Threshold'].default_value = .75; I['Smoothness'].default_value = .5; I['Maximum'].default_value = 4.; I['Strength'].default_value = .3; I['Size'].default_value = .6; nt.links.new(a.outputs['Image'], g.inputs['Image']); nt.links.new(g.outputs[0], o.inputs[0]); return I['Strength']
def nur_s3(lampen, teile=('s3_',)):
    """Lichtverknüpfung: Das Raumlicht trifft nur Tisch und Gegenstände, nie das Innere der Dias"""
    k = bpy.data.collections.new('s3_empfaenger' + teile[0])
    for o in bpy.data.objects:
        if o.name.startswith(teile) and o.type != 'LIGHT': k.objects.link(o)
    for l in lampen: l.light_linking.receiver_collection = k
def roehre(t):
    """Leuchtstoffröhre hinter der Jahreszahl: brennt in Bild 0, setzt zweimal kurz aus und beruhigt sich"""
    return (.35 if .07 < t < .13 else .62 if .20 < t < .25 else 1.) * lerp(.88, 1., ss(0, 1.6, t))
def requisiten():
    film([0, 2, 6, 9, 10, 5], 's3_film_l', (-2.49, -1.30), 1.2, 11, .05); film([7, 4, 1, 3, 8], 's3_film_r', (2.50, -1.75), -2.0, 23, .04); fadenzaehler((2.50, 1.02), -14); fettstift((-2.47, 2.55), 97); pinzette((2.47, 3.35), 82)
# ---------- Bild ----------
def build(w, h, spp):
    reset(w, h, spp, 25); s = bpy.context.scene; c = s.cycles; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 3.; c.sample_clamp_direct = 0.
    world(None, .010, color='#5a6a88'); cam = camera(FL, .3); G = faecher(); april = G[3]; mov, vals = [cam], [(cam.data, 'lens'), (cam.data, 'dof.focus_distance'), (cam.data, 'dof.aperture_fstop')]
    gm, K = milchglas(); DK = dias(); jahreszahl(); tischrahmen(); requisiten(); schreibtisch(); vals += [(k, 'default_value') for k in K + DK]
    L = []
    def li(name, *a, glanz=True, **k): o = area(name, *a, **k); o.visible_camera = False; o.visible_glossy = glanz; L.append(o); return o
    li('s3_lampe', (5.4, 7.6, 5.4), (.2, 1.6, 0), 1.0, 235, srgb('#fff0e0')[:3], spread=math.radians(110)); li('s3_kuehl', (-7.4, 4.6, 5.2), (-.5, 1.2, 0), 2.4, 52, srgb('#b4cbff')[:3], spread=math.radians(110)); li('s3_kegel', (3.6, 9.2, 4.6), (1.2, 6.8, TISCH), .7, 60, srgb('#ffb870')[:3], spread=math.radians(80))
    # Spiegelbild für Lettern und Metall: Lichttafel über der Kamera, nur in Spiegelungen zu sehen; sie wandert und zieht einen Glanz über die Zahl
    m = bpy.data.materials.new('s3_glanz'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; Q_ = nt.links; o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); sp = xyz(nt, _obj(nt)); d = rech(nt, 'MULTIPLY_ADD', sp[1], .45, sp[0]); band = lambda x0, br, st: rech(nt, 'MULTIPLY', _bereich(nt, rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', d, x0)), br, br * .25), st)
    Q_.new(rech(nt, 'ADD', rech(nt, 'ADD', band(0., 1.5, 2.2), band(-7.5, .8, 1.3)), rech(nt, 'ADD', band(8., 2.4, .7), .035)), e.inputs[1]); e.inputs[0].default_value = srgb('#ffe9cf'); Q_.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; gt = flaeche('s3_glanz', -22, 22, -12, 14, 0, m); gt.location = (0, 4.4, 17.); gt.visible_camera = gt.visible_diffuse = gt.visible_shadow = gt.visible_transmission = False; mov.append(gt)
    # Lichtkanten am Horizont, nur in Spiegelungen: zeichnen die Fasen der Lettern, Lupe, Pinzette und den Metallrahmen nach
    for nm, P_, fb, st in (('r', ((11, -9, 6.5), (11, 11, 6.5), (11, 11, .6), (11, -9, .6)), '#ffd2a0', 2.6), ('l', ((-11, 11, 6.), (-11, -9, 6.), (-11, -9, .8), (-11, 11, .8)), '#a8c4ff', 1.5), ('o', ((9, 14, 6.), (-9, 14, 6.), (-9, 14, .8), (9, 14, .8)), '#ffdcb4', 1.9)):
        me = bpy.data.meshes.new('s3_kante_' + nm); me.from_pydata(P_, [], [(0, 1, 2, 3)]); me.materials.append(emis('s3_kante_' + nm, fb, st)[0]); me.materials[0].cycles.emission_sampling = 'NONE'; o = link(bpy.data.objects.new('s3_kante_' + nm, me)); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    nur_s3(L); gl = schein(); vals.append((gl, 'default_value'))
    def pose(t):
        for m in G: m.licht(Z.hell(m.nr, t)); m.pose(t - Z.APRIL0 if m.nr == 4 else t - 4.5 - (m.nr * .73) % 3)
        for i in range(12): q = Z.hell(i + 1, t); K[i].default_value = .02 + .98 * q * lerp(.86, 1., ss(0, 1.4, t - Z.AN[i + 1])); DK[i].default_value = .004 + .055 * q
        K[12].default_value = roehre(t); gl.default_value = .20 * (1 - s5(5.9, 6.6, t)); gt.location.x = -3.4 + 1.5 * t
        p, z, u, l, fo, bl = fahrt(t, april); blick(cam, p, z, u, l); cam.data.dof.focus_distance = fo; cam.data.dof.aperture_fstop = bl
    pose(0); return sammeln(pose, G, mov, vals)

# ---------- eigene Aufrufe ----------
def bilder_backen():
    """Motivsammlung 6 × 2 Felder zu 300 × 450 aus den Kontrollbildern der Miniaturen"""
    q = '/tmp/claude-0/s/292135342584/scratchpad/rb/kontrolle/'; B = [Image.open(f'{q}blatt{i}.jpg').convert('RGB') for i in (0, 1)]; w, h = 540, 713; o = Image.new('RGB', (1800, 900))
    mitte = {0: (270, 420), 1: (300, 420), 2: (250, 420), 3: (240, 420), 4: (270, 425), 5: (285, 425), 6: (270, 400), 7: (265, 420), 8: (270, 420), 9: (270, 425), 10: (260, 415), 11: (260, 415)}
    for i in range(12):
        j = i if i < 11 else 6; b = B[j // 6]; k = j % 6; x0, y0 = k % 3 * w, k // 3 * h; cx, cy = mitte[i]; bb, hh = 290, 435; c = b.crop((round(x0 + cx - bb / 2), round(y0 + cy - hh / 2), round(x0 + cx + bb / 2), round(y0 + cy + hh / 2))).resize((300, 450), Image.LANCZOS); o.paste(c, (i % 6 * 300, i // 6 * 450))
    o.save(f'{D}/s3_bilder.jpg', quality=90); print('s3_bilder.jpg', o.size)
def _april():
    reset(90, 160, 1); m = laden(4, True); a = math.radians(DREH[3]); x, y = dia_ort(4); q = Euler((-math.pi / 2, 0, a)); m.wurzel.rotation_euler = q; m.wurzel.location = Vector((x, y, Z0 - .001)) - q.to_matrix() @ Vector((0, 0, H / 2)); bpy.context.view_layer.update(); return m
def bild_ort(p, z, u, l, X):
    """Lage eines Punkts im Bild in Prozent (x von links, y von oben)"""
    a = (p - z).normalized(); r = u.cross(a).normalized(); o = a.cross(r); v = Vector(X) - p; t = -v.dot(a); h = 18 / l; return round(50 + 50 * v.dot(r) / t / (h * 9 / 16), 1), round(50 - 50 * v.dot(o) / t / h, 1)
if __name__ == '__main__':
    if sys.argv[1] == 'bilder': bilder_backen()
    if sys.argv[1] == 'lage':
        ap = _april(); q = 1.5 * PX - .045; PU = {'Zahl oben links': (-1.4, YZ + KAP / 2, .2), 'Zahl oben rechts': (1.4, YZ + KAP / 2, .2), 'Zahl unten': (0, YZ - KAP / 2, .2), 'Raster oben links': (-q, 2 * PY - .035, .06), 'Raster oben rechts': (q, 2 * PY - .035, .06), 'Raster unten links': (-q, -2 * PY + .035, .06), 'Raster unten rechts': (q, -2 * PY + .035, .06), 'Glas unten links': (-GX, GU, 0), 'Tisch oben': (0, GO + ME, 0)}
        for t in map(float, sys.argv[2:]): f = fahrt(t, ap); print(f't {t}: Ort {tuple(round(v, 2) for v in f[0])}'); [print(f'   {n:20s}', bild_ort(*f[:4], X)) for n, X in PU.items()]
    if sys.argv[1] == 'bahn':
        ap = _april(); T_ = np.arange(0, Z.RENDER_ENDE + .001, .04); F = [fahrt(float(t), ap) for t in T_]; O = np.array([f[0] for f in F]); B = np.array([(f[1] - f[0]).normalized() for f in F]); H_ = np.array([(f[2] - Vector(b) * f[2].dot(Vector(b))).normalized() for f, b in zip(F, B)]); v = np.diff(O, axis=0) / .04; w_ = np.degrees(np.arccos(np.clip((B[1:] * B[:-1]).sum(1), -1, 1))) / .04; hw = np.degrees(np.arccos(np.clip((H_[1:] * H_[:-1]).sum(1), -1, 1))) / .04; g = np.linalg.norm(v, axis=1); dv = np.linalg.norm(np.diff(v, axis=0), axis=1)
        zr = np.array([o[2] + .36 for o in O[1:]]); rel = g / np.maximum(zr, .2)
        for i in range(0, len(g), 5): print(f't {T_[i]:.2f}  Ort {np.round(O[i], 2)}  v {g[i]:.2f}  Drehung {w_[i]:.1f}°/s  Rolle {hw[i]:.1f}°/s')
        r2 = np.linalg.norm(np.diff(v / np.maximum(zr, .2)[:, None], axis=0), axis=1); print('größte Änderung der bezogenen Geschwindigkeit je Bild', round(float(r2.max()), 3), 'bei t', round(float(T_[1 + r2.argmax()]), 2), '| größte Drehung', round(float(w_.max()), 1), '°/s bei', round(float(T_[w_.argmax()]), 2), '| größter Sprung der Drehrate', round(float(np.abs(np.diff(w_)).max()), 1), 'bei', round(float(T_[1 + np.abs(np.diff(w_)).argmax()]), 2))
        x, y = dia_ort(4); a = -math.radians(DREH[3]); innen = []
        for t, o in zip(T_, O):
            if o[2] < 1.: q = np.array((o[0] - x, o[1] - y)); q = (q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a)); innen.append((round(float(t), 2), round(float(o[2]), 3), round(min(.5 - abs(q[0]), H / 2 - abs(q[1])), 3)))
        print('Höhe über dem Glas und seitlicher Abstand zur Fensterkante:', innen[::6]); print('kleinster seitlicher Abstand beim Durchgang', min(i[2] for i in innen if i[1] < .15) if any(i[1] < .15 for i in innen) else 'kein Durchgang'); print('Bildecken in der Öffnung:', [(round(float(t), 2), passt(ap, 'nah', float(t) - Z.APRIL0)[0]) for t in T_[T_ >= Z.FLUG[1]][::8]])
