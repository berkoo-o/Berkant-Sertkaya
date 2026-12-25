# glow.py <ein> <aus> f0 f1 [stärke]: weiches Leuchten um helle Stellen (Kamera-Glühen)
import sys, os, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, zoom
def glow(im, k=1.):
    a = (np.asarray(im.convert('RGB'), np.float32) / 255) ** 2.2; h, w = a.shape[:2]; m = a.max(2, keepdims=True); br = a * np.clip((m - .32) / .4, 0, 1); q = br[::3, ::3]; sat = q.mean(2, keepdims=True); q = np.clip(sat + (q - sat) * 1.35, 0, None); G = np.zeros_like(q)
    for sg, g in ((w / 3 * .008, .30), (w / 3 * .026, .22), (w / 3 * .075, .13)): G += g * np.stack([gaussian_filter(q[:, :, c], sg) for c in range(3)], 2)
    G = np.asarray(Image.fromarray(np.uint8(np.clip(G, 0, 1) ** (1/2.2) * 255)).resize((w, h), Image.BICUBIC), np.float32) / 255; G = G ** 2.2 * k
    return Image.fromarray(np.uint8(np.clip(1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(G, 0, 1)), 0, 1) ** (1/2.2) * 255 + .5))
if __name__ == '__main__':
    ein, aus = sys.argv[1:3]; os.makedirs(aus, exist_ok=True); k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.
    for f in sorted(os.listdir(ein)):
        if f.endswith('.png'): glow(Image.open(f'{ein}/{f}'), k).save(f'{aus}/{f}')
