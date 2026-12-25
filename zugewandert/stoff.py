# Stoffsimulation der Garderobe (Blender ohne Fenster): blender --background --python zugewandert/stoff.py -- mantel opkittel ...   (höchstens zwei Blender gleichzeitig; je Stück rund eine Minute)
# Jedes Kleidungsstück ist ein Schnittmuster aus Gittern (Vorderteil, Rückenteil, zwei Ärmel), an den Nähten verbunden, an der Schulternaht auf dem Bügel festgehalten; Rest macht die Schwerkraft.
import bpy, sys, math, json, struct, os, random, time
from math import sin, cos, pi, sqrt
AUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'daten')
A = dict(len=.72, chest=.265, hem=.27, xS=.205, xN=.072, slope=.34, arm=.225, dip=.10, dipp=2.0, aer=.58, auf=.062, th=27, tief=.055, zug=-.012, bieg=2.2, masse=.3, seed=1)
G = {
 'kittel':  dict(A, len=.88, chest=.27, hem=.315, dip=.30, dipp=1.0, aer=.57, seed=3),
 'kittel2': dict(A, len=.86, chest=.27, hem=.30, dip=.24, dipp=1.0, aer=.57, seed=11, th=25),
 'jacke':   dict(A, len=.70, dip=.06, seed=5, bieg=4.0),
 'jacke2':  dict(A, len=.72, chest=.28, hem=.285, dip=.05, seed=8, bieg=7.0, tief=.07, th=26, aer=.56),
 'sakko':   dict(A, len=.72, chest=.262, hem=.268, dip=.36, dipp=1.0, seed=12, bieg=8.0, xS=.212, zug=-.008, tief=.06),
 'kasack':  dict(A, len=.70, chest=.27, hem=.285, dip=.15, dipp=1.0, aer=.20, auf=.105, th=38, seed=7),
 'kasack2': dict(A, len=.72, chest=.265, hem=.28, dip=.13, dipp=1.2, aer=.19, auf=.10, th=42, seed=21),
 'weste':   dict(A, len=.66, chest=.27, hem=.275, dip=.24, dipp=1.0, aer=0, seed=9, bieg=2.5),
 'robe':    dict(A, len=.90, chest=.29, hem=.36, dip=.12, dipp=1.2, aer=.56, auf=.13, th=30, seed=14),
 'schurze': dict(art='latz', b=.27, len=.80, seed=2, bieg=5.0, zug=-.035),
 'schurze2':dict(art='latz', b=.25, len=.76, seed=6, bieg=18.0, zug=-.02),
 # neu für den Film: schmale Ärmel (th = Winkel des Ärmels zur Senkrechten), damit die Stücke enger hängen können
 'kittel3': dict(A, len=.98, chest=.265, hem=.30, dip=.28, dipp=1.0, aer=.58, th=13, seed=31),
 'opkittel':dict(A, len=1.12, chest=.29, hem=.35, dip=.06, aer=.56, auf=.08, th=15, seed=33, bieg=1.6, masse=.25),
 'patient': dict(A, len=1.0, chest=.30, hem=.335, dip=.06, aer=.24, auf=.13, th=33, seed=35, bieg=1.3, masse=.22),
 'mantel':  dict(A, len=1.08, chest=.275, hem=.305, xS=.215, dip=.30, dipp=1.0, aer=.60, auf=.072, th=11, seed=37, bieg=11.0, masse=.45, tief=.07, zug=-.008),
 'blouson': dict(A, len=.66, chest=.275, hem=.25, dip=.05, aer=.58, auf=.058, th=13, seed=39, bieg=6.0, tief=.07),
 'reinig':  dict(A, len=.78, chest=.27, hem=.295, dip=.12, dipp=1.0, aer=.21, auf=.105, th=31, seed=41, bieg=2.6)}
NU, NV, NL = 40, 58, 34
def lerp(a, b, t): return a + (b - a) * t
def bau(p):
  R = random.Random(p['seed']); V = []; F = []; pin = []
  def neu(x, y, z): V.append((x + R.uniform(-1, 1) * .0015, y + R.uniform(-1, 1) * .0025, z)); return len(V) - 1
  if p.get('art') == 'latz':
    nu, nv = 48, 64; g = []; rest = []
    for j in range(nv + 1):
      v = j / nv; z = -p['len'] * (1 - v); t = max(0, min(1, (v - .58) / .24)); h = lerp(p['b'], .125, t * t * (3 - 2 * t)); reihe = []; rr = []
      for i in range(nu + 1):
        u = i / nu * 2 - 1; reihe.append(neu(u * h, -.012 * cos(u * 9) * (1 - v) - .02, z)); rr.append((u * h, z))
      g.append(reihe); rest.append(rr)
    for j in range(nv):
      for i in range(nu): F.append((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    pin = list(g[nv]); w = round(nv * .58); pin += [g[w][0], g[w][1], g[w][nu - 1], g[w][nu]]
    return V, F, pin, dict(teile=[dict(name='v', g=g)], rest=rest)
  L, xS, xN, sl = p['len'], p['xS'], p['xN'], p['slope']; zS = -(xS - xN) * sl; zh = -L; zA = zS - p['arm']; iA = round(NV * (zA - zh) / (zS - zh)); vA = iA / NV; iN = round(NU / 2 * xN / xS); uN = iN / (NU / 2)
  def hw(v):
    if v <= vA: t = v / vA; return lerp(p['hem'], p['chest'], t)
    t = (v - vA) / (1 - vA); return xS - .016 * sin(pi * t) + (p['chest'] - xS) * (1 - t) ** 2.4
  def pkt(u, v, s):   # s = -1 vorn, 1 hinten
    a = abs(u); zo = 0 if a <= uN else -(a * xS - xN) * sl; dip = (p['dip'] if s < 0 else .018) * max(0, 1 - (a / uN)) ** (1 / p['dipp']) if a < uN else 0
    if s < 0 and p['dipp'] == 1.0 and a < uN: dip = p['dip'] * (1 - a / uN)
    z = zh + (zo - zh) * v - dip * v * v
    d = p['tief'] * sqrt(max(0, 1 - u * u)) * sqrt(max(0, 1 - v ** 8))
    if v > vA: d += .035 * sin(pi * (v - vA) / (1 - vA)) * a ** 4
    if a < uN: d = max(d, .032 * sqrt(1 - (a / uN) ** 2) * v ** 6)
    return u * hw(v), s * d * (1 if s < 0 else .7), z
  vo, hi, rest = [], [], []
  for j in range(NV + 1):
    a, b, rr = [], [], []
    for i in range(NU + 1):
      u, v = i / NU * 2 - 1, j / NV; q = pkt(u, v, -1); a.append(neu(*q)); rr.append((q[0], q[2])); rand = i in (0, NU)
      if (rand and j <= iA) or (j == NV and abs(i - NU // 2) >= iN): b.append(a[-1])
      else: b.append(neu(*pkt(u, v, 1)))
      if j == NV and abs(i - NU // 2) >= iN: pin.append(a[-1])
      elif j == NV: pin.append(b[-1])
    vo.append(a); hi.append(b); rest.append(rr)
  for j in range(NV):
    for i in range(NU):
      F.append((vo[j][i], vo[j][i + 1], vo[j + 1][i + 1], vo[j + 1][i])); F.append((hi[j][i + 1], hi[j][i], hi[j + 1][i], hi[j + 1][i + 1]))
  teile = [dict(name='v', g=vo), dict(name='h', g=hi)]
  if p['aer']:
    nl = max(10, round(NL * p['aer'] / .58)); th = p['th'] * pi / 180
    for s in (-1, 1):
      c = 0 if s < 0 else NU; ring = [vo[j][c] for j in range(iA, NV + 1)] + [hi[j][c] for j in range(NV - 1, iA, -1)]; n = len(ring); g = [ring]
      cx = sum(V[k][0] for k in ring) / n * s; cz = sum(V[k][2] for k in ring) / n; r0 = p['arm'] / 2
      for k in range(1, nl + 1):
        t = k / nl; w = min(1, t * p['aer'] / .16); w = w * w * (3 - 2 * w); bx, bz = lerp(.05, cos(th), w), lerp(1, sin(th), w); q = sqrt(bx * bx + bz * bz); bx /= q; bz /= q; dist = p['aer'] * t; X = cx + sin(th) * dist; Z = cz - cos(th) * dist
        rw = lerp(r0, p['auf'], t ** .75); rd = lerp(.034, p['auf'] * .72, min(1, t * 2.5)); g.append([neu(s * (X - bx * cos(2 * pi * m / n) * rw), -sin(2 * pi * m / n) * rd, Z - bz * cos(2 * pi * m / n) * rw) for m in range(n)])
      for k in range(nl):
        for m in range(n): q = (g[k][m], g[k][(m + 1) % n], g[k + 1][(m + 1) % n], g[k + 1][m]); F.append(q if s > 0 else q[::-1])
      teile.append(dict(name='l' if s < 0 else 'r', g=g))
  return V, F, pin, dict(teile=teile, rest=rest, hw=[hw(j / NV) for j in range(NV + 1)], iA=iA, iN=iN)
def mach(name):
  t0 = time.time(); p = G[name]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24; V, F, pin, info = bau(p)
  me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); vg = o.vertex_groups.new(name='pin'); vg.add(pin, 1.0, 'REPLACE')
  wm = bpy.data.meshes.new('wand'); wm.from_pydata([(-3, .062, -3), (3, .062, -3), (3, .062, 2), (-3, .062, 2)], [], [(0, 1, 2, 3)]); wo = bpy.data.objects.new('wand', wm); sc.collection.objects.link(wo); wo.modifiers.new('k', 'COLLISION'); wo.collision.thickness_outer = .004; wo.collision.cloth_friction = 1.0
  m = o.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = p.get('masse', .3); s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 6; s.bending_stiffness = p.get('bieg', .6); s.tension_damping = s.compression_damping = 6; s.shear_damping = 4; s.bending_damping = .6; s.air_damping = 1.2; s.vertex_group_mass = 'pin'; s.shrink_min = p.get('zug', -.02)
  c = m.collision_settings; c.use_collision = True; c.distance_min = .004; c.collision_quality = 3; c.use_self_collision = True; c.self_distance_min = .005; c.self_friction = 4
  n = 85; frames = [n]
  if p.get('fall'):
    n = 82; frames = list(range(70, 83)); K = [(52, (0, 0, 0), (0, 0, 0)), (62, (.05, -.16, .02), (-.03, .03, .02)), (72, (.24, -.34, -.03), (-.05, .12, .06)), (82, (.52, -.46, -.18), (-.07, .22, .12))]
    for f, l, r in K: o.location = l; o.rotation_euler = r; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
  m.point_cache.frame_start = 1; m.point_cache.frame_end = n + 2; sc.frame_end = n + 2; aus = []
  for f in range(1, n + 1):
    sc.frame_set(f)
    if f in frames:
      dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); M = e.matrix_world; aus.append([M @ v.co for v in e.data.vertices]); Mx = [list(r) for r in M]
      info.setdefault('mat', []).append(Mx)
  with open(os.path.join(AUS, name + '.bin'), 'wb') as fh:
    for P in aus: fh.write(struct.pack('<%df' % (3 * len(P)), *[c for v in P for c in v]))
  info.update(n=len(V), bilder=frames, p=p); info['rest'] = [[[round(c, 5) for c in q] for q in r] for r in info['rest']]; json.dump(info, open(os.path.join(AUS, name + '.json'), 'w'), separators=(',', ':'))
  P = aus[-1]; print('FERTIG', name, len(V), 'Punkte', round(time.time() - t0, 1), 's  x', round(min(v.x for v in P), 3), round(max(v.x for v in P), 3), 'y', round(min(v.y for v in P), 3), round(max(v.y for v in P), 3), 'z', round(min(v.z for v in P), 3), round(max(v.z for v in P), 3), flush=True)
for n in sys.argv[sys.argv.index('--') + 1:]: mach(n)
