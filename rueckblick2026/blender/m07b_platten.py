"""Backt die beiden unscharfen Hintergrundbilder für m07b_kerzen (einmalig, nicht Teil des Aufbaus): m07b_fern.exr (abendliche Berliner Straße) und m07b_leute.exr (Baumstamm und Beine
stehender Menschen, freigestellt). Echte Maße in m wie in m07b_kerzen: Öffnung bei Y = 0, Kamera bei KAM. Die Unschärfe kommt aus einer echten Blende (30 mm, scharf auf 1,05 m), das Bild liegt genau
auf der Ebene Y = YF bzw. YL, dadurch stimmt die Perspektive mit dem Vordergrund überein.   Aufruf: python m07b_platten.py fern|leute|beide <Bildpunkte> <Strahlen> [Ordner]"""
from rb import *
from netzbau import *
import figuren as fg
KAM = (.0, -.42, .31); SM = .6                         # SM = Maßstab der Szene im Fach (Einheiten je m)
YF, YL = 1.955, 1.885; BREIT = W / SM                  # Ebenen der beiden Bilder, beide BREIT × BREIT, Unterkante z = 0
def kamera_fuer(Y, oeffnung=.030):
    d = Y - KAM[1]; c = camera(36 * d / BREIT); k = c.data; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 36; k.shift_x = 0.; k.shift_y = (BREIT / 2 - KAM[2]) / BREIT
    c.location = KAM; c.rotation_euler = (math.pi / 2, 0, 0); k.dof.use_dof = True; k.dof.focus_distance = 1.05; k.dof.aperture_fstop = k.lens * 1e-3 / oeffnung; k.clip_start = .2; return c
def himmel_welt():
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], s.inputs[0])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; S = [(0, '#a8643c'), (.035, '#b27c62'), (.075, '#7d7c98'), (.15, '#43629c'), (.32, '#1f3d78'), (1, '#0b1a40')]
    while len(e) < len(S): e.new(.5)
    for i, (p, f) in enumerate(S): e[i].position = p; e[i].color = srgb(f)
    L.new(s.outputs[2], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .75
def punktlicht(ort, watt, farbe='#ff9a45', r=.03):
    l = bpy.data.lights.new('l', 'POINT'); l.energy = watt; l.color = srgb(farbe)[:3]; l.shadow_soft_size = r; o = link(bpy.data.objects.new('l', l)); o.location = ort
def pflaster():
    m = bpy.data.materials.new('pflaster'); nt, b = nodes(m); L, N = nt.links, nt.nodes; o = _map(nt, (1, 1, 1)); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 7.5; v.inputs['Randomness'].default_value = .45; L.new(o, v.inputs['Vector'])
    h = N.new('ShaderNodeRGBToBW'); L.new(v.outputs['Color'], h.inputs[0]); L.new(_misch(nt, h.outputs[0], '#2c2d31', '#5b5a59'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; L.new(_bump(nt, v.outputs['Distance'], 1., -.05, _bump(nt, _rau(nt, o, 30, 3), .3, .01)), b.inputs['Normal']); return m
def fern():
    rng = np.random.default_rng(11); n = Netz('strasse'); pf = pflaster(); st = M('stein', '#6a6660', .8)
    n.flach([(-40, 1.9, -.10), (40, 1.9, -.10), (40, 160, -.10), (-40, 160, -.10)], pf)
    wand = [M(f'wand{i}', c, .9) for i, c in enumerate(('#9a8a72', '#8d8f8c', '#a59a86', '#7d6a5c'))]; dunkel = M('dunkel', '#20242c', .3); dach = M('dach', '#3a2c28', .8)
    warm = [leucht(f'warm{i}', c, s) for i, (c, s) in enumerate((('#ff9638', 2.4), ('#ffab58', 1.8), ('#ff822c', 1.5), ('#ffc88c', 2.2)))]
    matt = leucht('matt', '#ff9a48', .55)
    for seite, X in ((-1, -7.2), (1, 7.6)):
        n.box((3., 150, .13), (seite * (abs(X) - 1.2), 80, -.04), st); y = 9.
        while y < 95:
            L = 11 + 6 * rng.random(); h = 16 + 5 * rng.random(); w = wand[int(rng.random() * 4)]; n.box((8, L, h), (X + seite * 4, y + L / 2, h / 2), w); n.box((7, L, 2.5), (X + seite * 4.2, y + L / 2, h + 1.2), dach); a = L / round(L / 2.3); vx = X - seite * .03
            for i in range(round(L / a)):
                u = y + a * (i + .5)
                for j in range(5):
                    z = 1.7 + j * 3.4 + (0 if j else .1); an = rng.random() < (.62 if j == 0 else .42); f = (warm[int(rng.random() * 4)] if y < 48 else matt) if an else dunkel; n.box((.06, 1.15 if j else 1.6, 1.9 if j else 2.3), (vx, u, z + .3), f); n.box((.16, 1.5, .12), (vx, u, z + 1.45), st)
            y += L + (0 if rng.random() < .75 else 1.)
    [n.box((2.6 + 1.7 * rng.random(), 3, 3. + 2.4 * rng.random()), (x, 125 + 4 * rng.random(), 1.4), leucht(f'ferne{i % 3}', ('#37415f', '#454a63', '#2f3a58')[i % 3], .16)) for i, x in enumerate(np.arange(-16, 17, 2.9))]; n.fertig()
    laub = laubmat('laub', '#1f3018', '#3d5226', .3); T = [baum_netz(s, 9.8, 5.6, 3400, .28, laub, M('rinde', '#2e261f', .9)) for s in (3, 8)]
    for i, (x, y) in enumerate([(-5.5, 17), (5.6, 14.5), (-5.6, 27), (5.7, 25), (-5.8, 38), (5.8, 41)]): kopie(T[i % 2], (x, y, -.1), i * 1.7, .9 + .12 * (i % 3))
    p = Netz('punkte'); hell = leucht('punkt', '#ffb050', 80.); hellw = leucht('punktw', '#ffa848', 34.); hell2 = leucht('punkt2', '#ffd9a8', 70.); lat = [(-3.9, 23, 3.7), (4.4, 21, 3.8), (-4.0, 34, 3.8), (4.4, 33, 3.8), (-4.0, 47, 3.8), (4.4, 45, 3.8), (-4.0, 63, 3.8), (4.4, 62, 3.8), (-3.9, 84, 3.8), (4.3, 82, 3.8), (-1.2, 118, 2.6)]
    for x, y, z in lat: p.dreh([(0, -.09), (.08, -.05), (.10, 0), (.08, .05), (0, .09)], (x, y, z), hell if y < 40 else hellw, 10); punktlicht((x, y, z - .15), 60, '#ffae5a', .1); n2 = None
    for i in range(16): t = i / 15; p.dreh([(0, -.03), (.03, 0), (0, .03)], (-6.95 + .15 * math.sin(i * 2.), 26.5 + 9 * t, 2.65 - .55 * math.sin(math.pi * ((t * 3) % 1))), hell2, 6)
    p.fertig()
    for x, y in ((-6.0, 28), (-5.9, 34), (6.4, 30)): punktlicht((x, y, 1.6), 55, '#ffa552', .3)
def leute():
    rng = np.random.default_rng(4); fg._mat(); nt = bpy.data.materials['figur'].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); a = next(n for n in nt.nodes if n.type == 'VERTEX_COLOR'); nt.links.new(_misch(nt, .70, _mal(nt, a.outputs[0], _r1(nt, .42)), '#1b2230'), b.inputs['Base Color'])
    for wer, l, x, y, rz, s in (('p1', 'steht', -1.04, 4.75, .22, .97), ('p4', 'steht2', -.60, 5.05, .06, 1.02), ('p6', 'arme', .60, 4.95, -.14, .97), ('p3', 'steht', -1.72, 5.5, .35, 1.), ('p8', 'steht2', 1.55, 5.3, -.30, 1.)): fg.mensch(wer, l, (x, y, -.10), rz, s)
    m = bpy.data.materials.new('borke'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, .22)); h = _rau(nt, o, 16, 6, .3, .7, verz=.8); L.new(_misch(nt, h, '#1c1713', '#4d443a'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; L.new(_bump(nt, h, 1., .05), b.inputs['Normal'])
    n = Netz('stamm'); K, S_ = 30, 60; V = []
    for j in range(K):
        z = -.1 + 4. * (j / (K - 1)) ** 1.4; r = .165 + .10 * math.exp(-(z + .1) / .13)
        for i in range(S_): t = TAU * i / S_; q = r * (1 + .05 * math.sin(7 * t + z * 1.5) + .035 * math.sin(13 * t - z * 2.3) + .06 * math.exp(-(z + .1) / .15) * math.sin(5 * t)); V.append((.62 + q * math.cos(t) + .02 * z, 2.42 + q * math.sin(t), z))
    n.add(V, [(j * S_ + i, j * S_ + (i + 1) % S_, (j + 1) * S_ + (i + 1) % S_, (j + 1) * S_ + i) for j in range(K - 1) for i in range(S_)], m, True); n.fertig()
    for x in (-3., 3.): area('kante', (x, 8.6, 3.0), (0, 5., .8), 1.8, 170, (.50, .66, 1.))
    bpy.context.scene.render.film_transparent = True; bpy.context.scene.cycles.use_adaptive_sampling = False
def _r1(nt, v): q = nt.nodes.new('ShaderNodeValue'); q.outputs[0].default_value = v; return q.outputs[0]
if __name__ == '__main__':
    was, px, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); aus = sys.argv[4] if len(sys.argv) > 4 else D; P = platz()
    for name in (('fern', 'leute') if was == 'beide' else (was,)):
        s = reset(px, px, spp); s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.cycles.sample_clamp_direct = 0.; s.cycles.sample_clamp_indirect = 3.; himmel_welt(); globals()[name](); kamera_fuer(YF) if name == 'fern' else kamera_fuer(YL, .019)
        for x, y, w in ((-.12, 1.0, 5.), (.16, 1.25, 5.), (-.35, 1.5, 4.), (.40, 1.55, 4.)): punktlicht((x, y, .16), w * (.55 if name == 'fern' else 6.), '#ff9640', .05)
        i = s.render.image_settings; i.file_format = 'OPEN_EXR'; i.color_depth = '16'; i.color_mode = 'RGBA'; i.exr_codec = 'DWAA'; print('Bild', name, round(render(f'{aus}/m07b_{name}.exr'), 1), 's', flush=True)
        r = bpy.data.images.load(f'{aus}/m07b_{name}.exr'); a = np.array(r.pixels[:], np.float32).reshape(px, px, 4)
        if name == 'leute':                             # Rand ist nicht entrauscht: leicht glätten und zurückschreiben
            a = np.stack([gaussian_filter(a[..., c], px / 420.) for c in range(4)], -1); e = bpy.data.images.new('g', px, px, alpha=True, float_buffer=True); e.alpha_mode = 'PREMUL'; e.pixels.foreach_set(a.ravel()); e.save_render(f'{aus}/m07b_{name}.exr', scene=s)
        a = a[::-1]; q = a[..., :3] / (1 + a[..., :3] * .6) * 1.25; Image.fromarray((np.clip(q, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f'/tmp/claude-0/s/292135342584/scratchpad/rb/t_m07b/platte_{name}.png')
