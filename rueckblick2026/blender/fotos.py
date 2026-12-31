# fotos.py foto anim <breite> <spp> <ordner> <f0> <f1>: schreibt die reinen Fotobilder (die Montage rechnet sie danach endgültig, hier entsteht schon das fertige Bild ohne Korn)
import sys, os; import cv2, numpy as np, filmplan as P, fotolage as L
w, D, a, b = int(sys.argv[3]), sys.argv[5], int(sys.argv[6]), int(sys.argv[7]); os.makedirs(D, exist_ok=True); FO = {'jan': 1, 'mrz': 3, 'apr': 4, 'aug': 8, 'sep': 9}
for f in range(a, b):
    p = f'{D}/f{f:04d}.png'
    if os.path.exists(p): continue
    t = f / P.FPS; k = next(k for k, (x, y, c, d) in P.FOTOS.items() if x <= t < (d or next(q for q, r, A, B in P.FLUEGE if A == FO[k])))
    cv2.imwrite(p + '.neu.png', np.clip(np.round(L.bild(k, t, w)), 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(p + '.neu.png', p)
