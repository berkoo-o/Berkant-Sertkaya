# montage_test.py <bilderordner> <textordner> <ton.flac> <aus.mp4>: Blender-Bilder (25 B/s, f0000.png …) + NASA-Foto ab 8,30 s + Textebene + Ton → 1080 × 1920
import sys, os, subprocess, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/blender'); import zeiten as Z
from PIL import Image
BI, TX, TON, AUS = sys.argv[1:5]; FPS = 25; L = 11.35; N = round(L * FPS); W, H_ = 1080, 1920
F = Image.open('/tmp/claude-0/s/292135342584/scratchpad/rb/orig/apr_kante.jpg').convert('RGB')
def ss(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def foto(t):
    x0, s, o = Z.foto(t); k = max(0., t - Z.BLENDE[1]); x0 += 225 * ss(Z.BLENDE[1], 11.2, t);   # nach der Blende etwas schneller, damit die Erde links neben den TikTok-Knöpfen steht
    z = 1 + .010 * k * k / (k + .6)                  # ganz sachte näher heran, Mitte Erde
    cx, cy = (Z.ERDE[0] - x0) * s, Z.ERDE[1] * s + o; a = 1 / (s * z); im = F.transform((W, H_), Image.AFFINE, (a, 0, x0 + cx / s - cx * a, 0, a, (cy - o) / s - cy * a), Image.BICUBIC); return im
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H_}', '-r', str(FPS), '-i', '-', '-i', TON, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', AUS], stdin=subprocess.PIPE)
letzt = None; fehlt = []
for f in range(N):
    t = f / FPS; k = ss(*Z.BLENDE, t); q = f'{BI}/f{f:04d}.png'
    if k < 1:
        if os.path.exists(q): letzt = Image.open(q).convert('RGB').resize((W, H_), Image.LANCZOS)
        else: fehlt.append(f)
        b = letzt or Image.new('RGB', (W, H_)); im = Image.blend(b, foto(t), k) if k > 0 else b
    else: im = foto(t)
    o = Image.open(f'{TX}/o{f:04d}.png').convert('RGBA'); im = im.convert('RGBA'); im.alpha_composite(o); p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print(AUS, N, 'Bilder, fehlende:', len(fehlt), fehlt[:5])
