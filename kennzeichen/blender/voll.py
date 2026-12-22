# Ganzes Video in Stil C „Domino“: Einstieg (C.py) → BLANK dreht sich um → Fahrt über sechs Inseln → P 7 → nahtlos zurück in Bild 5
# Zeit t = Bild/30 in Blender; Videobild = Blender-Bild − 5; nach LOOP Bildern steht alles wieder wie am Anfang.
import sys; sys.path.insert(0, '.')
from kzlib import *; import plates, C
from B import solid_shape
LOOP = 1571; OFF = LOOP / 30; FC = 478; TC = FC / 30        # FC: erstes Bild nach dem Zettel-Übergang
CY = [-78., -65., -52., -39., -26., -13.]; SG = [1, -1, 1, -1, 1, -1]; AX = 6.2
MV = [(18.40, 19.62, 1.75), (25.30, 26.45, 1.75), (29.80, 31.05, 1.75), (33.20, 34.42, 1.75), (37.85, 39.10, 2.0), (44.30, 45.95, .45)]      # Flüge von Insel zu Insel (von, bis, Steighöhe)
MID = [17.2, 22.5, 28.1, 32.1, 36.1, 41.7, 47.8]
def rx(y):
    if y <= CY[0]: return AX * SG[0]
    if y >= CY[-1]: return AX * SG[-1] * (1 - s5(-11.8, -4.7, y))
    i = min(int((y - CY[0]) / 13), 4); return AX * lerp(SG[i], SG[i + 1], s5(CY[i], CY[i + 1], y))
_ys = np.linspace(-112, -4.4, 5000); _xs = np.array([rx(y) for y in _ys]); _sl = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_xs), np.diff(_ys)))])
def rp(l): x, y = float(np.interp(l, _sl, _xs)), float(np.interp(l, _sl, _ys)); x2, y2 = float(np.interp(l + .05, _sl, _xs)), float(np.interp(l + .05, _sl, _ys)); return x, y, math.atan2(x2 - x, y2 - y)
def ry2l(y): return float(np.interp(y, _ys, _sl))
def _obj(name, me, loc, rot=(0, 0, 0)): o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot; return o
def cyl(name, r, d, loc, m, rot=(0, 0, 0), verts=64, bevel=0., r2=None):
    """wie kzlib.cyl, aber ohne Operatoren (die werden mit jedem Objekt langsamer); r2: Kegelstumpf"""
    r2 = r if r2 is None else r2; a = np.linspace(0, 2 * math.pi, verts, endpoint=False); v = [(r * math.cos(q), r * math.sin(q), -d/2) for q in a] + [(r2 * math.cos(q), r2 * math.sin(q), d/2) for q in a]
    f = [(i, (i+1) % verts, (i+1) % verts + verts, i + verts) for i in range(verts)] + [tuple(range(verts))[::-1], tuple(range(verts, 2 * verts))]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.array([True] * verts + [bool(bevel)] * 2)); o = _obj(name, me, loc, rot)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'ANGLE'; b.harden_normals = True
    return o
_SP = {}
def usphere(rad, loc, m, sc=(1, 1, 1)):
    n = (48, 28) if rad > .3 else (20, 12); k = (m.name, n)
    if k not in _SP:
        v = [(0, 0, 1)] + [(math.sin(math.pi*j/n[1]) * math.cos(2*math.pi*i/n[0]), math.sin(math.pi*j/n[1]) * math.sin(2*math.pi*i/n[0]), math.cos(math.pi*j/n[1])) for j in range(1, n[1]) for i in range(n[0])] + [(0, 0, -1)]; I = lambda j, i: 1 + (j-1) * n[0] + i % n[0]
        f = [(0, I(1, i), I(1, i+1)) for i in range(n[0])] + [(I(j, i), I(j+1, i), I(j+1, i+1), I(j, i+1)) for j in range(1, n[1]-1) for i in range(n[0])] + [(len(v)-1, I(n[1]-1, i+1), I(n[1]-1, i)) for i in range(n[0])]
        me = bpy.data.meshes.new('us'); me.from_pydata(v, [], f); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); _SP[k] = me
    o = _obj('sph', _SP[k], loc); o.scale = [rad * q for q in sc]; return o
def build(w, h, spp):
    T0 = time.time(); p0 = C.build(w, h, spp); print('Einstieg', round(time.time() - T0, 1), flush=True); E = p0.env; s = bpy.context.scene; cam = E['cam']; B = E['B']; r = np.random.RandomState(77); sphere = usphere; _SP.clear(); greens = E['greens']; trunk = E['trunk']; white = E['white']; Q = []   # Q: alles, was sich zusätzlich bewegt
    c = s.cycles; c.denoising_prefilter = 'ACCURATE'; c.denoising_input_passes = 'RGB_ALBEDO'; c.denoising_quality = 'BALANCED'; c.max_bounces = 4; c.diffuse_bounces = 2; c.adaptive_threshold = .03; c.transparent_max_bounces = 14
    lx, ly, la = E['lx'], E['ly'], E['la']; ca, sa = math.cos(la), math.sin(la)
    LW = lambda a, f, z: Vector((lx + a * ca + f * sa, ly - a * sa + f * ca, z))      # rechts, vorwärts, hoch vom BLANK-Stein aus
    g2 = box('ground2', (160, 160, .4), (0, -130, -.2), E['ground'])
    # ---- Straße der Rundfahrt ----
    def ribbon(name, a, b, z, m, dash=None, l0=0., l1=None):
        l1 = l1 or _sl[-1]; v, f = [], []
        segs = [(l0, l1)] if not dash else [(q, q + dash[0]) for q in np.arange(l0, l1 - dash[0], sum(dash))]
        for u0, u1 in segs:
            n0 = len(v); ls = np.linspace(u0, u1, max(5, int((u1 - u0) / .2)))
            for i_, l in enumerate(ls):
                x, y, an = rp(l); wd = lerp(.80, 1., s5(-9., -4.6, y)); c0 = (x, y) if i_ == 0 else c1; c1 = (x, y)
                for e in (a, b):
                    p = (x + e * wd * math.cos(an), y - e * wd * math.sin(an), z)
                    if i_ and (p[0] - v[-2][0]) * (c1[0] - c0[0]) + (p[1] - v[-2][1]) * (c1[1] - c0[1]) < 0: p = v[-2]
                    v.append(p)
            f += [(n0 + 2*i, n0 + 2*i + 1, n0 + 2*i + 3, n0 + 2*i + 2) for i in range(len(ls) - 1)]
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); return link(bpy.data.objects.new(name, me))
    ribbon('r2', -2.55, 2.55, .030, E['road']); ribbon('r2l', -2.42, -2.28, .038, white); ribbon('r2r', 2.28, 2.42, .038, white); ribbon('r2m', -.07, .07, .038, white, dash=(1.1, 1.1))
    # ---- Bausteine ----
    def add(o, par): o.parent = par; return o
    def cone(r1, r2, d, loc, m, v=48):
        return cyl('kegel', r1, d, loc, m, verts=v, r2=max(r2, .001))
    def platemesh(nm, name, W=C.BW, H=C.BH, own=False):
        im, mk = plates.ALL[nm](); wmm, hmm = im.width / PX, im.height / PX; f = min((W - .26) / wmm * 100, (H - .26) / hmm * 100); a = np.asarray(im.resize((im.width // 2, im.height // 2), Image.LANCZOS)) / 255.
        pm = (None if own else bpy.data.materials.get('pl_' + nm)) or plate_mat('pl2_' + nm, a, rough=.46, coat=.12)
        p = sheet(name, wmm, hmm, 9, mask_height(np.asarray(mk) / 255., 2.0, .8), [pm, bpy.data.materials['al']], res=1.6, thick=1.6); p.scale = (f,) * 3; p.rotation_euler = (math.pi/2, 0, 0); return p, f, mk, pm
    def stone(nm, col, loc, own=False):
        m = bpy.data.materials.get('c' + col) or mat('c' + col, col, .34, 0, coat=.4); b = box('S' + nm, (C.BW, C.BD, C.BH), loc, m, .09, 5); p, f, mk, pm = platemesh(nm, 'SP' + nm, own=own); p.location = (0, -C.BD/2 - .018 * f, 0); p.parent = b; return b, mk, pm
    def plinth(y, m, w=4.0, d=1.25): box('pl', (w, d, .30), (0, y, .19), m, .08, 5); box('pl', (w - .3, d - .25, .16), (0, y, .40), m, .06, 5)
    ZS = .48 + C.BH / 2
    def island(i, col, rad=3.5, rough=.6): return cyl(f'isl{i}', rad, .05, (0, CY[i], .030), mat(f'isl{i}', col, rough, coat=.1), bevel=.02)
    def dup(root, mats=None):
        q = root.copy(); link(q); ws = []; q.animation_data_clear()
        for ch in root.children:
            o = ch.copy(); link(o); o.parent = q
            if mats:
                o.data = ch.data.copy(); [o.data.materials.__setitem__(k, mats[m.name]) for k, m in enumerate(list(o.data.materials)) if m and m.name in mats]
            if ch in E['WH']: ws.append(o)
        return q, ws
    pine_g = mat('pine', '#12806f', .6, coat=.1); snow = mat('snow', '#f7fbff', .55, coat=.25); red = bpy.data.materials['carred']; dark = mat('dark', '#17181d', .25, 0, coat=1.); steel = mat('steel', '#c9ced6', .3, 1.); gold = mat('gold', '#f0b429', .26, 1.); stonew = mat('stonew', '#fff4e2', .5, coat=.2)
    def pine(x, y, k=1., snowy=False):
        cyl('t', .12 * k, .5 * k, (x, y, .25 * k), trunk, verts=20)
        for j, (a, z) in enumerate(((.85, .95), (.66, 1.55), (.44, 2.10))):
            cone(a * k, .10 * k, .95 * k, (x, y, z * k), pine_g)
            if snowy: cone(a * k * .72, .06 * k, .74 * k, (x, y, z * k + .155 * k), snow)
    # ---- Insel 0: 0-1, Schloss, Flaggen, Limousine ----
    y0 = CY[0]; island(0, '#86d15f', 3.7); plinth(y0 + .3, stonew); stone('bund01', '#8a4dff', (0, y0 + .3, ZS))
    pal = mat('pal', '#fff7ea', .55, coat=.1); roof = mat('roof', '#5b6f86', .5, coat=.2); win = mat('win', '#2c4a6e', .12, coat=1.); py = y0 + 3.0
    box('w', (6.2, .8, 1.95), (0, py, 1.0), pal, .03); box('w', (1.9, 1.0, 2.35), (0, py - .05, 1.18), pal, .03); box('w', (6.4, .95, .14), (0, py, 2.03), pal, .03); box('w', (6.0, .7, .5), (0, py, 2.30), roof, .16, 5)
    me = bpy.data.meshes.new('gie'); me.from_pydata([(-1.05, -.55, 2.36), (1.05, -.55, 2.36), (0, -.55, 2.92), (-1.05, .5, 2.36), (1.05, .5, 2.36), (0, .5, 2.92)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]); me.materials.append(pal); link(bpy.data.objects.new('gie', me)).location = (0, py, 0)
    for x in (-.72, -.24, .24, .72): cyl('co', .085, 1.9, (x, py - .66, 1.2), pal, verts=32, bevel=.01)
    for x in [-2.75 + .5 * k for k in range(4)] + [1.25 + .5 * k for k in range(4)]:
        for z in (.62, 1.42): box('wi', (.24, .04, .5), (x, py - .41, z), win, .01)
    fi = Image.new('RGB', (300, 180)); dd = ImageDraw.Draw(fi); [dd.rectangle([0, 60 * k, 300, 60 * k + 60], fill=cc) for k, cc in enumerate(((22, 22, 24), (214, 22, 30), (255, 200, 20)))]
    fm = plate_mat('flag', np.asarray(fi) / 255., rough=.7, coat=0)
    for sx in (-1, 1):
        cyl('fp', .045, 3.3, (sx * 2.42, y0 + 1.25, 1.65), steel, verts=24); sphere(.08, (sx * 2.42, y0 + 1.25, 3.33), gold); n = 26; m2 = 14
        v = [(1.25 * a / (n - 1), 0, .75 * b / (m2 - 1)) for b in range(m2) for a in range(n)]; f = [(b * n + a, b * n + a + 1, b * n + a + n + 1, b * n + a + n) for b in range(m2 - 1) for a in range(n - 1)]
        me = bpy.data.meshes.new('fl'); me.from_pydata(v, [], f); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', (v[l.vertex_index][0] / 1.25, v[l.vertex_index][2] / .75)) for l in me.loops]; me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.materials.append(fm)
        o = link(bpy.data.objects.new('fl', me)); o.location = (sx * 2.42 - (1.25 + .04 if sx > 0 else -.04), y0 + 1.25, 2.46); wa = o.modifiers.new('w', 'WAVE'); wa.use_x = True; wa.use_y = False; wa.use_normal = True; wa.height = .09; wa.width = .55; wa.narrowness = 2.2; wa.speed = .035; wa.time_offset = -400
    limo = link(bpy.data.objects.new('limo', None)); glass = bpy.data.materials['glass']; tyre = bpy.data.materials['tyre']; hub = bpy.data.materials['hub']; lampm = bpy.data.materials['lampm']; LW_ = []
    def part(root, sz, lo, m, bv): return add(box('q', sz, lo, m, bv, 6), root)
    def wheel(root, x, y, rad=.31, lst=None):
        t = add(cyl('ty', rad, .26, (x, y, rad + .01), tyre, rot=(0, math.pi/2, 0), bevel=.06), root); t.rotation_mode = 'ZYX'; add(cyl('hu', rad * .52, .28, (x, y, rad + .01), hub, rot=(0, math.pi/2, 0), bevel=.03), root); (lst if lst is not None else LW_).append((t, rad)); return t
    lim = mat('limolack', '#17181d', .42, 0, coat=.2); part(limo, (1.5, 4.0, .50), (0, 0, .60), lim, .17); part(limo, (1.22, 2.35, .50), (0, -.25, 1.02), lim, .19); part(limo, (1.26, 1.98, .28), (0, -.25, 1.04), glass, .08); part(limo, (1.02, 2.42, .30), (0, -.25, 1.04), glass, .08)
    for ye in (1.98, -1.98): part(limo, (1.4, .12, .16), (0, ye, .46), steel, .05)
    for x in (-.72, .72): [wheel(limo, x, y) for y in (-1.25, 1.25)]
    for x in (-.5, .5): add(cyl('l', .11, .06, (x, 2.0, .68), lampm, rot=(math.pi/2, 0, 0), bevel=.02), limo); add(cyl('st', .015, .42, (x * 1.3, 1.55, 1.05), steel, verts=12), limo); part(limo, (.02, .26, .17), (x * 1.3, 1.41, 1.17), fm, 0)
    Q.append(limo); Q += [t for t, _ in LW_]
    # ---- Insel 1: NULL, Rechner, unsichtbares Auto ----
    y1 = CY[1]; island(1, '#2f3558', 3.7, .35); plinth(y1 + .3, mat('pl1', '#5964a8', .45, coat=.3)); stone('california', '#ffb000', (0, y1 + .3, ZS))
    rack = mat('rack', '#1b1e2c', .35, coat=.6); led = [mat(f'led{k}', c_, .4, emit=5) for k, c_ in enumerate(('#38ff9a', '#38c8ff', '#ffcf3a'))]; LED = []
    for x, hh in ((-2.35, 2.5), (-1.18, 2.95), (0, 2.7), (1.18, 2.95), (2.35, 2.5)):
        box('ra', (1.08, .9, hh), (x, y1 + 2.7, hh / 2 + .05), rack, .05)
        for z in np.arange(.45, hh - .15, .26):
            box('sl', (.86, .03, .15), (x, y1 + 2.245, z), dark, .015)
            for k in range(3): LED.append(box('le', (.055, .02, .055), (x - .34 + k * .1, y1 + 2.225, z), led[r.randint(3)], 0))
    gm = {n: bpy.data.materials[n].copy() for n in ('carred', 'glass', 'tyre', 'hub', 'lampm')}; gm['carred'].node_tree.nodes; GF = []
    next(n for n in gm['carred'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = srgb('#23c4d8')
    for m in list(gm.values()) + [x.active_material.copy() for x in []]:
        nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); b_ = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b_.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface']); GF.append(mx.inputs[0])
    rl = [m for m in bpy.data.materials if m.name.startswith('rl')]
    for m in rl: gm[m.name] = gm['lampm']
    ghost, gw = dup(E['car'], gm); ghost.rotation_mode = 'XYZ'; ghost.location = (-.15, y1 - 2.05, .06); ghost.rotation_euler = (0, 0, math.radians(68)); GM = Matrix.Translation(ghost.location) @ ghost.rotation_euler.to_matrix().to_4x4()
    # ---- Insel 2: Y, Lastwagen, Schiff ----
    y2 = CY[2]; island(2, '#9aa75c', 3.7); plinth(y2 + .3, mat('pl2', '#6d7a45', .5, coat=.2)); stone('bundeswehr', '#19b89c', (0, y2 + .3, ZS)); olive = mat('olive', '#5d6b3a', .5, coat=.15); ol2 = mat('ol2', '#7a8650', .75); TW = []
    hang = cyl('ha', 2.75, 1.5, (0, y2 + 3.0, .02), olive, rot=(math.pi/2, 0, 0), verts=72); cyl('hd', 2.35, .06, (0, y2 + 2.24, .02), dark, rot=(math.pi/2, 0, 0), verts=72)
    for k in range(7): a = math.radians(18 + 24 * k); box('hr', (.10, 1.56, .10), (2.77 * math.cos(a), y2 + 3.0, 2.77 * math.sin(a) + .02), ol2, .02, rot=(0, -a, 0))
    truck = link(bpy.data.objects.new('truck', None)); part(truck, (1.45, 2.9, .24), (0, 0, .55), dark, .06); part(truck, (1.45, .95, .95), (0, .95, 1.10), olive, .13); part(truck, (1.30, .10, .40), (0, 1.40, 1.32), glass, .04); part(truck, (1.49, .5, .36), (0, .98, 1.33), glass, .05); part(truck, (1.5, 1.75, 1.15), (0, -.52, 1.25), ol2, .16); part(truck, (1.3, .10, .22), (0, 1.45, .72), dark, .03)
    for y in (-1.0, -.25, .95): [wheel(truck, x, y, .33, TW) for x in (-.70, .70)]
    for x in (-.48, .48): add(cyl('l', .09, .06, (x, 1.46, .95), lampm, rot=(math.pi/2, 0, 0)), truck)
    truck.scale = (.70,) * 3; Q.append(truck); Q += [t for t, _ in TW]
    water = mat('water', '#1f8fe0', .06, coat=1., bump=.25, bscale=3.); cyl('pool', 1.42, .06, (.98, y2 - 2.75, .045), water); 
    for k in range(20): a = k / 20 * 2 * math.pi; sphere(.13 + .03 * (k % 3), (.98 + 1.47 * math.cos(a), y2 - 2.75 + 1.47 * math.sin(a), .09), stonew, (1, 1, .7))
    boat = link(bpy.data.objects.new('boat', None)); hull = mat('hull', '#ffffff', .3, coat=.8); hb = mat('hb', '#0f4fa8', .3, coat=.8)
    part(boat, (1.75, .62, .34), (0, 0, .20), hb, .14); part(boat, (1.66, .54, .10), (0, 0, .40), hull, .04); part(boat, (.62, .40, .40), (-.36, 0, .62), hull, .06); part(boat, (.64, .30, .13), (-.36, 0, .66), glass, .02); add(cyl('sch', .07, .34, (-.52, 0, .95), red, verts=24, bevel=.015), boat); add(cyl('ma', .014, .8, (.62, 0, .8), steel, verts=10), boat)
    bi = Image.new('RGB', (900, 520), (255, 255, 255)); dd = ImageDraw.Draw(bi); dd.rounded_rectangle([10, 10, 890, 510], 60, outline=(15, 79, 168), width=26); dd.text((450, 262), 'BW', font=ImageFont.truetype(f'{D}/font_IT800.ttf', 370), fill=(15, 60, 140), anchor='mm')
    bs = sheet('bws', 90, 52, 6, None, [plate_mat('bwm', np.asarray(bi) / 255., rough=.4, coat=.3), hull], res=3); bs.scale = (1.0,) * 3; bs.rotation_euler = (math.pi/2, 0, 0); bs.location = (.24, -.24, .80); bs.parent = boat; Q.append(boat)
    # ---- Insel 3: Eisbär, Schnee ----
    y3 = CY[3]; island(3, '#f4faff', 4.6, .55); ice = mat('ice', '#bfe4ff', .12, coat=1.); plinth(y3 + .3, ice); im, mk, poly = plates.bear(); bm = plate_mat('bear2', np.asarray(im) / 255., rough=.35, coat=.3); bear = solid_shape('bear', poly, 3.75, .10, [bm, bpy.data.materials['al']]); HBK = 3.75 / 310 * 75.5; bear.location = (0, y3 + .25, .48 + HBK - .02)
    box('btaf', (4.15, .30, 2.14), (0, y3 + .52, .48 + 1.07), mat('btaf', '#1d5fd0', .34, coat=.4), .09, 5)
    for x, y, k in ((-2.7, 1.7, 1.15), (2.75, 1.6, 1.3), (-1.5, 2.9, 1.0), (1.35, 3.0, 1.1), (0, 3.4, .95), (-3.4, -.5, .85), (3.5, -.2, .9)): pine(x, y3 + y, k, True)
    for a, rr, sc in ((.4, 4.3, .8), (1.3, 4.6, 1.1), (2.2, 4.3, .7), (2.9, 4.4, .95), (3.6, 4.2, .7), (5.9, 4.3, .75)): sphere(sc, (rr * math.cos(a), y3 + rr * math.sin(a), -.05), snow, (1.3, 1, .5))
    def snowman(x, y, k):
        sphere(.42 * k, (x, y, .38 * k), snow); sphere(.30 * k, (x, y, .95 * k), snow); sphere(.21 * k, (x, y, 1.36 * k), snow); cyl('hu', .19 * k, .22 * k, (x, y, 1.64 * k), dark, verts=32, bevel=.01); cyl('hu', .29 * k, .035 * k, (x, y, 1.53 * k), dark, verts=32); o = cone(.045 * k, .0, .24 * k, (x, y - .29 * k, 1.36 * k), bpy.data.materials['cone'], 20); o.rotation_euler = (math.pi/2, 0, 0)
        for dx in (-.075, .075): sphere(.026 * k, (x + dx * k, y - .19 * k, 1.42 * k), dark)
        for z in (.88, 1.02): sphere(.028 * k, (x, y - .29 * k, z * k), dark)
        cyl('sc', .235 * k, .10 * k, (x, y, 1.17 * k), red, verts=32, bevel=.03)
    snowman(1.35, y3 - 1.75, 1.0)
    fs = sphere(.036, (0, 0, -40), mat('flake', '#ffffff', .6, emit=.25)); FL = []
    for k in range(230): o = fs.copy(); link(o); FL.append((o, r.uniform(-4.2, 4.2), y3 + r.uniform(-7, 4), r.uniform(0, 11.5), r.uniform(1.0, 1.7), r.uniform(0, 6.28, 2), r.uniform(.08, .28))); Q.append(o)
    # ---- Insel 4: ZH 7, Berge, Hammer, Münzen ----
    y4 = CY[4]; island(4, '#9fdc7a', 3.7); plinth(y4 + .3, stonew); stone('zurich', '#3f6bff', (0, y4 + .3, ZS)); rock = mat('rock', '#7f93b2', .7); 
    for x, dy, rr, hh in ((-2.3, 3.2, 1.75, 3.0), (.35, 3.9, 2.1, 3.7), (2.7, 3.1, 1.6, 2.75)): cone(rr, .02, hh, (x, y4 + dy, hh / 2), rock, 9); cone(rr * .40, .0, hh * .40, (x, y4 + dy, hh * .815), snow, 9)
    wood = mat('wood', '#a55a2a', .32, coat=.7, noise=.08, nscale=9); wood2 = mat('wood2', '#7a3b18', .32, coat=.8); GX, GY = .72, y4 - 2.60; cyl('blk', .62, .14, (GX, GY, .125), wood2, bevel=.04); cyl('blk', .50, .10, (GX, GY, .24), wood, bevel=.03)
    gav = link(bpy.data.objects.new('gav', None)); gav.location = (GX + 2.2, GY, .29 + .52); add(cyl('gh', .36, .82, (-2.2, 0, 0), wood, bevel=.05), gav)
    for z in (-.46, .46): add(cyl('gk', .40, .12, (-2.2, 0, z), wood2, bevel=.04), gav)
    for z in (-.30, .30): add(cyl('gr', .368, .05, (-2.2, 0, z), gold, bevel=.012), gav)
    add(cyl('gs', .085, 2.0, (-1.0, 0, 0), wood, rot=(0, math.pi/2, 0), bevel=.02), gav); Q.append(gav)
    coin0 = cyl('coin', .20, .05, (0, 0, -40), gold, verts=48, bevel=.012); cin = cyl('ci', .145, .056, (0, 0, -40), mat('gold2', '#d8951a', .32, 1.), verts=40); CO = []
    bpy.context.view_layer.update()
    def coin(k=1.):
        o = coin0.copy(); link(o); i_ = cin.copy(); link(i_); i_.parent = o; i_.location = (0, 0, 0); o.scale = (k,) * 3; Q.append(o); return o
    for k in range(24): a = r.uniform(0, 6.28); v = r.uniform(.5, 1.7); CO.append((coin(), GX + .72 * math.cos(a), GY + .72 * math.sin(a), v * math.cos(a), v * math.sin(a), r.uniform(5.5, 8.5), r.uniform(0, 6.28), r.randint(1, 4)))
    # ---- Insel 5: Japan bei Nacht ----
    y5 = CY[5]; island(5, '#ff9fb8', 3.7); plinth(y5 + .3, mat('pl5', '#30344f', .45, coat=.3)); jb, jmk, jpm = stone('japan', '#ffc21a', (0, y5 + .3, ZS), own=True); nt = jpm.node_tree; bb = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img_to_blender(np.asarray(jmk.resize((jmk.width // 2, jmk.height // 2))) / 255., 'jm2', 'Non-Color'); mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(ti.outputs[0], mm.inputs[0]); nt.links.new(mm.outputs[0], bb.inputs['Emission Strength']); bb.inputs['Emission Color'].default_value = srgb('#16f57a'); JG = mm.inputs[1]
    ver = mat('ver', '#e8371f', .35, coat=.5); ty = y5 + 3.3
    for x in (-2.55, 2.55): cyl('to', .23, 5.0, (x, ty, 2.5), ver, bevel=.02); cyl('to', .30, .42, (x, ty, .21), dark, bevel=.03)
    box('to', (6.3, .30, .34), (0, ty, 4.25), ver, .04); box('to', (.34, .26, .62), (0, ty, 4.72), ver, .03); box('to', (6.9, .46, .30), (0, ty, 5.12), ver, .05); box('to', (7.4, .62, .16), (0, ty, 5.34), dark, .05)
    
    for o in bpy.data.objects:
        if o.name.startswith('to') and not o.name.startswith('tor') and o.location.y > y5 + 2: o.visible_shadow = False
    lan = mat('lan', '#ffb15a', .5, emit=1.); LS = next(n for n in lan.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; PL = []
    for x, y, z in ((-2.12, .35, 1.75), (2.12, .35, 1.75), (-2.1, 2.3, 2.5), (2.1, 2.3, 2.5)):
        cyl('lp', .05, z, (x, y5 + y, z / 2), dark, verts=20); sphere(.27, (x, y5 + y, z + .22), lan, (1, 1, 1.12)); [cyl('lk', .13, .06, (x, y5 + y, z + .22 + q), dark, verts=32, bevel=.01) for q in (-.29, .29)]
        l = bpy.data.lights.new('pl', 'POINT'); l.color = (1, .62, .28); l.shadow_soft_size = .36; o = link(bpy.data.objects.new('pl', l)); o.location = (x * .93, y5 + y - .62, z + .3); PL.append(l)
    kb = mat('kb', '#ffb3cd', .7, coat=.1); kb2 = mat('kb2', '#ff8db3', .7, coat=.1)
    for x, y in ((-3.9, 1.0), (4.0, .9), (-4.4, -1.6), (4.5, -1.8), (-4.6, 3.6), (4.6, 3.5)):
        cyl('kt', .13, 1.5, (x, y5 + y, .75), trunk, verts=20)
        for k in range(9): sphere(r.uniform(.38, .62), (x + r.uniform(-.7, .7), y5 + y + r.uniform(-.6, .6), 1.75 + r.uniform(-.25, .8)), kb if k % 3 else kb2)
    me = bpy.data.meshes.new('pet'); me.from_pydata([(-.05, 0, 0), (0, -.07, .015), (.05, 0, 0), (0, .07, .015)], [], [(0, 1, 2, 3)]); me.materials.append(kb2); PE = []
    for k in range(110): o = link(bpy.data.objects.new('pet', me)); PE.append((o, r.uniform(-3.4, 3.4), y5 + r.uniform(-6, 3), r.uniform(0, 8.5), r.uniform(.7, 1.1), r.uniform(0, 6.28, 3), r.uniform(.15, .45))); Q.append(o)
    # ---- P 7: Münztürme ----
    TW7 = []; C0, CD = 46.30, .0665      # Münzen fallen von „P 7“ bis „Millionen“ (46,30–49,43 s)
    for k in range(48): sd = 1 if k % 2 else -1; j = k // 2; TW7.append((coin(1.85), sd * 2.17 + r.uniform(-.03, .03), -.10 + r.uniform(-.03, .03), .031 + .0465 + j * .0945, C0 + k * CD, r.uniform(0, 6.28)))
    # ---- Bäume, Hügel, Wolken an der Strecke ----
    def free(x, y): return abs(x) > 3.4 and min(math.hypot(x - a, (y - b)) for a, b in zip(_xs[::12], _ys[::12])) > 3.0 and min(math.hypot(x, y - c_) for c_ in CY) > 5.1 and not any(abs(y - (c_ - 2.05)) < 1.7 and abs(x) < 9 for c_ in (CY[0], CY[2]))
    n = 0
    while n < 95:
        x, y = r.uniform(-17, 17), r.uniform(-90, -9.5)
        if not free(x, y): continue
        n += 1; hgt = r.uniform(.8, 1.9); g = greens[r.randint(4)]; cyl('trunk', .11, hgt, (x, y, hgt / 2), trunk, verts=16)
        if r.rand() < .55: sphere(r.uniform(.55, .95), (x, y, hgt + .5), g)
        else: cone(r.uniform(.6, .85), 0, r.uniform(1.6, 2.4), (x, y, hgt + .9), g)
    for k in range(26): sd = 1 if k % 2 else -1; sphere(r.uniform(5, 9), (sd * r.uniform(23, 40), -95 + k * 3.3 + r.uniform(-2, 2), -2.0), greens[0] if k % 3 else greens[3], (1, 1, .62))
    for k in range(16):
        x, y, z = (1 if k % 2 else -1) * r.uniform(7, 26), -75 + k * 5.2, r.uniform(9, 16)
        for j in range(5): sphere(r.uniform(.9, 1.6), (x + (j - 2) * 1.2, y, z + r.uniform(-.2, .5)), white, (1, .8, .8)).visible_shadow = False
    # ---- zweites rotes Auto fährt voraus ----
    car2, w2 = dup(E['car']); car2.rotation_mode = 'XYZ'; Q += [car2] + w2
    STOP = [ry2l(c_ + 6.3) for c_ in CY[:5]] + [ry2l(CY[5] - 3.4)]
    def car2l(t):
        l = STOP[0] - 9 * (1 - s5(15.6, 17.2, t))
        for i in range(5): l += (STOP[i + 1] - STOP[i]) * s5(MV[i][0] - .30, MV[i][1] - (.18 if i < 4 else .1), t)
        return l
    # ---- Strafzettel ----
    zm = [z[0].data for z in E['ZT'] if z[0].data.vertices[6].co.z > 0][:14]
    def ticket(k=1., me=None): o = link(bpy.data.objects.new('zz', me or zm[r.randint(len(zm))])); o.scale = (k,) * 3; Q.append(o); return o
    big = Image.new('RGB', (900, 1380), (255, 152, 34)); d = ImageDraw.Draw(big); F8 = lambda n_: ImageFont.truetype(f'{D}/font_IT800.ttf', n_); F6 = lambda n_: ImageFont.truetype(f'{D}/font_IT600.ttf', n_); ink = (24, 26, 32)
    d.rectangle([0, 0, 900, 235], fill=ink); d.text((450, 120), 'STRAFZETTEL', font=F8(116), fill=(255, 255, 255), anchor='mm'); d.text((70, 330), 'KENNZEICHEN', font=F6(62), fill=ink, anchor='lm'); d.rounded_rectangle([64, 390, 836, 640], 26, fill=(255, 250, 240)); 
    d.text((70, 745), 'VERSTOSS', font=F6(56), fill=ink, anchor='lm'); d.text((830, 745), 'Parken', font=F8(62), fill=ink, anchor='rm'); d.text((70, 850), 'ORT', font=F6(56), fill=ink, anchor='lm'); d.text((830, 850), 'New York', font=F8(62), fill=ink, anchor='rm')
    for q in range(3): d.rectangle([70, 950 + q * 62, 830 - (q % 2) * 190, 966 + q * 62], fill=(150, 80, 12))
    rb_ = np.random.RandomState(4); x = 80
    while x < 810: w_ = int(rb_.choice([6, 10, 16])); d.rectangle([x, 1170, x + w_, 1320], fill=ink); x += w_ + int(rb_.choice([6, 9, 14]))
    hm = bpy.data.materials.new('heldz'); nt, bb = nodes(hm); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img_to_blender(np.asarray(big) / 255., 'hz'); nt.links.new(tx.outputs[0], bb.inputs['Base Color']); bb.inputs['Roughness'].default_value = .6
    def paper(W, H, cu, m):
        n = 15; v = [((b_ - .5) * W, (a / (n-1) - .5) * H, cu * math.sin(a / (n-1) * math.pi)) for a in range(n) for b_ in range(2)]; me = bpy.data.meshes.new('pap'); me.from_pydata(v, [], [(2*a, 2*a+1, 2*a+3, 2*a+2) for a in range(n-1)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', (l.vertex_index % 2, (l.vertex_index // 2) / (n-1))) for l in me.loops]; me.polygons.foreach_set('use_smooth', np.ones(n-1, bool)); me.materials.append(m); return me
    HW, HH = .88, .88 * 1380 / 900; hero = ticket(1., paper(HW, HH, .05, hm)); rm = mat('rm', '#ff1f2d', .4, emit=1.2); fr = link(bpy.data.objects.new('fr', None)); fr.parent = hero; fr.location = (0, (.5 - 515 / 1380) * HH, .062); bw, bh = 772 / 900 * HW, 250 / 1380 * HH
    for sz, lo in (((bw + .06, .034, .012), (0, bh/2, 0)), ((bw + .06, .034, .012), (0, -bh/2, 0)), ((.034, bh, .012), (bw/2, 0, 0)), ((.034, bh, .012), (-bw/2, 0, 0))): box('fr', sz, lo, rm, 0).parent = fr
    Q.append(fr); wipe = ticket(1., paper(1.7, 2.9, .05, bpy.data.materials['zettel'])); wipe.parent = cam
    STR = [(ticket(1.15), r.uniform(-1.5, 1.5), 10.55 + .085 * k, r.uniform(-1.6, 1.6), r.uniform(1.3, 3.2), r.uniform(0, 6.28, 3)) for k in range(16)]
    def spread(n, lo, hi, dmin):      # Punkte mit Mindestabstand
        P = []
        for _ in range(n):
            q = max((r.uniform(lo, hi) for _ in range(60)), key=lambda q: min([np.linalg.norm(q - u) for u in P] or [9])); P.append(q)
        return P
    ST1 = [(ticket(1.1), *q, r.uniform(3.2, 4.8), r.uniform(0, 6.28, 4), r.uniform(1., 2.2, 3)) for q in spread(64, np.array([-2.3, -5.0, 1.2]), np.array([2.3, -1.0, 9.0]), .5)]
    ST2 = [(ticket(1.1), q[0], q[1], 12.9 + q[2], r.uniform(2.6, 3.6), r.uniform(0, 6.28, 4), r.uniform(.8, 1.7, 3)) for q in spread(44, np.array([-3.2, 1.3, 0.]), np.array([3.2, 3.8, 3.0]), .5)]
    ST3 = [(ticket(1.1), q[0], CY[0] + q[1], TC + (q[2] - 1.4) / 3.4, r.uniform(3.0, 3.8), r.uniform(0, 6.28, 4), r.uniform(1., 2.2, 3)) for q in spread(15, np.array([-2.2, -5.6, 0.]), np.array([2.2, -3.5, 3.4]), .5)]
    # auf das unsichtbare Auto: Dach, Haube, Heck, Boden (Auto-Koordinaten)
    GZ = []; loc = [(-.70, .55, .92), (-.70, -.60, .92), (.02, -.55, 1.40), (.05, .42, 1.40), (-.28, -.50, 1.345), (.27, -.42, 1.35), (-.22, .20, 1.345), (.28, .28, 1.35), (.0, -.12, 1.365), (-.40, 1.02, .872), (.36, 1.00, .872), (.0, 1.06, .885), (-.42, -1.08, .872), (.38, -1.08, .872), (.02, -1.10, .885)]
    for k, q in enumerate(loc): GZ.append((ticket(1.0), GM @ Vector((q[0], q[1], q[2])), 22.45 + .13 * k * 1.0 + r.uniform(0, .05), ghost.rotation_euler.z + r.uniform(-.5, .5), r.uniform(3.0, 4.2), r.uniform(0, 6.28, 4), r.uniform(1., 2., 3)))
    for q in spread(30, np.array([-2.3, -3.6, 0.]), np.array([2.3, -.6, 2.4]), .4):
        g_ = GM.inverted() @ Vector((q[0], y1 + q[1], 0))
        if abs(g_.x) < 1.15 and abs(g_.y) < 1.75: continue
        GZ.append((ticket(1.0), Vector((q[0], y1 + q[1], .062 + .004 * len(GZ) / 40)), 22.7 + q[2], r.uniform(0, 6.28), r.uniform(3.0, 4.2), r.uniform(0, 6.28, 4), r.uniform(1., 2., 3)))
    kb_, kf, _, _ = platemesh('knalb', 'KN', C.BW * 1.12, C.BH * 1.12); kb_.rotation_euler = (math.pi/2, 0, math.pi); kb_.location = (0, C.BD * 1.9 / 2 + .018 * kf, 0); kb_.parent = B[-1]
    # ---- Licht für Tag und Nacht ----
    sun = bpy.data.lights['sun']; frl = bpy.data.lights['fr']; bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); SKY = np.array(srgb('#7cc8ff')); NSKY = np.array(srgb('#1a2a78'))
    night = lambda t: s5(37.55, 39.0, t) * (1 - s5(44.35, 46.0, t))
    HL = next(n for n in lampm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    def state(t):      # Werte ohne Bewegungsunschärfe: Licht, Leuchten, Durchsichtigkeit
        n = night(t); bg.inputs[0].default_value = SKY * (1 - n) + NSKY * n; bg.inputs[1].default_value = lerp(.95, .20, n); sun.energy = lerp(3.6, .42, n); sun.color = (lerp(1, .50, n), lerp(.93, .66, n), lerp(.80, 1., n)); frl.energy = lerp(90, 4, n)
        JG.default_value = 6.5 * ss(38.95, 39.25, t) * (1 - ss(44.6, 45.6, t)) * (1 - .55 * ss(39.02, 39.07, t) * (1 - ss(39.07, 39.13, t))); fk = 1 - .93 * ss(43.50, 43.56, t) * (1 - ss(43.86, 43.98, t)); JG.default_value *= fk; LS.default_value = lerp(.35, 2.3, n) * lerp(1, fk, .75); HL.default_value = lerp(2.5, 9, n)
        for l in PL: l.energy = 15 * n * lerp(1, fk, .75)
        g_ = 1 - .90 * ss(20.95, 21.95, t); [setattr(i_, 'default_value', g_) for i_ in GF]
    # ---- Bewegung ----
    def fall(o, X, Y, z, a, ph, om, sway=.30, flat=True):
        k = cl((z - .06) / .9) if flat else 1.; q = min(a, 0) if False else a
        o.location = (X + sway * math.sin(om[0] * q * 2 + ph[0]) * k, Y + sway * math.sin(om[1] * q * 2 + ph[1]) * k, z); o.rotation_euler = ((.9 + .9 * math.sin(om[1] * q * 2.2 + ph[2])) * k, .8 * math.sin(om[2] * q * 2 + ph[3]) * k, ph[0] + q * om[0] * .6 * k)
    HOP = [(50.02 + .10 * i, .44, .50) for i in range(8)]
    def pose(t):
        th = t if t < TC else t - OFF; p0(th); cz = cam.location.copy(); cq = cam.rotation_quaternion.copy(); cf = cam.data.dof.focus_distance
        # BLANK: Sprung mit halber Drehung → KNALB
        if t < TC:
            b = B[-1]; u = cl((t - 12.62) / 1.12); H = 4 * 1.75 * u * (1 - u); yaw = math.pi * s5(.10, .90, u)
            if u > 0: b.location = b.location + Vector((0, 0, H)); b.rotation_quaternion = Euler((0, 0, yaw)).to_quaternion() @ b.rotation_quaternion
        for i, (a, d_, hh) in enumerate(HOP):
            u = cl((t - a) / d_)
            if 0 < u < 1: B[i].location = B[i].location + Vector((0, 0, 4 * hh * u * (1 - u)))
        # ---- Kamera ----
        if 6.35 < t < TC:
            an = -.24 * s5(6.4, 11.6, t) + .30 * s5(11.8, 15.9, t); di = 6.6 + .55 * s5(6.4, 8.6, t) + .75 * s5(11.7, 12.9, t) - 1.15 * s5(13.7, 15.93, t); hh = 3.1 + .15 * s5(6.4, 8.6, t) - .35 * s5(11.7, 12.9, t); tz = 2.0 - .72 * s5(7.2, 8.8, t) + 1.17 * s5(11.5, 12.8, t) - .45 * s5(13.5, 14.6, t)
            pos = LW(di * math.sin(an), -di * math.cos(an), hh); hv = s5(8.1, 8.8, t) * (1 - s5(10.5, 11.0, t)); look(cam, pos, LW(0, 0, tz), 0, LW(0, -.5, 1.1).lerp(LW(-.8, -3.6, 1.3), hv))
        elif t >= TC:
            y, z, p5 = CY[0] - 7.0, 3.2, 0.; yt = CY[0]; ys = 0; D_ = [c_ - 7.0 - .11 * (m_ - 16) for c_, m_ in zip(CY + [-1.05], MID)]; y = D_[0]; CT = CY + [0.]
            for i, (a, b_, up) in enumerate(MV): k = s5(a, b_, t); y += (D_[i + 1] - D_[i]) * k; z += up * ss(0, .30, k) * (1 - ss(.78, 1., k)); yt += (CT[i + 1] - CT[i]) * s5(a - .10, b_ - .22, t)
            y += .11 * (t - 16) + .35 * s5(30.6, 33.4, t) * (1 - s5(33.2, 34.42, t)); x = .42 * math.sin((t - 16.6) * .62) * (1 - s5(45.0, 47.0, t)) * (1 - .6 * s5(38.0, 39.4, t)); far = s5(49.75, 51.45, t)
            look(cam, (x, y, z), (x * .25, yt + .0, .80), 0, (0, yt, 1.3)); q0 = cam.rotation_quaternion.copy(); f0 = cam.data.dof.focus_distance; q0 = q0 if q0.dot(cq) > 0 else -q0
            cam.location = cam.location.lerp(cz, far); cam.rotation_quaternion = q0.slerp(cq, far); cam.data.dof.focus_distance = lerp(f0, cf, far)
        # ---- Strafzettel ----
        k1 = s5(7.85, 8.85, t); u = cl((t - 10.50) / 1.05); ue = u * u * (3 - 2 * u); hp = Vector((2.6, -4.2, 6.2)).lerp(Vector((-.88, -3.62, 1.06)), k1); hp += Vector((.05 * math.sin(t * 1.9), 0, .035 * math.sin(t * 2.6))) * k1
        if u > 0: hp = Vector((lerp(hp.x, .3, ue), lerp(hp.y, 2.3, ue), lerp(hp.z, .07, ue * ue) + 4 * 3.35 * ue * (1 - ue)))
        hero.location = LW(*hp) if t > 4 else (0, 0, -40); hero.rotation_euler = (lerp(lerp(1.9, 1.02, k1), .0, s5(.35, 1, u)) + .05 * math.sin(t * 2.2) * k1 * (1 - u) + 1.1 * math.sin(math.pi * u), .5 * (1 - k1) + .05 * math.sin(t * 1.6) * (1 - u), -la + .7 * (1 - k1) + 1.2 * ue)
        kr = ss(9.46, 9.62, t); fr.scale = (lerp(.001, 1, kr) * (1 + .35 * math.sin(math.pi * cl((t - 9.46) / .34)) + .06 * math.sin(math.pi * cl((t - 9.96) / .3))),) * 3 if kr > 0 else (.001,) * 3
        for o, a, t0, tx_, ty_, ph in STR:
            u = cl((t - t0) / .95); v = u * u * (3 - 2 * u); o.location = LW(lerp(a * 1.7, tx_, v), lerp(-7.9, ty_, v), lerp(.4, .06, v) + 4 * 3.1 * v * (1 - v)); o.rotation_euler = (5.0 * v * (1 - v) + ph[0] * (1 - v), 2.2 * math.sin(3 * v + ph[1]) * (1 - v), ph[2] + 2 * v)
        for o, a, f_, hc, v, ph, om in ST1: L_ = LW(a, f_, 0); fall(o, L_.x, L_.y, hc + v * (TC - t), t, ph, om, .28, False)
        for o, a, f_, tl_, v, ph, om in ST2: L_ = LW(a, f_, 0); z = max(.05, .05 + v * (tl_ + 1.6 - t)); fall(o, L_.x, L_.y, z, min(t, tl_ + 1.6), ph, om, .30)
        for o, a, yy, tl_, v, ph, om in ST3: z = max(.055, .055 + v * (tl_ + .55 - t)); fall(o, a, yy, z, min(t, tl_ + .55), ph, om, .28)
        for o, g_, tl_, yw, v, ph, om in GZ:
            a = max(0., tl_ + .5 - t); k = cl(a * v / 1.1); k = k * k * (3 - 2 * k); o.location = (g_.x + .32 * k * math.sin(om[0] * a * 2 + ph[0]), g_.y + .32 * k * math.sin(om[1] * a * 2 + ph[1]), g_.z + v * a); o.rotation_euler = ((.8 + .9 * math.sin(om[1] * a * 2.2 + ph[2])) * k, .8 * math.sin(om[2] * a * 2 + ph[3]) * k, yw + a * om[0] * .8)
        if t >= TC:
            for o in [hero] + [q[0] for q in STR + ST1 + ST2]: o.location.z = -40
        wy = 1.98 - 3.96 * cl((t - (TC - .30)) / .58, -3, 4); wipe.location = (.03, wy, -.75); wipe.rotation_euler = (.10 * wy, 0, .05 * wy)
        # ---- Inseln ----
        u = 1 - (1 - cl((t - 15.9) / 1.75)) ** 3; lxp = lerp(8.4, .25, u); limo.location = (lxp, CY[0] - 2.05, .055); limo.rotation_euler = (0.0, 0, math.pi/2); [setattr(o, 'rotation_euler', (lxp / rd, math.pi/2, 0)) for o, rd in LW_]
        u = 1 - (1 - cl((t - 26.0) / 1.35)) ** 3; txp = lerp(-7.6, -1.45, u); truck.location = (txp, CY[2] - 1.35, .055); truck.rotation_euler = (0, 0, -math.pi/2); [setattr(o, 'rotation_euler', (-txp / rd / .70, math.pi/2, 0)) for o, rd in TW]
        u = s5(27.75, 28.75, t); hb_ = 0 if not 28.4 < t < 28.8 else .22 * math.sin(math.pi * (t - 28.4) / .4); boat.location = (lerp(.90, .80, s5(26.2, 29.6, t)), CY[2] - 2.80, .075 + .02 * math.sin(t * 3.1) + hb_); boat.rotation_euler = (.03 * math.sin(t * 2.3), .035 * math.sin(t * 2.7 + 1), .10 * math.sin(t * .9))
        for o, X, Y, z0, v, ph, am in FL: o.location = (X + am * math.sin(1.7 * t + ph[0]), Y + am * math.sin(1.3 * t + ph[1]), z0 - v * (t - 29.4))
        for o, X, Y, z0, v, ph, am in PE: o.location = (X + am * math.sin(1.9 * t + ph[0]) + .12 * (t - 41), Y + am * math.sin(1.4 * t + ph[1]), z0 - v * (t - 37.6)); o.rotation_euler = (2.1 * t + ph[0], 1.7 * t + ph[1], ph[2])
        up = math.radians(27); an = up
        for h_, pr in ((34.47, .34), (34.81, .20), (35.15, .20)):
            if t < h_ and t > h_ - pr: an = up * (1 - ((t - h_ + pr) / pr) ** 2.2); break
            if h_ <= t < h_ + .14: an = up * ((t - h_) / .14) ** .8 if h_ < 35.1 else math.radians(5) * math.sin(math.pi * (t - h_) / .14); break
        if t >= 35.29: an = 0
        gav.rotation_euler = (0, an, 0)
        for o, X, Y, vx, vy, vz, yw, nn in CO:
            a = max(0., t - 35.15); T_ = 2 * vz / 19.; u = cl(a / T_); o.location = (X + vx * T_ * u, Y + vy * T_ * u, .085 + vz * T_ * u - 9.5 * (T_ * u) ** 2) if a > 0 else (GX, GY, -.4); o.rotation_euler = (math.pi * 2 * nn * u, 0, yw)
        for o, X, Y, z, tl_, yw in TW7:
            a = max(0., tl_ - t); e = max(0., t - 49.82 - .010 * (C0 + 48 * CD - tl_) / CD); o.location = (X, Y, z + 13 * a + 26 * e * e); o.rotation_euler = (.5 * min(a * 13, 1) * math.sin(a * 9 + yw), .5 * min(a * 13, 1) * math.cos(a * 8 + yw), yw)
        l = car2l(t); X, Y, an = rp(l); car2.location = (X, Y, .035); car2.rotation_euler = (0, 0, -an); [setattr(o, 'rotation_euler', (-l / .31, math.pi/2, 0)) for o in w2]
    pose.state = state; pose.mov = B + [E['car'], cam] + E['WH'] + [z[0] for z in E['ZT']] + Q; pose.cam = cam; return pose
def bake(pose, f0, f1):
    """Lagen von f0−1 bis f1+1 als lineare Schlüsselbilder (nur Kanäle, die sich ändern)"""
    F = list(range(f0 - 1, f1 + 2)); N = len(F); M = pose.mov; L = np.zeros((len(M), N, 3)); R = [None] * len(M); SC = {}; FD = np.zeros(N); t0 = time.time(); quat = [o.rotation_mode == 'QUATERNION' for o in M]; prev = {}
    for j, f in enumerate(F):
        pose(f / 30)
        for i, o in enumerate(M):
            if j == 0: quat[i] = o.rotation_mode == 'QUATERNION'; R[i] = np.zeros((N, 4 if quat[i] else 3))
            L[i, j] = o.location; q = o.rotation_quaternion if quat[i] else o.rotation_euler; a = np.array(q)
            if quat[i] and j and a @ R[i][j - 1] < 0: a = -a
            R[i][j] = a
            if o.name.startswith('fr'): SC.setdefault(i, np.zeros((N, 3)))[j] = o.scale
        FD[j] = pose.cam.data.dof.focus_distance
    def put(id_, path, arr, k=None):
        for q in range(arr.shape[1]):
            if np.ptp(arr[:, q]) < 1e-7: continue
            if id_.animation_data is None: id_.animation_data_create()
            if id_.animation_data.action is None: id_.animation_data.action = bpy.data.actions.new(id_.name)
            fc = id_.animation_data.action.fcurve_ensure_for_datablock(id_, path, index=q); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([F, arr[:, q]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', np.ones(N, int)); fc.update()
    for i, o in enumerate(M): put(o, 'location', L[i]); put(o, 'rotation_quaternion' if quat[i] else 'rotation_euler', R[i]); (i in SC) and put(o, 'scale', SC[i])
    put(pose.cam.data.dof, 'focus_distance', FD[:, None]) if False else None; pose.fd = dict(zip(F, FD)); print('Schlüsselbilder', N, 'in', round(time.time() - t0, 1), 's', flush=True)
if __name__ == '__main__':      # voll.py <breite> <spp> <ordner> f0 f1 [schritt]   |   voll.py <breite> <spp> <ordner> still t1 t2 …
    w, spp, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True); t0 = time.time(); pose = build(w, round(w * 16 / 9), spp); S = bpy.context.scene; print('Aufbau', round(time.time() - t0, 1), 's, Objekte', len(bpy.data.objects), flush=True); S.render.motion_blur_shutter = .5
    if sys.argv[4] == 'still':
        for q in sys.argv[5:]: t = float(q); pose(t); pose.state(t); bpy.context.view_layer.update(); print('T', q, round(render(f'{D}/{out}/t{t:05.2f}.png'), 1), flush=True)
    else:
        a, b = int(sys.argv[4]), int(sys.argv[5]); st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; todo = [f for f in range(a, b, st) if not (os.path.exists(f'{D}/{out}/f{f:04d}.png') and os.path.getsize(f'{D}/{out}/f{f:04d}.png') > 5000)]
        if todo:
            bake(pose, todo[0], todo[-1])
            for f in todo: S.cycles.seed = f % 97 + 1; S.render.use_motion_blur = f not in (FC - 1, FC); S.frame_set(f); pose.cam.data.dof.focus_distance = pose.fd[f]; pose.state(f / 30); print('F', f, round(render(f'{D}/{out}/f{f:04d}.png'), 1), flush=True)
