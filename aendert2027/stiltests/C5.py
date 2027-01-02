"""2027, Stil 5: Der Griff in die Tasche. Eine Hand zieht eine Geldrolle aus der Jeanstasche, auf dem Lederschild steht 2027. Maße in m."""
from hand_teile import *
from st_gem import *
def jeans_mat(name='jeans', hell=0.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; at = N.new('ShaderNodeTexCoord').outputs['Object']
    def welle(rot, sc, verz=0.): mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = rot; L.new(at, mp.inputs[0]); w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = sc; w.inputs['Distortion'].default_value = verz; w.inputs['Detail'].default_value = 2; w.inputs['Detail Scale'].default_value = 3; L.new(mp.outputs[0], w.inputs['Vector']); return w.outputs[0]
    def rausch(sc, det=4, dehn=(1, 1, 1)): mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = dehn; L.new(at, mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def mr(x, a, b_, c=0., d=1.): r = N.new('ShaderNodeMapRange'); L.new(x, r.inputs[0]); [setattr(r.inputs[i], 'default_value', v) for i, v in enumerate((a, b_, c, d), 1)]; return r.outputs[0]
    def mix(f, a, b_):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(f, x.inputs[0]); [L.new(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', srgb(v)) for i, v in ((6, a), (7, b_))]; return x.outputs[2]
    tw = welle((0, math.radians(38), 0), 330, 1.2); slub = rausch(900, 2, (1, 1, .06)); fl = rausch(26, 5); c = mix(mr(tw, .35, .75), '#1d3150', '#55749c'); c = mix(mr(slub, .55, .75, 0, .32), c, '#8fa9c6'); c = mix(mr(fl, .48, .74, 0, .45), c, '#7f9abb' if hell else '#6f8cb0'); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .88; b.inputs['Sheen Weight'].default_value = .35; b.inputs['Specular IOR Level'].default_value = .2
    b1 = N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .7; b1.inputs['Distance'].default_value = .0006; L.new(tw, b1.inputs['Height']); b2 = N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .004; L.new(rausch(38, 3), b2.inputs['Height']); L.new(b2.outputs[0], b1.inputs['Normal']); L.new(b1.outputs[0], b.inputs['Normal']); return m
def tuch(name, f, x0, x1, z0, z1, m, nx=160, nz=200, dicke=.0016, maske=None):
    """Stoffbahn: y = f(x, z)"""
    X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz)); Y = f(X, Z); V = np.stack([X, Y, Z], 2).reshape(-1, 3); F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1) if maske is None or maske(X[j, i], Z[j, i])]
    o = meshob(name, V.tolist(), F, [[(0, 0)] * 4] * len(F), [0] * len(F), [m], True); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = dicke; q.offset = 1; return o
def naht(P, f, m, l=.0034, luecke=.0016, r=.00048, heb=.0012):
    """Steppnaht entlang der Punkte (x, z) auf der Fläche y = f"""
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; b = Bau('naht'); s = 0
    while s + l < d[-1]: a, c = [np.array([np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])]) for u in (s, s + l)]; b.zyl((a[0], float(f(a[0], a[1])) - heb, a[1]), (c[0], float(f(c[0], c[1])) - heb, c[1]), r, m, 6); s += l + luecke
    b.fertig()
def geldrolle(L=.168, R_=RBO - .0004):
    W = 2 * math.pi * R_ * 1000; H = L * 1000; a = Art(W, H, '#e2a25f', 14)
    for i in range(90): a.line([(x, H * i / 90 + 1.3 * math.sin(x * .10 + i * .4)) for x in np.linspace(0, W, 90)], '#cf8a47' if i % 2 else '#efbd84', .28)
    for k in range(3):                                         # drei gleiche Felder rundum, damit vorn immer eine Zahl steht
        x = W * (k + .5) / 3; a.text(x, 27, '50', 24, '#7a3f14', IT8, 'ms'); a.text(x, 36, 'EURO', 6, '#7a3f14', IT8, 'ms'); a.rect(x - 17, 60, 34, 46, '#d1883f', 2); a.ell(x, 83, 12, 17, '#b56d2c'); a.ell(x, 83, 8, 12, '#e2a25f')
    a.rect(0, 0, W, 1.2, '#fff1dc'); m = print_mat('schein', a, .6, 0, .05, bscale=40); n = 72; V = [(R_ * math.sin(TAU * i / n), -R_ * math.cos(TAU * i / n), z) for z in (-L / 2, L / 2) for i in range(n + 1)]; F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; u = lambda i: (i / n + .5) % 1.0 if i < n else .5
    UV = [[((i / n + .5) % 1., 0), ((i / n + .5) % 1. + 1 / n, 0), ((i / n + .5) % 1. + 1 / n, 1), ((i / n + .5) % 1., 1)] for i in range(n)]; e = empty('rolle'); parent(meshob('rolle', V, F, UV, [0] * n, [m], True), e)
    V, F, I = [], [], []; N = 900; U = 15                       # aufgerollte Papierkante oben als echte Spirale mit Lücken
    for i in range(N + 1):
        q = i / N; r1 = .0052 + (R_ - .0062) * q; w = U * TAU * q; d = .00062; zt = L / 2 + .0012 * math.sin(w * .5 + 1) * (1 - q)
        for rr, z in ((r1 - d / 2, zt), (r1 + d / 2, zt), (r1 - d / 2, L / 2 - .03), (r1 + d / 2, L / 2 - .03)): V.append((rr * math.sin(w), -rr * math.cos(w), z))
        if i < N: k = 4 * i; F += [(k, k + 4, k + 5, k + 1), (k + 1, k + 5, k + 7, k + 3), (k + 2, k + 6, k + 4, k)]; I += [0, 0, 0]
    parent(meshob('spirale', V, F, [[(0, 0)] * 4] * len(F), I, [M('papier_h', '#f3dcb9', .8)], False), e); g = M('gummi', R, .45, coat=.2); bpy.ops.mesh.primitive_torus_add(major_radius=R_ + .0008, minor_radius=.0015, location=(0, 0, .043), major_segments=72); t = bpy.context.object; t.scale.z = 2.0; t.data.materials.append(g); parent(t, e); return e
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .1; cam = camera(50, 3.2); cam.data.clip_start = .01; world(color='#161b22', strength=.35); je = jeans_mat(); jh = je; fa = M('faden', '#c9832f', .6); ku = M('kupfer', '#b06a3c', .3, metal=1.)
    OB = -.050; hose = lambda x, z: .034 + .010 * (np.asarray(x) / .16) ** 2 * 1.2 + .0016 * np.sin(np.asarray(z) * 34 + np.asarray(x) * 22) + .0012 * np.sin(np.asarray(x) * 60 - np.asarray(z) * 18)
    beu = lambda x, z: np.exp(-(np.abs(np.asarray(x) - .0) / .040) ** 2.6) * (1 / (1 + np.exp(-(np.asarray(z) + .150) / .012))); ta = lambda x, z: hose(x, z) - .0022 - (.062 + .010 * np.clip((np.asarray(z) + .09) / .04, 0, 1)) * beu(x, z)
    tuch('hose', hose, -.19, .19, -.27, .118, je); zk = lambda x: OB + .004 * np.cos(np.clip(np.asarray(x) / .085, -1, 1) * math.pi / 2)
    hb = .084; form = lambda x, z: abs(x) < hb - .12 * max(0, -.175 - z) * 2.4 and z > -.222 + .30 * abs(x) * .45 and z < zk(x)
    tuch('tasche', ta, -.09, .09, -.235, OB + .006, jh, 200, 220, maske=form)
    rnd = [(-hb + .004, OB), (-hb + .004, -.175), (-hb + .017, -.200), (0, -.2175), (hb - .017, -.200), (hb - .004, -.175), (hb - .004, OB)]; inn = [(x * .935, max(z, -.2115) if x == 0 else z + (.0035 if z < -.19 else 0)) for x, z in rnd]; [naht(q, ta, fa) for q in (rnd, inn)]; [naht([(x, float(zk(x)) - d) for x in np.linspace(-hb + .003, hb - .003, 60)], ta, fa) for d in (.004, .013)]
    for x in (-hb + .007, hb - .007): n = cyl('niete', .0046, .003, (x, float(ta(x, OB - .008)) - .002, OB - .008), ku, (math.pi / 2, 0, 0), bevel=.001); cyl('nk', .0018, .002, (x, float(ta(x, OB - .008)) - .0042, OB - .008), ku, (math.pi / 2, 0, 0), bevel=.0006)
    bund = lambda x, z: hose(x, z) - .0035 - .001 * np.sin(np.asarray(x) * 40); tuch('bund', bund, -.19, .19, .104, .150, jh, 160, 40, .003); [naht([(x, z) for x in np.linspace(-.188, .188, 40)], bund, fa) for z in (.1075, .1465)]; tuch('hemd', lambda x, z: .052 + .03 * (np.asarray(x) / .2) ** 2 + .0035 * np.sin(np.asarray(x) * 55 + np.asarray(z) * 30) + .003 * np.sin(np.asarray(x) * 23 - np.asarray(z) * 48), -.24, .24, .125, .42, M('hemd', '#15181c', .95, bump=.3, bscale=900), 160, 90, .002); tuch('hinten', lambda x, z: 0 * np.asarray(x) + .09, -.4, .4, -.4, .5, M('hinten', '#2b3540', .9), 3, 3)
    a = Art(70, 40, '#8a5a34', 20); a.rect(1.5, 1.5, 67, 37, '#94623a', 2); a.text(35, 29.5, '2027', 24, '#2c180b', IT8, 'ms'); le = print_mat('leder', a, .62, .1, .25, bscale=60); ll = sheet('leder', 70, 40, 3, None, [le, M('lederk', '#6b4225', .7)], 1., 1.6); ll.scale = (.1 * 1.0,) * 3; ll.rotation_euler = (math.pi / 2, 0, 0); ll.location = (-.052, float(bund(-.052, .127)) - .0075, .127); naht([(-.085, .109), (-.019, .109), (-.019, .145), (-.085, .145), (-.085, .109)], lambda x, z: bund(x, z) - .0075 - .0032, fa)
    for x in (.055,): tuch('schlaufe', lambda x_, z: bund(x_, z) - .0045 - .002 * np.cos((np.asarray(z) - .127) * 60), x - .007, x + .007, .098, .156, je, 12, 40, .002)
    g = geldrolle(); H_ = hand(); gr = empty('griff'); parent(g, gr); parent(H_, gr); gr.location = (0, 0, .004); g.location.z = -.022
    area('haupt', (-.60, -.55, .62), (0, 0, 0), .22, 12, (1., .84, .64)); area('kante', (.75, -.25, .30), (0, 0, 0), .20, 12, (.45, .68, 1.)); area('fuell', (.1, -1.1, -.2), (0, 0, 0), .8, 1.1, (1, .95, .9))
    def pose(t): look(cam, (-.10, -.66, .135), (.008, 0, .030), .04, focus=(0, -.022, .0))
    pose.mov = [cam]; pose.vals = []; return pose
