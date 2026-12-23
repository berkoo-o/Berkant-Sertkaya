# Bausteine für die Kennzeichen-Stiltests (Blender 5.3 als Python-Modul, Cycles auf der CPU)
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
D = os.path.dirname(os.path.abspath(__file__))
PX = 8            # Pixel je mm auf den Schildern

def reset(w=1080, h=1920, spp=32, fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    if os.environ.get('FUNCTION_GPU'):                      # auf dem PC mit der Grafikkarte (kit/blender_pc.mjs setzt CUDA oder OPTIX)
        P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = os.environ['FUNCTION_GPU']; P.refresh_devices()
        for d in P.devices: d.use = d.type == os.environ['FUNCTION_GPU']
        c.device = 'GPU'
    c.denoising_use_gpu = bool(os.environ.get('FUNCTION_OIDN_GPU')); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 4; c.transparent_max_bounces = 14
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
    c.seed = 7
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100
    s.render.fps = fps; s.render.threads_mode = 'AUTO'; s.render.use_persistent_data = True
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.image_settings.file_format = 'PNG'
    return s

def nodes(mat):
    mat.use_nodes = True; nt = mat.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); return nt, b

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)

def mat(name, color='#888888', rough=.5, metal=0., coat=0., noise=0., nscale=60, bump=0., bscale=200, emit=0, sheen=0, coat_rough=.05):
    m = bpy.data.materials.new(name); nt, b = nodes(m)
    b.inputs['Base Color'].default_value = srgb(color); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = coat_rough
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit: b.inputs['Emission Color'].default_value = srgb(color); b.inputs['Emission Strength'].default_value = emit
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if noise:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = nscale; n.inputs['Detail'].default_value = 8
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = max(0, rough - noise); r.inputs['To Max'].default_value = min(1, rough + noise)
        r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs['Value']); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 6
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def brushed(name, color='#9aa0a7', rough=.28, axis=0, amt=.09, sc=(1.2, 60, 60), bump=.02):
    """Gebürstetes Metall: langgezogenes Rauschen steuert Rauheit und feine Riefen, dazu große leichte Flecken"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); b.inputs['Metallic'].default_value = 1; b.inputs['Base Color'].default_value = srgb(color)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc if axis == 0 else (sc[1], sc[0], sc[2]) if axis == 1 else (sc[1], sc[2], sc[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 7; n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.1; n2.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector']); nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = amt * 2; a.inputs[2].default_value = rough - amt; nt.links.new(n.outputs[0], a.inputs[0])
    c = nt.nodes.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; c.inputs[1].default_value = .10; nt.links.new(n2.outputs[0], c.inputs[0]); nt.links.new(a.outputs[0], c.inputs[2]); nt.links.new(c.outputs[0], b.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump * 5; bp.inputs['Distance'].default_value = .004; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob

def box(name, size, loc, m, bevel=.0, seg=4, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); x, y, z = [v / 2 for v in size]
    v = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    me.from_pydata(v, [], [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'NONE'; b.harden_normals = True
        for p in me.polygons: p.use_smooth = True
    return o

def cyl(name, r, d, loc, m, rot=(0, 0, 0), verts=96, bevel=0.):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts); o = bpy.context.object; o.name = name
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'ANGLE'; b.harden_normals = True
    else:
        for p in o.data.polygons:
            if len(p.vertices) > 4: p.use_smooth = False
    return o

def area(name, loc, target, size, power, color=(1, 1, 1), size_y=None, spread=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = color; l.size = size
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    if spread: l.spread = spread
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def world(hdri=None, strength=1., rot=0., color=None):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); bg.inputs[1].default_value = strength
    if hdri:
        e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{D}/hdri/{hdri}.exr')
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2] = rot
        nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0])
    elif color: bg.inputs[0].default_value = srgb(color)
    return nt, bg

def camera(lens=50, fstop=None, sensor=36):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = sensor; c.clip_start = .001; c.clip_end = 500
    o = link(bpy.data.objects.new('cam', c)); bpy.context.scene.camera = o
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 0
    return o

def look(cam, pos, tgt, roll=0., focus=None):
    q = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y')
    cam.location = pos; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
    if cam.data.dof.use_dof: cam.data.dof.focus_distance = (Vector(focus if focus is not None else tgt) - Vector(pos)).length

# ---------- Kurven ----------
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, x): x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x)
def s5(a, b, x): x = cl((x - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10)
def lerp(a, b, k): return a + (b - a) * k
def spline(keys, t):
    """Weiche Fahrt durch Punkte [(t, (x,y,z)), …] mit stetiger Geschwindigkeit (Hermite, Catmull-Rom)."""
    if t <= keys[0][0]: return Vector(keys[0][1])
    if t >= keys[-1][0]: return Vector(keys[-1][1])
    i = max(k for k in range(len(keys)) if keys[k][0] <= t); i = min(i, len(keys) - 2)
    t0, p0 = keys[i]; t1, p1 = keys[i + 1]; p0 = Vector(p0); p1 = Vector(p1); h = t1 - t0
    def tan(j):
        if j == 0 or j == len(keys) - 1: return Vector((0,) * len(p0))
        return (Vector(keys[j + 1][1]) - Vector(keys[j - 1][1])) / (keys[j + 1][0] - keys[j - 1][0])
    m0, m1 = tan(i), tan(i + 1); u = (t - t0) / h
    return p0 * (2*u**3 - 3*u**2 + 1) + m0 * h * (u**3 - 2*u**2 + u) + p1 * (-2*u**3 + 3*u**2) + m1 * h * (u**3 - u**2)

# ---------- Schilder ----------
def img_to_blender(arr, name, colorspace='sRGB'):
    """arr: H×W×3/4 Float 0–1 (Zeile 0 = oben)"""
    h, w = arr.shape[:2]
    if arr.ndim == 2: arr = np.repeat(arr[:, :, None], 3, 2)
    if arr.shape[2] == 3: arr = np.concatenate([arr, np.ones((h, w, 1))], 2)
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False); im.colorspace_settings.name = colorspace
    im.pixels.foreach_set(arr[::-1].astype(np.float32).ravel()); im.pack(); return im

def rrect_poly(w, h, r, n=12):
    pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def sheet(name, w, h, r, height, mats, res=1.2, thick=1.0, curve=None):
    """Blech w×h mm mit runden Ecken (Radius r) als regelmäßiges Gitter, Prägung aus der Höhenkarte (mm, Zeile 0 = oben). Vorderseite +Z, 1 Einheit = 100 mm."""
    nx, ny = int(w / res) + 1, int(h / res) + 1
    X, Y = np.meshgrid(np.linspace(-w/2, w/2, nx), np.linspace(-h/2, h/2, ny)); U = X / w + .5; V = Y / h + .5
    cx, cy = np.abs(X) - (w/2 - r), np.abs(Y) - (h/2 - r); k = (cx > 0) & (cy > 0)
    L = np.hypot(cx, cy); M = np.maximum(cx, cy); f = np.where(k & (L > 0), M / np.maximum(L, 1e-9), 1)
    X = np.where(k, np.sign(X) * ((w/2 - r) + cx * f), X); Y = np.where(k, np.sign(Y) * ((h/2 - r) + cy * f), Y)
    U = X / w + .5; V = Y / h + .5
    Z = np.zeros_like(X)
    if height is not None:
        H, W = height.shape; px = np.clip(U * (W - 1), 0, W - 1.001); py = np.clip((1 - V) * (H - 1), 0, H - 1.001)
        x0, y0 = px.astype(int), py.astype(int); fx, fy = px - x0, py - y0
        Z = (height[y0, x0] * (1-fx) + height[y0, x0+1] * fx) * (1-fy) + (height[y0+1, x0] * (1-fx) + height[y0+1, x0+1] * fx) * fy
    n = nx * ny; co = np.stack([X, Y, Z], -1).reshape(-1, 3) / 100
    bk = co.copy(); bk[:, 2] -= thick / 100; co = np.concatenate([co, bk])
    idx = np.arange(n).reshape(ny, nx); a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    fr = np.stack([a, b, c, d], 1); ba = np.stack([d, c, b, a], 1) + n
    ring = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]]); rn = np.roll(ring, -1)
    sd = np.stack([ring, ring + n, rn + n, rn], 1)
    F = np.concatenate([fr, ba, sd]); me = bpy.data.meshes.new(name)
    me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F)) * 4); 
    mi = np.concatenate([np.zeros(len(fr), int), np.ones(len(ba) + len(sd), int)]); 
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', np.concatenate([np.ones(len(fr) + len(ba), bool), np.zeros(len(sd), bool)]))
    uv = me.uv_layers.new(name='UVMap'); UV = np.stack([np.tile(U.ravel(), 2), np.tile(V.ravel(), 2)], 1); uv.data.foreach_set('uv', UV[F.ravel()].ravel().astype(np.float32))
    me.update(); me.validate(); return link(bpy.data.objects.new(name, me))

def plate_mat(name, color_arr, rough=.28, coat=.35, sparkle=.0, ink_arr=None):
    """Reflexfolie: Bild als Farbe, feine Wabenstruktur im Lack. ink_arr: Maske der Druckfarbe, sichtbar links vom Wert 'ink' (0–1 entlang U)."""
    m = bpy.data.materials.new(name); nt, b = nodes(m)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(color_arr, name + '_c'); t.interpolation = 'Cubic'; t.extension = 'EXTEND'
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    b.inputs['Specular IOR Level'].default_value = .5
    out = t.outputs[0]
    if ink_arr is not None:
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img_to_blender(ink_arr, name + '_i', 'Non-Color'); ti.extension = 'EXTEND'
        uv = nt.nodes.new('ShaderNodeUVMap'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sx.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.name = 'INK'; mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = .004; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0
        nt.links.new(sx.outputs[0], mr.inputs['Value'])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(ti.outputs[0], mu.inputs[0]); nt.links.new(mr.outputs[0], mu.inputs[1])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(out, mx.inputs[6]); mx.inputs[7].default_value = srgb('#0b0b0d'); out = mx.outputs[2]
        for sock, a_, b_ in (('Roughness', rough, .46), ('Coat Weight', coat, .12)):
            q = nt.nodes.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = a_; q.inputs['To Max'].default_value = b_; nt.links.new(mu.outputs[0], q.inputs['Value']); nt.links.new(q.outputs[0], b.inputs[sock])
    nt.links.new(out, b.inputs['Base Color'])
    if sparkle:
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 260; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], v.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = sparkle; bp.inputs['Distance'].default_value = .004; nt.links.new(v.outputs['Distance'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def mask_height(mask, mm, soft):
    """Maske (0–1, PX je mm) → Prägehöhe in mm mit weicher Flanke"""
    m = gaussian_filter(mask.astype(np.float32), soft * PX); lo, hi = .15, .85
    k = np.clip((m - lo) / (hi - lo), 0, 1); return k * k * (3 - 2 * k) * mm

def hexrgb(c): c = c.lstrip('#'); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
def font(file, size, wght=None, eng=None):
    f = ImageFont.truetype(f'{D}/{file}', size, layout_engine=eng)
    if wght:
        try: ax = f.get_variation_axes(); f.set_variation_by_axes([max(a['minimum'], min(a['maximum'], wght)) if a['maximum'] > 300 else a['default'] for a in ax])
        except Exception as e: print('font', e)
    return f

def render(path, frame=None):
    s = bpy.context.scene; s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
