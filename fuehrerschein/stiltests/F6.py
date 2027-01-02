"""Führerschein, Stil 5: Die Explosionsansicht. Der Führerschein zerlegt sich in schwebende Schichten, oben leuchtet die letzte Ziffer. 1 Einheit = 100 mm."""
from st_gem import *
from g_teile import Bau
def folie(name, im, rough=.25, coat=.6, glut=0.):
    """Druckfolie mit Durchsicht: Bild mit Deckkraft"""
    A = np.asarray(im, np.float32) / 255; bl = bpy.data.images.new(name, im.width, im.height, alpha=True); bl.pixels.foreach_set(A[::-1].reshape(-1)); bl.pack(); m = bpy.data.materials.new(name); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bl; t.interpolation = 'Cubic'; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    if glut: nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut
    return m
def rund(w, h, r, n=14): return [(cx * (w / 2 - r) + r * math.cos(a), cy * (h / 2 - r) + r * math.sin(a)) for cx, cy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in np.linspace(a0 * math.pi / 2, (a0 + 1) * math.pi / 2, n)]
def platte(name, m, rand, z, W=.856, H=.54, d=.010, r=.035):
    P = rund(W, H, r); n = len(P); V = [(x, y, 0) for x, y in P] + [(x, y, d) for x, y in P]; F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; uv = lambda q: (q[0] / W + .5, q[1] / H + .5); UV = [[uv(P[i]) for i in F[0]], [uv(P[i - n]) for i in F[1]]] + [[(0, 0)] * 4] * n
    o = meshob(name, V, F, UV, [1, 0] + [1] * n, [m, rand]); o.location.z = z; return o
def bild(f, px=22):
    k = px * 2; im = Image.new('RGBA', (round(85.6 * k), 54 * k), (255, 255, 255, 0)); a = type('A', (), {})(); a.k = k; a.d = ImageDraw.Draw(im); a.rect = lambda x, y, w, h, c, r=0: a.d.rounded_rectangle([x * k, y * k, (x + w) * k, (y + h) * k], r * k, fill=c); a.tx = lambda x, y, t, s, c, fi=MONO, an='ls': a.d.text((x * k, y * k), t, font=ImageFont.truetype(fi if '/' in fi else f'{D}/{fi}', round(s * k)), fill=c, anchor=an); a.im = im; f(a); return im
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.transparent_max_bounces = 20; s.cycles.max_bounces = 7; s.view_settings.exposure = .1; cam = camera(58, 5.6); world(color='#dfe4ea', strength=.35)
    def guil(a):
        a.rect(0, 0, 85.6, 54, (240, 196, 204, 255))
        for i in range(70): a.d.line([(x * a.k, (-8 + 1.0 * i + 3.0 * math.sin(x * .085 + i * .16) + 1.1 * math.sin(x * .27 - i * .11)) * a.k) for x in np.linspace(0, 85.6, 160)], fill=(206, 84, 118, 255) if i % 3 else (120, 96, 170, 255), width=round(.17 * a.k))
    def kopf(a): a.rect(0, 0, 85.6, 54, (255, 255, 255, 40)); a.rect(0, 0, 85.6, 11, (176, 46, 76, 255)); a.tx(5, 8, 'FÜHRERSCHEIN', 7, '#ffffff', IT8); a.tx(80.6, 7.9, 'MUSTER', 4.6, '#ffffff', IT6, 'rs')
    def foto(a): a.rect(0, 0, 85.6, 54, (255, 255, 255, 34)); a.rect(5, 15, 23, 31, (214, 220, 230, 255), 1.5); a.d.ellipse([(16.5 - 5.4) * a.k, (26 - 6.8) * a.k, (16.5 + 5.4) * a.k, (26 + 6.8) * a.k], fill='#7d8798'); a.d.pieslice([6.5 * a.k, 34.5 * a.k, 26.5 * a.k, 57.5 * a.k], 180, 360, fill='#7d8798')
    def daten(a):
        a.rect(0, 0, 85.6, 54, (255, 255, 255, 0)) if 0 else None
        for y, t in ((18.5, '1.  MUSTERMANN'), (25., '4b. 18.01.39'), (48.5, '12. 01.06  78  61')): a.tx(25, y, t, 5, '#16181d')
        a.tx(25, 38.5, 'B072RRE2I', 9.2, '#16181d'); a.ende = 25 + ImageFont.truetype(MONO, round(9.2 * a.k)).getlength('B072RRE2I') / a.k; build.x5 = a.ende
    ra = M('kante_k', '#f6eef0', .25, coat=.6); gl = glas_mat('kante_g', '#eaf4fb', .05, 1.)
    def oben(a): kopf(a); daten(a)
    for i, (f, z) in enumerate(((guil, 0), (foto, .36), (oben, .72))): platte(f'lage{i}', folie(f'f{i}', bild(f), .22), ra if i == 0 else gl, z, d=.014 if i == 0 else .006)
    X = lambda x: (x - 42.8) / 100; Y = lambda y: (27 - y) / 100; t = text3d('5', .17, M('ziffer', R, .28, coat=.8), .022, .005, IT8, 'CENTER'); t.rotation_euler = (.72, 0, -.40); t.location = (X(build.x5 + 3.0), Y(35.3), .90)
    ln = M('linie', '#9aa3ad', .5); b = Bau('fuehrung'); [b.zyl((q * .40, p * .242, .0), (q * .40, p * .242, .72), .0011, ln, 8) for q in (-1, 1) for p in (-1, 1)]; b.zyl((t.location.x, t.location.y, .73), (t.location.x, t.location.y, .875), .0014, M('linie_r', R, .5), 8); b.fertig()
    nt = None; m = bpy.data.materials.new('grund'); nt, bs = nodes(m); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Window'], sp.inputs[0]); cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = 0., srgb('#2f6d94'); e[1].position, e[1].color = 1., srgb('#2a5f86'); q = e.new(.52); q.color = srgb('#8cc0da'); nt.links.new(sp.outputs[1], cr.inputs[0]); nt.links.new(cr.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .9; boden(m, -.30, 30)
    area('sonne', (-1.9, -1.0, 3.2), (0, 0, .3), .5, 60, (1., .95, .88)); area('gegen', (1.9, 1.6, 1.6), (0, 0, .5), 1.0, 34, (.80, .90, 1.)); area('vorn', (.2, -3., 1.1), (0, 0, .5), 1.4, 14, (1, 1, 1))
    def pose(t_): look(cam, (-.95, -2.15, 2.55), (.0, .03, .42), .10, focus=(.1, -.1, .78))
    pose.mov = [cam]; pose.vals = []; return pose
