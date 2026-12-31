# Grundlage für den Jahresrückblick 2026: zwölf Fächer, in jedem eine bewegte Miniatur.
# Fach in eigenen Koordinaten: x −0,5 … 0,5 (Breite W = 1), y 0 (offene Vorderseite) … T = 1,2 (Rückwand), z 0 (Boden) … H = 1,25 (Decke). Kamera kommt von −y.
import importlib, fcntl
from netzbau import *
from kzlib import *
W, H, T = 1.0, 1.25, 1.2
MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']
MODULE = ['m01_januar', 'm02_februar', 'm03_maerz', 'm04_april', 'm05_mai', 'm06_juni', 'm07_juli', 'm08_august', 'm09_september', 'm10_oktober', 'm11_november', 'm12_dezember', 'm01b_berlin', 'm02b_zapfsaeule', 'm07b_kerzen', 'm10b_laden']   # 13 bis 16: zweite Szenen für das ganze Video, stehen nicht in der Wand

class Mini:
    """Eine Miniatur. Alles hängt an wurzel (nur wurzel wird vom Stil verschoben, gedreht, skaliert); nichts darf von Weltkoordinaten abhängen."""
    def __init__(s, nr):
        s.nr = nr; s.name = (MONATE + ['Januar', 'Februar', 'Juli', 'Oktober'])[nr - 1]; s.wurzel = empty(f'm{nr:02d}'); s.mov = []; s.vals = []; s._lampen = []; s._glut = []; s.hell = 1.
        s.kam = {'nah': lambda t: ((0, -.30, .66), (0, .75, .54), 43.5), 'innen': lambda t: ((0, -.05, .62), (0, .9, .52), 43.5)}
        s.bewegung = lambda t: None
    def an(s, *obs, bewegt=False, eltern=None):
        """Objekte (oder Listen) an die Wurzel hängen; bewegt=True: Ort/Drehung/Größe ändern sich in bewegung(t)"""
        for o in obs:
            if isinstance(o, (list, tuple)): s.an(*o, bewegt=bewegt, eltern=eltern); continue
            if o.parent is None: o.parent = eltern or s.wurzel
            if bewegt: s.mov.append(o)
        return obs[0] if len(obs) == 1 else obs
    def lampe(s, ort, ziel, groesse, watt, farbe='#ffffff', groesse_y=None, art='AREA', kegel=60., weich=.5, sichtbar=False):
        """Licht im Fach: AREA, POINT oder SPOT (keine Sonne, sie schiene in alle Fächer). üblich sind 8 bis 80"""
        l = bpy.data.lights.new(f'm{s.nr:02d}_licht', art); l.energy = watt; l.color = srgb(farbe)[:3]
        if art == 'AREA':
            l.size = groesse
            if groesse_y: l.shape = 'RECTANGLE'; l.size_y = groesse_y
        else: l.shadow_soft_size = groesse
        if art == 'SPOT': l.spot_size = math.radians(kegel); l.spot_blend = weich
        o = link(bpy.data.objects.new(l.name, l)); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); o.parent = s.wurzel; o.visible_camera = sichtbar
        s._lampen.append([l, watt]); s.vals.append((l, 'energy')); return o
    def glut(s, m, faktor=None):
        """Leuchtstoff anmelden, damit licht(k) ihn mitdimmt: Material von emis()/leucht() oder ein Principled mit Emission. Gibt das Material zurück."""
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION': k = n.inputs['Strength']
            elif n.type == 'BSDF_PRINCIPLED' and (n.inputs['Emission Strength'].default_value > 0): k = n.inputs['Emission Strength']
            else: continue
            if not k.is_linked and all(k != g[0] for g in s._glut): s._glut.append([k, k.default_value]); s.vals.append((k, 'default_value'))
        return m
    def glut_setzen(s, m, wert):
        """Grundhelligkeit eines angemeldeten Leuchtstoffs ändern (z. B. Blinklicht in bewegung(t)); danach gilt weiter licht(k)"""
        for g in s._glut:
            if g[0].id_data == m.node_tree: g[1] = wert; g[0].default_value = wert * s.hell
    def lampe_setzen(s, o, wert):
        for g in s._lampen:
            if g[0] == o.data: g[1] = wert; g[0].energy = wert * s.hell
    def licht(s, k):
        """alles Licht im Fach auf k (0 aus … 1 an)"""
        s.hell = k
        for l, w in s._lampen: l.energy = w * k
        for g, w in s._glut: g.default_value = w * k
    def pose(s, t):
        """t = Sekunden seit dem Beginn des Monatssatzes; negativ und groß erlaubt (dann ruhige Dauerbewegung)"""
        s.bewegung(t)
    def zeigen(s, an):
        """ganzes Fach ein- oder ausblenden (spart Rechenzeit)"""
        def r(o): o.hide_render = not an; [r(c) for c in o.children]
        r(s.wurzel)

# ---------- Hülle ----------
def verlauf_mat(name, stufen, glut=.6, rau=.9, z0=0., z1=H):
    """senkrechter Farbverlauf [(0…1, '#farbe'), …] in Objektkoordinaten, leuchtet leicht selbst (glut)"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; tc = nt.nodes.new('ShaderNodeTexCoord'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], x.inputs[0])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = z0; r.inputs['From Max'].default_value = z1; L.new(x.outputs[2], r.inputs['Value'])
    c = nt.nodes.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'EASE'; e = c.color_ramp.elements
    while len(e) < len(stufen): e.new(.5)
    for i, (p, f) in enumerate(stufen): e[i].position = p; e[i].color = srgb(f)
    L.new(r.outputs[0], c.inputs[0]); L.new(c.outputs[0], b.inputs['Base Color']); L.new(c.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut; b.inputs['Roughness'].default_value = rau; b.inputs['Specular IOR Level'].default_value = .1
    return m
def huelle(mini, himmel, boden=None, rund=.22, z0=0.):
    """Innenhaut des Fachs: Seiten, Rückwand und Decke aus einem Stück mit runden hinteren Ecken (keine sichtbare Kante), Boden extra. himmel/boden = Material"""
    P = [(-W / 2, 0.)] + [(-W / 2 + rund - rund * math.cos(a), T - rund + rund * math.sin(a)) for a in np.linspace(0, math.pi / 2, 14)] + [(W / 2 - rund + rund * math.sin(a), T - rund + rund * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)] + [(W / 2, 0.)]
    n = len(P); V = [(x, y, z0) for x, y in P] + [(x, y, H) for x, y in P]; F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [tuple(range(n, 2 * n))]
    me = bpy.data.meshes.new('huelle'); me.from_pydata(V, [], F); me.materials.append(himmel); me.polygons.foreach_set('use_smooth', [True] * (n - 1) + [False]); me.update(); o = mini.an(link(bpy.data.objects.new('huelle', me)))
    if boden:
        me = bpy.data.meshes.new('boden'); me.from_pydata([(x, y, 0.) for x, y in P], [], [tuple(range(n))]); me.materials.append(boden); mini.an(link(bpy.data.objects.new('boden', me)))
    mini.glut(himmel); return o

# ---------- Wasser ----------
def wasser(mini, name, tief='#0b3440', flach='#1d6b73', rau=.08, welle=.35, massstab=9., z=.0, x0=-.5, x1=.5, y0=0., y1=T, tempo=.35, streck=(1., 1.6, 1.)):
    """bewegte Wasserfläche (Reliefwellen, keine Verschiebung). Gibt (Objekt, stell) zurück; in bewegung(t): stell(t)"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; N = nt.nodes; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = streck; L.new(tc.outputs['Object'], mp.inputs[0]); S = []
    def rausch(sc, det):
        n = N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = .55; L.new(mp.outputs[0], n.inputs['Vector']); S.append(n.inputs['W']); return n
    a = rausch(massstab, 3); c = rausch(massstab * 4.3, 4); ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .32; L.new(c.outputs[0], ad.inputs[0]); L.new(a.outputs[0], ad.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = welle; bp.inputs['Distance'].default_value = .03; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = srgb(tief); r.color_ramp.elements[1].color = srgb(flach); L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rau; b.inputs['Specular IOR Level'].default_value = .5; b.inputs['IOR'].default_value = 1.33
    me = bpy.data.meshes.new(name); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = mini.an(link(bpy.data.objects.new(name, me)))
    for k in S: mini.vals.append((k, 'default_value'))
    def stell(t):
        S[0].default_value = t * tempo; S[1].default_value = t * tempo * 2.1 + 3.
    stell(0.); return o, stell

# ---------- Laden, Platzhalter ----------
def platzhalter(nr):
    m = Mini(nr); f = ['#29405f', '#8a4a26', '#5b8c93', '#0d0f16', '#c98b45', '#d8883c', '#2f6b3d', '#1c2742', '#6f87a8', '#3b2c4c', '#34405e', '#122036', '#20304a', '#5a6470', '#3b2f3a', '#26304a'][nr - 1]
    huelle(m, verlauf_mat(f'ph{nr}', [(0, f), (1, '#101318')], .5), M(f'ph{nr}b', f, .8)); o = m.an(box('ph', (.34, .34, .34), (0, .6, .19), M(f'ph{nr}w', '#d9d4c8', .5), .02), bewegt=True); m.lampe((0, .3, 1.15), (0, .6, .2), .4, 45., '#ffe2b8')
    m.bewegung = lambda t: setattr(o, 'rotation_euler', (0, 0, t * .3 + nr)); return m
def laden(nr, echt=None):
    """Miniatur nr; fehlt die Datei (oder MINIS=platz in der Umgebung), kommt ein Platzhalter"""
    if echt is None: echt = os.environ.get('MINIS', 'echt') == 'echt'
    if echt and os.path.exists(f'{D}/{MODULE[nr - 1]}.py'):
        try: return importlib.import_module(MODULE[nr - 1]).bau()
        except Exception as e: import traceback; print(f'!! {MODULE[nr - 1]}: {e!r}'); traceback.print_exc()
    return platzhalter(nr)

def sammeln(pose, minis, mov=(), vals=()):
    """hängt alles Bewegte an pose, damit run.py daraus Schlüsselbilder machen kann"""
    pose.mov = list(mov) + [o for m in minis for o in m.mov]; pose.vals = list(vals) + [v for m in minis for v in m.vals]; return pose

# ---------- Kamera ----------
def blick(cam, ort, ziel, hoch=(0, 0, 1), linse=None, fokus=None, roll=0.):
    """Kamera in Weltkoordinaten ausrichten; hoch = Richtung, die im Bild oben ist"""
    o = Vector(ort); z = (o - Vector(ziel)).normalized(); x = Vector(hoch).cross(z).normalized(); y = z.cross(x); q = Matrix((x, y, z)).transposed().to_quaternion() @ Euler((0, 0, roll)).to_quaternion()
    cam.location = o; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    if linse: cam.data.lens = linse
    if cam.data.dof.use_dof: cam.data.dof.focus_distance = (Vector(fokus if fokus is not None else ziel) - o).length
def kam_welt(mini, name, t):
    """(Ort, Ziel, hoch, Linse) einer Miniatur-Kamera in Weltkoordinaten (Senkrecht-Sensor 36 mm)"""
    p, z, l = mini.kam[name](t); X = mini.wurzel.matrix_world if mini.wurzel.parent else Matrix.LocRotScale(mini.wurzel.location, mini.wurzel.rotation_euler, mini.wurzel.scale); return X @ Vector(p), X @ Vector(z), (X.to_3x3() @ Vector((0, 0, 1))).normalized(), l
def passt(mini, name, t):
    """prüft, ob eine Kamera vor der Öffnung nur ins Fach schaut (Ecken des 9:16-Bilds an der Ebene y = 0)"""
    p, z, l = mini.kam[name](t); p, z = Vector(p), Vector(z)
    if p.y >= 0: return True, []
    v = (z - p).normalized(); r = v.cross(Vector((0, 0, 1))).normalized(); u = r.cross(v); h = 18. / l; b = h * 9 / 16; E = []
    for sx in (-1, 1):
        for sy in (-1, 1): d = v + r * b * sx + u * h * sy; k = -p.y / d.y; q = p + d * k; E.append((round(q.x, 3), round(q.z, 3)))
    return all(abs(x) <= W / 2 and 0 <= zz <= H for x, zz in E), E

# ---------- Rechenplätze: höchstens zwei Renderprozesse gleichzeitig ----------
def platz(n=2):
    """wartet auf einen freien Rechenplatz und hält ihn bis zum Prozessende"""
    os.makedirs('/tmp/claude-0/s/292135342584/scratchpad/rb/platz', exist_ok=True) if os.path.isdir('/tmp/claude-0/s/292135342584') else None
    if os.environ.get('FUNCTION_GPU') or os.environ.get('OHNE_PLATZ') or not os.path.isdir('/tmp/claude-0/s/292135342584/scratchpad/rb/platz'): return None
    t0 = time.time()
    while True:
        for i in range(n):
            f = open(f'/tmp/claude-0/s/292135342584/scratchpad/rb/platz/{i}', 'w')
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); print(f'Platz {i} nach {time.time() - t0:.0f} s', flush=True); return f
            except OSError: f.close()
        time.sleep(1.)
