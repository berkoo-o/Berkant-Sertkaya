# Röntgen-Materialien: dunkel-additiv (leuchtende Kanten) oder hell-multiplikativ (Gepäckscanner)
from bahn_teile import *
KL = {'metall': ('#3fb4ff', (1.9, .75, .22)), 'dicht': ('#8fd8ff', (3.2, 1.9, .8)), 'organ': ('#ff8a2a', (.14, .62, 1.7)), 'kunst': ('#4be08a', (1.3, .28, .95)), 'glas': ('#9fe8ff', (.35, .16, .05)), 'erde': ('#2a4f7a', (.5, .25, .10)), 'hot': ('#ffb03a', (.05, .6, 1.9))}
def xmat(name, kl='metall', t=1., hell=False, st=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); ge = N.new('ShaderNodeNewGeometry'); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(ge.outputs['Normal'], d.inputs[0]); L.new(ge.outputs['Incoming'], d.inputs[1]); a = N.new('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L.new(d.outputs['Value'], a.inputs[0]); mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = .07; L.new(a.outputs[0], mx.inputs[0])
    q = N.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[0].default_value = t; L.new(mx.outputs[0], q.inputs[1]); col, ab = KL[kl]
    if hell:
        c = N.new('ShaderNodeCombineColor')
        for i in range(3): e = N.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = -ab[i] * .16; L.new(q.outputs[0], e.inputs[0]); x = N.new('ShaderNodeMath'); x.operation = 'EXPONENT'; L.new(e.outputs[0], x.inputs[0]); L.new(x.outputs[0], c.inputs[i])
        s = N.new('ShaderNodeBsdfTransparent'); L.new(c.outputs[0], s.inputs[0]); L.new(s.outputs[0], o.inputs[0]); return m
    # additiv: Kante hell, Fläche schwach; leichte Abdunklung dahinter
    p = N.new('ShaderNodeMath'); p.operation = 'POWER'; s1 = N.new('ShaderNodeMath'); s1.operation = 'SUBTRACT'; s1.inputs[0].default_value = 1.; L.new(a.outputs[0], s1.inputs[1]); L.new(s1.outputs[0], p.inputs[0]); p.inputs[1].default_value = 2.6; k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = 1.05 * t * st; k.inputs[2].default_value = .045 * t * st; L.new(p.outputs[0], k.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb(col); L.new(k.outputs[0], em.inputs[1]); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.90, .91, .93, 1); ad = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0]); return m
KLASSE = {'jetlack': 'metall', 'jet_dunkel': 'dicht', 'jet_radom': 'kunst', 'jet_schacht': 'glas', 'jet_duese': 'hot', 'jet_alu': 'dicht', 'jet_reifen': 'organ', 'jet_glas': 'glas', 'jet_weiss': 'dicht', 'jet_anzug': 'organ', 'landelicht': 'hot'}
def innenleben(J):
    """Triebwerke, Holme, Sitz, Radar, Tanks: nur im Röntgenbild sichtbar"""
    Z = 2.02; P = []; L = []; dm, om, hm, gm = [bpy.data.materials.new(n) for n in ('x_dicht', 'x_organ', 'x_hot', 'x_kunst')]
    def add(o): parent(o, J); P.append(o); return o
    for q in (-1, 1):
        for i in range(9): add(cyl('verdichter', .50 - .018 * i, .05, (q * .78, 3.6 + .22 * i, Z + .02), dm, (math.pi / 2, 0, 0), 28))
        add(cyl('welle', .07, 4.2, (q * .78, 5.2, Z + .02), hm, (math.pi / 2, 0, 0), 14)); add(cyl('brennkammer', .40, .9, (q * .78, 6.2, Z + .02), hm, (math.pi / 2, 0, 0), 28))
        for i in range(3): a = 1.6 + 1.5 * i; add(box('holm', (4.4 - .5 * i, .05, .20), (q * (3.9 - .2 * i), 1.6 + 1.25 * i + .4, Z + .30), dm, rot=(0, 0, q * (.42 - .2 * i))))
        for i in range(6): add(box('rippe', (.04, 3.4 - .42 * i, .16), (q * (2.4 + .72 * i), 2.4 + .38 * i, Z + .30), dm))
        add(loft('tank_innen', [sring(y, w, w, Z - .52, q * 3.05, 2.) for y, w in ((-.8, .1), (.2, .44), (1.8, .50), (3.6, .46), (4.6, .2))], gm))
    add(cyl('radar', .36, .05, (0, -8.05, Z - .10), dm, (math.pi / 2, 0, 0), 28)); add(box('elektronik', (.6, .9, .5), (0, -7.1, Z - .15), gm, .04)); add(loft('rumpftank', [sring(y, w, h, Z + .1, 0, 2.4) for y, w, h in ((-2.6, .5, .5), (-1.8, 1.3, 1.1), (1.6, 1.5, .9), (2.6, .6, .4))], gm))
    for y in np.linspace(-6.4, 6.8, 13): w = np.interp(y, (-7, -4, 0, 3, 6.2), (1.2, 1.6, 2.4, 2.5, 1.4)); h = np.interp(y, (-7, -4, 0, 3, 6.2), (1.2, 1.6, 1.5, 1.3, .8)); add(loft('spant', [sring(y - .03, w * .96, h * .96, Z + .05, 0, 2.3), sring(y + .03, w * .96, h * .96, Z + .05, 0, 2.3)], dm, cap=False))
    return P
def roentgen_alle(hell=False, zuordnung=None):
    Z_ = dict(KLASSE); Z_.update(zuordnung or {}); Z_.update({'x_dicht': 'dicht', 'x_organ': 'organ', 'x_hot': 'hot', 'x_kunst': 'kunst'}); X = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        for i, m in enumerate(o.data.materials):
            k = next((v for n, v in Z_.items() if m and m.name.startswith(n)), 'metall'); X.setdefault(k, xmat('X' + k, k, hell=hell)); o.data.materials[i] = X[k]
if __name__ == '__main__':
    import sys
    for hell in (False, True):
        s = reset(640, 460, 8); s.cycles.transparent_max_bounces = 90; s.cycles.use_denoising = False; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; world(color='#ffffff' if hell else '#04060c'); J = jet(); innenleben(J); roentgen_alle(hell); cam = camera(60); look(cam, (-13, -20, 12), (0, -.3, 1.6)); print(hell, round(render(f'x_{int(hell)}.png'), 1))
