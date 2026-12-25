# Nahaufnahmen aus echten Garnen (jede Masche, jeder Stich ist eine Kurve). 1 Einheit = 10 mm, Rechnung in mm.
import bpy, os, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt as edt
import kzlib as K
from gem import *
def kurven(name, P, r, mat, zyk=None):
    """P: C x N x 3 (mm)"""
    C, Np = P.shape[:2]; cu = bpy.data.hair_curves.new(name); cu.add_curves([Np]*C); cu.position_data.foreach_set('vector', (P*.1).astype(np.float32).ravel())
    a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', (np.broadcast_to(r, (C, Np))*.1).astype(np.float32).ravel())
    cu.materials.append(mat); return K.link(bpy.data.objects.new(name, cu))
def zwirn(P, R, plies, pitch, phase=None, flach=1.):
    """verdrehte Teilfaeden um die Leitkurven"""
    t = np.gradient(P, axis=1); L = np.sqrt((t*t).sum(-1, keepdims=True))+1e-9; t = t/L; s = np.cumsum(L[..., 0], 1)
    z = np.zeros_like(t); z[..., 2] = 1; n1 = z - t*(t*z).sum(-1, keepdims=True); n1 /= np.sqrt((n1*n1).sum(-1, keepdims=True))+1e-6; n2 = np.cross(t, n1); r = []
    ph0 = np.zeros((len(P), 1)) if phase is None else phase[:, None]
    for k in range(plies): a = 2*np.pi*(s/pitch + k/plies) + ph0; r.append(P + R*(flach*np.cos(a)[..., None]*n1 + np.sin(a)[..., None]*n2))
    return np.concatenate(r)
def garnmat(name, col, rough, spec=.4, var=.10, sheen=0., trans=0.):
    m = bpy.data.materials.new(name); nt, p = K.nodes(m); k = N(nt); h = k('HairInfo').outputs['Random']
    nt.links.new(k('VectorMath', {0: col[:3], 3: k.m('MULTIPLY_ADD', h, var*2, 1-var)}, operation='SCALE').outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = spec; p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Sheen Roughness'].default_value = .4; return m
class Feld:
    """Hoehenfeld in mm auf dem Rechteck x0..x1, y0..y1"""
    def __init__(s, x0, x1, y0, y1, d=.25):
        s.b = (x0, x1, y0, y1); s.d = d; s.x = np.arange(x0, x1+d, d); s.y = np.arange(y0, y1+d, d); s.X, s.Y = np.meshgrid(s.x, s.y); s.Z = np.zeros_like(s.X)
    def __call__(s, x, y, Z=None): return map_coordinates(s.Z if Z is None else Z, [(y-s.b[2])/s.d, (x-s.b[0])/s.d], order=1, mode='nearest')
    def rausch(s, L, seed, asp=1.):
        r = np.random.default_rng(seed); f = gaussian_filter(r.normal(size=(300, 300)), 6, mode='wrap'); f /= f.std(); return map_coordinates(f, [s.Y*18/L+900, s.X*18/L/asp+900], order=1, mode='grid-wrap')
def gestrick(F, mat, W=1.12, C=.80, plies=2, fuzz=22000, fmat=None, weg=None, frei=None):
    x0, x1, y0, y1 = F.b; nw = int((x1-x0)/W); nc = int((y1-y0)/C); q = 14; th = np.arange(nw*q+1)/q*2*np.pi
    rng = np.random.default_rng(2); X = th[None]/(2*np.pi)*W + .20*W*np.sin(2*th)[None]*np.ones((nc, 1)); Y = (np.arange(nc)[:, None]*C) + .98*C*np.cos(th)[None]; Zl = -.21*np.cos(2*th)[None] + .10*np.cos(th)[None]
    un = gaussian_filter(rng.normal(size=(nc, nw*q+1)), (1.2, 6)); un /= un.std(); X = X + x0 + .03*un; Y = Y + y0 + .025*np.roll(un, 77, 1)
    P = np.stack([X, Y, F(X, Y) + Zl], -1)
    # in Stuecke teilen (schnellere Beschleunigungsstruktur, Farbe schwankt weniger streifig)
    st = q*8; seg = [P[:, i:i+st+1] for i in range(0, P.shape[1]-1, st) if P[:, i:i+st+1].shape[1] == st+1]; P = np.concatenate(seg)
    if weg is not None: P = P[~weg(P[:, st//2, 0], P[:, st//2, 1])]
    if plies > 1: Q = zwirn(P, .135, plies, 2.3, rng.random(len(P))*6); kurven('strick', Q, .165, mat)
    else: kurven('strick', P, .27, mat)
    if fuzz:
        n = 9; x = rng.uniform(x0, x1, fuzz); y = rng.uniform(y0, y1, fuzz); a = rng.uniform(0, 6.28, fuzz); L = rng.uniform(.5, 2.0, fuzz); L = np.where(frei(x, y), 0.01, L) if frei else L; u = np.linspace(0, 1, n)[None]; kr = rng.normal(0, 1.6, (fuzz, 1))
        an = a[:, None] + kr*u; xx = x[:, None] + np.cumsum(np.cos(an), 1)*L[:, None]/n; yy = y[:, None] + np.cumsum(np.sin(an), 1)*L[:, None]/n; h = rng.uniform(.15, .75, (fuzz, 1))
        kurven('flaum', np.stack([xx, yy, F(xx, yy) + .22 + h*np.sin(np.pi*u*.8)], -1), .011, fmat or mat)
def naht(F, pts, mat, L=2.7, luecke=.55, r=.2, tief=.0):
    """Steppstich entlang eines Punktzugs (mm)"""
    p = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s0 = np.arange(0, d[-1]-L, L); t = np.linspace(0, 1, 13)
    s = s0[:, None] + luecke/2 + t[None]*(L-luecke); x = np.interp(s, d, p[:, 0]); y = np.interp(s, d, p[:, 1]); e = np.clip(1-(2*t-1)**8, 0, 1)
    P = np.stack([x, y, F(x, y) + tief - .45 + .75*e[None]], -1); kurven('naht', zwirn(P, r*.5, 3, 1.5, np.random.default_rng(1).random(len(P))*6), r*.62, mat)
def sticken(M, px, F, x0, y0, R=.20):
    """Maske (Zeile 0 oben, px je mm) -> Stiche als Kurven. Schmale Teile Satinstich quer zur Form, breite Teile Fuellstich"""
    m = M > .5; dt = edt(m)/px; H, W = m.shape; S = []
    kern = dt >= 3.4; fuell = (edt(~kern)/px <= 3.45) & m if kern.any() else np.zeros_like(m)
    sat = m & ~fuell; innen = edt(sat)/px > .45
    if fuell.any(): sat = sat & (edt(~innen)/px <= 1.) if innen.any() else sat & False       # schmale Reste zum Fuellstich
    fuell = m & ~sat
    gy, gx = np.gradient(gaussian_filter(dt, .15*px)); c2 = gaussian_filter((gx*gx-gy*gy)*m, .75*px); s2 = gaussian_filter(2*gx*gy*m, .75*px); phi = .5*np.arctan2(s2, c2)
    ziel = sat; mfein = m
    def chord(x, y, a):
        c, s = np.cos(a), np.sin(a); e = []
        for sg in (1, -1):
            t = np.arange(0, 9*px, 1.); xi = np.clip((x+sg*t*c).astype(int), 0, W-1); yi = np.clip((y+sg*t*s).astype(int), 0, H-1); k = ziel[yi, xi]; n = np.argmin(k) if not k.all() else len(t)-1; e.append((x+sg*n*c, y+sg*n*s))
        return e
    WI = np.arange(12)*np.pi/12
    def bester(x, y):
        a = phi[int(y), int(x)]; e = chord(x, y, a); L = np.hypot(e[0][0]-e[1][0], e[0][1]-e[1][1]); alt = [(np.hypot(q[0][0]-q[1][0], q[0][1]-q[1][1]), w, q) for w in WI for q in (chord(x, y, w),)]; mn = min(alt, key=lambda v: v[0])
        return (a, e, L) if L < 1.45*mn[0]+.2*px else (mn[1], mn[2], mn[0])
    # Satinstich: Nachbar an Nachbar
    ab = .34*px; besetzt = np.zeros_like(m); inn = ziel & (dt*px > min(6, .25*px)); ys, xs = np.where(inn); order = np.argsort(-dt[ys, xs]); zaehl = 0
    for o in order[::7]:
        y, x = ys[o], xs[o]
        if besetzt[y, x]: continue
        Q = [(float(x), float(y))]
        while Q and zaehl < 9000:
            x, y = Q.pop(); xi, yi = int(x), int(y)
            if not (0 <= xi < W and 0 <= yi < H) or not ziel[yi, xi] or besetzt[yi, xi]: continue
            a, ((xa, ya), (xb, yb)), L = bester(x, y)
            # Einmuendungen: kein Stich laeuft in den Nachbararm hinein
            mx, my = (xa+xb)/2, (ya+yb)/2; dm = max(dt[int(np.clip(my, 0, H-1)), int(np.clip(mx, 0, W-1))] if L < 3*dt[yi, xi]*px else 0, dt[yi, xi])*px; lim = 1.45*dm+.25*px; ca, sa = np.cos(a), np.sin(a)
            la = np.hypot(xa-x, ya-y); lb = np.hypot(xb-x, yb-y); q = np.hypot(mx-x, my-y); la = min(la, lim+q); lb = min(lb, lim+q); xa, ya, xb, yb = x+la*ca, y+la*sa, x-lb*ca, y-lb*sa; L = la+lb
            if L < .35*px: besetzt[yi, xi] = 1; continue
            t = np.linspace(0, 1, int(L)+2); X = xa+(xb-xa)*t; Y = ya+(yb-ya)*t; r = ab*.78
            for ox in np.arange(-r, r+.5, 1.): 
                bx = np.clip((X - ox*np.sin(a)).astype(int), 0, W-1); by = np.clip((Y + ox*np.cos(a)).astype(int), 0, H-1); besetzt[by, bx] = 1; besetzt[by, np.clip(bx+1, 0, W-1)] = 1
            S.append((xa, ya, xb, yb, 0)); zaehl += 1; mx, my = (xa+xb)/2, (ya+yb)/2
            for sg in (-1, 1): Q.append((mx - sg*ab*np.sin(a), my + sg*ab*np.cos(a)))
    # Luecken an Aussenbogen mit kurzen Zwischenstichen schliessen
    if ziel.any():
        frei = edt(ziel & (besetzt == 0)); ys, xs = np.where(frei > .055*px)
        for o in np.argsort(-frei[ys, xs]):
            y, x = ys[o], xs[o]
            if besetzt[y, x]: continue
            a = phi[y, x]; e = []
            for sg in (1, -1):
                n = 0
                while n < 9*px:
                    xi, yi = int(x+sg*(n+1)*np.cos(a)), int(y+sg*(n+1)*np.sin(a))
                    if not (0 <= xi < W and 0 <= yi < H) or not ziel[yi, xi] or (besetzt[yi, xi] and n > .5*px): break
                    n += 1
                e.append((x+sg*n*np.cos(a), y+sg*n*np.sin(a)))
            (xa, ya), (xb, yb) = e; L = np.hypot(xa-xb, ya-yb); t = np.linspace(0, 1, int(L)+2); r = .2*px
            for ox in np.arange(-r, r+.5, .7): besetzt[np.clip((ya+(yb-ya)*t+ox*np.cos(a)).astype(int), 0, H-1), np.clip((xa+(xb-xa)*t-ox*np.sin(a)).astype(int), 0, W-1)] = 1
            if L > .4*px: S.append((xa, ya, xb, yb, 0))
    nS = len(S)
    def reihen(f2, grad, reihe, SL, art):
        yy, xx = np.where(f2); a = np.radians(grad); c, s = np.cos(a), np.sin(a); u = xx*c+yy*s; v = -xx*s+yy*c
        for j, vv in enumerate(np.arange(v.min()+reihe/2, v.max(), reihe)):
            t = np.arange(u.min()-2, u.max()+2); X = t*c-vv*s; Y = t*s+vv*c; xi, yi = np.round(X).astype(int), np.round(Y).astype(int); ok = (xi >= 0)&(yi >= 0)&(xi < W)&(yi < H); k = np.zeros(len(t), bool); k[ok] = f2[yi[ok], xi[ok]]
            e = np.flatnonzero(np.diff(np.r_[0, k.astype(int), 0]))
            for i0, i1 in zip(e[::2], e[1::2]):
                t0, t1 = t[i0], t[i1-1]
                if t1-t0 < .35*px: continue
                off = (j*.382 % 1)*SL; g = np.arange(np.ceil((t0-off)/SL), np.floor((t1-off)/SL)+1)*SL+off; g = np.r_[t0, g[(g > t0+.8*px)&(g < t1-.8*px)], t1]
                for q0, q1 in zip(g[:-1], g[1:]): S.append((q0*c-vv*s, q0*s+vv*c, q1*c-vv*s, q1*s+vv*c, art))
    # Fuellstich: Reihen unter festem Winkel, Einstiche versetzt; darunter Unterlage
    if fuell.any(): reihen(fuell, -24, .33*px, 3.9*px, 1)
    un = dt > .38
    if un.any(): reihen(un, 62, .30*px, 5*px, 2)
    S = np.array(S, float); print('Stiche', nS, len(S)-nS); rng = np.random.default_rng(5); n = 17; t = np.linspace(0, 1, n)[None]
    A = np.stack([x0+S[:, 0]/px, y0-S[:, 1]/px], 1); B = np.stack([x0+S[:, 2]/px, y0-S[:, 3]/px], 1); art = S[:, 4:5]; L = np.hypot(*(A-B).T)[:, None]
    J = rng.normal(0, .035, A.shape); d = (B-A)/np.maximum(L, 1e-6); A = A+J-d*.05; B = B+J+d*.05
    XY = A[:, None]*(1-t[..., None]) + B[:, None]*t[..., None]; w = (2*t-1); bogen = np.sqrt(np.clip(1-np.abs(w)**2.4, 0, 1))
    h = np.where(art == 0, (.42+.115*np.minimum(L, 8))*bogen + .02, .62+.13*bogen-.34*np.abs(w)**14*(1-.0)) + rng.normal(0, .02, (len(S), 1)); h = np.where(art == 2, .10, h)
    # Fuellstich am Rand abrunden
    dr = map_coordinates(dt, [np.clip((y0-XY[..., 1])*px, 0, H-1), np.clip((XY[..., 0]-x0)*px, 0, W-1)], order=1); h = np.where(art == 1, h*np.clip(.45+dr/.9, 0, 1), h)
    e = np.abs(w)**30; Z = F(XY[..., 0], XY[..., 1]) + .30 + h - .7*e
    return np.concatenate([XY, Z[..., None]], -1), m
def kragen(F, cx, cy, r, dick, rippe, br):
    d = np.hypot(F.X-cx, F.Y-cy) - r                       # innen (negativ) liegt das Buendchen
    an = np.arctan2(F.Y-cy, F.X-cx)*r; b = 1/(1+np.exp(np.clip(d/.55, -40, 40))); F.Z += b*(dick + rippe*np.cos(2*np.pi*an/3.3)*np.clip(-d/2, 0, 1)) - 1.0*np.exp(-(d/.9)**2) + .5*np.exp(-((d-3)/2.2)**2)
    a = np.linspace(np.pi*.9, np.pi*2.1, 700); return lambda o: np.c_[cx+(r+o)*np.cos(a), cy+(r+o)*np.sin(a)]
def imfeld(F, p, rand=3): 
    k = (p[:, 0] > F.b[0]+rand) & (p[:, 0] < F.b[1]-rand) & (p[:, 1] > F.b[2]+rand) & (p[:, 1] < F.b[3]-rand); return p[k]
def stoffmat(st): 
    c = stoff(st); hell = lum(st) > .25; return garnmat('stoff', c, .85, .22, .07, .12 if hell else .06), garnmat('flaum', tuple(np.clip(np.array(c[:3])*1.1+(.0 if hell else .012), 0, .85))+(1,), .8, .2, .2, 0), hell
def licht(hell, k=1.):
    bpy.context.scene.view_settings.exposure = .35 if hell else .15
    K.world(color='#e9edf4', strength=.27 if hell else .40); f = 1.9*k
    K.area('key', (-9, 7, 6.5), (0, 0, 0), 5, 1250*f, (1, .96, .91)); K.area('kante', (7, 11, 6), (0, 1, 0), 4.5, 620*f, (.92, .96, 1)); K.area('vorn', (2, -9, 9), (0, 0, 0), 6, 170*f)
def einpassen(mk, bmax, hmax, px):
    M = maske(mk, 1800); h, w = M.shape; b = min(bmax, hmax*w/h); f = b*px/w; M = gaussian_filter(M, .35/f if f < 1 else 0); return np.clip(zoom(M, (round(h*f)/h, b*px/w), order=1), 0, 1), b, b*h/w
def stick(mk, st, dr, aus, g=1200):
    s = szene(g, 14, .1); s.cycles_curves.shape = 'THICK'; mat, fm, hell = stoffmat(st); F = Feld(-72, 72, -52, 104)
    F.Z += 2.4*F.rausch(52, 3) + .7*F.rausch(20, 8, 1.6); kr = kragen(F, 34, 118, 66, 2.6, .55, 0)
    px = 18; M, b, h = einpassen(mk, 57, 46, px); x0, y0 = -b/2, h/2; M = np.pad(M, px); x0 -= 1; y0 += 1
    # Stickerei zieht den Stoff ein: flach darunter, feine Wellen am Rand
    yy = np.clip(((y0-F.Y)*px), -1e5, 1e5); xx = (F.X-x0)*px; m0 = map_coordinates((M > .5).astype(np.float32), [yy, xx], order=1, cval=0) > .5; d = edt(~m0)*F.d
    glatt = gaussian_filter(F.Z, 14/F.d*.5); e = np.exp(-(d/7)**2); F.Z = F.Z*(1-.7*e) + glatt*.7*e; F.Z += -.55*np.exp(-(d/1.5)**2) + .42*np.exp(-((d-3.6)/2.6)**2)*(1+.9*F.rausch(7, 21)) + .22*np.exp(-d/9)*F.rausch(6, 22)*(d > .5)
    gestrick(F, mat, plies=2, fmat=fm)
    fad = garnmat('garn', garnf(dr), .34, .55, .035, 0); P, _ = sticken(M, px, F, x0, y0); rng = np.random.default_rng(3); ph = rng.random(len(P))*6.28
    kurven('garn', zwirn(P, .105, 5, 2.6, ph, .8), .078, fad)
    fs = garnmat('nf', stoff(st), .5, .4, .05); 
    for o in (2.2, 4.9): naht(F, imfeld(F, kr(o)), fs, r=.2, tief=.12)
    licht(hell); c = K.camera(90, 1.0); K.look(c, (1.6, -10.4, 14.2), (0, .35, 0), roll=-.10, focus=(0, .1, .1)); c.data.lens = 36*17.6/9.6; c.data.dof.aperture_fstop = float(os.environ.get('FS', .18)); tone(aus)
def label(mk, st, dr, aus, g=1200, grund=None):
    s = szene(g, 14, .1); s.cycles_curves.shape = 'THICK'; mat, fm, hell = stoffmat(st); F = Feld(-56, 56, -46, 74); F.Z += 1.7*F.rausch(46, 14) + .4*F.rausch(16, 9, 1.8)
    # Saum: doppelt gelegter Stoff unten, Doppelnaht
    ys = -25 + .6*np.sin(F.X/19); F.Z += 1.0/(1+np.exp(np.clip((F.Y-ys-1)/.5, -40, 40))) - .55*np.exp(-((F.Y-ys-1.6)/.8)**2)
    LB, LH = 46., 34.; M, b, h = einpassen(mk, 34, 24.5, 20); lx, ly = 0., 2.
    q = np.maximum(np.abs(F.X-lx)-LB/2, np.abs(F.Y-ly)-LH/2); F.Z = np.where(q < 8, F.Z, F.Z); glatt = gaussian_filter(F.Z, 10/F.d*.5); e = np.clip(1-q/7, 0, 1); e = e*e*(3-2*e); F.Z = F.Z*(1-e)+glatt*e
    nx = LB/2-1.9; F.Z -= .42*np.exp(-((np.abs(F.X-lx)-nx)/1.0)**2)*(np.abs(F.Y-ly) < LH/2)
    F.Z += .35*np.exp(-((q-1.8)/1.6)**2)
    gestrick(F, mat, plies=2, fuzz=14000, fmat=fm, frei=lambda x, y: (np.abs(x-lx) < LB/2+1.5) & (np.abs(y-ly) < LH/2+1.5))
    # Etikett: Kette laengs in Grundfarbe, Schuss in Druckfarbe
    dw, ds = .148, .165; nk = int(LB/dw); ns = int(LH/ds); X = lx-LB/2+(np.arange(nk)+.5)*dw; Y = ly-LH/2+(np.arange(ns)+.5)*ds; XX, YY = np.meshgrid(X, Y)
    fig = map_coordinates(M, [(ly+h/2-YY)*20, (XX-lx+b/2)*20], order=1, cval=0) > .5
    i, j = np.meshgrid(np.arange(nk), np.arange(ns)); b1 = (i+2*j) % 5 == 0; b2 = (i+3*j) % 8 == 0; rng = np.random.default_rng(8)
    G = Feld(*F.b); G.Z = gaussian_filter(F.Z, 2.5) + .80 - .50*np.exp(-np.clip(LB/2-np.abs(F.X-lx), 0, 9)/.45) - .30*np.exp(-np.clip(LH/2-np.abs(F.Y-ly), 0, 9)/.35) + .10*F.rausch(9, 31); B = G(XX, YY)
    zk = np.where(fig, np.where(b2, .055, -.07), np.where(b1, .0, .075)); zs = np.where(fig, np.where(b2, -.03, .085), -.27); zg = np.where(fig, -.25, np.where(b1, .02, -.09))     # eigener Grundschuss, damit die Druckfarbe im Grund nicht durchblitzt
    jx = gaussian_filter(rng.normal(size=XX.shape), (5, .4)); jx *= .012/jx.std(); jy = gaussian_filter(rng.normal(size=XX.shape), (.4, 5)); jy *= .013/jy.std()
    if grund: cg = garnf(grund)
    elif hell: c0 = np.array(stoff(st)[:3]); cg = tuple(np.clip(c0*np.array([.86, .835, .79]), 0, .84))+(1,)
    else: c0 = np.array(stoff(st)[:3]); cg = tuple(c0*1.0+.006)+(1,)
    kurven('kette', np.stack([XX+jx, YY, B+zk], -1).transpose(1, 0, 2), .082, garnmat('kette', cg, .36, .5, .05)); kurven('schuss', np.stack([XX, YY+jy, B+zs], -1), .094, garnmat('schuss', garnf(dr), .36, .5, .04))
    kurven('grundschuss', np.stack([XX, YY+jy, B+zg], -1), .094, garnmat('gs', cg, .40, .45, .05))
    nf = garnmat('nf', cg, .45, .45, .05); G.Z += .05
    for sg in (-1, 1): naht(G, [(lx+sg*nx, ly-LH/2+.3), (lx+sg*nx, ly+LH/2+1.5)], nf, L=2.6, r=.17)
    fs = garnmat('nf2', stoff(st), .5, .4, .05); x = np.linspace(-54, 54, 500)
    for o in (0, -4.2): naht(F, np.c_[x, -25+.6*np.sin(x/19)+o-1.2], fs, r=.2, tief=.1)
    licht(hell); c = K.camera(90, 1.); K.look(c, (-1.5, -7.6, 13.2), (0, .12, 0), roll=.09, focus=(0, .1, .1)); c.data.lens = 36*15.3/6.9; c.data.dof.aperture_fstop = float(os.environ.get('FS', .22)); tone(aus)
