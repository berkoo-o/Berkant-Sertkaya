# Natur der Nachtfahrt: Fichten, Birken, kahle Laubbäume, Büsche, Grasbüschel, Steine, Blätter und die Bodenkacheln (Wiese, Kies, Asphalt). Meter, z oben.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python zeichen3/blender/natur.py -- [bild=<ordner für Zwischenbilder>] [nur=atlas,kacheln,netze]
# Zweige, Halme und Steine werden mit echten Nadeln, Blättern und Kieseln gebaut und von oben fotografiert (Farbe mit weichen Schatten, bei den Kacheln auch die Neigung). Die Bäume bestehen aus gebogenen Karten mit diesen Bildern.
# Netze: COLOR_0 = (Umgebungsschatten, Biegsamkeit für den Wind, Zufallston, 1); Normalen zeigen aus der Krone heraus. Ausgabe: zeichen3/modelle/natur.glb (Netze und Atlas) und natur_boden.glb (Kacheln).
import bpy, math, os, sys, tempfile, time
import numpy as np
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OPT = dict(a.split('=', 1) for a in ARG if '=' in a); T0 = time.time(); PI = math.pi
HIER = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(os.path.dirname(HIER), 'modelle'); TMP = OPT.get('bild') or os.path.join(tempfile.gettempdir(), 'natur'); os.makedirs(TMP, exist_ok=True); os.makedirs(AUS, exist_ok=True); NUR = OPT.get('nur', 'atlas,kacheln,netze').split(',')
A_ = np.array; R = np.random.default_rng(11)
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mi(a, b, t): return a + (b - a) * t
def srgb(h): c = A_([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def sag(*a): print(f'[{time.time() - T0:5.1f} s]', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); SZ = bpy.context.scene
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ==================== Fotografieren: Dreiecke mit Farbe und Neigung von oben (Blick −z) ====================
class Haufen:                                                     # sammelt Dreiecke: P (n,3,3), Farbe (n,3) oder (n,3,3), Neigung (n,3) oder (n,3,3)
    def __init__(s): s.P, s.C, s.N = [], [], []
    def dazu(s, P, C, N=None):
        n = len(P); C = np.broadcast_to(C if np.ndim(C) == 3 else np.reshape(np.broadcast_to(C, (n, 3)), (n, 1, 3)), (n, 3, 3)); s.P.append(P); s.C.append(C)
        if N is None: N = norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); N = np.where(N[:, 2:] < 0, -N, N)
        s.N.append(np.broadcast_to(N if np.ndim(N) == 3 else N.reshape(n, 1, 3), (n, 3, 3)))
    def alles(s): return np.concatenate(s.P), np.concatenate(s.C), np.concatenate(s.N)
def netz(name, P, C=None, N=None, UV=None):
    n = len(P); me = bpy.data.meshes.new(name); me.vertices.add(n * 3); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.arange(n * 3, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32)); me.update()
    for k, w in (('farbe', C), ('neig', N)):
        if w is not None: a = me.color_attributes.new(k, 'FLOAT_COLOR', 'POINT'); w4 = np.concatenate([w.reshape(-1, 3), np.ones((n * 3, 1))], 1); a.data.foreach_set('color', w4.astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); SZ.collection.objects.link(o); return o
def stoff(attr, ao=0., weite=.05, boden=.35):
    m = bpy.data.materials.new('foto'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = attr; t.links.new(e.outputs[0], o.inputs[0])
    if ao: q = t.nodes.new('ShaderNodeAmbientOcclusion'); q.samples = 8; q.inputs['Distance'].default_value = weite; r = t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = boden; t.links.new(q.outputs['AO'], r.inputs[0]); x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; t.links.new(a.outputs[0], x.inputs[0]); t.links.new(r.outputs[0], x.inputs['Scale']); t.links.new(x.outputs[0], e.inputs[0])
    else: t.links.new(a.outputs[0], e.inputs[0])
    return m
SZ.render.engine = 'CYCLES'; SZ.cycles.device = 'CPU'; SZ.cycles.use_denoising = False; SZ.render.film_transparent = True; SZ.cycles.max_bounces = 0; SZ.render.threads_mode = 'FIXED'; SZ.render.threads = 8; SZ.cycles.filter_width = 1.
SZ.render.image_settings.file_format = 'OPEN_EXR'; SZ.render.image_settings.color_mode = 'RGBA'; SZ.render.image_settings.color_depth = '16'
def foto(H, x0, y0, bx, by, px, ao=.8, weite=.05, boden=.35, spp=24, neig=False):      # → Farbe (h, w, 4) linear, nicht vormultipliziert, Zeile 0 oben; dazu Neigung
    o = netz('foto', *H.alles()); cd = bpy.data.cameras.new('k'); cd.type = 'ORTHO'; cd.ortho_scale = max(bx, by); k = bpy.data.objects.new('k', cd); SZ.collection.objects.link(k); k.location = (x0 + bx / 2, y0 + by / 2, 10); cd.clip_end = 40; SZ.camera = k; w, h = px; SZ.render.resolution_x, SZ.render.resolution_y = w, h; SZ.render.resolution_percentage = 100; aus = []
    for i, m in enumerate([stoff('farbe', ao, weite, boden)] + ([stoff('neig')] if neig else [])):
        if i:
            a = o.data.color_attributes['neig'].data; q = np.empty(len(a) * 4, np.float32); a.foreach_get('color', q); q = q.reshape(-1, 4); q[:, :3] = q[:, :3] * .5 + .5; a.foreach_set('color', q.ravel())
        o.data.materials.clear(); o.data.materials.append(m); SZ.cycles.samples = spp; f = os.path.join(TMP, 'foto.exr'); SZ.render.filepath = f; bpy.ops.render.render(write_still=True); b = bpy.data.images.load(f, check_existing=False); b.colorspace_settings.name = 'Non-Color' if i else b.colorspace_settings.name; d = np.empty(w * h * 4, np.float32); b.pixels.foreach_get(d); bpy.data.images.remove(b); d = d.reshape(h, w, 4)[::-1].copy(); d[..., :3] /= np.maximum(d[..., 3:], 1e-4); aus.append(d)
    bpy.data.objects.remove(o); bpy.data.objects.remove(k); return aus if neig else aus[0]
def auffuellen(b):                                                # Farbe in die durchsichtigen Stellen ziehen, damit beim Verkleinern keine dunklen Ränder entstehen
    st = [np.concatenate([b[..., :3] * b[..., 3:], b[..., 3:]], 2)]
    while min(st[-1].shape[:2]) > 1: q = st[-1]; q = q[:q.shape[0] // 2 * 2, :q.shape[1] // 2 * 2]; st.append((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4)
    v = st[-1][..., :3] / np.maximum(st[-1][..., 3:], 1e-4)
    for q in st[-2::-1]: g = np.repeat(np.repeat(v, 2, 0), 2, 1); g = np.pad(g, ((0, max(0, q.shape[0] - g.shape[0])), (0, max(0, q.shape[1] - g.shape[1])), (0, 0)), 'edge')[:q.shape[0], :q.shape[1]]; a = np.clip(q[..., 3:], 0, 1); v = q[..., :3] + (1 - a) * g
    return np.concatenate([v, b[..., 3:]], 2)
def zu_srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def bild(name, d, farbe=True, art='PNG'):                         # d (h, w, 4), Zeile 0 oben
    h, w = d.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True); im.colorspace_settings.name = 'sRGB' if farbe else 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; q = d.copy(); q[..., :3] = zu_srgb(q[..., :3]) if farbe else np.clip(q[..., :3], 0, 1); im.pixels.foreach_set(q[::-1].astype(np.float32).ravel()); im.filepath_raw = os.path.join(TMP, name + '.png'); im.file_format = art; im.save(); return im

# ==================== Bausteine: Nadeltriebe, Äste, Blätter, Halme, Steine ====================
def lauf(p0, w0, l, n, biegung=0., rausch=.05, z=0.):             # Weg in der Ebene: Anfang, Winkel, Länge, Zahl der Schritte, Gesamtbiegung → Punkte (n+1, 3)
    w = w0 + biegung * np.linspace(0, 1, n) + np.cumsum(R.normal(0, rausch, n)); s = np.stack([np.cos(w), np.sin(w), np.full(n, z / max(l, 1e-6))], 1) * l / n; return np.concatenate([[p0], p0 + np.cumsum(s, 0)])
def holz(H, P, r0, r1, c, hell=1.):                               # Zweig als flaches Band mit gewölbter Neigung
    d = np.gradient(P, axis=0); d[:, 2] = 0; d = norm(d); q = np.stack([-d[:, 1], d[:, 0], np.zeros(len(d))], 1); r = np.linspace(r0, r1, len(P))[:, None]; a, b = P + q * r, P - q * r; m = P + A_([0, 0, 1]) * r; C = np.broadcast_to(c, (len(P) - 1, 3)) * hell
    for u, v, s in ((a, m, 1), (m, b, -1)): N = norm(q[:-1] * s * .8 + A_([0, 0, .6])); H.dazu(np.stack([u[:-1], v[:-1], v[1:]], 1), C, N); H.dazu(np.stack([u[:-1], v[1:], u[1:]], 1), C, N)
def nadeln(H, P, dichte, l, b, c0, c1, flach=.55, ab=0.):         # Nadeln rings um einen Trieb, zur Seite und nach oben, Spitzen heller; ab = Anteil am Anfang ohne Nadeln
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); L = seg.sum(); n = int(dichte * L * (1 - ab)); 
    if n < 2: return
    s = np.sort(R.uniform(ab, 1, n)) * L; k = np.clip(np.searchsorted(np.cumsum(seg), s), 0, len(seg) - 1); u = ((s - np.concatenate([[0], np.cumsum(seg)])[k]) / seg[k])[:, None]; p = P[k] * (1 - u) + P[k + 1] * u; d = norm(P[k + 1] - P[k]); q = np.stack([-d[:, 1], d[:, 0], np.zeros(n)], 1)
    a = R.uniform(-.35, PI + .35, n); seit = np.cos(a)[:, None]; hoc = np.sin(a)[:, None] * flach; vor = R.uniform(.35, .95, (n, 1)); e = norm(q * seit + A_([0, 0, 1]) * hoc + d * vor); ll = l * R.uniform(.7, 1.12, (n, 1)) * (1 - .45 * (s / L)[:, None] ** 6); t = norm(np.cross(e, norm(R.normal(0, .5, (n, 3)) + A_([0, 0, 1])))) * b; z = p + e * ll; m = p + e * ll * .45
    ton = R.uniform(.72, 1.25, (n, 1)); f = np.clip((s / L)[:, None] ** 1.6 + R.normal(0, .12, (n, 1)), 0, 1); C = (c0 * (1 - f) + c1 * f) * ton; N = norm(q * seit * .7 + A_([0, 0, 1]) * (.5 + hoc)); C3 = np.stack([C * .62, C, C], 1); C4 = np.stack([C * .62, C, C * 1.18], 1); H.dazu(np.stack([p, m - t, m + t], 1), C3, N); H.dazu(np.stack([m - t, z, m + t], 1), np.stack([C, C * 1.18, C], 1), N)
BRAUN = srgb('#5b4634'); N0, N1 = srgb('#2f4d35'), srgb('#5c7d47')
def fichtenast(H, lang, breit, alt=.22, dicht=1.):                # Ast von oben: Achse, Seitentriebe nach vorn, Triebe zweiter Ordnung
    ax = lauf(A_([0, 0, 0.]), 0, lang, 24, 0, .035); holz(H, ax, .013, .003, BRAUN); nadeln(H, ax, 1500, .019, .0011, N0, N1, ab=.35); n = int(lang / .038 * dicht); lage = np.linspace(.05, .985, n)
    for i, s in enumerate(lage):
        k = s * 24; j = int(min(23, k)); p = ax[j] * (1 - (k - j)) + ax[j + 1] * (k - j); r = np.arctan2(*(ax[j + 1] - ax[j])[[1, 0]]); pr = min(1., (s / .30) ** .62) * (1 - s) ** .72 * 1.42 + .035
        for se in ((1, -1) if R.random() < .82 else ((1,) if R.random() < .5 else (-1,))):
            l = breit / 2 * pr * R.uniform(.62, 1.12) / math.sin(.95); w = r + se * R.uniform(.80, 1.10); T = lauf(p + A_([0, 0, R.uniform(-.02, .015)]), w, l, 10, -se * R.uniform(.15, .5), .05, R.uniform(-.05, .02)); holz(H, T, .004, .0015, BRAUN * .9); hell = R.uniform(.8, 1.2); nadeln(H, T, 1700, .017, .0011, N0 * hell, N1 * hell)
            m = int(l / .052)
            for u in np.linspace(.16, .92, max(m, 0)):
                if R.random() < .12: continue
                kk = u * 10; jj = int(min(9, kk)); pp = T[jj] * (1 - (kk - jj)) + T[jj + 1] * (kk - jj); s2 = 1 if R.random() < .5 else -1; l2 = l * (1 - u) * R.uniform(.35, .62) + .02; U = lauf(pp + A_([0, 0, R.uniform(-.02, .01)]), np.arctan2(*(T[jj + 1] - T[jj])[[1, 0]]) + s2 * R.uniform(.6, .95), l2, 6, 0, .06); nadeln(H, U, 1800, .015, .0011, N0 * hell, N1 * hell)
def behang(H, lang, tief):                                       # Seitenansicht: hängende Triebe unter dem Ast (Kammfichte); Ast oben bei y = 0
    n = int(lang / .030)
    for s in np.linspace(.02, .985, n):
        pr = min(1, (s / .22) ** .8) * (1 - s) ** .5 * 1.3 + .06; l = tief * min(1., pr) * R.uniform(.42, 1.0); z = R.uniform(-.10, .06); T = lauf(A_([s * lang, .012, z]), -PI / 2 + R.uniform(.05, .42), l, 9, -R.uniform(.05, .35), .05); hell = R.uniform(.62, 1.08) * (1 if z > -.03 else .72); holz(H, T, .003, .001, BRAUN * .8); nadeln(H, T, 1500, .016, .0011, N0 * hell, N1 * hell, .5)
        for u in np.linspace(.12, .85, max(0, int(l / .075))):
            j = int(u * 9); U = lauf(T[j], np.arctan2(*(T[min(j + 1, 9)] - T[j])[[1, 0]]) + (1 if R.random() < .5 else -1) * R.uniform(.35, .7), l * (1 - u) * R.uniform(.3, .55) + .02, 5, 0, .05); nadeln(H, U, 1500, .015, .0011, N0 * hell, N1 * hell, .5)
def blatt(H, p, w, l, b, c, z=.02):                               # eirundes Blatt mit Mittelrippe, sechs Dreiecke
    d = A_([math.cos(w), math.sin(w), R.uniform(-.3, .3)]); d /= np.linalg.norm(d); q = A_([-d[1], d[0], R.uniform(-.35, .35)]); q /= np.linalg.norm(q); U = A_([0, .22, .55, .82, 1.]); B = A_([0, .42, .50, .28, 0]); M = p + d * l * U[:, None]; a = M + q * b * B[:, None] + A_([0, 0, .12 * b]); e = M - q * b * B[:, None] + A_([0, 0, .12 * b]); P = []; C = []
    for i in range(4):
        for r, h in ((a, 1.12), (e, .86)): P += [[M[i], r[i], r[i + 1]], [M[i], r[i + 1], M[i + 1]]]; C += [c * h] * 2
    H.dazu(A_(P), A_(C))
def reisig(H, p, w, l, tiefe, r, c, haeng=0., blaetter=None, stu=0):   # kahles Reisig, verzweigt sich; haeng = zieht nach unten (−y)
    n = 8 if l > .15 else 4; W = lauf(p, w, l, n, 0, .09)
    if haeng: W = p + np.cumsum(np.concatenate([[[0, 0, 0]], np.diff(W, axis=0) + A_([0, -haeng, 0]) * np.linspace(.1, 1, n)[:, None] * l / n]), 0)
    holz(H, W, r, r * .45, c, R.uniform(.8, 1.2)); 
    if tiefe:
        for u in np.linspace(.12, .95, max(2, int(l / (.105 if tiefe > 1 else .06)))):
            j = min(n - 1, int(u * n)); a = np.arctan2(*(W[j + 1] - W[j])[[1, 0]]); reisig(H, W[j], a + (1 if R.random() < .5 else -1) * R.uniform(.45, .85), l * (1 - u * .72) * R.uniform(.32, .55), tiefe - 1, r * .55, c, haeng, blaetter, stu + 1)
    if blaetter:
        farben, anz, gr = blaetter
        for _ in range(R.poisson(anz * l)): j = R.integers(1, n + 1); blatt(H, W[j] + A_([0, 0, R.uniform(0, .02)]), R.uniform(0, 2 * PI) if not haeng else R.uniform(-2.2, -.9), gr * R.uniform(.7, 1.2), gr * R.uniform(.62, .8), farben[R.integers(len(farben))] * R.uniform(.75, 1.2))
def ico(stufe):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=stufe, radius=1); o = bpy.context.object; me = o.data; v = A_([x.co[:] for x in me.vertices]); f = A_([p.vertices[:] for p in me.polygons]); bpy.data.objects.remove(o); return v, f
def stein(v, f, eckig=.25):                                       # unregelmäßiger Stein: an zufälligen Ebenen flach geschnitten
    p = v.copy()
    for _ in range(9): n = norm(R.normal(0, 1, 3)); h = R.uniform(.62, .95); d = p @ n; p = p - np.outer(np.maximum(d - h, 0) * (1 - eckig * .3), n)
    p = p * A_([1, R.uniform(.62, .95), R.uniform(.45, .75)]); return p, f

# ==================== Atlas 2048 × 2048: Felder (x, y, w, h) in Bildpunkten, Ursprung oben links; Maße in Metern ====================
G = 2048; FELD = dict(ast1=(0, 0, 1024, 512), ast2=(1024, 0, 1024, 512), hang1=(0, 512, 1024, 384), hang2=(1024, 512, 1024, 384), birke1=(0, 896, 640, 640), birke2=(640, 896, 640, 640), laub1=(1280, 896, 512, 512), laub2=(1280, 1408, 512, 512), rinde1=(1792, 896, 128, 640), rinde2=(1920, 896, 128, 640), bild1=(0, 1536, 256, 512), bild2=(256, 1536, 256, 512), bild3=(512, 1536, 256, 512), bild4=(768, 1536, 512, 512), halme=(1792, 1536, 256, 512))
ATLAS = np.zeros((G, G, 4), np.float32); FA = os.path.join(TMP, 'atlas.npy')
def setze(name, d): x, y, w, h = FELD[name]; assert d.shape[:2] == (h, w), (name, d.shape); ATLAS[y:y + h, x:x + w] = auffuellen(d)
GELBL, BRAUNL, OLIV = [srgb(c) for c in ('#c99a35', '#d8b04a', '#a8742c')], [srgb(c) for c in ('#7a4a2a', '#94602f', '#5e3a24', '#8a6a34')], [srgb(c) for c in ('#4d6236', '#5f7440', '#3e5230', '#7b7a3e', '#8d6a34')]
def atlas():
    for i in (1, 2): H = Haufen(); fichtenast(H, 2.33, .90); setze(f'ast{i}', foto(H, 0, -.6, 2.4, 1.2, (1024, 512), .9, .05, .30)); sag('ast', i, sum(map(len, H.P)))
    for i in (1, 2): H = Haufen(); behang(H, 2.36, .84); setze(f'hang{i}', foto(H, 0, -.88, 2.4, .9, (1024, 384), .9, .05, .28)); sag('hang', i)
    B = srgb('#4a3530')
    for i, (h, bl) in enumerate([(1.15, 2.2), (1.0, .8)]): H = Haufen(); [reisig(H, A_([.75 + x, 1.46, 0]), -PI / 2 + a, l, 3, .0046, B, h, (GELBL, bl, .045)) for x, a, l in ((-.05, -.55, .86), (-.03, -.30, .98), (.0, .02, 1.12), (.05, .56, .84), (-.02, -.15, .74), (.03, .30, 1.0), (.01, .14, .9))]; setze(f'birke{i + 1}', foto(H, 0, 0, 1.5, 1.5, (640, 640), .5, .05, .5)); sag('birke', i + 1)
    H = Haufen(); [reisig(H, A_([.55 + x, .01, 0]), PI / 2 + a, l, 2, .0055, srgb('#54402f'), 0, (BRAUNL + OLIV, 26, .058)) for x, a, l in ((-.02, .45, .76), (0, .02, .94), (.02, -.42, .76), (-.01, .22, .75), (.01, -.22, .84))]; setze('laub1', foto(H, 0, 0, 1.1, 1.1, (512, 512), .8, .05, .35))
    H = Haufen(); [reisig(H, A_([.55 + x, .01, 0]), PI / 2 + a, l, 2, .0055, srgb('#4b3a30'), 0, (OLIV[:3] + [srgb('#37492c')], 52, .042)) for x, a, l in ((-.02, .52, .74), (0, .02, .94), (.02, -.5, .76), (-.01, .26, .84), (.01, -.26, .86))]; setze('laub2', foto(H, 0, 0, 1.1, 1.1, (512, 512), .85, .05, .3)); sag('laub')
    # Rinde: links Fichte (rötlich grau, kleine Schuppen), rechts Birke (weiß, dunkle Querstriche und Risse); 0,4 m × 2 m, seitlich geschlossen
    for name, h, w in (('rinde1', 640, 128), ('rinde2', 640, 128)):
        y, x = np.mgrid[0:h, 0:w] / A_([h, w]).reshape(2, 1, 1); f = np.zeros((h, w)); am = 1.
        for o in range(6): kx, ky = 2 ** o * 2, 2 ** o * (5 if name == 'rinde1' else 9); g = R.random((ky + 1, kx)); g = np.concatenate([g, g[:, :1]], 1); X, Y = x * kx, y * ky; a, b = np.minimum(X.astype(int), kx - 1), np.minimum(Y.astype(int), ky - 1); u, v = X - a, Y - b; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); f += am * (mi(mi(g[b, a], g[b, a + 1], u), mi(g[b + 1, a], g[b + 1, a + 1], u), v) - .5); am *= .62
        if name == 'rinde1': c = mi(srgb('#3d3029'), srgb('#7d6656'), np.clip(.5 + f, 0, 1)[..., None]) * mi(1, .8, ss(.1, .5, np.abs(np.sin(x * 6 * PI + f * 5)))[..., None])
        else:
            c = mi(srgb('#b9b3a8'), srgb('#e2ddd2'), np.clip(.55 + f, 0, 1)[..., None])
            for _ in range(46): cx, cy, br, ho = R.random(), R.random(), R.uniform(.06, .32), R.uniform(.0014, .006); dx = np.abs((x - cx + .5) % 1 - .5); c = mi(c, srgb('#2b2522'), (np.exp(-(dx / br) ** 6) * np.exp(-((y - cy - .004 * np.sin(x * 9)) / ho) ** 2) * R.uniform(.5, .95))[..., None])
            for _ in range(5): cx, cy = R.random(), R.random(); dx = np.abs((x - cx + .5) % 1 - .5); c = mi(c, srgb('#1f1b19'), ss(.02, -.03, (dx / 1.6) + np.abs(y - cy) * 1.4 + f * .06 - .05)[..., None])
        setze(name, np.concatenate([c, np.ones((h, w, 1))], 2).astype(np.float32))
    np.save(FA, ATLAS); bild('atlas_vorab', ATLAS)

# ==================== Bodenkacheln (nahtlos) ====================
def kachel(H, T, px, **k): return foto(H, 0, 0, T, T, (px, px), neig=True, **k)
def rund(P, C, N, T, H, rand):                                    # Dreiecke am Rand auf der Gegenseite noch einmal
    m = P.mean(1)
    for dx in (-T, 0, T):
        for dy in (-T, 0, T): q = m + A_([dx, dy, 0]); w = (q[:, 0] > -rand) & (q[:, 0] < T + rand) & (q[:, 1] > -rand) & (q[:, 1] < T + rand); H.dazu(P[w] + A_([dx, dy, 0]), C[w], N[w] if N is not None else None)
def halme_flach(n, T, l, b, farben, z0, z1):                      # kurze liegende Halme von oben
    p = np.stack([R.uniform(0, T, n), R.uniform(0, T, n), R.uniform(z0, z1, n)], 1); w = R.uniform(0, 2 * PI, n); d = np.stack([np.cos(w), np.sin(w), np.zeros(n)], 1); q = np.stack([-d[:, 1], d[:, 0], np.zeros(n)], 1); ll = R.uniform(*l, n)[:, None]; bb = R.uniform(*b, n)[:, None]; bi = R.normal(0, .25, n)[:, None]; st = R.uniform(.1, .7, n)[:, None]; c = A_(farben)[R.integers(len(farben), size=n)] * R.uniform(.6, 1.35, (n, 1)); P, C, N = [], [], []; U = [0, .4, .75, 1.]
    K = [p + d * ll * u + q * ll * bi * u * u + A_([0, 0, 1]) * ll * (st * u - st * .9 * u * u) for u in U]; B = [bb * .8, bb, bb * .65, bb * 0]; nn = norm(q * R.uniform(-.6, .6, (n, 1)) + A_([0, 0, 1]) - d * st * .5)
    for i in range(3):
        a, e, f, g = K[i] - q * B[i], K[i] + q * B[i], K[i + 1] + q * B[i + 1], K[i + 1] - q * B[i + 1]; h = [.55, .85, 1.08, 1.2]; C0 = np.stack([c * h[i], c * h[i], c * h[i + 1]], 1); P += [np.stack([a, e, f], 1)]; C += [C0]; N += [nn]
        if i < 2: P += [np.stack([a, f, g], 1)]; C += [np.stack([c * h[i], c * h[i + 1], c * h[i + 1]], 1)]; N += [nn]
    return np.concatenate(P), np.concatenate(C), np.concatenate(N)
def kiesel(H, T, n, r, farben, z, v, f, dreck=.0, platt=1., eben=None):    # n Steine, Halbmesser r = (klein, groß), oben auf Höhe eben abgeflacht
    FO = [stein(v, f) for _ in range(14)]; X, Y = R.uniform(0, T, n), R.uniform(0, T, n); RR = r[0] * (r[1] / r[0]) ** (R.random(n) ** 1.8); W = R.uniform(0, 2 * PI, n); C = A_(farben)[R.integers(len(farben), size=n)] * R.uniform(.65, 1.3, (n, 1)); K = R.integers(14, size=n); Z = R.uniform(*z, n)
    for k in range(14):
        p, fa = FO[k]; i = np.where(K == k)[0]; ca, sa = np.cos(W[i]), np.sin(W[i]); q = p[None] * RR[i][:, None, None]; Q = np.stack([q[..., 0] * ca[:, None] - q[..., 1] * sa[:, None] + X[i][:, None], q[..., 0] * sa[:, None] + q[..., 1] * ca[:, None] + Y[i][:, None], q[..., 2] * platt + Z[i][:, None]], 2)
        P = Q[:, fa].reshape(-1, 3, 3); NN = norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); PN = norm(p * A_([1, 1.3, 1.8])); PN = np.stack([PN[:, 0] * ca[:, None] - PN[:, 1] * sa[:, None], PN[:, 0] * sa[:, None] + PN[:, 1] * ca[:, None], np.broadcast_to(PN[:, 2], (len(i), len(p)))], 2)[:, fa].reshape(-1, 3, 3); N3 = norm(PN * .5 + NN[:, None] * .5)
        if eben is not None: P[..., 2] = np.where(P[..., 2] > eben, eben + (P[..., 2] - eben) * .06, P[..., 2]); o = (P[..., 2].min(1) >= eben - 1e-5)[:, None, None]; N3 = np.where(o, norm(N3 * .25 + A_([0, 0, .75])), N3)
        w = NN[:, 2] > -.05; rund(P[w], np.repeat(np.repeat(C[i], len(fa), 0)[:, None], 3, 1)[w], N3[w], T, H, r[1] * 1.6)
def grund(H, T, c, z=0., k=48):
    x = np.linspace(-.05 * T, 1.05 * T, k + 1); a, b = np.meshgrid(x, x); g = R.uniform(.7, 1.3, (k + 1, k + 1)); q = np.stack([a, b, np.full_like(a, z)], 2); P = np.concatenate([np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 3, 3)]); H.dazu(P, np.broadcast_to(c, (len(P), 3)), np.broadcast_to(A_([0, 0, 1.]), (len(P), 3)))
def kacheln():
    v2, f2 = ico(2); v1, f1 = ico(1); aus = {}
    H = Haufen(); T = 2.4; grund(H, T, srgb('#2a2a1c')); GR = [srgb(c) for c in ('#3f5a2c', '#4b6a33', '#35502b', '#587339', '#6b7a40', '#46602f')]; ST = [srgb(c) for c in ('#8f8350', '#a3925c', '#75683f')]
    for q in (halme_flach(26000, T, (.04, .10), (.0014, .0026), [c * .7 for c in GR], .0, .012), halme_flach(30000, T, (.05, .14), (.0014, .0030), GR, .008, .03), halme_flach(3600, T, (.05, .16), (.0010, .0020), ST, .01, .035)): rund(*q, T, H, .2)
    for _ in range(260): p = A_([R.uniform(.1, T - .1), R.uniform(.1, T - .1), .03]); w = R.uniform(0, 6.28); [blatt(H, p, w + a, .022, .020, srgb('#4a6b3a') * R.uniform(.7, 1.2)) for a in (0, 2.1, 4.2)]
    aus['wiese'] = kachel(H, T, 1024, ao=.9, weite=.05, boden=.22, spp=20); sag('Wiese')
    H = Haufen(); T = 1.6; grund(H, T, srgb('#2c2721')); KI = [srgb(c) for c in ('#7f7c77', '#8f8a80', '#6a6a6c', '#a19a8c', '#5b5a5a', '#8a7a68', '#787f86')]
    kiesel(H, T, 9000, (.004, .009), [c * .8 for c in KI], (-.003, .003), v1, f1); kiesel(H, T, 3600, (.009, .019), KI, (-.002, .008), v2, f2); kiesel(H, T, 620, (.019, .034), KI, (.002, .012), v2, f2); rund(*halme_flach(700, T, (.03, .08), (.001, .002), GR, .012, .03), T, H, .2)
    aus['kies'] = kachel(H, T, 1024, ao=.95, weite=.03, boden=.12, spp=20); sag('Kies')
    H = Haufen(); T = .8; grund(H, T, srgb('#2c2c2e')); AS = [srgb(c) for c in ('#57585b', '#64656a', '#4a4b4f', '#737375', '#5d5a57', '#828286')]
    kiesel(H, T, 16000, (.0011, .0022), [c * .75 for c in AS], (-.0005, .0006), v1, f1, eben=.0012); kiesel(H, T, 9500, (.0024, .0056), AS, (-.0016, .0004), v1, f1, eben=.0020)
    aus['asphalt'] = kachel(H, T, 1024, ao=.9, weite=.004, boden=.25, spp=20); sag('Asphalt')
    netze = []
    for i, (k, (c, n)) in enumerate(aus.items()):
        c[..., 3] = n[..., 3] = 1; mat = bpy.data.materials.new(k); mat.use_nodes = True; t = mat.node_tree; b = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeTexImage'); a.image = bild(k, c); t.links.new(a.outputs[0], b.inputs['Base Color']); a = t.nodes.new('ShaderNodeTexImage'); a.image = bild(k + '_n', n, False); m = t.nodes.new('ShaderNodeNormalMap'); t.links.new(a.outputs[0], m.inputs['Color']); t.links.new(m.outputs[0], b.inputs['Normal'])
        P = A_([[[0, 0, 0], [1, 0, 0], [1, 1, 0]], [[0, 0, 0], [1, 1, 0], [0, 1, 0]]], float) + A_([i * 1.2, 0, 0]); o = netz(k, P); u = o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', (P[..., :2] - A_([i * 1.2, 0])).astype(np.float32).ravel()); o.data.materials.append(mat); netze.append(o)
    raus('natur_boden.glb', netze)
def raus(datei, netze):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in netze]; f = os.path.join(AUS, datei); bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_yup=False, export_texcoords=True, export_normals=True, export_tangents=False, export_materials='EXPORT', export_image_format='WEBP', export_image_quality=92, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False); sag(datei, round(os.path.getsize(f) / 1e6, 2), 'MB'); [bpy.data.objects.remove(o) for o in netze]

# ==================== Netze aus Karten ====================
class Karten:
    def __init__(s): s.P, s.N, s.U, s.C, s.F, s.n = [], [], [], [], [], 0
    def gitter(s, P, N, U, C):                                    # Gitter (a, b, …) → Vierecke
        a, b = P.shape[:2]; i = np.arange(a * b).reshape(a, b) + s.n; q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], 2).reshape(-1, 4); s.F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; s.punkte(P.reshape(-1, 3), np.broadcast_to(N, P.shape).reshape(-1, 3), U.reshape(-1, 2), C.reshape(-1, 3))
    def punkte(s, P, N, U, C): s.P.append(P); s.N.append(norm(N)); s.U.append(U); s.C.append(C); s.n += len(P)
    def frei(s, P, N, U, C, F): s.F.append(np.asarray(F) + s.n); s.punkte(P, N, U, C)
    def netz(s, name, mat=None):
        P, N, U, C, F = [np.concatenate(x) for x in (s.P, s.N, s.U, s.C, s.F)]; me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); u = me.uv_layers.new(name='UVMap'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); u.data.foreach_set('uv', U[li].astype(np.float32).ravel()); c = me.color_attributes.new('farbe', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1).astype(np.float32).ravel()); me.color_attributes.active_color = c
        me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices(N.tolist()); o = bpy.data.objects.new(name, me); SZ.collection.objects.link(o)
        if mat: me.materials.append(mat)
        sag(name, len(F), 'Dreiecke'); return o
def uv(feld, u, v): x, y, w, h = FELD[feld]; e = .6; return np.stack([(x + e + (w - 2 * e) * u) / G, 1 - (y + e + (h - 2 * e) * (1 - v)) / G], -1)      # u nach rechts, v nach oben, beide 0 … 1
OBEN = A_([0, 0, 1.])
def stamm(K, W, r, feld, seiten=7, dm=2., flex=.02, ao=(.45, .9)):   # Rohr längs W, Rinde je dm Meter gespiegelt fortgesetzt
    d = norm(np.gradient(W, axis=0)); q = norm(np.cross(d, A_([.31, .95, .05]))); p = np.cross(d, q); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]); a = np.linspace(0, 2 * PI, seiten + 1)[None, :, None]; N = q[:, None] * np.cos(a) + p[:, None] * np.sin(a); P = W[:, None] + N * r[:, None, None]; v = l / dm; v = np.abs((v + 1) % 2 - 1); H = np.clip(l / l[-1], 0, 1)
    K.gitter(P, N, uv(feld, np.broadcast_to(np.linspace(0, 1, seiten + 1), P.shape[:2]), np.broadcast_to(v[:, None], P.shape[:2])), np.stack([np.broadcast_to(mi(*ao, H)[:, None], P.shape[:2]), np.broadcast_to((flex * H ** 2)[:, None], P.shape[:2]), np.full(P.shape[:2], .5)], 2))
def ast(K, wurzel, phi, L, a0, haeng, hoch, breit, tief, ao, ton, seg, feld, fh, rad, dach=.42, von=0.):   # Fichtenast: gebogene Karte mit First, darunter der Behang
    s = np.linspace(0, 1, seg + 1); w = a0 - haeng * s + hoch * s ** 2.2; e = A_([math.cos(phi), math.sin(phi), 0]); st = e * np.cos(w)[:, None] + OBEN * np.sin(w)[:, None]; W = wurzel + np.concatenate([[[0, 0, 0]], np.cumsum((st[:-1] + st[1:]) / 2 * L / seg, 0)]); q = np.cross(e, OBEN); up = np.cross(q, st); b = breit / 2; u = mi(von, 1, s)
    P = np.stack([W + (q * math.cos(dach) - up * math.sin(dach)) * b, W, W - (q * math.cos(dach) + up * math.sin(dach)) * b], 1); N = np.stack([norm(up * .55 + e * .45 + q * .45 + OBEN * .15), norm(up * .7 + e * .5 + OBEN * .1), norm(up * .55 + e * .45 - q * .45 + OBEN * .15)], 1)
    k = ao * mi(.30, 1., ss(.0, .95, s)); C = np.stack([np.stack([k * .92, k, k * .92], 1), np.repeat((s ** 2 * L * .30 / 3)[:, None], 3, 1), np.full((seg + 1, 3), ton)], 2); K.gitter(P, N, uv(feld, np.repeat(u[:, None], 3, 1), np.broadcast_to(A_([1., .5, 0.]), (seg + 1, 3))), C)
    if tief > 0: sch = R.uniform(-.25, .25); U = W - OBEN * tief + q * sch * tief - e * tief * .08; P = np.stack([W, U], 1); C = np.stack([np.stack([k * .55, k * .80], 1), np.repeat((s ** 2 * L * .30 / 3)[:, None], 2, 1) * A_([1, 1.5]), np.full((seg + 1, 2), ton)], 2); N = np.stack([norm(e * .8 + up * .4), np.broadcast_to(norm(e * .9 - OBEN * .05), W.shape)], 1); K.gitter(P, np.broadcast_to(N, P.shape), uv(fh, np.repeat(u[:, None], 2, 1), np.broadcast_to(A_([1., 0.]), (seg + 1, 2))), C)
def fichte(H, rad, ab, grob, saat, haeng=1., schlank=.82, dichte=1.):
    global R; R = np.random.default_rng(saat); K = Karten(); n = max(5, int(H / 2)); z = np.linspace(-.25, H * .985, n + 1); stamm(K, np.stack([np.sin(z * .5 + saat) * .03, np.cos(z * .4) * .03, z], 1), mi(H * .0108, .008, (z - z[0]) / (z[-1] - z[0])) , 'rinde1', 4 if grob else 7, flex=.05, ao=(.42, .22)); h = ab; j = 0; ph = R.uniform(0, 6.28)
    while h < H * .965:                                           # Quirle, aber in der Höhe verstreut, damit keine Etagen entstehen
        q = (h - ab * .5) / (H - ab * .5); L = rad * (1 - q) ** schlank * (1.06 if q > .1 else .92) + .16; m = (5 if grob else 7) if q < .8 else (4 if grob else 6); ph += R.uniform(.35, .75); dh = mi(.62, .24, q) * (H / 11) ** .5 * (1.55 if grob else 1.) / dichte
        for i in range(m):
            hh = min(H * .97, h + dh * R.uniform(-.5, .5)); oben = ss(.35, 1., (hh - ab * .5) / (H - ab * .5)); l = L * R.uniform(.70, 1.16); fk = 1 if R.random() < .5 else 2; ast(K, A_([0, 0, hh]), ph + 2 * PI * i / m + R.uniform(-.3, .3), l, mi(-.12, .72, oben ** 1.2) + R.uniform(-.13, .13), mi(.62, .10, oben) * haeng * R.uniform(.7, 1.3), mi(.62, .16, oben) * R.uniform(.7, 1.3), l * mi(.46, .62, q) * (1.42 if grob else 1.) + .05, (l * mi(.46, .18, oben) + .07) * haeng * (1.15 if grob else 1) * R.uniform(.75, 1.25), mi(.60, 1., ss(0, .55, q)) * R.uniform(.80, 1.08), R.random(), 2 if grob else 4, f'ast{fk}', f'hang{3 - fk}', rad)
        if not grob and q < .9:                                   # kürzere Zwischentriebe füllen die Lücken am Stamm
            for i in range(4): ast(K, A_([0, 0, h + dh * R.uniform(-.5, .5)]), R.uniform(0, 6.28), L * R.uniform(.26, .42) + .12, R.uniform(.35, .85), .3, .2, L * .34 + .10, L * .20 + .06, mi(.36, .66, q), R.random(), 1, 'ast2', 'hang2', rad, von=.25)
            for i in range(4): l = L * R.uniform(.45, .85); ast(K, A_([0, 0, h + dh * R.uniform(-.5, .5)]), R.uniform(0, 6.28), l, mi(-.05, .8, oben) + R.uniform(-.15, .15), .45, .4, l * .60, l * .32 if i < 2 else 0, mi(.42, .8, q), R.random(), 2, 'ast1', 'hang1', rad)
        h += dh * R.uniform(.9, 1.1)
    for i in range(2 if grob else 3): ast(K, A_([0, 0, H * .955]), 2 * PI * i / 3, H * .060 + .18, 1.565, 0, .02, .20, 0, 1., .7, 1, 'ast1', 'hang1', rad, .2, .55)
    return K
def zweigkarte(K, p, ri, seit, l, b, feld, ao, flex, ton, N, umgekehrt=False):   # flache Karte: von p in Richtung ri, Breite b längs seit
    s = A_([0, .5, 1.]); W = p + ri * l * s[:, None]; W[1] += np.cross(seit, ri) * l * .05; P = np.stack([W - seit * b / 2, W + seit * b / 2], 1); v = 1 - s if umgekehrt else s; C = np.stack([np.repeat((ao * mi(.7, 1., s))[:, None], 2, 1), np.repeat((flex * mi(.5, 1.2, s))[:, None], 2, 1), np.full((3, 2), ton)], 2); K.gitter(P, np.broadcast_to(N, P.shape), uv(feld, np.broadcast_to(A_([0., 1.]), (3, 2)), np.repeat(v[:, None], 2, 1)), C)
def kahl(H, rad, grob, saat, birke=True):                         # Birke (hängendes Reisig, weiße Rinde) oder dunkler, breiter Laubbaum
    global R; R = np.random.default_rng(saat); K = Karten(); n = 5 if grob else 9; z = np.linspace(0, 1, n + 1); W = np.stack([np.sin(z * 2.6 + saat) * .28 * z, np.cos(z * 2.1 + saat) * .22 * z - .05, z * H * (.96 if birke else .80) - .2], 1); r = mi(H * (.0105 if birke else .017), .012, z ** .8); re = 'rinde2' if birke else 'rinde1'; stamm(K, W, r, re, 4 if grob else 8, 1.6, .12, (.7, 1.)); na = (9 if grob else 17) if birke else (8 if grob else 15); fe = ['birke1', 'birke2']
    def karten(p, d, l, wo, anz):
        for _ in range(anz):
            f = R.integers(2) if birke else 1; a = R.uniform(0, 2 * PI); seit = norm(A_([math.cos(a), math.sin(a), 0.])); ri = norm(d * .35 - OBEN * R.uniform(.75, 1.1)) if birke else norm(d * .8 + OBEN * R.uniform(.25, .9) + R.normal(0, .25, 3)); seit = norm(np.cross(ri, norm(R.normal(0, 1, 3)))); q = l * R.uniform(.85, 1.2) * (1.35 if grob else 1); zweigkarte(K, p, ri, seit, q, q, fe[f], mi(.85, 1.1, wo), .10 + .25 * wo, R.random(), norm(d * .5 + A_([p[0], p[1], 0]) / rad * .5 + OBEN * .5), True)
    ph = 0
    for i in range(na):
        u = mi(.26 if birke else .30, .97, (i + R.uniform(0, .6)) / na); j = u * n; k = min(n - 1, int(j)); p = W[k] * (1 - j + k) + W[k + 1] * (j - k); ph += 2.4 + R.uniform(-.4, .4); q = (1 - u) ** .7 * (1.05 if birke else 1.25) + .12; l = rad * q; e = A_([math.cos(ph), math.sin(ph), 0]); m = 3 if grob else 5; s = np.linspace(0, 1, m + 1); w = (mi(.75, 1.15, u) if birke else mi(.35, 1.0, u)) - (s ** 1.5 * (1.0 if birke else .15)); st = e * np.cos(w)[:, None] + OBEN * np.sin(w)[:, None] + np.cumsum(R.normal(0, .05 if birke else .10, (m + 1, 3)), 0); X = p + np.concatenate([[[0, 0, 0]], np.cumsum(st[1:] * l / m, 0)]); rr = np.interp(j, np.arange(n + 1), r) * .55; stamm(K, X, mi(rr, .006, s), 'rinde1', 3 if grob else 4, 2., .25, (.6, .9))
        for g in range(1, m + 1): karten(X[g], norm(st[g]), (.85 if birke else .80) * mi(1.1, .75, u), s[g], 1 if grob else 2)
        if not grob:
            for g in range(1, m): a = ph + (1 if g % 2 else -1) * R.uniform(.6, 1.1); e2 = A_([math.cos(a), math.sin(a), 0]); l2 = l * R.uniform(.35, .55); s2 = np.linspace(0, 1, 4); w2 = (.7 if birke else .8) - s2 * (1.0 if birke else .2); d2 = e2 * np.cos(w2)[:, None] + OBEN * np.sin(w2)[:, None]; Y = X[g] + np.concatenate([[[0, 0, 0]], np.cumsum(d2[1:] * l2 / 3, 0)]); stamm(K, Y, mi(rr * .45, .004, s2), 'rinde1', 3, 2., .3, (.7, .9)); karten(Y[2], norm(d2[2]), .75, .8, 1); karten(Y[3], norm(d2[3]), .75, 1., 1)
    karten(W[-1], OBEN, .8, 1., 2); return K
def busch(H, rad, feld, anz, saat):
    global R; R = np.random.default_rng(saat); K = Karten()
    for i in range(anz): a = 2 * PI * i / anz * 2.4 + R.uniform(-.3, .3); e = A_([math.cos(a), math.sin(a), 0]); w = R.uniform(.45, 1.45); ri = norm(e * math.cos(w) + OBEN * math.sin(w)); p = e * rad * R.uniform(0, .45) + OBEN * R.uniform(-.05, .30) * H * (1 if i % 3 else .1); l = H * R.uniform(.55, .85) * mi(1.15, .85, math.cos(w)); zweigkarte(K, p, ri, norm(np.cross(ri, norm(OBEN * .4 + R.normal(0, .7, 3)))), l, l * .95, feld, R.uniform(.62, 1.), .16, R.random(), norm(ri + OBEN * .5))
    return K
def halm(K, p, a, l, b, neig, bieg, ton, stroh, seg=3, rispe=0.):   # ein Grashalm; UV = (Strohanteil, Höhe)
    s = np.linspace(0, 1, seg + 1); w = PI / 2 - neig - bieg * s ** 1.4; e = A_([math.cos(a), math.sin(a), 0]); st = e * np.cos(w)[:, None] + OBEN * np.sin(w)[:, None]; W = p + np.concatenate([[[0, 0, 0]], np.cumsum(st[1:] * l / seg, 0)]); q = A_([-e[1], e[0], 0]); t = R.uniform(-.8, .8); q = norm(q + e * t); bb = b * A_([.75, 1., .7, 0.])[(np.linspace(0, 3, seg + 1)).astype(int)] if seg > 2 else b * np.interp(s, [0, .5, 1], [.8, .8, 0]); P = np.concatenate([np.stack([W[:-1] - q * bb[:-1, None], W[:-1] + q * bb[:-1, None]], 1).reshape(-1, 3), W[-1:]]); no = norm(np.cross(q, st)); no = np.where(no[:, 2:] < 0, -no, no); N = np.concatenate([np.repeat(norm(no[:-1] * .55 + OBEN * .6 + e * .15), 2, 0) + np.tile(np.stack([-q, q]) * .28, (seg, 1)), [no[-1] * .5 + OBEN * .5]]); ho = np.concatenate([np.repeat(s[:-1], 2), [1.]])
    F = []; [F.extend([[2 * i, 2 * i + 1, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 2]]) for i in range(seg - 1)]; F.append([2 * seg - 2, 2 * seg - 1, 2 * seg]); K.frei(P, N, np.stack([np.full(len(P), stroh), ho], 1), np.stack([mi(.30, 1.05, ho ** .7), ho ** 1.6 * l, np.full(len(P), ton)], 1), F)
    if rispe:
        for i in range(9): u = R.uniform(.72, 1.); x = W[-2] * (1 - (u - .66) * 3) + W[-1] * (u - .66) * 3; a2 = R.uniform(0, 6.28); d = norm(A_([math.cos(a2), math.sin(a2), .9])); g = norm(np.cross(d, R.normal(0, 1, 3))); ll = rispe * R.uniform(.5, 1.) * (1.3 - u); K.frei(np.stack([x, x + d * ll * .6 + g * .0035, x + d * ll, x + d * ll * .6 - g * .0035]), np.broadcast_to(norm(d + OBEN), (4, 3)), np.tile([[1., 1.]], (4, 1)), np.tile([[1., l, .9]], (4, 1)), [[0, 1, 2], [0, 2, 3]])
def bueschel(n, rad, l, b, saat, stroh=.12, neig=.5, rispen=0, seg=3):
    global R; R = np.random.default_rng(saat); K = Karten()
    for i in range(n): a = R.uniform(0, 6.28); r = rad * math.sqrt(R.random()); a2 = a + R.normal(0, .8); halm(K, A_([math.cos(a) * r, math.sin(a) * r, -.01]), a2, R.uniform(*l), R.uniform(*b), R.uniform(.02, neig) * (.4 + r / rad), R.uniform(.15, 1.0), R.random(), 1. if R.random() < stroh else R.uniform(0, .25), seg)
    for i in range(rispen): a = R.uniform(0, 6.28); r = rad * .6 * R.random(); halm(K, A_([math.cos(a) * r, math.sin(a) * r, 0]), a, l[1] * R.uniform(1.05, 1.45), .0014, R.uniform(.02, .18), R.uniform(.1, .5), R.random(), .9, 3, .11)
    return K
def kraut(saat):                                                  # Blattrosette am Wegrand (Löwenzahn, Ampfer)
    global R; R = np.random.default_rng(saat); K = Karten()
    for i in range(9): a = 2.4 * i; l = R.uniform(.09, .17); e = A_([math.cos(a), math.sin(a), 0]); q = A_([-e[1], e[0], 0]); s = A_([0, .3, .65, 1.]); W = e * l * s[:, None] * .93 + OBEN * (np.sin(s * 2.3) * l * R.uniform(.25, .5))[:, None]; b = l * A_([.05, .15, .19, .02])[:, None]; P = np.stack([W - q * b + OBEN * b * .3, W, W + q * b + OBEN * b * .3], 1); K.gitter(P, norm(OBEN * .8 + e * .3), np.stack([np.full((4, 3), .05), np.repeat(s[:, None], 3, 1)], 2), np.stack([np.repeat(mi(.35, 1., s)[:, None], 3, 1) * A_([1.1, .8, 1.]), np.repeat((s * .1)[:, None], 3, 1), np.full((4, 3), R.uniform(.4, 1.))], 2))
    return K
def falllaub(saat):                                               # ein gewölbtes Blatt, 1 m lang (wird verkleinert)
    global R; R = np.random.default_rng(saat); K = Karten(); u = A_([0, .16, .22, .36, .54, .74, .90, 1.]); n = len(u); b = A_([.012, .014, .17, .31, .33, .24, .09, 0.]) * R.uniform(.92, 1.08, n); z = R.uniform(.06, .22) * np.sin(u * 3) + R.uniform(-.02, .02, n); W = np.stack([np.sin(u * 2.2) * .06, u - .5, z + .03], 1); P = np.stack([W + A_([1, 0, 0]) * -b[:, None] + OBEN * b[:, None] * .5, W, W + A_([1, 0, 0]) * b[:, None] + OBEN * b[:, None] * R.uniform(-.2, .7)], 1); K.gitter(P, np.broadcast_to(np.stack([norm(A_([.4, 0, 1])), OBEN, norm(A_([-.4, 0, 1]))]), (n, 3, 3)), np.stack([np.zeros((n, 3)), np.repeat(u[:, None], 3, 1)], 2), np.broadcast_to(np.stack([A_([.9, 0, .5]), A_([.62, 0, .5]), A_([1., 0, .5])]), (n, 3, 3)).copy()); return K
def brocken(saat, stufe):
    global R; R = np.random.default_rng(saat); v, f = STEINE[stufe]; p, f = stein(v, f); K = Karten(); T = p[f]; N = norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); M = norm(p * A_([1, 1.2, 1.6]))[f]; K.frei(T.reshape(-1, 3), (N[:, None] * .6 + M * .4).reshape(-1, 3), np.zeros((len(f) * 3, 2)), np.stack([np.clip(.62 + T[..., 2] * .6, .35, 1).ravel(), np.zeros(len(f) * 3), np.full(len(f) * 3, .5)], 1), np.arange(len(f) * 3).reshape(-1, 3)); return K
def fotobaum(name, K, bx, hz):                                    # ganzer Baum von der Seite in sein Feld im Atlas
    im = bpy.data.images.get('atlas') or bild('atlas', ATLAS); m = bpy.data.materials.new('fb'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); mx = t.nodes.new('ShaderNodeMixShader'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); e = t.nodes.new('ShaderNodeEmission'); a = t.nodes.new('ShaderNodeTexImage'); a.image = im; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'farbe'; sp = t.nodes.new('ShaderNodeSeparateColor'); x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'SCALE'
    t.links.new(c.outputs[0], sp.inputs[0]); t.links.new(a.outputs[0], x.inputs[0]); t.links.new(sp.outputs[0], x.inputs['Scale']); t.links.new(x.outputs[0], e.inputs[0]); t.links.new(a.outputs[1], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); n = K.netz('fb', m); SZ.cycles.transparent_max_bounces = 64
    x0, y0, w, h = FELD[name]; cd = bpy.data.cameras.new('k'); cd.type = 'ORTHO'; cd.ortho_scale = max(bx, hz); k = bpy.data.objects.new('k', cd); SZ.collection.objects.link(k); k.location = (0, -30, hz / 2); k.rotation_euler = (PI / 2, 0, 0); cd.clip_end = 80; SZ.camera = k; SZ.render.resolution_x, SZ.render.resolution_y = w, h; SZ.cycles.samples = 48; f = os.path.join(TMP, 'foto.exr'); SZ.render.filepath = f; bpy.ops.render.render(write_still=True); b = bpy.data.images.load(f, check_existing=False); d = np.empty(w * h * 4, np.float32); b.pixels.foreach_get(d); bpy.data.images.remove(b); d = d.reshape(h, w, 4)[::-1].copy(); d[..., :3] /= np.maximum(d[..., 3:], 1e-4); setze(name, d); bpy.data.objects.remove(n); bpy.data.objects.remove(k); sag('Foto', name)
FI = dict(fichteA=dict(H=11, rad=2.25, ab=.35, saat=3), fichteB=dict(H=14, rad=2.0, ab=2.6, saat=8, haeng=1.35, schlank=.70), fichteC=dict(H=6, rad=1.55, ab=.22, saat=21, haeng=.8, schlank=.9, dichte=1.1)); BI = dict(fichteA=('bild1', 5.7, 11.4), fichteB=('bild2', 7.2, 14.4), fichteC=('bild3', 3.6, 7.2), birke=('bild4', 9.6, 9.6)); STEINE = {}
def netze():
    global R; STEINE[1], STEINE[2] = ico(1), ico(2); N = []
    for k, a in FI.items(): N += [(k + '_0', fichte(grob=False, **a)), (k + '_1', fichte(grob=True, **a))]
    N += [('birke_0', kahl(9.6, 2.3, False, 5)), ('birke_1', kahl(9.6, 2.3, True, 5)), ('laubbaum_0', kahl(8.5, 3.1, False, 9, False)), ('laubbaum_1', kahl(8.5, 3.1, True, 9, False)), ('busch1_0', busch(1.7, .8, 'laub1', 26, 2)), ('busch2_0', busch(1.05, .7, 'laub2', 24, 6))]; D = dict(N)
    if 'atlas' in NUR or 'fotos' in NUR: [fotobaum(BI[k][0], D[k + '_0'], *BI[k][1:]) for k in BI]; np.save(FA, ATLAS); [bpy.data.images.remove(i) for i in list(bpy.data.images)]
    for k, (f, bx, hz) in BI.items():                             # ferne Bäume: zwei gekreuzte Bilder
        K = Karten()
        for a in (0., PI / 2): e = A_([math.cos(a), math.sin(a), 0]); P = np.stack([np.stack([e * s * bx / 2 + OBEN * z for s in (-1, 1)]) for z in (0, hz / 2, hz)]); Q = P * A_([1, 1, 0]) / (bx / 2) * .75 + OBEN * .45 + A_([e[1], -e[0], 0]) * .35; K.gitter(P, Q, uv(f, np.broadcast_to(A_([0., 1.]), (3, 2)), np.repeat(A_([0., .5, 1.])[:, None], 2, 1)), np.stack([np.ones((3, 2)), np.zeros((3, 2)), np.full((3, 2), .5)], 2))
        N.append((k + '_2', K))
    N += [('gras1', bueschel(26, .12, (.10, .25), (.0019, .0036), 31, seg=2)), ('gras2', bueschel(20, .08, (.06, .17), (.0017, .0032), 32, .06, .8, seg=2)), ('gras3', bueschel(24, .15, (.05, .13), (.0016, .0028), 33, .22, .9, seg=2)), ('hoch1', bueschel(34, .15, (.28, .62), (.0024, .0044), 34, .25, .45, 5)), ('hoch2', bueschel(26, .11, (.22, .48), (.0022, .0040), 35, .4, .6, 3)), ('gras1_1', bueschel(13, .13, (.09, .22), (.0060, .0095), 31, seg=1)), ('gras2_1', bueschel(10, .10, (.06, .16), (.0055, .0090), 32, .06, .8, seg=1)), ('gras3_1', bueschel(12, .17, (.05, .13), (.0055, .0090), 33, .22, .9, seg=1)), ('hoch1_1', bueschel(14, .16, (.26, .66), (.0060, .0100), 34, .30, .42, seg=2)), ('hoch2_1', bueschel(12, .13, (.22, .52), (.0060, .0095), 35, .42, .55, seg=2)), ('kraut', kraut(41)), ('blatt1', falllaub(51)), ('blatt2', falllaub(52)), ('stein1', brocken(61, 1)), ('stein2', brocken(62, 1)), ('stein3', brocken(63, 2))]
    m = bpy.data.materials.new('atlas'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeTexImage'); a.image = bild('atlas', ATLAS); t.links.new(a.outputs[0], b.inputs['Base Color']); t.links.new(a.outputs[1], b.inputs['Alpha']); raus('natur.glb', [K.netz(n, m) for n, K in N])

if 'atlas' in NUR: atlas()
elif os.path.exists(FA): ATLAS = np.load(FA)
if 'kacheln' in NUR: kacheln()
if 'netze' in NUR: netze()
