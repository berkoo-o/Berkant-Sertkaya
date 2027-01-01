# Schnittmuster des T-Shirts (cm, y nach oben). Vorder- und Rueckenteil, Ausschnitt samt Buendchen.
import numpy as np
BAND = 2.3
def res(p, h):
    p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(2, int(round(d[-1] / h)) + 1)
    s = np.linspace(0, d[-1], n); return np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1)
def bez(a, b, c, n=30):
    t = np.linspace(0, 1, n)[:, None]; a, b, c = map(np.array, (a, b, c)); return (1-t)**2*a + 2*t*(1-t)*b + t*t*c
NK = (7.4, .7)
SH = np.concatenate([[NK], bez((26.5, -4.3), (28.8, -5.0), (30.8, -6.5)), [(43.0, -15.8)]])     # Schulter bis Aermelkante
CUFF = np.array([(43.0, -15.8), (32.2, -31.0)])
SIDE = np.concatenate([[(32.2, -31.0)], bez((30.6, -29.9), (29.1, -28.9), (28.9, -32.5)), [(28.6, -67)]])
HEM = np.array([(28.6, -67), (0, -67.4)])
def neck(front):
    d = 8.6 if front else 1.0; t = np.linspace(0, np.pi/2, 80); e = 2/2.25
    return np.stack([NK[0]*np.cos(t)**e, NK[1] - d*np.sin(t)**e], 1)            # Oeffnungskante, rechts nach Mitte
ARM = bez((27.6, -4.75), (25.6, -16), (29.4, -30.3), 60)                    # Ansatznaht des Aermels
def mir(p): return np.stack([-p[::-1, 0], p[::-1, 1]], 1)
def outline(front, h):
    """geschlossener Rand; liefert Punkte und Kennung: 1 = gemeinsame Naht, 0 = offene Kante"""
    r = [(res(SH, h), 1), (res(CUFF, h), 0), (res(SIDE, h), 1), (res(HEM, h), 0)]; P = []; K = []
    for q, k in r: P.append(q[:-1]); K += [k]*(len(q)-1)
    P = np.concatenate(P); K = np.array(K); 
    # Endpunkte der Naehte gehoeren zur Naht
    sel = [np.allclose(p, CUFF[0]) or np.allclose(p, CUFF[1]) or np.allclose(p, HEM[0]) for p in P]; K[sel] = 1
    mid = np.array([[0, -67.4]]); nk = res(neck(front), h*.8)
    PR = np.concatenate([P, mid]); KR = np.r_[K, 0]
    L = mir(P); LK = K[::-1]
    N = np.concatenate([mir(nk)[1:], nk[::-1][1:-1]])                            # links nach rechts entlang des Ausschnitts
    return np.concatenate([PR, L, N]), np.r_[KR, LK, np.zeros(len(N), int)]
def inside(poly, pts):
    x, y = pts[:, 0], pts[:, 1]; c = np.zeros(len(pts), bool); a = poly; b = np.roll(poly, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 == y1: continue
        m = (y0 > y) != (y1 > y); c ^= m & (x < (x1-x0)*(y-y0)/(y1-y0) + x0)
    return c
def dist(line, pts):
    from scipy.spatial import cKDTree
    l = res(line, .05); d, i = cKDTree(l).query(pts, workers=4); return d, i*.05
