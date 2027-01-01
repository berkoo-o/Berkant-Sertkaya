"""Nachtkarte aus echten Daten: Stadtlichter nach Lage und Einwohnerzahl (GeoNames über all-the-cities), Küsten und Grenzen aus Natural Earth."""
import json, numpy as np, time
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from geo import Karte
LO0, LO1, LA0, LA1 = 0., 18., 46., 60.5; PX, PY = 170, 270          # Pixel je Grad
W, H = round((LO1 - LO0) * PX), round((LA1 - LA0) * PY); R = np.random.default_rng(7)
xy = lambda p: np.stack([(np.asarray(p)[..., 0] - LO0) * PX, (LA1 - np.asarray(p)[..., 1]) * PY], -1)
def maske(K, namen, ss=2):
    im = Image.new('L', (W * ss, H * ss)); d = ImageDraw.Draw(im)
    for n in namen:
        for p in K.ringe(n):
            for i, r in enumerate(p): d.polygon([tuple(q) for q in xy(r) * ss], fill=255 if i == 0 else 0)
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
if __name__ == '__main__':
    t0 = time.time(); K = Karte(); S = [s for s in json.load(open('staedte.json')) if LO0 - .3 < s[2] < LO1 + .3 and LA0 - .3 < s[3] < LA1 + .3]; P = np.array([(s[2], s[3]) for s in S]); N = np.array([max(s[4], 300) for s in S], float); print(len(S), 'Orte', int(N.sum() / 1e6), 'Mio.')
    # Lichtpunkte je Ort: Straßen und Häuser, dicht in der Mitte
    n = np.clip(N / 420, 3, 7000).astype(int); i = np.repeat(np.arange(len(S)), n); rk = .50 * (N[i] / 1000) ** .40 * np.sqrt(-np.log(R.uniform(1e-3, 1, len(i)))) ** 1.25; w = R.uniform(0, 2 * np.pi, len(i)); la = P[i, 1] + rk * np.sin(w) / 111.; lo = P[i, 0] + rk * np.cos(w) / (111. * np.cos(np.radians(P[i, 1]))); g = R.lognormal(0, .7, len(i)) * (.35 + .65 * np.clip(N[i] / 60000, 0, 1) ** .3)
    A = np.zeros((H, W), np.float32); q = xy(np.stack([lo, la], 1)); np.add.at(A, (np.clip(q[:, 1], 0, H - 1).astype(int), np.clip(q[:, 0], 0, W - 1).astype(int)), g)
    # Fernstraßen: größere Orte mit ihren nächsten größeren Nachbarn verbinden
    gr = np.where(N > 22000)[0]; m = np.cos(np.radians(51.)); T = cKDTree(P[gr] * (m, 1)); B = Image.new('F', (W, H)); d = ImageDraw.Draw(B); seen = set()
    for a, (D_, J) in enumerate(zip(*T.query(P[gr] * (m, 1), 4))):
        for dd, b in zip(D_[1:], J[1:]):
            k = (min(a, b), max(a, b))
            if dd < .55 and k not in seen: seen.add(k); p, r = P[gr[a]], P[gr[b]]; s = np.linspace(0, 1, 9)[:, None]; off = np.cumsum(R.normal(0, .011, (9, 2)), 0); off -= off[-1] * s; d.line([tuple(v) for v in xy(p + (r - p) * s + off)], fill=1., width=1)
    B = np.array(B, np.float32) * (R.random((H, W)) < .55) * R.uniform(.4, 1.3, (H, W)); land = maske(K, list(K.L)); L_ = A * .55 + B * .30; L_ *= land > .4
    fein = gaussian_filter(L_, .62) * 2.2; hof = gaussian_filter(L_, 5.) * .55 + gaussian_filter(L_, 22.) * .30; E = fein + hof; E = E / np.percentile(E[E > .02], 99.2); E = 1 - np.exp(-1.7 * E); print('Licht', round(time.time() - t0, 1), 's', E.max(), E.mean())
    Image.fromarray((np.clip(E, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save('nk_licht.png')
    M = np.stack([maske(K, ['Netherlands']), maske(K, ['Germany']), land], 2); Image.fromarray((M * 255).astype(np.uint8)).save('nk_maske.png')
    # Grenzen: NL–DE kräftig (rot), alle übrigen zart (grün), Küste (blau)
    G = Image.new('RGB', (W, H)); d = ImageDraw.Draw(G); alle = {}
    for nme in K.L:
        for a in K.boegen(nme): alle[a] = alle.get(a, 0) + 1
    for a, c in alle.items():
        q = xy(K.A[a]); 
        if q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].max() < 0 or q[:, 1].min() > H: continue
        d.line([tuple(v) for v in q], fill=(0, 255, 0) if c > 1 else (0, 0, 160), width=2)
    for g_ in K.grenze('Netherlands', 'Germany'): d.line([tuple(v) for v in xy(g_)], fill=(255, 0, 0), width=3, joint='curve')
    Image.fromarray(np.clip(gaussian_filter(np.asarray(G, np.float32), (.7, .7, 0)) * 1.3, 0, 255).astype(np.uint8)).save('nk_grenzen.png'); print(W, H, round(time.time() - t0, 1), 's')
    v = np.asarray(Image.open('nk_licht.png').resize((W // 3, H // 3), Image.LANCZOS), np.float32) / 255; g_ = np.asarray(Image.open('nk_grenzen.png').resize((W // 3, H // 3), Image.LANCZOS), np.float32) / 255; c = v[..., None] * np.array([1, .72, .38]) + g_[..., :1] * np.array([1, .2, .15]) + g_[..., 1:2] * .25 + np.array([.02, .03, .06]); Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save('nk_ansicht.jpg', quality=88)
