# zusammen.py <fertiges Video> <ordner mit ueNN/m> <textebene> <bilder je s> <ton oder -> <ausgabe.mp4> [von bis]: setzt die direkten Übergänge samt neuer Textebene in das fertige Video ein.
# Das fertige Video hat 50 Bilder/s und nach 24,755 s eine eingefügte Pause (gesungene Zeile, 2,18 s); alle Zeiten der Übergänge sind Filmsekunden ohne diese Pause.
# Statt der Einzelbilder darf auch <ordner>/ueNN.mp4 liegen (so kommt es von der gemieteten Grafikkarte, erstes Bild = Beginn des Übergangs).
# Ordner der Textebene: <textebene>/<erstes Bild>/oNNNN.png. von/bis in Sekunden des Videos schneidet einen Ausschnitt.
import sys, os, subprocess, glob, math, importlib; sys.dont_write_bytecode = True; import numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/blender')
alt, D, O, fps, ton, aus = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6]; von, bis = map(float, sys.argv[7:9]) if len(sys.argv) > 8 else (0, 87.28); SCHNITT, PAUSE = 24.755, 2.18
NEU = {}                                                            # Bild des Videos → (Übergangsbild, Textbild)
for p in sorted(glob.glob(H + '/blender/ue[0-9][0-9].py')):
    n = os.path.basename(p)[:-3]; a, b = importlib.import_module(n).AB
    for f in range(math.ceil(a * fps - 1e-6), math.ceil(b * fps - 1e-6)):
        t = f / fps; v = math.floor((t if t < SCHNITT else t + PAUSE) * fps + 1e-6)   # abrunden: bei 25 Bildern/s ist die Pause 54,5 Bilder lang, runden ließe jedes zweite Bild aus
        q = f'{D}/{n}/m/f{f:04d}.png'
        if os.path.exists(f'{D}/{n}.mp4'): q = f'{D}/{n}.mp4'
        if os.path.exists(q): o = [x for x in glob.glob(f'{O}/*/o{f:04d}.png')]; NEU[v] = (q, o[0] if o else None)
        else: print('fehlt', n, f)
W, HO = 1080, 1920; N0, N1 = round(von * fps), round(bis * fps); print(len(NEU), 'neue Bilder, ohne Text:', sum(o is None for _, o in NEU.values()))
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{von:.3f}', '-i', alt, '-vf', f'fps={fps}' if fps != 50 else 'null', '-frames:v', str(N1 - N0), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{HO}', '-r', str(fps), '-i', '-'] + (['-ss', f'{von:.3f}', '-i', ton, '-c:a', 'aac', '-b:a', '320k', '-shortest'] if ton != '-' else []) + ['-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'veryfast'), '-crf', os.environ.get('CRF', '17'), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', aus], stdin=subprocess.PIPE)
FILM = {}
def neu(q):
    if not q.endswith('.mp4'): return cv2.imread(q)
    if q not in FILM: FILM[q] = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', q, '-vf', 'scale=in_color_matrix=bt709:in_range=tv', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    return np.frombuffer(FILM[q].stdout.read(W * HO * 3), np.uint8).reshape(HO, W, 3)                # der Reihe nach, deshalb mit Filmen immer ganze Übergänge montieren
for v in range(N0, N1):
    r = rd.stdout.read(W * HO * 3)
    if len(r) < W * HO * 3: print('Ende des alten Videos bei', v); break
    if v in NEU:
        q, o = NEU[v]; b = neu(q); b = cv2.resize(b, (W, HO), interpolation=cv2.INTER_CUBIC) if b.shape[1] != W else b; b = b.astype(np.float32)
        if o: x = cv2.imread(o, -1).astype(np.float32); al = x[..., 3:] / 255; b = b * (1 - al) + x[..., :3] * al
        r = np.clip(np.round(b), 0, 255).astype(np.uint8).tobytes()
    wr.stdin.write(r)
wr.stdin.close(); wr.wait(); rd.kill(); print(aus, os.path.getsize(aus) // 1000, 'kB')
