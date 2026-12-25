# Wappenbilder freistellen, NI und SH kantenrein hochrechnen, Schild-Umriss mit weißem Rand bestimmen: python -I bilder.py <rohordner> <zielordner>
# Ergebnis je Land: <k>_f.png (Farbe, Rand weiß), <k>_h.png (Relief), umriss.json (Umriss in Schildkoordinaten: x −…+, z 0 = Unterkante … HOCH)
import cv2, json, sys, numpy as np
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as g1
ROH, ZIEL = sys.argv[1:3]; HB = 1060; RP = 62; HOCH = .285; aus = {}   # Wappen 1060 px hoch, ringsum 62 px weißer Emaille-Rand und Luft
PAL = {'NI': [(255, 255, 255), (222, 0, 0), (0, 0, 0)], 'SH': [(255, 215, 0), (31, 73, 157), (215, 25, 16), (0, 0, 0), (255, 255, 255)]}
def flach(bgr, a, pal):
    """Flächenfarben: vierfach vergrößern, jedem Punkt eine Farbe zuordnen, Kanten glätten"""
    Z = 6; h, w = a.shape; g = lambda q, ip=cv2.INTER_LANCZOS4: cv2.resize(q, (w * Z, h * Z), interpolation=ip); rgb = np.clip(g(bgr[..., ::-1].astype(np.float32)), 0, 255); al = np.clip(g(a.astype(np.float32)), 0, 1); P = np.array(pal, np.float32); d = np.stack([((rgb - p) ** 2).sum(-1) for p in P]); lab = d.argmin(0)
    q = np.stack([gf((lab == i).astype(np.float32), 2.6) for i in range(len(P))]); lab = q.argmax(0); return P[lab], (gf(al, 2.) > .5).astype(np.float32)
for k in ('SH', 'NI', 'NW', 'SL', 'HB'):
    im = cv2.imread(f'{ROH}/{k}.png', -1); ys, xs = np.where(im[..., 3] > 12); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; a = im[..., 3] / 255.; bgr = im[..., :3]
    if k in PAL:
        print(k, [tuple(int(v) for v in c) for c in np.unique(bgr[..., ::-1][a > .99].reshape(-1, 3) // 8 * 8, axis=0, return_counts=True)[0][np.argsort(-np.unique(bgr[..., ::-1][a > .99].reshape(-1, 3) // 8 * 8, axis=0, return_counts=True)[1])[:6]]]); rgb, a = flach(bgr, a, PAL[k])
    else: rgb = bgr[..., ::-1].astype(np.float32)
    w = round(rgb.shape[1] * HB / rgb.shape[0]); vor = cv2.resize((rgb * a[..., None]).astype(np.float32), (w, HB), interpolation=cv2.INTER_AREA); al = cv2.resize(a.astype(np.float32), (w, HB), interpolation=cv2.INTER_AREA); pad = lambda q: np.pad(q, ((RP, RP), (RP, RP)) + ((0, 0),) * (q.ndim - 2)); vor, al = pad(vor), pad(al); f = vor + 250. * (1 - al[..., None]); H, W = al.shape
    ma = (al > .5).astype(np.uint8); kr = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2); big = np.pad(ma, 80); big = cv2.morphologyEx(big, cv2.MORPH_CLOSE, kr(34 if k == 'HB' else 12))[80:-80, 80:-80]; rand = cv2.dilate(big, kr(34)); rand = cv2.morphologyEx(np.pad(rand, 80), cv2.MORPH_CLOSE, kr(40))[80:-80, 80:-80]
    c = max(cv2.findContours(rand, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float); c = np.stack([g1(c[:, i], 7, mode='wrap') for i in (0, 1)], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T))]; n = 360; u = np.linspace(0, s[-1], n, endpoint=False); c = np.stack([np.interp(u, s, np.r_[c[:, i], c[0, i]]) for i in (0, 1)], 1)
    m = HOCH / np.ptp(c[:, 1]); mx = (c[:, 0].min() + c[:, 0].max()) / 2; mx = W / 2 if abs(mx - W / 2) < 6 else mx; un = c[:, 1].max(); P = np.stack([(c[:, 0] - mx) * m, (un - c[:, 1]) * m], 1)
    if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0: P = P[::-1]
    aus[k] = dict(P=[[round(v, 6) for v in q] for q in P], x0=-mx * m, x1=(W - mx) * m, z0=(un - H) * m, z1=un * m)          # Lage des Bildes in Schildkoordinaten
    g = f.mean(-1) / 255 * .55 + .45 * np.maximum(f[..., 0], f[..., 1]) / 255; hoch = gf(np.where(f.max(-1) < 70, 0., .65 + .35 * g), 2.2) * al + (1 - al) * .55; hoch = gf(hoch, 1.6)
    cv2.imwrite(f'{ZIEL}/{k}_f.png', np.clip(f[..., ::-1], 0, 255).astype(np.uint8)); cv2.imwrite(f'{ZIEL}/{k}_h.png', np.clip(hoch * 255, 0, 255).astype(np.uint8)); print(k, W, H, 'Breite', round(np.ptp(P[:, 0]), 4))
json.dump(aus, open(f'{ZIEL}/umriss.json', 'w'))
