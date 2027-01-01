# Bewegungsunschaerfe fuer den laufenden Film: der Streifen d_film.png in Laufrichtung verwischt (sechs Stufen untereinander) -> d_wisch.png
import numpy as np; from PIL import Image; from scipy.ndimage import uniform_filter1d
Image.MAX_IMAGE_PIXELS = None; i = Image.open('d_film.png'); a = np.asarray(i, np.float32) / 255; h, w = a.shape[:2]; pmm = 26.
f = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4) * a[..., 3:]; al = a[..., 3:]; Z = []
for b in (1.5, 3., 6., 12., 25., 50.):                                   # Breite der Wischspur in mm
    n = max(1, round(b * pmm)); P = np.concatenate([f, al], 2)
    for k in range(2): P = uniform_filter1d(P, max(1, round(n * .72)), axis=1, mode='wrap')   # zweimal Kasten = weicher Rand
    P = P.reshape(h, w // 4, 4, 4).mean(2) if w % 4 == 0 else P[:, ::4]; k = h // 455; P = P[:455 * k].reshape(455, k, P.shape[1], 4).mean(1); Z.append(np.concatenate([P[:1].repeat(8, 0), P, P[-1:].repeat(9, 0)]))      # 8 px Rand gegen Uebersprechen
W = np.concatenate(Z); al = W[..., 3:]; c = W[..., :3] / np.maximum(al, 1e-3); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((np.clip(np.concatenate([c, al], 2), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save('d_wisch.png'); print(W.shape)
