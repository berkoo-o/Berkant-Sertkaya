"""Macht aus einem Rohfilm ohne Text das fertige Video: Rauschfilter, Textebene, Schnitt und Ton in einem Durchgang, ohne Einzelbilder auf der Festplatte.
Gedacht für den Fall, dass auf dem Mietrechner nach dem Rendern etwas schiefgeht (der Rohfilm liegt dort als roh.mkv bereit).
  python kit/rohfilm_fertig.py <roh.mkv> <ordner mit oNNNN.png> <ton.flac> <ziel.mp4> <bilder> [fps 50] [teile 4] [radius 2]
Mit der Umgebungsvariable ERSATZ=<ordner> gelten dort liegende Bilder fNNNN.png (neu gerendert, ohne Text) statt der Bilder im Rohfilm; so lässt sich eine einzelne Stelle ändern, ohne alles neu zu rendern.
Braucht numpy und opencv-python-headless. Jeder Teil ist ein eigener Prozess; ein fertiger Teil bleibt nach einem Abbruch gültig."""
import sys, os, subprocess, time, collections; import cv2, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zeitfilter import filtern, halb
W, H = 1080, 1920; X264 = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '4.2']; BT709 = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
ERSATZ = os.environ.get('ERSATZ', '')
def bilder(film, a, b):
    """liest die Bilder a … b-1 genau (ganz dekodiert, nichts gesprungen); neu gerenderte Bilder aus ERSATZ gehen vor"""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', film, '-vf', f'select=between(n\\,{a}\\,{b - 1})', '-fps_mode', 'passthrough', '-frames:v', str(b - a), '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, bufsize=W * H * 3)      # mit -frames:v hört ffmpeg nach dem letzten gebrauchten Bild auf
    for n in range(a, b):
        d = p.stdout.read(W * H * 3)
        if len(d) < W * H * 3: raise SystemExit(f'Bild {n} fehlt im Rohfilm')
        e = os.path.join(ERSATZ, f'f{n:04d}.png') if ERSATZ else ''; x = cv2.imread(e) if e and os.path.exists(e) else None
        if x is not None and x.shape != (H, W, 3): raise SystemExit(f'{e} hat die falsche Größe: {x.shape}')
        yield n, np.frombuffer(d, np.uint8).reshape(H, W, 3) if x is None else x
    p.stdout.close(); p.wait()
def teil(film, text, ziel, a, b, N, fps, R):
    def folge():      # a-R … b+R-1 mit Schleife über die Naht
        if a < R: yield from ((n - N, x) for n, x in bilder(film, N - R + a, N))
        yield from bilder(film, max(0, a - R), min(N, b + R))
        if b + R > N: yield from ((n + N, x) for n, x in bilder(film, 0, b + R - N))
    e = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p', *X264, '-threads', '2', *BT709, '-r', str(fps), ziel + '.neu.mp4'], stdin=subprocess.PIPE)
    da = collections.OrderedDict(); q = folge(); t0 = time.time()
    for n in range(a, b):
        while n + R not in da: k, x = next(q); da[k] = (x, halb(x))
        for k in [k for k in da if k < n - R]: del da[k]
        J = [n + d for d in range(-R, R + 1) if d]; x = filtern(da[n][0], [da[j][0] for j in J], ref_h=da[n][1], nachbarn_h=[da[j][1] for j in J])
        o = cv2.imread(os.path.join(text, f'o{n:04d}.png'), cv2.IMREAD_UNCHANGED); ys, xs = np.where(cv2.reduce(o[..., 3], 1, cv2.REDUCE_MAX).ravel() > 0)[0], None
        if len(ys):
            v, w = ys[0], ys[-1] + 1; al = o[v:w, :, 3:].astype(np.float32) / 255; x[v:w] = np.clip(x[v:w] * (1 - al) + o[v:w, :, :3] * al + .5, 0, 255).astype(np.uint8)
        e.stdin.write(x.tobytes())
        if (n - a) % 25 == 24: print(f'{a}: {n - a + 1}/{b - a}, {(time.time() - t0) / (n - a + 1):.2f} s je Bild', flush=True)
    e.stdin.close()
    if e.wait(): raise SystemExit('Kodieren hat nicht geklappt')
    os.replace(ziel + '.neu.mp4', ziel)
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == '--teil': teil(A[1], A[2], A[3], *map(int, A[4:9])); sys.exit()
    film, text, ton, ziel, N = A[0], A[1], A[2], A[3], int(A[4]); fps, K, R = (int(A[i]) if len(A) > i else v for i, v in ((5, 50), (6, 4), (7, 2)))
    fehlt = [n for n in range(N) if not os.path.exists(os.path.join(text, f'o{n:04d}.png'))]
    if fehlt: raise SystemExit(f'{len(fehlt)} Textbilder fehlen, zum Beispiel {fehlt[:5]}')
    G = [round(i * N / K) for i in range(K + 1)]; T = [f'{ziel}.teil{i}.mp4' for i in range(K)]; t0 = time.time()
    P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '--teil', film, text, T[i], *map(str, (G[i], G[i + 1], N, fps, R))]) for i in range(K) if not os.path.exists(T[i])]
    if any([p.wait() for p in P]): raise SystemExit('Ein Teil ist gescheitert; noch einmal starten, fertige Teile bleiben.')
    open(ziel + '.liste', 'w').writelines(f"file '{os.path.abspath(t)}'\n" for t in T)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', ziel + '.liste', '-i', ton, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', *BT709, '-c:a', 'aac', '-b:a', '320k', '-t', f'{N / fps:.4f}', '-movflags', '+faststart', ziel], check=True)
    for t in T + [ziel + '.liste']: os.remove(t)
    print(f'FERTIG {ziel} in {(time.time() - t0) / 60:.1f} min')
