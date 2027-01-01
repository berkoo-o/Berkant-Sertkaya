"""Station Grablichter: zwei rote Grablichter mit Goldblechdeckel auf einer dunklen, leicht verschneiten Granitplatte. Nur die Flammen bewegen sich, allein abhängig von t (zeit).
Das Glühen der Becher wird rechnerisch aus der Flammenlage und dem Blickstrahl bestimmt (kein Rauschen), zwei kleine Punktlampen werfen den roten Schein auf Stein und Schnee."""
from st_tafel_teile import *
from g_teile import _map, _rau, _bump, _mal, _misch
TS = .060                                  # Oberkante der Steinplatte
AX, RB, HBE = .0525, .0335, .112           # halber Abstand der Lichter, Becherradius, Becherhöhe
ZF = .050                                  # Flammenmitte über der Platte (im Becher)
BP, TP = .64, .40                          # Steinplatte

def granit():
    def f(nt, b):
        L = nt.links; k = K(nt); o = _map(nt, (1, 1, 1)); v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 420.; L.new(o, v.inputs['Vector']); fl = k.xyz(v.outputs['Color']); n = _rau(nt, o, 60, 4, .3, .7); c = k.mix(k.glatt(fl[0], .72, .90), '#141519', '#2c2e34'); c = k.mix(k.glatt(fl[1], .93, .98), c, '#6b6d74'); c = k.mix(k.m('MULTIPLY', n, .5), c, '#0b0c0e')
        P = k.xyz(k.koord('Object')); reif = k.m('MULTIPLY', k.glatt(_rau(nt, o, 26, 5, .46, .74), .1, 1.), k.glatt(k.xyz(k.geo('Normal'))[2], .6, .95)); fein = k.glatt(_rau(nt, o, 900, 2, .40, .62), .2, .8); reif = k.m('MULTIPLY', k.m('MULTIPLY', reif, fein), .34); L.new(k.mix(reif, c, '#cdd8e8'), b.inputs['Base Color']); L.new(k.m('ADD', k.glatt(n, 0., 1., .16, .28), k.m('MULTIPLY', reif, .6)), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .55; L.new(_bump(nt, _rau(nt, o, 700, 2, .3, .7), .06, .0003), b.inputs['Normal'])
    return G_('grab_granit', f)
def grabschnee():
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); L.new(_misch(nt, _rau(nt, o, 60, 4, .3, .7), '#d5deec', '#f3f6fb'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7; b.inputs['Specular IOR Level'].default_value = .3; L.new(_bump(nt, _rau(nt, o, 520, 4, .3, .7), .55, .0016, _bump(nt, _rau(nt, o, 130, 3, .3, .7), .5, .003)), b.inputs['Normal'])
    return G_('grab_schnee', f)
def lochring(b, r0, z0, r1, z1, n, rl, m, tief=.0009, k=6, a0=0.):
    """Kegelring von (r0, z0) nach (r1, z1) mit n runden Löchern vom Radius rl"""
    L = math.hypot(r1 - r0, z1 - z0); rm = (r0 + r1) / 2; hb = math.pi * rm / n; hh = L / 2; nr = np.array(((z1 - z0) / L, -(r1 - r0) / L))
    sq = [(-hb + 2 * hb * i / k, -hh) for i in range(k)] + [(hb, -hh + 2 * hh * i / k) for i in range(k)] + [(hb - 2 * hb * i / k, hh) for i in range(k)] + [(-hb, hh - 2 * hh * i / k) for i in range(k)]; N_ = len(sq); kr = [(rl * math.cos(math.atan2(y, x)), rl * math.sin(math.atan2(y, x))) for x, y in sq]; mi = [((a + 1.18 * c) / 2.18 if False else c + (a - c) * .25, d + (e - d) * .25) for (a, e), (c, d) in zip(sq, kr)]
    for j in range(n):
        A = a0 + (j + .5) * TAU / n; V = []
        for P, t in ((sq, 0.), (mi, 0.), (kr, -.0002), (kr, -tief)):
            for x, y in P: f = (y + hh) / L; r = r0 + (r1 - r0) * f + nr[0] * t; z = z0 + (z1 - z0) * f + nr[1] * t; a = A + x / rm; V.append((r * math.cos(a), r * math.sin(a), z))
        b.add(V, [(q * N_ + i, q * N_ + (i + 1) % N_, (q + 1) * N_ + (i + 1) % N_, (q + 1) * N_ + i) for q in range(3) for i in range(N_)], m, True)

class Grablichter(Station):
    masse = (.64, .40, .225); ziel = (0, 0, .132); abstand = .70; WERTE = {'licht': 1.}; dauer = 6.8      # abstand gilt für die Nahaufnahme; die Platte läuft links und rechts aus dem Bild
    def bau(s):
        s.regler, s.lampen, s.flam = [], [], []; gold = G_('grab_gold', s.gold); b = Bau('grabplatte'); platte(b, BP, TP, TS, .006, granit(), (0, 0, 0), .0045); s.an(glaetten(b.fertig(), 40)); s.schnee()
        for i, x in enumerate((-AX, AX)): s.licht_(i, x, gold)
        s.mov = [o for o, _ in s.lampen]; s.vals = [(q, 'default_value') for q in s.regler] + [(l, 'energy') for _, l in s.lampen]; s.zeit(0., None)
    @staticmethod
    def gold(nt, b):
        L = nt.links; k = K(nt); o = _map(nt, (1, 1, 1)); g = _rau(nt, o, 90, 5, .3, .7); b.inputs['Metallic'].default_value = 1.; L.new(k.mix(g, '#e2b765', '#c99a48'), b.inputs['Base Color']); L.new(k.glatt(g, 0., 1., .20, .36), b.inputs['Roughness']); L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 12)), 260, 3, .3, .7), .10, .0004), b.inputs['Normal'])
    def schnee(s):
        """dünne Schneedecke: hinten und an den Rändern liegend, um die warmen Lichter herum abgetaut"""
        nx, ny = 257, 161; x, y = np.meshgrid(np.linspace(-BP / 2 + .004, BP / 2 - .004, nx), np.linspace(-TP / 2 + .004, TP / 2 - .004, ny)); r = np.random.default_rng(11); n = lambda q: (lambda a: a / a.std())(gaussian_filter(r.normal(size=(ny, nx)), q)); N1, N2, N3 = n(16), n(6), n(2.2); d = np.minimum(np.hypot((x + AX) * 1.0, y * 1.05), np.hypot((x - AX) * 1.0, y * 1.05))
        frei = np.clip((d - .050) / .055, 0, 1); hin = np.clip((y + .015) / .11, 0, 1); seit = np.clip((np.abs(x) - .11) / .14, 0, 1) * np.clip((y + .15) / .10, 0, 1); rand = np.minimum(np.minimum(BP / 2 - np.abs(x), TP / 2 - np.abs(y)) / .022, 1.); gr = .95 * np.maximum(hin, seit * .85); q = np.where(gr > .16, 1., np.clip(gr / .16, 0, 1)) * .30 - .30 + (gr - .42 + .17 * N1 + .15 * N2 + .05 * N3) * np.sqrt(np.clip(rand, 0, 1)); h = .0150 * np.clip(q, -.1, 1.15) * frei ** .8 + (.0006 * N3 + .0013 * N2) * np.clip(q * 4, 0, 1) * np.clip(frei * 3, 0, 1) - .0006 * (1 - np.clip(rand, 0, 1)); h = np.maximum(np.minimum(h, .020), .0024 * np.clip(q * 5, 0, 1) * np.clip(frei * 2, 0, 1) - .0006)
        V = np.stack([x, y, TS + h], 2).reshape(-1, 3); F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1) if max(h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]) > 0]; b = Bau('grabschnee'); b.add(V, F, grabschnee(), True); o = s.an(b.fertig()); return o
    def licht_(s, i, x, gold):
        e = s.an(empty(f'grablicht{i}', (x, 0, TS))); e.rotation_euler = (0, 0, .13 if i == 0 else math.pi - .13)
        # Becher: außen senkrecht gerillt, Fuß und Rand glatt
        n, rip = 384, 32; R_, H = RB, HBE; prof = [(.0, .0008), (.020, .0008), (.0275, .0010), (.0296, .0024), (.0300, .0045), (.0292, .0072), (.0296, .0100), (.0310, .0130), (.0320, .0170)] + [(.0320 + .0016 * (q / 12), .0170 + (.0960 - .0170) * q / 12) for q in range(1, 13)] + [(.0334, .0990), (.0336, .1020), (.0336, H), (.0318, H), (.0318, .1000)]; V = []; a = np.arange(n) / n * TAU
        for r, z in prof: k_ = float(np.clip((z - .0125) / .008, 0, 1) * np.clip((.0985 - z) / .006, 0, 1)); rr_ = r + .00095 * k_ * (np.abs(np.cos(a * rip / 2)) ** .8 * 1.6 - 1.0); V.append(np.stack([rr_ * np.cos(a), rr_ * np.sin(a), np.full(n, z)], 1))
        b = Bau(f'becher{i}'); b.add(np.concatenate(V), [(j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q) for j in range(len(prof) - 1) for q in range(n)], s.glut(i), True); o = parent(b.fertig(), e); o.visible_shadow = False
        # Deckel aus Goldblech: Rollrand, Lochband, Schulter mit zweiter Lochreihe, Haube mit Knauf
        b = Bau(f'deckel{i}'); z0 = H - .0045; b.dreh([(.0340, z0 + .0012), (.0344, z0), (.0360, z0 - .0003), (.0368, z0 + .0008), (.0368, z0 + .0022), (.0358, z0 + .0032), (.0352, z0 + .0036)], (0, 0, 0), gold, 128); zb = z0 + .0036
        lochring(b, .0352, zb, .0352, zb + .0136, 16, .0040, gold); b.dreh([(.0352, zb + .0136), (.0357, zb + .0142), (.0360, zb + .0151), (.0357, zb + .0160), (.0346, zb + .0166)], (0, 0, 0), gold, 128); lochring(b, .0346, zb + .0166, .0225, zb + .0262, 12, .0029, gold)
        b.dreh([(.0225, zb + .0262), (.0218, zb + .0270), (.0214, zb + .0284), (.0206, zb + .0296), (.0150, zb + .0330), (.0085, zb + .0350), (.0050, zb + .0358), (.0042, zb + .0368), (.0042, zb + .0378), (.0056, zb + .0388), (.0064, zb + .0402), (.0060, zb + .0418), (.0044, zb + .0430), (.0018, zb + .0436), (0, zb + .0437)], (0, 0, 0), gold, 96); parent(glaetten(b.fertig(), 50), e)
        # warm leuchtendes Inneres hinter den Löchern
        b = Bau(f'innen{i}'); b.dreh([(.0325, zb - .002), (.0325, zb + .0135), (.0320, zb + .0150), (.0205, zb + .0246), (0, zb + .0250)], (0, 0, 0), s.innen(i), 64); q = parent(b.fertig(), e); q.visible_shadow = q.visible_diffuse = False
        o, l = s.lampe('POINT', (x, 0, TS + ZF), (x, 0, 0), .30, (1., .13, .035), .010); o.visible_camera = o.visible_glossy = False; s.lampen.append((o, l)); s.watt = .30 * s.licht * s.gross ** 2; s.ax = getattr(s, 'ax', []) + [x]
    def innen(s, i):
        m = bpy.data.materials.new(f'grab_innen{i}'); nt, b = nodes(m); k = K(nt); w = k.wert('hell', 1.); s.regler.append(w); s.flam.append([w]); P = k.xyz(k.koord('Object')); b.inputs['Base Color'].default_value = (.02, .008, .003, 1); b.inputs['Roughness'].default_value = .8; b.inputs['Emission Color'].default_value = (1., .30, .035, 1); nt.links.new(k.m('MULTIPLY', w, k.glatt(P[2], .105, .138, 1.7, .45)), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'; return m
    def glut(s, i):
        """durchscheinendes rotes Glas: wie nah der gebrochene Blickstrahl an der Flamme vorbeigeht, bestimmt das Leuchten"""
        m = bpy.data.materials.new(f'grab_glas{i}'); nt, b = nodes(m); k = K(nt); L = nt.links; fx, fz, hell, hoch = k.wert('fx'), k.wert('fz', ZF), k.wert('hell', 1.), k.wert('hoch', 1.); s.regler += [fx, fz, hell, hoch]; s.flam.append([fx, fz, hell, hoch])
        def lokal(v): t = nt.nodes.new('ShaderNodeVectorTransform'); t.vector_type = 'NORMAL'; t.convert_from = 'WORLD'; t.convert_to = 'OBJECT'; L.new(v, t.inputs[0]); return t.outputs[0]
        P = k.koord('Object'); I = k.v('NORMALIZE', lokal(k.geo('Incoming'))); N_ = lokal(k.geo('Normal')); D_ = k.v('NORMALIZE', k.v('ADD', I, k.v('SCALE', N_, .34))); w = k.v('SUBTRACT', k.vek(fx, 0., fz), P); r = k.v('SUBTRACT', w, k.v('SCALE', D_, k.v('DOT_PRODUCT', w, D_, zahl=True))); q = k.xyz(r); quer = k.m('SQRT', k.m('ADD', k.m('MULTIPLY', q[0], q[0]), k.m('MULTIPLY', q[1], q[1]))); h = k.m('MULTIPLY', q[2], -1.); z = k.xyz(P)[2]
        gauss = lambda a: k.m('EXPONENT', k.m('MULTIPLY', a, -1.)); quad = lambda a: k.m('MULTIPLY', a, a)
        oben = k.m('GREATER_THAN', h, 0.); hs = k.m('DIVIDE', h, k.m('ADD', k.m('MULTIPLY', oben, k.m('MULTIPLY', hoch, .0205)), k.m('MULTIPLY', k.m('SUBTRACT', 1., oben), .0085))); br = k.glatt(h, -.004, .026, .0060, .0022)
        kern = gauss(k.m('ADD', k.m('POWER', k.m('ABSOLUTE', hs), 2.6), quad(k.m('DIVIDE', quer, br)))); hof = gauss(k.m('ADD', quad(k.m('DIVIDE', quer, .0125)), quad(k.m('DIVIDE', h, k.m('MULTIPLY', hoch, .0270))))); weit = gauss(k.m('ADD', quad(k.m('DIVIDE', quer, .040)), quad(k.m('DIVIDE', h, .046))))
        wachs = k.glatt(z, .0230, .0275, .42, 1.); stein = _rau(nt, _map(nt, (1, 1, 1)), 70, 4, .3, .7, .90, 1.08)       # unten steht das Wachs, dort gedämpft
        far = k.v('ADD', k.v('ADD', k.v('SCALE', k.vek(1., .60, .13), k.m('MULTIPLY', kern, 5.0)), k.v('SCALE', k.vek(1., .13, .010), k.m('MULTIPLY', hof, .85))), k.v('SCALE', k.vek(1., .006, .010), k.m('ADD', k.m('MULTIPLY', weit, .27), .022)))
        L.new(k.v('SCALE', far, k.m('MULTIPLY', k.m('MULTIPLY', hell, wachs), stein)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; b.inputs['Base Color'].default_value = srgb('#7a0a10'); b.inputs['Roughness'].default_value = .16; b.inputs['Specular IOR Level'].default_value = .6; b.inputs['Coat Weight'].default_value = .6; b.inputs['Coat Roughness'].default_value = .05; m.cycles.emission_sampling = 'NONE'; return m
    def zeit(s, t, cam):
        """zwei Flammen, jede in ihrem eigenen, langsamen Takt"""
        for i in range(2):
            p = 1.7 + 4.1 * i; f = 1. + .07 * i; S_ = lambda w, a: math.sin(w * f * t + a * p + a)
            neig = .0017 * (S_(1.31, 1.) + .7 * S_(2.17, 2.3) + .35 * S_(4.6, .7)); hoch = 1. + .110 * S_(1.03, 3.1) + .075 * S_(2.63, 1.9) + .022 * S_(6.1, .4); hell = 1. + .085 * S_(1.57, 2.2) + .055 * S_(3.11, .9) + .022 * S_(7.3, 1.4); licht = s.w['licht'] if hasattr(s, 'w') else 1.
            q = -1. if i else 1.; g = s.flam[2 * i]; g[0].default_value, g[1].default_value, g[2].default_value, g[3].default_value = q * neig, ZF + .0014 * (hoch - 1) * 8, hell * licht, hoch; s.flam[2 * i + 1][0].default_value = hell * licht
            o, l = s.lampen[i]; o.location = (s.ax[i] + neig * 1.5, 0, TS + ZF + .010 * (hoch - 1)); l.energy = s.watt * hell * licht
    def stell(s, licht): pass
    def probe(s, t): return {'licht': 1.}
