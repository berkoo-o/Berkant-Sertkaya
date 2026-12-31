"""Oberflächen des Stadtkastens. Alle Muster hängen am Attribut 'ort' (Lage im heilen Haus, in m), deshalb wandert das Muster mit dem Bruchstück mit
und benachbarte Stücke haben keine sichtbare Fuge. Jede Funktion gibt ein Material zurück und legt es nur einmal an."""
from netzbau import *
import random, hashlib
D = os.path.dirname(os.path.abspath(__file__))

# ---------- Shader-Helfer ----------
def ort(nt, sc=(1, 1, 1), loc=(0, 0, 0)):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'ort'; mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = sc; mp.inputs['Location'].default_value = loc; nt.links.new(a.outputs['Vector'], mp.inputs[0]); return mp.outputs[0]
def xyz(nt, v): s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v, s.inputs[0]); return s.outputs
def rech(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def dunkler(c, f): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * f))) for v in hexrgb(c))
def setort(me, X=None):
    """Attribut 'ort' = Lage der Eckpunkte (nach Matrix X) im heilen Haus"""
    a = me.attributes.get('ort') or me.attributes.new('ort', 'FLOAT_VECTOR', 'POINT'); v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    if X is not None: X = np.array(X); v = v @ X[:3, :3].T + X[:3, 3]
    a.data.foreach_set('vector', v.astype(np.float32).ravel()); return me
def _wandvek(nt, o):
    """Koordinate für senkrechte Muster: (x + y, z), läuft um die Hausecke"""
    s = xyz(nt, o); co = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(rech(nt, 'ADD', s[0], s[1]), co.inputs[0]); nt.links.new(s[2], co.inputs[1]); return co.outputs[0], s
def _stein(nt, vek, versatz=.5, **k):
    q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = versatz
    for n, v in k.items(): q.inputs[n.replace('_', ' ')].default_value = srgb(v) if isinstance(v, str) else v
    nt.links.new(vek, q.inputs['Vector']); return q

# ---------- Wände ----------
def putz(c='#e6dcc8', schmutz=.5, korn=1.):
    """Außenputz: leichte Wolken, Regenspuren, Spritzwasserrand am Sockel, feines Korn"""
    def f(nt, b):
        L = nt.links; o = ort(nt); k = _misch(nt, _rau(nt, o, .55, 4, .35, .68), c, dunkler(c, .90)); k = _mal(nt, k, _rau(nt, ort(nt, (2.4, 2.4, .16)), 1., 5, .36, .74, 1.02, 1 - .22 * schmutz)); z = xyz(nt, o)[2]
        k = _misch(nt, rech(nt, 'MULTIPLY', _bereich(nt, z, .9, .02, 0, .75 * schmutz), _rau(nt, o, 2.2, 4, .25, .7, .5, 1.)), k, '#8d8069'); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .25
        L.new(_bump(nt, _rau(nt, o, 34, 5, .3, .7), .55 * korn, .010, _bump(nt, _rau(nt, o, 3.2, 3, .3, .7), .25 * korn, .03)), b.inputs['Normal'])
    return G_(f'putz{c}{schmutz}{korn}', f)
def klinker(c1='#a4523b', c2='#7f3a2b', fuge='#b9ad9b', lang=.25, hoch=.083, dick=.011):
    """Sichtmauerwerk im Läuferverband; einzelne Steine dunkler gebrannt"""
    def f(nt, b):
        L = nt.links; o = ort(nt); v, s = _wandvek(nt, o); q = _stein(nt, v, .5, Scale=1., Brick_Width=lang, Row_Height=hoch, Mortar_Size=dick, Mortar_Smooth=.2, Bias=-.1, Color1=c1, Color2=c2, Mortar=fuge)
        c = _mal(nt, q.outputs['Color'], _rau(nt, o, .7, 4, .3, .7, .84, 1.12)); c = _mal(nt, c, _rau(nt, ort(nt, (4.2, 4.2, 12.5)), 1., 2, .3, .7, .74, 1.2)); c = _mal(nt, c, _bereich(nt, s[2], .0, .7, .72, 1.)); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85
        L.new(_bump(nt, _rau(nt, o, 45, 3, .3, .7), .3, .006, _bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .9, .016)), b.inputs['Normal'])
    return G_(f'klinker{c1}{c2}{fuge}{lang}', f)
def beton(c='#b7b2a8', schal=True):
    """Sichtbeton mit Wolken, Poren und (schal) Schalungsfugen alle 1,25 m; auch für Naturstein-Gesimse (schal=False)"""
    def f(nt, b):
        L = nt.links; o = ort(nt); k = _misch(nt, _rau(nt, o, .8, 6, .3, .72), c, dunkler(c, .80)); k = _mal(nt, k, _rau(nt, ort(nt, (3, 3, .2)), 1., 4, .4, .75, 1.02, .84)); h = _rau(nt, o, 26, 4, .62, .70, 1., 0.)
        if schal:
            z = rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', rech(nt, 'FRACT', rech(nt, 'DIVIDE', xyz(nt, o)[2], 1.25)), .5)); k = _mal(nt, k, rech(nt, 'SUBTRACT', 1., rech(nt, 'MULTIPLY', _bereich(nt, z, .490, .497), .45)))
        L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .86; L.new(_bump(nt, h, .35, .008, _bump(nt, _rau(nt, o, 60, 3, .3, .7), .2, .004)), b.inputs['Normal'])
    return G_(f'beton{c}{schal}', f)
def quaderstein(c='#cdbf9f', fuge='#8f846c', lang=.9, hoch=.42):
    """Natursteinquader (Sandstein) mit schattigen Fugen, für Sockel und repräsentative Fassaden"""
    def f(nt, b):
        L = nt.links; o = ort(nt); v, s = _wandvek(nt, o); q = _stein(nt, v, .5, Scale=1., Brick_Width=lang, Row_Height=hoch, Mortar_Size=.014, Mortar_Smooth=.3, Color1=c, Color2=dunkler(c, .86), Mortar=fuge); k = _mal(nt, q.outputs['Color'], _rau(nt, o, .9, 5, .3, .7, .84, 1.08)); k = _mal(nt, k, _rau(nt, ort(nt, (3, 3, .25)), 1., 4, .4, .75, 1.02, .80)); L.new(_mal(nt, k, _bereich(nt, s[2], 0, .8, .76, 1.)), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .88; L.new(_bump(nt, _rau(nt, o, 28, 5, .3, .7), .5, .010, _bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .9, .03)), b.inputs['Normal'])
    return G_(f'quader{c}{lang}{hoch}', f)
def bruchbeton(c='#9d968a'):
    """Bruchfläche von Beton: grob, mit hellen Kieseln"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 16; L.new(o, v.inputs['Vector']); st = _bereich(nt, v.outputs['Distance'], .34, .22); hue = N.new('ShaderNodeRGBToBW'); L.new(v.outputs['Color'], hue.inputs[0])
        k = _misch(nt, _rau(nt, o, 3, 5, .3, .7), c, dunkler(c, .72)); k = _misch(nt, rech(nt, 'MULTIPLY', st, .75), k, _misch(nt, hue.outputs[0], '#7d7468', '#d8cfc0')); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; L.new(_bump(nt, st, .6, .03, _bump(nt, _rau(nt, o, 7, 6, .3, .7), 1., .08)), b.inputs['Normal'])
    return G_(f'bruchbeton{c}', f)
def bruchziegel(c1='#b05a3e', c2='#8c4430', fuge='#c9bda9'):
    """Bruchfläche einer Mauer: rohe Ziegel mit Mörtel, unregelmäßig"""
    def f(nt, b):
        L = nt.links; o = ort(nt); v, s = _wandvek(nt, o); q = _stein(nt, v, .5, Scale=1., Brick_Width=.30, Row_Height=.16, Mortar_Size=.018, Mortar_Smooth=.4, Color1=c1, Color2=c2, Mortar=fuge); c = _mal(nt, q.outputs['Color'], _rau(nt, o, 4, 5, .3, .7, .68, 1.2)); L.new(_misch(nt, _rau(nt, o, 1.6, 4, .52, .72, 0, .6), c, '#cdbfa9'), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .95; L.new(_bump(nt, _rau(nt, o, 9, 6, .3, .7), 1., .06, _bump(nt, q.outputs['Fac'], .5, .02)), b.inputs['Normal'])
    return G_(f'bruchziegel{c1}{c2}', f)
def kacheln(c='#dfe9ea', fuge='#9fb0b3', g=.15, rough=.18):
    """Wandkacheln (Küche, Waschraum), senkrechte Flächen"""
    def f(nt, b):
        L = nt.links; v, s = _wandvek(nt, ort(nt)); q = _stein(nt, v, 0, Scale=1., Brick_Width=g, Row_Height=g, Mortar_Size=.006, Color1=c, Color2=dunkler(c, .93), Mortar=fuge); L.new(q.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = .3; L.new(_bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .5, .006), b.inputs['Normal'])
    return G_(f'kacheln{c}{g}', f)

# ---------- Farbe, Holz, Böden ----------
def farbe(c, rough=.5, metal=0., coat=0., fleck=.10):
    """gestrichene oder lackierte Fläche mit leichter Unregelmäßigkeit (innen, Rahmen, Metall: metal=.7)"""
    def f(nt, b):
        L = nt.links; o = ort(nt); L.new(_misch(nt, _rau(nt, o, 1.3, 4, .3, .7), c, dunkler(c, 1 - fleck)), b.inputs['Base Color']); b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; L.new(_rau(nt, o, 5, 3, .3, .7, max(.03, rough - .08), min(1, rough + .08)), b.inputs['Roughness'])
    return G_(f'farbe{c}{rough}{metal}{coat}{fleck}', f)
def holz(hell='#b98a55', dunkel='#8a5f35', achse=0, rough=.5, coat=.1):
    """Holz mit Maserung entlang einer Achse (0 = x, 1 = y, 2 = z)"""
    def f(nt, b):
        L = nt.links; sc = [9, 9, 9]; sc[achse] = .7; n = _rau(nt, ort(nt, tuple(sc)), 1.5, 7, .32, .68, 0, 1, .6); L.new(_mal(nt, _misch(nt, n, dunkel, hell), _rau(nt, ort(nt), .8, 3, .3, .7, .86, 1.08)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; L.new(_bump(nt, n, .15, .006), b.inputs['Normal'])
    return G_(f'holz{hell}{dunkel}{achse}{rough}', f)
def platten(c='#bdb8ae', fuge='#8b867c', lang=.5, breit=.5, versatz=0., rough=.8, dick=.012, streu=.12):
    """Platten- oder Fliesenboden auf waagerechten Flächen (Gehweg, Fliesen, Linoleumfelder, Parkett)"""
    def f(nt, b):
        L = nt.links; o = ort(nt); q = _stein(nt, o, versatz, Scale=1., Brick_Width=lang, Row_Height=breit, Mortar_Size=dick, Mortar_Smooth=.2, Color1=c, Color2=dunkler(c, 1 - streu), Mortar=fuge); L.new(_mal(nt, _mal(nt, q.outputs['Color'], _rau(nt, o, .5, 5, .3, .7, .84, 1.08)), _rau(nt, o, 9, 4, .3, .7, .93, 1.05)), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = rough; L.new(_bump(nt, _rau(nt, o, 40, 4, .3, .7), .15, .004, _bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .7, .01)), b.inputs['Normal'])
    return G_(f'platten{c}{lang}{breit}{versatz}{rough}{streu}', f)
def asphalt(c='#4b4d50'):
    """Straße mit Korn, helleren Flecken und einzelnen feinen Rissen"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); k = _misch(nt, _rau(nt, o, .35, 5, .35, .7), c, dunkler(c, 1.28)); k = _mal(nt, k, _rau(nt, o, 30, 3, .3, .7, .82, 1.16)); v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .16; L.new(o, v.inputs['Vector'])
        r = rech(nt, 'MULTIPLY', _bereich(nt, v.outputs[0], .0045, .001), _rau(nt, o, .5, 3, .5, .6)); L.new(_mal(nt, k, rech(nt, 'SUBTRACT', 1., rech(nt, 'MULTIPLY', r, .55))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .88; L.new(_bump(nt, _rau(nt, o, 55, 3, .3, .7), .5, .010), b.inputs['Normal'])
    return G_(f'asphalt{c}', f)
def ziegelton(c='#a8482f', streu=.30, moos=.35):
    """Dachziegel: jeder Ziegel (eigene Insel) in leicht anderem Ton, etwas Moos und Ruß"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; g = N.new('ShaderNodeNewGeometry'); o = ort(nt); k = _misch(nt, g.outputs['Random Per Island'], dunkler(c, 1 + streu * .5), dunkler(c, 1 - streu)); k = _mal(nt, k, _rau(nt, o, .6, 4, .3, .7, .80, 1.1)); L.new(_misch(nt, _rau(nt, o, 2.6, 5, .58, .78, 0, moos), k, '#6b6a4a'), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .72; L.new(_bump(nt, _rau(nt, o, 30, 3, .3, .7), .25, .006), b.inputs['Normal'])
    return G_(f'ziegelton{c}{streu}{moos}', f)
def kies(c='#aaa598'):
    """Flachdach mit Kiesschüttung"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 11; L.new(o, v.inputs['Vector']); h = N.new('ShaderNodeRGBToBW'); L.new(v.outputs['Color'], h.inputs[0]); k = _misch(nt, h.outputs[0], dunkler(c, .62), dunkler(c, 1.16)); L.new(_mal(nt, k, _rau(nt, o, .5, 4, .3, .7, .82, 1.06)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; L.new(_bump(nt, v.outputs['Distance'], .8, -.03), b.inputs['Normal'])
    return G_(f'kies{c}', f)
def rasen(c1='#7d9a4a', c2='#5f7d38'):
    """Boden unter den Grashalmen"""
    def f(nt, b):
        L = nt.links; o = ort(nt); k = _misch(nt, _rau(nt, o, .30, 5, .35, .68), c1, c2); L.new(_mal(nt, k, _rau(nt, o, 7, 5, .3, .7, .72, 1.16)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1; L.new(_bump(nt, _rau(nt, o, 16, 5, .3, .7), .9, .05), b.inputs['Normal'])
    return G_(f'rasen{c1}', f)

# ---------- Glas, Licht, Bilder ----------
def glas(tint=(.90, .945, .94), st=.95, rough=.012, grund=.06):
    """Fensterglas ohne Brechung: durchsichtig, spiegelt nach Blickwinkel. Die Rückseite der Scheibe bekommt den Kehrwert der Brechzahl, sonst spiegelt sie ab 37° vollständig und schräg gesehene Fenster werden schwarz."""
    n = f'glas{tint}{st}{grund}'; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rough
    fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.65; ge = N.new('ShaderNodeNewGeometry'); L.new(rech(nt, 'MULTIPLY_ADD', ge.outputs['Backfacing'], 1 / 1.65 - 1.65, 1.65), fr.inputs[0]); k = rech(nt, 'MULTIPLY_ADD', fr.outputs[0], st, grund); mx = N.new('ShaderNodeMixShader'); L.new(k, mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); L.new(_bump(nt, _rau(nt, ort(nt), .9, 2, .2, .8), .06, .03), g.inputs['Normal']); return m
def licht(c='#ffd9a0', st=4.):
    """Leuchtfläche"""
    return leucht(f'licht{c}{st}', c, st)
def bildmat(name, im, rough=.45, coat=.15, glut=0.):
    """PIL-Bild als Material (UV 0–1), z. B. für Schilder; glut = Eigenleuchten"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(np.asarray(im.convert('RGB'), np.float32) / 255, name); t.extension = 'EXTEND'; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    if glut: nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut
    return m
def schriftbild(text, b, h, bg='#1f3a5f', fg='#ffffff', datei='font_IT800.ttf', gr=.62, px=220, rand=None):
    """Schild b × h m mit mittigem Text (Zeilen mit \\n); die Schrift wird so verkleinert, dass sie mit Rand hineinpasst"""
    W, H_ = round(b * px), round(h * px); im = Image.new('RGB', (W, H_), hexrgb(bg)); d = ImageDraw.Draw(im); Z = text.split('\n'); s = H_ / len(Z) * gr
    while True:
        f = ImageFont.truetype(f'{D}/{datei}', max(6, round(s))); w = max(d.textlength(z, font=f) for z in Z)
        if w <= W * .88 or s < 7: break
        s *= .96
    for i, z in enumerate(Z): d.text((W / 2, H_ * (i + .5) / len(Z)), z, font=f, fill=hexrgb(fg), anchor='mm')
    if rand: r = max(2, round(H_ * .035)); d.rectangle((r, r, W - r - 1, H_ - r - 1), outline=hexrgb(rand), width=r)
    return im
__all__ = [n for n in globals() if not n.startswith('__')]
