import bpy, os, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import kzlib as K, schnitt as S
from gem import *
D = os.path.dirname(os.path.abspath(__file__)); PX = 40; X0, X1, Y0, Y1 = -44, 44, -69, 3
FALT = os.environ.get('FALT', 'falten.npz')
def dists(front):
    """Abstaende zu den Naehten in der rechten Haelfte, gespiegelt; Zeile 0 oben"""
    f = f'{D}/_naht_{int(front)}.npz'
    if os.path.exists(f): z = np.load(f); return {k: z[k].astype(np.float32) for k in z}
    s = 2; w, h = int((X1)*PX/s), int((Y1-Y0)*PX/s); x = (np.arange(w)+.5)*s/PX; y = Y1-(np.arange(h)+.5)*s/PX
    XX, YY = np.meshgrid(x, y); P = np.c_[XX.ravel(), YY.ravel()]; r = {}
    for n, l in (('neck', S.neck(front)), ('arm', S.ARM), ('cuff', S.CUFF), ('hem', S.HEM)):
        d, q = S.dist(l, P); r[n] = d.reshape(h, w).astype(np.float16); r[n+'_s'] = q.reshape(h, w).astype(np.float16)
    a = S.ARM; o = np.sign((P[:, 0]-np.interp(P[:, 1], a[::-1, 1], a[::-1, 0]))).reshape(h, w); r['arm'] = (r['arm']*o).astype(np.float16)
    np.savez_compressed(f, **r); return {k: v.astype(np.float32) for k, v in r.items()}
def karten(front):
    d = dists(front); up = lambda a: zoom(a, 2, order=1); d = {k: up(v) for k, v in d.items()}
    rng = np.random.default_rng(1)
    def rille(x, b, t): return -t*np.exp(-(x/b)**2)
    def stich(x, s, lage, L=.42, w=.065, t=.60):
        k = (s % L)/L; q = np.clip(np.minimum(k, .82-k)*9, 0, 1); return t*q*np.exp(-((x-lage)/w)**4) - .42*np.exp(-((x-lage)/(w*2.4))**2)
    n = d['neck']; ns = d['neck_s']; band = np.clip((S.BAND-n)/.06, 0, 1)
    rip = np.cos(2*np.pi*ns/.27); H = band*(.30*rip*np.clip((S.BAND-n)/.18, 0, 1))
    H += rille(n-S.BAND, .10, .9)*(1) + stich(n, ns, S.BAND+.22)
    a = d['arm']; m = np.clip((S.BAND+1.5 < n)*1., 0, 1); H += m*(rille(a, .13, 1.) + stich(a, d['arm_s'], -.25) + stich(a, d['arm_s'], -.80))
    
    for k in ('cuff', 'hem'):
        x, s = d[k], d[k+'_s']; H += (stich(x, s, 2.0) + stich(x, s, 2.55) + rille(x-2.05, .5, .35)); H += .20*np.exp(-((x-1.9)/1.3)**2)*np.cos(2*np.pi*s/1.1 + 2*np.sin(s*.7) + x*.6)
    nahtf = np.zeros_like(H)
    for x, s, lg in ((n, ns, (S.BAND+.22,)), (a, d['arm_s'], (-.25, -.8)), (d['cuff'], d['cuff_s'], (2., 2.55)), (d['hem'], d['hem_s'], (2., 2.55))):
        for l in lg: k = (s % .42)/.42; nahtf = np.maximum(nahtf, (k < .82)*np.exp(-((x-l)/.07)**4)*(1 if x is not a else m))
    H = np.concatenate([H[:, ::-1], H], 1); nahtf = np.concatenate([nahtf[:, ::-1], nahtf], 1); band = np.concatenate([band[:, ::-1], band], 1)
    return H, nahtf, band
def fleck(sh):
    rng = np.random.default_rng(6); a = gaussian_filter(rng.normal(size=sh), (1.2, 3.2)); a /= a.std(); b = zoom(gaussian_filter(rng.normal(size=(sh[0]//20+1, sh[1]//20+1)), 5), 20, order=1)[:sh[0], :sh[1]]; b /= b.std()
    return np.clip(.5+.11*a+.035*b, 0, 1)
def nahtbild(front):
    f = f'{D}/_karte_{int(front)}.npy'
    if not os.path.exists(f):
        H, n, b = karten(front); A = np.stack([H*.5+.5, fleck(H.shape), n], -1).astype(np.float32)
        if not front: A = A[::2, ::2]
        np.save(f, A.astype(np.float16))
    return np.load(f).astype(np.float32)
def maschen(n=16, px=26):
    """Kachel Rechts-links-Gestrick: n Maschenstaebchen, Hoehe 0..1"""
    N0 = n*px; y, x = (np.mgrid[0:N0, 0:N0]+.5)/px; rng = np.random.default_rng(4)
    u = (x % 1)-.5; leg = np.abs(u)-.25; ph = y + 1.05*np.abs(u) + .06*np.repeat(rng.normal(size=n), px)[None]
    h = np.sqrt(np.clip(1-(leg/.27)**2, 0, 1))*(.42+.58*(.5+.5*np.cos(2*np.pi*ph))**.8); return h.astype(np.float32)
def netz(h=.62):
    """Schnittteile vernetzen, Falten aus falten.npz auflegen (cm)"""
    f = f'{D}/_netz_{FALT}'
    if os.path.exists(f): return dict(np.load(f))
    from scipy.spatial import Delaunay
    from scipy.interpolate import RectBivariateSpline as R
    rng = np.random.default_rng(3); teile = []
    for front in (True, False):
        B, Kn = S.outline(front, h); g = np.arange(-46, 46, h); r = []
        for j, y in enumerate(np.arange(-70, 4, h*.866)): r.append(np.stack([g + (j % 2)*h/2, np.full_like(g, y)], 1))
        G = np.concatenate(r); G = G[S.inside(B, G)]; G = G[cKDTree(S.res(np.concatenate([B, B[:1]]), h*.2)).query(G)[0] > h*.62]; Pt = np.concatenate([B, G])
        T = Delaunay(Pt).simplices; T = T[S.inside(B, Pt[T].mean(1))]; q = Pt[T[:, 1]]-Pt[T[:, 0]]; w = Pt[T[:, 2]]-Pt[T[:, 0]]; a = q[:, 0]*w[:, 1]-q[:, 1]*w[:, 0]
        T = T[np.abs(a) > 1e-3]; a = a[np.abs(a) > 1e-3]; T[a < 0] = T[a < 0][:, ::-1]; e = np.max([np.hypot(*(Pt[T[:, i]]-Pt[T[:, (i+1) % 3]]).T) for i in range(3)], 0); T = T[e < 2.1*h]; teile.append((Pt, T, Kn))
    z = np.load(f'{D}/{FALT}'); F = [R(z['gy'], z['gx'], gaussian_filter(z['d'][..., i], .7)) for i in range(3)]; ev = lambda P: np.stack([q.ev(P[:, 1], P[:, 0]) for q in F], 1)
    (Pf, Tf, Kf), (Pb, Tb, Kb) = teile; sf, sb = np.where(Kf == 1)[0], np.where(Kb == 1)[0]; Q = Pb
    HF = float(os.environ.get('HF', .75)); d = ev(Pf); zf = .22 + (d[:, 2]-.22)*HF; rn = cKDTree(Pf[:len(Kf)][Kf == 1]).query(Pf)[0]; zf = np.maximum(zf, .22) - .10*np.exp(-(rn/.5)**2)
    cof = np.c_[Pf+d[:, :2], zf]; db = ev(Q); rs, ii = cKDTree(Pf[sf]).query(Q); cob = np.c_[(Q+db[:, :2])*[.984, .996]+[0, -.16], .06 + (zf[sf[ii]]-.06)*np.exp(-(rs/1.1)**2)*.55]
    r = dict(co=np.concatenate([cof, cob]), T=np.concatenate([Tf, Tb+len(Pf)]), XY=np.concatenate([Pf, Q]), nf=len(Tf), npf=len(Pf)); np.savez_compressed(f, **r); return r
def fertig():
    """Netz mit Unterteilung und Stoffstaerke einmal ausrechnen und als _shirt.npz sichern"""
    f = f'{D}/_shirt_{FALT}'
    if os.path.exists(f): return dict(np.load(f))
    z = netz(); co = z['co']*.01; T = z['T']; XY = z['XY']; nf = int(z['nf']); npf = int(z['npf']); n = len(co)
    me = bpy.data.meshes.new('shirt'); me.from_pydata(co.tolist(), [], T.tolist()); uv = me.uv_layers.new(name='UVMap'); q = XY[T.ravel()].copy()
    uv.data.foreach_set('uv', np.stack([(q[:, 0]-X0)/(X1-X0), (q[:, 1]-Y0)/(Y1-Y0)], 1).astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.polygons.foreach_set('material_index', (np.arange(len(T)) >= nf).astype(int))
    o = K.link(bpy.data.objects.new('shirt', me)); vg = o.vertex_groups.new(name='band')
    ax = np.c_[np.abs(XY[:, 0]), XY[:, 1]]; dn = np.where(np.arange(n) < npf, S.dist(S.neck(True), ax)[0], S.dist(S.neck(False), ax)[0])
    w = np.clip((S.BAND+.25-dn)/.35, 0, 1)
    for i in range(n): vg.add([i], float(.42+.58*w[i]), 'REPLACE')
    b = o.modifiers.new('s', 'SUBSURF'); b.levels = b.render_levels = 1
    so = o.modifiers.new('d', 'SOLIDIFY'); so.thickness = .0024; so.offset = 0; so.vertex_group = 'band'; so.use_even_offset = False
    me.materials.append(bpy.data.materials.new('a')); me.materials.append(bpy.data.materials.new('b'))
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); nv, nl, npo = len(ev.vertices), len(ev.loops), len(ev.polygons)
    co = np.empty(nv*3, np.float32); ev.vertices.foreach_get('co', co); li = np.empty(nl, np.int32); ev.loops.foreach_get('vertex_index', li); ls = np.empty(npo, np.int32); ev.polygons.foreach_get('loop_start', ls)
    mi = np.empty(npo, np.int32); ev.polygons.foreach_get('material_index', mi); uvs = np.empty(nl*2, np.float32); ev.uv_layers[0].data.foreach_get('uv', uvs)
    np.savez_compressed(f, co=co, li=li, ls=ls, mi=mi, uv=uvs); return dict(np.load(f))
def shirt(mk, st, dr, aus, g=1200):
    K.reset(); z = fertig(); s = szene(g, 16, .08); me = bpy.data.meshes.new('shirt'); me.vertices.add(len(z['co'])//3); me.vertices.foreach_set('co', z['co']); me.loops.add(len(z['li'])); me.loops.foreach_set('vertex_index', z['li'])
    me.polygons.add(len(z['ls'])); me.polygons.foreach_set('loop_start', z['ls']); me.polygons.foreach_set('material_index', z['mi']); me.polygons.foreach_set('use_smooth', np.ones(len(z['ls']), bool))
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', z['uv']); me.update(calc_edges=True); o = K.link(bpy.data.objects.new('shirt', me))
    import time; tt = time.time()
    # Druckbild
    M = maske(mk, 1800); ph, pw = M.shape; B = 36.4; bw = B*pw/max(pw, ph*1.0) if ph <= pw*1.02 else B; bh = bw*ph/pw
    if bh > 40: bh = 40; bw = bh*pw/ph
    cy = -15.2 - 40*.5 + (40-min(bh, 40))*.22 ; cy = max(cy, -34) if bh > 30 else -27.5
    st_c, dr_c = stoff(st), K.srgb(dr); dr_c = tuple(np.clip(np.array(dr_c[:3])*.9+.006, 0, .86))+(1,); hell = lum(st) > .25
    tile = bild(maschen(), 'maschen')
    def material(front):
        m = bpy.data.materials.new('stoff'); nt, p = K.nodes(m); k = N(nt); uv = k('UVMap').outputs[0]; KA = nahtbild(front)
        kc = k('Mapping', {0: uv, 'Scale': ((X1-X0)/2.72, (Y1-Y0)/2.4, 1)}).outputs[0]
        kn = k.tex(tile, kc, 'Linear', 'REPEAT'); hm = k.tex(bild(KA, f'naht{front}'), uv, 'Linear'); sx = k('SeparateColor', {0: hm}).outputs
        cm = k('Mapping', {0: uv, 'Scale': (X1-X0, Y1-Y0, 1)}).outputs[0]
        fl = sx[1]; v = k.m('MULTIPLY', k.m('MULTIPLY_ADD', fl, .42, .79), k.m('MULTIPLY_ADD', kn, .60, .62)); v = k.m('MULTIPLY', v, k.m('MULTIPLY_ADD', sx[2], .55 if not hell else .14, 1.))
        col = k('VectorMath', {0: st_c[:3], 3: v}, operation='SCALE').outputs[0]
        rough = .92; ink = 0.
        if front:
            Mi = np.pad(M, 3); im = bild(gaussian_filter(Mi, .6), 'druck'); sc = (Mi.shape[1]/pw*bw, Mi.shape[0]/ph*bh)
            mp = k('Mapping', {0: cm, 'Location': (-(0-X0-sc[0]/2)/sc[0], -(cy-Y0-sc[1]/2)/sc[1], 0), 'Scale': (1/sc[0], 1/sc[1], 1)}).outputs[0]
            t = k('TexImage', {0: mp}, interpolation='Linear', extension='CLIP'); t.image = im; t = t.outputs[0]
            # Farbe sitzt auf den Maschen, in den Taelern scheint der Stoff durch
            tief = k('MapRange', {'Value': k.m('ADD', kn, k.m('MULTIPLY_ADD', fl, .5, -.25)), 'From Min': .10, 'From Max': .42, 'To Min': .74 if hell else .45, 'To Max': .985}, interpolation_type='SMOOTHSTEP').outputs[0]
            e = k('MapRange', {'Value': k.m('ADD', t, k.m('MULTIPLY_ADD', kn, .22, -.11)), 'From Min': .40, 'From Max': .60}).outputs[0]; ink = k.m('MULTIPLY', e, tief)
            ci = k('VectorMath', {0: dr_c[:3], 3: k.m('MULTIPLY_ADD', kn, .30, .78)}, operation='SCALE').outputs[0]; col = k.mix(ink, col, ci)
            rough = k.m('MULTIPLY_ADD', ink, -.30, .92)
        nt.links.new(col, p.inputs['Base Color'])
        if front: nt.links.new(rough, p.inputs['Roughness'])
        else: p.inputs['Roughness'].default_value = .92
        p.inputs['Specular IOR Level'].default_value = .25; p.inputs['Sheen Weight'].default_value = .10 if hell else .16; p.inputs['Sheen Roughness'].default_value = .5
        if hell: p.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
        ho = k.m('ADD', k.m('MULTIPLY', sx[0], .0024), k.m('MULTIPLY', kn, k.m('MULTIPLY_ADD', ink, -.00022, .00062) if front else .0006))
        nt.links.new(k('Bump', {'Height': ho, 'Distance': 1., 'Strength': 1.}).outputs[0], p.inputs['Normal']); return m
    me.materials.append(material(True)); me.materials.append(material(False))
    # Untergrund
    fme = bpy.data.meshes.new('f'); fme.from_pydata([(-3, -3.3, 0), (3, -3.3, 0), (3, 2.7, 0), (-3, 2.7, 0)], [], [(0, 1, 2, 3)]); f = K.link(bpy.data.objects.new('f', fme)); grund = '#7d7871' if hell else '#cfcbc4'
    fm = K.mat('grund', grund, .8); nt, p = K.nodes(fm); k = N(nt); tc = k('TexCoord').outputs['Object']; n1 = k('TexNoise', {'Vector': tc, 'Scale': 3., 'Detail': 3., 'Roughness': .6}).outputs[0]; n2 = k('TexNoise', {'Vector': tc, 'Scale': 420., 'Detail': 3.}).outputs[0]
    v = k.m('MULTIPLY_ADD', n1, .14, .93); nt.links.new(k('VectorMath', {0: K.srgb(grund)[:3], 3: v}, operation='SCALE').outputs[0], p.inputs['Base Color'])
    nt.links.new(k('Bump', {'Height': n2, 'Distance': .0004, 'Strength': .5}).outputs[0], p.inputs['Normal']); f.data.materials.append(fm)
    K.world(color='#e8edf5', strength=.26)
    lx = 1.9
    K.area('key', (-1.75, .55, .92), (0, -.33, 0), .75, 52*lx, (1, .965, .92)); K.area('kante', (.9, 1.5, .8), (0, -.3, 0), .8, 8*lx, (.93, .96, 1))
    c = K.camera(95); K.look(c, (0, -.315, 2.05*95/50*.77/.74*.99), (0, -.3149, 0)); c.data.lens = 95
    # Bildbreite 77 cm
    d = c.location.z; c.data.lens = 36*d/.80; s.view_settings.exposure = .32 if hell else .25
    print('vor Rendern', round(time.time()-tt, 1)); tone(aus)
