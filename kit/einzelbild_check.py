# Prüft ein fertiges Video auf Einzelbild-Ausreißer (z. B. ein Dreieck oder Fleck, der nur ein Bild lang auftaucht): python3 kit/einzelbild_check.py <video.mp4>
# Treffer beim Zähler, der jedes Bild weiterzählt, sind harmlos.
import sys, subprocess, numpy as np
# Sucht Einzelbild-Ausreißer: ein Block weicht vom Bild davor UND danach stark ab, während davor und danach fast gleich sind
f = sys.argv[1]; W, H = 90, 160
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32); n = len(a)
blk = lambda d: d.reshape(16, 10, 10, 9).mean(axis=(1, 3))
sus = []
for i in range(1, n - 1):
    dp, dn, ds = blk(np.abs(a[i] - a[i - 1])), blk(np.abs(a[i + 1] - a[i])), blk(np.abs(a[i + 1] - a[i - 1]))
    mn = np.minimum(dp, dn); score = (mn - 2 * ds).max()
    if score > 8: sus.append((round(float(score), 1), i, round(i / 60, 2)))
print(n, 'Bilder; verdächtig:', len(sus)); [print(s) for s in sus[:40]]
