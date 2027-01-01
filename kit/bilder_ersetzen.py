# Setzt korrigierte Einzelbilder in ein fertiges Video ein, ohne alles neu zu rendern:
#   python3 kit/bilder_ersetzen.py <fertig.mp4> <aus.mp4> <ordner mit fNNNN.png (neue Bilder ohne Text)> <ordner mit oNNNN.png (Textebene aus <ordner>/ov.mjs)>
# Alle anderen Bilder bleiben, wie sie sind (neu kodiert mit crf 14), der Ton wird unverändert übernommen.
import os, re, subprocess, sys, numpy as np
from PIL import Image
src, dst, roh, ov = sys.argv[1:5]; W, H = 1080, 1920; FPS = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().strip(','); neu = {int(m[1]): f'{roh}/{m[0]}' for m in (re.fullmatch(r'f(\d{4})\.png', f) for f in os.listdir(roh)) if m}
matrix = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=color_space', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().strip(','); HD = matrix == 'bt709'; TAG = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv'] if HD else []; UM = 'scale=out_color_matrix=bt709:out_range=tv,' if HD else ''      # Filme ab dem 23.12.2026 tragen die Angabe bt709, ältere nicht
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE, bufsize=10**8)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', FPS, '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a', '-c:a', 'copy', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14',
    '-pix_fmt', 'yuv420p', *TAG, '-movflags', '+faststart', dst], stdin=subprocess.PIPE, bufsize=10**8)
def yuv(f):   # genau derselbe Weg wie im Endschritt (kit/blender_pc.mjs), damit die Farben zu den Nachbarbildern passen
    p = f'{ov}/o{f:04d}.png'; mit = os.path.exists(p); q = ['ffmpeg', '-v', 'error', '-i', neu[f]] + (['-i', p] if mit else [])
    v = '[0]scale=1080:1920:flags=lanczos,setsar=1[a];' + (f'[a][1]overlay=0:0:format=auto,{UM}format=yuv420p[v]' if mit else f'[a]{UM}format=yuv420p[v]')
    return subprocess.run(q + ['-filter_complex', v, '-map', '[v]', '-frames:v', '1', '-f', 'rawvideo', '-'], capture_output=True).stdout
n = W * H * 3 // 2; i = 0
while True:
    raw = rd.stdout.read(n)
    if len(raw) < n: break
    if i in neu:
        z = yuv(i); a = np.frombuffer(raw, np.uint8)[:W * H].astype(float); b = np.frombuffer(z, np.uint8)[:W * H].astype(float); print(i, 'ersetzt, Unterschied der Helligkeit', round(b.mean() - a.mean(), 2)); raw = z
    wr.stdin.write(raw); i += 1
wr.stdin.close(); wr.wait(); print(i, 'Bilder,', len(neu), 'ersetzt, Farbraum', matrix or 'ohne Angabe')
