# Kompaktbagger für die Baustelle (Station 5), frei erfunden und ohne Marke. Meter, x rechts, y vorn, z oben, Nullpunkt unter der Drehmitte.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python zeichen3/blender/baustelle.py
# Ergebnis: zeichen3/modelle/baustelle.glb, Knoten <teil>__<werkstoff>. Teile: uw Unterwagen, haus Oberwagen, ausl Ausleger, stiel Stiel, loef Löffel (die letzten drei mit ihrem Drehbolzen im Nullpunkt).
import bpy, bmesh, math, os
from mathutils import Vector as V, Matrix as M, Euler
PI = math.pi; HIER = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(HIER, '..', 'modelle'); os.makedirs(AUS, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); NETZ = {}; TEIL = 'uw'
def netz(mat):
    k = f'{TEIL}__{mat}'
    if k not in NETZ: NETZ[k] = bmesh.new()
    return NETZ[k]
def hinein(mat, bm, m=None):
    if m is not None: bm.transform(m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); netz(mat).from_mesh(me); bpy.data.meshes.remove(me)
def lage(p=(0, 0, 0), r=(0, 0, 0)): return M.Translation(V(p)) @ Euler(r, 'XYZ').to_matrix().to_4x4()
def fase(bm, r, seg=2, winkel=.35):
    if r <= 0: return
    e = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > winkel]
    bmesh.ops.bevel(bm, geom=e, offset=r, offset_type='OFFSET', segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
def kiste(mat, s, p, r=.012, rot=(0, 0, 0), seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(M.Diagonal((*s, 1))); fase(bm, min(r, min(s) * .45), seg); hinein(mat, bm, lage(p, rot))
def flaeche(mat, pts, h, ab, r=.012, seg=2, m=None):        # Umriss (a, b) → um h gezogen; ab bildet (a, b, c) in den Raum ab
    bm = bmesh.new(); u = [bm.verts.new((*q, 0)) for q in pts]; o = [bm.verts.new((*q, h)) for q in pts]; n = len(pts); bm.faces.new(u); bm.faces.new(o)
    for i in range(n): bm.faces.new((u[i], u[(i + 1) % n], o[(i + 1) % n], o[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); fase(bm, r, seg); hinein(mat, bm, ab if m is None else m @ ab)
def seite(mat, pts, x0, x1, r=.012, seg=2, m=None):         # Umriss (y, z), entlang x von x0 bis x1
    flaeche(mat, pts, x1 - x0, M(((0, 0, 1, x0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), r, seg, m)
def grund(mat, pts, z0, z1, r=.012, seg=2, m=None): flaeche(mat, pts, z1 - z0, M.Translation((0, 0, z0)), r, seg, m)   # Umriss (x, y), hochgezogen
def zyl(mat, r, a, b, seg=28, r2=None, f=.004):
    a, b = V(a), V(b); d = b - a; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    if f: fase(bm, min(f, d.length * .3, r * .4), 1, 1.0)
    hinein(mat, bm, M.Translation((a + b) / 2) @ V((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4())
def kugel(mat, r, p, s=(1, 1, 1), seg=20):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); hinein(mat, bm, M.Translation(V(p)) @ M.Diagonal((*s, 1)))
def glatt(P, n):                                            # Catmull-Rom durch die Punkte
    P = [V(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; A = []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        for k in range(n): t = k / n; A.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    return A + [P[-1]]
def rohr(mat, pts, r, seg=10, n=8, weich=True):
    P = glatt(pts, n) if weich else [V(p) for p in pts]; bm = bmesh.new(); R = []; u = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if u is None: u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((0, 1, 0))).normalized()
        u = (u - d * u.dot(d)).normalized(); w = d.cross(u); R.append([bm.verts.new(p + (u * math.cos(2 * PI * k / seg) + w * math.sin(2 * PI * k / seg)) * r) for k in range(seg)])
    for a, b in zip(R, R[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); hinein(mat, bm)
def rund(pts, r, n=5):                                      # Ecken eines Umrisses runden; r Zahl oder Liste
    A = []; k = len(pts)
    for i, p in enumerate(pts):
        q = r[i] if isinstance(r, (list, tuple)) else r; p = V(p).to_2d(); a = V(pts[i - 1]).to_2d() - p; b = V(pts[(i + 1) % k]).to_2d() - p
        if q <= 0: A.append(tuple(p)); continue
        w = a.angle(b); t = min(q / math.tan(w / 2), a.length * .48, b.length * .48); s, e = p + a.normalized() * t, p + b.normalized() * t
        for j in range(n + 1): u = j / n; A.append(tuple(s * (1 - u) ** 2 + p * 2 * u * (1 - u) + e * u * u))
    return A
def bolzen(x, y, z, r, b, mat='stahl'): zyl(mat, r, (x - b / 2, y, z), (x + b / 2, y, z), 24, None, .005); [zyl('dunkel', r * .55, (x + s * b / 2, y, z), (x + s * (b / 2 + .008), y, z), 6, None, 0) for s in (-1, 1)]

# ==================== Unterwagen ====================
TEIL = 'uw'; KX, KB, KL, KR = .90, .40, 1.02, .30            # Spur, Kettenbreite, halber Achsabstand, Umlenkhalbmesser
def bahn(s):                                                # Umlauf der Kette (y, z, Winkel); s in Metern
    U = 4 * KL + 2 * PI * KR; s %= U
    if s < 2 * KL: return KL - s, KR * 2 + .035, PI
    s -= 2 * KL
    if s < PI * KR: a = PI / 2 + s / KR; return -KL + math.cos(a) * KR, KR + .035 + math.sin(a) * KR, a + PI / 2
    s -= PI * KR
    if s < 2 * KL: return -KL + s, .035, 0
    s -= 2 * KL; a = -PI / 2 + s / KR; return KL + math.cos(a) * KR, KR + .035 + math.sin(a) * KR, a + PI / 2
U = 4 * KL + 2 * PI * KR; NG = 42
for k in (-1, 1):
    x = k * KX
    for i in range(NG):
        y, z, a = bahn(i * U / NG); m = lage((x, y, z), (a, 0, 0)); T = U / NG
        for (mat, s, p, r) in (('kette', (KB, T * .93, .022), (0, 0, -.012), .004), ('gummi', (KB * .97, T * .42, .030), (0, 0, -.028), .008), ('kette', (.10, T * .98, .040), (0, 0, .022), .006)):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(M.Diagonal((*s, 1))); fase(bm, r, 1); hinein(mat, bm, m @ M.Translation(p))
    seite('dunkel', rund([(-.92, .14), (.92, .14), (.92, .30), (.62, .50), (-.62, .50), (-.92, .30)], .04, 3), x - .10, x + .10, .012); kiste('dunkel', (.13, 1.5, .10), (x + k * .13, 0, .42), .02)
    for y, r in ((KL, .235), (-KL, .255)):
        zyl('stahl', r, (x - .06, y, KR + .035), (x + .06, y, KR + .035), 40, None, .015); zyl('dunkel', r * .62, (x + k * .06, y, KR + .035), (x + k * .16, y, KR + .035), 32, r * .5, .01)
        for j in range(8): w = j * PI / 4; zyl('stahl', .014, (x + k * .155, y + math.cos(w) * r * .34, KR + .035 + math.sin(w) * r * .34), (x + k * .175, y + math.cos(w) * r * .34, KR + .035 + math.sin(w) * r * .34), 6, None, 0)
    for y in (-.62, -.31, 0, .31, .62): zyl('stahl', .095, (x - .13, y, .150), (x + .13, y, .150), 24, None, .02); zyl('dunkel', .045, (x + k * .13, y, .150), (x + k * .16, y, .150), 16)
    zyl('stahl', .06, (x - .10, .1, .565), (x + .10, .1, .565), 20)
seite('dunkel', rund([(-.55, .28), (.55, .28), (.38, .58), (-.38, .58)], .05, 3), -.72, .72, .02); zyl('stahl', .50, (0, 0, .58), (0, 0, .70), 56, None, .01); zyl('dunkel', .44, (0, 0, .56), (0, 0, .74), 48)
# Planierschild vorn
for k in (-1, 1): seite('lack', rund([(.50, .30), (.62, .44), (1.46, .32), (1.50, .16), (1.40, .13), (.60, .22)], .03, 3), k * .50 - .05, k * .50 + .05, .012); bolzen(k * .50, .60, .34, .035, .16)
SB = [(1.56 - .10 * math.sin(PI * i / 10), .04 + .42 * i / 10) for i in range(11)]; seite('lack', SB + [(y - .025, z) for y, z in SB[::-1]], -1.10, 1.10, .004, 1); kiste('stahl', (2.20, .022, .10), (0, 1.575, .075), .004)
for x in (-1.09, -.5, .5, 1.09): seite('lack', [(1.44, .08), (1.53, .06), (1.44, .25), (1.52, .45), (1.43, .43), (1.38, .28)], x - .012, x + .012, .003, 1)
zyl('dunkel', .05, (0, .50, .46), (0, 1.02, .38), 20); zyl('chrom', .028, (0, 1.0, .383), (0, 1.42, .30), 16); kiste('lack', (1.1, .07, .10), (0, 1.40, .24), .015)

# ==================== Oberwagen ====================
TEIL = 'haus'; bogen = [(math.sin(a) * 1.10, -.18 - math.cos(a) * 1.10) for a in [(-.5 + i / 24) * PI * .86 for i in range(25)]]
grund('dunkel', rund([(-1.02, .98), (-1.02, .3)], 0) + bogen + [(1.02, .3), (1.02, 1.02), (.45, 1.10), (-.02, 1.10)], .74, .90, .02)
grund('gegen', bogen[1:-1] + [(.86, -.52), (-.86, -.52)], .80, 1.30, .05, 4)                                            # Gegengewicht
innen = [(x * .985, (y + .18) * .985 - .18) for x, y in bogen]
grund('lack', innen + [(1.0, .14), (-1.0, .14)], 1.305, 1.66, .06, 5); kiste('lack', (.98, .50, .74), (.51, .02, 1.28), .04, seg=4)        # Motorhaube
grund('fuge', [(x * 1.003, (y + .18) * 1.003 - .18) for x, y in innen[2:-2]], 1.302, 1.312, 0)
kiste('dunkel', (.62, .34, .02), (.42, -.62, 1.662), .006)
for i in range(9): kiste('schwarz', (.56, .014, .018), (.42, -.75 + i * .032, 1.676), .003, (.5, 0, 0), 1)
for i in range(8): kiste('schwarz', (.014, .36, .022), (1.004, -.30, 1.38 + i * .030), .003, (0, .5, 0), 1)
kiste('schwarz', (.012, .40, .28), (.992, -.30, 1.48), .01)
for x, y in ((-.25, -1.262), (.25, -1.262)): kiste('dunkel', (.12, .02, .035), (x, y, 1.50), .006)
for i in range(6):                                          # Warnstreifen am Gegengewicht
    for s in (-1, 1):
        a = s * (.18 + .135 * i); m = lage((math.sin(a) * 1.094, -.18 - math.cos(a) * 1.094, 1.05), (0, 0, a)); flaeche('warnrot' if i % 2 == 0 else 'warnweiss', [(-.074, -.075), (.074, -.075), (.074, .075), (-.074, .075)], .012, M(((1, 0, 0, 0), (0, 0, 1, -.006), (0, 1, 0, 0), (0, 0, 0, 1))), .002, 1, m)
for k in (-1, 1): kugel('rueck', .034, (k * .80, -.93, 1.42), (1, .5, 1), 14)
zyl('schwarz', .038, (.66, -.30, 1.64), (.66, -.30, 1.92), 24); zyl('schwarz', .030, (.66, -.30, 1.90), (.66, -.37, 2.0), 20)
# rechter Tank mit Tritt und Geländer
kiste('lack', (.60, .78, .40), (.70, .60, 1.10), .04, seg=4); kiste('dunkel', (.52, .26, .015), (.70, .80, 1.305), .005); kiste('dunkel', (.52, .26, .015), (.70, .44, 1.305), .005)
for i in range(4): kiste('stahl', (.44, .012, .01), (.70, .72 + i * .05, 1.315), .002, seg=1)
zyl('schwarz', .06, (.88, .45, 1.30), (.88, .45, 1.345), 28); rohr('schwarz', [(.95, .96, 1.28), (.95, .96, 1.80), (.95, .90, 1.88), (.95, .30, 1.88), (.95, .22, 1.80), (.95, .22, 1.62)], .017, 10, 5); kiste('fuge', (.006, .30, .26), (1.002, .60, 1.10), .002); kiste('schwarz', (.02, .06, .02), (1.006, .50, 1.18), .004)
kiste('schwarz', (.30, .02, .10), (.72, .995, 1.10), .01); [kiste('licht', (.10, .02, .06), (.72 + s * .07, 1.004, 1.10), .008) for s in (-1, 1)]
# Schwenkbock des Auslegers
for s in (-1, 1): seite('lack', rund([(.92, .74), (1.30, .70), (1.34, .86), (1.24, 1.14), (1.10, 1.16), (.94, .98)], .05, 4), .17 + s * .19 - .035, .17 + s * .19 + .035, .010)
kiste('lack', (.40, .30, .10), (.17, 1.05, .80), .02); bolzen(.17, 1.12, 1.02, .048, .52); bolzen(.17, 1.26, .80, .036, .50)
# Kabine: Rahmen aus Säulen, Dach, Scheiben, Tür
CX0, CX1 = -1.03, -.10; YV0, YV1, YH = 1.06, .84, -.36; ZU, ZO = .92, 2.50
kiste('dunkel', (CX1 - CX0, 1.42, .06), ((CX0 + CX1) / 2, .35, ZU), .015); FR = [(YH, ZU), (YV0, ZU), (YV0 + .02, 1.42), (YV0 - .02, 1.95), (YV1, ZO - .05), (YV1 - .10, ZO), (YH + .06, ZO), (YH, ZO - .08)]
for x in (CX0 + .025, CX1 - .025):
    rohr('lack2', [(x, *p) for p in rund(FR[1:4] + FR[4:6], [0, .1, .1, .1, 0], 4)], .034, 10, 1, False); rohr('lack2', [(x, YH + .02, ZU), (x, YH + .02, ZO - .06), (x, YH + .10, ZO)], .040, 10, 1, False); rohr('lack2', [(x, .20, ZU), (x, .20, ZO)], .026, 10, 1, False); rohr('lack2', [(x, YV0, ZU + .05), (x, YH, ZU + .05)], .035, 10, 1, False)
    kiste('lack', (.045, .56, .50), (x, -.07, 1.18), .012); kiste('lack', (.040, .80, .20), (x, .62, 1.03), .012)
    flaeche('glas', [(-.33, 1.44), (.17, 1.44), (.17, 2.44), (-.31, 2.44)], .008, M(((0, 0, 1, x - .004), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), 0); flaeche('glas', [(.23, 1.14), (1.03, 1.14), (1.045, 1.45), (1.01, 1.93), (.82, 2.44), (.23, 2.44)], .008, M(((0, 0, 1, x - .004), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), 0)
seite('lack', rund([(YH - .03, ZO - .06), (YV1 + .10, ZO - .06), (YV1 + .12, ZO - .01), (YV1 + .02, ZO + .07), (YH + .06, ZO + .09), (YH - .04, ZO + .04)], .04, 5), CX0 - .02, CX1 + .02, .03, 4); kiste('dunkel', (.62, .55, .02), ((CX0 + CX1) / 2, .22, ZO + .088), .008)
V0 = [(CX0 + .05, 1.0), (CX1 - .05, 1.0)]; vs = [(YV0 + .010, 1.02), (YV0 + .024, 1.42), (YV0 - .014, 1.95), (YV1 + .012, ZO - .06)]   # Frontscheibe in drei Streifen
for (ya, za), (yb, zb) in zip(vs, vs[1:]):
    bm = bmesh.new(); q = [bm.verts.new(p) for p in ((CX0 + .05, ya, za), (CX1 - .05, ya, za), (CX1 - .05, yb, zb), (CX0 + .05, yb, zb))]; bm.faces.new(q); r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, -.008, 0)); hinein('glas', bm)
kiste('lack2', (CX1 - CX0, .05, .05), ((CX0 + CX1) / 2, YV0 + .012, 1.005), .015); kiste('schwarz', (CX1 - CX0 - .06, .02, .02), ((CX0 + CX1) / 2, YV0 + .030, 1.42), .004); kiste('glas', (CX1 - CX0 - .10, .008, .95), ((CX0 + CX1) / 2, YH + .01, 1.97), 0)
rohr('schwarz', [(-.30, YV0 + .035, 1.06), (-.42, YV0 + .055, 1.30), (-.62, YV0 + .045, 1.72)], .008, 8, 5); rohr('schwarz', [(-.72, YV0 + .040, 1.50), (-.62, YV0 + .045, 1.72), (-.53, YV0 + .02, 1.92)], .007, 6, 4)
kiste('schwarz', (.02, .14, .03), (CX0 - .008, .30, 1.34), .006); rohr('schwarz', [(CX0 - .01, 1.00, 1.15), (CX0 - .06, .99, 1.20), (CX0 - .06, .97, 1.80), (CX0 - .01, .96, 1.86)], .012, 8, 4)
rohr('schwarz', [(CX0 - .01, .92, 2.10), (CX0 - .16, 1.02, 2.12), (CX0 - .20, 1.04, 2.02)], .010, 8, 4); kiste('schwarz', (.15, .035, .26), (CX0 - .20, 1.05, 1.90), .02, seg=3); kiste('spiegel', (.125, .004, .23), (CX0 - .20, 1.030, 1.90), .001)
for x in (-.90, -.23): kiste('schwarz', (.15, .07, .085), (x, YV1 + .14, ZO + .045), .018, seg=3); kiste('licht', (.128, .006, .064), (x, YV1 + .177, ZO + .045), .002, seg=1)
zyl('schwarz', .052, (-.86, -.12, ZO + .07), (-.86, -.12, ZO + .125), 28); zyl('schwarz', .066, (-.86, -.12, ZO + .125), (-.86, -.12, ZO + .15), 32); zyl('schwarz', .005, (-.24, -.22, ZO + .06), (-.24, -.30, ZO + .75), 8, .003, 0)
# Innenraum: Sitz, Hebel, Fahrer als dunkle Silhouette mit Helm und Warnweste
kiste('schwarz', (.46, .46, .12), (-.565, .12, 1.36), .05, seg=3); kiste('schwarz', (.44, .12, .66), (-.565, -.14, 1.70), .05, (-.12, 0, 0), 3); kiste('schwarz', (.26, .09, .18), (-.565, -.19, 2.10), .04, seg=3); [kiste('schwarz', (.10, .36, .10), (-.565 + s * .29, .16, 1.52), .02) for s in (-1, 1)]; [zyl('schwarz', .012, (-.565 + s * .29, .34, 1.55), (-.565 + s * .29, .38, 1.74), 10) for s in (-1, 1)]
kugel('fahrer', .19, (-.565, .0, 1.72), (1.08, .72, 1.35), 24); kugel('fahrer', .098, (-.565, .05, 2.10), (.95, 1.05, 1.18), 22); zyl('fahrer', .055, (-.565, .02, 1.94), (-.565, .04, 2.05), 16)
for s in (-1, 1): rohr('fahrer', [(-.565 + s * .20, .0, 1.88), (-.565 + s * .29, .10, 1.68), (-.565 + s * .29, .36, 1.72)], .052, 12, 6); rohr('fahrer', [(-.565 + s * .10, .10, 1.48), (-.565 + s * .12, .52, 1.50), (-.565 + s * .13, .60, 1.08)], .075, 12, 6)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=.135); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context='VERTS'); hinein('helm', bm, M.Translation((-.565, .04, 2.135)) @ M.Diagonal((.95, 1.1, .95, 1))); zyl('helm', .150, (-.565, .055, 2.118), (-.565, .055, 2.126), 32, None, 0)
for z, r in ((1.62, .205), (1.78, .200)): zyl('weste', r, (-.565, .0, z - .022), (-.565, .0, z + .022), 32, None, 0)
rohr('schwarz', [(.05, 1.02, 1.12), (.02, 1.20, 1.30), (.10, 1.24, 1.42), (.12, 1.15, 1.30)], .018, 8, 5); rohr('schwarz', [(.29, 1.02, 1.12), (.32, 1.20, 1.30), (.24, 1.24, 1.42), (.22, 1.15, 1.30)], .018, 8, 5)

# ==================== Ausleger (Bolzen im Nullpunkt) ====================
TEIL = 'ausl'; BO = [(-.13, .02), (-.05, .15), (.55, .60), (1.15, .90), (1.55, .94), (2.20, .70), (2.95, .33), (3.17, .20), (3.20, .05), (3.08, -.03), (2.85, .04), (2.10, .38), (1.50, .58), (1.20, .53), (.70, .27), (.10, -.12), (-.07, -.12)]
seite('lack', rund(BO, [.08, .10, .4, .4, .4, .4, .2, .08, .08, .08, .2, .4, .4, .4, .3, .08, .08], 6), -.125, .125, .018, 3)
for s in (-1, 1): seite('lack', rund([(1.10, .84), (1.42, .86), (1.36, 1.08), (1.20, 1.08)], .05, 4), s * .10 - .018, s * .10 + .018, .005); seite('lack', rund([(1.08, .60), (1.48, .64), (1.40, .42), (1.26, .42)], .05, 4), s * .10 - .018, s * .10 + .018, .005); seite('lack', rund([(-.12, -.10), (.34, .16), (.30, .34), (-.10, .14)], .06, 4), s * .128 - .010, s * .128 + .010, .004); seite('lack', rund([(2.86, .02), (3.19, -.02), (3.19, .22), (2.90, .36)], .06, 4), s * .128 - .012, s * .128 + .012, .004)
bolzen(0, 1.28, 1.02, .034, .30); bolzen(0, 1.33, .48, .036, .30); bolzen(0, 3.08, .09, .044, .36)
for s in (-1, 1):
    for q in (0, 1): rohr('schwarz', [(s * (.055 + q * .03), .02, .22), (s * (.055 + q * .03), .55, .645), (s * (.055 + q * .03), 1.12, .945), (s * (.055 + q * .03), 1.6, .97), (s * (.055 + q * .03), 2.3, .70), (s * (.055 + q * .03), 2.92, .385), (s * (.055 + q * .03), 3.14, .46), (s * (.055 + q * .03), 3.20, .25)], .013, 8, 5)
    for u, v in ((.55, .62), (1.7, .945), (2.3, .685)): kiste('dunkel', (.085, .04, .035), (s * .07, u, v + .012), .006)
kiste('schwarz', (.10, .07, .09), (-.175, 1.30, .66), .015, (-.3, 0, 0), 3); kiste('licht', (.082, .005, .07), (-.175, 1.334, .648), .002, (-.3, 0, 0), 1); kiste('dunkel', (.05, .03, .03), (-.14, 1.28, .70), .005)

# ==================== Stiel ====================
TEIL = 'stiel'; seite('lack', rund([(-.075, -1.70), (.075, -1.70), (.145, -1.0), (.205, -.12), (.165, .22), (.095, .48), (-.02, .48), (-.10, .12), (-.125, -.06), (-.105, -.9)], [.07, .07, .4, .2, .2, .05, .05, .2, .1, .4], 6), -.105, .105, .015, 3)
bolzen(0, 0, 0, .046, .30); bolzen(0, .035, .41, .034, .25); bolzen(0, 0, -1.62, .036, .34); bolzen(0, .0, -1.36, .030, .28)
for s in (-1, 1): seite('lack', rund([(.13, -.30), (.17, .02), (.30, -.02), (.28, -.14)], .04, 4), s * .07 - .014, s * .07 + .014, .004); rohr('schwarz', [(s * .085, .02, .52), (s * .085, .22, .34), (s * .085, .24, .05), (s * .075, .30, -.10)], .012, 8, 5)
bolzen(0, .245, -.07, .030, .20)

# ==================== Löffel ====================
TEIL = 'loef'; LB = .62; RU = glatt([(0, -.13, -.09), (0, .10, -.07), (0, .30, -.11), (0, .43, -.28), (0, .45, -.48), (0, .37, -.68), (0, .20, -.85), (0, .05, -.93)], 4); AU = [(p.y, p.z) for p in RU]
def nach_innen(P, d):
    A = []
    for i, p in enumerate(P): t = V(P[min(i + 1, len(P) - 1)]) - V(P[max(i - 1, 0)]); t = V((t.x, t.y)).normalized(); A.append((p[0] + t.y * d, p[1] - t.x * d))
    return A
IN = nach_innen(AU, .022); seite('schaufel', AU + IN[::-1], -LB / 2, LB / 2, .003, 1)
for s in (-1, 1): seite('schaufel', AU + [(-.08, -.50)], s * LB / 2 - .010, s * LB / 2 + .010, .004, 1); seite('stahl', rund([(.06, -.95), (.12, -.90), (-.04, -.44), (-.10, -.46)], .01, 2), s * (LB / 2 + .006) - .010, s * (LB / 2 + .006) + .010, .003, 1); seite('schaufel', rund([(-.07, -.10), (-.07, .02), (0, .075), (.10, .04), (.20, .06), (.29, .0), (.30, -.12)], .04, 4), s * .125 - .014, s * .125 + .014, .005)
kiste('stahl', (LB, .11, .022), (0, .075, -.915), .004, (-.62, 0, 0))
for i in range(4): x = -LB / 2 + .06 + i * (LB - .12) / 3; seite('stahl', [(.10, -.86), (.13, -.91), (.015, -1.045), (.0, -1.04), (.03, -.93)], x - .032, x + .032, .008, 2)
for z, y in ((-.30, .452), (-.55, .437)): kiste('stahl', (LB * .9, .014, .06), (0, y, z), .004, (.05 if z > -.4 else -.28, 0, 0))
bolzen(0, 0, 0, .036, .30); bolzen(0, .215, -.0, .030, .30)

# ==================== Ausgabe ====================
nt = 0
for k, bm in NETZ.items():
    me = bpy.data.meshes.new(k); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(38)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(k, me); bpy.context.collection.objects.link(o); w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 80; nt += len(me.polygons)
bpy.ops.export_scene.gltf(filepath=os.path.join(AUS, 'baustelle.glb'), export_format='GLB', export_yup=False, export_apply=True, export_texcoords=False, export_normals=True, export_materials='NONE', export_animations=False)
print('BAGGER', nt, 'Dreiecke', len(NETZ), 'Netze', round(os.path.getsize(os.path.join(AUS, 'baustelle.glb')) / 1e6, 2), 'MB')
