"""Müllwagen: dreiachsiger Hecklader (9 m lang, 2,5 m breit, 3,4 m hoch) mit Schüttung, Tonne und Müllwerker auf dem Trittbrett. Orange und gebrochenes Weiß, kein Rot außer den kleinen Bremslichtern.
Bauweise wie die übrigen Fahrzeuge: Schnauze nach −y, Räder auf z = 0; in der Stadt steht er um 90° gedreht, fährt also nach +x. Zur Kamera zeigt damit seine Seite −x.
    W = Muellwagen()        baut alles;  W.pose(t)  stellt Ort, Räder, Federung, Schüttung, Lichter für die Videozeit t
    wagen_ort(t) → (x, y, z)  Mitte des Wagens (für die Kamerafahrt)
Fahrt: anfahren ab zeit.MUELL_LOS, vor dem Krankenhaus langsamer rollen, kurz nach zeit.STRASSE scharf bremsen (Schnauze taucht ein und wippt nach). Im Rückwärtslauf (zeit.STRASSE_ZUR) läuft dieselbe Fahrt rückwärts."""
from umfeld import *
import zeit
LANG, RAD = 9.0, .50
VA, HA1, HA2 = -3.15, .72, 2.07                     # Achsen (y; Schnauze bei −4,5)
SPUR = 53.15                                        # y der Fahrspur in der Stadt (rechte Spur, Fahrtrichtung +x)
XSTART, XHALT = -14.1, 14.25 - 3.15                 # Mitte des Wagens am linken Rand und im Stand: Vorderräder 0,45 m vor der Kante bei x = 14,7
OR = lambda: farbe('#dc7f1c', .30, 0, .9, .05)      # gedecktes Orange
WE = lambda: farbe('#efe9da', .34, 0, .7, .04)      # gebrochenes Weiß
DK = lambda: farbe('#232628', .6)
GR = lambda: farbe('#5b6165', .5, .3)
AL = lambda: farbe('#c3c8ca', .32, .85)
AL2 = lambda: farbe('#8d9498', .42, .8)
GL = lambda: farbe('#0f161a', .06, 0, 1.)
GE = lambda: farbe('#e9b91e', .4, 0, .4)

# ====================================================================== Helfer
def fase(n, bm, m, b=.04, seg=2, wahl=None):
    """Körper mit gebrochenen Kanten; wahl(Kante) → nur diese Kanten"""
    if b: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if wahl is None or wahl(e)], offset=b, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); n.add([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], m); bm.free(); return n
def profil(P, x0, x1):
    """Seitenriss [(y, z), …] entlang x ausgezogen, auch nicht konvex"""
    bm = bmesh.new(); A = [bm.verts.new((x0, y, z)) for y, z in P]; B = [bm.verts.new((x1, y, z)) for y, z in P]; k = len(P); bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], B[i], B[(i + 1) % k], A[(i + 1) % k])) for i in range(k)]; return bm
def rund(n, size, loc, m, b=.05, seg=3): return fase(n, bm_quader([loc[i] - size[i] / 2 for i in range(3)], [loc[i] + size[i] / 2 for i in range(3)]), m, b, seg)
def schrift(text, h, m, tief=.012, datei='font_IT800.ttf', sperren=1.03):
    """Schrift als Netz, Mitte im Ursprung, Versalhöhe h, in der x-z-Ebene, von −y aus lesbar"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.font = bpy.data.fonts.load(f'{D}/{datei}', check_existing=True); c.size = h / .73; c.extrude = tief / 2; c.resolution_u = 4; c.space_character = sperren; q = link(bpy.data.objects.new('t', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
    v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 0] -= (v[:, 0].min() + v[:, 0].max()) / 2; v[:, 1] -= h / 2; me.vertices.foreach_set('co', np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).astype(np.float32).ravel()); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update(); setort(me); return me
def lampe(name, c):
    """Leuchtfläche mit eigenem Material, deren Stärke sich in pose() ändert"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = .25; b.inputs['Emission Color'].default_value = srgb(c); b.inputs['Emission Strength'].default_value = .2; return m, b.inputs['Emission Strength']
def warnstreifen():
    """schräge Streifen Orange und Weiß (Warnmarkierung am Heck)"""
    im = Image.new('RGB', (880, 88), '#f4f1e8'); d = ImageDraw.Draw(im); [d.polygon([(x, 88), (x + 62, 88), (x + 62 + 88, 0), (x + 88, 0)], fill='#e07d12') for x in range(-140, 900, 124)]; return bildmat('muell_warn', im, .4, .3)

# ====================================================================== Räder
def rad_netz_lkw(doppelt=False):
    """Lkw-Rad mit Lochfelge, Achse entlang x durch den Ursprung, Außenseite −x (die andere Seite wird gedreht). doppelt = Zwillingsreifen mit tiefer Schüssel"""
    n = Netz('rad'); gu, fe, na = farbe('#1a1b1d', .85), farbe('#cfd3d4', .32, .8), farbe('#565c60', .4, .7); r = RAD
    for x0, x1 in (((-.15, .13), (.17, .45)) if doppelt else ((-.15, .15),)):
        n.dreh([(r * .60, x0), (r * .90, x0), (r * .97, x0 + .02), (r, x0 + .05), (r, x1 - .05), (r * .97, x1 - .02), (r * .90, x1), (r * .60, x1)], (0, 0, 0), gu, 44, (1, 0, 0)); [n.ring(r * .999, (x0 + (x1 - x0) * q, 0, 0), farbe('#0d0e0f', .9), .007, 44, 4) for q in (.26, .5, .74)]
        for i in range(36): a = i * TAU / 36; [n.box((.045, .022, .012), (x, r * math.cos(a), r * math.sin(a)), farbe('#0d0e0f', .9), 0, (a - math.pi / 2, 0, 0)) for x in (x0 + .035, x1 - .035)]
    xa = -.15; t = .11 if doppelt else -.035; n.dreh([(r * .61, .0), (r * .62, -.012), (r * .57, -.012), (r * .54, .02), (r * .52, t), (r * .24, t), (r * .22, t - .05), (r * .17, t - .06), (0, t - .06)], (xa, 0, 0), fe, 36, (1, 0, 0)); n.zyl((xa + t + .012, 0, 0), (.12, 0, 0), r * .60, DK(), 24)
    for i in range(10): a = i * TAU / 10; n.zyl((xa + t - .022, r * .275 * math.cos(a), r * .275 * math.sin(a)), (xa + t + .01, r * .275 * math.cos(a), r * .275 * math.sin(a)), .017, na, 8); b = a + TAU / 20; n.zyl((xa + t - .003, r * .42 * math.cos(b), r * .42 * math.sin(b)), (xa + t + .01, r * .42 * math.cos(b), r * .42 * math.sin(b)), .035, farbe('#0d0e0f', .9), 12)
    return setort(n.netz())

# ====================================================================== Wagen
def aufbau(L):
    """alles, was auf den Federn sitzt. L = Dict der regelbaren Lampen"""
    n = Netz('muellwagen'); o_, w_, dk, gr, al, al2, gl, ge = OR(), WE(), DK(), GR(), AL(), AL2(), GL(), GE()
    # ---- Rahmen, Tanks, Unterfahrschutz
    [n.box((.10, 8.0, .26), (q * .42, .02, .84), dk) for q in (-1, 1)]; [n.box((.84, .10, .18), (0, y, .84), dk) for y in (-3.9, -2.2, -.6, 1.4, 3.1)]; n.box((.7, 1.3, .55), (0, -3.1, 1.0), dk, .05); [n.zyl((-.95, y, RAD), (.95, y, RAD), .075, dk, 12) for y in (VA, HA1, HA2)]; n.zyl((0, -2.3, .72), (0, 1.9, .60), .055, al2, 12)
    for q in (-1, 1):
        rund(n, (.46, 1.05, .50), (q * .98, -1.72, .74), al if q < 0 else dk, .06); [n.box((.475, .05, .515), (q * .98, y, .74), al2, .01) for y in (-2.02, -1.42)]; n.zyl((q * 1.0, -2.10, .98), (q * 1.0, -2.10, 1.04), .055, dk, 14)
        [n.zyl((q * .98, -1.05, z), (q * .98, -.42, z), .105, al2, 16) for z in (.62, .86)]; [n.box((.04, 2.05, .09), (q * 1.215, -1.08, z), al, .012) for z in (.52, .78)]; [n.box((.10, .05, .42), (q * 1.16, y, .72), al2) for y in (-2.0, -1.1, -.18)]
        # Kotflügel der Hinterachsen
        for y in (HA1, HA2):
            A = np.linspace(.18 if y == HA2 else .52, math.pi - (.18 if y == HA1 else .52), 13); P = [(y + .60 * math.cos(a), RAD + .60 * math.sin(a)) for a in A]; Q = [(y + .575 * math.cos(a), RAD + .575 * math.sin(a)) for a in A]; [n.prisma([P[i], P[i + 1], Q[i + 1], Q[i]], min(q * .72, q * 1.235), max(q * .72, q * 1.235), dk, 'x') for i in range(12)]
        n.box((.50, .02, .34), (q * .98, HA2 + .64, .46), farbe('#17191a', .9)); n.box((.10, .10, .55), (q * .42, 4.05, .62), dk)
    # ---- Fahrerhaus: Radausschnitt ist echt ausgeschnitten
    rb = .63; A = np.linspace(math.pi * .985, math.pi * .02, 15); bg = [(VA + rb * math.cos(a), .52 + rb * math.sin(a)) for a in A]
    U = [(-4.40, .56), (-4.50, .74), (-4.50, 1.52), (-4.35, 2.66), (-4.20, 2.92), (-3.96, 3.02), (-2.70, 3.02), (-2.60, 2.92), (-2.60, .86)]; bo = [p for p in bg[::-1] if p[0] < -2.62]; K = U + bo + [(VA - rb, .52)]
    arch = {(round(y, 3), round(z, 3)) for y, z in bo}; fase(n, profil(K, -1.235, 1.235), o_, .055, 3, lambda e: not all((round(v.co.y, 3), round(v.co.z, 3)) in arch for v in e.verts) and max(v.co.z for v in e.verts) > .6)
    for q in (-1, 1): [n.prisma([(VA + (rb + .035) * math.cos(a), .52 + (rb + .035) * math.sin(a)), (VA + (rb + .035) * math.cos(b), .52 + (rb + .035) * math.sin(b)), (VA + (rb - .02) * math.cos(b), .52 + (rb - .02) * math.sin(b)), (VA + (rb - .02) * math.cos(a), .52 + (rb - .02) * math.sin(a))], q * 1.20 if q > 0 else -1.262, 1.262 if q > 0 else -1.20, dk, 'x') for a, b in zip(A, A[1:]) if VA + rb * math.cos(b) < -2.62]
    w = lambda s: (-4.50 + .15 * s, 1.52 + 1.14 * s); f = lambda t: (-.991 * t, .130 * t)
    def scheibe(x0, x1, s0, s1, m, t): a, b = w(s0), w(s1); g = f(t); n.flach([(x0, a[0] + g[0], a[1] + g[1]), (x1, a[0] + g[0], a[1] + g[1]), (x1 * .97, b[0] + g[0], b[1] + g[1]), (x0 * .97, b[0] + g[0], b[1] + g[1])], m)
    scheibe(-1.17, 1.17, -.02, .97, dk, .006); scheibe(-1.11, 1.11, .03, .92, gl, .011); [n.zyl((q, w(.03)[0] - .03, w(.03)[1]), (q + .52, w(.62)[0] - .03, w(.62)[1]), .010, dk, 6) for q in (-.85, .10)]; rund(n, (2.30, .34, .06), (0, -4.34, 2.80), dk, .02)       # Sonnenblende
    for q in (-1, 1):
        xa = q * 1.236; P = lambda Q, m, t=0.: n.flach([(xa + q * t, a, b) for a, b in Q], m); P([(-4.33, 1.50), (-3.02, 1.50), (-3.02, 2.62), (-4.20, 2.62)], dk, .002); P([(-4.24, 1.57), (-3.98, 1.57), (-3.98, 2.55), (-4.13, 2.55)], gl, .006); P([(-3.93, 1.57), (-3.09, 1.57), (-3.09, 2.55), (-3.93, 2.55)], gl, .006); P([(-2.90, 1.75), (-2.68, 1.75), (-2.68, 2.50), (-2.90, 2.50)], gl, .004)
        [n.box((.008, .016, c - b), (xa, y, (b + c) / 2), dk) for y, b, c in ((-2.965, 1.16, 2.70), (-4.36, .95, 1.55))]; n.box((.008, 1.40, .016), (xa, -3.66, 2.695), dk); n.box((.03, .20, .036), (xa + q * .014, -3.14, 1.38), al, .010); P([(-4.24, .98), (-3.90, .98), (-3.90, 1.36), (-4.24, 1.36)], dk, .003); P([(-4.20, 1.02), (-3.94, 1.02), (-3.94, 1.32), (-4.20, 1.32)], gl, .006)
        n.box((.012, 1.92, .10), (xa, -3.56, 1.445), w_, .004); [n.box((.05, .34, .03), (q * 1.215, -4.12, z), al2, .008) for z in (.60, .84)]; [n.zyl((q * 1.255, y, 1.55), (q * 1.255, y, 2.10), .013, dk, 8) for y in (-2.95,)]
        # Spiegel an zwei Armen, Weitwinkel darunter
        n.zug([(q * 1.16, -4.30, 2.64), (q * 1.42, -4.52, 2.64), (q * 1.44, -4.54, 2.52)], .016, dk, 8); n.zug([(q * 1.18, -4.40, 1.72), (q * 1.42, -4.52, 1.70), (q * 1.44, -4.54, 1.82)], .016, dk, 8); rund(n, (.20, .11, .50), (q * 1.44, -4.52, 2.28), dk, .035); rund(n, (.19, .10, .20), (q * 1.44, -4.52, 1.90), dk, .035); n.box((.16, .01, .44), (q * 1.44, -4.462, 2.28), al, .004)
        # Scheinwerfer, Blinker, Begrenzung
        rund(n, (.46, .10, .25), (q * .93, -4.475, .86), dk, .03); n.box((.20, .02, .16), (q * .85, -4.530, .86), licht('#fff3dc', 1.5), .012); n.box((.13, .02, .11), (q * 1.04, -4.530, .885), licht('#fff3dc', .8), .012); n.box((.13, .02, .035), (q * 1.04, -4.530, .79), L['blink'], .006); n.box((.02, .12, .05), (xa + q * .008, -2.80, 1.30), L['blink'], .008)
    rund(n, (1.74, .06, .42), (0, -4.490, 1.24), dk, .03); [n.box((1.62, .025, .035), (0, -4.525, 1.10 + i * .088), al2, .008) for i in range(4)]; rund(n, (2.46, .24, .30), (0, -4.42, .60), gr, .05); n.box((.54, .016, .12), (0, -4.545, .60), farbe('#f7f6f1', .4), .004); n.box((.50, .012, .016), (0, -4.553, .605), dk); [n.zyl((q * .62, -4.50, .60), (q * .62, -4.56, .60), .055, al2, 14) for q in (-1, 1)]
    # Dach des Fahrerhauses: Klimagerät, Lichtbalken mit Rundumleuchten, Horn
    rund(n, (1.0, .72, .13), (0, -3.10, 3.075), w_, .04); [n.box((.86, .03, .012), (0, -3.32 + i * .10, 3.145), al2) for i in range(5)]; n.box((2.02, .22, .05), (0, -3.98, 3.06), dk, .015); [n.zyl((q * .42, -3.78, 3.10), (q * .42, -4.16, 3.10), .028, al, 10, .06) for q in (-.35, .35)]
    for q, k in ((-1, 'rundum_a'), (1, 'rundum_b')): rundum(n, q * .84, -3.98, 3.085, L[k])
    # Ansaugrohr und Auspuff zwischen Fahrerhaus und Aufbau
    n.zug([(.98, -2.46, 1.0), (.98, -2.46, 3.05), (.98, -2.40, 3.20), (.98, -2.28, 3.24)], .065, al, 14); n.zyl((.98, -2.46, 1.35), (.98, -2.46, 2.45), .10, al2, 16); n.box((.24, .20, 1.5), (-.98, -2.46, 2.25), dk, .03); [n.box((.25, .03, .02), (-.98, -2.565, 1.65 + i * .10), al2) for i in range(12)]
    # ---- Aufbau (Müllbehälter): glatte, leicht gerundete Seiten, Rahmen vorn und hinten, Fußleiste
    def quer(k=0.):
        S = [(1.13 + k, 1.06 - k), (1.225 + k, 1.22), (1.25 + k, 1.45), (1.25 + k, 2.92)] + [(1.25 + k - .30 * (1 - math.cos(a)), 2.92 + (.42 + k) * math.sin(a)) for a in np.linspace(.2, math.pi / 2, 7)] + [(.45, 3.375 + k)]; return S + [(-x, z) for x, z in S[::-1]]
    n.prisma(quer(), -2.24, 2.22, w_, 'y'); [n.prisma(quer(k), a, b, o_, 'y') for a, b, k in ((-2.30, -2.17, .028), (2.06, 2.26, .032))]
    for q in (-1, 1):
        n.box((.05, 4.22, .17), (q * 1.255, -.06, 1.30), o_, .012); n.box((.035, 4.22, .05), (q * 1.268, -.06, 2.90), o_, .010); n.box((.02, 4.22, .022), (q * 1.284, -.06, 1.235), ge); [n.zyl((q * 1.262, y, 1.30), (q * 1.292, y, 1.30), .018, al2, 8) for y in np.linspace(-2.0, 1.88, 9)]; [n.box((.03, .11, .05), (q * 1.285, y, 1.355), L['seite'], .008) for y in (-1.9, -.2, 1.5)]
        [n.box((.010, .012, 1.44), (q * 1.252, y, 2.13), farbe('#c9c2b0', .5)) for y in (-2.10, 1.98)]
    [n.box((1.7, .035, .030), (0, y, 3.385), farbe('#d9d2c0', .5), .008) for y in np.linspace(-1.75, 1.65, 6)]; rund(n, (.62, .62, .07), (-.30, -.95, 3.40), al2, .02); n.zug([(-.44, -.95, 3.43), (-.44, -.95, 3.49), (-.16, -.95, 3.49), (-.16, -.95, 3.43)], .012, dk, 6); [n.zug([(q * .16 + .55, -2.10, 3.40), (q * .16 + .55, 2.35, 3.41), (q * .16 + .55, 2.75, 3.45)], .022, dk, 8) for q in (0, .35)]
    # ---- Heck mit Schüttung: zwei Wangen, Haube, Wanne; dazwischen offen
    W = [(2.28, 1.02), (2.28, 3.38), (3.35, 3.38), (3.76, 3.25), (4.16, 2.72), (4.38, 2.18), (4.40, 1.30), (4.22, 1.00), (3.90, .78), (2.75, .78)]
    for q in (-1, 1):
        fase(n, profil(W, min(q * 1.06, q * 1.25), max(q * 1.06, q * 1.25)), o_, .025, 2); n.prisma([(2.60, 1.30), (2.60, 1.42), (4.05, 1.42), (4.05, 1.30)], min(q * 1.25, q * 1.275), max(q * 1.25, q * 1.275), w_, 'x'); n.prisma([(3.02, .98), (3.02, 3.12), (3.10, 3.12), (3.10, .98)], min(q * 1.25, q * 1.28), max(q * 1.25, q * 1.28), farbe('#b9680f', .4), 'x')
        n.zyl((q * 1.17, 1.55, 3.36), (q * 1.17, 2.95, 3.44), .055, dk, 14); n.zyl((q * 1.17, 2.75, 3.435), (q * 1.17, 3.42, 3.455), .032, al, 12); [n.box((.10, .16, .14), (q * 1.17, y, z), al2, .02) for y, z in ((1.50, 3.36), (3.44, 3.44))]; n.zyl((q * 1.17, 2.27, 3.42), (q * 1.09, 2.27, 3.42), .06, al2, 14)      # Zylinder der Heckklappe
        rundum(n, q * 1.10, 3.50, 3.385, L['rundum_b' if q < 0 else 'rundum_a'], .8); rund(n, (.16, .05, .46), (q * 1.155, 4.405, 1.62), dk, .015); n.box((.12, .02, .14), (q * 1.155, 4.435, 1.76), L['brems'], .012); n.box((.12, .02, .10), (q * 1.155, 4.435, 1.62), L['blink'], .012); n.box((.12, .02, .09), (q * 1.155, 4.435, 1.50), licht('#ff2a16', .25), .012)
        n.zug([(q * 1.17, 4.30, 2.42), (q * 1.17, 4.52, 2.30), (q * 1.17, 4.56, 1.98), (q * 1.17, 4.44, 1.92)], .017, ge, 8)
    n.prisma([(2.28, 2.62), (2.28, 3.36), (3.34, 3.36), (3.73, 3.23), (4.08, 2.76), (3.98, 2.62)], -1.06, 1.06, o_, 'x'); in_ = farbe('#4d5356', .55, .6); n.box((2.12, .10, 1.65), (0, 2.34, 1.80), in_)
    Wa = [(2.40, 1.04), (2.80, .92), (3.40, .88), (3.90, .96), (4.22, 1.16), (4.38, 1.36)]; [n.prisma([a, b, (b[0], b[1] - .10), (a[0], a[1] - .10)], -1.06, 1.06, in_, 'x') for a, b in zip(Wa, Wa[1:])]; n.box((2.16, .10, .16), (0, 4.385, 1.27), o_, .02); n.box((1.98, .13, 1.02), (0, 3.10, 2.12), farbe('#6b7174', .45, .6), .02, (-.42, 0, 0)); [n.box((.05, .16, .98), (x, 3.04, 2.10), in_, 0, (-.42, 0, 0)) for x in (-.66, 0, .66)]      # Pressschild
    r = random.Random(3)
    for i, (x, y, z, s, c) in enumerate(((-.70, 3.72, 1.22, .30, '#3a4650'), (-.18, 3.80, 1.24, .33, '#e6e2d6'), (.36, 3.70, 1.20, .30, '#5e7a4a'), (.78, 3.85, 1.24, .27, '#3a4650'), (.06, 3.40, 1.24, .30, '#2f3a44'), (-.52, 3.35, 1.30, .28, '#d8c79a'))): n.dreh([(0, -.8 * s), (.7 * s, -.62 * s), (s, -.1 * s), (.86 * s, .42 * s), (.35 * s, .74 * s), (.12 * s, .82 * s), (.20 * s, 1.02 * s), (0, .98 * s)], (x, y, z + .10), farbe(c, .35, 0, .3), 14, (r.uniform(-.4, .4), r.uniform(-.4, .4), 1))   # Müllsäcke in der Wanne
    # Trittbretter mit Riffelblech, Haltegriffe, Kennzeichen, Warnstreifen
    for q in (-1, 1):
        n.box((.52, .50, .035), (q * .98, 4.74, .435), al2, .008); [n.box((.46, .02, .012), (q * .98, 4.55 + i * .063, .457), al, 0) for i in range(7)]; n.box((.54, .03, .06), (q * .98, 5.0, .430), ge, .008); [n.box((.04, .42, .09), (q * .98 + p, 4.62, .39), dk) for p in (-.2, .2)]; [n.box((.05, .06, .62), (q * .98 + p, 4.44, .70), dk) for p in (-.2, .2)]
        n.zug([(q * 1.08, 4.24, 1.60), (q * 1.08, 4.30, 1.47), (q * .74, 4.30, 1.47), (q * .74, 4.34, 1.36)], .018, ge, 8)
    n.box((.50, .02, .11), (-.40, 4.10, .93), farbe('#f7f6f1', .4), .004)
    return n
def rundum(n, x, y, z, m, s=1.): n.zyl((x, y, z), (x, y, z + .045 * s), .10 * s, DK(), 20); n.dreh([(.085 * s, 0), (.092 * s, .03 * s), (.088 * s, .13 * s), (.06 * s, .175 * s), (0, .185 * s)], (x, y, z + .045 * s), m, 20)
def schuettung():
    """Kamm mit Armen und eingehängter Tonne; Drehachse = Ursprung (am Wagen bei y 4,46, z 1,55)"""
    n = Netz('schuettung'); al2, dk, ge = AL2(), DK(), GE(); X0 = .36; [n.box((.07, .10, .62), (X0 + p, .06, -.28), ge, .015) for p in (-.36, .36)]; n.box((.86, .07, .16), (X0, .10, -.36), al2, .015); [n.box((.045, .05, .12), (X0 - .33 + i * .11, .13, -.26), al2, .010, (-.25, 0, 0)) for i in range(7)]; n.zyl((X0 - .42, 0, 0), (X0 + .42, 0, 0), .04, dk, 12); n.zyl((X0 - .1, .02, -.58), (X0 + .1, .02, -.58), .05, dk, 12)
    g, d_ = farbe('#4b545a', .5), farbe('#3c444a', .5); alt = n.X; n.X = lage((X0, .50, -1.32)); T = [(.21, -.24, .10), (.28, -.29, .92)]; V = [(sx * b, (y0 if sy < 0 else -y0 * .98), z) for b, y0, z in T for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fase(n, bm_konvex(V), g, .035, 2); n.box((.64, .05, .07), (0, -.31, .90), g, .015); n.box((.62, .66, .05), (0, 0, .965), d_, .02); n.box((.52, .50, .03), (0, .0, 1.0), d_, .012); n.zyl((-.26, .37, .95), (.26, .37, .95), .019, d_, 10); [n.box((.05, .10, .06), (q * .26, .33, .94), d_, .01) for q in (-1, 1)]
    [n.box((.03, .02, .60), (q * .13, -.288 + .0, .52), d_, .006, (.06, 0, 0)) for q in (-1, 0, 1)]; [n.zyl((q * .24, .30, .10), (q * .31, .30, .10), .10, farbe('#1c1e20', .8), 18) for q in (-1, 1)]; n.zyl((-.30, .30, .10), (.30, .30, .10), .016, al2, 8); n.X = alt; return n
def werker():
    """Müllwerker auf dem Trittbrett: orange Arbeitskleidung mit hellen Streifen, Hände am Griff"""
    me = bpy.data.meshes.get('muellwerker')
    if me: return me
    me = figuren._netz('p3', 'w3').copy(); me.name = 'muellwerker'; _, c, _, _ = figuren._daten('p3'); h = figuren.punkte('p3', 'steht')[:, 2]; c = c.copy(); alt = np.round(c * 1e5).astype(np.int64); f = lambda q: (np.array(hexrgb(q)) / 255.) ** 2; o, s = f('#ee8a1c'), f('#e9e8df')
    for q in np.unique(alt, axis=0):
        i = (alt == q).all(1); a, b = h[i].min(), h[i].max()
        if b < .10: c[i] = f('#22262a')
        elif b < 1.12 or (a > .80 and b < 1.57): c[i] = o
    st = ((h > 1.00) & (h < 1.06)) | ((h > 1.26) & (h < 1.32)) | ((h > .30) & (h < .37)); c[st & (np.abs(c - o).sum(1) < 1e-6)] = s
    me.color_attributes['Col'].data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel()); me.update(); return me

# ====================================================================== Fahrt
TB = zeit.STRASSE - zeit.MUELL_LOS + .12; TH = TB + .80; TE = TH + 1.7         # Bremsbeginn, Stillstand, Ruhe (Sekunden seit dem Losfahren)
KARTE = zeit.Karte([(zeit.MUELL_LOS, 0.), (zeit.MUELL_LOS + TE, TE)], zeit.STRASSE_ZUR)
_DT = .004
def _fahrt():
    """Weg (m) und Nickwinkel (rad) über der Fahrzeit, einmal aufsummiert. Tempo: weich an, zügig durch das Bild, vor dem Krankenhaus langsam, dann scharfe Bremsung"""
    T = np.arange(0, TE + _DT, _DT); q = np.array([(s5(0, 1.75, t) * (1 - .46 * ss(.42 * TB, .82 * TB, t))) * (1 - ss(TB, TH, t) ** .92) for t in T]); w = np.concatenate([[0], np.cumsum((q[1:] + q[:-1]) / 2 * _DT)]); k = (XHALT - XSTART) / w[-1]; w *= k; a = np.gradient(q * k, _DT)
    x = v = 0.; om, ze = TAU * 1.22, .24; N_ = []
    for i, t in enumerate(T): ziel = -.0047 * a[i] if a[i] < 0 else -.0050 * a[i]; v += (om * om * (ziel - x) - 2 * ze * om * v) * _DT; x += v * _DT; N_.append(x * (1 - ss(TE - .9, TE, t)))
    return T, w, np.array(N_), q * k
_T, WEG, NICK, TEMPO = _fahrt()
def _wert(A, tau): return float(np.interp(tau, _T, A))
def wagen_ort(t): """Mitte des Wagens in Stadtkoordinaten"""; return (XSTART + _wert(WEG, KARTE(t)), SPUR, -.06)

class Muellwagen:
    def __init__(s):
        s.S = {}; L = {}
        for k, c in (('rundum_a', '#ff9a1a'), ('rundum_b', '#ff9a1a'), ('brems', '#e8261a'), ('blink', '#ff9a30'), ('seite', '#ffae4a')): L[k], s.S[k] = lampe('mw_' + k, c)
        s.S['blink'].default_value = .35; s.S['seite'].default_value = .5; E = s.E = link(bpy.data.objects.new('muellwagen', None)); E.rotation_euler = (0, 0, math.pi / 2); F = s.F = link(bpy.data.objects.new('mw_feder', None)); F.parent = E; F.location = (0, 1.2, .9); vor = Matrix.Translation((0, -1.2, -.9))
        def teil(me, X=Matrix(), eltern=None): o = link(bpy.data.objects.new('mw', me)); o.parent = eltern or F; o.matrix_local = (vor @ X) if eltern is None else X; return o
        teil(setort(aufbau(L).netz())); t = schrift('MÜLLABFUHR', .56, farbe('#2a3236', .45, 0, .3));
        teil(t, lage((-1.262, -.055, 2.12), (0, 0, -math.pi / 2))); teil(t, lage((1.262, -.055, 2.12), (0, 0, math.pi / 2)))
        me = Flaeche('x', 4.440, 1).feld(-.98, .98, 1.205, 1.335, .003, warnstreifen()); teil(setort(me)); teil(werker(), lage((-.93, 4.84, .462)))
        s.K = teil(setort(schuettung().netz()), lage((0, 4.46, 1.55))); s.K.rotation_mode = 'XYZ'; s.R = []; rn = {d: rad_netz_lkw(d) for d in (False, True)}
        for y, d in ((VA, False), (HA1, True), (HA2, True)):
            for q in (-1, 1): a = link(bpy.data.objects.new('mw_achse', None)); a.parent = E; a.location = (q * (1.08 if not d else 1.06), y, RAD); a.rotation_euler = (0, 0, 0 if q < 0 else math.pi); r = link(bpy.data.objects.new('mw_rad', rn[d])); r.parent = a; s.R.append((r, q))
        s.alt = None
    def pose(s, t):
        tau = KARTE(t); vorwaerts = t <= zeit.STRASSE_ZUR[0]; LO = zeit.MUELL_LOS
        if s.alt != tau:
            s.alt = tau; w = _wert(WEG, tau); s.E.location = (XSTART + w, SPUR, -.06); s.F.rotation_euler = (_wert(NICK, tau), 0, 0)
            for r, q in s.R: r.rotation_euler = (q * -w / RAD, 0, 0)
        an = ss(LO - 1.6, LO - 1.0, t) * (1 - ss(zeit.STRASSE_ZUR[0] - .2, zeit.STRASSE_ZUR[0] + .5, t)); ph = (t - LO) * 1.9 * TAU          # Rundumleuchten nur, solange der Wagen arbeitet
        for k, p in (('rundum_a', 0.), ('rundum_b', math.pi)): s.S[k].default_value = .30 + an * 7.5 * max(0., math.sin(ph + p)) ** 5
        br = ss(TB - .03, TB + .05, tau) * (1 - .55 * ss(TH + .5, TH + 1.2, tau)) if vorwaerts else 0.; s.S['brems'].default_value = .22 + 6.5 * br
        k = ss(LO - 2.6, LO - 1.5, t) * (1 - ss(LO - .5, LO + 1.35, t)); s.K.rotation_euler = (2.25 * k + .10, 0, 0)                      # Schüttung: kippt die Tonne aus und senkt sie beim Losfahren ab
