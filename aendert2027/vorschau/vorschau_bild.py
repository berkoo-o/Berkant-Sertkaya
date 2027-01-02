# Textebene und Montage der Vorschau: python3 vorschau_bild.py <1|2> [nur Bild n ...]
import sys, os, subprocess, numpy as np; from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; n = {'1': 272, '2': 245}[W]; O = f'clip{W}'; F = lambda g, w=600: ImageFont.truetype(f'font_IT{w}.ttf', g)
T = {'1': [(.22, 3.62, ['2027 greift dir dreimal', 'in die Tasche.']), (3.88, 5.30, ['Erstens in der Apotheke:']), (5.48, 8.06, ['Für ein Medikament auf Rezept', 'zahlst du jetzt in der Regel']), (8.10, 11., ['mindestens 7,50 Euro dazu', 'statt fünf.'])],
     '2': [(.43, 2.66, ['Die letzte Ziffer auf', 'deinem Führerschein']), (2.68, 4.18, ['verrät etwas über dich.']), (4.35, 5.50, ['Hol ihn mal raus.']), (5.70, 8.15, ['Fangen wir leicht an:', 'Feld 4b.']), (8.27, 11., ['Das ist das Ablaufdatum.'])]}[W]
ton = {'1': (4, 16, 20), '2': (38, 50, 60)}[W]; st = {'1': (.30, .72), '2': (.10, .62)}[W]; y = np.arange(1920); s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((y - a) / (b - a), 0, 1))
k = 1 - (1 - st[0] * (1 - s(200, 560))) * (1 - st[1] * s(1180, 1420)); k = k[:, None, None]; TN = np.array(ton, np.float32)
fo = F(48); [print('zu breit', z, fo.getlength(z)) for *_, zz in T for z in zz if fo.getlength(z) > 806]
def text(t):
    im = Image.new('RGBA', (1080, 1920), (255, 255, 255, 0)); d = ImageDraw.Draw(im)
    for a, b, zz in T:
        u = min(1, max(0, (t - a) / .12)) * min(1, max(0, (b - t) / .10))
        if u > 0:
            for i, z in enumerate(zz): b_ = fo.getbbox('H', anchor='ls'); d.text((84, 1400 + 58 * i - b_[1]), z, font=fo, fill=(255, 255, 255, round(255 * u)), anchor='ls')
    d.text((84, 1560), 'Vorschau in kleiner Auflösung · Modell vereinfacht', font=F(24), fill=(255, 255, 255, 215), anchor='ls'); return im
def bild(f): I = np.asarray(Image.open(f'{O}/f{f:04d}.png').convert('RGB').resize((1080, 1920), Image.LANCZOS), np.float32); I = I * (1 - k) + TN * k; im = Image.fromarray(np.clip(I, 0, 255).astype(np.uint8)).convert('RGBA'); im.alpha_composite(text(f / 25)); return im.convert('RGB')
if len(sys.argv) > 2: [bild(int(f)).save(f'pb{W}_{int(f):04d}.jpg', quality=90) for f in sys.argv[2:] if os.path.exists(f'{O}/f{int(f):04d}.png')]
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '25', '-i', '-', '-i', f'ton{W}.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', {'1': 'Vorschau_Das_aendert_sich_2027.mp4', '2': 'Vorschau_Zahlen_auf_dem_Fuehrerschein.mp4'}[W]], stdin=subprocess.PIPE)
    [p.stdin.write(bild(f).tobytes()) for f in range(n)]; p.stdin.close(); print('ffmpeg', p.wait())
