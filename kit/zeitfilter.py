# Zeitfilter gegen „kochendes“ Restrauschen in Blender-Videos: jedes Bild wird mit seinen Nachbarn entlang der Bewegung gemittelt.
#   python kit/zeitfilter.py <eingang/f%04d.png> <ausgang/f%04d.png> <anzahl> [radius 3] [von] [bis] [--schleife]
# Bewegung aus dem optischen Fluss (OpenCV DIS); passt ein Nachbar an einer Stelle nicht (verdeckt, neues Licht), zählt er dort nicht mit.
# Fertige Bilder werden übersprungen; mehrere Abschnitte können gleichzeitig laufen.
# Der Fluss wird in halber Auflösung gerechnet und in einem Achtel geglättet: dreimal so schnell wie die erste Fassung, gleich scharf (23.12.2026 an Bildern aus vier Videos verglichen).
import sys, os, functools; import cv2, numpy as np
cv2.setNumThreads(1)
@functools.lru_cache(2)
def gitter(H, W): return np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def halb(b):
    """Graubild in halber Auflösung für den optischen Fluss"""
    g = cv2.GaussianBlur(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), (0, 0), 1.); return cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2), interpolation=cv2.INTER_AREA)
def filtern(ref, nachbarn, sigma=14., ref_h=None, nachbarn_h=None):
    """ref und nachbarn: BGR uint8 → gemitteltes Bild; ref_h und nachbarn_h: fertige Graubilder aus halb()"""
    H, W = ref.shape[:2]; s = ref.astype(np.float32); w = np.ones((H, W), np.float32); gx, gy = gitter(H, W); g0 = halb(ref) if ref_h is None else ref_h; h, b2 = g0.shape; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for i, b in enumerate(nachbarn):
        fl = dis.calc(g0, halb(b) if nachbarn_h is None else nachbarn_h[i], None); fl = cv2.GaussianBlur(cv2.resize(fl, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), W / 640); fl = cv2.resize(fl, (W, H), interpolation=cv2.INTER_LINEAR)
        x, y = gx + fl[..., 0] * (W / b2), gy + fl[..., 1] * (H / h); m = cv2.remap(b, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        d = cv2.absdiff(m, ref); d = cv2.GaussianBlur(cv2.max(cv2.max(d[..., 0], d[..., 1]), d[..., 2]).astype(np.float32), (0, 0), W / 400)
        k = cv2.exp(-(d / sigma) ** 2); k[(x < 0) | (x > W - 1) | (y < 0) | (y > H - 1)] = 0; s += m.astype(np.float32) * k[..., None]; w += k
    return np.clip(s / w[..., None] + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--schleife']; ein, aus, N = a[0], a[1], int(a[2]); R = int(a[3]) if len(a) > 3 else 3; von = int(a[4]) if len(a) > 4 else 0; bis = int(a[5]) if len(a) > 5 else N; loop = '--schleife' in sys.argv
    lade = functools.lru_cache(2 * R + 2)(lambda i: cv2.imdecode(np.fromfile(ein % i, np.uint8), cv2.IMREAD_COLOR)); grau = functools.lru_cache(2 * R + 2)(lambda i: halb(lade(i))); os.makedirs(os.path.dirname(aus) or '.', exist_ok=True)
    for i in range(von, bis):
        if os.path.exists(aus % i) and os.path.getsize(aus % i) > 5000: continue
        J = [(i + k) % N if loop else i + k for k in range(-R, R + 1) if k]; J = [j for j in J if 0 <= j < N]
        cv2.imencode('.png', filtern(lade(i), [lade(j) for j in J], ref_h=grau(i), nachbarn_h=[grau(j) for j in J]), [cv2.IMWRITE_PNG_COMPRESSION, 3])[1].tofile(aus % i); print('Z', i, flush=True)
