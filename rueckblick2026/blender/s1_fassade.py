# Stil 1 „Nachtfassade“: Winternacht in der Großstadt, eine Hochhausfassade mit zwölf großen Fenstern, auf der Dachkante leuchtet 2026.
# Maße: 1 Einheit = Breite einer Fensteröffnung. Öffnungen liegen in der Ebene y = 0, die Fassade steht davor (y < 0), die Kamera kommt von −y.
from rb import *
from netzbau import *                    # auch die Shader-Helfer mit Unterstrich
import zeiten as Z, random
from scipy.signal import fftconvolve
from scipy.ndimage import distance_transform_edt

PX, PZ = 1.36, 1.42                     # Rastermaß
XR = [(-1.5 + i) * PX for i in range(4)]  # Achsen der Lisenen
YF, YL = -.30, -.46                     # Vorderkante Pfeiler, Vorderkante Lisene
ZO = 3 * PZ + H                         # Oberkante der obersten Öffnung
ZG = ZO + .115                          # Unterkante Hauptgesims
XB = 2.33                               # halbe Gebäudebreite
ZT = -.46                               # Terrasse
GR = 1.57                               # Schriftgröße der Jahreszahl (Ziffernhöhe 0,74 davon)
ZZ = ZG + .22                           # Fuß der Ziffern
YZ = -.36                               # Mitte der Ziffern
FARBE = {1: '#a8c4ff', 2: '#ffb27a', 3: '#8fd8e8', 4: '#9db4ff', 5: '#ffc27a', 6: '#ffb066', 7: '#b6e59a', 8: '#8fa6ff', 9: '#b9d2ff', 10: '#c7a4ff', 11: '#a9bcff', 12: '#9fc0ff'}

# ---------- Stoffe ----------
def _welt(nt, sc=(1, 1, 1)):
    g = nt.nodes.new('ShaderNodeNewGeometry'); m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = sc; nt.links.new(g.outputs['Position'], m.inputs[0]); return m.outputs[0], g
def _rech(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def stein(name='s1_stein', c1='#565c67', c2='#343942', rau=.42):
    """geschliffener dunkler Naturstein: Wolken, feine Körnung, einzelne helle Adern, jede Platte in eigenem Ton; auf waagerechten Kanten etwas Reif"""
    def f(nt, b):
        L = nt.links; v, g = _welt(nt); k = _misch(nt, _rau(nt, v, 1.7, 6, .3, .72, verz=.6), c1, c2); k = _mal(nt, k, _bereich(nt, g.outputs['Random Per Island'], 0, 1, .72, 1.30)); k = _mal(nt, k, _rau(nt, v, 95, 2, .35, .72, .74, 1.45))
        a = _rech(nt, 'ABSOLUTE', _rech(nt, 'SUBTRACT', _rau(nt, v, 1.15, 5, .2, .8, 0, 1, 1.4), .5)); k = _misch(nt, _rech(nt, 'MULTIPLY', _bereich(nt, a, .012, .0, 0, .5), _rau(nt, v, 2.3, 2, .5, .62)), k, '#8d8f94')
        n = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], n.inputs[0]); fr = _rech(nt, 'MULTIPLY', _bereich(nt, n.outputs[2], .35, .8), _rau(nt, v, 24, 4, .32, .6, .35, 1.)); k = _misch(nt, fr, k, '#dfe6f0'); L.new(k, b.inputs['Base Color'])
        L.new(_rech(nt, 'MULTIPLY_ADD', fr, .4, _rau(nt, v, 6, 5, .3, .7, rau - .12, rau + .16)), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5
        L.new(_bump(nt, _rau(nt, v, 130, 3, .3, .7), .12, .002, _bump(nt, _rau(nt, v, 7, 4, .3, .7), .10, .01)), b.inputs['Normal'])
    return G_(name, f)
def bronze(name='s1_bronze', c='#7c6650', rau=.33, dunkel=.72):
    """eloxiertes, gebürstetes Metall mit Schlieren und abgegriffenen, helleren Stellen"""
    def f(nt, b):
        L = nt.links; v, g = _welt(nt, (1, 1, .06)); w, _ = _welt(nt); b.inputs['Metallic'].default_value = 1.
        k = _mal(nt, _misch(nt, _rau(nt, w, 2.6, 5, .32, .7), c, c), _rau(nt, w, 2.6, 5, .3, .7, dunkel, 1.1)); L.new(_mal(nt, k, _rau(nt, w, 48, 3, .3, .7, .92, 1.07)), b.inputs['Base Color'])
        L.new(_rech(nt, 'ADD', _rau(nt, v, 70, 3, .3, .7, rau - .04, rau + .05), _rau(nt, w, 3.5, 5, .45, .75, 0., .16)), b.inputs['Roughness']); L.new(_bump(nt, _rau(nt, w, 9, 3, .3, .7), .05, .004), b.inputs['Normal'])
    return G_(name, f)
def schneestoff():
    def f(nt, b):
        L = nt.links; v, g = _welt(nt); L.new(_misch(nt, _rau(nt, v, 5, 4, .3, .7), '#e9eef7', '#dbe3f0'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Sheen Weight'].default_value = .15
        L.new(_bump(nt, _rau(nt, v, 140, 3, .3, .7), .35, .003, _bump(nt, _rau(nt, v, 26, 4, .3, .7), .35, .012)), b.inputs['Normal'])
    return G_('s1_schnee', f)

# ---------- Schnee ----------
def _rauschen(nx, ny, seed, sig):
    r = np.random.default_rng(seed).normal(size=(ny + 40, nx + 40)); r = gaussian_filter(r, sig)[20:-20, 20:-20]; return r / (np.abs(r).max() + 1e-9)
def schneeplatte(name, x0, x1, y0, y1, z, h, seed=1, res=.016, ueber=.02, m=None, wehe=0.):
    """liegender Schnee: rund auslaufende Decke mit welliger, leicht überhängender Vorderkante"""
    nx, ny = max(6, int((x1 - x0) / res)), max(6, int((y1 - y0) / res)); U, V = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); w, d = x1 - x0, y1 - y0
    n1 = _rauschen(nx, ny, seed, .10 / res); n2 = _rauschen(nx, ny, seed + 9, .035 / res); dx = np.minimum(U, 1 - U) * w; dy0, dy1 = V * d, (1 - V) * d; r = h * 1.15
    e = lambda q: np.sqrt(np.clip(1 - (1 - np.clip(q / r, 0, 1)) ** 2, 0, 1)); hh = h * (1 + .34 * n1 + .12 * n2) * e(dx) * e(dy0) * np.maximum(e(dy1), .5)
    hh = hh + wehe * np.exp(-dx / .055) * e(dy1) * np.clip(dy0 / (d * .5), 0, 1) * (1 + .4 * n1); X = x0 + U * w; Y = y0 + V * d; lip = np.repeat(_rauschen(nx, 3, seed + 3, .05 / res)[1:2], ny, 0); Y = Y - ueber * (1 + .8 * lip) * np.clip(1 - dy0 / (r * 1.6), 0, 1) * np.sin(np.clip(hh / h, 0, 1) * math.pi * .75)
    P = np.stack([X, Y, z + hh], -1).reshape(-1, 3); ix = np.arange(nx * ny).reshape(ny, nx); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); me.materials.append(m or schneestoff()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); return me
def schnee(name, *a, **k): return link(bpy.data.objects.new(name, schneeplatte(name, *a, **k)))

# ---------- Jahreszahl ----------
def ziffern(root):
    """vier Leuchtbuchstaben: Metallkasten mit schmalem Rand, vorn mattes, von innen beleuchtetes Glas; Schnee auf den Oberkanten; Gestell dahinter"""
    px = 420; ft = ImageFont.truetype(f'{D}/font_IT800.ttf', px); s = GR / px; ges = ft.getlength('2026'); x = -ges / 2; T_ = .085; kasten = bronze('s1_kasten', '#5b4a39', .38); B = []; V, F = [], []
    for i, c in enumerate('2026'):
        adv = ft.getlength(c); cx = (x + adv / 2) * s; x += adv
        def zeichen(off, ex, bev, m, y):
            cu = bpy.data.curves.new('s1_z', 'FONT'); cu.body = c; cu.font = bpy.data.fonts.load(f'{D}/font_IT800.ttf', check_existing=True); cu.size = GR / .7437; cu.extrude = ex; cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.offset = off - bev; cu.resolution_u = 16; cu.materials.append(m)
            o = link(bpy.data.objects.new('s1_ziffer', cu)); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (cx - adv * s / 2, y, ZZ); o.parent = root; return o
        zeichen(0., T_ - .008, .008, kasten, YZ)
        # Helligkeit der Front: LED-Reihen hinter Milchglas, zum Rand hin etwas dunkler
        w_, h_ = int(adv) + 80, px + 60; im = Image.new('L', (w_, h_), 0); ImageDraw.Draw(im).text((40, h_ - 40), c, font=ft, fill=255, anchor='ls'); a = np.asarray(im, float) / 255; d = distance_transform_edt(a > .5); mitte = np.clip(d / d.max(), 0, 1); led = np.zeros_like(a); rng = np.arange(0, 60, 1)
        yy, xx = np.mgrid[0:h_, 0:w_]; gitter = (np.cos(xx / 26 * TAU) * .5 + .5) * (np.cos(yy / 26 * TAU) * .5 + .5); g = .48 + .42 * mitte ** .75 + .18 * gaussian_filter(gitter * (mitte > .25), 4)
        m = bpy.data.materials.new(f's1_front{i}'); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(np.clip(g, 0, 1), f's1_front{i}', 'Non-Color'); t.extension = 'EXTEND'; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (w_ * s), 1 / (h_ * s), 1); mp.inputs['Location'].default_value = (40 / w_, 40 / h_, 0)
        nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); fa = nt.nodes.new('ShaderNodeValToRGB'); e = fa.color_ramp.elements; e[0].position = .45; e[0].color = srgb('#b8651f'); e[1].position = 1.; e[1].color = srgb('#ffdca8'); nt.links.new(t.outputs[0], fa.inputs[0]); nt.links.new(fa.outputs[0], b.inputs['Emission Color'])
        b.inputs['Base Color'].default_value = srgb('#0c0b0a'); b.inputs['Roughness'].default_value = .4; b.inputs['Emission Strength'].default_value = 4.; zeichen(-.020, .004, 0., m, YZ - T_ - .001); B.append((b.inputs['Emission Strength'], cx))
        # Schneehauben auf allen nach oben offenen, nicht zu steilen Kanten
        for col0 in range(1): pass
        M_ = a > .5; oben = M_ & ~np.vstack([np.zeros((1, w_), bool), M_[:-1]]); laeufe = []
        for X_ in range(w_):
            for Y_ in np.nonzero(oben[:, X_])[0]:
                for l in laeufe:
                    if l[-1][0] == X_ - 1 and abs(l[-1][1] - Y_) <= 1.6: l.append((X_, Y_)); break
                else: laeufe.append([(X_, Y_)])
        for l in laeufe:
            if len(l) < 26: continue
            l = np.array(l, float); l = l[::3]; xs = cx + (l[:, 0] - 40 - adv / 2) * s; zs = ZZ + (h_ - 40 - l[:, 1]) * s; zs = gaussian_filter(zs, 1.2, mode='nearest'); n = len(xs); u = np.linspace(0, 1, n); rnd = gaussian_filter(np.random.default_rng(i * 7 + n).normal(size=n + 20), 4)[10:-10]; hh = (.042 + .05 * rnd) * np.sqrt(np.clip(1 - np.abs(2 * u - 1) ** 5, 0, 1)); hh = np.clip(hh, .001, .07); q = np.linspace(-1, 1, 11); b0 = sum(len(v) for v in V)
            P = np.stack([np.repeat(xs[:, None], 11, 1), YZ + q[None] * (T_ + .012) * np.ones((n, 1)), zs[:, None] - .004 + hh[:, None] * np.sqrt(np.clip(1 - np.abs(q[None]) ** 3, 0, 1))], -1).reshape(-1, 3); V.append(P); ix = np.arange(n * 11).reshape(n, 11) + b0; F.append(np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4))
    me = bpy.data.meshes.new('s1_haube'); me.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(F).tolist()); me.materials.append(schneestoff()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update(); link(bpy.data.objects.new('s1_haube', me)).parent = root
    # Gestell: zwei Holme, Pfosten, Streben nach hinten, Fußplatten, Kabel
    st = M('s1_stahl', '#23262b', .5, metal=.8, noise=.12, nscale=30); g = Netz('s1_gestell'); b_ = ges * s / 2; hy = YZ + T_ + .05
    for z in (ZZ + .28, ZZ + .88): g.box((2 * b_ + .16, .045, .055), (0, hy, z), st, .008)
    for i in range(9):
        X_ = -b_ + .06 + i * (2 * b_ - .12) / 8; g.box((.04, .04, 1.18), (X_, hy + .048, ZG + .13 + .59), st, .006); g.zyl((X_, hy + .06, ZZ + .88), (X_, hy + .62, ZG + .15), .014, st, 8); g.box((.13, .13, .02), (X_, hy + .048, ZG + .147), st, .004)
    for i in range(18): X_ = -b_ + .12 + i * (2 * b_ - .24) / 17; g.box((.03, .06, .03), (X_, YZ + T_ + .015, ZZ + (.28 if i % 2 else .88)), st)
    g.fertig().parent = root; return B, b_

# ---------- Fassade ----------
def fenstereinheit():
    """Rahmen (zweistufig), schräge Metall-Laibung, Sohlbank aus Stein; Ursprung = Mitte der Öffnungsunterkante"""
    br, li, st = bronze(), bronze('s1_laibung', '#97866f', .40, .82), stein(); n = Netz('s1_fenster')
    for x0, x1, y0, y1 in ((.504, .552, -.085, -.030), (.491, .530, -.050, -.004)):
        d, ym, dy = x1 - x0, (y0 + y1) / 2, y1 - y0; u0, u1 = -(x0 - .5), H + (x0 - .5)
        for s_ in (-1, 1): n.box((d, dy, u1 - u0 + 2 * d), (s_ * (x0 + x1) / 2, ym, (u0 + u1) / 2), br, .006)
        for z in (u0 - d / 2, u1 + d / 2): n.box((2 * x0, dy, d), (0, ym, z), br, .006)
    zu, zo = -.050, H + .050; a, b = .600, .550
    for s_ in (-1, 1): n.prisma([(s_ * b, -.06), (s_ * a, YF - .004), (s_ * (a + .03), YF - .004), (s_ * (a + .03), -.06)], zu, zo + .06, li, 'z')
    n.prisma([(-.06, zo), (YF - .004, zo + .030), (YF - .004, zo + .05), (-.06, zo + .05)], -a, a, li, 'x')
    n.box((PX - .052, .36, .050), (0, -.235, -.077), st, .008); n.box((PX - .052, .012, .016), (0, -.405, -.108), br, .003); return n.netz()
def fassade(root):
    st, br, dk = stein(), bronze(), M('s1_dunkel', '#0a0b0e', .7); n = Netz('s1_wand'); zt0, h_ = -.12, PZ / 4
    zm = lambda i: zt0 + i * h_
    for k, X_ in enumerate(XR):
        aussen = k in (0, 3); s_ = -1 if k == 0 else 1
        n.box((.17, .26, ZG + .5), (X_, YF + .15, ZG / 2 - .25), dk)
        for i in range(-1, 16):
            z0, z1 = zm(i), min(zm(i + 1), ZG)
            if z1 - z0 < .03: continue
            for q in (-1, 1): n.box((.056, .10, z1 - z0 - .008), (X_ + q * .0535, YF + .05, (z0 + z1) / 2), st, .005)
        if aussen:
            x0, x1 = X_ + s_ * .084, s_ * XB; n.box((abs(x1 - x0) - .03, 2.4, ZG + .5), ((x0 + x1) / 2, YF + 1.23, ZG / 2 - .25), dk)
            for i in range(-1, 16):
                z0, z1 = zm(i), min(zm(i + 1), ZG)
                if z1 - z0 < .03: continue
                n.box((abs(x1 - x0) - .008, .10, z1 - z0 - .008), ((x0 + x1) / 2, YF + .05, (z0 + z1) / 2), st, .006); n.box((.10, 2.3, z1 - z0 - .008), (s_ * (XB - .05), YF + 1.26, (z0 + z1) / 2), st, .006)
        for i in range(-1, 5):                                       # Lisene: Metallprofil mit Stoß je Geschoss
            z0, z1 = -.12 + i * PZ, min(-.12 + (i + 1) * PZ, ZG)
            if i < 0: z0 = ZT + .02
            if z1 - z0 < .05: continue
            n.box((.050, .155, z1 - z0 - .006), (X_, (YL + YF) / 2 - .002, (z0 + z1) / 2), br, .007); n.box((.074, .02, z1 - z0 - .006), (X_, YL - .003, (z0 + z1) / 2), br, .005)
    # Foyer unter der untersten Reihe: warm erleuchtete Glasfront hinter Stützen
    n.box((2 * XB, .34, .085), (0, YF + .10, -.158), st, .008); n.box((2 * XB, .012, .02), (0, YF - .075, -.19), br, .003); n.box((2 * XB - .04, .4, .60), (0, YF + .43, -.36), dk); lo = foyerglas(); f = Netz('s1_foyer'); f.flach([(-XB + .05, YF + .16, ZT), (XB - .05, YF + .16, ZT), (XB - .05, YF + .16, -.19), (-XB + .05, YF + .16, -.19)], lo); f.fertig().parent = root
    for j in range(31): X_ = -XB + .06 + j * (2 * XB - .12) / 30; n.box((.014 if j % 5 else .05, .05 if j % 5 else .12, .28), (X_, YF + .13 - (0 if j % 5 else .03), ZT + .135), br if j % 5 else st, .003)
    n.box((2 * XB - .1, .02, .012), (0, YF + .13, ZT + .19), br)
    # Hauptgesims: Schattenfuge, Platte, Tropfkante aus Metall, Aufkantung hinten
    n.box((2 * XB - .02, .20, .05), (0, YF + .10, ZG - .02), dk); n.box((2 * XB + .20, 2.6, .115), (0, .66, ZG + .072), st, .012); n.box((2 * XB + .23, .03, .075), (0, -.655, ZG + .075), br, .006)
    n.box((2 * XB + .1, .14, .34), (0, .75, ZG + .28), st, .01); n.box((2 * XB + .16, .20, .03), (0, .75, ZG + .465), br, .006)
    # Terrasse
    n.box((2 * XB + 1.2, 2.0, .12), (0, YF - .95, ZT - .06), nass(), .012); n.box((2 * XB + 1.24, .03, .16), (0, YF - 1.965, ZT - .07), br, .006); n.box((2 * XB + 1.0, 1.75, 3.6), (0, YF - .95, ZT - 1.93), st)
    n.fertig().parent = root
    un = fenstereinheit(); S = [schneeplatte(f's1_bank{i}', -PX / 2 + .032, PX / 2 - .032, -.412, -.09, -.053, .046, 11 + i, wehe=.055) for i in range(5)]
    for i in range(12):
        o = link(bpy.data.objects.new('s1_fenster', un)); o.location = ((i % 3 - 1) * PX, 0, (3 - i // 3) * PZ); o.parent = root; q = link(bpy.data.objects.new('s1_bank', S[(i * 3) % 5])); q.location = o.location; q.parent = root
        if i % 2: q.scale.x = -1
    for j, (a, b, c, d, z, h) in enumerate(((-XB - .10, XB + .10, -.665, .66, ZG + .128, .055), (-XB - .08, XB + .08, .66, .84, ZG + .478, .06))): schnee(f's1_decke{j}', a, b, c, d, z, h, 40 + j, .022, .03).parent = root

def nass():
    """nasser, dunkler Granit: Pfützen spiegeln, dazwischen matte Stellen, feine Plattenfugen"""
    def f(nt, b):
        L = nt.links; v, g = _welt(nt); q = nt.nodes.new('ShaderNodeTexBrick'); q.inputs['Scale'].default_value = 1.; q.inputs['Brick Width'].default_value = .30; q.inputs['Row Height'].default_value = .15; q.inputs['Mortar Size'].default_value = .0035; q.inputs['Color1'].default_value = srgb('#3a3e46'); q.inputs['Color2'].default_value = srgb('#2a2d34'); q.inputs['Mortar'].default_value = srgb('#0c0d10'); L.new(v, q.inputs['Vector']); L.new(_mal(nt, q.outputs['Color'], _rau(nt, v, 9, 5, .3, .7, .7, 1.2)), b.inputs['Base Color'])
        L.new(_rau(nt, v, 2.4, 5, .42, .62, .10, .42), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .8; L.new(_bump(nt, _rau(nt, v, 22, 4, .3, .7), .10, .004, _bump(nt, _rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .4, .003)), b.inputs['Normal'])
    return G_('s1_nass', f)
def schneereste(root):
    """Schnee auf der Terrasse: hoch am Geländer und an den Bäumen, in der Mitte freigelaufen; taucht mit natürlicher Kante in den Boden"""
    x0, x1, y0, y1, res = -XB - .58, XB + .58, YF - 1.93, YF + .12, .020; nx, ny = int((x1 - x0) / res), int((y1 - y0) / res); X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); a = _rauschen(nx, ny, 77, 11.); c = _rauschen(nx, ny, 78, 3.5); weg = np.abs(Y - (YF - .98 + .16 * np.sin(X * 1.1 + .6))); q = np.clip((weg - .42) / .5, 0, 1); q = q * q * (3 - 2 * q); hz = -.030 + .070 * q + .046 * a + .010 * c
    for tx, ty in TANNEN: hz += .040 * np.exp(-((X - tx) ** 2 + (Y - ty) ** 2) / .035)
    P = np.stack([X, Y, ZT + np.clip(hz, -.02, .075)], -1).reshape(-1, 3); ix = np.arange(nx * ny).reshape(ny, nx); K = hz > -.018; q4 = (K[:-1, :-1] | K[:-1, 1:] | K[1:, 1:] | K[1:, :-1]).ravel(); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)[q4]
    me = bpy.data.meshes.new('s1_reste'); me.from_pydata(P.tolist(), [], F.tolist()); me.materials.append(schneestoff()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); link(bpy.data.objects.new('s1_reste', me)).parent = root
TANNEN = ((-2.42, -.62), (2.45, -.60), (-.70, -.44), (.70, -.44), (-2.62, -1.25), (2.64, -1.35))
def foyerglas():
    """Blick ins Foyer: warmes Licht von der Decke, unscharfe Möbel und Pflanzen als dunklere Flecken"""
    m = bpy.data.materials.new('s1_foyerglas'); nt, b = nodes(m); L = nt.links; v, g = _welt(nt); z = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(v, z.inputs[0]); w, _ = _welt(nt, (5.5, 1, 2.2)); hell = _rech(nt, 'MULTIPLY', _bereich(nt, z.outputs[2], ZT, ZT + .25, .35, 1.), _rau(nt, w, 1.6, 4, .38, .62, .28, 1.15)); L.new(_mal(nt, _misch(nt, _rau(nt, w, .7, 2, .4, .6), '#ffb668', '#ffd9a0'), hell), b.inputs['Emission Color'])
    b.inputs['Base Color'].default_value = srgb('#0a0a0c'); b.inputs['Roughness'].default_value = .1; b.inputs['Emission Strength'].default_value = 1.1; m.cycles.emission_sampling = 'NONE'; return m
def kleinglas():
    """kleine Fenster anderer Stockwerke: jede Scheibe eigener Zustand (dunkel, gedimmt, hell, Fernseher), oben heller, Vorhänge am Rand"""
    m = bpy.data.materials.new('s1_kleinglas'); nt, b = nodes(m); L = nt.links; g = nt.nodes.new('ShaderNodeNewGeometry'); uv = nt.nodes.new('ShaderNodeUVMap'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], x.inputs[0]); r = g.outputs['Random Per Island']; c = nt.nodes.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'CONSTANT'; e = c.color_ramp.elements
    st = [(0, '#070c18'), (.44, '#2a1c10'), (.56, '#a8682c'), (.70, '#f0b06a'), (.84, '#ffe0b4'), (.93, '#3f5fa8'), (.97, '#c98a48')]
    while len(e) < len(st): e.new(.5)
    for i, (p, f) in enumerate(st): e[i].position = p; e[i].color = srgb(f)
    L.new(r, c.inputs[0]); q = _rech(nt, 'FRACT', _rech(nt, 'MULTIPLY', r, 37.)); vor = _rech(nt, 'MULTIPLY_ADD', q, .30, .06); rand = _rech(nt, 'MINIMUM', x.outputs[0], _rech(nt, 'SUBTRACT', 1., x.outputs[0])); k = _rech(nt, 'MULTIPLY_ADD', _rech(nt, 'GREATER_THAN', rand, vor), .45, .55); k = _rech(nt, 'MULTIPLY', k, _bereich(nt, x.outputs[1], 0, 1, .45, 1.1))
    L.new(_mal(nt, c.outputs[0], k), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; b.inputs['Base Color'].default_value = srgb('#0a0e16'); b.inputs['Roughness'].default_value = .08; m.cycles.emission_sampling = 'NONE'; return m
WARN = []
def nebenbau(root):
    """Seitenflügel und untere Stockwerke mit kleinen Fenstern: machen aus der Wand ein Hochhaus"""
    WARN.clear(); st, br, gl, sn = stein(), bronze(), kleinglas(), schneestoff(); n = Netz('s1_fluegel'); V, F, U = [], [], []
    def front(x0, x1, z0, z1, y, bx=.150, bz=.215, px=.232, pz=.330):
        nx = int((x1 - x0 - .06) / px); ox = (x1 - x0 - nx * px) / 2
        for j in range(int((z1 - z0) / pz)):
            for i in range(nx):
                X_, Z_ = x0 + ox + (i + .5) * px, z1 - .10 - (j + .5) * pz; k = len(V); V.extend([(X_ - bx / 2, y - .004, Z_ - bz / 2), (X_ + bx / 2, y - .004, Z_ - bz / 2), (X_ + bx / 2, y - .004, Z_ + bz / 2), (X_ - bx / 2, y - .004, Z_ + bz / 2)]); F.append((k, k + 1, k + 2, k + 3)); U.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
                for q in (-1, 1): n.box((.012, .03, bz + .012), (X_ + q * (bx / 2 + .004), y - .014, Z_), br)
                n.box((bx + .02, .03, .012), (X_, y - .014, Z_ + bz / 2 + .004), br); n.box((.008, .016, bz), (X_ + bx * .16, y - .010, Z_), br); n.box((bx + .04, .045, .014), (X_, y - .022, Z_ - bz / 2 - .008), st); n.box((bx + .03, .040, .013), (X_, y - .022, Z_ - bz / 2 + .006), sn, .005)
            n.box((x1 - x0, .02, .016), ((x0 + x1) / 2, y - .008, z1 - .10 - j * pz), st)
    for s_, br_, zo, y in ((-1, 2.5, 3.05, 1.35), (1, 2.5, 4.35, 1.75)):
        x0, x1 = sorted((s_ * (XB + .16), s_ * (XB + .16 + br_))); n.box((br_, 2.2, 10.), ((x0 + x1) / 2, y + 1.1, zo - 5.), st); n.box((br_ + .08, .12, .16), ((x0 + x1) / 2, y - .02, zo + .06), st, .01); n.box((br_ + .06, .14, .035), ((x0 + x1) / 2, y - .02, zo + .15), sn, .015); front(x0, x1, -3.2, zo - .05, y)
        n.box((.5, .5, .42), ((x0 + x1) / 2 - s_ * .5, y + .7, zo + .2), st, .01); n.box((.52, .52, .05), ((x0 + x1) / 2 - s_ * .5, y + .7, zo + .43), sn, .02); xm = s_ * (XB + .62); WARN.append((xm, y + .4, zo + (1.25 if s_ > 0 else .8) + .012)); n.zyl((xm, y + .4, zo), (xm, y + .4, zo + (1.25 if s_ > 0 else .8)), .012, br, 8, .006); [n.zyl((xm - .09, y + .4, zo + q), (xm + .09, y + .4, zo + q), .004, br, 5) for q in (.45, .6, .72)]
    w = XB + .5; front(-w, w, ZT - 3.4, ZT - .10, YF - 1.825); n.fertig().parent = root
    me = bpy.data.meshes.new('s1_scheiben'); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array(U, np.float32).ravel()); me.materials.append(gl); me.update(); link(bpy.data.objects.new('s1_scheiben', me)).parent = root
def tanne(seed=1, h=.36):
    """kleine Tanne im Kübel mit Schnee auf den Ästen und Lichterkette"""
    rg = np.random.default_rng(seed); gr, sn, kb, li = M('s1_nadel', '#16301f', .8, noise=.1, nscale=60), schneestoff(), M('s1_kuebel', '#1c1e22', .5), leucht('s1_kette', '#ffd08a', 9.); li.cycles.emission_sampling = 'NONE'; n = Netz(f's1_tanne{seed}'); n.prisma([(-.045, 0), (.045, 0), (.055, .075), (-.055, .075)], -.05, .05, kb); n.zyl((0, 0, .07), (0, 0, h), .007, kb, 6, .002)
    for k in range(15):
        q = k / 14; r = (.135 * (1 - q) ** .85 + .010) * h / .36; z = .10 + (h - .115) * q
        for i in range(11 if q < .6 else 7):
            a = TAU * (i / (11 if q < .6 else 7)) + rg.normal() * .2 + k * .7; L = r * rg.uniform(.78, 1.12); d = np.array((math.cos(a), math.sin(a), 0)); s_ = np.array((-math.sin(a), math.cos(a), 0)); o = np.array((0, 0, z)); e = o + d * L + np.array((0, 0, -.32 * L)); b = L * .24
            for dz, f, m in ((0, 1., gr), (.006, .72, sn)):
                m_ = o + d * L * .55 + np.array((0, 0, -.06 * L + dz)); V = [o + np.array((0, 0, dz)), m_ + s_ * b * f, e * f + (o + d * L * .55) * (1 - f) + np.array((0, 0, dz)), m_ - s_ * b * f, m_ + np.array((0, 0, .012 * h / .36))]; n.add(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)] + ([(0, 3, 2, 1)] if m is gr else []), m)
            if rg.random() < .42: p = e * .92 + o * .08; n.box((.0052,) * 3, p, li, .0016)
    n.box((.016, .003, .016), (0, 0, h + .006), li, 0, (0, math.pi / 4, 0)); return n.netz()
def terrasse(root):
    """Geländer, Tannen und ein paar Menschen, die zur Wand hinaufschauen """
    from figuren import mensch, geher
    n = Netz('s1_gelaender'); br, st = bronze(), M('s1_stahl', '#23262b', .5, metal=.8, noise=.12, nscale=30); y = YF - 1.90; w = XB + .54; z = ZT + .005
    for i in range(61): n.box((.006 if i % 6 else .014, .010, .115), (-w + i * 2 * w / 60, y, z + .058), st)
    n.box((2 * w + .02, .020, .010), (0, y, z + .120), br, .003); n.box((2 * w, .008, .006), (0, y, z + .022), st); n.box((2 * w + .01, .018, .008), (0, y, z + .128), schneestoff(), .003); n.fertig().parent = root
    T_ = [tanne(1, .40), tanne(2, .33), tanne(3, .30)]
    for i, (x, yy) in enumerate(TANNEN): o = kopie(T_[(0, 0, 2, 2, 1, 1)[i]], (x, yy, ZT + .02), i * 1.3, 1., 's1_tanne'); o.parent = root
    for wer, lage_, x, yy, rz in (('p1', 'schaut', -1.45, -1.40, 170), ('p8', 'steht2', -1.30, -1.36, 190), ('k2', 'schaut', -1.19, -1.42, 176), ('p3', 'schaut', .28, -1.10, 188), ('p6', 'handy', .92, -1.52, 160), ('p5', 'schaut', 1.06, -1.48, 184), ('p1', 'arme', -.42, -1.62, 178), ('p8', 'schaut', -2.05, -.95, 165)): mensch(wer, lage_, (x, yy, ZT + .002), math.radians(rz), MS).parent = root
    G = []; A = 6.4 / (1.25 * MS)
    for wer, yy, ri, ph in (('p0', -1.27, 1, .40), ('p4', -1.20, 1, .418), ('p2', -.92, -1, .22)): o, schritt, w_ = geher(wer, (0, yy, ZT + .002), math.radians(90 * ri), MS); o.parent = root; G.append((o, schritt, ri, ph, w_))
    def stell(t):
        for o, schritt, ri, ph, _ in G: u = (ph + t / A) % 1.; o.location.x = ri * (u - .5) * 6.4; o.scale = (MS * min(1., u * 60, (1 - u) * 60) if .004 < u < .996 else 0.,) * 3; schritt((ph * A + t) * 1.25 * MS)
    return [g[0] for g in G], [v for g in G for v in g[4]], stell
MS = .130                               # Maßstab der Menschen: 1,77 m = 0,23 Einheiten

def eiszapfen(root):
    """Eiszapfen an Gesims und Sohlbänken, in lockeren Gruppen"""
    m = bpy.data.materials.new('s1_eis'); nt, b = nodes(m); b.inputs['Base Color'].default_value = srgb('#cfe2f8'); b.inputs['Roughness'].default_value = .10; b.inputs['Alpha'].default_value = .62; b.inputs['Specular IOR Level'].default_value = 1.; b.inputs['Emission Color'].default_value = srgb('#7fa4d8'); b.inputs['Emission Strength'].default_value = .05; rg = np.random.default_rng(6); n = Netz('s1_zapfen')
    def reihe(x0, x1, y, z, menge, lang):
        d = _rauschen(400, 3, int(abs(z) * 100 + abs(x0) * 10) + 1, 14.)[1]
        for _ in range(menge):
            q = rg.random(); k = d[int(q * 399)]
            if k < .05: continue
            L = lang * (.25 + 1.1 * k) * rg.uniform(.5, 1.2); X_ = x0 + (x1 - x0) * q; r_ = .0055 + .05 * L; n.zug([(X_, y, z + .004), (X_ + rg.normal() * .002, y, z - L * .4), (X_ + rg.normal() * .003, y - .001, z - L)], [r_, r_ * .55, r_ * .08], m, 6, kappe=False)
    reihe(-XB - .1, XB + .1, -.652, ZG + .040, 210, .13)
    for i in range(12): x, z = (i % 3 - 1) * PX, (3 - i // 3) * PZ; reihe(x - .62, x + .62, -.405, z - .114, 34, .060)
    n.fertig().parent = root

# ---------- Stadt im Hintergrund (Unschärfekreise fertig berechnet, rauschfrei) ----------
def _scheibe(r):
    n = int(r) + 2; y, x = np.mgrid[-n:n + 1, -n:n + 1]; d = np.hypot(x, y); k = np.clip(r + .5 - d, 0, 1) * (.72 + .28 * np.clip(d / r, 0, 1) ** 5); return k / k.sum()
def stadtbild(w, h, seed, r, tuerme, himmel=True, streu=0):
    """HDR-Bild (h, w, 4) in Tangens-Koordinaten; tuerme = [(x0, x1, oben, dichte, warm)], alles in Bildanteilen, oben = 0 oberste Zeile"""
    rg = np.random.default_rng(seed); im = np.zeros((h, w, 3)); al = np.zeros((h, w)); col = lambda c: np.array(srgb(c)[:3])
    if himmel:
        v = np.linspace(0, 1, h)[:, None, None]; st = [(0, '#04081a'), (.35, '#0a1534'), (.62, '#1c2a55'), (.80, '#4a3f5e'), (1., '#7a5a50')]; im[:] = np.stack([np.interp(v[..., 0], [p for p, _ in st], [col(c)[k] for _, c in st]) for k in range(3)], -1)
        wo = np.zeros((h, w))                                       # aufgerissene Winterwolken, von der Stadt her schwach warm angeleuchtet
        for q, g in ((.075, 1.), (.036, .55), (.017, .30), (.008, .15)): f = gaussian_filter(rg.normal(size=(h, w)), (h * q * .55, w * q * 1.5), mode='wrap'); wo += g * f / f.std()
        wo = np.clip(wo / wo.std() * .5 + .28, 0, 1.7); wo = (wo ** 1.3)[..., None] * np.clip(np.linspace(0, 1, h) / .16, 0, 1)[:, None, None] ** 1.5; warm = np.linspace(.25, 1., h)[:, None, None]; im += wo * (warm * col('#5a4466') * .30 + (1 - warm) * col('#33508f') * .24); al[:] = 1
    pt = np.zeros_like(im)
    for x0, x1, o, dichte, warm in tuerme:
        a, b, t = int(x0 * w), int(x1 * w), int(o * h); a, b = max(a, 0), min(b, w); g = np.linspace(1., .55, h - t)[:, None, None]; im[t:, a:b] = col('#0c1226') * (.8 + .5 * warm) * g[: h - t]; al[t:, a:b] = 1
        dx, dy = max(5, r * 1.1), max(6, r * 1.5)
        for Y in np.arange(t + dy, h - 2, dy):
            for X in np.arange(a + dx * .7, b - dx * .4, dx):
                if rg.random() > dichte * .72: continue
                c = col(rg.choice(['#ffb45e', '#ffcf8e', '#ffd9a8', '#ffe9cf', '#cfe0ff', '#ff9a4a'], p=[.28, .26, .2, .12, .09, .05])); yi, xi = int(np.clip(Y + rg.normal() * .6, 0, h - 1)), int(np.clip(X + rg.normal() * .6, 0, w - 1)); pt[yi, xi] += c * rg.lognormal(-.25, 1.0) * r * r * 1.5
    for _ in range(streu):
        yi, xi = int(h * (.80 + .2 * rg.random() ** .7)), int(w * rg.random()); pt[yi, xi] += col(rg.choice(['#ff5a34', '#ffd08a', '#fff0d8', '#ffb050', '#7fb0ff', '#58d6a0'], p=[.2, .3, .2, .2, .06, .04])) * rg.lognormal(.5, .8) * r * r * 2.2
    k = _scheibe(r); im = np.stack([fftconvolve(np.pad(im[..., c], int(r) + 3, mode='edge'), k, 'valid')[1:h + 1, 1:w + 1] for c in range(3)], -1) if False else np.stack([gaussian_filter(im[..., c], r * .55) for c in range(3)], -1); im += np.stack([fftconvolve(pt[..., c], k, 'same') for c in range(3)], -1); al = gaussian_filter(al, r * .5)
    return np.concatenate([np.clip(im, 0, None), np.clip(al, 0, 1)[..., None]], -1).astype(np.float32)
def kulisse(name, arr, breite, y, kraft=1., alpha=False):
    """ferne Ebene: steht nah hinter dem Haus (kaum Tiefenschärfe), wandert aber wie etwas in der Entfernung y; stell(kamera)"""
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(arr[::-1].ravel()); im.update()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; nt.links.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = kraft; out = e.outputs[0]
    if alpha: q = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(t.outputs[1], q.inputs[0]); nt.links.new(tr.outputs[0], q.inputs[1]); nt.links.new(out, q.inputs[2]); out = q.outputs[0]
    nt.links.new(out, o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    b, hh = breite / 2, breite * h / w; weit_, hoch = (1., 1.) if alpha else (1.6, 2.2)      # über der obersten Bildzeile geht der dunkle Himmel weiter (steiler Blick nach oben in Bild 0)
    me = bpy.data.meshes.new(name); me.from_pydata([(-b * weit_, 0, 0), (b * weit_, 0, 0), (b * weit_, 0, hh * hoch), (-b * weit_, 0, hh * hoch)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((.5 - weit_ / 2, 0), (.5 + weit_ / 2, 0), (.5 + weit_ / 2, hoch), (.5 - weit_ / 2, hoch)))]; me.materials.append(m)
    ob = link(bpy.data.objects.new(name, me)); ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False; return ob
def hintergrund():
    A = stadtbild(1400, 1540, 5, 11., [(0, .17, .52, .34, .5), (.13, .27, .60, .42, .8), (.24, .36, .47, .30, .3), (.34, .52, .66, .45, .8), (.50, .60, .50, .32, .5), (.58, .74, .62, .45, .9), (.72, .84, .44, .30, .4), (.82, 1., .56, .38, .7)], True, 260)
    B = stadtbild(1000, 1300, 8, 20., [(-.1, .20, .30, .26, .9), (.80, 1.1, .22, .24, .7)], False, 0)
    # (Objekt, wahre Entfernung y, Ebene y, Mitte x, Unterkante z)
    return [(kulisse('s1_stadt_fern', A, 138., 90, 1.25), 90., 3.4, 0., -27.), (kulisse('s1_stadt_nah', B, 40., 30, 1.1, True), 30., 3.1, 0., -9.)]

# ---------- Flocken ----------
def flocken(n=205, nah=34):
    rg = np.random.default_rng(3); m, b = emis('s1_flocke', '#dfe8ff', .55); b.inputs['Base Color'].default_value = srgb('#ffffff'); b.inputs['Roughness'].default_value = .8; ME = []
    for k in range(3):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); g = np.random.default_rng(k)
        for v in bm.verts: v.co *= .62 + .6 * g.random()
        me = bpy.data.meshes.new(f's1_flocke{k}'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ME.append(me)
    ws = bpy.data.materials.new('s1_flocke_nah'); ws.use_nodes = True; nt = ws.node_tree; nt.nodes.clear(); ao = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb('#c9d6f5'); em.inputs[1].default_value = .42; tc = nt.nodes.new('ShaderNodeTexCoord'); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(tc.outputs['Object'], ln.inputs[0]); oi = nt.nodes.new('ShaderNodeObjectInfo')
    nt.links.new(_rech(nt, 'MULTIPLY', _bereich(nt, ln.outputs['Value'], 1., .62), _rech(nt, 'MULTIPLY_ADD', oi.outputs['Random'], .20, .10)), mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ao.inputs[0]); ws.cycles.emission_sampling = 'NONE'; me = bpy.data.meshes.new('s1_scheibe'); me.from_pydata([(math.cos(a), 0, math.sin(a)) for a in np.arange(40) / 40 * TAU], [], [tuple(range(40))]); me.materials.append(ws)
    P = []
    for i in range(nah):
        y = -7.35 + 1.9 * (i + .5) / nah; d = 9.6 + y; o = link(bpy.data.objects.new('s1_flocke_nah', me)); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; hw = .34 * d + .7
        P.append(dict(o=o, y=y, x=rg.uniform(-hw, hw) + .1, ph=(i * .618 + .1 * rg.random()) % 1., v=rg.uniform(.42, .62), a=rg.uniform(.05, .16), f=rg.uniform(.10, .22), p=rg.random() * TAU, r=rg.uniform(.020, .038) * d / 2.6, dr=(0, 0, 0)))
    for i in range(n):
        y = -.75 - 4.2 * rg.random(); d = 11. + y; o = link(bpy.data.objects.new('s1_flocke', ME[i % 3])); o.visible_shadow = False; o.visible_diffuse = False; hw = .34 * d + .5
        P.append(dict(o=o, y=y, x=rg.uniform(-hw, hw), ph=rg.random(), v=rg.uniform(.42, .72), a=rg.uniform(.05, .22), f=rg.uniform(.10, .28), p=rg.random() * TAU, r=rg.uniform(.010, .021), dr=rg.normal(size=3) * .8))
    Z0, Z1 = -3.4, 9.2
    def stell(t, cam):
        for q in P:
            u = (q['ph'] + t * q['v'] / (Z1 - Z0)) % 1.; w = TAU * q['f'] * t + q['p']; o = q['o']; o.location = (q['x'] + q['a'] * math.sin(w) + .10 * math.sin(t * .23 + q['p']), q['y'] + .5 * q['a'] * math.cos(w * .8), Z1 - u * (Z1 - Z0))
            k = min(1., u * 40, (1 - u) * 40) * ss(1.3, 2.6, (o.location - cam).length); k = 0. if u < .004 or u > .996 else k; o.scale = (q['r'] * k,) * 3; o.rotation_euler = tuple(q['dr'] * t + q['p']) if len(q['o'].data.polygons) > 1 else (.12, 0, 0)
    return [q['o'] for q in P], stell

# ---------- Kamera ----------
def betak(u):
    """Anlauf und längeres Ausgleiten: Verteilung Beta(3, 4), Geschwindigkeit und Beschleunigung an beiden Enden 0"""
    u = cl(u); v = 1 - u; return 1 - v ** 6 - 6 * u * v ** 5 - 15 * u * u * v ** 4
def wandkamera(t):
    """(Ort, Ziel, Linse) der Wandansicht: Start tief und nah, zieht in 1,2 s auf, danach ruhiger Bogen"""
    k = (1 - cl(t / 1.45)) ** 3; a = t - 1.5
    p = Vector((.66 - .26 * a, -9.75 + .06 * a, 4.05 + .060 * a)); z = Vector((.05 - .02 * a, 0, 3.42 + .008 * a))   # hoch genug, dass man in alle Fenster auf den Boden sieht
    return p + Vector((.80, 3.48, -3.78)) * k, z + Vector((.12, 0, .375)) * k, 33.5

def _glanz(st=.32):
    """leichter Lichthof um helle Stellen (Kompositor auf dem Prozessor); gibt den Eingang für die Stärke zurück"""
    s = bpy.context.scene; s.render.compositor_device = 'CPU'; nt = bpy.data.node_groups.new('s1_glanz', 'CompositorNodeTree'); s.compositing_node_group = nt; nt.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare'); o = nt.nodes.new('NodeGroupOutput'); I = {i.name: i for i in g.inputs}; I['Type'].default_value = 'Bloom'; I['Quality'].default_value = 'High'; I['Threshold'].default_value = .9; I['Smoothness'].default_value = .4; I['Maximum'].default_value = 6.; I['Strength'].default_value = st; I['Size'].default_value = .55
    nt.links.new(rl.outputs['Image'], g.inputs['Image']); nt.links.new(g.outputs['Image'], o.inputs[0]); return I['Strength']

def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; _, himmel = world(None, .20, color='#24386e'); cam = camera(43.5, .5); G = []; glanz = _glanz(); root = empty('s1')
    for i in range(12): m = laden(i + 1); m.wurzel.location = ((i % 3 - 1) * PX, 0, (3 - i // 3) * PZ); G.append(m)
    fassade(root); nebenbau(root); TM, TW, tstell = terrasse(root); schneereste(root); eiszapfen(root); wm = leucht('s1_warn', '#ff3524', 6.); wm.cycles.emission_sampling = 'NONE'; wk = next(q for q in wm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; [cyl('s1_warnlampe', .016, .03, o_, wm, verts=12) for o_ in WARN]; zahl, zb = ziffern(root); KU = hintergrund(); FL, flock = flocken(); vals = [(k, 'default_value') for k, _ in zahl] + [(wk, 'default_value'), (glanz, 'default_value'), (himmel.inputs[1], 'default_value')]
    # Licht: je Fenster eine Leuchte in der Laibung (schaltet mit dem Fach), Voute unter dem Gesims und Schein der Zahl, kühles Streiflicht
    FE = []
    for m in G:
        x, _, z = m.wurzel.location; a = area('s1_laibungslicht', (x, -.17, z + H + .055), (x, -.21, z), .95, 1., srgb(FARBE[m.nr])[:3], .03); a.visible_camera = False; FE.append((m.nr, a.data, 13.)); vals.append((a.data, 'energy'))
        if m.nr >= 10: a = area('s1_terrassenlicht', (x, YF - .16, .62), (x, YF - 1.0, ZT), .8, 1., srgb(FARBE[m.nr])[:3], .5); a.visible_camera = False; a.visible_glossy = False; FE.append((m.nr, a.data, 16.)); vals.append((a.data, 'energy'))
    zs = []
    for (k, cx) in zahl:
        a = area('s1_schein', (cx, YZ - .30, ZZ + .75), (cx, YZ - .52, ZZ - .4), .9, 1., srgb('#ffc98a')[:3], .5); a.visible_camera = False; b_ = area('s1_voute', (cx * 1.12, -.56, ZG - .02), (cx * 1.12, YF - .02, ZG - 2.2), 1.1, 1., srgb('#ffc07a')[:3], .04); b_.visible_camera = False; zs.append((k, a.data, b_.data)); vals += [(a.data, 'energy'), (b_.data, 'energy')]
    area('s1_mond', (9.5, -8.5, 10.5), (0, -.3, 2.6), 2.4, 2400., srgb('#7ea2ff')[:3]); area('s1_strasse', (-6.5, -5.5, -3.), (0, -.3, 1.6), 3.0, 160., srgb('#ff9a55')[:3]); f_ = area('s1_foyerlicht', (0, YF - .02, -.21), (0, YF - 1.1, ZT), 4.4, 14., srgb('#ffc07a')[:3], .10); f_.visible_camera = False
    bpy.context.view_layer.update(); april = G[3]
    def funke(i, t):
        """Zündung der Ziffer i: Bild 0 brennt schon, dann ein kurzes Flackern, danach ruhig"""
        d = t - .03 * i
        if t < 0: return 0.
        return 1. if d < .05 else .12 if d < .10 else .85 if d < .15 else .30 if d < .20 + .05 * (i == 3) else 1.
    def pose(t):
        for m in G: m.licht(Z.hell(m.nr, t)); m.pose(t - Z.APRIL0 if m.nr == 4 else t - 3. * m.nr)
        fl = betak((t - Z.FLUG[0]) / (Z.FLUG[1] - Z.FLUG[0]))
        for nr, l, kr in FE: l.energy = kr * Z.hell(nr, t) * (1 - ss(.45, .93, fl) if nr == 4 else 1.)
        for i, (k, a, b_) in enumerate(zs): q = funke(i, t); k.default_value = 2.3 * q; a.energy = 26. * q; b_.energy = 30. * q
        p, z, l = wandkamera(t); u = Vector((0, 0, 1))
        if fl > 0: p1, z1, u, l1 = kam_welt(april, 'nah', t - Z.APRIL0); p = p.lerp(p1, fl); z = z.lerp(z1, fl); l = lerp(l, l1, fl)
        v = (z - p).normalized(); zi = max(0., 1 - t / 1.45) ** 3 if t > 0 else 1.; fo = Vector((0, .15, 2.9)).lerp(Vector((.5, YZ, ZZ + .5)), zi); dw = lerp((fo - p).dot(v), .75, fl); cam.data.dof.aperture_fstop = math.exp(lerp(math.log(.50), math.log(24.), fl)); blick(cam, p, z, u, l); cam.data.dof.focus_distance = dw
        for o, Y, y, mx, mz in KU: k = (y - p.y) / (Y - p.y); o.location = (p.x * (1 - k) + mx * k, y, p.z * (1 - k) + mz * k); o.scale = (k, 1, k)
        flock(t, p); tstell(t); wk.default_value = .6 + 16. * (.5 + .5 * math.sin(t * TAU / 2.4)) ** 5; glanz.default_value = .32 * (1 - fl); himmel.inputs[1].default_value = .20 * (1 - ss(.55, 1., fl))
    pose(0); return sammeln(pose, G, [cam] + FL + TM + [k[0] for k in KU], vals + TW + [(cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')])
