# Zeitfilter gegen „kochendes“ Restrauschen in Blender-Videos: jedes Bild wird mit seinen Nachbarn entlang der Bewegung gemittelt.
#   python kit/zeitfilter.py <eingang/f%04d.png> <ausgang/f%04d.png> <anzahl> [radius 3] [von] [bis] [--schleife]
# Bewegung aus dem optischen Fluss (OpenCV DIS); passt ein Nachbar an einer Stelle nicht (verdeckt, neues Licht), zählt er dort nicht mit.
# Fertige Bilder werden übersprungen; mehrere Abschnitte können gleichzeitig laufen.
import sys, os, functools; import cv2, numpy as np
cv2.setNumThreads(1)
def filtern(ref, nachbarn, sigma=14.):
    """ref und nachbarn: BGR uint8 → gemitteltes Bild"""
    H, W = ref.shape[:2]; r = ref.astype(np.float32); s = r.copy(); w = np.ones((H, W, 1), np.float32); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    grau = lambda b: cv2.GaussianBlur(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), (0, 0), 1.); g0 = grau(ref); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for b in nachbarn:
        fl = cv2.GaussianBlur(dis.calc(g0, grau(b), None), (0, 0), W / 80); m = cv2.remap(b, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        d = cv2.GaussianBlur(np.abs(m - r).max(2), (0, 0), W / 400); aus = (gx + fl[..., 0] < 0) | (gx + fl[..., 0] > W - 1) | (gy + fl[..., 1] < 0) | (gy + fl[..., 1] > H - 1)
        k = np.exp(-(d / sigma) ** 2); k[aus] = 0; k = k[..., None]; s += m * k; w += k
    return np.clip(s / w + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--schleife']; ein, aus, N = a[0], a[1], int(a[2]); R = int(a[3]) if len(a) > 3 else 3; von = int(a[4]) if len(a) > 4 else 0; bis = int(a[5]) if len(a) > 5 else N; loop = '--schleife' in sys.argv
    lade = functools.lru_cache(2 * R + 2)(lambda i: cv2.imdecode(np.fromfile(ein % i, np.uint8), cv2.IMREAD_COLOR)); os.makedirs(os.path.dirname(aus) or '.', exist_ok=True)
    for i in range(von, bis):
        if os.path.exists(aus % i) and os.path.getsize(aus % i) > 5000: continue
        J = [(i + k) % N if loop else i + k for k in range(-R, R + 1) if k]; J = [j for j in J if 0 <= j < N]
        cv2.imencode('.png', filtern(lade(i), [lade(j) for j in J]), [cv2.IMWRITE_PNG_COMPRESSION, 3])[1].tofile(aus % i); print('Z', i, flush=True)
