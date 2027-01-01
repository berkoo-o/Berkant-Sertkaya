# Eigene Tuchrechnung: Vorderteil als Gitter, liegt auf der Unterlage, wird stellenweise zusammengeschoben und wirft Falten.
import sys, os, time, numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
import schnitt as S
seed = int(sys.argv[1]); out = sys.argv[2]; IT = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
P = lambda k, d: float(os.environ.get(k, d)); h = .7
gx = np.arange(-46, 46.01, h); gy = np.arange(-70, 4.01, h); X, Y = np.meshgrid(gx, gy); xy = np.c_[X.ravel(), Y.ravel()]
B, _ = S.outline(True, .5); m = S.inside(B, xy).reshape(X.shape); M = m
def noise(L, s, ang=0, asp=1.):
    r = np.random.default_rng(s); f = gaussian_filter(r.normal(size=(420, 420)), 6, mode='wrap'); f /= f.std(); c, t = np.cos(ang), np.sin(ang)
    return map_coordinates(f, [((-X*t+Y*c)*asp*18/L + 2000), ((X*c+Y*t)*18/L + 2000)], order=1, mode='grid-wrap')
ax = np.abs(X); sg = np.sign(X); un = np.clip((-Y-12)/50, 0, 1)
U = -P('KX', .034)*X*(.45 + .8*un); V = -P('KY', .012)*(Y+34)
U += P('WA', .75)*noise(22, seed+1); V += P('WA', .75)*noise(22, seed+2)
sl = np.clip((ax-17)/15, 0, 1); sl = sl*sl*(3-2*sl); a = -P('ROT', .15)*sl*sg*np.where(X > 0, 1.2, .8); cx, cy = sg*25, -9
dx, dy = X-cx, Y-cy; U += dx*(np.cos(a)-1) - dy*np.sin(a); V += dx*np.sin(a) + dy*(np.cos(a)-1)
T = np.stack([X+U, Y+V], -1); p = np.zeros(X.shape+(3,), np.float32); p[..., :2] = T
wa = np.exp(-(((ax-24)/9)**2 + ((Y+20)/12)**2)); ws = np.exp(-(((ax-35)/8)**2 + ((Y+17)/10)**2)); hals = np.clip(1-np.exp(-(S.dist(S.neck(True), np.c_[ax.ravel(), Y.ravel()])[0].reshape(X.shape)/6)**2), 0, 1)
wl = P('LAM', 8.5)
f = un*noise(wl, seed+3, 1.45, 2.4) + 1.3*wa*np.where(X > 0, noise(wl, seed+4, 2.2, 2.6), noise(wl, seed+5, .95, 2.6)) + .8*ws*np.where(X > 0, noise(wl, seed+7, 1.0, 2), noise(wl, seed+8, 2.1, 2)) + .55*noise(wl*1.6, seed+6)
p[..., 2] = .25 + P('AMP', 1.6)*hals*np.clip(f+.1, 0, 2.2)
fam = []
for i, j, k in ((0, 1, 1), (1, 0, 1), (1, 1, .55), (1, -1, .55), (0, 2, P('B2', .5)), (2, 0, P('B2', .5)), (0, 4, P('B4', .16)), (4, 0, P('B4', .16)), (3, 3, P('B4', .16)*.8), (3, -3, P('B4', .16)*.8)):
    H, W = X.shape; a_ = (slice(0, H-i), slice(max(0, -j), W-max(0, j))); b_ = (slice(i, H), slice(max(0, j), W-max(0, -j))); fam.append((a_, b_, (m[a_] & m[b_]).astype(np.float32)[..., None]*k, h*np.hypot(i, j), i+abs(j) > 2 or (i, j) in ((0, 2), (2, 0))))
cnt = np.zeros(X.shape+(1,), np.float32)
for a_, b_, w, L, _ in fam: cnt[a_] += w; cnt[b_] += w
cnt = np.maximum(cnt, 1); vel = np.zeros_like(p); t0 = time.time(); boden = .22 + P('BOD', .28)*np.clip(noise(15, seed+11)+.5, 0, 2.5)*hals + P('BO2', .20)*np.clip(noise(6.5, seed+12, 1.2, 2.6), 0, 2.5)*hals*(.35+.65*un); mm = m[..., None]
for it in range(IT):
    Z = T; g = P('G', .0022)*min(1, it/(IT*.3))
    old = p.copy(); p += vel*.9; p[..., 2] -= g
    for _ in range(3):
        d = np.zeros_like(p)
        for a_, b_, w, L, bend in fam:
            e = p[b_]-p[a_]; l = np.sqrt((e*e).sum(-1, keepdims=True))+1e-9; c = (l-L)/l*.5*w*e
            d[a_] += c; d[b_] -= c
        p += 1.5*d/cnt
        p[..., 2] = np.maximum(p[..., 2], boden)
    auf = np.clip((.5-p[..., 2:])/.25, 0, 1); p[..., :2] += (Z-p[..., :2])*(P('Z0', .004)+P('Z1', .05)*auf)
    fr = auf[..., 0:1]*.5; p[..., :2] -= (p[..., :2]-old[..., :2])*fr
    vel = (p-old)*mm
p[~m] = 0
print(seed, 'zeit', round(time.time()-t0, 1), 'z', np.percentile(p[m][:, 2], [50, 80, 95, 99.9]))
# nach aussen fortsetzen
d = p - np.stack([X, Y, 0*X], -1); i = distance_transform_edt(~m, return_distances=False, return_indices=True); d = d[i[0], i[1]]
np.savez_compressed(out, d=d.astype(np.float32), gx=gx, gy=gy, m=m)
